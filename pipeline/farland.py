"""The far land's colours: field pattern, woods, moor, towns, with distance haze baked in (docs/far-view.md).

    python pipeline/farland.py fetch         # once, open internet: Sentinel-2 -> data/far_land_colour.png (committed)
    (pipeline/horizon.py calls tiles() for each build; pipeline/textures.py turns the tiles into DDS maps)

The island beyond the near terrain (pipeline/horizon.py, Horizon_*) was four flat materials: one green for every
field, one for moor, wood, town. The 2023 onboard shows what the rider sees from the Mountain and over the hedges:
fields of different greens parted by dark hedge and bank lines, olive-tan moor, dark plantations, pale towns, and
all of it paler and bluer with distance (docs/far-view.md has the measurements). Each Horizon tile now carries its
own colour map, drawn here from data:

  field outlines     OpenStreetMap via Overture land use: 12,517 meadows, 785 farmland parcels (SEEN: mapped)
  field colours      the mean Sentinel-2 colour inside each parcel, 16 May 2025 (SEEN: measured from orbit)
  moor, heath, grass the Sentinel-2 colour at 20 m, with our own grain on top (SEEN)
  woods              canopy-height data where it reaches (over 5 m), mapped woodland elsewhere; coloured from
                     Sentinel-2 and darkened under tall canopy (SEEN)
  hedges             canopy-height data 1.5 m and taller along narrow lines, and mapped hedges (SEEN); every other
                     parcel edge is drawn as a fainter bank line (ESTIMATED: Manx fields are parted by sod banks)
  buildings, roads   mapped footprints as roof and wall flecks, mapped roads as grey lines (SEEN: mapped;
                     roof colours ESTIMATED)
  haze               every texel mixed towards the horizon colour by its distance from the course
                     (ESTIMATED fit to the 2023 film; the game's own haze comes on top: check in the game)

Sentinel-2 is used as measurements (colour statistics per parcel and per 20 m cell), as data/ground_tint.csv already
is; no image is copied into the track. Attribution: Contains modified Copernicus Sentinel data 2025.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
COLOUR = ROOT / "data/far_land_colour.png"
BOUNDS = (213000.0, 463000.0, 252000.0, 506000.0)      # EPSG:27700 west, south, east, north: the whole island
RES = 20.0
S2 = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs"
SCENES = ["30/U/VF/2025/5/S2C_30UVF_20250516_0_L2A", "30/U/UF/2025/5/S2C_30UUF_20250516_0_L2A"]     # as ground_tint.py

DEFAULTS = dict(
    enabled=True,
    tile_m=4200.0,               # one colour map per tile; a multiple of horizon.cell_m
    px_near=2048, px_mid=1024, px_far=512,      # map size by the tile's distance from the course
    near_m=3000.0, far_m=11000.0,
    hedge_rgb=[52, 66, 40], bank_rgb=[60, 72, 44], bank_strength=0.85, bank_width_m=7.0,   # wider than the bank: seen side-on from the road its height shows, not its width
    road_rgb=[96, 97, 98], roof_rgbs=[[92, 96, 104], [112, 112, 110], [128, 100, 92], [170, 168, 160]],
    wall_rgb=[206, 202, 190],
    wood_dark=0.72,              # canopy over 12 m is this much darker than the Sentinel colour (shade between crowns)
    grain=0.07,                  # our own noise on top, share of the colour
    # aerial perspective, fitted to the 2023 film (docs/far-view.md): mix = strength * (1 - exp(-d / length_m))
    haze_rgb=[138, 156, 174], haze_length_m=7000.0, haze_strength=1.0, haze_max=0.85,
    haze_from_m=1200.0,          # no haze nearer the course than this: the near terrain (to 1.5 km) carries none, so the join does not show
    sea_rgb=[64, 100, 132], sea_px=1024, sea_haze_max=0.6, sea_shallow=0.5,
    lum_match=True,              # scale so the median grass texel equals the near terrain's grass (materials.yaml grass_terrain)
)


def srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)


def fetch():
    """Sentinel-2 surface reflectance (red, green, blue), both scenes, warped to the British grid at 20 m."""
    import rasterio
    from rasterio.warp import reproject, Resampling
    from rasterio.transform import from_origin
    from PIL import Image
    w, s, e, n = BOUNDS
    W, H = int((e - w) / RES), int((n - s) / RES)
    dst_t = from_origin(w, n, RES, RES)
    acc = np.zeros((3, H, W), np.float32)
    cnt = np.zeros((H, W), np.float32)
    for scene in SCENES:
        bands = []
        for b in ("B04", "B03", "B02"):
            with rasterio.open(f"{S2}/{scene}/{b}.tif") as src:
                out = np.zeros((H, W), np.float32)
                reproject(rasterio.band(src, 1), out, dst_transform=dst_t, dst_crs="EPSG:27700",
                          resampling=Resampling.average, src_nodata=0, dst_nodata=0)
                bands.append(out)
            print(f"  {scene.split('/')[-1]} {b}", flush=True)
        with rasterio.open(f"{S2}/{scene}/SCL.tif") as src:
            scl = np.zeros((H, W), np.uint8)
            reproject(rasterio.band(src, 1), scl, dst_transform=dst_t, dst_crs="EPSG:27700", resampling=Resampling.nearest)
        ok = np.isin(scl, (4, 5, 6, 7, 11)) & (bands[0] > 0)       # vegetation, bare, water, unclassified, snow (bright sand)
        for k in range(3):
            acc[k] += np.where(ok, bands[k], 0)
        cnt += ok
    refl = acc / np.maximum(cnt, 1) / 10000.0
    rgb = srgb(refl * 2.2)                       # the exposure ground_tint.py uses
    img = (np.moveaxis(rgb, 0, -1) * 255).round().astype(np.uint8)
    img[cnt == 0] = 0
    Image.fromarray(img).save(COLOUR, optimize=True)
    COLOUR.with_suffix(".json").write_text(json.dumps({
        "bounds_epsg27700": BOUNDS, "res_m": RES, "scenes": SCENES, "exposure": "sRGB(reflectance x 2.2)",
        "no_data": "0,0,0 (cloud, shadow or outside the scenes)",
        "attribution": "Contains modified Copernicus Sentinel data 2025"}, indent=1))
    print(f"wrote {COLOUR} {img.shape}, {100 * float((cnt == 0).mean()):.1f} % without data")



FIELD_CLASSES = {"meadow", "farmland", "grass", "orchard", "farmyard", "fairway", "pitch", "green"}
ROAD_CLASSES = {"trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street"}


def grass_target():
    """The near terrain's grass colour (config/materials.yaml grass_terrain), sRGB 0..1: the far land is scaled to it."""
    import yaml
    import textures as tx
    cfg = yaml.safe_load((ROOT / "config/materials.yaml").read_text())
    return np.asarray(tx.target_colour(cfg["materials"]["grass_terrain"], tx.ground_tints(), cfg["settings"].get("green_grade")), float)


