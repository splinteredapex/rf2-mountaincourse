"""Hedges round 4, second part (T-091, 19 Dec 2026): the road face and top of a hedge as bushes with their own form.

Chris, driving 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". After rounds 3 and 4
(first part) offline renders still read as big faceted lumps with straight ridges and dark triangles at the foot
(docs/hedges.md "Round 4, second part"). The causes, SEEN in section renders beside the 2022 car film and the 2023
onboard at 9,590, 18,500, 33,300 and 59,580 m:

  - the road face is four rows of points 2 m apart (foot, bulge at 0.45 of the height, shoulder at 0.78, top edge) and
    a crown, each row level along the hedge, so every 2 m x 0.5-0.8 m quad is one flat plane: the rows read as straight
    level creases and the shoulder-to-top quads (tilted up) as pale flat bevels on every mass;
  - the in-and-out of rounds 2-3 (masses 0.35 m out, hollows up to 0.5 m in) is done with those same 2 m points, so a
    mass is a faceted wedge, not a rounded bush, and the smoothed normals (normals.py) follow the wedge;
  - on a hedge over its bank the foot hangs further at masses than at hollows (hedges_r3.soft_foot), and the bank's
    face shows between them as grey-green triangles;
  - one brightness from foot to top (no shade at the foot), and leaves drawn a little large on the face.

What this does (normals, colours, UVs and the foot's height only; no new faces, no alpha, the plan unchanged), on the
road face and road-side crown of a film-styled hedge, `form: rows` (the default, the cheap route):

  - the shading normals: one per point and row, shared by the quads that meet there, the surface's own normal (geo)
    blended with the face's outward direction (face) and up (up, more toward the top), so the face is lit smoothly and
    from above, as leaf masses are, and its 2 m facets and level creases do not show in the light;
  - vertex colour: the foot darker (foot_dark) and the low bulge a little (low_dark), over the rows' existing shading;
  - on a hanging foot every point hangs as low as its lowest neighbour (foot_fill: no bank triangles), in the same plan;
  - the face's UVs scaled by uv_scale (smaller leaves, as the films show at arm's length; the leaf texture unchanged).
  Every point stands where it stood, so the plan outline the collision is built from (collision.py) is the same.

`form: lattice` (tried first, 19 Dec; kept behind the key, not used): a staggered lattice of bush centres about 1 m
apart (lower ones at the midpoints at low_h, upper ones at the points at up_h on the old outline, gaps at the top edge),
each triangle's normals radiating from its nearest bush's centre core_m inside the hedge, the same 8n - 8 triangles.
Offline it read worse: a sawtooth top and every triangle visible as a lit or shaded facet (the normals change at each
bush's edge), so it is not the default.

Config: scenery.hedges_r4.bush_form (config/course.yaml). false = the road face as 0.40.4.
SEEN: the films at the stations above. ESTIMATED: every size, share and tint here.

`skyline` (T-091 third part, 19 Dec; scenery.hedges_r4.skyline, on top of bush_form rows): the outline of an uncut hedge
against the sky as separate rounded bushes. After bush_form the renders (18,500 R, 33,300 R, 12,235 R, 58,870 L) still
showed the top as straight 2-6 m lines: the top edge and the crown ridge had a point every 2 m, so every metre of
skyline was a straight chord. The films show crowns 1-3 m across that rise and fall 0.3-1 m (2022 car film 1,094.0 s at
18,500 R; 2023 onboard 388.0 s). Now the top edge and the crown ridge have a point every step_m (1 m), and a row of
bushes (domes spacing_m apart, each rounded, the dips between them sharp, as where two bushes meet) raises and lowers
them by up to amp_share of the hedge's height. The bushes' mean is taken out over every mean_win_m, so the hedge's mean
height (the survey's class height) is where it was: the skyline varies around it, not above it. The shoulder, bulge and
foot rows keep their 2 m points (the shoulder to the top edge is a fan). Paid for on the far side, which the rider does
not see: its face and its half of the crown (two quads a segment) become one slope from the far foot to the ridge
(far_merge). Net cost about +1 triangle per 2 m of uncut hedge (MEASURED in docs/hedges.md). No alpha; every new point is
inside the old outline in plan (dips drawn back dip_in_m from the road), so the collision outline does not grow.

`bush_shapes` (T-091 fifth part, 19 Dec; scenery.hedges_r4.bush_shapes, on top of skyline): after four parts the hedge
still read as a faceted mass with a tent-like ridge (renders of 0.40.11-0.40.12 beside the films at 33,300 R, 18,500 R,
9,050 R, 26,750 L, 3,137): every 2 m point was two or three flat quads, and the shoulder crease and the top edge (with
the crown's lit slope above it) ran on across several bushes. Now the shoulder and top edge are drawn at the skyline's
1 m points, the joins between bushes at the skyline's dips; each bush is round in plan, drawn in toward the hedge's
middle at its joins (deepest at the top, as plants part at their crowns), its shoulder and top edge lowered toward the
joins, its normals bent across it and split at the joins (_draw_shaped). Every point is the old face's point drawn in:
the outline toward the road does not grow. +4 triangles per 2 m of uncut hedge (MEASURED in docs/hedges.md).
"""
import numpy as np

from styles import rng_for
import hedge_forms
import hedge_bodies

DEFAULTS = {"enabled": False, "form": "rows", "geo": 0.35, "clipped_k": 0.3, "low_h": 0.42, "up_h": 0.76, "top_h": 0.97, "jitter_h": 0.06,
            "fullness": [0.45, 1.0], "gap_in": 0.35, "dip": 0.07, "core_m": 0.55, "radial": 0.8, "face": 0.45,
            "up": 0.25, "edge_dark": 0.22, "foot_dark": 0.72, "low_dark": 0.9, "uv_scale": 1.4, "foot_fill": True}


