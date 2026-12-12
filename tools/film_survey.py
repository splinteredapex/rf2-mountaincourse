"""Continuous roadside survey from the onboard films (CLAUDE.md rule, Chris 11 Dec 2026).

    python tools/film_survey.py place  video_2023        # film time for every 20 m of lap, from the anchors
    python tools/film_survey.py frames video_2023        # one frame per 20 m (work/<film>/survey/frames)
    python tools/film_survey.py sheets video_2023        # six frames to a sheet, about 120 m of lap each
    python tools/film_survey.py merge                    # agents' rows -> data/roadside_survey.csv
    python tools/film_survey.py coverage                 # how much of each side the survey covers

Frames and sheets stay in work/ (film frames are never committed). Placement: between two anchors of
work/<film>/anchors.csv the film time follows the AI's speed profile (build/lap/ai_line.csv), stretched to
meet both anchors, so stations land within about 20-60 m with an anchor every 2 km. `merge` then tightens
them: the junction mouths the survey saw (with their film time) are matched, in order, to the junctions of
build/lap/junctions.csv, and every row is placed again from those anchors (one every 150 m or so).
"""
import argparse
import csv
import glob
import os
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
STEP = 20.0                    # metres of lap between frames
SHEET = 6                      # frames to a sheet (3 x 2)
FILMS = {"video_2023": "tt2023_raw.mp4", "video_harrison": "harrison_raw.mp4"}
OUT = WORK / "survey_out"
ROAD_CLASSES = {"trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street"}      # one CSV per agent stretch


def lap_model():
    """Station (0..lap) -> model time (s) from the AI speed profile."""
    s, v = [], []
    with open(ROOT / "build/lap/ai_line.csv") as f:
        for r in csv.DictReader(f):
            s.append(float(r["station_m"])); v.append(float(r["speed_kph"]) / 3.6)
    s, v = np.array(s), np.array(v)
    with open(ROOT / "build/lap/centreline.csv") as f:
        lap = float(list(csv.DictReader(f))[-1]["station_m"])
    o = np.argsort(s)
    s, v = s[o], v[o]
    t = np.r_[0.0, np.cumsum(np.diff(s) / np.maximum((v[1:] + v[:-1]) / 2, 3.0))]
    return s, t, lap


def anchors(film):
    rows = list(csv.DictReader(open(WORK / film / "anchors.csv", encoding="utf-8")))
    a = sorted((float(r["station_m"]), float(r["video_s"])) for r in rows)
    out = [a[0]]
    for st, ts in a[1:]:
        if st > out[-1][0] + 1 and ts > out[-1][1]:
            out.append((st, ts))
    return np.array(out)


def checked_anchors(film):
    """data/film_anchors.csv: (station, film time) pairs checked by hand against the map (junction order, signals,
    named buildings, steady speed), per film. They are authoritative in `merge`: a hand anchor of anchors.csv or an
    automatic junction or landmark match within 2.5 s of one is dropped. A row with no station only drops."""
    path = ROOT / "data/film_anchors.csv"
    keep, drop = [], []
    if path.exists():
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if r["film"] != film:
                continue
            if (r.get("station_m") or "").strip():
                keep.append((float(r["station_m"]), float(r["video_s"])))
            drop.append(float(r["video_s"]))
    return sorted(keep), drop


def time_at(stations, anc, model):
    """Film time at each station: model time between anchors, stretched to meet them."""
    ms, mt, _ = model
    tm = lambda x: np.interp(x, ms, mt)                     # noqa: E731
    out = np.full(len(stations), np.nan)
    for (s0, t0), (s1, t1) in zip(anc[:-1], anc[1:]):
        k = (stations >= s0) & (stations <= s1)
        m0, m1 = tm(s0), tm(s1)
        out[k] = t0 + (tm(stations[k]) - m0) / max(m1 - m0, 1e-6) * (t1 - t0)
    return out


