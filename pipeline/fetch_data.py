"""Download the open source data into data/raw/ (not kept in git).

    python pipeline/fetch_data.py

Roads    : Overture Maps transportation segments for the Isle of Man. Derived from
           OpenStreetMap, licence ODbL 1.0. (c) OpenStreetMap contributors, Overture Maps Foundation.
Elevation: Copernicus DEM GLO-30 tile N54 W005, 30 m. (c) DLR e.V. 2010-2014 and (c) Airbus Defence
           and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA.
"""
from pathlib import Path
import urllib.request
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.fs as pafs
import pyarrow.parquet as pq

RAW = Path(__file__).resolve().parents[1] / "data/raw"
OVERTURE_RELEASE = "2026-11-18.0"
BBOX = (-4.85, 54.04, -4.30, 54.42)  # lon min, lat min, lon max, lat max: the whole island
DEM = "Copernicus_DSM_COG_10_N54_00_W005_00_DEM"


def roads():
    fs = pafs.S3FileSystem(anonymous=True, region="us-west-2")
    d = ds.dataset(f"overturemaps-us-west-2/release/{OVERTURE_RELEASE}/theme=transportation/type=segment/",
                   filesystem=fs, format="parquet")
    x0, y0, x1, y1 = BBOX
    f = ((pc.field("bbox", "xmin") < x1) & (pc.field("bbox", "xmax") > x0)
         & (pc.field("bbox", "ymin") < y1) & (pc.field("bbox", "ymax") > y0))
    t = d.to_table(filter=f)
    pq.write_table(t, RAW / "iom_segments.parquet")
    print(f"roads: {t.num_rows} segments")


# Scenery layers (all OSM-derived via Overture except land_cover, which is ESA WorldCover, CC BY 4.0, and
# places, which mixes OSM with Meta / Microsoft / Foursquare POIs under CDLA-Permissive-2.0).
SCENERY = [("buildings", "building"), ("base", "land_use"), ("base", "land_cover"), ("base", "water"),
           ("base", "infrastructure"), ("base", "land"), ("places", "place"),
           ("divisions", "division")]   # village and town names with their Manx names (road signs)


def scenery():
    fs = pafs.S3FileSystem(anonymous=True, region="us-west-2")
    x0, y0, x1, y1 = BBOX
    for theme, typ in SCENERY:
        d = ds.dataset(f"overturemaps-us-west-2/release/{OVERTURE_RELEASE}/theme={theme}/type={typ}/",
                       filesystem=fs, format="parquet")
        f = ((pc.field("bbox", "xmin") < x1) & (pc.field("bbox", "xmax") > x0)
             & (pc.field("bbox", "ymin") < y1) & (pc.field("bbox", "ymax") > y0))
        t = d.to_table(filter=f)
        pq.write_table(t, RAW / f"iom_{typ}.parquet")
        print(f"{typ}: {t.num_rows} features")


def dem():
    out = RAW / f"{DEM}.tif"
    urllib.request.urlretrieve(f"https://copernicus-dem-30m.s3.amazonaws.com/{DEM}/{DEM}.tif", out)
    print(f"elevation: {out.stat().st_size / 1e6:.1f} MB")


def canopy(centreline=None, out=None, reach_m=130.0, res_m=1.5):
    """Canopy height (trees, hedges) within reach_m of the course, as one small raster on the British grid.

    Source: Meta / WRI global canopy height v2, about 0.7 m on the ground here, heights in whole metres.
    Licence CC BY 4.0. Needs the traced course, so run it after route.py:

        python pipeline/fetch_data.py canopy
    """
    import csv, math
    import numpy as np
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject
    from pyproj import Transformer
    centreline = Path(centreline) if centreline else RAW.parent / "course_centreline.csv"
    out = Path(out) if out else RAW / "canopy_height.tif"
    rows = list(csv.DictReader(centreline.open()))
    e = np.array([float(r["easting"]) for r in rows])
    n = np.array([float(r["northing"]) for r in rows])
    x0, y1 = math.floor(e.min() - reach_m - 20), math.ceil(n.max() + reach_m + 20)
    w = int((e.max() + reach_m + 20 - x0) / res_m) + 1
    h = int((y1 - (n.min() - reach_m - 20)) / res_m) + 1
    grid = np.zeros((h, w), np.uint8)
    T = from_origin(x0, y1, res_m, res_m)
    to_ll = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)

    def quadkey(lon, lat, z=10):
        k = 2 ** z
        x = int((lon + 180) / 360 * k)
        y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * k)
        return "".join(str((x >> i & 1) + 2 * (y >> i & 1)) for i in range(z - 1, -1, -1))

    # the course in pieces of about 1 km; each piece reads only its own box from the tile(s) it touches
    seg = np.r_[0.0, np.cumsum(np.hypot(np.diff(e), np.diff(n)))]
    opened = {}
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif"):
        for k0 in np.arange(0, seg[-1], 1000.0):
            m = (seg >= k0 - 50) & (seg <= k0 + 1050)
            bx0, bx1, by0, by1 = e[m].min() - reach_m, e[m].max() + reach_m, n[m].min() - reach_m, n[m].max() + reach_m
            c0, c1 = int((bx0 - x0) / res_m), int((bx1 - x0) / res_m) + 1
            r0, r1 = int((y1 - by1) / res_m), int((y1 - by0) / res_m) + 1
            lon, lat = to_ll.transform([bx0, bx1, bx0, bx1], [by0, by0, by1, by1])
            for q in sorted({quadkey(a, b) for a, b in zip(lon, lat)}):
                if q not in opened:
                    opened[q] = rasterio.open("https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/"
                                              f"dinov3_global_chm_v2_ml3/chm/{q}.tif")
                part = np.zeros((r1 - r0, c1 - c0), np.uint8)
                reproject(rasterio.band(opened[q], 1), part, dst_transform=T * T.translation(c0, r0),
                          dst_crs="EPSG:27700", resampling=Resampling.max)
                grid[r0:r1, c0:c1] = np.maximum(grid[r0:r1, c0:c1], part)
    for d_ in opened.values():
        d_.close()
    with rasterio.open(out, "w", driver="GTiff", height=h, width=w, count=1, dtype="uint8", crs="EPSG:27700",
                       transform=T, compress="deflate", tiled=True) as dst:
        dst.write(grid, 1)
    print(f"canopy height: {out.stat().st_size / 1e6:.1f} MB, {100 * (grid > 2).mean():.1f} % of cells above 2 m")


if __name__ == "__main__":
    import sys
    RAW.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:2] == ["canopy"]:
        canopy(*sys.argv[2:4])
        sys.exit()
    roads()
    dem()
    scenery()
