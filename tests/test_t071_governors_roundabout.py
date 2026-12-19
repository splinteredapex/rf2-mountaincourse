"""T-071: Governor's Bridge roundabout drawn as a layout of its own (its arms from the landmark ring)."""
import sys
from pathlib import Path

import numpy as np
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import junction_layouts as jl  # noqa: E402
import landmarks  # noqa: E402

NAME = "Governor's Bridge roundabout"


def _specs():
    return {j["name"]: j for j in yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))["junctions"]}


def _landmark():
    items = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
    return next(x for x in items if x.get("name") == NAME)


def _course():
    """A straight synthetic course running north 10.5 m west of the ring's map point (the built line passes about
    there), 7.3 m wide, level at 80 m."""
    lm = _landmark()
    x0, y0 = lm["point"]
    n = np.arange(-200.0, 200.0, 1.0)
    pe, pn = np.full(len(n), x0 - 10.5), y0 + n
    le, ln = np.full(len(n), -1.0), np.zeros(len(n))
    half = np.full(len(n), 3.65)
    z = np.full(len(n), 80.0)
    c = jl.Course(pe, pn, le, ln, half, z, z)
    c.s_map = 59854 + n
    return c


def test_switch_on_and_entry_switched():
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    assert cfg["scenery"]["governors_roundabout_layout"] is True
    sp = _specs()[NAME]
    assert sp["switch"] == "governors_roundabout_layout"
    assert sp["ring"]["landmark"] == NAME
    nook = _specs()["The Nook and Bemahague Road"]
    assert nook["marks"] and all(m["switch"] == "governors_roundabout_layout" for m in nook["marks"])
    off = jl.switched(nook, {"governors_roundabout_layout": False})
    assert not off.get("marks")
    assert jl.switched(nook, {"governors_roundabout_layout": True})["marks"] == nook["marks"]


def test_ring_centre_shared_with_landmark():
    lm = _landmark()
    c = _course()
    x, y, away, k = landmarks.roundabout_centre(c.pe, c.pn, c.le, c.ln, c.half, *lm["point"], lm["radius_m"], lm["clear_m"])
    gap = np.min(np.hypot(c.pe - x, c.pn - y) - c.half)
    assert gap >= lm["radius_m"] + lm["clear_m"] - 0.11


def test_layout_meets_ring_and_keeps_off_course():
    c = _course()
    j = jl.Junction(_specs()[NAME], c, lambda e, n: np.full(np.shape(e), 78.0))
    assert j.ring is not None
    # the pad stops at the ring's outline and never lies on the course
    assert j.pad.intersection(j.ring["poly"]).area < 0.05
    assert j.pad.intersection(c.strip(0, len(c.pe) - 1)).area < 0.05
    for a in j.arms.values():
        assert a.k0 > 0 and abs(a.z0 - j.ring["z"]) < 1e-9          # from the ring, at its level
        assert abs(a.z[a.k0] - j.ring["z"]) < 1e-6
    assert any(i_["stands"] and i_["kind"] == "kerbed" for i_ in j.islands)
    # covers keeps scenery off the ring too; the pad itself does not include it
    x, y = j.ring["centre"]
    assert j.covers(np.array([x]), np.array([y]))[0]
    assert not shapely.contains_xy(j.pad, x, y)


def test_marks_arrow_and_full_width_give_way():
    c = _course()
    sp = dict(_specs()[NAME])
    sp["marks"] = [{"kind": "arrow", "arm": "gov_entry", "s_m": 40.0, "offset_m": 0.0, "shape": "left", "travel": "in"},
                   {"kind": "arrow", "arm": "gov_exit", "s_m": 40.0, "shape": "ahead"},
                   {"kind": "give_way", "arm": "gov_entry", "s_m": 30.0, "travel": "in"}]
    j = jl.Junction(sp, c, lambda e, n: np.full(np.shape(e), 78.0))
    for m in sp["marks"]:
        polys = j._mark_polys(m)
        assert polys and all(p.area > 0.01 for p in polys)
    gw = shapely.unary_union(j._mark_polys(sp["marks"][2]))
    a = j.arms["gov_entry"]
    assert gw.bounds and gw.area > 0.2 * (a.w - 0.6) * 0.9 * 2 * 0.6     # two broken lines across the whole lane


def test_glencrutchery_arm_rejoins_from_ring_without_a_course_mouth():
    """T-071 second part: Glencrutchery Road from the ring to the mini roundabout. It leaves the ring and meets the
    course again (from_ring + rejoins), and `course_contact: false` keeps it from opening a mouth on the course, so the
    course's paint (edge lines, rule give-way lines) is the same with and without it."""
    sp = _specs()[NAME]
    glen = next(a for a in sp["arms"] if a["id"] == "glen")
    assert glen["from_ring"] and glen["rejoins"] and glen["course_contact"] is False
    assert glen["centre_line"] and glen["centre_from_m"] < glen["centre_to_m"]
    assert sp["reach_m"] >= 150                    # the course cut out of the pad as far as the mini roundabout
    c = _course()
    ground = lambda e, n: np.full(np.shape(e), 78.0)  # noqa: E731
    j = jl.Junction(sp, c, ground)
    a = j.arms["glen"]
    assert abs(a.z0 - j.ring["z"]) < 1e-9 and a.k0 > 0
    assert j.pad.intersection(c.strip(0, len(c.pe) - 1)).area < 0.05
    without = jl.Junction({**sp, "arms": [x for x in sp["arms"] if x["id"] != "glen"]}, c, ground)
    rows = lambda jj: jj.contact_rows(c.pe, c.pn, c.le, c.ln, c.half)  # noqa: E731
    assert np.array_equal(rows(j), rows(without))
