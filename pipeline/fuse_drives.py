"""Turn logged drives into one road height profile.

    python pipeline/fuse_drives.py

Input : data/drives/<run>/track.csv        written by pipeline/import_drive.py
        data/drives/<run>/raw/sensors.csv.gz   barometer at full rate, if the run has it
Output: data/road_profile.csv   station_m, height_m, n_passes, spread_m
        data/road_profile.png   every pass, the fused profile and the open-data profile

Runs may be partial, may overlap, and may be driven in either direction. Each run is cut into
"passes" (one continuous drive along the course). The method:

1. Match every sample to the course centreline: station (distance along) and sideways error.
2. Height per pass. Phone: barometer for the shape, GPS for the level. RTK: the fix height as is.
3. Each pass has its own slow error (GPS bias, weather, cabin pressure). Passes are pulled onto
   their shared average at long wavelengths only, so the short-wavelength shape (crests, dips)
   is kept and averaged across passes.
4. The result is shifted onto the open elevation model's datum, so it drops into the track build.

Driving a stretch in both directions matters: the barometer lags slightly, which shifts a crest
along the direction of travel. Opposite directions cancel that. Where a source's lag is known it is
removed first (drives.lag_correct, drives.ride_lag_s per run folder; the shared bike rides lag 1.5-8 s,
docs/car-run-20261213.md).

Car runs (drives.include_car_runs): data/car_profile_*.csv from tools/car_run_profile.py, stations and raw
pressure heights only; the car's own speed coefficient and lag are in drives.car_runs.

Measured shape (drives.shape, 17 Dec 2026): the pressure heights are good for hills and poor for the length of a crest
(each reading scatters 0.3-0.5 m, and the smoothing that hides it takes 70 % off a 40 m crest). The car's accelerometer
is the other way round. tools/car_run_shape.py turns it into the road's vertical curvature, and shape_profile() finds the
road that keeps the fused heights over long lengths and the measured curvature over short ones.
"""
from __future__ import annotations
import csv, sys, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import yaml
from pyproj import Transformer
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
TO_GRID = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)


# Defaults for the `drives:` block, so a short course config only needs to override what differs.
DRIVE_DEFAULTS = dict(station_step_m=2.0, max_lateral_m=15, max_h_acc_m=20, min_speed_mps=2.0, max_gap_s=5,
                      max_station_jump_m=150, min_pass_m=200, max_fill_m=40, baro_rate_hz=10,
                      gps_level_window_s=180, drift_wavelength_m=600, iterations=6, outlier_floor_m=1.0,
                      final_smooth_m=6, rtk_weight=25, baro_speed_k=0.018,
                      lag_correct=False, ride_lag_s={}, include_car_runs=False, car_runs={}, datum_shift_m=None, shape={})

# Car-run profiles (tools/car_run_profile.py): station, raw pressure height and speed per pass, no positions.
# per_file: {file stem: {baro_speed_k, lag_s}} where a run was fitted on its own. weight: against 1 for a ride.
# level: "median" starts a pass on the rides' level as a whole; "long_wave" follows them above drift_wavelength_m, so a
# cold day's pressure scale (2 % of the climb, 8 m on the Mountain) and the weather's drift never reach the profile.
CAR_DEFAULTS = dict(files="data/car_profile_*.csv", baro_speed_k=0.012, lag_s=0.5, per_file={}, weight=1.0, level="median")
# Measured shape: curvature file (tools/car_run_shape.py), the wavelength where heights hand over to curvature, and
# the smoothing of the curvature.
SHAPE_DEFAULTS = dict(enabled=False, file="data/road_curvature_measured.csv", crossover_m=180.0, smooth_m=6.0)


def ride_lag(cfg: dict, name: str) -> float:
    """Seconds a run's heights lag its positions (a bike computer's barometer smooths over several seconds)."""
    if not cfg.get("lag_correct"):
        return 0.0
    lags = cfg.get("ride_lag_s") or {}
    return float(lags.get(name, lags.get("default", 0.0)))


