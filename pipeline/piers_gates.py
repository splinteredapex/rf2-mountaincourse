"""Piers and gates at openings (T-083, 19 Dec 2026; docs/piers-and-gates.md; config/course.yaml scenery.piers_gates).

Chris, drive of 0.39.1: "Random stone wall columns at side road entrances throughout course not connected to a wall",
"Random brown roadside gates need reviewing". Two rules stood the piers: scenery._junction_ends (a pier each side of
every farm or private mouth, whatever the edge there) and scenery._gateposts (a pair at every film drive, 1 m off the
edge whatever the wall's setback). Here the piers they want are held until every wall, bank, hedge and fence of the
scenery is drawn (scenery.edge_log), then each stands only where it meets one (or moves onto the free end of one close
by), in the wall's own stone or white. The gate helpers read a film row's note for whether a gate is there and what it
is made of.
"""
import re

import numpy as np
import shapely

DEFAULTS = {"enabled": True, "piers_need_wall": True, "join_m": 1.0, "snap_m": 2.5, "look_from_wall": True,
            "gate_needs_note": True, "gate_looks": True, "timber_look": "sill_stone", "post_look": "sill_stone",
            "rule_gates_need_film": True}

# what a pier may stand against: not race barriers, verges, kerbs or the road's own furniture
NOT_A_WALL = re.compile(r"armco|barrier|bale|tyre|pad|grass_verge|kerb|sheet|banner|board|tape|race|water|crowd|shadow",
                        re.I)
PIER_HALF = 0.25                     # the piers are 0.5 m square


def cfg(c):
    """scenery.piers_gates merged over DEFAULTS, or None when it is off (false or enabled: false = as 0.39.1)."""
    v = (c or {}).get("piers_gates")
    if v is False or v is None:
        return None
    v = dict(DEFAULTS, **(v if isinstance(v, dict) else {}))
    return v if v.get("enabled", True) else None


def part(c, key):
    """One part of scenery.piers_gates, or False when the block or the part is off."""
    v = cfg(c)
    return v is not None and bool(v.get(key, DEFAULTS.get(key)))


# ---------------------------------------------------------------- the film's notes
_GATE = re.compile(r"\bgates?\b(?![- ]?(?:way|post|pier|pillar))|five[- ]bar|kissing gate", re.I)
_PIERS = re.compile(r"\b(?:piers?|pillars?|gateposts?|gate[- ]posts?)\b", re.I)


def names_gate(notes):
    """True when a film note names a gate leaf ("metal gate", "five-bar", "field gate"), not a gateway or gate piers."""
    return bool(_GATE.search(notes or ""))


def names_piers(notes):
    return bool(_PIERS.search(notes or ""))


_PIER_LOOK = re.compile(r"\b(white(?:washed|[- ]painted)?|render(?:ed)?|stone|slate|brick|concrete)[- ](?:[a-z-]+ ){0,2}"
                        r"(?:piers?|pillars?|gateposts?|gate[- ]posts?)\b", re.I)


def pier_look(notes):
    """The piers' look where the note gives it ("white gate pillars", "stone piers", "brick piers"), else None."""
    m = _PIER_LOOK.search(notes or "")
    if not m:
        return None
    w = m.group(1).lower()
    return "render_white" if w.startswith(("white", "render")) else "brick_red" if w == "brick" else \
        "concrete" if w == "concrete" else "stone_manx"


def leaf_wanted(notes):
    """A film field_gate row draws a gate leaf: its note names a gate, or it has no note (the surveyor classed it a
    gate and said no more). "gap in hedge", "sandy track into field", "yellow barrier across field entrance": none."""
    n = (notes or "").strip()
    return not n or names_gate(n)


def gate_look(notes, timber_look="sill_stone"):
    """The leaf's look from the words for the gate itself. Metal, galvanised or steel first (a "metal gate with timber
    posts" is a metal gate); white only where the gate is white ("white gate", "white timber gate", "white-painted",
    not "white notices" or "the white house"); timber or wooden = timber_look; no word = steel_grey (galvanised, the
    commonest in the films)."""
    n = (notes or "").lower()
    if re.search(r"white[- ](?:painted |timber |metal |steel |five[- ]bar |field |farm |rail )*gates?\b|gate[^,;.]{0,12}white[- ]painted|"
                 r"white-painted", n):
        return "steel_white"
    if re.search(r"metal|galvan|steel|tubular", n):
        return "steel_grey"
    if re.search(r"timber|wood", n):
        return timber_look
    return "steel_grey"


# ---------------------------------------------------------------- piers held until the walls are drawn
def want_pier(sc, **p):
    """Hold a pier (x, y, look, h, z0, heading, layer, cap, src, film_piers, look_fixed) for resolve(). film_piers: a film
    note names piers or pillars here, so the pier may also end a hedge, bank or fence; a rule's pier ends only a masonry
    wall. look_fixed: the note gives the piers' look, which the wall's does not replace."""
    sc.__dict__.setdefault("_pending_piers", []).append(p)


