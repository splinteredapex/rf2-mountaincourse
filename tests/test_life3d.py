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


# ----------------------------------------------------------------------------- detail (15 Dec): tiles, shape, ao
def _detailed(cell, pose="stand", seat=None, lean=None, marshal=False, kid=False, seed=0):
    import crowds
    tiles = {n: crowds.rect_uv(n, pad=3) for n in crowds.BODY_TILES}
    m = Mesh()
    o = life3d.Out(m, P, UV4, tiles=tiles)
    rr = np.random.default_rng(cell)
    cl = life3d.clothes(cell, rr, marshal=marshal)
    cl["dt"] = life3d.detail_pick(cell, cl, np.random.default_rng(seed), kid=kid, seat=seat, marshal=marshal)
    F = life3d.Frame((0.0, 0.0, 0.0), (0.0, -1.0))
    life3d.human(o, F, cl, pose, 0.7 if kid else 1.0, rr, seat=seat, lean=lean, kid=kid, look=1.0)
    return m, o.tris, cl, tiles


def test_detail_people_in_budget_and_on_their_tiles():
    worst = 0
    rects = None
    for cell in range(0, 96, 3):
        for seed in range(4):
            seat = "chair" if cell in range(64, 76) else None
            m, tris, cl, rects = _detailed(cell, seat=seat, kid=cell in range(76, 84), marshal=cell in range(84, 92), seed=seed)
            worst = max(worst, tris)
            z = np.array(m.v)[:, 2]
            assert z.min() > -0.3 and z.max() < 2.1
    assert worst <= 600
    # every UV inside a detail tile or the white cell (nothing samples the people's card cells)
    uv = np.array(m.vt)
    boxes = list(rects.values()) + [tuple(np.array(UV4).min(0)) + tuple(np.array(UV4).max(0))]
    inside = np.zeros(len(uv), bool)
    for u0, v0, u1, v1 in boxes:
        inside |= (uv[:, 0] >= u0 - 1e-9) & (uv[:, 0] <= u1 + 1e-9) & (uv[:, 1] >= v0 - 1e-9) & (uv[:, 1] <= v1 + 1e-9)
    assert inside.all()


def test_detail_ao_darkens_feet_not_head():
    m, _, cl, _ = _detailed(3)
    v, c = np.array(m.v), np.array(m.vc)
    feet, chest = c[v[:, 2] < 0.05].mean(), c[(v[:, 2] > 1.2) & (v[:, 2] < 1.3)].max()
    assert feet < 0.75 * c[v[:, 2] > 1.2].max() and chest > 0


def test_detail_off_is_staging_032(monkeypatch):
    monkeypatch.setenv("LIFE3D_DETAIL", "0")
    assert life3d.detail_pick(5, life3d.clothes(5, np.random.default_rng(5)), np.random.default_rng(1)) is None
    a, ta = _person(5, "folded")
    m = Mesh()
    o = life3d.Out(m, P, UV4)
    rr = np.random.default_rng(5)
    cl = life3d.clothes(5, rr)
    cl["dt"] = None
    life3d.human(o, life3d.Frame((0.0, 0.0, 0.0), (0.0, -1.0)), cl, "folded", 1.0, rr, look=1.0)
    assert o.tris == ta and np.allclose(np.array(m.v), np.array(a.v)) and np.allclose(np.array(m.vc), np.array(a.vc))


def test_detail_tiles_fit_the_atlas_and_are_opaque():
    import crowds
    import people_tiles
    assert tuple(crowds.BODY_TILES) == tuple(people_tiles.TILES)
    occ = np.zeros((crowds.AH, crowds.AW), int)
    for n, (x, y, w, h) in crowds.CELLS.items():
        occ[y:y + h, x:x + w] += 1
    assert occ.max() == 1                                   # no cell overlaps another
    for n in people_tiles.TILES:
        t = people_tiles.draw(n, 64)
        assert t.shape == (64, 64, 4) and (t[..., 3] == 1).all()
        assert 0.7 < t[..., :3].mean() < 0.95               # about the white cell's 0.88: colours read as before


def test_form_adds_shape_within_budget(monkeypatch):
    """review-v0.32.0 finding 1.1: the near form (round limbs, hands, face, ears) adds triangles but stays in the
    600 budget; LIFE3D_FORM=0 gives the 0.32.0 detailed person."""
    on = [_detailed(c, seed=1)[1] for c in range(0, 64, 7)]
    monkeypatch.setenv("LIFE3D_FORM", "0")
    off = [_detailed(c, seed=1)[1] for c in range(0, 64, 7)]
    assert all(a > b for a, b in zip(on, off))
    assert max(on) <= 600 and np.mean(on) - np.mean(off) < 180
