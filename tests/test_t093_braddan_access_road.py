"""T-093: Braddan Bridge, the wall left on the junction tarmac (2,654-2,657) and the pale "pier" at about 2,650-2,670 R.

MEASURED on the 0.40.0 lap and a section build (bw093, 2.35-2.95 km): the wall on the tarmac was the bridge's LEFT
parapet standing on a 7 m mouth the side-road rule opened for the map's "TT Access Road", which passes UNDER the course
there (MAP: the course's way is bridge=yes, layer 1; the access road layer 0 with a 3.35 m height limit); the "pier" was
the end of the rule wall along that road's right-hand ribbon. scenery.braddan_access_road_under drops both mouths
(config/course.yaml junction_fixes). Also: tools/walls_on_pad.py and tools/pad_on_road.py read a section build, and
pad_on_road.py measures against the drawn road, not the centre line's width (the 2,644 R kerb lay outside it)."""
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "pipeline"))
import walls_on_pad  # noqa: E402


def _scenery_cfg():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def test_switch_on_and_both_mouths_dropped():
    c = _scenery_cfg()
    assert c["braddan_access_road_under"] is True
    mine = [e for e in c["junction_fixes"]["entries"] if e.get("switch") == "braddan_access_road_under"]
    assert sorted((e["side"], e["at_m"]) for e in mine) == [("L", 2656), ("R", 2662)]
    assert all(e["drop"] is True and e["enabled"] is True and e["why"] for e in mine)


def test_the_fixes_find_the_access_road_mouths_and_nothing_else_near():
    from scenery import Scenery
    c = _scenery_cfg()

    class Fake:
        pass

    f = Fake()
    f.c = c
    fix = Scenery._junction_fix
    # lap stations (0.40.0 junctions.csv) and the section build's (2,655 L, 2,660 R)
    for st, side in ((2656, "L"), (2655, "L"), (2662, "R"), (2660, "R")):
        hit = fix(f, float(st), side)
        assert hit is not None and hit.get("drop") and hit.get("switch") == "braddan_access_road_under", (st, side)
    # Peel Road's trunk mouths on the right keep their own trims (mouth_from_m 2,635), not a drop
    for st in (2627, 2640):
        hit = fix(f, float(st), "R")
        assert hit is not None and not hit.get("drop") and hit.get("mouth_from_m") == 2635
    # off: the mouths as 0.40.1
    f.c = {**c, "braddan_access_road_under": False}
    assert fix(f, 2656.0, "L") is None and fix(f, 2662.0, "R") is None


def _box(name, mat, x0, x1, y0, y1, z0, z1, base):
    pts = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    out = [f"o {name}"] + [f"v {x:.3f} {z:.3f} {-y:.3f}" for x, y, z in pts] + [f"usemtl {mat}"]
    for q in ((1, 2, 3, 4), (5, 6, 7, 8), (1, 2, 6, 5), (2, 3, 7, 6), (3, 4, 8, 7), (4, 1, 5, 8)):
        out.append("f " + " ".join(str(base + i) for i in q))
    return out, base + 8


def _section(tmp_path, road_half=3.0):
    """A section build's layout: one track.obj and one scenery.obj (no _s01 parts), a straight road east along y=0."""
    rows = ["station_m,x_east,y_north,z_up,heading_deg,height_asl_m,width_m"] + [f"{s},{s},0,0,0,0,8.0" for s in range(0, 61, 2)]
    (tmp_path / "centreline.csv").write_text("\n".join(rows) + "\n")
    ys = (-road_half, 0.0, road_half)                     # a vertex every metre along each edge, as a built road has
    road = ["o RaceSurface_001"] + [f"v {x} 0.000 {-y}" for x in range(61) for y in ys] + ["usemtl road_asphalt"]
    for x in range(60):
        for k in range(2):
            a = x * 3 + k + 1
            road.append(f"f {a} {a + 3} {a + 4} {a + 1}")
    (tmp_path / "track.obj").write_text("\n".join(road) + "\n")


def test_walls_on_pad_reads_a_section_build_and_names_the_side(tmp_path):
    _section(tmp_path)
    lines, n = [], 0
    for name, mat, box in (("SideRoads_001_road_mouth", "road_mouth", (20, 30, 3, 15, 0.0, 0.0)),     # a mouth on the left
                           ("Walls_001_bld_stone", "bld_stone", (22, 28, 6.0, 6.5, 0.0, 1.1))):        # a parapet across it
        b, n = _box(name, mat, *box, n)
        lines += b
    (tmp_path / "scenery.obj").write_text("\n".join(lines) + "\n")
    found = walls_on_pad.scan(str(tmp_path))
    assert [(r[0], r[5]) for r in found] == [("Walls_001_bld_stone", "L")]


def test_pad_on_road_measures_against_the_drawn_road(tmp_path):
    # the centre line says 8 m wide; the drawn road is 6 m (an edge pulled in, as round Braddan's oak)
    _section(tmp_path, road_half=3.0)
    lines, n = [], 0
    for name, box in (("SideRoads_001_pavement", (20, 22, -3.6, -3.4, 0.0, 0.10)),     # beyond the drawn edge
                      ("SideRoads_002_pavement", (40, 42, -2.6, -2.4, 0.0, 0.10))):    # on the drawn road
        b, n = _box(name, "pavement", *box, n)
        lines += b
    (tmp_path / "scenery.obj").write_text("\n".join(lines) + "\n")
    run = lambda *a: subprocess.run([sys.executable, str(ROOT / "tools/pad_on_road.py"), str(tmp_path), *a],  # noqa: E731
                                    capture_output=True, text=True, check=True).stdout
    now = run()
    assert "SideRoads_002_pavement" in now and "SideRoads_001_pavement" not in now and "objects: 1" in now
    old = run("--centreline-width")
    assert "SideRoads_001_pavement" in old and "objects: 2" in old


def test_the_dropped_access_road_keeps_its_line_clear_of_planting():
    """0.40.3 (the check of the 0.40.2 lap): with the ribbon gone the woods were planted over the access road's line and
    the leaf cost at 2.0-2.5 km rose (alpha_cost 9.96 -> 12.12 at 2,250). scenery.dropped_road_keep_clear keeps the line
    clear, as while the ribbon was drawn; false = trees on it, as 0.40.2."""
    import numpy as np
    from scenery import Scenery
    c = _scenery_cfg()
    assert c["dropped_road_keep_clear"] is True
    mine = [e for e in c["junction_fixes"]["entries"] if e.get("switch") == "braddan_access_road_under"]
    assert len(mine) == 2 and all(e.get("keep_clear") is True for e in mine)

    class Fake:
        junctions = lambda self: None            # noqa: E731
        on_side_road = Scenery.on_side_road

    f = Fake()
    f._side_pieces = []
    f._clear_pieces = [("tertiary", np.array([[0.0, 0.0], [100.0, 0.0]]))]
    on = f.on_side_road(np.array([50.0, 50.0]), np.array([0.5, 30.0]))
    assert on.tolist() == [True, False]
    g = Fake()
    g._side_pieces, g._clear_pieces = [], []
    assert not g.on_side_road(np.array([50.0]), np.array([0.5])).any()
