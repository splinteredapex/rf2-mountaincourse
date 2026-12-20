"""Vertex-colour variation for large surfaces, so no stretch looks like the last one.

A smooth world-space field (a few hundred metres to a few kilometres across) darkens and shifts the
hue of ground, road and walls slightly; on top of the textures' own 2 m grain and 32-512 m drift it
means no two places on the lap get the same combination. Amounts per material are `vcol` in
config/materials.yaml (0 = white = off). Written as OBJ "v x y z r g b"; windows/export_gmt.py copies
it into the GMT's per-vertex diffuse colour. Mean about 0.9 so values never need to exceed 1.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
_rng = np.random.default_rng(20261207)
_DIRS = _rng.normal(size=(24, 2))
_DIRS /= np.linalg.norm(_DIRS, axis=1, keepdims=True)
_WAVE = np.exp(_rng.uniform(np.log(120.0), np.log(2500.0), 24))     # wavelengths, metres
_PHASE = _rng.uniform(0, 2 * np.pi, (24, 3))


@lru_cache(maxsize=1)
def amounts():
    p = ROOT / "config/materials.yaml"
    if not p.exists():
        return {}
    cfg = yaml.safe_load(p.read_text())
    import texbudget                       # settings.white_paint: wall_white without its drift (mean 0.9) while on
    texbudget.apply_white(cfg)
    return {k: float(v.get("vcol", 0.0)) for k, v in cfg.get("materials", {}).items() if isinstance(v, dict)}


# Moor patches (12 Dec, look pass): the open Mountain is not one green. The 2023 onboard (43.0-54.6 km) shows pale
# straw-olive moor grass, darker brown-olive heather in drifts tens of metres across, and greener flushes of rush
# and young bracken. A material with `moor_patches` in config/materials.yaml gets that pattern as vertex colour:
# two smooth world-space fields (wavelengths 28-160 m and 18-70 m), thresholded softly into heather and flush.
# The same fields place the heather and grass cards (scenery._moor_cover), so a dark drift has heather standing in it.
_mrng = np.random.default_rng(20261212)
_MD = _mrng.normal(size=(2, 14, 2))
_MD /= np.linalg.norm(_MD, axis=2, keepdims=True)
_MW = np.stack([np.exp(_mrng.uniform(np.log(28.0), np.log(160.0), 14)), np.exp(_mrng.uniform(np.log(18.0), np.log(70.0), 14))])
_MP = _mrng.uniform(0, 2 * np.pi, (2, 14))


@lru_cache(maxsize=1)
def moor_settings():
    p = ROOT / "config/materials.yaml"
    if not p.exists():
        return {}
    import texbudget                 # texture_budget items (moor_value sets materials.<m>.moor_value)
    cfg = texbudget.apply(yaml.safe_load(p.read_text()))
    # moor_value (14 Dec, review-v0.28.0 finding 2): the material's whole moor vertex colour x this (1 = as 0.28.0). A key
    # of the material itself, not of moor_patches: moor_bank and moor_verge share scrub's moor_patches dict (YAML <<).
    return {k: {**v["moor_patches"], "value": float(v.get("moor_value", 1.0))}
            for k, v in cfg.get("materials", {}).items() if isinstance(v, dict) and v.get("moor_patches")}


def moor_fields(xy):
    """(N,2) world metres -> (heather, flush) fields, each about unit standard deviation."""
    xy = np.asarray(xy, float).reshape(-1, 2)
    out = []
    for q in range(2):
        ph = xy @ _MD[q].T / _MW[q] * 2 * np.pi + _MP[q]
        out.append(np.sin(ph).sum(1) / np.sqrt(7.0))
    return out[0], out[1]


def moor_mix(xy, st):
    """Share of heather and of flush (0..1 each) at each point, for settings st (shares, edge softness)."""
    h, f = moor_fields(xy)
    soft = float(st.get("soft", 0.25))
    from scipy.stats import norm
    th, tf = norm.ppf(1 - float(st.get("heather", 0.35))), norm.ppf(1 - float(st.get("flush", 0.12)))
    wh = np.clip((h - th) / soft + 0.5, 0, 1)
    wf = np.clip((f - tf) / soft + 0.5, 0, 1) * (1 - wh)
    return wh, wf


def colours(material, xy):
    """(N,2) world metres -> (N,3) colours in 0..1, or None when the material has no variation."""
    import moor_verge                      # T-134: moor_verge_mtn (the Mountain verge's own maps) is coloured as moor_verge
    named, material = material, moor_verge.ALIAS.get(material, material)
    a = amounts().get(material, 0.0)
    if a <= 0 or not len(xy):
        return None
    xy = np.asarray(xy, float)
    st = moor_settings().get(material)
    if st:
        c = _field(a, xy)
        wh, wf = moor_mix(xy, st)
        grass, heather, flush = (np.asarray(st[k], float) for k in ("grass_rgb", "heather_rgb", "flush_rgb"))
        import moortint                    # T-029: the measured pattern takes over from the made-up drifts away from the road
        mt = moortint.tint(material, xy)
        if mt is not None:
            pf = float(moortint.settings().get("procedural_far", 1.0))
            if pf != 1.0:
                import fieldtint
                k_ = 1 - (1 - pf) * moortint.weight(*(xy + np.array(fieldtint.ORIGIN[0])).T)
                wh, wf = wh * k_, wf * k_
        mul = grass + (heather - grass) * wh[:, None] + (flush - grass) * wf[:, None]
        out = c / 0.9 * mul
        k = float(st.get("tone", 1.0))
        if k != 1.0:
            # tone: the patches' and drifts' brightness range x k about the material's mean brightness, each patch's
            # hue and saturation kept (v16x, review-v16w 2: the moor's luma spread was twice the film's)
            lm = _tone_mean(material, a, st)
            lum = np.maximum(out @ _LUM, 1e-6)
            out = out * ((lm + k * (lum - lm)) / lum)[:, None]
        v_ = float(st.get("value", 1.0))
        if v_ != 1.0:
            out = out * v_                 # moor_value: the whole ground's brightness, hue kept
        import rough_verges                # scenery.rough_verges_survey.lush: the rough stretches' ground greener
        zt = rough_verges.zone_tint(material, xy)
        if zt is not None:
            out = out * zt
        if mt is not None:
            out = out * mt
        ft = moortint.film_tone(material, xy)  # T-029: the moor ground's hue set against the film (T-052: less near the road)
        if ft is not None:
            out = out * ft
        import moor_verge                  # T-127: the Mountain's verge and near moor in the film's straw (scenery.mountain_verges)
        out = moor_verge.apply(named, xy, out)
        return np.clip(out, 0.30, 1.0)
    out = _field(a, xy)
    import fieldtint                                   # field by field colour (capture review 0.19.2 WP7)
    if material in (fieldtint.settings().get("materials") or ()):
        m = fieldtint.tint(xy)
        if m is not None:
            out = np.clip(out * m, 0.30, 1.0)
    return out


_LUM = np.array([0.2126, 0.7152, 0.0722])
_TONE_MEAN: dict = {}


def _tone_mean(material, a, st):
    """Mean brightness of a moor material's vertex colour before `tone`, over a fixed 2 km square (cached)."""
    if material not in _TONE_MEAN:
        g = np.mgrid[0:2000:4.0, 0:2000:4.0].reshape(2, -1).T
        wh, wf = moor_mix(g, st)
        grass, heather, flush = (np.asarray(st[k], float) for k in ("grass_rgb", "heather_rgb", "flush_rgb"))
        mul = grass + (heather - grass) * wh[:, None] + (flush - grass) * wf[:, None]
        _TONE_MEAN[material] = float(((_field(a, g) / 0.9 * mul) @ _LUM).mean())
    return _TONE_MEAN[material]


