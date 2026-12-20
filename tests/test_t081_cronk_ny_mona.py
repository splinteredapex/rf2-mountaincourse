"""T-081: Johnny Watterson's Lane at Cronk-ny-Mona (layout "Cronk-ny-Mona", scenery switch cronk_ny_mona_layout; the
course's paint, rows tagged "[Cronk-ny-Mona 0.40]", switch markings.cronk_ny_mona_040)."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import markings  # noqa: E402
import scenery  # noqa: E402

PAINT = list(csv.DictReader((ROOT / "data/road_paint_survey.csv").open(encoding="utf-8")))
NEW = [r for r in PAINT if "[Cronk-ny-Mona 0.40]" in r["notes"]]
OLD = [r for r in PAINT if "[before Cronk-ny-Mona 0.40]" in r["notes"]]


def _layout():
    d = yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))
    return next(j for j in d["junctions"] if j["name"] == "Cronk-ny-Mona")


def test_layout_data():
    j = _layout()
    assert j["enabled"] and j["switch"] == "cronk_ny_mona_layout"
    assert j["mouth_rows"] == "layout" and j["side_boundaries"] == "none"
    (arm,) = j["arms"]
    assert arm["id"] == "jwl" and arm["path"][0] == j["centre"]
    # the give-way line lies beyond the course's edge (half width 3.65 m) and before the refuge island
    assert 3.65 < arm["give_way_m"] < 8.0 and arm["centre_from_m"] >= 11.5
    (isl,) = j["islands"]
    assert isl["kind"] == "kerbed" and isl["bollards"][0]["kind"] == "keep_left" and "race_day" not in isl
    assert {tuple(c["arms"]) for c in j["corners"]} == {("in", "jwl"), ("jwl", "out")}
    # the lamp stands beyond the corner's fillet (on the footway, not on the pad: feet_on_pad, 19 Dec)
    assert all(f["s_m"] > 12 for f in j["furniture"])
    for item in [*j["corners"], *j["islands"], *j["areas"], *j["furniture"]]:
        assert any(w in item["why"] for w in ("SEEN", "MAP", "ESTIMATED"))


def test_layout_switch_and_its_fixes_are_documented():
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    sc = yaml.safe_load(text)["scenery"]
    assert sc["cronk_ny_mona_layout"] is True
    assert "false = the 0.39.1 junction" in text
    fixes = [f for f in sc["survey_edge_fixes"] if f.get("switch") == "cronk_ny_mona_layout"]
    assert [f["value"] for f in sorted(fixes, key=lambda f: f["from_m"])] == ["open_grass", "stone_wall", "hedge"]
    # contiguous, lap stations, round the lane's mouth (lap 58,354-58,378)
    fixes.sort(key=lambda f: f["from_m"])
    assert all(a["to_m"] == b["from_m"] for a, b in zip(fixes, fixes[1:]))
    assert fixes[0]["from_m"] < 58354 and fixes[0]["to_m"] >= 58378
    drops = [d for d in sc["survey_opening_drops"] if d.get("switch") == "cronk_ny_mona_layout"]
    assert drops and drops[0]["at_m"] == 58387 and drops[0]["side"] == "R"
    types = [t for t in sc["house_types"]["semi_1930s"]["forms_v031"]["types"] if t.get("switch") == "cronk_ny_mona_layout"]
    assert len(types) == 2 and sum(t["type"] == "bungalow" for t in types) == 2
    rng = [r for r in sc["house_types"]["semi_1930s"]["forms_v031"]["ranges"] if isinstance(r, dict) and r.get("switch") == "cronk_ny_mona_layout"]
    assert rng and rng[0]["as_bungalow"] and rng[0]["side"] == "R"


def test_opening_drop_follows_its_switch():
    d = {"at_m": 58442, "side": "R", "switch": "cronk_ny_mona_layout"}
    assert scenery.fix_on({}, d) and scenery.fix_on({"cronk_ny_mona_layout": True}, d)
    assert not scenery.fix_on({"cronk_ny_mona_layout": False}, d)
    assert scenery.fix_on({}, {"at_m": 1}) and not scenery.fix_on({}, {"at_m": 1, "enabled": False})


def test_paint_rows_tagged_and_drawn():
    assert NEW and all(r["film"] == "video_car2022" and "[car2022 paint]" in r["notes"] for r in NEW)
    assert all(markings.survey_marking(r) for r in NEW)
    add = [r for r in csv.DictReader((ROOT / "data/paint_survey_additions.csv").open(encoding="utf-8"))
           if "[Cronk-ny-Mona 0.40]" in r["notes"]]
    assert len(add) == len(NEW) and all("T-081" in r["basis"] and "SEEN" in r["basis"] for r in add)
    # the replaced rows are the 2023 film's, all within the junction's stretch, and none is also a new row
    assert len(OLD) == 10 and all(r["film"] == "video_2023" and 58200 <= float(r["station_from_m"]) <= 58520 for r in OLD)  # T-108: 58,250 before the anchors
    assert not any("[Cronk-ny-Mona 0.40]" in r["notes"] for r in OLD)
    # no give-way line on the course's right edge past the lane any more: the one the 2023 film put at 58,442 is retired
    assert any(r["kind"] == "give_way" and r["station_from_m"] == "58365" for r in OLD)   # T-108: 58,442 before the anchors
    assert not any(r["kind"] == "give_way" for r in NEW)
    hatch = sorted((float(r["station_from_m"]), float(r["station_to_m"])) for r in NEW if r["kind"] == "centre"
                   and r["value"] == "hatch")
    assert hatch[-1][0] < 58400 and hatch[-1][1] <= 58445          # the second island where the 2022 film has it


def _rows(on):
    """markings.Paint.rows() on a stub scene: which tagged rows it keeps with the switch on or off."""
    class Sc:
        work = ROOT
        root = ROOT
        st = __import__("numpy").arange(58000.0, 58700.0, 1.0)
        s_map = None
        to_new = None

    p = markings.Paint.__new__(markings.Paint)
    p.sc, p.c, p.step, p.stats = Sc(), {"cronk_ny_mona_040": on, "use_paint_survey": True}, 1.0, {}
    out = p.rows()
    notes = [r.get("notes") or "" for _, r, _ in out] if out and isinstance(out[0], tuple) else \
        [r.get("notes") or "" for r in out]
    return sum("[Cronk-ny-Mona 0.40]" in n for n in notes), sum("[before Cronk-ny-Mona 0.40]" in n for n in notes)


def test_paint_switch():
    new_on, old_on = _rows(True)
    new_off, old_off = _rows(False)
    assert new_on > 0 and old_on == 0
    assert new_off == 0 and old_off > 0
    text = (ROOT / "config/track.yaml").read_text(encoding="utf-8")
    assert yaml.safe_load(text)["markings"]["cronk_ny_mona_040"] is True
