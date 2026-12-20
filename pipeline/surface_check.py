"""Fail fast: every material the car can touch has a surface in config/surfaces.yaml.

    python pipeline/surface_check.py            (also run by build_track.py before anything is built)

rf2_files.py checks this on the finished objects, about 40 minutes into a build (review-v0.20.0: 0.20.0 stopped at its
last step on "material metal: no surface in config/surfaces.yaml"). Two earlier checks, with the same message, and a third
for the film checks:

1. tables(): before anything is built, the materials the generators' tables can put into a collidable kind (the road
   surfaces, the ground classes, the roadside, race-day and film-survey edges, the atlas and textured building families,
   the advert slots and the generators' own materials), from the config and the generator tables only. Seconds.
2. Guard (scenery.Layer.mesh calls guard()): the first time any generator opens a mesh of a collidable kind in a
   material with no surface, the build stops there, not at the scene write. Stricter than rf2_files.py, which lets a
   solid beyond collision.solid_reach_m go without one: every material a solid kind carries may stand within reach.

3. Film-class guard (film_class_guard, also from scenery.Layer.mesh; review-v0.31.0 plan item 10): a RaceDay, Walls or
   Furniture mesh in a material tools/material_classes.py has no rule for stops the build at once, so a new material is
   classified (an edge class or a known non-edge) before it reaches the film check, where it used to show only as an
   "unclassified" count after the whole build (0.29.0 bld_brand, 0.30.0 bld_metalroof). config/track.yaml
   `checks.film_class_guard` (true; false = report nothing, as before).

Materials in VISUAL_ONLY are preview colours (scenery.COLOURS) never drawn in a collidable kind; if one starts being,
the guard catches it.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from rf2_files import DRIVABLE, SOLID  # noqa: E402

COLLIDE_KINDS = set(DRIVABLE) | set(SOLID)
VISUAL_ONLY = {"tree_trunk", "tree_crown", "sign", "signal", "post_red", "paint_white"}
MESSAGE = "material {m}: no surface in config/surfaces.yaml"

_known: set | None = None
_seen: set = set()


def known(root: Path = ROOT) -> set:
    """Every material config/surfaces.yaml gives a surface (as rf2_files.py reads it)."""
    from tdf import load_surfaces
    return {m for s_ in load_surfaces(root / "config/surfaces.yaml").values() for m in s_["materials"]}


def tables(root: Path = ROOT) -> dict:
    """material -> where it comes from, for every material the generators' tables can draw in a collidable kind."""
    import adverts
    import collision
    import mountain_walls
    import scenery
    import styles
    import wear
    from build_track import EVENT_SURFACE
    out = {}

    def put(mats, src):
        for m in mats:
            if m:
                out.setdefault(m, src)

    put(["road_asphalt", "road_pitlane", "tarmac_bshade", "tarmac_rubbered", *EVENT_SURFACE.values()], "road (build_track)")
    mats_cfg = (yaml.safe_load((root / "config/materials.yaml").read_text()) or {}).get("materials") or {}
    put([m for m in mats_cfg if m.endswith("_patched")], "road wear twins (config/materials.yaml)")
    put([*scenery.LANDCOVER.values(), *scenery.LANDUSE.values(), *scenery.LAND.values(),
         "pavement", "kerb", "moor_verge", "moor_verge_mtn", "moor_grass", "road_side", "road_mouth", "grass_verge", "water"], "ground (scenery)")
    put([v[0] for v in scenery.ROADSIDE.values()], "scenery.ROADSIDE")
    put([v[0] for v in scenery.RACE_DAY.values()], "scenery.RACE_DAY")
    put([v[0] for v in scenery.SURVEY_EDGE.values() if v], "scenery.SURVEY_EDGE")
    put([m for m in scenery.COLOURS if m not in VISUAL_ONLY], "scenery.COLOURS")
    put([m for m in styles.ATLAS if m != "veg_leaf"], "styles.ATLAS")
    put([m for m in styles.FAMILY if m.startswith("bld_")], "styles.FAMILY")
    put(["bld_window", "bld_door", "bld_brand"], "building details")
    for a in adverts.slots():
        put([a["slot"], f"af_{a['slot']}"], "adverts (assets/hoardings/hoardings.csv)")
    put([adverts.PRINT_MAT, adverts.PRINT_MAT_SOFT], "adverts.PRINT_MAT (banner_boards.print)")
    put([wear.PAD_MAT], "wear.PAD_MAT")
    put([mountain_walls.MAT], "mountain_walls.MAT")
    put([collision.TRUNK_MAT], "collision.TRUNK_MAT")
    put(["gate"], "timing gates")
    return out


def check_tables(root: Path = ROOT) -> list[str]:
    """The problems (rf2_files.py's message, with where the material comes from); empty when every one is mapped."""
    k = known(root)
    return [MESSAGE.format(m=m) + f" (from {src})" for m, src in sorted(tables(root).items()) if m not in k]


def guard(kind: str, material: str):
    """Called by scenery.Layer.mesh for every new (kind, material): stop at once if a collidable kind gets a material
    with no surface."""
    global _known
    if (kind, material) in _seen:
        return
    _seen.add((kind, material))
    if kind not in COLLIDE_KINDS:
        return
    if _known is None:
        _known = known()
    if material not in _known:
        sys.exit(MESSAGE.format(m=material) + f" (a {kind} mesh; stopped as soon as it was made, pipeline/surface_check.py)")


FILM_CLASS_KINDS = ("RaceDay", "Walls", "Furniture")
FILM_MESSAGE = ("material {m}: a {k} mesh with no film-check class in tools/material_classes.py (add it to an edge class "
                "or a known non-edge set)")
_film_on: bool | None = None
_film_seen: set = set()


def film_class_known(kind: str, material: str) -> bool:
    """True when the film checks (tools/accuracy_check.py, tools/raceday_check.py) have a rule for this object: its OBJ
    name is <kind>_<n>_<material>, a split adds #2 (written _2), which material_classes.base() strips."""
    if str(ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(ROOT / "tools"))
    from material_classes import edge_class, raceday_class
    mat = str(material).split("#")[0]
    if not edge_class(kind, mat)[1]:
        return False
    return kind != "RaceDay" or raceday_class(mat)[1]


def film_class_on(root: Path = ROOT) -> bool:
    cfg = yaml.safe_load((root / "config/track.yaml").read_text(encoding="utf-8")) or {}
    return bool((cfg.get("checks") or {}).get("film_class_guard", True))


def film_class_guard(kind: str, material: str):
    """Called by scenery.Layer.mesh for every new (kind, material): stop at once if a RaceDay, Walls or Furniture mesh
    has a material the film checks cannot classify."""
    global _film_on
    if kind not in FILM_CLASS_KINDS or (kind, material) in _film_seen:
        return
    _film_seen.add((kind, material))
    if _film_on is None:
        _film_on = film_class_on()
    if _film_on and not film_class_known(kind, material):
        sys.exit(FILM_MESSAGE.format(m=material, k=kind) + " (stopped as soon as it was made, pipeline/surface_check.py)")


def main():
    problems = check_tables()
    for p in problems:
        print(p)
    if problems:
        sys.exit(f"surface check: {len(problems)} collidable material(s) without a surface")
    print(f"surface check: {len(tables())} collidable materials from the generator tables, all in config/surfaces.yaml")


if __name__ == "__main__":
    main()
