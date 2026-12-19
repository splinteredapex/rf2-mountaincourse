"""Real ground colours beside the course, from Sentinel-2, for tinting the ground textures.

    python pipeline/ground_tint.py          -> data/ground_tint.csv

Reads two cloud-free summer Sentinel-2 L2A scenes (surface reflectance, 10 m, AWS open data
bucket sentinel-cogs) and ESA WorldCover 2021 (10 m land cover) within reach_m of the course,
and writes the mean colour of each ground class as sRGB. The Mountain section's grass and shrub
count as moorland. Only the hue and the relative brightness are used: config/materials.yaml sets
each material's final brightness to rFactor 2 levels and takes the colour from here.

Attribution: Contains modified Copernicus Sentinel data 2025. ESA WorldCover 2021 (CC BY 4.0).
"""
import csv
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.windows import from_bounds
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
S2 = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs"
# 16 May 2025, ten days before the TT; cloud pixels are dropped by the scene classification (SCL).
SCENES = ["30/U/VF/2025/5/S2C_30UVF_20250516_0_L2A", "30/U/UF/2025/5/S2C_30UUF_20250516_0_L2A"]
WORLDCOVER = ("https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
              "ESA_WorldCover_10m_2021_v200_N54W006_Map.tif")
CLASSES = {10: "woodland", 20: "scrub", 30: "grass", 40: "field", 50: "built", 60: "bare", 90: "wetland"}
MOUNTAIN = (41000, 55700)          # stations of the Mountain section (data/road_markings.csv)


def srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)


def main(reach_m=250.0, step_m=10.0):
    cl = list(csv.DictReader((ROOT / "data/course_centreline.csv").open()))
    st = np.array([float(r["station_m"]) for r in cl])
    lon = np.array([float(r["lon"]) for r in cl])
    lat = np.array([float(r["lat"]) for r in cl])
    rows = {}
    for scene in SCENES:
        name = scene.split("/")[-1]
        with rasterio.open(f"{S2}/{scene}/B04.tif") as r4:
            crs = r4.crs
            to = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
            x, y = to.transform(lon, lat)
            x0, y0, x1, y1 = x.min() - reach_m, y.min() - reach_m, x.max() + reach_m, y.max() + reach_m
            b = r4.bounds
            x0, y0, x1, y1 = max(x0, b.left), max(y0, b.bottom), min(x1, b.right), min(y1, b.top)
            if x0 >= x1 or y0 >= y1:
                continue
            win = from_bounds(x0, y0, x1, y1, r4.transform).round_offsets().round_lengths()
            tr = r4.window_transform(win)
            bands = [r4.read(1, window=win)]
        for bnd in ("B03", "B02"):
            with rasterio.open(f"{S2}/{scene}/{bnd}.tif") as rb:
                bands.append(rb.read(1, window=win))
        h, w = bands[0].shape
        cols, rws = np.meshgrid(np.arange(w), np.arange(h))
        px, py = rasterio.transform.xy(tr, rws.ravel(), cols.ravel())
        px, py = np.asarray(px), np.asarray(py)
        d, i = cKDTree(np.c_[x, y]).query(np.c_[px, py], distance_upper_bound=reach_m)
        near = np.isfinite(d)
        back = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
        plon, plat = back.transform(px[near], py[near])
        with rasterio.open(WORLDCOVER) as wc:
            lc = np.array([v[0] for v in wc.sample(zip(plon, plat))])
        refl = np.stack([b_.ravel()[near] for b_ in bands[:3]], 1).astype(float)
        refl = refl / 10000.0                     # this bucket has the BOA offset applied already (earthsearch:boa_offset_applied)
        with rasterio.open(f"{S2}/{scene}/SCL.tif") as rs:   # 20 m scene classification
            r_, c_ = rasterio.transform.rowcol(rs.transform, px[near], py[near])
            r_, c_ = np.asarray(r_), np.asarray(c_)
            w2 = rasterio.windows.Window(c_.min(), r_.min(), c_.max() - c_.min() + 1, r_.max() - r_.min() + 1)
            scl = rs.read(1, window=w2)[r_ - r_.min(), c_ - c_.min()]
        ok = np.isin(scl, (4, 5, 7)) & (refl > 0).all(1)
        mountain = (st[i[near]] >= MOUNTAIN[0]) & (st[i[near]] <= MOUNTAIN[1])
        for code, cname in CLASSES.items():
            for mnt in (False, True):
                sel = ok & (lc == code) & (mountain == mnt)
                if sel.sum() < 50:
                    continue
                key = ("moorland_" + cname) if mnt and code in (20, 30, 90, 60) else cname
                rows.setdefault(key, []).append(refl[sel])
        print(f"{name}: {near.sum()} pixels near the course")
    out = ROOT / "data/ground_tint.csv"
    with out.open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["class", "r", "g", "b", "luminance", "pixels"])
        for k in sorted(rows):
            a = np.concatenate(rows[k])
            m = np.median(a, axis=0)
            rgb = srgb(m * 2.2)          # surface reflectance to a sunny-day photo exposure
            lum = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
            wr.writerow([k, *[round(float(c) * 255) for c in rgb], round(float(lum) * 255), len(a)])
            print(f"{k:20s} sRGB {[round(float(c) * 255) for c in rgb]}  n={len(a)}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
