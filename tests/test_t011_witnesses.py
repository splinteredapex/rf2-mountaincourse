"""T-011 part 3 with T-107 item 1: the 360 lap and the map's sidewalk tags as witnesses (pipeline/ground_strip.py
combine(), docs/pavements.md "Part 3")."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import ground_strip as gs  # noqa: E402

COLS = ["station_from_m", "station_to_m", "side", "strip", "width_m", "kerb", "surface", "behind", "film", "t_from_s",
        "t_to_s", "confidence", "status", "notes"]
MCOLS = ["station_from_m", "station_to_m", "side", "tag", "osm_way_id", "name", "highway"]


def _csv(path, cols, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        for r in rows:
            w.writerow({**{c: "" for c in cols}, **r})


def _setup(tmp_path, s_rows, p_rows, m_rows):
    _csv(tmp_path / "data/gs.csv", COLS, s_rows)
    _csv(tmp_path / "data/p.csv", COLS, p_rows)
    _csv(tmp_path / "data/m.csv", MCOLS, m_rows)


def _cfg(witnesses=True, contested=True, narrow=False, **w):
    return {"scenery": {"pavements_film": {
        "enabled": True, "file": "data/gs.csv", "min_width_m": 0.8, "max_width_m": 4.0, "remove_min_confidence": "high",
        "witnesses": {"enabled": witnesses, "lap360_file": "data/p.csv", "map_tags_file": "data/m.csv",
                      "end_margin_m": 20, **w},
        "contested_strip": {"enabled": contested, "max_width_m": 1.3},
        "narrow_strips": {"enabled": narrow, "min_width_m": 0.5, "draw_min_m": 0.6}}}}


def _s(a, b, side, strip, w, conf="med", **kw):
    return dict(station_from_m=a, station_to_m=b, side=side, strip=strip, width_m=w, confidence=conf,
                kerb=kw.get("kerb", "raised"), surface=kw.get("surface", "tarmac"), behind=kw.get("behind", "verge"))


def _m(a, b, side, tag):
    return dict(station_from_m=a, station_to_m=b, side=side, tag=tag, osm_way_id=1)


ST = np.arange(0.0, 400.0, 1.0)


def test_switches_off_is_0408(tmp_path):
    """All three sub-switches false: exactly the part 2 result (two arrays, the same codes and widths)."""
    _setup(tmp_path, [_s(0, 200, "R", "verge", 1.0), _s(200, 400, "R", "pavement", 1.4)],
           [_s(0, 400, "R", "pavement", 1.2)], [_m(0, 400, "R", "yes")])
    off = _cfg(witnesses=False, contested=False, narrow=False)
    res = gs.film_strip(off, tmp_path, ST)
    assert len(res) == 2
    base = {"scenery": {"pavements_film": {k: v for k, v in off["scenery"]["pavements_film"].items()
                                           if k not in ("witnesses", "contested_strip", "narrow_strips")}}}
    b = gs.film_strip(base, tmp_path, ST)
    assert np.array_equal(res[0], b[0]) and np.array_equal(res[1], b[1])


def test_two_witnesses_add_a_footway(tmp_path):
    """A one-film 'verge' row against the 360 lap and the map, both a footway: a footway at the 360 lap's width (T-107's
    right-side runs, e.g. 13,090-14,150 R)."""
    _setup(tmp_path, [_s(0, 400, "R", "verge", 1.0)], [_s(0, 400, "R", "pavement", 1.6)], [_m(0, 400, "R", "yes")])
    code, width, why = gs.film_strip(_cfg(), tmp_path, ST)[:3]
    assert (code[:, 1] == 1).all() and np.allclose(width[:, 1], 1.6)
    assert (why[:, 1] == gs.WHY_ADDED).all()


def test_one_witness_alone_keeps_today(tmp_path):
    """Only the 360 lap says footway (map silent): today's code (the map rule decides here)."""
    _setup(tmp_path, [_s(0, 400, "L", "verge", 1.0)], [_s(0, 400, "L", "pavement", 1.6)], [])
    code, _, why = gs.film_strip(_cfg(), tmp_path, ST)[:3]
    assert (code[:, 0] == 0).all() and (why[:, 0] == gs.WHY_TODAY).all()


