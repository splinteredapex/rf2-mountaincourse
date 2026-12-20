"""Low-detail collision for the solid scenery (walls, hedges, buildings, race-day kit, poles).

    python pipeline/collision.py lap

Reads build/<section>/scenery_s*.obj and writes build/<section>/scenery_coll.obj: for every solid
object the car can reach, the outline of its footprint pulled up from its base to its top, with a lid.
These `CollSolid_*` objects are not drawn; rf2_files.py gives them the collision and takes it off the
drawn objects listed in build/<section>/collision_replaced.csv.

Why: the game builds a collision cache from every collidable triangle (Run 11: 199 MB against 8 MB for
a stock track). A wall is drawn with 12 triangles a metre (both faces, top, lean, wandering height);
the car only needs to be stopped by its outline.

Kept as drawn (not replaced): bridges, and anything with a vertex over the road (a footbridge, an
arch), because an outline pulled up from the ground would block the road.

Also (Chris, 11 Dec 2026: walls, hedges, buildings, barriers and trees solid; wire fences on the Mountain
break so the car can go down the slope):
- faces in a `pass_through` material (wire fences) get no collision: the car goes through them;
- `CollSolid_T<chunk>`: a six-sided post round every tree trunk within `trunk_reach_m` of the road edge;
- `CollGround_<n>`: the far terrain out to `terrain_band_m` from the road edge (beyond the 32 m collision
  verge the ground had none), so a car through a fence or over a bank lands on the hillside.

Knobs: config/track.yaml `collision` (mesh, solid_reach_m, solid_tol_m, solid_segment_m).
Run after build_track.py, before rf2_files.py. The verge collision mesh is made by build_track.py.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import shapely
import yaml
from scipy.spatial import cKDTree

SOLID = ("Buildings", "Walls", "Hedges", "RaceDay", "Poles")       # Bridges stay as drawn
DEFAULTS = {"mesh": True, "solid_reach_m": 12.0, "solid_tol_m": 0.12, "solid_segment_m": 25.0, "solid_grow_m": 0.03,
            "solid_close_m": 0.25, "solid_lid_below_m": 1.6, "pass_through": ["fence_wire"], "trunks": True,
            "trunk_reach_m": 12.0, "trunk_height_m": 3.0, "terrain_band_m": 150.0, "hedge_leaf_inset_m": 0.0, "hedge_leaf_tol_m": 0.0}
TRUNK_MAT = "coll_tree"                 # config/surfaces.yaml: wall (hard)


def read_objects(path: Path, kinds=SOLID):
    """name, material, vertices (east, north, up), faces (lists of vertex rows) and each face's material
    ("fm") for each object whose kind is in `kinds`."""
    cur, base, nv = None, 0, 0
    with path.open() as fh:
        for line in fh:
            c = line[:2]
            if c == "v ":
                nv += 1
                if cur is not None:
                    q = line.split()
                    cur["v"].append((float(q[1]), -float(q[3]), float(q[2])))
            elif c == "o ":
                if cur is not None:
                    yield cur
                name = line.split()[1]
                base = nv
                cur = {"name": name, "material": "", "v": [], "f": [], "fm": [], "base": base} if name.split("_")[0] in kinds else None
            elif c == "us" and cur is not None:
                cur["material"] = line.split()[1]
            elif c == "# " and cur is not None and line.startswith("# ground_merge"):
                cur["terrain_verts"] = int(line.split("terrain_verts=")[1].split()[0])   # build_track Obj._merge_ground
            elif c == "f " and cur is not None:
                cur["f"].append([int(t.split("/")[0]) - 1 - cur["base"] for t in line.split()[1:]])
                cur["fm"].append(cur["material"])
    if cur is not None:
        yield cur


def footprint(v, faces, grow):
    """Plan outline of a mesh: its faces and edges, grown by `grow` so that upright faces count."""
    by_n = defaultdict(list)
    for f in faces:
        p = v[f][:, :2]
        by_n[len(f) + 1].append(np.vstack([p, p[:1]]))
    parts = []
    for arr in by_n.values():
        a = np.asarray(arr)
        parts.append(shapely.buffer(shapely.linestrings(a), grow, quad_segs=1))
        pol = shapely.polygons(a)
        ok = shapely.is_valid(pol) & (shapely.area(pol) > 1e-4)
        parts.append(pol[ok])
    return shapely.union_all(np.concatenate(parts))


def road_area(cl, inset=0.3, piece=150):
    """The course's carriageway as a polygon (each 1 m station's width, less `inset`), in pieces so a closed lap
    cannot self-intersect. No collision outline may stand on it."""
    xy, w = cl[:, :2], np.maximum(cl[:, 2] / 2 - inset, 0.5)
    d = np.gradient(xy, axis=0)
    n = np.c_[-d[:, 1], d[:, 0]] / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    left, right = xy + n * w[:, None], xy - n * w[:, None]
    polys = []
    for a in range(0, len(xy) - 1, piece):
        b = min(a + piece + 1, len(xy))
        ring = np.r_[left[a:b], right[a:b][::-1]]
        p_ = shapely.make_valid(shapely.Polygon(ring))
        if not p_.is_empty:
            polys.append(p_)
    return shapely.union_all(polys)


GAP_CLOSINGS = (
    lambda p, d: p.buffer(d, join_style="mitre").buffer(-d, join_style="mitre"),
    lambda p, d: shapely.set_precision(p, 0.001).buffer(d, join_style="mitre").buffer(-d, join_style="mitre"),
    lambda p, d: p.buffer(d).buffer(-d),
)


def close_gaps(shape, d, closings=GAP_CLOSINGS):
    """The outline grown and shrunk by d, which bridges gaps narrower than 2 d (bars, panel joints, feet). Returns the
    result and which way made it (0 = the first, as always before T-067; -1 = none: the outline as it was). A closing
    never loses area, but the geometry library's shrink can fail and return nothing (the 0.39.0 lap build, 18 Dec 2026,
    in junction_layouts.close_slivers: a junction pad came back empty on the lap only). Here that would leave drawn
    walls and barriers with no collision at all, silently. So the result is checked, and the next way is tried (the
    outline on a 1 mm grid, then round joins); if none keeps 98 % of the area the outline stays as it was."""
    if shape.is_empty:
        return shape, 0
    for k, f in enumerate(closings):
        try:
            r = f(shape, d)
        except Exception:
            continue
        if not r.is_empty and r.area >= 0.98 * shape.area:
            return r, k
    return shape, -1


def inset_outline(shape, d):
    """collision.hedge_leaf_inset_m (0.40.0): a hedge's leaf outline drawn in by d on every side, piece by piece. From
    hedges round 3 (T-063) the bushes of an uncut hedge lean up to 0.35 m out over the verge at shoulder height, and the
    outline pulled up from the ground would put that lean down at the verge as a soft wall 0.35 m nearer the road
    (Chris, 18 Dec: "Hedge collisions are too strong"). A piece that would vanish, split or lose over 70 % of its area
    (a thin hedge) keeps its outline as drawn, so no hedge loses its collision and no gap opens in one."""
    if d <= 0 or shape.is_empty:
        return shape
    out = []
    for poly in getattr(shape, "geoms", [shape]):
        if poly.geom_type != "Polygon":
            continue
        q = poly.buffer(-d, join_style="mitre")
        out.append(q if (q.geom_type == "Polygon" and not q.is_empty and q.area >= 0.3 * poly.area) else poly)
    return shapely.union_all(out) if out else shape


def proxy(v, faces, c, road_poly=None, notes=None, inset=0.0, tol=0.0):
    """Triangles (corner coordinates) of the collision shape for one drawn object. notes (a dict, T-067): filled with
    `closing` (which way closed the gaps, close_gaps) and `footprint_m2` (the outline's area before the road is cut
    out), so the caller can count the outlines whose closing failed and the objects left with no collision."""
    shape = footprint(v, faces, c["solid_grow_m"])
    close = c["solid_close_m"]                                    # bridge small gaps (bars, panel joints, feet)
    shape, how = close_gaps(shape, close)
    shape = shape.simplify(c["solid_tol_m"])
    shape = inset_outline(shape, inset)
    if tol > c["solid_tol_m"]:
        # collision.hedge_leaf_tol_m (0.40.0): the leaves give, so their outline need not follow each bush of hedges
        # round 3 (the lap's hedge outlines took 90,089 triangles at 0.12 m, where hedges and walls together took
        # 168,716 in 0.39.1). An outline that would vanish keeps the fine one.
        coarse = shape.simplify(tol)
        shape = coarse if (not coarse.is_empty and coarse.area >= 0.8 * shape.area) else shape
    if notes is not None:
        notes["closing"], notes["footprint_m2"] = how, float(shape.area)
    if road_poly is not None:
        # v16q, 38,404 m (Chris, 11 Dec): a temporary footbridge's side panels have their corners on the verges, so
        # no vertex is over the road, and their outline was pulled up from the ground into a 6.6 m wall across it.
        # Nothing solid stands on the carriageway: cut it out of every outline.
        shape = shape.difference(road_poly)
    tree = cKDTree(v[:, :2])
    out = []
    for poly in getattr(shape, "geoms", [shape]):
        if poly.is_empty or poly.geom_type != "Polygon" or poly.area < 0.003:
            continue
        poly = shapely.Polygon(poly.exterior, [h for h in poly.interiors if shapely.Polygon(h).area > 4.0])
        poly = shapely.segmentize(shapely.geometry.polygon.orient(poly, 1.0), c["solid_segment_m"])

        def heights(xy):
            lo, hi = np.empty(len(xy)), np.empty(len(xy))
            near = tree.query_ball_point(xy, 1.2)
            _, one = tree.query(xy)
            for i, idx in enumerate(near):
                z = v[idx, 2] if len(idx) else v[[one[i]], 2]
                lo[i], hi[i] = z.min(), z.max()
            return lo, hi

        for ring in [poly.exterior, *poly.interiors]:
            xy = np.asarray(ring.coords)[:-1]
            lo, hi = heights(xy)
            n = len(xy)
            for i in range(n):
                j = (i + 1) % n
                a0, b0 = (*xy[i], lo[i]), (*xy[j], lo[j])
                a1, b1 = (*xy[i], hi[i]), (*xy[j], hi[j])
                out.append((a0, b0, b1))                      # faces away from the solid (ring runs anticlockwise
                out.append((a0, b1, a1))                      # outside, clockwise round holes)
        lo_, hi_ = heights(np.asarray(poly.exterior.coords)[:-1])
        if float(np.median(hi_ - lo_)) > c["solid_lid_below_m"]:
            continue                                              # too tall to land on: no lid
        lid = shapely.constrained_delaunay_triangles(poly)
        for t in getattr(lid, "geoms", []):
            xy = np.asarray(t.exterior.coords)[:3]
            if (xy[1, 0] - xy[0, 0]) * (xy[2, 1] - xy[0, 1]) - (xy[1, 1] - xy[0, 1]) * (xy[2, 0] - xy[0, 0]) < 0:
                xy = xy[::-1]
            _, hi = heights(xy)
            out.append(tuple((*xy[k], hi[k]) for k in range(3)))
    return out


def main(section="lap", config=None):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from project import read
    cfg, root, work = read(config)
    out = work / "build" / section
    tpath = root / "config/track.yaml"
    c = {**DEFAULTS, **((yaml.safe_load(tpath.read_text()) if tpath.exists() else {}).get("collision") or {})}
    target, listing = out / "scenery_coll.obj", out / "collision_replaced.csv"
    for f in (target, target.with_suffix(".mtl"), listing):
        f.unlink(missing_ok=True)
    if not c["mesh"]:
        print("collision.mesh is off: the drawn objects keep their own collision")
        return
    with (out / "centreline.csv").open() as f:
        cl = np.array([(float(r["x_east"]), float(r["y_north"]), float(r["width_m"])) for r in csv.DictReader(f)])
    road = cKDTree(cl[:, :2])
    road_poly = road_area(cl)
    spath = root / "config/surfaces.yaml"
    from tdf import load_surfaces                       # with the soft_pads switch: pads and blocks give like air fences
    resp = {m: name for name, s_ in (load_surfaces(spath) if spath.exists() else {}).items()
            for m in s_["materials"]}                     # material -> surface (response) name
    groups: dict[str, list] = defaultdict(list)       # chunk[_response] -> (material, triangles)
    replaced, kept, before = [], Counter(), 0
    passing = set(c["pass_through"] or [])
    trunks: dict[str, list] = defaultdict(list)       # chunk -> posts
    solid_xy = []                                       # wall, hedge and building points, to skip trees behind them
    for path in sorted(out.glob("scenery_s[0-9]*.obj")):
        for o in read_objects(path, SOLID + (("Trees",) if c["trunks"] else ())):
            v = np.asarray(o["v"], float)
            if not len(v) or not o["f"]:
                continue
            if o["name"].startswith("Trees_"):
                trunks[o["name"].split("_")[1]] += trunk_posts(v, o["f"], o["fm"], road, cl, c)
                continue
            if o["name"].split("_")[0] in ("Walls", "Hedges", "Buildings"):
                solid_xy.append(v[:, :2][::2])
            if passing:
                keep_f = [f for f, m in zip(o["f"], o["fm"]) if m not in passing]
                if len(keep_f) < len(o["f"]):
                    kept["pass-through faces"] += len(o["f"]) - len(keep_f)
                    o["f"] = keep_f
                    o["material"] = next((m for m in o["fm"] if m not in passing), o["material"])
                if not keep_f:
                    replaced.append(o["name"])                    # nothing solid left: the car goes through
                    continue
            d, i = road.query(v[:, :2])
            edge = d - cl[i, 2] / 2
            # buildings further back are still reached across an open verge or a fence (review-v16k: past 12 m hollow)
            lim_ = float(c.get("building_reach_m", 40.0)) if o["name"].startswith("Buildings_") else c["solid_reach_m"]
            if edge.min() > lim_:
                continue                                          # out of reach: no collision at all (rf2_files.py)
            leaf_ = resp.get(o["material"], "wall") == "hedge"      # T-079: the leaves of a hedge, which give
            if edge.min() < -0.3 - (float(c["hedge_leaf_inset_m"]) if leaf_ else 0.0):   # a bush leaning out is not an arch
                kept["over the road"] += 1                        # footbridge, arch: stays as drawn
                continue
            before += sum(len(f) - 2 for f in o["f"])
            chunk = o["name"].split("_")[1]
            # one collision object per chunk and response (wall, barrier, air fence, bales...): review-v16k, 215 of
            # 235 chunks mixed responses, so an air fence hit like the wall it stood beside
            r_ = resp.get(o["material"], "wall")
            # T-079: hedge leaves (material hedge, surfaces.yaml soft_hedges) are their own object and give; the bank
            # under a hedge (Walls, bank) and a wall inside it stay in `wall`
            r_ = r_ if r_ in ("barrier", "air_fence", "bales", "hedge") else "wall"     # a solid is hard unless it gives
            groups[f"{chunk}_{r_}" if c.get("split_by_response", True) else chunk].append(
                (o["material"], v, o["f"]))
            replaced.append(o["name"])
    total = 0
    bare, fallback = [], []                             # T-067: chunks with no outline; closings that fell back
    mats = set()
    with target.open("w") as f:
        f.write("# generated by pipeline/collision.py - do not edit by hand\n# collision only: not drawn in the game\n")
        f.write(f"mtllib {target.with_suffix('.mtl').name}\n")
        base = 1
        for chunk in sorted(groups):
            by_len = Counter()
            vs, fs, nv = [], [], 0
            for m, v, faces in groups[chunk]:                     # one outline for the chunk: a wall drawn in
                by_len[m] += len(faces)                           # three materials is one wall to the car
                vs.append(v)
                fs.extend([[i + nv for i in f] for f in faces])
                nv += len(v)
            mat = by_len.most_common(1)[0][0]                     # one object, one material: the commonest here
            mats.add(mat)
            notes = {}
            tris = proxy(np.vstack(vs), fs, c, road_poly, notes,
                         inset=float(c["hedge_leaf_inset_m"]) if resp.get(mat, "wall") == "hedge" else 0.0,
                         tol=float(c["hedge_leaf_tol_m"]) if resp.get(mat, "wall") == "hedge" else 0.0)
            if notes["closing"] != 0:                             # T-067: the grow-and-shrink needed a fallback
                fallback.append(f"{chunk} ({'outline kept as it was' if notes['closing'] < 0 else 'way ' + str(notes['closing'] + 1)})")
            if not tris:                                          # drawn, taken off the drawn collision, nothing put back
                bare.append(f"{chunk} ({len(groups[chunk])} objects, outline {notes['footprint_m2']:.2f} m2)")
            f.write(f"o CollSolid_{chunk}\n")
            for t in tris:
                for x, y, z in t:
                    f.write(f"v {x:.3f} {z:.3f} {-y:.3f}\n")
            f.write("vt 0 0\n" * (3 * len(tris)))
            f.write(f"usemtl {mat}\ns off\n")
            for k in range(len(tris)):
                a = base + 3 * k
                f.write(f"f {a}/{a} {a + 1}/{a + 1} {a + 2}/{a + 2}\n")
            base += 3 * len(tris)
            total += len(tris)
        ntr = 0
        behind = 0
        if solid_xy and c.get("trunks_behind_solid", False) is False:
            # a tree with a wall, hedge or building between it and the road needs no post (review-v16k: 91 %)
            sk = cKDTree(np.vstack(solid_xy))
            for chunk in list(trunks):
                keep = []
                for p_ in trunks[chunk]:
                    xy = np.array(p_[:2])
                    _, i_ = road.query(xy)
                    toward = xy - cl[i_, :2]
                    dist = float(np.linalg.norm(toward))
                    edge_pt = cl[i_, :2] + toward / max(dist, 1e-6) * cl[i_, 2] / 2
                    span = float(np.linalg.norm(xy - edge_pt)) - p_[2] - 0.3
                    if span > 0.5:
                        ts = np.arange(0.3, span, 0.5)
                        pts = edge_pt + np.outer(ts, (xy - edge_pt) / max(np.linalg.norm(xy - edge_pt), 1e-6))
                        if np.isfinite(sk.query(pts, distance_upper_bound=1.1)[0]).any():
                            behind += 1
                            continue
                    keep.append(p_)
                trunks[chunk] = keep
        for chunk in sorted(trunks):
            posts = trunks[chunk]
            if not posts:
                continue
            tris = [t for p_ in posts for t in prism(*p_)]
            mats.add(TRUNK_MAT)
            f.write(f"o CollSolid_T{chunk}\n")
            for t in tris:
                for x, y, z in t:
                    f.write(f"v {x:.3f} {z:.3f} {-y:.3f}\n")
            f.write("vt 0 0\n" * (3 * len(tris)))
            f.write(f"usemtl {TRUNK_MAT}\ns off\n")
            for k in range(len(tris)):
                a = base + 3 * k
                f.write(f"f {a}/{a} {a + 1}/{a + 1} {a + 2}/{a + 2}\n")
            base += 3 * len(tris)
            ntr += len(tris)
        nground, base = ground_band(out, f, base, road, cl, c, mats)
    target.with_suffix(".mtl").write_text("".join(f"newmtl {m}\nKd 0.8 0.2 0.8\n\n" for m in sorted(mats)))
    listing.write_text("name\n" + "\n".join(replaced) + "\n")
    print(f"collision solids: {len(replaced)} drawn objects ({before:,} triangles) -> {len(groups)} objects, {total:,} triangles; "
          f"kept as drawn: {dict(kept) or 'none'}")
    # T-067 (review-v0.39.0, 2.5): a failed grow-and-shrink must never leave drawn solids with no collision unseen
    print(f"collision check: {len(bare)} of {len(groups)} objects left without an outline{': ' + '; '.join(bare) if bare else ''}; "
          f"gap closing fell back on {len(fallback)}{': ' + '; '.join(fallback) if fallback else ''}")
    print(f"collision trunks: {sum(len(p) for p in trunks.values()):,} posts ({behind:,} behind walls, hedges or buildings: none), {ntr:,} triangles; "
          f"ground band to {c['terrain_band_m']:.0f} m: {nground:,} triangles; pass-through: {sorted(passing) or 'none'}")


def trunk_posts(v, faces, fm, road, cl, c):
    """(x, y, radius, z0, z1) of each tree trunk within reach: the bark faces of an object, joined where
    they touch, measured over their lowest 2.5 m."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    bark = [f for f, m in zip(faces, fm) if m.startswith("tree_bark")]
    if not bark:
        return []
    cen = np.array([v[f].mean(0) for f in bark])
    d, i = road.query(cen[:, :2])
    near = d - cl[i, 2] / 2 < float(c["trunk_reach_m"])
    if not near.any():
        return []
    bark = [f for f, k in zip(bark, near) if k]
    cen = cen[near]
    pairs = cKDTree(cen[:, :2]).query_pairs(0.7, output_type="ndarray")
    n = len(cen)
    g = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(n, n)) if len(pairs) else coo_matrix((n, n))
    _, lab = connected_components(g, directed=False)
    out = []
    for k in np.unique(lab):
        pts = np.vstack([v[bark[j]] for j in np.flatnonzero(lab == k)])
        z0 = pts[:, 2].min()
        low = pts[pts[:, 2] < z0 + 2.5]
        cx, cy = low[:, :2].mean(0)
        r = float(np.clip(np.percentile(np.hypot(low[:, 0] - cx, low[:, 1] - cy), 90), 0.1, 0.8))
        out.append((cx, cy, r, z0 - 0.3, z0 + float(c["trunk_height_m"])))
    return out


