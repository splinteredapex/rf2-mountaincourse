"""Tree form v2 (15 Dec 2026): crown drawings from a branch skeleton, per-corner crown shading, switches."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import leafart  # noqa: E402
import trees  # noqa: E402
import textures  # noqa: E402


def _draw(name, v2, n=128):
    old = leafart.FORM_V2[0]
    leafart.FORM_V2[0] = v2
    try:
        return trees.crown_texture(name, np.random.default_rng(5), n=n)
    finally:
        leafart.FORM_V2[0] = old


def test_v2_crowns_have_sky_and_a_dark_underside():
    for name in ("oak", "ash", "beech", "hawthorn", "pine"):
        rgb, cov = _draw(name, True)
        share = float((cov > 0.5).mean())
        assert 0.15 < share < 0.85, (name, share)
        n = cov.shape[0]
        lum = rgb.mean(-1)
        leaf = cov > 0.5
        up = lum[: n // 2][leaf[: n // 2]]
        lo = lum[n // 2:][leaf[n // 2:]]
        if name != "pine" and len(up) and len(lo):
            assert up.mean() > lo.mean(), name           # lit top, shaded underside


def test_switch_off_is_the_old_drawing():
    a = _draw("oak", False)
    b = _draw("oak", True)
    assert not np.allclose(a[1], b[1])


def test_card_shade_per_corner():
    class M:
        def __init__(self):
            self.tints = []

        def face(self, pts, normal=None, uv=None, tint=None, vn=None):
            self.tints.append(tint)
    far, near = M(), M()
    P = lambda e, n, z: np.array([e, n, z])  # noqa: E731
    nr = {"rng": np.random.default_rng(1), "shade": (0.6, 1.0), "cl_shade": (0.5, 1.0), "hue_card": 0.0}
    trees.crown_cards(far, near, P, np.random.default_rng(2), "oak", 0, 0, 0, 10, 4, 3, 10, clusters=4, near=nr)
    t = far.tints[0]
    assert len(t) == 4 and t[0][1] == 0.6 and t[2][1] == 1.0
    assert all(len(x) == 4 for x in near.tints)


def test_leaf_atlases_keep_vertex_colour():
    cfg = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    ignored = textures.vertex_colour_ignored(cfg)
    assert "veg_crowns" not in ignored and "veg_clusters" not in ignored
