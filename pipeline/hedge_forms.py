"""T-133 (20 Dec 2026, edge lane): faceted lumps and flat hedge walls.

Chris after his drive of 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". The QA of
laps 0.40.20 and 0.40.21 (docs/reviews/qa-lap-v0.40.20.md edge action 2, qa-lap-v0.40.21.md) found shrub masses and
hedge-bank tops drawn as big faceted humps at 21 stations. What draws them (MEASURED on section builds, docs/hedges.md
"T-133"):

  - the hedge's crown and top edge (hedge_bushes._draw_shaped, hedges_r4.bush_shapes on the skyline): the skyline is the
    upper envelope of domes (a hard max), so every dip between two bushes is a sharp V, and the top edge is drawn in and
    lowered toward each V along a circle (1 - sqrt(1 - q^2), vertical at the join). With points 1 m apart, a 2-4 m bush
    is two to four flat planes: from where the road climbs toward a hedge (the rider looks down on its crown, 33,300 R)
    the crown slopes read as pale triangular facets, and against the sky as a saw-tooth;
  - every hedge and sod-bank face is lit by one smooth normal per point of a 2 m grid, so a 2 x 1 m plane (a bank's
    rounded end, a hedge bank's top, the near flank of a bush) is lit evenly from corner to corner: a polygon, not a
    leaf mass or turf (56,300 L: a sod bank's short piece between gaps, a smooth green mound with flat facets).

What this does, each part with its own switch (scenery.hedge_forms_t133; false = as lap 0.40.23):

  round_crowns  the skyline's bushes meet in a rounded dip (a smooth max of the domes, softness k of a dome's crest), and
                the top edge and shoulder lower toward a join along a softer curve (notch_pow: q^p, 2 = a parabola, was a
                circle), so the outline is a row of rounded crowns, not a saw. No new vertex. The hedge's mean height
                (the skyline's mean is still taken out) and its plan toward the road are as before.
  relief        a post-pass over the finished meshes (zero triangles): every corner of an uncut hedge's faces and of a
                sod bank's face and top gets its shading normal tilted by a smooth 3-D noise of its position (two scales,
                scale_m), and its vertex colour darkened where the tilt turns away from the sky (hollows) and lifted a
                little on the lit lumps. The same position gives the same tilt in every object and in LOD0 and LOD1, so
                no seam opens and nothing moves. Big planes are lit as lumps 0.5-2 m across, as leaf masses and tussocky
                turf are (SEEN: 2023 onboard and 2022 car film at 33,300 R, 56,300 L, 32,950, 10,640).
  billow        hedge_billow's crowns along the road (2.5-5.5 m, up to 0.26 of the height) meet in a smooth max, not a
                V at a 2 m point, and the body carries body_share of the rise; the leafy fringe card takes up to fringe_m
                more, so a crown is a soft leafy swell, not a bare pyramid of the body.
  crown_sprays  one hedge_edge leaf card per 2 m point of the top edge on the road side of a shaggy hedge (the hedges
                that already carry face sprays), its foot just under the edge and its tips leaning out and up 0.2-0.5 m:
                the outline from the road is leaves, not the crown's planes. 2 triangles per 2 m.
  fringe_trim   the top fringe card (hedge_edge on the centre line, its foot sunk 0.4-0.72 m into the hedge) is cut
                keep_m under the crown: the sunk part is hidden but was drawn and alpha-tested. Pays for crown_sprays'
                leaf overdraw (no triangle; the visible strip and its texture rows are as before).
  wooded_banks  config entries {from_m, to_m, side, setback, notes, why}: a tall edge both films show behind a grass
                verge is set back, its look read from the notes (trunks, ivy), its kind and height as before
                (30,040 R Quarry Bends: a 3 m flat green face at the kerb).
SEEN: the films at the stations named in docs/hedges.md "T-133". ESTIMATED: every amplitude and scale here.
"""
from __future__ import annotations

import numpy as np

DEFAULTS = {
    "enabled": False,
    "round_crowns": {"enabled": True, "soft_k": 0.35, "notch_pow": 2.0, "under_fringe_m": -1, "body_share": 1.0, "flat_crown_m": 0.12, "dome_arc": 0.25, "crown_as_face": 0.8, "notch_depth_k": 0.3},
    "billow": {"enabled": True, "body_share": 0.45, "soft_k": 0.3, "fringe_m": 0.25},
    "crown_sprays": {"enabled": True, "foot_in": 1.0, "foot_down_m": 0.35, "tip_out_m": 0.15, "tip_up_m": 0.35,
                     "tip_jit_m": 0.15, "up": 0.5},
    "fringe_trim": {"enabled": True, "keep_m": 0.1},
    "wooded_banks": {"enabled": True, "entries": []},
    "relief": {"enabled": True, "scale_m": [1.3, 0.55], "weights": [1.0, 0.5], "tilt": 0.55, "dark": 0.22, "lift": 0.06,
               "kinds": {"hedge": 1.0, "bank": 0.6, "grass_verge": 0.45, "moor_bank": 0.0}, "seed": 133},
}

