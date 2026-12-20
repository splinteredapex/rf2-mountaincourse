"""Things drawn inside the carriageway: signs, furniture, poles and race-day items measured against the road MESH.

    python tools/road_clear_check.py <build dir> [--kinds Signs,Furniture,Poles,RaceDay] [--under 2.2] [--inside 0.1]

The build's own guard (scenery.clear_carriageway) tests against the nominal half width and deletes single faces, so
a sign whose plate overhangs the road loses its plate and keeps its post, and anything standing on tarmac the road
mesh has beyond the nominal width is not seen at all (review-v16r, section 6: 7 signs and a beacon in the road).
This reads what was built: the edge of the road is the outermost RaceSurface vertex on each side of each 1 m
station, and an item is counted when any of its vertices lower than --under metres above the road stands more
than --inside metres inside that edge. One row per item (offending vertices within 2 m of each other).

Exit code 1 when anything is found, so a build script can fail on it.
"""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree


def read_obj(path, want):
    """{object name: (vertex array (n, 3) east, north, up; faces as lists of local indices)} for objects want(name)."""
    V, out, cur, keep = [], {}, None, False
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            c = line[:2]
            if c == "v ":
                p = line.split()
                V.append((float(p[1]), -float(p[3]), float(p[2])))
            elif c == "o ":
                name = line.split()[1]
                keep = want(name)
                cur = out.setdefault(name, []) if keep else None
            elif c == "f " and keep:
                cur.append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
    V = np.asarray(V, float).reshape(-1, 3)
    return {n: (V, fs) for n, fs in out.items() if fs}


def clusters(xy, reach=2.0):
    """Indices of points grouped so that every point is within `reach` of another in its group (one sign, one post)."""
    if not len(xy):
        return []
    pairs = cKDTree(xy).query_pairs(reach, output_type="ndarray")
    parent = np.arange(len(xy))

    def find(q):
        while parent[q] != q:
            parent[q] = parent[parent[q]]
            q = parent[q]
        return q
    for p, q in pairs:
        parent[find(p)] = find(q)
    g = defaultdict(list)
    for k in range(len(xy)):
        g[find(k)].append(k)
    return [np.asarray(v) for v in g.values()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--kinds", default="Signs,Furniture,Poles,RaceDay,Lamps,Dressing")
    ap.add_argument("--under", type=float, default=2.2, help="only vertices lower than this above the road")
    ap.add_argument("--inside", type=float, default=0.1, help="metres inside the road edge that count")
    ap.add_argument("--csv", default="", help="write the rows here")
    a = ap.parse_args()
    build = Path(a.build)
    kinds = tuple(a.kinds.split(","))
    rows = list(csv.DictReader(open(build / "centreline.csv")))
    st = np.array([float(r["station_m"]) for r in rows])
    c = np.array([[float(r["x_east"]), float(r["y_north"]), float(r["z_up"])] for r in rows])
    hd = np.radians([float(r["heading_deg"]) for r in rows])
    d = np.gradient(c[:, :2], axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    left = np.c_[-d[:, 1], d[:, 0]]
    tree = cKDTree(c[:, :2])

    def so(p):
        """Row, signed offset (left +), height above the centre line."""
        _, i = tree.query(p[:, :2])
        return i, np.einsum("ij,ij->i", p[:, :2] - c[i, :2], left[i]), p[:, 2] - c[i, 2]

    tracks = sorted(build.glob("track_s*.obj")) or [build / "track.obj"]
    lo = np.full(len(st), np.inf)
    hi = np.full(len(st), -np.inf)
    for path in tracks:
        for name, (V, fs) in read_obj(path, lambda n: n.startswith("RaceSurface")).items():
            idx = np.unique(np.concatenate([np.asarray(f) for f in fs]))
            i, o, _ = so(V[idx])
            np.minimum.at(lo, i, o)
            np.maximum.at(hi, i, o)
    ok = np.isfinite(lo) & np.isfinite(hi)
    if not ok.any():
        sys.exit("no RaceSurface found")
    # a row no road vertex maps to takes its neighbours' edge
    k = np.arange(len(st))
    lo = np.interp(k, k[ok], lo[ok])
    hi = np.interp(k, k[ok], hi[ok])

    found = []
    scen = sorted(p for p in build.glob("scenery_s*.obj")) or [build / "scenery.obj"]
    for path in scen:
        for name, (V, fs) in read_obj(path, lambda n: n.startswith(kinds)).items():
            idx = np.unique(np.concatenate([np.asarray(f) for f in fs]))
            i, o, up = so(V[idx])
            depth = np.minimum(hi[i] - o, o - lo[i])            # metres inside the nearer edge
            bad = np.flatnonzero((depth > a.inside) & (up < a.under) & (up > -1.0))
            for g in clusters(V[idx[bad], :2]):
                g = bad[g]
                j = g[int(np.argmax(depth[g]))]
                found.append((float(st[i[j]]), "L" if o[j] > (lo[i[j]] + hi[i[j]]) / 2 else "R", name,
                              round(float(depth[j]), 2), round(float(up[g].min()), 2), len(g)))
    found.sort(key=lambda r: -r[3])
    by = defaultdict(int)
    for r in found:
        by[r[2].split("_")[0]] += 1
    print(f"{build}: items with a vertex over {a.inside} m inside the road mesh edge and under {a.under} m: "
          f"{len(found)} {dict(by) or ''}")
    for r in sorted(found):
        print(f"  {r[0]:8.0f} m {r[1]}  {r[2]:<34} {r[3]:5.2f} m inside, lowest {r[4]:5.2f} m, {r[5]} vertices")
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["station_m", "side", "object", "inside_m", "lowest_m", "vertices"])
            w.writerows(sorted(found))
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
