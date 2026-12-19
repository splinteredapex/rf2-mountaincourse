"""T-059, 18 Dec 2026: the fill of the island mesh's hole under the course's corridor (track.yaml far_view.ground_fill;
pipeline/horizon.py fill_mask, ground_fill, fill_heights) and the draw budget counting ground as the game draws it
(pipeline/rf2_files.py GMT_DEFAULT_M: 3,000 m from each piece's centre, SEEN in 0.36.0 stills)."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import horizon  # noqa: E402
import rf2_files  # noqa: E402

TRACK = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))


def test_switch_on_by_default_and_independent_of_the_clip():
    gf = horizon.ground_fill(TRACK)
    assert gf is not None and gf["margin_m"] >= 3.0 and gf["reach_m"] >= 150.0 + 30.0
    assert horizon.ground_fill({}) is None                                    # off: the hole, as to 0.38.0
    fv = TRACK["far_view"]
    assert horizon.ground_fill({"far_view": {**fv, "ground_fill": {**fv["ground_fill"], "enabled": False}}}) is None
    assert horizon.ground_fill({"far_view": {**fv, "enabled": False}}) is not None   # the 13 km clip has the hole too
    assert "ground_handover" not in fv


def test_fill_covers_the_hole_and_nothing_else():
    rng = np.random.default_rng(3)
    land = rng.random((40, 30)) > 0.2
    cover = rng.normal(0, 400, (40, 30))
    I, J = np.meshgrid(np.arange(39), np.arange(29), indexing="ij")
    corners = [(I, J), (I + 1, J), (I + 1, J + 1), (I, J + 1)]
    keep = np.any([land[p] for p in corners], axis=0) & (np.max([cover[p] for p in corners], axis=0) < 300)
    fill = horizon.fill_mask(land, keep, corners)
    any_land = np.any([land[p] for p in corners], axis=0)
    assert not (fill & keep).any()
    assert ((fill | keep) == any_land).all()


def test_fill_nodes_lie_under_the_near_ground_by_the_margin():
    """A valley 40 m deep and a cutting 12 m deep under a flat 100 m plain: every fill node ends below the lowest
    near-ground vertex within reach by the margin, so no fill triangle (whose corners are nodes) can rise above it."""
    h = 150.0
    xs, ys = np.arange(0, 3001, h), np.arange(0, 3001, h)
    GX, GY = np.meshgrid(xs, ys, indexing="ij")
    GZ = np.full(GX.shape, 100.0 - 6.0)                                      # the island mesh, sunk as today
    ge, gn = np.meshgrid(np.arange(0, 3001, 10.0), np.arange(0, 3001, 10.0), indexing="ij")
    gz = 100.0 - 40.0 * np.clip(1 - np.abs(ge - 1520) / 120, 0, 1)            # the valley, 240 m wide, off the grid lines
    gz = np.where(np.abs(gn - 2210) < 6, gz - 12.0, gz)                       # a cutting 12 m wide
    pts = np.c_[ge.ravel(), gn.ravel(), gz.ravel()]
    nodes = np.zeros(GX.shape, bool)
    nodes[3:18, 3:18] = True
    gf = {"margin_m": 6.0, "reach_m": 210.0, "bin_m": 30.0}
    new, low = horizon.fill_heights(GX, GY, GZ, nodes, pts, (0.0, 0.0, 0.0), gf)
    assert (new[~nodes] == GZ[~nodes]).all()                                  # other nodes untouched
    for i, j in zip(*np.nonzero(nodes)):
        near = (np.abs(pts[:, 0] - GX[i, j]) <= 180) & (np.abs(pts[:, 1] - GY[i, j]) <= 180)
        assert new[i, j] <= pts[near, 2].min() - 6.0 + 1e-9
        assert new[i, j] <= low[i, j] - 6.0 + 1e-9
    # the fill surface (bilinear over each cell) under the ground at every ground vertex inside the filled block
    from scipy.interpolate import RegularGridInterpolator
    f = RegularGridInterpolator((xs, ys), new)
    inside = (pts[:, 0] >= xs[3]) & (pts[:, 0] <= xs[17]) & (pts[:, 1] >= ys[3]) & (pts[:, 1] <= ys[17])
    assert (f(pts[inside, :2]) <= pts[inside, 2] - 6.0 + 1e-6).all()


def test_built_fill_nodes_under_the_near_ground():
    """The lap build's fill nodes (horizon.py writes them), when a build is present."""
    f = ROOT / "build/lap/horizon_fill_nodes.npz"
    if not f.exists():
        pytest.skip("no lap build with the fill")
    d = np.load(f)
    if "mode" in d.files and str(d["mode"]) == "fit":      # T-064 horizon.fill_fit: tests/test_far_sea_land.py checks it
        pytest.skip("fill fitted per cell (horizon.fill_fit)")
    z, low = d["z"], d["low"]
    ok = np.isfinite(low) & (z > float(d["sea_floor"]) + 1e-3)        # nodes held at the sea floor are the exception
    assert (z[ok] <= low[ok] - float(d["margin"]) + 1e-3).all()
    fin = np.isfinite(low)
    assert (z[fin] <= low[fin] + 1e-3).all()                           # and none above the near ground at all


