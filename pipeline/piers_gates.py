"""Piers and gates at openings (T-083, 19 Dec 2026; docs/piers-and-gates.md; config/course.yaml scenery.piers_gates).

Chris, drive of 0.39.1: "Random stone wall columns at side road entrances throughout course not connected to a wall",
"Random brown roadside gates need reviewing". Two rules stood the piers: scenery._junction_ends (a pier each side of
every farm or private mouth, whatever the edge there) and scenery._gateposts (a pair at every film drive, 1 m off the
edge whatever the wall's setback). Here the piers they want are held until every wall, bank, hedge and fence of the
scenery is drawn (scenery.edge_log), then each stands only where it meets one (or moves onto the free end of one close
by), in the wall's own stone or white. The gate helpers read a film row's note for whether a gate is there and what it
is made of.
"""
import pathlib
import re

import numpy as np
import shapely

DEFAULTS = {"enabled": True, "piers_need_wall": True, "join_m": 1.0, "snap_m": 2.5, "look_from_wall": True,
            "gate_needs_note": True, "gate_looks": True, "timber_look": "sill_stone", "post_look": "sill_stone",
            "rule_gates_need_film": True, "final_check": True, "pier_over_wall_m": 0.3}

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
        out.append((shapely.linestrings(d[:, :2]), max(float(w), 0.05) / 2, str(mat), float(base) + float(h)))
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
    geoms = [w_[0] for w_ in walls]
    tree = shapely.STRtree(geoms) if geoms else None
    # the free ends: an end of a wall no other wall passes within 0.6 m of (an opening's edge, not a join mid-run)
    ends = []
    for k, (g, hw, mat, _top) in enumerate(walls):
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
                g, hw, mat, top_ = walls[int(j)]
                if not (masonry(mat) or p.get("film_piers")):
                    continue                    # a rule's pier ends a wall, not a hedge or bank (no film shows it)
                gap = float(shapely.distance(shapely.points(q), g)) - hw - PIER_HALF
                if gap <= join_m and (best is None or gap < best[0]):
                    best = (gap, mat, top_)
        if best is None and etree is not None:
            cand = []
            for j in etree.query(shapely.points(q).buffer(snap_m)):
                e, k = ends[int(j)]
                if not (masonry(walls[k][2]) or p.get("film_piers")):
                    continue
                dd = float(np.linalg.norm(e - q))
                if dd <= snap_m and int(j) not in used:
                    cand.append((dd, int(j), e, walls[k][2], walls[k][3]))
            if cand:
                dd, j, e, mat, top_ = min(cand, key=lambda t: t[0])
                used.add(j)
                q = np.asarray(e, float)
                best = (None, mat, top_)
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
        h = float(p["h"])
        over = v.get("pier_over_wall_m")
        if over not in (None, False) and masonry(best[1]) and not p.get("film_piers"):
            # T-094 (review-v0.40.0, 38,859 L): a rule's pier stands no more than pier_over_wall_m above the masonry wall
            # it ends (a gatepost a course or two proud of the coping; ESTIMATED 0.3 m), never below 0.75 m.
            h = min(h, max(best[2] + float(over) - float(p["z0"]), 0.75))
        rec_ = _snapshot(lay, p["layer"], q) if v.get("final_check", True) else None
        _abox(lay, p["layer"], look, q[0], q[1], z + p["z0"], P, 0.5, 0.5, h, p["heading"])
        top = z + p["z0"] + h
        if p.get("cap") == "v2" and v2_["enabled"] and v2_["pier_caps"].get("enabled", True):
            _sc.pier_cap(lay, p["layer"], look if look == "render_white" else "concrete", q[0], q[1], top, P, 0.5,
                         p["heading"])
        elif p.get("cap"):
            _abox(lay, p["layer"], "concrete", q[0], q[1], top, P, 0.58, 0.58, 0.08, p["heading"])
        if rec_ is not None:
            sc.__dict__.setdefault("_drawn_piers", []).append(_ranges(lay, rec_))
            sc.__dict__.setdefault("_drawn_piers_film", []).append(bool(p.get("film_piers")))
    sc.stats["piers_gates"] = st
    return st


