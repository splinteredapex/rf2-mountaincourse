"""T-117 (20 Dec 2026): objects follow-ups. Each change behind its own switch, default on; off = as lap 0.40.20."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import raceday  # noqa: E402


def _y(name):
    return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8"))


def test_course_switches_on_and_at_end_of_scenery():
    sc = _y("course.yaml")["scenery"]
    assert sc["bray_evf_t117"] is True and sc["crosby_roofs_t117"] is True
    assert set(sc["hand_typed_t117"]) == {"2a1aaa0d", "82058078", "312fa77a", "58a3ee6e"}
    keys = list(sc)
    mine = ["bray_evf_t117", "crosby_roofs_t117", "hand_typed_t117", "milestone11_omit_t117", "victory_annex_t117"]
    i = keys.index(mine[0])
    assert keys[i:i + 5] == mine                      # one block, in order
    assert i > keys.index("banks_r2")                 # at the end of scenery (later tasks append after it; coordinator, 20 Dec)


def test_bray_landmarks_switched_and_claim_petrol_rows():
    lms = _y("landmarks.yaml")
    lms = lms.get("landmarks", lms) if isinstance(lms, dict) else lms
    bray = [e for e in lms if e.get("switch") == "bray_evf_t117"]
    assert len(bray) == 3
    canopy = next(e for e in bray if e.get("model") == "forecourt")
    assert canopy["claims_petrol_rows"] is True
    assert canopy["model_opts"]["brand"] == "evf"
    assert canopy["model_opts"]["brand_opts"]["totem_at"] == "start"
    shop = next(e for e in bray if (e.get("style") or {}).get("kind") == "shop")
    assert shop["style"]["wall"] == "brick_red" and shop["style"]["roof_shape"] == "hipped"


def test_crosby_rows_follow_their_switch():
    rows = [r for r in csv.DictReader((ROOT / "data/building_fronts.csv").open(encoding="utf-8"))
            if r.get("enabled") == "crosby_roofs_t117"]
    assert len(rows) == 5
    assert all(r["roof"] == "slate_grey" for r in rows)


def test_totem_default_unchanged():
    src = (ROOT / "pipeline/street_furniture.py").read_text(encoding="utf-8")
    assert 'b.get("totem_out_m", 2.5)' in src


def test_dressing_t117_block_at_end_of_race_day():
    d = _y("dressing.yaml")
    rd = d["race_day"]
    assert [k for k in rd if k not in ("t129", "t137")][-1] == "t117"          # T-129 and T-137 appended their blocks after it
    t = rd["t117"]
    assert t["enabled"] is True
    assert [59129, "L", 8] in t["scaffold_not"]
    assert t["extra_huts"] == "data/marshal_huts_t117.csv"
    r = t["rows"][0]
    assert (r["film"], r["side"], r["value"], r["from_m"], r["to_m"]) == ("video_2023", "L", "sheeted_fence", 36611, 36636)


def test_milntown_row_moves_with_t117():
    raceday._MF.clear()
    fx = raceday.mouth_fixes()
    raceday._MF.clear()
    row = {"film": "video_2023", "side": "L", "value": "sheeted_fence", "kind": "barrier",
           "station_from_m": "36611", "station_to_m": "36636", "notes": "", "setback": "2"}
    out, hit = raceday.apply_row_fixes([row], fx)
    assert hit == 1
    assert float(out[0]["station_from_m"]) == 36586 and float(out[0]["station_to_m"]) == 36604


def test_survey_rows_the_fixes_name_exist():
    rows = list(csv.DictReader((ROOT / "data/raceday_survey.csv").open(encoding="utf-8")))
    assert any(r["station_from_m"] == "36611" and r["station_to_m"] == "36636" and r["side"] == "L"
               and r["value"] == "sheeted_fence" and r["film"] == "video_2023" for r in rows)
    assert any(r["station_from_m"] == "59129" and r["side"] == "L" and r["value"] == "scaffold" for r in rows)


def test_extra_huts_file_matches_main_header():
    main = (ROOT / "data/marshal_huts.csv").open(encoding="utf-8").readline().strip()
    extra = list(csv.DictReader((ROOT / "data/marshal_huts_t117.csv").open(encoding="utf-8")))
    assert (ROOT / "data/marshal_huts_t117.csv").open(encoding="utf-8").readline().strip() == main
    assert len(extra) == 1 and extra[0]["kind"] == "steel_store" and extra[0]["side"] == "R"
    assert 35060 <= float(extra[0]["station_m"]) <= 35090
    assert extra[0]["seen"] and extra[0]["estimated"]


def test_milestone11_outline_omitted_behind_switch():
    assert _y("course.yaml")["scenery"]["milestone11_omit_t117"] is True
    lms = _y("landmarks.yaml")
    lms = lms.get("landmarks", lms) if isinstance(lms, dict) else lms
    e = next(e for e in lms if e.get("switch") == "milestone11_omit_t117")
    assert e["omit"] is True and e["side"] == "R"
    assert e["station_ref"][0] <= 18340 <= e["station_ref"][1]
    assert e["area_m2"][0] <= 10 <= e["area_m2"][1]
    assert "384" in e["seen"] and "1,084.5" in e["seen"]


def test_victory_annex_drawn_as_the_cafe():
    assert _y("course.yaml")["scenery"]["victory_annex_t117"] is True
    lms = _y("landmarks.yaml")
    lms = lms.get("landmarks", lms) if isinstance(lms, dict) else lms
    e = next(e for e in lms if e.get("switch") == "victory_annex_t117")
    cafe = next(e for e in lms if e.get("name") == "Victory Cafe")
    assert e["building"] == "Rotor Radar Stand-by Set House"
    assert e["style"] == cafe["style"]
