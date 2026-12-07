"""Generate track geometry for one section of the course.

    python pipeline/build_track.py pilot

Reads the traced centreline and the elevation model, and writes to build/<section>/:
    track.obj / track.mtl   every mesh object, named as rFactor 2 expects
    centreline.csv          station, local x/y/z, heading: the reference for all later placement
    preview.png             plan view and height profile

Design rule: every vertex is positioned by (station along the road, offset sideways).
Better height data (GPS laps, LiDAR) replaces `road_profile()` and `ground_height()`;
everything else follows the road automatically.

Local axes in this script: x = east, y = north, z = up, metres.
The OBJ is written Y-up / -Z-forward, which is Blender's default OBJ import setting.
"""
from __future__ import annotations
import csv, math, sys
from pathlib import Path
import numpy as np
import rasterio
import yaml
from pyproj import Transformer
from scipy.interpolate import splev, splprep
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, maximum_filter1d
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
TO_LONLAT = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)


# ----------------------------------------------------------------------------- data
class Dem:
    """Open elevation model, lightly smoothed. Swap this class out for LiDAR later."""

    def __init__(self, path: Path, smooth_px: float, opening_px: int = 0):
        with rasterio.open(path) as src:
            z = src.read(1).astype("float64")
            self.inv = ~src.transform
        if opening_px:
            # The open model is a surface model (treetops, roofs). A grey opening removes features narrower
            # than the window, a common cheap approximation of bare ground.
            from scipy.ndimage import grey_opening
            z = grey_opening(z, size=(opening_px, opening_px))
        self.z = gaussian_filter(z, smooth_px)

    def at(self, e: np.ndarray, n: np.ndarray) -> np.ndarray:
        lon, lat = TO_LONLAT.transform(e, n)
        lon, lat, t = np.asarray(lon), np.asarray(lat), self.inv
        col, row = t.a * lon + t.b * lat + t.c, t.d * lon + t.e * lat + t.f
        return map_coordinates(self.z, [row - 0.5, col - 0.5], order=1, mode="nearest")


def load_centreline(path: Path):
    rows = list(csv.DictReader(path.open()))
    s = np.array([float(r["station_m"]) for r in rows])
    e = np.array([float(r["easting"]) for r in rows])
    n = np.array([float(r["northing"]) for r in rows])
    cls = np.array([r.get("class") or "" for r in rows])
    keep = np.r_[True, np.diff(s) > 0.01]
    return s[keep], e[keep], n[keep], cls[keep]


def road_width(st, s_all, cls_all, road):
    """Width per station: `road.width_by_class` (map road class) if given, else `road.width_m`.
    Changes of width are eased over `road.width_blend_m` so the edges never step."""
    by = road.get("width_by_class")
    if not by:
        return np.full(len(st), float(road["width_m"]))
    # class of the map segment each station lies on (rows hold the class of the segment ending there)
    i = np.searchsorted(s_all, st, side="left").clip(1, len(s_all) - 1)
    w = np.array([float(by.get(c, road["width_m"])) for c in cls_all[i]])
    sigma = road.get("width_blend_m", 40.0) / road["station_step_m"] / 2
    return gaussian_filter1d(w, sigma, mode="nearest")


def resample(s, e, n, s0, s1, step, tolerance, min_radius=None):
    """Smooth spline through the map polyline, resampled every `step` metres."""
    pad = 150.0
    m = (s >= s0 - pad) & (s <= s1 + pad)
    ss, ee, nn = s[m], e[m], n[m]
    tck, _ = splprep([ee, nn], u=ss, s=len(ss) * tolerance**2, k=min(3, len(ss) - 1))
    # Re-measure true arc length along the spline so stations stay honest.
    fine = np.arange(ss[0], ss[-1], 0.25)
    fe, fn = splev(fine, tck)
    arc = np.r_[0.0, np.cumsum(np.hypot(np.diff(fe), np.diff(fn)))] + ss[0]
    if min_radius:
        fe, fn = ease_corners(np.asarray(fe), np.asarray(fn), min_radius)
        arc = np.r_[0.0, np.cumsum(np.hypot(np.diff(fe), np.diff(fn)))] + ss[0]
    target = np.arange(s0, s1 + step * 0.5, step)
    pe, pn = np.interp(target, arc, fe), np.interp(target, arc, fn)
    de, dn = np.gradient(pe), np.gradient(pn)
    norm = np.hypot(de, dn)
    return target, pe, pn, de / norm, dn / norm


