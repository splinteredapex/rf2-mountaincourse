"""T-062: Signpost Corner's shield row as boards hung on the timber fence (scenery.signpost_boards_on_fence), and the
Ballacraine Hotel's fence drawn once, as the 2023 air fence, not merged with the 2025 boards row
(scenery.ballacraine_honda_fence, race_day.mouth_fixes)."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def _course_text():
    return (ROOT / "config/course.yaml").read_text(encoding="utf-8")


def _keys(it):
    sw = it.get("switch")
    return [str(k) for k in (sw if isinstance(sw, list) else [sw] if sw else [])]


def _landmark(name):
    lms = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
    return next(e for e in lms if e.get("name") == name)


def test_switches_on_with_their_comments():
    txt = _course_text()
    sc = yaml.safe_load(txt)["scenery"]
    for key in ("signpost_boards_on_fence", "ballacraine_honda_fence"):
        assert sc[key] is True
        i = txt.index(f"  {key}: true")
        comment = txt[txt.rindex(f"# {key} (T-062", 0, i):i]
        assert "false =" in comment


def test_signpost_boards_replace_the_blocks():
    old = _landmark("Signpost Corner, shield blocks")
    new = _landmark("Signpost Corner, shield boards on the fence")
    assert _keys(old) == ["signpost_shields", "!signpost_boards_on_fence"]
    assert _keys(new) == ["signpost_shields", "signpost_boards_on_fence"]
    assert new["type"] == "block_run" and new["side"] == old["side"] == "R"
    assert new["station_ref"] == old["station_ref"]
    assert new["images"] == old["images"] and new["looks"] == old["looks"]
    # thin boards, their back at the fence's face (4.00-4.08 m from the edge in the 0.39.0 lap)
    assert float(new["d"]) <= 0.15
    back = float(new["beyond_edge_m"]) + float(new["d"])
    assert 4.0 <= back <= 4.1
    assert float(new["beyond_edge_m"]) > float(old["beyond_edge_m"])


def test_signpost_fence_row_is_where_the_boards_hang():
    rows = list(csv.DictReader((ROOT / "data/roadside_survey.csv").open(encoding="utf-8")))
    a, b = _landmark("Signpost Corner, shield boards on the fence")["station_ref"]
    fence = [r for r in rows if r.get("side") == "R" and r.get("value") == "fence_timber"
             and float(r["station_from_m"]) <= a and float(r["station_to_m"]) >= b - 5]
    assert fence, "the timber fence row behind the boards has gone: the boards would hang on nothing"


def _ballacraine_fix(fixes):
    return [e for e in fixes.get("rows") or [] if e.get("film") == "video_harrison" and e.get("side") == "L"
            and e.get("value") == "boards" and float(e["from_m"]) == 12285]


def test_ballacraine_boards_row_dropped_behind_its_switch():
    import raceday
    entry = _ballacraine_fix(yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))
                             ["race_day"]["mouth_fixes"])
    assert len(entry) == 1 and entry[0]["drop"] is True and entry[0]["switch"] == "ballacraine_honda_fence"
    # the row it matches is in the race-day survey
    rows = list(csv.DictReader((ROOT / "data/raceday_survey.csv").open(encoding="utf-8")))
    hit = [r for r in rows if r["film"] == "video_harrison" and r["side"] == "L" and r["value"] == "boards"
           and abs(float(r["station_from_m"]) - 12285) <= 0.5 and abs(float(r["station_to_m"]) - 12311) <= 0.5]
    assert len(hit) == 1
    try:
        raceday.set_switches({"ballacraine_honda_fence": True})
        out, n = raceday.apply_row_fixes(hit, {"rows": raceday.mouth_fixes().get("rows")})
        assert out == [] and n == 1
        raceday.set_switches({"ballacraine_honda_fence": False})
        assert not _ballacraine_fix(raceday.mouth_fixes())
        out, n = raceday.apply_row_fixes(hit, {"rows": raceday.mouth_fixes().get("rows")})
        assert len(out) == 1 and n == 0
    finally:
        raceday.set_switches({})
