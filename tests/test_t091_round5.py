"""T-091 round 5 (20 Dec 2026): the sprays toned as the face, the hedge's foot on the set-back bank, clipped hedges in
their own material, the Conker Fields' bank tone (scenery.hedges_r5; pipeline/hedges_r5.py; docs/hedges.md "Round 5")."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import hedges_r4  # noqa: E402
import hedges_r5  # noqa: E402
import normals  # noqa: E402
import texbudget  # noqa: E402

PARTS = ("spray_tone", "foot_on_bank", "clipped_material", "conker_tone")


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def test_parts_off_unless_asked():
    assert hedges_r5.settings({}) is None
    assert hedges_r5.settings({"hedges_r5": {"enabled": False, "spray_tone": {"enabled": True}}}) is None
    for p in PARTS:
        assert hedges_r5.part({"hedges_r5": {"enabled": True}}, p) is None
        assert hedges_r5.part({"hedges_r5": {p: {"enabled": True}}}, p) is not None
        assert hedges_r5.part({"hedges_r5": {p: True}}, p) is not None


def test_config_on_at_the_end_of_scenery_with_comments():
    c = _course()
    s = c["scenery"]["hedges_r5"]
    for p in PARTS:
        assert s[p]["enabled"] is True, p
    # the block is the last of the scenery mapping (tests/test_film_anchors_t108.py: earlier lines must not move)
    keys = list(c["scenery"])
    assert keys.index("hedges_r5") > keys.index("banks_r2")    # at the end of scenery (later tasks append after it; coordinator, 20 Dec)
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    i = text.index("  hedges_r5:\n")
    assert i < text.index("\nsections:")
    block = text[text.rindex("# hedges_r5 (T-091 round 5", 0, i):i]
    for p in PARTS:
        assert f"- {p}:" in block and "false" in block


def test_set_back_profile_lowers_the_foot_over_the_bank():
    """MEASURED at 33,304 R (section build): the bank's toe 3.81 m out at -0.23 m, ring 1 drawn at 4.24 m (0.37 m up)
    after hedge_bank_clear, where it read 3.88 m before; the foot at 3.99 m was lifted to 0.50 m."""
    d = np.array([[0.0, 0.0], [2.0, 0.0]])
    out = np.array([[0.0, 1.0], [0.0, 1.0]])            # toward the road; offsets from the bank's line 4.6 m out
    offs = np.array([[0.79, 0.79], [0.72, 0.72], [0.50, 0.50], [0.30, 0.30]])     # toe, rings 1-3 (as read before)
    hz = np.array([[-0.23, -0.23], [0.37, 0.37], [0.56, 0.56], [0.96, 0.96]])
    prof = (d, out, offs, hz)
    new = offs.copy()
    new[1] -= 0.36
    new[2] -= 0.36 * 0.8
    new[3] -= 0.36 * 0.5
    sb = hedges_r5.set_back_profile(prof, np.r_[new, np.full((1, 2), -0.5)])
    assert sb[2].shape == offs.shape and np.all(np.diff(sb[2], axis=0) <= 0)
    assert sb[3] is hz
    foot = np.array([[1.0, 0.61]])                      # 3.99 m from the centre line
    was = hedges_r4.bank_floor(foot, prof)[0]
    now = hedges_r4.bank_floor(foot, sb)[0]
    assert was > 0.45 and -0.23 < now < 0.15
    # a foot in front of the toe stays free either way
    assert np.isneginf(hedges_r4.bank_floor(np.array([[1.0, 0.85]]), sb)[0])


def test_spray_colours_and_normals():
    p = hedges_r5.DEFAULTS["spray_tone"]
    rows = [np.array([[0.5, 0.6, 0.4]]), np.array([[0.9, 0.95, 0.8]]), np.array([[0.95, 1.0, 0.9]])]
    c = hedges_r5.spray_colours(rows, {**p, "gain": [1.0, 1.0, 1.2]})
    assert np.allclose(c[0], rows[0]) and np.allclose(c[1], rows[1])
    assert c[2].max() <= 1.0 and np.isclose(c[2][0, 1], 1.0)
    assert np.allclose(c[2][0] / c[2][0, 1], rows[2][0] / rows[2][0, 1])          # the hue kept when clipped
    n0, n2 = (hedges_r5.spray_normal(np.array([0.0, 1.0]), r, p) for r in (0, 2))
    assert np.isclose(np.linalg.norm(n0), 1.0) and n0[1] > 0.9
    assert n2[2] > n0[2] > 0                         # the tips turned further up than the foot


def test_clipped_material_is_the_hedge_without_the_macro():
    cfg = texbudget.load()
    h, hc = cfg["materials"]["hedge"], cfg["materials"]["hedge_clipped"]
    assert hc["shader"] == "bump" and "macro" not in hc
    assert h["shader"] == "two_stage" and "macro" in h            # photo_hedge_masses on
    for k in ("detail", "colour", "spec", "spec_px"):
        assert hc[k] == h[k], k
    pbr = cfg["pbr"]["scenery"]["materials"]
    assert pbr["hedge_clipped"]["group"] == pbr["hedge"]["group"]  # vertex colour as the hedge's (no overlay: no macro)
    assert hedges_r5.DEFAULTS["clipped_material"]["material"] == "hedge_clipped"


def test_clipped_material_collides_and_shades_as_the_hedge():
    """The owner: "Hedge collisions are too strong". A clipped hedge's material gives as the hedge's leaves (surface
    hedge, T-079), never the wall's; with soft_hedges off both go back to the wall together."""
    from tdf import load_surfaces
    s = load_surfaces(ROOT / "config/surfaces.yaml")
    owners = {m: n for n, v in s.items() for m in v["materials"]}
    assert owners["hedge_clipped"] == owners["hedge"] == "hedge"
    raw = yaml.safe_load((ROOT / "config/surfaces.yaml").read_text(encoding="utf-8"))
    assert "hedge_clipped" in raw["surfaces"]["wall"]["materials"]
    assert normals.SMOOTH[("Hedges", "hedge_clipped")] == normals.SMOOTH[("Hedges", "hedge")]


def test_conker_tone_toward_the_top_and_darker_stone():
    c = _course()["scenery"]
    ck = c["hedges_r5"]["conker_tone"]
    ivy = np.array(c["ivy_face"]["tint"], float)
    assert np.all(np.array(ck["ivy_tint"], float) >= ivy)          # the ivy no darker than ivy_face made it
    st = np.array(c["edge_faces"]["stone_tint"], float)
    assert np.all(np.array(ck["stone_tint"], float) < st)          # the stone darker than the dressed grey
    assert ck["stone_tint"][1] >= max(ck["stone_tint"][0], ck["stone_tint"][2])   # greener: moss
