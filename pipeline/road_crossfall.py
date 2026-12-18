"""Crossfall and banking per station: the road's tilt and crown from data/crossfall.csv and an optional rule.

Conventions (race direction, the same as build_track.py's `tilt`):
    tilt   + = the LEFT side up, the road falls to the right. A right-hander banked into the bend has tilt > 0,
             a banked left-hander tilt < 0; the guides' adverse rows have the opposite sign to their bend.
    crown  the fall from the centre line to each edge (road.crossfall, 2.5 % by default).
    height at offset o (left +) = z_centre - crown * |o| + tilt * o, so the centre line never moves.

Table data/crossfall.csv, keyed by map station (data/course_centreline.csv, the s_map frame of build_track.py):
    map_station_m, tilt_pct, crown_pct (may be blank), source (measured_both|measured_one|measured_bend|film|guide), confidence,
    seen_or_estimated, status (use|held), note
Only status=use rows whose source is switched on act. Rows closer than camber.table.max_gap_m form a run; the tilt
is interpolated inside a run, held at its end value and eased in and out beyond its ends, and never carried across a
gap. Where a run acts it replaces the guides' adverse tilt; where none acts the road is exactly as before.

Crown under banking follows the standard transition (the outer half rotates up until the section is one plane, then
the plane tilts): crown = max(0, crown_default - |tilt|), unless rows give crown_pct, whose difference from that rule
is interpolated between rows. Legacy guide rows (config/track.yaml camber, the adverse_camber events) keep the
default crown, as before.

All functions here are pure (arrays in, arrays out), so tests can drive them with synthetic bends.
"""
from __future__ import annotations
import csv
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d

SOURCES = {"measured_both": "measured", "measured_one": "measured", "film": "film", "guide": "guide",
           "measured_bend": "bends"}


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def load_table(path: Path, enabled: dict, exclude=None) -> tuple[list[dict], dict]:
    """Rows that act: status=use, a known source whose switch (enabled[measured|bends|film|guide]) is on, finite numbers.
    exclude: [(from_m, to_m)] map stations where the table's rows belong to another road (road.reroutes measured_road:
    false, T-037: the car measured the A18 where the course now takes the lane); rows there are left out.
    Returns (rows sorted by station, counts of what was read and dropped)."""
    count = {"read": 0, "used": 0, "held": 0, "source_off": 0, "bad": 0, "other_road": 0}
    if not Path(path).exists():
        return [], count
    rows = []
    for r in csv.DictReader(Path(path).open(encoding="utf-8")):
        count["read"] += 1
        if (r.get("status") or "").strip().lower() != "use":
            count["held"] += 1
            continue
        kind = SOURCES.get((r.get("source") or "").strip().lower())
        if kind is None:
            count["bad"] += 1
            continue
        if not enabled.get(kind, False):
            count["source_off"] += 1
            continue
        try:
            s_, t_ = float(r["map_station_m"]), float(r["tilt_pct"])
        except (TypeError, ValueError, KeyError):
            count["bad"] += 1
            continue
        c_txt = (r.get("crown_pct") or "").strip()
        c_ = float(c_txt) if c_txt else np.nan
        if not (np.isfinite(s_) and np.isfinite(t_)):
            count["bad"] += 1
            continue
        if any(a_ <= s_ <= b_ for a_, b_ in exclude or []):
            count["other_road"] += 1
            continue
        rows.append({"s": s_, "tilt": t_ / 100.0, "crown": c_ / 100.0 if np.isfinite(c_) else np.nan})
        count["used"] += 1
    rows.sort(key=lambda r: r["s"])
    return rows, count


def runs_of(rows: list[dict], max_gap_m: float, lap: float | None) -> list[list[dict]]:
    """Group rows into runs: neighbours no more than max_gap_m apart. On a closed lap the last run joins the first
    across the start line when they are that close round the lap; its stations then continue past `lap`."""
    if not rows:
        return []
    runs = [[rows[0]]]
    for r in rows[1:]:
        if r["s"] - runs[-1][-1]["s"] <= max_gap_m:
            runs[-1].append(r)
        else:
            runs.append([r])
    if lap and len(runs) > 1 and (runs[0][0]["s"] + lap) - runs[-1][-1]["s"] <= max_gap_m:
        runs[-1] = runs[-1] + [{**r, "s": r["s"] + lap} for r in runs.pop(0)]
    return runs


