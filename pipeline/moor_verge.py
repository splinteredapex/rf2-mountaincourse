"""The Mountain's verges as moor, not lawn (T-127, 20 Dec 2026; config/course.yaml scenery.mountain_verges).

The QA of lap 0.40.20 (docs/reviews/qa-lap-v0.40.20.md, far action 1) found the strip from the road's edge to the wire
fence, and some way beyond it, drawn as a bright even lawn at 42,264, 43,010, 45,320, 47,250, 48,375 and 50,620, where
the 2023 onboard shows straw-olive tussock, rush and peat to the tarmac. CAUSE (verified on the 0.40.20 lap OBJ and in
renders, docs/photo-textures.md "Mountain verges (T-127)"): the ground there is `moor_verge` (0-4.9 m past the edge) and
`moor_grass` (beyond), and both take their whole colour from vertex colour (pipeline/vcol.py colours) over a near-neutral
albedo. Near the road neither gets the measured Sentinel-2 pattern (moor_measured eases it in from 20 m) and only half of
the film tone (film_tone_near), so what shows is the made-up drift: moor_verge's greener grass and its green flush on 25 %
of the ground, moor_grass's green flushes (flush_rgb G/R 1.22), and the km drift's hue term. At Black Hut the lap's
verge vertex colour averaged G/R 1.07 and rendered G/R 1.11-1.22 against the film's 1.00-1.04 (0.95-0.97 behind the
fence). The hill beyond, with the measured pattern and the full tone, renders olive (G/R 0.96): hence the change of
ground a few metres from the road. These are drifts on local coordinates, so a section build draws the same place in
another phase of them (straw at 47,250 where the lap is green): the fault is the share of green, not one place.

Here, on the Mountain only (nearest course station in `stations`, eased over `fade_m`) and within `reach_m` of the
centre line (eased out over `reach_fade_m`), the listed materials' vertex colour keeps its brightness pattern but its
hue and saturation are pulled `chroma_k` of the way to the film's straw-olive (`chroma`, a colour whose own brightness
does not matter), times `value`. moor_verge is first given moor_grass's colour at the same point (`seam`), so the two
meet without a line; then a soft green band of `edge_m` at the tarmac (the film's narrow strip of lush grass along the
edge line) multiplies by `edge_rgb`. The plant clumps take the ground's tint (scenery._moor_tint), so they follow.
SEEN: the colours, 2023 onboard 889.6, 945.0, 980.3, 1,047.6 s, sampled against the road in the same frame.
ESTIMATED: every share and distance, the nominal half width of the road, and the game's rendering of it (offline only).
"""
from __future__ import annotations

import numpy as np

_LUM = np.array([0.2126, 0.7152, 0.0722])
SETTINGS = [None]          # scenery.mountain_verges, set by configure() (build_track) or by a test
_BUSY = [False]            # guard: moor_verge asks vcol for moor_grass's colour


def configure(cfg):
    """Read config/course.yaml scenery.mountain_verges from the build's config (None or off = nothing changes)."""
    st = ((cfg or {}).get("scenery") or {}).get("mountain_verges")
    SETTINGS[0] = dict(st) if isinstance(st, dict) and st.get("enabled", False) else None
    configure_tufts(cfg)                               # T-130: scenery.mountain_tufts (below)
    configure_material(cfg)                            # T-134: scenery.mountain_verge_material (below)
    configure_band(cfg)                                # T-134: scenery.mountain_band (below)
    return SETTINGS[0]


# ----------------------------------------------------------------------------- T-134: the Mountain verge's own material
# T-130's rough verge map (materials.yaml texture_budget moor_verge_rough) was put on moor_verge, which is also the turf
# of the lowland rough-verge strips (scenery.verge_strips: Brandish, Cronk-y-Voddy, Rhencullen) and the Bungalow's green
# (landmarks bungalow_moor_turf). Now the moor verge faces that build_track's moor look makes (0-4.9 m past the edge,
# above the moor line) whose nearest course station is in `stations` are drawn in `material` (moor_verge_mtn: moor_verge
# with T-130's maps); everything else in moor_verge keeps lap 0.40.22's maps. Same vertex colour (vcol through ALIAS),
# same surface (config/surfaces.yaml grass). Only when the material exists (its texture item on).
MATERIAL = [None]        # scenery.mountain_verge_material, set by configure_material()
ALIAS = {"moor_verge_mtn": "moor_verge"}


