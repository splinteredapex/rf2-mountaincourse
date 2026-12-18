"""T-081: the paint of the Signpost mini-roundabout (rows tagged "[Signpost 0.40]", switch markings.signpost_040)."""
import csv
from pathlib import Path

import numpy as np
import yaml

import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import markings  # noqa: E402

ROWS = [r for r in csv.DictReader((ROOT / "data/road_paint_survey.csv").open(encoding="utf-8"))
        if "[Signpost 0.40]" in r["notes"]]


def test_rows_are_drawn_and_mean_what_they_say():
    kinds = {(r["kind"], r["value"]): markings.survey_marking(r) for r in ROWS}
    assert kinds[("give_way", "mini_give_way_line")] == "give_way_mini_course"
    assert kinds[("hatch", "splitter")] == "splitter_centre" and kinds[("hatch", "splitter_rev")] == "splitter_rev_centre"
    assert markings.CENTRE["splitter_centre"] == "splitter" and markings.CENTRE["splitter_rev_centre"] == "splitter_rev"
    # every row is a tagged 2022 car film row (so it is drawn, last, and replaces the 2023 give-way row within 20 m)
    assert ROWS and all(r["film"] == "video_car2022" and "[car2022 paint]" in r["notes"] for r in ROWS)
    # and each is in the additions file too, with its reason
    add = [r for r in csv.DictReader((ROOT / "data/paint_survey_additions.csv").open(encoding="utf-8"))
           if "[Signpost 0.40]" in r["notes"]]
    assert len(add) == len(ROWS) and all("T-081" in r["basis"] for r in add)


def test_give_way_lines_stand_clear_of_the_disc():
    """The course's line is before the disc and the oncoming one beyond it. The disc is the layout's, at map station
    58,905 = lap station 58,899.2 (build/lap/centreline.csv: the two differ by 5.8 m here); 3 m across."""
    disc, r_ = 58899.2, 1.5
    gw = sorted(float(r["station_from_m"]) for r in ROWS if r["kind"] == "give_way")
    assert len(gw) == 2
    assert 2.0 <= (disc - r_) - gw[0] <= 4.0          # SEEN 2022 car film 3,189.0 s: a gap of about one disc width
    assert 2.0 <= gw[1] - (disc + r_) <= 4.5
    hatch = {r["value"]: (float(r["station_from_m"]), float(r["station_to_m"])) for r in ROWS if r["kind"] == "hatch"}
    assert hatch["splitter"][1] == gw[0] and hatch["splitter_rev"][0] >= gw[1]
    none = [r for r in ROWS if r["kind"] == "centre" and r["value"] == "none"]
    assert none and float(none[0]["station_from_m"]) == gw[0] and float(none[0]["station_to_m"]) >= gw[1]


class _Stub(markings.Paint):
    def __init__(self):                               # only what give_way_mini needs
        self.step, self.out = 1.0, []

    def poly(self, mat, pts):
        self.out.append((mat, pts))


def test_one_row_of_blocks_and_no_triangle():
    m = _Stub()
    n = m.give_way_mini(100.0, 0.75, 3.6, +1)
    assert n == len(m.out) == 3          # a stub under 0.35 m at the lane edge is left out
    for mat, pts in m.out:
        f = [p[0] for p in pts]
        o = [p[1] for p in pts]
        assert mat == "line_white" and max(f) == 100.0 and abs(min(f) - 99.65) < 1e-9      # 0.35 m deep, before the line
        assert 0.75 <= min(o) and max(o) <= 3.6 and max(o) - min(o) <= 0.7 + 1e-9
    m2 = _Stub()
    m2.give_way_mini(100.0, -3.6, -0.15, -1)          # the oncoming lane: the blocks lie beyond the station
    assert all(min(p[0] for p in pts) == 100.0 for _, pts in m2.out)


def test_switch_is_documented():
    text = (ROOT / "config/track.yaml").read_text(encoding="utf-8")
    assert yaml.safe_load(text)["markings"]["signpost_040"] is True
    assert "false = the paint of 0.39.1" in text
