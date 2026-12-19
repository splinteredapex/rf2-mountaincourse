"""T-007 (18 Dec 2026): visible faults from the 0.36.0 review. Wall ends under hedges (scenery.wall_end_under_hedge),
short far hedge-line runs (horizon.hedge_lines.min_run_m), race barriers at a building's foot
(race_day.survey_barriers.against_buildings), the Swan's barrier row trimmed, Laurel Bank's cutting rows, the
Quarterbridge forecourt and the Ballacraine approach wall rows."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import dressing  # noqa: E402
import horizon  # noqa: E402
import raceday  # noqa: E402
from scenery import wall_end_taper  # noqa: E402


def _yaml(name):
    return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8"))


# ---- wall ends under hedges

WEH = {"enabled": True, "walls": ["stone_wall"], "hedges": ["hedge", "hedge_bank"], "start_share": 0.4, "ramp_m": 6.0}


def _got(*vals):
    return [(4, v, "mid", "1", "") if v else None for v in vals]


def test_wall_end_switch_on():
    c = _yaml("course.yaml")["scenery"]["wall_end_under_hedge"]
    assert c["enabled"] is True and 0 < c["start_share"] < 1 and c["ramp_m"] > 0


def test_wall_after_hedge_starts_low():
    got = _got("hedge", "stone_wall", "stone_wall", "sod_bank")
    t, n = wall_end_taper(WEH, None, got, len(got), 1, 2)
    assert n == 1 and t == (0.4, 1.0, 6.0, 6.0)


def test_wall_between_hedges_both_ends():
    got = _got("hedge_bank", "stone_wall", "hedge")
    t, n = wall_end_taper(WEH, None, got, len(got), 1, 1)
    assert n == 2 and t[0] == 0.4 and t[1] == 0.4


def test_wall_by_opening_or_wall_unchanged():
    got = _got(None, "stone_wall", "stone_wall")
    t, n = wall_end_taper(WEH, None, got, len(got), 1, 1)
    assert n == 0 and t is None
    got = _got("stone_wall", "stone_wall", "open_grass")
    assert wall_end_taper(WEH, None, got, len(got), 1, 1) == (None, 0)


def test_wall_end_keeps_lower_film_taper():
    got = _got("hedge", "stone_wall", "hedge")
    t, n = wall_end_taper(WEH, (0.2, 0.9, 25.0, 6.0), got, len(got), 1, 1)
    assert n == 1 and t == (0.2, 0.4, 25.0, 6.0)        # the row's own lower ramp stands; the other end goes low


# ---- far hedge lines

def test_short_line_runs():
    m = np.zeros((20, 20), bool)
    m[2, 2:4] = True                 # 2 cells: 15 m
    m[10, 1:12] = True               # 11 cells: 82.5 m
    m[15:17, 15:17] = True           # a 2 x 2 clump
    short = horizon.short_line_runs(m, 7.5, 40.0)
    assert short[2, 2] and short[2, 3] and short[15, 15]
    assert not short[10].any()
    assert not horizon.short_line_runs(m, 7.5, 0.0).any()


def test_min_run_on():
    assert float(_yaml("course.yaml")["horizon"]["hedge_lines"]["min_run_m"]) > 0


# ---- race barriers

def test_against_buildings_mask():
    c = _yaml("dressing.yaml")["race_day"]["survey_barriers"]
    st = np.array([12270.0, 12290.0, 12310.0, 12330.0])
    assert dressing.against_buildings_mask(c, st, "L").tolist() == [False, True, True, False]
    assert not dressing.against_buildings_mask(c, st, "R").any()
    off = {**c, "against_buildings": {**c["against_buildings"], "enabled": False}}
    assert not dressing.against_buildings_mask(off, st, "L").any()


def test_swan_row_trimmed():
    fixes = _yaml("dressing.yaml")["race_day"]["mouth_fixes"]
    rows = [r for r in csv.DictReader((ROOT / "data/raceday_survey.csv").open(encoding="utf-8"))
            if r["film"] == "video_harrison" and r["side"] == "R" and r["value"] == "crowd_barrier_yellow"
            and r["station_from_m"] == "38119"]
    assert len(rows) == 1
    out, hit = raceday.apply_row_fixes(rows, fixes)
    assert hit == 1 and out[0]["station_from_m"] == "38217" and out[0]["station_to_m"] == "38263"


# ---- data corrections

def test_laurel_bank_rows_green_bank():
    rows = {(r["station_from_m"], r["station_to_m"], r["side"], r["kind"]): r
            for r in csv.DictReader((ROOT / "data/roadside_survey.csv").open(encoding="utf-8"))}
    import verdure
    for key in (("13708", "13748", "L", "edge"), ("13721", "13745", "L", "edge")):
        r = rows[key]
        assert r["value"] == "sod_bank" and "T-007" in r["notes"]
        assert verdure.rock_code(r["notes"]) in ("k", "p")        # the mossy rock-bank face, not shale


def test_quarterbridge_forecourt_tarmac():
    lms = _yaml("landmarks.yaml")
    lm = next(x for x in lms["landmarks"] if x.get("name") == "Quarterbridge, cafe forecourt kept open")
    assert lm["material"] == "carpark"



def test_ballacraine_approach_wall_wins():
    """12,165-12,211 L: the 2022 car film's rubble wall wins its cells once the late 2023 rows are restationed."""
    import scenery
    cells = scenery.film_edge_cells(ROOT / "data/roadside_survey.csv")
    for c10 in range(1217, 1221):
        assert cells[("L", c10)][0] == "stone_wall", c10
