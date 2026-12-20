"""Shading normals for the OBJs (Chris, 11 Dec: "the polygonal nature of the rendering still makes it feel
under-developed").

Until 12 Dec no OBJ carried a normal. The scenery wrote every face with its own four vertices and `s off`, so banks,
hedges, cut slopes, trunks and crowns were lit one flat facet at a time; the track wrote `s 1`, which Blender
averages inside one object only, so the ground changed shade along every chunk and material boundary (VergeL_100
against VergeL_100_field against Terrain_Far).

Here a curved surface gets one normal per corner, averaged over the faces that meet at that point ACROSS objects and
materials (points are welded by position, to 2 mm), weighted by face area. Two faces only share a normal when they
are within the surface's crease angle of each other, so a kerb face, a wall foot or a sheer cutting keeps its hard
edge. Everything not named in SMOOTH stays faceted (walls, buildings, roofs, kerbs, boards, paint). The road surface
is never given normals here: it keeps the shading it had.

Leaf, shrub and grass cards are lit a little as a volume: each corner's normal is the card face's own, turned
part of the way out from the middle of the crown or clump and up (card_normal, scenery.card_round).

The OBJ writers store them as `vn` and the exporter keeps them (windows/export_gmt.py keep_normals / apply_normals).
"""
import numpy as np

WELD_M = 0.002
ON = [True]                 # scenery.smooth_normals: false writes no normals at all (everything as before 12 Dec)
CARD_ROUND = [0.45]         # scenery.card_round: how far a card's normals turn from its face toward "out and up" (0 = flat)

# scenery: (object kind or None for any, material) -> (group, crease angle in degrees). Faces of one group are
# welded to each other across objects; groups never weld to each other.
SMOOTH = {
    ("Walls", "bank"): ("ground", 72.0),            # sod banks and cut slopes: the face
    ("Walls", "grass_verge"): ("ground", 72.0),     # ... their tops, where solid
    ("Spectators", "grass_verge"): ("ground", 72.0),  # ... their tops and backs, and the viewing banks
    ("Walls", "rock"): ("ground", 50.0),
    ("Walls", "bank_rock"): ("ground", 72.0),       # the rock-bank face (0.36): welded to the bank's turf around it            # rock at a cutting's foot: broken, but not a row of slabs
    ("Walls", "moor_bank"): ("ground", 72.0),       # the Mountain's cut slopes, in the moor's own ground material
    ("Spectators", "moor_bank"): ("ground", 72.0),
    ("Walls", "moor_earth"): ("ground", 72.0),      # bare earth scars on those faces (scenery.mountain_scars)
    ("Hedges", "hedge"): ("hedge", 100.0),          # round over the top: a hedge has no arris
    ("Hedges", "hedge_clipped"): ("hedge", 100.0),  # hedges round 5 (T-091): a clipped hedge in its own material, as hedge
    ("Trees", "tree_bark_rough"): ("trunk", 100.0),
    ("Trees", "tree_bark_smooth"): ("trunk", 100.0),
    ("Trees", "tree_bark_plates"): ("trunk", 100.0),
    ("Trees", "veg_leaf"): ("crown", 100.0),        # dome crowns (no leaf cards)
    ("Shrubs", "veg_leaf"): ("crown", 100.0),
}


def smooth_class(kind, material):
    return SMOOTH.get((kind, material)) or SMOOTH.get((kind, None))


def face_normals(P):
    """P: (F, 4, 3) corner positions (a triangle repeats its last corner). Returns the area-weighted normal
    (length = area, by Newell's method) of each face."""
    n = np.zeros((len(P), 3))
    for a in range(4):
        p, q = P[:, a], P[:, (a + 1) % 4]
        n[:, 0] += (p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])
        n[:, 1] += (p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])
        n[:, 2] += (p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1])
    return n / 2.0


