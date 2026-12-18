"""T-065, stable woods (18 Dec 2026): every random decision about a plant takes its numbers from a generator seeded by its
place, never from the scenery's shared stream in call order, so a change anywhere else moves no tree, shrub or tuft.

(a) the unit level: the same place gives the same numbers whatever was drawn before it, in any order;
(b) two section builds with an unrelated change between them (canopy trees dropped 900 m away) place exactly the same
    plants, object kind by object kind (slow: two section builds, about 3 minutes; run with RUN_SECTION_BUILDS=1);
(c) on the lap-sized inputs (the whole canopy raster, the whole lap's centre line), trees dropped at 30 km and at
    59.5 km change no canopy tree near 2,250 m or 13,850 m, through the crowns' tie-break and the woods' thinning.
"""
import os
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import scenery  # noqa: E402
from styles import place_uniform  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
RASTER = ROOT / "data/raw/canopy_height.tif"


def _sc(on):
    s = scenery.Scenery.__new__(scenery.Scenery)          # the two methods need only c and rng
    s.c = {"stable_woods": {"enabled": on}}
    s.rng = np.random.default_rng(1)
    return s


# ---------------------------------------------------------------- (a) the unit level

def test_switch_on_by_default_with_a_fixed_reach():
    sw = CFG["scenery"]["stable_woods"]
    assert sw["enabled"] is True
    assert 60.0 <= float(sw["trees_reach_m"]) <= 120.0


def test_same_place_same_numbers_whatever_was_drawn_before():
    s = _sc(True)
    a = s._prng("tree", 1234.56, -7890.12).random(8)
    s.rng.random(1000)                                     # the shared stream moves on
    for x in range(50):                                    # other trees are drawn first
        s._prng("tree", 10.0 * x, 3.0).random(int(x) + 1)
    assert np.array_equal(a, s._prng("tree", 1234.56, -7890.12).random(8))
    assert np.array_equal(a, s._prng("tree", 1234.5601, -7890.1199).random(8))       # the place is held to 0.1 m
    assert not np.array_equal(a, s._prng("tree", 1234.66, -7890.12).random(8))       # the next place differs
    assert not np.array_equal(a, s._prng("tree_hull", 1234.56, -7890.12).random(8))  # each decision its own numbers
    assert not np.array_equal(s._prng("x", 1, 2, 0).random(4), s._prng("x", 1, 2, 1).random(4))   # and each side


def test_off_restores_the_shared_stream():
    s = _sc(False)
    assert s._prng("tree", 1.0, 2.0) is s.rng


def test_place_numbers_do_not_depend_on_order_or_company():
    r = np.random.default_rng(3)
    x, y = r.uniform(-20000, 20000, 5000), r.uniform(-20000, 20000, 5000)
    u = place_uniform("k", x, y, 3)
    assert u.shape == (5000, 3) and u.min() >= 0.0 and u.max() < 1.0 and abs(u.mean() - 0.5) < 0.01
    assert np.array_equal(place_uniform("k", x[::-1], y[::-1], 3)[::-1], u)          # in any order
    assert np.array_equal(place_uniform("k", x[123:124], y[123:124], 3), u[123:124])  # alone or in company
    assert not np.array_equal(place_uniform("k2", x, y, 3), u)                       # its own key
    # fixed across runs and machines (sha1 and splitmix64, not Python's hash(), which is salted per run)
    assert float(place_uniform("k", [1.0], [2.0], 1)[0, 0]) == pytest.approx(0.2616806434638944, abs=1e-15)
    assert float(_sc(True)._prng("tree", 1.0, 2.0).random()) == pytest.approx(0.7508631304748259, abs=1e-15)
    assert place_uniform("k", [1280.004], [-8024.66], 1)[0, 0] == place_uniform("k", [1280.0041], [-8024.6599], 1)[0, 0]


