"""What each built object is, from its OBJ name (<Prefix>_<n>_<material>): shared by the film checks.

    tools/accuracy_check.py   edge_class(prefix, mat): hedge, wall, bank, fence, barrier, blocks, rock, trees, building
    tools/raceday_check.py    raceday_class(mat): the RaceDay barrier classes before the height and run tests

Both return (class or None, known). known = False means the tool has no rule for that prefix or material: it is
counted as unclassified and printed (review-v0.20.0, 14 Dec: race_pad, added with ageing in 0.20.0, was read as
nothing, so the red-and-white blocks looked missing and the film check fell from 96.7 % to 96.0 %). When a generator
emits a new material, add it here, to an edge class or to a known non-edge set.

Materials: the generators' tables (pipeline/scenery.py COLOURS and write_obj, pipeline/styles.py ATLAS families
bld_*, the MAT/MATERIAL constants of wear, camp_kit, corner_boards, crowds, flags, mountain_walls, signs, branding).
"""
import re
from collections import Counter

# Prefixes whose objects never stand as a roadside edge in the film checks (everything in them is known).
NONEDGE_PREFIXES = {
    "Markings", "RoadPaint", "RoadAge", "MoorCover", "MoorFringe", "MoorMid", "MoorTall", "Roofs", "TreeShadow",
    "TreesFar", "SideRoads", "Water", "Sea", "Wires", "Tufts", "Livestock", "Crowds", "Parked", "Signs", "Poles",
    "Rail", "HouseTrim", "Furniture", "Bridges", "Spectators", "Shrubs", "TreeDapple", "NearTufts",
}
BUILDING_PREFIXES = {"Buildings", "BldBack", "Landmarks", "Landmark"}
# Materials that are never an edge, whatever object carries them (crowd cards, flags, camp kit, signs, wear).
NONEDGE_MATS = {"block_white_wrap", "block_chevron", "crowd", "marshal_wave", "flag_anim", "camp_kit", "corner_boards", "road_signs", "bld_brand",
                "shadow_hull", "shadow_dapple", "water", "kerb", "lawn", "road_side", "road_mouth"}
NONEDGE_STARTS = ("age_", "line_", "flag_anim")

# Walls: materials known to be walls (anything else in Walls is still drawn as a wall, but reported)
WALL_MATS = {"stone_wall", "wall_house", "wall_white", "wall_mtn_white", "wall_industrial", "wall_brick", "wall_moor",
             "bld_stone", "bld_render", "bld_concrete", "bld_brick", "bld_brick_buff", "bld_pebbledash", "bld_cladding",
             "bld_timber", "paint_white", "post_red"}
# RaceDay: the red-and-white blocks (race_pad: the aged block and pole-pad atlas, wear.py, 0.20.0; bld_wall: blocks
# drawn in atlas looks), the barriers (temporary panels, air fences, boards, banners), and what is not an edge
RACE_BLOCKS = {"barrier_red_white", "race_pad"}
RACE_BARRIER_STARTS = ("barrier", "air_fence", "ad_", "af_ad", "af_banner", "board_")
RACE_NONEDGE = {"awning", "fence_heras", "fence_mesh", "straw", "marshal_hut", "scoreboard", "sign", "signal",
                "metal", "banner_pole"}
RACE_NONEDGE_STARTS = ("bld_", "bale_")


def base(mat):
    """The material without its variant suffix: stone_wall_2 -> stone_wall, flag_anim_p3 -> flag_anim."""
    return re.sub(r"_(\d+|p\d+)$", "", mat)


def edge_class(prefix, mat):
    """(class, known) of one OBJ object for tools/accuracy_check.py."""
    b = base(mat)
    if prefix in ("Hedges",) or mat in ("hedge", "hedge_edge"):
        return "hedge", True
    if prefix in BUILDING_PREFIXES:
        return "building", True
    if b in RACE_BLOCKS or (prefix == "RaceDay" and mat == "bld_wall"):
        return "blocks", True                 # red-and-white blocks (drawn in atlas looks): a race barrier, or a wall painted so
    if prefix == "RaceDay":
        if mat.startswith(RACE_BARRIER_STARTS) or mat == "banner":
            return "barrier", True
        known = b in RACE_NONEDGE or b in NONEDGE_MATS or mat.startswith(RACE_NONEDGE_STARTS + NONEDGE_STARTS)
        return None, known
    if prefix == "Walls":
        if mat in ("grass_verge", "moor_earth") or "bank" in mat:   # bank, turf_bank, moor_bank (review-v16s: moor_bank was read as wall); moor_earth: scars on those faces
            return "bank", True
        if mat.startswith("fence") or mat in ("railings", "metal", "bld_wall"):   # metal = a railing drawn as a sheet; bld_wall in Walls: posts and rails in atlas looks
            return "fence", True
        if mat.startswith("rock"):
            return "rock", True
        if b in ("bld_brand", "bld_metalroof", "pavement"):   # brand boards (0.29.0), hut roofs (0.30.0) and the treads of a
            return None, True                                  # stepped path between walls (wall_steps, 15 Dec) drawn with the walls: not an edge
        return "wall", b in WALL_MATS
    if prefix in ("TreesNear", "Trees"):
        if mat.startswith(("veg_", "tree_")):
            return "trees", True
        return None, False
    if prefix in NONEDGE_PREFIXES:
        return None, True
    return None, b in NONEDGE_MATS or mat.startswith(NONEDGE_STARTS)


def raceday_class(mat):
    """(class, known) of one RaceDay object for tools/raceday_check.py: rw, atlas (blocks if a low run), pad, fence,
    bales, boards, panels; None for what is not a barrier."""
    b = base(mat)
    if mat == "barrier_red_white":
        return "rw", True
    if mat in ("bld_wall", "race_pad"):        # race_pad: aged blocks (a run) and pole pads (points), as the atlas
        return "atlas", True
    if mat.startswith(("air_fence", "af_ad", "af_banner")):   # af_banner_print (0.31.0): the banner print on padding
        return "pad", True
    if mat in ("fence_mesh", "fence_heras"):
        return "fence", True
    if mat == "straw" or mat.startswith("bale_"):
        return "bales", True
    if mat.startswith(("ad_", "board_")) or mat in ("banner", "ad"):
        return "boards", True
    if mat == "barrier_yellow":
        return "panels", True
    if mat == "barrier_grey":
        return None, True                      # grey concrete/steel barrier: not a film class
    known = b in RACE_NONEDGE or b in NONEDGE_MATS or mat.startswith(RACE_NONEDGE_STARTS + NONEDGE_STARTS)
    return None, known


class Unclassified:
    """Counts the objects a check had no rule for, by prefix and material."""

    def __init__(self):
        self.n = Counter()

    def add(self, prefix, mat):
        self.n[(prefix, mat)] += 1

    @property
    def total(self):
        return sum(self.n.values())

    def lines(self):
        return [f"  {p}_{m}: {k} objects, unclassified" for (p, m), k in self.n.most_common()]

    def report(self, out=print):
        out(f"unclassified materials: {len(self.n)} ({self.total} objects)")
        for line in self.lines():
            out(line)