def _field(a, xy):
    ph = xy @ _DIRS.T / _WAVE * 2 * np.pi                    # (N, 24)
    f = np.stack([np.sin(ph + _PHASE[:, k]).sum(1) for k in range(3)], 1) / np.sqrt(12)   # ~unit std
    lum = f[:, 0]
    hue = f[:, 1] * 0.35
    c = 0.9 + a * np.c_[lum + hue, lum, lum - hue] * 0.5
    return np.clip(c, 0.55, 1.0)


# ----------------------------------------------------------------------------- contact darkening, object side (item 4)
# Capability audit item 4 (13 Dec): walls, hedges, banks and houses stood ON the ground, lit to the foot. Their own
# vertex colour now darkens toward the foot: `foot` at and below `low_m` above the ground, back to white by `fade_m`,
# on a smoothstep. Rings of vertices are cut into each face at the heights in `rings` so the fade sits low on a tall
# face instead of running its whole height. ESTIMATED strengths (the audit's 0.65 foot, 0.75 on houses).

def contact_factor(hz, foot, fade_m, low_m=0.1):
    """Height above the ground (n,) -> factor (n,): foot below low_m, 1 at fade_m and above."""
    t = np.clip((np.asarray(hz, float) - low_m) / max(fade_m - low_m, 1e-6), 0.0, 1.0)
    return foot + (1.0 - foot) * t * t * (3 - 2 * t)


