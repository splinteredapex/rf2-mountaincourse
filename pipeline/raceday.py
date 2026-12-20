"""Race day as the onboard films show it: data/raceday_survey.csv (tools/film_survey.py ingest; docs/crowds.md).

One row per run of the same thing on one side, placed from its film time by the one alignment model. Kinds:
    people     value density@place, continuous on both sides: none / few / group / crowd / unclear
    marshal    marshals (orange tabards), post, hut, medic, police
    barrier    typed race barriers, continuous: none, red_white_blocks, air_fence, straw_bales, padding, tyre_stack,
               sheeted_fence, boards, crowd_barrier_yellow, crowd_barrier_grey, tape, banner, unclear
    flag       flagpole, bunting, feather_flag, marshal_flag
    furniture  tv_tower, camera_platform, scaffold, stand, van, cars, tent, campsite, portaloo, big_screen ...

The generators (pipeline/crowds.py, pipeline/dressing.py) place people, marshals and race furniture from these rows
first and fall back on their rules only where no film covers a 10 m cell, as the edges do (CLAUDE.md, Chris 11 Dec).
Everything read here is SEEN (film and time on every row); what the generators add to it (head counts within a
density class, exact offsets, race-day density at published spots) is ESTIMATED and logged as such.

Which row speaks for a cell: the 2023 film at high then med confidence, then the 2025 film at high then med. For
people the two films are joined (the denser of the two, since the 2023 lap is a quieter session than race day); a
low-confidence sighting never places anybody on its own, and a low-confidence `none` still counts as covered (weak
evidence of absence beats a rule).
"""
from __future__ import annotations
import csv
import re
from pathlib import Path

import numpy as np

CELL = 10.0
# Race-day sources: the 2023 and 2025 race films only. The 2022 road-car film (video_car2022) is never one: its race
# kit is April 2022 pre-TT dressing (docs/film-2022-car.md rule 2) and data/raceday_survey.csv has no rows of it;
# a row of it here would rank 0 and be dropped (rows_ below).
RANK = {("video_2023", "high"): 4, ("video_2023", "med"): 3, ("video_harrison", "high"): 2, ("video_harrison", "med"): 1}
NOT_RACEDAY = {"video_car2022"}
DENSITY = {"none": 0, "few": 1, "group": 2, "crowd": 3}
# people per 10 m of one side for each class (the survey's classes are per 20 m frame step: few 1-3, group 4-10,
# crowd over 10); the middle of each class, ESTIMATED within it
PER10 = {0: 0.0, 1: 1.0, 2: 3.5, 3: 9.0}
# barrier value -> (layer, class). Two layers can stand at one cell: `safety` at the road (padding in front of what
# a rider would hit) and `crowd` (what holds spectators back). Classes are what tools/raceday_check.py scores.
BARRIER = {
    "red_white_blocks": ("safety", "blocks"), "air_fence": ("safety", "air"), "straw_bales": ("safety", "bales"),
    "padding": ("safety", "padding"), "tyre_stack": ("safety", "tyres"),
    "sheeted_fence": ("crowd", "fence"), "boards": ("crowd", "boards"), "banner": ("crowd", "boards"),
    "crowd_barrier_yellow": ("crowd", "panels"), "crowd_barrier_grey": ("crowd", "panels"), "tape": ("crowd", "tape"),
    # T-105: segmented plastic water-filled blocks (mouth_fixes `to_value` / `add` rows; race_day.models.water_blocks)
    "water_blocks": ("safety", "blocks"),
}
# survey place -> the crowd layout kind of config/crowds.yaml `kinds`
PLACE_KIND = {"verge": "bank", "pavement": "pavement", "bank_top": "hedge_top", "wall": "perch", "garden": "field",
              "behind_barrier": "pavement", "grandstand": "bank", "field": "field", "building": "pub",
              "junction": "pavement", "hillside": "hillside", "": "bank"}
BACK_M = {"0": 0.3, "1": 1.0, "2": 2.0, "3": 3.5, "3-5": 4.0, "5+": 7.0, "": 2.0}


