"""Far mapped walls (T-138, 20 Dec 2026): the dry-stone walls the map draws far out on the open hill, as the films see them.

Both QA rounds (lap 0.40.20 at 44,301 R, 0.40.21 at 44,810 R; eye 1.2 m) saw a thin black curve over the moor and a
dark line on the left skyline. Traced (docs/windows-findings.md, "the Mountain's verges round 3, second pass"): the
mapped stone walls of the open hill, `Walls_181/183/185_wall_moor`, 400-1,400 m from the road. A mapped wall is drawn
in full when any part of it lies within scenery.reach_m (400 m) + 50 m, so 27.5 km of Mountain wall and 9 km of
lowland wall stand more than 150 m from the centre line (MEASURED, the map against data/course_centreline.csv).

Why they draw black (MEASURED on lap 0.40.22, tools/render_offline.py, work/far_colours/): from the road the rider
sees the wall face turned away from the sun (Walls_181 at 600 m: the face toward 44,301 points ENE, the June sun
stands SSW), lit only by the sky; its albedo is the Mountain's dark slate (wall_moor [90, 86, 80]: linear 0.10), and
the contact darkening (scenery.contact_ao, 0.65 at the foot) darkens it again. A 1.2 m wall at 600 m is 2-3 px, so
the shaded face is all there is: near-black (sRGB 34, 40, 20 at its core). Not the cause: the normal maps
(--no-normals: same), the shadows (--shadows off: same), the sun's side (--sun-az 20: about the same), the distance
filtering (a 400 mm lens on the same wall: same black). Up close (25 m, 3 m above) the same wall shows its sunlit
top and reads slate grey.

What the films show (SEEN, 2023 onboard 937.9 s, 44,810 R): the far hillside walls as a faint line a little paler
than the moor, no dark line at all. Real hill walls far off show their sunlit tops and lichen-grey faces, lit also by
the bright moor around them and the air between (neither is in our lighting at that range).

So, beyond from_m of the centre line (never nearer than MIN_M, so no wall within 60 m changes; the edge lane's walls
are left as they are), every Walls face in `materials` is moved to its own object (one per wall object and cell_m
cell of ground; material `to`, or its own with `keep`), its contact darkening taken off (a foot ring is not seen at
400 m), and its shading normals bent toward the sky by up to bend of the way, eased in from from_m to full_m: the
face lit about as the ground it stands on, so the wall reads as a thin soft grey line in sun and in shade alike.
Tried and not kept: `to: stone_wall` (the lowland films' paler stone, [132, 126, 117]) with the same bend drew a
near-white line (work/far_colours/r/mm_cmp.jpg); the Mountain's own slate, lit so, is a faint grey line
(mm_cmp2.jpg), nearest the film. Faces beyond drop_m (where a 1.2 m wall is under a pixel at 1,886 px a radian)
are not drawn. A far cell whose LOD1 is no lighter than its LOD0 keeps one level (rf2_files refuses such a pair).
A cell whose far faces pass MAX_TRIS is cut in four (again if needed, five times at most); the cut is decided on
LOD0 and the LOD1 follows it, so each level pairs by name. Splitting the far faces into their own objects also gives the near wall objects their own small radius, so their
detail level (performance.lod) switches by their own distance, not by a wall 1 km away. ESTIMATED: every number.

Settings: config/course.yaml scenery.far_walls_t138. enabled: false = the walls of lap 0.40.22.
"""
from __future__ import annotations

import numpy as np

MIN_M = 60.0                       # never touch a wall face nearer the centre line than this (the edge lane's)
DEFAULTS = dict(enabled=False, from_m=150.0, full_m=400.0, bend=0.75, to="keep",
                materials=["wall_moor", "stone_wall"], drop_m=2300.0, lift_vc=True, cell_m=2000.0)
MAX_TRIS = 16000                   # as scenery.Layer.MAX_TRIS


def _centroids(m):
    V = np.asarray(m.v, float)
    return np.array([V[f].mean(axis=0) for f in m.f]) if m.f else np.zeros((0, 3))


def _face_normal(V, f):
    q = V[f]
    n = np.cross(q, np.roll(q, -1, axis=0)).sum(axis=0)
    return n / max(np.linalg.norm(n), 1e-12)


