"""Junction layouts: real junctions drawn from a plan, not from the map's road lines (T-009; Chris, 17 Dec 2026, after
driving 0.36.0: junctions "feel like corners on a race track, rather than the immersion of being at that junction in real
life"; at Ballacraine "a proper 4-way signalled junction", the side roads "drop away dramatically", the markings are
wrong for the type of junction).

Data: data/junction_layouts.yaml (one entry per junction: arms, corners, areas, edge lines, signals, bollards, markings;
every value marked SEEN, MAP or ESTIMATED). Switch: config/course.yaml scenery.junction_layouts (enabled: false = the
map's side-road ribbons, mouths, give-way lines and signal points, as 0.36.0). Method: docs/junction-layouts.md.

What one layout does, and where:

- build_track.py, before the corridor and the terrain are made: `level` holds the ground under and beside the junction
  at the junction's own level (the "pad"), so no side road drops away and no ground shows through. The pad is level
  with the course's edge where they meet; each side arm holds that level for level.hold_m, then follows the ground model
  no steeper than level.max_grade. The ground is held just under the pad out to level.shoulder_m beyond its edge, then
  returns to the ground model over level.fade_m. `ground_points` keeps the triangulated terrain under the pad.
- scenery.py: `contact_rows` is the mouth along the course's edge (no course kerb there); `covers` keeps trees, walls
  and hedges off the pad; `owns_line` and `owns_point` say which map side roads and map signal and bollard points
  the layout replaces; `build` draws the pad (SideRoads), its kerbs and footways, the side arms' markings, the signal
  poles and the bollards.
- markings.py: no rule give-way line across a mouth the layout owns (it is signalled; the layout paints stop lines).
  `mini_discs` gives markings.py the painted mini-roundabout discs (TSRGD diagram 1003.4) of the layouts on this
  section; markings.py draws them on the course (clipped to its edges, on its own mesh) in place of any
  markings.mini_roundabouts entry within the layout's own radius, and the layout draws the part of a disc that lies
  beyond the course's edge on its pad.

Islands (T-033, 18 Dec 2026: Quarterbridge, Braddan; for Signpost, the Nook and Governor's next). A junction's
`islands` list, one entry each:

- kind `mini`: a painted mini-roundabout disc at a course station and offset (or at a point on the pad), diameter,
  optional dome (only drawn on the pad; on the course the road's heights are never changed).
- kind `kerbed`: a raised island (splitter, refuge, or a roundabout's centre with `apron_m` of overrun paving round
  it) given as a polygon or a circle; cut out of the pad, a kerb round it, its top in grass or paving, optional
  bollards. `race_day: removed` = the island is lifted for racing (Quarterbridge, Kirk Braddan: SEEN in the 2023
  onboard, where the 2022 open-roads film shows it): nothing is drawn, the entry is kept as the record.
  `drawn_by: road.islands` = an island the course itself passes (the Jubilee Oak): config/course.yaml road.islands
  pulls the course's edge clear of it and pipeline/landmarks.py draws it round its tree; the layout only keeps its
  pad off it.

  T-066 (the Nook lane's planted island): a kerbed island may be given as a `strip` instead of a polygon or circle:
  the ground between the course's edge and an arm that runs beside it, from_m to to_m (map stations), measured on this
  build's own line, so the section and the lap draw it against their own edges. `kerb_paint: black_white` draws its
  kerb as the race-day black-and-white painted blocks (street_furniture.painted_kerb) in place of the plain kerb;
  `planting` sets low clipped shrubs and flowering clumps on its top; `nose_bollard` stands a bollard at its to_m end.
  An `islands`, `fences` or `furniture` entry may name its own scenery `switch` (false = that entry is not drawn).

`walls`: a wall along a side arm (Braddan Road's retaining wall), drawn with the scenery's own wall builder.
`fences` (T-066): a timber post-and-rail fence along one side of an arm, out_m beyond its edge (footway included),
from s0_m to s1_m along it, on the ground model (street_furniture.railings).

T-110 (the Bungalow, 19 Dec 2026): `hatches` (white diagonal hatching, TSRGD 1040: an outline and stripes at angle_deg
to the course), `boxes` (the yellow box junction, TSRGD 1043: a border and criss-cross lines), `edge_skirt_m` (with
`kerbs: none`, a vertical face that far down from the pad's outer edge, so a raised pad shows no gap at the grass) and
`tram_rails` (the map's rails where they cross the pad: grooves, a field joint and the rail heads, on the pad only).

The course itself (its line, heights, camber, paint) is not touched: the pad stops at the course's edge.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import shapely
import yaml
from pyproj import Transformer
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

TO_GRID = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)

LEVEL = {"hold_m": 25.0, "max_grade": 0.035, "blend_m": 10.0, "shoulder_m": 3.0, "fade_m": 14.0, "sink_m": 0.25}
MARK = {"stop_line_m": 0.3, "centre_line": {"warning": [4.0, 2.0], "warning_m": 30.0, "lane": [2.0, 4.0],
                                             "width_m": 0.1, "to_m": 120.0},
        # TSRGD diagram 1003 (give way): two broken lines 200 mm wide, 300 mm apart, 600 mm marks, 300 mm gaps;
        # diagram 1023 (the triangle on the approach): 3.75 m long, 1.25 m wide, 200 mm sides at 30 mph. ESTIMATED: the
        # sizes as the regulations give them, not measured on site.
        "give_way": {"width_m": 0.2, "apart_m": 0.3, "mark_m": 0.6, "gap_m": 0.3},
        "triangle": {"length_m": 3.75, "width_m": 1.25, "line_m": 0.2, "before_m": 3.0},
        # pelican / puffin crossing (TSRGD 1055.1): two lines of square studs 100 mm, 2.4 m apart; stop lines 300 mm
        # each side, 1.7 m from the studs (the regulations' least). ESTIMATED as the regulations give them.
        "crossing": {"stud_m": 0.1, "stud_gap_m": 0.15, "studs_apart_m": 2.4, "stop_back_m": 1.7}}
KERB_TOPS = {"grass": "grass_verge", "paving": "pavement", "setts": "pavement"}
KERB_H = 0.12             # ESTIMATED: a standard half-battered kerb shows about 100-125 mm
KERB_W = 0.15
VERGE_W = 0.6             # grass strip behind a kerb with no footway (ESTIMATED)
PAINT_LIFT = 0.03         # above the pad: its 4 m cells are flat, the level field between them is not quite (a few cm)
CELL_M = 4.0              # the pad is cut into cells this size, so its heights follow the level field


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def to_grid(latlon):
    """[[lat, lon], ...] -> (N, 2) British National Grid metres (EPSG:27700), the build's world frame."""
    a = np.asarray(latlon, float).reshape(-1, 2)
    e, n = TO_GRID.transform(a[:, 1], a[:, 0])
    return np.c_[e, n]


def resample(pts, step=1.0):
    """A polyline resampled every `step` metres; returns (points, cumulative distance)."""
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.r_[0.0, np.cumsum(seg)]
    s = np.arange(0.0, cum[-1] + 1e-9, step)
    if s[-1] < cum[-1] - 1e-6:
        s = np.r_[s, cum[-1]]
    return np.c_[np.interp(s, cum, pts[:, 0]), np.interp(s, cum, pts[:, 1])], s


def grade_limited(z0, target, ds, hold_n, grade):
    """Heights along an arm: z0 for the first hold_n samples, then towards `target` no steeper than `grade`."""
    z = np.empty(len(target))
    z[:hold_n] = z0
    prev = z0
    for k in range(hold_n, len(target)):
        prev = float(np.clip(target[k], prev - grade * ds, prev + grade * ds))
        z[k] = prev
    return z


CLOSINGS = (
    lambda p, d: p.buffer(d).buffer(-d),
    lambda p, d: shapely.set_precision(p, 0.001).buffer(d).buffer(-d),
    lambda p, d: p.buffer(d, join_style="mitre").buffer(-d, join_style="mitre"),
)


def close_slivers(pad, d=0.02, closings=CLOSINGS):
    """The pad grown and shrunk by d, which closes the slivers along the course's edge. A closing never loses area, but
    the geometry library's shrink can fail and return nothing: on the 0.39.0 lap build (18 Dec 2026) it returned an empty
    polygon for the Nook's 285 m A18 pad (1,876 m2 in two parts), though the same pad built on a section. So the result
    is checked, and the next way is tried (the pad on a 1 mm grid first; then mitred joins); if none keeps 98 % of the
    area the pad stays as it was. Pads the first way handles come out exactly as before."""
    for f in closings:
        try:
            r = f(pad, d)
        except Exception:
            continue
        if not r.is_empty and r.area >= 0.98 * pad.area:
            return r
    return pad


FILLETS = (
    lambda p, r: p.buffer(r, quad_segs=8).buffer(-r, quad_segs=8),
    lambda p, r: shapely.set_precision(p, 0.001).buffer(r, quad_segs=8).buffer(-r, quad_segs=8),
    lambda p, r: p.buffer(r, quad_segs=16).buffer(-r, quad_segs=16),
)


def fillet(u2, r, closings=FILLETS):
    """The rounded corner between two strips: their union grown and shrunk by the corner's radius, less the union.
    T-067: the same shrink that failed for a pad on the 0.39.0 lap (close_slivers) was unchecked here, and an empty
    result would have dropped the corner without a word. Checked the same way; if every way fails there is no fillet
    (looks only) and the caller says so in the build log."""
    closed = close_slivers(u2, r, closings)
    return closed.difference(u2)


def clear_of(road, d, nrm, reach, gap=0.05):
    """T-080: how far each point of d may reach along its unit normal nrm (at most reach[k]) without entering the
    polygon `road`: the distance to the first crossing less `gap`, never below zero. Points whose reach misses the road
    keep it."""
    reach = np.asarray(reach, float).copy()
    ends = d + nrm * reach[:, None]
    rays = shapely.linestrings(np.stack([d, ends], axis=1))
    for k in np.flatnonzero(shapely.intersects(road, rays)):
        hit = shapely.intersection(rays[k], road)
        reach[k] = max(float(shapely.distance(shapely.points(*d[k]), hit)) - gap, 0.0)
    return reach


def sector(c, d0, d1, r):
    """The wedge from centre c between unit directions d0 and d1 (the shorter way round), radius r."""
    a0, a1 = math.atan2(d0[1], d0[0]), math.atan2(d1[1], d1[0])
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    ang = a0 + np.linspace(0.0, da, 24)
    return Polygon([tuple(c)] + [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in ang])


class Course:
    """The course near a junction: centre line, left normals, half widths and the edge heights each side."""

    def __init__(self, pe, pn, le, ln, half, zl, zr):
        self.pe, self.pn = np.asarray(pe, float), np.asarray(pn, float)
        self.le, self.ln = np.asarray(le, float), np.asarray(ln, float)
        self.half = np.asarray(half, float)
        self.zl, self.zr = np.asarray(zl, float), np.asarray(zr, float)
        self.tree = cKDTree(np.c_[self.pe, self.pn])

    def locate(self, e, n):
        """Nearest row and offset (metres, + = left of travel)."""
        _, i = self.tree.query(np.c_[np.ravel(e), np.ravel(n)])
        o = (np.ravel(e) - self.pe[i]) * self.le[i] + (np.ravel(n) - self.pn[i]) * self.ln[i]
        return i, o

    def edge_z(self, i, o):
        return np.where(o >= 0, self.zl[i], self.zr[i])

    def strip(self, i0, i1, grow=0.0):
        """The carriageway between rows i0 and i1 as a polygon."""
        i0, i1 = max(int(i0), 0), min(int(i1), len(self.pe) - 1)
        r = np.arange(i0, i1 + 1)
        h = self.half[r] + grow
        L = np.c_[self.pe[r] + self.le[r] * h, self.pn[r] + self.ln[r] * h]
        R = np.c_[self.pe[r] - self.le[r] * h, self.pn[r] - self.ln[r] * h]
        return Polygon(np.r_[L, R[::-1]]).buffer(0)


class Arm:
    def __init__(self, spec, course: Course, ground_fn, lv, line_heights=None, ring=None):
        self.spec = spec
        self.id = spec.get("id") or spec["name"]
        self.name = spec["name"]
        self.w = float(spec["width_m"])
        pts, s = resample(to_grid(spec["path"]), 1.0)
        keep = s <= float(spec.get("run_m", s[-1])) + 1e-6
        self.pts, self.s = pts[keep], s[keep]
        i, o = course.locate(self.pts[:, 0], self.pts[:, 1])
        self.d_edge = np.abs(o) - course.half[i]
        # contact: where the arm leaves the course's edge. An arm that starts on the course (the node in its middle)
        # leaves at its first point beyond the edge; one that ends on it (a link) is measured back from its end.
        out = np.flatnonzero(self.d_edge > 0)
        self.k0 = int(out[0]) if len(out) else 0
        if self.k0 == 0 and len(out) and self.d_edge[-1] < self.d_edge[0]:
            kk = int(out[-1])
            z0 = float(course.edge_z(i[kk:kk + 1], o[kk:kk + 1])[0])
        else:
            z0 = float(course.edge_z(i[self.k0:self.k0 + 1], o[self.k0:self.k0 + 1])[0])
        if spec.get("from_ring") and ring is not None:
            # T-071: an arm of a landmark roundabout (Governor's Bridge): it leaves the ring's pad (landmarks._roundabout,
            # level at the course's edge height on the island's side), not the course; it starts at its first point
            # beyond the ring's outer edge, at the ring's level
            rr = np.hypot(self.pts[:, 0] - ring["centre"][0], self.pts[:, 1] - ring["centre"][1])
            beyond = np.flatnonzero(rr > ring["radius_m"])
            self.k0 = int(beyond[0]) if len(beyond) else 0
            z0 = float(ring["z"])
        self.z0 = z0
        hold = float(spec.get("hold_m", lv["hold_m"]))
        self.k1 = len(self.pts) - 1
        if spec.get("rejoins"):
            # T-037: a road that leaves the course and comes back to it (the A18 beside the Nook lane): it meets the
            # course's edge at both ends (k0, the first point beyond the edge, and k1, the last) at the edge's height.
            # Between, its own profile: `heights: map_line` = the road the course left, as measured (build_track
            # map_line_heights: the height model with the logged heights that belong to it), else the ground model
            # smoothed as a road; either way tilted linearly so both ends meet the course's edge exactly.
            self.k1 = int(out[-1]) if len(out) else len(self.pts) - 1
            z1 = float(course.edge_z(i[self.k1:self.k1 + 1], o[self.k1:self.k1 + 1])[0])
            if spec.get("heights") == "map_line" and line_heights is not None:
                prof = np.asarray(line_heights(self.pts[:, 0], self.pts[:, 1]), float)
                self.heights_from = "map_line"
            else:
                prof = gaussian_filter1d(np.asarray(ground_fn(self.pts[:, 0], self.pts[:, 1]), float), 25.0,
                                         mode="nearest")
                self.heights_from = "ground"
            s0_, s1_ = float(self.s[self.k0]), float(self.s[self.k1])
            corr = np.interp(self.s, [s0_, s1_], [z0 - prof[self.k0], z1 - prof[self.k1]])
            zz = prof + corr
            zz[:self.k0 + 1] = z0
            zz[self.k1:] = z1
            self.z, self.z1 = zz, z1
            self.end_offsets = (float(z0 - prof[self.k0]), float(z1 - prof[self.k1]))
        elif spec.get("hold_all"):
            self.z = np.full(len(self.pts), z0)
        else:
            target = ground_fn(self.pts[:, 0], self.pts[:, 1])
            target = gaussian_filter1d(np.asarray(target, float), 25.0, mode="nearest")   # a road, not the 30 m cells
            hold_n = self.k0 + int(round(hold))
            z = grade_limited(z0, target, 1.0, min(hold_n, len(target)), float(spec.get("max_grade", lv["max_grade"])))
            zs = gaussian_filter1d(z, 6.0, mode="nearest")              # round the change of grade (vertical curve)
            zs[:self.k0 + 1] = z0
            self.z = zs
        self.tree = cKDTree(self.pts)
        self.poly = LineString(self.pts).buffer(self.w / 2, cap_style="flat")
        self.t = np.gradient(self.pts, axis=0)
        self.t /= np.maximum(np.linalg.norm(self.t, axis=1, keepdims=True), 1e-9)
        self.nl = np.c_[-self.t[:, 1], self.t[:, 0]]                  # left, walking out along the arm

    def at(self, s):
        """Point, unit direction and left normal at distance s along the arm (from its first point)."""
        k = int(np.clip(np.searchsorted(self.s, s), 0, len(self.s) - 1))
        return self.pts[k], self.t[k], self.nl[k], k

    def direction(self, s=15.0):
        p, _, _, _ = self.at(s)
        d = p - self.pts[0]
        return d / max(np.linalg.norm(d), 1e-9)


