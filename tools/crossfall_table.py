"""Build data/crossfall.csv (road tilt and crown by map station) from its sources, and test the channels.

    python tools/crossfall_table.py                      # rebuild data/crossfall.csv and out/crossfall/crossfall_table_report.json
    python tools/crossfall_table.py --no-write           # tests and report only

Sources, all keyed by map station (data/course_centreline.csv, the s_map frame of build_track.py):
  * data/crossfall_measured_*.csv   phone accelerometer, tools/car_run_crossfall.py (one file per day of runs)
  * data/crossfall_bends_*.csv      one mean tilt per bend from the same runs (17 Dec; docs/car-run-20261216.md)
  * out/crossfall/crossfall_by_10m.csv (optional)  the same runs' crown relative to the stretch mean, per 10 m bin
  * out/crossfall/film_roll.csv (optional)  blind film roll, tools/film_crossfall.py; only used if it passes its gate
  * the guides' adverse rows: config/track.yaml camber.overrides and the adverse_camber rows of data/road_events.csv and
    data/pace_events.csv (reference-trace stations, moved to map stations with pipeline/restation.py)

Sign convention (race direction, as build_track.py's tilt): tilt + = the LEFT side up, the road falls to the right.
crown = the fall from the centre line to each edge. Height at offset o (left +) = z_c - crown |o| + tilt o.
A race-direction pass in the left lane sees vehicle-left-up = tilt - crown + mount.

GATES (fixed before any result was looked at; docs/crossfall.md). Do not move them to suit a result.
  measured, both directions: use where |tilt| > 2 sigma, or where the road is shown flat within 1 %
                             (|tilt| + 2 sigma <= 1.0 %); otherwise held.
  measured, one direction:   use only where sigma <= 1.0 % and the departure (|tilt| > 2 sigma, one sign, every bin
                             sigma <= 1.0) lasts 40 m or more (4 bins of 10 m); otherwise held.
  reserved / not the course line (held whatever they read): Selborne Drive (Chris decides), the Quarterbridge and
                             Braddan Bridge junction windows (the car's path is not the course line).
POST-HOC holds (added after results were seen, each marked so in the row's note; a hold only keeps the road as built):
  pass end   both-way bins within 100 m of where one direction's coverage ends (first run, 15 Dec).
  stop       bins the measurement flags "stop": within 100 m of an on-course stop (review, 15 Dec: Bray Hill bottom).
  Selborne   the hold runs on to 1,840 m, where the race reading is back to its baseline (review, 15 Dec).
  isolated   a both-way departure (|tilt| > 2 sigma) needs a neighbouring 10 m bin that departs with the same sign
             (20 m or more); a single bin is held (review, 15 Dec: 1,815 m tilted 58 m of straight road; 2,495 m).
  lane       bins flagged "lane" (a car within 1 m of the map line) carry crown 2.5 %, not the measured crown; the
             measurement has already widened their sigma by the lane term (review, 15 Dec).
  film:      one constant (the mount offset) tuned on map 0-6,000 m against the measured tilt, tested once on
             6,000-12,200 m. Pass = r >= 0.6 AND RMS <= 1.5 % after 50 m smoothing. Fail = no film row anywhere.
  rule:      gain of the consumer's rule form (pipeline/road_crossfall.rule_tilt) fitted on the measured bends of one
             half, tested on the other, both ways round; it ships on only if it beats crown-only (tilt 0) by RMS on
             the held-out bends in BOTH folds, with at least 6 bends in each half.
  bends:     one mean per bend, both ways, banked into the bend by > 3 sigma (tier A), or over a guide's adverse row
             (tier G): use. Tier B, > 2 sigma: held until Chris says. The tilts are the lower bound (no credit for the
             body's own roll). Checked by a second analysis of the raw readings: 23 of 23 tier A bends bank inward.
No position or time of the car is read or written here: only station-keyed tables.
"""
from __future__ import annotations
import argparse
import csv
import glob
import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

BIN_M = 10.0
CROWN_DEFAULT = 2.5          # % ESTIMATED: the build's road.crossfall and the measurement's own assumption
# fixed gates (see the module docstring)
G_SIG = 2.0
G_FLAT_PCT = 1.0
G_ONE_SIGMA = 1.0
G_ONE_LEN_M = 40.0
FILM_TUNE = (0.0, 6000.0)
FILM_TEST = (6000.0, 12200.0)
FILM_R_MIN = 0.6
FILM_RMS_MAX = 1.5
FILM_SMOOTH_M = 50.0
FILM_MAX_SHIFT_M = 20.0
RULE_MIN_BENDS = 6
RULE_SMOOTH_M = 20.0
RULE_IGNORE_R = 400.0
RULE_CAP = 4.0
# POST-HOC (added 15 Dec after the first run showed it, so marked as such): both-way bins within 100 m of where one
# direction's coverage ends are held. At 2,700-2,790 and 59,990 m the race pass ramps to +8.6 / -6 % left-lane slope
# and a negative crown as the car leaves or joins the road. A hold only keeps the road as built.
PASS_END_BINS = 10
# windows held whatever they read (map stations). Selborne: the guide row 1,560-1,680 (reference trace) and the
# measured extent 1,560-1,805 (tools/car_run_crossfall.py place list); junctions: the car's path is not the course line.
# Selborne ran to 1,805 m until the review of 15 Dec showed the plateau's race reading falling off steadily to 1,835 m
# (6.7 % at 1,745, 3.7 at 1,805, 1.6 at 1,825, 0.8 at 1,835, 0.4 at 1,845): its tail had reached the road as a 1,815 m
# use row on a straight. Extended to 1,840 m (POST-HOC).
HOLD = [("Selborne Drive", 1560.0, 1840.0, "reserved for Chris: measured, not applied (1,805-1,840 m: the plateau's "
         "tail, post-hoc hold, review 15 Dec)"),
        ("Quarterbridge", 1908.0, 1988.0, "roundabout: the car's path is not the course line"),
        ("Braddan Bridge", 2586.0, 2666.0, "junction: the car's path is not the course line")]


