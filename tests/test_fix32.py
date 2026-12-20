"""fix32 (15 Dec): texture_budget `on: false` honoured (moor_value), race-day cell share, lush rough verges, gabled bays."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import raceday  # noqa: E402
import rough_verges  # noqa: E402
import texbudget  # noqa: E402


def test_texture_budget_on_false_is_off():
    cfg = yaml.safe_load("texture_budget: {enabled: true, items: {a: {on: false, set: {x.y: 1}}, b: {on: true, set: {x.z: 2}}}}")
    assert True in cfg["texture_budget"]["items"]["a"]          # PyYAML: a bare `on` key is the boolean True
    texbudget.apply(cfg)
    assert "y" not in cfg.get("x", {}) and cfg["x"]["z"] == 2


def test_moor_value_stays_off_in_config():
    cfg = texbudget.load()
    assert "moor_value" not in cfg["materials"]["moor_bank"]


def _rd(rows, cs):
    r = raceday.RaceDay(Path("/nonexistent"))
    for a, b, side, value, conf, film in rows:
        r.rows.append(dict(kind="people", station_from_m=a, station_to_m=b, a=float(a), b=float(b), side=side, value=value,
                           setback="", film=film, confidence=conf, q=raceday.RANK.get((film, conf), 0), src="x", t_from_s="1"))
    raceday._CS.clear()
    raceday._CS.append(cs)
    try:
        return r.people()
    finally:
        raceday._CS.clear()


def test_cell_share_none_row_wins_its_cell():
    rows = [(3858, 4195, "R", "none@", "high", "video_2023"), (4195, 4230, "R", "group@pavement", "med", "video_2023")]
    off = _rd(rows, None)
    on = _rd(rows, {"min_m": 2.0, "none_min_m": 5.0})
    assert off[("R", 419)]["den"] == 2 and on[("R", 419)]["den"] == 0      # 4,190-4,199: the none row covers 5 m of it
    assert on[("R", 420)]["den"] == 2                                      # the group row's own cells stay
    assert ("R", 423) in off and ("R", 423) not in on                      # a row ending on 4,230 no longer claims 423


def test_cell_share_other_film_still_counts():
    rows = [(48, 79, "L", "none@", "med", "video_harrison"), (36, 66, "L", "crowd@wall", "high", "video_2023")]
    on = _rd(rows, {"min_m": 2.0, "none_min_m": 5.0})
    assert on[("L", 6)]["den"] == 3


def test_lush_tints_rough_patches_only():
    cfg = {"scenery": {"rough_verges_survey": {"enabled": False, "lush": {"enabled": True, "tints": {"tussock": [0.9, 1.0, 1.0]},
                                                                            "m2_scale": 0.85, "height_scale": 0.9}},
                       "verge_strips": {"strips": [{"from": 100, "to": 200, "side": "L", "rough": True}]},
                       "moor_cover": {"patches": [{"from_m": 120, "to_m": 180, "side": "L", "m2": 2.5, "tints": {"tussock": [1, 0.9, 0.66]}},
                                                  {"from_m": 120, "to_m": 180, "side": "R", "m2": 2.5}]}}}
    rough_verges.expand(cfg, Path("/nonexistent"))
    p0, p1 = cfg["scenery"]["moor_cover"]["patches"]
    assert p0["lush"] and p0["tints"]["tussock"] == [0.9, 1.0, 1.0] and abs(p0["m2"] - 2.125) < 1e-9
    assert not p1.get("lush") and p1["m2"] == 2.5
    cfg["scenery"]["rough_verges_survey"]["lush"]["enabled"] = False
    assert rough_verges.lush(cfg) == 0


def test_zone_tint_by_side():
    cfg = {"scenery": {"rough_verges_survey": {"lush": {"enabled": True, "ground_tint": [0.9, 1.1, 1.0], "reach_m": 10}},
                       "verge_strips": {"strips": [{"from": 10, "to": 50, "side": "L", "rough": True}]}}}
    pe = np.arange(0.0, 101.0)
    pn = np.zeros_like(pe)
    try:
        assert rough_verges.set_zones(cfg, pe, pn, np.ones_like(pe), np.zeros_like(pe), pe, (0.0, 0.0)) > 0
        t = rough_verges.zone_tint("moor_bank", np.array([[30.0, 5.0], [30.0, -5.0], [80.0, 5.0], [30.0, 30.0]]))
        assert np.allclose(t[0], [0.9, 1.1, 1.0]) and np.allclose(t[1:], 1.0)
        assert rough_verges.zone_tint("grass_verge", np.array([[30.0, 5.0]])) is None
    finally:
        rough_verges.ZONES[0] = None


def test_config_switches_on():
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert sc["rough_verges_survey"]["lush"]["enabled"]
    rng = sc["house_types"]["semi_1930s"]["forms_v031"]["ranges"][0]
    assert rng["bay_gable"] and (rng["from"], rng["to"]) == (400, 565)
    cr = yaml.safe_load((ROOT / "config/crowds.yaml").read_text(encoding="utf-8"))
    assert cr["film"]["cell_share"]["enabled"]