class Junction:
    def __init__(self, spec, course: Course, ground_fn, line_heights=None):
        self.spec = spec
        self.name = spec["name"]
        self.course = course
        self.lv = {**LEVEL, **(spec.get("level") or {})}
        self.mk = {**MARK, **(spec.get("markings") or {})}
        for k_ in ("centre_line", "give_way", "triangle", "crossing"):
            self.mk[k_] = {**MARK[k_], **(self.mk.get(k_) or {})}
        self.c = to_grid(spec["centre"])[0]
        ic, _ = course.locate(self.c[:1], self.c[1:])
        self.ic = int(ic[0])
        self.ring = self._ring(spec.get("ring"))
        self.arms = {a.id: a for a in (Arm(a_, course, ground_fn, self.lv, line_heights, self.ring)
                                       for a_ in spec.get("arms") or [])}
        # reach_m (T-037): how far along the course either side of the centre the course is cut out of the pad (90 m;
        # an arm that runs beside the course for 300 m needs the course's strip that far)
        reach = float(spec.get("reach_m", 90.0))
        self.reach = reach
        step = float(np.median(np.hypot(np.diff(course.pe), np.diff(course.pn)))) or 1.0
        nr = int(reach / max(step, 0.1))
        self.course_poly = course.strip(self.ic - nr, self.ic + nr)
        self.course_in = course.strip(self.ic - nr, self.ic)
        self.course_out = course.strip(self.ic, self.ic + nr)
        self.dir = {"in": self._course_dir(-30.0, step), "out": self._course_dir(30.0, step)}
        for a in self.arms.values():                       # seen from the centre: where the arm's first 30 m lie
            r_ = np.hypot(a.pts[:, 0] - self.c[0], a.pts[:, 1] - self.c[1])
            near_ = a.pts[(r_ >= 3.0) & (r_ <= 30.0)]
            d_ = near_.mean(axis=0) - self.c if len(near_) else a.direction()
            self.dir[a.id] = d_ / max(np.linalg.norm(d_), 1e-9)
        polys = {"in": self.course_in, "out": self.course_out, **{k: a.poly for k, a in self.arms.items()}}
        parts = [a.poly for a in self.arms.values()]
        self.areas = []
        self.quiet_areas = []     # T-071 fourth part: areas with `course_contact: false` make no mouth on the course
        self.behind_areas = []    # T-061: areas with `edges_behind: true` (a strip beside the course; edge_pull)
        for ar in spec.get("areas") or []:
            g = Polygon(to_grid(ar["polygon"])).buffer(0)
            self.areas.append((ar["name"], g))
            parts.append(g)
            if ar.get("edges_behind", False):
                self.behind_areas.append(g)   # T-061: the survey's roadside edge stands behind this area (edge_pull)
                self.behind_fade_m = float(ar.get("ground_fade_m", 1.0))
            if ar.get("course_contact", True) is False:
                self.quiet_areas.append(g)
                parts.pop()
        self.fillets = []
        for cn in spec.get("corners") or []:
            a, b = cn["arms"]
            r = float(cn["radius_m"])
            u2 = unary_union([polys[a], polys[b]])
            fill = fillet(u2, r)
            if fill.is_empty:
                print(f"junction layout '{spec.get('name', '?')}': the {r:g} m corner between {a} and {b} drew no fillet")
            fill = fill.intersection(sector(self.c, self.dir[a], self.dir[b], 4 * r + 20.0))
            self.fillets.append((a, b, r, fill))
            parts.append(fill)
        # islands: kerbed ones that stand (and those road.islands draws) are cut out of the pad
        self.islands = [self._island(isl) for isl in spec.get("islands") or []]
        cut = [i_["poly"] for i_ in self.islands if i_["kind"] == "kerbed" and i_["stands"]]

        def pad_of(parts_):
            pad = unary_union(parts_ + [self.course_poly]).difference(self.course_poly)
            if self.ring is not None:                        # T-071: the ring's own pad is the landmark's
                pad = pad.difference(self.ring["poly"])
            pad = close_slivers(pad)                         # no slivers along the course's edge
            if pad.geom_type == "MultiPolygon":              # drop crumbs left between strips
                pad = unary_union([g for g in pad.geoms if g.area > 2.0])
            # fill pinholes left where strips, triangle and forecourt nearly meet (under 30 m2: no real island that small)
            pad = unary_union([Polygon(g.exterior, [h for h in g.interiors if Polygon(h).area >= 30.0])
                               for g in (pad.geoms if hasattr(pad, "geoms") else [pad])])
            if cut:
                pad = pad.difference(unary_union(cut))
                if pad.geom_type == "GeometryCollection":    # T-066: an island that only touches the pad leaves a line
                    pad = unary_union([g for g in pad.geoms if g.geom_type in ("Polygon", "MultiPolygon")])
            return pad

        # T-071 fourth part: `course_contact: false` areas add tarmac, but the course's mouth rows, rule give-way line and
        # the map lines the layout owns are read from the pad as it would be without them (contact_pad)
        contact_pad = pad_of(parts) if self.quiet_areas else None
        pad = pad_of(parts + self.quiet_areas) if self.quiet_areas else pad_of(parts)
        if pad.is_empty or not np.all(np.isfinite(pad.bounds)):
            # the build used to die later in _pad with "arange: cannot compute length" and no name (0.39.0, 18 Dec 2026)
            r0, r1 = max(self.ic - nr, 0), min(self.ic + nr, len(course.pe) - 1)
            hh = course.half[r0:r1 + 1]
            raise ValueError(
                f"junction layout '{self.name}': nothing of it lies outside the course (empty pad). Centre row {self.ic} "
                f"of {len(course.pe)}, strip rows {r0}-{r1}, course strip {self.course_poly.area:.0f} m2 "
                f"(valid {self.course_poly.is_valid}, empty {self.course_poly.is_empty}), half width "
                f"{np.nanmin(hh):.2f}-{np.nanmax(hh):.2f} m (not finite: {int((~np.isfinite(hh)).sum())}), line not finite: "
                f"{int((~np.isfinite(course.pe[r0:r1 + 1])).sum())}; parts m2: "
                + ", ".join(f"{k} {a.poly.area:.0f}" for k, a in self.arms.items())
                + "; " + ", ".join(f"{n_} {g.area:.0f}" for n_, g in self.areas))
        self.pad = pad
        shapely.prepare(self.pad)
        self.contact_pad = contact_pad if contact_pad is not None else pad
        # what the scenery keeps off (trees, walls, hedges): the pad, and a landmark ring this layout's arms leave (T-071:
        # a hedge cut before only by the map's Governor's Road ribbon reached onto the ring once that ribbon went)
        self.keep = pad.union(self.ring["poly"]) if self.ring is not None else pad
        shapely.prepare(self.keep)
        self.zone = self.pad.buffer(self.lv["shoulder_m"] + self.lv["fade_m"])
        shapely.prepare(self.zone)
        self.own_r = float(spec.get("own_radius_m", 60.0))
        # where the layout's arms meet the course: the centre, and the far contact of an arm that rejoins it (T-037)
        self.anchors = [self.c] + [a.pts[a.k1] for a in self.arms.values() if a.spec.get("rejoins")]
        # the pad's side of the course for every part of it (+1 left, -1 right), from a sample of its points
        self._side_pts = self._sample(self.pad, 2.0)
        _, o = course.locate(self._side_pts[:, 0], self._side_pts[:, 1])
        self._side = np.sign(o)
        self._side_tree = cKDTree(self._side_pts) if len(self._side_pts) else None

    def _course_dir(self, ds, step):
        k = int(np.clip(self.ic + int(round(ds / step)), 0, len(self.course.pe) - 1))
        d = np.array([self.course.pe[k] - self.course.pe[self.ic], self.course.pn[k] - self.course.pn[self.ic]])
        return d / max(np.linalg.norm(d), 1e-9)

    def _ring(self, rs):
        """T-071 `ring: {landmark: <name>}`: the circulating carriageway of a landmark roundabout (config/landmarks.yaml,
        type roundabout; drawn by landmarks._roundabout as polar cells out to pad_m): its centre moved off the map point
        exactly as the landmark moves it (landmarks.roundabout_centre), its outline the same polygon (segments, the same
        angles), and its level (the course's edge height on the island's side at the nearest row). The layout's pad is
        cut at that outline, and arms with `from_ring` start there at that level, so the two meet with no step or gap.
        None when there is no such landmark."""
        if not rs:
            return None
        import landmarks
        lm_path = Path(__file__).resolve().parents[1] / str(rs.get("file", "config/landmarks.yaml"))
        items = (yaml.safe_load(lm_path.read_text(encoding="utf-8")) or {}) if lm_path.exists() else {}
        items = items.get("landmarks", items) if isinstance(items, dict) else items
        it = next((x for x in items or [] if isinstance(x, dict) and x.get("name") == rs.get("landmark")), None)
        if it is None or not it.get("pad_m") or not it.get("enabled", True):
            return None
        crs = self.course
        R, clear = float(it.get("radius_m", 4.5)), float(it.get("clear_m", 0.3))
        x, y, away, k = landmarks.roundabout_centre(crs.pe, crs.pn, crs.le, crs.ln, crs.half,
                                                    float(it["point"][0]), float(it["point"][1]), R, clear)
        n = int(it.get("segments", 40))
        pad_m = float(it["pad_m"])
        ang = np.linspace(0.0, 2 * np.pi, n + 1)[:-1] + away
        poly = Polygon(np.c_[x + np.cos(ang) * pad_m, y + np.sin(ang) * pad_m]).buffer(0)
        o = (x - crs.pe[k]) * crs.le[k] + (y - crs.pn[k]) * crs.ln[k]
        z = float(crs.zl[k] if o >= 0 else crs.zr[k])
        return {"centre": np.array([x, y]), "radius_m": pad_m, "poly": poly, "z": z, "away": away,
                "landmark": it["name"]}

    def course_point(self, station_m, offset_m=0.0):
        """Grid point at a course station (this build's map station) and offset (+ = left of travel), or None. The
        lap's s_map wraps round at the line, so the row is found by the nearest station, then interpolated locally."""
        crs = self.course
        s_map = getattr(crs, "s_map", None)
        if s_map is None:
            return None
        s_map = np.asarray(s_map, float)
        k = int(np.argmin(np.abs(s_map - float(station_m))))
        if abs(s_map[k] - float(station_m)) > 5.0:
            return None
        k0 = k if (k + 1 < len(s_map) and s_map[k] <= float(station_m)) or k == 0 else k - 1
        k0 = min(k0, len(s_map) - 2)
        ds = s_map[k0 + 1] - s_map[k0]
        t = float(np.clip((float(station_m) - s_map[k0]) / ds, 0.0, 1.0)) if ds > 1e-6 else 0.0
        p = np.array([crs.pe[k0] * (1 - t) + crs.pe[k0 + 1] * t, crs.pn[k0] * (1 - t) + crs.pn[k0 + 1] * t])
        nl = np.array([crs.le[k0] * (1 - t) + crs.le[k0 + 1] * t, crs.ln[k0] * (1 - t) + crs.ln[k0 + 1] * t])
        nl /= max(np.linalg.norm(nl), 1e-9)
        return p + nl * float(offset_m)

    def _island(self, isl):
        """One `islands` entry as a dict: kind, the grid polygon (kerbed) or centre and diameter (mini), whether it
        stands (kerbed: not lifted for race day) and its spec."""
        kind = isl.get("kind", "kerbed")
        out = {"kind": kind, "spec": isl, "name": isl.get("name", kind), "stands": False, "poly": None}
        if kind == "mini":
            c = (to_grid([isl["at"]])[0] if isl.get("at") is not None
                 else self.course_point(isl["station_m"], isl.get("offset_m", 0.0)))
            out.update(centre=c, dia=float(isl.get("diameter_m", 3.0)))
            if c is not None:
                out["poly"] = shapely.Point(*c).buffer(out["dia"] / 2, quad_segs=6)
            return out
        if isl.get("circle"):
            cc = isl["circle"]
            c = to_grid([cc["centre"]])[0] if cc.get("centre") is not None else \
                self.course_point(cc["station_m"], cc.get("offset_m", 0.0))
            r = float(cc["radius_m"]) + float(isl.get("apron_m", 0.0))
            out["poly"] = shapely.Point(*c).buffer(r, quad_segs=8) if c is not None else None
            out["centre"] = c
        elif isl.get("polygon"):
            out["poly"] = Polygon(to_grid(isl["polygon"])).buffer(0)
        elif isl.get("strip"):
            out["poly"], out["nose"] = self._strip_island(isl["strip"])
        out["stands"] = out["poly"] is not None and str(isl.get("race_day", "kept")) != "removed"
        out["drawn_here"] = out["stands"] and isl.get("drawn_by") is None
        return out

    def _strip_island(self, sp):
        """T-066: (polygon, nose point) of an island filling the strip between the course's edge (side L or R) and the
        arm `arm` from map station from_m to to_m: at each course row a ray from course_gap_m beyond the edge, outwards,
        to the arm's carriageway (less arm_gap_m); rows where the strip is narrower than min_w_m are left out (where the
        two roads meet, the nose). The corners are rounded to round_m. (None, None) when nothing of it is on this build."""
        crs = self.course
        s_map = getattr(crs, "s_map", None)
        a = self.arms.get(sp.get("arm"))
        if s_map is None or a is None:
            return None, None
        sm = np.asarray(s_map, float)
        k = np.flatnonzero((sm >= float(sp["from_m"])) & (sm <= float(sp["to_m"])))
        if len(k) < 3:
            return None, None
        sg = 1.0 if str(sp.get("side", "L")) == "L" else -1.0
        gap_c, gap_a = float(sp.get("course_gap_m", 0.0)), float(sp.get("arm_gap_m", 0.0))
        reach, min_w = float(sp.get("max_w_m", 12.0)), float(sp.get("min_w_m", 0.6))
        road = a.poly.buffer(gap_a) if gap_a > 0 else a.poly
        near, far = [], []
        for i in k:
            nl = np.array([crs.le[i], crs.ln[i]]) * sg
            p0 = np.array([crs.pe[i], crs.pn[i]]) + nl * (crs.half[i] + gap_c)
            if shapely.contains_xy(road, p0[0], p0[1]):
                continue
            hit = LineString([p0, p0 + nl * reach]).intersection(road)
            if hit.is_empty:
                continue
            d = float(shapely.distance(shapely.Point(*p0), hit))
            if d < min_w:
                continue
            near.append(p0)
            far.append(p0 + nl * d)
        if len(near) < 3:
            return None, None
        poly = Polygon(np.r_[np.array(near), np.array(far)[::-1]]).buffer(0)
        r = float(sp.get("round_m", 0.5))
        if r > 0:
            poly = poly.buffer(-r, quad_segs=4).buffer(r, quad_segs=4)
        if poly.is_empty:
            return None, None
        if poly.geom_type == "MultiPolygon":
            poly = max(poly.geoms, key=lambda g: g.area)
        # the nose: the middle of the last row kept, set back along the island by its rounding
        nose = (near[-1] + far[-1]) / 2
        back = (near[-2] + far[-2]) / 2 - nose
        nose = nose + back / max(float(np.linalg.norm(back)), 1e-9) * max(r, 0.6)
        return poly, nose

    def mini_discs(self):
        """Painted mini-roundabout discs on this layout: [(grid centre, diameter_m, basis)]."""
        return [(i_["centre"], i_["dia"], i_["spec"].get("why", "junction layout")) for i_ in self.islands
                if i_["kind"] == "mini" and i_.get("centre") is not None
                and str(i_["spec"].get("race_day", "kept")) != "removed"]

    @staticmethod
    def _sample(poly, step):
        if poly.is_empty:
            return np.zeros((0, 2))
        x0, y0, x1, y1 = poly.bounds
        gx, gy = np.meshgrid(np.arange(x0, x1 + step, step), np.arange(y0, y1 + step, step))
        gx, gy = gx.ravel(), gy.ravel()
        inside = shapely.contains_xy(poly, gx, gy)
        b = shapely.get_coordinates(shapely.segmentize(poly.boundary, step))
        return np.r_[np.c_[gx[inside], gy[inside]], b[:, :2]]

    # ------------------------------------------------------------------ heights
    def z(self, e, n):
        """Height of the junction's surface at (e, n): the course's edge height beside the course, blending over
        level.blend_m into the arms' own profiles (inverse-distance weighted between arms)."""
        e, n = np.ravel(e).astype(float), np.ravel(n).astype(float)
        i, o = self.course.locate(e, n)
        d_edge = np.clip(np.abs(o) - self.course.half[i], 0.0, None)
        ze = self.course.edge_z(i, o)
        num, den = np.zeros(len(e)), np.zeros(len(e))
        for a in self.arms.values():
            d, k = a.tree.query(np.c_[e, n])
            w = 1.0 / (d + 1.0) ** 4
            num += w * a.z[k]
            den += w
        za = num / np.maximum(den, 1e-30) if self.arms else ze
        t = smoothstep(d_edge / float(self.lv["blend_m"]))
        return ze * (1 - t) + za * t

    def level(self, e, n, ground):
        """The ground model held to the junction: under the pad (sink_m down) out to shoulder_m beyond its edge, then
        back to `ground` over fade_m. The carriageway and the far side of the course are left alone."""
        shp = np.shape(ground)
        e, n, g = np.ravel(e).astype(float), np.ravel(n).astype(float), np.ravel(ground).astype(float).copy()
        x0, y0, x1, y1 = self.zone.bounds
        cand = np.flatnonzero((e >= x0) & (e <= x1) & (n >= y0) & (n <= y1))
        if not len(cand):
            return g.reshape(shp)
        ce, cn_ = e[cand], n[cand]
        inz = shapely.contains_xy(self.zone, ce, cn_)
        cand, ce, cn_ = cand[inz], ce[inz], cn_[inz]
        if not len(cand):
            return g.reshape(shp)
        i, o = self.course.locate(ce, cn_)
        on_road = np.abs(o) <= self.course.half[i] + 0.05
        _, kk = self._side_tree.query(np.c_[ce, cn_])
        same = np.sign(o) == self._side[kk]
        dist = shapely.distance(self.pad, shapely.points(ce, cn_))
        if self.behind_areas:
            # T-061: an `edges_behind` strip (the Bungalow's left) holds the ground to its level only under itself and
            # ground_fade_m beyond (1 m, ESTIMATED): the films' bank and the moor rising behind it stay as the ground
            # model has them (the whole pad's shoulder_m + fade_m levelled 17 m of hillside flat behind a 2 m strip)
            ba_ = unary_union(self.behind_areas)
            main_ = self.pad.difference(ba_.buffer(0.05))
            dm_ = shapely.distance(main_, shapely.points(ce, cn_)) if not main_.is_empty else np.full(len(ce), 1e9)
            db_ = shapely.distance(ba_, shapely.points(ce, cn_))
            w = np.maximum(1.0 - smoothstep((dm_ - float(self.lv["shoulder_m"])) / float(self.lv["fade_m"])),
                           1.0 - smoothstep(db_ / max(self.behind_fade_m, 1e-3)))
        else:
            w = 1.0 - smoothstep((dist - float(self.lv["shoulder_m"])) / float(self.lv["fade_m"]))
        w = np.where(on_road | ~same, 0.0, w)
        if self.ring is not None:
            # T-071: under a landmark ring (and the course's verge it overlaps) the ground stays as it was: the ring is
            # the landmark's own flat pad, and the course's verge there must not move
            w = np.where(shapely.contains_xy(self.ring["poly"].buffer(0.5), ce, cn_), 0.0, w)
        # under the pad the ground sits sink_m down (the corridor and terrain meshes are coarser than the pad: their
        # triangles must not cut up through it); behind the kerb it comes back up to the pad's level over shoulder_m
        sink = float(self.lv["sink_m"]) * (1 - smoothstep(dist / float(self.lv["shoulder_m"]))) + 0.03
        # an island another module draws on the ground (road.islands, landmarks._island: the Jubilee Oak) stands on the
        # pad's own level, not in a hole sunk under it
        for i_ in self.islands:
            if i_["kind"] == "kerbed" and i_["stands"] and not i_["drawn_here"]:
                inside = shapely.contains_xy(i_["poly"].buffer(0.5), ce, cn_)
                sink = np.where(inside, 0.0, sink)
        tgt = self.z(ce, cn_) - sink
        g[cand] = g[cand] * (1 - w) + tgt * w
        return g.reshape(shp)

    # ------------------------------------------------------------------ queries for the scenery
    def covers(self, e, n, margin=0.0):
        e, n = np.atleast_1d(e), np.atleast_1d(n)
        if margin <= 0:
            return shapely.contains_xy(self.keep, e, n)
        return shapely.dwithin(self.keep, shapely.points(e, n), margin)

    def owns_line(self, d):
        """A map side road the layout replaces: it starts at the course inside the layout's own radius and its
        first 10 m lie on the pad."""
        d = np.asarray(d, float)
        if min(np.hypot(*(d[0] - c_)) for c_ in self.anchors) > self.own_r:
            return False
        cum = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        k = int(np.searchsorted(cum, min(10.0, cum[-1])))
        p = d[min(k, len(d) - 1)]
        # T-071 third part (`owns_ring_lines`): a map line whose first 10 m lie on the ring (the landmark's pad, cut
        # out of this pad) is the map's own roundabout carriageway: the layout and the landmark draw it, so the map's
        # ribbon is not also laid on the ground under the ring (it lay 3-7 m below the ring's level pad at Governor's
        # Bridge, where the ground falls to the Dip). false = only lines on the layout's own pad, as 0.40.8.
        # T-071 fourth part: an area with `course_contact: false` does not make a map line the layout's (contact_pad).
        area = self.keep if (self.ring is not None and self.spec.get("owns_ring_lines")) else self.contact_pad
        return bool(shapely.dwithin(area, shapely.points(p[0], p[1]), 2.0))

    def rule_boundaries(self, d):
        """T-036: False for a map side road this layout replaces when it says `side_boundaries: none`: the rule's
        wall, hedge or bank each side of the map line (scenery._side_roads) is not drawn; the layout's own `walls`
        are what the films show (Signpost: grass verges, a low stone wall behind the grass triangle)."""
        return not (str(self.spec.get("side_boundaries", "rule")) == "none" and self.owns_line(d))

    def owns_mouth(self, d):
        """T-036: with `mouth_rows: layout` the layout's pad alone makes the course's mouth (contact_rows) for a map side
        road it replaces: the map piece's rule bellmouth (class width and splay, 21 m for a trunk road) is not also
        marked, so the corridor's verge is not paved beyond the layout's own corners (Signpost: a paved fan north of
        the A39's kerb). Off (the default) = both, as before T-036."""
        return str(self.spec.get("mouth_rows", "map")) == "layout" and self.owns_line(d)

    def owns_point(self, kind, e, n):
        """Map furniture the layout draws itself (signals, bollards), and the rule gate piers and wall returns at the
        mouths inside it (scenery._junction_ends, kind "mouth_end"): the layout's corners come from its plan."""
        return kind in ("traffic_signals", "bollard", "mouth_end") and math.hypot(e - self.c[0], n - self.c[1]) <= self.own_r

    def contact_rows(self, pe, pn, le, ln, half):
        """(rows, 2) bool: where the pad meets the course's edge (left, right): it lies within 0.3 m of a point 0.5, 1.5
        or 2.5 m beyond the edge (where the course's own kerb and footway would stand)."""
        out = np.zeros((len(pe), 2), bool)
        near = np.flatnonzero(np.hypot(pe - self.c[0], pn - self.c[1]) < max(150.0, self.reach + 30.0))
        # `course_contact: false` on an arm (T-071, Glencrutchery Road to the mini roundabout): the arm's tarmac makes no
        # mouth on the course (the map piece's mouth rows, verge and rule give-way line stay as they were), so the
        # course's own paint is not changed by it
        pad = getattr(self, "contact_pad", self.pad)       # T-071 fourth part: without `course_contact: false` areas
        quiet = [a.poly.buffer(0.5) for a in self.arms.values() if a.spec.get("course_contact", True) is False]
        if quiet:
            pad = pad.difference(unary_union(quiet))
        for col, sg in ((0, 1.0), (1, -1.0)):
            for b_ in (0.5, 1.5, 2.5):
                x = pe[near] + le[near] * sg * (half[near] + b_)
                y = pn[near] + ln[near] * sg * (half[near] + b_)
                out[near, col] |= shapely.dwithin(pad, shapely.points(x, y), 0.3)
        return out

    def edge_pull(self, pe, pn, le, ln, half, reach_m=8.0, step_m=0.1):
        """T-061 (19 Dec 2026): (rows, 2) metres, left and right: how far an area with `edges_behind: true` reaches
        out from the course's edge, measured along each row's normal from the edge (the run of samples on the area that
        starts within 0.5 m of the edge). The scenery's survey edges (banks, hedges, walls; scenery.island_edge_pull)
        stand that much further out, behind the strip, not on it. 0 where no such area meets the edge."""
        out = np.zeros((len(pe), 2))
        if not self.behind_areas:
            return out
        area = unary_union(self.behind_areas).buffer(0.05)
        near = np.flatnonzero(np.hypot(pe - self.c[0], pn - self.c[1]) < max(150.0, self.reach + 30.0))
        bs = np.arange(0.0, reach_m + 1e-9, step_m)
        for col, sg in ((0, 1.0), (1, -1.0)):
            x = pe[near, None] + le[near, None] * sg * (half[near, None] + bs[None, :])
            y = pn[near, None] + ln[near, None] * sg * (half[near, None] + bs[None, :])
            inside = shapely.contains_xy(area, x, y)
            for r, row in zip(near, inside):
                if not row[:int(round(0.5 / step_m)) + 1].any():
                    continue
                first = int(np.argmax(row))
                gap = np.flatnonzero(~row[first:])
                last = first + (int(gap[0]) if len(gap) else len(row) - first) - 1
                out[r, col] = float(bs[last])
        return out

    # ------------------------------------------------------------------ drawing
    kerbs_clear_of_course = True      # T-080; scenery.junction_layouts.kerbs_clear_of_course (false = as 0.39.1)

    def build(self, sc, lay, surface, P, paint_kind, furniture=True, bollard_runs=True):
        st = {"pad_m2": round(float(self.pad.area)), "pad_tris": 0, "kerb_m": 0.0, "footway_m": 0.0,
              "paint_pieces": 0, "signal_poles": 0, "signal_heads": 0, "bollards": 0,
              "islands": 0, "islands_race_day_removed": 0, "mini_discs": 0, "walls_m": 0.0, "furniture": 0,
              "chained_bollards": 0, "chain_m": 0.0, "race_covers": 0}
        if self.spec.get("fences") or any(i_["spec"].get("planting") or i_["spec"].get("kerb_paint") for i_ in self.islands):
            st.update({"fences_m": 0.0, "island_shrubs": 0, "island_painted_kerb_m": 0.0})   # T-066
        self._pad(sc, lay, P, st)
        self._kerbs(sc, lay, P, st)
        self._skirt(sc, lay, P, st)
        self._paint(lay, P, paint_kind, st)
        self._hatches(lay, P, paint_kind, st)
        self._boxes(lay, P, paint_kind, st)
        self._tram_rails(sc, lay, P, paint_kind, st)
        self._signals(sc, lay, P, st)
        self._bollards(lay, P, st)
        self._islands_draw(lay, P, paint_kind, st)
        self._walls(sc, lay, surface, P, st)
        self._fences(lay, surface, P, st)
        if furniture:
            self._furniture(lay, surface, P, st)
        if bollard_runs:
            self._bollard_runs(lay, P, st)
        self._race_covers(sc, lay, surface, P, st)
        st["kerb_m"] = round(st["kerb_m"])                  # islands add their kerbs after _kerbs rounds
        return st

    # ------------------------------------------------------------------ street furniture (T-036)
    FURNITURE_KINDS = ("lamp", "grit_bin", "litter_bin", "bollard", "lamp_standard", "field_gate")

    def furniture_spots(self):
        """`furniture` entries as (entry, foot (e, n), unit direction from the foot towards the road it serves)."""
        out = []
        for it in self.spec.get("furniture") or []:
            if it.get("kind", "lamp") not in self.FURNITURE_KINDS:
                continue
            pos = self._signal_pos(it)
            if pos is None:
                continue
            if it.get("at") in ("course", "point"):
                i, o = self.course.locate(pos[:1], pos[1:])
                i = int(i[0])
                road = -np.sign(o[0]) * np.array([self.course.le[i], self.course.ln[i]])
            else:
                p, _, _, _ = self.arms[it["arm"]].at(float(it["s_m"]))
                road = p - pos
            out.append((it, pos, road / max(float(np.linalg.norm(road)), 1e-9)))
        return out

    def _furniture(self, lay, surface, P, st):
        """`furniture` (T-036, Signpost): street furniture the films show at the junction, placed as the signal poles
        are (beside a side arm at s_m and side, or beside the course at station_m and side; out_m further out): lamp
        (street_furniture.lamp_style, `style` column by default, its arm over the road), grit_bin, litter_bin (`look`),
        bollard. It stands on the ground model (on a verge) or on the pad's kerb-height footway, whichever is higher.
        Switch: scenery.junction_layouts.furniture (false = none of these drawn)."""
        import street_furniture as sf
        for it, pos, road in self.furniture_spots():
            x, y = float(pos[0]), float(pos[1])
            zp = float(self.z(pos[:1], pos[1:])[0])
            isl = self._island_at(x, y)
            if isl is not None:                         # T-035: on a standing kerbed island's top
                z = zp + float(isl["spec"].get("kerb_h_m", KERB_H))
            elif self.covers(x, y)[0]:
                z = zp
            else:
                zg = float(np.ravel(surface(np.array([x]), np.array([y])))[0]) if surface is not None else zp
                z = max(zg, zp + KERB_H) if self.covers(x, y, 2.5)[0] else zg
            t = np.array([-road[1], road[0]])
            kind = it.get("kind", "lamp")
            if kind == "lamp":
                sf.lamp_style(lay, x, y, z, t, road, P, style=it.get("style", "column"))
            elif kind == "grit_bin":
                sf.grit_bin(lay, x, y, z, t, road, P)
            elif kind == "litter_bin":
                sf.litter_bin(lay, x, y, z, t, road, P, look=it.get("look", "metal_green"))
            elif kind == "lamp_standard":
                lamp_standard(lay, x, y, z, P, look=it.get("look", "sign_blue"))
            elif kind == "field_gate":                  # T-066: a five-bar gate along the road, `span_m` wide
                sf.five_bar_gate(lay, np.array([x, y]), t, z, P, span=float(it.get("span_m", 3.6)),
                                 look=it.get("look", "steel_grey"))
            else:
                sf.bollard(lay, x, y, z, t, road, P)
            st["furniture"] += 1

    def race_day_on(self, sc_cfg):
        """T-035: the layout's `race_day` kit is drawn (its `switch`, a scenery key, default on)."""
        rd = self.spec.get("race_day") or {}
        sw = rd.get("switch")
        return bool(rd) and (not sw or bool((sc_cfg or {}).get(sw, True)))

    def barrier_keep(self, st, sc_cfg):
        """(rows, 2) bool over course stations st (map stations): where the films' race barrier runs
        (data/raceday_survey.csv, dressing.film_barriers) stand across this layout's mouth rather than stop at it
        (`race_day.keep_barriers: [{side, from_m, to_m}]`; Parliament Square: the yellow panels along the square's front,
        SEEN 2023 onboard). Off with the race_day switch: the mouth cuts them, as other mouths do."""
        st = np.asarray(st, float)
        out = np.zeros((len(st), 2), bool)
        if not self.race_day_on(sc_cfg):
            return out
        for kb in (self.spec.get("race_day") or {}).get("keep_barriers") or []:
            col = 0 if kb.get("side", "L") == "L" else 1
            out[:, col] |= (st >= float(kb["from_m"])) & (st <= float(kb["to_m"]))
        return out

    def _race_covers(self, sc, lay, surface, P, st):
        """`race_day.covers` (T-035): padded covers round a point (the lamp island's lamp: SEEN 2022 car film and 2023
        onboard, blue padded blocks round its base), drawn as a ring of race-day padding (the scenery's wall builder,
        RaceDay kind) `size_m` across, `height_m` high, on the island's top. Off with the race_day switch."""
        if not self.race_day_on(getattr(sc, "c", None)) or not hasattr(sc, "_wall"):
            return
        for cv in (self.spec.get("race_day") or {}).get("covers") or []:
            c = to_grid([cv["around"]])[0]
            a, b = (float(v) / 2 for v in cv.get("size_m", [2.4, 2.4]))
            ring = np.array([c + [-a, -b], c + [a, -b], c + [a, b], c + [-a, b], c + [-a, -b]])
            d, _ = resample(ring, 0.5)
            isl = self._island_at(*c)
            lift = float(isl["spec"].get("kerb_h_m", KERB_H)) if isl is not None else 0.0
            zf = (lambda e, n, _l=lift: self.z(e, n) + _l)
            sc._wall(lay, d, float(cv.get("height_m", 1.1)), float(cv.get("depth_m", 0.4)), cv.get("look", "air_fence_blue"),
                     zf, P, kind="RaceDay")
            st["race_covers"] += 1

    def _island_at(self, x, y):
        """The standing kerbed island this layout draws whose outline holds (x, y), or None."""
        for i_ in self.islands:
            if i_["kind"] == "kerbed" and i_["stands"] and i_["drawn_here"] and \
                    shapely.contains_xy(i_["poly"], x, y):
                return i_
        return None

    def _bollard_runs(self, lay, P, st):
        """`bollard_runs` (T-035, Parliament Square): a row of cast bollards along a line at spacing_m, painted `look`
        (sign_blue: the square's blue heritage bollards), linked by a sagging chain when `chain` is set. Each stands
        on the pad, or on a kerbed island's top. Switch: scenery.junction_layouts.bollard_runs (false = none drawn)."""
        import street_furniture as sf
        for run in self.spec.get("bollard_runs") or []:
            d = to_grid(run["line"])
            ln_ = LineString(d)
            sp = float(run.get("spacing_m", 2.4))
            n = max(2, int(round(ln_.length / sp)) + 1)
            pts = np.array([ln_.interpolate(f, normalized=True).coords[0] for f in np.linspace(0.0, 1.0, n)])
            look = run.get("look", "sign_blue")
            h = float(run.get("height_m", 0.9))
            zs = []
            for x, y in pts:
                z = float(self.z(np.array([x]), np.array([y]))[0])
                isl = self._island_at(x, y)
                if isl is not None:
                    z += float(isl["spec"].get("kerb_h_m", KERB_H))
                zs.append(z)
                sf._octo(lay, look, x, y, z - 0.1, z + 0.12, 0.13, 0.10, P=P, sides=8, top=False)     # foot
                sf._octo(lay, look, x, y, z + 0.12, z + h - 0.12, 0.085, 0.075, P=P, sides=8, top=False)
                sf._octo(lay, look, x, y, z + h - 0.12, z + h - 0.04, 0.10, 0.10, P=P, sides=8, top=False)   # collar
                sf._octo(lay, look, x, y, z + h - 0.04, z + h + 0.06, 0.07, 0.02, P=P, sides=8)              # cap
                st["chained_bollards"] += 1
            if not run.get("chain", False):
                continue
            ch = h - 0.2                                            # chain eye below the collar
            for k in range(len(pts) - 1):
                a, b = pts[k], pts[k + 1]
                L = float(np.linalg.norm(b - a))
                u = (b - a) / max(L, 1e-9)
                nrm = np.array([-u[1], u[0], 0.0])
                f = np.linspace(0.0, 1.0, 7)
                sag = float(run.get("sag_m", 0.25)) * 4 * f * (1 - f)
                q = a[None, :] + (b - a)[None, :] * f[:, None]
                zc = zs[k] * (1 - f) + zs[k + 1] * f + ch - sag
                for j in range(len(f) - 1):
                    quad = [P(*q[j], zc[j] - 0.015), P(*q[j + 1], zc[j + 1] - 0.015),
                            P(*q[j + 1], zc[j + 1] + 0.015), P(*q[j], zc[j] + 0.015)]
                    lay.look(sf.KIND, "trim_black", *q[j], quad, nrm, corners=False)
                    lay.look(sf.KIND, "trim_black", *q[j], quad[::-1], -nrm, corners=False)
                st["chain_m"] = round(st["chain_m"] + L, 1)

    # ------------------------------------------------------------------ islands and walls
    def _flat(self, lay, kind, mat, poly, P, lift, st_key=None, st=None):
        """A polygon laid on the junction's surface at `lift` above it, cut into the pad's cells."""
        if poly is None or poly.is_empty:
            return 0
        n = 0
        x0, y0, x1, y1 = poly.bounds
        xs, ys = np.arange(x0, x1 + CELL_M, CELL_M), np.arange(y0, y1 + CELL_M, CELL_M)
        boxes = [shapely.box(a, b, a + CELL_M, b + CELL_M) for a in xs[:-1] for b in ys[:-1]] or [shapely.box(x0, y0, x1, y1)]
        for g in shapely.intersection(np.array(boxes, dtype=object), poly):
            if g.is_empty or g.area < 1e-4 or g.geom_type not in ("Polygon", "MultiPolygon"):
                continue
            for t in shapely.constrained_delaunay_triangles(g).geoms:
                q = np.asarray(t.exterior.coords)[:3, :2]
                u_, v_ = q[1] - q[0], q[2] - q[0]
                if abs(u_[0] * v_[1] - u_[1] * v_[0]) < 1e-6:
                    continue
                if u_[0] * v_[1] - u_[1] * v_[0] < 0:
                    q = q[[0, 2, 1]]
                z = self.z(q[:, 0], q[:, 1]) + lift
                cx, cy = q.mean(axis=0)
                lay.mesh(kind, mat, cx, cy).face([P(*q[k], z[k]) for k in range(3)], np.array([0, 0, 1.0]))
                n += 1
        return n

    def _islands_draw(self, lay, P, paint_kind, st):
        for i_ in self.islands:
            spec = i_["spec"]
            if i_["kind"] == "mini":
                if i_["poly"] is None or str(spec.get("race_day", "kept")) == "removed":
                    continue
                # the part of the disc beyond the course's edge (markings.py paints the part on the course)
                beyond = i_["poly"].difference(self.course_poly.buffer(-0.15))
                if not beyond.is_empty and beyond.area > 0.05:
                    self._flat(lay, paint_kind, "line_white", beyond.intersection(self.pad.buffer(0.2)), P,
                               PAINT_LIFT + float(spec.get("dome_m", 0.0)))
                st["mini_discs"] += 1
                continue
            if not i_["stands"]:
                st["islands_race_day_removed"] += 1
                continue
            if not i_["drawn_here"]:
                continue
            self._kerbed(lay, P, i_, st)
            st["islands"] += 1

    def _kerbed(self, lay, P, i_, st):
        """A raised island: a kerb round its outline (face, then a 150 mm top), its top in grass or paving at kerb
        height; with apron_m, a paved overrun ring at a lower kerb round a raised centre (a roundabout's island)."""
        spec = i_["spec"]
        kh = float(spec.get("kerb_h_m", KERB_H))
        top_mat = KERB_TOPS.get(spec.get("top", "paving"), "pavement")
        poly = i_["poly"]
        apron = float(spec.get("apron_m", 0.0))
        rings = [(poly, kh, "pavement" if apron > 0 else top_mat)]
        if apron > 0 and poly.buffer(-apron).area > 0.5:
            rings.append((poly.buffer(-apron), kh + float(spec.get("centre_kerb_h_m", 0.10)), top_mat))
        up = np.array([0, 0, 1.0])
        painted = str(spec.get("kerb_paint", "")) == "black_white"
        for k_, (pg, h, mat) in enumerate(rings):
            ring = shapely.segmentize(pg.exterior, 1.0)
            d = np.asarray(ring.coords)[:, :2]
            zb = self.z(d[:, 0], d[:, 1])
            z0 = zb - 0.03 if k_ == 0 else zb + rings[k_ - 1][1]
            if painted and k_ == 0:
                # T-066: the outer kerb as race-day painted blocks, black and white a metre each (street_furniture
                # painted_kerb: 0.15 m wide, their top 0.15 m up), centred half a kerb inside the outline; its own top
                # band and face are not drawn under them
                import street_furniture as sf
                dk = np.asarray(shapely.segmentize(pg.buffer(-KERB_W / 2, join_style="mitre").exterior, 0.5).coords)[:, :2]
                if len(dk) >= 3:
                    sf.painted_kerb(lay, dk, self.z(dk[:, 0], dk[:, 1]), P, kind="Walls")
                    st["island_painted_kerb_m"] = round(st.get("island_painted_kerb_m", 0.0)
                                                        + float(np.linalg.norm(np.diff(dk, axis=0), axis=1).sum()), 1)
                inner = pg.buffer(-KERB_W)
                self._flat(lay, "SideRoads", mat, inner, P, h)
                continue
            for a in range(len(d) - 1):
                cx, cy = d[a]
                seg = d[a + 1] - d[a]
                nrm = np.array([seg[1], -seg[0]]) / max(np.linalg.norm(seg), 1e-9)
                if shapely.contains_xy(pg, *(d[a] + seg / 2 + nrm * 0.1)):
                    nrm = -nrm                                   # the face looks out of the island
                lay.mesh("SideRoads", "kerb", cx, cy).face(
                    [P(*d[a], z0[a]), P(*d[a + 1], z0[a + 1]), P(*d[a + 1], zb[a + 1] + h), P(*d[a], zb[a] + h)],
                    np.array([*nrm, 0.0]))
                st["kerb_m"] += float(np.linalg.norm(seg))
            inner = pg.buffer(-KERB_W)
            self._flat(lay, "SideRoads", "kerb", pg.difference(inner), P, h)
            nxt = rings[k_ + 1][0] if k_ + 1 < len(rings) else None
            self._flat(lay, "SideRoads", mat, inner if nxt is None else inner.difference(nxt), P, h)
        for b in spec.get("bollards") or []:
            x, y = to_grid([b["at"]])[0]
            z = float(self.z(np.array([x]), np.array([y]))[0]) + kh
            keep_left(lay, x, y, z, P, b.get("kind", "keep_left"))
            st["bollards"] += 1
        if spec.get("nose_bollard") and i_.get("nose") is not None:          # T-066: at a strip island's nose
            x, y = (float(v) for v in i_["nose"])
            z = float(self.z(np.array([x]), np.array([y]))[0]) + kh
            keep_left(lay, x, y, z, P, str(spec["nose_bollard"]))
            st["bollards"] += 1
        if spec.get("planting"):
            self._planting(lay, P, i_, kh, st)

    def _planting(self, lay, P, i_, kh, st):
        """T-066 `planting` on a kerbed island's top: low clipped shrubs (hedge-material domes, as the garden shrubs of
        hedges_r2) about one per `per_m2` square metres, inset_m in from the kerb, and a `flower_share` of them as
        flowering clumps (shrub cards of `flower_look`). Sizes from dome_h_m and dome_r_m. Placed by the island's own
        seeded numbers, so a change elsewhere does not move them (T-065)."""
        import hedges_r2
        import trees
        from styles import rng_for
        pl = i_["spec"]["planting"]
        body = i_["poly"].buffer(-float(pl.get("inset_m", 0.5)))
        if body.is_empty or body.area < 0.5:
            return
        rng = rng_for(("island_planting", self.name, i_["name"]))
        step = math.sqrt(1.0 / max(float(pl.get("per_m2", 0.6)), 1e-3))
        x0, y0, x1, y1 = body.bounds
        gx, gy = np.meshgrid(np.arange(x0, x1 + step, step), np.arange(y0, y1 + step, step))
        px = gx.ravel() + rng.uniform(-0.35, 0.35, gx.size) * step
        py = gy.ravel() + rng.uniform(-0.35, 0.35, gy.size) * step
        keep = shapely.contains_xy(body, px, py)
        px, py = px[keep], py[keep]
        if not len(px):
            return
        zt = self.z(px, py) + kh
        h0, h1 = (float(v) for v in pl.get("dome_h_m", [0.5, 1.1]))
        r0, r1 = (float(v) for v in pl.get("dome_r_m", [0.45, 0.85]))
        share = float(pl.get("flower_share", 0.3))
        look = str(pl.get("flower_look", "fuchsia"))
        mesh_d = mesh_c = None
        for x, y, z in zip(px, py, zt):
            h, r = float(rng.uniform(h0, h1)), float(rng.uniform(r0, r1))
            if rng.random() < share:
                if mesh_c is None:
                    mesh_c = lay.mesh("Shrubs", "veg_shrubs", float(x), float(y))
                trees.shrub_cards(mesh_c, P, rng, look, float(x), float(y), float(z), h, r, cards=3)
            else:
                if mesh_d is None:
                    mesh_d = lay.mesh("Shrubs", "hedge", float(x), float(y))
                tv = float(rng.uniform(0.55, 0.75))                          # the dark gloss of rhododendron leaves
                hedges_r2._dome(mesh_d, P, float(x), float(y), float(z), h, r, rng, (tv * 0.85, tv, tv * 0.8))
            st["island_shrubs"] = st.get("island_shrubs", 0) + 1

    def _fences(self, lay, surface, P, st):
        """T-066 `fences`: a timber post-and-rail fence beside an arm (`arm`, `side` L/R walking out along it), out_m
        beyond its carriageway's edge, from s0_m to s1_m along the arm, on the ground model (or the pad's level where
        the ground model is lower), h_m high, a post every post_every_m, in `look` (pole_wood)."""
        import street_furniture as sf
        for f in self.spec.get("fences") or []:
            a = self.arms.get(f.get("arm"))
            if a is None:
                continue
            k = np.flatnonzero((a.s >= float(f.get("s0_m", 0.0))) & (a.s <= float(f.get("s1_m", a.s[-1]))))
            if len(k) < 2:
                continue
            sg = 1.0 if str(f.get("side", "L")) == "L" else -1.0
            d = a.pts[k] + a.nl[k] * sg * (a.w / 2 + float(f.get("out_m", 3.0)))
            zz = np.ravel(surface(d[:, 0], d[:, 1])) if surface is not None else self.z(d[:, 0], d[:, 1])
            sf.railings(lay, d, zz, P, look=f.get("look", "pole_wood"), h=float(f.get("h_m", 1.2)),
                        post_every=float(f.get("post_every_m", 2.4)))
            st["fences_m"] = round(st.get("fences_m", 0.0) + float(np.linalg.norm(np.diff(d, axis=0), axis=1).sum()), 1)

    def _walls(self, sc, lay, surface, P, st):
        """`walls`: a wall along a side arm, drawn with the scenery's own wall builder on the ground model."""
        for w in self.spec.get("walls") or []:
            d, _ = resample(to_grid(w["line"]), 1.0)
            if len(d) < 2 or not hasattr(sc, "_wall"):
                continue
            sc._wall(lay, d, float(w.get("height_m", 1.5)), float(w.get("width_m", 0.5)), w.get("look", "stone_wall"),
                     surface, P, kind="Walls")
            st["walls_m"] += round(float(np.linalg.norm(np.diff(d, axis=0), axis=1).sum()), 1)

    def _pad(self, sc, lay, P, st):
        x0, y0, x1, y1 = self.pad.bounds
        xs, ys = np.arange(x0, x1 + CELL_M, CELL_M), np.arange(y0, y1 + CELL_M, CELL_M)
        boxes = [shapely.box(a, b, a + CELL_M, b + CELL_M) for a in xs[:-1] for b in ys[:-1]]
        pieces = shapely.intersection(np.array(boxes, dtype=object), self.pad)
        mouth_r = float(self.spec.get("mouth_surface_m", 45.0))
        for g in pieces:
            if g.is_empty or g.area < 1e-4:
                continue
            tris = shapely.constrained_delaunay_triangles(g) if g.geom_type in ("Polygon", "MultiPolygon") else None
            if tris is None:
                continue
            for t in tris.geoms:
                q = np.asarray(t.exterior.coords)[:3, :2]
                u_, v_ = q[1] - q[0], q[2] - q[0]
                if abs(u_[0] * v_[1] - u_[1] * v_[0]) < 1e-6:
                    continue
                z = self.z(q[:, 0], q[:, 1])
                cx, cy = q.mean(axis=0)
                # the crossing and its first stretch in the course's asphalt (scenery.junction_surface), beyond: the
                # side road's own (SEEN 2022 car film 755-758 s: one grey sheet across the crossing)
                past = 0.0 if math.hypot(cx - self.c[0], cy - self.c[1]) <= mouth_r else 99.0
                m = lay.mesh("SideRoads", sc.junction_material(past), cx, cy)
                m.face([P(*q[k], z[k]) for k in range(3)], np.array([0, 0, 1.0]))
                st["pad_tris"] += 1

    def _kerb_lines(self, sc):
        """The pad's outline where a kerb stands: not along the course, not across an arm's end beyond its kerb_m,
        not against a building. `kerbs: none` on the layout (Milntown's drive, 19 Dec 2026): no kerb anywhere, the pad
        meets the walls and the ground flush (a private drive's apron)."""
        if str(self.spec.get("kerbs", "")) == "none":
            return []
        ring = self.pad.boundary
        cut = [self.course_poly.buffer(0.4)]
        for a in self.arms.values():
            km = float(a.spec.get("kerb_m", 0.0))
            far = a.pts[a.s >= a.s[a.k0] + km]
            if len(far) >= 2:
                cut.append(LineString(far).buffer(a.w / 2 + 1.0, cap_style="flat"))
            elif len(far) == 1:
                cut.append(shapely.points(*far[0]).buffer(a.w))
        bl = [g for _, g in getattr(sc, "buildings", []) if g.distance(self.pad) < 2.0]
        if bl:
            cut.append(unary_union(bl).buffer(1.5))
        cut += [i_["poly"].buffer(0.3) for i_ in self.islands if i_["kind"] == "kerbed" and i_["stands"]]   # own kerb
        if self.ring is not None:                   # T-071: the arms run on into the ring's pad: no kerb across a mouth
            cut.append(self.ring["poly"].buffer(0.3))
        lines = ring.difference(unary_union(cut))
        return [g for g in (lines.geoms if hasattr(lines, "geoms") else [lines])
                if g.geom_type == "LineString" and g.length >= 1.0]

    def _footway_w(self, p):
        """Footway width beside the pad at boundary point p: from the nearest arm's footway (L/R walking out)."""
        best, wid = 1e9, 0.0
        for a in self.arms.values():
            d, k = a.tree.query(p)
            if d < best:
                v = p - a.pts[k]
                side = "L" if float(v @ a.nl[k]) > 0 else "R"
                fw = a.spec.get("footway") or {}
                past = a.s[k] - a.s[a.k0]
                wid = float(fw.get(side, 0.0)) if past <= float(a.spec.get("kerb_m", 0.0)) else 0.0
                best = d
        return wid

    def _kerbs(self, sc, lay, P, st):
        for ln_ in self._kerb_lines(sc):
            d = np.asarray(shapely.segmentize(ln_, 1.0).coords)[:, :2]
            if len(d) < 2:
                continue
            t = np.gradient(d, axis=0)
            t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
            nrm = np.c_[t[:, 1], -t[:, 0]]
            # outward: away from the pad
            probe = d + nrm * 0.3
            flip = shapely.contains_xy(self.pad, probe[:, 0], probe[:, 1])
            if flip.mean() > 0.5:
                nrm = -nrm
            z = self.z(d[:, 0], d[:, 1])
            fw = np.array([self._footway_w(p) for p in d])
            fw = np.convolve(np.r_[fw[:2], fw, fw[-2:]], np.ones(5) / 5, mode="valid")   # no steps in the width
            reach = KERB_W + np.where(fw > 0.2, fw, VERGE_W)
            if self.kerbs_clear_of_course:
                # T-080 (Chris's drive of 0.39.1, "bump on exit of Parliament Square"): where a kerb line ends beside
                # the course and turns towards it, its footway ran on into the carriageway (38,180 L: a pavement corner
                # 1.7 m inside the left edge, 8 cm above the road; also Braddan 2,645 R, the Nook 59,566 and 59,823 L).
                # Each kerb, footway and verge now stops short of the course's edge.
                reach = clear_of(self.course_poly, d, nrm, reach)
            k1 = d + nrm * np.minimum(KERB_W, reach)[:, None]
            outer = d + nrm * reach[:, None]
            zt = z + KERB_H
            for k in range(len(d) - 1):
                cx, cy = d[k]
                face = lambda a, b, c_, e_, nv, mat: lay.mesh("SideRoads", mat, cx, cy).face([a, b, c_, e_], nv)   # noqa: E731
                up = np.array([0, 0, 1.0])
                # kerb face (from just under the pad), kerb top, footway or verge, skirt down into the ground
                face(P(*d[k], z[k] - 0.03), P(*d[k + 1], z[k + 1] - 0.03), P(*d[k + 1], zt[k + 1]), P(*d[k], zt[k]),
                     np.array([*(-nrm[k]), 0.0]), "kerb")
                face(P(*d[k], zt[k]), P(*d[k + 1], zt[k + 1]), P(*k1[k + 1], zt[k + 1]), P(*k1[k], zt[k]), up, "kerb")
                mat = "pavement" if fw[k] > 0.2 else "grass_verge"
                if max(reach[k], reach[k + 1]) < 0.05:       # T-080: nothing fits between the kerb line and the course
                    continue
                face(P(*k1[k], zt[k]), P(*k1[k + 1], zt[k + 1]), P(*outer[k + 1], zt[k + 1] - 0.02),
                     P(*outer[k], zt[k] - 0.02), up, mat)
                face(P(*outer[k], zt[k] - 0.02), P(*outer[k + 1], zt[k + 1] - 0.02), P(*outer[k + 1], z[k + 1] - 0.35),
                     P(*outer[k], z[k] - 0.35), np.array([*nrm[k], 0.0]), mat)
                st["kerb_m"] += float(np.linalg.norm(d[k + 1] - d[k]))
                if fw[k] > 0.2:
                    st["footway_m"] += float(np.linalg.norm(d[k + 1] - d[k]))
        st["kerb_m"], st["footway_m"] = round(st["kerb_m"]), round(st["footway_m"])

    # ------------------------------------------------------------------ T-110 (the Bungalow, 19 Dec 2026)
    def _skirt(self, sc, lay, P, st):
        """`edge_skirt_m` with `kerbs: none`: a face of the pad's own tarmac from its outline straight down this far,
        where the outline is not the course's edge, so a flush pad with no kerb shows no gap over the ground held
        level.sink_m under it (the forecourt meets the grass the way the films show it, with no kerb)."""
        dz = float(self.spec.get("edge_skirt_m", 0.0))
        if dz <= 0 or str(self.spec.get("kerbs", "")) != "none":
            return
        lines = self.pad.boundary.difference(self.course_poly.buffer(0.4))
        cut = [i_["poly"].buffer(0.3) for i_ in self.islands if i_["kind"] == "kerbed" and i_["stands"]]
        if cut:
            lines = lines.difference(unary_union(cut))
        st["skirt_m"] = 0.0
        for ln_ in (lines.geoms if hasattr(lines, "geoms") else [lines]):
            if ln_.geom_type != "LineString" or ln_.length < 0.5:
                continue
            d = np.asarray(shapely.segmentize(ln_, 2.0).coords)[:, :2]
            z = self.z(d[:, 0], d[:, 1])
            for k in range(len(d) - 1):
                t = d[k + 1] - d[k]
                nrm = np.array([t[1], -t[0]]) / max(float(np.linalg.norm(t)), 1e-9)
                mid = (d[k] + d[k + 1]) / 2
                if shapely.contains_xy(self.pad, *(mid + nrm * 0.2)):
                    nrm = -nrm                                   # outward, away from the pad
                cx, cy = d[k]
                lay.mesh("SideRoads", sc.junction_material(99.0), cx, cy).face(
                    [P(*d[k], z[k]), P(*d[k + 1], z[k + 1]), P(*d[k + 1], z[k + 1] - dz), P(*d[k], z[k] - dz)],
                    np.array([*nrm, 0.0]))
                st["skirt_m"] += float(np.linalg.norm(t))
        st["skirt_m"] = round(st["skirt_m"])

    def _stripes(self, poly, angle, gap, width):
        """Parallel stripes `width` wide every `gap` metres across `poly`, at `angle` (radians, world)."""
        u = np.array([math.cos(angle), math.sin(angle)])
        v = np.array([-u[1], u[0]])
        c = np.asarray(poly.centroid.coords[0])
        r = math.hypot(poly.bounds[2] - poly.bounds[0], poly.bounds[3] - poly.bounds[1])
        out = []
        for k in np.arange(-r, r + 1e-9, gap):
            ln_ = LineString([c + v * k - u * r, c + v * k + u * r]).buffer(width / 2, cap_style="flat")
            g = ln_.intersection(poly)
            if not g.is_empty and g.area > 0.005:
                out.append(g)
        return out

    def _course_angle(self, p):
        """World angle of the course's direction of travel nearest point p."""
        i, _ = self.course.locate(p[:1], p[1:])
        return math.atan2(-float(self.course.le[i[0]]), float(self.course.ln[i[0]]))

    def _hatches(self, lay, P, kind, st):
        """`hatches` (TSRGD diagram 1040, white diagonal hatching): the polygon's outline (outline_m wide) and stripes
        every stripe_m metres at angle_deg to the course's direction of travel, line_m wide; on the pad only."""
        keep = self.pad.buffer(-0.05)
        for h in self.spec.get("hatches") or []:
            poly = Polygon(to_grid(h["polygon"])).buffer(0)
            lw, ow = float(h.get("line_m", 0.15)), float(h.get("outline_m", 0.15))
            ang = self._course_angle(np.asarray(poly.centroid.coords[0])) + math.radians(float(h.get("angle_deg", 45.0)))
            parts = [poly.difference(poly.buffer(-ow))] if ow > 0 else []
            parts += self._stripes(poly.buffer(-ow), ang, float(h.get("stripe_m", 2.0)), lw)
            for g in parts:
                g = g.intersection(keep)
                if g.is_empty or g.area < 0.005:
                    continue
                self._flat(lay, kind, h.get("material", "line_white"), g, P, PAINT_LIFT)
                st["paint_pieces"] += 1
                st["hatch_pieces"] = st.get("hatch_pieces", 0) + 1

    def _boxes(self, lay, P, kind, st):
        """`boxes` (TSRGD diagram 1043, the yellow box): the outline border_m wide and criss-cross lines line_m wide
        every cross_m metres both ways at 45 degrees to the box's first side; on the pad only."""
        keep = self.pad.buffer(-0.05)
        for b in self.spec.get("boxes") or []:
            pts = to_grid(b["polygon"])
            poly = Polygon(pts).buffer(0)
            bw, lw, gap = float(b.get("border_m", 0.15)), float(b.get("line_m", 0.1)), float(b.get("cross_m", 2.0))
            a0 = math.atan2(*(pts[1] - pts[0])[::-1])
            inner = poly.buffer(-bw)
            parts = [poly.difference(inner)]
            for da in (math.pi / 4, -math.pi / 4):
                parts += self._stripes(inner, a0 + da, gap, lw)
            for g in parts:
                g = g.intersection(keep)
                if g.is_empty or g.area < 0.005:
                    continue
                self._flat(lay, kind, b.get("material", "line_yellow"), g, P, PAINT_LIFT + 0.002)
                st["paint_pieces"] += 1
                st["box_pieces"] = st.get("box_pieces", 0) + 1

    def _tram_rails(self, sc, lay, P, kind, st):
        """`tram_rails`: the map's rails (data/raw/iom_segments.parquet, the classes given) where they cross the pad,
        laid in it as on the course's crossing (T-104): each rail a grey head rail_m wide just over the pad (look
        tram_rail) between a dark groove on the gauge side and a dark sealed joint on the field side (line_black). The
        ground under the pad, where landmarks._tramway lays its ballast and rails, lies level.sink_m below it."""
        tr = self.spec.get("tram_rails") or {}
        if not tr or not tr.get("enabled", True):
            return
        from scenery import load
        root = Path(getattr(sc, "work", None) or getattr(sc, "root", Path(__file__).resolve().parents[1]))
        keep = self.pad.buffer(-0.05)
        classes = tuple(tr.get("classes", ["light_rail"]))
        segs = load(root / "data/raw/iom_segments.parquet", self.pad.buffer(2.0),
                    lambda r: r["subtype"] == "rail" and r["class"] in classes)
        gauge, rh = float(tr.get("gauge_m", 1.067)), float(tr.get("rail_m", 0.07)) / 2
        gw, fw = float(tr.get("groove_m", 0.04)), float(tr.get("field_joint_m", 0.03))
        st["tram_rail_m"] = 0.0
        for _, g in segs:
            for part in getattr(g, "geoms", [g]):
                if part.geom_type != "LineString" or not part.intersects(self.pad):
                    continue
                for s_ in (-1.0, 1.0):
                    o = s_ * gauge / 2
                    rail = part.offset_curve(o).buffer(rh, cap_style="flat").intersection(keep)
                    in_ = part.offset_curve(o - s_ * (rh + gw / 2)).buffer(gw / 2, cap_style="flat").intersection(keep)
                    out_ = part.offset_curve(o + s_ * (rh + fw / 2)).buffer(fw / 2, cap_style="flat").intersection(keep)
                    for gg, mat, lift in ((in_, "line_black", PAINT_LIFT), (out_, "line_black", PAINT_LIFT)):
                        if not gg.is_empty and gg.area > 1e-4:
                            self._flat(lay, kind, mat, gg, P, lift)
                            st["paint_pieces"] += 1
                    if not rail.is_empty and rail.area > 1e-4:
                        self._flat_look(lay, "Rail", tr.get("look", "tram_rail"), rail, P, PAINT_LIFT + 0.01)
                        st["tram_rail_m"] += float(rail.area / (2 * rh))
        st["tram_rail_m"] = round(st["tram_rail_m"], 1)

    def _flat_look(self, lay, kind, look, poly, P, lift):
        """As _flat, in an atlas look (lay.look) rather than a material."""
        for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
            if g.geom_type != "Polygon" or g.area < 1e-4:
                continue
            for t in shapely.constrained_delaunay_triangles(g).geoms:
                q = np.asarray(t.exterior.coords)[:3, :2]
                u_, v_ = q[1] - q[0], q[2] - q[0]
                cr = u_[0] * v_[1] - u_[1] * v_[0]
                if abs(cr) < 1e-7:
                    continue
                if cr < 0:
                    q = q[[0, 2, 1]]
                z = self.z(q[:, 0], q[:, 1]) + lift
                lay.look(kind, look, *q.mean(axis=0), [P(*q[k], z[k]) for k in range(3)], np.array([0, 0, 1.0]),
                         corners=False)

    def _quad_strip(self, lay, P, kind, pts, lo, hi, nl, st):
        """Paint between offsets lo and hi (left of the arm) along the points pts (consecutive pairs)."""
        a, b = pts + nl * lo, pts + nl * hi
        za = self.z(a[:, 0], a[:, 1]) + PAINT_LIFT
        zb = self.z(b[:, 0], b[:, 1]) + PAINT_LIFT
        for k in range(len(pts) - 1):
            m = lay.mesh(kind, "line_white", *pts[k])
            m.face([P(*a[k], za[k]), P(*a[k + 1], za[k + 1]), P(*b[k + 1], zb[k + 1]), P(*b[k], zb[k])],
                   np.array([0, 0, 1.0]))
            st["paint_pieces"] += 1

    def _broken_across(self, lay, P, kind, a, s, width, lo, hi, mark, gap, st):
        """A broken line across arm a at distance s, `width` deep along the arm, dashes between offsets lo and hi."""
        p, t, nl, _ = a.at(s)
        ends = np.array([p - t * width / 2, p + t * width / 2])
        o = lo
        while o < hi - 0.05:
            self._quad_strip(lay, P, kind, ends, o, min(o + mark, hi), np.array([nl, nl]), st)
            o += mark + gap

    def _give_way(self, lay, P, kind, a, s, st):
        """Give-way line (TSRGD 1003) across the approach half of arm a at s (its nearer line), and the triangle
        (1023) before it when the arm's `triangle` is set. Returns where the centre line may start."""
        g = {**self.mk["give_way"], **(a.spec.get("give_way") or {})}
        wd, ap = float(g["width_m"]), float(g["apart_m"])
        rows = int(g.get("rows", 2))       # T-071 fourth part: `give_way: {rows: 1, ...}` one row (a roundabout entry)
        lo, hi = -(a.w / 2 - 0.2), -0.1
        if a.spec.get("oneway"):                       # T-071: a one-way entry: the line runs across it all
            lo, hi = -(a.w / 2 - 0.2), a.w / 2 - 0.2
        for s_ in (s + wd / 2, s + wd * 1.5 + ap)[:max(1, min(rows, 2))]:
            self._broken_across(lay, P, kind, a, s_, wd, lo, hi, float(g["mark_m"]), float(g["gap_m"]), st)
        depth = 2 * wd + ap if rows >= 2 else wd
        if a.spec.get("triangle"):
            tr = self.mk["triangle"]
            L, W, lw = float(tr["length_m"]), float(tr["width_m"]), float(tr["line_m"])
            s_base = s + depth + float(tr["before_m"])          # the base nearer the junction, the point away
            o_mid = 0.0 if a.spec.get("oneway") else -a.w / 4
            p, t, nl, _ = a.at(s_base)                       # the base: one bar across
            self._quad_strip(lay, P, kind, np.array([p - t * lw / 2, p + t * lw / 2]), o_mid - W / 2, o_mid + W / 2,
                             np.array([nl, nl]), st)
            for o1 in (o_mid - W / 2, o_mid + W / 2):          # the two long sides, meeting at the point
                ss = np.linspace(s_base, s_base + L, 5)
                oo = np.linspace(o1, o_mid, len(ss))
                pts = np.array([a.at(s_)[0] + a.at(s_)[2] * o_ for s_, o_ in zip(ss, oo)])
                tt = np.gradient(pts, axis=0)
                tt /= np.maximum(np.linalg.norm(tt, axis=1, keepdims=True), 1e-9)
                self._quad_strip(lay, P, kind, pts, -lw / 2, lw / 2, np.c_[-tt[:, 1], tt[:, 0]], st)
        return s + depth

    def _crossing(self, lay, P, kind, a, cr, st):
        """A signalled pedestrian crossing on arm a at cr.s_m: two lines of square studs across the arm (TSRGD
        1055.1) and a stop line on each approach half, stop_back_m from the studs."""
        c = self.mk["crossing"]
        s = float(cr["s_m"])
        half = float(c["studs_apart_m"]) / 2
        sm, gp = float(c["stud_m"]), float(c["stud_gap_m"])
        for s_ in (s - half, s + half):
            self._broken_across(lay, P, kind, a, s_, sm, -(a.w / 2 - 0.2), a.w / 2 - 0.2, sm, gp, st)
        sw = float(self.mk["stop_line_m"])
        back = half + float(c["stop_back_m"]) + sw / 2
        for s_, lo, hi in ((s + back, -(a.w / 2 - 0.2), -0.05), (s - back, 0.05, a.w / 2 - 0.2)):
            p, t, nl, _ = a.at(s_)
            self._quad_strip(lay, P, kind, np.array([p - t * sw / 2, p + t * sw / 2]), lo, hi, np.array([nl, nl]), st)

    def _paint(self, lay, P, kind, st):
        cl = self.mk["centre_line"]
        lw = float(cl["width_m"])
        for a in self.arms.values():
            stop = a.spec.get("stop_m")
            gw = a.spec.get("give_way_m")
            for cr in a.spec.get("crossings") or []:
                self._crossing(lay, P, kind, a, cr, st)
            if stop is None and gw is None and not a.spec.get("centre_line"):
                continue
            sw = float(self.mk["stop_line_m"])
            if stop is not None:
                stop = float(stop)
                p, t, nl, k = a.at(stop)
                # the signal stop line across the approach half: traffic comes in towards s = 0 and keeps left, so its
                # half lies to the right walking out along the arm (TSRGD diagram 1001; ESTIMATED 300 mm)
                ends = np.array([p - t * sw / 2, p + t * sw / 2])
                self._quad_strip(lay, P, kind, ends, -(a.w / 2 - 0.2), -0.05, np.array([nl, nl]), st)
                s0 = stop + sw / 2
            elif gw is not None:
                s0 = self._give_way(lay, P, kind, a, float(gw), st)
            else:                               # T-037: `centre_line: true` without a stop or give-way line
                s0 = 0.0
            # centre_from_m: the centre line starts further out (beyond a splitter island in the mouth)
            s0 = max(s0, float(a.spec.get("centre_from_m", 0.0)))
            # centre line out from the stop or give-way line: warning modules, then lane modules (TSRGD 1004 / 1008);
            # centre_to_m (T-037): where it ends on the arm (an arm that rejoins the course)
            s_end = min(float(cl["to_m"]), float(a.spec.get("centre_to_m", 1e9)), a.s[-1] - 1.0)
            s = s0
            while s < s_end:
                warn = s - s0 < float(cl["warning_m"])
                mark, gap = (cl["warning"] if warn else cl["lane"])
                s1 = min(s + float(mark), s_end)
                ss = np.linspace(s, s1, max(2, int(math.ceil((s1 - s) / 1.0)) + 1))
                idx = np.clip(np.searchsorted(a.s, ss), 0, len(a.s) - 1)
                pts = np.c_[np.interp(ss, a.s, a.pts[:, 0]), np.interp(ss, a.s, a.pts[:, 1])]
                self._quad_strip(lay, P, kind, pts, -lw / 2, lw / 2, a.nl[idx], st)
                s = s1 + float(gap)
        for el in self.spec.get("edge_lines") or []:
            pts, ss = resample(to_grid(el["line"]), 1.0 if not el.get("dash") else 0.5)
            t = np.gradient(pts, axis=0)
            t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
            nl = np.c_[-t[:, 1], t[:, 0]]
            hw = float(el.get("width_m", 0.1)) / 2
            if el.get("dash"):                         # T-071: a broken line, [mark, gap] metres
                mk, gp = (float(v) for v in el["dash"])
                on = np.mod(ss, mk + gp) < mk
                k = 0
                while k < len(pts) - 1:
                    if not on[k]:
                        k += 1
                        continue
                    k1 = k
                    while k1 + 1 < len(pts) and on[k1 + 1]:
                        k1 += 1
                    if k1 > k:
                        self._quad_strip(lay, P, kind, pts[k:k1 + 1], -hw, hw, nl[k:k1 + 1], st)
                    k = k1 + 1
                continue
            self._quad_strip(lay, P, kind, pts, -hw, hw, nl, st)
        self._marks(lay, P, kind, st)

    # ------------------------------------------------------------------ marks (T-071)
    def _mark_polys(self, m):
        """Shapely polygons (grid) of one `marks` entry on an arm: `give_way` (TSRGD 1003, two broken lines across the
        whole carriageway at s_m, the second upstream of travel), `arrow` (a lane arrow at s_m, its tip downstream:
        `shape` ahead (diagram 1038), left or right (1036/1037: the stem, then the head turned 40 degrees), length_m).
        `travel: out` = traffic moving along the arm away from its first point (increasing s), `in` the other way.
        `s_from_end_m` measures s back from the arm's last point beyond the course (k1)."""
        a = self.arms.get(m.get("arm"))
        if a is None:
            return []
        s = float(m["s_m"]) if m.get("s_m") is not None else float(a.s[a.k1]) - float(m.get("s_from_end_m", 0.0))
        sg = 1.0 if str(m.get("travel", "out")) == "out" else -1.0

        def at(s_, o_):
            s_ = float(np.clip(s_, a.s[0], a.s[-1]))
            p = np.array([np.interp(s_, a.s, a.pts[:, 0]), np.interp(s_, a.s, a.pts[:, 1])])
            k = int(np.clip(np.searchsorted(a.s, s_), 0, len(a.s) - 1))
            return p + a.nl[k] * o_
        out = []
        if m["kind"] == "give_way":
            g = self.mk["give_way"]
            wd, ap, mk, gp = (float(g[k_]) for k_ in ("width_m", "apart_m", "mark_m", "gap_m"))
            lo, hi = (float(v) for v in m.get("across_m", [-(a.w / 2 - 0.2), a.w / 2 - 0.2]))
            for c_ in (wd / 2, wd * 1.5 + ap):
                sc_ = s - sg * c_
                o = lo
                while o < hi - 0.05:
                    o1 = min(o + mk, hi)
                    out.append(Polygon([at(sc_ - wd / 2, o), at(sc_ + wd / 2, o), at(sc_ + wd / 2, o1), at(sc_ - wd / 2, o1)]))
                    o = o1 + gp
        elif m["kind"] == "arrow":
            L = float(m.get("length_m", 6.0))
            o = float(m.get("offset_m", 0.0)) * sg          # offset_m: + = the driver's left (travel direction)
            sw, hl, hw = 0.15, 1.6, 0.75                    # ESTIMATED proportions of the TSRGD arrows
            shape = str(m.get("shape", "ahead"))
            tip = s
            tail = s - sg * L

            def stem(s0, s1, o0, o1):
                return LineString([at(s0, o0), at(s1, o1)]).buffer(sw / 2, cap_style="flat")
            if shape == "ahead":
                base = tip - sg * hl
                out.append(stem(tail, base, o, o))
                out.append(Polygon([at(base, o - hw / 2 * sg), at(tip, o), at(base, o + hw / 2 * sg)]))
            else:
                turn = 1.0 if shape == "left" else -1.0        # to the driver's left or right
                bend = tail + sg * L * 0.55
                out.append(stem(tail, bend, o, o))
                # the head: a short limb turned towards the side, ending in the triangle
                d_ = 2.2
                s_end, o_end = bend + sg * d_ * 0.77, o + turn * sg * d_ * 0.64
                out.append(stem(bend, s_end, o, o_end))
                p0, p1 = at(bend, o), at(s_end, o_end)
                u = (p1 - p0) / max(float(np.linalg.norm(p1 - p0)), 1e-9)
                v = np.array([-u[1], u[0]])
                tp = p1 + u * hl
                out.append(Polygon([p1 - v * hw / 2, tp, p1 + v * hw / 2]))
        return [g_.buffer(0) for g_ in out if not g_.is_empty]

    def _marks(self, lay, P, kind, st):
        marks = self.spec.get("marks") or []
        if not marks:
            return
        keep = self.pad.buffer(-0.05)                  # never on the course's carriageway or off the pad
        for m in marks:
            for g in self._mark_polys(m):
                g = g.intersection(keep)
                if g.is_empty or g.area < 0.005:
                    continue
                self._flat(lay, kind, "line_white", g, P, PAINT_LIFT)
                st["paint_pieces"] += 1
                st["marks"] = st.get("marks", 0) + 1

    def _signal_pos(self, sg):
        """Foot of a signal pole (e, n) and whether it stands on a footway. `at: point` (T-035): a map point
        `point: [lat, lon]` (a lamp on an island in a square)."""
        crs = self.course
        if sg.get("at") == "point":
            return to_grid([sg["point"]])[0]
        if sg.get("at") == "course":
            s_map = crs.s_map if getattr(crs, "s_map", None) is not None else None
            if s_map is None:
                return None
            i = int(np.argmin(np.abs(s_map - float(sg["station_m"]))))
            sgn = 1.0 if sg.get("side", "L") == "L" else -1.0
            o = sgn * (crs.half[i] + 0.6 + float(sg.get("out_m", 0.0)))
            return np.array([crs.pe[i] + crs.le[i] * o, crs.pn[i] + crs.ln[i] * o])
        a = self.arms.get(sg.get("arm"))
        if a is None:
            return None
        p, t, nl, _ = a.at(float(sg["s_m"]))
        sgn = 1.0 if sg.get("side", "L") == "L" else -1.0
        fw = float((a.spec.get("footway") or {}).get(sg.get("side", "L"), 0.0))
        return p + nl * sgn * (a.w / 2 + KERB_W + (0.5 if fw > 0.2 else 0.35) + float(sg.get("out_m", 0.0)))

    def _face_dir(self, pos, arm_id, outbound=False, s_m=None):
        """Unit direction a head faces to be seen by traffic on arm_id coming towards the junction; with outbound, by
        traffic on the arm leaving the junction (a pelican crossing's far-side signal: it faces back towards the
        junction, 25 m along the arm before the pole at s_m)."""
        if arm_id in ("in", "out"):
            far = self.c + self.dir[arm_id] * 40.0
        elif outbound:
            far, _, _, _ = self.arms[arm_id].at(max(0.0, float(s_m or 0.0) - 25.0))
        else:
            a = self.arms[arm_id]
            far, _, _, _ = a.at(float(a.spec.get("stop_m", 20.0)) + 25.0)
        d = far - pos
        return d / max(np.linalg.norm(d), 1e-9)

    def _signals(self, sc, lay, P, st):
        for sg in self.spec.get("signals") or []:
            pos = self._signal_pos(sg)
            if pos is None:
                continue
            z = float(self.z(pos[:1], pos[1:])[0]) + (KERB_H if not self.covers(pos[0], pos[1])[0] else 0.0)
            heads = [(self._face_dir(pos, f["arm"], bool(f.get("outbound")), sg.get("s_m")), f.get("lit", "red"))
                     for f in sg.get("faces") or []
                     if f["arm"] in self.dir]
            signal_pole(lay, pos[0], pos[1], z, heads, P)
            st["signal_poles"] += 1
            st["signal_heads"] += len(heads)

    def _bollards(self, lay, P, st):
        b = self.spec.get("bollards") or {}
        pts = to_grid(b.get("points") or [])
        if not len(pts):
            return
        z = self.z(pts[:, 0], pts[:, 1])
        import street_furniture as sf
        for (x, y), z_ in zip(pts, z):
            sf._octo(lay, "trim_black", x, y, z_ - 0.1, z_ + 0.95,
                     0.07, P=P, sides=8)
            sf._octo(lay, "frame_white", x, y, z_ + 0.80, z_ + 0.88, 0.072, P=P, sides=8, top=False)
            st["bollards"] += 1

    def plan_rows(self):
        """One row per arm for the plan table (docs/junctions/<name>.md)."""
        rows = []
        for a in self.arms.values():
            k60 = min(len(a.z) - 1, a.k0 + 60)
            g = np.diff(a.z) / np.maximum(np.diff(a.s), 1e-9)
            rows.append({"junction": self.name, "arm": a.name, "width_m": a.w,
                         "modelled_m": round(float(a.s[-1] - a.s[a.k0])),
                         "level_start_m": round(a.z0, 2), "level_at_60m_m": round(float(a.z[k60]), 2),
                         "drop_first_60m_m": round(float(a.z0 - a.z[k60]), 2),
                         "steepest_pct": round(float(np.abs(g).max() * 100), 1) if len(g) else 0.0,
                         "stop_line_m": a.spec.get("stop_m", ""), "footway": a.spec.get("footway") or {}})
        for a, b, r, f in self.fillets:
            rows.append({"junction": self.name, "corner": f"{a}/{b}", "radius_m": r, "area_m2": round(float(f.area), 1)})
        for i_ in self.islands:
            c = i_.get("centre")
            if c is None and i_["poly"] is not None:
                c = np.array(i_["poly"].centroid.coords[0])
            k, o = self.course.locate(c[:1], c[1:]) if c is not None else ([0], [0.0])
            s_map = getattr(self.course, "s_map", None)
            rows.append({"junction": self.name, "island": i_["name"], "kind": i_["kind"],
                         "station_m": round(float(s_map[int(k[0])]), 1) if s_map is not None else "",
                         "offset_m": round(float(o[0]), 1),
                         "size_m": i_.get("dia", round(float(i_["poly"].area), 1) if i_["poly"] is not None else ""),
                         "race_day": i_["spec"].get("race_day", "kept"), "drawn_by": i_["spec"].get("drawn_by", "layout")})
        return rows


