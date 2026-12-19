"""Piers and gates at openings (T-083, 19 Dec 2026; pipeline/piers_gates.py, tools/lone_piers.py).

Chris, drive of 0.39.1: "Random stone wall columns at side road entrances throughout course not connected to a wall",
"Random brown roadside gates need reviewing", "Review gate on inside of left hand band at Black Hut". On a straight test
road: a held pier stands where a masonry wall meets it, moves onto a wall's free end close by, and is not drawn in the
open; a rule's pier does not end a hedge, a film's named piers may; the pier takes the wall's stone or white. The film
notes decide whether a gate leaf is drawn and what it is made of (the Black Hut's weathered timber gate is not white).
The tool finds a pier with no wall and a gate, on a written OBJ. The switches are on in config/course.yaml.
"""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import piers_gates as pg  # noqa: E402
from scenery import Layer  # noqa: E402
import lone_piers  # noqa: E402


class Sc:
    def __init__(self, logs, c=None):
        self.edge_log = logs
        self.c = {"piers_gates": {"enabled": True}} if c is None else c
        self.stats = {}


def surf(e, n):
    return np.full(len(np.atleast_1d(e)), 100.0)


def P(x, y, z):
    return (x, y, z)


STONE = (np.array([[-20.0, 4.5], [10.0, 4.5]]), 1.2, 0.5, "stone_wall", None, 0.0)
WHITE = (np.array([[40.0, 4.5], [60.0, 4.5]]), 1.0, 0.3, "wall_white", None, 0.0)
HEDGE = (np.array([[80.0, 4.5], [100.0, 4.5]]), 1.8, 1.0, "hedge", None, 0.0)
ARMCO = (np.array([[120.0, 4.0], [140.0, 4.0]]), 0.8, 0.1, "armco", "RaceDay", 0.0)


def pier(sc, x, y, **kw):
    pg.want_pier(sc, x=x, y=y, look=kw.pop("look", "render_white"), h=1.3, z0=-0.1, heading=0.0, layer="Walls",
                 cap=kw.pop("cap", None), src="test", **kw)


def faces(lay, material=None):
    return sum(m.tris for (k, mat), m in lay.parts.items()
               if material is None or mat.split("#")[0] == material)


def run(sc):
    lay = Layer(lambda e, n: 1)
    st = pg.resolve(sc, lay, surf, P)
    return lay, st


def test_pier_against_a_wall_stands_in_the_walls_look():
    sc = Sc([STONE, WHITE])
    pier(sc, 9.5, 4.5)                      # at the stone wall's end
    pier(sc, 50.0, 5.1)                     # against the white wall
    lay, st = run(sc)
    assert st == {"held": 2, "joined": 2, "snapped": 0, "dropped": 0}
    mats = {mat.split("#")[0] for (k, mat) in lay.parts}
    assert "bld_stone" in mats and "bld_render" in mats        # stone_manx and render_white families


def test_pier_moves_onto_a_free_wall_end_or_goes():
    sc = Sc([STONE])
    pier(sc, 11.8, 3.5)                     # 2.1 m off the wall's end at (10, 4.5): onto it
    pier(sc, 12.0, 4.0)                     # the same end, already taken: not drawn
    pier(sc, 30.0, 4.5)                     # open ground, 20 m from any wall: not drawn
    lay, st = run(sc)
    assert st["snapped"] == 1 and st["dropped"] == 2 and st["joined"] == 0


def test_rule_pier_does_not_end_a_hedge_or_a_race_barrier_but_film_piers_may():
    sc = Sc([HEDGE, ARMCO])
    pier(sc, 90.0, 3.6)                     # a rule's pier at a hedge: not drawn
    pier(sc, 130.0, 3.7)                    # by the armco: not a wall
    pier(sc, 95.0, 3.6, film_piers=True)    # the film names piers here: stands
    lay, st = run(sc)
    assert st["dropped"] == 2 and st["joined"] == 1
    assert faces(lay) > 0


def test_caps_and_no_piers_held():
    sc = Sc([STONE])
    pier(sc, 9.0, 4.5, cap="flat")
    lay, st = run(sc)
    assert "bld_concrete" in {mat.split("#")[0] for (k, mat) in lay.parts}
    sc2 = Sc([STONE])
    assert run(sc2)[1]["held"] == 0


def test_switches():
    assert pg.cfg({}) is None and pg.cfg({"piers_gates": False}) is None
    assert pg.cfg({"piers_gates": {"enabled": False}}) is None
    assert pg.part({"piers_gates": {"enabled": True}}, "piers_need_wall")
    assert not pg.part({"piers_gates": {"enabled": True, "gate_looks": False}}, "gate_looks")
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    v = pg.cfg(c)
    assert v is not None and all(v[k] for k in ("piers_need_wall", "gate_needs_note", "gate_looks", "rule_gates_need_film",
                                                "look_from_wall"))
    assert v["timber_look"] != "pole_wood" and v["post_look"] != "pole_wood"


