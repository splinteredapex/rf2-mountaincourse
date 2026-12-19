"""Piers not joined to a wall, and every gate, on a built lap or section (T-083, 19 Dec 2026).

    python tools/lone_piers.py <build dir> [--from 0 --to 61000] [--join-m 1.0] [--csv out.csv] [--all]

Chris, drive of 0.39.1 (18 Dec): "Random stone wall columns at side road entrances throughout course not connected to a
wall", "Random brown roadside gates need reviewing". This reads the built scenery (scenery_s*.obj on a lap,
scenery.obj on a section; OBJ rows are `v x z -y`) and finds, by their shape:

- piers: a free-standing block in Walls or Furniture, in stone, render, brick or pebbledash, at most 1.0 m across, 0.35 m
  or more thick and 0.7-2.2 m high (the gateposts of scenery._gateposts and _junction_ends, the front-garden piers, the
  railing piers). A pier is joined to a wall when a masonry face (Walls other than banks, fences and hedges; Buildings;
  BldBack) comes within --join-m of its footprint; "soft" when only a hedge, bank or fence does (Hedges, the hedge
  materials of Shrubs, Walls banks and fences; never the grass verge). The other pier of a pair, a pier cap or a gate
  does not join it. A pier not joined to a wall is lone unless a film's opening row within 15 m on its side names piers,
  pillars or gateposts (then it is listed as film piers, with the row).
- gates: a thin cluster in Furniture's atlas material 2.3-6 m long and 0.9-1.8 m high (a five-bar field gate with its
  posts, street_furniture.five_bar_gate) or 0.7-1.4 m long and 0.8-1.0 m high (a garden gate), with the look of its bars read
  back from the atlas cell its faces use, and the survey's nearest `opening` row on that side within 30 m
  (data/roadside_survey.csv: value, film and time) and the dressing rule's row (dressing_items.csv), so each gate can be
  traced to a film or seen to be a rule's.

Prints one line per lone pier and per gate (--all: every pier), then the counts. Exits 1 if any pier is lone.
Stations: the build's centreline.csv station_m (lap stations on a lap build, map stations on a section build).
"""
import argparse
import csv
import glob
import os
import re
import sys
from pathlib import Path

import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

PIER_MATS = ("bld_stone", "bld_render", "bld_render_bright", "bld_brick", "bld_brick_buff", "bld_pebbledash")
CLUSTER_KINDS = ("Walls", "Furniture")
JOIN_KINDS = ("Walls", "Hedges", "Buildings", "BldBack", "Shrubs")
SOFT = re.compile(r"^(Hedges|Shrubs)/|/(bank|fence|hedge|rail)", re.I)
PIER_WORDS = re.compile(r"\b(?:piers?|pillars?|gateposts?|gate[- ]posts?)\b", re.I)
NOT_JOIN_MATS = ("grass_verge", "veg_shrubs", "shadow_hull", "road_side", "road_mouth")


def objects(path, want):
    """(name, vertices east north up, uv, faces as [(v, vt), ...]) of the objects `want(name)` picks."""
    name, v, vt, f, base, nv, nvt = None, [], [], [], 0, 0, 0
    tbase = 0
    with open(path, errors="ignore") as fh:
        for line in fh:
            c = line[:2]
            if c == "v ":
                nv += 1
                if name:
                    p = line.split()
                    v.append((float(p[1]), -float(p[3]), float(p[2])))
            elif c == "vt":
                nvt += 1
                if name:
                    p = line.split()
                    vt.append((float(p[1]), float(p[2])))
            elif c == "o ":
                if name and v:
                    yield name, np.array(v), np.array(vt) if vt else np.zeros((0, 2)), f
                n = line[2:].strip()
                name, v, vt, f, base, tbase = (n if want(n) else None), [], [], [], nv, nvt
            elif c == "f " and name:
                fv, ft = [], []
                for t in line.split()[1:]:
                    q = t.split("/")
                    fv.append(int(q[0]) - 1 - base)
                    ft.append(int(q[1]) - 1 - tbase if len(q) > 1 and q[1] else -1)
                f.append((fv, ft))
    if name and v:
        yield name, np.array(v), np.array(vt) if vt else np.zeros((0, 2)), f