# ------------------------------------------------------------------------------------------------ course

def course_line(path: Path = ROOT / "data/course_centreline.csv"):
    rows = list(csv.DictReader(Path(path).open()))
    s = np.array([float(r["station_m"]) for r in rows])
    e = np.array([float(r["easting"]) for r in rows])
    n = np.array([float(r["northing"]) for r in rows])
    keep = np.r_[True, np.diff(s) > 0.01]
    return s[keep], e[keep], n[keep]


def curvature_at(stations, line=None, smooth_m: float = RULE_SMOOTH_M):
    """Signed curvature (1/m, + = turning left) at the given map stations, from the map line on a 1 m grid smoothed
    over smooth_m (the consumer's rule smooths the build's curvature the same way)."""
    from scipy.ndimage import gaussian_filter1d
    s, e, n = line if line is not None else course_line()
    lap = float(s[-1])
    g = np.arange(0.0, lap, 1.0)
    ge, gn = np.interp(g, s, e), np.interp(g, s, n)
    hd = np.unwrap(np.arctan2(np.gradient(gn), np.gradient(ge)))
    k = np.gradient(hd)                                   # per metre
    k = gaussian_filter1d(k, smooth_m, mode="wrap")
    return np.interp(np.asarray(stations, float) % lap, g, k), lap


# ------------------------------------------------------------------------------------------------ measured

def bin_key(s: float) -> int:
    return int(np.floor(float(s) / BIN_M))


def combine_measured(tables: list[list[dict]]) -> dict[int, dict]:
    """Merge measured tables (schema map_station_m, tilt_pct, sigma_pct, passes, directions, source) per 10 m bin.
    Within a direction class (both / race / reverse) rows combine by inverse variance. A race and a reverse estimate
    of the same bin average with equal weight (that cancels the crown assumption) and count as both ways. Where a
    both-way estimate exists, one-way rows of that bin are not used (they carry the crown assumption)."""
    acc: dict[int, dict[str, list]] = {}
    for rows in tables:
        for r in rows:
            try:
                s, t, sg = float(r["map_station_m"]), float(r["tilt_pct"]), float(r["sigma_pct"])
            except (KeyError, ValueError, TypeError):
                continue
            if not (np.isfinite(t) and np.isfinite(sg) and sg > 0):
                continue
            d = (r.get("directions") or "").strip().lower()
            if d not in ("both", "race", "reverse"):
                continue
            a = acc.setdefault(bin_key(s), {"both": [], "race": [], "reverse": [], "passes": 0, "src": set(),
                                            "flags": set()})
            a[d].append((t, sg))
            a["flags"].update(f for f in (r.get("flags") or "").replace(",", ";").split(";") if f.strip())
            a["passes"] += int(float(r.get("passes") or 1))
            a["src"].add((r.get("source") or "").strip())

    def ivw(v):
        w = np.array([1 / sg ** 2 for _, sg in v])
        return float(np.sum(w * np.array([t for t, _ in v])) / w.sum()), float(1 / np.sqrt(w.sum()))

    out = {}
    for b, a in acc.items():
        ests = []
        if a["both"]:
            ests.append(ivw(a["both"]))
        if a["race"] and a["reverse"]:
            (tr, sr), (tv, sv) = ivw(a["race"]), ivw(a["reverse"])
            ests.append((0.5 * (tr + tv), 0.5 * float(np.hypot(sr, sv))))
        if ests:
            t, sg = ivw(ests)
            d = "both"
        else:
            d = "race" if a["race"] else "reverse"
            t, sg = ivw(a[d])
        out[b] = {"s": (b + 0.5) * BIN_M, "tilt": t, "sigma": sg, "dirs": d, "passes": a["passes"],
                  "src": "; ".join(sorted(x for x in a["src"] if x)), "flags": {f.strip() for f in a["flags"]}}
    return out


def in_hold(s: float, hold=HOLD):
    for name, a, b, why in hold:
        if a <= s <= b:
            return name, why
    return None