def table_tilt(s_map, rows, c0, cfg: dict, lap: float | None):
    """Per station: (tilt, crown, weight, n_runs) from the table. tilt and crown are fractions; weight 0..1 says how
    much of the table acts (0 = none: the road keeps what it had). c0: the default crown (fraction)."""
    s_map = np.asarray(s_map, float)
    n = len(s_map)
    runs = runs_of(rows, float(cfg.get("max_gap_m", 40.0)), lap)
    if not runs:
        return np.zeros(n), np.full(n, c0), np.zeros(n), 0
    ease = float(cfg.get("ease_m", 30.0))
    rate = float(cfg.get("max_rate_pct_per_m", 0.15)) / 100.0
    wsum, tsum, csum = np.zeros(n), np.zeros(n), np.zeros(n)
    for run in runs:
        rs = np.array([r["s"] for r in run])
        rt = np.array([r["tilt"] for r in run])
        derived = np.maximum(0.0, c0 - np.abs(rt))
        corr = np.array([r["crown"] for r in run]) - derived          # explicit crown minus the rule, NaN where blank
        corr = np.where(np.isfinite(corr), corr, 0.0)
        # ease long enough that the eased tilt changes no faster than the rate limit (smoothstep's steepest is 1.5)
        e_in = max(ease, 1.5 * abs(rt[0]) / rate if rate > 0 else ease)
        e_out = max(ease, 1.5 * abs(rt[-1]) / rate if rate > 0 else ease)
        lo, hi = rs[0] - e_in, rs[-1] + e_out
        # each station once, in the run's own frame: s, s + lap or s - lap, whichever lies in the run's reach
        u = s_map.copy()
        if lap:
            for k_ in (-1.0, 1.0):
                alt = s_map + k_ * lap
                u = np.where(((u < lo) | (u > hi)) & (alt >= lo) & (alt <= hi), alt, u)
        on = (u >= lo) & (u <= hi)
        if not on.any():
            continue
        uu = u[on]
        t_ = np.interp(uu, rs, rt)                                    # held at the end values beyond the ends
        c_ = np.clip(np.maximum(0.0, c0 - np.abs(t_)) + np.interp(uu, rs, corr), 0.0, None)
        w_ = np.ones(len(uu))
        w_ = np.where(uu < rs[0], smoothstep((uu - lo) / e_in), w_)
        w_ = np.where(uu > rs[-1], smoothstep((hi - uu) / e_out), w_)
        wsum[on] += w_
        tsum[on] += w_ * t_
        csum[on] += w_ * c_
    weight = np.minimum(wsum, 1.0)        # where two runs' eases overlap, their weighted mean; the weight never passes 1
    tilt = np.where(wsum > 0, tsum / np.where(wsum > 0, wsum, 1.0), 0.0)
    crown = np.where(wsum > 0, csum / np.where(wsum > 0, wsum, 1.0), c0)
    return tilt, crown, weight, len(runs)


def rule_tilt(curv_signed, step: float, c0: float, cfg: dict, closed: bool):
    """Banking by rule for bends with no row: tilt = -sign(k) * min(cap, gain * |k|) on the curvature k smoothed over
    smooth_m, faded in from nothing at radius ignore_radius_over_m to full strength at half that radius, so gentle
    bends and straights get none. curv_signed: + = turning left (build_track.py ks). Returns (tilt, crown), the crown
    reduced by the transition rule. gain_pct_m: tilt % times radius m (300 = 3 % at a 100 m radius)."""
    k = gaussian_filter1d(np.asarray(curv_signed, float), max(float(cfg.get("smooth_m", 20.0)) / step, 1e-6),
                          mode="wrap" if closed else "nearest")
    gain = float(cfg.get("gain_pct_m", 0.0)) / 100.0
    cap = float(cfg.get("cap_pct", 0.0)) / 100.0
    k_off = 1.0 / max(float(cfg.get("ignore_radius_over_m", 1e9)), 1e-6)
    mag = np.minimum(gain * np.abs(k), cap) * smoothstep(np.abs(k) / k_off - 1.0)
    tilt = -np.sign(k) * mag                                          # banked into the bend
    return tilt, np.maximum(0.0, c0 - np.abs(tilt))


def lipschitz_down(x, r, periodic: bool):
    """The largest function below x >= 0 that changes by no more than r per row: peaks are cut, the support never
    grows (a zero stays zero). Periodic: the array is one lap, row n-1 followed by row 0."""
    x = np.asarray(x, float)
    if r <= 0 or not len(x):
        return x.copy()
    n = len(x)
    y = np.r_[x, x, x] if periodic else x
    i = np.arange(len(y)) * r
    y = np.minimum(y, np.minimum.accumulate(y - i) + i)               # forward: y[i] <= y[j] + r (i - j)
    y = np.minimum(y, (np.minimum.accumulate((y + i)[::-1]) - i[::-1])[::-1])   # backward
    return y[n:2 * n] if periodic else y


