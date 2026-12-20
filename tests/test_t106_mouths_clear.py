"""T-106 (19 Dec 2026): walls, hedges, banks and fences drawn across side-road mouths (the edges-on-tarmac triage of the
0.40.4/0.40.5 laps, docs/walls-on-pad-triage.md groups A and B). scenery.mouths_clear_t106 switches junction_fixes entries
with four new keys (scenery._t106_piece / _t106_cut): clear_edges, road_m, shift_m, turn_deg; and three drops. false = 0.40.5."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

SW = "mouths_clear_t106"


def _scenery_cfg():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


class Fake:
    pass


def _fix(c, st, side):
    from scenery import Scenery
    f = Fake()
    f.c = c
    return Scenery._junction_fix(f, float(st), side)


def test_switch_on_and_entries_carry_it():
    c = _scenery_cfg()
    assert c[SW] is True
    # T-010 slice 2 replaces the 13,432 L entry by one with turn_deg while scenery.mouths_t010_2 is on (both name SW)
    mine = [e for e in c["junction_fixes"]["entries"] if SW in str(e.get("switch")).split("&")
            and "mouths_t010_2" not in str(e.get("switch")).split("&")]
    assert sorted((e["side"], e["at_m"]) for e in mine) == [
        ("L", 13432), ("L", 14309), ("L", 30885), ("L", 30896), ("L", 52421), ("L", 58326),
        ("R", 1198), ("R", 12247), ("R", 32526), ("R", 38847)]
    for e in mine:
        assert e["enabled"] is True and e["why"]
        assert e.get("drop") or e.get("clear_edges") or e.get("road_m") or e.get("turn_deg")


def test_fixes_find_their_mouths_in_lap_and_section_stations():
    c = _scenery_cfg()
    # lap stations (0.40.5 junctions) and the section builds' (map stations, 2-6 m later)
    for st, side in ((13432, "L"), (13436, "L"), (12247, "R"), (12249, "R"),
                     (32526, "R"), (32531, "R"), (52421, "L"), (52427, "L")):
        hit = _fix(c, st, side)
        assert hit is not None and hit.get("switch") in (SW, SW + "&mouths_t010_2") and hit.get("clear_edges"), (st, side)
    for st, side in ((14309, "L"), (14312, "L"), (30885, "L"), (30889, "L"), (30896, "L"), (30900, "L")):
        assert _fix(c, st, side).get("drop") is True, (st, side)
    assert _fix(c, 1198, "R")["road_m"] == 6 and _fix(c, 58332, "L")["road_m"] == 5
    r = _fix(c, 38847, "R")
    assert r["turn_deg"] == 35 and r["shift_m"] == -5 and r["mouth_from_m"] == 38838 and r["mouth_to_m"] == 38846
    assert _fix(c, 52421, "L")["clear_edges"] == ["fence_wire"]
    # the other side of the road is not touched
    assert _fix(c, 21949, "R") is None and _fix(c, 14309, "R") is None and _fix(c, 12247, "L") is None


def test_switch_off_restores_0_40_5():
    c = {**_scenery_cfg(), SW: False}
    for st, side in ((13432, "L"), (14309, "L"), (12247, "R"), (30885, "L"), (30896, "L"),
                     (32526, "R"), (52421, "L"), (1198, "R"), (58326, "L")):
        assert _fix(c, st, side) is None, (st, side)
    r = _fix(c, 38847, "R")                       # the T-090 entry again, unturned
    assert r is not None and "turn_deg" not in r and r["mouth_from_m"] == 38838


def _cutter(pieces):
    from scenery import Scenery
    f = Fake()
    f.stats = {}
    f._t106_clear = pieces
    return lambda d, w, mat: Scenery._t106_cut(f, d, w, mat)


def test_cut_stops_an_edge_at_the_named_side_roads_tarmac_only():
    # a service way (3.5 m wide) running north from the origin; a wall along y = 2 crossing it from x = -10 to 10
    way = np.array([[0.0, -1.0], [0.0, 20.0]])
    cut = _cutter([("service", way, None)])
    wall = np.array([[-10.0, 2.0], [10.0, 2.0]])
    pcs = cut(wall, 0.5, "stone_wall")
    assert len(pcs) == 2
    ends = sorted([p[:, 0].max() for p in pcs] + [p[:, 0].min() for p in pcs])
    # the way's half-width 1.75 m plus half the wall's thickness and 5 cm: the gap is about +-2.05 m
    assert -10.01 < ends[0] and -2.3 < ends[1] < -2.0 and 2.0 < ends[2] < 2.3 and ends[3] < 10.01
    # a wall beside the way (its own boundary, 1 m past its edge) is not cut
    assert cut(np.array([[2.9, 0.0], [2.9, 15.0]]), 0.5, "stone_wall") is None
    # far away: nothing
    assert cut(np.array([[50.0, 0.0], [60.0, 0.0]]), 0.5, "stone_wall") is None


def test_cut_keeps_extra_columns_and_honours_the_material_list():
    way = np.array([[0.0, -1.0], [0.0, 20.0]])
    cut = _cutter([("track", way, ("fence_wire",))])
    wall3 = np.array([[-10.0, 2.0, 5.0], [10.0, 2.0, 7.0]])
    assert cut(wall3, 0.5, "stone_wall") is None          # only fences cross this one
    pcs = cut(wall3, 0.06, "fence_wire")
    assert len(pcs) == 2 and all(p.shape[1] == 3 for p in pcs)
    assert abs(pcs[0][0, 2] - 5.0) < 1e-6


def test_road_m_and_turn_deg():
    from scenery import Scenery
    f = Fake()
    f.stats = {}
    # a straight course along x (half width 3 m), a way leaving at 30 degrees to +y from x = 0
    f.pe = np.arange(-50.0, 51.0)
    f.pn = np.zeros_like(f.pe)
    f.le, f.ln = np.zeros_like(f.pe), np.ones_like(f.pe)
    f.te, f.tn = np.ones_like(f.pe), np.zeros_like(f.pe)
    f.half = np.full_like(f.pe, 3.0)
    f.map_offset = lambda i, o: o
    from scipy.spatial import cKDTree
    tree = cKDTree(np.c_[f.pe, f.pn])
    t = np.linspace(0.0, 30.0, 31)
    d = np.c_[t * np.cos(np.radians(30)), 3.0 + t * np.sin(np.radians(30))]
    ed = d[:, 1] - 3.0
    d2, ed2 = Scenery._t106_piece(f, "service", d, ed, [{"road_m": 6}], tree)
    assert abs(np.linalg.norm(d2[-1] - d2[0]) - 6.0) < 1e-6 and len(ed2) == len(d2)
    d3, ed3 = Scenery._t106_piece(f, "service", d, ed, [{"turn_deg": 35}], tree)
    ang = np.degrees(np.arctan2(d3[1, 1] - d3[0, 1], d3[1, 0] - d3[0, 0]))
    assert abs(ang - 65.0) < 2.0 and ed3.mean() > ed.mean()       # steep at the mouth
    assert np.allclose(d3[25:], d[25:])                           # the map's line again past blend_m (20 m)
    d5, _ = Scenery._t106_piece(f, "service", d, ed, [{"shift_m": -5}], tree)
    assert np.allclose(d5[0] - d[0], [-5.0, 0.0]) and np.allclose(d5[25:], d[25:])
    d4, _ = Scenery._t106_piece(f, "track", d, ed, [{"clear_edges": True}], tree)
    assert np.array_equal(d4, d) and f._t106_clear[0][0] == "track" and f._t106_clear[0][2] is None
