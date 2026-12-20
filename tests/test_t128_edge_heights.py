"""T-128 (20 Dec 2026): edges drawn too tall or closed - contested class-high hedges, clipped hedges, the word "trees",
ivy in places, and the QA's stations read off both films (scenery.edge_heights_t128; pipeline/edge_heights.py;
docs/hedges.md "T-128")."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import edge_heights as eh  # noqa: E402
import hedges_r2  # noqa: E402

PARTS = ("contested", "clipped", "trees_word", "ivy_in_places", "fixes")
ON = {"edge_heights_t128": {"enabled": True, **{p: {"enabled": True} for p in PARTS}}}


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def _survey(tmp_path, rows):
    p = tmp_path / "roadside_survey.csv"
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["station_from_m", "station_to_m", "side", "kind", "value", "height", "setback", "notes",
                    "confidence", "film", "t_from_s", "t_to_s", "placed"])
        for r in rows:
            w.writerow(r)
    eh._READS.clear()
    return p


def test_parts_off_unless_asked():
    assert eh.settings({}) is None
    assert eh.settings({"edge_heights_t128": {"enabled": False, "contested": {"enabled": True}}}) is None
    for p in PARTS:
        assert eh.part({"edge_heights_t128": {"enabled": True}}, p) is None
        assert eh.part({"edge_heights_t128": {p: {"enabled": True}}}, p) is not None
    assert eh.edge_fixes({}) == []
    assert eh.ivy_share({}, "dry stone, ivy in places") == 1.0
    assert eh.run_height({}, "x.csv", "L", [1], ["video_2023"], "hedge", "high", "tall hedge", "", 3.0, False, True, 2.3) is None


def test_config_on_after_banks_r2_with_comments():
    c = _course()
    s = c["scenery"]["edge_heights_t128"]
    assert s["enabled"] is True
    for p in PARTS:
        assert s[p]["enabled"] is True, p
    keys = list(c["scenery"])
    assert keys.index("edge_heights_t128") > keys.index("banks_r2")
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    i = text.index("  edge_heights_t128:\n")
    assert i < text.index("\nsections:")
    block = text[text.rindex("# T-128 (20 Dec", 0, i):i]
    assert "false" in block and "MEASURED" in block


def test_contested_lowers_only_where_every_other_film_reads_lower(tmp_path):
    p = _survey(tmp_path, [
        [100, 200, "L", "edge", "hedge", "high", "1", "dense hedge and trees", "high", "video_2023", "", "", ""],
        [100, 200, "L", "edge", "sod_bank", "low", "1", "low grass bank", "high", "video_car2022", "", "", ""],
        [100, 200, "L", "edge", "hedge", "mid", "1", "hedge", "med", "video_harrison", "", "", ""],
        [100, 200, "R", "edge", "hedge", "high", "1", "dense hedge and trees", "high", "video_2023", "", "", ""],
        [100, 200, "R", "edge", "hedge_bank", "high", "1", "tall hedge", "high", "video_car2022", "", "", ""],
    ])
    cells = list(range(10, 20))
    out = eh.run_height(ON, p, "L", cells, ["video_2023"] * 10, "hedge", "high", "dense hedge and trees", "", 3.0,
                        False, True, 2.3)
    assert out is not None and out[1] == "contested" and 1.6 < out[0] < 2.0
    # another film agrees it is tall: kept
    assert eh.run_height(ON, p, "R", cells, ["video_2023"] * 10, "hedge", "high", "dense hedge and trees", "", 3.0,
                         False, True, 2.3) is None


def test_never_touches_stated_heights_fixes_or_other_classes(tmp_path):
    p = _survey(tmp_path, [
        [100, 200, "L", "edge", "hedge", "high", "1", "hedge", "high", "video_2023", "", "", ""],
        [100, 200, "L", "edge", "sod_bank", "low", "1", "bank", "high", "video_car2022", "", "", ""],
    ])
    cells = list(range(10, 20))
    films = ["video_2023"] * 10
    assert eh.run_height(ON, p, "L", cells, films, "hedge", "high", "hedge about 2.5 m", "", 2.5, True, False, 2.3) is None
    assert eh.run_height(ON, p, "L", cells, films, "hedge", "high", "hedge", "@2.5@", 2.5, False, False, 2.3) is None
    assert eh.run_height(ON, p, "L", cells, [None] * 10, "hedge", "high", "hedge", "", 2.3, False, False, 2.3) is None
    assert eh.run_height(ON, p, "L", cells, films, "hedge", "mid", "hedge", "", 1.15, False, False, 2.3) is None
    assert eh.run_height(ON, p, "L", cells, films, "stone_wall", "high", "wall", "", 1.8, False, False, 1.8) is None


def test_clipped_and_trees_word(tmp_path):
    p = _survey(tmp_path, [[100, 200, "L", "edge", "hedge", "high", "1", "x", "high", "video_2023", "", "", ""]])
    cells, films = [10, 11], ["video_2023"] * 2
    out = eh.run_height(ON, p, "L", cells, films, "hedge", "high", "clipped hedge, houses behind", "", 2.3, False, False, 2.3)
    assert out is not None and out[1] == "clipped" and out[0] < 2.1
    assert eh.run_height(ON, p, "L", cells, films, "hedge", "high", "tall clipped hedge", "", 2.3, False, False, 2.3) is None
    out = eh.run_height(ON, p, "L", cells, films, "hedge", "high", "hedge and trees", "", 3.0, False, True, 2.3,
                        strip=hedges_r2.strip_placed)
    assert out == (2.3, "trees_word")
    assert eh.run_height(ON, p, "L", cells, films, "hedge", "high", "tall hedge and trees", "", 3.0, False, True, 2.3,
                         strip=hedges_r2.strip_placed) is None


def test_ivy_in_places():
    assert eh.ivy_share(ON, "dry stone, ivy in places") == 0.2
    assert eh.ivy_share(ON, "ivy-covered wall") == 1.0


def test_fixes_cover_the_qa_stations_and_are_sourced():
    import scenery
    c = _course()["scenery"]
    fx = eh.edge_fixes(c)
    assert fx
    for f in fx:
        assert f["value"] in scenery.SURVEY_EDGE, f
        assert f["side"] in ("L", "R") and float(f["from_m"]) < float(f["to_m"])
        assert "SEEN" in f["why"]
    for st, side in ((16800, "R"), (16800, "L"), (4850, "L"), (4850, "R"), (21740, "R"), (19010, "R"), (37171, "L"),
                     (40390, "R"), (34115, "L")):
        assert any(f["side"] == side and float(f["from_m"]) <= st <= float(f["to_m"]) for f in fx), (st, side)
    # films first: an edge the films show is not removed, only the drive and the gate gap are open
    opened = [f for f in fx if scenery.SURVEY_EDGE[f["value"]] is None]
    assert all(float(f["to_m"]) - float(f["from_m"]) <= 10 for f in opened)


def test_hooked_into_the_survey_edges():
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    assert "edge_heights.edge_fixes(self.c)" in src and "edge_heights.run_height(" in src
    assert "edge_heights.ivy_share(" in (ROOT / "pipeline/hedgerow.py").read_text(encoding="utf-8")
