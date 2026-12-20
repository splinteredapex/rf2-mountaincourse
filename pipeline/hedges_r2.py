"""Hedges round 2 (T-058, 18 Dec 2026): growth that belongs to the hedge and bank, taller overgrown hedges, garden
shrubs and green lowland verges. Config: scenery.hedges_r2 (config/course.yaml); each part has its own switch and
`enabled: false` on the block or a part draws that part as 0.38 (round 1, T-014) did. docs/hedges.md "Round 2 (T-058)".

Parts:
    grouped_growth  the shrub clumps on banks and hedges (scenery._wall: bank face growth, bank top, hedge foot, the
                    bushes on a ragged hedge's top, the Manx bank's gaps) as groups of two to four clumps of one plant
                    a little over a metre across, sunk into the bank and shaded from the foot (vertex colour), with
                    longer gaps between groups: as many or fewer clumps a metre than before, never more
    near_groups     the near-field plants (pipeline/hedgerow.py, NearTufts) the same way: face sprigs and bank plants
                    in groups of one kind, darker, blossom only on the upper face; on an uncut hedge's top, groups of
                    leafy sprigs at the crowns that break the top line
    tall_hedges     a survey hedge or hedge bank of class high whose note says tall, overgrown, dense, with trees or a
                    tunnel (and names no gorse, scrub or height) drawn at height_m, not the class's 2.3-2.4 m
    lowland_verge   below the moor line, the ground within within_m of the road edge that the land cover calls scrub is
                    drawn (and drives) as the mown grass verge, as the Mountain's verge already was
    garden_shrubs   behind front-garden walls with a house behind them: clipped shrubs (small domes in the hedge
                    material, no cut-out) and loose flowering shrubs (shrub cards), from the survey's rows

SEEN: what the films show at the places in docs/hedges.md. ESTIMATED: every rate, size and shade here.
"""
import math
import re

import numpy as np

DEFAULTS = {
    "enabled": True,
    "grouped_growth": {"enabled": True, "group": [2, 4], "spread_m": 0.7, "keep": 0.8, "size": 0.8, "shade": 0.95,
                       "foot": 0.62, "sink_m": 0.12, "top_bush_parts": 3, "top_bush_size": 0.55},
    "near_groups": {"enabled": True, "group": [2, 4], "spread_m": 0.5, "keep": 0.7, "size": 1.1, "shade": 0.95,
                    "foot": 0.55, "blossom_from": 0.6, "crown_above_m": 0.65, "crown_share": 0.5},
    "tall_hedges": {"enabled": True, "height_m": 3.0, "values": ["hedge", "hedge_bank"],
                    "words": r"\btall|overgrown|\btrees?\b|tunnel|\bdense|\bthick",
                    "not_words": r"gorse|scrub|bracken|heather|whin|clipped|trimmed|privet|neat|low\b"},
    "lowland_verge": {"enabled": True, "within_m": 4.9},
    "garden_shrubs": {"enabled": True, "per_m": 0.3, "clipped_share": 0.65, "depth_m": [0.45, 2.6],
                      "dome_h_m": [0.6, 1.3], "dome_r_m": [0.35, 0.8], "loose_h_m": [0.9, 1.7], "loose_r_m": [0.5, 0.9],
                      "values": ["garden_wall_low", "stone_wall", "rendered_wall", "brick_wall", "fence_timber",
                                 "railings"],
                      "max_wall_h_m": 1.6, "house_within_m": 20.0, "loose_looks": {"fuchsia": 0.5, "hawthorn": 0.3, "bramble": 0.2},
                      "no_cards_m": [[1900, 2700], [12500, 14200], [32600, 33100], [59500, 60150]]},
}