def kind_mat(name):
    """("Walls", "bld_render") from "Walls_019_bld_render"."""
    m = re.match(r"([A-Za-z]+)_\d+_(.+)$", name)
    return (m.group(1), m.group(2)) if m else (name.split("_")[0], "")


def clusters(v, faces, tol=0.02):
    """Face clusters: faces whose 3D boxes touch (within tol) belong together (a pier's four sides and top; a gate's
    bars, stiles and brace, which cross without sharing vertices). Returns a label per face."""
    n = len(faces)
    lo = np.array([v[fv].min(axis=0) for fv, _ in faces]) - tol
    hi = np.array([v[fv].max(axis=0) for fv, _ in faces]) + tol
    boxes = shapely.box(lo[:, 0], lo[:, 1], hi[:, 0], hi[:, 1])
    a, b = shapely.STRtree(boxes).query(boxes, predicate="intersects")
    keep = (a < b) & (lo[a, 2] <= hi[b, 2]) & (lo[b, 2] <= hi[a, 2])
    a, b = a[keep], b[keep]
    g = coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n))
    return connected_components(g, directed=False)[1]


def shape_of(p):
    """(diameter across, thickness, xy hull) of a point set's footprint."""
    hull = shapely.convex_hull(shapely.multipoints(p[:, :2]))
    if hull.geom_type != "Polygon":
        L = float(np.ptp(p[:, :2], axis=0).max()) if len(p) else 0.0
        return L, 0.0, hull
    rect = shapely.oriented_envelope(hull)
    xy = np.array(rect.exterior.coords)[:4]
    s = sorted((float(np.linalg.norm(xy[1] - xy[0])), float(np.linalg.norm(xy[2] - xy[1]))))
    return s[1], s[0], hull


def atlas_look(mat, uv):
    """The atlas look whose cell holds the mean of these UVs (styles.cell_uv), or the material."""
    try:
        from styles import ATLAS, GRID
    except Exception:
        return mat
    if mat not in ATLAS or not len(uv):
        return mat
    u, w = np.median(uv, axis=0)
    c, r = int(np.clip(u * GRID, 0, GRID - 1)), int(np.clip((1 - w) * GRID, 0, GRID - 1))
    i = r * GRID + c
    cells = ATLAS[mat]
    return cells[i][0] if i < len(cells) else mat


class Line:
    def __init__(self, build):
        cl = np.genfromtxt(os.path.join(build, "centreline.csv"), delimiter=",", names=True)
        self.st = cl["station_m"]
        self.xy = np.c_[cl["x_east"], cl["y_north"]]
        self.t = np.gradient(self.xy, axis=0)
        self.t /= np.maximum(np.linalg.norm(self.t, axis=1, keepdims=True), 1e-9)
        self.tree = cKDTree(self.xy)

    def at(self, p):
        d, j = self.tree.query(p)
        r = p - self.xy[j]
        cross = self.t[j, 0] * r[1] - self.t[j, 1] * r[0]
        return float(self.st[j]), ("L" if cross > 0 else "R"), float(d)


def survey_openings(root=ROOT):
    path = root / "data/roadside_survey.csv"
    if not path.exists():
        return []
    return [r for r in csv.DictReader(path.open(encoding="utf-8")) if r["kind"] == "opening"]


def nearest_opening(rows, s, side, within=30.0):
    best = None
    for r in rows:
        if r["side"] not in (side, "B"):
            continue
        m = (float(r["station_from_m"]) + float(r["station_to_m"])) / 2
        d = abs(m - s)
        if d <= within and (best is None or d < best[0]):
            best = (d, r)
    return best


def dressing_gates(build):
    path = os.path.join(build, "dressing_items.csv")
    if not os.path.exists(path):
        return []
    return [r for r in csv.DictReader(open(path, encoding="utf-8")) if r["kind"] in ("field_gate", "garden_gate")]


