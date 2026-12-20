"""Move what is keyed to the film-survey rows when the films' anchors change (T-108, docs/film-anchors-applied.md).

`tools/film_survey.py merge` re-places the rows of the three survey files from film time when data/film_anchors.csv
changes. Other files carry stations that were taken from those rows (a kerb run copied from a paint row, a wall-top
run from an edge row, a flag from a race-day row) or from the same films through the same alignment (the ground-strip
survey, the race-dressing audit, the sign audits). This tool moves them with the rows, and nothing else.

    python tools/film_rekey.py curves                    # per film: the stretches whose placement changed
    python tools/film_rekey.py data --dry-run [--list 40] # what would move in the keyed data files
    python tools/film_rekey.py data                       # move them; writes the ledger data/film_rekey_t108.csv
    python tools/film_rekey.py config --dry-run           # the config entries of the ledger (see CONFIG below)
    python tools/film_rekey.py config
    python tools/film_rekey.py prove [--base REV]         # each config window selects the same rows as before
    python tools/film_rekey.py undo [--part data|config]  # the ledger's moves put back (both parts by default)

A later slice of anchors is keyed as a further pass on the same ledger (T-108 slice 2, 19 Dec):

    python tools/film_rekey.py data --pass 2 --before data/film_anchors_before_t108b.csv
    python tools/film_rekey.py config --pass 2 --before data/film_anchors_before_t108b.csv --spec data/film_rekey_t108b_config.csv

`--before` is then the anchors file as it stood when the slice began, so only that slice's anchors move anything; the
pass's entries are appended to the ledger with `note` "pass N", and `undo` puts the passes back last first.

Old and new placement: `--before` (default data/film_anchors_before_t108.csv) against data/film_anchors.csv, each
through the same Alignment model as merge. The survey rows' old stations are recomputed from the old anchors (merge
is deterministic; locked rows never move), so the tool needs nothing from git.

How an entry's end (a station on a side) moves, in order:
1. **It copies a survey row's end** (same side; a centre paint row counts for both sides): the row's end before the
   anchor change equals it. It moves as that row moved. A row of the entry's own film is preferred; with no film of
   ours on the entry (the 360 lap, or none), a row of any film. If the candidate rows moved differently, the entry is
   ambiguous: left, listed.
2. **It was placed from the entry's own film time through the alignment** (the film is one of ours, and its start
   is within RESIDUAL_M of where the old alignment put that time): it moves as the film's placement moved at that
   station, new(old^-1(s)) for that film.
3. Otherwise it is left, and listed with the reason (station not from the film's alignment: frame labels, the map,
   a hand fix, a film we do not move).
A row whose new start would pass its new end is left and listed.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import film_survey as fs  # noqa: E402

BEFORE = ROOT / "data/film_anchors_before_t108.csv"
LEDGER = ROOT / "data/film_rekey_t108.csv"
RESIDUAL_M = 60.0          # rule 2: an entry within this of the old alignment at its own time was placed by it
LEDGER_COLS = ["file", "line", "key", "column", "before", "after", "rule", "film", "note"]

# The keyed data files: (path, from column, to column, side column, film column, time column, filter, note).
# filter: a function row -> reason to leave the row (or "").
def _map_sign(r):
    # pipeline/signs.py places an audit row at map_station_m when it has one (station_m is the film reading that only
    # the checks use): such a row is not moved by the anchors, and moving its station_m would only part it from them
    return "placed at its map_station_m (pipeline/signs.py); station_m is the film reading" \
        if (r.get("map_station_m") or "").strip() else ""


def _map_id(r):
    return "matched to a map footprint by map_id (stations not used to place it)" if (r.get("map_id") or "").strip() else ""


DATA = [
    dict(path="data/kerb_form_survey.csv", **{"from": "station_from_m", "to": "station_to_m"},
         films=("film", "second_film"), times=("t_s", "second_t_s"), why="runs copied from the paint survey's rows (docs/kerb-form.md)"),
    dict(path="data/ground_strip_survey.csv", **{"from": "station_from_m", "to": "station_to_m"}, films=("film",),
         time="t_from_s", time_to="t_to_s", tiles=True,
         why="read from the films through the alignment, each side tiled (docs/pavements.md)"),
    dict(path="data/race_dressing_audit.csv", **{"from": "station_from_m", "to": "station_to_m"}, films=("film",),
         time="t_s", why="read from the films through the alignment, +-20 m (docs/race-dressing-audit.md)"),
    dict(path="data/wall_tops.csv", **{"from": "station_from_m", "to": "station_to_m"}, films=("film",), time="t_s",
         why="runs copied from edge rows"),
    dict(path="data/flags.csv", **{"from": "station_from_m", "to": "station_to_m"}, films=("film",), time="t_from_s",
         why="copied from race-day rows"),
    dict(path="data/edge_heights_film.csv", **{"from": "from_m", "to": "to_m"}, films=("film",), time="t_s",
         why="edge runs read from the films"),
    dict(path="data/ivy_stone_base.csv", **{"from": "from_m", "to": "to_m"}, films=("film",), time="t_s",
         why="edge runs read from the films"),
    dict(path="data/building_fronts.csv", **{"from": "station_from_m", "to": "station_to_m"}, films=("film",),
         time="t_s", leave=_map_id, why="adds and clears read from the films"),
    dict(path="data/sign_audit.csv", **{"from": "station_m", "to": "station_m"}, films=("film",), time="film_t_s",
         leave=_map_sign, why="signs seen in the films"),
    dict(path="data/direction_sign_audit.csv", **{"from": "station_m", "to": "station_m"}, films=("film",),
         time="film_t_s", leave=_map_sign, why="direction signs seen in the films"),
    dict(path="data/sign_audit_reverse.csv", **{"from": "station_m", "to": "station_m"}, films=("film",),
         time="film_t_s", why="sign backs seen in the films"),
    dict(path="data/roadside_reference.csv", **{"from": "station_from_m", "to": "station_to_m"}, pair_only=True,
         why="older reference log (film not named per row): only a row that is an exact copy of one survey row moves"),
]
# Left as they are, with the reason (docs/film-anchors-applied.md, "Inventory").
LEFT = {
    "data/tree_kinds.csv": "stations are the frame labels of the 2023 sheets (a median 31 m off the alignment, not "
                           "taken from it): the anchor change does not touch them",
    "data/corner_board_audit.csv": "board stations = bike + distance read from the board's size, or the rule; the "
                                   "times cover a span",
    "data/corner_boards.csv": "generated from the corner-board audit and the rule",
    "data/paint_wear.csv": "wear zones, rule (ESTIMATED), times are examples",
    "data/give_way_width.csv": "two mouths at map stations, outside the moved stretches",
    "data/sign_audit_t075.csv": "signs placed at map stations or hand-checked frames (T-075)",
    "data/sign_audit_t095.csv": "signs placed at map stations or hand-checked frames (T-095)",
    "data/race_dressing_mountain2025.csv": "its own alignment (data/film_alignment_mountain2025.csv)",
    "data/ground_strip_lap360_2025.csv": "the 360 lap, aligned to map points",
    "data/mountain_lap360_2025.csv": "the 360 lap, aligned to map points",
    "data/map_sidewalk_tags.csv": "the map",
    "data/mountain_white_walls.csv": "the Mountain's white walls, hand-placed and checked; no film moved there",
    "data/moor_scars.csv": "the Mountain, no film moved there",
    "data/lowland_scars.csv": "five patches, hand-placed",
    "data/yellow_line_audit.csv": "an audit of the 19 Dec build (not read by the pipeline): its stations record what "
                                  "that build drew",
}


# Rows set by hand against something the anchors do not move (a map outline, a switch-linked step, a mapped mouth):
# (file, line) -> reason. They are left, with the reason, in the ledger.
_HANDLEYS = ("hand-tuned at Handley's against course.yaml wall_steps (19,114-19,127) and review-v0.27.0/0.29.0 "
             "findings 5; the 2023 move here is only +7 m")
_SNUG = "Snugborough town houses set by hand in the mapped outline 309c8ca1 (remove row 3,770-3,830), staging 0.29"
HAND = {("data/edge_heights_film.csv", n): _HANDLEYS for n in (2, 3, 4, 5, 6)}
HAND.update({("data/building_fronts.csv", n): _SNUG for n in (92, 93, 94, 95)})
_GLEN = ("Glencrutchery Road north side: added where the map has nothing (60,256-60,450); the new anchors would put "
         "them on mapped houses at 60,140-60,260, where the section build stops ('no room to add'): to be checked "
         "against the films, not moved here")
HAND.update({("data/building_fronts.csv", n): _GLEN for n in (37, 38, 39)})
_BUNG = ("the Bungalow 49,500-49,760 kept as T-103, T-104, T-105 and T-110 fitted it (T-108 slice 3): the 2023 race-day and "
         "paint rows there are locked at their 0.40.13 stations, so the audit rows they were matched with stay too")
HAND.update({("data/race_dressing_audit.csv", n): _BUNG for n in (389, 390, 391)})
_PAINT3 = ("copied from 2023 paint rows that T-108 slice 3 kept at their 0.40.13 stations (the road paint and track.obj "
           "unchanged by the slice's anchors), so the kerb runs stay with them")
HAND.update({("data/kerb_form_survey.csv", n): _PAINT3 for n in (93, 94, 95, 96, 97)})


def num(x):
    m = re.match(r"\s*(-?[0-9]+(?:\.[0-9]+)?)", x or "")
    return float(m.group(1)) if m else None


def _align(film, anchors):
    old = fs.ANCHORS
    fs.ANCHORS = Path(anchors)
    try:
        return fs.Alignment(film)
    finally:
        fs.ANCHORS = old


class Curves:
    """Per film: old and new alignment, and how a station moves."""

    def __init__(self, before=BEFORE, after=None):
        after = after or fs.ANCHORS
        self.old = {f: _align(f, before) for f in fs.FILMS}
        self.new = {f: _align(f, after) for f in fs.FILMS}
        self.end = {f: float(np.max(self.old[f].station(self.old[f].t))) for f in fs.FILMS}

    def shadow(self, film, s):
        """Where a station placed by the film's old alignment stands now: new(old^-1(s))."""
        if s > self.end[film]:
            return s
        return float(self.new[film].station(self.old[film].time_at(s)))

    def residual(self, film, s, t):
        return s - float(self.old[film].station(t))


