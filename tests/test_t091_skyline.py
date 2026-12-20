"""T-091 third part (19 Dec 2026): the rounded skyline of an uncut hedge (scenery.hedges_r4.skyline), the foot that
does not sink deeper on a slope (foot_ground), and the foot lifted out of the bank under the hedge (foot_clear).
pipeline/hedge_bushes.py, pipeline/hedges_r4.py; docs/hedges.md "Round 4, third part"."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import hedge_bushes  # noqa: E402
import hedges_r4  # noqa: E402


class _Mesh:
    def __init__(self):
        self.faces = []

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        assert len(pts) == len(uv) == len(tint) == len(vn)
        self.faces.append((np.asarray(pts, float), vn, tint))


def _hedge(n=16, hw=0.6, h=2.4, slope=0.0):
    """A straight hedge along +x, road toward +y (as tests/test_t091_bush_form.py), on a slope of `slope` (rise a metre)."""
    s = np.arange(n) * 2.0
    d = np.c_[s, np.zeros(n)]
    rng = np.random.default_rng(5)
    wob = rng.uniform(-0.2, 0.35, n)
    out_u = np.tile([0.0, 1.0], (n, 1))
    rows = {"foot": d + out_u * hw, "bulge": d + out_u * (hw * 1.2 + wob)[:, None],
            "shoulder": d + out_u * (hw * 1.1 + wob)[:, None], "top": d + out_u * (hw * 0.8 + 0.5 * wob)[:, None],
            "crown": d + out_u * 0.05}
    z = slope * s
    hk = np.full(n, h)
    foot_z = z - 0.2
    return d, z, hk, rows, z + hk + 0.25, foot_z, out_u, s


def _cfg(**kw):
    return {"hedges_r4": {"enabled": True, "bush_form": {"enabled": True}, "skyline": {"enabled": True, **kw}}}


def _draw(sky_kw=None, far=True, **kw):
    d, z, hk, rows, cz, fz, out_u, s = _hedge(**kw)
    c = _cfg(**(sky_kw or {}))
    m = _Mesh()
    farr = {"foot": d - out_u * 0.6, "tint": None, "u0": 37.3} if far else None
    tris = hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, None, (1, 2),
                             hedge_bushes.part(c), False, sky=hedge_bushes.sky_part(c), far=farr)
    return m, tris, (d, z, hk, rows, cz, fz, out_u, s)


# ---- switches ----

def test_switches_off_unless_asked():
    assert hedge_bushes.sky_part({}) is None
    assert hedge_bushes.sky_part({"hedges_r4": {"enabled": True}}) is None
    assert hedge_bushes.sky_part({"hedges_r4": {"enabled": False, "skyline": {"enabled": True}}}) is None
    assert hedge_bushes.sky_part({"hedges_r4": {"skyline": False}}) is None
    assert hedge_bushes.sky_part(_cfg()) is not None
    for name in ("foot_ground", "foot_clear"):
        assert hedges_r4.part({"hedges_r4": {"enabled": True}}, name) is None      # absent = as 0.40.8
        assert hedges_r4.part({"hedges_r4": {name: {"enabled": True}}}, name) is not None


def test_config_on_with_comments():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    sc = c.get("scenery", c)
    assert hedge_bushes.sky_part(sc) is not None
    assert hedges_r4.part(sc, "foot_ground") is not None
    assert hedges_r4.part(sc, "foot_clear") is not None
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    assert "false = the top, far side and ends as 0.40.8" in text
    assert "false = the foot as 0.40.8" in text
    assert text.count("Needs bush_form") >= 2


# ---- the skyline keeps the survey's height: it varies around it, not above it ----

@pytest.mark.parametrize("seed", [(0, 0), (1.5, -3.2), (812.4, 77.0), (-40.1, 9.9)])
@pytest.mark.parametrize("length", [12.0, 40.0, 150.0])
def test_skyline_mean_is_nothing_over_every_10_m(seed, length):
    p = hedge_bushes.sky_part(_cfg())
    s = np.arange(0.0, length + 1e-9, 0.25)
    b, amp = hedge_bushes.skyline_bump(s, length, np.full(len(s), 2.5), seed, p)
    assert np.abs(b).max() <= amp.max() + 1e-9
    assert np.ptp(b) > 0.3 * amp.max()                           # it does rise and fall
    assert abs(b[0]) < 1e-9 and abs(b[-1]) < 1e-9              # nothing at the ends (the end caps stay as they were)
    for a in np.arange(0.0, length - 9.99, 10.0):
        k = (s >= a) & (s < a + 10.0)
        assert abs(float(b[k].mean())) <= 0.03, (a, float(b[k].mean()))


def test_mean_top_of_each_cell_is_the_surveyed_height():
    """The ridge and top edge as drawn: their mean height over each 10 m equals the height before the skyline (the
    survey's class height drawn by the earlier rounds), within 3 cm; the outline varies by tenths of a metre."""
    m, _t, (d, z, hk, rows, cz, fz, out_u, s) = _draw(n=31)
    ridge = []
    for pts, _vn, _ti in m.faces:
        for q in pts:
            if q[1] < 0.3 and q[2] > z.max() + 1.0:              # the crown ridge's vertices (crown at 0.05 m out)
                ridge.append(q)
    ridge = np.unique(np.round(np.array(ridge), 6), axis=0)
    base = np.interp(ridge[:, 0], s, cz)
    dz = ridge[:, 2] - base
    assert np.ptp(dz) > 0.4 * 0.2 * 2.4                       # bushes 1.5-2.8 m apart rise and fall (amp = 0.2 h)
    for a in np.arange(0.0, s[-1] - 9.99, 10.0):
        k = (ridge[:, 0] >= a) & (ridge[:, 0] < a + 10.0)
        assert abs(float(dz[k].mean())) <= 0.03, (a, float(dz[k].mean()))


def test_ridge_has_a_point_every_metre():
    m, _t, (d, z, hk, rows, cz, fz, out_u, s) = _draw()
    xs = sorted({round(float(q[0]), 3) for pts, _v, _t2 in m.faces for q in pts if q[2] > z.max() + 2.3})
    assert np.allclose(np.diff(xs), 1.0)


# ---- cost: no more triangles than the faces they replace (top edge at its 2 m points) ----

def test_triangles_no_more_than_before():
    m, tris, (d, *_r) = _draw()
    n = len(d)
    before = 8 * (n - 1) + 4 * (n - 1) + 2 * 3                # road face + far face and far crown + the two ends
    assert tris == sum(len(f[0]) - 2 for f in m.faces)
    assert tris <= before
    m2, tris_fine, _ = _draw(sky_kw={"top_fine": True})
    assert tris < tris_fine <= before + 2 * (n - 1)          # top_fine: about +10 % hedge triangles


# ---- the plan: nothing nearer the road than the old rows (collision outline, edge line) ----

@pytest.mark.parametrize("top_fine", [False, True])
def test_nothing_further_toward_the_road_than_the_old_rows(top_fine):
    m, _t, (d, z, hk, rows, cz, fz, out_u, s) = _draw(sky_kw={"top_fine": top_fine})
    env = np.maximum.reduce([rows[r][:, 1] for r in ("foot", "bulge", "shoulder", "top")])
    for pts, _vn, _ti in m.faces:
        lim = np.interp(pts[:, 0], d[:, 0], env)
        assert (pts[:, 1] <= lim + 1e-6).all()
        assert (pts[:, 1] >= -0.6 - 1e-6).all()               # nor past the far foot


def test_ridge_shared_by_road_and_far_side():
    """The far slope meets every point of the bumped ridge (no gap, and no far face standing up in a dip)."""
    m, _t, (d, z, hk, rows, cz, fz, out_u, s) = _draw()
    road, far = set(), set()
    for pts, _vn, _ti in m.faces:
        top = {tuple(np.round(q, 5)) for q in pts if abs(q[1] - 0.05) < 0.07 and q[2] > z.max() + 1.0}
        (far if (pts[:, 1] < 0).any() else road).update(top)
    assert road and road == far


# ---- foot_ground: the foot does not sink deeper on a slope ----

def test_foot_ground_keeps_the_foot_at_its_own_ground_on_a_slope():
    s = np.arange(8) * 2.0
    ground = 0.12 * s - 0.2                                    # a 12 % slope, the foot sunk 0.2 m
    fz = ground.copy()                                         # no hang anywhere
    old, _ = hedge_bushes.foot_filled(fz, np.zeros(8), np.zeros(8))
    assert (ground - old).max() > 0.2                          # the old fill sank it by a neighbour's height (0.24 m)
    new, _ = hedge_bushes.foot_filled(fz, np.zeros(8), np.zeros(8), ground=ground)
    assert np.allclose(new, ground)
    hang = fz.copy()
    hang[3] -= 0.4                                             # one point hangs 0.4 m over its bank
    new2, _ = hedge_bushes.foot_filled(hang, np.zeros(8), np.zeros(8), ground=ground)
    assert np.allclose(new2 - ground, [0, 0, -0.4, -0.4, -0.4, 0, 0, 0])


def test_foot_ground_through_draw_leaves_the_top_alone():
    d, z, hk, rows, cz, fz, out_u, s = _hedge(slope=0.1)
    p = hedge_bushes.part({"hedges_r4": {"bush_form": {"enabled": True}}})
    tops = []
    for ground in (None, z - 0.2):
        m = _Mesh()
        hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, None, (1, 2), p, False,
                          ground=ground)
        v = np.concatenate([f[0] for f in m.faces])
        tops.append(np.sort(v[:, 2])[-40:])
        lows = v[v[:, 1] > 0.55]
        sink = np.interp(lows[:, 0], s, z) - lows[:, 2]
        if ground is not None:
            assert sink.max() <= 0.2 + 1e-9                    # never deeper than the usual 0.2 m
        else:
            assert sink.max() > 0.2 + 0.1                      # 0.40.8: 0.2 m + a neighbour's rise
    assert np.allclose(tops[0], tops[1])                       # the top did not move