def prism(cx, cy, r, z0, z1, sides=6):
    """Upright post, faces outward, no lid (12 triangles)."""
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    xy = np.c_[cx + r * np.cos(a), cy + r * np.sin(a)]
    t = []
    for i in range(sides):
        j = (i + 1) % sides
        a0, b0 = (*xy[i], z0), (*xy[j], z0)
        a1, b1 = (*xy[i], z1), (*xy[j], z1)
        t.append((a0, b0, b1))
        t.append((a0, b1, a1))
    return t


def ground_band(out, f, base, road, cl, c, mats):
    """The far terrain within terrain_band_m of the road edge, as CollGround_<n> objects (collide, drivable,
    never drawn). Returns (triangles written, next vertex index)."""
    band = float(c["terrain_band_m"] or 0)
    if band <= 0:
        return 0, base
    import yaml as _y
    from project import read as _read
    cfg_, _, _ = _read(None)
    far = cfg_.get("far_terrain") or {}
    sink = float(far.get("sink_m", 0.0))
    fade = 2 * float(far.get("near_grid_m", far.get("grid_m", 10.0)))
    corridor = float(max((cfg_.get("corridor") or {}).get("offsets_m", [32.0])))
    total = 0
    band_v = []                                       # the band's vertices near the corridor edge, for the skirt
    rim_v = []                                        # and near its outer edge, for the rim
    for path in sorted(out.glob("track_s[0-9]*.obj")):
        for o in read_objects(path, ("Terrain",)):
            v = np.asarray(o["v"], float)
            if "terrain_verts" in o:          # a piece with the drawn verges merged in (corridor.ground_merge): terrain part only
                nt = o["terrain_verts"]
                v = v[:nt]
                o["f"] = [f_ for f_ in o["f"] if max(f_) < nt]
            if not len(v) or not o["f"]:
                continue
            d, i = road.query(v[:, :2])
            edge = d - cl[i, 2] / 2
            # The drawn terrain is sunk under the corridor edge (far_terrain.sink_m, fading out over two grid
            # cells); the collision ground is lifted back so it meets the collision verge at the corridor edge
            # (review-v16k: a 0.5 m ledge all round). Nothing under the corridor itself.
            x_ = np.clip((edge - corridor) / fade, 0, 1)
            v = v.copy()
            v[:, 2] += sink * (1 - x_ * x_ * (3 - 2 * x_))
            band_v.append(v[(edge > corridor - 1.0) & (edge < corridor + 12.0)])
            rim_v.append(v[(edge > band - 25.0) & (edge < band + 5.0)])
            tris = [t for t in o["f"] if edge[t].min() < band and edge[t].max() > corridor - 1.0]
            tris = [t[:3] if len(t) == 3 else t for t in tris]
            tris = [tt for t in tris for tt in ([t] if len(t) == 3 else [[t[0], t[k], t[k + 1]] for k in range(1, len(t) - 1)])]
            if not tris:
                continue
            mat = o["material"] or "grass_terrain"
            mats.add(mat)
            f.write(f"o CollGround_{o['name'].split('_', 1)[1]}\n")
            for t in tris:
                for x, y, z in v[t]:
                    f.write(f"v {x:.3f} {z:.3f} {-y:.3f}\n")
            f.write("vt 0 0\n" * (3 * len(tris)))
            f.write(f"usemtl {mat}\ns off\n")
            for k in range(len(tris)):
                a = base + 3 * k
                f.write(f"f {a}/{a} {a + 1}/{a + 1} {a + 2}/{a + 2}\n")
            base += 3 * len(tris)
            total += len(tris)
    n_sk, base = skirt(out, f, base, road, cl, c, mats, corridor, np.vstack(band_v) if band_v else np.zeros((0, 3)))
    n_rim, base = rim(f, base, road, cl, c, mats, band, np.vstack(rim_v) if rim_v else np.zeros((0, 3)))
    return total + n_sk + n_rim, base


