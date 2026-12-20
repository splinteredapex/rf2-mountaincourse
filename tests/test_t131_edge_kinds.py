"""T-131 (20 Dec 2026): hedges drawn over film rows of another kind - the hedge on a wall, bank or fence that only one
film's note puts there drawn as a low growth, Handley's timber rail
(scenery.edge_kinds_t131; pipeline/edge_kinds.py; docs/hedges.md "T-131")."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import edge_kinds as ek  # noqa: E402

PARTS = ("contested_top", "fixes")
ON = {"edge_kinds_t131": {"enabled": True, "contested_top": {"enabled": True}}}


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
    ek._CELLS.clear()
    return p


def test_parts_off_unless_asked():
    assert ek.settings({}) is None
    assert ek.settings({"edge_kinds_t131": {"enabled": False, "contested_top": {"enabled": True}}}) is None
    for p in PARTS:
        assert ek.part({"edge_kinds_t131": {"enabled": True}}, p) is None
        assert ek.part({"edge_kinds_t131": {p: {"enabled": True}}}, p) is not None
    assert ek.edge_fixes({}) == []
    assert ek.contested_top({}, "x.csv", "R", [1], ["video_2023"], "stone_wall", "stone wall with hedge on top", "h") is None


def test_config_on_after_banks_r2_with_comments():
    c = _course()
    s = c["scenery"]["edge_kinds_t131"]
    assert s["enabled"] is True
    for p in PARTS:
        assert s[p]["enabled"] is True, p
    keys = list(c["scenery"])
    assert keys.index("edge_kinds_t131") > keys.index("banks_r2")
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    i = text.index("  edge_kinds_t131:\n")
    assert i < text.index("\nsections:")
    block = text[text.rindex("# T-131 (20 Dec", 0, i):i]
    assert "false" in block and "SEEN" in block and "ESTIMATED" in block


def test_contested_when_the_other_films_read_the_wall_bare(tmp_path):
    p = _survey(tmp_path, [
        [37250, 37300, "R", "edge", "stone_wall", "mid", "1", "dark slate wall with garden shrubs and hedge above", "high",
         "video_2023", 0, 0, ""],
        [37240, 37310, "R", "edge", "stone_wall", "mid", "1", "grey stone garden walls, houses behind", "high",
         "video_car2022", 0, 0, ""]])
    cells = [3725, 3726, 3727, 3728, 3729]
    got = ek.contested_top(ON, p, "R", cells, ["video_2023"] * 5, "stone_wall", "dark slate wall with hedge above", "h")
    assert got is not None and got["wall_growth_m"] < 1.0 and got["bank_hedge_m"] < 1.3


def test_not_contested_where_another_film_names_growth_or_none_reads(tmp_path):
    p = _survey(tmp_path, [
        [58770, 58840, "R", "edge", "hedge", "high", "0", "hedge ~1.5 m on the wall", "high", "video_car2022", 0, 0, ""],
        [40000, 40050, "R", "edge", "sod_bank", "mid", "1", "grass bank, trees above", "high", "video_car2022", 0, 0, ""]])
    w = ["video_2023"] * 5
    assert ek.contested_top(ON, p, "R", [5877, 5878, 5879, 5880, 5881], w, "stone_wall", "wall with hedge on top", "h") is None
    assert ek.contested_top(ON, p, "R", [4000, 4001, 4002, 4003, 4004], w, "sod_bank", "grass bank with hedge", "G") is None
    # no other film reads the cells: the note stands
    assert ek.contested_top(ON, p, "R", [100, 101], w[:2], "stone_wall", "wall with hedge on top", "h") is None


def test_sure_notes_frames_fixes_and_hedges_are_kept(tmp_path):
    p = _survey(tmp_path, [[1000, 1100, "R", "edge", "rendered_wall", "mid", "1", "white rendered walls with gate pillars",
                            "high", "video_car2022", 0, 0, ""]])
    cells = list(range(100, 110))
    w = ["video_2023"] * 10
    for note in ("white rendered wall ~1 m topped with tall clipped hedge ~1.5 m", "wall with dense hedge above",
                 "rubble wall, hedge ~2 m above", "wall under a tunnel of trees and hedge"):
        assert ek.contested_top(ON, p, "R", cells, w, "rendered_wall", note, "h") is None, note
    assert ek.contested_top(ON, p, "R", cells, w, "rendered_wall", "wall with hedge above", "h~2.0~") is None
    assert ek.contested_top(ON, p, "R", cells, w, "rendered_wall", "wall with hedge above", "h@1.2@") is None
    assert ek.contested_top(ON, p, "R", cells, [None] + w[1:], "rendered_wall", "wall with hedge above", "h") is None
    assert ek.contested_top(ON, p, "R", cells, w, "hedge", "hedge on a wall", "h") is None
    assert ek.contested_top(ON, p, "R", cells, w, "rendered_wall", "plain wall", "W") is None      # no hedge flag
    assert ek.contested_top(ON, p, "R", cells, w, "rendered_wall", "wall with hedge above", "hW") is not None


def test_handleys_rail_fix_seen_and_on_the_right():
    fx = ek.edge_fixes(_course()["scenery"])
    h = [f for f in fx if f["side"] == "R" and float(f["from_m"]) <= 19010 <= float(f["to_m"])]
    assert h and h[0]["value"] == "sod_bank" and "t" in h[0]["top"] and "SEEN" in h[0]["why"]
    for f in fx:
        assert "SEEN" in f["why"] or "ESTIMATED" in f["why"]


def test_scenery_hooks():
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    assert "edge_kinds.contested_top(" in src and "edge_kinds.edge_fixes(" in src
    assert src.count('getattr(self, "_t131_low", None)') == 3