def ease_corners(e, n, min_radius, spacing=0.25):
    """Open out corners the map draws tighter than `min_radius` (junction corners are often a single
    sharp vertex). Only the tight stretch and a little either side is touched, the way a car takes
    the corner: the line moves to the inside and the radius grows."""
    arc = np.r_[0.0, np.cumsum(np.hypot(np.diff(e), np.diff(n)))]
    for _ in range(400):
        de, dn = np.gradient(e, arc), np.gradient(n, arc)
        dde, ddn = np.gradient(de, arc), np.gradient(dn, arc)
        k = np.abs(de * ddn - dn * dde) / np.maximum((de**2 + dn**2) ** 1.5, 1e-9)
        k = gaussian_filter1d(k, 2.0 / spacing)                   # ignore sub-metre noise
        tight = k > 1.0 / min_radius
        if not tight.any():
            break
        zone = gaussian_filter1d(tight.astype(float), min_radius / spacing) > 1e-3
        es, ns = gaussian_filter1d(e, 1.0 / spacing, mode="nearest"), gaussian_filter1d(n, 1.0 / spacing, mode="nearest")
        e, n = np.where(zone, es, e), np.where(zone, ns, n)
    return e, n


# ----------------------------------------------------------------------------- mesh helpers
class Obj:
    def __init__(self):
        self.objects: list[tuple[str, str, np.ndarray, np.ndarray, np.ndarray]] = []

    def add(self, name, material, verts, uvs, faces):
        """verts (N,3) local x/y/z; uvs (N,2); faces (M,4) or (M,3) zero-based."""
        used = np.unique(faces)
        remap = -np.ones(len(verts), dtype=int)
        remap[used] = np.arange(len(used))
        self.objects.append((name, material, verts[used], uvs[used], remap[faces]))

    def write(self, path: Path, materials: dict):
        mtl = path.with_suffix(".mtl")
        with mtl.open("w") as f:
            for name, rgb in materials.items():
                f.write(f"newmtl {name}\nKd {rgb[0]} {rgb[1]} {rgb[2]}\n\n")
        base = 1
        with path.open("w") as f:
            f.write(f"# generated by pipeline/build_track.py - do not edit by hand\nmtllib {mtl.name}\n")
            for name, material, v, uv, faces in self.objects:
                f.write(f"o {name}\n")
                for x, y, z in v:  # local (east, north, up) -> OBJ (x, up, -north)
                    f.write(f"v {x:.4f} {z:.4f} {-y:.4f}\n")
                for a, b in uv:
                    f.write(f"vt {a:.4f} {b:.4f}\n")
                f.write(f"usemtl {material}\ns 1\n")
                for face in faces:
                    f.write("f " + " ".join(f"{i + base}/{i + base}" for i in face) + "\n")
                base += len(v)
        return sum(len(o[4]) for o in self.objects)