def keep_left(lay, x, y, z, P, kind="keep_left"):
    """A traffic island's bollard: `keep_left` the internally lit yellow bollard with a blue band where its keep-left
    sign sits (SEEN 2022 car film 197-211 s at Braddan and Quarterbridge), `white` the plain white one. ESTIMATED: 1.05 m
    high, 0.3 m across, as the common plastic bollards are."""
    import street_furniture as sf
    if kind == "white":
        sf._octo(lay, "steel_white", x, y, z - 0.05, z + 1.0, 0.16, 0.13, P=P, sides=10)
        return
    sf._octo(lay, "banner_yellow", x, y, z - 0.05, z + 0.55, 0.17, 0.15, P=P, sides=10)
    sf._octo(lay, "sign_blue", x, y, z + 0.55, z + 0.92, 0.15, 0.14, P=P, sides=10, top=False)
    sf._octo(lay, "banner_yellow", x, y, z + 0.92, z + 1.05, 0.14, 0.11, P=P, sides=10)


def lamp_standard(lay, x, y, z, P, look="sign_blue"):
    """T-035: a Victorian cast-iron lamp standard with three arms and lanterns on an island in a square (Parliament
    Square): a stepped base, fluted column, collar, three arms with lanterns, finial (as landmark_models.lamp_standard,
    without its own island block: the layout's kerbed island is the base). SEEN 2022 car film 38,170-38,190 (a dark blue
    column, three lanterns); sizes ESTIMATED: 5.2 m to the finial."""
    import street_furniture as sf
    from landmark_models import _abox
    kind = sf.KIND
    sf._octo(lay, look, x, y, z - 0.1, z + 0.5, 0.42, 0.36, P=P, sides=8)        # base, stepped
    sf._octo(lay, look, x, y, z + 0.5, z + 1.1, 0.26, 0.2, P=P, sides=8)
    sf._octo(lay, look, x, y, z + 1.1, z + 4.4, 0.14, 0.11, P=P, sides=8, top=False)   # column
    sf._octo(lay, look, x, y, z + 4.4, z + 4.6, 0.22, 0.22, P=P, sides=8)        # collar
    for j in range(3):
        a = math.pi / 2 + j * 2 * math.pi / 3
        u = np.array([math.cos(a), math.sin(a)])
        q = np.array([x, y]) + u * 0.5
        _abox(lay, kind, look, q[0], q[1], z + 4.5, P, 1.0, 0.07, 0.07, a)          # arm
        q2 = np.array([x, y]) + u * 0.98
        sf._octo(lay, "sign_cream", q2[0], q2[1], z + 4.05, z + 4.5, 0.15, 0.19, P=P, sides=6)   # lantern glass
        sf._octo(lay, look, q2[0], q2[1], z + 4.5, z + 4.68, 0.22, 0.04, P=P, sides=6)          # lantern cap
    sf._octo(lay, look, x, y, z + 4.6, z + 5.2, 0.07, 0.03, P=P, sides=6)        # finial


