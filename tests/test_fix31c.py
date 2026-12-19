"""Fix pass 0.33 (items left open by fd4f138): Handley's backfill, the Ballaugh bench group, Governor's Bridge left
mouth, the hedge in front of the 59,450 R glazed block. Switches in config, rows in data."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import raceday  # noqa: E402
import verdure  # noqa: E402


def _scenery():
    return yaml.safe_load(open(ROOT / "config/course.yaml", encoding="utf-8"))["scenery"]


def _film_rows():
    return list(csv.DictReader(open(ROOT / "data/edge_heights_film.csv", encoding="utf-8")))


def test_switches_default_on():
    sc = _scenery()
    rb = sc["retaining_backfill"]
    assert rb["enabled"] is True and rb["coping"] in ("ground", "level") and rb["shrubs"]["enabled"] is True
    assert sc["film_edge_heights_look"] is True
    assert any(d["at_m"] == 59422 and d["side"] == "R" for d in sc["survey_opening_drops"])
    jf = [e for e in sc["junction_fixes"]["entries"] if e.get("side") == "L" and abs(e["at_m"] - 59997) < 1]
    assert jf and jf[0]["mouth_from_m"] == 60000
    cs = yaml.safe_load(open(ROOT / "config/crowds.yaml", encoding="utf-8"))["film"]["cell_share"]
    assert cs["short_row_keeps"] == 0.5


def test_handleys_row_backfilled():
    rows = [r for r in _film_rows() if r["from_m"] == "19090" and r["side"] == "R"]
    assert rows and float(rows[0]["backfill_m"]) > 0 and rows[0]["enabled"] == "true"


def test_glazed_block_hedge_is_clipped():
    rows = [r for r in _film_rows() if r["side"] == "R" and r["value"] == "hedge" and r.get("look") == "basis"
            and float(r["from_m"]) <= 59425 and float(r["to_m"]) >= 59480]
    assert rows
    tr = verdure.decode(verdure.traits(rows[0]["value"], rows[0]["basis"]))
    assert tr["style"] == "c" and "grass" not in tr["growth"]


def _rd(rows):
    rd = raceday.RaceDay.__new__(raceday.RaceDay)
    rd.rows = []
    rd._people = None
    for r in rows:
        r = dict(r)
        r["a"], r["b"] = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        r.setdefault("q", 4)
        r.setdefault("setback", "")
        r.setdefault("src", "")
        rd.rows.append(r)
    return rd


def _p(a, b, side, value, film="video_2023"):
    return {"kind": "people", "station_from_m": a, "station_to_m": b, "side": side, "value": value, "film": film}


def test_short_sighting_keeps_its_cell_on_a_tie():
    # Ballaugh 28,125-28,131 L: 5 m of a 6 m group row against 5 m of a "none" row of the same film in cell 2812
    rd = _rd([_p(28033, 28125, "L", "none@"), _p(28125, 28131, "L", "group@wall"), _p(28131, 28605, "L", "none@")])
    assert rd.people()[("L", 2812)]["den"] > 0
    # a long row grazing a cell (Union Mills 4,195 R kind): the tie still goes to nobody
    rd = _rd([_p(4150, 4195, "R", "none@"), _p(4195, 4260, "R", "group@pavement")])
    pp = rd.people()
    assert pp[("R", 419)]["den"] == 0 and pp[("R", 420)]["den"] > 0