def _snapshot(lay, layer, q):
    """The vertex counts of the meshes a pier at q will be drawn into (its chunk's objects of its layer), so the pier's
    own vertices can be told apart afterwards (prune_lone)."""
    base = lay._base_name(lay.kind_map.get(layer, layer), float(q[0]), float(q[1]))
    return base, {k: len(m.v) for k, m in lay.parts.items() if k[0] == base}


def _ranges(lay, rec):
    """[(mesh key, first vertex, end vertex)] the pier (and its cap) added since _snapshot."""
    base, before = rec
    return [(k, before.get(k, 0), len(m.v)) for k, m in lay.parts.items() if k[0] == base and len(m.v) > before.get(k, 0)]


def _film_piers(sc, hulls, filmed, within=15.0):
    """The indices of drawn piers a film names: held with film_piers, or with a survey `opening` row within `within` m on
    their side whose notes name piers, pillars or gateposts (the test of tools/lone_piers.py)."""
    import csv
    out = {i for i, f_ in enumerate(filmed) if f_ and i < len(hulls)}
    root = getattr(sc, "work", None) or getattr(sc, "root", None)
    if root is None or getattr(sc, "pe", None) is None:
        return out
    path = root / "data/roadside_survey.csv"
    if not path.exists():
        return out
    rows = [(0.5 * (float(r["station_from_m"]) + float(r["station_to_m"])), r["side"])
            for r in csv.DictReader(path.open(encoding="utf-8")) if r["kind"] == "opening" and names_piers(r["notes"])]
    if not rows:
        return out
    from scipy.spatial import cKDTree
    ct = cKDTree(np.c_[sc.pe, sc.pn])
    for i, h_ in enumerate(hulls):
        if h_ is None or i in out:
            continue
        x, y = h_.centroid.x, h_.centroid.y
        _, j = ct.query([x, y])
        side = "L" if (x - sc.pe[j]) * sc.le[j] + (y - sc.pn[j]) * sc.ln[j] > 0 else "R"
        s = float(sc.st[j])
        if any(sd in (side, "B") and abs(m - s) <= within for m, sd in rows):
            out.add(i)
    return out


JOIN_KINDS = ("Walls", "Buildings", "BldBack")
NOT_JOIN = re.compile(r"grass_verge|veg_|shadow|road_side|road_mouth|bank|fence|hedge|rail|wire", re.I)


