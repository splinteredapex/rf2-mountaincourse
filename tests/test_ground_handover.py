"""T-059, 18 Dec 2026: the course's ground drawn to 13 km, a coarse far-land fill beyond (track.yaml
far_view.ground_handover; pipeline/rf2_files.py ground_handover, ground_instance, fill_lod_in, draw_budget;
pipeline/horizon.py fill_mask)."""
import re
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import horizon  # noqa: E402
import rf2_files  # noqa: E402

TRACK = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))


def test_switch_on_by_default_and_off_paths():
    ho = rf2_files.ground_handover(TRACK)
    assert ho is not None and ho["road"] is True and 8000 <= ho["at_m"] <= 20000
    assert ho["fill_tile_m"] >= 4000                          # few large fill pieces: objects are the rigs' limit
    assert rf2_files.ground_handover({}) is None
    off = {"far_view": {**TRACK["far_view"], "ground_handover": {**TRACK["far_view"]["ground_handover"], "enabled": False}}}
    assert rf2_files.ground_handover(off) is None             # as 0.38.0
    no_far = {"far_view": {**TRACK["far_view"], "enabled": False}}
    assert rf2_files.ground_handover(no_far) is None          # 13 km clip: nothing to hand over


def test_fill_covers_the_hole_and_nothing_else():
    rng = np.random.default_rng(3)
    land = rng.random((40, 30)) > 0.2
    cover = rng.normal(0, 400, (40, 30))
    I, J = np.meshgrid(np.arange(39), np.arange(29), indexing="ij")
    corners = [(I, J), (I + 1, J), (I + 1, J + 1), (I, J + 1)]
    keep = np.any([land[p] for p in corners], axis=0) & (np.max([cover[p] for p in corners], axis=0) < 300)
    fill = horizon.fill_mask(land, keep, corners)
    any_land = np.any([land[p] for p in corners], axis=0)
    assert not (fill & keep).any()                            # never a double layer of island cells
    assert ((fill | keep) == any_land).all()                  # every land cell is drawn by one or the other
    assert fill.sum() > 0


def scn_range(text):
    a = re.search(r"LODIn=\(([^)]*)\)", text)
    b = re.search(r"LODOut=\(([^)]*)\)", text)
    return (float(a.group(1)) if a else None), (float(b.group(1)) if b else None)


def test_scene_lines_hand_over_without_a_gap():
    ho = rf2_files.ground_handover(TRACK)
    terrain = {"name": "Terrain_010", "collide": False, "drivable": False, "radius_m": 900.0, "east": 0.0, "north": 0.0}
    road = {"name": "RaceSurface_010_asphalt", "collide": True, "drivable": True, "radius_m": 120.0}
    t_in, t_out = scn_range(rf2_files.ground_instance(terrain, ho))
    assert t_in == 0.0 and t_out == ho["at_m"] + 900.0 and terrain["_ground_lim"] == ho["at_m"]
    assert scn_range(rf2_files.ground_instance(road, ho))[1] == ho["at_m"] + 120.0
    assert scn_range(rf2_files.ground_instance(road, {**ho, "road": False})) == (None, None)   # road: false
    assert scn_range(rf2_files.ground_instance(dict(terrain), None)) == (None, None)            # off: as 0.38.0
    # Every point of a ground piece and a fill piece over it, seen from anywhere: drawn by at least one of them.
    rng = np.random.default_rng(7)
    for _ in range(2000):
        rt, rf = rng.uniform(100, 2500), rng.uniform(500, 3500)
        ct, cf = rng.uniform(-3000, 3000, 2), rng.uniform(-3000, 3000, 2)
        p = ct + rng.normal(size=2) * rt / 3
        if np.hypot(*(p - ct)) > rt or np.hypot(*(p - cf)) > rf:
            continue                                          # the point must lie in both pieces
        cam = p + rng.uniform(5000, 20000) * np.array([np.cos(a := rng.uniform(0, 6.3)), np.sin(a)])
        t_drawn = np.hypot(*(ct - cam)) <= rf2_files.ground_lod_out({"collide": False}, ho) + rt
        f_drawn = np.hypot(*(cf - cam)) > rf2_files.fill_lod_in({"radius_m": rf}, ho)
        assert t_drawn or f_drawn
        if np.hypot(*(p - cam)) <= ho["at_m"]:
            assert t_drawn                                    # the near ground is whole out to the hand-over


def test_budget_follows_the_scene_file(tmp_path):
    xs = np.arange(0, 60001, 50.0)
    with (tmp_path / "centreline.csv").open("w") as f:
        f.write("station_m,x_east,y_north,heading_deg\n")
        f.writelines(f"{x},{x},0,90\n" for x in xs)

    def rows():
        return [{"name": "Terrain_001", "kind": "scenery_ground", "collide": False, "drivable": False, "triangles": 1000,
                 "east": 30000.0, "north": 0.0, "radius_m": 800.0, "material": "grass"},
                {"name": "RaceSurface_001_a", "kind": "ground", "collide": True, "drivable": True, "triangles": 500,
                 "east": 30000.0, "north": 0.0, "radius_m": 100.0, "material": "asphalt"},
                {"name": "HorizonFill_001", "kind": "visual", "collide": False, "drivable": False, "triangles": 50,
                 "east": 30000.0, "north": 0.0, "radius_m": 3000.0, "material": "far_land_1_1"}]
    budget = {"triangles": 1500000, "objects": 1200}
    draw_m = {"HorizonFill": 41000.0}

    def run(ho):
        rs = rows()
        if not ho:
            rs = rs[:2]
        for r in rs:
            if r["kind"] != "visual":
                rf2_files.ground_instance(r, ho)
            elif ho:
                r["_lod_in"] = rf2_files.fill_lod_in(r, ho)
        rf2_files.draw_budget(rs, tmp_path, draw_m, 1500.0, {}, budget, far_clip_m=40000.0)
        lines = (tmp_path / "draw_budget.csv").read_text().splitlines()
        head = lines[0].split(",")
        by_km = {int(float(ln.split(",")[0])): dict(zip(head, ln.split(","))) for ln in lines[1:13]}
        return by_km, lines[-1].split(",")
    ho = rf2_files.ground_handover(TRACK)
    on, hid_on = run(ho)
    off, hid_off = run(None)
    # 20 km before the pieces (heading east, so they are ahead): off draws the terrain, on draws only the fill
    assert int(off[5]["Terrain"]) == 1000 and "HorizonFill" not in off[5]
    assert int(on[5]["Terrain"]) == 0 and int(on[5]["HorizonFill"]) == 50
    # beside them: the terrain, not the fill
    assert int(on[25]["Terrain"]) == 1000 and int(on[25]["HorizonFill"]) == 0
    # the road beyond 4 km: reported, not counted; with the hand-over only out to 13 km
    assert int(hid_off[5]) > 0 and int(hid_off[3]) >= 0
    assert int(on[5]["RaceSurface"]) == 0 and int(off[5]["RaceSurface"]) == 0
