"""Wire-fence runs beside the road on a built lap or section: doubles and short gaps (T-084, 19 Dec 2026).

    python tools/fence_runs.py <build dir> [--from 40000 --to 56500] [--max-setback 30] [--double-m 15]
                               [--gap-m 60] [--csv out.csv] [--list 40]

Chris, drive of 0.39.1 (18 Dec): "We're also placing two layers of wired fencing in some places along the mountain, and
there see some gaps too". This reads the built scenery (scenery_s*.obj on a lap, scenery.obj on a section; OBJ rows are
`v x z -y`), takes every post-and-wire fence face (the `fence_wire` material, whichever generator drew it: a mapped
fence, a film survey edge, a cutting's top fence) and places each 2 m piece by the build's centreline.csv: station,
side and set-back from the road's edge (distance from the centre line less half the road's width).

- runs: per side, pieces joined along the road (gaps of up to 6 m bridged) at a set-back that changes by less than
  1.5 m from one 2 m cell to the next. Each run: from, to, length, median set-back.
- doubles: stretches of 10 m or more where two runs on the same side stand one behind the other, their set-backs 0.8 to
  --double-m (15 m) apart: two wire fences seen one behind the other from the road.
- gaps: breaks shorter than --gap-m (60 m) between fence on the same side. Each gap says what else lines that side in it
  (a wall, bank, hedge or rock face of the Walls or Hedges layers within --max-setback of the edge): "open" when
  nothing does, which is the gap seen from the road.

Prints the counts per side and the doubles and open gaps (--list caps the lines). Stations are the build's
centreline.csv station_m (lap stations on a lap build, map stations on a section build). Exit 0 always: it measures.
"""
import argparse
import csv
import glob
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lone_piers import kind_mat, objects  # noqa: E402

CELL = 2.0
EDGE_KINDS = ("Walls", "Hedges")
NOT_EDGE = ("fence_wire", "grass_verge", "veg_shrubs", "shadow_hull", "road_side", "road_mouth")


class Line:
    """The build's centre line: station, side and set-back from the road's edge of a point."""

    def __init__(self, build):
        cl = np.genfromtxt(os.path.join(build, "centreline.csv"), delimiter=",", names=True)
        self.st = cl["station_m"]
        self.xy = np.c_[cl["x_east"], cl["y_north"]]
        self.half = cl["width_m"] / 2.0
        t = np.gradient(self.xy, axis=0)
        self.t = t / np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        from scipy.spatial import cKDTree
        self.tree = cKDTree(self.xy)

    def place(self, p):
        """(station, side 0 = L / 1 = R, set-back m) of points p (n x 2)."""
        d, j = self.tree.query(p)
        r = p - self.xy[j]
        cross = self.t[j, 0] * r[:, 1] - self.t[j, 1] * r[:, 0]
        return self.st[j], np.where(cross > 0, 0, 1), d - self.half[j]


def scenery_files(build):
    return sorted(glob.glob(os.path.join(build, "scenery_s*.obj"))) or [os.path.join(build, "scenery.obj")]


def files_near(build, line, a, b, pad=400.0):
    """The scenery files with an object near stations a-b (objects.csv centres; all files when it is missing)."""
    files = scenery_files(build)
    path = os.path.join(build, "objects.csv")
    if len(files) == 1 or not os.path.exists(path):
        return files
    on = (line.st >= a - pad) & (line.st <= b + pad)
    if not on.any():
        return []
    from scipy.spatial import cKDTree
    tree = cKDTree(line.xy[on])
    keep = set()
    for r in csv.DictReader(open(path, encoding="utf-8")):
        try:
            e, n, rad = float(r["east"]), float(r["north"]), float(r["radius_m"] or 0)
        except (TypeError, ValueError):
            continue
        if tree.query([e, n])[0] <= rad + pad:
            keep.add(r["file"])
    return [f for f in files if os.path.basename(f) in keep]