def wall_look(mat, look):
    """A pier against a masonry wall takes its look: stone -> stone_manx, white or rendered -> render_white, brick ->
    brick_red, concrete -> concrete. Against a hedge, bank or fence it keeps its own."""
    m = (mat or "").lower()
    if "brick" in m:
        return "brick_red"
    if "white" in m or "render" in m or m == "wall_house":
        return "render_white"
    if "stone" in m or "slate" in m:
        return "stone_manx"
    if "industrial" in m or "concrete" in m:
        return "concrete"
    return look


SOFT = re.compile(r"hedge|bank|fence|wire|rail|shrub|leaf", re.I)


def masonry(mat):
    """A wall a rule's pier may end: stone, rendered, white, brick, concrete (not a hedge, bank or fence)."""
    return not SOFT.search(str(mat))


def _walls(sc):
    """(lines, half widths, mats) of the edges drawn so far that a pier may stand against."""
    out = []
    for d, h, w, mat, kind, base in getattr(sc, "edge_log", []):
        d = np.asarray(d, float)
        if kind == "RaceDay" or NOT_A_WALL.search(str(mat)) or len(d) < 2 or h < 0.3:
            continue
        out.append((shapely.linestrings(d[:, :2]), max(float(w), 0.05) / 2, str(mat)))
    return out


def resolve(sc, lay, surface, P):
    """Draw the held piers: each stands where a wall comes within join_m of its face, moves onto a wall's free end
    within snap_m, or is not drawn. Stats: piers_gates.{held, joined, snapped, dropped}."""
    from landmark_models import _abox
    import scenery as _sc
    pend = sc.__dict__.pop("_pending_piers", [])
    v = cfg(sc.c) or DEFAULTS
    join_m, snap_m = float(v["join_m"]), float(v["snap_m"])
    walls = _walls(sc)
    geoms = [g for g, _, _ in walls]
    tree = shapely.STRtree(geoms) if geoms else None
    # the free ends: an end of a wall no other wall passes within 0.6 m of (an opening's edge, not a join mid-run)
    ends = []
    for k, (g, hw, mat) in enumerate(walls):
        xy = shapely.get_coordinates(g)
        for q in (xy[0], xy[-1]):
            near = tree.query(shapely.points(q).buffer(0.6), predicate="intersects")
            if not any(int(j) != k for j in near):
                ends.append((q, k))
    etree = shapely.STRtree([shapely.points(q) for q, _ in ends]) if ends else None
    used = set()
    st = {"held": len(pend), "joined": 0, "snapped": 0, "dropped": 0}
    v2_ = _sc.wall_v2(sc.c)
    for p in pend:
        q = np.array([p["x"], p["y"]])
        best = None
        if tree is not None:
            for j in tree.query(shapely.points(q).buffer(join_m + PIER_HALF + 1.0)):
                g, hw, mat = walls[int(j)]
                if not (masonry(mat) or p.get("film_piers")):
                    continue                    # a rule's pier ends a wall, not a hedge or bank (no film shows it)
                gap = float(shapely.distance(shapely.points(q), g)) - hw - PIER_HALF
                if gap <= join_m and (best is None or gap < best[0]):
                    best = (gap, mat)
        if best is None and etree is not None:
            cand = []
            for j in etree.query(shapely.points(q).buffer(snap_m)):
                e, k = ends[int(j)]
                if not (masonry(walls[k][2]) or p.get("film_piers")):
                    continue
                dd = float(np.linalg.norm(e - q))
                if dd <= snap_m and int(j) not in used:
                    cand.append((dd, int(j), e, walls[k][2]))
            if cand:
                dd, j, e, mat = min(cand, key=lambda t: t[0])
                used.add(j)
                q = np.asarray(e, float)
                best = (None, mat)
                st["snapped"] += 1
        if best is None:
            st["dropped"] += 1
            continue
        if best[0] is not None:
            st["joined"] += 1
        look = p["look"]
        if v.get("look_from_wall", True) and not p.get("look_fixed"):     # the film's own word for the piers wins
            look = wall_look(best[1], look)
        z = float(surface(q[0], q[1])[0])
        _abox(lay, p["layer"], look, q[0], q[1], z + p["z0"], P, 0.5, 0.5, p["h"], p["heading"])
        top = z + p["z0"] + p["h"]
        if p.get("cap") == "v2" and v2_["enabled"] and v2_["pier_caps"].get("enabled", True):
            _sc.pier_cap(lay, p["layer"], look if look == "render_white" else "concrete", q[0], q[1], top, P, 0.5,
                         p["heading"])
        elif p.get("cap"):
            _abox(lay, p["layer"], "concrete", q[0], q[1], top, P, 0.58, 0.58, 0.08, p["heading"])
    sc.stats["piers_gates"] = st
    return st
