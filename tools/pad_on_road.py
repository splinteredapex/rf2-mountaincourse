"""Lap-wide: junction-pad pieces (SideRoads objects) with vertices inside the carriageway and above the road.

    python tools/pad_on_road.py <build dir> [--centreline-width]

The carriageway is the drawn road (RaceSurface faces in track_s*.obj, or track.obj of a section build), 0.10 m in from
its edge (T-093, 19 Dec 2026: where the edge is pulled in round an island, as at Braddan's Jubilee Oak, the centre line's
width_m runs past the drawn edge, and a kerb on the junction's tarmac beyond it, 2,644 R, was listed as on the road).
--centreline-width: the centre line's width_m only, as before T-093.
"""
import numpy as np, sys, glob
import shapely
from scipy.spatial import cKDTree
B = sys.argv[1]
OLD = "--centreline-width" in sys.argv[2:]
cl = np.genfromtxt(B + "/centreline.csv", delimiter=",", names=True)
st, xy, wid = cl["station_m"], np.c_[cl["x_east"], cl["y_north"]], cl["width_m"]
t = np.gradient(xy, axis=0); t /= np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)[:, None]; left = np.c_[-t[:, 1], t[:, 0]]
tree = cKDTree(xy)
files = lambda kind: sorted(glob.glob(f"{B}/{kind}_s*.obj")) or sorted(glob.glob(f"{B}/{kind}.obj"))  # lap or section build (T-093)
def objs(path, kinds):
    cur = None; out = {}
    with open(path, errors="ignore") as fh:
        for line in fh:
            if line.startswith("o "):
                name = line[2:].strip(); cur = name if name.split("_")[0] in kinds else None
            elif cur and line.startswith("v "):
                p = line.split(); out.setdefault(cur, []).append((float(p[1]), -float(p[3]), float(p[2])))
    return {k: np.array(v) for k, v in out.items()}


def faces(path, kind):
    """Polygons of the faces of the objects whose name starts with kind (OBJ rows are `v x z -y`)."""
    vs, polys, cur = [], [], False
    with open(path, errors="ignore") as fh:
        for line in fh:
            if line.startswith("v "):
                p = line.split(); vs.append((float(p[1]), -float(p[3])))
            elif line.startswith("o "):
                cur = line[2:].startswith(kind)
            elif cur and line.startswith("f "):
                idx = [int(t.split("/")[0]) for t in line.split()[1:]]
                if len(idx) >= 3:
                    polys.append(shapely.Polygon([vs[i - 1 if i > 0 else i] for i in idx]))
    return polys


R = np.vstack([v for f in files("track") for v in objs(f, ("RaceSurface",)).values()])
rtree = cKDTree(R[:, :2])
drawn = None
if not OLD:
    drawn = shapely.unary_union([g for f in files("track") for g in faces(f, "RaceSurface") if g.is_valid and g.area > 1e-6]).buffer(-0.10)
    shapely.prepare(drawn)
tot = 0
for f in files("scenery"):
    for name, P in objs(f, ("SideRoads",)).items():
        dd, jj = tree.query(P[:, :2])
        la = np.einsum("ij,ij->i", P[:, :2] - xy[jj], left[jj])
        on = (np.abs(la) < wid[jj] / 2 - 0.10) & (dd < 8)
        if drawn is not None and on.any():
            on[on] = shapely.contains_xy(drawn, P[on, 0], P[on, 1])
        if not on.any():
            continue
        dr, jr = rtree.query(P[on, :2])
        dz = P[on, 2] - R[jr, 2]
        hi = (dz > 0.02) & (dr < 1.0)
        if hi.sum():
            tot += 1
            s_ = st[jj][on][hi]; l_ = la[on][hi]
            print(f"{f[-7:-4] if f[-7:-6] == 's' else '---'} {name:36s} {int(hi.sum()):4d} verts above the road, up to {dz[hi].max()*100:5.1f} cm, stations {s_.min():.0f}-{s_.max():.0f}, {np.abs(l_).min():.2f}-{np.abs(l_).max():.2f} m from the centre ({'L' if l_.mean() > 0 else 'R'}), reaching {((wid[jj][on][hi] / 2) - np.abs(l_)).max():.2f} m inside the edge")
print("objects:", tot)