def corner_normals(P, crease_deg, weld_m=WELD_M, valid=None):
    """Smooth normal of every corner of faces P (F, 4, 3; triangles repeat their last corner): the area-weighted
    mean of the faces meeting at that point whose own normal is within crease_deg of this corner's face.
    valid: (F, 4) bool, False for a triangle's repeated corner. Returns (F, 4, 3) unit normals."""
    F = len(P)
    if F == 0:
        return np.zeros((0, 4, 3))
    raw = face_normals(P)
    area = np.linalg.norm(raw, axis=1)
    unit = raw / np.maximum(area, 1e-12)[:, None]
    pts = P.reshape(-1, 3)
    cf = np.repeat(np.arange(F), 4)
    q = np.round((pts - pts.min(axis=0)) / weld_m).astype(np.int64)
    key = (q[:, 0] << 42) ^ (q[:, 1] << 21) ^ q[:, 2]            # 21 bits an axis: 4 km at 2 mm
    if (q >= (1 << 21)).any():                                    # larger than that: exact rows
        _, key = np.unique(q, axis=0, return_inverse=True)
        key = key.ravel()
    if valid is not None:
        key = np.where(valid.ravel(), key, -1 - np.arange(len(key)))   # a repeated corner welds to nothing
    order = np.argsort(key, kind="stable")
    ks = key[order]
    start = np.r_[0, np.flatnonzero(ks[1:] != ks[:-1]) + 1]
    size = np.diff(np.r_[start, len(ks)])
    g_start = np.repeat(start, size)                              # per sorted corner: its group's start and size
    g_size = np.repeat(size, size)
    # pairs (i, j) inside each group, in blocks to bound memory
    out = np.zeros((len(ks), 3))
    cosc = np.cos(np.radians(crease_deg))
    f_sorted = cf[order]
    pos = np.arange(len(ks))
    blk = 2_000_000
    cum = np.cumsum(g_size)
    lo = 0
    while lo < len(ks):
        hi = int(np.searchsorted(cum, cum[lo] - g_size[lo] + blk, side="right"))
        hi = max(hi, lo + 1)
        rep = g_size[lo:hi]
        i = np.repeat(pos[lo:hi], rep)
        within = np.arange(int(rep.sum())) - np.repeat(np.cumsum(rep) - rep, rep)
        j = np.repeat(g_start[lo:hi], rep) + within
        fi, fj = f_sorted[i], f_sorted[j]
        ok = (np.einsum("ij,ij->i", unit[fi], unit[fj]) >= cosc) | (fi == fj)
        i, fj = i[ok], fj[ok]
        for c in range(3):
            out[lo:hi, c] = np.bincount(i - lo, weights=raw[fj, c], minlength=hi - lo)
        lo = hi
    ln = np.linalg.norm(out, axis=1)
    bad = ln < 1e-12
    out[~bad] /= ln[~bad, None]
    out[bad] = unit[f_sorted[bad]]
    res = np.empty_like(out)
    res[order] = out
    return res.reshape(F, 4, 3)


def quads_of(v, faces):
    """Mesh vertex array and face index lists (3 or 4 corners; longer faces are skipped) -> (P (F,4,3),
    idx (F,4) vertex indices, valid (F,4))."""
    keep = [f for f in faces if 3 <= len(f) <= 4]
    if not keep:
        return np.zeros((0, 4, 3)), np.zeros((0, 4), int), np.zeros((0, 4), bool)
    idx = np.array([list(f) + [f[-1]] * (4 - len(f)) for f in keep], dtype=np.int64)
    valid = np.ones(idx.shape, bool)
    valid[:, 3] = np.array([len(f) == 4 for f in keep])
    return np.asarray(v, float)[idx], idx, valid


def smooth_meshes(parts):
    """parts: {(object name, material): Mesh} (pipeline/scenery.py Layer.parts). Gives every mesh of a SMOOTH
    class a per-vertex normal list, mesh.vn (the scenery's faces never share vertices, so a vertex is a corner).
    Meshes of one group are welded together, so a bank's face (Walls) and its top (Spectators) shade as one
    surface, and so do neighbouring chunks. Returns {group: corners smoothed}."""
    groups = {}
    for (name, mat), m in parts.items():
        cls = smooth_class(name.split("_")[0], mat.split("#")[0])
        if cls is None or not m.f:
            continue
        groups.setdefault(cls, []).append(m)
    done = {}
    for (group, crease), meshes in groups.items():
        Ps, metas = [], []
        for m in meshes:
            P, idx, valid = quads_of(m.v, m.f)
            Ps.append(P)
            metas.append((m, idx, valid))
        P = np.concatenate(Ps)
        valid = np.concatenate([x[2] for x in metas])
        N = corner_normals(P, crease, valid=valid)
        at = 0
        for m, idx, _ in metas:
            n = N[at:at + len(idx)]
            at += len(idx)
            vn = np.zeros((len(m.v), 3))
            vn[idx.ravel()] = n.reshape(-1, 3)
            given = getattr(m, "vn_given", None)
            if given:                                   # normals a generator set itself (cards) win
                for k, val in given.items():
                    vn[k] = val
            m.vn = vn
            done[group] = done.get(group, 0) + int(idx.size)
    return done