def _take(m, faces, Mesh, bend_k=None, lift=False, lift_k=None):
    """A new Mesh holding `faces` of m (vertices, UVs, tints copied). bend_k per face: shading normal bent to the sky.
    lift: every tint white (no contact darkening); lift_k (per face, 0..1, T-140): the tint that share of the way to white."""
    out = Mesh()
    V = np.asarray(m.v, float)
    for fi in faces:
        f = m.f[fi]
        k = len(out.v)
        out.v.extend(m.v[i] for i in f)
        out.vt.extend(m.vt[i] for i in f)
        if lift_k is not None and not lift:
            a_ = float(lift_k[fi])
            out.vc.extend(tuple(float(c_ + (1.0 - c_) * a_) for c_ in m.vc[i]) for i in f)
        else:
            out.vc.extend((1.0, 1.0, 1.0) if lift else m.vc[i] for i in f)
        given = getattr(m, "vn_given", {}) or {}
        if bend_k is not None:
            n = _face_normal(V, f)
            b = float(bend_k[fi])
            nn = (1 - b) * n + b * np.array([0.0, 0.0, 1.0])
            nn = nn / max(np.linalg.norm(nn), 1e-12)
            for q in range(len(f)):
                out.vn_given[k + q] = tuple(float(x) for x in nn)
        else:
            for q, i in enumerate(f):
                if i in given:
                    out.vn_given[k + q] = given[i]
        out.f.append(list(range(k, k + len(f))))
        out.tris += len(f) - 2
    out.tinted = (bool(m.tinted) and not lift) or (lift_k is not None and bool(m.tinted))
    near = set(m.near_f)
    out.near_f = [j for j, fi in enumerate(faces) if fi in near]
    return out


def _append(tgt, src):
    base = len(tgt.v)
    tgt.v.extend(src.v)
    tgt.vt.extend(src.vt)
    tgt.vc.extend(src.vc)
    tgt.f.extend([[i + base for i in f] for f in src.f])
    tgt.near_f.extend([j + len(tgt.f) - len(src.f) for j in src.near_f])
    tgt.vn_given.update({k + base: v for k, v in src.vn_given.items()})
    tgt.tris += src.tris
    tgt.tinted = tgt.tinted or src.tinted


MID_DEFAULTS = dict(enabled=False, from_m=30.0, bend=0.35, pow=0.35, lift=1.0)


