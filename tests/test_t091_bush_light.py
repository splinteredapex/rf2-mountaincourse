"""T-091 fourth part (19 Dec 2026): the hedge lit and coloured bush by bush (scenery.hedges_r4.bush_light), the face's
rows wandering in height (row_wander), and the brighter hedge albedo (config/materials.yaml texture_budget
hedge_face_v4). pipeline/hedge_bushes.py; docs/hedges.md "Round 4, fourth part"."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tests"))

import hedge_bushes  # noqa: E402
from test_t091_skyline import _Mesh, _hedge  # noqa: E402


def _cfg(light=True, wander=True, sky=True):
    return {"hedges_r4": {"enabled": True, "bush_form": {"enabled": True}, "skyline": {"enabled": sky},
                          "bush_light": {"enabled": light}, "row_wander": {"enabled": wander}}}


def _draw(c, clipped=False, **kw):
    d, z, hk, rows, cz, fz, out_u, s = _hedge(**kw)
    m = _Mesh()
    sky = hedge_bushes.sky_part(c) if not clipped else None
    far = {"foot": d - out_u * 0.6, "tint": None, "u0": 37.3} if sky is not None else None
    cols = np.full((len(d), 5, 3), 0.85)
    tris = hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, cols, (3, 4),
                             hedge_bushes.part(c), clipped, sky=sky, far=far, light=hedge_bushes.light_part(c),
                             wander=hedge_bushes.wander_part(c))
    return m, tris, (d, z, hk, rows, cz, fz, out_u, s)


# ---- switches ----

def test_switches_off_unless_asked():
    for f in (hedge_bushes.light_part, hedge_bushes.wander_part):
        assert f({}) is None
        assert f({"hedges_r4": {"enabled": True}}) is None
        assert f({"hedges_r4": {"enabled": False, "bush_light": True, "row_wander": True}}) is None
    assert hedge_bushes.light_part(_cfg()) is not None
    assert hedge_bushes.wander_part(_cfg()) is not None
    assert hedge_bushes.light_part(_cfg(light=False)) is None
    assert hedge_bushes.wander_part(_cfg(wander=False)) is None


def test_config_on_with_comments():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    sc = c.get("scenery", c)
    assert hedge_bushes.light_part(sc) is not None
    assert hedge_bushes.wander_part(sc) is not None
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    assert "false = the face's colours and normals as lap 0.40.11" in text
    assert "false = the rows as lap 0.40.11" in text
    mt = (ROOT / "config/materials.yaml").read_text(encoding="utf-8")
    assert "on: false = the 0.40.11 maps" in mt
    m = yaml.safe_load(mt)
    item = m["texture_budget"]["items"]["hedge_face_v4"]
    assert item["set"]["materials.hedge.colour"] == [74, 91, 53]
    assert m["materials"]["hedge"]["colour"] == [62, 76, 44]          # off = the old colour


def test_texture_switch_sets_the_brighter_hedge_and_fringe():
    import texbudget
    cfg = texbudget.load()
    assert cfg["materials"]["hedge"]["colour"] == [74, 91, 53]
    assert cfg["settings"]["leaf_grade"]["hedge_edge"]["lum"] == pytest.approx(0.123)


# ---- tone ----

def test_tone_stays_a_vertex_colour_and_lifts_the_top():
    p = hedge_bushes.light_part(_cfg())
    rng = np.random.default_rng(1)
    c = rng.uniform(0.4, 1.0, (500, 3))
    v, h = rng.uniform(-1, 1, 500), rng.uniform(-1, 1, 500)
    for row in range(5):
        t = hedge_bushes.tone(c, v, h, row, p, False)
        assert t.min() >= 0.0 and t.max() <= 1.0
    # the crown is lifted more than the foot, on the same bushes
    assert hedge_bushes.tone(c, v, h, 4, p, False).mean() > hedge_bushes.tone(c, v, h, 0, p, False).mean() + 0.05


def test_tone_keeps_the_hue_when_a_bush_passes_one():
    p = {**hedge_bushes.light_part(_cfg()), "lift": [0.0] * 5}
    c = np.array([[0.95, 0.97, 0.9]])
    t = hedge_bushes.tone(c, np.array([1.0]), np.array([1.0]), 2, p, False)[0]
    assert t.max() == pytest.approx(1.0)
    assert t[0] / t[2] > c[0, 0] / c[0, 2]          # still warmer than it was: not clipped to grey


def test_clipped_hedges_vary_less():
    p = {**hedge_bushes.light_part(_cfg()), "lift": [0.0] * 5}
    rng = np.random.default_rng(2)
    c = np.full((400, 3), 0.7)
    v, h = rng.uniform(-1, 1, 400), rng.uniform(-1, 1, 400)
    sd_u = hedge_bushes.tone(c, v, h, 2, p, False).mean(1).std()
    sd_c = hedge_bushes.tone(c, v, h, 2, p, True).mean(1).std()
    assert sd_c < 0.5 * sd_u


def test_tone_field_repeatable_and_smooth():
    p = hedge_bushes.light_part(_cfg())
    s = np.arange(0, 40, 0.5)
    a = hedge_bushes.tone_field(s, (7, 8), p)
    b = hedge_bushes.tone_field(s, (7, 8), p)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])
    assert np.abs(a[0]).max() <= 1.0 and np.abs(np.diff(a[0])).max() < 0.6     # no jumps between 0.5 m samples
    assert a[0].std() > 0.2                                                        # but it does vary


# ---- the drawn hedge ----

def _all_pts(m):
    return np.concatenate([f[0] for f in m.faces])


@pytest.mark.parametrize("sky", [True, False])
def test_light_moves_no_vertex_and_draws_the_same_faces(sky):
    m0, t0, _ = _draw(_cfg(light=False, wander=False, sky=sky))
    m1, t1, _ = _draw(_cfg(light=True, wander=False, sky=sky))
    assert t0 == t1 and len(m0.faces) == len(m1.faces)
    assert np.array_equal(_all_pts(m0), _all_pts(m1))


def test_light_turns_the_face_normals_toward_the_sky():
    m0, _, _ = _draw(_cfg(light=False, wander=False))
    m1, _, _ = _draw(_cfg(light=True, wander=False))
    up0 = np.mean([np.asarray(v)[:, 2].mean() for _p, v, _t in m0.faces])
    up1 = np.mean([np.asarray(v)[:, 2].mean() for _p, v, _t in m1.faces])
    assert up1 > up0 + 0.05


@pytest.mark.parametrize("clipped", [False, True])
def test_wander_moves_heights_only(clipped):
    m0, t0, _ = _draw(_cfg(light=False, wander=False), clipped=clipped)
    m1, t1, (d, z, hk, rows, cz, fz, out_u, s) = _draw(_cfg(light=False, wander=True), clipped=clipped)
    assert t0 == t1
    a, b = _all_pts(m0), _all_pts(m1)
    assert np.array_equal(a[:, :2], b[:, :2])                 # the plan (and so the collision outline) is the same
    if clipped:
        assert np.array_equal(a, b)                           # clipped hedges stay slabs
    else:
        dz = np.abs(a[:, 2] - b[:, 2])
        assert dz.max() > 0.05 and dz.max() <= 0.09 * 2.4 + 1e-6
        # nothing above the hedge's top edge or crown moved: the surveyed height is kept
        assert a[:, 2].max() == pytest.approx(b[:, 2].max())


def test_wander_keeps_the_rows_in_order():
    d, z, hk, rows, cz, fz, out_u, s = _hedge()
    for seed in range(20):
        m = _Mesh()
        c = _cfg(light=False, wander=True)
        hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, None, (seed, 1),
                          hedge_bushes.part(c), False, sky=hedge_bushes.sky_part(c),
                          far={"foot": d - out_u * 0.6, "tint": None, "u0": 37.3}, wander=hedge_bushes.wander_part(c))
        pts = _all_pts(m)
        assert pts[:, 2].max() <= (z + hk).max() + 0.25 + 0.6       # crown and its skyline bushes only above the top


# ---- the built sections (T-091 acceptance, for this part's builds): when present in build/ ----

SECTIONS = sorted(p for p in (ROOT / "build").glob("hf_*") if (p / "centreline.csv").exists()) \
    if (ROOT / "build").exists() else []


@pytest.mark.skipif(not SECTIONS, reason="no T-091 fourth-part section build in build/ (pipeline/build_track.py hf_a ...)")
@pytest.mark.parametrize("build", SECTIONS, ids=[p.name for p in SECTIONS])
def test_no_hedge_vertex_over_the_edge_line_on_narrow_roads(build):
    from test_t091_bush_form import hedge_overhang
    worst, over = hedge_overhang(build)
    assert over == 0, f"{over} hedge vertices more than 0.1 m inside the edge line (worst {worst:.2f} m)"
