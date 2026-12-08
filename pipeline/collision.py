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
            "solid_close_m": 0.25, "solid_lid_below_m": 1.6}


def read_objects(path: Path):
    """name, material, vertices (east, north, up), faces (lists of vertex rows) for each solid object."""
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
                cur = {"name": name, "material": "", "v": [], "f": [], "base": base} if name.split("_")[0] in SOLID else None
            elif c == "us" and cur is not None:
                cur["material"] = line.split()[1]
            elif c == "f " and cur is not None:
                cur["f"].append([int(t.split("/")[0]) - 1 - cur["base"] for t in line.split()[1:]])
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


def proxy(v, faces, c):
    """Triangles (corner coordinates) of the collision shape for one drawn object."""
    shape = footprint(v, faces, c["solid_grow_m"])
    close = c["solid_close_m"]                                    # bridge small gaps (bars, panel joints, feet)
    shape = shape.buffer(close, join_style="mitre").buffer(-close, join_style="mitre").simplify(c["solid_tol_m"])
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
    groups: dict[str, list] = defaultdict(list)       # chunk -> (material, triangles)
    replaced, kept, before = [], Counter(), 0
    for path in sorted(out.glob("scenery_s[0-9]*.obj")):
        for o in read_objects(path):
            v = np.asarray(o["v"], float)
            if not len(v) or not o["f"]:
                continue
            d, i = road.query(v[:, :2])
            edge = d - cl[i, 2] / 2
            if edge.min() > c["solid_reach_m"]:
                continue                                          # out of reach: no collision at all (rf2_files.py)
            if edge.min() < -0.3:
                kept["over the road"] += 1                        # footbridge, arch: stays as drawn
                continue
            before += sum(len(f) - 2 for f in o["f"])
            chunk = o["name"].split("_")[1]
            groups[chunk].append((o["material"], v, o["f"]))
            replaced.append(o["name"])
    total = 0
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
            tris = proxy(np.vstack(vs), fs, c)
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
    target.with_suffix(".mtl").write_text("".join(f"newmtl {m}\nKd 0.8 0.2 0.8\n\n" for m in sorted(mats)))
    listing.write_text("name\n" + "\n".join(replaced) + "\n")
    print(f"collision solids: {len(replaced)} drawn objects ({before:,} triangles) -> {len(groups)} objects, {total:,} triangles; "
          f"kept as drawn: {dict(kept) or 'none'}")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    main(a[0] if a else "lap")
