"""Compare trimmed car-run passes (tools/car_run_check.py output) with the built lap, per station.

    python tools/car_run_compare.py --build build/lap --out out/car_runs

Reads <out>/*_pass*_{fixes,baro,imu}.csv and *_gnss_epochs.csv, the built centreline, the map line
(data/course_centreline.csv), data/road_events.csv, data/pace_events.csv and data/pace_notes.csv.
Writes tables and plots to <out>. Stations: built lap stations, wrapped so the start line is 0 and the
last stretch before it is negative (the runs cross the line). Map stations are given beside them.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from pyproj import Transformer
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial import cKDTree

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TO_GRID = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
G = 9.80665
BIN = 10.0
RACE_C, REV_C, MOD_C, MEAN_C = "#2a6fbb", "#d0632b", "#444444", "#3b9b5b"


def nan_lowpass(x, sigma):
    ok = np.isfinite(x)
    num = gaussian_filter1d(np.where(ok, x, 0.0), sigma, mode="nearest")
    den = gaussian_filter1d(ok.astype(float), sigma, mode="nearest")
    return np.where(den > 0.05, num / np.maximum(den, 1e-9), np.nan)


class Lap:
    def __init__(self, build: Path):
        info = yaml.safe_load((build / "build_info.yaml").read_text())
        e0, n0 = TO_GRID.transform(info["origin_lon"], info["origin_lat"])
        c = pd.read_csv(build / "centreline.csv")
        self.L = float(info["length_m"])
        s = c["station_m"].to_numpy()
        self.s = np.where(s > self.L / 2, s - self.L, s)
        order = np.argsort(self.s)
        self.s = self.s[order]
        self.e = c["x_east"].to_numpy()[order] + e0
        self.n = c["y_north"].to_numpy()[order] + n0
        self.z = c["height_asl_m"].to_numpy()[order]
        self.w = c["width_m"].to_numpy()[order]
        self.smap = c["map_station_m"].to_numpy()[order]
        te, tn = np.gradient(self.e), np.gradient(self.n)
        l_ = np.hypot(te, tn)
        self.te, self.tn = te / l_, tn / l_
        # map line, for "is the build or the map nearer the car"
        m = pd.read_csv(ROOT / "data/course_centreline.csv")
        ms, me, mn = m["station_m"].to_numpy(), m["easting"].to_numpy(), m["northing"].to_numpy()
        keep = np.r_[True, np.diff(ms) > 0.01]
        ms, me, mn = ms[keep], me[keep], mn[keep]
        grid = np.arange(0, ms[-1], 1.0)
        self.map_e, self.map_n = np.interp(grid, ms, me), np.interp(grid, ms, mn)
        self.map_tree = cKDTree(np.c_[self.map_e, self.map_n])
        # signed offset of the map line from the built line (left of race direction +)
        d, j = self.map_tree.query(np.c_[self.e, self.n])
        de, dn = self.map_e[j] - self.e, self.map_n[j] - self.n
        self.map_off = -self.tn * de + self.te * dn

    def at(self, s, arr):
        return np.interp(s, self.s, arr)


def wrap(s, L):
    s = np.asarray(s, float)
    return np.where(s > L / 2, s - L, s)


def names():
    p = pd.read_csv(ROOT / "data/pace_notes.csv")
    return p["station_m"].to_numpy(float), p["corner"].tolist()


NS, NN = names()


def place(map_s):
    """Nearest named place, as 'Name +120 m'."""
    map_s = float(map_s)
    if map_s > 50000:
        return "Glencrutchery Road / Governor's approach" if map_s > 60000 else "?"
    k = int(np.argmin(np.abs(NS - map_s)))
    d = map_s - NS[k]
    return f"{NN[k]} {'+' if d >= 0 else '-'}{abs(d):.0f} m"


def load_passes(out: Path, L: float):
    P = []
    for f in sorted(out.glob("run_*_pass*_fixes.csv")):
        stem = f.name.replace("_fixes.csv", "")
        fx = pd.read_csv(f)
        fx["s"] = wrap(fx["station"], L)
        fx["s_fine"] = wrap(fx["s_fine"], L)
        b = pd.read_csv(out / f"{stem}_baro.csv"); b["s"] = wrap(b["station"], L)
        imu = pd.read_csv(out / f"{stem}_imu.csv"); imu["s"] = wrap(imu["station"], L)
        P.append(dict(name=stem, dir=fx["direction"].iloc[0], fx=fx, baro=b, imu=imu))
    return P


def bin_mean(s, v, edges):
    idx = np.digitize(s, edges) - 1
    ok = (idx >= 0) & (idx < len(edges) - 1) & np.isfinite(v)
    tot = np.bincount(idx[ok], v[ok], minlength=len(edges) - 1)
    cnt = np.bincount(idx[ok], minlength=len(edges) - 1)
    return np.where(cnt > 0, tot / np.maximum(cnt, 1), np.nan), cnt


# ----------------------------------------------------------------------------- 1. coverage
def coverage(P, lap, out):
    rows = []
    for p in P:
        fx = p["fx"]
        s = fx["s"].to_numpy()
        rows.append(dict(pass_=p["name"], direction=p["dir"], from_station=round(s.min()), to_station=round(s.max()),
                         from_map=round(lap.at(s.min(), lap.smap)), to_map=round(lap.at(s.max(), lap.smap)),
                         from_place=place(lap.at(s.min(), lap.smap)), to_place=place(lap.at(s.max(), lap.smap)),
                         length_m=round(s.max() - s.min()), duration_s=round((fx.t_ns.iloc[-1] - fx.t_ns.iloc[0]) / 1e9),
                         mean_kph=round(fx.speed_mps.mean() * 3.6), p10_kph=round(np.percentile(fx.speed_mps, 10) * 3.6),
                         max_kph=round(fx.speed_mps.max() * 3.6)))
    df = pd.DataFrame(rows)
    df.to_csv(out / "coverage.csv", index=False)
    return df


# ----------------------------------------------------------------------------- 2. GNSS quality
def gnss_quality(P, lap, out):
    rows = []
    for run in sorted({p["name"].split("_pass")[0] for p in P}):
        ep = pd.read_csv(out / f"{run}_gnss_epochs.csv")
        allf = pd.read_csv(out / f"{run}_all_fixes.csv")
        on = pd.concat([p["fx"] for p in P if p["name"].startswith(run)])
        t_on = on["t_ns"].to_numpy()
        # raw epochs on the course: nearest fix within 0.6 s
        j = np.searchsorted(t_on, ep["t_ns"]).clip(1, len(t_on) - 1)
        near = np.minimum(np.abs(t_on[j] - ep["t_ns"]), np.abs(t_on[j - 1] - ep["t_ns"])) < 6e8
        e_on = ep[near]
        rows.append(dict(run=run, fixes_on_course=len(on),
                         h_acc_med=on.h_acc_m.median(), h_acc_p95=on.h_acc_m.quantile(.95), h_acc_max=on.h_acc_m.max(),
                         v_acc_med=on.v_acc_m.median(), v_acc_max=on.v_acc_m.max(),
                         sats_used_med=on.sats_used.median(), sats_used_min=on.sats_used.min(),
                         raw_sats_med=e_on.sats.median(), signals_med=e_on.signals.median(),
                         cn0_mean_med=round(e_on.cn0_mean.median(), 1), cn0_top4_med=round(e_on.cn0_top4.median(), 1),
                         weak_share_med=round(e_on.cn0_weak_share.median(), 3),
                         adr_valid_share=round(e_on.adr_ok_share.mean(), 2), adr_slips_per_min=round(e_on.adr_slips.sum() / (len(e_on) / 60), 1),
                         l5_signals=int(e_on.l5_signals.sum()),
                         fix_gaps_over_1_5s=int((np.diff(allf.t_ns) > 1.5e9).sum()),
                         h_ell_decimals=int((allf.h_ellipsoid_m % 1 != 0).sum())))
        # per-station signal: weakest stretches (Cn0 dips, h_acc jumps)
        e_on = e_on.copy()
        e_on["s"] = np.interp(e_on["t_ns"], on["t_ns"].sort_values(), on.sort_values("t_ns")["s"])
        e_on.to_csv(out / f"{run}_gnss_on_course.csv", index=False)
    q = pd.DataFrame(rows)
    q.to_csv(out / "gnss_quality.csv", index=False)
    return q


def gnss_weak_places(P, lap, out):
    """Stations where the fix degrades: h_acc above its pass median by 2 m, or Cn0 (top 4) 3 dB below."""
    ep = pd.concat([pd.read_csv(f) for f in out.glob("run_*_gnss_on_course.csv")])
    fx = pd.concat([p["fx"].assign(dir=p["dir"]) for p in P])
    edges = np.arange(-900, 12400, 100.0)
    cn0, _ = bin_mean(ep["s"].to_numpy(), ep["cn0_top4"].to_numpy(), edges)
    hacc, _ = bin_mean(fx["s"].to_numpy(), fx["h_acc_m"].to_numpy(), edges)
    sats, _ = bin_mean(fx["s"].to_numpy(), fx["sats_used"].to_numpy(), edges)
    df = pd.DataFrame(dict(s0=edges[:-1], cn0_top4=cn0, h_acc=hacc, sats=sats))
    df["map_station"] = lap.at(df.s0 + 50, lap.smap).round()
    df["place"] = [place(m) for m in df.map_station]
    df.to_csv(out / "gnss_by_100m.csv", index=False)
    return df


# ----------------------------------------------------------------------------- 3. lateral / centreline
def lateral(P, lap, out):
    edges = np.arange(-900, 12400, BIN)
    mid = edges[:-1] + BIN / 2
    res = {"race": [], "reverse": []}
    for p in P:
        fx = p["fx"]
        v, c = bin_mean(fx["s_fine"].to_numpy(), fx["lateral"].to_numpy(), edges)
        res[p["dir"]].append(v)
    lat = {k: (np.nanmean(np.vstack(v), axis=0) if v else np.full(len(mid), np.nan)) for k, v in res.items()}
    # 1 Hz fixes are 12-20 m apart: fill 10 m bins between neighbours, then smooth over 50 m
    sm = {k: nan_lowpass(v, 2.5) for k, v in lat.items()}
    w = lap.at(mid, lap.w)
    lane = w / 4.0                                     # middle of the left-hand lane, two-lane road
    df = pd.DataFrame(dict(s=mid, map_station=lap.at(mid, lap.smap).round(), width=w,
                           lat_race=sm["race"], lat_rev=sm["reverse"], lane_expected=lane,
                           map_line_off=lap.at(mid, lap.map_off)))
    both = df.lat_race.notna() & df.lat_rev.notna()
    df["mean_both"] = np.where(both, (df.lat_race + df.lat_rev) / 2, np.nan)        # lane offset cancels
    df["half_diff"] = np.where(both, (df.lat_race - df.lat_rev) / 2, np.nan)       # = lane offset
    # single direction: subtract the expected lane offset
    df["resid_race"] = df.lat_race - lane
    df["resid_rev"] = df.lat_rev + lane
    df["resid_best"] = np.where(both, df.mean_both, np.where(df.lat_rev.notna(), df.resid_rev, df.resid_race))
    df.to_csv(out / "lateral_by_10m.csv", index=False)
    return df


# ----------------------------------------------------------------------------- 4. elevation
def elevation(P, lap, out, lag_s=0.0):
    """Per pass: barometric height (cabin-airflow term removed) on a 2 m grid, minus the built road height,
    long-wavelength drift removed (the baro level is free; GNSS sets it, the build sets the datum)."""
    step = 2.0
    grid = np.arange(-900, 12400, step)
    zb = lap.at(grid, lap.z)
    out_rows, passes = [], []
    for p in P:
        b = p["baro"]
        t = b["t_ns"].to_numpy(float)
        s = b["s"].to_numpy()
        h = b["h_baro_corr"].to_numpy()
        if lag_s:
            # the sensor reports late: the height read at time t belongs to t - lag
            s = np.interp(t - lag_s * 1e9, t, s)
        v, c = bin_mean(s, h, np.r_[grid - step / 2, grid[-1] + step / 2])
        have = c > 0
        if have.sum() < 50:
            continue
        v = np.where(have, v, np.nan)
        span = (grid >= s.min()) & (grid <= s.max())
        vi = np.where(span, np.interp(grid, grid[have], v[have]), np.nan)
        d = vi - zb
        drift = nan_lowpass(d, 400 / step)            # longer than 1 km: level and weather, not road shape
        r = d - drift
        passes.append(dict(name=p["name"], dir=p["dir"], h=vi - drift, resid=r))
    R = {k: np.vstack([q["resid"] for q in passes if q["dir"] == k]) for k in ("race", "reverse")}
    rr = {k: np.nanmean(v, axis=0) if len(v) else np.full(len(grid), np.nan) for k, v in R.items()}
    df = pd.DataFrame(dict(s=grid, map_station=lap.at(grid, lap.smap).round(), z_built=zb,
                           d_race=rr["race"], d_rev=rr["reverse"]))
    both = df.d_race.notna() & df.d_rev.notna()
    df["d_mean"] = np.where(both, (df.d_race + df.d_rev) / 2, np.where(df.d_rev.notna(), df.d_rev, df.d_race))
    df["n_dir"] = both.astype(int) + 1
    df.to_csv(out / "elevation_by_2m.csv", index=False)
    return df, passes, grid


def elevation_lag_scan(P, lap, out):
    rows = []
    for lag in np.round(np.arange(-0.5, 3.01, 0.25), 2):
        df, _, _ = elevation(P, lap, out, lag_s=lag)
        both = df.d_race.notna() & df.d_rev.notna()
        x = (df.d_race - df.d_rev)[both]
        rows.append(dict(lag_s=lag, rms_race_minus_rev=float(np.sqrt(np.mean(x ** 2))),
                         rms_rev_vs_build=float(np.sqrt(np.nanmean(df.d_rev ** 2)))))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- 5. vertical acceleration
def vertical(P, lap, out):
    """Low-band vertical acceleration (crests, dips: <2 Hz) measured vs predicted from the built profile at the
    car's own speed; and the bump band (0.5-20 Hz) roughness per 10 m."""
    edges = np.arange(-900, 12400, BIN)
    mid = edges[:-1] + BIN / 2
    zs = gaussian_filter1d(lap.z, 3.0)                # built profile on 1 m stations, a touch of smoothing
    dz = np.gradient(zs, lap.s)
    d2z = np.gradient(dz, lap.s)
    per = []
    for p in P:
        imu = p["imu"]
        s = imu["s"].to_numpy()
        v = imu["speed"].to_numpy()
        t = imu["t"].to_numpy() / 1e9
        a_long = np.gradient(gaussian_filter1d(v, 5), t)
        sgn = 1 if p["dir"] == "race" else -1
        pred = np.interp(s, lap.s, d2z) * v ** 2 + np.interp(s, lap.s, dz) * sgn * a_long
        meas = imu["az_lo"].to_numpy()
        lo, _ = bin_mean(s, meas, edges)
        pr, _ = bin_mean(s, pred, edges)
        rms, _ = bin_mean(s, imu["az_rms"].to_numpy(), edges)
        pk, _ = bin_mean(s, imu["az_pk"].to_numpy(), edges)
        # peak per bin, not mean of peaks
        idx = np.digitize(s, edges) - 1
        okk = (idx >= 0) & (idx < len(mid))
        pkmax = np.full(len(mid), np.nan)
        np.fmax.at(pkmax, idx[okk], imu["az_pk"].to_numpy()[okk])
        sp, _ = bin_mean(s, v, edges)
        per.append(dict(name=p["name"], dir=p["dir"], lo=lo, pred=pr, rms=rms, pk=pkmax, v=sp))
    return mid, per