# ---- foot_clear: no foot inside the bank under the hedge ----

def _bank(n=8, hwb=1.1, bh=1.2):
    s = np.arange(n) * 2.0
    dB = np.c_[s, np.zeros(n)]
    outB = np.tile([0.0, 1.0], (n, 1))
    offs = np.array([np.full(n, a * hwb) for a in (1.0, 0.8, 0.5, 0.17)])
    hz = np.array([np.zeros(n)] + [np.full(n, b * bh) for b in (0.45, 0.8, 0.96)])
    return dB, outB, offs, hz


def test_bank_floor_is_the_banks_surface_where_the_foot_is_inside_it():
    prof = _bank()
    feet = np.array([[2.0, 1.1], [4.0, 0.99], [6.0, 0.88], [8.0, 0.55], [10.0, 0.0]])
    fl = hedges_r4.bank_floor(feet, prof, margin=0.04)
    assert np.isneginf(fl[0])                                  # at or in front of the toe: on the verge, free
    assert abs(fl[1] - (0.45 * 1.2 * 0.11 / 0.22 + 0.04)) < 1e-6  # half way up the steep lower face
    assert abs(fl[2] - (0.45 * 1.2 + 0.04)) < 1e-6              # at the steep face's top
    assert abs(fl[3] - (0.8 * 1.2 + 0.04)) < 1e-6
    assert abs(fl[4] - (0.96 * 1.2 + 0.04)) < 1e-6              # behind the last ring: its height