def test_fill_never_sinks_under_the_sea():
    """On a coast the near ground runs down to 0.4 m: the fill stops at the sea floor (0.3 m) instead of 6 m under it,
    and a node already lower than that (the shore) keeps its height."""
    xs = np.arange(0, 901, 150.0)
    GX, GY = np.meshgrid(xs, xs, indexing="ij")
    GZ = np.full(GX.shape, 4.0)
    GZ[0, 0] = -3.0
    pts = np.c_[GX.ravel() + 5, GY.ravel() + 5, np.full(GX.size, 0.4)]
    new, _ = horizon.fill_heights(GX, GY, GZ, np.ones(GX.shape, bool), pts, (0.0, 0.0, 0.0),
                                  {"margin_m": 6.0, "reach_m": 210.0, "bin_m": 30.0, "sea_floor_m": 0.3})
    assert np.isclose(new[1:, 1:], 0.3).all() and new[0, 0] == -3.0
    pts[:, 2] = 0.1                                                    # a beach lower than the floor: held at the beach
    new, _ = horizon.fill_heights(GX, GY, GZ, np.ones(GX.shape, bool), pts, (0.0, 0.0, 0.0),
                                  {"margin_m": 6.0, "reach_m": 210.0, "bin_m": 30.0, "sea_floor_m": 0.3})
    assert np.isclose(new[1:, 1:], 0.1).all()


def test_budget_counts_ground_as_the_game_draws_it(tmp_path):
    xs = np.arange(0, 20001, 50.0)
    with (tmp_path / "centreline.csv").open("w") as f:
        f.write("station_m,x_east,y_north,heading_deg\n")
        f.writelines(f"{x},{x},0,90\n" for x in xs)
    rows = [{"name": "Terrain_001", "kind": "scenery_ground", "triangles": 1000, "east": 10000.0, "north": 0.0,
             "radius_m": 900.0, "material": "grass"},
            {"name": "RaceSurface_001_a", "kind": "ground", "triangles": 500, "east": 10000.0, "north": 0.0,
             "radius_m": 100.0, "material": "asphalt"}]
    rf2_files.draw_budget(rows, tmp_path, {}, 1500.0, {}, {"triangles": 1500000, "objects": 1200}, every_m=50.0,
                          far_clip_m=40000.0)
    lines = (tmp_path / "draw_budget.csv").read_text().splitlines()
    head = lines[0].split(",")
    assert head[-3:] == ["old_rule_worst_station_m", "old_rule_triangles", "old_rule_objects"]
    rows_ = {int(float(ln.split(",")[0])): dict(zip(head, ln.split(","))) for ln in lines[1:5]}
    # 5-10 km: the pieces 0-5 km ahead. Game: drawn only from 3,000 m of their centre (station 7,000 on);
    # old rule: Terrain from its nearest part 40 km (always), the road from 4 km
    r = rows_[5]
    assert int(r["triangles"]) == 1500 and int(r["objects"]) == 2
    # 0-5 km: 5-10 km away; the game draws neither, the old rule the Terrain
    assert int(rows_[0]["triangles"]) == 0 and int(rows_[0]["old_rule_triangles"]) == 1000
    assert any(ln.startswith("old_rule_full,") for ln in lines)