def configure_material(cfg):
    st = ((cfg or {}).get("scenery") or {}).get("mountain_verge_material")
    MATERIAL[0] = None
    if isinstance(st, dict) and st.get("enabled", False):
        import texbudget
        name = str(st.get("material", "moor_verge_mtn"))
        if name in (texbudget.load().get("materials") or {}):
            MATERIAL[0] = {**st, "material": name}
    return MATERIAL[0]


def own_material(out, sel, e, n):
    """build_track's ground faces: `out` (names), `sel` the faces just made moor_verge, (e, n) their world centres ->
    `out` with those on the Mountain's stations in the Mountain verge's own material."""
    st = MATERIAL[0]
    if st is None or not np.any(sel):
        return out
    import moortint
    tree, _, S = moortint._road()
    q = np.flatnonzero(sel)
    _, k = tree.query(np.c_[np.asarray(e)[q], np.asarray(n)[q]])
    a, b = (float(x) for x in st.get("stations", [42700, 55950]))
    on = (S[k] >= a) & (S[k] <= b)
    if not on.any():
        return out
    out = np.asarray(out)
    if out.dtype.kind == "U" and out.dtype.itemsize // 4 < len(st["material"]):
        out = out.astype(f"<U{len(st['material'])}")
    else:
        out = out.copy()
    out[q[on]] = st["material"]
    st["used"] = True                                  # build_track declares the material only when it is drawn
    return out


def _smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def weights(e, n, st):
    """World (e, n) -> (weight 0..1 of the change, distance from the course centre line m, nearest course station m)."""
    import moortint
    tree, _, S = moortint._road()
    d, k = tree.query(np.c_[e, n])
    s = S[k]
    a, b = (float(x) for x in st.get("stations", [41300, 55950]))
    fd = max(float(st.get("fade_m", 150.0)), 1e-6)
    ws = _smooth((s - a) / fd) * _smooth((b - s) / fd)
    r, rf = float(st.get("reach_m", 60.0)), max(float(st.get("reach_fade_m", 40.0)), 1e-6)
    wr = 1.0 - _smooth((d - r) / rf)
    return ws * wr, d, s


def apply(material, xy, out):
    """vcol.colours' last step: (N,2) local metres, (N,3) colour -> the colour, changed on the Mountain's near ground."""
    st = SETTINGS[0]
    named, material = material, ALIAS.get(material, material)       # T-134: moor_verge_mtn is moor_verge here
    if st is None or out is None or _BUSY[0] or material not in (st.get("materials") or ()) or not len(xy):
        return out
    import fieldtint
    if fieldtint.ORIGIN[0] is None:
        return out
    xy = np.asarray(xy, float).reshape(-1, 2)
    wor = xy + np.array(fieldtint.ORIGIN[0])
    w, d, _ = weights(wor[:, 0], wor[:, 1], st)
    if not (w > 0).any():
        return out
    out = np.asarray(out, float)
    base = out
    seam = st.get("seam")
    if seam and material != seam:
        import vcol
        _BUSY[0] = True
        try:
            sc = vcol.colours(seam, xy)
        finally:
            _BUSY[0] = False
        if sc is not None:
            base = np.asarray(sc, float)
    lum = np.maximum(base @ _LUM, 1e-6)
    ch = base / lum[:, None]
    tgt = np.asarray(st.get("chroma", [1.0, 1.0, 0.87]), float)
    tgt = tgt / float(tgt @ _LUM)
    k = float(st.get("chroma_k", 0.75))
    new = lum[:, None] * (ch + k * (tgt - ch)) * float(st.get("value", 1.0))
    em = float(st.get("edge_m", 0.0))
    if em > 0 and material in (st.get("edge_materials") or ()):
        past = d - float(st.get("half_width_m", 3.5))
        we = 1.0 - _smooth((past - em) / max(float(st.get("edge_soft_m", 0.8)), 1e-6))
        er = np.asarray(st.get("edge_rgb", [1.0, 1.0, 1.0]), float)
        new = new * (1 + we[:, None] * (er - 1))
    bd = BAND[0]
    gr = (bd or {}).get("ground")
    if gr and named in (gr.get("materials") or ()):
        # T-134 scenery.mountain_band.ground: the turf under the long-grass band green as the band (the film's ground
        # does not show through it as straw), only on the Mountain verge's own material (not the Bungalow green)
        past = d - float(st.get("half_width_m", 3.5))
        wg = 1.0 - _smooth((past - float(gr.get("m", 1.6))) / max(float(gr.get("soft_m", 0.6)), 1e-6))
        new = new * (1 + wg[:, None] * (np.asarray(gr.get("rgb", [1.0, 1.0, 1.0]), float) - 1))
    res = out + w[:, None] * (new - out)
    return np.clip(res, 0.30, 1.0)


