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
    return SETTINGS[0]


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
    res = out + w[:, None] * (new - out)
    return np.clip(res, 0.30, 1.0)
