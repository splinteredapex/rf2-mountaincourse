"""review-v0.31.0 fixes (crowds, rough verges, edge rows): the sure-empty cells, the sward hand-off, the seated pool,
the new switches in config."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import raceday  # noqa: E402
import rough_verges  # noqa: E402


def _rd(rows):
    rd = raceday.RaceDay.__new__(raceday.RaceDay)
    rd.rows = []
    for r in rows:
        r = dict(r)
        r["a"], r["b"] = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        rd.rows.append(r)
    return rd


def _p(a, b, side, value, film, conf="high"):
    return {"kind": "people", "station_from_m": a, "station_to_m": b, "side": side, "value": value, "film": film,
            "confidence": conf}


def test_sure_empty_needs_both_films_none_high():
    c = raceday.CELL
    rd = _rd([_p(0, 3 * c - 1, "R", "none", "video_2023"), _p(0, 2 * c - 1, "R", "none", "video_harrison"),
              _p(c, c + 5, "R", "few@verge", "video_harrison"),                      # a sighting keeps cell 1 out
              _p(0, 3 * c - 1, "L", "none", "video_2023"), _p(0, 3 * c - 1, "L", "none", "video_harrison", "med")])
    got = rd.sure_empty()
    assert ("R", 0) in got
    assert ("R", 1) not in got and ("R", 2) not in got     # a sighting; 2025 has no row over cell 2
    assert not any(sd == "L" for sd, _ in got)             # 2025 only med
    assert ("R", 0) not in rd.sure_empty(weak={("R", 0)})


def test_lush_hands_the_sward_on_and_thins_clumps():
    cfg = {"scenery": {"verge_strips": {"strips": [{"from": 100, "to": 200, "side": "L", "rough": True}]},
                       "moor_cover": {"patches": [{"from_m": 100, "to_m": 200, "side": "L", "m2": 2.5, "rough": True}]},
                       "rough_verges_survey": {"lush": {"enabled": True, "m2_scale": 1.0,
                                                        "sward": {"enabled": True, "clump_m2_scale": 2.0}}}}}
    p = cfg["scenery"]["moor_cover"]["patches"][0]
    rough_verges.lush(cfg)
    assert p["sward"]["enabled"] and abs(p["m2"] - 5.0) < 1e-9


def test_config_switches_default_on():
    c = yaml.safe_load(open(ROOT / "config/course.yaml", encoding="utf-8"))
    sc = c["scenery"]
    assert sc["rough_verges_survey"]["lush"]["sward"]["enabled"] is True
    assert sc["film_edge_taper"]["wall_top_rail"] is True and sc["film_edge_taper"]["row_ramps"] is True
    assert sc["front_garden_walls"]["top_hedges"] is True
    cr = yaml.safe_load(open(ROOT / "config/crowds.yaml", encoding="utf-8"))
    cap = cr["film"]["cap"]
    assert cap["top_up"]["seen_only"] is True
    assert cap["top_up"]["floor"]["seen_only"] is True and cap["top_up"]["floor"]["obey_cap"] is True
    assert cr["film"]["sure_empty"]["enabled"] is True
    assert cr["people"]["chair_back"]["enabled"] is True


def test_edge_rows_ramp_columns():
    rows = list(csv.DictReader(open(ROOT / "data/edge_heights_film.csv", encoding="utf-8")))
    assert "ramp_in_m" in rows[0] and "ramp_in_h_m" in rows[0]
    h = [r for r in rows if r["from_m"] == "19090" and r["side"] == "R"]
    assert h and h[0]["ramp_in_m"] == "25" and "&" in h[0]["top"]