def rim(f, base, road, cl, c, mats, band, rim_v):
    """An unseen solid wall just inside the ground band's outer edge (collision.rim_in_m from it, rim_height_m
    tall), so a car that gets that far stops instead of falling out of the world (review-v16m: the band ended in
    nothing at 150-170 m). Left out where another part of the course is nearer (hairpins), so it never crosses
    a road. Returns (triangles, next vertex index)."""
    if not c.get("rim", True) or not len(rim_v) or len(cl) < 3:
        return 0, base
    off = band - float(c.get("rim_in_m", 8.0))
    hgt = float(c.get("rim_height_m", 3.0))
    t = np.gradient(cl[:, :2], axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    nrm = np.c_[-t[:, 1], t[:, 0]]
    s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(cl[:, :2], axis=0).T))]
    pick = np.unique(np.searchsorted(s_, np.arange(0, s_[-1], 10.0)))
    rk = cKDTree(rim_v[:, :2])
    tris, kept, total = [], 0, 0
    for sg in (1.0, -1.0):
        p = cl[pick, :2] + sg * nrm[pick] * (cl[pick, 2:3] / 2 + off)
        d, i = road.query(p)
        ok = d - cl[i, 2] / 2 > off - 2.0
        dz, iz = rk.query(p, distance_upper_bound=15.0)
        ok &= np.isfinite(dz)
        z = np.where(ok, rim_v[np.minimum(iz, len(rim_v) - 1), 2], 0.0)
        total += len(p)
        kept += int(ok.sum())
        for a_ in range(len(p) - 1):
            if not (ok[a_] and ok[a_ + 1]) or np.hypot(*(p[a_ + 1] - p[a_])) > 30.0:
                continue
            q = [(*p[a_], z[a_] - 1.0), (*p[a_ + 1], z[a_ + 1] - 1.0), (*p[a_ + 1], z[a_ + 1] + hgt), (*p[a_], z[a_] + hgt)]
            tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3]), (q[0], q[2], q[1]), (q[0], q[3], q[2])]   # both faces
    if not tris:
        return 0, base
    mats.add(TRUNK_MAT)
    b0 = base
    for p_, k0 in enumerate(range(0, len(tris), 8000)):     # pieces under the 20,000-triangle object limit
        part = tris[k0:k0 + 8000]
        f.write(f"o CollSolid_rim{p_:02d}\n")
        for t_ in part:
            for x, y, z_ in t_:
                f.write(f"v {x:.3f} {z_:.3f} {-y:.3f}\n")
        f.write("vt 0 0\n" * (3 * len(part)))
        f.write(f"usemtl {TRUNK_MAT}\ns off\n")
        for k in range(len(part)):
            b_ = b0 + 3 * k
            f.write(f"f {b_}/{b_} {b_ + 1}/{b_ + 1} {b_ + 2}/{b_ + 2}\n")
        b0 += 3 * len(part)
    print(f"collision rim: {len(tris)} triangles, {kept} of {total} points at {off:.0f} m kept "
          f"({total - kept} nearer another part of the course or off the band)")
    return len(tris), base + 3 * len(tris)