def head_count(notes, default=None):
    m = re.search(r"(?:about|approx\.?|around|~|some)?\s*(\d+)(?:\s*-\s*(\d+))?", notes or "")
    if not m:
        return default
    a = int(m.group(1))
    return (a + int(m.group(2))) // 2 if m.group(2) else a


_NUM = re.compile(r"(\d+)(?:\s*(?:-|to)\s*(\d+))?")
_NOT_PEOPLE = re.compile(r"\s*(?:m\b|s\b|%|rows?\b|cars?\b|vans?\b|campers?\b|motor ?bikes?\b|bikes?\b|flags?\b|"
                         r"marshals?\b|tents?\b|portaloos?\b|per\b|deep\b)")


def heads_per10(notes, length_m, frame_m=20.0):
    """People per 10 m of one side that a survey row's notes count, or None where they give no count (14 Dec, review-
    v0.22.0 item 2: the density class's middle, PER10, stood about 2.8 times the heads the films show at Crosby, Cronk-y-
    Voddy and Sulby). "about 12 per 20 m" and "1-3 per frame" (a frame step is about 20 m) are densities; "every 20-40
    m" spreads the count over that spacing; otherwise the numbers are summed ("1 standing, 5-6 sitting, 3 standing" is
    about 10; a range counts its middle; "about 50 standing, several rows" is 50) over the row's length (at least a
    frame). Stations (4+ digits), distances, rows and counts of cars, bikes, marshals and the like are not people.
    SEEN: the counts in the notes; ESTIMATED: what a range or "a few" means."""
    t = (notes or "").lower()
    if not t:
        return None
    per = re.search(r"(?:per|every)\s*(\d+)(?:\s*-\s*(\d+))?\s*m\b", t)
    span = None
    if per:
        span = (float(per.group(1)) + float(per.group(2) or per.group(1))) / 2.0
        t = t[:per.start()] + t[per.end():]
    elif "per frame" in t:
        span = frame_m
        t = t.replace("per frame", "")
    n = 0.0
    for m in _NUM.finditer(t):
        a = m.group(1)
        if len(a) >= 4 or _NOT_PEOPLE.match(t, m.end()):
            continue
        if t[max(0, m.start() - 3):m.start()].strip() in ("at", "of"):
            continue
        n += (float(a) + float(m.group(2) or a)) / 2.0
    if n <= 0:
        if re.search(r"\b(?:a few|several|some|pairs?|couple)\b", t):
            n = 3.0
        elif re.search(r"\b(?:single|one|a person|a man|a woman|someone)\b", t):
            n = 1.0
        else:
            return None
    return 10.0 * n / (span if span else max(float(length_m), frame_m))


def overlap(r, c):
    """Metres of the 10 m cell c a survey row covers (a point row: the whole cell)."""
    if r["b"] <= r["a"]:
        return CELL
    return max(0.0, min(r["b"], (c + 1) * CELL) - max(r["a"], c * CELL))


_CS = []


