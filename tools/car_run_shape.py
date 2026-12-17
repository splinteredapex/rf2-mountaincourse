"""Vertical shape of the road (crests and dips of about 26 m and longer) from the accelerometer in Chris's car runs.

    python tools/car_run_shape.py work/car_runs/run_A [work/car_runs/run_B ...] --out data/road_curvature_measured.csv

A car that follows the road at speed v feels v^2 x the road's vertical curvature on top of gravity. Divided by v^2 that
is the road's own shape, whatever the speed: it has no barometer lag and far less noise than a pressure height at the
length of a crest. pipeline/fuse_drives.py (drives.shape) puts it on top of the hills the rides and barometers give.

Method, per run (sensor averaging, map matching and car axes from tools/car_run_crossfall.py):
1. Force along the car's up axis, less the share of the cornering force that leaks into it when the car leans.
2. Stations lined up with the map: yaw rate / speed against the map line's curvature, 800 m windows.
3. Curvature = (force - g cos(grade)) / v^2 on a 2 m grid, each pass about its own mean; none under MIN_V m/s or within
   30 m of a pass end. Passes of one direction are averaged.
4. The two directions are lined up with each other (600 m windows) and each moved half way: what is left of the station
   error (GNSS lag, along-track error) has opposite signs in the two.

Output, map stations only (no positions, no times): station_m, curv_race, curv_rev (1e-6 per metre, + = a dip; blank =
not measured). Give every run each time: the file is rebuilt from all of them. Read-only on the run folders.
MEASURED 16 Dec 2026: race against reverse r = 0.82 (0.90 lined up) at 8 m smoothing, the 0.35.1 road 0.47
(docs/car-run-20261216.md).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "pipeline"))
import car_run_crossfall as cx  # noqa: E402
from fuse_drives import nan_lowpass  # noqa: E402

STEP = 2.0
MIN_V = 8.0                # m/s: slower than this v^2 is too small to divide by
END_M = 30.0               # trimmed at both ends of a pass (filter edges, pulling away)


def map_shift(s, kappa, course, win=800.0, hop=400.0, search=40, min_r=0.6):
    """Station correction along one pass: the car's plan curvature (race frame) against the map's, in windows.
    Straight windows (nothing to match) and poor matches are skipped; the shift is interpolated between the rest."""
    o = np.argsort(s)
    lo, hi = np.ceil(s.min()), np.floor(s.max())
    cent, sh = [], []
    for c0 in np.arange(lo, hi, hop):
        g = np.arange(c0, min(c0 + win, hi), 2.0)
        if len(g) < 150 or np.std(course.kappa_at(g)) < 2e-4:
            continue
        kg = np.interp(g, s[o], kappa[o])
        r = [np.corrcoef(kg, course.kappa_at(g + d))[0, 1] for d in range(-search, search + 1)]
        if max(r) >= min_r:
            cent.append(g.mean())
            sh.append(float(int(np.argmax(r)) - search))
    if not cent:
        return np.zeros(len(s))
    sh = np.array(sh)
    if len(sh) >= 3:
        sh = np.array([np.median(sh[max(0, i - 1):i + 2]) for i in range(len(sh))])
    return np.interp(s, cent, sh)


def pass_curvature(s, v, f_up, n_grid, grade=None, step=STEP):
    """One pass on the lap grid: (grid rows, curvature 1/m, usable). s: unwrapped map station, f_up in m/s^2."""
    i = np.round(s / step).astype(int)
    lo, n = i.min(), i.max() - i.min() + 1
    c = np.bincount(i - lo, minlength=n)
    x = np.arange(n)
    f = np.bincount(i - lo, f_up, minlength=n) / np.maximum(c, 1)
    vv = np.bincount(i - lo, v, minlength=n) / np.maximum(c, 1)
    f, vv = np.interp(x, x[c > 0], f[c > 0]), np.interp(x, x[c > 0], vv[c > 0])
    rows = (lo + x) % n_grid
    g_road = cx.G * (1 - 0.5 * (grade[rows] if grade is not None else np.zeros(n)) ** 2)   # g cos(grade)
    a = f - g_road
    a = a - a.mean()
    ok = gaussian_filter1d((vv > MIN_V).astype(float), 10) > 0.98
    e = int(END_M / step)
    ok &= (x >= e) & (x < n - e)
    return rows, a / np.maximum(vv, 1.0) ** 2, ok


def line_up(race, rev, step=STEP, win=600.0, hop=200.0, search=24.0, min_r=0.6):
    """Metres the reverse reading sits ahead of the race reading at every grid row (0 where nothing matches)."""
    def band(k):
        q = nan_lowpass(k, 5.0 / step)
        return q - nan_lowpass(q, 100.0 / step)
    a, b = band(race), band(rev)
    n, w, m = len(a), int(win / 2 / step), int(search / step)
    cent, d_ = [], []
    for c in range(w, n - w, int(hop / step)):
        idx = np.arange(c - w, c + w)
        best = (-2.0, 0)
        for d in range(-m, m + 1):
            x, y = a[idx], b[np.clip(idx + d, 0, n - 1)]
            ok = np.isfinite(x) & np.isfinite(y)
            if ok.sum() < w:
                continue
            r = np.corrcoef(x[ok], y[ok])[0, 1]
            if r > best[0]:
                best = (r, d)
        if best[0] >= min_r and abs(best[1]) < m:
            cent.append(c)
            d_.append(best[1] * step)
    if not cent:
        return np.zeros(n)
    med = pd.Series(d_).rolling(5, center=True, min_periods=1).median().to_numpy(float)
    return np.interp(np.arange(n), cent, gaussian_filter1d(med, 1.0))


def move(k, d, step=STEP):
    """The series read d metres further on (d per row); blank stays blank."""
    x = np.arange(len(k)) + np.asarray(d) / step
    ok = np.interp(x, np.arange(len(k)), np.isfinite(k).astype(float)) > 0.99
    return np.where(ok, np.interp(x, np.arange(len(k)), np.nan_to_num(k)), np.nan)


def measure(run_dirs, course, cache=None, grade=None):
    n = len(np.arange(0.0, course.L, STEP))
    num, den = {1: np.zeros(n), -1: np.zeros(n)}, {1: np.zeros(n), -1: np.zeros(n)}
    for rd in run_dirs:
        run = cx.load_run(Path(rd), course, cache)
        fr = cx.fit_frame(run)
        y, a_lat, v, w = cx.slope_series(run, fr)
        f_up = run.acc @ fr.up
        kyaw = gaussian_filter1d(w, cx.FS * 0.25)
        for p in range(len(run.passes)):
            m = (run.pass_id == p) & (v > 4.0) & np.isfinite(run.s) & np.isfinite(y)
            if m.sum() < cx.FS * 20:
                continue
            d = int(run.dirn[m][0])
            s = np.unwrap(run.s[m], period=course.L)
            s = s + map_shift(s, d * kyaw[m] / v[m], course)
            f = f_up[m] + a_lat[m] * cx.G * (y[m] - y[m].mean()) / 100.0
            rows, k, ok = pass_curvature(s, v[m], f, n, grade)
            np.add.at(num[d], rows[ok], k[ok])
            np.add.at(den[d], rows[ok], 1.0)
    out = {d: np.where(den[d] > 0, num[d] / np.maximum(den[d], 1.0), np.nan) for d in (1, -1)}
    ahead = line_up(out[1], out[-1])
    return move(out[1], -ahead / 2), move(out[-1], ahead / 2), ahead


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--cache", type=Path, default=None, help="50 Hz sensor cache of car_run_crossfall.py")
    a = ap.parse_args(argv)
    course = cx.Course()
    n = len(np.arange(0.0, course.L, STEP))
    grade, prof = None, ROOT / "data/road_profile.csv"
    if prof.exists():                                   # only for g cos(grade): a few thousandths of g
        p = pd.read_csv(prof)
        z = gaussian_filter1d(np.interp(np.arange(n) * STEP, p.station_m, p.height_m), 5)
        grade = np.gradient(z, STEP)
    race, rev, ahead = measure(a.runs, course, a.cache, grade)
    f = lambda k: ["" if not np.isfinite(x) else f"{1e6 * x:.0f}" for x in k]
    pd.DataFrame(dict(station_m=(np.arange(n) * STEP).round(1), curv_race=f(race), curv_rev=f(rev))).to_csv(a.out, index=False)
    both = np.isfinite(race) & np.isfinite(rev)
    sm = lambda k: nan_lowpass(k, 4) - nan_lowpass(nan_lowpass(k, 4), 50)
    ra, rb = sm(race)[both], sm(rev)[both]
    print(f"wrote {a.out}: both ways {both.sum() * STEP / 1000:.1f} km, one way "
          f"{(np.isfinite(race) ^ np.isfinite(rev)).sum() * STEP / 1000:.1f} km; race against reverse r = "
          f"{np.corrcoef(ra, rb)[0, 1]:.2f} at 8 m smoothing; lined up by {np.median(ahead):+.0f} m (median)")


if __name__ == "__main__":
    main()