def test_poisson_from_place_numbers():
    r = np.random.default_rng(5)
    for lam in (0.2, 0.8, 1.8):
        k = scenery._poisson_from_u(np.full(200000, lam), r.random(200000))
        assert abs(k.mean() - lam) < 0.02 and abs(k.var() - lam) < 0.05
    assert scenery._poisson_from_u(np.array([0.0, 1.0]), np.array([0.99, 0.0])).tolist() == [0, 0]


def test_thinning_ties_keep_the_raster_order():
    # four trees of the same height in a row 6 m apart, spacing 10.5 m: the first and third are kept, whatever else is
    # in the list (a tree far away added in front of them changed the order of equal heights under the default sort)
    e = np.array([0.0, 6.0, 12.0, 18.0])
    n = np.zeros(4)
    h = np.full(4, 12.0)
    base = scenery.thin_woods(e, n, h, np.ones(4, bool), 10.5)
    assert base.tolist() == [True, False, True, False]
    r = np.random.default_rng(2)
    far_e, far_h = r.uniform(5000, 9000, 300), r.choice([10.0, 12.0, 14.0], 300)
    more = scenery.thin_woods(np.r_[far_e, e], np.r_[r.uniform(0, 4000, 300), n], np.r_[far_h, h], np.ones(304, bool), 10.5)
    assert more[300:].tolist() == base.tolist()


# ---------------------------------------------------------------- (c) lap-sized inputs, no lap build

def _lap_line():
    import build_track as bt
    road = CFG["road"]
    s, e, n, _ = bt.load_centreline(ROOT / road.get("centreline", "data/course_centreline.csv"))
    st, sm, pe, pn, te, tn, pad, L = bt.resample_closed(
        s, e, n, road["station_step_m"], road["centreline_tolerance_m"], road.get("min_radius_m"),
        kinks=road.get("smooth_kinks"), reroutes=bt.active_reroutes(CFG))
    k = slice(pad, -pad)
    return st[k], pe[k], pn[k]


@pytest.mark.skipif(not RASTER.exists(), reason="the canopy-height raster (data/raw) is not here")
def test_lap_change_far_away_moves_no_tree_near_2250_or_13850():
    import rasterio
    import rasterio.windows
    from scipy.ndimage import uniform_filter
    from scipy.spatial import cKDTree
    c = {**scenery.DEFAULTS, **CFG["scenery"]}
    with rasterio.open(RASTER) as ds:
        H = ds.read(1).astype(np.float32)
        T = ds.transform
    st, pe, pn = _lap_line()
    kd = cKDTree(np.c_[pe, pn])
    reach = float(c["stable_woods"]["trees_reach_m"])

    def near_road(e, n):
        d, i = kd.query(np.c_[e, n])
        d_edge = d - 4.0                                   # ESTIMATED half-width: the test needs the same rule twice
        return d_edge, st[i]

    e, n, h = scenery.canopy_crowns(H, T, c)               # stable: the raster's own tie-break noise
    d_edge, s_at = near_road(e, n)
    m = (d_edge > float(c["tree_clearance_m"])) & (d_edge <= reach)
    e, n, h, d_edge, s_at = e[m], n[m], h[m], d_edge[m], s_at[m]
    assert 25000 < len(e) < 60000, len(e)                  # a lap's worth (0.39.1 kept 40,000 within 79.2 m)
    dense = uniform_filter((H >= c["canopy_tree_min_m"]).astype(np.float32), size=max(3, int(24 / T.a)))
    del H
    col = np.clip(((e - T.c) / T.a).astype(int), 0, dense.shape[1] - 1)
    row = np.clip(((T.f - n) / T.a).astype(int), 0, dense.shape[0] - 1)
    th = c["tree_kinds"]["thin"]
    cand = (dense[row, col] > 0.55) & (d_edge > float(th.get("from_m", 10.0)))
    sp = float(th.get("spacing_m", 10.5))

    def kept_near(keep_in):
        k = scenery.thin_woods(e[keep_in], n[keep_in], h[keep_in], cand[keep_in], sp)
        ee, nn, ss = e[keep_in][k], n[keep_in][k], s_at[keep_in][k]
        out = {}
        for place in (2250.0, 13850.0):
            w = np.abs(ss - place) <= 400.0
            out[place] = sorted(zip(np.round(ee[w], 3), np.round(nn[w], 3)))
        return out

    all_ = np.ones(len(e), bool)
    a = kept_near(all_)
    changed = all_ & ~((s_at > 59400) & (s_at < 59900)) & ~((s_at > 30000) & (s_at < 30300))   # trees dropped far away
    assert changed.sum() < all_.sum()
    b = kept_near(changed)
    for place in a:
        assert len(a[place]) > 300, (place, len(a[place]))
        assert a[place] == b[place], place


