"""T-064 follow-up, 19 Dec 2026: far houses standing on the sea (Chris, 0.39.1: "Buildings look like they're floating on
water in distant view from Kate's cottage"). config/track.yaml far_view.ground_reach.pieces (rf2_files.by_piece: named
Terrain pieces drawn further, never newly drawn from the avoid_m stations) and course.yaml horizon.building_foot
(horizon.island_low: far house walls down to the drawn island cells)."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import horizon  # noqa: E402
import rf2_files  # noqa: E402

TRACK = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))
COURSE = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def _cl(stations):
    return [{"station_m": s, "x_east": float(s), "y_north": 0.0} for s in stations]


def _track(pieces):
    return {"far_view": {"ground_reach": {"enabled": True, "radius_k": 0.5, "cap_m": 400, "from_m": 1000, "to_m": 2000,
                                          "pieces": pieces}}}


ROWS = [{"name": "Terrain_001", "kind": "scenery_ground", "east": 5000.0, "north": 3500.0, "radius_m": 100.0},
        {"name": "Terrain_002", "kind": "scenery_ground", "east": 1500.0, "north": 3100.0, "radius_m": 600.0},
        {"name": "Terrain_003", "kind": "scenery_ground", "east": 9000.0, "north": 2000.0, "radius_m": 100.0},
        {"name": "RaceSurface_001", "kind": "ground", "east": 5000.0, "north": 3500.0, "radius_m": 100.0}]


def test_pieces_on_by_default_and_never_in_the_fps_stretch():
    pc = TRACK["far_view"]["ground_reach"]["pieces"]
    assert pc["enabled"] is True
    assert [2000, 2500] in pc["avoid_m"]          # the one stretch under the fps floor: nothing new drawn there
    assert "Terrain_060" in pc["lod_m"]           # Onchan, under the houses seen on the sea from Cronk-ny-Mona
    assert all(3000 < v <= 4500 for v in pc["lod_m"].values())


def test_pieces_draw_named_terrain_further_and_off_restores_the_window():
    cl = _cl(range(0, 10001, 10))
    win = rf2_files.ground_reach(_track({"enabled": False}), ROWS, cl)
    assert win == {"Terrain_002": 3300.0}                                  # the window alone (as 0.40.11)
    assert rf2_files.ground_reach(_track(None), ROWS, cl) == win
    on = rf2_files.ground_reach(_track({"enabled": True, "lod_m": {"Terrain_001": 3800, "Terrain_002": 3200,
                                                                    "RaceSurface_001": 5000, "Terrain_999": 4000}}),
                                ROWS, cl)
    assert on["Terrain_001"] == 3800.0
    assert on["Terrain_002"] == 3300.0          # never lowered below what the window gave
    assert "RaceSurface_001" not in on          # only Terrain: the road is untouched
    assert "Terrain_999" not in on and "Terrain_003" not in on


def test_pieces_draw_nothing_new_from_the_avoided_stations():
    cl = _cl(range(0, 10001, 10))
    # Terrain_003 at (9000, 2000): 2,000 m from station 9,000, 3,330 m from station 6,500 (not drawn there now)
    rows = ROWS + [{"name": "Terrain_004", "kind": "scenery_ground", "east": 6500.0, "north": 2500.0, "radius_m": 100.0}]
    pc = {"enabled": True, "avoid_m": [[6000, 7000]], "lod_m": {"Terrain_003": 4000, "Terrain_004": 3800}}
    on = rf2_files.ground_reach(_track(pc), rows, cl)
    a = np.array([(s, 0.0) for s in range(6000, 7001, 10)])
    d3 = np.hypot(a[:, 0] - 9000, a[:, 1] - 2000)
    assert on["Terrain_003"] <= d3[d3 >= 3000].min() + 1e-6               # cut short of the nearest avoided station
    assert not ((d3 >= 3000) & (d3 < on["Terrain_003"])).any()
    # Terrain_004 is within 3 km of every avoided station already (drawn there now): not cut
    assert on["Terrain_004"] == 3800.0


def test_building_foot_on_by_default_and_off_restores():
    assert horizon.building_foot(COURSE["horizon"]) == {"below_m": 0.3, "max_m": 16.0}
    assert horizon.building_foot({}) is None
    assert horizon.building_foot({"building_foot": {"enabled": False}}) is None


def test_island_low_is_the_lowest_drawn_node_under_the_house():
    xs = ys = np.arange(0, 601, 150.0)
    GX, GY = np.meshgrid(xs, ys, indexing="ij")
    GZ = 50.0 + 0.1 * GX
    GZ[2, 2] = 20.0
    drawn = np.ones((4, 4), bool)
    assert horizon.island_low(xs, ys, GZ, drawn, [160, 170], [160, 170]) == 20.0     # cell (1, 1): corners incl. (2, 2)
    assert horizon.island_low(xs, ys, GZ, drawn, [10], [10]) == 50.0
    drawn[1, 1] = False
    assert horizon.island_low(xs, ys, GZ, drawn, [160], [160]) == np.inf           # no drawn cell: nothing to reach
