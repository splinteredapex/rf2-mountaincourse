"""Buildings as the onboard films show them (accuracy pass, 12 Dec 2026; CLAUDE.md: the films are the primary
source for buildings and what they are).

The map gives footprints; until now each building's look came from a rule (pipeline/styles.py), so a village the
films show white and cream came out stone, brick or pastel at random, and a building the films show but the map
lacks was not there at all. This module reads the `building` rows of data/roadside_survey.csv and

1. restyles the mapped buildings beside each row (same side, the row's stations +- `match_slack_m`, within
   `match_reach_m` of the road edge) with what the row says: wall look from the colour and material words of its
   notes, storeys from the row's value (bungalow = 1) or its notes ("two storey", "3-storey"), roof look and shape
   where the notes name them. SEEN: colour, material, storeys. ESTIMATED: which mapped building a row means
   (stations are good to about 20 m), window and door layout.
2. adds a building where a row at med or high confidence has no mapped building near it: a plain rectangle of the
   row's kind at the row's setback, along the road. SEEN: that a building of that kind and colour stands there.
   ESTIMATED: its footprint, its exact place (+- 20 m), its height.

3. draws a filling station's canopy (rows of value `petrol_station` in the 2023 film at med or high confidence):
   the map draws a canopy as a building of class "roof"; where one stands on the row's side within 160 m, that
   footprint becomes a canopy on posts (Scenery.build draws sc.film_canopies) instead of a shed, and the nearest
   building beside it the white flat-roofed shop. MEASURED: the canopy's place and size (map). SEEN: that it is a
   filling station and the fascia colour. ESTIMATED: clear height 4.3 m. Plain colours, no brand art. (Sector 2,
   Kirk Michael: the canopy at 24,025 m left, 2023 film 499.7 s.)

4. one pub, one footprint (14 Dec, landmarks-top20 items 1-2): a `pub` or `hotel` row names one building. It types
   the one footprint chosen for it (Scenery._film_style and house_types read sc.film_single) and no other, however
   many footprints its stations brush and whatever the row's film or confidence; a row with no footprint of its own
   types none. A pub or hotel row within `pub_clear_m` (80 m) of a named pub (config `pub_landmarks`, landmarks
   modelled by hand) is that pub: it types and adds nothing (Union Mills: one 107.3 s row made three pubs beside the
   Railway Inn). `one_pub: false` = as 0.25. And no building is added from a film row where a landmark's footprint
   stands on that side within `add_slack_m` (`landmark_blocks_add`; Kate's Cottage stood twice, once as a pub).

Landmarks (config/landmarks.yaml) keep their hand-set look. Knobs: scenery.film_buildings (on/off, slacks).
Called from Scenery.build before the buildings are drawn; writes <out>/film_buildings.csv.
"""
from __future__ import annotations
import csv
import re

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import Polygon

