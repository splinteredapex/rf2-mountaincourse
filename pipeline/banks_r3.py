"""T-124 (20 Dec 2026): banks round 3, the Mountain's bank run-outs and Kate's rocks.

Config: scenery.banks_r3 (config/course.yaml), first for lap 0.40.21's successor. Each part has its own switch; the block
or a part off (or missing) draws that part as lap 0.40.21 did, byte for byte.

Lap 0.40.20 (banks round 2, pipeline/banks_r2.py end_taper) ran each cut-bank strip's ends out over 15 m inside the
strip, and dropped the strip's wire fence wherever the run-out had begun (end factor under 0.9). Two marked lines of that
build (docs/changes/CHANGES_v0.40.20.md) and a sheet:

Parts:
    fence_runout     the wire fence on a cut bank is carried over the bank's run-out. In 0.40.20 it stopped where the
                     taper began, and the left's open fence gaps on the Mountain rose from 66 to 126 m (47,046-47,086 L
                     26 to 40 m, a new 46 m at 50,808-50,854 L, 15 m of bare tapered bank at the Bungalow 49,680 L).
                     SEEN 2023 onboard 1,028 s and 1,051 s: one fence runs on across the bank's end. Now the fence's line
                     over the run-out holds the set-back it had where the bank stood full (the tie line, where the bank
                     meets the hill), and never comes nearer the road than the run-out's own tail + clear_m, so it stands
                     on the ground behind the low bank (posts on the moor: no floating wire, none sunk in the bank). On a
                     bank whose fence stands on its free top (no tie line), the full part keeps its top fence and the
                     run-out's fence goes on the ground behind the tail. Where another fence carries on beyond the bank's
                     end (the map's or the film's, within reach_m along the road and band_m sideways), the run-out's
                     fence moves onto its line by the strip's end, so the two meet. It is one of the film's fences (the one-fence
                     pass drops a mapped fence within double_m of it), so it makes no double. ESTIMATED: clear_m.
    runout_outside   the run-out begins at the surveyed bank's end and falls away beyond it, where the side is free (no
                     other edge drawn there, no junction mouth, film opening or pit), over up to length_m, and never more
                     than half way to the next strip on the same side. Where there is less room the run-out is shorter
                     (down to min_m, the rest of it then inside the surveyed end), so the surveyed length keeps its
                     height. 0.40.20's film height misses this fixes: 54,640 R built 0.09 m against the film's 1.0 m;
                     51,430 L 0.18 to 0.01 m; 52,440 L 0.38 to 0.07 m. The extension carries the end's height, set-back
                     and fence (no rock). ESTIMATED: length_m, min_m.
    kate_rocks       the outcrop blocks of banks_r2 (a rock cutting's band: Kate's Cottage, 53,706 L) read as large
                     angular grey-blue slabs at odd angles (0.40.20 sheet). SEEN 2022 car film 2,920.5-2,923 s: a dark
                     heathery bank with a few small, pale, rounded rocks low on it; 2023 onboard 1,105.8-1,106.6 s: pale
                     grey rock showing low on the face, flush with it. Now fewer (every_m), smaller (w_m, out_m), set low
                     on the band (at), round (the soft lump's shape and smooth normals, `sides`), in `material`.
                     ESTIMATED: every size and spacing. Paler needs a paler rock material (config/materials.yaml,
                     platform lane): `material` takes it when it exists.
"""
from __future__ import annotations

import numpy as np

import banks_r2

DEFAULTS = {
    "enabled": True,
    "fence_runout": {"enabled": True, "clear_m": 0.3, "reach_m": 12.0, "band_m": 15.0},
    "runout_outside": {"enabled": True, "length_m": 15.0, "min_m": 6.0},
    "kate_rocks": {"enabled": True, "every_m": [3.0, 7.0], "w_m": [0.30, 0.65], "out_m": [0.08, 0.18],
                   "at": [0.10, 0.55], "sides": 7, "material": "rock"},
}


def settings(c):
    """scenery.banks_r3, or None when the block is missing or off."""
    s = (c or {}).get("banks_r3")
    if not isinstance(s, dict) or not s.get("enabled", False):
        return None
    return s


def part(c, name):
    """One part's settings over its defaults, or None when it (or the block) is off or missing."""
    s = settings(c)
    if s is None:
        return None
    p = s.get(name)
    if not isinstance(p, dict) or not p.get("enabled", False):
        return None
    return {**DEFAULTS[name], **p}