# ----------------------------------------------------------------------------- helpers
def nan_lowpass(x: np.ndarray, sigma: float) -> np.ndarray:
    """Gaussian low-pass that ignores gaps. NaN where there is no data nearby."""
    ok = ~np.isnan(x)
    num = gaussian_filter1d(np.where(ok, x, 0.0), sigma, mode="constant")
    den = gaussian_filter1d(ok.astype(float), sigma, mode="constant")
    out = np.full_like(x, np.nan, dtype=float)
    good = den > 1e-3
    out[good] = num[good] / den[good]
    return out


class Centreline:
    def __init__(self, path: Path, spacing: float = 1.0):
        rows = list(csv.DictReader(path.open()))
        s = np.array([float(r["station_m"]) for r in rows])
        e = np.array([float(r["easting"]) for r in rows])
        n = np.array([float(r["northing"]) for r in rows])
        keep = np.r_[True, np.diff(s) > 0.01]
        s, e, n = s[keep], e[keep], n[keep]
        self.length = float(s[-1])
        self.s = np.arange(0.0, self.length, spacing)
        self.e, self.n = np.interp(self.s, s, e), np.interp(self.s, s, n)
        self.tree = cKDTree(np.c_[self.e, self.n])

    def match(self, lon, lat):
        e, n = TO_GRID.transform(np.asarray(lon), np.asarray(lat))
        d, i = self.tree.query(np.c_[e, n])
        return self.s[i], d


