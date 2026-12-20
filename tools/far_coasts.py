"""The skyline of the land across the sea as seen from the Mountain (T-052, 18 Dec 2026): Galloway, Cumbria, Wales,
the Mournes. Writes data/far_coasts.csv, which pipeline/farmarks.py turns into a faint backdrop (horizon.far_marks.coasts).

    python tools/far_coasts.py work/refpack/dem [--eye-east 240330 --eye-north 486700 --eye-z 422] [--out data/far_coasts.csv]

From one eye on the Mountain (default: above the Bungalow, 412 m road + 10 m, which stands for the whole Mountain
stretch; the viewpoints from Guthrie's to Creg-ny-Baa lie within 7 km of it), every --step degrees all round: the
highest elevation angle of land beyond the island (Copernicus 30 m surface model tiles round the Isle of Man, folder
work/refpack/dem, not in git), with the earth's curvature and normal refraction (k 0.13), and whether that land stands
above the sea's horizon. Rows: azimuth (true, degrees), angle (degrees above level), distance to the skyline point (km),
its height (m), and the region's name by bearing (ESTIMATED by hand from the map). SEEN: the heights (measured from
orbit). Whether any of it shows on the day is the weather's call: on a clear day the 2023 film (1078.6 s, Windy Corner)
shows no land across the sea in its frames; the coasts are faint at best, so the backdrop is pale and switched.
Attribution: Copernicus DEM GLO-30, (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018, provided
under COPERNICUS by the European Union and ESA.
"""
import argparse
import csv
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

R_EFF = 6371000.0 / (1 - 0.13)
ISLAND = (213000.0, 463000.0, 252000.0, 506000.0)        # farland.BOUNDS: the Isle of Man, left out
REGIONS = [(300, 360, "Galloway, Scotland"), (0, 30, "Galloway, Scotland"), (30, 95, "Cumbria"),
           (95, 125, "Lancashire coast"), (125, 175, "North Wales, Anglesey"), (175, 230, "North Wales, Snowdonia"),
           (230, 300, "Ireland, the Mournes")]


def region(az):
    for a, b, n in REGIONS:
        if a <= az % 360 < b:
            return n
    return ""


def profile(dem_dir, eye, step=0.5, d0=25000.0, d1=170000.0, dd=150.0):
    import rasterio
    import scenery as sc
    tiles = []
    for f in sorted(Path(dem_dir).glob("*.tif")):
        with rasterio.open(f) as r:
            tiles.append((r.bounds, r.read(1), r.transform))
    ex, ey, ez = eye
    ds = np.arange(d0, d1, dd)
    rows = []
    dip = -math.sqrt(2 * ez / R_EFF)
    for az in np.arange(0.0, 360.0, step):
        a = math.radians(az)
        px, py = ex + math.sin(a) * ds, ey + math.cos(a) * ds
        lon, lat = sc.TO_GRID.transform(px, py, direction="INVERSE")
        z = np.full(len(ds), np.nan)
        for b, arr, tr in tiles:
            m = (lon >= b.left) & (lon < b.right) & (lat > b.bottom) & (lat <= b.top)
            if m.any():
                c = ((lon[m] - tr.c) / tr.a).astype(int)
                r_ = ((lat[m] - tr.f) / tr.e).astype(int)
                ok = (r_ >= 0) & (r_ < arr.shape[0]) & (c >= 0) & (c < arr.shape[1])
                v = np.full(m.sum(), np.nan)
                v[ok] = arr[r_[ok], c[ok]]
                z[m] = v
        own = (px > ISLAND[0]) & (px < ISLAND[2]) & (py > ISLAND[1]) & (py < ISLAND[3])
        land = (z > 2.0) & ~own
        if not land.any():
            continue
        ang = np.where(land, (z - ez) / ds - ds / (2 * R_EFF), -1.0)
        k = int(np.argmax(ang))
        if ang[k] <= dip:
            continue                                      # below the sea's horizon: hidden by the earth's curve
        rows.append((round(float(az), 2), round(math.degrees(math.atan(ang[k])), 4), round(ds[k] / 1000, 1), int(z[k]),
                     region(az)))
    return rows, math.degrees(dip)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dem_dir")
    ap.add_argument("--eye-east", type=float, default=240330.0)
    ap.add_argument("--eye-north", type=float, default=486700.0)
    ap.add_argument("--eye-z", type=float, default=422.0)
    ap.add_argument("--step", type=float, default=0.5)
    ap.add_argument("--out", default=str(ROOT / "data/far_coasts.csv"))
    a = ap.parse_args()
    rows, dip = profile(a.dem_dir, (a.eye_east, a.eye_north, a.eye_z), a.step)
    with open(a.out, "w", newline="") as f:
        f.write(f"# tools/far_coasts.py: eye {a.eye_east:.0f},{a.eye_north:.0f} at {a.eye_z:.0f} m; sea horizon {dip:.3f} deg. "
                "Heights: Copernicus DEM GLO-30 (SEEN); regions ESTIMATED by bearing\n")
        w = csv.writer(f)
        w.writerow(["azimuth_deg", "angle_deg", "distance_km", "height_m", "region"])
        w.writerows(rows)
    by = {}
    for r in rows:
        by.setdefault(r[4], []).append(r)
    for k, v in by.items():
        print(f"{k}: {len(v)} directions, {min(r[0] for r in v)}-{max(r[0] for r in v)} deg, top {max(r[1] for r in v):+.3f} deg "
              f"at {max(v, key=lambda r: r[1])[2]} km ({max(r[3] for r in v)} m)")
    print(f"sea horizon {dip:.3f} deg; {len(rows)} rows -> {a.out}")


if __name__ == "__main__":
    main()
