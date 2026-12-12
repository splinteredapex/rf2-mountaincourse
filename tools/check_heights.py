"""Check the road's heights against ICESat-2 laser ground heights (review-v15 4.2; free, no login).

    python tools/check_heights.py [--fetch] [--section lap] [--near-m 12]

--fetch downloads ATL08 ground heights (terrain best fit, 100 m segments) for every pass over the island
from OpenAltimetry into data/raw/icesat2/ (git-ignored; a few seconds per request, paced). Then every
laser point within --near-m of our road centre line is compared with our road height there:
    build/<section>/height_check_icesat2.csv   one row per point: station, ours, ICESat-2, difference, canopy
    printed: median and spread of (ICESat-2 - ours) by 5 km, open ground (no canopy) only
Datums: ICESat-2 is on the WGS84 ellipsoid; converted to EGM2008 (PROJ grid us_nga_egm08_25, fetched once
from cdn.proj.org), the datum of our heights (Copernicus-anchored, pipeline/fuse_drives.py).
A road is not the ground beside it: banks, cuttings and walls make single points differ by metres; use the
medians. Nothing here changes the profile: a correction needs a reason in the findings first (CLAUDE.md).
"""
import argparse
import csv
import datetime
import json
import math
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pyproj
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/icesat2"
BOX = dict(minx=-4.80, miny=54.04, maxx=-4.30, maxy=54.42)
API = "https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2"
UA = {"User-Agent": "rf2-track-heights"}
# one pass of each reference track over the island (2024 scan); they repeat every 91 days
ANCHORS = {161: "2024-03-29", 321: "2024-04-08", 603: "2024-04-26", 763: "2024-05-07"}
BEAMS = ("gt1l", "gt1r", "gt2l", "gt2r", "gt3l", "gt3r")
FIRST, LAST = datetime.date(2018, 10, 14), datetime.date(2025, 12, 31)
NULL = 1e30


FAILS = [0]


def get(url, timeout=120):
    """One request; on 5xx wait 30 s, 60 s, 120 s and try again (the service throttles); give up after 10
    failures in a row overall, so a down service is not hammered."""
    for wait in (30, 60, 120, None):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout))
            FAILS[0] = 0
            return j
        except urllib.error.HTTPError as e:
            if e.code < 500 or wait is None:
                raise
            FAILS[0] += 1
            if FAILS[0] >= 10:
                sys.exit("OpenAltimetry keeps failing: stopped (cached passes are kept; run --fetch again later)")
            time.sleep(wait)