# ----------------------------------------------------------------------------- T-130: rough, not mown (tufts)
# The coordinator's reading of T-127's sheet at 47,250: less green, no seam, but still a smooth mown surface, where the
# 2023 onboard (980.3 s; also 889.6, 945.0, 1,047.6 s) shows rough tussock grass in straw and green clumps, rush, a
# brighter green strip in the first metre at the tarmac and peat between, from the white line to the fence. The
# fringe (scenery._moor_fringe: two broken ribbon rows and a tussock every 1.5 m within 2.4 m) leaves bare turf
# between its runs and nothing beyond 2.4 m. Here (config/course.yaml scenery.mountain_tufts): low tussock and rush
# tufts in bands from the edge, dense at the tarmac and thinning to the fence and a little beyond, mixed in height,
# tone and spacing (gathered by moorart.patch_keep, so they clump), tinted to the ground under them. Kind MoorCover
# (the moor plants' own: draw 400 m with a +-20 % scatter, LOD0 crossed cards to switch_m 60 m + the 40 m cell's
# radius, Full/High detail, no shadow, no collision): every tuft is LOD0, only `lod1_share` of them (the taller) has a
# single card at LOD1, so far off the ground pattern carries the rough look (the cost thins with distance).
# SEEN: the kinds, tones and where they stand (films above). ESTIMATED: every density, size, tone and share.
TUFTS = [None]           # scenery.mountain_tufts, set by configure_tufts() (build_track via configure) or by a test


def configure_tufts(cfg):
    st = ((cfg or {}).get("scenery") or {}).get("mountain_tufts")
    TUFTS[0] = dict(st) if isinstance(st, dict) and st.get("enabled", False) else None
    return TUFTS[0]


def _dense(d, step):
    """A polyline (N, 2) resampled every `step` m or finer (its own vertices kept)."""
    if len(d) < 2:
        return d
    seg = np.linalg.norm(np.diff(d, axis=0), axis=1)
    out = [d[:1]]
    for i, L in enumerate(seg):
        k = max(1, int(np.ceil(L / step)))
        t = (np.arange(1, k + 1) / k)[:, None]
        out.append(d[i] + (d[i + 1] - d[i]) * t)
    return np.concatenate(out)


