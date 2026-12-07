"""Automatic scenery from open map data (OpenStreetMap via Overture Maps; land cover from ESA WorldCover).

Called by build_track.py when the course config has a `scenery:` block. Adds:
  ground types   verge and terrain faces get a material from land use / land cover / water / car parks
  pavements      raised 0.12 m behind a kerb, where the road is built up (mapped sidewalks or buildings close by)
  buildings      footprints extruded to a height from the data (or a default by building type); gabled
                 roofs on small rectangular houses
  side roads     junction mouths and the first stretch of every road that meets the course
  barriers       walls, hedges, fences where mapped
  trees          single trees, tree rows, and woods scattered near the road
  furniture      bus stops, signals, lamps, poles, post boxes; zebra crossings painted on the road
  markings       centre line dashes

Everything is written to build/<section>/scenery.obj (a separate layer from the drivable track.obj), with
scn_scenery.txt (SCN instances) and placements.csv (every point object by station and offset).
Data source attribution: (c) OpenStreetMap contributors (ODbL), Overture Maps Foundation; ESA WorldCover (CC BY 4.0).
"""
from __future__ import annotations
import csv, math
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
import shapely
import shapely.ops
from pyproj import Transformer
from scipy.spatial import cKDTree
from shapely import wkb
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import unary_union

TO_GRID = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)

COLOURS = {  # preview colours; real materials and TDF surface types are set in ModDev
    "field": [0.36, 0.52, 0.24], "lawn": [0.30, 0.55, 0.25], "woodland": [0.20, 0.30, 0.15],
    "scrub": [0.38, 0.42, 0.22], "hardstanding": [0.55, 0.55, 0.53], "carpark": [0.33, 0.33, 0.35],
    "sand": [0.80, 0.74, 0.55], "rock": [0.50, 0.48, 0.45], "water": [0.20, 0.35, 0.50],
    "pavement": [0.62, 0.62, 0.60], "kerb": [0.75, 0.75, 0.72], "road_side": [0.30, 0.30, 0.32],
    "wall_house": [0.86, 0.82, 0.74], "wall_industrial": [0.62, 0.64, 0.66], "wall_brick": [0.62, 0.38, 0.30],
    "roof_slate": [0.28, 0.30, 0.34], "roof_flat": [0.42, 0.42, 0.42], "stone_wall": [0.58, 0.55, 0.50],
    "bank": [0.30, 0.42, 0.20], "straw": [0.85, 0.74, 0.40], "air_fence": [0.80, 0.12, 0.10],
    "barrier_red_white": [0.90, 0.35, 0.30], "banner": [0.95, 0.80, 0.10], "fence_mesh": [0.60, 0.62, 0.64], "marshal_hut": [0.25, 0.40, 0.30], "hedge": [0.18, 0.33, 0.14], "fence": [0.45, 0.36, 0.26], "tree_trunk": [0.32, 0.24, 0.16],
    "tree_crown": [0.17, 0.32, 0.13], "metal": [0.55, 0.57, 0.60], "sign": [0.15, 0.30, 0.60],
    "signal": [0.12, 0.12, 0.12], "post_red": [0.75, 0.10, 0.08], "paint_white": [0.92, 0.92, 0.88],
    "scoreboard": [0.10, 0.25, 0.14], "awning": [0.93, 0.93, 0.95],
}

# ground material from map classes; later layers override earlier ones
LANDCOVER = {"forest": "woodland", "crop": "field", "grass": "field", "shrub": "scrub", "urban": "lawn",
             "barren": "field", "wetland": "field", "moss": "field"}
LANDUSE = {
    **{c: "field" for c in ("meadow", "farmland", "grassland", "animal_keeping", "recreation_ground",
                            "allotments", "orchard", "vineyard", "plant_nursery")},
    **{c: "lawn" for c in ("grass", "garden", "park", "golf_course", "fairway", "tee", "green", "cemetery",
                           "playground", "flowerbed", "residential", "school", "pitch", "village_green")},
    **{c: "hardstanding" for c in ("industrial", "commercial", "retail", "brownfield", "construction", "farmyard",
                                   "railway", "pedestrian", "clinic", "marina", "quarry", "garages", "depot",
                                   "track", "landfill")},
    "bunker": "sand", "beach": "sand",
}
LAND = {"wood": "woodland", "forest": "woodland", "scrub": "scrub", "heath": "scrub", "grassland": "field",
        "bare_rock": "rock", "beach": "sand", "sand": "sand", "wetland": "field"}
SIDE_ROAD_WIDTH = {"motorway": 7.3, "trunk": 7.3, "primary": 7.0, "secondary": 6.5, "tertiary": 6.0,
                   "unclassified": 5.0, "residential": 5.5, "living_street": 5.0, "service": 3.5}
# roadside log (data/roadside_reference.csv, from the onboard footage): feature -> material, height, width
ROADSIDE = {"stone_wall": ("stone_wall", 1.2, 0.5), "rendered_wall": ("wall_house", 1.5, 0.3),
            "bridge_parapet": ("stone_wall", 1.0, 0.5), "hedge": ("hedge", 1.8, 0.9), "hedge_bank": ("hedge", 1.5, 1.5),
            "earth_bank": ("bank", 1.2, 2.0), "rock_cutting": ("rock", 3.0, 1.5), "fence_wire": ("fence", 1.1, 0.06)}
# race-day items from the same log: feature -> material, height, width, distance beyond the road edge
RACE_DAY = {"straw_bales": ("straw", 0.9, 0.5, 0.6), "air_fence": ("air_fence", 1.2, 0.8, 0.7),
            "temp_barrier": ("barrier_red_white", 1.0, 0.4, 0.6), "banner": ("banner", 1.0, 0.05, 0.9),
            "spectator_fence": ("fence_mesh", 1.8, 0.05, 2.5), "marshal_post": ("marshal_hut", 2.2, 2.0, 2.5)}
SINGLE_LENGTH_M = {"marshal_post": 2.5}     # length of a one-off item; others default to 12 m
WALL_LIKE = {"wall": ("stone_wall", 1.2, 0.35), "retaining_wall": ("stone_wall", 1.0, 0.4),
             "hedge": ("hedge", 1.7, 0.9), "fence": ("fence", 1.2, 0.06), "guard_rail": ("metal", 0.75, 0.08),
             "city_wall": ("stone_wall", 2.5, 0.6)}


def load(path: Path, area, kind_filter=None):
    """Features from an Overture parquet whose geometry meets `area` (BNG metres)."""
    if not path.exists():
        return []
    x0, y0, x1, y1 = area.bounds
    lon0, lat0 = TO_GRID.transform(x0, y0, direction="INVERSE")
    lon1, lat1 = TO_GRID.transform(x1, y1, direction="INVERSE")
    t = pq.read_table(path)
    bb = t.column("bbox").to_pylist()
    keep = [i for i, b in enumerate(bb) if b["xmin"] < lon1 and b["xmax"] > lon0 and b["ymin"] < lat1 and b["ymax"] > lat0]
    out = []
    for r in t.take(keep).to_pylist():
        if kind_filter and not kind_filter(r):
            continue
        g = shapely.transform(wkb.loads(r["geometry"]), lambda c: np.c_[TO_GRID.transform(c[:, 0], c[:, 1])])
        if g.is_valid and g.intersects(area):
            out.append((r, g))
        elif not g.is_valid:
            g = g.buffer(0)
            if g.intersects(area):
                out.append((r, g))
    return out


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


