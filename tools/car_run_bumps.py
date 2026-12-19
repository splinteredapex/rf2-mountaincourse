"""Size and shape of the short bumps (about 3 to 26 m long) from Chris's car runs: the road, not what the car felt.

    python tools/car_run_bumps.py work/car_runs/run_A [...] --places data/measured_bumps_20261216.csv \
        --also 36400 40085 --out data/measured_bump_shapes.csv [--cache out/crossfall_20261216/cache] [--report out/bumps/report.csv]

A bump is a fixed shape in the tarmac. How hard a car feels it depends on speed, springs and wheelbase, so the jolt is
no size. This works the jolt back to the road:
1. The car is calibrated from its own recording (fit_car). Its vertical acceleration spectrum at nine speeds is the road's
   spectrum (a function of wavelength) times the car's response (a function of frequency): two things that part only when
   the speed changes. The response is a quarter car (ride frequency, damping, wheel hop) seen from the dash: the front axle's
   share plus the rear axle's, a wheelbase later. At long waves the car follows the road, which fixes the scale.
2. Each pass is divided by that response (road_from_accel), with a Wiener weight where the car hardly moves (a wave of
   twice the wheelbase, about 5.5 m, lifts one axle as it drops the other, so it is nearly invisible).
3. The part longer than elevation's measured profile already has is taken out (a 6 m gaussian, drives.shape.smooth_m),
   so a shape can be added on top of the profile without counting anything twice.
4. The two directions (two lanes) are lined up at each place and compared. Gate B3: shapes agree r >= 0.6 and heights
   within a factor 1.6. Those are averaged; the rest are listed, not built. Waves under about 9 m are left out: the two
   lanes do not share them (agreement 0.2 and less), so they are patches in one lane, not a bump across the road.

Acceptance tests were fixed first; results in docs/car-run-20261216.md. No positions or times are written: map stations only.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
from scipy.signal import welch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "pipeline"))
import car_run_crossfall as cx  # noqa: E402
import car_run_shape as cs  # noqa: E402

FS = cx.FS
STEP = 0.5                                  # m, station step of a shape
PROFILE_SMOOTH_M = 6.0                      # drives.shape.smooth_m: what the measured profile already holds
REACH_M, FINE_M = 60.0, 2.0                  # two directions are lined up over this reach, with this much play at the place
LANE_M = 1.7                                # m, gaussian: waves under about 9 m are each lane's own (agreement 0.2), left out
HALF_M = 15.0                               # a shape reaches this far either side of its place
F_MAX = 12.0                                # Hz: above this the phone's mount and the tyres rule
NOISE = 3e-4                                # (m/s^2)^2/Hz: what one lane's wheel path adds, flat (quiet road at 12 Hz)
SPEEDS = (10, 12.5, 14.5, 16, 17.5, 19, 20.5, 22, 24, 28)
R_MIN, RATIO_MAX, SHIFT_M = 0.6, 1.6, 12.0  # gate B3
CAR_KEYS = ("f0", "zeta", "f_hop", "mu", "front", "wheelbase")


def response(f, v, car):
    """Body acceleration at the dash per metre of road, at frequency f (Hz) and speed v (m/s). car: dict of CAR_KEYS."""
    s = 2j * np.pi * np.asarray(f, float)
    ks = (2 * np.pi * car["f0"]) ** 2                       # per sprung mass
    c = 2 * car["zeta"] * 2 * np.pi * car["f0"]
    kt = max((2 * np.pi * car["f_hop"]) ** 2 * car["mu"] - ks, 2 * ks)
    a = ks + c * s
    quarter = s ** 2 * a * kt / ((s ** 2 + a) * (car["mu"] * s ** 2 + kt + a) - a ** 2)
    return quarter * (car["front"] + (1 - car["front"]) * np.exp(-s * car["wheelbase"] / v))


def fit_car(passes, nw=512):
    """The car's response from (acceleration, speed) series alone. Returns (car, road slope, RMS misfit in dB)."""
    bins = {}
    for a, v in passes:
        for j in range(0, len(a) - nw, nw // 2):
            w = v[j:j + nw]
            k = int(np.searchsorted(SPEEDS, w.mean())) - 1
            if w.min() > 9 and w.std() < 1.2 and 0 <= k < len(SPEEDS) - 1:
                f, p = welch(a[j:j + nw], FS, nperseg=nw, detrend="linear")
                bins.setdefault(k, []).append((p, w.mean()))
    bins = {k: b for k, b in bins.items() if len(b) >= 8}
    m = (f >= 0.5) & (f <= F_MAX)
    ff = f[m]
    vs = [np.mean([q[1] for q in b]) for b in bins.values()]
    ys = [np.log(np.median([q[0] for q in b], axis=0)[m]) for b in bins.values()]
    nb = len(vs)

    def misfit(p):
        car = dict(zip(CAR_KEYS, p[:6]))
        out = []
        for i, (v, y) in enumerate(zip(vs, ys)):            # each speed has its own roads: level free, slope shared
            r = p[6 + i] - p[6 + nb] * np.log(ff / v) - np.log(v) + 2 * np.log(np.abs(response(ff, v, car))) - y
            out.append(r / np.sqrt(ff))
        return np.concatenate(out)
    best = None
    for front in (0.55, 0.75):
        for f0 in (1.2, 1.7):
            x0 = [f0, 0.3, 11, 0.12, front, 2.7] + [-13.0] * nb + [2.2]
            lo = [0.8, 0.1, 7, 0.05, 0.3, 2.2] + [-30.0] * nb + [1.5]
            hi = [2.5, 0.9, 18, 0.25, 1.0, 3.1] + [0.0] * nb + [3.5]
            r = least_squares(misfit, x0, bounds=(lo, hi), loss="soft_l1")
            best = r if best is None or r.cost < best.cost else best
    db = 10 / np.log(10) * np.sqrt(np.mean((misfit(best.x) * np.tile(np.sqrt(ff), nb)) ** 2))
    return dict(zip(CAR_KEYS, map(float, best.x[:6]))), float(best.x[6 + nb]), float(db)


def road_from_accel(a, v, car, slope=2.4, noise=NOISE):
    """Road height (m) under the car along one stretch at steady speed, from body acceleration at FS. Wiener inverse: the
    road's own spectrum (slope; level from the stretch itself) against the noise. Waves over about 60 m are left out."""
    n = len(a)
    taper = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / (0.1 * n), 0, 1)
    f = np.fft.rfftfreq(n, 1 / FS)
    A = np.fft.rfft((a - a.mean()) * taper)
    f_ = np.maximum(f, f[1])
    H = response(f_, v, car)
    band = (f > 0.8) & (f < 6)
    shape = (f_ / v) ** -slope / v
    power = np.abs(A) ** 2 * 2 / (FS * np.sum(taper ** 2))
    level = np.median(power[band] / (np.abs(H[band]) ** 2 * shape[band])) / np.log(2)
    w = np.conj(H) / (np.abs(H) ** 2 + noise / (level * shape))
    w = w * (1 / (1 + (v / 60.0 / f_) ** 8)) / (1 + (f_ / F_MAX) ** 8)
    w[0] = 0
    return np.fft.irfft(A * w, n)