def _hash(a, seed=0):
    h = (np.asarray(a, np.int64) * 2654435761 + seed * 40503) % 1000003
    return h / 1000003.0


class Land:
    """The island's colour data, read once: Sentinel-2 grid, field parcels and their mean colours, lines, roofs."""

    def __init__(self, c, root=ROOT):
        import shapely
        from PIL import Image
        from rasterio import features
        from rasterio.transform import from_origin
        from scipy.ndimage import distance_transform_edt
        import scenery as sc
        self.c = c
        img = np.asarray(Image.open(COLOUR).convert("RGB"), np.float32) / 255.0
        bad = img.sum(2) == 0
        if bad.any():                                   # cloud holes: the nearest measured cell
            idx = distance_transform_edt(bad, return_distances=False, return_indices=True)
            img = img[idx[0], idx[1]]
        self.img = img
        w, s, e, n = BOUNDS
        self.t20 = from_origin(w, n, RES, RES)
        area = shapely.box(w, s, e, n)
        fields = [g for r, g in sc.load(root / "data/raw/iom_land_use.parquet", area, lambda r: r.get("class") in FIELD_CLASSES)
                  if g.geom_type in ("Polygon", "MultiPolygon") and g.area > 400]
        self.fields = fields
        ids = features.rasterize([(g, k + 1) for k, g in enumerate(fields)], out_shape=img.shape[:2], transform=self.t20,
                                 fill=0, dtype="int32")
        nfl = len(fields) + 1
        cnt = np.bincount(ids.ravel(), minlength=nfl).astype(float)
        mean = np.stack([np.bincount(ids.ravel(), img[..., k].ravel(), minlength=nfl) for k in range(3)], 1) / np.maximum(cnt, 1)[:, None]
        for k in np.where(cnt[1:] == 0)[0]:             # parcels thinner than a 20 m cell: the colour at their middle
            p = fields[k].representative_point()
            mean[k + 1] = img[min(int((n - p.y) / RES), img.shape[0] - 1), min(int((p.x - w) / RES), img.shape[1] - 1)]
        self.field_mean = mean
        inside = ids > 0
        g_now = np.median(img[inside], axis=0)
        self.gain = grass_target() / g_now if c["lum_match"] else np.ones(3)
        self.stats = {"field_parcels": len(fields), "sentinel_grass_rgb": [int(round(v * 255)) for v in g_now],
                      "grass_target_rgb": [int(round(v * 255)) for v in grass_target()]}
        self.tree = shapely.STRtree(fields)
        infra = sc.load(root / "data/raw/iom_infrastructure.parquet", area, lambda r: r.get("class") in ("hedge", "wall"))
        self.hedges = [g for r, g in infra if r["class"] == "hedge"]
        self.walls = [g for r, g in infra if r["class"] == "wall"]
        self.rows = [g for r, g in sc.load(root / "data/raw/iom_land.parquet", area, lambda r: r.get("class") == "tree_row")]
        self.roads = [g for r, g in sc.load(root / "data/raw/iom_segments.parquet", area,
                                            lambda r: r.get("subtype") == "road" and r.get("class") in ROAD_CLASSES)]
        self.bld = [g for r, g in sc.load(root / "data/raw/iom_building.parquet", area, lambda r: not r.get("is_underground"))
                    if not g.is_empty and g.area >= 20]
        self.trees = {k: shapely.STRtree(v) for k, v in (("hedges", self.hedges), ("walls", self.walls), ("rows", self.rows),
                                                          ("roads", self.roads), ("bld", self.bld)) if v}
        self.lists = {"hedges": self.hedges, "walls": self.walls, "rows": self.rows, "roads": self.roads, "bld": self.bld}
        self.stats.update(mapped_hedges=len(self.hedges), mapped_walls=len(self.walls), far_roofs=len(self.bld))
        self.canopy = root / "data/raw/canopy_height.tif"

    def near(self, key, box):
        t = self.trees.get(key)
        return [] if t is None else [self.lists[key][k] for k in t.query(box)]

    def tile(self, i, j, tile_m, px, dist):
        """(px, px, 3) sRGB 0..1 for tile (i, j): row 0 is the north edge."""
        import shapely
        from rasterio import features
        from rasterio.transform import from_origin
        from scipy.ndimage import map_coordinates, binary_dilation, zoom, gaussian_filter, maximum_filter
        c = self.c
        w, s = i * tile_m, j * tile_m
        res = tile_m / px
        box = shapely.box(w, s, w + tile_m, s + tile_m)
        tr = from_origin(w, s + tile_m, res, res)
        xs = w + (np.arange(px) + 0.5) * res
        ys = s + tile_m - (np.arange(px) + 0.5) * res
        col = (xs - BOUNDS[0]) / RES - 0.5
        row = (BOUNDS[3] - ys) / RES - 0.5
        R, Cc = np.meshgrid(row, col, indexing="ij")
        base = np.stack([map_coordinates(self.img[..., k], [R, Cc], order=1, mode="nearest") for k in range(3)], -1)
        # ---- fields: each parcel in its own measured colour, with a little of the 20 m colour left in
        idx = self.tree.query(box)
        ids = np.zeros((px, px), np.int32)
        if len(idx):
            ids = features.rasterize([(self.fields[k], int(k) + 1) for k in idx], out_shape=(px, px), transform=tr, fill=0, dtype="int32")
        C = np.where((ids > 0)[..., None], 0.75 * self.field_mean[ids] + 0.25 * base, base) * self.gain
        jf = c.get("june_fields_t138") or {}
        if jf.get("enabled", False) and (ids > 0).any():      # T-138: May's bare and yellow parcels into June's range
            C = np.where((ids > 0)[..., None], june_fields(C, jf), C)

        def lines(geoms, width_m):
            if not geoms:
                return np.zeros((px, px), bool)
            m = features.rasterize([(g, 1) for g in geoms], out_shape=(px, px), transform=tr, fill=0, dtype="uint8", all_touched=True) > 0
            extra = int(round(width_m / res / 2 - 0.5))
            return binary_dilation(m, iterations=extra) if extra > 0 else m

        def mix(mask, rgb, k):
            a = (np.asarray(mask, float) * k)[..., None]
            return C * (1 - a) + np.asarray(rgb, float) / 255.0 * a

        # ---- parcel edges: a sod bank or low hedge round every field (ESTIMATED where no hedge is measured or mapped)
        if len(idx):
            C = mix(lines([self.fields[k].boundary for k in idx], float(c["bank_width_m"])), c["bank_rgb"], c["bank_strength"])
        C = mix(lines(self.near("walls", box), 2.0), [112, 108, 100], 0.45)
        # ---- hedges, tree lines and woods: canopy-height data where it reaches, mapped hedges and tree rows elsewhere
        h = np.zeros((px, px), np.float32)
        if self.canopy.exists():
            import rasterio
            from rasterio.windows import from_bounds
            with rasterio.open(self.canopy) as ds:
                b = ds.bounds
                x0, y0, x1, y1 = max(w, b.left), max(s, b.bottom), min(w + tile_m, b.right), min(s + tile_m, b.top)
                if x1 - x0 > res and y1 - y0 > res:
                    c0, c1 = int(round((x0 - w) / res)), int(round((x1 - w) / res))
                    r0, r1 = int(round((s + tile_m - y1) / res)), int(round((s + tile_m - y0) / res))
                    if c1 > c0 and r1 > r0:
                        full = ds.read(1, window=from_bounds(x0, y0, x1, y1, ds.transform))
                        k_ = int(np.ceil(res / ds.res[0]))           # the tallest in each texel, so a hedge 3 m wide survives
                        if k_ > 1:
                            full = maximum_filter(full, size=k_)
                        rr = np.minimum(((np.arange(r1 - r0) + 0.5) * full.shape[0] / (r1 - r0)).astype(int), full.shape[0] - 1)
                        cc = np.minimum(((np.arange(c1 - c0) + 0.5) * full.shape[1] / (c1 - c0)).astype(int), full.shape[1] - 1)
                        h[r0:r1, c0:c1] = full[np.ix_(rr, cc)]
        mapped = lines(self.near("hedges", box) + self.near("rows", box), 4.0)
        h = np.maximum(h, np.where(mapped, 3.0, 0.0))
        tall = h >= 1.5
        k_h = np.clip((h - 1.5) / 10.0, 0, 1)
        C = np.where(tall[..., None], C * (c["wood_dark"] ** k_h)[..., None], C)
        C = mix(tall, c["hedge_rgb"], 0.45)
        # ---- roads, roofs, walls of houses
        C = mix(lines(self.near("roads", box), 5.0), c["road_rgb"], 0.75)
        bl = self.near("bld", box)
        if bl:
            roofs = c["roof_rgbs"]
            rid = features.rasterize([(g, 1 + int(_hash(int(g.bounds[0]) * 7 + int(g.bounds[1]), 5) * len(roofs))) for g in bl],
                                     out_shape=(px, px), transform=tr, fill=0, dtype="uint8", all_touched=res > 3)
            wall = (np.roll(rid, 1, axis=0) > 0) & (rid == 0)           # the lit wall, one texel south of each roof
            wall[0] = False
            C = mix(wall, c["wall_rgb"], 0.8)
            for k, rgb in enumerate(roofs):
                C = mix(rid == k + 1, rgb, 0.9)
        # ---- our own grain: fine speckle and a 30 m mottling, so no parcel is a flat fill
        rng = np.random.default_rng(i * 7919 + j * 104729)
        g1 = gaussian_filter(rng.normal(size=(px, px)), 0.7)
        g2 = gaussian_filter(rng.normal(size=(px, px)), 30.0 / res / 2.5)
        C = C * (1 + c["grain"] * (g1 / g1.std() * 0.6 + g2 / g2.std() * 0.8))[..., None]
        # ---- aerial perspective: paler and bluer with distance from the course
        n_ = max(px // 16, 2)
        gx = w + (np.arange(n_) + 0.5) * tile_m / n_
        gy = s + tile_m - (np.arange(n_) + 0.5) * tile_m / n_
        GX, GY = np.meshgrid(gx, gy)
        d = zoom(dist(GX, GY), px / n_, order=1)
        f = haze_share(c, d)[..., None]
        C = C * (1 - f) + np.asarray(c["haze_rgb"], float) / 255.0 * f
        return np.clip(C, 0, 1)

    def sea(self, x0, y0, size_m, px, dist):
        """The sea sheet's colour map: our sea colour (the 2023 film's blue, scaled to our ground level: ESTIMATED),
        lighter over the shallows that Sentinel-2 shows (Ramsey Bay, the Point of Ayre banks: SEEN), fading towards
        the horizon colour with distance from the course."""
        from scipy.ndimage import map_coordinates, gaussian_filter
        c = self.c
        xs = x0 + (np.arange(px) + 0.5) * size_m / px
        ys = y0 + size_m - (np.arange(px) + 0.5) * size_m / px
        R, Cc = np.meshgrid((BOUNDS[3] - ys) / RES - 0.5, (xs - BOUNDS[0]) / RES - 0.5, indexing="ij")
        s2 = np.stack([map_coordinates(self.img[..., k], [R, Cc], order=1, mode="nearest") for k in range(3)], -1)
        lum = s2 @ np.array([0.2126, 0.7152, 0.0722])
        deep = np.percentile(lum, 20)
        shallow = gaussian_filter(np.clip((lum - deep) / max(deep, 1e-3), 0, 1.5), 1.0)[..., None]
        C = np.asarray(c["sea_rgb"], float) / 255.0 * (1 + c["sea_shallow"] * shallow * np.array([0.9, 1.1, 0.8]))
        GX, GY = np.meshgrid(xs[::8], ys[::8])
        from scipy.ndimage import zoom
        f = np.minimum(haze_share(c, zoom(dist(GX, GY), 8, order=1)), c["sea_haze_max"])[..., None]
        return np.clip(C * (1 - f) + np.asarray(c["haze_rgb"], float) / 255.0 * f, 0, 1)


def mountain_distance(c, dist, lap_xy, lap_st):
    """horizon.far_land.mountain_haze (T-052, 18 Dec 2026): the distance the far land's haze is reckoned from, as
    f(e, n) -> metres. The haze was baked by distance from the nearest point of the course, but the far land is seen
    mostly from the Mountain, and a field 5 km from Windy Corner may lie 1.5 km from the course at Crosby: it was baked
    near-clear and read dark and green from the Mountain. SEEN: Chris's 0.36.0 stills at about 53.0 and 53.9 km
    (c032_006, c032_016): the valley 3-5 km off 96-118, 118-136, 97-106 (hue 96-124) and the hill beyond it 103, 134, 123
    (hue 158), where the 2023 film has 132, 143, 112 (hue 79) at 3 km and 136, 150, 162 (hue 208) at 5 km. Now the
    larger of the distance from the course and k x the distance from the Mountain road (from_m to to_m of the lap).
    ESTIMATED: k and the stretch. Riders in the lowlands see a little more haze on land 1.5-4 km off (it is mostly
    hidden there by hedges and trees). None when off."""
    mh = c.get("mountain_haze") or {}
    if not mh.get("enabled", False):
        return None
    from scipy.spatial import cKDTree
    a, b = (float(v) for v in mh.get("stretch_m", [44000.0, 56200.0]))
    k = float(mh.get("k", 0.85))
    lap_xy, lap_st = np.asarray(lap_xy, float), np.asarray(lap_st, float)
    t_all = cKDTree(lap_xy[::2])
    t_m = cKDTree(lap_xy[(lap_st >= a) & (lap_st <= b)])

    def f(e, n):
        pts = np.c_[np.ravel(e), np.ravel(n)]
        return np.maximum(t_all.query(pts)[0], k * t_m.query(pts)[0]).reshape(np.shape(e))
    return f


def _rgb_hsv(x):
    """(..., 3) RGB 0..1 -> hue in degrees (0..360), saturation, value (HSV)."""
    x = np.clip(np.asarray(x, float), 0, 1)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    v = x.max(-1)
    d = v - x.min(-1)
    s = np.where(v > 0, d / np.maximum(v, 1e-12), 0.0)
    dd = np.maximum(d, 1e-12)
    h = np.where(v == r, (g - b) / dd % 6, np.where(v == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60.0
    return np.where(d > 0, h, 0.0), s, v


def _hsv_rgb(h, s, v):
    h = (np.asarray(h, float) % 360) / 60.0
    c = v * s
    x = c * (1 - np.abs(h % 2 - 1))
    z = np.zeros_like(c)
    k = np.floor(h).astype(int) % 6
    r = np.choose(k, [c, x, z, z, x, c])
    g = np.choose(k, [x, c, c, x, z, z])
    b = np.choose(k, [z, z, x, c, c, x])
    return np.stack([r, g, b], -1) + (v - c)[..., None]


def june_fields(rgb, jf):
    """horizon.far_land.june_fields_t138 (T-138, 20 Dec 2026): a field parcel's colour (sRGB 0..1, after the grass gain)
    brought into the range the June race films show. The colours are measured on 16 May 2025 (Sentinel-2), when 14 %
    of the mapped field area (37.7 of 275 km2) was bare soil, a crop in flower or a cut sward: hue under 55 degrees,
    brown to orange-yellow (MEASURED: the parcel means; the hue-under-40 group's median 133, 113, 84). The 2023 onboard
    (June) shows no such field from the Mountain or the lowland roads: green pasture (hue 64-100, saturation about 0.4:
    Gooseneck 867 s 135, 140, 83) and straw (rough grazing at 41,100 m, 866.7 s: hue 50, saturation 0.27-0.31) (SEEN,
    docs/far-view.md). Here hue under hue_knee is pressed into hue_floor..hue_knee (order kept: a browner field stays the
    strawiest), saturation is capped from straw_sat at the floor to free_sat at the knee, and the lightness over
    value_ref is kept to value_k of itself (bare soil is brighter than any sward). Every hue at or over the knee is
    unchanged and darker fields keep their lightness, so the patchwork of light and dark fields stays: a bare field
    becomes a pale sage field, as a cut silage field reads from the Mountain. HSV 60 is pure yellow: a first try with the
    floor at 50 and the knee at 66 (saturation 0.28-0.45) drew the 52,839 field lime-yellow in the offline render
    (work/far_colours, private), so the floor sits above yellow. ESTIMATED: the four numbers."""
    h, s, v = _rgb_hsv(rgb)
    h = np.where(h > 300.0, 0.0, h)                    # reds past magenta count as the warmest
    knee, floor = float(jf.get("hue_knee", 76.0)), float(jf.get("hue_floor", 62.0))
    warm = h < knee
    h2 = np.where(warm, floor + (knee - floor) * np.clip(h / knee, 0, 1), h)
    w = np.clip((knee - h2) / max(knee - floor, 1e-6), 0, 1)
    cap = float(jf.get("straw_sat", 0.22)) * w + float(jf.get("free_sat", 0.38)) * (1 - w)
    s2 = np.where(warm, np.minimum(s, cap), s)
    # lightness: bare soil and flowering crops are brighter than any June sward (the 52,839 field drew 35 levels over
    # its neighbours in green, render after the first two steps): the part over value_ref is kept to value_k, fully
    # for hues 15 degrees or more under the knee, eased to nothing at the knee; darker fields keep their lightness
    t = np.clip((knee - h) / 15.0, 0, 1)
    vr, vk = float(jf.get("value_ref", 0.40)), float(jf.get("value_k", 0.4))
    v2 = v - t * np.maximum(v - vr, 0.0) * (1 - vk)
    return np.where(warm[..., None], _hsv_rgb(h2, s2, v2), rgb)


def haze_share(c, d):
    """Share of the horizon colour at distance d (m) from the course."""
    d = np.maximum(np.asarray(d, float) - c["haze_from_m"], 0.0)
    return np.minimum(c["haze_strength"] * (1 - np.exp(-d / c["haze_length_m"])), c["haze_max"])


def tiles(cfg, keys, tile_m, dist, out_dir, sea=None, haze_dist=None):
    """Write out_dir/far_land_<i>_<j>.png for each tile; returns ({material: pixels}, stats). haze_dist: the distance the
    land's haze is reckoned from (horizon.far_land.mountain_haze), default dist (the course); map sizes go by dist."""
    from PIL import Image
    c = {**DEFAULTS, **(cfg or {})}
    import texbudget                     # texture budget tier 2 (config/materials.yaml texture_budget.far_land): px_near
    over = texbudget.load()["settings"].get("far_land_px_near")
    if over:
        c["px_near"] = int(over)
    land = Land(c)
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in out_dir.glob("far_land_*.png"):
        f.unlink()
    sizes = {}
    for i, j in keys:
        gx, gy = np.meshgrid(i * tile_m + np.linspace(0, tile_m, 8), j * tile_m + np.linspace(0, tile_m, 8))
        dmin = float(dist(gx, gy).min())
        px = int(c["px_near"] if dmin < c["near_m"] else c["px_mid"] if dmin < c["far_m"] else c["px_far"])
        name = f"far_land_{i}_{j}"
        Image.fromarray((land.tile(i, j, tile_m, px, haze_dist or dist) * 255).round().astype(np.uint8)).save(out_dir / f"{name}.png")
        sizes[name] = px
    meta_sea = None
    if sea:                                              # (west, south, size m) of the sea sheet
        Image.fromarray((land.sea(*sea, int(c["sea_px"]), dist) * 255).round().astype(np.uint8)).save(out_dir / "far_land_sea.png")
        meta_sea = sea[2]
    (out_dir / "tiles.json").write_text(json.dumps({"tile_m": tile_m, "sea_m": meta_sea, "sizes": sizes}))
    mb = sum(p * p * 4 / 3 for p in sizes.values()) / 2 ** 20                  # DXT5 with mips (the alpha is the reflection level)
    land.stats.update(far_land_tiles=len(sizes), far_land_texture_mb=round(mb, 1),
                      far_land_sizes={str(k): int(sum(1 for v in sizes.values() if v == k)) for k in sorted(set(sizes.values()))})
    return sizes, land.stats


def treeline(rng=None, w=2048, h=512, length_m=48.0):
    """far_treeline atlas, RGBA 0..1. Upper half (v 0.5..1): a line of crowns seen from the side, seamless along u,
    solid up to 36 % of its height and ragged above, for the edges of the far woods and hedge lines and the tufts
    standing on the canopy. Lower half (v 0..0.5): solid foliage, length_m x length_m / 2, for the lid and the flanks. Light and greyish on purpose:
    vertex colour darkens it for the nearer woods (pipeline/horizon.py), since a vertex colour cannot lighten."""
    from scipy.ndimage import gaussian_filter
    rng = rng or np.random.default_rng(31)
    hh = h // 2
    x = np.arange(w)
    top = np.zeros(w)
    shade = np.zeros((hh, w))
    yy = np.arange(hh)[:, None] / hh                      # 0 at the foot of the strip, 1 at its top
    n_cr = 46
    for k in range(n_cr):                                 # overlapping crowns: domes of different width and height
        cx = (k + rng.uniform(-0.4, 0.4)) * w / n_cr
        rad = rng.uniform(0.7, 2.2) * w / n_cr
        ht = rng.uniform(0.5, 1.0) * (0.55 + 0.45 * rng.random())
        dx = np.minimum(np.abs(x - cx), w - np.abs(x - cx)) / rad
        dome = 0.36 + (ht - 0.36 + 0.02) * np.sqrt(np.clip(1 - dx ** 2, 0, 1))
        dome = np.where(dx < 1, dome, 0)
        top = np.maximum(top, dome)
        lit = np.clip(1 - ((yy - (dome[None, :] - 0.12)) / 0.2) ** 2, 0, 1) * (dx[None, :] < 1)
        shade = np.maximum(shade, lit * rng.uniform(0.6, 1.0))
    rag = gaussian_filter(rng.normal(size=(hh, w)), (1.2, 2.0), mode="wrap")
    rag = rag / rag.std()
    alpha_s = ((yy < top[None, :] - 0.035 * (1 + rag)) | (yy < 0.36)).astype(float)
    dark, light = np.array([70, 88, 62]) / 255.0, np.array([118, 138, 96]) / 255.0
    tone = np.clip(0.25 + 0.55 * shade + 0.2 * yy + 0.12 * rag, 0, 1)[..., None]
    strip = dark * (1 - tone) + light * tone
    px_m = np.array([hh / (length_m / 2), w / length_m])     # texels a metre, down and along: the lower half is not square
    blot = gaussian_filter(rng.normal(size=(hh, w)), tuple(1.5 * px_m / 2.5), mode="wrap")       # boughs about 1.5 m across
    fine = gaussian_filter(rng.normal(size=(hh, w)), tuple(0.35 * px_m / 2.5), mode="wrap")
    tone2 = np.clip(0.55 + 0.28 * blot / blot.std() + 0.14 * fine / fine.std(), 0, 1)[..., None]
    topv = dark * (1 - tone2) + light * tone2
    rgba = np.zeros((h, w, 4))
    rgba[:hh, :, :3] = strip[::-1]                        # row 0 = v 1 = the top of the strip
    rgba[:hh, :, 3] = alpha_s[::-1]
    rgba[hh:, :, :3] = topv
    rgba[hh:, :, 3] = 1.0
    return rgba, length_m


TREELINE_MEAN = np.array([94, 113, 79]) / 255.0           # about the atlas's mean colour: what vertex colour 1 shows


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "fetch":
        fetch()