def survey_moves(cur):
    """(file, film, side, before from, before to, after from, after to, locked) for every row of the three survey
    files: after = as committed, before = placed by the old anchors (locked rows keep their stations)."""
    sa, junc, bld = fs.map_side()
    out = []
    for path, paint in ((fs.SURVEY, False), (fs.PAINT, True), (fs.RACEDAY, False)):
        rows = fs.read_csv(path)
        flags = fs.is_addition(rows, fs.additions(fs.PADDS if paint else fs.ADDS)) if path != fs.RACEDAY else \
            [False] * len(rows)
        probe = [dict(r) for r in rows]
        if paint:
            holds = {f: fs.paint_hold(f) for f in fs.FILMS}
            for r, add in zip(probe, flags):
                if add or fs.locked(r) or not r.get("prelim_from_m"):
                    continue
                a_, b_, _ = fs.paint_stations(r, cur.old[r["film"]], holds[r["film"]], junc)
                r["station_from_m"], r["station_to_m"] = f"{a_:.0f}", f"{b_:.0f}"
        else:
            for r, add in zip(probe, flags):
                if add or fs.locked(r):
                    continue
                m = cur.old[r["film"]]
                r["station_from_m"] = f"{float(m.station(float(r['t_from_s']))):.0f}"
                r["station_to_m"] = f"{float(m.station(float(r.get('t_to_s') or r['t_from_s']))):.0f}"
        for b, a in zip(probe, rows):
            out.append((path.name, b["film"], b["side"], float(b["station_from_m"]), float(b["station_to_m"]),
                        float(a["station_from_m"]), float(a["station_to_m"]), bool(fs.locked(a))))
    return out