def settings(c):
    """scenery.hedges_r2 over DEFAULTS, or None when the block is off."""
    v = (c or {}).get("hedges_r2")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    v = v if isinstance(v, dict) else {}
    out = dict(DEFAULTS)
    for k, d in DEFAULTS.items():
        if isinstance(d, dict):
            p = v.get(k, d)
            out[k] = {**d, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
        else:
            out[k] = v.get(k, d)
    return out


def part(c, name):
    """One part's settings, or None when it (or the block) is off."""
    s = settings(c)
    if s is None:
        return None
    p = s.get(name)
    return p if isinstance(p, dict) and p.get("enabled", False) else None


def group_n(rng, g):
    """How many plants in this group (uniform in group [lo, hi])."""
    lo, hi = (int(v) for v in g.get("group", [2, 4]))
    return int(rng.integers(lo, hi + 1))


def group_mean(g):
    lo, hi = (float(v) for v in g.get("group", [2, 4]))
    return (lo + hi) / 2.0


# ----------------------------------------------------------------------------- tall hedges
def tall_height(tg, value, hclass, note, form, stated):
    """The height a tall, overgrown survey hedge is drawn at (tall_hedges), or None to keep the class height.
    tg: the part's settings; form: the Manx form (a gorse form keeps its own); stated: the note or a frame gives one."""
    if tg is None or stated or hclass != "high" or value not in tg.get("values", ["hedge", "hedge_bank"]):
        return None
    if form in ("gorse", "tall_gorse"):
        return None
    note = strip_placed(note or "")
    if not re.search(tg["words"], note, re.I) or re.search(tg["not_words"], note, re.I):
        return None
    return float(tg["height_m"])


_NOTES: dict = {}


def cell_notes(path):
    """(side, 10 m cell) -> the notes of every film's edge rows there, joined (cached per file). For a best row with
    no note (5,128-5,168 R: the 2023 row says nothing; the 2022 car film 'trees and hedge')."""
    import csv
    from pathlib import Path
    key = str(path)
    if key not in _NOTES:
        out = {}
        p = Path(path)
        if p.exists():
            for r in csv.DictReader(p.open(encoding="utf-8")):
                if r["kind"] != "edge" or not (r.get("notes") or "").strip():
                    continue
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                    for c10 in range(max(0, int(a // 10)), int(np.ceil(b / 10)) + (1 if a == b else 0)):
                        out.setdefault((side, c10), []).append(r["notes"])
        _NOTES[key] = {k: "; ".join(v) for k, v in out.items()}
    return _NOTES[key]


PLACED = re.compile(r"[^,;.]*\b(behind|beyond|in the field|in fields|further back|in the distance|across the field)\b[^,;.]*",
                    re.I)


def strip_placed(note):
    """The note without what it places behind or beyond the edge ("hedge with trees behind": the trees are not the
    hedge's)."""
    return PLACED.sub("", note or "")


# ----------------------------------------------------------------------------- clumps that belong to the mass
def _tints(gc, base=None):
    """(foot, top) corner tints: the group's shade, darker at the foot (vertex colour)."""
    b = np.asarray(base if base is not None else (1.0, 1.0, 1.0), float) * float(gc.get("shade", 0.86))
    top = tuple(float(v) for v in np.clip(b, 0.0, 1.0))
    foot = tuple(float(v) for v in np.clip(b * float(gc.get("foot", 0.5)), 0.0, 1.0))
    return foot, top


def bank_group_clump(mesh, P, rng, look, x, y, z, h, r, out, slope, gc, jit=0.06):
    """bank_clump (pipeline/trees.py) as a member of a group: the same two cards, sunk sink_m into the face, leaning
    out less (the plants of a group lie on the bank as one mass), shaded from the foot. trees.py is not changed."""
    import trees
    look = look if look in trees.SHRUBS else "grass"
    h, r = trees._grass_cap(look, h, r)
    sink = float(gc.get("sink_m", 0.12))
    t_f, t_t = _tints(gc, rng.uniform(1.0 - jit, 1.0 + jit, 3))
    tint = [t_f, t_f, t_t, t_t]
    out3 = np.array([out[0], out[1], 0.0])
    along = np.array([-out[1], out[0], 0.0])
    up = np.array([0.0, 0.0, 1.0])
    a = rng.uniform(-0.35, 0.35)
    ca, sa = math.cos(a), math.sin(a)
    al2, out2 = along * ca + out3 * sa, out3 * ca - along * sa
    lean = up + out3 * rng.uniform(0.04, 0.16)
    lean /= np.linalg.norm(lean)
    rect = trees.cell_rect(trees.SHRUB_CELL[(look, int(rng.integers(0, 2)))])
    trees._card(mesh, P, (x, y, z - sink), al2, lean, 2 * r * rng.uniform(0.85, 1.1), h * 1.1 + sink, rect,
                mass=(x, y, z), tint=tint)
    down = out2 * math.cos(slope) - up * math.sin(slope)
    rect = trees.cell_rect(trees.SHRUB_CELL[(look, int(rng.integers(0, 2)))])
    c = np.array([x, y, z]) + along * rng.uniform(-0.3, 0.3) * r
    trees._card(mesh, P, c - up * sink, down, up, 2 * r * rng.uniform(0.8, 1.0), h * 1.15 + sink, rect,
                mass=(x, y, z), tint=tint)


def group_cards(mesh, P, rng, look, x, y, z, h, r, gc, cards=None, jit=0.06):
    """shrub_cards (pipeline/trees.py) as a member of a group: fanned cards sunk sink_m, shaded from the foot."""
    import trees
    look = look if look in trees.SHRUBS else "gorse"
    h, r = trees._grass_cap(look, h, r)
    sink = float(gc.get("sink_m", 0.12))
    t_f, t_t = _tints(gc, rng.uniform(1.0 - jit, 1.0 + jit, 3))
    tint = [t_f, t_f, t_t, t_t]
    a0 = rng.uniform(0, np.pi)
    k = cards or (3 if r > 0.6 else 2)
    for j in range(k):
        a = a0 + j * np.pi / k + rng.uniform(-0.15, 0.15)
        right = np.array([math.cos(a), math.sin(a), 0.0])
        nrm = np.array([-right[1], right[0], 0.0])
        side = 1.0 if j % 2 == 0 else -1.0
        off = nrm * side * r * rng.uniform(0.1, 0.25)
        up = np.array([0.0, 0.0, 1.0]) + nrm * side * rng.uniform(0.08, 0.22)
        up /= np.linalg.norm(up)
        rect = trees.cell_rect(trees.SHRUB_CELL[(look, int(rng.integers(0, 2)))])
        trees._card(mesh, P, (x + off[0], y + off[1], z - sink), right, up, 2 * r * rng.uniform(0.8, 1.05),
                    h * 1.15 + sink, rect, mass=(x, y, z - sink), up_weight=1.3, tint=tint)


# ----------------------------------------------------------------------------- garden shrubs
def _dome(mesh, P, x, y, z, h, r, rng, tint, n=6):
    """A clipped garden shrub: a low dome of n sides in two rings (hedge material, opaque): 3 n triangles + n quads.
    T-102 (scenery.corner_planting_t102): drawn by corner_planting.clipped_shrub instead (rounded, lit smooth)."""
    import corner_planting
    if corner_planting.ON[0]:
        return corner_planting.clipped_shrub(mesh, P, x, y, z, h, r, rng, tint, n_old=n)
    a0 = rng.uniform(0, 2 * np.pi)
    sx, sy = r * rng.uniform(0.85, 1.25), r * rng.uniform(0.85, 1.25)
    ang = a0 + np.arange(n) * 2 * np.pi / n
    foot = [np.array([x + math.cos(t) * sx * 0.85, y + math.sin(t) * sy * 0.85, z - 0.08]) for t in ang]
    mid = [np.array([x + math.cos(t) * sx * rng.uniform(0.95, 1.08), y + math.sin(t) * sy * rng.uniform(0.95, 1.08),
                     z + h * rng.uniform(0.42, 0.55)]) for t in ang]
    apex = np.array([x, y, z + h])
    t_f = tuple(float(v) * 0.62 for v in tint)
    t_m = tuple(float(v) for v in tint)
    t_a = tuple(float(min(1.0, v * 1.08)) for v in tint)
    for k in range(n):
        j = (k + 1) % n
        out = (mid[k] + mid[j]) / 2 - np.array([x, y, z + h * 0.5])
        u0, u1 = k * 0.5, (k + 1) * 0.5
        mesh.face([P(*foot[k]), P(*foot[j]), P(*mid[j]), P(*mid[k])], out,
                  [(u0, 0.2), (u1, 0.2), (u1, 0.2 + h * 0.5), (u0, 0.2 + h * 0.5)], tint=[t_f, t_f, t_m, t_m])
        mesh.face([P(*mid[k]), P(*mid[j]), P(*apex)], out + np.array([0.0, 0.0, r]),
                  [(u0, 0.2 + h * 0.5), (u1, 0.2 + h * 0.5), ((u0 + u1) / 2, 0.2 + h * 0.5 + r)], tint=[t_m, t_m, t_a])


def garden_shrubs(sc, lay, surface, P):
    """Shrubs in the front gardens behind low walls (garden_shrubs). Along every wall drawn (edge_log: stone, rendered,
    house and white walls up to max_wall_h_m) whose film survey row is one of `values` and with a mapped house within
    house_within_m of the shrub, a shrub every 1/per_m metres on average, depth_m behind the wall's back face: clipped
    domes (clipped_share; the hedge material, opaque) or loose flowering shrubs (shrub cards; none in no_cards_m, the
    worst views for fill). Not in a house, on tarmac or a side road. Returns stats."""
    gs = part(sc.c, "garden_shrubs")
    if gs is None:
        return {}
    import hedgerow
    import shapely
    from shapely.ops import unary_union
    from styles import rng_for
    from pathlib import Path
    cells = hedgerow.survey_cells(Path(getattr(sc, "work", sc.root)) / "data/roadside_survey.csv")
    if not cells or not sc.buildings:
        return {}
    houses = unary_union([g for _, g in sc.buildings])
    house_pad = houses.buffer(0.6)
    values = set(gs["values"])
    no_cards = [(float(a), float(b)) for a, b in gs.get("no_cards_m") or []]
    s_map = sc.s_map if getattr(sc, "s_map", None) is not None else sc.st
    st = {"walls": 0, "wall_m": 0.0, "domes": 0, "loose": 0, "skipped_house": 0}
    for li, (d, h, w, mat, kind, base) in enumerate(list(sc.__dict__.get("edge_log", []))):
        mat = str(mat)
        if not mat.startswith(("stone_wall", "wall_white", "wall_house", "wall_brick", "fence_timber", "railings")):
            continue
        if float(h) > float(gs["max_wall_h_m"]) or len(d) < 2:
            continue
        d = np.asarray(d, float)[:, :2]
        s0 = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        if s0[-1] < 2.0:
            continue
        rng = rng_for(("garden_shrubs", round(float(d[0, 0]), 1), round(float(d[0, 1]), 1)))
        n = int(rng.poisson(s0[-1] * float(gs["per_m"])))
        if n <= 0:
            continue
        at = np.sort(rng.uniform(0.3, max(s0[-1] - 0.3, 0.31), n))
        x = np.interp(at, s0, d[:, 0])
        y = np.interp(at, s0, d[:, 1])
        tg = np.c_[np.interp(at, s0, np.gradient(d[:, 0])), np.interp(at, s0, np.gradient(d[:, 1]))]
        tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9)
        i_, o_, _ = surface.station_offset(x, y)
        side = np.where(o_ > 0, "L", "R")
        away = np.sign(o_)[:, None] * np.c_[sc.le[i_], sc.ln[i_]]
        nr = np.c_[-tg[:, 1], tg[:, 0]]
        nr = nr * np.sign((nr * away).sum(1) + 1e-9)[:, None]           # the wall's normal away from the road
        ok = np.array([(cells.get((side[k], int(sc.st[i_[k]] // 10))) or ("",))[0] in values for k in range(n)])
        if not ok.any():
            continue
        st["walls"] += 1
        st["wall_m"] += float(s0[-1])
        mesh_d = mesh_c = None
        for k in np.flatnonzero(ok):
            dep = float(rng.uniform(*gs["depth_m"]))
            px, py = x[k] + nr[k, 0] * (float(w) / 2 + dep), y[k] + nr[k, 1] * (float(w) / 2 + dep)
            if shapely.distance(houses, shapely.Point(px, py)) > float(gs["house_within_m"]):
                continue                                   # no house near: a field or yard, not a front garden
            if shapely.contains_xy(house_pad, px, py):
                st["skipped_house"] += 1
                continue
            if sc.on_tarmac(surface, np.array([px]), np.array([py]), margin=0.3)[0] or sc.on_side_road(np.array([px]), np.array([py]), 1.0)[0]:
                continue
            z = float(surface(np.array([px]), np.array([py]))[0])
            sm = float(s_map[min(int(i_[k]), len(s_map) - 1)])
            cards_ok = not any(a_ <= sm <= b_ for a_, b_ in no_cards)
            if rng.random() < float(gs["clipped_share"]) or not cards_ok:
                if mesh_d is None:
                    mesh_d = lay.mesh("Shrubs", "hedge", x[k], y[k])
                hh = float(rng.uniform(*gs["dome_h_m"]))
                rr_ = float(rng.uniform(*gs["dome_r_m"]))
                tv = float(rng.uniform(0.62, 0.86))
                tint = (tv * 0.92, tv * float(rng.uniform(0.95, 1.02)), tv * 0.82)
                _dome(mesh_d, P, px, py, z, hh, rr_, rng, tint)
                st["domes"] += 1
            else:
                if mesh_c is None:
                    mesh_c = lay.mesh("Shrubs", "veg_shrubs", x[k], y[k])
                looks = list(gs["loose_looks"])
                p_ = np.array([float(gs["loose_looks"][l_]) for l_ in looks])
                look = str(rng.choice(looks, p=p_ / p_.sum()))
                gc = {"shade": 0.9, "foot": 0.55, "sink_m": 0.1}
                group_cards(mesh_c, P, rng, look, px, py, z, float(rng.uniform(*gs["loose_h_m"])),
                            float(rng.uniform(*gs["loose_r_m"])), gc, cards=3)
                st["loose"] += 1
    st["wall_m"] = round(st["wall_m"], 1)
    sc.stats["garden_shrubs"] = st
    return st