def test_film_notes_decide_the_leaf_and_its_look():
    # leaf or not
    assert pg.leaf_wanted("metal five-bar gate") and pg.leaf_wanted("")
    for n in ("gap in hedge with grass area under trees", "sandy track into field", "yellow barrier across field entrance",
              "gateway with stone pillars", "stone gate piers with pyramid caps"):
        assert not pg.leaf_wanted(n), n
    assert pg.names_piers("gateway with stone pillars") and pg.names_piers("gap in wall with stone gateposts")
    # look
    tl = "sill_stone"
    assert pg.gate_look("metal gate with timber posts in fence", tl) == "steel_grey"
    assert pg.gate_look("tall galvanised metal gate in the fence, timber stile post", tl) == "steel_grey"
    # the Black Hut, 47,468 L (2023 onboard 984.5 s): weathered timber, white notices on it
    assert pg.gate_look("timber five-bar gate with white notices, small tarmac pad in front", tl) == tl
    assert pg.gate_look("timber gate between white gateposts", tl) == tl
    assert pg.gate_look("timber rail gate by the white house", tl) == tl
    assert pg.gate_look("white timber gate beside stone gatepost", tl) == "steel_white"
    assert pg.gate_look("white gate and rail", tl) == "steel_white"
    assert pg.gate_look("", tl) == "steel_grey" and pg.gate_look("field gate in stone wall", tl) == "steel_grey"


def test_wall_look():
    assert pg.wall_look("stone_wall_2", "render_white") == "stone_manx"
    assert pg.wall_look("wall_white", "stone_manx") == "render_white"
    assert pg.wall_look("wall_brick", "stone_manx") == "brick_red"
    assert pg.wall_look("hedge", "stone_manx") == "stone_manx"
    assert pg.masonry("stone_wall") and not pg.masonry("hedge") and not pg.masonry("bank") and not pg.masonry("fence_wire")


# ---------------------------------------------------------------- the tool, on a written OBJ
def _box(v, f, c, sx, sy, z0, h):
    x, y = c
    base = len(v)
    for zz in (z0, z0 + h):
        for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            v.append((x + dx * sx / 2, y + dy * sy / 2, zz))
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        f.append([base + a, base + b, base + 4 + b, base + 4 + a])
    f.append([base + 4, base + 5, base + 6, base + 7])


def _write_obj(path, objs):
    with open(path, "w") as fh:
        n = 0
        for name, boxes in objs:
            v, f = [], []
            for b in boxes:
                _box(v, f, *b)
            fh.write(f"o {name}\n")
            for x, y, z in v:
                fh.write(f"v {x} {z} {-y}\n")          # OBJ rows are v x z -y
            fh.write("vt 0.5 0.5\n")
            fh.write(f"usemtl {name.split('_', 2)[2]}\n")
            for fc in f:
                fh.write("f " + " ".join(f"{n + i + 1}/1" for i in fc) + "\n")
            n += len(v)


def test_tool_finds_the_lone_pier_and_the_gate(tmp_path):
    with open(tmp_path / "centreline.csv", "w") as fh:
        fh.write("station_m,x_east,y_north\n")
        for i in range(0, 201):
            fh.write(f"{i}.0,{i}.0,0.0\n")
    _write_obj(tmp_path / "scenery.obj", [
        ("Walls_001_stone_wall", [((5.0, 4.5), 10.0, 0.5, 100.0, 1.2)]),           # a wall 0-10 m, left
        ("Walls_001_bld_stone", [((10.3, 4.5), 0.5, 0.5, 99.9, 1.3),               # a pier at its end
                                 ((60.0, -4.5), 0.5, 0.5, 99.9, 1.3)]),            # a pier in the open, right
        ("Furniture_001_bld_wall", [((120.0, 4.6), 3.8, 0.06, 100.25, 1.05)]),     # a gate leaf, thin and long
    ])
    piers, gates = lone_piers.scan(str(tmp_path))
    assert len(piers) == 2
    by = {round(c["station"]): c for c in piers}
    assert by[10]["joined"] and by[10]["side"] == "L"
    assert not by[60]["joined"] and by[60]["side"] == "R"
    assert len(gates) == 1 and gates[0]["kind"] == "five_bar" and abs(gates[0]["station"] - 120) < 1.5


def test_the_films_word_for_the_piers_wins_over_the_walls():
    assert pg.pier_look("timber gate between stone piers") == "stone_manx"
    assert pg.pier_look("white gate pillars") == "render_white"
    assert pg.pier_look("red-painted gate with brick piers in hedge") == "brick_red"
    assert pg.pier_look("metal gate") is None
    sc = Sc([STONE])
    pier(sc, 9.5, 4.5, look="render_white", look_fixed=True)     # "white gate pillars" by a stone wall: stays white
    lay, st = run(sc)
    mats = {mat.split("#")[0] for (k, mat) in lay.parts}
    assert "bld_render" in mats and "bld_stone" not in mats