def near_pass_end(bins: dict[int, dict], k: int, lap_bins: int | None, reach: int = PASS_END_BINS) -> bool:
    """A both-way bin within `reach` bins of where one direction's coverage ends: a one-direction bin, or no bin at
    all on one side for the whole reach (the car joins or leaves the course there)."""
    def key(j):
        return j % lap_bins if lap_bins else j
    near = [bins.get(key(j)) for j in range(k - reach, k + reach + 1) if j != k]
    if any(b is not None and b["dirs"] != "both" for b in near):
        return True
    left = [bins.get(key(j)) for j in range(k - reach, k)]
    right = [bins.get(key(j)) for j in range(k + 1, k + reach + 1)]
    return all(b is None for b in left) or all(b is None for b in right)


def gate_measured(bins: dict[int, dict], hold=HOLD, lap_bins: int | None = None) -> dict[int, tuple[str, str]]:
    """status (use|held) and the reason, per bin, by the fixed gates (and the post-hoc pass-end hold)."""
    res = {}
    keys = sorted(bins)
    # one-direction departures: runs of adjacent bins, |t| > 2 sigma, one sign, sigma <= G_ONE_SIGMA
    dep = {}
    run: list[int] = []

    def close(run_):
        if run_ and len(run_) * BIN_M >= G_ONE_LEN_M:
            for k in run_:
                dep[k] = len(run_) * BIN_M
    prev_k, prev_sign = None, 0
    for k in keys:
        b = bins[k]
        ok = b["dirs"] != "both" and b["sigma"] <= G_ONE_SIGMA and abs(b["tilt"]) > G_SIG * b["sigma"]
        sign = int(np.sign(b["tilt"])) if ok else 0
        if ok and prev_k is not None and k == prev_k + 1 and sign == prev_sign:
            run.append(k)
        else:
            close(run)
            run = [k] if ok else []
        prev_k, prev_sign = k, sign
    close(run)
    for k in keys:
        b = bins[k]
        h = in_hold(b["s"], hold)
        if h:
            res[k] = ("held", f"{h[0]}: {h[1]}")
        elif "stop" in b.get("flags", ()):
            res[k] = ("held", "stop: within 100 m of an on-course stop, the car pulling away from rest "
                              "(post-hoc hold, review 15 Dec)")
        elif b["dirs"] == "both" and near_pass_end(bins, k, lap_bins):
            res[k] = ("held", "pass end: within 100 m of where one direction's coverage ends (post-hoc hold, 15 Dec)")
        elif b["dirs"] == "both":
            if abs(b["tilt"]) > G_SIG * b["sigma"]:
                res[k] = ("use", "both ways, |tilt| > 2 sigma")
            elif abs(b["tilt"]) + G_SIG * b["sigma"] <= G_FLAT_PCT:
                res[k] = ("use", "both ways, flat within 1 % at 2 sigma")
            else:
                res[k] = ("held", "both ways, within 2 sigma of 0 and not shown flat within 1 %")
        else:
            if k in dep:
                res[k] = ("use", f"one way, sigma <= 1.0, departure {dep[k]:.0f} m")
            elif b["sigma"] > G_ONE_SIGMA:
                res[k] = ("held", "one way, sigma > 1.0 %")
            else:
                res[k] = ("held", "one way, no departure > 2 sigma lasting 40 m")
    # POST-HOC (review, 15 Dec): a both-way departure must not stand alone
    dep2 = {k for k, (st_, why_) in res.items() if st_ == "use" and why_.startswith("both ways, |tilt|")}
    for k in sorted(dep2):
        sg_ = np.sign(bins[k]["tilt"])
        if not any(j in dep2 and np.sign(bins[j]["tilt"]) == sg_ for j in (k - 1, k + 1)):
            res[k] = ("held", "isolated: a single 10 m bin past 2 sigma, no neighbour with the same sign "
                              "(post-hoc hold, review 15 Dec)")
    return res


def crown_rel(path: Path | None, skip=frozenset()) -> dict[int, float]:
    """Crown relative to the stretch mean (assumed 2.5 %) per both-way bin, from car_run_crossfall's by-10 m file,
    smoothed over 50 m (5 bins, at least 3 present). Absolute crown is ESTIMATED: the stretch mean is assumed.
    skip: lane-flagged bins (a car near the map line), whose crown reading is not a crown; left out of the smoothing."""
    if not path or not Path(path).exists():
        return {}
    raw = {}
    for r in csv.DictReader(Path(path).open()):
        if (r.get("directions") or "") != "both":
            continue
        try:
            v = float(r["crown_rel_pct"])
        except (KeyError, ValueError):
            continue
        if np.isfinite(v) and bin_key(float(r["map_station_m"])) not in skip:
            raw[bin_key(float(r["map_station_m"]))] = v
    out = {}
    for k in raw:
        v = [raw[j] for j in range(k - 2, k + 3) if j in raw]
        if len(v) >= 3:
            out[k] = float(np.mean(v))
    return out


# ------------------------------------------------------------------------------------------------ series tools

