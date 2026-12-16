"""Measured road crossfall (tilt) from the phone accelerometer in Chris's car runs.

    python tools/car_run_crossfall.py work/car_runs/run_A work/car_runs/run_B [...] \
        --out out/crossfall --table data/crossfall_measured_<date>.csv [--inject-test]

Give every run folder each time: the tool re-solves all runs together (mount per run, body roll per g for the car,
tilt per 10 m of map station), so new runs merge with earlier ones by being listed. Either direction, any part of
the lap, partial coverage: each stretch is reported with what it has and what it lacks.

Conventions (shared by the crossfall work):
- Stations: map_station_m, distance along the current data/course_centreline.csv. Runs are map-matched to that line.
- Race-direction frame. tilt_pct > 0: the LEFT side is up (the road falls to the right), as build_track's `tilt`.
  Height at offset o (left +) = z_centre - crown*|o| + tilt*o, crown 2.5 % in the model.
- UK traffic keeps left. A race pass measures vehicle-left-up = tilt - crown + mount; a reverse pass measures
  -tilt - crown + mount. Half their difference is tilt, free of mount and crown; half the sum is mount - crown.

Method, per run (phone fixed in its mount):
1. Sensors averaged to 50 Hz. GNSS fixes map-matched; on-course passes trimmed (moving, near the line, one direction).
2. Car axes in the phone: up = mean specific force while moving; forward = the horizontal axis that follows the GNSS
   speed change (fitted with the GNSS speed lag); left = up x forward. Gyro bias from the standstills.
3. Vehicle-left-up slope y = tan(asin((f.left - v * yaw_rate) / g)), in percent, smoothed 0.25 s.
   It still holds body roll, k x lateral acceleration.
4. Body roll per g, k, from the sum of the two directions over the same bins (the tilt cancels exactly, so the
   fit cannot absorb banking; the leverage is the speed difference between directions). Other estimators
   (on-course fit = the known trap, off-course driving, tight low-speed turns) are reported beside it.
5. Mount constant c = mount - crown per run, from that run's two-direction bins; else from a standstill link
   to another run; else (flagged) from "mean tilt over the pass is zero" with a wide sigma.
6. tilt per bin: both directions = mean of race and reverse estimates (c cancels within a run);
   one direction = d * (y - k * a - c), with c's sigma and the crown variation carried in sigma.

Read-only on the run folders (pandas only; nothing in them is executed). Writes only to --out and --table.
No positions and no clock times are written: tables are keyed by map station.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
G = 9.80665
FS = 50.0                     # working rate, Hz
BIN = 10.0                    # station bin, m
SOURCE = "phone accelerometer, car runs"
K_PRIOR = 2.5                 # body roll per g used only inside the yaw fit (high-passed; insensitive to it)
# Review of 15 Dec (docs/crossfall.md, "Post-hoc holds and terms"); all three are POST-HOC, added after the first table was seen.
LANE_MIN_M = 1.0              # each car this far inside its own half (left of the map line in the race direction, right
                              # in reverse), or the bin is lane-flagged: its crown is not measured and its tilt takes
LANE_CROWN_PCT = 2.5          # a lane term: crown/2 both ways (one car on the crown line), the whole crown one way
STOP_V = 2.0                  # an on-course stop: speed under STOP_V m/s for STOP_MIN_S s or more; bins within
STOP_MIN_S = 5.0              # STOP_REACH_M of it are flagged "stop" (the car pulls away from rest there: Bray Hill
STOP_REACH_M = 100.0          # bottom, 13 Dec, read about 2 % off its at-rest slope for 30 m)


# ----------------------------------------------------------------------------- small helpers
def nan_smooth(x, sigma):
    """Gaussian smoothing that ignores NaN (sigma in samples)."""
    x = np.asarray(x, float)
    ok = np.isfinite(x)
    if sigma <= 0:
        return x.copy()
    num = gaussian_filter1d(np.where(ok, x, 0.0), sigma, mode="nearest")
    den = gaussian_filter1d(ok.astype(float), sigma, mode="nearest")
    return np.where(den > 0.2, num / np.maximum(den, 1e-9), np.nan)


def pct_from_force(f_left_minus_acc):
    """Specific force left minus the cornering acceleration (m/s^2) -> slope of the vehicle's left side, percent."""
    return 100.0 * np.tan(np.arcsin(np.clip(f_left_minus_acc / G, -0.99, 0.99)))


def deg_per_g(k_pct):
    return float(np.degrees(np.arctan(k_pct / 100.0)))


def runs_of(mask):
    """(start, stop) index pairs of True runs in a boolean array."""
    m = np.r_[False, np.asarray(mask, bool), False].astype(int)
    d = np.diff(m)
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


# ----------------------------------------------------------------------------- course
class Course:
    """The map line (data/course_centreline.csv) every metre, in British National Grid, with signed curvature."""

    def __init__(self, path: Path = ROOT / "data/course_centreline.csv", widths: Path | None = None):
        m = pd.read_csv(path)
        s, e, n = m["station_m"].to_numpy(float), m["easting"].to_numpy(float), m["northing"].to_numpy(float)
        keep = np.r_[True, np.diff(s) > 0.01]
        s, e, n = s[keep], e[keep], n[keep]
        self.L = float(s[-1])
        self.s = np.arange(0.0, self.L, 1.0)
        self.e, self.n = np.interp(self.s, s, e), np.interp(self.s, s, n)
        te, tn = np.gradient(self.e), np.gradient(self.n)
        h = np.unwrap(np.arctan2(tn, te))
        # curvature of a closed loop, smoothed over 5 m: + = turning left in the race direction
        hh = np.r_[h[-200:] - (h[-1] - h[0] + (h[1] - h[0])), h, h[:200] + (h[-1] - h[0] + (h[1] - h[0]))]
        k = np.gradient(gaussian_filter1d(hh, 5.0))[200:-200]
        self.kappa = k
        L_ = np.hypot(te, tn)
        self.te, self.tn = te / L_, tn / L_
        self.tree = cKDTree(np.c_[self.e, self.n])
        self.width = np.full(len(self.s), 7.0)
        if widths is not None and Path(widths).exists():
            c = pd.read_csv(widths)
            if {"map_station_m", "width_m"} <= set(c.columns):
                o = np.argsort(c["map_station_m"].to_numpy())
                self.width = np.interp(self.s, c["map_station_m"].to_numpy()[o], c["width_m"].to_numpy()[o])

    def shape_features(self, s):
        """Functions of the road's plan shape at station s (race frame, + = left-hander)."""
        if not hasattr(self, "_feat"):
            k15 = gaussian_filter1d(self.kappa, 15.0, mode="wrap")
            k50 = gaussian_filter1d(self.kappa, 50.0, mode="wrap")
            bend = gaussian_filter1d(np.sign(k15) * (np.abs(k15) > 1 / 400), 5.0, mode="wrap")
            self._feat = [self.kappa, k15, k50, np.tanh(k15 * 300.0), bend]
        ss = np.mod(s, self.L)
        return [np.interp(ss, self.s, f) for f in self._feat]

    def kappa_at(self, s):
        return np.interp(np.mod(s, self.L), self.s, self.kappa)

    def width_at(self, s):
        return np.interp(np.mod(s, self.L), self.s, self.width)

    def match(self, e, n, max_d=40.0):
        """Nearest map point per fix, kept continuous along the course (no jumps over 80 m)."""
        out = np.full(len(e), -1)
        prev = None
        for k in range(len(e)):
            idx = self.tree.query_ball_point([e[k], n[k]], max_d)
            if not idx:
                prev = None
                continue
            idx = np.array(idx)
            d = np.hypot(self.e[idx] - e[k], self.n[idx] - n[k])
            cost = d
            if prev is not None:
                ds = np.abs(self.s[idx] - self.s[prev])
                ds = np.minimum(ds, self.L - ds)
                cost = d + np.where(ds > 80, 1000.0, 0.0)
            j = idx[np.argmin(cost)]
            out[k] = j
            prev = j
        return out

    def lateral(self, i, e, n):
        de, dn = e - self.e[i], n - self.n[i]
        return -self.tn[i] * de + self.te[i] * dn


# ----------------------------------------------------------------------------- run data
@dataclass
class Run:
    """One run at 50 Hz: device-frame specific force and rate, GNSS speed, station, on-course passes."""
    name: str
    t: np.ndarray                      # s from run start
    acc: np.ndarray                    # (N,3) m/s^2, device frame
    gyr: np.ndarray                    # (N,3) rad/s
    mag: np.ndarray | None             # (N,3) uT or None
    t_fix: np.ndarray                  # fix times, s
    v_fix: np.ndarray                  # GNSS speed at fixes, m/s
    s: np.ndarray                      # map station per sample (unwrapped within a pass, NaN off course)
    lat: np.ndarray                    # lateral offset from the map line, left +, NaN off course
    pass_id: np.ndarray                # -1 off course
    dirn: np.ndarray                   # +1 race, -1 reverse, 0 off course
    matched: np.ndarray                # sample is within 40 m of the course line (any direction, any speed)
    passes: list = field(default_factory=list)
    s_any: np.ndarray | None = None    # map station of the nearest matched fix, any speed (for stops); NaN if unmatched
    lat_any: np.ndarray | None = None


