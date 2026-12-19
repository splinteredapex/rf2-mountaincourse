"""T-087: no wall on a junction's tarmac. Chris, drive of 0.39.1 (18 Dec 2026): "Wall sticking out at jubilee oak": Braddan
Bridge's right parapet ran 22 m across the Braddan Road junction. config/landmarks.yaml (the bridge's right run),
tools/walls_on_pad.py (the check on a built lap)."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import walls_on_pad  # noqa: E402


def test_braddan_bridge_right_parapet_starts_where_the_film_has_it():
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert cfg["braddan_bridge_right_run"] is True
    lm = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
    styles = [s for it in lm if it.get("type") == "map_bridges" for s in it.get("styles") or []]
    # the switch alone (T-087) or with others (T-097's left railing, listed first): every such style keeps the right run
    sw = lambda s: s.get("switch") if isinstance(s.get("switch"), list) else [s.get("switch")]   # noqa: E731
    mine = [s for s in styles if "braddan_bridge_right_run" in sw(s)]
    assert [s for s in mine if s.get("switch") == "braddan_bridge_right_run" and set(s["runs"]) == {"R"}], \
        "with T-097's switch off the left parapet stays as the map's"
    for s in mine:
        a, b = s["runs"]["R"]
        assert a >= 2668, "the junction's mouth is open to about 2,671 (2023 onboard 74.6-75.2 s)"
        assert b > a + 20
    first = next(s for s in styles if abs(float(s["station_ref"]) - 2670) <= float(s.get("within_m", 40)))
    assert first is mine[0], "the first style in reach of the bridge wins"


def _box(name, mat, x0, x1, y0, y1, z0, z1, base):
    pts = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    out = [f"o {name}"] + [f"v {x:.3f} {z:.3f} {-y:.3f}" for x, y, z in pts] + [f"usemtl {mat}"]
    for q in ((1, 2, 3, 4), (5, 6, 7, 8), (1, 2, 6, 5), (2, 3, 7, 6), (3, 4, 8, 7), (4, 1, 5, 8)):
        out.append("f " + " ".join(str(base + i) for i in q))
    return out, base + 8


def test_the_check_finds_a_wall_on_a_pad_and_passes_kerbs_and_walls_beside_it(tmp_path):
    rows = ["station_m,x_east,y_north,z_up,heading_deg,height_asl_m,width_m"] + [f"{s},{s},0,0,90,0,6.0" for s in range(0, 61, 2)]
    (tmp_path / "centreline.csv").write_text("\n".join(rows) + "\n")
    road, n = _box("RaceSurface_001", "road_asphalt", 0, 60, -3, 3, 0.0, 0.0, 0)
    (tmp_path / "track_s01.obj").write_text("\n".join(road) + "\n")
    lines, n = [], 0
    for name, mat, box in (("SideRoads_001_road_mouth", "road_mouth", (20, 30, -15, -3, 0.0, 0.0)),      # a junction's pad
                           ("Walls_001_bld_stone", "bld_stone", (22, 28, -8.0, -7.5, 0.0, 1.2)),          # a wall across it
                           ("Walls_001_stone_wall", "stone_wall", (0, 19.5, -3.9, -3.4, 0.0, 1.1)),       # a wall beside the road
                           ("Walls_001_kerb_bw", "kerb_bw", (20, 30, -3.3, -3.05, 0.0, 0.12)),            # a kerb on the pad's edge
                           ("Hedges_001_hedge", "hedge", (30.5, 50, -4.5, -3.5, 0.0, 1.8))):              # a hedge beside the pad
        b, n = _box(name, mat, *box, n)
        lines += b
    (tmp_path / "scenery_s01.obj").write_text("\n".join(lines) + "\n")
    found = walls_on_pad.scan(str(tmp_path))
    assert [r[0] for r in found] == ["Walls_001_bld_stone"]
    assert found[0][1] == 4 and abs(found[0][4] - 1.2) < 1e-6            # its four top corners, 1.2 m above the pad