def part(c):
    """scenery.hedges_r4.bush_form over DEFAULTS, or None when it (or hedges_r4) is off."""
    v = (c or {}).get("hedges_r4")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    p = (v if isinstance(v, dict) else {}).get("bush_form")
    if p is None or p is False:
        return None
    p = {**DEFAULTS, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


SKY_DEFAULTS = {"enabled": False, "step_m": 1.0, "spacing_m": [1.5, 2.8], "radius_k": 0.6, "crest": [0.7, 1.0],
                "amp_share": 0.2, "amp_min_m": 0.15, "amp_max_m": 0.6, "top_k": 0.8, "top_fine": False, "mean_win_m": 6.0,
                "dip_in_m": 0.12, "dip_dark": 0.2, "geo": 0.6, "far_merge": True, "end_m": 1.2, "fringe": "points"}


def sky_part(c):
    """scenery.hedges_r4.skyline over SKY_DEFAULTS, or None when it (or hedges_r4) is off. Needs bush_form (rows)."""
    v = (c or {}).get("hedges_r4")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    p = (v if isinstance(v, dict) else {}).get("skyline")
    if p is None or p is False:
        return None
    p = {**SKY_DEFAULTS, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


LIGHT_DEFAULTS = {"enabled": False, "up": 0.65, "face": 0.4, "geo": 0.3, "lift": [0.0, 0.1, 0.25, 0.35, 0.4],
                  "val": 0.4, "val_m": [2.0, 4.0], "hue": 0.10, "hue_m": [4.0, 9.0], "clipped_k": 0.3}
HUE_AXIS = np.array([0.5, 0.15, -0.8])     # +1: warmer, yellower green (sunlit hawthorn, young growth); -1: blue-green


WANDER_DEFAULTS = {"enabled": False, "bulge": 0.09, "shoulder": 0.09, "span_m": [1.4, 2.8]}


def wander_part(c):
    """scenery.hedges_r4.row_wander over WANDER_DEFAULTS, or None when it (or hedges_r4) is off."""
    v = (c or {}).get("hedges_r4")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    p = (v if isinstance(v, dict) else {}).get("row_wander")
    if p is None or p is False:
        return None
    p = {**WANDER_DEFAULTS, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


SHAPE_DEFAULTS = {"enabled": False, "width_n": [2, 4], "depth_m": [0.26, 0.42], "depth_share": 0.7, "setback_m": 0.12,
                  "rows": [0.0, 0.8, 1.0], "bend": [0.2, 0.35, 0.8, 1.0, 0.6], "join_dark": [0.05, 0.12, 0.3, 0.35, 0.2],
                  "fine_bulge": False, "arc": [0.0, 0.0], "end_m": 1.2, "clear_m": 0.12}


def shapes_part(c):
    """scenery.hedges_r4.bush_shapes over SHAPE_DEFAULTS, or None when it (or hedges_r4) is off. Needs skyline."""
    v = (c or {}).get("hedges_r4")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    p = (v if isinstance(v, dict) else {}).get("bush_shapes")
    if p is None or p is False:
        return None
    p = {**SHAPE_DEFAULTS, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


LOWER_DEFAULTS = {"enabled": False, "relief_m": 0.22, "relief_span_m": [0.8, 1.8], "join_share": 0.3, "lift_h": 0.05,
                  "low_up": [0.0, 0.25], "face": 1.0, "geo": 0.45, "bend": [0.15, 0.3], "join_dark": [0.06, 0.12],
                  "gain": [1.6, 1.45], "ao": 0.3, "blot": 0.12, "blot_span_m": [0.6, 1.4], "hole_share": 0.22,
                  "hole_span_m": [0.9, 2.2], "hole_dark": 0.4, "hole_in_m": 0.08,
                  "spray": "split", "spray_mid": 0.4, "spray_v": [0.92, 0.15], "spray_jit": 0.07, "spray_back": False}


def lower_part(c):
    """scenery.hedges_r4.lower_face over LOWER_DEFAULTS, or None when it (or hedges_r4) is off. Needs bush_shapes."""
    v = (c or {}).get("hedges_r4")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    p = (v if isinstance(v, dict) else {}).get("lower_face")
    if p is None or p is False:
        return None
    p = {**LOWER_DEFAULTS, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


def bush_joins(b, p):
    """bush_shapes: where one bush meets the next, as indices into the skyline's fine points (b: the skyline's rise and
    fall there). The joins are the skyline's dips (local minima), so a notch in the face runs up into a notch in the
    top; at least width_n[0] and at most width_n[1] steps apart (the higher of two close dips dropped, a long bush split
    at its lowest point). The hedge's two ends are joins too. Returns the sorted indices."""
    b = np.asarray(b, float)
    nf = len(b)
    lo_, hi_ = (int(v) for v in p["width_n"])
    if nf <= lo_:
        return np.array([0, nf - 1])
    mins = [i for i in range(1, nf - 1) if b[i] <= b[i - 1] and b[i] < b[i + 1]]
    keep = [0]
    for i in sorted(mins, key=lambda i: b[i]):        # the deepest dips first, each kept if no kept join is too near
        if i - 0 >= lo_ and nf - 1 - i >= lo_ and all(abs(i - j) >= lo_ for j in keep[1:]):
            keep.append(i)
    J = sorted(set(keep) | {nf - 1})
    out = [J[0]]
    for a, c in zip(J[:-1], J[1:]):
        while c - a > hi_:                              # a long bush split at its lowest point, lo_ from either join
            seg = np.arange(a + lo_, min(c - lo_, a + hi_) + 1)
            if not len(seg):
                break
            a = int(seg[np.argmin(b[seg])])
            out.append(a)
        out.append(c)
    return np.array(sorted(set(out)))


def light_part(c):
    """scenery.hedges_r4.bush_light over LIGHT_DEFAULTS, or None when it (or hedges_r4) is off. Needs bush_form (rows)."""
    v = (c or {}).get("hedges_r4")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    p = (v if isinstance(v, dict) else {}).get("bush_light")
    if p is None or p is False:
        return None
    p = {**LIGHT_DEFAULTS, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


def _smooth_noise(rng, x, span):
    """A smooth random field in -1..1 at x (metres): random values at knots span[0]-span[1] apart, cosine-eased between"""
    x = np.asarray(x, float)
    lo_, hi_ = (float(v) for v in span)
    end = float(x.max()) if len(x) else 0.0
    k = [-rng.uniform(0.0, hi_)]
    while k[-1] <= end + hi_:
        k.append(k[-1] + rng.uniform(lo_, hi_))
    k = np.array(k)
    val = rng.uniform(-1.0, 1.0, len(k))
    i = np.clip(np.searchsorted(k, x) - 1, 0, len(k) - 2)
    f = (x - k[i]) / np.maximum(k[i + 1] - k[i], 1e-9)
    e = 0.5 - 0.5 * np.cos(np.pi * np.clip(f, 0.0, 1.0))
    return (1 - e) * val[i] + e * val[i + 1]


def tone_field(s_q, seed, p):
    """bush_light's two fields along one hedge at stations s_q (m): value v (each bush lighter or darker, the joins
    between them dark) about val_m apart, and hue h (warmer or bluer greens, a stretch of one plant) about hue_m apart.
    Repeatable per hedge (seed)."""
    rng = rng_for(("hedge_light", *seed))
    return _smooth_noise(rng, s_q, p["val_m"]), _smooth_noise(rng, s_q, p["hue_m"])


def tone(c, v, h, row, p, clipped):
    """bush_light's vertex colour for one row (0 foot .. 4 crown): the colour c (m x 3, after every earlier shading)
    times each bush's value and hue (x clipped_k on a clipped hedge), then lifted toward the leaf texture's own colour
    (vertex colour 1) by lift[row], more on the lighter bushes: the upper face and top lit as the films show them,
    the foot and the hollows keeping their shade."""
    k_ = float(p["clipped_k"]) if clipped else 1.0
    v, h = np.asarray(v, float), np.asarray(h, float)
    mul = (1.0 + k_ * float(p["val"]) * v)[:, None] * (1.0 + k_ * float(p["hue"]) * h[:, None] * HUE_AXIS)
    c = np.asarray(c, float) * mul
    # a vertex colour cannot pass 1: a bush pushed over it is scaled back as a whole, so it keeps its hue
    c = np.clip(c / np.maximum(c.max(axis=1, keepdims=True), 1.0), 0.0, 1.0)
    lift = float(p["lift"][row]) * np.clip(0.55 + 0.45 * v, 0.0, 1.0)
    return np.clip(c + (1.0 - c) * lift[:, None], 0.0, 1.0)


def _box_mean(y, w):
    """moving mean of y over w samples (odd), the ends by the samples there are"""
    w = max(int(w) | 1, 1)
    if w > len(y):                                   # a hedge shorter than the window: its own mean
        w = max(len(y) - (1 - len(y) % 2), 1)
    k = np.ones(w)
    num = np.convolve(y, k, mode="same")
    den = np.convolve(np.ones(len(y)), k, mode="same")
    return num / den


def skyline_bump(s_q, s_end, h_q, seed, p, dx=0.05):
    """The skyline's rise (+) and fall (-) in metres at stations s_q (metres along one hedge, 0..s_end), h_q the hedge's
    height there. A row of rounded bushes (domes) spacing_m apart; between two the lower dome's flank meets the next in a
    sharp dip. Its moving mean over mean_win_m is taken out, so over any 10 m the mean is (nearly) nothing; faded to
    nothing over end_m at each end. Repeatable per hedge (seed)."""
    rng = rng_for(("hedge_skyline", *seed))
    s_end = max(float(s_end), dx)
    x = np.arange(0.0, s_end + dx, dx)
    lo_, hi_ = (float(v) for v in p["spacing_m"])
    raw = np.zeros(len(x))
    c = -rng.uniform(0.0, hi_)
    while c < s_end + hi_:
        sp = rng.uniform(lo_, hi_)
        r = float(p["radius_k"]) * sp * rng.uniform(0.9, 1.25)
        a = rng.uniform(*(float(v) for v in p.get("crest", (0.55, 1.0))))
        dome = a * np.sqrt(np.clip(1.0 - ((x - c) / r) ** 2, 0.0, None))
        rc_ = hedge_forms.part("round_crowns")       # T-133: the bushes meet in a rounded dip, not a V
        raw = hedge_forms.smax(raw, dome, float(rc_["soft_k"])) if rc_ is not None else np.maximum(raw, dome)
        c += sp
    raw = raw - _box_mean(raw, float(p["mean_win_m"]) / dx)
    fade = np.clip(np.minimum(x, s_end - x) / max(float(p["end_m"]), 1e-6), 0.0, 1.0)
    unit = np.interp(np.asarray(s_q, float), x, raw * fade)
    amp = np.clip(float(p["amp_share"]) * np.asarray(h_q, float), float(p["amp_min_m"]), float(p["amp_max_m"]))
    return unit * amp, amp


def _unit(a):
    a = np.asarray(a, float)
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def lattice(d, z, hk, rows, crown_z, foot_z, out_u, seed, p, clipped):
    """The bush lattice of one hedge's road face. d (n x 2) the hedge's line; z ground, hk height (n); rows: dict of
    n x 2 plan points foot, bulge, shoulder, top, crown (after every earlier round); crown_z, foot_z (n): the crown's and
    the foot's heights; out_u (n x 2) unit vectors toward the road. Returns dict of rows, each (xyz (m x 3), s index
    float (m)): F, B, S, T, C (F, S, C at the points, B and T at the midpoints) and the bushes (centre xyz, s, z)."""
    d = np.asarray(d, float)
    n = len(d)
    k_ = float(p["clipped_k"]) if clipped else 1.0
    rng = rng_for(("hedge_bushes", *seed))

    def off(a):
        return np.einsum("ij,ij->i", np.asarray(a, float) - d, out_u)
    o = {r: off(rows[r]) for r in ("foot", "bulge", "shoulder", "top")}
    env = np.maximum.reduce([o["foot"], o["bulge"], o["shoulder"], o["top"]])
    # the foot: on a hanging foot every point as low and as far out as its furthest neighbour (no bank triangles),
    # never past the old outline
    fz = np.asarray(foot_z, float).copy()
    fo = o["foot"].copy()
    if p.get("foot_fill", True) and n > 2:
        fz = np.minimum.reduce([fz, np.r_[fz[:1], fz[:-1]], np.r_[fz[1:], fz[-1:]]])
    F = np.c_[rows["foot"] + out_u * (fo - o["foot"])[:, None], fz]
    # upper bush centres at the points: exactly on the old outline
    zS = z + hk * (float(p["up_h"]) + k_ * float(p["jitter_h"]) * rng.uniform(-1, 1, n))
    S = np.c_[rows["shoulder"] + out_u * (env - o["shoulder"])[:, None], zS]
    C = np.c_[rows["crown"], crown_z]
    # midpoints
    um = _unit(out_u[:-1] + out_u[1:])
    zm, hm = 0.5 * (z[:-1] + z[1:]), 0.5 * (hk[:-1] + hk[1:])
    envm = 0.5 * (env[:-1] + env[1:])
    bm = 0.5 * (rows["bulge"][:-1] + rows["bulge"][1:])
    obm = 0.5 * (o["bulge"][:-1] + o["bulge"][1:])
    lo_, hi_ = (float(x) for x in p["fullness"])
    full = rng.uniform(lo_ + (1.0 - k_) * (hi_ - lo_), hi_, n - 1)
    oB = np.minimum(obm + full * (envm - obm), envm)
    zB = zm + hm * (float(p["low_h"]) + k_ * float(p["jitter_h"]) * rng.uniform(-1, 1, n - 1))
    B = np.c_[bm + um * (oB - obm)[:, None], zB]
    tm = 0.5 * (rows["top"][:-1] + rows["top"][1:])
    otm = 0.5 * (o["top"][:-1] + o["top"][1:])
    hw_m = np.maximum(envm - 0.5 * (off(rows["crown"])[:-1] + off(rows["crown"])[1:]), 0.05)
    g = k_ * rng.uniform(0.4, 1.0, n - 1)
    oT = np.minimum(otm - float(p["gap_in"]) * hw_m * g, envm)
    zT = zm + hm * (float(p["top_h"]) - float(p["dip"]) * g)
    zT = np.minimum(zT, 0.5 * (crown_z[:-1] + crown_z[1:]) - 0.02)
    T = np.c_[tm + um * (oT - otm)[:, None], zT]
    si, sm = np.arange(n, dtype=float), np.arange(n - 1, dtype=float) + 0.5
    core = float(p["core_m"])
    bushes = [(B - np.c_[um * core, np.zeros(n - 1)], sm, zB), (S - np.c_[out_u * core, np.zeros(n)], si, zS)]
    return {"F": (F, si), "B": (B, sm), "S": (S, si), "T": (T, sm), "C": (C, si), "bushes": bushes, "env": env}


def triangles(n):
    """The lattice's triangles for n points: (row, index) corners, counter-clockwise seen from the road with the rows
    going up F, B, S, T, C. 8n - 8 of them."""
    order = ["F", "B", "S", "T", "C"]
    tris = []
    for a, b in zip(order[:-1], order[1:]):
        pts_low = a in ("F", "S", "C")                 # the lower row is at the points (n), the upper at the mids
        for k in range(n - 1):
            if pts_low:
                tris.append(((a, k), (a, k + 1), (b, k)))
            else:
                tris.append(((a, k), (b, k + 1), (b, k)))
        for k in range(1, n - 1):
            if pts_low:
                tris.append(((b, k - 1), (a, k), (b, k)))
            else:
                tris.append(((a, k - 1), (a, k), (b, k)))
    # close the two ends (the points rows step past the midpoint rows)
    for k, j in ((0, 0), (n - 1, n - 2)):
        tris.append((("F", k), ("B", j), ("S", k)))
        tris.append((("S", k), ("T", j), ("C", k)))
    return tris


ROW_N = {"F": 0, "B": 1, "S": 2, "T": 3, "C": 4}


def draw(m, P, d, z, hk, rows, crown_z, foot_z, out_u, s_all, u0, cols, seed, p, clipped, stats=None, ground=None,
         floor=None, sky=None, far=None, light=None, wander=None, shapes=None, lower=None):
    """Draw the road face and road-side crown of one hedge into mesh m (in place of the four quads a segment).
    cols: n x 5 x 3 vertex colours at the points for the rows foot, bulge, shoulder, top edge, crown (None = white).
    ground (hedges_r4.foot_ground): n heights the foot is sunk from (z - 0.2): foot_fill then takes the neighbours'
    drop below their own ground. floor (hedges_r4.foot_clear): n lowest heights of the foot and bulge (the bank's
    surface), -inf where free. sky (hedges_r4.skyline) with far = {"foot": n x 2 far foot, "tint": n x 3 or None,
    "u0": far u offset}: the skyline and the merged far side (see the module's docstring); also draws the two ends.
    light (hedges_r4.bush_light, rows only): each bush's value and hue, the upper face lifted, normals toward the sky.
    wander (hedges_r4.row_wander, rows only, not clipped): the bulge and shoulder rows' heights wander bush by bush.
    shapes (hedges_r4.bush_shapes, with sky): the face's bulge, shoulder and top rows at the skyline's fine points, each
    bush its own rounded volume in plan (_draw_shaped).
    lower (hedges_r4.lower_face, with shapes): the face below the shoulder without seams, relief or sky sheen
    (_lower_rows).
    Returns the number of triangles drawn."""
    d = np.asarray(d, float)
    n = len(d)
    if n < 3:
        return 0
    z, hk = np.asarray(z, float), np.asarray(hk, float)
    if str(p.get("form", "rows")) == "rows":
        return draw_rows(m, P, d, z, hk, rows, crown_z, foot_z, out_u, s_all, u0, cols, p, clipped, stats,
                         ground=ground, floor=floor, sky=sky, far=far, seed=seed, light=light, wander=wander,
                         shapes=shapes if sky is not None else None, lower=lower)
    L = lattice(d, z, hk, rows, np.asarray(crown_z, float), np.asarray(foot_z, float), out_u, seed, p, clipped)
    k_ = float(p["clipped_k"]) if clipped else 1.0
    s_all = np.asarray(s_all, float)
    uvk = float(p["uv_scale"])
    cols = np.ones((n, 5, 3)) if cols is None else np.asarray(cols, float)
    grad = np.array([float(p["foot_dark"]), float(p["low_dark"]), 1.0, 1.0, 1.0])
    # bush centres for the nearest-bush choice: (s index, height share)
    bc = np.r_[L["bushes"][0][0], L["bushes"][1][0]]
    bs = np.r_[L["bushes"][0][1], L["bushes"][1][1]]
    bz = np.r_[L["bushes"][0][2], L["bushes"][1][2]]
    bo = np.r_[_unit(out_u[:-1] + out_u[1:]), out_u]
    up = np.array([0.0, 0.0, 1.0])
    rad_k, face_k, up_k = float(p["radial"]) * (0.4 + 0.6 * k_), float(p["face"]), float(p["up"])
    edge_dark = float(p["edge_dark"]) * k_
    core = float(p["core_m"])
    zF_ = z - 0.2

    def s_of(idx):
        return float(np.interp(idx, np.arange(n), s_all))

    def vert(row, i):
        xyz, si = L[row]
        q = xyz[i]
        sv = si[i]
        a = int(np.floor(sv))
        b = min(a + 1, n - 1)
        f = sv - a
        zg = (1 - f) * zF_[a] + f * zF_[b]
        v = 0.2 + (q[2] - zg)
        if row == "C":
            v = v + 0.3
        col = (1 - f) * cols[a, ROW_N[row]] + f * cols[b, ROW_N[row]]
        return q, s_of(sv), v, col, sv
    drawn = 0
    for tri in triangles(n):
        cs = [vert(r, i) for r, i in tri]
        cen_s = np.mean([c[4] for c in cs])
        cen_z = np.mean([c[0][2] for c in cs])
        hh = max(float(np.interp(cen_s, np.arange(n), hk)), 0.4)
        j = int(np.argmin((bs - cen_s) ** 2 * 0.6 + ((bz - cen_z) / hh) ** 2 * 1.6))
        centre = bc[j]
        o3 = np.array([*bo[j], 0.0])
        pts, vn, uv, tint = [], [], [], []
        for (row_, _i), (q, s_m, v, col, _sv) in zip(tri, cs):
            r = q - centre
            ln = float(np.linalg.norm(r))
            ru = r / ln if ln > 1e-6 else o3
            nv = face_k * o3 + rad_k * ru + up_k * up
            vn.append(nv / max(float(np.linalg.norm(nv)), 1e-9))
            pts.append(P(*q))
            uv.append(((s_m + u0) * uvk, v * uvk))
            dist = float(np.clip((ln - core) / max(0.6 * hh, 0.3), 0.0, 1.0))
            fac = (1.0 - edge_dark * dist ** 1.5) * grad[ROW_N[row_]]
            tint.append(tuple(float(np.clip(cc * fac, 0.0, 1.0)) for cc in col))
        m.face(pts, (o3 + 0.3 * up), uv, tint=tint, vn=vn)
        drawn += 1
    if stats is not None:
        stats["hedges_r4_bush_form_m"] = stats.get("hedges_r4_bush_form_m", 0) + int(s_all[-1])
        stats["hedges_r4_bush_form_tris"] = stats.get("hedges_r4_bush_form_tris", 0) + drawn
    return drawn



def foot_filled(fz, fo, env, on=True, ground=None):
    """The foot's heights with every point hanging as low as its lowest neighbour (no bank triangles between the
    hanging masses). The offsets stay as they were (a first try also moved the foot out to its neighbours' within env:
    the plan outline then grew by 1-2 cm slivers, 1.5-3.5 m2 a section; now the outline the collision is built from is
    the same). env is kept for the signature.
    ground (hedges_r4.foot_ground, T-091 third part): each point's own sunk ground (z - 0.2); the neighbours' drop below
    theirs is taken, not their height (on a slope the lowest neighbour's height sank the foot 0.04-0.25 m deeper)."""
    fz, fo = np.asarray(fz, float).copy(), np.asarray(fo, float).copy()
    if not on or len(fz) < 3:
        return fz, fo
    if ground is not None:
        g = np.asarray(ground, float)
        dz = fz - g
        dz = np.minimum.reduce([dz, np.r_[dz[:1], dz[:-1]], np.r_[dz[1:], dz[-1:]]])
        return g + dz, fo
    fz = np.minimum.reduce([fz, np.r_[fz[:1], fz[:-1]], np.r_[fz[1:], fz[-1:]]])
    return fz, fo


def row_normals(R3, out3, p):
    """Shading normals of the face's rows (list of n x 3 rows, foot to crown): the surface's own normal (geo) blended
    with the face's outward direction (face) and up (up), one per point and row, shared by the quads that meet there,
    so the face is lit smoothly and up-biased (as leaf masses are), not facet by facet."""
    n = len(R3[0])
    out = []
    for j, r in enumerate(R3):
        t = np.gradient(r, axis=0) if n > 1 else np.tile([1.0, 0, 0], (n, 1))
        lo, hi = R3[max(j - 1, 0)], R3[min(j + 1, len(R3) - 1)]
        sec = hi - lo
        g = _unit(np.cross(t, sec))
        g = np.where((np.einsum("ij,ij->i", g, out3) < 0)[:, None], -g, g)
        v = float(p["geo"]) * g + float(p["face"]) * out3 + float(p["up"]) * np.array([0.0, 0.0, 1.0]) * (1.0 + 0.5 * j / max(len(R3) - 1, 1))
        out.append(_unit(v))
    return out


def draw_rows(m, P, d, z, hk, rows, crown_z, foot_z, out_u, s_all, u0, cols, p, clipped, stats=None, ground=None,
              floor=None, sky=None, far=None, seed=(0, 0), light=None, wander=None, shapes=None, lower=None):
    """form rows: the road face's geometry as before (foot, bulge 0.45, shoulder 0.78, top edge, crown; four quads a
    segment), with the foot filled, smooth up-biased normals, the foot-to-top gradient and finer leaves. With sky
    (hedges_r4.skyline) the top edge and crown at step_m with the bushes' rise and fall, and the far side merged."""
    d = np.asarray(d, float)
    n = len(d)
    z, hk = np.asarray(z, float), np.asarray(hk, float)
    out3 = np.c_[out_u, np.zeros(n)]

    def off(a):
        return np.einsum("ij,ij->i", np.asarray(a, float) - d, out_u)
    o = {r: off(rows[r]) for r in ("foot", "bulge", "shoulder", "top")}
    env = np.maximum.reduce([o["foot"], o["bulge"], o["shoulder"], o["top"]])
    fz, fo = foot_filled(foot_z, o["foot"], env, bool(p.get("foot_fill", True)), ground=ground)
    zb = z + 0.45 * hk
    zs = z + 0.78 * hk
    if wander is not None and not clipped:
        # hedges_r4.row_wander (T-091 fourth part): the bulge and shoulder rows rise and fall bush by bush, so the
        # creases between the face's rows are not level lines along the hedge (heights only: the plan is unchanged)
        s_w = np.asarray(s_all, float)
        rw = rng_for(("hedge_rows", *seed))
        zb = zb + float(wander["bulge"]) * hk * _smooth_noise(rw, s_w, wander["span_m"])
        zs = zs + float(wander["shoulder"]) * hk * _smooth_noise(rw, s_w, wander["span_m"])
        zs = np.minimum(zs, z + hk - 0.06 * hk)
        zb = np.minimum(zb, zs - 0.12 * hk)
    if floor is not None:
        # hedges_r4.foot_clear: no foot or low bulge inside the bank under the hedge (the bank showed through as a panel)
        fl_ = np.asarray(floor, float)
        fz = np.maximum(fz, fl_)
        zb = np.minimum(np.maximum(zb, fl_ + 0.1), np.maximum(zs - 0.05, zb))
    R3 = [np.c_[rows["foot"] + out_u * (fo - o["foot"])[:, None], fz],
          np.c_[rows["bulge"], zb], np.c_[rows["shoulder"], zs],
          np.c_[rows["top"], z + hk], np.c_[rows["crown"], np.asarray(crown_z, float)]]
    cols = np.ones((n, 5, 3)) if cols is None else np.asarray(cols, float)
    cl_ = hedge_bodies.cpart("clipped") if (clipped and sky is None) else None
    if cl_ is not None:
        # T-140 clipped (scenery.hedge_bodies_t140): the bulge, shoulder and top-edge points drawn in by a few
        # centimetres of smooth noise and the top edge rising and falling: a clean cut face, not a ruler-straight slab.
        # Never out (the outline the collision is built from does not grow); the normals follow (row_normals' geo).
        cols = cols.copy()
        for j_ in (1, 2, 3):
            din_, rise_, u_ = hedge_bodies.clipped_wander(R3[j_], cl_)
            if j_ < 3:
                din_ = 0.6 * din_ + 0.4 * hedge_bodies.clipped_wander(R3[3], cl_)[0]   # the face moves as one sheet
            R3[j_] = R3[j_].copy()
            R3[j_][:, :2] -= out_u * din_[:, None]
            if j_ == 3:
                R3[3][:, 2] = np.minimum(R3[3][:, 2] + rise_, R3[4][:, 2] - 0.02)
            cols[:, j_, :] *= (1.0 - float(cl_["ao"]) * u_ * (din_ / max(float(cl_["amp_m"]), 1e-6)))[:, None]
        p = {**p, "geo": max(float(p.get("geo", 0.35)), float(cl_["geo_k"]))}
        if stats is not None:
            stats["hedge_bodies_t140_clipped_m"] = stats.get("hedge_bodies_t140_clipped_m", 0) + int(np.asarray(s_all, float)[-1])
    grad = [float(p["foot_dark"]), float(p["low_dark"]), 1.0, 1.0, 1.0]
    if light is not None:
        # hedges_r4.bush_light (T-091 fourth part): bush-by-bush value and hue, the upper face lifted toward the leaf
        # texture's own colour, and the shading normals turned further toward the sky (leaves lit from above)
        tv, th = tone_field(np.asarray(s_all, float), seed, light)
        cols = np.stack([tone(cols[:, j, :] * grad[j], tv, th, j, light, clipped) for j in range(5)], axis=1)
        grad = [1.0] * 5
        p = {**p, "geo": float(light["geo"]), "face": float(light["face"]), "up": float(light["up"])}
    N = row_normals(R3, out3, p)
    uvk = float(p["uv_scale"])
    vv = [np.full(n, 0.0)]
    for j in range(1, 5):
        vv.append(vv[-1] + np.linalg.norm(R3[j] - R3[j - 1], axis=1))
    s_all = np.asarray(s_all, float)
    drawn = 0
    if sky is not None:
        drawn = _draw_sky(m, P, d, z, hk, R3, N, out_u, s_all, u0, cols, grad, uvk, vv, p, sky, far, seed, stats,
                          shapes=shapes, lower=lower)
    for k in range(n - 1):
        for j in range(0 if shapes is not None else 2 if sky is not None else 4):
            a, b = (k, j), (k + 1, j)
            c_, e_ = (k + 1, j + 1), (k, j + 1)
            cs = (a, b, c_, e_)
            pts = [P(*R3[jj][kk]) for kk, jj in cs]
            uv = [((s_all[kk] + u0) * uvk, (0.2 + vv[jj][kk]) * uvk) for kk, jj in cs]
            tint = [tuple(float(np.clip(x, 0.0, 1.0)) for x in cols[kk, jj] * grad[jj]) for kk, jj in cs]
            vn = [N[jj][kk] for kk, jj in cs]
            nrm_ = out3[k] + (0.2 * j) * np.array([0.0, 0.0, 1.0]) if j < 3 else out3[k] * 0.6 + np.array([0.0, 0.0, 1.0])
            m.face(pts, nrm_, uv, tint=tint, vn=vn)
            drawn += 2
    if stats is not None:
        stats["hedges_r4_bush_form_m"] = stats.get("hedges_r4_bush_form_m", 0) + int(s_all[-1])
        stats["hedges_r4_bush_form_tris"] = stats.get("hedges_r4_bush_form_tris", 0) + drawn
    return drawn


def fine_stations(s_all, step):
    """The skyline's points along one hedge: every original point and step-m points between (a segment of length L
    gets max(1, round(L / step)) parts). Returns (segment index, share along it, station) arrays and the parts a segment."""
    s_all = np.asarray(s_all, float)
    fk, ff, mk = [], [], []
    for k in range(len(s_all) - 1):
        m_ = max(1, int(round((s_all[k + 1] - s_all[k]) / max(float(step), 0.2))))
        mk.append(m_)
        for j in range(m_):
            fk.append(k)
            ff.append(j / m_)
    fk.append(len(s_all) - 2)
    ff.append(1.0)
    fk, ff = np.array(fk), np.array(ff)
    fs = s_all[fk] * (1 - ff) + s_all[fk + 1] * ff
    return fk, ff, fs, mk


def _strip(lo, hi):
    """Triangles joining two rows over one segment: quads (as two triangles) when they have the same points, else a fan
    from the row with two points (its first half to the first, the rest to the second, one between)."""
    if len(lo) == len(hi):
        return [(lo[j], lo[j + 1], hi[j + 1], hi[j]) for j in range(len(lo) - 1)]
    if len(lo) != 2:
        return _strip(hi, lo)
    mk = len(hi) - 1
    mid = sum(1 for j in range(mk) if j + 0.5 <= mk / 2.0)
    tris = [(lo[0] if j < mid else lo[1], hi[j], hi[j + 1]) for j in range(mk)]
    tris.append((lo[0], lo[1], hi[mid]))
    return tris


def _draw_sky(m, P, d, z, hk, R3, N, out_u, s_all, u0, cols, grad, uvk, vv, p, sky, far, seed, stats, shapes=None, lower=None):
    """hedges_r4.skyline: the top edge, the crown and the far side of one hedge, and its two end caps (module docstring).
    R3: the five road-face rows (n x 3) foot .. crown after every earlier round; N their normals. Returns triangles."""
    n = len(d)
    up = np.array([0.0, 0.0, 1.0])
    fk, ff, fs, mk = fine_stations(s_all, float(sky["step_m"]))
    at_pt = np.r_[0, np.cumsum(mk)]                      # the fine index of each original point
    w0, w1 = (1 - ff)[:, None], ff[:, None]

    def lin(a):
        a = np.asarray(a, float)
        return a[fk] * (w0 if a.ndim > 1 else w0[:, 0]) + a[fk + 1] * (w1 if a.ndim > 1 else w1[:, 0])
    hf = lin(hk)
    b, amp = skyline_bump(fs, s_all[-1], hf, seed, sky)
    dip = np.clip(-b / np.maximum(amp, 1e-6), 0.0, 1.0)
    ou = _unit(lin(out_u))
    ou3 = np.c_[ou, np.zeros(len(fs))]
    din = float(sky["dip_in_m"])
    rc_ = hedge_forms.part("round_crowns")
    b_fr = b                                             # the skyline as the fringe card draws it (at the 2 m points)
    if rc_ is not None:
        # T-133: the solid body carries body_share of the bushes' rise and fall; the leafy fringe above it the whole of
        # it. A 3-4 m hedge rose and fell 1-1.2 m within 1.5-3 m (skyline + height wander, MEASURED 33,300-33,330 R),
        # drawn with points 1 m apart as bare pyramids
        b = float(rc_.get("body_share", 1.0)) * b
    C = lin(R3[4]) + np.c_[-ou * (0.5 * din * dip)[:, None], b]
    if rc_ is not None and float(rc_.get("under_fringe_m", -1)) >= 0:
        # T-133: the fringe card (scenery._wall, hedge_edge) follows the bushes only at the 2 m points; between them a
        # crown that rose above it stood out of the leaves as a bare, pale pyramid (33,300 R). The ridge is kept under
        # the fringe's leaves: never more than under_fringe_m above the fringe's own line there
        C[:, 2] = np.minimum(C[:, 2], hedge_forms.fringe_cap(lin(R3[4])[:, 2], lin(b_fr[at_pt]), rc_))
    if shapes is not None:
        return _draw_shaped(m, P, d, z, R3, N, out_u, s_all, u0, cols, grad, uvk, vv, p, sky, far, stats, shapes,
                            (fk, ff, fs, mk, at_pt, lin, b, dip, ou, ou3, C), seed, lower=lower)
    fine_top = bool(sky.get("top_fine", False))
    if fine_top:
        T = lin(R3[3]) + np.c_[-ou * (din * dip)[:, None], float(sky["top_k"]) * b]
        sT = fs
    else:
        # the top edge keeps its 2 m points, raised and lowered with the bushes there (the ridge carries the outline)
        bi, di = b[at_pt], dip[at_pt]
        T = R3[3] + np.c_[-out_u * (din * di)[:, None], float(sky["top_k"]) * bi]
        sT = s_all
    S = R3[2]
    geo, fac, upk = float(sky["geo"]), float(p["face"]), float(p["up"])

    def nrm(row, sec, o3):
        t = np.gradient(row, axis=0)
        g = _unit(np.cross(t, sec))
        g = np.where((np.einsum("ij,ij->i", g, o3 + 0.3 * up) < 0)[:, None], -g, g)
        return _unit(geo * g + fac * o3 + upk * 1.5 * up)
    Tf = T if fine_top else lin(T)                       # the top edge at the fine points (for the crown's section)
    o3T = ou3 if fine_top else np.c_[out_u, np.zeros(n)]
    NT = nrm(T, (C - lin(S)) if fine_top else (C[at_pt] - S), o3T)
    NC = nrm(C, C - Tf, ou3)
    shade = 1.0 - float(sky["dip_dark"]) * dip
    colT = np.clip((lin(cols[:, 3, :]) * shade[:, None] if fine_top else cols[:, 3, :] * (1.0 - float(sky["dip_dark"]) * di)[:, None])
                   * grad[3], 0.0, 1.0)
    colC = np.clip(lin(cols[:, 4, :]) * grad[4] * shade[:, None], 0.0, 1.0)
    vT = (lin(vv[3]) + float(sky["top_k"]) * b) if fine_top else (vv[3] + float(sky["top_k"]) * bi)
    vC = (vT if fine_top else lin(vT)) + np.linalg.norm(C - Tf, axis=1)
    F = None
    merge = far is not None and sky.get("far_merge", True)
    if merge:
        F = np.c_[np.asarray(far["foot"], float), z - 0.2]
        ft = np.ones((n, 3)) if far.get("tint") is None else np.asarray(far["tint"], float)
        fu0 = float(far.get("u0", 37.3))
        nF = _unit(-np.c_[out_u, np.zeros(n)] + 0.5 * up)
        nCf = _unit(-ou3 * 0.5 + up)
        tF = np.clip(ft, 0, 1)
        tCf = np.clip(lin(ft) * shade[:, None], 0, 1)
    drawn = 0

    def corner(rk, far_side=False):
        r, i = rk
        if r == "S":
            return P(*S[i]), ((s_all[i] + u0) * uvk, (0.2 + vv[2][i]) * uvk), cols[i, 2, :] * grad[2], N[2][i]
        if r == "T":
            return P(*T[i]), ((sT[i] + u0) * uvk, (0.2 + vT[i]) * uvk), colT[i], NT[i]
        if r == "C" and not far_side:
            return P(*C[i]), ((fs[i] + u0) * uvk, (0.2 + vC[i]) * uvk), colC[i], NC[i]
        if r == "C":
            j = min(fk[i] + (1 if ff[i] > 0.5 else 0), n - 1)
            return P(*C[i]), (fs[i] + fu0, float(np.linalg.norm(C[i] - F[j]))), tCf[i], nCf[i]
        return P(*F[i]), (s_all[i] + fu0, 0.0), tF[i], nF[i]

    def put(poly, hint, far_side=False):
        cs = [corner(rk, far_side) for rk in poly]
        m.face([c[0] for c in cs], hint, [c[1] for c in cs], tint=[tuple(float(x) for x in np.clip(c[2], 0, 1)) for c in cs],
               vn=[c[3] for c in cs])
        return len(poly) - 2
    for k in range(n - 1):
        hiC = [("C", i) for i in range(at_pt[k], at_pt[k + 1] + 1)]
        rowT = [("T", i) for i in range(at_pt[k], at_pt[k + 1] + 1)] if fine_top else [("T", k), ("T", k + 1)]
        hint = out_u[k]
        for poly in _strip([("S", k), ("S", k + 1)], rowT):
            drawn += put(poly, np.array([*hint, 0.5]))
        for poly in _strip(rowT, hiC):
            drawn += put(poly, np.array([*(0.6 * hint), 1.0]))
        if merge:
            # the far side: one slope from the far foot to the ridge (was its face and its half of the crown: two quads)
            for poly in _strip([("F", k), ("F", k + 1)], hiC):
                drawn += put(poly, np.array([*(-out_u[k]), 0.5]), far_side=True)
    if merge:
        # the two ends: road foot, top edge, ridge, far foot (the far top edge is gone, so the old end would stand proud)
        tng = _unit(np.gradient(d, axis=0))
        for k, ic, it, sg in ((0, 0, 0, -1.0), (n - 1, len(fs) - 1, len(T) - 1, 1.0)):
            pts = [P(*R3[0][k]), P(*T[it]), P(*C[ic]), P(*F[k])]
            m.face(pts, np.array([*(tng[k] * sg), 0.0]), [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)],
                   tint=[tuple(float(x) for x in tF[k])] * 4, vn=[_unit(np.array([*(tng[k] * sg), 0.4]))] * 4)
            drawn += 2
    if stats is not None:
        stats["hedges_r4_skyline_m"] = stats.get("hedges_r4_skyline_m", 0) + int(s_all[-1])
        stats["hedges_r4_skyline_tris"] = stats.get("hedges_r4_skyline_tris", 0) + drawn
    return drawn


def _draw_shaped(m, P, d, z, R3, N, out_u, s_all, u0, cols, grad, uvk, vv, p, sky, far, stats, sh, fine, seed, lower=None):
    """hedges_r4.bush_shapes (T-091 fifth part): the road face of an uncut hedge as a row of bushes, each its own rounded
    volume, with the skyline's top, crown, far slope and ends (as _draw_sky). The shoulder and top-edge rows (and the
    bulge with fine_bulge) are drawn at the skyline's fine points (step_m, the crown's), not every 2 m; the joins between
    bushes are the skyline's dips (bush_joins), so each notch runs down from a dip of the top. As in the films, the plants
    part at their crowns and merge toward the foot: the notch is deepest at the top edge and fades out by the bulge.
      - plan: at each join the face is drawn in toward the hedge's middle (depth_m, at most depth_share of the road-side
        half-width, never within clear_m of the crown; rows: the share at the bulge, shoulder and top edge), each bush
        round as an ellipse from join to join (1 - sqrt(1 - q^2), q -1 .. 1 across it); some bushes stand back as a whole
        (up to setback_m). Every point is the old face's point at that station drawn in, never out: the plan outline
        toward the road is as it was.
      - section: the shoulder and the top edge lower toward the joins (arc x the face's height), so each bush has its own
        rounded shoulder and the crease under the crown's slope is a row of humps, not one line; the ridge is untouched.
      - shading: each face's normals bend along the hedge with q (bend: foot, bulge, shoulder, top edge, crown), split at
        the joins, so the two flanks of a notch turn away from each other and each bush is lit on one side and in shade
        on the other; vertex colour darker toward the joins (join_dark, per row) and on the bushes standing back.
    The foot keeps its 2 m points (and the bulge unless fine_bulge). Rows: foot F, bulge B (b at the 2 m points), shoulder
    S, top edge T, crown C, far foot G. Returns the triangles drawn."""
    fk, ff, fs, mk, at_pt, lin, b, dip, ou, ou3, C = fine
    n, nf = len(d), len(fs)
    up = np.array([0.0, 0.0, 1.0])
    din = float(sky["dip_in_m"])
    dfine = lin(d)
    F = R3[0]
    Flin = lin(F)
    B0, S0 = lin(R3[1]), lin(R3[2])
    T0 = lin(R3[3]) + np.c_[-ou * (din * dip)[:, None], float(sky["top_k"]) * b]
    rc_ = hedge_forms.part("round_crowns")
    if rc_ is not None and float(rc_.get("under_fringe_m", -1)) >= 0:     # T-133: the top edge under the fringe too
        T0[:, 2] = np.minimum(T0[:, 2], hedge_forms.fringe_cap(lin(R3[3])[:, 2], float(sky["top_k"]) * lin(b[at_pt]), rc_))

    def off(a):
        return np.einsum("ij,ij->i", np.asarray(a, float)[:, :2] - dfine, ou)
    oB, oS, oT, oC = off(B0), off(S0), off(T0), off(C)
    env = np.maximum.reduce([oB, oS, oT])
    # the bushes: joins at the skyline's dips; each join its depth, each bush its set-back
    J = bush_joins(b, sh)
    rng = rng_for(("hedge_shapes", *seed))
    lo_d, hi_d = (float(v) for v in sh["depth_m"])
    Dj = rng.uniform(lo_d, hi_d, len(J))
    rcd_ = hedge_forms.part("round_crowns")
    if rcd_ is not None:
        # T-133: shallower notches at the joins (notch_depth_k of the depth): 0.35-0.6 m deep at the top edge they cut
        # each bush into a box with vertical sides once its crown is drawn as a dome (same random numbers)
        Dj = Dj * float(rcd_.get("notch_depth_k", 1.0))
    Dj = np.minimum(Dj, float(sh["depth_share"]) * np.maximum(env[J] - oC[J], 0.0))
    nb = len(J) - 1
    sb = float(sh["setback_m"]) * rng.uniform(0.0, 1.0, max(nb, 1))[:nb] ** 1.5
    sb = np.minimum(sb, 0.6 * np.minimum(Dj[:-1], Dj[1:]))
    bush_of = np.clip(np.searchsorted(J, np.arange(nf), side="right") - 1, 0, max(nb - 1, 0))
    cen = 0.5 * (fs[J[:-1]] + fs[J[1:]])
    hw = np.maximum(0.5 * (fs[J[1:]] - fs[J[:-1]]), 1e-6)

    def q_of(s_, kb):
        return np.clip((np.asarray(s_, float) - cen[kb]) / hw[kb], -1.0, 1.0)
    q = q_of(fs, bush_of)
    rc_ = hedge_forms.part("round_crowns")
    # T-133 round_crowns: a softer notch (q^p) than the circle, which met the join vertically (a V in the top edge)
    shape_ = hedge_forms.notch_shape(q, rc_["notch_pow"]) if rc_ is not None else 1.0 - np.sqrt(np.clip(1.0 - q ** 2, 0.0, 1.0))
    Dside = np.where(q < 0, Dj[bush_of], Dj[np.minimum(bush_of + 1, len(J) - 1)])
    rec = sb[bush_of] + (Dside - sb[bush_of]) * shape_
    rec[J] = Dj                                            # a join is the deepest point of both bushes
    end_m = max(float(sh["end_m"]), 1e-6)
    rec *= np.clip(np.minimum(fs, s_all[-1] - fs) / end_m, 0.0, 1.0)
    kr = [float(v) for v in sh["rows"]]
    clear = float(sh["clear_m"])

    def drawn_in(R, o_, k_):
        r_ = np.minimum(k_ * rec, np.maximum(o_ - oC - clear, 0.0))
        return R - np.c_[ou * r_[:, None], np.zeros(nf)], r_
    B, rB = drawn_in(B0, oB, kr[0])
    S, rS = drawn_in(S0, oS, kr[1])
    T, rT = drawn_in(T0, oT, kr[2])
    arc_s, arc_t = (float(v) for v in sh.get("arc", (0.0, 0.0)))
    if arc_s > 0 or arc_t > 0:
        # each bush's shoulder and top edge an arc: lower toward the joins (by arc x the face's height there), so the
        # creases between the face, its shoulder and the crown's slope are rows of rounded bush outlines, not lines the
        # length of the hedge (the ridge, the hedge's height, is not touched)
        hS = np.maximum(T0[:, 2] - Flin[:, 2], 0.3)
        sh_ = (rec / np.maximum(Dside, 1e-6)).clip(0.0, 1.0)
        zB_ = np.maximum(B0[:, 2], lin(R3[1])[:, 2])
        S[:, 2] = np.maximum(S[:, 2] - arc_s * hS * sh_, zB_ + 0.1 * hS)
        T[:, 2] = np.maximum(T[:, 2] - arc_t * hS * sh_, S[:, 2] + 0.08 * hS)
    rc_ = hedge_forms.part("round_crowns")
    if rc_ is not None and float(rc_.get("flat_crown_m", -1)) >= 0:
        # T-133: the crown as the films show it, the leafy face carried up to the outline. The top edge stood up to
        # 0.9 m under the ridge (0.97 of the height, lowered by arc toward each join), so from the road the crown's
        # road-side slope rose over the face as a band of bare pyramids, tipped to the sky and lit (MEASURED with the
        # rows coloured, 33,300 R). Now the top edge stands flat_crown_m under the ridge at its own point: the ridge
        # and the hedge's height are untouched, and the shoulder band under it is steeper (more face, less roof)
        if float(rc_.get("dome_arc", 0.0)) > 0:
            # each bush's crown a dome: the ridge lowers toward its joins as the top edge did (dome_arc x the face's
            # height there, along the notch's own curve), so the outline is a row of rounded tops, not boxes
            hS_ = np.maximum(T0[:, 2] - Flin[:, 2], 0.3)
            shd_ = (rec / np.maximum(Dside, 1e-6)).clip(0.0, 1.0)
            C = C.copy()
            C[:, 2] = np.maximum(C[:, 2] - float(rc_["dome_arc"]) * hS_ * shd_, S[:, 2] + 0.2 * hS_)
        T[:, 2] = np.maximum(T[:, 2], C[:, 2] - float(rc_["flat_crown_m"]))
        T[:, 2] = np.minimum(T[:, 2], C[:, 2] - 0.02)
    if lower is not None:
        B, rB, low_ = _lower_rows(B0, S, Flin, oB, oC, rec, fs, s_all, at_pt, J, bush_of, q_of, ou, ou3, R3, N, cols, grad,
                                  lin, sh, lower, seed, clear, end_m)
    # T-140 hedge_bodies (scenery.hedge_bodies_t140): the rounded ends, the lumps over the face
    lp_, en_ = hedge_bodies.cpart("lumps"), hedge_bodies.cpart("ends")
    pre_ = {"B": B.copy(), "S": S.copy(), "T": T.copy(), "C": C.copy()}
    hS_ = np.maximum(T0[:, 2] - Flin[:, 2], 0.3)
    ao_ = {}

    def _aov(k_):                     # a row's pocket share (0 where the lumps are off)
        return np.broadcast_to(np.asarray(ao_.get(k_, 0.0), float), (len(B),))

    def room(R_):
        return np.maximum(off(R_) - oC - clear, 0.0)
    if en_ is not None:
        # ends: the last end_m of the hedge drawn in toward its middle and lowered, eased (no box end)
        pull_ = hedge_bodies.end_pull(fs, s_all[-1], en_)
        for R_ in (B, S, T):
            R_[:, :2] -= ou * (pull_ * float(en_["in_k"]) * room(R_))[:, None]
        dz_ = pull_ * float(en_["drop"]) * hS_
        C = C.copy()
        C[:, 2] = np.maximum(C[:, 2] - dz_, Flin[:, 2] + 0.5 * hS_)
        T[:, 2] = np.minimum(T[:, 2] - dz_, C[:, 2] - 0.02)
        S[:, 2] = np.minimum(S[:, 2] - 0.7 * dz_, T[:, 2] - 0.05 * hS_)
        B[:, 2] = np.minimum(B[:, 2], S[:, 2] - 0.05 * hS_)
        if stats is not None:
            stats["hedge_bodies_t140_ends"] = stats.get("hedge_bodies_t140_ends", 0) + 2
    if lp_ is not None:
        # lumps: every face point drawn in by the leaf masses' noise (never out); the top edge and ridge rise and fall
        rk_ = lp_.get("rows") or {}
        for nm_, R_ in (("B", B), ("S", S), ("T", T)):
            r_, amp_ = hedge_bodies.lump_depth(R_, hS_, lp_)
            r_ = np.minimum(r_ * float(rk_.get(nm_, 1.0)), room(R_))
            R_[:, :2] -= ou * r_[:, None]
            ao_[nm_] = np.clip(r_ / np.maximum(amp_, 1e-6), 0.0, 1.0)
        C = C.copy()
        C[:, 2] = C[:, 2] + hedge_bodies.lump_rise(C, hS_, lp_)
        T[:, 2] = np.minimum(T[:, 2] + hedge_bodies.lump_rise(T, hS_, lp_), C[:, 2] - 0.02)
        S[:, 2] = np.minimum(S[:, 2], T[:, 2] - 0.05 * hS_)
        if stats is not None:
            stats["hedge_bodies_t140_lumps_m"] = stats.get("hedge_bodies_t140_lumps_m", 0) + int(s_all[-1])
            stats["hedge_bodies_t140_lumps_pocket_max"] = round(max(stats.get("hedge_bodies_t140_lumps_pocket_max", 0.0),
                                                                  float(max((np.max(v_) for v_ in ao_.values()), default=0.0))), 3)
    # smooth base normals from the face before the bushes were drawn in (the bend below gives each bush its form)
    geo, fac, upk = float(sky["geo"]), float(p["face"]), float(p["up"])

    def nrm(row, sec, k_up):
        t = np.gradient(row, axis=0)
        g = _unit(np.cross(t, sec))
        g = np.where((np.einsum("ij,ij->i", g, ou3 + 0.3 * up) < 0)[:, None], -g, g)
        return _unit(geo * g + fac * ou3 + upk * k_up * up)
    NB = nrm(B0, S0 - Flin, 1.0 + 0.5 * 1 / 4)
    NS = nrm(S0, T0 - B0, 1.0 + 0.5 * 2 / 4)
    NT = nrm(T0, C - S0, 1.5)
    NC = nrm(C, C - T0, 1.5)
    tng = _unit(np.c_[np.gradient(dfine, axis=0), np.zeros(nf)])
    tngF = _unit(np.c_[np.gradient(np.asarray(d, float), axis=0), np.zeros(n)])
    bend = [float(v) for v in sh["bend"]]
    shade = 1.0 - float(sky["dip_dark"]) * dip
    colB = lin(cols[:, 1, :]) * grad[1]
    colS = lin(cols[:, 2, :]) * grad[2]
    colT = lin(cols[:, 3, :]) * grad[3] * shade[:, None]
    colC = lin(cols[:, 4, :]) * grad[4] * shade[:, None]
    if rc_ is not None and float(rc_.get("crown_as_face", 0.0)) > 0:
        # T-133: the crown lit and toned as the face under it, not as a pale lid: from 10-50 m its lit, up-turned planes
        # read as bare caps over the leaves (sheets 33,300 R). crown_as_face: the share taken from the face
        k_ = float(rc_["crown_as_face"])
        NT = _unit((1 - k_) * NT + k_ * _unit(NS + 0.35 * up))
        NC = _unit((1 - k_) * NC + k_ * _unit(NS + 0.5 * up))
        colT = (1 - k_) * colT + k_ * colS * shade[:, None]
        colC = (1 - k_) * colC + k_ * colS * shade[:, None] * 0.95
    if lp_ is not None or en_ is not None:
        # T-140: the shading normals take the moved surface's own turn, the colour darkens in the pockets
        gk_ = float(lp_["geo_k"]) if lp_ is not None else 0.6
        aok_ = float(lp_["ao"]) if lp_ is not None else 0.0
        NB = hedge_bodies.turn_normals(NB, pre_["B"], B, pre_["S"] - Flin, S - Flin, ou3, gk_)
        NS = hedge_bodies.turn_normals(NS, pre_["S"], S, pre_["T"] - pre_["B"], T - B, ou3, gk_)
        NT = hedge_bodies.turn_normals(NT, pre_["T"], T, pre_["C"] - pre_["S"], C - S, ou3, gk_)
        colB = colB * (1.0 - aok_ * _aov("B"))[:, None]
        colS = colS * (1.0 - aok_ * _aov("S"))[:, None]
        colT = colT * (1.0 - 0.7 * aok_ * _aov("T"))[:, None]
        if lower is not None:
            low_ = dict(low_)
            low_["nB"] = hedge_bodies.turn_normals(low_["nB"], pre_["B"], B, pre_["S"] - Flin, S - Flin, ou3, gk_)
            low_["colB"] = low_["colB"] * (1.0 - aok_ * _aov("B"))[:, None]
    vB, vS = lin(vv[1]), lin(vv[2])
    vT = lin(vv[3]) + float(sky["top_k"]) * b
    vC = vT + np.linalg.norm(C - T, axis=1)
    jd = [float(v) for v in sh["join_dark"]]
    sbk = sb / max(float(sh["setback_m"]), 1e-6) if nb else sb
    merge = far is not None and sky.get("far_merge", True)
    if merge:
        G = np.c_[np.asarray(far["foot"], float), z - 0.2]
        ft = np.ones((n, 3)) if far.get("tint") is None else np.asarray(far["tint"], float)
        fu0 = float(far.get("u0", 37.3))
        nG = _unit(-np.c_[out_u, np.zeros(n)] + 0.5 * up)
        nCf = _unit(-ou3 * 0.5 + up)
        tG = np.clip(ft, 0, 1)
        tCf = np.clip(lin(ft) * shade[:, None], 0, 1)
    fine_rows = {"B": (B, NB, colB, vB, 1), "S": (S, NS, colS, vS, 2), "T": (T, NT, colT, vT, 3), "C": (C, NC, colC, vC, 4)}
    fine_b = bool(sh.get("fine_bulge", False)) or lower is not None

    def corner(rk, kb, far_side=False):
        r, i = rk
        if r == "G":
            return P(*G[i]), (s_all[i] + fu0, 0.0), tG[i], nG[i]
        if r == "C" and far_side:
            j = min(fk[i] + (1 if ff[i] > 0.5 else 0), n - 1)
            return P(*C[i]), (fs[i] + fu0, float(np.linalg.norm(C[i] - G[j]))), tCf[i], nCf[i]
        if lower is not None and r in "FB":             # hedges_r4.lower_face: one normal and colour per point, no seam
            if r == "F":
                return P(*R3[0][i]), ((s_all[i] + u0) * uvk, (0.2 + vv[0][i]) * uvk), low_["colF"][i], low_["nF"][i]
            return P(*B[i]), ((fs[i] + u0) * uvk, (0.2 + low_["vB"][i]) * uvk), low_["colB"][i], low_["nB"][i]
        if r in "Fb":                                   # the foot, and the bulge at its 2 m points (fine_bulge false)
            jb = 0 if r == "F" else 1
            qq = float(q_of(s_all[i], kb))
            nv = _unit(N[jb][i] + bend[jb] * qq * tngF[i])
            dk = (1.0 - jd[jb] * (1.0 - np.sqrt(max(1.0 - qq * qq, 0.0)))) * (1.0 - 0.5 * jd[jb] * sbk[kb])
            return P(*R3[jb][i]), ((s_all[i] + u0) * uvk, (0.2 + vv[jb][i]) * uvk), cols[i, jb, :] * grad[jb] * dk, nv
        xyz, nn_, col, vrow, jb = fine_rows[r]
        qq = float(q_of(fs[i], kb))
        nv = _unit(nn_[i] + bend[jb] * qq * tng[i])
        dk = (1.0 - jd[jb] * (1.0 - np.sqrt(max(1.0 - qq * qq, 0.0)))) * (1.0 - 0.5 * jd[jb] * sbk[kb])
        return P(*xyz[i]), ((fs[i] + u0) * uvk, (0.2 + vrow[i]) * uvk), col[i] * dk, nv

    def put(poly, hint, far_side=False):
        ss = [fs[i] if r in "BSTC" else s_all[i] for r, i in poly]
        kb = int(np.clip(np.searchsorted(fs[J], float(np.mean(ss)), side="right") - 1, 0, max(nb - 1, 0)))
        cs = [corner(rk, kb, far_side) for rk in poly]
        m.face([c[0] for c in cs], hint, [c[1] for c in cs], tint=[tuple(float(x) for x in np.clip(c[2], 0, 1)) for c in cs],
               vn=[c[3] for c in cs])
        return len(poly) - 2
    drawn = 0
    for k in range(n - 1):
        ix = range(at_pt[k], at_pt[k + 1] + 1)
        rows_ = {r: [(r, i) for i in ix] for r in "BSTC"}
        hint = out_u[k]
        lowB = rows_["B"] if fine_b else [("b", k), ("b", k + 1)]
        for poly in _strip([("F", k), ("F", k + 1)], lowB):
            drawn += put(poly, np.array([*hint, 0.0]))
        for lo_r, hi_r, hz in ((lowB, rows_["S"], 0.2), (rows_["S"], rows_["T"], 0.5)):
            for poly in _strip(lo_r, hi_r):
                drawn += put(poly, np.array([*hint, hz]))
        for poly in _strip(rows_["T"], rows_["C"]):
            drawn += put(poly, np.array([*(0.6 * hint), 1.0]))
        if merge:
            for poly in _strip([("G", k), ("G", k + 1)], rows_["C"]):
                drawn += put(poly, np.array([*(-out_u[k]), 0.5]), far_side=True)
    if merge:
        tn_ = _unit(np.gradient(np.asarray(d, float), axis=0))
        for k, ic, sg in ((0, 0, -1.0), (n - 1, nf - 1, 1.0)):
            tk_ = np.array([*(tn_[k] * sg), 0.0])
            if en_ is not None and float(en_.get("cap_bulge", 0.0)) > 0.0:
                # T-140 ends: the end closed by a low dome of four faces round a point bulged out along the hedge
                # (lit round), not one flat quad (the box end)
                Q_ = hedge_bodies.end_dome(F[k], T[ic], C[ic], G[k], tk_, en_)
                ring_ = [F[k], T[ic], C[ic], G[k]]
                tq_ = tuple(float(x) for x in tG[k])
                for a_ in range(4):
                    p0_, p1_ = ring_[a_], ring_[(a_ + 1) % 4]
                    m.face([P(*p0_), P(*p1_), P(*Q_)], tk_, hedge_bodies.dome_uv([p0_, p1_, Q_], tk_, float(F[k][2]), uvk),
                           tint=[tq_] * 3,
                           vn=[hedge_bodies.dome_normal(x_, Q_, tk_) for x_ in (p0_, p1_)] + [_unit(tk_ + np.array([0, 0, 0.3]))])
                drawn += 4
                continue
            pts = [P(*F[k]), P(*T[ic]), P(*C[ic]), P(*G[k])]
            m.face(pts, np.array([*(tn_[k] * sg), 0.0]), [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)],
                   tint=[tuple(float(x) for x in tG[k])] * 4, vn=[_unit(np.array([*(tn_[k] * sg), 0.4]))] * 4)
            drawn += 2
    if stats is not None:
        stats["hedges_r4_skyline_m"] = stats.get("hedges_r4_skyline_m", 0) + int(s_all[-1])
        stats["hedges_r4_skyline_tris"] = stats.get("hedges_r4_skyline_tris", 0) + drawn
        stats["hedges_r4_bush_shapes_m"] = stats.get("hedges_r4_bush_shapes_m", 0) + int(s_all[-1])
        stats["hedges_r4_bush_shapes_bushes"] = stats.get("hedges_r4_bush_shapes_bushes", 0) + nb
        stats["hedges_r4_bush_shapes_max_in_m"] = round(max(stats.get("hedges_r4_bush_shapes_max_in_m", 0.0),
                                                            float(max(rB.max(), rS.max(), rT.max()))), 3)
        if lower is not None:
            stats["hedges_r4_lower_face_m"] = stats.get("hedges_r4_lower_face_m", 0) + int(s_all[-1])
            stats["hedges_r4_lower_face_max_in_m"] = round(max(stats.get("hedges_r4_lower_face_max_in_m", 0.0), float(rB.max())), 3)
    return drawn


def _lower_rows(B0, S, Flin, oB, oC, rec, fs, s_all, at_pt, J, bush_of, q_of, ou, ou3, R3, N, cols, grad, lin, sh, lo,
                seed, clear, end_m):
    """hedges_r4.lower_face (T-091 sixth part): the face below the shoulder (foot and bulge rows) of a shaped hedge.
    MEASURED (docs/hedges.md "Round 4, sixth part"): within 5-15 m it read as flat upright panels because (1) the foot
    to bulge quad was one flat plane 2 m wide and 1-1.6 m tall; (2) its corners took the bend and darkening of the
    bush the polygon lay in, so two quads meeting at a 2 m point carried different normals and tones (a hard vertical
    seam); (3) its shading normals leaned to the sky (bush_light up 0.65), so at the grazing angle the driver sees it
    each plane mirrored the bright sky as one even grey sheen over a vertex colour darkened at the foot.
    Now: the bulge at the skyline's 1 m points, each drawn IN by a smooth relief (0 to relief_m; joins folded in by
    join_share of the notch's depth; dark hollows hole_in_m deeper) and its height wandering by lift_h of the face;
    normals per point from the real surface, the outward face and low_up (the foot turned down, out of the sky), bent
    smoothly across each bush (sin, zero at the joins: no seam); vertex colour per point: the bush's tone x the
    join darkening of the point's own bush x gain, darker in the hollows (ao x relief share, hole_dark) with blots
    blot_span_m apart. Never outward: every bulge point is the old point at that station drawn in.
    Returns the bulge row (nf x 3), its draw-in (nf) and the foot's and bulge's normals, colours and v."""
    nf = len(fs)
    n = len(s_all)
    up = np.array([0.0, 0.0, 1.0])
    rl = rng_for(("hedge_lower", *seed))
    rmax = float(lo["relief_m"])
    u1 = np.clip(0.5 + 0.5 * _smooth_noise(rl, fs, lo["relief_span_m"]), 0.0, 1.0)
    hs_ = float(lo["hole_share"])
    hn = 0.5 + 0.5 * _smooth_noise(rl, fs, lo["hole_span_m"])
    hole = np.clip((hn - (1.0 - hs_)) / max(hs_, 1e-6), 0.0, 1.0)
    fade = np.clip(np.minimum(fs, s_all[-1] - fs) / max(end_m, 1e-6), 0.0, 1.0)
    r_ = np.maximum(rmax * u1 ** 1.5, float(lo["join_share"]) * rec) + float(lo["hole_in_m"]) * hole
    r_ = np.minimum(r_ * fade, np.maximum(oB - oC - clear, 0.0))
    B = B0 - np.c_[ou * r_[:, None], np.zeros(nf)]
    hS = np.maximum(S[:, 2] - Flin[:, 2], 0.3)
    B[:, 2] = B[:, 2] + float(lo["lift_h"]) * hS * _smooth_noise(rl, fs, lo["relief_span_m"]) * fade
    B[:, 2] = np.clip(B[:, 2], Flin[:, 2] + 0.15 * hS, np.maximum(S[:, 2] - 0.12 * hS, Flin[:, 2] + 0.15 * hS))
    # normals: the real surface (geo) with the outward face and low_up, bent smoothly across each bush
    geo, fac = float(lo["geo"]), float(lo["face"])
    lu0, lu1 = (float(v) for v in lo["low_up"])
    bF, bB = (float(v) for v in lo["bend"])
    jF, jB = (float(v) for v in lo["join_dark"])
    tB = np.gradient(B, axis=0)
    gB = _unit(np.cross(tB, S - Flin))
    gB = np.where((np.einsum("ij,ij->i", gB, ou3) < 0)[:, None], -gB, gB)
    tng = _unit(np.c_[tB[:, :2], np.zeros(nf)])
    qB = q_of(fs, bush_of)
    nB = _unit(geo * gB + fac * ou3 + lu1 * up + bB * np.sin(np.pi * qB)[:, None] * tng)
    F = R3[0]
    Bp = B[at_pt]
    tF = np.gradient(F, axis=0)
    out3 = ou3[at_pt]
    gF = _unit(np.cross(tF, Bp - F))
    gF = np.where((np.einsum("ij,ij->i", gF, out3) < 0)[:, None], -gF, gF)
    kbF = bush_of[at_pt]
    qF = np.array([float(q_of(s_all[i], kbF[i])) for i in range(n)])
    tngF = _unit(np.c_[tF[:, :2], np.zeros(n)])
    nF = _unit(geo * gF + fac * out3 + lu0 * up + bF * np.sin(np.pi * qF)[:, None] * tngF)
    # colours: the bush's tone, the point's own bush's join darkening (continuous at the joins), the hollows darker
    gn0, gn1 = (float(v) for v in lo["gain"])
    blot = float(lo["blot"]) * _smooth_noise(rl, fs, lo["blot_span_m"])
    dkB = 1.0 - jB * (1.0 - np.sqrt(np.clip(1.0 - qB ** 2, 0.0, 1.0)))
    shadeB = (1.0 - float(lo["ao"]) * np.clip(r_ / max(rmax, 1e-6), 0.0, 1.0)) * (1.0 - float(lo["hole_dark"]) * hole)
    colB = np.clip(lin(cols[:, 1, :]) * grad[1] * (gn1 * dkB * shadeB * (1.0 + blot))[:, None], 0.0, 1.0)
    dkF = 1.0 - jF * (1.0 - np.sqrt(np.clip(1.0 - qF ** 2, 0.0, 1.0)))
    colF = np.clip(cols[:, 0, :] * grad[0] * (gn0 * dkF * (1.0 + blot[at_pt]) * (1.0 - 0.5 * float(lo["hole_dark"]) * hole[at_pt]))[:, None], 0.0, 1.0)
    vB = np.linalg.norm(B - Flin, axis=1)                  # the leaves' v up the face from the foot (as vv[1])
    return B, r_, {"nB": nB, "colB": colB, "nF": nF, "colF": colF, "vB": vB}