def signal_pole(lay, x, y, z, heads, P):
    """A UK signal pole (as street_furniture.traffic_signals: grey pole, black housings, white-bordered backboards,
    three aspects with visors), with one head per (facing unit 2-vector, lit aspect). Sizes ESTIMATED (200 mm aspects)."""
    import street_furniture as sf
    from landmark_models import rect
    kind = sf.KIND
    sf._octo(lay, "steel_grey", x, y, z - 0.2, z + 3.15, 0.057, P=P, sides=8)
    sf._octo(lay, "trim_black", x, y, z + 3.15, z + 3.22, 0.065, P=P, sides=8)
    c = np.array([x, y])
    zh = z + 2.15
    for o, lit in heads:
        o = np.asarray(o, float)
        n = np.array([-o[1], o[0]])
        hd = math.atan2(o[1], o[0])
        q = c + o * 0.20
        sf._abox(lay, kind, "steel_grey", (c + o * 0.06)[0], (c + o * 0.06)[1], zh + 0.40, P, 0.10, 0.05, 0.12, hd)
        sf._abox(lay, kind, "trim_black", q[0], q[1], zh, P, 0.22, 0.32, 0.96, hd)
        face = q + o * 0.11
        bb = q - o * 0.115
        rect(lay, "trim_black", c, bb - n * 0.30, bb + n * 0.30, zh - 0.12, zh + 1.08, o, P, 0.0, kind)
        rect(lay, "trim_black", c, bb + n * 0.30, bb - n * 0.30, zh - 0.12, zh + 1.08, -o, P, 0.0, kind)
        for a, b, z0, z1 in ((-0.30, -0.255, zh - 0.12, zh + 1.08), (0.255, 0.30, zh - 0.12, zh + 1.08),
                             (-0.30, 0.30, zh - 0.12, zh - 0.075), (-0.30, 0.30, zh + 1.035, zh + 1.08)):
            rect(lay, "frame_white", c, bb + n * a, bb + n * b, z0, z1, o, P, 0.004, kind)
        for k, (col, on) in enumerate((("green", "lamp_green"), ("amber", "lamp_amber"), ("red", "lamp_red"))):
            zc = zh + 0.18 + k * 0.30
            sf._disc(lay, on if str(lit).lower() == col else f"lens_{col}_off", face + o * 0.004, o, n, zc, 0.10, P)
            sf._visor(lay, face, o, n, zc, 0.115, 0.20, P)


