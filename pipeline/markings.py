"""Road paint: centre lines, edge lines, double whites, yellow lines, junction lines, hatching, arrows,
speed roundels, painted kerbs, the cycle lane and crossings.

Where each marking is comes from data/road_markings.csv (seen in the onboard films, by stretch) and from
the map (side-road mouths, speed limits, crossings). No film frame gave a measurable size, so every size
is the UK standard one (Traffic Signs Regulations and General Directions 2016, Schedule 11, by diagram
number in the comments). Settings: `markings` in config/track.yaml.

The paint is thin geometry a few millimetres above the road, split at every mesh row and column so it
follows the surface exactly. It goes in `RoadPaint_*` objects with the materials line_white, line_yellow,
line_green and line_black, which have their own grip in config/surfaces.yaml (paint is slippery when wet).
"""
from __future__ import annotations

import csv
import math
import re
from pathlib import Path

import numpy as np
import shapely
from scipy.ndimage import minimum_filter1d
from shapely.geometry import Point

DEFAULTS = dict(
    enabled=True,
    collide=True,                 # True: tyres run on the paint (own grip). False: visual only
    lift_m=0.008,                 # height above the road surface
    line_m=0.10,                  # width of centre and edge lines (TSRGD 100 mm)
    edge_inset_m=0.15,            # edge line this far inside the road edge
    yellow_inset_m=0.25,
    # T-101 (19 Dec 2026; docs/yellow-lines.md): off here, on in config/track.yaml (false there = the yellows of 0.40.4)
    yellow_side_dashes_are_kerb=False,   # white edge dashes logged inside yellow lines are the kerb's black-and-white paint
    yellow_tight=None,                   # {enabled, inset_m, beside_kerb_paint_m}: the yellows tight to the kerb
    yellow_junction_returns=None,        # {enabled, into_m, reach_m, radius_max_m}: carried round the kerb into side roads
    bend_radius_m=600,            # centre line: warning dashes within sight of a bend tighter than this
    lane_bend_radius_m=250,       # ... where the films show lane dashes, only for bends tighter than this
    bend_ahead_m=80,
    low_speed_mph=40,             # at or under this the shorter dash modules apply
    give_way_at_side_roads=True,  # double dashed line across every public side-road mouth (rule)
    give_way_half_width=True,     # ... on the approach (entry) half only, kerb to centre (TSM ch. 5, diagram 1003);
                                  # full width where data/give_way_width.csv says a film shows it. False: whole mouth
    give_way_centre_m=2.0,        # short centre line (100 mm) running back from a half-width line; 0 = none (ESTIMATED)
    deflection_arrows_by_rule=True,   # two arrows before each double white line, both directions (rule)
    speed_roundels=True,          # painted roundel where the mapped limit changes (rule)
    roundel_max_mph=50,
    roundel_min_zone_m=150,
    slow=[],                      # stations (m) for a SLOW word; none seen in the films
)

CENTRE = {"centre_lane_dashes": "lane", "centre_warning_dashes": "warning", "centre_double_solid": "double",
          "centre_double_white": "double", "centre_solid_broken": "solid_broken", "no_centre_line": "none",
          "hatched_centre": "hatch", "roundabout_approach": "warning",
          "hatching_turn_lane": "hatch",
          # from the paint survey (data/road_paint_survey.csv): as seen, no bend rule
          "survey_lane": "lane!", "survey_warning": "warning!", "centre_broken_solid": "broken_solid",
          "centre_zigzag": "zigzag",
          # T-081: the hatched strip that opens from the centre line to a splitter island at a junction and ends
          # square there (splitter), or starts square at the junction and closes again (splitter_rev)
          "splitter_centre": "splitter", "splitter_rev_centre": "splitter_rev"}
# T-071 third part: markings config keys drawn by Paint.ring_paint (paint placed round a landmark roundabout), each its
# own switch (`enabled`); config/track.yaml has them and what false restores
RING_PAINT_KEYS = ("governors_a18_give_way", "governors_nose")
SPLITTER_HALF_M = 0.65      # half the width of a splitter hatch at its square end, to the lines' centres (ESTIMATED:
                            # SEEN about 1.3 m between the lines, 2022 car film 3,187-3,189 s, 2023 onboard 1,210.3 s)


def survey_marking(r):
    """A paint-survey row (docs/paint-survey.md) in the vocabulary of data/road_markings.csv, or None.
    'unclear' rows give way to the older data; a low-confidence 'none' does not clear a line."""
    k, v, conf = r["kind"], r["value"], r.get("confidence", "")
    low = conf == "low"
    if k == "word":                                    # the text may be in the value or the notes
        return "word"
    if v in ("unclear", "worn", ""):
        return None
    if k == "arrow" and v == "none":                   # a row checked and found empty (Quarterbridge, 13 Dec)
        return None
    if k == "centre":
        return {"lane_dashes": "centre_lane_dashes" if low else "survey_lane",
                "lane_line": "survey_lane",
                "warning_dashes": "centre_warning_dashes" if low else "survey_warning",
                "double_solid": "centre_double_solid", "solid_L_broken_R": "centre_solid_broken",
                "broken_L_solid_R": "centre_broken_solid", "hatch": "hatched_centre",
                "none": None if low else "no_centre_line",
                "zigzag": "centre_zigzag"}.get(v)           # zebra / crossing zig-zags: drawn with the crossing, no dashes
    if k == "edge":
        return {"solid": "edge_line_solid", "broken": "edge_line_broken",
                "zigzag": "edge_line_none",               # the crossing's zig-zags replace the edge line (drawn with it)
                "none": None if low else "edge_line_none"}.get(v)
    if k == "yellow":
        return {"single": "yellow_line", "double": "double_yellow", "none": None if low else "yellow_none"}.get(v)
    if k == "race" and v == "painted_kerb":
        return "painted_kerb_black_white"
    if k == "crossing":
        return {"zebra": "zebra_zigzag", "signal_stop_line": "signal_stop_line", "pelican_zigzag": "pelican_zigzag"}.get(v)
    if k == "hatch" and r["side"] == "C" and v in ("ghost_island", "chevron", "keep_clear_hatch"):
        return "hatched_centre"
    if k == "hatch" and r["side"] == "C" and v in ("splitter", "splitter_rev"):
        return v + "_centre"
    if k == "box" and v == "yellow_box" and r["side"] in "LR":   # side C boxes were off the course lanes (review-v16q)
        return "yellow_box_hatch"
    if k == "arrow":
        return "deflection_arrow_large" if v == "deflection" else "road_arrow"
    if k == "give_way":
        if r["side"] == "C":
            return {"give_way_line": "give_way_course", "stop_line": "stop_course",
                    "mini_give_way_line": "give_way_mini_course"}.get(v)
        return {"give_way_line": "side_give_way", "stop_line": "side_stop", "none": None if low else "side_no_line"}.get(v)
    if k == "word":
        return "word"
    if k == "surface" and v == "green":                 # Ramsey: the green cycle lane (films)
        return "cycle_lane_green"
    if k == "surface" and v in ("red", "buff"):
        return "surface_" + v
    if k == "bay" and v == "bus_stop":
        return "bus_stop_bay"
    return None
GIVE_WAY_CLASSES = ("motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential")

# strokes on a unit square: x to the driver's right, y away from the driver
_ZERO = [[(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]]
FONT = {
    "0": _ZERO, "O": _ZERO,
    "1": [[(0.5, 0), (0.5, 1)]],
    "2": [[(0, 1), (1, 1), (1, 0.5), (0, 0.5), (0, 0), (1, 0)]],
    "3": [[(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 0.5), (1, 0.5)]],
    "4": [[(0, 1), (0, 0.5), (1, 0.5)], [(1, 1), (1, 0)]],
    "5": [[(1, 1), (0, 1), (0, 0.5), (1, 0.5), (1, 0), (0, 0)]],
    "S": [[(1, 1), (0, 1), (0, 0.5), (1, 0.5), (1, 0), (0, 0)]],
    "6": [[(1, 1), (0, 1), (0, 0), (1, 0), (1, 0.5), (0, 0.5)]],
    "7": [[(0, 1), (1, 1), (1, 0)]],
    "8": _ZERO + [[(0, 0.5), (1, 0.5)]],
    "9": [[(1, 0.5), (0, 0.5), (0, 1), (1, 1), (1, 0), (0, 0)]],
    "L": [[(0, 1), (0, 0), (1, 0)]],
    "W": [[(0, 1), (0.25, 0), (0.5, 0.6), (0.75, 0), (1, 1)]],
    "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
    "P": [[(0, 0), (0, 1), (1, 1), (1, 0.5), (0, 0.5)]],
    "B": [[(0, 0), (0, 1), (0.8, 1), (0.8, 0.5), (0, 0.5)], [(0.8, 0.5), (1, 0.5), (1, 0), (0, 0)]],
    "U": [[(0, 1), (0, 0), (1, 0), (1, 1)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.5), (0.8, 0.5)]],
    "K": [[(0, 1), (0, 0)], [(1, 1), (0, 0.5), (1, 0)]],
    "C": [[(1, 1), (0, 1), (0, 0), (1, 0)]],
    "A": [[(0, 0), (0.5, 1), (1, 0)], [(0.25, 0.5), (0.75, 0.5)]],
    "R": [[(0, 0), (0, 1), (1, 1), (1, 0.5), (0, 0.5), (1, 0)]],
}