def tufts(sc, lay, surface, P, col, sg, ok_st, above):
    """Place the tufts on one side (col 0 left / 1 right, sg +1 / -1) of a scenery build; ok_st: the stations whose side
    is open moor (scenery._moor_fringe's test: the film survey's open values, no pavement, mouth or junction).
    scenery.mouth is left out of ok_st here (it marks any mapped road or track within 9 m, 57 of 99 stations at 47,230-
    47,330 R, where the film shows a fence and rough verge): on_side_road keeps the tufts off the track itself.
    Returns the number placed. Nothing on the tarmac, not within fence_clear_m of a wire fence, wall, hedge or barrier,
    not under a cut slope's face; cards do not collide (veg_moor is a cut-out plant material)."""
    st = TUFTS[0]
    if st is None or not np.asarray(ok_st).any():
        return 0
    import moorart
    from scipy.spatial import cKDTree
    from styles import rng_for
    rng = rng_for(("mountain_tufts", int(col)))
    stn = sc.st
    step = float(np.median(np.diff(stn)))
    ks = np.flatnonzero(ok_st)
    logs = sc.__dict__.get("edge_log", [])
    clear = [np.asarray(e_[0], float).reshape(-1, 2) for e_ in logs
             if str(e_[3]) in ("fence_wire", "stone_wall", "wall", "hedge", "bank", "tape", "fence", "metal")
             or str(e_[3]).startswith(("wall_", "air_fence", "barrier", "board_", "fence_"))]
    clear = [_dense(c_, 0.15) for c_ in clear if len(c_)]           # the lines, not only their vertices
    ctree = cKDTree(np.concatenate(clear)) if clear else None
    feet = sc.__dict__.get("_slope_feet", [])
    ftree = cKDTree(np.concatenate(feet)) if feet else None
    foot_off = None
    if ftree is not None:                                                 # as scenery._moor_fringe: the slope feet's
        j_f, o_f, _ = surface.station_offset(ftree.data[:, 0], ftree.data[:, 1])   # distance past the road edge
        foot_off = np.abs(o_f) - sc.half[j_f]
    max_drop, max_rise = float(st.get("max_drop_m", 0.30)), float(st.get("max_rise_m", 0.6))
    pa = st.get("patches") or {}
    pa_args = (float(pa.get("share", 0.55)), float(pa.get("soft", 0.7)), tuple(pa.get("waves_m", [1.5, 9.0])))
    g_ = np.mgrid[0:300:0.5, 0:300:0.5].reshape(2, -1).T
    pa_mean = max(float(moorart.patch_keep(g_, *pa_args, seed=7).mean()), 0.05)
    h0, h1 = (float(v) for v in st.get("height_m", [0.10, 0.40]))
    r0, r1 = (float(v) for v in st.get("radius_m", [0.12, 0.32]))
    mix = st.get("mix") or {"tussock": 0.8, "rush": 0.2}
    looks = list(mix)
    lp = np.array([float(mix[k]) for k in looks])
    lp = lp / lp.sum()
    tones = np.asarray(st.get("tones", [[1.0, 1.0, 1.0]]), float)
    tp_far = np.asarray(st.get("tone_p", [1.0] * len(tones)), float)
    tp_near = np.asarray(st.get("tone_p_near", tp_far), float)
    near_m = float(st.get("near_m", 1.2))
    tshare = float(st.get("tint_share", 0.75))
    foot = float(st.get("foot", 0.75))
    l1 = float(st.get("lod1_share", 0.25))
    fclear = float(st.get("fence_clear_m", 0.4))
    kind = str(st.get("kind", "MoorCover"))
    origin = np.array(sc._origin_en)
    n_done = 0
    for a_, b_, m2 in st.get("bands", [[0.15, 1.2, 0.45], [1.2, 3.0, 0.75], [3.0, 5.5, 1.5], [5.5, 9.0, 5.0]]):
        n = int(rng.poisson(len(ks) * step * (b_ - a_) / float(m2) / pa_mean))
        if n <= 0:
            continue
        kq = rng.choice(ks, n)
        uo = rng.uniform(a_, b_, n)
        o = sc.half[kq] + uo
        fr = rng.uniform(0, step, n)
        x = sc.pe[kq] + sg * sc.le[kq] * o + sc.te[kq] * fr
        y = sc.pn[kq] + sg * sc.ln[kq] * o + sc.tn[kq] * fr
        w, _, _ = weights(x, y, {"stations": st.get("stations", [42700, 55950]), "fade_m": st.get("fade_m", 150.0),
                                 "reach_m": 1e6, "reach_fade_m": 1.0})
        good = rng.random(n) < w
        good &= rng.random(n) < moorart.patch_keep(np.c_[x, y] - origin, *pa_args, seed=7)
        j_, oo_, _ = surface.station_offset(x, y)
        good &= np.abs(oo_) - sc.half[j_] > 0.12                       # never on the carriageway
        z = surface(x, y)
        good &= (z > above) & ~sc.on_tarmac(surface, x, y, 0.1) & ~sc.on_side_road(x, y, 1.0)
        good &= sc.verge_strip_w()[kq, col] < uo + 0.1                   # not on a gravel verge strip
        if ctree is not None:
            good &= ctree.query(np.c_[x, y])[0] > fclear
        if ftree is not None:                                             # not on or above a cut slope's face
            d_f, jf = ftree.query(np.c_[x, y])
            good &= ~((d_f < 4.0) & (uo > foot_off[jf] - 0.2)) & (d_f > 0.6)
        ze = surface(sc.pe[kq] + sg * sc.le[kq] * sc.half[kq], sc.pn[kq] + sg * sc.ln[kq] * sc.half[kq])
        good &= (z - ze > -max_drop * uo - 0.1) & (z - ze < max_rise * uo + 0.1)   # not up a bank or down a drop
        q_ = np.flatnonzero(good)
        if not len(q_):
            continue
        tint = sc._moor_tint(np.c_[x[q_], y[q_]], verge=True, share=tshare)
        face = -np.c_[sc.te[kq[q_]], sc.tn[kq[q_]]]
        for t_, q in enumerate(q_):
            look = str(rng.choice(looks, p=lp))
            u = (uo[q] - a_) / max(b_ - a_, 1e-6)
            # lower near the tarmac and at the fence, the tallest in the 1-4 m band
            h = rng.uniform(h0, h1) * (0.75 if uo[q] < 0.6 else 1.0) * (1.15 if look == "rush" else 1.0)
            r = rng.uniform(r0, r1)
            p_ = tp_near if uo[q] < near_m else tp_far
            tone = tones[int(rng.choice(len(tones), p=p_ / p_.sum()))] * rng.uniform(0.94, 1.06)
            tn = np.clip(tint[t_] * tone, 0.0, 1.0)
            m0 = lay.mesh(kind, "veg_moor", x[q], y[q])
            m0.mark_near = True
            far = rng.random() < l1 * (0.6 + 0.8 * u) and h > 0.5 * (h0 + h1)
            m1 = lay.mesh(kind, "veg_moor", x[q], y[q], lod=1) if far else None
            moorart.clump(m0, m1, P, rng, look, x[q], y[q], float(z[q]), h, r, tn, foot=foot, facing=face[t_])
            n_done += 1
    return n_done


