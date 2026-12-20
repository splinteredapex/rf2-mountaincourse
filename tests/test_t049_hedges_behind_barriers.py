"""T-049 (19 Dec 2026): hedges, hedge fringes and shrubs kept out of the race barriers' footprints
(scenery.hedges_behind_barriers), and the Conker Fields' edges as the films show them (scenery.conker_edges_t049).
Each behind its own switch; false = lap 0.40.16."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import scenery as sc  # noqa: E402
import hedge_barrier_check as hbc  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
HB = CFG["hedges_behind_barriers"]


class _Lay:
    def __init__(self):
        self.parts = {}

    def mesh(self, name, mat):
        return self.parts.setdefault((name, mat), sc.Mesh())


def _box(m, x0, x1, y0, y1, z0, z1):
    """A closed box: top, bottom and four sides."""
    c = lambda x, y, z: np.array([x, y, z], float)  # noqa: E731
    m.face([c(x0, y0, z1), c(x1, y0, z1), c(x1, y1, z1), c(x0, y1, z1)], normal=(0, 0, 1))
    m.face([c(x0, y0, z0), c(x1, y0, z0), c(x1, y1, z0), c(x0, y1, z0)], normal=(0, 0, -1))
    m.face([c(x0, y0, z0), c(x1, y0, z0), c(x1, y0, z1), c(x0, y0, z1)], normal=(0, -1, 0))
    m.face([c(x0, y1, z0), c(x1, y1, z0), c(x1, y1, z1), c(x0, y1, z1)], normal=(0, 1, 0))


def _scene(side=1.0):
    """A straight road along east (centre line y = 0, half width 3.5 m), an air fence 4.0-4.7 m out on one side (side
    +1 left, -1 right), 1.15 m high, and a hedge whose road face stands inside it, 1.6 m high, rows at 0, 0.4, 0.8, 1.2
    and 1.6 m; its back at 5.3 m."""
    lay = _Lay()
    _box(lay.mesh("RaceDay_001", "air_fence_blue"), 40, 60, *sorted((side * 4.0, side * 4.7)), 0.0, 1.15)
    h = lay.mesh("Hedges_001", "hedge")
    zs = [0.0, 0.4, 0.8, 1.2, 1.6]
    for x in np.arange(30, 70, 2.0):
        for z0, z1 in zip(zs[:-1], zs[1:]):
            for y in (4.3, 5.3):
                h.face([np.array([x, side * y, z0]), np.array([x + 2, side * y, z0]), np.array([x + 2, side * y, z1]),
                        np.array([x, side * y, z1])])
    pe = np.arange(0.0, 101.0)
    pn = np.zeros_like(pe)
    surf = sc.Surface(pe, pn, np.ones_like(pe), np.zeros_like(pe), None, None, None)
    return lay, surf, pe


def _inside(lay):
    """Hedge corners inside the fence's footprint below its top, as tools/hedge_barrier_check.py counts them."""
    V, bar, fol = [], [], {}
    for (name, mat), m in lay.parts.items():
        k = len(V)
        V.extend(np.asarray(m.v, float).tolist())
        for f in m.f:
            ix = [k + i for i in f]
            if name.startswith("RaceDay"):
                bar.append((f"{name}_{mat}", ix))
            else:
                for i in ix:
                    fol[i] = "Hedges_" + mat
    V = np.asarray(V, float)
    tris, H = hbc.footprint(V, bar)
    return hbc.hits(V, tris, H, fol)


def test_switch_on_with_its_margins():
    assert HB["enabled"] is True
    assert CFG["keep_barriers_clear"]["enabled"] is True        # the pass runs with T-042's guard
    for k in ("gap_m", "front_m", "max_push_m", "full_m", "taper_m"):
        assert 0 < float(HB[k]) <= 1.5


@pytest.mark.parametrize("side", [1.0, -1.0])
def test_hedge_goes_behind_the_fence_never_toward_the_road(tmp_path, side):
    lay, surf, pe = _scene(side)
    assert len(_inside(lay)) > 0                               # the base: the hedge's face inside the fence
    before = np.asarray(lay.parts[("Hedges_001", "hedge")].v, float).copy()
    moved = sc.hedges_behind_barriers(lay, surf, pe, (0.0, 0.0, 0.0), tmp_path, HB)
    after = np.asarray(lay.parts[("Hedges_001", "hedge")].v, float)
    assert moved > 0 and _inside(lay) == []
    assert np.all(side * after[:, 1] >= side * before[:, 1] - 1e-9)       # away from the road only
    assert np.allclose(after[:, [0, 2]], before[:, [0, 2]])               # along the road and height kept
    # the face's corners up to full_m over the fence's top are behind its back face; the 1.6 m top leans over it
    low = (before[:, 2] <= 1.15 + float(HB["full_m"]) + 1e-9) & (before[:, 0] > 40.5) & (before[:, 0] < 59.5) & \
        (np.abs(before[:, 1]) < 4.75)
    assert np.all(np.abs(after[low, 1]) >= 4.7 + float(HB["gap_m"]) - 1e-6)
    top = (before[:, 2] > 1.55) & (np.abs(before[:, 1]) < 4.75) & (before[:, 0] > 40.5) & (before[:, 0] < 59.5)
    assert np.all(np.abs(after[top, 1]) < 4.7)                            # no step in the skyline: the top stays over it
    # away from the fence nothing moves
    far = (before[:, 0] < 39) | (before[:, 0] > 61)
    assert np.allclose(after[far], before[far])
    assert (tmp_path / "barrier_footprint.csv").exists()


