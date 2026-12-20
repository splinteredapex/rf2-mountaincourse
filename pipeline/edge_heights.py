"""Edges drawn too tall (T-128, 20 Dec 2026, edge lane): the QA of lap 0.40.20 (docs/reviews/qa-lap-v0.40.20.md, edge
action 1) found the roadside edge drawn too tall or too solid at 11 of 60 stations.

Measured lap-wide (tools/edge_height_audit.py on out/backup/build_lap_v0.40.20, the scenery meshes, 10 m cells per
side; docs/hedges.md "T-128"): of 53.6 km of side-cells with a film hedge, 33.3 km stand over 2 m. Of those:
    14.8 km  hedges_r2.tall_hedges (3.0 m) from the 2023 note's words tall / dense / overgrown / tunnel / thick
     3.3 km  the same rule fired by the word "trees" alone ("hedge and trees", "hedge, trees": trees in or behind the
             hedge, planted as trees by the note's T flag; the hedge itself was then drawn 3.0 m as well)
     6.0 km  class high with no word (the survey's open-ended "over 1.5 m" drawn 2.3-2.4 m)
     2.4 km  a height the note states (kept)
     6.8 km  other (a hedge drawn over a film row of another kind, the Manx forms)
and across the same 33.3 km, 8.7 km where every other film's row in the cell reads the edge lower (low or mid class,
a sod bank, open ground or a wire fence), 2.5 km of it where both other films do.
Sampled frames (work/edge_heights, private): the 2023 "tall/dense hedge and trees" rows mostly are tall in both
films (11,045, 14,320, 18,650: tunnels 3 m and more), so the words stay; the contested cells mostly are not (18,125 L,
27,765 L, 33,125 L: clipped hedges about 1.5 m in both films; 4,850 R: a verge, a wire fence and an open field).

Parts (config scenery.edge_heights_t128, each its own switch; `enabled: false` on the block or a part = lap 0.40.21):
    contested    a film hedge or hedge bank of class high with no stated height, where in at least `share` of the
                 run's cells every other film's row reads lower than high: drawn at `height_m` (the films' common
                 ground: "over 1.5 m" in one, low or mid in the others), not 2.3-3.0 m.
    clipped      a class-high hedge the note calls clipped, trimmed, neat or privet (and not tall, overgrown or a
                 tunnel), with no stated height: `height_m`
                 (a clipped roadside hedge is cut to 1.5-2 m; ESTIMATED from the sampled frames).
    trees_word   the word "trees" alone does not make a tall hedge (hedges_r2.tall_hedges): the class height stands.
    ivy_in_places  the wall ivy (hedgerow near tufts) at `share` of its rate where the note puts ivy only "in places".
    fixes        survey_edge_fixes-form entries read off both films at the QA's stations (16,800, 4,850, 21,740, ...),
                 after the config's own and T-122's (later claims win). SEEN and ESTIMATED per entry in the config.
None of these lowers an edge whose film row or a frame gives a height ("@h@" or a stated note height).
"""
import csv
import re
import zlib
from pathlib import Path

DEFAULTS = {
    "enabled": True,
    "contested": {"enabled": False, "height_m": 1.8, "share": 0.5, "vary": 0.08},
    "clipped": {"enabled": False, "height_m": 1.9, "match": r"\b(clipped|trimmed|neat|privet|cut)\b",
                "not_match": r"\btall|overgrown|tunnel|towering", "vary": 0.06},
    "trees_word": {"enabled": False},
    "fixes": {"enabled": False, "entries": []},
    "ivy_in_places": {"enabled": False, "share": 0.2,
                      "match": r"ivy in places|some ivy|patch(?:es|y) of ivy|ivy patches|a little ivy|occasional ivy"},
}
TALL_WORDS = r"\btall|overgrown|tunnel|\bdense|\bthick"
TREES_WORD = r"\btrees?\b"
OPEN_VALUES = ("open_grass", "open_moor", "pavement_only", "trees_no_boundary", "fence_post_wire", "railings", "armco")
NO_READING = ("unclear", "building_front", "barrier_temp")
# the films whose rows count as a reading (the ranks scenery._survey_edges gives any weight)
READ = {("video_2023", "high"), ("video_2023", "med"), ("video_2023", "low"), ("video_harrison", "high"),
        ("video_harrison", "med"), ("video_car2022", "high"), ("video_car2022", "med")}