def grid_faces(rows: range, cols: range, ncols: int) -> np.ndarray:
    """Quads for a (station, offset) grid. Offsets increase to the left, so faces point up."""
    i, j = np.meshgrid(np.array(rows), np.array(cols), indexing="ij")
    a = (i * ncols + j).ravel()
    return np.stack([a, a + ncols, a + ncols + 1, a + 1], axis=1)


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ----------------------------------------------------------------------------- build
def build(section_name: str, config=None):
    from project import read
    cfg, root, work = read(config)
    sec = cfg["sections"][section_name]
    road, rib, far = cfg["road"], cfg["corridor"], cfg["far_terrain"]
    out = work / "build" / section_name
    out.mkdir(parents=True, exist_ok=True)

    s_all, e_all, n_all, cls_all = load_centreline(work / "data/course_centreline.csv")
    reverse = bool(sec.get("reverse", False))   # same road, driven the other way (point-to-point layouts)
    if reverse:
        s_all, e_all, n_all = s_all[-1] - s_all[::-1], e_all[::-1], n_all[::-1]
        cls_all = np.r_[cls_all[::-1][1:], cls_all[:1]]  # class belongs to the segment ending at each row
    # Negative start/end count back from the end of the traced line (used to trim a point-to-point).
    s0, s1 = sec["start_km"] * 1000.0, sec["end_km"] * 1000.0
    s0, s1 = (s0 if s0 >= 0 else s_all[-1] + s0), (s1 if s1 >= 0 else s_all[-1] + s1)
    st, pe, pn, te, tn = resample(s_all, e_all, n_all, s0, s1, road["station_step_m"], road["centreline_tolerance_m"],
                                  road.get("min_radius_m"))
    nst = len(st)
    le, ln = -tn, te  # unit vector pointing left of travel
    width = road_width(st, s_all, cls_all, road)

    dem = Dem(root / cfg["data"]["dem"], cfg["elevation"]["dem_smooth_px"], cfg["elevation"].get("ground_opening_px", 0))

    # Road height profile: the only place the road's undulation comes from.
    def road_profile():
        z = dem.at(pe, pn)
        return gaussian_filter1d(z, cfg["elevation"]["profile_smooth_m"] / road["station_step_m"], mode="nearest")

    def ground_height(e, n):
        return dem.at(e, n)

    zc = road_profile()

    # Logged drives, if any: replace the open-data road profile where drives cover it.
    delta = np.zeros(nst)
    drive_cover = 0.0
    prof_path = work / "data/road_profile.csv"
    if cfg["elevation"].get("use_drive_profile", True) and prof_path.exists():
        delta, drive_cover = drive_delta(prof_path, st, zc, cfg["elevation"], s_all[-1] if reverse else None)
        zc = zc + delta

    # Curvature check: the corridor ribbon folds over itself inside bends tighter than its width.
    heading = np.unwrap(np.arctan2(tn, te))
    curv = np.abs(np.gradient(heading, st))
    min_radius = 1.0 / max(curv.max(), 1e-9)

    # Local origin: middle of the section, so coordinates stay small (float precision).
    e0, n0, z0 = float(pe.mean()), float(pn.mean()), float(zc.mean())

    # ---- cross-section offsets, far right (-) to far left (+); the road part scales with the width
    half = width / 2.0                                         # per station
    unit = np.linspace(-1.0, 1.0, road["lateral_quads"] + 1)
    side = np.array(rib["offsets_m"], dtype=float)  # distances beyond the road edge
    ns = len(side)
    ncols = 2 * ns + len(unit)
    c_road0 = ns                           # first road column
    c_road1 = c_road0 + len(unit) - 1      # last road column

    # ---- pit lane: a flat strip on the left, used so the game has a pit to spawn in
    pit = sec.get("pit")
    pit_shift = np.zeros(nst)
    if pit:
        ps, pl, tp = s0 + pit["start_m"], pit["length_m"], pit["taper_m"]
        rel = st - ps
        pit_shift = pit["width_m"] * np.clip(np.minimum(rel / tp, (pl - rel) / tp), 0.0, 1.0)

    # ---- heights
    # Inside a bend tighter than the corridor, the ground strip would fold over itself. Squeeze the
    # inside of the strip to fit the bend (outside keeps its full width).
    ks = gaussian_filter1d(np.gradient(heading, st), 4.0 / road["station_step_m"], mode="nearest")  # + = turning left
    win = max(3, int(2 * (half.max() + side[-1]) / road["station_step_m"]))
    room_l = 0.8 / np.maximum(maximum_filter1d(np.clip(ks, 0, None), win), 1e-9) - half
    room_r = 0.8 / np.maximum(maximum_filter1d(np.clip(-ks, 0, None), win), 1e-9) - half
    fit_l = np.clip(room_l / side[-1], 0.15, 1.0)
    fit_r = np.clip(room_r / side[-1], 0.15, 1.0)
    fit_l = np.minimum(fit_l, gaussian_filter1d(fit_l, win / 4, mode="nearest"))
    fit_r = np.minimum(fit_r, gaussian_filter1d(fit_r, win / 4, mode="nearest"))
    h2 = half[:, None]
    off2 = np.concatenate([-(h2 + side[::-1] * fit_r[:, None]), unit * h2, h2 + side * fit_l[:, None]], axis=1)
    E = pe[:, None] + le[:, None] * off2
    N = pn[:, None] + ln[:, None] * off2
    crown = -road["crossfall"] * np.abs(off2)           # falls away from the centre line
    plane = zc[:, None] + crown                          # road surface extended sideways
    beyond = np.abs(off2) - h2
    shift = np.where(off2 > 0, pit_shift[:, None], 0.0)  # pit strip stays on the road plane
    w = smoothstep((beyond - shift) / rib["blend_m"])
    w = np.where(beyond <= 0, 0.0, w)
    ground = ground_height(E.ravel(), N.ravel()).reshape(nst, ncols)
    # The open elevation model is a surface model: in woods and towns it is the tops of trees and roofs.
    # Beside the road, keep the ground within a bank slope of the road (elevation.max_bank_slope), so the
    # verge does not climb to treetop height.
    bank = cfg["elevation"].get("max_bank_slope")
    if bank:
        lim = bank * np.clip(beyond, 0, None) + 0.3
        ground = zc[:, None] + np.clip(ground - zc[:, None], -lim, lim)
    # Carry the drive correction into the ground beside the road, fading out across the corridor.
    ground = ground + delta[:, None] * (1 - smoothstep(beyond / side[-1]))
    Z = plane * (1 - w) + (ground - rib["verge_drop_m"] * np.minimum(w * 4, 1.0)) * w
    Z = np.where(beyond <= 0, plane, Z)

    # ---- optional scenery from open map data: pavements change the corridor heights, so it comes first
    scn = None
    if cfg.get("scenery"):
        from scenery import Scenery
        pit_rows = pit_shift > 0 if pit else None
        scn = Scenery(cfg, root, pe, pn, te, tn, half, st, pit_rows)
        scn.pavements()
        Z = Z + scn.kerb_raise(off2, h2, side)

    V = np.stack([E - e0, N - n0, Z - z0], axis=2).reshape(-1, 3)
    UV = np.stack([(off2 - off2[:, :1]) / road["uv_tile_m"], np.broadcast_to(st[:, None], (nst, ncols)) / road["uv_tile_m"]],
                  axis=2).reshape(-1, 2)

    obj = Obj()
    chunk = int(round(road["chunk_m"] / road["station_step_m"]))
    pit_cols = 0
    if pit:
        pit_cols = int(np.searchsorted(side, pit["width_m"] + 1e-6))  # ribbon columns the strip covers
    def add_ground(name, default, verts, uvs, faces, beyond_of=None):
        """Add faces, split by ground material when scenery is on."""
        if scn is None or not len(faces):
            obj.add(name, default, verts, uvs, faces)
            return
        cen = verts[faces].mean(axis=1)
        e_, n_ = cen[:, 0] + e0, cen[:, 1] + n0
        if beyond_of is not None:
            ba, bb, left_side, rows_ = beyond_of(faces)
            mats = scn.face_material(ba, bb, left_side, rows_, default, e_, n_)
        else:
            mats = scn.classify(e_, n_, default)
        for m in np.unique(mats):
            sel = mats == m
            obj.add(name if m == default else f"{name}_{m}", m, verts, uvs, faces[sel])

    beyond_flat = beyond.ravel()

    def beyond_right(faces):
        return beyond_flat[faces[:, 0]], beyond_flat[faces[:, 3]], False, faces[:, 0] // ncols

    def beyond_left(faces):
        return beyond_flat[faces[:, 0]], beyond_flat[faces[:, 3]], True, faces[:, 0] // ncols

    for k, r0 in enumerate(range(0, nst - 1, chunk)):
        rows = range(r0, min(r0 + chunk, nst - 1))
        obj.add(f"RaceSurface_{k + 1:03d}", "road_asphalt", V, UV, grid_faces(rows, range(c_road0, c_road1), ncols))
        add_ground(f"VergeR_{k + 1:03d}", "grass_verge", V, UV, grid_faces(rows, range(0, c_road0), ncols), beyond_right)
        left = grid_faces(rows, range(c_road1, ncols - 1), ncols)
        if pit:
            col = (left[:, 0] % ncols) - c_road1
            row = left[:, 0] // ncols
            in_pit = (col < pit_cols) & (pit_shift[row] > 0) & (pit_shift[np.minimum(row + 1, nst - 1)] > 0)
            if in_pit.any():
                obj.add(f"PitLane_{k + 1:03d}", "road_pitlane", V, UV, left[in_pit])
            left = left[~in_pit]
        add_ground(f"VergeL_{k + 1:03d}", "grass_verge", V, UV, left, beyond_left)

    # ---- far terrain: grid from the elevation model, with the road corridor cut out. Coarse cells
    # (far_terrain.grid_m) are subdivided to near_grid_m within near_m of the road, so the ground beside the
    # corridor follows the corridor edge instead of a 30 m facet. Coarse cell edges stay straight lines
    # (their mid nodes are interpolated), so the two resolutions meet without cracks.
    g = far["grid_m"]
    f = max(1, int(round(g / far.get("near_grid_m", g))))
    gs = g / f
    xs = np.arange(pe.min() - far["margin_m"], pe.max() + far["margin_m"] + g, g)
    ys = np.arange(pn.min() - far["margin_m"], pn.max() + far["margin_m"] + g, g)
    nx_, ny_ = len(xs) - 1, len(ys) - 1
    xf, yf = xs[0] + np.arange(nx_ * f + 1) * gs, ys[0] + np.arange(ny_ * f + 1) * gs
    nxf, nyf = len(xf), len(yf)
    GX, GY = np.meshgrid(xf, yf, indexing="ij")
    GZ = ground_height(GX.ravel(), GY.ravel())
    d, ci = cKDTree(np.c_[pe, pn]).query(np.c_[GX.ravel(), GY.ravel()])
    edge = float(half.max()) + side[-1]
    # Corridor edge on the grid point's own side of the road (it is squeezed inside tight bends).
    left_side = (GX.ravel() - pe[ci]) * le[ci] + (GY.ravel() - pn[ci]) * ln[ci] > 0
    local_edge = np.abs(np.where(left_side, off2[ci, -1], off2[ci, 0]))
    if bank:  # same bank limit as the corridor, so the two meet at the corridor edge
        lim = bank * np.clip(d - half[ci], 0, None) + 0.3
        GZ = zc[ci] + np.clip(GZ - zc[ci], -lim, lim)
    GZ = GZ - far["sink_m"] * (1 - smoothstep((d - local_edge) / (2 * g)))  # tuck under the corridor edge
    G = GZ.reshape(nxf, nyf)

    cx, cy = np.meshgrid(xs[:-1] + g / 2, ys[:-1] + g / 2, indexing="ij")
    cd, _ = cKDTree(np.c_[pe, pn]).query(np.c_[cx.ravel(), cy.ravel()])
    fine = (cd.reshape(nx_, ny_) < far.get("near_m", 0.0)) if f > 1 else np.zeros((nx_, ny_), bool)

    def straight_coarse_edges(G):
        if f == 1:
            return G
        I, J = np.where(~fine)
        for k in range(1, f):
            t = k / f
            for (ia, ja, ib, jb, di, dj) in ((0, 0, 1, 0, k, 0), (0, 1, 1, 1, k, f), (0, 0, 0, 1, 0, k), (1, 0, 1, 1, f, k)):
                a_ = G[(I + ia) * f, (J + ja) * f]
                b_ = G[(I + ib) * f, (J + jb) * f]
                G[I * f + di, J * f + dj] = a_ * (1 - t) + b_ * t
        return G

    G = straight_coarse_edges(G)
    # Lower the grid just enough that the triangulated terrain stays below every corridor vertex
    # (0.4 m under the road, 0.15 m under the verge), so it never shows through.
    G = lower_terrain(G, xf, yf, E.ravel(), N.ravel(), Z.ravel(), np.where((beyond <= 0).ravel(), 0.4, 0.15))
    G = straight_coarse_edges(G)
    GZ = G.ravel()
    gv = np.c_[GX.ravel() - e0, GY.ravel() - n0, GZ - z0]
    guv = np.c_[GX.ravel(), GY.ravel()] / far["uv_tile_m"]
    node = lambda i_, j_: i_ * nyf + j_  # noqa: E731
    quads = []
    I, J = np.where(fine)
    for a_ in range(f):
        for b_ in range(f):
            i_, j_ = I * f + a_, J * f + b_
            quads.append(np.stack([node(i_, j_), node(i_ + 1, j_), node(i_ + 1, j_ + 1), node(i_, j_ + 1)], 1))
    I, J = np.where(~fine)
    quads.append(np.stack([node(I * f, J * f), node(I * f + f, J * f), node(I * f + f, J * f + f), node(I * f, J * f + f)], 1))
    q = np.concatenate(quads)
    size = np.abs(GX.ravel()[q[:, 2]] - GX.ravel()[q[:, 0]])
    keep = (d[q] > local_edge[q] - size[:, None] * 0.5).any(axis=1)  # drop cells wholly under the corridor
    q = q[keep]
    # Written as explicit triangles (split on the same diagonal Surface.terrain assumes), so objects placed on
    # the terrain by the scenery layer sit exactly on it whatever the importer does with quads.
    tris = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    add_ground("Terrain_Far", "grass_terrain", gv, guv, tris)
    terrain_grid = dict(xf=xf, yf=yf, G=G, f=f, fine=fine, g=g)

    # ---- timing gates: vertical planes across the road, named as the game requires
    def gate(name, station_m, c0, c1, material="gate"):
        i = int(np.clip(round((station_m - s0) / road["station_step_m"]), 1, nst - 2))
        a, b = V[i * ncols + c0], V[i * ncols + c1]
        up = np.array([0, 0, 5.0])
        obj.add(name, material, np.array([a, b, b + up, a + up]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]]),
                np.array([[0, 1, 2, 3]]))

    length = s1 - s0
    fin = sec["finish_m"]
    gate("xfinish", s0 + fin if fin >= 0 else s1 + fin, c_road0, c_road1)
    gate("xsector1", s0 + length / 3, c_road0, c_road1)
    gate("xsector2", s0 + 2 * length / 3, c_road0, c_road1)
    if pit:
        gate("xpitin", s0 + pit["start_m"] + pit["taper_m"], c_road1, c_road1 + pit_cols)
        gate("xpitout", s0 + pit["start_m"] + pit["length_m"] - pit["taper_m"], c_road1, c_road1 + pit_cols)

    if scn is not None:
        from scenery import COLOURS
        materials = {**COLOURS, **cfg["materials"]}
    else:
        materials = cfg["materials"]
    nfaces = obj.write(out / "track.obj", materials)
    write_scn_instances(out / "scn_instances.txt", [o[0] for o in obj.objects])

    scenery_info = {}
    if scn is not None:
        from scenery import Surface, write_obj, write_scn
        surface = Surface(pe, pn, te, tn, off2, Z, terrain_grid)
        chunk_tree = cKDTree(np.c_[pe, pn])
        chunk_of = lambda e_, n_: int(chunk_tree.query([e_, n_])[1] // chunk) + 1  # noqa: E731
        lay = scn.build(surface, chunk_of, (e0, n0, z0), out)
        names, sfaces = write_obj(out / "scenery.obj", lay, materials)
        write_scn(out / "scn_scenery.txt", names)
        scenery_info = {**scn.stats, "scenery_objects": len(names), "scenery_faces": sfaces}

    with (out / "centreline.csv").open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["station_m", "x_east", "y_north", "z_up", "heading_deg", "height_asl_m"])
        for i in range(nst):
            wr.writerow([f"{st[i]:.1f}", f"{pe[i] - e0:.3f}", f"{pn[i] - n0:.3f}", f"{zc[i] - z0:.3f}",
                         f"{math.degrees(heading[i]) % 360:.2f}", f"{zc[i]:.2f}"])

    lon0, lat0 = TO_LONLAT.transform(e0, n0)
    info = {
        "section": section_name, "length_m": round(float(length), 1), "stations": nst, "faces": int(nfaces),
        "origin_lat": round(lat0, 6), "origin_lon": round(lon0, 6), "origin_height_asl_m": round(z0, 2),
        "height_min_asl_m": round(float(zc.min()), 1), "height_max_asl_m": round(float(zc.max()), 1),
        "road_width_m": [round(float(width.min()), 2), round(float(width.max()), 2)],
        "tightest_radius_m": round(float(min_radius), 1), "corridor_half_width_m": round(float(edge), 1),
        "corridor_folds": bool(((room_l < side[-1] * 0.15) | (room_r < side[-1] * 0.15)).any()),
        "corridor_squeezed_m": int(((fit_l < 0.98) | (fit_r < 0.98)).sum() * road["station_step_m"]),
        "height_source": "logged drives" if drive_cover > 0 else "open 30 m data",
        "drive_coverage_pct": round(100 * drive_cover, 1),
        **scenery_info,
    }
    (out / "build_info.yaml").write_text(yaml.safe_dump(info, sort_keys=False))
    preview(out / "preview.png", st - s0, pe - e0, pn - n0, zc, section_name)
    for k, v in info.items():
        print(f"  {k}: {v}")
    if info["corridor_folds"]:
        print("  WARNING: a bend is tighter than the corridor width; the verge mesh overlaps itself there.")
    return info