def test_switch_off_leaves_the_hedge(tmp_path):
    lay, surf, pe = _scene()
    before = [tuple(v) for v in lay.parts[("Hedges_001", "hedge")].v]
    sc.FOOTPRINT[0] = None
    sc.clear_barrier_faces(lay, surf, np.full(len(pe), 3.5), pe, (0.0, 0.0, 0.0), tmp_path)
    # T-042's own guard (as lap 0.40.16) leaves a face set 0.03 m behind the road face: still inside the footprint
    assert len(_inside(lay)) > 0
    assert not (tmp_path / "barrier_footprint.csv").exists()
    lay2, surf2, _ = _scene()
    sc.FOOTPRINT[0] = dict(HB)
    try:
        sc.clear_barrier_faces(lay2, surf2, np.full(len(pe), 3.5), pe, (0.0, 0.0, 0.0), tmp_path)
    finally:
        sc.FOOTPRINT[0] = None
    assert _inside(lay2) == []
    assert before == [tuple(v) for v in _scene()[0].parts[("Hedges_001", "hedge")].v]


def test_conker_fields_edges():
    assert CFG["conker_edges_t049"] is True
    fx = [f for f in CFG["survey_edge_fixes"] if f.get("switch") == "conker_edges_t049"]
    got = {(f["side"], f["value"]): f for f in fx}
    assert set(got) == {("R", "sod_bank"), ("L", "railings"), ("L", "fence_timber")}
    assert all(f["value"] in sc.SURVEY_EDGE for f in fx)
    r = got[("R", "sod_bank")]
    assert (r["from_m"], r["to_m"]) == (35679, 36016) and r["top"].startswith("1GN") and "@0.9@" in r["top"] and "~1.2~" in r["top"]
    assert "ivy" in r["notes"] and "stone" in r["notes"]
    rl = got[("L", "railings")]
    assert (rl["from_m"], rl["to_m"]) == (35720, 35795) and rl["rail"].startswith("trim_black")
    tf = got[("L", "fence_timber")]
    assert (tf["from_m"], tf["to_m"]) == (35797, 36061) and "rp" in tf["top"]
    # off restores the 2023 rows' edges (the fixes are skipped)
    assert not sc.fix_on({**CFG, "conker_edges_t049": False}, r)
    assert sc.fix_on(CFG, r)


def test_check_tool_reads_a_section_build_layout(tmp_path):
    """tools/hedge_barrier_check.py: the footprint test on an OBJ (a fence and a hedge face inside it)."""
    obj = tmp_path / "scenery.obj"
    lines = []
    box = [(0, 0, 0), (2, 0, 0), (2, 1, 0), (0, 1, 0), (0, 0, 1), (2, 0, 1), (2, 1, 1), (0, 1, 1)]
    for x, y, z in box:                     # OBJ: x east, y up, z = -north
        lines.append(f"v {x} {z} {-y}")
    lines += ["o RaceDay_001_air_fence_blue", "f 1 2 3 4", "f 5 6 7 8"]
    lines += ["v 0.7 0.5 -0.6", "v 1.5 0.5 -0.5", "v 1.5 0.2 -0.5", "o Hedges_001_hedge", "f 9 10 11"]
    obj.write_text("\n".join(lines) + "\n")
    rows, tot = hbc.check(tmp_path)
    assert tot["inside"] == 3 and rows[0]["foliage"] == "Hedges_hedge"


