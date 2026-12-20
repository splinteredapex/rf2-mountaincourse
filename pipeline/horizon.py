"""The middle and far distance: everything beyond the roadside scenery, out to the horizon.

    python pipeline/horizon.py lap        -> build/lap/scenery_horizon.obj (+ .mtl), build/lap/horizon_info.yaml

Run after build_track.py (it needs build_info.yaml and centreline.csv) and before rf2_files.py.
Run 11 (first drive): "you see straight through the tree line into the void". The road corridor and
the near terrain (to far_terrain.max_distance_m) were all there was. This adds, none of it collidable:

  Horizon_*       the rest of the island from the elevation model, 150 m cells, coloured by land cover
                  (woodland, fields, moorland above the hill line, towns), sunk under the near terrain
                  where they overlap
  Sea             the sea, one sheet at sea level under everything, out past the far clip plane
                  With track.yaml far_view.ground_fill (T-059) also the cells under the near terrain, every node below
                  the near ground's lowest point round it: the game draws the course's own ground only 3 km from each
                  piece's centre, and beyond that the sea sheet showed through the course's corridor
  FarWoods_*      woodland as it stands in the canopy-height data: one draped canopy surface with sides,
                  from where the single trees stop (scenery woods_reach_m) out to far_woods_m
  FarHedges_*     field boundaries: every hedge and tree line the canopy-height data shows (1.5-5 m tall,
                  narrow), as low green ridges running away from the road, out to far_hedges_m
  FarBuildings_*  every mapped building beyond the roadside ones (building_reach_m), as a plain house
                  with a pitched roof, out to far_buildings_m, so towns read as towns from the Mountain

What is seen and what is estimated: positions, extents and heights are data (Copernicus elevation,
Meta/WRI canopy height, OpenStreetMap buildings via Overture, Overture land cover). Building heights
without a mapped height, every roof shape, and all colours are estimates. Settings: `horizon` in
config/course.yaml; draw distances and detail levels: `performance` in config/track.yaml.
"""
from __future__ import annotations
import csv, sys
from pathlib import Path
import numpy as np
import yaml

WOODS_NOTE = r"wood|plantation|forest|conifer|copse|tree belt"


