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
    cfg = yaml.safe_load(p.read_text())
    return {k: v["moor_patches"] for k, v in cfg.get("materials", {}).items() if isinstance(v, dict) and v.get("moor_patches")}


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
    a = amounts().get(material, 0.0)
    if a <= 0 or not len(xy):
        return None
    xy = np.asarray(xy, float)
    st = moor_settings().get(material)
    if st:
        c = _field(a, xy)
        wh, wf = moor_mix(xy, st)
        grass, heather, flush = (np.asarray(st[k], float) for k in ("grass_rgb", "heather_rgb", "flush_rgb"))
        mul = grass + (heather - grass) * wh[:, None] + (flush - grass) * wf[:, None]
        return np.clip(c / 0.9 * mul, 0.30, 1.0)
    return _field(a, xy)


def _field(a, xy):
    ph = xy @ _DIRS.T / _WAVE * 2 * np.pi                    # (N, 24)
    f = np.stack([np.sin(ph + _PHASE[:, k]).sum(1) for k in range(3)], 1) / np.sqrt(12)   # ~unit std
    lum = f[:, 0]
    hue = f[:, 1] * 0.35
    c = 0.9 + a * np.c_[lum + hue, lum, lum - hue] * 0.5
    return np.clip(c, 0.55, 1.0)
