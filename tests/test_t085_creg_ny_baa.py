"""T-085: Creg-ny-Baa. The pub's forecourt open (creg_pub_front), the Back Road (B12) as a junction layout
(creg_back_road_layout), the race box and stepped stand on their mapped footprints (creg_race_box_stand)."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import scenery  # noqa: E402

COURSE = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
SC = COURSE["scenery"]
LANDMARKS = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
SWITCHES = ("creg_pub_front", "creg_back_road_layout", "creg_race_box_stand")


def _lm(name):
    return next(e for e in LANDMARKS if e.get("name") == name)


def _layout():
    d = yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))
    return next(j for j in d["junctions"] if j["name"] == "Creg-ny-Baa Back Road")


def test_switches_ship_on():
    for k in SWITCHES:
        assert SC[k] is True, k


def test_back_road_layout():
    j = _layout()
    assert j["enabled"] is not False and j["switch"] == "creg_back_road_layout"
    assert j["type"] == "t_junction" and j["mouth_rows"] == "layout" and j["side_boundaries"] == "none"
    (arm,) = j["arms"]
    assert arm["id"] == "b12" and arm["path"][0] == j["centre"]
    assert arm["kerb_m"] == 0 and 9.0 < arm["stop_m"] < 11.5     # MAP stop node 10.9 m along the B12
    assert {tuple(c["arms"]) for c in j["corners"]} == {("in", "b12"), ("b12", "out")}
    # only the apron is pad: a forecourt pad climbed 2.7 m above the falling course (19 Dec), it is a ground landmark
    assert [a["name"] for a in j["areas"]] == ["apron in front of the corner wall"]
    (wall,) = j["walls"]
    assert wall["look"] == "stone_wall" and wall["height_m"] < 1.2
    # the wall starts after the track's gravel mouth (OSM 526171754, map 55,395-55,401): north of it in latitude
    assert wall["line"][0][0] > 54.20759
    for item in [*j["corners"], *j["areas"], *j["walls"]]:
        assert any(w in item["why"] for w in ("SEEN", "MAP", "ESTIMATED"))


def test_forecourt_walls_not_drawn_only_while_on():
    mba = SC["mapped_barriers_as"]
    for w in ("w908204540", "w908204541"):
        assert mba[w]["as"] == "none" and mba[w]["switch"] == "creg_pub_front"
    assert scenery.switch_on(SC, "creg_pub_front")
    assert not scenery.switch_on({**SC, "creg_pub_front": False}, "creg_pub_front")


def test_edge_fixes_carry_their_switches():
    rows = [r for r in SC["survey_edge_fixes"] if "Creg-ny-Baa" in r.get("why", "") and "T-085" in r["why"]]
    assert {r["switch"] for r in rows} == {"creg_back_road_layout", "creg_pub_front"}
    assert all(r["side"] == "L" and r["value"] == "open_grass" for r in rows)
    # the map's track mouth at the Creg is kept (no drop): it is the gravel apron with the yellow barrier
    assert not any(55380 < e.get("at_m", 0) < 55440 for e in SC["junction_fixes"]["entries"])


def test_landmarks():
    assert _lm("Race box, Creg-ny-Baa")["switch"] == "!creg_race_box_stand"
    box = _lm("Creg-ny-Baa race box")
    assert box["switch"] == "creg_race_box_stand" and box["model"] == "blocks" and box["model_only"]
    stand = _lm("Creg-ny-Baa stepped stand")
    assert stand["switch"] == "creg_race_box_stand" and stand["model"] == "blocks"
    yard = _lm("Creg-ny-Baa, forecourt")
    assert yard["switch"] == "creg_pub_front" and yard["type"] == "ground" and yard["side"] == "L"
    back = _lm("Creg-ny-Baa back range")
    assert back["switch"] == "creg_race_box_stand"
