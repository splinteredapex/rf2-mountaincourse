"""Check a phone-logged car run (SplinteredApex Course Logger) against the built lap.

    python tools/car_run_check.py --build build/lap --out out/car_runs RUN_DIR [RUN_DIR ...]

Read-only on the inputs. Writes per-run and per-station tables and plots to --out (not committed):
the run map-matched to the built centreline, trimmed to the course, with lateral offset, GNSS
height, barometric height, vertical-acceleration roughness and roll, all keyed by station.

Run folders are untrusted data: they are only read with pandas, nothing in them is executed.
Positions are never written out, only stations and offsets along the course.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from pyproj import Transformer
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, sosfiltfilt
from scipy.spatial import cKDTree

TO_GRID = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
G = 9.80665


# ----------------------------------------------------------------------------- course
class Course:
    """Built centreline (1 m stations), in British National Grid, with map stations and road height."""

    def __init__(self, build: Path):
        info = yaml.safe_load((build / "build_info.yaml").read_text())
        e0, n0 = TO_GRID.transform(info["origin_lon"], info["origin_lat"])
        c = pd.read_csv(build / "centreline.csv")
        self.s = c["station_m"].to_numpy()
        self.e = c["x_east"].to_numpy() + e0
        self.n = c["y_north"].to_numpy() + n0
        self.z = c["height_asl_m"].to_numpy()
        self.zup = c["z_up"].to_numpy()
        self.width = c["width_m"].to_numpy()
        self.smap = c["map_station_m"].to_numpy()
        h = np.radians(c["heading_deg"].to_numpy())
        # heading_deg: compass-like? derive the tangent from the points to be safe
        te, tn = np.gradient(self.e), np.gradient(self.n)
        L = np.hypot(te, tn)
        self.te, self.tn = te / L, tn / L
        self.length = float(self.s[-1])
        self.tree = cKDTree(np.c_[self.e, self.n])

    def match(self, e, n, max_d=40.0):
        """Map-match a time series: nearest candidates, kept continuous along the course."""
        out_i = np.full(len(e), -1)
        prev = None
        for k in range(len(e)):
            idx = self.tree.query_ball_point([e[k], n[k]], max_d)
            if not idx:
                prev = None
                continue
            idx = np.array(idx)
            d = np.hypot(self.e[idx] - e[k], self.n[idx] - n[k])
            if prev is not None:
                ds = np.abs(self.s[idx] - self.s[prev])
                ds = np.minimum(ds, self.length - ds)
                # penalise a jump along the course much more than a sideways distance
                cost = d + np.where(ds > 80, 1000.0, 0.0)
            else:
                cost = d
            j = idx[np.argmin(cost)]
            out_i[k] = j
            prev = j
        return out_i

    def lateral(self, i, e, n):
        """Signed offset, left of the race direction positive."""
        de, dn = e - self.e[i], n - self.n[i]
        return -self.tn[i] * de + self.te[i] * dn


# ----------------------------------------------------------------------------- runs
def load_fixes(run: Path, course: Course) -> pd.DataFrame:
    f = pd.read_csv(run / "location.csv")
    e, n = TO_GRID.transform(f["lon"].to_numpy(), f["lat"].to_numpy())
    i = course.match(e, n)
    f["ok_match"] = i >= 0
    i = np.where(i < 0, 0, i)
    f["station"] = course.s[i]
    f["map_station"] = course.smap[i]
    f["lateral"] = np.where(f["ok_match"], course.lateral(i, e, n), np.nan)
    f["road_half_width"] = course.width[i] / 2
    # direction along the course from the station trend
    ds = np.gradient(f["station"].to_numpy())
    ds = np.where(np.abs(ds) > course.length / 2, 0, ds)
    f["dir"] = np.sign(gaussian_filter1d(ds, 2))
    f = f.drop(columns=["lat", "lon"])                # no positions past this point
    f["_e"], f["_n"] = e, n
    return f


def trim(f: pd.DataFrame, max_lat=12.0, min_speed=2.0, min_len_m=300.0):
    """On-course passes: matched, near the line, moving, one direction. Returns list of index arrays."""
    on = f["ok_match"] & (f["lateral"].abs() <= max_lat) & (f["speed_mps"] >= min_speed)
    s = f["station"].to_numpy()
    d = f["dir"].to_numpy()
    passes, cur = [], []
    for k in range(len(f)):
        if on.iloc[k] and d[k] != 0 and (not cur or (d[k] == d[cur[-1]] and abs(s[k] - s[cur[-1]]) < 120)):
            cur.append(k)
        else:
            if cur:
                passes.append(cur)
            cur = [k] if (on.iloc[k] and d[k] != 0) else []
    if cur:
        passes.append(cur)
    out = []
    for p in passes:
        p = np.array(p)
        if abs(s[p[-1]] - s[p[0]]) >= min_len_m:
            out.append(p)
    return out


def load_sensors(run: Path) -> dict[str, pd.DataFrame]:
    s = pd.read_csv(run / "sensors.csv.gz")
    return {k: g.drop(columns="sensor").sort_values("t_ns").reset_index(drop=True) for k, g in s.groupby("sensor")}


def rate_report(sens: dict[str, pd.DataFrame], t0, t1) -> list[dict]:
    rows = []
    for k, g in sens.items():
        t = g["t_ns"].to_numpy()
        t = t[(t >= t0) & (t <= t1)]
        dt = np.diff(t) / 1e6
        if len(dt) == 0:
            continue
        med = np.median(dt)
        rows.append(dict(sensor=k, samples=len(t), rate_hz=round(1000 / med, 1), mean_rate_hz=round(len(t) / ((t[-1] - t[0]) / 1e9), 1),
                         dt_p99_ms=round(np.percentile(dt, 99), 2), max_gap_ms=round(dt.max(), 1),
                         gaps_over_5x=int((dt > 5 * med).sum()), gaps_over_100ms=int((dt > 100).sum())))
    return rows


def baro_height(baro: pd.DataFrame, rate_hz=10):
    step = int(1e9 / rate_hz)
    b = baro.groupby(baro["t_ns"] // step).agg(t_ns=("t_ns", "mean"), p=("x", "median"))
    h = 44330.0 * (1.0 - (b["p"].to_numpy() / 1013.25) ** (1 / 5.255))
    return b["t_ns"].to_numpy(dtype=float), h, b["p"].to_numpy()


def quat_to_rot(q):
    """Android rotation vector (x, y, z, w) -> rotation matrices, device -> world (ENU-like, game frame)."""
    x, y, z, w = q.T
    R = np.empty((len(q), 3, 3))
    R[:, 0, 0] = 1 - 2 * (y * y + z * z); R[:, 0, 1] = 2 * (x * y - z * w); R[:, 0, 2] = 2 * (x * z + y * w)
    R[:, 1, 0] = 2 * (x * y + z * w); R[:, 1, 1] = 1 - 2 * (x * x + z * z); R[:, 1, 2] = 2 * (y * z - x * w)
    R[:, 2, 0] = 2 * (x * z - y * w); R[:, 2, 1] = 2 * (y * z + x * w); R[:, 2, 2] = 1 - 2 * (x * x + y * y)
    return R


def analyse_run(run: Path, course: Course, out: Path):
    name = run.name
    f = load_fixes(run, course)
    passes = trim(f)
    sens = load_sensors(run)
    t_all0, t_all1 = f["t_ns"].min(), f["t_ns"].max()
    rates = rate_report(sens, t_all0, t_all1)

    # Barometric height (10 Hz), with the cabin airflow term (fuse_drives: k = 0.018 s^2/m on this phone)
    tb, hb, pb = baro_height(sens["BARO"])
    v_b = np.interp(tb, f["t_ns"], f["speed_mps"].fillna(0))
    hb_corr = hb - 0.018 * v_b ** 2

    # Vertical acceleration in the world frame: rotate ACC by the game rotation vector (gravity is world z).
    acc, grv = sens["ACC"], sens["GRV"]
    q = np.c_[[np.interp(acc["t_ns"], grv["t_ns"], grv[c]) for c in "xyzw"]].T
    q /= np.linalg.norm(q, axis=1)[:, None]
    R = quat_to_rot(q)
    a_dev = acc[["x", "y", "z"]].to_numpy()
    a_w = np.einsum("nij,nj->ni", R, a_dev)
    ta = acc["t_ns"].to_numpy(dtype=float)
    fs = 1e9 / np.median(np.diff(ta))
    az = a_w[:, 2] - G
    # bump band: 0.5-20 Hz (car body heave and pitch from road, not slow hills or engine buzz)
    sos = butter(4, [0.5, 20], btype="band", fs=fs, output="sos")
    az_b = sosfiltfilt(sos, az)
    # Roll of the device about the direction of travel: from the gravity direction in the device frame.
    # Phone is mounted fixed; roll relative to the car's mean attitude gives body roll + road crossfall.
    grav_dev = np.einsum("nji,j->ni", R, np.array([0, 0, 1.0]))   # world up in device coords
    lin_dev = a_dev - G * grav_dev                                  # acceleration without gravity, device frame
    gyr = sens["GYR"]
    w_dev = np.c_[[np.interp(ta, gyr["t_ns"], gyr[c]) for c in "xyz"]].T
    # heave band for crests and dips at road speed: below 2 Hz, slow attitude error removed
    sos_lo = butter(2, [0.03, 2.0], btype="band", fs=fs, output="sos")
    az_lo = sosfiltfilt(sos_lo, az)

    rows = []
    for k, p in enumerate(passes):
        fp = f.iloc[p]
        t0, t1 = fp["t_ns"].iloc[0], fp["t_ns"].iloc[-1]
        direction = "race" if fp["dir"].median() > 0 else "reverse"
        # station at any time, from the fixes (1 Hz), refined with speed integration between fixes
        tt = fp["t_ns"].to_numpy(dtype=float)
        ss = fp["station"].to_numpy(dtype=float)
        # GNSS station is noisy along-track (~3 m); integrate speed and pin to fixes with a low-pass
        sp = fp["speed_mps"].to_numpy()
        sgn = 1 if direction == "race" else -1
        integ = np.r_[0, np.cumsum(0.5 * (sp[1:] + sp[:-1]) * np.diff(tt) / 1e9)] * sgn
        offs = gaussian_filter1d(ss - integ, 5, mode="nearest")
        s_fix = integ + offs

        def station_at(t):
            return np.interp(t, tt, s_fix)

        m = (ta >= t0) & (ta <= t1)
        rows.append(dict(run=name, pass_no=k + 1, direction=direction, t0=t0, t1=t1,
                         from_station=round(min(ss[0], ss[-1])), to_station=round(max(ss[0], ss[-1])),
                         from_map=round(min(fp["map_station"].iloc[0], fp["map_station"].iloc[-1])),
                         to_map=round(max(fp["map_station"].iloc[0], fp["map_station"].iloc[-1])),
                         length_m=round(abs(ss[-1] - ss[0])), duration_s=round((t1 - t0) / 1e9),
                         speed_mean_kph=round(fp["speed_mps"].mean() * 3.6, 1),
                         speed_max_kph=round(fp["speed_mps"].max() * 3.6, 1),
                         speed_p10_kph=round(np.percentile(fp["speed_mps"], 10) * 3.6, 1)))
        fp = fp.assign(s_fine=s_fix, pass_no=k + 1, direction=direction)
        fp.drop(columns=["_e", "_n"]).to_csv(out / f"{name}_pass{k + 1}_fixes.csv", index=False)

        # high-rate series on stations
        mb = (tb >= t0) & (tb <= t1)
        pd.DataFrame(dict(t_ns=tb[mb], station=station_at(tb[mb]), h_baro=hb[mb], h_baro_corr=hb_corr[mb], p_hpa=pb[mb],
                          speed=np.interp(tb[mb], tt, sp))).to_csv(out / f"{name}_pass{k + 1}_baro.csv", index=False)
        # acc decimated to 100 Hz windows: RMS and peak in 0.1 s blocks
        ta_m, az_m = ta[m], az_b[m]
        blk = ((ta_m - ta_m[0]) // 1e8).astype(int)
        df = pd.DataFrame(dict(b=blk, t=ta_m, az=az_m, az_lo=az_lo[m], gx=grav_dev[m, 0], gy=grav_dev[m, 1], gz=grav_dev[m, 2],
                               lx=lin_dev[m, 0], ly=lin_dev[m, 1], lz=lin_dev[m, 2],
                               wx=w_dev[m, 0], wy=w_dev[m, 1], wz=w_dev[m, 2]))
        df["az2"] = df["az"] ** 2
        df["azabs"] = df["az"].abs()
        agg = df.groupby("b").agg(t=("t", "mean"), az2=("az2", "mean"), az_pk=("azabs", "max"), az_lo=("az_lo", "mean"),
                                  gx=("gx", "mean"), gy=("gy", "mean"), gz=("gz", "mean"),
                                  lx=("lx", "mean"), ly=("ly", "mean"), lz=("lz", "mean"),
                                  wx=("wx", "mean"), wy=("wy", "mean"), wz=("wz", "mean"))
        agg["az_rms"] = np.sqrt(agg.pop("az2"))
        agg["station"] = station_at(agg["t"])
        agg["speed"] = np.interp(agg["t"], tt, sp)
        agg.to_csv(out / f"{name}_pass{k + 1}_imu.csv", index=False)
    pd.DataFrame(rows).to_csv(out / f"{name}_passes.csv", index=False)
    pd.DataFrame(rates).to_csv(out / f"{name}_rates.csv", index=False)
    # the whole run's fixes (stations only) for the quality summary
    f.drop(columns=["_e", "_n"]).to_csv(out / f"{name}_all_fixes.csv", index=False)
    return rows, rates


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--build", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    course = Course(a.build)
    for r in a.runs:
        rows, rates = analyse_run(r, course, a.out)
        print(r.name)
        for x in rows:
            print("  ", {k: v for k, v in x.items() if k not in ("t0", "t1")})
        for x in rates:
            print("  ", x)


if __name__ == "__main__":
    main()