def prune_lone(sc, lay, out=None):
    """T-094 (scenery.piers_gates.final_check; false = as 0.40.2): after every wall is drawn and cut, a pier that
    resolve() stood is taken out again when no masonry face of the finished walls or buildings comes within join_m of
    it - the same test as tools/lone_piers.py. resolve() judges by the walls as logged (edge_log); a wall cut back later
    (at a lane's mouth, 19,995 L; at a drive, 38,859 L on the 0.40.1 lap) left its pier standing alone. The other pier
    of a pair, a pier cap and any block under 1 m across do not count as a wall. Stats: piers_gates.pruned."""
    drawn = sc.__dict__.pop("_drawn_piers", [])
    filmed = sc.__dict__.pop("_drawn_piers_film", [])
    v = cfg(sc.c)
    if not drawn or v is None or not v.get("final_check", True):
        return 0
    join_m = float(v["join_m"])
    own = {}
    hulls = []
    for rngs in drawn:
        pts = [np.asarray(lay.parts[k].v[a:b], float)[:, :2] for k, a, b in rngs if b > a]
        for k, a, b in rngs:
            own.setdefault(k, []).append((a, b))
        hulls.append(shapely.convex_hull(shapely.multipoints(np.vstack(pts))) if pts else None)
    ok = [i for i, h_ in enumerate(hulls) if h_ is not None]
    if not ok:
        return 0
    reach = shapely.STRtree([hulls[i].buffer(join_m + 3.0) for i in ok])
    from scipy.spatial import cKDTree
    ctree = cKDTree(np.array([[hulls[i].centroid.x, hulls[i].centroid.y] for i in ok]))
    lines, boxes, keys = [], [], []
    for key, m in lay.parts.items():
        kind = key[0].split("_")[0]
        if kind not in JOIN_KINDS or not m.f or NOT_JOIN.search(key[1]):
            continue
        V = np.asarray(m.v, float)
        # only faces with a corner within 15 m of a pier (a wall face is never that long): the lap has millions
        d_, _ = ctree.query(V[:, :2], distance_upper_bound=15.0)
        near = set(np.flatnonzero(np.isfinite(d_)).tolist())
        if not near:
            continue
        mine = own.get(key, [])
        for face in m.f:
            if near.isdisjoint(face):
                continue
            if mine and all(any(a <= i < b for a, b in mine) for i in face):
                continue                         # a pier or cap of ours
            xy = V[list(face), :2]
            lo, hi = xy.min(0), xy.max(0)
            bx = shapely.box(lo[0], lo[1], hi[0], hi[1])
            if not len(reach.query(bx)):
                continue
            lines.append(shapely.linestrings(np.vstack([xy, xy[:1]])))
            keys.append(key)
            boxes.append((lo, hi))
    keep_face = np.ones(len(lines), bool)
    if lines:                                    # blocks under 1 m across (other piers, posts) never join a pier
        lo = np.array([b_[0] for b_ in boxes]) - 0.02
        hi = np.array([b_[1] for b_ in boxes]) + 0.02
        bxs = shapely.box(lo[:, 0], lo[:, 1], hi[:, 0], hi[:, 1])
        a_, b_ = shapely.STRtree(bxs).query(bxs, predicate="intersects")
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        lab = connected_components(coo_matrix((np.ones(len(a_)), (a_, b_)), shape=(len(bxs),) * 2), directed=False)[1]
        for c_ in np.unique(lab):
            idx = np.flatnonzero(lab == c_)
            ext = hi[idx].max(0) - lo[idx].min(0)
            if max(ext[0], ext[1]) <= 1.04:
                keep_face[idx] = False
    kept_ix = np.flatnonzero(keep_face)
    tree = shapely.STRtree([lines[i] for i in kept_ix]) if keep_face.any() else None
    pruned = 0
    log = []      # one row per drawn pier, written to <build>/piers_final_check.csv (what held each pier up)
    spare = _film_piers(sc, hulls, filmed) if v.get("final_check_spares_film", True) else set()
    for i in ok:
        hit = tree.query(hulls[i].buffer(join_m), predicate="intersects") if tree is not None else []
        if len(hit):
            k_ = keys[int(kept_ix[int(hit[0])])]
            log.append((hulls[i].centroid.x, hulls[i].centroid.y, "kept", f"{k_[0]}/{k_[1]}", len(hit)))
            continue
        log.append((hulls[i].centroid.x, hulls[i].centroid.y, "spared (film)" if i in spare else "pruned", "", 0))
        if i in spare:
            # 0.40.4 (the check of the 0.40.3 lap: 22 pruned, the 21 "film piers" of tools/lone_piers.py among them):
            # a pier a film names (held as film_piers, or a survey opening row within 15 m on its side naming piers,
            # pillars or gateposts) may stand at a hedge or alone; it is not a rule's stray. false = pruned, as 0.40.3
            sc.stats.setdefault("piers_gates", {})["spared_film"] = sc.stats.get("piers_gates", {}).get("spared_film", 0) + 1
            continue
        pruned += 1
        for k, a, b in drawn[i]:
            m = lay.parts[k]
            new_idx, keep = {}, []
            for fi, face in enumerate(m.f):
                if all(a <= j < b for j in face):
                    continue
                new_idx[fi] = len(keep)
                keep.append(face)
            m.near_f = [new_idx[fi] for fi in m.near_f if fi in new_idx]
            m.f = keep
            m.tris = sum(len(f_) - 2 for f_ in keep)
    sc.stats.setdefault("piers_gates", {})["pruned"] = pruned
    if out is not None and getattr(sc, "pe", None) is not None:
        import csv
        ct = cKDTree(np.c_[sc.pe, sc.pn])
        with open(pathlib.Path(out) / "piers_final_check.csv", "w", newline="", encoding="utf-8") as fh:
            w_ = csv.writer(fh)
            w_.writerow(["station_m", "side", "east", "north", "verdict", "held_by", "faces_in_reach"])
            for x, y, verdict, by, n_ in log:
                _, j = ct.query([x, y])
                side = "L" if (x - sc.pe[j]) * sc.le[j] + (y - sc.pn[j]) * sc.ln[j] > 0 else "R"
                w_.writerow([f"{float(sc.st[j]):.0f}", side, f"{x:.2f}", f"{y:.2f}", verdict, by, n_])
    return pruned
