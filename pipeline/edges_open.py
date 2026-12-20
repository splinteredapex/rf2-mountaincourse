"""Edges too open (T-136, 20 Dec 2026, edge lane): hedges, hedge banks and banks the films show that the build drew as
lawn, field trees on moor-edge rows, and edge kinds the QA of lap 0.40.21 found wrong both ways
(docs/reviews/qa-lap-v0.40.21.md, edge action 2; docs/hedges.md "T-136").

Why film rows were not seen (MEASURED: tools/edge_height_audit.py on out/backup/build_lap_v0.40.22, the winning survey row
per 10 m cell and side; work/edges_open/census.py, private): the rows were drawn, but sunk. The corridor ground holds within
0.3 m of the road for corridor.shoulder_m (2 m) beyond the edge and may then fall at elevation.max_bank_slope (1 in 2); the
30 m elevation grid has the land beside the road 1-4 m lower in glens and on the outside of bends. An edge the films put
behind a verge (set-back 2 or 3-5) stands 3-6 m out, down that fall: at Doran's Bend (13,190-13,260 R, the 2023 film's
hedge_bank, "hedge with wide grass verge") the hedge's foot is 1.2 m under the road and its top 0.3-0.6 m above it, hidden
behind the verge's brow, so the rider sees lawn. Lap-wide 1.7 km of side-cells with a film hedge, hedge bank or sod bank
set back stand with their foot more than 0.7 m under the road (hedge 1.37 km, sod bank 0.22 km, hedge bank 0.12 km), and the
same holds for set-back walls (Laurel Bank 14,135-14,210 R: a 1.2 m slate wall drawn 0.3 m over the road). The films show
the verge in front of such an edge level with the road (2023 271.2 s, car2022 811.1 s at Doran's Bend; the land falls away
only behind the bank).

Parts (config scenery.edges_open_t136; `enabled: false` on the block or a part = as lap 0.40.23):
    level_verge  where the winning film row of a 10 m cell is a hedge, hedge bank, sod bank or wall set back `min_setback_m`
                 or more and its note does not say the ground falls (falls, drops, below the road, ditch, dip ...), the
                 corridor ground out to the edge's back (+ pad_m, to the next corridor column) is held no lower than
                 drop_m under the road's edge; faded over fade_m along the road. Only raises. Not on the open moor's cut
                 banks, the pit strip or the junction mouths. The land behind the edge falls as before. SEEN: the verges
                 level in the frames named in the config; ESTIMATED: drop_m, pad_m, fade_m.
    fixes        survey_edge_fixes-form entries read off both films at the QA's places (after T-131's; later claims win).
                 SEEN and ESTIMATED per entry in the config.
    open_runs    scenery.open_runs-form entries: moor-edge stretches where the films show rough verges, scrub and a few
                 wind-bent trees, and the canopy data planted round park trees (18,265 L, 58,055).
    fence_through  stretches (from_m, to_m, side) where a film opening (a lay-by) does not cut a post-and-wire fence set
                 back 5+ m: the moor fence runs on behind the lay-by (51,434-51,484 L).
"""
import re

import numpy as np

DEFAULTS = {
    "enabled": True,
    "level_verge": {"enabled": False, "kinds": ["hedge", "hedge_bank", "sod_bank", "stone_wall", "rendered_wall",
                                                "brick_wall", "garden_wall_low"],
                    "min_setback_m": 2.0, "drop_m": 0.15, "pad_m": 0.6, "fade_m": 10.0, "min_drop_m": 0.25,
                    "falls": r"\bfall|\bdrops?\b|dropping|below (the )?road|below road level|down to|sunken|ditch|\bdip\b|"
                             r"lower than|slopes? (away|down)|embankment|steep(ly)? down"},
    "fixes": {"enabled": False, "entries": []},
    "open_runs": {"enabled": False, "entries": []},
    "fence_through": {"enabled": False, "entries": []},
}
# the width the generator draws each kind at (scenery.SURVEY_EDGE w, the hedge's foot max(w + 0.6, 1.4) on a bank, a sod
# bank at least 1.25 x its height): the edge's back stands at set-back + this
BACK_M = {"hedge": 1.4, "hedge_bank": 2.1, "sod_bank": 2.0, "stone_wall": 0.5, "rendered_wall": 0.3, "brick_wall": 0.3,
          "garden_wall_low": 0.25}


