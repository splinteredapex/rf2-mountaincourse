"""Automatic scenery from open map data (OpenStreetMap via Overture Maps; land cover from ESA WorldCover).

Called by build_track.py when the course config has a `scenery:` block. Adds:
  ground types   verge and terrain faces get a material from land use / land cover / water / car parks
  pavements      raised 0.12 m behind a kerb, where the road is built up (mapped sidewalks or buildings close by)
  buildings      footprints extruded to a height from the data (or a default by building type); gabled
                 roofs on small rectangular houses
  side roads     junction mouths and the first stretch of every road that meets the course
  barriers       walls, hedges, fences where mapped
  trees          single trees, tree rows, and woods scattered near the road
  furniture      bus stops, signals, lamps, poles, post boxes; zebra crossings painted on the road
  markings       centre line dashes

Everything is written to build/<section>/scenery.obj (a separate layer from the drivable track.obj), with
scn_scenery.txt (SCN instances) and placements.csv (every point object by station and offset).
Data source attribution: (c) OpenStreetMap contributors (ODbL), Overture Maps Foundation; ESA WorldCover (CC BY 4.0).
"""
from __future__ import annotations
import csv, math, os, re
import yaml
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
import shapely
import shapely.ops
import shapely.affinity
from pyproj import Transformer
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from shapely import wkb
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import unary_union
import vcol
import normals
import adverts
import verdure
import tree_kinds
from trees import crown_cards, shrub_cards, bank_clump, CLUSTER_CELL  # noqa: F401
import trees as trees_mod
from styles import ATLAS, SPECIES, FAMILY_RGB, family_of, paint_house, window_uv, WINDOW_STYLES, door_uv, DOOR_STYLES, choose_species, rng_for, place_uniform, CELLS, Frame, atlas_colours, building_style, cell_uv, outline_with_breaks, roof_pieces
from markings import GIVE_WAY_CLASSES, Paint
import landmark_models as lm_
import piers_gates as pg_mod
import house_types
import stone_walls
import cuttings
import banks_r2
import banks_r3
import street_furniture as sf
import signs as road_signs
import surface_check
import hedges_r2
import hedges_r3
import hedges_r4
import hedges_r5
import fences_t122
import edge_heights
import edge_kinds
import edges_open
import hedge_bushes
import hedge_forms
import wall_faults
import hedge_bodies

TO_GRID = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)

COLOURS = {  # preview colours; real materials and TDF surface types are set in ModDev
    "field": [0.36, 0.52, 0.24], "lawn": [0.30, 0.55, 0.25], "woodland": [0.20, 0.30, 0.15],
    "scrub": [0.38, 0.42, 0.22], "moor_grass": [0.38, 0.42, 0.22], "moor_bank": [0.38, 0.42, 0.22], "moor_verge": [0.36, 0.44, 0.22], "verge_stone": [0.58, 0.57, 0.53], "verge_earth": [0.55, 0.51, 0.46], "verge_ditch": [0.36, 0.30, 0.26], "hardstanding": [0.55, 0.55, 0.53], "carpark": [0.33, 0.33, 0.35],
    "sand": [0.80, 0.74, 0.55], "rock": [0.50, 0.48, 0.45], "water": [0.20, 0.35, 0.50],
    "pavement": [0.62, 0.62, 0.60], "kerb": [0.75, 0.75, 0.72], "road_side": [0.30, 0.30, 0.32], "road_mouth": [0.26, 0.26, 0.28],
    "wall_house": [0.86, 0.82, 0.74], "wall_white": [0.90, 0.89, 0.86], "wall_mtn_white": [0.90, 0.90, 0.87], "wall_industrial": [0.62, 0.64, 0.66], "wall_brick": [0.62, 0.38, 0.30],
    "roof_slate": [0.28, 0.30, 0.34], "roof_flat": [0.42, 0.42, 0.42], "stone_wall": [0.58, 0.55, 0.50], "wall_moor": [0.43, 0.42, 0.41],
    "bank": [0.30, 0.42, 0.20], "straw": [0.85, 0.74, 0.40], "air_fence": [0.80, 0.12, 0.10], "air_fence_blue": [0.13, 0.29, 0.63], "air_fence_white": [0.87, 0.87, 0.85], "board_red": [0.66, 0.13, 0.12], "board_blue": [0.10, 0.21, 0.50], "board_black": [0.10, 0.10, 0.11], "bale_white": [0.89, 0.89, 0.87], "bale_orange": [0.86, 0.43, 0.12], "block_white_wrap": [0.86, 0.86, 0.84], "block_chevron": [0.78, 0.78, 0.76],
    "barrier_red_white": [0.90, 0.35, 0.30], "banner": [0.95, 0.80, 0.10], "fence_mesh": [0.60, 0.62, 0.64], "fence_heras": [0.60, 0.62, 0.64], "marshal_hut": [0.25, 0.40, 0.30], "hedge": [0.18, 0.33, 0.14], "fence": [0.45, 0.36, 0.26], "fence_wire": [0.40, 0.33, 0.25], "tree_trunk": [0.32, 0.24, 0.16],
    "tree_crown": [0.17, 0.32, 0.13], "metal": [0.55, 0.57, 0.60], "sign": [0.15, 0.30, 0.60],
    "signal": [0.12, 0.12, 0.12], "post_red": [0.75, 0.10, 0.08], "paint_white": [0.92, 0.92, 0.88],
    "scoreboard": [0.10, 0.25, 0.14], "awning": [0.93, 0.93, 0.95],
    "line_white": [0.93, 0.93, 0.90], "line_yellow": [0.92, 0.76, 0.10], "line_green": [0.16, 0.42, 0.22],
    "line_black": [0.08, 0.08, 0.08], "line_red": [0.69, 0.14, 0.13], "line_buff": [0.69, 0.55, 0.38], "barrier_yellow": [0.96, 0.78, 0.05], "barrier_grey": [0.57, 0.59, 0.59],
}

# ground material from map classes; later layers override earlier ones
LANDCOVER = {"forest": "woodland", "crop": "field", "grass": "field", "shrub": "scrub", "urban": "lawn",
             "barren": "field", "wetland": "field", "moss": "field"}
LANDUSE = {
    **{c: "field" for c in ("meadow", "farmland", "grassland", "animal_keeping", "recreation_ground",
                            "allotments", "orchard", "vineyard", "plant_nursery",
                            "construction")},   # Chris, 13 Dec: building sites as rough grass (was hardstanding: grey concrete, Braddan Road Phase 1)
    **{c: "lawn" for c in ("grass", "garden", "park", "golf_course", "fairway", "tee", "green", "cemetery",
                           "playground", "flowerbed", "residential", "school", "pitch", "village_green")},
    **{c: "hardstanding" for c in ("industrial", "commercial", "retail", "brownfield", "farmyard",
                                   "railway", "pedestrian", "clinic", "marina", "quarry", "garages", "depot",
                                   "track", "landfill")},
    "bunker": "sand", "beach": "sand",
}
LAND = {"wood": "woodland", "forest": "woodland", "scrub": "scrub", "heath": "scrub", "grassland": "field",
        "bare_rock": "rock", "beach": "sand", "sand": "sand", "wetland": "field"}
SIDE_ROAD_WIDTH = {"motorway": 7.3, "trunk": 7.3, "primary": 7.0, "secondary": 6.5, "tertiary": 6.0,
                   "unclassified": 5.0, "residential": 5.5, "living_street": 5.0, "service": 3.5,
                   "track": 3.0, "unknown": 4.0}
MOUTH_SPLAY_M = {"motorway": 6.0, "trunk": 6.0, "primary": 6.0, "secondary": 5.0, "tertiary": 4.0, "unclassified": 3.0,
                 "residential": 3.0, "living_street": 2.5, "service": 1.5, "track": 1.0, "unknown": 1.5}   # bellmouth radius, by rule
# roadside log (data/roadside_reference.csv, from the onboard footage): feature -> material, height, width
ROADSIDE = {"stone_wall": ("stone_wall", 1.2, 0.5), "rendered_wall": ("wall_house", 1.5, 0.3),
            "bridge_parapet": ("stone_wall", 1.0, 0.5), "hedge": ("hedge", 1.8, 0.9), "hedge_bank": ("hedge", 1.5, 1.5),
            "earth_bank": ("bank", 1.2, 2.0), "rock_cutting": ("rock", 3.0, 1.5), "fence_wire": ("fence_wire", 1.1, 0.06),
            # 2008 circuit guide (CG08) rows; drawn only where the map and the canopy left the roadside empty
            "high_wall": ("stone_wall", 2.6, 0.5), "low_wall": ("stone_wall", 0.8, 0.4),
            "church_wall": ("stone_wall", 1.5, 0.5), "stone_wall_ivy": ("stone_wall", 1.1, 0.5),
            "stone_walls_check": ("stone_wall", 1.2, 0.5), "rock_face": ("rock", 3.0, 1.5)}
# race-day items from the same log: feature -> material, height, width, distance beyond the road edge
RACE_DAY = {"straw_bales": ("straw", 0.9, 0.5, 0.6), "air_fence": ("air_fence", 1.2, 0.8, 0.7),
            "temp_barrier": ("barrier_yellow", 1.1, 0.05, 0.6), "banner": ("banner", 1.0, 0.05, 0.9),
            "spectator_fence": ("barrier_yellow", 1.1, 0.05, 2.5),
            # 2008 circuit guide: padding on walls and single big bales
            "padded_wall": ("air_fence", 1.2, 0.6, 0.3), "padded_bale": ("straw", 1.4, 1.2, 0.6)}

# film survey (data/roadside_survey.csv, tools/film_survey.py; CLAUDE.md rule, Chris 11 Dec): edge -> material,
# height by class (low, mid, high), thickness. None = surveyed open: nothing is drawn and no rule may fill it.
SURVEY_EDGE = {"stone_wall": ("stone_wall", (0.8, 1.2, 1.8), 0.5), "rendered_wall": ("wall_house", (0.8, 1.3, 1.9), 0.3),
               "brick_wall": ("wall_brick", (0.8, 1.3, 1.9), 0.3), "garden_wall_low": ("wall_house", (0.6, 0.9, 1.2), 0.25),
               "bridge_parapet": ("stone_wall", (0.9, 1.1, 1.4), 0.5), "sod_bank": ("bank", (0.9, 1.3, 1.8), 1.6),
               "hedge_bank": ("hedge", (1.2, 1.6, 2.4), 1.5), "hedge": ("hedge", (1.0, 1.6, 2.4), 0.9),
               "fence_post_wire": ("fence_wire", (1.0, 1.1, 1.3), 0.06), "fence_timber": ("fence", (0.9, 1.2, 1.6), 0.08),
               "railings": ("metal", (0.9, 1.1, 1.4), 0.06), "armco": ("metal", (0.7, 0.75, 0.8), 0.08),
               "rock_cutting": ("rock", (1.5, 3.0, 5.0), 1.5),
               "open_grass": None, "open_moor": None, "pavement_only": None, "trees_no_boundary": None,
               # the building's own wall is the edge: nothing is drawn in front of it and no rule may add a garden wall
               # (villages pass 12 Dec: the value was unknown here, so a `building_front` row never claimed its cells and
               # a lower-ranked row, the map or the front-garden rule put a wall before a house the film has at the kerb)
               "building_front": None}
# T-066: the vertex tint of a dark-stained timber fence (survey_edge_fixes top "D"), over the dark timber cladding it is
# drawn in. ESTIMATED to read as the near black-brown of stained boards in the 2023 onboard at the Nook (1,230.6-1,231.8 s).
DARK_TIMBER_TINT = (0.62, 0.58, 0.55)
OPENING_M = {"drive": 4.0, "field_gate": 4.0, "junction_lane": 7.0, "junction_road": 10.0, "car_park": 8.0,
             "layby": 15.0, "forecourt": 12.0}   # gap cut in a film edge at a film opening (ESTIMATED widths)
WHITE_WALL = re.compile(r"white[- ]?washed|white-painted|whitened wall|white[- ](painted |rendered |washed )?(rubble |stone |concrete |bridge |gate |front |massive stone )*"
                        r"(wall|parapet|gatepost)", re.I)
# white walls v2 (15 Dec, review-v0.32.0 finding 7 / plan 7): the notes put other words between "white" and "wall"
# ("white retaining wall", "white garden wall", "white rendered low wall", "low white render wall"); WHITE_WALL missed
# them and 21 rows drew in wall_house (cream-tan) or stone. scenery.white_walls_v2 (not_white: rows whose frames show
# no white wall)
WHITE_WALL_ADJ = re.compile(r"\bwhite[- ](?:(?:painted|rendered|render|washed|retaining|garden|low|stepped|block|boundary|"
                            r"front|stone|rubble|concrete|curved|dressed|roadside|small|short|long|high|tall|bridge|gate|"
                            r"massive|mortared|coursed)[- ]){1,3}(?:wall|parapet|gatepost)s?\b", re.I)


def white_by_adj(c, notes, side, a, b):
    """True when scenery.white_walls_v2 is on, the note calls the wall white with words between ("white garden wall")
    and no not_white entry [from_m, to_m, side] holds the row's middle (a frame read: the wall there is not white)."""
    ww_ = c.get("white_walls_v2") or {}
    if not ww_.get("enabled", False) or not WHITE_WALL_ADJ.search(notes or ""):
        return False
    mid_ = (float(a) + float(b)) / 2
    return not any(float(f_) <= mid_ <= float(t_) and str(s_) in (side, "B")
                   for f_, t_, s_ in ww_.get("not_white") or [])
# a low wall painted blue to match its house (review-v0.24.0 finding 1: Kirk Michael 23,889-23,902 R, 2023 onboard 497.2-497.4 s);
# drawn as wall_white tinted to the house's render_blue (scenery.painted_walls: false = bare stone, as 0.24.0)
BLUE_WALL = re.compile(r"\bblue[- ](painted |rendered )?(low )?(front |garden )?wall", re.I)


class _Tinted:
    """A mesh whose faces all take one tint unless given their own (a painted wall's near detail)."""

    def __init__(self, m, tint):
        self._m, self._t = m, tint

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        return self._m.face(pts, normal, uv, tint=tint or self._t, vn=vn)

    def __getattr__(self, k):
        return getattr(self._m, k)


# trees the film notes put at the edge ("hedge and trees", "trees overhead"), not trees seen far off ("fields and trees beyond")
EDGE_TREES = re.compile(r"\btrees?\b|wooded|woodland|conifers?|\bpines?\b|plantation", re.I)
FAR_TREES = re.compile(r"(trees?|woodland|conifers?)[^;,.]{0,12}(beyond|in the distance|far\b)|(beyond|distant|far\b)[^;,.]{0,25}(trees?|woodland)", re.I)
OVER_TREES = re.compile(r"overh(ead|ang\w*)|tunnel|canopy|arch(ing|es)? over", re.I)
# a height the note states for the edge itself ("wall ~0.9 m", "about 2 m high"), not a width or a distance
NOTE_HEIGHT = re.compile(r"(?:~|about |approx\.? |around |roughly )(\d(?:\.\d+)?)(?:(?:-| to )\d(?:\.\d+)?)? ?m\b"
                         r"(?! (?:wide|behind|back|from|long|away|beyond|apart|in front|off))|\b(\d(?:\.\d+)?) ?m (?:high|tall)\b", re.I)
# a bank note whose stated height is the bank's, with its hedge on top ("grass bank about 1 m, gorse, hedge on top"), as
# tools/film_check.py BANK_THEN_HEDGE
BANK_THEN_HEDGE = re.compile(r"hedge (?:on|along) (?:the |its )?top|(?:topped|capped) (?:by|with)[^,;.]{0,30}hedge|hedge above", re.I)
RAIL_BARS = re.compile(r"vertical[- ]bars?|palisade|bar railings", re.I)    # railings of upright bars, not rails
RAIL_PIERS = re.compile(r"\b(?:stone|slate|brick|gate)?[- ]?(?:piers|pillars)\b", re.I)     # railings between piers
RAIL_FENCE = re.compile(r"post[- ]and[- ]rail|rail(ed)? fence|timber rails?\b|ranch|two-rail|three-rail|\brails\b", re.I)
NEWER_FILM = "video_harrison"   # the 2025 onboard: newer than the 2023 primary
BACKING_FILM = "video_car2022"  # the April 2022 road-car lap: open roads, so the edge behind a race barrier (barrier_backing_from_film)
CHANGES = {"fence_post_wire", "fence_timber", "railings", "armco", "open_grass", "open_moor", "open_verge"}   # come and go
SURVEY_SETBACK = {"0": 0.2, "1": 1.0, "2": 2.0, "3-5": 4.0, "5+": 6.0}
# where a race barrier of each set-back class stands (pipeline/dressing.py survey_barriers back_m: its road face)
BARRIER_BACK_M = {"0": 0.25, "1": 0.9, "2": 1.8, "3-5": 3.5, "5+": 5.5}


def setback_m(sb, default=1.0):
    """Metres of a survey set-back: a class (SURVEY_SETBACK) or, where a rule wrote one, a metre figure ("2.3")."""
    sb = str(sb or "").strip()
    if sb in SURVEY_SETBACK:
        return SURVEY_SETBACK[sb]
    try:
        return float(sb)
    except ValueError:
        return default


def setback_class(m):
    """The set-back to write for at least m metres: the nearest class that is not nearer and not 0.3 m further, else
    the metre figure itself (setback_m reads both)."""
    fit = [k for k, v in SURVEY_SETBACK.items() if m <= v <= m + 0.3]
    return min(fit, key=lambda k: SURVEY_SETBACK[k]) if fit else f"{m:.1f}"

# ---- buildings as the films show them (data/roadside_survey.csv `building` rows; accuracy pass, 12 Dec 2026)
FILM_RANK = {("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3,
             ("video_harrison", "med"): 2, ("video_2023", "low"): 1, ("video_harrison", "low"): 0.5}
# The 2022 road-car film (video_car2022: a slow open-road lap in April 2022, docs/film-2022-car.md; car2022 merge, 15 Dec
# 2026) ranks below the 2023 and 2025 films at the same confidence (its rule 3: the newer films win): its high and med
# readings beat only their low ones, and fill the cells they leave unclear or do not see. Below rank 2 it adds no
# building, opening or trees row (those passes take rank 2 and up): it names edges and gives a look to a building no
# newer film describes. Never a race-day source (its race kit is 2022 pre-TT dressing). scenery.film.car2022: false
# = the 2022 film is not read (as 0.34.0).
CAR2022_RANK = {("video_car2022", "high"): 1.6, ("video_car2022", "med"): 1.3, ("video_car2022", "low"): 0.3}
FILM_RANK.update(CAR2022_RANK)
CAR2022_ON = [True]


def _styles_paint_on():
    import styles as _st
    return _st.paint_on()


def with_car2022(rank):
    """A pass's film ranks with the 2022 road-car film's added (CAR2022_RANK) while scenery.film.car2022 is on."""
    return {**rank, **CAR2022_RANK} if CAR2022_ON[0] else {k: v for k, v in rank.items() if k[0] != "video_car2022"}
_FILM_WALL = [(r"blue[- /]gr[ea]y|gr[ea]y[- /]blue|slate[- ]blue", "render_blue_grey"), (r"(gr[ea]y[- /])?(mauve|lilac)", "render_mauve"),
              (r"\bteal\b|turquoise", "render_teal"),     # villages pass 12 Dec: paint the 2023 film shows in Kirk Michael
              (r"(tan|buff|yellow|brown|cream|sand\w*)[- ]brick", "brick_buff"), (r"white(washed)?|whitewash", "render_white"), (r"cream|beige|magnolia|buff|ivory", "render_cream"),
              (r"pebble-?dash", "pebbledash_buff"), (r"red[- ]brick|brick", "brick_red"),
              (r"(grey|gray|dark|manx|rubble|slate)[- ]stone|stone", "stone_manx"),
              (r"grey|gray", "pebbledash_grey"), (r"pink|salmon", "pastel_pink"), (r"yellow", "pastel_yellow"),
              (r"pale blue|light blue|blue", "pastel_blue"), (r"green", "pastel_green")]
_FILM_ROOF = [(r"red[- ]til|red roof|terracotta|orange til", "tile_red"), (r"brown[- ]til|brown roof", "tile_brown"),
              (r"grey til|gray til|concrete til|grey roof|gray roof", "tile_grey"), (r"slate", "slate_grey"),
              (r"til", "tile_brown"), (r"thatch", "thatch")]
HEDGE_ON_WALL = re.compile(r"hedge[^,;.]{0,25}(above|over|on top|atop|behind|along top)|(topped|capped) (by|with)[^,;.]{0,30}hedge|"
                           r"with[^,;.]{0,30}hedge|hedge on (low |a |the )?(stone |rendered |white |planter )?(wall|top)|"
                           r"wall (and|under|below)[^,;.]{0,20}hedge", re.I)
_FILM_SKIP = re.compile(r"door|car\b|cars\b|van\b|fence|gate|sign|banner|flag|hedge|garden wall|wall in front|porch|"
                        r"awning|gazebo|canopy|bin\b|barrier|bench|lawn|shed|window|quoin|shutter|trim|scaffold|"
                        r"conservatory|utility box|spectator|crowd|bike", re.I)
# Garden flowers are not paint (scenery.film_colour_skip_plants; Ago's Leap 1,477 R "grey slate bungalow below road level,
# pink flowers" drew a pink bungalow, review-v0.27.0 finding 6). [False] = as 0.27.0.
_FILM_SKIP_PLANTS = re.compile(r"flower|blossom|bloom|rhododendron|hydrangea|fuchsia|azalea|hanging basket", re.I)
FILM_SKIP_PLANTS = [True]
_FILM_STOREYS = [(r"single[- ]store?y|one[- ]store?y|1[- ]store?y|\bbungalow", 1), (r"1\.5|one and a half|dormer bungalow", 1.5),
                 (r"(two|2)(-3)?[- ]store?y", 2), (r"(three|3)[- ]store?y", 3), (r"(four|4)[- ]store?y", 4)]
# kind and, where the notes give no storey count, the storeys a row of that value has in the films (houses along the
# course are two storeys; the rule's three-storey urban terraces and flats are not in either film outside Ramsey)
_FILM_KIND = {"bungalow": ("detached", 1), "house_detached": ("detached", 2), "house_semi": ("semi", 2),
              "terrace": ("terrace", 2), "cottage": ("cottage", None)}
# footprint of a building the films saw where the map has none: (length along the road, depth) in metres. ESTIMATED.
FILM_FOOTPRINT = {"bungalow": (12.0, 8.0), "house_detached": (9.5, 7.5), "house_semi": (12.0, 8.0), "cottage": (9.0, 6.0),
                  "terrace": (24.0, 7.5), "pub": (16.0, 9.0), "hotel": (18.0, 10.0), "shop": (10.0, 8.0), "farm": (14.0, 7.0),
                  "hall": (14.0, 8.0), "chapel": (12.0, 8.0), "garage_workshop": (12.0, 8.0), "cafe": (10.0, 8.0),
                  "public_building": (14.0, 9.0), "school": (20.0, 10.0), "other": (11.0, 8.0)}
FILM_SETBACK_M = {"0": 0.6, "1": 1.5, "2": 2.5, "3": 3.5, "3-5": 4.5, "5+": 9.0, "": 7.0}


_COLOUR_WORD = r"(?:white|cream|magnolia|teal|turquoise|pink|blue|blue-grey|grey|gray|green|yellow|mauve|lilac|beige|buff)"


def film_building_style(value, notes):
    """Style facts read from one film `building` row: wall and roof looks, storeys and kind, only what the row
    states (SEEN). Clauses about doors, cars, fences and the like are skipped; a clause naming the roof gives
    the roof. Returns {} when the row says nothing usable."""
    out = {}
    walls = []
    n = (notes or "").lower()
    # a list of paint colours is one clause ("teal, cream and white terrace": the comma used to end the building at teal)
    n = re.sub(rf"\b({_COLOUR_WORD}),\s*(?=(?:pale |light |dark )?{_COLOUR_WORD}\b)", r"\1 and ", n)
    for clause in re.split(r"[,;]| with | behind | beyond ", n):
        if re.search(r"roof|\btil|slate", clause):
            for pat, look in _FILM_ROOF:
                if re.search(pat, clause):
                    out.setdefault("roof", look)
                    break
            if re.search(r"flat[- ]roof", clause):
                out["roof_shape"] = "flat"
            clause = re.sub(r"(\b\w+[- ])?(roofs?|til\w*|slates?)\b.*", "", clause)   # "cream render red-tile roofs" keeps "cream render"
        if _FILM_SKIP.search(clause) or (FILM_SKIP_PLANTS[0] and _FILM_SKIP_PLANTS.search(clause)):
            continue
        hits = sorted((m.start(), k_, look) for k_, (pat, look) in enumerate(_FILM_WALL) for m in [re.search(pat, clause)] if m)
        if walls:
            continue              # the first clause that names a colour is the building; later ones are its neighbours
        seen = set()
        for at, _, look in hits:
            if look not in seen and not (look == "pebbledash_grey" and "stone_manx" in seen) \
                    and not (look in ("pebbledash_grey", "pastel_blue") and seen & {"render_blue_grey", "render_mauve"}) \
                    and not (look in ("brick_red", "render_cream") and "brick_buff" in seen):   # "tan brick" is one colour
                walls.append(look)
                seen.add(look)
    if walls:
        out["wall"] = walls[0]
        out["film_walls"] = list(dict.fromkeys(walls))
        out["film_order"] = bool(re.search(r"\bthen\b", n))
        w = walls[0]
        out["chimney"] = "chimney_stone" if w.startswith("stone") else ("chimney_brick" if w.startswith("brick") else "chimney_render")
    for pat, k in _FILM_STOREYS:
        if re.search(pat, n):
            out["storeys"] = k
            break
    kind, st = _FILM_KIND.get(value, (None, None))
    if kind:
        out["kind"] = kind
        if st and "storeys" not in out:
            out["storeys"] = st
    if value == "cottage" and "storeys" not in out:
        out["storeys"] = 1.5
    return out


_FILM_CELLS = {}


def fix_on(c, f_):
    """A scenery.survey_edge_fixes / survey_tree_fixes entry is drawn: `enabled` (default true) and, when it names
    `switch: <scenery key>`, that key is not false (15 Dec, landmark pass E: each fix behind its own switch)."""
    if not f_.get("enabled", True):
        return False
    return switch_on(c, f_.get("switch"))


def switch_on(c, sw):
    """A row's or entry's `switch`: empty = always; `key` = while scenery.key is not false; `!key` = while it is false
    (the old reading a switch replaces); terms joined by `&` must all hold (0.35.0: a re-placed row that needs both its
    own switch and the one it already had, e.g. `braddan_bridge_wall_end&braddan_wall_hedge`)."""
    for term in str(sw or "").split("&"):
        term = term.strip()
        if not term:
            continue
        on = c.get(term.lstrip("!"), True) is not False
        if on == term.startswith("!"):
            return False
    return True


# ---- T-007 wall_end_under_hedge ----
def wall_end_taper(cfg, taper, got, n10, c_first, c_last):
    """scenery.wall_end_under_hedge (T-007, review-v0.36.0 finding 4 / plan item 8): a wall run that starts right after,
    or ends right before, a hedge or hedge bank on the same side (the 10 m cell next to its first or last cell won by
    one of cfg["hedges"]) starts low under the hedge and rises to its full height over ramp_m, instead of a square
    end block standing in front of the hedge. Greeba 9,856 L: the 2023 onboard (203.8-204.3 s) shows the dry stone wall
    low under the trimmed hedge, which runs on over it; the build stood a 1.2 m square stone end a metre in front of the
    hedge's end. SEEN: the place; ESTIMATED: start_share, ramp_m. Combines with a film_edge_taper already on the run
    (the lower of the two at each end). taper: (r0, r1, L0, L1) or None. Returns (taper, ends changed)."""
    hv = tuple(cfg.get("hedges", ("hedge", "hedge_bank")))
    share = float(cfg.get("start_share", 0.4))
    ramp = float(cfg.get("ramp_m", 6.0))
    r0, r1, L0, L1 = taper if taper is not None else (1.0, 1.0, ramp, ramp)
    n = 0
    for end, c_ in ((0, c_first - 1), (1, c_last + 1)):
        g = got[c_] if 0 <= c_ < n10 else None
        if not g or g[1] not in hv:
            continue
        if end == 0 and share < r0:
            r0, L0, n = share, max(L0, ramp) if r0 < 1.0 else ramp, n + 1
        elif end == 1 and share < r1:
            r1, L1, n = share, max(L1, ramp) if r1 < 1.0 else ramp, n + 1
    if not n:
        return taper, 0
    return (r0, r1, L0, L1), n
# ---- end T-007 ----


def film_edge_cells(path):
    """(side, 10 m cell) -> (edge value, setback class, notes) of the film survey there, best row first (ranks as
    _survey_edges). For generators that place something from the map and must not contradict the film
    (landmarks._map_bridges), and for what grows on a bank (_cut_slope reads gorse, bracken, heather in the notes)."""
    path = Path(path)
    if path not in _FILM_CELLS:
        best = {}
        if path.exists():
            for r in csv.DictReader(path.open(encoding="utf-8")):
                q = with_car2022(FILM_RANK).get((r["film"], r["confidence"]), 0)
                if r["kind"] != "edge" or q < 1 or r["value"] == "unclear":      # 2025 low rows are not drawn
                    continue
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                    for c10 in range(max(0, int(a // 10)), int(np.ceil(b / 10))):
                        if q > best.get((side, c10), (0,))[0]:
                            best[(side, c10)] = (q, r["value"], r["setback"], r.get("notes") or "")
        _FILM_CELLS[path] = {k_: v[1:] for k_, v in best.items()}
    return _FILM_CELLS[path]


BARE_STRAW = [False]          # set from scenery.bare_straw
BALES_AS = ["sheeted"]        # scenery.bales_as: sheeted (films 2023-25) or bales (wrapped, as logged)


def race_colour(feature, mat, notes):
    """Material for a race-day run in the colour the films show at that place (data/roadside_reference.csv
    notes): air fences red (default), blue (Braddan, Sulby Bridge), white (Windy Corner, Mountain), red-white
    (Keppel Gate); bales straw (default), white- or orange-wrapped, red-white wrapped or padded."""
    n = notes.lower()
    if feature == "air_fence":
        if "red-white" in n or "red and white" in n:
            return "barrier_red_white"
        if "blue" in n:
            return "air_fence_blue"
        if "white" in n:
            return "air_fence_white"
        return mat
    if feature in ("straw_bales", "padded_bale"):
        if "red-white" in n or "red and white" in n:
            return "barrier_red_white"
        if not BARE_STRAW[0] and BALES_AS[0] == "sheeted":
            # 2025 onboard (docs/film-2025-harrison.md 2b): no bales anywhere on the lap; fast places have block
            # barriers under plain blue sheeting about 1.2 m high (Chris approved the swap, 11 Dec)
            return "air_fence_blue"
        if "red padded" in n:
            return "air_fence"
        if "orange" in n:
            return "bale_orange"
        if "white" in n:
            return "bale_white"
        # No colour in the film note: bare straw was replaced by wrapped foam and bales from 2011 (about 2,000;
        # Recticel barriers in the 2023 kit list, review-v15 4.1 item 4), so a 2025 run shows wrapped white
        # (scenery.bare_straw: true for the old look)
        if not BARE_STRAW[0]:
            return "bale_white"
    return mat


# marshal posts are modelled one by one (street_furniture.marshal_post_board, via Scenery._log_items)
# Race-day barriers are yellow crowd-control barriers hooked end to end (Chris, 7 Dec): steel panels
# 2.3 m long and 1.1 m high on flat feet. Drawn bar by bar, so no texture is needed.
PANEL = dict(length_m=2.3, gap_m=0.04, height_m=1.1, clear_m=0.12, bars=7, tube_m=0.035, foot_m=0.55)
PANEL_FEATURES = ("temp_barrier", "spectator_fence")
SINGLE_LENGTH_M = {"marshal_post": 2.5, "padded_bale": 3.0}     # length of a one-off item; others default to 12 m
WALL_LIKE = {"wall": ("stone_wall", 1.2, 0.35), "retaining_wall": ("stone_wall", 1.0, 0.4),
             "hedge": ("hedge", 1.7, 0.9), "fence": ("fence_wire", 1.2, 0.06), "guard_rail": ("metal", 0.75, 0.08),
             "city_wall": ("stone_wall", 2.5, 0.6)}


def load(path: Path, area, kind_filter=None):
    """Features from an Overture parquet whose geometry meets `area` (BNG metres)."""
    if not path.exists():
        return []
    x0, y0, x1, y1 = area.bounds
    lon0, lat0 = TO_GRID.transform(x0, y0, direction="INVERSE")
    lon1, lat1 = TO_GRID.transform(x1, y1, direction="INVERSE")
    t = pq.read_table(path)
    bb = t.column("bbox").to_pylist()
    keep = [i for i, b in enumerate(bb) if b["xmin"] < lon1 and b["xmax"] > lon0 and b["ymin"] < lat1 and b["ymax"] > lat0]
    out = []
    if not keep:                                    # nothing of this kind near the section (pyarrow cannot take an empty list)
        return out
    for r in t.take(keep).to_pylist():
        if kind_filter and not kind_filter(r):
            continue
        g = shapely.transform(wkb.loads(r["geometry"]), lambda c: np.c_[TO_GRID.transform(c[:, 0], c[:, 1])])
        if g.is_valid and g.intersects(area):
            out.append((r, g))
        elif not g.is_valid:
            g = g.buffer(0)
            if g.intersects(area):
                out.append((r, g))
    return out


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)



def placed_growth_stripped(note: str, growth: str) -> str:
    """The note without the gorse, scrub or bracken it places off the bank (review-v0.23.0 finding 1, plan item 5):
    "with gorse behind", "bracken beyond", "gorse in the field", "open field with gorse". Within one clause (commas and
    semicolons end it), so "gorse; dry-stone wall behind" keeps its gorse."""
    g = f"(?:{growth})"
    where = r"(?:behind|beyond|in the fields?|in fields|above|up the (?:slope|hill)|on the hillside)"
    note = re.sub(rf"\b{g}\w*(?:[ /-]+(?!{where})[\w/-]+){{0,3}}?[ ]+{where}\b", " ", note, flags=re.I)
    note = re.sub(rf"\b(?:behind|beyond|fields?)\b(?:[ ]+[\w-]+){{0,2}}?[ ]+(?:with |of )?{g}\w*", " ", note, flags=re.I)
    return note

class Surface:
    """Ground height anywhere in the build: the corridor grid (by station and offset), else the far terrain."""

    def __init__(self, pe, pn, te, tn, off2, Z, grid):
        self.pe, self.pn, self.te, self.tn = pe, pn, te, tn
        self.off2, self.Z = off2, Z
        self.tree = cKDTree(np.c_[pe, pn])
        self.grid = grid

    def terrain(self, e, n):
        """Height of the terrain mesh: fine cells near the road, coarse cells beyond, each cell split
        on the diagonal from (i, j) to (i+1, j+1) as written by build_track."""
        gr = self.grid
        xf, yf, G, f, fine, g = gr["xf"], gr["yf"], gr["G"], gr["f"], gr["fine"], gr["g"]
        I = np.clip(((e - xf[0]) // g).astype(int), 0, fine.shape[0] - 1)
        J = np.clip(((n - yf[0]) // g).astype(int), 0, fine.shape[1] - 1)
        isfine = fine[I, J]
        size = np.where(isfine, g / f, g)
        step = np.where(isfine, 1, f)
        fx = np.clip((e - xf[0]) / size, 0, None)
        fy = np.clip((n - yf[0]) / size, 0, None)
        i, j = fx.astype(int), fy.astype(int)
        u, v = fx - i, fy - j
        i, j = i * step, j * step
        i = np.clip(i, 0, len(xf) - 1 - step)
        j = np.clip(j, 0, len(yf) - 1 - step)
        g00, g10, g01, g11 = G[i, j], G[i + step, j], G[i, j + step], G[i + step, j + step]
        return np.where(u >= v, g00 + u * (g10 - g00) + v * (g11 - g10), g00 + v * (g01 - g00) + u * (g11 - g01))

    def station_offset(self, e, n):
        _, i = self.tree.query(np.c_[e, n])
        de, dn = e - self.pe[i], n - self.pn[i]
        return i, de * -self.tn[i] + dn * self.te[i], de * self.te[i] + dn * self.tn[i]

    def __call__(self, e, n):
        e, n = np.atleast_1d(np.asarray(e, float)), np.atleast_1d(np.asarray(n, float))
        i, o, along = self.station_offset(e, n)
        rows = self.off2[i]
        inside = (o >= rows[:, 0]) & (o <= rows[:, -1]) & (np.abs(along) < 1.5)
        z = self.terrain(e, n)
        if inside.any():
            r, oi, ii = rows[inside], o[inside], i[inside]
            j = np.clip((r < oi[:, None]).sum(axis=1), 1, r.shape[1] - 1)
            a, b = r[np.arange(len(j)), j - 1], r[np.arange(len(j)), j]
            t = np.clip((oi - a) / np.maximum(b - a, 1e-6), 0, 1)
            z[inside] = self.Z[ii, j - 1] * (1 - t) + self.Z[ii, j] * t
        return z


class OnPads:
    """A Surface whose height on a junction layout's tarmac is the pad's own (T-082; junction_layouts.Layouts.stand):
    for what stands on the pad (race barriers, signs). Everything else of the Surface passes through."""

    def __init__(self, surface, layouts):
        self._surface, self._layouts = surface, layouts

    def __getattr__(self, name):
        return getattr(self._surface, name)

    def __call__(self, e, n):
        return self._layouts.stand(e, n, self._surface(e, n))


class Mesh:
    """Collects faces for one material in one chunk; orients every face to a wanted normal."""
    uv_mismatch = 0             # faces given the wrong number of UVs (padded; reported by the build)

    def __init__(self):
        self.v: list = []
        self.f: list = []
        self.vt: list = []
        self.vc: list = []          # per-vertex tint (1, 1, 1 = none), multiplied into the vertex colour
        self.tinted = False
        self.tris = 0
        self.vn = None              # per-vertex shading normals (pipeline/normals.py), None = faceted
        self.vn_given: dict = {}    # vertex index -> normal set by the generator itself (leaf and shrub cards)
        self.near_f: list = []      # faces drawn in LOD0 only (near detail, item 3); the rest is copied into LOD1 (_lod_fill)
        self.mark_near = False      # while True, every face added is near detail

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        """vn: a shading normal per corner (same order as pts), for faces lit as part of a volume (cards).
        tint: one (r, g, b) for the face, or one per corner (a list of len(pts) triples: moor cards darkened at the foot)."""
        per_corner = tint is not None and len(tint) == len(pts) and np.ndim(tint) == 2
        pts = [np.asarray(p, float) for p in pts]
        if np.linalg.norm(np.cross(pts[1] - pts[0], pts[2] - pts[0])) < 1e-6 and \
                (len(pts) == 3 or np.linalg.norm(np.cross(pts[2] - pts[0], pts[3] - pts[0])) < 1e-6):
            return                                      # no area: nothing to draw
        uv = list(uv) if uv is not None else [(0.5, 0.5)] * len(pts)
        if len(uv) != len(pts):
            # One UV per corner, always: the OBJ writer gives a face's v and vt the same index, so a short UV
            # list shifts every later face's UVs and Blender's importer then merges and drops objects (v16l).
            Mesh.uv_mismatch += 1
            mean = tuple(np.mean(np.asarray(uv, float), axis=0)) if uv else (0.5, 0.5)
            uv = (uv + [mean] * len(pts))[:len(pts)]
        if normal is not None:
            nrm = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            if len(pts) == 4:
                nrm = nrm + np.cross(pts[2] - pts[0], pts[3] - pts[0])
            if np.dot(nrm, normal) < 0:
                pts, uv = pts[::-1], uv[::-1]
                vn = vn[::-1] if vn is not None else None
                tint = list(tint)[::-1] if per_corner else tint
        k = len(self.v)
        if vn is not None:
            for q, nq in enumerate(vn):
                self.vn_given[k + q] = nq
        self.v.extend(pts)
        self.vt.extend(uv)
        if per_corner:
            self.vc.extend([tuple(float(c_) for c_ in t_) for t_ in tint])
        else:
            self.vc.extend([tint or (1.0, 1.0, 1.0)] * len(pts))
        self.tinted |= tint is not None
        self.f.append(list(range(k, k + len(pts))))
        if self.mark_near:
            self.near_f.append(len(self.f) - 1)
        self.tris += len(pts) - 2


class _Both:
    """lay.mesh(..., lod="both"): faces go to LOD0 and LOD1 alike. Anything but .face() reads LOD0."""

    def __init__(self, m0, m1):
        self._m0, self._m1 = m0, m1

    def face(self, *a, **k):
        self._m0.face(*a, **k)
        self._m1.face(*a, **k)

    def __getattr__(self, name):
        return getattr(self._m0, name)


class Layer:
    """name -> {material -> Mesh}, chunked by station so the game can cull. A mesh that reaches
    MAX_TRIS triangles is continued in a new one (material key "name#2", "#3"...), so no object passes
    the GMT limit however dense the chunk."""
    MAX_TRIS = 16000

    kind_map: dict = {}         # e.g. {"Buildings": "BldBack"} while far buildings are drawn
    merge: dict = {}            # kind -> n: n neighbouring chunks share one object (scenery.chunk_merge)
    # kind -> m: the kind's objects are cut further into world cells m metres square within each chunk (scenery.chunk_grid),
    # named <Kind>_<chunk><a, b, ... aa>, so the game's per-object draw and LOD distances act at that scale (a 250 m chunk
    # of moor plants is about 160 m in radius: its LOD0 reached 220 m and its far cards 375 m; review-v16w finding 2)
    grid: dict = {}
    # Two-level instances (item 2b, config/track.yaml performance.lod; set by build_track before the scenery build):
    # the kinds that may have a LOD1, e.g. {"Walls", "Hedges"}. Empty (lod off, or object_lodding false): every
    # lod=1 part is thrown away and lod="both" parts go to LOD0 only, so the output is a single mesh as up to v16u.
    lod_kinds: set = set()

    def __init__(self, chunk_of):
        self.chunk_of = chunk_of
        self.parts: dict[tuple[str, str], Mesh] = {}
        self._last: dict[tuple[str, str], tuple[str, str]] = {}
        # LOD1 (far) meshes, keyed exactly as their LOD0 partner in self.parts (same object name and material#split),
        # so the two share a chunk and the game measures both levels from one point. Written to lod1_sNN.obj as
        # <LOD0 object name>_LOD1; no tool that reads scenery_*.obj (collision, crowds, film check) sees them.
        self.parts_lod1: dict[tuple[str, str], Mesh] = {}
        self.lod1_dropped = 0       # lod=1 faces asked for while LOD is off for the kind (counted, not drawn)

    def _base_name(self, kind, e, n):
        """Object name of `kind` for the point (e, n): its chunk, merged (merge) or cut into cells (grid)."""
        c = self.chunk_of(e, n)
        k = int(self.merge.get(kind, 1))
        if k > 1:                   # fewer, larger objects for far or small kinds: fewer draw calls
            c = (c - 1) // k * k + 1
        g = float(self.grid.get(kind, 0) or 0)
        if g <= 0:
            return f"{kind}_{c:03d}"
        cells = self.__dict__.setdefault("_cells", {}).setdefault((kind, c), {})
        i = cells.setdefault((int(e // g), int(n // g)), len(cells))
        sfx = chr(97 + i) if i < 26 else chr(96 + i // 26) + chr(97 + i % 26)
        return f"{kind}_{c:03d}{sfx}"

    def mesh(self, kind, material, e, n, lod=0):
        """The mesh of `kind` and `material` for the chunk at (e, n).

        lod (item 2b, docs/performance.md "Two-level instances"):
          0       near detail: drawn from the car to the kind's switch distance (performance.lod.kinds), or to its
                  full draw distance when the kind has no LOD1 or LOD is off. Collision hulls are built from it.
          1       far stand-in: drawn from the switch to the kind's draw distance. Thrown away when LOD is off for
                  the kind, so a generator can always emit both and the switch decides.
          "both"  the same faces in both levels (a part that needs no simpler version). Supports .face() only;
                  with LOD off it is plain LOD0.
        Emit a segment's LOD0 faces before its LOD1 faces: LOD1 follows LOD0 into the same object split."""
        kind = self.kind_map.get(kind, kind)
        surface_check.guard(kind, material)     # a collidable kind in a material with no surface: stop now, not at the scene write
        surface_check.film_class_guard(kind, material)   # RaceDay / Walls / Furniture with no film-check class: stop now
        if lod not in (0, None):
            on = kind in self.lod_kinds
            if lod == 1 and not on:
                self.lod1_dropped += 1
                return Mesh()           # a throwaway: LOD off for this kind
            if lod == "both":
                m0 = self.mesh(kind, material, e, n)
                return _Both(m0, self._lod1_of(kind, material, e, n)) if on else m0
            return self._lod1_of(kind, material, e, n)
        base = (self._base_name(kind, e, n), material)
        key = self._last.get(base, base)
        m = self.parts.setdefault(key, Mesh())
        if m.tris >= self.MAX_TRIS:
            k = 2 if key == base else int(key[1].split("#")[1]) + 1
            key = (base[0], f"{material}#{k}")
            self._last[base] = key
            m = self.parts.setdefault(key, Mesh())
        return m

    def reserve(self, kind, material, e, n, tris):
        """Start a new split now if `tris` more triangles would take the current one past MAX_TRIS (near detail, item 3:
        a whole wall's LOD0 is added after one fetch, and its LOD1 must share the split)."""
        kind = self.kind_map.get(kind, kind)
        base = (self._base_name(kind, e, n), material)
        key = self._last.get(base, base)
        m = self.parts.get(key)
        if m is not None and m.tris and m.tris + tris > self.MAX_TRIS:
            nk = 2 if key == base else int(key[1].split("#")[1]) + 1
            self._last[base] = (base[0], f"{material}#{nk}")

    def _lod1_of(self, kind, material, e, n):
        """LOD1 mesh paired with the LOD0 object the same call would fill now (same chunk, same split)."""
        base = (self._base_name(kind, e, n), material)
        key = self._last.get(base, base)
        self.parts.setdefault(key, Mesh())       # LOD0 partner exists (may stay empty: then the LOD1 is dropped)
        return self.parts_lod1.setdefault(key, Mesh())

    def lod1_layer(self):
        """The LOD1 meshes that have a non-empty LOD0 partner, as a Layer-like object for write_obj/normals."""
        orphans = [k for k, m in self.parts_lod1.items() if m.f and not (k in self.parts and self.parts[k].f)]
        self.lod1_orphans = len(orphans)
        return type("Lod1", (), {"parts": {k: m for k, m in self.parts_lod1.items()
                                           if m.f and k in self.parts and self.parts[k].f}})()

    def look(self, kind, look, e, n, pts, normal=None, corners=True):
        """A face in the atlas cell of `look` (see styles.ATLAS), or in its textured family when it has one
        (styles.FAMILY), so landmarks, bridges and furniture in stone, brick or render get real texture too."""
        if family_of(look) is not None:
            return self.textured(kind, look, e, n, pts, normal, corners)
        atlas, _ = CELLS[look]
        self.mesh(kind, atlas, e, n).face(pts, normal, cell_uv(look, corners, len(pts)))

    def textured(self, kind, look, e, n, pts, normal=None, corners=True, house=(1.0, 1.0, 1.0)):
        """A building face: in its textured family material (styles.FAMILY) tinted for the look and the
        house, or in the atlas when the look has no family."""
        fam = family_of(look)
        if fam is None:
            atlas, _ = CELLS[look]
            return self.mesh(kind, atlas, e, n).face(pts, normal, cell_uv(look, corners, len(pts)))
        mat, tint = fam
        house = paint_house(look, house) or (1.0, 1.0, 1.0)
        self.mesh(kind, mat, e, n).face(pts, normal, None, tuple(min(t * h, 1.0) for t, h in zip(tint, house)))


def _poisson_from_u(lam, u):
    """Poisson counts by inversion: the smallest k whose cumulative probability reaches u (u: uniform numbers fixed by
    place, styles.place_uniform). T-065: a count drawn this way belongs to its place, not to the order of the draws."""
    lam = np.asarray(lam, float)
    u = np.asarray(u, float)
    k = np.zeros(len(lam), int)
    p = np.exp(-lam)
    F = p.copy()
    for kk in range(1, 64):
        more = u > F
        if not more.any():
            break
        k[more] += 1
        p = p * lam / kk
        F = F + p
    return k


class Scenery:
    def __init__(self, cfg, root: Path, pe, pn, te, tn, half, st, pit_rows=None, rng_seed=1):
        self.c = {**DEFAULTS, **(cfg.get("scenery") or {})}
        hedge_forms.configure(self.c)       # T-133 (scenery.hedge_forms_t133): round crowns, relief
        hedge_bodies.configure(self.c)      # T-140 (scenery.hedge_bodies_t140): hedge bodies
        FILM_SKIP_PLANTS[0] = bool(self.c.get("film_colour_skip_plants", True))
        CAR2022_ON[0] = bool((self.c.get("film") or {}).get("car2022", True))
        _FILM_CELLS.clear()                 # film_edge_cells is cached per file: the switch may differ between builds
        import film_buildings as _fb
        _fb.SKIP_PLANTS[0] = FILM_SKIP_PLANTS[0]
        import styles as _styles
        _trt = self.c.get("tile_red_t123") or {}
        _styles.TILE_RED_AS[0] = str(_trt.get("look", "tile_red_brown")) if _trt.get("enabled", False) else None
        _pt = self.c.get("paint_t137") or {}       # T-137: house paint as the films show it (styles.PAINT_T137)
        _styles.PAINT_T137[0] = dict(_pt) if _pt.get("enabled", False) else None
        self.root = root
        self.pe, self.pn, self.te, self.tn, self.half, self.st = pe, pn, te, tn, half, st
        self.le, self.ln = -tn, te
        self.line = LineString(np.c_[pe, pn])
        self.rng = np.random.default_rng(rng_seed)
        self.pit_rows = pit_rows if pit_rows is not None else np.zeros(len(st), bool)
        reach = self.c["reach_m"]
        self.area = self.line.buffer(reach + 50)
        raw = root / "data/raw"
        self.buildings = load(raw / "iom_building.parquet", self.line.buffer(self.c["building_reach_m"]),
                              lambda r: not r.get("is_underground"))
        self.landuse = load(raw / "iom_land_use.parquet", self.area)
        self.landcover = load(raw / "iom_land_cover.parquet", self.area)
        self.land = load(raw / "iom_land.parquet", self.area)
        self.water = load(raw / "iom_water.parquet", self.area)
        self.infra = load(raw / "iom_infrastructure.parquet", self.area)
        self.places = load(raw / "iom_place.parquet", self.line.buffer(self.c["building_reach_m"] + 50))
        self.segments = load(raw / "iom_segments.parquet", self.line.buffer(max(self.side_reach().values()) + 10),
                             lambda r: r["subtype"] == "road")
        self.stats = {}
        self._film_buildings()
        self._ground_layers()

    # ------------------------------------------------------------------ ground materials
    def _ground_layers(self):
        layers: list[tuple[str, object]] = []

        def add(mat, g):
            if mat and g.geom_type in ("Polygon", "MultiPolygon"):
                layers.append((mat, g))
        cover_scrub, scrub_at = [], None
        for r, g in self.landcover:
            if LANDCOVER.get(r["subtype"]) == "scrub" and g.geom_type in ("Polygon", "MultiPolygon"):
                cover_scrub.append(g)          # kept apart: mapped farmland may win over it (farmland_over_cover)
                scrub_at = len(layers) if scrub_at is None else scrub_at
                continue
            add(LANDCOVER.get(r["subtype"]), g)
        for r, g in self.landuse:
            add(LANDUSE.get(r["class"]) or LANDUSE.get(r["subtype"]), g)
        for r, g in self.land:
            add(LAND.get(r["class"]) or LAND.get(r["subtype"]), g)
        for r, g in self.infra:
            if r["class"] in ("parking", "parking_space"):
                add("carpark", g)
            elif r["subtype"] == "pedestrian" or r["class"] in ("platform",):
                add("hardstanding", g)
        for r, g in self.water:
            # "ocean" / "physical sea" polygons are named sea areas that can overlap land: skip them
            if not r.get("is_intermittent") and r["subtype"] not in ("human_made", "ocean", "physical"):
                add("water", g)
        # Enclosed farmland as the map draws it (meadow, farmland...), apart from the satellite land cover's "grass",
        # which on the Mountain is open moor grass: above the moor line only this stays green field (in_pasture).
        farm = [g for r, g in self.landuse if (LANDUSE.get(r["class"]) or LANDUSE.get(r["subtype"])) == "field"
                and r["class"] != "grassland" and g.geom_type in ("Polygon", "MultiPolygon")]
        self.pasture = unary_union(farm).intersection(self.area) if farm else None
        if self.pasture is not None:
            shapely.prepare(self.pasture)
        # The satellite land cover's "shrub" (scrub, the moor mosaic) used to beat the map's meadows and farmland, as the
        # union per material keeps a material's first place in the order and the cover's "grass" put field first: from
        # Ballacraine to Ballaugh most mapped fields were drawn as moor (capture review 0.19.2 WP7, mf_fld at 16.8 km:
        # 6,786 of 7,000 ground faces within 150 m scrub, the map has meadow there). scenery.farmland_over_cover
        # (default on) takes the enclosed farmland (self.pasture: meadow, farmland... not "grassland") out of the cover's
        # scrub, so the map's field shows there and takes the field parcel tint. A map's own scrub/heath (iom_land) stays.
        # SEEN: green enclosed fields beside the road at 16-17 km (2023 onboard, Harrison 2025). Off = 0.19.2.
        if cover_scrub:
            cs = unary_union(cover_scrub)
            if self.c.get("farmland_over_cover", True) and self.pasture is not None:
                before_ = cs.intersection(self.area).area
                cs = cs.difference(self.pasture)
                self.stats["cover_scrub_to_field_ha"] = round((before_ - cs.intersection(self.area).area) / 1e4, 1)
            layers.insert(scrub_at, ("scrub", cs))          # its old place in the order
        # union per material, in priority order (later wins)
        order, merged = [], {}
        for m, g in layers:
            if m not in merged:
                order.append(m)
                merged[m] = []
            merged[m].append(g)
        self.ground = []
        for m in order:
            u = unary_union(merged[m]).intersection(self.area)
            shapely.prepare(u)
            self.ground.append((m, u))
        # paved areas seen in the films (config/landmarks.yaml `type: ground`: car parks, forecourts, squares)
        # go on top of the map's ground
        from landmarks import ground_areas
        for m, u in ground_areas(self):
            shapely.prepare(u)
            self.ground.append((m, u))
        cl = [u for _, u in ground_areas(self, "clear")]
        self.film_clear = unary_union(cl) if cl else None       # places a film shows open: no trees, tents, vehicles
        if self.film_clear is not None:
            shapely.prepare(self.film_clear)

    # ------------------------------------------------------------------ Grandstand, pits and paddock
    def _at(self, station, off_left):
        """Point `off_left` metres left (+) or right (-) of the centre line at a station (wraps round a lap)."""
        step = float(np.median(np.diff(self.st)))
        lap_ = getattr(self, "lap_m", None)
        if lap_:                        # a test section by the start (grandstand: true): lap stations, kept inside it
            station = self._sec_station(station)
            i = int(np.clip(round((station - self.st[0]) / step), 0, len(self.st) - 1))
        else:
            i = int(round((station - self.st[0]) / step)) % (len(self.st) - 1)
        return np.array([self.pe[i] + self.le[i] * off_left, self.pn[i] + self.ln[i] * off_left]), i

    def _sec_station(self, station):
        """On a test section by the start (build_track: grandstand: true, lap_m set), the lap station `station` (which
        may be negative, before the line) as this section's own station: wrapped by a lap when that lands inside."""
        lap_ = getattr(self, "lap_m", None)
        if not lap_:
            return station
        for s_ in (station, station + lap_, station - lap_):
            if self.st[0] - 0.5 <= s_ <= self.st[-1] + 0.5:
                return s_
        return station

    def _in_sec(self, station):
        """False only on a test section by the start for a lap station outside it (nothing is drawn there)."""
        if not getattr(self, "lap_m", None):
            return True
        s_ = self._sec_station(station)
        return bool(self.st[0] - 0.5 <= s_ <= self.st[-1] + 0.5)

    def add_grandstand(self, g: dict, pit_width: float):
        """The start area from config/track.yaml `grandstand`: the paddock as hard ground behind the
        Grandstand (called before the ground is classified); build() then adds the pit wall, the
        scoreboard and the paddock awnings."""
        self.gs, self.pit_width = g or {}, pit_width
        self.paddock = None
        side = 1.0 if getattr(self, "pit_side", 0) == 0 else -1.0
        ap = self.gs.get("apron")
        if ap:                                          # concrete between the pit lane and the Grandstand (photographs 2013-2023)
            stations = np.arange(ap["from_m"], ap["to_m"] + 1, 5.0)
            near, far = [], []
            ps_ = getattr(self, "pit_shift", None)
            xl_ = getattr(self, "exit_lane", None) or {}
            for s_ in stations:
                _, i = self._at(s_, 0.0)
                w_ = pit_width
                if xl_.get("enabled", False) and s_ >= float(xl_["from_m"]) and ps_ is not None and len(ps_) == len(self.st):
                    w_ = max(float(ps_[i]), 0.5)        # pit.exit_lane: the apron comes in to the narrowed strip
                near.append(self._at(s_, side * (self.half[i] + w_ - 0.5))[0])
                far.append(self._at(s_, side * (self.half[i] + ap["to_beyond_edge_m"]))[0])
            area = Polygon(near + far[::-1]).buffer(0)
            self.stats["grandstand_apron_m2"] = int(area.area)
            self.ground.append((ap.get("material", "hardstanding"), area))
        pd = self.gs.get("paddock")
        if not pd:
            return
        stations = np.arange(pd["from_m"], pd["to_m"] + 1, 5.0)
        near = [self._at(s_, side * pd["near_m"])[0] for s_ in stations]
        far = [self._at(s_, side * pd["far_m"])[0] for s_ in stations]
        parts = [Polygon(near + far[::-1]).buffer(0)]
        start, _ = self._at(0.0, 0.0)
        for r, geom in self.landuse:                   # mapped playing fields beside the Grandstand
            if r["class"] != "pitch" or geom.geom_type != "Polygon" or geom.area < pd.get("min_field_m2", 5000):
                continue
            c = geom.centroid
            off = (c.x - start[0]) * self.le[0] + (c.y - start[1]) * self.ln[0]
            if np.hypot(c.x - start[0], c.y - start[1]) < pd.get("fields_within_m", 520) and off * side > 0:
                parts.append(geom)
        self.stats["paddock_fields_from_map"] = len(parts) - 1
        area = unary_union(parts)
        for r, geom in self.buildings:
            if geom.intersects(area):
                area = area.difference(geom.buffer(2.0))
        self.paddock = area
        self.stats["paddock_m2"] = int(area.area)
        shapely.prepare(area)
        self.ground.append((pd.get("material", "hardstanding"), area))

    def _grandstand(self, lay, surface, P):
        gs = getattr(self, "gs", {})
        left = getattr(self, "pit_side", 0) == 0
        side = 1.0 if left else -1.0

        def run(a, b, off):
            return np.array([self._at(s_, off)[0] for s_ in np.arange(a, b + 0.1, 2.0) if self._in_sec(s_)]).reshape(-1, 2)
        w = gs.get("pit_wall")
        xl_ = getattr(self, "exit_lane", None) or {}
        if w and xl_.get("enabled", False):
            # pit.exit_lane (course.yaml): the pit wall, its refuelling stands and the exit hut end where the strip starts
            # to narrow (SEEN 2023 onboard 11.3 s: the brown hut at the wall's end, the lane funnelling into one lane
            # along the stone wall beyond it). ESTIMATED: the station (the map's fence ends at -10)
            w = {**w, "to_m": min(float(w["to_m"]), float(xl_["from_m"]))}
        if w:                                           # between the road and the pit lane
            _, i = self._at(w["from_m"], 0.0)
            d = run(w["from_m"], w["to_m"], side * (self.half[i] + w["gap_m"]))
            w = w if len(d) > 1 else None               # a test section by the start that holds none of it
        if w:
            if w.get("look"):
                # a smooth cast-concrete barrier with a level top (film 2023, 1266.0-1268.0 s), not a rubble field wall
                # with a wandering top; logged as an edge like any wall, so boards and crowd treat it the same
                self.__dict__.setdefault("edge_log", []).append((d, float(w.get("height_m", 1.0)), 0.3, "stone_wall", "Walls", 0.0))
                lm_.pit_wall(lay, d, surface(d[:, 0], d[:, 1]), P, w.get("height_m", 1.0), 0.3, w["look"])
            else:
                self._wall(lay, d, w.get("height_m", 1.0), 0.3, "stone_wall", surface, P, kind="Walls")
            fs_ = gs.get("fuel_stands")
            if fs_ and fs_.get("enabled", True):        # refuelling stands along the pit side of the wall
                k_ = 0
                fs_to = min(float(fs_["to_m"]), float(w["to_m"]) - 4.0) if xl_.get("enabled", False) else fs_["to_m"]
                for s_ in np.arange(fs_["from_m"], fs_to + 0.01, float(fs_.get("pitch_m", 3.4))):
                    if not self._in_sec(s_):
                        continue
                    q, i = self._at(s_, side * (self.half[i] + w["gap_m"] + 0.15))
                    k_ += 1
                    lm_.fuel_stand(lay, q, np.array([self.te[i], self.tn[i]]), side * np.array([self.le[i], self.ln[i]]),
                                   float(surface(*q)[0]), P, number=k_ if fs_.get("numbers", True) else None, o=fs_)
                self.stats["fuel_stands"] = k_
            hut = gs.get("exit_hut")
            if hut and hut.get("enabled", True):        # the brown hut and chequered board at the end of the pit wall
                q, i = self._at(hut.get("station_m", w["to_m"] - 2.0), side * (self.half[i] + w["gap_m"]))
                lm_.exit_hut(lay, q, np.array([self.te[i], self.tn[i]]), side * np.array([self.le[i], self.ln[i]]),
                             float(surface(*q)[0]), P, hut)
                self.stats["pit_exit_hut"] = 1
        aw = gs.get("apron_wall")
        if aw and aw.get("enabled", True):              # low white wall between the pit lane and the Grandstand apron
            gap_every, gap_m = float(aw.get("gap_every_m", 18.0)), float(aw.get("gap_m", 3.0))
            n_ = 0
            for s_ in np.arange(aw["from_m"], aw["to_m"] - 1.0, gap_every):
                e_ = min(s_ + gap_every - gap_m, aw["to_m"])
                _, i = self._at(s_, 0.0)
                off = side * (self.half[i] + self.pit_width + float(aw.get("beyond_strip_m", 0.4)))
                seg = np.array([self._at(x_, off)[0] for x_ in np.arange(s_, e_ + 0.01, 5.0)])
                zs = surface(seg[:, 0], seg[:, 1])
                for k_ in range(len(seg) - 1):
                    lm_.low_wall(lay, seg[k_], seg[k_ + 1], float(zs[k_]), float(zs[k_ + 1]), P, float(aw.get("height_m", 0.85)),
                                 float(aw.get("width_m", 0.25)), aw.get("look", "render_white"))
                self.__dict__.setdefault("edge_log", []).append((seg, float(aw.get("height_m", 0.85)), 0.25, "wall_house", "Walls", 0.0))
                n_ += 1
            self.stats["apron_wall_lengths"] = n_
            rl = aw.get("railing") or {}
            if rl.get("enabled", False):
                # grey railings along the white wall, its gaps closed (films: 2023 1265.6 s, 2025 1047.4-1048.0 s)
                off = float(aw.get("beyond_strip_m", 0.4)) + float(aw.get("width_m", 0.25)) / 2 + float(rl.get("behind_m", 0.15))
                n_ = self._railing(lay, surface, P, aw["from_m"], aw["to_m"], lambda i: self.pit_width + off, side, rl)
                self.stats["apron_railing_posts"] = n_
        xw = gs.get("exit_wall") or {}
        ps_ = getattr(self, "pit_shift", None)
        if xw.get("enabled", False):
            # the rough stone wall past the pit exit, at the far side of the strip as drawn (narrower from +50 m)
            pts = []
            for s_ in np.arange(xw["from_m"], xw["to_m"] + 0.01, 2.0):
                if not self._in_sec(s_):
                    continue
                _, i = self._at(s_, 0.0)
                w_ = float(ps_[i]) if ps_ is not None and len(ps_) == len(self.st) else float(self.pit_width)
                # min_strip_m (review-v0.26.0 plan 6a): -1 runs the wall on to to_m where the exit lane has merged, to
                # meet the film row's wall (36-116 L) the survey draws from +90 m; 0.5 = as staging-0.28 (stops at the taper)
                if w_ > float(xw.get("min_strip_m", 0.5)):
                    pts.append(self._at(s_, side * (self.half[i] + w_ + float(xw.get("beyond_strip_m", 0.4))))[0])
            if len(pts) > 1:
                note0_ = getattr(self, "_edge_note", None)
                self._edge_note = xw.get("note") or note0_      # its coping (_coping), as the film shows it
                self._level_top = bool(xw.get("level_top", False))
                self._wall(lay, np.array(pts), float(xw.get("height_m", 1.1)), float(xw.get("width_m", 0.5)),
                           xw.get("material", "stone_wall"), surface, P, kind="Walls")
                self._edge_note = note0_
                self._level_top = False
                self.stats["exit_wall_m"] = int(round(float(np.sum(np.linalg.norm(np.diff(np.array(pts), axis=0), axis=1)))))
        sb = gs.get("scoreboard")
        if sb and sb.get("enabled", True):              # opposite the Grandstand
            _, i = self._at(sb["from_m"], 0.0)
            d = run(sb["from_m"], sb["to_m"], -side * (self.half[i] + sb["beyond_edge_m"]))
            if sb.get("model", True):                   # detailed board (pipeline/landmark_models.py)
                road = run(sb["from_m"], sb["to_m"], 0.0)
                self.stats["scoreboard_steps"] = lm_.scoreboard(self, lay, d, road, surface, P, sb)
            else:
                self._wall(lay, d, sb.get("height_m", 7.0), 1.2, "scoreboard", surface, P, kind="Buildings")
        bs = gs.get("big_screen") or {}
        if bs.get("enabled") and self.c["race_day"]:   # race-week LED screen opposite the Grandstand (film 2025)
            _, i = self._at(bs["station_m"], 0.0)
            p0, i = self._at(bs["station_m"], -side * (self.half[i] + bs.get("beyond_edge_m", 6.0)))
            t = np.array([self.te[i], self.tn[i]])
            f = side * np.array([self.le[i], self.ln[i]])         # from the screen towards the road
            yaw = math.radians(bs.get("turn_up_road_deg", 20.0))  # turned a little to face back up the road
            ca, sa = math.cos(yaw), math.sin(yaw)
            fr = -t * sa + f * ca                                  # face normal, between across and up the road
            tr = np.array([fr[1], -fr[0]]) if side > 0 else np.array([-fr[1], fr[0]])
            z = float(surface(*p0)[0])
            W, H, top = bs.get("width_m", 8.0), bs.get("height_m", 5.0), bs.get("top_m", 9.0)
            hd = math.atan2(tr[1], tr[0])
            for b_ in (-1, 1):                                     # two steel legs
                q = p0 + tr * b_ * (W / 2 - 0.6) - fr * 0.6
                lm_._abox(lay, "RaceDay", "steel_grey", q[0], q[1], z - 0.3, P, 0.5, 0.5, top - H + 0.6, hd)
            lm_._abox(lay, "RaceDay", "trim_black", p0[0] - fr[0] * 0.4, p0[1] - fr[1] * 0.4, z + top - H, P, W + 0.4, 0.8, H + 0.3, hd)
            lm_.rect(lay, "window", p0, p0 - tr * W / 2 * 0.96, p0 + tr * W / 2 * 0.96, z + top - H + 0.15, z + top - 0.15, fr, P, 0.02, "RaceDay")
            self.stats["big_screen"] = 1
        pd = gs.get("paddock") or {}
        n_tents = 0
        if getattr(self, "paddock", None) is not None and pd.get("awnings", True) and self.c["race_day"]:
            _, i0 = self._at(0.0, 0.0)
            t = np.array([self.te[i0], self.tn[i0]])
            nrm = np.array([self.le[i0], self.ln[i0]])
            c0 = np.array([self.paddock.centroid.x, self.paddock.centroid.y])
            row_m, pitch, tl, tw, th = pd.get("row_m", 22.0), pd.get("pitch_m", 10.0), 12.0, 6.0, 3.2
            inner = self.paddock.buffer(-8.0)
            for a in np.arange(-400, 400, pitch):
                for b in np.arange(-400, 400, row_m):
                    c = c0 + t * a + nrm * b
                    if not shapely.contains_xy(inner, c[0], c[1]):
                        continue
                    d = np.array([c - nrm * tl / 2, c + nrm * tl / 2])    # long side at right angles to the road
                    self._wall(lay, d, th, tw, "awning", surface, P, kind="RaceDay")
                    n_tents += 1
        self.stats["paddock_awnings"] = n_tents

    def _railing(self, lay, surface, P, a, b, off_of, side, rl):
        """A plain steel railing (posts every post_every_m, a top and a mid rail) from lap station a to b, off_of(i)
        metres beyond the road edge on `side`. Not an edge: the crowd and the boards see through it. Returns the posts."""
        h = float(rl.get("height_m", 1.1))
        every = float(rl.get("post_every_m", 2.3))
        look = rl.get("look", "metal_grey")
        kind = rl.get("kind", "Furniture")
        n_ = 0
        pts = []
        for s_ in np.arange(a, b + 0.01, every):
            if not self._in_sec(s_):
                continue
            _, i = self._at(s_, 0.0)
            q, _ = self._at(s_, side * (self.half[i] + off_of(i)))
            # on the level of the wall's foot in front where the ground behind falls away (the step the crowd stands on)
            q0, _ = self._at(s_, side * (self.half[i] + off_of(i) - float(rl.get("behind_m", 0.15)) - 0.15))
            pts.append((q, max(float(surface(*q)[0]), float(surface(*q0)[0]))))
        for k, (q, z) in enumerate(pts):
            lm_._abox(lay, kind, look, q[0], q[1], z - 0.1, P, 0.05, 0.05, h + 0.1, 0.0, top=True)
            n_ += 1
            if k + 1 < len(pts):
                q2, z2 = pts[k + 1]
                ln = float(np.linalg.norm(q2 - q))
                if ln < 0.3 or ln > 3 * every:
                    continue
                c = (q + q2) / 2
                hd = math.atan2(q2[1] - q[1], q2[0] - q[0])
                zm = (z + z2) / 2
                for zr in (h - 0.05, h * 0.5):
                    lm_._abox(lay, kind, look, c[0], c[1], zm + zr - 0.025, P, ln, 0.045, 0.05, hd, top=True)
        return n_

    def in_pit_strip(self, surface, d):
        """True for points on the pit strip (plus half a metre), where nothing mapped may stand."""
        i, o, _ = surface.station_offset(d[:, 0], d[:, 1])
        on_side = (o > 0) == (getattr(self, "pit_side", 0) == 0)
        return self.pit_rows[i] & on_side & (np.abs(o) - self.half[i] < getattr(self, "pit_width", 0.0) + 0.5)

    def on_tarmac(self, surface, e, n, margin=1.0):
        """True for points on junction-mouth or pit-strip tarmac (plus a margin): no tree is planted there
        (review-v16k: 40 trunks stood on mouth tarmac and 5 on the pit strip, drawn and solid)."""
        e, n = np.atleast_1d(e), np.atleast_1d(n)
        if not len(e):
            return np.zeros(0, bool)
        self.junctions()
        i, o, _ = surface.station_offset(e, n)
        col = np.where(o > 0, 0, 1)
        past = np.abs(o) - self.half[i]
        mouth = self.junc[i, col] & (past <= self.c["mouth_depth_m"] + margin)
        return mouth | self.in_pit_strip(surface, np.c_[e, n])

    def in_pasture(self, e, n):
        """True where the map has enclosed farmland (a meadow or farmland polygon)."""
        e, n = np.atleast_1d(e), np.atleast_1d(n)
        if getattr(self, "pasture", None) is None or not len(e):
            return np.zeros(len(e), bool)
        return shapely.contains_xy(self.pasture, e, n)

    def classify(self, e, n, default):
        out = np.full(len(e), default, dtype=object)
        for m, g in self.ground:
            out[shapely.contains_xy(g, e, n)] = m
        return out

    # ------------------------------------------------------------------ junctions
    def side_reach(self):
        """How far each class of side road is modelled beyond the mouth: scenery.side_road_m_by_class, else
        scenery.side_road_m (chris 11 Dec: roads that stopped after a few metres looked wrong)."""
        base = float(self.c.get("side_road_m", 100))
        by = self.c.get("side_road_m_by_class") or {}
        return {k: float(by.get(k, base)) for k in SIDE_ROAD_WIDTH}

    def _chain(self, d, cls, reach, parts, ends, used, tree):
        """Carry a side road on past the end of its map piece: at each node take the piece that runs on
        straightest (within 60 degrees), until `reach` metres from the mouth, until it comes back within
        15 m of the course, or until no piece continues. The map splits a road at every junction, so the
        first piece alone often stopped 20-40 m in."""
        import shapely
        def length(a):
            return float(np.linalg.norm(np.diff(a, axis=0), axis=1).sum())
        while length(d) < reach:
            end, prev = d[-1], d[-2] if len(d) > 1 else d[-1]
            head = end - prev
            head = head / max(np.linalg.norm(head), 1e-9)
            # within 60 degrees; 80 off a short piece (a mini-roundabout's arc, 13-14 m at the Jubilee Oak, meets the road
            # it feeds at 63 degrees)
            best, best_cos, best_c = None, math.cos(math.radians(80 if length(d) < 25.0 else 60)), None
            for k in ends.query_ball_point(end, 1.5):
                j, at_start = divmod(k, 2)
                if j in used:
                    continue
                c = parts[j][1]
                c = c if at_start == 0 else c[::-1]
                if len(c) < 2:
                    continue
                # a piece whose far end meets the course is a side road of its own (the next arc of a mini-roundabout):
                # left for its own pass, so a ring arc does not swallow its neighbour and stop there (Braddan, 13 Dec)
                _, ie = tree.query(c[-1])
                if abs((c[-1, 0] - self.pe[ie]) * self.le[ie] + (c[-1, 1] - self.pn[ie]) * self.ln[ie]) - self.half[ie] < 3.0:
                    continue
                dirv = c[min(3, len(c) - 1)] - c[0]
                dirv = dirv / max(np.linalg.norm(dirv), 1e-9)
                cos = float(dirv @ head)
                if cos > best_cos:
                    best, best_cos, best_c = j, cos, c
            if best is None:
                break
            used.add(best)
            c = np.asarray(shapely.segmentize(shapely.LineString(best_c), 2.0).coords)[:, :2]
            dist, i = tree.query(c)
            o = (c[:, 0] - self.pe[i]) * self.le[i] + (c[:, 1] - self.pn[i]) * self.ln[i]
            # comes back towards the course: within 15 m of its edge and nearer than where this piece starts. A piece
            # that starts within 15 m and leads away (Braddan Road off the Jubilee Oak ring, 13 Dec: cut at its first
            # point, so the A23 stopped 13 m in) is carried on.
            ec = np.abs(o) - self.half[i]
            back = np.flatnonzero((ec < 15.0) & (ec < ec[0] - 1.0))
            if len(back):
                c = c[:back[0]]
                d = np.vstack([d, c[1:]]) if len(c) > 1 else d
                break
            d = np.vstack([d, c[1:]])
        cum = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        return d[cum <= reach + 1e-6]

    def map_offset(self, i, o):
        """Offset from the road centre (+ left) as the map has it: the eased road (road.smooth_kinks) is moved
        back by its own shift at station i, so what the map puts beside its road (walls, lanes) meets or lines the
        road as it did before the ease (12 Dec: two edges lost at the eases below Kate's and at Kerrowmoar)."""
        sh = getattr(self, "ease_shift", None)
        return o if sh is None or not self.c.get("map_offset_before_ease", True) else o + sh[i]

    def junctions(self):
        if getattr(self, "_junc_done", False):
            return self.junc
        """Every mapped road, lane, track and drive that meets the course (OpenStreetMap via Overture).
        Sets self.junc (per station and side: inside a junction mouth, where the kerb drops and the
        verge strip is road), and self.junction_list for build/<section>/junctions.csv. The mouth is
        the side road's width plus a bellmouth splay each side; widths and splays are by road class
        (rule, not measured)."""
        if hasattr(self, "junc"):
            return self.junc
        nst = len(self.st)
        step = float(np.median(np.diff(self.st)))
        tree = cKDTree(np.c_[self.pe, self.pn])
        self.junc = np.zeros((nst, 2), bool)
        self.junction_list, self._side_pieces, self._mouths = [], [], []
        self._clear_pieces = []      # dropped roads whose line is still kept clear (junction_fixes keep_clear)
        reaches = self.side_reach()
        reach = max(reaches.values())
        on_route = self.line.buffer(2.5)
        near = self.line.buffer(reach)
        # every road piece of the map that is not the course, for carrying side roads on (_chain)
        parts = []
        for r, g in self.segments:
            if r["class"] not in SIDE_ROAD_WIDTH:
                continue
            for part in (g.geoms if g.geom_type == "MultiLineString" else [g]):
                if on_route.intersection(part).length > 0.8 * part.length:
                    continue
                name = ((r.get("names") or {}).get("primary") or "") if isinstance(r.get("names"), dict) else ""
                parts.append((r["class"], np.asarray(part.coords)[:, :2], part, name))
        ends = cKDTree(np.array([c[[0, -1]] for _, c, _, _ in parts]).reshape(-1, 2)) if parts else None
        used = set()
        self.stats["side_roads_carried_on"] = 0
        pit_side = getattr(self, "pit_side", 0)
        for jself, (cls, _, part, name) in enumerate(parts):
            if True:
                p = part.intersection(near)
                for piece in (p.geoms if hasattr(p, "geoms") else [p]):
                    if piece.is_empty or piece.length < 4 or piece.geom_type != "LineString":
                        continue
                    d = np.asarray(shapely.segmentize(piece, 2.0).coords)[:, :2]
                    _, i = tree.query(d)
                    o = self.map_offset(i, (d[:, 0] - self.pe[i]) * self.le[i] + (d[:, 1] - self.pn[i]) * self.ln[i])
                    ed = np.abs(o) - self.half[i]
                    if ed.min() > 3.0 or (ed < 0).mean() > 0.6:
                        continue                           # does not meet the course, or runs along under it
                    w = SIDE_ROAD_WIDTH[cls]
                    # from the course outwards, carried on past the end of the map piece, to this class's reach;
                    # a piece that crosses the course (both ends away from it) is only cut to the reach
                    was_used = jself in used
                    used.add(jself)
                    n0 = len(d)
                    if min(ed[0], ed[-1]) < 3.0:
                        if ed[0] > ed[-1]:
                            d = d[::-1]
                        if ends is not None and not was_used:
                            d = self._chain(d, cls, reaches[cls], parts, ends, used, tree)
                        cum = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
                        d = d[cum <= reaches[cls] + 1e-6]
                    else:
                        d = d[ed <= reaches[cls]]
                    if len(d) < 3:
                        continue
                    if len(d) > n0:
                        self.stats["side_roads_carried_on"] += 1
                    _, i = tree.query(d)
                    o = self.map_offset(i, (d[:, 0] - self.pe[i]) * self.le[i] + (d[:, 1] - self.pn[i]) * self.ln[i])
                    ed = np.abs(o) - self.half[i]
                    met = False
                    clear_ = False
                    fxs_t106 = []                          # the junction_fixes entries this piece met (T-106)
                    for col in (0, 1):                     # 0 = left of travel, 1 = right
                        on_side = ((o > 0) == (col == 0)) & (ed > -0.5)
                        if not on_side.any() or ed[on_side].min() > 3.0:
                            continue
                        k = int(np.flatnonzero(on_side)[np.argmin(ed[on_side])])
                        if self.pit_rows[i[k]] and col == pit_side:
                            continue
                        span = int(round((w / 2 + MOUTH_SPLAY_M[cls]) / step))
                        rows = np.arange(i[k] - span, i[k] + span + 1) % nst
                        fx_ = self._junction_fix(float(self.st[i[k]]), "L" if col == 0 else "R")
                        if fx_ is not None and not fx_.get("drop"):
                            fxs_t106.append(fx_)            # T-106: road_m, turn_deg, clear_edges (below)
                        if fx_ is not None and fx_.get("drop"):
                            # scenery.junction_fixes drop (review-v0.29.0 finding 4): a mapped road the films show no
                            # opening for; the film's edge runs on unbroken and no side road is built
                            self.stats["junction_fixes_dropped"] = self.stats.get("junction_fixes_dropped", 0) + 1
                            # keep_clear (0.40.3, scenery.dropped_road_keep_clear): the road is real but not at the
                            # course's level (Braddan's TT Access Road, under the bridge): no ribbon and no mouth, but
                            # nothing is planted or stood on its line, as while the ribbon was drawn
                            clear_ = clear_ or (bool(fx_.get("keep_clear")) and self.c.get("dropped_road_keep_clear", False))
                            continue
                        if fx_ is not None and ("mouth_from_m" in fx_ or "mouth_to_m" in fx_):
                            # the mouth where the film sees it open (a wall or hedge runs on into a wide bellmouth)
                            sr_ = self.st[rows]
                            keep_ = (sr_ >= float(fx_.get("mouth_from_m", -1e9))) & (sr_ <= float(fx_.get("mouth_to_m", 1e9)))
                            if keep_.any():
                                self.stats["junction_fixes_trimmed"] = self.stats.get("junction_fixes_trimmed", 0) + 1
                                rows = rows[keep_]
                                span = max(1, len(rows) // 2)
                        jl0_ = getattr(self, "junction_layouts", None)
                        if jl0_ is None or not jl0_.owns_mouth(d):
                            self.junc[rows, col] = True
                        # (T-036: a layout with mouth_rows: layout takes its mouth from its own pad, contact_rows below;
                        # the map piece's rule bellmouth would pave the corridor's verge beyond its corners)
                        self._mouths = getattr(self, "_mouths", [])
                        self._mouths.append((cls, int(i[k]), col, span))
                        met = True
                        self.junction_list.append({
                            "station_m": round(float(self.st[i[k]] - self.st[0])), "side": "L" if col == 0 else "R",
                            "class": cls, "name": name, "width_m": w, "mouth_m": round((2 * span + 1) * step, 1),
                            "side_road_built_m": round(float(np.linalg.norm(np.diff(d, axis=0), axis=1).sum())),
                            "basis": "map (OpenStreetMap); width and bellmouth by class, estimated"})
                    if met and not was_used:
                        if fxs_t106:
                            d, ed = self._t106_piece(cls, d, ed, fxs_t106, tree)
                        self._side_pieces.append((cls, d, ed))
                    elif clear_ and not met and not was_used:
                        self._clear_pieces.append((cls, d))
                        self.stats["dropped_roads_kept_clear_m"] = round(self.stats.get("dropped_roads_kept_clear_m", 0.0) + float(
                            np.linalg.norm(np.diff(d, axis=0), axis=1).sum()), 1)
        jl_ = getattr(self, "junction_layouts", None)
        if jl_ is not None:                        # T-009: a junction layout's own mouth (data/junction_layouts.yaml)
            # T-036: rows that only a `mouth_rows: layout` pad opens; face_material paves them only where the pad lies
            self.junc_layout_only = jl_.contact_rows(self, own_mouth_only=True) & ~self.junc
            self.junc |= jl_.contact_rows(self)
        self._junc_done = True
        self.junction_list.sort(key=lambda j: j["station_m"])
        self.stats["junction_mouths"] = len(self.junction_list)
        return self.junc

    def _t106_piece(self, cls, d, ed, fxs, tree):
        """scenery.junction_fixes keys of T-106 (19 Dec 2026; each entry behind scenery.mouths_clear_t106, whose false
        restores 0.40.5): the map's side road where the films put it, without moving its mouth rows.
        - shift_m: the line moved this far along the course (negative = back), to where the films put the mouth.
        - turn_deg: the line turned about the point where it leaves the course's edge, by this many degrees away from
          the course (a way the map draws leaving at too shallow an angle, its ribbon under the film's corner wall).
          Shift and turn fade to nothing over blend_m (20 m) along the line: the far end stays the map's.
          The side road's rule boundaries keep the material the map's line drew them in (seeded by its first point).
        - road_m: the ribbon only this far along the line from that point (a drive the map carries on under a house).
        - clear_edges: true, or a list of edge materials: walls, hedges, banks and fences drawn across this piece's
          tarmac are cut where they stand on it (_t106_cut), at any distance from the course (the T-098 hedge cut only
          works over 4 m out and only on hedges). Returns (d, ed)."""
        k0 = int(np.argmin(np.abs(ed)))
        d0_ = (round(float(d[0, 0])), round(float(d[0, 1])))
        for f_ in fxs:
            # shift and turn fade out along the line over blend_m (default 20 m), so a long side road's far end stays
            # where the map has it (the map is right away from the course; only the mouth's approach is moved)
            cum_ = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
            wgt_ = np.clip(1.0 - np.abs(cum_ - cum_[k0]) / max(float(f_.get("blend_m", 20.0)), 1.0), 0.0, 1.0)
            sh_ = float(f_.get("shift_m", 0.0) or 0.0)
            if sh_:
                _, ic_ = tree.query(d[k0])
                d = d + sh_ * wgt_[:, None] * np.array([self.te[ic_], self.tn[ic_]])[None, :]
                _, i_ = tree.query(d)
                o_ = self.map_offset(i_, (d[:, 0] - self.pe[i_]) * self.le[i_] + (d[:, 1] - self.pn[i_]) * self.ln[i_])
                ed = np.abs(o_) - self.half[i_]
                k0 = int(np.argmin(np.abs(ed)))
                self.stats["t106_shifted"] = self.stats.get("t106_shifted", 0) + 1
            tdeg = float(f_.get("turn_deg", 0.0) or 0.0)
            if tdeg:
                best = None
                cum_ = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
                wgt_ = np.clip(1.0 - np.abs(cum_ - cum_[k0]) / max(float(f_.get("blend_m", 20.0)), 1.0), 0.0, 1.0)
                for sg_ in (1.0, -1.0):
                    a_ = math.radians(tdeg) * sg_ * wgt_
                    rel = d - d[k0]
                    dr = d[k0] + np.c_[rel[:, 0] * np.cos(a_) - rel[:, 1] * np.sin(a_),
                                       rel[:, 0] * np.sin(a_) + rel[:, 1] * np.cos(a_)]
                    _, i_ = tree.query(dr)
                    o_ = self.map_offset(i_, (dr[:, 0] - self.pe[i_]) * self.le[i_] + (dr[:, 1] - self.pn[i_]) * self.ln[i_])
                    ed_ = np.abs(o_) - self.half[i_]
                    if best is None or float(np.mean(ed_)) > best[0]:
                        best = (float(np.mean(ed_)), dr, ed_)
                d, ed = best[1], best[2]
                self.stats["t106_turned"] = self.stats.get("t106_turned", 0) + 1
            if f_.get("road_m") is not None:
                cum = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
                keep = np.abs(cum - cum[k0]) <= float(f_["road_m"]) + 1e-6
                if keep.sum() >= 2:
                    self.stats["t106_road_cut_m"] = round(self.stats.get("t106_road_cut_m", 0.0) + float(
                        cum[-1] - (cum[keep][-1] - cum[keep][0])), 1)
                    d, ed = d[keep], ed[keep]
                    k0 = int(np.argmin(np.abs(ed)))
            ce_ = f_.get("clear_edges")
            if ce_:
                self.__dict__.setdefault("_t106_clear", []).append(
                    (cls, np.array(d, float), None if ce_ is True else tuple(ce_)))
                self.__dict__.pop("_t106_cache", None)
        if (round(float(d[0, 0])), round(float(d[0, 1]))) != d0_:
            self.__dict__.setdefault("_t106_seed", {})[(round(float(d[0, 0])), round(float(d[0, 1])))] = d0_
        return d, ed

    def _t106_cut(self, d, w, mat):
        """scenery.junction_fixes clear_edges (T-106): the line d of a wall, hedge, bank or fence (thickness w) cut where
        it stands on the tarmac of a side road an entry names (its class width, plus half the edge's thickness and
        5 cm, so no face reaches the tarmac); pieces under 0.5 m dropped. None = nothing cut (draw d as it is), else the
        pieces (each n x the columns of d: the line's own vertices and the two cut ends), possibly none."""
        cl_ = self.__dict__.get("_t106_clear") or []
        if not cl_ or len(d) < 2:
            return None
        cache_ = self.__dict__.setdefault("_t106_cache", {})
        if mat not in cache_:
            from shapely.geometry import LineString as LS
            areas = [LS(p_[:, :2]).buffer(SIDE_ROAD_WIDTH[c_] / 2) for c_, p_, mats_ in cl_ if mats_ is None or mat in mats_]
            cache_[mat] = None
            if areas:
                a_ = unary_union(areas)
                shapely.prepare(a_)
                cache_[mat] = (a_, a_.bounds)
        if cache_[mat] is None:
            return None
        area, bb = cache_[mat]
        d = np.asarray(d, float)
        seg = np.linalg.norm(np.diff(d[:, :2], axis=0), axis=1)
        cum = np.r_[0.0, np.cumsum(seg)]
        if cum[-1] <= 1e-6:
            return None
        m_ = float(w) / 2 + 0.05
        if d[:, 0].max() < bb[0] - m_ or d[:, 0].min() > bb[2] + m_ or d[:, 1].max() < bb[1] - m_ or d[:, 1].min() > bb[3] + m_:
            return None
        s = np.unique(np.r_[np.linspace(0.0, cum[-1], max(int(np.ceil(cum[-1] / 0.25)), 1) + 1), cum])
        q = np.column_stack([np.interp(s, cum, d[:, j]) for j in range(d.shape[1])])
        bad = shapely.dwithin(area, shapely.points(q[:, 0], q[:, 1]), m_)
        if not bad.any():
            return None
        out = []
        keep = np.flatnonzero(~bad)
        if len(keep):
            for run in np.split(keep, np.flatnonzero(np.diff(keep) > 1) + 1):
                s0_, s1_ = float(s[run[0]]), float(s[run[-1]])
                if len(run) >= 2 and s1_ - s0_ >= 0.5:
                    # the line's own vertices between the cut ends (no resampling: the vertex cost stays the line's)
                    mid_ = (cum > s0_ + 1e-6) & (cum < s1_ - 1e-6)
                    out.append(np.vstack([q[run[0]], d[mid_], q[run[-1]]]))
        self.stats["t106_edges_cut"] = self.stats.get("t106_edges_cut", 0) + 1
        self.stats["t106_edges_cut_m"] = round(self.stats.get("t106_edges_cut_m", 0.0) + float(
            cum[-1] - sum(np.linalg.norm(np.diff(p_[:, :2], axis=0), axis=1).sum() for p_ in out)), 1)
        return out

    def _junction_fix(self, station_m, side):
        """scenery.junction_fixes (review-v0.29.0 finding 4, 15 Dec): a reviewer's reading of the films for one mapped
        junction: the entry within near_tol_m (8) of `at_m` on `side`, or None. drop: true = the films show no opening
        there (no mouth, no side road); mouth_from_m / mouth_to_m = the mouth only between these stations (the film's
        wall or hedge runs on into the map's bellmouth). Each entry enabled: false = the map's mouth, as 0.30.0."""
        jf_ = self.c.get("junction_fixes") or {}
        if not jf_.get("enabled", False):
            return None
        for f_ in jf_.get("entries") or []:
            if f_.get("enabled", True) and switch_on(self.c, f_.get("switch")) and f_.get("side") == side and \
                    abs(float(f_["at_m"]) - station_m) <= float(f_.get("near_tol_m", 8.0)):
                return f_
        return None

    def _on_junction_tarmac(self, e, n, pad_margin=0.0):
        """True for points on a side road's or junction's tarmac (T-098, hedges_r4.mouth_cut): the side road pieces and
        junction layout pads (on_side_road, no margin: a hedge beside a lane stays) and the pads of roundabout landmarks
        (landmarks._roundabout) and pad_margin beyond them (a hedge's half-width: its leaves stop at the pad's edge)."""
        # No side effects: on_side_road would run junctions() and cache its area early, and so change what is drawn
        # after (trees, pads) even where nothing is cut. Side road pieces count once junctions() has run.
        e, n = np.atleast_1d(np.asarray(e, float)), np.atleast_1d(np.asarray(n, float))
        on = np.zeros(len(e), bool)
        pcs_ = getattr(self, "_side_pieces", None) or []
        if self.__dict__.get("_junc_done") and pcs_:
            if self.__dict__.get("_mc_side_area_n") != len(pcs_):
                from shapely.geometry import LineString as LS
                self._mc_side_area = unary_union([LS(d_).buffer(SIDE_ROAD_WIDTH[c_] / 2) for c_, d_, _ in pcs_])
                shapely.prepare(self._mc_side_area)
                self._mc_side_area_n = len(pcs_)
            on |= shapely.contains_xy(self._mc_side_area, e, n)
        jl_ = getattr(self, "junction_layouts", None)
        if jl_ is not None:
            on |= np.asarray(jl_.covers(e, n, 0.0), bool)
        for x_, y_, r_ in getattr(self, "landmark_pads", []) or []:
            on |= np.hypot(e - x_, n - y_) < r_ + pad_margin
        return on

    def _past_edge(self, e, n):
        """Metres past the course's built edge line per point (negative on the carriageway)."""
        e, n = np.atleast_1d(np.asarray(e, float)), np.atleast_1d(np.asarray(n, float))
        if self.__dict__.get("_pe_tree") is None:
            self._pe_tree = cKDTree(np.c_[self.pe, self.pn])
        _, i = self._pe_tree.query(np.c_[e, n])
        return np.hypot(e - self.pe[i], n - self.pn[i]) - self.half[i]

    def on_side_road(self, e, n, margin=1.0):
        """True for points on a modelled side road (plus a margin): nothing may be planted or stood there."""
        self.junctions()
        if not hasattr(self, "_side_area"):
            from shapely.geometry import LineString as LS
            lines_ = [(c_, d) for c_, d, _ in self._side_pieces] + list(getattr(self, "_clear_pieces", []) or [])
            self._side_area = unary_union([LS(d).buffer(SIDE_ROAD_WIDTH[c_] / 2 + margin) for c_, d in lines_]) \
                if lines_ else None
            if self._side_area is not None:
                shapely.prepare(self._side_area)
        jl_ = getattr(self, "junction_layouts", None)
        pad = jl_.covers(e, n, margin) if jl_ is not None else False        # T-009: the junction's pad
        if self._side_area is None:
            return np.zeros(len(np.atleast_1d(e)), bool) | pad
        return shapely.contains_xy(self._side_area, np.atleast_1d(e), np.atleast_1d(n)) | pad

    # ------------------------------------------------------------------ pavements
    def pavements(self):
        """Per station and side (left, right): True where a pavement is likely. Mapped sidewalks or
        buildings within `pavement_building_m` of the road edge, over a 60 m window."""
        nst = len(self.st)
        score = np.zeros((nst, 2))
        tree = cKDTree(np.c_[self.pe, self.pn])

        def mark(points, weight):
            if not len(points):
                return
            p = np.asarray(points)
            _, i = tree.query(p)
            o = (p[:, 0] - self.pe[i]) * self.le[i] + (p[:, 1] - self.pn[i]) * self.ln[i]
            near = np.abs(o) < self.half[i] + self.c["pavement_building_m"]
            np.add.at(score, (i[near], (o[near] < 0).astype(int)), weight)
        # one hit per building, at its point nearest the road
        pts = [np.asarray(shapely.ops.nearest_points(g, self.line)[0].coords)[0][:2] for r, g in self.buildings]
        mark(pts, 1.0)
        sw = []
        for r, g in self.segments:
            if r["class"] == "footway" and r.get("subclass") == "sidewalk":
                for ln_ in (g.geoms if g.geom_type == "MultiLineString" else [g]):
                    d = shapely.segmentize(ln_, 2.0)
                    sw.extend(np.asarray(d.coords)[:, :2])
        mark(sw, 0.25)                 # sampled every 2 m: 3 hits per 24 m of mapped pavement
        from scipy.ndimage import uniform_filter1d
        step = float(np.median(np.diff(self.st)))
        win = max(3, int(self.c["pavement_window_m"] / step))
        dens = uniform_filter1d(score, win, axis=0, mode="nearest") * win   # hits per window
        dens = np.maximum(dens, dens[:, ::-1] * 0.7)   # a built-up side usually means both sides
        pav = dens >= self.c["pavement_min_hits"]
        # tidy: fill short gaps, drop short runs, never on the pit strip
        from scipy.ndimage import binary_closing, binary_opening
        gap = max(1, int(30 / step))
        for k in range(2):
            pav[:, k] = binary_closing(pav[:, k], np.ones(gap)) & binary_opening(pav[:, k], np.ones(gap))
        pav_map = pav.copy()
        # T-011: the films decide where they were asked (data/ground_strip_survey.csv, pipeline/ground_strip.py): a film
        # row's pavement is drawn at the film's width, a film row's verge, wall at the tarmac, hard shoulder or forecourt
        # has none; the map rule above (ESTIMATED) only where no film row speaks. scenery.pavements_film.enabled: false =
        # the map rule alone, as 0.40.4.
        self.pav_w = np.full((nst, 2), float(self.c["pavement_width_m"]))
        fs = getattr(self, "film_strip", None)
        if fs is not None:
            code_, w_ = fs[0], fs[1]
            pav = np.where(code_ == 1, True, np.where(code_ == 2, False, pav))
            self.pav_w = np.where(code_ == 1, w_, self.pav_w)
        pav[self.pit_rows, getattr(self, "pit_side", 0)] = False   # 0 = left, 1 = right
        self.pav_area = pav.copy()                                 # built-up stretches, junction mouths included
        # T-011 part 3: the road's own built-up test (the wear layer, road_age) keeps lap 0.40.8's pavements, so the
        # witnesses change the ground strip and not the road's surface or its patches (RaceSurface as before)
        self.pav_area_road = self.pav_area
        if fs is not None and len(fs) > 3:
            pr_ = np.where(fs[3] == 1, True, np.where(fs[3] == 2, False, pav_map))
            pr_[self.pit_rows, getattr(self, "pit_side", 0)] = False
            self.pav_area_road = pr_
        pav[self.junctions()] = False                              # dropped kerb across every junction mouth
        self.pav = pav
        self.stats["pavement_km"] = round(float(pav.sum() * step / 1000), 2)
        self._raised_kerb_rows()
        if fs is not None:
            import ground_strip
            self.stats["ground_strip"] = ground_strip.coverage(self.st, fs[0], pav, pav_map)
            if len(fs) > 2:                                # part 3: what the witnesses changed (metres per side)
                self.stats["ground_strip_witnesses"] = ground_strip.witness_report(self.st, fs[2], pav)
            self.pav_map = pav_map
        return pav

    def _raised_kerb_rows(self):
        """T-109 (scenery.raised_kerbs_t109; pipeline/kerbstones.py): the kerb-form survey per row and side
        (self.kerb_forms), the rows of a lone kerbstone (self.kerbstone: a raised row with no pavement, out of the mouths
        and the pit strip) and the pavement rows whose kerb drops to a crossover (self.kerb_drop). Nothing is set while
        the switch is off (then kerb_raise, face_material and markings.py are as 0.40.7)."""
        import kerbstones
        kc = kerbstones.cfg(self.c)
        if not kc.get("enabled", False):
            return
        rows = kerbstones.load(getattr(self, "work", self.root) / kc["data"])
        # T-143 (scenery.kerb_fixes_t143): its appended kerb-form rows (id prefix T143) supersede the earlier rows while
        # the switch is on, and are left out while it is off (lap 0.40.24's kerbs)
        kf_ = self.c.get("kerb_fixes_t143") or {}
        kf_ = kf_ if isinstance(kf_, dict) else {"enabled": bool(kf_)}
        kc = {**kc, "supersede_prefix": str(kf_.get("kerb_form_prefix", "T143")),
              "supersede_on": bool(kf_.get("enabled", False))}
        self.kerb_forms = kerbstones.Forms(self.st, rows, kc)
        self.kerbstone = kerbstones.lone_mask(self.kerb_forms, self.pav, self.junctions(), self.pit_rows,
                                              getattr(self, "pit_side", 0))
        self.kerb_drop = (self.kerb_forms.form == kerbstones.DROPPED) & self.pav
        self.kerbstone_cfg = kc

    def pw_at(self, i, col):
        """The pavement's width at row(s) i on side col (0 left, 1 right): the film's (T-011) or pavement_width_m."""
        pw_ = getattr(self, "pav_w", None)
        if pw_ is None:
            return self.c["pavement_width_m"]
        return pw_[i, col]

    def kerb_raise(self, off2, h2, side):
        """Height to add to each corridor vertex for kerbs and pavements."""
        beyond = np.abs(off2) - h2
        lr = (off2 < 0).astype(int)                       # 0 left, 1 right
        has = np.where(lr == 0, self.pav[:, :1], self.pav[:, 1:])
        width = np.where(lr == 0, self.pav_w[:, :1], self.pav_w[:, 1:])      # T-011: the film's width per row
        on = has & (beyond >= self.c["kerb_m"] - 1e-6) & (beyond <= width + 1e-6)
        raise_ = np.where(on, self.c["kerb_height_m"], 0.0)
        if getattr(self, "kerbstone", None) is not None:
            # T-109 (Chris, 19 Dec: "Make the raised kerbs solid at real height"): a pavement whose kerb the survey reads
            # raised stands at the row's height (0.08-0.17 m), not the rule's 0.12 m
            import kerbstones
            hp_ = np.where(self.kerb_forms.form == kerbstones.RAISED, self.kerb_forms.height, float(self.c["kerb_height_m"]))
            raise_ = np.where(on, np.where(lr == 0, hp_[:, :1], hp_[:, 1:]), 0.0)
            # T-109: the corridor's first verge column (0.05 m beyond the edge) on each side carries a lone kerbstone's
            # top at the row's height, and a pavement's kerb lowered to a crossover at a dropped row
            ncols, ns = off2.shape[1], len(side)
            for col, ci in ((0, ncols - ns), (1, ns - 1)):
                first = (beyond[:, ci] > 1e-4) & (beyond[:, ci] < 0.3)
                ks = self.kerbstone[:, col] & first
                raise_[ks, ci] = self.kerb_forms.height[ks, col]
                # a surveyed pavement kerb in a bend tight enough to squeeze that column inside kerb_m (Signpost 58,885 R:
                # 0.015 m) was a ramp from the edge to the 0.5 m column: its top now stands on that column too
                kp = self.pav[:, col] & (self.kerb_forms.form[:, col] == kerbstones.RAISED) & first
                raise_[kp, ci] = self.kerb_forms.height[kp, col]
                kd = self.kerb_drop[:, col] & first
                raise_[kd, ci] = float(self.kerbstone_cfg["dropped_m"])
            self.stats["kerbstone_rows"] = int(self.kerbstone.sum())
        return raise_

    def level_verges(self, Z, off2, h2):
        """T-136 (scenery.edges_open_t136.level_verge; pipeline/edges_open.py): the corridor heights Z with the verge in
        front of a film edge set back from the road held level with the road out to the edge's back, where the 30 m
        grid lets it fall away (Doran's Bend 13,190-13,260 R: the hedge bank's foot 1.2 m under the road, its top hidden).
        Called by build_track after kerb_raise, before the ground mesh is made. Off: Z unchanged (as lap 0.40.23)."""
        p = edges_open.part(self.c, "level_verge")
        path = getattr(self, "work", self.root) / "data/roadside_survey.csv"
        if p is None or not path.exists():
            return Z
        rank = with_car2022({("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3,
                             ("video_harrison", "med"): 2, ("video_2023", "low"): 1})
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
        fixes = [f_ for f_ in (self.c.get("survey_edge_fixes") or []) + fences_t122.edge_fixes(self.c) +
                 edge_heights.edge_fixes(self.c) + edge_kinds.edge_fixes(self.c) + edges_open.edge_fixes(self.c) +
                 hedge_bodies.edge_fixes(self.c)
                 if fix_on(self.c, f_) and f_.get("value") in SURVEY_EDGE]
        frames = []
        fh_path = getattr(self, "work", self.root) / "data/edge_heights_film.csv"
        if self.c.get("film_edge_heights", True) and fh_path.exists():
            frames = [f_ for f_ in csv.DictReader(fh_path.open(encoding="utf-8"))
                      if str(f_.get("enabled") or "true").strip().lower() != "false" and f_.get("value") in SURVEY_EDGE
                      and switch_on(self.c, f_.get("switch"))]
        n10 = int(self.st[-1] // 10) + 1
        win = edges_open.winners(rows, rank, fixes, frames, n10)
        reach = edges_open.level_reach(p, win, self.st, setback_m)
        skip = np.zeros((len(self.st), 2), bool)
        skip |= self.junctions()
        if self.pit_rows is not None:
            skip[self.pit_rows, getattr(self, "pit_side", 0)] = True
        cut_ = np.array([bool(self.flavour(i).get("cut_slope_banks")) for i in range(len(self.st))])
        skip[cut_] = True                        # the open moor's banks are the hillside cut back (_cut_slope)
        step = float(np.median(np.diff(self.st))) if len(self.st) > 1 else 1.0
        Z2, raised = edges_open.level_ground(p, Z, off2, h2, reach, skip, step)
        self.stats["t136_level_verge_m"] = int(round(raised))
        self.stats["t136_level_verge_lift_max_m"] = round(float(np.max(Z2 - np.asarray(Z, float))), 2) if len(Z2) else 0.0
        print(f"level verges (T-136): {int(round(raised))} m of road side held level before a set-back film edge")
        return Z2

    def face_material(self, beyond_a, beyond_b, side_left, rows, default_mat, e, n):
        """Material for corridor faces between offsets beyond_a..beyond_b (distances past the road edge)."""
        mats = self.classify(e, n, default_mat)
        has = self.pav[rows, 0 if side_left else 1]
        lo, hi = np.minimum(beyond_a, beyond_b), np.maximum(beyond_a, beyond_b)
        kerb = self.c["kerb_m"]
        mats = np.where(has & (hi <= kerb + 1e-6), "kerb", mats)
        if getattr(self, "kerbstone", None) is not None:          # T-109: a lone kerbstone's face
            mats = np.where(self.kerbstone[rows, 0 if side_left else 1] & (hi <= kerb + 1e-6), "kerb", mats)
        pw_ = self.pav_w[rows, 0 if side_left else 1]                       # T-011: the film's width per row
        mats = np.where(has & (lo >= kerb - 1e-6) & (hi <= pw_ + 1e-6), "pavement", mats)
        if hasattr(self, "junc"):          # junction mouths: tarmac from the road edge to the end of the bellmouth
            jm_ = self.junc[rows, 0 if side_left else 1] & (hi <= self.c["mouth_depth_m"] + 1e-6)
            lo_only = getattr(self, "junc_layout_only", None)
            if lo_only is not None:
                # T-036: on rows only a `mouth_rows: layout` pad opens (Signpost), tarmac only where the pad lies, so the
                # grass comes up to its corners' kerb lines instead of a paved block out to mouth_depth_m
                sel_ = np.flatnonzero(jm_ & lo_only[rows, 0 if side_left else 1])
                if len(sel_):
                    on_ = self.junction_layouts.on_pad(np.asarray(e)[sel_], np.asarray(n)[sel_], 0.3)
                    jm_[sel_[~on_]] = False
            mats = np.where(jm_, self.junction_material(0.0), mats)
        return mats

    def junction_material(self, past_m):
        """Surface of a junction mouth or side road `past_m` metres beyond the course's edge (scenery.junction_surface,
        Chris 13 Dec): the course's own asphalt (road_mouth) across the bellmouth and the first first_m of the side road,
        the side road's (road_side) beyond, with a clean joint between. enabled: false = road_side everywhere (v16v)."""
        js = self.c.get("junction_surface") or {}
        if not js.get("enabled", False):
            return "road_side"
        return str(js.get("mouth", "road_mouth")) if past_m <= float(js.get("first_m", 8.0)) else str(js.get("side", "road_side"))

    # ------------------------------------------------------------------ objects
    def build(self, surface: Surface, chunk_of, origin, out: Path):
        self.out_dir = out
        e0, n0, z0 = origin
        self._origin_en = (e0, n0)
        lay = Layer(chunk_of)
        lay.merge = dict(self.c.get("chunk_merge") or {})
        import life3d                   # crowds.yaml life3d: the Crowds objects in grid_m cells while the 3D people are on
        lay.grid = life3d.grid(self.c.get("chunk_grid") or {})
        BARE_STRAW[0] = bool(self.c.get("bare_straw", False))
        # T-049: hedges and shrubs kept out of the race barriers' footprints (hedges_behind_barriers, run with T-042's guard)
        hb_ = self.c.get("hedges_behind_barriers") or {}
        FOOTPRINT[0] = dict(hb_) if hb_.get("enabled", False) else None
        import trees as _trees
        _trees.GRASS_MAX_M[0] = self.c.get("grass_card_max_m")
        # scenery.leaf_card_trim (0.35.0, review-v0.34.0 finding 4): crown and cluster cards cut to their drawing's opaque
        # part (trees.TRIM, data/atlas_trim.json); off = the full cells, as 0.34.0
        lct_ = self.c.get("leaf_card_trim") or {}
        _trees.TRIM.clear()
        if lct_.get("enabled", False):
            _trees.load_trim(self.root / _trees.trim_file(self.c))      # T-074: the open crowns' own file when crown_open is on
            self.stats["leaf_card_trim_cells"] = sum(len(v_) for v_ in _trees.TRIM.values())
        # scenery.fill_rate (0.36, review-v0.35.0 plan 7; docs/performance.md "Fill-rate switches (0.36)"): card_hull cuts
        # the clear corners off each trimmed crown and cluster card (needs leaf_card_trim and the file's "cuts")
        fr_ = self.c.get("fill_rate") or {}
        ch_ = fr_.get("card_hull") or {}
        _trees.HULL[0] = int(ch_.get("corners", 2)) if (ch_.get("enabled", False) and lct_.get("enabled", False)) else 0
        if _trees.HULL[0]:
            self.stats["card_hull_corners"] = _trees.HULL[0]
        # scenery.crown_open (T-074): crown cards lit as one rounded mass, one hue per crown (trees.CROWN_ROUND, CROWN_HUE);
        # the drawings' side of it is in the crown atlas (textures.leaf_settings, leafart.OPEN). off = as 0.39.1
        co_ = self.c.get("crown_open") or {}
        _trees.CROWN_ROUND[0] = float(co_["card_round"]) if (co_.get("enabled", False) and co_.get("card_round") is not None) else None
        _trees.CROWN_HUE[0] = not (co_.get("enabled", False) and co_.get("card_hue", True) is False)
        BALES_AS[0] = str(self.c.get("bales_as", "sheeted"))
        P = lambda e, n, z: np.array([e - e0, n - n0, z - z0])  # noqa: E731
        up = np.array([0, 0, 1.0])
        road_core = self.line.buffer(float(self.half.max()) + 0.5)
        clear = self.c["clearance_m"]

        def edge_dist(e, n):
            _, o, _ = surface.station_offset(np.atleast_1d(e), np.atleast_1d(n))
            i = surface.tree.query(np.c_[np.atleast_1d(e), np.atleast_1d(n)])[1]
            return np.abs(o) - self.half[i]

        # ---- buildings
        self._prepare_building_context()
        try:
            _dc = yaml.safe_load((self.root / "config/dressing.yaml").read_text()) or {}
            self.c["building_collide_within_m"] = float((_dc.get("buildings") or {}).get("collide_within_m", 8.0))
            # race_day.round_bale_form: the form of every wrapped round bale (landmarks and dressing draw them)
            sf.BALE_FORM.clear()
            sf.BALE_FORM.update((_dc.get("race_day") or {}).get("round_bale_form") or {})
        except FileNotFoundError:
            pass
        from landmarks import Landmarks
        self.landmarks = Landmarks(self, surface)
        # every build checks the film survey's junction and building rows against this build's map side and stops if
        # a kilometre is more than survey_alignment.fail_m out (pipeline/survey_alignment.py, docs/film-survey.md)
        import survey_alignment
        survey_alignment.build_hook(self, out)
        # buildings as the films show them: looks for the mapped ones, and the ones the map lacks (film_buildings.py)
        import film_buildings
        n_map = len(self.buildings)
        self._fronts_by_hand("add")                   # houses the films show and the map lacks, placed by hand (data/building_fronts.csv)
        film_buildings.apply(self, surface, out)
        by_hand = self._fronts_by_hand("place")       # moves, clears and looks by hand, before the general rule
        if self._fronts_to_pavement() or len(self.buildings) != n_map or by_hand:
            self._prepare_building_context()
        nb = dropped = trimmed = 0
        blist = []                                    # build/<section>/buildings.csv: what stands where, and from what
        kinds: dict[str, int] = {}
        styled_from_map = 0
        mq_ = self.c.get("marquees") or {}
        mq_ids = tuple(str(x) for x in (mq_.get("ids") or [])) if mq_.get("enabled", False) else ()
        for idx, (r, g) in enumerate(self.buildings):
            polys = [g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))
            marquee = bool(mq_ids) and str(r.get("id", "")).startswith(mq_ids)
            if marquee:
                polys = [m_ for p_ in polys for m_ in self._marquee_modules(p_, float(mq_.get("module_m", 5.5)))]
                self.stats["marquee_modules"] = self.stats.get("marquee_modules", 0) + len(polys)
            for poly in polys:
                if poly.area < 4:
                    continue
                ext = np.asarray(shapely.orient_polygons(poly).exterior.coords)[:-1, :2]
                if edge_dist(ext[:, 0], ext[:, 1]).min() < clear:
                    # footprint reaches the road (map and road line disagree by a metre or two): cut the
                    # front back to the clearance line if most of the building is left, else drop it
                    k_ = int(surface.station_offset(np.array([poly.centroid.x]), np.array([poly.centroid.y]))[0][0])
                    rows = np.arange(k_ - 60, k_ + 61) % (len(self.st) - 1)
                    road_here = LineString(np.c_[self.pe[rows], self.pn[rows]]).buffer(float(self.half[rows].max()) + clear + 0.2)
                    cut = poly.difference(road_here)
                    cut = max(getattr(cut, "geoms", [cut]), key=lambda g_: g_.area) if not cut.is_empty else cut
                    if cut.is_empty or cut.geom_type != "Polygon" or cut.area < 0.5 * poly.area:
                        dropped += 1
                        continue
                    poly = shapely.simplify(cut, 0.05)
                    trimmed += 1
                if self.in_pit_strip(surface, ext).any():
                    dropped += 1                    # the pit strip and garages stay clear (review-v16j: one stood on it)
                    self.stats["buildings_off_pit_strip"] = self.stats.get("buildings_off_pit_strip", 0) + 1
                    continue
                lm = self.landmarks.for_building(idx)
                if lm and lm.get("omit"):
                    # a map outline a landmark entry marks as no building (an open canopy, OSM building=roof, that a
                    # film shows as garden and trees): not drawn (T-094, behind the Swan, 38,200 R)
                    self.stats["landmark_outlines_omitted"] = self.stats.get("landmark_outlines_omitted", 0) + 1
                    continue
                if not lm and (self.film_style.get(idx) or {}).get("_skip"):
                    continue                        # the map's "roof" over a filling station: drawn as the canopy below
                far_b = float(edge_dist(ext[:, 0], ext[:, 1]).min()) > self.c.get("building_collide_within_m", 8.0)
                lay.kind_map = {"Buildings": "BldBack"} if far_b else {}
                if lm and lm.get("canted_corner"):  # a corner the photographs show cut off at 45 degrees (Ballacraine)
                    poly = self.landmarks.canted(lm, poly, surface)
                poly_full = poly                    # the whole outline, for buildings.csv and the contact feet
                if lm and lm.get("split"):          # ranges of different heights under one outline (The Mitre, 15 Dec)
                    from landmarks import split_parts
                    parts_ = split_parts(lm, poly, surface)
                    for p_, sub_ in parts_[1:]:
                        st_p = ({"kind": (sub_.get("style") or {}).get("kind", "landmark"), "source": "landmark model"}
                                if sub_.get("model_only") else self._building(lay, r, p_, surface, P, idx, sub_.get("style")))
                        self.landmarks.built(sub_, p_, st_p, lay, surface, P)
                    poly, lm = parts_[0]
                if lm and lm.get("model_only"):     # the landmark model draws the whole building
                    st_ = {"kind": (lm.get("style") or {}).get("kind", "landmark"), "source": "landmark model"}
                elif marquee:
                    # scenery.marquees (review-v0.25.0 plan 7): one peaked white marquee per module, the roof a peak
                    # (pyramid) on a near-square module, a ridge across the row (gabled, ridge along the module's
                    # long side) on a deep one
                    mr_ = shapely.minimum_rotated_rectangle(poly)
                    cc_ = np.asarray(mr_.exterior.coords)[:4, :2]
                    e1_, e2_ = float(np.linalg.norm(cc_[1] - cc_[0])), float(np.linalg.norm(cc_[2] - cc_[1]))
                    ov_ = {**(self.film_style.get(idx) or {}), "roof": mq_.get("roof", "canvas_white"),
                           "roof_shape": "pyramid" if max(e1_, e2_) / max(min(e1_, e2_), 0.1) < 1.5 else "gabled",
                           "pitch_deg": float(mq_.get("pitch_deg", 32)), "windows": False, "chimneys": 0, "ridge": "long"}
                    st_ = self._building(lay, r, poly, surface, P, idx, ov_)
                else:
                    st_ = self._building(lay, r, poly, surface, P, idx, lm.get("style") if lm else self.film_style.get(idx))
                if lm:
                    self.landmarks.built(lm, poly, st_, lay, surface, P)
                poly = poly_full
                self.__dict__.setdefault("_bld_feet", []).append(np.asarray(poly.exterior.coords)[:, :2])   # item 4
                k_, o_, _ = surface.station_offset(np.array([poly.centroid.x]), np.array([poly.centroid.y]))
                if float(edge_dist(ext[:, 0], ext[:, 1]).min()) < 60.0:
                    blist.append(dict(station_m=f"{float(self.st[int(k_[0])]):.0f}", side="L" if float(o_[0]) > 0 else "R",
                                      edge_m=f"{float(edge_dist(ext[:, 0], ext[:, 1]).min()):.1f}", area_m2=f"{poly.area:.0f}",
                                      kind=st_.get("kind", ""), storeys=st_.get("storeys", ""), wall=st_.get("wall", ""),
                                      roof=st_.get("roof", ""), roof_shape=st_.get("roof_shape", ""),
                                      source=(lm["name"] if lm else "") or st_.get("source", ""),
                                      film=getattr(self, "film_note", {}).get(idx, "") if not lm else "",
                                      map_id=str(r.get("id") or "")[:24]))
                kinds[st_["kind"]] = kinds.get(st_["kind"], 0) + 1
                if "film:" in st_.get("source", "") or r.get("film_added"):
                    k_ = int(surface.station_offset(np.array([poly.centroid.x]), np.array([poly.centroid.y]))[0][0])
                    self.film_styled = getattr(self, "film_styled", [])
                    self.film_styled.append(dict(station_m=round(float(self.st[k_])), kind=st_["kind"], storeys=st_.get("storeys"),
                                                 wall=st_.get("wall"), roof=st_.get("roof"), added=bool(r.get("film_added")),
                                                 source=st_.get("source", "")))
                styled_from_map += "map:" in st_["source"]
                lay.kind_map = {}
                nb += 1
        self.stats["buildings"] = nb
        house_types.report(self, out)
        for _m, _sd, cx_, cy_, hd_, look_, cl_, cd_ in getattr(self, "film_canopies", []):
            # a filling station's canopy (film rows of value petrol_station): four posts and a WHITE slab with a thin
            # stripe of the colour the film row names, over two pump islands. Until 12 Dec the whole fascia took the
            # colour (Union Mills: a red slab; the 2023 onboard at 112.6 s and a 2018 photograph show white, red stripe).
            ch_, cf_ = film_buildings.CANOPY[2:]
            z_ = float(surface(np.array([cx_]), np.array([cy_]))[0])
            t_c = np.array([math.cos(hd_), math.sin(hd_)])
            sf.petrol_station(lay, cx_, cy_, z_, t_c, np.array([-t_c[1], t_c[0]]), P, w=cl_, d=cd_, kind="Walls",
                              stripe=None if look_ == "steel_white" else look_, h=ch_,
                              brand=self._petrol_brand(_m, _sd, cx_, cy_, surface))
            self.stats["film_canopies"] = self.stats.get("film_canopies", 0) + 1
        with (Path(out) / "buildings.csv").open("w", newline="", encoding="utf-8") as f_:
            w_ = csv.DictWriter(f_, ["station_m", "side", "edge_m", "area_m2", "kind", "storeys", "wall", "roof", "roof_shape", "source", "film", "map_id"])
            w_.writeheader()
            w_.writerows(sorted(blist, key=lambda r_: float(r_["station_m"])))
        self.stats["buildings_by_kind"] = dict(sorted(kinds.items()))
        self.stats["buildings_with_map_style_facts"] = styled_from_map
        self.stats["buildings_dropped_too_close_to_road"] = dropped
        self.stats["buildings_trimmed_back_from_road"] = trimmed
        self.landmarks.standalone(lay, surface, P)
        self.stats["landmarks"] = self.landmarks.report(out)

        # Which side of which station already has something beside the road (column 0 = left, 1 = right),
        # and where a side road joins, so nothing is drawn across its mouth.
        self.lined = np.zeros((len(self.st), 2), bool)
        self.lined_soft = np.zeros((len(self.st), 2), bool)   # lined only by a mapped wire fence set back from the road
        lined_hard = np.zeros((len(self.st), 2), bool)
        self.lined_back = np.zeros((len(self.st), 2), bool)    # a mapped wall or hedge 3-8 m back (and none nearer)
        lined_close = np.zeros((len(self.st), 2), bool)
        self.mouth = np.zeros((len(self.st), 2), bool)
        self.mouth_gw = np.zeros((len(self.st), 2), bool)      # mouths of public roads (give-way lines)

        def mark(mask, pts, lo, hi, spread):
            i, o, _ = surface.station_offset(pts[:, 0], pts[:, 1])
            o = self.map_offset(i, o)           # judged against the map's road, not the eased one (build_track.ease_shift)
            ed = np.abs(o) - self.half[i]
            sel = (ed > lo) & (ed < hi)
            for k in range(-spread, spread + 1):
                mask[np.clip(i[sel] + k, 0, len(self.st) - 1), np.where(o[sel] > 0, 0, 1)] = True
        on_route = self.line.buffer(2.5)
        for r, g in self.segments:
            for part in (g.geoms if g.geom_type == "MultiLineString" else [g]):
                if part.length < 4 or on_route.intersection(part).length > 0.8 * part.length:
                    continue
                pts_ = np.asarray(shapely.segmentize(part, 2.0).coords)[:, :2]
                mark(self.mouth, pts_, -0.5, 9.0, 5)
                if r["class"] in GIVE_WAY_CLASSES:
                    mark(self.mouth_gw, pts_, -0.5, 9.0, 5)

        # ---- barriers (walls, hedges, fences)
        nbar = 0
        # Mapped fences gone by the reference year (scenery.fences_removed: [from_m, to_m, why]): the map lags
        # the road (2023: the Mountain Mile lost its post-and-wire fences, review-v15 4.1 item 5)
        gone = [(float(a_), float(b_)) for a_, b_, *_ in (self.c.get("fences_removed") or [])]
        st_kd = cKDTree(np.c_[self.pe, self.pn]) if gone else None
        mb_ = self.c.get("manx_banks") or {}
        mb_on = bool(mb_.get("enabled")) and bool(mb_.get("film_before_mapped_hedge", True))
        mb_skip = [(float(a_), float(b_)) for a_, b_ in mb_.get("skip_m", [])]
        self.lined_hedge = np.zeros((len(self.st), 2), bool)   # lined by a mapped hedge whose drawing waits for the film edges
        # Mapped barriers the films show as something else (scenery.mapped_barriers_as: {osm way: class or none}): e.g.
        # Windy Corner, where two mapped moor walls are post-and-wire on film and drew a dark band across the sea view.
        # An entry with `switch: <scenery key>` (T-085) recasts only while that key is on.
        recast = {str(k): v for k, v in (self.c.get("mapped_barriers_as") or {}).items()
                  if not isinstance(v, dict) or switch_on(self.c, v.get("switch"))}
        for r, g in self.infra:
            cls_ = r["class"]
            if recast and r["subtype"] == "barrier":
                way = str(((r.get("sources") or [{}])[0] or {}).get("record_id") or "").split("@")[0]
                if way in recast:
                    cls_ = (recast[way] or {}).get("as") if isinstance(recast[way], dict) else recast[way]
                    self.stats["mapped_barriers_recast"] = self.stats.get("mapped_barriers_recast", 0) + 1
            spec = WALL_LIKE.get(cls_)
            if not spec or r["subtype"] != "barrier" or g.geom_type not in ("LineString", "MultiLineString"):
                continue
            mat, h, w = spec
            if r.get("height"):
                h = float(r["height"])
            g = g.difference(self.line.buffer(float(self.half.max()) + clear))
            for part in (g.geoms if hasattr(g, "geoms") else [g]):
                if part.length < 1.0:
                    continue
                d = np.asarray(shapely.segmentize(part, 2.0).coords)[:, :2]
                mark(self.lined, d, 0.0, 8.0, 2)
                if mat == "hedge" and mb_on:
                    # Manx banks (capture review 0.19.2 WP1): a mapped hedge no longer blocks the film's own reading of
                    # the edge (59,220-59,480 m left: the 2023 film's "tall dense hedge on bank with gorse, bramble"
                    # was drawn as the map's 1.7 m hedge shell). It is drawn after the film edges, and only where the
                    # film drew no wall, bank or hedge of its own near the road (_map_hedges_after_survey).
                    s_h = float(np.asarray(self.st)[self._kd_st().query(d[len(d) // 2])[1]])
                    if not any(a_ <= s_h <= b_ for a_, b_ in mb_skip):
                        mark(self.lined_soft, d, 0.0, 8.0, 2)
                        mark(self.lined_hedge, d, 0.0, 8.0, 2)
                        keep_h = edge_dist(d[:, 0], d[:, 1]) >= clear
                        self.__dict__.setdefault("_map_hedge_jobs", []).append((d, keep_h, h, w))
                        continue
                # a mapped wire fence 3 m or more back is "soft": it does not stop a wall, bank or hedge the film saw
                # nearer the road (12 Dec, the Verandah, 47.5-48.2 km right: 2023 film, high confidence, a 1 m
                # slate retaining wall at the road edge with the fence above it; the mapped fence blocked 250 m of it)
                if mat == "fence_wire":
                    mark(self.lined_soft, d, 3.0, 8.0, 2)
                    mark(lined_hard, d, 0.0, 3.0, 2)
                else:
                    mark(lined_hard, d, 0.0, 8.0, 2)
                    mark(self.lined_back, d, 3.0, 8.0, 2)
                mark(lined_close, d, 0.0, 3.0, 2)
                ws_ = wall_faults.part(self.c, "wall_shift")
                if ws_ is not None and mat != "fence_wire":
                    # T-140 wall_shift: a mapped wall the films put nearer the road, moved after it marked the side
                    # (nothing else on that side changes)
                    i_w, o_w, _ = surface.station_offset(d[:, 0], d[:, 1])
                    d, mv_ = wall_faults.shift_wall(d, np.asarray(self.st)[i_w], o_w, self.le[i_w], self.ln[i_w],
                                                    ws_.get("entries"))
                    if mv_ > 0:
                        self.stats["wall_faults_t140_shift_max_m"] = round(max(self.stats.get("wall_faults_t140_shift_max_m", 0.0), mv_), 2)
                keep = (edge_dist(d[:, 0], d[:, 1]) >= clear) & ~self.in_pit_strip(surface, d)
                if hasattr(self, "pav") and self.c.get("walls_behind_pavement", True):
                    # a mapped wall in a pavement cell stands behind the pavement, not on it (review-v16k 5a: 464
                    # cells, mostly mapped and house-front walls): pushed back up to 2.5 m, dropped past that
                    i_, o_, _ = surface.station_offset(d[:, 0], d[:, 1])
                    col_ = np.where(o_ > 0, 0, 1)
                    need = self.pw_at(i_, col_) + 0.15 - (np.abs(o_) - self.half[i_])
                    onp = self.pav[i_, col_] & (need > 0) & keep
                    if onp.any():
                        sg_ = np.where(o_ > 0, 1.0, -1.0)
                        d = d.copy()
                        d[onp, 0] += (sg_ * self.le[i_] * need)[onp]
                        d[onp, 1] += (sg_ * self.ln[i_] * need)[onp]
                        keep &= ~(onp & (need > 2.5))
                        self.stats["walls_pushed_off_pavement"] = self.stats.get("walls_pushed_off_pavement", 0) + int(onp.sum())
                if gone and mat == "fence_wire":
                    s_pt = np.asarray(self.st)[st_kd.query(d)[1]]
                    near = edge_dist(d[:, 0], d[:, 1]) < float(self.c.get("fences_removed_within_m", 4.0))
                    for a_, b_ in gone:                # only the fences at the road edge went (film 2025: set-back ones stand)
                        keep &= ~((s_pt >= a_) & (s_pt <= b_) & near)
                for run in _runs(keep):
                    if len(run) >= 2:
                        if mat == "fence_wire" and self._one_fence_defer(d[run], h, w, surface):
                            nbar += 1
                            continue                   # drawn after the film's edges (_one_fence_draw, T-084)
                        self._wall(lay, d[run], h, w, mat, surface, P)
                        nbar += 1
        self.stats["barrier_pieces"] = nbar
        self.lined_soft &= ~lined_hard
        self.lined_back &= ~lined_close

        # ---- edges from the film survey (first, after the mapped barriers, which keep their exact line)
        self.surveyed = np.zeros((len(self.st), 2), bool)
        src = {"map": self.lined.copy()}
        # the Mountain's white culvert walls the films show (data/mountain_white_walls.csv; pipeline/mountain_walls.py),
        # before the survey's own edges, which read them as armco and bales: they stand where their rows say
        mww_ = self.c.get("mountain_white_walls") or {}
        if mww_.get("enabled", False):
            import mountain_walls
            self.stats["mountain_white_walls"] = mountain_walls.draw(self, lay, surface, P, mww_)
        if self._one_fence_cfg():
            self._fence_rec = []                # the film's wire fences, as drawn (_wall records them; T-084)
        if self.c.get("use_film_survey", True):
            self._survey_edges(lay, surface, P)
            self._front_garden_walls(lay, surface, P)
            self._wall_steps(lay, surface, P)
            self._survey_trees(lay, surface, P)
        self._map_hedges_after_survey(lay, surface, P)
        self._one_fence_draw(lay, surface, P)
        src["film"] = self.lined & ~src["map"]

        # ---- trees and roadside hedges from canopy-height data, where it has been fetched
        canopy = self.root / "data/raw/canopy_height.tif"
        if self.c["use_canopy"] and canopy.exists():
            self._canopy(canopy, lay, surface, edge_dist, P)
        src["canopy"] = self.lined & ~src["map"] & ~src["film"]
        self._roadside(lay, surface, P)
        src["old_log"] = self.lined & ~src["map"] & ~src["film"] & ~src["canopy"]
        self._edge_coverage(src, out)
        self._kerb_edge_t135(lay, surface, P)                       # T-135: before the log's and the survey's kerbs
        self._log_items(lay, surface, P)
        if getattr(self, "kerbstone", None) is not None:          # T-109: the painted raised kerbs (pipeline/kerbstones.py)
            import kerbstones
            self.stats["raised_kerbs"] = kerbstones.draw(self, lay, surface, P, self.kerbstone_cfg)
        self._survey_furniture(lay, surface, P)
        if self.c.get("junction_ends", True):
            self._junction_ends(lay, surface, P)
        self._grandstand(lay, surface, P)
        self._shrubs(lay, surface, P)
        self._moor_cover(lay, surface, P)
        self._water_lines(lay, surface, P)
        from dressing import Dressing
        self.stats["dressing"] = Dressing(self, lay, surface, P, self.root / "config/dressing.yaml").build(out)
        if self.__dict__.get("_pending_piers"):
            pg_mod.resolve(self, lay, surface, P)      # T-083: the held gateposts, now every wall and hedge is drawn
        map_trees = "trees_from_canopy" not in self.stats      # mapped trees and woods only without canopy data

        # ---- trees
        trees = []
        for r, g in (self.land if map_trees else []):
            if r["class"] == "tree" and g.geom_type == "Point":
                trees.append((g.x, g.y))
            elif r["class"] == "tree_row" and g.geom_type == "LineString":
                for dd in np.arange(0, g.length, 7.0):
                    p = g.interpolate(dd)
                    trees.append((p.x, p.y))
        near = self.line.buffer(self.c["woods_reach_m"])
        sp = self.c["woods_spacing_m"]
        for m, u in self.ground:
            if m != "woodland" or not map_trees:
                continue
            u = u.intersection(near)
            if u.is_empty:
                continue
            x0, y0, x1, y1 = u.bounds
            if self.stable_woods():
                # T-065: a grid fixed to the map (multiples of the spacing), each point shifted by its own place
                x0, y0 = math.floor(x0 / sp) * sp, math.floor(y0 / sp) * sp
                gx, gy = np.meshgrid(np.arange(x0, x1, sp), np.arange(y0, y1, sp))
                gx, gy = gx.ravel(), gy.ravel()
                jg = (place_uniform("woods_grid", gx, gy, 2) - 0.5) * (2 * sp / 2.5)
                gx, gy = gx + jg[:, 0], gy + jg[:, 1]
            else:
                gx, gy = np.meshgrid(np.arange(x0, x1, sp), np.arange(y0, y1, sp))
                gx = gx.ravel() + self.rng.uniform(-sp / 2.5, sp / 2.5, gx.size)
                gy = gy.ravel() + self.rng.uniform(-sp / 2.5, sp / 2.5, gy.size)
            inside = shapely.contains_xy(u, gx, gy)
            trees.extend(zip(gx[inside], gy[inside]))
        trees = np.array(trees) if trees else np.zeros((0, 2))
        if len(trees):
            trees = trees[edge_dist(trees[:, 0], trees[:, 1]) > self.c["tree_clearance_m"]]
            trees = trees[~self.on_side_road(trees[:, 0], trees[:, 1])]
            trees = trees[~self.on_tarmac(surface, trees[:, 0], trees[:, 1])]
            if len(trees) > self.c["max_trees"]:
                if self.stable_woods():                    # T-065: the ones nearest the road, not a random pick
                    trees = trees[np.argsort(edge_dist(trees[:, 0], trees[:, 1]), kind="stable")[:self.c["max_trees"]]]
                else:
                    trees = trees[self.rng.choice(len(trees), self.c["max_trees"], replace=False)]
            zt = surface(trees[:, 0], trees[:, 1])
            for (x, y), z in zip(trees, zt):
                self._tree(lay, x, y, z, P)
        self.stats["trees"] = int(len(trees)) + self.stats.get("trees_from_canopy", 0)

        # ---- side roads
        self.stats["side_roads"] = self._side_roads(lay, surface, P)
        jl_ = getattr(self, "junction_layouts", None)
        if jl_ is not None:                                # T-009: junction layouts (pipeline/junction_layouts.py)
            self.stats["junction_layouts"] = jl_.build(self, lay, surface, P)

        # ---- furniture and crossings, placed by station and offset
        placements = []
        zebras = []
        for r, g in self.infra:
            if g.geom_type != "Point":
                continue
            kind = r["class"]
            if kind not in FURNITURE and kind != "crossing" or kind in self.c.get("furniture_skip", ()):
                continue                                   # furniture_skip: drawn elsewhere (pole audit: power_pole in dressing)
            if jl_ is not None and jl_.owns_point(kind, g.x, g.y):
                continue                                   # T-009: drawn by the junction layout
            i, o, along = surface.station_offset(np.array([g.x]), np.array([g.y]))
            i, o = int(i[0]), float(o[0])
            if abs(float(along[0])) > 2.0:
                continue                                   # beyond either end of the section
            h = float(self.half[i])
            if abs(o) - h > self.c["furniture_reach_m"]:
                continue
            if kind == "crossing":
                tags = dict(r.get("source_tags") or [])
                marked = tags.get("crossing_ref") == "zebra" or tags.get("crossing:markings") in ("yes", "zebra") \
                    or (tags.get("crossing") in ("zebra", "marked", "uncontrolled") and tags.get("crossing:markings") != "no")
                if marked and abs(o) < 0.6 * h:
                    zebras.append(i)
                    placements.append((kind, self.st[i], 0.0))
                continue
            side = 1.0 if o >= 0 else -1.0
            has_pav = self.pav[i, 0 if side > 0 else 1]
            min_o = h + (0.5 if has_pav else 1.0)
            o2 = side * max(abs(o), min_o)
            x = self.pe[i] + self.le[i] * o2
            y = self.pn[i] + self.ln[i] * o2
            pb_ = fences_t122.part(self.c, "post_box") if kind == "post_box" else None
            if pb_ and ("L" if side > 0 else "R") == pb_["side"] and \
                    float(pb_["from_m"]) <= float(self.st[i]) <= float(pb_["to_m"]):
                # T-122 (scenery.fences_t122.post_box): Bishopscourt's box stands in the road face of the wall-head pier
                # (360 lap 1,722.5-1,724 s, car film 1,462.5 s, 2023 onboard 522.35 s), not on the lawn behind the wall
                # where the map point puts it: drawn there as a wall box (self._t122_wall_box)
                wb_o_ = self._t122_wall_box(lay, pb_, side, P, surface)
                if wb_o_ is not None:
                    placements.append((kind, float(pb_["at_m"]), wb_o_))
                    continue
            z = float(surface(x, y)[0])
            FURNITURE[kind](self, lay, x, y, z, i, side, P)
            placements.append((kind, self.st[i], o2))
        self.stats["furniture"] = len(placements)
        with (out / "placements.csv").open("w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["kind", "station_m", "offset_m"])
            for k, s_, o_ in placements:
                wr.writerow([k, f"{s_:.1f}", f"{o_:.2f}"])

        # ---- road signs and the course's boards (pipeline/signs.py, config/signs.yaml)
        signs_ = road_signs.Signs(self, self._on_pads(surface), P, out)
        self.stats["signs"] = signs_.run(lay)   # T-082: a post on a pad
        # the signs' station rows and sides, for the verge strip (T-012, pipeline/verge_foot.py: nothing in front of a face)
        self._sign_rows = [(int(r_["i"]), "L" if r_["side"] > 0 else "R") for r_ in getattr(signs_, "recs", []) or []]

        # ---- road paint (pipeline/markings.py)
        mcfg = getattr(self, "markings_cfg", None) or {}
        if mcfg.get("enabled", True):
            paint = Paint(self, lay, surface, P, mcfg)
            q = [r for r in csv.DictReader((getattr(self, "work", self.root) / "data/pace_notes.csv").open())
                 if r["corner"] == "Quarterbridge"] if (getattr(self, "work", self.root) / "data/pace_notes.csv").exists() else []
            s_map = getattr(self, "s_map", None)
            if q and s_map is not None:
                s_q = float(q[0]["station_m"])
                to_new = getattr(self, "to_new", None)
                if to_new is not None:
                    s_q = float(to_new(np.array([s_q]))[0])
                paint._quarterbridge = float(np.argmin(np.abs(s_map - s_q)))
            self.stats["road_paint"] = paint.build()
            for i in zebras:
                paint.map_zebra(i)
            paint.write_log(out / "road_paint_items.csv")
            if getattr(self, "kerb_edge_t135", None) is not None:      # T-135: the broken edge line beside the kerbs
                paint.write_kerb_edge(out / "kerb_edge_paint.csv")
        else:
            self._centre_line(lay, surface, P)

        # ---- road age: covers, gullies, patches, seal, braking rubber (pipeline/road_age.py)
        acfg = getattr(self, "road_age_cfg", None) or {}
        if acfg.get("enabled", True):
            import road_age
            age = road_age.RoadAge(self, lay, surface, P, acfg)
            self.stats["road_age"] = age.build(getattr(self, "v_road", None))
            age.write_log(out / "road_age_items.csv")

        # ---- contact darkening (item 4, capability audit): the feet for the ground, and the objects' own feet
        if (self.c.get("near_detail") or {}).get("enabled", False):
            self._tufts(lay, surface, P)
        # near-field hedgerow foliage (14 Dec; pipeline/hedgerow.py, scenery.near_tufts): sprigs, shoots, grass, ferns,
        # flowers and ivy on the hedges, banks and walls nearest the road. enabled: false = as 0.32.
        if (self.c.get("near_tufts") or {}).get("enabled", False):
            import hedgerow
            hedgerow.place(self, lay, surface, P)
        # the verge strip at the feet of hedges, banks and walls (T-012; pipeline/verge_foot.py, scenery.verge_foot).
        # enabled: false = the ground as lap 0.40.12.
        if (self.c.get("verge_foot") or {}).get("enabled", False):
            import verge_foot
            verge_foot.place(self, lay, surface, P)
        # garden shrubs behind front-garden walls (hedges round 2, T-058; scenery.hedges_r2.garden_shrubs)
        if self.c.get("use_film_survey", True):
            hedges_r2.garden_shrubs(self, lay, surface, P)
        pg_mod.prune_lone(self, lay, out)   # T-094: a held pier whose wall was cut back after it stood comes out again
        self._contact_feet(out)
        if (self.c.get("near_detail") or {}).get("enabled", False):
            self._lod_fill(lay)
        self._moor_walls(lay, origin)
        self._contact_objects(lay, surface, origin)
        __import__("far_walls").apply(self, lay, Mesh)     # T-138 far lane: mapped walls far out on the hill (far_walls.py)
        return lay

    def _moor_walls(self, lay, origin):
        """Mountain walls in their own tone (13 Dec, evaluation-20261213 item 8): the lap-wide stone_wall was lightened
        to the lowland films (ea425e6: 32,300 L and Braddan, sunlit walls 1.15-1.25x the road). On the Mountain the
        films show dark weathered slate (2023 47,495-48,205 R "mortared slate-stone retaining wall"; Harrison 47,779 R
        "dark slate and red-brown", 52,678 L "dark dry stone", 54,088 L "dark low stone wall") and grey rubble no lighter
        than the sunlit road (2023 53,440 L). Every stone_wall object (and its LOD1) whose vertices stand above
        scenery.moor_walls.above_m (median) is drawn in wall_moor instead: same grain and shape, own colour.
        enabled: false = as v16w."""
        mw = {"enabled": True, "above_m": float(self.c.get("moor_bank_above_m", 230.0)), **(self.c.get("moor_walls") or {})}
        if not mw["enabled"]:
            return
        z0 = float(origin[2])
        moved = 0
        # 0.18.0: turf tops and verge strips drawn with Walls in the lowland grass_verge read as a lime strip on the
        # Mountain (0.17.0 mountain_47500): above the same height they take the moor's own bank turf (moor_bank)
        up = set()
        for key, m in lay.parts.items():             # decided on LOD0, applied to both levels (pairs share a key)
            if key[1].split("#")[0] == "grass_verge" and key[0].startswith("Walls") and m.v and \
                    float(np.median(np.asarray(m.v)[:, 2])) + z0 > mw["above_m"]:
                up.add(key)
        p1_ = getattr(lay, "parts_lod1", {})
        up = {k_ for k_ in up if (k_[0], k_[1].replace("grass_verge", "moor_bank", 1)) not in lay.parts
              and (k_[0], k_[1].replace("grass_verge", "moor_bank", 1)) not in p1_}
        sod = 0
        for parts in (lay.parts, getattr(lay, "parts_lod1", {})):
            for key in [k_ for k_ in parts if k_ in up]:
                nk = (key[0], key[1].replace("grass_verge", "moor_bank", 1))
                if nk not in parts:
                    parts[nk] = parts.pop(key)
                    sod += 1
        self.stats["moor_wall_sod_tops"] = sod
        for parts in (lay.parts, getattr(lay, "parts_lod1", {})):
            for key in [k_ for k_ in parts if k_[1].split("#")[0] == "stone_wall"]:
                m = parts[key]
                if not m.v:
                    continue
                if float(np.median(np.asarray(m.v)[:, 2])) + z0 <= mw["above_m"]:
                    continue
                nk = (key[0], key[1].replace("stone_wall", "wall_moor", 1))
                if nk in parts:
                    continue
                parts[nk] = parts.pop(key)
                moved += 1
        # keep LOD pairs together: a LOD1 whose LOD0 moved follows it (and the other way round)
        p1 = getattr(lay, "parts_lod1", {})
        for key in list(p1):
            alt = (key[0], key[1].replace("wall_moor", "stone_wall", 1)) if "wall_moor" in key[1] else \
                (key[0], key[1].replace("stone_wall", "wall_moor", 1)) if key[1].startswith("stone_wall") else None
            if alt and key not in lay.parts and alt in lay.parts and alt not in p1:
                p1[alt] = p1.pop(key)
        self.stats["moor_wall_objects"] = moved

    # ------------------------------------------------------------------ near detail (item 3)
    def _ivy_face_of(self, value, note, h):
        """scenery.ivy_face (15 Dec, review-v0.30.0 finding 7): a tall hedge or hedge bank the film note says is ivy (2023
        onboard 742.4 s, Milntown 36,621-36,680 R: a wall of dense ivy and foliage to the ground, 3.5 m) was drawn as a
        moss-on-rock bank with the hedge on top: from the saddle a stone face. True where the edge's value is one of
        ivy_face.values, its height at least min_h_m, and its film note names ivy covering it (not ivy only on tree
        trunks, on top, or in places); then _wall draws the hedge from the ground in the leaf material with ivy_tint and
        no bank under it. SEEN: ivy, per row. ESTIMATED: the tint. enabled: false = as 0.30.0."""
        cf = self.c.get("ivy_face") or {}
        if not cf.get("enabled", False) or value not in tuple(cf.get("values", ["hedge_bank", "sod_bank", "hedge"])):
            return False
        if float(h) < float(cf.get("min_h_m", 1.8)):
            return False
        n = (note or "").lower()
        if not re.search(r"\bivy\b", n):
            return False
        n2 = re.sub(r"ivy[- ]clad (trees?|trunks?)|ivy-covered trees?|ivy (at|on) (the )?top|ivy in places|ivy at base", "", n)
        return bool(re.search(r"\bivy\b", n2))

    def _ivy_stone_rows(self, side):
        """scenery.ivy_face.stone_base: (from_m, to_m, base_h_m) of data/ivy_stone_base.csv for this side, where the
        frames show a stone face at the foot of an ivy face. [] when ivy_face or stone_base is off (= 0.33.0)."""
        cf = self.c.get("ivy_face") or {}
        sb = cf.get("stone_base") or {}
        if not cf.get("enabled", False) or not sb.get("enabled", False):
            return []
        path = getattr(self, "work", self.root) / sb.get("file", "data/ivy_stone_base.csv")
        if not path.exists():
            return []
        out = []
        for r in csv.DictReader(path.open(encoding="utf-8")):
            if str(r.get("enabled") or "true").strip().lower() == "false" or r.get("side") not in (side, "B"):
                continue
            out.append((float(r["from_m"]), float(r["to_m"]), float(r["base_h_m"])))
        return out

    def _coping(self, seed):
        """How a stone wall is topped, from the film note of its stretch where there is one (data/roadside_survey.csv,
        489 stone-wall rows: 'grass/fern/ivy on top' 13, 'coping' 10, 'rubble/rough/uneven' 75, railings or hedge on top
        25), else by rule (ESTIMATED shares: scenery.near_detail.walls.coping_share): sod (a turf top), cap (a rounded
        mortar cap), flat (a slab coping) or rough (stones on edge, uneven)."""
        note = (getattr(self, "_edge_note", None) or "").lower()
        v2 = wall_v2(self.c)
        if v2["enabled"] and v2["edge_coping"].get("enabled", True):
            # near detail v2: the classic Manx coping of stones set on edge ("cock and hen"), where the note names it,
            # and a share of the rough tops (SEEN 2023 onboard Crosby 7,500 R: a rubble wall topped with upright stones;
            # Kirk Michael 23,400 R was named too, but its 2023 frames 488.6-490.7 s show no stones on edge). ESTIMATED: share_of_rough.
            so = edge_seen_only(v2)
            if so is not None:
                # edge coping only where seen (15 Dec, review-v0.32.0 finding 3, Chris's card 2): the rule share put
                # stones on edge on 60 % of the rough tops (231 places in 0.32.0) where the survey names it twice; they
                # read as battlements lap-wide. Now only where a film note names it (EDGE_NOTE: on edge, cock and hen,
                # crenellated: SEEN 2023 164.2 s Crosby 7,538 R, 1254.8 s 60,115 R) or `seen` lists the stretch.
                if (note and EDGE_NOTE.search(note)) or self._edge_seen_at(so):
                    return "edge"
                return self._coping_v1(seed, note)
            if note and re.search(r"on[- ]edge|on[- ]end|cock[- ]and[- ]hen|upright stones|vertical stones|stones set upright", note):
                return "edge"
            base_ = self._coping_v1(seed, note)
            if base_ == "rough" and rng_for(("wall_edge", *seed)).random() < float(v2["edge_coping"].get("share_of_rough", 0.6)):
                return "edge"
            return base_
        return self._coping_v1(seed, note)

    def _coping_words(self, note):
        """True when the film note itself says how the wall is topped (the words _coping_v1 reads)."""
        n = (note or "").lower()
        return bool(n) and bool(re.search(r"(grass|turf|sod|fern|ivy|moss|vegetation)[a-z ,]*(top|on top)|grass-topped|grassy top|"
                                          r"topped with|railing|picket|fence on top|hedge on top|coping|capp|slab|rounded|mortar|"
                                          r"flat[- ](top|cap|coping)|rubble|rough|uneven|dry ?stone", n)) or bool(EDGE_NOTE.search(n))

    def _coping_v1(self, seed, note):
        """The 0.32 coping choice (film note, else coping_share)."""
        if note:
            if re.search(r"(grass|turf|sod|fern|ivy|moss|vegetation)[a-z ,]*(top|on top)|grass-topped|grassy top|topped with (grass|turf)", note):
                return "sod"
            if re.search(r"railing|picket|fence on top|topped with (a )?(clipped )?hedge|hedge on top|brick coping|slab|"
                         r"concrete[- ]?(capp|cap|cop)|flat[- ](top|cap|coping)", note):   # review-v16v 7: "concrete-capped" was rounded
                return "flat"
            if re.search(r"coping|capp|rounded|mortar", note):
                return "cap"
            if re.search(r"rubble|rough|uneven|dry stone|drystone", note):
                return "rough"
        share = (self.c.get("near_detail") or {}).get("walls", {}).get("coping_share") or {"cap": 0.4, "rough": 0.35, "sod": 0.25}
        keys = list(share)
        pr = np.asarray([float(share[k]) for k in keys])
        return str(rng_for(("wall_coping", *seed)).choice(keys, p=pr / pr.sum()))

    def _edge_seen_at(self, so, style=None):
        """True when the wall being drawn (self._edge_at: its middle's station and side, set by _wall) lies in one of
        edge_coping.seen_only.seen [[from_m, to_m, side(, style(, switch))], ...] (stretches where a frame shows stones on
        edge). style: "crenel" (blocks with gaps) or "tight" (default); with `style` given, only entries of that style
        count. switch: a scenery key; the entry counts only while it is not false (white walls v2: crosby_crenel_wall)."""
        at = getattr(self, "_edge_at", None)
        if not at or not so.get("seen"):
            return False
        st_, side_ = at
        for e_ in so["seen"]:
            a, b, sd = e_[:3]
            st_e = str(e_[3]) if len(e_) > 3 else "tight"
            if len(e_) > 4 and self.c.get(str(e_[4]), True) is False:
                continue
            if float(a) <= st_ <= float(b) and str(sd) in (side_, "B") and (style is None or st_e == style):
                return True
        return False

    def _hedge_lumps(self, s, seed, clipped, style="-"):
        """hedge_depth (0.36, review-v0.35.0 rank 9 / plan 9 "hedge face as a flat leaf wall"): the hedge face as masses
        of foliage, not a planed wall. Along the hedge (distance s, metres) a wander of lumps lump_m apart: where it is
        low the face is a hollow (pushed in by inset_m, darkened by hollow_dark), where it is high a lit mass (lit). The
        same seed gives the plain hedge (LOD1) and its near LOD0 the same lumps. Returns (hollow 0..1, mass 0..1,
        config) or None when off. SEEN (2023 onboard 668.4 s Kerrowmoar 32,960 R, 176.7 s 8,400 R): deep, uneven leaf
        masses with dark hollows and lit bulges, no plane. ESTIMATED: every size and level."""
        hd = self.c.get("hedge_depth") or {}
        if not hd.get("enabled", False) or len(s) < 2:
            return None
        dp_ = hedges_v2_part(self.c, "depth")
        if dp_ is not None and not clipped and style != "c":
            # (a hedge the film calls clipped keeps 0.36's lumps even when a tall one is loosened on top: the caller then
            # passes style "c"; render 200 m R privet with v2 lumps: a dark facet on a cut face)
            # hedges v2 (T-014): an uncut hedge's face as masses 2-5 m across with hollows up to inset_m deep, darker in
            # the hollows and lighter on the masses than 0.36 drew it. The 0.36 lumps (2.4 / 1.2 m, 0.18 m in) fell
            # between the 2 m points of a survey hedge and did not show: renders of 0.36.0 at 5,150 m R and 32,600 m L
            # read as one planed face where the 2023 onboard (128.5 s, 660.1 s) shows deep masses and dark hollows.
            # Vertex positions and colour only (the colour needs the game's vertex colour, 0.37.0 on). ESTIMATED.
            hd = {**hd, **{k_: v_ for k_, v_ in dp_.items() if k_ != "enabled"}}
        rr = rng_for(("hedge_lump", *seed))
        lm = hd.get("lump_m", [2.4, 1.2])
        w_ = verdure.wander(s, rr, float(lm[0]), 1.0) + 0.5 * verdure.wander(s, rr, float(lm[1]), 1.0)
        k_ = float(hd.get("clipped_k", 0.4)) if clipped else float(hd.get("ragged_k", 1.2)) if style == "r" else 1.0
        hollow = np.clip(np.clip(-w_ * 1.1 - 0.15, 0.0, 1.0) * k_, 0.0, 1.0)
        mass = np.clip(np.clip(w_ * 1.1 - 0.15, 0.0, 1.0) * k_, 0.0, 1.0)
        return hollow, mass, hd

    def _near_hedge(self, m, d, z, hk, nrm, bl, br, tw, lean, sg_f, veg, clipped, tint_k, ends, seed, tr, P, surface, base):
        """LOD0 of a field hedge (item 3a): the plain hedge's line, height and bulge resampled every
        near_detail.hedges.step_m, with a section of five rows on the face that looks at the road (foot, low bulge, full
        bulge, shoulder, top edge), a rounded crown, a top that is ragged at 1.5-4 m (clipped hedges stay nearly level)
        and a slow lean and bulge that wander. Nothing stands further toward the road than the plain hedge's own bulge
        (the hedges collide through hulls built from LOD0). The face away from the road: foot, bulge, top edge.
        SEEN: low, lumpy, uneven hedgerows (2023 film 358 s, Cronk y Voddy; 114 s Union Mills, clipped). ESTIMATED: the
        section's proportions and the noise amplitudes."""
        hc = (self.c.get("near_detail") or {}).get("hedges") or {}
        step = float(getattr(self, "_near_step", None) or hc.get("step_m", 1.0))
        s0 = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        if s0[-1] < 1.0:
            return
        si = np.unique(np.r_[np.linspace(0, s0[-1], max(2, int(np.ceil(s0[-1] / step)) + 1)), s0])
        ip = lambda a: np.interp(si, s0, a)        # noqa: E731
        dd = np.c_[ip(d[:, 0]), ip(d[:, 1])]
        zz = surface(dd[:, 0], dd[:, 1]) + base
        nr = np.c_[ip(nrm[:, 0]), ip(nrm[:, 1])]
        hw = np.linalg.norm(nr, axis=1)
        un = nr / np.maximum(hw, 1e-9)[:, None]
        rr = rng_for(("hedge_near", *seed))
        rag = 0.04 if clipped else 0.16 if tr["style"] == "r" else 0.11
        rag *= float(hc.get("ragged", 1.0))
        h = ip(hk) + verdure.wander(si, rr, rr.uniform(1.5, 2.5), rag) + verdure.wander(si, rr, rr.uniform(3.0, 4.5), rag * 0.8)
        h = np.maximum(h, 0.4)
        b_l, b_r = ip(np.asarray(bl, float) * np.ones(len(d))), ip(np.asarray(br, float) * np.ones(len(d)))
        t_w = ip(np.asarray(tw, float) * np.ones(len(d)))
        lean_ = verdure.wander(si, rr, rr.uniform(8, 16), 0.0 if clipped else float(hc.get("lean_m", 0.08)))
        jig = verdure.wander(si, rr, 1.3, 0.05 if clipped else 0.09)
        crown = (0.10 if clipped else 0.16) * np.clip(hw, 0.2, 0.8) + verdure.wander(si, rr, 2.2, 0.04 if clipped else 0.08)
        tint = None
        if tint_k is not None:
            tint = np.c_[ip(tint_k[:, 0]), ip(tint_k[:, 1]), ip(tint_k[:, 2])]
        up = up_vec()
        sides = (sg_f,) if veg else (1.0, -1.0)
        # per side the rows: (lateral offset in metres along +side, height above the foot)
        rows = {}
        for sg in (1.0, -1.0):
            bb = b_l if sg > 0 else b_r
            lim = hw * (1.0 + bb)                                  # the plain hedge's bulge: never further out
            top_o = hw * (lean + sg * t_w) + sg * lean_            # top edge, leaning with the wander
            if sg in sides:
                r = [(hw, -0.2 + 0 * hw),
                     (np.minimum(hw * (1.0 + 0.55 * bb) + jig * 0.5, lim), np.minimum(0.4, 0.3 * h)),
                     (np.minimum(lim - np.abs(jig), lim), 0.5 * h),
                     (np.minimum(top_o + 0.55 * (lim - top_o) + jig * 0.6, lim), 0.8 * h),
                     (np.minimum(top_o, lim), 0.97 * h)]
            else:
                r = [(hw, -0.2 + 0 * hw), (lim, 0.45 * h), (np.minimum(top_o, lim), 0.97 * h)]
            rows[sg] = [(np.broadcast_to(o, len(si)), np.broadcast_to(hh, len(si))) for o, hh in r]
        lumps_ = self._hedge_lumps(si, seed, clipped, tr["style"]) if veg else None
        rmap_ = {}
        if lumps_ is not None:
            # hedge_depth (as the plain hedge, same lumps): the full bulge and shoulder pushed in at a hollow; vertex
            # colour per row (foot, low bulge, full bulge, shoulder, top edge; the far face foot, bulge, top edge)
            hol_, mas_, hd_ = lumps_
            ins_ = float(hd_.get("inset_m", 0.18)) * hol_
            for sg in sides:
                if len(rows[sg]) == 5:
                    (o2, h2), (o3, h3) = rows[sg][2], rows[sg][3]
                    rows[sg][2] = (np.maximum(np.asarray(o2) - ins_, 0.2 * hw), h2)
                    rows[sg][3] = (np.maximum(np.asarray(o3) - 0.7 * ins_, 0.2 * hw), h3)
            rows_f = [float(v_) for v_ in hd_.get("rows", [0.82, 1.0, 1.05, 1.03])]
            crown_f = float(hd_.get("crown", 1.08))
            dk_, lt_ = float(hd_.get("hollow_dark", 0.30)), float(hd_.get("lit", 0.08))
            base_t = tint if tint is not None else np.ones((len(si), 3))
            for sg in (1.0, -1.0):
                rmap_[sg] = [0, 1, 1, 2, 3] if len(rows[sg]) == 5 else [0, 1, 3]

            def _hc(k_i, row, low=False):
                f_ = crown_f if row == 4 else rows_f[row] * (0.94 if low else 1.0)
                if row in (1, 2):
                    f_ *= (1.0 - dk_ * hol_[k_i] * (0.6 if low else 1.0)) * (1.0 + lt_ * mas_[k_i])
                elif row in (3, 4):
                    f_ *= (1.0 - 0.5 * dk_ * hol_[k_i]) * (1.0 + lt_ * mas_[k_i])
                return tuple(float(np.clip(v_ * f_, 0.0, 1.0)) for v_ in base_t[k_i])
        cr_o = lean_ * 0.5

        def pt(o, hh, j, sg):
            q = dd[j] + un[j] * sg * o[j]
            return P(q[0], q[1], zz[j] + hh[j])

        def cpt(j):
            q = dd[j] + un[j] * cr_o[j]
            return P(q[0], q[1], zz[j] + h[j] + crown[j])
        ua = si
        vrow = None
        if (self.c.get("hedge_face_uv") or {}).get("enabled", False):
            # hedge_face_uv (15 Dec, review-v0.33.0 finding 11): v in metres along the section (row to row, then to the
            # crown), not the row's height; the top-edge-to-crown face took 0.3 m of v over up to a metre of slope, so
            # the near tops of tall hedge banks showed the leaves stretched up the slope (vertical streaks, 36,620 R)
            vrow = {}
            for sg in (1.0, -1.0):
                rw = rows[sg]
                prs = [np.c_[un * sg * np.asarray(o)[:, None], np.asarray(hh)] for o, hh in rw]
                prs.append(np.c_[un * cr_o[:, None], h + crown])
                vs_ = [np.full(len(si), 0.2 + float(rw[0][1][0]))]
                for q in range(1, len(prs)):
                    vs_.append(vs_[-1] + np.linalg.norm(prs[q] - prs[q - 1], axis=1))
                vrow[sg] = vs_
        for j in range(len(si) - 1):
            tn_ = None if tint is None else tuple(float(v_) for v_ in (tint[j] + tint[j + 1]) / 2)
            for sg in (1.0, -1.0):
                rw = rows[sg]
                nn = np.array([*(un[j] * sg), 0.0])
                u_ = 0.0 if sg > 0 else 37.3
                for q in range(len(rw) - 1):
                    (o0, h0), (o1, h1) = rw[q], rw[q + 1]
                    if vrow is not None:
                        v0a, v0b, v1a, v1b = vrow[sg][q][j], vrow[sg][q][j + 1], vrow[sg][q + 1][j], vrow[sg][q + 1][j + 1]
                    else:
                        v0a, v0b, v1a, v1b = 0.2 + h0[j], 0.2 + h0[j + 1], 0.2 + h1[j], 0.2 + h1[j + 1]
                    if lumps_ is not None:
                        ra_, rb_ = rmap_[sg][q], rmap_[sg][q + 1]
                        la_, lb_ = (q == 1 and len(rw) == 5), (q + 1 == 1 and len(rw) == 5)
                        tq_ = [_hc(j, ra_, la_), _hc(j + 1, ra_, la_), _hc(j + 1, rb_, lb_), _hc(j, rb_, lb_)]
                    else:
                        tq_ = tn_
                    m.face([pt(o0, h0, j, sg), pt(o0, h0, j + 1, sg), pt(o1, h1, j + 1, sg), pt(o1, h1, j, sg)], nn + up * (0.2 * q),
                           [(ua[j] + u_, v0a), (ua[j + 1] + u_, v0b), (ua[j + 1] + u_, v1b), (ua[j] + u_, v1a)],
                           tint=tq_)
                # top edge to the crown
                (o0, h0) = rw[-1]
                if vrow is not None:
                    v0a, v0b, v1a, v1b = vrow[sg][-2][j], vrow[sg][-2][j + 1], vrow[sg][-1][j], vrow[sg][-1][j + 1]
                else:
                    v0a, v0b, v1a, v1b = 0.2 + h0[j], 0.2 + h0[j + 1], 0.5 + h0[j], 0.5 + h0[j + 1]
                m.face([pt(o0, h0, j, sg), pt(o0, h0, j + 1, sg), cpt(j + 1), cpt(j)], up + nn * 0.4,
                       [(ua[j] + u_, v0a), (ua[j + 1] + u_, v0b), (ua[j + 1] + u_, v1b), (ua[j] + u_, v1a)],
                       tint=[_hc(j, 3), _hc(j + 1, 3), _hc(j + 1, 4), _hc(j, 4)] if lumps_ is not None else tn_)
        for j, sgn in ((0, -1.0), (len(si) - 1, 1.0)):       # the ends: a fan about the section's middle
            t_ = (dd[min(j + 1, len(si) - 1)] - dd[max(j - 1, 0)])
            tt = np.array([*(t_ / max(np.linalg.norm(t_), 1e-9) * sgn), 0.0])
            ring = [pt(o, hh, j, 1.0) for o, hh in rows[1.0]] + [cpt(j)] + [pt(o, hh, j, -1.0) for o, hh in rows[-1.0]][::-1]
            c_ = P(dd[j][0], dd[j][1], zz[j] + 0.4 * h[j])
            for a in range(len(ring)):
                m.face([ring[a], ring[(a + 1) % len(ring)], c_], tt)
        self.stats["near_hedge_m"] = self.stats.get("near_hedge_m", 0) + int(si[-1])

    def _near_wall(self, m, sod, cope, d, z, hk, w, ridge, s_all, seed, P, surface, base):
        """LOD0 of a field or roadside stone wall (item 3b): resampled every near_detail.walls.step_m; faces battered
        (near_detail.walls.batter, inward only), with rows at 0.4 m (the contact ring) and mid-height whose stones stand
        in and out by up to relief_m (inward only); and a coping by `cope` (_coping): cap (rounded mortar cap, 4 cm proud
        each side), flat (slab, 4 cm proud), rough (stones on edge: an uneven ridge) or sod (a turf top in grass_verge).
        SEEN: rounded cap and grassed tops (2023 film 29-30 s, 106 s, 113 s notes; 114 s frame: rounded top at Union
        Mills). ESTIMATED: proportions, batter and relief."""
        wt_ = getattr(self, "_wall_tint", None)         # a painted wall (BLUE_WALL): its near faces in the paint too
        if wt_ is not None:
            m = _Tinted(m, wt_)
        wc = (self.c.get("near_detail") or {}).get("walls") or {}
        step = float(getattr(self, "_near_step", None) or wc.get("step_m", 1.5))
        batter = float(wc.get("batter", 0.08))
        relief = float(wc.get("relief_m", 0.02))
        vil = getattr(self, "_near_village", None)
        v2 = wall_v2(self.c)
        if vil is not None:                             # a rendered, white or brick wall stands plumb and smooth
            batter, relief = 0.0, 0.0
        # moss and lichen (near detail v2): the foot of a stone wall green and damp, a rendered wall's foot grimy, a few
        # stones of the top green; vertex colour only (the stone texture already carries its courses). SEEN: green feet
        # and tops on the lowland stone walls (2023 onboard Union Mills 4,040-4,160 R, Crosby 7,500 R). ESTIMATED tints.
        mo = v2["moss"] if (v2["enabled"] and v2["moss"].get("enabled", True) and wt_ is None) else None
        foot_t = None
        if mo is not None:
            foot_t = tuple(float(x) for x in (mo.get("grime_tint") if vil is not None else mo.get("foot_tint")))
        s0 = s_all
        if s0[-1] < 1.0:
            return
        si = np.unique(np.r_[np.linspace(0, s0[-1], max(2, int(np.ceil(s0[-1] / step)) + 1)), s0])
        ip = lambda a: np.interp(si, s0, a)        # noqa: E731
        dd = np.c_[ip(d[:, 0]), ip(d[:, 1])]
        zz = surface(dd[:, 0], dd[:, 1]) + base
        t_ = np.gradient(dd, axis=0)
        t_ /= np.maximum(np.linalg.norm(t_, axis=1, keepdims=True), 1e-9)
        un = np.c_[-t_[:, 1], t_[:, 0]]
        rr = rng_for(("wall_near", *seed))
        h = ip(hk)
        rg = ip(ridge)
        hw = w / 2
        ch = {"cap": 0.10, "flat": 0.12, "rough": 0.0, "sod": 0.0, "edge": 0.0}[cope]   # height of the coping course
        if mo is not None:
            # where along the wall the foot is green: a wander, about 60 % of the length (ESTIMATED)
            moss_k = np.clip(verdure.wander(si, rng_for(("wall_moss", *seed)), 3.0, 1.0) * 0.8 + 0.6, 0.0, 1.0)
        hc = np.maximum(h - ch, 0.3)                                                 # face up to here
        inset = np.minimum(batter * np.maximum(hc, 0.0), 0.35 * hw)                  # batter at the top of the face
        mid = 0.4 + (hc - 0.4) * (0.5 + verdure.wander(si, rr, 2.0, 0.12))
        rel = -np.abs(verdure.wander(si, rr, 0.9, relief))                           # stones in and out (inward only)
        if cope == "rough":
            rg = rg * 0.8 + verdure.wander(si, rr, 0.8, 0.06) + 0.03
        up = up_vec()

        def at(j, sg, off, hh):
            q = dd[j] + un[j] * sg * off
            return P(q[0], q[1], zz[j] + hh)
        for j in range(len(si) - 1):
            for sg in (1.0, -1.0):
                nn = np.array([*(un[j] * sg), 0.0])
                o = lambda jj, f_: hw - inset[jj] * f_     # noqa: E731
                rows = [(lambda jj: (o(jj, 0.0), -0.2)),
                        (lambda jj: (o(jj, 0.4 / max(hc[jj], 0.4)) + rel[jj] * 0.5, min(0.4, hc[jj] * 0.6))),
                        (lambda jj: (o(jj, mid[jj] / max(hc[jj], 1e-6)) + rel[jj], mid[jj])),
                        (lambda jj: (o(jj, 1.0), hc[jj]))]
                for q in range(len(rows) - 1):
                    a0, b0 = rows[q](j), rows[q + 1](j)
                    a1, b1 = rows[q](j + 1), rows[q + 1](j + 1)
                    tn_ = None
                    if mo is not None and q == 0:       # the foot row: moss (or grime) at the bottom, clean at 0.4 m
                        f0, f1 = moss_k[j], moss_k[j + 1]
                        mix = lambda f_: tuple(1.0 + (c_ - 1.0) * f_ for c_ in foot_t)       # noqa: E731
                        tn_ = [mix(f0), mix(f1), (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)]
                    m.face([at(j, sg, *a0), at(j + 1, sg, *a1), at(j + 1, sg, *b1), at(j, sg, *b0)], nn, tint=tn_)
                top0, top1 = hw - inset[j], hw - inset[j + 1]
                if cope in ("cap", "flat"):
                    lip0, lip1 = top0 + 0.04, top1 + 0.04
                    m.face([at(j, sg, top0, hc[j]), at(j + 1, sg, top1, hc[j + 1]), at(j + 1, sg, lip1, hc[j + 1]), at(j, sg, lip0, hc[j])], -up + nn * 0.3)
                    hl0, hl1 = hc[j] + (0.06 if cope == "cap" else ch), hc[j + 1] + (0.06 if cope == "cap" else ch)
                    m.face([at(j, sg, lip0, hc[j]), at(j + 1, sg, lip1, hc[j + 1]), at(j + 1, sg, lip1, hl1), at(j, sg, lip0, hl0)], nn)
                    if cope == "cap":       # rounded: shoulder, then up to the ridge
                        sh0, sh1 = lip0 * 0.55, lip1 * 0.55
                        zs0, zs1 = h[j] + rg[j] * 0.55, h[j + 1] + rg[j + 1] * 0.55
                        m.face([at(j, sg, lip0, hl0), at(j + 1, sg, lip1, hl1), at(j + 1, sg, sh1, zs1), at(j, sg, sh0, zs0)], up + nn * 0.7)
                        m.face([at(j, sg, sh0, zs0), at(j + 1, sg, sh1, zs1), at(j + 1, sg, 0.0, h[j + 1] + rg[j + 1]), at(j, sg, 0.0, h[j] + rg[j])], up + nn * 0.2)
                    else:                   # flat slab
                        m.face([at(j, sg, lip0, hl0), at(j + 1, sg, lip1, hl1), at(j + 1, sg, 0.0, hl1), at(j, sg, 0.0, hl0)], up)
                elif cope == "edge":        # stones on edge: a bed at the face top (the stones are drawn below)
                    m.face([at(j, sg, top0, hc[j]), at(j + 1, sg, top1, hc[j + 1]), at(j + 1, sg, 0.0, h[j + 1]), at(j, sg, 0.0, h[j])], up)
                elif cope == "rough":       # stones on edge: straight up to an uneven ridge
                    m.face([at(j, sg, top0, hc[j]), at(j + 1, sg, top1, hc[j + 1]), at(j + 1, sg, 0.0, h[j + 1] + rg[j + 1]), at(j, sg, 0.0, h[j] + rg[j])], up + nn * 0.6)
                else:                       # sod: a turf mound, a little proud of the stone, uneven
                    tgt = sod if sod is not None else m
                    so0, so1 = top0 + 0.03, top1 + 0.03
                    mh0, mh1 = h[j] + 0.12 + 0.6 * rg[j], h[j + 1] + 0.12 + 0.6 * rg[j + 1]
                    tgt.face([at(j, sg, so0, hc[j] - 0.03), at(j + 1, sg, so1, hc[j + 1] - 0.03), at(j + 1, sg, so1 * 0.6, mh1 - 0.06), at(j, sg, so0 * 0.6, mh0 - 0.06)], nn + up * 0.5,
                             [(si[j], 0.0), (si[j + 1], 0.0), (si[j + 1], 0.25), (si[j], 0.25)])
                    tgt.face([at(j, sg, so0 * 0.6, mh0 - 0.06), at(j + 1, sg, so1 * 0.6, mh1 - 0.06), at(j + 1, sg, 0.0, mh1), at(j, sg, 0.0, mh0)], up + nn * 0.2,
                             [(si[j], 0.25), (si[j + 1], 0.25), (si[j + 1], 0.5), (si[j], 0.5)])
        for j, sgn in ((0, -1.0), (len(si) - 1, 1.0)):       # the ends
            tt = np.array([*(t_[j] * sgn), 0.0])
            a_, b_ = hw - inset[j], -(hw - inset[j])
            m.face([at(j, 1.0, hw, -0.2), at(j, 1.0, a_, hc[j]), at(j, -1.0, hw - inset[j], hc[j]), at(j, -1.0, hw, -0.2)], tt)
            topz = h[j] + rg[j] if cope in ("cap", "rough") else (hc[j] + ch if cope == "flat" else
                                                                     h[j] if cope == "edge" else h[j] + 0.12 + 0.6 * rg[j])
            (sod if cope == "sod" and sod is not None else m).face([at(j, 1.0, a_, hc[j]), at(j, 1.0, 0.0, topz), at(j, -1.0, -b_, hc[j])], tt)
        if cope == "edge":
            # which face looks at the road and which end each stone shows the oncoming rider: the far face and the
            # trailing end are left out (the plain field face and the bed close the wall; 6 triangles a stone, not 10)
            jm = len(si) // 2
            road_sg, lap_sg = 1.0, 1.0
            try:
                ia_, oa_, _ = surface.station_offset(np.array([dd[jm, 0] + un[jm, 0] * 0.3, dd[jm, 0] - un[jm, 0] * 0.3]),
                                                     np.array([dd[jm, 1] + un[jm, 1] * 0.3, dd[jm, 1] - un[jm, 1] * 0.3]))
                road_sg = 1.0 if abs(oa_[0]) < abs(oa_[1]) else -1.0
                ea_ = self.stats.setdefault("near_wall_edge_at", [])     # where the on-edge copings are (review)
                if len(ea_) < 300:
                    ea_.append(int(self.st[min(int(ia_[0]), len(self.st) - 1)]))
                lap_sg = 1.0 if float(t_[jm, 0] * surface.te[ia_[0]] + t_[jm, 1] * surface.tn[ia_[0]]) >= 0 else -1.0
            except (AttributeError, IndexError):
                road_sg = lap_sg = 0.0                  # unknown: both faces and both ends
            self._edge_stones(m, si, dd, zz, un, h, hw - inset, rr, mo, v2["edge_coping"], P, paint=wt_ is not None,
                              road_sg=road_sg, lap_sg=lap_sg)
        self.stats["near_wall_m"] = self.stats.get("near_wall_m", 0) + int(si[-1])
        if vil is not None:
            self.stats["near_wall_village_m"] = self.stats.get("near_wall_village_m", 0) + int(si[-1])
        self.stats.setdefault("near_wall_coping_m", {})
        self.stats["near_wall_coping_m"][cope] = self.stats["near_wall_coping_m"].get(cope, 0) + int(si[-1])

    def _edge_stones(self, m, si, dd, zz, un, h, half_top, rr, mo, ec, P, paint=False, road_sg=0.0, lap_sg=0.0):
        """The on-edge coping (near detail v2): a row of flat stones stood on edge across the wall top, each its own
        thickness, height and lean, with dark gaps between (the classic Manx coping; 2023 onboard Crosby 7,500 R).
        Each stone: its road face, its top and the end the oncoming rider sees (6 triangles). ESTIMATED: sizes from the frame
        (stones 8-22 cm thick, standing 14-30 cm), share_green of them mossy."""
        L = float(si[-1])
        so = (ec.get("seen_only") or {}) if isinstance(ec.get("seen_only"), dict) else {}
        so = so if so.get("enabled", False) else None
        crenel = False
        if so is not None:
            # seen only (review-v0.32.0 finding 3): thin slates tight together, their tops ragged within top_jitter_m
            # ("cock and hen"), or, where the note says crenellated or castellated, short blocks with gaps (SEEN 2023
            # 164.2 s Crosby 7,538 R and 1254.8 s 60,115 R: square blocks about a hand high, a block's width apart)
            crenel = bool(CRENEL_NOTE.search(getattr(self, "_edge_note", None) or "")) or self._edge_seen_at(so, "crenel")
            src = so.get("crenel", {}) if crenel else so
            t_lo, t_hi = (float(x) for x in src.get("thick_m", (0.04, 0.08)))
            h_lo, h_hi = (float(x) for x in src.get("stand_m", (0.10, 0.18)))
            gap = float(src.get("gap_m", 0.01))
            jit = float(so.get("top_jitter_m", 0.03))
            green = 0.0
            moss_t = tuple(float(x) for x in so.get("moss_tint", (0.93, 0.97, 0.90)))
            moss_k = verdure.wander(np.linspace(0, L, max(2, int(L) + 1)), rr, 2.5, 1.0) if mo is not None else None
            moss_share = float(so.get("moss_share", 0.3))
        else:
            t_lo, t_hi = (float(x) for x in ec.get("thick_m", (0.08, 0.22)))
            h_lo, h_hi = (float(x) for x in ec.get("stand_m", (0.14, 0.30)))
            gap = float(ec.get("gap_m", 0.03))
            green = float(ec.get("share_green", 0.15)) if mo is not None else 0.0
        top_t = tuple(float(x) for x in ((mo or {}).get("top_tint") or (0.82, 0.92, 0.72)))
        up = up_vec()
        a = 0.03
        n = 0
        ip = lambda x, arr: float(np.interp(x, si, arr))        # noqa: E731
        h_run = None
        while a < L - 0.05:
            tk = float(rr.uniform(t_lo, t_hi))
            b = min(a + tk, L - 0.03)
            if b - a < (0.04 if so is None else 0.02):
                break
            hs = float(rr.uniform(h_lo, h_hi))
            if so is not None and not crenel:
                # a course of slates of one height, each within top_jitter_m of it (a ragged line, not merlons)
                h_run = hs if h_run is None else float(np.clip(h_run + rr.uniform(-0.01, 0.01), h_lo, h_hi))
                hs = h_run + float(rr.uniform(-jit, jit) / 2)
            lean = float(rr.uniform(-0.03, 0.03)) if so is None else float(rr.uniform(-0.015, 0.015))
            g = float(rr.uniform(0.78, 1.0)) if so is None else float(rr.uniform(0.86, 1.0))
            tint = (g * top_t[0], g * top_t[1], g * top_t[2]) if rr.random() < green else (g, g, g)
            top_tint = tint
            if so is not None and moss_k is not None:
                # moss and lichen as a faint tint on the stone tops only, in patches along the run (not whole green stones)
                f_ = float(np.clip((np.interp(a, np.linspace(0, L, len(moss_k)), moss_k) + 1.0) / 2.0 - (1.0 - moss_share), 0, 1))
                f_ = min(f_ / max(moss_share, 1e-3), 1.0)
                top_tint = tuple(g * (1.0 + (c_ - 1.0) * f_) for c_ in moss_t)
            if paint:                                   # a painted wall: the stones in its paint (the _Tinted mesh)
                tint = top_tint = None
            pa = np.array([ip(a, dd[:, 0]), ip(a, dd[:, 1])])
            pb = np.array([ip(b, dd[:, 0]), ip(b, dd[:, 1])])
            ua = np.array([ip(a, un[:, 0]), ip(a, un[:, 1])])
            ua /= max(np.linalg.norm(ua), 1e-9)
            ht = min(ip(a, half_top), ip(b, half_top)) * 0.95
            za, zb_ = ip(a, zz) + ip(a, h) - 0.02, ip(b, zz) + ip(b, h) - 0.02
            tv = (pb - pa) / max(np.linalg.norm(pb - pa), 1e-9)
            q = lambda p_, sg, z_, top=False: P(*(p_ + ua * sg * ht + (tv * lean if top else 0.0)), z_)     # noqa: E731
            A0, A1 = q(pa, 1, za), q(pa, -1, za)
            B0, B1 = q(pb, 1, zb_), q(pb, -1, zb_)
            At0, At1 = q(pa, 1, za + hs, True), q(pa, -1, za + hs * float(rr.uniform(0.85, 1.0)), True)
            Bt0, Bt1 = q(pb, 1, zb_ + hs * float(rr.uniform(0.9, 1.05)), True), q(pb, -1, zb_ + hs, True)
            nn = np.array([ua[0], ua[1], 0.0])
            tt = np.array([tv[0], tv[1], 0.0])
            if road_sg >= 0:
                m.face([A0, B0, Bt0, At0], nn, tint=tint)
            if road_sg <= 0:
                m.face([B1, A1, At1, Bt1], -nn, tint=tint)
            m.face([At0, Bt0, Bt1, At1], up, tint=top_tint)
            if lap_sg >= 0:                             # the end the oncoming rider sees
                m.face([A1, A0, At0, At1], -tt, tint=tint)
            if lap_sg <= 0:
                m.face([B0, B1, Bt1, Bt0], tt, tint=tint)
            n += 1
            a = b + gap * float(rr.uniform(0.5, 1.5))
        if so is not None:
            self.stats["near_wall_edge_crenel_m" if crenel else "near_wall_edge_tight_m"] = \
                self.stats.get("near_wall_edge_crenel_m" if crenel else "near_wall_edge_tight_m", 0) + int(L)
        self.stats["near_wall_edge_stones"] = self.stats.get("near_wall_edge_stones", 0) + n

    def _tufts(self, lay, surface, P):
        """Verge grass tufts (item 3c): small two-card clumps of the shrub atlas's long grass (veg_shrubs, no new
        texture), kind Tufts (Full detail only, drawn to performance.draw_m Tufts: 100 m, no shadow). In the band
        band_m past the road edge, per_m a metre a side on average, in groups; and at the road-facing foot of stone
        walls every wall_feet_every_m, half of them. Not on pavement, junction mouths, side roads, the pit strip or the
        open Mountain above scenery.moor_bank_above_m (MoorCover dresses it). SEEN: long grass along the verges and wall
        feet (2023 film 358 s Cronk y Voddy, 114 s Union Mills). ESTIMATED: density, sizes. Pixel cost: alpha cards at
        the camera's feet; keep them short and sparse (capability audit, risks)."""
        tc = {"enabled": True, "per_m": 0.8, "height_m": [0.15, 0.35], "band_m": [0.3, 1.5], "wall_feet_every_m": 1.5,
              **((self.c.get("near_detail") or {}).get("tufts") or {})}
        if not tc["enabled"]:
            return
        rr = rng_for(("tufts", round(float(self.pe[0]), 1), round(float(self.pn[0]), 1)))
        h0, h1 = (float(x) for x in tc["height_m"])
        b0, b1 = (float(x) for x in tc["band_m"])
        moor_z = float(self.c.get("moor_bank_above_m", 230))
        self.junctions()
        n_st = len(self.st)
        step = np.r_[np.diff(self.st), 0.0]
        pts, outs, keys = [], [], []          # keys (T-065): each tuft's own key for its cards
        stable = self.stable_woods()
        for col, sg in ((0, 1.0), (1, -1.0)):
            ok = ~self.pav[:, col] & ~self.junc[:, col] & ~self.mouth[:, col]
            if stable:
                # T-065: each station and side its own numbers, by its row number (row_keys: the group size, the count,
                # and each tuft's offset and place along), so a change elsewhere moves none of these
                rk_ = self.row_keys().astype(float) / 10.0     # place_uniform holds its inputs to 0.1: the row number exactly
                U = place_uniform(("tufts_row", col), rk_, np.zeros(len(rk_)), 2)
                grp = np.array([0.0, 0.6, 1.0, 1.8])[np.minimum(np.searchsorted([0.25, 0.5, 0.8], U[:, 0], side="right"), 3)]
                lam = float(tc["per_m"]) * np.maximum(step, 0.0) * grp
                cnt = _poisson_from_u(lam, U[:, 1])
                idx = np.nonzero((cnt > 0) & ok)[0]
                Ut = place_uniform(("tufts_at", col), rk_[idx], np.zeros(len(idx)), 2 * int(cnt[idx].max())) if len(idx) else None
                for r_, i in enumerate(idx):
                    for j_ in range(int(cnt[i])):
                        u = b0 + (b1 - b0) * Ut[r_, 2 * j_]
                        a = max(step[i], 0.1) * Ut[r_, 2 * j_ + 1]
                        o = sg * (self.half[i] + u)
                        pts.append((self.pe[i] + self.le[i] * o + self.te[i] * a, self.pn[i] + self.ln[i] * o + self.tn[i] * a))
                        outs.append((-sg * self.le[i], -sg * self.ln[i]))
                        keys.append(("tuft", int(self.row_keys()[i]), col, j_))
                continue
            lam = float(tc["per_m"]) * np.maximum(step, 0.0) * rr.choice([0.0, 0.6, 1.0, 1.8], n_st, p=[0.25, 0.25, 0.3, 0.2])
            cnt = rr.poisson(lam)
            for i in np.nonzero((cnt > 0) & ok)[0]:
                for _ in range(int(cnt[i])):
                    u = rr.uniform(b0, b1)
                    a = rr.uniform(0, max(step[i], 0.1))
                    o = sg * (self.half[i] + u)
                    x = self.pe[i] + self.le[i] * o + self.te[i] * a
                    y = self.pn[i] + self.ln[i] * o + self.tn[i] * a
                    pts.append((x, y))
                    outs.append((-sg * self.le[i], -sg * self.ln[i]))
                    keys.append(None)
        every = float(tc["wall_feet_every_m"])
        for d, h, w, mat, kind, base in list(self.__dict__.get("edge_log", [])):
            if not str(mat).startswith(("stone_wall", "wall")) or float(base) > 0.3 or len(d) < 2 or every <= 0:
                continue
            d = np.asarray(d, float)
            s0 = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
            if s0[-1] < 2.0:
                continue
            wk_ = tuple(int(round(float(v) * 10)) for v in (d[0, 0], d[0, 1], d[-1, 0], d[-1, 1]))
            if stable:                                     # T-065: each wall its own numbers, by its two ends
                rr = rng_for(("tufts_feet", *wk_))
            si = np.arange(rr.uniform(0, every), s0[-1], every)
            si = si[rr.random(len(si)) < 0.5]
            if not len(si):
                continue
            q = np.c_[np.interp(si, s0, d[:, 0]), np.interp(si, s0, d[:, 1])]
            t = np.gradient(d, axis=0)
            t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
            nr = np.c_[-np.interp(si, s0, t[:, 1]), np.interp(si, s0, t[:, 0])]
            i_, o_, _ = surface.station_offset(q[:, 0], q[:, 1])
            toward = -np.sign(o_)[:, None] * np.c_[self.le[i_], self.ln[i_]]          # unit, toward the road
            side = np.sign((nr * toward).sum(1))[:, None]
            f = q + nr * side * (float(w) / 2 + rr.uniform(0.04, 0.2, len(q)))[:, None]
            for k in range(len(f)):
                pts.append((float(f[k, 0]), float(f[k, 1])))
                outs.append((float(toward[k, 0]), float(toward[k, 1])))
                keys.append(("tuft_feet", *wk_, k))
        if not pts:
            return
        pts = np.asarray(pts)
        outs = np.asarray(outs)
        i_, o_, _ = surface.station_offset(pts[:, 0], pts[:, 1])
        past = np.abs(o_) - self.half[i_]
        z = surface(pts[:, 0], pts[:, 1])
        keep = (past >= b0 - 0.05) & (z < moor_z) & ~self.on_tarmac(surface, pts[:, 0], pts[:, 1]) & \
            ~self.on_side_road(pts[:, 0], pts[:, 1]) & ~self.in_pit_strip(surface, pts)
        keep &= ~self.pav[i_, np.where(o_ > 0, 0, 1)]
        n = 0
        keys = [k_ for k_, q_ in zip(keys, keep) if q_]
        for (x, y), zz, (ox, oy), key_ in zip(pts[keep], z[keep], outs[keep], keys):
            m = lay.mesh("Tufts", "veg_shrubs", x, y)
            if stable:                                     # T-065: each tuft drawn by its own key (row and side, or wall)
                rr = rng_for(key_)
            bank_clump(m, P, rr, "grass", x, y, float(zz), rr.uniform(h0, h1), rr.uniform(0.18, 0.32), np.array([ox, oy]))
            n += 1
        self.stats["tufts"] = n

    def _lod_fill(self, lay):
        """Two-level instances (item 3): each LOD1 is the plain shape its generator drew plus every LOD0 face that is
        not near detail (other walls and hedges in the same object, drawn once by generators without a near shape), so
        nothing goes missing at the switch. A LOD1 that comes out no lighter than its LOD0 is dropped (LOD0 then draws
        to the full distance, as before)."""
        p1 = getattr(lay, "parts_lod1", {})
        st = {"objects": 0, "copied_faces": 0, "dropped": 0}
        for key, m0 in lay.parts.items():
            if not m0.near_f and key not in p1:
                continue
            m1 = p1.setdefault(key, Mesh())
            near = set(m0.near_f)
            for fi, face in enumerate(m0.f):
                if fi in near:
                    continue
                k = len(m1.v)
                for q, i in enumerate(face):
                    m1.v.append(m0.v[i])
                    m1.vt.append(m0.vt[i])
                    m1.vc.append(m0.vc[i])
                    if i in m0.vn_given:
                        m1.vn_given[k + q] = m0.vn_given[i]
                m1.f.append(list(range(k, k + len(face))))
                m1.tris += len(face) - 2
                st["copied_faces"] += 1
            m1.tinted |= m0.tinted
            if m1.tris >= m0.tris:
                p1[key] = Mesh()
                st["dropped"] += 1
            else:
                st["objects"] += 1
        self.stats["lod_fill"] = st

    # ------------------------------------------------------------------ contact darkening (item 4)
    @staticmethod
    def _foot_group(mat, kind, w, base):
        """What a logged edge counts as for contact darkening, or None for none (wire, tape, open panels, a hedge
        standing on its bank: the bank is logged itself)."""
        mat = str(mat)
        if mat in ("fence_wire", "fence_heras", "tape", "railings") or (w < 0.07 and mat != "metal"):
            return None
        if mat == "hedge":
            return "hedge" if base < 0.3 else None
        if mat in ("bank", "bank_rock", "moor_bank", "rock"):
            return "bank"
        if kind == "RaceDay" or mat == "metal" or mat.startswith(("air_fence", "af_ad_", "board_", "ad_", "banner", "barrier",
                                                                 "straw", "padded", "bale")):
            return "barrier"
        return "wall"

    def _contact_feet(self, out):
        """build/<section>/contact_feet.npz (docs/performance.md "Contact darkening"): a point every 0.5 m along the
        foot of each face of every wall, hedge, bank and barrier drawn (both faces, w/2 out from the logged centre line),
        the toe of every cut slope, and the footprint of every building. World easting/northing. build_track darkens the
        ground's vertex colour near them (load_contact)."""
        ao = self.c.get("contact_ao") or {}
        if ao.get("enabled") is False:
            return
        P_, K_, H_ = [], [], []

        def add(pts, grp, h, offs=(0.0,)):
            pts = np.asarray(pts, float).reshape(-1, 2)
            if len(pts) < 2:
                return
            s0 = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
            if s0[-1] < 0.3:
                return
            si = np.linspace(0, s0[-1], max(2, int(np.ceil(s0[-1] / 0.5)) + 1))
            q = np.c_[np.interp(si, s0, pts[:, 0]), np.interp(si, s0, pts[:, 1])]
            t = np.gradient(q, axis=0)
            t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
            nrm = np.c_[-t[:, 1], t[:, 0]]
            for o in offs:
                P_.append(q + nrm * o)
                K_.append(np.full(len(q), grp, dtype=object))
                H_.append(np.full(len(q), float(h)))
        n_slope = int(self.__dict__.get("_slope_crests", 0))
        crest_ids = self.__dict__.get("_slope_crest_ids", set())
        logs = list(self.__dict__.get("edge_log", []))
        for d, h, w, mat, kind, base in logs:
            grp = self._foot_group(mat, kind, float(w), float(base))
            if grp is None:
                continue
            if id(d) in crest_ids:
                continue                  # a cut slope's crest: its toe is added below
            add(d, grp, h, (w / 2, -w / 2) if w >= 0.2 else (0.0,))
        tl_ = self._toe_light()
        moor_ids_ = self.__dict__.get("_slope_feet_moor", set())
        for toe in self.__dict__.get("_slope_feet", []):
            if tl_ and not tl_.get("ground", False) and id(toe) in moor_ids_:
                continue                  # mountain_toe: no ground darkening at a moor cut slope's open toe
            add(toe, "bank", 1.5)
        for ring in self.__dict__.get("_bld_feet", []):
            add(ring, "building", 5.0)
        if not P_:
            return
        p = np.concatenate(P_)
        k = np.concatenate(K_).astype(str)
        hh = np.concatenate(H_)
        np.savez_compressed(Path(out) / "contact_feet.npz", p=p, kind=k, h=hh)
        self.stats["contact_feet"] = {str(g): int((k == g).sum()) for g in sorted(set(k.tolist()))}
        self.stats["contact_feet"]["cut_slopes"] = n_slope

    def _toe_light(self):
        """scenery.mountain_toe (15 Dec, mountain scars pass; docs/scenery.md "Mountain cut-bank scars and the toe"): the
        settings when on, else None (off = contact darkening of the Mountain's cut-bank faces and the ground at their toe
        as 0.32.0)."""
        t_ = self.c.get("mountain_toe")
        if isinstance(t_, bool):
            t_ = {"enabled": t_}
        t_ = {"enabled": False, **(t_ or {})}
        return t_ if t_["enabled"] else None

    def _contact_objects(self, lay, surface, origin):
        """The objects' own feet (item 4, object side): vertex colour of walls, banks, hedges, barriers and houses darkened
        toward the ground (vcol.contact_factor), with rings of vertices cut in at scenery.contact_ao.objects rings (LOD0
        only; LOD1 is darkened on its own vertices). Printed boards, windows and cards are left alone."""
        ao = self.c.get("contact_ao") or {}
        oc = {"enabled": True, **(ao.get("objects") or {})}
        if ao.get("enabled") is False or not oc["enabled"]:
            return
        kinds = oc.get("kinds") or {"Walls": [0.65, 1.0, [0.4, 1.0]], "Hedges": [0.6, 1.0, [0.4, 1.0]],
                                    "RaceDay": [0.75, 0.8, []], "Buildings": [0.75, 1.2, [0.5]], "BldBack": [0.75, 1.2, []]}
        skip = ("ad_", "af_ad_", "board_", "fence_wire", "fence_heras", "bld_window", "hedge_edge", "veg_", "glass", "tape", "crowd", "marshal_wave", "metal")
        # materials the game draws on an IBL shader with VERTEXCOLOR off ignore what is written here (review-v16v 5: the
        # race kit, fences and doors moved to IBL in v16v and lost their darkening, and the rings still cost triangles).
        # Read from config/materials.yaml pbr.scenery through the same code that writes the JSONs, so the two cannot
        # drift: a material switched to VERTEXCOLOR on (or back to legacy) is darkened again by itself.
        no_vc = set()
        if oc.get("skip_without_vertex_colour", True):
            import textures
            no_vc = textures.vertex_colour_ignored()
        lw_ = oc.get("low_wall") or {}
        lw_ = lw_ if lw_.get("enabled", False) else None
        lw_kinds = tuple(lw_.get("kinds", ["Walls"])) if lw_ else ()
        lw_mats = tuple(lw_.get("materials", ["stone_wall", "wall_"])) if lw_ else ()
        e0, n0, z0 = origin
        st = {"objects": 0, "vertices_darkened": 0, "tris_added": 0, "skipped_no_vertex_colour": 0}
        for parts, lod1 in ((lay.parts, False), (getattr(lay, "parts_lod1", {}), True)):
            for (name, mat), m in parts.items():
                kd = name.split("_")[0]
                if kd not in kinds or not m.v or str(mat).startswith(skip):
                    continue
                if str(mat) in no_vc:
                    st["skipped_no_vertex_colour"] += 1
                    continue
                foot, fade, rings = kinds[kd][0], kinds[kd][1], list(kinds[kd][2]) if len(kinds[kd]) > 2 else []
                tl_ = self._toe_light()
                if tl_ and str(mat) in tuple(tl_.get("materials", ["moor_bank"])) + tuple(self._scar_materials()):
                    # mountain_toe: an open grass slope meeting the verge at a wide angle, not a wall foot (2023 onboard
                    # 44,400-44,600 L, 46,600 L: the toe as light as the face, often a fresh green band)
                    foot, fade, rings = float(tl_.get("face_foot", 0.92)), float(tl_.get("face_fade_m", 0.5)), []
                V = np.asarray(m.v, float)
                hz = V[:, 2] + z0 - surface(V[:, 0] + e0, V[:, 1] + n0)
                if not (hz < fade).any():
                    continue
                if rings and not lod1:
                    t0 = m.tris
                    # a ring adds about 2 triangles per face it cuts: never past the GMT limit (20,000; keep 19,000)
                    cross = sum(1 for f_ in m.f if any(hz[f_].min() < r_ - 0.03 and hz[f_].max() > r_ + 0.03 for r_ in rings))
                    if t0 + 2 * len(rings) * cross > 19000:
                        rings = []
                        st["ring_skipped"] = st.get("ring_skipped", 0) + 1
                if rings and not lod1:
                    hz = vcol.split_faces(m, hz, [r for r in rings if r < fade + 1e-6])
                    st["tris_added"] += m.tris - t0
                f = vcol.contact_factor(hz, float(foot), float(fade))
                if lw_ and kd in lw_kinds and str(mat).startswith(lw_mats):
                    # a low wall keeps its tone (review-v16v 7, Braddan 2,560 m, 2023 film 74 s: a 1 m wall darkened to
                    # near black): the darkening reaches only the lower `share` of the wall's own height where it is
                    # under `below_m`. The wall's height at each vertex = the highest vertex of the object within its
                    # 0.75 m grid cell (the top stands over the foot). ESTIMATED share.
                    V2 = np.asarray(m.v, float)[:, :2] if len(m.v) == len(hz) else None
                    if V2 is not None:
                        cell_ = np.floor(V2 / 0.75).astype(np.int64)
                        _, inv_ = np.unique(cell_, axis=0, return_inverse=True)
                        inv_ = inv_.ravel()
                        top_ = np.full(inv_.max() + 1, -1e9)
                        np.maximum.at(top_, inv_, hz)
                        wh_ = top_[inv_]
                        low_ = wh_ < float(lw_.get("below_m", 1.2))
                        if low_.any():
                            fade_v = np.maximum(float(lw_.get("share", 0.4)) * wh_, 0.15)
                            t_ = np.clip((hz - 0.1) / np.maximum(fade_v - 0.1, 1e-6), 0.0, 1.0)
                            f_low = float(foot) + (1.0 - float(foot)) * t_ * t_ * (3 - 2 * t_)
                            f = np.where(low_, np.maximum(f, f_low), f)
                            st["low_wall_vertices"] = st.get("low_wall_vertices", 0) + int(low_.sum())
                m.vc = [tuple(c * f_ for c in c3) for c3, f_ in zip(m.vc, f)]
                m.tinted = True
                st["objects"] += 1
                st["vertices_darkened"] += int((f < 0.99).sum())
        self.stats["contact_objects"] = st

    # ------------------------------------------------------------------ builders
    def _load_flavours(self):
        """Per station: the stretch of course in config/scenery_style.yaml it belongs to."""
        path = self.root / "config/scenery_style.yaml"
        import yaml
        self._flav = [{}]
        self._flav_idx = np.zeros(len(self.st), int)
        if not path.exists():
            return
        secs = (yaml.safe_load(path.read_text()) or {}).get("sections", [])
        s_map = getattr(self, "s_map", None)
        s_map = self.st if s_map is None else s_map
        to_new = getattr(self, "to_new", None)
        for k, sec in enumerate(secs, start=1):
            a, b = float(sec["from"]), float(sec["to"])
            if to_new is not None:
                a, b = float(to_new(np.array([a]))[0]), float(to_new(np.array([b]))[0])
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            self._flav.append(sec)
            self._flav_idx[(s_map >= a) & (s_map < b)] = len(self._flav) - 1

    def stable_woods(self):
        """T-065 (scenery.stable_woods.enabled): every random decision about a plant takes its numbers from a generator
        seeded by its place (_prng), never from the shared stream self.rng in call order."""
        return bool((self.c.get("stable_woods") or {}).get("enabled", False))

    def _prng(self, kind, x, y, *extra):
        """The random generator for one plant decision (T-065, stable woods): seeded by a stable hash (styles.rng_for,
        sha1) of the kind of decision and the place rounded to 0.1 m (plus any extra key: a side, a band), so a change
        anywhere else in the lap, or in the order things are drawn, never changes it. With stable_woods off: the
        scenery's shared stream self.rng, in call order, as up to 0.39.1."""
        if not self.stable_woods():
            return self.rng
        return rng_for((kind, int(round(float(x) * 10.0)), int(round(float(y) * 10.0)), *extra))

    def row_keys(self):
        """T-065: each station row's number along the lap (station / row spacing, so 0, 1, 2 ... in the lap). The plants
        drawn per station and side (verge tufts, roadside gorse and heather, woodland understorey) take their numbers by
        it. Steadier than the row's place: a road change elsewhere that alters the lap's length moves every station
        point a little (the rows are respaced), which would re-draw these plants lap-wide; by row number they keep their
        numbers and only slide with their row."""
        if getattr(self, "_row_k", None) is None or len(self._row_k) != len(self.st):
            stp = float(np.median(np.diff(self.st))) if len(self.st) > 1 else 1.0
            self._row_k = np.round(np.asarray(self.st, float) / stp).astype(np.int64)
        return self._row_k

    def flavour(self, i):
        if not hasattr(self, "_flav"):
            self._load_flavours()
        return self._flav[self._flav_idx[min(max(i, 0), len(self._flav_idx) - 1)]]

    def _leaf_types(self, e, n):
        """Leaf type mapped on the wood or tree under each point (OpenStreetMap leaf_type), else None."""
        polys, vals = [], []
        for r, g in self.land:
            st_ = r.get("source_tags") or {}
            st_ = dict(st_.items() if isinstance(st_, dict) else st_)
            if st_.get("leaf_type") and g.geom_type in ("Polygon", "MultiPolygon"):
                polys.append(g)
                vals.append(st_["leaf_type"])
        out = [None] * len(e)
        if not polys or not len(e):
            return out
        tree = shapely.STRtree(polys)
        pi, gi = tree.query(shapely.points(e, n), predicate="within")
        for p_, g_ in zip(pi, gi):
            out[p_] = vals[g_]
        return out

    def _shrubs(self, lay, surface, P):
        """Gorse on the roadside banks and heather / bracken clumps on open moor, where
        config/scenery_style.yaml says so, plus gorse scattered in mapped scrub and heath near the road."""
        rng = np.random.default_rng(7)
        stable = self.stable_woods()       # T-065: each station and side, and each scrub point, its own numbers by place
        step = float(np.median(np.diff(self.st)))
        n = 0
        every = max(1, int(round(6.0 / step)))
        for i in range(0, len(self.st) - 1, every):
            fl = self.flavour(i)
            pg, ph = fl.get("gorse_banks", 0.0), fl.get("heather", 0.0)
            if not (pg or ph) or self.pit_rows[i]:
                continue
            for col, side in ((0, 1.0), (1, -1.0)):
                if self.mouth[i, col] or self.pav[i, col]:
                    continue
                if stable:
                    rng = rng_for(("shrubs_bank", int(self.row_keys()[i]), col))
                if rng.random() < pg:
                    o = self.half[i] + rng.uniform(1.2, 3.5)
                    x, y = self.pe[i] + side * self.le[i] * o, self.pn[i] + side * self.ln[i] * o
                    look = "gorse_flower" if rng.random() < 0.10 else "gorse"   # race fortnight (early June): common gorse mostly over, western gorse not yet
                    zs_ = getattr(self, "_neat_zone", None)
                    if zs_ is not None and zs_.contains(Point(x, y)):
                        # T-049 neat bank (top "N"): no gorse on it; drawn into a throwaway, so the numbers run on
                        self._clump(_NeatLayer(lay, every_shrub=True), x, y, float(surface(x, y)[0]), P, rng.uniform(0.8, 1.6),
                                    rng.uniform(0.7, 1.3), look)
                        self.stats["neat_bank_gorse_left_out"] = self.stats.get("neat_bank_gorse_left_out", 0) + 1
                    else:
                        self._clump(lay, x, y, float(surface(x, y)[0]), P, rng.uniform(0.8, 1.6), rng.uniform(0.7, 1.3), look)
                    n += 1
                if rng.random() < ph:
                    o = self.half[i] + rng.uniform(2.5, 25.0)
                    x, y = self.pe[i] + side * self.le[i] * o, self.pn[i] + side * self.ln[i] * o
                    look = "heather" if rng.random() < 0.6 else "bracken"
                    self._clump(lay, x, y, float(surface(x, y)[0]), P, rng.uniform(0.3, 0.6), rng.uniform(0.5, 1.0), look)
                    n += 1
        # mapped scrub and heath within 40 m of the road
        near = self.line.buffer(float(self.half.max()) + 30.0)
        m_ = 0
        scrub = [g for r, g in self.land if (r.get("class") in ("scrub", "heath")) and g.geom_type in ("Polygon", "MultiPolygon")]
        for u in ([unary_union(scrub)] if scrub else []):     # OpenStreetMap scrub / heath only (ESA shrub is too coarse)
            if m_ >= 12000:
                break
            u = u.intersection(near)
            if u.is_empty:
                continue
            x0, y0, x1, y1 = u.bounds
            sp = 11.0
            if stable:
                # a grid fixed to the map (multiples of 11 m), each point shifted by its own place
                x0, y0 = math.floor(x0 / sp) * sp, math.floor(y0 / sp) * sp
                gx, gy = np.meshgrid(np.arange(x0, x1, sp), np.arange(y0, y1, sp))
                gx, gy = gx.ravel(), gy.ravel()
                jg = (place_uniform("scrub_grid", gx, gy, 2) - 0.5) * sp
                gx, gy = gx + jg[:, 0], gy + jg[:, 1]
            else:
                gx, gy = np.meshgrid(np.arange(x0, x1, sp), np.arange(y0, y1, sp))
                gx = gx.ravel() + rng.uniform(-sp / 2, sp / 2, gx.size)
                gy = gy.ravel() + rng.uniform(-sp / 2, sp / 2, gy.size)
            inside = shapely.contains_xy(u, gx, gy)
            gx, gy = gx[inside], gy[inside]
            ok = edge_dist(surface, self.half, np.c_[gx, gy]) > 1.5 if len(gx) else np.zeros(0, bool)
            for x, y in zip(gx[ok][:8000], gy[ok][:8000]):
                if stable:
                    rng = rng_for(("scrub_clump", int(round(float(x) * 10)), int(round(float(y) * 10))))
                self._clump(lay, x, y, float(surface(x, y)[0]), P, rng.uniform(0.8, 1.7), rng.uniform(0.8, 1.5),
                            "gorse_flower" if rng.random() < 0.10 else "gorse")
                m_ += 1
        self.stats["shrub_clumps_roadside"] = n
        self.stats["shrub_clumps_mapped_scrub"] = m_

    def _moor_cover(self, lay, surface, P):
        """Heather and moor-grass on the open Mountain beside the road (12 Dec, look pass). The films show the ground
        from the verge outward standing in rough tussocks and low heather (2023 onboard s_43000, s_46000, s_50000,
        s_53400); ours was a flat textured sheet with a clump every 20-40 m. Low cut-out clumps (the veg_shrubs
        atlas: heather, grass, bracken) are scattered in bands by distance from the road edge (scenery.moor_cover
        bands: [from m, to m, square metres of ground per clump]), thick near the road and thinning out. What stands
        where follows the moor's colour drifts (pipeline/vcol.py moor_mix): heather in the dark drifts, rushes and
        young bracken in the green flushes, straw-coloured tussocks between. Only on the Mountain's own stretch
        (cut_slope_banks in config/scenery_style.yaml), above scenery.moor_bank_above_m, on unmapped ground or
        mapped heath: not on fields, tarmac, side roads, car parks or the banks' own faces.
        Its own kind, MoorCover: never solid, drawn to performance.draw_m.MoorCover (200 m), one object per chunk.
        SEEN: that the moor is tussock and heather to the road's edge, and their colours. ESTIMATED: every clump."""
        cc = {"bands": [[2.2, 8.0, 5.0], [8.0, 20.0, 14.0], [20.0, 38.0, 40.0]], "draw": True, **(self.c.get("moor_cover") or {})}
        self._moor_patches(lay, surface, P, cc.get("patches") or [])
        st_ = vcol.moor_settings().get("scrub")
        if not cc["draw"] or not self.c.get("moor_look", True) or not st_:
            return
        if (cc.get("v2") or {}).get("enabled"):
            return self._moor_cover_v2(lay, surface, P, cc, st_)
        rng = rng_for(("moor_cover",))
        step = float(np.median(np.diff(self.st)))
        nst = len(self.st)
        on = np.array([bool(self.flavour(i).get("cut_slope_banks")) for i in range(0, nst, 25)])
        on = np.repeat(on, 25)[:nst] & ~self.pit_rows
        if not on.any():
            return
        above = float(self.c.get("moor_bank_above_m", 230.0))
        crests = [np.asarray(e_[0]) for e_ in self.__dict__.get("edge_log", []) if e_[3] in ("bank", "stone_wall", "wall")]
        ctree = cKDTree(np.concatenate(crests)) if crests else None
        bpoly = unary_union([g.buffer(2.0) for _, g in self.buildings]) if self.buildings else None
        count = {"heather": 0, "grass": 0, "bracken": 0}
        for col, sg in ((0, 1.0), (1, -1.0)):
            for a_, b_, m2 in cc["bands"]:
                n = int(rng.poisson(on.sum() * step * (b_ - a_) / m2))
                rows_on = np.flatnonzero(on[:-1])
                # 0.19.0: a short section whose moor starts at its last row (Gooseneck 40.6-41.0 km) has none to
                # draw from; rng.choice on an empty array raised there
                if not len(rows_on):
                    continue
                i = rng.choice(rows_on, n)
                fr = rng.uniform(0, 1, n)
                o = self.half[i] + rng.uniform(a_, b_, n)
                x = self.pe[i] + (self.pe[i + 1] - self.pe[i]) * fr + sg * self.le[i] * o
                y = self.pn[i] + (self.pn[i + 1] - self.pn[i]) * fr + sg * self.ln[i] * o
                ok = ~(self.mouth[i, col] | self.pav[i, col])
                j, oo, _ = surface.station_offset(x, y)                  # inside a bend the point may be nearer another row
                ok &= (np.abs(oo) - self.half[j] > a_ - 0.5) & on[j]
                z = surface(x, y)
                ok &= z > above
                ok &= ~self.on_tarmac(surface, x, y, 1.5) & ~self.on_side_road(x, y, 1.5)
                cls = self.classify(x, y, "open").astype(str)
                ok &= np.isin(cls, ("open", "grass_terrain", "grass_verge", "scrub")) | ((cls == "field") & ~self.in_pasture(x, y))
                if ctree is not None:
                    ok &= ctree.query(np.c_[x, y])[0] > 3.0
                if bpoly is not None:
                    ok &= ~shapely.contains_xy(bpoly, x, y)
                x, y, z = x[ok], y[ok], z[ok]
                wh, wf = vcol.moor_mix(np.c_[x, y] - np.array(self._origin_en), st_)
                near = a_ < 8.0
                for q in range(len(x)):
                    u = rng.random()
                    if u < wh[q] * 0.9:
                        look, h_, r_, tint = "heather", rng.uniform(0.22, 0.5), rng.uniform(0.5, 1.1), (0.80, 0.74, 0.72)
                    elif u < wh[q] * 0.9 + wf[q] * 0.9:
                        look = "bracken" if rng.random() < 0.35 else "grass"
                        h_, r_, tint = rng.uniform(0.35, 0.7), rng.uniform(0.4, 0.8), None
                    else:
                        if rng.random() > (0.75 if near else 0.5):       # open moor grass: fewer, paler tussocks
                            continue
                        look, h_, r_, tint = "grass", rng.uniform(0.25, 0.55), rng.uniform(0.3, 0.6), (1.0, 0.90, 0.66)
                    shrub_cards(lay.mesh("MoorCover", "veg_shrubs", x[q], y[q]), P, rng, look, x[q], y[q], float(z[q]), h_, r_,
                                cards=3 if near and look == "heather" else 2, tint=tint)
                    count[look] += 1
        self.stats["moor_cover"] = count

    def _slope_growth(self, lay, P, rr, k, sg, s_, fx, fy, zf, ex, ey, rc, zc, sa, cells, sd_, per_m2, bare=None):
        """Growth on a Mountain cut slope's face (Mountain look v2; evaluation-20261213 item 4: "smooth sheets with a few
        cards"; films 42,500 L and 53,500 L: heather, bracken and long grass standing on the bank face). Plants of the moor
        atlas at per_m2 a square metre of face, from the foot to just over the crest, what grows read from the film row's
        notes (gorse, bracken or fern, heather) else the moor mix; kind MoorCover with two levels like the open moor.
        SEEN: the plants named in the notes, that the faces are grown over. ESTIMATED: places, sizes, density."""
        import moorart
        if len(k) < 2:
            return
        face_m = np.sqrt(rc ** 2 + (zc - zf) ** 2) * 1.1                  # metres up the face at each station
        area = float(np.sum(np.diff(sa) * (face_m[:-1] + face_m[1:]) / 2))
        n = int(rr.poisson(area * per_m2))
        if n <= 0:
            return
        at = rr.uniform(0, sa[-1], n)
        i = np.searchsorted(sa, at).clip(1, len(k) - 1) - 1
        f_ = rr.uniform(0.04, 1.08, n)
        x = fx[i] + ex[i] * rc[i] * f_
        y = fy[i] + ey[i] * rc[i] * f_
        z = zf[i] + (zc[i] - zf[i]) * np.minimum(f_, 1.0)
        tint = self._moor_tint(np.c_[x, y], verge=False)
        face_dir = -np.c_[self.te[k[i]], self.tn[k[i]]]
        cnt = 0
        for q in range(n):
            note = (cells.get((sd_, int(s_[i[q]] // 10))) or ("", "", ""))[2].lower()
            # mostly grass on the faces: a low dark heather card standing on a steep face is half buried and read as a
            # black shape in the v2 renders (51,000 L), so heather only where the film note names it, and lit (foot)
            if "gorse" in note:
                pr = {"gorse": 0.35, "tussock": 0.5, "bracken": 0.15}
            elif "bracken" in note or "fern" in note:
                pr = {"bracken": 0.5, "tussock": 0.45, "rush": 0.05}
            elif "heather" in note:
                pr = {"heather": 0.35, "tussock": 0.55, "bracken": 0.1}
            else:
                pr = {"tussock": 0.8, "rush": 0.1, "bracken": 0.1}
            look = str(rr.choice(list(pr), p=list(pr.values())))
            if look == "gorse" and self._moor_fit() and self._moor_gorse_share(float(z[q]), 1.0) <= 0.0:
                look = "heather"                    # film_fit: no gorse on the high moor's banks either
            (h0, h1), (r0, r1) = moorart.SIZES[look]
            h_, r_ = rr.uniform(h0, h1), rr.uniform(r0, r1) * 0.85
            h_, r_ = self._moor_size(look, h_, r_, x[q], y[q])
            kd = self._moor_kind(h_, r_, x[q], y[q])
            if bare is not None and bare[0][i[q]] - 0.02 <= f_[q] <= bare[1][i[q]] + 0.02:
                self.stats["moor_scar_plants_skipped"] = self.stats.get("moor_scar_plants_skipped", 0) + 1
                continue                            # bare earth (mountain_scars): nothing grows in the scar
            m0 = lay.mesh(kd, "veg_moor", x[q], y[q])
            m0.mark_near = True
            m1 = lay.mesh(kd, "veg_moor", x[q], y[q], lod=1)
            moorart.clump(m0, m1, P, rr, look, x[q], y[q], float(z[q]), h_, r_,
                          tint[q], foot=min(0.9, moorart.foot_of(look, 0.62) + 0.15), facing=face_dir[q])
            cnt += 1
        self.stats["cut_slope_growth"] = self.stats.get("cut_slope_growth", 0) + cnt

    def _in_moor_patch(self, surface, xy):
        """True where xy (world e, n) is beside a stretch of scenery.moor_cover.patches marked bank_moor, on its side."""
        pats = [p_ for p_ in ((self.c.get("moor_cover") or {}).get("patches") or []) if p_.get("bank_moor")]
        if not pats:
            return False
        j, o, _ = surface.station_offset(np.array([xy[0]]), np.array([xy[1]]))
        j, o = int(j[0]), float(o[0])
        s_map = self.s_map if getattr(self, "s_map", None) is not None else self.st
        for p_ in pats:
            a_, b_ = float(p_["from_m"]), float(p_["to_m"])
            if getattr(self, "to_new", None) is not None:
                a_, b_ = (float(self.to_new(np.array([v_]))[0]) for v_ in (a_, b_))
            if a_ <= s_map[j] <= b_ and p_.get("side", "B") in ("B", "L" if o > 0 else "R"):
                return True
        return False

    def _moor_patches(self, lay, surface, P, patches):
        """Moor plants on a stretch the films show as rough ground below the Mountain proper (scenery.moor_cover.patches;
        the Gooseneck's inside bank, 13 Dec): veg_moor clumps (pipeline/moorart.py) in the plain atlas colour, between
        from_edge_m and to_edge_m beyond the road edge on `side`, one per m2 square metres, in the hand-set `mix`
        (look: share); optional height_scale / width_scale (low, spread plants), tints per look, foot (card foot shade)
        and tarmac_clear_m (cover to the kerb). Stations are data stations. SEEN where the entry says so; ESTIMATED:
        every clump."""
        import moorart
        if not patches:
            return
        rng = rng_for(("moor_patches",))
        step = float(np.median(np.diff(self.st)))
        s_map = self.s_map if getattr(self, "s_map", None) is not None else self.st
        count = {}
        for p_ in patches:
            if not p_.get("enabled", True):          # an entry switched off is as the build before it
                continue
            a_, b_ = float(p_["from_m"]), float(p_["to_m"])
            if getattr(self, "to_new", None) is not None:
                a_, b_ = (float(self.to_new(np.array([v_]))[0]) for v_ in (a_, b_))
            rows = np.flatnonzero((s_map[:-1] >= a_) & (s_map[:-1] <= b_))
            if not len(rows):
                continue
            looks = list((p_.get("mix") or {"heather": 0.4, "gorse": 0.3, "bracken": 0.3}).items())
            pr = np.array([v_ for _, v_ in looks], float)
            pr /= pr.sum()
            e0, e1 = float(p_.get("from_edge_m", 1.0)), float(p_.get("to_edge_m", 12.0))
            tint = np.asarray(p_.get("tint", [0.92, 0.92, 0.92]), float)
            tints = {k_: np.asarray(v_, float) for k_, v_ in (p_.get("tints") or {}).items()}   # per look (dead bracken)
            hs, ws = float(p_.get("height_scale", 1.0)), float(p_.get("width_scale", 1.0))   # low, spread plants
            foot_ = p_.get("foot")
            clear_m = float(p_.get("tarmac_clear_m", 0.8))      # how near the tarmac a plant may stand
            for col, sg in ((0, 1.0), (1, -1.0)):
                if p_.get("side", "B") not in ("B", "LR"[col]):
                    continue
                n = int(rng.poisson(len(rows) * step * (e1 - e0) / float(p_.get("m2", 2.0))))
                i = rng.choice(rows, n)
                fr = rng.uniform(0, 1, n)
                o = self.half[i] + rng.uniform(e0, e1, n)
                x = self.pe[i] + (self.pe[i + 1] - self.pe[i]) * fr + sg * self.le[i] * o
                y = self.pn[i] + (self.pn[i + 1] - self.pn[i]) * fr + sg * self.ln[i] * o
                j, oo, _ = surface.station_offset(x, y)
                ok = (np.abs(oo) - self.half[j] > e0 - 0.3) & ~self.on_tarmac(surface, x, y, clear_m) & ~self.on_side_road(x, y, 1.0)
                if self.buildings:
                    bpoly = unary_union([g.buffer(1.5) for _, g in self.buildings])
                    ok &= ~shapely.contains_xy(bpoly, x, y)
                x, y, i = x[ok], y[ok], i[ok]
                beyond_ = (np.abs(oo) - self.half[j])[ok]
                z = surface(x, y)
                if p_.get("lush"):
                    # scenery.rough_verges_survey.lush: a plant inside or behind a bank or hedge drawn on this side stood
                    # buried or out of sight (0.31 Brandish section: about 90 % of them); moved onto the bank's road face
                    # and top, or in front of a hedge or wall. Same count, so no cost.
                    x, y, z, keep_ = self._lush_onto_banks(surface, x, y, z, i, sg, rng)
                    beyond_ = np.where(np.isnan(keep_), beyond_, keep_)
                face = -np.c_[self.te[i], self.tn[i]]
                for q in range(len(x)):
                    look = str(rng.choice([k_ for k_, _ in looks], p=pr))
                    (h0, h1), (r0, r1) = moorart.SIZES[look]
                    r_ = ws * rng.uniform(r0, r1)
                    if beyond_[q] < r_ + 0.2:        # no card reaches over the kerb paint (Gooseneck, 13 Dec)
                        continue
                    hq = hs * rng.uniform(h0, h1)
                    kd = self._moor_kind(hq, r_, x[q], y[q])
                    m0 = lay.mesh(kd, "veg_moor", x[q], y[q])
                    m0.mark_near = True
                    m1 = lay.mesh(kd, "veg_moor", x[q], y[q], lod=1)
                    gm_ = p_.get("gorse_mounds")
                    if look == "gorse" and gm_:
                        # lobed gorse (Gooseneck, 14 Dec): moorart.mound; gorse_mounds absent = one clump, as 0.23.0
                        moorart.mound(m0, m1, P, rng, look, x[q], y[q], float(z[q]), hq, r_, tints.get(look, tint),
                                      foot=float(foot_) if foot_ is not None else moorart.foot_of(look, 0.62),
                                      facing=face[q], parts=int(gm_.get("parts", 3)), cards=int(gm_.get("cards", 3)))
                    else:
                        moorart.clump(m0, m1, P, rng, look, x[q], y[q], float(z[q]), hq, r_,
                                      tints.get(look, tint), foot=float(foot_) if foot_ is not None else moorart.foot_of(look, 0.62),
                                      facing=face[q])
                    count[look] = count.get(look, 0) + 1
            if p_.get("sward"):
                self._rough_sward(lay, surface, P, p_, rows, tints.get("tussock", tint))
        self.stats["moor_patches"] = count

    def _rough_sward(self, lay, surface, P, p_, rows, tint):
        """Lush rough verges as a continuous sward (scenery.rough_verges_survey.lush.sward, review-v0.31.0 finding 3): the
        2023 onboard at Brandish (1163.0-1168.8 s) shows unbroken long grass with seed heads about 1-1.5 m tall over the
        verge and up the bank faces, where the spaced clumps read as tufts on bare humps. Rows of the tiling long-grass
        strip (moorart.ribbon, the fringe_green strip: blades with seed heads) at rows_m beyond the road edge (clipped to
        the entry's from/to_edge_m), sampled every step_m, heights height_m, on the bank's rounded profile where a drawn
        bank stands (edge_log), broken at hedges, walls, tarmac, side roads, junction mouths and gaps share of samples.
        Kind MoorFringe (its chunk grid and draw distance), single-sided facing the road. SEEN: the sward and its height
        (2023 1163.0-1168.8 s). ESTIMATED: rows, heights, gaps, tints."""
        import moorart
        sw = p_["sward"]
        rng = rng_for(("rough_sward", int(p_["from_m"]), str(p_.get("side", "B"))))
        step = float(np.median(np.diff(self.st)))
        every = max(1, int(round(float(sw.get("step_m", 1.5)) / step)))
        e0, e1 = float(p_.get("from_edge_m", 0.3)), float(p_.get("to_edge_m", 4.0))
        rows_m = [float(r_) for r_ in sw.get("rows_m", [0.4, 1.4, 2.6]) if e0 <= float(r_) <= e1]
        h0, h1 = sw.get("height_m", [0.9, 1.4])
        foot = float(sw.get("foot", 0.7))
        tint = tuple(float(t_) for t_ in tint)
        pc = max(2, int(round(float(sw.get("piece_m", 30)) / (step * every))))
        self.junctions()
        logs = self._lush_edge_cache()
        tree = getattr(self, "_lush_tree", None)
        ra_ = np.array([0.0, 0.17, 0.50, 0.80, 1.0])
        rb_ = np.array([1.0, 0.96, 0.80, 0.45, 0.0])
        n_q = self.stats.setdefault("rough_sward_quads", 0)
        k_all = rows[::every]
        if len(k_all) < 2:
            return
        # ragged (T-012, 19 Dec; coordinator's read of lap 0.40.12 at 57,000 m): the rows ended in upright rectangles, each
        # piece a flat sheet with a straight vertical end and a level top in rows parallel to the road, so the verge read
        # as a line of boards. On: heights x height_scale (data/verge_survey.csv, 2023 onboard every 250 m of 55.5-59.5 km:
        # long grass 0.5 m, 0.8 m in places, where the rows stood 0.9-1.4 m), vary along the row (smooth noise, vary of the height, over vary_m), fall to
        # end_floor of it over end_taper_m at every run end, and the rows wander wander_m in and out. ESTIMATED: every
        # number. enabled: false (or absent) = as lap 0.40.12.
        rg_ = sw.get("ragged") or {}
        rg_on = bool(rg_.get("enabled", False))
        rng_r = rng_for(("rough_sward_ragged", int(p_["from_m"]), str(p_.get("side", "B")))) if rg_on else None
        for col, sg in ((0, 1.0), (1, -1.0)):
            if p_.get("side", "B") not in ("B", "LR"[col]):
                continue
            for ri, u_ in enumerate(rows_m):
                k = k_all
                wm_ = float(rg_.get("wander_m", 0.6)) if rg_on else float(sw.get("wander_m", 0.25))
                uo = u_ + wm_ * np.sin(self.st[k] / rng.uniform(6, 13) + rng.uniform(0, 6.3))
                uo = np.clip(uo, e0 + 0.1, e1)
                o = self.half[k] + uo
                x = self.pe[k] + sg * self.le[k] * o
                y = self.pn[k] + sg * self.ln[k] * o
                z = np.asarray(surface(x, y), float).copy()
                good = ~self.junc[k, col]
                for nm_ in ("pav", "mouth"):                   # pavements and junction mouths, where set
                    if getattr(self, nm_, None) is not None:
                        good &= ~getattr(self, nm_)[k, col]
                good &= ~self.on_tarmac(surface, x, y, 0.2) & ~self.on_side_road(x, y, 1.0)
                good &= rng.random(len(k)) > float(sw.get("gaps", 0.05))
                for q in range(len(k)):
                    if not good[q] or tree is None:
                        continue
                    pt = Point(x[q], y[q])
                    for g_ in tree.query(pt):
                        ls_, poly_, h_, w_, bank_, base_ = logs[int(g_)]
                        if not poly_.contains(pt):
                            continue
                        if not bank_:                  # inside a hedge or wall: a gap
                            good[q] = False
                            break
                        rho = min(ls_.distance(pt) / (w_ / 2), 1.0)
                        c_ = ls_.interpolate(ls_.project(pt))
                        zc = float(surface(np.array([c_.x]), np.array([c_.y]))[0])
                        z[q] = max(z[q], min(z[q], zc) + base_ + 0.9 * h_ * float(np.interp(rho, ra_, rb_)))
                toward = -sg * np.c_[self.le[k], self.ln[k]]
                hh = rng.uniform(float(h0), float(h1), len(k)) * (0.8 if ri == 0 else 1.0)
                if rg_on and len(k) > 2:
                    import verdure
                    vm0, vm1 = rg_.get("vary_m", [2.0, 6.0])
                    hh = hh * float(rg_.get("height_scale", 1.0)) * (1.0 + float(rg_.get("vary", 0.35)) * verdure.wander(self.st[k], rng_r, float(rng_r.uniform(vm0, vm1))))
                    taper_ = float(rg_.get("end_taper_m", 1.6))
                    floor_ = float(rg_.get("end_floor", 0.15))
                    sk_ = self.st[k]
                    for run in _runs(good):
                        if len(run) < 2:
                            continue
                        d_end = np.minimum(sk_[run] - sk_[run[0]], sk_[run[-1]] - sk_[run])
                        f_ = np.clip(d_end / max(taper_, 1e-3), 0.0, 1.0)
                        hh[run] = hh[run] * (floor_ + (1 - floor_) * f_ * f_ * (3 - 2 * f_))
                strip = "fringe_green" if (ri or rng.random() < 0.7) else "fringe_straw"
                tf = [tuple(t_ * foot for t_ in tint)] * len(k)
                tt = [tint] * len(k)
                for run in _runs(good):
                    if len(run) < 2:
                        continue
                    uu_ = 0.0
                    for a_ in range(0, len(run) - 1, pc):
                        pr_ = run[a_:a_ + pc + 1]
                        if len(pr_) < 2:
                            continue
                        m = lay.mesh("MoorFringe", "veg_moor", x[pr_[len(pr_) // 2]], y[pr_[len(pr_) // 2]])
                        uu_ = moorart.ribbon(m, P, np.c_[x[pr_], y[pr_]], z[pr_], hh[pr_], toward[pr_], strip,
                                             [tf[j_] for j_ in pr_], [tt[j_] for j_ in pr_], u_start=uu_)
                        n_q += len(pr_) - 1
        self.stats["rough_sward_quads"] = n_q

    def _lush_edge_cache(self):
        """The banks, hedges and walls drawn so far (edge_log, at least 0.4 m): [(line, footprint, h, w, is_bank, base)],
        with an STRtree of the footprints in self._lush_tree. Built once."""
        logs = getattr(self, "_lush_edges", None)
        if logs is None:
            logs = []
            for d_, h_, w_, mat_, kind_, base_ in self.__dict__.get("edge_log", []):
                if mat_ in ("bank", "moor_bank", "hedge", "stone_wall", "wall", "rock") and len(d_) > 1 and h_ >= 0.4:
                    ls_ = LineString(np.asarray(d_, float)[:, :2])
                    logs.append((ls_, ls_.buffer(max(float(w_), 0.3) / 2, cap_style=2), float(h_), max(float(w_), 0.3),
                                 mat_ in ("bank", "moor_bank", "rock"), float(base_)))
            self._lush_edges = logs
            self._lush_tree = shapely.STRtree([g[1] for g in logs]) if logs else None
        return logs

    def _lush_onto_banks(self, surface, x, y, z, i, sg, rng):
        """Lush rough verges (scenery.rough_verges_survey.lush, fix32): each plant (x, y, z at station rows i on the side
        sg, +1 left) whose line back to the road edge crosses a bank, sod hedge, hedge or wall drawn there (edge_log) is
        moved: onto a bank (its road-facing half and top, at the height of the rounded profile, a little low so no card
        floats), or just in front of a hedge or wall. Returns x, y, z and, per plant, its new distance beyond the road
        edge (nan = not moved). SEEN: the long grass grows over the bank faces (2023 1163-1166 s). ESTIMATED: where."""
        n = len(x)
        nb = np.full(n, np.nan)
        if not n:
            return x, y, z, nb
        logs = self._lush_edge_cache()
        if not logs:
            return x, y, z, nb
        ra_ = np.array([0.0, 0.17, 0.50, 0.80, 1.0])          # radial fraction of the half-width (the bank face growth's
        rb_ = np.array([1.0, 0.96, 0.80, 0.45, 0.0])          # profile, scenery bank_face_growth) -> height fraction
        ex = self.pe[i] + sg * self.le[i] * self.half[i]
        ey = self.pn[i] + sg * self.ln[i] * self.half[i]
        x, y, z = x.copy(), y.copy(), z.copy()
        for q in range(n):
            ray = LineString([(ex[q], ey[q]), (x[q], y[q])])
            hit = None
            for k_ in self._lush_tree.query(ray):
                g = logs[int(k_)]
                if not g[1].intersects(ray):
                    continue
                dd = Point(ex[q], ey[q]).distance(g[1])
                if hit is None or dd < hit[0]:
                    hit = (dd, g)
            if hit is None:
                continue
            dd, (ls_, poly_, h_, w_, bank_, base_) = hit
            dx, dy = x[q] - ex[q], y[q] - ey[q]
            L_ = max(np.hypot(dx, dy), 1e-6)
            ux, uy = dx / L_, dy / L_
            if bank_:
                a_ = dd + rng.uniform(0.15, 0.65) * w_            # the road-facing half and the top
                px, py = ex[q] + ux * a_, ey[q] + uy * a_
                rho = min(ls_.distance(Point(px, py)) / (w_ / 2), 1.0)
                zz = float(surface(np.array([px]), np.array([py]))[0])
                c_ = ls_.interpolate(ls_.project(Point(px, py)))
                zz = min(zz, float(surface(np.array([c_.x]), np.array([c_.y]))[0])) + base_ + 0.9 * h_ * float(np.interp(rho, ra_, rb_))
            else:
                a_ = dd - rng.uniform(0.3, 0.9)                   # in front of a hedge or wall
                if a_ < 0.6:
                    continue
                px, py = ex[q] + ux * a_, ey[q] + uy * a_
                zz = float(surface(np.array([px]), np.array([py]))[0])
            x[q], y[q], z[q], nb[q] = px, py, zz, a_
            self.stats["lush_moved"] = self.stats.get("lush_moved", 0) + 1
        return x, y, z, nb

    def _moor_on(self):
        """Stations on the Mountain's own stretch (cut_slope_banks in config/scenery_style.yaml), pit rows left out."""
        nst = len(self.st)
        on = np.array([bool(self.flavour(i).get("cut_slope_banks")) for i in range(0, nst, 25)])
        return np.repeat(on, 25)[:nst] & ~self.pit_rows

    def _moor_kind(self, h, r, x, y):
        """Pop-in fix (Chris, 0.19.2 lap: "shrubbery pops into view over the mountain"). The object kind a moor plant of
        height h and half-width r goes to, so each is drawn to a distance that suits its size on screen
        (scenery.moor_cover.v2.size_kinds: [[from size m, Kind], ...], size = sqrt(h x 2r), the card's mean extent;
        each kind has its own performance.draw_m, chunk_grid cell and draw_jitter). A share `keep_far` of the smaller
        plants (picked by place, not by the random stream, so nothing else moves) joins the next kind up: from a
        distance the moor fills in sparse first and densest last, in place of every plant of a cell at once.
        Off (enabled: false, or no list): every plant in MoorCover, as 0.19.2."""
        sk = (((self.c.get("moor_cover") or {}).get("v2") or {}).get("size_kinds") or {})
        tiers = sk.get("kinds") or []
        if not sk.get("enabled", True) or not tiers:
            return "MoorCover"
        size = math.sqrt(max(float(h), 0.0) * 2.0 * max(float(r), 0.0))
        k = 0
        for j, (from_m, _) in enumerate(tiers):
            if size >= float(from_m):
                k = j
        u = (math.sin(float(x) * 12.9898 + float(y) * 78.233) * 43758.5453) % 1.0
        if k + 1 < len(tiers) and u < float(sk.get("keep_far", 0.0)):
            k += 1
        return str(tiers[k][1])

    def _moor_fit(self):
        """scenery.moor_cover.v2.film_fit when enabled (capture review 0.19.2 WP5/WP6), else None."""
        ff = (((self.c.get("moor_cover") or {}).get("v2") or {}).get("film_fit") or {})
        return ff if ff.get("enabled", False) else None

    def _moor_size(self, look, h, r, x, y):
        """A moor plant's height and half-width after film_fit: each look scaled ([height, width] x), and nothing taller
        than near_max_h_m within near_m of the road edge (WP5 fix 1: "halve the tall plants near the road, 4 m road
        clearance"; the films show a grass verge and low moor grass to the tarmac, no bush). Off: unchanged."""
        ff = self._moor_fit()
        if not ff:
            return h, r
        sc_ = (ff.get("scale") or {}).get(look)
        if sc_:
            h, r = h * float(sc_[0]), r * float(sc_[1])
        near_m = float(ff.get("near_m", 0.0))
        if near_m > 0:
            if not hasattr(self, "_st_tree"):
                self._st_tree = cKDTree(np.c_[self.pe, self.pn])
            d_, i_ = self._st_tree.query([x, y])
            if d_ - float(self.half[int(i_)]) < near_m and h > float(ff.get("near_max_h_m", 0.45)):
                k_ = float(ff.get("near_max_h_m", 0.45)) / h
                h, r = h * k_, r * max(k_, 0.7)
        return h, r

    def _moor_gorse_share(self, z, default):
        """Share of gorse among the open moor's plants at ground height z: film_fit.gorse_share [below gorse_below_m,
        above] (the films show none on the high moor, 44-54 km; a little on the lower slopes). Off: `default`."""
        ff = self._moor_fit()
        if not ff or ff.get("gorse_share") is None:
            return default
        gb = float((((self.c.get("moor_cover") or {}).get("v2") or {}).get("gorse_below_m", 300.0)))
        lo, hi = ff["gorse_share"]
        return float(lo) if z < gb else float(hi)

    def _moor_tint(self, xy, verge=False, share=0.6):
        """The colour a plant standing at xy (world e, n) takes from the moor ground under it: `share` of the ground's own
        vertex colour (patch and drift, pipeline/vcol.py), so a clump in a heather drift is darker and one in a flush
        greener, and clumps do not stand out from the ground as dots (evaluation-20261213 3.2)."""
        c = vcol.colours("moor_verge" if verge else "scrub", np.asarray(xy, float).reshape(-1, 2) - np.array(self._origin_en))
        if c is None:
            return np.ones((len(xy), 3))
        return 1.0 - share * (1.0 - c)

    def _no_mountain_shrubs(self):
        """T-076 (scenery.moor_cover.v2.no_mountain_shrubs): True = no plant clumps above the moor line: not the moor's
        own (tussock, heather, bilberry, rush, bracken, gorse in bands from the edge), not the growth on the cut slopes,
        not the mapped scrub and flavour shrubs drawn as moor plants. The long-grass fringe at the road's edge and the
        ground's colour stay. Chris, 18 Dec: they pop in too much and add little."""
        v2_ = ((self.c.get("moor_cover") or {}).get("v2") or {})
        return bool(v2_.get("enabled")) and bool(v2_.get("no_mountain_shrubs", False))

    def _moor_cover_v2(self, lay, surface, P, cc, st_):
        """Mountain low vegetation v2 (13 Dec; Chris: "the landscape and nearby gorse/shrubbery etc looks underwhelming";
        evaluation-20261213 item 4). Three parts, all in the moor plant atlas veg_moor (pipeline/moorart.py, our own):
          clumps   tussock, rush, heather, bilberry, bracken, gorse in bands from the road edge (scenery.moor_cover.v2
                   bands [from m, to m, m2 of ground per clump]), what grows where following the moor's drifts
                   (vcol.moor_mix: heather in the dark drifts, rush and bracken in the flushes, tussocks between), each
                   taking the ground patch's colour with a darkened foot (no shadow: MoorCover casts none). Kind MoorCover
                   with two levels (performance.lod.kinds MoorCover): LOD0 crossed double-sided cards, LOD1 one card
                   facing the oncoming rider.
          fringe   long grass 0-2.5 m from the edge (kind MoorFringe: Full detail, drawn to 100 m, no shadow): two
                   ribbon rows of the tiling strip and small tussocks between, wherever the film survey has open moor,
                   grass or a bank at the side (not walls at the edge, barriers, mouths, pavement or side roads).
          slopes   growth on the cut-slope faces is drawn by _cut_slope (moor_cover.v2.slope_per_m2).
        SEEN (2023 onboard 42.5-54 km): long straw grass with seed heads to the tarmac (49,000 R, 53,500 L), tussocks and
        heather from the verge out, rushes in wet ground, bracken in gullies, gorse on the lower slopes. ESTIMATED: every
        plant's place, size and density."""
        v2 = cc["v2"]
        import moorart
        rng = rng_for(("moor_cover_v2",))
        step = float(np.median(np.diff(self.st)))
        on = self._moor_on()
        if not on.any():
            return
        above = float(self.c.get("moor_bank_above_m", 230.0))
        crests = [np.asarray(e_[0]) for e_ in self.__dict__.get("edge_log", []) if e_[3] in ("bank", "stone_wall", "wall")]
        ctree = cKDTree(np.concatenate(crests)) if crests else None
        bpoly = unary_union([g.buffer(2.0) for _, g in self.buildings]) if self.buildings else None
        gorse_below = float(v2.get("gorse_below_m", 300.0))
        count = {k: 0 for k in moorart.LOOKS}
        count_lod1 = 0
        # patches (review-v0.28.0 finding 2: "evenly spaced dark spots"): the same number of plants, gathered in patches
        # of a few metres with open sward between (moorart.patch_keep). enabled: false = the even scatter of 0.28.0.
        cl = v2.get("patches") or {}
        cl_on = bool(cl.get("enabled", False))
        if cl_on:
            cl_args = (float(cl.get("share", 0.35)), float(cl.get("soft", 0.6)), tuple(cl.get("waves_m", [3.0, 25.0])))
            g_ = np.mgrid[0:600:1.0, 0:600:1.0].reshape(2, -1).T
            cl_mean = max(float(moorart.patch_keep(g_, *cl_args).mean()), 0.05)
        # T-076 (Chris, 18 Dec, after his drive of 0.39.1: "Remove shrubs over the mountains they're popping in too much
        # and not adding much value"): with moor_cover.v2.no_mountain_shrubs the clumps are not drawn; the fringe stays.
        bands_ = [] if self._no_mountain_shrubs() else v2.get("bands", [[2.5, 10.0, 3.0], [10.0, 25.0, 10.0], [25.0, 50.0, 40.0]])
        for col, sg in ((0, 1.0), (1, -1.0)):
            for a_, b_, m2 in bands_:
                n = int(rng.poisson(on.sum() * step * (b_ - a_) / m2))
                if cl_on:
                    n = int(round(n / cl_mean))                    # candidates; about cl_mean of them are kept
                rows_on = np.flatnonzero(on[:-1])
                # 0.19.0: a short section whose moor starts at its last row (Gooseneck 40.6-41.0 km) has none to
                # draw from; rng.choice on an empty array raised there
                if not len(rows_on):
                    continue
                i = rng.choice(rows_on, n)
                fr = rng.uniform(0, 1, n)
                o = self.half[i] + rng.uniform(a_, b_, n)
                x = self.pe[i] + (self.pe[i + 1] - self.pe[i]) * fr + sg * self.le[i] * o
                y = self.pn[i] + (self.pn[i + 1] - self.pn[i]) * fr + sg * self.ln[i] * o
                ok = ~(self.mouth[i, col] | self.pav[i, col])
                j, oo, _ = surface.station_offset(x, y)
                ok &= (np.abs(oo) - self.half[j] > a_ - 0.5) & on[j]
                z = surface(x, y)
                ok &= z > above
                ok &= ~self.on_tarmac(surface, x, y, 1.5) & ~self.on_side_road(x, y, 1.5)
                cls = self.classify(x, y, "open").astype(str)
                ok &= np.isin(cls, ("open", "grass_terrain", "grass_verge", "scrub")) | ((cls == "field") & ~self.in_pasture(x, y))
                if ctree is not None:
                    ok &= ctree.query(np.c_[x, y])[0] > 1.5
                if bpoly is not None:
                    ok &= ~shapely.contains_xy(bpoly, x, y)
                if cl_on:
                    ok &= rng.random(len(x)) < moorart.patch_keep(np.c_[x, y] - np.array(self._origin_en), *cl_args)
                u_ = np.abs(oo) - self.half[j]                         # metres beyond the road edge
                x, y, z, i, u_ = x[ok], y[ok], z[ok], i[ok], u_[ok]
                if not len(x):
                    continue
                wh, wf = vcol.moor_mix(np.c_[x, y] - np.array(self._origin_en), st_)
                tint = self._moor_tint(np.c_[x, y], verge=a_ < 5.0)
                # near_sward (15 Dec, review-v0.30.0 finding 6, plan 7): within to_m of the edge the moor's plants stood as
                # separate dark clumps (heather, bilberry, dark-footed tussocks) on smooth turf, where the film (2023
                # 975.58 s, 1027.99 s) shows a fine, even straw sward to the tarmac. There: straw and rush only (mix), lower
                # (h_scale), their feet barely darker (foot) and their colour mostly the ground's (tint_share), so they read
                # as the sward's texture, not dots. Same count: no cost. enabled: false = as 0.30.0.
                ns_ = v2.get("near_sward") or {}
                ns_on = bool(ns_.get("enabled", False))
                near_ = np.zeros(len(x), bool)
                if ns_on:
                    near_ = u_ < float(ns_.get("to_m", 6.0))
                    if near_.any():
                        tint[near_] = self._moor_tint(np.c_[x[near_], y[near_]], verge=True, share=float(ns_.get("tint_share", 0.85)))
                    ns_mix = ns_.get("mix") or {"tussock": 0.85, "rush": 0.15}
                    ns_keys = list(ns_mix)
                    ns_p = np.array([float(ns_mix[k_]) for k_ in ns_keys])
                    ns_p = ns_p / ns_p.sum()
                    self.stats["moor_near_sward"] = self.stats.get("moor_near_sward", 0) + int(near_.sum())
                face = -np.c_[self.te[i], self.tn[i]]                  # LOD1 cards face the riders coming up the road
                for q in range(len(x)):
                    u = rng.random()
                    nsq = ns_on and bool(near_[q])
                    if nsq:
                        look = str(rng.choice(ns_keys, p=ns_p))
                    elif u < wh[q] * 0.9:
                        look = str(rng.choice(["heather", "bilberry", "tussock"], p=[0.7, 0.15, 0.15]))
                    elif u < wh[q] * 0.9 + wf[q] * 0.9:
                        look = str(rng.choice(["rush", "bracken", "tussock"], p=[0.55, 0.2, 0.25]))
                    else:
                        pg = self._moor_gorse_share(z[q], 0.06 if z[q] < gorse_below else 0.01)
                        look = str(rng.choice(["tussock", "heather", "bilberry", "gorse"], p=[0.86 - pg, 0.09, 0.05, pg]))
                    (h0, h1), (r0, r1) = moorart.SIZES[look]
                    h_, r_ = rng.uniform(h0, h1), rng.uniform(r0, r1)
                    h_, r_ = self._moor_size(look, h_, r_, x[q], y[q])
                    if nsq:
                        h_ = h_ * float(ns_.get("h_scale", 0.8))
                    kd = self._moor_kind(h_, r_, x[q], y[q])
                    m0 = lay.mesh(kd, "veg_moor", x[q], y[q])
                    m0.mark_near = True                                # LOD0 only: never copied into LOD1 (_lod_fill)
                    m1 = lay.mesh(kd, "veg_moor", x[q], y[q], lod=1)
                    moorart.clump(m0, m1, P, rng, look, x[q], y[q], float(z[q]), h_, r_, tint[q],
                                  foot=float(ns_.get("foot", 0.85)) if nsq else moorart.foot_of(look, float(v2.get("foot", 0.62))),
                                  facing=face[q])
                    count[look] += 1
                    count_lod1 += 1
        self.stats["moor_cover"] = {**count, "lod1_cards": count_lod1}
        self._moor_fringe(lay, surface, P, v2.get("fringe") or {}, on)

    def _moor_fringe(self, lay, surface, P, fc, on):
        """The long-grass fringe of the Mountain verges (see _moor_cover_v2). Ribbon rows at rows_m from the edge, each
        sampled every step_m along the road and broken where the side is not open (film survey value at that 10 m cell)
        or the ground is not the moor's; small tussocks every tuft_every_m in the 0.2-2.5 m band."""
        if not fc.get("enabled", True):
            return
        import moorart
        import moor_verge
        rng = rng_for(("moor_fringe",))
        above = float(self.c.get("moor_bank_above_m", 230.0))
        cells = film_edge_cells(getattr(self, "work", self.root) / "data/roadside_survey.csv")
        open_vals = set(fc.get("open_values", ["open_moor", "open_grass", "open_verge", "sod_bank", "fence_post_wire",
                                                "rock_cutting", "unclear", "hedge_bank"]))
        hard = [np.asarray(e_[0]) for e_ in self.__dict__.get("edge_log", [])
                if e_[3] in ("stone_wall", "wall", "hedge") or str(e_[3]).startswith(("wall_", "air_fence", "barrier", "board_"))]
        htree = cKDTree(np.concatenate(hard)) if hard else None
        feet = self.__dict__.get("_slope_feet", [])
        ftree = cKDTree(np.concatenate(feet)) if feet else None
        foot_off = None
        if ftree is not None:
            fp = ftree.data
            j_, o_, _ = surface.station_offset(fp[:, 0], fp[:, 1])
            foot_off = np.abs(o_) - self.half[j_]
        self.junctions()
        st = self.st
        step = float(np.median(np.diff(st)))
        rows_m = fc.get("rows_m", [[0.25, 0.8], [1.2, 2.2]])
        h0, h1 = fc.get("height_m", [0.22, 0.45])
        every = max(1, int(round(float(fc.get("step_m", 2.0)) / step)))
        n_rib = n_tuft = 0
        # broken (review-v0.28.0 finding 2: "the straw tufts along the road edge read as combed rows"): each row cut into
        # short runs by an along-road field (gap_share of its length open), wandering in and out by wander_m, the quads
        # it saves spent on more tufts, gathered in patches (tuft_every_m, tuft_patches). enabled: false = 0.28.0.
        br = fc.get("broken") or {}
        br_on = bool(br.get("enabled", False))

        def _wave(s_, w0, w1, seed_):
            r_ = np.random.default_rng(seed_)
            w_ = np.exp(r_.uniform(np.log(w0), np.log(w1), 4))
            return sum(np.sin(2 * np.pi * s_ / w_[q] + r_.uniform(0, 2 * np.pi)) for q in range(4)) / np.sqrt(2.0)
        for col, sg in ((0, 1.0), (1, -1.0)):
            sd_ = "L" if sg > 0 else "R"
            val = np.array([(cells.get((sd_, int(st[k] // 10))) or ("",))[0] for k in range(len(st))])
            okv = np.isin(val, list(open_vals)) | (val == "")
            ok_st = on & okv & ~self.pav[:, col] & ~self.mouth[:, col] & ~self.junc[:, col]
            n_mt = moor_verge.tufts(self, lay, surface, P, col, sg, on & okv & ~self.pav[:, col] & ~self.junc[:, col], above)   # T-130 scenery.mountain_tufts
            self.stats["mountain_tufts"] = self.stats.get("mountain_tufts", 0) + n_mt
            n_b = moor_verge.band(self, lay, surface, P, col, sg, on & okv & ~self.pav[:, col] & ~self.junc[:, col], above)   # T-134 scenery.mountain_band
            self.stats["mountain_band"] = [a_ + b_ for a_, b_ in zip(self.stats.get("mountain_band", [0, 0]), n_b)]
            for ri, (u0, u1) in enumerate(rows_m):
                k = np.arange(0, len(st), every)
                uo = u0 + (u1 - u0) * (0.5 + 0.5 * np.sin(st[k] / rng.uniform(9, 17) + rng.uniform(0, 6.3)) * rng.uniform(0.6, 1.0))
                if br_on:
                    sd0 = 7919 * (col + 1) + 104729 * (ri + 1)
                    wm_ = float(br.get("wander_m", 0.35))
                    uo = np.clip(uo + wm_ * _wave(st[k], 2.5, 9.0, sd0 + 1), 0.15, 2.4)
                o = self.half[k] + uo
                x = self.pe[k] + sg * self.le[k] * o
                y = self.pn[k] + sg * self.ln[k] * o
                z = surface(x, y)
                ze = surface(self.pe[k] + sg * self.le[k] * self.half[k], self.pn[k] + sg * self.ln[k] * self.half[k])
                good = ok_st[k] & (z > above)
                good &= ~self.on_tarmac(surface, x, y, 0.15) & ~self.on_side_road(x, y, 1.0)
                good &= self.verge_strip_w()[k, col] < uo + 0.1         # not on a gravel verge strip (verge_strips)
                # not where the ground falls away or climbs steeply from the edge (v2a render 51,000 R: a ribbon row over a
                # dip read as a board; a ribbon up a bank face stands in the face)
                good &= (z - ze > -float(fc.get("max_drop_m", 0.30)) * uo) & (z - ze < float(fc.get("max_rise_m", 0.6)) * uo + 0.1)
                if htree is not None:
                    good &= htree.query(np.c_[x, y])[0] > 0.8
                if ftree is not None:
                    d_, jf = ftree.query(np.c_[x, y])
                    good &= ~((d_ < 4.0) & (uo > foot_off[jf] + 0.1))      # not under a cut slope's face
                good &= rng.random(len(k)) > float(fc.get("gaps", 0.08))
                if br_on:
                    from scipy.stats import norm as _norm
                    w0_, w1_ = br.get("run_waves_m", [5.0, 16.0])
                    good &= _wave(st[k], float(w0_), float(w1_), sd0 + 2) > _norm.ppf(float(br.get("gap_share", 0.4)))
                toward = -sg * np.c_[self.le[k], self.ln[k]]
                hh = rng.uniform(h0, h1, len(k)) * (0.85 if ri == 0 else 1.0)
                if br_on:                                                # runs rise and fall: no even top line
                    hh = hh * np.clip(0.8 + 0.25 * _wave(st[k], 3.0, 10.0, sd0 + 3), 0.5, 1.2)
                tint = self._moor_tint(np.c_[x, y], verge=True, share=0.5)
                foot = float(fc.get("foot", 0.6))
                # pop-in fix: a run is cut into pieces of at most piece_m (sharing their end point, the strip's u carried
                # on), each in the object of its own middle, so with scenery.chunk_grid MoorFringe the fringe ahead
                # switches in a piece at a time and not a whole 250 m chunk at once. 0 = whole runs, as 0.19.2.
                pc = max(2, int(round(float(fc.get("piece_m", 0) or 0) / (step * every)))) if fc.get("piece_m") else 0
                for run in _runs(good):
                    if len(run) < 2:
                        continue
                    strip = moorart.STRIPS[int(rng.integers(0, 2))] if ri else "fringe_straw"
                    pieces = [run[a_:a_ + pc + 1] for a_ in range(0, len(run) - 1, pc)] if pc else [run]
                    uu_ = 0.0
                    for pr_ in pieces:
                        if len(pr_) < 2:
                            continue
                        m = lay.mesh("MoorFringe", "veg_moor", x[pr_[len(pr_) // 2]], y[pr_[len(pr_) // 2]])
                        uu_ = moorart.ribbon(m, P, np.c_[x[pr_], y[pr_]], z[pr_], hh[pr_], toward[pr_], strip,
                                             [tuple(t_ * foot) for t_ in tint[pr_]], [tuple(t_) for t_ in tint[pr_]],
                                             u_start=uu_)
                    n_rib += len(run) - 1
            # small tussocks between and in front of the rows
            te = float(fc.get("tuft_every_m", 2.5))
            if br_on:
                te = float(br.get("tuft_every_m", te))
                tp = br.get("tuft_patches") or {}
                tp_args = (float(tp.get("share", 0.45)), float(tp.get("soft", 0.6)), tuple(tp.get("waves_m", [2.0, 12.0])))
                g_ = np.mgrid[0:400:0.5, 0:400:0.5].reshape(2, -1).T
                tp_mean = max(float(moorart.patch_keep(g_, *tp_args, seed=3).mean()), 0.05)
            ks = np.flatnonzero(ok_st)
            if not len(ks):
                continue
            n = int(len(ks) * step / te)
            if br_on:
                n = int(round(n / tp_mean))                              # candidates; about tp_mean of them kept
            kq = rng.choice(ks, n)
            uo = rng.uniform(0.15, 2.4, n)
            o = self.half[kq] + uo
            x = self.pe[kq] + sg * self.le[kq] * o + self.te[kq] * rng.uniform(0, step, n)
            y = self.pn[kq] + sg * self.ln[kq] * o + self.tn[kq] * rng.uniform(0, step, n)
            z = surface(x, y)
            good = (z > above) & ~self.on_tarmac(surface, x, y, 0.1) & ~self.on_side_road(x, y, 1.0)
            if br_on:
                good &= rng.random(n) < moorart.patch_keep(np.c_[x, y] - np.array(self._origin_en), *tp_args, seed=3)
            good &= self.verge_strip_w()[kq, col] < uo + 0.1             # not on a gravel verge strip (verge_strips)
            if htree is not None:
                good &= htree.query(np.c_[x, y])[0] > 0.6
            if ftree is not None:
                d_, jf = ftree.query(np.c_[x, y])
                good &= ~((d_ < 4.0) & (uo > foot_off[jf] + 0.1))
            # tuft_foot / tuft_tint_share (15 Dec, review-v0.30.0 finding 6): the tufts between the fringe runs had dark
            # feet (0.6) and half the ground's colour, so they read as dots on bare turf; with these they blend into it.
            # Absent = 0.6 / 0.5, as 0.30.0
            tint = self._moor_tint(np.c_[x, y], verge=True, share=float(br.get("tuft_tint_share", 0.5)) if br_on else 0.5)
            tfoot = float(br.get("tuft_foot", 0.6)) if br_on else 0.6
            for q in np.flatnonzero(good):
                m = lay.mesh("MoorFringe", "veg_moor", x[q], y[q])
                moorart.clump(m, None, P, rng, "tussock", x[q], y[q], float(z[q]), rng.uniform(0.25, 0.45), rng.uniform(0.22, 0.4),
                              tint[q], foot=tfoot)
                n_tuft += 1
        self.stats["moor_fringe"] = {"ribbon_quads": n_rib, "tussocks": n_tuft}

    def _moor_stream_rush(self, lay, P, d, zd, every_m):
        """Rush and tussock clumps along a moor burn's line (scenery.moor_streams), in place of an open water ribbon."""
        import moorart
        if self._no_mountain_shrubs():                         # T-076: the burns' rushes are moor clumps too
            return
        rng = rng_for(("moor_stream_rush", int(d[0, 0]), int(d[0, 1])))
        seg = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        at = rng.uniform(0, every_m)
        while at < seg[-1]:
            x = float(np.interp(at, seg, d[:, 0])) + rng.normal(0, 0.5)
            y = float(np.interp(at, seg, d[:, 1])) + rng.normal(0, 0.5)
            z = float(np.interp(at, seg, zd))
            look = "rush" if rng.random() < 0.7 else "tussock"
            (h0, h1), (r0, r1) = moorart.SIZES[look]
            h_, r_ = self._moor_size(look, rng.uniform(h0, h1), rng.uniform(r0, r1), x, y)
            kd = self._moor_kind(h_, r_, x, y)
            m0 = lay.mesh(kd, "veg_moor", x, y)
            m0.mark_near = True
            m1 = lay.mesh(kd, "veg_moor", x, y, lod=1)
            moorart.clump(m0, m1, P, rng, look, x, y, z, h_, r_, self._moor_tint(np.c_[[x], [y]])[0],
                          foot=moorart.foot_of(look, 0.62), facing=None)
            at += rng.uniform(0.6, 1.4) * every_m

    def _water_lines(self, lay, surface, P):
        """Rivers and streams mapped as lines, drawn as a water ribbon on the ground within reach of the
        road (not under it: bridges are the road). Widths by class are estimates."""
        width = {"river": 6.0, "stream": 1.8, "canal": 2.0, "drain": 1.0, "ditch": 0.8}
        moor_ws = self.c.get("moor_streams") or {}
        moor_ws = moor_ws if moor_ws.get("enabled", False) and self.c.get("moor_look", True) else None
        near = self.line.buffer(float(self.half.max()) + float(self.c["water_reach_m"]))
        road = self.line.buffer(float(self.half.max()) + 2.5)
        km = 0.0
        for r, g in self.water:
            w = width.get(r.get("class") or "", width.get(r.get("subtype") or "", 0.0))
            if not w or g.geom_type not in ("LineString", "MultiLineString"):
                continue
            g = g.intersection(near).difference(road)
            for part in getattr(g, "geoms", [g]):
                if part.geom_type != "LineString" or part.length < 3:
                    continue
                d = np.asarray(shapely.segmentize(part, 3.0).coords)[:, :2]
                if moor_ws and (r.get("class") or r.get("subtype")) in moor_ws.get("classes", ("stream", "drain", "ditch")):
                    zd = surface(d[:, 0], d[:, 1])
                    if float(np.median(zd)) > float(moor_ws.get("above_m", 230.0)):
                        # moor_streams (capture review 0.19.2 WP5 fix 4, "blue water bands"): SEEN 2023 onboard 884.8-888.0 s
                        # (42.0-42.2 km) and 1059.9-1065.2 s (51.2-51.5 km): no open water on the moor, the burns run
                        # hidden in rushy gullies; the game drew a 1.8 m sky-blue ribbon down the hill (c024_012/014).
                        # Rush clumps along the line instead (moor plant atlas). ESTIMATED: spacing and sizes.
                        self._moor_stream_rush(lay, P, d, zd, float(moor_ws.get("rush_every_m", 2.5)))
                        self.stats["moor_streams_as_rush_km"] = round(self.stats.get("moor_streams_as_rush_km", 0.0)
                                                                      + part.length / 1000, 2)
                        continue
                t = np.gradient(d, axis=0)
                t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
                nrm = np.c_[-t[:, 1], t[:, 0]] * (w / 2)
                L, R = d + nrm, d - nrm
                z = np.minimum(surface(L[:, 0], L[:, 1]), surface(R[:, 0], R[:, 1])) + 0.04
                m = lay.mesh("Water", "water", *d[len(d) // 2])
                for k in range(len(d) - 1):
                    m.face([P(*L[k], z[k]), P(*R[k], z[k]), P(*R[k + 1], z[k + 1]), P(*L[k + 1], z[k + 1])], up_vec())
                km += part.length / 1000
        self.stats["rivers_streams_km"] = round(km, 2)

    def _prepare_building_context(self):
        """Lookups used to style buildings: neighbours, density, land use and the businesses inside."""
        self._bpolys = [g for _, g in self.buildings]
        self._btree = shapely.STRtree(self._bpolys)
        cs = np.array([[g.centroid.x, g.centroid.y] for g in self._bpolys]) if self._bpolys else np.zeros((0, 2))
        self._ctree = cKDTree(cs if len(cs) else np.zeros((1, 2)) + 1e9)
        self._lu = [(r.get("class") or "", g) for r, g in self.landuse if g.geom_type in ("Polygon", "MultiPolygon")]
        self._lutree = shapely.STRtree([g for _, g in self._lu])
        self._pl = []
        for r, g in self.places:
            cat = r.get("basic_category") or ((r.get("categories") or {}).get("primary") if isinstance(r.get("categories"), dict) else "")
            self._pl.append((cat or "", g))
        self._ptree = shapely.STRtree([g for _, g in self._pl])

    def _film_buildings(self):
        """Buildings as the onboard films show them (data/roadside_survey.csv, `building` rows; Chris 12 Dec: model
        once, from the films). Two things, both by station and side:
        1. self.film_rows: the rows, so _film_style() can give each mapped building near the road the colour,
           storeys, roof and kind its row states (SEEN) in place of the random rule.
        2. A building the films saw (med or high confidence) where the map has none on that side within 25 m of
           the row's span is added: SEEN kind, side, station, set-back class and colour; ESTIMATED footprint
           (FILM_FOOTPRINT) and exact place. Not placed on a side road or another building. Listed in
           self.film_added for build/<section>/film_buildings.csv."""
        self.film_rows, self.film_added = [], []
        path = self.root / "data/roadside_survey.csv"
        if not path.exists() or not self.c.get("film_buildings", True):
            return
        frank_ = with_car2022(FILM_RANK)
        for r in csv.DictReader(path.open(encoding="utf-8")):
            q = frank_.get((r["film"], r["confidence"]), 0)
            if r["kind"] != "building" or not q:
                continue
            try:
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            except ValueError:
                continue
            for side in ("L", "R") if r["side"] in ("B", "both") else (r["side"],):
                self.film_rows.append(dict(q=q, a=a, b=b, side=side, value=r["value"], notes=r.get("notes", ""),
                                           setback=(r.get("setback") or "").strip(), film=r["film"], t=r.get("t_from_s", "")))
        self.film_rows.sort(key=lambda r_: -r_["q"])
        # film_buildings_missing: false leaves the adding to pipeline/film_buildings.py, except for the rows whose notes
        # say "not on the map", which that module cannot place beside mapped buildings
        only_unmapped = not self.c.get("film_buildings_missing", True)
        if not self.film_rows or (only_unmapped and not any("not on the map" in r_["notes"].lower() for r_ in self.film_rows)):
            return
        st, n = self.st, len(self.st)
        tree = cKDTree(np.c_[self.pe, self.pn])

        def place(g):
            """(first station, last station, side, distance from the road edge) of a footprint."""
            ext = np.asarray((g.geoms[0] if g.geom_type == "MultiPolygon" else g).exterior.coords)[:, :2]
            _, i = tree.query(ext)
            o = (ext[:, 0] - self.pe[i]) * self.le[i] + (ext[:, 1] - self.pn[i]) * self.ln[i]
            k = int(np.argmin(np.abs(o) - self.half[i]))
            return float(st[i].min()), float(st[i].max()), "L" if o[k] > 0 else "R", float(abs(o[k]) - self.half[i[k]])
        have = [place(g) for _, g in self.buildings if g.geom_type in ("Polygon", "MultiPolygon")]
        # a building already modelled by hand from the film (config/landmarks.yaml: cabin, stand, hut at a station and
        # side) is not added a second time as a house (v16r + s4: four marshals' cabins on the Mountain stood twice)
        lmp = self.root / "config/landmarks.yaml"
        for it in ((yaml.safe_load(lmp.read_text(encoding="utf-8")) or {}).get("landmarks", []) if lmp.exists() else []):
            ref = it.get("station_ref")
            if ref is None or it.get("side") not in ("L", "R") or it.get("type") in ("ground", "clear", "wall"):
                continue
            a_, b_ = (ref if isinstance(ref, list) else [ref, ref])
            have.append((float(a_), float(b_), it["side"], float(it.get("beyond_edge_m", 0.0))))
        btree = shapely.STRtree([g for _, g in self.buildings])
        roads = [g.buffer(SIDE_ROAD_WIDTH[r["class"]] / 2 + 1.0) for r, g in self.segments
                 if r["class"] in SIDE_ROAD_WIDTH and self.line.buffer(2.5).intersection(g).length < 0.8 * g.length]
        rtree = shapely.STRtree(roads) if roads else None
        lo_, hi_ = float(st[0]), float(st[-1])
        # "not on the map" in a row's notes: the film shows a building the map lacks beside mapped ones (the white terrace
        # at Ballaugh, 27,538-27,598 m L). It is added in lengths of 20 m or less, each square to the road where it
        # stands, so a long terrace follows a bend; a length that would stand on a mapped building or a road is left out
        todo = []
        for fr_ in self.film_rows:
            if "not on the map" in fr_["notes"].lower() and fr_["b"] - fr_["a"] > 8.0:
                n_ = int(np.ceil((fr_["b"] - fr_["a"]) / 20.0))
                w_ = (fr_["b"] - fr_["a"]) / n_
                todo += [dict(fr_, a=fr_["a"] + w_ * j_, b=fr_["a"] + w_ * (j_ + 1), unmapped=True) for j_ in range(n_)]
            else:
                todo.append(fr_)
        for fr_ in todo:
            # 2023 high or med, or Harrison high: a medium Harrison row is placed by a less sure registration and added
            # houses the 2023 film does not show (12,373 m L stood at the end of the view where 2023 252.5 s has hedge)
            if fr_["q"] < 3 or fr_["value"] not in FILM_FOOTPRINT or fr_["b"] < lo_ or fr_["a"] > hi_:
                continue
            a, b, side = fr_["a"], fr_["b"], fr_["side"]
            unmapped = bool(fr_.get("unmapped"))
            if only_unmapped and not unmapped:
                continue
            if not unmapped and any(s_ == side and d_ < 45 and s1 >= a - 25 and s0 <= b + 25 for s0, s1, s_, d_ in have):
                continue
            L, D = FILM_FOOTPRINT[fr_["value"]]
            L = float(b - a) if unmapped else float(np.clip(b - a, 7.0, L))
            sg = 1.0 if side == "L" else -1.0
            back0 = FILM_SETBACK_M.get(fr_["setback"], 7.0)
            done = False
            for dm, extra in ((0, 0), (0, 2), (0, 4)) if unmapped else ((0, 0), (-6, 0), (6, 0), (0, 3), (-12, 0), (12, 0), (-6, 3), (6, 3), (0, 6)):
                mid = (a + b) / 2 + dm
                if not lo_ + 5 < mid < hi_ - 5:
                    continue
                i = int(np.argmin(np.abs(st - mid)))
                if self.pit_rows[i]:
                    continue
                t_ = np.array([self.te[i], self.tn[i]])
                nrm = sg * np.array([self.le[i], self.ln[i]])
                c0 = np.array([self.pe[i], self.pn[i]]) + nrm * (self.half[i] + max(back0, 1.2) + extra)
                poly = Polygon([c0 - t_ * L / 2, c0 + t_ * L / 2, c0 + t_ * L / 2 + nrm * D, c0 - t_ * L / 2 + nrm * D])
                if len(btree.query(poly.buffer(0.0 if unmapped else 1.0), predicate="intersects")) or \
                        (rtree is not None and len(rtree.query(poly, predicate="intersects"))) or \
                        self.line.distance(poly) < float(self.half[max(i - 15, 0):i + 16].max()) + 1.0:
                    continue
                cls = {"house_semi": "semidetached_house", "terrace": "terrace", "bungalow": "bungalow", "cottage": "house",
                       "house_detached": "detached", "chapel": "chapel"}.get(fr_["value"], "")
                self.buildings.append(({"id": f"film_{int(a)}_{side}", "class": cls, "film_added": True}, poly))
                have.append(place(poly))
                self.film_added.append(dict(station_m=round(mid), side=side, value=fr_["value"], setback=fr_["setback"],
                                            notes=fr_["notes"], source=f"seen ({fr_['film'].replace('video_', 'film ')} {fr_['t']} s); "
                                            "footprint and exact place estimated", e=round(float(c0[0]), 1), n=round(float(c0[1]), 1)))
                done = True
                break
            self.stats["film_buildings_added" if done else "film_buildings_no_room"] = \
                self.stats.get("film_buildings_added" if done else "film_buildings_no_room", 0) + 1

    def _standing(self, i, g):
        """Building i's footprint, or an empty one where it is not drawn (film_style _skip; scenery.skipped_block_edges:
        true = it still blocks the edges in front of it, as 0.24.0)."""
        if self.c.get("skipped_block_edges", False) or not ((getattr(self, "film_style", None) or {}).get(i) or {}).get("_skip"):
            return g
        return Polygon()

    def _fronts_by_hand(self, stage):
        """Houses matched to the film by hand, one row per house (data/building_fronts.csv; Chris, 12 Dec: "match the film
        notes to each house by hand in the data"). The film rows sit 5-15 m along the road from the house they mean, so
        a rule that reads them (_fronts_to_pavement) misses some houses and would pull the wrong ones (Crosby); a row here
        names the mapped footprint (its Overture id, first 8 characters) and what the film shows, frame by frame:
          move   the footprint (and anything joined to it) straight towards or away from the road until its nearest wall
                 stands setback_m from the road edge (not on a drawn pavement), or as far as there is room;
          keep   leave it where the map has it (recorded so the next pass does not move it), optionally with a look;
          square as move, after redrawing the footprint as a rectangle square to the road of its own length and depth,
                 starting at station_from_m when that is earlier (a machine-traced outline with a notch, or metres along
                 from where the film shows one straight wall at the pavement);
          add    a house the map lacks, station_from_m to station_to_m, setback_m from the edge, 8 m deep (stage "add",
                 before film_buildings.apply, which then styles it from the film rows and adds no second one);
          clear  no house added from a film row on that side and stretch (film_buildings, Scenery._film_buildings).
          remove a mapped footprint the films show is not there: by map_id, or with none every mapped footprint on
                 that side and stretch nearer the edge than setback_m (0.19.0; scenery.building_fronts_remove).
        storeys, wall, roof, roof_shape and sign (the name board's look), when given, override the film rows' look; a
        `keep` row may name a house the films added (its id, e.g. film:video_2023:23570:R) to give it its look.
        Stations are lap stations (a section build's
        stations are the map's, about 3 m on at Kirk Michael: matching is by id, adds and clears are +- a few metres).
        SEEN: what stands at the pavement (film, time per row); ESTIMATED: the exact distance and an added footprint.
        Returns how many buildings changed. Each is listed in self.hand_fronts and noted in buildings.csv."""
        path = getattr(self, "work", self.root) / "data/building_fronts.csv"
        if not self.c.get("building_fronts", True) or not path.exists():
            return 0
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
        # a row with enabled false is left out (its stretch as the build before it; 14 Dec, review-v0.25.0 plan 7)
        rows = [r for r in rows if str(r.get("enabled") or "true").strip().lower() != "false"]
        # T-100 (19 Dec): `enabled` may name a scenery switch (config/course.yaml), "!key" the other way round, so a set of
        # rows comes and goes with its switch (fronts_at_pavement_t100: false = the rows left out, as 0.40.3)
        rows = [r for r in rows if str(r.get("enabled") or "").strip().lower() in ("", "true")
                or switch_on(self.c, r.get("enabled"))]
        lo, hi = float(self.st[0]), float(self.st[-1])
        rows = [r for r in rows if lo - 20 <= float(r["station_from_m"]) and float(r["station_to_m"]) <= hi + 20]
        if not hasattr(self, "hand_fronts"):
            self.hand_fronts = []
        tree = cKDTree(np.c_[self.pe, self.pn])
        pw = float(self.c.get("pavement_width_m", 2.0))
        pav = getattr(self, "pav", None)

        def place(g):
            xy = shapely.get_coordinates(g)[:, :2]
            _, j = tree.query(xy)
            lat = (xy[:, 0] - self.pe[j]) * self.le[j] + (xy[:, 1] - self.pn[j]) * self.ln[j]
            k = int(np.argmin(np.abs(lat) - self.half[j]))
            return float(abs(lat[k]) - self.half[j[k]]), int(j[k]), (1.0 if lat[k] > 0 else -1.0)

        def note(i, text):
            self.film_note[i] = (self.film_note.get(i, "") + "; " if self.film_note.get(i) else "") + text

        def look(i, r):
            ov = {}
            if (r.get("storeys") or "").strip():
                ov["storeys"] = float(r["storeys"])
            if (r.get("wall") or "").strip():
                ov.update(wall=r["wall"].strip(), film_walls=[r["wall"].strip()])
            for k_, col_ in (("roof", "roof"), ("roof_shape", "roof_shape"), ("sign_look", "sign")):
                if (r.get(col_) or "").strip():            # review-v16u 3: a roof or a name board the films show
                    ov[k_] = r[col_].strip()
            # a ground floor in another colour (review-v0.27.0 finding 2: the Glencrutchery Road house, navy above a white
            # ground floor); house_types draws the storey below the first floor in it. scenery.two_tone_walls: false =
            # one colour, as 0.27.0
            if (r.get("wall_ground") or "").strip() and self.c.get("two_tone_walls", True):
                ov["wall_ground"] = r["wall_ground"].strip()
            # type glazed_block (review-v0.29.0 finding 10: the long modern brick building at 59,450 R, which _building drew
            # as a two-storey house with sash windows): no house windows, door or stacks; a flat roof behind a grey
            # coping and a band of tall glazed panels along the road front (_glazed_front). scenery.glazed_blocks:
            # false = as 0.30.0
            if (r.get("type") or "").strip() == "glazed_block" and self.c.get("glazed_blocks", True):
                ov.update(glazed=True, windows=False, door=False, chimneys=0, roof_shape="flat", shopfront=False, porch=False,
                          bays=0)
            if ov:
                if not self.film_style.get(i):
                    # no film_buildings style on it: the film rows still style it in _building (kind, look), and the
                    # hand row's look goes on top (a keep row's colour had made a Ramsey terrace a windowless barn)
                    ov["_hand"] = True
                self.film_style[i] = {**(self.film_style.get(i) or {}), **ov}

        def by_id(pref):
            return [i for i, (r_, g) in enumerate(self.buildings) if str(r_.get("id", "")).startswith(pref) and g.geom_type == "Polygon"]
        changed = 0

        def failed(r, why):
            # a hand row that does not place (review-v0.24.0 finding 1: "no room to add 23902-23918 R" only printed, and
            # 0.24.0 shipped with a grass gap where the film shows a terrace). scenery.building_fronts_fail_on_miss
            # (default true) stops the build naming the row; false = print and count, as 0.24.0.
            self.stats["building_fronts_no_room"] = self.stats.get("building_fronts_no_room", 0) + 1
            msg = (f"building_fronts: {r['action']} {r['station_from_m']}-{r['station_to_m']} {r['side']}"
                   f"{' ' + r['map_id'].strip() if (r.get('map_id') or '').strip() else ''}: {why} (data/building_fronts.csv)")
            print("  " + msg, flush=True)
            if self.c.get("building_fronts_fail_on_miss", True):
                raise SystemExit(msg + "; fix the row, or scenery.building_fronts_fail_on_miss: false to build without it")

        if stage == "add":
            # the room test waits for stage "place", after every move, square and remove (review-v0.24.0 finding 1: the
            # stone house at 23,902-23,918 R was refused because the neighbour a68bdc61, which a `move` row sets back,
            # still stood at its map place). Here only a mapped footprint no row moves or drops refuses an add.
            gone = tuple(p for p in ((r.get("map_id") or "").strip() for r in rows
                                     if r["action"] in ("remove", "move", "square")) if p)
            for r in rows:
                if r["action"] != "add":
                    continue
                a, b, side = float(r["station_from_m"]), float(r["station_to_m"]), r["side"]
                i = int(np.argmin(np.abs(self.st - (a + b) / 2)))
                sg = 1.0 if side == "L" else -1.0
                t_ = np.array([self.te[i], self.tn[i]])
                nrm = sg * np.array([self.le[i], self.ln[i]])
                back = max(float(r["setback_m"] or 2.0), pw + 0.3 if pav is not None and pav[i, 0 if side == "L" else 1] else 0.5)
                c0 = np.array([self.pe[i], self.pn[i]]) + nrm * (self.half[i] + back)
                # depth_m (review-v0.27.0 finding 2: the long low building behind the Grandstand car park); blank = 8 m
                L, D = b - a, float((r.get("depth_m") or "").strip() or 8.0)
                poly = Polygon([c0 - t_ * L / 2, c0 + t_ * L / 2, c0 + t_ * L / 2 + nrm * D, c0 - t_ * L / 2 + nrm * D])
                d_now, _, _ = place(poly)
                if d_now < back - 0.3:                  # the road bends towards it: step back by what it lacks
                    poly = shapely.affinity.translate(poly, *(nrm * (back - d_now)))
                # a house added from a film row on the same spot gives way to this one (dropped in stage "place")
                self._hand_replaces = getattr(self, "_hand_replaces", set()) | {
                    str(r_.get("id")) for r_, g in self.buildings if r_.get("film_added") and g.intersects(poly.buffer(1.0))}
                if any(g.intersects(poly.buffer(-0.2)) for r_, g in self.buildings
                       if g.geom_type in ("Polygon", "MultiPolygon") and not r_.get("film_added")
                       and not (gone and str(r_.get("id", "")).startswith(gone))):
                    failed(r, "no room to add (a mapped building no row moves stands there)")
                    continue
                self.buildings.append(({"id": f"hand_{int(a)}_{side}", "class": "house", "film_added": True, "hand": r}, poly))
                self.hand_fronts.append(dict(station_m=round((a + b) / 2), side=side, action="add", was_m="", now_m=round(place(poly)[0], 1)))
                changed += 1
            return changed
        # stage "place": after film_buildings.apply (which resets film_style)
        for i, (r_, g) in enumerate(self.buildings):
            if not r_.get("hand") and str(r_.get("id")) in getattr(self, "_hand_replaces", set()):
                self.film_style[i] = {"_skip": True}
                changed += 1
            if r_.get("hand"):
                if not (self.film_style.get(i) or {}).get("kind"):
                    # no film row styled it (only a low-confidence row, or none): a house with windows, not the rule's
                    # windowless barn (Glencrutchery Road 60,272 L, 13 Dec)
                    self.film_style[i] = {**(self.film_style.get(i) or {}), "kind": "detached", "windows": True,
                                          "door": True, "chimneys": 1}
                look(i, r_["hand"])
                note(i, f"added by hand (data/building_fronts.csv; film {r_['hand']['film'].replace('video_', '')} {r_['hand']['t_s']} s)")
        for r in rows:
            act, side = r["action"], r["side"]
            a, b = float(r["station_from_m"]), float(r["station_to_m"])
            src = f"film {r['film'].replace('video_', '')} {r['t_s']} s"
            if act == "clear":
                for i, (r_, g) in enumerate(self.buildings):
                    if not r_.get("film_added") or r_.get("hand") or g.geom_type != "Polygon":
                        continue
                    c = g.centroid
                    j = int(tree.query([c.x, c.y])[1])
                    sd = "L" if (c.x - self.pe[j]) * self.le[j] + (c.y - self.pn[j]) * self.ln[j] > 0 else "R"
                    if sd == side and a - 3 <= self.st[j] <= b + 3:
                        self.film_style[i] = {"_skip": True}
                        self.hand_fronts.append(dict(station_m=round(float(self.st[j])), side=side, action="clear", was_m="", now_m=""))
                        changed += 1
                continue
            if act == "remove":
                # 0.19.0 (review-v0.18.0 finding 8): a mapped footprint the films show is not there (Creg-ny-Baa
                # 55,373 L). By map_id, or with no id every mapped (not film- or hand-added, not landmark) footprint
                # whose nearest point is on that side within station_from_m..station_to_m and nearer the edge than
                # setback_m. scenery.building_fronts_remove: false = as 0.18.0.
                if not self.c.get("building_fronts_remove", True):
                    continue
                pref = (r.get("map_id") or "").strip()
                for i, (r_, g) in enumerate(self.buildings):
                    if r_.get("film_added") or g.geom_type != "Polygon" or (self.film_style.get(i) or {}).get("_skip"):
                        continue
                    if pref:
                        if not str(r_.get("id", "")).startswith(pref):
                            continue
                    else:
                        d0, _, sg0 = place(g)
                        jc = int(tree.query([g.centroid.x, g.centroid.y])[1])     # the footprint's station, as clear
                        if ("L" if sg0 > 0 else "R") != side or not (a - 3 <= self.st[jc] <= b + 3) \
                                or d0 > float(r.get("setback_m") or 8.0):
                            continue
                    if self.landmarks.for_building(i):
                        continue
                    self.film_style[i] = {"_skip": True}
                    print(f"  building_fronts: removed {r_.get('id')} ({a:.0f} {side}, {g.area:.0f} m2; {src})", flush=True)
                    self.hand_fronts.append(dict(station_m=round((a + b) / 2), side=side, action="remove", was_m="", now_m=""))
                    changed += 1
                continue
            if act not in ("move", "keep", "square"):
                continue
            hits = by_id(r["map_id"].strip())
            if not hits:
                print(f"  building_fronts: {r['map_id']} ({a:.0f} {side}) not in this section's map", flush=True)
                continue
            i = hits[0]
            look(i, r)
            if act == "square":
                # an irregular machine-traced footprint (a notch on the road side) whose film shows one straight wall at
                # the pavement: redrawn as a rectangle square to the road over the footprint's own length and depth,
                # then moved like `move` (Kirk Michael chapel, 13 Dec)
                g0 = self.buildings[i][1]
                xy = shapely.get_coordinates(g0)[:, :2]
                _, j0 = tree.query(xy.mean(0))
                t0 = np.array([self.te[j0], self.tn[j0]])
                n0 = np.array([self.le[j0], self.ln[j0]])
                al, ac = (xy - xy.mean(0)) @ t0, (xy - xy.mean(0)) @ n0
                # ... of its own length, starting at the row's first station when that is earlier (a machine-traced outline
                # can sit metres along from the wall the film shows), drawn straight at its set-back and cut 0.5 m clear of
                # the neighbours already there
                ends = [float((np.array([self.pe[k], self.pn[k]]) - xy.mean(0)) @ t0)
                        for k in (int(np.argmin(np.abs(self.st - a))), int(np.argmin(np.abs(self.st - b))))]
                lo = min(al.min(), ends[0])
                hi = lo + float(al.max() - al.min())
                d0, j1, sg0 = place(g0)
                target = max(float(r["setback_m"]), pw + 0.3 if pav is not None and pav[j1, 0 if sg0 > 0 else 1] else 0.5)
                nn = n0 * (1.0 if float((xy.mean(0) - np.array([self.pe[j0], self.pn[j0]])) @ n0) > 0 else -1.0)
                near = float(((xy - np.array([self.pe[j0], self.pn[j0]])) @ nn).min())    # nearest point's offset now
                depth = float(ac.max() - ac.min())
                if (r.get("depth_m") or "").strip() and self.c.get("building_fronts_film_size", True):
                    # sized from the film (review-v0.30.0 finding 4: Bray Hill's grey hut, 918 L, drawn from the map's
                    # 136 m2 footprint, loomed as a bungalow where the film, 2023 31.02 s, shows a small shelter): with
                    # depth_m the rectangle is station_from_m to station_to_m long and depth_m deep.
                    # scenery.building_fronts_film_size: false = its own length and depth, as 0.30.0
                    lo, hi = sorted(ends)
                    depth = float(r["depth_m"])
                c0 = xy.mean(0) + t0 * (lo + hi) / 2 - nn * float((xy.mean(0) - np.array([self.pe[j0], self.pn[j0]])) @ nn)
                c0 = c0 + nn * (near - d0 + target + depth / 2)
                hl, hd = (hi - lo) / 2, depth / 2
                sq = Polygon([c0 - t0 * hl - nn * hd, c0 + t0 * hl - nn * hd, c0 + t0 * hl + nn * hd, c0 - t0 * hl + nn * hd])
                nb = [g for k, (_, g) in enumerate(self.buildings) if k != i and g.geom_type == "Polygon"
                      and not (self.film_style.get(k) or {}).get("_skip") and g.intersects(sq.buffer(0.5))]
                if nb:
                    cut = sq.difference(unary_union(nb).buffer(0.5))
                    sq = max(getattr(cut, "geoms", [cut]), key=lambda x: x.area) if not cut.is_empty else g0
                self.buildings[i] = (self.buildings[i][0], sq)
                now = place(sq)[0]
                note(i, f"footprint squared to the road by hand, {2 * hl:.1f} x {depth:.1f} m, {d0:.1f} -> {now:.1f} m from the edge ({src})")
                self.hand_fronts.append(dict(station_m=round((a + b) / 2), side=side, action="square", was_m=round(d0, 1), now_m=round(now, 1)))
                changed += 1
                continue
            if act == "keep":
                note(i, f"left where the map has it by hand ({src})")
                continue
            d, j, sg = place(self.buildings[i][1])
            col = 0 if sg > 0 else 1
            target = max(float(r["setback_m"]), pw + 0.3 if pav is not None and pav[j, col] else 0.5)
            if abs(d - target) < 0.3:                  # already there (moved with the house it is joined to)
                note(i, f"at {d:.1f} m from the edge by hand ({src})")
                continue
            vec = sg * np.array([self.le[j], self.ln[j]])
            # the houses joined to it (a pair, a back extension) move with it
            grp, todo = {i}, [i]
            while todo:
                k0 = todo.pop()
                for k, (rk, gk) in enumerate(self.buildings):
                    # a house added by hand stands where its own row puts it (a68bdc61 had dragged the stone house
                    # added beside it back with it)
                    if k not in grp and gk.geom_type == "Polygon" and not rk.get("hand") \
                            and gk.intersects(self.buildings[k0][1].buffer(0.3)):
                        grp.add(k)
                        todo.append(k)
            others = [g for k, (_, g) in enumerate(self.buildings) if k not in grp and g.geom_type == "Polygon"
                      and not (self.film_style.get(k) or {}).get("_skip")]
            ot = shapely.STRtree(others) if others else None
            shift = d - target                         # > 0 towards the road, < 0 away from it
            new = None
            for f_ in np.arange(1.0, 0.0, -0.1):
                sh_ = shift * f_
                cand = {k: shapely.affinity.translate(self.buildings[k][1], *(-vec * sh_)) for k in grp}
                if ot is not None and sh_ > 0:
                    hit = {k: [others[h] for h in ot.query(g_.buffer(0.2), predicate="intersects")] for k, g_ in cand.items()}
                    if any(hit.values()) and f_ == 1.0:
                        # a neighbour already at the pavement overlaps the back of the moved footprint (a terrace traced
                        # as one block wrapping round it): the overlap is cut away if most of the footprint is left
                        cut = {k: (cand[k].difference(unary_union(h).buffer(0.3)) if h else cand[k]) for k, h in hit.items()}
                        cut = {k: (max(getattr(c_, "geoms", [c_]), key=lambda x: x.area) if not c_.is_empty else c_) for k, c_ in cut.items()}
                        if all(not c_.is_empty and c_.geom_type == "Polygon" and c_.area >= 0.7 * cand[k].area for k, c_ in cut.items()):
                            new, shift = cut, sh_
                            break
                    if any(hit.values()):
                        continue
                new, shift = cand, sh_
                break
            if new is None or abs(shift) < 0.2:
                note(i, f"not moved by hand: no room ({src})")
                failed(r, f"no room to move it ({d:.1f} m from the edge, wanted {target:.1f})")
                continue
            for k, g_ in new.items():
                self.buildings[k] = (self.buildings[k][0], g_)
            now = place(self.buildings[i][1])[0]
            note(i, f"moved {shift:+.1f} m by hand to {now:.1f} m from the edge (data/building_fronts.csv; {src})")
            self.hand_fronts.append(dict(station_m=round((a + b) / 2), side=side, action="move", was_m=round(d, 1), now_m=round(now, 1)))
            changed += 1
        # the room test for the adds, now every move, square and remove is done: a neighbour still overlapping an added
        # house is cut 0.3 m clear of it when that leaves most of it (a terrace's party wall), else the row fails
        for i, (r_, g) in enumerate(self.buildings):
            if not r_.get("hand") or (self.film_style.get(i) or {}).get("_skip"):
                continue
            nb = [gk for k, (rk, gk) in enumerate(self.buildings) if k != i and gk.geom_type == "Polygon"
                  and not (self.film_style.get(k) or {}).get("_skip") and gk.intersects(g.buffer(-0.2))]
            if not nb:
                continue
            cut = g.difference(unary_union(nb).buffer(0.3))
            cut = max(getattr(cut, "geoms", [cut]), key=lambda x: x.area) if not cut.is_empty else cut
            if cut.is_empty or cut.geom_type != "Polygon" or cut.area < 0.7 * g.area:
                self.film_style[i] = {"_skip": True}
                failed(r_["hand"], f"no room to add after the moves ({0 if cut.is_empty else cut.area:.0f} of {g.area:.0f} m2 clear)")
                continue
            self.buildings[i] = (r_, cut)
            note(i, f"cut {g.area - cut.area:.0f} m2 clear of the house beside it")
        self.stats["building_fronts"] = len(self.hand_fronts)
        if self.hand_fronts:
            print("building fronts by hand: " + ", ".join(f"{m['station_m']} {m['side']} {m['action']} {m['was_m']}->{m['now_m']}"
                                                          for m in self.hand_fronts), flush=True)
        return changed

    def _fronts_to_pavement(self):
        """A house the films show at the pavement stands there (Chris, 12 Dec; villages pass). The map has some of them
        4 to 14 m back (a footprint traced off a roof, a road line a few metres out), and the gap was then filled by a
        garden wall the film does not have. A mapped house is moved, footprint and all, straight towards the road when
          - a film `building` row beside it (the best of those that do) gives a set-back of 0, 1 or 2, or none (SEEN),
          - the best film `edge` row is `building_front` at 0-2 m over half its length (two thirds if its row gives no
            set-back), read in 2 m cells, and the row covers half of it or lies on it (SEEN: its wall is the edge),
          - no other building on that side stands nearer the road along its span (that one is then the film's), and
          - the moved footprint touches no other building and no side road.
        It stops at the back of the pavement (or the row's set-back, if larger), or as far short of that as there is room,
        if that is a metre or more. ESTIMATED: the exact distance. Each skip is counted by reason in
        stats fronts_to_pavement_skipped (FRONTS_DEBUG=1 prints each one; review-v16s 3.1: the rule moved one house).
        Returns how many moved; each is noted in buildings.csv and listed in self.fronts_moved."""
        self.fronts_moved = []
        path = getattr(self, "work", self.root) / "data/roadside_survey.csv"
        if not self.c.get("fronts_to_pavement", True) or not path.exists() or not getattr(self, "film_rows", None):
            return 0
        rank = with_car2022({("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3,
                             ("video_harrison", "med"): 2, ("video_2023", "low"): 1})
        best = {}
        for r in csv.DictReader(path.open(encoding="utf-8")):
            q = rank.get((r["film"], r["confidence"]), 0)
            if r["kind"] != "edge" or not q or r["value"] not in SURVEY_EDGE:
                continue
            try:
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            except ValueError:
                continue
            for side in ("L", "R") if r["side"] in ("B", "both") else (r["side"],):
                for c2 in range(int(a // 2), int(np.ceil(b / 2))):     # 2 m cells: a 10 m cell went to whichever
                    if q > best.get((side, c2), (0,))[0]:              # row ended in it first (review-v16s 3.1)
                        best[(side, c2)] = (q, r["value"], (r.get("setback") or "").strip())
        tree = cKDTree(np.c_[self.pe, self.pn])

        def front_share(side, s0, s1):
            """Share of the stations s0..s1 whose best film edge row is a building front at 0-2 m (SEEN)."""
            got = 0.0
            for c in range(int(s0 // 2), int(s1 // 2) + 1):
                v = best.get((side, c))
                if v and v[1] == "building_front" and v[2] in ("0", "1", "2", ""):
                    got += max(0.0, min(s1, c * 2 + 2) - max(s0, c * 2))
            return got / max(s1 - s0, 1.0)

        def kerb_row(side, s0, s1):
            """The best film building row beside s0..s1 (same side, within 8 m) that puts its front at 0-2 m, or
            None. Not house_types.film_row's pick: that is the nearest-centred row, and a set-back row beside it
            (a garden, a yard) hid the row of the house at the kerb (review-v16s 3.1: Barregarrow 20,916 m L)."""
            rows_ = [r_ for r_ in self.film_rows if r_["side"] == side and s1 >= r_["a"] - 8 and s0 <= r_["b"] + 8 and
                     r_["value"] in house_types.VALUE_TYPE and r_["setback"] in ("0", "1", "2", "")]
            return max(rows_, key=lambda r_: (r_["q"], min(s1, r_["b"]) - max(s0, r_["a"])), default=None)

        def place(g):
            xy = np.asarray(g.exterior.coords)[:, :2]
            _, j = tree.query(xy)
            lat = (xy[:, 0] - self.pe[j]) * self.le[j] + (xy[:, 1] - self.pn[j]) * self.ln[j]
            k = int(np.argmin(np.abs(lat) - self.half[j]))
            return (float(self.st[j].min()), float(self.st[j].max()), "L" if lat[k] > 0 else "R",
                    float(abs(lat[k]) - self.half[j[k]]), int(j[k]))
        polys = [(i, g) for i, (_, g) in enumerate(self.buildings) if g.geom_type == "Polygon" and g.area >= 4.0]
        info = {i: place(g) for i, g in polys}
        bt = shapely.STRtree([g for _, g in polys])
        on_route = self.line.buffer(2.5)
        roads = [g for r_, g in self.segments if g.length >= 4 and on_route.intersection(g).length < 0.8 * g.length]
        rt = shapely.STRtree(roads) if roads else None
        pw = float(self.c.get("pavement_width_m", 1.8))
        pav = getattr(self, "pav", None)
        pos = {i: k for k, (i, _) in enumerate(polys)}
        done = set()
        skipped = {}
        dbg = os.environ.get("FRONTS_DEBUG")

        def skip(why, i_=None):
            skipped[why] = skipped.get(why, 0) + 1
            if dbg and i_ is not None:
                print(f"  fronts skip {info[i_][0]:.0f}-{info[i_][1]:.0f} {info[i_][2]} d={info[i_][3]:.1f}: {why}", flush=True)
        for i, g in polys:
            s0, s1, side, d, jn = info[i]
            if i in done or not 4.0 < d <= 14.0:
                continue
            if g.area < 30.0 or self.landmarks.for_building(i) or (self.film_style.get(i) or {}).get("_skip"):
                skip("small, landmark or skipped", i)
                if dbg:
                    print(f"    area {g.area:.0f} landmark {bool(self.landmarks.for_building(i))} style-skip {bool((self.film_style.get(i) or {}).get('_skip'))}")
                continue
            # a building row with no set-back counts where the edge rows say building front (review-v16s 3.1)
            row = kerb_row(side, s0, s1)
            if row is None:
                if dbg:
                    skip("no film row at 0-2 m", i)
                continue
            # the houses joined to it (a terrace, a pair, its own back extension) move with it
            grp, todo = {i}, [i]
            while todo:
                k0 = todo.pop()
                for k in bt.query(polys[pos[k0]][1].buffer(0.3), predicate="intersects"):
                    if polys[k][0] not in grp:
                        grp.add(polys[k][0])
                        todo.append(polys[k][0])
            if any(info[k][3] < d - 0.05 or info[k][2] != side or self.landmarks.for_building(k) for k in grp):
                skip("not the front of its group", i)
                continue                            # it is not the front of its group, or the group holds a landmark
            # half its length in metres (review-v16s 3.1: two thirds of its 10 m cells failed a house whose span
            # brushed the next row's cell, Kirk Michael 23,546-23,556 m R)
            need = 0.5 if row["setback"] in ("0", "1", "2") else 0.67
            if front_share(side, s0, s1) < need:
                skip("edge cells not building_front", i)
                continue
            # the row is this house's: it covers at least half of the house's length (Crosby 6,306 m L: a 47 m2 footprint
            # 3 m inside the next cottage's row was pulled to the kerb of a yard the 2023 film shows open at 145.9 s)
            # (or the row lies on it: a shop block longer than its row, Crosby 6,544-6,572 m L, review-v16s 3.1)
            if min(s1, row["b"]) - max(s0, row["a"]) < 0.5 * min(s1 - s0, row["b"] - row["a"]):
                skip("row covers under half", i)
                continue
            if any(k not in grp and v[2] == side and v[1] >= s0 - 2.0 and v[0] <= s1 + 2.0 and v[3] < d - 2.0 for k, v in info.items()):
                skip("another building nearer the road", i)
                continue
            col = 0 if side == "L" else 1
            target = max(SURVEY_SETBACK.get(row["setback"], 1.0), pw + 0.3 if pav is not None and pav[jn, col] else 0.5)
            sg = -1.0 if side == "L" else 1.0
            vec = sg * np.array([self.le[jn], self.ln[jn]])
            shift, moved = d - target, None
            for _ in range(3):
                if shift < 1.0:
                    break
                cand = shapely.affinity.translate(g, vec[0] * shift, vec[1] * shift)
                short = target - place(cand)[3]
                if short > 0.05:
                    shift -= short + 0.05          # the road bends towards it: stop that much sooner
                    continue
                moved = cand
                break
            if moved is None:
                skip("road bends in", i)
                continue
            # all the way if there is room, else as far as there is (a house in front, a side road beside it: review-v16s
            # 3.1, Kirk Michael), so long as it moves a metre; the buildings already moved stand where they now are
            others = [self.buildings[k][1] for k in range(len(self.buildings)) if k not in grp and
                      self.buildings[k][1].geom_type == "Polygon" and info.get(k, (0, 0, side))[2] == side]
            ot = shapely.STRtree(others) if others else None
            new = None
            for f_ in np.arange(1.0, 0.0, -0.1):
                sh_ = shift * f_
                if sh_ < 1.0:
                    break
                cand_ = {k: shapely.affinity.translate(polys[pos[k]][1], vec[0] * sh_, vec[1] * sh_) for k in grp}
                if (ot is not None and any(len(ot.query(g_.buffer(0.2), predicate="intersects")) for g_ in cand_.values())) or \
                        (rt is not None and any(len(rt.query(g_.buffer(2.0), predicate="intersects")) for g_ in cand_.values())):
                    continue
                new, shift = cand_, sh_
                break
            if new is None:
                self.stats["fronts_to_pavement_no_room"] = self.stats.get("fronts_to_pavement_no_room", 0) + 1
                skip("no room (building or side road)", i)
                continue
            for k, g_ in new.items():
                self.buildings[k] = (self.buildings[k][0], g_)
                info[k] = place(g_)
                done.add(k)
            note = f"moved {shift:.1f} m to the pavement line (film {row['film'].replace('video_', '')} {row['t']} s: set-back {row['setback']}, edge building_front)"
            self.film_note[i] = (self.film_note.get(i, "") + "; " if self.film_note.get(i) else "") + note
            self.fronts_moved.append(dict(station_m=round((s0 + s1) / 2), side=side, was_m=round(d, 1), now_m=round(info[i][3], 1),
                                          notes=row["notes"][:80]))
        self.stats["fronts_to_pavement"] = len(self.fronts_moved)
        self.stats["fronts_to_pavement_skipped"] = skipped
        if self.fronts_moved:
            print("fronts to the pavement: " + ", ".join(f"{m['station_m']} {m['side']} {m['was_m']}->{m['now_m']} m" for m in self.fronts_moved), flush=True)
        return len(self.fronts_moved)

    def _film_style(self, poly, base_kind):
        """Style override for one building from the film row that covers its station and side (see _film_buildings),
        or None. The best row wins (2023 high first), then the nearest in station; a row logged at the kerb (set-back
        0 to 2) is not given to a building more than 14 m back."""
        if not getattr(self, "film_rows", None) or base_kind in ("church", "industrial", "outbuilding"):
            return None
        if not hasattr(self, "_fb_tree"):
            self._fb_tree = cKDTree(np.c_[self.pe, self.pn])
        ext = np.asarray(poly.exterior.coords)[:, :2]
        _, i = self._fb_tree.query(ext)
        o = (ext[:, 0] - self.pe[i]) * self.le[i] + (ext[:, 1] - self.pn[i]) * self.ln[i]
        k = int(np.argmin(np.abs(o) - self.half[i]))
        dist, side = float(abs(o[k]) - self.half[i[k]]), "L" if o[k] > 0 else "R"
        if dist > 45:
            return None
        s0, s1 = float(self.st[i].min()), float(self.st[i].max())
        sm = float(self.st[i[k]])
        best = None
        for fr_ in self.film_rows:
            if fr_["side"] != side or s1 < fr_["a"] - 8 or s0 > fr_["b"] + 8:
                continue
            if fr_["setback"] in ("0", "1", "2") and dist > 14:
                continue
            if fr_["value"] in ("campsite", "caravan_site", "church", "industrial", "petrol_station", "ruin"):
                continue
            own = getattr(self, "film_single", {}).get((fr_["film"], fr_["a"], fr_["b"], fr_["side"], fr_["value"]))
            if own is not None and own != (round(float(poly.centroid.x), 1), round(float(poly.centroid.y), 1)):
                continue                          # a one-building row that film_buildings.apply gave to another footprint
            fs = film_building_style(fr_["value"], fr_["notes"])
            if not fs:
                continue
            if fs.get("kind") and base_kind in ("pub", "shop"):
                fs.pop("kind")                    # the map's pub or shop stays one; the film row gives its colours
            key = (fr_["q"], -abs(sm - (fr_["a"] + fr_["b"]) / 2))
            if best is None or key > best[0]:
                best = (key, fs, fr_)
        if best is None:
            return None
        fs = dict(best[1])
        if len(fs.get("film_walls") or []) > 1 and fs.get("kind") != "terrace":
            # "cream and white semis": each building one of the colours the row names
            w = fs["film_walls"][int(rng_for(("filmwall", round(float(poly.centroid.x)), round(float(poly.centroid.y)))).integers(len(fs["film_walls"])))]
            fs["wall"] = w
            fs["chimney"] = "chimney_stone" if w.startswith("stone") else ("chimney_brick" if w.startswith("brick") else "chimney_render")
        if _styles_paint_on():
            fs = self._paint_t137(fs, best[2], poly)       # T-137: the row's colour on one building (styles.paint_units)
        fs["film_source"] = f"film:{best[2]['film'].replace('video_', '')}@{best[2]['t']}s"
        return fs

    def _paint_t137(self, fs, fr_, poly):
        """T-137 (scenery.paint_t137): a film row read here (not by film_buildings.apply) that names a paint colour gives
        it to one building, the one nearest the road of those the row covers that no other route styles; the others take
        the row's white, cream, stone or brick, or the rule's look if it names none (film_buildings.paint_one_per_row)."""
        import film_buildings as _fb
        import styles as _st
        fs["film_plural"] = bool(_fb.PLURAL.search(fr_.get("notes", "")))
        walls = list(fs.get("film_walls") or ([fs["wall"]] if fs.get("wall") else []))
        cols = [w for w in walls if _st.is_paint_colour(w)]
        if not cols or not self.c["paint_t137"].get("one_per_row", True):
            return fs
        key = (fr_["film"], fr_["a"], fr_["b"], fr_["side"], fr_["value"])
        keepers = self.__dict__.setdefault("_paint_keepers", {})
        if key not in keepers:
            near = None
            for j, (_, g) in enumerate(self.buildings):
                if j in self.film_style or (self.landmarks.for_building(j) if getattr(self, "landmarks", None) else None):
                    continue
                for pg in ([g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))):
                    ext = np.asarray(pg.exterior.coords)[:, :2]
                    _, i = self._fb_tree.query(ext)
                    o = (ext[:, 0] - self.pe[i]) * self.le[i] + (ext[:, 1] - self.pn[i]) * self.ln[i]
                    k = int(np.argmin(np.abs(o) - self.half[i]))
                    d = float(abs(o[k]) - self.half[i[k]])
                    if ("L" if o[k] > 0 else "R") != fr_["side"] or d > 45 or \
                            float(self.st[i].max()) < fr_["a"] - 8 or float(self.st[i].min()) > fr_["b"] + 8:
                        continue
                    if near is None or (pg.area < 45.0, d) < near[0]:     # the house before its shed, then the nearest
                        near = ((pg.area < 45.0, d), (round(float(pg.centroid.x), 1), round(float(pg.centroid.y), 1)))
            keepers[key] = near[1] if near else None
        if keepers[key] == (round(float(poly.centroid.x), 1), round(float(poly.centroid.y), 1)):
            self.stats["paint_t137_rowb_kept"] = self.stats.get("paint_t137_rowb_kept", 0) + 1
            return fs
        plain = [w for w in walls if not _st.is_paint_colour(w)]
        if plain and fs["film_plural"]:
            fs["wall"] = fs["wall"] if fs.get("wall") in plain else plain[0]
            fs["film_walls"] = plain
            fs["chimney"] = "chimney_stone" if fs["wall"].startswith("stone") else (
                "chimney_brick" if fs["wall"].startswith("brick") else "chimney_render")
        elif _st.paint_other(("rowb", round(float(poly.centroid.x), 1), round(float(poly.centroid.y), 1))):
            fs["wall"] = _st.paint_other(("rowb", round(float(poly.centroid.x), 1), round(float(poly.centroid.y), 1)))
            fs["film_walls"] = [fs["wall"]]                         # T-137: white or cream, as the films show the rest
            fs["chimney"] = "chimney_render"
        else:
            for k_ in ("wall", "film_walls", "chimney"):
                fs.pop(k_, None)
        self.stats["paint_t137_rowb_plain"] = self.stats.get("paint_t137_rowb_plain", 0) + 1
        return fs

    def _building_facts(self, r, poly, idx):
        """What the map says about one building, plus its surroundings (for styles.building_style)."""
        c = poly.centroid
        rect = poly.minimum_rotated_rectangle
        cc = np.asarray(rect.exterior.coords)[:4]
        l1, l2 = np.linalg.norm(cc[1] - cc[0]), np.linalg.norm(cc[2] - cc[1])
        shared = 0
        for j in self._btree.query(poly.buffer(0.4)):
            if j != idx and self._bpolys[j].distance(poly) < 0.4:
                shared += 1
        density = len(self._ctree.query_ball_point([c.x, c.y], 60.0))
        lu = ""
        for j in self._lutree.query(c, predicate="within"):
            lu = self._lu[j][0]
            break
        poi = ""
        for j in self._ptree.query(poly.buffer(3.0), predicate="contains"):
            cat = self._pl[j][0]
            if cat:
                poi = cat
                break
        return dict(id=r.get("id") or idx, cls=r.get("class") or "", subtype=r.get("subtype") or "", area=poly.area,
                    rect_fill=poly.area / max(rect.area, 1e-6), aspect=max(l1, l2) / max(min(l1, l2), 0.1),
                    shared=shared, density=density, landuse=lu, poi=poi, num_floors=r.get("num_floors"),
                    roof_shape=r.get("roof_shape"), roof_color=r.get("roof_color"), roof_material=r.get("roof_material"),
                    facade_color=r.get("facade_color"), facade_material=r.get("facade_material"),
                    barn_fix_t120=bool(self.c.get("barn_fix_t120", False)))

    def _petrol_brand(self, station, side, cx, cy, surface):
        """The brand of the filling station whose canopy stands at lap station `station` on `side` (config/course.yaml
        scenery.petrol_brands: sites by stations and side, brands by name; 14 Dec 2026, Chris has the permission of
        EVF and Manx Petroleum), with the road's direction and distance from the canopy centre for its totem. None where
        no site matches or the switch is off (as 0.27.0: plain white canopy, coloured stripe)."""
        pb = self.c.get("petrol_brands") or {}
        if not pb.get("enabled", False):
            return None
        for site in pb.get("sites") or []:
            a, b = (float(v) for v in site["at"])
            if site.get("side", side) == side and a <= float(station) <= b:
                br = dict((pb.get("brands") or {}).get(site["brand"]) or {})
                if not br:
                    return None
                k, o, _ = surface.station_offset(np.array([cx]), np.array([cy]))
                k, o = int(k[0]), float(o[0])
                lft = np.array([self.le[k], self.ln[k]])
                br["road"] = -lft if o > 0 else lft
                br["road_m"] = abs(o) - float(self.half[k])
                self.stats.setdefault("petrol_brands", []).append(f"{float(station):.0f} {side} {site['brand']}")
                return br
        return None

    def _brand_signs(self, lay, brand, ring, top, to_road, road_dir, cx, cy, P):
        """Painted fascia signs (one advert slot's artwork, 4:1 per print) on the walls a driver sees:
        the wall facing the road and the end wall facing oncoming traffic. brand: slot (e.g. ad_02), or
        {slot, height_m (sign centre below the eave, default 1.0), sign_h_m (default 1.5), faces: [road, oncoming]}."""
        b = brand if isinstance(brand, dict) else {"slot": brand}
        slot, faces = b["slot"], b.get("faces", ["road", "oncoming"])
        drop = float(b.get("height_m", 1.0))
        want = {"road": to_road, "oncoming": -road_dir}
        n = len(ring)
        for face in faces:
            best = None
            for k in range(n):
                a, c = ring[k], ring[(k + 1) % n]
                ln = float(np.linalg.norm(c - a))
                if ln < 4.6:
                    continue
                out = np.array([c[1] - a[1], -(c[0] - a[0])]) / ln
                score = float(np.dot(out, want[face]))
                if score > 0.5 and (best is None or score * min(ln, 12) > best[0]):
                    best = (score * min(ln, 12), k, a, c, ln, out)
            if best is None:
                continue
            _, k, a, c, ln, out = best
            t = (c - a) / ln
            hgt = float(b.get("sign_h_m", 1.5))
            prints = max(1, min(2, int((ln - 1.0) // (4 * hgt))))
            if ln - 1.0 < 4 * hgt:
                hgt = (ln - 1.0) / 4
            w = 4 * hgt * prints
            mid = a + t * ln / 2 + out * 0.06
            d = np.array([mid - t * w / 2, mid + t * w / 2])
            zt = min(float(top[k]), float(top[(k + 1) % n])) - drop + hgt / 2
            adverts.board_strip(lay, "Buildings", slot, d, np.full(2, zt - hgt), np.full(2, zt), np.array([out, out]), P, cx, cy,
                                u_scale=1.0 / hgt)

    @staticmethod
    def _marquee_modules(poly, module_m):
        """A long footprint cut across its long side into modules about module_m long (scenery.marquees): a row of
        marquees, each its own peaked roof, where the map has one outline round the row."""
        mr_ = shapely.minimum_rotated_rectangle(poly)
        c_ = np.asarray(mr_.exterior.coords)[:4, :2]
        e1, e2 = c_[1] - c_[0], c_[2] - c_[1]
        ax, ln = (e1, float(np.linalg.norm(e1))) if np.linalg.norm(e1) >= np.linalg.norm(e2) else (e2, float(np.linalg.norm(e2)))
        cr = e2 if ax is e1 else e1
        n = max(1, int(round(ln / max(module_m, 1.0))))
        if n == 1:
            return [poly]
        u = ax / ln
        o = c_[0] if ax is e1 else c_[1]
        out = []
        for k in range(n):
            a0, a1 = o + u * ln * k / n + u * 0.15, o + u * ln * (k + 1) / n - u * 0.15     # 0.3 m between marquees
            strip = Polygon([a0 - cr * 0.1, a1 - cr * 0.1, a1 + cr * 1.1, a0 + cr * 1.1])
            piece = poly.intersection(strip)
            piece = max(getattr(piece, "geoms", [piece]), key=lambda g_: g_.area) if not piece.is_empty else piece
            if not piece.is_empty and piece.geom_type == "Polygon" and piece.area >= 4.0:
                out.append(shapely.simplify(piece, 0.05))
        return out or [poly]

    def _glazed_front(self, lay, st_, ext, to_road, top_ground, eave, cx, cy, P):
        """A modern block's road fronts (building_fronts type glazed_block): tall glazed panels in pairs between brick
        piers on every wall facing the road, and a grey metal coping round the flat roof's edge. SEEN 2023 onboard
        1225.8 s and 2025 1014.4 s (59,450 R): a long brick building, one row of tall windows about 1 m up, plain brick
        above, a grey coping. ESTIMATED: panel 1.3 m wide x 2.6 m, piers 1.1 m, sill 0.9 m, coping 0.3 m."""
        g = self.c.get("glazed_block") or {}
        pw, ph, sill, pier = (float(g.get(k, d)) for k, d in (("panel_w_m", 1.3), ("panel_h_m", 2.6), ("sill_m", 0.9), ("pier_m", 1.1)))
        win_uv = window_uv(str(g.get("style", "modern_dark")))
        per_bay, fascia = 2, None
        g2 = self.c.get("glazed_block_film") or {}
        if g2.get("enabled", False):
            # review-v0.31.0 section 2.1: the film's panels are about 3 m wide, one between each narrow pier, from about
            # 1 m up to just under the fascia (2023 1225.8 s, 2025 1014.4 s); the 1.3 m pairs read as a row of windows
            pw, pier, sill = float(g2.get("panel_w_m", 3.0)), float(g2.get("pier_m", 0.45)), float(g2.get("sill_m", sill))
            per_bay, fascia = 1, float(g2.get("under_fascia_m", 0.4))
        n_p = 0
        for k in range(len(ext)):
            a, b = ext[k], ext[(k + 1) % len(ext)]
            ln = float(np.linalg.norm(b - a))
            if ln < 0.5:
                continue
            t_dir = (b - a) / ln
            outward = np.array([t_dir[1], -t_dir[0]])       # anticlockwise ring: the right-hand normal is outward
            # the grey coping on every edge, proud of the wall
            q0, q1 = a + outward * 0.06, b + outward * 0.06
            lay.textured("Buildings", "steel_grey", cx, cy, [P(*q0, eave - 0.3), P(*q1, eave - 0.3), P(*q1, eave + 0.05),
                         P(*q0, eave + 0.05)], normal=np.array([*outward, 0.0]))
            if float(np.dot(outward, to_road)) < 0.3 or ln < per_bay * pw + pier:
                continue
            bay = per_bay * pw + pier                        # two panels (or one: glazed_block_film), then a pier
            nb = int((ln - pier) // bay)
            x0 = (ln - nb * bay + pier) / 2
            z0, z1 = top_ground + sill, min(top_ground + sill + ph, eave - 0.6)
            if fascia is not None:
                z1 = max(z0 + 1.0, eave - 0.3 - fascia)
            for j in range(nb):
                for q in range(per_bay):
                    s0 = x0 + j * bay + q * pw
                    c0, c1 = a + t_dir * (s0 + 0.04) + outward * 0.04, a + t_dir * (s0 + pw - 0.04) + outward * 0.04
                    lay.mesh("Buildings", "bld_window", cx, cy).face([P(*c0, z0), P(*c1, z0), P(*c1, z1), P(*c0, z1)],
                                                                     uv=win_uv, normal=np.array([*outward, 0.0]))
                    n_p += 1
        self.stats["glazed_panels"] = self.stats.get("glazed_panels", 0) + n_p

    def _roof_rule_t120(self, st_, facts, poly, surface):
        """T-120 (scenery.roof_rule_t120): the roof of a house no map tag, film row, hand row or landmark names is re-picked
        with the shares the films show (data/roof_rule_sample.csv: of the rule's tiled roofs within 25 m that the films
        show, 34 of 44 are grey slate, 4 grey concrete tile, 6 red or brown tile), not the old one in two red or brown.
        A `zones` entry (lap stations) has its own shares: the Ramsey edge, 38,900-39,600, mostly red and brown tile
        (docs/reviews/qa-buildings-v0.40.19.md). Seeded by the building's id alone, so nothing else drawn moves.
        enabled: false = the old pick (as lap 0.40.20)."""
        rr = self.c.get("roof_rule_t120")
        if not isinstance(rr, dict) or not rr.get("enabled", True):
            return
        shares = rr.get("shares") or {}
        zones = rr.get("zones") or []
        if zones:
            c = poly.centroid
            i_, _, _ = surface.station_offset(np.array([c.x]), np.array([c.y]))
            s_map = self.s_map if getattr(self, "s_map", None) is not None else self.st
            here = float(s_map[int(i_[0])])
            conv = (lambda v: float(self.to_new(np.array([float(v)]))[0])) if getattr(self, "to_new", None) is not None else float
            for z in zones:
                if conv(z["from_m"]) <= here <= conv(z["to_m"]):
                    shares = z.get("shares") or shares
                    break
        if shares:
            from styles import pick as _pick
            st_["roof"] = _pick(rng_for(("roof_t120", facts["id"])), shares)
            self.stats["roof_rule_t120"] = self.stats.get("roof_rule_t120", 0) + 1

    def _building(self, lay, r, poly, surface, P, idx=0, override=None):
        """One building from its map footprint: walls follow the footprint exactly; the roof (gabled, hipped,
        pyramid, mono-pitch or flat) is fitted over the whole footprint, whatever its shape; windows, doors,
        chimneys, shop fronts and pub signs are added on buildings near the road."""
        facts = self._building_facts(r, poly, idx)
        st_ = building_style(facts)
        if st_.pop("_roof_rule", False):
            self._roof_rule_t120(st_, facts, poly, surface)
        hr = rng_for(("house", facts["id"]))                  # stable per building
        g_ = hr.uniform(0.86, 1.0)
        wall_tint = tuple(g_ * hr.uniform(0.97, 1.0) for _ in range(3))   # weathering and paint age
        roof_tint = (hr.uniform(0.82, 1.0),) * 3
        win_style = WINDOW_STYLES[int(hr.choice(len(WINDOW_STYLES), p=[0.28, 0.32, 0.1, 0.1, 0.15, 0.05]))]
        win_uv = window_uv(win_style)
        film = None if override and not override.get("_hand") else self._film_style(poly, st_["kind"])
        if film:
            # the film row's colour, storeys, roof and kind (SEEN) replace the rule's random pick
            st_.update({k: v for k, v in film.items() if k in st_ or k in ("film_walls", "film_order", "film_plural", "wall_ground", "glazed")})
            if film.get("kind") and film["kind"] != "shop":
                st_["shopfront"] = False            # the film calls it a house or a terrace: no shopfront by the rule's dice
            st_["source"] = (st_["source"] + ";" if st_["source"] != "rule" else "") + film["film_source"]
            if "storeys" in film:
                st_["wall_h"] = float(st_["storeys"]) * float(st_["storey_h"]) + 0.3
            if film.get("kind") in ("terrace",):
                st_["ridge"] = "road"
            self.stats["buildings_styled_from_film"] = self.stats.get("buildings_styled_from_film", 0) + 1
        if override:
            st_.update({k: v for k, v in override.items() if k in st_ or k in ("height_m", "tower", "front_look", "sign_look", "bays", "brand", "film_walls", "film_order", "film_plural", "fascia_image", "fascia_sign_look", "fascia_at", "wall_ground", "glazed")})
            st_["source"] = override.get("_source", st_["source"] + ";hand" if override.get("_hand") else "landmark")
            if "storeys" in override or "storey_h" in override:
                # a landmark's storey count sets its wall height (it only changed the label before, so the
                # Ballacraine Hotel, the Central and Ginger Hall stood one storey high: review-v16q captures)
                st_["wall_h"] = float(st_["storeys"]) * float(st_["storey_h"]) + 0.3
        nm = r.get("names")
        nm = nm.get("primary") if isinstance(nm, dict) else None
        named = (getattr(self, "gs", {}).get("building_heights") or {}).get(nm)
        ext = np.asarray(shapely.orient_polygons(poly).exterior.coords)[:-1, :2]     # anticlockwise
        zg = surface(ext[:, 0], ext[:, 1])
        base, top_ground = zg.min() - 0.3, zg.max()
        cx, cy = poly.centroid.x, poly.centroid.y
        # road beside it: direction along the road, and which way the road is
        i_, o_, _ = surface.station_offset(np.array([cx]), np.array([cy]))
        i_, o_ = int(i_[0]), float(o_[0])
        road_dir = np.array([self.te[i_], self.tn[i_]])
        to_road = -np.sign(o_ or 1.0) * np.array([self.le[i_], self.ln[i_]])
        dist_road = abs(o_) - self.half[i_]
        # the floor of a building near the road stands at the ground of its road-side front, not at the highest
        # corner of the footprint: on rising ground (the open elevation data reads treetops behind as a hill) the
        # ground floor stood up to 6 m up on a blank wall (accuracy pass 12 Dec: the white art-deco building before
        # Quarterbridge, 1,909 m L, 2023 film 52.8 s, level with the road, was a tall blank block)
        lift = self.c.get("building_floor_above_front_m", 1.0)
        if lift is not None and dist_road < self.c.get("building_floor_front_within_m", 30.0):
            qf = shapely.ops.nearest_points(poly.exterior, Point(self.pe[i_], self.pn[i_]))[0]
            z_front = float(surface(np.array([qf.x]), np.array([qf.y]))[0])
            if top_ground > z_front + float(lift):
                self.stats["buildings_floor_lowered"] = self.stats.get("buildings_floor_lowered", 0) + 1
                self.stats["buildings_floor_lowered_max_m"] = round(float(max(self.stats.get("buildings_floor_lowered_max_m", 0.0),
                                                                              top_ground - z_front - float(lift))), 1)
                top_ground = z_front + float(lift)
        if house_types.draw(self, lay, r, poly, surface, P, st_, facts, idx, dict(
                hr=hr, wall_tint=wall_tint, roof_tint=roof_tint, base=base, top_ground=top_ground, to_road=to_road,
                dist_road=dist_road, override=override)):
            return st_                              # drawn as a Manx house type (pipeline/house_types.py)
        if st_.get("film_order") and len(st_.get("film_walls") or []) > 1 and st_["film_walls"][-1] in CELLS:
            # "blue-grey house then white cottages" on a footprint drawn as one block: the block takes the colour of the
            # most houses (the last named); a front long enough still gets the first colour on its first house
            st_["wall"] = st_["film_walls"][-1]
        shape = st_["roof_shape"]
        frame = Frame(poly, road_dir if st_["ridge"] == "road" else None)
        if shape == "mono" and override and override.get("mono_high") in ("front", "back"):
            # mono-pitch roof: high side towards the road ("front") or away from it ("back")
            want = to_road if override["mono_high"] == "front" else -to_road
            if np.dot(frame.v, want) < 0:
                frame.u, frame.v = -frame.u, -frame.v
                frame.L, frame.W = frame.L, frame.W
        W = frame.W if shape != "mono" else frame.W * 2
        rise = 0.0 if shape == "flat" else min(math.tan(math.radians(st_["pitch_deg"])) * W, 9.0 if st_["kind"] == "church" else 6.0)
        if shape == "mono":
            rise = min(rise, 4.0)
        total = named or st_.get("height_m") or (float(r["height"]) if r.get("height") else None)
        wall_h = max(total - rise, 2.4) if total else st_["wall_h"]
        eave = top_ground + wall_h
        tris, fr = roof_pieces(poly, frame, shape, rise)
        st_["_geom"] = dict(frame=frame, fr=fr, eave=eave, rise=rise, shape=shape, base=base, top_ground=top_ground,
                            ext=ext, cx=cx, cy=cy, to_road=to_road, road_dir=road_dir, dist_road=dist_road)
        for t in tris:
            z = eave + fr(t)
            lay.textured("Roofs", st_["roof"], cx, cy, [P(*t[k], z[k]) for k in range(3)], up_vec(), corners=False, house=roof_tint)
        ring = outline_with_breaks(ext, frame, shape)
        top = eave + fr(ring)
        n = len(ring)
        front_look = st_.get("front_look")
        over = float(self.c.get("eave_overhang_m", 0.3))
        if over > 0 and shape != "flat" and dist_road <= self.c["detail_reach_m"] and not front_look:
            # eaves and verges (Chris 11 Dec: buildings looked flat; audit: no overhang on generic buildings):
            # the roof carried `over` past each wall on its own slope, a white soffit under it and a fascia board
            # on its edge, corners filled. ESTIMATED 0.3 m (Manx houses: 0.2-0.4 m)
            outs = []
            for k in range(n):
                dv = ring[(k + 1) % n] - ring[k]
                ln = float(np.linalg.norm(dv))
                outs.append(np.array([dv[1], -dv[0]]) / ln if ln > 1e-6 else None)
            up_, dn_ = up_vec(), -up_vec()
            for k in range(n):
                o_ = outs[k]
                if o_ is None:
                    continue
                a_, b_ = ring[k], ring[(k + 1) % n]
                a2, b2 = a_ + o_ * over, b_ + o_ * over
                za, zb = float(top[k]), float(top[(k + 1) % n])
                za2, zb2 = (eave + fr(np.array([a2, b2]))).tolist()
                lay.textured("Roofs", st_["roof"], cx, cy, [P(*a_, za), P(*b_, zb), P(*b2, zb2), P(*a2, za2)], up_,
                             corners=False, house=roof_tint)
                lay.textured("Buildings", "frame_white", cx, cy, [P(*a2, za2 - 0.02), P(*b2, zb2 - 0.02), P(*b_, zb - 0.02),
                             P(*a_, za - 0.02)], normal=dn_)
                lay.textured("Buildings", "frame_white", cx, cy, [P(*a2, za2 - 0.18), P(*b2, zb2 - 0.18), P(*b2, zb2),
                             P(*a2, za2)], normal=np.array([*o_, 0.0]))
                op = outs[k - 1]
                if op is not None and float(op[0] * o_[1] - op[1] * o_[0]) > 1e-3:       # convex corner (outline anticlockwise): fill the gap
                    c2, c3 = a_ + op * over, a2
                    zc2, zc3 = (eave + fr(np.array([c2, c3]))).tolist()
                    lay.textured("Roofs", st_["roof"], cx, cy, [P(*a_, za), P(*c2, zc2), P(*c3, zc3)], up_,
                                 corners=False, house=roof_tint)
                    lay.textured("Buildings", "frame_white", cx, cy, [P(*a_, za - 0.02), P(*c3, zc3 - 0.02), P(*c2, zc2 - 0.02)],
                                 normal=dn_)
            self.stats["eaves_buildings"] = self.stats.get("eaves_buildings", 0) + 1
        best = (-2.0, None)
        for k in range(n):
            a, b = ring[k], ring[(k + 1) % n]
            dv = b - a
            ln = np.linalg.norm(dv)
            if ln < 0.05:
                continue
            outward = np.array([dv[1], -dv[0]]) / ln
            look = front_look if front_look and np.dot(outward, to_road) > 0.7 else st_["wall"]
            lay.textured("Buildings", look, cx, cy, [P(*a, base), P(*b, base), P(*b, top[(k + 1) % n]), P(*a, top[k])], house=wall_tint,
                         normal=
                     np.array([*outward, 0.0]))
        if st_.get("brand"):
            self._brand_signs(lay, st_["brand"], ring, top, to_road, road_dir, cx, cy, P)
        # ---- details, only where a driver can see them
        if dist_road > self.c["detail_reach_m"] or front_look:
            return st_
        if st_.get("glazed"):
            self._glazed_front(lay, st_, ext, to_road, top_ground, eave, cx, cy, P)
            return st_
        edges = []
        for k in range(len(ext)):
            a, b = ext[k], ext[(k + 1) % len(ext)]
            ln = np.linalg.norm(b - a)
            if ln >= 2.2:
                outward = np.array([b[1] - a[1], -(b[0] - a[0])]) / ln
                edges.append((a, b, ln, outward, float(np.dot(outward, to_road))))
        if not edges:
            return st_
        front = max(edges, key=lambda e_: e_[4] * min(e_[2], 8.0))
        storeys = max(1, int(st_["storeys"]))
        sh = st_["storey_h"]
        win_h, win_w = (2.2, 0.8) if st_["kind"] == "church" else (1.25, 1.0)
        nwin = 0
        for a, b, ln, outward, facing in edges:
            if not st_["windows"] or facing < -0.3 or nwin > 40:
                continue
            t_dir = (b - a) / ln
            count = int(min((ln - 0.8) // 2.6, 6))
            if count < 1:
                continue
            ts = (np.arange(count) + 0.5) / count * ln
            is_front = a is front[0]
            bays = []
            if is_front and st_.get("bays") and facing > 0.5 and ln >= 4.0 and dist_road > 1.2:
                # one canted bay per 5 m of frontage, ground floor (and first floor on three-storey houses)
                nb_ = max(1, int(ln // 5.5))
                bays = [ln * (j + 0.5) / nb_ for j in range(nb_)] if nb_ > 1 else [ln / 2 - 1.9]
                bays = [tb for tb in bays if abs(tb - ln / 2) > 1.7 and 1.15 < tb < ln - 1.15 and not st_["shopfront"]]
                for tb in bays:
                    nbs_ = min(max(int(st_["bays"]), 2 if storeys >= 3 else 1), storeys)    # storeys the bay rises
                    z1_ = top_ground + nbs_ * sh + 0.1
                    lm_.bay_window(lay, (cx, cy), a + t_dir * tb + outward * 0.02, t_dir, outward, top_ground, z1_, P,
                                   wall=st_["wall"], style=win_style)
            for s_ in range(storeys):
                z0 = top_ground + 0.9 + s_ * sh
                if s_ == 0 and is_front and st_["shopfront"]:
                    continue
                for t in ts:
                    if s_ == 0 and is_front and st_["door"] and abs(t - ln / 2) < 1.3:
                        continue
                    if any(abs(t - tb) < 1.6 for tb in bays) and s_ < min(max(int(st_["bays"]), 2 if storeys >= 3 else 1), storeys):
                        continue
                    c0 = a + t_dir * t + outward * 0.04
                    zt_wall = min(eave + float(fr(c0[None])[0]), eave + 50)
                    if z0 + win_h > zt_wall - 0.25:
                        continue
                    p0, p1 = c0 - t_dir * win_w / 2, c0 + t_dir * win_w / 2
                    lay.mesh("Buildings", "bld_window", cx, cy).face([P(*p0, z0), P(*p1, z0), P(*p1, z0 + win_h), P(*p0, z0 + win_h)],
                             uv=win_uv, normal=
                             np.array([*outward, 0.0]))
                    if self.c.get("window_sills", True) and facing > 0.2:
                        # a sill standing proud of the wall under each window (Run 12 stills: flat windows on
                        # plain boxes); painted on rendered houses, stone otherwise. ESTIMATED 80 mm proud.
                        sc_ = c0 + outward * 0.04
                        lm_._abox(lay, "Buildings", "sill_stone" if "stone" in st_["wall"] or hr.random() < 0.5 else "frame_white",
                                  sc_[0], sc_[1], z0 - 0.07, P, win_w + 0.14, 0.12, 0.07, math.atan2(t_dir[1], t_dir[0]))
                    nwin += 1
        if self.c.get("gutters", True) and shape != "flat":
            # black gutter along each eave wall the driver can see (level top edge at the eave height)
            for a, b, ln, outward, facing in edges:
                if facing < -0.3:
                    continue
                za_, zb_ = float(fr(a[None])[0]), float(fr(b[None])[0])
                if abs(za_) > 0.05 or abs(zb_) > 0.05:
                    continue                                   # a gable end, not an eave
                m_ = (a + b) / 2 + outward * 0.1
                lm_._abox(lay, "Buildings", "trim_black", m_[0], m_[1], eave - 0.14, P, ln + 0.2, 0.12, 0.12,
                          math.atan2(b[1] - a[1], b[0] - a[0]))
        a, b, ln, outward, facing = front
        t_dir = (b - a) / ln
        mid = a + t_dir * ln / 2 + outward * 0.05
        if st_["door"] and facing > 0:
            zd = min(float(surface(mid[0], mid[1])[0]), top_ground)
            p0, p1 = mid - t_dir * 0.5, mid + t_dir * 0.5
            ds = list(DOOR_STYLES)
            dw = np.array([DOOR_STYLES[k] for k in ds], float)
            lay.mesh("Buildings", "bld_door", cx, cy).face(
                [P(*p0, zd), P(*p1, zd), P(*p1, zd + 2.1), P(*p0, zd + 2.1)], np.array([*outward, 0.0]),
                door_uv(ds[int(hr.choice(len(ds), p=dw / dw.sum()))]))
        porch_ = bool(st_.get("porch") and st_["door"] and facing > 0.3 and not st_["shopfront"] and self.c.get("porches", True))
        room_ = self.c.get("porch_room_m", 2.2)
        if porch_ and room_ is not None:
            # T-042 (Chris, 17 Dec drive, 11,215 m L: "the porch ... sticks out; is this realistic?"): the porch stands
            # 1.5 m proud of the front, so a front at the road edge put it on the footway or the carriageway. No porch
            # unless the front has room_ metres to the road's edge (as house_types' dist > 2.2). SEEN 2023 film 230.1 s:
            # that front has no porch. scenery.porch_room_m: null = as 0.36.0 (a porch whatever the room)
            i_m, o_m, _ = surface.station_offset(np.array([mid[0]]), np.array([mid[1]]))
            if abs(float(o_m[0])) - float(self.half[int(i_m[0])]) < float(room_):
                porch_ = False
                self.stats["porches_no_room"] = self.stats.get("porches_no_room", 0) + 1
        if st_["door"] and facing > 0 and not porch_ and not st_["shopfront"] and \
                np.random.default_rng(int(abs(mid[0] * 37.0 + mid[1] * 11.0) * 10) % 2 ** 32).random() < float(self.c.get("door_hoods", 0.5)):
            # a flat hood over the front door (village depth pass 13 Dec; Manx terraces in the 2023 onboard, Kirk Michael,
            # Ramsey: painted timber or concrete hoods). ESTIMATED 1.44 m wide, 0.42 m out, 0.11 m thick; 10 triangles
            zd = min(float(surface(mid[0], mid[1])[0]), top_ground)
            o3, t3 = np.array([*outward, 0.0]), np.array([*t_dir, 0.0])
            q0, q1 = mid - t_dir * 0.72, mid + t_dir * 0.72
            A0, A1, B0, B1 = q0, q1, q0 + outward * 0.42, q1 + outward * 0.42
            z0_, z1_ = zd + 2.2, zd + 2.31
            hood_ = "sill_stone" if "stone" in st_["wall"] else "frame_white"
            lay.look("Buildings", hood_, cx, cy, [P(*B0, z0_), P(*B1, z0_), P(*B1, z1_), P(*B0, z1_)], o3)
            lay.look("Buildings", hood_, cx, cy, [P(*B0, z1_), P(*B1, z1_), P(*A1, z1_), P(*A0, z1_)], np.array([0, 0, 1.0]))
            lay.look("Buildings", hood_, cx, cy, [P(*A0, z0_), P(*A1, z0_), P(*B1, z0_), P(*B0, z0_)], np.array([0, 0, -1.0]))
            lay.look("Buildings", hood_, cx, cy, [P(*A0, z0_), P(*B0, z0_), P(*B0, z1_), P(*A0, z1_)], -t3)
            lay.look("Buildings", hood_, cx, cy, [P(*B1, z0_), P(*A1, z0_), P(*A1, z1_), P(*B1, z1_)], t3)
            self.stats["door_hoods"] = self.stats.get("door_hoods", 0) + 1
        if porch_:
            # a small gabled porch over the front door (ESTIMATED 2.1 m wide, 1.4 m deep; same wall and roof)
            zd = min(float(surface(mid[0], mid[1])[0]), top_ground)
            hd_ = math.atan2(t_dir[1], t_dir[0])
            q_ = mid + outward * 0.7
            for s__ in (-1, 1):
                p2_ = q_ + t_dir * s__ * 0.95
                lm_._abox(lay, "Buildings", st_["wall"], p2_[0], p2_[1], zd - 0.1, P, 0.2, 1.4, 2.45, hd_)
            lm_.gable_roof(lay, st_["roof"], (cx, cy), mid, mid + outward * 1.5, 1.15, zd + 2.35, 0.7, P,
                           ends_look=st_["wall"])
            self.stats["porches"] = self.stats.get("porches", 0) + 1
        if st_["kind"] == "terrace" and facing > 0.3 and ln > 9 and self.c.get("terrace_paint", True):
            # each house in a terrace painted its own colour (film: Kirk Michael, Ramsey): the map often has one
            # outline for the whole row, so every 4.5-6.5 m of frontage gets its own render colour panel
            looks_ = ["render_white", "render_cream", "render_magnolia", "pastel_blue", "pastel_pink", "pastel_yellow",
                      "pastel_green", "pebbledash_grey"]
            if st_.get("film_walls"):
                looks_ = [l_ for l_ in st_["film_walls"] if l_.startswith(("render", "pastel", "pebble"))]   # the film's colours only
            at_ = 0.0 if len(looks_) > 1 else 1e9      # one film colour: the terrace stays that colour
            # "blue-grey house then white cottages": the colours in the order the rider meets them (villages pass)
            order_ = bool(st_.get("film_order")) and len(looks_) > 1
            fwd_ = float(np.dot(t_dir, road_dir)) >= 0
            np_ = max(1, int(round(ln / 5.5)))
            ip_ = 0
            painted_ = set()
            while at_ < ln - 3.0:
                w_ = ln / np_ if order_ else float(hr.uniform(4.5, 6.5))
                w_ = min(w_, ln - at_)
                if order_ or hr.random() < 0.6:
                    p0_, p1_ = a + t_dir * at_ + outward * 0.03, a + t_dir * (at_ + w_) + outward * 0.03
                    zt_ = min(eave + float(fr(((p0_ + p1_) / 2)[None])[0]), eave + 50) - 0.05
                    lk_ = looks_[min(ip_ if fwd_ else np_ - 1 - ip_, len(looks_) - 1)] if order_ else str(hr.choice(looks_))
                    ip_ += 1
                    if _styles_paint_on() and not order_:
                        # T-137: a rule's panel colour kept at rule_colour_weight; a film row's colour on one panel only
                        # (several if the row speaks of houses and names only colours)
                        import styles as _st
                        if not st_.get("film_walls"):
                            lk_ = _st.paint_keep(lk_, looks_, ("panel", round(float(cx)), round(float(cy)), ip_))
                        elif _st.is_paint_colour(lk_) and lk_ in painted_ and \
                                not (st_.get("film_plural") and all(_st.is_paint_colour(l_) for l_ in looks_)):
                            plain_ = [l_ for l_ in looks_ if not _st.is_paint_colour(l_)] or ["render_white"]
                            lk_ = plain_[ip_ % len(plain_)]
                        painted_.add(lk_)
                    lay.textured("Buildings", lk_, cx, cy,
                                 [P(*p0_, top_ground), P(*p1_, top_ground), P(*p1_, zt_), P(*p0_, zt_)],
                                 normal=np.array([*outward, 0.0]))
                at_ += w_
        sign = st_.get("sign_look") or ("sign_cream" if st_["kind"] == "shop" else "trim_black")
        # a shop's real fascia board (style fascia_image, a config/branding.yaml panel drawn by us; 14 Dec 2026, the Spar at
        # Union Mills, 2023 onboard 111.3-111.8 s): the shopfront takes `fascia_sign_look` (the Spar's white front, the red
        # only on the board) and the board replaces the strokes. scenery.brand_fascias: false = as 0.27.0
        from landmark_models import brand_image, brand_at
        fimg = brand_image(st_.get("fascia_image")) if self.c.get("brand_fascias", True) and st_["shopfront"] else None
        if fimg and st_.get("fascia_sign_look"):
            sign = st_["fascia_sign_look"]
        tall = wall_h > 3.6
        if st_["shopfront"] and facing > 0 and ln > 3.5:
            # a shopfront with depth (makeover #13): pilasters each side, a stallriser under the glass, the glass set
            # back between them, so the reveals show. ESTIMATED proportions (traditional Manx and UK shopfronts).
            o3 = np.array([*outward, 0.0])
            t3 = np.array([*t_dir, 0.0])

            def box(q0, q1, d0, d1, z0, z1, look):
                """A box on the front wall from along-points q0..q1, d0..d1 metres out, z0..z1 high."""
                A0, A1, B0, B1 = q0 + outward * d0, q1 + outward * d0, q0 + outward * d1, q1 + outward * d1
                lay.look("Buildings", look, cx, cy, [P(*B0, z0), P(*B1, z0), P(*B1, z1), P(*B0, z1)], o3)
                lay.look("Buildings", look, cx, cy, [P(*B0, z1), P(*B1, z1), P(*A1, z1), P(*A0, z1)], np.array([0, 0, 1.0]))
                lay.look("Buildings", look, cx, cy, [P(*A0, z0), P(*B0, z0), P(*B0, z1), P(*A0, z1)], -t3)
                lay.look("Buildings", look, cx, cy, [P(*B1, z0), P(*A1, z0), P(*A1, z1), P(*B1, z1)], t3)
            zf = top_ground + (2.7 if tall else 2.55)
            # one pane is a shop window, not a wall of glass: a long front is divided into bays of about 3.5 m, a
            # pilaster between each (villages pass 12 Dec: one 30 m pane of dark glass, Kirk Michael 23,255 m R)
            nb_ = max(1, int(round(ln / 3.5)))
            for kb_ in range(nb_):
                a_, b_ = a + t_dir * (ln * kb_ / nb_), a + t_dir * (ln * (kb_ + 1) / nb_)
                for q in (a_ + t_dir * 0.18, b_ - t_dir * 0.48):           # pilasters, 0.3 m wide, 0.14 proud
                    box(q, q + t_dir * 0.30, 0.0, 0.14, top_ground - 0.1, zf, sign)
                box(a_ + t_dir * 0.48, b_ - t_dir * 0.48, 0.0, 0.10, top_ground - 0.1, top_ground + 0.42, sign)   # stallriser
                p0, p1 = a_ + t_dir * 0.48 + outward * 0.04, b_ - t_dir * 0.48 + outward * 0.04
                lay.mesh("Buildings", "bld_window", cx, cy).face(
                    [P(*p0, top_ground + 0.42), P(*p1, top_ground + 0.42), P(*p1, zf - 0.05), P(*p0, zf - 0.05)],
                    o3, window_uv("shopfront" if hr.random() < 0.6 else "shopfront_timber"))
            if not tall:
                box(a + t_dir * 0.12, b - t_dir * 0.12, 0.0, 0.16, zf, zf + 0.12, sign)   # head over a low front
        if (st_["shopfront"] or st_["kind"] == "pub") and facing > 0 and ln > 3.5 and tall:
            p0, p1 = a + t_dir * 0.3 + outward * 0.15, b - t_dir * 0.3 + outward * 0.15
            if st_["shopfront"]:
                q0, q1 = a + t_dir * 0.12, b - t_dir * 0.12
                o3, t3 = np.array([*outward, 0.0]), np.array([*t_dir, 0.0])
                for (d0, d1, z0, z1) in ((0.0, 0.15, 2.7, 3.3), (0.0, 0.21, 3.3, 3.37)):   # fascia box, cornice lip
                    A0, A1, B0, B1 = q0 + outward * d0, q1 + outward * d0, q0 + outward * d1, q1 + outward * d1
                    zz0, zz1 = top_ground + z0, top_ground + z1
                    lay.look("Buildings", sign, cx, cy, [P(*B0, zz0), P(*B1, zz0), P(*B1, zz1), P(*B0, zz1)], o3)
                    lay.look("Buildings", sign, cx, cy, [P(*B0, zz1), P(*B1, zz1), P(*A1, zz1), P(*A0, zz1)], np.array([0, 0, 1.0]))
                    lay.look("Buildings", sign, cx, cy, [P(*A0, zz0), P(*A1, zz0), P(*B1, zz0), P(*B0, zz0)], np.array([0, 0, -1.0]))
                    lay.look("Buildings", sign, cx, cy, [P(*A0, zz0), P(*B0, zz0), P(*B0, zz1), P(*A0, zz1)], -t3)
                    lay.look("Buildings", sign, cx, cy, [P(*B1, zz0), P(*A1, zz0), P(*A1, zz1), P(*B1, zz1)], t3)
            else:
                p0, p1 = a + t_dir * 0.3 + outward * 0.07, b - t_dir * 0.3 + outward * 0.07
                lay.look("Buildings", sign, cx, cy, [P(*p0, top_ground + 2.7), P(*p1, top_ground + 2.7),
                                                     P(*p1, top_ground + 3.3), P(*p0, top_ground + 3.3)], np.array([*outward, 0.0]))
            if fimg:                                          # the shop's own board (fascia_image, above)
                span_ = float(np.linalg.norm(p1 - p0))
                mid_f = (p0 + p1) / 2
                fat_ = st_.get("fascia_at")
                if fat_ is not None and self.c.get("brand_fascia_at", True):
                    # the board's centre at a share of the front from the end the riders reach first (style
                    # fascia_at; 0.5 = centred, as 0.29.0). The Spar at Union Mills: over the door, toward the near end
                    # (2023 onboard 111.3-111.8 s). scenery.brand_fascia_at: false = centred
                    w_f = min(0.56 * __import__("branding").aspect(fimg), span_ - 0.2)
                    first_ = p0 if float(np.dot(p1 - p0, road_dir)) >= 0 else p1
                    dir_ = (p1 - first_) if first_ is p0 else (p0 - first_)
                    along_ = float(np.clip(float(fat_) * span_, w_f / 2 + 0.1, span_ - w_f / 2 - 0.1))
                    mid_f = first_ + dir_ / max(span_, 1e-6) * along_
                brand_at(lay, (cx, cy), mid_f, t_dir, outward, top_ground + 2.72, 0.56, fimg, P, max_w=span_ - 0.2,
                         off=0.04, kind="Buildings")
            # painted lettering on the fascia: one stroke per letter, centred (reads as a name at road
            # speed; no real name or brand is written)
            ink = "trim_black" if sign in ("sign_cream", "render_white", "score_white") else "score_white"
            span = float(np.linalg.norm(p1 - p0))
            nl = int(min(max(span * 1.1, 4), 14))
            q0 = (p0 + p1) / 2 - t_dir * (nl * 0.32) / 2 + outward * 0.012
            for k in range(nl):
                if hr.random() < 0.12 or fimg:
                    continue                                  # word gap (the dice still thrown under a board)
                a_ = q0 + t_dir * (k * 0.32 + 0.06)
                lay.look("Buildings", ink, cx, cy, [P(*a_, top_ground + 2.83), P(*(a_ + t_dir * 0.18), top_ground + 2.83),
                                                    P(*(a_ + t_dir * 0.18), top_ground + 3.17), P(*a_, top_ground + 3.17)],
                         np.array([*outward, 0.0]))
        if st_["kind"] == "pub" and facing > 0:
            # hanging sign on a bracket at one front corner
            c0 = a + t_dir * 0.6 + outward * 0.9
            hd = math.atan2(outward[1], outward[0])
            abox(lay, "Buildings", "trim_black", *(a + t_dir * 0.6 + outward * 0.5), top_ground + 3.4, P, 1.0, 0.06, 0.06, hd)
            abox(lay, "Buildings", st_.get("sign_look") or "sign_red", *c0, top_ground + 2.5, P, 0.05, 0.75, 0.9, hd)
        # chimneys on the ridge
        if st_["chimneys"] and shape in ("gabled", "hipped") and rise > 1.0:
            k = max(frame.L - frame.W, 0.0) if shape == "hipped" else frame.L
            for s_ in ([-1, 1] if st_["chimneys"] >= 2 else [1])[: st_["chimneys"]]:
                at = max(k - 0.6, 0.0) * s_
                xy = frame.to_world(np.array([at]), np.array([0.0]))[0]
                if not shapely.contains_xy(poly, xy[0], xy[1]):
                    continue
                hd = math.atan2(frame.u[1], frame.u[0])
                cw = 0.9 if st_["kind"] == "terrace" else 0.6
                zc = eave + rise - 1.0
                abox(lay, "Roofs", st_["chimney"], xy[0], xy[1], zc, P, 0.6, cw, 1.9, hd, house=wall_tint)
                abox(lay, "Roofs", st_["chimney"], xy[0], xy[1], zc + 1.9, P, 0.7, cw + 0.1, 0.1, hd, house=wall_tint)   # cap
                npots = 1 if cw < 0.7 else int(hr.integers(2, 4))
                pot = "pot_terracotta" if hr.random() < 0.75 else "pot_buff"
                for q in range(npots):
                    off = (q - (npots - 1) / 2) * cw / max(npots, 1) * 0.9
                    px, py = xy + np.array([-math.sin(hd), math.cos(hd)]) * off
                    abox(lay, "Roofs", pot, px, py, zc + 2.0, P, 0.2, 0.2, float(hr.uniform(0.3, 0.55)), hd + 0.785)
        return st_

    def _on_bank(self, d, surface):
        """Whether this roadside hedge grows on a sod or stone-faced bank: drawn per hedge (stable by place)
        at the `sod_hedges` share of its stretch in config/scenery_style.yaml (0 in Douglas, where hedges are
        garden privet and laurel; high in the country). A stretch without the key uses `hedge_bank_default`."""
        mid = d[len(d) // 2]
        i = int(surface.station_offset(np.array([mid[0]]), np.array([mid[1]]))[0][0])
        share = float(self.flavour(i).get("sod_hedges", self.c.get("hedge_bank_default", 0.6)))
        return rng_for(("hedge_bank", round(float(d[0, 0]), 1), round(float(d[0, 1]), 1))).random() < share

    def _air_fence(self, lay, d, h, w, mat, surface, P, kind=None, base=0.0, module_m=2.7):
        """Inflated air fence (race day; Chris 11 Dec: models looked flat): modules about 2.7 m long, each
        side bulging out at mid-height and the top rounded, pinched in at every join. Printed boards keep
        their UVs (u along the fence, v up). About 14 triangles a metre. ESTIMATED shape (film frames)."""
        s_all = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        n_ = max(2, int(np.ceil(s_all[-1] / (module_m / 2))) + 1)
        si = np.linspace(0, s_all[-1], n_)
        d = np.c_[np.interp(si, s_all, d[:, 0]), np.interp(si, s_all, d[:, 1])]
        z = surface(d[:, 0], d[:, 1]) + base
        t = np.gradient(d, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        side = np.c_[-t[:, 1], t[:, 0]]
        joint = np.abs(np.sin(np.pi * si / module_m))           # 0 at a join, 1 mid-module
        # cross-section, left side up, over the top, right side down: (lateral fraction of w/2, height fraction)
        prof = [(1.0, -0.2 / h), (1.0, 0.0), (1.16, 0.45), (0.95, 0.85), (0.55, 0.98), (0.0, 1.03)]
        prof = prof + [(-a, b) for a, b in prof[-2::-1]]
        m = lay.mesh(kind or "Walls", mat, *d[len(d) // 2])
        board = mat.startswith("af_ad_")
        for k in range(len(d) - 1):
            ring = []
            for j in (k, k + 1):
                pinch = 0.70 + 0.30 * joint[j]
                ring.append([P(*(d[j] + side[j] * (w / 2) * (a if abs(a) <= 1 else np.sign(a) * (1 + (abs(a) - 1) * joint[j])) * (pinch if b > 0.5 else 1.0)),
                               z[j] + h * b * (1.0 if b <= 1 else 1 + (b - 1) * joint[j])) for a, b in prof])
            for q in range(len(prof) - 1):
                a0, b0 = prof[q]
                a1, b1 = prof[q + 1]
                mid = np.array([(a0 + a1) / 2, (b1 - b0)])
                nn = np.array([*(side[k] * np.sign(a0 + a1 if abs(a0 + a1) > 1e-6 else 0.0)), 0.0])
                if abs(a0 + a1) < 0.3:
                    nn = np.array([0.0, 0.0, 1.0]) + np.array([*(side[k] * (a0 + a1)), 0.0])
                uv = None
                if board:                                       # the left face reads from its own side
                    if a0 + a1 >= 0:
                        A_, B_ = s_all[-1] - si[k], s_all[-1] - si[k + 1]
                    else:
                        A_, B_ = si[k], si[k + 1]
                    uv = [(A_, max(b0, -0.2 / h)), (B_, max(b0, -0.2 / h)), (B_, min(b1, 1.0)), (A_, min(b1, 1.0))]
                pts = [ring[0][q], ring[1][q], ring[1][q + 1], ring[0][q + 1]]
                m.face(pts if a0 + a1 >= 0 else pts, nn, uv)
            if k == 0 or k == len(d) - 2:                       # end caps
                j = 0 if k == 0 else 1
                tt = np.array([*t[k], 0.0]) * (-1 if j == 0 else 1)
                m.face(ring[j], tt)
        self.stats["air_fence_m"] = self.stats.get("air_fence_m", 0) + int(s_all[-1])

    def _kd_st(self):
        if getattr(self, "_st_kd", None) is None:
            self._st_kd = cKDTree(np.c_[self.pe, self.pn])
        return self._st_kd

    def _map_hedges_after_survey(self, lay, surface, P):
        """Mapped hedges held back by scenery.manx_banks (film_before_mapped_hedge): drawn now, except where the film
        survey drew its own wall, bank or hedge on that side within 4.5 m of the road edge (the film's reading wins
        there; the map's hedge was the 1.7 m shell). Mapped hedges further back (field boundaries) are kept."""
        jobs = self.__dict__.pop("_map_hedge_jobs", [])
        solid = getattr(self, "survey_solid", None)
        drop_m = 0
        for d, keep, h, w in jobs:
            keep = keep.copy()
            if solid is not None:
                i_, o_, _ = surface.station_offset(d[:, 0], d[:, 1])
                col_ = np.where(o_ > 0, 0, 1)
                near = (np.abs(o_) - self.half[i_]) < 4.5
                gone = solid[i_, col_] & near
                drop_m += int(gone.sum() * 2)
                keep &= ~gone
            for run in _runs(keep):
                if len(run) >= 2:
                    self._wall(lay, d[run], h, w, "hedge", surface, P)
        self.stats["manx_map_hedge_left_to_film_m"] = drop_m

    def _manx_form_of(self, value, hclass, note, topf):
        """The form a film edge is drawn in under scenery.manx_banks (by_class; review-v0.21.0 finding 1):
            gorse       a low or mid bank the note gives gorse or scrub on (and nothing tall or dense): the gappy,
                        gorse-topped Manx bank at the manx_banks.classes heights; a sod bank the note gives gorse or
                        scrub (flag S): one growth on its top
            tall_gorse  a tall or dense hedge bank the note also gives gorse or scrub on (Bedstead 59,219-59,485 L,
                        "tall dense hedge on bank with gorse"): the Manx bank, few gaps, at the film's (0.20.0) height
            solid       a tall, dense, clipped hedge or hedge bank, or one with trees (class high, the note's words, or a
                        stated height of solid_note_m or more): the 0.20.0 solid form at the film's height
            default     anything else (no word on what grows): the 0.20.0 form; ESTIMATED (manx_forms.csv)
        by_class.ignore_placed (review-v0.23.0 5): gorse the note places behind, beyond or in the field ("clipped
        hedge with gorse behind", 16,770-16,869 L; 17,270-17,399 R) grows off the bank, so it does not choose the form.
        SEEN: the class and the note per row. by_class.enabled: false = the gappy form on every hedge bank (0.21.0)."""
        bc = (self.c.get("manx_banks") or {}).get("by_class") or {}
        if not bc.get("enabled", False):
            return "gorse"
        if value == "sod_bank":
            return "gorse" if "S" in (topf or "") else "default"
        if value not in ("hedge", "hedge_bank"):
            return "default"
        note = note or ""
        if bc.get("ignore_placed", False):
            note = placed_growth_stripped(note, bc.get("gorse", r"gorse|scrub|bramble|bracken|heather|whin"))
        g_ = re.search(bc.get("gorse", r"gorse|scrub|bramble|bracken|heather|whin"), note, re.I) and \
            not re.search(r"\bno (gorse|scrub)", note, re.I)
        s_ = re.search(bc.get("solid", r"dense|thick|continuous|tall|tunnel|overhang|tree|clipped|trimmed|privet|ivy"), note, re.I)
        mh_ = NOTE_HEIGHT.search(note)
        nh_ = bool(mh_) and float(mh_.group(1) or mh_.group(2)) >= float(bc.get("solid_note_m", 1.6))
        tall_ = hclass == "high" or bool(s_) or nh_
        if g_:
            return "tall_gorse" if tall_ else "gorse"
        return "solid" if tall_ else "default"

    def _log_manx_form(self, side, sub, value, hclass, note, step):
        """One row per survey run and its form (manx_forms.csv): SEEN where the class or the note decided it,
        ESTIMATED for the default (the films say nothing about what grows)."""
        f_ = self._manx_form
        k_ = f"manx_form_{f_}_m"
        self.stats[k_] = self.stats.get(k_, 0) + int(len(sub) * step)
        self.__dict__.setdefault("manx_forms", []).append({
            "side": side, "from_m": round(float(self.st[sub[0]])), "to_m": round(float(self.st[sub[-1]])),
            "value": value, "class": hclass, "form": f_, "basis": "ESTIMATED" if f_ == "default" else "SEEN",
            "note": (note or "")[:90]})

    def _manx_bank(self, lay, d, h, w, surface, P, base=0.0):
        """A film hedge bank as a Manx sod bank (capture review 0.19.2 WP1, 13 Dec 2026): an earth-and-stone bank about
        0.9-1.3 m high, turfed, its road face clothed as every bank, and on its top a broken growth: lengths of low
        thorn hedge (6-22 m) with gaps of gorse, bramble and the odd hawthorn between them, never one level box.
        The 0.19.2 build drew every hedge bank as a 2.3-2.4 m shell on a low turf step (20 km of `hedge_bank:high`).
        SEEN (2023 onboard 412.9 s Barregarrow, 1226.9 s Bedstead, 1171.0 s Brandish; the rows' notes): banks with
        gorse and thorn on top, the top ragged and gappy. ESTIMATED: every number (config scenery.manx_banks).
        h: the edge's height as seen, the leafy fringe taken off (as for any hedge)."""
        mb = self.c.get("manx_banks") or {}
        d = np.asarray(d, float)
        seed_ = (round(float(d[0, 0]), 1), round(float(d[0, 1]), 1))
        rr = rng_for(("manx_bank", *seed_))
        note = getattr(self, "_edge_note", "") or ""
        tr = verdure.decode(getattr(self, "_edge_traits", None))
        b0, b1 = mb.get("bank_m", [0.9, 1.3])
        bh = float(min(rr.uniform(b0, b1), max(0.6, h - 0.35)))
        wb_ = max(w + 0.6, 1.4) * float(mb.get("bank_width", 1.0))
        self._bank_under_hedge = True
        self._wall(lay, d, bh, wb_, "bank", surface, P, kind="Walls", base=base, clumps=False)
        self._bank_under_hedge = False
        s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        if s[-1] < 2.0:
            return
        # the stretch's own rule (gorse on the exposed stretches) and the road side of the bank
        if getattr(self, "_hull_kd", None) is None:
            self._hull_kd = cKDTree(np.c_[self.pe, self.pn])
        mid_ = len(d) // 2
        fl_ = self.flavour(int(self._hull_kd.query(d[mid_])[1]))
        # how much of the top is gap (gorse and bramble only): less where the note says dense, tall or continuous
        gs_ = float(mb.get("gap_share", 0.35))
        if re.search(r"dense|thick|continuous|tall|tunnel|overhang", note, re.I) or getattr(self, "_manx_form", "") == "tall_gorse":
            gs_ *= float(mb.get("dense_gap_factor", 0.4))
        lo_h, hi_h = mb.get("hedge_piece_m", [6.0, 22.0])
        lh_ = (lo_h + hi_h) / 2
        lg_ = lh_ * gs_ / max(1.0 - gs_, 0.05)
        grow = max(h - bh, float(mb.get("growth_min_m", 0.35)))      # growth above the bank's top, as seen without the fringe
        pieces, at, on = [], 0.0, rr.random() > gs_
        while at < s[-1] - 0.5:
            ln_ = rr.uniform(lo_h, hi_h) if on else max(2.0, rr.uniform(0.5, 1.5) * lg_)
            b_ = min(at + ln_, s[-1])
            if s[-1] - b_ < 2.0:
                b_ = s[-1]
            pieces.append((at, b_, on and b_ - at >= 3.0))
            at, on = b_, not on
        sh = lay.mesh("Shrubs", "veg_shrubs", *d[mid_])
        looks_n, p_n = verdure.growth_mix(tr, fl_, "top")
        mix_c = dict(mb.get("gap_mix") or {"gorse": 0.45, "bramble": 0.25, "hawthorn": 0.1, "bracken": 0.12, "grass": 0.08})
        fls_ = float(mb.get("flower_share", 0.15))
        if "gorse" in mix_c:
            mix_c["gorse_flower"] = mix_c["gorse"] * fls_
            mix_c["gorse"] *= 1 - fls_
        mix = {k: 0.5 * v / sum(mix_c.values()) for k, v in mix_c.items()}
        for k, v in zip(looks_n, p_n):
            mix[k] = mix.get(k, 0.0) + 0.5 * float(v)
        looks, pk = list(mix), np.array(list(mix.values()), float)
        pk = pk / pk.sum()
        zb = surface(d[:, 0], d[:, 1]) + base
        base_h = float(mb.get("hedge_base_share", 0.8)) * bh
        hw_ = float(mb.get("hedge_width_share", 0.6)) * wb_
        for a_, b_, hedge_ in pieces:
            if hedge_:
                inner = (s > a_) & (s < b_)
                sp_ = np.r_[a_, s[inner], b_]
                dp = np.c_[np.interp(sp_, s, d[:, 0]), np.interp(sp_, s, d[:, 1])]
                hp = grow * rr.uniform(0.75, 1.15) + (bh - base_h)
                self._wall(lay, dp, hp, hw_, "hedge", surface, P, kind="Hedges", base=base + base_h)
                self.stats["manx_hedge_top_m"] = self.stats.get("manx_hedge_top_m", 0) + int(b_ - a_)
                continue
            # a gap: gorse, bramble and the odd hawthorn on the bank's top, a clump every gap_every_m
            at_ = a_ + rr.uniform(0.2, 1.0)
            ge0, ge1 = mb.get("gap_every_m", [1.0, 2.2])
            gg_ = hedges_r2.part(self.c, "grouped_growth")
            while gg_ is not None and at_ < b_ - 0.3:
                # hedges round 2 (T-058): the gap's growth in groups of one plant, sunk and shaded; keep x as many
                look = str(rr.choice(looks, p=pk))
                n_ = hedges_r2.group_n(rr, gg_)
                sz_ = float(gg_["size"])
                for _j in range(n_):
                    at_j = min(max(at_ + rr.uniform(-1.0, 1.0) * float(gg_["spread_m"]), a_), b_)
                    x_ = float(np.interp(at_j, s, d[:, 0])) + rr.normal(0, wb_ * 0.07)
                    y_ = float(np.interp(at_j, s, d[:, 1])) + rr.normal(0, wb_ * 0.07)
                    zt = float(np.interp(at_j, s, zb)) + bh * 0.92
                    if look == "hawthorn":
                        hh_, r_ = rr.uniform(1.0, 1.9) * max(grow, 0.6), rr.uniform(0.8, 1.3)
                    elif look in ("gorse", "gorse_flower", "bramble"):
                        hh_, r_ = rr.uniform(0.7, 1.1) * max(grow, 0.6), rr.uniform(0.6, 1.1)
                    else:
                        hh_, r_ = rr.uniform(0.45, 0.8), rr.uniform(0.45, 0.8)
                    hedges_r2.group_cards(sh, P, rr, look, x_, y_, zt, hh_ * sz_, r_ * sz_, gg_)
                self.stats["manx_gap_clumps"] = self.stats.get("manx_gap_clumps", 0) + n_
                at_ += rr.uniform(ge0, ge1) * n_ / float(gg_["keep"])
            while gg_ is None and at_ < b_ - 0.3:
                look = str(rr.choice(looks, p=pk))
                x_ = float(np.interp(at_, s, d[:, 0])) + rr.normal(0, wb_ * 0.07)
                y_ = float(np.interp(at_, s, d[:, 1])) + rr.normal(0, wb_ * 0.07)
                zt = float(np.interp(at_, s, zb)) + bh * 0.92
                if look == "hawthorn":
                    hh_, r_ = rr.uniform(1.0, 1.9) * max(grow, 0.6), rr.uniform(0.8, 1.3)
                elif look in ("gorse", "gorse_flower", "bramble"):
                    hh_, r_ = rr.uniform(0.7, 1.1) * max(grow, 0.6), rr.uniform(0.6, 1.1)
                else:
                    hh_, r_ = rr.uniform(0.45, 0.8), rr.uniform(0.45, 0.8)
                shrub_cards(sh, P, rr, look, x_, y_, zt, hh_, r_)
                self.stats["manx_gap_clumps"] = self.stats.get("manx_gap_clumps", 0) + 1
                at_ += rr.uniform(ge0, ge1)
            self.stats["manx_gap_m"] = self.stats.get("manx_gap_m", 0) + int(b_ - a_)
        self.stats["manx_banks"] = self.stats.get("manx_banks", 0) + 1

    def _on_pads(self, surface):
        """`surface`, standing on the junction pads where there are any (scenery.junction_layouts.barriers_on_pads,
        T-082). A height rule that is not the build's Surface (a landmark's fixed level) is left alone."""
        jl_ = getattr(self, "junction_layouts", None)
        if jl_ is None or not isinstance(surface, Surface) or not (jl_.cfg or {}).get("barriers_on_pads", True):
            return surface
        return OnPads(surface, jl_)

    # ---- one wire fence on the Mountain (T-084, docs/mountain-edge.md)
    def _one_fence_cfg(self):
        """scenery.mountain_one_fence when it is on, else None."""
        c = self.c.get("mountain_one_fence") or {}
        return c if c.get("enabled", False) else None

    def _one_fence_place(self, d, surface):
        """(station index, side 0 = L / 1 = R, set-back from the road's edge in m) of the points d (n x 2)."""
        i, o, _ = surface.station_offset(d[:, 0], d[:, 1])
        o = self.map_offset(i, o)
        return i, np.where(o > 0, 0, 1), np.abs(o) - self.half[i]

    def _one_fence_in(self, r):
        """True when a survey row starts inside the switch's stretch (survey stations)."""
        c = self._one_fence_cfg()
        try:
            return bool(c) and float(c.get("from_m", 0)) <= float(r["station_from_m"]) <= float(c.get("to_m", 1e9))
        except (TypeError, ValueError, KeyError):
            return False

    def _one_fence_mapped(self, r, surface):
        """True when the held-back mapped wire fences stand 3 m to double_m + 3 m back on the row's side along at least
        half of the row's stretch."""
        if "_one_fence_mask" not in self.__dict__:
            c = self._one_fence_cfg() or {}
            far = float(c.get("double_m", 15.0)) + 3.0
            m = np.zeros((len(self.st), 2), bool)
            for d, _h, _w in self.__dict__.get("_fence_jobs", []):
                i, col, sb = self._one_fence_place(d, surface)
                ok = (sb >= 3.0) & (sb <= far)
                for k in (-2, -1, 0, 1, 2):           # points every 2 m: fill the cells between them
                    m[np.clip(i[ok] + k, 0, len(self.st) - 1), col[ok]] = True
            self._one_fence_mask = m
        st = np.asarray(self.st)
        a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        k = np.flatnonzero((st >= a) & (st <= b))
        if not len(k):
            return False
        cols = (0, 1) if r["side"] == "B" else ((0,) if r["side"] == "L" else (1,))
        return all(self._one_fence_mask[k, c_].mean() >= 0.5 for c_ in cols)

    def _one_fence_defer(self, d, h, w, surface):
        """Holds back a mapped wire-fence piece inside the switch's stretch, to be drawn after the film's edges
        (_one_fence_draw). True when held."""
        c = self._one_fence_cfg()
        if not c or len(d) < 2:
            return False
        i, _, _ = surface.station_offset(d[:, 0], d[:, 1])
        s = np.asarray(self.st)[i]
        if not ((s >= float(c.get("from_m", 0))) & (s <= float(c.get("to_m", 1e9)))).any():
            return False
        self.__dict__.setdefault("_fence_jobs", []).append((np.asarray(d, float), h, w))
        return True

    def _one_fence_draw(self, lay, surface, P):
        """scenery.mountain_one_fence (T-084, Chris, drive of 0.39.1: "two layers of wired fencing in some places along
        the mountain, and there see some gaps too"). Two sources drew the same fence: the map's line (OSM, 8-15 m back,
        which does not stop the film's edge) and the film survey's (a fence_post_wire row, or the fence an open row's
        note names, at its set-back class). Where the film drew a wire fence, a mapped wire fence on the same side within
        double_m of it sideways is not drawn: one fence, the film's. Then a break of under close_gap_m between two fences
        at about the same set-back is closed, unless a junction mouth, the pit or an opening the film logs is in it."""
        c = self._one_fence_cfg()
        rec = self.__dict__.pop("_fence_rec", None)
        jobs = self.__dict__.pop("_fence_jobs", [])
        self._fence_early_done = True             # T-084 round 2: from here on no wire fence is held back as early
        if not c:
            return
        st = np.asarray(self.st)
        lo, hi = float(c.get("from_m", 0)), float(c.get("to_m", 1e9))
        dbl = float(c.get("double_m", 15.0))
        film = {}
        for d in rec or []:
            i, col, sb = self._one_fence_place(d, surface)
            for i_, c_, b_ in zip(i, col, sb):
                film.setdefault((int(c_), int(st[i_] // 2.0)), []).append(float(b_))
        drawn = [d for d in (rec or [])]
        dropped = 0
        r2 = bool(self.c.get("mountain_fence_r2", False))
        if r2:
            # T-084 round 2 (scenery.mountain_fence_r2): two mapped fences one behind the other (the Gooseneck's left,
            # 40,814-40,889: 3.8 and 9.9 m; the 360 lap 2025 2713-2719 s shows one, behind the parapet): the nearer
            # is drawn first and the other gives way to it as to a film fence. false = in the map's order, as 0.40.16
            jobs = sorted(jobs, key=lambda j_: float(np.median(self._one_fence_place(j_[0], surface)[2])))
        mapd = {}
        r2m = float(self.c.get("mountain_fence_r2_m", dbl))
        for d, h, w in jobs:
            i, col, sb = self._one_fence_place(d, surface)
            s = st[i]
            near = np.array([lo <= s_ <= hi and any(abs(b_ - f_) <= dbl for k in (-1, 0, 1)
                                                     for f_ in film.get((int(c_), int(s_ // 2.0) + k), ()))
                             for c_, s_, b_ in zip(col, s, sb)], bool)
            if r2:                              # a mapped fence already drawn 0.8 m to double_m off this one
                near |= np.array([lo <= s_ <= hi and any(0.8 <= abs(b_ - f_) <= r2m for k in (-1, 0, 1)
                                                          for f_ in mapd.get((int(c_), int(s_ // 2.0) + k), ()))
                                  for c_, s_, b_ in zip(col, s, sb)], bool)
            dropped += int(near.sum())
            for run in _runs(~near):
                if len(run) >= 2:
                    self._wall(lay, d[run], h, w, "fence_wire", surface, P)
                    drawn.append(d[run])
                    if r2:
                        for i_, c_, b_ in zip(i[run], col[run], sb[run]):
                            mapd.setdefault((int(c_), int(st[i_] // 2.0)), []).append(float(b_))
        self.stats["one_fence_map_dropped_pts"] = dropped
        gmax = float(c.get("close_gap_m", 0.0))
        if gmax > 0:
            self._one_fence_gaps(lay, surface, P, drawn, lo, hi, gmax, float(c.get("gap_setback_m", 1.5)),
                                 extra=(self.c.get("mountain_fence_r2_close") or []) if r2 else [])
        if r2:
            # every wire fence drawn after this (a cutting's top fence, a race-week tape drawn as posts and wire)
            # gives way where one already stands 0.8 m to double_m behind or in front of it (_fence_guard_keep)
            self._fence_guard = {"lo": lo, "hi": hi, "dbl": float(self.c.get("mountain_fence_r2_m", dbl)), "cells": film}
            for d in drawn:
                i, col, sb = self._one_fence_place(d, surface)
                for i_, c_, b_ in zip(i, col, sb):
                    film.setdefault((int(c_), int(st[i_] // 2.0)), []).append(float(b_))
            for d, h, w, b_, cl_ in self.__dict__.pop("_fence_early", []):
                self._wall(lay, d, h, w, "fence_wire", surface, P, base=b_, clumps=cl_)

    def _one_fence_gaps(self, lay, surface, P, drawn, lo, hi, gmax, dsb, extra=()):
        """Closes breaks of under gmax m between the end of one wire fence and the start of the next on the same side,
        their set-backs within dsb m, where no fence stands in the break and it holds no junction mouth, pit or film
        opening (self.survey_gap). The closing piece is straight, end to end."""
        st = np.asarray(self.st)
        n = len(st)
        free = np.ones((n, 2), bool)
        for m_ in ("mouth", "survey_gap"):
            if m_ in self.__dict__:
                free &= ~self.__dict__[m_]
        free &= ~self.junctions()
        free &= ~np.asarray(self.pit_rows, bool)[:, None]
        ends = []
        cover = np.zeros((n, 2), bool)
        for d in drawn:
            if len(d) < 2:
                continue
            i, col, sb = self._one_fence_place(d, surface)
            if sb.min() > 15.0:
                continue
            cs = int(np.bincount(col, minlength=2).argmax())
            cover[i[col == cs], cs] = True
            if st[i[-1]] < st[i[0]]:
                d, i, sb = d[::-1], i[::-1], sb[::-1]
            ends.append((cs, int(i[0]), int(i[-1]), float(sb[0]), float(sb[-1]), d[0], d[-1]))
        closed, metres = 0, 0.0
        for cs in (0, 1):
            mine = sorted((e for e in ends if e[0] == cs), key=lambda e: st[e[1]])
            for a in mine:
                if not lo <= st[a[2]] <= hi:
                    continue
                best, wide = None, False
                for b in mine:
                    g = st[b[1]] - st[a[2]]
                    # T-084 round 2 (scenery.mountain_fence_r2_close): a break a film shows fenced, named by its
                    # stations and side, is closed up to 45 m and 10 m of set-back apart (no film shows a gate there)
                    ex = any(e.get("side") == "LR"[cs] and float(e["from_m"]) - 6 <= st[a[2]] and
                             st[b[1]] <= float(e["to_m"]) + 6 for e in extra)
                    if (2.0 < g < gmax and abs(b[3] - a[4]) <= dsb or ex and 2.0 < g < 45.0 and abs(b[3] - a[4]) <= 10.0) \
                            and (best is None or g < st[best[1]] - st[a[2]]):
                        best, wide = b, ex
                if best is None:
                    continue
                k0, k1 = a[2] + 1, best[1]
                if k1 <= k0 or cover[k0:k1, cs].any() or not (wide or free[k0:k1, cs].all()):
                    continue
                L = float(np.linalg.norm(best[5] - a[6]))
                if L > (50.0 if wide else gmax * 1.5):
                    continue
                m = max(2, int(np.ceil(L / 2.0)) + 1)
                seg = a[6][None, :] + np.linspace(0.0, 1.0, m)[:, None] * (best[5] - a[6])[None, :]
                self._wall(lay, seg, 1.1, 0.06, "fence_wire", surface, P)
                cover[k0:k1, cs] = True
                closed += 1
                metres += L
        self.stats["one_fence_gaps_closed"] = closed
        self.stats["one_fence_gaps_closed_m"] = round(metres, 1)

    def _fence_guard_keep(self, d, surface):
        """scenery.mountain_fence_r2 (T-084 round 2): per point of a wire fence drawn after the Mountain's one-fence
        pass, False where another wire fence already stands 0.8 m to double_m behind or in front of it on the same side
        (inside the switch's stretch): Chris, drive of 0.39.1, "two layers of wired fencing in some places"."""
        g = self._fence_guard
        st = np.asarray(self.st)
        i, col, sb = self._one_fence_place(np.asarray(d, float)[:, :2], surface)
        return np.array([not (g["lo"] <= st[i_] <= g["hi"] and any(0.8 <= abs(b_ - f_) <= g["dbl"] for k in (-1, 0, 1)
                                                                    for f_ in g["cells"].get((int(c_), int(st[i_] // 2.0) + k), ())))
                         for i_, c_, b_ in zip(i, col, sb)], bool)

    def _t122_wall_box(self, lay, pb, side, P, surface):
        """T-122 (scenery.fences_t122.post_box): the wall-head pier at pb["at_m"] (lap stations) on the side, its road face
        flush with the wall's (the nearest stone wall the edges drew there: edge_log), capped, and a red wall box set in
        that face, pb["up_m"] up. Returns the box's offset (m, + left), or None (the map box stands as before) when no wall
        is drawn within 3 m of at_m.
        SEEN: the pier at the wall's head (360 lap 1,722.5-1,723.4 s, car film 1,462.5 s, 2023 onboard 522.35 s), the red
        patch in it (360 lap 1,724 s). ESTIMATED: the box in the road face, its size, the pier's size and height."""
        import landmark_models as lm_
        st_ = np.asarray(self.st, float)
        at_ = float(pb["at_m"])
        if not st_[0] <= at_ <= st_[-1]:
            return None
        i = int(np.clip(np.searchsorted(st_, at_), 0, len(st_) - 1))
        sg = 1.0 if side > 0 else -1.0
        c0 = np.array([self.pe[i], self.pn[i]])
        t = np.array([self.te[i], self.tn[i]])
        nl = np.array([self.le[i], self.ln[i]])
        best_ = None
        for d_, h_, w_, mat_, kind_, base_ in getattr(self, "edge_log", []):
            if mat_ not in ("stone_wall", "wall_moor", "wall_white") or base_ > 0.0:
                continue
            q = np.asarray(d_, float)[:, :2] - c0
            al = q @ t
            of = (q @ nl) * sg
            ok = (np.abs(al) <= 3.0) & (of > 0.5) & (of < 15.0)
            if not ok.any():
                continue
            k = int(np.argmin(np.where(ok, np.abs(al), 1e9)))
            face_ = float(of[k]) - w_ / 2
            if best_ is None or face_ < best_[0]:
                best_ = (face_, float(h_))
        if best_ is None:
            return None
        face_, wh_ = best_
        size_ = 0.6
        cen = c0 + nl * sg * (face_ + size_ / 2 - 0.05)
        z = float(surface(np.array([cen[0]]), np.array([cen[1]]))[0])
        hd = math.atan2(t[1], t[0])
        ph_ = wh_ + 0.3
        lm_._abox(lay, "Walls", "stone_manx", cen[0], cen[1], z - 0.1, P, size_, size_, ph_ + 0.1, hd)
        lm_._abox(lay, "Walls", "sill_stone", cen[0], cen[1], z + ph_, P, size_ + 0.08, size_ + 0.08, 0.08, hd)
        f = -nl * sg                                     # the pier's road face looks at the road
        mid = cen + f * (size_ / 2)
        v = np.array([-f[1], f[0]])                      # (b - a) x up = f: a to b along v
        z0_ = z + float(pb["up_m"])
        lm_.rect(lay, "post_red", cen, mid - v * 0.16, mid + v * 0.16, z0_, z0_ + 0.42, f, P, 0.02, "Furniture")
        lm_.rect(lay, "trim_black", cen, mid - v * 0.09, mid + v * 0.09, z0_ + 0.30, z0_ + 0.33, f, P, 0.03, "Furniture")
        self.stats["t122_wall_post_box"] = self.stats.get("t122_wall_post_box", 0) + 1
        return round(sg * face_, 2)

    def _t122_fence_trim(self, lay, d, h, w, top, surface, P):
        """T-122 (scenery.fences_t122.shape): a fix's top "C" puts a white capping rail along a close-board fence's top
        and "F" a concrete gravel board along its foot (33,241-33,280 R, 2023 onboard 673.6-674.4 s: a fence of about
        1.2 m on a concrete base under a white capping rail). Thin boxes, 6 triangles a 2 m piece each (fences_t122.box_strip)."""
        p_ = fences_t122.part(self.c, "shape")
        d = np.asarray(d, float)
        if p_ is None or len(d) < 2:
            return
        d = d[::max(1, int(round(2.0 / max(float(np.median(np.linalg.norm(np.diff(d[:, :2], axis=0), axis=1))), 1e-3))))] \
            if len(d) > 2 else d
        if len(d) < 2:
            return
        zg = surface(d[:, 0], d[:, 1])
        n_ = 0
        if "C" in top:
            ch_ = float(p_["cap_h_m"])
            n_ += fences_t122.box_strip(lay, d[:, :2], zg + h, zg + h + ch_, w / 2 + float(p_["cap_over_m"]), p_["cap_look"], P)
            self.stats["t122_cap_rail_m"] = self.stats.get("t122_cap_rail_m", 0) + int(round(float(
                np.linalg.norm(np.diff(d[:, :2], axis=0), axis=1).sum())))
        if "F" in top:
            bh_ = float(p_["board_h_m"])
            n_ += fences_t122.box_strip(lay, d[:, :2], zg - 0.05, zg + bh_, w / 2 + float(p_["board_over_m"]), p_["board_look"], P)
            self.stats["t122_gravel_board_m"] = self.stats.get("t122_gravel_board_m", 0) + int(round(float(
                np.linalg.norm(np.diff(d[:, :2], axis=0), axis=1).sum())))
        self.stats["t122_trim_tris"] = self.stats.get("t122_trim_tris", 0) + n_

    def _wall(self, lay, d, h, w, mat, surface, P, kind=None, base=0.0, clumps=True):
        if mat == "fence_wire" and kind is None and len(d) > 1 and self.c.get("mountain_fence_r2", False) \
                and "_fence_rec" not in self.__dict__ and "_fence_guard" not in self.__dict__ \
                and not self.__dict__.get("_fence_early_done") and self._one_fence_cfg():
            # (the one-fence pass sets _fence_early_done as it starts: its own fences are not early)
            # T-084 round 2: a wire fence drawn before the one-fence pass (a cutting's top fence: the Verandah 48,820 R,
            # 3.4 m in front of the mapped one at 8.6 m) waits and is drawn after it, through the guard
            c_ = self._one_fence_cfg()
            st_ = np.asarray(self.st)[surface.station_offset(np.asarray(d)[:, 0], np.asarray(d)[:, 1])[0]]
            if ((st_ >= float(c_.get("from_m", 0))) & (st_ <= float(c_.get("to_m", 1e9)))).any():
                self.__dict__.setdefault("_fence_early", []).append((np.asarray(d, float), h, w, base, clumps))
                return
        if mat == "fence_wire" and self.__dict__.get("_fence_guard") and len(d) > 1 \
                and not self.__dict__.get("_fence_guard_in"):
            keep_ = self._fence_guard_keep(d, surface)
            if not keep_.all():
                self.stats["fence_r2_guard_dropped_pts"] = self.stats.get("fence_r2_guard_dropped_pts", 0) + int((~keep_).sum())
                self._fence_guard_in = True
                try:
                    for run_ in _runs(keep_):
                        if len(run_) >= 2:
                            self._wall(lay, np.asarray(d)[run_], h, w, mat, surface, P, kind=kind, base=base, clumps=clumps)
                finally:
                    self._fence_guard_in = False
                return
        if mat == "fence_wire" and self.__dict__.get("_fence_guard") and len(d) > 1:
            st_ = np.asarray(self.st)
            i_, c_, b_ = self._one_fence_place(np.asarray(d, float)[:, :2], surface)
            for a1, a2, a3 in zip(i_, c_, b_):
                self._fence_guard["cells"].setdefault((int(a2), int(st_[a1] // 2.0)), []).append(float(a3))
        if mat == "fence_wire" and kind is None and self.__dict__.get("_fence_rec") is not None:
            self._fence_rec.append(np.array(d, float)[:, :2])   # a film wire fence (T-084, _one_fence_draw)
        if kind == "RaceDay":
            surface = self._on_pads(surface)     # T-082: a race barrier on a junction's tarmac stands on the tarmac
        if kind in (None, "Walls", "Hedges") and len(d) > 1 and self.__dict__.get("_t106_clear") \
                and not self.__dict__.get("_t106_in") and not mat.startswith(("board_", "ad_", "air_fence", "banner")):
            # T-106 (scenery.junction_fixes clear_edges, switch mouths_clear_t106): an edge stops where it stands on the
            # tarmac of a side road the films show open (_t106_cut). false = drawn across it, as 0.40.5
            pcs_ = self._t106_cut(d, w, mat)
            if pcs_ is not None:
                self._t106_in = True
                try:
                    for q_ in pcs_:
                        self._wall(lay, q_, h, w, mat, surface, P, kind=kind, base=base, clumps=clumps)
                finally:
                    self._t106_in = False
                return
        if mat == "hedge" and kind in (None, "Hedges") and len(d) > 1 and not self.__dict__.get("_mouth_cut_in"):
            mc_ = hedges_r4.part(self.c, "mouth_cut")
            if mc_ is not None:
                # T-098 (scenery.hedges_r4.mouth_cut): a hedge stops where its line crosses a side road's or junction's
                # tarmac well back from the course (Governor's Bridge, 59,845 L: a mapped hedge stood on the roundabout's
                # pad). false = drawn across it, as 0.40.2
                pcs_ = hedges_r4.cut_pieces(d, lambda e_, n_: self._on_junction_tarmac(e_, n_, 0.5 * float(w)), self._past_edge, mc_)
                if pcs_ is not None:
                    d_ = np.asarray(d, float)
                    self.stats["hedges_r4_mouth_cut_lines"] = self.stats.get("hedges_r4_mouth_cut_lines", 0) + 1
                    self.stats["hedges_r4_mouth_cut_m"] = round(self.stats.get("hedges_r4_mouth_cut_m", 0.0) + float(
                        np.linalg.norm(np.diff(d_[:, :2], axis=0), axis=1).sum() - sum(
                            np.linalg.norm(np.diff(q_, axis=0), axis=1).sum() for q_ in pcs_)), 1)
                    self._mouth_cut_in = True
                    try:
                        for q_ in pcs_:
                            self._wall(lay, q_, h, w, mat, surface, P, kind=kind, base=base, clumps=clumps)
                    finally:
                        self._mouth_cut_in = False
                    return
        if mat == "hedge" and base == 0.0 and kind in (None, "Hedges") and self.c.get("leaf_cards", True):
            # v16q captures (c006_018, c011_020, c015_024, c018_006; run-v16q-captures): hedges stood as sheer boxes
            # 3 to 6 m tall. A roadside hedge is cut to about 1.5-2.5 m; what stands taller in the films is trees
            # grown out of it. So the hedge is held to scenery.hedge_max_m and the height it loses comes back as
            # hedgerow trees, closer together. ESTIMATED cap; the trees' positions are a rule, not seen.
            cap = float(self.c.get("hedge_max_m", 2.6))
            if getattr(self, "_frame_h", False) and self.c.get("film_edge_heights_uncapped", True):
                # a height read off a film frame (data/edge_heights_film.csv) is the hedge as the rider sees it, not
                # a hedge grown out into trees: not held to the cap (0.30.0, Milntown 36,621-36,680 R: the 3.5 m ivy
                # hedge bank was cut to 2.6 m and measured 2.7-3.1 m in the 0.29.0 film check). false = capped, as 0.29.0
                cap = max(cap, h)
            if getattr(self, "_tall_r2", False):
                cap = max(cap, h)                    # hedges_r2.tall_hedges: the film's tall hedge, not trees
            self._hedge_tall = h > cap + 0.6
            h = min(h, cap)
        # every wall, hedge, bank, fence and barrier drawn is logged, so the crowd can stand behind a real edge
        # (pipeline/crowds.py edge_map; Chris v16q: spectators stood in front of the hedges)
        self.__dict__.setdefault("edge_log", []).append((np.asarray(d, float), float(h), float(w), mat, kind, float(base)))
        fb_ = getattr(self, "_film_hedge_bank", None)
        # with heights by survey class (scenery.survey_heights) a film hedge bank of the "mid" class (about 0.9 m of body)
        # still stands on its bank; the 1.2 m gate was for the old table, where every hedge bank was 1.2 m or more
        gate_ = 0.8 if (fb_ and (self.c.get("survey_heights") or {}).get("enabled", False)) else 1.2
        ivy_ = mat == "hedge" and getattr(self, "_ivy_face", False)
        if ivy_ and base == 0.0:
            self.stats["ivy_face_runs"] = self.stats.get("ivy_face_runs", 0) + 1
            ib_ = float(getattr(self, "_ivy_base", 0.0) or 0.0)
            if ib_ > 0.0 and kind in (None, "Hedges") and len(d) > 1:
                # scenery.ivy_face.stone_base (15 Dec, after 0.33.0): where the frames show stone at the foot of an ivy
                # face (data/ivy_stone_base.csv, SEEN per row: 1,631 L, 3,920 L, 8,906 R, 24,768 R), a stone wall to the
                # height the frames show, set 6 cm behind the leaves, and the ivy face from its top to the same total
                # height (the reverted 'stone bank with the hedge on top' came out 0.5-0.9 m short at 29,905 R).
                # ESTIMATED: each base's height, the 6 cm.
                bh_ = min(ib_, h - 0.5)
                if bh_ >= 0.15:
                    self._plain_stone_top = True             # its top is under the leaves: no coping stones (stone_walls)
                    self._wall(lay, d, bh_, max(w - 0.12, 0.3), "stone_wall", surface, P, kind="Walls", base=base, clumps=False)
                    self._plain_stone_top = False
                    self.stats["ivy_stone_base_m"] = self.stats.get("ivy_stone_base_m", 0) + \
                        int(float(np.sum(np.linalg.norm(np.diff(np.asarray(d, float)[:, :2], axis=0), axis=1))))
                    return self._wall(lay, d, h - bh_, w, mat, surface, P, kind=kind, base=base + bh_, clumps=clumps)
        if (mat == "hedge" and base == 0.0 and kind in (None, "Hedges") and self.c.get("hedge_on_bank", True) and not ivy_
                and len(d) > 1 and h > gate_ and self.c.get("leaf_cards", True)
                and (self._on_bank(d, surface) if getattr(self, "_film_hedge_bank", None) is None else self._film_hedge_bank)):
            # A Manx hedge is a sod or stone bank with the hedge growing on top, not a wall of leaves from the
            # ground (Run 12 stills: 3-4 m flat leaf boxes on nearly every rural stretch). The bank takes
            # `hedge_bank_share` of the height (held to 0.7-1.3 m, varied per hedge), grassed, with the hedge
            # above it, narrower and set back a little. ESTIMATED proportions (Manx sod hedges, film frames).
            if getattr(self, "_manx_gappy", False) and self.c.get("film_verdure", True) and \
                    verdure.decode(getattr(self, "_edge_traits", None))["style"] != "c":
                return self._manx_bank(lay, d, h, w, surface, P, base)
            rr = rng_for(("hedge_bank_h", round(float(d[0, 0]), 1), round(float(d[0, 1]), 1)))
            bh = float(np.clip(h * self.c.get("hedge_bank_share", 0.45), min(0.7, 0.5 * h), 1.3) * rr.uniform(0.85, 1.15))
            wb_ = max(w + 0.6, 1.4)
            self._bank_under_hedge = True
            self._wall(lay, d, bh, wb_, "bank", surface, P, kind="Walls", base=base, clumps=False)
            self._bank_under_hedge = False
            # the hedge as wide as its bank's shoulder (was 0.8 of the hedge width, so the bank stood 0.3-0.45 m proud of
            # the leaves as a bare step along 21 km of the Ballacraine-Ballaugh sides; the 2023 onboard shows the hedge
            # overhanging its bank, e.g. 461-467 s Westwood, 529-539 s Bishopscourt to Alpine)
            if self.c.get("film_verdure", True) and verdure.decode(getattr(self, "_edge_traits", None))["style"] != "c":
                # 12 Dec, item 5 (s3: "hedge banks are planed turf slabs", 28,500-29,300 m): an unclipped hedge grows
                # down over its bank. It starts at the top of the bank's steep lower face (45 % of the bank's height) and
                # is as wide as the bank there, so only that low face shows under the leaves, in earth or stone.
                # A clipped hedge keeps its bank in view, as at 28,100 m left. ESTIMATED proportions.
                self._hedge_over_bank = True      # holds the bulge inside the bank's foot (the hedge is collidable)
                self._wall(lay, d, max(h - 0.45 * bh, min(0.9, 0.6 * h)), wb_ * 0.84, "hedge", surface, P, kind="Hedges", base=base + 0.45 * bh)
                self._hedge_over_bank = False
            else:
                self._wall(lay, d, max(h - bh, 0.6) + 0.3, w * self.c.get("hedge_on_bank_width", 1.0), "hedge", surface, P, kind="Hedges",
                           base=base + bh - 0.3)
            self.stats["hedges_on_banks"] = self.stats.get("hedges_on_banks", 0) + 1
            return
        if len(d) > 1 and self.c.get("race_barrier_models", True):
            # race barriers are modelled in street_furniture (v16r, Chris: "thin pieces without an end or any depth")
            zg = surface(d[:, 0], d[:, 1]) + base
            if mat.startswith(("board_", "ad_")) or mat == "banner" or (mat.startswith("air_fence") and w <= 0.6):
                # one-colour boards at the slow corners, printed hoardings, and the sheeted blocks that stand in for bales
                sf.sheeted_barrier(lay, d, zg, P, h, max(w, 0.12), mat, kind or "RaceDay", board=mat.startswith("ad_"),
                                   offset_of=getattr(surface, "station_offset", None),
                                   supports=str(self.c.get("board_supports", "behind")))
                self.stats["sheeted_barrier_m"] = self.stats.get("sheeted_barrier_m", 0) + int(np.linalg.norm(np.diff(d, axis=0), axis=1).sum())
                return
            if mat == "barrier_red_white" and w >= 0.3:
                self.stats["red_white_blocks"] = self.stats.get("red_white_blocks", 0) + sf.block_barrier(lay, d, zg, P, min(h, 1.1), min(w, 0.6), kind or "RaceDay")
                return
            if mat.startswith(("air_fence", "af_ad_")) and w > 0.3:
                self.stats["air_fence_m"] = self.stats.get("air_fence_m", 0) + int(
                    sf.air_fence(lay, d, zg, P, h, min(w, 0.8), mat, kind or "Walls", board=mat.startswith("af_ad_")))
                return
        if mat.startswith(("air_fence", "af_ad_")) and self.c.get("air_fence_pillow", True) and len(d) > 1 and w > 0.3:
            return self._air_fence(lay, d, h, w, mat, surface, P, kind, base)
        ends = None
        t133_fr_ = None                             # T-133 billow: the fringe's extra rise per point (set with the crowns)
        if mat in ("hedge", "bank", "rock") and self.c.get("leaf_cards", True) and len(d) > 1 and self.c.get("hedge_round_ends", True):
            # rounded ends (v16q c018_018: hedge blocks ended in a cut face): points 0.5 and 1.4 m in from each
            # end, where the hedge is drawn lower and narrower. ESTIMATED shape.
            d = np.asarray(d, float)
            s0 = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
            if s0[-1] > 4.0:
                extra = [0.5, 1.4, s0[-1] - 1.4, s0[-1] - 0.5]
                s1 = np.unique(np.r_[s0[(s0 < 0.2) | (s0 > s0[-1] - 0.2) | ((s0 > 1.8) & (s0 < s0[-1] - 1.8))], extra])
                d = np.c_[np.interp(s1, s0, d[:, 0]), np.interp(s1, s0, d[:, 1])]
                e = np.minimum(s1, s1[-1] - s1) / 1.4
                ends = np.clip(e, 0, 1) ** 0.6
        z = surface(d[:, 0], d[:, 1]) + base
        t = np.gradient(d, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        nrm = np.c_[-t[:, 1], t[:, 0]] * (w / 2)
        L, R = d + nrm, d - nrm
        # a bank inside a moor patch (scenery.moor_cover.patches with bank_moor: the Gooseneck's inside) is in the moor's
        # own ground material, face and top, as the Mountain's cut slopes above moor_bank_above_m
        moor_here = mat == "bank" and self._in_moor_patch(surface, d[len(d) // 2])
        m = lay.mesh(kind or ("Walls" if mat != "hedge" else "Hedges"), "moor_bank" if moor_here else mat, *d[len(d) // 2])
        board = mat.startswith(("ad_", "af_ad_")) or mat in ("fence_wire", "fence_heras")
        # rock (a cutting) is shaped and clothed like a bank (12 Dec: it stood as a sheer flat-topped slab, 5 m at Glen Helen)
        rural = mat in ("bank", "stone_wall", "hedge", "rock") and self.c.get("leaf_cards", True)
        # scenery.stone_walls (pipeline/stone_walls.py): bare stone walls topped stone by stone, as the films show them
        tops_ = rural and mat == "stone_wall" and w > 0.2 and len(d) > 1 and not getattr(self, "_plain_stone_top", False) \
            and bool(stone_walls.settings(self.c)["enabled"])
        s_all = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        hk = np.full(len(d), float(h))
        top_m = m
        shaggy = False
        bank_round = False
        seam4_k = seam4_hi = None                   # hedges round 4 bank_seam: where a bank face's materials meet
        crown_h = crown_xy = Ls = Rs = None          # hedge_form (set for a hedge when scenery.hedge_form is on)
        self._surf = surface
        # what the film note says of this stretch (verdure.traits, set by _survey_edges), and the stretch's own rule
        tr = verdure.decode(getattr(self, "_edge_traits", None))
        veg = self.c.get("film_verdure", True) and rural
        mid_ = len(d) // 2
        sg_f = 1.0                                  # +1: the face on the +nrm side looks at the road
        fl_ = {}
        if rural and len(d) > 1:
            if getattr(self, "_hull_kd", None) is None:
                self._hull_kd = cKDTree(np.c_[self.pe, self.pn])
            un_ = nrm[mid_] / max(np.linalg.norm(nrm[mid_]), 1e-9)
            qa, qb = self._hull_kd.query(d[mid_] + un_), self._hull_kd.query(d[mid_] - un_)
            sg_f = 1.0 if qa[0] < qb[0] else -1.0
            fl_ = self.flavour(int(qa[1]))
        seed_ = (round(float(d[0, 0]), 1), round(float(d[0, 1]), 1))
        clipped = False
        said_clipped = False                        # the film calls it clipped (kept when a tall one is loosened)
        body_mat_ = mat                             # the body's material (hedges_r5.clipped_material: hedge_clipped)
        tint_k = None
        if rural:
            # hand-built boundaries are never level: height wanders over 5-15 m (stable per wall), and the
            # sides lean in (a Manx sod hedge is battered, about half as wide on top, and grassed over)
            ph = rng_for(("wall", *seed_)).uniform(0, 2 * np.pi, 3)
            hk = h * (1 + 0.10 * np.sin(2 * np.pi * s_all / 13.0 + ph[0]) + 0.06 * np.sin(2 * np.pi * s_all / 5.3 + ph[1])
                      + 0.03 * np.sin(2 * np.pi * s_all / 2.1 + ph[2]))
            if tops_:
                # 16 Dec (Chris: "the shape is not realistic, especially the top"): no film frame shows a stone wall whose top
                # waves by 0.2-0.3 m over 5-13 m, as these sines draw it; a few per cent, the stones give the rest
                hk = h * stone_walls.top_wander(d[:, 0], d[:, 1], float(stone_walls.settings(self.c)["height_vary"]))
            if getattr(self, "_level_top", False) and mat == "stone_wall":
                # a built wall with a level mortar coping (track.yaml grandstand.exit_wall.level_top): the start-line wall
                # waved 0.2-0.3 m in 0.30.0 where the film's top is level (2023 14.06 s). 1 % of wander keeps it hand-built
                hk = h * (1 + 0.01 * np.sin(2 * np.pi * s_all / 5.3 + ph[1]))
            if mat == "hedge":
                # field hedges are cut unevenly and grow out between cuts (Run 12 stills: a ruler-straight top on
                # every hedge). Knob scenery.hedge_top_vary (0 = level).
                hv = self.c.get("hedge_top_vary", 1.0)
                rr_ = rng_for(("hedge_top", *seed_))
                if veg:
                    # 12 Dec, item 5 (accuracy pass: "hedge too regular", 15,500 m left and others): the top was two sine
                    # waves, so every hedge rose and fell in the same rhythm. Now a random wander that never repeats, and
                    # how much depends on what the film says of the hedge: clipped or trimmed hedges (173 rows) stay
                    # nearly level; a hedge the note calls tall, overgrown, thorn or with trees (2023 film 20,700 m right,
                    # 28,500 m left) swells, has gappy dips and shoots left to grow out; the rest lie between.
                    # SEEN: clipped or ragged, per row. ESTIMATED: the amplitudes.
                    clipped = tr["style"] == "c"
                    said_clipped = clipped
                    cmax_ = (self.c.get("hedge_form") or {}).get("clipped_max_m") if (self.c.get("hedge_form") or {}).get("enabled") else None
                    if clipped and cmax_ is not None and h + base > float(cmax_):
                        # a tall "trimmed" hedge is cut on its face as far up as the flail reaches; above that it grows
                        # loose (2023 film 669.5 s, Kerrowmoar right: "very tall trimmed hedge about 2.5 to 3 m", a leafy,
                        # lumpy mass, drawn as a planed slab in v16v). ESTIMATED threshold (hedge_form.clipped_max_m).
                        clipped = False
                        tr = {**tr, "style": "-"}
                        self.stats["hedge_tall_clipped_loosened"] = self.stats.get("hedge_tall_clipped_loosened", 0) + 1
                    amp = {"c": 0.045, "r": 0.22, "-": 0.13}[tr["style"]] * hv
                    # a short stub of hedge (between two drives, under 25 m) keeps a calmer top: full dips and shoots on
                    # 8 m of hedge read as spikes (render, 28,300 m right)
                    short_ = float(min(1.0, s_all[-1] / 25.0))
                    amp *= 0.4 + 0.6 * short_
                    hk = h * (1 + verdure.wander(s_all, rr_, rr_.uniform(9, 18), amp) + verdure.wander(s_all, rr_, rr_.uniform(3, 5.5), amp * 0.5))
                    if not clipped and hv > 0:
                        ragged_ = tr["style"] == "r"
                        hk += h * verdure.events(s_all, rr_, (12, 40) if ragged_ else (30, 90), (4, 8), -0.36 * short_)
                        hk += h * verdure.events(s_all, rr_, (14, 45) if ragged_ else (35, 110), (4, 7), 0.30 * short_)
                    if not said_clipped:                # the film's word: a tall clipped hedge gets no crowns either
                        bw_ = h * short_ * hedge_billow(s_all, seed_, tr["style"], self.c)
                        bl133_ = hedge_forms.part("billow")
                        if bl133_ is not None:
                            # T-133 billow: the body carries body_share of the crowns (sampled at the hedge's 2 m points, a
                            # 2.5-5.5 m crown 0.9 m proud was a bare pyramid); the leafy fringe takes up to fringe_m more
                            bw_, fr133_ = hedge_forms.split_billow(bw_, bl133_)
                            t133_fr_ = (len(d), fr133_)
                        hk = hk + bw_
                        if bw_.any():
                            self.stats["hedge_billow_m"] = self.stats.get("hedge_billow_m", 0) + int(s_all[-1])
                            self.stats["hedge_billow_ptp_sum"] = self.stats.get("hedge_billow_ptp_sum", 0.0) + float(np.ptp(bw_)) * float(s_all[-1])
                    hk = np.maximum(hk, min(0.5, 0.6 * h))      # a low hedge (survey class "low") may stand under 0.5 m
                    # the leaf colour drifts along the hedge (hawthorn, blackthorn, bramble, fresh growth): a tint per
                    # point, 0.84 to 1.0 with a little yellow-blue drift. ESTIMATED.
                    tv = 0.92 + verdure.wander(s_all, rr_, rr_.uniform(12, 30), 0.08)
                    tq = verdure.wander(s_all, rr_, rr_.uniform(15, 40), 0.05)
                    tn2_ = hedges_v2_part(self.c, "tint")
                    if tn2_ is not None:
                        # hedges v2 tint (review-v0.37.0 5.3 item 3): with vertex colour seen in the game the hedges
                        # read olive with a yellow mottle (16,854 m L against the 2023 film, 359.3 s: greener). The
                        # drift's warm (yellow) end capped at warm_max; its blue end kept.
                        tq = np.minimum(tq, float(tn2_.get("warm_max", 0.02)))
                    tint_k = np.clip(np.c_[tv * (1 + tq), tv, tv * (1 - tq)], 0.0, 1.0)
                    if getattr(self, "_ivy_face", False):
                        # an ivy face (scenery.ivy_face): darker, bluer leaves than hawthorn. ESTIMATED tint
                        iv_t_ = (self.c.get("ivy_face") or {}).get("tint", [0.82, 0.9, 0.84])
                        ck5_ = hedges_r5.part(self.c, "conker_tone") if getattr(self, "_neat_bank", None) else None
                        if ck5_ is not None:
                            # hedges round 5 conker_tone (T-091): the Conker Fields' ivy in the clipped top's tone (SEEN
                            # 2023 onboard 726-730 s: one leafy face from the foot to the top, no darker band below)
                            iv_t_ = ck5_["ivy_tint"]
                            self.stats["hedges_r5_conker_ivy_runs"] = self.stats.get("hedges_r5_conker_ivy_runs", 0) + 1
                        tint_k = np.clip(tint_k * np.array(iv_t_, float), 0.0, 1.0)
                    if getattr(self, "_manx_wall", False):
                        # Manx banks (capture review 0.19.2 WP1 fix 4): the hedges read lime against the films' olive;
                        # darker and less yellow-green (green and blue down more than red). ESTIMATED factors.
                        lt_ = (self.c.get("manx_banks") or {}).get("leaf_tint", [0.9, 0.84, 0.78])
                        if tn2_ is not None and tn2_.get("leaf_tint") is not None:
                            lt_ = tn2_["leaf_tint"]            # hedges v2: as dark, less yellow (see config)
                        tint_k = np.clip(tint_k * np.array(lt_, float), 0.0, 1.0)
                else:
                    ph2 = rr_.uniform(0, 2 * np.pi, 2)
                    swell = 0.14 * np.sin(2 * np.pi * s_all / rr_.uniform(20, 40) + ph2[0]) + 0.08 * np.sin(2 * np.pi * s_all / rr_.uniform(7, 11) + ph2[1])
                    hk = np.maximum(hk * (1 + hv * swell), 0.5)
            cm5_ = hedges_r5.part(self.c, "clipped_material") if (mat == "hedge" and veg and clipped and said_clipped) else None
            if cm5_ is not None and s_all[-1] >= float(cm5_["min_run_m"]):
                # hedges round 5 clipped_material (T-091): a hedge the film calls clipped (and not loosened as too tall)
                # in its own material: the same leaves, no bush-mass macro (T-113 round 3 mottled every hedge; the films
                # show an even clipped face, 33,300 L, 35,880 R). Runs under min_run_m stay in `hedge` (draw calls).
                # No face is drawn yet, so the body's mesh is fetched again in the other material.
                body_mat_ = str(cm5_["material"])
                m = top_m = lay.mesh(kind or "Hedges", body_mat_, *d[len(d) // 2])
                self.stats["hedges_r5_clipped_material_m"] = self.stats.get("hedges_r5_clipped_material_m", 0.0) + round(float(s_all[-1]), 1)
            if ends is not None:
                ce_ = hedges_v2_part(self.c, "clipped_ends")
                if mat == "hedge" and (clipped or said_clipped) and ce_ is not None:
                    # hedges v2 (T-014): a hedge the film calls clipped (also one over clipped_max_m, loosened on top) ends
                    # in a cut face, as the films show at drives and gates (2023
                    # onboard 18.0 s, 200 m R; 128.5 s, 5,150 m L), not a 1.4 m ramp to 30 % of its height (render of
                    # 0.36.0 at 200 m R: a loaf with a long sloping end). ESTIMATED: the end's height and width shares.
                    hk = hk * (float(ce_.get("height", 0.88)) + (1.0 - float(ce_.get("height", 0.88))) * ends)
                    nrm = nrm * (float(ce_.get("width", 0.8)) + (1.0 - float(ce_.get("width", 0.8))) * ends)[:, None]
                else:
                    hk = hk * (0.30 + 0.70 * ends)
                    nrm = nrm * (0.45 + 0.55 * ends)[:, None]
                L, R = d + nrm, d - nrm
            lean = {"bank": 0.25, "stone_wall": 0.85, "hedge": 0.8 if not clipped else 0.9, "rock": 0.35}[mat]
            Lt, Rt = d + nrm * lean, d - nrm * lean
            if mat == "hedge" and self.c.get("hedge_shaggy", True):
                # each face bulges out at mid-height by 10-40 % of the half-width, varying along the hedge on
                # two scales, and the top edge wanders in and out (ESTIMATED from film frames: field hedges are
                # rounded and uneven, never a planed slab)
                rr_s = rng_for(("hedge_shag", *seed_))
                ps = rr_s.uniform(0, 2 * np.pi, 4)
                if veg:
                    ba = 0.07 if clipped else 0.30 if tr["style"] == "r" else 0.24
                    bl = ba + verdure.wander(s_all, rr_s, 7.0, ba * 0.5) + verdure.wander(s_all, rr_s, 2.6, ba * 0.25)
                    br = ba + verdure.wander(s_all, rr_s, 7.5, ba * 0.5) + verdure.wander(s_all, rr_s, 2.9, ba * 0.25)
                    tw = verdure.wander(s_all, rr_s, 3.5, 0.03 if clipped else 0.10)
                    if getattr(self, "_hedge_over_bank", False):
                        bl, br = np.minimum(bl, 0.18), np.minimum(br, 0.18)
                else:
                    bl = 0.25 + 0.10 * np.sin(2 * np.pi * s_all / 6.5 + ps[0]) + 0.05 * np.sin(2 * np.pi * s_all / 2.3 + ps[1])
                    br = 0.25 + 0.10 * np.sin(2 * np.pi * s_all / 7.1 + ps[2]) + 0.05 * np.sin(2 * np.pi * s_all / 2.7 + ps[3])
                    tw = 0.08 * np.sin(2 * np.pi * s_all / 3.3 + ps[0] + ps[2])
                Lm, Rm = d + nrm * (1.0 + bl)[:, None], d - nrm * (1.0 + br)[:, None]
                Lt, Rt = d + nrm * (lean + tw)[:, None], d - nrm * (lean - tw)[:, None]
                shaggy = True
                hf_ = self.c.get("hedge_form") or {}
                if hf_.get("enabled", False) and len(d) > 1:
                    # the hedge's own form in its one level (review-v16v 3, 13 Dec: the near detail cost 1.6 M lap
                    # triangles and did not show; it is off for hedges and this is drawn instead, at every distance).
                    # A rounded shoulder on the road face (0.78 of the height, standing out toward the bulge) and a
                    # crown: the top rises to a ridge that wanders off the centre line, higher and lumpier where the
                    # hedge is not clipped. From the rider's eye the top of a low or mid hedge is in view (survey
                    # heights), so a flat lid read as a slab. SEEN: rounded, uneven tops (2023 film 358 s right, 461-467
                    # s). ESTIMATED: the proportions. +2 quads a segment against the plain hedge.
                    rr_f = rng_for(("hedge_form", *seed_))
                    hw_ = np.linalg.norm(nrm, axis=1)
                    un_f = nrm / np.maximum(hw_, 1e-9)[:, None]
                    rise_ = float(hf_.get("crown", 0.4)) * (0.35 if clipped else 1.0)
                    crown_h = np.maximum(rise_ * hw_ * (1.0 + verdure.wander(s_all, rr_f, 2.4, 0.45)), 0.0)
                    if ends is not None:
                        crown_h = crown_h * ends
                    crown_xy = d + un_f * verdure.wander(s_all, rr_f, 5.0, 0.25 * float(np.median(hw_)))[:, None]
                    sh_ = float(hf_.get("shoulder", 0.7))
                    Ls = d + nrm * (sh_ * (1.0 + bl) + (1 - sh_) * (lean + tw))[:, None]
                    Rs = d - nrm * (sh_ * (1.0 + br) + (1 - sh_) * (lean - tw))[:, None]
            if mat in ("bank", "rock"):
                top_m = lay.mesh(kind or "Walls", "moor_bank" if moor_here else "grass_verge", *d[len(d) // 2])
                if self.c.get("bank_rounded", True) and w >= 1.0:
                    # v16r Glen Helen (14,700 m) drew sod banks as flat-faced dark slabs, "walls 2-3 m high". The 2023
                    # onboard (305-310 s) shows rounded mounds of long grass and fern.
                    # 12 Dec, item 5: the accuracy pass still found "flat-topped turf wedges" (s1, s3, s4): the first
                    # rounding had one shoulder and a level top a quarter of the width across. Now the Manx sod hedge's
                    # own section: a steep lower face (the stone-faced part, about 74 degrees to 45 % of the height), a
                    # battered upper face, a rounded shoulder and a crown that is a ridge, not a table; every line of it
                    # wanders along the bank without repeating, and the crest slumps here and there. The far side, which
                    # the rider never sees, is two plain faces. SEEN: the rounded, uneven form (2023 film 15,100 m left,
                    # 40,000 m right, 54,800 m right). ESTIMATED: the section's proportions and the wander.
                    rr_b = rng_for(("bank_face", *seed_))
                    rough = 1.0 if tr["face"] != "b" else 0.5            # a mown bank is smoother
                    hk = h * (1 + verdure.wander(s_all, rr_b, rr_b.uniform(14, 26), 0.11 * rough) + verdure.wander(s_all, rr_b, rr_b.uniform(5, 8), 0.05 * rough)
                              + verdure.events(s_all, rr_b, (25, 80), (4, 9), -0.22 * rough))
                    if ends is not None:
                        hk = hk * (0.30 + 0.70 * ends)
                    # rings of the section: (share of the half-width out from the centre line, share of the height)
                    ring_a = [np.full(len(d), 1.0),
                              0.80 + verdure.wander(s_all, rr_b, 9.0, 0.06 * rough),
                              0.50 + verdure.wander(s_all, rr_b, 11.0, 0.08 * rough),
                              0.17 + verdure.wander(s_all, rr_b, 7.0, 0.05 * rough),
                              verdure.wander(s_all, rr_b, 8.0, 0.10)]                                   # the ridge
                    ring_b = [np.zeros(len(d)), 0.45 + verdure.wander(s_all, rr_b, 10.0, 0.05), 0.80 + verdure.wander(s_all, rr_b, 9.0, 0.04),
                              np.full(len(d), 0.96), np.full(len(d), 1.0)]
                    if not veg:
                        ring_a = [np.full(len(d), v_) for v_ in (1.0, 0.80, 0.50, 0.17, 0.0)]
                        ring_b = [np.full(len(d), v_) for v_ in (0.0, 0.45, 0.80, 0.96, 1.0)]
                    # stone showing in the lower face: all of it where the note says stone-faced, about half where it
                    # names stone at all, a patch now and then elsewhere (sod hedges are earth on a stone footing; most
                    # is grown over). SEEN: stone-faced or not, per row. ESTIMATED: where each patch lies.
                    ef_ = self.c.get("edge_faces") or {}
                    lvl_ = float(self.c.get("bank_stone_patch_level", 0.72))
                    if ef_.get("enabled", False):          # edge faces v2 (15 Dec): fewer unnoted stone patches
                        lvl_ = float(ef_.get("bank_stone_patch_level", lvl_))
                    thr = {"s": -2.0, "t": -2.0, "m": 0.0, "b": 2.0, "e": 2.0}.get(tr["face"], lvl_)
                    if tr["face"] == "t" and veg:
                        # car2022_wall_under_growth_scope toe (0.36): the stone shows as a band at the toe only; the steep
                        # lower face ends at toe_share of the height and the turf runs down to it
                        tsh_ = float((self.c.get("film") or {}).get("car2022_wall_toe_share", 0.22))
                        ring_b[1] = np.minimum(ring_b[1], tsh_)
                    stone_k = (verdure.wander(s_all, rr_b, 18.0, 1.0) > thr) if (mat == "bank" and veg) else np.zeros(len(d), bool)
                    if mat == "bank" and veg and getattr(self, "_neat_bank", None):
                        # T-049 neat bank (top "N"): the stone face all along and up to stone_share of the height (the
                        # Conker Fields' right, 2023 onboard 726-730 s: stone and ivy to about 0.6-0.9 m, the leaves above)
                        ring_b[1] = np.maximum(ring_b[1], float(self._neat_bank["stone_share"]))
                        ring_b[2] = np.maximum(ring_b[2], np.minimum(ring_b[1] + 0.08, 0.92))
                        stone_k = np.ones(len(d), bool)
                    under_hedge = bool(getattr(self, "_bank_under_hedge", False))
                    earth_k = verdure.wander(s_all, rr_b, 6.0, 1.0) > (0.2 if tr["face"] == "e" else 0.8)   # bare earth at the foot
                    bank_round = True
                    # rock-bank face (scenery.rock_bank_face, 0.36; review-v0.35.0 delta 4 / plan 8): a bank or cutting the
                    # film note calls rock or moss (verdure.rock_code k: all its steep lower and battered upper face; p: in
                    # patches), or a sod bank whose face carries ferns or ivy (f: the rock in places at its foot), is drawn
                    # in the mossy rock face (bank_rock) instead of turf; a bare cutting (no moss, ivy or fern in the note)
                    # keeps its dark shale (rock_cutting_face). SEEN: rock or moss per row (2022 car film Laurel Bank
                    # 13,563-14,280 L, Glen Helen 15,139-15,340 L). ESTIMATED: where in a patchy face the rock shows.
                    rbf_ = self.c.get("rock_bank_face") or {}
                    rock_j = np.zeros((2, len(d)), bool)       # [ring 0 (steep lower face), ring 1 (battered upper face)]
                    if rbf_.get("enabled", False) and veg and not moor_here:
                        code_ = tr.get("rock", "")
                        if mat == "rock":
                            # a cutting: mossy where the note (or the cell's note) names moss, ivy, ferns or growth
                            nt_r = (getattr(self, "_edge_note", "") or "")
                            code_ = "k" if (re.search(rbf_.get("cutting_moss", r"moss|ivy|fern|vegetated|grass|bracken"), nt_r, re.I)
                                            or tr["lush"] or "bracken" in tr["growth"] or "bramble" in tr["growth"]) else ""
                        elif under_hedge and code_ == "f":
                            code_ = ""                  # the foot of a hedge bank is the hedge's, in its shade
                        rr_k = rng_for(("rock_bank", *seed_))
                        if code_ == "k":
                            rock_j[:] = True
                            rock_j[1] = verdure.wander(s_all, rr_k, 7.0, 1.0) > float(rbf_.get("upper_level", -0.6))
                        elif code_ == "p":
                            wk_ = verdure.wander(s_all, rr_k, 9.0, 1.0)
                            rock_j[0] = wk_ > float(rbf_.get("patch_level", 0.15))
                            rock_j[1] = wk_ > float(rbf_.get("patch_level", 0.15)) + 0.35
                        elif code_ == "f":
                            rock_j[0] = verdure.wander(s_all, rr_k, 8.0, 1.0) > float(rbf_.get("fern_level", 0.45))
                        if rock_j.any():
                            if tr["face"] == "s":
                                rock_j[0] &= ~stone_k   # a stone-faced note: the stone face stands at the foot
                            else:
                                stone_k = stone_k & ~rock_j[0]  # the rock face takes the place of the odd stone patch
                            earth_k = earth_k & ~rock_j[0]
                            self.stats["rock_bank_face_m"] = self.stats.get("rock_bank_face_m", 0.0) + float(
                                np.sum(np.diff(s_all) * rock_j[0][:-1]))
                    bs4_ = hedges_r4.part(self.c, "bank_seam") if (veg and mat == "bank" and len(d) > 2) else None
                    if bs4_ is not None:
                        # hedges round 4 bank_seam (T-091; review-v0.40.0 section 3, the Nook lane 59,580 L): the top of
                        # the steep lower face, a ring level to 5 %, read as a ruled line where the face below is rock,
                        # stone or earth and the turf starts above. Made ragged point by point; growth hangs over it
                        # where the materials meet (seam_k, drawn with the face's growth below)
                        rr_s4 = rng_for(("hedges_r4_seam", *seed_))
                        ring_b[1] = hedges_r4.seam_rows(ring_b[1], rr_s4, bs4_, lo=min(0.12, float(ring_b[1].min())), hi=ring_b[2])
                        if rock_j[1].any():
                            ring_b[2] = np.where(rock_j[1], hedges_r4.seam_rows(ring_b[2], rr_s4, bs4_, lo=0.0, hi=ring_b[3]),
                                                 ring_b[2])
                            ring_b[2] = np.maximum(ring_b[2], ring_b[1] + 0.05)
                        seam4_k = (rock_j[0] & ~rock_j[1]) | stone_k | (earth_k & (not under_hedge))
                        seam4_hi = rock_j[1].copy()          # where the rock runs on up the battered face: the seam is ring 2
                        self.stats["hedges_r4_seam_banks"] = self.stats.get("hedges_r4_seam_banks", 0) + 1
        else:
            Lt, Rt = L, R
        tp_ = getattr(self, "_h_taper", None)
        if tp_ is not None and len(d) > 1:
            # film_edge_taper: the run's first and last length_m ramp from the neighbour's share of the height
            f_tp = np.ones(len(s_all))
            r0_, r1_, L0_, L1_, a0_, a1_ = tp_
            # a0_, a1_: metres of the run before this piece and after it (a run is drawn in pieces of 100 samples)
            from_start = s_all + a0_
            to_end = (s_all[-1] - s_all) + a1_
            if r0_ < 1.0:
                f_tp = np.minimum(f_tp, r0_ + (1.0 - r0_) * np.clip(from_start / L0_, 0.0, 1.0))
            if r1_ < 1.0:
                f_tp = np.minimum(f_tp, r1_ + (1.0 - r1_) * np.clip(to_end / L1_, 0.0, 1.0))
            hk = hk * f_tp
        tz_ = getattr(self, "_top_z", None)
        if tz_ is not None and len(tz_) == len(d) and mat == "stone_wall":
            # scenery.retaining_backfill: the coping follows the smoothed line its fill is drawn to (_backfill), not the
            # ground under each point plus a hand-built wander (the 0.32.0 Handley's end: a wavy-topped slab)
            hk = np.maximum(np.asarray(tz_, float) - z, 0.3)
        ridge = None
        if rural and mat == "stone_wall" and w > 0.2 and self.c.get("wall_ridge", True) and not tops_:
            # Manx stone walls end in a rounded mortar cap or stones on edge, not a planed slab (makeover #16):
            # a ridge 8-14 cm above the edges, wandering along the wall. ESTIMATED from film frames.
            rr_w = rng_for(("wall_ridge", *seed_))
            pw = rr_w.uniform(0, 2 * np.pi, 2)
            ridge = 0.11 + 0.03 * np.sin(2 * np.pi * s_all / 3.7 + pw[0]) * np.sin(2 * np.pi * s_all / 1.1 + pw[1])
        # near detail (item 3, capability audit): a hedge or stone wall the LOD plumbing can carry is drawn twice, the
        # plain shape below as LOD1 (switch_m to the draw distance) and a richer one as LOD0 (_near_hedge, _near_wall)
        kind_ = Layer.kind_map.get(kind or ("Walls" if mat != "hedge" else "Hedges"), kind or ("Walls" if mat != "hedge" else "Hedges"))
        nd_ = self.c.get("near_detail") or {}
        near_ok = bool(nd_.get("enabled", False)) and kind_ in Layer.lod_kinds and len(d) > 1
        if near_ok and float(nd_.get("reach_m", 0) or 0) > 0:
            # only what the rider passes close to: a field wall or hedge further back is never seen near (load time)
            i_r, o_r, _ = surface.station_offset(d[:, 0], d[:, 1])
            if float((np.abs(o_r) - self.half[i_r]).min()) > float(nd_["reach_m"]):
                near_ok = False
                self.stats["near_detail_beyond_reach"] = self.stats.get("near_detail_beyond_reach", 0) + 1
        if tops_ and near_ok and (nd_.get("walls") or {}).get("enabled", True):
            # both levels of the wall, in its own module. Beyond reach_m the plain box below, flat-topped (no ridge)
            i_s, o_s, _ = surface.station_offset(d[:, 0], d[:, 1])
            stone_walls.draw(self, lay, kind_, mat, d, z, hk, w, sg_f, "L" if float(np.median(o_s)) > 0 else "R",
                             self.st[np.minimum(i_s, len(self.st) - 1)], P, seed_, tint=getattr(self, "_wall_tint", None),
                             off=np.abs(o_s) - self.half[i_s])
            return
        near_h = near_ok and shaggy and (nd_.get("hedges") or {}).get("enabled", True)
        near_w = near_ok and ridge is not None and not shaggy and not bank_round and (nd_.get("walls") or {}).get("enabled", True)
        v2_ = wall_v2(self.c)
        vil_ = None                                   # near detail v2: a rendered, white or brick roadside wall
        if (near_ok and not near_w and ridge is None and not shaggy and not bank_round and not board and w > 0.1
                and v2_["enabled"] and v2_["village"].get("enabled", True) and mat in (v2_["village"].get("copings") or {})
                and (nd_.get("walls") or {}).get("enabled", True) and 0.3 <= h <= 3.0):
            vil_ = mat
            near_w = True
        mf = tf = None
        cope_ = None
        so_ = edge_seen_only(v2_)
        if near_w:
            # where the wall stands (for edge_coping.seen_only.seen): its middle's station and side
            try:
                i_m, o_m, _ = surface.station_offset(np.array([d[len(d) // 2, 0]]), np.array([d[len(d) // 2, 1]]))
                self._edge_at = (float(self.st[min(int(i_m[0]), len(self.st) - 1)]), "L" if float(o_m[0]) > 0 else "R")
            except (AttributeError, IndexError):
                self._edge_at = None
        if near_w and vil_ is not None:
            cope_ = self._coping(seed_) if getattr(self, "_edge_note", None) else None
            if so_ is not None and cope_ in ("cap", "flat") and not self._coping_words(getattr(self, "_edge_note", None)):
                # seen_only: a rendered, white or brick wall whose note names no coping takes its village coping, not a
                # rounded cap drawn by coping_share (0.32.0: the Crosby white retaining wall 7,323-7,344 R got a cap)
                cope_ = None
            if cope_ not in ("cap", "flat", "edge"):
                cope_ = str(v2_["village"]["copings"][vil_])
                if so_ is not None and so_.get("village_copings") and vil_ in so_["village_copings"]:
                    # a white rendered wall with no coping in its note: a flat slab (SEEN 2023 161.3 s Crosby 7,323-7,344 R,
                    # the white retaining wall with the Three Legs: a smooth flat coping; 0.32.0 gave it a rounded cap)
                    cope_ = str(so_["village_copings"][vil_])
        elif near_w:
            cope_ = self._coping(seed_)
        if near_h or near_w:
            # room in one object split for the whole run's LOD0 (about 24 triangles a metre at the configured step); a
            # long run is resampled more coarsely to fit (up to 3 m), a longer one is drawn plain
            sec_ = "hedges" if near_h else "walls"
            step0 = float((nd_.get(sec_) or {}).get("step_m", 1.0 if near_h else 1.5))
            rate_ = 30.0 if near_h else 36.0                # LOD0 triangles a metre at step0, with ends and rings (lap, 13 Dec)
            self._near_step = max(step0, s_all[-1] * rate_ * step0 / 14000.0)
            est = int(s_all[-1] * rate_ * step0 / self._near_step) + 80
            if self._near_step > 3.0:
                near_h = near_w = False
                self.stats["near_detail_too_long"] = self.stats.get("near_detail_too_long", 0) + 1
            elif self._near_step > step0:
                self.stats["near_detail_coarser"] = self.stats.get("near_detail_coarser", 0) + 1
        if near_h or near_w:
            lay.reserve(kind_, body_mat_, *d[len(d) // 2], est)
            m = top_m = lay.mesh(kind_, body_mat_, *d[len(d) // 2])         # no face drawn yet: re-fetched after the reserve
            mf = lay.mesh(kind_, body_mat_, *d[len(d) // 2], lod=1)      # same chunk and split as m (fetched from the same point)
            tf = mf
            if cope_ == "sod":                        # a turf-topped wall: its top is grass in both levels
                lay.reserve(kind_, "grass_verge", *d[len(d) // 2], int(s_all[-1] * 6) + 20)
                sod0 = lay.mesh(kind_, "grass_verge", *d[len(d) // 2])
                tf = lay.mesh(kind_, "grass_verge", *d[len(d) // 2], lod=1)
        m_, top_ = m, top_m                           # LOD0 meshes, for the near detail after the plain shape
        if mf is not None:
            m, top_m = mf, tf                         # the plain shape below goes to LOD1
        if board:   # printed boards: u = metres along the board from its start, v = 0 at ground, 1 at the top
            s_ = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
            vb = -0.2 / h
            fe_ = banks_r2.part(self.c, "fence_ends") if mat == "fence_wire" else None
            if fe_ is not None and s_[-1] > 0.05:
                # T-013 round 2 fence_ends: the wire fence's posts are in its texture, one in the middle of each post_m of u.
                # With u = metres from the start, a run's first and last posts stood half a bay in from its ends (wires
                # running on past them into the air), and the far face, which reads u back from the other end, put its
                # posts elsewhere unless the run was a whole number of bays long: a doubled post every bay (render 49,680 L).
                # Now u is stretched to a whole number of bays and offset half a bay, so a post stands at each end of every
                # run and both faces' posts coincide. The bays differ from post_m by at most a few per cent. ESTIMATED.
                s_ = banks_r2.fence_u(s_, float(fe_["post_m"]), float(fe_["post_w_m"]))
        if bank_round:
            stone_m = lay.mesh(kind or "Walls", "stone_wall", *d[mid_]) if stone_k.any() else None
            # the section's points: road side 0 (foot) .. 3 (shoulder), 4 the ridge, then the far side's shoulder and foot
            rd = nrm * sg_f
            pr = [np.c_[d + rd * ring_a[j][:, None], z + (ring_b[j] * hk if j else -0.2)] for j in range(5)]
            pr.append(np.c_[d - rd * 0.55, z + 0.72 * hk])
            pr.append(np.c_[d - rd, z - 0.2])
            if mat == "bank" and getattr(self, "_bank_under_hedge", False):
                # hedges_r4.foot_clear: the road side of this bank's section, for the hedge drawn on it next (no part of
                # the hedge's foot inside the bank). Stored only; nothing drawn differs.
                hwb_ = np.linalg.norm(rd, axis=1)
                offs_ = np.minimum.accumulate(np.array([ring_a[j] * hwb_ for j in range(4)]), axis=0)
                self._bank_prof_was = None
                self._bank_prof = (d.copy(), rd / np.maximum(hwb_, 1e-9)[:, None], offs_,
                                   np.array([z] + [z + ring_b[j] * hk for j in range(1, 4)]))
                hbc_ = banks_r2.part(self.c, "hedge_bank_clear")
                if hbc_ is not None and veg and hedge_bushes.part(self.c) is not None and \
                        hedge_bushes.shapes_part(self.c) is not None and hedge_bushes.lower_part(self.c) is not None:
                    # T-013 round 2 hedge_bank_clear (pipeline/banks_r2.py): the hedge's lower face is drawn in up to
                    # relief_m + hole_in_m behind the line it reads from _bank_prof (kept as it was, above), so the
                    # bank's road-face rings set back under it; Kerrowmoar 33,300 R showed them through the leaves
                    sb_ = float(hbc_["set_back_m"])
                    off_ = np.array([ring_a[j] * hwb_ for j in range(5)])
                    new_ = off_.copy()
                    for j, k_sb in ((1, 1.0), (2, 0.8), (3, 0.5)):
                        new_[j] = np.maximum(off_[j] - sb_ * k_sb, off_[4] + 0.03 * (4 - j))
                        new_[j] = np.minimum(new_[j], new_[j - 1] - 0.02)
                    for j in (1, 2, 3):
                        pr[j] = np.c_[d + (rd / np.maximum(hwb_, 1e-9)[:, None]) * new_[j][:, None], pr[j][:, 2]]
                    if hedges_r5.part(self.c, "foot_on_bank") is not None:
                        # hedges round 5 foot_on_bank (T-091): the hedge's foot (hedges_r4.foot_clear) reads the bank as
                        # drawn here, set back, not the section before it: lifted to the old surface it hung 0.5 m over
                        # the verge with a triangular hole under it (MEASURED 33,304 R; pipeline/hedges_r5.py)
                        self._bank_prof_was = self._bank_prof          # (for the count of feet that change)
                        self._bank_prof = hedges_r5.set_back_profile(self._bank_prof, new_)
                        self.stats["hedges_r5_foot_on_bank_m"] = self.stats.get("hedges_r5_foot_on_bank_m", 0) + \
                            int(np.linalg.norm(np.diff(d, axis=0), axis=1).sum())
                    self.stats["banks_r2_hedge_bank_clear_m"] = self.stats.get("banks_r2_hedge_bank_clear_m", 0) + \
                        int(np.linalg.norm(np.diff(d, axis=0), axis=1).sum())
            vv = [np.zeros(len(d))]                                   # metres up the section, for the UVs
            for j in range(1, 7):
                vv.append(vv[-1] + np.linalg.norm(pr[j] - pr[j - 1], axis=1))
            pr = [[P(*q) for q in ring] for ring in pr]              # into the layer's own frame
            mossy = (0.90, 0.94, 0.84)                                # stone under turf: damp and green (ESTIMATED tint)
            if (self.c.get("edge_faces") or {}).get("enabled", False):
                # edge faces v2: damp grey slate, not green (the green tint on the stone grain read as moss on rock)
                mossy = tuple(float(v_) for v_ in (self.c.get("edge_faces") or {}).get("stone_tint", mossy))
            ck5s_ = hedges_r5.part(self.c, "conker_tone") if (mat == "bank" and getattr(self, "_neat_bank", None)) else None
            if ck5s_ is not None:
                # hedges round 5 conker_tone (T-091): the Conker Fields' bank stone darker and greener, mossy, not a pale
                # dressed wall (SEEN 2022 car film 2,025-2,035 s: a low dark bank; 2023 onboard 726-730 s: no pale stone)
                mossy = tuple(float(v_) for v_ in ck5s_["stone_tint"])
                self.stats["hedges_r5_conker_stone_runs"] = self.stats.get("hedges_r5_conker_stone_runs", 0) + 1
            earthy = (1.0, 0.90, 0.74)
            low_ = self._lowland_scar_segs(d, sg_f, surface) if mat == "bank" else None     # pass G: lowland earth
            low_m = lay.mesh(kind or "Walls", str(self._low_scar_cfg.get("material", "moor_earth")), *d[mid_]) \
                if low_ is not None else None
            # under a hedge the bank's face is in shade, earth and roots more than turf (2023 film 28,100 m left: brown
            # earth and stone under the clipped hedge; no hedge in either film stands on a bright turf step). ESTIMATED tint.
            shaded = (0.86, 0.76, 0.62) if under_hedge else None
            shaded_top = (0.72, 0.74, 0.62) if under_hedge else None     # the turf shoulder under the leaves: dull, not lawn
            rcf_ = self.c.get("rock_cutting_face") or {}
            if mat == "rock" and rcf_.get("enabled", False):
                # rock_cutting_face (15 Dec, review-v0.33.0 finding 11): the cutting's face is dark layered shale, not
                # pale grey with the bank's tan earth blocks across it (earth_k read as brown vertical slabs at Laurel
                # Bank 13,760-13,804 L). SEEN 2023 onboard 283.4 s: rock linY 0.04-0.06 against the road's 0.085 in the
                # same shade (0.5-0.7 of the road; 0.33.0 drew 0.85), brown-grey (G/R 0.91-1.0, B/G 0.66-0.80).
                # ESTIMATED: one tint for every cutting (the film rows name brown shale, slate and earth).
                shaded = tuple(float(v_) for v_ in rcf_.get("tint", (0.78, 0.75, 0.66)))
                earth_k = np.zeros(len(d), bool)
            rock_m = lay.mesh(kind or "Walls", "bank_rock", *d[mid_]) if rock_j.any() else None
            # bank under canopy (scenery.bank_canopy_shade, 0.36; review-v0.33.0 finding 3, carried to v0.35.0): a bank the
            # film note puts under trees (verdure.canopy_code) is in their shade all day: its face, top and back darker and
            # greener, not lime. SEEN (2023 onboard, sRGB medians of shaded banks under canopy): 306 s 30, 45, 20; 322 s 29,
            # 41, 19; 283 s 51, 54, 30 (G/R 1.05-1.5, B/G 0.45-0.56; the open bank 358 s 104, 120, 69, G/R 1.15, B/G 0.58).
            # ESTIMATED: the tints (vertex colour, on top of the game's own tree shadows). off = as 0.35.
            bcs_ = self.c.get("bank_canopy_shade") or {}
            canopy_t = canopy_top = None
            if bcs_.get("enabled", False) and veg and tr.get("canopy") and not moor_here:
                k_ = float(bcs_.get("under_hedge_k", 0.5)) if under_hedge else 1.0
                canopy_t = tuple(1.0 - k_ * (1.0 - float(v_)) for v_ in bcs_.get("tint", (0.70, 0.80, 0.72)))
                canopy_top = tuple(1.0 - k_ * (1.0 - float(v_)) for v_ in bcs_.get("top_tint", (0.76, 0.84, 0.78)))
                self.stats["bank_canopy_shade_m"] = self.stats.get("bank_canopy_shade_m", 0.0) + float(s_all[-1])
            if mat == "rock" and rock_m is not None:
                shaded_rock = None              # a mossy cutting takes the rock-bank face's own colour, not the shale tint
            else:
                shaded_rock = shaded

            def _tm(a_, b_):
                return b_ if a_ is None else a_ if b_ is None else tuple(float(x_) * float(y_) for x_, y_ in zip(a_, b_))
        bush_v = None                                 # hedges round 3 (T-063): > 0 a bush mass, < 0 a hollow, per point
        foot_dz = None                                # hedges round 3 soft_foot: the road face's foot lowered (m)
        bf3_ = hedges_r3.part(self.c, "bush_face") if (shaggy and veg and not clipped and mat == "hedge") else None
        if bf3_ is not None and len(d) > 2:
            # hedges_r3.bush_face: the road face as bushes, not a planed slab (Chris's drive of 0.39.1; docs/hedges.md
            # "Round 3"). Vertex positions only, on the face toward the road.
            bush_v = hedges_r3.bush_states(len(d), seed_, bf3_)
            un3 = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9) * sg_f    # toward the road
            o_bu, o_sh, o_tp, dh3 = hedges_r3.shape(bush_v, nrm, sg_f, h, ends, bf3_)
            if sg_f > 0:
                Lm, Lt = Lm + un3 * o_bu[:, None], Lt + un3 * o_tp[:, None]
                if Ls is not None:
                    Ls = Ls + un3 * o_sh[:, None]
            else:
                Rm, Rt = Rm + un3 * o_bu[:, None], Rt + un3 * o_tp[:, None]
                if Rs is not None:
                    Rs = Rs + un3 * o_sh[:, None]
            hk = np.maximum(hk + dh3, min(0.5, 0.6 * h))
            sf3_ = hedges_r3.part(self.c, "soft_foot")
            if sf3_ is not None:
                o_ft, foot_dz = hedges_r3.foot(bush_v, nrm, base, bool(getattr(self, "_hedge_over_bank", False)), ends, sf3_)
                if sg_f > 0:
                    L = L + un3 * o_ft[:, None]
                else:
                    R = R + un3 * o_ft[:, None]
            self.stats["hedges_r3_bush_m"] = self.stats.get("hedges_r3_bush_m", 0) + int(s_all[-1])
        hv_ = None
        if shaggy and (self.c.get("hedge_face_uv") or {}).get("enabled", False):
            # hedge_face_uv (15 Dec, review-v0.33.0 finding 11 / plan item 7): v in metres along the face's own section
            # (foot, bulge, shoulder, top edge, crown), not the height the point stands at. The crown faces ran v over
            # 0.4 m where they are 1-1.5 m across (from the top edge, lean x the half-width out, to the ridge), so on a
            # tall hedge bank (36,620 R, 3,960 L) the sloping top showed the leaves stretched 3 x up the slope: vertical
            # streaks. off = v by height, as 0.33.0.
            hv_ = {}
            for E, Et, M_, sg_ in ((L, Lt, Lm, 1.0), (R, Rt, Rm, -1.0)):
                e3 = np.c_[E, z - 0.2]
                m3 = np.c_[M_, z + 0.45 * hk]
                t3 = np.c_[Et, z + hk]
                vM = np.linalg.norm(m3 - e3, axis=1)
                if Ls is not None:
                    s3 = np.c_[Ls if sg_ > 0 else Rs, z + 0.78 * hk]
                    vS = vM + np.linalg.norm(s3 - m3, axis=1)
                    vT = vS + np.linalg.norm(t3 - s3, axis=1)
                else:
                    vS = None
                    vT = vM + np.linalg.norm(t3 - m3, axis=1)
                vC = None
                if crown_h is not None:
                    vC = vT + np.linalg.norm(np.c_[crown_xy, z + hk + crown_h] - t3, axis=1)
                hv_[sg_] = (vM, vS, vT, vC, np.linalg.norm(t3 - e3, axis=1))
        lumps_ = self._hedge_lumps(s_all, seed_, clipped, "c" if said_clipped else tr["style"]) if (shaggy and veg) else None
        if lumps_ is not None:
            # hedge_depth: hollows pushed in at the bulge and shoulder (toward the centre line, never out), and each
            # corner's vertex colour by its row (foot, bulge, shoulder, top edge, crown) and the lump it is in
            hol_, mas_, hd_ = lumps_
            un_h = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
            ins_ = float(hd_.get("inset_m", 0.18)) * hol_
            if "inset_max_share" in hd_:            # hedges v2: never deeper than this share of the half-width
                ins_ = np.minimum(ins_, float(hd_["inset_max_share"]) * np.linalg.norm(nrm, axis=1))
            Lm, Rm = Lm - un_h * ins_[:, None], Rm + un_h * ins_[:, None]
            if Ls is not None:
                Ls, Rs = Ls - un_h * (0.7 * ins_)[:, None], Rs + un_h * (0.7 * ins_)[:, None]
            if bush_v is not None:
                # hedges round 3 bush_face: the hollows between the bushes in shade, the masses lit (vertex colour)
                hol_ = np.maximum(hol_, 0.8 * np.clip(-bush_v, 0, None))
                mas_ = np.maximum(mas_, np.clip(bush_v, 0, None))
            rows_f = [float(v_) for v_ in hd_.get("rows", [0.82, 1.0, 1.05, 1.03])]      # foot, bulge, shoulder, top edge
            crown_f = float(hd_.get("crown", 1.08))
            dk_, lt_ = float(hd_.get("hollow_dark", 0.30)), float(hd_.get("lit", 0.08))
            base_t = tint_k if tint_k is not None else np.ones((len(d), 3))

            def _hc(k_i, row):
                """the vertex colour at sample k_i of a row (0 foot .. 3 top edge, 4 crown)"""
                f_ = crown_f if row == 4 else rows_f[row]
                if row in (1, 2):
                    f_ *= (1.0 - dk_ * hol_[k_i]) * (1.0 + lt_ * mas_[k_i])
                elif row in (3, 4):
                    f_ *= (1.0 - 0.5 * dk_ * hol_[k_i]) * (1.0 + lt_ * mas_[k_i])
                return tuple(float(np.clip(v_ * f_, 0.0, 1.0)) for v_ in base_t[k_i])

            self.stats["hedge_depth_m"] = self.stats.get("hedge_depth_m", 0.0) + float(s_all[-1])
        ek4_ = hedges_r4.part(self.c, "edge_keep") if (mat == "hedge" and len(d) > 1) else None
        if ek4_ is not None:
            # hedges round 4 edge_keep (T-091; review-v0.40.0 section 3: tops 0.16-0.27 m over the edge line at 9,594 R
            # and 32,704-34,324 R): every row of both faces, and the crown, drawn back where it would stand more than the
            # allowance inside the edge line; a soft knee, so hedges with room in front do not move
            moved_ = 0.0
            rows_ = {"L": L, "R": R, "Lt": Lt, "Rt": Rt}
            if shaggy:
                rows_.update({"Lm": Lm, "Rm": Rm})
            if Ls is not None:
                rows_.update({"Ls": Ls, "Rs": Rs})
            if crown_xy is not None:
                rows_["crown"] = crown_xy
            for k_r, a_r in rows_.items():
                q_r, mv_ = hedges_r4.keep_points(a_r, surface.station_offset, self.half, surface.tn, surface.te, ek4_)
                rows_[k_r] = q_r
                moved_ = max(moved_, mv_)
            if moved_ > 1e-6:
                L, R, Lt, Rt = rows_["L"], rows_["R"], rows_["Lt"], rows_["Rt"]
                if shaggy:
                    Lm, Rm = rows_["Lm"], rows_["Rm"]
                if Ls is not None:
                    Ls, Rs = rows_["Ls"], rows_["Rs"]
                if crown_xy is not None:
                    crown_xy = rows_["crown"]
                self.stats["hedges_r4_edge_keep_runs"] = self.stats.get("hedges_r4_edge_keep_runs", 0) + 1
                self.stats["hedges_r4_edge_keep_max_m"] = round(max(self.stats.get("hedges_r4_edge_keep_max_m", 0.0), moved_), 3)
        bush4_ = hedge_bushes.part(self.c) if (shaggy and veg and mat == "hedge" and Ls is not None and crown_h is not None
                                               and crown_xy is not None and len(d) > 2 and w > 0.1) else None
        sky4_ = None                                  # hedges_r4.skyline: this hedge's top drawn by hedge_bushes
        low4_ = None                                  # hedges_r4.lower_face: this hedge's lower face and sprays (shaped hedges)
        light4_ = None                                # hedges_r4.bush_light: this hedge's face lit bush by bush
        if bush4_ is not None:
            # hedges round 4 bush_form (T-091 part 1; pipeline/hedge_bushes.py): the road face and road-side crown as a
            # staggered lattice of rounded bushes, the same triangles as the four quads a segment it replaces
            sgp_ = sg_f > 0
            cols_ = np.array([[_hc(k_i, r_) for r_ in range(5)] for k_i in range(len(d))]) if lumps_ is not None else \
                np.repeat((tint_k if tint_k is not None else np.ones((len(d), 3)))[:, None, :], 5, axis=1)
            fg4_ = (z - 0.2) if hedges_r4.part(self.c, "foot_ground") is not None else None
            fc4_ = hedges_r4.part(self.c, "foot_clear")
            floor4_ = None
            if fc4_ is not None and getattr(self, "_hedge_over_bank", False) and getattr(self, "_bank_prof", None) is not None:
                # hedges_r4.foot_clear (T-091 third part): the foot lifted out of the bank it hangs over (the grey-green
                # panel low in the face at 18,500 R)
                floor4_ = hedges_r4.bank_floor(L if sgp_ else R, self._bank_prof, float(fc4_.get("margin_m", 0.04)))
                if getattr(self, "_bank_prof_was", None) is not None:
                    # hedges_r5.foot_on_bank: how many foot points now sit lower than the old surface put them (> 5 cm)
                    was_ = hedges_r4.bank_floor(L if sgp_ else R, self._bank_prof_was, float(fc4_.get("margin_m", 0.04)))
                    lo_ = np.where(np.isfinite(was_), was_, -1e9) - np.where(np.isfinite(floor4_), floor4_, -1e9) > 0.05
                    lo_ &= was_ > z - 0.2 + (foot_dz if foot_dz is not None else 0.0)
                    self.stats["hedges_r5_foot_on_bank_pts"] = self.stats.get("hedges_r5_foot_on_bank_pts", 0) + int(lo_.sum())
                if np.isfinite(floor4_).any():
                    self.stats["hedges_r4_foot_clear_pts"] = self.stats.get("hedges_r4_foot_clear_pts", 0) + int(
                        (floor4_ > z - 0.2 + (foot_dz if foot_dz is not None else 0.0)).sum())
                else:
                    floor4_ = None
            if not (clipped or said_clipped) and str(bush4_.get("form", "rows")) == "rows":
                sky4_ = hedge_bushes.sky_part(self.c)
            far4_ = {"foot": R if sgp_ else L, "tint": tint_k, "u0": 37.3 if sgp_ else 0.0} if sky4_ is not None else None
            if str(bush4_.get("form", "rows")) == "rows":
                light4_ = hedge_bushes.light_part(self.c)
                if light4_ is not None:
                    self.stats["hedges_r4_bush_light_m"] = self.stats.get("hedges_r4_bush_light_m", 0) + int(s_all[-1])
            hedge_bushes.draw(m, P, d, z, hk, {"foot": L if sgp_ else R, "bulge": Lm if sgp_ else Rm, "shoulder": Ls if sgp_ else Rs,
                                               "top": Lt if sgp_ else Rt, "crown": crown_xy},
                              z + hk + crown_h, z - 0.2 + (foot_dz if foot_dz is not None else 0.0),
                              nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9) * sg_f, s_all,
                              0.0 if sgp_ else 37.3, cols_, seed_, bush4_, bool(clipped or said_clipped), self.stats,
                              ground=fg4_, floor=floor4_, sky=sky4_, far=far4_, light=light4_,
                              wander=hedge_bushes.wander_part(self.c) if str(bush4_.get("form", "rows")) == "rows" else None,
                              shapes=hedge_bushes.shapes_part(self.c) if (sky4_ is not None and sky4_.get("far_merge", True)) else None,
                              lower=hedge_bushes.lower_part(self.c))
            if sky4_ is not None and sky4_.get("far_merge", True) and hedge_bushes.shapes_part(self.c) is not None:
                low4_ = hedge_bushes.lower_part(self.c)
            if sky4_ is not None and not sky4_.get("far_merge", True):
                sky4_ = None                              # (the far side and ends drawn below as before)
        for k in range(len(d) - 1):
            zb0, zb1 = z[k] - 0.2, z[k + 1] - 0.2
            zt0, zt1 = z[k] + hk[k], z[k + 1] + hk[k + 1]
            nn = np.array([*nrm[k], 0.0])
            uvl = uvr = None
            if board:   # each face reads left to right from its own side
                a_, b_ = s_[k], s_[k + 1]
                A_, B_ = s_[0] + s_[-1] - a_, s_[0] + s_[-1] - b_   # (s_[0] is 0 but with banks_r2.fence_ends)
                uvl = [(A_, vb), (B_, vb), (B_, 1.0), (A_, 1.0)]
                uvr = [(a_, vb), (b_, vb), (b_, 1.0), (a_, 1.0)]
            if shaggy:              # hedge sides bulge at mid-height and wander (Chris 11 Dec: flat slabs)
                zm0, zm1 = z[k] + 0.45 * hk[k], z[k + 1] + 0.45 * hk[k + 1]
                tn_ = None if tint_k is None else tuple(float(v_) for v_ in (tint_k[k] + tint_k[k + 1]) / 2)
                # UVs in metres along the hedge and up its face, continuous from segment to segment (v16r pilot
                # render, station 3250: the per-face projection restarted the leaf texture at every segment, which
                # read as vertical stripes); the far face is shifted so the two sides differ
                for E, Et, M_, sg_, u_ in ((L, Lt, Lm, 1.0, 0.0), (R, Rt, Rm, -1.0, 37.3)):
                    ua, ub = s_all[k] + u_, s_all[k + 1] + u_
                    va, vb = 0.2 + 0.45 * hk[k], 0.2 + 0.45 * hk[k + 1]
                    vta, vtb = 0.2 + hk[k], 0.2 + hk[k + 1]              # v at the top edge
                    if hv_ is not None:                                   # hedge_face_uv: metres along the section
                        vM_, vS_, vT_, _vC, vP_ = hv_[sg_]
                        va, vb = vM_[k], vM_[k + 1]
                        vta, vtb = vT_[k], vT_[k + 1]
                    if veg and sg_ != sg_f:     # the face away from the road: one plain face (pays for the growth, item 5)
                        if sky4_ is not None:
                            continue              # hedges_r4.skyline: one slope to the ridge, drawn by hedge_bushes
                        pa, pb = (vP_[k], vP_[k + 1]) if hv_ is not None else (vta, vtb)
                        m.face([P(*E[k], zb0), P(*E[k + 1], zb1), P(*Et[k + 1], zt1), P(*Et[k], zt0)], nn * sg_,
                               [(ua, 0.0), (ub, 0.0), (ub, pb), (ua, pa)], tint=tn_)
                        continue
                    if bush4_ is not None:
                        continue                  # the road face: drawn by hedge_bushes above
                    dt_ = (lambda r0, r1: [_hc(k, r0), _hc(k + 1, r0), _hc(k + 1, r1), _hc(k, r1)]) \
                        if lumps_ is not None else (lambda r0, r1: tn_)
                    fz0, fz1 = (foot_dz[k], foot_dz[k + 1]) if (foot_dz is not None and sg_ == sg_f) else (0.0, 0.0)
                    m.face([P(*E[k], zb0 + fz0), P(*E[k + 1], zb1 + fz1), P(*M_[k + 1], zm1), P(*M_[k], zm0)], nn * sg_,
                           [(ua, 0.0), (ub, 0.0), (ub, vb), (ua, va)], tint=dt_(0, 1))
                    if Ls is not None and (sg_ == sg_f or not veg):
                        S_ = Ls if sg_ > 0 else Rs
                        zs0, zs1 = z[k] + 0.78 * hk[k], z[k + 1] + 0.78 * hk[k + 1]
                        vs0, vs1 = (vS_[k], vS_[k + 1]) if hv_ is not None else (0.2 + 0.78 * hk[k], 0.2 + 0.78 * hk[k + 1])
                        m.face([P(*M_[k], zm0), P(*M_[k + 1], zm1), P(*S_[k + 1], zs1), P(*S_[k], zs0)], nn * sg_,
                               [(ua, va), (ub, vb), (ub, vs1), (ua, vs0)], tint=dt_(1, 2))
                        m.face([P(*S_[k], zs0), P(*S_[k + 1], zs1), P(*Et[k + 1], zt1), P(*Et[k], zt0)], nn * sg_ + up_vec() * 0.5,
                               [(ua, vs0), (ub, vs1), (ub, vtb), (ua, vta)], tint=dt_(2, 3))
                        continue
                    m.face([P(*M_[k], zm0), P(*M_[k + 1], zm1), P(*Et[k + 1], zt1), P(*Et[k], zt0)], nn * sg_,
                           [(ua, va), (ub, vb), (ub, vtb), (ua, vta)], tint=dt_(1, 3))
            elif bank_round:        # a sod hedge: steep lower face, battered upper face, rounded shoulder, ridge
                ua, ub = s_all[k], s_all[k + 1]
                nr_ = nn * sg_f
                for j in range(6):
                    a0, a1, b1, b0 = pr[j][k], pr[j][k + 1], pr[j + 1][k + 1], pr[j + 1][k]
                    uv_ = [(ua, vv[j][k]), (ub, vv[j][k + 1]), (ub, vv[j + 1][k + 1]), (ua, vv[j + 1][k])]
                    if low_m is not None and j < low_[0][k]:       # bare earth (lowland_scars): foot, or foot and face
                        low_m.face([a0, a1, b1, b0], nr_ + up_vec() * (0.25 if j == 0 else 0.4), uv_, tint=low_[1][k])
                    elif j == 0 and stone_m is not None and stone_k[k]:
                        stone_m.face([a0, a1, b1, b0], nr_ + up_vec() * 0.25, None, tint=_tm(mossy, canopy_t))
                    elif j < 2 and rock_m is not None and rock_j[j][k]:   # rock-bank face (scenery.rock_bank_face)
                        rock_m.face([a0, a1, b1, b0], nr_ + up_vec() * (0.25 if j == 0 else 0.4), uv_, tint=_tm(shaded_rock, canopy_t))
                    elif j == 0 and seam4_k is not None and earth_k[k] and shaded is None:
                        # hedges round 4 bank_seam: the bare earth at the foot fades into the turf above it at the seam (its
                        # upper corners in the battered face's colour), not a level colour step. Vertex colour only.
                        t_lo, t_hi = _tm(earthy, canopy_t), canopy_t or (1.0, 1.0, 1.0)
                        m.face([a0, a1, b1, b0], nr_ + up_vec() * 0.25, uv_, tint=[t_lo, t_lo, t_hi, t_hi])
                    elif j == 0:
                        m.face([a0, a1, b1, b0], nr_ + up_vec() * 0.25, uv_, tint=_tm(shaded or (earthy if earth_k[k] else None), canopy_t))
                    elif j == 1:
                        m.face([a0, a1, b1, b0], nr_ + up_vec() * 0.4, uv_, tint=_tm(shaded, canopy_t))
                    elif j in (2, 3):
                        top_m.face([a0, a1, b1, b0], nr_ * (0.5 if j == 2 else 0.1) + up_vec(), uv_, tint=_tm(shaded_top, canopy_top))
                    elif j == 4:
                        top_m.face([a0, a1, b1, b0], -nr_ * 0.3 + up_vec(), uv_, tint=_tm(shaded_top, canopy_top))
                    else:
                        m.face([a0, a1, b1, b0], -nr_ + up_vec() * 0.3, uv_, tint=canopy_t)
            else:
                wt_ = getattr(self, "_wall_tint", None)      # a painted wall (BLUE_WALL)
                m.face([P(*L[k], zb0), P(*L[k + 1], zb1), P(*Lt[k + 1], zt1), P(*Lt[k], zt0)], nn, uvl, tint=wt_)
                m.face([P(*R[k], zb0), P(*R[k + 1], zb1), P(*Rt[k + 1], zt1), P(*Rt[k], zt0)], -nn, uvr, tint=wt_)
            if w > 0.1 and ridge is not None:     # hump-backed stone top: two slopes up to a wandering ridge
                zr0, zr1 = zt0 + ridge[k], zt1 + ridge[k + 1]
                top_m.face([P(*Lt[k], zt0), P(*Lt[k + 1], zt1), P(*d[k + 1], zr1), P(*d[k], zr0)], nn + up_vec() * 0.6)
                top_m.face([P(*Rt[k], zt0), P(*Rt[k + 1], zt1), P(*d[k + 1], zr1), P(*d[k], zr0)], -nn + up_vec() * 0.6)
            elif w > 0.1 and bank_round:
                pass                              # the section above closes its own top
            elif w > 0.1 and crown_h is not None:  # hedge_form: two faces up to a wandering crown ridge
                zc0, zc1 = zt0 + crown_h[k], zt1 + crown_h[k + 1]
                tn_ = None if tint_k is None else tuple(float(v_) for v_ in (tint_k[k] + tint_k[k + 1]) / 2)
                ua, ub = s_all[k], s_all[k + 1]
                for Et, sg_, u_ in ((Lt, 1.0, 0.0), (Rt, -1.0, 37.3)):
                    if bush4_ is not None and (sg_ == sg_f or sky4_ is not None):
                        continue                          # the road-side crown (and with skyline the far): hedge_bushes
                    if hv_ is not None:                   # hedge_face_uv: the crown's own width, not 0.4 m
                        _a, _b, vT_, vC_, _p = hv_[sg_]
                        cuv = [(ua + u_, vT_[k]), (ub + u_, vT_[k + 1]), (ub + u_, vC_[k + 1]), (ua + u_, vC_[k])]
                    else:
                        cuv = [(ua + u_, 0.2 + hk[k]), (ub + u_, 0.2 + hk[k + 1]), (ub + u_, 0.6 + hk[k + 1]), (ua + u_, 0.6 + hk[k])]
                    top_m.face([P(*Et[k], zt0), P(*Et[k + 1], zt1), P(*crown_xy[k + 1], zc1), P(*crown_xy[k], zc0)], nn * sg_ * 0.6 + up_vec(),
                               cuv, tint=[_hc(k, 3), _hc(k + 1, 3), _hc(k + 1, 4), _hc(k, 4)] if lumps_ is not None else tn_)
            elif w > 0.1:
                top_m.face([P(*Lt[k], zt0), P(*Lt[k + 1], zt1), P(*Rt[k + 1], zt1), P(*Rt[k], zt0)], up_vec())
        for k, s in ((0, -1), (len(d) - 1, 1)):
            if w > 0.1 and sky4_ is not None:
                continue                          # hedges_r4.skyline: the ends drawn by hedge_bushes with the far slope
            if w > 0.1:
                tt = np.array([*t[k], 0.0]) * s
                if bank_round:                    # the section closed as a fan about its middle
                    cc_ = P(*d[k], z[k] + 0.35 * hk[k])
                    for j in range(6):
                        m.face([pr[j][k], pr[j + 1][k], cc_], tt, tint=_tm(shaded, canopy_t))
                    continue
                en_t140 = hedge_bodies.cpart("ends") if (mat == "hedge" and veg) else None
                if en_t140 is not None and float(en_t140.get("cap_bulge", 0.0)) > 0.0:
                    # T-140 ends: the hedge's end closed by a low dome of four faces round a point bulged out along
                    # the hedge, lit round, not one flat quad (the box end at 19,020 L)
                    ring_ = [np.array([*L[k], z[k] - 0.2]), np.array([*R[k], z[k] - 0.2]),
                             np.array([*Rt[k], z[k] + hk[k]]), np.array([*Lt[k], z[k] + hk[k]])]
                    Q_ = hedge_bodies.end_dome(ring_[0], ring_[3], ring_[2], ring_[1], tt, en_t140)
                    for a_ in range(4):
                        p0_, p1_ = ring_[a_], ring_[(a_ + 1) % 4]
                        m.face([P(*p0_), P(*p1_), P(*Q_)], tt, hedge_bodies.dome_uv([p0_, p1_, Q_], tt, z[k]),
                               vn=[hedge_bodies.dome_normal(x_, Q_, tt) for x_ in (p0_, p1_)] +
                               [tt / max(float(np.linalg.norm(tt)), 1e-9)])
                    self.stats["hedge_bodies_t140_end_domes"] = self.stats.get("hedge_bodies_t140_end_domes", 0) + 1
                else:
                    m.face([P(*L[k], z[k] - 0.2), P(*R[k], z[k] - 0.2), P(*Rt[k], z[k] + hk[k]), P(*Lt[k], z[k] + hk[k])], tt)
                if crown_h is not None and crown_h[k] > 0.01:
                    top_m.face([P(*Lt[k], z[k] + hk[k]), P(*Rt[k], z[k] + hk[k]), P(*crown_xy[k], z[k] + hk[k] + crown_h[k])], tt)
                if ridge is not None:
                    top_m.face([P(*Lt[k], z[k] + hk[k]), P(*Rt[k], z[k] + hk[k]), P(*d[k], z[k] + hk[k] + ridge[k])], tt)
        if mf is not None:
            m, top_m = m_, top_
            m.mark_near = True
            try:
                if near_h:
                    self._near_hedge(m, d, z, hk, nrm, bl, br, tw, lean, sg_f, veg, clipped, tint_k, ends, seed_,
                                     {**tr, "style": "c"} if said_clipped and not clipped else tr, P, surface, base)
                else:
                    sod_ = sod0 if cope_ == "sod" else None
                    if sod_ is not None:
                        sod_.mark_near = True
                    try:
                        self._near_village = vil_
                        try:
                            self._near_wall(m, sod_, cope_, d, z, hk, w, ridge if vil_ is None else np.zeros(len(d)), s_all,
                                            seed_, P, surface, base)
                        finally:
                            self._near_village = None
                    finally:
                        if sod_ is not None:
                            sod_.mark_near = False
            finally:
                m.mark_near = False
        if rural and mat == "hedge" and s_all[-1] > 1:
            # leafy, uneven top edge: a cut-out fringe (hedge_edge) standing on the hedge's centre line
            fr = lay.mesh("Shrubs", "hedge_edge", *d[len(d) // 2])
            fr_t = tuple(float(v_) for v_ in (self.c.get("manx_banks") or {}).get("leaf_tint", [0.9, 0.84, 0.78])) \
                if getattr(self, "_manx_wall", False) else None
            sink = 0.4 if not clipped else 0.68       # a clipped hedge shows only the fringe's short sprays
            if getattr(self, "_fringe_rise", None) is not None:
                # heights by survey class: the fringe shows the rise the survey loop took off the body (half cover 0.72 m
                # up the 1.0 m strip, textures.hedge_edge), so the hedge as seen stands at the class height
                sink = float(np.clip(0.72 - self._fringe_rise, 0.4, 0.72))
            skb_ = np.zeros(len(d))
            if sky4_ is not None and str(sky4_.get("fringe", "points")) == "points":
                # hedges_r4.skyline: the fringe rises and falls with the bushes at its own points (no new faces)
                skb_ = hedge_bushes.skyline_bump(s_all, s_all[-1], hk, seed_, sky4_)[0]
            fr133_ = t133_fr_
            if fr133_ is not None and fr133_[0] == len(d):
                skb_ = skb_ + fr133_[1]                   # T-133 billow: the crowns' share the body no longer carries
            # T-133 fringe_trim: the strip's foot sunk in the hedge is hidden by its crown but still drawn and alpha-tested;
            # cut it at keep_m under the crown (pays for crown_sprays). cut_v: metres and texture v cut off the foot
            ft133_ = hedge_forms.part("fringe_trim")
            cut_v = max(0.0, sink - float(ft133_["keep_m"])) if ft133_ is not None else 0.0
            frl_ = None
            if light4_ is not None:
                # hedges_r4.bush_light: the fringe toned and lifted as the top under it, so it does not stand darker
                tv_, th_ = hedge_bushes.tone_field(s_all, seed_, light4_)
                frl_ = hedge_bushes.tone(np.tile(np.asarray(fr_t if fr_t is not None else (1.0, 1.0, 1.0), float), (len(d), 1)),
                                         tv_, th_, 4, light4_, bool(clipped or said_clipped))
            spl_ = None
            if low4_ is not None and str(low4_.get("spray", "split")) == "split":
                # hedges_r4.lower_face: each spray's lower edge wanders up and down (shared by the two sprays at a point,
                # so the edge is unbroken) and its tips hang a little more or less, so the tips do not run as one line
                rr_sp = rng_for(("hedge_spray_low", *seed_))
                spl_ = (float(low4_.get("spray_jit", 0.07)) * rr_sp.uniform(-1.0, 1.0, len(d)),
                        np.clip(float(low4_.get("spray_v", (0.92, 0.15))[0]) + rr_sp.uniform(-0.07, 0.05, len(d)), 0.6, 0.99))
            spt_ = hedges_r5.part(self.c, "spray_tone") if (bush4_ is not None and low4_ is not None) else None
            spc_ = None
            if spt_ is not None:
                # hedges round 5 spray_tone (T-091): the sprays take the face's own colour at their rows (foot: bulge,
                # middle: shoulder, tips: top edge) and normals out of the face, not white and flat (the lighter band
                # with a scalloped lower edge two-thirds up the tall hedge at 33,300 R; pipeline/hedges_r5.py)
                gr_ = [float(bush4_["foot_dark"]), float(bush4_["low_dark"]), 1.0, 1.0, 1.0]
                if light4_ is not None:
                    tv5_, th5_ = hedge_bushes.tone_field(s_all, seed_, light4_)
                    fr5_ = [hedge_bushes.tone(cols_[:, j_, :] * gr_[j_], tv5_, th5_, j_, light4_, bool(clipped or said_clipped))
                            for j_ in (1, 2, 3)]
                else:
                    fr5_ = [cols_[:, j_, :] * gr_[j_] for j_ in (1, 2, 3)]
                if fr_t is not None:
                    fr5_ = [c_ * np.asarray(fr_t, float) for c_ in fr5_]
                spc_ = hedges_r5.spray_colours(fr5_, spt_)
            for k in range(len(d) - 1):
                # the strip is 1.0 m tall (textures.HEDGE_EDGE_M), its solid lowest 0.38 m sunk into the hedge
                z0, z1 = z[k] + hk[k] - sink + skb_[k], z[k + 1] + hk[k + 1] - sink + skb_[k + 1]
                uv = [(s_all[k], 0.0), (s_all[k + 1], 0.0), (s_all[k + 1], 1.0), (s_all[k], 1.0)]
                pts = [P(*d[k], z0), P(*d[k + 1], z1), P(*d[k + 1], z1 + 1.0), P(*d[k], z0 + 1.0)]
                if cut_v > 0:
                    uvc_ = [(s_all[k], cut_v), (s_all[k + 1], cut_v), (s_all[k + 1], 1.0), (s_all[k], 1.0)]
                    ptc_ = [P(*d[k], z0 + cut_v), P(*d[k + 1], z1 + cut_v), pts[2], pts[3]]
                else:
                    uvc_, ptc_ = uv, pts
                nn = np.array([*nrm[k], 0.0])
                un_ = nn / max(np.linalg.norm(nn), 1e-9)         # each face's own normal, turned part of the way up
                for sg_n in (1.0, -1.0):
                    q_ = np.array([0.0, 0.0, normals.CARD_ROUND[0]]) + un_ * sg_n
                    fr.face(ptc_, nn * sg_n, uvc_, vn=[q_ / np.linalg.norm(q_)] * 4,
                            tint=fr_t if frl_ is None else [tuple(float(x_) for x_ in frl_[i_]) for i_ in (k, k + 1, k + 1, k)])
                if bush_v is not None and max(bush_v[k], bush_v[k + 1]) < 0 and \
                        bool((hedges_r3.part(self.c, "breakers") or {}).get("sprays_on_masses", False)):
                    # hedges round 3: no spray over a hollow between two bushes (the face's own masses carry the depth;
                    # pays for the breakers' cards)
                    self.stats["hedges_r3_sprays_dropped"] = self.stats.get("hedges_r3_sprays_dropped", 0) + 1
                elif shaggy and not clipped and (ends is None or min(ends[k], ends[k + 1]) > 0.98):
                    # leafy sprays standing out of both faces, leaning outward, one per 2 m a side; not on the tapered
                    # ends, where a spray spanned the taper as one flat pale triangle 2-3 m tall (12 Dec, every hedge end at
                    # a gate or junction: 14,500 m right, 17,500 m right, 18,312 m left)
                    un = nrm[k] / max(np.linalg.norm(nrm[k]), 1e-9)
                    for M_, Et, sg_ in ((Lm, Lt, 1.0), (Rm, Rt, -1.0)):
                        if veg and sg_ != sg_f:
                            continue                  # none on the face away from the road
                        cs133_ = hedge_forms.part("crown_sprays") if (sg_ == sg_f or not veg) else None
                        if cs133_ is not None:
                            # T-133 crown_sprays: one leaf card at the top edge, its foot just under it and its ragged tips
                            # leaning out and up past it, so the hedge's outline from the road is leaves, not the crown's
                            # bare planes (33,300 R: pale pyramids over the face's sprays)
                            self.stats["hedge_forms_t133_crown_sprays"] = self.stats.get("hedge_forms_t133_crown_sprays", 0) + \
                                hedge_forms.crown_spray(fr, P, d, z, hk, Et, un, sg_, k, uv, seed_, cs133_,
                                                        tint=fr_t if spc_ is None else [spc_[2][k], spc_[2][k + 1]])
                        zlo0, zlo1 = z[k] + 0.25 * hk[k], z[k + 1] + 0.25 * hk[k + 1]
                        if spl_ is not None:
                            zlo0, zlo1 = zlo0 + spl_[0][k] * hk[k], zlo1 + spl_[0][k + 1] * hk[k + 1]
                        a0_, a1_ = M_[k] - sg_ * un * 0.05, M_[k + 1] - sg_ * un * 0.05
                        t0_, t1_ = Et[k] + sg_ * un * 0.35, Et[k + 1] + sg_ * un * 0.35
                        sp = [P(*a0_, zlo0), P(*a1_, zlo1), P(*t1_, z[k + 1] + hk[k + 1] - 0.05), P(*t0_, z[k] + hk[k] - 0.05)]
                        so = np.array([*(un * sg_), 0.6])
                        if low4_ is not None and str(low4_.get("spray", "split")) == "split":
                            # hedges_r4.lower_face (T-091 sixth part): the spray in two parts, the lower one with the
                            # fringe upside down, so its lower edge is the strip's ragged tips hanging over the face, not
                            # the strip's solid foot drawn as a straight line across each 2 m (MEASURED, renders at
                            # 33,300 R: the shelf at a quarter of the height over the lower face)
                            fm_ = float(low4_.get("spray_mid", 0.4))
                            vm_ = float(low4_.get("spray_v", (0.92, 0.15))[1])
                            vb0_, vb1_ = float(spl_[1][k]), float(spl_[1][k + 1])
                            mid_p = [P(*(a0_ + fm_ * (t0_ - a0_)), zlo0 + fm_ * (z[k] + hk[k] - 0.05 - zlo0)),
                                     P(*(a1_ + fm_ * (t1_ - a1_)), zlo1 + fm_ * (z[k + 1] + hk[k + 1] - 0.05 - zlo1))]
                            sq5_ = [None, None]
                            if spc_ is not None:
                                # spray_tone: per corner the face's colour and a normal out of it, by row (0 foot, 1
                                # middle, 2 tips)
                                ou5_ = un * sg_

                                def _c5(r_, i_):
                                    return tuple(float(x_) for x_ in spc_[r_][i_])
                                sq5_ = [([_c5(0, k), _c5(0, k + 1), _c5(1, k + 1), _c5(1, k)],
                                         [hedges_r5.spray_normal(ou5_, r_, spt_) for r_ in (0, 0, 1, 1)]),
                                        ([_c5(1, k), _c5(1, k + 1), _c5(2, k + 1), _c5(2, k)],
                                         [hedges_r5.spray_normal(ou5_, r_, spt_) for r_ in (1, 1, 2, 2)])]
                                self.stats["hedges_r5_spray_tone"] = self.stats.get("hedges_r5_spray_tone", 0) + 1
                            for i5_, (sq_, uq_) in enumerate((([sp[0], sp[1], mid_p[1], mid_p[0]], [(uv[0][0], vb0_), (uv[1][0], vb1_), (uv[1][0], vm_), (uv[0][0], vm_)]),
                                                              ([mid_p[0], mid_p[1], sp[2], sp[3]], [(uv[0][0], vm_), (uv[1][0], vm_), uv[2], uv[3]]))):
                                if sq5_[i5_] is not None:
                                    fr.face(sq_, so, uq_, tint=sq5_[i5_][0], vn=sq5_[i5_][1] if spt_.get("normals", True) else None)
                                else:
                                    fr.face(sq_, so, uq_, tint=fr_t)
                                if bool(low4_.get("spray_back", False)):
                                    # (the back faces look into the hedge: never seen from the course, which runs one
                                    # way and only past the road side of a field hedge; off pays for the second part)
                                    fr.face(sq_, -so, uq_, tint=fr_t)
                            self.stats["hedges_r4_lower_face_sprays"] = self.stats.get("hedges_r4_lower_face_sprays", 0) + 1
                            continue
                        fr.face(sp, so, uv, tint=fr_t)
                        fr.face(sp, -so, uv, tint=fr_t)
            if veg and not clipped and s_all[-1] > 6 and base < 0.5:
                # what grows out of and under a field hedge (2023 film 28,500 m left: bramble and long grass at the foot,
                # shoots above the cut; 20,700 m right: thorn grown out). A clump at the road-side foot every 2.5-6 m (long
                # grass, bracken, bramble) and, in a ragged hedge, a bush standing out of the top every 8-25 m, the plants
                # the note names first. SEEN: ragged or clipped, the plants named. ESTIMATED: places and sizes.
                rr_g = rng_for(("hedge_growth", *seed_))
                sh = lay.mesh("Shrubs", "veg_shrubs", *d[mid_])
                looks_f, p_f = verdure.growth_mix(tr, fl_, "face")
                gg_ = hedges_r2.part(self.c, "grouped_growth")
                at = rr_g.uniform(0, 5)
                while at < s_all[-1]:
                    if gg_ is not None:
                        # hedges round 2 (T-058): a group of one plant at the foot, sunk and shaded (hedges_r2)
                        look_ = str(rr_g.choice(looks_f, p=p_f))
                        n_ = hedges_r2.group_n(rr_g, gg_)
                        sz_ = float(gg_["size"])
                        for _j in range(n_):
                            at_j = min(max(at + rr_g.uniform(-1.0, 1.0) * float(gg_["spread_m"]), 0.0), s_all[-1])
                            kk_ = min(int(np.searchsorted(s_all, at_j)), len(d) - 1)
                            un2 = nrm[kk_] / max(np.linalg.norm(nrm[kk_]), 1e-9)
                            out_ = np.linalg.norm(nrm[kk_]) * (1.1 + rr_g.uniform(0.0, 0.2))
                            x_ = float(np.interp(at_j, s_all, d[:, 0])) + sg_f * un2[0] * out_
                            y_ = float(np.interp(at_j, s_all, d[:, 1])) + sg_f * un2[1] * out_
                            hedges_r2.bank_group_clump(sh, P, rr_g, look_, x_, y_, float(surface(np.array([x_]), np.array([y_]))[0]) + base,
                                                       rr_g.uniform(0.45, 0.85) * sz_, rr_g.uniform(0.5, 0.9) * sz_, sg_f * un2, 0.0, gg_)
                        self.stats["hedge_foot_clumps"] = self.stats.get("hedge_foot_clumps", 0) + n_
                        at += rr_g.uniform(2.5, 6.0) * (0.6 if tr["lush"] else 1.0) * 1.083 * n_ / float(gg_["keep"])
                        continue
                    kk_ = min(int(np.searchsorted(s_all, at)), len(d) - 1)
                    un2 = nrm[kk_] / max(np.linalg.norm(nrm[kk_]), 1e-9)
                    out_ = np.linalg.norm(nrm[kk_]) * (1.15 + rr_g.uniform(0.0, 0.3))
                    x_ = float(np.interp(at, s_all, d[:, 0])) + sg_f * un2[0] * out_
                    y_ = float(np.interp(at, s_all, d[:, 1])) + sg_f * un2[1] * out_
                    bank_clump(sh, P, rr_g, str(rr_g.choice(looks_f, p=p_f)), x_, y_, float(surface(np.array([x_]), np.array([y_]))[0]) + base,
                               rr_g.uniform(0.45, 0.85), rr_g.uniform(0.5, 0.9), sg_f * un2)
                    self.stats["hedge_foot_clumps"] = self.stats.get("hedge_foot_clumps", 0) + 1
                    at += rr_g.uniform(2.5, 6.0) * (0.6 if tr["lush"] else 1.0) * float(rr_g.choice([0.35, 1.0, 1.9]))   # in groups, not a row
                br3_ = hedges_r3.part(self.c, "breakers") if bush_v is not None else None
                if tr["style"] == "r" or br3_ is not None:
                    # hedges round 3 breakers (T-063): thorn and bramble standing out of the top of every uncut hedge,
                    # not only the ragged ones (Chris 0.39.1: "underdeveloped"; 2022 car film 1094 s Handley's, 233 s 3,150 m).
                    # Their own random numbers for a hedge that was not ragged, so the rest of the hedge does not move.
                    rr_t = rr_g if tr["style"] == "r" else rng_for(("hedges_r3_breakers", *seed_))
                    ev_ = (8, 25) if br3_ is None else tuple(float(x_) for x_ in br3_["every_ragged_m" if tr["style"] == "r" else "every_m"])
                    if br3_ is not None:
                        self.stats["hedges_r3_breaker_m"] = self.stats.get("hedges_r3_breaker_m", 0) + int(s_all[-1])
                    looks_t = [g for g in tr["growth"] if g in ("hawthorn", "bramble", "fuchsia", "gorse", "gorse_flower")] or ["hawthorn", "bramble"]
                    at = rr_t.uniform(0, 20)
                    while at < s_all[-1]:
                        look = str(rr_t.choice(looks_t))
                        tall_ = look in ("hawthorn", "fuchsia")
                        if gg_ is not None:
                            # hedges round 2 (T-058): one big card bush on the top read as a sticker against the sky
                            # (render 18,470 R); top_bush_parts smaller bushes (x top_bush_size, about the same card area)
                            # along 2-3 m of the top, sunk into it and shaded from the foot
                            hb_ = rr_t.uniform(1.0, 1.9) if tall_ else rr_t.uniform(0.6, 1.0)
                            rb_ = rr_t.uniform(0.8, 1.3)
                            ts_ = float(gg_["top_bush_size"])
                            for _j in range(int(gg_["top_bush_parts"])):
                                at_j = min(max(at + rr_t.uniform(-1.4, 1.4), 0.0), s_all[-1])
                                hedges_r2.group_cards(sh, P, rr_t, look, float(np.interp(at_j, s_all, d[:, 0])),
                                                      float(np.interp(at_j, s_all, d[:, 1])), float(np.interp(at_j, s_all, z + hk)) - 0.15,
                                                      hb_ * ts_ * rr_t.uniform(0.85, 1.15), rb_ * ts_ * rr_t.uniform(0.85, 1.15), gg_)
                            self.stats["hedge_top_bushes"] = self.stats.get("hedge_top_bushes", 0) + 1
                            at += rr_t.uniform(*ev_)
                            continue
                        shrub_cards(sh, P, rr_t, look, float(np.interp(at, s_all, d[:, 0])), float(np.interp(at, s_all, d[:, 1])),
                                    float(np.interp(at, s_all, z + hk)) - 0.35, rr_t.uniform(1.0, 1.9) if tall_ else rr_t.uniform(0.6, 1.0),
                                    rr_t.uniform(0.8, 1.3))
                        self.stats["hedge_top_bushes"] = self.stats.get("hedge_top_bushes", 0) + 1
                        at += rr_t.uniform(*ev_)
        if rural and mat == "hedge" and s_all[-1] > 6 and self.c.get("hedge_emergents", True) and \
                not getattr(self, "_neat_bank", False):     # T-049 neat bank (top "N"): no trees out of its low hedge
            # hawthorn, ash and elder left to grow up out of the hedge, one every 20-70 m (film frames, the
            # hedgerow trees of the lowland stretches). ESTIMATED spacing and heights.
            rr = rng_for(("hedge_tree", *seed_))
            lo_, hi_ = self.c.get("hedge_emergent_every_m", [20.0, 70.0])
            if clipped:                                   # a clipped hedge has few trees left in it (ESTIMATED: half as many)
                lo_, hi_ = lo_ * 2, hi_ * 2
            if getattr(self, "_hedge_tall", False):       # an overgrown hedge: its height is trees (see the cap above)
                lo_, hi_ = self.c.get("hedge_tall_tree_every_m", [7.0, 16.0])
            at = rr.uniform(0, hi_)
            while at < s_all[-1]:
                x_ = float(np.interp(at, s_all, d[:, 0]))
                y_ = float(np.interp(at, s_all, d[:, 1]))
                ztop = float(np.interp(at, s_all, hk))
                sp_ = str(rr.choice(["hawthorn", "hawthorn", "ash", "elder"]))
                if self._open_run_at(x_, y_):                 # scenery.open_runs: the films show no hedgerow trees here
                    self.stats["hedge_emergents_open_runs"] = self.stats.get("hedge_emergents_open_runs", 0) + 1
                    at += rr.uniform(lo_, hi_)
                    continue
                self._tree(lay, x_, y_, float(np.interp(at, s_all, z)), P, h=ztop + (rr.uniform(1.0, 3.5) if not getattr(self, "_hedge_tall", False) else rr.uniform(2.5, 5.5)),
                           rad=rr.uniform(1.4, 2.4), species=sp_, full=veg)
                self.stats["hedge_emergents"] = self.stats.get("hedge_emergents", 0) + 1
                at += rr.uniform(lo_, hi_)
        if rural and mat in ("bank", "rock") and bank_round and s_all[-1] > 3 and self.c.get("bank_face_growth", True):
            # what clothes the face that looks at the road (2023 onboard, Glen Helen 305-310 s, Cronk-y-Voddy, Rhencullen:
            # no Manx bank shows a bare face). 12 Dec, item 5: the plants and how thick they stand now follow the film
            # row's note. Long June grass and bracken everywhere (15,100 m left is a wall of both), the plants the note
            # names in their place (gorse, fuchsia, bramble, heather), twice as thick where it says dense or overgrown,
            # thin where it says mown. Two cards a clump (was three), so twice the clumps cost a third more.
            # SEEN: that the faces are clothed, and the plants named. ESTIMATED: spacing, sizes, each clump's place.
            rr = rng_for(("bank_face_growth", *seed_))
            sh = lay.mesh("Shrubs", "veg_shrubs", *d[len(d) // 2])
            lo_f, hi_f = self.c.get("bank_face_growth_every_m", [0.9, 2.6])
            if veg and mat == "bank":
                looks_f, p_f = verdure.growth_mix(tr, fl_, "face")
                k_f = 0.3 if tr["lush"] or "bracken" in tr["growth"] or tr["style"] == "r" else 3.0 if tr["face"] == "b" else 0.45
                ra_ = [1.0, 0.80, 0.50, 0.17]
                rb_ = [0.0, 0.45, 0.80, 0.96]
            else:
                looks_f, p_f = ["bracken", "gorse", "heather"], ([0.7, 0.2, 0.1] if mat == "bank" else [0.25, 0.5, 0.25])
                k_f = 1.0 if mat == "bank" else 1.8
                ra_, rb_ = [1.0, 0.32], [0.0, 1.0]
            rcg_ = (self.c.get("rock_cutting_face") or {}) if mat == "rock" else {}
            f_lo = 0.0
            if rcg_.get("enabled", False):
                # rock_cutting_face: ferns, bramble and grass hang from the top of the cutting; the lower face is bare
                # rock (SEEN 2023 283.4 s, Laurel Bank; 324.1 s "brown shale rock face with fern fringe"). Gorse and
                # heather are moorland plants, not a wooded glen's. ESTIMATED: the mix and spacing.
                g_ = rcg_.get("growth") or {}
                looks_f = list(g_.get("looks", ["bracken", "bramble", "grass"]))
                p_f = np.asarray(g_.get("p", [0.5, 0.25, 0.25]), float)
                p_f = list(p_f / p_f.sum())
                k_f = float(g_.get("spacing_k", 2.2))
                f_lo = float(g_.get("from", 0.5))
            at = rr.uniform(0, hi_f)
            gg_ = hedges_r2.part(self.c, "grouped_growth") if (veg and mat == "bank") else None
            while at < s_all[-1]:
                if gg_ is not None:
                    # hedges round 2 (T-058): the face's plants in groups of one kind (a patch of bracken, a bramble
                    # mound, campion and grass together), sunk into the face and shaded from the foot, longer gaps
                    # between groups: keep x the clumps a metre of before. The films (16,680, 56,300, 19,230 R) show a
                    # continuous mass where single clumps stood as stickers. ESTIMATED: sizes, spread, shade.
                    look = str(rr.choice(looks_f, p=p_f))
                    big_ = look in ("bramble", "gorse", "gorse_flower", "fuchsia")
                    n_ = hedges_r2.group_n(rr, gg_)
                    foot_g = rr.random() < 0.36
                    f_g = rr.uniform(0.45, 0.9)
                    sz_ = float(gg_["size"])
                    for _j in range(n_):
                        at_j = min(max(at + rr.uniform(-1.0, 1.0) * float(gg_["spread_m"]), 0.0), s_all[-1])
                        kk_ = min(int(np.searchsorted(s_all, at_j)), len(d) - 1)
                        un2 = nrm[kk_] / max(np.linalg.norm(nrm[kk_]), 1e-9)
                        hw_, hh_k = float(np.linalg.norm(nrm[kk_])), float(np.interp(at_j, s_all, hk))
                        if foot_g:
                            f_, out_, slope_ = 0.0, hw_ * 1.0 + rr.uniform(0.0, 0.2), 0.0
                        else:
                            f_ = float(np.clip(f_g + rr.uniform(-0.1, 0.1), 0.4, 0.97))
                            out_ = hw_ * float(np.interp(f_, rb_, ra_)) - 0.02
                            j_ = 1 if f_ < 0.80 else 2
                            slope_ = float(np.arctan2((rb_[j_ + 1] - rb_[j_]) * hh_k, max((ra_[j_] - ra_[j_ + 1]) * hw_, 0.05)))
                        x_ = float(np.interp(at_j, s_all, d[:, 0])) + sg_f * un2[0] * out_
                        y_ = float(np.interp(at_j, s_all, d[:, 1])) + sg_f * un2[1] * out_
                        zf = float(np.interp(at_j, s_all, z)) + f_ * hh_k
                        if f_ == 0.0:
                            zf = float(surface(np.array([x_]), np.array([y_]))[0]) + base
                        hedges_r2.bank_group_clump(sh, P, rr, look, x_, y_, zf,
                                                   rr.uniform(0.5, 1.0) * (1.15 if look == "bracken" else 1.0) * sz_,
                                                   rr.uniform(0.55, 1.0) * (1.25 if big_ else 1.0) * sz_, sg_f * un2, slope_, gg_)
                    at += rr.uniform(lo_f, hi_f) * k_f * 1.033 * n_ / float(gg_["keep"])
                    self.stats["bank_face_clumps"] = self.stats.get("bank_face_clumps", 0) + n_
                    continue
                kk_ = min(int(np.searchsorted(s_all, at)), len(d) - 1)
                un2 = nrm[kk_] / max(np.linalg.norm(nrm[kk_]), 1e-9)
                hw_, hh_k = float(np.linalg.norm(nrm[kk_])), float(np.interp(at, s_all, hk))
                look = str(rr.choice(looks_f, p=p_f))
                big_ = look in ("bramble", "gorse", "gorse_flower", "fuchsia")
                if veg and mat == "bank":
                    # at the foot, on the verge (a third of the clumps), or on the battered upper face and the shoulder:
                    # nothing stands on the steep lower face, where growth hangs down from above (films)
                    if rr.random() < 0.36:
                        f_, out_, slope_ = 0.0, hw_ * 1.0 + rr.uniform(0.0, 0.25), 0.0
                    else:
                        f_ = rr.uniform(0.45, 0.97)
                        out_ = hw_ * float(np.interp(f_, rb_, ra_)) + 0.03
                        j_ = 1 if f_ < 0.80 else 2
                        slope_ = float(np.arctan2((rb_[j_ + 1] - rb_[j_]) * hh_k, max((ra_[j_] - ra_[j_ + 1]) * hw_, 0.05)))
                    x_ = float(np.interp(at, s_all, d[:, 0])) + sg_f * un2[0] * out_
                    y_ = float(np.interp(at, s_all, d[:, 1])) + sg_f * un2[1] * out_
                    zf = float(np.interp(at, s_all, z)) + f_ * hh_k
                    if f_ == 0.0:                              # at the foot: on the verge as it lies there
                        zf = float(surface(np.array([x_]), np.array([y_]))[0]) + base
                    bank_clump(sh, P, rr, look, x_, y_, zf, rr.uniform(0.5, 1.0) * (1.15 if look == "bracken" else 1.0),
                               rr.uniform(0.55, 1.0) * (1.25 if big_ else 1.0), sg_f * un2, slope_)
                else:
                    f_ = rr.uniform(f_lo, 0.85 if f_lo < 0.85 else 0.97)    # how far up the face
                    out_ = hw_ * float(np.interp(f_, rb_, ra_)) + 0.05
                    x_ = float(np.interp(at, s_all, d[:, 0])) + sg_f * un2[0] * out_
                    y_ = float(np.interp(at, s_all, d[:, 1])) + sg_f * un2[1] * out_
                    zf = float(np.interp(at, s_all, z)) + f_ * hh_k * 0.9
                    shrub_cards(sh, P, rr, look, x_, y_, zf, rr.uniform(0.5, 1.0), rr.uniform(0.45, 0.85))
                at += rr.uniform(lo_f, hi_f) * k_f * (float(rr.choice([0.5, 1.0, 1.6])) if veg else 1.0)
                self.stats["bank_face_clumps"] = self.stats.get("bank_face_clumps", 0) + 1
        if seam4_k is not None and seam4_k.any() and s_all[-1] > 2:
            # hedges round 4 bank_seam: the face's own plants (the note's ferns, ivy, bramble, long grass) hanging over the
            # line where the lower face's rock, stone or earth meets the turf, every every_m along it (2023 onboard
            # 1,231.0 s, the Nook lane: the bank under ferns and shrubs, no line). ESTIMATED: sizes and spacing.
            bs4_ = hedges_r4.part(self.c, "bank_seam")
            rr4 = rng_for(("hedges_r4_seam_growth", *seed_))
            sh4 = lay.mesh("Shrubs", "veg_shrubs", *d[len(d) // 2])
            looks4, p4 = verdure.growth_mix(tr, fl_, "face")
            gg4 = hedges_r2.part(self.c, "grouped_growth")
            ev4 = tuple(float(x_) for x_ in bs4_["every_m"])
            sz4 = float(bs4_["size"])
            at = rr4.uniform(0, ev4[1])
            n4 = 0
            while at < s_all[-1]:
                kk_ = min(int(np.searchsorted(s_all, at, side="right")) - 1, len(d) - 2)
                if seam4_k[kk_] or seam4_k[kk_ + 1]:
                    t_ = float(np.clip((at - s_all[kk_]) / max(s_all[kk_ + 1] - s_all[kk_], 1e-6), 0, 1))
                    j4 = 2 if (seam4_hi[kk_] or seam4_hi[kk_ + 1]) else 1
                    fr_ = float(ring_b[j4][kk_] * (1 - t_) + ring_b[j4][kk_ + 1] * t_) + float(bs4_["lift"])
                    ra4 = float(ring_a[j4][kk_] * (1 - t_) + ring_a[j4][kk_ + 1] * t_)
                    rb4 = float(ring_b[j4 + 1][kk_] * (1 - t_) + ring_b[j4 + 1][kk_ + 1] * t_)
                    ra4n = float(ring_a[j4 + 1][kk_] * (1 - t_) + ring_a[j4 + 1][kk_ + 1] * t_)
                    hw_ = float(np.linalg.norm(nrm[kk_]))
                    hh_ = float(np.interp(at, s_all, hk))
                    un2 = sg_f * nrm[kk_] / max(hw_, 1e-9)
                    x_ = float(np.interp(at, s_all, d[:, 0])) + un2[0] * (hw_ * ra4 - 0.02)
                    y_ = float(np.interp(at, s_all, d[:, 1])) + un2[1] * (hw_ * ra4 - 0.02)
                    zf = float(np.interp(at, s_all, z)) + fr_ * hh_
                    slope_ = float(np.arctan2(max(rb4 - fr_, 0.05) * hh_, max((ra4 - ra4n) * hw_, 0.05)))
                    look = str(rr4.choice(looks4, p=p4))
                    h4 = rr4.uniform(0.45, 0.8) * sz4
                    r4 = rr4.uniform(0.55, 0.9) * sz4 * (1.2 if look in ("bramble", "gorse", "fuchsia") else 1.0)
                    if gg4 is not None:
                        hedges_r2.bank_group_clump(sh4, P, rr4, look, x_, y_, zf, h4, r4, un2, slope_, gg4)
                    else:
                        bank_clump(sh4, P, rr4, look, x_, y_, zf, h4, r4, un2, slope_)
                    n4 += 1
                at += rr4.uniform(*ev4)
            self.stats["hedges_r4_seam_clumps"] = self.stats.get("hedges_r4_seam_clumps", 0) + n4
        if rural and mat == "bank" and clumps and s_all[-1] > 3:
            # growth on the bank top. 12 Dec, item 5 ("bank tops without growth"): one clump every 3-9 m of gorse, bracken
            # and heather left most of every top bare. Now every 1.5-4.5 m (8-20 m on a bank the note calls mown), from
            # the plants the note names and the stretch's mix: gorse on the exposed stretches, fuchsia, bramble and
            # hawthorn bushes in the lowlands, long grass between. ESTIMATED places and sizes; SEEN: the plants named.
            rr = rng_for(("bank_top", *seed_))
            sh = lay.mesh("Shrubs", "veg_shrubs", *d[len(d) // 2])
            if veg:
                looks_t, p_t = verdure.growth_mix(tr, fl_, "top")
                gap_t = (8.0, 20.0) if tr["face"] == "b" else (1.5, 4.5)
                if getattr(self, "_manx_edge", False):
                    # Manx banks: one growth on a sod bank's top (the survey's scrub pass is not drawn over it), lower and
                    # in clumps with grass between: 2023 film 412.9 s, Barregarrow right, a grass bank with gorse patches,
                    # drawn as a row of 2 m cones (bank 1.15 m + clumps up to 2.2 m on top). ESTIMATED.
                    gap_t = tuple(float(g_) * float((self.c.get("manx_banks") or {}).get("bank_top_gap_x", 1.6)) for g_ in gap_t)
            else:
                looks_t, p_t, gap_t = ["gorse", "bracken", "heather", "gorse_flower"], [0.45, 0.35, 0.15, 0.05], (3.0, 9.0)
            at = rr.uniform(0, 4)
            gg_ = hedges_r2.part(self.c, "grouped_growth") if veg else None
            while at < s_all[-1]:
                if gg_ is not None:
                    # hedges round 2 (T-058): the top's growth in groups of one plant (a gorse patch, a bramble mound
                    # with grass), sunk into the top, shaded from the foot; keep x the clumps a metre of before
                    look = str(rr.choice(looks_t, p=p_t))
                    hh_, rr2 = {"hawthorn": ((1.1, 2.2), (0.8, 1.3)), "fuchsia": ((0.9, 1.6), (0.7, 1.2)), "bramble": ((0.5, 0.9), (0.8, 1.4)),
                                "gorse": ((0.6, 1.3), (0.6, 1.1)), "gorse_flower": ((0.6, 1.3), (0.6, 1.1)), "grass": ((0.45, 0.8), (0.5, 0.9)),
                                "bracken": ((0.6, 1.1), (0.5, 0.9))}.get(look, ((0.4, 0.9), (0.4, 0.8)))
                    hs_ = float((self.c.get("manx_banks") or {}).get("bank_top_h_x", 0.65)) if getattr(self, "_manx_edge", False) else 1.0
                    n_ = hedges_r2.group_n(rr, gg_)
                    sz_ = float(gg_["size"])
                    for _j in range(n_):
                        at_j = min(max(at + rr.uniform(-1.0, 1.0) * float(gg_["spread_m"]), 0.0), s_all[-1])
                        x_ = float(np.interp(at_j, s_all, d[:, 0])) + rr.normal(0, w * 0.08)
                        y_ = float(np.interp(at_j, s_all, d[:, 1])) + rr.normal(0, w * 0.08)
                        zt = float(np.interp(at_j, s_all, z + hk)) - 0.1
                        hedges_r2.group_cards(sh, P, rr, look, x_, y_, zt, rr.uniform(*hh_) * hs_ * sz_, rr.uniform(*rr2) * sz_, gg_)
                    at += rr.uniform(*gap_t) * n_ / float(gg_["keep"])
                    self.stats["bank_top_clumps"] = self.stats.get("bank_top_clumps", 0) + n_
                    continue
                x_ = float(np.interp(at, s_all, d[:, 0])) + rr.normal(0, w * 0.08)
                y_ = float(np.interp(at, s_all, d[:, 1])) + rr.normal(0, w * 0.08)
                zt = float(np.interp(at, s_all, z + hk)) - 0.1
                look = str(rr.choice(looks_t, p=p_t))
                hh_, rr2 = {"hawthorn": ((1.1, 2.2), (0.8, 1.3)), "fuchsia": ((0.9, 1.6), (0.7, 1.2)), "bramble": ((0.5, 0.9), (0.8, 1.4)),
                            "gorse": ((0.6, 1.3), (0.6, 1.1)), "gorse_flower": ((0.6, 1.3), (0.6, 1.1)), "grass": ((0.45, 0.8), (0.5, 0.9)),
                            "bracken": ((0.6, 1.1), (0.5, 0.9))}.get(look, ((0.4, 0.9), (0.4, 0.8)))
                hs_ = float((self.c.get("manx_banks") or {}).get("bank_top_h_x", 0.65)) if getattr(self, "_manx_edge", False) else 1.0
                shrub_cards(sh, P, rr, look, x_, y_, zt, rr.uniform(*hh_) * hs_, rr.uniform(*rr2))
                at += rr.uniform(*gap_t)
                self.stats["bank_top_clumps"] = self.stats.get("bank_top_clumps", 0) + 1

    def verge_strip_w(self):
        """Width (m past the edge) of a gravel or stone verge strip at each station and side (scenery.verge_strips,
        14 Dec; drawn as ground material by build_track.ground_mats); 0 where none. Plants of the verge fringe keep off it."""
        if getattr(self, "_vsw", None) is not None:
            return self._vsw
        w = np.zeros((len(self.st), 2))
        vs_ = self.c.get("verge_strips") or {}
        if vs_.get("enabled", False):
            s_map = self.s_map if getattr(self, "s_map", None) is not None else self.st
            for v_ in vs_.get("strips") or []:
                if not v_.get("enabled", True) or v_.get("rough"):
                    continue                    # a rough-grass verge (review-v0.27.0 finding 10) keeps its plants
                a_, b_ = float(v_["from"]), float(v_["to"])
                if getattr(self, "to_new", None) is not None:
                    a_, b_ = (float(self.to_new(np.array([q_]))[0]) for q_ in (a_, b_))
                inn = (s_map >= a_) & (s_map <= b_)
                for col in ((0, 1) if v_.get("side", "B") == "B" else (0,) if v_["side"] == "L" else (1,)):
                    # plants_clear_m: the fringe keeps off this far even where the strip is narrower (0.23.x: the
                    # 1.2 m strip; the film's bank behind it is short turf, and the budget stays as with the 2 m strip)
                    w[inn, col] = np.maximum(w[inn, col], max(float(v_.get("width_m", vs_.get("width_m", 2.0))),
                                                              float(vs_.get("plants_clear_m", 0.0))))
        self._vsw = w
        return w

    def _scar_cfg(self):
        """scenery.mountain_scars (15 Dec, mountain scars pass; docs/scenery.md "Mountain cut-bank scars and the toe"):
        the settings when on, else None (off = no earth on the cut-bank faces, as 0.32.0)."""
        c_ = self.c.get("mountain_scars")
        if isinstance(c_, bool):
            c_ = {"enabled": c_}
        c_ = {"enabled": False, **(c_ or {})}
        return c_ if c_["enabled"] else None

    def _scar_materials(self):
        c_ = self._scar_cfg()
        return (str(c_.get("material", "moor_earth")),) if c_ else ()

    def _scar_patches(self):
        """Patches of bare earth on the Mountain's cut-bank faces, from data/moor_scars.csv (rows from the film survey's
        notes, checked against the frames): [(side, a, b, kind, band, lo, hi)]. A row with share 1 is one patch over its
        stations (a scar seen in a frame); share < 1 places patches len_m long over that share of the row, by a seeded
        draw per row. SEEN / ESTIMATED per row in the file's basis column."""
        if "_scar_list" in self.__dict__:
            return self._scar_list
        c_ = self._scar_cfg()
        out = []
        path = getattr(self, "work", self.root) / str(c_.get("data", "data/moor_scars.csv")) if c_ else None
        if path is not None and path.exists():
            l0, l1 = (float(v) for v in c_.get("len_m", [5.0, 16.0]))
            with path.open(encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    a, b = float(r["from_m"]), float(r["to_m"])
                    sh = float(r.get("share") or 1.0)
                    lo, hi = float(r.get("lo") or 0.0), float(r.get("hi") or 0.3)
                    key = (str(r["side"]).upper(), r["kind"].strip(), r["band"].strip())
                    if sh >= 0.999:
                        out.append((*key[:1], a, b, *key[1:], lo, hi))
                        continue
                    rr = rng_for(("moor_scar", int(a), key[0]))
                    gap_mean = 0.5 * (l0 + l1) * (1.0 - sh) / max(sh, 1e-3)
                    at = a + rr.uniform(0, gap_mean)
                    while at < b - l0 * 0.5:
                        ln = rr.uniform(l0, l1)
                        dh = rr.uniform(-0.08, 0.08)
                        out.append((key[0], at, min(b, at + ln), key[1], key[2], max(0.0, lo + dh) if lo > 0 else 0.0,
                                    min(0.97, hi + dh)))
                        at += ln + rr.exponential(gap_mean)
        self._scar_list = out
        return out

    def _lowland_scars(self):
        """Bare earth on lowland sod banks (scenery.lowland_scars, landmark pass G; docs/scenery.md "Earth on lowland sod
        banks"): [(side, a, b, kind, band)] from data/lowland_scars.csv, patches len_m long over a row's share (a seeded
        draw per row, as _scar_patches). Empty when off (as staging-0.34)."""
        if "_low_scar_list" in self.__dict__:
            return self._low_scar_list
        c_ = self.c.get("lowland_scars")
        c_ = {"enabled": bool(c_)} if isinstance(c_, bool) else dict(c_ or {})
        out = []
        path = getattr(self, "work", self.root) / str(c_.get("data", "data/lowland_scars.csv"))
        if c_.get("enabled", False) and path.exists():
            l0, l1 = (float(v) for v in c_.get("len_m", [3.0, 9.0]))
            with path.open(encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    a, b = float(r["from_m"]), float(r["to_m"])
                    sh = float(r.get("share") or 1.0)
                    key = (str(r["side"]).upper(), r["kind"].strip(), r["band"].strip())
                    if sh >= 0.999:
                        out.append((key[0], a, b, key[1], key[2]))
                        continue
                    rr = rng_for(("lowland_scar", int(a), key[0]))
                    gap_mean = 0.5 * (l0 + l1) * (1.0 - sh) / max(sh, 1e-3)
                    at = a + rr.uniform(0, gap_mean)
                    while at < b - l0 * 0.5:
                        ln = rr.uniform(l0, l1)
                        out.append((key[0], at, min(b, at + ln), key[1], key[2]))
                        at += ln + rr.exponential(gap_mean)
        self._low_scar_list = out
        self._low_scar_cfg = c_
        return out

    def _lowland_scar_segs(self, d, sg_f, surface):
        """Per segment of a sod bank's line d: (band, tint) of the bare earth there, band 0 none, 1 foot (the steep lower
        face), 2 face (the lower and the battered upper face); None when no patch reaches this bank."""
        pts = self._lowland_scars()
        if not pts or len(d) < 2:
            return None
        mid = (d[1:] + d[:-1]) / 2
        i_, o_, _ = surface.station_offset(mid[:, 0], mid[:, 1])
        st_ = self.st[i_]
        sd_ = np.where(o_ > 0, "L", "R")
        kinds = self._low_scar_cfg.get("kinds") or {"red": [0.70, 0.52, 0.46]}
        band = np.zeros(len(mid), int)
        tint = [None] * len(mid)
        for side, a, b, kd, bd in pts:
            if kd not in kinds:
                continue
            m = (sd_ == side) & (st_ >= a) & (st_ <= b)
            for k in np.flatnonzero(m):
                band[k] = max(band[k], 2 if bd == "face" else 1)
                tint[k] = tuple(float(v) for v in kinds[kd])
        if not band.any():
            return None
        self.stats["lowland_scar_m"] = self.stats.get("lowland_scar_m", 0) + \
            int(round(float(np.linalg.norm(np.diff(d, axis=0), axis=1)[band > 0].sum())))
        return band, tint

    def _scar_profile(self, s_, sg):
        """Per station of a cut slope: (lo, hi) as shares of the face between the toe and brow rows (nan where no
        scar), and the kind (index into scenery.mountain_scars.kinds) at each station. lo 0 = down to the toe (the
        foot band, below the toe row, is earth too). The ends of a patch taper over taper_m to a point, and its upper
        and lower edges wander (ragged turf edges, ESTIMATED)."""
        c_ = self._scar_cfg()
        n = len(s_)
        lo, hi = np.full(n, np.nan), np.full(n, np.nan)
        kind = np.full(n, -1)
        if not c_:
            return lo, hi, kind
        sd_ = "L" if sg > 0 else "R"
        kinds = list((c_.get("kinds") or {}).keys())
        taper = float(c_.get("taper_m", 3.0))
        rag = float(c_.get("ragged", 0.22))
        for side, a, b, kd, band, l_, h_ in self._scar_patches():
            if side != sd_ or b < s_[0] or a > s_[-1] or kd not in kinds:
                continue
            m = (s_ >= a) & (s_ <= b)
            if not m.any():
                continue
            ss = s_[m]
            u = (ss - a) / max(b - a, 1e-6)
            # a blob, not a band: rounded ends over taper_m, fuller in the middle, its middle line and both edges
            # wandering over 4-12 m (the stations are 2 m apart; nothing finer)
            t = smoothstep(np.clip(np.minimum(ss - a, b - ss) / max(min(taper, (b - a) / 2), 0.5), 0, 1)) * \
                (0.7 + 0.3 * np.sin(np.pi * np.clip(u, 0, 1)))
            ph = rng_for(("moor_scar_edge", int(a), side)).uniform(0, 2 * np.pi, 6)
            n1 = 0.6 * np.sin(2 * np.pi * ss / 9.1 + ph[0]) + 0.4 * np.sin(2 * np.pi * ss / 4.3 + ph[1])
            n2 = 0.6 * np.sin(2 * np.pi * ss / 8.3 + ph[2]) + 0.4 * np.sin(2 * np.pi * ss / 4.7 + ph[3])
            n3 = 0.7 * np.sin(2 * np.pi * ss / 12.7 + ph[4]) + 0.3 * np.sin(2 * np.pi * ss / 6.1 + ph[5])
            if band == "foot" or l_ <= 0.0:
                lo_ = np.zeros(len(ss))
                hi_ = np.clip(h_ * t * (1 + rag * n2), 0.0, 0.97)
            else:
                cm, hw = 0.5 * (l_ + h_), 0.5 * (h_ - l_)
                cm = cm + 0.5 * rag * hw * n3
                lo_ = np.clip(cm - hw * t * (1 + rag * n1), 0.02, 0.97)
                hi_ = np.clip(cm + hw * t * (1 + rag * n2), 0.02, 0.97)
                hi_ = np.maximum(hi_, lo_)
            have = ~np.isnan(lo[m])                     # overlapping patches: the union
            lo[m] = np.where(have, np.fmin(lo[m], lo_), lo_)
            hi[m] = np.where(have, np.fmax(hi[m], hi_), hi_)
            kind[m] = kinds.index(kd)
        return lo, hi, kind

    def _cut_slopes_merged(self, lay, surface, P):
        """Draw the Mountain's cut slopes queued by _survey_edges as continuous strips (12 Dec, look pass: "faceted
        two-tone wedges"). Each film run used to be its own piece with its own height, foot line and closed ends, so
        every change of the survey's height class or setback (every 10-40 m) made a step and a triangular end wall.
        Here the runs of one side that follow each other are one strip: height and foot line vary smoothly along it
        (5 m and 4 m Gaussian), and it runs out into the ground over 8 m at each true end instead of ending in a wall.
        SEEN: where a bank is, its height class, rock, fence. ESTIMATED: the smoothing lengths and the run-out."""
        jobs = self.__dict__.pop("_cut_jobs", [])
        n = len(self.st)
        step = float(np.median(np.diff(self.st)))
        every = max(1, int(round(2.0 / step)))
        for sg in (1.0, -1.0):
            H, O = np.full(n, np.nan), np.full(n, np.nan)
            FEN, ROCK = np.zeros(n, bool), np.zeros(n, bool)
            for sg_, k, o, h, fence, rock in jobs:
                if sg_ != sg:
                    continue
                if (np.diff(k) <= 0).any():               # a run across the lap's end: as before
                    self._cut_slope(lay, k, sg, o, h, surface, P, fence=fence, rock=rock)
                    continue
                idx = np.arange(k[0], k[-1] + 1)
                H[idx], O[idx] = h, np.interp(idx, k, o)
                FEN[idx], ROCK[idx] = fence, rock
            have = ~np.isnan(H)
            for gap in _runs(~have):                      # runs are sampled every 2 m: close the joints between them
                if 0 < gap[0] and gap[-1] < n - 1 and len(gap) <= 2 * every + 1:
                    for A in (H, O):
                        A[gap] = np.interp(gap, [gap[0] - 1, gap[-1] + 1], [A[gap[0] - 1], A[gap[-1] + 1]])
                    FEN[gap], ROCK[gap] = FEN[gap[0] - 1], ROCK[gap[0] - 1]
            ro_ = banks_r3.part(self.c, "runout_outside") if banks_r2.part(self.c, "end_taper") is not None else None
            if ro_ is not None:
                # T-124 runout_outside (pipeline/banks_r3.py): each strip's run-out begins at the surveyed end and falls
                # away beyond it, into stations free on this side, up to length_m (half way to the next strip at most)
                col_ = 0 if sg > 0 else 1
                room_ = ~self.lined[:, col_] & ~self.mouth[:, col_] & ~self.junctions()[:, col_]
                if "survey_gap" in self.__dict__:
                    room_ &= ~self.survey_gap[:, col_]
                if col_ == getattr(self, "pit_side", 0):
                    room_ &= ~np.asarray(self.pit_rows, bool)
                ext_ = {int(r_[0]): (lo_, hi_) for r_, lo_, hi_ in
                        banks_r3.extensions(~np.isnan(H), room_, int(round(float(ro_["length_m"]) / step)))}
            for run in _runs(~np.isnan(H)):
                if len(run) < 3:
                    continue
                h = gaussian_filter1d(H[run], 5.0 / step, mode="nearest")
                o = np.maximum(gaussian_filter1d(O[run], 4.0 / step, mode="nearest"), self.half[run] + 0.45)
                fen_, rock_ = FEN[run], ROCK[run]
                lo_ = hi_ = 0
                if ro_ is not None:
                    lo_, hi_ = ext_.get(int(run[0]), (0, 0))
                    if lo_ or hi_:
                        run = np.arange(run[0] - lo_, run[-1] + hi_ + 1)
                        h = np.r_[np.full(lo_, h[0]), h, np.full(hi_, h[-1])]
                        o = np.maximum(np.r_[np.full(lo_, o[0]), o, np.full(hi_, o[-1])], self.half[run] + 0.45)
                        fen_ = np.r_[np.full(lo_, fen_[0]), fen_, np.full(hi_, fen_[-1])]
                        rock_ = np.r_[np.zeros(lo_, bool), rock_, np.zeros(hi_, bool)]
                        self.lined[run, col_] = True              # the run-out is this side's edge there: no rule fills it
                    self.stats["banks_r3_runout_out_m"] = self.stats.get("banks_r3_runout_out_m", 0) + int(round((lo_ + hi_) * step))
                a_ = np.arange(len(run))
                et_ = banks_r2.part(self.c, "end_taper")
                if et_ is None:
                    h = h * (0.06 + 0.94 * smoothstep(np.minimum(a_, len(run) - 1 - a_) * step / 8.0))
                else:
                    # T-013 round 2 end_taper: the height runs out over length_m to `floor`, and the rows' lift to the
                    # ground round them fades with it, so the end lies on the verge (the Bungalow 49,690 L: a sheer
                    # wedge; pipeline/banks_r2.py)
                    if ro_ is not None:
                        ef_ = banks_r3.end_factor(len(run), step, *banks_r3.runout_lengths(lo_, hi_, step, ro_))
                    else:
                        ef_ = banks_r2.end_factor(len(run), step, float(et_["length_m"]))
                    h = banks_r2.end_height(h, ef_, float(et_["floor"]))
                    self.stats["banks_r2_strip_ends"] = self.stats.get("banks_r2_strip_ends", 0) + 2
                pick = np.unique(np.r_[a_[::every], len(run) - 1])
                if et_ is None:
                    self._cut_slope(lay, run[pick], sg, o[pick], h[pick], surface, P, fence=fen_[pick], rock=rock_[pick],
                                    merged=True)
                else:
                    self._cut_slope(lay, run[pick], sg, o[pick], h[pick], surface, P, fence=fen_[pick], rock=rock_[pick],
                                    merged=True, end_f=ef_[pick])

    def _backfill(self, lay, k, sg, o, w, h, depth, dd, taper_, surface, P, lead=True):
        """scenery.retaining_backfill (review-v0.31.0 finding 5; fix pass 0.33): a tall retaining wall holds a garden or
        bank up to its top. Where the terrain behind is lower than the wall (the 30 m model cannot hold a garden terrace),
        the wall stood as a free-standing slab with a wavy top (Handley's 19,090 R, 0.31.0-0.32.0 renders at 19,040 and
        19,080). Drawn here: the fill behind the wall, level with its coping for depth_m (the row's backfill_m), then
        falling to the ground at 1 in back_run; before the wall's start the fill runs on for lead_m as a grass bank whose
        top falls to the ground, so the wall rises out of the bank as the film shows (SEEN 2023 onboard 398.5-399.41 s:
        the grass bank, the wall about 1-1.5 m beside the rider with shrubs and the garden on its top). Shrub clumps on
        the fill's front edge over the wall's first shrubs.first_m. The coping follows the ground smoothed over
        coping_smooth_m (coping: ground) or a straight line along the run (coping: level). Returns the coping height per
        point of dd (read by _wall through _top_z). ESTIMATED: depth, slopes, lead, the shrubs' places and sizes."""
        cfg = self.c.get("retaining_backfill") or {}
        k = np.asarray(k)
        o = np.asarray(o, float)
        cl = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(dd[:, :2], axis=0), axis=1))]
        zg = surface(dd[:, 0], dd[:, 1])
        f = np.ones(len(cl))
        if taper_ is not None:
            r0_, r1_, L0_, L1_ = taper_[:4]
            if r0_ < 1.0:
                f = np.minimum(f, r0_ + (1.0 - r0_) * np.clip(cl / max(L0_, 0.1), 0.0, 1.0))
            if r1_ < 1.0:
                f = np.minimum(f, r1_ + (1.0 - r1_) * np.clip((cl[-1] - cl) / max(L1_, 0.1), 0.0, 1.0))
        sp_ = max(float(np.median(np.diff(cl))) if len(cl) > 1 else 2.0, 0.1)
        if str(cfg.get("coping", "ground")) == "level" and len(cl) > 2:
            base = np.polyval(np.polyfit(cl, zg, 1), cl)
        else:
            base = gaussian_filter1d(zg, float(cfg.get("coping_smooth_m", 6.0)) / sp_, mode="nearest")
        zt = np.maximum(base + h * f, zg + 0.3)
        # the lead: stations before the wall's start, at the run's own spacing
        dk = int(k[1] - k[0]) if len(k) > 1 and k[1] > k[0] else 1
        step = float(np.median(np.diff(self.st)))
        n_l = int(round(float(cfg.get("lead_m", 8.0)) / max(dk * step, 0.1))) if lead else 0
        kl = np.arange(k[0] - n_l * dk, k[0], dk)
        kl = kl[kl >= 0]
        K = np.r_[kl, k].astype(int)
        lead = np.r_[np.ones(len(kl), bool), np.zeros(len(k), bool)]
        O = np.r_[np.full(len(kl), o[0]), o]
        ex, ey = sg * self.le[K], sg * self.ln[K]
        px, py = self.pe[K], self.pn[K]
        zline = np.r_[surface(px[:len(kl)] + ex[:len(kl)] * O[:len(kl)], py[:len(kl)] + ey[:len(kl)] * O[:len(kl)]), zg]
        H0 = float(zt[0] - zg[0])
        tl = (np.arange(len(kl)) + 1.0) / (len(kl) + 1.0)
        hl = np.r_[H0 * tl * tl * (3 - 2 * tl), zt - zline[len(kl):]]
        # rows across: A the front foot, B the crest (behind the coping), C the back of the level, D the back foot
        oA = np.where(lead, O - w / 2 + 0.05, O + w / 2)
        # the lead's face rises from the wall's front line (bank_run m back per m up), so beside the wall's first point it
        # covers most of the wall's end (the end showed as a cut face with the bank behind it, first try)
        oB = np.where(lead, O - w / 2 + 0.1 + float(cfg.get("bank_run", 0.8)) * hl, O + w / 2 + 0.02)
        zB = zline + hl - np.where(lead, 0.0, 0.03)
        xA, yA = px + ex * oA, py + ey * oA
        zA = np.where(lead, surface(xA, yA) - 0.05, zB - 0.02)
        xB, yB = px + ex * oB, py + ey * oB
        oC = oB + depth
        xC, yC = px + ex * oC, py + ey * oC
        zC = zB
        drop = np.maximum(zC - surface(xC, yC), 0.0)
        oD = oC + drop * float(cfg.get("back_run", 1.5)) + 0.6
        xD, yD = px + ex * oD, py + ey * oD
        zD = surface(xD, yD) - 0.15
        mid = len(K) // 2
        face = lay.mesh("Walls", "bank", xB[mid], yB[mid])
        top = lay.mesh("Spectators", str(cfg.get("material", "grass_verge")), xB[mid], yB[mid])
        rows_ = [(xA, yA, zA), (xB, yB, zB), (xC, yC, zC), (xD, yD, zD)]
        for i in range(len(K) - 1):
            j = i + 1
            nn = np.array([-ex[i], -ey[i], 0.8])
            for b_ in range(3):
                if b_ == 0 and not (lead[i] or lead[j]):
                    continue                                # behind the wall: hidden
                (x0, y0, z0_), (x1, y1, z1_) = rows_[b_], rows_[b_ + 1]
                (face if b_ == 0 else top).face([P(x0[i], y0[i], z0_[i]), P(x0[j], y0[j], z0_[j]), P(x1[j], y1[j], z1_[j]),
                                                 P(x1[i], y1[i], z1_[i])], nn if b_ == 0 else up_vec())
        # the far end closed down to the ground (the lead's start runs out to nothing)
        e_ = len(K) - 1
        tt = np.array([self.te[K[e_]], self.tn[K[e_]], 0.0])
        top.face([P(xA[e_], yA[e_], float(surface(xA[e_:e_ + 1], yA[e_:e_ + 1])[0]) - 0.2), P(xB[e_], yB[e_], zB[e_]),
                  P(xC[e_], yC[e_], zC[e_]), P(xD[e_], yD[e_], zD[e_])], tt)
        sh_c = cfg.get("shrubs") or {}
        n_s = 0
        if sh_c.get("enabled", True):
            rr = rng_for(("backfill_shrubs", int(self.st[k[0]]), int(sg)))
            sh = lay.mesh("Shrubs", "veg_shrubs", xB[mid], yB[mid])
            looks = list(sh_c.get("looks", ["fuchsia", "hawthorn", "bramble"]))
            lo_, hi_ = sh_c.get("every_m", [2.0, 4.0])
            h0_, h1_ = sh_c.get("height_m", [0.6, 1.3])
            sK = self.st[K] - self.st[K[0]]
            s_end = float(self.st[k[0]] - self.st[K[0]]) + float(sh_c.get("first_m", 20.0))
            at = rr.uniform(0, lo_)
            while at < min(s_end, sK[-1]):
                i = int(np.clip(np.searchsorted(sK, at), 0, len(K) - 1))
                u = rr.uniform(0.3, 1.6)
                x_, y_ = xB[i] + ex[i] * u, yB[i] + ey[i] * u
                hs_ = rr.uniform(h0_, h1_) * (1.0 if not lead[i] else max(0.5, hl[i] / max(H0, 0.1)))
                shrub_cards(sh, P, rr, str(rr.choice(looks)), x_, y_, float(zB[i]), hs_, rr.uniform(0.5, 0.9))
                n_s += 1
                at += rr.uniform(lo_, hi_)
        self.stats["backfill_m"] = self.stats.get("backfill_m", 0) + int(cl[-1])
        self.stats["backfill_lead_m"] = self.stats.get("backfill_lead_m", 0) + int(len(kl) * dk * step)
        self.stats["backfill_shrubs"] = self.stats.get("backfill_shrubs", 0) + n_s
        self.stats.setdefault("backfill_rise_m", []).append([int(self.st[k[0]]), round(float(drop[len(kl):].max()), 2),
                                                             round(float(drop[len(kl):].mean()), 2)])
        return zt

    def _cut_slope(self, lay, k, sg, o_foot, h, surface, P, fence=False, rock=False, merged=False, base=0.0, end_f=None):
        """A roadside bank on open moor, drawn as the films show it (2023 onboard 43.0-45.4 km, 46.2-47.0 km, left):
        not a free-standing sod hedge but the foot of the hillside cut back for the road, a grass face at about 37
        degrees rising 1 to 2 m and then running back, nearly level, into the hill. Before 12 Dec these were the
        lowland bank: a sheer 1.8 m slab with a flat top, standing in front of the slope ("a green wall").
        Per station: foot at o_foot from the centre line, crest h up the face, then a line rising 1 in 10 until
        it meets the ground (searched 12 m back); where the ground never rises to meet it (level or falling moor)
        the bank stands free, 1.2 m across the top with a 1 in 1.5 back. The face is a Walls object (solid, as any
        bank); the top and back are Spectators (drawn, not solid).
        Look pass (12 Dec): six rows across instead of four (a hollow toe, a rounded brow), all with smooth normals
        (pipeline/normals.py), and above scenery.moor_bank_above_m the whole bank is in the moor's own ground
        material (`moor_bank`: the terrain's `scrub` under a name that stays solid, so the moor's colour drifts run on over the bank) instead of a darker `bank` face
        under a `grass_verge` top. h, fence and rock may be given per station (merged strips, _cut_slopes_merged).
        SEEN: that the bank is a slope tied into the hill. ESTIMATED: the angles, the profile, and the height within
        the film's class (low, mid, high)."""
        k = np.asarray(k)
        if len(k) < 2:
            return
        h = np.broadcast_to(np.asarray(h, float), k.shape)
        fence_a = np.broadcast_to(np.asarray(fence, bool), k.shape)
        rock_a = np.broadcast_to(np.asarray(rock, bool), k.shape)
        run = 1.0 / 0.75                                      # metres back per metre up the face
        s_ = self.st[k]
        ph = rng_for(("cut_slope", int(s_[0]), int(sg))).uniform(0, 2 * np.pi, 2)
        hk = h * (1 + 0.14 * np.sin(2 * np.pi * s_ / 37.0 + ph[0]) + 0.07 * np.sin(2 * np.pi * s_ / 11.0 + ph[1]))
        ex, ey = sg * self.le[k], sg * self.ln[k]             # unit vector away from the road
        fx, fy = self.pe[k] + ex * o_foot, self.pn[k] + ey * o_foot
        zf = surface(fx, fy) + base                           # base: the top of a retaining wall in front (retaining_walls)
        rc = hk * run
        us = np.arange(0.0, 13.0, 1.0)
        tail = np.full(len(k), np.nan)
        for u in us:                                          # first place the hill reaches the 1 in 10 line
            g = surface(fx + ex * (rc + u), fy + ey * (rc + u))
            hit = np.isnan(tail) & (g >= zf + hk + 0.10 * u - 0.05)
            tail[hit] = u
        tied = ~np.isnan(tail)
        if tied.any() and not tied.all():                     # ragged ends: carry the nearest tied value a little way
            idx = np.arange(len(k))
            near = np.interp(idx, idx[tied], tail[tied])
            gap = np.abs(idx - idx[tied][np.argmin(np.abs(idx[:, None] - idx[tied][None, :]), axis=1)])
            tail = np.where(tied | (gap <= 3), near, np.nan)
            tied = ~np.isnan(tail)
        if tied.sum() > 4:                                    # no saw-tooth edge up the hill
            tail[tied] = gaussian_filter1d(tail[tied], 2.0, mode="nearest")
        ut = np.where(tied, np.maximum(tail, 0.6), 1.2 + 1.5 * hk)       # crest to tail, metres
        um = np.where(tied, ut * 0.5, 1.2)                               # crest to shoulder
        if merged and (~tied).any() and tied.any():           # no step in the back edge where the tie-in comes and goes
            ut, um = gaussian_filter1d(ut, 2.0, mode="nearest"), gaussian_filter1d(um, 2.0, mode="nearest")
        tex_, tey_ = self.te[k], self.tn[k]

        def over(x, y, lift):
            """The ground under a row and 1 m round it (along and across), plus lift. The drawn verge is triangles
            between rows 5 m apart, so on a twisting slope it stands up to a few decimetres above the height at
            a point; a bank row set 3-5 cm above that point let the verge cut through the face in a saw-tooth
            (12 Dec renders at 44.6 km: dark wedges every 5 m, read as the bank's own facets)."""
            g = surface(x, y)
            for ax_, ay_ in ((tex_, tey_), (-tex_, -tey_), (ex, ey), (-ex, -ey)):
                g = np.maximum(g, surface(x + ax_, y + ay_))
            return g + lift

        lift_ = 0.12 if merged else 0.05
        if end_f is not None:
            # T-013 round 2 end_taper (pipeline/banks_r2.py): the lift and the ground-hugging excess fade at a strip's
            # ends with the height, so the end lies on the verge instead of standing up as a sheer 0.2-0.4 m wedge
            end_f = np.asarray(end_f, float)
            lift_ = lift_ * end_f

            def zmax(a_, b_):
                return banks_r2.hug(a_, b_, end_f)
        else:
            zmax = np.maximum
        fs_ = banks_r2.part(self.c, "face_shape") if merged else None
        cx, cy = fx + ex * rc, fy + ey * rc
        mx, my = cx + ex * um, cy + ey * um
        tx, ty = cx + ex * ut, cy + ey * ut
        if fs_ is not None:
            # T-013 round 2 face_shape: a broken top edge, the crest row wandering in height and in plan
            rr_fs = rng_for(("banks_r2_crest", int(s_[0]), int(sg)))
            dz_c, do_c = banks_r2.crest_wander(s_, rr_fs, fs_)
            cx, cy = cx + ex * rc * do_c, cy + ey * rc * do_c
            hk_c = hk * (1.0 + dz_c)
        else:
            hk_c = hk
        zc = zmax(zf + hk_c, over(cx, cy, lift_) if merged else surface(cx, cy) + 0.05)
        zm = zmax(np.where(tied, zf + hk + 0.10 * um, zf + hk), over(mx, my, lift_) if merged else surface(mx, my) + 0.05)
        zt = surface(tx, ty) - np.where(tied, 0.05, 0.25)
        # rows across the face: foot, toe (hollow), brow (rounded), crest. Rock at the foot: the toe row stands
        # higher and nearer, so the lowest band is a steeper rock face (SEEN: grey rock under heather at 53.64 km,
        # mesh-covered rock at 45.0 km; ESTIMATED: the share and its shape)
        fr_ = np.where(rock_a, 0.48 + 0.12 * np.sin(2 * np.pi * s_ / 9.0 + ph[1]), 0.12)
        co_ = cuttings.settings(self.c)
        if co_ is not None and rock_a.any():
            # T-013 cutting_outcrops: rock in outcrops with a broken top, the heather and grass down to the verge
            # between them (Kate's Cottage, 2023 onboard 1105.8-1107.4 s), not one sheer band (pipeline/cuttings.py)
            fr_, rock_a = cuttings.outcrops(co_, s_, sg, rock_a)
            self.stats["cutting_outcrop_stations"] = self.stats.get("cutting_outcrop_stations", 0) + int(rock_a.sum())
        ur_ = np.where(rock_a, fr_ * 0.55, 0.24)
        ax, ay = fx + ex * rc * ur_, fy + ey * rc * ur_
        za = zmax(zf + (zc - zf) * fr_, over(ax, ay, lift_))
        bx, by = fx + ex * rc * 0.80, fy + ey * rc * 0.80
        zb = zmax(zf + (zc - zf) * 0.88, over(bx, by, lift_))
        zc = np.maximum(zc, zb + 0.02)
        tl_ = self._toe_light()
        k_line = float((tl_ or {}).get("toe_line", 0.0))
        if k_line > 0 and float(np.median(zf)) > float(self.c.get("moor_bank_above_m", 230.0)) and self.c.get("moor_look", True):
            # mountain_toe: the toe row is lifted clear of the verge (over(): the ground 1 m round + lift), which made the
            # band from the buried foot to the toe the steepest of the face (54-56 degrees against 38-39 above it at
            # 44,150-44,900 L): a band turned from the sun at the foot of every cut bank, the opposite of the hollow toe
            # drawn. Set the toe back to where the foot-to-brow line reaches its height, x toe_line (> 1: a little further,
            # so the toe is a little gentler than the face above it, a hollow). Rock feet keep theirs. ESTIMATED: toe_line.
            dz0 = za - (zf - 0.2)
            xb = rc * 0.80
            x_t = np.clip(xb * dz0 / np.maximum(zb - (zf - 0.2), 1e-3) * k_line, rc * 0.24, np.maximum(xb - 0.15, rc * 0.24))
            x_t = np.where(rock_a, rc * ur_, x_t)
            ur_ = x_t / np.maximum(rc, 1e-6)
            ax, ay = fx + ex * x_t, fy + ey * x_t
            za = np.where(rock_a, za, zmax(za, over(ax, ay, lift_)))
        if fs_ is not None and float(np.median(zf)) > float(self.c.get("moor_bank_above_m", 230.0)) and self.c.get("moor_look", True):
            # T-013 round 2 face_shape: the face's toe and brow rows swell in and out along the face's normal (no new
            # vertex: a face that undulates, smooth shared normals, no edge near the eye; pipeline/banks_r2.py)
            sw_t, sw_b = banks_r2.face_swell(s_, rng_for(("banks_r2_swell", int(s_[0]), int(sg))), fs_)
            if end_f is not None:
                sw_t, sw_b = sw_t * end_f, sw_b * end_f
            for_ = np.hypot(zc - zf, rc)                                   # the face's normal: out of the face, up
            nh_, nz_ = (zc - zf) / np.maximum(for_, 1e-6), rc / np.maximum(for_, 1e-6)
            ax, ay, za = ax - ex * nh_ * sw_t, ay - ey * nh_ * sw_t, za + nz_ * sw_t
            bx, by, zb = bx - ex * nh_ * sw_b, by - ey * nh_ * sw_b, zb + nz_ * sw_b
        if end_f is not None:
            # T-013 round 2 end_taper: over the last third of the run-out every row comes down onto its own ground (the
            # moor falls away behind the Bungalow's bank: a top level with the foot stood 0.1-0.3 m over it, a sliver)
            g_ = np.clip(end_f * 3.0, 0.0, 1.0)
            za = surface(ax, ay) + (za - surface(ax, ay)) * g_
            zb = surface(bx, by) + (zb - surface(bx, by)) * g_
            zc = surface(cx, cy) + (zc - surface(cx, cy)) * g_
            zm = surface(mx, my) + (zm - surface(mx, my)) * g_
        mid_k = len(k) // 2
        moor = float(np.median(zf)) > float(self.c.get("moor_bank_above_m", 230.0)) and self.c.get("moor_look", True)
        self.stats["cut_slope_moor_m"] = self.stats.get("cut_slope_moor_m", 0) + (int(s_[-1] - s_[0]) if moor else 0)
        face = lay.mesh("Walls", "moor_bank" if moor else "bank", fx[mid_k], fy[mid_k])
        top = lay.mesh("Spectators", "moor_bank" if moor else "grass_verge", fx[mid_k], fy[mid_k])
        rk = lay.mesh("Walls", "rock", fx[mid_k], fy[mid_k]) if rock_a.any() else None
        rows_ = [(fx, fy, zf - 0.2), (ax, ay, za), (bx, by, zb), (cx, cy, zc), (mx, my, zm), (tx, ty, zt)]
        # UVs in metres, continuous over the whole strip: u along the road, v up and over the bank (per-face
        # projection turned the grain at every quad, which showed each one as its own facet)
        su = s_ - np.floor(s_[0] / UV_PERIOD_M) * UV_PERIOD_M      # small numbers; every tile divides the period
        vv = [np.zeros(len(k))]
        for (x0, y0, z0_), (x1, y1, z1_) in zip(rows_[:-1], rows_[1:]):
            vv.append(vv[-1] + np.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2 + (z1_ - z0_) ** 2))
        # bare earth on the face where data/moor_scars.csv puts it (scenery.mountain_scars): the toe-to-brow band is cut
        # in three across (grass, earth, grass) at the scar's lower and upper edges, in its own material
        sc_lo, sc_hi, sc_kind = self._scar_profile(s_, sg) if moor else (None, None, None)
        pf_ = wall_faults.part(self.c, "peat_foot", wall_faults.PEAT_DEFAULTS) if sc_lo is not None else None
        if pf_ is not None and (~np.isnan(sc_lo)).any():
            # T-140 peat_foot: a foot-band scar (the peaty drain at the toe) at most max_m up the face, not a share of it
            # (44,170-44,342 L stood 0.5 m up a 2-3 m face for 170 m: the black rectangle at 44,301)
            hi0_ = sc_hi
            sc_hi = wall_faults.cap_foot_scars(sc_lo, sc_hi, sc_kind, (self._scar_cfg().get("kinds") or {}).keys(), za, zb, pf_,
                                               z_foot=zf - 0.2)
            self.stats["wall_faults_t140_peat_foot_m"] = self.stats.get("wall_faults_t140_peat_foot_m", 0) + \
                int(np.sum(np.nan_to_num(hi0_ - sc_hi) > 1e-6) * 2)
        scar_m, sc_tints = None, None
        if sc_lo is not None and (~np.isnan(sc_lo)).any():
            c_ = self._scar_cfg()
            scar_m = lay.mesh("Walls", str(c_.get("material", "moor_earth")), fx[mid_k], fy[mid_k])
            sc_tints = [np.asarray(v_, float) for v_ in (c_.get("kinds") or {}).values()]
            if pf_ is not None:
                sc_tints = wall_faults.foot_tint(sc_tints, (c_.get("kinds") or {}).keys(), pf_)
            sc_ph = rng_for(("moor_scar_tone", int(s_[0]), int(sg))).uniform(0, 2 * np.pi, 2)
            sc_var = float(c_.get("tone_var", 0.08))
            sc_sub = max(1, int(c_.get("sub", 4)))
            sc_fine = float(c_.get("fine", 0.25))
            self.stats["moor_scar_m"] = self.stats.get("moor_scar_m", 0.0) + float(
                np.sum(np.diff(s_)[(~np.isnan(sc_lo[:-1])) & (~np.isnan(sc_lo[1:]))]))

        def sc_tint(idx_, at_):
            t_ = sc_tints[max(int(sc_kind[idx_]), 0)]
            w_ = 1.0 + sc_var * np.sin(2 * np.pi * s_[idx_] / 6.3 + sc_ph[0] + 3.0 * at_) * np.cos(2 * np.pi * s_[idx_] / 17.0 + sc_ph[1])
            return tuple(np.clip(t_ * w_, 0.0, 1.0))

        for i in range(len(k) - 1):
            j = i + 1
            nn = np.array([-ex[i], -ey[i], 0.8])
            scar_ij = scar_m is not None and not np.isnan(sc_lo[i]) and not np.isnan(sc_lo[j])
            for b_ in range(5):
                (x0, y0, z0_), (x1, y1, z1_) = rows_[b_], rows_[b_ + 1]
                m_ = rk if b_ == 0 and rock_a[i] and rock_a[j] else face if b_ < 3 else top
                if scar_ij and b_ == 0 and m_ is face and sc_lo[i] <= 0.0 and sc_lo[j] <= 0.0:
                    m_ = scar_m                                  # a scar down to the toe: the foot band too
                    fi_, fj_ = wall_faults.foot_band_split(z0_[i], z0_[j], z1_[i], z1_[j], int(sc_kind[i]),
                                                           (self._scar_cfg().get("kinds") or {}).keys(), pf_)
                    if fi_ < 1.0 or fj_ < 1.0:
                        # T-140 peat_foot: the peat only max_m up the drain's side, the turf face above it
                        def fat(r_, f_):
                            return P(x0[r_] + (x1[r_] - x0[r_]) * f_, y0[r_] + (y1[r_] - y0[r_]) * f_, z0_[r_] + (z1_[r_] - z0_[r_]) * f_)

                        def fv(r_, f_):
                            return (su[r_], vv[0][r_] + (vv[1][r_] - vv[0][r_]) * f_)
                        scar_m.face([fat(i, 0.0), fat(j, 0.0), fat(j, fj_), fat(i, fi_)], nn,
                                    uv=[fv(i, 0.0), fv(j, 0.0), fv(j, fj_), fv(i, fi_)],
                                    tint=[sc_tint(i, 0.0), sc_tint(j, 0.0), sc_tint(j, 0.0), sc_tint(i, 0.0)])
                        face.face([fat(i, fi_), fat(j, fj_), fat(j, 1.0), fat(i, 1.0)], nn,
                                  uv=[fv(i, fi_), fv(j, fj_), fv(j, 1.0), fv(i, 1.0)])
                        continue
                    m_.face([P(x0[i], y0[i], z0_[i]), P(x0[j], y0[j], z0_[j]), P(x1[j], y1[j], z1_[j]), P(x1[i], y1[i], z1_[i])],
                            nn, uv=[(su[i], vv[0][i]), (su[j], vv[0][j]), (su[j], vv[1][j]), (su[i], vv[1][i])],
                            tint=[sc_tint(i, 0.0), sc_tint(j, 0.0), sc_tint(j, 0.0), sc_tint(i, 0.0)])
                    continue
                if scar_ij and b_ == 1:
                    # the segment cut along into sc_sub pieces (0.5 m at 2 m stations), so the scar's edges break at
                    # turf scale; corners interpolated on the straight toe and brow edges (no crack with the bands
                    # beside), the ends at the stations' own values (shared with the next segment)
                    ws = np.linspace(0.0, 1.0, sc_sub + 1)
                    ss_ = s_[i] + (s_[j] - s_[i]) * ws
                    lo_w = sc_lo[i] + (sc_lo[j] - sc_lo[i]) * ws
                    hi_w = sc_hi[i] + (sc_hi[j] - sc_hi[i]) * ws
                    hw_ = 0.5 * (hi_w - lo_w)
                    fine = sc_fine * hw_ * np.r_[0.0, np.ones(sc_sub - 1), 0.0]
                    jit = rng_for(("moor_scar_fine", int(round(s_[i] * 10)), int(sg))).uniform(-1.0, 1.0, (2, sc_sub + 1))
                    lo_w = np.where(lo_w > 0.0, np.clip(lo_w + fine * jit[0], 0.02, 0.97), 0.0)
                    hi_w = np.maximum(np.clip(hi_w + fine * jit[1], 0.02, 0.97), lo_w)
                    if pf_ is not None:                  # T-140 peat_foot: a scar capped to nothing leaves no sliver
                        hi_w = np.where(sc_hi[i] + (sc_hi[j] - sc_hi[i]) * ws <= 1e-6, lo_w, hi_w)

                    def at(f_, w_):
                        xa, ya, za_ = x0[i] + (x0[j] - x0[i]) * w_, y0[i] + (y0[j] - y0[i]) * w_, z0_[i] + (z0_[j] - z0_[i]) * w_
                        xb, yb, zb_ = x1[i] + (x1[j] - x1[i]) * w_, y1[i] + (y1[j] - y1[i]) * w_, z1_[i] + (z1_[j] - z1_[i]) * w_
                        return P(xa + (xb - xa) * f_, ya + (yb - ya) * f_, za_ + (zb_ - za_) * f_)

                    def vat(f_, w_):
                        va, vb = vv[1][i] + (vv[1][j] - vv[1][i]) * w_, vv[2][i] + (vv[2][j] - vv[2][i]) * w_
                        return (su[i] + (su[j] - su[i]) * w_, va + (vb - va) * f_)
                    for q in range(sc_sub):
                        wa, wb = ws[q], ws[q + 1]
                        la, lb, ha, hb = lo_w[q], lo_w[q + 1], hi_w[q], hi_w[q + 1]
                        ta, tb = (i if wa < 0.5 else j), (i if wb < 0.5 else j)
                        if la > 0.0 or lb > 0.0:
                            face.face([at(0.0, wa), at(0.0, wb), at(lb, wb), at(la, wa)], nn,
                                      uv=[vat(0.0, wa), vat(0.0, wb), vat(lb, wb), vat(la, wa)])
                        if ha > la or hb > lb:
                            scar_m.face([at(la, wa), at(lb, wb), at(hb, wb), at(ha, wa)], nn,
                                        uv=[vat(la, wa), vat(lb, wb), vat(hb, wb), vat(ha, wa)],
                                        tint=[sc_tint(ta, la), sc_tint(tb, lb), sc_tint(tb, hb), sc_tint(ta, ha)])
                        face.face([at(ha, wa), at(hb, wb), at(1.0, wb), at(1.0, wa)], nn,
                                  uv=[vat(ha, wa), vat(hb, wb), vat(1.0, wb), vat(1.0, wa)])
                    continue
                m_.face([P(x0[i], y0[i], z0_[i]), P(x0[j], y0[j], z0_[j]), P(x1[j], y1[j], z1_[j]), P(x1[i], y1[i], z1_[i])],
                        nn if b_ < 3 else up_vec(),
                        uv=[(su[i], vv[b_][i]), (su[j], vv[b_][j]), (su[j], vv[b_ + 1][j]), (su[i], vv[b_ + 1][i])] if moor else None)
        for i, sgn in ((0, -1.0), (len(k) - 1, 1.0)) if (not merged or end_f is not None) else ():   # closed ends
            # (T-013 round 2 end_taper: a merged strip's run-out end closed too, the thin sliver left at the verge)
            tt = np.array([self.te[k[i]], self.tn[k[i]], 0.0]) * sgn
            top.face([P(fx[i], fy[i], zf[i] - 0.2), P(cx[i], cy[i], zc[i]), P(mx[i], my[i], zm[i]), P(tx[i], ty[i], zt[i])], tt)
        if fs_ is not None and moor:
            self._bank_lumps(lay, top, P, rows_, vv, su, s_, sg, ex, ey, fs_)
        ob_ = banks_r2.part(self.c, "outcrop_blocks") if merged else None
        kr_ = banks_r3.part(self.c, "kate_rocks") if ob_ is not None else None
        if kr_ is not None:                                   # T-124 kate_rocks: few small round rocks (banks_r3.py)
            ob_ = banks_r3.rocks(ob_, kr_)
        if ob_ is not None and rk is not None:
            self._outcrop_blocks(lay, P, rows_, vv, su, s_, sg, ex, ey, rock_a, ob_)
        crest = np.c_[cx, cy]
        self.__dict__.setdefault("edge_log", []).append((crest, float(np.mean(h)), 1.0, "bank", "Walls", 0.0))
        self.__dict__.setdefault("_slope_feet", []).append(np.c_[fx, fy])        # item 4: the toe, not the crest
        if moor:
            self.__dict__.setdefault("_slope_feet_moor", set()).add(id(self._slope_feet[-1]))
        self._slope_crests = self.__dict__.get("_slope_crests", 0) + 1
        self.__dict__.setdefault("_slope_crest_ids", set()).add(id(self.edge_log[-1][0]))
        length = float(np.linalg.norm(np.diff(crest, axis=0), axis=1).sum())
        self.stats["cut_slope_m"] = self.stats.get("cut_slope_m", 0) + int(length)
        self.stats["cut_slope_tied_m"] = self.stats.get("cut_slope_tied_m", 0) + int(length * tied.mean())
        # heather, bracken and gorse on the slope, in patches (films: patches, not a row). What grows there is read
        # from the film row's notes at each clump: gorse where the film names it (41.3-42.1 km left: "bank topped
        # with gorse", bushes 1 m and more), bracken or fern (42.6-42.8 km), heather; else the moor mix. SEEN: the
        # plant named in the notes. ESTIMATED: every clump's place and size.
        rr = rng_for(("cut_slope_veg", int(s_[0]), int(sg)))
        sh = lay.mesh("Shrubs", "veg_shrubs", fx[len(k) // 2], fy[len(k) // 2])
        cells = film_edge_cells(getattr(self, "work", self.root) / "data/roadside_survey.csv")
        sd_ = "L" if sg > 0 else "R"
        looks = ["heather", "bracken", "gorse", "gorse_flower"]
        at = rr.uniform(0, 8)
        sa = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(crest, axis=0), axis=1))]
        v2_ = ((self.c.get("moor_cover") or {}).get("v2") or {})
        if moor and v2_.get("enabled") and float(v2_.get("slope_per_m2", 0)) > 0:
            bare_ = None
            if scar_m is not None:              # no plants standing in a scar: its band as shares of rc (toe ur_, brow 0.80)
                bare_ = (ur_ + (0.80 - ur_) * np.where(sc_lo > 0, sc_lo, -1.0), ur_ + (0.80 - ur_) * sc_hi)
            if not self._no_mountain_shrubs():                 # T-076: no growth on the moor's cut slopes either
                self._slope_growth(lay, P, rr, k, sg, s_, fx, fy, zf, ex, ey, rc, zc, sa, cells, sd_, float(v2_["slope_per_m2"]),
                                   bare=bare_)
            at = sa[-1] + 1.0                                    # the moor bank's own growth replaces the lowland clumps
        while at < sa[-1]:
            i = int(np.searchsorted(sa, at).clip(0, len(k) - 1))
            note = (cells.get((sd_, int(s_[i] // 10))) or ("", "", ""))[2].lower()
            tall = "gorse" in note
            if tall:
                pr = [0.15, 0.15, 0.40, 0.30]
            elif "bracken" in note or "fern" in note:
                pr = [0.15, 0.65, 0.15, 0.05]
            elif "heather" in note:
                pr = [0.65, 0.20, 0.10, 0.05]
            else:
                pr = [0.45, 0.35, 0.15, 0.05]
            look = str(rr.choice(looks, p=pr))
            gorse = look.startswith("gorse")
            f_ = rr.uniform(0.75, 1.25) if gorse and tall else rr.uniform(0.3, 1.0)   # up the face; gorse on the crest
            x_, y_ = fx[i] + ex[i] * rc[i] * f_, fy[i] + ey[i] * rc[i] * f_
            z_ = float(zf[i] + (zc[i] - zf[i]) * min(f_, 1.0))
            if gorse and tall:
                shrub_cards(sh, P, rr, look, x_, y_, z_, rr.uniform(0.7, 1.3), rr.uniform(0.7, 1.3))
            else:
                shrub_cards(sh, P, rr, look, x_, y_, z_, rr.uniform(0.3, 0.7), rr.uniform(0.4, 0.9))
            at += rr.uniform(4, 11) if tall else rr.uniform(6, 16)
        if self.c.get("film_verdure", True) and not (moor and v2_.get("enabled") and float(v2_.get("slope_per_m2", 0)) > 0):
            # rough moor grass and rushes in tussocks over the slope, one every 2-5 m (2023 film 54,800 m: no Mountain bank
            # is mown turf; the clumps above stood 6-16 m apart on a plain face). Two cards each. ESTIMATED places, sizes.
            at = rr.uniform(0, 4)
            while at < sa[-1]:
                i = int(np.searchsorted(sa, at).clip(0, len(k) - 1))
                f_ = rr.uniform(0.05, 1.1)
                x_, y_ = fx[i] + ex[i] * rc[i] * f_, fy[i] + ey[i] * rc[i] * f_
                z_ = float(zf[i] + (zc[i] - zf[i]) * min(f_, 1.0))
                shrub_cards(sh, P, rr, "grass", x_, y_, z_, rr.uniform(0.35, 0.7), rr.uniform(0.5, 0.9), cards=2,
                            tint=(1.0, 0.92, 0.70) if moor else None)       # moor grass is straw-pale in June, not lawn green
                self.stats["cut_slope_tussocks"] = self.stats.get("cut_slope_tussocks", 0) + 1
                at += rr.uniform(2, 5)
        if end_f is not None:
            # T-013 round 2 end_taper: no fence on a bank end's run-out. There the low bank ties into the hill a few metres
            # from the road, and the fence drawn on that tie line stood on the verge in front of the bank, its first pair
            # of posts tall and its wires running on past them (render 49,680 L, first try); the one-fence pass then
            # dropped the mapped fence behind for it. Only where the bank is at full height (end_f >= 0.9) is a fence
            # drawn on it; beyond, the mapped fence carries on at ground level on its own line, as in lap 0.40.19
            # (SEEN 2023 onboard 1,027-1,030 s: the posts stand far back up the slope, none at the bank's low end)
            fr3_ = banks_r3.part(self.c, "fence_runout")
            if fr3_ is None:
                fence_a = fence_a & (end_f >= 0.9)
        else:
            fr3_ = None
        for fr_run in _runs(fence_a):                         # posts and wire: where the bank meets the hill (films:
            if len(fr_run) < 2:                               # several metres back up the slope), else on a free bank's top
                continue
            if fr3_ is not None and (end_f[fr_run] < 0.9).any():
                self._fence_runout(lay, fr_run, end_f, tied, o_foot, rc, ut, um, h, base, self.pe[k], self.pn[k], ex, ey,
                                   surface, P, fr3_, k=k, sg=sg)
                continue
            td = tied[fr_run]
            if td.sum() >= 2:
                df, b_ = np.c_[tx, ty][fr_run][td], 0.0
            else:
                df, b_ = np.c_[mx, my][fr_run], float(np.mean(h[fr_run])) + float(base)
            if len(df) >= 2:
                self._wall(lay, df, 1.1, 0.06, "fence_wire", surface, P, base=b_)
                self.stats["survey_fence_on_top_m"] = self.stats.get("survey_fence_on_top_m", 0) + \
                    int(np.linalg.norm(np.diff(df, axis=0), axis=1).sum())

    def _neighbour_fences(self, sg, surface):
        """T-124 fence_runout: per station index, the distances from the centre line (m) of the wire fences already known
        on side sg (the map's, held for the one-fence pass, and the film's drawn so far), as a dict."""
        key_ = "_r3_nb_%d" % int(sg)
        if key_ in self.__dict__:
            return self.__dict__[key_]
        out = {}
        src = [d for d, _h, _w in self.__dict__.get("_fence_jobs", [])] + list(self.__dict__.get("_fence_rec") or [])
        for d in src:
            d = np.asarray(d, float)[:, :2]
            if len(d) < 1:
                continue
            i_, o_, _ = surface.station_offset(d[:, 0], d[:, 1])
            for a_, b_ in zip(i_, o_):
                if b_ * sg > 0:
                    out.setdefault(int(a_), []).append(abs(float(b_)))
        self.__dict__[key_] = out
        return out

    def _fence_runout(self, lay, fr_run, end_f, tied, o_foot, rc, ut, um, h, base, pe, pn, ex, ey, surface, P, p3, k=None,
                      sg=1.0):
        """T-124 fence_runout (pipeline/banks_r3.py): a cut bank's wire fence carried over the bank's run-out, on the
        ground behind the low bank, from the set-back it had where the bank stood full to the line of the fence that
        carries on beyond the bank's end (when one stands within reach_m along the road and band_m sideways), so the two
        meet. SEEN 2023 onboard 1,028 s and 1,051 s: one fence runs on across the bank's end. ESTIMATED: clear_m, reach_m."""
        o_foot = np.broadcast_to(np.asarray(o_foot, float), np.shape(rc))
        full = np.asarray(end_f, float)[fr_run] >= 0.9
        td = tied[fr_run]
        o_tail = (o_foot + rc + ut)[fr_run]
        drawn_m = 0.0
        nb_ = [None, None]
        if k is not None and full.any():
            nbs = self._neighbour_fences(sg, surface)
            step_ = float(np.median(np.diff(self.st)))
            m_ = max(1, int(round(float(p3.get("reach_m", 12.0)) / step_)))
            for e_, (ki, dirn) in enumerate(((int(k[fr_run[0]]), -1), (int(k[fr_run[-1]]), 1))):
                ref_ = float(o_tail[full][0] if e_ == 0 else o_tail[full][-1])
                for q_ in range(1, m_ + 1):
                    v_ = [x_ for x_ in nbs.get(ki + dirn * q_, []) if abs(x_ - ref_) <= float(p3.get("band_m", 15.0))]
                    if v_:
                        nb_[e_] = float(np.median(v_))
                        break
        if (td & full).sum() >= 2 or not full.any():
            # the fence stands on the tie line (on the ground) where the bank is full: one line on the ground throughout
            o_l = banks_r3.fence_offsets(full & td, o_tail, o_tail, float(p3["clear_m"]))
            o_l = banks_r3.toward_neighbours(o_l, full & td, np.asarray(end_f, float)[fr_run], o_tail, nb_,
                                             float(p3["clear_m"]))
            df = np.c_[pe[fr_run] + ex[fr_run] * o_l, pn[fr_run] + ey[fr_run] * o_l]
            self._wall(lay, df, 1.1, 0.06, "fence_wire", surface, P, base=0.0)
            drawn_m += float(np.linalg.norm(np.diff(df, axis=0), axis=1).sum())
        else:
            # a free bank: its top keeps the fence where it is full; over the run-out the fence is on the ground behind
            o_top = (o_foot + rc + um)[fr_run]
            for sub in _runs(full):
                if len(sub) >= 2:
                    df = np.c_[pe[fr_run][sub] + ex[fr_run][sub] * o_top[sub], pn[fr_run][sub] + ey[fr_run][sub] * o_top[sub]]
                    self._wall(lay, df, 1.1, 0.06, "fence_wire", surface, P, base=float(np.mean(h[fr_run][sub])) + float(base))
            o_l = banks_r3.fence_offsets(full, o_top, o_tail, float(p3["clear_m"]))
            o_l = banks_r3.toward_neighbours(o_l, full, np.asarray(end_f, float)[fr_run], o_tail, nb_, float(p3["clear_m"]))
            for sub in _runs(~full):
                sub = np.unique(np.clip(np.r_[sub[0] - 1, sub, sub[-1] + 1], 0, len(fr_run) - 1))
                df = np.c_[pe[fr_run][sub] + ex[fr_run][sub] * o_l[sub], pn[fr_run][sub] + ey[fr_run][sub] * o_l[sub]]
                if len(df) >= 2:
                    self._wall(lay, df, 1.1, 0.06, "fence_wire", surface, P, base=0.0)
                    drawn_m += float(np.linalg.norm(np.diff(df, axis=0), axis=1).sum())
        self.stats["banks_r3_runout_fence_m"] = self.stats.get("banks_r3_runout_fence_m", 0) + int(round(drawn_m))

    @staticmethod
    def _row_point(rows_, vv, i, w, q):
        """A point on a strip drawn as rows across (rows_: (x, y, z) arrays per row; vv: metres across per row), at
        station i + w (0-1 to the next) and q metres across from the foot. Returns the point, the unit vector up the
        surface there (across) and the row band's index."""
        j = min(i + 1, len(vv[0]) - 1)
        V = np.array([vv[b][i] * (1 - w) + vv[b][j] * w for b in range(len(vv))])
        b = int(np.clip(np.searchsorted(V, q) - 1, 0, len(V) - 2))
        f = float(np.clip((q - V[b]) / max(V[b + 1] - V[b], 1e-6), 0.0, 1.0))

        def at(r_):
            x_, y_, z_ = r_
            return np.array([x_[i] * (1 - w) + x_[j] * w, y_[i] * (1 - w) + y_[j] * w, z_[i] * (1 - w) + z_[j] * w])
        p0, p1 = at(rows_[b]), at(rows_[b + 1])
        u = p1 - p0
        return p0 + (p1 - p0) * f, u / max(np.linalg.norm(u), 1e-9), b

    def _bank_lumps(self, lay, top, P, rows_, vv, su, s_, sg, ex, ey, fs_):
        """T-013 round 2 face_shape (pipeline/banks_r2.py): low lumps (tussocks, bilberry) standing out of a Mountain
        cut slope's face and top, in the bank's own material and its non-solid top object. ESTIMATED: sizes, rates."""
        if len(s_) < 2:
            return
        rr = rng_for(("banks_r2_lumps", int(s_[0]), int(sg)))
        sa = s_ - s_[0]
        face_len = vv[3] - vv[0]                   # foot to crest
        top_len = vv[4] - vv[3]                    # crest to shoulder
        at, q = banks_r2.lump_sites(sa, face_len, top_len, rr, fs_)
        n_ = 0
        tris = 0
        for a_, q_ in zip(at, q):
            i = int(np.clip(np.searchsorted(sa, a_) - 1, 0, len(sa) - 2))
            w = float(np.clip((a_ - sa[i]) / max(sa[i + 1] - sa[i], 1e-6), 0.0, 1.0))
            fl = face_len[i] * (1 - w) + face_len[i + 1] * w
            tl = top_len[i] * (1 - w) + top_len[i + 1] * w
            qm = (vv[0][i] * (1 - w) + vv[0][i + 1] * w) + (q_ * fl if q_ < 1.0 else fl + (q_ - 1.0) * tl)
            c, u, _b = self._row_point(rows_, vv, i, w, qm)
            ii = int(np.clip(i, 0, len(ex) - 1))
            tv = np.array([-ey[ii], ex[ii], 0.0]) * float(sg)       # along the road (any sense: the lump is round)
            tv = tv - u * float(tv @ u)
            tv = tv / max(np.linalg.norm(tv), 1e-9)
            nv = np.cross(tv, u)
            if nv @ np.array([-ex[ii], -ey[ii], 0.6]) < 0:
                nv = -nv
            r_ = rr.uniform(*fs_["r_m"])                            # r_m: the radius (across = 2 r)
            r_ = min(r_, 0.35 * fl if q_ < 1.0 else 0.4 * tl)      # inside its face or top, never over the crest
            h_ = min(rr.uniform(*fs_["h_m"]), 2.0 * r_ / float(fs_["flat"]))   # low and wide: height under width / flat
            tris += banks_r2.lump(top, P, c, tv, u, nv, r_, h_, rr, sides=int(fs_["sides"]),
                                  uv0=(float(su[i] * (1 - w) + su[i + 1] * w), float(qm)))
            n_ += 1
        self.stats["banks_r2_lumps"] = self.stats.get("banks_r2_lumps", 0) + n_
        self.stats["banks_r2_lump_tris"] = self.stats.get("banks_r2_lump_tris", 0) + tris

    def _outcrop_blocks(self, lay, P, rows_, vv, su, s_, sg, ex, ey, rock_a, ob_):
        """T-013 round 2 outcrop_blocks (pipeline/banks_r2.py): angular rock blocks standing out of a rock cutting's
        outcrop band (foot to toe row), their tops above and below its line, in `rock`, in a non-solid Spectators object
        (a rock face is solid already; the blocks are its relief). SEEN: Kate's 2023 onboard 1,105.8-1,107.4 s.
        ESTIMATED: sizes and spacing."""
        if len(s_) < 2 or not np.asarray(rock_a).any():
            return
        rr = rng_for(("banks_r2_blocks", int(s_[0]), int(sg)))
        mid_ = len(s_) // 2
        mesh = lay.mesh("Spectators", str(ob_.get("material", "rock")), rows_[0][0][mid_], rows_[0][1][mid_])
        ang_ = bool(ob_.get("angular", True))
        sa = s_ - s_[0]
        lo_, hi_ = ob_["every_m"]
        at = rr.uniform(0, hi_)
        n_ = tris = 0
        while at < sa[-1]:
            i = int(np.clip(np.searchsorted(sa, at) - 1, 0, len(sa) - 2))
            if rock_a[i] or rock_a[i + 1]:          # the run's ends too: a block over the cut end of the band
                w = float(np.clip((at - sa[i]) / max(sa[i + 1] - sa[i], 1e-6), 0.0, 1.0))
                band = max(vv[1][i] - vv[0][i] if rock_a[i] else 0.0, vv[1][i + 1] - vv[0][i + 1] if rock_a[i + 1] else 0.0)
                if band > 0.25:
                    q = (vv[0][i] * (1 - w) + vv[0][i + 1] * w) + band * rr.uniform(*ob_["at"])
                    c, u, _b = self._row_point(rows_, vv, i, w, q)
                    tv = np.array([-ey[i], ex[i], 0.0]) * float(sg)
                    tv = tv - u * float(tv @ u)
                    tv = tv / max(np.linalg.norm(tv), 1e-9)
                    nv = np.cross(tv, u)
                    if nv @ np.array([-ex[i], -ey[i], 0.6]) < 0:
                        nv = -nv
                    r_ = 0.5 * rr.uniform(*ob_["w_m"])
                    tris += banks_r2.lump(mesh, P, c, tv, u, nv, r_, rr.uniform(*ob_["out_m"]), rr, sides=int(ob_["sides"]),
                                          angular=ang_, rise=rr.uniform(*ob_["top_rise"]) * band,
                                          uv0=(float(su[i] * (1 - w) + su[i + 1] * w), float(q)))
                    n_ += 1
            at += rr.uniform(lo_, hi_)
        self.stats["banks_r2_outcrop_blocks"] = self.stats.get("banks_r2_outcrop_blocks", 0) + n_
        self.stats["banks_r2_outcrop_tris"] = self.stats.get("banks_r2_outcrop_tris", 0) + tris

    def _junction_ends(self, lay, surface, P):
        """How the roadside boundary ends at each opening (Run 11: "missing junctions"; Run 12 stills: walls
        and hedges simply stop). Farm and private entrances (service, track) get a pair of gate piers,
        whitewashed or stone; public side roads get a short wall return splayed back along the side road
        each side of the bellmouth. Not on the Mountain (open moor, no boundaries at openings), in the pit
        strip, or where the boundary stands more than 4 m back. ESTIMATED sizes (Manx farm gateways: piers
        about 0.5 m square and 1.3 m high; returns 3 m)."""
        n_p = n_r = 0
        nst = len(self.st)
        jl_ = getattr(self, "junction_layouts", None)
        for cls, row, col, span in getattr(self, "_mouths", []):
            fl = self.flavour(row)
            if "Mountain" in str(fl.get("name", "")):
                continue
            if jl_ is not None and jl_.owns_point("mouth_end", self.pe[row], self.pn[row]):
                continue                                   # T-009: a junction layout's corners are drawn from its plan
            back = float(fl.get("edge_to_boundary_m", 1.0))
            if back > 4.0 or (col == getattr(self, "pit_side", 0) and self.pit_rows[row]):
                continue
            side = 1.0 if col == 0 else -1.0
            rr = rng_for(("mouth", row, col))
            # T-083 (scenery.piers_gates.piers_need_wall): the pier waits for the walls (piers_gates.resolve) and both
            # ends of a mouth share one look, not one drawn per pier (0.39.1 stood a white and a stone pier side by side)
            pw_ = pg_mod.part(self.c, "piers_need_wall")
            mouth_look = ("render_white" if rr.random() < 0.55 else "stone_manx") if pw_ else None
            # scenery.junction_fixes piers: false (T-010 slice 2, switch mouths_t010_2): a mouth whose films show the wall's
            # own end at the corner and no gate pier (19,991 L): no rule pier at either end. Entries off = as lap 0.40.10
            fxp_ = self._junction_fix(float(self.st[row]), "L" if col == 0 else "R") if cls in ("service", "track") else None
            if fxp_ is not None and fxp_.get("piers") is False:
                self.stats["junction_fixes_no_piers"] = self.stats.get("junction_fixes_no_piers", 0) + 1
                continue
            for end in (-1, 1):
                i = (row + end * (span + 1)) % nst
                if self.junc[i, col] or (col == getattr(self, "pit_side", 0) and self.pit_rows[i]):
                    continue
                o = side * (self.half[i] + max(back, 0.6) + 0.25)
                le = np.array([self.le[i], self.ln[i]])
                t = np.array([self.te[i], self.tn[i]])
                p0 = np.array([self.pe[i], self.pn[i]]) + le * o
                if cls in ("service", "track"):
                    if pw_:
                        pg_mod.want_pier(self, x=float(p0[0]), y=float(p0[1]), look=mouth_look, h=rr.uniform(1.1, 1.5),
                                         z0=-0.1, heading=math.atan2(t[1], t[0]), layer="Walls", cap=None,
                                         src="junction_end")
                        n_p += 1
                        continue
                    look = "render_white" if rr.random() < 0.55 else "stone_manx"
                    z = float(surface(p0[0], p0[1])[0])
                    lm_._abox(lay, "Walls", look, p0[0], p0[1], z - 0.1, P, 0.5, 0.5, rr.uniform(1.1, 1.5),
                              math.atan2(t[1], t[0]))
                    n_p += 1
                else:
                    # scenery.junction_return_drops (T-094, 19 Dec): no return where a film shows the edge running to
                    # the corner with no wall (each entry: from_m, to_m in build stations, side, switch). The Crosby's
                    # side road (2022 car film 501.5-502.7 s): the hedge to the near corner, the palisade from the far.
                    if any(fix_on(self.c, d_) and d_.get("side", "B") in ("B", "L" if col == 0 else "R")
                           and float(d_["from_m"]) <= float(self.st[i]) <= float(d_["to_m"])
                           for d_ in self.c.get("junction_return_drops") or []):
                        continue
                    # splayed return: from the mouth corner back along the side road, turning 45 degrees away
                    away = le * side                                  # away from the course
                    p1 = p0 + (away * 0.7 - t * end * 0.7) * 3.0 / math.sqrt(0.98)
                    d = np.array([p0, (p0 + p1) / 2, p1])
                    if self.on_side_road(d[:, 0], d[:, 1], margin=0.3).any():
                        continue
                    self._wall(lay, d, rr.uniform(0.9, 1.3), 0.45, "stone_wall", surface, P, kind="Walls")
                    n_r += 1
        self.stats["junction_piers"] = n_p
        self.stats["junction_returns"] = n_r

    def _log_row_skipped(self, r):
        """A row of data/roadside_reference.csv that config/course.yaml scenery.log_skip_rows stands down: the same
        feature and side, its log stations within the entry's from_m-to_m (review-v0.21.0 item 7: the road-car film's
        white railings at Ginger Hall, 32,470-32,520 L, stood at the kerb where the 2023 onboard shows the hedge and the
        Carole Nash boards on a low wall; the railings it saw are the survey's, 32,557-32,580 L). Entries with
        enabled: false, or an empty list, = as 0.21.0."""
        for e in self.c.get("log_skip_rows") or []:
            # T-081: an entry may name a `switch` (scenery key), as the survey fixes do (fix_on)
            if not fix_on(self.c, e) or e.get("feature") != r.get("feature") or e.get("side", r["side"]) != r["side"]:
                continue
            if float(e["from_m"]) <= float(r["station_from_m"]) and float(r["station_to_m"]) <= float(e["to_m"]):
                self.stats["log_rows_skipped"] = self.stats.get("log_rows_skipped", 0) + 1
                return True
        return False

    def _painted_kerb_runs(self, lay, k, col, side, surface, P):
        """A kerb_painted row's raised black-and-white blocks on rows k of one side (T-061, scenery.painted_kerb_on_pavement_kerb).
        Not across a junction mouth (the kerb drops there: the run is split either side of it). Where the corridor has
        its own raised kerb (a pavement), the blocks are that kerb: from the road's edge over its face and the first
        0.15 m of its top, their top 0.015 m above it, measured from the road's own edge. Elsewhere as before: centred
        0.1 m beyond the edge, their top 0.15 m above the ground there. (Before T-061 a row on a pavement stood its
        blocks on the pavement, 0.15 m proud of it, and ran on across mouths.)"""
        keep = k[~self.junc[k, col]] if hasattr(self, "junc") else k
        self.stats["painted_kerb_mouth_rows_skipped"] = self.stats.get("painted_kerb_mouth_rows_skipped", 0) + int(len(k) - len(keep))
        if len(keep) < 2:
            return
        kh = float(self.c["kerb_height_m"])
        for run in np.split(keep, np.flatnonzero(np.diff(keep) > 1) + 1):
            if len(run) < 2:
                continue
            pv = self.pav[run, col]
            o = self.half[run] + np.where(pv, 0.075, 0.1)
            d = np.c_[self.pe[run] + side * self.le[run] * o, self.pn[run] + side * self.ln[run] * o]
            oe = self.half[run] - 0.05                          # just inside the road's edge
            z_edge = surface(self.pe[run] + side * self.le[run] * oe, self.pn[run] + side * self.ln[run] * oe)
            zz = np.where(pv, z_edge, surface(d[:, 0], d[:, 1]))
            sf.painted_kerb(lay, d, zz, P, top=np.where(pv, kh + 0.015, 0.15))
            self.stats["painted_kerb_on_pavement_m"] = round(self.stats.get("painted_kerb_on_pavement_m", 0.0) + float(pv.sum()), 1)
            self.stats["painted_kerb_m"] = round(self.stats.get("painted_kerb_m", 0.0) + float(len(run)), 1)

    def _kerb_edge_t135(self, lay, surface, P):
        """T-135 (scenery.kerb_edge_paint_t135; Chris, 20 Dec 2026, 07:44: "if we're modelling a raised kerb, it's likely
        that it has black and white paint, rather than a broken painted line next to it"; docs/kerb-form.md "T-135").
        Per row and side, where the paint survey reads a broken white edge line and the build stands a raised kerb (the
        pavement's own kerb, scenery.pav, or a lone kerbstone, self.kerbstone): the kerb is painted black and white
        (pipeline/kerbstones.py skins it; 1 m blocks where no kerb-form row gives its own) and markings.py draws neither
        the dashes nor a flat band. Not where the dashes are real or the kerb is read plain:
        - a mapped mouth, drive or track (self.junc): the dashes cross it (diagram 1010);
        - a kerb-form row read none, dropped, flush or unread, or raised but plain (data/kerb_form_survey.csv, SEEN);
        - T-101's plain_kerb_m and keep_dashes_m (markings.yellow_side_dashes_are_kerb) and this switch's own
          keep_dashes_m (a frame shows a line on the tarmac away from the kerb).
        This switch's plain_kerb_m (frames show a plain kerb and no line): no dashes and no paint.
        Sets self.kerb_edge_t135 (the per-row reading, for markings.py's build/<section>/kerb_edge_paint.csv, written with
        the switch on or off) and self.kerb_t135 (the rows changed; None while the switch is off: lap 0.40.22's paint)."""
        import kerbstones
        self.kerb_t135 = None
        self.kerb_t135_plain = None
        self.kerb_edge_t135 = None
        self.kerb_t143 = None
        kc = self.c.get("kerb_edge_paint_t135") or {}
        kc = kc if isinstance(kc, dict) else {"enabled": bool(kc)}
        mcfg = getattr(self, "markings_cfg", None) or {}
        if getattr(self, "kerbstone", None) is None or not mcfg.get("enabled", True):
            return                                     # no raised kerbs or no road paint: nothing to read
        paint = Paint(self, lay, surface, P, mcfg)
        edge, yellow, _kerb, esrc = paint.side_arrays(paint.rows())
        n = len(self.st)
        fm = self.kerb_forms
        ysd = mcfg.get("yellow_side_dashes_are_kerb") or {}
        ysd = ysd if isinstance(ysd, dict) else {"enabled": bool(ysd)}

        def listed(items, col):
            m_ = np.zeros(n, bool)
            for a_, b_, s_, *_ in items or []:
                if s_ == "LR"[col]:
                    m_ |= (self.st >= float(a_) - 3.0) & (self.st <= float(b_) + 3.0)
            return m_
        why = np.full((n, 2), "", dtype=object)
        stands = np.full((n, 2), "none", dtype=object)
        mask = np.zeros((n, 2), bool)
        pit_side = getattr(self, "pit_side", 0)
        for col in (0, 1):
            brk = edge[:, col] == "broken"
            pav = self.pav[:, col] & ~self.junc[:, col]
            lone = self.kerbstone[:, col]
            stands[pav, col] = "pavement kerb"
            stands[lone & ~pav, col] = "lone kerbstone"
            f_ = fm.form[:, col]
            w = why[:, col]
            w[brk] = "ok"
            w[brk & ~pav & ~lone] = "no kerb built"
            # the mouths the build cuts (self.junc: every mapped road, lane, track and drive; the kerb drops there). Not
            # self.mouth: it also marks mapped footways along the kerb, which are no mouth
            w[brk & self.junc[:, col]] = "mouth, drive or track (dashes across it)"
            if col == pit_side:
                w[brk & self.pit_rows] = "pit strip"
            w[(w == "ok") & (f_ == kerbstones.NONE)] = "kerb form none (films: no paint)"
            w[(w == "ok") & (f_ == kerbstones.DROPPED)] = "kerb form dropped (drive or crossing)"
            w[(w == "ok") & (f_ == kerbstones.FLUSH)] = "kerb form flush paint"
            w[(w == "ok") & (f_ == kerbstones.UNREAD)] = "kerb form unread"
            w[(w == "ok") & (f_ == kerbstones.RAISED) & (fm.paint[:, col] == kerbstones.PLAIN)] = "kerb form raised, plain"
            if ysd.get("enabled", False):
                w[(w == "ok") & listed(ysd.get("plain_kerb_m"), col)] = "T-101 plain_kerb_m (SEEN plain)"
                w[(w == "ok") & listed(ysd.get("keep_dashes_m"), col)] = "T-101 keep_dashes_m (SEEN line)"
            w[(w == "ok") & listed(kc.get("keep_dashes_m"), col)] = "T-135 keep_dashes_m (SEEN line)"
            mask[:, col] = w == "ok"
        self.kerb_edge_t135 = {"why": why, "stands": stands, "yellow": yellow, "esrc": esrc, "rows": mask.copy(),
                               "enabled": bool(kc.get("enabled", False))}
        step = float(np.median(np.diff(self.st)))
        self.stats["kerb_edge_t135"] = {"candidate_m_" + "LR"[c_]: round(float(mask[:, c_].sum() * step), 1) for c_ in (0, 1)}
        if not kc.get("enabled", False):
            return
        self.kerb_t135 = mask
        # the new rows' blocks: those of the nearest painted raised kerb-form row on that side within inherit_m (the films'
        # own block lengths: Glen Helen's 1 m white and 2 m black runs between K028, K029 and K030), else black and white
        # at block_default_m (1 m). ESTIMATED
        reach = float(kc.get("inherit_m", 300.0))
        inherited = 0.0
        for col in (0, 1):
            new_ = np.flatnonzero(mask[:, col] & (fm.form[:, col] != kerbstones.RAISED))
            src = np.flatnonzero((fm.form[:, col] == kerbstones.RAISED) & (fm.paint[:, col] != kerbstones.PLAIN))
            fm.paint[new_, col] = kerbstones.BW
            if not len(new_) or not len(src):
                continue
            j = np.clip(np.searchsorted(self.st[src], self.st[new_]), 1, len(src) - 1) if len(src) > 1 else np.zeros(len(new_), int)
            if len(src) > 1:
                j = np.where(np.abs(self.st[src[j - 1]] - self.st[new_]) <= np.abs(self.st[src[j]] - self.st[new_]), j - 1, j)
            near = src[j]
            ok = np.abs(self.st[near] - self.st[new_]) <= reach
            for a_ in ("white", "dark", "paint"):
                getattr(fm, a_)[new_[ok], col] = getattr(fm, a_)[near[ok], col]
            inherited += float(ok.sum() * step)
        self.stats["kerb_edge_t135"]["blocks_inherited_m"] = round(inherited, 1)
        # plain_kerb_m: runs whose frames show the kerb plain and no line on the tarmac: no dashes and no paint (a raised
        # kerb-form row keeps its own survey reading)
        self.kerb_t135_plain = np.zeros((n, 2), bool)
        for col in (0, 1):
            pl_ = mask[:, col] & listed(kc.get("plain_kerb_m"), col) & (fm.form[:, col] != kerbstones.RAISED)
            fm.paint[pl_, col] = kerbstones.PLAIN
            self.kerb_t135_plain[:, col] = pl_
        self.stats["kerb_edge_t135"]["plain_m"] = round(float(self.kerb_t135_plain.sum() * step), 1)
        Scenery._kerb_fixes_t143(self, mask, fm, step)       # (unbound: the tests run it on a stub)

    def _kerb_fixes_t143(self, mask, fm, step):
        """T-143 (scenery.kerb_fixes_t143; docs/kerb-form.md "T-143"): the corrections the second reading of T-135
        (T-142) settles in the 2023 frames, by run [from_m, to_m, side, why(, inset_m)]:
        - plain_m: no dashes, no flat band, the kerb unpainted (also over a T-109 kerb-form row's paint);
        - line_m: a broken line on the tarmac (drawn whatever the survey read there) and the kerb unpainted;
        - painted_m: the kerb painted where a keep_dashes_m list kept the line or T-135's plain_kerb_m left it plain;
        - solid_m: a solid edge line on the tarmac; the kerb's paint as it is.
        Edits mask (self.kerb_t135, the rows T-135 paints) and fm.paint in place; sets self.kerb_t143 for markings.py
        (None while the switch is off: lap 0.40.24's paint)."""
        import kerbstones
        self.kerb_t143 = None
        kc = self.c.get("kerb_fixes_t143") or {}
        kc = kc if isinstance(kc, dict) else {"enabled": bool(kc)}
        if not kc.get("enabled", False):
            return
        n = len(self.st)
        out = {k_: np.zeros((n, 2), bool) for k_ in ("plain", "line", "painted", "solid")}
        inset = {k_: np.full((n, 2), np.nan) for k_ in ("line", "solid")}
        for key in ("plain", "line", "painted", "solid"):
            for it in kc.get(key + "_m") or []:
                a_, b_, s_ = float(it[0]), float(it[1]), str(it[2])
                on = (self.st >= a_) & (self.st < b_)
                for col in ([0] if s_ == "L" else [1] if s_ == "R" else [0, 1]):
                    out[key][on, col] = True
                    if key in inset and len(it) > 4:
                        inset[key][on, col] = float(it[4])
        stand = ((self.pav & ~self.junc) | self.kerbstone)
        pit_side = getattr(self, "pit_side", 0)
        stand[self.pit_rows, pit_side] = False
        plain, line, painted = out["plain"], out["line"], out["painted"]
        mask[plain | line] = False
        fm.paint[plain | line] = kerbstones.PLAIN
        add = painted & stand & (~mask | getattr(self, "kerb_t135_plain", np.zeros_like(mask)))
        mask[add] = True
        if getattr(self, "kerb_t135_plain", None) is not None:
            self.kerb_t135_plain[add] = False              # over T-135's own plain_kerb_m too
        fm.paint[add & (fm.paint == kerbstones.PLAIN)] = kerbstones.BW
        self.kerb_t143 = {**out, "inset_line": inset["line"], "inset_solid": inset["solid"]}
        m_ = lambda x: round(float(x.sum() * step), 1)      # noqa: E731
        self.stats["kerb_fixes_t143"] = {"plain_m": m_(plain), "line_m": m_(line), "painted_m": m_(add),
                                         "solid_m": m_(out["solid"])}

    def _log_items(self, lay, surface, P):
        """One-off roadside items from the film log and the 2008 circuit guide (data/roadside_reference.csv),
        modelled in pipeline/street_furniture.py: milestones and Mountain marker posts, traffic signals,
        bus shelters, the Mountain windsock, marshal huts and posts, phone and post boxes, lamp posts,
        telegraph poles, the McIntyre memorial, railings and painted kerbs. Placed by station and side
        (a single item at the middle of its stretch, intermittent ones spaced along it); sizes estimated."""
        path = getattr(self, "work", self.root) / "data/roadside_reference.csv"
        s_map = getattr(self, "s_map", None)
        if not self.c["use_roadside_log"] or not path.exists() or s_map is None:
            return
        to_new = getattr(self, "to_new", None)
        cnt = {}
        self._log_points = []
        for r in csv.DictReader(path.open()):
            ft = r["feature"]
            if ft not in sf.POINT and ft not in sf.LINEAR:
                continue
            if ft in self.c.get("log_skip_features", ()):
                continue                           # furniture audit: placed from the films instead (config/course.yaml)
            if self._log_row_skipped(r):
                continue                           # one log row the 2023 film contradicts (scenery.log_skip_rows)
            if not switch_on(self.c, r.get("switch")):
                continue                           # a row behind a scenery switch (15 Dec, 2022 road-car film pass)
            mmp_ = self.c.get("mountain_marker_posts") or {}
            if ft == "milestone" and r["continuity"] == "intermittent" and mmp_.get("enabled", False) and \
                    float(mmp_.get("from_m", 0)) <= float(r["station_from_m"]) <= float(mmp_.get("to_m", 0)):
                self.stats["log_marker_rows_skipped"] = self.stats.get("log_marker_rows_skipped", 0) + 1
                continue                           # T-084: the Mountain's marker posts come from the films' rows only
            race = r["race_only"] == "1"
            if race and not self.c["race_day"]:
                continue
            notes = r.get("notes") or ""
            if ft == "marshal_post" and "hut" in notes.lower():
                ft = "marshal_hut"
            a, b = float(r["station_from_m"]), float(r["station_to_m"])
            if to_new is not None:
                a, b = float(to_new(np.array([a]))[0]), float(to_new(np.array([b]))[0])
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            a, b = min(a, b), max(a, b)
            single = r["continuity"] == "single" or ft not in sf.LINEAR and r["continuity"] != "intermittent"
            if ft in sf.LINEAR:
                ats = None
            elif single:
                ats = [(a + b) / 2]
            else:
                ats = list(np.arange(a + 2.0, b, sf.EVERY_M.get(ft, 25.0))) or [(a + b) / 2]
            sides = {"L": (0,), "R": (1,), "C": (0,)}.get(r["side"], (0, 1))
            if r["side"] == "B" and single and ft not in ("traffic_signals", "railings", "kerb_painted"):
                sides = (0,)                       # one item; the log does not say which side
            h_row = float(r["height_m"]) if r["height_m"] else None
            for col in sides:
                side = 1.0 if col == 0 else -1.0
                out = float(r["offset_m"]) if r["offset_m"] else sf.OFFSET_M.get(ft, 1.0)
                if ft in sf.LINEAR:
                    on = (s_map >= a) & (s_map <= b)
                    if col == getattr(self, "pit_side", 0):
                        on &= ~self.pit_rows
                    k = np.flatnonzero(on)
                    if ft == "kerb_painted" and getattr(self, "kerb_forms", None) is not None:
                        # T-109: rows the kerb-form survey has read are drawn by pipeline/kerbstones.py; the log row
                        # keeps only what it has not (unread, or no survey row)
                        fk_ = self.kerb_forms.form[k, col]
                        self.stats["log_kerb_rows_to_t109"] = self.stats.get("log_kerb_rows_to_t109", 0) + int(
                            (~np.isin(fk_, (0, 5))).sum())
                        k = k[np.isin(fk_, (0, 5))]
                        t135_ = getattr(self, "kerb_t135", None)
                        if t135_ is not None:      # T-135: that kerb is skinned by pipeline/kerbstones.py already
                            k = k[~t135_[k, col]]
                        t143_ = getattr(self, "kerb_t143", None)
                        if t143_ is not None:      # T-143: SEEN plain (or a line on the tarmac): no painted kerb
                            k = k[~(t143_["plain"][k, col] | t143_["line"][k, col])]
                    if len(k) < 2:
                        continue
                    o = self.half[k] + (max(out, 0.15) if ft == "railings" else 0.1)
                    o = np.where(self.pav[k, col] & (ft == "railings"), np.maximum(o, self.half[k] + 0.4), o)
                    d = np.c_[self.pe[k] + side * self.le[k] * o, self.pn[k] + side * self.ln[k] * o]
                    zz = surface(d[:, 0], d[:, 1])
                    if ft == "railings":
                        sf.railings(lay, d, zz, P, h=h_row or 1.05,
                                    look="trim_black" if "black" in notes.lower() else
                                    "steel_white" if "white" in notes.lower() else "steel_grey")   # v14: galvanised by default
                    elif self.c.get("painted_kerb_on_pavement_kerb", True) is not False:
                        self._painted_kerb_runs(lay, k, col, side, surface, P)
                    else:
                        sf.painted_kerb(lay, d, zz, P)
                    cnt[ft] = cnt.get(ft, 0) + 1
                    continue
                for m in ats:
                    i = int(np.argmin(np.abs(s_map - m)))
                    if col == getattr(self, "pit_side", 0) and self.pit_rows[i]:
                        continue
                    if self.pav[i, col]:
                        out = max(out, 0.6)
                    o_ = side * (self.half[i] + out)
                    x, y = self.pe[i] + self.le[i] * o_, self.pn[i] + self.ln[i] * o_
                    # kinds that stand on a junction layout's tarmac at its own height (street_furniture.ON_PADS, T-103:
                    # the Bungalow's crossing signals on the forecourt and the kerbed island)
                    z = float((self._on_pads(surface) if ft in sf.ON_PADS else surface)(x, y)[0])
                    t = np.array([self.te[i], self.tn[i]])
                    f = -side * np.array([self.le[i], self.ln[i]])
                    if ft == "milestone" and not single:                # Mountain edge markers
                        sf.marker_post(lay, x, y, z, t, f, P)
                    elif ft == "marshal_hut":
                        hk = sf.hut_kind(notes, race)
                        sf.marshal_hut(lay, x, y, z, t, f, P, kind_of=hk, race=race or hk == "caravan",
                                       h=h_row if hk != "hut" else None)
                    elif ft in ("bus_shelter", "masonry_shelter") and r.get("switch"):
                        # a row the 2022 road-car film added (15 Dec): its look from its notes, as _survey_furniture
                        kw = {"h": h_row} if h_row else {}
                        if ft == "bus_shelter" and re.search(r"timber|wood", notes, re.I):
                            kw["look"] = "pole_wood"
                        elif ft == "masonry_shelter":
                            kw["look"] = "stone_manx" if re.search(r"\bstone\b", notes, re.I) else \
                                "render_cream" if re.search(r"cream", notes, re.I) else "render_white"
                            if re.search(r"dark", notes, re.I):
                                kw["roof"] = "slate_dark"
                        sf.POINT[ft](lay, x, y, z, t, f, P, **kw)
                    elif ft in ("milestone", "bus_shelter", "windsock"):
                        sf.POINT[ft](lay, x, y, z, t, f, P, **({"h": h_row} if h_row else {}))
                    else:
                        sf.POINT[ft](lay, x, y, z, t, f, P)
                    cnt[ft] = cnt.get(ft, 0) + 1
                    self._log_points.append((ft, float(self.st[i]), col))   # for _survey_furniture
        self.stats["film_log_items"] = sum(cnt.values())
        self.stats["film_log_by_kind"] = cnt

    def _survey_furniture(self, lay, surface, P):
        """Street furniture the film survey saw (data/roadside_survey.csv, med or high confidence): bus shelters,
        phone boxes, post boxes, milestones (review-v16j count gaps: bus shelters 16 seen, 3 modelled). One per
        sighting, skipped where the same kind already stands within 60 m on that side (the other film, the old
        roadside log). Station from the film (anchored merge); offset by kind (street_furniture.OFFSET_M, ESTIMATED)."""
        path = getattr(self, "work", self.root) / "data/roadside_survey.csv"
        if not path.exists() or not self.c.get("survey_furniture", True):
            return
        kinds = ("bus_shelter", "phone_box", "post_box", "milestone")
        st0 = self.st                       # lap stations, as the survey (a section starts part-way)
        done = {(k, c_): [m_ for k2, m_, c2 in getattr(self, "_log_points", []) if k2 == k and c2 == c_] for k in kinds for c_ in (0, 1)}
        cnt = {}
        # not the 2022 road car's (car2022 merge, 15 Dec): its plates and shelters are April 2022 and partly pre-TT kit
        # (orange milestone plates to be checked in the newer films first, docs/film-2022-car.md rule 4); its furniture
        # is the roadside-objects pass's to place, by hand rows, not this rule
        rows = [r for r in csv.DictReader(path.open(encoding="utf-8"))
                if r["kind"] == "furniture" and r["value"] in kinds and r["confidence"] in ("med", "high")
                and r["film"] != "video_car2022"]
        rows.sort(key=lambda r: (r["film"] != "video_2023", r["confidence"] != "high"))    # the primary film first
        for r in rows:
            s_ = float(r["station_from_m"])
            if not st0[0] <= s_ <= st0[-1]:
                continue
            for col, side in ((0, 1.0), (1, -1.0)):
                if r["side"] not in ("B", "L" if col == 0 else "R"):
                    continue
                if any(abs(s_ - m_) < 60.0 for m_ in done[(r["value"], col)]):
                    continue
                i = int(np.clip(np.searchsorted(st0, s_), 0, len(st0) - 1))
                if self.pit_rows[i] or self.junc[i, col]:
                    continue
                out = sf.OFFSET_M.get(r["value"], 1.0) + (0.6 if self.pav[i, col] and r["value"] != "bus_shelter" else 0.0)
                o_ = side * (self.half[i] + out)
                x, y = self.pe[i] + self.le[i] * o_, self.pn[i] + self.ln[i] * o_
                if self.on_side_road(np.array([x]), np.array([y]))[0]:
                    continue
                z = float(surface(x, y)[0])
                t = np.array([self.te[i], self.tn[i]])
                f = -side * np.array([self.le[i], self.ln[i]])
                kw = {}
                fn_ = sf.POINT[r["value"]]
                if r["value"] == "bus_shelter" and re.search(r"timber|wood", r.get("notes", ""), re.I):
                    kw["look"] = "pole_wood"
                elif r["value"] == "bus_shelter" and self.c.get("masonry_bus_shelters", True) and \
                        re.search(r"\bblock\b|\bstone\b|rendered|masonry|brick shelter", r.get("notes", ""), re.I) and \
                        not re.search(r"glass|glazed", r.get("notes", ""), re.I):
                    # scenery.masonry_bus_shelters (landmark pass F, docs/landmarks/ballaugh-bridge.md): the film's solid
                    # shelters (Ballaugh 27,565 R cream block; 58,474 R stone) drawn solid, not as the green glazed one
                    fn_ = sf.masonry_shelter
                    kw["look"] = "stone_manx" if re.search(r"\bstone\b", r["notes"], re.I) else \
                        "render_cream" if re.search(r"cream", r["notes"], re.I) else "render_white"
                fn_(lay, x, y, z, t, f, P, **kw)
                done[(r["value"], col)].append(s_)
                cnt[r["value"]] = cnt.get(r["value"], 0) + 1
        self.stats["survey_furniture"] = cnt

    def _gap_barriers(self, lay, surface, P, panel_rows, step, every):
        """Yellow crowd-control barriers close the openings in the roadside (Chris, 7 Dec): across
        every side-road, driveway and track mouth round the lap, and, where the film log has temporary
        barriers, across short gaps with no permanent wall, hedge or bank. Long open stretches get none."""
        c = self.c
        n = len(self.st)
        placed = 0
        film_bar = {}
        import os
        if c.get("gap_barriers_film_decides", True) and os.environ.get("RACEDAY_FROM_FILM", "1") != "0":
            import raceday
            film_bar = raceday.RaceDay(getattr(self, "work", self.root)).barrier_cells()
        for col, side in ((0, 1.0), (1, -1.0)):
            logged = np.zeros(n, bool)
            setback = np.full(n, float(c["barrier_setback_m"]))
            for on, col_, out in panel_rows:
                if col_ != col:
                    continue
                logged |= on
                if out is not None:
                    setback[on] = out
            free = np.ones(n, bool)
            if col == getattr(self, "pit_side", 0):
                free &= ~self.pit_rows
            mouths = np.zeros(n, bool)                     # a long "mouth" is a road or path running alongside
            for run in _runs(self.mouth[:, col] & free):
                if len(run) * step <= c["barrier_mouth_max_m"]:
                    mouths[run] = True
            gaps = np.zeros(n, bool)
            for run in _runs(logged & free & ~self.mouth[:, col] & ~self.lined[:, col]):
                if c["barrier_gap_min_m"] <= len(run) * step <= c["barrier_gap_max_m"]:
                    gaps[run] = True
            self.stats["barrier_mouths"] = self.stats.get("barrier_mouths", 0) + len(_runs(mouths))
            self.stats["barrier_gaps"] = self.stats.get("barrier_gaps", 0) + len(_runs(gaps))
            for run in _runs(mouths | gaps):
                k = run[::every] if len(run) > 2 * every else run[[0, -1]]
                if len(k) < 2:
                    continue
                # the films first (12 Dec; data/raceday_survey.csv): where a film covers the opening and shows no
                # crowd barrier within 10 m of it, none is drawn (the rule closed every drive and side road)
                if film_bar:
                    cs = {int(v) for v in self.st[run] // 10}
                    sd_ = "LR"[col]
                    if all((sd_, c_) in film_bar for c_ in cs) and \
                            not any("panels" in film_bar.get((sd_, c_ + d_), ()) for c_ in cs for d_ in (-1, 0, 1)):
                        self.stats["barrier_openings_film_shows_none"] = self.stats.get("barrier_openings_film_shows_none", 0) + 1
                        continue
                o = self.half[k] + float(np.median(setback[run]))
                d = np.c_[self.pe[k] + side * self.le[k] * o, self.pn[k] + side * self.ln[k] * o]
                got = self._panels(lay, d, "barrier_yellow", surface, P)
                self.stats["barrier_panels"] = self.stats.get("barrier_panels", 0) + got
                placed += 1 if got else 0
        return placed

    def _panels(self, lay, d, mat, surface, P):
        """Crowd-control barriers along the line d, one panel after another with the ends meeting:
        top and bottom rail, end posts and upright bars (4-sided tubes) and two feet."""
        g = PANEL
        surface = self._on_pads(surface)         # T-082
        self.__dict__.setdefault("edge_log", []).append((np.asarray(d, float), float(g["height_m"]), 0.05, mat, "RaceDay", 0.0))
        seg = np.linalg.norm(np.diff(d, axis=0), axis=1)
        arc = np.r_[0, np.cumsum(seg)]
        n = int(arc[-1] // g["length_m"])
        if n < 1:
            return 0
        s_ = np.arange(n + 1) * g["length_m"]
        ends = np.c_[np.interp(s_, arc, d[:, 0]), np.interp(s_, arc, d[:, 1])]
        z = surface(ends[:, 0], ends[:, 1])
        tb, top, low = g["tube_m"], g["height_m"], g["clear_m"]
        for k in range(n):
            a, b = ends[k], ends[k + 1]
            u = (b - a) / max(np.linalg.norm(b - a), 1e-9)
            a, b = a + u * g["gap_m"] / 2, b - u * g["gap_m"] / 2
            L = float(np.linalg.norm(b - a))
            za, zb = float(z[k]), float(z[k + 1])
            nrm = np.array([-u[1], u[0], 0.0])
            m = lay.mesh("RaceDay", mat, *a)

            def w(t, hgt, a=a, u=u, L=L, za=za, zb=zb):
                p = a + u * t
                return np.array([p[0], p[1], za + (zb - za) * t / L + hgt])

            def tube(t0, h0, t1, h1, r, m=m, nrm=nrm, w=w):
                """A 4-sided tube (square turned 45 deg) from (t0, h0) to (t1, h1): rails, posts and bars."""
                p0, p1 = w(t0, h0), w(t1, h1)
                ax = (p1 - p0) / max(np.linalg.norm(p1 - p0), 1e-9)
                e1 = nrm
                e2 = np.cross(ax, e1)
                off = [r * (np.cos(th) * e1 + np.sin(th) * e2) for th in np.pi / 4 + np.arange(4) * np.pi / 2]
                for j in range(4):
                    o0, o1 = off[j], off[(j + 1) % 4]
                    m.face([P(*(p0 + o0)), P(*(p0 + o1)), P(*(p1 + o1)), P(*(p1 + o0))], o0 + o1)
            r = tb / 2
            tube(0, top - r, L, top - r, r)                            # top rail
            tube(0, low + r, L, low + r, r)                            # bottom rail
            tube(r, 0.0, r, top, r)                                    # end posts, down to the feet
            tube(L - r, 0.0, L - r, top, r)
            for j in range(1, g["bars"] + 1):
                t = L * j / (g["bars"] + 1)
                tube(t, low + tb, t, top - tb, r * 0.55)
            for t in (0.25, L - 0.25):                                 # flat feet across the line
                p = a + u * t
                zf = za + (zb - za) * t / L + 0.02
                f2 = g["foot_m"] / 2
                c = [p + nrm[:2] * f2 - u * 0.03, p + nrm[:2] * f2 + u * 0.03, p - nrm[:2] * f2 + u * 0.03, p - nrm[:2] * f2 - u * 0.03]
                m.face([P(q[0], q[1], zf) for q in c], up_vec())
        return n

    def _canopy(self, path, lay, surface, edge_dist, P):
        """Trees where the canopy-height raster has a crown, at that height, and hedges along the road
        where it shows a low continuous canopy just beyond the edge."""
        import rasterio
        from scipy.ndimage import gaussian_filter, median_filter
        c = self.c
        with rasterio.open(path) as ds:
            H = ds.read(1).astype(np.float32)
            T = ds.transform
        res = T.a

        def sample(e, n):
            col = np.clip(((e - T.c) / res).astype(int), 0, H.shape[1] - 1)
            row = np.clip(((T.f - n) / res).astype(int), 0, H.shape[0] - 1)
            return H[row, col]

        # ---- trees: one per crown top (local maximum of the lightly smoothed canopy)
        # ---- trees: the canopy is cut into squares of canopy_tree_spacing_m; each square with canopy gets
        # one tree at its highest point, so single trees sit where they are and woods fill evenly
        e, n, h = canopy_crowns(H, T, c, None if self.stable_woods() else self.rng)
        d_edge = edge_dist(e, n)
        keep = (d_edge > c["tree_clearance_m"]) & (d_edge < c["woods_reach_m"])
        keep &= ~self.on_side_road(e, n)                      # no tree in a side road
        tarmac = self.on_tarmac(surface, e, n) & keep         # nor on a junction mouth or the pit strip
        self.stats["trees_off_tarmac"] = int(tarmac.sum())
        keep &= ~tarmac
        if getattr(self, "film_clear", None) is not None:      # open in the films (config/landmarks.yaml `type: clear`)
            keep &= ~shapely.contains_xy(self.film_clear, e, n)
        if len(self.buildings):
            tree_b = shapely.STRtree([g for _, g in self.buildings])
            inside = np.zeros(len(e), bool)
            hit = tree_b.query(shapely.points(e, n), predicate="within")
            inside[hit[0]] = True
            keep &= ~inside
        e, n, h, d_edge = e[keep], n[keep], h[keep], d_edge[keep]
        if len(e):                                             # open runs the films show treeless (scenery.open_runs)
            k_o, o_o, _ = surface.station_offset(e, n)
            drop = self._open_run_mask(k_o, o_o)
            self.stats["trees_dropped_open_runs"] = int(drop.sum())
            e, n, h, d_edge = e[~drop], n[~drop], h[~drop], d_edge[~drop]
        sw_ = c.get("stable_woods") or {}
        reach_ = float(sw_["trees_reach_m"]) if self.stable_woods() and sw_.get("trees_reach_m") else None
        if reach_ is None and len(e) > c["max_trees"]:  # keep the ones nearest the road
            order = np.argsort(d_edge)[:c["max_trees"]]
            # how far out the trees then reach: horizon.py starts its canopy shells there (v16r)
            self.stats["trees_kept_within_m"] = round(float(d_edge[order[-1]]), 1)
            self.stats["trees_cut_by_max_trees"] = int(len(e) - c["max_trees"])
            e, n, h = e[order], n[order], h[order]
        cap = reach_ or c.get("section_trees_reach_m")
        if reach_ is not None:
            # T-065: a fixed reach from the edge in place of the lap-wide max_trees count, which cut wherever the
            # 40,000th tree fell, so a tree added or dropped anywhere moved that line everywhere. Lap and section alike.
            self.stats["trees_kept_within_m"] = reach_
            self.stats["trees_cut_by_max_trees"] = int((d_edge > reach_).sum())
        if cap and len(e):
            # section builds only (a preview of the lap): the lap's max_trees cut stops the single trees at about
            # 79 m from the edge (build/lap build_info trees_kept_within_m); a short section never reaches max_trees,
            # so without this its trees run to woods_reach_m and its far shells start further out than the lap's.
            d_k = edge_dist(e, n)
            m_ = d_k <= float(cap)
            if (~m_).any() and reach_ is None:
                self.stats["trees_kept_within_m"] = round(float(d_k[m_].max()), 1) if m_.any() else 0.0
                self.stats["trees_cut_by_max_trees"] = int((~m_).sum())
            e, n, h = e[m_], n[m_], h[m_]
        # species: from the map's leaf type where mapped, else by rule from the stretch of course
        # (config/scenery_style.yaml), height above sea level, woodland or open, town or garden
        from scipy.ndimage import uniform_filter
        dense = uniform_filter((H >= c["canopy_tree_min_m"]).astype(np.float32), size=max(3, int(24 / res)))
        self._canopy_dense = dict(H=H, T=T, res=res, D=dense)
        k_, _, _ = surface.station_offset(e, n)
        fl_ok = np.array([self.flavour(int(i)).get("no_trees_within_m", 0.0) for i in k_])
        ftc = self._film_tree_clear()
        if ftc is not None and len(e):
            # where the films show the roadside clear of trees (survey `trees` rows: none, or trees_back = beyond
            # 5 m), the canopy map may not plant one closer (accuracy pass 12 Dec: Milntown parkland, 35.9-36.1 km)
            side_ = (surface.station_offset(e, n)[1] < 0).astype(int)
            fl_ok = np.maximum(fl_ok, ftc[k_, side_])
            self.stats["trees_dropped_film_clear"] = int(((edge_dist(e, n) <= ftc[k_, side_]) & (ftc[k_, side_] > 0)).sum())
        d_e = edge_dist(e, n)
        keep = d_e > fl_ok
        e, n, h, k_ = e[keep], n[keep], h[keep], k_[keep]
        self.stats["trees_dropped_open_moor"] = int((~keep).sum())
        rad_k = np.ones(len(e))
        tkc_ = c.get("tree_kinds") or {}
        th_ = tkc_.get("thin") or {}
        if tkc_.get("enabled", False) and th_.get("enabled", False) and len(e):
            # Tree kinds, thinned woods (T-015; ESTIMATED): one canopy tree in every 7.5 m square drew woods whose crowns
            # (8-16 m across) overlapped four or five deep, so the woods behind the roadside trees were most of the cut-out
            # fill on screen (0.36.0, alpha_cost 2,250 m and 13,850 m: 30-200 m bands). Inside a block of canopy and more
            # than from_m beyond the edge, the tallest trees are kept at least spacing_m apart (greedy, tallest first) and
            # spread rad_k wider; the canopy stays closed, as crowns of real woods touch. The roadside trees are not thinned.
            d_t = edge_dist(e, n)
            wood_t = np.array([sample_arr(dense, T, x_, y_) > 0.55 for x_, y_ in zip(e, n)])
            cand = wood_t & (d_t > float(th_.get("from_m", 10.0)))
            sp_m = float(th_.get("spacing_m", 10.5))
            keep_t = thin_woods(e, n, h, cand, sp_m, self.stable_woods())
            rad_k[cand & keep_t] = float(th_.get("rad_k", 1.12))
            self.stats["tree_kinds_thinned"] = int((~keep_t).sum())
            e, n, h, k_, rad_k = e[keep_t], n[keep_t], h[keep_t], k_[keep_t], rad_k[keep_t]
        zt = surface(e, n)
        dn, _ = self._ctree.query(np.c_[e, n])
        town = np.array([len(x_) >= 10 for x_ in self._ctree.query_ball_point(np.c_[e, n], 60.0)]) if len(e) else np.zeros(0, bool)
        lt = self._leaf_types(e, n)
        counts: dict[str, int] = {}
        for j, (x, y, z, hh) in enumerate(zip(e, n, zt, h)):
            rk_ = float(rad_k[j])
            ctx = dict(height_m=float(hh), elev_m=float(z), leaf_type=lt[j], town=bool(town[j]),
                       woodland=bool(sample_arr(dense, T, x, y) > 0.55), near_house=bool(dn[j] < 22.0),
                       flavour=self.flavour(int(k_[j])))
            sp = choose_species(rng_for((round(x, 1), round(y, 1))), ctx)
            counts[sp] = counts.get(sp, 0) + 1
            self._tree(lay, x, y, z, P, float(hh), None, sp, rad_k=rk_)
        self.stats["trees_from_canopy"] = int(len(e))
        self.stats["tree_species"] = dict(sorted(counts.items(), key=lambda t: -t[1]))
        self.stats["tree_leaf_type_from_map"] = int(sum(x_ is not None for x_ in lt))

        # ---- hedges: per station and side, the first low canopy (hedge height) within a few metres of
        # the road edge; kept where it runs unbroken for canopy_hedge_min_run_m
        offs = np.arange(1.0, c["canopy_hedge_reach_m"] + 0.01, 1.0)
        lo, hi = c["canopy_hedge_min_m"], c["canopy_hedge_max_m"]
        step = float(np.median(np.diff(self.st)))
        runs = 0
        for side, col in ((1.0, 0), (-1.0, 1)):
            first = np.where(self.pav[:, col], self.pw_at(slice(None), col) + 0.5, 1.0)
            o = self.half[:, None] + offs[None, :]
            v = sample(self.pe[:, None] + side * self.le[:, None] * o, self.pn[:, None] + side * self.ln[:, None] * o)
            ok = (v >= lo) & (v <= hi) & (offs[None, :] >= first[:, None])
            has = ok.any(axis=1) & ~self.pit_rows & ~self.mouth[:, col] & ~self.lined[:, col] & ~self.surveyed[:, col]
            j = np.where(has, ok.argmax(axis=1), 0)
            off = np.where(has, offs[j], 0.0)                                 # offset of the hedge beyond the edge
            hgt = np.where(has, v[np.arange(len(j)), j], 0.0)
            has = median_filter(has.astype(np.uint8), size=max(3, int(9 / step) | 1)).astype(bool) & has
            for run in _runs(has):
                if len(run) * step < c["canopy_hedge_min_run_m"]:
                    continue
                k = run[::max(1, int(round(2.0 / step)))]
                o_run = self.half[k] + gaussian_filter(off[run], 6.0 / step)[::max(1, int(round(2.0 / step)))] + 0.45
                d = np.c_[self.pe[k] + side * self.le[k] * o_run, self.pn[k] + side * self.ln[k] * o_run]
                self._wall(lay, d, float(np.clip(np.median(hgt[run]), 1.2, 3.0)), 0.9, "hedge", surface, P)
                self.lined[run, col] = True
                runs += 1
        self.stats["hedges_from_canopy"] = runs

    def _open_run_mask(self, k, o, what="trees"):
        """True where a point (station row k, signed offset o, + left) stands inside one of scenery.open_runs: stretches
        the films show as open fields with low banks, where the canopy-height data plants woodland (capture review
        0.19.2, WP2: Creg-ny-Baa to Brandish). Each run: from_m, to_m (lap stations), side L, R or B, to_edge_m (how far
        from the road edge nothing is planted), keep: [[from_m, to_m, side], ...] windows where the films do show trees
        (left to the canopy data). Applies to the canopy-raster trees, the hedgerow emergents and the trees an edge row's
        note asks for; the survey's own `trees` rows still plant theirs. enabled: false
        on a run = as before."""
        k = np.asarray(k, int)
        o = np.asarray(o, float)
        out = np.zeros(len(k), bool)
        runs = [r for r in (self.c.get("open_runs") or []) + edges_open.open_runs(self.c)     # T-136 entries after the list's
                if r.get("enabled", True) and what in r.get("drop", ["trees"])]
        if not runs or not len(k):
            return out
        s = self.st[k]
        side = np.where(o >= 0, "L", "R")
        past = np.abs(o) - self.half[k]
        for r in runs:
            m = (s >= float(r["from_m"])) & (s <= float(r["to_m"])) & (past <= float(r.get("to_edge_m", 150.0)))
            if r.get("side", "B") != "B":
                m &= side == r["side"]
            for a, b, sd in (r.get("keep") or []):
                m &= ~((s >= float(a)) & (s <= float(b)) & ((side == sd) | (sd == "B")))
            out |= m
        return out

    def _open_run_at(self, x, y):
        """_open_run_mask for one point (east, north): the nearest centre-line row and the signed offset (+ left)."""
        if not self.c.get("open_runs") and not edges_open.open_runs(self.c):
            return False
        if getattr(self, "_or_tree", None) is None:
            from scipy.spatial import cKDTree as _KD
            self._or_tree = _KD(np.c_[self.pe, self.pn])
        _, i = self._or_tree.query([x, y])
        o = (x - self.pe[i]) * self.le[i] + (y - self.pn[i]) * self.ln[i]
        return bool(self._open_run_mask(np.array([i]), np.array([o]))[0])

    def _film_tree_clear(self):
        """Per station and side (0 left, 1 right): how far from the road edge the films show no trees, from the
        `trees` rows of data/roadside_survey.csv: `none` = scenery.film_trees_none_clear_m (20 m), `trees_back`
        (trees beyond 5 m) = scenery.film_trees_back_clear_m (6 m), else 0. Same film precedence as the edges.
        SEEN: that the verge is clear; ESTIMATED: the two distances."""
        path = getattr(self, "work", self.root) / "data/roadside_survey.csv"
        if not path.exists() or not self.c.get("film_tree_clear", True):
            return None
        rank = {("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3,
                ("video_harrison", "med"): 2, ("video_2023", "low"): 1}
        n10 = int(self.st[-1] // 10) + 1
        best = {}
        for r in csv.DictReader(path.open(encoding="utf-8")):
            q = rank.get((r["film"], r["confidence"]), 0)
            if r["kind"] != "trees" or q < 2:
                continue
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                for c10 in range(max(0, int(a // 10)), min(n10, int(np.ceil(b / 10)))):
                    if q > best.get((side, c10), (0,))[0]:
                        best[(side, c10)] = (q, r["value"])
        dist = {"none": float(self.c.get("film_trees_none_clear_m", 20.0)),
                "trees_back": float(self.c.get("film_trees_back_clear_m", 6.0))}
        out = np.zeros((n10, 2))
        for (side, c10), (_, v) in best.items():
            out[c10, 0 if side == "L" else 1] = dist.get(v, 0.0)
        return out[np.clip((self.st // 10).astype(int), 0, n10 - 1)]

    def _edge_coverage(self, src, out):
        """CLAUDE.md rule: every build reports where each side's edge came from, and the bare runs over 100 m
        (surveyed open does not count as bare). Written to <out>/edge_coverage.csv and the build log."""
        step = float(np.median(np.diff(self.st)))
        st0 = self.st - self.st[0]
        rep = {}
        rows = []
        for col, side in ((0, "L"), (1, "R")):
            n = len(self.st)
            share = {k: round(100 * float(v[:, col].sum()) / n, 1) for k, v in src.items()}
            share["film_open"] = round(100 * float(self.surveyed[:, col].sum()) / n, 1)
            bare = ~self.lined[:, col] & ~self.surveyed[:, col] & ~self.junctions()[:, col] & ~self.pit_rows
            runs = [r for r in _runs(bare) if len(r) * step > 100]
            share["bare_over_100m_km"] = round(sum(len(r) for r in runs) * step / 1000, 1)
            share["bare_runs_over_100m"] = len(runs)
            rep[side] = share
            for r in runs:
                rows.append((side, round(float(st0[r[0]])), round(float(st0[r[-1]])), round(len(r) * step)))
        self.stats["edge_coverage_pct"] = rep
        if out is not None and getattr(self, "manx_forms", None):      # the bank form per film run (scenery.manx_banks.by_class)
            with (Path(out) / "manx_forms.csv").open("w", newline="", encoding="utf-8") as f:
                wr = csv.DictWriter(f, fieldnames=list(self.manx_forms[0]))
                wr.writeheader()
                wr.writerows(sorted(self.manx_forms, key=lambda r_: (r_["side"], r_["from_m"])))
        if out is not None:
            with (Path(out) / "edge_coverage.csv").open("w", newline="") as f:
                wr = csv.writer(f)
                wr.writerow(["side", "from_m", "to_m", "length_m"])
                wr.writerows(sorted(rows, key=lambda x: -x[3]))
            if getattr(self, "film_styled", None):         # buildings given the colour, storeys or kind a film row states
                with (Path(out) / "film_styled_buildings.csv").open("w", newline="", encoding="utf-8") as f:
                    wr = csv.DictWriter(f, fieldnames=list(self.film_styled[0]))
                    wr.writeheader()
                    wr.writerows(sorted(self.film_styled, key=lambda r_: r_["station_m"]))
            if getattr(self, "film_added", None):          # buildings the films saw where the map has none
                with (Path(out) / "film_buildings.csv").open("w", newline="", encoding="utf-8") as f:
                    wr = csv.DictWriter(f, fieldnames=list(self.film_added[0]))
                    wr.writeheader()
                    wr.writerows(self.film_added)
        print("edge coverage (% of each side): " + "; ".join(f"{s_} {v}" for s_, v in rep.items()))

    def _survey_edges(self, lay, surface, P):
        """Walls, hedges, banks and fences from the film survey (data/roadside_survey.csv): per 10 m of each
        side, the 2023 film's reading at med or high confidence, else the 2025 film's, else a low-confidence
        2023 reading; `unclear` is left to the map and the rules. Mapped barriers keep their own line (they
        are drawn first); mouths and the pit strip stay clear. Where the survey says open, self.surveyed
        stops the canopy hedges, the old roadside log and the fill rule from adding anything."""
        path = getattr(self, "work", self.root) / "data/roadside_survey.csv"
        if not path.exists():
            return
        st0 = self.st                       # lap stations, as the survey (the pilot starts at 2.8 km)
        n10 = int(st0[-1] // 10) + 1
        self._surf = surface
        cell_note = {}                      # (side, 10 m cell) -> the note of the row that won it (for its trees)
        cell_behind = {}                    # (side, 10 m cell) -> a fix's wall_behind (a wall on top of the fix's bank)
        # mouths of the side roads that really leave the course (junctions()), not self.mouth, which marks
        # any mapped road within 9 m of the edge, parallel ones too (11 Dec: it blocked 24 of 49 km on the right)
        jm = self.junctions()
        # the 2022 road car's rows below the newer films' (with_car2022); its openings and trees rows rank under 2, so
        # they cut no gap and plant nothing: those passes stay with the 2023 and 2025 films
        rank = with_car2022({("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3,
                             ("video_harrison", "med"): 2, ("video_2023", "low"): 1})
        best = {}
        gaps = {"L": [], "R": []}          # openings the film saw (drives, gates, lanes, lay-bys), same frame as the edges
        rows_ = list(csv.DictReader(path.open(encoding="utf-8")))
        # 10 m cells where the survey has its own reading of the trees (kind = trees, drawn by _survey_trees): there the
        # trees an edge row's note mentions are not planted a second time
        tree_cells = set()
        for f_ in self._tree_fixes():      # trees placed one by one from the film (scenery.survey_tree_fixes)
            for c in range(int(float(f_["from_m"]) // 10), int(float(f_["to_m"]) // 10) + 1):
                tree_cells.update((sd_, c) for sd_ in (("L", "R") if f_["side"] == "B" else (f_["side"],)))
        for r in rows_:
            if r["kind"] == "trees" and rank.get((r["film"], r["confidence"]), 0) >= 2:
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                    tree_cells.update((side, c) for c in range(int(a // 10), int(b // 10) + 1))
        # gates_t137 (T-137): a field gate the survey logged from the 2022 car film only (rank under 2, so no gap was cut and
        # no gate hung) is taken where scenery.gates_t137 lists it and the 2023 film shows it too. false = as lap 0.40.22
        g137_ = self.c.get("gates_t137") or {}
        g137_at_ = list(g137_.get("at") or []) if g137_.get("enabled", False) else []

        def _g137(r_):
            if r_["value"] != "field_gate" or not g137_at_:
                return False
            m_ = (float(r_["station_from_m"]) + float(r_["station_to_m"])) / 2
            return any(sd_ == r_["side"] and abs(m_ - float(at_)) <= float(w_) for at_, sd_, w_ in g137_at_)
        for r in rows_:
            if r["kind"] == "opening" and (rank.get((r["film"], r["confidence"]), 0) >= 2 or _g137(r)) \
                    and r["value"] in OPENING_M:
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                if any(fix_on(self.c, d_) and d_.get("side") == r["side"] and d_.get("film", r["film"]) == r["film"]
                       and abs(float(d_["at_m"]) - (a + b) / 2) <= float(d_.get("tol_m", 3.0))
                       for d_ in self.c.get("survey_opening_drops") or []):
                    # scenery.survey_opening_drops (fix pass 0.33): an opening row a reviewer places elsewhere (the film's
                    # alignment runs early there); the edge runs on through the cells it would have cut. T-081: an entry
                    # may name a `switch` (scenery key), as the edge fixes do (fix_on)
                    self.stats["survey_openings_dropped"] = self.stats.get("survey_openings_dropped", 0) + 1
                    continue
                half = max(OPENING_M[r["value"]], b - a) / 2
                for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                    gaps.setdefault(side, []).append(((a + b) / 2 - half, (a + b) / 2 + half, r["value"], r.get("notes", ""),
                                                      r["film"], rank.get((r["film"], r["confidence"]), 0)))
        if self.c.get("edge_behind_barriers", True):
            rows_ = self._behind_barriers(rows_)
        newer = []
        best_film = {}                      # (side, 10 m cell) -> the film of the row that won it (barrier_backing_floor)
        best_span = {}                      # (side, 10 m cell) -> stations of the row that won it (survey_fix_exact_ends)
        mww_on = bool((self.c.get("mountain_white_walls") or {}).get("enabled", False))
        for r in rows_:
            if r["kind"] != "edge" or r["value"] not in SURVEY_EDGE:
                continue
            if mww_on and "mountain_white_walls.csv" in r.get("notes", ""):
                continue        # a white culvert wall the walls file draws to its own stations (pipeline/mountain_walls.py)
            one_ = self._one_fence_cfg() if self._one_fence_in(r) else None
            note_fence = SURVEY_EDGE[r["value"]] is None and r["value"] in ("open_grass", "open_moor", "open_verge") and \
                not re.search(r"\bno fenc", r.get("notes", ""), re.I)
            far_ = note_fence and bool(one_) and bool(re.search(
                r"far fence|fence\w*( posts)? far|fence posts (far|behind)", r.get("notes", ""), re.I))
            if note_fence and (far_ or re.search(r"(wire|post)[- ]?(and[- ]wire )?fenc|fence (behind|beyond)|fenced",
                                                 r.get("notes", ""), re.I)) and one_ and self._one_fence_mapped(r, surface):
                # scenery.mountain_one_fence (T-084): an open row's note names a fence further back and the map has a
                # wire fence there (3 m to double_m + 3 m back along at least half the row): one fence, the map's line
                self.stats["one_fence_note_on_map"] = self.stats.get("one_fence_note_on_map", 0) + 1
                note_fence = False
            if note_fence and (far_ or re.search(r"(wire|post)[- ]?(and[- ]wire )?fenc|fence (behind|beyond)|fenced",
                                                 r.get("notes", ""), re.I)):
                sb_f = r["setback"] if r["setback"] in ("2", "3-5", "5+") else "3-5"
                if one_ and (far_ or re.search(r"fenc\w*[^,;]{0,12}\b5\+ ?m|5\+ ?m[^,;]{0,12}fenc", r.get("notes", ""), re.I)):
                    # scenery.mountain_one_fence (T-084): "wire fence 5+ m down", "far fence at 5+", "fence posts far
                    # back" are read as the 5+ class (6 m), not the 3-5 default of an open row
                    sb_f = "5+"
                    self.stats["survey_fence_5plus"] = self.stats.get("survey_fence_5plus", 0) + 1
                if sb_f == "2" and self.c.get("survey_fence_behind_verge", False) and \
                        re.search(r"fenc\w* (behind|beyond)", r.get("notes", ""), re.I):
                    # scenery.survey_fence_behind_verge (0.35.1, review-v0.35.0 Nook 59,560-59,570 L): "grass and fern
                    # verge ...; timber fence behind" at set-back 2 is the verge's width; the fence stands at its rear
                    # (2023 1229.7 s), not at 2 m. false = as 0.35.0
                    sb_f = "3-5"
                    self.stats["survey_fence_behind_verge"] = self.stats.get("survey_fence_behind_verge", 0) + 1
                r = {**r, "value": "fence_post_wire", "setback": sb_f}
                self.stats["survey_fence_from_notes"] = self.stats.get("survey_fence_from_notes", 0) + 1
            q = rank.get((r["film"], r["confidence"]), 0)
            if not q:
                continue
            # a fence on top of the bank or wall where the film notes say so (review-v16k 4c: the rule read only open
            # rows): any fence on a sod bank; on a stone wall only "on top"
            nt_ = r.get("notes", "")
            topf = "1" if not re.search(r"\bno fenc", nt_, re.I) and (
                (r["value"] == "sod_bank" and re.search(r"fenc", nt_, re.I)) or
                (r["value"] == "stone_wall" and re.search(r"fenc\w* (on|along) (the )?top|fenc\w* (above|on the crest)|(wire|posts?)[^,;]* on top", nt_, re.I))) else ""
            # a hedge growing above or behind a wall where the film notes say so (accuracy pass, 12 Dec: 2023 film
            # 37.4 s at 1,293-1,314 m L, "white rendered wall with high clipped hedge above", was drawn as a bare
            # wall; 94 wall rows on the lap say the same). SEEN: wall and hedge; ESTIMATED: the hedge's height.
            # s4, 12 Dec: a bare "on top" used to put a wire fence on every wall whose notes said "hedge on top",
            # "spectators on top" or "timber rail on top" (Tower Bends 40.4-40.7 km right, the Gooseneck): the wire
            # fence needs its own words (above), "h" also reads "hedge on top", "t" is a timber rail on the wall
            if r["value"] in ("stone_wall", "rendered_wall", "brick_wall", "garden_wall_low", "bridge_parapet") and not topf:
                if (HEDGE_ON_WALL.search(nt_) or re.search(r"hedge (on|along) (the )?(top|wall)|topped with (a |an )?(\w+ )?hedge|wall with (a |an )?(\w+ )?hedge|with (a |an )?(\w+ )?hedge on top|hedge above", nt_, re.I)) \
                        and not re.search(r"\bno hedge", nt_, re.I) and self.c.get("hedge_on_walls", True):
                    topf = "h"
                elif re.search(r"(timber|wooden) (rail|fence)\w* (on|along) (the )?top", nt_, re.I):
                    topf = "t"
            # railings are drawn as railings in the paint the film shows, on a low wall where the notes say so
            # (accuracy pass 12 Dec: they were a solid grey sheet; Ballaugh Bridge, Milntown, the school, Lezayre Road)
            rail = ""
            if r["value"] == "railings":
                # the colour word that stands before "railings" ("black iron railings on low brick wall, white flats
                # behind" is black), else any colour word in the notes
                paint_ = (("white", "steel_white"), ("green", "sign_green"), ("blue", "sign_blue"), ("black", "trim_black"),
                          ("iron", "trim_black"), ("dark", "trim_black"))
                own_ = re.search(r"\b(white|green|blue|black|iron)\b(?:[ -]\w+){0,3}?[ -]+railings", nt_, re.I)
                look = dict(paint_)[own_.group(1).lower()] if own_ else next(
                    (lk for w_, lk in paint_ if re.search(w_, nt_, re.I)), "steel_grey")
                foot_ = re.search(r"on (?:a |the )?(?:low |white |painted )*(stone|slate|rendered|brick|white)?\s*(?:wall|plinth)|"
                                  r"(stone|rendered|brick)? ?wall at (?:the |its )?foot", nt_, re.I)
                wm = ""
                if foot_:
                    w_ = (foot_.group(1) or foot_.group(2) or "stone").lower()
                    wm = {"rendered": "wall_house", "white": "wall_house", "brick": "wall_brick"}.get(w_, "stone_wall")
                if RAIL_PIERS.search(nt_):
                    look += "+P"            # stone piers between the panels (St Ninian's High School, 2023 onboard 22.3-23.2 s)
                rb_ = self.c.get("railing_bars") or {}
                if rb_.get("enabled", False) and (RAIL_BARS.search(nt_) or any(
                        sd_ in (r["side"], "B") and float(r["station_from_m"]) <= float(b_) and float(r["station_to_m"]) >= float(a_)
                        for a_, b_, sd_ in rb_.get("runs") or [])):
                    look += "+V"            # vertical-bar iron railings (scenery.railing_bars; Braddan Bridge, 2023 onboard 74.7 s)
                rail = f"{look}|{wm}"
            elif (r["value"] in ("garden_wall_low", "rendered_wall", "brick_wall", "stone_wall") and
                  re.search(r"railings", nt_, re.I) and not re.search(r"(pedestrian|junction|guard) railings", nt_, re.I)) or \
                    (r["value"] == "bridge_parapet" and (self.c.get("railing_bars") or {}).get("parapet_rails", False) and
                     re.search(r"railings? on top|topped with [\w\s-]{0,30}railing", nt_, re.I)):
                # (scenery.railing_bars.parapet_rails: a bridge parapet the 2023 notes say carries a railing: Braddan Bridge
                # 2,671-2,762 R, white mesh, 2023 onboard 79.2 s; Union Mills 4,141-4,165 L, dark steel. false = 0.26.0)
                # a wall the film shows with railings on it (Ramsey's front gardens): the wall, then rails on top
                look = next((lk for pat, lk in ((r"white (?:\w+ ){0,2}rail", "steel_white"), (r"green (?:\w+ ){0,2}rail", "sign_green"),
                                                (r"blue (?:\w+ ){0,2}rail", "sign_blue")) if re.search(pat, nt_, re.I)), "trim_black")
                if RAIL_PIERS.search(nt_):
                    look += "+P"
                if r["value"] == "bridge_parapet" and re.search(r"mesh", nt_, re.I):
                    look += "+V"            # a mesh panel, drawn as close uprights
                rail = f"{look}|TOP"
            # a wall the film notes call white (painted, rendered or whitewashed: Ballig, Barregarrow, the 13th Milestone,
            # Kirk Michael; 47 rows between Ballacraine and Ballaugh) is drawn white, not bare stone or buff render
            if r["value"] in ("stone_wall", "rendered_wall", "garden_wall_low", "bridge_parapet", "brick_wall"):
                if re.search(r"painted red[- ]and[- ]white|red[- ]and[- ]white painted", nt_, re.I):
                    topf += "B"             # a wall painted in red and white blocks (Douglas Road Corner, 22,796-22,868 m left)
                elif WHITE_WALL.search(nt_):
                    topf += "W"
                elif white_by_adj(self.c, nt_, r["side"], r["station_from_m"], r["station_to_m"]):
                    topf += "W"         # scenery.white_walls_v2: "white garden wall", "white retaining wall" (SEEN per row)
                    self.stats["white_walls_v2_rows"] = self.stats.get("white_walls_v2_rows", 0) + 1
                elif BLUE_WALL.search(nt_) and self.c.get("painted_walls", True):
                    topf += "U"             # a wall painted blue (Kirk Michael 23.9 km R, the blue house's front wall)
            # a timber fence the notes call post-and-rail or picket is drawn open (posts and rails, or pickets), not as
            # a solid panel (Barregarrow hill right, 20,653-20,884 m: 230 m of brown board where the 2023 onboard at
            # 430.7-434.9 s has a post-and-rail fence with the hedge behind); "hedge behind" in the note adds the hedge
            if r["value"] == "fence_timber":
                if RAIL_FENCE.search(nt_):
                    topf += "rp" + ("w" if re.search(r"white", nt_, re.I) else "")
                elif re.search(r"picket|paling", nt_, re.I):
                    topf += "rq" + ("w" if re.search(r"white", nt_, re.I) else "")
                gf_ = fences_t122.part(self.c, "grey_fence")
                if gf_ and re.search(gf_["match"], nt_, re.I):
                    # T-122 (scenery.fences_t122.grey_fence): a close-board the note calls grey, weathered, silver or pale
                    # is drawn in fence_grey (Ballaugh 27,428-27,451 L, 2023 onboard 561.7 s; Stella Maris 39,000-39,115 L,
                    # car film 2,238 s); off: no "Y", as lap 0.40.20
                    topf += "Y"
            if r["value"] in ("fence_timber", "railings", "fence_post_wire") and \
                    re.search(r"(hedge|ivy|bushes|shrubs)[^;,.]* behind|behind[^;,.]* hedge|backed by (a )?hedge", nt_, re.I):
                topf += "H"
            # what grows on a sod bank, where the note says (half the sod-bank length in the 2023 survey): a hedge on
            # its top, or gorse, hawthorn and scrub over it
            if r["value"] == "sod_bank" and not re.search(r"\bno (hedge|gorse|scrub)", nt_, re.I):
                if re.search(r"hedge", nt_, re.I):
                    topf += "G"
                elif re.search(r"gorse|hawthorn|scrub|bramble|bushes|shrubs?\b|rhododendron|heather", nt_, re.I):
                    topf += "S"
            mh_ = NOTE_HEIGHT.search(nt_) if SURVEY_EDGE.get(r["value"]) else None
            if mh_ and r["value"] in ("sod_bank", "hedge_bank", "hedge") and (self.c.get("manx_banks") or {}).get("enabled") and \
                    re.search(r"fence|board|sign|post|gate|lamp|pole|barrier", nt_[max(mh_.start() - 24, 0):mh_.start()], re.I):
                # Manx banks (capture review 0.19.2 WP1): the height a bank or hedge note states belongs to the thing
                # named just before it ("steep grass bank; grey close-board timber fence about 1.8 m on top", 58,723 L,
                # drew a 1.8 m bank); such a height is the fence's, so the row's class height stands
                mh_ = None
                self.stats["manx_note_height_not_edge"] = self.stats.get("manx_note_height_not_edge", 0) + 1
            if mh_ and not re.search(r"verge|pavement|apron|wide|strip|set back|lay-?by", nt_[max(mh_.start() - 16, 0):mh_.start()], re.I):
                topf += "@%.1f@" % float(np.clip(float(mh_.group(1) or mh_.group(2)), 0.4, 4.0))   # the height the note states
                if "G" in topf and self.c.get("hedge_bank_note_total", False) and not BANK_THEN_HEDGE.search(nt_):
                    # scenery.hedge_bank_note_total (review-v0.29.0 finding 4): "grass and hedge bank ~1 m" states the
                    # height of the bank and its hedge together (2023 onboard 48.1 s, 1,800-1,840 R: a clipped hedge mound
                    # about 1-1.3 m over the pavement), not the bank's under a 1.3 m hedge (built 2.4-2.6 m). A note that
                    # puts the hedge on top ("grass bank about 1 m ... hedge on top") keeps the bank's height.
                    topf += "Z"
            if SURVEY_EDGE.get(r["value"]) and EDGE_TREES.search(nt_) and not FAR_TREES.search(nt_) and not any(
                    (sd_, int((float(r["station_from_m"]) + float(r["station_to_m"])) / 20)) in tree_cells
                    for sd_ in (("L", "R") if r["side"] == "B" else (r["side"],))):
                topf += "O" if OVER_TREES.search(nt_) else "T"
            # what the note says grows on the bank or in the hedge, and how it is kept (verdure.traits; item 5, 12 Dec)
            tcode = verdure.traits(r["value"], nt_) if r["value"] in ("sod_bank", "hedge_bank", "hedge", "rock_cutting") and \
                self.c.get("film_verdure", True) else ""
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            if r["film"] == NEWER_FILM and r["confidence"] in ("med", "high") and r["value"] in CHANGES:
                newer.append((r, a, b, topf, rail))
            for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                for c10 in range(max(0, int(a // 10)), min(n10, int(np.ceil(b / 10)))):
                    if q > best.get((side, c10), (0,))[0]:
                        best[(side, c10)] = (q, r["value"], r["height"], r["setback"], topf, rail, tcode)
                        best_film[(side, c10)] = r["film"]
                        cell_note[(side, c10)] = nt_
                        best_span[(side, c10)] = (a, b)
        # the newer film wins for what changes year to year (fences, rails, barriers, an open verge), but only over
        # a cell whose edge is itself one of those: walls, banks and hedges do not come and go (review-v16j plan 2)
        n_new = 0
        # scenery.newer_film_keeps_look (T-049, Bishopscourt 25,176-25,199 L): the newer row took the cell with no look of
        # its own ("" for its top flags and rail), so Harrison's "timber post-and-rail fence on grass verge" (426.8 s) was
        # drawn as a solid 1.15 m close-board panel (a brown slab) where the 2022 car film (1,461.9-1,463.3 s), the 2023
        # onboard (522.0 s) and the 360 lap (1,720-1,722 s) show open posts and rails. On: the row's own fence look (open
        # post-and-rail or pickets, white, hedge behind) and its railing look come with it. false = as lap 0.40.16.
        keep_look_ = bool(self.c.get("newer_film_keeps_look", False))
        for r, a, b, topf_n, rail_n in newer if self.c.get("newer_film_wins", True) else []:
            for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                for c10 in range(max(0, int(a // 10)), min(n10, int(np.ceil(b / 10)))):
                    cur = best.get((side, c10))
                    if cur is not None and cur[1].startswith(("fence", "railings", "armco")) and                             r["value"].startswith("open") and not (r["confidence"] == "high" or
                                                                   re.search(r"no fenc|fenc\w* (gone|removed)", r.get("notes", ""), re.I)):
                        continue        # an open row takes a fence away only when it is sure (2025's right side is often hidden)
                    if cur is not None and cur[1] in CHANGES and cur[1] != r["value"]:
                        if keep_look_:
                            look_ = "".join(ch for ch in topf_n if ch in "rpqwHY")   # Y: T-122 grey (never set with it off)
                            best[(side, c10)] = (cur[0], r["value"], r["height"], r["setback"], look_, rail_n, "")
                            if look_ or rail_n:
                                self.stats["newer_film_look_cells"] = self.stats.get("newer_film_look_cells", 0) + 1
                        else:
                            best[(side, c10)] = (cur[0], r["value"], r["height"], r["setback"], "")
                        n_new += 1
        self.stats["survey_newer_film_cells"] = n_new
        # scenery.film.car2022_wall_under_growth (car2022 merge, 15 Dec 2026): the April 2022 road-car film, leafless,
        # sees the stone that the June films see only as the hedge or bank grown over it (docs/film-2022-car-findings-1.md
        # CONTRADICTS 1-2: Laurel Bank 13,510-14,020 R and the Braddan approach 2,070-2,280 R, where the 2023 frames show
        # the same line under summer growth; over 0-15 km 1.77 km of 2022-wall / 2023-hedge cells and 1.47 km of wall /
        # bank). The summer class stands (film rule 3: the newer films win). Where a car2022 row (high or med) says stone
        # wall over at least half a cell that a newer film's hedge, hedge bank or sod bank won at med or high, that edge
        # is drawn on stone: its bank's lower face all stone (verdure face "s", as a "stone-faced" note does), and, where
        # it is an ivy face (scenery.ivy_face), a stone base under the leaves ("#h#", as data/ivy_stone_base.csv) of the
        # height the car2022 note gives (0.4-1.2 m), else car2022_wall_base_h_m. A summer note that says mown grass or
        # bare earth keeps its face. SEEN: stone in the 2022 frame; ESTIMATED: that it runs on under the growth, the base
        # height. false = as 0.34.0.
        fcfg_ = self.c.get("film") or {}
        n_wug = 0
        if CAR2022_ON[0] and fcfg_.get("car2022_wall_under_growth", True):
            base_h_ = float(fcfg_.get("car2022_wall_base_h_m", 0.6))
            # scope (0.36, review-v0.35.0 plan 9: "keep or limit to hedge banks"): all = as 0.35 (a sod bank's whole steep
            # lower face stone); toe = a sod bank keeps its turf face and shows the stone only as a band at its toe
            # (verdure face "t", toe_share of the height), hedges and hedge banks as 0.35; hedges = sod banks left out
            scope_ = str(fcfg_.get("car2022_wall_under_growth_scope", "all"))
            for r in rows_:
                if r["film"] != "video_car2022" or r["kind"] != "edge" or r["value"] != "stone_wall" or \
                        r["confidence"] not in ("high", "med"):
                    continue
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                mh_ = NOTE_HEIGHT.search(r.get("notes", ""))
                bh_ = float(np.clip(float(mh_.group(1) or mh_.group(2)), 0.4, 1.2)) if mh_ else base_h_
                for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                    for c10 in range(max(0, int(a // 10)), min(n10, int(np.ceil(b / 10)))):
                        if min(b, c10 * 10 + 10) - max(a, c10 * 10) < 5.0:
                            continue
                        cur = best.get((side, c10))
                        if cur is None or cur[0] < 2 or cur[1] not in ("hedge", "hedge_bank", "sod_bank"):
                            continue
                        face_, *rest_ = ((cur[6] if len(cur) > 6 else "") or "-|-||0").split("|")
                        if face_ in ("b", "e", "s", "t"):
                            continue
                        if scope_ == "hedges" and cur[1] == "sod_bank":
                            continue
                        new_f = "t" if (scope_ == "toe" and cur[1] == "sod_bank") else "s"
                        top_ = cur[4] if "#" in cur[4] else cur[4] + "#%.2f#" % bh_
                        best[(side, c10)] = (cur[0], cur[1], cur[2], cur[3], top_, cur[5] if len(cur) > 5 else "",
                                             "|".join([new_f, *rest_]))
                        n_wug += 1
                        self.stats.setdefault("car2022_wall_under_growth_cells", []).append(f"{side}{c10 * 10}:{cur[1]}")
        self.stats["car2022_wall_under_growth_m"] = n_wug * 10
        # scenery.rock_bank_face.under_growth (0.36, review-v0.35.0 plan 8): the April 2022 road-car film sees the rock
        # and moss that the June films see only under ferns and leaves (Laurel Bank 13,935-14,039 L: car2022 "moss- and
        # ivy-covered rock bank under trees", 2023 "dense wooded bank with ferns and trees"). Where a car2022 row (high or
        # med) calls a bank rock or moss over at least half a cell that a newer film's sod bank or hedge bank won, that
        # bank's face takes the rock code (verdure.rock_code) of the car2022 note; the summer class, height and growth
        # stand. SEEN: rock in the 2022 frame; ESTIMATED: that it runs on under the June growth.
        rbf_ = self.c.get("rock_bank_face") or {}
        n_rug = 0
        if CAR2022_ON[0] and rbf_.get("enabled", False) and rbf_.get("under_growth", True):
            for r in rows_:
                if r["film"] != "video_car2022" or r["kind"] != "edge" or r["value"] not in ("sod_bank", "hedge_bank", "rock_cutting") \
                        or r["confidence"] not in ("high", "med"):
                    continue
                rc_ = verdure.rock_code(r.get("notes", ""))
                if rc_ not in ("k", "p"):
                    continue
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                    for c10 in range(max(0, int(a // 10)), min(n10, int(np.ceil(b / 10)))):
                        if min(b, c10 * 10 + 10) - max(a, c10 * 10) < 5.0:
                            continue
                        cur = best.get((side, c10))
                        if cur is None or cur[0] < 2 or cur[1] not in ("sod_bank", "hedge_bank") or len(cur) < 7 or not cur[6]:
                            continue
                        f_ = (cur[6].split("|") + ["", "", "", "", "", ""])[:6]
                        if f_[4] in ("k", "p") or f_[0] in ("b", "e"):
                            continue                # its own note says rock already, or mown grass or bare earth
                        f_[4] = rc_
                        best[(side, c10)] = (*cur[:6], "|".join(f_))
                        n_rug += 1
        self.stats["rock_bank_under_growth_m"] = n_rug * 10
        # scenery.barrier_backing_floor, cells (0.35.1): a 2022 road-car row (April, no race kit) that wins a cell where a
        # race film saw a barrier is the edge behind that barrier, so it stands no nearer the road than the barrier's
        # set-back + floor_m (Laurel Bank exit 14,081-14,144 L: the 2022 "grass bank behind the blocks" row at set-back 0
        # drew the bank at 0.2 m and the 2023 film's barriers had no room; 2023 294.4 s). The barrier rows read: the race
        # films' typed rows (data/raceday_survey.csv) where they speak for a cell, else their barrier_temp rows, at med or
        # high, as dressing.survey_barriers draws them. SEEN: the barrier and its set-back; ESTIMATED: the edge's distance.
        fl_ = self.c.get("barrier_backing_floor") or {}
        n_flc = 0
        if fl_.get("enabled", False):
            floor_m = float(fl_.get("floor_m", 0.5))
            race_ = {("video_2023", "high"), ("video_2023", "med"), ("video_harrison", "high"), ("video_harrison", "med")}
            typed_cells, typed_back, temp_back = set(), {}, {}
            rd_path = getattr(self, "work", self.root) / "data/raceday_survey.csv"
            rd_rows = list(csv.DictReader(rd_path.open(encoding="utf-8"))) if rd_path.exists() else []
            for src_, rr_ in (("typed", rd_rows), ("temp", rows_)):
                for r in rr_:
                    if (r.get("film"), r.get("confidence")) not in race_ or r.get("kind") not in ("barrier", "edge"):
                        continue
                    if src_ == "temp" and (r["kind"] != "edge" or r["value"] != "barrier_temp"):
                        continue
                    a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                    for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                        for c10 in range(max(0, int(a // 10)), min(n10, int(np.ceil(b / 10)))):
                            if min(b, c10 * 10 + 10) - max(a, c10 * 10) < 5.0:
                                continue
                            sb_m = BARRIER_BACK_M.get(str(r.get("setback") or "").strip(), setback_m(r.get("setback"), 0.25))
                            if src_ == "typed":
                                typed_cells.add((side, c10))
                                if r["value"] not in ("none", "unclear", "padding", "tyre_stack"):
                                    typed_back[(side, c10)] = max(typed_back.get((side, c10), 0.0), sb_m)
                            else:
                                temp_back[(side, c10)] = max(temp_back.get((side, c10), 0.0), sb_m)
            for key_, cur in list(best.items()):
                if best_film.get(key_) != "video_car2022" or SURVEY_EDGE.get(cur[1]) is None:
                    continue
                bk_ = typed_back.get(key_) if key_ in typed_cells else temp_back.get(key_)
                if bk_ is None or setback_m(cur[3], 1.0) >= bk_ + floor_m:
                    continue
                best[key_] = (cur[0], cur[1], cur[2], setback_class(bk_ + floor_m), *cur[4:])
                n_flc += 1
        self.stats["barrier_backing_floor_cells"] = n_flc
        # the permanent edge stands behind a race barrier a reviewer measured off the road in the film
        # (config/dressing.yaml race_day.survey_barriers.setback_fixes): no film row puts it nearer than that barrier
        # (12 Dec, review-v16t 6: the 2023 film at 744.1 s has the blue barrier 3-5 m off at 36,692-36,756 R in front
        # of the bungalow gardens, and at 763.5 s 5+ m off on a grass strip at 37,709-37,744 R; the 2025 film's hedge
        # at 1 m and a brick wall inferred at 2 m from the next row held both barriers at 1.4 m). Only at the fixes: a
        # lap-wide rule would move edges the barrier rows measured from the lane line (Braddan, 2,700-2,820 m L).
        # SEEN: the barrier's set-back; ESTIMATED: the edge behind it stands at that set-back.
        n_back = 0
        dpath = self.root / "config/dressing.yaml"
        fixes_ = ((((yaml.safe_load(dpath.read_text(encoding="utf-8")) or {}).get("race_day") or {}).get("survey_barriers")
                   or {}).get("setback_fixes") or []) if dpath.exists() and self.c.get("edge_behind_barrier_fix", True) else []
        for f_ in fixes_:
            sb_ = str(f_["setback"])
            for side in ("L", "R") if f_["side"] == "B" else (f_["side"],):
                for c10 in range(max(0, int(float(f_["from_m"]) // 10)), min(n10, int(np.ceil(float(f_["to_m"]) / 10)))):
                    if min(float(f_["to_m"]), c10 * 10 + 10) - max(float(f_["from_m"]), c10 * 10) < 5.0:
                        continue                    # the fix covers under half the cell
                    cur = best.get((side, c10))
                    if cur is None or SURVEY_EDGE.get(cur[1]) is None or cur[0] >= 5 or \
                            setback_m(cur[3], 1.0) >= setback_m(sb_, 1.0):
                        continue                    # nothing drawn, or the 2023 film's best reading saw the edge itself
                    best[(side, c10)] = (cur[0], cur[1], cur[2], sb_, *cur[4:])
                    n_back += 1
        self.stats["survey_edge_behind_film_barrier_cells"] = n_back
        # scenery.survey_edge_fixes: a reviewer's reading of a frame replaces the edge the rows gave these cells (0.20.0,
        # Governor's Bridge: the 2023 film's hedge bank ran on round the inside of the hairpin, and a low-confidence 2025
        # wall was inferred behind the dip's race boards). value from SURVEY_EDGE (an open value draws nothing and keeps
        # the fill rules off); stations as the survey's. Delete an entry = the rows' edge again.
        n_fix = 0
        # scenery.survey_fix_exact_ends (0.35.0, review-v0.34.0 section 2: Kirk Michael 23,140 L): a fix (or a frame-height
        # row below) claims every 10 m cell it touches, so a fix ending at 23,146 kept the film's rubble wall out of
        # 23,146-23,150 (the wall began 4 m late). With this on, the stations of a touched cell that no fix covers keep the
        # edge the survey row that won the cell gives them, where that row reaches them; elsewhere (the rows gave the cell
        # nothing, or their row starts further on) the fix's claim stands as before. false = as 0.34.0 (whole cells).
        exact_ = bool(self.c.get("survey_fix_exact_ends", False))
        best_base_ = dict(best)
        claims_ = {}                        # (side, 10 m cell) -> [(from, to, tuple)], in the order drawn (last wins)
        # T-122 (scenery.fences_t122 shape, bray_wall): the films' fence shapes and the Bray brick wall, as fix entries after
        # the config's own (later claims win); [] with them off
        for f_ in (self.c.get("survey_edge_fixes") or []) + fences_t122.edge_fixes(self.c) + edge_heights.edge_fixes(self.c) + \
                edge_kinds.edge_fixes(self.c) + edges_open.edge_fixes(self.c) + hedge_bodies.edge_fixes(self.c):
            # (T-140, scenery.hedge_bodies_t140.fixes: hedges the films show otherwise, after T-136's)
            # (T-136, scenery.edges_open_t136.fixes: the QA's too-open places and edge kinds, after T-131's; [] when off)
            if not fix_on(self.c, f_) or f_.get("value") not in SURVEY_EDGE:
                continue
            for side in ("L", "R") if f_["side"] == "B" else (f_["side"],):
                for c10 in range(max(0, int(float(f_["from_m"]) // 10)), min(n10, int(np.ceil(float(f_["to_m"]) / 10)))):
                    # rail: a railing on the fix's wall, as the survey rows' "look|TOP" (Braddan Bridge right, review-v0.28.0
                    # finding 3: galvanised tubular rails and mesh, "metal_grey+V|TOP"); none by default
                    # notes (15 Dec, 2022 road-car film pass): what grows on a fix's bank, hedge or rock face, read as a survey
                    # row's note (verdure.traits; Glen Helen's rock cutting under ferns and moss); none = no traits, as before
                    tr_fix = verdure.traits(f_["value"], f_["notes"]) if f_.get("notes") and self.c.get("film_verdure", True) \
                        and f_["value"] in ("sod_bank", "hedge_bank", "hedge", "rock_cutting") else ""
                    best[(side, c10)] = (6, f_["value"], f_.get("height", ""), str(f_.get("setback", "")), f_.get("top", ""),
                                         str(f_.get("rail", "")), tr_fix)
                    claims_.setdefault((side, c10), []).append((float(f_["from_m"]), float(f_["to_m"]), best[(side, c10)]))
                    cell_note[(side, c10)] = f_.get("why", "")
                    if f_.get("wall_behind") and self.c.get("survey_edge_wall_behind", True):
                        cell_behind[(side, c10)] = f_["wall_behind"]
                    else:
                        cell_behind.pop((side, c10), None)
                    n_fix += 1
        self.stats["survey_edge_fix_cells"] = n_fix
        # data/edge_heights_film.csv (review-v0.27.0 finding 5): tall edges that enclose the road, their height read off a
        # film frame (the rider for scale), where the survey's class drew them too low: "high" is open-ended (over 1.5 m)
        # and manx_banks.classes draws it 1.8-1.9 m; Handley's 2023 note said "about 2 m" where the wall is about 3 m. Each
        # row replaces the edge the survey rows gave its cells, as a survey_edge_fixes entry, at height_m (top: the wall-top
        # flags, e.g. "h" a hedge behind the wall to hedge_total_m, "f" a close-board fence on the wall). tools/film_check.py
        # checks the built height against the same rows. scenery.film_edge_heights: false = as 0.27.0.
        n_fh = 0
        fh_path = getattr(self, "work", self.root) / "data/edge_heights_film.csv"
        if self.c.get("film_edge_heights", True) and fh_path.exists():
            for f_ in csv.DictReader(fh_path.open(encoding="utf-8")):
                if str(f_.get("enabled") or "true").strip().lower() == "false" or f_.get("value") not in SURVEY_EDGE:
                    continue
                # switch (15 Dec, mountain faces pass): a row naming a scenery switch is drawn only while it is on
                # (scenery.film_hedge_heights_v2: the hedges found lower than the films lap-wide)
                # "!key": the row is drawn only while scenery.key is off (the old reading a switch replaces; Handley's);
                # "a&b": both (switch_on)
                if not switch_on(self.c, f_.get("switch")):
                    continue
                top_ = (f_.get("top") or "").strip()
                if (f_.get("hedge_total_m") or "").strip():
                    top_ += "~%.1f~" % float(f_["hedge_total_m"])
                top_ += "@%.1f@" % float(f_["height_m"])
                if (self.c.get("film_edge_taper") or {}).get("enabled", False):
                    top_ += "^"                 # tapered into its neighbours at each end (film_edge_taper)
                    if (self.c.get("film_edge_taper") or {}).get("row_ramps", True) and (f_.get("ramp_in_m") or "").strip():
                        # a row's own ramp in (review-v0.31.0 finding 5: Handley's wall rises out of the bank over about
                        # 25 m, 2023 398.9-399.4 s, where the 6 m ramp stood a lone slab): length m, start height m
                        top_ += "%%%.1f,%.2f%%" % (float(f_["ramp_in_m"]), float(f_.get("ramp_in_h_m") or 0.0))
                if (self.c.get("retaining_backfill") or {}).get("enabled", False) and (f_.get("backfill_m") or "").strip():
                    # a retaining wall with its garden or bank filled to its top behind it (scenery.retaining_backfill;
                    # data/edge_heights_film.csv backfill_m: the fill's level depth behind the wall)
                    top_ += "=%.1f=" % float(f_["backfill_m"])
                tr_fh = ""
                if self.c.get("film_edge_heights_look", True) and (f_.get("look") or "").strip() == "basis" and \
                        f_["value"] in ("sod_bank", "hedge_bank", "hedge", "rock_cutting"):
                    # scenery.film_edge_heights_look (fix pass 0.33, 59,400-59,482 R): the row's look (clipped or ragged,
                    # stone face, growth) read from its basis, as a survey row's from its note; the rows drew with no
                    # traits, an unclipped lumpy hedge that read as a mossy rock bank in front of the glazed block
                    tr_fh = verdure.traits(f_["value"], f_.get("basis") or "")
                for side in ("L", "R") if f_["side"] == "B" else (f_["side"],):
                    for c10 in range(max(0, int(float(f_["from_m"]) // 10)), min(n10, int(np.ceil(float(f_["to_m"]) / 10)))):
                        best[(side, c10)] = (6, f_["value"], "high", str(f_.get("setback") or "1"), top_, "", tr_fh)
                        claims_.setdefault((side, c10), []).append((float(f_["from_m"]), float(f_["to_m"]), best[(side, c10)]))
                        cell_note[(side, c10)] = f_.get("notes", "")
                        cell_behind.pop((side, c10), None)
                        n_fh += 1
        self.stats["film_edge_height_cells"] = n_fh
        # T-133 wooded_banks (pipeline/hedge_forms.py): a tall edge the films show set back behind a grass verge (and its
        # look read from their notes), its height and kind as the rows above gave it
        self.stats["hedge_forms_t133_wooded_cells"] = hedge_forms.apply_wooded(best, claims_, n10, verdure.traits,
                                                                                bool(self.c.get("film_verdure", True)))
        step = float(np.median(np.diff(self.st)))
        every = max(1, int(round(2.0 / step)))
        cell = (st0 // 10).astype(int)
        gone = [(float(a_), float(b_)) for a_, b_, *_ in (self.c.get("fences_removed") or [])]
        removed_within = float(self.c.get("fences_removed_within_m", 4.0))
        # a footprint a hand row removed (film_style _skip) is not drawn and blocks no edge (review-v0.24.0 finding 1:
        # Kirk Michael 312edf9d, on the road edge, had dropped the bank and the blue house's front wall in front of it)
        btree = shapely.STRtree([self._standing(i, g) for i, (_, g) in enumerate(self.buildings)]) if self.buildings else None
        drawn = {"L": 0.0, "R": 0.0}
        opened = {"L": 0.0, "R": 0.0}
        for col, side, sg in ((0, "L", 1.0), (1, "R", -1.0)):
            got = [best.get((side, c10)) for c10 in range(n10)]
            val = np.array([g[1] if g else "" for g in got], dtype=object)[cell]
            hcl = np.array([g[2] if g else "" for g in got], dtype=object)[cell]
            sbk = np.array([g[3] if g else "" for g in got], dtype=object)[cell]
            tfc = np.array([g[4] if g else "" for g in got], dtype=object)[cell]
            rlc = np.array([g[5] if g and len(g) > 5 else "" for g in got], dtype=object)[cell]
            trc = np.array([g[6] if g and len(g) > 6 else "" for g in got], dtype=object)[cell]
            if exact_:
                # survey_fix_exact_ends: per station in the cells a fix covers only in part (see above)
                for (sd_, c10), cl_ in claims_.items():
                    if sd_ != side or all(lo_ <= c10 * 10 and hi_ >= c10 * 10 + 10 for lo_, hi_, _ in cl_):
                        continue
                    for i_ in np.nonzero(cell == c10)[0]:
                        s_ = float(st0[i_])
                        t_ = next((t for lo_, hi_, t in reversed(cl_) if lo_ <= s_ < hi_), None)
                        if t_ is None:
                            t_ = best_base_.get((side, c10))
                            sp_ = best_span.get((side, c10))
                            if t_ is None or sp_ is None or not (sp_[0] <= s_ < sp_[1]):
                                # the rows gave the cell nothing, or the row that won it does not reach this station
                                # (Sulby 32,250-32,253 R: the wall row starts at 32,253): the fix's claim stands
                                continue
                            self.stats["survey_fix_exact_ends_m"] = self.stats.get("survey_fix_exact_ends_m", 0.0) + step
                        val[i_], hcl[i_], sbk[i_], tfc[i_] = t_[1], t_[2], t_[3], t_[4]
                        rlc[i_] = t_[5] if len(t_) > 5 else ""
                        trc[i_] = t_[6] if len(t_) > 6 else ""
            # scenery.ivy_face.stone_base (15 Dec): a low stone face under an ivy face where the frames show it (data/
            # ivy_stone_base.csv); "#h#" in the flags, per sample, so a run splits where the stone starts and ends
            for a_, b_, bh_ in self._ivy_stone_rows(side):
                for i_ in np.nonzero((st0 >= a_) & (st0 < b_))[0]:
                    tfc[i_] = tfc[i_] + "#%.2f#" % bh_
            # scenery.front_garden_walls: a reviewer's piece-by-piece reading of front garden walls replaces the survey's
            # one run there, to the metre (cells are 10 m); _front_garden_walls draws them
            for r_ in (self.c.get("front_garden_walls") or {}).get("runs") or [] \
                    if (self.c.get("front_garden_walls") or {}).get("enabled", False) else []:
                if r_.get("side") == side and fix_on(self.c, r_):        # `switch: key` (landmark pass F)
                    val[(st0 >= float(r_["from_m"])) & (st0 < float(r_["to_m"]))] = "pavement_only"
            for p_ in self._wall_steps_places():
                if p_["side"] == side:                   # scenery.wall_steps: drawn by _wall_steps, to the metre
                    val[(st0 >= float(p_["from_m"])) & (st0 < float(p_["to_m"]))] = "pavement_only"
            known = val != ""
            self.surveyed[:, col] = known & np.array([SURVEY_EDGE.get(v) is None for v in val])
            opened[side] = float(self.surveyed[:, col].sum() * step)
            gap = np.zeros(len(st0), bool)
            for a_, b_, *_ in gaps.get(side, []):
                gap |= (st0 >= a_) & (st0 <= b_)
            # T-136 (scenery.edges_open_t136.fence_through): a moor fence set back 5+ m runs on behind a lay-by the film
            # saw (51,434-51,484 L); the opening cuts the edges at the road, not that fence. [] / off: as lap 0.40.23
            gap &= ~edges_open.fence_through(self.c, side, st0, val, sbk)
            if "survey_gap" not in self.__dict__:
                self.survey_gap = np.zeros((len(st0), 2), bool)   # the films' openings (T-084: no fence closes them)
            self.survey_gap[:, col] = gap
            solid_near = np.array([SURVEY_EDGE.get(v) is not None and SURVEY_EDGE[v][0] in ("stone_wall", "wall_house", "wall_brick", "bank", "hedge", "rock")
                                   for v in val]) & np.array([setback_m(b_, 9.0) <= 2.5 for b_ in sbk])
            through = self.lined_soft[:, col] & solid_near if self.c.get("film_edge_before_mapped_fence", True) else np.zeros(len(st0), bool)
            if self.c.get("film_bank_before_mapped_wall", True):
                # a bank the film sees at the road (setback 0-2) is drawn in front of a mapped wall or hedge standing
                # 3-8 m back: the wall runs along the top or behind it (12 Dec, below Kate's 54,610-54,650 left: the
                # 2023 film, high confidence, "gorse and heather bank"; the mapped wall 3.6-7.9 m back blocked 40 m
                # of it once the ease brought the road 2 m nearer; also the Gooseneck 42.4-42.7 km and 54.1 km left)
                bank_near = solid_near & np.array([SURVEY_EDGE.get(v) is not None and SURVEY_EDGE[v][0] in ("bank", "rock")
                                                   for v in val])
                through |= self.lined_back[:, col] & bank_near
            self.stats.setdefault("survey_through_mapped_fence_m", {})[side] = int((through & known & ~gap).sum() * step)
            # the pit strip keeps its own side clear; the far side of the road there is ordinary roadside (accuracy
            # pass, 12 Dec: the cemetery wall and boards on the right of the start straight were never drawn)
            pit_ = self.pit_rows if col == getattr(self, "pit_side", 0) else np.zeros(len(st0), bool)
            ok = known & ~pit_ & ~jm[:, col] & ~(self.lined[:, col] & ~through) & ~self.surveyed[:, col] & ~gap
            if not hasattr(self, "survey_solid"):
                self.survey_solid = np.zeros((len(st0), 2), bool)
            self.survey_solid[:, col] = ok & solid_near        # the film's own wall, bank or hedge near the road is drawn here
            want = known & ~self.surveyed[:, col]
            self.stats.setdefault("survey_blocked_km", {})[side] = {
                "wanted": round(float(want.sum()) * step / 1000, 1),
                "pit": round(float((want & pit_).sum()) * step / 1000, 1),
                "mouth": round(float((want & jm[:, col]).sum()) * step / 1000, 1),
                "lined": round(float((want & self.lined[:, col]).sum()) * step / 1000, 1),
                "opening": round(float((want & gap).sum()) * step / 1000, 1)}
            # one run per stretch of the same edge, height class and setback. The traits' rock and canopy codes (0.36) do
            # not split a run: the run takes its first sample's (as every trait), so the runs, and everything seeded per
            # run (hedgerow trees, tufts), stay as 0.35's (no added cut-out cost from re-seeded trees)
            key = np.array([f"{v}|{h}|{b}|{t_}|{rl}|{'|'.join(str(tc).split('|')[:4])}" for v, h, b, t_, rl, tc in
                            zip(val, hcl, sbk, tfc, rlc, trc)], dtype=object)
            brk = np.r_[True, key[1:] != key[:-1]]
            grp = np.cumsum(brk)
            join_ = bool(self.c.get("survey_slivers_join", False))
            for run in _runs(ok):
                if join_:
                    # scenery.survey_slivers_join (0.35.1): a piece under 4 m that differs from the piece beside it only in
                    # its flags (same edge and set-back) is drawn as part of that piece, the longer one first
                    pcs = [run[grp[run] == g] for g in np.unique(grp[run])]
                    for k_, pc in enumerate(pcs):
                        if len(pc) * step >= 4.0:
                            continue
                        nbs = sorted([pcs[j_] for j_ in (k_ - 1, k_ + 1) if 0 <= j_ < len(pcs)], key=len, reverse=True)
                        for nb in nbs:
                            j0 = nb[0]
                            if len(nb) * step >= 4.0 and val[j0] == val[pc[0]] and sbk[j0] == sbk[pc[0]]:
                                val[pc], hcl[pc], sbk[pc], tfc[pc], rlc[pc], trc[pc] = \
                                    val[j0], hcl[j0], sbk[j0], tfc[j0], rlc[j0], trc[j0]
                                grp[pc] = grp[j0]
                                self.stats["survey_slivers_joined_m"] = round(
                                    self.stats.get("survey_slivers_joined_m", 0.0) + len(pc) * step, 1)
                                break
                for g in np.unique(grp[run]):
                    sub = run[grp[run] == g]
                    if len(sub) * step < 4.0:
                        continue
                    mat, hs, w = SURVEY_EDGE[val[sub[0]]]
                    ci_ = {"low": 0, "mid": 1, "high": 2}.get(hcl[sub[0]], 1)
                    h = hs[ci_]
                    # heights by survey class from config (scenery.survey_heights; review-v16v 4, 13 Dec): the middle of
                    # each class, varied per run, as the eye sees it (a hedge's leafy fringe counted in). SEEN: the class
                    # per row; ESTIMATED: where in the class each run stands.
                    sh_cfg = self.c.get("survey_heights") or {}
                    sh_on = bool(sh_cfg.get("enabled", False))
                    # Manx banks (capture review 0.19.2 WP1): hedge heights from the films, the bank and its ragged top
                    # drawn by _wall (self._manx); not in the skipped stretches (the Mountain walls work)
                    mb_ = self.c.get("manx_banks") or {}
                    st_mid_ = float(self.st[sub[len(sub) // 2]])
                    self._manx = bool(mb_.get("enabled")) and not any(a_ <= st_mid_ <= b_ for a_, b_ in mb_.get("skip_m", []))
                    note_ = cell_note.get((side, int(cell[sub[0]])), "")
                    # the bank's form from the film's class and note (review-v0.21.0 1: the gappy gorse-topped form
                    # went on every hedge bank, cutting through the tall dense hedges the films show)
                    self._manx_form = self._manx_form_of(val[sub[0]], hcl[sub[0]], note_, tfc[sub[0]]) if self._manx else ""
                    if self._manx_form and val[sub[0]] in ("hedge", "hedge_bank", "sod_bank"):
                        self._log_manx_form(side, sub, val[sub[0]], hcl[sub[0]], note_, step)
                    if sh_on:
                        tab_ = (sh_cfg.get("classes") or {}).get(val[sub[0]])
                        if self._manx_form == "gorse" and (mb_.get("classes") or {}).get(val[sub[0]]):
                            tab_ = mb_["classes"][val[sub[0]]]
                        if tab_:
                            h = float(tab_[ci_])
                        vary_ = float(sh_cfg.get("vary", 0.0))
                        if vary_ > 0:
                            h *= 1.0 + rng_for(("survey_h", side, int(cell[sub[0]]))).uniform(-vary_, vary_)
                    self._edge_traits = trc[sub[0]] or None      # read by _wall for this run's bank, hedge and growth
                    if self._edge_traits and len(sub) > 1:
                        # the rock and canopy codes (0.36) do not split runs: the run takes the codes most of it has
                        f6_ = [(str(trc[i_]).split("|") + ["", "", "", "", "", ""])[4:6] for i_ in sub]
                        rk_ = max(set(f_[0] for f_ in f6_), key=lambda c_: sum(f_[0] == c_ for f_ in f6_))
                        cn_ = "1" if sum(f_[1] == "1" for f_ in f6_) * 2 >= len(f6_) else "0"
                        self._edge_traits = "|".join((str(self._edge_traits).split("|") + ["", "", "", ""])[:4] + [rk_, cn_])
                    self._edge_note = note_                       # read by _near_wall for the coping (item 3)
                    mh_ = re.search(r"@([\d.]+)@", tfc[sub[0]])
                    self._frame_h = bool(mh_)                    # read by _wall: a frame height is not capped
                    if mh_:
                        h = float(mh_.group(1))
                        self.stats["survey_height_from_note_m"] = self.stats.get("survey_height_from_note_m", 0) + int(len(sub) * step)
                    self._tall_r2 = False
                    tl_r2 = hedges_r2.part(self.c, "tall_hedges")
                    if tl_r2 is not None and sh_on:
                        # hedges round 2 (T-058): a tall, overgrown or tree-grown hedge (class high, the note's words; a
                        # best row with no note takes the other films' notes for the cell) at tall_hedges.height_m, not
                        # the class's 2.3-2.4 m. SEEN 2023 / 2022 car frames at 1,550 L, 10,915 R, 18,520 R, 20,080 R,
                        # 24,810 R, 28,845 L: 2.7-3.5 m of leaves; 6,576 R, 33,440 R, 56,400 R (no word, trees behind,
                        # gorse) 1.5-2.5 m and kept (docs/hedges.md round 2). ESTIMATED: the height. Not capped by
                        # hedge_max_m (the cap made the extra height trees). false = as round 1.
                        nt_r2 = note_ if note_.strip() else hedges_r2.cell_notes(
                            Path(getattr(self, "work", self.root)) / "data/roadside_survey.csv").get((side, int(cell[sub[0]])), "")
                        h2_ = hedges_r2.tall_height(tl_r2, val[sub[0]], hcl[sub[0]], nt_r2, self._manx_form,
                                                    bool(mh_) or bool(NOTE_HEIGHT.search(nt_r2)))
                        if h2_ is not None:
                            vary_ = float(sh_cfg.get("vary", 0.0))
                            h = h2_ * (1.0 + (rng_for(("survey_h", side, int(cell[sub[0]]))).uniform(-vary_, vary_) if vary_ > 0 else 0.0))
                            self._tall_r2 = True
                            self.stats["hedges_r2_tall_m"] = self.stats.get("hedges_r2_tall_m", 0) + int(len(sub) * step)
                    if sh_on and edge_heights.settings(self.c) is not None:
                        # T-128 (scenery.edge_heights_t128): a class-high film hedge the other films read lower, a clipped
                        # one, or one made tall by the word "trees" alone, at a lower height (pipeline/edge_heights.py)
                        cs_ = sorted(set(int(cell[i_]) for i_ in sub))
                        eh_ = edge_heights.run_height(
                            self.c, Path(getattr(self, "work", self.root)) / "data/roadside_survey.csv", side, cs_,
                            [None if (got[c_] or (0,))[0] >= 6 else best_film.get((side, c_)) for c_ in cs_],
                            val[sub[0]], hcl[sub[0]], nt_r2 if self._tall_r2 else note_, tfc[sub[0]], h, bool(mh_),
                            self._tall_r2, float(((sh_cfg.get("classes") or {}).get(val[sub[0]]) or SURVEY_EDGE[val[sub[0]]][1])[ci_]),
                            strip=hedges_r2.strip_placed)
                        if eh_ is not None:
                            h, self._tall_r2 = eh_[0], False
                            self.stats["t128_" + eh_[1] + "_m"] = self.stats.get("t128_" + eh_[1] + "_m", 0) + int(len(sub) * step)
                    # T-131 (scenery.edge_kinds_t131): a hedge on or behind a wall, bank or fence that only this row's note
                    # puts there, the other films reading the edge bare, is drawn as a low growth (pipeline/edge_kinds.py)
                    cs_k = sorted(set(int(cell[i_]) for i_ in sub))
                    self._t131_low = edge_kinds.contested_top(
                        self.c, Path(getattr(self, "work", self.root)) / "data/roadside_survey.csv", side, cs_k,
                        [None if (got[c_] or (0,))[0] >= 6 else best_film.get((side, c_)) for c_ in cs_k],
                        val[sub[0]], note_, tfc[sub[0]])
                    if self._t131_low:
                        self.stats["t131_low_top_m"] = self.stats.get("t131_low_top_m", 0) + int(len(sub) * step)
                    self._ivy_face =self._ivy_face_of(val[sub[0]], note_, h)     # read by _wall: an ivy face, no bank
                    mib_ = re.search(r"#([\d.]+)#", tfc[sub[0]])
                    self._ivy_base = float(mib_.group(1)) if (self._ivy_face and mib_) else 0.0   # read by _wall
                    if self._ivy_face:
                        self.stats["ivy_face_m"] = self.stats.get("ivy_face_m", 0) + int(len(sub) * step)
                    # a retaining wall (scenery.retaining_walls, 14 Dec; review-v0.20.0 6.3): a low wall holding up the
                    # bank behind it, the grass rising straight off its top, not a free-standing wall with level ground
                    # behind. Where the film note says so (and is not a gabion), or a reviewer's cell list; drawn as the
                    # wall at wall_h_m and a cut slope (moor bank) from its top. enabled: false = as 0.21.0.
                    ret_ = False
                    rw_ = self.c.get("retaining_walls") or {}
                    if rw_.get("enabled", False) and mat == "stone_wall":
                        s_mid_ = float(self.st[sub[len(sub) // 2]])
                        in_ = any(float(a_) <= s_mid_ <= float(b_) for a_, b_ in rw_.get("within_m", [[0, 1e9]]))
                        hit_ = re.search(rw_.get("match", "retaining"), note_, re.I) and \
                            not re.search(rw_.get("not_match", "gabion|wire[- ]basket"), note_, re.I)
                        fx_ = any(f_.get("enabled", True) and f_["side"] == side and float(f_["from_m"]) <= s_mid_ <= float(f_["to_m"])
                                  for f_ in rw_.get("cells") or [])
                        ret_ = bool(in_ and hit_) or fx_
                    if ret_:
                        h = min(h, float(rw_.get("wall_h_m", 0.75)))
                    h_total_ = None
                    # T-049 (scenery.conker_bank_neat_t049): a survey_edge_fixes top "N" draws the bank neat: its loose
                    # plant cards left off, the stone face full, the hedge on its top clipped to the "~x~" total and the
                    # fence's posts at post_top_m. Off (or no "N"): the bank as the other tops draw it
                    nb_cfg_ = self.c.get("conker_bank_neat_t049") or {}
                    neat_ = dict(nb_cfg_) if ("N" in tfc[sub[0]] and mat == "bank" and isinstance(nb_cfg_, dict)
                                             and nb_cfg_.get("enabled", False)) else None
                    if "Z" in tfc[sub[0]] and mh_ and mat == "bank":
                        # the note's height is the bank and its hedge together (scenery.hedge_bank_note_total): the bank
                        # takes 0.55 of it, the hedge on its top the rest (ESTIMATED split; SEEN total)
                        h_total_ = h
                        h = 0.55 * h_total_
                        self.stats["hedge_bank_note_total_m"] = self.stats.get("hedge_bank_note_total_m", 0) + int(len(sub) * step)
                    hlog_ = self.stats.setdefault("survey_heights", {}).setdefault(f"{val[sub[0]]}:{hcl[sub[0]] or '-'}", [0, 0.0])
                    hlog_[0] += int(len(sub) * step)
                    hlog_[1] += float(h) * len(sub) * step       # length-weighted; turned into a mean after the loop
                    fringe_ = None
                    if sh_on and mat == "hedge" and self.c.get("leaf_cards", True):
                        # the fringe card on top of a hedge shows above its body (half cover about 0.3 m above an unclipped
                        # hedge's top, 0.04 m above a clipped one: textures.hedge_edge at the sinks in _wall): the body is
                        # drawn that much lower, so the hedge as seen stands at the class height
                        fr_ = sh_cfg.get("hedge_fringe_rise_m") or {"clipped": 0.05, "other": 0.3}
                        style_ = verdure.decode(trc[sub[0]] or None)["style"] if self.c.get("film_verdure", True) else "-"
                        fringe_ = min(float(fr_.get("clipped" if style_ == "c" else "other", 0.3)),
                                      float(sh_cfg.get("hedge_fringe_share", 0.3)) * h)
                        h = h - fringe_
                    self._wall_tint = None
                    if "U" in tfc[sub[0]]:
                        import styles as _styles
                        mat = "wall_white"
                        # wall_white's albedo (214, 212, 204) tinted to the house's paint (bld_render 236 x render_blue)
                        self._wall_tint = tuple(float(c_) * 236.0 / w_ for c_, w_ in zip(_styles.FAMILY_ONLY["render_blue"], (214.0, 212.0, 204.0)))
                        self.stats["survey_blue_wall_m"] = self.stats.get("survey_blue_wall_m", 0) + int(len(sub) * step)
                    if "W" in tfc[sub[0]]:
                        mat = "wall_white"
                        self.stats["survey_white_wall_m"] = self.stats.get("survey_white_wall_m", 0) + int(len(sub) * step)
                    if "D" in tfc[sub[0]] and mat == "fence":
                        # T-066: a dark-stained close-board timber fence (a survey_edge_fixes entry's top "D"; the Nook
                        # lane's right, SEEN 2023 onboard 1,230.6-1,231.8 s): drawn in the houses' dark timber cladding
                        # (bld_timber, the timber_dark family), which takes vertex colour; the fence board is a kit
                        # material without it, so a tint on it does not show (config/materials.yaml group_members)
                        mat = "bld_timber"
                        self._wall_tint = DARK_TIMBER_TINT
                        self.stats["survey_dark_fence_m"] = self.stats.get("survey_dark_fence_m", 0) + int(len(sub) * step)
                    if mat == "fence" and ("Y" in tfc[sub[0]] or "E" in tfc[sub[0]]):
                        # T-122 (scenery.fences_t122 grey_fence, stained_fence): the close-board in the films' silver-grey
                        # (fence_grey) or red-brown stain (fence_stained); config/materials.yaml block fences_t122
                        mat = fences_t122.fence_material(self.c, mat, tfc[sub[0]])
                        if mat != "fence":
                            self.stats["t122_" + mat + "_m"] = self.stats.get("t122_" + mat + "_m", 0) + int(len(sub) * step)
                    if mat == "bank":
                        w = max(w, 1.25 * h)        # a tall bank is a wide one: at 1.6 m wide a 1.8 m bank stood as a slab
                    if "B" in tfc[sub[0]]:
                        mat, h, w = "barrier_red_white", min(h, 1.0), 0.4
                    if mat == "rock":
                        w = max(w, 0.6 * h)         # a cutting leans back: its top stands 0.2 x height behind its foot (ESTIMATED)
                    back = setback_m(sbk[sub[0]], 1.0)
                    if mat == "fence_wire" and back <= removed_within and \
                            any(a_ <= float(self.st[sub[len(sub) // 2]]) <= b_ for a_, b_ in gone):
                        continue                    # Mountain Mile: the roadside fence went in 2023 (2025 film)
                    taper_ = None
                    ft_ = self.c.get("film_edge_taper") or {}
                    if "^" in tfc[sub[0]] and ft_.get("enabled", False):
                        # film_edge_taper (review-v0.29.0 finding 5): a height read off a frame ends in a ramp to the
                        # height of the edge beside it, not a vertical step (Handley's wall end, Ballacrye's hedge 1.2 ->
                        # 3 m in one cell). ESTIMATED: the ramp's length; the neighbour's height from its class or note.
                        def nb_h_(c_):
                            g_ = got[c_] if 0 <= c_ < n10 else None
                            if not g_ or SURVEY_EDGE.get(g_[1]) is None:
                                return 0.0
                            m_ = re.search(r"@([\d.]+)@", g_[4] or "")
                            if m_:
                                return float(m_.group(1))
                            ci2_ = {"low": 0, "mid": 1, "high": 2}.get(g_[2], 1)
                            tab2_ = (sh_cfg.get("classes") or {}).get(g_[1]) if sh_on else None
                            return float(tab2_[ci2_]) if tab2_ else float(SURVEY_EDGE[g_[1]][1][ci2_])
                        r0_ = float(np.clip(nb_h_(int(cell[sub[0]]) - 1) / max(h, 0.1), float(ft_.get("min_share", 0.2)), 1.0))
                        r1_ = float(np.clip(nb_h_(int(cell[sub[-1]]) + 1) / max(h, 0.1), float(ft_.get("min_share", 0.2)), 1.0))
                        if mat in tuple(ft_.get("opening_square", ())):
                            # review-v0.31.0 height misses (May Hill 38,556-38,584 R, 2023 789.5 s): a built wall ends square
                            # at an opening (a side road's mouth, a gate), as the frame shows, not in a ramp to the ground
                            if nb_h_(int(cell[sub[0]]) - 1) <= 0.0:
                                r0_ = 1.0
                            if nb_h_(int(cell[sub[-1]]) + 1) <= 0.0:
                                r1_ = 1.0
                        L0_ = L1_ = float(ft_.get("length_m", 6.0))
                        m_ri = re.search(r"%([\d.]+),([\d.]+)%", tfc[sub[0]])
                        if m_ri:                    # the row's own ramp in (data/edge_heights_film.csv ramp_in_m)
                            L0_ = float(m_ri.group(1))
                            r0_ = float(np.clip(float(m_ri.group(2)) / max(h, 0.1), 0.0, 1.0))
                        taper_ = (r0_, r1_, L0_, L1_)
                        self.stats["film_edge_tapers"] = self.stats.get("film_edge_tapers", 0) + 1
                    # ---- T-007 wall_end_under_hedge (scenery.wall_end_under_hedge) ----
                    weh_ = self.c.get("wall_end_under_hedge") or {}
                    n_we_ = 0
                    if weh_.get("enabled", False) and val[sub[0]] in tuple(weh_.get("walls", ("stone_wall",))):
                        taper_, n_we_ = wall_end_taper(weh_, taper_, got, n10, int(cell[sub[0]]), int(cell[sub[-1]]))
                        if n_we_:
                            self.stats["wall_end_under_hedge_ends"] = self.stats.get("wall_end_under_hedge_ends", 0) + n_we_
                    # ---- end T-007 ----
                    k = sub[::every] if len(sub) > 2 * every else sub[[0, -1]]
                    # the foot clear of the road edge (a hedge on a bank is drawn on a wider bank: review-v16j,
                    # 5.5 km of bank foot was 0.1 m inside the edge), and behind a pavement where there is one
                    # the film decides what a hedge stands on (accuracy pass, 12 Dec: the build put a planed turf bank
                    # under a random share of every hedge; the 2023 film at 28.5-29.3 km shows hedges leafy to the
                    # verge where the survey says `hedge`, and a bank only where it says `hedge_bank`). SEEN per row.
                    film_bank = None
                    if mat == "hedge" and self.c.get("hedge_bank_from_film", True):
                        film_bank = val[sub[0]] == "hedge_bank"
                    foot = (max(w + 0.6, 1.4) if film_bank is not False else w) if mat == "hedge" else w
                    back = np.maximum(max(back, 0.15), np.where(self.pav[k, col], self.pw_at(k, col) + 0.15, 0.0))
                    o = self.half[k] + back + foot / 2
                    ip_ = getattr(self, "island_edge_pull", None)
                    if ip_ is not None and self.c.get("survey_edges_behind_islands", True):
                        # review-v0.31.0 (Braddan 2,620-2,640 R, a toothed wall top): where a road island pulled this
                        # edge in (road.islands), the wall or hedge stands behind the road's own edge, not the kerb's.
                        # false = as 0.32.0
                        o = o + ip_[k, col]
                    d = np.c_[self.pe[k] + sg * self.le[k] * o, self.pn[k] + sg * self.ln[k] * o]
                    if btree is not None:           # not through or behind a building nearer the road
                        e0 = np.c_[self.pe[k] + sg * self.le[k] * self.half[k], self.pn[k] + sg * self.ln[k] * self.half[k]]
                        hit = btree.query(shapely.linestrings(np.stack([e0, d], axis=1)), predicate="intersects")[0]
                        clear_ = np.ones(len(k), bool)
                        clear_[np.unique(hit)] = False
                        self.stats["survey_behind_building_m"] = self.stats.get("survey_behind_building_m", 0) + \
                            int((~clear_).sum() * every * step)
                    else:
                        clear_ = np.ones(len(k), bool)
                    cut_ = mat in ("bank", "rock") and bool(self.flavour(int(k[len(k) // 2])).get("cut_slope_banks"))
                    merge_ = cut_ and self.c.get("cut_slope_merge", True)
                    if mat == "bank" and self.c.get("bank_hillside_rule", True) and not merge_:
                        # a bank at the foot of rising ground is the hillside itself, not a free-standing bank in
                        # front of it (review-v16k 4d): where the ground 2 m behind the bank's back is already as
                        # high as its top, draw no bank (the terrain and the collision skirt are the edge there)
                        e0 = np.c_[self.pe[k] + sg * self.le[k] * self.half[k], self.pn[k] + sg * self.ln[k] * self.half[k]]
                        ob_ = o + foot / 2 + 2.0
                        bk = np.c_[self.pe[k] + sg * self.le[k] * ob_, self.pn[k] + sg * self.ln[k] * ob_]
                        # with survey heights a low bank is 0.6 m: the test keeps the old low bank's 0.9 m as its floor
                        # (13 Dec lap build: 210 m of film "grass bank" at 16.4-17.9 km and 8.0 km became hillside and
                        # went missing in the film check)
                        hmin_ = float(sh_cfg.get("bank_hillside_min_m", 0.9)) if sh_on else 0.0
                        hill = surface(bk[:, 0], bk[:, 1]) - surface(e0[:, 0], e0[:, 1]) >= 0.9 * max(h, hmin_)
                        self.stats["survey_bank_is_hillside_m"] = self.stats.get("survey_bank_is_hillside_m", 0) + \
                            int((hill & clear_).sum() * every * step)
                        clear_ &= ~hill
                    for run_ in _runs(clear_):
                        if len(run_) < 2:
                            continue
                        if cut_:
                            # open moor: the bank is the hillside cut back for the road (config/scenery_style.yaml); a
                            # rock cutting is the same slope with the rock showing at its foot (2023 film, 53.64 km)
                            job = (sg, k[run_], (self.half[k] + back + (ip_[k, col] if ip_ is not None and self.c.get("survey_edges_behind_islands", True) else 0.0))[run_] + 0.3, min(h, 3.2),  # T-061: behind a layout strip (island_edge_pull)
                                   tfc[sub[0]][:1] == "1" and self.c.get("fence_on_banks", True), mat == "rock")
                            if merge_:                  # drawn after the loop, as continuous strips (_cut_slopes_merged)
                                self.__dict__.setdefault("_cut_jobs", []).append(job)
                            else:
                                self._cut_slope(lay, job[1], sg, job[2], job[3], surface, P, fence=job[4], rock=job[5])
                            continue
                        dd = d[run_]
                        if ("T" in tfc[sub[0]] or "O" in tfc[sub[0]]) and self.c.get("survey_edge_trees", True):
                            # trees the film notes put at this edge (a third of the surveyed edge between Ballacraine and
                            # Ballaugh: "hedge and trees", "trees overhead"): a row of them just behind the edge, closer and
                            # taller where the note says they hang over the road. SEEN: that trees stand there; ESTIMATED:
                            # each tree's place, kind and size. Before, only one hedgerow tree every 20-70 m.
                            over = "O" in tfc[sub[0]]
                            kk = k[run_]
                            ot = o[run_] + (0.3 if over else foot / 2 + 0.8)
                            dt = np.c_[self.pe[kk] + sg * self.le[kk] * ot, self.pn[kk] + sg * self.ln[kk] * ot]
                            sa = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(dt, axis=0), axis=1))]
                            rr_t = rng_for(("survey_tree", round(float(dt[0, 0]), 1), round(float(dt[0, 1]), 1)))
                            lo_t, hi_t = self.c.get("survey_tree_every_m", [7.0, 14.0])
                            if over:
                                lo_t, hi_t = self.c.get("survey_tree_over_every_m", [5.0, 9.0])
                            # kinds, size and spacing from the note's own words ("ash trees", "large sycamores", "scattered
                            # hawthorn", "conifers"), else the stretch's mix (verdure.tree_mix; item 5, 12 Dec)
                            fv_ = self.c.get("film_verdure", True)
                            mix_t, size_t, gap_t = verdure.tree_mix(note_, self.flavour(int(kk[len(kk) // 2]))) if fv_ else ({}, 1.0, 1.0)
                            lo_t, hi_t = lo_t * gap_t, hi_t * gap_t
                            at_t = rr_t.uniform(0, hi_t)
                            while at_t < sa[-1]:
                                x_, y_ = float(np.interp(at_t, sa, dt[:, 0])), float(np.interp(at_t, sa, dt[:, 1]))
                                if self._open_run_at(x_, y_):         # scenery.open_runs (the edge note's trees: not here)
                                    self.stats["survey_edge_trees_open_runs"] = self.stats.get("survey_edge_trees_open_runs", 0) + 1
                                elif btree is None or not len(btree.query(Point(x_, y_).buffer(2.0), predicate="intersects")):
                                    if fv_:
                                        sp_t = verdure.pick(rr_t, mix_t)
                                        small_ = sp_t in ("hawthorn", "elder", "holly", "rowan")
                                        h_t = (rr_t.uniform(11.0, 16.0) if over and not small_ else rr_t.uniform(6.5, 11.0) if not small_
                                               else rr_t.uniform(4.5, 7.5)) * size_t
                                        self._tree(lay, x_, y_, float(surface(np.array([x_]), np.array([y_]))[0]), P, h=h_t,
                                                   species=sp_t, full=True, over=over and not small_)
                                    else:
                                        self._tree(lay, x_, y_, float(surface(np.array([x_]), np.array([y_]))[0]), P,
                                                   h=rr_t.uniform(8.0, 13.0) if over else rr_t.uniform(5.5, 9.5),
                                                   rad=rr_t.uniform(3.0, 4.5) if over else rr_t.uniform(2.0, 3.2),
                                                   species=str(rr_t.choice(["ash", "sycamore", "hawthorn", "oak", "beech", "elder", "holly"],
                                                                           p=[0.22, 0.22, 0.2, 0.12, 0.1, 0.08, 0.06])))
                                    self.stats["survey_edge_trees"] = self.stats.get("survey_edge_trees", 0) + 1
                                at_t += rr_t.uniform(lo_t, hi_t)
                        manx_s_ = getattr(self, "_manx_form", "") == "gorse" and (self.c.get("manx_banks") or {}).get("sod_bank_one_growth", True) \
                            and "S" in tfc[sub[0]] and self.c.get("film_verdure", True)
                        if mat == "bank" and ("G" in tfc[sub[0]] or "S" in tfc[sub[0]]) and self.c.get("survey_bank_growth", True) and not manx_s_:
                            if "G" in tfc[sub[0]] and neat_ is not None:
                                # T-049 neat bank: a clipped hedge on the bank's top to the frame's total (~x~), its fringe
                                # (clipped: fringe_m) inside that total, no loose cards or trees on it. SEEN 2023 onboard
                                # 726-730 s: a neat leafy top about 1.2 m. ESTIMATED: width, fringe
                                mt_ = re.search(r"~([\d.]+)~", tfc[sub[0]])
                                tot_ = float(mt_.group(1)) if mt_ else 1.2
                                fr_n_ = float(neat_.get("fringe_m", 0.05))
                                hg_ = max(0.2, tot_ - fr_n_ - 0.85 * h)
                                tr_keep_, fr_keep_ = self._edge_traits, getattr(self, "_fringe_rise", None)
                                self._edge_traits = verdure.traits("hedge", "neat clipped hedge")
                                self._fringe_rise = fr_n_
                                self._neat_bank = neat_
                                nl_ = _NeatLayer(lay)
                                try:
                                    for p0 in range(0, len(dd) - 1, 100):
                                        self._wall(nl_, dd[p0:p0 + 101], hg_, float(np.clip(w * float(neat_.get("hedge_width_x", 0.7)), 0.7, 1.4)),
                                                   "hedge", surface, P, kind="Hedges", base=h * 0.85)
                                finally:
                                    self._edge_traits, self._fringe_rise, self._neat_bank = tr_keep_, fr_keep_, None
                                self.stats["neat_bank_cards_dropped"] = self.stats.get("neat_bank_cards_dropped", 0) + nl_.dropped
                                self.stats["neat_bank_hedge_m"] = self.stats.get("neat_bank_hedge_m", 0) + int(len(dd) * every * step)
                            elif "G" in tfc[sub[0]]:    # the hedge on the bank's top (ESTIMATED 1.3 m, half the bank's width)
                                hg_ = max(0.35, h_total_ - 0.85 * h) if h_total_ else 1.3
                                if getattr(self, "_t131_low", None) and not h_total_:
                                    hg_ = float(self._t131_low["bank_hedge_m"])      # T-131: a low growth on the bank
                                for p0 in range(0, len(dd) - 1, 100):
                                    self._wall(lay, dd[p0:p0 + 101], hg_, float(np.clip(w * 0.5, 0.7, 1.2)), "hedge", surface, P,
                                               kind="Hedges", base=h * 0.85)
                                self.stats["survey_bank_hedge_m"] = self.stats.get("survey_bank_hedge_m", 0) + int(len(dd) * every * step)
                            else:                       # gorse and scrub over the top and upper face, a clump every 1.5-3.5 m
                                sb = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(dd, axis=0), axis=1))]
                                rr_s = rng_for(("survey_scrub", round(float(dd[0, 0]), 1), round(float(dd[0, 1]), 1)))
                                zb_ = surface(dd[:, 0], dd[:, 1])
                                sh_ = lay.mesh("Shrubs", "veg_shrubs", *dd[len(dd) // 2])
                                at_s = rr_s.uniform(0, 3.0)
                                while at_s < sb[-1]:
                                    x_ = float(np.interp(at_s, sb, dd[:, 0])) + rr_s.normal(0, w * 0.12)
                                    y_ = float(np.interp(at_s, sb, dd[:, 1])) + rr_s.normal(0, w * 0.12)
                                    if self.c.get("film_verdure", True):    # the plants the note names (was always the gorse mix)
                                        lk_, pk_ = verdure.growth_mix(verdure.decode(trc[sub[0]]), self.flavour(int(k[run_][len(run_) // 2])), "top")
                                        look_s = str(rr_s.choice(lk_, p=pk_))
                                    else:
                                        look_s = str(rr_s.choice(["gorse", "gorse_flower", "bracken", "heather"], p=[0.5, 0.15, 0.25, 0.1]))
                                    shrub_cards(sh_, P, rr_s, look_s,
                                                x_, y_, float(np.interp(at_s, sb, zb_)) + h * 0.9, rr_s.uniform(0.8, 1.5), rr_s.uniform(0.7, 1.3))
                                    self.stats["survey_bank_scrub"] = self.stats.get("survey_bank_scrub", 0) + 1
                                    at_s += rr_s.uniform(1.5, 3.5)
                        if "H" in tfc[sub[0]] and len(run_) >= 2:
                            # the hedge the note saw behind the fence, 1.1 m behind it (ESTIMATED distance and height)
                            kk = k[run_]
                            oh = o[run_] + 1.1 + 0.6
                            dh = np.c_[self.pe[kk] + sg * self.le[kk] * oh, self.pn[kk] + sg * self.ln[kk] * oh]
                            for p0 in range(0, len(dh) - 1, 100):
                                self._wall(lay, dh[p0:p0 + 101], float(self._t131_low["fence_hedge_m"]) if getattr(self, "_t131_low", None)
                                           else max(h + 0.5, 1.7), 0.9, "hedge", surface, P)
                            self.stats["survey_hedge_behind_fence_m"] = self.stats.get("survey_hedge_behind_fence_m", 0) + \
                                int(len(dh) * every * step)
                        if val[sub[0]] == "railings" and rlc[sub[0]] and self.c.get("survey_railings", True):
                            look_, wm_ = rlc[sub[0]].split("|")
                            piers_ = "+P" in look_
                            bars_ = float((self.c.get("railing_bars") or {}).get("pitch_m", 0.12)) if "+V" in look_ else 0.0
                            look_ = look_.replace("+P", "").replace("+V", "")
                            base_ = 0.0
                            if wm_:                 # a low wall under the rails (height ESTIMATED 0.45 m)
                                base_ = 0.45
                                self._wall(lay, dd, base_, 0.3, wm_, surface, P)
                            else:
                                self.__dict__.setdefault("edge_log", []).append((np.asarray(dd, float), float(h), 0.06, "metal", None, 0.0))
                            sf.railings(lay, dd, surface(dd[:, 0], dd[:, 1]) + base_, P, look=look_, h=max(h - base_, 0.6),
                                        **({"bars": bars_, "post_every": 2.4} if bars_ else {}))
                            if bars_:
                                self.stats["survey_railing_bars_m"] = self.stats.get("survey_railing_bars_m", 0) + int(len(dd) * every * step)
                            if piers_:
                                self.stats["survey_rail_piers"] = self.stats.get("survey_rail_piers", 0) + \
                                    sf.rail_piers(lay, dd, surface(dd[:, 0], dd[:, 1]), P, h=max(h, base_ + 0.6) + 0.3)
                            self.stats["survey_railings_m"] = self.stats.get("survey_railings_m", 0) + int(len(dd) * every * step)
                            continue
                        if "r" in tfc[sub[0]]:      # an open timber fence (post-and-rail, picket); railings are drawn above
                            f_ = tfc[sub[0]]
                            zz = surface(dd[:, 0], dd[:, 1])
                            lift = 0.0
                            if "l" in f_:
                                lift = 0.45
                                self._wall(lay, dd, lift, 0.3, "stone_wall", surface, P)
                            timber = "p" in f_ or "q" in f_
                            rlk_ = "steel_white" if "w" in f_ else "pole_wood" if timber else "trim_black" if "k" in f_ else \
                                "sign_green" if "g" in f_ else "steel_grey"
                            if "p" in f_:
                                # T-122 (scenery.fences_t122.rail_grey): a post-and-rail the films show weathered grey
                                # (Bishopscourt 25,096-25,199 L, car film 1,460-1,462 s; the Conker Fields 35,818-36,016 L,
                                # car film 2,034 s) in a grey look, not pole_wood (which stays for telegraph poles)
                                rg_ = fences_t122.rail_look(self.c, rlk_, side, float(self.st[sub[len(sub) // 2]]), note_, f_)
                                if rg_ != rlk_:
                                    self.stats["t122_rail_grey_m"] = self.stats.get("t122_rail_grey_m", 0) + int(len(dd) * every * step)
                                rlk_ = rg_
                            sf.railings(lay, dd, zz + lift, P, h=min(h, 1.2) if "p" in f_ else min(h, 1.0) if "q" in f_ else max(h - lift, 0.7),
                                        post_every=2.4 if "p" in f_ else 0.45 if "q" in f_ else 2.0, look=rlk_)
                            key_ = "survey_open_fence_m" if timber else "survey_railings_m"
                            self.stats[key_] = self.stats.get(key_, 0) + int(len(dd) * every * step)
                            self.__dict__.setdefault("edge_log", []).append((np.asarray(dd, float), float(h), 0.06, "fence_wire", None, 0.0))   # the crowd may stand behind it
                            continue
                        if ret_ and len(run_) >= 2:
                            # the bank behind the retaining wall: a cut slope whose foot is the wall's top at its back face
                            # the fence the note puts on or behind the bank stands on it (a mapped fence there is buried by it)
                            self._cut_slope(lay, k[run_], sg, o[run_] + w / 2 + 0.02, float(rw_.get("bank_h_m", 1.2)), surface, P,
                                            base=h - 0.05, fence=bool(re.search(r"fenc", note_, re.I)) and
                                            not re.search(r"\bno fenc", note_, re.I))
                            self.stats["retaining_wall_m"] = self.stats.get("retaining_wall_m", 0) + int(len(run_) * every * step)
                        bf_m_ = re.search(r"=([\d.]+)=", tfc[sub[0]])
                        top_z_ = None
                        if bf_m_ and mat == "stone_wall" and len(run_) >= 2:
                            lead_ = True
                            if self._wall_steps_places():
                                # scenery.wall_steps: the grass-bank lead runs only out of open ground; before a run that
                                # follows the steps or another edge it stood on the steps (Handley's 19,119-19,127 R)
                                k0_ = int(k[run_][0])
                                s_prev_ = float(self.st[max(k0_ - 1, 0)])
                                c_prev_ = int(cell[k0_]) - 1
                                g_prev_ = got[c_prev_] if 0 <= c_prev_ < n10 else None
                                lead_ = not any(p_["side"] == side and float(p_["from_m"]) - 1.0 <= s_prev_ < float(p_["to_m"]) + 1.0
                                                for p_ in self._wall_steps_places()) and \
                                    not (g_prev_ and SURVEY_EDGE.get(g_prev_[1]) is not None)
                            top_z_ = self._backfill(lay, k[run_], sg, o[run_], w, h, float(bf_m_.group(1)), np.asarray(dd, float),
                                                    taper_, surface, P, lead=lead_)
                        for p0 in range(0, len(dd) - 1, 100):
                            self._top_z = None if top_z_ is None else top_z_[p0:p0 + 101]
                            self._film_hedge_bank = film_bank
                            self._fringe_rise = fringe_
                            self._manx_wall = getattr(self, "_manx", False) and mat == "hedge"     # the leaf tint (colour only)
                            self._manx_gappy = self._manx_wall and getattr(self, "_manx_form", "") in ("gorse", "tall_gorse")
                            self._manx_edge = getattr(self, "_manx_form", "") == "gorse"          # the sod bank's one growth
                            if taper_ is not None:
                                # the ramp is measured from the run's own start and end (a run is drawn in
                                # pieces of 100 samples)
                                cl_ = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(np.asarray(dd, float)[:, :2], axis=0), axis=1))]
                                p1_ = min(p0 + 100, len(dd) - 1)
                                # metres from the run's start to the piece's start, from the piece's end to the run's end
                                self._h_taper = (taper_[0], taper_[1], taper_[2], taper_[3],
                                                 float(cl_[p0]), float(cl_[-1] - cl_[p1_]))
                            if neat_ is not None:
                                # T-049 neat bank: the bank with its loose plant cards left off and its stone face full; its
                                # ground kept for _shrubs (no gorse clumps on it)
                                zn_ = LineString(np.asarray(dd[p0:p0 + 101], float)[:, :2]).buffer(w / 2 + 0.5)
                                self._neat_zone = zn_ if getattr(self, "_neat_zone", None) is None else self._neat_zone.union(zn_)
                                self._neat_bank = neat_
                                nl_ = _NeatLayer(lay)
                                try:
                                    self._wall(nl_, dd[p0:p0 + 101], h, w, mat, surface, P)
                                finally:
                                    self._neat_bank = None
                                self.stats["neat_bank_cards_dropped"] = self.stats.get("neat_bank_cards_dropped", 0) + nl_.dropped
                                self._neat_ivy(lay, k[run_][p0:p0 + 101], sg, o[run_][p0:p0 + 101], h, w, neat_, surface, P)
                            else:
                                self._wall(lay, dd[p0:p0 + 101], h, w, mat, surface, P)
                            if mat.startswith("fence") and mat != "fence_wire" and ("C" in tfc[sub[0]] or "F" in tfc[sub[0]]):
                                self._t122_fence_trim(lay, dd[p0:p0 + 101], h, w, tfc[sub[0]], surface, P)
                            if mat == "stone_wall":
                                self._ivy_wall_skin(lay, k[run_][p0:p0 + 101], dd[p0:p0 + 101], side, h, w, surface, P)
                            self._h_taper = None
                            self._top_z = None
                            self._wall_tint = None
                            self._manx_wall = False
                            self._manx_gappy = False
                            self._manx_edge = False
                            self._film_hedge_bank = None
                            self._fringe_rise = None
                            if rlc[sub[0]].endswith("|TOP") and self.c.get("survey_railings", True):
                                dt_ = dd[p0:p0 + 101]       # rail height above the wall ESTIMATED 0.6 m
                                # "+H<m>" in the look: the rail's own height (15 Dec, 2022 road-car film pass: the tall
                                # mesh fence on the Kirk Michael school wall, 22,819-22,894 R); none = 0.6 m, as before
                                rh_ = re.search(r"\+H([\d.]+)", rlc[sub[0]])
                                sf.railings(lay, dt_, surface(dt_[:, 0], dt_[:, 1]) + h, P, h=float(rh_.group(1)) if rh_ else 0.6,
                                            look=re.sub(r"\+H[\d.]+", "", rlc[sub[0]].split("|")[0]).replace("+P", "").replace("+V", ""),
                                            **({"bars": 0.08, "post_every": 2.0} if "+V" in rlc[sub[0]] else {}))
                                if "+P" in rlc[sub[0]]:
                                    self.stats["survey_rail_piers"] = self.stats.get("survey_rail_piers", 0) + \
                                        sf.rail_piers(lay, dt_, surface(dt_[:, 0], dt_[:, 1]), P, h=h + 0.6 + 0.3)
                                self.stats["survey_wall_railings_m"] = self.stats.get("survey_wall_railings_m", 0) + \
                                    int(len(dt_) * every * step)
                            wb_cfg = cell_behind.get((side, int(cell[sub[0]])))
                            if wb_cfg and mat == "bank":
                                # scenery.survey_edge_fixes wall_behind (review-v0.25.0 plan 3, Governor's Dip entry 59,868-
                                # 59,900 R): the grass bank rises from the verge to a dry-stone wall standing along its top,
                                # with the blue boards of the road above along the wall's top (2023 onboard 1243.2-1244.2 s).
                                # One edge value per cell drew the bank only. SEEN: bank, wall on its top, blue boards;
                                # ESTIMATED: heights, the wall's set-back on the bank. survey_edge_wall_behind: false = 0.25.0.
                                kk = k[run_][p0:p0 + 101]
                                ow_ = o[run_][p0:p0 + 101] + w / 2 * float(wb_cfg.get("at_share", 0.6))
                                dw_ = np.c_[self.pe[kk] + sg * self.le[kk] * ow_, self.pn[kk] + sg * self.ln[kk] * ow_]
                                if len(dw_) >= 2:
                                    base_w = h * float(wb_cfg.get("base_share", 0.8))
                                    wh_ = float(wb_cfg.get("height_m", 1.3))
                                    self._wall(lay, dw_, wh_, float(wb_cfg.get("width_m", 0.6)), wb_cfg.get("value", "stone_wall"),
                                               surface, P, kind="Walls", base=base_w)
                                    self.stats["survey_wall_behind_m"] = self.stats.get("survey_wall_behind_m", 0) + \
                                        int(len(dw_) * every * step)
                                    bm_ = self.st[kk] <= float(wb_cfg.get("boards_to_m", 1e9))
                                    if wb_cfg.get("boards") and bm_.sum() >= 2:
                                        ob_ = (ow_ + float(wb_cfg.get("width_m", 0.6)) / 2 + 0.35)[bm_]
                                        kb_ = kk[bm_]
                                        db_ = np.c_[self.pe[kb_] + sg * self.le[kb_] * ob_, self.pn[kb_] + sg * self.ln[kb_] * ob_]
                                        self._wall(lay, db_, float(wb_cfg.get("boards_h_m", 0.9)), 0.12, wb_cfg["boards"], surface, P,
                                                   kind="RaceDay", base=base_w + wh_ - 0.25)
                                        self.stats["survey_wall_behind_boards_m"] = self.stats.get("survey_wall_behind_boards_m", 0) + \
                                            int(len(db_) * every * step)
                            if film_bank is not None:
                                kb = "survey_hedge_on_bank_m" if film_bank else "survey_hedge_to_ground_m"
                                self.stats[kb] = self.stats.get(kb, 0) + int(len(dd[p0:p0 + 101]) * every * step)
                            if "&" in tfc[sub[0]] and (self.c.get("film_edge_taper") or {}).get("wall_top_rail", True):
                                # a black steel handrail along the wall's top, road side, from where its ramp in reaches
                                # full height to the run's end, following the top down the far ramp (data/edge_heights_film.csv
                                # top "&"; review-v0.31.0 finding 5: Handley's 19,090-19,160 R, SEEN 2023 399.41 s, a black
                                # handrail on the wall top stepping down at its far end, the people behind it). ESTIMATED: 1.0 m,
                                # posts 2 m, 0.3 x the wall's width in from its face
                                kk = k[run_][p0:p0 + 101]
                                ob = o[run_][p0:p0 + 101] - 0.3 * w
                                df = np.c_[self.pe[kk] + sg * self.le[kk] * ob, self.pn[kk] + sg * self.ln[kk] * ob]
                                dd_ = np.asarray(dd, float)[:, :2]
                                cl_r = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(dd_, axis=0), axis=1))][p0:p0 + 101]
                                f_r = np.ones(len(cl_r))
                                keep_r = np.ones(len(cl_r), bool)
                                if taper_ is not None:
                                    tot_ = float(np.sum(np.linalg.norm(np.diff(dd_, axis=0), axis=1)))
                                    if taper_[0] < 1.0:
                                        f_r = np.minimum(f_r, taper_[0] + (1 - taper_[0]) * np.clip(cl_r / taper_[2], 0, 1))
                                        keep_r = cl_r >= taper_[2] - 0.5
                                    if taper_[1] < 1.0:
                                        f_r = np.minimum(f_r, taper_[1] + (1 - taper_[1]) * np.clip((tot_ - cl_r) / taper_[3], 0, 1))
                                if keep_r.sum() >= 2 and len(df) == len(f_r):
                                    zt_ = surface(df[keep_r, 0], df[keep_r, 1]) + h * f_r[keep_r]
                                    if top_z_ is not None:      # the backfilled wall's smoothed coping
                                        zt_ = top_z_[p0:p0 + 101][keep_r]
                                    sf.railings(lay, df[keep_r], zt_, P, look="trim_black", h=1.0, post_every=2.0)
                                    self.stats["wall_top_rail_m"] = self.stats.get("wall_top_rail_m", 0) + int(cl_r[keep_r][-1] - cl_r[keep_r][0])
                            if "h" in tfc[sub[0]]:
                                # the hedge behind the wall, showing above it (total about 1.6 / 2.0 / 2.5 m by height class)
                                kk = k[run_][p0:p0 + 101]
                                ob = o[run_][p0:p0 + 101] + w / 2 + 0.4
                                df = np.c_[self.pe[kk] + sg * self.le[kk] * ob, self.pn[kk] + sg * self.ln[kk] * ob]
                                top_ = {"low": 1.6, "mid": 2.0, "high": 2.5}.get(hcl[sub[0]], 2.0)
                                mt_ = re.search(r"~([\d.]+)~", tfc[sub[0]])
                                if mt_:                 # the hedge's total height read off a frame (data/edge_heights_film.csv)
                                    top_ = float(mt_.group(1))
                                if len(df) >= 2:
                                    base_h_ = 0.85 * h
                                    if n_we_ and taper_ is not None:
                                        # T-007 wall_end_under_hedge: the hedge behind the wall comes down with the
                                        # wall's low end (hidden behind the wall elsewhere), not left floating over it
                                        base_h_ = 0.85 * h * min(taper_[0], taper_[1])
                                    hh_ = max(0.7, top_ - base_h_)
                                    if getattr(self, "_t131_low", None) and not mt_:      # T-131: a low growth over the wall's top
                                        hh_ = float(self._t131_low["wall_growth_m"]) + 0.15 * h
                                    self._wall(lay, df, hh_, 0.8, "hedge", surface, P, base=base_h_)
                                    self.stats["survey_hedge_on_wall_m"] = self.stats.get("survey_hedge_on_wall_m", 0) + \
                                        int(len(df) * every * step)
                            elif "f" in tfc[sub[0]] and self.c.get("film_edge_heights", True):
                                # a close-board timber fence on the wall's top (data/edge_heights_film.csv top "f": May Hill
                                # 38,556-38,584 R, 2023 onboard 789.5 s, a dark timber fence on the rubble wall). SEEN: the
                                # fence; ESTIMATED: 0.8 m
                                kk = k[run_][p0:p0 + 101]
                                ob = o[run_][p0:p0 + 101]
                                df = np.c_[self.pe[kk] + sg * self.le[kk] * ob, self.pn[kk] + sg * self.ln[kk] * ob]
                                if len(df) >= 2:
                                    self._wall(lay, df, 0.8, 0.06, "fence", surface, P, base=h * 0.97)
                                    self.stats["film_fence_on_wall_m"] = self.stats.get("film_fence_on_wall_m", 0) + int(len(df) * every * step)
                            elif (tfc[sub[0]][:1] == "1" or "t" in tfc[sub[0]]) and self.c.get("fence_on_banks", True):
                                # posts and wire on the bank's back shoulder (ESTIMATED place; seen in the film notes)
                                kk = k[run_][p0:p0 + 101]
                                ob = o[run_][p0:p0 + 101] + w * (0.25 if mat == "bank" else 0.0)
                                df = np.c_[self.pe[kk] + sg * self.le[kk] * ob, self.pn[kk] + sg * self.ln[kk] * ob]
                                if len(df) >= 2 and "t" in tfc[sub[0]] and self.c.get("rail_on_wall_open", True):
                                    # 0.19.0 (review-v0.18.0, Gooseneck exit 41,027-41,062 m L): the rail was a solid
                                    # 0.45 m timber board on the wall top, a brown band that hid the crowd to their heads.
                                    # The 2023 onboard (864-866 s) shows a rail with posts and the people seen through it:
                                    # open posts and two rails, the crowd may stand behind. SEEN: rail; ESTIMATED: 0.45 m, posts 2.4 m.
                                    sf.railings(lay, df, surface(df[:, 0], df[:, 1]) + h * 0.95, P, look="pole_wood", h=0.45, post_every=2.4)
                                    self.__dict__.setdefault("edge_log", []).append((np.asarray(df, float), float(h), 0.06, "fence_wire", None, 0.0))
                                    self.stats["survey_rail_on_wall_m"] = self.stats.get("survey_rail_on_wall_m", 0) + int(len(df) * every * step)
                                    continue
                                if len(df) >= 2 and "t" in tfc[sub[0]]:     # a timber rail on the wall (solid board, pre-0.19.0)
                                    self._wall(lay, df, 0.45, 0.08, "fence", surface, P, base=h * 0.95)
                                    self.stats["survey_rail_on_wall_m"] = self.stats.get("survey_rail_on_wall_m", 0) + int(len(df) * every * step)
                                    continue
                                if len(df) >= 2 and neat_ is not None:
                                    # T-049 neat bank: the posts' tops at post_top_m over the ground at the fence line, clear
                                    # of the hedge (2023 onboard 726-730 s; April car film: the posts plainly on top). ESTIMATED
                                    self._wall(lay, df, max(0.3, float(neat_.get("post_top_m", 1.45)) - h * 0.8), 0.06, "fence_wire",
                                               surface, P, base=h * 0.8)
                                    self.stats["survey_fence_on_top_m"] = self.stats.get("survey_fence_on_top_m", 0) + \
                                        int(len(df) * every * step)
                                elif len(df) >= 2:
                                    self._wall(lay, df, 1.1, 0.06, "fence_wire", surface, P, base=h * (0.8 if mat == "bank" else 0.95))
                                    self.stats["survey_fence_on_top_m"] = self.stats.get("survey_fence_on_top_m", 0) + \
                                        int(len(df) * every * step)
                    self.lined[sub, col] = True
                    drawn[side] += len(sub) * step
        self._cut_slopes_merged(lay, surface, P)
        self._edge_traits = None
        self._edge_note = None
        self._frame_h = False
        self._tall_r2 = False
        self._t131_low = None
        self._ivy_face = False
        self._ivy_base = 0.0
        self._manx_form = ""
        self.stats["survey_heights"] = {k_: {"m": v_[0], "mean_h": round(v_[1] / max(v_[0], 1), 2)}
                                        for k_, v_ in sorted((self.stats.get("survey_heights") or {}).items())
                                        if isinstance(v_, list)}
        self.stats["survey_edges_km"] = {s_: round(v / 1000, 1) for s_, v in drawn.items()}
        self.stats["survey_open_km"] = {s_: round(v / 1000, 1) for s_, v in opened.items()}
        if self.c.get("gateposts", True):
            self._gateposts(gaps, st0, surface, P, lay)

    def _wall_steps_places(self):
        """scenery.wall_steps places that are on (fix_on: enabled, switch) and inside this section."""
        if "_ws_places" not in self.__dict__:
            ws = self.c.get("wall_steps") or {}
            self._ws_places = [p_ for p_ in (ws.get("places") or []) if ws.get("enabled", True) and fix_on(self.c, p_)
                               and float(self.st[0]) <= float(p_["from_m"]) and float(p_["to_m"]) <= float(self.st[-1])]
        return self._ws_places

    def _wall_steps(self, lay, surface, P):
        """scenery.wall_steps (15 Dec, review-v0.33.0 finding 5 / plan 5): a stepped footpath climbing along the road
        between a low parapet wall at the road and a tall retaining wall behind, as at Handley's (19,114-19,127 R, SEEN
        2023 onboard 399.45-399.8 s: the path rises in steps from the pavement to the garden level along the foot of the
        tall slate wall, the black handrail on the parapet rising with the steps, the spectators at the top; 0.33.0 drew one
        3.2 m wall with the rail on its top). Each place, between from_m and to_m on its side (the survey's edge there is
        claimed in _survey_edges): the outer wall (stone_wall, outer_w_m) on the line of the film walls beside it (setback
        class `setback`), its top raking from foot_h_m to top_h_m over the ground plus parapet_m; the treads (pavement,
        rise_m each) between it and the back wall; the back wall (stone_wall, 0.5 m) back_h_m over the ground, a return
        across the path's foot closing the tall wall before it, the garden fill behind (fill_m, then down to the ground
        1 in 1.5); the handrail (rail) on the parapet, on along the top for top_run_m. ESTIMATED: every size (the rider
        for scale), the places +-3 m. enabled: false or the place's switch off = the film rows of 0.33.0."""
        places = self._wall_steps_places()
        if not places:
            return
        n_ = len(self.st)
        idx = np.arange(n_, dtype=float)

        def at(s_, off_, sg_):
            f_ = float(np.interp(s_, self.st, idx))
            i0 = int(np.floor(f_))
            i1 = min(i0 + 1, n_ - 1)
            a_ = f_ - i0
            pe_ = self.pe[i0] * (1 - a_) + self.pe[i1] * a_
            pn_ = self.pn[i0] * (1 - a_) + self.pn[i1] * a_
            le_, ln_ = self.le[i0] * (1 - a_) + self.le[i1] * a_, self.ln[i0] * (1 - a_) + self.ln[i1] * a_
            nl_ = max(float(np.hypot(le_, ln_)), 1e-9)
            hf_ = self.half[i0] * (1 - a_) + self.half[i1] * a_
            return np.array([pe_ + sg_ * le_ / nl_ * (hf_ + off_), pn_ + sg_ * ln_ / nl_ * (hf_ + off_)]), i0
        for p_ in places:
            col = 0 if p_["side"] == "L" else 1
            sg = 1.0 if col == 0 else -1.0
            a_s, b_s = float(p_["from_m"]), float(p_["to_m"])
            _, i_mid = at((a_s + b_s) / 2, 0.0, sg)
            back = max(SURVEY_SETBACK.get(str(p_.get("setback", "1")), 1.0), 0.15)
            if self.pav[i_mid, col]:
                back = max(back, float(self.pw_at(i_mid, col)) + 0.15)
            ow = float(p_.get("outer_w_m", 0.4))
            pw = float(p_.get("path_w_m", 1.2))
            bw = 0.5
            o_out = back + ow / 2                       # offsets past the road edge (centre lines)
            o_p0, o_p1 = back + ow, back + ow + pw
            o_bk = o_p1 + bw / 2
            ss = np.linspace(a_s, b_s, max(3, int(np.ceil((b_s - a_s) / 0.5)) + 1))
            d_out = np.array([at(s_, o_out, sg)[0] for s_ in ss])
            d_bk = np.array([at(s_, o_bk, sg)[0] for s_ in ss])
            g_out = surface(d_out[:, 0], d_out[:, 1])
            g_bk = surface(d_bk[:, 0], d_bk[:, 1])
            z_a = float(g_out[0]) + float(p_.get("foot_h_m", 0.25))
            z_b = float(g_out[-1]) + float(p_.get("top_h_m", 3.1))
            par = float(p_.get("parapet_m", 0.1))
            f_s = (ss - a_s) / max(b_s - a_s, 0.1)
            path_z = z_a + (z_b - z_a) * f_s             # the line of the step nosings
            # the outer wall, its top raking with the steps
            self._top_z = path_z + par
            self._wall(lay, d_out, float(np.max(path_z + par - g_out)), ow, "stone_wall", surface, P, kind="Walls")
            # the back wall, the garden's level over the ground
            bh = float(p_.get("back_h_m", 3.2))
            self._top_z = g_bk + bh
            self._wall(lay, d_bk, bh, bw, "stone_wall", surface, P, kind="Walls")
            self._top_z = None
            # the return across the path's foot: the tall wall before the steps ends against it (from its back face)
            o_r0, o_r1 = back + 0.5, o_p1
            d_r = np.array([at(a_s - 0.2, o_r0, sg)[0], at(a_s - 0.2, o_r1, sg)[0]])
            g_r = surface(d_r[:, 0], d_r[:, 1])
            self._top_z = g_r + bh
            self._wall(lay, d_r, bh, 0.4, "stone_wall", surface, P, kind="Walls")
            self._top_z = None
            # the treads and risers
            rise = float(p_.get("rise_m", 0.17))
            n_st = max(2, int(round((z_b - z_a) / max(rise, 0.05))))
            tm = lay.mesh("Walls", str(p_.get("tread", "pavement")), *d_out[len(d_out) // 2])
            z_prev = None
            for j in range(n_st):
                s0_, s1_ = a_s + (b_s - a_s) * j / n_st, a_s + (b_s - a_s) * (j + 1) / n_st
                zt_ = z_a + (z_b - z_a) * j / max(n_st - 1, 1)
                q00, q01 = at(s0_, o_p0 - 0.05, sg)[0], at(s0_, o_p1 + 0.05, sg)[0]
                q10, q11 = at(s1_, o_p0 - 0.05, sg)[0], at(s1_, o_p1 + 0.05, sg)[0]
                tm.face([P(*q00, zt_), P(*q10, zt_), P(*q11, zt_), P(*q01, zt_)], up_vec())
                zl_ = float(surface(np.array([q00[0]]), np.array([q00[1]]))[0]) - 0.1 if z_prev is None else z_prev
                tt_ = np.array([*(q10 - q00), 0.0])
                tm.face([P(*q00, zl_), P(*q01, zl_), P(*q01, zt_), P(*q00, zt_)], -tt_)
                z_prev = zt_
            # the garden fill behind the back wall: level with its top for fill_m, then down to the ground
            fd = float(p_.get("fill_m", 4.0))
            o_f0, o_f1 = o_bk + bw / 2 - 0.02, o_bk + bw / 2 + fd
            d_f0 = np.array([at(s_, o_f0, sg)[0] for s_ in ss])
            d_f1 = np.array([at(s_, o_f1, sg)[0] for s_ in ss])
            z_f = g_bk + bh - 0.03
            d_f2 = np.array([at(s_, o_f1 + 1.5 * max(float(np.max(z_f - surface(d_f1[:, 0], d_f1[:, 1]))), 0.0) + 0.6, sg)[0] for s_ in ss])
            z_f2 = surface(d_f2[:, 0], d_f2[:, 1]) - 0.15
            fm = lay.mesh("Spectators", str((self.c.get("retaining_backfill") or {}).get("material", "grass_verge")), *d_f0[len(ss) // 2])
            for j in range(len(ss) - 1):
                for (A_, zA_), (B_, zB_) in (((d_f0, z_f), (d_f1, z_f)), ((d_f1, z_f), (d_f2, z_f2))):
                    fm.face([P(*A_[j], zA_[j]), P(*A_[j + 1], zA_[j + 1]), P(*B_[j + 1], zB_[j + 1]), P(*B_[j], zB_[j])], up_vec())
            # the handrail on the parapet, rising with the steps, on along the top for top_run_m
            rl = p_.get("rail") or {}
            if rl:
                run_ = float(rl.get("top_run_m", 3.0))
                sr = np.linspace(a_s + 0.3, b_s + run_, max(3, int(np.ceil((b_s + run_ - a_s) / 0.5)) + 1))
                d_rl = np.array([at(s_, o_out + float(rl.get("in_m", 0.05)), sg)[0] for s_ in sr])
                z_rl = np.where(sr <= b_s, z_a + (z_b - z_a) * (sr - a_s) / max(b_s - a_s, 0.1), z_b) + par
                sf.railings(lay, d_rl, z_rl, P, look=str(rl.get("look", "trim_black")), h=float(rl.get("h_m", 0.95)),
                            post_every=float(rl.get("post_every_m", 1.6)))
            self.stats.setdefault("wall_steps", []).append({"name": p_.get("name", ""), "steps": int(n_st),
                                                            "rise_m": round((z_b - z_a) / max(n_st - 1, 1), 2),
                                                            "foot_m": round(z_a - float(g_out[0]), 2),
                                                            "top_m": round(z_b - float(g_out[-1]), 2)})

    def _ivy_wall_rows(self):
        """scenery.ivy_walls rows that are on: [(side, from_m, to_m)] (also read by pipeline/hedgerow.py)."""
        iw = self.c.get("ivy_walls") or {}
        if not iw.get("enabled", False):
            return []
        return [(r_["side"], float(r_["from_m"]), float(r_["to_m"])) for r_ in iw.get("rows") or [] if fix_on(self.c, r_)]

    def _neat_ivy(self, lay, kk, sg, o, h, w, cfg, surface, P):
        """T-049 neat bank (scenery.conker_bank_neat_t049, a survey_edge_fixes top "N"): ivy in patches over the bank's
        stone face (2023 onboard 726-730 s, the Conker Fields' right: stone and ivy under the leafy top). A thin mat in
        the ivy face's leaf look (as _ivy_wall_skin) from the foot to ivy_top_share of the bank's height, ivy_share of
        the length (patches of about patch_m), its front just proud of the face's foot. ESTIMATED: all the numbers."""
        kk = np.asarray(kk, int)
        if len(kk) < 2 or float(cfg.get("ivy_share", 0.0)) <= 0:
            return
        # the face's foot is w/2 nearer the road than the bank's centre line (o is a distance from the centre line)
        ob = np.asarray(o, float) - (w / 2.0 - 0.06)
        dv = np.c_[self.pe[kk] + sg * self.le[kk] * ob, self.pn[kk] + sg * self.ln[kk] * ob]
        sv = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(dv, axis=0), axis=1))]
        rr = rng_for(("neat_ivy", round(float(dv[0, 0]), 1), round(float(dv[0, 1]), 1)))
        thr = float(np.quantile(verdure.wander(np.linspace(0, 1000, 4001), rng_for(("neat_ivy_q",)), float(cfg.get("patch_m", 4.0))),
                                1.0 - float(cfg.get("ivy_share", 0.6))))
        on = verdure.wander(sv, rr, float(cfg.get("patch_m", 4.0))) > thr
        keep_ = {k_: self.__dict__.get(k_) for k_ in ("_ivy_face", "_edge_traits", "_top_z", "_h_taper", "_frame_h", "_fringe_rise",
                                                      "_neat_bank")}
        n_log = len(self.__dict__.get("edge_log", []))
        nl_ = _NeatLayer(lay)                    # no loose cards, and (_neat_bank) no trees out of the ivy
        try:
            self._neat_bank = cfg
            self._ivy_face = True
            self._edge_traits = verdure.traits("hedge", "dense clipped ivy")
            self._top_z = self._h_taper = self._fringe_rise = None
            self._frame_h = True
            for run_ in _runs(on):
                if len(run_) < 2:
                    continue
                # each patch's ends come down to the stone over taper_m (no square block ends)
                self._h_taper = (0.15, 0.15, float(cfg.get("taper_m", 1.5)), float(cfg.get("taper_m", 1.5)), 0.0, 0.0)
                self._wall(nl_, dv[run_], float(h) * float(cfg.get("ivy_top_share", 0.8)), 0.14, "hedge", surface, P, kind="Hedges")
                self.stats["neat_bank_ivy_m"] = self.stats.get("neat_bank_ivy_m", 0) + int(sv[run_[-1]] - sv[run_[0]])
        finally:
            self.__dict__.update(keep_)
            del self.__dict__.setdefault("edge_log", [])[n_log:]

    def _ivy_wall_skin(self, lay, kk, dd, side, h, w, surface, P):
        """scenery.ivy_walls (15 Dec, review-v0.33.0 finding 6 / plan 4): a stone wall the film shows entirely under ivy
        (Greeba Castle 9,348-9,422 R, SEEN 2023 onboard 194.0 s: the whole face a dark ivy mat from the pavement to the
        top, foliage above) was drawn bare, a few flat ivy cards on its face reading as stickers. Over the rows listed, the
        wall keeps its stone core (its class, collision and coping) and gets the ivy face (scenery.ivy_face: the leaf
        material, clipped and dense, darker and bluer by ivy_face.tint) from its foot to top_share of its height,
        proud_m in front of each face. Not logged as an edge (no hedgerow sprigs on it; the wall is the edge).
        ESTIMATED: proud_m, top_share. enabled: false = as 0.33.0 (bare wall)."""
        rows = [r_ for r_ in self._ivy_wall_rows() if r_[0] == side]
        if not rows or len(dd) < 2:
            return
        iw = self.c.get("ivy_walls") or {}
        stn = self.st[np.asarray(kk, int)]
        on = np.zeros(len(stn), bool)
        for _, a_, b_ in rows:
            on |= (stn >= a_) & (stn <= b_)
        for run_ in _runs(on):
            if len(run_) < 2:
                continue
            n_log = len(self.__dict__.get("edge_log", []))
            keep_ = {k_: self.__dict__.get(k_) for k_ in ("_ivy_face", "_edge_traits", "_top_z", "_h_taper", "_frame_h")}
            self._ivy_face = True
            self._edge_traits = verdure.traits("hedge", "dense clipped ivy")
            self._top_z = None
            self._h_taper = None
            self._frame_h = True                 # the wall's own height: not capped as a hedge
            self._wall(lay, np.asarray(dd, float)[run_], float(h) * float(iw.get("top_share", 0.96)),
                       float(w) + 2 * float(iw.get("proud_m", 0.1)), "hedge", surface, P, kind="Hedges")
            self.__dict__.update(keep_)
            del self.__dict__["edge_log"][n_log:]
            sa_ = np.linalg.norm(np.diff(np.asarray(dd, float)[run_], axis=0), axis=1).sum()
            self.stats["ivy_wall_m"] = self.stats.get("ivy_wall_m", 0) + int(sa_)

    def _front_garden_walls(self, lay, surface, P):
        """scenery.front_garden_walls (review-v0.26.0 finding 6, plan 9): front garden walls as a reviewer reads them
        piece by piece off the film, where the survey's one row drew a single smooth slab (Kirk Michael 23.9 km R).
        Each piece: a low wall from from_m to to_m in its look and height, stepped piers at its ends and gates, gaps
        (gates: [[from, to], ...], a gate panel in gate_look where given), white pickets on top (pickets) and a clipped
        planting row behind (planting_m: its height). back_m: the wall's foot from the road edge (behind the pavement
        where there is one). Stations as the survey's. enabled: false = 0.26.0 (the survey row's wall)."""
        fg = self.c.get("front_garden_walls") or {}
        if not fg.get("enabled", False):
            return
        st0 = self.st
        n_w = n_p = n_g = n_k = 0
        metres = 0.0
        v2_ = wall_v2(self.c)
        # scenery.garden_walls_stop_at_mouths (T-099, 19 Dec): a piece does not cross a side road's mouth (_garden_piece_mouths)
        stop_m = bool(self.c.get("garden_walls_stop_at_mouths", False)) and bool(self.__dict__.get("_junc_done"))

        def at(s_, off):
            i = int(np.argmin(np.abs(st0 - s_)))
            return np.array([self.pe[i] + self.le[i] * off, self.pn[i] + self.ln[i] * off]), i

        for r_ in fg.get("runs") or []:
            if not fix_on(self.c, r_) or not (st0[0] <= float(r_["from_m"]) and float(r_["to_m"]) <= st0[-1]):
                continue
            col = 0 if r_["side"] == "L" else 1
            sg = 1.0 if col == 0 else -1.0
            for pc in r_.get("pieces") or []:
                a_, b_ = float(pc["from_m"]), float(pc["to_m"])
                h = float(pc.get("height_m", 0.7))
                w = float(pc.get("width_m", 0.25))
                look = pc.get("look", "render_white")
                gates = sorted((float(g0), float(g1)) for g0, g1 in pc.get("gates") or [])

                def off_at(s_):
                    _, i = at(s_, 0.0)
                    back = max(float(r_.get("back_m", 1.0)), float(self.pw_at(i, col)) + 0.15 if self.pav[i, col] else 0.0)
                    return sg * (self.half[i] + back + w / 2), i
                # the wall in lengths between gates
                cuts = [a_] + [x for g in gates for x in g] + [b_]
                lens_ = list(zip(cuts[::2], cuts[1::2]))
                pier_at = list(cuts)
                if stop_m:
                    lens_, pier_at, gates = self._garden_piece_mouths(col, a_, b_, w, off_at, at, lens_, pier_at, gates)
                for s0_, s1_ in lens_:
                    if s1_ - s0_ < 0.3:
                        continue
                    ss = np.linspace(s0_, s1_, max(2, int(np.ceil((s1_ - s0_) / 2.0)) + 1))
                    seg = np.array([at(s_, off_at(s_)[0])[0] for s_ in ss])
                    zs = surface(seg[:, 0], seg[:, 1])
                    for k_ in range(len(seg) - 1):
                        lm_.low_wall(lay, seg[k_], seg[k_ + 1], float(zs[k_]), float(zs[k_ + 1]), P, h, w, look,
                                     cap=pc.get("cap_look"))
                    self.__dict__.setdefault("edge_log", []).append((seg, h, w, "wall_house", "Walls", 0.0))
                    metres += float(np.linalg.norm(np.diff(seg, axis=0), axis=1).sum())
                    n_w += 1
                    pk = pc.get("pickets")
                    if pk:                                  # white pickets on the wall's top
                        pitch, ph = float(pk.get("pitch_m", 0.14)), float(pk.get("height_m", 0.5))
                        sa = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(seg, axis=0), axis=1))]
                        for t_ in np.arange(pitch / 2, sa[-1], pitch):
                            x_, y_ = float(np.interp(t_, sa, seg[:, 0])), float(np.interp(t_, sa, seg[:, 1]))
                            z_ = float(np.interp(t_, sa, zs))
                            j_ = min(int(np.searchsorted(sa, t_)), len(seg) - 1)
                            dv = seg[j_] - seg[max(j_ - 1, 0)]
                            lm_._abox(lay, "Walls", pk.get("look", "steel_white"), x_, y_, z_ + h, P, 0.07, 0.025, ph,
                                      math.atan2(dv[1], dv[0]), top=False)
                            n_k += 1
                    rl_ = pc.get("railings")
                    if rl_:                                 # iron railings on the wall's top (Ballaugh terrace, pass F)
                        sf.railings(lay, seg, zs + h, P, look=rl_.get("look", "trim_black"), h=float(rl_.get("height_m", 0.45)),
                                    post_every=float(rl_.get("post_every_m", 2.0)), bars=float(rl_.get("bars_m", 0.12)))
                        self.stats["front_wall_railings_m"] = self.stats.get("front_wall_railings_m", 0) + int(s1_ - s0_)
                    th_ = pc.get("top_hedge_m") if fg.get("top_hedges", True) else None
                    if th_ and s1_ - s0_ >= 1.5:
                        # a clipped hedge on the low wall, its foot at the wall's top just behind the coping (review-
                        # v0.31.0 finding 7: St Ninian's 630-672 R and Bray Hill 690-726 R, SEEN 2023 onboard 25.43 s and
                        # 26.93 s, the low white and grey walls each carry a clipped hedge). ESTIMATED: 0.6 m deep
                        ev_ = float(fg.get("planting_every_m") or 2.5)
                        n_pl = max(3, int(np.ceil((s1_ - s0_ - 0.4) / ev_)) + 1)
                        po = [at(s_, off_at(s_)[0] + sg * (w / 2 + 0.25))[0] for s_ in np.linspace(s0_ + 0.2, s1_ - 0.2, n_pl)]
                        self._wall(lay, np.array(po), float(th_), 0.6, "hedge", surface, P, kind="Hedges", base=h - 0.08)
                        self.stats["front_wall_top_hedge_m"] = self.stats.get("front_wall_top_hedge_m", 0) + int(s1_ - s0_)
                    pl = pc.get("planting_m") if not th_ else None
                    if pl and s1_ - s0_ >= 1.5:             # clipped shrubs behind the wall (garden planting)
                        # planting_every_m (0.31.0): a point every so many metres, so the row follows the wall round a
                        # bend and has vertices in every 10 m station (review-v0.29.0 finding 2: 710 R read "wall only",
                        # the 690-726 row had points at 690, 708 and 726 only). Blank = three points, as 0.30.0
                        ev_ = fg.get("planting_every_m")
                        n_pl = max(3, int(np.ceil((s1_ - s0_ - 0.8) / float(ev_))) + 1) if ev_ else 3
                        po = [at(s_, off_at(s_)[0] + sg * (w / 2 + 0.55))[0] for s_ in np.linspace(s0_ + 0.4, s1_ - 0.4, n_pl)]
                        self._wall(lay, np.array(po), float(pl), 0.8, "hedge", surface, P, kind="Hedges")
                # piers at both ends and at each gate
                if pc.get("piers", True):
                    ph_ = h + float(pc.get("pier_rise_m", 0.2))
                    for s_ in pier_at:
                        o_, i = off_at(s_)
                        q, _ = at(s_, o_)
                        lm_._abox(lay, "Walls", pc.get("pier_look", look), q[0], q[1], float(surface(*q)[0]) - 0.1, P,
                                  0.4, 0.4, ph_ + 0.1, math.atan2(self.tn[i], self.te[i]))
                        if v2_["enabled"] and v2_["pier_caps"].get("enabled", True) and pc.get("pier_caps", True):
                            pier_cap(lay, "Walls", pc.get("pier_look", look), q[0], q[1], float(surface(*q)[0]) + ph_, P, 0.4,
                                     math.atan2(self.tn[i], self.te[i]), rise=0.1)
                        n_p += 1
                if pc.get("gate_look"):                     # a gate panel shut across each gap
                    for g0, g1 in gates:
                        p0_, _ = at(g0, off_at(g0)[0])
                        p1_, _ = at(g1, off_at(g1)[0])
                        q_ = (p0_ + p1_) / 2
                        dv = p1_ - p0_
                        lm_._abox(lay, "Walls", pc["gate_look"], q_[0], q_[1], float(surface(*q_)[0]) + 0.05, P,
                                  max(float(np.linalg.norm(dv)) - 0.4, 0.3), 0.05, h + 0.05, math.atan2(dv[1], dv[0]))
                        n_g += 1
            m_ = (st0 >= float(r_["from_m"])) & (st0 < float(r_["to_m"]))
            self.lined[m_, col] = True                     # the edge is drawn: no rule fills here
        self.stats["front_garden_walls"] = {"lengths": n_w, "metres": int(metres), "piers": n_p, "gates": n_g, "pickets": n_k}

    def _garden_piece_mouths(self, col, a_, b_, w, off_at, at, lens_, pier_at, gates):
        """scenery.garden_walls_stop_at_mouths (T-099, 19 Dec 2026): a front-garden piece (and its planting and top hedge,
        drawn per length) stops at the corners of a side road's mouth instead of running across its tarmac. The 0.40.3
        lap had the hand pieces across High View Road (565 R), Inner Circle (672 R), Hildesley Road (737 L) and High View
        Road's lower end (803 R) at the top of Bray Hill, walls and hedges up to 1.4 m tall on the mouth tarmac (tools/
        walls_on_pad.py). SEEN 2023 onboard 24.6-24.7 s, 26.4 s, 27.4 s, 28.4-28.6 s and 2022 car film 55.0-55.2 s,
        62.4-62.8 s: each mouth open from kerb to kerb, the garden walls ending at its corners. Blocked: a station in the
        mouth's rows (junctions(): where the kerb drops and the verge is paved) or a wall point on a side road's or pad's
        tarmac (_on_junction_tarmac; a slanted way's ribbon reaches past its rows). Each cut end gets a pier (the corner);
        gates and piers inside a mouth go. Returns (lengths, pier stations, gates). ESTIMATED: the corner is the mouth
        row's end (the bellmouth by class, +-3 m), not a measured kerb radius."""
        step_ = 0.25
        ss = np.arange(a_, b_ + 1e-6, step_)
        blk = np.zeros(len(ss), bool)
        pts = np.array([at(s_, off_at(s_)[0])[0] for s_ in ss])
        idx = np.array([at(s_, 0.0)[1] for s_ in ss])
        blk |= self.junc[idx, col]
        # the wall's faces as well as its centre line: a ribbon edge under the wall's back or front face counts
        for d_ in (-w / 2, 0.0, w / 2):
            q_ = pts + d_ * np.c_[self.le[idx], self.ln[idx]]
            blk |= self._on_junction_tarmac(q_[:, 0], q_[:, 1])
        if not blk.any():
            return lens_, pier_at, gates
        # blocked intervals, each widened by a pier's half and a margin so the corner pier stands off the tarmac
        pad_ = 0.3
        mouths = [(float(ss[r[0]]) - pad_, float(ss[r[-1]]) + pad_) for r in _runs(blk)]
        self.stats["garden_walls_mouth_cuts"] = self.stats.get("garden_walls_mouth_cuts", 0) + len(mouths)

        def inside(s_):
            return any(m0 <= s_ <= m1 for m0, m1 in mouths)
        out_ = []
        for s0_, s1_ in lens_:
            segs = [(s0_, s1_)]
            for m0, m1 in mouths:
                nxt = []
                for x0, x1 in segs:
                    if m1 <= x0 or m0 >= x1:
                        nxt.append((x0, x1))
                        continue
                    if m0 > x0:
                        nxt.append((x0, m0))
                    if m1 < x1:
                        nxt.append((m1, x1))
                segs = nxt
            out_ += [(x0, x1) for x0, x1 in segs if x1 - x0 >= 0.3]
        piers_ = [s_ for s_ in pier_at if not inside(s_)]
        for x0, x1 in out_:
            for e_ in (x0, x1):
                if not any(abs(e_ - p_) < 0.05 for p_ in piers_):
                    piers_.append(e_)
        self.stats["garden_walls_mouth_metres"] = round(self.stats.get("garden_walls_mouth_metres", 0.0) + sum(
            max(0.0, min(m1, b_) - max(m0, a_)) for m0, m1 in mouths), 1)
        return out_, sorted(piers_), [g for g in gates if not inside((g[0] + g[1]) / 2)]

    def _tree_fixes(self):
        """Enabled scenery.survey_tree_fixes entries (from_m, to_m, side, trees: [{station_m, beyond_m, species, height_m}])."""
        if not self.c.get("survey_trees", True):
            return []
        return [f_ for f_ in self.c.get("survey_tree_fixes") or [] if fix_on(self.c, f_)]

    def _survey_trees(self, lay, surface, P):
        """Trees from the film survey's own tree rows (data/roadside_survey.csv, kind = trees), which no generator read
        before 12 Dec: `canopy_over_road` (crowns meet over the road: a tree every 5-9 m, 9-14 m tall, 2.2-3.5 m from
        the edge) and `trees_close` (trunks within 5 m: every 7-14 m, 6-10 m tall, 3-5 m from the edge). `trees_back`
        and `none` plant nothing (the canopy-height data draws woods further back). Per 10 m of each side the best
        ranked row wins, as for the edges. SEEN: that trees stand there and how close; ESTIMATED: each tree's place,
        kind and size. Knobs: scenery.survey_trees (true), survey_tree_over_every_m, survey_tree_every_m."""
        path = getattr(self, "work", self.root) / "data/roadside_survey.csv"
        if not path.exists() or not self.c.get("survey_trees", True):
            return
        rank = {("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3,
                ("video_harrison", "med"): 2, ("video_2023", "low"): 1}
        best = {}
        for r in csv.DictReader(path.open(encoding="utf-8")):
            q = rank.get((r["film"], r["confidence"]), 0)
            if r["kind"] != "trees" or q < 2:
                continue
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                for c10 in range(int(a // 10), int(b // 10) + 1):
                    if q > best.get((side, c10), (0, ""))[0]:
                        best[(side, c10)] = (q, r["value"], r.get("notes") or "")
        # scenery.survey_tree_fixes: where a reviewer placed the trees one by one from the frames, the rows' rule plants
        # nothing and the listed trees stand instead (13 Dec, after the Gooseneck on the right)
        self._surf = surface
        for f_ in self._tree_fixes():
            for side in ("L", "R") if f_["side"] == "B" else (f_["side"],):
                for c10 in range(int(float(f_["from_m"]) // 10), int(float(f_["to_m"]) // 10) + 1):
                    best[(side, c10)] = (99, "fixed", "")
                sg_ = 1.0 if side == "L" else -1.0
                for t_ in f_.get("trees") or []:
                    i = int(np.argmin(np.abs(self.st - float(t_["station_m"]))))
                    if abs(float(self.st[i]) - float(t_["station_m"])) > 5.0:
                        continue                    # outside this section
                    o = self.half[i] + float(t_.get("beyond_m", 4.0))
                    x_, y_ = float(self.pe[i] + sg_ * self.le[i] * o), float(self.pn[i] + sg_ * self.ln[i] * o)
                    self._tree(lay, x_, y_, float(surface(np.array([x_]), np.array([y_]))[0]), P,
                               h=float(t_.get("height_m", 8.0)), species=t_.get("species", "sycamore"), full=True)
                    self.stats["survey_tree_fix_trees"] = self.stats.get("survey_tree_fix_trees", 0) + 1
        if not best:
            return
        fv_ = self.c.get("film_verdure", True)
        jm = self.junctions()
        # a footprint a hand row removed (film_style _skip) is not drawn and blocks no edge (review-v0.24.0 finding 1:
        # Kirk Michael 312edf9d, on the road edge, had dropped the bank and the blue house's front wall in front of it)
        btree = shapely.STRtree([self._standing(i, g) for i, (_, g) in enumerate(self.buildings)]) if self.buildings else None
        cell = (self.st // 10).astype(int)
        n_ = {"canopy_over_road": 0, "trees_close": 0}
        # scenery.survey_tree_tunnels (0.20.0): stretches where the films show the crowns closed over the road, planted
        # closer and taller than the lap-wide canopy rule (every_m, height_m, species), within the same canopy rows
        tunnels = [t_ for t_ in (self.c.get("survey_tree_tunnels") or []) if t_.get("enabled", True)]

        def tunnel_at(s_):
            return next((t_ for t_ in tunnels if float(t_["from_m"]) <= s_ <= float(t_["to_m"])), None)
        for col, (side, sg) in enumerate((("L", 1.0), ("R", -1.0))):
            val = np.array([best.get((side, int(c)), (0, ""))[1] for c in cell], dtype=object)
            note = np.array([best.get((side, int(c)), (0, "", ""))[2] for c in cell], dtype=object)
            for kind_, (lo_d, hi_d), (lo_h, hi_h), (lo_r, hi_r), every_ in (
                    ("canopy_over_road", (2.2, 3.5), (9.0, 14.0), (3.4, 4.8), self.c.get("survey_tree_over_every_m", [5.0, 9.0])),
                    ("trees_close", (3.0, 5.0), (6.0, 10.0), (2.2, 3.4), self.c.get("survey_tree_every_m", [7.0, 14.0]))):
                ok = (val == kind_) & ~self.pit_rows & ~jm[:, col]
                if kind_ == "canopy_over_road":
                    # a tunnel entry with `mouths: true` plants its trees on the corners of side-road mouths too (they
                    # still keep 2 m off the side road's own surface: on_side_road below). Governor's Dip exit: the
                    # crowns close over the dip up to the Glencrutchery Road junction (2023 film 1249.4-1251.6 s)
                    for t_ in tunnels:
                        if t_.get("mouths"):
                            ok |= (val == kind_) & ~self.pit_rows & (self.st >= float(t_["from_m"])) & (self.st <= float(t_["to_m"]))
                for run in _runs(ok):
                    s0, s1 = float(self.st[run[0]]), float(self.st[run[-1]])
                    rr = rng_for(("survey_trees", side, round(s0)))
                    at = s0 + rr.uniform(0, every_[1])
                    while at < s1:
                        i = int(np.argmin(np.abs(self.st - at)))
                        # "behind the railings / wall / fence" in the row: a line of small trees just inside the boundary
                        # (St Ninian's school front, 2023 film 22.0-22.6 s), not 3-5 m back where the building stands
                        tight_ = bool(re.search(r"behind the (railings|wall|fence)", str(note[i]).lower()))
                        o = self.half[i] + (float(self.pw_at(i, col)) if self.pav[i, col] else 0.0) + \
                            (rr.uniform(1.1, 1.5) if tight_ else rr.uniform(lo_d, hi_d))
                        x_, y_ = float(self.pe[i] + sg * self.le[i] * o), float(self.pn[i] + sg * self.ln[i] * o)
                        # kinds, size and spacing from the row's own words ("long tree tunnel", "scattered ash trees",
                        # "conifers"), else the stretch's mix (verdure.tree_mix; item 5, 12 Dec)
                        mix_t, size_t, gap_t = verdure.tree_mix(note[i], self.flavour(i)) if fv_ else ({}, 1.0, 1.0)
                        tun_ = tunnel_at(float(self.st[i])) if kind_ == "canopy_over_road" and not tight_ else None
                        at += rr.uniform(4.0, 6.0) if tight_ else rr.uniform(*tun_["every_m"]) if tun_ else \
                            rr.uniform(*every_) * gap_t * (1.35 if fv_ and kind_ == "canopy_over_road" else 1.0)   # wider crowns, fewer stems
                        if btree is not None and len(btree.query(Point(x_, y_).buffer(0.5 if tight_ else 2.5), predicate="intersects")):
                            continue
                        if self.on_side_road(np.array([x_]), np.array([y_]), margin=2.0).any():
                            continue
                        fc_ = getattr(self, "film_clear", None)        # open in the films (config/landmarks.yaml `type: clear`),
                        if fc_ is not None and shapely.contains_xy(fc_, x_, y_):   # as the canopy trees (Kerrowmoar chapel)
                            self.stats["survey_trees_film_clear"] = self.stats.get("survey_trees_film_clear", 0) + 1
                            continue
                        if tight_:
                            self._tree(lay, x_, y_, float(surface(np.array([x_]), np.array([y_]))[0]), P, h=rr.uniform(4.5, 6.0),
                                       species=str(rr.choice(["rowan", "hawthorn"])), full=True)
                        elif tun_:
                            self._tree(lay, x_, y_, float(surface(np.array([x_]), np.array([y_]))[0]), P,
                                       h=rr.uniform(*tun_["height_m"]), species=str(rr.choice(tun_.get("species") or ["beech", "sycamore"])),
                                       full=True, over=True)
                            self.stats["survey_tree_tunnel_trees"] = self.stats.get("survey_tree_tunnel_trees", 0) + 1
                        elif fv_:
                            over_ = kind_ == "canopy_over_road"
                            sp_t = verdure.pick(rr, mix_t)
                            small_ = sp_t in ("hawthorn", "elder", "holly", "rowan")
                            # a tunnel is made by tall trees: 12-17 m where the crowns meet over the road (was 9-14 m with
                            # crowns 3.4-4.8 m across, which reached the edge line at most); close trees 7-12 m (was 6-10)
                            h_t = (rr.uniform(12.0, 17.0) if over_ and not small_ else rr.uniform(7.0, 12.0) if not small_
                                   else rr.uniform(4.5, 7.5)) * size_t
                            self._tree(lay, x_, y_, float(surface(np.array([x_]), np.array([y_]))[0]), P, h=h_t, species=sp_t,
                                       full=True, over=over_ and not small_)
                        else:
                            self._tree(lay, x_, y_, float(surface(np.array([x_]), np.array([y_]))[0]), P,
                                       h=rr.uniform(lo_h, hi_h), rad=rr.uniform(lo_r, hi_r),
                                       species=str(rr.choice(["sycamore", "ash", "beech", "oak", "hawthorn", "elder", "holly"],
                                                             p=[0.26, 0.24, 0.14, 0.12, 0.12, 0.06, 0.06])))
                        n_[kind_] += 1
        self.stats["survey_trees"] = n_

    def _behind_barriers(self, rows_):
        """Film rows that saw only race barriers (`barrier_temp`) hide the permanent edge behind them (review-v16k:
        the bare runs at 5.9, 9.3, 32.5 and 59.9 km). Give each the edge its notes name, else the nearest solid
        edge row on the same side within 80 m; at low confidence, so any row that saw the edge itself wins.
        ESTIMATED: the edge behind the barrier is inferred, not seen."""
        named = ((r"stone wall|dry stone", "stone_wall"), (r"hedge ?bank|hedge on (a )?bank", "hedge_bank"),
                 (r"hedge", "hedge"), (r"sod bank|grass bank|\bbank\b", "sod_bank"),
                 (r"rendered|garden wall|(?<!pit-lane )(?<!pit lane )\bwall\b", "rendered_wall"),
                 (r"(?<!air )(?<!air-)fence", "fence_timber"))
        # scenery.barrier_backing_floor (0.35.1, review-v0.35.0 finding 2): the 2022 car film's rows joined the survey in
        # 0.35.0, and the neighbour search below found its fence rows near the Bungalow (49,420-49,580 R, low, filmed in
        # fog) and before Kate's (54,370-54,454 R) and copied their 1 m set-back in front of barriers the 2023 rows put
        # 3-5 m off; the 2022 bank row at Laurel Bank exit (14,068-14,148 L, set-back 0) stood where the barrier stands.
        # far_setback then dropped the barriers (2023 1026.6 s, 1119.1 s, 294.4 s: barriers SEEN). With this on, an edge
        # put behind a barrier is never nearer the road than the barrier's set-back + floor_m (SURVEY_SETBACK metres,
        # written as a metre figure where no class fits), and the neighbour search skips 2022 rows below med or noted fog.
        # ESTIMATED: the edge's distance behind the barrier. false = as 0.35.0.
        fl_ = self.c.get("barrier_backing_floor") or {}
        floor_on = bool(fl_.get("enabled", False))
        floor_m = float(fl_.get("floor_m", 0.5))
        solid = [r for r in rows_ if r["kind"] == "edge" and SURVEY_EDGE.get(r["value"]) and not (
            floor_on and r.get("film") == BACKING_FILM and (r.get("confidence") not in ("med", "high")
                                                            or re.search(r"\bfog", r.get("notes", ""), re.I)))]
        by_side = {}
        for r in solid:
            m_ = (float(r["station_from_m"]) + float(r["station_to_m"])) / 2
            for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                by_side.setdefault(sd, []).append((m_, r))
        for sd in by_side:
            by_side[sd].sort(key=lambda t: t[0])
        # scenery.barrier_backing_from_film (15 Dec, 2022 road-car film pass; docs/film-2022-car-findings-1.md CONTRADICTS 3):
        # the April 2022 road-car lap (open roads, no race barriers) saw the permanent edge itself along 0.85 km where the
        # race films saw only barriers (2,660-2,770 L, 9,400-9,480 L, 10,560-10,620 R ...). Its solid edge rows over the
        # barrier's stretch and side are the edge behind it, clipped to the barrier row, before the barrier's notes or a
        # neighbour. At low confidence, so a race film row that saw the edge itself still wins. SEEN (2022): the edge;
        # ESTIMATED: that it still stands behind the barrier. false = notes and neighbours only, as staging-0.35.
        backing = {}
        if self.c.get("barrier_backing_from_film", True):
            for r in rows_:
                if r.get("film") == BACKING_FILM and r["kind"] == "edge" and SURVEY_EDGE.get(r["value"]) and \
                        r.get("confidence") in ("med", "high"):
                    for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                        backing.setdefault(sd, []).append((*sorted((float(r["station_from_m"]), float(r["station_to_m"]))), r))
        out_, n_note, n_near, n_film = [], 0, 0, 0
        n_floor = 0

        def floored(q_, bar_):
            """q_ (a backing row) no nearer the road than the barrier row bar_'s set-back + floor_m."""
            nonlocal n_floor
            if not floor_on:
                return q_
            need = BARRIER_BACK_M.get(str(bar_.get("setback") or "").strip(), setback_m(bar_.get("setback"), 0.25)) + floor_m
            if setback_m(q_.get("setback"), 1.0) >= need:
                return q_
            n_floor += 1
            return {**q_, "setback": setback_class(need)}
        for r in rows_:
            out_.append(r)
            if r["kind"] != "edge" or r["value"] != "barrier_temp":
                continue
            if backing:
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                got_ = 0.0
                for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                    for a2, b2, q in backing.get(sd, []):
                        lo_, hi_ = max(a, a2), min(b, b2)
                        if hi_ - lo_ < 5.0:
                            continue
                        out_.append(floored({**q, "side": sd, "station_from_m": f"{lo_:.0f}", "station_to_m": f"{hi_:.0f}",
                                             "film": r["film"], "confidence": "low",
                                             "notes": f"{q.get('notes', '')} | edge behind barrier from {BACKING_FILM} "
                                                      f"({q.get('t_from_s', '')} s)"}, r))
                        got_ += hi_ - lo_
                        n_film += 1
                if got_ >= 0.8 * (b - a) * (2 if r["side"] == "B" else 1):
                    continue                    # the 2022 film covers the barrier's stretch: no guess from notes or neighbours
            v = next((val for pat, val in named if re.search(pat, r.get("notes", ""), re.I)), None)
            if v:
                n_note += 1
                out_.append(floored({**r, "value": v, "confidence": "low", "setback": r["setback"] or "1"}, r))
                continue
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                cand = [(min(abs(m_ - a), abs(m_ - b)), q) for m_, q in by_side.get(sd, [])]
                cand = [c_ for c_ in cand if c_[0] <= 80.0]
                if cand:
                    q = min(cand, key=lambda c_: c_[0])[1]
                    out_.append(floored({**r, "side": sd, "value": q["value"], "height": q["height"], "setback": q["setback"],
                                         "confidence": "low", "notes": r.get("notes", "") + " | edge behind barrier from a neighbour"}, r))
                    n_near += 1
        self.stats["survey_edge_behind_barrier"] = {"from_notes": n_note, "from_neighbour": n_near, "from_film": n_film,
                                                    "floored": n_floor}
        return out_

    def _gateposts(self, gaps, st0, surface, P, lay):
        """Gateposts at the ends of a film opening (drive, field gate) cut in a drawn edge, and a five-bar gate
        across a field gate (review-v16k 5c: the gaps were bare). Placed only where the edge is drawn on both
        sides of the gap. Posts: stone pillars at drives, timber at field gates (ESTIMATED: the films show both)."""
        from landmark_models import _abox
        n_post, n_gate, n_dup = 0, 0, 0
        dedupe = float(self.c.get("gate_dedupe_m", 25.0))
        v2_ = wall_v2(self.c)
        for col, side, sg in ((0, "L", 1.0), (1, "R", -1.0)):
            # furniture audit (13 Dec 2026): the two films log the same gate or drive 5-25 m apart, and both were drawn,
            # one of them in a hedge where neither film shows a gate. The better-ranked sighting is drawn (gate_dedupe_m;
            # 0 = as before). The gap the other cut in the edge stays (the edge passes are not changed here).
            kept_ = []
            for g_ in sorted(gaps.get(side, []), key=lambda g: -(g[5] if len(g) > 5 else 0)):
                a_, b_, kind = g_[:3]
                film_ = g_[4] if len(g_) > 4 else ""
                if kind in ("drive", "field_gate") and dedupe > 0 and any(
                        k_[2] == kind and k_[3] != film_ and abs((a_ + b_) / 2 - k_[0]) < dedupe for k_ in kept_):
                    n_dup += 1
                    continue
                kept_.append(((a_ + b_) / 2, 0, kind, film_, g_))
            for *_, g_ in kept_:
                a_, b_, kind = g_[:3]
                notes_ = (g_[3] if len(g_) > 3 else "").lower()
                if kind not in ("drive", "field_gate"):
                    continue
                if kind == "field_gate" and pg_mod.part(self.c, "gate_needs_note") and not pg_mod.leaf_wanted(notes_):
                    # T-083: the film's note names no gate ("gap in hedge", "sandy track into field"): the opening
                    # stays open; a note naming piers or pillars gets the piers, as at a drive
                    self.stats["field_gates_no_leaf"] = self.stats.get("field_gates_no_leaf", 0) + 1
                    if not pg_mod.names_piers(notes_):
                        continue
                    kind = "drive"
                ia, ib = int(np.searchsorted(st0, a_)), int(np.searchsorted(st0, b_))
                if ia < 3 or ib > len(st0) - 4 or ib <= ia:
                    continue
                # gates_t137 (T-137, scenery.gates_t137): film field gates hung where the edge is drawn on one side only,
                # at the stations listed (Ballahutchin 4,853 L: the metal field gate at the start of the left wall, open
                # verge before it; SEEN 2023 123.1 s, car 2022 324.6 s). false = as lap 0.40.22 (both sides needed)
                g137_ = self.c.get("gates_t137") or {}
                one_side_ = kind == "field_gate" and g137_.get("enabled", False) and any(
                    sd_ == side and abs((a_ + b_) / 2 - float(m_)) <= float(w_) for m_, sd_, w_ in g137_.get("at") or [])
                if not (self.lined[ia - 3:ia, col].any() and self.lined[ib:ib + 3, col].any()) and not (
                        one_side_ and (self.lined[ia - 3:ia, col].any() or self.lined[ib:ib + 3, col].any())):
                    if one_side_:
                        self.stats["gates_t137_no_edge"] = self.stats.get("gates_t137_no_edge", 0) + 1
                    continue                                    # no wall or hedge either side: nothing to hang a gate on
                if one_side_:
                    self.stats["gates_t137"] = self.stats.get("gates_t137", 0) + 1
                k = (ia + ib) // 2
                o = self.half[k] + 1.0
                c = np.array([self.pe[k] + sg * self.le[k] * o, self.pn[k] + sg * self.ln[k] * o])
                u = np.array([self.te[k], self.tn[k]])
                span = float(np.clip(b_ - a_, 2.8, 5.0))
                z = float(surface(c[0], c[1])[0])
                if kind == "field_gate":
                    # the look the film's notes give (furniture audit): white, timber or metal; else as before
                    lk_ = "steel_white" if "white" in notes_ else "pole_wood" if re.search(r"timber|wood", notes_) else \
                        "steel_grey" if re.search(r"metal|galvan|steel", notes_) else ("steel_grey" if (ia % 3) else "pole_wood")
                    pgc_ = pg_mod.cfg(self.c)
                    if pgc_ and pgc_.get("gate_looks", True):
                        # T-083: the gate's own words (a "metal gate with timber posts" is metal; "white notices" are not
                        # a white gate); timber in the films' pale weathered grey; no word = galvanised
                        lk_ = pg_mod.gate_look(notes_, pgc_.get("timber_look", "sill_stone"))
                    sf.five_bar_gate(lay, c, u, z, P, span=span - 0.3, look=lk_,
                                     post=(pgc_ or {}).get("post_look", "pole_wood") if pgc_ and pgc_.get("gate_looks", True)
                                     else "pole_wood")
                    n_gate += 1
                    n_post += 2
                    if pg_mod.part(self.c, "piers_need_wall") and pg_mod.names_piers(notes_):
                        # T-083: the film shows the gate hung between piers ("timber gate between stone piers", 2023
                        # onboard 143.4 s at 6,150 R): a pier each side, in the note's look, held for the walls like any
                        hd_ = float(np.arctan2(u[1], u[0]))
                        pl_ = pg_mod.pier_look(notes_)
                        for s_ in (-1, 1):
                            q = c + u * s_ * (span / 2 + 0.35)
                            pg_mod.want_pier(self, x=float(q[0]), y=float(q[1]), look=pl_ or "stone_manx", h=1.45, z0=-0.2,
                                             heading=hd_, layer="Furniture",
                                             cap="v2" if (v2_["enabled"] and v2_["pier_caps"].get("enabled", True)) else "flat",
                                             src="gate_pier", film_piers=True, look_fixed=pl_ is not None)
                        self.stats["field_gate_piers"] = self.stats.get("field_gate_piers", 0) + 2
                    continue
                hd = float(np.arctan2(u[1], u[0]))
                for s_ in (-1, 1):
                    q = c + u * s_ * (span / 2 + 0.25)
                    pl_ = "render_white" if re.search(r"white|render", notes_) else "stone_manx" if re.search(r"stone|slate", notes_) \
                        else ("stone_manx" if ia % 4 else "render_white")
                    if pg_mod.part(self.c, "piers_need_wall"):
                        pl_ = pg_mod.pier_look(notes_) or pl_
                        # T-083: the post waits for the walls (piers_gates.resolve): it stands against one, moves onto
                        # the end of one within snap_m, or is not drawn
                        pg_mod.want_pier(self, x=float(q[0]), y=float(q[1]), look=pl_, h=1.45, z0=-0.2, heading=hd,
                                         layer="Furniture", cap="v2" if (v2_["enabled"] and v2_["pier_caps"].get("enabled", True))
                                         else "flat", src="gatepost", film_piers=pg_mod.names_piers(notes_),
                                         look_fixed=pg_mod.pier_look(notes_) is not None)
                        n_post += 2
                        continue
                    _abox(lay, "Furniture", pl_, q[0], q[1], z - 0.2, P, 0.5, 0.5, 1.45, hd)
                    if v2_["enabled"] and v2_["pier_caps"].get("enabled", True):
                        pier_cap(lay, "Furniture", pl_ if pl_ == "render_white" else "concrete", q[0], q[1], z + 1.25, P, 0.5, hd)
                    else:
                        _abox(lay, "Furniture", "concrete", q[0], q[1], z + 1.25, P, 0.58, 0.58, 0.08, hd)
                    n_post += 2
        self.stats["gateposts"] = n_post
        self.stats["field_gates"] = n_gate
        self.stats["gates_same_opening_other_film"] = n_dup

    def _roadside(self, lay, surface, P):
        """Walls, hedges and banks from the roadside log, where the map and the canopy data left the
        roadside empty. The log gives a stretch of road and a side, not a position, so each is drawn
        along the road just beyond the edge (or beyond the pavement)."""
        path = getattr(self, "work", self.root) / "data/roadside_reference.csv"
        s_map = getattr(self, "s_map", None)
        if not self.c["use_roadside_log"] or not path.exists() or s_map is None:
            return
        to_new = getattr(self, "to_new", None)
        step = float(np.median(np.diff(self.st)))
        every = max(1, int(round(2.0 / step)))
        runs, metres = 0, 0.0
        race_runs = 0
        panel_rows = []
        for r in csv.DictReader(path.open()):
            spec = ROADSIDE.get(r["feature"])
            # v16r: the race barriers come from the film survey (pipeline/dressing.py survey_barriers), not this older log
            race = RACE_DAY.get(r["feature"]) if self.c["race_day"] and not self.c.get("race_barriers_from_survey", True) else None
            if not race and (not spec or r["race_only"] == "1" or r["continuity"] != "continuous"):
                continue
            a, b = float(r["station_from_m"]), float(r["station_to_m"])
            if to_new is not None:
                a, b = float(to_new(a)[0]), float(to_new(b)[0])
            if not (np.isfinite(a) and np.isfinite(b)) or b <= a:
                continue
            if race:
                # Race-day furniture stands in front of whatever lines the road, and across side-road
                # mouths. It goes in its own "RaceDay" objects so the layer can be left out of the game.
                mat, h, w, out = race
                mat = race_colour(r["feature"], mat, r.get("notes") or "") if self.c.get("race_colours", True) else mat
                panels = r["feature"] in PANEL_FEATURES
                if r["offset_m"]:
                    out = float(r["offset_m"])               # distance beyond the road edge, from the log
                if r["height_m"]:
                    h = float(r["height_m"])
                if r["feature"] in ("straw_bales", "padded_bale") and mat == "air_fence_blue":
                    h, w = max(h, 1.2), 0.6                  # sheeted block barrier in place of bales
                for col, side in ((0, 1.0), (1, -1.0)):
                    if r["side"] not in ("B", "L" if col == 0 else "R"):
                        continue
                    on = (s_map >= a) & (s_map <= b)
                    if col == getattr(self, "pit_side", 0):
                        on &= ~self.pit_rows
                    if panels:                              # placed after the walls, where there is a gap
                        panel_rows.append((on, col, out if r["offset_m"] else None))
                        continue
                    along = self.st - self.st[on][0] if on.any() else self.st
                    if r["continuity"] == "intermittent":
                        on &= (along % 50.0) < 20.0                    # 20 m placed, 30 m clear
                    elif r["continuity"] == "single":
                        mid = (self.st[on][0] + self.st[on][-1]) / 2 if on.any() else 0.0
                        on &= np.abs(self.st - mid) <= SINGLE_LENGTH_M.get(r["feature"], 12.0) / 2
                    for run in _runs(on):
                        k = run[::every] if len(run) > 2 * every else run[[0, -1]]
                        if len(k) < 2:
                            continue
                        o = self.half[k] + out + w / 2
                        d = np.c_[self.pe[k] + side * self.le[k] * o, self.pn[k] + side * self.ln[k] * o]
                        if mat in AD_CARRIERS:
                            # Printed boards: one advert slot per ~12 m board (assets/hoardings)
                            n_ = max(2, int(round(12.0 / (step * every))) + 1)
                            for p0 in range(0, len(d) - 1, n_ - 1):
                                m_ = ad_slot(float(self.st[k[min(p0, len(k) - 1)]]), mat)
                                self._wall(lay, d[p0:p0 + n_], h, w, m_, surface, P, kind="RaceDay")
                        else:
                            for p0 in range(0, len(d) - 1, 100):
                                self._wall(lay, d[p0:p0 + 101], h, w, mat, surface, P, kind="RaceDay")
                        race_runs += 1
                continue
            mat, h, w = spec
            if r["height_m"]:
                h = float(r["height_m"])
            for col, side in ((0, 1.0), (1, -1.0)):
                if r["side"] not in ("B", "L" if col == 0 else "R"):
                    continue
                free = (s_map >= a) & (s_map <= b) & ~self.pit_rows & ~self.mouth[:, col] & ~self.lined[:, col] & ~self.surveyed[:, col]
                for run in _runs(free):
                    if len(run) * step < self.c["roadside_min_run_m"]:
                        continue
                    k = run[::every]
                    gap = np.array([self.flavour(int(i)).get("edge_to_boundary_m", 1.0) for i in k])
                    o = self.half[k] + np.where(self.pav[k, col], self.pw_at(k, col) + 0.3, gap) + w / 2
                    d = np.c_[self.pe[k] + side * self.le[k] * o, self.pn[k] + side * self.ln[k] * o]
                    for p0 in range(0, len(d) - 1, 100):           # pieces of about 200 m, so they cull well
                        self._wall(lay, d[p0:p0 + 101], h, w, mat, surface, P)
                    self.lined[run, col] = True
                    runs += 1
                    metres += len(run) * step
        if self.c["race_day"]:
            race_runs += self._gap_barriers(lay, surface, P, panel_rows, step, every)
        self.stats["race_day_pieces"] = race_runs
        self.stats["roadside_log_runs"] = runs
        self.stats["roadside_log_km"] = round(metres / 1000, 1)

    def _tree(self, lay, x, y, z, P, h=None, rad=None, species=None, full=False, over=False, rad_k=1.0, named=False):
        """One tree of a species (styles.SPECIES): trunk plus a crown shaped for the species, in the
        veg_leaf atlas. Crowns are irregular (each ring point jittered) so no two trees match.

        12 Dec, item 5 (trees as the films show them; the accuracy pass: "trees too thin", "canopy over the road
        missing"):
        - full: a tree the film puts at the roadside. Its crown is the species' full drawing on every card, it starts
          lower (the films' edge trees are in leaf from 2-3 m: 8,000 m, 33,700 m, 36,300 m), the trunk is stouter.
        - over: its crown reaches past the centre line, so the crowns of the two sides meet (2023 film 11,400 m,
          28,100 m, 33,700 m: tunnels). The film row decides where (`canopy_over_road`, "trees overhead").
        - A crown that would hang over the carriageway is lifted clear of it (4.65 m, as lorries keep real ones): before,
          clear_carriageway deleted every card with a corner over the road under 4.2 m, whole crown cards with it
          (v16r: 2,068 crown faces and 1,258 cluster faces gone, all on the trees nearest the road, which stood as
          bare trunks). A tree too short to be lifted is drawn narrower instead.
        - Paid for with the trunks: beyond scenery.trunk_full_m (35 m) from the centre line a trunk is three sides in
          one piece (6 triangles, was 20), and only trees within 25 m cast a trunk shadow.
        SEEN: where trees stand at the edge and where they close over the road. ESTIMATED: every size.
        Tree kinds (T-015, scenery.tree_kinds): the kind the films show on this run and side (data/tree_kinds.csv,
        pipeline/tree_kinds.py) sets where the crown's leaves start, the drawing, the stem's shade, ivy and species."""
        rng = self._prng("tree", x, y)                # T-065: the tree's own numbers, by its place (off: the shared stream)
        if getattr(self, "_hull_kd", None) is None:
            self._hull_kd = cKDTree(np.c_[self.pe, self.pn])
        tkf = self._tree_kind_form(x, y, h, species, named=named)
        if tkf is not None and not self.stable_woods():
            # the tree's own generator (one draw from the shared one, whatever the tree draws), so a species the kind
            # changes does not shift the draws of the trees after it
            rng = np.random.default_rng(int(self.rng.integers(1 << 31)) ^ (int(abs(x) * 97 + abs(y) * 389) % (1 << 30)))
        if tkf is not None:
            if tkf["drop"]:
                return
            species = tkf["species"]
        h = rng.uniform(7, 13) if h is None else h
        sp = SPECIES[species or "sycamore"]
        rad = (h * sp["rad"] * rng.uniform(0.85, 1.15)) if rad is None or species else rad
        rad *= float(rad_k)                         # tree kinds: a kept tree of a thinned wood spreads a little wider
        shape = sp["shape"]
        veg = self.c.get("film_verdure", True)
        d_c, i_c = self._hull_kd.query((x, y))
        d_edge = float(d_c - self.half[i_c])        # metres beyond the road edge
        broad = shape in ("round", "oval", "windswept")
        base_f = sp["base"]
        if veg and full and broad:
            base_f = min(base_f, (2.0 + 0.07 * h) / h)      # leaves from 2.5-3 m on a roadside tree
            rad *= 1.2                                      # grown in the open, not in a wood: a wide crown
        base_pre = base_f
        if tkf is not None and broad and tkf["crown_from"] is not None and not over:
            # the films' roadside woods and hedgerow trees are in leaf from near the ground (wood_full 0.6-1.6 m), not on
            # 6-8 m of bare stem as the species' woodland crown base drew them (Chris's drive 17 Dec, 2,571 m)
            base_f = min(base_f, tkf["crown_from"] / max(h, 1.0))
        cb = z + h * base_f                         # crown base
        # the shadow hull keeps the species' crown base: a hull taken down to a lowered crown (1-2 m) is tall and steep,
        # its dapple texture (mapped from above) runs into streaks down its sides, and it shades the neighbouring crowns
        # dark from top to foot (T-015 coordinator review, Glen Helen 13,850 m R and Braddan 2,250 m R)
        cb_hull = z + h * base_pre
        floor = None
        if veg and broad and over:
            rad = max(rad, float(d_c) + rng.uniform(0.3, 1.8))      # past the centre line
            rad = min(rad, 0.62 * h)
        surf = getattr(self, "_surf", None)
        if veg and broad and surf is not None and rad * 1.35 > d_edge - 0.3 and d_edge > -0.5:
            if getattr(self, "_road_z", None) is None:
                self._road_z = surf(self.pe, self.pn)
            j0, j1 = max(i_c - 5, 0), min(i_c + 6, len(self.pe))
            clear = float(self._road_z[j0:j1].max()) + 4.65
            if z + h - clear >= max(2.5, 0.28 * h):
                floor = clear
                cb = max(cb, clear + 0.2 + rng.uniform(0.0, 1.0))   # the cards start 0.2 m under the crown base
                self.stats["trees_lifted_over_road"] = self.stats.get("trees_lifted_over_road", 0) + 1
            else:
                rad = max((d_edge - 0.3) / 1.35, 0.8)
                self.stats["trees_narrowed_at_road"] = self.stats.get("trees_narrowed_at_road", 0) + 1
        lean = np.zeros(2)
        if shape == "windswept":                    # bent away from the prevailing south-westerly
            lean = np.array([0.7, 0.7]) * rad * 0.35
            if floor is not None or d_edge < rad * 1.5:
                lean = lean * 0.0                   # not into the road
        # trunk: five sides in two pieces, a root flare up to about 0.8 m, then tapering with a slight bend
        # (Run 12 stills: the three-sided straight prism read as a post). ESTIMATED shape.
        tr = 0.12 + 0.012 * h
        if veg and (full or over) and broad:
            tr = 0.15 + 0.017 * h                   # roadside trees in the films are old: 0.6-0.9 m through at 12-16 m
        far_trunk = veg and d_c > float(self.c.get("trunk_full_m", 35.0))
        if veg and (full or over) and broad and ((self.c.get("near_trees") or {}).get("form_v2") or {}).get("enabled", False) \
                and (self.c.get("near_trees") or {}).get("enabled", False):
            tr *= float(((self.c["near_trees"]["form_v2"].get("girth") or {}).get(species or "sycamore", 1.0)))
        # Near-road trees (14 Dec, scenery.near_trees; review-v0.20.0 and capture review 0.19.2 WP8: "flat-slab trunks",
        # "crown card planes", "crowns too regular, too lime"). A tree within near_trees.within_m of the road edge gets
        # a round trunk (trunk_sides, smooth-shaded), carried up into the crown far enough to cover the stem painted on
        # its crown cards (that flat painted stem above the old 0.6 m stub was the slab the rider saw), and its own
        # generator for the new draws, so nothing else in the scenery moves when the switch is turned.
        nt = self.c.get("near_trees") or {}
        nrt = None
        if veg and nt.get("enabled", False) and d_edge < float(nt.get("within_m", 30.0)) and shape != "palm":
            nrt = {"rng": np.random.default_rng(int(abs(x) * 1009 + abs(y) * 7919) % (2 ** 32))}
            self.stats["near_road_trees"] = self.stats.get("near_road_trees", 0) + 1
        sides = 5
        if nrt is not None:
            sides = int(nt.get("trunk_sides", 10))
            far_trunk = False
        # Tree form v2 (15 Dec, near_trees.form_v2; docs/scenery.md "Tree form v2"). The films' roadside trees lean,
        # most toward the road and its light (2023 onboard 9,000 m Greeba, 15,787-16,041 m "ivy-clad trees lean over
        # road"), are stout for their height and often ivy-clad to the fork (7,300 m R, 9,000 m L, 15,900 m); their
        # crowns are dark beneath and in the heart. Each tree's own generator, so nothing else in the scenery moves.
        f2 = (nt.get("form_v2") or {}) if (veg and nt.get("enabled", False)) else {}
        f2 = f2 if f2.get("enabled", False) and shape != "palm" else {}
        f2r = np.random.default_rng(int(abs(x) * 331 + abs(y) * 1777) % (2 ** 32)) if f2 else None
        if f2 and broad and shape != "windswept":
            to_rd = np.array([self.pe[i_c] - x, self.pn[i_c] - y])
            to_rd /= max(np.linalg.norm(to_rd), 1e-9)
            a_l = f2r.uniform(0, 2 * np.pi)
            dir_l = np.array([math.cos(a_l), math.sin(a_l)])
            if d_edge < float(f2.get("lean_road_within_m", 8.0)) and f2r.random() < float(f2.get("lean_road", 0.6)):
                dir_l = 0.8 * to_rd + 0.2 * dir_l
                dir_l /= max(np.linalg.norm(dir_l), 1e-9)
            lo_d, hi_d = f2.get("lean_deg", [1.0, 7.0])
            lean = dir_l * math.tan(math.radians(f2r.uniform(lo_d, hi_d))) * max(cb - z, 1.0)
            comp = float(np.dot(lean, to_rd))
            if floor is None and comp > 0 and rad * 1.35 > d_edge - comp - 0.3:
                lean = lean - to_rd * comp          # a crown not lifted clear of the road does not lean into it
            self.stats["trees_form_v2"] = self.stats.get("trees_form_v2", 0) + 1
        ivy = None
        if f2 and nrt is not None and broad and f2.get("ivy"):
            iv = f2["ivy"]
            share = float(iv.get("film_share", 0.85)) if self._ivy_at(x, y, i_c) else float(iv.get("share", 0.3))
            if tkf is not None and tkf["basis"] == "film":
                share = max(share, tkf["ivy"]) if self._ivy_at(x, y, i_c) else tkf["ivy"]   # the kind's row (ivy yes/no)
            if f2r.random() < share:
                ivy = (np.array(iv.get("tint", [0.40, 0.52, 0.30]), float), f2r.uniform(*iv.get("height", [0.35, 0.9])))
                self.stats["trees_ivy"] = self.stats.get("trees_ivy", 0) + 1
        ang = np.linspace(0, 2 * np.pi, 4 if far_trunk else sides + 1)[:-1] + rng.uniform(0, 1)
        top_tr = z + (h * 0.92 if shape in ("palm", "cone") else max(cb - z + 0.6, 1.5))
        if nrt is not None and shape not in ("palm", "cone"):
            # the painted stem reaches 25 % up the crown card (leafart.crown: trunk_top = CY + 0.55 RY) from its foot,
            # 0.2 m under the crown base; the round trunk goes a little past it (ESTIMATED share: trunk_into_crown)
            top_tr = max(top_tr, cb + float(nt.get("trunk_into_crown", 0.3)) * (z + h - cb))
        top_limb = top_tr                           # where the near trees' 3D limbs leave the stem (as before)
        if f2 and broad and f2.get("trunk_to_fork", False) and self.c.get("leaf_cards", True) \
                and trees_mod.fork_share(species or "sycamore") is not None:
            # review-v0.32.0 4 (with config/materials.yaml settings.tree_form_v2_fix.stem): the crown card no longer paints
            # the stem below the fork, so the 3D trunk goes up to the highest fork the species' drawings put on the card
            # (trees.fork_share; crown cards stand from cb - 0.2 to the crown top + 0.2, trees.crown_cards)
            top_c = cb + (z + h - cb) * (0.7 if shape == "windswept" else 1.0)
            share = trees_mod.fork_share(species or "sycamore", first_only=bool(veg and (full or over)))
            if tkf is not None and tkf["low"] and (species or "sycamore", 1) in trees_mod.CROWN_CELL and not (full or over):
                # tree kinds: every card shows the woodland-edge drawing, forked low (trees.fork_share low)
                share = trees_mod.fork_share(species or "sycamore", low=True)
                top_tr = max(cb - 0.2 + share * (top_c - cb + 0.4), z + 1.5)
            top_tr = max(top_tr, cb - 0.2 + share * (top_c - cb + 0.4))
            self.stats["trunks_to_fork"] = self.stats.get("trunks_to_fork", 0) + 1
        bend = rng.normal(0, 0.06 * h, 2) * (0.3 if shape in ("cone", "palm") else 1.0)
        z_fl = z + min(0.8, (top_tr - z) * 0.3)
        rings = [(z - 0.3, 1.35, np.zeros(2)), (z_fl, 1.0, bend * 0.1),
                 (top_tr, 0.55 if shape in ("cone", "palm") else 0.62, lean * 0.5 + bend * 0.5)]
        if f2 and broad and shape != "windswept":
            # the stem carries the lean all the way to the crown (it stood straight and the crown slid sideways), a
            # wider root flare and a stronger taper (ESTIMATED: f2 taper)
            k_l = min((top_tr - z) / max(cb - z, 0.5), 1.25)
            rings = [(z - 0.3, 1.5, np.zeros(2)), (z_fl, 1.0, lean * 0.08 + bend * 0.1),
                     (top_tr, float(f2.get("taper", 0.5)), lean * k_l + bend * 0.5)]
        if nrt is not None:
            # a ring at mid height: the stem tapers and bends in two steps, not one straight cone (round trunk)
            zm = z_fl + (top_tr - z_fl) * 0.5
            rings.insert(2, (zm, (1.0 + rings[-1][1]) / 2 + 0.03, lean * 0.2 + bend * 0.3 + nrt["rng"].normal(0, 0.04, 2)))
        if far_trunk:
            rings = [(z - 0.3, 1.25, np.zeros(2)), rings[-1]]
            self.stats["far_trunks"] = self.stats.get("far_trunks", 0) + 1
        cs = [np.array([math.cos(a), math.sin(a)]) * tr for a in ang]
        # tree kinds: a stem in the shade of a wood or a closed canopy is dark (2023 onboard 9,000 m, 15,900 m, 25,500 m:
        # dark ivy columns), not the pale grey post the bark texture drew lit in full (drive 17 Dec, 2,571 m). ESTIMATED.
        bark_k = float(tkf["bark"]) if (tkf is not None and shape not in ("palm",)) else 1.0
        if ivy is None and bark_k < 0.999:
            ivy = (np.ones(3), 0.0)
        fam_b = family_of(sp["bark"]) if ivy is not None else None
        if fam_b is not None:
            z_iv = z + ivy[1] * (top_tr - z)                # ivy solid to here, fading out over the next 1.5 m

            def ivy_k(zq):
                w_ = float(np.clip((zq - z_iv) / 1.5, 0.0, 1.0))
                return tuple(float(min(ft * bark_k * (iv_ * (1 - w_) + w_), 1.0)) for ft, iv_ in zip(fam_b[1], ivy[0]))
        for (za, fa, oa), (zb, fb, ob) in zip(rings[:-1], rings[1:]):
            for p0, p1 in zip(cs, cs[1:] + cs[:1]):
                a0, a1, b0, b1 = p0 * fa + oa, p1 * fa + oa, p0 * fb + ob, p1 * fb + ob
                quad = [P(x + a0[0], y + a0[1], za), P(x + a1[0], y + a1[1], za), P(x + b1[0], y + b1[1], zb), P(x + b0[0], y + b0[1], zb)]
                if fam_b is not None:
                    lay.mesh("Trees", fam_b[0], x, y).face(quad, np.array([*(p0 + p1), 0.0]), None,
                                                           [ivy_k(za), ivy_k(za), ivy_k(zb), ivy_k(zb)])
                else:
                    lay.look("Trees", sp["bark"], x, y, quad, np.array([*(p0 + p1), 0.0]), corners=False)
        leaf = sp["leaf"]
        cx, cy = x + lean[0], y + lean[1]
        top = z + h
        if shape != "palm" and self.c.get("leaf_cards", True):
            # Alpha-tested leaf cards (pipeline/trees.py): crossed silhouettes always, surface clusters
            # in "TreesNear" objects that the game drops beyond rf2.tree_near_lod_out_m (350 m).
            if shape == "windswept":
                top = cb + (top - cb) * 0.7
            if shape == "umbrella":
                cb = z + h * 0.6
            # trees beside the road (makeover #9: the crossed cards showed close up): more clusters, and limbs from
            # the trunk top into the crown, seen through the gaps. ESTIMATED; knob scenery.near_tree_m (0 = off).
            near_m = float(self.c.get("near_tree_m", 20.0))
            near = False
            if near_m > 0:
                near = d_c < near_m + rad
            if near and shape not in ("cone",):
                for j in range(int(rng.integers(3, 5)) + (2 if veg and over else 0)):
                    az = rng.uniform(0, 2 * np.pi) + j * 2.1
                    f_r = min((top_limb - z) / max(top_tr - z, 1e-6), 1.0)   # trunk_to_fork: limbs leave as before
                    root = np.array([x + rings[-1][2][0] * f_r, y + rings[-1][2][1] * f_r, top_limb - 0.3])
                    tip = np.array([cx + math.cos(az) * rad * rng.uniform(0.5, 0.75), cy + math.sin(az) * rad * rng.uniform(0.5, 0.75),
                                    cb + (top - cb) * rng.uniform(0.35, 0.7)])
                    ax_ = (tip - root) / max(np.linalg.norm(tip - root), 1e-9)
                    e1 = np.cross(ax_, [0.0, 0.0, 1.0])
                    e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-6 else np.array([1.0, 0.0, 0.0])
                    e2 = np.cross(ax_, e1)
                    r0, r1 = tr * 0.45, tr * 0.12
                    segs = [(root, tip, r0, r1, 4)]
                    if f2 and f2.get("limb_forks", True):
                        # form v2: thicker limbs, each forking once 55-70 % out into a thinner one toward the rim
                        r0, r1 = tr * 0.55, tr * 0.16
                        mid_ = root + (tip - root) * f2r.uniform(0.55, 0.7)
                        az2 = az + f2r.choice([-1, 1]) * f2r.uniform(0.5, 1.0)
                        tip2 = np.array([cx + math.cos(az2) * rad * f2r.uniform(0.7, 0.95), cy + math.sin(az2) * rad * f2r.uniform(0.7, 0.95),
                                         cb + (top - cb) * f2r.uniform(0.45, 0.8)])
                        segs = [(root, tip, r0, r1, 4), (mid_, tip2, tr * 0.22, tr * 0.06, 3)]
                    for root_, tip_, r0_, r1_, ns_ in segs:
                        ax_ = (tip_ - root_) / max(np.linalg.norm(tip_ - root_), 1e-9)
                        e1 = np.cross(ax_, [0.0, 0.0, 1.0])
                        e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-6 else np.array([1.0, 0.0, 0.0])
                        e2 = np.cross(ax_, e1)
                        for q in range(ns_):
                            c0 = math.cos(q * 2 * np.pi / ns_) * e1 + math.sin(q * 2 * np.pi / ns_) * e2
                            c1 = math.cos((q + 1) * 2 * np.pi / ns_) * e1 + math.sin((q + 1) * 2 * np.pi / ns_) * e2
                            lay.look("Trees", sp["bark"], x, y, [P(*(root_ + c0 * r0_)), P(*(root_ + c1 * r0_)), P(*(tip_ + c1 * r1_)),
                                                                 P(*(tip_ + c0 * r1_))], c0 + c1, corners=False)
                self.stats["near_trees"] = self.stats.get("near_trees", 0) + 1
            n_cl = 11 if near else None
            if veg:
                # clusters: 14 on a film roadside tree, 11 on other trees beside the road, 6 further out and 4 beyond
                # scenery.trunk_full_m, where nearer crowns hide most of them (pays for the roadside trees)
                n_cl = 14 if (full or over) and broad else 11 if near else 4 if far_trunk else 6
                if f2 and f2.get("clusters"):
                    # form v2: fewer, gappier clusters on the trees beside the road (the windows in the cluster drawing and
                    # the limbs show through instead): pays for the limbs' forks in alpha area (ESTIMATED counts)
                    c2_ = f2["clusters"]
                    n_cl = int(c2_.get("roadside", 12)) if (full or over) and broad else int(c2_.get("near", 9)) if near else n_cl
            if nrt is not None:
                tr_ = nrt["rng"]
                if nt.get("card_align", True):
                    nrt["road"] = math.atan2(float(self.tn[i_c]), float(self.te[i_c]))
                nrt["mirror"] = bool(nt.get("mirror", True))
                if float(nt.get("cluster_face", 1.2)) > 0:
                    # toward the rider coming up the road (against the heading) and a little toward the road
                    t_ = np.array([float(self.te[i_c]), float(self.tn[i_c])])
                    to_ = np.array([self.pe[i_c] - x, self.pn[i_c] - y])
                    to_ /= max(np.linalg.norm(to_), 1e-9)
                    f_ = -0.8 * t_ + 0.6 * to_
                    nrt["face"] = f_ / max(np.linalg.norm(f_), 1e-9)
                    nrt["face_w"] = float(nt.get("cluster_face", 1.2))
                tv = nt.get("tint")
                if tv:
                    # per tree: a darker or lighter crown and a little less yellow-green (the films' roadside crowns
                    # are deep olive in shade, not one lime: 2023 onboard 12,300 m, 28,800 m). ESTIMATED amounts.
                    k_ = tr_.uniform(*tv.get("value", [0.82, 1.02]))
                    base_ = tv.get("mean", [0.96, 0.94, 0.9])
                    hue_ = tr_.uniform(-1, 1) * float(tv.get("hue", 0.04))
                    nrt["tint"] = (min(base_[0] * k_ * (1 + hue_), 1.0), min(base_[1] * k_, 1.0),
                                   min(base_[2] * k_ * (1 - hue_), 1.0))
            if f2:
                # form v2: every tree's cards dark at the crown's foot and in its low clusters, light at the top, each card
                # a little off the tree's hue (vertex colour; needs VERTEXCOLOR on veg_crowns / veg_clusters, config/
                # materials.yaml pbr.scenery.materials). A tree away from the road gets a tint of its own too.
                if nrt is None:
                    nrt = {"rng": f2r}
                    tv = nt.get("tint")
                    if tv and f2.get("colour_all", True):
                        k_ = f2r.uniform(*tv.get("value", [0.82, 1.02]))
                        base_ = tv.get("mean", [0.96, 0.94, 0.9])
                        hue_ = f2r.uniform(-1, 1) * float(tv.get("hue", 0.04))
                        nrt["tint"] = (min(base_[0] * k_ * (1 + hue_), 1.0), min(base_[1] * k_, 1.0), min(base_[2] * k_ * (1 - hue_), 1.0))
                nrt["shade"] = tuple(f2.get("card_shade", [0.70, 1.04]))
                nrt["cl_shade"] = tuple(f2.get("cluster_shade", [0.68, 1.05]))
                nrt["hue_card"] = float(f2.get("hue_card", 0.05))
            # scenery.fill_rate.deep_crowns / deep_clusters (0.36): a tree more than from_m beyond the road edge, in the woods
            # behind the roadside ones, gets two crown cards at right angles and fewer clusters (default off)
            fr_ = self.c.get("fill_rate") or {}
            dcr_, dcl_ = fr_.get("deep_crowns") or {}, fr_.get("deep_clusters") or {}
            n_cards, keep_cl = 3, None
            if dcr_.get("enabled", False) and d_edge > float(dcr_.get("from_m", 30.0)) and not (full or over):
                n_cards = int(dcr_.get("cards", 2))
                self.stats["deep_crowns"] = self.stats.get("deep_crowns", 0) + 1
            if dcl_.get("enabled", False) and d_edge > float(dcl_.get("from_m", 30.0)) and not (full or over):
                keep_cl = int(dcl_.get("clusters", 2))
                self.stats["deep_clusters"] = self.stats.get("deep_clusters", 0) + 1
            if tkf is not None and tkf["back"] and not (full or over):
                # tree kinds: a tree in the woods behind the roadside ones (beyond back_from_m of the edge) is seen through
                # and over the trees in front: two crown cards at right angles and back_clusters leaf clusters (the 0.36
                # deep switches, here on with the kinds). Paid for the roadside crowns that now reach the ground.
                tkc = self.c.get("tree_kinds") or {}
                n_cards = min(n_cards, int(tkc.get("back_crown_cards", 2)))
                keep_cl = int(tkc.get("back_clusters", 2)) if keep_cl is None else min(keep_cl, int(tkc.get("back_clusters", 2)))
                self.stats["tree_kinds_back"] = self.stats.get("tree_kinds_back", 0) + 1
            ncl_ = fr_.get("near_clusters") or {}
            if ncl_.get("enabled", False) and veg and (near or ((full or over) and broad)):
                # scenery.fill_rate.near_clusters (0.36): fewer leaf clusters on the roadside and near trees, whose cards are
                # the largest on screen in a tree tunnel (Governor's Bridge, the lap's worst cut-out view); default off
                k_ = int(ncl_.get("roadside", 8)) if ((full or over) and broad) else int(ncl_.get("near", 6))
                keep_cl = k_ if keep_cl is None else min(keep_cl, k_)
                self.stats["near_clusters_cut"] = self.stats.get("near_clusters_cut", 0) + 1
            rad_c = rad
            cf_ = self.c.get("conifer_form") or {}
            if cf_.get("enabled", False) and shape == "cone":
                # conifer_form (T-057, review-v0.37.0 3.1): the films' garden cypresses and shelter-belt conifers are broad
                # (about 1:3 width to height), the 0.37.0 cones near-black columns (1:5 to 1:8). Wider cards (width_k by
                # species), two at right angles (a third less card area from any side, which pays for the width), and the
                # crown's foot less dark. ESTIMATED: every number. enabled: false = as 0.37.0
                rad_c = rad * float((cf_.get("width_k") or {}).get(species, 1.0))
                n_cards = min(n_cards, int(cf_.get("cards", 2)))
                if nrt is not None and nrt.get("shade") is not None:
                    nrt["shade"] = (max(nrt["shade"][0], float(cf_.get("shade_lo", 0.86))), nrt["shade"][1])
                self.stats["conifer_form_trees"] = self.stats.get("conifer_form_trees", 0) + 1
            crown_cards(lay.mesh("Trees", "veg_crowns", x, y), lay.mesh("TreesNear", "veg_clusters", x, y),
                        P, rng, species or "sycamore", cx, cy, z, h, rad_c, cb, top, clusters=n_cl,
                        full=veg and broad and (full or over or near or bool(tkf and tkf["full"])), floor=floor, near=nrt,
                        cards=n_cards, keep_clusters=keep_cl,
                        drawing=(1 if (tkf is not None and tkf["low"] and not (full or over)) else None))
            tk_under = tkf is not None and tkf.get("under", False)
            if veg and floor is not None and d_edge > 1.2 and (rng.random() < 0.65 or tk_under):
                # under a lifted crown: the low boughs, ivy and young growth round the stem on the sides away from the
                # carriageway (2023 film 15,787-16,041 m "ivy-clad trees"; 33,700 m). Two crossed cards of the species'
                # drawing, one along the road and one across it that stops 0.4 m short of the road edge. ESTIMATED.
                away = np.array([x - self.pe[i_c], y - self.pn[i_c]])
                away /= max(np.linalg.norm(away), 1e-9)
                along = np.array([-away[1], away[0]])
                wa = min(rad * rng.uniform(0.9, 1.3), 7.0)
                hw = min(rad * rng.uniform(0.35, 0.55), 3.0)
                top_s = floor + 1.4                              # into the crown's underside
                h_s = min(top_s - (z + rng.uniform(1.0, 2.2)), wa * 0.8)
                sk_draw = 0
                if tk_under:
                    # tree kinds: on a wood_full or tunnel run the growth under a lifted crown stands on the ground (the
                    # woodland-edge drawing, leaves to its foot), not 1-2 m up in the air
                    h_s = top_s - (z - 0.15)
                    sk_draw = 1 if (species or "sycamore", 1) in trees_mod.CROWN_CELL else 0
                if h_s > 1.8:
                    from trees import _card, crown_rect
                    z0_ = top_s - h_s
                    w2 = max(2 * hw, h_s * 0.8)
                    sh_ = max(0.0, w2 / 2 - (d_edge - 0.4))      # the card across the road stops 0.4 m short of its edge
                    far_m = lay.mesh("Trees", "veg_crowns", x, y)
                    upz = np.array([0.0, 0.0, 1.0])
                    _card(far_m, P, (x + away[0] * 0.2, y + away[1] * 0.2, z0_), np.array([*along, 0.0]), upz, wa, h_s,
                          crown_rect(species or "sycamore", sk_draw))
                    _card(far_m, P, (x + away[0] * sh_, y + away[1] * sh_, z0_), np.array([*away, 0.0]), upz, w2, h_s * rng.uniform(0.85, 1.0),
                          crown_rect(species or "sycamore", sk_draw))
                    self.stats["tree_skirts"] = self.stats.get("tree_skirts", 0) + 1
            elif tk_under and broad and d_edge > 1.0:
                # tree kinds, undergrowth (T-015): on the films' wood_full and tunnel runs the space under the roadside
                # crowns is filled with young growth, holly, bramble and ivy (2023 onboard 2,420-2,602 both sides, 9,000 m,
                # 13,229-14,106 m, 25,457-25,645 m R): one card of the species' woodland-edge drawing, 2.2-3.8 m tall, along
                # the road at the stem, so the rider does not see through the wood to bare stems and lawn. ESTIMATED sizes.
                from trees import _card, crown_rect
                tgt = np.array([float(self.te[i_c]), float(self.tn[i_c]), 0.0])
                tkc_ = self.c.get("tree_kinds") or {}
                lo_u, hi_u = tkc_.get("under_height_m", [2.2, 3.8])
                h_u = min(float(rng.uniform(lo_u, hi_u)), max(cb - z + 1.5, 1.5))
                w_u = float(np.clip(rad * rng.uniform(1.2, 1.7), 3.0, 7.0))
                dr_ = 1 if (species or "sycamore", 1) in trees_mod.CROWN_CELL else 0
                sh_u = float(tkc_.get("under_shade", 0.62))
                tint_u = [tuple(c_ * k_ for c_ in (0.92, 0.95, 0.88)) for k_ in (sh_u, sh_u, sh_u + 0.18, sh_u + 0.18)]
                _card(lay.mesh("Trees", "veg_crowns", x, y), P, (x, y, z - 0.15), tgt, np.array([0.0, 0.0, 1.0]), w_u, h_u + 0.15,
                      crown_rect(species or "sycamore", dr_), mass=(x, y, z + h_u / 2), up_weight=0.45, tint=tint_u,
                      trim=trees_mod._trim_of("veg_crowns", crown_rect(species or "sycamore", dr_), trees_mod.CROWN_GX, trees_mod.CROWN_GY),
                      round_k=trees_mod.CROWN_ROUND[0])        # T-074 crown_open: lit as a mass, not a board along the road
                self.stats["tree_kinds_undergrowth"] = self.stats.get("tree_kinds_undergrowth", 0) + 1
            self._tree_hull(lay, x, y, z, P, cx, cy, max(cb, min(cb_hull, top - 1.0)), top, rad, tr, trunk=not veg or d_c < 25.0)
            return

        def ring(zr, r_, n, jit=0.18):
            aa = np.linspace(0, 2 * np.pi, n + 1)[:-1] + rng.uniform(0, 1)
            rr = r_ * rng.uniform(1 - jit, 1 + jit, n)
            return [P(cx + math.cos(t) * q, cy + math.sin(t) * q, zr + rng.uniform(-0.15, 0.15) * r_) for t, q in zip(aa, rr)]

        def fan(apex, rg, up):
            for k in range(len(rg)):
                a_, b_ = rg[k], rg[(k + 1) % len(rg)]
                out = (a_ + b_) / 2 - apex
                lay.look("Trees", leaf, x, y, [a_, b_, apex], out + np.array([0, 0, rad if up else -rad]), corners=False)

        def band(r1, r2):
            for k in range(len(r1)):
                a_, b_, c_, d_ = r1[k], r1[(k + 1) % len(r1)], r2[(k + 1) % len(r2)], r2[k]
                out = (a_ + b_ + c_ + d_) / 4 - P(cx, cy, 0.0)
                out[2] = 0.0
                lay.look("Trees", leaf, x, y, [a_, b_, c_, d_], out, corners=False)
        top = z + h
        if shape in ("round", "oval", "windswept", "umbrella"):
            if shape == "windswept":
                top = cb + (top - cb) * 0.7
            if shape == "umbrella":
                cb = z + h * 0.6
            span = top - cb
            r1 = ring(cb + span * 0.35, rad, 6)
            r2 = ring(cb + span * 0.72, rad * (0.8 if shape != "oval" else 0.85), 6)
            fan(P(cx, cy, cb), r1, False)
            band(r1, r2)
            fan(P(cx, cy, top), r2, True)
        elif shape == "cone":
            r1 = ring(cb, rad, 6, 0.1)
            fan(P(cx, cy, z + h * 0.68), r1, True)
            fan(P(cx, cy, cb + 0.3), r1, False)
            r2 = ring(z + h * 0.5, rad * 0.62, 6, 0.1)
            fan(P(cx, cy, top), r2, True)
        elif shape == "palm":
            n = 7
            for k in range(n):
                t = 2 * np.pi * k / n + rng.uniform(0, 0.5)
                d = np.array([math.cos(t), math.sin(t)])
                tip = P(cx + d[0] * rad * 1.6, cy + d[1] * rad * 1.6, top - rad * 0.5 + rng.uniform(-0.3, 0.6))
                side = np.array([-d[1], d[0]]) * 0.12
                base_a, base_b = P(cx + side[0], cy + side[1], top), P(cx - side[0], cy - side[1], top)
                lay.look("Trees", leaf, x, y, [base_a, base_b, tip], np.array([0, 0, 1.0]), corners=False)
                lay.look("Trees", leaf, x, y, [base_b, base_a, tip], np.array([0, 0, -1.0]), corners=False)

    def _tree_kind_form(self, x, y, h, species, named=False):
        """The tree kind's form for a tree at (x, y) (pipeline/tree_kinds.py), or None with scenery.tree_kinds off.
        Stats: tree_kinds_by_kind (trees per kind and basis), tree_kinds_dropped (film 'none' runs)."""
        tkc = self.c.get("tree_kinds") or {}
        if not tkc.get("enabled", False):
            return None
        if getattr(self, "_tk", None) is None:
            path = getattr(self, "work", self.root) / tkc.get("data", "data/tree_kinds.csv")
            self._tk = tree_kinds.TreeKinds.load(path)
            self.stats["tree_kinds_rows"] = len(self._tk)
            # the drawings the texture step writes (config/materials.yaml settings.tree_form_v3): the low trunk matches them
            import leafart
            mp_ = self.root / "config/materials.yaml"
            if mp_.exists():
                leafart.FORM_V3[0] = bool(((yaml.safe_load(mp_.read_text(encoding="utf-8")) or {}).get("settings") or {})
                                          .get("tree_form_v3", False))
        d_c, i_c = self._hull_kd.query((x, y))
        d_edge = float(d_c - self.half[i_c])
        side = "L" if (x - self.pe[i_c]) * self.le[i_c] + (y - self.pn[i_c]) * self.ln[i_c] > 0 else "R"
        row = self._tk.at(float(self.st[i_c]), side)
        cd = getattr(self, "_canopy_dense", None)
        wood = bool(cd is not None and sample_arr(cd["D"], cd["T"], x, y) > 0.55)
        trng = np.random.default_rng(int(abs(x) * 7477 + abs(y) * 2081) % (2 ** 32))
        f = tree_kinds.form(row, trng, species or "sycamore", d_edge, tkc, woodland=wood, species_ok=tuple(SPECIES))
        if f["species"] not in SPECIES:
            f["species"] = species or "sycamore"
        # named (0.40.1, 19 Dec 2026): a tree placed by a landmark that names its species (config/landmarks.yaml type:
        # tree) keeps it: the landmark's note is the film's word for that one tree (the Crosby's red-leaved tree at
        # 7,688 m R was drawn green, review-v0.40.0 point 5). scenery.tree_kinds.landmark_species_kept: false = swapped
        # like any other tree where no film row names the species, as 0.40.0.
        if named and species in tree_kinds.STRONG and tkc.get("landmark_species_kept", True):
            f["species"] = species
            self.stats["tree_kinds_landmark_species_kept"] = self.stats.get("tree_kinds_landmark_species_kept", 0) + 1
        elif f["species"] in tree_kinds.STRONG and not (row is not None and f["species"] in
                                                         tree_kinds._named_species(row, tuple(SPECIES))):
            # a species that stands out (copper beech, cordyline...) where no film row on this side names it: a common
            # broadleaf instead (coordinator review 17 Dec 2026, Union Mills)
            f["species"] = tree_kinds.pick(trng, tree_kinds.BROADLEAF_MIX)
            f["strong_swapped"] = True
        elif f["species"] in tree_kinds.STRONG:
            # a species that stands out, named by the run: at most one per strong_per_m of the run and side
            n_ = getattr(self, "_tk_strong", None)
            if n_ is None:
                n_ = self._tk_strong = {}
            key_ = (row["station_from_m"], row["side"], f["species"])
            span_ = float(row["station_to_m"]) - float(row["station_from_m"])
            cap_ = max(1, int(span_ // float(tkc.get("strong_per_m", 200))))
            if n_.get(key_, 0) >= cap_:
                f["species"] = tree_kinds.pick(trng, tree_kinds.BROADLEAF_MIX)
                self.stats["tree_kinds_strong_capped"] = self.stats.get("tree_kinds_strong_capped", 0) + 1
            else:
                n_[key_] = n_.get(key_, 0) + 1
                self.stats["tree_kinds_strong_drawn"] = self.stats.get("tree_kinds_strong_drawn", 0) + 1
        if f.get("strong_swapped"):
            self.stats["tree_kinds_strong_swapped"] = self.stats.get("tree_kinds_strong_swapped", 0) + 1
        st_ = self.stats.setdefault("tree_kinds_by_kind", {})
        k_ = f"{f['kind']}/{f['basis']}"
        st_[k_] = st_.get(k_, 0) + 1
        if f["drop"]:
            self.stats["tree_kinds_dropped"] = self.stats.get("tree_kinds_dropped", 0) + 1
        return f

    def _ivy_at(self, x, y, i_c):
        """True where a film row on this side of the road names ivy in its note (data/roadside_survey.csv; SEEN: 2023
        onboard 15,787-16,041 m "ivy-clad trees lean over road", Governor's "ivy wall"), within 10 m of its stations."""
        runs = getattr(self, "_ivy_runs", None)
        if runs is None:
            runs = []
            path = getattr(self, "work", self.root) / "data/roadside_survey.csv"
            if path.exists():
                for r in csv.DictReader(path.open(encoding="utf-8")):
                    if "ivy" not in (r.get("notes") or "").lower():
                        continue
                    try:
                        a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                    except ValueError:
                        continue
                    for sd in ("L", "R") if r["side"] in ("B", "both") else (r["side"],):
                        runs.append((a - 10.0, b + 10.0, sd))
            self._ivy_runs = runs
        if not runs:
            return False
        st_ = float(self.st[i_c])
        sd_ = "L" if (x - self.pe[i_c]) * self.le[i_c] + (y - self.pn[i_c]) * self.ln[i_c] > 0 else "R"
        return any(a <= st_ <= b and sd == sd_ for a, b, sd in runs)

    def _tree_hull(self, lay, x, y, z, P, cx, cy, cb, top, rad, tr, trunk=True):
        """Shadow hull of a tree near the road (review-v15 2.4): a closed blob per crown (a six-sided ring
        between two apexes, 12 triangles) and a four-sided trunk (8), in "TreeShadow" objects that only cast
        (ShadowObject in the .scn), never drawn. Solid casters at every detail level, so the road is dappled
        under trees at any setting, and cheaper than casting from the cut-out leaf cards.
        Out to scenery.tree_shadow_m from the centreline; 0 turns the hulls off."""
        reach = float(self.c.get("tree_shadow_m", 60.0))
        if reach <= 0:
            return
        if getattr(self, "_hull_kd", None) is None:
            self._hull_kd = cKDTree(np.c_[self.pe, self.pn])
        if self._hull_kd.query((x, y))[0] > reach + rad:
            return
        m = lay.mesh("TreeShadow", "shadow_hull", x, y)
        rng = self._prng("tree_hull", x, y)           # T-065: by place (off: the shared stream)
        mid = cb + (top - cb) * 0.45
        ang = np.linspace(0, 2 * np.pi, 7)[:-1] + rng.uniform(0, 1)
        ring = [P(cx + math.cos(a) * rad * 0.9, cy + math.sin(a) * rad * 0.9, mid) for a in ang]
        lo, hi = P(cx, cy, cb), P(cx, cy, top)
        nt = self.c.get("near_trees") or {}
        dap = nt.get("dapple") or {}
        # scenery.tree_shade_sheet (T-038, 18 Dec night). Chris, 17 and 18 Dec: "Trees are flashing", "Shade on trees
        # still flickering"; and part of T-074's "interlocking slats". The crown's caster was a closed blob round the
        # crown itself, so every leaf card of the crown passed through it: the card was in the blob's shadow inside it
        # and in the sun outside, split along the straight line where the flat card met a flat face of the blob, and
        # with the leaf-gap cut-out that edge shimmers as the shadow map moves with the car. SEEN offline (T-015, T-074:
        # straight dark wedges and streaks on the crowns at 13,850 m, the streaks gone at shadows Low). Now the caster is
        # two flat sheets just UNDER the crown's cards (the same outline seen from above, one facing up and one down
        # as the blob's two halves did), so a crown never shades its own cards; the road and verge are shaded as before
        # (ESTIMATED: at a low sun the shade is a little shorter, the blob's height no longer adds to it). A crown that
        # carries leaves below its own canopy base (woodland-edge drawings) has those in the sheet's shade: dark beneath.
        # enabled: false = the 0.39.1 blobs.
        sheet = self.c.get("tree_shade_sheet") or {}
        flat = bool(sheet.get("enabled", False))
        z_top = cb - float(sheet.get("below_m", 0.25))        # the crown's cards start 0.2 m under its base (trees.crown_cards)
        z_bot = z_top - float(sheet.get("gap_m", 0.25))
        if flat:
            self.stats["tree_shade_sheets"] = self.stats.get("tree_shade_sheets", 0) + 1
        if nt.get("enabled", False) and dap.get("enabled", False):
            # Dappled shade (14 Dec, near_trees.dapple; capture review 0.19.2 WP8, review-v0.20.0: "no dappled light on
            # the road under canopies"; 2023 onboard 28,800 m and 12,300 m, 2025 "tree tunnel, sun-dappled road"). The
            # crown blob goes to kind TreeDapple, material shadow_dapple: a cut-out of leaf-gap holes, mapped from
            # above (u, v = east, north / tile_m), cast as Texture (performance.shadows TreeDapple), so sun flecks fall
            # through it onto the road and verge. Still cast only, never drawn: no pixels on screen, no overdraw.
            # The trunk stays a solid hull. The lower faces take the pattern shifted, so the two layers' gaps differ.
            md = lay.mesh("TreeDapple", "shadow_dapple", x, y)
            tile = float(dap.get("tile_m", 9.0))
            # a ragged ring (dapple.sides, radius 0.75-1.05 of the crown's), so the shade's outline is not a hexagon;
            # the tree's own generator, so the scenery's shared draws do not move
            hr = np.random.default_rng(int(abs(x) * 613 + abs(y) * 4517) % (2 ** 32))
            ns = int(dap.get("sides", 9))
            ang_d = np.linspace(0, 2 * np.pi, ns + 1)[:-1] + hr.uniform(0, 1)
            rr_d = rad * hr.uniform(0.75, 1.05, ns)
            ring_w = [(cx + math.cos(a) * q, cy + math.sin(a) * q) for a, q in zip(ang_d, rr_d)]
            ring = [P(e_, n_, mid + hr.uniform(-0.1, 0.1) * rad) for e_, n_ in ring_w]

            def uv(e_, n_, off):
                return (e_ / tile + off, n_ / tile + off * 0.6)
            up_ = np.array([0.0, 0.0, 1.0])
            for k in range(ns):
                a_, b_ = ring[k], ring[(k + 1) % ns]
                (ae, an), (be, bn) = ring_w[k], ring_w[(k + 1) % ns]
                if flat:                                     # T-038: two sheets under the crown, the same outline from above
                    md.face([P(ae, an, z_top), P(be, bn, z_top), P(cx, cy, z_top)], up_,
                            [uv(ae, an, 0.0), uv(be, bn, 0.0), uv(cx, cy, 0.0)])
                    md.face([P(be, bn, z_bot), P(ae, an, z_bot), P(cx, cy, z_bot)], -up_,
                            [uv(be, bn, 0.37), uv(ae, an, 0.37), uv(cx, cy, 0.37)])
                    continue
                out = (a_ + b_) / 2 - P(cx, cy, mid)
                md.face([a_, b_, hi], out + np.array([0, 0, rad]), [uv(ae, an, 0.0), uv(be, bn, 0.0), uv(cx, cy, 0.0)])
                md.face([b_, a_, lo], out - np.array([0, 0, rad]), [uv(be, bn, 0.37), uv(ae, an, 0.37), uv(cx, cy, 0.37)])
            self.stats["dappled_hulls"] = self.stats.get("dappled_hulls", 0) + 1
        else:
            for k in range(6):
                a_, b_ = ring[k], ring[(k + 1) % 6]
                if flat:                                     # T-038: as above, solid
                    we = [(cx + math.cos(a) * rad * 0.9, cy + math.sin(a) * rad * 0.9) for a in (ang[k], ang[(k + 1) % 6])]
                    m.face([P(*we[0], z_top), P(*we[1], z_top), P(cx, cy, z_top)], np.array([0.0, 0.0, 1.0]))
                    m.face([P(*we[1], z_bot), P(*we[0], z_bot), P(cx, cy, z_bot)], np.array([0.0, 0.0, -1.0]))
                    continue
                out = (a_ + b_) / 2 - P(cx, cy, mid)
                m.face([a_, b_, hi], out + np.array([0, 0, rad]))
                m.face([b_, a_, lo], out - np.array([0, 0, rad]))
        sq = [np.array([math.cos(a), math.sin(a)]) * tr for a in np.linspace(0, 2 * np.pi, 5)[:-1] + 0.4]
        for p0, p1 in zip(sq, sq[1:] + sq[:1]) if trunk else ():
            m.face([P(x + p0[0], y + p0[1], z), P(x + p1[0], y + p1[1], z), P(cx + p1[0], cy + p1[1], cb),
                    P(cx + p0[0], cy + p0[1], cb)], np.array([*(p0 + p1), 0.0]))

    def _clump(self, lay, x, y, z, P, h, r, look):
        """A low shrub clump (gorse, heather, bracken): crossed cut-out cards (pipeline/trees.py,
        atlas veg_shrubs), or a five-sided dome with scenery.leaf_cards: false."""
        rng = self._prng("clump", x, y)               # T-065: by place (off: the shared stream)
        v2_ = ((self.c.get("moor_cover") or {}).get("v2") or {})
        if v2_.get("enabled") and v2_.get("shrubs_above", True) and self.c.get("moor_look", True) and \
                z > float(self.c.get("moor_bank_above_m", 230.0)):
            # Mountain look v2: the flavour heather/bracken and the mapped-scrub gorse above the moor line are drawn as
            # moor plants (v2a renders 47,500 and 51,000: the leafy blobs of veg_shrubs were the dark dots on the hill)
            if self._no_mountain_shrubs():                     # T-076: no shrub above the moor line at all
                self.stats["moor_shrubs_left_out"] = self.stats.get("moor_shrubs_left_out", 0) + 1
                return
            import moorart
            lk = {"gorse_flower": "gorse", "gorse": "gorse", "heather": "heather", "bracken": "bracken"}.get(look, "tussock")
            if lk == "gorse" and self._moor_fit() and self._moor_gorse_share(z, 1.0) <= 0.0:
                # film_fit: mapped scrub on the high moor is heath and moor grass, not gorse (films); picked by place
                u_ = (math.sin(float(x) * 12.9898 + float(y) * 78.233) * 43758.5453) % 1.0
                lk = "heather" if u_ < float(self._moor_fit().get("scrub_heather", 0.4)) else "tussock"
            if not hasattr(self, "_st_tree"):
                self._st_tree = cKDTree(np.c_[self.pe, self.pn])
            i_ = int(self._st_tree.query([x, y])[1])
            (h0, h1), (r0, r1) = moorart.SIZES[lk]
            hq, rq = self._moor_size(lk, min(h, h1), min(r, r1), x, y)
            kd = self._moor_kind(hq, rq, x, y)
            m0 = lay.mesh(kd, "veg_moor", x, y)
            m0.mark_near = True
            m1 = lay.mesh(kd, "veg_moor", x, y, lod=1)
            moorart.clump(m0, m1, P, rng, lk, x, y, z, hq, rq, self._moor_tint(np.c_[[x], [y]])[0],
                          foot=moorart.foot_of(lk, float(v2_.get("foot", 0.62))), facing=(-self.te[i_], -self.tn[i_]))
            self.stats["moor_shrubs_as_moor"] = self.stats.get("moor_shrubs_as_moor", 0) + 1
            return
        if self.c.get("leaf_cards", True):
            shrub_cards(lay.mesh("Shrubs", "veg_shrubs", x, y), P, rng, look, x, y, z, h, r)
            return
        aa = np.linspace(0, 2 * np.pi, 6)[:-1] + rng.uniform(0, 1)
        rg = [P(x + math.cos(t) * r * rng.uniform(0.8, 1.2), y + math.sin(t) * r * rng.uniform(0.8, 1.2), z + h * 0.45) for t in aa]
        base = [P(x + math.cos(t) * r * 0.9, y + math.sin(t) * r * 0.9, z - 0.1) for t in aa]
        apex = P(x, y, z + h)
        for k in range(5):
            a_, b_ = rg[k], rg[(k + 1) % 5]
            out = (a_ + b_) / 2 - apex
            lay.look("Shrubs", look, x, y, [a_, b_, apex], out + np.array([0, 0, r]), corners=False)
            lay.look("Shrubs", look, x, y, [base[k], base[(k + 1) % 5], b_, a_], np.array([*(((a_ + b_) / 2 - apex)[:2]), 0.0]),
                     corners=False)

    def _side_roads(self, lay, surface, P):
        """The first side_road_m of every road in self.junction_list: a ribbon of road that starts flush
        in the junction mouth (the corridor's own verge strip is tarmac there, see face_material), and a
        boundary each side of it beyond the bellmouth: garden walls in built-up stretches, hedges, stone
        walls or sod banks in the country, nothing on the open Mountain. Boundaries are by rule."""
        self.junctions()
        from shapely.geometry import LineString as LS
        built = unary_union([g for _, g in self.buildings]).buffer(1.2) if self.buildings else None
        roads = unary_union([LS(d) for _, d, _ in self._side_pieces]) if self._side_pieces else None
        n = 0
        jl_ = getattr(self, "junction_layouts", None)
        for cls, d, ed in self._side_pieces:
            w = SIDE_ROAD_WIDTH[cls]
            if jl_ is None or not jl_.owns_line(d):          # T-009: a junction layout draws its own arms
                self._ribbon(lay, d, ed, w, surface, P)
            n += 1
            if not self.c.get("side_road_boundaries", True) or cls == "track" and len(d) < 8:
                continue
            if jl_ is not None and not jl_.rule_boundaries(d):
                continue                                     # T-036: the layout says what lines its arms (walls, none)
            i, _, _ = surface.station_offset(d[:, 0], d[:, 1])
            i0 = int(i[int(np.argmin(np.abs(ed)))])
            fl = self.flavour(i0)
            town = bool(self.pav_area[i0].any()) if hasattr(self, "pav_area") else False
            if fl.get("open_moor") or (fl.get("exposed") and not town and float(surface(d[:1, 0], d[:1, 1])[0]) > 250):
                continue
            seed_ = (round(float(d[0, 0])), round(float(d[0, 1])))
            seed_ = (self.__dict__.get("_t106_seed") or {}).get(seed_, seed_)    # T-106: a moved line keeps its pick
            pick = rng_for(("sideroad", *seed_)).random()
            if town:
                mat, h, th, gap = ("wall_house", 1.0, 0.3, 2.0) if pick < 0.6 else ("stone_wall", 1.1, 0.5, 2.0)
            else:
                mat, h, th, gap = (("hedge", 1.7, 1.0, 1.0) if pick < 0.5 else ("stone_wall", 1.1, 0.5, 0.8)
                                   if pick < 0.8 else ("bank", 1.3, 1.6, 1.2))
            t = np.gradient(d, axis=0)
            t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
            nrm = np.c_[-t[:, 1], t[:, 0]]
            for sgn in (1.0, -1.0):
                line = d + nrm * sgn * (w / 2 + gap)
                li, lo_, _ = surface.station_offset(line[:, 0], line[:, 1])
                keep = (np.abs(lo_) - self.half[li] > self.c["mouth_depth_m"] + 1.0)      # beyond the bellmouth
                if built is not None:
                    keep &= ~shapely.contains_xy(built, line[:, 0], line[:, 1])
                if jl_ is not None:                                              # T-009: off a junction's pad
                    keep &= ~jl_.covers(line[:, 0], line[:, 1], 1.0)
                if roads is not None:                                            # not across another side road
                    other = roads.difference(LS(d).buffer(0.5)).buffer(SIDE_ROAD_WIDTH["residential"] / 2 + 1.0)
                    if not other.is_empty:
                        keep &= ~shapely.contains_xy(other, line[:, 0], line[:, 1])
                for run in _runs(keep):
                    if len(run) >= 4:
                        self._wall(lay, line[run], h, th, mat, surface, P)
        import csv as _csv
        if self.junction_list and getattr(self, "out_dir", None):
            with (self.out_dir / "junctions.csv").open("w", newline="") as f:
                wr = _csv.DictWriter(f, fieldnames=list(self.junction_list[0]))
                wr.writeheader()
                wr.writerows(self.junction_list)
        return n

    def _ribbon(self, lay, d, ed, width, surface, P):
        t = np.gradient(d, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        nrm = np.c_[-t[:, 1], t[:, 0]] * (width / 2)
        L, R = d + nrm, d - nrm
        # under the course surface and the tarmac of the mouth, then up through it to lie 4 cm proud of the ground
        depth = self.c["mouth_depth_m"]
        lift = np.where(ed < 0, -0.06, -0.06 + 0.10 * smoothstep(ed / max(depth - 1.0, 1.0)))
        zl = surface(L[:, 0], L[:, 1]) + lift
        zr = surface(R[:, 0], R[:, 1]) + lift
        zc = surface(d[:, 0], d[:, 1]) + lift
        zl, zr = np.maximum(zl, zc - 0.25), np.maximum(zr, zc - 0.25)
        zl, zr = np.minimum(zl, zc + 0.25), np.minimum(zr, zc + 0.25)      # a road is nearly level across
        # how far each point is beyond the course's edge, along the side road (a road that runs beside the course stays
        # within a few metres of its edge for a long way: measured along the ribbon from where it leaves the edge)
        cum = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        k0 = int(np.argmin(np.abs(ed)))
        past = np.where(ed < 0, ed, np.maximum(ed, cum - cum[k0]))
        for k in range(len(d) - 1):         # mouth asphalt to junction_surface.first_m, the side road's own beyond
            m = lay.mesh("SideRoads", self.junction_material(0.5 * float(past[k] + past[k + 1])), *d[len(d) // 2])
            m.face([P(*L[k], zl[k]), P(*R[k], zr[k]), P(*R[k + 1], zr[k + 1]), P(*L[k + 1], zl[k + 1])], up_vec())

    def _zebra(self, lay, i, surface, P):
        e, n = self.pe[i], self.pn[i]
        h = self.half[i]
        m = lay.mesh("Markings", "paint_white", e, n)
        for o in np.arange(-h + 0.3, h - 0.3, 1.0):
            pts = []
            for ds_, do in ((-1.25, 0), (1.25, 0), (1.25, 0.5), (-1.25, 0.5)):
                x = e + self.te[i] * ds_ + self.le[i] * (o + do)
                y = n + self.tn[i] * ds_ + self.ln[i] * (o + do)
                pts.append((x, y))
            pts = np.array(pts)
            z = surface(pts[:, 0], pts[:, 1]) + 0.012
            m.face([P(*pts[k], z[k]) for k in range(4)], up_vec())

    def _centre_line(self, lay, surface, P):
        step = float(np.median(np.diff(self.st)))
        dash, gap = self.c["centre_dash_m"], self.c["centre_gap_m"]
        s = self.st - self.st[0]
        on = (s % (dash + gap)) < dash
        w = 0.05
        zc = surface(self.pe, self.pn) + 0.012
        for k in range(len(s) - 1):
            if not (on[k] and on[k + 1]) or self.pit_rows[k]:
                continue
            m = lay.mesh("Markings", "paint_white", self.pe[k], self.pn[k])
            a = [self.pe[k] + self.le[k] * w, self.pn[k] + self.ln[k] * w]
            b = [self.pe[k] - self.le[k] * w, self.pn[k] - self.ln[k] * w]
            c = [self.pe[k + 1] - self.le[k + 1] * w, self.pn[k + 1] - self.ln[k + 1] * w]
            dd = [self.pe[k + 1] + self.le[k + 1] * w, self.pn[k + 1] + self.ln[k + 1] * w]
            m.face([P(*a, zc[k]), P(*b, zc[k]), P(*c, zc[k + 1]), P(*dd, zc[k + 1])], up_vec())
        del step


# ---------------------------------------------------------------------- small helpers
WALL_V2 = {"enabled": True,
           "edge_coping": {"enabled": True, "share_of_rough": 0.6, "thick_m": [0.08, 0.22], "stand_m": [0.14, 0.30],
                           "gap_m": 0.03, "share_green": 0.15,
                           # 15 Dec (review-v0.32.0 finding 3): stones on edge only where seen; enabled: false = 0.32.0
                           "seen_only": {"enabled": True, "seen": [], "thick_m": [0.04, 0.08], "stand_m": [0.10, 0.18],
                                         "gap_m": 0.01, "top_jitter_m": 0.03,
                                         "crenel": {"thick_m": [0.12, 0.20], "stand_m": [0.08, 0.14], "gap_m": 0.12},
                                         "moss_tint": [0.93, 0.97, 0.90], "moss_share": 0.3,
                                         "village_copings": {"wall_white": "flat"}}},
           "moss": {"enabled": True, "foot_tint": [0.80, 0.90, 0.70], "grime_tint": [0.84, 0.82, 0.74],
                    "top_tint": [0.82, 0.92, 0.72]},
           "village": {"enabled": True, "copings": {"wall_house": "flat", "wall_white": "cap", "wall_brick": "flat"}},
           "pier_caps": {"enabled": True}}


def hedges_v2_part(c, part):
    """The part's settings of scenery.hedges_v2 (T-014, 18 Dec 2026; docs/hedges.md) when the block and the part are on,
    else None."""
    hv = c.get("hedges_v2") or {}
    if not hv.get("enabled", False):
        return None
    p_ = hv.get(part)
    if not isinstance(p_, dict) or not p_.get("enabled", True):
        return None
    return p_


def hedge_billow(s_all, seed, style, c):
    """Hedges v2 billow (T-014): the top of an uncut hedge as a row of bush crowns, not one smooth line. Crowns stand
    crown_m apart (each as wide as its spacing), each rising a random 0.4-1.0 of amp x the hedge's height; the row's
    mean is taken off, so the hedge's mean height (the film class) stays. A share of the height to add along s_all
    (zeros when the part is off). SEEN (2023 onboard 387.4 s Handley's 18,470 m R, 2022 car film 1092.5 s; 2023 90.6 s,
    3,150 m both sides; 660.1 s Kerrowmoar): tops of hawthorn and hazel crowns 2-6 m wide, 0.3-0.8 m proud of the
    dips between them. The 0.36 top (wanders over 9-18 m and 3-5.5 m, rare dips and bursts) read as one smooth line
    at 20-100 m. ESTIMATED: the sizes. Its own random numbers, so nothing else moves."""
    p_ = hedges_v2_part(c, "billow")
    s_all = np.asarray(s_all, float)
    if p_ is None or len(s_all) < 3 or s_all[-1] < float(p_.get("min_len_m", 8.0)):
        return np.zeros(len(s_all))
    amp = float((p_.get("amp") or {}).get(style, (p_.get("amp") or {}).get("-", 0.13)))
    lo, hi = (float(v_) for v_ in p_.get("crown_m", [2.5, 5.5]))
    rr = rng_for(("hedge_billow", *seed))
    b = np.zeros(len(s_all))
    at = rr.uniform(0.0, hi)
    bl133_ = hedge_forms.part("billow")
    while at < s_all[-1] + hi:
        sp = rr.uniform(lo, hi)
        a_ = rr.uniform(0.4, 1.0)
        x = np.clip(np.abs(s_all - at) / (0.6 * sp), 0.0, 1.0)
        # T-133 billow: the crowns meet in rounded dips (smooth max), not a V at a 2 m point
        b = hedge_forms.smax(b, a_ * np.sqrt(1.0 - x * x), float(bl133_["soft_k"])) if bl133_ is not None else \
            np.maximum(b, a_ * np.sqrt(1.0 - x * x))
        at += sp
    return amp * (b - float(b.mean()))


def wall_v2(c):
    """scenery.near_detail.walls.detail_v2 merged over WALL_V2 (each part's dict over its default; edge_coping.seen_only
    over its own default too)."""
    v = (((c.get("near_detail") or {}).get("walls") or {}).get("detail_v2"))
    if v is False:
        v = {"enabled": False}
    v = v if isinstance(v, dict) else {}
    out = {k: (dict(d_, **(v.get(k) or {})) if isinstance(d_, dict) else v.get(k, d_)) for k, d_ in WALL_V2.items()}
    so_d = WALL_V2["edge_coping"]["seen_only"]
    so = (v.get("edge_coping") or {}).get("seen_only", so_d) if isinstance(v.get("edge_coping"), dict) else so_d
    if not isinstance(so, dict):
        so = {"enabled": bool(so)}
    out["edge_coping"]["seen_only"] = {**so_d, **so} if so is not so_d else dict(so_d)
    return out


# film notes that name stones on edge (review-v0.32.0 finding 3: "on[- ]edge" also matched "apron edge" at 4,320 L)
# and "castellated house" (7,137 R) as a castellated coping: crenellated or castellated only of a coping, top or capping
CRENEL_NOTE = re.compile(r"(crenell?ated|castellated) (coping|top|capping|cope)", re.I)
EDGE_NOTE = re.compile(r"\bon[- ]edge\b|\bon[- ]end\b|cock[- ]and[- ]hen|upright stones|vertical stones|stones set upright|"
                       + CRENEL_NOTE.pattern, re.I)


def edge_seen_only(v2):
    """detail_v2.edge_coping.seen_only when it is on (and edge coping is), else None."""
    ec = v2.get("edge_coping") or {}
    so = ec.get("seen_only")
    if not v2.get("enabled") or not ec.get("enabled", True) or not isinstance(so, dict) or not so.get("enabled", False):
        return None
    return so


def pier_cap(lay, kind, look, x, y, z, P, w, heading, rise=0.16):
    """A gate pier's cap (near detail v2): a slab 5 cm proud all round and a shallow pyramid on it, in the pier's
    look (SEEN: Crosby 7,300-7,340 R, white capped piers at the drives, 2023 onboard; ESTIMATED sizes)."""
    lm_._abox(lay, kind, look, x, y, z, P, w + 0.1, w + 0.1, 0.07, heading)
    c_, s_ = math.cos(heading), math.sin(heading)
    hw = (w + 0.06) / 2
    cs = [np.array([x, y]) + np.array([c_, s_]) * u * hw + np.array([-s_, c_]) * v * hw for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    apex = P(x, y, z + 0.07 + rise)
    for k in range(4):
        a, b = cs[k], cs[(k + 1) % 4]
        o = (a + b) / 2 - np.array([x, y])
        o = o / max(np.linalg.norm(o), 1e-9)
        lay.textured(kind, look, x, y, [P(*a, z + 0.07), P(*b, z + 0.07), apex], np.array([o[0], o[1], 1.0]), corners=False)


def up_vec():
    return np.array([0, 0, 1.0])


def edge_dist(surface, half, d):
    i, o, _ = surface.station_offset(d[:, 0], d[:, 1])
    return np.abs(o) - half[i]


def canopy_crowns(H, T, c, rng=None):
    """The canopy trees before any filter: the canopy-height raster H (transform T) is cut into squares of
    canopy_tree_spacing_m; each square with canopy of canopy_tree_min_m or more gets one tree at its highest point (of the
    lightly smoothed canopy plus a tie-break noise up to 0.2 m), shifted up to tree_jitter of a square. Returns e, n, h.
    rng None (T-065, scenery.stable_woods): the noise is fixed per raster cell (its own seed over the raster's own grid),
    so where a square's tree stands depends on the raster alone (0.39.0 -> 0.39.1, a road change at 59.5 km only: 13 % of
    the stems at 2,250 m stayed put). rng: the noise from that stream, as up to 0.39.1 (the scenery's shared stream)."""
    from scipy.ndimage import gaussian_filter
    res = T.a
    b_ = max(2, int(round(c["canopy_tree_spacing_m"] / res)))
    if rng is None:
        noise_ = np.random.default_rng(65).random(H.shape, dtype=np.float32) * np.float32(0.2)
    else:
        noise_ = rng.uniform(0, 0.2, H.shape).astype(np.float32)
    S = gaussian_filter(H, 1.0) + noise_                  # breaks ties in flat canopy
    del noise_
    hh_, ww_ = (H.shape[0] // b_) * b_, (H.shape[1] // b_) * b_
    blocks = S[:hh_, :ww_].reshape(hh_ // b_, b_, ww_ // b_, b_).transpose(0, 2, 1, 3).reshape(hh_ // b_, ww_ // b_, b_ * b_)
    arg = blocks.argmax(axis=2)
    bi, bj = np.where(blocks.max(axis=2) >= c["canopy_tree_min_m"])
    del S, blocks
    rr, cc = bi * b_ + arg[bi, bj] // b_, bj * b_ + arg[bi, bj] % b_
    e, n = T.c + (cc + 0.5) * res, T.f - (rr + 0.5) * res
    h = np.clip(H[rr, cc], c["canopy_tree_min_m"], 35.0)
    # In even canopy the highest point of each square falls in the same place square after square, and the
    # trees stand in rows (Run 12 stills). Shift each tree up to tree_jitter of a square (stable per square).
    jr = np.random.default_rng(7).uniform(-1, 1, (2, len(e))) * c.get("tree_jitter", 0.35) * b_ * res
    return e + jr[0], n + jr[1], h


def thin_woods(e, n, h, cand, sp_m, stable=True):
    """Tree kinds' thinned woods (T-015): of the candidates (cand), the tallest are kept at least sp_m apart, greedy,
    tallest first; the rest are kept as they are. Returns the keep mask. stable (T-065): equal heights in the given (raster)
    order, a stable sort; the default sort put ties in an order that changed with the length of the whole list, so a tree
    dropped anywhere re-thinned woods elsewhere. False = the default sort, as up to 0.39.1."""
    keep_t = ~np.asarray(cand, bool)
    grid_ = {}
    for j_ in np.argsort(-h, kind="stable" if stable else None):
        if not cand[j_]:
            continue
        gx_, gy_ = int(e[j_] // sp_m), int(n[j_] // sp_m)
        ok_ = True
        for ddx in (-1, 0, 1):
            for ddy in (-1, 0, 1):
                for (qx, qy) in grid_.get((gx_ + ddx, gy_ + ddy), ()):
                    if (qx - e[j_]) ** 2 + (qy - n[j_]) ** 2 < sp_m * sp_m:
                        ok_ = False
                        break
                if not ok_:
                    break
            if not ok_:
                break
        if ok_:
            grid_.setdefault((gx_, gy_), []).append((e[j_], n[j_]))
            keep_t[j_] = True
    return keep_t


def sample_arr(A, T, e, n):
    res = T.a
    col = int(np.clip((e - T.c) / res, 0, A.shape[1] - 1))
    row = int(np.clip((T.f - n) / res, 0, A.shape[0] - 1))
    return A[row, col]


def _runs(mask):
    idx = np.where(mask)[0]
    if not len(idx):
        return []
    cut = np.where(np.diff(idx) > 1)[0] + 1
    return np.split(idx, cut)


def _pole(lay, x, y, z, P, height, radius, mat, kind="Furniture"):
    m = lay.mesh(kind, mat, x, y)
    ang = np.linspace(0, 2 * np.pi, 5)[:-1] + 0.4
    for a0, a1 in zip(ang, np.roll(ang, -1)):
        p0, p1 = np.array([math.cos(a0), math.sin(a0)]) * radius, np.array([math.cos(a1), math.sin(a1)]) * radius
        m.face([P(x + p0[0], y + p0[1], z - 0.2), P(x + p1[0], y + p1[1], z - 0.2),
                P(x + p1[0], y + p1[1], z + height), P(x + p0[0], y + p0[1], z + height)], np.array([*(p0 + p1), 0.0]))
    m.face([P(x + math.cos(a) * radius, y + math.sin(a) * radius, z + height) for a in ang[::-1]], up_vec())


def _box(lay, x, y, z, P, sx, sy, sz, heading, mat, kind="Furniture"):
    m = lay.mesh(kind, mat, x, y)
    c, s = math.cos(heading), math.sin(heading)
    ax, ay = np.array([c, s]) * sx / 2, np.array([-s, c]) * sy / 2
    corners = [np.array([x, y]) + u * ax + v * ay for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        m.face([P(*a, z), P(*b, z), P(*b, z + sz), P(*a, z + sz)], np.array([*((a + b) / 2 - [x, y]), 0.0]))
    m.face([P(*p, z + sz) for p in corners], up_vec())


def abox(lay, kind, look, x, y, z, P, sx, sy, sz, heading, top=True, house=None):
    """A box in an atlas look: sx along `heading`, sy across, sz up from z. With `house`, looks that have a
    textured family (styles.FAMILY) use it, tinted for the house."""
    c, s = math.cos(heading), math.sin(heading)
    ax, ay = np.array([c, s]) * sx / 2, np.array([-s, c]) * sy / 2
    corners = [np.array([x, y]) + u * ax + v * ay for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        pts = [P(*a, z), P(*b, z), P(*b, z + sz), P(*a, z + sz)]
        nn = np.array([*((a + b) / 2 - [x, y]), 0.0])
        if house is not None:
            lay.textured(kind, look, x, y, pts, nn, house=house)
        else:
            lay.look(kind, look, x, y, pts, nn)
    if top:
        lay.look(kind, look, x, y, [P(*p, z + sz) for p in corners], up_vec(), corners=False) if house is None else \
            lay.textured(kind, look, x, y, [P(*p, z + sz) for p in corners], up_vec(), corners=False, house=house)


def _sf(fn):
    """Adapter: a street_furniture model placed at an OSM point, facing the road."""
    def place(sc, lay, x, y, z, i, side, P):
        fn(lay, x, y, z, np.array([sc.te[i], sc.tn[i]]), -side * np.array([sc.le[i], sc.ln[i]]), P)
    return place


FURNITURE = {
    "bus_stop": road_signs.bus_stop,          # pole and flag (was _bus_stop, a blue square)
    "traffic_signals": _sf(sf.traffic_signals),
    "street_lamp": _sf(sf.lamp_post),
    "power_pole": _sf(sf.telegraph_pole),
    "bollard": lambda sc, lay, x, y, z, i, side, P: _pole(lay, x, y, z, P, 1.0, 0.1, "kerb"),
    "post_box": _sf(sf.post_box),
}

DEFAULT_HEIGHT = {  # metres, ground to ridge (gabled) or to roof (flat), when the data has none
    "house": 7.5, "semidetached_house": 7.5, "detached": 7.5, "terrace": 8.0, "residential": 7.5,
    "bungalow": 5.0, "apartments": 12.0, "garage": 2.7, "garages": 2.7, "shed": 2.5, "hut": 2.5,
    "roof": 3.5, "shelter": 2.6, "industrial": 8.0, "warehouse": 9.0, "retail": 7.0, "commercial": 8.0,
    "office": 10.0, "church": 11.0, "chapel": 8.0, "barn": 7.0, "farm_auxiliary": 5.0, "stable": 5.0,
    "farm": 7.5, "school": 8.0, "train_station": 6.0, "parking": 3.0, "service": 4.0, "library": 7.0,
}

DEFAULTS = dict(
    reach_m=400, building_reach_m=250, woods_reach_m=120, woods_spacing_m=9.0, max_trees=12000,
    side_road_m=100, mouth_depth_m=5.0, side_road_boundaries=True, furniture_reach_m=15, clearance_m=1.0, tree_clearance_m=3.0,
    pavement_width_m=2.0, kerb_m=0.05, kerb_height_m=0.12, pavement_building_m=20, pavement_window_m=100,
    pavement_min_hits=3, roof_pitch_deg=35, centre_dash_m=3.0, centre_gap_m=6.0,
    barrier_setback_m=2.0, barrier_mouth_max_m=30.0, barrier_gap_min_m=4.0, barrier_gap_max_m=40.0,
    use_canopy=True, use_roadside_log=True, race_day=True, roadside_min_run_m=10.0, canopy_tree_min_m=5.0, canopy_tree_spacing_m=7.5, canopy_hedge_min_m=1.0, canopy_hedge_max_m=4.0,
    canopy_hedge_reach_m=6.0, canopy_hedge_min_run_m=20.0, detail_reach_m=70.0, water_reach_m=150.0,
    hedge_on_bank=True, hedge_bank_share=0.45, hedge_top_vary=1.0, hedge_emergents=True, hedge_emergent_every_m=[20.0, 70.0], hedge_bank_default=0.6, tree_jitter=0.35, window_sills=True, gutters=True, porches=True, door_hoods=0.5, race_colours=True, junction_ends=True, terrace_paint=True,
)


UV_PERIOD_M = 512.0  # config/materials.yaml settings.period_m

# Advertising (assets/hoardings, pipeline/hoardings.py): banners and some air-fence runs carry
# printed boards. House brands are weighted up near the busiest spectator spots.
AD_CARRIERS = {"banner": 1.0, "air_fence": 0.5}        # share of boards printed
def ad_slot(station_m, carrier):
    """Material for one board: an ad_NN slot (pipeline/adverts.py), or the plain carrier material."""
    return adverts.ad_slot(station_m, carrier) or carrier


def _aged_mats():
    import wear
    return wear.aged_barrier_materials()


def metre_uvs(mesh, board=False):
    """UVs in metres for a textured (non-atlas) material, projected per face: flat faces take ground
    (east, north); walls, roofs and sides take (along the face horizontally, up the face), so stone
    courses stay level and roof slates run along the eaves. Shifted by whole UV_PERIOD_M per object,
    which keeps the numbers small without moving any texture (every tile divides the period)."""
    V = np.asarray(mesh.v, float)
    uv = np.zeros((len(V), 2))
    for face in mesh.f:
        P = V[face]
        n = np.cross(P[1] - P[0], P[2] - P[0])
        if len(face) == 4:
            n = n + np.cross(P[2] - P[0], P[3] - P[0])
        n = n / (np.linalg.norm(n) + 1e-12)
        if abs(n[2]) > 0.97:
            uv[face] = P[:, :2]
            continue
        if board:   # printed boards: u along in metres, v = 0 at the foot to 1 at the top of the face
            t = np.array([-n[1], n[0], 0.0])
            t /= np.linalg.norm(t) + 1e-12
            z = P[:, 2]
            uv[face] = np.c_[P @ t, (z - z.min()) / max(z.max() - z.min(), 1e-6)]
            continue
        t = np.array([-n[1], n[0], 0.0])
        t /= np.linalg.norm(t) + 1e-12
        b = np.cross(n, t)
        if b[2] < 0:
            b, t = -b, -t
        uv[face] = np.c_[P @ t, P @ b]
    if len(uv):
        uv[:, 0] -= np.floor(uv[:, 0].min() / UV_PERIOD_M) * UV_PERIOD_M
        if not board:
            uv[:, 1] -= np.floor(uv[:, 1].min() / UV_PERIOD_M) * UV_PERIOD_M
    return uv


ROAD_KINDS = ("Markings", "SideRoads", "RoadAge", "Bridges", "Rail", "Water", "RoadPaint")


def clear_carriageway(lay: Layer, surface: Surface, half, st, origin, out: Path, margin_m=0.3, height_m=4.2):
    """Nothing may stand on the road (Run 12: barriers on the centre line at Governor's Bridge, shrubs
    at Ramsey Hairpin, signs and furniture at four places, leaf cards hanging over the road at 254).
    Every face with a corner more than margin_m inside the road edge and between 5 cm and height_m
    above the road is left out, whatever made it. Paint, side roads, bridges and rails are exempt.
    build/<section>/carriageway_cleared.csv lists what was removed, so its source can be put right."""
    e0, n0, z0 = origin
    rows = []
    for (name, mat), m in lay.parts.items():
        kind = name.split("_")[0]
        if kind in ROAD_KINDS or not m.f:
            continue
        v = np.asarray(m.v, float)
        e, n, z = v[:, 0] + e0, v[:, 1] + n0, v[:, 2] + z0
        i, o, along = surface.station_offset(e, n)
        near = (np.abs(o) < half[i] - margin_m) & (np.abs(along) < 1.5)
        if not near.any():
            continue
        up = np.full(len(v), -1.0)
        up[near] = z[near] - surface(e[near], n[near])
        bad = near & (up > 0.05) & (up < height_m)
        if not bad.any():
            continue
        keep = [f for f in m.f if not bad[f].any()]
        gone = len(m.f) - len(keep)
        rows.append((name, mat, gone, int(st[i[bad]].min()), int(st[i[bad]].max())))
        m.f = keep
        m.tris = sum(len(f) - 2 for f in keep)
    with (out / "carriageway_cleared.csv").open("w") as f:
        f.write("object,material,faces_removed,from_station_m,to_station_m\n")
        f.writelines(f"{a},{b},{c},{d},{e_}\n" for a, b, c, d, e_ in sorted(rows, key=lambda r: r[3]))
    by = {}
    for r in rows:
        by[r[0].split("_")[0]] = by.get(r[0].split("_")[0], 0) + r[2]
    return by


BARRIER_MATS = re.compile(r"^(ad(_\d+)?|ad_banner_print|af_banner_print|board_\w+|barrier_\w+|air_fence\w*)$")
# trees are not cut: a trunk without its lower faces would float (tools/barrier_clear_check.py still reports them)
PLANT_KINDS = ("NearTufts", "Tufts", "Shrubs", "Hedges", "MoorCover", "MoorMid", "MoorTall", "MoorFringe")
PLANT_WALLS = re.compile(r"bank|grass|hedge|verge|veg|ivy|fern")
# cards (open, alpha-tested planes): a face cut from one leaves no hole. Every other plant material is a closed surface
# (hedge, bank, grass_verge, moor_bank ...): review-v0.37.0 section 6, a face cut from one is a hole.
PLANT_CARDS = re.compile(r"^(veg_\w+|hedge_edge|\w*tuft\w*|\w*ivy\w*|\w*fern\w*)$")


def clear_barrier_faces(lay: Layer, surface: Surface, half, st, origin, out: Path, rise_m=0.3, ahead_m=0.05,
                        solid="setback", setback_m=0.03):
    """T-042 (Chris, 17 Dec drive: "grass through barriers on left after Sarah's Cottage", 15,841 m L): no plant may
    show through or in front of a race board or barrier. Each board and barrier (RaceDay, materials ad_*, board_*,
    barrier_*, air_fence*, banner prints) has a road face per section row: its nearest corner to the road, its foot and
    top. Every plant face (hedges, hedgerow cards, tufts, shrubs, moor cards; Walls only in a plant
    or turf material) with a corner more than ahead_m road-side of that face, outside the road, between rise_m above
    the foot and the top, is left out, whatever drew it: the edge behind the barrier was placed from the film's
    set-back and its plants, cards and bulges came forward through the boards (the hedge bank at 15,835-15,920 L is
    surveyed at set-back 0, the boards in front of it at 0 too). Low grass at a board's foot stays, as in life.
    build/<section>/barrier_cleared.csv lists what was removed. tools/barrier_clear_check.py measures a build.
    solid (T-014, review-v0.37.0 section 6): "setback" cuts only cards (PLANT_CARDS); a closed surface (hedge mass, bank,
    verge) has the offending corners moved back along the road's normal to setback_m behind the board's road face, so
    it bends behind the board instead of opening a hole (build/<section>/barrier_setback.csv). "cut" = as 0.37.0."""
    e0, n0, z0 = origin
    nrow = len(half)
    lo = np.full((2, nrow), np.inf)           # [side 0 = left, 1 = right, row]: offset of the barrier's road face
    foot = np.full((2, nrow), np.inf)
    top = np.full((2, nrow), -np.inf)
    for (name, mat), m in lay.parts.items():
        if name.split("_")[0] != "RaceDay" or not m.f or not BARRIER_MATS.match(mat.split("#")[0]):
            continue
        v = np.asarray(m.v, float)
        used = np.unique(np.concatenate([np.asarray(f_) for f_ in m.f]))
        e, n, z = v[used, 0] + e0, v[used, 1] + n0, v[used, 2] + z0
        i, o, along = surface.station_offset(e, n)
        ok = np.abs(along) <= 1.5
        sd = (o < 0).astype(int)
        np.minimum.at(lo, (sd[ok], i[ok]), np.abs(o[ok]))
        np.minimum.at(foot, (sd[ok], i[ok]), z[ok])
        np.maximum.at(top, (sd[ok], i[ok]), z[ok])
    rows, moved = [], []
    if np.isfinite(lo).any():
        for (name, mat), m in lay.parts.items():
            kind = name.split("_")[0]
            if not m.f or not (kind in PLANT_KINDS or kind == "Walls" and PLANT_WALLS.search(mat)):
                continue
            v = np.asarray(m.v, float)
            e, n, z = v[:, 0] + e0, v[:, 1] + n0, v[:, 2] + z0
            i, o, along = surface.station_offset(e, n)
            sd = (o < 0).astype(int)
            fl, ft, tp = lo[sd, i], foot[sd, i], top[sd, i]
            bad = np.isfinite(fl) & (np.abs(o) > half[i]) & (np.abs(along) < 1.5) & (np.abs(o) < fl - ahead_m) & \
                (z > ft + rise_m) & (z < tp)
            if not bad.any():
                continue
            if solid == "setback" and not PLANT_CARDS.match(mat.split("#")[0]):
                # a closed surface: its corners in front of the board go back behind the board's face (only the
                # corners of faces in use; a corner shared with a face below rise_m moves too, the face just leans)
                sg_ = np.where(o < 0, -1.0, 1.0)
                dl = np.where(bad, sg_ * (fl + setback_m) - o, 0.0)
                mv = np.asarray(m.v, float)
                mv[:, 0] += dl * -surface.tn[i]
                mv[:, 1] += dl * surface.te[i]
                m.v = [tuple(r_) for r_ in mv] if isinstance(m.v, list) else mv.astype(np.asarray(m.v).dtype)
                moved.append((name, mat, int(bad.sum()), round(float(np.abs(dl).max()), 2), int(st[i[bad]].min()),
                              int(st[i[bad]].max())))
                continue
            keep = [f for f in m.f if not bad[f].any()]
            gone = len(m.f) - len(keep)
            if gone:
                rows.append((name, mat, gone, int(st[i[bad]].min()), int(st[i[bad]].max())))
                m.f = keep
                m.tris = sum(len(f) - 2 for f in keep)
    with (out / "barrier_cleared.csv").open("w") as f:
        f.write("object,material,faces_removed,from_station_m,to_station_m\n")
        f.writelines(f"{a},{b},{c},{d},{e_}\n" for a, b, c, d, e_ in sorted(rows, key=lambda r: r[3]))
    with (out / "barrier_setback.csv").open("w") as f:
        f.write("object,material,vertices_moved,max_move_m,from_station_m,to_station_m\n")
        f.writelines(",".join(map(str, r_)) + "\n" for r_ in sorted(moved, key=lambda r: r[4]))
    by = {}
    for r in rows:
        by[r[0].split("_")[0]] = by.get(r[0].split("_")[0], 0) + r[2]
    if FOOTPRINT[0]:
        fp_ = hedges_behind_barriers(lay, surface, st, origin, out, FOOTPRINT[0])
        if fp_:
            by["footprint_vertices_moved"] = fp_
    return by


# T-049 (scenery.hedges_behind_barriers; set by Scenery.build): the config dict, or None (off: as lap 0.40.16)
FOOTPRINT = [None]
# the race barriers whose footprint plants must keep out of: tools/hedge_barrier_check.py BARRIER (T-105 slice 4's test)
FOOTPRINT_MATS = re.compile(r"air_fence|af_|bale|water|print|ad_")
FOOTPRINT_KINDS = ("Hedges", "Shrubs")


class _NeatLayer:
    """T-049 (scenery.conker_bank_neat_t049; a survey_edge_fixes top "N"): the layer as seen by one _wall call of a neat
    bank and its hedge, with the loose plant cards that call would draw (Shrubs veg_shrubs: the face, seam and top clumps,
    the hedge's top bushes and foot clumps) sent to a throwaway mesh. Everything else (the bank's turf and stone, the hedge
    body, its hedge_edge fringe) goes to the real layer. The hedge's emergent trees are kept out by _wall (_neat_bank)."""

    def __init__(self, lay, every_shrub=False):
        self._lay, self._every = lay, every_shrub
        self.dropped = 0

    def mesh(self, kind, material, e, n, lod=0):
        if kind == "Shrubs" and (material == "veg_shrubs" or self._every):
            self.dropped += 1
            return Mesh()
        return self._lay.mesh(kind, material, e, n, lod=lod)

    def __getattr__(self, name):
        return getattr(self._lay, name)


def _cell_key(gx, gy):
    return (np.asarray(gx, np.int64) + 1_000_000) * 4_000_003 + (np.asarray(gy, np.int64) + 1_000_000)


def hedges_behind_barriers(lay: Layer, surface: Surface, st, origin, out: Path, cfg):
    """T-049 (Chris, 19 Dec: race-week dressing on wherever the films confirm it). The hedges, their leafy fringes
    (hedge_edge) and the hedge and verge shrubs are drawn by this module before the dressing draws the race barriers, and
    T-042's guard (clear_barrier_faces) bends a hedge's mass only to setback_m behind a barrier's road face: so the
    hedge stood inside the air fences, bales and printed boards, up to 1.0 m (T-105 slice 4's footprint test on lap
    0.40.14: 33 Hedges_hedge and 20 Shrubs_hedge_edge clusters, tools/hedge_barrier_check.py), and a hedge face whose
    top corners stood above the barrier, in front of it, cut through its face (the "holed" air fence).

    The 2023 onboard shows the barrier in front of the hedge, the hedge's face behind it and its top growth over it
    (Governor's Dip 1,241.0 s, the boards before Ramsey's hairpin 815.8 s and 829.1 s). So every Hedges and Shrubs
    corner that stands inside a barrier's plan footprint (its up and down faces, as the test reads it), or road-side of
    it by up to front_m, and no higher than full_m above the barrier's top there, is moved back along the road's normal
    (away from the road, never toward it) to gap_m beyond the footprint's back edge; corners from full_m to full_m +
    taper_m above the top are moved by a share that falls to none, so the hedge leans over the barrier without a step
    in its skyline. A corner whose way out is longer than max_push_m (a barrier across the road's line) stays and is
    counted. Corners are moved, faces never cut: no hole, no cut face. Collision: Hedges collide, so their outline
    moves back with the drawn faces (away from the road only); the barrier itself carries the collision in front.
    build/<section>/barrier_footprint.csv lists what moved. Returns the number of corners moved."""
    gap = float(cfg.get("gap_m", 0.05))
    front = float(cfg.get("front_m", 0.6))
    maxp = float(cfg.get("max_push_m", 1.5))
    full = float(cfg.get("full_m", 0.3))
    taper = max(float(cfg.get("taper_m", 0.6)), 1e-6)
    step = 0.05
    e0, n0, _ = origin
    tris = []
    for (name, mat), m in lay.parts.items():
        if name.split("_")[0] != "RaceDay" or not m.f or not FOOTPRINT_MATS.search(mat.split("#")[0]):
            continue
        V = np.asarray(m.v, float)
        for f in m.f:
            q = V[f]
            for k in range(1, len(f) - 1):
                a, b, c = q[0], q[k], q[k + 1]
                n_ = np.cross(b - a, c - a)
                l_ = float(np.linalg.norm(n_))
                if l_ > 1e-9 and abs(n_[2]) / l_ >= 0.6:
                    tris.append((a, b, c))
    rows, n_moved, n_stuck = [], 0, 0
    if tris:
        T = np.asarray(tris, float)                 # (n, 3 corners, 3)
        grid = {}
        reach = front + maxp + 1.0
        near_cells = set()
        for i, t in enumerate(T):
            lo, hi = np.floor(t[:, :2].min(axis=0)), np.floor(t[:, :2].max(axis=0))
            for gx in range(int(lo[0]), int(hi[0]) + 1):
                for gy in range(int(lo[1]), int(hi[1]) + 1):
                    grid.setdefault((gx, gy), []).append(i)
            r_ = int(math.ceil(reach))
            for gx in range(int(lo[0]) - r_, int(hi[0]) + r_ + 1):
                for gy in range(int(lo[1]) - r_, int(hi[1]) + r_ + 1):
                    near_cells.add((gx, gy))
        near_keys = _cell_key(*np.array(sorted(near_cells)).T)
        s_ = np.arange(0.0, front + maxp + step / 2, step)          # samples along the ray, outward from the corner

        def cover(pts):
            """Per point: (inside any footprint triangle, the highest and lowest footprint height there)."""
            ins = np.zeros(len(pts), bool)
            top = np.full(len(pts), -np.inf)
            low = np.full(len(pts), np.inf)
            ids = set()
            for gx, gy in set(map(tuple, np.floor(pts[:, :2]).astype(int))):
                ids.update(grid.get((gx, gy), ()))
            for i in ids:
                a, b, c = T[i]
                d0 = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(d0) < 1e-12:
                    continue
                l1 = ((b[1] - c[1]) * (pts[:, 0] - c[0]) + (c[0] - b[0]) * (pts[:, 1] - c[1])) / d0
                l2 = ((c[1] - a[1]) * (pts[:, 0] - c[0]) + (a[0] - c[0]) * (pts[:, 1] - c[1])) / d0
                l3 = 1 - l1 - l2
                hit = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
                if hit.any():
                    z_ = l1 * a[2] + l2 * b[2] + l3 * c[2]
                    ins |= hit
                    top = np.where(hit, np.maximum(top, z_), top)
                    low = np.where(hit, np.minimum(low, z_), low)
            return ins, top, low

        for (name, mat), m in lay.parts.items():
            if name.split("_")[0] not in FOOTPRINT_KINDS or not m.f or not len(m.v):
                continue
            v = np.asarray(m.v, float)
            cand = np.where(np.isin(_cell_key(np.floor(v[:, 0]), np.floor(v[:, 1])), near_keys))[0]
            if not len(cand):
                continue
            i_, o_, _al = surface.station_offset(v[cand, 0] + e0, v[cand, 1] + n0)
            out_ = np.where(o_ < 0, -1.0, 1.0)[:, None] * np.c_[-surface.tn[i_], surface.te[i_]]   # away from the road
            mv, moved, smin, smax, dmax = None, 0, np.inf, -np.inf, 0.0
            for k, vi in enumerate(cand):
                p = v[vi]
                pts = p[:2] + s_[:, None] * out_[k]
                ins, top, low = cover(pts)
                if not ins.any():
                    continue
                first = int(np.argmax(ins))
                if s_[first] > front + 1e-9:
                    continue                        # the barrier is further out than front_m: not this corner's
                if not (p[2] < top[first] + full + taper and p[2] > low[first] - 1.5):
                    continue                        # well above the barrier (growth over it), or far below
                rest = ~ins[first:]
                if not rest.any():
                    n_stuck += 1
                    continue                        # no way out within max_push_m (a barrier across the line)
                t_out = s_[first + int(np.argmax(rest))] + gap
                if t_out > front + maxp:
                    n_stuck += 1
                    continue
                w = 1.0 if p[2] <= top[first] + full else max(0.0, 1.0 - (p[2] - top[first] - full) / taper)
                if w <= 0.0:
                    continue
                if mv is None:
                    mv = v.copy()
                mv[vi, :2] = p[:2] + w * t_out * out_[k]
                moved += 1
                dmax = max(dmax, w * t_out)
                smin, smax = min(smin, float(st[i_[k]])), max(smax, float(st[i_[k]]))
            if mv is not None:
                m.v = [tuple(r_) for r_ in mv] if isinstance(m.v, list) else mv.astype(np.asarray(m.v).dtype)
                n_moved += moved
                rows.append((name, mat, moved, round(dmax, 2), int(smin), int(smax)))
    with (out / "barrier_footprint.csv").open("w") as f:
        f.write("object,material,vertices_moved,max_move_m,from_station_m,to_station_m\n")
        f.writelines(",".join(map(str, r_)) + "\n" for r_ in sorted(rows, key=lambda r: r[4]))
        if n_stuck:
            f.write(f"# corners left inside (no way out within max_push_m): {n_stuck}\n")
    return n_moved


def clear_islands(lay: Layer, islands, origin):
    """Leave out every face of the listed kinds with a corner inside a road island's circle (islands: [(e, n, radius_m,
    kinds)] or [(e, n, radius_m, kinds, keep_materials)]: an island's own materials are kept). Returns faces removed per kind."""
    e0, n0, _ = origin
    by = {}
    for (name, mat), m in lay.parts.items():
        kind = name.split("_")[0]
        hits = [(i_[0], i_[1], i_[2]) for i_ in islands
                if kind in i_[3] and (len(i_) < 5 or mat.split("#")[0] not in i_[4])]
        if not hits or not m.f:
            continue
        v = np.asarray(m.v, float)
        bad = np.zeros(len(v), bool)
        for x, y, r in hits:
            bad |= np.hypot(v[:, 0] + e0 - x, v[:, 1] + n0 - y) < r
        if not bad.any():
            continue
        keep = [f for f in m.f if not bad[f].any()]
        by[kind] = by.get(kind, 0) + len(m.f) - len(keep)
        m.f = keep
        m.tris = sum(len(f) - 2 for f in keep)
    return by


def write_obj(path: Path, lay: Layer, colours: dict, suffix: str = ""):
    """suffix: added to every object name ("_LOD1" for the far level of two-level instances, lod1_sNN.obj)."""
    mtl = path.with_suffix(".mtl")
    colours = {**atlas_colours(), **FAMILY_RGB, "bld_window": (0.25, 0.30, 0.36), "bld_door": (0.30, 0.26, 0.24), "bld_brand": (0.15, 0.15, 0.16), "hedge_edge": (0.20, 0.30, 0.13), "crowd": (0.45, 0.40, 0.38), "veg_crowns": (0.22, 0.34, 0.15),
               "veg_clusters": (0.22, 0.34, 0.15), "veg_shrubs": (0.22, 0.30, 0.14), "veg_moor": (0.36, 0.36, 0.22), road_signs.MATERIAL: (0.70, 0.55, 0.55),
               "race_pad": (0.62, 0.30, 0.28), "camp_kit": (0.80, 0.80, 0.78), "corner_boards": (0.85, 0.42, 0.15), **colours}
    used = sorted({m.split("#")[0] for (_, m) in lay.parts})
    with mtl.open("w") as f:
        for m in used:
            r, g, b = colours.get(m, (0.8, 0.0, 0.8))
            f.write(f"newmtl {m}\nKd {r} {g} {b}\n\n")
    names = []
    base = 1
    nbase = 1
    # Shading normals (pipeline/normals.py; build_track calls normals.smooth_meshes on the whole layer first):
    # curved surfaces smooth, welded across objects; cards lit as a volume; everything else is written without
    # normals and stays faceted (s off).
    with path.open("w") as f:
        f.write("# generated by pipeline/scenery.py - do not edit by hand\n")
        f.write("# (c) OpenStreetMap contributors (ODbL), Overture Maps Foundation, ESA WorldCover (CC BY 4.0)\n")
        f.write(f"mtllib {mtl.name}\n")
        nf = 0
        for (name, mat), mesh in sorted(lay.parts.items()):
            if not mesh.f:
                continue
            oname = f"{name}_{mat.replace('#', '_')}{suffix}"
            names.append(oname)
            f.write(f"o {oname}\n")
            col = vcol.colours(mat.split("#")[0], np.asarray(mesh.v, float)[:, :2]) if mesh.v else None
            if mesh.tinted:                       # per-look / per-house tint of textured building families
                col = (col if col is not None else np.ones((len(mesh.v), 3))) * np.asarray(mesh.vc, float)
            if col is None:
                for x, y, z in mesh.v:
                    f.write(f"v {x:.3f} {z:.3f} {-y:.3f}\n")
            else:
                for (x, y, z), (r, g, b) in zip(mesh.v, col):
                    f.write(f"v {x:.3f} {z:.3f} {-y:.3f} {r:.3f} {g:.3f} {b:.3f}\n")
            # veg_hedge (review-v0.34.0, 0.34.1): the hedgerow plant cards carry atlas UVs; up to 0.34.0 they took metre
            # UVs, so each card showed a 3 x 3 block of the 4 x 4 plant atlas (the dark squares and stickers on banks).
            base_mat = mat.split("#")[0]
            vt = mesh.vt if base_mat in ATLAS or base_mat in ("veg_crowns", "veg_clusters", "veg_shrubs", "veg_moor", "veg_hedge", "fence_wire", "bld_window", "bld_door", "bld_brand", "hedge_edge", "crowd", "marshal_wave", road_signs.MATERIAL, "race_pad", "camp_kit", "corner_boards",
                                                     "wall_mtn_white", "shadow_dapple") or \
                base_mat.startswith(("ad_", "af_ad_", "age_", "flag_anim")) else metre_uvs(mesh)
            # flag_anim (13 Dec, marshal pass): the flying flags' cards carry their frame atlas UVs; up to 0.20.0 they
            # were given metre UVs, so each flag showed the 2 x 2 flag atlas tiled over it (OBJ vt in the thousands)
            if base_mat in _aged_mats():   # aged barriers (wear.py): u metres along, v 0 at the foot to 1 at the top, as
                given = [tuple(t) != (0.5, 0.5) for t in mesh.vt]       # the generator gave them; else as a printed board
                board_vt = metre_uvs(mesh, board=True)
                vt = [mesh.vt[i] if given[i] else tuple(board_vt[i]) for i in range(len(mesh.v))]
            if base_mat in ("hedge", "hedge_clipped", "bank", "bank_rock", "rock") or (base_mat == "grass_verge" and name.startswith("Walls")) or \
                    base_mat == "moor_bank":   # hedge and bank faces carry their own metre UVs (continuous along the hedge);
                given = [tuple(t) != (0.5, 0.5) for t in mesh.vt]          # tops and ends keep the projection
                vt = [mesh.vt[i] if given[i] else tuple(vt[i]) for i in range(len(mesh.v))]
            if base_mat in ("stone_wall", "wall_moor") and name.startswith("Walls"):
                vt = [(a[0] - stone_walls.OWN_U, a[1]) if a[0] > stone_walls.OWN_U / 2 else tuple(b) for a, b in zip(mesh.vt, vt)]
                # the coping stones wear one stone of the texture each (stone_walls.RECTS); every other face is projected
            if len(vt) != len(mesh.v):             # v and vt share indices: keep them in step whatever happened
                print(f"WARNING {oname}: {len(mesh.v)} vertices but {len(vt)} UVs; padded")
                vt = (list(vt) + [(0.5, 0.5)] * len(mesh.v))[:len(mesh.v)]
            for u, v in vt:
                f.write(f"vt {u:.4f} {v:.4f}\n")
            vn = normals.mesh_normals(mesh)
            if vn is None:
                f.write(f"usemtl {mat.split('#')[0]}\ns off\n")
                for face in mesh.f:
                    f.write("f " + " ".join(f"{i + base}/{i + base}" for i in face) + "\n")
            else:
                for x, y, z in vn:
                    f.write(f"vn {x:.3f} {z:.3f} {-y:.3f}\n")
                d = nbase - base
                f.write(f"usemtl {mat.split('#')[0]}\ns 1\n")
                for face in mesh.f:
                    f.write("f " + " ".join(f"{i + base}/{i + base}/{i + base + d}" for i in face) + "\n")
                nbase += len(mesh.v)
            base += len(mesh.v)
            nf += len(mesh.f)
    return names, nf


COLLIDE = ("Buildings", "Walls", "Hedges", "SideRoads", "Bridges", "RoadPaint")


def write_scn(path: Path, names):
    with path.open("w") as f:
        f.write("// generated by pipeline/scenery.py: scenery layer instances, paste after the track instances\n\n")
        for n in names:
            kind = n.split("_")[0]
            coll = "CollTarget=True" if kind in COLLIDE else "CollTarget=False"
            hat = "HATTarget=True" if kind in ("SideRoads", "RoadPaint") else "HATTarget=False"
            f.write(f"Instance={n}\n{{\n  Moveable=False\n  MeshFile={n}.gmt {coll} {hat}\n}}\n\n")