def bump_list(mid, per, lap, out, thr_g=0.25, ratio=2.5):
    """Bumps: 10 m bins whose bump-band peak is well above the local level and above an absolute floor."""
    rows = []
    for q in per:
        pk = q["pk"] / G
        base = pd.Series(pk).rolling(41, center=True, min_periods=5).median().to_numpy()
        hit = np.isfinite(pk) & (pk > thr_g) & (pk > ratio * base)
        # one row per hit cluster, at its peak
        i = 0
        while i < len(hit):
            if hit[i]:
                j = i
                while j + 1 < len(hit) and (hit[j + 1] or (j + 2 < len(hit) and hit[j + 2])):
                    j += 1
                k = i + int(np.nanargmax(pk[i:j + 1]))
                rows.append(dict(pass_=q["name"], direction=q["dir"], s=mid[k], map_station=round(lap.at(mid[k], lap.smap)),
                                 peak_g=round(pk[k], 2), local_g=round(base[k], 3), rms_g=round(q["rms"][k] / G, 3),
                                 speed_kph=round(q["v"][k] * 3.6), length_m=(j - i + 1) * BIN))
                i = j + 1
            i += 1
    b = pd.DataFrame(rows)
    if len(b):
        b["place"] = [place(m) for m in b.map_station]
    return b


