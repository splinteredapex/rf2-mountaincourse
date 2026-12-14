"""3D race-day life (pipeline/life3d.py, config/crowds.yaml life3d)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))

import life3d  # noqa: E402
from scenery import Mesh  # noqa: E402

P = lambda e, n, z: np.array([e, n, z])  # noqa: E731
UV4 = [(0.5, 0.5)] * 4


def _person(cell, pose="stand", seat=None, lean=None, marshal=False, kid=False):
    m = Mesh()
    o = life3d.Out(m, P, UV4)
    rr = np.random.default_rng(cell)
    F = life3d.Frame((0.0, 0.0, 0.0), (0.0, -1.0))
    if seat == "chair":
        life3d.chair(o, F, (0.9, 0.9, 0.9), white=True)
    life3d.human(o, F, life3d.clothes(cell, rr, marshal=marshal), pose, 0.7 if kid else 1.0, rr, seat=seat, lean=lean, kid=kid)
    return m, o.tris


@pytest.mark.parametrize("pose", sorted(life3d.POSES))
def test_poses_in_budget_and_upright(pose):
    m, tris = _person(5, pose, marshal=pose in ("radio", "flag"))
    assert 280 <= tris <= 600
    z = np.array(m.v)[:, 2]
    assert z.min() > -0.3 and 1.6 < z.max() < 2.1          # feet on the ground, head at adult height
    assert m.tris == tris


def test_seated_lean_kid():
    for kw in ({"seat": "chair"}, {"seat": "ground"}, {"lean": (0.5, 1.05)}, {"kid": True}):
        m, tris = _person(66 if kw.get("seat") else 3, **kw)
        assert 280 <= tris <= 600
        top = np.array(m.v)[:, 2].max()
        assert top < (1.45 if kw.get("seat") or kw.get("kid") else 2.0)


def test_marshal_wears_orange():
    m, _ = _person(85, "stand", marshal=True)
    cols = {tuple(np.round(c, 2)) for c in m.vc}
    assert tuple(np.round(life3d.ORANGE, 2)) in cols


def test_bike_and_front():
    m = Mesh()
    o = life3d.Out(m, P, UV4)
    lean = np.array([0.0, 0.18, 1.0]) / np.hypot(0.18, 1.0)
    for nm in life3d.BIKE_SHAPE:
        n0 = o.tris
        life3d.bike(o, np.zeros(3), np.array([1.0, 0.0, 0.0]), lean, nm, (0.8, 0.1, 0.1))
        assert 150 <= o.tris - n0 <= 400
    n0 = o.tris
    life3d.vehicle_front(o, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), 5.2, 2.0, 1.0, 1.9, 0.8, (1, 1, 1))
    assert 40 <= o.tris - n0 <= 120


def test_tent_size_from_notes():
    assert life3d.tent_size("white gazebo, about 3 x 6 m, behind crowd") == ("gazebo", 6.0, 3.0)
    assert life3d.tent_size("long white marquee about 15 m") == ("marquee", 15.0, 6.0)
    k, L, W = life3d.tent_size("white marquee in field")
    assert (k, L, W) == ("marquee", 9.0, 6.0)
    assert life3d.tent_size("large white marquee or hospitality building")[0] == "gazebo"
    assert life3d.tent_size("blue gazebo behind crowd") == ("gazebo", 3.0, 3.0)


def test_switch_off_leaves_lod_and_grid(monkeypatch):
    monkeypatch.setitem(life3d._CFG, "c", {"enabled": False})
    assert life3d.lod_kinds({"Walls": {"switch_m": 250}}) == {"Walls": {"switch_m": 250}}
    assert life3d.grid({"MoorCover": 40}) == {"MoorCover": 40}
    assert not any(life3d.on(p) for p in life3d.PARTS)
    monkeypatch.setitem(life3d._CFG, "c", {"enabled": True, "switch_m": 40, "grid_m": 60, "people": {"enabled": True}})
    assert life3d.lod_kinds({})["Crowds"]["switch_m"] == 40
    assert life3d.grid({})["Crowds"] == 60
    assert life3d.on("people") and not life3d.on("bikes")


def test_place_stream_is_stable():
    a = life3d.hrng(1234.5, -77.2, 3).random(4)
    b = life3d.hrng(1234.5, -77.2, 3).random(4)
    assert np.allclose(a, b)