def test_draw_lifts_the_foot_to_the_floor_in_the_same_plan():
    d, z, hk, rows, cz, fz, out_u, s = _hedge()
    p = hedge_bushes.part({"hedges_r4": {"bush_form": {"enabled": True}}})
    floor = np.full(len(d), -np.inf)
    floor[3:6] = 0.5
    m = _Mesh()
    hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, None, (1, 2), p, False,
                      floor=floor)
    v = np.concatenate([f[0] for f in m.faces])
    for k in range(3, 6):
        at = v[np.isclose(v[:, 0], d[k, 0]) & np.isclose(v[:, 1], rows["foot"][k, 1])]
        assert len(at) and at[:, 2].min() >= 0.5 - 1e-9
    other = v[np.isclose(v[:, 0], d[8, 0]) & np.isclose(v[:, 1], rows["foot"][8, 1])]
    assert np.isclose(other[:, 2].min(), -0.2)                 # free points as before


# ---- the built sections (T-091 acceptance, extended to this part's geometry): when present in build/ ----

SECTIONS = sorted(p for p in (ROOT / "build").glob("hs_*") if (p / "centreline.csv").exists()) \
    if (ROOT / "build").exists() else []


@pytest.mark.skipif(not SECTIONS, reason="no T-091 skyline section build in build/ (pipeline/build_track.py hs_a ...)")
@pytest.mark.parametrize("build", SECTIONS, ids=[p.name for p in SECTIONS])
def test_no_hedge_vertex_over_the_edge_line_on_narrow_roads(build):
    from test_t091_bush_form import hedge_overhang
    worst, over = hedge_overhang(build)
    assert over == 0, f"{over} hedge vertices more than 0.1 m inside the edge line (worst {worst:.2f} m)"


@pytest.mark.parametrize("length", [0.3, 1.0, 2.0, 3.9, 5.95, 6.0, 6.05, 7.1])
def test_short_hedges(length):
    """Hedges shorter than the mean window (the 0.40.8 lap has pieces from under a metre): the bump is drawn, bounded,
    and nothing at its ends."""
    p = hedge_bushes.sky_part(_cfg())
    s = np.linspace(0.0, length, 9)
    b, amp = hedge_bushes.skyline_bump(s, length, np.full(len(s), 2.0), (3.0, 4.0), p)
    assert len(b) == len(s) and np.isfinite(b).all()
    assert np.abs(b).max() <= amp.max() + 1e-9 and abs(b[0]) < 1e-9 and abs(b[-1]) < 1e-9
