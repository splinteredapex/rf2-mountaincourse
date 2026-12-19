"""Ivy faces on a stone base (15 Dec, after 0.33.0: scenery.ivy_face.stone_base) and the Crosby wall at Old Church Road.
The switch is on and off gives no rows (as 0.33.0); every row is read off a frame (SEEN / ESTIMATED marked); the places
the frames show leaves to the road are not in the file; the film check counts the stone as the hedge's toe."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))


def _rows():
    return list(csv.DictReader((ROOT / "data/ivy_stone_base.csv").open(encoding="utf-8")))


def test_switch_on():
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert sc["ivy_face"]["enabled"] and sc["ivy_face"]["stone_base"]["enabled"]


def test_rows_are_from_frames():
    rows = _rows()
    assert len(rows) >= 4
    for r in rows:
        a, b, h = float(r["from_m"]), float(r["to_m"]), float(r["base_h_m"])
        assert a < b and r["side"] in ("L", "R") and 0.2 <= h <= 1.5
        assert r["basis"].startswith("SEEN") and "ESTIMATED" in r["basis"] and r["film"] and r["t_s"]
    # the frames show ivy and leaves to the road here: no base (1,044 L 33.2-33.4 s; 29,905 R 609.1-610.9 s)
    for r in rows:
        for at, side in ((1060, "L"), (29950, "R"), (30050, "R")):
            assert not (r["side"] == side and float(r["from_m"]) <= at < float(r["to_m"]))


def test_off_gives_no_rows():
    import scenery
    s = scenery.Scenery.__new__(scenery.Scenery)
    s.root = ROOT
    s.c = {"ivy_face": {"enabled": True, "stone_base": {"enabled": False}}}
    assert s._ivy_stone_rows("L") == []
    s.c = {"ivy_face": {"enabled": True, "stone_base": {"enabled": True, "file": "data/ivy_stone_base.csv"}}}
    got = s._ivy_stone_rows("R")
    assert got and all(len(g) == 3 for g in got)


def test_crosby_wall_before_the_mouth():
    rows = list(csv.DictReader((ROOT / "data/edge_heights_film.csv").open(encoding="utf-8")))
    by = {(r["from_m"], r["side"]): r for r in rows}
    assert by[("7503", "L")]["enabled"] == "false"
    assert by[("7490", "L")]["enabled"] == "true" and float(by[("7490", "L")]["height_m"]) == 1.7
    assert by[("7518", "L")]["enabled"] == "true" and float(by[("7518", "L")]["height_m"]) == 0.8
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    fx = [f for f in sc["junction_fixes"]["entries"] if f["at_m"] == 7516 and f["side"] == "L"]
    assert fx and fx[0]["mouth_to_m"] == 7518


def test_film_check_counts_the_stone_toe():
    import film_check
    rng = np.random.default_rng(1)
    # an ivy face 0.6-3.0 m over a stone base 0-0.6 m (sunk 0.2 m), both at 0.5-1.5 m from the road
    n = 200
    gh, oh, zh = np.full(n, "hedge"), rng.uniform(0.5, 1.5, n), np.r_[np.full(20, 0.6), rng.uniform(0.6, 3.0, n - 20)]
    gw, ow, zw = np.full(60, "wall"), rng.uniform(0.56, 1.0, 60), np.r_[np.full(20, -0.2), np.full(20, 0.6), rng.uniform(-0.2, 0.6, 20)]
    g, o, z = np.r_[gh, gw], np.r_[oh, ow], np.r_[zh, zw]
    film_check.HEDGE_STONE_TOE = True
    on = film_check.cell_heights(g, o, z)["hedge"][0]
    film_check.HEDGE_STONE_TOE = False
    off = film_check.cell_heights(g, o, z)["hedge"][0]
    film_check.HEDGE_STONE_TOE = True
    assert on > off + 0.4
    # a wall standing taller than the hedge's foot (a garden wall in front of a hedge) is not its toe
    zw2 = np.r_[np.full(20, -0.2), np.full(40, 1.2)]
    assert film_check.cell_heights(np.r_[gh, gw], o, np.r_[zh, zw2])["hedge"][0] == off
