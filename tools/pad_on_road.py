"""Lap-wide: junction-pad pieces (SideRoads objects) with vertices inside the carriageway and above the road."""
import numpy as np, sys, glob
from scipy.spatial import cKDTree
B = sys.argv[1]
cl = np.genfromtxt(B + "/centreline.csv", delimiter=",", names=True)
st, xy, wid = cl["station_m"], np.c_[cl["x_east"], cl["y_north"]], cl["width_m"]
t = np.gradient(xy, axis=0); t /= np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)[:, None]; left = np.c_[-t[:, 1], t[:, 0]]
tree = cKDTree(xy)
def objs(path, kinds):
    cur = None; out = {}
    with open(path, errors="ignore") as fh:
        for line in fh:
            if line.startswith("o "):
                name = line[2:].strip(); cur = name if name.split("_")[0] in kinds else None
            elif cur and line.startswith("v "):
                p = line.split(); out.setdefault(cur, []).append((float(p[1]), -float(p[3]), float(p[2])))
    return {k: np.array(v) for k, v in out.items()}
R = np.vstack([v for f in sorted(glob.glob(B + "/track_s*.obj")) for v in objs(f, ("RaceSurface",)).values()])
rtree = cKDTree(R[:, :2])
tot = 0
for f in sorted(glob.glob(B + "/scenery_s*.obj")):
    for name, P in objs(f, ("SideRoads",)).items():
        dd, jj = tree.query(P[:, :2])
        la = np.einsum("ij,ij->i", P[:, :2] - xy[jj], left[jj])
        on = (np.abs(la) < wid[jj] / 2 - 0.10) & (dd < 8)
        if not on.any():
            continue
        dr, jr = rtree.query(P[on, :2])
        dz = P[on, 2] - R[jr, 2]
        hi = (dz > 0.02) & (dr < 1.0)
        if hi.sum():
            tot += 1
            s_ = st[jj][on][hi]; l_ = la[on][hi]
            print(f"{f[-7:-4]} {name:36s} {int(hi.sum()):4d} verts above the road, up to {dz[hi].max()*100:5.1f} cm, stations {s_.min():.0f}-{s_.max():.0f}, {np.abs(l_).min():.2f}-{np.abs(l_).max():.2f} m from the centre ({'L' if l_.mean() > 0 else 'R'}), reaching {((wid[jj][on][hi] / 2) - np.abs(l_)).max():.2f} m inside the edge")
print("objects:", tot)
