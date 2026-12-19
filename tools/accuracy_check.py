"""Course accuracy: what the films saw beside the road against what the build actually placed.

    python tools/accuracy_check.py build/lap [--out build/lap/accuracy]

Reads data/roadside_survey.csv (the per-side film survey, 10 m stations) and the built OBJ meshes (not the
generators' intent: the vertices of every wall, hedge, bank, fence, barrier and building object). For every 10 m
station and side the film says one of: hedge, wall, bank, fence, barrier, open, building front, trees, rock. The build
is read the same way: the nearest edge object of each class within 12 m of the road edge. Verdicts:

    agree    the class the film saw is there, at about the film's setback
    wrong    something else stands where the film saw it (e.g. hedge where the film shows a stone wall)
    missing  nothing within reach where the film saw an edge
    extra    an edge stands where the film saw open ground
    far      the right class, but further back than the film's setback allows

Which film row speaks for a station is ranked as the generator ranks it (pipeline/scenery.py _survey_edges): the
2023 film at high, then med confidence, the 2025 film at high, then med, then a low-confidence 2023 row; a
low-confidence 2025 row counts only where nothing else covers the station (12 Dec: the last row in the file used to
win, so a "side hidden" 2025 row could overrule a clear 2023 one). A film bank or rock cutting also agrees where
the ground itself rises at the roadside (0.6 m or more within 8 m of the edge, read from the Verge and Terrain
meshes): on the Mountain the "bank" is the hillside, and the generator rightly draws no free-standing bank in
front of it (built column: hillside@rise).

Buildings: a film building row agrees if a building object stands on that side within its span (30 m either
way along the road: the film sees a building ahead of the camera) and 45 m.
Writes <out>.csv (one row per station and side), <out>_runs.csv (runs of 30 m or more not agreeing, longest first)
and prints the score per sector and per kilometre. Seen = the film rows; the build side is measured from its meshes.
"""
import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from material_classes import Unclassified, edge_class  # noqa: E402

BIN = 10.0
REACH = 12.0