def _decimate(t_ns, xyz, t0_ns, n):
    idx = ((t_ns - t0_ns) * FS / 1e9).astype(np.int64)
    ok = (idx >= 0) & (idx < n)
    out = np.full((n, xyz.shape[1]), np.nan)
    cnt = np.bincount(idx[ok], minlength=n)
    for c in range(xyz.shape[1]):
        out[:, c] = np.bincount(idx[ok], xyz[ok, c], minlength=n) / np.maximum(cnt, 1)
    out[cnt == 0] = np.nan
    for c in range(xyz.shape[1]):              # fill rare empty blocks
        x = out[:, c]
        bad = ~np.isfinite(x)
        if bad.any() and (~bad).sum() > 2:
            out[bad, c] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), x[~bad])
    return out


def load_sensors(run_dir: Path, cache: Path | None):
    """ACC, GYR, MAG averaged into 20 ms blocks. Cached as npz (sensor data only, no positions)."""
    if cache is not None:
        f = cache / f"{run_dir.name}_sensors50.npz"
        if f.exists() and f.stat().st_mtime > (run_dir / "sensors.csv.gz").stat().st_mtime:
            z = np.load(f)
            return int(z["t0_ns"]), z["acc"], z["gyr"], (z["mag"] if z["mag"].size else None)
    s = pd.read_csv(run_dir / "sensors.csv.gz", usecols=["t_ns", "sensor", "x", "y", "z"])
    acc = s[s.sensor == "ACC"]
    gyr = s[s.sensor == "GYR"]
    mag = s[s.sensor == "MAG"]
    t0 = int(max(acc.t_ns.min(), gyr.t_ns.min()))
    t1 = int(min(acc.t_ns.max(), gyr.t_ns.max()))
    n = int((t1 - t0) * FS / 1e9)
    A = _decimate(acc.t_ns.to_numpy(), acc[["x", "y", "z"]].to_numpy(float), t0, n)
    W = _decimate(gyr.t_ns.to_numpy(), gyr[["x", "y", "z"]].to_numpy(float), t0, n)
    M = _decimate(mag.t_ns.to_numpy(), mag[["x", "y", "z"]].to_numpy(float), t0, n) if len(mag) else None
    if cache is not None:
        cache.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache / f"{run_dir.name}_sensors50.npz", t0_ns=t0, acc=A, gyr=W,
                            mag=M if M is not None else np.zeros(0))
    return t0, A, W, M


def trim_passes(st, sp, lat, ok, dirn, L, max_lat=12.0, min_speed=2.0, min_len=300.0):
    """On-course passes among the fixes: matched, near the line, moving, one direction, no jump over 120 m."""
    on = ok & (np.abs(lat) <= max_lat) & (sp >= min_speed) & (dirn != 0)
    passes, cur = [], []
    for k in range(len(st)):
        if on[k]:
            if cur:
                ds = abs(st[k] - st[cur[-1]])
                ds = min(ds, L - ds)
                if dirn[k] == dirn[cur[-1]] and ds < 120:
                    cur.append(k)
                    continue
                passes.append(cur)
            cur = [k]
        else:
            if cur:
                passes.append(cur)
            cur = []
    if cur:
        passes.append(cur)
    out = []
    for p in passes:
        p = np.array(p)
        u = np.unwrap(st[p], period=L)
        if abs(u[-1] - u[0]) >= min_len:
            out.append(p)
    return out


def load_run(run_dir: Path, course: Course, cache: Path | None = None) -> Run:
    from pyproj import Transformer
    to_grid = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
    t0_ns, A, W, M = load_sensors(run_dir, cache)
    n = len(A)
    t = np.arange(n) / FS
    f = pd.read_csv(run_dir / "location.csv")
    f = f[np.isfinite(f["lat"]) & np.isfinite(f["lon"])].reset_index(drop=True)
    e, nn = to_grid.transform(f["lon"].to_numpy(), f["lat"].to_numpy())
    i = course.match(np.asarray(e), np.asarray(nn))
    ok = i >= 0
    i0 = np.where(ok, i, 0)
    st = course.s[i0]
    lat = np.where(ok, course.lateral(i0, np.asarray(e), np.asarray(nn)), np.nan)
    del e, nn                                                   # no positions past this point
    tf = (f["t_ns"].to_numpy(np.int64) - t0_ns) / 1e9
    sp = f["speed_mps"].fillna(0).to_numpy(float)
    ds = np.diff(st, prepend=st[0])
    ds = (ds + course.L / 2) % course.L - course.L / 2
    ds[~ok] = 0
    dirn_f = np.sign(gaussian_filter1d(ds, 2))
    passes = trim_passes(st, sp, lat, ok, dirn_f, course.L)
    s = np.full(n, np.nan)
    la = np.full(n, np.nan)
    pid = np.full(n, -1)
    dr = np.zeros(n, int)
    for k, p in enumerate(passes):
        tt = tf[p]
        u = np.unwrap(st[p], period=course.L)
        d = 1 if np.median(np.diff(u)) > 0 else -1
        # GNSS station is noisy along the road (~3 m): integrate speed, pinned to the fixes by a slow offset
        integ = np.r_[0, np.cumsum(0.5 * (sp[p][1:] + sp[p][:-1]) * np.diff(tt))] * d
        off = gaussian_filter1d(u - integ, 5, mode="nearest")
        m = (t >= tt[0]) & (t <= tt[-1])
        s[m] = np.interp(t[m], tt, integ + off)
        la[m] = np.interp(t[m], tt, lat[p])
        pid[m] = k
        dr[m] = d
    matched = np.interp(t, tf, ok.astype(float)) > 0.5
    j = np.clip(np.searchsorted(tf, t), 0, len(tf) - 1)
    s_any = np.where(ok[j], st[j], np.nan)
    lat_any = np.where(ok[j], lat[j], np.nan)
    return Run(name=run_dir.name, t=t, acc=A, gyr=W, mag=M, t_fix=tf, v_fix=sp, s=s, lat=la, pass_id=pid,
               dirn=dr, matched=matched, passes=[dict(n_fixes=len(p)) for p in passes], s_any=s_any, lat_any=lat_any)


# ----------------------------------------------------------------------------- per-run processing
@dataclass
class Frame:
    up: np.ndarray
    fwd: np.ndarray
    left: np.ndarray
    lag_s: float
    lag_r: float
    gyro_bias: np.ndarray
    lat_axis_check: float
    standstills: list


def speed_at(run: Run, lag_s=0.0):
    """GNSS speed on the 50 Hz grid, read lag_s later (the fix reports the speed late by lag_s)."""
    return np.interp(run.t + lag_s, run.t_fix, run.v_fix)


def find_standstills(run: Run, min_s=5.0):
    v = speed_at(run)
    wn = gaussian_filter1d(np.linalg.norm(run.gyr - np.median(run.gyr, axis=0), axis=1), FS * 0.5)
    still = (v < 0.3) & (wn < 0.03)
    out = []
    for a, b in runs_of(still):
        if (b - a) / FS >= min_s:
            a2, b2 = a + int(FS), b - int(FS)            # drop the first and last second
            if b2 - a2 < FS * 2:
                continue
            out.append(dict(i0=a2, i1=b2, dur_s=(b2 - a2) / FS, acc=run.acc[a2:b2].mean(axis=0),
                            acc_sd=run.acc[a2:b2].std(axis=0), gyr=run.gyr[a2:b2].mean(axis=0),
                            mag=None if run.mag is None else run.mag[a2:b2].mean(axis=0),
                            s=float(np.nanmedian(run.s_any[a2:b2])) if run.s_any is not None and np.isfinite(run.s_any[a2:b2]).any() else np.nan,
                            lat=float(np.nanmedian(run.lat_any[a2:b2])) if run.lat_any is not None and np.isfinite(run.lat_any[a2:b2]).any() else np.nan,
                            matched=bool(run.matched[a2:b2].mean() > 0.5)))
    return out


