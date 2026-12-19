"""T-011: the ground strip between the road edge and the wall or hedge, from the films.

`data/ground_strip_survey.csv` (docs/pavements.md) says, per side and run of lap stations, what lies between the
carriageway and the first boundary: a pavement (footway) of a given width, a grass verge, nothing (the boundary at the
tarmac), a hard shoulder or a forecourt. SEEN rows come from a film at a film time; the map rule
(Scenery.pavements) fills only where no row says anything (ESTIMATED).

`film_strip(cfg, root, st)` turns the rows into two arrays per corridor row and side (0 left, 1 right):

- code: 0 no film row (the map rule decides), 1 the film shows a pavement, 2 the film shows no pavement
- width: the pavement's width in metres where code is 1 (widened to the wall or hedge at its back, see below)

Switch: `scenery.pavements_film.enabled` (config/course.yaml). Off returns None: the map rule alone, as 0.40.4.

Part 3 (T-011 with T-107 item 1, 19 Dec 2026): `pavements_film.witnesses` folds in two more witnesses per corridor row and
side, the April 2025 360-degree lap (`data/ground_strip_lap360_2025.csv`, a film) and the course's own OpenStreetMap
`sidewalk` tags (`data/map_sidewalk_tags.csv`, the map), by `combine()` (the rule is in docs/pavements.md, "Part 3").
`contested_strip` and `narrow_strips` are its sub-switches. With either on, `film_strip` returns two more arrays, `why`
(WHY_* per row and side, for the build's report) and today's code (the road's built-up test keeps it).
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

NOT_PAVEMENT = ("verge", "none", "hard_shoulder", "forecourt")
BOUNDARY = ("wall", "hedge", "building", "fence", "bank")
CONF_RANK = {"low": 0, "med": 1, "high": 2}


def strip_cfg(cfg) -> dict:
    return ((cfg.get("scenery") or {}).get("pavements_film") or {})


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return list(csv.DictReader(path.open(encoding="utf-8")))


def film_strip(cfg, root: Path, st, edge_cells=None):
    """(code, width, behind_edge) per row and side, or None with the switch off. `st` are lap stations (as the survey).
    `edge_cells`: (side, 10 m cell) -> (value, setback class, notes) of the roadside survey (scenery.film_edge_cells),
    for widening a pavement to the wall or hedge standing at its back."""
    gc = strip_cfg(cfg)
    if not gc.get("enabled", False):
        return None
    st = np.asarray(st, float)
    n = len(st)
    code = np.zeros((n, 2), np.int8)
    width = np.zeros((n, 2))
    rows = read_rows(root / gc.get("file", "data/ground_strip_survey.csv"))
    min_w = float(gc.get("min_width_m", 0.8))
    max_w = float(gc.get("max_width_m", 4.0))
    min_conf = CONF_RANK.get(str(gc.get("min_confidence", "low")), 0)
    # a film row that says "no pavement" takes a map pavement away only at this confidence or better (coordinator,
    # 19 Dec: the first survey is one film read from sheets, the right side across the road; 31,005-31,178 R says verge
    # where the film has the school's kerbed footway). Below it the map rule decides, as where no row speaks.
    rm_conf = CONF_RANK.get(str(gc.get("remove_min_confidence", "low")), 0)
    # forecourt_paving (part 2): a forecourt row (an open paved apron in front of a shop, pub or house) is drawn as a
    # paved strip at the film's width, as a footway, not as grass (Parliament Square 38,190-38,240 L, Sulby, Kirk Michael).
    # false = a forecourt has no pavement, as the first slice.
    fore = bool(gc.get("forecourt_paving", False))
    # forecourt_min_confidence (coordinator, 19 Dec, after lap 0.40.6): a forecourt row is paved only at this confidence
    # or better. A med or low forecourt row is one frame's reading spread over a 20-90 m survey cell, and most are a
    # drive or side-road mouth some 10 m long (260-300 R, 5,750-5,806 L, 20,110-20,160 L; 2023 onboard 19.0, 137.2,
    # 417.5 s, SEEN): paving the whole cell moved 31 station-sides of wall and hedge back to 4.1 m, where the film has
    # them at the pavement's back. low = every forecourt row, as part 2 handed it over.
    fore_conf = CONF_RANK.get(str(gc.get("forecourt_min_confidence", "low")), 0)
    widen = float(gc.get("widen_to_edge_max_m", 1.0))
    gap = float(gc.get("edge_gap_m", 0.15))           # the walls stand pavement + 0.15 m out (walls_behind_pavement)
    setb = None
    if edge_cells is not None and widen > 0:
        from scenery import setback_m, SURVEY_EDGE
        setb = (setback_m, SURVEY_EDGE)
    # part 3: the survey's own vote per row (VOTE_*), its confidence and width, for combine(); today's code is unchanged
    s_vote = np.full((n, 2), SILENT, np.int8)
    s_conf = np.zeros((n, 2), np.int8)
    s_narrow = np.zeros((n, 2))                       # width of a kerbed hard strip under min_width_m (narrow_strips)
    for r in rows:
        strip = (r.get("strip") or "").strip()
        _vote_row(r, st, s_vote, s_conf, s_narrow, min_w, fore, fore_conf)
        if fore and strip == "forecourt" and float(r.get("width_m") or 0.0) >= min_w \
                and CONF_RANK.get((r.get("confidence") or "").strip(), 0) >= fore_conf:
            strip = "pavement"
        if strip not in NOT_PAVEMENT and strip != "pavement":
            continue                                   # unclear: the map rule decides
        if CONF_RANK.get((r.get("confidence") or "").strip(), 0) < min_conf:
            continue
        a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        sel = (st >= a) & (st < b)
        if not sel.any():
            continue
        col = 0 if r["side"] == "L" else 1
        sure = CONF_RANK.get((r.get("confidence") or "").strip(), 0) >= rm_conf
        if strip != "pavement":
            if sure:
                code[sel, col] = 2
            continue
        w = float(r.get("width_m") or 0.0)
        if w < min_w:
            if sure:
                code[sel, col] = 2                     # a kerbed edge strip under min_width_m: not a footway, drawn as verge
            continue
        w = min(w, max_w)
        idx = np.flatnonzero(sel)
        wr = np.full(len(idx), w)
        if setb is not None and (r.get("behind") or "").strip() in BOUNDARY:
            # the film shows the wall or hedge at the pavement's back: the pavement runs up to it (no green strip), up to
            # widen_to_edge_max_m wider than the width read off the film; the wall itself keeps its place
            setback_m_, survey_edge = setb
            for j, i in enumerate(idx):
                cell = edge_cells.get((r["side"], int(st[i] // 10)))
                if not cell or survey_edge.get(cell[0]) is None:
                    continue
                to_wall = setback_m_(cell[1], 1.0) - gap
                if w < to_wall <= w + widen:
                    wr[j] = min(to_wall, max_w)
        code[idx, col] = 1
        width[idx, col] = wr
    wc = gc.get("witnesses") or {}
    nc = gc.get("narrow_strips") or {}
    if not wc.get("enabled", False) and not nc.get("enabled", False):
        return code, width
    # ---- part 3: more witnesses (360 lap, map tags) and kerbed strips under min_width_m
    p_vote = np.full((n, 2), SILENT, np.int8)
    p_conf = np.zeros((n, 2), np.int8)
    p_narrow = np.zeros((n, 2))
    p_width = np.zeros((n, 2))
    p_behind = np.full((n, 2), "", object)
    m_vote = np.full((n, 2), SILENT, np.int8)
    if wc.get("enabled", False):
        for r in read_rows(root / wc.get("lap360_file", "data/ground_strip_lap360_2025.csv")):
            # a 360 lap forecourt row is silent: one frame's apron is not a footway's presence or absence (lap 0.40.6 lesson)
            sel = _vote_row(r, st, p_vote, p_conf, p_narrow, min_w, False, 9, forecourt_silent=True)
            if sel is not None and (r.get("strip") or "").strip() == "pavement":
                col = 0 if r["side"] == "L" else 1
                p_width[sel, col] = min(float(r.get("width_m") or 0.0), max_w)
                p_behind[sel, col] = (r.get("behind") or "").strip()
        for r in read_rows(root / wc.get("map_tags_file", "data/map_sidewalk_tags.csv")):
            t = (r.get("tag") or "").strip()
            v = FOOTWAY if t in ("yes", "separate") else NONE if t == "no" else SILENT
            if v == SILENT:
                continue
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            m_vote[(st >= a) & (st < b), 0 if r["side"] == "L" else 1] = v
    to_edge = None
    if edge_cells is not None:
        from scenery import setback_m, SURVEY_EDGE
        to_edge = np.full((n, 2), np.inf)
        for col, sd in ((0, "L"), (1, "R")):
            for i in range(n):
                cell = edge_cells.get((sd, int(st[i] // 10)))
                if cell and SURVEY_EDGE.get(cell[0]) is not None:
                    to_edge[i, col] = setback_m(cell[1], 1.0) - gap
    return combine(st, code, width, s_vote, s_conf, s_narrow, p_vote, p_conf, p_width, p_behind, p_narrow, m_vote,
                   to_edge, gc)


SILENT, NONE, FOOTWAY, NARROW = -1, 0, 1, 2          # votes: says nothing, no footway, a footway, a kerbed strip < min_w
HARD = ("tarmac", "flags", "mixed")
WHY_TODAY, WHY_AGREE, WHY_ADDED, WHY_REMOVED, WHY_OVERRIDE, WHY_CONTESTED, WHY_NARROW, WHY_UNFIT = range(8)
WHY_NAMES = {WHY_TODAY: "today", WHY_AGREE: "agree", WHY_ADDED: "added", WHY_REMOVED: "removed",
             WHY_OVERRIDE: "two_film_overridden", WHY_CONTESTED: "contested_strip", WHY_NARROW: "narrow_strip",
             WHY_UNFIT: "no_room_before_edge"}


def _vote_row(r, st, vote, conf, narrow, min_w, fore, fore_conf, forecourt_silent=False):
    """Write one ground-strip row's vote over the rows it covers; returns the selection (or None)."""
    strip = (r.get("strip") or "").strip()
    c = CONF_RANK.get((r.get("confidence") or "").strip(), 0)
    w = float(r.get("width_m") or 0.0)
    if strip == "pavement":
        if w >= min_w:
            v = FOOTWAY
        elif (r.get("kerb") or "").strip() == "raised" and (r.get("surface") or "").strip() in HARD:
            v = NARROW
        else:
            v = NONE
    elif strip == "forecourt":
        if forecourt_silent:
            return None
        if fore and w >= min_w and c >= fore_conf:
            v = FOOTWAY
        else:
            return None                                 # a forecourt below its confidence: the survey says nothing
    elif strip in NOT_PAVEMENT:
        v = NONE
    else:
        return None                                     # unclear
    a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
    sel = (np.asarray(st) >= a) & (np.asarray(st) < b)
    if not sel.any():
        return None
    col = 0 if r["side"] == "L" else 1
    vote[sel, col] = v
    conf[sel, col] = c
    if v == NARROW:
        narrow[sel, col] = w
    return sel