def split_faces(mesh, hz, levels, eps=0.03):
    """Cut every face of `mesh` (pipeline/scenery.Mesh: unshared corners) that crosses one of `levels` of the per-vertex
    scalar `hz` (height above ground) into the parts below and above, interpolating position, UV, tint and given normals.
    Faces that cross nothing keep their vertices. Returns the new hz (n,); the mesh is changed in place."""
    hz = np.asarray(hz, float)
    if not mesh.f or not levels:
        return hz
    V = np.asarray(mesh.v, float)
    T = np.asarray(mesh.vt, float)
    C = np.asarray(mesh.vc, float)
    G = mesh.vn_given
    out_v, out_t, out_c, out_h, out_f, out_g = [V], [T], [C], [hz], [], {}
    nxt = len(V)
    keep_f = []
    tris = 0
    for face in mesh.f:
        hf = hz[face]
        lo, hi = hf.min(), hf.max()
        if not any(lo < L - eps and hi > L + eps for L in levels):
            keep_f.append(face)
            tris += len(face) - 2
            continue
        recs = [(V[i], T[i], C[i], G.get(i), hz[i]) for i in face]
        polys = [recs]
        for L in levels:
            nxt_polys = []
            for poly in polys:
                hs = [r[4] for r in poly]
                if not (min(hs) < L - eps and max(hs) > L + eps):
                    nxt_polys.append(poly)
                    continue
                below, above = [], []
                for a in range(len(poly)):
                    p, q = poly[a], poly[(a + 1) % len(poly)]
                    (below if p[4] <= L else above).append(p)
                    if (p[4] - L) * (q[4] - L) < 0:
                        t = (L - p[4]) / (q[4] - p[4])
                        gn = None
                        if p[3] is not None and q[3] is not None:
                            gn = np.asarray(p[3]) * (1 - t) + np.asarray(q[3]) * t
                            gn = gn / max(np.linalg.norm(gn), 1e-9)
                        r = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t, gn, L)
                        below.append(r)
                        above.append(r)
                for part in (below, above):
                    if len(part) >= 3:
                        nxt_polys.append(part)
            polys = nxt_polys
        for poly in polys:
            idx = list(range(nxt, nxt + len(poly)))
            for k_, r in zip(idx, poly):
                if r[3] is not None:
                    out_g[k_] = r[3]
            out_v.append(np.array([r[0] for r in poly]))
            out_t.append(np.array([r[1] for r in poly]))
            out_c.append(np.array([r[2] for r in poly]))
            out_h.append(np.array([r[4] for r in poly]))
            out_f.append(idx)
            nxt += len(poly)
            tris += len(poly) - 2
    if not out_f:
        return hz
    V2, T2, C2, H2 = (np.concatenate(a) for a in (out_v, out_t, out_c, out_h))
    faces = keep_f + out_f
    used = np.zeros(len(V2), bool)
    for f_ in faces:
        used[f_] = True
    remap = np.cumsum(used) - 1
    mesh.v = [tuple(p) for p in V2[used]]
    mesh.vt = [tuple(p) for p in T2[used]]
    mesh.vc = [tuple(p) for p in C2[used]]
    mesh.f = [[int(remap[i]) for i in f_] for f_ in faces]
    g2 = {**{i: n for i, n in G.items() if i < len(V)}, **out_g}
    mesh.vn_given = {int(remap[i]): n for i, n in g2.items() if used[i]}
    mesh.tris = tris
    return H2[used]