# ----------------------------------------------------------------------------- T-134: the long-grass band at the tarmac
# The coordinator's reading of T-130's sheet at 47,250 (and T-130's own): the verge reads rough, but as separate clumps
# on smooth turf, where the 2023 onboard (980.3 s; also 889.6, 945.0, 1,047.6 s) shows a continuous band of long green
# grass in the first 1-2 m at the tarmac and unbroken straw beyond. The fringe (scenery._moor_fringe) is a broken straw
# row (gap_share 0.45) and was blanked on long open stretches by scenery.mouth (any mapped track within 9 m). Here
# (config/course.yaml scenery.mountain_band): short pieces of the tiling long-grass strip (moorart.ribbon, fringe_green
# or fringe_straw: blades with seed heads), each 1.2-3.5 m long, slanting across the band of distances past the road
# edge, more of them at the edge, heights per piece and per card. The first pass drew six long rows at near-constant
# offsets with level tops and a dark foot line each; the coordinator's reading: terraces, level ridges along the road,
# where the film has one ragged sward. Broken only for gap_share of the length (each piece on its own pattern) and
# where the side is not open moor: the film survey's value, a pavement or junction row (no mouth: on_side_road keeps
# it off the track itself, as T-130's tufts), a side road, the tarmac, within clear_m of a wire fence, wall, hedge,
# bank or barrier line, a cut slope's face, a drop or a rise. Tinted to the ground under it x `tone` (green) or
# `tone_straw` (straw: more away from the edge and on some stretches). Kind MoorCover in its 40 m cells: every piece at
# LOD0 (to switch_m 60 m + the cell's radius), every far_every-th piece end to end at LOD1 (to draw_m): the band thins
# with distance. Never taller than max_h_m: the marker posts (about 1 m out, about 1 m tall, reflector at the top)
# stand above it. No shadow, no collision.
# SEEN: the band, its width, height and green (films above). ESTIMATED: every number.
BAND = [None]            # scenery.mountain_band, set by configure_band()


def configure_band(cfg):
    st = ((cfg or {}).get("scenery") or {}).get("mountain_band")
    BAND[0] = dict(st) if isinstance(st, dict) and st.get("enabled", False) else None
    return BAND[0]


def _wave(s_, w0, w1, seed_):
    r_ = np.random.default_rng(seed_)
    w_ = np.exp(r_.uniform(np.log(w0), np.log(w1), 4))
    return sum(np.sin(2 * np.pi * s_ / w_[q] + r_.uniform(0, 2 * np.pi)) for q in range(4)) / np.sqrt(2.0)


def _split(mask):
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    return np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)


