"""T-011: pavements from the films' ground-strip survey (pipeline/ground_strip.py, docs/pavements.md)."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import ground_strip  # noqa: E402

COLS = ["station_from_m", "station_to_m", "side", "strip", "width_m", "kerb", "surface", "behind", "film", "t_from_s",
        "t_to_s", "confidence", "status", "notes"]


def _write(tmp_path, rows):
    p = tmp_path / "data" / "gs.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        for r in rows:
            w.writerow({**{c: "" for c in COLS}, **r})
    return p


def _cfg(**kw):
    return {"scenery": {"pavements_film": {"enabled": True, "file": "data/gs.csv", **kw}}}


def test_switch_off_returns_none(tmp_path):
    assert ground_strip.film_strip({"scenery": {"pavements_film": {"enabled": False}}}, tmp_path, np.arange(10.0)) is None
    assert ground_strip.film_strip({"scenery": {}}, tmp_path, np.arange(10.0)) is None


def test_codes_and_widths(tmp_path):
    _write(tmp_path, [
        dict(station_from_m=0, station_to_m=20, side="L", strip="pavement", width_m=1.4, confidence="med"),
        dict(station_from_m=20, station_to_m=40, side="L", strip="verge", width_m=1.0, confidence="med"),
        dict(station_from_m=40, station_to_m=60, side="L", strip="pavement", width_m=0.6, confidence="low"),  # edge strip
        dict(station_from_m=0, station_to_m=60, side="R", strip="unclear", width_m=0, confidence="low"),
    ])
    st = np.arange(0.0, 80.0, 2.0)
    code, width = ground_strip.film_strip(_cfg(min_width_m=0.8), tmp_path, st)
    assert (code[st < 20, 0] == 1).all() and np.allclose(width[st < 20, 0], 1.4)
    assert (code[(st >= 20) & (st < 40), 0] == 2).all()
    assert (code[(st >= 40) & (st < 60), 0] == 2).all()           # narrower than min_width_m: verge
    assert (code[st >= 60, 0] == 0).all()                         # no row: the map rule
    assert (code[:, 1] == 0).all()                                # unclear: the map rule


def test_widen_to_wall_at_back(tmp_path):
    _write(tmp_path, [dict(station_from_m=0, station_to_m=20, side="L", strip="pavement", width_m=1.2, behind="wall",
                           confidence="med"),
                      dict(station_from_m=20, station_to_m=40, side="L", strip="pavement", width_m=1.2, behind="verge",
                           confidence="med")])
    st = np.arange(0.0, 40.0, 2.0)
    cells = {("L", c): ("stone_wall", "2", "") for c in range(4)}  # the wall 2.0 m out
    code, width = ground_strip.film_strip(_cfg(widen_to_edge_max_m=1.0), tmp_path, st, cells)
    assert np.allclose(width[st < 20, 0], 2.0 - 0.15)               # up to the wall, no grass strip
    assert np.allclose(width[st >= 20, 0], 1.2)                     # grass behind: kept at the film's width


def test_columns_move_only_on_film_pavement():
    side = np.array([0.05, 0.5, 2.0, 5.0, 9.0])
    sl = np.tile(side, (4, 1))
    sr = sl.copy()
    code = np.array([[1, 0], [2, 1], [0, 0], [1, 1]], np.int8)
    width = np.array([[1.3, 0], [0, 6.0], [0, 0], [0.6, 1.8]])
    nl, nr = ground_strip.pavement_columns(sl, sr, side, (code, width), 2.0)
    assert np.isclose(nl[0, 2], 1.3) and np.isclose(nl[1, 2], 2.0) and np.isclose(nl[2, 2], 2.0)
    assert np.isclose(nl[3, 2], 0.7)                                # clipped clear of the 0.5 column
    assert np.isclose(nr[1, 2], 4.5)                                # clipped short of the 5 m column
    assert np.allclose(np.delete(nl, 2, axis=1), np.delete(sl, 2, axis=1))


def test_config_switch_on():
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    pf = cfg["scenery"]["pavements_film"]
    assert pf["enabled"] is True and (ROOT / pf["file"]).exists()


def test_survey_file_tiles_each_side():
    rows = list(csv.DictReader((ROOT / "data/ground_strip_survey.csv").open(encoding="utf-8")))
    assert rows and set(rows[0]) == set(COLS)
    for sd in ("L", "R"):
        rs = sorted((float(r["station_from_m"]), float(r["station_to_m"])) for r in rows if r["side"] == sd)
        for (a0, b0), (a1, b1) in zip(rs, rs[1:]):
            assert b0 <= a1 and a0 < b0
        for r in rows:
            assert r["strip"] in ("pavement", "verge", "none", "hard_shoulder", "forecourt", "unclear")
            assert r["status"] in ("SEEN", "ESTIMATED")
            assert r["film"] and r["t_from_s"]


def test_only_a_sure_row_takes_a_map_pavement_away(tmp_path):
    """Coordinator, 19 Dec: one film read across the road is not enough to remove a pavement the map has (Sulby school,
    31,005-31,178 R). Below remove_min_confidence the map rule decides; a film pavement is added at any confidence."""
    _write(tmp_path, [
        dict(station_from_m=0, station_to_m=20, side="R", strip="verge", width_m=1.0, confidence="med"),
        dict(station_from_m=20, station_to_m=40, side="R", strip="none", width_m=0, confidence="high"),
        dict(station_from_m=40, station_to_m=60, side="R", strip="pavement", width_m=0.5, confidence="low"),
        dict(station_from_m=60, station_to_m=80, side="R", strip="pavement", width_m=1.2, confidence="low"),
    ])
    st = np.arange(0.0, 80.0, 2.0)
    code, width = ground_strip.film_strip(_cfg(remove_min_confidence="high"), tmp_path, st)
    assert (code[st < 20, 1] == 0).all(), "a med 'verge' row leaves the map rule to decide"
    assert (code[(st >= 20) & (st < 40), 1] == 2).all(), "a high 'none' row removes"
    assert (code[(st >= 40) & (st < 60), 1] == 0).all(), "a low narrow strip does not remove either"
    assert (code[st >= 60, 1] == 1).all() and np.allclose(width[st >= 60, 1], 1.2), "a low pavement row is still added"
    cfg = yaml.safe_load((ROOT / "config" / "course.yaml").read_text(encoding="utf-8"))
    assert cfg["scenery"]["pavements_film"]["remove_min_confidence"] == "high"


def test_forecourt_paving_switch(tmp_path):
    """Part 2: a forecourt row is a paved strip at its width (Parliament Square); false = no pavement, as the first slice."""
    _write(tmp_path, [dict(station_from_m=0, station_to_m=20, side="L", strip="forecourt", width_m=6.0, confidence="low"),
                      dict(station_from_m=20, station_to_m=40, side="L", strip="forecourt", width_m=0.5, confidence="high")])
    st = np.arange(0.0, 40.0, 2.0)
    code, width = ground_strip.film_strip(_cfg(forecourt_paving=True, max_width_m=4.0), tmp_path, st)
    assert (code[st < 20, 0] == 1).all() and np.allclose(width[st < 20, 0], 4.0)
    assert (code[st >= 20, 0] == 2).all()                           # too narrow to be paving: as before
    code, _ = ground_strip.film_strip(_cfg(forecourt_paving=False, remove_min_confidence="low"), tmp_path, st)
    assert (code[:, 0] == 2).all()
    cfg = yaml.safe_load((ROOT / "config" / "course.yaml").read_text(encoding="utf-8"))
    assert cfg["scenery"]["pavements_film"]["forecourt_paving"] is True


def _row_at(rows, side, s):
    return [r for r in rows if r["side"] == side and float(r["station_from_m"]) <= s < float(r["station_to_m"])]


def test_part2_second_film_rows():
    """Part 2: high means two films agree; the places the first survey had wrong or did not read are read."""
    rows = list(csv.DictReader((ROOT / "data/ground_strip_survey.csv").open(encoding="utf-8")))
    for r in rows:
        if r["confidence"] == "high":
            assert "agree" in r["notes"], f"high row without a second film: {r['station_from_m']} {r['side']}"
    (school,) = _row_at(rows, "R", 31140)                           # Sulby school frontage (logged verge in part 1)
    assert school["strip"] == "pavement" and float(school["width_m"]) >= 0.8
    (qb,) = _row_at(rows, "R", 1930)                                # Quarterbridge exit: footway to the wall
    assert qb["strip"] == "pavement" and float(qb["width_m"]) >= 0.8
    for sd in ("L", "R"):                                           # Douglas, past the car film's end
        assert _row_at(rows, sd, 60000) and _row_at(rows, sd, 60700)


def test_forecourt_min_confidence(tmp_path):
    """After lap 0.40.6: a forecourt row is paved only at forecourt_min_confidence or better; low = every row."""
    _write(tmp_path, [dict(station_from_m=0, station_to_m=20, side="L", strip="forecourt", width_m=6.0, confidence="med"),
                      dict(station_from_m=20, station_to_m=40, side="L", strip="forecourt", width_m=5.0, confidence="high")])
    st = np.arange(0.0, 40.0, 1.0)
    code, _ = ground_strip.film_strip(_cfg(forecourt_paving=True, forecourt_min_confidence="high"), tmp_path, st)
    assert (code[:20, 0] != 1).all() and (code[20:, 0] == 1).all()
    code, _ = ground_strip.film_strip(_cfg(forecourt_paving=True, forecourt_min_confidence="low"), tmp_path, st)
    assert (code[:, 0] == 1).all()