def scan(build, a=0.0, b=1e9, join_m=1.0, near_m=40.0):
    line = Line(build)
    files = sorted(glob.glob(os.path.join(build, "scenery_s*.obj"))) or [os.path.join(build, "scenery.obj")]
    piers, gates = [], []
    for path in files:
        cand, targets = [], []
        for name, v, uv, faces in objects(path, lambda n: kind_mat(n)[0] in CLUSTER_KINDS + JOIN_KINDS):
            kind, mat = kind_mat(name)
            faces = [f_ for f_ in faces if len(f_[0]) >= 3 and max(f_[0]) < len(v)]
            if not faces:
                continue
            d, _ = line.tree.query(v[:, :2])
            if (d > near_m).all():
                continue
            small = np.zeros(len(faces), bool)
            if kind in CLUSTER_KINDS:
                lab = clusters(v, faces)
                for k in np.unique(lab):
                    fi = np.flatnonzero(lab == k)
                    vi = np.unique(np.concatenate([faces[i][0] for i in fi]))
                    p = v[vi]
                    L, W, hull = shape_of(p)
                    H = float(np.ptp(p[:, 2]))
                    if L <= 1.0:
                        small[fi] = True               # piers, caps, posts: never what joins a pier
                    s, side, off = line.at(p[:, :2].mean(axis=0))
                    if not (a <= s <= b) or off > near_m:
                        continue
                    if mat in PIER_MATS and L <= 1.0 and W >= 0.35 and 0.7 <= H <= 2.2:
                        cand.append(dict(name=name, kind=kind, mat=mat, station=s, side=side, offset=off, h=H,
                                         hull=hull, xy=p[:, :2].mean(axis=0)))
                    elif kind == "Furniture" and mat == "bld_wall" and W <= 0.3 and \
                            (2.3 <= L <= 6.0 and 0.9 <= H <= 1.8 or 0.7 <= L <= 1.4 and 0.8 <= H <= 1.0):
                        looks = [atlas_look(mat, uv[[t for t in faces[i][1] if t >= 0]]) for i in fi
                                 if len(uv) and any(t >= 0 for t in faces[i][1])]
                        bars = [lk for lk in looks if lk != "pole_wood"] or looks or [mat]
                        look = max(set(bars), key=bars.count)   # the bars' look; the posts are always pole_wood
                        gates.append(dict(name=name, kind="five_bar" if L >= 2.3 else "garden", look=look, mat=mat,
                                          station=s, side=side, offset=off, span=L))
            if kind in JOIN_KINDS and mat not in NOT_JOIN_MATS and not (kind == "Shrubs" and "hedge" not in mat):
                for i, (fv, _) in enumerate(faces):
                    if not small[i]:
                        targets.append((v[fv][:, :2], mat, kind))
        if not cand:
            continue
        geoms = [shapely.linestrings(np.vstack([t[0], t[0][:1]])) for t in targets]
        tree = shapely.STRtree(geoms) if geoms else None
        for c in cand:
            hit = tree.query(c["hull"].buffer(join_m), predicate="intersects") if tree is not None else []
            mats = sorted({f"{targets[i][2]}/{targets[i][1]}" for i in hit})
            c["joined"] = mats
            c["wall"] = [m for m in mats if not SOFT.search(m)]
            c.pop("hull")
            piers.append(c)
    # pairs: two piers within 6 m on the same side are a gateway's pair
    for c in piers:
        c["pair"] = any(o is not c and o["side"] == c["side"] and np.linalg.norm(o["xy"] - c["xy"]) < 6.0 for o in piers)
    return piers, gates


