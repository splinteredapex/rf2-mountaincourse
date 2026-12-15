"""Film-check classifier (tools/material_classes.py) and the early surface check (pipeline/surface_check.py).

review-v0.20.0: race_pad was unknown to the film checks, so the red-and-white blocks read as missing; and the
"every collidable material has a surface" check only ran at the scene write, 40 minutes into a build."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "pipeline"))
import accuracy_check  # noqa: E402
import raceday_check  # noqa: E402
from material_classes import Unclassified, edge_class, raceday_class  # noqa: E402

# every object prefix and material of the 0.20.0 build's scenery OBJs (out/backup/build_lap_v0.20.0), plus the
# materials 0.21.0 adds (wall_mtn_white, marshal_wave)
BUILT = """BldBack bld_brand|BldBack bld_wall|BldBack flag_anim_p0|Bridges bld_roof|Buildings ad_02|Buildings bld_stone
Crowds camp_kit|Crowds crowd|Crowds flag_anim_p3|Crowds marshal_wave|Furniture bld_concrete|Furniture kerb|Hedges hedge
HouseTrim bld_wall|Livestock crowd|Markings line_white|MoorCover a_veg_moor|MoorFringe g_veg_moor|MoorMid k_veg_moor
MoorTall g_veg_moor|Parked camp_kit|Parked crowd_3|Poles bld_metalroof|RaceDay ad_18|RaceDay air_fence_blue
RaceDay air_fence_white|RaceDay awning|RaceDay bale_black_wrap|RaceDay barrier_grey|RaceDay barrier_red_white
RaceDay barrier_yellow|RaceDay bld_metalroof|RaceDay bld_timber|RaceDay bld_wall|RaceDay bld_window|RaceDay board_black
RaceDay fence_heras|RaceDay race_pad|Rail bld_wall_2|RoadAge age_covers|Roofs bld_slate|Shrubs hedge_edge
Shrubs veg_shrubs_2|SideRoads road_mouth|Signs corner_boards|Signs road_signs|Spectators moor_bank|TreeShadow shadow_hull
Trees tree_bark_birch|Trees veg_leaf|TreesFar veg_crowns|TreesNear veg_clusters_2|Tufts veg_shrubs|Walls bank
Walls bld_render|Walls fence_wire|Walls grass_verge|Walls metal|Walls moor_bank|Walls rock|Walls stone_wall_3
Walls wall_house|Walls wall_moor_2|Walls wall_white|Walls wall_mtn_white|Water water|Wires bld_wall"""


def test_every_built_material_is_known():
    for pair in BUILT.replace("\n", "|").split("|"):
        prefix, mat = pair.split()
        assert edge_class(prefix, mat)[1], pair
        if prefix == "RaceDay":
            assert raceday_class(mat)[1], pair


def test_race_pad_counts_as_blocks():
    assert accuracy_check.built_class("RaceDay", "race_pad") == "blocks"
    assert raceday_check.mat_class("race_pad") == "atlas"          # blocks when it runs 6 m or more, low
    assert accuracy_check.built_class("Walls", "wall_mtn_white") == "wall"
    assert raceday_class("af_banner_print") == ("pad", True)     # 0.31.0's banner print on padding: unclassified then


def test_unknown_materials_are_reported(tmp_path, capsys):
    obj = tmp_path / "scenery_s01.obj"
    obj.write_text("o Walls_001_stone_wall\nv 0 0 0\n"
                   "o RaceDay_001_race_pad\nv 1 0 0\n"
                   "o RaceDay_002_pad_new\nv 2 0 0\n"           # a material no rule knows
                   "o Walls_003_wall_new\nv 3 0 0\nv 3 1 0\n"   # drawn as a wall, but reported
                   "o Gizmos_004_bld_wall\nv 4 0 0\n")         # an unknown prefix
    un = Unclassified()
    pts, cls = accuracy_check.read_meshes(tmp_path, un)
    assert list(cls) == ["wall", "blocks", "wall", "wall"]
    assert un.n == {("RaceDay", "pad_new"): 1, ("Walls", "wall_new"): 1, ("Gizmos", "bld_wall"): 1}
    un.report()
    out = capsys.readouterr().out
    assert "unclassified materials: 3 (3 objects)" in out and "RaceDay_pad_new: 1 objects, unclassified" in out
    un2 = Unclassified()
    _, bar = raceday_check.read_build(tmp_path, un2)
    assert set(un2.n) == {("RaceDay", "pad_new")} and {c for *_, c in bar} == {"atlas"}


def test_surface_check_tables_and_guard():
    import surface_check
    assert surface_check.check_tables(ROOT) == []
    surface_check.guard("Crowds", "no_such_material")            # not collidable: fine
    with pytest.raises(SystemExit, match="material no_such_material: no surface in config/surfaces.yaml"):
        surface_check.guard("Walls", "no_such_material")


def test_folded_person_cards_count_once():
    """0.20.0 folds each person card down its middle (crowds.body_card): two double-sided half quads, one person."""
    def q(a, b, h=1.78, back=False):
        pts = [(*a, 0.0), (*b, 0.0), (*b, h), (*a, h)]
        return pts[::-1] if back else pts
    b0, b1, b2 = (0.0, 0.0), (0.445, 0.09), (0.89, 0.0)
    folded = [q(b0, b1), q(b0, b1, back=True), q(b1, b2), q(b1, b2, back=True)]
    got = raceday_check._people(folded)
    assert len(got) == 1 and abs(got[0][0] - 0.445) < 0.01 and abs(got[0][1] - 0.09) < 0.01
    flat = [q(b0, b2), q(b0, b2, back=True)]                     # the card up to 0.19.2
    assert raceday_check._people(flat) == [(0.445, 0.0)]


def test_film_class_guard_stops_new_materials(monkeypatch):
    """review-v0.31.0 plan item 10: a RaceDay, Walls or Furniture material with no film-check class stops the build when
    its mesh is made (scenery.Layer.mesh), not at the film check after the build."""
    import surface_check
    monkeypatch.setattr(surface_check, "_film_seen", set())
    monkeypatch.setattr(surface_check, "_film_on", True)
    for kind, mat in (("Walls", "stone_wall"), ("Walls", "bank#2"), ("RaceDay", "race_pad"), ("RaceDay", "air_fence_blue"),
                      ("Furniture", "kerb"), ("Gizmos", "whatever"), ("Crowds", "crowd")):
        surface_check.film_class_guard(kind, mat)                  # classified, or not a guarded kind
    with pytest.raises(SystemExit, match="material wall_new: a Walls mesh with no film-check class"):
        surface_check.film_class_guard("Walls", "wall_new")
    with pytest.raises(SystemExit, match="material pad_new: a RaceDay mesh"):
        surface_check.film_class_guard("RaceDay", "pad_new")
    monkeypatch.setattr(surface_check, "_film_seen", set())
    monkeypatch.setattr(surface_check, "_film_on", False)       # config/track.yaml checks.film_class_guard: false
    surface_check.film_class_guard("Walls", "wall_new")
    assert surface_check.film_class_on(ROOT) is True               # on in the committed config


def test_film_class_guard_in_layer_mesh(monkeypatch):
    """The guard is wired into scenery.Layer.mesh, so every generator that opens a mesh goes through it."""
    import scenery
    import surface_check
    monkeypatch.setattr(surface_check, "_film_seen", set())
    monkeypatch.setattr(surface_check, "_film_on", True)
    monkeypatch.setattr(surface_check, "guard", lambda kind, material: None)   # the surface guard would stop it first
    lay = scenery.Layer(lambda e, n: 0)
    lay.mesh("Walls", "stone_wall", 0.0, 0.0)
    with pytest.raises(SystemExit, match="film-check class"):
        lay.mesh("Walls", "wall_brand_new", 0.0, 0.0)


def test_built_section_materials_are_classified():
    """Every (prefix, material) in the latest lap backup's objects.csv that the guard covers is classified (skipped when
    no backup is on this machine)."""
    import csv
    import surface_check
    backups = sorted((ROOT / "out/backup").glob("build_lap_v0.*/objects.csv")) if (ROOT / "out/backup").exists() else []
    if not backups:
        pytest.skip("no lap backup")
    bad = set()
    for r in csv.DictReader(open(backups[-1], encoding="utf-8")):
        kind = r["name"].split("_")[0]
        if kind in surface_check.FILM_CLASS_KINDS and not surface_check.film_class_known(kind, r["material"]):
            bad.add((kind, r["material"]))
    assert not bad, sorted(bad)