@pytest.mark.skipif(not RASTER.exists(), reason="the canopy-height raster (data/raw) is not here")
def test_shared_stream_moved_the_crowns_up_to_0_39_1():
    # the fault, kept as a check that the test above can fail: the same raster with the old shared-stream noise, after
    # one more number drawn before it, puts many squares' trees elsewhere
    import rasterio
    import rasterio.windows
    c = {**scenery.DEFAULTS, **CFG["scenery"]}
    st, pe, pn = _lap_line()
    x0, y0 = np.interp(2250.0, st, pe), np.interp(2250.0, st, pn)       # Braddan: a 1.5 km square round 2,250 m
    with rasterio.open(RASTER) as ds:
        r0, c0 = ds.index(x0, y0)
        win = rasterio.windows.Window(c0 - 500, r0 - 500, 1000, 1000)
        H = ds.read(1, window=win).astype(np.float32)
        T = ds.window_transform(win)
    r1, r2 = np.random.default_rng(1), np.random.default_rng(1)
    r2.random(1)
    e1, n1, _ = scenery.canopy_crowns(H, T, c, r1)
    e2, n2, _ = scenery.canopy_crowns(H, T, c, r2)
    moved = (np.abs(e1 - e2) > 1e-6) | (np.abs(n1 - n2) > 1e-6)
    assert len(e1) > 1000 and moved.mean() > 0.2
    e3, n3, _ = scenery.canopy_crowns(H, T, c)
    e4, n4, _ = scenery.canopy_crowns(H, T, c)
    assert np.array_equal(e3, e4) and np.array_equal(n3, n4)


# ---------------------------------------------------------------- (b) two section builds

@pytest.mark.skipif(os.environ.get("RUN_SECTION_BUILDS") != "1" or not RASTER.exists(),
                    reason="two section builds (about 3 minutes): set RUN_SECTION_BUILDS=1")
def test_two_section_builds_with_an_unrelated_change_place_the_same_plants():
    import plant_diff
    import stable_woods_build as swb
    a = swb.build("t065_test_a", 1.6, 3.4)
    b = swb.build("t065_test_b", 1.6, 3.4, change=(3100.0, 3300.0))     # canopy trees dropped at 3,100-3,300
    kinds = set(plant_diff.KINDS.split(","))
    A, B = plant_diff.read_plants(a, kinds), plant_diff.read_plants(b, kinds)
    cl = np.loadtxt(a / "centreline.csv", delimiter=",", skiprows=1, usecols=(0, 1, 2))
    rows = plant_diff.compare(A, B, cl, [1850.0, 2250.0], 200.0)       # 850-1,450 m from the change
    by = {r["kind"]: r for r in rows}
    for k in ("Trees", "TreesNear", "TreeShadow", "Shrubs", "Tufts", "NearTufts"):
        assert by[k]["verts_a"] > 500, by[k]
        assert by[k]["share_a_in_b"] == 1.0 and by[k]["share_b_in_a"] == 1.0, by[k]
    assert by["Trees"]["stems_a"] > 500 and by["Trees"]["stems_a_in_b"] == by["Trees"]["stems_a"]
