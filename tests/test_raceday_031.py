"""0.31 race-day changes: sheets by the film row's height, rule boards off where both films show none, the weak race-day
"nobody" (review-v0.29.0 findings 1 and 3, Chris's cards of 14 Dec)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import dressing  # noqa: E402
import raceday  # noqa: E402

CFG = {"enabled": True, "low": 0.7, "mid": 1.1, "high": 1.8, "over_barriers_m": 1.1}


def test_sheet_height_from_row():
    h = dressing.Dressing.sheet_height
    assert h("plain blue sheeting over barriers in front of shop", "mid", CFG) == 1.1
    assert h("plain blue sheeting on fence at kerb", "high", CFG) == 1.8
    assert h("blue sheeting about 1.4 m on fence", "mid", CFG) == 1.4
    assert h("blue sheeting, verge about 3 m wide", "low", CFG) == 0.7       # a width is not a height


def _rd(rows):
    rd = raceday.RaceDay(ROOT / "no-such-dir")
    for r in rows:
        a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        rd.rows.append({"notes": "", "setback": "", "height": "", **r, "a": a, "b": b,
                        "q": raceday.RANK.get((r["film"], r["confidence"]), 0)})
    return rd


def row(a, b, side, kind, value, conf, film, notes=""):
    return {"station_from_m": a, "station_to_m": b, "side": side, "kind": kind, "value": value, "confidence": conf,
            "film": film, "notes": notes}


def test_clear_cells_needs_both_films_confident():
    rd = _rd([row(100, 200, "L", "barrier", "none", "high", "video_2023"),
              row(100, 150, "L", "barrier", "none", "med", "video_harrison"),
              row(150, 200, "L", "barrier", "unclear", "low", "video_harrison"),
              row(170, 180, "L", "barrier", "banner", "high", "video_2023")])
    c = rd.clear_cells()
    assert ("L", 12) in c                       # both films none
    assert ("L", 16) not in c                   # the race-day film out of frame: weak, kept
    assert ("L", 17) not in c                   # a banner seen
    assert ("R", 12) not in c
    assert ("L", 16) in rd.clear_cells(extra=[(160, 169, "L")])
    assert ("L", 12) not in rd.clear_cells(keep=[(120, 129, "B")])


def test_weak_empty_only_where_every_race_day_row_is_caveated():
    rd = _rd([row(0, 50, "R", "people", "none@", "med", "video_harrison", "R out of frame in left-banked frames"),
              row(40, 80, "R", "people", "none@", "med", "video_harrison", "trees and walls"),
              row(0, 80, "L", "people", "none@", "med", "video_2023", "out of frame")])
    w = rd.weak_empty("out of frame")
    assert ("R", 1) in w and ("R", 3) in w
    assert ("R", 4) not in w                    # a clean race-day row covers it too
    assert ("L", 1) not in w                    # the 2023 film's caveat does not count