def car_from_road(z, v, car):
    """Body acceleration along a stretch from a road height series at FS (the forward model, for the tests)."""
    f = np.maximum(np.fft.rfftfreq(len(z), 1 / FS), 1e-6)
    Z = np.fft.rfft(z) * response(f, v, car)
    Z[0] = 0
    return np.fft.irfft(Z, len(z))


def short_part(z, step=STEP):
    """What the measured profile (6 m gaussian on the same road) leaves out, less what only one lane has."""
    return gaussian_filter1d(z, LANE_M / step) - gaussian_filter1d(z, PROFILE_SMOOTH_M / step)


def load_passes(run_dirs, course, cache):
    out = []
    for rd in run_dirs:
        run = cx.load_run(Path(rd), course, cache)
        fr = cx.fit_frame(run)
        _, _, v, w = cx.slope_series(run, fr)
        f_up = run.acc @ fr.up
        kyaw = gaussian_filter1d(w, FS * 0.25)
        for p in range(len(run.passes)):
            m = (run.pass_id == p) & np.isfinite(run.s)
            if m.sum() < FS * 20:
                continue
            d = int(run.dirn[m][0])
            s = np.unwrap(run.s[m], period=course.L)
            s = s + cs.map_shift(s, d * kyaw[m] / np.maximum(v[m], 1.0), course)
            out.append(dict(day=Path(rd).name[4:12], d=d, s=s, a=f_up[m], v=v[m]))
    return out


def stretch(p, place, reach_m=120.0):
    """Indices of a pass within reach_m of a place (and at least 5 s), or None where the car was slow or not there."""
    i = np.flatnonzero(np.abs(p["s"] - place) < reach_m)
    if len(i) < 5 * FS or abs(p["s"][i[0]] - p["s"][i[-1]]) < 1.6 * reach_m:
        return None
    i = np.arange(i[0], i[-1] + 1)
    v = p["v"][i]
    return i if v.min() > 8 and v.std() / v.mean() < 0.15 else None


def shape_at(p, place, car, slope):
    """(short-wave road height on place +/- REACH_M, mean speed) from one pass, race frame; or None."""
    i = stretch(p, place)
    if i is None:
        return None
    v = float(p["v"][i].mean())
    z = road_from_accel(p["a"][i], v, car, slope)
    g = np.arange(-60.0, 60.0 + STEP / 2, STEP)
    o = np.argsort(p["s"][i], kind="stable")
    z = short_part(np.interp(place + g, p["s"][i][o], z[o]))
    k = np.abs(g) <= REACH_M + 1e-9
    return z[k], v


def window(half=HALF_M):
    """Weight over a shape: whole in the middle, nothing at the ends."""
    g = np.arange(-half, half + STEP / 2, STEP)
    return g, np.clip((half - np.abs(g)) / 4.0, 0, 1)


