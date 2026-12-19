"""T-096: the build's checks are read against the previous build's, and the wrong moves are marked."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import build_compare as bc  # noqa: E402


def logs(tmp, name, piers, film, alpha, walls):
    d = tmp / name
    d.mkdir()
    (d / "chk_lone_piers.log").write_text(
        f"pier   19995.0 L   4.2 m  Walls_079_bld_stone  h 1.11 m  single  LONE\n"
        f"piers: {piers}; not joined to a wall: 1 (single 1, in a pair 0); film piers {film}\ngates: 54 (steel_grey 37)\n")
    (d / "chk_alpha.log").write_text(f"2000: Trees 75 obj 244,818 tris 7.075 alpha  | all 115 obj 343,236 tris {alpha} alpha\n")
    (d / "chk_walls_on_pad.log").write_text(
        "".join(f"{n:36s} {12:5d} vertices on the tarmac, stations {a}-{b} {s}, up to 1.40 m above it\n" for n, a, b, s in walls)
        + f"objects standing on the tarmac: {len(walls)}\n")
    (d / "rf2_files.log").write_text(
        "draw budget, full   detail: worst point   2250 m, 1,018,963 triangles,   726 objects in a 180 degree view\n")
    (d / "aiw.log").write_text("speed: 33 to 266 km/h, lap 18:46.8 (194 km/h, 121 mph average)\n")
    return str(d)


def test_a_fall_in_piers_and_a_rise_in_leaf_cost_are_marked(tmp_path):
    """The two faults of 19 Dec: 22 piers pruned (0.40.3) and trees on a dropped road's line (0.40.2)."""
    old = logs(tmp_path, "old", 286, 21, "10.251", [("Walls_239_stone_wall", 59842, 59853, "L")])
    new = logs(tmp_path, "new", 264, 0, "11.300", [("Walls_240_stone_wall", 59843, 59853, "L")])
    rows, marked, fresh, gone = bc.compare(new, old)
    text = "\n".join(marked)
    assert "piers: 286 -> 264 (fell)" in text and "film piers: 21 -> 0 (fell)" in text
    assert "leaf overdraw at 2,000 m: 10.25 -> 11.30" in text
    assert not fresh and not gone, "the same wall under a shifted object number is not a new object"
    assert ("AI lap (s)", "1,126.80", "1,126.80", "=", "") in rows


def test_a_new_object_on_the_tarmac_is_named_and_an_unchanged_build_is_clean(tmp_path):
    old = logs(tmp_path, "old", 286, 21, "10.251", [("Walls_239_stone_wall", 59842, 59853, "L")])
    same = logs(tmp_path, "same", 285, 21, "10.300", [("Walls_239_stone_wall", 59842, 59853, "L")])
    assert bc.compare(same, old)[1] == [], "two piers and 0.05 screens are inside the tolerances"
    new = logs(tmp_path, "new", 286, 21, "10.251", [("Walls_239_stone_wall", 59842, 59853, "L"),
                                                    ("Hedges_031_hedge_side", 7665, 7666, "R"),
                                                    ("Walls_240_stone_wall", 59842, 59853, "R")])
    rows, marked, fresh, gone = bc.compare(new, old)
    assert [line.split()[0] for _, line in fresh] == ["Hedges_031_hedge_side", "Walls_240_stone_wall"]
    assert any(m.startswith("edges on tarmac, objects: 1 -> 3") for m in marked)
    assert bc.compare(old, new)[3] and not bc.compare(old, new)[2], "and read the other way round they are gone"


def test_budgets_are_caps_whatever_the_previous_build_was(tmp_path):
    d = logs(tmp_path, "over", 286, 21, "10.251", [])
    with open(os.path.join(d, "rf2_files.log"), "w") as fh:
        fh.write("draw budget, full   detail: worst point   2000 m, 1,537,422 triangles, 1,064 objects in a 180 degree view\n")
    marked = bc.compare(d, None)[1]
    assert any("over the budget of 1,500,000" in m for m in marked) and not any("objects (full" in m for m in marked)
