"""T-011 part 3: what the ground-strip witnesses do over the whole lap, without a build.

    python tools/ground_strip_report.py [--config config/course.yaml] [--maprule CSV] [--runs CSV]

Runs pipeline/ground_strip.film_strip on a 1 m grid of lap stations (0 to the lap length) twice, with
`pavements_film.witnesses`, `contested_strip` and `narrow_strips` off (lap 0.40.8) and as configured, and prints per
side the footway metres the films draw (code 1), the metres they take away (code 2), and the witnesses' reasons
(ground_strip.WHY_NAMES). `--maprule`: a CSV of station_m,L,R (0/1 per lap metre: the map rule, Scenery.pavements before
the films; private, work/pavements_t011/part2/maprule.csv) gives the drawn pavement per side before and after (junction
mouths and the pit strip not dropped: an estimate within a few per cent of the build's). `--runs` writes every run of
10 m or more by reason and side. ESTIMATED: the lap's own rows are about 1-2 m apart, so the build's metres differ a
little.
"""
import argparse
import copy
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import ground_strip  # noqa: E402
from scenery import film_edge_cells  # noqa: E402

LAP_M = 60_792


def runs(st, mask, min_len=10.0):
    out = []
    m = np.r_[False, mask, False]
    d = np.flatnonzero(m[1:] != m[:-1])
    for a, b in zip(d[::2], d[1::2]):
        if st[b - 1] + 1 - st[a] >= min_len:
            out.append((int(st[a]), int(st[b - 1]) + 1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(ROOT / "config/course.yaml"))
    ap.add_argument("--maprule")
    ap.add_argument("--runs")
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))
    off = copy.deepcopy(cfg)
    gc = off["scenery"]["pavements_film"]
    for k in ("witnesses", "contested_strip", "narrow_strips"):
        gc.setdefault(k, {})["enabled"] = False
    st = np.arange(0.0, LAP_M, 1.0)
    cells = film_edge_cells(ROOT / "data/roadside_survey.csv")
    c0, w0 = ground_strip.film_strip(off, ROOT, st, cells)[:2]
    res = ground_strip.film_strip(cfg, ROOT, st, cells)
    c1, w1 = res[0], res[1]
    why = res[2] if len(res) > 2 else np.zeros(c1.shape, np.int8)
    pm = None
    if a.maprule:
        rows = list(csv.DictReader(open(a.maprule)))
        pm = np.zeros((len(st), 2), bool)
        idx = np.array([int(float(r["station_m"])) for r in rows])
        ok = idx < len(st)
        pm[idx[ok], 0] = np.array([r["L"] == "1" for r in rows])[ok]
        pm[idx[ok], 1] = np.array([r["R"] == "1" for r in rows])[ok]
    out = []
    for col, sd in ((0, "L"), (1, "R")):
        print(f"--- {sd}")
        print(f"  film footway (code 1): {int((c0[:, col] == 1).sum())} m -> {int((c1[:, col] == 1).sum())} m;"
              f"  no pavement (code 2): {int((c0[:, col] == 2).sum())} m -> {int((c1[:, col] == 2).sum())} m")
        for k, nm in ground_strip.WHY_NAMES.items():
            if k == ground_strip.WHY_TODAY:
                continue
            m = why[:, col] == k
            print(f"  {nm}: {int(m.sum())} m")
            for r0, r1 in runs(st, m):
                out.append(dict(side=sd, why=nm, station_from_m=r0, station_to_m=r1, length_m=r1 - r0,
                                width_m=round(float(np.median(w1[r0:r1, col])), 2)))
        if pm is not None:
            d0 = np.where(c0[:, col] == 1, True, np.where(c0[:, col] == 2, False, pm[:, col]))
            d1 = np.where(c1[:, col] == 1, True, np.where(c1[:, col] == 2, False, pm[:, col]))
            print(f"  drawn pavement (map rule + films): {d0.sum() / 1000:.2f} km -> {d1.sum() / 1000:.2f} km"
                  f"  (+{(d1 & ~d0).sum() / 1000:.2f}, -{(d0 & ~d1).sum() / 1000:.2f})")
        ov = why[:, col] == ground_strip.WHY_OVERRIDE
        print(f"  two-film rows overridden: {runs(st, ov, 1.0)}")
    if a.runs:
        with open(a.runs, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["side", "why", "station_from_m", "station_to_m", "length_m", "width_m"])
            w.writeheader()
            w.writerows(out)


if __name__ == "__main__":
    main()