def film_open_mask(root, cl_all, cl_st, fw):
    """f(e, n) -> True where a point lies nearer the course than fw within_m, on a side and stretch the film survey
    covers (data/roadside_survey.csv edge or trees rows) with no woodland in view within fw window_m along the road
    (a `trees_back` row, or a note matching WOODS_NOTE), and outside every scenery.far_tree_cards zone (those carry
    their own cards). See near_flanks.film_woods_only."""
    import re
    from scipy.spatial import cKDTree
    within, win = float(fw.get("within_m", 160.0)), float(fw.get("window_m", 60.0))
    pat = re.compile(fw.get("woods_note", WOODS_NOTE), re.I)
    n10 = int(cl_st.max() // 10) + 2
    seen = np.zeros((n10, 2), bool)
    woods = np.zeros((n10, 2), bool)
    for r in csv.DictReader(open(root / "data/roadside_survey.csv", encoding="utf-8")):
        # not the 2022 road car (April, crowns bare: docs/film-2022-car.md): the woods in view are the newer films' call
        if r["kind"] not in ("edge", "trees") or r["film"] == "video_car2022":
            continue
        try:
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        except ValueError:
            continue
        i0, i1 = max(int(a // 10), 0), min(int(np.ceil(b / 10)) + 1, n10)
        cols = (0, 1) if r["side"] in ("B", "both") else ((0,) if r["side"] == "L" else (1,))
        w_ = (r["kind"] == "trees" and r["value"] == "trees_back") or bool(pat.search(r.get("notes") or ""))
        for cc in cols:
            if r["kind"] == "edge" and r["value"] != "unclear":
                seen[i0:i1, cc] = True
            if w_:
                woods[i0:i1, cc] = True
    k = max(int(win // 10), 0)
    if k:
        from scipy.ndimage import maximum_filter1d
        woods = maximum_filter1d(woods.astype(np.uint8), size=2 * k + 1, axis=0).astype(bool)
    openside = seen & ~woods
    tree = cKDTree(cl_all)

    def f(e, n):
        pts = np.c_[np.ravel(e), np.ravel(n)]
        d_, i_ = tree.query(pts)
        j_ = np.clip(i_, 0, len(cl_all) - 2)
        tx, ty = cl_all[j_ + 1, 0] - cl_all[j_, 0], cl_all[j_ + 1, 1] - cl_all[j_, 1]
        left = tx * (pts[:, 1] - cl_all[i_, 1]) - ty * (pts[:, 0] - cl_all[i_, 0]) >= 0
        b10 = np.clip((cl_st[i_] // 10).astype(int), 0, n10 - 1)
        m = (d_ < within) & openside[b10, np.where(left, 0, 1)]
        return m.reshape(np.shape(e))
    return f



# ---- T-121 parkland_far_woods_t121 ----
PARKLAND_NOTE = r"parkland|pasture"


def parkland_open_mask(root, cl_all, cl_st, pk):
    """T-121 (20 Dec 2026), scenery.parkland_far_woods_t121: f(e, n) -> True where a point lies nearer the course than
    pk within_m, on a side and stretch where a film survey row (data/roadside_survey.csv, kind edge or trees, any film)
    names parkland or pasture (pk note), and no row on that side names woods (WOODS_NOTE) within pk window_m along the
    road. There the land beyond the fence is open grass with single trees, so a FarWoods shell's road-facing cut-out
    flank (near_flanks.cutout_within_m) stood as a curtain of tall flame-shaped cards across the field (the K tree's
    field, 35,650-36,100 L). Unlike film_open_mask, a `trees_back` row does not count as woods here: in parkland it is the
    parkland's own trees."""
    import re
    from scipy.spatial import cKDTree
    within, win = float(pk.get("within_m", 300.0)), float(pk.get("window_m", 60.0))
    park = re.compile(pk.get("note", PARKLAND_NOTE), re.I)
    wpat = re.compile(pk.get("woods_note", WOODS_NOTE), re.I)
    n10 = int(cl_st.max() // 10) + 2
    parks = np.zeros((n10, 2), bool)
    woods = np.zeros((n10, 2), bool)
    for r in csv.DictReader(open(root / "data/roadside_survey.csv", encoding="utf-8")):
        if r["kind"] not in ("edge", "trees"):
            continue
        try:
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        except ValueError:
            continue
        i0, i1 = max(int(a // 10), 0), min(int(np.ceil(b / 10)) + 1, n10)
        cols = (0, 1) if r["side"] in ("B", "both") else ((0,) if r["side"] == "L" else (1,))
        notes = r.get("notes") or ""
        for cc in cols:
            if wpat.search(notes):
                woods[i0:i1, cc] = True
            elif park.search(notes):
                parks[i0:i1, cc] = True
    k = max(int(win // 10), 0)
    if k:
        from scipy.ndimage import maximum_filter1d
        woods = maximum_filter1d(woods.astype(np.uint8), size=2 * k + 1, axis=0).astype(bool)
    openside = parks & ~woods
    tree = cKDTree(cl_all)

    def f(e, n):
        pts = np.c_[np.ravel(e), np.ravel(n)]
        d_, i_ = tree.query(pts)
        j_ = np.clip(i_, 0, len(cl_all) - 2)
        tx, ty = cl_all[j_ + 1, 0] - cl_all[j_, 0], cl_all[j_ + 1, 1] - cl_all[j_, 1]
        left = tx * (pts[:, 1] - cl_all[i_, 1]) - ty * (pts[:, 0] - cl_all[i_, 0]) >= 0
        b10 = np.clip((cl_st[i_] // 10).astype(int), 0, n10 - 1)
        m = (d_ < within) & openside[b10, np.where(left, 0, 1)]
        return m.reshape(np.shape(e))
    return f
# ---- end T-121 ----


DEFAULTS = dict(
    enabled=True,
    cell_m=150.0, tile_m=5000.0, extent_m=45000.0, sink_m=6.0, moor_above_m=230.0,
    far_woods_m=2500.0, woods_cell_m=18.0, woods_min_m=5.0, woods_share=0.45, woods_tile_m=1000.0,
    far_hedges_m=700.0, hedge_cell_m=7.5, hedge_min_m=1.5, hedge_max_m=5.0, hedge_tile_m=500.0,
    far_buildings_m=2500.0, building_tile_m=500.0, storey_m=2.9,
)
MAX_TRIS = 18000


class Out:
    """OBJ writer: local (east, north, up) -> OBJ (x, up, -north); UVs in metres, shifted by whole periods."""
    PERIOD = 512.0

    def __init__(self):
        self.objects = []
        self.materials = set()

    def add(self, name, material, v, uv, faces, colours=None, shift=True):
        """shift=False: the UVs are kept as given (far-land tiles and the tree-line atlas are not 512 m periodic)."""
        if not len(faces):
            return
        faces = np.asarray(faces)
        per = MAX_TRIS // (faces.shape[1] - 2)
        for k in range(0, len(faces), per):
            part = faces[k:k + per]
            used = np.unique(part)
            remap = -np.ones(len(v), int)
            remap[used] = np.arange(len(used))
            nm = name if k == 0 else f"{name}_{k // per + 1}"
            self.objects.append((nm, material, v[used], uv[used], remap[part], None if colours is None else colours[used], shift))
        self.materials.add(material)

    def write(self, path: Path):
        with path.with_suffix(".mtl").open("w") as f:
            for m in sorted(self.materials):
                f.write(f"newmtl {m}\nKd 0.4 0.45 0.35\n\n")
        base, tris = 1, 0
        with path.open("w") as f:
            f.write(f"# generated by pipeline/horizon.py - do not edit by hand\nmtllib {path.with_suffix('.mtl').name}\n")
            for name, material, v, uv, faces, col, shift in self.objects:
                f.write(f"o {name}\n")
                if col is None:
                    f.writelines(f"v {x:.3f} {z:.3f} {-y:.3f}\n" for x, y, z in v)
                else:
                    f.writelines(f"v {x:.3f} {z:.3f} {-y:.3f} {r:.3f} {g:.3f} {b:.3f}\n" for (x, y, z), (r, g, b) in zip(v, col))
                if shift:
                    uv = uv - np.floor(uv.min(axis=0) / self.PERIOD) * self.PERIOD
                f.writelines(f"vt {a:.3f} {b:.3f}\n" for a, b in uv)
                f.write(f"usemtl {material}\ns 1\n")
                f.writelines("f " + " ".join(f"{i + base}/{i + base}" for i in face) + "\n" for face in faces)
                base += len(v)
                tris += len(faces) * (faces.shape[1] - 2)
        return len(self.objects), tris


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def hash01(a, b, seed=0):
    """Stable pseudo-random 0..1 per integer pair."""
    h = (np.asarray(a, np.int64) * 73856093) ^ (np.asarray(b, np.int64) * 19349663) ^ (seed * 83492791)
    return ((h % 100003) / 100003.0 + 1.0) % 1.0


def shell(out: Out, name, material, x0, y0, cell, mask, top, ground, tile_m, origin, jitter=0.25, seed=1, vary=0.25, soft=None,
          lines=None):
    """A draped surface over the True cells of `mask` (rows north to south? no: index [i, j] = east, north
    cell), `top` metres above `ground` at each cell, with sides down to the ground at the edges.
    ground(e, n) gives the ground height. One object per tile_m square.

    soft (v16s, the far view): a dict {tint: f(e, n) -> vertex colours, tufts: bool, surface: 0.8, length_m: 48}.
    The shell was a solid block with a flat lid: from the road its top was a hard straight edge on the skyline
    (review-v16r 8, plan-review-look-pass 7: "solid far canopy" against the stock tree-line strip). With soft, the
    lid drops to `surface` of the canopy height and a cut-out strip of crowns (material far_treeline, upper half
    of its atlas) stands on every outside edge up to 1.35 x the height + 1 m, so the skyline is ragged crowns;
    with tufts, a strip also stands across every cell of the lid, so a wooded hill crest is not a smooth line.
    The lid and the solid part of the sides use the lower half of the atlas. Vertex colours carry the haze.

    lines (0.36, horizon.hedge_lines; soft only): a mask of cells drawn as a thin hedge line instead of a block. Each such
    cell is joined to its neighbouring line cells (side by side; across a corner only where neither side cell is a line)
    by a narrow wall soft["line"]["width_m"] wide at its foot, leaning in to half that at its top, capped, with a ragged
    crown strip along its top, all in the same material and objects. A line cell with no line neighbour gets one short
    piece. The blocks (mask) keep their flanks toward line cells."""
    e0, n0, z0 = origin
    ni, nj = mask.shape
    # node height = highest neighbouring cell, so the surface is continuous
    pad = np.zeros((ni + 2, nj + 2))
    pad[1:-1, 1:-1] = np.where(mask, top, 0.0)
    node_h = np.maximum.reduce([pad[:-1, :-1], pad[1:, :-1], pad[:-1, 1:], pad[1:, 1:]])       # (ni+1, nj+1)
    I, J = np.meshgrid(np.arange(ni + 1), np.arange(nj + 1), indexing="ij")
    jx = (hash01(I, J, seed) - 0.5) * 2 * jitter * cell
    jy = (hash01(I, J, seed + 7) - 0.5) * 2 * jitter * cell
    X, Y = x0 + I * cell + jx, y0 + J * cell + jy
    G = ground(X.ravel(), Y.ravel()).reshape(X.shape)
    node_h = node_h * (0.85 + 0.3 * hash01(I, J, seed + 13))
    if soft:
        L_ = float(soft.get("length_m", 48.0))
        fr = 0.35 * node_h + 1.0                                     # how far the crowns stand above the lid
        # which way is out at each node of the outline: the sum of its open sides' directions, so the feet of two
        # flanks that meet at a corner are one point (separate feet left slivers standing at every corner)
        NV = np.zeros((ni + 1, nj + 1, 2))
        mp = np.zeros((ni + 2, nj + 2), bool)
        mp[1:-1, 1:-1] = mask
        for (di, dj), nodes in (((-1, 0), ((0, 1), (0, 0))), ((1, 0), ((1, 0), (1, 1))), ((0, -1), ((0, 0), (1, 0))), ((0, 1), ((1, 1), (0, 1)))):
            open_ = mask & ~mp[1 + di:ni + 1 + di, 1 + dj:nj + 1 + dj]
            oi, oj = np.where(open_)
            for a_, b_ in nodes:
                np.add.at(NV, (oi + a_, oj + b_), (di, dj))
        NV /= np.maximum(np.abs(NV).max(axis=2, keepdims=True), 1.0)
        node_h = node_h * float(soft.get("surface", 0.8))
    lines = None if (lines is None or not soft) else (lines & ~mask)
    full = mask if lines is None else (mask | lines)
    ci, cj = np.where(full)
    if not len(ci):
        return 0
    tile = (np.floor((x0 + ci * cell) / tile_m).astype(int), np.floor((y0 + cj * cell) / tile_m).astype(int))
    n_obj = 0
    for ti, tj in sorted(set(zip(*tile))):
        sel = (tile[0] == ti) & (tile[1] == tj)
        a, b = ci[sel], cj[sel]
        verts, uvs, cols, faces = [], [], [], []

        def quad(pts, uv):
            k = len(verts)
            verts.extend(pts)
            uvs.extend(uv)
            faces.append((k, k + 1, k + 2, k + 3))
        if soft:
            tint = soft["tint"](x0 + (a + 0.5) * cell, y0 + (b + 0.5) * cell)
            for n_c, (i, j) in enumerate(zip(a, b)):
                c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                shade = (1.0 - vary * hash01(i // 3, j // 3, seed + 3)) * tint[n_c]
                if lines is not None and lines[i, j]:
                    _hedge_line(quad, cols, lines, full, i, j, x0, y0, cell, top, ground, origin, shade, seed, L_, soft.get("line") or {})
                    continue
                P = [(X[p] - e0, Y[p] - n0, G[p] + node_h[p] - z0) for p in c]
                u0, v0 = 0.02 + 0.6 * hash01(i, j, seed + 21), 0.03 + 0.28 * hash01(i, j, seed + 22)
                du = min(cell / L_, 0.36)
                dv = min(cell / (L_ / 2), 0.4)
                v0 = 0.03 + (0.44 - dv) * hash01(i, j, seed + 22)
                quad(P, [(u0, v0), (u0 + du, v0), (u0 + du, v0 + dv), (u0, v0 + dv)])
                cols.extend([tuple(shade)] * 4)

                def strip(pa, pb, za, zb, ta, tb, k_):
                    """A crown strip from (pa at height za, pb at zb) up to (ta, tb): ragged along its top."""
                    d_ = float(np.hypot(pb[0] - pa[0], pb[1] - pa[1]))
                    us = hash01(i * 4 + k_, j, seed + 23)
                    quad([(pa[0], pa[1], za), (pb[0], pb[1], zb), (pb[0], pb[1], tb), (pa[0], pa[1], ta)],
                         [(us, 0.66), (us + d_ / L_, 0.66), (us + d_ / L_, 0.995), (us, 0.995)])
                    cols.extend([tuple(shade)] * 4)
                for k_, ((di, dj), (p, q)) in enumerate((((-1, 0), (c[3], c[0])), ((1, 0), (c[1], c[2])), ((0, -1), (c[0], c[1])), ((0, 1), (c[2], c[3])))):
                    i2, j2 = i + di, j + dj
                    if 0 <= i2 < ni and 0 <= j2 < nj and mask[i2, j2]:
                        continue
                    pa, pb = (X[p] - e0, Y[p] - n0), (X[q] - e0, Y[q] - n0)
                    d_ = float(np.hypot(pb[0] - pa[0], pb[1] - pa[1]))
                    # the foot stands out from the lid's edge, so the side slopes like the flank of a crown, not a box
                    ka, kb = min(0.3 * node_h[p], 0.45 * cell), min(0.3 * node_h[q], 0.45 * cell)
                    side_k, crown_k, cut = 0.82, 1.0, False
                    nf = soft.get("near")
                    if nf:
                        # near_flanks (capture review 0.19.2 WP7): within to_m of the course a flank is the "flat
                        # green slab" of the captures (Ballahutchin c005_025, 42,733): it slopes out further, sits in
                        # the shade under the crowns, and its crown strip stands taller and more ragged
                        dm = float(nf["dist"]((X[p] + X[q]) / 2, (Y[p] + Y[q]) / 2))
                        t_ = float(np.clip((nf["to_m"] - dm) / max(nf["to_m"] - nf["from_m"], 1.0), 0.0, 1.0))
                        ka, kb = (min(v_ * (1 + t_ * (nf["foot_k"] - 1)), 0.9 * cell) for v_ in (ka, kb))
                        side_k = 0.82 + t_ * (nf["shade"] - 0.82)
                        crown_k = 1.0 + t_ * (nf["crown_k"] - 1.0)
                        # far-slab fix (14 Dec, near_flanks.cutout_within_m): nearer than this the flank is no solid
                        # face in shade but one leaning card of the crown strip (cut-out), from the foot up past the
                        # lid: a wood edge of single crowns over a dark base, with a broken skyline, not an angular
                        # dark slab (Governor's Bridge 59,830, Braddan, Glen Helen in the 0.23.0 renders)
                        cut = dm < float(nf.get("cutout_within_m", 0.0))
                    us = hash01(i * 4 + k_, j, seed + 24)
                    if cut:
                        ta, tb = G[p] + node_h[p] + fr[p] * crown_k - z0, G[q] + node_h[q] + fr[q] * crown_k - z0
                        quad([(pa[0] + NV[p][0] * ka, pa[1] + NV[p][1] * ka, G[p] - 0.5 - z0), (pb[0] + NV[q][0] * kb, pb[1] + NV[q][1] * kb, G[q] - 0.5 - z0),
                              (*pb, tb), (*pa, ta)],
                             [(us, 0.505), (us + d_ / L_, 0.505), (us + d_ / L_, 0.995), (us, 0.995)])
                        cols.extend([tuple(shade * float(nf.get("cutout_shade", 0.8)))] * 4)
                        continue
                    quad([(pa[0] + NV[p][0] * ka, pa[1] + NV[p][1] * ka, G[p] - 0.5 - z0), (pb[0] + NV[q][0] * kb, pb[1] + NV[q][1] * kb, G[q] - 0.5 - z0),
                          (*pb, G[q] + node_h[q] - z0), (*pa, G[p] + node_h[p] - z0)],
                         [(us, 0.03), (us + d_ / L_, 0.03), (us + d_ / L_, 0.03 + min((node_h[q] + 0.5) / (L_ / 2), 0.44)),
                          (us, 0.03 + min((node_h[p] + 0.5) / (L_ / 2), 0.44))])
                    cols.extend([tuple(shade * side_k)] * 4)                 # the solid side sits in shade
                    strip(pa, pb, G[p] + node_h[p] - 0.3 - z0, G[q] + node_h[q] - 0.3 - z0,
                          G[p] + node_h[p] + fr[p] * crown_k - z0, G[q] + node_h[q] + fr[q] * crown_k - z0, k_)
                if soft.get("tufts"):
                    az = np.pi * hash01(i, j, seed + 31)
                    mx, my = np.mean([X[p] for p in c]) - e0, np.mean([Y[p] for p in c]) - n0
                    zc = float(np.mean([G[p] + node_h[p] for p in c])) - z0
                    f_ = float(np.mean([fr[p] for p in c])) * (0.7 + 0.6 * hash01(i, j, seed + 32))
                    hx, hy = 0.7 * cell * np.cos(az), 0.7 * cell * np.sin(az)
                    strip((mx - hx, my - hy), (mx + hx, my + hy), zc - 0.6, zc - 0.6, zc + f_, zc + f_, 7)
            out.add(f"{name}_{n_obj + 1:03d}", material, np.array(verts), np.array(uvs), np.array(faces), np.array(cols), shift=False)
            n_obj += 1
            continue
        for i, j in zip(a, b):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            shade = 1.0 - vary * hash01(i // 3, j // 3, seed + 3)           # patches of darker and lighter canopy
            quad([(X[p] - e0, Y[p] - n0, G[p] + node_h[p] - z0) for p in c], [(X[p], Y[p]) for p in c])
            cols.extend([(shade * 0.95, shade, shade * 0.9)] * 4)
            for (di, dj), (p, q) in (((-1, 0), (c[3], c[0])), ((1, 0), (c[1], c[2])), ((0, -1), (c[0], c[1])), ((0, 1), (c[2], c[3]))):
                i2, j2 = i + di, j + dj
                if 0 <= i2 < ni and 0 <= j2 < nj and mask[i2, j2]:
                    continue
                d_ = float(np.hypot(X[q] - X[p], Y[q] - Y[p]))
                quad([(X[p] - e0, Y[p] - n0, G[p] - 0.5 - z0), (X[q] - e0, Y[q] - n0, G[q] - 0.5 - z0),
                      (X[q] - e0, Y[q] - n0, G[q] + node_h[q] - z0), (X[p] - e0, Y[p] - n0, G[p] + node_h[p] - z0)],
                     [(0.0, 0.0), (d_, 0.0), (d_, node_h[q] + 0.5), (0.0, node_h[p] + 0.5)])
                cols.extend([(shade * 0.8, shade * 0.85, shade * 0.75)] * 4)        # sides sit in shade
        out.add(f"{name}_{n_obj + 1:03d}", material, np.array(verts), np.array(uvs), np.array(faces), np.array(cols))
        n_obj += 1
    return n_obj


# ---- T-007 hedge_lines.min_run_m ----
def short_line_runs(lines, cell, min_run_m):
    """horizon.hedge_lines.min_run_m (T-007, review-v0.36.0 finding 4 / plan item 7): the hedge-line cells of a group
    (8-connected) shorter than min_run_m from end to end. Such a group is one bush or tree, or a fragment of the canopy
    data, standing alone in a field; drawn as a capped piece of hedge wall 7-20 m long it read from the road as a
    flat-topped green box (the field above the Laurel Bank exit, render 14,060 against the 2023 onboard 293.1 s and the
    2022 car film 856.97 s, which show open grass between long, thin field hedges). Length: the longest side of the
    group's bounding box in cells x cell (+1 cell). 0 = none dropped."""
    if min_run_m <= 0 or not lines.any():
        return np.zeros_like(lines, dtype=bool)
    from scipy.ndimage import label, find_objects
    lab, n = label(lines, structure=np.ones((3, 3)))
    drop = np.zeros(n + 1, bool)
    for k, sl in enumerate(find_objects(lab), start=1):
        if sl is None:
            continue
        span = max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) * cell
        drop[k] = span < min_run_m
    return drop[lab] & lines
# ---- end T-007 ----


def _hedge_line(quad, cols, lines, full, i, j, x0, y0, cell, top, ground, origin, shade, seed, L_, lc):
    """One line cell of shell(lines=...): its pieces of thin hedge wall to the line cells after it (east, north, and
    across a corner where neither side cell is a line), or one short piece when it joins none. quad(pts, uv) and cols as
    in shell. lc: horizon.hedge_lines (width_m, crown_k)."""
    e0, n0, z0 = origin
    ni, nj = lines.shape
    w0 = float(lc.get("width_m", 1.6)) / 2
    w1 = w0 * 0.55
    crown_k = float(lc.get("crown_k", 0.25))
    solid_k = float(lc.get("solid_k", 0.6))             # the solid wall to this share of the height, crowns above
    height_k = float(lc.get("height_k", 0.85))          # the canopy data's 80th percentile includes the hedge's trees
    side_k = float(lc.get("side_shade", 0.7))

    def is_line(a_, b_):
        return 0 <= a_ < ni and 0 <= b_ < nj and bool(lines[a_, b_])

    def centre(a_, b_):
        jx = (hash01(a_, b_, seed + 41) - 0.5) * 0.3 * cell
        jy = (hash01(a_, b_, seed + 43) - 0.5) * 0.3 * cell
        return np.array([x0 + (a_ + 0.5) * cell + jx, y0 + (b_ + 0.5) * cell + jy])

    def height(a_, b_):
        return float(top[a_, b_]) * height_k * (0.85 + 0.3 * float(hash01(a_, b_, seed + 13)))

    def degree(a_, b_):
        return sum(is_line(a_ + di, b_ + dj) for di in (-1, 0, 1) for dj in (-1, 0, 1) if di or dj)
    ends = []
    for di, dj in ((1, 0), (0, 1), (1, 1), (1, -1)):
        if not is_line(i + di, j + dj):
            continue
        if di and dj and (is_line(i + di, j) or is_line(i, j + dj)):
            continue                                    # a corner already joined through its side cells
        ends.append((i + di, j + dj))
    pieces = [((i, j), e_) for e_ in ends]
    joined = bool(ends) or any(is_line(i - di, j - dj) for di, dj in ((1, 0), (0, 1), (1, 1), (1, -1)))
    if not joined:
        # a lone line cell: one piece across it, along the way to its nearest block neighbour (else east-west)
        d_ = next(((di, dj) for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)) if 0 <= i + di < ni and 0 <= j + dj < nj
                   and full[i + di, j + dj]), (1, 0))
        pieces = [None]
    a_c = centre(i, j)
    h_a = height(i, j)
    for pc in pieces:
        if pc is None:
            u_ = np.array(d_, float)
            A, B = a_c - u_ * 0.5 * cell, a_c + u_ * 0.5 * cell
            hA = hB = h_a
        else:
            A, B = a_c, centre(*pc[1])
            hA, hB = h_a, height(*pc[1])
        d = B - A
        L = float(np.hypot(*d))
        if L < 1e-3:
            continue
        u = d / L
        A, B = A - u * w1, B + u * w1                   # overlap at the joints
        L = L + 2 * w1
        p = np.array([-u[1], u[0]])                     # left of A -> B
        gA, gB = (float(g_) for g_ in ground(np.array([A[0], B[0]]), np.array([A[1], B[1]])))
        tA, tB = gA + solid_k * hA, gB + solid_k * hB  # top of the solid wall; the crown strip carries on to the hedge top

        def P3(q, z):
            return (q[0] - e0, q[1] - n0, z - z0)
        uv_s = [(0.0, 0.03), (L / L_, 0.03), (L / L_, 0.03 + min((hB + 0.3) / (L_ / 2), 0.44)),
                (0.0, 0.03 + min((hA + 0.3) / (L_ / 2), 0.44))]
        for sgn in (-1.0, 1.0):                         # right side, then left: each faces out
            s_ = p * sgn
            pts = [P3(A + s_ * w0, gA - 0.3), P3(B + s_ * w0, gB - 0.3), P3(B + s_ * w1, tB), P3(A + s_ * w1, tA)]
            if sgn > 0:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            quad(pts, uv_s)
            cols.extend([tuple(shade * side_k)] * 4)
        quad([P3(A - p * w1, tA), P3(B - p * w1, tB), P3(B + p * w1, tB), P3(A + p * w1, tA)],
             [(0.0, 0.25), (L / L_, 0.25), (L / L_, 0.25 + 2 * w1 / (L_ / 2)), (0.0, 0.25 + 2 * w1 / (L_ / 2))])
        cols.extend([tuple(shade)] * 4)
        cell_a, cell_b = (i, j), (pc[1] if pc is not None else (i, j))
        for q_, g_, t_, s2, cc in ((A, gA, tA, -1.0, cell_a), (B, gB, tB, 1.0, cell_b)):   # end caps, facing out along
            if pc is not None and degree(*cc) > 1:                                          # the line: only at its ends
                continue
            e_ = [P3(q_ + p * w0, g_ - 0.3), P3(q_ - p * w0, g_ - 0.3), P3(q_ - p * w1, t_), P3(q_ + p * w1, t_)]
            if s2 > 0:
                e_ = [e_[1], e_[0], e_[3], e_[2]]
            quad(e_, [(0.0, 0.03), (2 * w0 / L_, 0.03), (2 * w0 / L_, 0.2), (0.0, 0.2)])
            cols.extend([tuple(shade * side_k)] * 4)
        us = float(hash01(i * 4 + 9, j, seed + 23))
        # the crowns: from under the solid wall's top to the hedge's own height + crown_k of it, so its skyline is ragged
        za, zb = gA + (solid_k - 0.15) * hA, gB + (solid_k - 0.15) * hB
        strip = [P3(A, za), P3(B, zb), P3(B, gB + hB * (1 + crown_k)), P3(A, gA + hA * (1 + crown_k))]
        uv_t = [(us, 0.55), (us + L / L_, 0.55), (us + L / L_, 0.995), (us, 0.995)]
        quad(strip, uv_t)                               # the ragged top, seen from both sides
        quad([strip[1], strip[0], strip[3], strip[2]], [uv_t[1], uv_t[0], uv_t[3], uv_t[2]])
        cols.extend([tuple(shade)] * 8)


def near_cover(cfg, c, cl_all, e, n, D):
    """Metres each point (e, n) lies inside the near terrain build_track draws (negative: outside it). That terrain
    reaches far_terrain.max_distance_m from the road (D), and only inside the lap's bounding box + far_terrain.margin_m
    (build_track: xs, ys). horizon.fill_terrain_gap false: the box is ignored (as 0.19.2, which left a hole)."""
    far = cfg["far_terrain"]
    cover = float(far.get("max_distance_m", 1500.0)) - D
    if c.get("fill_terrain_gap", True) and cfg.get("route", {}).get("closed", True):
        m = float(far.get("margin_m", 600.0))
        inset = np.minimum.reduce([e - (cl_all[:, 0].min() - m), cl_all[:, 0].max() + m - e,
                                   n - (cl_all[:, 1].min() - m), cl_all[:, 1].max() + m - n])
        cover = np.minimum(cover, inset)
    return cover


def fill_mask(land, keep, corners):
    """T-059: the cells of the island grid under the near terrain (the hole `keep` leaves) that touch land. Together with
    keep it covers every cell with a land corner, so where the game no longer draws the near ground (3 km from each
    piece's centre: the GMT's own range, SEEN 18 Dec 2026) the sea sheet never shows through the course's corridor."""
    return np.any([land[p] for p in corners], axis=0) & ~keep


def ground_fill(track: dict) -> dict | None:
    """config/track.yaml far_view.ground_fill -> {margin_m, reach_m, bin_m} or None (off: the hole, as every build to
    0.38.0). Independent of far_view.enabled: the hole shows with the 13 km clip as with 40 km."""
    gf = (track.get("far_view") or {}).get("ground_fill") or {}
    if not gf.get("enabled", False):
        return None
    return {"margin_m": float(gf.get("margin_m", 6.0)), "reach_m": float(gf.get("reach_m", 210.0)),
            "bin_m": float(gf.get("bin_m", 30.0)), "sea_floor_m": float(gf.get("sea_floor_m", 0.3))}


GROUND_KINDS = ("Terrain", "RaceSurface", "PitLane", "VergeL", "VergeR", "SideRoads", "Water")


def near_ground_points(out_dir: Path, kinds=GROUND_KINDS):
    """(east, north, height) local, of every vertex of the drawn near ground in the build's track_s*/scenery_s* OBJs
    (OBJ x, y up, -north). A ground triangle's surface never dips below its lowest vertex."""
    pts = []
    pre = tuple(f"o {k}" for k in kinds)
    for f in sorted(out_dir.glob("track_s*.obj")) + sorted(out_dir.glob("scenery_s*.obj")) + \
            [x for x in (out_dir / "track.obj", out_dir / "scenery.obj") if x.exists()]:
        on = False
        buf = []
        with f.open() as fh:
            for line in fh:
                c = line[0]
                if c == "o":
                    on = line.startswith(pre) and not line.startswith("o Coll")
                elif c == "v" and on and line[1] == " ":
                    buf.append(line)
        if buf:
            a = np.loadtxt(buf, usecols=(1, 2, 3), ndmin=2)
            pts.append(np.c_[a[:, 0], -a[:, 2], a[:, 1]])
    return np.concatenate(pts) if pts else np.zeros((0, 3))


def fill_heights(GX, GY, GZ, nodes, pts, origin, gf):
    """Heights (absolute) for the fill's nodes: each no higher than the lowest near-ground vertex within reach_m of it
    (on a bin_m grid), minus margin_m, so the fill lies under the near ground everywhere and can be drawn at every
    distance. reach_m (default 210 m = one 150 m cell + 60 m) covers the node's four cells and any ground triangle that
    reaches into them. Nodes with no near ground within reach keep their height. No node goes below sea_floor_m (ASL;
    0.3 m, the island mesh's own land line, 0.8 m over the sea sheet) or its old height if that was lower: lower, the sea
    sheet would show through again on the coasts (Douglas, Kirk Michael, Ramsey) and drag the island cells round it under.
    There the margin is not kept where the near ground itself runs down to sea level; even then no node is above the
    lowest near ground round it (beaches under 0.3 m). Returns (new GZ, lowest-ground map)."""
    from scipy.ndimage import minimum_filter
    e0, n0, z0 = origin
    b = gf["bin_m"]
    x0, y0 = GX.min() - gf["reach_m"], GY.min() - gf["reach_m"]
    nx = int(np.ceil((GX.max() + gf["reach_m"] - x0) / b)) + 1
    ny = int(np.ceil((GY.max() + gf["reach_m"] - y0) / b)) + 1
    lo = np.full((nx, ny), np.inf)
    if len(pts):
        ix = np.floor((pts[:, 0] + e0 - x0) / b).astype(int)
        iy = np.floor((pts[:, 1] + n0 - y0) / b).astype(int)
        ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
        np.minimum.at(lo, (ix[ok], iy[ok]), pts[ok, 2] + z0)
    k = 2 * int(np.ceil(gf["reach_m"] / b)) + 1
    lo = minimum_filter(lo, size=k, mode="constant", cval=np.inf)
    gx = np.clip(np.floor((GX - x0) / b).astype(int), 0, nx - 1)
    gy = np.clip(np.floor((GY - y0) / b).astype(int), 0, ny - 1)
    low = lo[gx, gy]
    out = GZ.copy()
    m = nodes & np.isfinite(low)
    out[m] = np.minimum(GZ[m], low[m] - gf["margin_m"])
    out[m] = np.maximum(out[m], np.minimum(GZ[m], gf.get("sea_floor_m", 0.3)))
    out[m] = np.minimum(out[m], low[m])                    # and never above the near ground (beaches under 0.3 m)
    return out, low


def fill_fit(c: dict) -> dict | None:
    """course.yaml horizon.fill_fit -> {pad_m, keep_within_m} or None (off: every fill node under the lowest near
    ground within reach_m, as 0.40.11)."""
    ff = c.get("fill_fit") or {}
    if not ff.get("enabled", False):
        return None
    return {"pad_m": float(ff.get("pad_m", 30.0)), "keep_within_m": float(ff.get("keep_within_m", 150.0))}


def building_foot(c: dict) -> dict | None:
    """course.yaml horizon.building_foot -> {below_m} or None (off: each far house's walls start 0.5 m under the
    elevation model at its corners, as 0.40.11)."""
    bf = c.get("building_foot") or {}
    if not bf.get("enabled", False):
        return None
    return {"below_m": float(bf.get("below_m", 0.3)), "max_m": float(bf.get("max_m", 16.0))}


def island_low(xs, ys, GZ, drawn, px, py):
    """The lowest node of the drawn island cells under the points (px, py): what the game shows beneath a far house when
    no near ground is drawn there. +inf where no drawn cell lies under any point."""
    h = xs[1] - xs[0]
    i = np.clip(np.floor((np.asarray(px) - xs[0]) / h).astype(int), 0, len(xs) - 2)
    j = np.clip(np.floor((np.asarray(py) - ys[0]) / h).astype(int), 0, len(ys) - 2)
    z = np.minimum.reduce([GZ[i, j], GZ[i + 1, j], GZ[i + 1, j + 1], GZ[i, j + 1]])
    z = np.where(drawn[i, j], z, np.inf)
    return float(z.min())


def _quad_top(z00, z10, z11, z01, u, v):
    """Height of a 150 m quad (corners 00, 10, 11, 01 as horizon.py writes them) at (u, v) in [0, 1]: the higher of its
    two possible splits into triangles, since the exporter and the renderer choose the diagonal themselves."""
    a = np.where(u >= v, z00 + u * (z10 - z00) + v * (z11 - z10), z00 + v * (z01 - z00) + u * (z11 - z01))
    b = np.where(u + v <= 1, z00 + u * (z10 - z00) + v * (z01 - z00), z11 + (1 - u) * (z01 - z11) + (1 - v) * (z10 - z11))
    return np.maximum(a, b)


def _cell_points(GX, GY, cells, pts, origin, pad_m):
    """Near-ground points (absolute) against the cells they lie in or within pad_m of: (cell i, cell j, u, v, z), u and v
    clamped to the cell. Only cells marked in `cells`."""
    e0, n0, z0 = origin
    h = float(GX[1, 0] - GX[0, 0])
    x0, y0 = float(GX[0, 0]), float(GY[0, 0])
    fx, fy = (pts[:, 0] + e0 - x0) / h, (pts[:, 1] + n0 - y0) / h
    ci, cj = np.floor(fx).astype(int), np.floor(fy).astype(int)
    p = pad_m / h
    out = []
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = ci + di, cj + dj
            u, v = fx - i, fy - j
            ok = (u >= -p) & (u <= 1 + p) & (v >= -p) & (v <= 1 + p) & (i >= 0) & (j >= 0) & \
                (i < cells.shape[0]) & (j < cells.shape[1])
            ok[ok] = cells[i[ok], j[ok]]
            out.append((i[ok], j[ok], np.clip(u[ok], 0, 1), np.clip(v[ok], 0, 1), pts[ok, 2] + z0))
    return [np.concatenate(k) for k in zip(*out)]


def fill_fit_heights(GX, GY, GZ, fill, pts, origin, gf, ff, D):
    """T-064 (19 Dec 2026, horizon.fill_fit): the fill's nodes lowered only as far as each cell needs to lie under the near
    ground inside it (and pad_m round it) by margin_m, instead of under the lowest near ground within reach_m (210 m).
    Start from the island mesh's own height (the elevation model at the node, sunk sink_m); for each fill cell the most
    any near-ground vertex in it pokes above (vertex - margin_m), with the quad drawn on either diagonal, is that cell's
    drop; a node goes down by the largest drop of the fill cells round it. Lowering all four corners of a cell by L lowers
    every point of it by at least L, so each cell ends under every near-ground vertex in it by the margin. Then as
    fill_heights: no node under min(its height, sea_floor_m), none above the lowest near ground round it (beaches). Fill
    nodes nearer the centre line than keep_within_m keep fill_heights' height (the collision ground's band is untouched
    in the far mesh too), eased to the fitted height over the next keep_within_m.
    Why: from the Mountain the fill, a median 27 m under the land (95 % 89 m), let the sight line run on over Douglas,
    Onchan and the valleys to the sea (review-v0.40.4 finding 7; docs/far-view.md T-064). Returns (new GZ, fill_heights'
    lowest-ground map, per-cell violation (metres the fill stands over vertex - margin; <= 0 is under), the cells held at
    the sea floor, stats)."""
    nodes = _nodes_of(fill)
    old, low_r = fill_heights(GX, GY, GZ, nodes, pts, origin, gf)
    i, j, u, v, z = _cell_points(GX, GY, fill, pts, origin, ff["pad_m"])
    floor_m = gf.get("sea_floor_m", 0.3)
    corners = ((0, 0), (1, 0), (1, 1), (0, 1))

    def cells_to_nodes(vals, empty, op):
        out = np.full(GX.shape, empty)
        for a, b in corners:
            sl = (slice(a, a + fill.shape[0]), slice(b, b + fill.shape[1]))
            out[sl] = op(out[sl], np.where(fill, vals, empty))
        return out

    def violation(Zn):
        top = _quad_top(Zn[i, j], Zn[i + 1, j], Zn[i + 1, j + 1], Zn[i, j + 1], u, v)
        out = np.full(fill.shape, -np.inf)
        np.maximum.at(out, (i, j), top - (z - gf["margin_m"]))
        return out
    need = np.clip(violation(GZ), 0, None)
    need[~np.isfinite(need)] = 0.0
    drop = cells_to_nodes(need, 0.0, np.maximum)
    lowc = np.full(fill.shape, np.inf)
    np.minimum.at(lowc, (i, j), z)
    lown = cells_to_nodes(lowc, np.inf, np.minimum)
    fit = GZ - drop
    # the sea floor, as fill_heights: no node under min(its height, sea_floor_m), but a node the floor raises goes no
    # higher than the lowest near ground round it (beaches under 0.3 m)
    fit = np.maximum(fit, np.minimum(np.minimum(GZ, floor_m), lown))
    held = nodes & (fit > GZ - drop + 1e-6)                                # nodes the floor or a beach held up
    w = smoothstep((D - ff["keep_within_m"]) / ff["keep_within_m"]) if ff["keep_within_m"] > 0 else np.ones(GX.shape)
    new = np.where(nodes, old + (fit - old) * w, GZ)
    floor_c = np.zeros(fill.shape, bool)
    for a, b in corners:
        floor_c |= held[a:a + fill.shape[0], b:b + fill.shape[1]]
    # a cell whose corners blend old and fitted heights may poke up: those corners go back to fill_heights' (which lie
    # under every near-ground vertex within reach), until no cell but the sea-floor ones does
    for _ in range(20):
        bad = (violation(new) > 1e-6) & fill & ~floor_c
        if not bad.any():
            break
        back = _nodes_of(bad)
        new[back] = np.minimum(new[back], old[back])
    viol = violation(new)
    raised = nodes & (new > old + 1e-6)
    chk = np.isfinite(viol) & ~floor_c
    stats = {"fit_nodes_raised": int(raised.sum()),
             "fit_raise_m_median": round(float(np.median((new - old)[raised])), 1) if raised.any() else 0.0,
             "fit_raise_m_p95": round(float(np.percentile((new - old)[raised], 95)), 1) if raised.any() else 0.0,
             "fit_drop_m_median": round(float(np.median((GZ - new)[nodes])), 1),
             "fit_drop_m_p95": round(float(np.percentile((GZ - new)[nodes], 95)), 1),
             "fit_nodes_kept_near_road": int((nodes & (w <= 0)).sum()),
             "fit_cells_checked": int(np.isfinite(viol).sum()),
             "fit_cell_violation_max_m": round(float(viol[chk].max()), 3) if chk.any() else 0.0,
             "fit_cells_at_sea_floor": int((np.isfinite(viol) & floor_c).sum())}
    return new, low_r, viol, floor_c, stats


R_EARTH_M = 6371000.0


def sea_curve(c: dict) -> dict | None:
    """course.yaml horizon.sea_curve -> {cell_m, from_coast_m, k} or None (off: one flat sheet of 12 x 12 cells at
    -0.5 m, as 0.40.11)."""
    sc_ = c.get("sea_curve") or {}
    if not sc_.get("enabled", False):
        return None
    return {"cell_m": float(sc_.get("cell_m", 5000.0)), "from_coast_m": float(sc_.get("from_coast_m", 3000.0)),
            "k": float(sc_.get("k", 0.13))}


def curve_drop(s, k=0.13):
    """Metres the sea surface lies below a tangent plane s metres away, refraction k (0.13, the coefficient far_coasts
    used for the skyline across the sea)."""
    return np.asarray(s, float) ** 2 / (2 * R_EARTH_M) * (1 - k)


def sea_drop(SX, SY, xs, ys, land, scurve):
    """T-064 (horizon.sea_curve): how far each sea-sheet node lies under -0.5 m: the earth's curve over its distance
    offshore (from the island's land on the 150 m grid) beyond from_coast_m. The game's world is flat, so a flat sheet
    drawn to the 40 km clip put the sea's far edge 0.1-0.16 degrees above the true horizon everywhere but on the
    Mountain's top (from 240 m at the Creg: edge -0.34, horizon -0.46; from 85 m at Governor's: -0.12 / -0.28), a band
    of sea too tall over the land. Reckoned from the coast, not from the rider (a fixed mesh cannot follow the camera):
    from the Creg 4-5 km inland the far edge comes to -0.46, from Kate's -0.59 against -0.54 (ESTIMATED). Nil within
    from_coast_m, so the shore, the island's own cells (which dip to -3 m under the sheet) and the T-059 sea floor are as
    before."""
    from scipy.ndimage import distance_transform_edt
    h = float(xs[1] - xs[0])
    off = distance_transform_edt(~land) * h
    i = np.clip(np.round((SX - xs[0]) / h).astype(int), 0, len(xs) - 1)
    j = np.clip(np.round((SY - ys[0]) / h).astype(int), 0, len(ys) - 1)
    return curve_drop(np.clip(off[i, j] - scurve["from_coast_m"], 0, None), scurve["k"])


def _nodes_of(cells):
    """Nodes (corners) of the marked cells of a grid one larger each way."""
    n = np.zeros((cells.shape[0] + 1, cells.shape[1] + 1), bool)
    for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
        n[a:a + cells.shape[0], b:b + cells.shape[1]] |= cells
    return n


def main(section="lap", config=None):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from project import read
    import build_track as bt
    import scenery as sc
    import shapely
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter, binary_opening, binary_closing
    cfg, root, work = read(config)
    c = {**DEFAULTS, **(cfg.get("horizon") or {})}
    out_dir = work / "build" / section
    if not c["enabled"]:
        for f in ("scenery_horizon.obj", "scenery_horizon.mtl"):
            (out_dir / f).unlink(missing_ok=True)
        print("horizon: off")
        return
    info = yaml.safe_load((out_dir / "build_info.yaml").read_text())
    e0, n0 = sc.TO_GRID.transform(info["origin_lon"], info["origin_lat"])
    z0 = float(info["origin_height_asl_m"])
    origin = (e0, n0, z0)
    cl_all = np.array([(float(r["x_east"]) + e0, float(r["y_north"]) + n0) for r in csv.DictReader((out_dir / "centreline.csv").open())])
    cl = cl_all[::8]
    tree = cKDTree(cl)
    cl_st = np.array([float(r["station_m"]) for r in csv.DictReader((out_dir / "centreline.csv").open())])
    dist = lambda e, n: tree.query(np.c_[np.ravel(e), np.ravel(n)])[0].reshape(np.shape(e))      # noqa: E731
    dem = bt.Dem(root / cfg["data"]["dem"], cfg["elevation"]["dem_smooth_px"], cfg["elevation"].get("ground_opening_px", 0))
    ground = lambda e, n: dem.at(np.asarray(e), np.asarray(n))      # noqa: E731
    sco = {**sc.DEFAULTS, **(cfg.get("scenery") or {})} if hasattr(sc, "DEFAULTS") else (cfg.get("scenery") or {})
    near_m = float(cfg["far_terrain"].get("max_distance_m", 1500.0))
    tpath = root / "config/track.yaml"            # T-059: track.yaml far_view.ground_fill (None = off, as 0.38.0)
    gfill = ground_fill(yaml.safe_load(tpath.read_text()) if tpath.exists() else {})
    out = Out()
    stats = {}
    import farland
    fl = {**farland.DEFAULTS, **(c.get("far_land") or {})}
    sb = fl.get("sea_blue") or {}                  # T-029 (17 Dec): a bluer sea with less baked haze; off = as 0.36.0
    if sb.get("enabled", False):
        fl.update({k: sb[k] for k in ("sea_rgb", "sea_haze_max") if k in sb})
    haze_rgb = np.asarray(fl["haze_rgb"], float) / 255.0
    # T-052: haze reckoned from the Mountain too (far_land.mountain_haze), over the whole lap's line so a section build
    # bakes what the lap would
    lap_rows = list(csv.DictReader(open(root / "data/course_centreline.csv", encoding="utf-8")))
    haze_dist = farland.mountain_distance(fl, dist, [(float(r["easting"]), float(r["northing"])) for r in lap_rows],
                                          [float(r["station_m"]) for r in lap_rows]) or dist

    def haze(e, n):
        """Share of the horizon colour at (e, n): by distance from the course (the rider is never nearer than that),
        or from the Mountain road (far_land.mountain_haze)."""
        return farland.haze_share(fl, haze_dist(e, n))

    def canopy_tint(e, n):
        """Vertex colours for the far_treeline atlas: the near canopy colour, paler and bluer with distance."""
        f = np.atleast_1d(haze(e, n))[:, None]
        want = np.asarray(c.get("canopy_rgb", [60, 80, 46]), float) / 255.0 * (1 - f) + haze_rgb * f
        return np.clip(want / farland.TREELINE_MEAN, 0, 1)
    soft = bool(c.get("soft_treeline", True))
    # near_flanks (capture review 0.19.2 WP7, "far slabs"): FarWoods and FarHedges flanks nearer the course than to_m.
    # SEEN: the slab in the 0.19.2 game (Ballahutchin c005_025, 42,733 c025_001, 13,772, Sulby) where the 2023 film
    # shows a field's far edge of single crowns over dark shade. ESTIMATED: every number. enabled: false = as 0.19.2.
    nf_c = c.get("near_flanks") or {}
    near_fl = ({"dist": dist, "from_m": float(nf_c.get("from_m", 80.0)), "to_m": float(nf_c.get("to_m", 300.0)),
                "foot_k": float(nf_c.get("foot_k", 2.2)), "shade": float(nf_c.get("shade", 0.55)),
                "crown_k": float(nf_c.get("crown_k", 1.6)),
                "cutout_within_m": float(nf_c.get("cutout_within_m", 0.0)),
                "cutout_shade": float(nf_c.get("cutout_shade", 0.8))} if nf_c.get("enabled", False) else None)

    # ------------------------------------------------------------------ the island and the sea
    h = float(c["cell_m"])
    half = float(c["extent_m"])
    cx, cy = (cl[:, 0].min() + cl[:, 0].max()) / 2, (cl[:, 1].min() + cl[:, 1].max()) / 2
    xs = np.arange(np.floor((cx - half) / h) * h, cx + half + h, h)
    ys = np.arange(np.floor((cy - half) / h) * h, cy + half + h, h)
    GX, GY = np.meshgrid(xs, ys, indexing="ij")
    GZ = ground(GX.ravel(), GY.ravel()).reshape(GX.shape)
    D = dist(GX, GY)
    land = GZ > 0.3
    GZ = np.where(land, GZ, -3.0)                                   # the shore dips under the sea sheet
    # Cover: how far each node lies inside the near terrain (build_track draws it to far_terrain.max_distance_m from
    # the road, but only inside the lap's bounding box + far_terrain.margin_m). 0.19.3 (Chris, 13 Dec: "the distant
    # horizon still shows sea and coastline" down Bray Hill): the island mesh started 1,200 m from the road
    # everywhere, so beyond the box edge, 600 to 1,200 m off the road at the lap's four extremes (south of
    # Quarterbridge, 1,947; Ramsey; the west at 13,700; the north), there was no ground at all and the sea sheet
    # showed through: from Bray Hill a bay with a shore straight ahead over Pulrose and Kewaigue. With
    # fill_terrain_gap the island mesh starts where the near terrain really stops. false = as 0.19.2.
    cover = near_cover(cfg, c, cl_all, GX, GY, D)
    GZ = GZ - c["sink_m"] * (1 - smoothstep((2 * h - cover) / (4 * h)))      # under the near terrain where they overlap
    I, J = np.meshgrid(np.arange(len(xs) - 1), np.arange(len(ys) - 1), indexing="ij")
    corners = [(I, J), (I + 1, J), (I + 1, J + 1), (I, J + 1)]
    keep = np.any([land[p] for p in corners], axis=0) & (np.max([cover[p] for p in corners], axis=0) < 2 * h)
    stats["terrain_gap_cells_filled"] = int((keep & (np.min([D[p] for p in corners], axis=0) <= near_m - 2 * h)).sum())
    ce, cn = GX[:-1, :-1] + h / 2, GY[:-1, :-1] + h / 2
    cz = np.mean([GZ[p] for p in corners], axis=0)
    mat = np.full(I.shape, "grass_terrain", dtype=object)
    area = shapely.box(xs[0], ys[0], xs[-1], ys[-1])
    order = {"field": 0, "lawn": 1, "scrub": 2, "woodland": 3, "far_town": 4}
    layers = []
    for r, g in sc.load(root / "data/raw/iom_land_cover.parquet", area):
        m = {"forest": "woodland", "shrub": "scrub", "wetland": "scrub", "urban": "far_town", "crop": "field", "grass": "field"}.get(r["subtype"])
        if m and g.geom_type in ("Polygon", "MultiPolygon"):
            layers.append((order[m], m, g))
    mat[(cz > c["moor_above_m"])] = "scrub"                          # the hill line: moorland above it
    for _, m, g in sorted(layers, key=lambda t: t[0]):
        mat[shapely.contains_xy(g, ce, cn)] = m
    node = lambda p: p[0] * len(ys) + p[1]      # noqa: E731
    # T-059 (18 Dec 2026): the fill of the hole under the near terrain (far_view.ground_fill). The game draws each near
    # ground piece only while its centre is within 3,000 m (SEEN in three 0.36.0 stills), so beyond that the sea sheet
    # showed through the course's corridor. The fill's cells go into the island tiles themselves (no new objects), and
    # every node they use is lowered below the lowest near ground round it, so they never show through it near the car.
    fill = fill_mask(land, keep, corners) if gfill else None
    if fill is not None:
        fnodes = np.zeros(GX.shape, bool)
        for p in corners:
            fnodes[p[0][fill], p[1][fill]] = True
        pts = near_ground_points(out_dir)
        if not len(pts):        # without the near ground the fill would stand at the island's own height, above the road
            raise SystemExit(f"horizon: far_view.ground_fill is on but {out_dir} holds no near ground (track_s*.obj, "
                             "scenery_s*.obj): run build_track.py first, or set ground_fill.enabled false")
        GZ_new, low = fill_heights(GX, GY, GZ, fnodes, pts, origin, gfill)
        drop = (GZ - GZ_new)[fnodes]
        stats.update(fill_cells=int(fill.sum()), fill_triangles=int(2 * fill.sum()), fill_nodes=int(fnodes.sum()),
                     fill_ground_points=int(len(pts)), fill_nodes_without_ground=int((fnodes & ~np.isfinite(low)).sum()),
                     fill_drop_m_median=round(float(np.median(drop)), 1), fill_drop_m_p95=round(float(np.percentile(drop, 95)), 1),
                     fill_drop_m_max=round(float(drop.max()), 1),
                     fill_nodes_at_sea_floor=int((fnodes & (GZ_new > low - gfill["margin_m"] + 1e-6)).sum()),
                     fill_nodes_above_near_ground=int((fnodes & (GZ_new > low)).sum()))
        ffit = fill_fit(c)          # T-064: each fill cell lowered only as far as it needs (None = as 0.40.11)
        if ffit is None:
            np.savez_compressed(out_dir / "horizon_fill_nodes.npz", e=GX[fnodes], n=GY[fnodes], z=GZ_new[fnodes],
                                low=low[fnodes], margin=gfill["margin_m"], sea_floor=gfill["sea_floor_m"])
            # tests/checks: z <= low - margin, except at the sea floor
        else:
            GZ_new, _, viol, floor_c, fst = fill_fit_heights(GX, GY, GZ, fill, pts, origin, gfill, ffit, D)
            stats.update(fst)
            ok = np.isfinite(viol)
            np.savez_compressed(out_dir / "horizon_fill_nodes.npz", e=GX[fnodes], n=GY[fnodes], z=GZ_new[fnodes],
                                low=low[fnodes], margin=gfill["margin_m"], sea_floor=gfill["sea_floor_m"], mode="fit",
                                cell_violation=viol[ok], cell_at_sea_floor=floor_c[ok])
            # tests/checks: every checked cell's violation <= 0, except the sea-floor cells
        GZ = GZ_new
    else:
        (out_dir / "horizon_fill_nodes.npz").unlink(missing_ok=True)
    drawn = keep | fill if fill is not None else keep
    V = np.c_[GX.ravel() - e0, GY.ravel() - n0, GZ.ravel() - z0]
    UV = np.c_[GX.ravel(), GY.ravel()]
    quads = np.stack([node(p) for p in corners], axis=-1)
    n_h = 0
    if fl["enabled"] and farland.COLOUR.exists():
        # v16s, the far view: one colour map per tile (pipeline/farland.py: field parcels in their measured colours,
        # hedge and bank lines, woods, roofs, roads, haze by distance), instead of four flat materials.
        T = float(fl["tile_m"])
        assert T % h == 0, f"horizon.far_land.tile_m {T} must be a multiple of horizon.cell_m {h}"
        ti, tj = np.floor(ce / T).astype(int), np.floor(cn / T).astype(int)
        keys = sorted(set(zip(ti[keep].tolist(), tj[keep].tolist())))
        extra = sorted(set(zip(ti[drawn].tolist(), tj[drawn].tolist())) - set(keys))     # fill-only tiles (none on the lap)
        map_keys = sorted(set(keys) | set(extra))
        sizes, fstats = farland.tiles(fl, map_keys, T, dist, out_dir / "farland", sea=(cx - half, cy - half, 2 * half),
                                      haze_dist=haze_dist)
        stats.update(fstats)

        def tile_uv(a, b):
            px = sizes[f"far_land_{a}_{b}"]
            # metres from the tile's south-west corner, drawn in by half a texel so the map's edge never wraps
            return (0.5 + (np.c_[GX.ravel(), GY.ravel()] - [a * T, b * T]) / T * (px - 1)) / px * T
        for a, b in keys + extra:
            n_h += 1
            out.add(f"Horizon_{n_h:03d}", f"far_land_{a}_{b}", V, tile_uv(a, b), quads[drawn & (ti == a) & (tj == b)], shift=False)
        if fill is not None:
            stats["fill_only_tiles"] = len(extra)
    else:
        ti, tj = np.floor(ce / c["tile_m"]).astype(int), np.floor(cn / c["tile_m"]).astype(int)
        for a, b in sorted(set(zip(ti[drawn], tj[drawn]))):
            here = drawn & (ti == a) & (tj == b)
            for m in np.unique(mat[here]):
                n_h += 1
                out.add(f"Horizon_{n_h:03d}", str(m), V, UV, quads[here & (mat == m)])
    stats["horizon_cells"] = int(keep.sum())
    stats["horizon_objects"] = n_h
    scurve = sea_curve(c)      # T-064: the sea falls away with the earth's curve offshore (None = flat, as 0.40.11)
    ns = 13 if scurve is None else int(np.ceil(2 * half / scurve["cell_m"])) + 1
    sx = np.linspace(cx - half, cx + half, ns)
    sy = np.linspace(cy - half, cy + half, ns)
    SX, SY = np.meshgrid(sx, sy, indexing="ij")
    si, sj = np.meshgrid(np.arange(ns - 1), np.arange(ns - 1), indexing="ij")
    sq = np.stack([si * ns + sj, (si + 1) * ns + sj, (si + 1) * ns + sj + 1, si * ns + sj + 1], -1).reshape(-1, 4)
    SZ = np.full(SX.size, -0.5 - z0)
    if scurve is not None:
        drop_s = sea_drop(SX, SY, xs, ys, land, scurve)
        SZ = SZ - drop_s.ravel()
        stats.update(sea_curve_nodes=int(ns * ns), sea_curve_triangles=int(2 * (ns - 1) ** 2),
                     sea_curve_drop_m_max=round(float(drop_s.max()), 1),
                     sea_curve_drop_m_at_40km_offshore=round(float(curve_drop(40000.0 - scurve["from_coast_m"], scurve["k"])), 1))
    if n_h and fl["enabled"]:       # the sea's own colour map (farland.Land.sea): blue, lighter shallows, haze towards the horizon
        spx = int(fl["sea_px"])
        suv = (0.5 + (np.c_[SX.ravel(), SY.ravel()] - [cx - half, cy - half]) / (2 * half) * (spx - 1)) / spx * (2 * half)
        out.add("Sea", "far_land_sea", np.c_[SX.ravel() - e0, SY.ravel() - n0, SZ], suv, sq, shift=False)
    else:
        out.add("Sea", "water", np.c_[SX.ravel() - e0, SY.ravel() - n0, SZ], np.c_[SX.ravel(), SY.ravel()], sq)

    # ------------------------------------------------------------------ woodland and field boundaries (canopy height)
    canopy = root / "data/raw/canopy_height.tif"
    if canopy.exists():
        import rasterio
        with rasterio.open(canopy) as ds:
            H = ds.read(1)                                           # whole metres, uint8
            T = ds.transform
        res = float(T.a)

        def blocks(cell):
            b = max(1, int(round(cell / res)))
            hh, ww = (H.shape[0] // b) * b, (H.shape[1] // b) * b
            B = H[:hh, :ww].reshape(hh // b, b, ww // b, b).transpose(0, 2, 1, 3).reshape(hh // b, ww // b, b * b)
            # raster rows run north to south: flip to [east, north] cells from the south-west corner
            flip = lambda a: a[::-1].T      # noqa: E731
            return b * res, T.c, T.f - hh * res, B, flip

        # The single trees stop at scenery.woods_reach_m, or nearer where scenery.max_trees cut them (v16q: 61,162
        # crowns within 120 m, 40,000 kept, so none beyond 75 m of the road edge; build_info trees_kept_within_m).
        # The shells start where the trees really stop, not where they were meant to.
        woods_from = min(float(sco.get("woods_reach_m", 120.0)), float(info.get("trees_kept_within_m") or 1e9)) - 15.0
        stats["canopy_shells_from_m"] = round(woods_from, 1)
        cell, x0, y0, B, flip = blocks(c["woods_cell_m"])
        share = flip((B >= c["woods_min_m"]).mean(axis=2))
        top = flip(np.percentile(B, 80, axis=2))
        ii, jj = np.meshgrid(np.arange(share.shape[0]), np.arange(share.shape[1]), indexing="ij")
        dd = dist(x0 + (ii + 0.5) * cell, y0 + (jj + 0.5) * cell)
        wood = (share >= c["woods_share"]) & (dd > woods_from) & (dd < c["far_woods_m"])
        wood = binary_closing(wood, np.ones((2, 2))) & (dd > woods_from)
        # far-slab fix (14 Dec): where scenery.far_tree_cards.zones has cheap tree cards (TreesFar) out to reach_m, no
        # shell nearer than that: its flat dark flank stood as a slab behind the cards (Governor's Bridge, Braddan, Glen
        # Helen in the 0.23.0 renders). Cells by their nearest centre-line row's lap station and side.
        ftc = sco.get("far_tree_cards") or {}
        zones = [z_ for z_ in (ftc.get("zones") or []) if ftc.get("enabled", False) and z_.get("enabled", True)
                 and ftc.get("clear_shells", True)]
        ztree = cKDTree(cl_all) if zones else None

        def in_zone(e_, n_, margin=0.0):
            if not zones:
                return np.zeros(np.shape(e_), bool)
            pts = np.c_[np.ravel(e_), np.ravel(n_)]
            d_, i_ = ztree.query(pts)
            j_ = np.clip(i_ + 1, 0, len(cl_all) - 1)
            k_ = np.clip(j_ - 1, 0, len(cl_all) - 2)
            tx, ty = cl_all[k_ + 1, 0] - cl_all[k_, 0], cl_all[k_ + 1, 1] - cl_all[k_, 1]
            left = tx * (pts[:, 1] - cl_all[i_, 1]) - ty * (pts[:, 0] - cl_all[i_, 0]) >= 0
            st_ = cl_st[i_]
            m = np.zeros(len(pts), bool)
            for z_ in zones:
                a = (st_ >= float(z_["from_m"])) & (st_ <= float(z_["to_m"])) & (d_ < float(z_.get("reach_m", 200.0)) + margin)
                sd = z_.get("side", "B")
                m |= a & (left if sd == "L" else ~left if sd == "R" else True)
            return m.reshape(np.shape(e_))
        # near_flanks.film_woods_only (review-v0.27.0 finding 3): nearer the course than within_m, a wood shell stands only
        # where the films show woodland on that side (data/roadside_survey.csv: a `trees_back` row, or a note naming
        # woods, a plantation or trees beyond) within window_m along the road, or where nothing is surveyed; elsewhere
        # the canopy data's crowns 40-150 m off stood as flat green curtains where the films show open fields and single
        # trees (Ballacraine, Ballaspur, Ginger Hall). The single trees nearer in are the near scenery's, unchanged.
        fw_c = (c.get("near_flanks") or {}).get("film_woods_only") or {}
        film_open = None
        if fw_c.get("enabled", False):
            film_open = film_open_mask(root, cl_all, cl_st, fw_c)
            fo = film_open(x0 + (ii + 0.5) * cell, y0 + (jj + 0.5) * cell)
            stats["far_wood_cells_film_open"] = int((wood & fo).sum())
            wood &= ~fo
        if zones:
            zc = in_zone(x0 + (ii + 0.5) * cell, y0 + (jj + 0.5) * cell, float(ftc.get("shell_margin_m", 0.0)))
            stats["far_wood_cells_left_to_cards"] = int((wood & zc).sum())
            wood &= ~zc
        # shells_beyond_cards (15 Dec, review-v0.33.0 finding 11 / plan 8, the far-field "sawtooth"): the lap's single trees
        # stop about 79 m from the edge (max_trees), so FarWoods started 64 m from the centre line, and the near-flank
        # cut-out (near_flanks.cutout_within_m) stood each cell's road-facing side as one leaning card of the crown strip,
        # crown_k x tall: flat walls of flame-shaped spikes 20-100 m off the road where the 2023 film shows fields, a low
        # wall and single trees (Greeba Castle 9,380 L at 194.0 s, St Ninian's 620 L at 25.43 s, the Hairpin 39,200 R).
        # The same canopy is drawn there already as single crowns (dressing woodland: TreesFar cards from where the single
        # trees stop out to woodland.far_reach_m). Now no FarWoods cell, and no tree-tall FarHedges or copse cell, nearer
        # the centre line than far_reach_m + margin_m: the cards draw it. Low field hedges stay (low_hedges below).
        # SEEN: the renders of each kind alone at 9,380 (FarWoods and FarHedges draw the spikes; TreesFar round crowns).
        # ESTIMATED: margin_m. enabled: false = as 0.33.0.
        sbc_ = c.get("shells_beyond_cards") or {}
        cards_to = None
        if sbc_.get("enabled", False):
            dpath_ = root / "config/dressing.yaml"
            wl_ = ((yaml.safe_load(dpath_.read_text(encoding="utf-8")) or {}).get("woodland") or {}) if dpath_.exists() else {}
            if wl_.get("enabled", False):
                cards_to = float(wl_.get("far_reach_m", 150.0)) + float(sbc_.get("margin_m", 0.0))
                near_c = (dd < cards_to)
                stats["far_wood_cells_left_to_crown_cards"] = int((wood & near_c).sum())
                wood &= ~near_c
                stats["shells_beyond_cards_m"] = round(cards_to, 1)
        # ---- T-121 parkland_far_woods_t121 ----
        # Where the films name parkland or pasture on a side, no FarWoods cell nearer the centre line than within_m (the
        # reach of the cut-out flank cards): SEEN 2023 onboard 724.9-729.7 s and 2022 car film 2,021.5-2,038 s, mown grass
        # under single parkland trees at the K tree, where the shell stood as tall spiky cards. The cells it drops still
        # keep FarHedges off them (wood_fine below), so no copse block takes their place; the field's far hedge and tree
        # line (FarHedges) stay. ESTIMATED: within_m. enabled: false = as 0.40.20.
        pk_ = sco.get("parkland_far_woods_t121") or {}
        wood_veto = None
        if pk_.get("enabled", False):
            po = parkland_open_mask(root, cl_all, cl_st, pk_)(x0 + (ii + 0.5) * cell, y0 + (jj + 0.5) * cell)
            stats["far_wood_cells_parkland_open"] = int((wood & po).sum())
            wood_veto = wood.copy()
            wood &= ~po
        # ---- end T-121 ----
        stats["far_wood_cells"] = int(wood.sum())
        stats["far_wood_km2"] = round(float(wood.sum() * cell * cell / 1e6), 2)
        stats["far_wood_objects"] = shell(out, "FarWoods", "far_treeline" if soft else "far_canopy", x0, y0, cell, wood,
                                          np.clip(top, 4.0, 30.0) * 0.92, ground, c["woods_tile_m"], origin, jitter=0.3, seed=1,
                                          soft={"tint": canopy_tint, "tufts": True, "near": near_fl} if soft else None)
        wood_fine = wood if wood_veto is None else wood_veto      # T-121: the dropped parkland cells stay off FarHedges

        cell_h, x0h, y0h, Bh, fliph = blocks(c["hedge_cell_m"])
        p80 = fliph(np.percentile(Bh, 80, axis=2))
        cover = fliph((Bh >= c["hedge_min_m"]).mean(axis=2))
        ih, jh = np.meshgrid(np.arange(p80.shape[0]), np.arange(p80.shape[1]), indexing="ij")
        ex, ny = x0h + (ih + 0.5) * cell_h, y0h + (jh + 0.5) * cell_h
        dh = dist(ex, ny)
        hedge_from = float(sco.get("canopy_hedge_reach_m", 6.0)) + 6.0
        # 0.18.0 (review-v16w plan item 8): a shell's solid side and lid, seen from the road at 12 to 25 m, read as a
        # flat green slab taller than the rider (Gooseneck 40,880 L); nearer than far_hedges_from_m (from the centre
        # line) no shell is drawn. The roadside edge itself comes from the films and the near scenery. 0 = as 0.17.0.
        hedge_from = max(hedge_from, float(c.get("far_hedges_from_m", 0.0)))
        stats["far_hedges_from_m"] = round(hedge_from, 1)
        tall = (cover >= 0.25) & (p80 >= c["hedge_min_m"])
        # a boundary is narrow: drop whatever survives an opening 3 cells wide (woods, copses, gardens)
        blob = binary_opening(tall, np.ones((3, 3)))
        blob = binary_closing(blob, np.ones((3, 3)))
        # hedge_max_m no longer caps what counts (it never did: only the drawn height was cut to hedge_max_m + 2);
        # a line of trees is drawn at its own height up to far_treeline_max_m
        hedge = tall & ~blob & (dh > hedge_from) & (dh < c["far_hedges_m"])
        wi = np.clip(((ex - x0) / cell).astype(int), 0, wood_fine.shape[0] - 1)
        wj = np.clip(((ny - y0) / cell).astype(int), 0, wood_fine.shape[1] - 1)
        hedge &= ~wood_fine[wi, wj]
        # single cells are noise (a bush, a shed): keep cells with a neighbour
        nb = sum(np.roll(np.roll(hedge, a_, 0), b_, 1) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)) - hedge
        hedge &= nb >= 1
        # 0.18.0 (review-v16w plan item 8, "green mass in near crowns"): within the single-tree zone (nearer than
        # canopy_shells_from_m) every canopy square as tall as a tree (scenery.canopy_tree_min_m) is already drawn
        # by the near scenery as a single tree, or left open on purpose (films clear, a building, a side road).
        # A tree line drawn here as well stood as a solid far_treeline shell up to far_treeline_max_m tall from
        # 12 m off the road: the flat green slabs at the Gooseneck (40,880 L), Quarterbridge (1,905 L), Braddan and
        # the Grandstand (60,650 R) in the renders, and the hedge box above the trees at 36.2 km in the v16q game
        # capture (fin2). Low hedges (shorter than a tree) stay: the near scenery draws no field hedge beyond
        # canopy_hedge_reach_m. false = as 0.17.0.
        if c.get("far_hedges_clear_trees", True):
            tree_tall = (p80 >= float(sco.get("canopy_tree_min_m", 5.0))) & (dh < woods_from)
            stats["far_hedge_cells_left_to_trees"] = int((hedge & tree_tall).sum())
            hedge &= ~tree_tall
        stats["far_hedge_cells"] = int(hedge.sum())
        stats["far_hedge_km"] = round(float(hedge.sum() * cell_h / 1000), 1)
        # v16r: copses, garden and park trees. The canopy-height data's clumps too wide for a hedge and too thin
        # for a wood (woods_share over 18 m cells) were drawn by neither, so between the single trees (to
        # scenery.woods_reach_m) and the far woods a town stood bare: from the top of Bray Hill the sea showed
        # down every side street (Chris, v16q; the 2023 and 2025 onboards show houses and trees). Over bare
        # ground the sea is in view on 349 of 1,776 sight lines there (0-800 m, every 50 m, 110 degrees each
        # side); with the canopy data's trees standing, on 50; with the mapped buildings as well, on 23, and
        # 155 of those 349 are first blocked by trees 120 to 400 m from the road: these. Seen (data), at
        # their own height; they share the FarHedges objects, so no object is added.
        copse = np.zeros_like(hedge)
        if c.get("far_copses", True):
            copse = blob & (p80 >= float(c.get("copse_min_m", 5.0))) & (dh > woods_from) & (dh < float(c.get("far_copses_m", c["far_hedges_m"])))
            copse &= ~wood_fine[wi, wj]
        stats["far_copse_cells"] = int(copse.sum())
        stats["far_copse_ha"] = round(float(copse.sum() * cell_h * cell_h / 1e4), 1)
        # 0.19.0 (review-v0.18.0 finding 5, the tall flat green slab at Quarterbridge, 1,905: FarHedges_134, 57-77 m
        # from the centre line, up to 16 m tall): copse and tree-tall hedge cells still stood from canopy_shells_from_m
        # (where the single trees stop, less 15 m) out, so for 15-20 m a solid shell stood among the single trees that
        # draw the same canopy, its flat side to the road. Now no tree-tall FarHedges cell (copse or hedge) nearer the
        # centre line than where the single trees really stop (build_info trees_kept_within_m, else
        # scenery.woods_reach_m) plus far_tall_shells_margin_m. Low hedges stay. false = as 0.18.0.
        if c.get("far_tall_shells_beyond_trees", True):
            kept = float(info.get("trees_kept_within_m") or sco.get("woods_reach_m", 120.0))
            near_tall = (p80 >= float(sco.get("canopy_tree_min_m", 5.0))) \
                & (dh < kept + float(c.get("far_tall_shells_margin_m", 5.0)))
            stats["far_tall_shells_from_m"] = round(kept + float(c.get("far_tall_shells_margin_m", 5.0)), 1)
            stats["far_tall_cells_left_to_trees"] = int(((hedge | copse) & near_tall).sum())
            hedge &= ~near_tall
            copse &= ~near_tall
            stats["far_hedge_cells"] = int(hedge.sum())
            stats["far_hedge_km"] = round(float(hedge.sum() * cell_h / 1000), 1)
            stats["far_copse_cells"] = int(copse.sum())
            stats["far_copse_ha"] = round(float(copse.sum() * cell_h * cell_h / 1e4), 1)
        if zones:
            # only the tree-tall cells: the cards draw those; low field hedges (under scenery.canopy_tree_min_m) stay
            zh = in_zone(ex, ny, float(ftc.get("shell_margin_m", 0.0))) & (p80 >= float(sco.get("canopy_tree_min_m", 5.0)))
            stats["far_hedge_cells_left_to_cards"] = int(((hedge | copse) & zh).sum())
            hedge &= ~zh
            copse &= ~zh
            stats["far_hedge_cells"] = int(hedge.sum())
            stats["far_copse_cells"] = int(copse.sum())
        if cards_to is not None:
            # shells_beyond_cards: the tree-tall hedge and copse cells within the crown cards' reach the same way
            nt_ = (p80 >= float(sco.get("canopy_tree_min_m", 5.0))) & (dh < cards_to)
            stats["far_hedge_cells_left_to_crown_cards"] = int(((hedge | copse) & nt_).sum())
            hedge &= ~nt_
            copse &= ~nt_
            stats["far_hedge_cells"] = int(hedge.sum())
            stats["far_copse_cells"] = int(copse.sum())
        if film_open is not None:
            # tree-tall FarHedges cells (copses, tree lines) the same way; low field hedges stay
            fo = film_open(ex, ny) & (p80 >= float(sco.get("canopy_tree_min_m", 5.0)))
            stats["far_hedge_cells_film_open"] = int(((hedge | copse) & fo).sum())
            hedge &= ~fo
            copse &= ~fo
            stats["far_hedge_cells"] = int(hedge.sum())
            stats["far_copse_cells"] = int(copse.sum())
        top_h = np.where(copse, np.clip(p80, 5.0, float(c.get("copse_max_m", 20.0))) * 0.92,
                         np.clip(p80, c["hedge_min_m"], float(c.get("far_treeline_max_m", c["hedge_max_m"] + 2.0))))
        # hedge_lines (0.36, review-v0.35.0 delta rank 6, "far shells close to the road"): a low field hedge cell (shorter
        # than a tree) within within_m of the centre line was a 7.5 m block whose cut-out flanks leaned out a further
        # 2-6 m: from the road, flat green tents 10-15 m wide on the hillsides (render 14,060: the fields above the Laurel
        # Bank exit). SEEN 2022 road-car 856.97 s (14,060): those fields' boundaries are thin dark hedge lines, a metre or
        # two wide. Now such cells are joined into thin hedge walls (shell(lines=...)): width_m at the foot, a ragged crown
        # strip on top, the same material and objects. ESTIMATED: width_m, crown_k. enabled: false = blocks, as 0.35.
        hl_ = c.get("hedge_lines") or {}
        lines_h = None
        if soft and hl_.get("enabled", False):
            lines_h = hedge & ~copse & (p80 < float(sco.get("canopy_tree_min_m", 5.0))) & (dh < float(hl_.get("within_m", 700.0)))
            # ---- T-007 hedge_lines.min_run_m ----
            short_ = short_line_runs(lines_h, cell_h, float(hl_.get("min_run_m", 0.0) or 0.0))
            if short_.any():
                stats["far_hedge_line_cells_short_dropped"] = int(short_.sum())
                lines_h &= ~short_
                hedge &= ~short_
            # ---- end T-007 ----
            stats["far_hedge_line_cells"] = int(lines_h.sum())
            stats["far_hedge_block_cells"] = int(((hedge | copse) & ~lines_h).sum())
        stats["far_hedge_objects"] = shell(out, "FarHedges", "far_treeline" if soft else "far_canopy", x0h, y0h, cell_h,
                                           (hedge | copse) if lines_h is None else ((hedge | copse) & ~lines_h),
                                           top_h, ground, c["hedge_tile_m"],
                                           origin, jitter=0.15, seed=5, vary=0.35,
                                           soft={"tint": canopy_tint, "tufts": False, "surface": 0.85, "near": near_fl,
                                                 "line": hl_} if soft else None, lines=lines_h)

    # ------------------------------------------------------------------ distant buildings
    line = shapely.LineString(cl)
    b_from = float(sco.get("building_reach_m", 250.0))
    ring = line.buffer(c["far_buildings_m"])
    inner = line.buffer(b_from)
    shapely.prepare(inner)
    tiles = {}
    n_b = 0
    # T-064 (19 Dec 2026, horizon.building_foot): a far house's walls started 0.5 m under the elevation model at its
    # corners. Where the game draws no near ground under it (a ground piece's centre over 3 km away, or none there), the
    # surface beneath is the island mesh: 150 m cells sunk sink_m, or the fill lowered under the near ground, up to tens of
    # metres lower, so the house hung over the land or, from Kate's and the Creg, over the sea behind it (Chris: "Buildings
    # look like they're floating on water in distant view from Kate's cottage"). Now the walls reach down to the lowest node
    # of the drawn island cells under the house, below_m under it, but by no more than max_m (deeper is the fill under
    # drawn near ground, where ground_reach.pieces puts the ground back: a tall plinth there would be worse than the gap).
    # Same faces and triangles; only wall heights change.
    bfoot = building_foot(c)
    n_deep, deep_m = 0, []
    for r, g in sc.load(root / "data/raw/iom_building.parquet", ring, lambda r: not r.get("is_underground")):
        if g.is_empty or g.area < 20 or inner.intersects(g):
            continue
        rect = g.minimum_rotated_rectangle
        if rect.geom_type != "Polygon":
            continue
        p = np.asarray(rect.exterior.coords)[:4, :2]
        u_, v_ = p[1] - p[0], p[2] - p[1]
        if u_[0] * v_[1] - u_[1] * v_[0] < 0:
            p = p[::-1]                                              # counter-clockwise from above
        if np.linalg.norm(p[1] - p[0]) < np.linalg.norm(p[2] - p[1]):
            p = np.roll(p, -1, axis=0)                               # p0-p1 is the long side
        fill = g.area / max(rect.area, 1.0)
        long_, short = np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[1])
        key = hash01(int(p[0, 0]), int(p[0, 1]), 11)
        hgt = r.get("height") or (r.get("num_floors") or (1 if key < 0.3 else 2)) * c["storey_m"] + 0.3
        hgt = float(np.clip(hgt, 2.6, 30.0))
        big = g.area > 600 or fill < 0.6
        rise = 0.6 if big else min(short * 0.35, 3.5)                # big sheds and odd shapes: nearly flat roofs
        z = float(ground(p[:, 0], p[:, 1]).min())
        zb, wv = z - 0.5, hgt + 0.5
        if bfoot is not None:      # T-064: walls down to the island as drawn, so no house stands over sea or sky
            zi = max(island_low(xs, ys, GZ, drawn, p[:, 0], p[:, 1]) - bfoot["below_m"], zb - bfoot["max_m"])
            if zi < zb:
                n_deep += 1
                deep_m.append(zb - zi)
                zb, wv = zi, z + hgt - zi
        base = np.c_[p, np.full(4, zb)]
        eave = np.c_[p, np.full(4, z + hgt)]
        r0, r1 = (p[0] + p[3]) / 2, (p[1] + p[2]) / 2                # ridge along the long side
        ridge = np.array([[*r0, z + hgt + rise], [*r1, z + hgt + rise]])
        t = tiles.setdefault((int(p[0, 0] // c["building_tile_m"]), int(p[0, 1] // c["building_tile_m"])),
                             {"w": ([], [], [], []), "r": ([], [], [], [])})
        wall_rgb = [(0.95, 0.94, 0.9), (0.86, 0.83, 0.76), (0.74, 0.72, 0.68), (0.9, 0.86, 0.74), (0.66, 0.6, 0.55)][int(key * 5) % 5]
        roof_rgb = [(0.62, 0.64, 0.68), (0.5, 0.52, 0.56), (0.66, 0.5, 0.46), (0.56, 0.56, 0.54)][int(key * 37) % 4]
        if fl["enabled"]:       # haze: walls towards the horizon colour (the render texture is near white), roofs paler
            f_ = float(haze(p[0, 0], p[0, 1]))
            wall_rgb = tuple(np.asarray(wall_rgb) * (1 - f_) + np.minimum(haze_rgb / 0.92, 1.0) * f_)
            roof_rgb = tuple(np.asarray(roof_rgb) * (1 - f_) + f_)

        def face(store, pts, uv, rgb):
            v, u, f, cc = store
            k = len(v)
            v.extend(pts)
            u.extend(uv)
            cc.extend([rgb] * len(pts))
            f.append((k, k + 1, k + 2))
            if len(pts) == 4:
                f.append((k, k + 2, k + 3))
        for k in range(4):
            a_, b_ = k, (k + 1) % 4
            ln_ = float(np.linalg.norm(p[b_] - p[a_]))
            face(t["w"], [base[a_], base[b_], eave[b_], eave[a_]], [(0, 0), (ln_, 0), (ln_, wv), (0, wv)], wall_rgb)
        face(t["w"], [eave[3], eave[0], ridge[0]], [(0, 0), (short, 0), (short / 2, rise)], wall_rgb)     # gable ends
        face(t["w"], [eave[1], eave[2], ridge[1]], [(0, 0), (short, 0), (short / 2, rise)], wall_rgb)
        sl = float(np.hypot(short / 2, rise))
        face(t["r"], [eave[0], eave[1], ridge[1], ridge[0]], [(0, 0), (long_, 0), (long_, sl), (0, sl)], roof_rgb)
        face(t["r"], [eave[2], eave[3], ridge[0], ridge[1]], [(0, 0), (long_, 0), (long_, sl), (0, sl)], roof_rgb)
        n_b += 1
    n_t = 0
    for key in sorted(tiles):
        n_t += 1
        for tag, m in (("w", "bld_render"), ("r", "bld_slate")):
            v, u, f, cc = tiles[key][tag]
            vv = np.array(v) - np.array([e0, n0, z0])
            out.add(f"FarBuildings_{n_t:03d}{tag}", m, vv, np.array(u), np.array(f), np.array(cc))
    stats["far_buildings"] = n_b
    if bfoot is not None:
        stats["far_buildings_walls_lowered"] = n_deep
        if deep_m:
            stats["far_buildings_walls_lowered_m_median"] = round(float(np.median(deep_m)), 1)
            stats["far_buildings_walls_lowered_m_max"] = round(float(np.max(deep_m)), 1)

    # ------------------------------------------------------------------ landmarks in the far view (T-052, pipeline/farmarks.py)
    # masts on the skyline and the Snaefell Mountain Railway's bed and poles beyond the near tramway. horizon.far_marks:
    # each part has its own enabled; false = as 0.37.0
    import farmarks
    stats.update(farmarks.build(out, c.get("far_marks"), ground, origin, root, line))

    # ------------------------------------------------------------------ hill fog on the tops (config: mist)
    # The game has no local fog, so the cloud sitting on the Mountain is drawn: a few see-through shells
    # that follow the ground above mist.base_m, each a little higher off it, thin at the cloud base and
    # adding up to white towards the summits. Nothing is placed over or near the road (mist.clear_road_m),
    # so the car never drives through a sheet. Where the cloud sits is an estimate (a common hill-fog day).
    mc = {"enabled": True, "base_m": 470.0, "fade_m": 70.0, "layers": 5, "lift_m": 6.0, "layer_gap_m": 12.0, "cell_m": 100.0,
          "clear_road_m": 150.0, "tile_m": 5000.0, **(cfg.get("mist") or {})}
    if mc["enabled"]:
        hm = float(mc["cell_m"])
        mxs = np.arange(np.floor((cl[:, 0].min() - 8000) / hm) * hm, cl[:, 0].max() + 8000 + hm, hm)
        mys = np.arange(np.floor((cl[:, 1].min() - 8000) / hm) * hm, cl[:, 1].max() + 8000 + hm, hm)
        MX, MY = np.meshgrid(mxs, mys, indexing="ij")
        MZ = ground(MX.ravel(), MY.ravel()).reshape(MX.shape)
        MD = dist(MX, MY)
        mi, mj = np.meshgrid(np.arange(len(mxs) - 1), np.arange(len(mys) - 1), indexing="ij")
        mcorn = [(mi, mj), (mi + 1, mj), (mi + 1, mj + 1), (mi, mj + 1)]
        mnode = lambda p: p[0] * len(mys) + p[1]      # noqa: E731
        mquads = np.stack([mnode(p) for p in mcorn], axis=-1)
        zmax = np.max([MZ[p] for p in mcorn], axis=0)
        dmin = np.min([MD[p] for p in mcorn], axis=0)
        mte = np.floor((MX[:-1, :-1] + hm / 2) / mc["tile_m"]).astype(int)
        mtn = np.floor((MY[:-1, :-1] + hm / 2) / mc["tile_m"]).astype(int)
        n_m, cells = 0, 0
        for k in range(int(mc["layers"])):
            base_k = float(mc["base_m"]) + 4.0 * k                   # higher shells start a little higher up
            on = (zmax > base_k) & (dmin > float(mc["clear_road_m"]))
            if not on.any():
                continue
            lift = float(mc["lift_m"]) + float(mc["layer_gap_m"]) * k
            Vm = np.c_[MX.ravel() - e0, MY.ravel() - n0, MZ.ravel() + lift - z0]
            # u: metres across the hill (the texture's noise); v: 0 at the cloud base, 1 at fade_m above it
            UVm = np.c_[(MX.ravel() * 0.8 + MY.ravel() * 0.6) + 137.0 * k,
                        np.clip((MZ.ravel() - base_k) / float(mc["fade_m"]), 0.03, 0.97)]
            for a, b in sorted(set(zip(mte[on], mtn[on]))):
                n_m += 1
                out.add(f"Mist_{n_m:03d}", "mist", Vm, UVm, mquads[on & (mte == a) & (mtn == b)])
            cells += int(on.sum())
        stats["mist_cells"] = cells
        stats["mist_km2"] = round(float(((zmax > mc["base_m"]) & (dmin > mc["clear_road_m"])).sum() * hm * hm / 1e6), 1)
        stats["mist_objects"] = n_m

    n_obj, tris = out.write(out_dir / "scenery_horizon.obj")
    stats.update(objects=n_obj, triangles=tris)
    (out_dir / "horizon_info.yaml").write_text(yaml.safe_dump(stats, sort_keys=False))
    print("horizon: " + ", ".join(f"{k} {v}" for k, v in stats.items()))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("section", nargs="?", default="lap")
    ap.add_argument("--config", default=None)
    a_ = ap.parse_args()
    main(a_.section, a_.config)