def match_bumps(b, tol=25.0):
    """Group bumps seen in more than one pass (within tol metres)."""
    if b.empty:
        return b
    b = b.sort_values("s").reset_index(drop=True)
    grp = np.r_[0, np.cumsum(np.diff(b.s) > tol)]
    b["grp"] = grp
    agg = b.groupby("grp").agg(s=("s", "mean"), map_station=("map_station", "mean"), passes=("pass_", "nunique"),
                               dirs=("direction", lambda x: ",".join(sorted(set(x)))), peak_g=("peak_g", "max"),
                               mean_peak_g=("peak_g", "mean"), speed_kph=("speed_kph", "mean"), place=("place", "first"))
    return agg.round(1)


# ----------------------------------------------------------------------------- 6. roll / camber and grade
def car_frame(imus, fxs):
    """Car axes in the phone (fixed mount) from raw specific force: up = mean of the accelerometer over the run
    (both directions, so slopes cancel); forward = the horizontal axis that follows the GNSS speed change;
    left = up x forward. GRV is not used here: at road speed its gravity estimate leans with cornering."""
    A, AL, AC = [], [], []
    for imu in imus:
        a_dev = imu[["lx", "ly", "lz"]].to_numpy() + G * imu[["gx", "gy", "gz"]].to_numpy()
        A.append(a_dev)
    up = np.vstack(A).mean(axis=0); up /= np.linalg.norm(up)
    for imu, a_dev in zip(imus, A):
        t = imu["t"].to_numpy() / 1e9
        v = imu["speed"].to_numpy()
        AL.append(np.gradient(gaussian_filter1d(v, 10), t))
        w = imu[["wx", "wy", "wz"]].to_numpy() @ up
        AC.append(v * w)
    Ah = [a - np.outer(a @ up, up) for a in A]
    sm = lambda x: gaussian_filter1d(x, 10, axis=0)
    X = np.vstack([np.c_[sm(al), sm(ac)] for al, ac in zip(AL, AC)])
    Y = np.vstack([sm(h) for h in Ah])
    Y = Y - Y.mean(axis=0)
    coef, *_ = np.linalg.lstsq(X - X.mean(axis=0), Y, rcond=None)
    fwd = coef[0] - (coef[0] @ up) * up; fwd /= np.linalg.norm(fwd)
    left = np.cross(up, fwd)
    lat_axis = coef[1] / np.linalg.norm(coef[1])
    return up, fwd, left, float(lat_axis @ left), A, AL, AC