def cmd_place(a):
    model = lap_model()
    anc = anchors(a.film)
    st = np.arange(anc[0, 0], anc[-1, 0], STEP)
    t = time_at(st, anc, model)
    d = WORK / a.film / "survey"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "place.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["station_m", "t_s"])
        for s_, t_ in zip(st, t):
            if np.isfinite(t_):
                w.writerow([f"{s_:.0f}", f"{t_:.2f}"])
    print(f"{a.film}: {len(st)} frames planned, {anc.shape[0]} anchors, {st[0]:.0f}-{st[-1]:.0f} m")


def cmd_frames(a):
    import cv2
    d = WORK / a.film / "survey"
    plan = [(float(r["station_m"]), float(r["t_s"])) for r in csv.DictReader(open(d / "place.csv"))]
    fr = d / "frames"
    fr.mkdir(exist_ok=True)
    cap = cv2.VideoCapture(str(WORK / a.film / FILMS[a.film]))
    fps = cap.get(cv2.CAP_PROP_FPS)
    want = {}
    for s_, t_ in plan:
        want.setdefault(int(round(t_ * fps)), []).append((s_, t_))
    last = max(want)
    i, n = 0, 0
    while i <= last:
        ok = cap.grab()
        if not ok:
            break
        if i in want:
            ok, img = cap.retrieve()
            if ok:
                img = cv2.resize(img, (960, 540), interpolation=cv2.INTER_AREA)
                for s_, t_ in want[i]:
                    cv2.imwrite(str(fr / f"s_{int(s_):05d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 88])
                    n += 1
        i += 1
    print(f"{a.film}: {n} frames to {fr}")


def cmd_sheets(a):
    from PIL import Image, ImageDraw
    d = WORK / a.film / "survey"
    plan = {int(float(r["station_m"])): float(r["t_s"]) for r in csv.DictReader(open(d / "place.csv"))}
    files = sorted(glob.glob(str(d / "frames" / "s_*.jpg")))
    sh = d / "sheets"
    sh.mkdir(exist_ok=True)
    W, H = 800, 450
    n = 0
    for k in range(0, len(files), SHEET):
        group = files[k:k + SHEET]
        img = Image.new("RGB", (3 * W, 2 * (H + 26)), "black")
        dr = ImageDraw.Draw(img)
        for j, f in enumerate(group):
            s_ = int(os.path.basename(f)[2:7])
            x, y = (j % 3) * W, (j // 3) * (H + 26)
            img.paste(Image.open(f).resize((W, H)), (x, y + 26))
            dr.text((x + 6, y + 6), f"frame {j + 1}   station ~{s_} m   film {plan.get(s_, 0):.1f} s", fill="yellow")
        s0 = int(os.path.basename(group[0])[2:7])
        img.save(sh / f"sheet_{s0:05d}.jpg", quality=86)
        n += 1
    print(f"{a.film}: {n} sheets to {sh}")


EDGES = ["stone_wall", "rendered_wall", "brick_wall", "sod_bank", "hedge_bank", "hedge", "fence_post_wire",
         "fence_timber", "railings", "armco", "barrier_temp", "building_front", "garden_wall_low", "rock_cutting",
         "bridge_parapet", "trees_no_boundary", "open_grass", "open_moor", "pavement_only", "unclear"]


PRIMARY = "video_2023"          # clearest view of both sides (pilot 11 Dec): other films are aligned to it
EDGE_GROUP = {"stone_wall": "wall", "rendered_wall": "wall", "brick_wall": "wall", "garden_wall_low": "wall",
              "bridge_parapet": "wall", "sod_bank": "green", "hedge_bank": "green", "hedge": "green",
              "building_front": "building", "pavement_only": "open", "open_grass": "open", "open_moor": "open",
              "trees_no_boundary": "open", "fence_post_wire": "fence", "fence_timber": "fence", "railings": "fence",
              "armco": "fence", "barrier_temp": "barrier"}


def edge_grid(rows):
    """(side, 10 m cell) -> edge group, from a film's edge rows of med or high confidence."""
    g = {}
    for r in rows:
        if r.get("kind") != "edge" or r.get("value") not in EDGE_GROUP or r.get("confidence") == "low":
            continue
        a_, b_ = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        for c in range(int(a_ // 10), int(b_ // 10)):
            g[(r["side"], c)] = EDGE_GROUP[r["value"]]
    return g


def coarse_shift(seen, junc, window=1500.0, reach=400.0, cap=60.0, margin=8.0):
    """Per window of lap, the shift that brings the junctions seen (station, side) nearest the map's."""
    if not seen:
        return np.array([]), np.array([])
    st = np.array([s_ for s_, _ in seen])
    cs, sh = [], []
    for w0 in np.arange(st.min() - window / 2, st.max() + 1, window / 2):
        k = [(s_, sd) for s_, sd in seen if w0 <= s_ < w0 + window]
        if len(k) < 3:
            continue
        best = None
        for d in np.arange(-reach, reach + 1, 10.0):
            cost = np.mean([min(min([abs(s_ + d - js) for js, jsd in junc if jsd == sd] or [cap]), cap) for s_, sd in k])
            if best is None or cost < best[0] - 1e-9 or (abs(cost - best[0]) < 1e-9 and abs(d) < abs(best[1])):
                best = (cost, d)
        zero = np.mean([min(min([abs(s_ - js) for js, jsd in junc if jsd == sd] or [cap]), cap) for s_, sd in k])
        cs.append(w0 + window / 2)
        sh.append(best[1] if best[0] < zero - margin else 0.0)     # a shift must fit clearly better than none
    sh = np.array(sh, dtype=float)
    sh = np.array([np.median(sh[max(0, i - 1):i + 2]) for i in range(len(sh))])   # one odd window out
    return np.array(cs), sh


def landmark_targets():
    """Map stations of things a film row can name: signals (placements.csv), footbridges and road bridges
    (landmarks.csv). {type: sorted array of stations}."""
    t = {"signals": [], "footbridge": [], "bridge": []}
    for r in csv.DictReader(open(ROOT / "build/lap/placements.csv")):
        if r["kind"] == "traffic_signals":
            t["signals"].append(float(r["station_m"]))
    for r in csv.DictReader(open(ROOT / "build/lap/landmarks.csv", encoding="utf-8")):
        if r["station_m"] and r["type"] in ("footbridge", "road bridge"):
            t["footbridge" if r["type"] == "footbridge" else "bridge"].append(float(r["station_m"]))
    return {k: np.array(sorted(v)) for k, v in t.items()}


def landmark_seen(fr):
    """(film time, type, station) of the rows that name a landmark the map also places."""
    out = []
    for r in fr:
        n = (r.get("notes") or "").lower()
        if r.get("kind") == "furniture" and r.get("value") == "traffic_signals":
            typ = "signals"
        elif "footbridge" in n or "foot bridge" in n:
            typ = "footbridge"
        elif r.get("value") == "bridge_parapet" or re.search(r"\bbridge (parapet|wall)|over (the )?(river|stream)", n):
            typ = "bridge"
        else:
            continue
        out.append((float(r["t_from_s"]), typ, float(r["station_from_m"])))
    return sorted(out)


def residuals(fr, targets, reach=200.0):
    """Placed station minus the nearest map station of the same type, per landmark row (within reach)."""
    res = []
    for _, typ, s_ in landmark_seen(fr):
        ms = targets.get(typ)
        if ms is None or not len(ms):
            continue
        d = ms - s_
        k = int(np.argmin(np.abs(d)))
        if abs(d[k]) <= reach:
            res.append((typ, ms[k], -d[k]))
    return res


def cmd_merge(a):
    """Agents' rows -> data/roadside_survey.csv, stations re-placed from matched junctions."""
    fw = getattr(a, "fix_window", None)
    if fw:
        # a sector's hand-checked fixes laid on the file as it stands, nothing re-placed: for fix rows written
        # against the file's own stations (sector 2, 12 Dec 2026). Once per window: a second run shifts again.
        lo, hi = map(float, fw)
        cur = ROOT / "data/roadside_survey.csv"
        rd = csv.DictReader(open(cur, encoding="utf-8"))
        cols, allr = rd.fieldnames, list(rd)
        n = apply_station_fixes([r for r in allr if lo <= float(r["station_from_m"]) < hi])
        allr.sort(key=lambda r: (float(r["station_from_m"]), r["side"], r["kind"]))
        with open(cur, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(allr)
        print(f"merge --fix-window {lo:.0f} {hi:.0f}: {n} rows moved by data/survey_station_fixes.csv; "
              f"every other row kept ({len(allr)} rows)")
        return
    rows = []
    for f in sorted(glob.glob(str(OUT / "*.csv"))):
        film = os.path.basename(f).split("__")[0]
        for r in csv.DictReader(open(f, encoding="utf-8")):
            r["film"] = film
            # one stretch (2023, 29.4-34.9 km; review-v16p 9) wrote the confidence as a "med|" prefix on the notes
            # and, where height and setback were left out, the setback in the confidence column
            m_ = re.match(r"(high|med|low)\|\s*(.*)", r.get("notes") or "", re.S)
            if m_ and r.get("confidence") not in ("high", "med", "low"):
                if r.get("confidence") and not r.get("setback"):
                    r["setback"] = r["confidence"]
                r["confidence"], r["notes"] = m_.group(1), m_.group(2)
            rows.append(r)
    if not rows:
        sys.exit("merge: no agent output in work/survey_out")
    # only public roads anchor: the map lists a mouth every 135 m or so, mostly drives and tracks, which any shift
    # can match (pilot 11 Dec); a road junction seen in the film is matched to a road junction on the map
    junc = [(float(r["station_m"]), r["side"]) for r in csv.DictReader(open(ROOT / "build/lap/junctions.csv"))
            if r["class"] in ROAD_CLASSES]
    jst = np.array([j[0] for j in junc])
    model = lap_model()
    placed = []
    primary = PRIMARY if any(r["film"] == PRIMARY for r in rows) else None
    films = sorted({r["film"] for r in rows}, key=lambda f: f != primary)    # the primary film first
    ref = None
    targets = landmark_targets()
    for film in films:
        fr = [r for r in rows if r["film"] == film]
        anc = list(map(tuple, anchors(film)))
        # junction mouths the survey saw: (film time, side, prelim station) -> nearest map junction on that side
        seen = sorted((float(r["t_from_s"]), r["side"], float(r["station_from_m"]))
                      for r in fr if r.get("kind") == "opening" and r.get("value", "") == "junction_road")
        # coarse: in 1.5 km windows, the shift (up to +-400 m) that best lays the junctions seen on the map's
        # (pilot 11 Dec: 2023 about +50 m, Harrison about -150 m out, beyond a one-by-one match)
        # the primary film's own anchors (checked by hand, about every 2 km) hold; a window shift may not
        # override them (11 Dec: +350 m at 3-4 km from chance matches, where Union Mills fits with none)
        cs, sh = coarse_shift([(s_, side) for _, side, s_ in seen], junc) if film != primary else ([], [])
        if len(cs):
            seen = [(t_, side, s_ + float(np.interp(s_, cs, sh))) for t_, side, s_ in seen]
            print(f"merge {film}: coarse shifts " + ", ".join(f"{c / 1000:.1f} km {v:+.0f} m" for c, v in zip(cs, sh)))
        extra, last_t, last_s = [], -1, -1
        for t_, side, s_ in seen:
            k = [i for i, (js, jsd) in enumerate(junc) if jsd == side and abs(js - s_) < 60]
            if not k:
                continue
            js = min((junc[i][0] for i in k), key=lambda x: abs(x - s_))
            if js > last_s + 30 and t_ > last_t + 0.3:
                extra.append((js, t_)); last_s, last_t = js, t_
        # landmarks the film names and the map places (signals, footbridges, road bridges): review-v16j 2.2 found
        # rows a median 32 m off them, as the junctions alone left long stretches unanchored
        lm_extra, held = [], set()
        if targets and getattr(a, "landmarks", True):
            used = set()
            for t_, typ, s_ in landmark_seen(fr):
                ms = targets.get(typ)
                if ms is None or not len(ms):
                    continue
                k = int(np.argmin(np.abs(ms - s_)))
                if abs(ms[k] - s_) <= 120.0 and (typ, k) not in used:
                    used.add((typ, k))
                    if os.environ.get("SURVEY_HOLDOUT") and len(used) % 2 == 0:
                        held.add((typ, float(ms[k])))      # test: every other landmark left out of the anchors
                        continue
                    lm_extra.append((float(ms[k]), t_))
        # anchors checked by hand against the map (data/film_anchors.csv) come first: nothing else within 2.5 s of
        # one, and no automatic match that would run the film backwards against them (accuracy pass, 12 Dec: the
        # nearest-junction match had put the Crosby crossroads' second mouth on Kissacks Lane, 77-91 m early)
        chk, chk_t = checked_anchors(film)
        if chk_t:
            near = lambda t_: any(abs(t_ - c_) <= 2.5 for c_ in chk_t)                     # noqa: E731
            order = lambda s_, t_: all((s_ - cs_) * (t_ - ct_) > 0 for cs_, ct_ in chk)    # noqa: E731
            n0 = len(anc) + len(extra) + len(lm_extra)
            anc = [p for p in anc if not near(p[1])]
            extra = [p for p in extra if not near(p[1]) and order(*p)]
            lm_extra = [p for p in lm_extra if not near(p[1]) and order(*p)]
            print(f"merge {film}: {len(chk)} checked anchors (data/film_anchors.csv) replace "
                  f"{n0 - len(anc) - len(extra) - len(lm_extra)} others")
        anc2 = np.array(sorted(set(anc) | set(extra) | set(lm_extra) | set(chk)))
        keep = [anc2[0]]
        for p in anc2[1:]:
            if p[0] > keep[-1][0] + 1 and p[1] > keep[-1][1]:
                keep.append(p)
        anc2 = np.array(keep)
        ss = np.arange(anc2[0, 0], anc2[-1, 0], 1.0)
        tt = time_at(ss, anc2, model)
        ok = np.isfinite(tt)
        to_st = lambda t: float(np.interp(t, tt[ok], ss[ok]))     # noqa: E731
        for r in fr:
            r["station_from_m"] = f"{to_st(float(r['t_from_s'])):.0f}"
            r["station_to_m"] = f"{to_st(float(r.get('t_to_s') or r['t_from_s'])):.0f}"
            placed.append(r)
        if film == primary:
            ref = edge_grid(fr)
        elif ref:
            # other films: per 1 km window, the shift (up to +-300 m) at which their edges best match the
            # primary film's (pilot 11 Dec: the 2025 sidecar camera sees few junctions; it sat 100-200 m out)
            g = edge_grid(fr)
            cells = sorted({c for _, c in g})
            pts = []
            for c0 in range(cells[0], cells[-1] + 1, 50) if cells else []:
                best = None
                for d in range(-30, 31):
                    k = [(sd, c + d) for (sd, c) in g if c0 <= c < c0 + 100 and (sd, c + d) in ref]
                    if len(k) < 40:
                        continue
                    ag = np.mean([g[(sd, c - d)] == ref[(sd, c)] for sd, c in k])
                    if best is None or ag > best[0] + 0.02 or (abs(ag - best[0]) <= 0.02 and abs(d) < abs(best[1])):
                        best = (ag, d)
                if best:
                    pts.append((c0 * 10 + 500, best[1] * 10))
            if pts:
                pc, pv = np.array(pts, dtype=float).T
                pv = np.array([np.median(pv[max(0, i - 1):i + 2]) for i in range(len(pv))])   # one odd window out
                pts = list(zip(pc, pv))
                for r in fr:
                    for key in ("station_from_m", "station_to_m"):
                        v = float(r[key])
                        r[key] = f"{v + float(np.interp(v, pc, pv)):.0f}"
                print(f"merge {film}: aligned to {primary} by edges: " + ", ".join(f"{c / 1000:.1f} km {v:+.0f} m" for c, v in pts))
        res = residuals(fr, targets) if targets else []
        if held:
            res = [r_ for r_ in res if (r_[0], float(r_[1])) in held]
        if res:
            ad = np.abs([r_[2] for r_ in res])
            print(f"merge {film}: landmark residuals (placed - map) over {len(res)} rows: median {np.median(ad):.0f} m, "
                  f"over 40 m {int((ad > 40).sum())}, max {ad.max():.0f} m; " +
                  ", ".join(f"{typ} {m_:.0f} {d_:+.0f}" for typ, m_, d_ in res))
        print(f"merge {film}: {len(fr)} rows, anchors {len(anc)} + {len(extra)} from junctions + {len(lm_extra)} from landmarks "
              f"(median spacing {np.median(np.diff(anc2[:, 0])):.0f} m)")
    cols = ["station_from_m", "station_to_m", "side", "kind", "value", "height", "setback", "notes", "confidence",
            "film", "t_from_s", "t_to_s"]
    # station fixes first: with --window, rows outside it then take their stations from the file (already fixed)
    print(f"merge: {apply_station_fixes(placed)} rows moved by data/survey_station_fixes.csv (hand-checked against mapped buildings)")
    win = getattr(a, "window", None)
    cur = ROOT / "data/roadside_survey.csv"
    if win and cur.exists():
        # re-place one stretch only (a sector's accuracy pass): the primary film's rows that stood inside the window
        # take their new stations; the other films' rows there move by the primary's shift at their station, so the
        # films stay aligned to each other as they were; every other row keeps the station it has in the file
        lo, hi = map(float, win)
        key = lambda r: (r["film"], r["t_from_s"], r.get("t_to_s", ""), r["side"], r["kind"], r["value"], (r.get("notes") or "")[:60])  # noqa: E731
        old = {}
        for r in csv.DictReader(open(cur, encoding="utf-8")):
            old.setdefault(key(r), r)
        pts = sorted((float(old[key(r)]["station_from_m"]), float(r["station_from_m"]) - float(old[key(r)]["station_from_m"]))
                     for r in placed if r["film"] == primary and key(r) in old
                     and lo <= float(old[key(r)]["station_from_m"]) <= hi)
        ps, pd = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
        grid = np.arange(lo, hi + 1, 50.0)
        med = np.array([np.median(pd[np.abs(ps - g) <= 60]) if (np.abs(ps - g) <= 60).any() else np.nan for g in grid])
        okg = np.isfinite(med)
        shift = lambda s_: float(np.interp(s_, grid[okg], med[okg]))     # noqa: E731
        n_p = n_o = 0
        for r in placed:
            q = old.get(key(r))
            if q is None:
                continue
            f0, f1 = float(q["station_from_m"]), float(q["station_to_m"])
            if r["film"] == primary and lo <= f0 <= hi:
                n_p += 1
                continue
            if r["film"] != primary and lo <= f0 <= hi:
                r["station_from_m"], r["station_to_m"] = f"{f0 + shift(f0):.0f}", f"{f1 + shift(f1):.0f}"
                n_o += 1
            else:
                r["station_from_m"], r["station_to_m"] = q["station_from_m"], q["station_to_m"]
        print(f"merge --window {lo:.0f} {hi:.0f}: {n_p} {primary} rows re-placed, {n_o} rows of other films moved with them, "
              f"the rest kept; shift median {np.nanmedian(np.abs(med)):.0f} m, max {np.nanmax(np.abs(med)):.0f} m")
    extra_rows = additions()
    placed += extra_rows
    print(f"merge: {len(extra_rows)} rows added from data/survey_additions.csv (seen in a film frame by a reviewer)")
    placed.sort(key=lambda r: (float(r["station_from_m"]), r["side"], r["kind"]))
    with open(ROOT / "data/roadside_survey.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(placed)
    print(f"data/roadside_survey.csv: {len(placed)} rows")


def additions(path=None):
    """Rows a reviewer saw in a film frame and the survey lacks (data/survey_additions.csv; accuracy pass, 12 Dec
    2026): the survey's columns with final lap stations, plus `basis` (film time and what the frame shows). `merge`
    appends them after the station fixes, so they survive a re-merge; they are not shifted."""
    path = path or ROOT / "data/survey_additions.csv"
    if not path.exists():
        return []
    return [{k: v for k, v in r.items() if k != "basis"} for r in csv.DictReader(open(path, encoding="utf-8"))]


def station_fixes(path=None):
    """Hand-checked station corrections (data/survey_station_fixes.csv; accuracy pass, 12 Dec 2026).

    The placement above is good to about 20 m where a junction, bridge or footbridge anchors it; between anchors
    it follows a speed model and can sit 50-85 m out (Sulby village +50 m, Ginger Hall to Kerrowmoar -65 to -85 m,
    Lezayre Road -40 m), which put film buildings and edges beside the wrong mapped buildings. Each fix row gives
    a station as `merge` places it and the shift that lays a film feature on the mapped feature it shows (basis:
    film time, row stations, mapped stations). Between fix rows of one group the shift is linear; a shift of 0
    closes a group, so nothing outside the checked stretches moves. Returns shift(film, station)."""
    path = path or ROOT / "data/survey_station_fixes.csv"
    if not path.exists():
        return lambda film, s: 0.0
    by = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        by.setdefault(r["film"], []).append((float(r["station_m"]), float(r["shift_m"])))
    tabs = {f: np.array(sorted(v)).T for f, v in by.items()}

    def shift(film, s):
        d = 0.0
        for f in ("*", film):
            if f in tabs:
                xs, ys = tabs[f]
                d += float(np.interp(s, xs, ys, left=0.0, right=0.0))
        return d
    return shift


def apply_station_fixes(rows):
    """Moves each row's stations by station_fixes(); returns the number of rows moved."""
    shift, n = station_fixes(), 0
    for r in rows:
        moved = False
        for key in ("station_from_m", "station_to_m"):
            try:
                v = float(r[key])
            except (TypeError, ValueError):
                continue
            d = shift(r.get("film", ""), v)
            if abs(d) >= 0.5:
                r[key] = f"{v + d:.0f}"
                moved = True
        n += moved
    return n


def cmd_coverage(a):
    rows = list(csv.DictReader(open(ROOT / "data/roadside_survey.csv", encoding="utf-8")))
    with open(ROOT / "build/lap/centreline.csv") as f:
        lap = float(list(csv.DictReader(f))[-1]["station_m"])
    n = int(lap // 10) + 1
    for film in sorted({r["film"] for r in rows}) + ["both"]:
        for side in "LR":
            cov = np.zeros(n, bool)
            for r in rows:
                if r["kind"] != "edge" or r["side"] not in (side, "B") or (film != "both" and r["film"] != film):
                    continue
                a_, b_ = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                cov[int(a_ // 10):int(b_ // 10) + 1] = True
            print(f"{film:15s} {side}: edge surveyed for {100 * cov.mean():4.0f} % of 10 m cells")


PAINT_OUT = WORK / "paint_out"
PAINT_CONT = (("centre", "C"), ("edge", "L"), ("edge", "R"), ("yellow", "L"), ("yellow", "R"))


def cmd_paint(a):
    """Paint survey (docs/paint-survey.md): agents' rows -> data/road_paint_survey.csv.
    Agents give stations from the frame labels plus how far ahead the paint is. The labels came from
    place.csv; `merge` has since tightened the same film's timing on junctions and landmarks, so each station
    is moved by the same amount: label station -> film time (place.csv) -> merged station (the 2023 rows of
    data/roadside_survey.csv). Give-way rows then snap to the nearest mapped mouth on their side within 40 m."""
    film = PRIMARY
    pl = np.array([(float(r["station_m"]), float(r["t_s"]))
                   for r in csv.DictReader(open(WORK / film / "survey/place.csv"))])
    ts = sorted({(float(r["t_from_s"]), float(r["station_from_m"]))
                 for r in csv.DictReader(open(ROOT / "data/roadside_survey.csv", encoding="utf-8")) if r["film"] == film})
    mono = [ts[0]]
    for t_, s_ in ts[1:]:
        if t_ > mono[-1][0] and s_ >= mono[-1][1]:
            mono.append((t_, s_))
    mt, ms = np.array(mono).T

    def refine(s):
        t_ = float(np.interp(s, pl[:, 0], pl[:, 1]))
        return float(np.interp(t_, mt, ms)) if mt[0] <= t_ <= mt[-1] else s

    junc = [(float(r["station_m"]), r["side"], r["class"], r["name"])
            for r in csv.DictReader(open(ROOT / "build/lap/junctions.csv", encoding="utf-8"))]
    rows, files = [], sorted(glob.glob(str(PAINT_OUT / "*.csv")))
    for f in files:
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if not r.get("kind"):
                continue
            r["film"] = film
            r["prelim_from_m"], r["prelim_to_m"] = r["station_from_m"], r["station_to_m"]
            a_, b_ = refine(float(r["station_from_m"])), refine(float(r["station_to_m"] or r["station_from_m"]))
            r["snapped_to"] = ""
            if r["kind"] == "give_way" and r["side"] in "LR":
                k = [j for j in junc if j[1] == r["side"] and abs(j[0] - a_) <= 40]
                if k:
                    j = min(k, key=lambda j: abs(j[0] - a_))
                    b_, a_ = b_ + j[0] - a_, j[0]
                    r["snapped_to"] = f"{j[2]} {j[3]}".strip()
            r["station_from_m"], r["station_to_m"] = f"{a_:.0f}", f"{max(a_, b_):.0f}"
            rows.append(r)
    if not rows:
        sys.exit("paint: no agent output in work/paint_out")
    cols = ["station_from_m", "station_to_m", "kind", "side", "value", "colour", "confidence", "notes", "film",
            "t_from_s", "t_to_s", "prelim_from_m", "prelim_to_m", "snapped_to"]
    rows.sort(key=lambda r: (float(r["station_from_m"]), r["kind"], r["side"]))
    with open(ROOT / "data/road_paint_survey.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    shift = [float(r["station_from_m"]) - float(r["prelim_from_m"]) for r in rows]
    print(f"data/road_paint_survey.csv: {len(rows)} rows from {len(files)} stretches; re-placed by median "
          f"{np.median(np.abs(shift)):.0f} m (max {np.max(np.abs(shift)):.0f}); give-ways snapped "
          f"{sum(1 for r in rows if r['snapped_to'])} of {sum(1 for r in rows if r['kind'] == 'give_way' and r['side'] in 'LR')}")
    with open(ROOT / "build/lap/centreline.csv") as f:
        lap = float(list(csv.DictReader(f))[-1]["station_m"])
    n = int(lap // 10) + 1
    for kind, side in PAINT_CONT:
        cov, unc = np.zeros(n, bool), np.zeros(n, bool)
        for r in rows:
            if r["kind"] == kind and r["side"] == side:
                a_, b_ = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                (unc if r["value"] == "unclear" else cov)[int(a_ // 10):int(b_ // 10) + 1] = True
        print(f"paint {kind:6s} {side}: seen {100 * cov.mean():4.0f} %, unclear {100 * (unc & ~cov).mean():3.0f} % of 10 m cells")
    from collections import Counter
    c = Counter((r["kind"], r["value"]) for r in rows if (r["kind"], r["side"]) not in PAINT_CONT)
    print("points: " + ", ".join(f"{k}/{v} {m}" for (k, v), m in sorted(c.items())))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["place", "frames", "sheets", "merge", "coverage", "paint"])
    ap.add_argument("film", nargs="?", choices=list(FILMS))
    ap.add_argument("--window", nargs=2, type=float, metavar=("FROM_M", "TO_M"),
                    help="merge: re-place only the rows that now stand between these stations; keep the rest of the file")
    ap.add_argument("--fix-window", nargs=2, type=float, metavar=("FROM_M", "TO_M"),
                    help="merge: no re-placing; apply data/survey_station_fixes.csv to the file's rows that stand "
                         "between these stations (once per window)")
    ap.add_argument("--no-landmarks", dest="landmarks", action="store_false",
                    help="merge: anchor on junctions only (as before 11 Dec), to compare the residuals")
    a = ap.parse_args()
    globals()["cmd_" + a.cmd](a)


if __name__ == "__main__":
    main()
