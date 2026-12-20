"""T-140 (20 Dec 2026, edge lane): hedge bodies, the large flat planes left below the crown.

Chris after his drive of 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road"; the QA's most
repeated fault (12 of 60 stations, docs/reviews/qa-lap-v0.40.21.md). T-133 rounded the crowns; what was left (MEASURED on
section builds of lap 0.40.23's code, renders with the sprays hidden and --faceted, docs/hedges.md "T-140"):

  - the shaped body (hedge_bushes._draw_shaped) is four rows of points 1 m apart along the hedge (bulge, shoulder, top
    edge, ridge) over a foot every 2 m: the foot-to-bulge band is one plane 2 m wide and 0.45 of the height tall (1.6 m
    on a 3.5 m hedge), and every other band a smooth 1 m strip. The bush shapes and relief move the light over these
    planes only at their corners, so from 10-40 m a tall hedge reads as smooth slabs with soft lit and dark flanks
    (10,640 L, 19,010 L, 33,300 R);
  - each bush's crown is a flat, sky-lit lid with a vertical notch at either side (dome_arc and the notch along the same
    curve), so the outline reads as a row of boxes (10,640 L);
  - the two ends of a hedge are drawn full width and full height to the last point, closed by one flat quad: a box end
    1-2 m wide and as tall as the hedge (56,300 L's hedge). At 19,010 L the box was a clipped hedge's cut end (2023 row
    19,028-19,133 L "tall clipped hedge", closed by scenery._wall's flat quad) standing 1.1 m above the bushes before it,
    where both films show one ragged hedge under ash trees (fixes);
  - clipped hedges (draw_rows without the skyline) are four straight quads a 2 m segment: ruler-flat faces and tops.
Not changed here: the crowns' flat lids (10,640 L with the sprays hidden; the sprays cover most of them).

What this does, each part with its own switch (scenery.hedge_bodies_t140; false = as lap 0.40.23):

  lumps       every point of the bulge, shoulder and top-edge rows is drawn IN toward the hedge's middle by
              a smooth 3-D noise of its position at leaf-mass scales (scale_m, two octaves), up to amp of the hedge's
              height (amp_m bounds), never past clear_m of the ridge's plan line; the top edge and the ridge rise and
              fall by v_amp (the top edge always under the ridge). Every point stays the old point drawn in (the outline
              the collision is built from does not grow). The shading normals take the displaced surface's own turn
              (geo_k) and the vertex colour darkens with the depth (ao: shadow pockets, deepest pockets darkest), so the
              face is lit as masses 0.5-1.5 m across with dark holes between, not as planes.
  ends        over the last end_m of a hedge its face is drawn in toward the middle (in_k of the room to the ridge) and
              its shoulder, top edge and ridge lowered (drop of the height), eased: a hedge ends in a rounded, lower
              bush, not a box. Every hedge end (shaped, and the clipped and plain ones scenery._wall closes) is closed
              by a low dome of four faces round a point bulged cap_bulge of the end's height along the hedge and
              lowered cap_drop of it, lit round (+2 triangles an end), not one flat quad.
  fixes       survey_edge_fixes-form entries where the films show a hedge otherwise than the survey row (after T-136's).
  clipped     a clipped hedge (draw_rows, no skyline): its bulge, shoulder and top-edge points drawn in by a smooth
              noise of amp_m (up to about 0.1 m) and its top edge wandering by v_amp_m: a clean top, not a ruler-straight
              one; the face lit by the displaced surface, its pockets a little darker (ao). No triangle.
Tried and dropped (renders at 10,640 L): a low row up the foot-to-bulge band (the fan from the 2 m foot to it creased
the lower face into slanted rock-like facets), and lumps at 1.4/0.6 m with geo_k 1.0 (dark angular pockets).
SEEN: the films at the stations in docs/hedges.md "T-140". ESTIMATED: every amplitude, scale and share here.
"""
from __future__ import annotations

import numpy as np

import hedge_forms

DEFAULTS = {
    "lumps": {"enabled": True, "scale_m": [1.4, 0.6], "weights": [0.65, 0.35], "amp": 0.09, "amp_m": [0.12, 0.32],
              "rows": {"B": 1.0, "S": 1.0, "T": 0.7}, "bias": 0.15, "pow": 1.2, "v_amp": 0.05,
              "v_amp_m": [0.06, 0.18], "clear_m": 0.15, "geo_k": 1.0, "ao": 0.45, "seed": 140},
    "ends": {"enabled": True, "end_m": 1.8, "in_k": 0.55, "drop": 0.3, "cap_bulge": 0.2, "cap_drop": 0.15},
    "fixes": {"enabled": False, "entries": []},
    "clipped": {"enabled": True, "scale_m": [2.2, 0.9], "weights": [0.7, 0.3], "amp_m": 0.06, "v_amp_m": 0.05,
                "geo_k": 0.6, "ao": 0.25, "seed": 141},
}


