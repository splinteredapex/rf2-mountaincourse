"""T-037 (Chris, 18 Dec 2026): from the Nook to Governor's Bridge the course runs on the lane (Old Bemahague Road,
config/course.yaml road.reroutes) and the A18 is drawn beside it (data/junction_layouts.yaml). The line outside the
span stays where it was, stations do not move, the two roads never overlap and the A18 never touches the ground under
the course; the race-day closure follows its switch."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import build_track as bt  # noqa: E402
import junction_layouts as jl  # noqa: E402
import raceday  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
NAME = "The Nook and Bemahague Road"


def _lap(reroutes):
    road = CFG["road"]
    s, e, n, _ = bt.load_centreline(ROOT / road.get("centreline", "data/course_centreline.csv"))
    return bt.resample_closed(s, e, n, road["station_step_m"], road["centreline_tolerance_m"], road.get("min_radius_m"),
                              kinks=road.get("smooth_kinks"), reroutes=reroutes)


@pytest.fixture(scope="module")
def laps():
    rr = bt.active_reroutes(CFG)
    assert rr, "road.reroutes: the Nook lane is on by default"
    return _lap(None), _lap(rr), rr[0]


def _core(lap):
    st, sm, pe, pn, te, tn, pad, L = lap
    k = slice(pad, -pad)
    return st[k], sm[k], pe[k], pn[k], te[k], tn[k], L


def test_switch_on_by_default_and_off_restores():
    assert CFG["scenery"]["nook_lane"] is True
    off = {**CFG, "scenery": {**CFG["scenery"], "nook_lane": False}}
    assert bt.active_reroutes(off) == []
    r = bt.active_reroutes(CFG)[0]
    assert r["keep_stations"] and not r["measured_road"]
    assert 5.5 <= float(r["width_m"]) <= 6.5


def test_line_outside_the_span_unchanged_and_stations_kept(laps):
    old, new, r = laps
    st0, sm0, pe0, pn0, _, _, L0 = _core(old)
    st1, sm1, pe1, pn1, _, _, L1 = _core(new)
    # keep_stations: the stations are measured along the old line, so every station-indexed file lands where it did
    assert L1 == pytest.approx(L0, abs=1e-6)
    assert np.array_equal(st0, st1) and np.allclose(sm0, sm1, atol=1e-9)
    d = np.hypot(pe1 - pe0, pn1 - pn0)
    a, b = float(r["from_m"]), float(r["to_m"])
    out = (sm0 < a - float(r.get("join_m", 40)) - 5) | (sm0 > b + 70)
    assert d[out].max() < 1e-6                                     # bit for bit outside the span and its joins
    assert d[(sm0 > a + 60) & (sm0 < b - 60)].min() > 5.0         # and inside, on the lane


def test_station_rows_beyond_the_change_land_on_the_same_place(laps):
    """Any row of a station-indexed file (survey, dressing, paint) beyond the change is at the same world position."""
    old, new, r = laps
    st0, sm0, pe0, pn0, *_ = _core(old)
    st1, sm1, pe1, pn1, *_ = _core(new)
    rng = np.random.default_rng(37)
    q = np.r_[rng.uniform(0, 59450, 300), rng.uniform(59950, sm0.max(), 50), 59400.0, 59990.0, 60100.0]
    for sm_q in q:
        p0 = np.interp(sm_q, sm0, pe0), np.interp(sm_q, sm0, pn0)
        p1 = np.interp(sm_q, sm1, pe1), np.interp(sm_q, sm1, pn1)
        assert np.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 1.0, sm_q


def _a18(new):
    st, sm, pe, pn, te, tn, _ = _core(new)
    k = (sm > 59300) & (sm < 60150)
    pe, pn, te, tn, sm = pe[k], pn[k], te[k], tn[k], sm[k]
    le, ln = -tn, te
    half = np.full(len(pe), 3.0)
    z = np.full(len(pe), 90.0)
    c = jl.Course(pe, pn, le, ln, half, z, z)
    c.s_map = sm
    spec = next(j for j in yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))["junctions"]
                if j["name"] == NAME)
    return jl.Junction(spec, c, lambda e, n: np.full(np.shape(e), 80.0)), c, sm


def test_lane_and_a18_never_overlap(laps):
    j, c, sm = _a18(laps[1])
    lane = (sm > 59590) & (sm < 59820)
    a18 = j.arms["a18"]
    from scipy.spatial import cKDTree
    d, _ = cKDTree(a18.pts).query(np.c_[c.pe[lane], c.pn[lane]])
    gap = d - 3.0 - float(a18.spec["width_m"]) / 2
    assert gap.min() > 1.0, gap.min()                                # kerbs and the strip between, never shared tarmac
    import shapely
    from shapely.geometry import LineString
    carriageway = LineString(np.c_[c.pe[lane], c.pn[lane]]).buffer(3.0 - 0.1, cap_style="flat")
    assert not j.pad.intersects(carriageway)


def test_a18_leaves_the_ground_under_the_course_alone(laps):
    j, c, sm = _a18(laps[1])
    k = (sm > 59500) & (sm < 59900)
    for off in (0.0, 1.5, -1.5, 2.8, -2.8):                          # across the carriageway
        e = c.pe[k] + c.le[k] * off
        n = c.pn[k] + c.ln[k] * off
        g = np.full(len(e), 80.0)
        assert np.array_equal(j.level(e, n, g), g), off


def test_a18_drawn_as_the_main_road():
    spec = next(j for j in yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))["junctions"]
                if j["name"] == NAME)
    assert spec["switch"] == "nook_lane"
    a = spec["arms"][0]
    assert a["rejoins"] and a["heights"] == "map_line" and a["centre_line"]
    assert 7.0 <= float(a["width_m"]) <= 7.5


def test_closure_rows_follow_the_switch():
    rows = [{"station_from_m": "59515", "station_to_m": "59523", "side": "L", "kind": "barrier", "value": "straw_bales",
             "film": "video_2023"}]
    try:
        raceday._MF.clear()
        raceday.set_switches({"nook_lane": True})
        out, hit = raceday.apply_row_fixes(rows, raceday.mouth_fixes())
        assert hit == 1 and float(out[0]["station_from_m"]) > 59560   # across the A18's mouth
        raceday.set_switches({"nook_lane": False})
        out, hit = raceday.apply_row_fixes(rows, raceday.mouth_fixes())
        assert hit == 0 and out[0]["station_from_m"] == "59515"       # as 0.37
    finally:
        raceday.set_switches({})
        raceday._MF.clear()


def test_pad_clean_up_survives_a_failed_shrink():
    """0.39.0 lap build, 18 Dec 2026: the geometry library's grow-and-shrink returned an empty polygon for the Nook's A18
    pad and the build died at the junction step. close_slivers checks the area and tries the next way."""
    import junction_layouts as jl
    from shapely.geometry import Polygon, box
    pad = box(0, 0, 100, 7.3).union(box(120, 0, 123, 3))
    same = jl.close_slivers(pad)
    assert abs(same.area - pad.area) < 0.5
    failed = lambda p, d: Polygon()                                     # what the library did
    r = jl.close_slivers(pad, closings=(failed,) + jl.CLOSINGS)
    assert abs(r.area - pad.area) < 0.5
    assert jl.close_slivers(pad, closings=(failed,)).equals(pad)        # nothing works: the pad as it was


def test_nook_entry_is_a_bend_not_a_flick_and_the_hairpin_keeps_its_line():
    """0.39.1 (review-v0.39.0): 0.39.0 turned 45 degrees in 20 m at the Nook (5 m radius 18.7 m; the A18 has 122 m there)
    and its hairpin ran 0.5 m nearer the pillar island than the one Chris drove. On the closed lap's own line: the entry
    no tighter than 40 m, the line at the hairpin within 1 m sideways of the line without the reroute from 59,845 m on, and the
    pillar island no nearer the centre line than 4.3 m (0.38.0: 4.42 m)."""
    from scipy.ndimage import uniform_filter1d
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    road = cfg["road"]
    s, e, n, _ = bt.load_centreline(ROOT / "data/course_centreline.csv")

    def line(reroutes):
        st, s_map, pe, pn, te, tn, pad, lap = bt.resample_closed(
            s, e, n, road["station_step_m"], road["centreline_tolerance_m"], road.get("min_radius_m"),
            kinks=road.get("smooth_kinks"), reroutes=reroutes)
        c = slice(pad, len(st) - pad)
        return (s_map % s[-1])[c], pe[c], pn[c], te[c], tn[c]
    sm, pe, pn, te, tn = line(bt.active_reroutes(cfg))
    _, pe0, pn0, _, _ = line(None)
    k = uniform_filter1d(np.gradient(np.unwrap(np.arctan2(tn, te))) / np.hypot(np.gradient(pe), np.gradient(pn)), 5)
    nook = (sm > 59500) & (sm < 59700)
    assert 1.0 / np.abs(k[nook]).max() > 40.0
    hp = (sm >= 59845) & (sm < 59940)
    from scipy.spatial import cKDTree                  # sideways distance: rows also slide along the road in the span
    assert cKDTree(np.c_[pe0, pn0]).query(np.c_[pe[hp], pn[hp]])[0].max() < 1.0
    isl = next(i for i in road["islands"] if i["name"].startswith("Governor's Bridge pillar"))
    assert np.hypot(pe[hp] - isl["point"][0], pn[hp] - isl["point"][1]).min() > 4.3
    out = (sm < 59490) | (sm > 59940)
    assert np.hypot(pe[out] - pe0[out], pn[out] - pn0[out]).max() < 1e-6          # nothing else on the lap moves