def mid_part(c):
    """T-140 (edge lane, 20 Dec 2026): scenery.wall_faults_t140.mid_walls over MID_DEFAULTS, or None when off.

    The walls between from_m (30 m) and the far walls' own from_m (150 m) from the centre line still read black from
    100-400 m ahead (QA of lap 0.40.23 and T-138's sheets: Walls_007 on the skyline at 44,810 L, 61-149 m from the line;
    two lines at 41,500, 56-60 m; a segment at 55,000), for the far walls' reason (MEASURED: the face the road sees is the
    shaded one, dark slate, darkened again at the foot). Their faces stay in their own objects (no object added); their
    contact darkening is taken off by up to `lift` and their shading normal bent toward the sky by up to `bend`, both
    eased in from from_m (ramp ** pow), and the far walls' bend starts from `bend` at 150 m, so there is no step.
    Walls within from_m of the line (every wall beside the car) are untouched. ESTIMATED: every number."""
    w = (c or {}).get("wall_faults_t140")
    if not isinstance(w, dict) or not w.get("enabled", True):
        return None
    p = w.get("mid_walls")
    if p is None or p is False:
        return None
    p = {**MID_DEFAULTS, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


def apply(sc_obj, lay, Mesh):
    """Called once by scenery.Scenery.build after the contact darkening (scenery._contact_objects). sc_obj: the
    Scenery (its config `c`, centre line `pe`, `pn`, `stats`); lay: the Layer; Mesh: scenery.Mesh."""
    c = {**DEFAULTS, **(sc_obj.c.get("far_walls_t138") or {})}
    mid = mid_part(sc_obj.c)
    if not c["enabled"] and mid is None:
        return
    from scipy.spatial import cKDTree
    from_m = max(float(c["from_m"]), MIN_M)
    full_m = max(float(c["full_m"]), from_m + 1.0)
    drop_m = float(c["drop_m"]) if c.get("drop_m") else None
    mats = tuple(c["materials"])
    to = str(c["to"] or "keep")
    cell_m = float(c["cell_m"])
    cells = {}                                   # object -> {(material, ground cell): index}, LOD0 first
    splits = {}                                  # (object, material) -> cells over MAX_TRIS, cut in four
    e0, n0 = getattr(sc_obj, "_origin_en", (0.0, 0.0))     # the meshes are in the build's local frame, the line in BNG
    kd = cKDTree(np.c_[np.asarray(sc_obj.pe, float) - e0, np.asarray(sc_obj.pn, float) - n0])
    st = {"objects_split": 0, "faces_moved": 0, "faces_dropped": 0, "tris_moved": 0, "lod1_faces_moved": 0}
    lod1 = getattr(lay, "parts_lod1", {})
    for parts, is_lod1 in ((lay.parts, False), (lod1, True)):
        made = {}
        for key in sorted(parts):
            name, mat = key
            if not name.startswith("Walls") or mat.split("#")[0] not in mats:
                continue
            m = parts[key]
            if not m.f:
                continue
            P = _centroids(m)
            d = kd.query(P[:, :2])[0]
            far = (d >= from_m) if c["enabled"] else np.zeros(len(d), bool)
            mid_m = (d >= max(float(mid["from_m"]), 25.0)) & ~far & (d < from_m) if mid is not None else np.zeros(len(d), bool)
            if not far.any() and not mid_m.any():
                continue
            gone = (d >= drop_m) if (drop_m and c["enabled"]) else np.zeros(len(d), bool)
            keep_i = [i for i in range(len(m.f)) if not far[i] and not mid_m[i]]
            move_i = [i for i in range(len(m.f)) if far[i] and not gone[i]]
            b0 = 0.0
            if mid is not None:
                # T-140 mid_walls: the band between mid from_m and from_m, in place, eased in; the far bend starts there
                mf = max(float(mid["from_m"]), 25.0)
                rmp = np.clip((d - mf) / max(from_m - mf, 1.0), 0.0, 1.0) ** float(mid["pow"])
                b0 = float(mid["bend"])
                bend_mid, lift_mid = b0 * rmp, float(mid["lift"]) * rmp
                mid_i = [i for i in range(len(m.f)) if mid_m[i]]
                if not is_lod1:
                    st["mid_faces"] = st.get("mid_faces", 0) + len(mid_i)
            bend = b0 + (max(float(c["bend"]), b0) - b0) * np.clip((d - from_m) / (full_m - from_m), 0.0, 1.0)
            if move_i:
                # far faces by cell_m cell of the ground, each cell its own object (same chunk name, so LOD1 pairs with
                # LOD0 by key): small radii for the game's culling and LOD, and no object past MAX_TRIS
                tgt = mat.split("#")[0] if to in ("", "None", "keep") else to
                cmap = cells.setdefault(name, {})        # (source material, cell) -> index, per object: short names
                src = mat
                split = splits.setdefault(key, set())    # cells cut in four: decided on LOD0, followed by LOD1

                def cell_of(x, y):
                    lvl, size = 0, cell_m
                    cc = (0, int(x // size), int(y // size))
                    while cc in split and lvl < 5:
                        lvl, size = lvl + 1, size / 2
                        cc = (lvl, int(x // size), int(y // size))
                    return cc
                while True:
                    by = {}
                    for i in move_i:
                        by.setdefault(cell_of(P[i, 0], P[i, 1]), []).append(i)
                    heavy = {cc for cc, fs in by.items() if not is_lod1 and cc[0] < 5 and
                             sum(len(m.f[i]) - 2 for i in fs) > MAX_TRIS}
                    if not heavy:
                        break
                    split |= heavy
                for cell in sorted(by):
                    if (src, cell) not in cmap:
                        cmap[(src, cell)] = len(cmap)
                    far_m = _take(m, by[cell], Mesh, bend_k=bend, lift=bool(c["lift_vc"]))
                    # GMT names stop at 31 characters: Walls_181a_stone_wall_f12_LOD1 is 30
                    nk = (name, f"{tgt}#f{cmap[(src, cell)]}")
                    if nk in made:
                        _append(made[nk], far_m)
                    else:
                        made[nk] = far_m
                    if not is_lod1:
                        st["tris_moved"] += far_m.tris
                st["lod1_faces_moved" if is_lod1 else "faces_moved"] += len(move_i)
            if not is_lod1 and far.any():
                st["faces_dropped"] += int(gone.sum())
                st["objects_split"] += 1
            parts[key] = _take(m, keep_i, Mesh) if keep_i else Mesh()
            if mid is not None and mid_i:
                _append(parts[key], _take(m, mid_i, Mesh, bend_k=bend_mid, lift_k=lift_mid))
        parts.update(made)
    for k_ in [k_ for k_, m_ in lay.parts.items() if k_[0].startswith("Walls") and not m_.f and k_[1].split("#")[0] in mats]:
        lod1.pop(k_, None)                       # a wall object left empty: its far level goes with it
    for k_ in [k_ for k_ in lod1 if "#f" in k_[1]]:
        # a far cell whose LOD1 is no lighter than its LOD0 (plain walls with no near detail): one level only
        # (rf2_files lints a LOD1 that is not lighter)
        if k_ not in lay.parts or lod1[k_].tris >= lay.parts[k_].tris:
            lod1.pop(k_)
            st["far_single_level"] = st.get("far_single_level", 0) + 1
    big = max((m_.tris for k_, m_ in lay.parts.items() if "#f" in k_[1]), default=0)
    st["largest_far_object_tris"] = int(big)
    if big > MAX_TRIS:
        raise RuntimeError(f"far_walls_t138: a far wall object of {big} triangles passes scenery.Layer.MAX_TRIS")
    sc_obj.stats["far_walls_t138"] = st