def end_window(st, vote, margin):
    """True on rows within `margin` metres of a change in a film's vote (footway against anything else): there the
    film's run end is known only to its alignment (the 360 lap: +-10-20 m between anchors), so it does not vote."""
    st = np.asarray(st, float)
    out = np.zeros(vote.shape, bool)
    if margin <= 0:
        return out
    for col in range(vote.shape[1]):
        f = vote[:, col] == FOOTWAY
        ch = np.flatnonzero(f[1:] != f[:-1])
        for k in ch:
            s0 = 0.5 * (st[k] + st[k + 1])
            out[(st >= s0 - margin) & (st <= s0 + margin), col] = True
    return out


def combine(st, code, width, s_vote, s_conf, s_narrow, p_vote, p_conf, p_width, p_behind, p_narrow, m_vote, to_edge, gc):
    """Part 3: the witnesses' verdict per row and side (docs/pavements.md "Part 3"). Returns (code, width, why, today's code).

    S = the survey (two films merged; `high` = both agree), P = the 360 lap, M = the map's sidewalk tag.
    1. S `high`: stands, unless P and M both contradict it (P outside its end window).
    2. Otherwise a verdict needs two agreeing sources, at least one a film (S or P). Inside P's end window P does not
       vote on its own; it agrees with M where M speaks (the map's way end or the survey sets the run end, not P).
    3. Anything else (one source, or a split): today's code, as lap 0.40.8.
    The fourth array is today's code (lap 0.40.8), for the road's own built-up test (wear layer, road age), which stays as
    it was: the witnesses change the ground strip, not the road.
    Width of a new footway: the survey's where it reads one, else the 360 lap's (widened to the wall at its back as
    the survey's rows are), clamped to min_width_m..max_width_m. A footway today's build does not draw never pushes a
    surveyed wall, hedge or bank: it is narrowed to stand in front (not drawn under 0.7 m: WHY_UNFIT).
    """
    wc = gc.get("witnesses") or {}
    cc = gc.get("contested_strip") or {}
    nc = gc.get("narrow_strips") or {}
    min_w = float(gc.get("min_width_m", 0.8))
    max_w = float(gc.get("max_width_m", 4.0))
    widen = float(gc.get("widen_to_edge_max_m", 1.0))
    draw_min = float(wc.get("draw_min_m", 0.7))
    code0, width0 = code, width
    code, width = code.copy(), width.copy()
    why = np.zeros(code.shape, np.int8)
    if wc.get("enabled", False):
        hi = CONF_RANK["high"]
        win = end_window(st, p_vote, float(wc.get("end_margin_m", 20.0)))
        p_eff = np.where(win, SILENT, p_vote)
        p_wild = win & (p_vote != SILENT)               # P near its own run end: agrees with M where M speaks
        p_eff = np.where(p_wild & (m_vote != SILENT), m_vote, p_eff)
        # narrow strips count as "no footway" for the footway question
        sv = np.where(s_vote == NARROW, NONE, s_vote)
        pv = np.where(p_eff == NARROW, NONE, p_eff)
        mv = m_vote
        verdict = np.full(code.shape, SILENT, np.int8)
        for v in (FOOTWAY, NONE):
            film_n = (sv == v).astype(int) + (pv == v)
            n_ = film_n + (mv == v)
            verdict[(n_ >= 2) & (film_n >= 1)] = v
        s_high = (s_conf >= hi) & (sv != SILENT)
        # P outside its end window and at least override_min_confidence (med: a low 360 row is a guess through a mouth
        # or shade), for overriding a two-film row
        p_firm = ~win & (p_vote != SILENT) & (p_conf >= CONF_RANK.get(str(wc.get("override_min_confidence", "med")), 1))
        pv_firm = np.where(p_vote == NARROW, NONE, p_vote)
        over = s_high & p_firm & (pv_firm != sv) & (mv != SILENT) & (mv == pv_firm)
        verdict = np.where(s_high & ~over, SILENT, verdict)   # a two-film row stands: today's code
        # footways the build already draws keep the survey's width; new ones take the 360 lap's
        new_f = (verdict == FOOTWAY) & (code0 != 1)
        w_new = np.where(sv == FOOTWAY, width0, 0.0)
        pw = p_width.copy()
        if p_wild.any():                                 # inside the end window: the nearest 360 footway's width
            for col in range(2):
                fi = np.flatnonzero(p_vote[:, col] == FOOTWAY)
                if len(fi):
                    j = fi[np.clip(np.searchsorted(fi, np.arange(len(st))), 0, len(fi) - 1)]
                    j2 = fi[np.clip(np.searchsorted(fi, np.arange(len(st))) - 1, 0, len(fi) - 1)]
                    near = np.where(np.abs(st[j] - st) <= np.abs(st[j2] - st), j, j2)
                    pw[:, col] = np.where(pw[:, col] > 0, pw[:, col], p_width[near, col])
        w_new = np.where(w_new > 0, w_new, pw)
        w_new = np.where(w_new > 0, w_new, float(gc.get("default_width_m", 1.2)))
        read_w = w_new.copy()
        w_new = np.clip(w_new, min_w, max_w)
        if to_edge is not None:
            # widened to the wall or hedge the 360 lap has at its back, as the survey's rows (at most widen_to_edge_max_m)
            bnd = np.isin(p_behind, BOUNDARY) & (sv != FOOTWAY)
            wid = bnd & (to_edge > w_new) & (to_edge <= w_new + widen)
            w_new = np.where(wid, np.minimum(to_edge, max_w), w_new)
            if wc.get("fit_new_to_edge", True):
                w_new = np.where(new_f, np.minimum(w_new, to_edge), w_new)
        unfit = new_f & (w_new < draw_min)
        contested = new_f & ~unfit & (read_w <= float(cc.get("max_width_m", 1.3)))
        if not cc.get("enabled", False):
            new_f &= ~contested
        new_f &= ~unfit
        keep_f = (verdict == FOOTWAY) & (code0 == 1)
        gone = (verdict == NONE) & (code0 != 2)
        code = np.where(new_f, 1, code)
        width = np.where(new_f, w_new, width)
        code = np.where(gone, 2, code)
        width = np.where(gone, 0.0, width)
        why[(verdict != SILENT) & ~new_f & ~gone] = WHY_AGREE
        why[keep_f] = WHY_AGREE
        why[new_f] = WHY_ADDED
        why[new_f & contested] = WHY_CONTESTED
        why[gone] = WHY_REMOVED
        why[unfit] = WHY_UNFIT
        why[over & (new_f | gone)] = WHY_OVERRIDE
    if nc.get("enabled", False):
        # a kerbed hard strip narrower than min_width_m (a film reads it, no film reads verge or a wall at the tarmac
        # there): a kerb and a hard strip at its width (at least draw_min_m, the corridor's narrowest), not grass
        lo = float(nc.get("min_width_m", 0.5))
        dmin = float(nc.get("draw_min_m", 0.6))
        pn = p_vote if wc.get("enabled", False) else np.full(code.shape, SILENT, np.int8)
        film_k = ((s_vote == NARROW) & (s_narrow >= lo)) | ((pn == NARROW) & (p_narrow >= lo))
        film_no = (s_vote == NONE) | (pn == NONE)
        nar = film_k & ~film_no & (code != 1)
        w_k = np.maximum(np.maximum(np.where(s_vote == NARROW, s_narrow, 0), np.where(pn == NARROW, p_narrow, 0)), dmin)
        if to_edge is not None:
            w_k = np.minimum(w_k, to_edge)
        nar &= w_k >= dmin - 1e-9
        code = np.where(nar, 1, code)
        width = np.where(nar, w_k, width)
        why[nar] = WHY_NARROW
    return code, width, why, code0


