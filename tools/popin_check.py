"""Where plants switch in over the Mountain, from a build's .scn and objects.csv (T-039, 17 Dec 2026).

    python tools/popin_check.py <build dir> [--from 42500 --to 55500] [--min-m 300]

The game draws an instance while the eye is within its LODOut of the instance's centre (two-level instances: the
LOD1's LODOut), with no fade. So the nearest any part of it can be when it switches in is LODOut - radius. For each
kind that holds plants (KINDS) over the stretch: that distance (min, 1st percentile, median), and, walking the road
every 10 m, how many objects and triangles switch in ahead and how many are in view (the 0.19.2 pop metric,
out/popin/popmetric.py). Exit 1 if any plant object switches in nearer than --min-m (the T-039 acceptance: no plant
taller than 0.3 m nearer than 300 m on an open slope; every moor kind holds plants over 0.3 m).
"""
import argparse
import csv
import glob
import re
import sys
from pathlib import Path

import numpy as np

KINDS = ("MoorCover", "MoorMid", "MoorTall", "MoorFringe", "Shrubs", "Tufts", "NearTufts")


def instances(scn_text):
    """{instance name: (largest LODOut, LOD switch or None)} from .scn text."""
    out = {}
    for m in re.finditer(r"Instance=(\S+)\s*\{(.*?)\n\}", scn_text, re.S):
        outs = [float(x) for x in re.findall(r"LODOut=\(([\d.]+)\)", m.group(2))]
        if outs:
            out[m.group(1)] = (max(outs), min(outs) if len(outs) > 1 else None)
    return out


def check(build, a0, a1, kinds=KINDS):
    build = Path(build)
    scn = open(glob.glob(str(build / "rf2/*/*/*.scn"))[0], encoding="utf-8", errors="ignore").read()
    inst = instances(scn)
    cl = np.array([(float(r["station_m"]), float(r["x_east"]), float(r["y_north"]))
                   for r in csv.DictReader(open(build / "centreline.csv"))])
    from scipy.spatial import cKDTree
    tree = cKDTree(cl[:, 1:])
    rows = [r for r in csv.DictReader(open(build / "objects.csv"))
            if r["name"].split("_")[0] in kinds and r["name"] in inst and r["east"]]
    lod1 = {r["name"][:-5]: int(r["triangles"]) for r in csv.DictReader(open(build / "objects.csv"))
            if r["name"].endswith("_LOD1")}
    if not rows:
        return {"kinds": {}, "walk": None}
    E = np.array([float(r["east"]) for r in rows])
    N = np.array([float(r["north"]) for r in rows])
    R = np.array([float(r["radius_m"] or 0) for r in rows])
    T0 = np.array([int(r["triangles"]) for r in rows])
    L = np.array([inst[r["name"]][0] for r in rows])
    SW = np.array([inst[r["name"]][1] if inst[r["name"]][1] is not None else np.inf for r in rows])
    T1 = np.array([lod1.get(r["name"], int(r["triangles"])) for r in rows])
    K = np.array([r["name"].split("_")[0] for r in rows])
    _, i = tree.query(np.c_[E, N])
    S = cl[i, 0]
    on = (S >= a0) & (S <= a1)
    res = {"kinds": {}}
    for k in kinds:
        s = on & (K == k)
        if not s.any():
            continue
        near = L[s] - R[s]
        res["kinds"][k] = {"objects": int(s.sum()), "two_level": int(np.isfinite(SW[s]).sum()),
                           "min_m": float(near.min()), "p1_m": float(np.percentile(near, 1)),
                           "median_m": float(np.median(near)), "lodout_max_m": float(L[s].max())}
    # walk the road: what switches in ahead per 10 m, what is in view (forward half-plane), triangles at the level drawn
    E, N, R, L, SW, T0, T1, K = (x[on] for x in (E, N, R, L, SW, T0, T1, K))
    st = np.arange(a0, a1, 10.0)
    prev = None
    walk = []
    dists = []
    for s_ in st:
        j = int(np.argmin(np.abs(cl[:, 0] - s_)))
        j2 = min(j + 3, len(cl) - 1)
        t = cl[j2, 1:] - cl[j, 1:]
        t = t / max(np.linalg.norm(t), 1e-6)
        de, dn = E - cl[j, 1], N - cl[j, 2]
        d = np.hypot(de, dn)
        ahead = de * t[0] + dn * t[1] > -R
        drawn = d < L
        vis = drawn & ahead
        tris = np.where(d < SW, T0, T1)
        if prev is not None:
            # switched in by distance (drawn now, not drawn 10 m ago), ahead of the eye; an object that only swings
            # into the forward half on a bend was already drawn and is not a pop
            new = drawn & ~prev & (de * t[0] + dn * t[1] > 0)
            walk.append((int(new.sum()), int(tris[new].sum()), int(tris[vis].sum()), int(vis.sum())))
            dists += list(np.maximum(d[new] - R[new], 0))
        prev = drawn
    w = np.array(walk, float)
    res["walk"] = {"switch_in_objects_mean": float(w[:, 0].mean()), "switch_in_tris_p95": float(np.percentile(w[:, 1], 95)),
                   "in_view_tris_mean": float(w[:, 2].mean()), "in_view_tris_max": float(w[:, 2].max()),
                   "in_view_objects_mean": float(w[:, 3].mean()), "in_view_objects_max": float(w[:, 3].max()),
                   "switch_in_nearest_m": float(min(dists)) if dists else None}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--from", dest="a0", type=float, default=42500.0)
    ap.add_argument("--to", dest="a1", type=float, default=55500.0)
    ap.add_argument("--min-m", type=float, default=300.0)
    a = ap.parse_args()
    r = check(a.build, a.a0, a.a1)
    bad = []
    for k, v in r["kinds"].items():
        print(f"{k:11s} {v['objects']:5d} objects ({v['two_level']} two-level)  switch-in nearest edge: min {v['min_m']:.0f} m, "
              f"1% {v['p1_m']:.0f} m, median {v['median_m']:.0f} m  (LODOut up to {v['lodout_max_m']:.0f} m)")
        if k.startswith("Moor") and v["min_m"] < a.min_m:
            bad.append(k)
    w = r["walk"]
    if w:
        print(f"walk {a.a0:.0f}-{a.a1:.0f} every 10 m: objects switching in {w['switch_in_objects_mean']:.2f} per step, "
              f"triangles switching in p95 {w['switch_in_tris_p95']:.0f}; in view {w['in_view_tris_mean']:.0f} triangles "
              f"(max {w['in_view_tris_max']:.0f}), {w['in_view_objects_mean']:.0f} objects (max {w['in_view_objects_max']:.0f}); "
              f"nearest switch-in seen {w['switch_in_nearest_m']:.0f} m")
    if bad:
        print(f"FAIL: moor plants switch in nearer than {a.min_m:.0f} m: {', '.join(bad)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
