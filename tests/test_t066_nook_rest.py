"""T-066 (18 Dec 2026): what was left at the Nook lane. The planted island between the lane and the A18 before the
roundabout, the black-and-white kerbs, the dark timber fence and field gate on the lane's right, the A18's post-and-rail,
the Arai boards from where the 2023 film starts them. Each behind its own scenery switch; the course line is not touched
(tests/test_t037_nook_lane.py)."""
import csv
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import build_track as bt  # noqa: E402
import junction_layouts as jl  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
NAME = "The Nook and Bemahague Road"
SWITCHES = ("nook_island", "nook_fences", "nook_boards")


def _spec():
    return next(j for j in yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))["junctions"]
                if j["name"] == NAME)


@pytest.fixture(scope="module")
def nook():
    road = CFG["road"]
    s, e, n, _ = bt.load_centreline(ROOT / road.get("centreline", "data/course_centreline.csv"))
    st, sm, pe, pn, te, tn, pad, L = bt.resample_closed(
        s, e, n, road["station_step_m"], road["centreline_tolerance_m"], road.get("min_radius_m"),
        kinks=road.get("smooth_kinks"), reroutes=bt.active_reroutes(CFG))
    c = slice(pad, -pad)
    sm, pe, pn, te, tn = sm[c], pe[c], pn[c], te[c], tn[c]
    k = (sm > 59300) & (sm < 60150)
    pe, pn, te, tn, sm = pe[k], pn[k], te[k], tn[k], sm[k]
    half = np.full(len(pe), 3.0)
    z = np.full(len(pe), 90.0)
    crs = jl.Course(pe, pn, -tn, te, half, z, z)
    crs.s_map = sm
    j = jl.Junction(_spec(), crs, lambda e, n: np.full(np.shape(e), 80.0))
    return j, crs, sm


def test_switches_on_by_default():
    for k in SWITCHES:
        assert CFG["scenery"][k] is True, k


def test_island_lies_between_the_lane_and_the_a18(nook):
    j, crs, sm = nook
    isl = [i for i in j.islands if i["spec"].get("name") == "planted island before the roundabout"]
    assert len(isl) == 1 and isl[0]["poly"] is not None
    poly = isl[0]["poly"]
    assert 40.0 < poly.area < 400.0, poly.area                        # a strip some 40 m long, 1 to 6 m wide
    from shapely.geometry import LineString
    lane = (sm > 59780) & (sm < 59850)
    carriageway = LineString(np.c_[crs.pe[lane], crs.pn[lane]]).buffer(3.0 - 0.01, cap_style="flat")
    assert poly.intersection(carriageway).area < 0.05                  # never on the course
    assert poly.intersection(j.arms["a18"].poly).area < 0.05          # nor on the A18
    assert isl[0]["nose"] is not None


def test_switched_drops_only_entries_whose_switch_is_off():
    spec = _spec()
    # all on: the layout as written (T-071 fourth part's `when_on`, governors_a18_mouth, set aside: it adds the ring)
    assert jl.switched(spec, {**CFG["scenery"], "governors_a18_mouth": False}) is spec
    off = jl.switched(spec, {**CFG["scenery"], "nook_island": False, "nook_fences": False})
    assert not any(i.get("switch") == "nook_island" for i in off["islands"])
    assert not off.get("fences")
    assert not any(f.get("kind") == "field_gate" for f in off["furniture"])
    assert len(off["furniture"]) == len(spec["furniture"]) - 1         # the rest of the furniture stands
    assert spec["fences"] and any(f.get("kind") == "field_gate" for f in spec["furniture"])   # spec not changed


def test_fence_and_gate_entries_carry_their_switch():
    spec = _spec()
    assert all(f["switch"] == "nook_fences" for f in spec["fences"])
    gate = [f for f in spec["furniture"] if f.get("kind") == "field_gate"]
    assert len(gate) == 1 and gate[0]["switch"] == "nook_fences"
    assert "field_gate" in jl.Junction.FURNITURE_KINDS
    fixes = [f for f in CFG["scenery"]["survey_edge_fixes"] if "nook_fences" in str(f.get("switch", ""))]
    assert fixes and any("D" in str(f.get("top", "")) for f in fixes)


def test_raised_painted_kerbs_follow_the_island_switch():
    with open(ROOT / "data/roadside_reference.csv", encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("feature") == "kerb_painted"
                and 59550 <= float(r["station_from_m"]) <= 59700]
    assert {r["side"] for r in rows} == {"L", "R"}
    assert all(r.get("switch") == "nook_island&nook_lane" for r in rows)


def test_boards_start_where_the_film_does():
    d = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))
    rows = [r for r in d["race_day"]["mouth_fixes"]["rows"] if r.get("switch") == "nook_boards"]
    assert len(rows) == 1
    assert rows[0]["value"] == "boards" and float(rows[0]["to_from_m"]) == 59824
