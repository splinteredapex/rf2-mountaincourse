"""T-056: race-day rows at the opened junction mouths re-placed from the 2023 onboard (config/dressing.yaml
race_day.mouth_fixes), without editing data/raceday_survey.csv."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import raceday  # noqa: E402


def _cfg():
    return yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))["race_day"]


def test_switch_on_and_documented():
    mf = _cfg()["mouth_fixes"]
    assert mf["enabled"] is True
    for e in mf["rows"] + mf.get("add", []):
        assert "SEEN" in e["why"] or "ESTIMATED" in e["why"]


def test_every_fix_matches_exactly_one_row():
    rows = {"raceday": list(csv.DictReader((ROOT / "data/raceday_survey.csv").open(encoding="utf-8"))),
            "edge": list(csv.DictReader((ROOT / "data/roadside_survey.csv").open(encoding="utf-8")))}
    for e in _cfg()["mouth_fixes"]["rows"]:
        src = rows["edge" if e.get("kind") == "edge" else "raceday"]
        _, hit = raceday.apply_row_fixes(src, {"rows": [e]})
        assert hit == 1, e


def test_apply_moves_drops_and_adds():
    rows = [{"station_from_m": "1969", "station_to_m": "1984", "side": "R", "kind": "barrier", "value": "air_fence",
             "setback": "0", "notes": "n", "film": "video_2023", "confidence": "high", "height": "mid", "t_from_s": "57"},
            {"station_from_m": "12306", "station_to_m": "12316", "side": "L", "kind": "barrier", "value": "boards",
             "setback": "0", "notes": "n", "film": "video_2023", "confidence": "med", "height": "mid", "t_from_s": "251"}]
    fx = {"rows": [{"film": "video_2023", "side": "R", "value": "air_fence", "from_m": 1969, "to_m": 1984,
                    "to_from_m": 1948, "to_to_m": 1960},
                   {"film": "video_2023", "side": "L", "value": "boards", "from_m": 12306, "to_m": 12316, "drop": True}],
          "add": [{"side": "R", "value": "boards", "from_m": 12240, "to_m": 12272, "setback": "1", "t_s": 247.8}]}
    out, hit = raceday.apply_row_fixes(rows, fx)
    assert hit == 2 and len(out) == 2
    assert (out[0]["station_from_m"], out[0]["station_to_m"]) == ("1948", "1960")
    assert out[1]["value"] == "boards" and out[1]["film"] == "video_2023" and out[1]["confidence"] == "high"
    assert rows[0]["station_from_m"] == "1969"          # the survey rows themselves are not changed


def test_off_restores_survey_rows():
    rd_off = raceday.RaceDay(ROOT, fixes={})
    rd_on = raceday.RaceDay(ROOT)
    assert rd_off.fixed == 0 and rd_on.fixed >= 10

    def qb_right(rd):
        return [(r["a"], r["b"]) for r in rd.rows if r["kind"] == "barrier" and r["value"] == "air_fence"
                and r["side"] == "R" and r["film"] == "video_2023" and 1900 < r["a"] < 2000]
    assert qb_right(rd_off) == [(1978.0, 1998.0)]      # T-108: the 2023 rows moved with the film anchors (was 1,969-1,984)
    assert qb_right(rd_on) == [(1948.0, 1960.0)]


def test_numeric_setback():
    import dressing
    b = dressing._BackM({"0": 0.25, "1": 0.9})
    assert b.get("1", 0.9) == 0.9 and b.get("9", 0.9) == 9.0 and b.get("", 0.9) == 0.9 and b.get(None, 0.5) == 0.5


def test_extras_paired_old_new():
    ex = _cfg()["survey_barriers"]["extra"]
    new = [e for e in ex if e.get("mouth_fix") == "new"]
    old = [e for e in ex if e.get("mouth_fix") == "old"]
    assert new and old
    assert any(e["from_m"] == 12246 and e["setback"] == "9" for e in new)
