"""T-010 slice 2 (19 Dec 2026, branch mouths-2): eight mouths and edges read in the films (docs/walls-on-pad-triage.md
"What T-010 slice 2 did"). Everything behind scenery.mouths_t010_2; false = lap 0.40.10."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

SW = "mouths_t010_2"


def _c(**over):
    return {**yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"], **over}


class Fake:
    pass


def _fix(c, st, side):
    from scenery import Scenery
    f = Fake()
    f.c = c
    return Scenery._junction_fix(f, float(st), side)


def test_switch_on_and_every_entry_names_it():
    c = _c()
    assert c[SW] is True
    jf = [e for e in c["junction_fixes"]["entries"] if SW in str(e.get("switch"))]
    assert sorted((e["side"], e["at_m"]) for e in jf if "!" + SW not in str(e["switch"])) == [
        ("L", 13432), ("L", 19991), ("L", 27510), ("R", 21934), ("R", 37655)]
    sef = [e for e in c["survey_edge_fixes"] if e.get("switch") == SW]
    assert sorted((e["side"], e["from_m"]) for e in sef) == [
        ("L", 13432), ("L", 13450), ("L", 58820), ("L", 58858), ("R", 12190), ("R", 58872)]
    assert [e["at_m"] for e in c["survey_opening_drops"] if e.get("switch") == SW] == [58921]
    assert [e["feature"] for e in c["log_skip_rows"] if e.get("switch") == SW] == ["phone_box"]
    for e in jf + sef:
        assert e["why"]


def test_fixes_meet_their_mouths_in_lap_and_section_stations():
    c = _c()
    assert _fix(c, 21934, "R")["drop"] is True and _fix(c, 21938, "R")["drop"] is True
    assert _fix(c, 21949, "R") is None                     # the bridge's track mouth is not touched
    assert _fix(c, 37655, "R")["drop"] is True and _fix(c, 37659, "R")["drop"] is True
    assert _fix(c, 37647, "R") is None                     # the bungalow's drive stays
    assert _fix(c, 19991, "L")["piers"] is False and _fix(c, 19994, "L")["piers"] is False
    assert _fix(c, 27510, "L")["clear_edges"] == ["stone_wall"] and _fix(c, 27513, "R") is None
    lane = _fix(c, 13432, "L")
    assert lane["turn_deg"] == 14 and lane["clear_edges"] is True and _fix(c, 13436, "L")["turn_deg"] == 14


def test_switch_off_is_lap_0_40_10():
    c = _c(**{SW: False})
    for st, side in ((21934, "R"), (37655, "R"), (19991, "L"), (27510, "L")):
        assert _fix(c, st, side) is None, (st, side)
    lane = _fix(c, 13432, "L")                             # T-106's entry again, unturned
    assert lane["clear_edges"] is True and "turn_deg" not in lane