def baro_height(run_dir: Path, fixes: pd.DataFrame, cfg: dict):
    """Barometric height at about 10 Hz, levelled to GPS. Returns (t_ns, height) or None."""
    f = run_dir / "raw" / "sensors.csv.gz"
    if not f.exists():
        return None
    parts = []
    for chunk in pd.read_csv(f, usecols=["t_ns", "sensor", "x"], chunksize=2_000_000):
        parts.append(chunk.loc[chunk["sensor"] == "BARO", ["t_ns", "x"]])
    b = pd.concat(parts) if parts else pd.DataFrame()
    if len(b) < 50:
        return None
    step = int(1e9 / cfg["baro_rate_hz"])
    b = b.groupby(b["t_ns"] // step, sort=True).agg(t_ns=("t_ns", "mean"), x=("x", "median"))
    t = b["t_ns"].to_numpy(dtype=float)
    h = 44330.0 * (1.0 - (b["x"].to_numpy() / 1013.25) ** (1 / 5.255))
    # Cabin pressure falls with speed (the body sits in low-pressure airflow), so the barometer reads high
    # when fast: about k * v^2 metres. k = -Cp / (2 g); measured k ~ 0.018 on a Pixel 8a in a hatchback
    # (Cp ~ -0.35). Without this, fast stretches come out several metres too high.
    k = cfg.get("baro_speed_k", 0.0)
    if k and "speed_mps" in fixes:
        v = np.interp(t, fixes["t_ns"].to_numpy(dtype=float), fixes["speed_mps"].fillna(0).to_numpy(dtype=float))
        h = h - k * v ** 2
    g = fixes.dropna(subset=["h_ellipsoid_m"])
    if len(g) < 10:
        return None
    # Level: GPS minus barometer, low-passed over time. GPS gives the level, never the shape.
    tf = g["t_ns"].to_numpy(dtype=float)
    diff = g["h_ellipsoid_m"].to_numpy() - np.interp(tf, t, h)
    dt = max(float(np.median(np.diff(tf))) / 1e9, 0.05)
    level = gaussian_filter1d(diff, cfg["gps_level_window_s"] / dt, mode="nearest")
    return t, h + np.interp(t, tf, level)


def passes_from_run(run_dir: Path, cl: Centreline, grid: np.ndarray, cfg: dict):
    """Yield (label, weight, heights-on-grid) for each continuous pass in one run."""
    fx = pd.read_csv(run_dir / "track.csv").sort_values("t_ns").reset_index(drop=True)
    st, lateral = cl.match(fx["lon"], fx["lat"])
    fx["station"], fx["lateral"] = st, lateral
    ok = (fx["lateral"] <= cfg["max_lateral_m"]) & (fx["h_acc_m"].fillna(0) <= cfg["max_h_acc_m"])
    if "speed_mps" in fx:
        ok &= fx["speed_mps"].fillna(99) >= cfg["min_speed_mps"]
    fx = fx[ok].reset_index(drop=True)
    if len(fx) < 5:
        return
    rtk = (fx.get("source", pd.Series(["phone"] * len(fx))) == "rtk").mean() > 0.5
    t = fx["t_ns"].to_numpy(dtype=float)
    s = fx["station"].to_numpy()
    # A pass ends at a time gap, or where the station jumps (left the course, or crossed the start line).
    cut = (np.diff(t) > cfg["max_gap_s"] * 1e9) | (np.abs(np.diff(s)) > cfg["max_station_jump_m"])
    # ... or where the direction of travel reverses.
    trend = np.sign(gaussian_filter1d(np.gradient(s), 3, mode="nearest"))
    cut |= (trend[1:] * trend[:-1]) < 0
    bounds = np.r_[0, np.where(cut)[0] + 1, len(fx)]

    baro = None if rtk else baro_height(run_dir, fx, cfg)
    step = grid[1] - grid[0]
    for k, (a, b) in enumerate(zip(bounds[:-1], bounds[1:])):
        if b - a < 5 or abs(s[b - 1] - s[a]) < cfg["min_pass_m"]:
            continue
        ts, ss = t[a:b], s[a:b]
        # A height read at time t was measured lag seconds earlier: put it where the rider was then.
        lag_ns = 0.0 if rtk else ride_lag(cfg, run_dir.name) * 1e9
        if baro is not None:
            m = (baro[0] >= ts[0]) & (baro[0] <= ts[-1])
            samp_s, samp_h = np.interp(baro[0][m] - lag_ns, ts, ss), baro[1][m]
        else:
            col = "h_ellipsoid_m" if rtk or "h_baro_fused_m" not in fx else "h_baro_fused_m"
            samp_s, samp_h = np.interp(ts - lag_ns, ts, ss), fx[col].to_numpy()[a:b]
        good = ~np.isnan(samp_h)
        idx = np.round((samp_s[good] - grid[0]) / step).astype(int)
        inside = (idx >= 0) & (idx < len(grid))
        total = np.bincount(idx[inside], weights=samp_h[good][inside], minlength=len(grid))
        count = np.bincount(idx[inside], minlength=len(grid))
        h = np.where(count > 0, total / np.maximum(count, 1), np.nan)
        # Fill short gaps between samples (1 Hz fixes are about 20 m apart at 45 mph).
        have = np.where(count > 0)[0]
        if len(have) < 5:
            continue
        every = np.arange(len(grid))
        filled = np.interp(every, have, h[have])
        j = np.searchsorted(have, every).clip(1, len(have) - 1)
        gap = (have[j] - have[j - 1]) * step            # distance between the samples either side
        span = (every >= have[0]) & (every <= have[-1])
        h = np.where(span & ((count > 0) | (gap <= cfg["max_fill_m"])), filled, np.nan)
        direction = "fwd" if ss[-1] > ss[0] else "rev"
        kind = "rtk" if rtk else ("baro" if baro is not None else "gps")
        yield f"{run_dir.name}#{k + 1} {direction} {kind}", (cfg["rtk_weight"] if rtk else 1.0), h


def to_grid(samp_s, samp_h, grid, cfg):
    """Average samples onto the station grid and bridge gaps up to max_fill_m. NaN where there is no data."""
    step = grid[1] - grid[0]
    good = ~np.isnan(samp_h)
    idx = np.round((samp_s[good] - grid[0]) / step).astype(int)
    inside = (idx >= 0) & (idx < len(grid))
    total = np.bincount(idx[inside], weights=samp_h[good][inside], minlength=len(grid))
    count = np.bincount(idx[inside], minlength=len(grid))
    have = np.where(count > 0)[0]
    if len(have) < 5:
        return None
    h = np.where(count > 0, total / np.maximum(count, 1), np.nan)
    every = np.arange(len(grid))
    filled = np.interp(every, have, h[have])
    j = np.searchsorted(have, every).clip(1, len(have) - 1)
    gap = (have[j] - have[j - 1]) * step
    span = (every >= have[0]) & (every <= have[-1])
    return np.where(span & ((count > 0) | (gap <= cfg["max_fill_m"])), filled, np.nan)


def car_passes(work: Path, grid: np.ndarray, cfg: dict):
    """Passes from de-identified car-run profiles (data/car_profile_*.csv). The car's barometer reads high when
    fast (cabin airflow, baro_speed_k x v^2) and lags (lag_s): both are removed here, per source."""
    cc = {**CAR_DEFAULTS, **(cfg.get("car_runs") or {})}
    for f in sorted(work.glob(cc["files"])):
        df = pd.read_csv(f)
        own = {**cc, **((cc.get("per_file") or {}).get(f.stem) or {})}
        for name, p in df.groupby("pass", sort=False):
            p = p.sort_values("station_m")
            sgn = 1.0 if p["direction"].iloc[0] == "race" else -1.0
            v = p["speed_mps"].to_numpy()
            s = p["station_m"].to_numpy() - sgn * own["lag_s"] * v        # where the car was when the reading was taken
            h = p["h_baro_m"].to_numpy() - own["baro_speed_k"] * v ** 2
            if s.max() - s.min() < cfg["min_pass_m"]:
                continue
            g = to_grid(s, h, grid, cfg)
            if g is not None:
                yield f"{f.stem}:{name} {'fwd' if sgn > 0 else 'rev'} car-baro", float(cc["weight"]), g


def shape_profile(H, curv, step, crossover_m=180.0, smooth_m=6.0, pre_smooth_m=10.0):
    """The road z that minimises sum (z - H)^2 + mu * sum (z'' - curv)^2, mu = (crossover_m / 2 pi)^4: heights rule at
    wavelengths over crossover_m, the measured curvature below it. curv: 1/m per station, NaN where not measured; there
    the curvature of the smoothed heights stands in (pre_smooth_m, as the profile was made before), eased over 60 m.
    The curvature's own zero is taken from the heights over 400 m. Returns z and the measured share per station."""
    from scipy.sparse import diags, identity
    from scipy.sparse.linalg import spsolve
    n = len(H)
    Hs = gaussian_filter1d(H, pre_smooth_m / step, mode="nearest")
    k0 = np.gradient(np.gradient(Hs, step), step)
    have = np.isfinite(curv)
    share = np.clip(2 * gaussian_filter1d(have.astype(float), 30.0 / step, mode="nearest") - 1, 0.0, 1.0)
    k = nan_lowpass(curv, smooth_m / step)
    k = share * np.where(np.isfinite(k), k, k0) + (1 - share) * k0
    k = k - gaussian_filter1d(k - k0, 400.0 / step, mode="nearest")
    D = diags([np.ones(n - 2), -2 * np.ones(n - 2), np.ones(n - 2)], [0, 1, 2], shape=(n - 2, n)) / step ** 2
    mu = (crossover_m / (2 * np.pi)) ** 4
    return spsolve((identity(n) + mu * D.T @ D).tocsc(), H + mu * (D.T @ k[1:-1])), share


def measured_curvature(path: Path, grid: np.ndarray):
    """Mean of the two directions from data/road_curvature_measured.csv, on the station grid (NaN = not measured)."""
    d = pd.read_csv(path)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        k = np.nanmean(np.vstack([d["curv_race"].to_numpy(float), d["curv_rev"].to_numpy(float)]), axis=0) * 1e-6
    s = d["station_m"].to_numpy(float)
    ok = np.interp(grid, s, np.isfinite(k).astype(float), left=0.0, right=0.0) > 0.99
    return np.where(ok, np.interp(grid, s, np.nan_to_num(k)), np.nan)


def fuse(P: np.ndarray, w: np.ndarray, step: float, cfg: dict):
    """P: passes x stations, NaN where a pass has no data. Returns fused height, count, spread, aligned passes."""
    sigma = cfg["drift_wavelength_m"] / step
    W = np.where(np.isnan(P), 0.0, w[:, None])
    n = (~np.isnan(P)).sum(axis=0)

    def mean(A):
        tot = W.sum(axis=0)
        return np.where(tot > 0, np.nansum(np.where(np.isnan(A), 0, A) * W, axis=0) / np.maximum(tot, 1e-9), np.nan)

    A = P.copy()
    H = mean(A)
    for _ in range(cfg["iterations"]):
        for i in range(len(P)):
            drift = nan_lowpass(P[i] - H, sigma)
            A[i] = P[i] - np.where(np.isnan(drift), 0.0, drift)
        H = mean(A)
    # Robust final average: drop samples far from the consensus where there are enough passes.
    warnings.simplefilter("ignore", RuntimeWarning)  # all-gap columns are expected: most of the lap is undriven
    resid = A - H
    mad = np.nanmedian(np.abs(resid), axis=0) * 1.4826
    outlier = (np.abs(resid) > np.maximum(3 * mad, cfg["outlier_floor_m"])) & (n >= 4)
    A2 = np.where(outlier, np.nan, A)
    W[:] = np.where(np.isnan(A2), 0.0, w[:, None])
    H = mean(A2)
    spread = np.where(n >= 2, np.nanstd(A, axis=0), np.nan)
    return H, n, spread, A


def main(argv=None):
    from project import load_config
    cfg_all, root, work = load_config(argv)
    cfg = {**DRIVE_DEFAULTS, **cfg_all.get("drives", {})}
    cl = Centreline(work / "data/course_centreline.csv")
    step = cfg["station_step_m"]
    grid = np.arange(0.0, cl.length, step)

    runs = sorted(p for p in (work / "data/drives").glob("*") if (p / "track.csv").exists())
    if not runs:
        sys.exit("No imported runs in data/drives/. Run pipeline/import_drive.py on each run first.")
    labels, weights, rows = [], [], []
    for r in runs:
        for label, weight, h in passes_from_run(r, cl, grid, cfg):
            labels.append(label); weights.append(weight); rows.append(h)
    if not rows:
        sys.exit("No usable passes: nothing matched the course within the sideways limit.")
    n_rides = len(rows)
    if cfg.get("include_car_runs"):
        ride_mean = np.nanmean(np.vstack(rows), axis=0)
        for label, weight, h in car_passes(work, grid, cfg):
            # A pressure height has no level of its own: start it on the rides' level (the fuse then aligns it
            # at long wavelengths like any pass), so it does not lift or drop the stretch it covers.
            d = h - ride_mean
            if {**CAR_DEFAULTS, **(cfg.get("car_runs") or {})}["level"] == "long_wave":
                d = nan_lowpass(np.where(np.isnan(h), np.nan, d), cfg["drift_wavelength_m"] / step)
                h = h - np.where(np.isfinite(d), d, 0.0)
            else:
                h = h - np.nanmedian(d)
            labels.append(label); weights.append(weight); rows.append(h)
    P = np.vstack(rows)
    H, n, spread, A = fuse(P, np.array(weights), step, cfg)

    # Shift onto the open elevation model's datum (also removes the ellipsoid/sea-level difference).
    from build_track import Dem
    dem = Dem(root / cfg_all["data"]["dem"], cfg_all["elevation"]["dem_smooth_px"],
              cfg_all["elevation"].get("ground_opening_px", 0))
    cl_at = np.searchsorted(cl.s, grid).clip(0, len(cl.s) - 1)
    dem_prof = gaussian_filter1d(dem.at(cl.e[cl_at], cl.n[cl_at]), cfg_all["elevation"]["profile_smooth_m"] / step, mode="nearest")
    cov = ~np.isnan(H)
    datum = float(np.nanmedian(H[cov] - dem_prof[cov]))
    print(f"datum from the data: {datum:+.3f} m")
    if cfg.get("datum_shift_m") is not None:          # pinned, so a refit does not lift or drop the whole lap
        datum = float(cfg["datum_shift_m"])
    H = H - datum
    A = A - datum
    Hs = np.where(cov, nan_lowpass(H, cfg["final_smooth_m"] / step), np.nan)
    shaped = np.zeros(len(grid))
    sh = {**SHAPE_DEFAULTS, **(cfg.get("shape") or {})}
    if sh["enabled"] and (work / sh["file"]).exists():
        # gaps in the heights are bridged for the solve only: stations without a height stay out of the file
        curv = measured_curvature(work / sh["file"], grid)
        closed = np.hypot(cl.e[-1] - cl.e[0], cl.n[-1] - cl.n[0]) < 5.0
        pad = min(int(1500 / step), len(grid) - 1) if closed else 0      # a lap is solved as a loop: no step at the start line
        full = np.interp(grid, grid[cov], H[cov], period=cl.length if closed else None)
        z, shaped = shape_profile(np.pad(full, pad, mode="wrap"), np.pad(curv, pad, mode="wrap"), step,
                                  float(sh["crossover_m"]), float(sh["smooth_m"]))
        z, shaped = z[pad:pad + len(grid)], shaped[pad:pad + len(grid)]
        print(f"measured shape: {100 * np.mean(shaped > 0.5):.0f} % of the lap; moves the road "
              f"{np.sqrt(np.nanmean((z - Hs) ** 2)):.2f} m RMS, {np.nanmax(np.abs(z - Hs)):.2f} m at most")
        if closed:      # the few metres no height reaches at the start line, where the car measured the shape: one pass
            near = gaussian_filter1d(np.pad(cov, pad, mode="wrap").astype(float), 20.0 / step)[pad:pad + len(grid)] > 0.02
            fill = ~cov & near & (shaped > 0.5)
            n, cov = np.where(fill, 1, n), cov | fill
        Hs = np.where(cov, z, np.nan)

    out = work / "data/road_profile.csv"
    with out.open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["station_m", "height_m", "n_passes", "spread_m"] + (["shaped"] if shaped.any() else []))
        for i in np.where(cov)[0]:
            wr.writerow([f"{grid[i]:.1f}", f"{Hs[i]:.3f}", int(n[i]), "" if np.isnan(spread[i]) else f"{spread[i]:.3f}"]
                        + ([f"{shaped[i]:.2f}"] if shaped.any() else []))

    print(f"{len(runs)} runs, {len(labels)} passes")
    for label, h in zip(labels, P):
        have = np.where(~np.isnan(h))[0]
        print(f"  {label:<44} {grid[have[0]] / 1000:6.2f} to {grid[have[-1]] / 1000:6.2f} km")
    covered = cov.sum() * step / 1000
    print(f"covered {covered:.2f} km of {cl.length / 1000:.2f} km; "
          f"{(n >= 3).sum() * step / 1000:.2f} km has 3 or more passes")
    if (n >= 2).any():
        print(f"agreement between passes (after alignment): median {np.nanmedian(spread):.2f} m, "
              f"worst 5 % above {np.nanpercentile(spread, 95):.2f} m")
    print(f"datum shift applied: {datum:+.1f} m (about +55 m is expected from ellipsoid to sea level)")
    print(f"wrote {out}")
    plot(work / "data/road_profile.png", grid, A, Hs, dem_prof, n, labels)


def plot(path, grid, A, H, dem_prof, n, labels):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cov = np.where(~np.isnan(H))[0]
    a, b = max(cov[0] - 100, 0), min(cov[-1] + 100, len(grid) - 1)
    km = grid[a:b] / 1000
    fig, (p1, p2) = plt.subplots(2, 1, figsize=(12, 7), height_ratios=[3, 1], sharex=True)
    for row in A:
        p1.plot(km, row[a:b], color="#999", lw=0.6, alpha=0.7)
    p1.plot(km, dem_prof[a:b], color="#d62728", lw=1.2, ls="--", label="open 30 m data (v1)")
    p1.plot(km, H[a:b], color="#1f77b4", lw=1.8, label="fused from drives")
    p1.plot([], [], color="#999", lw=0.6, label="individual passes, aligned")
    p1.set_ylabel("height (m)"); p1.legend(); p1.grid(alpha=.3); p1.set_title("Road height profile from logged drives")
    p2.fill_between(km, n[a:b], step="mid", color="#1f77b4", alpha=.5)
    p2.set_ylabel("passes"); p2.set_xlabel("distance from the start line (km)"); p2.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
