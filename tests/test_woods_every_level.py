"""Woods at every Track Detail (15 Dec, horizon.shells_beyond_cards.cards_every_level) and the lap-wide ivy wall rows.
With the far shells cut nearer than the TreesFar crown cards' reach, the cards must draw at every detail level (they
were High and above only, so Medium and Low showed the woods 80-150 m off the road bare). Off gives track.yaml's level;
the ivy wall rows are each tied to a frame and stand on stone_wall survey rows."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import rf2_files as R  # noqa: E402


def _cfg():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def _detail():
    perf = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))["performance"]
    return {**R.DETAIL, **(perf.get("detail") or {})}


def test_switch_on_and_cards_every_level():
    cfg = _cfg()
    sbc = cfg["horizon"]["shells_beyond_cards"]
    assert sbc["enabled"] and sbc["cards_every_level"]["enabled"]
    det = _detail()
    assert det["TreesFar"] == "high"                    # track.yaml keeps its own level
    assert R.cards_detail(det, cfg, ROOT)["TreesFar"] == "low"
    assert R.VIS[R.cards_detail(det, cfg, ROOT)["TreesFar"]] == 32


def test_switch_off_is_as_before():
    cfg = _cfg()
    cfg["horizon"]["shells_beyond_cards"]["cards_every_level"]["enabled"] = False
    assert R.cards_detail(_detail(), cfg, ROOT) == _detail()
    cfg = _cfg()
    cfg["horizon"]["shells_beyond_cards"]["cards_every_level"] = False
    assert R.cards_detail(_detail(), cfg, ROOT) == _detail()


def test_no_shells_cut_no_change():
    cfg = _cfg()
    cfg["horizon"]["shells_beyond_cards"]["enabled"] = False
    cfg["scenery"]["far_tree_cards"]["enabled"] = False
    assert R.cards_detail(_detail(), cfg, ROOT) == _detail()
    # the zones alone (far_tree_cards.clear_shells) also cut shells: the cards then draw at every level too
    cfg["scenery"]["far_tree_cards"]["enabled"] = True
    assert R.cards_detail(_detail(), cfg, ROOT)["TreesFar"] == "low"


def test_never_raises_a_level():
    cfg = _cfg()
    det = {**_detail(), "TreesFar": "low"}
    cfg["horizon"]["shells_beyond_cards"]["cards_every_level"] = {"enabled": True, "detail": "medium"}
    assert R.cards_detail(det, cfg, ROOT)["TreesFar"] == "low"
    det["TreesFar"] = "full"
    assert R.cards_detail(det, cfg, ROOT)["TreesFar"] == "medium"


def test_ivy_wall_rows_on_stone_wall_survey_rows():
    rows = _cfg()["scenery"]["ivy_walls"]["rows"]
    assert {(r["from_m"], r["side"]) for r in rows} >= {(9348, "R"), (4121, "L"), (39115, "R")}
    survey = list(csv.DictReader((ROOT / "data/roadside_survey.csv").open(encoding="utf-8")))
    # a stone wall from scenery.survey_edge_fixes counts as a survey row (15 Dec: the 2022 road-car film's Laurel Bank
    # walls, entered as fixes until that film's rows are merged into the survey)
    survey += [{"side": f["side"], "kind": "edge", "value": f["value"], "station_from_m": f["from_m"], "station_to_m": f["to_m"],
                "notes": f.get("why", "")} for f in _cfg()["scenery"].get("survey_edge_fixes") or []]
    for r in rows:
        assert "s)" in r["why"]                         # tied to a frame time
        hit = [s for s in survey if s["side"] == r["side"] and s["kind"] == "edge" and s["value"] == "stone_wall"
               and float(s["station_from_m"]) <= r["from_m"] and float(s["station_to_m"]) >= r["to_m"]]
        assert hit and any("ivy" in s["notes"].lower() for s in hit), r


def test_union_mills_bridge_left_run():
    cfg = _cfg()
    assert cfg["scenery"]["union_mills_bridge_runs"] is True
    lm = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))
    sty = [s for it in (lm.get("landmarks") or lm.get("items") or []) if isinstance(it, dict)
           for s in (it.get("styles") or []) if s.get("switch") == "union_mills_bridge_runs"]
    assert sty and sty[0]["runs"]["L"] == [4141, 4165]