def fit_frame(run: Run, acc=None) -> Frame:
    acc = run.acc if acc is None else acc
    stills = find_standstills(run)
    if stills:
        wts = np.array([s_["dur_s"] for s_ in stills])
        bias = np.average(np.array([s_["gyr"] for s_ in stills]), axis=0, weights=wts)
    else:
        bias = np.zeros(3)
    gyr = run.gyr - bias
    v0 = speed_at(run)
    moving = v0 > 3.0
    up = acc[moving].mean(axis=0)
    up /= np.linalg.norm(up)
    sm = lambda x, sec: gaussian_filter1d(x, sec * FS, axis=0)

    def fit_fwd(lag):
        v = speed_at(run, lag)
        dv = np.gradient(sm(v, 0.5), 1 / FS)
        w = gyr @ up
        ah = acc - np.outer(acc @ up, up)
        X = np.c_[sm(dv, 0.5), sm(v * w, 0.5)][moving]
        Y = sm(ah, 0.5)[moving]
        X = X - X.mean(axis=0)
        Y = Y - Y.mean(axis=0)
        coef, *_ = np.linalg.lstsq(X, Y, rcond=None)
        fwd = coef[0] - (coef[0] @ up) * up
        fwd /= np.linalg.norm(fwd)
        return fwd, coef[1] / np.linalg.norm(coef[1])

    fwd, _ = fit_fwd(0.0)
    ff = sm(acc @ fwd, 0.5)
    best = (0.0, -2.0)
    for lag in np.arange(-1.0, 2.01, 0.05):
        dv = np.gradient(sm(speed_at(run, lag), 0.5), 1 / FS)
        r = np.corrcoef(ff[moving], dv[moving])[0, 1]
        if r > best[1]:
            best = (float(lag), float(r))
    fwd, lat_axis = fit_fwd(best[0])
    left = np.cross(up, fwd)
    return Frame(up=up, fwd=fwd, left=left, lag_s=round(best[0], 2), lag_r=best[1], gyro_bias=bias,
                 lat_axis_check=float(lat_axis @ left), standstills=stills)


def slope_series(run: Run, fr: Frame, acc=None, smooth_s=0.25):
    """Vehicle-left-up slope (percent, body roll still in) and lateral acceleration (g), 50 Hz, both smoothed alike."""
    acc = run.acc if acc is None else acc
    v = speed_at(run, fr.lag_s)
    w = (run.gyr - fr.gyro_bias) @ fr.up
    a_lat = v * w
    f_left = acc @ fr.left
    sig = smooth_s * FS
    y = pct_from_force(gaussian_filter1d(f_left - a_lat, sig))
    a = gaussian_filter1d(a_lat, sig) / G
    return y, a, v, w


def along_accel(run: Run, fr: Frame, smooth_s=0.25):
    """Longitudinal acceleration from the GNSS speed (lag removed), g, smoothed as the slope series."""
    v = gaussian_filter1d(speed_at(run, fr.lag_s), FS * 0.5)
    return gaussian_filter1d(np.gradient(v, 1 / FS), smooth_s * FS) / G