class RowIndex:
    def __init__(self, moves):
        self.ends, self.pairs = {}, {}
        for name, film, side, bf, bt, af, at, lk in moves:
            for s0, s1 in ((bf, af), (bt, at)):
                self.ends.setdefault(round(s0), []).append((film, side, s1 - s0, name))
            self.pairs.setdefault((round(bf), round(bt)), []).append((film, side, af - bf, at - bt, name))
        self.moves = moves

    @staticmethod
    def _side(x, side):
        return x == side or x in ("C", "B") or side in ("B", "C")

    def match(self, s, side, films):
        """Moves of survey-row ends standing at s before the change, on this side (centre rows for any side), of
        the entry's films when it names any of ours."""
        c = [x for x in self.ends.get(round(s), []) if self._side(x[1], side)]
        return [x for x in c if x[0] in films] if films else c

    def pair(self, s0, s1, side):
        """Moves of survey rows whose two ends stood exactly at s0 and s1, on this side."""
        return [x for x in self.pairs.get((round(s0), round(s1)), []) if self._side(x[1], side)]


def end_move(cur, idx, s, side, films):
    """Rule 1 for one end: (move m, "1 row", note), (None, "ambiguous", why) or (None, "", "")."""
    hits = idx.match(s, side, films)
    if not hits:
        return None, "", ""
    d = sorted({round(x[2]) for x in hits})
    if d[-1] - d[0] <= 1:
        return float(d[0]), "1 row", f"{hits[0][3]} {hits[0][0]}"
    return None, "ambiguous", f"survey rows at {s:.0f} moved {d}"


def row_move(cur, idx, spec, r):
    """(new from, new to, rule) or (None, None, why left) for one entry; (s0, s1, "") when nothing moves."""
    cf, ct, cs = spec["from"], spec["to"], spec.get("side", "side")
    s0, s1 = num(r.get(cf)), num(r.get(ct))
    side = r.get(cs, "")
    films = [f for f in ((r.get(c) or "").strip() for c in spec.get("films", ())) if f in fs.FILMS]
    if spec.get("pair_only"):
        hits = idx.pair(s0, s1, side)
        d = sorted({(round(x[2]), round(x[3])) for x in hits})
        if len(d) == 1:
            if d[0] == (0, 0):
                return s0, s1, ""
            return round(s0 + d[0][0]), round(s1 + d[0][1]), "1 row (both ends)"
        if len(d) > 1:
            return None, None, f"survey rows {s0:.0f}-{s1:.0f} moved differently {d}"
        return s0, s1, ""
    same = ct == cf
    ends = (s0,) if same else (s0, s1)
    if not same:      # a copy of one survey row (both ends) wins over end matches
        hits = [x for x in idx.pair(s0, s1, side) if not films or x[0] in films]
        d = sorted({(round(x[2]), round(x[3])) for x in hits})
        if len(d) == 1:
            return (s0, s1, "") if d[0] == (0, 0) else (round(s0 + d[0][0]), round(s1 + d[0][1]), "1 row (both ends)")
    res = [end_move(cur, idx, s, side, films) for s in ends]
    film = films[0] if films else ""
    # the time that goes with that film (kerb rows: film/t_s, second_film/second_t_s)
    tcols = spec.get("times") or ((spec["time"],) if spec.get("time") else ())
    pairs = [((r.get(fc) or "").strip(), num(r.get(tc))) for fc, tc in zip(spec.get("films", ()), tcols)]
    t = next((tt for ff, tt in pairs if ff == film), None)
    placed = False
    if film and t is not None:
        placed = abs(cur.residual(film, s0, t)) <= RESIDUAL_M
        if not placed and spec.get("time_to") and num(r.get(spec["time_to"])) is not None:
            placed = abs(cur.residual(film, s1, num(r.get(spec["time_to"])))) <= RESIDUAL_M
    out, rules = [], []
    for s, (d, rule, note) in zip(ends, res):
        if rule == "ambiguous":
            return None, None, note
        if d is None:
            sh = cur.shadow(film, s) - s if film else 0.0
            if abs(sh) < 1:
                d, rule = 0.0, "-"
            elif placed:
                d, rule = sh, "2 film"
            else:
                why = (f"{film} at {s:.0f} m is {cur.residual(film, s0, t):+.0f} m from the old alignment at {t} s: "
                       f"not placed by it" if film and t is not None else "no survey row end here and no film time of ours")
                return None, None, why
        out.append(s + d)
        rules.append(rule)
    n0 = round(out[0])
    n1 = round(out[-1]) if not same else n0
    if (n0, n1) == (round(s0), round(s1)):
        return s0, s1, ""
    if n1 < n0:
        return None, None, f"would turn round: {n0}-{n1}"
    return n0, n1, "/".join(rules)


