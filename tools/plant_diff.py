"""Do two builds place the same plants? Compares the plant objects of two builds' scenery OBJs (T-065, stable woods).

    python tools/plant_diff.py <build A> <build B> [--sections s01,s03] [--near 2250,13850 --radius 150]
        [--kinds Trees,TreesNear,TreesFar,Shrubs,Tufts,NearTufts,TreeShadow,TreeDapple] [--csv out.csv]

Per kind (the object name's prefix): the vertices of A's objects of that kind, rounded to 1 cm, and the share of them B
also has, and the other way round (1.000 = the same plants, drawn the same; a plant moved, resized or turned shows as vertices not found), and
the trunks: bark vertices (materials tree_bark*) grouped into stems 1 m apart, the centre of each stem's foot ring (its place,
whatever its turn), and how many of A's stems stand within 5 cm of one of B's. --near keeps only vertices within --radius metres of the centre line
at those stations (build A's centreline.csv), so a place can be checked on its own (2,250 m, 13,850 m).

The OBJ lists each object's vertices after its `o` line, so the vertices are read without the faces (light: a lap shard
is about 250 MB of text, read line by line). Coordinates: OBJ x = east, y = up, z = -north.
"""
import argparse
import csv
from array import array
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

KINDS = "Trees,TreesNear,TreesFar,Shrubs,Tufts,NearTufts,TreeShadow,TreeDapple"


def read_plants(build, kinds, sections=None):
    """kind -> (V (n, 3) east, north, up; bark (n,) bool: the vertex is on a tree_bark* object)."""
    files = sorted(Path(build).glob("scenery*.obj"))
    if sections:
        files = [f for f in files if f.stem.split("_")[-1] in sections]
    out = {}
    for path in files:
        cur = None
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                c = line[:2]
                if c == "v ":
                    if cur is not None:
                        p = line.split()
                        cur[0].extend((float(p[1]), -float(p[3]), float(p[2])))
                elif c == "o ":
                    nm = line.split()[1]
                    k = nm.split("_")[0]
                    if k in kinds:
                        bark = "_tree_bark" in nm
                        cur = out.setdefault((k, bark), (array("d"), []))
                    else:
                        cur = None
    res = {}
    for (k, bark), (a, _) in out.items():
        V = np.frombuffer(a, float).reshape(-1, 3)
        V0, B0 = res.get(k, (np.zeros((0, 3)), np.zeros(0, bool)))
        res[k] = (np.r_[V0, V], np.r_[B0, np.full(len(V), bark)])
    return res


def near_mask(V, cl, stations, radius):
    if not stations:
        return np.ones(len(V), bool)
    st = cl[:, 0]
    pts = np.array([[np.interp(s, st, cl[:, 1]), np.interp(s, st, cl[:, 2])] for s in stations])
    d = np.min(np.linalg.norm(V[:, None, :2] - pts[None, :, :], axis=2), axis=1)
    return d <= radius


def stems(V):
    """Foot (east, north, up) of each stem: bark vertices joined within 1 m in plan."""
    if not len(V):
        return np.zeros((0, 3))
    from scipy.sparse.csgraph import connected_components
    from scipy.sparse import coo_matrix
    t = cKDTree(V[:, :2])
    pr = t.query_pairs(1.0, output_type="ndarray")
    g = coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(V), len(V)))
    n, lab = connected_components(g, directed=False)
    zmin = np.full(n, np.inf)
    np.minimum.at(zmin, lab, V[:, 2])
    low = V[:, 2] <= zmin[lab] + 0.05                 # the foot ring: its centre is the stem's place, whatever its turn
    cnt = np.bincount(lab[low], minlength=n)
    e = np.bincount(lab[low], V[low, 0], minlength=n) / np.maximum(cnt, 1)
    nn = np.bincount(lab[low], V[low, 1], minlength=n) / np.maximum(cnt, 1)
    return np.c_[e, nn, zmin]


def _q(V):
    return {tuple(r) for r in np.round(V * 100).astype(np.int64)}


def compare(A, B, cl, stations, radius):
    """Both ways: what A has within radius that B has within radius + 5 m, and the other way round (an object near the
    edge of the circle is not cut differently in the two builds)."""
    rows = []
    for k in sorted(set(A) | set(B)):
        Va, Ba = A.get(k, (np.zeros((0, 3)), np.zeros(0, bool)))
        Vb, Bb = B.get(k, (np.zeros((0, 3)), np.zeros(0, bool)))
        wa, wb = near_mask(Va, cl, stations, radius + 5.0), near_mask(Vb, cl, stations, radius + 5.0)
        Va, Ba, Vb, Bb = Va[wa], Ba[wa], Vb[wb], Bb[wb]
        ia, ib = near_mask(Va, cl, stations, radius), near_mask(Vb, cl, stations, radius)
        qa, qb, qa5, qb5 = _q(Va[ia]), _q(Vb[ib]), _q(Va), _q(Vb)
        row = dict(kind=k, verts_a=len(qa), verts_b=len(qb), share_a_in_b=round(len(qa & qb5) / max(len(qa), 1), 4),
                   share_b_in_a=round(len(qb & qa5) / max(len(qb), 1), 4))
        if Ba.any() or Bb.any():
            sa, sb = stems(Va[Ba]), stems(Vb[Bb])
            sa_in = near_mask(sa, cl, stations, radius) if len(sa) else np.zeros(0, bool)
            sb_in = near_mask(sb, cl, stations, radius) if len(sb) else np.zeros(0, bool)

            def hits(p, q):
                return int((cKDTree(q[:, :2]).query(p[:, :2])[0] <= 0.05).sum()) if len(p) and len(q) else 0
            row.update(stems_a=int(sa_in.sum()), stems_b=int(sb_in.sum()), stems_a_in_b=hits(sa[sa_in], sb),
                       stems_b_in_a=hits(sb[sb_in], sa))
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--kinds", default=KINDS)
    ap.add_argument("--sections", default=None, help="only these OBJ shards, e.g. s01,s03 (sNN = 5 km)")
    ap.add_argument("--near", default=None, help="stations (m), comma separated: keep only plants near them")
    ap.add_argument("--radius", type=float, default=150.0)
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()
    kinds = {k for k in a.kinds.split(",") if k}
    secs = {s.strip() for s in a.sections.split(",")} if a.sections else None
    stations = [float(s) for s in a.near.split(",")] if a.near else []
    cl = np.loadtxt(Path(a.a) / "centreline.csv", delimiter=",", skiprows=1, usecols=(0, 1, 2)) if stations else None
    A, B = read_plants(a.a, kinds, secs), read_plants(a.b, kinds, secs)
    groups = [(None, stations)] if not stations else [(s, [s]) for s in stations]
    out = []
    for s, sts in groups:
        for r in compare(A, B, cl, sts, a.radius):
            r = {"station_m": s if s is not None else "all", **r}
            out.append(r)
            extra = (f"  stems A in B {r['stems_a_in_b']}/{r['stems_a']}, B in A {r['stems_b_in_a']}/{r['stems_b']}"
                     if "stems_a" in r else "")
            print(f"{str(r['station_m']):>8} {r['kind']:11s} verts A {r['verts_a']:>8d} B {r['verts_b']:>8d}  "
                  f"same A in B {r['share_a_in_b']:.4f}, B in A {r['share_b_in_a']:.4f}{extra}")
    if a.csv:
        keys = list(dict.fromkeys(k for r in out for k in r))
        with open(a.csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(out)


if __name__ == "__main__":
    main()
