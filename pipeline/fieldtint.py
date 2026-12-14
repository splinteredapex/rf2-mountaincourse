"""Field by field colour for the near terrain (capture review 0.19.2 WP7, "flat fields"; docs/far-view.md "Not done").

The near terrain (the road to far_terrain.max_distance_m, build_track.py) drew every field in one material, `field` or
`grass_terrain`, so over a hedge the fields were one smooth saturated green (FIELDS on 32 captures: 13-17 km, Sulby,
Ballaugh). The 2023 and 2025 onboards show June fields of different greens side by side: grazed pasture darker and
greener, silage cut pale and yellow-green, hay meadows still standing tawny (Ballahutchin 2023 119.3 s, Cronk-y-Voddy
358 s), each one field wide and edged by its hedge or bank.

Here each mapped field parcel (Overture land use, as farland.py) takes a vertex-colour multiplier:
  measured   the parcel's mean Sentinel-2 colour (16 May 2025, data/far_land_colour.png) against the median parcel,
             `measured` of the way (SEEN: measured from orbit, three weeks before race week)
  state      a June state picked per parcel by its own hash: grazed, cut for silage, standing hay (ESTIMATED shares and
             colours, set against the 2023 onboard's fields at 4.6, 16.8 and 30.5 km)
  desat      green taken down by this share against red, so the near fields are less saturated (WP7 fix 2)
Ground outside any parcel keeps `desat` only. The multiplier's mean is about 1 (the material's vcol drift is 0.9), and
it is clipped so the vertex colour never needs to exceed 1.

Settings: config/materials.yaml `field_parcels` (enabled: false = as 0.19.2). The parcel map is cut to the build's
area once (rasterised at `cell_m`), then each vertex looks up its parcel.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = [None]                  # (east, north) BNG of the build's local origin; set by build_track
BOX = [None]                     # (west, south, east, north) BNG the near terrain can reach; set by build_track
_CACHE: dict = {}


@lru_cache(maxsize=1)
def settings():
    p = ROOT / "config/materials.yaml"
    if not p.exists():
        return {}
    return (yaml.safe_load(p.read_text(encoding="utf-8")).get("field_parcels") or {})


def _hash(a):
    a = (np.asarray(a, np.int64) * 2654435761 + 97) % 4294967296
    a = (a ^ (a >> 13)) * 1274126177 % 4294967296
    return (a % 100003) / 100003.0


def _grid(x0, y0, x1, y1, cell):
    """Parcel id raster over the box and each parcel's multiplier (index 0 = no parcel)."""
    import shapely
    from PIL import Image
    from rasterio import features
    from rasterio.transform import from_origin
    import farland
    import scenery as sc
    st = settings()
    area = shapely.box(x0, y0, x1, y1)
    fields = [g for r, g in sc.load(ROOT / "data/raw/iom_land_use.parquet", area, lambda r: r.get("class") in farland.FIELD_CLASSES)
              if g.geom_type in ("Polygon", "MultiPolygon") and g.area > 400]
    w, h = int(np.ceil((x1 - x0) / cell)), int(np.ceil((y1 - y0) / cell))
    tr = from_origin(x0, y1, cell, cell)
    ids = features.rasterize([(g, k + 1) for k, g in enumerate(fields)], out_shape=(h, w), transform=tr, fill=0,
                             dtype="int32") if fields else np.zeros((h, w), np.int32)
    mul = np.ones((len(fields) + 1, 3))
    if fields:
        img = np.asarray(Image.open(farland.COLOUR).convert("RGB"), np.float32) / 255.0
        W, S, E, N = farland.BOUNDS
        mean = np.zeros((len(fields), 3))
        for k, g in enumerate(fields):
            p = g.representative_point()
            # the parcel's mean over its 20 m cells (a few cells about its middle point for small parcels)
            gx0, gy0, gx1, gy1 = g.bounds
            c0, c1 = int((gx0 - W) / 20.0), int(np.ceil((gx1 - W) / 20.0))
            r0, r1 = int((N - gy1) / 20.0), int(np.ceil((N - gy0) / 20.0))
            sub = img[max(r0, 0):max(r1, r0 + 1), max(c0, 0):max(c1, c0 + 1)].reshape(-1, 3)
            xs = W + (np.arange(max(c0, 0), max(c1, c0 + 1)) + 0.5) * 20.0
            ys = N - (np.arange(max(r0, 0), max(r1, r0 + 1)) + 0.5) * 20.0
            X, Y = np.meshgrid(xs, ys)
            inside = shapely.contains_xy(g, X.ravel(), Y.ravel())
            good = inside & (sub.sum(1) > 0)
            if good.any():
                mean[k] = sub[good].mean(0)
            else:
                mean[k] = img[min(int((N - p.y) / 20.0), img.shape[0] - 1), min(int((p.x - W) / 20.0), img.shape[1] - 1)]
        ok = mean.sum(1) > 0
        med = np.median(mean[ok], axis=0) if ok.any() else np.ones(3)
        rel = np.where(ok[:, None], mean / np.maximum(med, 1e-3), 1.0)
        m_ = float(st.get("measured", 0.6))
        meas = 1.0 + m_ * (np.clip(rel, 0.6, 1.5) - 1.0)
        states = st.get("states") or {}
        names = list(states)
        shares = np.array([float(states[n_]["share"]) for n_ in names]) if names else np.zeros(0)
        cum = np.cumsum(shares / max(shares.sum(), 1e-9)) if names else np.zeros(0)
        hsh = _hash(np.array([int(g.representative_point().x) * 7 + int(g.representative_point().y) for g in fields]))
        smul = np.ones((len(fields), 3))
        for k in range(len(fields)):
            if names:
                j = int(np.searchsorted(cum, hsh[k]).clip(0, len(names) - 1))
                smul[k] = np.asarray(states[names[j]]["rgb"], float)
        mul[1:] = meas * smul
    return ids, mul, tr


def tint(xy_local):
    """(N,2) local metres -> (N,3) multipliers, or None when off. Vertex colours: multiply into the material's own."""
    st = settings()
    if not st.get("enabled", False) or ORIGIN[0] is None or not len(xy_local):
        return None
    e0, n0 = ORIGIN[0]
    xy = np.asarray(xy_local, float) + np.array([e0, n0])
    cell = float(st.get("cell_m", 8.0))
    key = (round(e0, 1), round(n0, 1))
    box = _CACHE.get(key)
    if box is None:
        if BOX[0] is not None:
            w, s_, e, n = BOX[0]
        else:
            (w, s_), (e, n) = xy.min(0) - 2500.0, xy.max(0) + 2500.0
        ids, mul, tr = _grid(w, s_, e, n, cell)
        box = (np.array([w, s_]), np.array([e, n]), ids, mul)
        _CACHE[key] = box
    b0, b1, ids, mul = box
    col = ((xy[:, 0] - b0[0]) / cell).astype(int).clip(0, ids.shape[1] - 1)
    row = ((b1[1] - xy[:, 1]) / cell).astype(int).clip(0, ids.shape[0] - 1)
    m = mul[ids[row, col]]
    d = float(st.get("desat", 0.0))
    m = m * np.array([1.0, 1.0 - d, 1.0 - d * 0.5])
    return np.clip(m, 0.6, float(st.get("max", 1.1)))
