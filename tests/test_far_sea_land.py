"""T-064, 19 Dec 2026: the sea where the films show land (review-v0.40.4 finding 7). pipeline/horizon.py fill_fit_heights
(course.yaml horizon.fill_fit: each T-059 fill cell lowered only as far as it must be to lie under the near ground) and
sea_drop (horizon.sea_curve: the sea sheet falls away with the earth's curve offshore)."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import horizon  # noqa: E402

COURSE = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
GF = {"margin_m": 6.0, "reach_m": 210.0, "bin_m": 30.0, "sea_floor_m": 0.3}


def test_switches_on_by_default_and_off_restores():
    hz = COURSE["horizon"]
    assert horizon.fill_fit(hz) == {"pad_m": 45.0, "keep_within_m": 150.0}
    assert horizon.sea_curve(hz) is not None
    assert horizon.fill_fit({}) is None and horizon.sea_curve({}) is None
    assert horizon.fill_fit({"fill_fit": {**hz["fill_fit"], "enabled": False}}) is None
    assert horizon.sea_curve({"sea_curve": {**hz["sea_curve"], "enabled": False}}) is None


def _slope():
    """A 150 m grid over a hillside rising 0.2 m/m east, with a valley 40 m deep and a 12 m cutting, near ground on a
    10 m grid; the island mesh is the slope sunk 6 m (as horizon.py)."""
    h = 150.0
    xs = np.arange(0, 3001, h)
    GX, GY = np.meshgrid(xs, xs, indexing="ij")
    ge, gn = np.meshgrid(np.arange(0, 3001, 10.0), np.arange(0, 3001, 10.0), indexing="ij")
    gz = 100 + 0.2 * ge - 40.0 * np.clip(1 - np.abs(ge - 1520) / 120, 0, 1)
    gz = np.where(np.abs(gn - 2210) < 6, gz - 12.0, gz)
    pts = np.c_[ge.ravel(), gn.ravel(), gz.ravel()]
    GZ = 100 + 0.2 * GX - 6.0
    fill = np.zeros((len(xs) - 1, len(xs) - 1), bool)
    fill[3:17, 3:17] = True
    return GX, GY, GZ, fill, pts


def test_fit_lies_under_the_near_ground_on_both_diagonals_and_is_higher():
    GX, GY, GZ, fill, pts = _slope()
    D = np.full(GX.shape, 1000.0)                                    # every node far from the road
    new, _, viol, floor_c, st = horizon.fill_fit_heights(GX, GY, GZ, fill, pts, (0.0, 0.0, 0.0), GF,
                                                       {"pad_m": 30.0, "keep_within_m": 150.0}, D)
    old, _ = horizon.fill_heights(GX, GY, GZ, horizon._nodes_of(fill), pts, (0.0, 0.0, 0.0), GF)
    nodes = horizon._nodes_of(fill)
    assert (new[~nodes] == GZ[~nodes]).all()
    # every near-ground vertex inside a fill cell lies over the quad (either split) by the margin
    h = 150.0
    i = np.floor(pts[:, 0] / h).astype(int)
    j = np.floor(pts[:, 1] / h).astype(int)
    ok = (i < fill.shape[0]) & (j < fill.shape[1])
    ok[ok] = fill[i[ok], j[ok]]
    u, v = pts[ok, 0] / h - i[ok], pts[ok, 1] / h - j[ok]
    i, j = i[ok], j[ok]
    top = horizon._quad_top(new[i, j], new[i + 1, j], new[i + 1, j + 1], new[i, j + 1], u, v)
    assert (top <= pts[ok, 2] - 6.0 + 1e-6).all()
    assert st["fit_cell_violation_max_m"] <= 1e-6 and not floor_c.any()
    # on the plain slope away from the valley the fit falls only the pad's rise (30 m x 0.2); the old rule 0.2 x 210 m and more
    plain = nodes.copy()
    plain[8:13, :] = False                                           # the valley's columns
    plain[:, 14:16] = False                                          # the cutting's rows
    assert np.median((GZ - new)[plain]) <= 6.0 + 1e-6 < 30.0 < np.median((GZ - old)[plain])   # pad 30 m x 0.2
    assert (new[nodes] >= old[nodes] - 1e-9).all()                   # never lower than the old fill


def test_fit_keeps_the_road_band():
    GX, GY, GZ, fill, pts = _slope()
    D = np.abs(GX - 1500.0)                                          # a road along x = 1,500
    new, _, viol, floor_c, _ = horizon.fill_fit_heights(GX, GY, GZ, fill, pts, (0.0, 0.0, 0.0), GF,
                                                        {"pad_m": 30.0, "keep_within_m": 150.0}, D)
    old, _ = horizon.fill_heights(GX, GY, GZ, horizon._nodes_of(fill), pts, (0.0, 0.0, 0.0), GF)
    nodes = horizon._nodes_of(fill)
    band = nodes & (D <= 150.0)
    assert band.any() and np.allclose(new[band], old[band])
    assert (viol[fill & ~floor_c] <= 1e-6).all()


def test_fit_on_a_coast_keeps_the_sea_floor():
    xs = np.arange(0, 901, 150.0)
    GX, GY = np.meshgrid(xs, xs, indexing="ij")
    GZ = np.full(GX.shape, 4.0)
    GZ[0, 0] = -3.0
    pts = np.c_[GX.ravel() + 5, GY.ravel() + 5, np.full(GX.size, 0.4)]
    fill = np.ones((6, 6), bool)
    new, *_ = horizon.fill_fit_heights(GX, GY, GZ, fill, pts, (0.0, 0.0, 0.0), GF, {"pad_m": 30.0, "keep_within_m": 0.0},
                                       np.full(GX.shape, 1000.0))
    assert np.isclose(new[1:, 1:], 0.3).all() and new[0, 0] == -3.0


def test_sea_falls_away_offshore_only():
    assert np.isclose(horizon.curve_drop(10000.0), 6.83, atol=0.01)       # 10 km: 6.8 m with refraction 0.13
    assert np.isclose(horizon.curve_drop(37000.0), 93.5, atol=0.2)
    h = 150.0
    xs = np.arange(-30000, 30001, h)
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    land = np.hypot(X, Y) < 10000                                         # a round island 10 km across
    sc = {"cell_m": 5000.0, "from_coast_m": 3000.0, "k": 0.13}
    pts_x = np.array([[0.0, 12000.0, 13000.0, 25000.0]])
    d = horizon.sea_drop(pts_x, np.zeros_like(pts_x), xs, xs, land, sc)[0]
    assert d[0] == 0 and d[1] == 0 and d[2] < 0.01                        # land, and within 3 km of the shore
    assert np.isclose(d[3], horizon.curve_drop(12000.0), rtol=0.03)


def test_built_fit_cells_under_the_near_ground():
    f = ROOT / "build/lap/horizon_fill_nodes.npz"
    if not f.exists():
        pytest.skip("no lap build with the fill")
    d = np.load(f)
    if "mode" not in d.files:
        pytest.skip("built without horizon.fill_fit")
    v, fl = d["cell_violation"], d["cell_at_sea_floor"]
    assert (v[~fl] <= 1e-3).all()