RANK = {"1 row": 3, "2 film": 2, "-": 1}


def shared_ends(rows, cf, ct, cs, moved, left, amb, fixed=()):
    """Runs that meet end to start on a side (a continuous survey) keep meeting: each shared end takes the value of
    the best rule among the moved runs at it (a survey row's end, then the film), and a left run's end that meets a
    moved run follows it (rule "shared end"); a left run that would turn round stays left. An end shared with a run
    that does not move (`fixed`) stays where it is, so a side's tiling holds."""
    best, hold = {}, {}
    for i, r, s0, s1 in fixed:
        for s in (s0, s1):
            hold[(r.get(cs), round(s))] = (9, s)
    for i, r, s0, s1, n0, n1, rule in moved:
        parts = rule.split("/") if "both" not in rule else ["1 row", "1 row"]
        for s, n, ru in ((s0, n0, parts[0]), (s1, n1, parts[-1])):
            k = (r.get(cs), round(s))
            if RANK.get(ru, 0) > best.get(k, (0, 0))[0]:
                best[k] = (RANK.get(ru, 0), n)
    out = []
    for i, r, s0, s1, n0, n1, rule in moved:
        a = (hold.get((r.get(cs), round(s0))) or best.get((r.get(cs), round(s0)), (0, n0)))[1]
        b = (hold.get((r.get(cs), round(s1))) or best.get((r.get(cs), round(s1)), (0, n1)))[1]
        if (round(a), round(max(a, b))) == (round(s0), round(s1)):
            continue
        out.append((i, r, s0, s1, a, max(a, b), rule))
    still_left, still_amb = [], []
    for lst, keep in ((left, still_left), (amb, still_amb)):
        for i, r, why in lst:
            s0, s1 = num(r.get(cf)), num(r.get(ct))
            a = best.get((r.get(cs), round(s0)))
            b = best.get((r.get(cs), round(s1)))
            if (a or b) and "map" not in why and "hand" not in why:
                na, nb = (a[1] if a else s0), (b[1] if b else s1)
                if nb >= na:
                    out.append((i, r, s0, s1, round(na), round(nb), "shared end"))
                    continue
            keep.append((i, r, why))
    out.sort(key=lambda m: m[0])
    return out, still_left, still_amb


TILE_WHY = "kept: its move would break the side's tiling (the films moved differently here)"


def tile(rows, cf, ct, cs, moved, left, amb, fixed):
    """shared_ends for a file whose rows tile each side (each run starts where the one before it ends): where two
    films moved differently enough that the moved runs would overlap or turn round, the runs at the break keep their
    stations (held like the runs that do not move) and the rest is worked out again, until each side tiles."""
    fixed, held = list(fixed), set()
    while True:
        mv = [m for m in moved if m[0] not in held]
        out, l2, a2 = shared_ends(rows, cf, ct, cs, mv, [x for x in left if x[0] not in held],
                                  [x for x in amb if x[0] not in held], fixed)
        new = {m[0]: (m[4], m[5]) for m in out}
        bad = set()
        for sd in {r.get(cs) for r in rows}:
            idx = sorted((i for i, r in enumerate(rows) if r.get(cs) == sd and num(r.get(cf)) is not None),
                         key=lambda i: (num(rows[i][cf]), num(rows[i][ct])))
            st = [new.get(i, (num(rows[i][cf]), num(rows[i][ct]))) for i in idx]
            for k, i in enumerate(idx):
                if st[k][1] <= st[k][0] and num(rows[i][ct]) > num(rows[i][cf]):
                    bad.add(i)
                if k and st[k][0] < st[k - 1][1]:
                    bad |= {i, idx[k - 1]}
        bad = {i for i in bad if i in new and i not in held}
        if not bad:
            return out, l2 + [(i, rows[i], TILE_WHY) for i in sorted(held)], a2
        for i in bad:
            held.add(i)
            fixed.append((i, rows[i], num(rows[i][cf]), num(rows[i][ct])))


