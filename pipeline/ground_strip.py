"""T-011: the ground strip between the road edge and the wall or hedge, from the films.

`data/ground_strip_survey.csv` (docs/pavements.md) says, per side and run of lap stations, what lies between the
carriageway and the first boundary: a pavement (footway) of a given width, a grass verge, nothing (the boundary at the
tarmac), a hard shoulder or a forecourt. SEEN rows come from a film at a film time; the map rule
(Scenery.pavements) fills only where no row says anything (ESTIMATED).

`film_strip(cfg, root, st)` turns the rows into two arrays per corridor row and side (0 left, 1 right):

- code: 0 no film row (the map rule decides), 1 the film shows a pavement, 2 the film shows no pavement
- width: the pavement's width in metres where code is 1 (widened to the wall or hedge at its back, see below)

Switch: `scenery.pavements_film.enabled` (config/course.yaml). Off returns None: the map rule alone, as 0.40.4.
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
    for r in rows:
        strip = (r.get("strip") or "").strip()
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
    return code, width


def pavement_columns(side_l, side_r, side, fs, pw):
    """Move the corridor column at the pavement's outer edge (corridor.offsets_m entry == pavement_width_m) to the film's
    width on the rows where the film shows a pavement, so the raised, paved strip ends where the film's does. No new row or
    triangle. Returns the new (side_l, side_r)."""
    side = np.asarray(side, float)
    k = int(np.argmin(np.abs(side - pw)))
    if abs(side[k] - pw) > 1e-6 or k <= 0 or k >= len(side) - 1:
        return side_l, side_r
    lo, hi = side[k - 1] + 0.2, side[k + 1] - 0.5
    code, width = fs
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