RANK = {("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3,
        ("video_harrison", "med"): 2, ("video_2023", "low"): 1}
# words that describe something other than the walls: taken out of the notes before the colours are read
NOT_WALL = re.compile(
    r"\b(?:(?:white|red|black|blue|green|grey|gray|dark|brown|yellow|orange|stone|brick|timber|slate|tiled?|pale|"
    r"low|large|small|picket|iron|metal|upvc|sash|lattice|arched|bay|dormer|garden|rendered|whitewashed)[\s/-]+){1,3}"
    r"(?:roofs?|slates?|tiles?|windows?|doors?|trims?|frames?|porch|walls?|barriers?|banners?|canopy|signs?|fences?|"
    r"railings?|gate\w*|chimneys?|vans?|cars?|tarpaulin|digger|flags?|shrubs?|hedges?|letters|"
    r"marquee|tents?|bank|posts?|plaque|noticeboard|cupola|parapet|balcon\w+)\b", re.I)
# "grey and brown roofs", "red or grey tiles": the first colour of a pair belongs to the roofs as well (Ramsey, 2023 film
# 800.9 s: "bungalows in gardens, grey and brown roofs" made twelve bungalows grey pebble-dash whose walls the hedges hide)
PAIRED = re.compile(
    r"\b(?:white|red|black|blue|green|grey|gray|dark|brown|yellow|orange)\s*(?:\band\b|\bor\b|&|/)\s*"
    r"(?=(?:white|red|black|blue|green|grey|gray|dark|brown|yellow|orange)[\s/-]+(?:[\w-]+[\s/-]+)?"
    r"(?:roofs|slates|tiles|windows|doors|trims|frames)\b)", re.I)
BEHIND = re.compile(r"\b(?:behind|beyond|above|over|with|under|against|across)\b[^;,]*", re.I)
WALL_WORDS = [
    # paint colours the lists below lacked (villages pass 12 Dec; Kirk Michael, 2023 film 488.5-490.4 s)
    (r"blue[\s/-]+gr[ea]y|gr[ea]y[\s/-]+blue|slate[\s-]+blue", "render_blue_grey"), (r"(?:gr[ea]y[\s/-]+)?(?:mauve|lilac)", "render_mauve"),
    (r"\bteal\b|turquoise", "render_teal"),
    (r"(?:gr[ea]y|dark)[\s/-]+(?:rubble[\s-]+)?(?:slate[\s-]+)?stone", "stone_manx"), (r"pale[\s-]+cream", "render_cream"),
    (r"(?:pale|light)[\s-]+blue", "pastel_blue"), (r"pale[\s-]+brick", "brick_buff"),
    (r"red[- ]pebble-?dash", "render_salmon"), (r"red[- ]brick|orange[- ]brick", "brick_red"), (r"\bbrick", "brick_buff"),
    (r"sandstone", "stone_warm"), (r"slate[- ](?:hung|faced)|\bstone", "stone_manx"),
    (r"roughcast|pebble-?dash", "pebbledash_grey"), (r"timber[- ]clad|\btimber\b", "timber_dark"),
    (r"corrugated", "cladding_grey"), (r"whitewash|\bwhite\b", "render_white"), (r"\bcream\b|magnolia", "render_cream"),
    (r"pale yellow|\byellow\b", "pastel_yellow"), (r"\bpink\b", "pastel_pink"), (r"\bblue\b", "pastel_blue"),
    (r"\bgreen\b", "cladding_green"), (r"\bgr[ea]y\b", "pebbledash_grey"), (r"\bpale\b", "render_magnolia"),
]
ROOF_WORDS = [(r"(?:red|orange)[\w\s-]{0,10}til", "tile_red"), (r"\btil(?:e|es|ed)\b", "tile_grey"),
              (r"dark slate|\bslate\b", "slate_grey"), (r"corrugated|\btin\b", "metal_grey")]
STOREYS = [(r"\b(?:three|3)[- ]store?y", 3), (r"\b(?:two|2)[- ]store?y", 2), (r"\b(?:single|one|1)[- ]store?y", 1)]
# a house the film names without a storey count is two storeys, as the style rule has it for a detached or
# semi-detached house: the rule had already sized the footprint by its area (a 300 m2 "terrace" at three storeys:
# Sulby village 31,704-31,737 m R) before the film row said what it is. Terraces keep the rule's height unless
# the notes count the storeys.
VALUE_STOREYS = {"bungalow": 1, "house_detached": 2, "house_semi": 2}
KIND = {"house_detached": "detached", "house_semi": "semi", "terrace": "terrace", "bungalow": "detached",
        "cottage": "cottage", "farm": "detached", "shop": "shop", "pub": "pub", "hotel": "pub", "cafe": "shop",
        "church": "church", "chapel": "church", "school": "detached", "hall": "detached",
        "public_building": "detached", "garage_workshop": "outbuilding", "petrol_station": "outbuilding",
        "industrial": "industrial"}
# a building added from a film row: length along the road (most), depth, default storeys. ESTIMATED sizes.
SIZE = {"house_detached": (11, 8, 2), "house_semi": (14, 8, 2), "terrace": (30, 8, 2), "bungalow": (14, 9, 1),
        "cottage": (10, 6, 1.5), "farm": (16, 7, 2), "shop": (10, 8, 2), "pub": (16, 9, 2), "hotel": (22, 10, 3),
        "cafe": (10, 8, 1), "church": (20, 10, 1), "chapel": (12, 8, 1), "school": (24, 10, 1), "hall": (18, 9, 1),
        "public_building": (20, 10, 2), "garage_workshop": (12, 8, 1), "industrial": (24, 14, 1)}
# rows that describe one building, unless their notes speak of several
# (not the house rows: "white house at the corner" is also the best reading there is of its unsurveyed neighbours)
SINGLE = {"chapel", "church", "pub", "hotel", "shop", "cafe", "hall", "school", "public_building", "garage_workshop"}
ONE_ALWAYS = {"chapel", "church", "pub", "hotel", "hall", "school"}
PLURAL = re.compile(r"houses|cottages|bungalows|shops|buildings|semis|terrace|row of|pair of|\bboth\b", re.I)
SETBACK = {"0": 1.0, "1": 2.0, "2": 3.0, "3-5": 5.0, "5+": 10.0, "": 8.0}
HOMES = {"house_detached", "house_semi", "terrace", "bungalow", "cottage", "pub", "hotel", "shop", "cafe"}
CANOPY = (11.0, 7.0, 4.3, 0.6)      # canopy length along the road, depth, clear height, fascia depth (m; height ESTIMATED)
PUB_VALUES = ("pub", "hotel")
NOBODY = ("none", "none")           # film_single: the row is given to no building
SKIP_NOTES = re.compile(r"scaffold stand|marquee|tipi|grandstand|carport|chalet|canopy seen|caravan|tent\b", re.I)


# garden flowers are not paint (scenery.film_colour_skip_plants, set by Scenery; Ago's Leap 1,477 R "grey slate bungalow
# below road level, pink flowers" drew a pink bungalow, review-v0.27.0 finding 6). [False] = as 0.27.0.
PLANTS = re.compile(r"\b(?:(?:pink|red|white|yellow|purple|blue|orange|mauve|lilac)[\s/-]+(?:and[\s/-]+)?){0,3}"
                    r"(?:flowers?|flowering|blooms?|blossoms?|rhododendrons?|hydrangeas?|fuchsias?|azaleas?|hanging baskets?)\b", re.I)
SKIP_PLANTS = [True]


# T-123 (scenery.film_match_t123): a film row styles the outline it describes, not a neighbour. The QA of lap
# 0.40.19 (docs/reviews/qa-buildings-v0.40.19.md, actions 11 and 31) found a portaloo's blue on the green steel store at
# 42,039 R and the Old Courthouse's castellated stone on the two houses behind it at Kirk Michael (22,977 / 22,985 R).
# [None] = off (as lap 0.40.20); else a dict: kerb_reach_m, portable_max_m2.
MATCH_T123 = [None]
# the row's subject: its notes before the first comma, semicolon or "beside / with / and / behind" (a stone shelter
# "with a blue portaloo beside" is a shelter); the car film's "car2022 stretch N;" prefix is not the subject
STRETCH = re.compile(r"^\s*car2022 stretch \d+\s*;\s*", re.I)
SUBJECT_END = re.compile(r"[;,(]|\b(?:beside|with|and|behind|next to|near|by)\b", re.I)
# things the map does not draw as a building, or only as a very small one: a row about one styles no bigger outline
PORTABLE = re.compile(r"portable|portaloo|porta-?(?:loo|cabin|kabin)|toilets?\b|\bloo\b|bus shelter|marquee|gazebo|"
                      r"\btents?\b|\bstall\b|caravans?|motorhomes?|trailers?|horsebox", re.I)
ONE_T123 = SINGLE | {"other"}


def row_subject(notes):
    """What a survey row's notes are about (T-123): the words before the first comma, semicolon or 'beside'."""
    n = STRETCH.sub("", notes or "")
    m = SUBJECT_END.search(n)
    return n[:m.start()] if m else n


def t123_kerb(r):
    """T-123: a row of one building (t123_one) the film puts at the footway (set-back 0 to 2) and that is not a home
    (homes have their own kerb rule, front_reach_m). A farm row, or one that names several buildings, is not."""
    return (r.get("setback") or "").strip() in ("0", "1", "2") and r["value"] not in HOMES and t123_one(r)


def t123_portable(r):
    return bool(PORTABLE.search(row_subject(r.get("notes", ""))))


def t123_one(r):
    """T-123: a row of one building (a hall, a shop, 'other' ...) styles one outline whatever its length, unless its
    notes speak of several."""
    return r["value"] in ONE_T123 and not PLURAL.search(r.get("notes", ""))


def t123_reject(r, edge_m, area_m2, n_styled=1, cfg=None):
    """Why T-123's match would not let row r style an outline edge_m beyond the edge and area_m2 big, or "" (used by
    apply and by the lap-wide replay in docs/windows-findings.md)."""
    cfg = cfg or MATCH_T123[0] or {}
    if t123_portable(r) and area_m2 > float(cfg.get("portable_max_m2", 12.0)):
        return "portable"
    if t123_kerb(r) and edge_m >= float(cfg.get("kerb_reach_m", 14.0)):
        return "kerb"
    if n_styled > 1 and t123_one(r):
        return "one"
    return ""


def read_notes(value, notes):
    """(wall looks in the order named, roof look or None, roof shape or None, storeys or None) from a row."""
    n = notes or ""
    if SKIP_PLANTS[0]:
        n = PLANTS.sub(" ", n)
    roof = next((look for pat, look in ROOF_WORDS if re.search(pat, n, re.I)), None)
    shape = "flat" if re.search(r"flat roof", n, re.I) else ("hipped" if re.search(r"hipped|hip-roof", n, re.I) else None)
    storeys = next((k for pat, k in STOREYS if re.search(pat, n, re.I)), VALUE_STOREYS.get(value))
    body = BEHIND.sub(" ", NOT_WALL.sub(" ", PAIRED.sub(" ", n)))
    found = []
    for pat, look in WALL_WORDS:
        for m in re.finditer(pat, body, re.I):
            found.append((m.start(), look))
        body = re.sub(pat, lambda m: " " * len(m.group(0)), body, flags=re.I)   # a word is read once
    walls = []
    for _, look in sorted(found):
        if look not in walls:
            walls.append(look)
    if value in ("farm", "garage_workshop", "industrial") and "cladding_green" not in walls:
        walls = [w for w in walls if w != "cladding_green"]
    elif value not in ("farm", "garage_workshop", "industrial"):
        walls = ["pastel_green" if w == "cladding_green" else w for w in walls]
    return walls, roof, shape, storeys


# T-137 (scenery.paint_t137.one_per_row, set in apply): a row's paint colour on one building. {} while on, None off.
PAINT_ROWS = [None]


def paint_one_per_row(sc):
    """T-137: a film row that names a paint colour (styles.PAINT_COLOURS: pale blue, pink, yellow, green, teal,
    blue-grey, mauve) gives it to one building, the one the row covers most and then the nearest the road, not to every
    building it styles: "cream and pale blue rendered semis" (Union Mills, car 2022 294.4 s) painted both pairs blue,
    "grey-mauve 2-storey house" (Kirk Michael, 2023 489.5 s) four buildings, "static mobile homes and yellow skips" four
    sheds yellow. The other buildings take the row's own white, cream, stone or brick if the row speaks of several
    buildings; a row about one house ("blue and grey painted 2-storey house", Union Mills, 2023 114.7 s: its grey is
    the house's bands, not five grey neighbours) leaves its neighbours to the rule. Each change is counted in
    sc.stats paint_t137_row_*."""
    import styles
    n_kept = n_plain = n_rule = 0
    for key, d in PAINT_ROWS[0].items():
        cols = [w for w in d["walls"] if styles.is_paint_colour(w)]
        if not cols:
            continue
        mine = [(i, ov, e) for i, ov, e in d["hits"] if (sc.film_style.get(i) or {}).get("_paint_row") == key]
        if not mine:
            continue
        plain = [w for w in d["walls"] if not styles.is_paint_colour(w)]
        notes = d["r"].get("notes", "")
        # a row about something else than homes (sheds, a yard): its colour is a thing in it unless its subject names it
        subj_ok = d["r"]["value"] in HOMES or any(re.search(pat, row_subject(notes), re.I)
                                                  for pat, look in WALL_WORDS if look in cols)
        # the house, not its shed: an outline of 45 m2 or more first, then the row's cover, then the nearest the road
        keep = max(mine, key=lambda t: (sc.buildings[t[0]][1].area >= 45.0, t[1], -t[2]))[0] if subj_ok else None
        plural = bool(PLURAL.search(notes))
        for i, _, _ in mine:
            st_ = sc.film_style[i]
            if i == keep:
                n_kept += 1
                continue
            if st_.get("wall") in cols or any(w in cols for w in st_.get("film_walls") or []):
                if plain and plural:
                    st_["wall"] = st_["wall"] if st_.get("wall") in plain else plain[0]
                    st_["film_walls"] = list(plain)
                    st_["chimney"] = "chimney_stone" if st_["wall"].startswith("stone") else (
                        "chimney_brick" if st_["wall"].startswith("brick") else "chimney_render")
                    n_plain += 1
                elif styles.paint_other(("row", int(i))):
                    w_ = styles.paint_other(("row", int(i)))        # T-137: white or cream, as the films show the rest
                    st_.update(wall=w_, film_walls=[w_], chimney="chimney_render")
                    n_rule += 1
                else:
                    for k_ in ("wall", "film_walls", "chimney"):
                        st_.pop(k_, None)
                    n_rule += 1
    sc.stats["paint_t137_row_kept"] = n_kept
    sc.stats["paint_t137_row_to_plain"] = n_plain
    sc.stats["paint_t137_row_to_rule"] = n_rule


def apply(sc, surface, out=None):
    """Sets sc.film_style {building index: style override} and appends the buildings only the films know to
    sc.buildings. Returns the report rows."""
    c = sc.c.get("film_buildings")
    c = {} if c is None or c is True else ({"on": False} if c is False else dict(c))
    sc.film_style, sc.film_note, sc.film_canopies = {}, {}, []
    sc.film_single = {}                         # (film, from, to, side, value) of a one-building row -> that building's centroid
                                                # (NOBODY: the row types no building)
    fm_ = sc.c.get("film_match_t123") or {}
    MATCH_T123[0] = dict(fm_) if fm_.get("enabled", False) else None
    pt_ = sc.c.get("paint_t137") or {}
    PAINT_ROWS[0] = {} if pt_.get("enabled", False) and pt_.get("one_per_row", True) else None
    path = getattr(sc, "work", sc.root) / "data/roadside_survey.csv"
    if not c.get("enabled", c.get("on", c.get(True, True))) or not path.exists():
        return []
    slack, reach = float(c.get("match_slack_m", 12.0)), float(c.get("match_reach_m", 45.0))
    add_slack = float(c.get("add_slack_m", 25.0))
    st = np.asarray(sc.st, float)
    lo, hi = float(st[0]), float(st[-1])
    tree = cKDTree(np.c_[sc.pe, sc.pn])

    def place(g):
        """(station from, station to, side, distance beyond the road edge) of a footprint."""
        xy = shapely.get_coordinates(g)[:, :2]
        _, j = tree.query(xy)
        lat = (xy[:, 0] - sc.pe[j]) * sc.le[j] + (xy[:, 1] - sc.pn[j]) * sc.ln[j]
        cx, cy = g.centroid.x, g.centroid.y
        jc = int(tree.query([cx, cy])[1])
        side = "L" if (cx - sc.pe[jc]) * sc.le[jc] + (cy - sc.pn[jc]) * sc.ln[jc] > 0 else "R"
        return float(st[j].min()), float(st[j].max()), side, float((np.abs(lat) - sc.half[j]).min())

    placed = [place(g) for _, g in sc.buildings]
    lm_by = getattr(getattr(sc, "landmarks", None), "by_building", {}) or {}
    landmark = set(lm_by)
    one_pub = bool(c.get("one_pub", True))
    pub_clear = float(c.get("pub_clear_m", 80.0))
    pub_names = set(c.get("pub_landmarks") or [])
    # the named pubs' stations (their mapped footprints, either side of the road: a pub on a square or a corner is
    # seen from both)
    pubs_at = [(placed[i][0], placed[i][1], it.get("name", "")) for i, it in lm_by.items()
               if it.get("name") in pub_names and i < len(placed)]

    def near_pub(a_, b_):
        return next((n_ for s0, s1, n_ in pubs_at if s0 - pub_clear <= b_ and a_ <= s1 + pub_clear), None) if one_pub else None
    lm_add = bool(c.get("landmark_blocks_add", True))
    # places config/landmarks.yaml already models by station and side (cabins, huts, stands, styled shelters): the
    # film row there is that landmark, so no second building is added beside it (s4: four Mountain cabins stood twice)
    modelled = []
    lmp = sc.root / "config/landmarks.yaml"
    if lmp.exists():
        import yaml
        for it in (yaml.safe_load(lmp.read_text(encoding="utf-8")) or {}).get("landmarks", []):
            ref = it.get("station_ref")
            if ref is not None and it.get("side") in ("L", "R") and it.get("type") not in ("ground", "clear", "wall"):
                a_, b_ = (ref if isinstance(ref, list) else [ref, ref])
                modelled.append((float(a_), float(b_), it["side"]))
    rows = []
    # the 2022 road car (scenery.CAR2022_RANK, 1.3-1.6) below the newer films: it styles a footprint no newer row
    # describes and, under rank 2, adds none (the add below takes q >= 2)
    from scenery import with_car2022
    rank_ = with_car2022(RANK)
    with path.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            q = rank_.get((r["film"], r["confidence"]), 0)
            if r["kind"] != "building" or not q:
                continue
            try:
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            except ValueError:
                continue
            if b < lo or a > hi:
                continue
            for side in ("L", "R") if r["side"] in ("B", "both") else (r["side"],):
                rows.append((q, a, b, side, r))
    rows.sort(key=lambda t: (-t[0], t[1]))
    best = {}                                   # building index -> (rank, overlap)
    restyled = {}
    report = []
    segs = shapely.STRtree([g for _, g in sc.segments]) if getattr(sc, "segments", None) else None
    seg_geoms = [g for _, g in sc.segments] if segs is not None else []
    n_style = n_add = 0
    dropped = []
    for q, a, b, side, r in rows:
        walls, roof, shape, storeys = read_notes(r["value"], r.get("notes", ""))
        if r["value"] in PUB_VALUES and near_pub(a, b):
            sc.film_single[(r["film"], a, b, side, r["value"])] = NOBODY
            dropped.append(dict(station_m=int((a + b) / 2), side=side, what=f"pub row dropped: {near_pub(a, b)}",
                                value=r["value"], wall="", film=r["film"], notes=r.get("notes", "")[:80]))
            continue
        if r["value"] == "petrol_station":
            mid = (a + b) / 2
            # a landmark forecourt that claims the filling station's rows (`claims_petrol_rows: true`, T-117, Bray Hill):
            # the row is that landmark, so it styles no neighbour (with the canopy drawn by the landmark, the Bray Hill
            # rows fell through to the house styling and turned the semis beyond it stone, white and brick)
            if any(i in landmark and lm_by[i].get("claims_petrol_rows") and p[2] == side and
                   abs((p[0] + p[1]) / 2 - mid) < 160.0 for i, p in enumerate(placed)):
                continue
            roofs = [(i, p) for i, p in enumerate(placed) if p[2] == side and p[3] < reach and i not in landmark
                     and abs((p[0] + p[1]) / 2 - mid) < 160.0 and (sc.buildings[i][0].get("class") or "") == "roof"]
            if q >= 4 and roofs and not any(abs(c_[0] - mid) < 200.0 and c_[1] == side for c_ in sc.film_canopies):
                n_ = r.get("notes", "").lower()
                fascia = "sign_red" if re.search("red|orange", n_) else "banner_yellow" if "yellow" in n_ else \
                    "sign_blue" if "blue" in n_ else "sign_green" if "green" in n_ else "steel_white"
                i0, p0 = min(roofs, key=lambda t: abs((t[1][0] + t[1][1]) / 2 - mid))
                g = sc.buildings[i0][1]
                kc = int(tree.query([g.centroid.x, g.centroid.y])[1])
                rc = np.asarray(g.minimum_rotated_rectangle.exterior.coords)[:, :2]
                e1, e2 = np.linalg.norm(rc[1] - rc[0]), np.linalg.norm(rc[2] - rc[1])
                sc.film_canopies.append((float(st[kc]), side, float(g.centroid.x), float(g.centroid.y),
                                         float(np.arctan2(sc.tn[kc], sc.te[kc])), fascia,
                                         float(np.clip(max(e1, e2), 6.0, 18.0)), float(np.clip(min(e1, e2), 4.0, 10.0))))
                sc.film_style[i0] = {"_skip": True}         # not drawn as a shed: Scenery.build draws the canopy
                best[i0] = (9, 9, 9)
                c0 = (p0[0] + p0[1]) / 2
                shops = [(i, p) for i, p in enumerate(placed) if p[2] == side and i != i0 and i not in landmark and
                         i not in best and sc.buildings[i][1].area >= 30.0 and abs((p[0] + p[1]) / 2 - c0) < 45.0]
                if shops:
                    i1, _ = min(shops, key=lambda t: abs((t[1][0] + t[1][1]) / 2 - c0) + t[1][3])
                    sc.film_style[i1] = dict(kind="shop", wall="render_white", storeys=1, roof_shape="flat", roof="flat_grey",
                                             chimneys=0, _source=f"film:{r['film']}")
                    sc.film_note[i1] = f"film ({r['film']} {r.get('t_from_s', '')} s): the shop of the filling station"
                    best[i1] = (9, 9, 9)
                report.append(dict(station_m=int(c0), side=side, what="canopy", value=r["value"], wall=fascia,
                                   film=r["film"], notes=r.get("notes", "")[:80]))
                continue
        # a row the film puts at the pavement (set-back 0-2) is not a mapped house far back in its garden: only a
        # footprint within front_reach_m answers it (Scenery._fronts_to_pavement moves those within 14 m); else a house
        # is added at the pavement if there is room (review-v16s 3.1: Kirk Michael's Tack Box shop, 2023 film 491.9 s,
        # styled a footprint 35 m back and nothing stood at the pavement). Its far neighbours keep their own looks.
        at_kerb = (r.get("setback") or "").strip() in ("0", "1", "2") and r["value"] in HOMES
        # (and on the row's own stations, +- kerb_slack_m, not a shed: a neighbour's outbuilding 10 m before the row
        # answered the Tack Box row)
        reach_ = float(c.get("front_reach_m", 14.0)) if at_kerb else reach
        sl_, asl_ = (float(c.get("kerb_slack_m", 4.0)),) * 2 if at_kerb else (slack, add_slack)

        def house(i):
            return not at_kerb or sc.buildings[i][1].area >= 30.0
        hits = [(i, p) for i, p in enumerate(placed) if p[2] == side and p[3] < reach_ and p[1] >= a - sl_ and p[0] <= b + sl_ and house(i)]
        far_hits = [] if hits or not at_kerb else \
            [(i, p) for i, p in enumerate(placed) if p[2] == side and p[3] < reach and p[1] >= a - slack and p[0] <= b + slack]
        if not hits and q >= 2 and r["value"] in SIZE and not SKIP_NOTES.search(r.get("notes", "")) and \
                not any(p[2] == side and p[3] < reach_ and p[1] >= a - asl_ and p[0] <= b + asl_ and house(i) for i, p in enumerate(placed)) and \
                not any(m[2] == side and m[1] >= a - add_slack and m[0] <= b + add_slack for m in modelled) and \
                not (lm_add and any(i in landmark and p[2] == side and p[3] < reach and p[1] >= a - add_slack and
                                    p[0] <= b + add_slack for i, p in enumerate(placed))):
            new = _footprint(sc, tree, st, (a + b) / 2, b - a, side, r, sc.buildings, segs, seg_geoms)
            if new is not None:
                rec = {"id": f"film:{r['film']}:{int(a)}:{side}", "class": "", "subtype": "", "names": None,
                       "film_added": True}
                sc.buildings.append((rec, new))
                placed.append(place(new))
                hits = [(len(placed) - 1, placed[-1])]
                n_add += 1
                report.append(dict(station_m=int((a + b) / 2), side=side, what="added", value=r["value"],
                                   wall=",".join(walls), film=r["film"], notes=r.get("notes", "")[:80]))
        if at_kerb and __import__("os").environ.get("FRONTS_DEBUG"):
            print(f"  kerb row {a:.0f}-{b:.0f} {side} {r['value']} q={q}: hits {[(round(p[0]), round(p[3], 1)) for _, p in hits]} far {len(far_hits)}", flush=True)
        hits = hits or far_hits                     # nothing added at the pavement: the far house carries the film's look
        m123 = MATCH_T123[0]
        if m123 is not None:
            # T-123: the row styles what it describes. A row at the footway does not style a house 14 m or more back
            # (Kirk Michael: the Old Courthouse row and the houses behind it), a row about a portaloo, a tent or a bus
            # shelter no outline bigger than one (42,039 R: the green steel store). A landmark stays in: it is the row's
            # own building, and it takes the row (the loop below leaves landmarks as they are).
            hits = [(i, p) for i, p in hits if i in landmark or not t123_reject(r, p[3], sc.buildings[i][1].area, cfg=m123)]
        # a row that names one building (a chapel, a pub, "white house at the corner") styles one building: the nearest
        # the road of those on its span, not every footprint within the slack (villages pass 12 Dec, Kirk Michael
        # 23,392-23,410 m R: one "small dark stone chapel" row turned four buildings to stone, three of them the white
        # and cream houses the 2023 film shows at 488.6-489.1 s). The others keep the rows that do describe them.
        # (a pub, hotel, chapel, church or hall is one building however long the row: Parliament Square, Ramsey, one
        # "large pale yellow 3-storey building with clock gable" row made ten yellow pubs, 38,116-38,199 m L)
        if one_pub and r["value"] in PUB_VALUES:
            # a pub or hotel row is one building even where the notes speak of several, and even with one footprint
            # in reach: house_types and Scenery._film_style must not type its neighbours (8 m slack, any reach)
            if not hits:
                sc.film_single[(r["film"], a, b, side, r["value"])] = NOBODY
            elif len(hits) == 1:
                g0 = sc.buildings[hits[0][0]][1].centroid
                sc.film_single[(r["film"], a, b, side, r["value"])] = (round(g0.x, 1), round(g0.y, 1))
        # (T-123: any row of one building, of any length, and the "other" rows: one outline unless the notes say several)
        old_one = r["value"] in SINGLE and (b - a <= 30.0 or r["value"] in ONE_ALWAYS) and \
            (not PLURAL.search(r.get("notes", "")) or (one_pub and r["value"] in PUB_VALUES))
        new_one = m123 is not None and t123_one(r) and not old_one and len(hits) > 1
        if new_one:
            # T-123: the outline is chosen among those this row can still style: one a better row already holds (a
            # longer cover, a surer film) is that row's building (Ramsey 38,272 L: the white house row, not the showroom)
            tier_ = 2 if q >= 4 else 1 if q >= 2 else 0

            def free(t):
                i, p = t
                ov_ = (min(p[1], b) - max(p[0], a)) / max(min(b - a, p[1] - p[0]), 1.0)
                return i in landmark or not (i in best and best[i] >= (tier_, round(ov_, 2), q))
            hits = [t for t in hits if free(t)] or hits
        if (old_one or new_one) and len(hits) > 1:
            mid_ = (a + b) / 2
            one_ = min(hits, key=lambda t: (sc.buildings[t[0]][1].area < 45.0, not (t[1][1] >= a - 4.0 and t[1][0] <= b + 4.0),
                                            round(t[1][3] / 3.0), abs((t[1][0] + t[1][1]) / 2 - mid_)))
            if old_one:
                hits = [one_]
                g0 = sc.buildings[hits[0][0]][1].centroid
                sc.film_single[(r["film"], a, b, side, r["value"])] = (round(g0.x, 1), round(g0.y, 1))
            else:
                # T-123: the one building, with the outlines that share a wall with it (the map cuts one building into
                # parts: the Kella distillery at 31,750-31,770 R, the flats at 38,233-38,246 L). house_types and
                # Scenery._film_style read the row as before (no film_single).
                keep, todo = {one_[0]}, [one_[0]]
                while todo:
                    g_ = sc.buildings[todo.pop()][1]
                    for i, _ in hits:
                        if i not in keep and sc.buildings[i][1].distance(g_) < float(m123.get("joined_m", 0.5)):
                            keep.add(i)
                            todo.append(i)
                hits = [h for h in hits if h[0] in keep]
        hits.sort(key=lambda t: t[1][0])
        k = 0
        for i, p in hits:
            if i in landmark:
                continue
            # how much of the shorter of the two (the row, the building) the overlap covers: a short row that lies
            # on one building names it, against a long row that only brushes it (Sulby, 30,885-30,897 m L: the
            # slate-faced building before the hotel went white from the 54 m "white houses" row beside it)
            ov = (min(p[1], b) - max(p[0], a)) / max(min(b - a, p[1] - p[0]), 1.0)
            # one film's rows compete on that cover, then on confidence; the 2023 film still outranks Harrison
            tier = 2 if q >= 4 else 1 if q >= 2 else 0
            if i in best and best[i] >= (tier, round(ov, 2), q):
                continue
            # a far outbuilding behind the house the film means keeps its own look
            if p[3] > 25 and any(pp[3] < p[3] - 8 for _, pp in hits):
                continue
            best[i] = (tier, round(ov, 2), q)
            style = {"_source": f"film:{r['film']}"}
            if walls:
                style["wall"] = walls[k % len(walls)]
                # every colour the row names, for a terrace drawn from one footprint: each house one of them, and a row
                # that names one colour keeps the terrace that colour (the paint panels were random pastels otherwise)
                style["film_walls"] = list(walls)
                style["film_order"] = bool(re.search(r"\bthen\b", r.get("notes", ""), re.I))   # "blue-grey house then white cottages"
                if PAINT_ROWS[0] is not None:       # T-137: whose colour this is, for the one-building rule after the loop
                    style["film_plural"] = bool(PLURAL.search(r.get("notes", "")))
                    style["_paint_row"] = (id(r), side)
                    PAINT_ROWS[0].setdefault((id(r), side), dict(r=r, walls=list(walls), hits=[]))["hits"].append(
                        (i, round(ov, 2), p[3]))
                style["chimney"] = "chimney_stone" if style["wall"].startswith("stone") else (
                    "chimney_brick" if style["wall"].startswith("brick") else "chimney_render")
                k += 1
            if roof:
                style["roof"] = roof
            if shape:
                style["roof_shape"] = shape
            if storeys and (sc.buildings[i][1].area >= 45.0 or
                            any(re.search(pat, r.get("notes", ""), re.I) for pat, _ in STOREYS)):
                style["storeys"] = storeys      # not a shed beside the house, unless the notes count its storeys
            added = bool(sc.buildings[i][0].get("film_added"))
            if added or (r["value"] in HOMES and sc.buildings[i][1].area >= 45.0):
                # a mapped building the rule would draw as a windowless barn or shed is a house if the film says so
                kind = KIND.get(r["value"], "detached")
                if r["value"] == "farm" and re.search(r"barn|shed|outbuilding", r.get("notes", ""), re.I):
                    kind = "barn"
                homes = kind in ("detached", "semi", "terrace", "cottage", "pub", "shop")
                style.update(kind=kind, windows=homes or kind == "church", door=homes,
                             chimneys=(2 if kind in ("terrace", "cottage", "pub") else 1) if homes else 0)
                # the film says whether it is a shop: the rule gave one town terrace in twelve a shopfront the full length
                # of its front wall (Kirk Michael 23,255 m R: 30 m of dark glass on the white terrace of 2023 486.6 s)
                style["shopfront"] = kind == "shop" or bool(re.search(r"shop ?front|display window", r.get("notes", ""), re.I))
            if added:
                style.update(ridge="road", shopfront=False, porch=False, bays=0)
                style.setdefault("storeys", SIZE.get(r["value"], (0, 0, 2))[2])   # a value SIZE lacks ("other"): two storeys
                style.setdefault("wall", "render_white" if homes else "stone_manx")
                style.setdefault("roof", "metal_grey" if kind in ("barn", "industrial") else "slate_grey")
                style.setdefault("roof_shape", "gabled")
            if len(style) > 1:
                sc.film_style[i] = style
                sc.film_note[i] = f"film {'added' if added else 'look'} ({r['film']} {r.get('t_from_s', '')} s): {r.get('notes', '')[:80]}"
                if not added:
                    restyled[i] = dict(station_m=int((p[0] + p[1]) / 2), side=side, what="restyled", value=r["value"],
                                       wall=style.get("wall", ""), film=r["film"], notes=r.get("notes", "")[:80])
    if PAINT_ROWS[0]:
        paint_one_per_row(sc)
    if one_pub:
        # pub and hotel rows the loop above does not read (a film and confidence outside RANK, e.g. Harrison low) are
        # still read by house_types and Scenery._film_style: give each its one footprint too, or none
        with path.open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["kind"] != "building" or r["value"] not in PUB_VALUES:
                    continue
                try:
                    a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                except ValueError:
                    continue
                if b < lo - 50 or a > hi + 50:
                    continue
                for side in ("L", "R") if r["side"] in ("B", "both") else (r["side"],):
                    key = (r["film"], a, b, side, r["value"])
                    if key in sc.film_single:
                        continue
                    if near_pub(a, b):
                        sc.film_single[key] = NOBODY
                        dropped.append(dict(station_m=int((a + b) / 2), side=side, what=f"pub row dropped: {near_pub(a, b)}",
                                            value=r["value"], wall="", film=r["film"], notes=r.get("notes", "")[:80]))
                        continue
                    mid_ = (a + b) / 2
                    hs = [(i, p) for i, p in enumerate(placed) if p[2] == side and p[3] < reach and p[1] >= a - 8.0 and p[0] <= b + 8.0]
                    if not hs:
                        sc.film_single[key] = NOBODY
                        continue
                    i0, _ = min(hs, key=lambda t: (sc.buildings[t[0]][1].area < 45.0, not (t[1][1] >= a - 4.0 and t[1][0] <= b + 4.0),
                                                    round(t[1][3] / 3.0), abs((t[1][0] + t[1][1]) / 2 - mid_)))
                    g0 = sc.buildings[i0][1].centroid
                    sc.film_single[key] = (round(g0.x, 1), round(g0.y, 1))
        sc.stats["film_pub_rows_dropped"] = len(dropped)
        if dropped:
            print("film buildings: pub rows at a named pub, typing nothing: " +
                  ", ".join(f"{d['station_m']} {d['side']} ({d['what'][17:]})" for d in dropped), flush=True)
    report += [restyled[i] for i in sorted(restyled, key=lambda i: restyled[i]["station_m"])] + dropped
    n_style = sum(1 for v in sc.film_style.values() if not v.get("_skip"))
    sc.stats["film_buildings"] = {"rows": len(rows), "restyled": n_style - n_add, "added": n_add,
                                "canopies": len(sc.film_canopies)}
    print(f"film buildings: {len(rows)} rows, {n_style - n_add} mapped buildings restyled, {n_add} added", flush=True)
    if out is not None:
        with open(out / "film_buildings.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=["station_m", "side", "what", "value", "wall", "film", "notes"])
            w.writeheader()
            w.writerows(report)
    return report


def _footprint(sc, tree, st, station, span, side, r, buildings, segs, seg_geoms):
    """A rectangle along the road for a building the film saw and the map lacks, or None where it will not fit."""
    length, depth, _ = SIZE[r["value"]]
    length = float(np.clip(span, 8.0, length)) if r["value"] != "terrace" else float(np.clip(span, 12.0, length))
    back = SETBACK.get((r.get("setback") or "").strip(), 8.0)
    n = r.get("notes", "")
    if re.search(r"\bfar\b|far off|distance", n, re.I):
        back = max(back, 20.0)
    elif re.search(r"set back|behind|beyond", n, re.I):
        back = max(back, 8.0)
    sg = 1.0 if side == "L" else -1.0
    near = shapely.STRtree([g for _, g in buildings]) if buildings else None
    for dback in (0.0, 3.0, 6.0):
        for dalong in (0.0, 8.0, -8.0):
            k = int(np.argmin(np.abs(st - (station + dalong))))
            t = np.array([sc.te[k], sc.tn[k]])
            nrm = sg * np.array([sc.le[k], sc.ln[k]])
            o = float(sc.half[k]) + back + dback
            c0 = np.array([sc.pe[k], sc.pn[k]]) + nrm * o
            pts = [c0 - t * length / 2, c0 + t * length / 2, c0 + t * length / 2 + nrm * depth, c0 - t * length / 2 + nrm * depth]
            poly = Polygon(pts)
            # the whole footprint clear of the course (a bend can swing the road into it)
            xy = np.asarray(poly.exterior.coords)[:, :2]
            _, j = tree.query(xy)
            lat = np.abs((xy[:, 0] - sc.pe[j]) * sc.le[j] + (xy[:, 1] - sc.pn[j]) * sc.ln[j]) - sc.half[j]
            if lat.min() < min(back, 1.0) - 0.05:
                continue
            if near is not None and len(near.query(poly.buffer(1.5), predicate="intersects")):
                continue
            if segs is not None and any(seg_geoms[i].distance(poly) < 3.0 for i in segs.query(poly.buffer(3.0))
                                        if seg_geoms[i].distance(shapely.geometry.Point(sc.pe[k], sc.pn[k])) > 1.5 or
                                        seg_geoms[i].distance(poly) < 0.5):
                continue
            return poly
    return None
