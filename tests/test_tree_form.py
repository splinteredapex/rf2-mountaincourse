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


def _draw_fix(name, fix, n=256, cluster=False):
    old = dict(leafart.V2_FIX), leafart.FORM_V2[0], leafart.OPEN[0]
    leafart.V2_FIX.update({k: fix for k in leafart.V2_FIX})
    leafart.FORM_V2[0] = True
    leafart.OPEN[0] = False                     # T-074 crown_open off: another test's leaf_settings may have left it on
    try:
        rng = np.random.default_rng(5)
        return trees.cluster_texture(name, rng, n=n) if cluster else trees.crown_texture(name, rng, n=n)
    finally:
        leafart.V2_FIX.clear()
        leafart.V2_FIX.update(old[0])
        leafart.FORM_V2[0] = old[1]
        leafart.OPEN[0] = old[2]


def test_v2_fix_blossom_is_shaded_with_the_crown():
    # review-v0.32.0 4: 0.32.0 stamped full-white blossom squares after the crown shade (Crosby 7,280 L)
    for name, cluster in (("elder", False), ("horse_chestnut", False), ("elder", True)):
        for fix in (False, True):
            rgb, cov = _draw_fix(name, fix, cluster=cluster)
            n = cov.shape[0]
            low = (cov[n // 2:] > 0.5)
            pale = (rgb[n // 2:].min(-1) > 0.55) & low          # near-white texels in the crown's lower half
            if fix:
                assert pale.mean() < 0.0005, (name, cluster, pale.mean())
            else:
                assert pale.mean() > 0.0005, (name, cluster, pale.mean())


def test_v2_fix_no_painted_stem_below_the_crown():
    # review-v0.32.0 4: the stem painted to the fork read as a flat tan box beside the 3D trunk (7,300 L)
    for name in ("oak", "sycamore", "ash", "birch"):
        for fix in (False, True):
            rgb, cov = _draw_fix(name, fix)
            n = cov.shape[0]
            foot = cov[int(n * 0.97):, int(n * 0.35):int(n * 0.65)] > 0.5   # the card's foot, where only stem stands
            assert (foot.mean() < 0.1) if fix else (foot.mean() > 0.15), (name, fix, foot.mean())   # leaves may reach it


def test_v2_fix_trunk_reaches_the_fork():
    # the 3D trunk height (trees.fork_share) is at or above every fork the drawings can put on the card
    for name in ("oak", "ash", "birch", "horse_chestnut", "hawthorn", "elder", "beech"):
        f = leafart.FORM[name]["fork"] * 1.2
        assert trees.fork_share(name, first_only=True) >= 0.04 + 0.92 * f - 1e-9
        if (name, 1) in trees.CROWN_CELL:
            assert trees.fork_share(name) >= 1 - (0.04 + 2 * 0.46 * 0.84) + 2 * 0.46 * 0.94 * f - 1e-9
    assert trees.fork_share("pine") is None and trees.fork_share("spruce") is None


def test_v2_fix_switches_are_on_and_paired():
    mats = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    course = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    fix = mats["settings"]["tree_form_v2_fix"]
    assert set(fix) == set(leafart.V2_FIX) and all(fix.values())
    nt = course["scenery"]["near_trees"]
    assert nt["form_v2"]["trunk_to_fork"] == fix["stem"]       # the stem comes off the card only with the trunk raised