CFG = [None]            # set by configure() from the Scenery's config at the start of every build


def configure(c):
    """Read scenery.hedge_forms_t133 (c: the scenery config). Missing or enabled: false = every part off."""
    v = (c or {}).get("hedge_forms_t133")
    if not v or (isinstance(v, dict) and not v.get("enabled", False)):
        CFG[0] = None
        return None
    CFG[0] = {**DEFAULTS, **v}
    return CFG[0]


def part(name):
    """One part's settings over DEFAULTS, or None when it (or the block) is off."""
    c = CFG[0]
    if c is None:
        return None
    p = c.get(name)
    if p is None or p is False:
        return None
    p = {**DEFAULTS[name], **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


# ----------------------------------------------------------------------------- round_crowns
def smax(a, b, k):
    """Smooth maximum of a and b (polynomial, softness k in their units): max(a, b) where they differ by more than k,
    a rounded blend where they meet, never below max(a, b)."""
    if k <= 0:
        return np.maximum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return a * (1 - h) + b * h + k * h * (1 - h)


def notch_shape(q, pow_):
    """The share of the join's depth at q (-1 at one join .. 0 in the bush's middle .. 1 at the next join): q^pow_,
    0 in the middle, 1 at the join, with a finite slope there (the circle it replaces, 1 - sqrt(1 - q^2), met the join
    vertically: a V notch)."""
    return np.abs(np.asarray(q, float)) ** float(pow_)


def split_billow(bw, p):
    """billow: (the body's share of the crowns' rise and fall bw (metres per point), the fringe card's extra rise there:
    the rest of the rise, 0 at a dip, at most fringe_m)."""
    bw = np.asarray(bw, float)
    k = float(p["body_share"])
    return k * bw, np.clip((1.0 - k) * bw, 0.0, float(p["fringe_m"]))


def fringe_cap(z_row, b_lin, p):
    """The highest a crown or top-edge point may stand (round_crowns): its row's own height z_row plus the skyline's
    rise as the fringe card draws it (b_lin: linear between the 2 m points) plus under_fringe_m."""
    return np.asarray(z_row, float) + np.asarray(b_lin, float) + float(p.get("under_fringe_m", 0.1))


# ----------------------------------------------------------------------------- crown_sprays
def crown_spray(mesh, P, d, z, hk, Et, un, sg, k, uv, seed, p, tint=None):
    """crown_sprays (module docstring): one leafy card (hedge_edge, solid foot at v 0, ragged tips at v 1) at the
    hedge's top edge between points k and k + 1, on the road side sg: its foot foot_in of the way from the centre line
    to the top edge Et (1 = on the edge) and foot_down_m under the top, its tips tip_out_m past the top edge and
    tip_up_m (+- tip_jit_m) above it. One face, toward the road (the back looks into the hedge). Returns the triangles
    drawn."""
    from styles import rng_for
    rr = rng_for(("t133_crown_spray", *seed, int(k)))
    fi, fd = float(p["foot_in"]), float(p["foot_down_m"])
    to, tu, tj = float(p["tip_out_m"]), float(p["tip_up_m"]), float(p["tip_jit_m"])
    un = np.asarray(un, float)
    pts = []
    for j in (k, k + 1):
        a = d[j] + fi * (Et[j] - d[j])
        pts.append((a, z[j] + hk[j] - fd))
    tips = []
    for j in (k + 1, k):
        t = Et[j] + sg * un * to
        tips.append((t, z[j] + hk[j] + tu + rr.uniform(-tj, tj)))
    corners = [P(*xy, zz) for xy, zz in pts + tips]
    out = np.array([*(un * sg), float(p["up"])])
    nv = out / np.linalg.norm(out)
    uvq = [(uv[0][0], 0.0), (uv[1][0], 0.0), (uv[1][0], 1.0), (uv[0][0], 1.0)]
    if tint is not None and np.ndim(tint) == 2:
        t0, t1 = (tuple(float(x) for x in np.clip(t_, 0, 1)) for t_ in tint)
        tint = [t0, t1, t1, t0]
    mesh.face(corners, out, uvq, tint=tint, vn=[nv] * 4)
    return 2


# ----------------------------------------------------------------------------- wooded_banks
def apply_wooded(best, claims, n10, traits, verdure_on=True):
    """wooded_banks: for each entry {from_m, to_m, side, setback, notes, why[, traits]} the 10 m cells it covers keep the edge the
    survey rows, fixes and frame heights gave them (kind, height, top) but stand at the entry's set-back (a class or
    metres, scenery.setback_m), with the look read from its notes (verdure.traits) or given as a traits code. best: {(side, cell): tuple} as
    scenery._survey_edges builds it; claims: {(side, cell): [(from, to, tuple)]}. Returns the cells changed."""
    p = part("wooded_banks")
    if p is None:
        return 0
    n = 0
    for e in p.get("entries") or []:
        for c10 in range(max(0, int(float(e["from_m"]) // 10)), min(int(n10), int(np.ceil(float(e["to_m"]) / 10)))):
            g = best.get((e["side"], c10))
            if not g or g[1] not in ("hedge", "hedge_bank", "sod_bank", "trees_no_boundary"):
                continue
            tr = g[6]
            if verdure_on and e.get("traits"):
                tr = str(e["traits"])           # verdure.traits code given outright (face|style|growth|lush|rock|canopy)
            elif verdure_on and e.get("notes"):
                tr = traits(g[1], e["notes"])
            new = (g[0], g[1], g[2], str(e["setback"]), g[4], g[5], tr)
            best[(e["side"], c10)] = new
            if claims.get((e["side"], c10)):
                a_, b_, _ = claims[(e["side"], c10)][-1]
                claims[(e["side"], c10)][-1] = (a_, b_, new)
            n += 1
    return n


# ----------------------------------------------------------------------------- relief
def _hash3(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return (h & 0xFFFF) / 32767.5 - 1.0


def value_noise(P, scale, seed):
    """Smooth 3-D value noise in -1..1 at points P (m x 3, metres), lattice scale metres; repeatable per seed."""
    X = np.asarray(P, float) / float(scale)
    i0 = np.floor(X).astype(np.int64)
    f = X - i0
    u = f * f * (3 - 2 * f)
    out = np.zeros(len(X))
    for dx in (0, 1):
        wx = u[:, 0] if dx else 1 - u[:, 0]
        for dy in (0, 1):
            wy = u[:, 1] if dy else 1 - u[:, 1]
            for dz in (0, 1):
                wz = u[:, 2] if dz else 1 - u[:, 2]
                out += wx * wy * wz * _hash3(i0[:, 0] + dx, i0[:, 1] + dy, i0[:, 2] + dz, seed)
    return out


def relief_field(P, p):
    """(tilt vectors m x 3, hollow -1..1) at points P: three noise channels for the tilt, their sum of scales."""
    P = np.asarray(P, float)
    sc = [float(s) for s in p["scale_m"]]
    wt = [float(w) for w in p["weights"]]
    seed = int(p["seed"])
    V = np.zeros((len(P), 3))
    for j, (s, w) in enumerate(zip(sc, wt)):
        for a in range(3):
            V[:, a] += w * value_noise(P, s, seed + 17 * j + 101 * a)
    V /= max(sum(wt), 1e-9)
    return V


def _kind_weight(name, mat, kinds):
    kind = name.split("_")[0]
    base = mat.split("#")[0]
    if kind == "Hedges" and base == "hedge":
        return float(kinds.get("hedge", 0.0))
    if kind == "Walls" and base in ("bank", "grass_verge", "moor_bank"):
        return float(kinds.get(base, 0.0))
    return 0.0


def apply_relief(parts, mesh_normals, stats=None):
    """relief (module docstring): parts {(object name, material): Mesh}; mesh_normals(mesh) -> per-vertex normals or
    None (normals.mesh_normals). Sets mesh.vn and the vertex colours (mesh.vc, mesh.tinted) of the meshes it touches.
    Returns the corners changed."""
    p = part("relief")
    if p is None:
        return 0
    kinds = p.get("kinds") or {}
    tilt, dark, lift = float(p["tilt"]), float(p["dark"]), float(p["lift"])
    up = np.array([0.0, 0.0, 1.0])
    done = 0
    for (name, mat), m in parts.items():
        k = _kind_weight(name, mat, kinds)
        if k <= 0 or not m.f or not m.v:
            continue
        vn = mesh_normals(m)
        if vn is None:
            continue
        N = np.asarray(vn, float).copy()
        P = np.asarray(m.v, float)
        V = relief_field(P, p)
        # the tangent part of the noise tilts the normal: the surface reads as lumps, the plane's own light unchanged
        V -= np.einsum("ij,ij->i", V, N)[:, None] * N
        # corners without a normal (faces of five or six corners cut by the contact rings, which smooth_meshes leaves at
        # zero for the writer's own fallback) are left as they are: a tilt alone there turned whole faces dark
        ok = np.linalg.norm(N, axis=1) > 1e-6
        N2 = N + (tilt * k) * V * ok[:, None]
        N2[ok] /= np.linalg.norm(N2[ok], axis=1)[:, None]
        # a hollow where the tilt turns the surface from the sky, a lit lump where toward it
        turn = (N2 @ up) - (N @ up)
        g = np.clip(1.0 + np.where(turn < 0, dark * 2.0 * turn, lift * 2.0 * turn) * k, 1.0 - dark, 1.0 + lift)
        g[~ok] = 1.0
        # a mesh not tinted before writes no tint (its vc may hold anything): its relief tint starts from white
        C = np.asarray(m.vc, float) if (m.tinted and len(m.vc) == len(m.v)) else np.ones((len(m.v), 3))
        m.vc = [tuple(float(x) for x in row) for row in np.clip(C * g[:, None], 0.0, max(1.0, float(C.max())))]
        m.tinted = True
        m.vn = N2
        done += len(P)
    if stats is not None:
        stats["hedge_forms_t133_relief_corners"] = stats.get("hedge_forms_t133_relief_corners", 0) + done
    return done
