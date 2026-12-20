"""T-090: walls the films show at the pavement that the 0.40 laps drew 5-10 m back (the stray gate piers that used to
count as the wall went with T-083).

MEASURED on the 0.40.2 lap (staging-0.40 build/lap) and section builds: at every cell the wall at the pavement stopped at
the rule mouth (7 m + spread) of a mapped service way or track that sits 5-10 m from the opening the films show, so the
10 m bin's nearest wall was a garden or mapped wall behind. scenery.walls_at_pavement_t090 moves five mouths to the
films' openings and drops two (config/course.yaml junction_fixes). docs/piers-and-gates.md (T-090)."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

SW = "walls_at_pavement_t090"


def _scenery_cfg():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def _fix(c, st, side):
    from scenery import Scenery

    class Fake:
        pass

    f = Fake()
    f.c = c
    return Scenery._junction_fix(f, float(st), side)


def test_switch_on_and_entries_carry_it():
    c = _scenery_cfg()
    assert c[SW] is True
    # T-106 split the 38,847 R entry in two (switches "walls_at_pavement_t090&!mouths_clear_t106" and "...&mouths_clear_t106")
    mine = [e for e in c["junction_fixes"]["entries"] if SW in str(e.get("switch")).split("&")]
    assert sorted(set((e["side"], e["at_m"]) for e in mine)) == [
        ("L", 17757), ("L", 24621), ("R", 13764), ("R", 15450), ("R", 15461), ("R", 38833), ("R", 38847)]
    for e in mine:
        assert e["enabled"] is True and e["why"]
        assert e.get("drop") is True or "mouth_from_m" in e or "mouth_to_m" in e


def test_fixes_find_their_mouths_in_lap_and_section_stations():
    c = _scenery_cfg()
    # lap stations (0.40 junctions.csv) and a section build's (map stations, 2-5 m later here)
    want = {(15450, "R"): "drop", (15454, "R"): "drop", (15461, "R"): 15462, (15464, "R"): 15462,
            (38833, "R"): "drop", (38838, "R"): "drop", (38847, "R"): 38838, (38852, "R"): 38838}
    for (st, side), w in want.items():
        hit = _fix(c, st, side)
        assert hit is not None and SW in str(hit.get("switch")).split("&"), (st, side)
        if w == "drop":
            assert hit.get("drop") is True, (st, side)
        else:
            assert hit.get("mouth_from_m") == w and not hit.get("drop"), (st, side)
    assert _fix(c, 13764, "R")["mouth_to_m"] == 13762
    assert _fix(c, 17757, "L")["mouth_from_m"] == 17761
    assert _fix(c, 24621, "L")["mouth_to_m"] == 24617
    # the other side of the road and Lheaney Road (38,833 L) are not touched
    assert _fix(c, 38833, "L") is None and _fix(c, 15450, "L") is None


def test_switch_off_restores_the_map_mouths():
    c = {**_scenery_cfg(), SW: False}
    for st, side in ((15450, "R"), (15461, "R"), (13764, "R"), (17757, "L"), (24621, "L"), (38833, "R"), (38847, "R")):
        assert _fix(c, st, side) is None, (st, side)
