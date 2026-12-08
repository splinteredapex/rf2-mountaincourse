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


def colours(material, xy):
    """(N,2) world metres -> (N,3) colours in 0..1, or None when the material has no variation."""
    a = amounts().get(material, 0.0)
    if a <= 0 or not len(xy):
        return None
    xy = np.asarray(xy, float)
    ph = xy @ _DIRS.T / _WAVE * 2 * np.pi                    # (N, 24)
    f = np.stack([np.sin(ph + _PHASE[:, k]).sum(1) for k in range(3)], 1) / np.sqrt(12)   # ~unit std
    lum = f[:, 0]
    hue = f[:, 1] * 0.35
    c = 0.9 + a * np.c_[lum + hue, lum, lum - hue] * 0.5
    return np.clip(c, 0.55, 1.0)