def yaw_per_pass(run: Run, y, a, al, k, hp_s=10.0, boot=200, seed=5):
    """Mount yaw error per pass: a forward axis turned by delta puts delta x the longitudinal force into the slope.
    Fitted on high-passed signals (the road's tilt changes slowly against braking and accelerating), with a block
    bootstrap sigma. A change between passes, which are split at stops, is a mount slip."""
    out = []
    f = lambda x: x - gaussian_filter1d(x, hp_s * FS, mode="nearest")
    rng = np.random.default_rng(seed)
    for p in range(len(run.passes)):
        m = (run.pass_id == p) & np.isfinite(y)
        if m.sum() < FS * 30:
            out.append((0.0, np.nan))
            continue
        yy = f(y[m] - k * a[m])[:: int(FS / 2)]
        xx = f(al[m])[:: int(FS / 2)]
        if xx.std() < 0.01:
            out.append((0.0, np.nan))
            continue
        d0 = float(xx @ yy / (xx @ xx))
        nb = max(2, len(xx) // 40)
        bl = np.array_split(np.arange(len(xx)), nb)
        ds = []
        for _ in range(boot):
            idx = np.concatenate([bl[i] for i in rng.integers(0, nb, nb)])
            ds.append(xx[idx] @ yy[idx] / (xx[idx] @ xx[idx]))
        out.append((d0, float(np.std(ds))))
    return out


def station_shift(run: Run, course: Course, w, v, search=40.0):
    """Per pass: the station shift that best lines the measured curvature (yaw rate / speed) up with the map's."""
    out = []
    for k in range(len(run.passes)):
        m = (run.pass_id == k) & (v > 4.0)
        if m.sum() < FS * 20:
            out.append(0.0)
            continue
        d = run.dirn[m][0]
        s = run.s[m]
        km = d * gaussian_filter1d(w, FS * 0.25)[m] / v[m]
        grid = np.arange(np.ceil(s.min()), np.floor(s.max()), 2.0)
        o = np.argsort(s)
        kg = np.interp(grid, s[o], km[o])
        best = (0.0, -2.0)
        for sh in np.arange(-search, search + 0.1, 1.0):
            r = np.corrcoef(kg, course.kappa_at(grid + sh))[0, 1]
            if r > best[1]:
                best = (float(sh), float(r))
        out.append(best)
    return out


# ----------------------------------------------------------------------------- binning
def bin_passes(run: Run, y, a, v, course: Course, shifts=None):
    """Per pass, per 10 m bin of map station: mean slope Y, lateral g A, speed, lateral offset, sample count."""
    rows = []
    for k in range(len(run.passes)):
        m = (run.pass_id == k) & (v > 2.0) & np.isfinite(run.s)
        if not m.any():
            continue
        s = run.s[m] + (shifts[k] if shifts is not None else 0.0)
        b = np.floor(np.mod(s, course.L) / BIN).astype(int)
        df = pd.DataFrame(dict(b=b, Y=y[m], A=a[m], V=v[m], lat=run.lat[m]))
        g = df.groupby("b").agg(Y=("Y", "mean"), A=("A", "mean"), V=("V", "mean"), lat=("lat", "mean"), n=("Y", "size"))
        g["run"] = run.name
        g["pass_"] = f"{run.name}#{k + 1}"
        g["d"] = int(run.dirn[m][0])
        rows.append(g.reset_index())
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def mark_off_line(B: pd.DataFrame, course: Course, tol=4.0):
    """A bin is off the line when the car is more than tol from the middle of its lane (roundabouts, junctions)."""
    s = (B["b"] + 0.5) * BIN
    lane = B["d"] * course.width_at(s) / 4.0
    B["off_line"] = (B["lat"] - lane).abs() > tol
    return B


# ----------------------------------------------------------------------------- body roll per g
def fit_k_two_direction(B: pd.DataFrame, boot=300, block_bins=30, seed=1):
    """k from the sum of the two directions: (Y_R + Y_V)/2 = c_run + k (A_R + A_V)/2. The tilt cancels exactly.
    Only bins where one run drove both ways (one c per run). Returns k (pct per g), sigma, n bins, and the pairs."""
    P = pair_bins(B)
    if len(P) < 20:
        return dict(k=np.nan, sigma=np.nan, n=len(P)), P
    runs = sorted(P.run.unique())

    def solve(Q):
        X = np.c_[Q["Asum"].to_numpy(), (Q["run"].to_numpy()[:, None] == np.array(runs)[None, :]).astype(float)]
        coef, *_ = np.linalg.lstsq(X, Q["Ysum"].to_numpy(), rcond=None)
        return coef

    coef = solve(P)
    rng = np.random.default_rng(seed)
    blk = (P["b"] // block_bins).to_numpy()
    ub = np.unique(blk)
    ks = []
    for _ in range(boot):
        pick = rng.choice(ub, len(ub))
        Q = pd.concat([P[blk == u] for u in pick])
        if Q.run.nunique() < len(runs) or Q.Asum.std() < 1e-4:
            continue
        ks.append(solve(Q)[0])
    return dict(k=float(coef[0]), sigma=float(np.std(ks)) if ks else np.nan, n=len(P),
                asum_sd=float(P.Asum.std()), c={r: float(c) for r, c in zip(runs, coef[1:])}), P


def pair_bins(B: pd.DataFrame):
    """Bins driven both ways within one run, both on the line: mean of race passes and of reverse passes."""
    if B.empty:
        return pd.DataFrame(columns=["run", "b", "YR", "YV", "AR", "AV", "Ysum", "Asum"])
    Q = B[~B.off_line]
    g = Q.groupby(["run", "b", "d"]).agg(Y=("Y", "mean"), A=("A", "mean"), V=("V", "mean")).reset_index()
    R = g[g.d == 1].drop(columns="d")
    V = g[g.d == -1].drop(columns="d")
    P = R.merge(V, on=["run", "b"], suffixes=("R", "V"))
    P["Ysum"] = (P.YR + P.YV) / 2
    P["Asum"] = (P.AR + P.AV) / 2
    return P


def fit_k_simple(y, a, mask, hp_s=None, intercept_groups=None):
    """Least-squares slope of y on a over mask (optionally both high-passed over hp_s seconds)."""
    if mask.sum() < FS * 10:
        return np.nan, np.nan, int(mask.sum())
    yy, aa = y.copy(), a.copy()
    if hp_s:
        yy = yy - gaussian_filter1d(yy, hp_s * FS)
        aa = aa - gaussian_filter1d(aa, hp_s * FS)
    yy, aa = yy[mask], aa[mask]
    # decimate to 2 Hz to make the samples closer to independent; block-bootstrap sigma over 20 s blocks
    step = int(FS / 2)
    yy, aa = yy[::step], aa[::step]
    X = np.c_[aa, np.ones_like(aa)]
    coef, *_ = np.linalg.lstsq(X, yy, rcond=None)
    rng = np.random.default_rng(2)
    nb = max(1, len(yy) // 40)
    blocks = np.array_split(np.arange(len(yy)), nb)
    ks = []
    for _ in range(200):
        idx = np.concatenate([blocks[i] for i in rng.integers(0, nb, nb)])
        if aa[idx].std() < 1e-4:
            continue
        ks.append(np.linalg.lstsq(np.c_[aa[idx], np.ones(len(idx))], yy[idx], rcond=None)[0][0])
    return float(coef[0]), float(np.std(ks)) if ks else np.nan, int(mask.sum())


def fit_k_iv(items, course: Course, hp_s=None, boot=300, block_s=20.0, seed=4):
    """Body roll per g by instrumental variables. Banking belongs to the road, so it goes with the road's shape;
    the instrument z is the part of the lateral acceleration that the map's curvature at the car's speed does not
    explain (the driver's line, speed changes, steering): a minus its least-squares projection on
    v^2 kappa_map(s) and on that smoothed over 1 and 3 s. k = cov(y, z) / cov(a, z), everything de-meaned per pass,
    optionally high-passed over hp_s seconds. Sigma from a block bootstrap (block_s blocks).
    items: list of (run, y, a, v, shifts)."""
    Y, A, Z = [], [], []
    step = int(FS / 2)                                    # 2 Hz: samples closer to independent
    for run, y, a, v, shifts in items:
        for k in range(len(run.passes)):
            m = (run.pass_id == k) & (v > 5.0) & np.isfinite(y)
            if m.sum() < FS * 20:
                continue
            s = run.s[m] + (shifts[k] if shifts is not None else 0.0)
            d = run.dirn[m]
            am = np.clip(v[m] ** 2 * course.kappa_at(s) * d / G, -1.0, 1.0)
            yy, aa = y[m], a[m]
            # road-shape features: anything the road's banking could be a function of (curvature at several lengths,
            # bend / no bend, the build's tanh rule), in the vehicle's frame, alone and times speed squared
            feats = [am, gaussian_filter1d(am, FS), gaussian_filter1d(am, 3 * FS)]
            for f_ in course.shape_features(s):
                feats += [f_ * d, f_ * d * v[m] ** 2 / G]
            F = np.c_[np.column_stack(feats), np.ones_like(am)]
            zz = aa - F @ np.linalg.lstsq(F, aa, rcond=None)[0]
            if hp_s:
                f = lambda x: x - gaussian_filter1d(x, hp_s * FS, mode="nearest")
                yy, aa, zz = f(yy), f(aa), f(zz)
            yy, aa, zz = yy - yy.mean(), aa - aa.mean(), zz - zz.mean()
            Y.append(yy[::step]); A.append(aa[::step]); Z.append(zz[::step])
    if not Y:
        return dict(k=np.nan, sigma=np.nan, n=0)
    Y, A, Z = np.concatenate(Y), np.concatenate(A), np.concatenate(Z)
    k0 = float((Y @ Z) / (A @ Z))
    nb = max(2, int(len(Y) / (block_s * 2)))
    blocks = np.array_split(np.arange(len(Y)), nb)
    rng = np.random.default_rng(seed)
    ks = []
    for _ in range(boot):
        idx = np.concatenate([blocks[i] for i in rng.integers(0, nb, nb)])
        ks.append((Y[idx] @ Z[idx]) / (A[idx] @ Z[idx]))
    return dict(k=k0, sigma=float(np.std(ks)), n=int(len(Y)), first_stage_r=float(np.corrcoef(A, Z)[0, 1]))


def combine_k(est: dict, others=()):
    """Banking-free estimators combined by inverse variance; the spread between the IV variants is added to sigma
    as a systematic term (they should agree; where they do not, the model is not the whole story).
    others: further k estimates (off-course driving, tight slow turns, per run). Review 15 Dec (post-hoc): their spread
    with the IV variants and the two-direction sum (sample SD) is added to sigma as well, since the estimators
    disagree far beyond their own sigmas (-7.7 to +7.5 %/g on 13 Dec). Off-course and tight-turn fits can absorb
    banking like the on-course trap, so they pull k down; they widen sigma, they do not move k."""
    iv = [v for k_, v in est.items() if k_.startswith("iv") and np.isfinite(v.get("k", np.nan))]
    if not iv:
        return np.nan, np.nan, "none"
    prim = est["iv"]
    spread = (max(v["k"] for v in iv) - min(v["k"] for v in iv)) / 2 if len(iv) > 1 else 0.0
    s_iv = float(np.hypot(prim["sigma"], spread))
    k_, w_ = [prim["k"]], [1 / s_iv ** 2]
    td = est.get("two_direction", {})
    if np.isfinite(td.get("k", np.nan)) and np.isfinite(td.get("sigma", np.nan)) and td["sigma"] > 0:
        k_.append(td["k"]); w_.append(1 / td["sigma"] ** 2)
    k = float(np.average(k_, weights=w_))
    s_stat = float(1 / np.sqrt(np.sum(w_)))
    pool = [v["k"] for v in iv] + ([td["k"]] if len(k_) > 1 else []) + [float(x) for x in others if np.isfinite(x)]
    s_sys = float(np.std(pool, ddof=1)) if len(pool) > 2 else 0.0
    how = f"IV (road-shape-free lateral g) sigma {s_iv:.2f} incl. variant spread {spread:.2f}" + (
        f", with two-direction sum {td['k']:.1f}+/-{td['sigma']:.1f}" if len(k_) > 1 else "")
    if s_sys > 0:
        how += f"; sigma {s_stat:.2f} widened by the spread of {len(pool)} estimators (SD {s_sys:.2f})"
    return k, float(np.hypot(s_stat, s_sys)), how


# ----------------------------------------------------------------------------- solve
@dataclass
class Solution:
    k: float
    sigma_k: float
    k_method: str
    c: dict
    sigma_c: dict
    c_method: dict
    sigma_n: float                  # one pass, one bin, after station smoothing (from the two-direction scatter)
    table: pd.DataFrame
    diag: dict


def run_constants(B: pd.DataFrame, k, links: dict, boot=300, block_bins=30, seed=3, prior_sd=0.6):
    """c = mount - crown per run. 'both': mean over the run's own two-direction bins (block bootstrap sigma);
    'link': another run's c plus a measured standstill offset; 'prior': mean tilt over the run's passes taken as zero."""
    c, sc, how = {}, {}, {}
    P = pair_bins(B)
    rng = np.random.default_rng(seed)
    for r in sorted(B.run.unique()):
        Q = P[P.run == r]
        if len(Q) >= 30:
            z = (Q.YR - k * Q.AR + Q.YV - k * Q.AV).to_numpy() / 2
            blk = (Q["b"] // block_bins).to_numpy()
            ub = np.unique(blk)
            bs = [np.mean(np.concatenate([z[blk == u] for u in rng.choice(ub, len(ub))])) for _ in range(boot)]
            c[r], sc[r], how[r] = float(z.mean()), float(np.std(bs)), f"both ({len(Q) * BIN / 1000:.2f} km)"
    for r, (other, off, s_off) in links.items():
        if r not in c and other in c:
            c[r], sc[r], how[r] = c[other] + off, float(np.hypot(sc[other], s_off)), f"standstill link to {other}"
    for r in sorted(B.run.unique()):
        if r not in c:
            Q = B[(B.run == r) & ~B.off_line]
            z = (Q.Y - k * Q.A).to_numpy()
            km = len(Q) * BIN / 1000
            c[r], sc[r], how[r] = float(z.mean()), prior_sd, f"prior: mean tilt zero over {km:.1f} km"
    return c, sc, how


def solve(B: pd.DataFrame, course: Course, k, sigma_k, c, sc, smooth_m=20.0):
    """Tilt per bin from all passes. Station smoothing (gaussian, smooth_m) is applied to each pass's estimate."""
    Q = B[~B.off_line].copy()
    Q["t"] = Q.d * (Q.Y - k * Q.A - Q.run.map(c))
    nb = int(np.ceil(course.L / BIN))
    sig = smooth_m / BIN
    per = {}
    for p, g in Q.groupby("pass_"):
        x = np.full(nb, np.nan)
        x[g.b.to_numpy()] = g.t.to_numpy()
        a_ = np.full(nb, np.nan)
        a_[g.b.to_numpy()] = g.A.to_numpy()
        l_ = np.full(nb, np.nan)
        l_[g.b.to_numpy()] = g.lat.to_numpy() if "lat" in g else np.nan
        per[p] = (g.run.iloc[0], int(g.d.iloc[0]), nan_smooth(x, sig) if sig > 0 else x, a_,
                  nan_smooth(l_, sig) if sig > 0 else l_)
    # direction means within each run, then across runs
    rows = []
    T = {1: [], -1: []}
    for p, (r, d, x, a_, l_) in per.items():
        T[d].append((r, x, a_, l_))
    out = pd.DataFrame(dict(b=np.arange(nb)))
    out["map_station_m"] = (out.b + 0.5) * BIN
    for d, name in ((1, "race"), (-1, "rev")):
        if T[d]:
            X = np.vstack([x for _, x, _, _ in T[d]])
            A_ = np.vstack([a_ for _, _, a_, _ in T[d]])
            L_ = np.vstack([l_ for _, _, _, l_ in T[d]])
            with np.errstate(all="ignore"):
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    out[f"t_{name}"] = np.nanmean(X, axis=0)
                    out[f"a_{name}"] = np.nanmean(A_, axis=0)
                    # lateral offset from the map line, left +, where this direction's tilt is defined (out/ only)
                    out[f"lat_{name}"] = np.where(np.isfinite(X).any(axis=0), np.nanmean(L_, axis=0), np.nan)
            out[f"n_{name}"] = np.isfinite(X).sum(axis=0)
            # which runs contribute (for the c error): store the set as a string
            runs_ = np.array([r for r, _, _, _ in T[d]])
            out[f"runs_{name}"] = [",".join(sorted(set(runs_[np.isfinite(X[:, i])]))) for i in range(nb)]
        else:
            out[f"t_{name}"], out[f"n_{name}"], out[f"a_{name}"], out[f"runs_{name}"] = np.nan, 0, np.nan, ""
            out[f"lat_{name}"] = np.nan
    return out


def finish(out: pd.DataFrame, k, sigma_k, c, sc, sigma_n, sigma_crown=0.0):
    """Combine directions and give each bin its sigma.
    sigma_n comes from the two-direction differences: var(t_R - t_V)/2 = noise^2 + 2 x (crown variation)^2. So it
    bounds a one-direction error (noise^2 + crown variation^2) from above and a two-direction error (noise^2 / 2)
    from above when halved. sigma_crown adds an extra crown term on top (default 0: already inside sigma_n)."""
    both = (out.n_race > 0) & (out.n_rev > 0)
    race = (out.n_race > 0) & ~both
    rev = (out.n_rev > 0) & ~both
    out["tilt_pct"] = np.where(both, (out.t_race + out.t_rev) / 2, np.where(race, out.t_race, np.where(rev, out.t_rev, np.nan)))
    out["directions"] = np.where(both, "both", np.where(race, "race", np.where(rev, "reverse", "")))
    out["passes"] = out.n_race + out.n_rev

    def csig(rs):
        rs = [r for r in rs.split(",") if r]
        return float(np.sqrt(np.mean([sc[r] ** 2 for r in rs]))) if rs else 0.0

    s_c_r = np.array([csig(x) for x in out.runs_race])
    s_c_v = np.array([csig(x) for x in out.runs_rev])
    same_run = np.array([set(a.split(",")) == set(b.split(",")) and a != "" for a, b in zip(out.runs_race, out.runs_rev)])
    a_r = out.a_race.fillna(0).to_numpy()
    a_v = out.a_rev.fillna(0).to_numpy()
    nr = np.maximum(out.n_race, 1)
    nv = np.maximum(out.n_rev, 1)
    var_both = (sigma_n ** 2 * (1 / nr + 1 / nv)) / 4 + np.where(same_run, 0.0, (s_c_r ** 2 + s_c_v ** 2) / 4) \
        + (sigma_k * (a_r - a_v) / 2) ** 2
    var_race = sigma_n ** 2 / nr + s_c_r ** 2 + (sigma_k * a_r) ** 2 + sigma_crown ** 2
    var_rev = sigma_n ** 2 / nv + s_c_v ** 2 + (sigma_k * a_v) ** 2 + sigma_crown ** 2
    # lane position (post-hoc, review 15 Dec): a car within LANE_MIN_M of the map line, or over it, straddles the
    # crown, so its reading loses the -crown term the method assumes. Both ways that biases the tilt by up to crown/2
    # and the crown by crown/2; one way, the tilt by up to the whole crown. Added to sigma; the crown is not used.
    lat_r = out["lat_race"].to_numpy(float) if "lat_race" in out else np.full(len(out), np.nan)
    lat_v = out["lat_rev"].to_numpy(float) if "lat_rev" in out else np.full(len(out), np.nan)
    with np.errstate(invalid="ignore"):
        bad_r = (out.n_race > 0).to_numpy() & ~(lat_r >= LANE_MIN_M)
        bad_v = (out.n_rev > 0).to_numpy() & ~(lat_v <= -LANE_MIN_M)
    lane = bad_r | bad_v
    out["lane_flag"] = lane
    var_both = var_both + np.where(lane, (LANE_CROWN_PCT / 2) ** 2, 0.0)
    var_race = var_race + np.where(bad_r, LANE_CROWN_PCT ** 2, 0.0)
    var_rev = var_rev + np.where(bad_v, LANE_CROWN_PCT ** 2, 0.0)
    out["sigma_pct"] = np.sqrt(np.where(both, var_both, np.where(race, var_race, np.where(rev, var_rev, np.nan))))
    return out


def stop_bins(run: Run, course: Course, v_max=STOP_V, min_s=STOP_MIN_S, reach_m=STOP_REACH_M, max_lat=8.0):
    """10 m bins whose centre lies within reach_m of an on-course stop (speed under v_max for min_s or more, the car
    on the course within max_lat of the line). The car pulls away from rest there; a pass that restarts inside the
    other passes' coverage is not a coverage end, so the table tool's pass-end hold missed it (review 15 Dec).
    Returns bin numbers only: no station of the stop itself leaves this function."""
    if run.s_any is None or run.lat_any is None:
        return set()
    v = speed_at(run)
    nb = int(np.ceil(course.L / BIN))
    out = set()
    for a, b in runs_of(v < v_max):
        if (b - a) / FS < min_s:
            continue
        s_, l_ = run.s_any[a:b], run.lat_any[a:b]
        ok = np.isfinite(s_) & np.isfinite(l_) & (np.abs(np.nan_to_num(l_, nan=1e9)) <= max_lat)
        if ok.mean() < 0.5:
            continue
        ref = float(s_[ok][0])
        s0 = ref + float(np.median((s_[ok] - ref + course.L / 2) % course.L - course.L / 2))
        for j in range(int(np.floor((s0 - reach_m) / BIN)) - 1, int(np.floor((s0 + reach_m) / BIN)) + 2):
            if abs((j + 0.5) * BIN - s0) <= reach_m:
                out.add(j % nb)
    return out


def analyse(run_dirs, course: Course, cache=None, inject=None, k_override=None, smooth_m=20.0, k_method="iv",
            runs_loaded=None, verbose=True, sigma_crown=0.0, prior_sd=0.6, links=None, yaw_correct=False):
    """Full chain. inject: callable(map_station_m) -> tilt pct added to the raw accelerometer (for the recovery test).
    k_method: iv (default: IV combined with the two-direction sum) | two_direction | on_course (the trap) | fixed."""
    runs = runs_loaded if runs_loaded is not None else [load_run(Path(r), course, cache) for r in run_dirs]
    per_run, Bs, diag, iv_items = [], [], dict(runs={}), []
    for run in runs:
        acc = run.acc
        if inject is not None:
            fr0 = fit_frame(run)
            tilt = np.where(np.isfinite(run.s), inject(np.mod(np.nan_to_num(run.s), course.L)), 0.0)
            ang = np.arctan(run.dirn * tilt / 100.0)
            acc = acc + G * np.sin(ang)[:, None] * fr0.left[None, :]
        fr = fit_frame(run, acc)
        y, a, v, w = slope_series(run, fr, acc)
        al = along_accel(run, fr)
        yaw = yaw_per_pass(run, y, a, al, K_PRIOR)
        y = y.copy()
        for p_, (d_, s_) in enumerate(yaw):
            if yaw_correct and np.isfinite(s_) and abs(d_) > 2 * s_:
                y[run.pass_id == p_] -= d_ * al[run.pass_id == p_]
        sh = station_shift(run, course, w, v)
        shifts = [x[0] if isinstance(x, tuple) else 0.0 for x in sh]
        B = bin_passes(run, y, a, v, course, shifts=shifts)
        if B.empty:
            continue
        B = mark_off_line(B, course)
        Bs.append(B)
        per_run.append((run, fr, y, a, v, w))
        iv_items.append((run, y, a, v, shifts))
        diag["runs"][run.name] = dict(
            passes=len(run.passes), lag_s=fr.lag_s, lag_r=round(fr.lag_r, 3), lat_axis_check=round(fr.lat_axis_check, 4),
            gyro_bias_up_dps=round(float(np.degrees(fr.gyro_bias @ fr.up)), 4), standstills=len(fr.standstills),
            yaw_per_pass_deg=[(round(deg_per_g(d_), 2), round(deg_per_g(s_), 2) if np.isfinite(s_) else None,
                               bool(np.isfinite(s_) and abs(d_) > 2 * s_)) for d_, s_ in yaw],
            station_shift_m=[(round(x[0], 1), round(x[1], 3)) if isinstance(x, tuple) else None for x in sh])
    B = pd.concat(Bs, ignore_index=True)
    # body roll per g
    kt, P = fit_k_two_direction(B)
    on_course = B[~B.off_line]
    k_on = np.nan
    if len(on_course) > 50:
        X = np.c_[on_course.A, pd.get_dummies(on_course.pass_).to_numpy(float)]
        k_on = float(np.linalg.lstsq(X, on_course.Y.to_numpy(), rcond=None)[0][0])
    est = dict(two_direction=kt, on_course_trap=dict(k=k_on), iv=fit_k_iv(iv_items, course),
               iv_hp10=fit_k_iv(iv_items, course, hp_s=10.0), iv_hp3=fit_k_iv(iv_items, course, hp_s=3.0))
    diag["k"] = est
    if k_method == "fixed":
        k, sk, how = k_override
    elif k_method == "on_course":
        k, sk, how = k_on, 0.0, "on-course fit (absorbs banking)"
    elif k_method == "two_direction":
        k, sk, how = kt["k"], kt["sigma"], "two-direction sum only"
    else:
        oth = k_other_estimators(per_run)
        est["others"] = {f"{r}:{m}": v[0] for r, d_ in oth.items() for m, v in d_.items()}
        k, sk, how = combine_k(est, others=list(est["others"].values()))
    c, sc, chow = run_constants(B, k, links or {}, prior_sd=prior_sd)
    # noise per pass per bin after station smoothing: from the two-direction differences
    out0 = solve(B, course, k, sk, c, sc, smooth_m)
    both = (out0.n_race > 0) & (out0.n_rev > 0)
    dd = (out0.t_race - out0.t_rev)[both]
    sigma_n = float(np.sqrt(np.mean((dd - dd.mean()) ** 2) / 2)) if both.sum() > 20 else 1.0
    out = finish(out0, k, sk, c, sc, sigma_n, sigma_crown)
    stops = set().union(*[stop_bins(run, course) for run, *_ in per_run]) if per_run else set()
    out["stop_flag"] = out.b.isin(stops)
    diag["stop_flag_bins"] = int(out.stop_flag.sum())
    diag["lane_flag_bins_measured"] = int((out.lane_flag & out.directions.ne("")).sum())
    diag.update(k_used=k, sigma_k=sk, k_how=how, c=c, sigma_c=sc, c_how=chow, sigma_n=sigma_n)
    return Solution(k=k, sigma_k=sk, k_method=how, c=c, sigma_c=sc, c_method=chow, sigma_n=sigma_n, table=out,
                    diag=diag), B, per_run, runs


# ----------------------------------------------------------------------------- extra estimators and checks
def k_other_estimators(per_run):
    """Body roll per g from data where banking is not tied to the bend: off-course driving and tight slow turns."""
    res = {}
    for run, fr, y, a, v, w in per_run:
        off = (run.pass_id < 0) & (v > 4.0)
        tight = (v > 2.0) & (v < 12.0) & (np.abs(a) > 0.12)
        res[run.name] = dict(off_course=fit_k_simple(y, a, off, hp_s=30.0),
                             tight_slow_turns=fit_k_simple(y, a, tight))
    return res


def standstill_links(per_run, tol_deg=0.15):
    """Two runs joined by a standstill in the same place: if the phone's gravity (and magnetic) vector is the same at
    the end of one and the start of the next, nothing moved, and the mount constants differ by the measured roll."""
    links, rows = {}, []
    ends = []
    for run, fr, *_ in per_run:
        if fr.standstills:
            ends.append((run.name, fr, fr.standstills[0], fr.standstills[-1]))
    for i in range(len(ends)):
        for j in range(len(ends)):
            if i == j:
                continue
            ra, fa, _, last_a = ends[i]
            rb, fb, first_b, _ = ends[j]
            ga = last_a["acc"] / np.linalg.norm(last_a["acc"])
            gb = first_b["acc"] / np.linalg.norm(first_b["acc"])
            ang = float(np.degrees(np.arccos(np.clip(ga @ gb, -1, 1))))
            mang = np.nan
            if last_a["mag"] is not None and first_b["mag"] is not None:
                ma, mb = last_a["mag"], first_b["mag"]
                mang = float(np.degrees(np.arccos(np.clip(ma @ mb / np.linalg.norm(ma) / np.linalg.norm(mb), -1, 1))))
            # roll of each run's own left axis at the stop (percent) -> c difference
            ya = pct_from_force(last_a["acc"] @ fa.left)
            yb = pct_from_force(first_b["acc"] @ fb.left)
            same = ang < tol_deg and (np.isnan(mang) or mang < 3.0)
            rows.append(dict(from_run=ra, to_run=rb, gravity_angle_deg=round(ang, 3), mag_angle_deg=round(mang, 2),
                             slope_from_pct=round(float(ya), 2), slope_to_pct=round(float(yb), 2), same_pose=bool(same)))
            if same:
                # same pose: slope at the stop is the same road; c_a - c_b = ya - yb (each run's own axes)
                links[ra] = (rb, float(ya - yb), 0.15)
                links.setdefault(rb, (ra, float(yb - ya), 0.15))
    return links, rows


def onroad_stops(per_run, sol: Solution):
    """Stops on the course in the lane: slope at rest (no body roll) against the moving estimate there."""
    rows = []
    for run, fr, *_ in per_run:
        for st in fr.standstills:
            if not np.isfinite(st["s"]) or abs(st["lat"]) > 8:
                continue
            yv = float(pct_from_force(st["acc"] @ fr.left))
            b = int(st["s"] // BIN)
            T = sol.table
            near = T[(T.b >= b - 2) & (T.b <= b + 2)]
            # heading at the stop: the direction of the pass before it (or after it)
            i0 = st["i0"]
            before = run.dirn[max(0, i0 - int(60 * FS)):i0]
            after = run.dirn[st["i1"]:st["i1"] + int(60 * FS)]
            d = int(np.sign(before[before != 0][-1])) if (before != 0).any() else (int(np.sign(after[after != 0][0])) if (after != 0).any() else 0)
            # at rest: vehicle-left-up = d * tilt + c (no body roll, no cornering)
            t_rest = d * (yv - sol.c[run.name]) if d else np.nan
            rows.append(dict(run=run.name, map_station_m=round(st["s"]), dur_s=round(st["dur_s"]), heading=d,
                             lateral_m=round(st["lat"], 1), slope_at_rest_pct=round(yv, 2),
                             tilt_at_rest_pct=round(float(t_rest), 2),
                             tilt_moving_pct=round(float(near.tilt_pct.mean()), 2) if near.tilt_pct.notna().any() else None,
                             directions_moving=",".join(sorted(set(near.directions) - {""}))))
    return rows


def fwd_axis_stability(per_run, seg_s=120.0):
    """Mount slip check: the forward axis fitted on successive stretches of driving, angle from the whole-run axis."""
    rows = []
    for run, fr, y, a, v, w in per_run:
        moving = v > 4.0
        dv = np.gradient(gaussian_filter1d(speed_at(run, fr.lag_s), FS * 0.5), 1 / FS)
        acc = gaussian_filter1d(run.acc, FS * 0.5, axis=0)
        ah = acc - np.outer(acc @ fr.up, fr.up)
        n = len(run.t)
        step = int(seg_s * FS)
        for i0 in range(0, n - step // 2, step):
            m = np.zeros(n, bool)
            m[i0:i0 + step] = True
            m &= moving
            if m.sum() < FS * 30 or dv[m].std() < 0.3:
                continue
            X = np.c_[dv[m] - dv[m].mean(), (v * w)[m] - (v * w)[m].mean()]
            Y = ah[m] - ah[m].mean(axis=0)
            coef, *_ = np.linalg.lstsq(X, Y, rcond=None)
            f = coef[0] - (coef[0] @ fr.up) * fr.up
            f /= np.linalg.norm(f)
            ang = float(np.degrees(np.arctan2(f @ fr.left, f @ fr.fwd)))
            # roll check: mean of the up axis component along left in this stretch (phone roll moves gravity sideways)
            rows.append(dict(run=run.name, segment=i0 // step, yaw_vs_run_deg=round(ang, 2), dv_sd=round(float(dv[m].std()), 2)))
    return rows


# ----------------------------------------------------------------------------- report helpers
def named_places(course: Course, path=ROOT / "data/pace_notes.csv", lo=0.0, hi=12200.0, extra=()):
    p = pd.read_csv(path)
    p = p[(p.station_m >= lo) & (p.station_m <= hi)][["corner", "station_m"]].copy()
    rows = [dict(name=r.corner, from_m=r.station_m - 40, to_m=r.station_m + 40) for r in p.itertuples()]
    rows += [dict(name=n, from_m=a, to_m=b) for n, a, b in extra]
    return rows


def built_tilt(course: Course, s):
    """The tilt the model builds today (approximation of build_track: 3 % at guide-named adverse rows, times
    tanh(curvature x 300 m), plus config overrides). For comparison only."""
    import csv
    import yaml
    cam = (yaml.safe_load((ROOT / "config/track.yaml").read_text()) or {}).get("camber", {})
    rows = list(cam.get("overrides", []))
    for p_ in (ROOT / "data/road_events.csv", ROOT / "data/pace_events.csv"):
        if p_.exists():
            rows += [{"from_m": float(r["station_from_m"]), "to_m": float(r["station_to_m"])}
                     for r in csv.DictReader(p_.open()) if r["event"] == "adverse_camber"]
    t = np.zeros_like(s, dtype=float)
    fade = cam.get("fade_m", 30.0)
    for r in rows:
        a, b = r["from_m"], r["to_m"]
        w = np.clip(np.minimum(s - (a - fade), (b + fade) - s) / fade, 0, 1)
        w = w * w * (3 - 2 * w)
        t = np.maximum(t, w * r.get("tilt_pct", cam.get("tilt_pct", 3.0)))
    ks = gaussian_filter1d(course.kappa, 4.0)
    return t * np.tanh(np.interp(s, course.s, ks) * cam.get("full_tilt_radius_m", 300.0))


def place_table(sol: Solution, course: Course, places):
    T = sol.table
    rows = []
    bt = built_tilt(course, T.map_station_m.to_numpy())
    for pl in places:
        a, b = pl["from_m"] % course.L, pl["to_m"] % course.L
        m = ((T.map_station_m >= a) & (T.map_station_m <= b)) if a <= b else ((T.map_station_m >= a) | (T.map_station_m <= b))
        q = T[m & T.tilt_pct.notna()]
        kap = course.kappa_at(T.map_station_m[m].to_numpy())
        turn = float(np.degrees(np.sum(kap) * BIN))
        r = dict(place=pl["name"], from_m=round(a), to_m=round(b), bend_deg=round(turn, 1),
                 built_tilt_pct=round(float(np.mean(bt[m.to_numpy()])), 2))
        if len(q):
            w = 1 / q.sigma_pct ** 2
            r.update(tilt_pct=round(float(np.sum(w * q.tilt_pct) / w.sum()), 2),
                     sigma_pct=round(float(q.sigma_pct.median()), 2),          # correlated along the road: not reduced
                     directions=",".join(sorted(set(q.directions))), cover_pct=round(100 * len(q) / max(1, m.sum())))
            # banked into the bend (left-hander: tilt < 0; right-hander: tilt > 0) or adverse
            if abs(turn) >= 8 and abs(r["tilt_pct"]) > 2 * r["sigma_pct"]:
                r["reading"] = "banked into the bend" if np.sign(r["tilt_pct"]) == -np.sign(turn) else "falls to the outside"
            elif abs(r["tilt_pct"]) > 2 * r["sigma_pct"]:
                r["reading"] = "falls " + ("right" if r["tilt_pct"] > 0 else "left") + " (near straight)"
            else:
                r["reading"] = "no tilt beyond 2 sigma"
        else:
            r.update(tilt_pct=np.nan, sigma_pct=np.nan, directions="none", cover_pct=0, reading="no data")
        rows.append(r)
    return pd.DataFrame(rows)


def coverage_table(sol: Solution, course: Course, gate_sigma):
    """Contiguous stretches by state: both / race only / reverse only, mount source, and what each lacks."""
    T = sol.table
    state = T.directions.fillna("").to_numpy()
    rows = []
    i = 0
    n = len(T)
    while i < n:
        j = i
        while j + 1 < n and state[j + 1] == state[i]:
            j += 1
        q = T.iloc[i:j + 1]
        if state[i] == "":
            lacks = "no run: drive it both ways"
        elif state[i] == "both":
            lacks = "nothing structural; more passes cut the noise"
        else:
            other = "reverse" if state[i] == "race" else "race"
            runs = set(",".join(q[f"runs_{'race' if state[i] == 'race' else 'rev'}"]).split(",")) - {""}
            how = "; ".join(sorted({sol.c_method.get(r, "?") for r in runs}))
            lacks = f"the {other} direction (tilt rests on the crown assumption and the mount: {how})"
        good = (q.sigma_pct <= gate_sigma).mean() if state[i] else 0.0
        rows.append(dict(from_m=round(i * BIN), to_m=round((j + 1) * BIN), length_m=round((j - i + 1) * BIN),
                         directions=state[i] or "none", median_sigma_pct=round(float(q.sigma_pct.median()), 2) if state[i] else np.nan,
                         share_within_gate=round(float(good), 2), lacks=lacks))
        i = j + 1
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- recovery test
def bend_banking(course: Course, amp=4.0, min_turn_deg=8.0, max_radius=400.0):
    """A known banking pattern: amp % into every bend tighter than max_radius (right-hander: + tilt)."""
    ks = gaussian_filter1d(course.kappa, 15.0)
    inbend = np.abs(ks) > 1 / max_radius
    t = np.where(inbend, -np.sign(ks) * amp, 0.0)
    t = gaussian_filter1d(t, 5.0)
    return lambda s: np.interp(s, course.s, t), t


def pulses(course: Course, lengths=(20, 40, 80, 160, 320), amp=4.0, start=None, gap=500.0, segments=None):
    """Square pulses of tilt of given lengths, laid one after another inside the given covered segments."""
    t = np.zeros(len(course.s))
    placed = []
    for a, b in segments:
        x = a + 100.0
        for L_ in lengths * 50:
            if x + L_ + 100 > b:
                break
            m = (course.s >= x) & (course.s < x + L_)
            t[m] = amp
            placed.append((x, x + L_, L_))
            x += L_ + gap
    return (lambda s: np.interp(s, course.s, t)), placed


def recovery(base: Solution, test: Solution, inj_fn, course: Course, mask=None):
    T0, T1 = base.table, test.table
    s = T0.map_station_m.to_numpy()
    tin = inj_fn(s)
    d = (T1.tilt_pct - T0.tilt_pct).to_numpy()
    ok = np.isfinite(d) & (np.abs(tin) > 0.5 * np.abs(tin).max()) if mask is None else (np.isfinite(d) & mask)
    if ok.sum() < 3:
        return dict(n=int(ok.sum()))
    slope = float(np.sum(d[ok] * tin[ok]) / np.sum(tin[ok] ** 2))
    return dict(n=int(ok.sum()), slope=round(slope, 3), mean_injected=round(float(np.mean(tin[ok])), 2),
                mean_recovered=round(float(np.mean(d[ok] * np.sign(tin[ok]))), 2))


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, default=ROOT / "out/crossfall")
    ap.add_argument("--table", type=Path, help="committed table to write (only bins that pass the gate)")
    ap.add_argument("--widths", type=Path, help="optional built centreline (map_station_m, width_m) for the lane check")
    ap.add_argument("--smooth-m", type=float, default=20.0)
    ap.add_argument("--gate-sigma", type=float, default=1.5, help="rows with a larger sigma are not written to --table")
    ap.add_argument("--sigma-crown", type=float, default=0.0,
                    help="extra crown-variation sigma for one-direction bins (the data's own already sits in the noise term)")
    ap.add_argument("--inject-test", action="store_true", help="run the synthetic-banking recovery tests")
    a = ap.parse_args(argv)
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    course = Course(widths=a.widths)
    runs = [load_run(r, course, out / "cache") for r in a.runs]

    # first pass, to get frames for the standstill links; then the real solve with the links
    sol, B, per_run, runs = analyse(None, course, runs_loaded=runs, smooth_m=a.smooth_m, sigma_crown=a.sigma_crown)
    links, link_rows = standstill_links(per_run)
    diag_links = {r: (o, off, s_) for r, (o, off, s_) in links.items()}

    sol, B, per_run, _ = _analyse_with_links(runs, course, diag_links, a)
    T = sol.table
    # per-lane slopes (race frame, + = rising to the left), relative to a 2.5 % mean crown, where both ways were driven:
    # a road that is one plane shows the same slope in both lanes; a crowned road differs by twice the crown
    T["left_lane_slope_pct"] = np.where(T.directions == "both", T.t_race - 2.5, np.nan)
    T["right_lane_slope_pct"] = np.where(T.directions == "both", T.t_rev + 2.5, np.nan)
    T["crown_rel_pct"] = np.where(T.directions == "both", 2.5 - (T.t_race - T.t_rev) / 2, np.nan)
    T.to_csv(out / "crossfall_by_10m.csv", index=False)
    B.to_csv(out / "bins_per_pass.csv", index=False)
    summary = dict(diag=_jsonable(sol.diag), links=link_rows)

    # body roll: other estimators (off course, tight slow turns), trap (on course)
    other = k_other_estimators(per_run)
    summary["k_other"] = {r: {m: dict(k_pct_per_g=round(v[0], 2), deg_per_g=round(deg_per_g(v[0]), 2) if np.isfinite(v[0]) else None,
                                      sigma=round(v[1], 2), samples=v[2]) for m, v in d.items()} for r, d in other.items()}
    summary["stops_on_course"] = onroad_stops(per_run, sol)
    summary["fwd_axis_stability"] = fwd_axis_stability(per_run)

    # validation 1: two-direction repeatability at several station scales
    both = (T.n_race > 0) & (T.n_rev > 0)
    rep = {}
    for sm in (0, 20, 50, 100):
        s2, *_ = _analyse_with_links(runs, course, diag_links, a, smooth_m=sm)
        t2 = s2.table
        bb = (t2.n_race > 0) & (t2.n_rev > 0)
        dd = (t2.t_race - t2.t_rev)[bb]
        rep[sm] = dict(rms_race_minus_rev=round(float(np.sqrt(np.mean(dd ** 2))), 2),
                       corr=round(float(np.corrcoef(t2.t_race[bb], t2.t_rev[bb])[0, 1]), 3),
                       tilt_sd=round(float(t2.tilt_pct[bb].std()), 2), bins=int(bb.sum()))
    summary["repeatability"] = rep

    # validation 2: split-half of the mount constant (alternating 500 m blocks; and stretch by stretch)
    summary["split_half"] = split_half(B, sol, course)

    # validation 3: synthetic banking injected into the raw accelerometer
    if a.inject_test:
        summary["recovery"] = recovery_tests(runs, course, diag_links, a, sol)

    # places
    places = named_places(course, extra=[("Selborne Drive (1,560-1,805)", 1560, 1805),
                                         ("Glencrutchery Road (59,990-60,799)", 59990, 60799)])
    pt = place_table(sol, course, places)
    pt.to_csv(out / "crossfall_places.csv", index=False)
    cov = coverage_table(sol, course, a.gate_sigma)
    cov.to_csv(out / "crossfall_coverage.csv", index=False)
    (out / "crossfall_summary.json").write_text(json.dumps(_jsonable(summary), indent=1))

    # the committed table: only measured bins within the gate
    if a.table:
        keep = T.tilt_pct.notna() & (T.sigma_pct <= a.gate_sigma)
        dates = sorted({r.name.split("_")[1] for r in runs if r.name.count("_") >= 2})
        src = f"MEASURED: {SOURCE} {'+'.join(dates)}, tools/car_run_crossfall.py"
        flags = [";".join(f for f, on in (("stop", st_), ("lane", ln_)) if on)
                 for st_, ln_ in zip(T.stop_flag[keep], T.lane_flag[keep])]
        tab = pd.DataFrame(dict(map_station_m=T.map_station_m[keep].round(1), tilt_pct=T.tilt_pct[keep].round(2),
                                sigma_pct=T.sigma_pct[keep].round(2), passes=T.passes[keep].astype(int),
                                directions=T.directions[keep], source=src, flags=flags))
        tab.to_csv(a.table, index=False)
        print(f"wrote {a.table}: {len(tab)} rows ({len(tab) * BIN / 1000:.2f} km), gate sigma <= {a.gate_sigma} %")

    _print_summary(sol, summary, pt, cov)
    return sol, summary


def _analyse_with_links(runs, course, links, a, **kw):
    smooth_m = kw.pop("smooth_m", a.smooth_m)
    return analyse(None, course, runs_loaded=runs, links=links, smooth_m=smooth_m, sigma_crown=a.sigma_crown, **kw)


def split_half(B, sol: Solution, course: Course, block_bins=50):
    """Mount constant from half the two-direction bins, applied to one-direction estimates in the other half."""
    P = pair_bins(B)
    res = {}
    k = sol.k
    for r in sorted(P.run.unique()):
        Q = P[P.run == r].copy()
        if len(Q) < 60:
            continue
        z = (Q.YR - k * Q.AR + Q.YV - k * Q.AV) / 2
        tb = (Q.YR - k * Q.AR - Q.YV + k * Q.AV) / 2                        # both-direction tilt, c-free
        half = ((Q.b // block_bins) % 2).to_numpy()
        out = {}
        for h in (0, 1):
            c_h = float(z[half == h].mean())
            o = half != h
            tR = (Q.YR - k * Q.AR - c_h)[o]
            tV = -(Q.YV - k * Q.AV - c_h)[o]
            out[f"half{h}"] = dict(c=round(c_h, 2), bins=int((half == h).sum()),
                                   race_only_minus_both_mean=round(float((tR - tb[o]).mean()), 2),
                                   race_only_minus_both_rms=round(float(np.sqrt(((tR - tb[o]) ** 2).mean())), 2),
                                   rev_only_minus_both_rms=round(float(np.sqrt(((tV - tb[o]) ** 2).mean())), 2))
        # stretch by stretch (separate parts of the run far apart): c in each contiguous overlap stretch
        parts = []
        bb = Q.b.to_numpy()
        cut = np.r_[0, np.flatnonzero(np.diff(bb) > 20) + 1, len(bb)]
        for i0, i1 in zip(cut[:-1], cut[1:]):
            if i1 - i0 >= 20:
                parts.append(dict(from_m=int(bb[i0] * BIN), to_m=int((bb[i1 - 1] + 1) * BIN), c=round(float(z.iloc[i0:i1].mean()), 2),
                                  sd=round(float(z.iloc[i0:i1].std()), 2), bins=int(i1 - i0)))
        # the zero-mean prior, tested where the answer is known: c from each one-direction pass alone
        prior = {}
        for p_, g in B[(B.run == r) & ~B.off_line].groupby("pass_"):
            if len(g) >= 100:
                prior[p_] = dict(km=round(len(g) * BIN / 1000, 2), c_prior=round(float((g.Y - k * g.A).mean()), 2),
                                 c_both=round(sol.c[r], 2))
                z_ = (g.Y - k * g.A).to_numpy()
                for km_ in (1.0, 2.0, 4.5):
                    n_ = int(km_ * 1000 / BIN)
                    if len(z_) >= n_:
                        errs = [z_[i:i + n_].mean() - sol.c[r] for i in range(0, len(z_) - n_ + 1, max(1, n_ // 2))]
                        prior[p_][f"err_{km_:g}km"] = [round(float(e), 2) for e in errs]
        out["stretches"] = parts
        out["prior_check"] = prior
        res[r] = out
    return res


def recovery_tests(runs, course, links, a, base: Solution):
    res = {}
    fn, tb = bend_banking(course)
    T0 = base.table
    covered = T0.tilt_pct.notna().to_numpy()
    for label, kw in (("k IV + two-direction (as used)", {}), ("k on-course (the trap)", dict(k_method="on_course")),
                      ("k fixed at the baseline (smoothing and mount only)", dict(k_method="fixed", k_override=(base.k, base.sigma_k, "fixed")))):
        b0, *_ = _analyse_with_links(runs, course, links, a, **kw)
        b1, *_ = _analyse_with_links(runs, course, links, a, inject=fn, **kw)
        r = {}
        for st in ("both", "race", "reverse"):
            m = (b0.table.directions == st).to_numpy() & (np.abs(fn(T0.map_station_m.to_numpy())) > 2.0)
            r[st] = recovery(b0, b1, fn, course, mask=m)
        r["k_after_injection"] = round(b1.k, 2)
        r["k_before"] = round(b0.k, 2)
        r["c_shift"] = {k_: round(b1.c[k_] - b0.c[k_], 2) for k_ in b0.c}
        res[label] = r
    # resolution: square pulses of 4 % laid on covered stretches
    segs = []
    T = T0
    for a_, b_ in runs_of(covered):
        if (b_ - a_) * BIN > 1200:
            segs.append((a_ * BIN, b_ * BIN))
    pf, placed = pulses(course, segments=segs)
    b0 = base
    b1, *_ = _analyse_with_links(runs, course, links, a, inject=pf)
    rows = []
    s = T.map_station_m.to_numpy()
    d = (b1.table.tilt_pct - b0.table.tilt_pct).to_numpy()
    for x0, x1, L_ in placed:
        m = (s >= x0) & (s < x1) & np.isfinite(d)
        mm = (s >= x0 - 30) & (s < x1 + 30) & np.isfinite(d)
        if m.sum():
            rows.append(dict(length_m=L_, from_m=round(x0), dirs=",".join(sorted(set(b0.table.directions[m]))),
                             mean_frac=round(float(d[m].mean() / 4.0), 2), peak_frac=round(float(np.nanmax(d[mm]) / 4.0), 2)))
    pr = pd.DataFrame(rows)
    res["pulses"] = pr.groupby("length_m").agg(n=("mean_frac", "size"), mean_frac=("mean_frac", "mean"),
                                               peak_frac=("peak_frac", "mean")).round(2).reset_index().to_dict("records") if len(pr) else []
    return res


def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else round(float(x), 4)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, pd.DataFrame):
        return x.to_dict("records")
    return x


def _print_summary(sol, summary, pt, cov):
    print(f"body roll: {sol.k:.2f} % per g ({deg_per_g(sol.k):.2f} deg/g) +/- {sol.sigma_k:.2f}  [{sol.k_method}]")
    for r in sol.c:
        print(f"  mount constant {r}: {sol.c[r]:+.2f} +/- {sol.sigma_c[r]:.2f} %  [{sol.c_method[r]}]")
    print(f"noise per pass per bin: {sol.sigma_n:.2f} %")
    print(json.dumps(_jsonable({k: summary[k] for k in summary if k not in ("stops_on_course", "fwd_axis_stability")}), indent=1)[:6000])
    print(pt.to_string(index=False))
    print(cov[cov.directions != "none"].to_string(index=False))


if __name__ == "__main__":
    main()