def read_pieces(build, a=-1e9, b=1e9, max_setback=30.0, line=None):
    """Fence pieces (station, side, set-back) and the other edges' cells {(side, cell)} near stations a-b."""
    line = line or Line(build)
    fence, other = [], set()
    for path in files_near(build, line, a, b):
        for name, v, _uv, _f in objects(path, lambda n: kind_mat(n)[0] in EDGE_KINDS):
            kind, mat = kind_mat(name)
            if mat.startswith(NOT_EDGE) and mat != "fence_wire":
                continue
            p = np.unique(np.round(v[:, :2], 1), axis=0)
            s, side, sb = line.place(p)
            keep = (s >= a) & (s <= b) & (sb > -0.5) & (sb <= max_setback)
            if not keep.any():
                continue
            if mat.startswith("fence_wire"):
                fence.append(np.c_[s[keep], side[keep], sb[keep]])
            else:
                for c_, sd in zip(np.floor(s[keep] / CELL).astype(int), side[keep]):
                    other.add((int(sd), int(c_)))
    fence = np.vstack(fence) if fence else np.zeros((0, 3))
    return fence, other


def runs_of(pieces, bridge_m=6.0, step_m=1.5):
    """Runs on one side from its pieces (n x 2: station, set-back): [(from, to, median set-back), ...]."""
    if not len(pieces):
        return []
    cells = {}
    for s, sb in pieces:
        cells.setdefault(int(np.floor(s / CELL)), []).append(sb)
    live, done = [], []                          # each run: [first cell, last cell, [set-backs]]
    for c in sorted(cells):
        vals = np.sort(np.array(cells[c]))
        groups = np.split(vals, np.flatnonzero(np.diff(vals) > 1.0) + 1)
        used = set()
        for g in groups:
            m = float(np.median(g))
            best = None
            for k, r in enumerate(live):
                if k in used or (c - r[1]) * CELL > bridge_m:
                    continue
                d = abs(r[3] - m)
                if d < step_m and (best is None or d < best[0]):
                    best = (d, k)
            if best is None:
                live.append([c, c, [m], m])
                used.add(len(live) - 1)
            else:
                r = live[best[1]]
                r[1], r[3] = c, m
                r[2].append(m)
                used.add(best[1])
        still = []
        for r in live:
            (still if (c - r[1]) * CELL <= bridge_m else done).append(r)
        live = still
    done += live
    out = [(r[0] * CELL, (r[1] + 1) * CELL, float(np.median(r[2]))) for r in done]
    return sorted(o for o in out if o[1] - o[0] >= 4.0)


def doubles_of(runs, double_m=15.0, min_m=10.0):
    """Stretches where two runs overlap along the road with set-backs 0.8-double_m apart: [(from, to, sb1, sb2)]."""
    out = []
    for i in range(len(runs)):
        for j in range(i + 1, len(runs)):
            a0, a1, sa = runs[i]
            b0, b1, sb = runs[j]
            lo, hi = max(a0, b0), min(a1, b1)
            if hi - lo >= min_m and 0.8 <= abs(sa - sb) <= double_m:
                out.append((lo, hi, min(sa, sb), max(sa, sb)))
    out.sort()
    merged = []
    for d in out:                               # three runs in one place give overlapping pairs: one stretch
        if merged and d[0] <= merged[-1][1]:
            m = merged[-1]
            merged[-1] = (m[0], max(m[1], d[1]), min(m[2], d[2]), max(m[3], d[3]))
        else:
            merged.append(d)
    return merged


def gaps_of(runs, other, side, gap_m=60.0, min_m=4.0):
    """Breaks shorter than gap_m between fence on one side: [(from, to, share of the gap lined by another edge)]."""
    cov = sorted((a, b) for a, b, _ in runs)
    merged = []
    for a, b in cov:
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    out = []
    for (a0, a1), (b0, b1) in zip(merged[:-1], merged[1:]):
        g = b0 - a1
        if min_m <= g < gap_m:
            cs = range(int(np.floor(a1 / CELL)), int(np.ceil(b0 / CELL)))
            lined = sum((side, c) in other for c in cs) / max(1, len(cs))
            out.append((a1, b0, lined))
    return out