def rekey_file(cur, idx, spec, write, listing, ledger):
    path, cf, ct, cs, why = spec["path"], spec["from"], spec["to"], spec.get("side", "side"), spec["why"]
    filt = spec.get("leave")
    cfilm = (spec.get("films") or (None,))[0]
    ctime = spec.get("time")
    p = ROOT / path
    with open(p, encoding="utf-8", newline="") as f:
        text = f.read()
    rows = list(csv.DictReader(text.splitlines(True)))
    cols = list(rows[0].keys()) if rows else []
    moved, left, amb, fixed = [], [], [], []
    for i, r in enumerate(rows):
        s0, s1 = num(r.get(cf)), num(r.get(ct))
        if s0 is None or s1 is None:
            continue
        n0, n1, rule = row_move(cur, idx, spec, r)
        if n0 is not None and not rule:
            fixed.append((i, r, s0, s1))
            continue
        reason = HAND.get((path, i + 2)) or (filt(r) if filt else "")
        if reason:
            left.append((i, r, reason))
            continue
        if n0 is None:
            (amb if "moved" in rule else left).append((i, r, rule))
            continue
        moved.append((i, r, s0, s1, n0, n1, rule))
    if cf != ct and spec.get("tiles"):
        moved, left, amb = tile(rows, cf, ct, cs, moved, left, amb, fixed)
    elif cf != ct:
        moved, left, amb = shared_ends(rows, cf, ct, cs, moved, left, amb)
    print(f"{path}: {len(rows)} rows; moved {len(moved)} (over 10 m {sum(1 for m in moved if max(abs(m[4]-m[2]), abs(m[5]-m[3])) > 10)}), "
          f"left {len(left)}, ambiguous {len(amb)} - {why}")
    for i, r, a, b, na, nb, rule in moved[:listing]:
        print(f"    move line {i + 2} {r.get(cs)} {a:.0f}-{b:.0f} -> {na}-{nb} ({rule})")
    for i, r, why_ in (left + amb)[:listing]:
        print(f"    left line {i + 2} {r.get(cs)} {r.get(cf)}-{r.get(ct)}: {why_}")
    edits = {}
    for i, r, a, b, na, nb, rule in moved:
        key = f"{r.get(cs)} {r.get(cfilm, '') if cfilm else ''} {r.get(ctime, '') if ctime else ''}".strip()
        for col, old, new in ((cf, r[cf], na), (ct, r[ct], nb)) if ct != cf else ((cf, r[cf], na),):
            if _fmt(old, new) == old:
                continue
            ledger.append(dict(file=path, line=i + 2, key=key, column=col, before=old, after=_fmt(old, new),
                               rule=rule, film=r.get(cfilm, "") if cfilm else "", note=""))
            edits.setdefault(i + 2, {})[cols.index(col)] = _fmt(old, new)
    for i, r, why_ in left + amb:
        ledger.append(dict(file=path, line=i + 2, key=f"{r.get(cs)} {r.get(cf)}-{r.get(ct)}", column="", before="",
                           after="", rule="left", film=r.get(cfilm, "") if cfilm else "", note=why_))
    if write and edits:
        edit_fields(p, edits)
    return moved, left, amb


def _fmt(old, new):
    """The new value in the old one's style (whole metres stay whole)."""
    return f"{new:.0f}" if "." not in str(old) else f"{float(new):.1f}"


def field_spans(line):
    """(start, end) of each field of one CSV line, quotes included."""
    spans, i, n = [], 0, len(line)
    while True:
        j = i
        if j < n and line[j] == '"':
            j += 1
            while j < n:
                if line[j] == '"' and j + 1 < n and line[j + 1] == '"':
                    j += 2
                elif line[j] == '"':
                    j += 1
                    break
                else:
                    j += 1
        while j < n and line[j] not in ",\r\n":
            j += 1
        spans.append((i, j))
        if j < n and line[j] == ",":
            i = j + 1
        else:
            return spans


def edit_fields(p, edits):
    """Writes new values into fields of a CSV file in place ({line number: {column index: text}}): every other byte
    of the file stays as it was (ragged rows, quoting and line ends kept). Values must be plain numbers."""
    raw = p.read_bytes().decode("utf-8")
    lines = raw.split("\n")
    for ln, cols in edits.items():
        line = lines[ln - 1]
        sp = field_spans(line)
        for c in sorted(cols, reverse=True):
            a, b = sp[c]
            if '"' in line[a:b]:
                sys.exit(f"edit: {p.name} line {ln} column {c} is quoted: stop")
            line = line[:a] + cols[c] + line[b:]
        lines[ln - 1] = line
    p.write_bytes("\n".join(lines).encode("utf-8"))


def cmd_curves(a):
    cur = Curves(a.before)
    s = np.arange(0.0, 60800.0, 5.0)
    for film in fs.FILMS:
        d = np.array([cur.shadow(film, x) - x for x in s])
        mv = np.abs(d) > 1
        print(f"{film}: placement moved by more than 1 m over {mv.sum() * 5:.0f} m, more than 10 m over "
              f"{(np.abs(d) > 10).sum() * 5:.0f} m")
        i = 0
        while i < len(s):
            if mv[i]:
                j = i
                while j < len(s) and mv[j]:
                    j += 1
                k = i + int(np.argmax(np.abs(d[i:j])))
                print(f"    {s[i]:6.0f}-{s[j - 1]:6.0f} m: most {d[k]:+5.0f} m at {s[k]:.0f}")
                i = j
            else:
                i += 1


def pass_of(r):
    """The ledger entry's pass (note "pass N"; the first pass has no note prefix)."""
    m = re.match(r"pass (\d+)", r.get("note") or "")
    return int(m.group(1)) if m else 1


