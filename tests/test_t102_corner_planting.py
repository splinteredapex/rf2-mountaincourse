"""T-102: corner planting - the clipped shrub that replaces the six-sided gem, and Governor's hairpin nose."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import corner_planting as cp  # noqa: E402
import hedges_r2  # noqa: E402
from scenery import Mesh, clear_islands  # noqa: E402

P = lambda e, n, z: np.array([e, n, z])  # noqa: E731


def _draw(on, form=None):
    cp.ON[0] = on
    m = Mesh()
    rng = np.random.default_rng(7)
    if form is None:
        hedges_r2._dome(m, P, 10.0, 20.0, 5.0, 1.1, 0.7, rng, (0.6, 0.7, 0.5))
    else:
        cp.clipped_shrub(m, P, 10.0, 20.0, 5.0, 3.0, 0.9, rng, (0.6, 0.7, 0.5), form=form)
    nxt = rng.uniform()
    cp.ON[0] = False
    return m, nxt


def test_switch_off_draws_the_old_dome():
    m, _ = _draw(False)
    assert m.tris == 18 and not m.vn_given


def test_clipped_shrub_draws_the_same_numbers_as_the_dome():
    """Nothing the caller places after a shrub moves: the generator stands where the old dome left it."""
    _, a = _draw(False)
    _, b = _draw(True)
    assert a == b


def test_clipped_shrub_is_round_and_lit_smooth():
    m, _ = _draw(True)
    assert m.tris == 40
    v = np.asarray(m.v)
    assert v[:, 2].max() <= 5.0 + 1.1 + 1e-9                       # no apex above the shrub's height
    assert len(m.vn_given) == len(m.v)                             # every corner carries the generator's normal
    n = np.array([m.vn_given[i] for i in range(len(m.v))])
    assert np.allclose(np.linalg.norm(n, axis=1), 1.0)
    # the side corners' normals point out from the middle (an ellipsoid, not one normal a facet)
    side = v[:, 2] < 5.0 + 0.5
    out = (v[side, :2] - [10.0, 20.0])
    assert ((out * n[side, :2]).sum(axis=1) > 0).all()


def test_tall_form():
    m, _ = _draw(True, form=cp.TALL)
    assert m.tris == 12 * 4 * 2 + 12
    assert np.asarray(m.v)[:, 2].max() <= 8.0 + 1e-9


def test_all_but_clears_only_the_named_material():
    class Lay:
        parts = {}
    for mat in ("race_pad", "board_blue"):
        m = Mesh()
        m.face([P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], np.array([0, -1.0, 0]))
        Lay.parts[("RaceDay_001", mat)] = m
    by = clear_islands(Lay, [(0.5, 0.0, 2.0, ["RaceDay"], cp._AllBut(["race_pad"]))], (0.0, 0.0, 0.0))
    assert by == {"RaceDay": 1}
    assert not Lay.parts[("RaceDay_001", "race_pad")].f and Lay.parts[("RaceDay_001", "board_blue")].f


def test_config():
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert sc["corner_planting_t102"] is True
    items = {x["name"]: x for x in yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]}
    nose = items["Governor's Bridge hairpin nose (T-102)"]
    pillar = np.array(items["Governor's Bridge pillar"]["point"], float)
    pad = np.array(nose["pad"]["at"], float)
    # the block stands clear of the pillar island's own RaceDay clearing (config/course.yaml road.islands: 1.5 + 1.0 m)
    half_diag = np.hypot(nose["pad"]["length_m"], nose["pad"]["depth_m"]) / 2
    assert np.linalg.norm(pad - pillar) - half_diag > 2.5
    # the hedge clear does not reach the pillar, nor back along the bank before the boards begin
    cl = nose["clear"][0]
    assert np.linalg.norm(np.array(cl["at"]) - pillar) > cl["radius_m"] + 1.0
    row = items["Cronk-ny-Mona clipped conifers behind the wall (T-102)"]
    assert row["type"] == "clipped_row" and row["form"] == "tall" and len(row["points"]) == 5


def test_set_switch():
    cp.set_switch({"corner_planting_t102": True})
    assert cp.ON[0]
    cp.set_switch({})
    assert not cp.ON[0]