def card_normal(points, centre, up_weight=0.6, face=None, round_k=None):
    """Normals for the corners of a leaf or shrub card. face: the unit normal of the side being written.
    Each corner's normal is that face normal turned part of the way (CARD_ROUND) toward "out from `centre` and
    up" (centre: the middle of the crown or clump), so the cards of one clump are lit as one rounded mass rather
    than as separate boards, but a card never takes light as if it faced the viewer when it is seen edge-on.
    (First try, 12 Dec: the full "out and up" normal on both faces. Offline at Hillberry every crown card seen at a
    glancing angle came out as a pale flat board; the face normal has to dominate.)
    round_k: this card's turn instead of CARD_ROUND (T-074, scenery.crown_open.card_round on crown cards)."""
    out = []
    c = np.asarray(centre, float)
    f = np.zeros(3) if face is None else np.asarray(face, float)
    for p in points:
        d = np.asarray(p, float) - c
        ln = np.linalg.norm(d)
        d = d / ln if ln > 1e-6 else np.zeros(3)
        r = d + np.array([0.0, 0.0, up_weight])
        ln = np.linalg.norm(r)
        r = r / ln if ln > 1e-6 else np.array([0.0, 0.0, 1.0])
        n = f + (CARD_ROUND[0] if round_k is None else float(round_k)) * r if face is not None else r
        ln = np.linalg.norm(n)
        out.append(n / ln if ln > 1e-6 else (f if face is not None else np.array([0.0, 0.0, 1.0])))
    return out


def grid_normals(V, faces, crease_deg):
    """Track grids (build_track): V (N,3), faces (M,3|4) vertex indices into V. Returns (M, 4, 3) corner normals
    (a triangle's fourth is a copy), smoothed over all the faces given, whichever object each ends up in."""
    faces = np.asarray(faces)
    if faces.shape[1] == 3:
        idx = np.c_[faces, faces[:, 2]]
        valid = np.ones(idx.shape, bool)
        valid[:, 3] = False
    else:
        idx = faces
        valid = np.ones(idx.shape, bool)
    return corner_normals(np.asarray(V, float)[idx], crease_deg, valid=valid)


def mesh_normals(mesh):
    """The per-vertex normals to write for a scenery mesh, or None for a faceted one: the smoothed ones
    (smooth_meshes), or the generator's own (cards); a vertex with neither gets its face's normal."""
    if not ON[0]:
        return None
    if mesh.vn is not None:
        return mesh.vn
    if not mesh.vn_given:
        return None
    P, idx, _ = quads_of(mesh.v, mesh.f)
    vn = np.zeros((len(mesh.v), 3))
    if len(P):
        raw = face_normals(P)
        raw /= np.maximum(np.linalg.norm(raw, axis=1), 1e-12)[:, None]
        vn[idx.ravel()] = np.repeat(raw, 4, axis=0)
    # a face cut by the contact rings (vcol.split_faces) can have five or six corners, which quads_of leaves out: up to
    # 16 Dec those corners fell to "straight up" below, so part of a wall was lit as a floor (a pale block on its foot)
    for f in mesh.f:
        if len(f) > 4:
            q = np.asarray([mesh.v[i] for i in f], float)
            n = np.cross(q, np.roll(q, -1, axis=0)).sum(axis=0)
            vn[f] = n / max(np.linalg.norm(n), 1e-12)
    for k, val in mesh.vn_given.items():
        vn[k] = val
    bad = np.linalg.norm(vn, axis=1) < 1e-6
    vn[bad] = (0.0, 0.0, 1.0)
    return vn
