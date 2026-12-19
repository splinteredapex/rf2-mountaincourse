"""T-071 fourth part: Governor's Bridge. The pillar island's clearing keeps the blue block's looks (road.islands
keep_looks), `when_on` entries in data/junction_layouts.yaml (switches governors_entry_seen and governors_a18_mouth),
the single-row give-way, and `course_contact: false` areas that add tarmac without touching the course's mouth rows."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import junction_layouts as jl  # noqa: E402
import build_track  # noqa: E402

COURSE = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
JL = yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))["junctions"]


def _spec(name):
    return next(j for j in JL if j["name"].startswith(name))


def test_switches_on_by_default():
    sc = COURSE["scenery"]
    assert sc["governors_entry_seen"] is True
    assert sc["governors_a18_mouth"] is True
    isl = next(i for i in COURSE["road"]["islands"] if i["name"] == "Governor's Bridge pillar island")
    keep = isl["keep_looks"]
    assert keep["enabled"] is True and "board_blue" in keep["looks"]


def test_keep_materials_map_looks_to_atlas_materials():
    mats = build_track.island_keep_materials(["board_blue", "score_white"])
    assert "bld_wall" in mats             # the print's ink (scenery CELLS score_white)
    assert any("board_blue" in m for m in mats)


def test_when_on_applies_only_with_switch_on():
    e = {"a": 1, "when_on": [{"switch": "sw", "set": {"a": 2, "b": 3}}]}
    on = jl.when_on(e, {"sw": True})
    off = jl.when_on(e, {"sw": False})
    assert on["a"] == 2 and on["b"] == 3
    assert off["a"] == 1 and "b" not in off
    assert jl.when_on(e, {})["a"] == 2    # a switch not set is on


def test_governors_entry_single_row_when_on():
    g = _spec("Governor's Bridge roundabout")
    arm_on = next(a for a in jl.switched(g, {"governors_entry_seen": True})["arms"] if a["id"] == "gov_entry")
    arm_off = next(a for a in jl.switched(g, {"governors_entry_seen": False})["arms"] if a["id"] == "gov_entry")
    assert arm_on["give_way"]["rows"] == 1
    assert "give_way" not in arm_off
    isl_on = [i for i in jl.switched(g, {"governors_entry_seen": True})["islands"] if i.get("top") == "paving"]
    isl_off = [i for i in jl.switched(g, {"governors_entry_seen": False})["islands"] if i.get("top") == "paving"]
    assert len(isl_on) == len(isl_off) + 1


def test_a18_mouth_area_is_quiet_and_switched():
    n = _spec("The Nook")
    on = jl.switched(n, {"governors_a18_mouth": True})
    off = jl.switched(n, {"governors_a18_mouth": False})
    assert on.get("ring") and not off.get("ring")
    quiet = [a for a in on.get("areas") or [] if a.get("course_contact") is False]
    assert len(quiet) == 1 and len(quiet[0]["polygon"]) >= 4
    assert not [a for a in off.get("areas") or [] if a.get("course_contact") is False]