def cell_share():
    """config/crowds.yaml film.cell_share (fix32, 15 Dec): {min_m, none_min_m} when on, else None. Off = as 0.31: every
    cell a people row touches (its end cell too) takes the densest sighting, and a "nobody" row never wins one."""
    if not _CS:
        import yaml
        p = Path(__file__).resolve().parents[1] / "config/crowds.yaml"
        c = ((yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("film") or {}).get("cell_share") or {} if p.exists() else {}
        _CS.append({"min_m": float(c.get("min_m", 2.0)), "none_min_m": float(c.get("none_min_m", 5.0)),
                    "short_row_keeps": c.get("short_row_keeps")}
                   if c.get("enabled", False) else None)
    return _CS[0]


_MF = []


def mouth_fixes():
    """config/dressing.yaml race_day.mouth_fixes (T-056, 18 Dec): the race-day rows at the six opened junctions
    corrected against the 2023 onboard. {} when off (the rows as surveyed, as 0.37.0)."""
    if not _MF:
        import yaml
        p = Path(__file__).resolve().parents[1] / "config/dressing.yaml"
        c = ((yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("race_day") or {}).get("mouth_fixes") or {} \
            if p.exists() else {}
        c = c if c.get("enabled", False) else {}
        # T-105 (19 Dec): entries with `t105: true` (the four mouths drawn as the race film shows them) follow
        # race_day.mouth_fixes.t105; false = those entries left out, as 0.40.5
        if c and not c.get("t105", False):
            c = {**c, "rows": [e for e in c.get("rows") or [] if not e.get("t105")],
                 "add": [e for e in c.get("add") or [] if not e.get("t105")]}
        # slice 2 (19 Dec): entries with `t105_2: true` (the Gooseneck's bales, Keppel's water-filled blocks) follow
        # race_day.mouth_fixes.t105_2; false = left out, as 0.40.7
        if c and not c.get("t105_2", False):
            c = {**c, "rows": [e for e in c.get("rows") or [] if not e.get("t105_2")],
                 "add": [e for e in c.get("add") or [] if not e.get("t105_2")]}
        # T-105 slice 4 (19 Dec): race_day.slice4.bungalow on moves the entries `slice4_row_moves` names (keyed by the
        # entry's from_m, to_m and side) to new stations; false = as lap 0.40.15
        rd_ = ((yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("race_day") or {}) if p.exists() else {}
        if c and (rd_.get("slice4") or {}).get("bungalow", False):
            mv_ = rd_.get("slice4_row_moves") or []
            def _moved(e):
                for m in mv_:
                    if e.get("side") == m["side"] and abs(float(e.get("from_m", -1)) - float(m["from_m"])) <= 0.5 \
                            and abs(float(e.get("to_m", -1)) - float(m["to_m"])) <= 0.5:
                        return {**e, **{k: m[k] for k in ("to_from_m", "to_to_m") if k in m}}
                return e
            c = {**c, "rows": [_moved(e) for e in c.get("rows") or []]}
        # T-117 (20 Dec): race_day.t117.rows, corrections to film rows the films read again (appended at the end of
        # race_day, so no pinned line moves), join the fixes while race_day.t117.enabled is on; false = as lap 0.40.20
        t117_ = rd_.get("t117") or {}
        if c and t117_.get("enabled", False) and t117_.get("rows"):
            c = {**c, "rows": list(t117_["rows"]) + list(c.get("rows") or [])}
        # T-129 (20 Dec): race_day.t129.rows, the same for the QA of lap 0.40.20 (Gorse Lea's air fence ends where the
        # 2023 onboard shows it); false = as lap 0.40.21
        t129_ = rd_.get("t129") or {}
        if c and t129_.get("enabled", False) and t129_.get("rows"):
            c = {**c, "rows": list(t129_["rows"]) + list(c.get("rows") or [])}
        # T-137 (20 Dec): race_day.t137.rows and .add, the QA of lap 0.40.22 (Ginger Hall's boards and blocks where the
        # 2023 onboard has them, the Mountain Box's second copy dropped, Ballaugh's approach sheeting, the Ballacrye
        # scaffold); false = as lap 0.40.22
        t137_ = rd_.get("t137") or {}
        if c and t137_.get("enabled", False):
            c = {**c, "rows": list(t137_.get("rows") or []) + list(c.get("rows") or []),
                 "add": list(c.get("add") or []) + list(t137_.get("add") or [])}
        if c and not c.get("t105", False):
            pass
        elif c:                                         # on: a t105 entry speaks first for a row an older one also matches
            rs_ = c.get("rows") or []
            c = {**c, "rows": [e for e in rs_ if e.get("t105")] + [e for e in rs_ if not e.get("t105")]}
        _MF.append(c)
    c = _MF[0]
    if not c or not any(e.get("switch") or e.get("unless") for k in ("rows", "add") for e in c.get(k) or []):
        return c
    # an entry with `switch` (a config/course.yaml scenery key, T-037) acts only with that switch on, one with `unless`
    # only with it off; the build sets the switches (set_switches), default on
    on = lambda e: (not e.get("switch") or bool(_SW.get(e["switch"], True))) and \
        (not e.get("unless") or not bool(_SW.get(e["unless"], True)))
    return {**c, "rows": [e for e in c.get("rows") or [] if on(e)], "add": [e for e in c.get("add") or [] if on(e)]}


_SW = {}


def set_switches(scenery: dict):
    """The build's scenery switches, for mouth_fixes entries with a `switch` (T-037: nook_lane)."""
    _SW.clear()
    _SW.update(scenery or {})


def _num(v):
    return f"{float(v):g}"


def apply_row_fixes(rows, fixes):
    """Corrections to survey rows (dicts with the CSV's columns), as config/dressing.yaml race_day.mouth_fixes:
    `rows` entries match one row by film, side, value and its surveyed stations (+-0.5 m) and give new stations
    (`to_from_m`, `to_to_m`), a set-back or notes, or `drop: true`; `add` entries are new rows (CSV columns, SEEN
    with film and time). Returns (rows, matched count); an entry that matches no row is left out of the count."""
    out, hit = [], 0
    ents = [e for e in (fixes or {}).get("rows") or [] if e.get("enabled", True)]
    for r in rows:
        e = next((e for e in ents if e["film"] == r.get("film") and e["side"] == r.get("side")
                  and e["value"] == r.get("value") and r.get("kind", "barrier") == e.get("kind", "barrier")
                  and abs(float(e["from_m"]) - float(r["station_from_m"])) <= 0.5
                  and abs(float(e["to_m"]) - float(r["station_to_m"])) <= 0.5), None)
        if e is None:
            out.append(r)
            continue
        hit += 1
        if e.get("drop", False):
            continue
        r = dict(r)
        if "to_from_m" in e:
            r["station_from_m"] = _num(e["to_from_m"])
        if "to_to_m" in e:
            r["station_to_m"] = _num(e["to_to_m"])
        if "to_value" in e:                             # T-105: the row is another kind than surveyed (a frame shows it)
            import street_furniture as sf_              # ... with its model on (to_value_model: race_day.models.<name>)
            if not e.get("to_value_model") or sf_.race_models().get(e["to_value_model"], False):
                r["value"] = str(e["to_value"])
        for k in ("setback", "notes", "height"):
            if k in e:
                r[k] = str(e[k])
        out.append(r)
    for a in (fixes or {}).get("add") or []:
        if not a.get("enabled", True):
            continue
        out.append({"station_from_m": _num(a["from_m"]), "station_to_m": _num(a["to_m"]), "side": a["side"],
                    "kind": a.get("kind", "barrier"), "value": a["value"], "height": str(a.get("height", "")),
                    "setback": str(a.get("setback", "")), "notes": a.get("notes", ""), "confidence": a.get("confidence", "high"),
                    "film": a.get("film", "video_2023"), "t_from_s": _num(a.get("t_s", 0)), "t_to_s": _num(a.get("t_s", 0)),
                    "placed": "fix"})
    return out, hit


class RaceDay:
    def __init__(self, root: Path, fixes=None):
        """fixes: race_day.mouth_fixes to apply (None: read config/dressing.yaml; {}: none)."""
        self.path = Path(root) / "data/raceday_survey.csv"
        self.rows = []
        self.fixed = 0
        if self.path.exists():
            raw = list(csv.DictReader(self.path.open(encoding="utf-8")))
            raw, self.fixed = apply_row_fixes(raw, mouth_fixes() if fixes is None else fixes)
            for r in raw:
                if r.get("film") in NOT_RACEDAY:
                    continue
                try:
                    a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                except (TypeError, ValueError):
                    continue
                r["a"], r["b"] = a, b
                r["q"] = RANK.get((r["film"], r["confidence"]), 0)
                r["src"] = f"seen ({r['film'].replace('video_', 'film ').replace('harrison', '2025')} {float(r['t_from_s']):.0f} s)"
                self.rows.append(r)
        self.ok = bool(self.rows)
        self._people = None

    @staticmethod
    def cells(r):
        return range(int(r["a"] // CELL), int(r["b"] // CELL) + 1)

    @staticmethod
    def sides(r):
        return ("L", "R") if r["side"] == "B" else (r["side"],)

    # ................................................................ people
    def people(self):
        """(side, cell) -> dict(den 0..3, place, back, src, low): the films joined. Cells with no row, or only
        `unclear`, are absent: no film covers them and the generator's rule stands there. `low`: the densest
        low-confidence sighting (not placed on its own; a published spot there may use it)."""
        if self._people is not None:
            return self._people
        out = {}
        cs = cell_share()
        for r in self.rows:
            if r["kind"] != "people":
                continue
            den, _, place = r["value"].partition("@")
            if den not in DENSITY:
                continue
            d = DENSITY[den]
            for sd in self.sides(r):
                for c in self.cells(r):
                    ov = overlap(r, c)
                    if cs and ov < cs["min_m"] and r["b"] - r["a"] >= cs["min_m"]:
                        continue                # crowds.yaml film.cell_share: the row only grazes this cell
                    e = out.setdefault((sd, c), dict(den=0, place="", back="", src="", low=0, q=0, films=set()))
                    e["films"].add(r["film"])
                    if cs and not d and r["q"]:
                        nb = e.setdefault("_none", {})
                        nb[r["film"]] = max(nb.get(r["film"], (0.0, 0)), (ov, r["q"]))
                    if d and not r["q"]:
                        e["low"] = max(e["low"], d)
                    elif d and cs:
                        e.setdefault("_seen", []).append((d, r["q"], ov, r["film"], place, r["setback"], r["src"], r["b"] - r["a"]))
                    elif d and (d, r["q"]) > (e["den"], e["q"]):
                        e.update(den=d, place=place, back=r["setback"], src=r["src"], q=r["q"])
        if cs:
            # the densest sighting a "nobody" row of the same film (med/high) does not outweigh in the cell: that film
            # saw nobody over none_min_m or more of the 10 m and over more of it than the sighting (as much, at as good
            # a confidence: a tie goes to the nobody) (Union Mills 4,190 R:
            # 2023 "none" 3,858-4,195 high lost cell 419 to a 2023 group row starting at 4,195). Another film's sighting
            # still counts (race days differ).
            for e in out.values():
                nb = e.pop("_none", {})
                best = None
                for d, q, ov, film, place, back, src, len_ in e.pop("_seen", []):
                    n_ov, n_q = nb.get(film, (0.0, 0))
                    # short_row_keeps (fix pass 0.33, Ballaugh 28,125-28,131 L: "about 5 seated on bench behind low stone
                    # wall", 2023 578.7 s, high): a short sighting with most of its own length in this cell (5 of its 6 m)
                    # keeps the cell on a tie with the nobody row it meets; a tie went to the nobody and the film's five
                    # were lost. A long row grazing the cell (Union Mills 4,195 R) still loses it. None = as 0.32.0
                    keep_ = cs.get("short_row_keeps") is not None and len_ > 0 and ov >= float(cs["short_row_keeps"]) * len_
                    if n_ov >= cs["none_min_m"] and (n_ov > ov or (n_ov == ov and n_q >= q and not keep_)):
                        e["overruled"] = True
                        continue
                    if best is None or (d, q) > best[:2]:
                        best = (d, q, place, back, src)
                if best is not None:
                    e.update(den=best[0], q=best[1], place=best[2], back=best[3], src=best[4])
        self._people = out
        return out

    def film_heads(self, notes=True, fixes=None, note_first=False):
        """(side, cell) -> (people per 10 m, row id): the heads the films show in each 10 m cell of a side (crowds.yaml
        film.cap). Of the med and high rows that saw people there, the one with the most heads per 10 m speaks for the
        cell (the denser film, as people() does); its count comes from its notes (heads_per10), or the middle of its
        density class (PER10) where the notes give none. The row id ties the cells of one surveyed stretch together, so
        the generator can hold the whole stretch to a multiple of what the film saw."""
        out = {}
        for k, r in enumerate(self.rows):
            if r["kind"] != "people" or not r["q"]:
                continue
            den = DENSITY.get(r["value"].partition("@")[0], 0)
            if not den:
                continue
            h = heads_per10(r.get("notes", ""), r["b"] - r["a"]) if notes else None
            counted = h is not None
            h = PER10[den] if h is None else h
            # crowds.yaml film.cap.heads_fixes: a reviewer's recount of a frame replaces the note's count for the rows it
            # covers (side, stations and, where given, film), as heads over the fix's length. note_first (film.cap.
            # note_count_first, 0.35.0, review-v0.34.0 finding 8): where the row's own note gives a count, the note
            # speaks and a fix applies only if it says `over_note: true` (the start wall 30-69 L: the note's "about 30"
            # against the fix's 100, which put 101 people where the 2023 row counts about 30)
            for fx in fixes or []:
                if note_first and counted and not fx.get("over_note", False):
                    continue
                if fx.get("enabled", True) and fx["side"] in (r["side"], "B") and fx.get("film", r["film"]) == r["film"] and \
                        float(fx["from_m"]) <= r["a"] + 1.0 and r["b"] - 1.0 <= float(fx["to_m"]):
                    h = 10.0 * float(fx["heads"]) / max(float(fx["to_m"]) - float(fx["from_m"]), 1.0)
            for sd in self.sides(r):
                for c in self.cells(r):
                    if h > out.get((sd, c), (-1.0, None))[0]:
                        out[(sd, c)] = (h, k)
        return out

    def people_arrays(self, st):
        """Per station index and side (0 = L, 1 = R): covered, density class, low-confidence class."""
        pp = self.people()
        cell = (np.asarray(st) // CELL).astype(int)
        n = len(cell)
        cov, den, low = np.zeros((n, 2), bool), np.zeros((n, 2), int), np.zeros((n, 2), int)
        for col, sd in enumerate("LR"):
            for c in np.unique(cell):
                e = pp.get((sd, int(c)))
                if e is None:
                    continue
                k = cell == c
                cov[k, col], den[k, col], low[k, col] = True, e["den"], e["low"]
        return cov, den, low

    # ................................................................ barriers
    def barrier_rows(self):
        """Typed barrier rows for the generator: (q, a, b, side, value, layer, class, height, setback, notes, src).
        `none` rows come too (layer None): they claim their cells against lower-ranked sightings and rules."""
        out = []
        for r in self.rows:
            if r["kind"] != "barrier" or not r["q"]:
                continue
            if r["value"] == "none":
                out.append((r["q"], r["a"], r["b"], r["side"], "none", None, None, "", "", r["notes"], r["src"]))
            elif r["value"] in BARRIER:
                lay, cls = BARRIER[r["value"]]
                out.append((r["q"], r["a"], r["b"], r["side"], r["value"], lay, cls, r["height"], r["setback"], r["notes"], r["src"]))
        return out

    def barrier_cells(self):
        """(side, cell) -> set of classes seen (med or high confidence), {} where the film saw none; absent = not
        covered. For the rules the films overrule and for tools/raceday_check.py."""
        out = {}
        for r in self.rows:
            if r["kind"] != "barrier" or r["value"] == "unclear":
                continue
            for sd in self.sides(r):
                for c in self.cells(r):
                    e = out.setdefault((sd, c), set())
                    if r["value"] in BARRIER and r["q"]:
                        e.add(BARRIER[r["value"]][1])
        return out

    def weak_empty(self, pattern, film="video_harrison"):
        """(side, cell) where the race-day film's `people` rows over the cell all carry a caveat matching `pattern`
        ("side partly out of frame in leans", "camera rolled", blur, fairing reflections): there it did not really see
        the verge, so its "nobody" is weak (config/crowds.yaml film.weak_empty; review-v0.29.0 finding 3, card 1)."""
        rx = re.compile(pattern, re.I)
        seen = {}
        for r in self.rows:
            if r["kind"] != "people" or r["film"] != film:
                continue
            w = bool(rx.search(r.get("notes") or ""))
            for sd in self.sides(r):
                for c in self.cells(r):
                    seen[(sd, c)] = seen.get((sd, c), True) and w
        return {k for k, w in seen.items() if w}

    def sure_empty(self, confidence=("high",), films=("video_2023", "video_harrison"), weak=None):
        """(side, cell) where every film in `films` has a `people` row over the cell and every such row of those films
        is `none` at a confidence in `confidence` (config/crowds.yaml film.sure_empty; review-v0.31.0 finding 8, card 1:
        Brandish approach right, 2023 55,670-57,642 R and 2025 55,441-56,761 R both "none" high, 45 rule people stood
        there). `weak`: cells to leave out (the race-day film's "nobody" carries a caveat, film.weak_empty). An
        `unclear` or low row, or any sighting, keeps the cell out."""
        seen = {}
        for r in self.rows:
            if r["kind"] != "people" or r["film"] not in films:
                continue
            ok = r["value"].partition("@")[0] == "none" and r["confidence"] in confidence
            for sd in self.sides(r):
                for c in self.cells(r):
                    e = seen.setdefault((sd, c), {})
                    e[r["film"]] = e.get(r["film"], True) and ok
        out = {k for k, e in seen.items() if all(e.get(f_) for f_ in films)}
        return out - set(weak or ())

    def notes_cells(self, pattern, kind="people"):
        """(side, cell) where a med or high row of `kind` with people seen has notes matching `pattern` (config/crowds.yaml
        edges.support.wall_top: "2-3 seated on raised wall top behind steel railing", Handley's 2023 400 s)."""
        rx = re.compile(pattern, re.I)
        out = set()
        for r in self.rows:
            if r["kind"] == kind and r["q"] and not r["value"].startswith(("none", "unclear")) and rx.search(r.get("notes") or ""):
                for sd in self.sides(r):
                    out.update((sd, c) for c in self.cells(r))
        return out

    def clear_cells(self, extra=(), keep=()):
        """(side, cell) where both films confidently show no barrier (config/dressing.yaml race_day.boards_by_film;
        review-v0.29.0 finding 1, plan 3): each film has a barrier row over the cell, and every barrier row of either film
        there, whatever its confidence, is `none` at med or high confidence (an `unclear` or low row is weak evidence:
        the cell is kept). extra: [(from, to, side)] stretches a reviewer checked in the frames where one film is out of
        frame; keep: stretches whose `none` rows a frame contradicts. Printed rule boards are not drawn in these cells."""
        seen = {}
        for r in self.rows:
            if r["kind"] != "barrier":
                continue
            ok = r["value"] == "none" and r["confidence"] in ("med", "high")
            for sd in self.sides(r):
                for c in self.cells(r):
                    e = seen.setdefault((sd, c), {})
                    e[r["film"]] = e.get(r["film"], True) and ok
        out = {k for k, e in seen.items() if e.get("video_2023") and e.get("video_harrison")}
        for a, b, sd in extra:
            for s_ in ("L", "R") if sd == "B" else (sd,):
                out.update((s_, c) for c in range(int(min(a, b) // CELL), int(max(a, b) // CELL) + 1))
        for a, b, sd in keep:
            for s_ in ("L", "R") if sd == "B" else (sd,):
                out.difference_update((s_, c) for c in range(int(min(a, b) // CELL), int(max(a, b) // CELL) + 1))
        return out

    # ................................................................ points
    def points(self, kind, values=None, low=False):
        """Rows of one kind (med or high confidence unless low=True), the primary film first; a sighting of the same
        value within `dedupe` metres on the same side in the other film is the same thing (see near())."""
        rows = [r for r in self.rows if r["kind"] == kind and (values is None or r["value"] in values) and (low or r["q"])]
        rows.sort(key=lambda r: -r["q"])
        return rows

    def unique(self, kind, values=None, dedupe=40.0, low=False):
        out = []
        for r in self.points(kind, values, low):
            m = (r["a"] + r["b"]) / 2
            if any(o["side"] == r["side"] and o["value"] == r["value"] and o["film"] != r["film"] and
                   o["a"] - dedupe <= m <= o["b"] + dedupe for o in out):
                continue
            out.append(r)
        return out

    def near(self, kind, values, side, a, b, pad=0.0):
        return [r for r in self.rows if r["kind"] == kind and r["q"] and (values is None or r["value"] in values)
                and side in self.sides(r) and r["b"] >= a - pad and r["a"] <= b + pad]

    def covered(self, side, station):
        return (side, int(station // CELL)) in self.people()