def _tag(rows, n):
    for r in rows:
        r["note"] = f"pass {n}" + (f": {r['note']}" if r.get("note") else "")
    return rows


def cmd_data(a):
    np_ = int(getattr(a, "pass_", 1) or 1)
    led_ = fs.read_csv(LEDGER) if LEDGER.exists() else []
    if np_ > 1:
        if any(pass_of(r) >= np_ for r in led_ if r["file"].startswith("data/")):
            sys.exit(f"data: the ledger already records pass {np_} (or later) of the data files; `undo` it first")
        if Path(a.before).resolve() == BEFORE.resolve():
            sys.exit("data: a later pass needs --before: the anchors as they stood when its slice began")
    elif not a.dry_run and LEDGER.exists() and any(r["file"].startswith("data/") for r in fs.read_csv(LEDGER)):
        sys.exit(f"data: {LEDGER.relative_to(ROOT)} already records a re-key of the data files; run `undo` first "
                 f"(the moves are relative: running twice would move the entries twice)")
    cur = Curves(a.before)
    idx = RowIndex(survey_moves(cur))
    ledger = []
    for spec in DATA:
        rekey_file(cur, idx, spec, not a.dry_run, a.list, ledger)
    for p, why in LEFT.items():
        print(f"{p}: left - {why}")
    if not a.dry_run and np_ > 1:
        fs.write_csv(LEDGER, LEDGER_COLS, led_ + _tag(ledger, np_))
        print(f"{LEDGER.relative_to(ROOT)}: {len(ledger)} data entries appended as pass {np_}")
    elif not a.dry_run:
        old = [r for r in fs.read_csv(LEDGER) if not r["file"].startswith("data/")] if LEDGER.exists() else []
        fs.write_csv(LEDGER, LEDGER_COLS, ledger + old)
        print(f"{LEDGER.relative_to(ROOT)}: {len(ledger)} data entries")
    else:
        print("data --dry-run: nothing written")


# Config entries that carry a film's station: data/film_rekey_t108_config.csv (file, line, path, film, mode, side,
# anchor_text, stations, why; the inventory is in docs/film-anchors-applied.md). mode `place`: the station was read
# from the film through the alignment, it moves as the film's placement (rule 2); mode `rows`: it matches survey rows
# by their stations, it moves only as such a row moved (rule 1; no row end there = kept). Only the listed numbers
# change, in place on their line.


def cmd_config(a):
    np_ = int(getattr(a, "pass_", 1) or 1)
    if np_ > 1:
        if LEDGER.exists() and any(pass_of(r) >= np_ for r in fs.read_csv(LEDGER) if not r["file"].startswith("data/")):
            sys.exit(f"config: the ledger already records pass {np_} (or later) of the config; `undo` it first")
    elif not a.dry_run and LEDGER.exists() and any(not r["file"].startswith("data/") for r in fs.read_csv(LEDGER)):
        sys.exit(f"config: {LEDGER.relative_to(ROOT)} already records a re-key of the config; run `undo` first")
    cur = Curves(a.before)
    idx = RowIndex(survey_moves(cur))
    spec = fs.read_csv(ROOT / (getattr(a, "spec", None) or "data/film_rekey_t108_config.csv"))
    ledger = [r for r in fs.read_csv(LEDGER)] if LEDGER.exists() else []
    keep_ = [r for r in ledger if not r["file"].startswith("data/")] if np_ > 1 else []
    ledger = [r for r in ledger if r["file"].startswith("data/")]
    n0_ = len(ledger)
    files = {}
    for e in spec:
        if e["mode"] == "left":      # listed in the inventory, left with its reason
            print(f"{e['file']}:{e['line']} {e['path']}: left - {e.get('why', '')}")
            continue
        p = ROOT / e["file"]
        if p not in files:
            files[p] = p.read_bytes().decode("utf-8").split("\n")
        lines = files[p]
        i = int(e["line"]) - 1
        line = lines[i]
        if e["anchor_text"] not in line:
            sys.exit(f"config: {e['file']}:{e['line']} does not hold '{e['anchor_text']}' (the file changed): stop")
        news = []
        toks = [x.strip() for x in e["stations"].split(";") if x.strip()]
        pair = []
        if e["mode"] == "rows" and len(toks) == 2:     # the key is one row's two ends: that row's move
            pair = sorted({(round(x[2]), round(x[3])) for x in idx.pair(float(toks[0]), float(toks[1]), e.get("side") or "")
                           if x[0] == e["film"]})
        if len(pair) == 1:
            toks_done = [(toks[0], round(float(toks[0]) + pair[0][0]), "1 row (both ends)"),
                         (toks[1], round(float(toks[1]) + pair[0][1]), "1 row (both ends)")]
        else:
            toks_done = None
        for tok in ([] if toks_done else toks):
            note = ""
            s = float(tok)
            side = e.get("side") or ""
            if e["mode"] == "rows":      # strict: only a survey row's end moves it
                d, rule, note = end_move(cur, idx, s, side, [e["film"]])
                if d is None:
                    d, rule = 0.0, f"no row end ({note or 'none'})"
            else:
                d, rule = cur.shadow(e["film"], s) - s, "2 film"
            n = round(s + d)
            news.append((tok, n, rule))
            if d == 0 and note:
                print(f"    {tok}: kept, {rule}")
        news += toks_done or []
        new_line = swap_numbers(line, [(tok, str(n)) for tok, n, _ in news], f"{e['file']}:{e['line']}")
        moved = [(t, n) for t, n, _ in news if str(n) != t]
        print(f"{e['file']}:{e['line']} {e['path']} ({e['film']}, {e['mode']}): "
              + (", ".join(f"{t} -> {n}" for t, n in moved) if moved else "nothing moves"))
        for t, n, rule in news:
            if str(n) != t:
                ledger.append(dict(file=e["file"], line=e["line"], key=e["path"], column=e["anchor_text"], before=t,
                                   after=str(n), rule=rule, film=e["film"], note=e.get("why", "")))
        lines[i] = new_line
    if a.dry_run:
        print("config --dry-run: nothing written")
        return
    for p, lines in files.items():
        p.write_bytes("\n".join(lines).encode("utf-8"))
    if np_ > 1:      # the data entries, the config entries of the earlier passes, then this pass's
        ledger = ledger[:n0_] + keep_ + _tag(ledger[n0_:], np_)
    fs.write_csv(LEDGER, LEDGER_COLS, ledger)
    print(f"{LEDGER.relative_to(ROOT)}: {sum(1 for r in ledger if not r['file'].startswith('data/'))} config entries")