def band(sc, lay, surface, P, col, sg, ok_st, above):
    """Draw the band on one side (col 0 left / 1 right, sg +1 / -1). ok_st: the stations whose side is open moor
    (as tufts()). Returns (quads at LOD0, quads at LOD1)."""
    st = BAND[0]
    if st is None or not np.asarray(ok_st).any():
        return 0, 0
    import moorart
    from scipy.spatial import cKDTree
    from scipy.stats import norm
    stn = sc.st
    step = float(np.median(np.diff(stn)))
    every = max(1, int(round(float(st.get("step_m", 1.0)) / step)))
    k = np.arange(0, len(stn), every)
    w, _, _ = weights(sc.pe[k], sc.pn[k], {"stations": st.get("stations", [42700, 55950]), "fade_m": 1.0,
                                           "reach_m": 1e6, "reach_fade_m": 1.0})
    base_ok = np.asarray(ok_st)[k] & (w > 0.5)
    if not base_ok.any():
        return 0, 0
    logs = sc.__dict__.get("edge_log", [])
    clear = [np.asarray(e_[0], float).reshape(-1, 2) for e_ in logs
             if str(e_[3]) in ("fence_wire", "stone_wall", "wall", "hedge", "bank", "tape", "fence", "metal")
             or str(e_[3]).startswith(("wall_", "air_fence", "barrier", "board_", "fence_"))]
    clear = [_dense(c_, 0.15) for c_ in clear if len(c_)]
    ctree = cKDTree(np.concatenate(clear)) if clear else None
    feet = sc.__dict__.get("_slope_feet", [])
    ftree = cKDTree(np.concatenate(feet)) if feet else None
    foot_off = None
    if ftree is not None:
        j_f, o_f, _ = surface.station_offset(ftree.data[:, 0], ftree.data[:, 1])
        foot_off = np.abs(o_f) - sc.half[j_f]
    kind = str(st.get("kind", "MoorCover"))
    tone = np.asarray(st.get("tone", [0.95, 1.04, 0.88]), float)
    tone_straw = np.asarray(st.get("tone_straw", [1.0, 0.98, 0.86]), float)
    tshare = float(st.get("tint_share", 0.85))
    foot = float(st.get("foot", 0.85))
    gap_q = norm.ppf(float(st.get("gap_share", 0.08)))
    clear_m = float(st.get("clear_m", 0.4))
    far_every = max(1, int(st.get("far_every", 4)))
    max_drop, max_rise = float(st.get("max_drop_m", 0.30)), float(st.get("max_rise_m", 0.6))
    max_h = float(st.get("max_h_m", 0.35))
    pc = st.get("pieces") or {}
    a_m, b_m = (float(v) for v in pc.get("m", [0.06, 1.95]))
    L0, L1 = (float(v) for v in pc.get("len_m", [1.2, 3.5]))
    slant = float(pc.get("slant", 0.35))
    h0, h1 = (float(v) for v in pc.get("height_m", [0.16, 0.35]))
    v_from = float(pc.get("v_from", 0.35))
    jit = float(pc.get("jitter_m", 0.06))
    sw = st.get("straw") or {}
    from styles import rng_for
    rng = rng_for(("mountain_band", int(col)))
    ds = step * every
    ks = np.flatnonzero(base_ok)
    n_p = int(rng.poisson(float(pc.get("per_m", 6.0)) * len(ks) * ds / (0.5 * (L0 + L1))))
    if n_p <= 0:
        return 0, 0
    # pieces: short runs of the strip, each starting at an open station, slanting across the band (ua -> ub), so no
    # row runs along the road; heights per piece and per sample, the strip green or straw
    start = rng.choice(ks, n_p)
    Lp = rng.uniform(L0, L1, n_p)
    ns = np.maximum(2, np.round(Lp / ds).astype(int) + 1)
    ua = a_m + (b_m - a_m) * rng.random(n_p) ** float(pc.get("edge_pow", 1.0))   # >1: more of them at the edge
    ub = np.clip(ua + rng.uniform(-slant, slant, n_p) * Lp, a_m, b_m)
    hp = rng.uniform(h0, h1, n_p)
    pid = np.repeat(np.arange(n_p), ns)
    t_ = np.concatenate([np.linspace(0.0, 1.0, q) for q in ns])
    kk = np.minimum(start[pid] + np.concatenate([np.arange(q) for q in ns]), len(k) - 1)
    ki = k[kk]
    uo = np.clip(ua[pid] + (ub - ua)[pid] * t_ + rng.normal(0, jit, len(pid)), 0.04, b_m + 0.1)
    o = sc.half[ki] + uo
    x = sc.pe[ki] + sg * sc.le[ki] * o
    y = sc.pn[ki] + sg * sc.ln[ki] * o
    z = surface(x, y)
    ze = surface(sc.pe[ki] + sg * sc.le[ki] * sc.half[ki], sc.pn[ki] + sg * sc.ln[ki] * sc.half[ki])
    good = base_ok[kk] & (z > above)
    j_, oo_, _ = surface.station_offset(x, y)
    good &= np.abs(oo_) - sc.half[j_] > 0.04                      # past the road's edge, never on the carriageway
    good &= ~sc.on_tarmac(surface, x, y, 0.05) & ~sc.on_side_road(x, y, 1.0)
    good &= sc.verge_strip_w()[ki, col] < uo + 0.05                # not on a gravel verge strip
    good &= (z - ze > -max_drop * uo - 0.05) & (z - ze < max_rise * uo + 0.1)
    if ctree is not None:
        good &= ctree.query(np.c_[x, y])[0] > clear_m
    if ftree is not None:
        d_f, jf = ftree.query(np.c_[x, y])
        good &= ~((d_f < 4.0) & (uo > foot_off[jf] + 0.1))
    sd0 = 7919 * (col + 1) + 104729 * 11
    if float(st.get("gap_share", 0.0)) > 0:                        # short dips, each piece on its own pattern
        good &= _wave(stn[ki] + 37.0 * (pid % 11), 2.0, 7.0, sd0 + 2) > gap_q
    hh = np.minimum(hp[pid] * rng.uniform(0.8, 1.15, len(pid)), max_h)
    # straw through it: more of it away from the edge and on some stretches (2023 film 47,250 L: mostly straw-olive,
    # green near the edge); per piece
    um = 0.5 * (ua + ub)
    ps = float(sw.get("near", 0.15)) + (float(sw.get("far", 0.6)) - float(sw.get("near", 0.15))) * \
        np.clip((um - a_m) / max(b_m - a_m, 1e-6), 0, 1) + \
        float(sw.get("amp", 0.25)) * np.clip(_wave(stn[k[start]], *[float(v) for v in sw.get("waves_m", [25.0, 120.0])], sd0 + 5) / 1.5, -1, 1)
    straw = rng.random(n_p) < ps
    toward = -sg * np.c_[sc.le[ki], sc.ln[ki]]
    tint = sc._moor_tint(np.c_[x, y], verge=True, share=tshare)
    tint = np.clip(tint * np.where(straw[pid][:, None], tone_straw, tone), 0.0, 1.0)
    lean = float(st.get("lean_m", 0.06))
    bounds = np.r_[0, np.cumsum(ns)]
    n0 = n1 = 0
    for q in range(n_p):
        sl = np.arange(bounds[q], bounds[q + 1])
        strip = "fringe_straw" if straw[q] else "fringe_green"
        uu = float(rng.uniform(0, 8))
        for run in _split(good[sl]):
            if len(run) < 2:
                continue
            r_ = sl[run]
            mid = r_[len(r_) // 2]
            m0 = lay.mesh(kind, "veg_moor", x[mid], y[mid])
            was = getattr(m0, "mark_near", False)
            m0.mark_near = True
            moorart.ribbon(m0, P, np.c_[x[r_], y[r_]], z[r_], hh[r_], toward[r_], strip,
                           [tuple(t_ * foot) for t_ in tint[r_]], [tuple(t_) for t_ in tint[r_]],
                           lean_m=lean, u_start=uu, v_from=v_from)
            m0.mark_near = was
            n0 += len(r_) - 1
            if q % far_every == 0:                                 # the far level: a share of the pieces, end to end
                f_ = r_[[0, -1]]
                m1 = lay.mesh(kind, "veg_moor", x[mid], y[mid], lod=1)
                moorart.ribbon(m1, P, np.c_[x[f_], y[f_]], z[f_], hh[f_], toward[f_], strip,
                               [tuple(t_ * foot) for t_ in tint[f_]], [tuple(t_) for t_ in tint[f_]],
                               lean_m=lean, u_start=uu, v_from=v_from)
                n1 += 1
    return n0, n1