def _clip(poly, axis, value, keep_above):
    """Sutherland-Hodgman: the part of a convex polygon on one side of the line coord[axis] = value."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ia = (a[axis] >= value) == keep_above or a[axis] == value
        ib = (b[axis] >= value) == keep_above or b[axis] == value
        if ia:
            out.append(a)
        if ia != ib and a[axis] != b[axis]:
            t = (value - a[axis]) / (b[axis] - a[axis])
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


class Paint:
    def __init__(self, sc, lay, surface, P, cfg: dict | None):
        self.c = {**DEFAULTS, **(cfg or {})}
        self.sc, self.lay, self.surface, self.P = sc, lay, surface, P
        self.n = len(sc.st)
        self.step = float(np.median(np.diff(sc.st)))
        self.kind = "RoadPaint" if self.c["collide"] else "Markings"
        road = np.abs(surface.off2) <= sc.half[:, None] + 1e-6
        self.unit = np.unique(np.round((surface.off2 / sc.half[:, None])[road], 4))   # mesh columns, as fractions of the half width
        self.unit = self.unit[(self.unit > -1) & (self.unit < 1)]
        hd = np.unwrap(np.arctan2(sc.tn, sc.te))
        k = np.gradient(hd, sc.st)
        w = max(3, int(20 / self.step))
        self.curv = np.convolve(k, np.ones(w) / w, mode="same")          # + = turning left
        self.radius = 1.0 / np.maximum(np.abs(self.curv), 1e-6)
        self.stats: dict[str, float] = {}
        self.log: list[tuple] = []
        self.wear = self._wear_rows()

    # ------------------------------------------------------------------ wear (T-041)
    def _wear_rows(self):
        """markings.worn (T-041; Chris, 17 Dec 2026: "Line paintings are too perfect"): the paint's wear per mesh row,
        0 = clean, 1 = worn to the asphalt, from data/paint_wear.csv (stretches read off the films, SEEN or ESTIMATED per
        row). None when the switch is off (the clean paint of 0.36.0: no vertex colour on the paint)."""
        wc = self.c.get("worn") or {}
        if not wc.get("enabled", False):
            return None
        path = getattr(self.sc, "work", self.sc.root) / wc.get("data", "data/paint_wear.csv")
        w = np.full(self.n, float(wc.get("default", 0.3)))
        if path.exists():
            st = np.asarray(self.sc.st, float)
            for r in csv.DictReader(path.open(encoding="utf-8")):
                a, b, v = float(r["from_m"]), float(r["to_m"]), float(r["wear"])
                w[(st >= a) & (st < b)] = v
            self.stats["wear_rows_mean"] = round(float(w.mean()), 3)
        return np.clip(w, 0.0, 1.0)

    @staticmethod
    def _hash01(a, b):
        """A repeatable 0..1 value for an integer cell (a, b): the same patch wears alike in every build."""
        x = ((int(a) * 73856093) ^ (int(b) * 19349663)) & 0xFFFFFFFF
        x = ((x ^ (x >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((x ^ (x >> 16)) & 0xFFFFFF) / float(0xFFFFFF)

    def wear_tint(self, mat, f, o):
        """Vertex colour of a paint cell at row f, o metres left of the centre: the stretch's wear, scattered patch by
        patch and raised where wheels cross the marking (the road's wheel tracks, across the width). None = untouched."""
        if self.wear is None or mat not in ("line_white", "line_yellow"):
            return None
        wc = self.c.get("worn") or {}
        k = min(max(int(f), 0), self.n - 1)
        h = max(self.half(f), 0.5)
        u = min(max((o + h) / (2 * h), 0.0), 1.0)
        sd = float(wc.get("wheel_track_sd_u", 0.04))
        track = min(1.0, sum(math.exp(-0.5 * ((u - c) / sd) ** 2) for c in wc.get("wheel_tracks_u", [0.114, 0.371, 0.629, 0.886])))
        pm = float(wc.get("patch_m", 1.5))
        r = 2.0 * self._hash01(math.floor(float(self.sc.st[k]) / pm), math.floor((o + 50.0) / pm)) - 1.0
        we = float(self.wear[k]) * (1.0 + float(wc.get("scatter", 0.35)) * r) * (1.0 + float(wc.get("wheel_wear", 0.5)) * track)
        we = min(max(we, 0.0), float(getattr(self, "_wear_cap", 1.0)))
        t = 1.0 - we * (1.0 - float(wc.get("dim", 0.65)))
        g = wc.get("grime_rgb", [1.0, 0.97, 0.92])
        self.stats["wear_cells"] = self.stats.get("wear_cells", 0) + 1
        return tuple(round(t * (1.0 - we * (1.0 - float(c_))), 4) for c_ in g)

    # ------------------------------------------------------------------ geometry
    def half(self, f):
        return float(np.interp(f, np.arange(self.n), self.sc.half))

    def pt(self, f, o):
        """A point on the road surface: f = row (may be fractional), o = metres left of the centre line."""
        sc, su = self.sc, self.surface
        f = min(max(f, 0.0), self.n - 1.0)
        k = min(int(f), self.n - 2)
        t = f - k
        z0 = np.interp(o, su.off2[k], su.Z[k])
        z1 = np.interp(o, su.off2[k + 1], su.Z[k + 1])
        e = (sc.pe[k] + sc.le[k] * o) * (1 - t) + (sc.pe[k + 1] + sc.le[k + 1] * o) * t
        n = (sc.pn[k] + sc.ln[k] * o) * (1 - t) + (sc.pn[k + 1] + sc.ln[k + 1] * o) * t
        return self.P(e, n, z0 * (1 - t) + z1 * t + self.c["lift_m"])

    def poly(self, mat, pts):
        """A convex polygon given as (row, offset) corners, cut at mesh rows and columns."""
        pts = [(float(a), float(b)) for a, b in pts]
        f0, f1 = min(p[0] for p in pts), max(p[0] for p in pts)
        if f1 < 0 or f0 > self.n - 1:
            return
        for k in range(max(0, int(math.floor(f0))), min(self.n - 1, int(math.ceil(f1)))):
            piece = _clip(_clip(pts, 0, k, True), 0, k + 1, False)
            if len(piece) < 3:
                continue
            h = self.half(k + 0.5)
            o_lo, o_hi = min(q[1] for q in piece), max(q[1] for q in piece)
            # a mesh column is only worth a cut where the paint reaches well past it (a 10 cm line
            # over the crown sits 1 mm low at most)
            cuts = [-1e9] + [u * h for u in self.unit if o_lo + 0.08 < u * h < o_hi - 0.08] + [1e9]
            for lo, hi in zip(cuts, cuts[1:]):
                cell = _clip(_clip(piece, 1, lo, True), 1, hi, False)
                if len(cell) < 3:
                    continue
                k0 = min(max(int(cell[0][0]), 0), self.n - 1)
                m = self.lay.mesh(self.kind, mat, self.sc.pe[k0], self.sc.pn[k0])
                v = [self.pt(*p) for p in cell]
                tint = self.wear_tint(mat, sum(p[0] for p in cell) / len(cell), sum(p[1] for p in cell) / len(cell))
                for j in range(1, len(v) - 1):
                    m.face([v[0], v[j], v[j + 1]], np.array([0, 0, 1.0]), tint=tint)

    def band(self, mat, f0, f1, lo, hi):
        """A strip along the road from row f0 to f1 between two offsets. lo and hi are numbers, or
        functions of the row (for lines that follow the road edge)."""
        lo_f = lo if callable(lo) else (lambda f, v=lo: v)
        hi_f = hi if callable(hi) else (lambda f, v=hi: v)
        f0, f1 = max(f0, 0.0), min(f1, self.n - 1.0)
        if f1 - f0 < 1e-6:
            return
        cuts = [f0] + list(range(int(math.floor(f0)) + 1, int(math.ceil(f1)))) + [f1]
        for a, b in zip(cuts, cuts[1:]):
            self.poly(mat, [(a, lo_f(a)), (a, hi_f(a)), (b, hi_f(b)), (b, lo_f(b))])

    def dashes(self, mat, f0, f1, lo, hi, mark, gap, phase=0.0):
        """Dashes of `mark` metres with `gap` metres between, phased from the start of the lap."""
        mod = (mark + gap) / self.step
        j = math.floor((f0 - phase) / mod)
        while True:
            a = phase + j * mod
            b = a + mark / self.step
            if a >= f1:
                break
            if b > f0:
                self.band(mat, max(a, f0), min(b, f1), lo, hi)
            j += 1

    def stroke(self, mat, a, b, t, tf):
        """A straight stroke between two font points, t thick in font units; tf maps font to (row, offset)."""
        (x0, y0), (x1, y1) = a, b
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        x0, y0, x1, y1 = x0 - ux * t / 2, y0 - uy * t / 2, x1 + ux * t / 2, y1 + uy * t / 2
        nx, ny = -uy * t / 2, ux * t / 2
        self.poly(mat, [tf(x0 + nx, y0 + ny), tf(x0 - nx, y0 - ny), tf(x1 - nx, y1 - ny), tf(x1 + nx, y1 + ny)])

    def text(self, mat, word, f, o, width, length, direction, thick=0.2, spacing=0.35):
        """Elongated carriageway lettering centred at (row f, offset o), read by traffic going in
        `direction` (+1 = with the lap)."""
        n = len(word)
        total = n * width + (n - 1) * spacing * width
        for i, ch in enumerate(word):
            x_off = -total / 2 + i * (1 + spacing) * width

            def tf(x, y, x_off=x_off):
                right = x_off + x * width
                ahead = (y - 0.5) * length
                return f + direction * ahead / self.step, o - direction * right
            for line in FONT[ch]:
                for a, b in zip(line, line[1:]):
                    self.stroke(mat, a, b, thick, tf)

    def text_across(self, mat, word, f, o, width, length, sgn, thick=0.15, spacing=0.35):
        """Lettering on a side-road mouth centred at (row f, offset o), read by traffic coming out of the side road
        towards the course; sgn = +1 for a side road on the left, -1 on the right."""
        n = len(word)
        total = n * width + (n - 1) * spacing * width
        for i, ch in enumerate(word):
            x_off = -total / 2 + i * (1 + spacing) * width

            def tf(x, y, x_off=x_off):
                right = x_off + x * width                   # the reader's right is -sgn along the lap
                ahead = (y - 0.5) * length                  # the reader goes towards the course: -sgn in offset
                return f - sgn * right / self.step, o - sgn * ahead
            for line in FONT[ch]:
                for a, b in zip(line, line[1:]):
                    self.stroke(mat, a, b, thick, tf)

    def roundel(self, f, o, mph, direction):
        """Speed limit roundel (diagram 1065): an elongated ring 4.3 m long, 1.6 m wide, with the number."""
        ro, rs, t = 0.8, 2.15 / self.step, 0.1
        ang = np.linspace(0, 2 * np.pi, 33)
        for a0, a1 in zip(ang, ang[1:]):
            q = [(f + rs * math.sin(a), o + ro * math.cos(a)) for a in (a0, a1)]
            qi = [(f + rs * (1 - t / ro) * math.sin(a), o + (ro - t) * math.cos(a)) for a in (a1, a0)]
            self.poly("line_white", q + qi)
        self.text("line_white", str(int(mph)), f, o, 0.38, 2.0, direction)

    def arrow(self, f, o, length, direction, bend=0.0):
        """A carriageway arrow (diagrams 1014 / 1038), pointing along `direction`; `bend` metres of
        sideways lean towards the driver's left makes it a deflection arrow."""
        d = direction / self.step

        def tf(right, ahead):
            lean = bend * (ahead / length)
            return f + d * ahead, o - direction * (right - lean)
        w, hw, hl = 0.15, 0.45, 0.35 * length
        self.poly("line_white", [tf(-w, 0), tf(w, 0), tf(w, length - hl), tf(-w, length - hl)])
        self.poly("line_white", [tf(-hw, length - hl), tf(hw, length - hl), tf(0, length)])

    def turn_arrow(self, f, o, length, direction, turn):
        """A turn arrow (diagram 1038, simplified): a straight stem, then a leg bent 45 degrees towards the turn
        with the head on it; turn = +1 to the driver's left, -1 to the right."""
        d = direction / self.step

        def tf(right, ahead):
            return f + d * ahead, o - direction * right
        w, hw, hl = 0.15, 0.45, 1.2
        stem = 0.55 * length
        self.poly("line_white", [tf(-w, 0), tf(w, 0), tf(w, stem), tf(-w, stem)])
        ux, uy = -turn * 0.7071, 0.7071                                  # leg direction (right, ahead)
        leg = 0.3 * length
        nx, ny = uy * w, -ux * w
        bx, by = ux * leg, stem + uy * leg
        self.poly("line_white", [tf(-nx, stem - ny), tf(nx, stem + ny), tf(bx + nx, by + ny), tf(bx - nx, by - ny)])
        px, py = uy * hw, -ux * hw
        self.poly("line_white", [tf(bx + px, by + py), tf(bx + ux * hl, by + uy * hl), tf(bx - px, by - py)])

    def zigzag(self, f0, f1, o, marks_m=2.0, amp=0.15):
        """Zig-zag marks (diagram 1001.3, 100 mm, 2 m each) from row f0 to f1 about offset o (a number or a
        function of the row)."""
        o_f = o if callable(o) else (lambda f, v=o: v)
        n = int(round(abs(f1 - f0) * self.step / marks_m))
        sgn = 1 if f1 >= f0 else -1
        for j in range(n):
            a_, b_ = f0 + sgn * j * marks_m / self.step, f0 + sgn * (j + 1) * marks_m / self.step
            s0, s1 = (amp, -amp) if j % 2 == 0 else (-amp, amp)
            oa, ob = o_f(a_), o_f(b_)
            self.poly("line_white", [(a_, oa + s0 - 0.05), (a_, oa + s0 + 0.05), (b_, ob + s1 + 0.05), (b_, ob + s1 - 0.05)])

    def crossing_zigzags(self, f_a, f_b, ctype):
        """Zig-zags on both edges and the centre line on the approaches to a crossing occupying rows f_a..f_b
        (zebra or signals). Each side runs as far as the centre has no line (the survey's centre 'none' or
        'zigzag' rows), 4 to 36 m (TSRGD: 2 to 18 marks of 2 m; 8 is usual)."""
        n = self.n

        def reach(f, sgn):
            k, m = int(round(f)), 0.0
            while m < 36.0 and 0 <= k < n and ctype[k] in ("none", "zigzag"):
                k += sgn
                m += self.step
            return min(max(m, 4.0), 36.0)
        for f, sgn in ((f_a, -1), (f_b, +1)):
            L = reach(f, sgn)
            f1 = f + sgn * L / self.step
            h = lambda r: self.half(r)                            # noqa: E731
            self.zigzag(f, f1, lambda r: h(r) - 0.6)
            self.zigzag(f, f1, lambda r: -h(r) + 0.6)
            self.zigzag(f, f1, 0.0)

    def give_way_across(self, f, lo, hi, direction):
        """Give-way line across a lane (diagram 1003) with the triangle before it (1023)."""
        for k, back in enumerate((0.0, 0.5)):
            a = f - direction * back / self.step
            o = lo
            while o < hi - 0.3:
                self.poly("line_white", [(a, o), (a, min(o + 0.6, hi)), (a - direction * 0.2 / self.step, min(o + 0.6, hi)),
                                         (a - direction * 0.2 / self.step, o)])
                o += 0.9
        mid, base = (lo + hi) / 2, f - direction * 3.0 / self.step

        def tf(x, y):
            return base - direction * (1 - y) * 3.75 / self.step, mid + (x - 0.5) * 1.25   # point towards the driver
        for a, b in (((0, 1), (1, 1)), ((1, 1), (0.5, 0)), ((0.5, 0), (0, 1))):
            self.stroke("line_white", a, b, 0.12, tf)

    def give_way_mini(self, f, lo, hi, direction):
        """Give-way line at a mini-roundabout: ONE row of blocks across the lane, no triangle (T-081). SEEN at
        Signpost Corner, 2022 car film 3,189.0 s: a single row of thick white blocks from the kerb to the splitter
        island. ESTIMATED from that frame: blocks 0.7 m long and 0.35 m deep, 0.2 m apart (+-20 %)."""
        a, b = f, f - direction * 0.35 / self.step
        o, count = lo, 0
        while o < hi - 0.35:
            self.poly("line_white", [(a, o), (a, min(o + 0.7, hi)), (b, min(o + 0.7, hi)), (b, o)])
            o += 0.9
            count += 1
        return count

    # ------------------------------------------------------------------ data
    # older film-log items the paint survey logs one by one: drawn from the survey alone once it is there
    SURVEYED_ITEMS = ("deflection_arrow_large", "road_arrow", "yellow_box_hatch", "zebra_zigzag", "cycle_lane_green")

    def rows(self):
        """Paint rows: data/road_markings.csv (film log by stretch, 150-300 m) first, then the continuous
        paint survey data/road_paint_survey.csv (docs/paint-survey.md), which wins wherever it saw the paint.
        Within each source, long stretches first, so a specific row wins."""
        root = getattr(self.sc, "work", self.sc.root)
        path, spath = root / "data/road_markings.csv", root / "data/road_paint_survey.csv"
        src = []
        survey = self.c.get("use_paint_survey", True) and spath.exists()
        self.survey = survey
        # markings.paint_car2022 (15 Dec 2026, docs/film-2022-car.md "Paint changes applied"): the 2022 road-car film's
        # paint rows are drawn only where a change was checked against the 2023 frame at the same station and tagged
        # "[car2022 paint]" (data/paint_survey_additions.csv); they are drawn last, so they win there. Its other rows
        # are never drawn (newer films win). The same switch retires the film-log rows it showed to be misplaced.
        car22 = bool(self.c.get("paint_car2022", True))
        retire = {(float(a_), float(b_), m_) for a_, b_, m_ in (self.c.get("paint_car2022_retire") or [])} if car22 else set()
        self.stats["paint_car2022_rows"] = 0
        if path.exists():
            for r in csv.DictReader(path.open(encoding="utf-8")):
                if (float(r["station_from_m"]), float(r["station_to_m"]), r["marking"]) in retire:
                    self.stats["paint_car2022_log_rows_retired"] = self.stats.get("paint_car2022_log_rows_retired", 0) + 1
                    continue
                if not (survey and r["marking"] in self.SURVEYED_ITEMS):
                    r["_src"], r["_c22"] = 0, 0
                    src.append(r)
        if survey:
            kerb_pass = self.c.get("kerb_pass_14dec", True)
            for r in csv.DictReader(spath.open(encoding="utf-8")):
                # markings.union_mills_bus_stop_t101 (T-101): Union Mills 4,176-4,224 L is a bus-stop bay, not a kerb
                # yellow line (SEEN 2023 onboard 111.5-112.1 s); false = the single yellow line of 0.40.4
                if "[T-101 bus stop]" in (r.get("notes") or "") and not self.c.get("union_mills_bus_stop_t101", False):
                    continue
                r["_c22"] = 0
                if r.get("film") == "video_car2022":
                    if not (car22 and "[car2022 paint]" in (r.get("notes") or "")):
                        continue
                    r["_c22"] = 1
                    self.stats["paint_car2022_rows"] += 1
                # markings.signpost_040 (T-081): the paint of the Signpost mini-roundabout as the films show it;
                # false = the rows tagged "[Signpost 0.40]" are left out, which is the paint of 0.39.1
                if "[Signpost 0.40]" in (r.get("notes") or "") and not self.c.get("signpost_040", True):
                    continue
                # markings.cronk_ny_mona_040 (T-081): the course's paint at Johnny Watterson's Lane as the 2022 car film shows
                # it; the 2023 rows it replaces (about 50 m late there) are tagged "[before Cronk-ny-Mona 0.40]". false = the
                # paint of 0.39.1 (the tagged 2023 rows drawn, the new rows left out)
                cnm = "[Cronk-ny-Mona 0.40]" in (r.get("notes") or "")
                if (cnm or "[before Cronk-ny-Mona 0.40]" in (r.get("notes") or "")) and \
                        cnm != bool(self.c.get("cronk_ny_mona_040", True)):
                    continue
                # markings.bungalow_paint_t104 (T-104): the course's paint over the Bungalow tram crossing as the 2025
                # films show it (double white 49,610-49,671, both stop lines, the edges); the 2023 rows it replaces sit
                # 20-30 m early there and are tagged "[before Bungalow T-104]". false = the paint of 0.40.12
                bng = "[Bungalow T-104]" in (r.get("notes") or "")
                if (bng or "[before Bungalow T-104]" in (r.get("notes") or "")) and \
                        bng != bool(self.c.get("bungalow_paint_t104", False)):
                    continue
                # markings.parliament_stop_line_t061 (T-061): Parliament Square's signal stop line across the course's
                # lane (SEEN in three films); false = the paint of 0.40.14
                if "[T-061 stop line]" in (r.get("notes") or "") and not self.c.get("parliament_stop_line_t061", False):
                    continue
                # markings.conker_kerb_t111 (T-111): the Conker Fields' "thick dashes at the kerb" are the black-and-white
                # blocks on the kerbstone (pipeline/kerbstones.py rows T111), not a line on the tarmac (SEEN 2022 car film
                # 2,024.5-2,026.2 s, 2023 onboard 725.1-726.3 and 727.9-728.9 s); rows tagged "[T-111 kerb]" clear the
                # edge line there. false = the paint of 0.40.16
                if "[T-111 kerb]" in (r.get("notes") or "") and not self.c.get("conker_kerb_t111", False):
                    continue
                if not kerb_pass and "[kerb pass 14 Dec]" in (r.get("notes") or ""):
                    continue            # markings.kerb_pass_14dec: false = the paint as 0.26.0
                # markings.nook_kerb_029 (review-v0.27.0 finding 8): the Nook's painted kerb as the film shows it, without
                # the doubled white edge dashes; false = the two rows as 0.27.0
                nook = "[Nook kerb 0.29]" in (r.get("notes") or "")
                if nook != bool(self.c.get("nook_kerb_029", True)) and (nook or "[before Nook kerb 0.29]" in (r.get("notes") or "")):
                    continue
                mk = survey_marking(r)
                if mk:
                    r["marking"], r["_src"] = mk, 1
                    src.append(r)
        s_map = getattr(self.sc, "s_map", None)
        s_map = self.sc.st if s_map is None else s_map
        to_new = getattr(self.sc, "to_new", None)
        out = []
        for r in src:
            a, b = float(r["station_from_m"]), float(r["station_to_m"])
            if r["_src"] and b - a < self.step:          # a point item: one row of mesh at least
                b = a + self.step
            length = b - a
            # the film log is in old-trace stations (to_new maps them); the paint survey is in this build's own
            # lap stations, as the roadside survey (review-v16q: through to_new the last 850 m sat ~40 m late)
            ref = self.sc.st if r["_src"] else s_map
            if to_new is not None and not r["_src"]:
                a, b = float(to_new(np.array([a]))[0]), float(to_new(np.array([b]))[0])
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            on = (ref >= a) & (ref <= b) if b >= a else (ref >= a) | (ref <= b)
            if on.any():
                out.append((length, r, on))
        # a single item the 2022 film placed (tagged: an arrow, or a line across the course) replaces the other films'
        # item of that kind within 20 m (Handley's, Bishopscourt and Crosby arrows; the Ballacraine stop line)
        def one_off(r):
            return r.get("kind") == "arrow" or (r.get("kind") == "give_way" and r.get("side") == "C")
        c22_items = [(r["kind"], float(r["station_from_m"])) for _, r, _ in out if r["_c22"] and one_off(r)]
        if c22_items:
            keep = [x for x in out if x[1]["_c22"] or not x[1]["_src"] or not one_off(x[1])
                    or min((abs(float(x[1]["station_from_m"]) - s_) for k_, s_ in c22_items if k_ == x[1]["kind"]),
                           default=1e9) > 20]
            self.stats["paint_car2022_items_replaced"] = len(out) - len(keep)
            out = keep
        return sorted(out, key=lambda x: (x[1]["_src"], x[1]["_c22"], -x[0]))

    def give_way_widths(self, side):
        """Rows of side-road mouths on `side` (L or R) that a film shows with the give-way line the whole way
        across (data/give_way_width.csv, width = full; in this build's lap stations, as the paint survey)."""
        path = getattr(self.sc, "work", self.sc.root) / "data/give_way_width.csv"
        out = []
        if path.exists():
            for r in csv.DictReader(path.open(encoding="utf-8")):
                if r["side"] == side and r["width"] == "full":
                    s = float(r["station_m"])
                    if self.sc.st[0] - 30 <= s <= self.sc.st[-1] + 30:
                        out.append(float(np.argmin(np.abs(self.sc.st - s))))
        return out

    # ------------------------------------------------------------------ T-101: yellow lines round the kerb
    def yellow_returns(self, col, sgn, yel, free, yin, rc):
        """markings.yellow_junction_returns (T-101, 19 Dec 2026; docs/yellow-lines.md fault 2). In life a yellow line
        that reaches a public side road's mouth turns round the kerb radius and runs on into the side road (SEEN 2022 car
        film 1,818 s, Kella Road, Sulby; 1,335 s, Kirk Michael 23,050 m R); 0.40.4 cut it dead at the mouth. For every
        public road that leaves the course on this side (scenery._side_pieces) and each of its two corners where a yellow
        line arrives within reach_m of the cut: the course line is ended `radius` before the corner (the bellmouth's rule
        radius, MOUTH_SPLAY_M, at most radius_max_m), turned round it (a quadratic curve through the corner of the two kerb
        lines) and carried along the side road's kerb line, at the same inset, to into_m beyond the course's edge. Every
        point must lie on tarmac that is built: the course, the mouth's paved verge (scenery.junc, mouth_depth_m), the side
        road's ribbon, or a junction layout's pad; the line stops where the tarmac does, and a corner whose line would not
        reach 1.5 m into the side road gets none (logged: yellow_return_not_drawn_*). Heights: the highest built surface
        there, plus lift_m. ESTIMATED: the radius (rule), into_m (10 m, the films show the lines going on out of sight).
        Returns the course's yellow values and free mask, with the ends moved to the corners."""
        from scenery import MOUTH_SPLAY_M, SIDE_ROAD_WIDTH, _runs, smoothstep
        sc, n, step = self.sc, self.n, self.step
        into = float(rc.get("into_m", 10.0))
        reach = int(round(float(rc.get("reach_m", 8.0)) / step))
        rmax = float(rc.get("radius_max_m", 4.5))
        depth = float(sc.c.get("mouth_depth_m", 5.0)) if hasattr(sc, "c") else 5.0
        jl = getattr(sc, "junction_layouts", None)
        junc = getattr(sc, "junc", np.zeros((n, 2), bool))
        lift = self.c["lift_m"]
        if not hasattr(self, "_ret_tree"):
            from scipy.spatial import cKDTree
            self._ret_tree = cKDTree(np.c_[sc.pe, sc.pn])
        tree = self._ret_tree
        side = "LR"[col]

        def frow(x, y):
            """Fractional row of a point (its station along the course, in rows)."""
            _, i = tree.query(np.c_[x, y])
            i = np.atleast_1d(i)
            along = (np.atleast_1d(x) - sc.pe[i]) * sc.te[i] + (np.atleast_1d(y) - sc.pn[i]) * sc.tn[i]
            return i + along / step

        def course_pt(f, q):
            """The point q metres inside the road edge on this side at row f."""
            k = min(max(f, 0.0), n - 1.0)
            k0 = min(int(k), n - 2)
            t = k - k0
            o = sgn * (self.half(k) - q)
            e = (sc.pe[k0] + sc.le[k0] * o) * (1 - t) + (sc.pe[k0 + 1] + sc.le[k0 + 1] * o) * t
            nn = (sc.pn[k0] + sc.ln[k0] * o) * (1 - t) + (sc.pn[k0 + 1] + sc.ln[k0 + 1] * o) * t
            return np.array([e, nn])

        def ribbon(d, ed, w):
            """The side road's ribbon as scenery._ribbon builds it: kerb points and heights per vertex."""
            t = np.gradient(d, axis=0)
            t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
            nrm = np.c_[-t[:, 1], t[:, 0]]
            lift_r = np.where(ed < 0, -0.06, -0.06 + 0.10 * smoothstep(ed / max(depth - 1.0, 1.0)))
            L, R = d + nrm * (w / 2), d - nrm * (w / 2)
            zl = self.surface(L[:, 0], L[:, 1]) + lift_r
            zr = self.surface(R[:, 0], R[:, 1]) + lift_r
            zc = self.surface(d[:, 0], d[:, 1]) + lift_r
            zl, zr = np.clip(zl, zc - 0.25, zc + 0.25), np.clip(zr, zc - 0.25, zc + 0.25)
            return nrm, zl, zr

        def on_ribbon(p, d, nrm, zl, zr, w):
            """(on, z): a point on the ribbon's tarmac and the ribbon's height there."""
            seg = d[1:] - d[:-1]
            L2 = np.maximum((seg ** 2).sum(axis=1), 1e-9)
            a = np.clip(((p - d[:-1]) * seg).sum(axis=1) / L2, 0, 1)
            foot = d[:-1] + seg * a[:, None]
            dist = np.linalg.norm(p - foot, axis=1)
            k = int(np.argmin(dist))
            if dist[k] > w / 2 - 0.02:
                return False, None
            nk = nrm[k] * (1 - a[k]) + nrm[k + 1] * a[k]
            v = float(np.clip(np.dot(p - foot[k], nk) / max(np.linalg.norm(nk), 1e-9) / (w / 2), -1, 1))
            z0 = zl[k] * (1 + v) / 2 + zr[k] * (1 - v) / 2
            z1 = zl[k + 1] * (1 + v) / 2 + zr[k + 1] * (1 - v) / 2
            return True, float(z0 * (1 - a[k]) + z1 * a[k])

        def tarmac_z(p, rib):
            """Height of the built tarmac at p (None where there is none)."""
            x, y = float(p[0]), float(p[1])
            i, o, _ = self.surface.station_offset(np.array([x]), np.array([y]))
            i, o = int(i[0]), float(o[0])
            past = abs(o) - float(sc.half[i])
            same = (o > 0) == (col == 0)
            z = float(self.surface(x, y)[0])
            ok = same and (past <= 0.0 or (bool(junc[i, col]) and past <= depth))
            if rib is not None:
                on_, zr_ = on_ribbon(np.array([x, y]), *rib)
                if on_:
                    ok = True
                    z = max(z, zr_) if past > 0 else z
            if jl is not None and bool(jl.on_pad(np.array([x]), np.array([y]), 0.0)[0]):
                ok = True
                z = float(jl.stand(np.array([x]), np.array([y]), np.array([z]))[0])
            return (z + lift) if ok else None

        def strip(path, zs, f_tint, o_tint):
            """A 75 mm line centred on the path (points with heights), drawn quad by quad."""
            t = np.gradient(path, axis=0)
            t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
            nr = np.c_[-t[:, 1], t[:, 0]] * 0.0375
            tint = self.wear_tint("line_yellow", f_tint, o_tint)
            for k in range(len(path) - 1):
                if zs[k] is None or zs[k + 1] is None:
                    break
                m = self.lay.mesh(self.kind, "line_yellow", float(path[k, 0]), float(path[k, 1]))
                q = [path[k] + nr[k], path[k] - nr[k], path[k + 1] - nr[k + 1], path[k + 1] + nr[k + 1]]
                zq = [zs[k], zs[k], zs[k + 1], zs[k + 1]]
                v = [self.P(float(a[0]), float(a[1]), z_) for a, z_ in zip(q, zq)]
                m.face([v[0], v[1], v[2]], np.array([0, 0, 1.0]), tint=tint)
                m.face([v[0], v[2], v[3]], np.array([0, 0, 1.0]), tint=tint)
                self.stats["yellow_return_tris"] = self.stats.get("yellow_return_tris", 0) + 2

        mouths_done = 0
        free0 = free.copy()                      # the cuts as they were: other mouths' cuts are never crossed
        pieces = []
        for cls, d0, ed0 in getattr(sc, "_side_pieces", []) or []:
            if cls not in GIVE_WAY_CLASSES:
                continue
            d0, ed0 = np.asarray(d0, float), np.asarray(ed0, float)
            _, i0 = tree.query(d0)
            o0 = sc.map_offset(i0, (d0[:, 0] - sc.pe[i0]) * sc.le[i0] + (d0[:, 1] - sc.pn[i0]) * sc.ln[i0])
            on = ((o0 > 0) == (col == 0)) | (ed0 < 0)
            # the run of the piece on this side that meets the course, from the course outwards
            best = None
            for run in _runs(on):
                if ed0[run].min() < 3.0 and (best is None or len(run) > len(best)):
                    best = run
            if best is None or len(best) < 3:
                continue
            d, ed = d0[best], ed0[best]
            if ed[0] > ed[-1]:
                d, ed = d[::-1], ed[::-1]
            k0 = int(np.argmin(np.abs(ed)))
            r0 = int(tree.query(d[k0])[1])
            if sc.pit_rows[r0] and col == getattr(sc, "pit_side", 0):
                continue
            if free0[r0]:
                continue                                  # not a public mouth the course's yellows stop at
            pieces.append((cls, d0, d, ed, k0, r0))
        for cls, d0, d, ed, k0, r0 in pieces:
            w = SIDE_ROAD_WIDTH[cls]
            owned = jl is not None and jl.owns_line(d0)
            rib = None if owned else (d, *ribbon(d, ed, w), w)       # (d, normals, left z, right z, width)
            # the cut the course's yellow has at this mouth (scenery.mouth_gw rows); where two mouths share one cut, the
            # yellow comes round only the outer corners (the first mouth's near one, the last mouth's far one)
            ca, cb = r0, r0
            while ca > 0 and not free0[ca - 1]:
                ca -= 1
            while cb < n - 1 and not free0[cb + 1]:
                cb += 1
            others = [r_ for *_, r_ in pieces if r_ != r0 and ca <= r_ <= cb]
            first_in_cut = not any(r_ < r0 for r_ in others)
            last_in_cut = not any(r_ > r0 for r_ in others)
            # the side road's direction away from the course, and its two kerb lines
            cum = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
            s0 = cum[k0]
            s_edge = float(np.interp(0.0, ed, cum)) if np.all(np.diff(ed) > 0) else s0     # where it leaves the edge
            k8 = int(np.searchsorted(cum, s0 + 8.0))
            u = d[min(k8, len(d) - 1)] - d[k0]
            if np.linalg.norm(u) < 1.0:
                continue
            u = u / np.linalg.norm(u)
            nu = np.array([-u[1], u[0]])
            rows_k = frow(np.array([d[k0, 0] + nu[0] * w / 2, d[k0, 0] - nu[0] * w / 2]),
                          np.array([d[k0, 1] + nu[1] * w / 2, d[k0, 1] - nu[1] * w / 2]))
            near_sign = 1.0 if rows_k[0] < rows_k[1] else -1.0       # the kerb line nearer the start of the lap
            radius = min(MOUTH_SPLAY_M.get(cls, 3.0), rmax)
            drew = False
            for corner, ksign in (("near", near_sign), ("far", -near_sign)):
                # a yellow line arriving at this corner: the course rows before (near) or after (far) the cut
                if corner == "near":
                    lo_ = max(ca - reach, 0)
                    has = np.flatnonzero((yel[lo_:ca] >= 1) & free0[lo_:ca])     # a yellow drawn up to the cut
                    if not len(has) or not first_in_cut:
                        continue
                    v = int(yel[lo_ + has[-1]])
                else:
                    hi_ = min(cb + 1 + reach, n)
                    has = np.flatnonzero((yel[cb + 1:hi_] >= 1) & free0[cb + 1:hi_])
                    if not len(has) or not last_in_cut:
                        continue
                    v = int(yel[cb + 1 + has[0]])
                lines, why = [], ""
                f1 = None
                for j in range(v):
                    q = float(yin[min(max(ca if corner == "near" else cb, 0), n - 1)]) + 0.0375 + 0.15 * j
                    # the corner X of the course's line and the side road's kerb line, both q inside their kerbs
                    c0 = course_pt(float(r0), q)
                    tc = np.array([sc.te[r0], sc.tn[r0]])
                    kp = d[k0] + ksign * nu * (w / 2 - q)
                    A = np.c_[tc, -u]
                    if abs(np.linalg.det(A)) < 0.2:
                        why = "side road runs along the course"
                        break
                    ab = np.linalg.solve(A, kp - c0)
                    X = c0 + tc * ab[0]
                    if f1 is None:
                        fX = float(frow(np.array([X[0]]), np.array([X[1]]))[0])
                        f1 = math.floor(fX - radius / step) if corner == "near" else math.ceil(fX + radius / step)
                        f1 = int(min(max(f1, 0), n - 1))
                    T1 = course_pt(float(f1), q)
                    sX = float(np.dot(X - kp, u))
                    T2 = kp + u * (sX + radius)
                    bez = [(1 - s) ** 2 * T1 + 2 * (1 - s) * s * X + s ** 2 * T2 for s in np.linspace(0, 1, 13)]
                    # on along the side road's kerb line to into_m beyond the course's edge
                    s_end = s_edge + into
                    kline = d + ksign * np.c_[-np.gradient(d, axis=0)[:, 1], np.gradient(d, axis=0)[:, 0]] / np.maximum(
                        np.linalg.norm(np.gradient(d, axis=0), axis=1, keepdims=True), 1e-9) * (w / 2 - q)
                    s_T2 = s0 + float(np.dot(T2 - d[k0], u))
                    along = [np.array([np.interp(s_, cum, kline[:, 0]), np.interp(s_, cum, kline[:, 1])])
                             for s_ in np.arange(s_T2 + 0.5, min(s_end, cum[-1]) + 1e-6, 0.5)]
                    path = np.array(bez + along)
                    zs = [tarmac_z(p_, rib) for p_ in path]
                    good = len(zs)
                    for k_, z_ in enumerate(zs):
                        if z_ is None:
                            good = k_
                            break
                    path, zs = path[:good], zs[:good]
                    # how far into the side road the line got (metres beyond the course's edge, along the side road)
                    got = s0 + float(np.dot(path[-1] - d[k0], u)) - s_edge if len(path) else -1.0
                    if len(path) < 3 or got < 1.5:
                        why = "no built tarmac round the corner"
                        break
                    lines.append((path, zs, q, got))
                if why or len(lines) < v:
                    self.stats["yellow_returns_not_drawn"] = self.stats.get("yellow_returns_not_drawn", 0) + 1
                    self.log.append(("yellow_return_not_drawn_" + side + "_" + corner, float(ca if corner == "near" else cb),
                                     "%s (%s%s)" % (why, cls, ", junction layout" if owned else "")))
                    continue
                # the course's line now ends at f1 (near) or starts there (far), filling any gap to it
                if corner == "near":
                    last = lo_ + int(has[-1])
                    yel[last:f1] = np.where(yel[last:f1] >= 1, yel[last:f1], v)
                    free[last:f1] = True
                    free[f1:ca] = False
                else:
                    first = cb + 1 + int(has[0])
                    yel[f1:first + 1] = np.where(yel[f1:first + 1] >= 1, yel[f1:first + 1], v)
                    free[f1:first + 1] = True
                    free[cb + 1:f1] = False
                for path, zs, q, got in lines:
                    strip(path, zs, float(f1), sgn * (self.half(f1) - q))
                    self.stats["yellow_return_m"] = round(self.stats.get("yellow_return_m", 0.0) + float(
                        np.linalg.norm(np.diff(path, axis=0), axis=1).sum()), 1)
                self.stats["yellow_return_corners"] = self.stats.get("yellow_return_corners", 0) + 1
                self.log.append(("yellow_return_" + side + "_" + corner, float(f1),
                                 "T-101 rule: %d line(s) %.1f m into the side road (%s)" % (len(lines), lines[0][3], cls)))
                drew = True
            mouths_done += int(drew)
        self.stats["yellow_return_mouths"] = self.stats.get("yellow_return_mouths", 0) + mouths_done
        return yel, free

    def log_stations(self, feature):
        """Stations (on this build's map line) of one-off rows of a feature in the roadside log."""
        path = getattr(self.sc, "work", self.sc.root) / "data/roadside_reference.csv"
        s_map = getattr(self.sc, "s_map", None)
        self.s_map = self.sc.st if s_map is None else s_map
        to_new = getattr(self.sc, "to_new", None)
        out = []
        if path.exists():
            for r in csv.DictReader(path.open()):
                if r["feature"] == feature:
                    m = (float(r["station_from_m"]) + float(r["station_to_m"])) / 2
                    out.append(float(to_new(np.array([m]))[0]) if to_new is not None else m)
        return [x for x in out if np.isfinite(x)]

    def speed_limits(self):
        """Mapped speed limit (mph) per row; nan where the map gives none."""
        mph = np.full(self.n, np.nan)
        segs = [(r, g) for r, g in self.sc.segments if r.get("speed_limits") and g.geom_type == "LineString"]
        if not segs:
            return mph
        tree = shapely.STRtree([g for _, g in segs])
        idx = np.arange(0, self.n, max(1, int(10 / self.step)))
        pts = shapely.points(self.sc.pe[idx], self.sc.pn[idx])
        near, dist = tree.query_nearest(pts, max_distance=4.0, return_distance=True, all_matches=False)
        val = np.full(len(idx), np.nan)
        for q, j in zip(near[0], near[1]):
            r, g = segs[j]
            frac = g.project(Point(self.sc.pe[idx[q]], self.sc.pn[idx[q]]), normalized=True)
            # the segment must run along the course, not cross it
            p0, p1 = g.interpolate(max(frac - 0.02, 0), normalized=True), g.interpolate(min(frac + 0.02, 1), normalized=True)
            dx, dy = p1.x - p0.x, p1.y - p0.y
            dot = abs(dx * self.sc.te[idx[q]] + dy * self.sc.tn[idx[q]]) / max(math.hypot(dx, dy), 1e-9)
            if dot < 0.8:
                continue
            for sl in r["speed_limits"]:
                bt = sl.get("between") or [0.0, 1.0]
                ms = sl.get("max_speed")
                if ms and bt[0] <= frac <= bt[1]:
                    val[q] = ms["value"] * (0.621371 if ms.get("unit") == "km/h" else 1.0)
        ok = np.isfinite(val)
        if ok.any():                                   # nearest sample, but only across gaps under 100 m
            src = idx[ok]
            j = np.clip(np.searchsorted(src, np.arange(self.n)), 1, len(src) - 1)
            left, right = src[j - 1], src[j]
            pick = np.where(np.arange(self.n) - left <= right - np.arange(self.n), left, right)
            close = np.abs(pick - np.arange(self.n)) * self.step <= 100
            mph[close] = val[np.searchsorted(idx, pick[close])]
        return mph

    # ------------------------------------------------------------------ the lot
    def side_arrays(self, rows, r_ahead=None):
        """Per mesh row and side (column 0 left, 1 right) from the paint rows: the edge line ("solid", "broken" or ""),
        the yellow line (0 none, 1 single, 2 double), the kerb paint ("bw", "rw", "w" or "") and where the edge line came
        from (0 rule / none, 1 film log, 2 paint survey). Later rows win (rows() sorts them). Pure: draws nothing (T-135
        reads it before the kerbs are drawn, scenery._kerb_edge_t135)."""
        n = self.n
        if r_ahead is None:
            ahead = max(1, int(self.c["bend_ahead_m"] / self.step))
            r_ahead = minimum_filter1d(self.radius, 2 * ahead + 1, mode="nearest")
        edge = np.full((n, 2), "", dtype=object)
        yellow = np.zeros((n, 2), int)
        kerb = np.full((n, 2), "", dtype=object)
        bend = r_ahead < 250
        esrc = np.zeros((n, 2), int)                      # 0 rule / none, 1 film log, 2 paint survey
        for length, r, on in rows:
            mk, cols = r["marking"], [k for k, s_ in enumerate("LR") if r["side"] in ("B", s_)]
            for col in cols:
                if mk.startswith("edge_line_") and length <= 20000:
                    esrc[on, col] = 2 if r["_src"] else 1
                if mk == "edge_line_solid":
                    edge[on, col] = "solid"
                elif mk == "edge_line_broken":
                    edge[on, col] = "broken"
                elif mk == "edge_line_none":
                    edge[on, col] = ""
                elif mk == "yellow_none":
                    yellow[on, col] = 0
                elif mk == "edge_line_intermittent" and length < 20000:   # runs at bends only
                    edge[on & bend, col] = "solid"
                elif mk == "double_yellow":
                    yellow[on, col] = 2
                elif mk == "yellow_line":
                    yellow[on, col] = np.maximum(yellow[on, col], 1)
                elif mk == "painted_kerb_black_white":
                    kerb[on, col] = "rw" if "red" in (r.get("colour") or "") else "bw"
                elif mk == "kerb_white_painted":
                    kerb[on, col] = "w"
        return edge, yellow, kerb, esrc

    def build(self):
        from scenery import _runs
        c, sc, n, step = self.c, self.sc, self.n, self.step
        W = c["line_m"]
        rows = self.rows()
        mph = self.speed_limits()
        slow_zone = np.isfinite(mph) & (mph <= c["low_speed_mph"])
        ahead = max(1, int(c["bend_ahead_m"] / step))
        r_ahead = minimum_filter1d(self.radius, 2 * ahead + 1, mode="nearest")

        # ---- centre line type per row
        ctype = np.where(r_ahead < c["bend_radius_m"], "warning", "lane").astype(object)
        csrc = np.zeros(n, int)                            # 0 rule, 1 film log, 2 paint survey
        for length, r, on in rows:
            t = CENTRE.get(r["marking"])
            if not t or length > 50000:
                continue
            csrc[on] = 2 if r["_src"] else 1
            if t.endswith("!"):
                ctype[on] = t[:-1]
            elif t == "lane":
                ctype[on] = np.where(r_ahead[on] < c["lane_bend_radius_m"], "warning", "lane")
            elif t == "warning":
                ctype[on] = np.where(r_ahead[on] < c["bend_radius_m"], "warning", "lane")
            else:
                ctype[on] = t
        # ---- more than two lanes (markings.lanes in config/track.yaml): lane lines at fractions of the half width,
        # left positive; `centre: none` clears the centre line there (three lanes have no line down the middle)
        for ln_ in c.get("lanes") or []:
            a_, b_ = float(ln_["from_m"]), float(ln_["to_m"])
            on = (sc.st >= a_) & (sc.st <= b_)
            if not on.any():
                continue
            if ln_.get("centre") == "none":
                ctype[on] = "none"
            mark, gap = (4.0, 2.0) if ln_.get("kind", "warning") == "warning" else (2.0, 4.0)
            r0, r1 = float(np.where(on)[0][0]), float(np.where(on)[0][-1]) + 1
            for fr in ln_["at"]:
                self.dashes("line_white", r0, r1, lambda f, fr=fr: fr * self.half(f) - W / 2,
                            lambda f, fr=fr: fr * self.half(f) + W / 2, mark, gap)
                self.stats["lane_line_m"] = self.stats.get("lane_line_m", 0) + (r1 - r0) * step
            self.log.append(("lane_lines_x%d" % len(ln_["at"]), (r0 + r1) / 2, ln_.get("basis", "config")))
        km = lambda mask: round(float(mask.sum()) * step / 1000, 2)  # noqa: E731
        for t in ("lane", "warning", "double", "solid_broken", "broken_solid", "hatch", "none"):
            self.stats[f"centre_{t}_km"] = km(ctype == t)
        for k_, name in enumerate(("rule", "film_log", "survey")):
            self.stats[f"centre_from_{name}_pct"] = round(100.0 * float((csrc == k_).mean()), 1)

        def module(k, kind):
            low = slow_zone[k]
            return {"lane": (2.0, 4.0) if low else (3.0, 6.0), "warning": (4.0, 2.0) if low else (6.0, 3.0)}[kind]

        for t in ("lane", "warning"):
            for low in (True, False):
                for run in _runs((ctype == t) & (slow_zone == low)):
                    mark, gap = module(run[0], t)
                    self.dashes("line_white", run[0], run[-1] + 1, -W / 2, W / 2, mark, gap)
        for run in _runs(ctype == "double"):               # diagram 1013.1: two 100 mm lines, 175 mm apart
            a, b = run[0], run[-1] + 1
            self.band("line_white", a, b, 0.0875, 0.0875 + W)
            self.band("line_white", a, b, -0.0875 - W, -0.0875)
            if c["deflection_arrows_by_rule"] and not self.survey and (b - a) * step >= 150:   # the survey logs them
                for back in (25.0, 70.0):                   # diagram 1014, in the lane that must move back
                    self.arrow(a - back / step, -0.9, 6.0, +1, bend=0.9)
                    self.arrow(b + back / step, 0.9, 6.0, -1, bend=0.9)
                    self.log += [("deflection_arrow", a - back / step, "rule"), ("deflection_arrow", b + back / step, "rule")]
        for run in _runs(ctype == "solid_broken"):         # solid on the rider's left (film log rows: side not seen)
            a, b = run[0], run[-1] + 1
            self.band("line_white", a, b, 0.0875, 0.0875 + W)
            self.dashes("line_white", a, b, -0.0875 - W, -0.0875, 1.0, 5.0)
        for run in _runs(ctype == "broken_solid"):         # solid on the rider's right (paint survey)
            a, b = run[0], run[-1] + 1
            self.band("line_white", a, b, -0.0875 - W, -0.0875)
            self.dashes("line_white", a, b, 0.0875, 0.0875 + W, 1.0, 5.0)
        # T-081: a splitter hatch. It opens from the centre line over the first 60 % of its length and runs on
        # parallel to a square end at the junction (splitter), or the mirror of that (splitter_rev). Bars every 3 m
        # where it is wide enough. self.split_half: half its width per row, so a give-way line can stop at it.
        self.split_half = np.zeros(n)
        for t_ in ("splitter", "splitter_rev"):
            for run in _runs(ctype == t_):
                a, b = run[0], run[-1] + 1
                grow = max(0.6 * (b - a), 1e-6)

                def wide(f, a=a, b=b, grow=grow, rev=(t_ == "splitter_rev")):
                    d_ = (b - f) if rev else (f - a)
                    return SPLITTER_HALF_M * min(1.0, max(0.0, d_ / grow)) + W / 2
                for sgn in (1.0, -1.0):
                    self.band("line_white", a, b, *sorted_pair(lambda f, s=sgn: s * (wide(f) - W / 2),
                                                               lambda f, s=sgn: s * (wide(f) + W / 2), sgn))
                end = a if t_ == "splitter_rev" else b      # the square end, a line across
                self.band("line_white", min(end, end + (W / step if t_ == "splitter_rev" else -W / step)),
                          max(end, end + (W / step if t_ == "splitter_rev" else -W / step)), -wide(end), wide(end))
                for k_ in range(int(a), min(int(b) + 1, n)):
                    self.split_half[k_] = wide(k_ + 0.5 if k_ + 0.5 < b else b) + W / 2
                f = a + 1.5 / step
                while f < b - 1.2 / step:
                    w_ = wide(f) - W
                    if w_ > 0.3:
                        self.poly("line_white", [(f, -w_), (f + 0.3 / step, -w_), (f + (0.3 + 1.2 * w_) / step, w_), (f + 1.2 * w_ / step, w_)])
                    f += 3.0 / step
                self.stats["splitter_hatches"] = self.stats.get("splitter_hatches", 0) + 1
                self.log.append((t_ + "_hatch", (a + b) / 2, "seen (paint survey)"))
        for run in _runs(ctype == "hatch"):                # diagram 1040: tapering hatched centre
            a, b = run[0], run[-1] + 1
            taper = min(25.0, (b - a) * step / 3) / step

            def wide(f, a=a, b=b, taper=taper):
                return 0.75 * min(1.0, max(0.0, (f - a) / taper), max(0.0, (b - f) / taper)) + W / 2
            self.band("line_white", a, b, lambda f: wide(f) - W / 2, lambda f: wide(f) + W / 2)
            self.band("line_white", a, b, lambda f: -wide(f) - W / 2, lambda f: -wide(f) + W / 2)
            f = a + taper * 0.4
            while f < b - taper * 0.4:
                w_ = wide(f) - W
                if w_ > 0.2:
                    self.poly("line_white", [(f, -w_), (f + 0.35 / step, -w_), (f + (0.35 + 4 * w_) / step, w_), (f + 4 * w_ / step, w_)])
                f += (3.0 if slow_zone[min(int(f), n - 1)] else 6.0) / step

        # ---- edge lines, yellow lines, kerb paint, cycle lane (per side: column 0 = left, 1 = right)
        mouth = getattr(sc, "mouth", np.zeros((n, 2), bool))
        mouth_gw = getattr(sc, "mouth_gw", np.zeros((n, 2), bool))
        pit_side = getattr(sc, "pit_side", 0)
        edge, yellow, kerb, esrc = self.side_arrays(rows, r_ahead)
        for length, r, on in rows:
            mk, cols = r["marking"], [k for k, s_ in enumerate("LR") if r["side"] in ("B", s_)]
            for col in cols:
                if mk in ("surface_red", "surface_buff"):    # coloured surfacing over one lane (B: both)
                    sgn = 1.0 if col == 0 else -1.0
                    for run in _runs(on):
                        self.band("line_" + mk[8:], run[0], run[-1] + 1,
                                  *sorted_pair(lambda f, s=sgn: s * 0.1, lambda f, s=sgn: s * (self.half(f) - 0.1), sgn))
                    self.stats["coloured_surface_m"] = self.stats.get("coloured_surface_m", 0) + float(on.sum() * step)
                elif mk == "cycle_lane_green":
                    sgn = 1.0 if col == 0 else -1.0
                    for run in _runs(on):
                        a, b = run[0], run[-1] + 1
                        self.band("line_green", a, b, *sorted_pair(lambda f, s=sgn: s * (self.half(f) - 1.6), lambda f, s=sgn: s * (self.half(f) - 0.1), sgn))
                        self.band("line_white", a, b, *sorted_pair(lambda f, s=sgn: s * (self.half(f) - 1.75), lambda f, s=sgn: s * (self.half(f) - 1.6), sgn))
                        self.stats["cycle_lane_m"] = self.stats.get("cycle_lane_m", 0) + (b - a) * step
        for col, sgn in ((0, 1.0), (1, -1.0)):
            free = ~mouth[:, col]
            if col == pit_side:
                free &= ~sc.pit_rows
            ins = c["edge_inset_m"]

            def at(d0, d1, sgn=sgn):
                """Offsets d0..d1 metres inside the road edge on this side."""
                return sorted_pair(lambda f: sgn * (self.half(f) - d1), lambda f: sgn * (self.half(f) - d0), sgn)
            # where the survey saw the edge line, it runs on past drives and tracks (films): a solid line stops
            # only at a public road's mouth, and a broken line (diagram 1010, drawn across mouths and laybys)
            # does not stop; elsewhere every mapped mouth cuts it, as before
            seen_e = esrc[:, col] == 2
            pub = mouth_gw[:, col] | (sc.pit_rows if col == pit_side else False)
            free_s = np.where(seen_e, ~pub, free)
            free_b = np.where(seen_e, True, free)
            broken = edge[:, col] == "broken"
            broken0 = broken & free_b                     # T-135's report: every row the survey's broken line reaches
            dk = np.zeros(n, bool)
            ysd = c.get("yellow_side_dashes_are_kerb") or {}
            ysd = ysd if isinstance(ysd, dict) else {"enabled": bool(ysd)}
            if ysd.get("enabled", False):
                # T-101 fix 1 (19 Dec 2026, docs/yellow-lines.md fault 1): the survey's "white dashes beside double
                # yellow" are, nearly everywhere, the black-and-white blocks painted on the kerb with the yellows just
                # inside them; there is no white line on the carriageway (SEEN 2023 onboard 482.9 s Kirk Michael, 639.2 s
                # Sulby, 770.0 and 781.3 s Ramsey, 24.4 s Bray Hill; 2022 car film 1,336.9 and 2,158.0 s). So a broken
                # edge line under a yellow line is drawn as kerb paint (1 m black and white blocks at 0-0.15 m) where no
                # kerb paint is logged, and not as dashes; except where the frames show a plain kerb (plain_kerb_m:
                # neither) or a real broken edge line (keep_dashes_m). The same misreading was fixed on Bray Hill by hand
                # on 14 Dec (kerb_pass_14dec). false = the dashes of 0.40.4
                def listed(key):
                    m_ = np.zeros(n, bool)
                    for a_, b_, s_, *_ in ysd.get(key) or []:
                        if s_ == "LR"[col]:
                            m_ |= (sc.st >= float(a_) - 3.0) & (sc.st <= float(b_) + 3.0)
                    return m_
                dk = broken & (yellow[:, col] >= 1) & ~listed("keep_dashes_m")
                plain = listed("plain_kerb_m")
                for run in _runs(dk & free_b):
                    self.stats["yellow_side_dash_runs_removed"] = self.stats.get("yellow_side_dash_runs_removed", 0) + 1
                    self.stats["yellow_side_dash_m_removed_" + "LR"[col]] = (
                        self.stats.get("yellow_side_dash_m_removed_" + "LR"[col], 0) + len(run) * step)
                    self.log.append(("yellow_side_dashes_removed_" + "LR"[col] + ("_plain_kerb" if plain[run].all() else "_kerb_paint"),
                                     (run[0] + run[-1]) / 2, "%.0f m, T-101" % (len(run) * step)))
                self.stats["yellow_side_kerb_added_m"] = self.stats.get("yellow_side_kerb_added_m", 0) + float(
                    (dk & ~plain & (kerb[:, col] == "") & free_b).sum() * step)
                kerb[dk & ~plain & (kerb[:, col] == ""), col] = "bw"
                broken = broken & ~dk
            t135 = getattr(sc, "kerb_t135", None)
            prev_line = broken & free_b                     # T-135's report: what the switch off draws
            band0 = kerb[:, col] != ""
            if t135 is not None:
                # T-135 (scenery.kerb_edge_paint_t135; Chris, 20 Dec 2026, 07:44): a broken edge line read beside a raised
                # kerb the build stands is that kerb's black-and-white paint. pipeline/kerbstones.py paints the kerb's face
                # and top; here neither the dashes nor a flat band. false = the paint of lap 0.40.22
                gone_ = t135[:, col] & broken0
                self.stats["t135_dashes_removed_m_" + "LR"[col]] = round(float((gone_ & broken).sum() * step), 1)
                kf0 = getattr(sc, "kerb_forms", None)          # a band T-109 would not take away (no raised, none or dropped row)
                drawn_band = (kerb[:, col] != "") & (~np.isin(kf0.form[:, col], (1, 2, 3)) if kf0 is not None else True)
                self.stats["t135_band_removed_m_" + "LR"[col]] = round(float((t135[:, col] & drawn_band & free_b).sum() * step), 1)
                broken = broken & ~t135[:, col]
                kerb[t135[:, col], col] = ""
            t143 = getattr(sc, "kerb_t143", None)
            solid_t143 = np.zeros(n, bool)
            if t143 is not None:
                # T-143 (scenery.kerb_fixes_t143; docs/windows-findings.md 20 Dec "T-143"): what the 2023 frames settle
                # after T-135. plain_m: no dashes and no band (a plain kerb); line_m: the dashes drawn, whatever the survey
                # read, and no band; solid_m: a solid edge line instead of dashes, the kerb as it is. false = lap 0.40.24
                pl_, ln_, solid_t143 = t143["plain"][:, col], t143["line"][:, col], t143["solid"][:, col]
                self.stats["t143_dashes_removed_m_" + "LR"[col]] = round(float((broken & free_b & (pl_ | solid_t143)).sum() * step), 1)
                broken = ((broken & ~pl_) | (ln_ & free_b)) & ~solid_t143
                kerb[pl_ | ln_, col] = ""
                self.stats["t143_line_m_" + "LR"[col]] = round(float((broken & ln_).sum() * step), 1)
            kf_ = getattr(sc, "kerb_forms", None)
            if kf_ is not None:
                # T-109 (scenery.raised_kerbs_t109; docs/kerb-form.md, docs/windows-findings.md 19 Dec): the films show the
                # kerb paint on raised kerbstones (pipeline/kerbstones.py paints the stone), or none at all, or a kerb
                # dropped at a drive: no flat band on the tarmac there. Flush and unread rows keep the band. The yellow
                # lines then sit at their own inset, tight to the kerb, as where no kerb paint is logged.
                gone = np.isin(kf_.form[:, col], (1, 2, 3)) & (kerb[:, col] != "")
                self.stats["kerb_paint_to_raised_m"] = self.stats.get("kerb_paint_to_raised_m", 0) + float(
                    (gone & (kf_.form[:, col] == 1)).sum() * step)
                self.stats["kerb_paint_none_m"] = self.stats.get("kerb_paint_none_m", 0) + float(
                    (gone & (kf_.form[:, col] == 2)).sum() * step)
                self.stats["kerb_paint_dropped_m"] = self.stats.get("kerb_paint_dropped_m", 0) + float(
                    (gone & (kf_.form[:, col] == 3)).sum() * step)
                kerb[gone, col] = ""
            if t143 is None:
                for run in _runs((edge[:, col] == "solid") & free_s):
                    self.band("line_white", run[0], run[-1] + 1, *at(ins, ins + W))
                for run in _runs(broken & free_b):                                # diagram 1010
                    self.dashes("line_white", run[0], run[-1] + 1, *at(ins, ins + W), 1.0, 1.0)
            else:
                # T-143: the lines its runs place, each at its own inset (the frames: 0.15-1 m from the kerb); elsewhere as before
                ins_s = np.where(solid_t143 & np.isfinite(t143["inset_solid"][:, col]), t143["inset_solid"][:, col], ins)
                ins_b = np.where(t143["line"][:, col] & np.isfinite(t143["inset_line"][:, col]), t143["inset_line"][:, col], ins)
                sol = ((edge[:, col] == "solid") & free_s) | (solid_t143 & free_s)
                for v in np.unique(ins_s[sol]):
                    for run in _runs(sol & (ins_s == v)):
                        self.band("line_white", run[0], run[-1] + 1, *at(float(v), float(v) + W))
                for v in np.unique(ins_b[broken & free_b]):
                    for run in _runs(broken & free_b & (ins_b == v)):                 # diagram 1010
                        self.dashes("line_white", run[0], run[-1] + 1, *at(float(v), float(v) + W), 1.0, 1.0)
                self.stats["t143_solid_m_" + "LR"[col]] = round(float((solid_t143 & free_s & (edge[:, col] != "solid")).sum() * step), 1)
                edge[solid_t143 & free_s, col] = "solid"
            self.stats["edge_solid_km"] = self.stats.get("edge_solid_km", 0) + km((edge[:, col] == "solid") & free_s)
            self.stats["edge_broken_km"] = self.stats.get("edge_broken_km", 0) + km(broken & free_b)
            self._kerb_edge_rows(col, broken0, broken & free_b, dk, prev_line, band0)
            yi = c["yellow_inset_m"]
            free_y = ~pub if self.survey else free                          # yellows run across drives (films)
            yt = c.get("yellow_tight") or {}
            yrc = c.get("yellow_junction_returns") or {}
            if not yt.get("enabled", False) and not yrc.get("enabled", False):     # as 0.40.4
                for run in _runs((yellow[:, col] >= 1) & free_y):               # diagrams 1017 / 1018.1, 75 mm lines
                    self.band("line_yellow", run[0], run[-1] + 1, *at(yi, yi + 0.075))
                for run in _runs((yellow[:, col] == 2) & free_y):
                    self.band("line_yellow", run[0], run[-1] + 1, *at(yi + 0.15, yi + 0.225))
                self.stats["yellow_km"] = self.stats.get("yellow_km", 0) + km((yellow[:, col] >= 1) & free_y)
            else:
                # T-101 fix 3 (yellow_tight): the films show the pair tight to the kerb, the near line about 0.10-0.15 m
                # off it (ESTIMATED from the 75 mm lines in the 2022 car film at 106.5, 1,818 and 2,148 s); 0.40.4 drew it
                # 0.25 m off. Where kerb paint lies at 0-0.15 m the near line keeps clear of it.
                if yt.get("enabled", False):
                    yin = np.where(kerb[:, col] != "", float(yt.get("beside_kerb_paint_m", 0.20)), float(yt.get("inset_m", 0.12)))
                else:
                    yin = np.full(n, float(yi))
                yel, free_yc = yellow[:, col].copy(), free_y.copy()
                if yrc.get("enabled", False) and self.survey:
                    yel, free_yc = self.yellow_returns(col, sgn, yel, free_yc, yin, yrc)
                rows_ = np.arange(n)

                def aty(d0, d1, sgn=sgn, yin=yin):
                    return sorted_pair(lambda f: sgn * (self.half(f) - float(np.interp(f, rows_, yin)) - d1),
                                       lambda f: sgn * (self.half(f) - float(np.interp(f, rows_, yin)) - d0), sgn)
                for run in _runs((yel >= 1) & free_yc):
                    self.band("line_yellow", run[0], run[-1] + 1, *aty(0.0, 0.075))
                for run in _runs((yel == 2) & free_yc):
                    self.band("line_yellow", run[0], run[-1] + 1, *aty(0.15, 0.225))
                self.stats["yellow_km"] = self.stats.get("yellow_km", 0) + km((yel >= 1) & free_yc)
            # T-101: metres of yellow line along the course, per side (a report figure; the returns are counted apart)
            ym_ = (yel >= 1) & free_yc if (yt.get("enabled", False) or yrc.get("enabled", False)) else (yellow[:, col] >= 1) & free_y
            self.stats["yellow_course_" + "LR"[col] + "_m"] = round(float(ym_.sum() * step), 1)
            free_k = free_y          # painted kerbs run past drives too (review-v16q: 4 of 9.9 km surveyed were cut)
            for run in _runs((kerb[:, col] == "w") & free_k):
                self.band("line_white", run[0], run[-1] + 1, *at(0.0, 0.15))
            for code, dark in (("bw", "line_black"), ("rw", "line_red")):     # 1 m blocks
                for run in _runs((kerb[:, col] == code) & free_k):
                    for f in range(run[0], run[-1] + 1):
                        block = int(sc.st[f] // 1.0) % 2
                        self.band("line_white" if block else dark, f, f + 1, *at(0.0, 0.15))
            self.stats["kerb_paint_m"] = self.stats.get("kerb_paint_m", 0) + float(((kerb[:, col] != "") & free_k).sum() * step)
            # side-road mouths: the give-way line (diagram 1003) where a public road joins, by rule
            # the paint survey: a mouth seen with a give-way or stop line, or seen with none (med/high confidence)
            seen = {m_: [float(np.where(on)[0].mean()) for _, r, on in rows if r["marking"] == m_ and r["side"] == "LR"[col]]
                    for m_ in ("side_give_way", "side_stop", "side_no_line")}
            if c["give_way_at_side_roads"]:
                # v16r (Chris, v16q: "give-way lines protrude into the circuit at junctions"). The line belongs
                # to the side road: it is painted on the mouth's own tarmac, across the side road, from 0.05 m
                # beyond the course's edge outwards (diagram 1003: two 200 mm broken lines 300 mm apart), and
                # only as long as the mouth that scenery.junctions() built (side-road width plus its splays).
                # Before, it was drawn 0 to 0.7 m INSIDE the course's edge, 0.45 m past the edge line, along a
                # mask up to 12 m long whether or not a mouth was built there.
                def beyond_edge(d0, d1, sgn=sgn):
                    return sorted_pair(lambda f: sgn * (self.half(f) + d0), lambda f: sgn * (self.half(f) + d1), sgn)
                mouths = [(row, span, cls) for cls, row, c_, span in getattr(sc, "_mouths", []) if c_ == col
                          and not (col == pit_side and sc.pit_rows[row])]
                public = np.zeros(n, bool)
                for row, span, cls in mouths:
                    if cls in GIVE_WAY_CLASSES:
                        public[max(row - span, 0):min(row + span + 1, n)] = True
                # T-009: no give-way line across a junction layout's mouth (signalled; it paints its own stop lines)
                jl_ = getattr(sc, "junction_layouts", None)
                owned = jl_.contact_rows(sc)[:, col] if jl_ is not None else np.zeros(n, bool)
                if owned.any():
                    from scipy.ndimage import binary_dilation
                    owned = binary_dilation(owned, np.ones(2 * int(round(12.0 / step)) + 1, bool))
                    self.stats["side_road_give_ways_junction_layout"] = int((public & owned).any())
                    public &= ~owned
                    seen = {k_: [g for g in v_ if not owned[int(round(min(max(g, 0), n - 1)))]] for k_, v_ in seen.items()}
                spans = []
                for run in _runs(public):
                    a, b = float(run[0]), float(run[-1] + 1)
                    mid = (a + b) / 2
                    hit = lambda lst, a=a, b=b: any(a - 25 / step <= g <= b + 25 / step for g in lst)   # noqa: E731
                    if hit(seen["side_no_line"]) and not hit(seen["side_give_way"] + seen["side_stop"]):
                        self.stats["side_road_give_ways_removed_seen"] = self.stats.get("side_road_give_ways_removed_seen", 0) + 1
                        continue
                    spans.append((a, b, "survey" if hit(seen["side_give_way"] + seen["side_stop"]) else "rule",
                                  hit(seen["side_stop"])))
                for g in seen["side_give_way"] + seen["side_stop"]:   # seen at a mouth the map calls a drive or track
                    if any(a - 25 / step <= g <= b + 25 / step for a, b, *_ in spans):
                        continue
                    close = [(abs(row - g), row, span) for row, span, cls in mouths if abs(row - g) * step <= 25]
                    if close:
                        _, row, span = min(close)
                        spans.append((float(max(row - span, 0)), float(min(row + span + 1, n)), "survey", g in seen["side_stop"]))
                    else:                                             # no mouth built there: nothing to paint it on
                        self.stats["side_road_give_ways_seen_no_mouth"] = self.stats.get("side_road_give_ways_seen_no_mouth", 0) + 1
                        self.log.append(("give_way_side_road_not_drawn_no_mouth", g, "seen (paint survey)"))
                # 14 Dec 2026 (Chris: "the double dashed white line runs all the way across the junction in many
                # places; a typical junction would only use this half way across"). The line ran from one end of the
                # mouth to the other (side-road width plus both bellmouth splays). TSM chapter 5 (diagram 1003): on a
                # two-way side road it covers the approach half only, from the kerb to the side road's centre line,
                # with a short centre line running back from it; the exit half is unmarked. Traffic keeps left, so
                # the approach half of a road joining on the left is the one further along the lap, and on the right
                # the one before. data/give_way_width.csv: mouths a film shows painted the whole way (wide mouths).
                full_at = self.give_way_widths("LR"[col])
                for a, b, basis, stop in spans:
                    a, b = a + 0.5 / step, b - 0.5 / step
                    mid = (a + b) / 2
                    if stop:                                           # diagram 1002.1: one 300 mm solid line
                        self.band("line_white", a, b, *beyond_edge(0.05, 0.35))
                        self.log.append(("stop_line_side_road", mid, "seen"))
                        if c.get("stop_word_at_side_roads", True):
                            # diagram 1022: STOP on the approach half, read by traffic coming out of the side road
                            # (review-v0.24.0: the films show the word at the stop lines; 14 Dec 2026). The approach
                            # half lies further along the lap on the left, before on the right (as the give-way line).
                            centres = sorted(float(r_) for r_, _, _ in mouths if a - 1 <= r_ <= b + 1) or [mid]
                            r_ = min(centres, key=lambda x: abs(x - mid))
                            f_ = r_ + (1.4 if col == 0 else -1.4) / step
                            self.text_across("line_white", "STOP", f_, sgn * (self.half(f_) + 0.35 + 1.2 + 0.8), 0.3, 1.6, sgn)
                            self.stats["side_road_stop_words"] = self.stats.get("side_road_stop_words", 0) + 1
                    else:
                        full = (not c["give_way_half_width"]
                                or any(a - 25 / step <= g <= b + 25 / step for g in full_at))
                        if full:
                            parts = [(a, b)]
                            self.stats["side_road_give_ways_full_width"] = self.stats.get("side_road_give_ways_full_width", 0) + 1
                        else:
                            # the side road's centre: the mouth centre(s) scenery.junctions() built in this span
                            centres = sorted(float(r_) for r_, _, _ in mouths if a - 1 <= r_ <= b + 1) or [mid]
                            parts = []
                            for k_, r_ in enumerate(centres):
                                lo_ = max(a, (centres[k_ - 1] + r_) / 2) if k_ else a     # mouths that run together
                                hi_ = min(b, (r_ + centres[k_ + 1]) / 2) if k_ + 1 < len(centres) else b
                                cut = r_ + (0.05 if col == 0 else -0.05) / step
                                part = (cut, hi_) if col == 0 else (lo_, cut)
                                if (part[1] - part[0]) * step >= 1.0:
                                    parts.append(part)
                                cl = c["give_way_centre_m"]
                                if cl > 0:                            # centre line back from the give-way line
                                    self.band("line_white", r_ - 0.05 / step, r_ + 0.05 / step, *beyond_edge(0.75, 0.75 + cl))
                            self.stats["side_road_give_ways_half_width"] = self.stats.get("side_road_give_ways_half_width", 0) + 1
                        for pa, pb in parts:
                            self.dashes("line_white", pa, pb, *beyond_edge(0.05, 0.25), 0.6, 0.3, phase=pa)
                            self.dashes("line_white", pa, pb, *beyond_edge(0.55, 0.75), 0.6, 0.3, phase=pa)
                        self.log.append(("give_way_side_road" + ("" if full else "_half"), mid,
                                         "seen (paint survey)" if basis == "survey" else "rule"))
                    self.stats["side_road_give_ways"] = self.stats.get("side_road_give_ways", 0) + 1
                    if basis == "survey":
                        self.stats["side_road_give_ways_seen"] = self.stats.get("side_road_give_ways_seen", 0) + 1
                self.stats.setdefault("side_road_give_ways_on_carriageway", 0)   # by construction; was every one of them
            for k_, name in enumerate(("rule", "film_log", "survey")):
                self.stats[f"edge_from_{name}_pct"] = round(self.stats.get(f"edge_from_{name}_pct", 0)
                                                           + 50.0 * float((esrc[:, col] == k_).mean()), 1)

        # ---- single items from the films
        for length, r, on in rows:
            mk = r["marking"]
            mid = float(np.where(on)[0].mean())
            src = "seen (paint survey)" if r["_src"] else "seen"
            if mk == "road_arrow" and r["_src"]:            # lane arrow, for race-direction traffic unless noted
                d_ = -1 if re.search(r"opposing|oncoming", r.get("notes") or "") else +1
                h_ = self.half(mid)
                # which lane: a lane line (markings.lanes) at half the half width splits the race half in two; an
                # L arrow is then in the outer lane, a C arrow in the inner one; R = a right-turn pocket by the centre
                split = any(float(l_["from_m"]) <= sc.st[int(mid)] <= float(l_["to_m"]) and 0.5 in l_["at"]
                            for l_ in c.get("lanes") or [])
                if d_ < 0:
                    o_ = -h_ / 2
                elif r["side"] == "R":                      # right-turn pocket beside the centre line or island
                    o_ = 1.5
                elif split:
                    o_ = 0.75 * h_ if r["side"] == "L" else 0.25 * h_
                else:
                    o_ = h_ / 2
                v_ = r.get("value") or ""
                if v_ in ("turn_left", "turn_right"):
                    self.turn_arrow(mid - d_ * 3.0 / step, o_, 6.0, d_, +1 if v_ == "turn_left" else -1)
                else:
                    self.arrow(mid - d_ * 2.25 / step, o_, 4.5, d_)
                self.log.append((mk if v_ not in ("turn_left", "turn_right") else "road_arrow_" + v_, mid, src))
            elif mk in ("deflection_arrow_large", "road_arrow"):
                self.arrow(mid, -0.9, 6.0 if mk == "deflection_arrow_large" else 4.5, +1, bend=0.9)
                self.log.append((mk, mid, src))
            elif mk in ("give_way_course", "give_way_mini_course", "stop_course", "signal_stop_line"):   # across one lane of the course
                if mk == "signal_stop_line" and r.get("confidence") == "low":
                    continue
                f = float(np.where(on)[0][0])
                notes = r.get("notes") or ""
                d_ = -1 if re.search(r"opposing|oncoming", notes) else +1      # the lane it stops
                lo, hi = (0.15, self.half(f) - 0.2) if d_ > 0 else (-self.half(f) + 0.2, -0.15)
                if mk == "give_way_course":
                    self.give_way_across(f, lo, hi, d_)
                elif mk == "give_way_mini_course":          # from the splitter hatch (if any) to the lane's edge
                    sh = float(getattr(self, "split_half", np.zeros(n))[min(int(f), n - 1)])
                    if sh > 0:
                        lo, hi = (sh + 0.1, hi) if d_ > 0 else (lo, -sh - 0.1)
                    self.give_way_mini(f, lo, hi, d_)
                else:                                       # diagram 1001 (signals) / 1002.1: 200-300 mm solid
                    wd = 0.3 if mk == "stop_course" else 0.2
                    self.band("line_white", f - (wd / step if d_ < 0 else 0), f + (wd / step if d_ > 0 else 0), lo, hi)
                    if mk == "stop_course" and re.search(r"\bSTOP\b", notes):
                        self.text("line_white", "STOP", f - d_ * 4.0 / step, (lo + hi) / 2, 0.42, 1.6, d_)
                self.log.append((mk, f, src))
            elif mk == "pelican_zigzag":                    # zig-zags (diagram 1001.3) on both edges and the centre
                # 13 Dec 2026 (line-paint check): placed either side of the crossing, which starts at the race-direction
                # signal stop line the survey logged in or beside the zig-zag span (film), and is 7 m long (stop line,
                # studs, opposing stop line; TSRGD sizes, ESTIMATED); before, eight marks on the edges only, centred
                # on the span, ran through the crossing
                f0, f1 = float(np.where(on)[0][0]), float(np.where(on)[0][-1])
                stops = [(float(np.where(o2)[0][0]), r2.get("confidence") == "low") for _, r2, o2 in rows
                         if r2.get("kind") == "crossing" and r2.get("value") == "signal_stop_line"
                         and f0 - 12 / step <= np.where(o2)[0][0] <= f1 + 2 / step]
                fs, low_ = min(stops, key=lambda g: abs(g[0] - (f0 + f1) / 2)) if stops else ((f0 + f1) / 2 - 3.5 / step, True)
                fe = fs + 7.0 / step
                self.crossing_zigzags(fs, fe, ctype)
                if low_:                                    # race-direction stop line: the survey's row is not drawn
                    self.band("line_white", fs, fs + 0.2 / step, 0.15, self.half(fs) - 0.2)
                if not any(abs(g - fe) < 4 / step for g, _ in stops):    # opposing stop line (diagram 1001)
                    self.band("line_white", fe - 0.2 / step, fe, -self.half(fe) + 0.2, -0.15)
                self.log.append((mk, (fs + fe) / 2, src))
            elif mk == "word":                              # carriageway words the survey read (diagram 1024 letters)
                # only words the survey places in a lane of the course (many are on side roads, off the course)
                notes = r.get("notes") or ""
                lane = re.search(r"opposing|oncoming|race-direction lane|in the lane", notes)
                word = (r.get("value") or "").strip().upper() or (re.match(r"[A-Z]+", notes) or [""])[0]
                if not lane or not word or len(word) > 6 or any(ch not in FONT for ch in word):
                    continue
                d_ = -1 if re.search(r"opposing|oncoming", notes) else +1
                self.text("line_white", word, mid, d_ * self.half(mid) / 2, 0.42, 1.6, d_)
                self.log.append((f"word_{word}", mid, src))
            elif mk == "bus_stop_bay":                      # diagram 1025.1: yellow bay with BUS STOP, 2.7 m wide
                if r.get("confidence") == "low":
                    continue
                f0, f1 = float(np.where(on)[0][0]), float(np.where(on)[0][-1]) + 1
                if (f1 - f0) * step < 12:
                    f0, f1 = (f0 + f1) / 2 - 6 / step, (f0 + f1) / 2 + 6 / step
                sgn = 1.0 if r["side"] == "L" else -1.0
                hm = self.half((f0 + f1) / 2)
                if self.c.get("bus_bay_v2", False):
                    # markings.bus_bay_v2 (0.35.1, review-v0.35.0 section 7.4): both films show the bay's lane-side line
                    # BROKEN (short yellow dashes, about 1 m with 1 m gaps) and BUS STOP lettered ALONG the bay, read
                    # from the footway (letter tops towards the road's middle; on the left STOP first along the lap, then BUS).
                    # SEEN Crosby 7,555-7,590 L (2022 496.9 s, 2023 164.7 s) and Union Mills 4,191-4,223 L (2023
                    # 111.9 s). ESTIMATED: dash lengths and letter size (about 1.5 m tall, the bay's width less margins).
                    # false = as 0.35.0 (solid line, the words across the lane read from the saddle).
                    self.dashes("line_yellow", f0, f1, *sorted((sgn * (hm - 2.7), sgn * (hm - 2.6))), 1.0, 1.0, phase=f0)
                    for f in (f0, f1 - 0.1 / step):
                        self.band("line_yellow", f, f + 0.1 / step, *sorted((sgn * (hm - 2.7), sgn * (hm - 0.2))))
                    mid_ = (f0 + f1) / 2
                    if self.c.get("bus_bay_driver_text", True):
                        # T-042 (Chris, 17 Dec drive: "bus stop text needs rotating to read from driver's view"):
                        # each word ACROSS the bay, letters upright to the traffic using that side, BUS the farther
                        # word and STOP the nearer. SEEN 2022 car film 496.7 s (Crosby 7,560 m L: BUS beyond STOP,
                        # both reading left to right from the driver's seat). Right-hand bays serve the opposing lane,
                        # so they read for traffic going against the lap, as on the real road. ESTIMATED: letter size
                        # (0.42 m wide so STOP fits the 2.5 m bay, 1.6 m long) and the 2.2 m between word centres.
                        # false = as 0.35.1-0.36.0 (lettered along the bay, read from the footway).
                        d_ = +1 if sgn > 0 else -1
                        self.text("line_yellow", "BUS", mid_ + d_ * 1.1 / step, sgn * (hm - 1.45), 0.42, 1.6, d_, thick=0.16)
                        self.text("line_yellow", "STOP", mid_ - d_ * 1.1 / step, sgn * (hm - 1.45), 0.42, 1.6, d_, thick=0.16)
                    else:
                        self.text_across("line_yellow", "BUS", mid_ + sgn * 1.7 / step, sgn * (hm - 1.45), 0.5, 1.5, sgn, thick=0.16)
                        self.text_across("line_yellow", "STOP", mid_ - sgn * 1.7 / step, sgn * (hm - 1.45), 0.5, 1.5, sgn, thick=0.16)
                    self.stats["bus_bays_v2"] = self.stats.get("bus_bays_v2", 0) + 1
                    self.log.append((mk, (f0 + f1) / 2, src))
                    continue
                self.band("line_yellow", f0, f1, *sorted((sgn * (hm - 2.7), sgn * (hm - 2.6))))
                for f in (f0, f1 - 0.1 / step):
                    self.band("line_yellow", f, f + 0.1 / step, *sorted((sgn * (hm - 2.7), sgn * (hm - 0.2))))
                self.text("line_yellow", "BUS", (f0 + f1) / 2 + 1.2 / step, sgn * (hm - 1.4), 0.3, 1.0, +1 if sgn > 0 else -1)
                self.text("line_yellow", "STOP", (f0 + f1) / 2 - 1.2 / step, sgn * (hm - 1.4), 0.3, 1.0, +1 if sgn > 0 else -1)
                self.log.append((mk, (f0 + f1) / 2, src))
            elif mk == "yellow_box_hatch":                 # diagram 1043, on the lane the row names
                sgn = 1.0 if r["side"] == "L" else -1.0
                h = self.half(mid)
                lo, hi = sorted((sgn * 0.25, sgn * (h - 0.3)))
                a, b = mid - 5 / step, mid + 5 / step
                for o0, o1 in ((lo, lo + 0.15), (hi - 0.15, hi)):
                    self.band("line_yellow", a, b, o0, o1)
                for f0 in (a, b - 0.15 / step):
                    self.band("line_yellow", f0, f0 + 0.15 / step, lo, hi)
                span = hi - lo
                for j in np.arange(-span, 10.0, 2.0):
                    for flip in (1, -1):
                        p = [(j, 0.0), (j + 0.15, 0.0), (j + 0.15 + span, span), (j + span, span)]
                        q = _clip(_clip(p, 0, 0.0, True), 0, 10.0, False)
                        if len(q) >= 3:
                            self.poly("line_yellow", [(a + x / step, (lo + y) if flip > 0 else (hi - y)) for x, y in q])
                self.log.append((mk, mid, "seen"))
            elif mk == "zebra_zigzag":                     # zebra (diagram 1001) with zig-zags (1001.3)
                # 13 Dec 2026: zig-zags on the centre too (Kirk Michael, film 479.7 s, 491.0 s), as far as the
                # survey's centre zig-zag rows run (4 to 36 m a side); before, on the edges only
                self.zebra(int(mid))
                self.crossing_zigzags(mid - 3.0 / step, mid + 3.0 / step, ctype)
                self.log.append(("zebra_crossing", mid, "seen"))
            elif mk == "roundabout_approach" and not self.survey:   # by rule; the survey logs the real ones
                f = float(np.where(on)[0][0]) + 35 / step
                if getattr(self, "_quarterbridge", None) is not None:
                    f = self._quarterbridge - 15 / step
                self.give_way_across(f, 0.15, self.half(f) - 0.2, +1)
                self.log.append(("give_way_course_lane", f, "rule"))

        # ---- mini-roundabouts on the course (diagram 1003.4: a white disc), from the roadside log
        for s_m in ([] if self.survey and c.get("mini_roundabouts") else self.log_stations("mini_roundabout")):
            f = float(np.argmin(np.abs(self.s_map - s_m)))
            ang = np.linspace(0, 2 * np.pi, 17)[:-1]
            self.poly("line_white", [(f + 1.5 * math.sin(a_) / step, 1.5 * math.cos(a_)) for a_ in ang])
            self.log.append(("mini_roundabout", f, "seen"))
            self.stats["mini_roundabouts"] = self.stats.get("mini_roundabouts", 0) + 1

        # mini-roundabout discs off the centre line (markings.mini_roundabouts: [station_m, offset_m, diameter_m, basis])
        # T-033: a junction layout with discs of its own (data/junction_layouts.yaml islands, kind mini) replaces the
        # entries inside it; its discs are clipped at the course's edge (the layout paints the rest on its pad), not shrunk
        jl_ = getattr(sc, "junction_layouts", None)
        discs = [(*d_[:3], d_[3] if len(d_) > 3 else "config", False) for d_ in c.get("mini_roundabouts") or []]
        if jl_ is not None and hasattr(jl_, "mini_discs"):
            discs = jl_.mini_discs(sc.pe, sc.pn, sc.st, c.get("mini_roundabouts") or [])
        for s_m, o_m, dia, why_, clip in discs:
            why = [why_]
            if not (sc.st[0] <= s_m <= sc.st[-1]):
                continue
            f = float(np.interp(s_m, sc.st, np.arange(n)))
            r_ = float(dia) / 2 if clip else min(float(dia) / 2, self.half(f) - abs(float(o_m)) - 0.3)
            if r_ < 0.5:
                continue
            ang = np.linspace(0, 2 * np.pi, 21)[:-1]
            ring = [(f + r_ * math.sin(a_) / step, float(o_m) + r_ * math.cos(a_)) for a_ in ang]
            for k_ in range(len(ring)):                    # a fan, cut at mesh rows and columns by poly()
                tri = [(f, float(o_m)), ring[k_], ring[(k_ + 1) % len(ring)]]
                if clip:                                   # inside the course's edges only
                    h_ = self.half(f) - 0.15
                    tri = _clip(_clip(tri, 1, -h_, True), 1, h_, False)
                    if len(tri) < 3:
                        continue
                self.poly("line_white", tri)
            self.log.append(("mini_roundabout", f, why[0] if why else "config"))
            self.stats["mini_roundabouts"] = self.stats.get("mini_roundabouts", 0) + 1

        # ---- speed roundels where the mapped limit changes
        if c["speed_roundels"]:
            v = np.where(np.isfinite(mph), mph, -1.0)
            change = np.where(np.diff(v) != 0)[0] + 1
            bounds = np.r_[0, change, n]
            minlen = c["roundel_min_zone_m"] / step
            for a, b, nxt in zip(bounds[:-1], bounds[1:], list(bounds[2:]) + [n]):
                if b >= n or (b - a) < minlen or (nxt - b) < minlen:
                    continue
                before, after = v[b - 1], v[b]
                if 0 < after <= c["roundel_max_mph"]:
                    self.roundel(b + 8 / step, self.half(b) / 2, after, +1)
                    self.log.append((f"roundel_{int(after)}", b + 8 / step, "rule (mapped limit)"))
                if 0 < before <= c["roundel_max_mph"]:
                    self.roundel(b - 8 / step, -self.half(b) / 2, before, -1)
                    self.log.append((f"roundel_{int(before)}", b - 8 / step, "rule (mapped limit)"))
        for s_ in c["slow"]:
            f = float(np.searchsorted(sc.st, s_))
            self.text("line_white", "SLOW", f, self.half(f) / 2, 0.42, 1.6, +1)      # diagram 1024
            self.log.append(("SLOW", f, "config"))
        self.stats["speed_limit_known_km"] = km(np.isfinite(mph))
        # ---- T-104: the tramway's rails across the course at the Bungalow, as flush grooves (its own switch)
        self.tram_grooves()
        # ---- T-071 third part: paint placed round a landmark roundabout (Governor's Bridge), one switch each
        for key in RING_PAINT_KEYS:
            self.ring_paint(key)
        self.stats["items"] = len(self.log)
        tris = sum(m.tris for (name, _), m in self.lay.parts.items() if name.startswith(self.kind + "_"))
        self.stats["triangles"] = int(tris)
        return {k: (int(v) if float(v).is_integer() else round(float(v), 2)) for k, v in self.stats.items()}

    def map_zebra(self, i):
        """A zebra the map has (scenery.py): drawn only where the paint survey logged no crossing within 30 m (Kirk
        Michael 22,956 m doubled the surveyed zebra at 22,967 m; 13 Dec 2026)."""
        if getattr(self, "survey", False):
            st = self.sc.st[min(max(int(i), 0), self.n - 1)]
            root = getattr(self.sc, "work", self.sc.root)
            for r in csv.DictReader((root / "data/road_paint_survey.csv").open(encoding="utf-8")):
                if r.get("film") == "video_car2022" and "[car2022 paint]" not in (r.get("notes") or ""):
                    continue                                   # the 2022 film's rows count only where applied
                if r["kind"] == "crossing" and abs(float(r["station_from_m"]) - st) <= 30:
                    self.stats["map_zebras_skipped_surveyed"] = self.stats.get("map_zebras_skipped_surveyed", 0) + 1
                    return
        self.zebra(i)
        self.log.append(("zebra_crossing", float(i), "map"))

    def zebra(self, i):
        h = self.half(i)
        for o in np.arange(-h + 0.3, h - 0.8, 1.0):
            self.band("line_white", i - 1.25 / self.step, i + 1.25 / self.step, float(o), float(o) + 0.5)

    # ------------------------------------------------------------------ T-071: paint placed round a landmark roundabout
    def _ring_frame(self, name):
        """(x, y, away, zpad) of a landmark roundabout (config/landmarks.yaml, type roundabout) on this build: its
        centre moved off the map point exactly as landmarks._roundabout moves it (landmarks.roundabout_centre), the
        bearing `away` from the course to it, and zpad(e, n), the height of the landmark's flat junction pad (the
        course's edge height on the island's side, eased to the local edge height within join_m of the course's
        edge, as landmarks._roundabout builds it). None when the landmark is missing, off or not on this build."""
        import yaml
        import landmarks
        cache = getattr(self, "_ring_cache", None)
        if cache is None:
            cache = self._ring_cache = {}
        if name in cache:
            return cache[name]
        sc = self.sc
        root = Path(__file__).resolve().parents[1]
        items = yaml.safe_load((root / "config/landmarks.yaml").read_text(encoding="utf-8")) or {}
        items = items.get("landmarks", items) if isinstance(items, dict) else items
        it = next((x for x in items or [] if isinstance(x, dict) and x.get("name") == name
                   and x.get("type") == "roundabout"), None)
        cache[name] = None
        if it is None or not it.get("enabled", True):
            return None
        x0, y0 = float(it["point"][0]), float(it["point"][1])
        d2 = (np.asarray(sc.pe) - x0) ** 2 + (np.asarray(sc.pn) - y0) ** 2
        k0 = int(np.argmin(d2))
        if d2[k0] > 40.0 ** 2 or k0 < 20 or k0 > self.n - 20:
            return None                                    # not on this build (or too near its ends)
        x, y, away, k = landmarks.roundabout_centre(sc.pe, sc.pn, sc.le, sc.ln, sc.half, x0, y0,
                                                    float(it.get("radius_m", 4.5)), float(it.get("clear_m", 0.3)))
        ke = np.array([sc.pe[k] + math.cos(away) * sc.half[k], sc.pn[k] + math.sin(away) * sc.half[k]])
        zc = float(self.surface(np.array([ke[0]]), np.array([ke[1]]))[0]) + float(it.get("pad_lift_m", 0.0))
        join = float(it.get("join_m", 3.0))
        near = np.flatnonzero(d2 < 60.0 ** 2)

        def zpad(e, n_):
            kk = near[int(np.argmin(np.hypot(sc.pe[near] - e, sc.pn[near] - n_)))]
            g_ = float(np.hypot(sc.pe[kk] - e, sc.pn[kk] - n_) - sc.half[kk])
            if g_ >= join:
                return zc
            u_ = np.array([e - sc.pe[kk], n_ - sc.pn[kk]])
            u_ /= max(float(np.linalg.norm(u_)), 1e-9)
            ep = np.array([sc.pe[kk], sc.pn[kk]]) + u_ * sc.half[kk]
            ze = float(self.surface(np.array([ep[0]]), np.array([ep[1]]))[0])
            w_ = float(np.clip(g_ / join, 0.0, 1.0))
            return ze * (1 - w_) + zc * w_
        cache[name] = (x, y, away, zpad)
        return cache[name]

    def _fo(self, k, p):
        """(row, offset) of a grid point p lying between rows k and k + 1 (the inverse of pt() there)."""
        sc = self.sc
        c0, c1 = np.array([sc.pe[k], sc.pn[k]]), np.array([sc.pe[k + 1], sc.pn[k + 1]])
        t0, t1 = np.array([sc.te[k], sc.tn[k]]), np.array([sc.te[k + 1], sc.tn[k + 1]])
        d0, d1 = float((p - c0) @ t0), float((p - c1) @ t1)
        t = float(np.clip(d0 / (d0 - d1), 0.0, 1.0)) if abs(d0 - d1) > 1e-9 else 0.0
        c = c0 * (1 - t) + c1 * t
        l_ = np.array([sc.le[k], sc.ln[k]]) * (1 - t) + np.array([sc.le[k + 1], sc.ln[k + 1]]) * t
        l_ /= max(float(np.linalg.norm(l_)), 1e-9)
        return (k + t, float((p - c) @ l_))

    def world_paint(self, mat, geom, zpad, reach_m=30.0, beyond=True):
        """Paint a convex grid polygon (shapely) on the course and, beyond its edge, on a level pad: cut into the
        strips between mesh rows; the part on the carriageway follows the road surface (poly()), the part beyond
        the edge lies at zpad(e, n) (a roundabout's junction pad); beyond=False: the carriageway only.
        Returns the painted area, m2."""
        from shapely.geometry import Polygon
        sc = self.sc
        cx, cy = geom.centroid.x, geom.centroid.y
        rows = np.flatnonzero((np.asarray(sc.pe) - cx) ** 2 + (np.asarray(sc.pn) - cy) ** 2 < (reach_m + geom.length) ** 2)
        area = 0.0
        for k in rows:
            if k + 1 >= self.n:
                continue
            c0, c1 = np.array([sc.pe[k], sc.pn[k]]), np.array([sc.pe[k + 1], sc.pn[k + 1]])
            l0, l1 = np.array([sc.le[k], sc.ln[k]]), np.array([sc.le[k + 1], sc.ln[k + 1]])
            h0, h1 = float(sc.half[k]), float(sc.half[k + 1])
            for lo, hi, on in ((-h0, None, True), (None, reach_m, False)):
                if not (on or beyond):
                    continue
                if on:
                    q = Polygon([c0 - l0 * h0, c0 + l0 * h0, c1 + l1 * h1, c1 - l1 * h1])
                else:
                    q = Polygon([c0 + l0 * h0, c0 + l0 * hi, c1 + l1 * hi, c1 + l1 * h1])
                if not q.is_valid or q.area < 1e-6:
                    continue
                piece = geom.intersection(q)
                if piece.is_empty or piece.area < 1e-4 or piece.geom_type != "Polygon":
                    continue
                pc = piece.centroid                        # each piece once: by the strip of its nearest row
                kn = int(np.argmin((np.asarray(sc.pe) - pc.x) ** 2 + (np.asarray(sc.pn) - pc.y) ** 2))
                if kn not in (k, k + 1):
                    continue
                area += piece.area
                pts = list(piece.exterior.coords)[:-1]
                if on:
                    fo = [self._fo(k, np.array(p_)) for p_ in pts]
                    # the strip's rows exactly (the inverse is clipped to [k, k + 1]), then the surface follows the mesh
                    self.poly(mat, fo)
                else:
                    m = self.lay.mesh(self.kind, mat, sc.pe[k], sc.pn[k])
                    v = [self.P(p_[0], p_[1], zpad(p_[0], p_[1]) + self.c["lift_m"]) for p_ in pts]
                    tint = self.wear_tint(mat, k + 0.5, h0 + 1.0)
                    for j in range(1, len(v) - 1):
                        m.face([v[0], v[j], v[j + 1]], np.array([0, 0, 1.0]), tint=tint)
        return area

    def tram_grooves(self):
        """T-104 (markings.tram_rail_grooves_t104): the Snaefell Mountain Railway's rails across the course at the
        Bungalow, as the films show them from the road: a dark flangeway groove beside each running rail of every
        mapped tramway track that crosses the carriageway within window_m. SEEN April 2025 360 lap 3,146.25-3,146.75 s
        (looking down): two tracks across the whole road, each rail a grey head between two thin dark lines (about
        0.13-0.15 m in all against the double white's 100 mm lines). landmarks.py lays the rails'
        heads in the road's own grey, so they do not read. Paint only: flush (lift_m over the road, as every marking),
        not collidable, cut to the carriageway; the road's mesh, heights and grip are untouched.
        ESTIMATED: the dark lines' widths (groove_m, field_joint_m) and darkness (material). Returns the painted area, m2."""
        g = self.c.get("tram_rail_grooves_t104") or {}
        g = g if isinstance(g, dict) else {"enabled": bool(g)}
        if not g.get("enabled", False):
            return 0.0
        import shapely
        from shapely.geometry import LineString
        from scenery import load
        sc = self.sc
        lo_m, hi_m = (float(v) for v in g.get("window_m", [49550, 49750]))
        on = (np.asarray(sc.st) >= lo_m) & (np.asarray(sc.st) <= hi_m)
        if not on.any():
            return 0.0
        idx = np.flatnonzero(on)
        near = LineString(np.c_[np.asarray(sc.pe)[idx], np.asarray(sc.pn)[idx]]) if len(idx) > 1 else None
        root = getattr(sc, "work", sc.root)
        if near is None:
            return 0.0
        carriage = near.buffer(float(np.max(sc.half[idx])) + 0.5)
        classes = tuple(g.get("classes", ["light_rail"]))
        segs = load(root / "data/raw/iom_segments.parquet", carriage,
                    lambda r: r["subtype"] == "rail" and r["class"] in classes)
        gauge, rail_h = float(g.get("gauge_m", 1.067)), float(g.get("rail_half_m", 0.035))
        w, wf = float(g.get("groove_m", 0.04)), float(g.get("field_joint_m", 0.03))
        mat = g.get("material", "line_black")
        area, n_rails, at = 0.0, 0, []
        for _, geom in segs:
            for part in getattr(geom, "geoms", [geom]):
                if part.geom_type != "LineString" or not part.intersects(carriage):
                    continue
                cut = part.intersection(carriage.buffer(3.0))
                for piece in getattr(cut, "geoms", [cut]):
                    if piece.geom_type != "LineString" or piece.length < 1.0:
                        continue
                    d = np.asarray(shapely.segmentize(piece, 1.0).coords)[:, :2]
                    a_ = self._groove_rails(d, gauge, rail_h, w, wf, mat)
                    if a_ > 0:
                        area += a_
                        n_rails += 2
                        k_, _, _ = self.surface.station_offset(np.array([piece.centroid.x]), np.array([piece.centroid.y]))
                        at.append(int(k_[0]))
        for k_ in sorted(set(at)):
            self.log.append(("tram_rail_grooves", float(k_), "map (OpenStreetMap tramway) + seen (360 lap 2025)"))
        self.stats["tram_groove_rails"] = n_rails
        self.stats["tram_groove_m2"] = round(area, 2)
        return area

    def _groove_rails(self, d, gauge, rail_h, w, wf, mat):
        """One track (its centre line d, grid points): each running rail's head flanked by dark lines, the flangeway
        groove (w) on its gauge side and the sealed joint (wf) on its field side, laid as 1 m rectangles (convex, as
        world_paint needs). Returns the painted area, m2."""
        from shapely.geometry import Polygon
        area = 0.0
        for s_ in (-1, 1):
            for inner, outer in ((gauge / 2 - rail_h - w, gauge / 2 - rail_h), (gauge / 2 + rail_h, gauge / 2 + rail_h + wf)):
                if outer - inner <= 0.0:
                    continue
                for a, b in zip(d[:-1], d[1:]):
                    t = (b - a) / max(float(np.linalg.norm(b - a)), 1e-9)
                    nrm = np.array([-t[1], t[0]]) * s_
                    rect = Polygon([a + nrm * inner, b + nrm * inner, b + nrm * outer, a + nrm * outer])
                    area += self.world_paint(mat, rect, None, reach_m=2.0, beyond=False)
        return area

    def ring_paint(self, key):
        """T-071 third part (Chris's card of 19 Dec 2026, "Draw both"; reason in docs/windows-findings.md): paint
        given round a landmark roundabout in polar terms, degrees from the bearing course -> island (`away`, as the
        landmark's bollards are given) and metres from its moved centre, so it follows the island wherever the
        course puts it. `kind: solid_area`: a flush painted area, `points: [[deg, r], ...]` a convex outline (the
        hatched nose between the course's lane and the A18; SEEN worn solid white). `kind: broken_arc`: a single
        broken line along the circle r_m from from_deg to to_deg, marks mark_m long and depth_m deep with gap_m
        between, starting at from_deg (the A18's give-way line at the ring). Off when its switch is false."""
        from shapely.geometry import Polygon
        spec = self.c.get(key) or {}
        if not spec.get("enabled", False):
            return
        fr = self._ring_frame(spec.get("ring", ""))
        if fr is None:
            self.stats[f"{key}_not_on_build"] = 1
            return
        x, y, away, zpad = fr

        def at(deg, r):
            a = away + math.radians(float(deg))
            return (x + r * math.cos(a), y + r * math.sin(a))
        area, marks = 0.0, 0
        self._wear_cap = float(spec.get("wear_cap", 1.0))     # a big painted area: its wear held to this (grey, not black)
        if spec["kind"] == "solid_area":
            g = Polygon([at(d, r) for d, r in spec["points"]]).buffer(0)
            area += self.world_paint("line_white", g, zpad)
            marks = 1
        elif spec["kind"] == "broken_arc":
            r, dep = float(spec["r_m"]), float(spec.get("depth_m", 0.2))
            a0, a1 = float(spec["from_deg"]), float(spec["to_deg"])
            sg = 1.0 if a1 >= a0 else -1.0
            mk, gp = float(spec["mark_m"]), float(spec["gap_m"])
            s, total = 0.0, abs(a1 - a0) * math.pi / 180.0 * r
            while s < total - 0.05:
                s1 = min(s + mk, total)
                d = [a0 + sg * math.degrees(v / r) for v in np.linspace(s, s1, 4)]
                ring_pts = [at(d_, r + dep / 2) for d_ in d] + [at(d_, r - dep / 2) for d_ in d[::-1]]
                area += self.world_paint("line_white", Polygon(ring_pts).buffer(0), zpad)
                marks += 1
                s = s1 + gp
        self._wear_cap = 1.0
        self.stats[f"{key}_m2"] = round(area, 2)
        self.stats[f"{key}_marks"] = marks
        sc = self.sc
        kk = int(np.argmin((np.asarray(sc.pe) - x) ** 2 + (np.asarray(sc.pn) - y) ** 2))
        self.log.append((key, float(kk), spec.get("basis", "config")))

    def _kerb_edge_rows(self, col, read, drawn, t101, prev_line, band0):
        """T-135: the runs of one side where the survey's broken edge line reaches (read), with what stands at the edge
        (scenery._kerb_edge_t135), what is drawn now and why; written to build/<section>/kerb_edge_paint.csv."""
        from scenery import _runs
        ke = getattr(self.sc, "kerb_edge_t135", None)
        if ke is None or not read.any():
            return
        t135 = getattr(self.sc, "kerb_t135", None)
        rows_ = getattr(self, "kerb_edge", None)
        if rows_ is None:
            rows_ = self.kerb_edge = []
        st = np.asarray(self.sc.st, float)
        lab = np.full(self.n, "", dtype=object)
        for k in np.flatnonzero(read):
            plain_ = getattr(self.sc, "kerb_t135_plain", None)
            if t135 is not None and t135[k, col] and plain_ is not None and plain_[k, col]:
                now = "plain kerb (T-135), no line"
            elif t135 is not None and t135[k, col]:
                now = "kerb painted (T-135), no line"
            elif drawn[k]:
                now = "broken line"
            elif t101[k]:
                now = "no line (T-101: kerb paint or plain kerb)"
            else:
                now = "nothing"
            survey = "broken edge" + (" under yellow" if ke["yellow"][k, col] >= 1 else "") + \
                (" (paint survey)" if ke["esrc"][k, col] == 2 else " (film log)")
            why = ke["why"][k, col] or "-"
            if why == "ok" and now.startswith("plain kerb"):
                why = "T-135 plain_kerb_m (SEEN plain kerb, no line)"
            elif why == "ok":
                why = "T-135 rule (Chris 20 Dec): raised kerb, so kerb paint" if now.startswith("kerb painted") \
                    else "T-135 candidate (switch off)"
            t143 = getattr(self.sc, "kerb_t143", None)
            if t143 is not None:                   # T-143: what the 2023 frames settle (scenery.kerb_fixes_t143)
                if t143["plain"][k, col]:
                    now, why = "plain kerb (T-143), no line", "T-143 plain_m (SEEN plain kerb, no line)"
                elif t143["line"][k, col]:
                    why = "T-143 line_m (SEEN a line on the tarmac, plain kerb)"
                elif t143["painted"][k, col] and now.startswith("kerb painted"):
                    why = "T-143 painted_m (SEEN painted kerb, no line)"
                if t143["solid"][k, col]:
                    now = now.replace(", no line", "") + " + solid line (T-143)" if now != "nothing" else "solid line (T-143)"
                    why = "T-143 solid_m (SEEN a solid line on the tarmac)"
            kf_ = getattr(self.sc, "kerb_forms", None)
            skinned = kf_ is not None and kf_.form[k, col] == 1 and kf_.paint[k, col] != 0
            before = ("broken line" if prev_line[k] else "flat kerb band (T-101)" if band0[k] and not skinned
                      else "kerb skin (T-109)" if skinned else "nothing") + \
                (" + kerb skin (T-109)" if prev_line[k] and skinned else "")
            lab[k] = "|".join((ke["stands"][k, col], survey, before, now, why))
        idx = np.flatnonzero(lab != "")
        cuts = np.flatnonzero((np.diff(idx) > 1) | (lab[idx][1:] != lab[idx][:-1])) + 1
        for run in np.split(idx, cuts):
            a = float(st[run[0]])
            b = float(st[min(run[-1] + 1, self.n - 1)]) if run[-1] + 1 < self.n else float(st[run[-1]] + self.step)
            rows_.append(["%.0f" % a, "%.0f" % b, "LR"[col], "%.0f" % (b - a), *lab[run[0]].split("|")])

    def write_kerb_edge(self, path: Path):
        """T-135: build/<section>/kerb_edge_paint.csv, one row per run (lap stations, metres)."""
        with path.open("w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["station_from_m", "station_to_m", "side", "length_m", "stands", "survey_read", "drawn_with_switch_off",
                         "drawn", "basis"])
            for r in sorted(getattr(self, "kerb_edge", None) or [], key=lambda x: (x[2], float(x[0]))):
                wr.writerow(r)

    def write_log(self, path: Path):
        with path.open("w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["item", "station_m", "basis"])
            for item, row, basis in sorted(self.log, key=lambda x: x[1]):
                wr.writerow([item, f"{float(np.interp(row, np.arange(self.n), self.sc.st)):.0f}", basis])


def sorted_pair(f_a, f_b, sgn):
    """Two offset functions in (lower, higher) order for the side they are on."""
    return (f_a, f_b) if sgn > 0 else (f_b, f_a)
