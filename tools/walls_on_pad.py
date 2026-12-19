"""Walls, hedges and buildings standing on the tarmac (T-087, 18 Dec 2026).

    python tools/walls_on_pad.py <build dir> [--from 0 --to 61000] [--kinds Walls,Hedges,Buildings] [--in-m 0.15] [--up-m 0.3]

Chris, drive of 0.39.1: "Wall sticking out at jubilee oak". Braddan Bridge's right parapet ran 22 m across the tarmac of
the Braddan Road junction: the parapet came from the map's bridge, the tarmac from the junction layout, and nothing
compared the two. This does, on a built lap: every vertex of the given kinds that lies inside the drawn road (RaceSurface
in track_s*.obj) or a junction's tarmac (SideRoads objects in road_mouth or road_side, scenery_s*.obj), at least --in-m
inside it (the four points --in-m east, west, north and south of it are on tarmac too) and at least --up-m above the
tarmac under it. Kerbs, paint and verge tops lie on the tarmac's edge or level with it and are not counted.

Prints one line per object and exits 1 if any is found. tools/pad_on_road.py is the other way round (junction pieces
standing proud inside the carriageway).
"""
import argparse
import glob
import sys

import numpy as np
import shapely
from scipy.spatial import cKDTree

TARMAC = ("road_mouth", "road_side")


def objects(path, want):
    """(name, vertices east north up, faces) of the objects `want(name)` picks (OBJ rows are `v x z -y`)."""
    name, v, f, base, nv = None, [], [], 0, 0
    with open(path, errors="ignore") as fh:
        for line in fh:
            c = line[:2]
            if c == "v ":
                nv += 1
                if name:
                    p = line.split()
                    v.append((float(p[1]), -float(p[3]), float(p[2])))
            elif c == "o ":
                if name and v:
                    yield name, np.array(v), f
                n = line[2:].strip()
                name, v, f, base = (n if want(n) else None), [], [], nv
            elif c == "f " and name:
                f.append([int(t.split("/")[0]) - 1 - base for t in line.split()[1:]])
    if name and v:
        yield name, np.array(v), f


def files(build, kind):
    """A lap's split files (track_s01.obj...) or a section build's one file (track.obj) (T-093)."""
    return sorted(glob.glob(f"{build}/{kind}_s*.obj")) or sorted(glob.glob(f"{build}/{kind}.obj"))


def is_tarmac(name):
    return name.startswith("RaceSurface") or (name.startswith("SideRoads") and name.endswith(TARMAC))


def tarmac(build):
    """(STRtree of the tarmac's faces, KD-tree of its vertices, their heights)."""
    polys, pts = [], []
    for path in files(build, "track") + files(build, "scenery"):
        for _, v, faces in objects(path, is_tarmac):
            pts.append(v)
            for fc in faces:
                if len(fc) >= 3:
                    polys.append(shapely.Polygon(v[fc][:, :2]))
    polys = [p for p in polys if p.is_valid and p.area > 1e-4]
    pts = np.vstack(pts)
    return shapely.STRtree(polys), cKDTree(pts[:, :2]), pts[:, 2]


def on_tarmac(tree, xy):
    hit = np.zeros(len(xy), bool)
    if len(xy):
        hit[np.unique(tree.query(shapely.points(xy), predicate="intersects")[0])] = True
    return hit


def scan(build, kinds=("Walls", "Hedges", "Buildings"), a=0.0, b=1e9, in_m=0.15, up_m=0.3):
    cl = np.genfromtxt(build + "/centreline.csv", delimiter=",", names=True)
    xy = np.c_[cl["x_east"], cl["y_north"]]
    st, line = cl["station_m"], cKDTree(xy)
    t = np.gradient(xy, axis=0)
    t /= np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)[:, None]
    left = np.c_[-t[:, 1], t[:, 0]]
    tree, vtree, vz = tarmac(build)
    out = []
    for path in files(build, "scenery"):
        for name, v, _ in objects(path, lambda n: n.split("_")[0] in kinds and not is_tarmac(n)):
            d, j = line.query(v[:, :2])
            m = (st[j] >= a) & (st[j] <= b) & (d < 60)
            if not m.any():
                continue
            p, s, jm = v[m], st[j][m], j[m]
            ins = on_tarmac(tree, p[:, :2])
            for dx, dy in ((in_m, 0), (-in_m, 0), (0, in_m), (0, -in_m)):
                if not ins.any():
                    break
                ins[ins] &= on_tarmac(tree, p[ins, :2] + np.array([dx, dy]))
            if not ins.any():
                continue
            up = p[ins, 2] - vz[vtree.query(p[ins, :2])[1]]
            high = up >= up_m
            if high.any():
                q, jq = p[ins][high], jm[ins][high]
                side = "L" if np.einsum("ij,ij->i", q[:, :2] - xy[jq], left[jq]).mean() > 0 else "R"
                out.append((name, int(high.sum()), float(s[ins][high].min()), float(s[ins][high].max()), float(up[high].max()), side))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--from", dest="a", type=float, default=0.0)
    ap.add_argument("--to", dest="b", type=float, default=1e9)
    ap.add_argument("--kinds", default="Walls,Hedges,Buildings")
    ap.add_argument("--in-m", type=float, default=0.15)
    ap.add_argument("--up-m", type=float, default=0.3)
    g = ap.parse_args()
    rows = scan(g.build, tuple(g.kinds.split(",")), g.a, g.b, g.in_m, g.up_m)
    for name, n, s0, s1, up, side in rows:
        print(f"{name:36s} {n:5d} vertices on the tarmac, stations {s0:.0f}-{s1:.0f} {side}, up to {up:.2f} m above it")
    print(f"objects standing on the tarmac: {len(rows)}")
    return 1 if rows else 0


if __name__ == "__main__":
    sys.exit(main())
