"""T-078 (18 Dec 2026): far scenery switching in too near (Chris, 0.39.1: "Distant scenery after Ballagarey builds too
late, then pops in"). The far hedge lines were drawn to 800 m and switched in 800-935 m ahead up the hill sides."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import rf2_files  # noqa: E402

PERF = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))["performance"]


def test_far_hedges_drawn_beyond_the_roadside_hedges():
    d = PERF["draw_m"]
    j = float((PERF.get("draw_jitter") or {}).get("FarHedges", 0.0))
    nearest = float(d["FarHedges"]) * (1 - j)
    assert nearest >= 1500.0                       # was 800: a far hedge line no nearer than 1.5 km when it appears
    assert nearest > float(d["Hedges"])            # never drawn shorter than the roadside hedges
    assert float(d["FarHedges"]) * (1 + j) <= float(d["FarWoods"])   # and not beyond the woods they sit among


def test_far_hedges_jitter_is_applied_per_object():
    rf2_files.DRAW_JITTER.clear()
    rf2_files.DRAW_JITTER.update({k: float(v) for k, v in (PERF.get("draw_jitter") or {}).items() if v})
    try:
        lims = {rf2_files.draw_limit({"name": f"FarHedges_{i:03d}", "material": "far_treeline"}, PERF["draw_m"], 500.0)
                for i in range(60)}
    finally:
        rf2_files.DRAW_JITTER.clear()
    base = float(PERF["draw_m"]["FarHedges"])
    assert len(lims) > 20 and min(lims) >= 0.84 * base and max(lims) <= 1.16 * base


TRACK = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))


def _cl(stations):
    return [{"station_m": s, "x_east": float(s), "y_north": 0.0} for s in stations]


def test_ground_reach_on_by_default_for_the_high_views():
    gr = TRACK["far_view"]["ground_reach"]
    assert gr["enabled"] is True
    assert gr["from_m"] <= 54639 <= gr["to_m"]          # Kate's Cottage, where Chris saw the houses on the sea


def test_ground_reach_draws_terrain_pieces_further_and_only_those():
    track = {"far_view": {"ground_reach": {"enabled": True, "radius_k": 0.5, "cap_m": 400, "from_m": 1000, "to_m": 2000}}}
    cl = _cl(range(0, 3001, 10))
    rows = [{"name": "Terrain_001_field", "kind": "scenery_ground", "east": 1500.0, "north": 3100.0, "radius_m": 600.0},
            {"name": "Terrain_002", "kind": "scenery_ground", "east": 1500.0, "north": 3100.0, "radius_m": 2000.0},
            {"name": "Terrain_003", "kind": "scenery_ground", "east": 1500.0, "north": 3500.0, "radius_m": 100.0},
            {"name": "RaceSurface_001", "kind": "ground", "east": 1500.0, "north": 3100.0, "radius_m": 600.0},
            {"name": "Terrain_004", "kind": "scenery_ground", "east": 2600.0 + 3200.0, "north": 0.0, "radius_m": 600.0}]
    r = rf2_files.ground_reach(track, rows, cl)
    assert r == {"Terrain_001_field": 3300.0, "Terrain_002": 3400.0}   # 3,000 + min(0.5 x radius, 400)
    # Terrain_003: 3,500 m off, beyond 3,000 + 50; RaceSurface: not Terrain; Terrain_004: only near stations 2,000-3,000


def test_ground_reach_off_restores_the_gmt_default():
    off = {"far_view": {"ground_reach": {"enabled": False}}}
    rows = [{"name": "Terrain_001", "kind": "scenery_ground", "east": 0.0, "north": 3100.0, "radius_m": 600.0}]
    assert rf2_files.ground_reach(off, rows, _cl([0, 10])) == {}
    assert rf2_files.ground_reach({}, rows, _cl([0, 10])) == {}
