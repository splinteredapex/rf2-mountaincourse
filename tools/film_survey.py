"""Continuous roadside survey from the onboard films (CLAUDE.md rule, Chris 11 Dec 2026). docs/film-survey.md.

    python tools/film_survey.py place  video_2023        # film time for every 20 m of lap, from the anchors
    python tools/film_survey.py frames video_2023        # one frame per 20 m (work/<film>/survey/frames)
    python tools/film_survey.py sheets video_2023        # six frames to a sheet, about 120 m of lap each
    python tools/film_survey.py ingest                   # new agents' rows (work/) -> the survey files, then merge
    python tools/film_survey.py merge [--dry-run]        # every row placed again from its film time; map check
    python tools/film_survey.py check                    # the map check alone
    python tools/film_survey.py coverage                 # how much of each side the survey covers
    python tools/film_survey.py baseline video_2023      # freeze the placement as the film's baseline (rare)
    python tools/film_survey.py frame video_2023 55360 [55420 ...] [--grab out_dir] [--index]
                                                         # the frame where the bike really is at a station

**Frame file names are labels, not stations** (review-v0.18.0, section 5): `frames/s_NNNNN.jpg` is named by `place`
(hand anchors and the AI's speed), and the checked alignment puts the bike a median 32 m (worst 216 m) elsewhere.
Never open `s_<station>.jpg` by hand to compare a place: use `frame` (or `frame_at()` from Python), which goes
station -> film time through the Alignment (as film_check.py does) and returns the nearest frame on disk, its true
station, or with `--grab` the exact frame cut from the film at that time. `--index` writes
work/<film>/survey/frames_true.csv (label, film time, true station, error) for every frame on disk.

Frames and sheets stay in work/ (film frames are never committed). `place` gives the frame labels only: between two
hand anchors of work/<film>/anchors.csv the film time follows the AI's speed profile (build/lap/ai_line.csv), so a
label can be 20-190 m from where the bike is. The rows' stations come from `merge`: one alignment model per film
(class Alignment: data/film_alignment.csv corrected by the checked anchors of data/film_anchors.csv), applied to
data/roadside_survey.csv and data/road_paint_survey.csv alike, and checked against the map on every run
(pipeline/survey_alignment.py, also run by every build).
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
FILMS = {"video_2023": "tt2023_raw.mp4", "video_harrison": "harrison_raw.mp4",
         "video_car2022": "car2022_raw.mp4"}   # road car, open roads, April 2022 (docs/film-2022-car.md)
# per film: metres of lap between frames, frames to a sheet, sheet columns. The 2022 road-car film is slow (about
# 65 km/h) and sharp, so it is cut every 10 m; twelve frames (4 x 3) still make about 120 m a sheet.
FILM_STEP = {"video_car2022": 10.0}
FILM_SHEET = {"video_car2022": (12, 4)}
# Films whose time between anchors is a straight line (steady speed), not the AI's speed profile: a road car at
# about 65 km/h holds its speed where a race bike would brake and accelerate 3:1, and it stops in traffic, which no
# speed model knows; so its anchors are dense (median 430 m apart) and bracket every stop (docs/film-2022-car.md).
STEADY = {"video_car2022"}
OUT = WORK / "survey_out"            # one CSV per agent stretch
PAINT_OUT = WORK / "paint_out"
ROAD_CLASSES = {"trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street"}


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
    anc = anchors(a.film)
    step = FILM_STEP.get(a.film, STEP)
    # A film with its own step keeps the last anchor's station as a frame too (car2022: 0-59,870 m inclusive).
    st = np.arange(anc[0, 0], anc[-1, 0] + (step / 2 if a.film in FILM_STEP else 0), step)
    if a.film in STEADY:
        t = np.interp(st, anc[:, 0], anc[:, 1])
    else:
        t = time_at(st, anc, lap_model())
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
    per, cols = FILM_SHEET.get(a.film, (SHEET, 3))
    W, H = (800, 450) if cols == 3 else (640, 360)
    n = 0
    for k in range(0, len(files), per):
        group = files[k:k + per]
        img = Image.new("RGB", (cols * W, -(-per // cols) * (H + 26)), "black")
        dr = ImageDraw.Draw(img)
        for j, f in enumerate(group):
            s_ = int(os.path.basename(f)[2:7])
            x, y = (j % cols) * W, (j // cols) * (H + 26)
            img.paste(Image.open(f).resize((W, H)), (x, y + 26))
            dr.text((x + 6, y + 6), f"frame {j + 1}   station ~{s_} m   film {plan.get(s_, 0):.1f} s", fill="yellow")
        s0 = int(os.path.basename(group[0])[2:7])
        img.save(sh / f"sheet_{s0:05d}.jpg", quality=86)
        n += 1
    print(f"{a.film}: {n} sheets to {sh}")


EDGES = ["stone_wall", "rendered_wall", "brick_wall", "sod_bank", "hedge_bank", "hedge", "fence_post_wire",
         "fence_timber", "railings", "armco", "barrier_temp", "building_front", "garden_wall_low", "rock_cutting",
         "bridge_parapet", "trees_no_boundary", "open_grass", "open_moor", "pavement_only", "unclear"]

PRIMARY = "video_2023"          # clearest view of both sides (pilot 11 Dec); the paint survey was read from it
SURVEY = ROOT / "data/roadside_survey.csv"
PAINT = ROOT / "data/road_paint_survey.csv"
RACEDAY = ROOT / "data/raceday_survey.csv"      # people, marshals, race barriers by type, flags, race furniture
RACEDAY_OUT = WORK / "raceday_out"              # one CSV per agent stretch (docs/film-survey.md, "Race day")
ALIGN = ROOT / "data/film_alignment.csv"
ANCHORS = ROOT / "data/film_anchors.csv"
HOLDS = ROOT / "data/paint_survey_holds.csv"
SURVEY_COLS = ["station_from_m", "station_to_m", "side", "kind", "value", "height", "setback", "notes", "confidence",
               "film", "t_from_s", "t_to_s"]
PAINT_COLS = ["station_from_m", "station_to_m", "kind", "side", "value", "colour", "confidence", "notes", "film",
              "t_from_s", "t_to_s", "prelim_from_m", "prelim_to_m", "snapped_to"]
SECTORS = (("s1 Grandstand-Ballacraine", -1e9, 12264.0), ("s2 Ballacraine-Ballaugh", 12264.0, 27450.0),
           ("s3 Ballaugh-Ramsey", 27450.0, 38460.0), ("s4 Ramsey-Grandstand", 38460.0, 1e9))
UNUSED = {"candidate"}          # anchor sources recorded but not applied


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


class Alignment:
    """One film's station for every film time: the one alignment model (12 Dec 2026).

    base(t): the knots of data/film_alignment.csv (film time, frame-label station, station), joined by straight
    lines. It is the placement as it stood when it was frozen: a speed model between hand anchors and matched
    junctions, then the four sectors' corrections. ESTIMATED between anchors.
    Anchors (data/film_anchors.csv: film time and the station the bike is at, checked against the map) are
    authoritative: each one's difference from base is spread in a straight line to the next anchor either side,
    so station(t) = base(t) + d(t) passes through every anchor and a new anchor moves only the rows between its
    neighbours. Past the first and last anchor the difference is held. The result must run forwards: an anchor
    that makes the film go backwards stops the merge and is named."""

    def __init__(self, film, anchors=True):
        k = sorted((float(r["video_s"]), float(r["label_m"]), float(r["station_m"]))
                   for r in read_csv(ALIGN) if r["film"] == film)
        if len(k) < 2:
            sys.exit(f"alignment: no knots for {film} in {ALIGN.name} (tools/film_survey.py baseline {film})")
        self.film = film
        self.t, self.label, self.base = (np.array(c) for c in zip(*k))
        self.anchors = []
        if anchors and ANCHORS.exists():
            self.anchors = sorted((float(r["video_s"]), float(r["station_m"]), r.get("source", ""), r.get("evidence", ""))
                                  for r in read_csv(ANCHORS)
                                  if r["film"] == film and r.get("source") not in UNUSED and (r.get("station_m") or "").strip())
        self.at = np.array([a[0] for a in self.anchors])
        self.ad = np.array([a[1] for a in self.anchors]) - np.interp(self.at, self.t, self.base) if self.anchors else np.array([])
        grid = np.unique(np.r_[self.t, self.at])
        s = self.station(grid)
        back = np.where(np.diff(s) < -5.0)[0]          # a flat spot of the baseline may dip a metre or two
        if len(back):
            i = int(back[0])
            near = [f"{a[0]:.1f} s = {a[1]:.0f} m ({a[2]})" for a in self.anchors if abs(a[0] - grid[i]) < 15.0]
            sys.exit(f"alignment {film}: the film runs backwards at {grid[i]:.1f} s ({s[i]:.0f} m then {s[i + 1]:.0f} m). "
                     f"Anchors within 15 s: {'; '.join(near) or 'none'}. One of them is wrong.")

    def shift(self, t):
        return np.interp(t, self.at, self.ad) if len(self.at) else np.zeros_like(np.asarray(t, float))

    def station(self, t):
        t = np.asarray(t, float)
        return np.interp(t, self.t, self.base) + self.shift(t)

    def time_of_label(self, label):
        """Film time of a frame label (the stations printed on the survey sheets, tools/film_survey.py place)."""
        return np.interp(np.asarray(label, float), self.label, self.t)

    def time_at(self, station):
        """Film time at a lap station (the inverse of station())."""
        g = np.unique(np.r_[self.t, self.at])
        return np.interp(np.asarray(station, float), np.maximum.accumulate(self.station(g)), g)


def paint_hold(film):
    """data/paint_survey_holds.csv: metres by which paint rows are kept away from where the film's timing puts them,
    by film time (straight lines between rows, zero outside). See docs/film-survey.md: stretches whose paint was
    not moved when the roadside survey was."""
    k = sorted((float(r["video_s"]), float(r["hold_m"])) for r in read_csv(HOLDS) if r["film"] == film) \
        if HOLDS.exists() else []
    if not k:
        return lambda t: 0.0
    ht, hv = np.array(k).T
    return lambda t: float(np.interp(t, ht, hv, left=0.0, right=0.0))


def additions(path=None, extra=("basis",)):
    """Rows a reviewer saw in a film frame and the survey lacks (data/survey_additions.csv for the roadside,
    data/paint_survey_additions.csv for the paint; accuracy pass, 12 Dec 2026): the survey's columns with final
    lap stations, plus `basis` (film time and what the frame shows). `merge` keeps them where they are."""
    path = path or ROOT / "data/survey_additions.csv"
    if not path.exists():
        return []
    return [{k: v for k, v in r.items() if k not in extra} for r in read_csv(path)]


def row_key(r, cols):
    return tuple((r.get(c) or "") for c in cols)


ADD_KEY = ("film", "t_from_s", "t_to_s", "side", "kind", "value", "notes")


def split_additions(rows, add):
    """Rows of a survey file without the additions (which are re-appended as they stand in their own file)."""
    drop = {}
    for r in add:
        drop[row_key(r, ADD_KEY)] = drop.get(row_key(r, ADD_KEY), 0) + 1
    out = []
    for r in rows:
        k = row_key(r, ADD_KEY)
        if drop.get(k):
            drop[k] -= 1
        else:
            out.append(r)
    return out


def place_survey(rows, models):
    for r in rows:
        m = models[r["film"]]
        r["station_from_m"] = f"{float(m.station(float(r['t_from_s']))):.0f}"
        r["station_to_m"] = f"{float(m.station(float(r.get('t_to_s') or r['t_from_s']))):.0f}"


def place_paint(rows, models, junc):
    """Paint rows give stations from the frame labels plus how far ahead the paint is (prelim_*): label -> film time
    -> station, plus any hold. Give-way rows then snap to the nearest mapped mouth on their side within 40 m; with
    no junction list (no build/lap) a row already snapped stays on its mouth."""
    holds = {f: paint_hold(f) for f in models}
    for r in rows:
        m, h = models[r["film"]], holds[r["film"]]
        ta = float(m.time_of_label(float(r["prelim_from_m"])))
        tb = float(m.time_of_label(float(r["prelim_to_m"] or r["prelim_from_m"])))
        a_, b_ = float(m.station(ta)) + h(ta), float(m.station(tb)) + h(tb)
        if r["kind"] == "give_way" and r["side"] in ("L", "R"):
            if junc is None:
                if r.get("snapped_to"):
                    continue
            else:
                r["snapped_to"] = ""
                k = [j for j in junc if j[1] == r["side"] and abs(j[0] - a_) <= 40]
                if k:
                    j = min(k, key=lambda j: abs(j[0] - a_))
                    b_, a_ = b_ + j[0] - a_, j[0]
                    r["snapped_to"] = f"{j[2]} {j[3]}".strip()
        r["station_from_m"], r["station_to_m"] = f"{a_:.0f}", f"{max(a_, b_):.0f}"


def moved_report(name, before, after):
    """How far each row moved in this merge, per sector (by the row's station before)."""
    d = np.array([[float(b["station_from_m"]), float(a["station_from_m"]) - float(b["station_from_m"]),
                   float(a["station_to_m"]) - float(b["station_to_m"])] for b, a in zip(before, after)])
    print(f"{name}: {len(d)} rows re-placed; moved more than 1 m: {int((np.abs(d[:, 1:]).max(axis=1) > 1).sum())}")
    for sec, lo, hi in SECTORS:
        k = (d[:, 0] >= lo) & (d[:, 0] < hi)
        if k.any():
            m = np.abs(d[k, 1:]).max(axis=1)
            print(f"  {sec}: {int(k.sum())} rows, moved median {np.median(m):.1f} m, 95th percentile "
                  f"{np.percentile(m, 95):.1f} m, max {m.max():.0f} m, over 3 m {int((m > 3).sum())}")
    return d


def map_side():
    """Junction mouths and mapped footprints of the last full-lap build, for the snap and the check."""
    sys.path.insert(0, str(ROOT / "pipeline"))
    import survey_alignment
    b = ROOT / "build/lap"
    if not (b / "junctions.csv").exists() or not (b / "centreline.csv").exists():
        return survey_alignment, None, None
    junc, bld, _, _ = survey_alignment.map_from_build(b, ROOT)
    return survey_alignment, junc, bld


def cmd_merge(a):
    """Every row of data/roadside_survey.csv and data/road_paint_survey.csv placed again from its film time, by the
    one alignment model (class Alignment), then checked against the map. The files' own rows are the source: nothing
    is read from work/. Reports how far rows moved, per sector; with nothing changed in data/film_alignment.csv,
    data/film_anchors.csv or the holds, nothing moves."""
    rows = split_additions(read_csv(SURVEY), additions())
    models = {f: Alignment(f) for f in sorted({r["film"] for r in rows})}
    for f, m in models.items():
        src = {}
        for x in m.anchors:
            src[x[2]] = src.get(x[2], 0) + 1
        print(f"merge {f}: {len(m.t)} baseline knots, {len(m.anchors)} anchors "
              f"({', '.join(f'{v} {k}' for k, v in sorted(src.items())) or 'none'}); "
              f"anchors off the baseline by more than 1 m: {int((np.abs(m.ad) > 1).sum()) if len(m.ad) else 0}"
              + (f", most {np.abs(m.ad).max():.0f} m" if len(m.ad) else ""))
    before = [dict(r) for r in rows]
    place_survey(rows, models)
    moved_report(SURVEY.name, before, rows)
    add = additions()
    out = sorted(rows + add, key=lambda r: (float(r["station_from_m"]), r["side"], r["kind"]))
    sa, junc, bld = map_side()
    if junc is None:
        print("merge: no build/lap (junctions.csv, centreline.csv): give-ways keep their mouths and the map check "
              "is NOT run here; it runs in the next build")
    prow = split_additions(read_csv(PAINT), additions(ROOT / "data/paint_survey_additions.csv")) if PAINT.exists() else []
    if prow:
        pbefore = [dict(r) for r in prow]
        place_paint(prow, models, junc)
        moved_report(PAINT.name, pbefore, prow)
        padd = additions(ROOT / "data/paint_survey_additions.csv")
        pout = sorted(prow + padd, key=lambda r: (float(r["station_from_m"]), r["kind"], r["side"]))
    rd = read_csv(RACEDAY) if RACEDAY.exists() else []
    if rd:                                               # the race-day rows ride on the same model
        for f in sorted({r["film"] for r in rd} - set(models)):
            models[f] = Alignment(f)
        rbefore = [dict(r) for r in rd]
        place_survey(rd, models)
        moved_report(RACEDAY.name, rbefore, rd)
        rd.sort(key=lambda r: (float(r["station_from_m"]), r["side"], r["kind"]))
    failed = []
    if junc is not None:
        _, failed = sa.check(out, junc, bld, out_csv=ROOT / "build/lap/survey_alignment.csv")
        print("survey alignment: build/lap/survey_alignment.csv")
    if getattr(a, "dry_run", False):
        print("merge --dry-run: nothing written")
    else:
        write_csv(SURVEY, SURVEY_COLS, out)
        print(f"{SURVEY.name}: {len(out)} rows ({len(add)} from data/survey_additions.csv, kept where they are)")
        if rd:
            write_csv(RACEDAY, SURVEY_COLS, rd)
            print(f"{RACEDAY.name}: {len(rd)} rows")
        if prow:
            write_csv(PAINT, PAINT_COLS, pout)
            print(f"{PAINT.name}: {len(pout)} rows ({len(padd)} from data/paint_survey_additions.csv); give-ways on a "
                  f"mapped mouth {sum(1 for r in pout if r.get('snapped_to'))}")
    if failed:
        sys.exit(2)


def cmd_check(a):
    """The map check alone (as in merge and in every build), on the files as they stand."""
    sa, junc, bld = map_side()
    if junc is None:
        sys.exit("check: no build/lap/junctions.csv and centreline.csv; build the lap first")
    _, failed = sa.check(read_csv(SURVEY), junc, bld, out_csv=ROOT / "build/lap/survey_alignment.csv")
    if failed:
        sys.exit(2)


def cmd_ingest(a):
    """New agent rows (work/survey_out/<film>__*.csv, work/paint_out/*.csv) added to the two survey files, then
    `merge`. A row already in the file (same film, times, side and kind) is left as the file has it."""
    key = ("film", "t_from_s", "t_to_s", "side", "kind")
    have = read_csv(SURVEY) if SURVEY.exists() else []
    seen, n = {row_key(r, key) for r in have}, 0
    for f in sorted(glob.glob(str(OUT / "*.csv"))):
        film = os.path.basename(f).split("__")[0]
        for r in read_csv(f):
            r["film"] = film
            # one stretch (2023, 29.4-34.9 km; review-v16p 9) wrote the confidence as a "med|" prefix on the notes
            # and, where height and setback were left out, the setback in the confidence column
            m_ = re.match(r"(high|med|low)\|\s*(.*)", r.get("notes") or "", re.S)
            if m_ and r.get("confidence") not in ("high", "med", "low"):
                if r.get("confidence") and not r.get("setback"):
                    r["setback"] = r["confidence"]
                r["confidence"], r["notes"] = m_.group(1), m_.group(2)
            if row_key(r, key) not in seen:
                have.append(r)
                n += 1
    write_csv(SURVEY, SURVEY_COLS, have)
    rhave = read_csv(RACEDAY) if RACEDAY.exists() else []
    rkey = ("film", "t_from_s", "t_to_s", "side", "kind", "value")
    seen, rn = {row_key(r, rkey) for r in rhave}, 0
    extra = os.environ.get("RACEDAY_OUT_EXTRA")          # a second folder of stretch files, if an agent could not write to work/
    for f in sorted(glob.glob(str(RACEDAY_OUT / "*.csv")) + (glob.glob(os.path.join(extra, "*.csv")) if extra else [])):
        film = os.path.basename(f).split("__")[0]
        for r in csv.DictReader(open(f, encoding="utf-8-sig", newline="")):
            if not r.get("kind") or not r.get("t_from_s"):
                continue
            r = {k: (v or "").strip() for k, v in r.items() if k}
            r["film"] = film
            r["t_to_s"] = r.get("t_to_s") or r["t_from_s"]
            if r.get("confidence") not in ("high", "med", "low"):
                r["confidence"] = "low"
            if row_key(r, rkey) not in seen:
                seen.add(row_key(r, rkey))
                rhave.append(r)
                rn += 1
    if rhave:
        write_csv(RACEDAY, SURVEY_COLS, rhave)
        print(f"ingest: {rn} race-day rows added from work/raceday_out")
    pkey = ("film", "t_from_s", "t_to_s", "side", "kind", "prelim_from_m")
    phave = read_csv(PAINT) if PAINT.exists() else []
    seen, pn = {row_key(r, pkey) for r in phave}, 0
    for f in sorted(glob.glob(str(PAINT_OUT / "*.csv"))):
        for r in read_csv(f):
            if not r.get("kind"):
                continue
            r["film"] = PRIMARY
            r["prelim_from_m"], r["prelim_to_m"] = r["station_from_m"], r["station_to_m"]
            if row_key(r, pkey) not in seen:
                r["snapped_to"] = ""
                phave.append(r)
                pn += 1
    write_csv(PAINT, PAINT_COLS, phave)
    print(f"ingest: {n} roadside rows and {pn} paint rows added from work/")
    cmd_merge(a)


def cmd_baseline(a):
    """Freezes the placement the survey has now as the film's baseline (data/film_alignment.csv): one knot per
    frame label (work/<film>/survey/place.csv, every 20 m) with the station the file's rows have at that film time,
    plus a knot wherever straight lines between those would miss a row by more than 1 m. Run on 12 Dec 2026, when
    the four accuracy passes had each corrected their sector by a method of their own and a merge from scratch no
    longer gave the committed file. After it every anchor of the film lies on the baseline, so run it only to take
    in a newly surveyed film or stretch; corrections go in data/film_anchors.csv."""
    film = a.film or sys.exit("baseline: name the film")
    rows = [r for r in split_additions(read_csv(SURVEY), additions()) if r["film"] == film]
    if not rows:                     # a new film, not yet surveyed: the frame plan itself (labels are stations)
        pl = sorted((float(r["t_s"]), float(r["station_m"])) for r in read_csv(WORK / film / "survey/place.csv"))
        keep = [r for r in read_csv(ALIGN) if r["film"] != film] if ALIGN.exists() else []
        keep += [{"film": film, "video_s": f"{t:.2f}", "label_m": f"{s_:.1f}", "station_m": f"{s_:.1f}"} for t, s_ in pl]
        write_csv(ALIGN, ["film", "video_s", "label_m", "station_m"], keep)
        print(f"baseline {film}: no survey rows yet; {len(pl)} knots from work/{film}/survey/place.csv "
              f"(label = station: the frames are named by where the car is)")
        return
    by = {}
    for r in rows:
        by.setdefault(float(r["t_from_s"]), []).append(float(r["station_from_m"]))
        by.setdefault(float(r.get("t_to_s") or r["t_from_s"]), []).append(float(r["station_to_m"]))
    ts = np.array(sorted(by))
    ss = np.maximum.accumulate(np.array([np.median(by[t]) for t in ts]))
    pl = np.array([(float(r["t_s"]), float(r["station_m"])) for r in read_csv(WORK / film / "survey/place.csv")])
    pl = pl[np.argsort(pl[:, 0])]
    kt = list(pl[:, 0])
    if ts[0] < kt[0]:
        kt.insert(0, ts[0])
    if ts[-1] > kt[-1]:
        kt.append(ts[-1])
    kt = np.array(kt)
    while True:
        ks = np.interp(kt, ts, ss)
        err = np.abs(np.interp(ts, kt, ks) - ss)
        seg = np.searchsorted(kt, ts)                       # the worst row time of each span becomes a knot
        add = [ts[np.where(seg == g)[0][np.argmax(err[seg == g])]] for g in np.unique(seg[err > 1.0])]
        new = np.unique(np.r_[kt, add])
        if len(new) == len(kt):
            break
        kt = new
    # an anchor the rows already agree with (within 3 m) becomes a knot, so it lies on the baseline exactly
    n_anc = 0
    for r in (read_csv(ANCHORS) if ANCHORS.exists() else []):
        if r["film"] != film or r.get("source") in UNUSED or not (r.get("station_m") or "").strip():
            continue
        t_, s_ = float(r["video_s"]), float(r["station_m"])
        i = int(np.searchsorted(kt, t_))
        if abs(float(np.interp(t_, kt, ks)) - s_) <= 3.0 and 0 < i < len(kt) and ks[i - 1] <= s_ <= ks[min(i, len(kt) - 1)] \
                and not np.isclose(kt, t_, atol=0.005).any():
            kt, ks = np.insert(kt, i, t_), np.insert(ks, i, s_)
            n_anc += 1
    err = np.abs(np.interp(ts, kt, ks) - ss)
    lab = np.interp(kt, pl[:, 0], pl[:, 1])                 # held at the ends: no label before the first frame
    keep = [r for r in read_csv(ALIGN) if r["film"] != film] if ALIGN.exists() else []
    keep += [{"film": film, "video_s": f"{t:.2f}", "label_m": f"{l_:.1f}", "station_m": f"{s:.1f}"}
             for t, l_, s in zip(kt, lab, ks)]
    write_csv(ALIGN, ["film", "video_s", "label_m", "station_m"], keep)
    print(f"baseline {film}: {len(kt)} knots ({len(pl)} frame labels, {n_anc} anchors, {len(kt) - len(pl) - n_anc} others) from {len(rows)} rows "
          f"at {len(ts)} film times; rows off the knots: max {err.max():.1f} m")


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


def frame_at(film, station, align=None):
    """The film frame where the bike really is at a lap station (review-v0.18.0 section 5; 0.19.0).
    station -> film time through the checked Alignment (data/film_alignment.csv + data/film_anchors.csv), then the
    nearest survey frame on disk by film time. Returns a dict: t_s (film time at the station), file (nearest frame,
    or None), label (its file-name station), frame_t_s, frame_station_m (where the bike really is in that frame) and
    off_m (frame_station_m - station). The file name's station is NOT where the frame was taken."""
    al = align or Alignment(film)
    t = float(al.time_at(station))
    place = WORK / film / "survey/place.csv"
    out = {"film": film, "station_m": float(station), "t_s": round(t, 2), "file": None, "label": None,
           "frame_t_s": None, "frame_station_m": None, "off_m": None}
    if not place.exists():
        return out
    rows = [(float(r["station_m"]), float(r["t_s"])) for r in csv.DictReader(open(place))]
    rows = [r for r in rows if (WORK / film / "survey/frames" / f"s_{int(r[0]):05d}.jpg").exists()] or rows
    lab, ft = min(rows, key=lambda r: abs(r[1] - t))
    fs_ = float(al.station(ft))
    f = WORK / film / "survey/frames" / f"s_{int(lab):05d}.jpg"
    out.update(file=str(f) if f.exists() else None, label=int(lab), frame_t_s=round(ft, 2),
               frame_station_m=round(fs_, 1), off_m=round(fs_ - float(station), 1))
    return out


def grab(film, t, path):
    """Cut the film's frame at time t (s) to path (960 x 540 JPEG, as the survey frames)."""
    import cv2
    cap = cv2.VideoCapture(str(WORK / film / FILMS[film]))
    cap.set(cv2.CAP_PROP_POS_MSEC, float(t) * 1000.0)
    ok, img = cap.read()
    if not ok:
        return None
    img = cv2.resize(img, (960, 540), interpolation=cv2.INTER_AREA)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return str(path)


def cmd_frame(a):
    film = a.film or "video_2023"
    al = Alignment(film)
    if a.index:
        rows = [(float(r["station_m"]), float(r["t_s"])) for r in csv.DictReader(open(WORK / film / "survey/place.csv"))]
        out = WORK / film / "survey/frames_true.csv"
        with open(out, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["label_m", "file", "t_s", "true_station_m", "label_error_m"])
            for lab, t in rows:
                fn = f"s_{int(lab):05d}.jpg"
                if (WORK / film / "survey/frames" / fn).exists():
                    st = float(al.station(t))
                    w.writerow([int(lab), fn, f"{t:.2f}", f"{st:.1f}", f"{lab - st:.1f}"])
        print(f"{film}: true stations of the frames on disk -> {out}")
    for s_ in a.stations:
        r = frame_at(film, s_, al)
        line = (f"{film} {s_:.0f} m: film {r['t_s']:.2f} s; nearest frame {r['file'] and Path(r['file']).name} "
                f"(taken at {r['frame_station_m']} m, {r['off_m']:+.0f} m)")
        if a.grab:
            g = grab(film, r["t_s"], Path(a.grab) / f"{film}_at_{int(round(s_)):05d}.jpg")
            line += f"; exact frame -> {g}"
        print(line)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["place", "frames", "sheets", "ingest", "merge", "check", "coverage", "baseline",
                                    "frame"])
    ap.add_argument("film", nargs="?", choices=list(FILMS))
    ap.add_argument("stations", nargs="*", type=float, help="frame: lap stations (m)")
    ap.add_argument("--grab", default=None, help="frame: also cut the exact frame at each station into this folder")
    ap.add_argument("--index", action="store_true", help="frame: write work/<film>/survey/frames_true.csv")
    ap.add_argument("--dry-run", action="store_true", help="merge: report and check, write nothing")
    a = ap.parse_args()
    globals()["cmd_" + a.cmd](a)


if __name__ == "__main__":
    main()