EDGE_CLASS = {
    "hedge": "hedge", "hedge_bank": "hedge", "hedges_both": "hedge",
    "stone_wall": "wall", "garden_wall_low": "wall", "rendered_wall": "wall", "brick_wall": "wall",
    "bridge_parapet": "wall",
    "sod_bank": "bank",
    "fence_timber": "fence", "fence_post_wire": "fence", "railings": "fence", "armco": "fence",
    "barrier_temp": "barrier",
    "open_grass": "open", "open": "open", "open_moor": "open", "pavement_only": "open", "none": "open",
    "car_park": "open", "layby": "open",
    "rock_cutting": "rock", "trees_close": "trees", "building_front": "building",
}
# what may stand for what: a hedge on a bank is built as bank + hedge; trees close is met by trees or hedge
COMPATIBLE = {
    "hedge": {"hedge", "bank"}, "wall": {"wall", "blocks"}, "bank": {"bank", "hedge"}, "fence": {"fence"},
    "barrier": {"barrier", "blocks"}, "rock": {"rock", "bank", "wall"}, "trees": {"trees", "hedge"},
    "building": {"building", "wall"},
}
RANK = {("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3,
        ("video_harrison", "med"): 2, ("video_2023", "low"): 1}
SETBACK_MAX = {"0-1": 1.5, "0": 1.0, "1": 1.5, "2": 2.5, "3": 3.5, "1-3": 3.5, "3-5": 5.5, "5+": 12.0, "": 6.0}
SECTORS = [(0, 12300, "Grandstand - Ballacraine"), (12300, 27500, "Ballacraine - Ballaugh"),
           (27500, 38500, "Ballaugh - Ramsey"), (38500, 61000, "Ramsey - Grandstand (Mountain)")]


def built_class(prefix, mat):
    """The edge class of one built object (tools/material_classes.py edge_class), None if it is not an edge."""
    return edge_class(prefix, mat)[0]


RANK = {("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3,
        ("video_harrison", "med"): 2, ("video_2023", "low"): 1}
# the 2022 road car below the newer films (pipeline/scenery.py CAR2022_RANK; car2022 merge, 15 Dec), as the generator
from film_survey import with_car2022  # noqa: E402
RANK = with_car2022(RANK, ROOT)
RACE_BARRIER = {("video_2023", "high"), ("video_2023", "med"), ("video_harrison", "high"), ("video_harrison", "med")}
RISE_M = 0.6                   # ground this much above the road within RISE_REACH of the edge is a bank
RISE_REACH = 8.0




def pit_exit_allowance():
    """(from_m, to_m, side, metres) by which a film row's set-back is widened along the start-line wall: the pit exit
    lane (config/course.yaml sections.lap.pit.exit_lane, 4 m) lies between the road and the wall there (SEEN 2023
    14.06 s: the lane, then the wall), but the film rows log the wall at setback "1" (1.5 m), so 0.30.0's wall at 4.7 m
    counted as five `far` regressions at 0-40 L (review-v0.30.0 tooling gap 1). Over the wall's stretch
    (config/track.yaml grandstand.exit_wall) the allowance is the lane's width + the wall's beyond_strip_m. None when
    either is off or the config is unreadable."""
    try:
        import yaml
        co = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8")) or {}
        tr = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8")) or {}
    except Exception:                                 # noqa: BLE001
        return None
    pit = ((co.get("sections") or {}).get("lap") or {}).get("pit") or {}
    xl = pit.get("exit_lane") or {}
    xw = ((tr.get("grandstand") or {}).get("exit_wall")) or {}
    if not (xl.get("enabled", False) and xw.get("enabled", False)):
        return None
    side = "L" if str(pit.get("side", "left")).lower().startswith("l") else "R"
    return (float(xw.get("from_m", 0.0)), float(xw.get("to_m", 0.0)), side,
            float(xl.get("width_m", 4.0)) + float(xw.get("beyond_strip_m", 0.4)))


def read_ground(build):
    """Vertices of the verge and terrain meshes, as (x_east, y_north, z_up)."""
    pts = []
    for f in sorted(Path(build).glob("track_s*.obj")) or [Path(build) / "track.obj"]:
        on = False
        with open(f, "r", errors="ignore") as fh:
            for line in fh:
                if line.startswith("o "):
                    on = line[2:].startswith(("VergeL", "VergeR", "Terrain"))
                elif on and line.startswith("v "):
                    p = line.split()
                    pts.append((float(p[1]), -float(p[3]), float(p[2])))
    return np.array(pts)


def read_meshes(build, unknown=None):
    """Vertices of every edge-like object, as (x_east, y_north, class). unknown (material_classes.Unclassified):
    counts the objects whose prefix or material the classifier has no rule for."""
    pts, cls = [], []
    files = sorted(Path(build).glob("scenery_s*.obj")) + sorted(Path(build).glob("landmark*.obj"))
    files = files or [f for f in (Path(build) / "scenery.obj",) if f.exists()]      # a section build: one file
    for f in files:
        cur = None
        with open(f, "r", errors="ignore") as fh:
            for line in fh:
                if line.startswith("o "):
                    name = line[2:].strip()
                    m = re.match(r"([A-Za-z]+)_\d+_?(.*)$", name)
                    cur, known = edge_class(m.group(1), m.group(2)) if m else (None, True)
                    if not known and unknown is not None:
                        unknown.add(m.group(1), m.group(2))
                elif cur and line.startswith("v "):
                    p = line.split()
                    pts.append((float(p[1]), -float(p[3])))
                    cls.append(cur)
    return np.array(pts), np.array(cls)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--out", default=None)
    ap.add_argument("--survey", default=str(ROOT / "data/roadside_survey.csv"))
    ap.add_argument("--building-tol", type=float, default=0.0,
                    help="metres a film building may be off along the road (film rows are placed to 20-60 m); 0 = strict")
    ap.add_argument("--from", dest="lo", type=float, default=None, help="only stations from here (m)")
    ap.add_argument("--to", dest="hi", type=float, default=None, help="only stations up to here (m)")
    ap.add_argument("--end-inclusive", action="store_true",
                    help="a film row also speaks for the bin its to_m starts (as 0.33.0 and before)")
    ap.add_argument("--car2022-race-kit", action="store_true",
                    help="score the 2022 road car's barrier rows and its rows where race barriers stand (as 0.35.0)")
    a = ap.parse_args()
    build = Path(a.build)
    out = Path(a.out) if a.out else build / "accuracy"

    cl = np.genfromtxt(build / "centreline.csv", delimiter=",", names=True)
    st, xy, wid = cl["station_m"], np.c_[cl["x_east"], cl["y_north"]], cl["width_m"]
    t = np.gradient(xy, axis=0)
    t /= np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)[:, None]
    left = np.c_[-t[:, 1], t[:, 0]]
    tree = cKDTree(xy)
    lap = float(st[-1])
    lo = max(float(st[0]), a.lo if a.lo is not None else -1e9)        # a section build covers part of the lap
    hi = min(lap, a.hi if a.hi is not None else 1e9)

    unknown = Unclassified()
    pts, cls = read_meshes(build, unknown)
    print(f"{len(pts):,} edge vertices read", file=sys.stderr)
    if unknown.total:                               # say so at once: a renamed material reads as a missing edge
        unknown.report(lambda x: print(x, file=sys.stderr))
    _, j = tree.query(pts)
    lat = np.einsum("ij,ij->i", pts - xy[j], left[j])
    off = np.abs(lat) - wid[j] / 2
    near = (off > -0.5) & (off < REACH) & (np.abs(np.einsum("ij,ij->i", pts - xy[j], t[j])) < 3.0)
    builtmap = defaultdict(dict)                      # (bin, side) -> {class: min offset}
    for b, s, c, o in zip((st[j][near] // BIN).astype(int), np.where(lat[near] > 0, "L", "R"), cls[near], off[near]):
        d = builtmap[(b, s)]
        if o < d.get(c, 1e9):
            d[c] = o
    # rising ground beside the road: the highest verge or terrain vertex within RISE_REACH of the edge, over the road
    g = read_ground(build)
    rise = {}
    if len(g):
        _, jg = tree.query(g[:, :2])
        latg = np.einsum("ij,ij->i", g[:, :2] - xy[jg], left[jg])
        offg = np.abs(latg) - wid[jg] / 2
        okg = (offg > 0.5) & (offg < RISE_REACH)
        dz = g[okg, 2] - cl["z_up"][jg[okg]]
        for b, s_, d_ in zip((st[jg][okg] // BIN).astype(int), np.where(latg[okg] > 0, "L", "R"), dz):
            if d_ > rise.get((b, s_), -1e9):
                rise[(b, s_)] = float(d_)
    # buildings: any building vertex within 45 m on that side
    bmask = (cls == "building") & (np.abs(lat) - wid[j] / 2 < 45)
    bldbins = defaultdict(set)
    for b, s in zip((st[j][bmask] // BIN).astype(int), np.where(lat[bmask] > 0, "L", "R")):
        bldbins[s].add(b)

    film = {}                                         # (bin, side) -> (class, setback max, film, notes)
    rank = {}
    bld_rows = []
    # race-kit honesty (0.35.1, review-v0.35.0 finding 3; --car2022-race-kit = as 0.35.0): the 2022 road car's rows are
    # April, open-road readings. Its barrier rows are pre-TT kit (docs/film-2022-car.md rule 2: never race-day truth;
    # 32,240 L scored its red-white blocks as a missing race barrier), and where a race film saw a barrier its edge or
    # open reading is not what the race-day build shows at the road (Parliament Square's open footway counted the race
    # barriers "extra"). There the 2022 rows do not score; the race films' rows and the rest stand.
    race_bins = set()
    if not a.car2022_race_kit:
        with open(a.survey, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["kind"] == "edge" and r["value"] == "barrier_temp" and (r.get("film"), r.get("confidence")) in RACE_BARRIER:
                    try:
                        s0, s1 = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                    except (TypeError, ValueError):
                        continue
                    for s in (["L", "R"] if r["side"] in ("B", "both") else [r["side"]]):
                        race_bins.update((b, s) for b in range(int(s0 // BIN), int(s1 // BIN) + 1)
                                         if min(s1, b * BIN + BIN) - max(s0, b * BIN) >= 5.0)
    with open(a.survey, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if not a.car2022_race_kit and r.get("film") == "video_car2022" and r["kind"] == "edge" and \
                    r["value"] == "barrier_temp":
                continue
            try:
                s0, s1 = float(r["station_from_m"]), float(r["station_to_m"])
            except (TypeError, ValueError):
                continue
            sides = ["L", "R"] if r["side"] in ("B", "both") else [r["side"]]
            if r["kind"] == "edge":
                c = EDGE_CLASS.get(r["value"])
                if not c:
                    continue
                sb = SETBACK_MAX.get((r.get("setback") or "").strip(), 6.0)
                # where the two films or two rows disagree, the same precedence as the generator
                # (scenery._survey_edges): 2023 high, 2023 med, 2025 high, 2025 med, 2023 low. Before 12 Dec the
                # last row in the file won, so the build was marked wrong against a reading it rightly did not use.
                q = RANK.get((r.get("film", ""), r.get("confidence", "")), 0)
                if not q:                   # 2025 low is not used by the generator
                    continue
                # a row that ends on a bin's first metre (to_m 60,000) does not speak for that bin (end_exclusive,
                # regressions 0.33.0): the generator draws a row's cells up to ceil(to_m / 10) (pipeline/scenery.py
                # _survey_edges), so the next row's reading is the one built there; Governor's 60,000 L read hedge
                # where the film's opening starts (2023 1252.0-1252.4 s). --end-inclusive = as 0.33.0
                b_hi = int(min(s1, hi) // BIN) + 1
                if not a.end_inclusive and s1 > s0 and s1 <= hi and s1 % BIN == 0:
                    b_hi -= 1
                for s in sides:
                    for b in range(int(max(s0, lo) // BIN), b_hi):
                        if r.get("film") == "video_car2022" and (b, s) in race_bins:
                            continue
                        if q > rank.get((b, s), -1):
                            rank[(b, s)] = q
                            film[(b, s)] = (c, sb, r.get("film", ""), (r.get("notes") or "")[:60], r.get("confidence", ""), q)
            elif r["kind"] == "building" and s1 >= lo and s0 <= hi:
                for s in sides:
                    bld_rows.append((s0, s1, s, r["value"], r.get("film", ""), (r.get("notes") or "")[:60]))

    pa_ = pit_exit_allowance()
    if pa_ is not None:                               # the pit exit lane in front of the start-line wall
        for (b, s), v_ in list(film.items()):
            if s == pa_[2] and pa_[0] <= b * BIN <= pa_[1] and v_[0] in ("wall", "building"):
                film[(b, s)] = (v_[0], v_[1] + pa_[3], *v_[2:])
    lo_b, hi_b = float(st[0]) // BIN, float(st[-1]) // BIN        # a section build: only the stations it covers
    film = {k: v for k, v in film.items() if lo_b <= k[0] <= hi_b}
    bld_rows = [r for r in bld_rows if r[1] >= float(st[0]) and r[0] <= float(st[-1])]
    rows, score = [], defaultdict(lambda: defaultdict(int))
    for (b, s), (c, sb, fl, notes, conf, _q) in sorted(film.items()):
        got = builtmap.get((b, s), {})
        edges = {k: v for k, v in got.items() if k != "trees" or c == "trees"}
        if c == "open":
            hard = {k: v for k, v in edges.items() if k in ("wall", "hedge", "fence", "barrier") and v < 2.5}
            v = "extra" if hard else "agree"
            seen_b = ",".join(sorted(hard))
        else:
            ok = {k: v for k, v in edges.items() if k in COMPATIBLE[c]}
            if c in ("bank", "rock") and not ok and rise.get((b, s), 0.0) >= RISE_M:
                ok = {f"hillside+{rise[(b, s)]:.1f}m": 0.0}
                edges = {**edges, **ok}
            if ok and min(ok.values()) <= sb + 2.5:
                v = "agree"
            elif ok:
                v = "far"
            elif any(o <= sb + 2.5 for k, o in edges.items() if k != "trees"):
                v = "wrong"
            else:
                v = "missing"
            seen_b = ",".join(f"{k}@{o:.1f}" for k, o in sorted(edges.items(), key=lambda kv: kv[1]))
        rows.append((b * BIN, s, c, sb, v, seen_b, fl, conf, notes))
        sec = next(n for lo, hi, n in SECTORS if lo <= b * BIN < hi)
        score[sec][v] += 1
        score["lap"][v] += 1

    bscore = defaultdict(lambda: defaultdict(int))
    brows = []
    for s0, s1, s, val, fl, notes in bld_rows:
        bins = range(int((s0 - a.building_tol) // BIN), int((s1 + a.building_tol) // BIN) + 1)
        hit = any(b in bldbins[s] for b in bins)
        sec = next((n for lo, hi, n in SECTORS if lo <= s0 < hi), SECTORS[0][2])
        bscore[sec]["agree" if hit else "missing"] += 1
        bscore["lap"]["agree" if hit else "missing"] += 1
        if not hit:
            brows.append((s0, s1, s, val, fl, notes))

    out.parent.mkdir(parents=True, exist_ok=True)
    with open(f"{out}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["station_m", "side", "film_class", "film_setback_max_m", "verdict", "built", "film", "confidence", "film_notes"])
        w.writerows(rows)
    # runs of >= 30 m that do not agree
    runs, cur = [], None
    for r in sorted(rows, key=lambda r: (r[1], r[0])) + [(1e12, "", "", 0, "end", "", "", "", "")]:
        key = (r[1], r[4], r[2])
        if cur and key == cur["key"] and r[0] - cur["to"] <= BIN:
            cur["to"] = r[0]
            continue
        if cur and cur["key"][1] != "agree" and cur["to"] - cur["from"] + BIN >= 30:
            runs.append(cur)
        cur = {"key": key, "from": r[0], "to": r[0], "built": r[5], "notes": r[8]}
    runs.sort(key=lambda c: -(c["to"] - c["from"]))
    with open(f"{out}_runs.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["from_m", "to_m", "length_m", "side", "verdict", "film_class", "built_near_start", "film_notes"])
        for c in runs:
            w.writerow([c["from"], c["to"] + BIN, c["to"] - c["from"] + BIN, c["key"][0], c["key"][1], c["key"][2], c["built"], c["notes"]])
    with open(f"{out}_buildings_missing.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["from_m", "to_m", "side", "film_value", "film", "notes"])
        w.writerows(sorted(brows))

    print(f"\nEdges: film station-sides, verdicts (agree %):")
    for sec in [n for _, _, n in SECTORS] + ["lap"]:
        d = score[sec]
        n = sum(d.values()) or 1
        print(f"  {sec:34s} n={n:5d}  agree {100 * d['agree'] / n:5.1f} %  wrong {d['wrong']:4d}  missing {d['missing']:4d}"
              f"  far {d['far']:4d}  extra {d['extra']:4d}")
    print("Buildings the film saw, present in the build within 45 m:")
    for sec in [n for _, _, n in SECTORS] + ["lap"]:
        d = bscore[sec]
        n = sum(d.values()) or 1
        print(f"  {sec:34s} n={n:5d}  present {100 * d['agree'] / n:5.1f} %")
    print(f"\nruns of 30 m or more not agreeing: {len(runs)}  ({out}_runs.csv)")
    unknown.report()                                # last line: tools/film_check.py prints it and logs it in history.csv


if __name__ == "__main__":
    main()
