"""T-121: no FarWoods cut-out cards on parkland and pasture the films show (scenery.parkland_far_woods_t121)."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import horizon  # noqa: E402


def _lap():
    rows = list(csv.DictReader(open(ROOT / "data/course_centreline.csv", encoding="utf-8")))
    cl = np.array([(float(r["easting"]), float(r["northing"])) for r in rows])
    st = np.array([float(r["station_m"]) for r in rows])
    return cl, st


def _point(cl, st, station, side, off):
    i = int(np.argmin(np.abs(st - station)))
    t = cl[min(i + 1, len(cl) - 1)] - cl[max(i - 1, 0)]
    t = t / np.hypot(*t)
    left = np.array([-t[1], t[0]])
    p = cl[i] + left * off * (1 if side == "L" else -1)
    return p[0], p[1]


def _cfg():
    return (yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"])["parkland_far_woods_t121"]


def test_switch_ships_on_within_cutout_reach():
    pk = _cfg()
    hz = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["horizon"]
    assert pk["enabled"] is True
    assert 0 < pk["within_m"] <= hz["near_flanks"]["cutout_within_m"]


def test_k_tree_field_is_open_on_the_left_only():
    cl, st = _lap()
    f = horizon.parkland_open_mask(ROOT, cl, st, _cfg())
    pts = [_point(cl, st, s, side, off) for s, side, off in
           ((35752, "L", 200), (35900, "L", 180), (36050, "L", 250),     # the K tree's field: open
            (35900, "L", 360),                                          # beyond within_m: kept
            (35900, "R", 200),                                          # the right side names no parkland
            (20000, "L", 200))]                                         # elsewhere: kept
    m = f(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]))
    assert m.tolist() == [True, True, True, False, False, False]


def test_a_row_naming_woods_vetoes_parkland():
    # 9,394-9,480 R (2022 car film): "parkland grass and tall conifers behind" names conifers: the woods stay
    cl, st = _lap()
    f = horizon.parkland_open_mask(ROOT, cl, st, _cfg())
    e, n = _point(cl, st, 9440, "R", 150)
    assert not f(np.array([e]), np.array([n]))[0]


def test_trees_back_does_not_count_as_woods_here():
    # the 2023 film's trees_back row at 35,809-36,061 L ("parkland oaks and sycamores in pasture") keeps
    # film_open_mask from clearing the field; the parkland mask clears it
    cl, st = _lap()
    e, n = _point(cl, st, 35900, "L", 150)
    fo = horizon.film_open_mask(ROOT, cl, st, {"within_m": 160, "window_m": 60})
    fp = horizon.parkland_open_mask(ROOT, cl, st, _cfg())
    assert not fo(np.array([e]), np.array([n]))[0]
    assert fp(np.array([e]), np.array([n]))[0]


def test_block_sits_after_banks_r2():
    # appended at the end of `scenery:` (other blocks may follow it after merges): after banks_r2, inside scenery
    keys = list(yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"])
    assert keys.index("parkland_far_woods_t121") > keys.index("banks_r2")