def runs(mask):
    """Index runs of True in a 1-D mask."""
    m = np.asarray(mask, bool)
    if not m.any():
        return []
    idx = np.flatnonzero(m)
    cut = np.flatnonzero(np.diff(idx) > 1) + 1
    return np.split(idx, cut)


def extensions(have, room, n_max):
    """runout_outside: per run of `have` (stations a bank strip stands on, in order), how many stations it may run on
    before its first and after its last: (run, lo, hi). Only into stations that are `room` (free on that side) and not
    `have`, at most n_max, and at most half the free stations to the next run (two run-outs never meet)."""
    have = np.asarray(have, bool)
    room = np.asarray(room, bool) & ~have
    n = len(have)
    rs = runs(have)
    out = []
    for q, r in enumerate(rs):
        lo = hi = 0
        # before
        lim = r[0] if q == 0 else (r[0] - rs[q - 1][-1] - 1) // 2
        while lo < min(n_max, lim) and r[0] - lo - 1 >= 0 and room[r[0] - lo - 1]:
            lo += 1
        lim = (n - 1 - r[-1]) if q == len(rs) - 1 else (rs[q + 1][0] - r[-1] - 1) // 2
        while hi < min(n_max, lim) and r[-1] + hi + 1 < n and room[r[-1] + hi + 1]:
            hi += 1
        out.append((r, int(lo), int(hi)))
    return out


def end_factor(n, step, len_lo, len_hi):
    """Per station of a strip of n stations step metres apart: 0 at either end, 1 from len_lo in from the first and
    len_hi in from the last (smoothstep). With len_lo = len_hi it is banks_r2.end_factor."""
    a = np.arange(n)
    f0 = banks_r2.smooth01(a * float(step) / max(float(len_lo), 1e-6))
    f1 = banks_r2.smooth01((n - 1 - a) * float(step) / max(float(len_hi), 1e-6))
    return np.minimum(f0, f1)


def runout_lengths(lo, hi, step, p):
    """The run-out length at each end (m): the room taken (stations x step), not under min_m."""
    return max(lo * float(step), float(p["min_m"])), max(hi * float(step), float(p["min_m"]))


def fence_offsets(full, o_line, o_tail, clear_m):
    """fence_runout: the fence's distance from the centre line per station of one fence run. Where the bank is full
    (`full`) it is o_line (the bank's own fence line); over the run-out it holds the nearest full station's o_line, and
    never comes nearer the road than the run-out's tail + clear_m."""
    full = np.asarray(full, bool)
    o_line = np.asarray(o_line, float)
    o_tail = np.asarray(o_tail, float)
    if not full.any():
        return o_tail + float(clear_m)
    idx = np.arange(len(full))
    hold = np.interp(idx, idx[full], o_line[full])       # constant beyond the first and last full station
    return np.where(full, o_line, np.maximum(hold, o_tail + float(clear_m)))


def toward_neighbours(o, full, end_f, o_tail, nb, clear_m):
    """fence_runout: over each end's run-out the fence's line moves from its held set-back to the fence that carries on
    beyond that end (nb: (before, after) distances from the centre line, None where none stands), reaching it at the
    strip's end (end_f 0); never nearer the road than the tail + clear_m."""
    o = np.asarray(o, float).copy()
    full = np.asarray(full, bool)
    if not full.any():
        return o
    w = np.clip(1.0 - np.asarray(end_f, float) / 0.9, 0.0, 1.0)
    idx = np.arange(len(o))
    f0, f1 = idx[full][0], idx[full][-1]
    for e_, sel in ((0, idx < f0), (1, idx > f1)):
        if nb[e_] is None or not sel.any():
            continue
        o[sel] = o[sel] + (float(nb[e_]) - o[sel]) * w[sel]
    return np.where(full, o, np.maximum(o, np.asarray(o_tail, float) + float(clear_m)))


def rocks(ob_, p):
    """kate_rocks: the outcrop blocks' settings with the film's small round rocks over them."""
    out = dict(ob_)
    for k in ("every_m", "w_m", "out_m", "at", "sides"):
        out[k] = p[k]
    out["top_rise"] = [0.0, 0.0]
    out["angular"] = False
    out["material"] = str(p.get("material", "rock"))
    return out