class Layouts:
    """Every enabled layout that lies on this section."""

    def __init__(self, junctions, cfg):
        self.js = junctions
        self.cfg = cfg

    def edge_pull(self, pe, pn, le, ln, half):
        """T-061: (rows, 2) the largest Junction.edge_pull of every layout (0 where none has an `edges_behind` area)."""
        out = np.zeros((len(pe), 2))
        for j in self.js:
            out = np.maximum(out, j.edge_pull(pe, pn, le, ln, half))
        return out

    def level(self, e, n, ground):
        g = ground
        for j in self.js:
            g = j.level(e, n, g)
        return g

    def over_shapes(self):
        """The layouts whose level is laid back over a corridor.ground_shapes bank (`over_ground_shapes: true`, T-110,
        the Bungalow), or None when no layout on this section carries the key (build_track then keeps the profile's Z,
        bit for bit, as before T-110)."""
        js = [j for j in self.js if j.spec.get("over_ground_shapes")]
        return Layouts(js, self.cfg) if js else None

    def ground_points(self, step=2.0):
        """(N, 3) points on every pad, for keeping the triangulated terrain under it (build_track.lower_terrain)."""
        out = []
        for j in self.js:
            p = j._sample(j.pad, step)
            if len(p):
                out.append(np.c_[p, j.z(p[:, 0], p[:, 1])])
        return np.concatenate(out) if out else np.zeros((0, 3))

    def stand(self, e, n, z):
        """Heights z with the pads' own surface where (e, n) stands on a junction's tarmac (T-082). The ground model
        under a pad lies level.sink_m (0.25 m, + 0.03) below it, so the terrain never shows through the pad; anything
        that took its foot from the ground model there stood that far into the tarmac (Chris, drive of 0.39.1:
        "Barriers are sunk into ground at ballacraine junction"; MEASURED in 0.39.1: the yellow barriers' feet 0.11 to
        0.40 m below the pad, median 0.29 m)."""
        e, n = np.atleast_1d(np.asarray(e, float)), np.atleast_1d(np.asarray(n, float))
        z = np.array(np.atleast_1d(z), float)
        for j in self.js:
            x0, y0, x1, y1 = j.pad.bounds
            c = np.flatnonzero((e >= x0) & (e <= x1) & (n >= y0) & (n <= y1))
            if not len(c):
                continue
            c = c[shapely.contains_xy(j.pad, e[c], n[c])]     # the pad itself (T-071: not a landmark ring it keeps clear)
            if len(c):
                z[c] = np.maximum(z[c], j.z(e[c], n[c]))
        return z

    def covers(self, e, n, margin=0.0):
        e, n = np.atleast_1d(np.asarray(e, float)), np.atleast_1d(np.asarray(n, float))
        hit = np.zeros(len(e), bool)
        for j in self.js:
            hit |= j.covers(e, n, margin)
        return hit

    def on_pad(self, e, n, margin=0.0):
        """Points on (or within margin of) a layout's own tarmac only, not the landmark rings `covers` also keeps
        clear (T-071)."""
        e, n = np.atleast_1d(np.asarray(e, float)), np.atleast_1d(np.asarray(n, float))
        hit = np.zeros(len(e), bool)
        for j in self.js:
            hit |= (shapely.contains_xy(j.pad, e, n) if margin <= 0
                    else shapely.dwithin(j.pad, shapely.points(e, n), margin))
        return hit

    def owns_line(self, d):
        return any(j.owns_line(d) for j in self.js)

    def owns_point(self, kind, e, n):
        return any(j.owns_point(kind, e, n) for j in self.js)

    def owns_mouth(self, d):
        return any(j.owns_mouth(d) for j in self.js)

    def rule_boundaries(self, d):
        return all(j.rule_boundaries(d) for j in self.js)

    def barrier_keep(self, st, sc_cfg):
        out = np.zeros((len(np.asarray(st)), 2), bool)
        for j in self.js:
            out |= j.barrier_keep(st, sc_cfg)
        return out

    def mini_discs(self, pe, pn, st, entries):
        """markings.py's mini-roundabout discs as (station, offset_m, diameter_m, basis, clip), in markings.py's own
        rows: pe, pn its course points and st their stations. The layouts' own discs (clip: cut at the course's edge,
        the layout paints the rest on its pad), placed from their grid centres; and of `entries`
        (markings.mini_roundabouts, [station_m, offset_m, diameter_m, basis]) those not within the own radius of a
        layout that has discs of its own, so that each disc is drawn once."""
        pe, pn, st = np.asarray(pe, float), np.asarray(pn, float), np.asarray(st, float)
        own = [j for j in self.js if j.mini_discs()]
        out = []
        for j in own:
            for c, d_, why in j.mini_discs():
                k = int(np.argmin((pe - c[0]) ** 2 + (pn - c[1]) ** 2))
                k1 = min(k + 1, len(pe) - 1)
                k0 = k1 - 1
                t = np.array([pe[k1] - pe[k0], pn[k1] - pn[k0]])
                L = max(float(np.linalg.norm(t)), 1e-9)
                t /= L
                v = np.array([c[0] - pe[k], c[1] - pn[k]])
                f = k + float(v @ t) / L
                out.append((float(np.interp(f, np.arange(len(st)), st)), float(v @ np.array([-t[1], t[0]])), d_, why, True))
        for e_ in entries or []:
            k = int(np.argmin(np.abs(st - float(e_[0]))))
            if all(math.hypot(pe[k] - j.c[0], pn[k] - j.c[1]) > j.own_r for j in own):
                out.append((float(e_[0]), float(e_[1]), float(e_[2]), e_[3] if len(e_) > 3 else "config", False))
        return out

    def contact_rows(self, sc, own_mouth_only=False):
        """own_mouth_only (T-036): only the layouts with `mouth_rows: layout`."""
        out = np.zeros((len(sc.pe), 2), bool)
        for j in self.js:
            if own_mouth_only and str(j.spec.get("mouth_rows", "map")) != "layout":
                continue
            out |= j.contact_rows(sc.pe, sc.pn, sc.le, sc.ln, sc.half)
        return out

    def build(self, sc, lay, surface, P):
        mc = {"collide": True, **(getattr(sc, "markings_cfg", None) or {})}
        kind = "RoadPaint" if mc.get("collide", True) else "Markings"
        stats = {}
        furn = bool(self.cfg.get("furniture", True))       # T-036: false = no layout street furniture (lamps, bins)
        runs = bool(self.cfg.get("bollard_runs", True))     # T-035: false = no chained bollard rows
        clear = bool(self.cfg.get("kerbs_clear_of_course", True))   # T-080: false = footways may run into the course
        for j in self.js:
            j.kerbs_clear_of_course = clear
            stats[j.name] = j.build(sc, lay, surface, P, kind, furniture=furn, bollard_runs=runs)
        out = getattr(sc, "out_dir", None)
        if out is not None:
            write_plan(self.js, Path(out))
        return stats