def test_map_and_survey_without_a_film_split(tmp_path):
    """The map and the 360 lap disagree, the survey is silent: a split, today's code."""
    _setup(tmp_path, [], [_s(0, 400, "L", "none", 0)], [_m(0, 400, "L", "yes")])
    code, _, _ = gs.film_strip(_cfg(), tmp_path, ST)[:3]
    assert (code[:, 0] == 0).all()


def test_two_films_agree_on_none_remove(tmp_path):
    """Survey (med) and 360 lap both 'no footway': removed (code 2) though one med row alone would not."""
    _setup(tmp_path, [_s(0, 400, "L", "verge", 1.0)], [_s(0, 400, "L", "verge", 1.0)], [_m(0, 400, "L", "yes")])
    code, _, why = gs.film_strip(_cfg(), tmp_path, ST)[:3]
    assert (code[:, 0] == 2).all() and (why[:, 0] == gs.WHY_REMOVED).all()


def test_two_film_row_needs_both_to_flip(tmp_path):
    """A high survey row stands against one contradicting witness; both the 360 lap (med or better) and the map flip it."""
    _setup(tmp_path, [_s(0, 200, "L", "none", 0, "high"), _s(200, 400, "L", "none", 0, "high")],
           [_s(0, 400, "L", "pavement", 1.5)], [_m(0, 200, "L", "yes")])
    code, width, why = gs.film_strip(_cfg(), tmp_path, ST)[:3]
    assert (code[:200, 0] == 1).all() and np.allclose(width[:200, 0], 1.5)
    assert (why[:200, 0] == gs.WHY_OVERRIDE).all()
    assert (code[200:, 0] == 2).all(), "map silent: the two-film row stands"
    _setup(tmp_path, [_s(0, 400, "L", "none", 0, "high")], [_s(0, 400, "L", "pavement", 1.5, "low")],
           [_m(0, 400, "L", "yes")])
    code, _, _ = gs.film_strip(_cfg(), tmp_path, ST)[:3]
    assert (code[:, 0] == 2).all(), "a low 360 row does not override two films"


def test_360_end_does_not_move_a_run_end_alone(tmp_path):
    """The 360 lap's footway ends at 200 (+-20 m: its alignment); the map's way at 230. Inside the 20 m window the map
    decides, so the footway runs to 220 (the window's end), not 200; outside it the two films agree on none."""
    _setup(tmp_path, [_s(0, 400, "R", "verge", 1.0)],
           [_s(0, 200, "R", "pavement", 1.2), _s(200, 400, "R", "verge", 1.0)], [_m(0, 230, "R", "yes")])
    code, _, _ = gs.film_strip(_cfg(), tmp_path, ST)[:3]
    assert (code[:220, 1] == 1).all() and (code[221:, 1] == 2).all()
    # map ends before the 360 lap: the footway ends at the map's way end, not the 360 row's
    _setup(tmp_path, [_s(0, 400, "R", "verge", 1.0)],
           [_s(0, 200, "R", "pavement", 1.2), _s(200, 400, "R", "verge", 1.0)], [_m(0, 190, "R", "yes"),
                                                                               _m(190, 400, "R", "no")])
    code, _, _ = gs.film_strip(_cfg(), tmp_path, ST)[:3]
    assert (code[:190, 1] == 1).all() and (code[190:, 1] == 2).all()


def test_new_footway_never_pushes_a_surveyed_wall(tmp_path):
    """A footway the 0.40.8 build did not draw is narrowed to stand in front of the roadside survey's wall, and not
    drawn where the wall stands at the tarmac (the lap 0.40.6 lesson: walls moved back by a paved cell)."""
    _setup(tmp_path, [_s(0, 400, "L", "verge", 1.0)], [_s(0, 400, "L", "pavement", 1.6)], [_m(0, 400, "L", "yes")])
    cells = {("L", c): ("stone_wall", "1", "") for c in range(20)}           # 1.0 m out
    cells.update({("L", c): ("stone_wall", "0", "") for c in range(20, 40)})  # at the tarmac
    code, width, why = gs.film_strip(_cfg(), tmp_path, ST, cells)[:3]
    assert (code[:200, 0] == 1).all() and np.allclose(width[:200, 0], 1.0 - 0.15)
    assert (code[200:, 0] != 1).all() and (why[200:, 0] == gs.WHY_UNFIT).all()


