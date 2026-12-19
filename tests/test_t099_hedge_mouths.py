"""T-099: hedges standing on a side way's mouth tarmac at the course's edge (1.5-3.5 m past it, where
scenery.hedges_r4.mouth_cut, which acts over 4 m back, leaves them).

MEASURED on the 0.40.2 lap (tools/walls_on_pad.py --kinds Hedges) and section builds: at four places a mapped service
way or track the films show no opening for laid its rule mouth and ribbon under the film's hedge. scenery.hedge_mouths_t099
drops those four mouths (config/course.yaml junction_fixes). docs/hedges.md (T-099)."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

SW = "hedge_mouths_t099"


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
    mine = [e for e in c["junction_fixes"]["entries"] if e.get("switch") == SW]
    assert sorted((e["side"], e["at_m"]) for e in mine) == [("L", 7937), ("L", 56418), ("R", 25300), ("R", 38914)]
    for e in mine:
        assert e["enabled"] is True and e["why"] and e.get("drop") is True


def test_fixes_find_their_mouths_in_lap_and_section_stations():
    c = _scenery_cfg()
    # lap stations (0.40.2 junctions.csv) and the section builds' (h099 sections, 19 Dec)
    for st, side in ((38914, "R"), (38919, "R"), (7937, "L"), (7943, "L"), (25300, "R"), (25304, "R"),
                     (56438, "L"), (56398, "L")):
        hit = _fix(c, st, side)
        assert hit is not None and hit.get("switch") == SW and hit.get("drop") is True, (st, side)


def test_neighbours_untouched():
    c = _scenery_cfg()
    # Barrule Park's south arm (the films' one mouth), the service at 25,373 R, the other side of the road
    for st, side in ((38939, "R"), (38944, "R"), (25373, "R"), (7937, "R"), (38914, "L"), (56438, "R"), (56301, "L")):
        hit = _fix(c, st, side)
        assert hit is None or hit.get("switch") != SW, (st, side)


def test_switch_off_restores_the_maps_mouths():
    c = _scenery_cfg()
    c[SW] = False
    for st, side in ((38914, "R"), (7937, "L"), (25300, "R"), (56438, "L")):
        assert _fix(c, st, side) is None, (st, side)