def trace_gates(build, gates, rows):
    drs = dressing_gates(build)
    for g in gates:
        op = nearest_opening(rows, g["station"], g["side"])
        g["film"] = (f"{op[1]['value']} {op[1]['film']} {op[1]['t_from_s']} s ({op[1]['confidence']}) "
                     f"'{op[1]['notes'][:50]}'") if op else ""
        g["film_gate"] = bool(op) and op[0] <= 25.0 and (op[1]["value"] == "field_gate" or "gate" in op[1]["notes"].lower())
        dr = [r for r in drs if abs(float(r["station_m"]) - g["station"]) < 15.0]
        g["rule"] = (dr[0]["source"] if dr else "")
    return gates


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--from", dest="a", type=float, default=0.0)
    ap.add_argument("--to", dest="b", type=float, default=1e9)
    ap.add_argument("--join-m", type=float, default=1.0)
    ap.add_argument("--csv", default="")
    ap.add_argument("--all", action="store_true", help="print every pier, not only the lone ones")
    g = ap.parse_args()
    piers, gates = scan(g.build, g.a, g.b, g.join_m)
    gates = trace_gates(g.build, gates, survey_openings())
    piers.sort(key=lambda c: c["station"])
    gates.sort(key=lambda c: c["station"])
    rows = survey_openings()
    for c in piers:
        op = nearest_opening([r for r in rows if PIER_WORDS.search(r["notes"])], c["station"], c["side"], 15.0)
        c["film"] = f"{op[1]['film']} {op[1]['t_from_s']} s '{op[1]['notes'][:40]}'" if op else ""
    lone = [c for c in piers if not c["wall"] and not c["film"]]
    for c in piers if g.all else lone:
        how = ("joined " + ",".join(c["wall"])) if c["wall"] else ("film piers " + c["film"]) if c["film"] else \
            ("LONE (soft " + ",".join(c["joined"]) + ")") if c["joined"] else "LONE"
        print(f"pier {c['station']:9.1f} {c['side']} {c['offset']:5.1f} m  {c['name']:28s} h {c['h']:.2f} m  "
              f"{'pair' if c['pair'] else 'single'}  {how}")
    for c in gates:
        src = c["rule"] or ("film gate" if c["film_gate"] else "no film gate within 25 m")
        print(f"gate {c['station']:9.1f} {c['side']} {c['offset']:5.1f} m  {c['kind']:8s} {c['look']:12s} "
              f"span {c['span']:.1f} m  [{src}]  nearest opening: {c['film'] or '-'}")
    looks = {}
    for c in gates:
        looks[c["look"]] = looks.get(c["look"], 0) + 1
    print(f"piers: {len(piers)}; not joined to a wall: {len(lone)} (single {sum(not c['pair'] for c in lone)}, "
          f"in a pair {sum(c['pair'] for c in lone)}; against only a hedge, bank or fence {sum(bool(c['joined']) for c in lone)}; "
          f"touching nothing {sum(not c['joined'] for c in lone)}); film piers {sum(bool(c['film']) and not c['wall'] for c in piers)}")
    print(f"gates: {len(gates)} ({', '.join(f'{k} {n}' for k, n in sorted(looks.items()))}); "
          f"with a film gate within 25 m: {sum(c['film_gate'] for c in gates)}; "
          f"dressing rule: {sum(bool(c['rule']) for c in gates)}")
    if g.csv:
        with open(g.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["what", "station_m", "side", "offset_m", "object", "detail", "joined_or_source", "nearest_opening"])
            for c in piers:
                w.writerow(["pier", f"{c['station']:.1f}", c["side"], f"{c['offset']:.1f}", c["name"],
                            f"h {c['h']:.2f} {'pair' if c['pair'] else 'single'}",
                            ";".join(c["wall"]) or ("film piers" if c["film"] else "LONE"), ";".join(c["joined"]) + " " + c["film"]])
            for c in gates:
                w.writerow(["gate", f"{c['station']:.1f}", c["side"], f"{c['offset']:.1f}", c["name"],
                            f"{c['kind']} {c['look']} span {c['span']:.1f}",
                            c["rule"] or ("film gate" if c["film_gate"] else "none"), c["film"]])
    return 1 if lone else 0


if __name__ == "__main__":
    sys.exit(main())