def test_contested_strip_switch(tmp_path):
    """contested_strip false: an added footway at a read width up to 1.3 m keeps today's code; wider ones stay."""
    _setup(tmp_path, [_s(0, 400, "L", "verge", 1.0)],
           [_s(0, 200, "L", "pavement", 1.2), _s(200, 400, "L", "pavement", 1.8)], [_m(0, 400, "L", "yes")])
    code, width, why = gs.film_strip(_cfg(contested=True), tmp_path, ST)[:3]
    assert (code[:, 0] == 1).all() and (why[:150, 0] == gs.WHY_CONTESTED).all()
    code, _, _ = gs.film_strip(_cfg(contested=False), tmp_path, ST)[:3]
    assert (code[:180, 0] == 0).all() and (code[221:, 0] == 1).all()


def test_narrow_strips_switch(tmp_path):
    """A kerbed tarmac strip 0.5-0.8 m that no film reads as verge: a kerb and a hard strip (0.6 m at least); false =
    grass as before. A film reading verge there vetoes it."""
    s_rows = [_s(0, 200, "R", "pavement", 0.7, "high"), _s(200, 400, "R", "pavement", 0.6, "med")]
    _setup(tmp_path, s_rows, [_s(0, 200, "R", "pavement", 0.6), _s(200, 400, "R", "verge", 0.5)], [])
    code, width, why = gs.film_strip(_cfg(witnesses=True, narrow=True), tmp_path, ST)[:3]
    assert (code[:180, 1] == 1).all() and np.allclose(width[:180, 1], 0.7) and (why[:180, 1] == gs.WHY_NARROW).all()
    assert (code[221:, 1] != 1).all(), "the 360 lap reads verge: no strip"
    code, _ = gs.film_strip(_cfg(witnesses=False, contested=False, narrow=False), tmp_path, ST)[:2]
    assert (code[:200, 1] == 2).all()
    # narrow alone (witnesses off) works from the survey
    code, width, _ = gs.film_strip(_cfg(witnesses=False, narrow=True), tmp_path, ST)[:3]
    assert (code[:, 1] == 1).all() and np.allclose(width[200:, 1], 0.6)


def test_narrow_column_clear_of_half_metre():
    side = np.array([0.05, 0.5, 2.0, 5.0, 9.0])
    sl = np.tile(side, (1, 1))
    code = np.array([[1, 0]], np.int8)
    width = np.array([[0.6, 0]])
    nl, _ = gs.pavement_columns(sl, sl.copy(), side, (code, width), 2.0, min_gap=0.1)
    assert np.isclose(nl[0, 2], 0.6)
    nl, _ = gs.pavement_columns(sl, sl.copy(), side, (code, width), 2.0)
    assert np.isclose(nl[0, 2], 0.7)


def test_config_and_data():
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    pf = cfg["scenery"]["pavements_film"]
    assert pf["witnesses"]["enabled"] is True and pf["contested_strip"]["enabled"] is True
    assert pf["narrow_strips"]["enabled"] is True
    for k in ("lap360_file", "map_tags_file"):
        assert (ROOT / pf["witnesses"][k]).exists()
    rows = list(csv.DictReader((ROOT / pf["witnesses"]["map_tags_file"]).open(encoding="utf-8")))
    assert set(rows[0]) == set(MCOLS)
    assert {r["tag"] for r in rows} <= {"yes", "no", "separate"}
    for sd in ("L", "R"):
        rs = sorted((float(r["station_from_m"]), float(r["station_to_m"])) for r in rows if r["side"] == sd)
        assert sum(b - a for a, b in rs) > 25_000
        for (a0, b0), (a1, b1) in zip(rs, rs[1:]):
            assert a0 < b0 and b0 <= a1 + 1.0