def roll(P, lap, out):
    """Crossfall and grade from the accelerometer: sideways specific force minus the cornering acceleration
    (speed x yaw rate) is g x sin(roll); forward specific force minus dv/dt is g x sin(pitch)."""
    edges = np.arange(-900, 12400, BIN)
    rows, per = [], []
    runs = sorted({p["name"].split("_pass")[0] for p in P})
    for run in runs:
        PP = [p for p in P if p["name"].startswith(run)]
        up, fwd, left, chk, A, AL, AC = car_frame([p["imu"] for p in PP], [p["fx"] for p in PP])
        # GNSS speed lags the accelerometer: find the lag that best lines dv/dt up with forward force
        allf = np.concatenate([gaussian_filter1d(a @ fwd, 10) for a in A])
        best = (0, -1)
        for lag in range(-20, 21):
            al = np.concatenate([np.roll(x, -lag) for x in AL])
            r = np.corrcoef(allf, al)[0, 1]
            if r > best[1]:
                best = (lag, r)
        lag = best[0]
        # body roll and pitch per g: one fit per run over all its passes (short passes cannot fit it alone)
        hp = lambda x: x - gaussian_filter1d(x, 300)
        xr, yr, xp, yp = [], [], [], []
        for a_dev, al, ac in zip(A, AL, AC):
            al = np.roll(al, -lag); ac = np.roll(ac, -lag)
            rolld = np.degrees(np.arcsin(np.clip((a_dev @ left - ac) / G, -1, 1)))
            pitch = np.degrees(np.arcsin(np.clip((a_dev @ fwd - al) / G, -1, 1)))
            xr.append(hp(gaussian_filter1d(ac / G, 10))); yr.append(hp(gaussian_filter1d(rolld, 10)))
            xp.append(hp(gaussian_filter1d(al / G, 10))); yp.append(hp(gaussian_filter1d(pitch, 10)))
        k_roll = float(np.polyfit(np.concatenate(xr), np.concatenate(yr), 1)[0])
        k_pitch = float(np.polyfit(np.concatenate(xp), np.concatenate(yp), 1)[0])
        for p, a_dev, al, ac in zip(PP, A, AL, AC):
            al = np.roll(al, -lag); ac = np.roll(ac, -lag)
            f_fwd, f_left = a_dev @ fwd, a_dev @ left
            sgr = np.clip((f_fwd - al) / G, -1, 1)
            srl = np.clip((f_left - ac) / G, -1, 1)
            pitch = np.degrees(np.arcsin(sgr)); rolld = np.degrees(np.arcsin(srl))
            roll_c = rolld - k_roll * ac / G
            pitch_c = pitch - k_pitch * al / G
            s = p["imu"]["s"].to_numpy()
            sm1 = lambda x: gaussian_filter1d(x, 10)      # 1 s
            rb, _ = bin_mean(s, sm1(roll_c), edges)
            pb, _ = bin_mean(s, sm1(pitch_c), edges)
            lg, _ = bin_mean(s, ac / G, edges)
            straight = np.abs(sm1(ac)) < 0.03 * G
            sgn = 1 if p["dir"] == "race" else -1
            rows.append(dict(pass_=p["name"], dir=p["dir"], speed_lag_s=lag / 10, lag_r=round(best[1], 3),
                             lateral_axis_check=round(chk, 3), roll_per_g=round(k_roll, 2), pitch_per_g=round(k_pitch, 2),
                             roll_mean=round(float(np.mean(roll_c)), 2), pitch_mean=round(float(np.mean(pitch_c)), 2),
                             roll_sd_straight=round(float(np.std(sm1(roll_c)[straight])), 2)))
            per.append(dict(name=p["name"], dir=p["dir"], roll=rb, pitch=pb, lat_g=lg,
                            grade=sgn * np.tan(np.radians(pb))))
    return pd.DataFrame(rows), per, edges[:-1] + BIN / 2


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    out = a.out
    lap = Lap(a.build)
    P = load_passes(out, lap.L)
    summary = {}

    cov = coverage(P, lap, out)
    print(cov.to_string())
    q = gnss_quality(P, lap, out)
    print(q.T.to_string())
    gw = gnss_weak_places(P, lap, out)

    # lateral
    lat = lateral(P, lap, out)
    both = lat.mean_both.notna()
    summary["lateral"] = dict(
        overlap_m=int(both.sum() * BIN),
        half_diff_median=float(lat.half_diff[both].median()), half_diff_sd=float(lat.half_diff[both].std()),
        lane_expected_median=float(lat.lane_expected[both].median()),
        mean_both_median=float(lat.mean_both[both].median()), mean_both_sd=float(lat.mean_both[both].std()),
        mean_both_abs_p95=float(lat.mean_both[both].abs().quantile(.95)),
        resid_rev_median=float(lat.resid_rev.median()), resid_rev_sd=float(lat.resid_rev.std()),
        resid_rev_abs_p95=float(lat.resid_rev.abs().quantile(.95)),
        resid_race_median=float(lat.resid_race.median()), resid_race_sd=float(lat.resid_race.std()))
    print(json.dumps(summary["lateral"], indent=1))

    # elevation: lag scan, then the chosen lag
    scan = elevation_lag_scan(P, lap, out)
    scan.to_csv(out / "baro_lag_scan.csv", index=False)
    print(scan.to_string())
    lag = float(scan.loc[scan.rms_race_minus_rev.idxmin(), "lag_s"])
    el, passes, grid = elevation(P, lap, out, lag_s=lag)
    summary["elevation"] = dict(lag_s=lag, rms_rev=float(np.sqrt(np.nanmean(el.d_rev ** 2))),
                                rms_race=float(np.sqrt(np.nanmean(el.d_race ** 2))),
                                rms_race_minus_rev=float(scan.rms_race_minus_rev.min()))
    print(summary["elevation"])

    mid, per = vertical(P, lap, out)
    bumps = bump_list(mid, per, lap, out)
    bumps.to_csv(out / "bumps_per_pass.csv", index=False)
    mb = match_bumps(bumps)
    mb.to_csv(out / "bumps_matched.csv", index=False)

    rl, rper, rmid = roll(P, lap, out)
    rl.to_csv(out / "roll_fit.csv", index=False)
    print(rl.to_string())

    # save per-station vertical tables
    vt = pd.DataFrame(dict(s=mid, map_station=lap.at(mid, lap.smap).round()))
    for q_ in per:
        tag = q_["name"].replace("run_20261213_", "")
        vt[f"lo_{tag}"] = q_["lo"]; vt[f"pred_{tag}"] = q_["pred"]; vt[f"rms_{tag}"] = q_["rms"]
        vt[f"pk_{tag}"] = q_["pk"]; vt[f"v_{tag}"] = q_["v"]
    vt.to_csv(out / "vertical_by_10m.csv", index=False)
    rt = pd.DataFrame(dict(s=rmid, map_station=lap.at(rmid, lap.smap).round()))
    for q_ in rper:
        tag = q_["name"].replace("run_20261213_", "")
        rt[f"roll_{tag}"] = q_["roll"]; rt[f"latg_{tag}"] = q_["lat_g"]; rt[f"grade_{tag}"] = q_["grade"]
    rt.to_csv(out / "roll_by_10m.csv", index=False)
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    import pickle
    with (out / "state.pkl").open("wb") as f:
        pickle.dump(dict(mid=mid, per=per, rper=rper, rmid=rmid, passes=passes, grid=grid), f)


if __name__ == "__main__":
    main()