def grid_series(points: dict[float, float], lo: float, hi: float, step: float = BIN_M):
    """Values on a regular grid lo..hi (NaN where nothing within half a step)."""
    g = np.arange(lo, hi + 1e-6, step)
    v = np.full(len(g), np.nan)
    if points:
        s = np.array(sorted(points))
        y = np.array([points[x] for x in s])
        i = np.searchsorted(s, g).clip(1, len(s) - 1)
        j = np.where(np.abs(s[i - 1] - g) <= np.abs(s[i] - g), i - 1, i)
        near = np.abs(s[j] - g) <= step / 2 + 1e-6
        v[near] = y[j[near]]
    return g, v


def interp_series(points: dict[float, float], at, max_gap: float = BIN_M + 1e-6):
    """Linear interpolation between neighbours no more than max_gap apart, NaN otherwise."""
    at = np.asarray(at, float)
    if not points:
        return np.full(len(at), np.nan)
    s = np.array(sorted(points))
    y = np.array([points[x] for x in s])
    out = np.full(len(at), np.nan)
    i = np.searchsorted(s, at)
    for n_, (a, ii) in enumerate(zip(at, i)):
        if ii < len(s) and abs(s[ii] - a) < 1e-6:
            out[n_] = y[ii]
        elif 0 < ii < len(s) and s[ii] - s[ii - 1] <= max_gap:
            f = (a - s[ii - 1]) / (s[ii] - s[ii - 1])
            out[n_] = y[ii - 1] + f * (y[ii] - y[ii - 1])
    return out