def settings(c):
    """scenery.edge_heights_t128 over DEFAULTS, or None when the block is off or missing."""
    v = (c or {}).get("edge_heights_t128")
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


def ivy_share(c, note):
    """The share of the wall ivy rate (hedgerow near tufts) for a cell whose note puts ivy only in places (Ballahutchin
    4,726-4,898 L, "dry stone, ivy in places": drawn as curtains every metre or two; 2023 122.4-123.7 s and car2022
    322.4-326.4 s show bare rubble with a little ivy). 1.0 when off or the note does not say so."""
    p = part(c, "ivy_in_places")
    if p and re.search(p["match"], note or "", re.I):
        return float(p["share"])
    return 1.0


def level(value, hclass):
    """A row's reading as 0 (open, low), 1 (mid) or 2 (high); None for no reading of the edge's height."""
    if value in OPEN_VALUES:
        return 0
    if value in NO_READING:
        return None
    return {"low": 0, "mid": 1, "high": 2}.get(hclass or "", 1)


_READS: dict = {}


def cell_readings(path):
    """(side, 10 m cell) -> {film: highest level its edge rows there read} (cached per file)."""
    key = str(path)
    if key not in _READS:
        out = {}
        p = Path(path)
        if p.exists():
            for r in csv.DictReader(p.open(encoding="utf-8")):
                if r["kind"] != "edge" or (r["film"], r["confidence"]) not in READ:
                    continue
                lv = level(r["value"], r["height"])
                if lv is None:
                    continue
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                for side in ("L", "R") if r["side"] == "B" else (r["side"],):
                    for c10 in range(max(0, int(a // 10)), int(b // 10) + 1):
                        d = out.setdefault((side, c10), {})
                        d[r["film"]] = max(d.get(r["film"], -1), lv)
        _READS[key] = out
    return _READS[key]


def contested_share(path, side, cells, win_films):
    """Share of the run's cells where at least one other film reads the edge and every other film reads it lower than
    high (win_films: the film that won each cell)."""
    rd = cell_readings(path)
    n = hit = 0
    for c10, wf in zip(cells, win_films):
        n += 1
        others = {f: lv for f, lv in rd.get((side, int(c10)), {}).items() if f != wf}
        if others and max(others.values()) < 2:
            hit += 1
    return hit / n if n else 0.0


def _jit(vary, side, c10):
    if vary <= 0:
        return 1.0
    u = (zlib.crc32(f"t128|{side}|{int(c10)}".encode()) % 10000) / 9999.0
    return 1.0 + vary * (2.0 * u - 1.0)


def run_height(c, path, side, cells, win_films, value, hclass, note, top, h, stated, tall_r2, class_h, strip=None):
    """The height a film hedge run is drawn at under the parts that are on, or None to keep h.
    Returns (h, tag). Never raises a height; never touches a stated or frame height, a fix (win film None)."""
    if settings(c) is None or value not in ("hedge", "hedge_bank") or hclass != "high" or stated or "@" in (top or ""):
        return None
    if not cells or any(f is None for f in win_films):
        return None
    note = note or ""
    ct = part(c, "contested")
    if ct and contested_share(path, side, cells, win_films) >= float(ct.get("share", 0.5)):
        h2 = float(ct["height_m"]) * _jit(float(ct.get("vary", 0.0)), side, cells[0])
        if h2 < h:
            return h2, "contested"
    cl = part(c, "clipped")
    if cl and re.search(cl["match"], note, re.I) and not re.search(cl.get("not_match") or "$^", note, re.I):
        h2 = float(cl["height_m"]) * _jit(float(cl.get("vary", 0.0)), side, cells[0])
        if h2 < h:
            return h2, "clipped"
    tw = part(c, "trees_word")
    if tw and tall_r2:
        n_ = strip(note) if strip else note
        if re.search(TREES_WORD, n_, re.I) and not re.search(TALL_WORDS, n_, re.I) and class_h < h:
            return float(class_h), "trees_word"
    return None
