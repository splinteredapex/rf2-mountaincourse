"""T-140 step 1 (edge lane, 20 Dec 2026): three faults of the Mountain's walls and banks seen in lap 0.40.23's renders.

Switches: config/course.yaml scenery.wall_faults_t140 (enabled: false on the block or a part = as lap 0.40.23).
docs/stone-walls.md "T-140" and docs/windows-findings.md (20 Dec, T-140) hold the evidence.

  - peat_foot: the black rectangle in the left bank at 44,301 (QA of 0.40.23; T-138's sheet walls_44301). MEASURED on a
    section build (render --depth-grid): the faces are `Walls` / `moor_earth`, the bare-earth scar of data/moor_scars.csv
    row 44,170-44,342 L (kind peat, band foot, hi 0.22 of the cut face). A foot-band scar is cut at a share of the face
    from the toe to the brow, so on a 2-3 m cut face it stood 0.5-0.56 m up the face for 170 m, in the peat tint (0.24):
    near-black in the face's shade, with a straight top; and the whole foot band below it (the drain's side, 0.6 m from
    the foot row to the toe row) was scar too. SEEN 2023 onboard 928.6-930.2 s: a dark peaty drain at the toe,
    a narrow channel (about 0.2-0.4 m of dark peat), grass over the face above it, and the gutter grey-gravelled in
    places. Now a foot-band scar stands at most max_m above the foot row (on the foot band, the turf face above it; on
    the cut face only a sliver, its wander kept), and its tint is `tint` (a wet dark brown, not black). ESTIMATED: max_m, tint.
  - wall_shift: mapped walls the films put nearer the road than the map. Each entry moves the wall's points on that
    side and station range toward the road so they stand no further than to_off_m (plus keep_k of the excess) from the
    centre line (only those over it; faded over fade_m at the ends; points further than reach_m left where they are, eased over 4 m), after the
    wall has marked the side as lined, so nothing else on that side changes. SEEN / ESTIMATED per entry's why.
  - mid_walls: pipeline/far_walls.py (mid_part).
"""
from __future__ import annotations

import numpy as np

PEAT_DEFAULTS = dict(enabled=False, max_m=0.3, tint=None, kinds=["peat"])


def block(c):
    w = (c or {}).get("wall_faults_t140")
    if not isinstance(w, dict) or not w.get("enabled", True):
        return None
    return w


def part(c, name, defaults=None):
    """scenery.wall_faults_t140.<name> over defaults, or None when the block or the part is off."""
    w = block(c)
    if w is None:
        return None
    p = w.get(name)
    if p is None or p is False:
        return None
    p = {**(defaults or {}), **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


def cap_foot_scars(lo, hi, kind, kinds, z_toe, z_brow, p, z_foot=None):
    """peat_foot: the foot-band scars (lo <= 0) of the kinds in p.kinds stand at most p.max_m above the verge at the
    bank's foot (z_foot; the toe row when None). lo, hi: shares of the face from the toe row to the brow row per
    station (nan = no scar); kind: index into kinds. The wander of the top edge is kept, scaled into the cap.
    Returns hi (a new array)."""
    hi = np.asarray(hi, float).copy()
    if lo is None or not len(hi):
        return hi
    lo = np.asarray(lo, float)
    names = list(kinds)
    want = {names.index(k) for k in p.get("kinds", ["peat"]) if k in names}
    sel = (~np.isnan(lo)) & (lo <= 0.0) & np.isin(np.asarray(kind), list(want))
    if not sel.any():
        return hi
    hface = np.maximum(np.asarray(z_brow, float) - np.asarray(z_toe, float), 0.1)
    above = 0.0 if z_foot is None else np.asarray(z_toe, float) - np.asarray(z_foot, float)
    cap = np.clip((float(p["max_m"]) - above) / hface, 0.0, 0.97)   # 0: the foot band holds all of it
    top = np.nanmax(np.where(sel, hi, np.nan))
    # scale the row's own edge into the cap (the wander stays visible), never above it
    hi[sel] = np.minimum(hi[sel] * np.clip(cap[sel] / max(float(top), 1e-3), 0.0, 1.0), cap[sel])
    return hi


def foot_band_split(z0i, z0j, z1i, z1j, kind, kinds, p):
    """peat_foot: the share of the foot band (the drain's side, from the foot row z0 up to the toe row z1) a foot-band
    scar of the kinds in p.kinds keeps at stations i and j: max_m of its height. (1.0, 1.0) = all of it (p None, or a
    kind not capped). The turf face takes the rest."""
    if p is None:
        return 1.0, 1.0
    names = list(kinds)
    if not (0 <= int(kind) < len(names)) or names[int(kind)] not in p.get("kinds", ["peat"]):
        return 1.0, 1.0
    m = float(p["max_m"])
    return (float(np.clip(m / max(float(z1i) - float(z0i), 1e-3), 0.05, 1.0)),
            float(np.clip(m / max(float(z1j) - float(z0j), 1e-3), 0.05, 1.0)))


def foot_tint(tints, kinds, p):
    """peat_foot: the tints of the kinds in p.kinds replaced by p.tint (None = unchanged)."""
    if not p.get("tint"):
        return tints
    names = list(kinds)
    out = list(tints)
    for k in p.get("kinds", ["peat"]):
        if k in names:
            out[names.index(k)] = np.asarray(p["tint"], float)
    return out


def shift_wall(d, s_pts, o_pts, le, ln, entries):
    """wall_shift: d (n x 2) a mapped wall's points; s_pts, o_pts their station and signed offset (+ left) from the
    centre line; le, ln (n) the unit vectors to the left at their stations. Every entry {from_m, to_m, side, to_off_m,
    fade_m, reach_m, keep_k} moves the points of its side and range that stand further than to_off_m toward the road,
    to to_off_m plus keep_k of their excess (0 = all to to_off_m). Returns (new d, metres moved at most)."""
    d = np.asarray(d, float).copy()
    moved = 0.0
    for e in entries or []:
        if not e.get("enabled", True):
            continue
        sg = 1.0 if str(e["side"]).upper().startswith("L") else -1.0
        a, b = float(e["from_m"]), float(e["to_m"])
        fade = max(float(e.get("fade_m", 15.0)), 1e-3)
        reach = float(e.get("reach_m", 18.0))
        off = sg * np.asarray(o_pts, float)
        s = np.asarray(s_pts, float)
        w = np.clip(np.minimum(s - a, b - s) / fade, 0.0, 1.0)
        w = w * np.clip((reach + 4.0 - off) / 4.0, 0.0, 1.0) * (off > 0)
        # keep_k of the excess stays, so the wall keeps its own wander instead of running parallel to the road
        keep = float(e.get("keep_k", 0.0))
        need = np.maximum(off - float(e["to_off_m"]), 0.0) * (1.0 - keep) * w
        if not need.any():
            continue
        d[:, 0] -= sg * np.asarray(le, float) * need
        d[:, 1] -= sg * np.asarray(ln, float) * need
        moved = max(moved, float(need.max()))
    return d, moved