def write_plan(js, out: Path):
    """build/<section>/junction_layouts.csv (the plan table) and junction_<name>.png (the plan drawing)."""
    import csv
    rows = [r for j in js for r in j.plan_rows()]
    if rows:
        keys = []
        for r in rows:
            keys += [k for k in r if k not in keys]
        with (out / "junction_layouts.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)
    for j in js:                        # T-037: the heights along an arm that rejoins the course, for checking
        for a in j.arms.values():
            if not a.spec.get("rejoins"):
                continue
            with (out / f"junction_{j.name.lower().replace(' ', '_')}_{a.id}_profile.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["s_m", "easting", "northing", "z_m", "on_pad", "heights_from"])
                for k in range(len(a.s)):
                    w.writerow([f"{a.s[k]:.1f}", f"{a.pts[k, 0]:.2f}", f"{a.pts[k, 1]:.2f}", f"{a.z[k]:.3f}",
                                int(a.k0 <= k <= a.k1), getattr(a, "heights_from", "")])
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    for j in js:
        fig, ax = plt.subplots(figsize=(9, 9))
        c = j.c

        def draw(g, **kw):
            for p in (g.geoms if hasattr(g, "geoms") else [g]):
                if p.geom_type == "Polygon":
                    x, y = p.exterior.xy
                    ax.fill(np.asarray(x) - c[0], np.asarray(y) - c[1], **kw)
        draw(j.course_poly, color="#555555", alpha=0.9)
        draw(j.pad, color="#9a9a9a", alpha=0.9)
        for a, b, r, f in j.fillets:
            draw(f, color="#e0a040", alpha=0.6)
            if not f.is_empty:
                p = f.representative_point()
                ax.annotate(f"r {r:g} m", (p.x - c[0], p.y - c[1]), fontsize=8)
        for a in j.arms.values():
            ax.plot(a.pts[:, 0] - c[0], a.pts[:, 1] - c[1], "w--", lw=0.8)
            k = min(len(a.pts) - 1, a.k0 + 45)
            ax.annotate(f"{a.id}: {a.w:g} m, level {a.z0:.2f} -> {a.z[min(len(a.z) - 1, a.k0 + 60)]:.2f} at 60 m",
                        (a.pts[k, 0] - c[0], a.pts[k, 1] - c[1]), fontsize=8, color="navy")
        for sg in j.spec.get("signals") or []:
            p = j._signal_pos(sg)
            if p is not None:
                ax.plot(p[0] - c[0], p[1] - c[1], "o", color="red", ms=5)
        lim = max(90.0, float(getattr(j, "reach", 90.0)))     # T-037: a long arm beside the course
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_aspect("equal")
        for i_ in j.islands:
            if i_["poly"] is not None:
                col = "#ffffff" if i_["kind"] == "mini" else ("#60a060" if i_["stands"] else "#d0d0ff")
                draw(i_["poly"], color=col, alpha=0.9, ec="k", lw=0.5)
        for w in j.spec.get("walls") or []:
            d = to_grid(w["line"])
            ax.plot(d[:, 0] - c[0], d[:, 1] - c[1], "-", color="#6b5a45", lw=2.5)
        for f in j.spec.get("fences") or []:                  # T-066
            a = j.arms.get(f.get("arm"))
            if a is None:
                continue
            k = (a.s >= float(f.get("s0_m", 0.0))) & (a.s <= float(f.get("s1_m", a.s[-1])))
            sgf = 1.0 if str(f.get("side", "L")) == "L" else -1.0
            d = a.pts[k] + a.nl[k] * sgf * (a.w / 2 + float(f.get("out_m", 3.0)))
            ax.plot(d[:, 0] - c[0], d[:, 1] - c[1], ":", color="#8b5a2b", lw=1.5)
        ax.set_title(f"{j.name}: plan (north up, metres from the junction centre). Map (c) OpenStreetMap contributors, ODbL",
                     fontsize=9)
        ax.grid(alpha=0.3)
        fig.savefig(out / f"junction_{j.name.lower().replace(' ', '_')}.png", dpi=110)
        plt.close(fig)


def for_build(cfg, root, pe, pn, le, ln, half, zl, zr, s_map, ground_fn, line_heights=None):
    """The layouts on this section, or None when scenery.junction_layouts is off or none lies on it.
    zl, zr: the course's left and right edge heights per row; ground_fn(e, n): the ground model beside the course;
    line_heights(e, n): the heights of the road a reroute left (build_track.map_line_heights; T-037), or None."""
    c = (cfg.get("scenery") or {}).get("junction_layouts") or {}
    if not c.get("enabled", False):
        return None
    path = Path(root) / c.get("file", "data/junction_layouts.yaml")
    if not path.exists():
        return None
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    course = Course(pe, pn, le, ln, half, zl, zr)
    course.s_map = np.asarray(s_map, float) if s_map is not None else None
    js = []
    only = set(c.get("only") or [])
    for spec in data.get("junctions") or []:
        if not spec.get("enabled", True) or (only and spec["name"] not in only):
            continue
        sw = spec.get("switch")                              # T-035: a scenery switch of its own (false = not drawn)
        if sw and not bool((cfg.get("scenery") or {}).get(sw, True)):
            continue
        cxy = to_grid(spec["centre"])[0]
        d, i = course.tree.query(cxy)
        if d > 30.0 or i < 50 or i > len(pe) - 50:           # not on this section, or too near its ends
            continue
        js.append(Junction(switched(spec, cfg.get("scenery") or {}), course, ground_fn, line_heights))
    return Layouts(js, c) if js else None


SWITCHED_LISTS = ("islands", "fences", "furniture", "marks")   # marks: T-071


WHEN_ON_LISTS = ("arms", "islands", "areas")   # T-071 fourth part: entries that may carry `when_on` (areas: T-061)


def when_on(e, sc_cfg):
    """T-071 fourth part: `when_on: [{switch: <scenery key>, set: {key: value, ...}}]` on a layout, an arm or an island:
    while that switch is on (default on), the keys in `set` replace the entry's own; off, the entry is as written (so
    a switch's false restores the build before it). Returns a new dict when anything applies, else the entry itself."""
    if not isinstance(e, dict) or not e.get("when_on"):
        return e
    apply = [w for w in e.get("when_on") or [] if bool(sc_cfg.get(w["switch"], True))]
    if not apply:
        return e
    out = dict(e)
    for w in apply:
        out.update(w.get("set") or {})
    return out


def switched(spec, sc_cfg):
    """T-066: the layout without the `islands`, `fences` and `furniture` entries whose own `switch` (a scenery key) is
    false. Entries with no switch always stand. The spec itself is not changed. T-071 fourth part: `when_on` on the
    layout, its arms and islands applied first (see when_on)."""
    spec = when_on(spec, sc_cfg)
    lists = {k: [when_on(e, sc_cfg) for e in spec.get(k) or []] for k in WHEN_ON_LISTS if k in spec}
    if any(a is not b for k, v in lists.items() for a, b in zip(v, spec.get(k) or [])):
        spec = {**spec, **lists}

    def on(e):
        sw = e.get("switch") if isinstance(e, dict) else None
        return not sw or bool(sc_cfg.get(sw, True))
    if all(on(e) for k in SWITCHED_LISTS for e in spec.get(k) or []):
        return spec
    return {**spec, **{k: [e for e in spec.get(k) or [] if on(e)] for k in SWITCHED_LISTS if k in spec}}