def lower_terrain(G, xs, ys, pe, pn, pz, margin, iterations=30):
    """Lower grid corners until the triangulated terrain (diagonal (i,j)-(i+1,j+1)) lies at least `margin`
    below each point (pe, pn, pz). Minimal-norm correction per offending point, repeated."""
    g = xs[1] - xs[0]
    fx = np.clip((pe - xs[0]) / g, 0, len(xs) - 1.001)
    fy = np.clip((pn - ys[0]) / g, 0, len(ys) - 1.001)
    i, j = fx.astype(int), fy.astype(int)
    u, v = fx - i, fy - j
    upper = u >= v
    # corner indices and barycentric weights of the triangle holding each point
    c1 = np.where(upper, 1, 0)  # second corner: (i+1, j) or (i, j+1)
    ci = np.stack([i, i + c1, i + 1], 1)
    cj = np.stack([j, j + 1 - c1, j + 1], 1)
    w = np.where(upper[:, None], np.stack([1 - u, u - v, v], 1), np.stack([1 - v, v - u, u], 1))
    G = G.copy()
    for _ in range(iterations):
        t = (G[ci, cj] * w).sum(1)
        excess = t - (pz - margin)
        bad = excess > 1e-3
        if not bad.any():
            break
        k = w[bad] * (excess[bad] / (w[bad] ** 2).sum(1))[:, None]
        drop = np.zeros_like(G)
        np.maximum.at(drop, (ci[bad].ravel(), cj[bad].ravel()), k.ravel())
        G -= drop
    return G


