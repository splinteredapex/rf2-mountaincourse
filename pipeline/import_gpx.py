"""
Import GPX tracks recorded by other people (cycling computers, sports watches, phones) as extra
passes for pipeline/fuse_drives.py.

    python pipeline/import_gpx.py ride1.gpx ride2.gpx ... [--name club_rides]

Only import a file whose owner has said we may use it (see docs/data-sources.md).
Each file becomes data/drives/gpx_<name>/track.csv, in the same layout import_drive.py writes,
so fuse_drives.py picks it up with no other change.

Notes on GPX heights:
- <ele> is height above sea level. The fusion works on ellipsoid heights, so a constant geoid
  separation (about +55 m on the Isle of Man) is added. Any residual offset is removed by the
  fusion's per-pass alignment and the final datum shift.
- Garmin Edge, Wahoo and most watches use a barometer for <ele>: good shape, smoothed by the device.
  Phone apps without a barometer give GNSS-only heights: noisy, and they get outvoted.
- Tracks without timestamps are given 1 s per point; tracks without <ele> are skipped.
"""
from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GEOID_SEPARATION_M = 55.0


def _tag(e: ET.Element) -> str:
    return e.tag.rsplit("}", 1)[-1]


def read_gpx(path: Path) -> pd.DataFrame:
    rows = []
    for el in ET.parse(path).getroot().iter():
        if _tag(el) not in ("trkpt", "rtept"):
            continue
        ele = t = None
        for c in el:
            if _tag(c) == "ele" and c.text:
                ele = float(c.text)
            elif _tag(c) == "time" and c.text:
                t = datetime.fromisoformat(c.text.strip().replace("Z", "+00:00"))
        rows.append((float(el.get("lat")), float(el.get("lon")), ele, t))
    df = pd.DataFrame(rows, columns=["lat", "lon", "ele", "time"])
    if df.empty:
        return df
    if df["time"].notna().all():
        t_ns = df["time"].map(lambda d: int(d.timestamp() * 1e9)).astype("int64")
    else:
        t_ns = pd.Series(np.arange(len(df), dtype="int64") * 1_000_000_000)
    df["t_ns"] = t_ns.to_numpy()
    return df.drop(columns="time")


def speed(df: pd.DataFrame) -> np.ndarray:
    lat, lon = np.radians(df["lat"].to_numpy()), np.radians(df["lon"].to_numpy())
    d = 6371000 * np.hypot(np.diff(lat), np.diff(lon) * np.cos(lat[:-1]))
    dt = np.maximum(np.diff(df["t_ns"].to_numpy()) / 1e9, 1e-3)
    v = d / dt
    return np.r_[v[:1], v] if len(v) else np.zeros(len(df))


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gpx", nargs="+", type=Path)
    ap.add_argument("--name", help="folder name prefix (default: each file's name)")
    ap.add_argument("--out", type=Path, default=ROOT / "data/drives")
    a = ap.parse_args(argv)

    for i, p in enumerate(a.gpx):
        df = read_gpx(p)
        if df.empty or df["ele"].isna().mean() > 0.5:
            print(f"skip {p.name}: no track points with heights")
            continue
        df = df.dropna(subset=["ele"]).sort_values("t_ns").reset_index(drop=True)
        stem = re.sub(r"[^A-Za-z0-9_-]+", "_", f"{a.name}_{i + 1}" if a.name else p.stem)
        out = a.out / f"gpx_{stem}"
        out.mkdir(parents=True, exist_ok=True)
        track = pd.DataFrame({
            "t_ns": df["t_ns"], "lat": df["lat"], "lon": df["lon"],
            "h_ellipsoid_m": df["ele"] + GEOID_SEPARATION_M,
            "h_acc_m": np.nan, "v_acc_m": np.nan, "speed_mps": speed(df), "source": "gpx",
        })
        track.to_csv(out / "track.csv", index=False, float_format="%.9g")
        dur = (track["t_ns"].iloc[-1] - track["t_ns"].iloc[0]) / 1e9
        step = np.median(np.diff(track["t_ns"])) / 1e9 if len(track) > 1 else float("nan")
        (out / "summary.txt").write_text(
            f"Imported from {p.name}: {len(track)} points over {dur / 60:.1f} min, "
            f"median interval {step:.1f} s, heights {df['ele'].min():.0f} to {df['ele'].max():.0f} m above sea level.\n")
        print(f"{p.name} -> {out} ({len(track)} points)")


if __name__ == "__main__":
    sys.exit(main())