class Surface:
    """Ground height anywhere in the build: the corridor grid (by station and offset), else the far terrain."""

    def __init__(self, pe, pn, te, tn, off2, Z, grid):
        self.pe, self.pn, self.te, self.tn = pe, pn, te, tn
        self.off2, self.Z = off2, Z
        self.tree = cKDTree(np.c_[pe, pn])
        self.grid = grid

    def terrain(self, e, n):
        """Height of the terrain mesh: fine cells near the road, coarse cells beyond, each cell split
        on the diagonal from (i, j) to (i+1, j+1) as written by build_track."""
        gr = self.grid
        xf, yf, G, f, fine, g = gr["xf"], gr["yf"], gr["G"], gr["f"], gr["fine"], gr["g"]
        I = np.clip(((e - xf[0]) // g).astype(int), 0, fine.shape[0] - 1)
        J = np.clip(((n - yf[0]) // g).astype(int), 0, fine.shape[1] - 1)
        isfine = fine[I, J]
        size = np.where(isfine, g / f, g)
        step = np.where(isfine, 1, f)
        fx = np.clip((e - xf[0]) / size, 0, None)
        fy = np.clip((n - yf[0]) / size, 0, None)
        i, j = fx.astype(int), fy.astype(int)
        u, v = fx - i, fy - j
        i, j = i * step, j * step
        i = np.clip(i, 0, len(xf) - 1 - step)
        j = np.clip(j, 0, len(yf) - 1 - step)
        g00, g10, g01, g11 = G[i, j], G[i + step, j], G[i, j + step], G[i + step, j + step]
        return np.where(u >= v, g00 + u * (g10 - g00) + v * (g11 - g10), g00 + v * (g01 - g00) + u * (g11 - g01))

    def station_offset(self, e, n):
        _, i = self.tree.query(np.c_[e, n])
        de, dn = e - self.pe[i], n - self.pn[i]
        return i, de * -self.tn[i] + dn * self.te[i], de * self.te[i] + dn * self.tn[i]

    def __call__(self, e, n):
        e, n = np.atleast_1d(np.asarray(e, float)), np.atleast_1d(np.asarray(n, float))
        i, o, along = self.station_offset(e, n)
        rows = self.off2[i]
        inside = (o >= rows[:, 0]) & (o <= rows[:, -1]) & (np.abs(along) < 1.5)
        z = self.terrain(e, n)
        if inside.any():
            r, oi, ii = rows[inside], o[inside], i[inside]
            j = np.clip((r < oi[:, None]).sum(axis=1), 1, r.shape[1] - 1)
            a, b = r[np.arange(len(j)), j - 1], r[np.arange(len(j)), j]
            t = np.clip((oi - a) / np.maximum(b - a, 1e-6), 0, 1)
            z[inside] = self.Z[ii, j - 1] * (1 - t) + self.Z[ii, j] * t
        return z


class Mesh:
    """Collects faces for one material in one chunk; orients every face to a wanted normal."""

    def __init__(self):
        self.v: list = []
        self.f: list = []

    def face(self, pts, normal=None):
        pts = [np.asarray(p, float) for p in pts]
        if np.linalg.norm(np.cross(pts[1] - pts[0], pts[2] - pts[0])) < 1e-6 and \
                (len(pts) == 3 or np.linalg.norm(np.cross(pts[2] - pts[0], pts[3] - pts[0])) < 1e-6):
            return                                      # no area: nothing to draw
        if normal is not None:
            nrm = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            if len(pts) == 4:
                nrm = nrm + np.cross(pts[2] - pts[0], pts[3] - pts[0])
            if np.dot(nrm, normal) < 0:
                pts = pts[::-1]
        k = len(self.v)
        self.v.extend(pts)
        self.f.append(list(range(k, k + len(pts))))


class Layer:
    """name -> {material -> Mesh}, chunked by station so the game can cull."""

    def __init__(self, chunk_of):
        self.chunk_of = chunk_of
        self.parts: dict[tuple[str, str], Mesh] = {}

    def mesh(self, kind, material, e, n):
        key = (f"{kind}_{self.chunk_of(e, n):03d}", material)
        return self.parts.setdefault(key, Mesh())


class Scenery:
    def __init__(self, cfg, root: Path, pe, pn, te, tn, half, st, pit_rows=None, rng_seed=1):
        self.c = {**DEFAULTS, **(cfg.get("scenery") or {})}
        self.root = root
        self.pe, self.pn, self.te, self.tn, self.half, self.st = pe, pn, te, tn, half, st
        self.le, self.ln = -tn, te
        self.line = LineString(np.c_[pe, pn])
        self.rng = np.random.default_rng(rng_seed)
        self.pit_rows = pit_rows if pit_rows is not None else np.zeros(len(st), bool)
        reach = self.c["reach_m"]
        self.area = self.line.buffer(reach + 50)
        raw = root / "data/raw"
        self.buildings = load(raw / "iom_building.parquet", self.line.buffer(self.c["building_reach_m"]),
                              lambda r: not r.get("is_underground"))
        self.landuse = load(raw / "iom_land_use.parquet", self.area)
        self.landcover = load(raw / "iom_land_cover.parquet", self.area)
        self.land = load(raw / "iom_land.parquet", self.area)
        self.water = load(raw / "iom_water.parquet", self.area)
        self.infra = load(raw / "iom_infrastructure.parquet", self.area)
        self.segments = load(raw / "iom_segments.parquet", self.line.buffer(self.c["side_road_m"] + 10),
                             lambda r: r["subtype"] == "road")
        self._ground_layers()
        self.stats = {}

    # ------------------------------------------------------------------ ground materials
    def _ground_layers(self):
        layers: list[tuple[str, object]] = []

        def add(mat, g):
            if mat and g.geom_type in ("Polygon", "MultiPolygon"):
                layers.append((mat, g))
        for r, g in self.landcover:
            add(LANDCOVER.get(r["subtype"]), g)
        for r, g in self.landuse:
            add(LANDUSE.get(r["class"]) or LANDUSE.get(r["subtype"]), g)
        for r, g in self.land:
            add(LAND.get(r["class"]) or LAND.get(r["subtype"]), g)
        for r, g in self.infra:
            if r["class"] in ("parking", "parking_space"):
                add("carpark", g)
            elif r["subtype"] == "pedestrian" or r["class"] in ("platform",):
                add("hardstanding", g)
        for r, g in self.water:
            # "ocean" / "physical sea" polygons are named sea areas that can overlap land: skip them
            if not r.get("is_intermittent") and r["subtype"] not in ("human_made", "ocean", "physical"):
                add("water", g)
        # union per material, in priority order (later wins)
        order, merged = [], {}
        for m, g in layers:
            if m not in merged:
                order.append(m)
                merged[m] = []
            merged[m].append(g)
        self.ground = []
        for m in order:
            u = unary_union(merged[m]).intersection(self.area)
            shapely.prepare(u)
            self.ground.append((m, u))

    # ------------------------------------------------------------------ Grandstand, pits and paddock
    def _at(self, station, off_left):
        """Point `off_left` metres left (+) or right (-) of the centre line at a station (wraps round a lap)."""
        step = float(np.median(np.diff(self.st)))
        i = int(round((station - self.st[0]) / step)) % (len(self.st) - 1)
        return np.array([self.pe[i] + self.le[i] * off_left, self.pn[i] + self.ln[i] * off_left]), i

    def add_grandstand(self, g: dict, pit_width: float):
        """The start area from config/track.yaml `grandstand`: the paddock as hard ground behind the
        Grandstand (called before the ground is classified); build() then adds the pit wall, the
        scoreboard and the paddock awnings."""
        self.gs, self.pit_width = g or {}, pit_width
        self.paddock = None
        pd = self.gs.get("paddock")
        if not pd:
            return
        side = 1.0 if getattr(self, "pit_side", 0) == 0 else -1.0
        stations = np.arange(pd["from_m"], pd["to_m"] + 1, 5.0)
        near = [self._at(s_, side * pd["near_m"])[0] for s_ in stations]
        far = [self._at(s_, side * pd["far_m"])[0] for s_ in stations]
        parts = [Polygon(near + far[::-1]).buffer(0)]
        start, _ = self._at(0.0, 0.0)
        for r, geom in self.landuse:                   # mapped playing fields beside the Grandstand
            if r["class"] != "pitch" or geom.geom_type != "Polygon" or geom.area < pd.get("min_field_m2", 5000):
                continue
            c = geom.centroid
            off = (c.x - start[0]) * self.le[0] + (c.y - start[1]) * self.ln[0]
            if np.hypot(c.x - start[0], c.y - start[1]) < pd.get("fields_within_m", 520) and off * side > 0:
                parts.append(geom)
        self.stats["paddock_fields_from_map"] = len(parts) - 1
        area = unary_union(parts)
        for r, geom in self.buildings:
            if geom.intersects(area):
                area = area.difference(geom.buffer(2.0))
        self.paddock = area
        self.stats["paddock_m2"] = int(area.area)
        shapely.prepare(area)
        self.ground.append((pd.get("material", "hardstanding"), area))

    def _grandstand(self, lay, surface, P):
        gs = getattr(self, "gs", {})
        left = getattr(self, "pit_side", 0) == 0
        side = 1.0 if left else -1.0

        def run(a, b, off):
            return np.array([self._at(s_, off)[0] for s_ in np.arange(a, b + 0.1, 2.0)])
        w = gs.get("pit_wall")
        if w:                                           # between the road and the pit lane
            _, i = self._at(w["from_m"], 0.0)
            d = run(w["from_m"], w["to_m"], side * (self.half[i] + w["gap_m"]))
            self._wall(lay, d, w.get("height_m", 1.0), 0.3, "stone_wall", surface, P, kind="Walls")
        sb = gs.get("scoreboard")
        if sb:                                          # opposite the Grandstand
            _, i = self._at(sb["from_m"], 0.0)
            d = run(sb["from_m"], sb["to_m"], -side * (self.half[i] + sb["beyond_edge_m"]))
            self._wall(lay, d, sb.get("height_m", 7.0), 1.2, "scoreboard", surface, P, kind="Buildings")
        pd = gs.get("paddock") or {}
        n_tents = 0
        if self.paddock is not None and pd.get("awnings", True) and self.c["race_day"]:
            _, i0 = self._at(0.0, 0.0)
            t = np.array([self.te[i0], self.tn[i0]])
            nrm = np.array([self.le[i0], self.ln[i0]])
            c0 = np.array([self.paddock.centroid.x, self.paddock.centroid.y])
            row_m, pitch, tl, tw, th = pd.get("row_m", 22.0), pd.get("pitch_m", 10.0), 12.0, 6.0, 3.2
            inner = self.paddock.buffer(-8.0)
            for a in np.arange(-400, 400, pitch):
                for b in np.arange(-400, 400, row_m):
                    c = c0 + t * a + nrm * b
                    if not shapely.contains_xy(inner, c[0], c[1]):
                        continue
                    d = np.array([c - nrm * tl / 2, c + nrm * tl / 2])    # long side at right angles to the road
                    self._wall(lay, d, th, tw, "awning", surface, P, kind="RaceDay")
                    n_tents += 1
        self.stats["paddock_awnings"] = n_tents

    def in_pit_strip(self, surface, d):
        """True for points on the pit strip (plus half a metre), where nothing mapped may stand."""
        i, o, _ = surface.station_offset(d[:, 0], d[:, 1])
        on_side = (o > 0) == (getattr(self, "pit_side", 0) == 0)
        return self.pit_rows[i] & on_side & (np.abs(o) - self.half[i] < getattr(self, "pit_width", 0.0) + 0.5)

    def classify(self, e, n, default):
        out = np.full(len(e), default, dtype=object)
        for m, g in self.ground:
            out[shapely.contains_xy(g, e, n)] = m
        return out

    # ------------------------------------------------------------------ pavements
    def pavements(self):
        """Per station and side (left, right): True where a pavement is likely. Mapped sidewalks or
        buildings within `pavement_building_m` of the road edge, over a 60 m window."""
        nst = len(self.st)
        score = np.zeros((nst, 2))
        tree = cKDTree(np.c_[self.pe, self.pn])

        def mark(points, weight):
            if not len(points):
                return
            p = np.asarray(points)
            _, i = tree.query(p)
            o = (p[:, 0] - self.pe[i]) * self.le[i] + (p[:, 1] - self.pn[i]) * self.ln[i]
            near = np.abs(o) < self.half[i] + self.c["pavement_building_m"]
            np.add.at(score, (i[near], (o[near] < 0).astype(int)), weight)
        # one hit per building, at its point nearest the road
        pts = [np.asarray(shapely.ops.nearest_points(g, self.line)[0].coords)[0][:2] for r, g in self.buildings]
        mark(pts, 1.0)
        sw = []
        for r, g in self.segments:
            if r["class"] == "footway" and r.get("subclass") == "sidewalk":
                for ln_ in (g.geoms if g.geom_type == "MultiLineString" else [g]):
                    d = shapely.segmentize(ln_, 2.0)
                    sw.extend(np.asarray(d.coords)[:, :2])
        mark(sw, 0.25)                 # sampled every 2 m: 3 hits per 24 m of mapped pavement
        from scipy.ndimage import uniform_filter1d
        step = float(np.median(np.diff(self.st)))
        win = max(3, int(self.c["pavement_window_m"] / step))
        dens = uniform_filter1d(score, win, axis=0, mode="nearest") * win   # hits per window
        dens = np.maximum(dens, dens[:, ::-1] * 0.7)   # a built-up side usually means both sides
        pav = dens >= self.c["pavement_min_hits"]
        # tidy: fill short gaps, drop short runs, never on the pit strip
        from scipy.ndimage import binary_closing, binary_opening
        gap = max(1, int(30 / step))
        for k in range(2):
            pav[:, k] = binary_closing(pav[:, k], np.ones(gap)) & binary_opening(pav[:, k], np.ones(gap))
        pav[self.pit_rows, getattr(self, "pit_side", 0)] = False   # 0 = left, 1 = right
        self.pav = pav
        self.stats["pavement_km"] = round(float(pav.sum() * step / 1000), 2)
        return pav

    def kerb_raise(self, off2, h2, side):
        """Height to add to each corridor vertex for kerbs and pavements."""
        beyond = np.abs(off2) - h2
        lr = (off2 < 0).astype(int)                       # 0 left, 1 right
        has = np.where(lr == 0, self.pav[:, :1], self.pav[:, 1:])
        width = self.c["pavement_width_m"]
        on = has & (beyond >= self.c["kerb_m"] - 1e-6) & (beyond <= width + 1e-6)
        return np.where(on, self.c["kerb_height_m"], 0.0)

    def face_material(self, beyond_a, beyond_b, side_left, rows, default_mat, e, n):
        """Material for corridor faces between offsets beyond_a..beyond_b (distances past the road edge)."""
        mats = self.classify(e, n, default_mat)
        has = self.pav[rows, 0 if side_left else 1]
        lo, hi = np.minimum(beyond_a, beyond_b), np.maximum(beyond_a, beyond_b)
        kerb = self.c["kerb_m"]
        mats = np.where(has & (hi <= kerb + 1e-6), "kerb", mats)
        mats = np.where(has & (lo >= kerb - 1e-6) & (hi <= self.c["pavement_width_m"] + 1e-6), "pavement", mats)
        return mats

    # ------------------------------------------------------------------ objects
    def build(self, surface: Surface, chunk_of, origin, out: Path):
        e0, n0, z0 = origin
        lay = Layer(chunk_of)
        P = lambda e, n, z: np.array([e - e0, n - n0, z - z0])  # noqa: E731
        up = np.array([0, 0, 1.0])
        road_core = self.line.buffer(float(self.half.max()) + 0.5)
        clear = self.c["clearance_m"]

        def edge_dist(e, n):
            _, o, _ = surface.station_offset(np.atleast_1d(e), np.atleast_1d(n))
            i = surface.tree.query(np.c_[np.atleast_1d(e), np.atleast_1d(n)])[1]
            return np.abs(o) - self.half[i]

        # ---- buildings
        nb = dropped = 0
        for r, g in self.buildings:
            polys = [g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))
            for poly in polys:
                if poly.area < 4:
                    continue
                ext = np.asarray(shapely.orient_polygons(poly).exterior.coords)[:-1, :2]
                if edge_dist(ext[:, 0], ext[:, 1]).min() < clear:
                    dropped += 1
                    continue
                self._building(lay, r, poly, surface, P)
                nb += 1
        self.stats["buildings"] = nb
        self.stats["buildings_dropped_too_close_to_road"] = dropped

        # Which side of which station already has something beside the road (column 0 = left, 1 = right),
        # and where a side road joins, so nothing is drawn across its mouth.
        self.lined = np.zeros((len(self.st), 2), bool)
        self.mouth = np.zeros((len(self.st), 2), bool)

        def mark(mask, pts, lo, hi, spread):
            i, o, _ = surface.station_offset(pts[:, 0], pts[:, 1])
            ed = np.abs(o) - self.half[i]
            sel = (ed > lo) & (ed < hi)
            for k in range(-spread, spread + 1):
                mask[np.clip(i[sel] + k, 0, len(self.st) - 1), np.where(o[sel] > 0, 0, 1)] = True
        on_route = self.line.buffer(2.5)
        for r, g in self.segments:
            for part in (g.geoms if g.geom_type == "MultiLineString" else [g]):
                if part.length < 4 or on_route.intersection(part).length > 0.8 * part.length:
                    continue
                mark(self.mouth, np.asarray(shapely.segmentize(part, 2.0).coords)[:, :2], -0.5, 9.0, 5)

        # ---- barriers (walls, hedges, fences)
        nbar = 0
        for r, g in self.infra:
            spec = WALL_LIKE.get(r["class"])
            if not spec or r["subtype"] != "barrier" or g.geom_type not in ("LineString", "MultiLineString"):
                continue
            mat, h, w = spec
            if r.get("height"):
                h = float(r["height"])
            g = g.difference(self.line.buffer(float(self.half.max()) + clear))
            for part in (g.geoms if hasattr(g, "geoms") else [g]):
                if part.length < 1.0:
                    continue
                d = np.asarray(shapely.segmentize(part, 2.0).coords)[:, :2]
                mark(self.lined, d, 0.0, 8.0, 2)
                keep = (edge_dist(d[:, 0], d[:, 1]) >= clear) & ~self.in_pit_strip(surface, d)
                for run in _runs(keep):
                    if len(run) >= 2:
                        self._wall(lay, d[run], h, w, mat, surface, P)
                        nbar += 1
        self.stats["barrier_pieces"] = nbar

        # ---- trees and roadside hedges from canopy-height data, where it has been fetched
        canopy = self.root / "data/raw/canopy_height.tif"
        if self.c["use_canopy"] and canopy.exists():
            self._canopy(canopy, lay, surface, edge_dist, P)
        self._roadside(lay, surface, P)
        self._grandstand(lay, surface, P)
        map_trees = "trees_from_canopy" not in self.stats      # mapped trees and woods only without canopy data

        # ---- trees
        trees = []
        for r, g in (self.land if map_trees else []):
            if r["class"] == "tree" and g.geom_type == "Point":
                trees.append((g.x, g.y))
            elif r["class"] == "tree_row" and g.geom_type == "LineString":
                for dd in np.arange(0, g.length, 7.0):
                    p = g.interpolate(dd)
                    trees.append((p.x, p.y))
        near = self.line.buffer(self.c["woods_reach_m"])
        sp = self.c["woods_spacing_m"]
        for m, u in self.ground:
            if m != "woodland" or not map_trees:
                continue
            u = u.intersection(near)
            if u.is_empty:
                continue
            x0, y0, x1, y1 = u.bounds
            gx, gy = np.meshgrid(np.arange(x0, x1, sp), np.arange(y0, y1, sp))
            gx = gx.ravel() + self.rng.uniform(-sp / 2.5, sp / 2.5, gx.size)
            gy = gy.ravel() + self.rng.uniform(-sp / 2.5, sp / 2.5, gy.size)
            inside = shapely.contains_xy(u, gx, gy)
            trees.extend(zip(gx[inside], gy[inside]))
        trees = np.array(trees) if trees else np.zeros((0, 2))
        if len(trees):
            trees = trees[edge_dist(trees[:, 0], trees[:, 1]) > self.c["tree_clearance_m"]]
            if len(trees) > self.c["max_trees"]:
                trees = trees[self.rng.choice(len(trees), self.c["max_trees"], replace=False)]
            zt = surface(trees[:, 0], trees[:, 1])
            for (x, y), z in zip(trees, zt):
                self._tree(lay, x, y, z, P)
        self.stats["trees"] = int(len(trees)) + self.stats.get("trees_from_canopy", 0)

        # ---- side roads
        self.stats["side_roads"] = self._side_roads(lay, surface, P)

        # ---- furniture and crossings, placed by station and offset
        placements = []
        for r, g in self.infra:
            if g.geom_type != "Point":
                continue
            kind = r["class"]
            if kind not in FURNITURE and kind != "crossing":
                continue
            i, o, along = surface.station_offset(np.array([g.x]), np.array([g.y]))
            i, o = int(i[0]), float(o[0])
            if abs(float(along[0])) > 2.0:
                continue                                   # beyond either end of the section
            h = float(self.half[i])
            if abs(o) - h > self.c["furniture_reach_m"]:
                continue
            if kind == "crossing":
                tags = dict(r.get("source_tags") or [])
                marked = tags.get("crossing_ref") == "zebra" or tags.get("crossing:markings") in ("yes", "zebra") \
                    or (tags.get("crossing") in ("zebra", "marked", "uncontrolled") and tags.get("crossing:markings") != "no")
                if marked and abs(o) < 0.6 * h:
                    self._zebra(lay, i, surface, P)
                    placements.append((kind, self.st[i], 0.0))
                continue
            side = 1.0 if o >= 0 else -1.0
            has_pav = self.pav[i, 0 if side > 0 else 1]
            min_o = h + (0.5 if has_pav else 1.0)
            o2 = side * max(abs(o), min_o)
            x = self.pe[i] + self.le[i] * o2
            y = self.pn[i] + self.ln[i] * o2
            z = float(surface(x, y)[0])
            FURNITURE[kind](self, lay, x, y, z, i, side, P)
            placements.append((kind, self.st[i], o2))
        self.stats["furniture"] = len(placements)
        with (out / "placements.csv").open("w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["kind", "station_m", "offset_m"])
            for k, s_, o_ in placements:
                wr.writerow([k, f"{s_:.1f}", f"{o_:.2f}"])

        # ---- centre line dashes (UK: 3 m line, 6 m gap in town; 9 m gap is also common)
        self._centre_line(lay, surface, P)

        return lay

    # ------------------------------------------------------------------ builders
    def _building(self, lay, r, poly, surface, P):
        cls = r.get("class") or ""
        area = poly.area
        ext = np.asarray(shapely.orient_polygons(poly).exterior.coords)[:-1, :2]
        zg = surface(ext[:, 0], ext[:, 1])
        base, top_ground = zg.min() - 0.3, zg.max()
        rect = poly.minimum_rotated_rectangle
        rectish = area / max(rect.area, 1e-6) > 0.88 and len(ext) <= 8
        small_cls = cls in ("house", "semidetached_house", "detached", "terrace", "residential", "bungalow",
                            "barn", "farm", "farm_auxiliary", "stable", "church", "chapel", "")
        gable = rectish and small_cls and area < 400 and area >= 25
        nm = r.get("names")
        nm = nm.get("primary") if isinstance(nm, dict) else None
        named = (getattr(self, "gs", {}).get("building_heights") or {}).get(nm)
        if named:
            h = float(named)
        elif r.get("height"):
            h = float(r["height"])
        elif r.get("num_floors"):
            h = float(r["num_floors"]) * 2.9 + (2.5 if gable else 0.6)
        else:
            h = DEFAULT_HEIGHT.get(cls, None)
            if h is None:
                h = 2.6 if area < 30 else (7.5 if area > 350 else 7.5)
        wall_mat = "wall_industrial" if cls in ("industrial", "warehouse", "retail", "commercial", "service") \
            or area > 600 else ("wall_brick" if self.rng.random() < 0.25 else "wall_house")
        cx, cy = poly.centroid.x, poly.centroid.y
        if gable:
            c = np.asarray(rect.exterior.coords)[:4]
            l01, l12 = np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[2] - c[1])
            if l01 < l12:                       # make c0-c1 a long side
                c = np.roll(c, -1, axis=0)
                l01, l12 = l12, l01
            rise = min(math.tan(math.radians(self.c["roof_pitch_deg"])) * l12 / 2, 4.5)
            eave = top_ground + max(h - rise, 2.4)
            ext = c
            mid_a, mid_b = (c[0] + c[3]) / 2, (c[1] + c[2]) / 2   # ridge ends, along the long axis
            roof = lay.mesh("Roofs", "roof_slate", cx, cy)
            ridge = eave + rise
            A, B, C, D = [P(*p, eave) for p in c]
            RA, RB = P(*mid_a, ridge), P(*mid_b, ridge)
            ov = 0.0
            roof.face([A, B, RB, RA], np.array([*((c[0] + c[1]) / 2 - (mid_a + mid_b) / 2), 2.0]))
            roof.face([C, D, RA, RB], np.array([*((c[2] + c[3]) / 2 - (mid_a + mid_b) / 2), 2.0]))
            walls = lay.mesh("Buildings", wall_mat, cx, cy)
            walls.face([D, A, RA], np.array([*(c[0] - c[1]), 0.0]))   # gable ends
            walls.face([B, C, RB], np.array([*(c[1] - c[0]), 0.0]))
            del ov
        else:
            eave = top_ground + h
            roof = lay.mesh("Roofs", "roof_flat", cx, cy)
            flat = Polygon(ext)
            if not flat.is_valid:
                flat = flat.buffer(0)
            tris = shapely.constrained_delaunay_triangles(flat)
            for t in getattr(tris, "geoms", []):
                q = np.asarray(t.exterior.coords)[:3]
                roof.face([P(*q[0], eave), P(*q[1], eave), P(*q[2], eave)], up_vec())
        walls = lay.mesh("Buildings", wall_mat, cx, cy)
        n = len(ext)
        for k in range(n):
            a, b = ext[k], ext[(k + 1) % n]
            if np.linalg.norm(b - a) < 0.05:
                continue
            outward = np.array([*(((a + b) / 2) - np.array([cx, cy])), 0.0])
            walls.face([P(*a, base), P(*b, base), P(*b, eave), P(*a, eave)], outward)

    def _wall(self, lay, d, h, w, mat, surface, P, kind=None):
        z = surface(d[:, 0], d[:, 1])
        t = np.gradient(d, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        nrm = np.c_[-t[:, 1], t[:, 0]] * (w / 2)
        L, R = d + nrm, d - nrm
        m = lay.mesh(kind or ("Walls" if mat != "hedge" else "Hedges"), mat, *d[len(d) // 2])
        for k in range(len(d) - 1):
            zb0, zb1 = z[k] - 0.2, z[k + 1] - 0.2
            zt0, zt1 = z[k] + h, z[k + 1] + h
            nn = np.array([*nrm[k], 0.0])
            m.face([P(*L[k], zb0), P(*L[k + 1], zb1), P(*L[k + 1], zt1), P(*L[k], zt0)], nn)
            m.face([P(*R[k], zb0), P(*R[k + 1], zb1), P(*R[k + 1], zt1), P(*R[k], zt0)], -nn)
            if w > 0.1:
                m.face([P(*L[k], zt0), P(*L[k + 1], zt1), P(*R[k + 1], zt1), P(*R[k], zt0)], up_vec())
        for k, s in ((0, -1), (len(d) - 1, 1)):
            if w > 0.1:
                tt = np.array([*t[k], 0.0]) * s
                m.face([P(*L[k], z[k] - 0.2), P(*R[k], z[k] - 0.2), P(*R[k], z[k] + h), P(*L[k], z[k] + h)], tt)

    def _canopy(self, path, lay, surface, edge_dist, P):
        """Trees where the canopy-height raster has a crown, at that height, and hedges along the road
        where it shows a low continuous canopy just beyond the edge."""
        import rasterio
        from scipy.ndimage import gaussian_filter, median_filter
        c = self.c
        with rasterio.open(path) as ds:
            H = ds.read(1).astype(np.float32)
            T = ds.transform
        res = T.a

        def sample(e, n):
            col = np.clip(((e - T.c) / res).astype(int), 0, H.shape[1] - 1)
            row = np.clip(((T.f - n) / res).astype(int), 0, H.shape[0] - 1)
            return H[row, col]

        # ---- trees: one per crown top (local maximum of the lightly smoothed canopy)
        # ---- trees: the canopy is cut into squares of canopy_tree_spacing_m; each square with canopy gets
        # one tree at its highest point, so single trees sit where they are and woods fill evenly
        b_ = max(2, int(round(c["canopy_tree_spacing_m"] / res)))
        S = gaussian_filter(H, 1.0) + self.rng.uniform(0, 0.2, H.shape).astype(np.float32)   # breaks ties in flat canopy
        hh_, ww_ = (H.shape[0] // b_) * b_, (H.shape[1] // b_) * b_
        blocks = S[:hh_, :ww_].reshape(hh_ // b_, b_, ww_ // b_, b_).transpose(0, 2, 1, 3).reshape(hh_ // b_, ww_ // b_, b_ * b_)
        arg = blocks.argmax(axis=2)
        bi, bj = np.where(blocks.max(axis=2) >= c["canopy_tree_min_m"])
        rr, cc = bi * b_ + arg[bi, bj] // b_, bj * b_ + arg[bi, bj] % b_
        e, n = T.c + (cc + 0.5) * res, T.f - (rr + 0.5) * res
        h = np.clip(H[rr, cc], c["canopy_tree_min_m"], 35.0)
        d_edge = edge_dist(e, n)
        keep = (d_edge > c["tree_clearance_m"]) & (d_edge < c["woods_reach_m"])
        if len(self.buildings):
            tree_b = shapely.STRtree([g for _, g in self.buildings])
            inside = np.zeros(len(e), bool)
            hit = tree_b.query(shapely.points(e, n), predicate="within")
            inside[hit[0]] = True
            keep &= ~inside
        e, n, h, d_edge = e[keep], n[keep], h[keep], d_edge[keep]
        if len(e) > c["max_trees"]:                    # keep the ones nearest the road
            order = np.argsort(d_edge)[:c["max_trees"]]
            e, n, h = e[order], n[order], h[order]
        zt = surface(e, n)
        for x, y, z, hh in zip(e, n, zt, h):
            self._tree(lay, x, y, z, P, float(hh), float(np.clip(hh * 0.3, 1.5, 5.0)))
        self.stats["trees_from_canopy"] = int(len(e))

        # ---- hedges: per station and side, the first low canopy (hedge height) within a few metres of
        # the road edge; kept where it runs unbroken for canopy_hedge_min_run_m
        offs = np.arange(1.0, c["canopy_hedge_reach_m"] + 0.01, 1.0)
        lo, hi = c["canopy_hedge_min_m"], c["canopy_hedge_max_m"]
        step = float(np.median(np.diff(self.st)))
        runs = 0
        for side, col in ((1.0, 0), (-1.0, 1)):
            first = np.where(self.pav[:, col], c["pavement_width_m"] + 0.5, 1.0)
            o = self.half[:, None] + offs[None, :]
            v = sample(self.pe[:, None] + side * self.le[:, None] * o, self.pn[:, None] + side * self.ln[:, None] * o)
            ok = (v >= lo) & (v <= hi) & (offs[None, :] >= first[:, None])
            has = ok.any(axis=1) & ~self.pit_rows & ~self.mouth[:, col] & ~self.lined[:, col]
            j = np.where(has, ok.argmax(axis=1), 0)
            off = np.where(has, offs[j], 0.0)                                 # offset of the hedge beyond the edge
            hgt = np.where(has, v[np.arange(len(j)), j], 0.0)
            has = median_filter(has.astype(np.uint8), size=max(3, int(9 / step) | 1)).astype(bool) & has
            for run in _runs(has):
                if len(run) * step < c["canopy_hedge_min_run_m"]:
                    continue
                k = run[::max(1, int(round(2.0 / step)))]
                o_run = self.half[k] + gaussian_filter(off[run], 6.0 / step)[::max(1, int(round(2.0 / step)))] + 0.45
                d = np.c_[self.pe[k] + side * self.le[k] * o_run, self.pn[k] + side * self.ln[k] * o_run]
                self._wall(lay, d, float(np.clip(np.median(hgt[run]), 1.2, 3.0)), 0.9, "hedge", surface, P)
                self.lined[run, col] = True
                runs += 1
        self.stats["hedges_from_canopy"] = runs

    def _roadside(self, lay, surface, P):
        """Walls, hedges and banks from the roadside log, where the map and the canopy data left the
        roadside empty. The log gives a stretch of road and a side, not a position, so each is drawn
        along the road just beyond the edge (or beyond the pavement)."""
        path = getattr(self, "work", self.root) / "data/roadside_reference.csv"
        s_map = getattr(self, "s_map", None)
        if not self.c["use_roadside_log"] or not path.exists() or s_map is None:
            return
        to_new = getattr(self, "to_new", None)
        step = float(np.median(np.diff(self.st)))
        every = max(1, int(round(2.0 / step)))
        runs, metres = 0, 0.0
        race_runs = 0
        for r in csv.DictReader(path.open()):
            spec = ROADSIDE.get(r["feature"])
            race = RACE_DAY.get(r["feature"]) if self.c["race_day"] else None
            if not race and (not spec or r["race_only"] == "1" or r["continuity"] != "continuous"):
                continue
            a, b = float(r["station_from_m"]), float(r["station_to_m"])
            if to_new is not None:
                a, b = float(to_new(a)[0]), float(to_new(b)[0])
            if not (np.isfinite(a) and np.isfinite(b)) or b <= a:
                continue
            if race:
                # Race-day furniture stands in front of whatever lines the road, and across side-road
                # mouths. It goes in its own "RaceDay" objects so the layer can be left out of the game.
                mat, h, w, out = race
                if r["offset_m"]:
                    out = float(r["offset_m"])               # distance beyond the road edge, from the log
                if r["height_m"]:
                    h = float(r["height_m"])
                for col, side in ((0, 1.0), (1, -1.0)):
                    if r["side"] not in ("B", "L" if col == 0 else "R"):
                        continue
                    on = (s_map >= a) & (s_map <= b)
                    if col == getattr(self, "pit_side", 0):
                        on &= ~self.pit_rows
                    along = self.st - self.st[on][0] if on.any() else self.st
                    if r["continuity"] == "intermittent":
                        on &= (along % 50.0) < 20.0                    # 20 m placed, 30 m clear
                    elif r["continuity"] == "single":
                        mid = (self.st[on][0] + self.st[on][-1]) / 2 if on.any() else 0.0
                        on &= np.abs(self.st - mid) <= SINGLE_LENGTH_M.get(r["feature"], 12.0) / 2
                    for run in _runs(on):
                        k = run[::every] if len(run) > 2 * every else run[[0, -1]]
                        if len(k) < 2:
                            continue
                        o = self.half[k] + out + w / 2
                        d = np.c_[self.pe[k] + side * self.le[k] * o, self.pn[k] + side * self.ln[k] * o]
                        for p0 in range(0, len(d) - 1, 100):
                            self._wall(lay, d[p0:p0 + 101], h, w, mat, surface, P, kind="RaceDay")
                        race_runs += 1
                continue
            mat, h, w = spec
            if r["height_m"]:
                h = float(r["height_m"])
            for col, side in ((0, 1.0), (1, -1.0)):
                if r["side"] not in ("B", "L" if col == 0 else "R"):
                    continue
                free = (s_map >= a) & (s_map <= b) & ~self.pit_rows & ~self.mouth[:, col] & ~self.lined[:, col]
                for run in _runs(free):
                    if len(run) * step < self.c["roadside_min_run_m"]:
                        continue
                    k = run[::every]
                    o = self.half[k] + np.where(self.pav[k, col], self.c["pavement_width_m"] + 0.3, 1.0) + w / 2
                    d = np.c_[self.pe[k] + side * self.le[k] * o, self.pn[k] + side * self.ln[k] * o]
                    for p0 in range(0, len(d) - 1, 100):           # pieces of about 200 m, so they cull well
                        self._wall(lay, d[p0:p0 + 101], h, w, mat, surface, P)
                    self.lined[run, col] = True
                    runs += 1
                    metres += len(run) * step
        self.stats["race_day_pieces"] = race_runs
        self.stats["roadside_log_runs"] = runs
        self.stats["roadside_log_km"] = round(metres / 1000, 1)

    def _tree(self, lay, x, y, z, P, h=None, rad=None):
        rng = self.rng
        h = rng.uniform(7, 13) if h is None else h
        rad = rng.uniform(2.2, 3.6) if rad is None else rad
        trunk_h = h * rng.uniform(0.25, 0.35)
        m = lay.mesh("Trees", "tree_trunk", x, y)
        ang = np.linspace(0, 2 * np.pi, 5)[:-1] + rng.uniform(0, 1)
        r0 = 0.22
        for a0, a1 in zip(ang, np.roll(ang, -1)):
            p0, p1 = np.array([math.cos(a0), math.sin(a0)]) * r0, np.array([math.cos(a1), math.sin(a1)]) * r0
            m.face([P(x + p0[0], y + p0[1], z - 0.3), P(x + p1[0], y + p1[1], z - 0.3),
                    P(x + p1[0], y + p1[1], z + trunk_h + 0.5), P(x + p0[0], y + p0[1], z + trunk_h + 0.5)],
                   np.array([*(p0 + p1), 0.0]))
        c = lay.mesh("Trees", "tree_crown", x, y)
        ang = np.linspace(0, 2 * np.pi, 7)[:-1] + rng.uniform(0, 1)
        belly = z + trunk_h + (h - trunk_h) * 0.35
        bot, top = P(x, y, z + trunk_h), P(x, y, z + h)
        ring = [P(x + math.cos(a) * rad, y + math.sin(a) * rad, belly) for a in ang]
        for k in range(len(ring)):
            a, b = ring[k], ring[(k + 1) % len(ring)]
            out = (a + b) / 2 - P(x, y, belly)
            c.face([a, b, top], out + np.array([0, 0, rad]))
            c.face([b, a, bot], out - np.array([0, 0, rad]))

    def _side_roads(self, lay, surface, P):
        reach = self.c["side_road_m"]
        main = self.line
        n = 0
        on_route = self.line.buffer(2.5)
        for r, g in self.segments:
            cls = r["class"]
            if cls not in SIDE_ROAD_WIDTH:
                continue
            parts = g.geoms if g.geom_type == "MultiLineString" else [g]
            for part in parts:
                if on_route.contains(part.interpolate(0.5, normalized=True)) and \
                        on_route.intersection(part).length > 0.8 * part.length:
                    continue                               # this is the course itself
                p = part.intersection(main.buffer(reach))
                for piece in (p.geoms if hasattr(p, "geoms") else [p]):
                    if piece.is_empty or piece.length < 4 or piece.geom_type != "LineString":
                        continue
                    d = np.asarray(shapely.segmentize(piece, 2.0).coords)[:, :2]
                    ed = edge_dist(surface, self.half, d)
                    if ed.min() > 3.0:
                        continue                           # does not meet the course
                    if (ed < 0).mean() > 0.6:
                        continue                           # runs along under the course
                    self._ribbon(lay, d, ed, SIDE_ROAD_WIDTH[cls], surface, P)
                    n += 1
        return n

    def _ribbon(self, lay, d, ed, width, surface, P):
        t = np.gradient(d, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        nrm = np.c_[-t[:, 1], t[:, 0]] * (width / 2)
        L, R = d + nrm, d - nrm
        lift = np.where(ed < 0, -0.06, -0.06 + 0.10 * smoothstep(ed / 4.0))   # tucks under the course surface
        zl = surface(L[:, 0], L[:, 1]) + lift
        zr = surface(R[:, 0], R[:, 1]) + lift
        zc = surface(d[:, 0], d[:, 1]) + lift
        zl, zr = np.maximum(zl, zc - 0.25), np.maximum(zr, zc - 0.25)
        m = lay.mesh("SideRoads", "road_side", *d[len(d) // 2])
        for k in range(len(d) - 1):
            m.face([P(*L[k], zl[k]), P(*R[k], zr[k]), P(*R[k + 1], zr[k + 1]), P(*L[k + 1], zl[k + 1])], up_vec())

    def _zebra(self, lay, i, surface, P):
        e, n = self.pe[i], self.pn[i]
        h = self.half[i]
        m = lay.mesh("Markings", "paint_white", e, n)
        for o in np.arange(-h + 0.3, h - 0.3, 1.0):
            pts = []
            for ds_, do in ((-1.25, 0), (1.25, 0), (1.25, 0.5), (-1.25, 0.5)):
                x = e + self.te[i] * ds_ + self.le[i] * (o + do)
                y = n + self.tn[i] * ds_ + self.ln[i] * (o + do)
                pts.append((x, y))
            pts = np.array(pts)
            z = surface(pts[:, 0], pts[:, 1]) + 0.012
            m.face([P(*pts[k], z[k]) for k in range(4)], up_vec())

    def _centre_line(self, lay, surface, P):
        step = float(np.median(np.diff(self.st)))
        dash, gap = self.c["centre_dash_m"], self.c["centre_gap_m"]
        s = self.st - self.st[0]
        on = (s % (dash + gap)) < dash
        w = 0.05
        zc = surface(self.pe, self.pn) + 0.012
        for k in range(len(s) - 1):
            if not (on[k] and on[k + 1]) or self.pit_rows[k]:
                continue
            m = lay.mesh("Markings", "paint_white", self.pe[k], self.pn[k])
            a = [self.pe[k] + self.le[k] * w, self.pn[k] + self.ln[k] * w]
            b = [self.pe[k] - self.le[k] * w, self.pn[k] - self.ln[k] * w]
            c = [self.pe[k + 1] - self.le[k + 1] * w, self.pn[k + 1] - self.ln[k + 1] * w]
            dd = [self.pe[k + 1] + self.le[k + 1] * w, self.pn[k + 1] + self.ln[k + 1] * w]
            m.face([P(*a, zc[k]), P(*b, zc[k]), P(*c, zc[k + 1]), P(*dd, zc[k + 1])], up_vec())
        del step


# ---------------------------------------------------------------------- small helpers
def up_vec():
    return np.array([0, 0, 1.0])


def edge_dist(surface, half, d):
    i, o, _ = surface.station_offset(d[:, 0], d[:, 1])
    return np.abs(o) - half[i]


def _runs(mask):
    idx = np.where(mask)[0]
    if not len(idx):
        return []
    cut = np.where(np.diff(idx) > 1)[0] + 1
    return np.split(idx, cut)


def _pole(lay, x, y, z, P, height, radius, mat, kind="Furniture"):
    m = lay.mesh(kind, mat, x, y)
    ang = np.linspace(0, 2 * np.pi, 5)[:-1] + 0.4
    for a0, a1 in zip(ang, np.roll(ang, -1)):
        p0, p1 = np.array([math.cos(a0), math.sin(a0)]) * radius, np.array([math.cos(a1), math.sin(a1)]) * radius
        m.face([P(x + p0[0], y + p0[1], z - 0.2), P(x + p1[0], y + p1[1], z - 0.2),
                P(x + p1[0], y + p1[1], z + height), P(x + p0[0], y + p0[1], z + height)], np.array([*(p0 + p1), 0.0]))
    m.face([P(x + math.cos(a) * radius, y + math.sin(a) * radius, z + height) for a in ang[::-1]], up_vec())


def _box(lay, x, y, z, P, sx, sy, sz, heading, mat, kind="Furniture"):
    m = lay.mesh(kind, mat, x, y)
    c, s = math.cos(heading), math.sin(heading)
    ax, ay = np.array([c, s]) * sx / 2, np.array([-s, c]) * sy / 2
    corners = [np.array([x, y]) + u * ax + v * ay for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        m.face([P(*a, z), P(*b, z), P(*b, z + sz), P(*a, z + sz)], np.array([*((a + b) / 2 - [x, y]), 0.0]))
    m.face([P(*p, z + sz) for p in corners], up_vec())


def _bus_stop(sc, lay, x, y, z, i, side, P):
    _pole(lay, x, y, z, P, 2.6, 0.04, "metal")
    hd = math.atan2(sc.tn[i], sc.te[i])
    _box(lay, x, y, z + 2.3, P, 0.45, 0.04, 0.45, hd + math.pi / 2, "sign")


def _signals(sc, lay, x, y, z, i, side, P):
    _pole(lay, x, y, z, P, 2.4, 0.06, "metal")
    hd = math.atan2(sc.tn[i], sc.te[i])
    _box(lay, x, y, z + 2.4, P, 0.3, 0.3, 0.9, hd, "signal")


FURNITURE = {
    "bus_stop": _bus_stop,
    "traffic_signals": _signals,
    "street_lamp": lambda sc, lay, x, y, z, i, side, P: _pole(lay, x, y, z, P, 6.0, 0.08, "metal"),
    "power_pole": lambda sc, lay, x, y, z, i, side, P: _pole(lay, x, y, z, P, 8.0, 0.14, "fence"),
    "bollard": lambda sc, lay, x, y, z, i, side, P: _pole(lay, x, y, z, P, 1.0, 0.1, "kerb"),
    "post_box": lambda sc, lay, x, y, z, i, side, P: _pole(lay, x, y, z, P, 1.5, 0.28, "post_red"),
}

DEFAULT_HEIGHT = {  # metres, ground to ridge (gabled) or to roof (flat), when the data has none
    "house": 7.5, "semidetached_house": 7.5, "detached": 7.5, "terrace": 8.0, "residential": 7.5,
    "bungalow": 5.0, "apartments": 12.0, "garage": 2.7, "garages": 2.7, "shed": 2.5, "hut": 2.5,
    "roof": 3.5, "shelter": 2.6, "industrial": 8.0, "warehouse": 9.0, "retail": 7.0, "commercial": 8.0,
    "office": 10.0, "church": 11.0, "chapel": 8.0, "barn": 7.0, "farm_auxiliary": 5.0, "stable": 5.0,
    "farm": 7.5, "school": 8.0, "train_station": 6.0, "parking": 3.0, "service": 4.0, "library": 7.0,
}

DEFAULTS = dict(
    reach_m=400, building_reach_m=250, woods_reach_m=120, woods_spacing_m=9.0, max_trees=12000,
    side_road_m=70, furniture_reach_m=15, clearance_m=1.0, tree_clearance_m=3.0,
    pavement_width_m=2.0, kerb_m=0.05, kerb_height_m=0.12, pavement_building_m=20, pavement_window_m=100,
    pavement_min_hits=3, roof_pitch_deg=35, centre_dash_m=3.0, centre_gap_m=6.0,
    use_canopy=True, use_roadside_log=True, race_day=True, roadside_min_run_m=10.0, canopy_tree_min_m=5.0, canopy_tree_spacing_m=7.5, canopy_hedge_min_m=1.0, canopy_hedge_max_m=4.0,
    canopy_hedge_reach_m=6.0, canopy_hedge_min_run_m=20.0,
)


def write_obj(path: Path, lay: Layer, colours: dict):
    mtl = path.with_suffix(".mtl")
    used = sorted({m for (_, m) in lay.parts})
    with mtl.open("w") as f:
        for m in used:
            r, g, b = colours.get(m, (0.8, 0.0, 0.8))
            f.write(f"newmtl {m}\nKd {r} {g} {b}\n\n")
    names = []
    base = 1
    with path.open("w") as f:
        f.write("# generated by pipeline/scenery.py - do not edit by hand\n")
        f.write("# (c) OpenStreetMap contributors (ODbL), Overture Maps Foundation, ESA WorldCover (CC BY 4.0)\n")
        f.write(f"mtllib {mtl.name}\n")
        nf = 0
        for (name, mat), mesh in sorted(lay.parts.items()):
            if not mesh.f:
                continue
            oname = f"{name}_{mat}"
            names.append(oname)
            f.write(f"o {oname}\n")
            for x, y, z in mesh.v:
                f.write(f"v {x:.3f} {z:.3f} {-y:.3f}\n")
            f.write(f"usemtl {mat}\ns off\n")
            for face in mesh.f:
                f.write("f " + " ".join(str(i + base) for i in face) + "\n")
            base += len(mesh.v)
            nf += len(mesh.f)
    return names, nf


COLLIDE = ("Buildings", "Walls", "Hedges", "SideRoads")


def write_scn(path: Path, names):
    with path.open("w") as f:
        f.write("// generated by pipeline/scenery.py: scenery layer instances, paste after the track instances\n\n")
        for n in names:
            kind = n.split("_")[0]
            coll = "CollTarget=True" if kind in COLLIDE else "CollTarget=False"
            hat = "HATTarget=True" if kind == "SideRoads" else "HATTarget=False"
            f.write(f"Instance={n}\n{{\n  Moveable=False\n  MeshFile={n}.gmt {coll} {hat}\n}}\n\n")