def corr(x, y):
    return float(x @ y / np.sqrt((x @ x) * (y @ y)))


def cut(a, b, d, half):
    """a and b (+/-REACH_M) cut to +/- half rows with b read d rows further on; each gives way by half the shift."""
    ia, ib = len(a) // 2 - d // 2, len(b) // 2 + d - d // 2
    return a[ia - half:ia + half + 1], b[ib - half:ib + half + 1]


def offsets(passes, car, slope, hop=40.0, r_min=0.6):
    """How far (m) the reverse pass reads a place ahead of the race pass, along the lap: the best fit of each 96 m of
    short-wave road, kept where it fits, then a running median, since the station error drifts and does not jump.
    Returns (stations, offsets). One smooth line for the lap: a place may not choose its own (a short wavy shape slid
    freely fits a strange one at r >= 0.6 half the time)."""
    m, n = int(SHIFT_M / STEP), int((REACH_M - SHIFT_M) / STEP)
    race, rev = (latest(passes, d) for d in (1, -1))
    lo, hi = max(p_[0]["s"].min() for p_ in (race, rev) if p_), max(p["s"].max() for p in race + rev)
    cent, off = [], []
    for c in np.arange(min(lo, 0.0), hi, hop):
        a, b = first(race, c, car, slope), first(rev, c, car, slope)
        if a is None or b is None:
            continue
        r = [corr(*cut(a[0], b[0], d, n)) for d in range(-m, m + 1)]
        if max(r) >= r_min and 0 < int(np.argmax(r)) < 2 * m:
            cent.append(c)
            off.append((int(np.argmax(r)) - m) * STEP)
    med = pd.Series(off).rolling(9, center=True, min_periods=1).median().to_numpy(float)
    return np.array(cent), med


def latest(passes, d):
    """The passes of one direction, newest day first."""
    return sorted((p for p in passes if p["d"] == d), key=lambda p: p["day"], reverse=True)


def first(passes, place, car, slope):
    return next((q for q in (shape_at(p, place, car, slope) for p in passes) if q is not None), None)


def match(a, b, expect=0.0):
    """The two directions at one place: (a, b cut to +/-HALF_M, shift of b in m, r), FINE_M of play round `expect`."""
    g, w = window()
    h, e, f = int(HALF_M / STEP), int(round(expect / STEP)), int(FINE_M / STEP)
    d = max(range(e - f, e + f + 1), key=lambda q: corr(*(z * w for z in cut(a, b, q, h))))
    za, zb = cut(a, b, d, h)
    return za, zb, d * STEP, corr(za * w, zb * w)


def height(z):
    """Peak to trough over the middle of a shape, m."""
    g, w = window()
    return float(np.ptp(z * w))


def size_places(passes, places, car, slope, off):
    """One row and (if both ways and through the gate) one shape per place. off: offsets()."""
    race, rev = latest(passes, 1), latest(passes, -1)
    rows, shapes = [], {}
    for pl in places:
        a, b = first(race, pl, car, slope), first(rev, pl, car, slope)
        row = dict(place_m=pl, race=a is not None, rev=b is not None, built=False)
        if a and b:
            za, zb, sh, r = match(a[0], b[0], np.interp(pl, *off))
            ha, hb = height(za), height(zb)
            ok = r >= R_MIN and max(ha, hb) <= RATIO_MAX * min(ha, hb)
            row.update(v_race=a[1], v_rev=b[1], h_race_mm=1000 * ha, h_rev_mm=1000 * hb, shift_m=sh, r=r, built=bool(ok))
            if ok:
                shapes[pl] = (za + zb) / 2
        rows.append(row)
    return pd.DataFrame(rows), shapes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--places", type=Path, default=ROOT / "data/measured_bumps_20261216.csv")
    ap.add_argument("--also", type=float, nargs="*", default=[], help="more map stations to try")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--report", type=Path, default=None)
    ap.add_argument("--cache", type=Path, default=None)
    a = ap.parse_args(argv)
    passes = load_passes(a.runs, cx.Course(), a.cache)
    car, slope, db = fit_car([(p["a"], p["v"]) for p in passes])
    print("car:", {k: round(v, 3) for k, v in car.items()}, f"road slope {slope:.2f}, misfit {db:.1f} dB")
    b = pd.read_csv(a.places)
    places = sorted(b.map_station_m[(b.direction == "both") | b.confidence.isin(["high", "med"])].astype(float).tolist() + a.also)
    off = offsets(passes, car, slope)
    t, shapes = size_places(passes, places, car, slope, off)
    print(t.round(2).to_string())
    if a.report:
        t.to_csv(a.report, index=False)
    if a.out:
        g, w = window()
        rows = [dict(place_m=f"{p:.0f}", station_m=f"{p + x:.1f}", height_mm=f"{1000 * q:.1f}")
                for p, z in shapes.items() for x, q in zip(g, z * w)]
        pd.DataFrame(rows).to_csv(a.out, index=False)
        print(f"wrote {a.out}: {len(shapes)} bumps")


if __name__ == "__main__":
    main()