def measure(build, a=-1e9, b=1e9, max_setback=30.0, double_m=15.0, gap_m=60.0):
    """{side: {"runs": [...], "doubles": [...], "gaps": [...]}} for side "L" and "R"."""
    fence, other = read_pieces(build, a, b, max_setback)
    res = {}
    for col, name in ((0, "L"), (1, "R")):
        pc = fence[fence[:, 1] == col][:, [0, 2]] if len(fence) else np.zeros((0, 2))
        runs = runs_of(pc)
        res[name] = {"runs": runs, "doubles": doubles_of(runs, double_m),
                     "gaps": gaps_of(runs, other, col, gap_m)}
    return res


def summary(res):
    """Counts per side: fence km, runs, doubles (count, m), gaps (count), open gaps (count, m)."""
    out = {}
    for side, r in res.items():
        dbl = r["doubles"]
        opn = [g for g in r["gaps"] if g[2] < 0.5]
        out[side] = {"fence_m": round(sum(b - a for a, b, _ in r["runs"])), "runs": len(r["runs"]),
                     "doubles": len(dbl), "doubles_m": round(sum(b - a for a, b, *_ in dbl)),
                     "gaps": len(r["gaps"]), "open_gaps": len(opn), "open_gaps_m": round(sum(b - a for a, b, _ in opn))}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("build")
    ap.add_argument("--from", dest="a", type=float, default=-1e9)
    ap.add_argument("--to", dest="b", type=float, default=1e9)
    ap.add_argument("--max-setback", type=float, default=30.0)
    ap.add_argument("--double-m", type=float, default=15.0)
    ap.add_argument("--gap-m", type=float, default=60.0)
    ap.add_argument("--csv", help="write every run, double and gap here")
    ap.add_argument("--list", type=int, default=40, help="lines of doubles and open gaps to print per side")
    a = ap.parse_args()
    res = measure(a.build, a.a, a.b, a.max_setback, a.double_m, a.gap_m)
    for side, r in res.items():
        print(f"{side}: {len(r['runs'])} runs, {sum(b - a_ for a_, b, _ in r['runs']):.0f} m of wire fence")
        for d in r["doubles"][:a.list]:
            print(f"  double {d[0]:.0f}-{d[1]:.0f} ({d[1] - d[0]:.0f} m): set-backs {d[2]:.1f} and {d[3]:.1f} m")
        for g in [g for g in r["gaps"] if g[2] < 0.5][:a.list]:
            print(f"  open gap {g[0]:.0f}-{g[1]:.0f} ({g[1] - g[0]:.0f} m), lined by another edge {g[2]:.0%}")
    s = summary(res)
    for side, v in s.items():
        print(f"{side} summary: " + ", ".join(f"{k} {x}" for k, x in v.items()))
    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["what", "side", "from_m", "to_m", "length_m", "setback_m", "setback2_m", "lined_share"])
            for side, r in res.items():
                for x in r["runs"]:
                    w.writerow(["run", side, f"{x[0]:.0f}", f"{x[1]:.0f}", f"{x[1] - x[0]:.0f}", f"{x[2]:.1f}", "", ""])
                for x in r["doubles"]:
                    w.writerow(["double", side, f"{x[0]:.0f}", f"{x[1]:.0f}", f"{x[1] - x[0]:.0f}", f"{x[2]:.1f}",
                                f"{x[3]:.1f}", ""])
                for x in r["gaps"]:
                    w.writerow(["gap", side, f"{x[0]:.0f}", f"{x[1]:.0f}", f"{x[1] - x[0]:.0f}", "", "", f"{x[2]:.2f}"])


if __name__ == "__main__":
    main()