def settings(c):
    """scenery.edges_open_t136 over DEFAULTS, or None when the block is off or missing."""
    v = (c or {}).get("edges_open_t136")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    v = v if isinstance(v, dict) else {}
    out = dict(DEFAULTS)
    for k, d in DEFAULTS.items():
        if isinstance(d, dict):
            p = v.get(k, {"enabled": False})
            out[k] = {**d, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return out


def part(c, name):
    s = settings(c)
    if s is None:
        return None
    p = s.get(name)
    return p if isinstance(p, dict) and p.get("enabled", False) else None


def edge_fixes(c):
    """The fixes part's entries (survey_edge_fixes form), [] when off."""
    p = part(c, "fixes")
    return [dict(f) for f in (p.get("entries") or [])] if p else []


def open_runs(c):
    """The open_runs part's entries (scenery.open_runs form), [] when off."""
    p = part(c, "open_runs")
    return [dict(r) for r in (p.get("entries") or []) if r.get("enabled", True)] if p else []


def fence_through(c, side, st, val, sbk):
    """True per row where the fence_through part keeps a set-back (5+) post-and-wire fence through a film opening."""
    p = part(c, "fence_through")
    out = np.zeros(len(st), bool)
    if not p:
        return out
    val, sbk = np.asarray(val, dtype=object), np.asarray(sbk, dtype=object)
    far = (val == "fence_post_wire") & (sbk == "5+")
    for e in p.get("entries") or []:
        if e.get("side") in (side, "B") and e.get("enabled", True):
            out |= (np.asarray(st) >= float(e["from_m"])) & (np.asarray(st) <= float(e["to_m"])) & far
    return out


def winners(rows, rank, fixes, frame_rows, n10):
    """(side, 10 m cell) -> (value, setback, note) of the edge the survey gives the cell: the highest-ranked film row
    (rank: scenery's film ranks), then the fix entries and the frame-height rows over it in order (later claims win),
    as scenery._survey_edges takes them (its later adjustments, barrier floors and the newer film's fences, left out)."""
    best = {}
    for r in rows:
        if r.get("kind") != "edge":
            continue
        q = rank.get((r.get("film"), r.get("confidence")), 0)
        if not q:
            continue
        a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        for side in ("L", "R") if r["side"] == "B" else (r["side"],):
            for c10 in range(max(0, int(a // 10)), min(n10, int(np.ceil(b / 10)))):
                if q > best.get((side, c10), (0,))[0]:
                    best[(side, c10)] = (q, r["value"], str(r.get("setback") or ""), r.get("notes") or "")
    for f in list(fixes) + list(frame_rows):
        try:
            a, b = sorted((float(f["from_m"]), float(f["to_m"])))
        except (KeyError, TypeError, ValueError):
            continue
        for side in ("L", "R") if f.get("side") == "B" else (f.get("side"),):
            for c10 in range(max(0, int(a // 10)), min(n10, int(np.ceil(b / 10)))):
                best[(side, c10)] = (6, f.get("value"), str(f.get("setback") or "1"),
                                     (f.get("notes") or "") + " " + (f.get("basis") or ""))
    return {k: v[1:] for k, v in best.items()}


def level_reach(p, win, st, setback_m):
    """Per station and side (0 left, 1 right): metres beyond the road edge to hold level (0 = none), and the cells it
    came from. p: the level_verge part; win: winners(); st: the build's stations; setback_m: scenery.setback_m."""
    n10 = int(st[-1] // 10) + 1
    kinds = set(p.get("kinds") or [])
    falls = re.compile(p["falls"], re.I)
    per_cell = np.zeros((n10, 2))
    for (side, c10), (value, sb, note) in win.items():
        if value not in kinds or c10 >= n10:
            continue
        back = setback_m(sb, 1.0)
        if back < float(p["min_setback_m"]) - 1e-6 or falls.search(note or ""):
            continue
        per_cell[c10, 0 if side == "L" else 1] = back + BACK_M.get(value, 1.0) + float(p["pad_m"])
    return per_cell[np.clip((np.asarray(st) // 10).astype(int), 0, n10 - 1)]


def level_ground(p, Z, off2, h2, reach, skip=None, step_m=1.0):
    """The corridor heights Z with the verge held level out to reach (per station and side) and the next column past
    it, no lower than drop_m under the road's edge, faded over fade_m along the road. Only raises. skip: (stations, 2)
    True where nothing is done. Returns (Z, raised): raised = metres of road-side held where the ground lay more than
    min_drop_m under the floor."""
    from scipy.ndimage import distance_transform_edt
    Z = np.array(Z, float, copy=True)
    beyond = np.abs(off2) - h2
    left = off2 > 0
    drop = float(p["drop_m"])
    fade = max(float(p["fade_m"]) / max(step_m, 1e-6), 1.0)
    raised = 0.0
    for col, on_side in ((0, left), (1, ~left)):
        r = np.asarray(reach[:, col], float).copy()
        if skip is not None:
            r[skip[:, col]] = 0.0
        m = r > 0
        if not m.any():
            continue
        # carry each held run's reach into its fade and weight the fade down to 0 over fade_m
        d_out, idx = distance_transform_edt(~m, return_indices=True)
        w = np.clip(1.0 - d_out / fade, 0.0, 1.0)
        r_f = np.where(m, r, r[idx[0]])
        # the road edge's height on this side (the first column at or beyond the edge)
        bmask = np.where(on_side, beyond, np.inf)
        bmask = np.where(bmask >= -1e-6, bmask, np.inf)
        j_edge = np.argmin(bmask, axis=1)
        z_edge = Z[np.arange(len(Z)), j_edge]
        floor = z_edge - drop
        # columns from past the edge to the first column at or beyond the reach
        bm = np.where(on_side & (beyond > 0.3), beyond, np.inf)
        past = bm >= r_f[:, None]
        first_past = np.where(past.any(axis=1), np.argmin(np.where(past, bm, np.inf), axis=1), -1)
        take = on_side & (beyond > 0.3) & ((bm <= r_f[:, None]) | (np.arange(Z.shape[1])[None, :] == first_past[:, None]))
        take &= (w > 0)[:, None] & np.isfinite(bm)
        lift = np.clip(floor[:, None] - Z, 0.0, None) * w[:, None]
        Z = np.where(take, Z + lift, Z)
        # held metres where the ground lay more than min_drop_m under the floor (where it changes what is seen)
        raised += float((m & ((lift * take).max(axis=1) > float(p.get("min_drop_m", 0.25)))).sum()) * step_m
    return Z, raised