def swap_numbers(line, pairs, where):
    """Replaces numbers in one line by position: pairs (old, new) in their left-to-right order, each found after the
    one before it, all spans found first and then rebuilt (so 12299 -> 12306 and 12306 -> 12315 on one line do not
    run into each other)."""
    spans, pos = [], 0
    for old, new in pairs:
        m = re.compile(rf"(?<![0-9.]){re.escape(old)}(?![0-9])").search(line, pos)
        if not m:
            sys.exit(f"{where}: {old} not found after column {pos}: stop")
        spans.append((m.start(), m.end(), new))
        pos = m.end()
    for a_, b_, new in reversed(spans):
        line = line[:a_] + new + line[b_:]
    return line


def after_text(column, pairs):
    """The ledger's `column` text of one config line (its stations as they were) with every (before, after) pair of
    that line applied: the text the re-keyed line holds."""
    return swap_numbers(column, pairs, "ledger column")


def locate_line(lines, hint, text, where):
    """Index of the line holding `text`: the ledger's own line if it still does, else the nearest line that does
    (lines above it were added or removed since the re-key). Stops if no line holds it."""
    if 0 <= hint < len(lines) and text in lines[hint]:
        return hint
    hits = [k for k, ln in enumerate(lines) if text in ln]
    if not hits:
        sys.exit(f"{where}: no line holds '{text}' (ledger line {hint + 1}): stop")
    return min(hits, key=lambda k: abs(k - hint))


def cmd_undo(a):
    """Puts every ledger move back, the last pass first: data rows by line and column, config numbers by line."""
    led = fs.read_csv(LEDGER)
    passes = sorted({pass_of(r) for r in led}, reverse=True)
    if len(passes) > 1:
        if a.dry_run:
            print(f"undo --dry-run: {len(passes)} passes; only the last (pass {passes[0]}) is checked against the files")
            return _undo_one(a, led, [r for r in led if pass_of(r) == passes[0]], last=False)
        for n in passes:
            led = fs.read_csv(LEDGER)
            _undo_one(a, led, [r for r in led if pass_of(r) == n], last=(n == passes[-1]))
        return
    _undo_one(a, led, led, last=True)


def _undo_one(a, full, led, last=True):
    """Undo the entries `led` (one pass) of the ledger `full`; the ledger keeps the rest (and is removed when nothing
    is left)."""
    by = {}
    part = getattr(a, "part", "all")
    keep = [r for r in led if part == "data" and not r["file"].startswith("data/")
            or part == "config" and r["file"].startswith("data/")]
    for r in led:
        if r in keep:
            continue
        if r["rule"] != "left" and r["before"] != "":
            by.setdefault(r["file"], []).append(r)
    for f, rs in by.items():
        p = ROOT / f
        if f.startswith("data/"):
            text = p.read_text(encoding="utf-8")
            rows = list(csv.DictReader(text.splitlines(True)))
            cols = list(rows[0].keys())
            edits = {}
            for r in rs:
                row = rows[int(r["line"]) - 2]
                if row[r["column"]] != r["after"]:
                    sys.exit(f"undo: {f} line {r['line']} {r['column']} is {row[r['column']]}, not {r['after']}: stop")
                edits.setdefault(int(r["line"]), {})[cols.index(r["column"])] = r["before"]
            if not a.dry_run:
                edit_fields(p, edits)
        else:
            lines = p.read_bytes().decode("utf-8").split("\n")
            per, col = {}, {}
            for r in rs:
                per.setdefault(int(r["line"]) - 1, []).append((r["after"], r["before"]))
                col[int(r["line"]) - 1] = r["column"]
            for i, pairs in per.items():
                # the ledger's line number is a hint: the config files are edited every day and lines move
                i = locate_line(lines, i, after_text(col[i], [(b_, a_) for a_, b_ in pairs]), f"undo {f}")
                lines[i] = swap_numbers(lines[i], pairs, f"undo {f}:{i + 1}")
            if not a.dry_run:
                p.write_bytes("\n".join(lines).encode("utf-8"))
        print(f"undo {f}: {len(rs)} values" + (" (dry run)" if a.dry_run else ""))
    if not a.dry_run:
        keep = keep + [r for r in full if not any(r is x for x in led)]
        if keep:
            fs.write_csv(LEDGER, LEDGER_COLS, keep)
            print(f"{LEDGER.relative_to(ROOT)}: {len(keep)} entries kept ({'config' if part == 'data' else 'data'})")
        else:
            LEDGER.unlink()
            print(f"{LEDGER.relative_to(ROOT)} removed")


