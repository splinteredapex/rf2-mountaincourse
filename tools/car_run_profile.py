"""Write a de-identified barometer profile from trimmed car-run passes, for pipeline/fuse_drives.py.

    python tools/car_run_profile.py --build build/lap --passes out/car_runs --out data/car_profile_20261213.csv

Input: the <run>_pass<N>_baro.csv files from tools/car_run_check.py (on-course part only).
Output, one row per pass and 2 m of map station (data/course_centreline.csv stations):
    pass, direction (race/reverse), station_m, h_baro_m, speed_mps
h_baro_m is the raw pressure height (ICAO formula, no cabin-speed term, no lag shift): fuse_drives.py applies
the car's own speed coefficient and lag (drives.car_runs). No times, no positions, no off-course samples.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

STEP = 2.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", type=Path, required=True)
    ap.add_argument("--passes", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    info = yaml.safe_load((a.build / "build_info.yaml").read_text())
    c = pd.read_csv(a.build / "centreline.csv")
    s_b, s_m = c["station_m"].to_numpy(), c["map_station_m"].to_numpy()
    L = float(info["length_m"])
    rows = []
    for k, f in enumerate(sorted(a.passes.glob("run_*_pass*_baro.csv"))):
        fx = pd.read_csv(str(f).replace("_baro.csv", "_fixes.csv"))
        direction = fx["direction"].iloc[0]
        b = pd.read_csv(f)
        # the build's own stations past the start line wrap; map stations follow the build row by row
        sm = np.interp(b["station"].to_numpy() % L, s_b, s_m)
        idx = np.round(sm / STEP).astype(int)
        g = pd.DataFrame(dict(i=idx, h=b["h_baro"].to_numpy(), v=b["speed"].to_numpy())).groupby("i").mean()
        for i, r in g.iterrows():
            rows.append((f"car{k + 1}", direction, round(i * STEP, 1), round(r.h, 3), round(r.v, 2)))
    df = pd.DataFrame(rows, columns=["pass", "direction", "station_m", "h_baro_m", "speed_mps"])
    df.to_csv(a.out, index=False)
    print(f"wrote {a.out}: {df['pass'].nunique()} passes, {len(df)} rows, "
          f"{df.groupby('pass').station_m.agg(lambda x: x.max() - x.min()).sum() / 1000:.1f} km")


if __name__ == "__main__":
    main()