def part(c, name):
    """scenery.hedge_bodies_t140.<name> over DEFAULTS, or None when the block or the part is off (missing = off)."""
    v = (c or {}).get("hedge_bodies_t140")
    if not isinstance(v, dict) or not v.get("enabled", False):
        return None
    p = v.get(name)
    if p is None or p is False:
        return None
    p = {**DEFAULTS[name], **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


CFG = [None]            # the scenery config, set by configure() at the start of every build (as hedge_forms)


def configure(c):
    CFG[0] = c
    return c


def cpart(name):
    return part(CFG[0], name)


def _noise(P, scales, weights, seed):
    """Smooth 3-D value noise at points P (m x 3), octaves at scales (m) with weights, about -1..1."""
    P = np.asarray(P, float)
    out = np.zeros(len(P))
    for j, (s, w) in enumerate(zip(scales, weights)):
        out += float(w) * hedge_forms.value_noise(P, float(s), int(seed) + 31 * j)
    return out / max(sum(float(w) for w in weights), 1e-9) * 1.6      # value noise sums sit within about +-0.6


def lump_depth(P, h, p):
    """lumps: how far (m) each point P is drawn in, for a hedge h metres tall there: 0 on the masses, up to the amplitude
    in the pockets between them (a share bias of the face is never drawn in at all)."""
    n = _noise(P, p["scale_m"], p["weights"], p["seed"])
    amp = np.clip(float(p["amp"]) * np.asarray(h, float), *(float(v) for v in p["amp_m"]))
    u = np.clip((0.5 - 0.5 * n - float(p["bias"])) / max(1.0 - float(p["bias"]), 1e-6), 0.0, 1.0)
    return amp * u ** float(p["pow"]), amp


def lump_rise(P, h, p):
    """lumps: the top edge's and ridge's rise and fall (m) at P."""
    n = _noise(np.asarray(P, float) + 17.3, p["scale_m"], p["weights"], int(p["seed"]) + 7)
    amp = np.clip(float(p["v_amp"]) * np.asarray(h, float), *(float(v) for v in p["v_amp_m"]))
    return amp * np.clip(n, -1.0, 1.0)


def end_pull(fs, length, p):
    """ends: 0 in the hedge's run .. 1 at either end, eased over end_m."""
    u = np.clip(np.minimum(np.asarray(fs, float), float(length) - np.asarray(fs, float)) / max(float(p["end_m"]), 1e-6), 0.0, 1.0)
    e = u * u * (3 - 2 * u)
    return 1.0 - e


def edge_fixes(c):
    """fixes: survey_edge_fixes-form entries (after T-136's; later claims win), [] when off: hedges the films show
    otherwise than the survey row that drew them (a box at a run's end, a flat clipped slab)."""
    p = part(c, "fixes")
    return [dict(f) for f in (p.get("entries") or [])] if p else []


def clipped_wander(R, p):
    """clipped: (depth in, m; rise, m; pocket share 0..1) at the points R (m x 3) of a clipped hedge's face rows: a smooth
    noise of the point's position at scale_m, depth 0..amp_m (never out), rise -v_amp_m..v_amp_m."""
    R = np.asarray(R, float)
    n = _noise(R, p["scale_m"], p["weights"], p["seed"])
    u = np.clip(0.5 - 0.5 * n, 0.0, 1.0)
    r = _noise(R + 11.7, p["scale_m"], p["weights"], int(p["seed"]) + 5)
    return float(p["amp_m"]) * u, float(p["v_amp_m"]) * np.clip(r, -1.0, 1.0), u


def end_dome(F, T, C, G, tk, p):
    """ends: the apex of the dome closing a hedge's end: the middle of its end quad (foot F, top edge T, ridge C, far
    foot G) pushed out along the hedge (tk, unit, pointing away from the hedge) by cap_bulge of the end's height and
    lowered by cap_drop of it."""
    F, T, C, G = (np.asarray(x, float) for x in (F, T, C, G))
    mid = 0.25 * (F + T + C + G)
    h = max(float(max(T[2], C[2]) - min(F[2], G[2])), 0.1)
    tk = np.asarray(tk, float)
    tk = tk / max(float(np.linalg.norm(tk)), 1e-9)
    return mid + tk * float(p.get("cap_bulge", 0.35)) * h - np.array([0.0, 0.0, float(p.get("cap_drop", 0.15)) * h])


def dome_uv(pts, tk, z0, scale=1.0):
    """ends: texture coordinates in metres (times scale) for points of the end dome: across the end and up from z0."""
    tk = np.asarray(tk, float)
    side = np.cross(tk, [0.0, 0.0, 1.0])
    side = side / max(float(np.linalg.norm(side)), 1e-9)
    return [(float(np.dot(np.asarray(x, float), side)) * scale, (float(np.asarray(x, float)[2]) - z0 + 0.2) * scale)
            for x in pts]


def dome_normal(x, Q, tk):
    """ends: the shading normal of a rim point x of the end dome (apex Q): from the dome's axis outward, half along
    the hedge (tk), with some sky."""
    x, Q, tk = (np.asarray(v, float) for v in (x, Q, tk))
    r = x - Q
    r = r - tk * float(np.dot(r, tk)) / max(float(np.dot(tk, tk)), 1e-9)
    r = r / max(float(np.linalg.norm(r)), 1e-9)
    v = 0.6 * r + 0.6 * tk / max(float(np.linalg.norm(tk)), 1e-9) + np.array([0.0, 0.0, 0.25])
    return v / max(float(np.linalg.norm(v)), 1e-9)


def surf_normals(R, sec):
    """The surface's own normal at each point of a row R (m x 3) along the hedge, its section direction sec (m x 3),
    turned to the road side of `out` later by the caller."""
    t = np.gradient(np.asarray(R, float), axis=0) if len(R) > 1 else np.tile([1.0, 0, 0], (len(R), 1))
    g = np.cross(t, np.asarray(sec, float))
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def turn_normals(N, R0, R1, sec0, sec1, out3, k):
    """N (m x 3) shading normals of a row moved from R0 to R1: each turned by k x the change of the surface's own normal
    (so the moved surface is lit as it now stands), toward out3's side."""
    g0, g1 = surf_normals(R0, sec0), surf_normals(R1, sec1)
    s0 = np.sign(np.einsum("ij,ij->i", g0, out3) + 1e-9)[:, None]
    s1 = np.sign(np.einsum("ij,ij->i", g1, out3) + 1e-9)[:, None]
    N2 = np.asarray(N, float) + float(k) * (g1 * s1 - g0 * s0)
    return N2 / np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-9)