def skirt(out, f, base, road, cl, c, mats, corridor, band_v):
    """A solid collision skirt along the collision verges' outer row, from the verge down or up to the ground band,
    wherever they differ by more than collision.skirt_min_m (review-v16m: where the corridor is graded or squeezed,
    cliffs of 1-7 m at 32 m that a car fell into). Like the drawn scenery: a cutting bank is a wall, an
    embankment edge is a drop onto ground. Prints the step figures. Returns (triangles, next vertex index)."""
    lim = float(c.get("skirt_min_m", 0.5))
    if lim <= 0 or not len(band_v):
        return 0, base
    bkd = cKDTree(band_v[:, :2])
    pts = []                                          # (side, station index, x, y, z) of the outer row
    for path in sorted(out.glob("track_s[0-9]*.obj")):
        for o in read_objects(path, ("CollVergeL", "CollVergeR")):
            v = np.asarray(o["v"], float)
            if not len(v):
                continue
            d, i = road.query(v[:, :2])
            sel = (d - cl[i, 2] / 2) > corridor - 0.6
            side = 0 if o["name"].startswith("CollVergeL") else 1
            pts += [(side, int(i_), *p_) for i_, p_ in zip(i[sel], v[sel])]
    if not pts:
        return 0, base
    P_ = np.array(pts, float)
    _, keep = np.unique(np.round(P_[:, 2:4], 2), axis=0, return_index=True)    # OBJ corners repeat per face
    P_ = P_[np.sort(keep)]
    from scipy.interpolate import LinearNDInterpolator
    dq, _ = bkd.query(P_[:, 2:4])
    zi = LinearNDInterpolator(band_v[:, :2], band_v[:, 2])(P_[:, 2:4])
    zb = np.where((dq < 12.0) & np.isfinite(zi), zi, P_[:, 4])
    step = zb - P_[:, 4]
    a = np.abs(step)
    print(f"collision ground step at the verge's outer edge: median {np.median(a):.2f} m, over 0.3 m "
          f"{int((a > 0.3).sum())}, over 1 m {int((a > 1).sum())}, max {a.max():.2f} m of {len(a)} points")
    order = np.lexsort((P_[:, 1], P_[:, 0]))
    tris = []
    for k0, k1 in zip(order[:-1], order[1:]):
        if P_[k0, 0] != P_[k1, 0] or np.hypot(*(P_[k1, 2:4] - P_[k0, 2:4])) > 40:   # verge rows are simplified
            continue
        if max(a[k0], a[k1]) < lim:
            continue
        lo0, hi0 = sorted((P_[k0, 4], zb[k0]))
        lo1, hi1 = sorted((P_[k1, 4], zb[k1]))
        lo0, lo1 = lo0 - 0.3, lo1 - 0.3               # into the ground a little, so nothing slips under
        q = [(P_[k0, 2], P_[k0, 3], lo0), (P_[k1, 2], P_[k1, 3], lo1), (P_[k1, 2], P_[k1, 3], hi1), (P_[k0, 2], P_[k0, 3], hi0)]
        tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    if not tris:
        return 0, base
    mats.add(TRUNK_MAT)
    f.write("o CollSolid_skirt\n")
    for t in tris:
        for x, y, z in t:
            f.write(f"v {x:.3f} {z:.3f} {-y:.3f}\n")
    f.write("vt 0 0\n" * (3 * len(tris)))
    f.write(f"usemtl {TRUNK_MAT}\ns off\n")
    for k in range(len(tris)):
        b_ = base + 3 * k
        f.write(f"f {b_}/{b_} {b_ + 1}/{b_ + 1} {b_ + 2}/{b_ + 2}\n")
    print(f"collision skirt: {len(tris)} triangles where the step is over {lim} m")
    return len(tris), base + 3 * len(tris)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    main(a[0] if a else "lap")
