"""Hedges drawn over film rows of another kind (T-131, 20 Dec 2026, edge lane).

T-128's audit (tools/edge_height_audit.py on out/backup/build_lap_v0.40.20) found 6.8 km of side-cells where a hedge
over 2 m stands over a film row of another kind (a wall, a sod bank, a barrier, a fence). Split by what drew the hedge
(work/edge_kinds/split.py, private; docs/hedges.md "T-131"), 7.07 km by this split:
    3.27 km  the winning row's own note puts a hedge on or above the wall ("stone wall with hedge on top", "hedge above")
    1.95 km  the winning row's own note puts a hedge on the sod bank ("grass bank with hedge on top": flag G, 1.3 m)
    0.20 km  the note puts a hedge behind the fence or railings (flag H)
    0.85 km  a race barrier (2023) with another film's hedge behind it (edge_behind_barriers, T-049): kept
    0.58 km  single cells where a hedge run of the next row reaches over (alignment), and T-128's own fixes' cells
    0.07 km  a mapped hedge set back 3-5 m;  0.10 km  not explained
So the map, the rules and the Manx forms draw almost none of it: the note of the film row that won the cell does. Frames
of both films at 14 places (work/edge_kinds, private) bear most of the notes out (39,900 R, 12,750 R, 19,220 R,
21,140 R, 25,740 R, 36,440 R, 6,900 R, 15,620 L, 13,850 L: the hedge or the trees on top stand there). Where they do
not, every other film's row in the cell reads the same wall or bank bare (no hedge, shrub, tree or gorse in its note):
1.1 km of the 5.4 km, e.g. 58,730 R (a 1 m slate wall with a grass top, 2023 1,204.9 s, car2022 3,178.7 s), 37,275 R
(a slate wall before lawns with odd shrubs, 2023 754.6 s, car2022 2,106.7 s), 32,150 R (low house walls, 2023 645.7 s,
car2022 1,837.7 s), 16,350 L (a grass bank with growth about 1.5 m, 2023 350.7 s, car2022 986.6 s).

Part (config scenery.edge_kinds_t131; `enabled: false` on the block or the part = as lap 0.40.22):
    contested_top  a hedge on or above a wall (flag h), on a sod bank (G) or behind a fence (H) that only the winning
                   row's note puts there, where in at least `share` of the run's cells every other film that reads the
                   edge reads it bare: drawn as a low growth on the top (`wall_growth_m` over the wall's top, a
                   `bank_hedge_m` hedge on the bank, a `fence_hedge_m` hedge behind the fence), not the class's
                   1.6-2.5 m total. Not where the note states the hedge's height or calls it tall, dense, high, thick,
                   overgrown or a tunnel, nor a frame's height ("~x~", "@x@"), nor a reviewer's fix. ESTIMATED: the
                   heights. SEEN: the rows of each film.
    fixes          survey_edge_fixes-form entries read off both films (after T-128's; later claims win). SEEN / ESTIMATED
                   per entry in the config.
"""
import re
from pathlib import Path

import edge_heights

DEFAULTS = {
    "enabled": True,
    "contested_top": {"enabled": False, "share": 0.5, "wall_growth_m": 0.4, "bank_hedge_m": 0.55, "fence_hedge_m": 1.2},
    "fixes": {"enabled": False, "entries": []},
}
# what a film's note calls growth on or behind an edge: any of these and the film does not read the edge bare
GROWTH = r"hedge|shrub|bush|tree|conifer|scrub|gorse|bramble|hawthorn|rhododendron|laurel|privet|fuchsia|escallonia|" \
         r"growth|overgrown|vegetation|greenery|leylandii|foliage|plants|planting|flowers|bracken|fern"
# a winning note that is sure of its hedge: its height stated, or tall / dense ... (kept as drawn)
SURE = r"(tall|high|dense|thick|overgrown|towering|big)\b[^,;.]{0,14}hedge|hedge[^,;.]{0,25}\d(?:\.\d)? ?m\b|tunnel"
# the rows of another film that read the edge (a kind, not unclear, a building, a race barrier or an empty mouth)
BARE_KINDS = ("stone_wall", "rendered_wall", "brick_wall", "garden_wall_low", "bridge_parapet", "sod_bank", "fence_timber",
              "fence_post_wire", "railings", "rock_cutting", "open_grass", "open_moor", "armco")


def settings(c):
    """scenery.edge_kinds_t131 over DEFAULTS, or None when the block is off or missing."""
    v = (c or {}).get("edge_kinds_t131")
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


_CELLS: dict = {}


def cell_rows(path):
    """(side, 10 m cell) -> [(film, value, notes)] of the edge rows that count as a reading (cached per file)."""
    import csv
    key = str(path)
    if key not in _CELLS:
        out = {}
        p = Path(path)
        if p.exists():
            for r in csv.DictReader(p.open(encoding="utf-8")):
                if r["kind"] != "edge" or (r["film"], r["confidence"]) not in edge_heights.READ:
                    continue
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                    for c10 in range(max(0, int(a // 10)), int(b // 10) + 1):
                        out.setdefault((side, c10), []).append((r["film"], r["value"], r.get("notes", "") or ""))
        _CELLS[key] = out
    return _CELLS[key]


def bare_share(path, side, cells, win_films):
    """Share of the run's cells where at least one other film reads the edge and every one that does reads it bare
    (a wall, bank, fence or open ground, no growth in its note)."""
    rd = cell_rows(path)
    n = hit = 0
    for c10, wf in zip(cells, win_films):
        n += 1
        oth = [(v, nt) for f, v, nt in rd.get((side, int(c10)), []) if f != wf and v in BARE_KINDS + ("hedge", "hedge_bank")]
        if oth and all(v in BARE_KINDS and not re.search(GROWTH, nt, re.I) for v, nt in oth):
            hit += 1
    return hit / n if n else 0.0


def contested_top(c, path, side, cells, win_films, value, note, topf):
    """The contested_top part (its settings) when this run's hedge on or behind its wall, bank or fence is drawn as a
    low growth, else None. topf: the run's flags (h on a wall, G on a bank, H behind a fence; ~x~ / @x@ frame heights)."""
    p = part(c, "contested_top")
    if p is None or not cells or any(f is None for f in win_films):
        return None
    topf = topf or ""
    if not any(f_ in topf for f_ in ("h", "G", "H")) or "~" in topf or "@" in topf:
        return None
    if value in ("hedge", "hedge_bank") or re.search(SURE, note or "", re.I):
        return None
    if bare_share(path, side, cells, win_films) < float(p.get("share", 0.5)):
        return None
    return p


def edge_fixes(c):
    """The fixes part's entries (survey_edge_fixes form), [] when off."""
    p = part(c, "fixes")
    return [dict(f) for f in (p.get("entries") or [])] if p else []