def smooth_nan(v, width_bins: int, min_valid: int | None = None):
    """Running mean over width_bins ignoring NaN; NaN where fewer than min_valid (default: over half) present."""
    v = np.asarray(v, float)
    n = len(v)
    min_valid = min_valid or (width_bins // 2 + 1)
    ok = np.isfinite(v)
    c = np.r_[0, np.cumsum(np.where(ok, v, 0.0))]
    m = np.r_[0, np.cumsum(ok)]
    h = width_bins // 2
    lo = np.clip(np.arange(n) - h, 0, n)
    hi = np.clip(np.arange(n) + h + 1, 0, n)
    cnt = m[hi] - m[lo]
    out = np.where(cnt >= min_valid, (c[hi] - c[lo]) / np.maximum(cnt, 1), np.nan)
    return np.where(ok | (cnt >= min_valid), out, np.nan)


def score(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 10:
        return {"n": int(ok.sum()), "r": float("nan"), "rms": float("nan")}
    return {"n": int(ok.sum()), "r": float(np.corrcoef(a[ok], b[ok])[0, 1]),
            "rms": float(np.sqrt(np.mean((a[ok] - b[ok]) ** 2)))}


# ------------------------------------------------------------------------------------------------ film test

def deg_to_pct(d):
    return 100.0 * np.tan(np.radians(np.asarray(d, float)))


def load_film(path: Path) -> dict[float, tuple[float, float, str]]:
    """station -> (road_left_up %, sigma %, quality); good and fair windows only."""
    out = {}
    if not path or not Path(path).exists():
        return out
    for r in csv.DictReader(Path(path).open()):
        if r.get("quality") not in ("good", "fair"):
            continue
        try:
            v, sg = float(r["road_left_up_deg"]), float(r["road_sigma_deg"])
        except (KeyError, ValueError):
            continue
        if np.isfinite(v):
            out[float(r["map_station_m"])] = (float(deg_to_pct(v)), float(deg_to_pct(sg)), r["quality"])
    return out


def film_test(film: dict, meas_tilt: dict[float, float], anchors: list[float], crown: float = CROWN_DEFAULT,
              tune=FILM_TUNE, test=FILM_TEST, smooth_m=FILM_SMOOTH_M, max_shift=FILM_MAX_SHIFT_M,
              chance_offsets=None) -> dict:
    """The film's fixed gate. The film car drives the left lane in the race direction: film = tilt - crown + mount.
    meas_tilt: measured tilt % by station (every measured bin, not only gated ones). One constant (mount) is tuned
    on `tune`; the score is taken once on `test` after smoothing both series over smooth_m."""
    if not film or not meas_tilt:
        return {"pass": False, "reason": "no film or no measured series"}
    fs = np.array(sorted(film))
    fv = np.array([film[s][0] for s in fs])
    m_at = interp_series(meas_tilt, fs)                    # measured tilt at the film's window stations
    pred0 = m_at - crown                                   # left-lane slope before the mount
    tu = (fs >= tune[0]) & (fs < tune[1]) & np.isfinite(pred0)
    if tu.sum() < 10:
        return {"pass": False, "reason": f"only {int(tu.sum())} film windows meet the measured series on the tune half"}
    mount = float(np.median(fv[tu] - pred0[tu]))

    def series(lo, hi, shift_fn=None):
        g, f = grid_series({s: film[s][0] for s in fs if lo - 50 <= s <= hi + 50}, lo, hi)
        at = g if shift_fn is None else shift_fn(g)
        p = interp_series(meas_tilt, at) - crown + mount
        w = max(1, int(round(smooth_m / BIN_M)))
        f_s, p_s = smooth_nan(f, w), smooth_nan(p, w)
        sel = (g >= lo) & (g < hi)
        return g[sel], f_s[sel], p_s[sel]

    g, f_s, p_s = series(*test)
    raw = score(f_s, p_s)
    _, f_t, p_t = series(*tune)
    tune_sc = score(f_t, p_t)
    # one shift per anchor gap (|shift| <= max_shift, 5 m steps), chosen to fit best: an upper bound on the score
    edges = sorted(set([test[0]] + [a for a in anchors if test[0] < a < test[1]] + [test[1]]))
    shifts = np.arange(-max_shift, max_shift + 1e-6, 5.0)
    f_best, p_best, chosen = np.full(len(g), np.nan), np.full(len(g), np.nan), []
    cand = {}
    for d in shifts:
        cand[d] = series(test[0], test[1], lambda x, d=d: x + d)[2]
    for a, b in zip(edges[:-1], edges[1:]):
        sel = (g >= a) & (g < b)
        best_d, best_e = 0.0, np.inf
        for d in shifts:
            ok = sel & np.isfinite(f_s) & np.isfinite(cand[d])
            if ok.sum() < 3:
                continue
            e = float(np.mean((f_s[ok] - cand[d][ok]) ** 2))
            if e < best_e:
                best_d, best_e = float(d), e
        f_best[sel], p_best[sel] = f_s[sel], cand[best_d][sel]
        chosen.append(best_d)
    shifted = score(f_best, p_best)
    # chance: the same film against the measured series displaced far along the road
    chance_offsets = chance_offsets if chance_offsets is not None else \
        [d for d in np.arange(-6000, 6001, 250.0) if abs(d) >= 500]
    ch = []
    for d in chance_offsets:
        sc = score(f_s, series(test[0], test[1], lambda x, d=d: x + d)[2])
        if np.isfinite(sc["r"]) and sc["n"] >= 20:
            ch.append((sc["r"], sc["rms"]))
    chance = {}
    if ch:
        r_, e_ = np.array(ch).T
        chance = {"n_offsets": len(ch), "r_median": float(np.median(r_)), "r_p95": float(np.percentile(r_, 95)),
                  "rms_median": float(np.median(e_)), "rms_p05": float(np.percentile(e_, 5))}
    ok = bool(np.isfinite(raw["r"]) and raw["r"] >= FILM_R_MIN and raw["rms"] <= FILM_RMS_MAX)
    return {"pass": ok, "mount_pct": mount, "tune": tune_sc, "test": raw, "test_shifted": shifted,
            "shift_gate_pass": bool(np.isfinite(shifted["r"]) and shifted["r"] >= FILM_R_MIN
                                    and shifted["rms"] <= FILM_RMS_MAX),
            "shifts_m": chosen, "anchor_gaps": len(edges) - 1, "chance": chance,
            "windows_tune": int(tu.sum()), "windows_test": int(((fs >= test[0]) & (fs < test[1])).sum()),
            "reason": "passed" if ok else "failed the fixed gate (r >= 0.6 and RMS <= 1.5 % on the test half)"}


# ------------------------------------------------------------------------------------------------ rule test

def rule_form(k, gain_pct_m: float, cap=RULE_CAP, ignore_r=RULE_IGNORE_R):
    """pipeline/road_crossfall.rule_tilt's form in %: -sign(k) min(cap, gain |k|) smoothstep(|k| ignore_r - 1)."""
    k = np.asarray(k, float)
    t = np.clip(np.abs(k) * ignore_r - 1.0, 0, 1)
    return -np.sign(k) * np.minimum(cap, gain_pct_m * np.abs(k)) * t * t * (3 - 2 * t)


def find_bends(s, k, ignore_r=RULE_IGNORE_R, min_bins: int = 2):
    """Contiguous runs of measured bins (adjacent 10 m bins) where the rule would act (radius under ignore_r)."""
    on = np.abs(k) > 1.0 / ignore_r
    bends, cur = [], []
    for i in range(len(s)):
        if on[i] and cur and abs(s[i] - s[cur[-1]] - BIN_M) < 1e-6 and np.sign(k[i]) == np.sign(k[cur[-1]]):
            cur.append(i)
        else:
            if len(cur) >= min_bins:
                bends.append(cur)
            cur = [i] if on[i] else []
    if len(cur) >= min_bins:
        bends.append(cur)
    return bends


def fit_gain(k, t):
    """Least-squares gain of rule_form on a grid (negative gain = adverse), pct x m."""
    gains = np.arange(-1500.0, 1500.1, 10.0)
    sse = [np.sum((t - rule_form(k, g)) ** 2) for g in gains]
    return float(gains[int(np.argmin(sse))])


def rule_test(s, t, k, lap: float) -> dict:
    """Two-fold test of the bend rule on measured bins: s (map station), t (tilt %), k (1/m, + left)."""
    s = np.asarray(s, float)
    # stations past the lap's end run on from the start line (59,990-60,800 is just before 0 m): unwrap for halves
    u = np.where(s > lap / 2, s - lap, s)
    o = np.argsort(u)
    u, t, k = u[o], np.asarray(t, float)[o], np.asarray(k, float)[o]
    bends = find_bends(u, k)
    out = {"bends": len(bends), "ships": False}
    if len(bends) < 2 * RULE_MIN_BENDS:
        out["reason"] = f"too few measured bends to tell ({len(bends)}; {RULE_MIN_BENDS} per half needed)"
        return out
    mid = np.median([u[b].mean() for b in bends])
    halves = [[b for b in bends if u[b].mean() < mid], [b for b in bends if u[b].mean() >= mid]]
    folds = []
    for a, b in ((0, 1), (1, 0)):
        tr = np.concatenate(halves[a])
        te = np.concatenate(halves[b])
        g = fit_gain(k[tr], t[tr])
        rms_rule = float(np.sqrt(np.mean((t[te] - rule_form(k[te], g)) ** 2)))
        rms_zero = float(np.sqrt(np.mean(t[te] ** 2)))
        folds.append({"train_bends": len(halves[a]), "test_bends": len(halves[b]), "gain_pct_m": g,
                      "rms_rule": rms_rule, "rms_crown_only": rms_zero, "beats": rms_rule < rms_zero})
    allb = np.concatenate(bends)
    out.update({"folds": folds, "gain_all_pct_m": fit_gain(k[allb], t[allb]),
                "mean_tilt_into_bend_pct": float(np.mean(-np.sign(k[allb]) * t[allb])),
                "bins_in_bends": int(len(allb))})
    out["ships"] = all(f["beats"] for f in folds) and min(len(h) for h in halves) >= RULE_MIN_BENDS
    out["reason"] = "beats crown-only on held-out bends in both folds" if out["ships"] else \
        "does not beat crown-only on the held-out bends in both folds"
    return out


# ------------------------------------------------------------------------------------------------ guide rows

def guide_rows(root: Path = ROOT):
    """The guides' adverse rows as built (reference trace -> map stations): name, from, to, tilt %, source."""
    import yaml
    from restation import reference
    cfg = yaml.safe_load((root / "config/course.yaml").open())
    track = yaml.safe_load((root / "config/track.yaml").open())
    to_new = reference(cfg, root, root)
    cam = track.get("camber", {}) or {}
    rows = [(c.get("corner", ""), float(c["from_m"]), float(c["to_m"]), float(c.get("tilt_pct", cam.get("tilt_pct", 3.0))),
             "config/track.yaml camber.overrides") for c in cam.get("overrides", [])]
    for p in ("data/road_events.csv", "data/pace_events.csv"):
        for r in csv.DictReader((root / p).open()):
            if r["event"] == "adverse_camber":
                rows.append((r["corner"], float(r["station_from_m"]), float(r["station_to_m"]),
                             float(cam.get("tilt_pct", 3.0)), p + " (adverse_camber)"))
    out = []
    for name, a, b, tp, src in rows:
        if to_new is not None:
            a, b = float(to_new(a)[0]), float(to_new(b)[0])
        if np.isfinite(a) and np.isfinite(b):
            out.append({"name": name, "from": a, "to": b, "tilt_pct": tp, "src": src})
    return out


# ------------------------------------------------------------------------------------------------ main

def build(args) -> dict:
    tables, names = [], []
    for p in sorted(glob.glob(str(ROOT / args.measured))):
        tables.append(list(csv.DictReader(open(p, encoding="utf-8"))))
        names.append(Path(p).name)
    bins = combine_measured(tables)
    line = course_line()
    status = gate_measured(bins, lap_bins=int(np.ceil(float(line[0][-1]) / BIN_M)))
    crel = crown_rel(ROOT / args.crown if args.crown else None,
                     skip={k for k, b in bins.items() if "lane" in b.get("flags", ())})
    keys = sorted(bins)
    s_b = np.array([bins[k]["s"] for k in keys])
    k_b, lap = curvature_at(s_b, line)
    rep = {"measured_files": names, "bins": len(bins), "gates": {
        "both": "use where |tilt| > 2 sigma or |tilt| + 2 sigma <= 1.0 %", "one": "use where sigma <= 1.0 % and "
        "|tilt| > 2 sigma, one sign, for 40 m or more", "hold": [h[0] for h in HOLD]}}

    # film
    film = load_film(ROOT / args.film) if args.film else {}
    anchors = []
    if (ROOT / "data/film_anchors.csv").exists():
        anchors = sorted(float(r["station_m"]) for r in csv.DictReader((ROOT / "data/film_anchors.csv").open())
                         if r["film"] == args.film_id)
    meas_tilt = {bins[k]["s"]: bins[k]["tilt"] for k in keys}
    ft = film_test(film, meas_tilt, anchors) if film else {"pass": False, "reason": "no film table"}
    rep["film"] = ft

    # rule (all measured bins outside the hold windows: their sigma is <= 1.5 % by the measurement's own gate)
    sel = np.array([in_hold(bins[k]["s"]) is None for k in keys])
    rt = rule_test(s_b[sel], np.array([bins[k]["tilt"] for k in keys])[sel], k_b[sel], lap)
    rep["rule"] = rt

    rows = []
    n_use = {"measured_both": 0, "measured_one": 0}
    n_held = {"measured_both": 0, "measured_one": 0}
    for i, kk in enumerate(keys):
        b = bins[kk]
        st, why = status[kk]
        src = "measured_both" if b["dirs"] == "both" else "measured_one"
        if "lane" in b.get("flags", ()):
            crown = CROWN_DEFAULT
            cnote = ("crown ASSUMED 2.5 %: a car within 1 m of the map line, so the two lanes do not measure the crown "
                     "(lane term in sigma; post-hoc, review 15 Dec)")
        elif b["dirs"] == "both" and kk in crel:
            crown = round(float(np.clip(crel[kk], 0.0, 5.0)), 2)
            cnote = "crown from the two lanes, stretch mean assumed 2.5 % (ESTIMATED absolute)"
        else:
            crown = CROWN_DEFAULT
            cnote = "crown ASSUMED 2.5 % (the measurement's own assumption: it keeps the driven lane's measured slope)"
        if st == "use":
            n_use[src] += 1
        else:
            n_held[src] += 1
        conf = "high" if abs(b["tilt"]) > 3 * b["sigma"] else ("med" if abs(b["tilt"]) > 2 * b["sigma"] else "low")
        rows.append({"map_station_m": f"{b['s']:.1f}", "tilt_pct": f"{b['tilt']:.2f}", "crown_pct": f"{crown:.2f}",
                     "source": src, "confidence": conf, "seen_or_estimated": "MEASURED",
                     "status": st, "note": f"sigma {b['sigma']:.2f} %, {b['dirs']}, {b['passes']} passes; {why}; "
                     f"{cnote}; resolution: features under 80 m attenuated (40 m ~55 %)"})
    bends = [b for p in sorted(glob.glob(str(ROOT / args.bends))) for b in csv.DictReader(open(p, encoding="utf-8"))]
    rows += bend_rows(bends)
    rep["bends"] = {"use": sum(b["status"] == "use" for b in bends), "held": sum(b["status"] != "use" for b in bends)}
    # film rows: only if the gate passed
    film_rows = 0
    if ft.get("pass"):
        for s in sorted(film):
            v, sg, q = film[s]
            tilt = v - ft["mount_pct"] + CROWN_DEFAULT
            if in_hold(s) or bin_key(s) in bins:
                continue
            if sg <= G_ONE_SIGMA and abs(tilt) > G_SIG * sg:
                rows.append({"map_station_m": f"{s:.1f}", "tilt_pct": f"{tilt:.2f}", "crown_pct": f"{CROWN_DEFAULT:.2f}",
                             "source": "film", "confidence": "low", "seen_or_estimated": "MEASURED",
                             "status": "use", "note": f"film roll ({q}), sigma {sg:.2f} %, mount tuned on 0-6,000 m"})
                film_rows += 1
    # guide rows: recorded, held in the table (they act through the legacy camber block in build_track.py)
    guides = guide_rows()
    for g in guides:
        mid = 0.5 * (g["from"] + g["to"])
        kg, _ = curvature_at([mid], line)
        sign = float(np.tanh(kg[0] * 300.0))
        meas = [bins[k] for k in keys if g["from"] - 40 <= bins[k]["s"] <= g["to"] + 40]
        if meas:
            mt = float(np.mean([m["tilt"] for m in meas]))
            ms = float(np.median([m["sigma"] for m in meas]))      # not reduced for averaging: errors correlate
            gt = g["tilt_pct"] * sign
            d_ = abs(mt - gt) / ms
            dirs = "/".join(sorted({m["dirs"] for m in meas}))
            msg = (f"measured here: mean tilt {mt:+.2f} +/- {ms:.2f} % over {len(meas)} bins ({dirs}), "
                   f"{d_:.1f} sigma from the guide's {gt:+.2f} %: "
                   + ("CONTRADICTS the guide (> 2 sigma); both recorded, the guide still acts until a gated row replaces it"
                      if d_ > 2 else "consistent with the guide within 2 sigma"))
            if "both" not in dirs:
                msg += ("; ONE WAY ONLY, so the verdict is conditional on the run's mount constant c (review 15 Dec: "
                        "one-way bends suggest c may be off by about -1.2 %, which would move this mean by about "
                        "1.2 % and can flip the verdict)")
        else:
            msg = "no measurement here"
        for s in (g["from"], g["to"]):
            rows.append({"map_station_m": f"{s:.1f}", "tilt_pct": f"{g['tilt_pct'] * sign:.2f}", "crown_pct": "",
                         "source": "guide", "confidence": "low", "seen_or_estimated": "ESTIMATED",
                         "status": "held", "note": f"{g['name']}: guide adverse row {g['from']:.0f}-{g['to']:.0f} m "
                         f"({g['src']}); acts through the legacy camber block, as 0.35.1 (tilt x tanh(curvature x 300 m) "
                         f"per station, peak shown); {msg}"})
    rows.sort(key=lambda r: (float(r["map_station_m"]), r["source"]))

    # coverage by metres (10 m per measured bin; guides by their range, less what a measured use row covers)
    use_bins = {kk for kk in keys if status[kk][0] == "use"}
    lap_m = lap
    cover = {"measured_both_use_m": n_use["measured_both"] * BIN_M, "measured_one_use_m": n_use["measured_one"] * BIN_M,
             "measured_both_held_m": n_held["measured_both"] * BIN_M, "measured_one_held_m": n_held["measured_one"] * BIN_M,
             "film_m": film_rows * BIN_M, "rule_m": 0.0}
    gm = np.zeros(int(np.ceil(lap_m)), bool)
    for g in guides:
        gm[int(max(0, g["from"])):int(min(lap_m, g["to"]))] = True
    tb = np.zeros_like(gm)
    for kk in use_bins:
        tb[int(kk * BIN_M):int((kk + 1) * BIN_M)] = True
    cover["guide_m"] = float((gm & ~tb).sum())
    cover["guide_overridden_by_measured_m"] = float((gm & tb).sum())
    if rt.get("ships"):
        cover["rule_m"] = float("nan")       # the build reports the rule's metres (road_crossfall stats rule_m)
    cover["bare_crown_m"] = float(lap_m - cover["measured_both_use_m"] - cover["measured_one_use_m"] - cover["film_m"]
                                  - cover["guide_m"])
    cover["lap_m"] = float(lap_m)
    rep["coverage"] = cover
    rep["rows"] = {"total": len(rows), "use": sum(r["status"] == "use" for r in rows),
                   "held": sum(r["status"] == "held" for r in rows)}
    rep["use_places"] = places_of([bins[k] for k in keys if status[k][0] == "use"])
    rep["recommended_switches"] = {"crossfall_table": True, "crossfall_measured": True,
                                   "crossfall_film": bool(ft.get("pass")), "crossfall_guide_rows": True,
                                   "crossfall_rule": bool(rt.get("ships"))}
    if not args.no_write:
        with open(ROOT / args.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["map_station_m", "tilt_pct", "crown_pct", "source", "confidence",
                                              "seen_or_estimated", "status", "note"])
            w.writeheader()
            w.writerows(rows)
    return rep


def bend_rows(bends: list[dict], rate: float = 0.15) -> list[dict]:
    """Table rows every 10 m for per-bend mean tilts (data/crossfall_bends_*.csv): constant over the bend, with ramps of
    `rate` %/m cut from its own ends, so nothing outside the bend is touched and a short bend never reaches its mean."""
    out = []
    for b in bends:
        a, z, t = float(b["from_m"]), float(b["to_m"]), float(b["tilt_pct"])
        for s in np.r_[np.arange(a, z, BIN_M), z]:
            v = float(np.sign(t) * min(abs(t), rate * (s - a), rate * (z - s)))
            out.append({"map_station_m": f"{s:.1f}", "tilt_pct": f"{v:.2f}", "crown_pct": "", "source": "measured_bend",
                        "confidence": "high" if b["tier"] == "A" else "med", "seen_or_estimated": "MEASURED",
                        "status": b["status"], "note": f"{b['name']} {a:.0f}-{z:.0f} m, tier {b['tier']}: mean tilt {t:+.2f} "
                        f"% (sigma {float(b['sigma_pct']):.2f}), lower bound; ramps {rate} %/m"})
    return out


def places_of(use: list[dict]):
    """Runs of use bins (adjacent within 40 m), for the report: from, to, mean tilt, directions."""
    out, cur = [], []
    for b in sorted(use, key=lambda b: b["s"]):
        if cur and b["s"] - cur[-1]["s"] > 40.0:
            out.append(cur)
            cur = []
        cur.append(b)
    if cur:
        out.append(cur)
    return [{"from_m": c[0]["s"] - 5, "to_m": c[-1]["s"] + 5, "bins": len(c),
             "mean_tilt_pct": round(float(np.mean([b["tilt"] for b in c])), 2),
             "dirs": "/".join(sorted({b["dirs"] for b in c}))} for c in out]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--measured", default="data/crossfall_measured_*.csv")
    ap.add_argument("--bends", default="data/crossfall_bends_*.csv")
    ap.add_argument("--crown", default="out/crossfall/crossfall_by_10m.csv")
    ap.add_argument("--film", default="out/crossfall/film_roll.csv")
    ap.add_argument("--film-id", default="video_car2022")
    ap.add_argument("--out", default="data/crossfall.csv")
    ap.add_argument("--report", default="out/crossfall/crossfall_table_report.json")
    ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args(argv)
    rep = build(args)
    (ROOT / args.report).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / args.report).write_text(json.dumps(rep, indent=1, default=float))
    print(json.dumps(rep, indent=1, default=float))
    return rep


if __name__ == "__main__":
    main()