def pavement_columns(side_l, side_r, side, fs, pw, min_gap=0.2):
    """Move the corridor column at the pavement's outer edge (corridor.offsets_m entry == pavement_width_m) to the film's
    width on the rows where the film shows a pavement, so the raised, paved strip ends where the film's does. No new row or
    triangle. Returns the new (side_l, side_r)."""
    side = np.asarray(side, float)
    k = int(np.argmin(np.abs(side - pw)))
    if abs(side[k] - pw) > 1e-6 or k <= 0 or k >= len(side) - 1:
        return side_l, side_r
    lo, hi = side[k - 1] + min_gap, side[k + 1] - 0.5
    code, width = fs[0], fs[1]
    out = []
    for col, arr in ((0, side_l), (1, side_r)):
        arr = arr.copy()
        on = code[:, col] == 1
        arr[on, k] = np.clip(width[on, col], lo, hi)
        out.append(arr)
    return out[0], out[1]


def coverage(st, code, pav, pav_map):
    """Metres per side whose ground strip comes from a film row, from the map rule, and drawn as pavement."""
    st = np.asarray(st, float)
    step = float(np.median(np.diff(st))) if len(st) > 1 else 0.0
    res = {}
    for col, sd in ((0, "L"), (1, "R")):
        res[sd] = dict(
            film_m=round(float((code[:, col] > 0).sum() * step)),
            film_pavement_m=round(float((code[:, col] == 1).sum() * step)),
            map_rule_m=round(float((code[:, col] == 0).sum() * step)),
            map_rule_pavement_m=round(float(((code[:, col] == 0) & pav[:, col]).sum() * step)),
            drawn_pavement_m=round(float(pav[:, col].sum() * step)),
            map_said_pavement_m=round(float(pav_map[:, col].sum() * step)),
            film_adds_m=round(float(((code[:, col] == 1) & ~pav_map[:, col]).sum() * step)),
            film_removes_m=round(float(((code[:, col] == 2) & pav_map[:, col]).sum() * step)),
        )
    return res


def witness_report(st, why, pav):
    """Part 3: metres per side by why the witnesses decided (WHY_NAMES), and how much of each is drawn as pavement."""
    st = np.asarray(st, float)
    step = float(np.median(np.diff(st))) if len(st) > 1 else 0.0
    res = {}
    for col, sd in ((0, "L"), (1, "R")):
        res[sd] = {nm: round(float((why[:, col] == k).sum() * step)) for k, nm in WHY_NAMES.items() if k != WHY_TODAY}
        res[sd]["added_drawn_m"] = round(float((np.isin(why[:, col], (WHY_ADDED, WHY_CONTESTED, WHY_NARROW))
                                               & pav[:, col]).sum() * step))
    return res
