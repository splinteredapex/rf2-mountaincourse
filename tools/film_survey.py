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
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
STEP = 20.0                    # metres of lap between frames
SHEET = 6                      # frames to a sheet (3 x 2)
FILMS = {"video_2023": "tt2023_raw.mp4", "video_harrison": "harrison_raw.mp4"}
OUT = WORK / "survey_out"      # one CSV per agent stretch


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


def cmd_merge(a):
    """Agents' rows -> data/roadside_survey.csv, stations re-placed from matched junctions."""
    rows = []
    for f in sorted(glob.glob(str(OUT / "*.csv"))):
        film = os.path.basename(f).split("__")[0]
        for r in csv.DictReader(open(f, encoding="utf-8")):
            r["film"] = film
            rows.append(r)
    if not rows:
        sys.exit("merge: no agent output in work/survey_out")
    junc = [(float(r["station_m"]), r["side"]) for r in csv.DictReader(open(ROOT / "build/lap/junctions.csv"))]
    jst = np.array([j[0] for j in junc])
    model = lap_model()
    placed = []
    for film in sorted({r["film"] for r in rows}):
        fr = [r for r in rows if r["film"] == film]
        anc = list(map(tuple, anchors(film)))
        # junction mouths the survey saw: (film time, side, prelim station) -> nearest map junction on that side
        seen = sorted((float(r["t_from_s"]), r["side"], float(r["station_from_m"]))
                      for r in fr if r.get("kind") == "opening" and r.get("value", "").startswith("junction"))
        extra, last_t, last_s = [], -1, -1
        for t_, side, s_ in seen:
            k = [i for i, (js, jsd) in enumerate(junc) if jsd == side and abs(js - s_) < 100]
            if not k:
                continue
            js = min((junc[i][0] for i in k), key=lambda x: abs(x - s_))
            if js > last_s + 30 and t_ > last_t + 0.3:
                extra.append((js, t_)); last_s, last_t = js, t_
        anc2 = np.array(sorted(set(anc) | set(extra)))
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
        print(f"merge {film}: {len(fr)} rows, anchors {len(anc)} + {len(extra)} from junctions "
              f"(median spacing {np.median(np.diff(anc2[:, 0])):.0f} m)")
    cols = ["station_from_m", "station_to_m", "side", "kind", "value", "height", "setback", "notes", "confidence",
            "film", "t_from_s", "t_to_s"]
    placed.sort(key=lambda r: (float(r["station_from_m"]), r["side"], r["kind"]))
    with open(ROOT / "data/roadside_survey.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(placed)
    print(f"data/roadside_survey.csv: {len(placed)} rows")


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["place", "frames", "sheets", "merge", "coverage"])
    ap.add_argument("film", nargs="?", choices=list(FILMS))
    a = ap.parse_args()
    globals()["cmd_" + a.cmd](a)


if __name__ == "__main__":
    main()