def test_bishopscourt_edges():
    assert CFG["bishopscourt_edges_t049"] is True
    fx = [f for f in CFG["survey_edge_fixes"] if f.get("switch") == "bishopscourt_edges_t049"]
    assert all(f["value"] in sc.SURVEY_EDGE for f in fx)
    got = {(f["side"], f["from_m"]): f for f in fx}
    fence = got[("L", 25176)]
    assert fence["value"] == "fence_timber" and "rp" in fence["top"] and fence["to_m"] == 25194   # open, not a panel
    wall = got[("L", 25194)]
    assert wall["value"] == "stone_wall" and wall["to_m"] == 25313 and "@0.9@" in wall["top"] and "slab" in wall["why"]
    right = [f for f in fx if f["side"] == "R"]
    assert {f["value"] for f in right} == {"stone_wall"}
    # the glen's gate piers (T-112, 25,367 R, 1.4 m apart) stand in the wall's line: the wall stops at each pier
    assert sorted((f["from_m"], f["to_m"]) for f in right) == [(25343, 25365.7), (25368.3, 25386)]
    drops = [d for d in CFG["survey_opening_drops"] if d.get("switch") == "bishopscourt_edges_t049"]
    assert len(drops) == 1 and drops[0]["side"] == "R" and abs(float(drops[0]["at_m"]) - 25365) <= 3
    assert not sc.fix_on({**CFG, "bishopscourt_edges_t049": False}, wall)


def test_newer_film_keeps_look_switch():
    """A newer film's fence row keeps its own look (Bishopscourt 25,176-25,199 L: Harrison's post-and-rail was drawn as a
    solid panel). The code path is guarded by the switch; false = as lap 0.40.16."""
    assert CFG["newer_film_keeps_look"] is True
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    assert 'keep_look_ = bool(self.c.get("newer_film_keeps_look", False))' in src
    assert 'best[(side, c10)] = (cur[0], r["value"], r["height"], r["setback"], "")' in src     # the old path, kept


def test_conker_bank_neat_switch():
    """Round 2 (20 Dec): the Conker Fields' right bank drawn neat (top "N"): no loose plant cards, the stone face full,
    a clipped 1.2 m hedge top, the fence's posts at about 1.4-1.5 m. Off = as lap 0.40.17."""
    nb = CFG["conker_bank_neat_t049"]
    assert nb["enabled"] is True
    assert 0.6 <= nb["stone_share"] <= 0.85 and 1.4 <= nb["post_top_m"] <= 1.6 and 0 < nb["fringe_m"] <= 0.1
    assert 0 < nb["ivy_share"] <= 1 and nb["ivy_top_share"] <= 1
    r = [f for f in CFG["survey_edge_fixes"] if f.get("switch") == "conker_edges_t049" and f["value"] == "sod_bank"][0]
    assert "N" in r["top"] and "G" in r["top"]
    # "N" is read only behind the switch
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    assert 'nb_cfg_ = self.c.get("conker_bank_neat_t049") or {}' in src and 'nb_cfg_.get("enabled", False)' in src
    # no other top flag is "N"
    assert sum(f["top"].count("N") for f in CFG["survey_edge_fixes"] if f.get("top")) == 1


def test_neat_layer_drops_only_the_loose_cards():
    class Lay:
        def __init__(self):
            self.got = []

        def mesh(self, kind, material, e, n, lod=0):
            self.got.append((kind, material))
            return sc.Mesh()
    lay = Lay()
    nl = sc._NeatLayer(lay)
    nl.mesh("Shrubs", "veg_shrubs", 0, 0)
    nl.mesh("Shrubs", "hedge_edge", 0, 0)
    nl.mesh("Hedges", "hedge", 0, 0)
    assert lay.got == [("Shrubs", "hedge_edge"), ("Hedges", "hedge")] and nl.dropped == 1
    nl2 = sc._NeatLayer(lay, every_shrub=True)
    nl2.mesh("Shrubs", "veg_shrubs", 0, 0)
    nl2.mesh("Shrubs", "hedge_edge", 0, 0)
    nl2.mesh("Walls", "bank", 0, 0)
    assert lay.got[-1] == ("Walls", "bank") and nl2.dropped == 2


def test_bishopscourt_round_2():
    """The post-and-rail on its line before 25,176 L (no 2 m jog) and the low wall on to the drive's piers at 25,362 L."""
    assert CFG["bishopscourt_edges_r2_t049"] is True
    fx = [f for f in CFG["survey_edge_fixes"] if f.get("switch") == "bishopscourt_edges_r2_t049"]
    got = {f["value"]: f for f in fx}
    assert set(got) == {"fence_timber", "stone_wall"} and all(f["side"] == "L" for f in fx)
    # the same line and look as the round-1 fence it runs into, and the same wall as the one before it
    r1 = {f["value"]: f for f in CFG["survey_edge_fixes"] if f.get("switch") == "bishopscourt_edges_t049" and f["side"] == "L"}
    assert got["fence_timber"]["to_m"] == r1["fence_timber"]["from_m"] and got["fence_timber"]["setback"] == r1["fence_timber"]["setback"]
    assert got["stone_wall"]["from_m"] == r1["stone_wall"]["to_m"] and got["stone_wall"]["top"] == r1["stone_wall"]["top"]
    assert got["stone_wall"]["to_m"] <= 25362 and "slab" in got["stone_wall"]["why"]
    assert not sc.fix_on({**CFG, "bishopscourt_edges_r2_t049": False}, got["stone_wall"])
