"""T-094 (19 Dec 2026, scenery.objects_off_roads_t094): buildings and parapets off side-road tarmac, each
checked against the films (docs/walls-on-pad-triage.md "What T-094 did"). false = exactly lap 0.40.8."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


KEY = "objects_off_roads_t094"


def _lm():
    return yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]


def _styles_at(ref):
    st = [s for it in _lm() if it.get("type") == "map_bridges" for s in it.get("styles") or []]
    return [s for s in st if abs(float(s["station_ref"]) - ref) <= float(s.get("within_m", 40))]


def _sw(s):
    k = s.get("switch") or []
    return [k] if isinstance(k, str) else list(k)


def test_switch_is_on():
    assert yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"][KEY] is True


def test_ballaugh_runs_end_at_the_mouths():
    first, second = _styles_at(27496)[:2]
    assert KEY in _sw(first) and "ballaugh_bridge_v2" in _sw(first)
    assert KEY not in _sw(second) and second["runs"] == {"L": [27476, 27517], "R": [27495, 27509]}, "false = 0.40.8"
    # SEEN 2023 onboard 564.65 s: the left railing ends before Station Road (mapped mouth from about 27,507 on the lap)
    assert first["runs"]["L"][1] <= 27506 and "L" not in first["flare"]
    # SEEN 2023 564.65 s, car film 1587.9 s: the right wall turns round into Glen Road, not across its mouth
    assert first["runs"]["R"][1] <= 27506 and first["flare"]["R"]["deg"] >= 90
    for k in ("railings", "hoops_m", "bars_m", "kerb_paint", "height_m", "look"):
        assert first[k] == second[k], f"{k} as before"


def test_kirk_michael_right_run_short_of_the_track():
    first, second = _styles_at(21943)[:2]
    assert KEY in _sw(first) and first["runs"] == {"R": [21939, 21945]}, "only the right side changes"
    assert "runs" not in second and KEY not in _sw(second), "false = the map's length, as 0.40.8"


def test_start_tower_moved_behind_one_switch():
    tw = [it for it in _lm() if it.get("name") == "Start straight tower (sponsor front)"]
    assert len(tw) == 2
    on = next(t for t in tw if t["switch"] == KEY)
    off = next(t for t in tw if t["switch"] == "!" + KEY)
    assert off["station_ref"] == 60782 and on["station_ref"] == 10
    same = ("type", "side", "beyond_edge_m", "w", "d", "floors", "look", "roof_look")
    assert all(on[k] == off[k] for k in same)


def test_parliament_square_front_stops_at_the_street():
    import csv
    rows = [r for r in csv.DictReader((ROOT / "data/building_fronts.csv").open(encoding="utf-8"))
            if r["map_id"] == "ea51f461"]
    on = [r for r in rows if r["enabled"] == "fronts_at_pavement_t100&" + KEY]
    off = [r for r in rows if r["enabled"] == "fronts_at_pavement_t100&!" + KEY]
    assert len(rows) == 2 and len(on) == 1 and len(off) == 1
    on, off = on[0], off[0]
    assert off["station_to_m"] == "38238", "false = the T-100 row, as 0.40.8"
    # the one-way street's mapped mouth is at 38,233 L (its tarmac from about 38,232 at the building line)
    assert float(on["station_to_m"]) <= 38231
    same = ("station_from_m", "side", "action", "setback_m", "storeys", "wall", "roof", "roof_shape", "depth_m")
    assert all(on[k] == off[k] for k in same)


def test_switch_terms_read_as_scenery_does():
    import scenery
    assert scenery.switch_on({KEY: True}, "fronts_at_pavement_t100&" + KEY)
    assert not scenery.switch_on({KEY: True}, "fronts_at_pavement_t100&!" + KEY)
    assert scenery.switch_on({KEY: False}, "fronts_at_pavement_t100&!" + KEY)
    assert not scenery.switch_on({KEY: False, "fronts_at_pavement_t100": True}, "fronts_at_pavement_t100&" + KEY)
