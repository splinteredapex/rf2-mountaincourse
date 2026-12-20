"""Barriers, signs and furniture standing on a junction's tarmac: how far their feet are below or above it (T-082).

    python tools/feet_on_pad.py <build dir> [from_m to_m] [kinds, comma-separated]

Chris, drive of 0.39.1 (18 Dec 2026): "Barriers are sunk into ground at ballacraine junction". For each object of the
given kinds (default RaceDay,Signs,Furniture,Poles) with vertices over a junction pad (SideRoads objects in road_mouth
or road_side): the lowest vertex in each 1 m cell less the pad's height there (min, median, max over the cells).
Acceptance for T-082: every barrier's foot within 0.03 m of the pad. 0.39.1 at Ballacraine: -0.11 to -0.40 m.
"""

import sys, glob
import numpy as np, shapely
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import walls_on_pad as w
from scipy.spatial import cKDTree
B = sys.argv[1]
a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.0, 1e9)
kinds = tuple((sys.argv[4] if len(sys.argv) > 4 else "RaceDay,Signs,Furniture,Poles").split(","))
cl = np.genfromtxt(B + "/centreline.csv", delimiter=",", names=True)
st, line = cl["station_m"], cKDTree(np.c_[cl["x_east"], cl["y_north"]])
# pads only (SideRoads tarmac), with a plane per face for the height under a point
polys, planes = [], []
for path in w.files(B, "track") + w.files(B, "scenery"):   # a lap's split files or a section's one file (19 Dec 2026)
    for name, v, faces in w.objects(path, lambda n: n.startswith("SideRoads") and n.endswith(w.TARMAC)):
        for fc in faces:
            p = v[fc]
            if len(fc) >= 3:
                poly = shapely.Polygon(p[:, :2])
                if poly.is_valid and poly.area > 1e-4:
                    A = np.c_[p[:, 0], p[:, 1], np.ones(len(p))]; coef = np.linalg.lstsq(A, p[:, 2], rcond=None)[0]
                    polys.append(poly); planes.append(coef)
tree = shapely.STRtree(polys); planes = np.array(planes)
for path in w.files(B, "scenery"):
    for name, v, _ in w.objects(path, lambda n: n.split("_")[0] in kinds):
        d, j = line.query(v[:, :2]); m = (st[j] >= a) & (st[j] <= b) & (d < 60)
        if not m.any(): continue
        p, s = v[m], st[j][m]
        pi, fi = tree.query(shapely.points(p[:, :2]), predicate="intersects")
        if not len(pi): continue
        zpad = np.full(len(p), np.nan); zpad[pi] = planes[fi, 0] * p[pi, 0] + planes[fi, 1] * p[pi, 1] + planes[fi, 2]
        ok = np.isfinite(zpad)
        # feet: lowest vertex in each 1 m cell
        cell = np.round(p[ok, :2]).astype(int); key = cell[:, 0] * 100003 + cell[:, 1]
        dz = p[ok, 2] - zpad[ok]
        feet = np.array([dz[key == k].min() for k in np.unique(key)])
        print(f"{name:34s} {int(ok.sum()):5d} verts on a pad, stations {s[ok].min():.0f}-{s[ok].max():.0f}; feet vs pad: min {feet.min():+.2f} m, median {np.median(feet):+.2f}, max {feet.max():+.2f}  ({len(feet)} cells)")