# For `prove`: which rows a window entry selects (path keyword -> file, how): exact = both ends within 0.5 m (the
# mouth_fixes keys); overlap = any overlap on the side; mid = the row's middle inside (+- tol).
PROVE = (("mouth_fixes key (edge)", "data/roadside_survey.csv", "exact"),
         ("mouth_fixes key", "data/raceday_survey.csv", "exact"),
         ("audit.skip", "data/race_dressing_audit.csv", "mid"),
         ("survey_barriers.clip", "data/raceday_survey.csv", "overlap"),
         ("setback_fixes", "data/roadside_survey.csv", "overlap"),
         ("survey_opening_drops", "data/roadside_survey.csv", "mid3"),
         ("survey_edge_fixes", "data/roadside_survey.csv", "overlap"),
         ("seated rows", "data/raceday_survey.csv", "overlap"))


def _git_rows(rev, path):
    import subprocess
    out = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout
    return list(csv.DictReader(out.decode("utf-8").splitlines(True)))


def _select(rows, side, film, a, b, how):
    out = set()
    for r in rows:
        s0, s1 = num(r.get("station_from_m")), num(r.get("station_to_m"))
        if s0 is None or (side and r.get("side") not in (side, "B")) or (film and r.get("film", film) != film):
            continue
        m = (s0 + s1) / 2
        ok = {"exact": abs(s0 - a) <= 0.5 and abs(s1 - b) <= 0.5, "overlap": s0 < b and s1 > a,
              "mid": a <= m <= b, "mid3": abs(m - a) <= 3.0}[how]
        if ok:
            out.add((r.get("film"), r.get("t_from_s") or r.get("t_s"), r.get("side"), r.get("kind"), r.get("value") or r.get("what", "")[:30]))
    return out


def cmd_prove(a):
    """Every config window or key of the ledger: the rows it selected before (git `--base`) and after (the files as
    they stand). The sets must be the same."""
    spec = {(e["file"], e["line"]): e for e in fs.read_csv(ROOT / "data/film_rekey_t108_config.csv")}
    led = [r for r in fs.read_csv(LEDGER) if not r["file"].startswith("data/")]
    bad = 0
    for (f, ln), e in spec.items():
        rule = next(((k, path, how) for k, path, how in PROVE if k in e["path"]), None)
        if not rule:
            continue
        toks = [x.strip() for x in e["stations"].split(";") if x.strip()]
        new = {r["before"]: r["after"] for r in led if r["file"] == f and r["line"] == ln}
        a0, b0 = float(toks[0]), float(toks[-1])
        a1, b1 = float(new.get(toks[0], toks[0])), float(new.get(toks[-1], toks[-1]))
        line = (ROOT / f).read_bytes().decode("utf-8").split("\n")[int(ln) - 1]
        nums = [m.group(0) for m in re.finditer(r"(?<![0-9.])[0-9]+(?![0-9])", line)]
        want = [str(int(a1)), str(int(b1))] if len(toks) == 2 else [str(int(a1))]
        if want != [x for x in nums if x in want][:len(want)]:
            print(f"LINE: {f}:{ln} does not hold {want} in order: {line.strip()[:120]}")
            bad += 1
        side = e.get("side") or ""
        before = _select(_git_rows(a.base, rule[1]), side, e["film"], a0, b0, rule[2])
        after = _select(fs.read_csv(ROOT / rule[1]), side, e["film"], a1, b1, rule[2])
        same = before == after
        bad += not same
        print(f"{'same' if same else 'DIFFERENT'}: {f}:{ln} {e['path']} {a0:.0f}-{b0:.0f} -> {a1:.0f}-{b1:.0f} "
              f"({rule[1]}, {rule[2]}): {len(before)} rows before, {len(after)} after")
        for x in sorted(before ^ after, key=str):
            print(f"    {'only before' if x in before else 'only after'}: {x}")
    print(f"prove: {bad} entries select other rows than before")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["curves", "data", "config", "undo", "prove"])
    ap.add_argument("--base", default="HEAD", help="prove: the commit before the change")
    ap.add_argument("--part", choices=["all", "data", "config"], default="all", help="undo: only the data or the config")
    ap.add_argument("--before", default=str(BEFORE), help="the anchors before the change")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list", type=int, default=0)
    ap.add_argument("--pass", dest="pass_", type=int, default=1, help="data/config: a later slice's pass (appended)")
    ap.add_argument("--spec", default=None, help="config: the config spec (default data/film_rekey_t108_config.csv)")
    a = ap.parse_args()
    {"curves": cmd_curves, "data": cmd_data, "config": cmd_config, "undo": cmd_undo, "prove": cmd_prove}[a.cmd](a)


if __name__ == "__main__":
    main()