def limit_rate(d, r, periodic: bool):
    """Rate limit on a signed signal by its positive and negative parts, so a sign change stays continuous: a row
    next to one of the other sign is held within r / 2 of zero, so the step across the crossing is at most r."""
    d = np.asarray(d, float)
    p, m = np.maximum(d, 0.0), np.maximum(-d, 0.0)
    if periodic:
        prev, nxt = np.roll(d, 1), np.roll(d, -1)
    else:
        prev, nxt = np.r_[0.0, d[:-1]], np.r_[d[1:], 0.0]
    p = np.where((d > 0) & ((prev < 0) | (nxt < 0)), np.minimum(p, r / 2), p)
    m = np.where((d < 0) & ((prev > 0) | (nxt > 0)), np.minimum(m, r / 2), m)
    return lipschitz_down(p, r, periodic) - lipschitz_down(m, r, periodic)


def resolve(s_map, step, curv_signed, guide_tilt, guide_presence, c0, switches: dict, cfg: dict, table_path: Path,
            lap: float | None, closed: bool, exclude=None):
    """The tilt and crown per station, from today's guide tilt and the new sources.

    guide_tilt: today's tilt (fraction, already following the bend), guide_presence: 0..1 where a guide row acts.
    switches: table (main), measured, film, guide, rule. Returns (tilt, crown, stats); with nothing acting, tilt is
    guide_tilt and crown is c0, to the bit."""
    n = len(s_map)
    guide_tilt = np.asarray(guide_tilt, float)
    stats = {"table_rows_read": 0, "table_rows_used": 0, "table_runs": 0, "table_m": 0.0, "rule_m": 0.0,
             "rate_limited_rows": 0}
    if not switches.get("table", False):
        return guide_tilt, np.full(n, c0), stats
    tcfg, rcfg = cfg.get("table") or {}, cfg.get("rule") or {}
    rows, count = load_table(table_path, {k: bool(switches.get(k, False)) for k in ("measured", "bends", "film", "guide")},
                             exclude)
    stats["table_rows_other_road"] = count["other_road"]
    stats["table_rows_read"], stats["table_rows_used"] = count["read"], count["used"]
    stats["table_rows_held"], stats["table_rows_source_off"], stats["table_rows_bad"] = count["held"], count["source_off"], count["bad"]
    t_t, c_t, w_t, stats["table_runs"] = table_tilt(s_map, rows, c0, tcfg, lap)
    if switches.get("rule", False):
        t_r, c_r = rule_tilt(curv_signed, step, c0, rcfg, closed)
        w_r = (np.abs(t_r) > 1e-9).astype(float)
        if rcfg.get("skip_guide_rows", True):
            w_r = w_r * (1.0 - np.clip(guide_presence, 0.0, 1.0))
    else:
        t_r, c_r, w_r = np.zeros(n), np.full(n, c0), np.zeros(n)
    if not (w_t.any() or w_r.any()):
        return guide_tilt, np.full(n, c0), stats
    other_t = w_r * t_r + (1 - w_r) * guide_tilt
    other_c = w_r * c_r + (1 - w_r) * c0
    tilt = w_t * t_t + (1 - w_t) * other_t
    crown = w_t * c_t + (1 - w_t) * other_c
    # no step or twist: the change from today's road may grow by no more than max_rate_pct_per_m along the road
    rate = float(tcfg.get("max_rate_pct_per_m", 0.15)) / 100.0 * step
    d = tilt - guide_tilt
    d_lim = limit_rate(d, rate, closed)
    drop_lim = lipschitz_down(np.maximum(c0 - crown, 0.0), rate, closed)
    stats["rate_limited_rows"] = int(((np.abs(d_lim - d) > 1e-5) | (np.abs((c0 - drop_lim) - crown) > 1e-5)).sum())
    tilt = guide_tilt + d_lim
    crown = c0 - drop_lim
    stats["table_m"] = float((w_t > 1e-6).sum() * step)
    stats["rule_m"] = float(((w_r > 1e-6) & (w_t < 1 - 1e-6)).sum() * step)
    return tilt, crown, stats


def section_heights(zc, tilt, crown, half, off):
    """Road surface height at offsets `off` (left +, metres; one per station or a matrix), the build's formula:
    the crown falls with |off|, the tilt acts out to 2 m past each edge."""
    off = np.asarray(off, float)
    h = np.asarray(half, float)
    if off.ndim == 2:
        zc, tilt, crown, h = zc[:, None], tilt[:, None], crown[:, None], h[:, None]
    return zc - crown * np.abs(off) + tilt * np.clip(off, -(h + 2.0), h + 2.0)