def write_scn_instances(path: Path, names: list[str]):
    """One SCN Instance block per mesh, to paste into the track's .scn (replacing the example's objects).
    Surfaces the car touches get collision and HAT (height) targets; timing gates are invisible."""
    with path.open("w") as f:
        f.write("// generated by pipeline/build_track.py: paste below the example track's View/Light blocks\n\n")
        for n in names:
            gate = n.startswith("x")
            coll = "CollTarget=False HATTarget=False" if gate else "CollTarget=True HATTarget=True"
            f.write(f"Instance={n}\n{{\n  Moveable=False\n  MeshFile={n}.gmt {coll}\n")
            if gate:
                f.write("  Render=False\n")
            f.write("}\n\n")


def drive_delta(path: Path, st: np.ndarray, z_open: np.ndarray, ecfg: dict, reverse_length=None):
    """Correction to add to the open-data profile, from data/road_profile.csv (see fuse_drives.py).

    Where drives do not reach, the correction fades to zero so the road rejoins the open-data profile.
    """
    rows = list(csv.DictReader(path.open()))
    ps = np.array([float(r["station_m"]) for r in rows])
    ph = np.array([float(r["height_m"]) for r in rows])
    pn = np.array([int(r["n_passes"]) for r in rows])
    if reverse_length is not None:
        ps, ph, pn = reverse_length - ps[::-1], ph[::-1], pn[::-1]
    keep = pn >= ecfg.get("min_passes", 1)
    ps, ph = ps[keep], ph[keep]
    if len(ps) < 2:
        return np.zeros(len(st)), 0.0
    step = float(np.median(np.diff(ps)))
    i = np.searchsorted(ps, st).clip(1, len(ps) - 1)
    near = np.where(np.abs(st - ps[i - 1]) <= np.abs(ps[i] - st), i - 1, i)
    dist = np.abs(st - ps[near])                       # distance to the nearest covered station
    covered = (dist <= step) & (ps[i] - ps[i - 1] <= 2.5 * step) | (dist < 1e-6)
    d = np.interp(st, ps, ph) - z_open
    d_near = ph[near] - np.interp(ps[near], st, z_open)
    fade = 1 - smoothstep(dist / ecfg.get("drive_fade_m", 200.0))
    return np.where(covered, d, d_near * fade), float(covered.mean())


def preview(path, s, x, y, z, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (a, b) = plt.subplots(2, 1, figsize=(10, 8), height_ratios=[2, 1])
    a.plot(x, y, color="#333", lw=2)
    a.scatter([x[0]], [y[0]], color="green", zorder=3, label="start")
    a.scatter([x[-1]], [y[-1]], color="red", zorder=3, label="end")
    a.set_aspect("equal"); a.set_title(f"{title}: plan view (metres, north up)"); a.legend(); a.grid(alpha=.3)
    b.plot(s, z, color="#1f77b4"); b.set_xlabel("distance along section (m)"); b.set_ylabel("height above sea level (m)")
    b.set_title("road height profile"); b.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


if __name__ == "__main__":
    import argparse
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    ap = argparse.ArgumentParser()
    ap.add_argument("section", nargs="?", default="pilot")
    ap.add_argument("--config", default=None, help="course config (default config/course.yaml)")
    a = ap.parse_args()
    build(a.section, a.config)
