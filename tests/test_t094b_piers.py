"""T-094 items 4 and 5 (19 Dec 2026; docs/piers-and-gates.md): the last two lone piers of the 0.40.1 lap and the grey
shape behind the Swan.

- piers_gates.final_check: a pier resolve() stood against a logged wall is taken out again when the finished meshes
  have no masonry face within join_m of it (the wall was cut back after the pier stood: 19,995 L, 38,859 L on the
  0.40.1 lap). A pier whose wall is still there stays; a pier's pair partner does not count as its wall.
- piers_gates.pier_over_wall_m: a rule's pier stands at most 0.3 m above the masonry wall it ends.
- swan_canopy_omit: the map's open roof (OSM building=roof) behind the Swan is not drawn.
Switches off = as 0.40.2.
"""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import piers_gates as pg  # noqa: E402
from scenery import Layer  # noqa: E402
from landmark_models import _abox  # noqa: E402

STONE = (np.array([[-20.0, 4.5], [10.0, 4.5]]), 1.0, 0.5, "stone_wall", None, 0.0)
FAR = (np.array([[40.0, 4.5], [60.0, 4.5]]), 1.0, 0.3, "wall_white", None, 0.0)


class Sc:
    def __init__(self, logs, **kw):
        self.edge_log = logs
        self.c = {"piers_gates": {"enabled": True, **kw}}
        self.stats = {}


def surf(e, n):
    return np.full(len(np.atleast_1d(e)), 0.0)


def P(x, y, z):
    return (x, y, z)


def pier(sc, x, y, h=1.7):
    pg.want_pier(sc, x=x, y=y, look="render_white", h=h, z0=0.0, heading=0.0, layer="Walls", cap=None, src="test")


def wall_mesh(lay, x0, x1, y=4.5):
    """A drawn wall's faces (as the finished build has them): a 0.5 m thick box from x0 to x1."""
    _abox(lay, "Walls", "stone_manx", (x0 + x1) / 2, y, 0.0, P, x1 - x0, 0.5, 1.0, 0.0)


def pier_heights(lay):
    out = []
    for m in lay.parts.values():
        for f in m.f:
            z = [m.v[i][2] for i in f]
            out.append(max(z))
    return out


def test_pier_whose_wall_was_cut_back_is_taken_out():
    sc = Sc([STONE, FAR])
    pier(sc, 9.6, 4.5)                     # at the logged stone wall's end
    pier(sc, 50.0, 5.0)                    # against the logged white wall
    lay = Layer(lambda e, n: 1)
    st = pg.resolve(sc, lay, surf, P)
    assert st["joined"] == 2
    wall_mesh(lay, -20.0, 9.3)             # the stone wall as drawn; the white wall was cut away after logging
    before = sum(m.tris for m in lay.parts.values())
    assert pg.prune_lone(sc, lay) == 1
    assert sc.stats["piers_gates"]["pruned"] == 1
    after = sum(m.tris for m in lay.parts.values())
    assert before - after == 10            # one pier's 4 sides and top, 2 triangles each
    # what is left near x = 50 is nothing
    for m in lay.parts.values():
        used = {i for f in m.f for i in f}
        assert all(abs(m.v[i][0] - 50.0) > 1.0 for i in used)


def test_pair_partner_is_not_a_wall_and_switch_off_keeps_everything():
    sc = Sc([FAR])
    pier(sc, 45.0, 5.0)
    pier(sc, 45.6, 5.0)                    # the other pier of the pair, touching
    lay = Layer(lambda e, n: 1)
    pg.resolve(sc, lay, surf, P)
    assert pg.prune_lone(sc, lay) == 2     # no drawn wall: the pair does not hold itself up
    sc2 = Sc([FAR], final_check=False)
    pier(sc2, 45.0, 5.0)
    lay2 = Layer(lambda e, n: 1)
    pg.resolve(sc2, lay2, surf, P)
    n2 = sum(m.tris for m in lay2.parts.values())
    assert pg.prune_lone(sc2, lay2) == 0 and sum(m.tris for m in lay2.parts.values()) == n2


def test_pier_height_held_to_the_wall_it_ends():
    sc = Sc([STONE])
    pier(sc, 9.6, 4.5, h=1.7)              # wall 1.0 m: pier 1.3 m
    lay = Layer(lambda e, n: 1)
    pg.resolve(sc, lay, surf, P)
    assert abs(max(pier_heights(lay)) - 1.3) < 1e-6
    sc2 = Sc([STONE], pier_over_wall_m=None)
    pier(sc2, 9.6, 4.5, h=1.7)
    lay2 = Layer(lambda e, n: 1)
    pg.resolve(sc2, lay2, surf, P)
    assert abs(max(pier_heights(lay2)) - 1.7) < 1e-6


def test_switches_on_in_config():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    v = pg.cfg(c)
    assert v["final_check"] is True and float(v["pier_over_wall_m"]) == 0.3
    assert c["swan_canopy_omit"] is True
    lms = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
    names = [e.get("name") for e in lms]
    i = names.index("Parliament Square, open roof behind the Swan (right; not drawn)")
    e = lms[i]
    assert e["omit"] is True and e["switch"] == "swan_canopy_omit" and e["area_m2"] == [90, 100]
    # it comes before the ranges entry, so it claims the 96 m2 outline first (and the ranges take it when it is off)
    assert i < names.index("Parliament Square, ranges behind the Swan (right)")


def test_a_film_pier_is_spared_by_the_final_check():
    """0.40.4 (the check of the 0.40.3 lap): final_check took out the 21 piers a film names. A pier held with
    film_piers stays when no masonry wall is left beside it; final_check_spares_film: false = pruned, as 0.40.3."""
    def build(**kw):
        sc = Sc([FAR], **kw)
        pg.want_pier(sc, x=50.0, y=5.0, look="render_white", h=1.4, z0=0.0, heading=0.0, layer="Walls", cap=None,
                     src="test", film_piers=True)
        pier(sc, 45.0, 5.0)                # a rule's pier beside it
        lay = Layer(lambda e, n: 1)
        pg.resolve(sc, lay, surf, P)
        return sc, lay
    sc, lay = build()
    assert pg.prune_lone(sc, lay) == 1 and sc.stats["piers_gates"]["spared_film"] == 1
    used = {round(m.v[i][0]) for m in lay.parts.values() for f in m.f for i in f}
    assert 50 in used and 45 not in used
    sc2, lay2 = build(final_check_spares_film=False)
    assert pg.prune_lone(sc2, lay2) == 2
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert pg.cfg(c)["final_check_spares_film"] is True