def fetch():
    RAW.mkdir(parents=True, exist_ok=True)
    q = "&".join(f"{k}={v}" for k, v in BOX.items())
    n_new = 0
    for tid, anchor in ANCHORS.items():
        a = datetime.date.fromisoformat(anchor)
        k0 = -((a - FIRST).days // 91)
        for k in range(k0, (LAST - a).days // 91 + 1):
            for dd in (0, 1):                       # a pass can straddle midnight (603: 26 and 27 April)
                d = a + datetime.timedelta(days=91 * k + dd)
                if not FIRST <= d <= LAST:
                    continue
                out = RAW / f"t{tid}_{d}.json"
                if out.exists():
                    continue
                try:
                    tr = get(f"{API}/getTracks?date={d}&{q}&outputFormat=json")["output"]["track"]
                except Exception as e:
                    print(f"  {d} track list failed: {e}")
                    time.sleep(2)
                    continue
                time.sleep(0.4)
                if tid not in tr:
                    out.write_text("{}")
                    continue
                series = []
                for b in BEAMS:
                    try:
                        j = get(f"{API}/atl08?{q}&date={d}&trackId={tid}&beamNames={b}&outputFormat=json&client=portal")
                        series += j.get("series", [])
                    except Exception as e:
                        print(f"  {d} {tid} {b} failed: {e}")
                    time.sleep(0.4)
                out.write_text(json.dumps({"date": str(d), "trackId": tid, "series": series}))
                n_new += 1
                print(f"  {d} track {tid}: {sum(len(s.get('lat_lon_elev_canopy', [])) for s in series)} points", flush=True)
    print(f"fetched {n_new} passes into {RAW}")


def load_points():
    rows = []
    for p in sorted(RAW.glob("t[0-9]*_*.json")):
        j = json.loads(p.read_text() or "{}")
        for s in j.get("series", []):
            for lat, lon, h, can in s.get("lat_lon_elev_canopy", []):
                if h is not None and abs(h) < NULL:
                    rows.append((lat, lon, h, can if can is not None and abs(can) < NULL else np.nan,
                                 j["date"], j["trackId"], s.get("beam", ""), bool(s.get("isStrongBeam"))))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--section", default="lap")
    ap.add_argument("--near-m", type=float, default=12.0)
    ap.add_argument("--dsm", default="data/raw/Copernicus_DSM_COG_10_N54_00_W005_00_DEM.tif",
                    help="the surface model our road level is anchored to: checked against ICESat-2 on open ground")
    a = ap.parse_args()
    if a.fetch:
        fetch()
    pts = load_points()
    if not pts:
        sys.exit("no ICESat-2 points: run with --fetch")
    pyproj.network.set_network_enabled(True)
    to_geoid = pyproj.Transformer.from_crs("EPSG:4979", "EPSG:4326+3855", always_xy=True)
    to_bng = pyproj.Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
    lat, lon, h = (np.array([p[i] for p in pts]) for i in range(3))
    can = np.array([p[3] for p in pts])
    _, _, h_egm = to_geoid.transform(lon, lat, h)
    e, n = to_bng.transform(lon, lat)

    # the anchor: Copernicus GLO-30 (EGM2008) against ICESat-2 on open, gentle ground (canopy under 2 m)
    dsm = ROOT / a.dsm
    if dsm.exists():
        import rasterio
        with rasterio.open(dsm) as r:
            z = np.array([v[0] for v in r.sample(zip(lon, lat))], float)
            nod = r.nodata
        ok = ~(can > 2.0) & np.isfinite(z) & (z != (nod if nod is not None else -32767)) & (h_egm > 1.0)
        dz = h_egm[ok] - z[ok]
        med = float(np.median(dz))
        print(f"anchor check: ICESat-2 - Copernicus on {ok.sum():,} open-ground points: median {med:+.2f} m, "
              f"MAD {float(np.median(np.abs(dz - med))):.2f} m (our road level follows the Copernicus median, "
              f"so this is our absolute error on open ground, to first order)")
        for lo_, hi_ in ((0, 100), (100, 250), (250, 700)):
            m = (z[ok] >= lo_) & (z[ok] < hi_)
            if m.sum():
                print(f"  ground {lo_:3d}-{hi_:3d} m: n {m.sum():5d}, median {float(np.median(dz[m])):+.2f} m")

    # our road: build centre line (local x/y) tied to BNG through the source centre line's first point
    out = ROOT / "build" / a.section
    cl = list(csv.DictReader((out / "centreline.csv").open()))
    src = next(csv.DictReader((ROOT / "data/course_centreline.csv").open()))
    e0 = float(src["easting"]) - float(cl[0]["x_east"])
    n0 = float(src["northing"]) - float(cl[0]["y_north"])
    ce = np.array([float(r["x_east"]) for r in cl]) + e0
    cn = np.array([float(r["y_north"]) for r in cl]) + n0
    cz = np.array([float(r["height_asl_m"]) for r in cl])
    cs = np.array([float(r["station_m"]) for r in cl])
    d, i = cKDTree(np.c_[ce, cn]).query(np.c_[e, n])
    sel = d <= a.near_m
    diff = h_egm - cz[i]
    res = out / "height_check_icesat2.csv"
    with res.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["station_m", "dist_m", "ours_m", "icesat2_m", "diff_m", "canopy_m", "date", "track", "beam", "strong"])
        for k in np.nonzero(sel)[0]:
            p = pts[k]
            w.writerow([f"{cs[i[k]]:.0f}", f"{d[k]:.1f}", f"{cz[i[k]]:.2f}", f"{h_egm[k]:.2f}", f"{diff[k]:.2f}",
                        "" if math.isnan(can[k]) else f"{can[k]:.1f}", p[4], p[5], p[6], int(p[7])])
    open_ = sel & ~(can > 2.0)
    print(f"{len(pts):,} laser points; {sel.sum()} within {a.near_m:.0f} m of the road, {open_.sum()} on open ground -> {res}")
    if not open_.any():
        return
    print("km      n   median(ICESat-2 - ours)   spread (MAD)")
    for k0 in range(0, int(cs[-1]) + 5000, 5000):
        m = open_ & (cs[i] >= k0) & (cs[i] < k0 + 5000)
        if m.sum():
            dd = diff[m]
            med = float(np.median(dd))
            print(f"{k0 / 1000:4.0f}-{(k0 + 5000) / 1000:<3.0f} {m.sum():4d}   {med:+7.2f} m              {float(np.median(np.abs(dd - med))):5.2f} m")
    dd = diff[open_]
    print(f"all     {open_.sum():4d}   {float(np.median(dd)):+7.2f} m              {float(np.median(np.abs(dd - np.median(dd)))):5.2f} m")


if __name__ == "__main__":
    main()
