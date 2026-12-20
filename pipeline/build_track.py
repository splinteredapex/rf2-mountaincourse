"""Generate track geometry for one section of the course.

    python pipeline/build_track.py pilot

Reads the traced centreline and the elevation model, and writes to build/<section>/:
    track.obj / track.mtl   every mesh object, named as rFactor 2 expects
    centreline.csv          station, local x/y/z, heading: the reference for all later placement
    preview.png             plan view and height profile

Design rule: every vertex is positioned by (station along the road, offset sideways).
Better height data (GPS laps, LiDAR) replaces `road_profile()` and `ground_height()`;
everything else follows the road automatically.

Local axes in this script: x = east, y = north, z = up, metres.
The OBJ is written Y-up / -Z-forward, which is Blender's default OBJ import setting.
"""
from __future__ import annotations
import csv, math, re, sys
from pathlib import Path
import numpy as np
import rasterio
import yaml
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from pyproj import Transformer
from scipy.interpolate import splev, splprep
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, maximum_filter1d
from scipy.spatial import cKDTree
import vcol

ROOT = Path(__file__).resolve().parents[1]
TO_LONLAT = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)


# ----------------------------------------------------------------------------- data
class Dem:
    """Open elevation model, lightly smoothed. Swap this class out for LiDAR later."""

    def __init__(self, path: Path, smooth_px: float, opening_px: int = 0, order: int = 1):
        with rasterio.open(path) as src:
            z = src.read(1).astype("float64")
            self.inv = ~src.transform
        if opening_px:
            # The open model is a surface model (treetops, roofs). A grey opening removes features narrower
            # than the window, a common cheap approximation of bare ground.
            from scipy.ndimage import grey_opening
            z = grey_opening(z, size=(opening_px, opening_px))
        self.z = gaussian_filter(z, smooth_px)
        # order 3: a cubic spline through the 30 m cells, so the 10 m terrain grid curves between them instead
        # of creasing along every cell line (Run 12 stills: faceted hills beyond the hedges). The spline
        # coefficients are worked out once here.
        self.order = int(order)
        if self.order > 1:
            from scipy.ndimage import spline_filter
            self.coef = spline_filter(self.z, order=self.order)

    def at(self, e: np.ndarray, n: np.ndarray) -> np.ndarray:
        lon, lat = TO_LONLAT.transform(e, n)
        lon, lat, t = np.asarray(lon), np.asarray(lat), self.inv
        col, row = t.a * lon + t.b * lat + t.c, t.d * lon + t.e * lat + t.f
        if self.order > 1:
            return map_coordinates(self.coef, [row - 0.5, col - 0.5], order=self.order, mode="nearest", prefilter=False)
        return map_coordinates(self.z, [row - 0.5, col - 0.5], order=1, mode="nearest")


def load_centreline(path: Path):
    rows = list(csv.DictReader(path.open()))
    s = np.array([float(r["station_m"]) for r in rows])
    e = np.array([float(r["easting"]) for r in rows])
    n = np.array([float(r["northing"]) for r in rows])
    cls = np.array([r.get("class") or "" for r in rows])
    keep = np.r_[True, np.diff(s) > 0.01]
    return s[keep], e[keep], n[keep], cls[keep]


def active_reroutes(cfg: dict) -> list:
    """road.reroutes entries that act: enabled, and their `switch` (a scenery key) on."""
    sc = cfg.get("scenery") or {}
    return [r for r in ((cfg.get("road") or {}).get("reroutes") or [])
            if r.get("enabled", True) and (not r.get("switch") or bool(sc.get(r["switch"], True)))]


def reroute_spans(road: dict, unmeasured_only=False):
    """The enabled road.reroutes as [(from_m, to_m, entry)], map stations; unmeasured_only: those whose logged heights
    and measured crossfall belong to another road (measured_road: false)."""
    return [(float(r["from_m"]), float(r["to_m"]), r) for r in (road.get("reroutes") or [])
            if r.get("enabled", True) and not (unmeasured_only and r.get("measured_road", True))]


def reroute_path(r: dict):
    """A road.reroutes entry's path in grid metres (EPSG:27700): (e, n, map stations spread over from_m..to_m in
    proportion to distance along the path)."""
    tf = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
    ll = np.asarray(r["path"], float)
    pe_, pn_ = (np.asarray(v, float) for v in tf.transform(ll[:, 1], ll[:, 0]))
    cum = np.r_[0.0, np.cumsum(np.hypot(np.diff(pe_), np.diff(pn_)))]
    a, b = float(r["from_m"]), float(r["to_m"])
    return pe_, pn_, a + (b - a) * cum / cum[-1]


def reroute_keeps_stations(reroutes) -> bool:
    """True when an enabled road.reroutes entry keeps the lap's stations (keep_stations, default true): the lap's
    stations are then measured along the line without the reroute, as station_kinks does for the bend eases, so every
    station-keyed survey, config row and private profile stays on its place; rows inside the span run up to
    |path / span - 1| apart more than the station step (the Nook lane: about 1.6 %)."""
    return any(r.get("enabled", True) and r.get("keep_stations", True) for r in (reroutes or []))


def splice_reroutes(fine, fe, fn, s, e, n, reroutes, tolerance, L=None):
    """road.reroutes (T-037, Chris 18 Dec 2026: "move onto the lane"): the course leaves the traced map line at map
    station from_m and rejoins it at to_m along `path` ([[lat, lon], ...], its first and last points the map line's
    own rows at those stations). Applied to the smoothed line (fine, fe, fn: map station, grid metres), not to the
    map polyline: the line is a smoothing spline of the whole lap, and changing any of its points moves the spline's
    knots everywhere (a test of the Nook lane moved the lap's line up to 6.8 m at 2 km). Here the span is fitted on its
    own (the map rows within join_m + 60 m either side and the path's points, the same smoothing) and blended into the
    lap's line over join_m before from_m and after to_m: outside that the line is the lap's, to the bit.

    Stations: the path's points are spread over from_m..to_m in proportion to distance along it (reroute_path), so
    every map station outside the span keeps its place and every file keyed by map station (surveys, config, the
    private drive profile) needs no shift. Inside, a map station runs up to |1 - span / path length| short of true
    distance (the Nook lane: 290.05 m of stations over 294.6 m of path, 1.5 %). The built line (lap stations) is
    measured along the real path, so the lap is longer by the difference. L: lap length (a closed lap's padding
    repeats the span a lap either side)."""
    spans = [r for r in (reroutes or []) if r.get("enabled", True)]
    if not spans:
        return fe, fn
    fe, fn = fe.copy(), fn.copy()
    for r in spans:
        a, b = float(r["from_m"]), float(r["to_m"])
        W = float(r.get("join_m", 40.0))
        pe_, pn_, ps = reroute_path(r)
        for st_, x, y in ((a, pe_[0], pn_[0]), (b, pe_[-1], pn_[-1])):
            k_ = int(np.argmin(np.abs(s - st_)))
            if abs(s[k_] - st_) > 0.05 or math.hypot(e[k_] - x, n[k_] - y) > 0.5:
                raise ValueError(f"road.reroutes {r.get('name')}: the path's end does not meet the map line's row at "
                                 f"{st_} (nearest row {s[k_]:.2f}, {math.hypot(e[k_] - x, n[k_] - y):.2f} m away)")
        before = (s >= a - W - 60.0) & (s < a - 0.05)
        after = (s > b + 0.05) & (s <= b + W + 60.0)
        us = np.r_[s[before], ps, s[after]]
        ue = np.r_[e[before], pe_, e[after]]
        un = np.r_[n[before], pn_, n[after]]
        tck, _ = splprep([ue, un], u=us, s=len(us) * tolerance ** 2, k=3)
        for rep in ((-L, 0.0, L) if L else (0.0,)):
            sel = (fine >= a - W + rep) & (fine <= (b if r.get("rejoin_before_m") else b + W) + rep)
            if not sel.any():
                continue
            u = fine[sel] - rep
            le_, ln_ = (np.asarray(v) for v in splev(u, tck))
            # back onto the lap's line: over join_m / 2 after to_m, or with rejoin_before_m over that distance before
            # to_m, so from to_m on the line is the lap's own (Governor's Bridge: the hairpin as driven in 0.37)
            Wb = r.get("rejoin_before_m")
            back = smoothstep((b - u) / float(Wb)) if Wb else smoothstep(((b + W) - u) / (W / 2))
            w = np.minimum(smoothstep((u - (a - W)) / (W / 2)), back)
            fe[sel] = fe[sel] * (1 - w) + le_ * w
            fn[sel] = fn[sel] * (1 - w) + ln_ * w
    return fe, fn


def road_width(st, s_all, cls_all, road):
    """Width per station: `road.width_by_class` (map road class) if given, else `road.width_m`.
    Changes of width are eased over `road.width_blend_m` so the edges never step."""
    by = road.get("width_by_class")
    if not by:
        return np.full(len(st), float(road["width_m"]))
    # class of the map segment each station lies on (rows hold the class of the segment ending there)
    i = np.searchsorted(s_all, st, side="left").clip(1, len(s_all) - 1)
    w = np.array([float(by.get(c, road["width_m"])) for c in cls_all[i]])
    # Widths by stretch where the onboard films agree (road.width_sections: [from_m, to_m, width_m, why]); a stretch
    # may wrap through station 0 (from > to). Stations are taken round the lap.
    u = np.mod(st, float(s_all[-1]))
    for a_, b_, w_, *_ in road.get("width_sections") or []:
        on = ((u >= a_) & (u <= b_)) if a_ <= b_ else ((u >= a_) | (u <= b_))
        w[on] = float(w_)
    sigma = road.get("width_blend_m", 40.0) / road["station_step_m"] / 2
    w = gaussian_filter1d(w, sigma, mode="nearest")
    # road.reroutes width_m (T-037): the rerouted road's own width, eased in over its first and last ramp_m (default
    # 25) inside the span, so the width outside the span is untouched
    for a_, b_, r_ in reroute_spans(road):
        if r_.get("width_m") is None:
            continue
        rp = float(r_.get("width_ramp_m", 25.0))
        f = np.minimum(smoothstep((u - a_) / rp), smoothstep((b_ - u) / rp)) * ((u > a_) & (u < b_))
        w = w * (1 - f) + float(r_["width_m"]) * f
    return w


def measured_width(st, width, road, path: Path, to_new=None, period=None):
    """Blend measured road widths (data/road_width.csv, from the onboard footage) into the width per
    station. A measurement holds at its station; between two measurements less than twice
    road.width_fade_m apart the width runs from one to the other, and otherwise it eases back to the
    width by road class over width_fade_m. Rows less certain than road.max_width_sd_m are ignored.
    Measurements are taken between the edge lines, so road.measured_width_margin_m is added."""
    if not path.exists():
        return width, 0
    best = {}
    for r in csv.DictReader(path.open()):
        if r["quantity"] != "road_width_m" or float(r["sd_m"] or 9) > road.get("max_width_sd_m", 0.5):
            continue
        s_ = float(r["station_m"])
        if to_new is not None:
            s_ = float(to_new(s_)[0])
        if np.isfinite(s_):
            best.setdefault(round(s_), []).append(float(r["value_m"]) + road.get("measured_width_margin_m", 0.0))
    if not best:
        return width, 0
    ms = np.array(sorted(best), float)
    mw = np.array([np.mean(best[k]) for k in sorted(best)])
    # Single frames scatter by a metre or more, so each measurement is averaged with its neighbours
    # (road.width_average_m either way) before it is used.
    span = road.get("width_average_m", 0.0)
    if span:
        k_ = np.exp(-0.5 * ((ms[:, None] - ms[None, :]) / span) ** 2)
        mw = (k_ * mw[None, :]).sum(axis=1) / k_.sum(axis=1)
    dm = mw - np.interp(ms, st, width, period=period)          # measured minus class width, at each measurement
    if period:
        ms, dm = np.r_[ms - period, ms, ms + period], np.r_[dm, dm, dm]
    fade = road.get("width_fade_m", 300.0)
    i = np.searchsorted(ms, st).clip(1, len(ms) - 1)
    a, b = ms[i - 1], ms[i]
    t = np.clip((st - a) / np.maximum(b - a, 1e-9), 0.0, 1.0)
    across = dm[i - 1] * (1 - t) + dm[i] * t
    dip = smoothstep((b - a) / 2 / fade) * np.sin(np.pi * t) ** 2
    dip = np.where(b - a >= 2 * fade, smoothstep(np.minimum(st - a, b - st) / fade), dip)   # long gap: back to class width
    out = (st < ms[0]) | (st > ms[-1])
    dist = np.minimum(np.abs(st - ms[0]), np.abs(st - ms[-1]))
    d = np.where(out, np.where(st < ms[0], dm[0], dm[-1]) * (1 - smoothstep(dist / fade)), across * (1 - dip))
    return width + d, len(best)


EVENT_SIGN = {"bump": 1.0, "crest": 1.0, "blind_crest": 1.0, "jump": 1.0, "compression": -1.0, "dip": -1.0}
EVENT_SURFACE = {"bumpy_section": "tarmac_bumpy", "high_grip_surface": "tarmac_highgrip",
                 "damp_patch": "tarmac_shaded",        # "normally damp under the trees"
                 "slippery_surface": "tarmac_worn",    # polished by everyday traffic (2008 circuit guide)
                 "fresh_surface": "tarmac_fresh"}      # film-seen recent resurfacing (review road-surface-v16s item 6)


EVENT_PEAK_G = {"bump": 0.5, "crest": 0.7, "blind_crest": 0.7, "jump": 1.15, "compression": 0.8, "dip": 0.7}
G = 9.81


def road_speed(pe, pn, step, ai):
    """Rough car speed (m/s) at every station, from the plan shape of the road alone (corner grip,
    braking, acceleration: the AI's own speed model on a flat road). Used to size bumps and crests."""
    import aiw
    k = max(1, int(round(5.0 / step)))
    v, _, _ = aiw.speed_profile(pe[::k], pn[::k], np.zeros(len(pe[::k])), dict(ai, speed_scale=1.0))
    return np.interp(np.arange(len(pe)), np.arange(len(v)) * k, v, period=len(v) * k)


def profile_shapes(zc, s_map, shapes, step=1.0):
    """Replace the road profile over short stretches where the logged heights are known to be another road's
    (config elevation.profile_shapes). Each shape: from_m, to_m (MAP stations, data/course_centreline.csv: the
    reference trace has no station inside Governor's Dip), `depth`: [[map station, metres]] relative to the straight
    line between the profile's own heights at from_m and to_m (0 at both ends, so the road meets the logged heights
    there), smooth_m (default 4) to round the joins, enabled (default true). Returns the profile and the shapes used."""
    if not shapes:
        return zc, 0
    zc = np.asarray(zc, float).copy()
    used = 0
    for sh in shapes:
        if not sh.get("enabled", True):
            continue
        a, b = float(sh["from_m"]), float(sh["to_m"])
        pts = np.array(sh["depth"], float)
        idx = np.where((s_map >= a) & (s_map <= b))[0]
        if len(idx) < 2:
            continue
        runs = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)   # a closed lap may hold the stretch twice (wrap)
        sig = float(sh.get("smooth_m", 4.0)) / step
        for run in runs:
            if len(run) < 2:
                continue
            i0, i1 = int(run[0]), int(run[-1])
            sa, sb = float(s_map[i0]), float(s_map[i1])
            t = (s_map[run] - sa) / max(sb - sa, 1e-9)
            zc[run] = zc[i0] + (zc[i1] - zc[i0]) * t + np.interp(s_map[run], pts[:, 0], pts[:, 1], left=0.0, right=0.0)
            if sig > 0:                                  # round the joins (and the shape) without moving the ends' level
                k = int(3 * sig) + 1
                lo, hi = max(0, i0 - k), min(len(zc), i1 + k + 1)
                ii = np.arange(lo, hi)
                # full smoothing over the shape, eased to none k rows beyond its ends (no step where it stops)
                w = np.clip(np.minimum(ii - (i0 - k), (i1 + k) - ii) / k, 0.0, 1.0)
                w = 0.5 - 0.5 * np.cos(np.pi * w)
                zc[lo:hi] += w * (gaussian_filter1d(zc[lo:hi], sig, mode="nearest") - zc[lo:hi])
        used += 1
    return zc, used


def road_events(s_map, path: Path, ecfg: dict, to_new=None, speed=None, zc=None, step=1.0, report=None, allow=None):
    """Bumps, crests, compressions and jumps named by the films and guides (data/road_events.csv,
    data/pace_events.csv).

    Returns a height to add to the road profile and a surface name per station for stretches with
    their own grip (bumpy, high grip...). Each height event is a smooth hump (two half-cosines):
        amp_m_guess     height in metres
        length_m_guess  length in metres, end to end
        ramp            share of the length that is the way up (blank = 0.5, symmetric)
        peak_g          vertical acceleration it may give at road speed there, in g (blank = by kind,
                        EVENT_PEAK_G: under 1 the car goes light, over 1 the wheels leave the road)
        size_at_kph     optional (pace_events.csv): size it for this speed, not the build's own estimate, where a
                        film shows how fast the place is really taken (Ballacrye: the record car flat at 160 mph)
        full_height     optional: 1 = add the whole height even where the logged drives already show part of it
                        (the drives smooth a short dip or crest; Barregarrow bottom, the Crosby jump)
    Run 11: the humps were sized by eye and far too sharp at speed. Now each is made no sharper than
    its peak_g allows at the car's speed there (v * v * curvature): first by lengthening it, up to
    elevation.event_max_stretch times, then by lowering it. elevation.event_g_scale scales every
    peak_g at once (the one knob to tune by feel). Where the logged ride heights already show a long
    feature (elevation.event_check_profile), only the missing part of its height is added."""
    dz = np.zeros(len(s_map))
    surface = np.full(len(s_map), "", dtype=object)
    n = 0
    paths = [p_ for p_ in (path if isinstance(path, (list, tuple)) else [path]) if p_.exists()]
    rows = []                      # a later file replaces an earlier file's rows for the same corner:
    for k, p_ in enumerate(paths):  # height for height, and the same kind of event for any other
        fresh = list(csv.DictReader(p_.open()))
        for r in fresh:
            rows = [(k0, r0) for k0, r0 in rows if not (
                k0 < k and r0.get("corner") and r0.get("corner") == r.get("corner") and (
                    r0["event"] == r["event"] or (r0["event"] in EVENT_SIGN and r["event"] in EVENT_SIGN)))]
        rows += [(k, r) for r in fresh]
    rows = dict(enumerate(r for _, r in rows))
    g_scale, max_stretch = float(ecfg.get("event_g_scale", 1.0)), float(ecfg.get("event_max_stretch", 3.0))
    # elevation.event_speed_overrides: size these events for the speed the car really takes them (0.20.0)
    speed_over = [o for o in (ecfg.get("event_speed_overrides") or []) if o.get("enabled", True)]
    long_m, check = float(ecfg.get("event_long_m", 20.0)), bool(ecfg.get("event_check_profile", True))
    for r in rows.values():
        a, b = float(r["station_from_m"]), float(r["station_to_m"])
        if to_new is not None:
            a, b = float(to_new(a)[0]), float(to_new(b)[0])
        if not (np.isfinite(a) and np.isfinite(b)):
            continue
        if r["event"] in EVENT_SURFACE:
            # a bumpy_section milder than elevation.bumpy_surface_min_severity keeps the plain road surface
            if r["event"] == "bumpy_section" and int(float(r.get("severity") or 1)) < int(ecfg.get("bumpy_surface_min_severity", 1)):
                continue
            surface[(s_map >= a) & (s_map <= b)] = EVENT_SURFACE[r["event"]]
            n += 1
        elif r["event"] in EVENT_SIGN and r["amp_m_guess"] and r["length_m_guess"]:
            amp0, len0 = float(r["amp_m_guess"]), float(r["length_m_guess"])
            sign, mid = EVENT_SIGN[r["event"]], (a + b) / 2
            amp, length = amp0, len0
            ramp = min(0.85, max(0.15, float(r.get("ramp") or 0.5)))
            i_mid = int(np.argmin(np.abs(s_map - mid)))
            seen = 0.0
            full = str(r.get("full_height") or "").strip().lower() in ("1", "yes", "true")
            if length >= long_m:
                amp *= ecfg.get("event_scale_long", 1.0)
                if check and zc is not None and not full:            # what the logged heights already show of it
                    k_ = max(1, int(round(length / step)))
                    lo_, hi_ = max(0, i_mid - k_), min(len(zc) - 1, i_mid + k_)
                    seen = max(0.0, sign * float(zc[i_mid] - (zc[lo_] + zc[hi_]) / 2))
                    amp = max(0.0, amp - seen)
            else:
                amp *= ecfg.get("event_scale_short", 1.0)
            v = float(speed[i_mid]) if speed is not None else 45.0
            if (r.get("size_at_kph") or "").strip():
                v = float(r["size_at_kph"]) / 3.6
            for o in speed_over:
                if o.get("corner") == r.get("corner") and o.get("event", r["event"]) == r["event"]:
                    v = max(v, float(o["kph"]) / 3.6) if o.get("at_least", True) else float(o["kph"]) / 3.6
            peak = float(r.get("peak_g") or EVENT_PEAK_G[r["event"]]) * g_scale
            short = min(ramp, 1 - ramp) * length            # the steeper side sets the sharpest curvature
            need = math.sqrt(amp * math.pi ** 2 * v * v / (2 * peak * G)) if amp > 0 else 0.0
            if need > short:
                length *= min(need / short, max_stretch)
                short = min(ramp, 1 - ramp) * length
                if need > short:                            # still too sharp at full stretch: lower it
                    amp *= (short / need) ** 2
            up, down = ramp * length, (1 - ramp) * length
            x = s_map - mid
            hump = np.where((x > -up) & (x <= 0), 0.5 * (1 + np.cos(np.pi * x / up)),
                            np.where((x > 0) & (x < down), 0.5 * (1 + np.cos(np.pi * x / down)), 0.0))
            dz += sign * amp * hump
            if allow is not None:                           # the profile ceiling gives way to this event's own peak
                near_ = np.abs(x) < length
                # The ceiling (limit_vertical_g) judges every place at the build's own speed estimate; an event sized
                # for a slower, filmed speed (size_at_kph below it, Ballaugh Bridge) is that much sharper there.
                v_est = float(speed[i_mid]) if speed is not None else v
                allow[near_] = np.maximum(allow[near_], peak * 1.1 * max(1.0, (v_est / v) ** 2))
            n += 1
            if report is not None:
                g_now = amp * math.pi ** 2 * v * v / (2 * short * short * G) if short > 0 else 0.0
                report.append({"corner": r.get("corner", ""), "event": r["event"], "map_station_m": round(mid),
                               "speed_kph": round(v * 3.6), "height_in_m": amp0, "length_in_m": len0,
                               "seen_in_rides_m": round(seen, 2), "height_built_m": round(amp, 3),
                               "length_built_m": round(length, 1), "ramp": ramp, "peak_g": round(g_now, 2)})
    return dz, surface, n


def bump_shapes(s_map, path: Path):
    """Short bumps as the road has them (data/measured_bump_shapes.csv, tools/car_run_bumps.py): height to add per map
    station, where a shape stands, and their number. A bump is a shape in the tarmac: no speed goes into it."""
    dz, on, places = np.zeros(len(s_map)), np.zeros(len(s_map), bool), {}
    for r in csv.DictReader(path.open()) if path.exists() else []:
        places.setdefault(r["place_m"], []).append((float(r["station_m"]), float(r["height_mm"]) / 1000.0))
    for pts in places.values():
        s_, z_ = np.array(sorted(pts)).T
        dz += np.interp(s_map, s_, z_, left=0.0, right=0.0)
        on |= (s_map >= s_[0]) & (s_map <= s_[-1])
    return dz, on, len(places)


def limit_vertical_g(zc, speed, step, ecfg, allow=None):
    """Keep v * v * (vertical curvature) of the whole road profile under elevation.max_vertical_g by
    smoothing only where it is exceeded. Returns the profile and the acceleration in g before and after."""
    def accel(z):
        k = max(1, int(round(2.0 / step)))                 # curvature over a 4 m base, about a wheelbase and a half
        zz = (np.roll(z, -k) - 2 * z + np.roll(z, k)) / (k * step) ** 2
        zz[:k] = zz[-k:] = 0.0
        return speed ** 2 * zz / G
    lim = float(ecfg.get("max_vertical_g", 1.0))
    lim = np.maximum(lim, allow) if allow is not None else lim
    sig = float(ecfg.get("limit_smooth_m", 6.0)) / step
    before = accel(zc)
    z = zc.copy()
    for _ in range(40):
        over = np.abs(accel(z)) > lim
        if not over.any():
            break
        w = np.clip(gaussian_filter1d(over.astype(float), sig) * 3.0, 0, 1)
        z = z * (1 - w) + gaussian_filter1d(z, sig) * w
    return z, before, accel(z)


def resample(s, e, n, s0, s1, step, tolerance, min_radius=None, kinks=None, reroutes=None):
    """Smooth spline through the map polyline, resampled every `step` metres. `kinks` (road.smooth_kinks) are
    eased as on the closed lap, so a section shows the same line as the lap there; `reroutes` (road.reroutes) are
    spliced in as on the lap."""
    pad = 150.0
    m = (s >= s0 - pad) & (s <= s1 + pad)
    ss, ee, nn = s[m], e[m], n[m]
    tck, _ = splprep([ee, nn], u=ss, s=len(ss) * tolerance**2, k=min(3, len(ss) - 1))
    # Re-measure true arc length along the spline so stations stay honest.
    fine = np.arange(ss[0], ss[-1], 0.25)
    fe0, fn0 = (np.asarray(v) for v in splev(fine, tck))
    fe_r, fn_r = splice_reroutes(fine, fe0, fn0, s, e, n, reroutes, tolerance)     # road.reroutes (T-037)

    def shape(kk, base):
        fe_, fn_ = smooth_kinks(fine, base[0], base[1], kk)
        if min_radius:
            fe_, fn_ = ease_corners(np.asarray(fe_), np.asarray(fn_), min_radius)
        return fe_, fn_
    fe, fn = shape(shape_kinks(kinks), (fe_r, fn_r))
    # stations are measured along the line the surveys were made on (station_kinks; a reroute keeps its stations)
    st_base = (fe0, fn0) if reroute_keeps_stations(reroutes) else (fe_r, fn_r)
    fe_s, fn_s = (fe, fn) if station_kinks(kinks) == shape_kinks(kinks) and st_base[0] is fe_r \
        else shape(station_kinks(kinks), st_base)
    arc = np.r_[0.0, np.cumsum(np.hypot(np.diff(fe_s), np.diff(fn_s)))] + ss[0]
    target = np.arange(s0, s1 + step * 0.5, step)
    pe, pn = np.interp(target, arc, fe), np.interp(target, arc, fn)
    de, dn = np.gradient(pe), np.gradient(pn)
    norm = np.hypot(de, dn)
    return target, pe, pn, de / norm, dn / norm


def station_kinks(kinks):
    """The road.smooth_kinks entries that set the lap's stations: all but those marked keep_stations (a fourth
    value of 1). An ease shortens the road by a metre or two; the paint survey and the film roadside survey are
    keyed by lap station, so from the 12 Dec eases on, stations are measured along the line without those eases
    and everything surveyed stays on its place (rows are then up to 1 % closer than 1 m inside an ease).
    A fourth value of 2 is the other way round: an ease that no longer shapes the road (replaced by a wider one)
    but still sets the stations, as it did when the surveys were made."""
    return [k_ for k_ in (kinks or []) if not (len(k_) > 3 and k_[3] == 1)]


def shape_kinks(kinks):
    """The road.smooth_kinks entries that shape the road: all but the station-only ones (fourth value 2)."""
    return [k_ for k_ in (kinks or []) if not (len(k_) > 3 and k_[3] == 2)]


def smooth_kinks(fine, fe, fn, kinks, L=None):
    """Local smoothing of the line at listed map stations (road.smooth_kinks: [station_m, sigma_m, half_m]):
    a sharp heading change over a few metres inside a gentle bend (map vertices) is spread over the bend.
    Weighted in with a smoothstep over half_m either side, so the rest of the road is untouched.
    A fourth value of 1 (keep_stations) marks an ease that must not move the lap's stations: see station_kinks."""
    if not kinks:
        return fe, fn
    spacing = float(fine[1] - fine[0])
    fe, fn = fe.copy(), fn.copy()
    for kk in kinks:
        st_k, sig, half = kk[:3]
        for rep in ((-L, 0.0, L) if L else (0.0,)):          # the padded lap repeats either side
            c = float(st_k) + rep
            d = np.abs(fine - c)
            if d.min() > half:
                continue
            w = smoothstep(1.0 - d / half)                    # 1 at the kink, 0 at half_m
            sel = d < half + 4 * sig
            ge = gaussian_filter1d(fe[sel], sig / spacing, mode="nearest")
            gn = gaussian_filter1d(fn[sel], sig / spacing, mode="nearest")
            fe[sel] = fe[sel] * (1 - w[sel]) + ge * w[sel]
            fn[sel] = fn[sel] * (1 - w[sel]) + gn * w[sel]
    return fe, fn


def resample_closed(s, e, n, step, tolerance, min_radius=None, pad_m=600.0, kinks=None, reroutes=None):
    """A closed lap. The map polyline (last point = first point) is wrapped, splined and resampled so the
    lap divides into a whole number of rows. `pad` extra rows are returned before the start and after the
    end (the same road again), so every filter downstream sees the lap as continuous; the caller drops
    them once heights are known.
    Returns st (distance along the built line from the start), s_map (station on the map polyline, for
    looking up data keyed by map station), positions, unit tangents, pad rows, lap length."""
    L = float(s[-1])
    ext = pad_m + 400.0
    a, b = s[:-1] >= L - ext, s[1:] <= ext
    ss = np.r_[s[:-1][a] - L, s[:-1], s[1:][b] + L]
    ee = np.r_[e[:-1][a], e[:-1], e[1:][b]]
    nn = np.r_[n[:-1][a], n[:-1], n[1:][b]]
    tck, _ = splprep([ee, nn], u=ss, s=len(ss) * tolerance**2, k=3)
    fine = np.arange(ss[0], ss[-1], 0.25)
    fe0, fn0 = (np.asarray(v) for v in splev(fine, tck))
    fe_r, fn_r = splice_reroutes(fine, fe0, fn0, s, e, n, reroutes, tolerance, L)   # road.reroutes (T-037)
    # The smoothed line does not quite meet itself after one lap (it is not a periodic fit). Over the
    # last 200 m, slide onto the line of the next lap, then repeat that one lap everywhere.
    blend = 200.0
    u = np.mod(fine, L)
    w = smoothstep((u - (L - blend)) / blend)

    def shape(kk, base):
        fe_, fn_ = smooth_kinks(fine, base[0], base[1], kk, L)
        if min_radius:
            fe_, fn_ = ease_corners(fe_, fn_, min_radius)
        return ((1 - w) * np.interp(u, fine, fe_) + w * np.interp(u - L, fine, fe_),
                (1 - w) * np.interp(u, fine, fn_) + w * np.interp(u - L, fine, fn_))
    fe, fn = shape(shape_kinks(kinks), (fe_r, fn_r))
    # stations are measured along the line the surveys were made on (station_kinks; a reroute keeps its stations)
    st_base = (fe0, fn0) if reroute_keeps_stations(reroutes) else (fe_r, fn_r)
    fe_s, fn_s = (fe, fn) if station_kinks(kinks) == shape_kinks(kinks) and st_base[0] is fe_r \
        else shape(station_kinks(kinks), st_base)
    arc = np.r_[0.0, np.cumsum(np.hypot(np.diff(fe_s), np.diff(fn_s)))]
    arc0, arc1 = np.interp([0.0, L], fine, arc)
    lap = float(arc1 - arc0)
    rows = int(round(lap / step))
    stp = lap / rows
    pad = int(round(pad_m / stp))
    k = np.arange(-pad, rows + pad + 1)
    target = arc0 + k * stp
    pe, pn = np.interp(target, arc, fe), np.interp(target, arc, fn)
    s_map = np.interp(target, arc, fine)
    de, dn = np.gradient(pe), np.gradient(pn)
    norm = np.hypot(de, dn)
    return k * stp, s_map, pe, pn, de / norm, dn / norm, pad, lap


def ease_shift(pe, pn, le, ln, s_all, e_all, n_all, road, closed, s0, s1, reverse=False):
    """How far each station's centre was moved sideways by the bend eases (road.smooth_kinks), + to the left of
    travel. The map draws walls, fences and side roads against its own road line; the scenery judges which of them
    meet or line the road against that line (scenery.map_offset), so an ease that moves the road a metre or two
    does not turn a wall 9 m back into the edge or the end of a lane into a mouth on the far side (review-v16t:
    the left bank below Kate's 54,610-54,640 and the right hedge at Kerrowmoar 33,020 were lost that way)."""
    kinks = road.get("smooth_kinks")
    if not kinks or reverse:
        return np.zeros(len(pe))
    if closed:
        _, _, qe, qn, *_ = resample_closed(s_all, e_all, n_all, road["station_step_m"], road["centreline_tolerance_m"],
                                           road.get("min_radius_m"), kinks=None, reroutes=road.get("reroutes"))
    else:
        _, qe, qn, _, _ = resample(s_all, e_all, n_all, s0, s1, road["station_step_m"], road["centreline_tolerance_m"],
                                   road.get("min_radius_m"), kinks=None,      # the same window: the same spline fit
                                   reroutes=road.get("reroutes"))
    _, j = cKDTree(np.c_[qe, qn]).query(np.c_[pe, pn])
    sh = (pe - qe[j]) * le + (pn - qn[j]) * ln
    import os
    if os.environ.get("EASE_SHIFT_DEBUG"):
        big = np.abs(sh) >= 0.05
        print(f"ease shift: max {np.abs(sh).max():.2f} m, {int(big.sum())} of {len(sh)} stations over 0.05 m")
    return np.where(np.abs(sh) < 0.05, 0.0, sh)


def island_keep_materials(looks):
    """The materials faces of these looks are written in (a look with a textured family: that family's material; an
    atlas look: its atlas; else the look's own name, e.g. board_blue), for a road island's `keep_looks` (T-071 fourth
    part): scenery.clear_islands compares a face's material, not its look."""
    from scenery import CELLS, family_of
    out = set()
    for lk in looks:
        fam = family_of(lk)
        out.add(fam[0] if fam is not None else (CELLS[lk][0] if lk in CELLS else str(lk)))
    return out


def island_centre(isl, root: Path, pe, pn):
    """Map point (EPSG:27700) of a road island (road.islands): `map_tree` names a tree point of the map's land
    layer (the Jubilee Oak at Braddan Bridge), plus shift_e_m / shift_n_m. None if it is not near this section."""
    if isl.get("point"):                    # a map point given directly (EPSG:27700), e.g. Governor's Bridge's pillar island
        x, y = float(isl["point"][0]) + float(isl.get("shift_e_m", 0.0)), float(isl["point"][1]) + float(isl.get("shift_n_m", 0.0))
        return (x, y) if float(np.min((pe - x) ** 2 + (pn - y) ** 2)) <= 30.0 ** 2 else None
    want = str(isl.get("map_tree", "")).lower()
    if not want:
        return None
    from shapely.geometry import box
    from scenery import load
    hits = load(root / "data/raw/iom_land.parquet", box(pe.min(), pn.min(), pe.max(), pn.max()).buffer(50.0),
                lambda r: r.get("subtype") == "tree" and isinstance(r.get("names"), dict)
                and ((r["names"] or {}).get("primary") or "").lower() == want)
    if not hits:
        return None
    p = hits[0][1]
    p = p if p.geom_type == "Point" else p.centroid
    x, y = p.x + float(isl.get("shift_e_m", 0.0)), p.y + float(isl.get("shift_n_m", 0.0))
    if float(np.min((pe - x) ** 2 + (pn - y) ** 2)) > 30.0 ** 2:
        return None
    return x, y


def road_widen(road, s_map, width):
    """Extra width on one side of the road (road.widen: [{from_m, to_m, side, add_m, ramp_m, enabled}], MAP stations):
    full add_m between from_m and to_m, eased in and out over ramp_m. Returns the extra width per row and the centre's
    sideways move (+ = to the left of travel) that keeps the other edge where it was."""
    add, shift = np.zeros(len(s_map)), np.zeros(len(s_map))
    for w_ in road.get("widen") or []:
        if not w_.get("enabled", True):
            continue
        a, b, r = float(w_["from_m"]), float(w_["to_m"]), max(float(w_.get("ramp_m", 10.0)), 1e-3)
        d = np.maximum(a - s_map, s_map - b)              # metres outside the stretch (<= 0 inside)
        f = smoothstep(np.clip(1.0 - d / r, 0.0, 1.0)) * float(w_["add_m"])
        f = np.where((s_map >= a - r) & (s_map <= b + r), f, 0.0)
        add = np.maximum(add, f)
        shift += (0.5 if str(w_.get("side", "L")).upper() == "L" else -0.5) * f
    return add, shift


def road_islands(road, root: Path, pe, pn, te, tn, width, st, report=None):
    """Kerbed road islands the course passes on one side (road.islands; Braddan Bridge, Chris 13 Dec: "Yes, reshape
    the road at Braddan"). The edge on the island's side is pulled in until it clears the island's kerb by clear_m,
    the other edge stays where it was: the road narrows by `pull` and its centre moves `shift` away from the island.
    The pull is eased in and out over ramp_m either side (a smoothstep from each row that needs it), so the edge
    wraps round the kerb. Stations, tangents and everything on the far side stay put; the island itself is drawn
    by the landmark entry with the same map point (pipeline/landmarks.py). Returns pull and shift per row
    (shift + = to the left of travel)."""
    pull, shift = np.zeros(len(pe)), np.zeros(len(pe))
    isl_list = road.get("islands") or []
    if not isl_list:
        return pull, shift
    le, ln = -tn, te
    for isl in isl_list:
        if not isl.get("enabled", True):
            continue
        c = island_centre(isl, root, pe, pn)
        if c is None:
            continue
        R = float(isl["radius_m"]) + float(isl.get("clear_m", 0.3))
        right = str(isl.get("side", "R")).upper() == "R"
        a = (c[0] - pe) * te + (c[1] - pn) * tn                  # island centre ahead of each row
        o = (c[0] - pe) * le + (c[1] - pn) * ln                  # and to its left (+)
        near = (np.abs(a) < R) & (np.abs(o) < width / 2 + R)
        chord = np.sqrt(np.clip(R * R - a * a, 0.0, None))
        need = np.where(near, (o + chord + width / 2) if right else (width / 2 - (o - chord)), 0.0)
        need = np.clip(need, 0.0, np.maximum(width - float(isl.get("min_width_m", 3.5)), 0.0))
        ramp = float(isl.get("ramp_m", 12.0))
        p_ = np.zeros(len(pe))
        for j in np.flatnonzero(need > 0):
            d = np.abs(st - st[j])
            on = d < ramp
            p_[on] = np.maximum(p_[on], need[j] * smoothstep(1.0 - d[on] / ramp))
        pull = np.maximum(pull, p_)
        shift += (0.5 if right else -0.5) * p_
        if report is not None and p_.any():
            k = int(np.argmax(p_))
            report.append({"name": isl.get("name", ""), "centre_e": round(c[0], 2), "centre_n": round(c[1], 2),
                           "row": k, "pull_max_m": round(float(p_[k]), 2), "width_before_m": round(float(width[k]), 2),
                           "width_after_m": round(float(width[k] - p_[k]), 2),
                           "rows_changed": int((p_ > 0.01).sum())})
    return pull, shift


def _curv(p):
    """Signed curvature at interior points of a polyline (circle through three neighbours)."""
    a, b, c = p[:-2], p[1:-1], p[2:]
    ab, bc, ac = b - a, c - b, c - a
    cross = ab[:, 0] * bc[:, 1] - ab[:, 1] * bc[:, 0]
    return 2 * cross / np.maximum(np.linalg.norm(ab, axis=1) * np.linalg.norm(bc, axis=1) * np.linalg.norm(ac, axis=1), 1e-9)

def ease_corners(e, n, min_radius, spacing=0.25):
    """Open out corners the map draws tighter than `min_radius` (hairpins, and the kinks where a route
    crosses a roundabout). Around each one the line is moved as little as possible to bring the radius up
    to the limit; unlike smoothing, the line may move to the outside, so a hairpin keeps its shape."""
    arc = np.r_[0.0, np.cumsum(np.hypot(np.diff(e), np.diff(n)))]
    de, dn = np.gradient(e, arc), np.gradient(n, arc)
    dde, ddn = np.gradient(de, arc), np.gradient(dn, arc)
    k = np.abs(de * ddn - dn * dde) / np.maximum((de**2 + dn**2) ** 1.5, 1e-9)
    k = gaussian_filter1d(k, 1.0 / spacing)
    tight = np.where(k > 1.0 / min_radius)[0]
    if not len(tight):
        return e, n
    e, n = e.copy(), n.copy()
    reach = int((30.0 + 4 * min_radius) / spacing)
    groups = np.split(tight, np.where(np.diff(tight) > 2 * reach)[0] + 1)
    sub = int(round(1.0 / spacing))
    kmax = 1.0 / min_radius
    for g in groups:
        i0, i1 = max(g[0] - reach, 0), min(g[-1] + reach, len(e) - 1)
        idx = np.arange(i0, i1 + 1, sub)
        p0 = np.c_[e[idx], n[idx]]
        m = len(p0); fix = 6                                    # points held at each end
        ds = float(np.mean(np.linalg.norm(np.diff(p0, axis=0), axis=1)))
        def unpack(x):
            p = p0.copy(); p[fix:m - fix] = x.reshape(-1, 2); return p
        def res(x):
            p = unpack(x)
            kk = _curv(p)
            seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
            return np.r_[0.15 * (p - p0)[fix:m - fix].ravel(),
                         40.0 * np.maximum(np.abs(kk) - 0.92 * kmax, 0.0) * min_radius,
                         4.0 * np.diff(kk) * min_radius,
                         3.0 * (seg - seg.mean()) / ds]
        sol = least_squares(res, p0[fix:m - fix].ravel(), method="trf", max_nfev=400)
        p = unpack(sol.x)
        d = p - p0
        t = np.arange(i0, idx[-1] + 1)
        e[t] += CubicSpline(idx, d[:, 0], bc_type="clamped")(t)
        n[t] += CubicSpline(idx, d[:, 1], bc_type="clamped")(t)
    return e, n


# ----------------------------------------------------------------------------- contact darkening (item 4)
CONTACT_DEFAULT = {"walls": [0.35, 0.6], "hedges": [0.40, 0.9], "buildings": [0.30, 0.5], "barriers": [0.20, 0.4]}
GROUND_PREFIXES = ("Verge", "Terrain", "SideRoads")      # never RaceSurface, PitLane, CollVerge: the road is untouched


def contact_group(kind: str) -> str:
    k = str(kind).lower()
    if k.startswith(("hedge", "bank", "sod")):
        return "hedges"
    if k.startswith(("build", "house", "bld")):
        return "buildings"
    if k.startswith(("barrier", "bale", "air")):
        return "barriers"
    return "walls"


def load_contact(path: Path, origin_en, cfg: dict):
    """Item 4 (capability audit): ground vertex colour darkened where walls, hedges, banks, buildings and barriers meet
    the ground. Reads `path` (build/<section>/contact_feet.npz, written by the scenery build, pipeline/scenery.py):
        p     (n, 2) foot points every 0.5 m, world easting/northing (as the scenery generators use)
        kind  (n,) str: wall, hedge, bank, building, barrier (anything else counts as wall)
        h     (n,) height of what stands there (not used yet)
    factor = 1 - s * exp(-d / falloff) at distance d from the nearest foot point of each group, the darkest group wins.
    s and falloff per group from scenery.contact_ao.ground {group: [s, falloff_m]} (course.yaml), else the audit's
    values. Returns (callable(material, name, v_local) -> factor (n,) or None, stats dict), or (None, reason) when off
    (corridor.contact_darkening.enabled false, scenery.contact_ao.enabled false) or the file is absent."""
    cc = {"enabled": True, **(cfg.get("corridor", {}).get("contact_darkening") or {})}
    ao = (cfg.get("scenery") or {}).get("contact_ao") or {}
    if not cc["enabled"] or ao.get("enabled") is False:
        return None, "off in config"
    if not path.exists():
        return None, f"no {path.name}"
    from scipy.spatial import cKDTree
    d = np.load(path, allow_pickle=True)
    p = np.asarray(d["p"], float).reshape(-1, 2) - np.asarray(origin_en, float)[None, :]
    kinds = np.array([contact_group(k) for k in np.asarray(d["kind"]).astype(str)]) if "kind" in d else np.full(len(p), "walls")
    params = {**CONTACT_DEFAULT, **{k: list(v) for k, v in (ao.get("ground") or {}).items()}}
    trees = {g: (cKDTree(p[kinds == g]), float(params[g][0]), float(params[g][1])) for g in params if (kinds == g).any()}
    stats = {"feet": int(len(p)), "by_group": {g: int((kinds == g).sum()) for g in trees}, "vertices_darkened": 0,
             "near_sum": 0.0, "near_n": 0}

    def factor(material, name, v):
        if not str(name).startswith(GROUND_PREFIXES) or not len(v):
            return None
        f = np.ones(len(v))
        near1 = np.zeros(len(v), bool)
        for tree, s_, fall in trees.values():
            dist, _ = tree.query(v[:, :2], distance_upper_bound=6.0 * fall)
            ok = np.isfinite(dist)
            f[ok] = np.minimum(f[ok], 1.0 - s_ * np.exp(-dist[ok] / fall))
            near1[ok] |= dist[ok] <= 1.0
        stats["vertices_darkened"] += int((f < 0.99).sum())
        stats["near_sum"] += float(f[near1].sum())
        stats["near_n"] += int(near1.sum())
        return f
    return factor, stats


# ----------------------------------------------------------------------------- mesh helpers
class Obj:
    def __init__(self):
        self.objects: list[tuple[str, str, np.ndarray, np.ndarray, np.ndarray]] = []
        self.group = ""            # objects added while this is set go to their own file (see write)
        self.groups: list[str] = []
        self.smooth: dict[int, float | None] = {}
        # corridor.ground_merge (item 2a-1, capability audit 13 Dec): {"per": chunks per terrain piece, "max_tris": n}.
        # Set by main once the terrain pieces exist; None writes every object on its own, as up to v16u.
        self.ground_merge: dict | None = None
        self.merge_stats: dict = {}
        # contact darkening of the ground (item 4 plumbing): a callable (material, name, v (n,3) local) -> factor (n,)
        # or None. Set by main from build/<section>/contact_feet.npz after the scenery build; None = no darkening.
        self.contact = None

    def add(self, name, material, verts, uvs, faces, smooth=None):
        """verts (N,3) local x/y/z; uvs (N,2); faces (M,4) or (M,3) zero-based.
        smooth: crease angle in degrees. Objects added with one are shaded as one continuous surface: their
        normals are averaged across all of them at write time (pipeline/normals.py), so the ground does not change
        shade at a chunk or material boundary. Without it the object is written as before (s 1, no normals)."""
        used = np.unique(faces)
        remap = -np.ones(len(verts), dtype=int)
        remap[used] = np.arange(len(used))
        self.objects.append((name, material, verts[used], uvs[used], remap[faces]))
        self.groups.append(self.group)
        self.smooth[len(self.objects) - 1] = smooth

    def smooth_normals(self):
        """Corner normals for every object added with `smooth`, welded across objects. {object index: (M, k, 3)}."""
        import normals
        out = {}
        if not normals.ON[0]:
            return out
        for crease in sorted({c for c in self.smooth.values() if c}):
            ids = [i for i, c in self.smooth.items() if c == crease and len(self.objects[i][4])]
            Ps, valid = [], []
            for i in ids:
                v, f = self.objects[i][2], np.asarray(self.objects[i][4])
                idx = f if f.shape[1] == 4 else np.c_[f, f[:, 2]]
                ok = np.ones(idx.shape, bool)
                ok[:, 3] = f.shape[1] == 4
                Ps.append(v[idx])
                valid.append(ok)
            if not Ps:
                continue
            N = normals.corner_normals(np.concatenate(Ps), crease, valid=np.concatenate(valid))
            at = 0
            for i, P in zip(ids, Ps):
                out[i] = N[at:at + len(P), :np.asarray(self.objects[i][4]).shape[1]]
                at += len(P)
        return out

    def write(self, path: Path, materials: dict):
        """One OBJ, or one per group (track_<group>.obj) when groups were set. Returns faces, files."""
        mtl = path.with_suffix(".mtl")
        with mtl.open("w") as f:
            for name, rgb in materials.items():
                f.write(f"newmtl {name}\nKd {rgb[0]} {rgb[1]} {rgb[2]}\n\n")
        files = []
        cn = self.smooth_normals()
        self.smoothed = sum(int(n.shape[0] * n.shape[1]) for n in cn.values())
        # one entry per written object: (name, material, group, [(v, uv, faces, cn), ...], terrain_verts or None)
        entries = [(o[0], o[1], g_, [(o[2], o[3], o[4], cn.get(i))], None)
                   for i, (o, g_) in enumerate(zip(self.objects, self.groups))]
        if self.ground_merge:
            entries = self._merge_ground(entries)
        for grp in sorted(set(self.groups)):
            target = path if not grp else path.with_name(f"{path.stem}_{grp}.obj")
            self._write_one(target, mtl.name, [e for e in entries if e[2] == grp])
            files.append(target.name)
        return sum(len(o[4]) for o in self.objects), files

    def _merge_ground(self, entries):
        """Item 2a-1 (docs/reviews/rf2-capability-audit.md): each drawn verge object of a chunk that has a collision
        verge (CollVerge*; it is then scenery_ground, drawn only) is appended to the terrain piece Terrain_<p>[_<mat>]
        of the same material, p = (chunk - 1) // per + 1. One object per piece and material instead of one per chunk,
        side and material: about 250 fewer objects in the worst view, same triangles. Materials stay apart (one
        material per object, as before), so the .tdf and the surfaces are unchanged. Normals and vertex colours are
        computed per part exactly as before (no re-smoothing). The terrain's own vertices come first; a comment line
        "# ground_merge terrain_verts=N" after the "o" line tells collision.py and sound.py which part is terrain.
        Verges of chunks without a collision verge (pit lane chunks) stay as they are."""
        per = int(self.ground_merge["per"])
        max_tris = int(self.ground_merge.get("max_tris", 16000))
        coll = {n.split("_")[1] for n, *_ in self.objects if n.startswith("CollVerge")}

        def tris(parts):
            return sum(int(sum(len(f_) - 2 for f_ in p[2])) for p in parts)

        moved: dict[str, list] = {}
        keep = []
        for e in entries:
            name, mat = e[0], e[1]
            tok = name.split("_")
            if tok[0] in ("VergeL", "VergeR") and len(tok) > 1 and tok[1] in coll:
                p = (int(tok[1]) - 1) // per + 1
                tgt = f"Terrain_{p:03d}" + ("" if mat == "grass_terrain" else f"_{mat}")
                moved.setdefault(tgt, []).append(e)
            else:
                keep.append(e)
        out, n_obj_before, done = [], len(entries), set()

        def emit(name, mat, grp, base_parts, extra):
            tv = int(sum(len(p[0]) for p in base_parts))
            cur, cur_t, k = list(base_parts), tris(base_parts), 1
            first = True
            for e in extra:
                t_ = tris(e[3])
                if cur and cur_t + t_ > max_tris:
                    out.append((name if k == 1 else f"{name}_m{k}", mat, grp, cur, tv if first else 0))
                    first, cur, cur_t, k = False, [], 0, k + 1
                cur += e[3]
                cur_t += t_
            if cur:
                out.append((name if k == 1 else f"{name}_m{k}", mat, grp, cur, tv if first else 0))

        for e in keep:
            if e[0] in moved:
                emit(e[0], e[1], e[2], e[3], moved[e[0]])
                done.add(e[0])
            else:
                out.append(e)
        for tgt, es in moved.items():
            if tgt not in done:               # a material the piece's terrain does not have: a new object
                emit(tgt, es[0][1], es[0][2], [], es)
        self.merge_stats = {"verge_objects_merged": int(sum(len(v) for v in moved.values())),
                            "objects_before": n_obj_before, "objects_after": len(out)}
        print(f"ground merge (corridor.ground_merge): {self.merge_stats['verge_objects_merged']} drawn verge objects into "
              f"their terrain pieces; written objects {n_obj_before} -> {len(out)}")
        return out

    UV_PERIOD_M = 512.0  # config/materials.yaml settings.period_m: every texture tile divides it

    def _write_one(self, path: Path, mtl_name: str, objects):
        """UVs are metres; each part's are shifted by whole UV_PERIOD_M so the numbers stay small
        (float precision on the GPU) without moving any texture. An object may have several parts (a merged ground
        piece): each keeps its own vertex colours, UVs and normals; they share one "o" and one material."""
        base = 1
        nbase = 1
        with path.open("w") as f:
            f.write(f"# generated by pipeline/build_track.py - do not edit by hand\nmtllib {mtl_name}\n")
            for name, material, _grp, parts, terrain_verts in objects:
                f.write(f"o {name}\n")
                if terrain_verts is not None:   # read by collision.py, sound.py and rf2_files.scan (the budget)
                    tt = int(sum(len(f_) - 2 for f_ in parts[0][2])) if terrain_verts else 0
                    f.write(f"# ground_merge terrain_verts={terrain_verts} terrain_tris={tt}\n")
                faces_out = []
                for v, uv, faces, cn in parts:
                    col = vcol.colours(material, v[:, :2])   # large-scale variation (pipeline/vcol.py)
                    if self.contact is not None:              # contact darkening at wall, hedge and building feet
                        fac = self.contact(material, name, v)
                        if fac is not None:
                            col = (col if col is not None else np.ones((len(v), 3))) * fac[:, None]
                    if col is None:
                        for x, y, z in v:  # local (east, north, up) -> OBJ (x, up, -north)
                            f.write(f"v {x:.4f} {z:.4f} {-y:.4f}\n")
                    else:
                        for (x, y, z), (r, g, b) in zip(v, col):
                            f.write(f"v {x:.4f} {z:.4f} {-y:.4f} {r:.3f} {g:.3f} {b:.3f}\n")
                    uv = uv - np.floor(uv.min(axis=0) / self.UV_PERIOD_M) * self.UV_PERIOD_M if len(uv) else uv
                    for a, b in uv:
                        f.write(f"vt {a:.4f} {b:.4f}\n")
                    if cn is None:
                        faces_out += ["f " + " ".join(f"{i + base}/{i + base}" for i in face) for face in faces]
                    else:                           # one normal per corner (vn), shared where equal
                        uq, inv = np.unique(np.round(cn.reshape(-1, 3), 3), axis=0, return_inverse=True)
                        inv = inv.reshape(cn.shape[:2])
                        for x, y, z in uq:
                            f.write(f"vn {x:.3f} {z:.3f} {-y:.3f}\n")
                        faces_out += ["f " + " ".join(f"{i + base}/{i + base}/{k + nbase}" for i, k in zip(face, ni))
                                      for face, ni in zip(faces, inv)]
                        nbase += len(uq)
                    base += len(v)
                f.write(f"usemtl {material}\ns 1\n")
                f.write("\n".join(faces_out) + ("\n" if faces_out else ""))


def write_lights(path: Path, lights: list):
    """Start and pit lights: objects with more than one material, which Obj above does not do.
    `lights` = [(object name, [(material, quads (K,4,3) in local east/north/up)])]. The game finds
    the start lights by instance name (StartLight) and lamp material names (RDLTA, RDLTB, ...);
    without them a race never starts."""
    colours = {"gantry": (0.20, 0.20, 0.22), "pitlight_lamp": (0.05, 0.35, 0.08)}
    for _, parts in lights:
        for mat, _ in parts:
            if mat.startswith("RDLT"):
                colours[mat] = (0.35, 0.02, 0.02)          # dark red: the lamp unlit
    with path.with_suffix(".mtl").open("w") as f:
        for name, rgb in colours.items():
            f.write(f"newmtl {name}\nKd {rgb[0]} {rgb[1]} {rgb[2]}\n\n")
    base = 1
    with path.open("w") as f:
        f.write(f"# generated by pipeline/build_track.py - do not edit by hand\nmtllib {path.with_suffix('.mtl').name}\n")
        for name, parts in lights:
            f.write(f"o {name}\n")
            n = 0
            for _, quads in parts:
                for q in quads:
                    for x, y, z in q:
                        f.write(f"v {x:.4f} {z:.4f} {-y:.4f}\n")
                    n += 4
            for _ in range(n // 4):
                f.write("vt 0 0\nvt 1 0\nvt 1 1\nvt 0 1\n")
            k = base
            for mat, quads in parts:
                f.write(f"usemtl {mat}\ns off\n")
                for _ in quads:
                    f.write("f " + " ".join(f"{k + j}/{k + j}" for j in range(4)) + "\n")
                    k += 4
            base += n


def box_quads(c, ax, ay, az):
    """Six outward-facing quads of a box: centre c, half-size vectors ax, ay, az (right-handed)."""
    c, ax, ay, az = (np.asarray(v, float) for v in (c, ax, ay, az))
    out = []
    for u, v, w in ((ax, ay, az), (ay, az, ax), (az, ax, ay)):
        for sgn in (1.0, -1.0):
            o = c + sgn * w
            a, b = (u, v) if sgn > 0 else (v, u)
            out.append([o - a - b, o + a - b, o + a + b, o - a + b])
    return np.array(out)


def keep_rows(P, tol, max_span, must):
    """Rows of the grid P (rows, columns, 3) to keep so that straight lines between kept rows stay
    within tol metres of every row left out, in every column. Rows flagged in `must` are always kept."""
    n = len(P)
    keep = [0]
    a = 0
    while a < n - 1:
        b = best = a + 1
        while b < n and b - a <= max_span:
            if b - a > 1:
                t = ((np.arange(a + 1, b) - a) / (b - a))[:, None, None]
                if np.abs(P[a + 1:b] - (P[a][None] * (1 - t) + P[b][None] * t)).max() > tol:
                    break
            best = b
            if must[b]:
                break
            b += 1
        keep.append(best)
        a = best
    return np.array(keep)


def grid_faces(rows: range, cols: range, ncols: int) -> np.ndarray:
    """Quads for a (station, offset) grid. Offsets increase to the left, so faces point up."""
    i, j = np.meshgrid(np.array(rows), np.array(cols), indexing="ij")
    a = (i * ncols + j).ravel()
    return np.stack([a, a + ncols, a + ncols + 1, a + 1], axis=1)


def verge_strip_columns(cfg, side, s_map, to_new):
    """Per-row corridor offsets (m beyond the edge) for the left and right verge, shape (rows, columns). Everywhere
    `side` (corridor.offsets_m), except along a gravel verge strip (scenery.verge_strips) narrower than the verge
    column it falls in, with `narrow_column` on: that column is moved in to the strip's width there, so the faces
    within width_m of the edge (build_track ground_mats) are as wide as the strip, with no extra row or triangle
    (review-v0.22.0 finding 8: the 2.0 m column drew a 2 m strip where the films read 1-1.5 m). The column eases back
    over ease_m beyond each end of the strip. Stations are data stations, as the strips'."""
    rows = len(s_map)
    side_l = np.tile(np.asarray(side, float), (rows, 1))
    side_r = side_l.copy()
    vs_ = (cfg.get("scenery") or {}).get("verge_strips") or {}
    if not (vs_.get("enabled", False) and vs_.get("narrow_column", False)):
        return side_l, side_r
    ease = float(vs_.get("ease_m", 6.0))
    for v_ in vs_.get("strips") or []:
        if not v_.get("enabled", True):
            continue
        w_ = float(v_.get("width_m", vs_.get("width_m", 2.0)))
        k = int(np.searchsorted(side, w_ - 1e-6))           # the column the strip's outer edge falls short of
        if k <= 0 or k >= len(side) or side[k] - w_ < 0.05 or w_ - side[k - 1] < 0.2:
            continue                                        # on a column already, or too near the one inside it
        a_, b_ = float(v_["from"]), float(v_["to"])
        if to_new is not None:
            a_, b_ = float(to_new(np.array([a_]))[0]), float(to_new(np.array([b_]))[0])
        if not (np.isfinite(a_) and np.isfinite(b_)):
            continue
        wt = smoothstep(np.clip(np.minimum(s_map - (a_ - ease), (b_ + ease) - s_map) / max(ease, 1e-6), 0.0, 1.0))
        col_ = side[k] + (w_ - side[k]) * wt
        for sd_ in (("L", "R") if v_.get("side", "B") == "B" else (v_["side"],)):
            tgt = side_l if sd_ == "L" else side_r
            tgt[:, k] = np.minimum(tgt[:, k], col_)
    return side_l, side_r


def ground_shapes(rib, s_map, to_new):
    """Local caps on the ground beside the road (corridor.ground_shapes): where the open elevation model stands the
    ground well above what the films show (a 30 m grid on a hillside; the Gooseneck), the ground on one side is held
    at most rise_m above the road plane out to hold_m beyond the edge, then may climb at slope (1 in 1/slope).
    Faded in and out over fade_m along the road. Returns a function (ground, ci, beyond, left, zc_ci) -> ground,
    or None when no shape touches the section, with .profile(Z, ...) for entries that give a `profile` (a drawn
    cross-section set after the road blend: a ditch and a bank at the Gooseneck). Stations are data (map) stations."""
    rows = []
    for g_ in rib.get("ground_shapes") or []:
        if not g_.get("enabled", True):
            continue
        a_, b_ = float(g_["from_m"]), float(g_["to_m"])
        if to_new is not None:
            a_, b_ = float(to_new(a_)[0]), float(to_new(b_)[0])
        if not (np.isfinite(a_) and np.isfinite(b_)):
            continue
        fade = float(g_.get("fade_m", 20.0))
        w_ = smoothstep(np.clip(np.minimum(s_map - (a_ - fade), (b_ + fade) - s_map) / fade, 0.0, 1.0))
        if w_.max() <= 0:
            continue
        prof = g_.get("profile")
        prof = np.asarray(prof, float) if prof else None
        rise, hold = float(g_.get("rise_m", 0.3)), float(g_.get("hold_m", 10.0))
        if prof is not None:                    # past the profile's last point the cap carries on from it
            rise, hold = float(prof[-1, 1]), max(hold, float(prof[-1, 0]))
        rows.append((w_, str(g_.get("side", "B")), rise, hold, float(g_.get("slope", 0.2)), prof))
    if not rows:
        return None

    def apply(ground, ci, beyond, left, zc_ci):
        for w_, sd, rise, hold, slope, prof in rows:
            on = np.ones_like(ground, bool) if sd == "B" else (left if sd == "L" else ~left)
            wt = np.where(on, w_[ci], 0.0)
            cap = zc_ci + rise + slope * np.clip(beyond - hold, 0.0, None)
            ground = ground - wt * np.clip(ground - cap, 0.0, None)
        return ground

    def profile(Z, ci, beyond, left, zc_ci):
        """A drawn cross-section (a ditch at the kerb, a bank rising from it): the finished surface is SET to the
        profile, raised or lowered, after its first point and up to its last (metres beyond the edge, metres above the
        road plane carried sideways). Applied after the road-to-terrain blend, which would flatten it near the road."""
        for w_, sd, rise, hold, slope, prof in rows:
            if prof is None:
                continue
            on = np.ones_like(Z, bool) if sd == "B" else (left if sd == "L" else ~left)
            inn = on & (beyond > prof[0, 0]) & (beyond <= prof[-1, 0])
            tgt = zc_ci + np.interp(beyond, prof[:, 0], prof[:, 1])
            Z = Z + np.where(inn, w_[ci], 0.0) * (tgt - Z)
        return Z
    apply.profile = profile
    return apply


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ----------------------------------------------------------------------------- build
def track_settings(root: Path) -> dict:
    """config/track.yaml: settings that are not shape (Real Road, timing points and so on)."""
    path = root / "config/track.yaml"
    return yaml.safe_load(path.read_text()) if path.exists() else {}


def wear_zone(s_map, step, scn, track, root: Path):
    """True per station where the road wears the PATCHED overlay (config/track.yaml wear_layer; Chris, 12 Dec:
    approved wear-layer proposal): built-up stretches, road_age.seal_zones_m and the dated stretches of
    data/road_resurfaced.csv in wear_layer.states. Elsewhere the road wears the plain overlay."""
    from scipy.ndimage import binary_closing, binary_dilation, binary_opening
    c = track.get("wear_layer") or {}
    s_map = np.asarray(s_map, float)
    z = np.zeros(len(s_map), bool)
    if not c.get("enabled", False):
        return z
    pa_ = getattr(scn, "pav_area_road", getattr(scn, "pav_area", None)) if scn is not None else None   # T-011 part 3
    if c.get("villages", True) and pa_ is not None and len(pa_) == len(z):
        vil = np.asarray(pa_).any(axis=1)
        forms = set(c.get("built_forms") or [])
        sty = root / "data/scenery_style.csv"
        if forms and sty.exists():                       # only inside the stretches the film calls built-up
            inside = np.zeros(len(z), bool)
            for r in csv.DictReader(sty.open(encoding="utf-8")):
                if (r.get("built_form") or "").strip() in forms:
                    inside |= (s_map >= float(r["station_from_m"])) & (s_map < float(r["station_to_m"]))
            vil &= inside
        z |= vil
    if c.get("seal_zones", True):
        for a_, b_, *_ in (track.get("road_age") or {}).get("seal_zones_m") or []:
            z |= (s_map >= a_) & (s_map <= b_)
    states = set(c.get("states") or [])
    path = root / "data/road_resurfaced.csv"
    if states and path.exists():
        for r in csv.DictReader(path.open(encoding="utf-8")):
            if r.get("state") in states:
                z |= (s_map >= float(r["from_m"])) & (s_map <= float(r["to_m"]))
    n_ = max(1, int(round(float(c.get("pad_m", 0)) / step)))
    m_ = max(1, int(round(float(c.get("min_run_m", 0)) / step)))
    z = binary_closing(z, np.ones(2 * n_ + 1)) | z
    z = binary_opening(z, np.ones(m_))
    z = binary_dilation(z, np.ones(2 * n_ + 1))
    # plain gaps under close_gap_m between two patched runs are patched too (review-v16u 2.1: 14-96 m gaps at 1.5,
    # 1.8, 4.2 and 6.7 km): each change of overlay splits the road into one more piece per material (objects)
    g_ = int(round(float(c.get("close_gap_m", 0)) / step))
    if g_ > 1:
        z = binary_closing(z, np.ones(g_ + 1)) | z
    return z


def shaded_road(pe, pn, le, ln, half, step, canopy: Path, c: dict):
    """True where trees stand over the road: the canopy-height raster is at least canopy_min_m over
    enough of the road's width and length. Those stretches get their own surface (slower to lose
    the damp), see config/track.yaml real_road.shaded."""
    import rasterio
    with rasterio.open(canopy) as ds:
        H, T = ds.read(1), ds.transform
    cover = np.zeros(len(pe))
    offs = (-0.8, -0.4, 0.0, 0.4, 0.8)
    for o in offs:
        e, n = pe + le * half * o, pn + ln * half * o
        col = np.clip(((e - T.c) / T.a).astype(int), 0, H.shape[1] - 1)
        row = np.clip(((T.f - n) / -T.e).astype(int), 0, H.shape[0] - 1)
        cover += H[row, col] >= c.get("canopy_min_m", 6.0)
    cover /= len(offs)
    win = max(1, int(round(c.get("window_m", 60) / step)))
    cover = np.convolve(cover, np.ones(win) / win, mode="same")
    shaded = cover >= c.get("cover_fraction", 0.5)
    need = int(round(c.get("min_run_m", 80) / step))        # drop short runs
    edges = np.flatnonzero(np.diff(np.r_[0, shaded.astype(int), 0]))
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a < need:
            shaded[a:b] = False
    return shaded


def nearest_station(lat, lon, st, pe, pn):
    """Station of the point on the course nearest to a place given by latitude and longitude."""
    e, n = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True).transform(lon, lat)
    d = np.hypot(pe - e, pn - n)
    i = int(np.argmin(d))
    return float(st[i]), float(d[i])


def git_provenance(root: Path) -> dict:
    """The commit the build is made from, and whether the tree had uncommitted changes to tracked files (review-v0.20.0:
    a backup could not be tied to its commit). Read when the build starts; None when git is not there."""
    import subprocess

    def git(*a):
        try:
            r = subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, timeout=30)
            return r.stdout.strip() if r.returncode == 0 else None
        except (OSError, subprocess.SubprocessError):
            return None
    commit = git("rev-parse", "HEAD")
    status = git("status", "--porcelain", "--untracked-files=no")
    return {"git_commit": commit, "git_branch": git("rev-parse", "--abbrev-ref", "HEAD"),
            "git_dirty": None if status is None else bool(status)}


def build(section_name: str, config=None, profile_only=False):
    """profile_only: stop once the road and corridor heights are known and return them (measurements, no files)."""
    from project import read
    cfg, root, work = read(config)
    sec = cfg["sections"][section_name]
    import rough_verges                         # scenery.rough_verges_survey: the film survey's rough-grass stretches
    rough_verges.expand(cfg, work)
    if not profile_only:
        # fail fast (review-v0.20.0): every collidable material the generator tables can draw has a surface, checked
        # here in seconds rather than by rf2_files.py at the scene write; scenery.Layer.mesh guards the rest as it goes
        import surface_check
        problems = surface_check.check_tables(root)
        if problems:
            sys.exit("\n".join(problems) + f"\nsurface check: {len(problems)} collidable material(s) without a surface")
    provenance = {} if profile_only else git_provenance(root)
    road, rib, far = cfg["road"], cfg["corridor"], cfg["far_terrain"]
    # road.reroutes (T-037): only the enabled entries whose scenery switch is on; later code reads road["reroutes"]
    road = cfg["road"] = {**road, "reroutes": active_reroutes(cfg)}
    out = work / "build" / section_name
    out.mkdir(parents=True, exist_ok=True)

    s_all, e_all, n_all, cls_all = load_centreline(work / "data/course_centreline.csv")
    reverse = bool(sec.get("reverse", False))   # same road, driven the other way (point-to-point layouts)
    if reverse:
        s_all, e_all, n_all = s_all[-1] - s_all[::-1], e_all[::-1], n_all[::-1]
        cls_all = np.r_[cls_all[::-1][1:], cls_all[:1]]  # class belongs to the segment ending at each row
    # Negative start/end count back from the end of the traced line (used to trim a point-to-point).
    closed = bool(sec.get("closed", False))    # the whole course as one loop
    if closed:
        st, s_map, pe, pn, te, tn, pad, lap = resample_closed(
            s_all, e_all, n_all, road["station_step_m"], road["centreline_tolerance_m"], road.get("min_radius_m"),
            kinks=road.get("smooth_kinks"), reroutes=road.get("reroutes"))
        s0, s1 = 0.0, lap
        s_map = s_map % s_all[-1]
    else:
        s0, s1 = sec["start_km"] * 1000.0, sec["end_km"] * 1000.0
        s0, s1 = (s0 if s0 >= 0 else s_all[-1] + s0), (s1 if s1 >= 0 else s_all[-1] + s1)
        st, pe, pn, te, tn = resample(s_all, e_all, n_all, s0, s1, road["station_step_m"],
                                      road["centreline_tolerance_m"], road.get("min_radius_m"),
                                      kinks=None if reverse else road.get("smooth_kinks"),
                                      reroutes=None if reverse else road.get("reroutes"))
        s_map, pad, lap = st, 0, None
    step = float(st[1] - st[0])
    nst = len(st)
    core = slice(pad, nst - pad)               # rows that are written; the rest is the lap wrapped round
    le, ln = -tn, te  # unit vector pointing left of travel
    width = road_width(s_map, s_all, cls_all, road)
    # Files logged against an earlier trace of the course are moved onto this one (see restation.py).
    from restation import reference
    to_new = reference(cfg, root, work)
    if closed:
        w_core, n_widths = measured_width(s_map[core][:-1], width[core][:-1], road, work / "data/road_width.csv",
                                          to_new, s_all[-1])
        width = w_core[(np.arange(nst) - pad) % len(w_core)]
    else:
        width, n_widths = measured_width(s_map, width, road, work / "data/road_width.csv", to_new)
    # Road islands (road.islands): the edge on the island's side pulled in clear of its kerb, the far edge kept.
    # The centre moves sideways by isl_shift; tangents (te, tn) and stations stay those of the line before.
    islands_built = []
    pe0, pn0, width0 = pe, pn, width        # the road before: heights, speeds, shade and the map offsets keep to it
    isl_pull, isl_shift = road_islands(road, root, pe, pn, te, tn, width, st, islands_built)
    # the edge each island pulled in, per side (0 left, 1 right): the scenery's survey edges stand behind the road's own
    # edge there, not the island's kerb (review-v0.31.0: Braddan's wall bent in round the Jubilee Oak island, toothed)
    isl_edge_pull = np.c_[np.where(isl_shift < 0, isl_pull, 0.0), np.where(isl_shift > 0, isl_pull, 0.0)]
    # Road widened on one side (road.widen; Governor's Bridge hairpin, 0.20.0): the other edge stays, the centre moves
    # half the extra width towards the widened side. MAP stations. Heights, speeds and shade keep to the line before.
    wid_add, wid_shift = road_widen(road, s_map, width)
    if wid_add.any():
        width = width + wid_add
        isl_shift = isl_shift + wid_shift
        print(f"road widened: up to {wid_add.max():.1f} m over {int((wid_add > 0.01).sum())} rows")
    if isl_pull.any() or wid_add.any():
        width = width - isl_pull
        pe, pn = pe + le * isl_shift, pn + ln * isl_shift
        for r_ in islands_built:
            print(f"road island {r_['name']}: edge pulled in up to {r_['pull_max_m']} m over {r_['rows_changed']} rows "
                  f"(width {r_['width_before_m']} -> {r_['width_after_m']} m)")

    dem = Dem(root / cfg["data"]["dem"], cfg["elevation"]["dem_smooth_px"], cfg["elevation"].get("ground_opening_px", 0),
              cfg["elevation"].get("dem_order", 1))

    # Road height profile: the only place the road's undulation comes from.
    def road_profile():
        z = dem.at(pe0, pn0)
        return gaussian_filter1d(z, cfg["elevation"]["profile_smooth_m"] / road["station_step_m"], mode="nearest")

    def ground_height(e, n):
        return dem.at(e, n)

    zc = road_profile()

    # Logged drives, if any: replace the open-data road profile where drives cover it.
    # (a reroute with rejoin_before_m runs back onto the map line over that distance before to_m: there the two roads
    # are one mouth at one level, and the logged heights stand; Governor's Dip's shape starts from them at 59,850)
    unmeasured = [(a_, b_ - float(r_.get("rejoin_before_m") or 0.0)) for a_, b_, r_ in reroute_spans(road, unmeasured_only=True)]
    delta = np.zeros(nst)
    drive_cover = 0.0
    prof_path = work / "data/road_profile.csv"
    if cfg["elevation"].get("use_drive_profile", True) and prof_path.exists():
        if closed:   # the profile is keyed by map station; look it up on the lap itself, then wrap it
            d_core, drive_cover = drive_delta(prof_path, s_map[core][:-1], zc[core][:-1], cfg["elevation"], None, s_all[-1],
                                              exclude=unmeasured)
            # logged heights carry noise below a few metres; a profile with the measured shape (drives.shape) does not
            sm = cfg["elevation"].get("drive_smooth_shaped_m", 2.0) if profile_is_shaped(prof_path) \
                else cfg["elevation"].get("drive_smooth_m", 0.0)
            if sm:
                d_core = gaussian_filter1d(d_core, sm / road["station_step_m"], mode="wrap")
            delta = d_core[(np.arange(nst) - pad) % len(d_core)]
        else:
            delta, drive_cover = drive_delta(prof_path, s_map, zc, cfg["elevation"], s_all[-1] if reverse else None,
                                             exclude=None if reverse else unmeasured)
        zc = zc + delta

    # Stretches whose logged heights belong to another road (elevation.profile_shapes; Governor's Dip, 0.20.0)
    zc, n_profile_shapes = profile_shapes(zc, s_map, cfg["elevation"].get("profile_shapes"), step)

    # The road a reroute left (road.reroutes measured_road false, T-037: the A18 at the Nook): its own heights, the
    # height model along the map line with the logged heights that belong to it, for a junction layout that draws it
    # (an arm with `heights: map_line`). None without logged heights.
    left_road = None
    if cfg["elevation"].get("use_drive_profile", True) and prof_path.exists() and not reverse:
        left_road = map_line_heights(s_all, e_all, n_all, reroute_spans(road, unmeasured_only=True), dem, cfg, prof_path)

    # Bumps, crests, compressions and jumps from the films and guides, on top of whatever the profile is,
    # each no sharper than the car's speed there allows; then the whole profile is held under a ceiling.
    n_events = 0
    road_surface = np.full(nst, "", dtype=object)
    track = track_settings(root)
    ecfg = cfg["elevation"]
    v_road = road_speed(pe0[core], pn0[core], step, track.get("ai", {}))[(np.arange(nst) - pad) % (nst - 2 * pad)] \
        if closed else road_speed(pe0, pn0, step, track.get("ai", {}))
    events_built = []
    allow_g = np.zeros(nst)
    if ecfg.get("use_road_events", True):
        # elevation.film_jumps: data/film_jumps.csv last, so its rows replace the earlier files' height events at the same
        # corner (Ballaugh Bridge and Ballacrye sized to the Subaru 2011 film, docs/subaru-film-analysis.md)
        event_files = [work / "data/road_events.csv", work / "data/pace_events.csv"]
        if ecfg.get("film_jumps", False):
            event_files.append(work / "data/film_jumps.csv")
        # elevation.measured_events: where the car measured the road, its shape replaces the guessed crests and dips.
        # Only on a profile that has that shape: on any other the guesses are all there is.
        if ecfg.get("measured_events") and profile_is_shaped(prof_path):
            event_files.append(work / ecfg["measured_events"])
        dz_events, road_surface, n_events = road_events(
            s_map, event_files, ecfg, to_new,
            speed=v_road, zc=zc, step=step, report=events_built, allow=allow_g)
        if ecfg.get("event_smooth_m", 0.0):
            dz_events = gaussian_filter1d(dz_events, ecfg["event_smooth_m"] / step)
        zc = zc + dz_events
    n_bump_shapes = 0
    if ecfg.get("measured_bumps") and profile_is_shaped(prof_path):
        dz_bumps, on_bumps, n_bump_shapes = bump_shapes(s_map, work / ecfg["measured_bumps"])
        zc = zc + dz_bumps
        allow_g[on_bumps] = np.inf                           # measured: the speed ceiling has no say over them
    zc, g_before, g_after = limit_vertical_g(zc, v_road, step, ecfg, allow_g)
    if events_built and not profile_only:
        with (out / "road_events_built.csv").open("w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(events_built[0]))
            wr.writeheader()
            wr.writerows(sorted(events_built, key=lambda r_: r_["map_station_m"]))
    worst_g = []
    ga = np.abs(g_after[core])
    for _ in range(10):                                     # the ten sharpest places left, 200 m apart
        i_ = int(np.argmax(ga))
        worst_g.append({"station_m": round(float(st[core][i_] - st[core][0])), "vertical_g": round(float(g_after[core][i_]), 2),
                        "speed_kph": round(float(v_road[core][i_] * 3.6))})
        ga[max(0, i_ - int(200 / step)):i_ + int(200 / step)] = 0.0

    # Road under trees: its own surface, so it can be given less grip in the wet (config/track.yaml).
    shade_cfg = track.get("real_road", {}).get("shaded", {})
    canopy_path = root / "data/raw/canopy_height.tif"
    shaded_m = 0.0
    if shade_cfg.get("enabled") and canopy_path.exists():
        shaded = shaded_road(pe0, pn0, -tn, te, width0 / 2.0, road["station_step_m"], canopy_path, shade_cfg)
        both = shaded & (road_surface == "tarmac_bumpy")   # bumpy and under trees: a surface with both
        road_surface[both] = "tarmac_bshade"
        shaded &= road_surface == ""                       # any other stretch named by a road event keeps that surface
        road_surface[shaded] = "tarmac_shaded"
        shaded |= both
        shaded_m = float(shaded[core].sum() * road["station_step_m"])

    # Braking zones: rubber laid down by braking (pipeline/road_age.py) - a little more grip in the dry,
    # less in the wet. Only on otherwise plain road.
    age_cfg = track.get("road_age") or {}
    if age_cfg.get("enabled", True):
        import road_age
        rub = road_age.rubbered_mask(v_road, road["station_step_m"], age_cfg, s_map) & (road_surface == "")
        road_surface[rub] = "tarmac_rubbered"

    # Curvature check: the corridor ribbon folds over itself inside bends tighter than its width.
    heading = np.unwrap(np.arctan2(tn, te))
    curv = np.abs(np.gradient(heading, st))
    min_radius = 1.0 / max(curv.max(), 1e-9)

    # Local origin: middle of the section, so coordinates stay small (float precision). For the full lap
    # this is the middle of the course's bounding box, which keeps every point within about 10 km.
    if closed:
        e0, n0 = float((pe.min() + pe.max()) / 2), float((pn.min() + pn.max()) / 2)
        z0 = float(round(zc[core].min()))
    else:
        e0, n0, z0 = float(pe.mean()), float(pn.mean()), float(zc.mean())
    import fieldtint                                   # field by field vertex colour (vcol.colours) needs the world place
    fieldtint.ORIGIN[0] = (e0, n0)
    # scenery.rough_verges_survey.lush: the lush rough stretches' ground tint by place (vcol.colours reads it)
    rough_verges.set_zones(cfg, pe, pn, te, tn, s_map, (e0, n0), to_new)
    import moor_verge                                  # T-127: scenery.mountain_verges (vcol.colours reads it)
    moor_verge.configure(cfg)
    _ft_r = float(cfg.get("far_terrain", {}).get("max_distance_m", 1500.0)) + 200.0
    fieldtint.BOX[0] = (float(pe.min()) - _ft_r, float(pn.min()) - _ft_r, float(pe.max()) + _ft_r, float(pn.max()) + _ft_r)

    # ---- cross-section offsets, far right (-) to far left (+); the road part scales with the width
    half = width / 2.0                                         # per station
    unit = np.linspace(-1.0, 1.0, road["lateral_quads"] + 1)
    side = np.array(rib["offsets_m"], dtype=float)  # distances beyond the road edge
    ns = len(side)
    ncols = 2 * ns + len(unit)
    c_road0 = ns                           # first road column
    c_road1 = c_road0 + len(unit) - 1      # last road column

    # ---- pit lane: a flat strip beside the road (left unless pit.side is "right"), so the game has a pit
    pit = sec.get("pit")
    pit_left = not pit or pit.get("side", "left") == "left"
    pit_shift = np.zeros(nst)
    if pit:
        ps, pl, tp = s0 + pit["start_m"], pit["length_m"], pit["taper_m"]
        rel = (st - ps) % lap if closed else st - ps     # on a lap the pit may straddle the start line
        import aiw
        pit_shift = aiw.pit_strip_width(pit, rel)        # pit.exit_lane: one narrow lane past the pit wall's end

    # ---- heights
    # Inside a bend tighter than the corridor, the ground strip would fold over itself. Squeeze the
    # inside of the strip to fit the bend (outside keeps its full width).
    ks = gaussian_filter1d(np.gradient(heading, st), 4.0 / road["station_step_m"], mode="nearest")  # + = turning left
    win = max(3, int(2 * (half.max() + side[-1]) / road["station_step_m"]))
    room_l = 0.8 / np.maximum(maximum_filter1d(np.clip(ks, 0, None), win), 1e-9) - half
    room_r = 0.8 / np.maximum(maximum_filter1d(np.clip(-ks, 0, None), win), 1e-9) - half
    fit_l = np.clip(room_l / side[-1], 0.15, 1.0)
    fit_r = np.clip(room_r / side[-1], 0.15, 1.0)
    # Two legs of the road close together (Ramsey Hairpin: the legs run 25-60 m apart for 150 m either side of
    # the apex, where neither is tightly curved): the 32 m strip of one leg ran across the other, 2-3.5 m above
    # the upper leg's tarmac at 39.38-39.45 km, drawn and solid (accuracy-s4, v16r). Each leg keeps half of the
    # ground between the two road edges.
    two = cKDTree(np.c_[pe, pn]).query_pairs(float(2 * half.max() + 2 * side[-1]), output_type="ndarray")
    if len(two):
        i_, j_ = two[:, 0], two[:, 1]
        along = np.abs(st[i_] - st[j_])
        if closed:
            along = np.minimum(along % lap, lap - along % lap)
        # another leg: well apart along the road and running back the other way (more than 120 degrees round).
        # An ordinary bend also brings rows 70 m apart along the road within reach of each other; the curvature
        # squeeze above deals with those.
        other_leg = (along > 2 * (half.max() + side[-1])) & (te[i_] * te[j_] + tn[i_] * tn[j_] < -0.5)
        i_, j_ = i_[other_leg], j_[other_leg]
        de_, dn_ = pe[j_] - pe[i_], pn[j_] - pn[i_]
        room = np.clip((np.hypot(de_, dn_) - half[i_] - half[j_]) / 2 - 0.5, 0.0, None) / side[-1]
        for a_, b_, sg_ in ((i_, j_, 1.0), (j_, i_, -1.0)):          # b_ lies on which side of a_
            lat_ = (de_ * le[a_] + dn_ * ln[a_]) * sg_
            leg_l, leg_r = np.ones(nst), np.ones(nst)
            np.minimum.at(leg_l, a_[lat_ > 0], room[lat_ > 0])
            np.minimum.at(leg_r, a_[lat_ < 0], room[lat_ < 0])
            fit_l = np.minimum(fit_l, np.clip(leg_l, 0.03, 1.0))
            fit_r = np.minimum(fit_r, np.clip(leg_r, 0.03, 1.0))
    fit_l = np.minimum(fit_l, gaussian_filter1d(fit_l, win / 4, mode="nearest"))
    fit_r = np.minimum(fit_r, gaussian_filter1d(fit_r, win / 4, mode="nearest"))
    h2 = half[:, None]
    side_l, side_r = verge_strip_columns(cfg, side, s_map, to_new)
    # T-011: the films' ground strip (data/ground_strip_survey.csv): where a film shows a pavement, the corridor column at
    # the pavement's edge moves to the film's width (scenery.pavements_film; false = as 0.40.4)
    film_strip_ = None
    if cfg.get("scenery") and (cfg.get("scenery") or {}).get("pavements_film", {}).get("enabled", False):
        import ground_strip
        from scenery import film_edge_cells
        film_strip_ = ground_strip.film_strip(cfg, work, st, film_edge_cells(work / "data/roadside_survey.csv"))
        if film_strip_ is not None:
            # narrow_strips (T-011 part 3): a kerbed strip of 0.6-0.8 m needs the column 0.1 m clear of the 0.5 m one
            ns_ = ((cfg["scenery"]["pavements_film"].get("narrow_strips") or {}).get("enabled", False))
            side_l, side_r = ground_strip.pavement_columns(side_l, side_r, side, film_strip_,
                                                           float((cfg.get("scenery") or {}).get("pavement_width_m", 2.0)),
                                                           min_gap=0.1 if ns_ else 0.2)
    off2 = np.concatenate([-(h2 + side_r[:, ::-1] * fit_r[:, None]), unit * h2, h2 + side_l * fit_l[:, None]], axis=1)
    E = pe[:, None] + le[:, None] * off2
    N = pn[:, None] + ln[:, None] * off2
    crown = -road["crossfall"] * np.abs(off2)           # falls away from the centre line
    # Corners the guides call off-camber: the whole road tilts down towards the outside of the bend,
    # on top of the crown (config/track.yaml camber.overrides; stations on the reference trace).
    tilt = np.zeros(nst)
    cam = track.get("camber", {})
    cam_rows = list(cam.get("overrides", []))
    for p_ in (work / "data/road_events.csv", work / "data/pace_events.csv"):     # film rows marked adverse_camber
        if p_.exists() and cam:
            cam_rows += [{"from_m": float(r_["station_from_m"]), "to_m": float(r_["station_to_m"]),
                          "corner": r_["corner"]}
                         for r_ in csv.DictReader(p_.open()) if r_["event"] == "adverse_camber"]
    if cam.get("guide_rows", "all") != "all":            # only the named rows, which a measurement supports
        cam_rows = [c_ for c_ in cam_rows if c_.get("corner") in (cam["guide_rows"] or [])]
    guide_on = np.zeros(nst)                             # 0..1: where a guide row acts (the banking rule stays off it)
    for c_ in cam_rows:
        a_, b_ = c_["from_m"], c_["to_m"]
        if to_new is not None:
            a_, b_ = float(to_new(a_)[0]), float(to_new(b_)[0])
        if not (np.isfinite(a_) and np.isfinite(b_)):
            continue
        fade = cam.get("fade_m", 30.0)
        w_ = np.clip(np.minimum(s_map - (a_ - fade), (b_ + fade) - s_map) / fade, 0.0, 1.0)
        tilt = np.maximum(tilt, smoothstep(w_) * c_.get("tilt_pct", cam.get("tilt_pct", 3.0)) / 100.0)
        guide_on = np.maximum(guide_on, smoothstep(w_))
    camber_m = float((tilt[core] > 0.001).sum() * road["station_step_m"])
    tilt = tilt * np.tanh(ks * cam.get("full_tilt_radius_m", 300.0))    # + = left side up (outside of a left-hander down)
    # road.guide_tilt_rate_limit: where the bend under a guide row changes hand, tanh(curvature x 300 m) flips the tilt
    # within a few metres (Quarterbridge exit, map 1,964-1,982 m: -2.9 % to +2.5 % in 4 m, 2.25 %/m, about 34 cm of
    # opposite edge lift; review 15 Dec, the same in 0.35.1). Limit the guide tilt itself to the table's rate
    # (camber.banking.table.max_rate_pct_per_m, 0.15 %/m): the crossing becomes a ramp through zero; peaks are only ever
    # cut, never raised. false restores the 0.35.1 flip.
    if road.get("guide_tilt_rate_limit", False) and tilt.any():
        import road_crossfall
        _r = float(((cam.get("banking") or {}).get("table") or {}).get("max_rate_pct_per_m", 0.15)) / 100.0
        tilt = road_crossfall.limit_rate(tilt, _r * float(road["station_step_m"]), False)
    # Crossfall and banking per station (road.crossfall_table; pipeline/road_crossfall.py, data/crossfall.csv): measured,
    # film and guide rows, and a rule for bends without a row, replace the guides' tilt where they act and reduce the
    # crown under banking. The rotation is about the centre line: zc does not move. Off, or nothing acting: as 0.35.1.
    crossfall_on = bool(road.get("crossfall_table", False))
    cross_stats = None
    crown_f = np.full(nst, float(road["crossfall"]))     # crown per station (fraction)
    if crossfall_on:
        import road_crossfall
        sw = {"table": True, "measured": road.get("crossfall_measured", True), "bends": road.get("crossfall_bends", False),
              "film": road.get("crossfall_film", True),
              "guide": road.get("crossfall_guide_rows", True), "rule": road.get("crossfall_rule", False)}
        tpath = work / str(road.get("crossfall_file", "data/crossfall.csv"))
        curv_s = np.gradient(heading, st)                # + = turning left; the rule smooths it itself
        args = (cam.get("banking") or {}, tpath)
        # road.reroutes measured_road false (T-037): the measured rows over the span and its joins are another road's
        cross_other = [(a_ - float(r_.get("join_m", 40.0)), b_ + float(r_.get("join_m", 40.0)))
                       for a_, b_, r_ in reroute_spans(road, unmeasured_only=True)]
        if closed:   # one lap, so every filter and the rate limit wrap round the start line; then the padding again
            per = slice(pad, nst - pad - 1)
            t_c, c_c, cross_stats = road_crossfall.resolve(
                s_map[per], step, curv_s[per], tilt[per], guide_on[per], float(road["crossfall"]), sw, args[0], args[1],
                float(s_all[-1]), True, exclude=cross_other)
            rep = (np.arange(nst) - pad) % len(t_c)
            t_new, c_new = t_c[rep], c_c[rep]
        else:
            t_new, c_new, cross_stats = road_crossfall.resolve(
                s_map, step, curv_s, tilt, guide_on, float(road["crossfall"]), sw, args[0], args[1], None, False,
                exclude=cross_other)
        if (t_new != tilt).any() or (c_new != crown_f).any():
            tilt, crown_f = t_new, c_new
            crown = -crown_f[:, None] * np.abs(off2)
    crown = crown + tilt[:, None] * np.clip(off2, -(h2 + 2.0), h2 + 2.0)
    plane = zc[:, None] + crown                          # road surface extended sideways
    beyond = np.abs(off2) - h2
    shift = np.where((off2 > 0) == pit_left, pit_shift[:, None], 0.0)  # pit strip stays on the road plane
    w = smoothstep((beyond - shift) / rib["blend_m"])
    w = np.where(beyond <= 0, 0.0, w)
    ground = ground_height(E.ravel(), N.ravel()).reshape(nst, ncols)
    # The open elevation model is a surface model: in woods and towns it is the tops of trees and roofs.
    # Beside the road, keep the ground within a bank slope of the road (elevation.max_bank_slope), so the
    # verge does not climb to treetop height.
    bank = cfg["elevation"].get("max_bank_slope")
    # Carry the drive correction into the ground beside the road. Where the open model had the road
    # wrong (treetops, a narrow glen it cannot resolve) the ground next to it is wrong by much the same,
    # so the correction fades out over elevation.drive_ground_fade_m, well beyond the corridor.
    ground_fade = cfg["elevation"].get("drive_ground_fade_m", side[-1])
    delta_ground = gaussian_filter1d(delta, 30.0 / road["station_step_m"], mode="nearest")
    ground = ground + delta_ground[:, None] * (1 - smoothstep(beyond / ground_fade))
    # The bank limit comes after the drive correction, as it does for the far terrain below (v16r). It used to
    # come first: the ground was held within a bank slope of the corrected road and then moved by the whole
    # correction again, so wherever the drives lower the road far below the open model (wooded glens: 24 m at
    # Glen Helen, 15,580 m) the verge fell away from both road edges at once (10.7 m down at 5 m out; Chris,
    # v16q: "the drop off the edge is completely unrealistic in places (Glen Helen)").
    shoulder = float(rib.get("shoulder_m", 0.0))       # the bank slope starts this far beyond the road edge
    if bank:
        lim = bank * np.clip(beyond - shoulder, 0, None) + 0.3
        ground = zc[:, None] + np.clip(ground - zc[:, None], -lim, lim)
    shapes = ground_shapes(rib, s_map, to_new)
    if shapes is not None:
        ci_ = np.repeat(np.arange(nst)[:, None], ncols, axis=1)
        ground = shapes(ground, ci_, beyond, off2 > 0, zc[:, None] + 0 * ground)
    # Junction layouts (T-009, scenery.junction_layouts; pipeline/junction_layouts.py): the ground under and beside a
    # real junction held at the junction's own level. None when the switch is off or no layout lies on this section.
    import junction_layouts
    jl = junction_layouts.for_build(
        cfg, root, pe, pn, le, ln, half, plane[:, c_road1], plane[:, c_road0], s_map,
        lambda e_, n_: ground_height(e_, n_) + delta_ground[cKDTree(np.c_[pe, pn]).query(np.c_[e_, n_])[1]],
        line_heights=left_road)
    if jl is not None:
        ground = jl.level(E, N, ground)
    Z = plane * (1 - w) + (ground - rib["verge_drop_m"] * np.minimum(w * 4, 1.0)) * w
    Z = np.where(beyond <= 0, plane, Z)
    if shapes is not None:
        Zs = shapes.profile(Z, ci_, beyond, off2 > 0, plane)   # from the road plane carried sideways
        over = jl.over_shapes() if jl is not None else None
        if over is not None:
            # T-110 (19 Dec 2026): a drawn bank profile set after the blend must not bury a junction layout's pad: where
            # the profile moved a vertex, the level of each layout with `over_ground_shapes: true` is laid over it again
            # (the Bungalow's forecourt lay under the 0.23 bank of corridor.ground_shapes 49,380-49,600 R and its 25 m
            # fade). Opt-in per layout: every other layout, and every build without one, keeps the profile's Z bit for bit.
            moved = (Zs != Z) & (beyond > 0)
            if moved.any():
                Zs = np.where(moved, over.level(E, N, Zs), Zs)
        Z = Zs

    # ---- closed lap: every filter has now seen the lap as continuous, so drop the wrapped rows. The last
    # row is the first row again; it is set to exactly the first so the loop closes without a crack.
    closure_mm = 0.0
    if closed:
        st, s_map, pe, pn, te, tn, le, ln = (a_[core] for a_ in (st, s_map, pe, pn, te, tn, le, ln))
        pe0, pn0 = pe0[core], pn0[core]      # the line before the islands, trimmed the same (ease_shift needs its length)
        width, half, h2, zc, delta, delta_ground, heading, pit_shift, road_surface = (a_[core] for a_ in (width, half, h2, zc, delta, delta_ground, heading, pit_shift, road_surface))
        tilt, crown_f = tilt[core], crown_f[core]
        if film_strip_ is not None:
            film_strip_ = tuple(a_[core] for a_ in film_strip_)
        off2, E, N, Z, beyond, fit_l, fit_r, room_l, room_r = (a_[core] for a_ in (off2, E, N, Z, beyond, fit_l, fit_r, room_l, room_r))
        nst = len(st)
        closure_mm = 1000 * float(max(np.abs(E[-1] - E[0]).max(), np.abs(N[-1] - N[0]).max(), np.abs(Z[-1] - Z[0]).max()))
        for a_ in (pe, pn, te, tn, le, ln, width, half, h2, zc, off2, E, N, Z, beyond, pit_shift, fit_l, fit_r, tilt, crown_f):
            a_[-1] = a_[0]

    if profile_only:
        return dict(st=st, s_map=s_map, zc=zc, delta=delta, off2=off2, Z=Z, beyond=beyond, half=half, pe=pe, pn=pn,
                    le=le, ln=ln, E=E, N=N, dem=dem, cfg=cfg, road_surface=road_surface, v_road=(v_road[core] if closed else v_road),
                    worst_g=worst_g, events_built=events_built, tilt=tilt, crown=crown_f, crossfall=cross_stats)

    # ---- optional scenery from open map data: pavements change the corridor heights, so it comes first
    import normals
    normals.ON[0] = bool((cfg.get("scenery") or {}).get("smooth_normals", True))
    normals.CARD_ROUND[0] = float((cfg.get("scenery") or {}).get("card_round", 0.45))
    scn = None
    if cfg.get("scenery"):
        from scenery import Scenery
        pit_rows = pit_shift > 0 if pit else None
        import raceday
        raceday.set_switches(cfg.get("scenery") or {})   # T-037: race_day.mouth_fixes entries with a switch
        scn = Scenery(cfg, root, pe, pn, te, tn, half, st, pit_rows)
        scn.junction_layouts = jl                          # T-009: mouths, side roads and furniture it replaces
        scn.island_edge_pull = isl_edge_pull if len(isl_edge_pull) == len(pe) else None
        # T-061 (19 Dec 2026): a junction layout's area with `edges_behind: true` (the Bungalow's left strip) pulls the
        # film survey's edges out behind it, as an island does. None of it: nothing changes (no layout has one = as before)
        lpull_ = jl.edge_pull(pe, pn, le, ln, half) if jl is not None else None
        if lpull_ is not None and lpull_.any():
            scn.island_edge_pull = lpull_ if scn.island_edge_pull is None else np.maximum(scn.island_edge_pull, lpull_)
        scn.road_surface = road_surface                    # per station: the stretches with their own surface (road_age: fresh joints)
        scn.ease_shift = ease_shift(pe0, pn0, le, ln, s_all, e_all, n_all, road, closed, s0, s1, reverse)
        scn.pit_side = 0 if pit_left else 1
        scn.pit_shift = pit_shift                          # the pit strip's width per station (crowds film.busy.start_finish)
        scn.s_map, scn.to_new, scn.work = s_map, to_new, work
        scn.finish_m = float(sec.get("finish_m", 0.0))        # timing line from station 0 (negative: before the lap end)
        scn.markings_cfg = track.get("markings")
        scn.road_islands = road.get("islands") or []           # drawn round their tree (landmarks._tree)
        scn.road_age_cfg = track.get("road_age")
        scn.v_road = v_road[core] if closed else v_road
        if pit and sec.get("grandstand") and not closed:
            # lap stations (the pit wall's -175 m) wrap onto the section; lap_m on a test section that starts at the line
            scn.lap_m = float(sec.get("lap_m", s_all[-1]))
        scn.exit_lane = (pit or {}).get("exit_lane") or {}      # pit.exit_lane: the pit wall, stands and hut end there
        if pit and (closed or sec.get("grandstand")):   # grandstand: true on a test section that ends at the lap end
            scn.add_grandstand(track.get("grandstand"), pit["width_m"])
        scn.film_strip = film_strip_                       # T-011: the films' pavements (None: the map rule alone)
        scn.pavements()
        Z = Z + scn.kerb_raise(off2, h2, side)
        # T-136 (edge lane; scenery.edges_open_t136.level_verge): the verge before a film edge set back from the road held
        # level with it, where the 30 m grid let it fall away. Off: Z unchanged
        Z = scn.level_verges(Z, off2, h2)

    # ---- lighter verges: beyond corridor.coarse_from_m the strip needs a row only every coarse_rows
    # stations. The rows in between are moved onto the straight line between the kept rows, so the fine
    # mesh nearer the road meets the coarse mesh without a gap. Not done beside the pit or in tight bends.
    crows = int(rib.get("coarse_rows", 1)) if rib.get("coarse_from_m") else 1
    coarse_block = np.zeros(0, bool)
    jc = ns
    if crows > 1:
        jc = int(np.searchsorted(side, rib["coarse_from_m"]))
        nb = (nst - 1) // crows
        r0 = np.arange(nb) * crows
        span = r0[:, None] + np.arange(crows + 1)[None, :]
        coarse_block = (pit_shift[span].max(axis=1) == 0) & (fit_l[span].min(axis=1) > 0.999) & (fit_r[span].min(axis=1) > 0.999)
        cols = np.r_[np.arange(0, ns - jc), np.arange(c_road1 + 1 + jc, ncols)]
        b0 = r0[coarse_block]
        for k_ in range(1, crows):
            t_ = k_ / crows
            for A in (E, N, Z):
                A[np.ix_(b0 + k_, cols)] = A[np.ix_(b0, cols)] * (1 - t_) + A[np.ix_(b0 + crows, cols)] * t_

    def verge_faces(rows, fine_cols, coarse_cols):
        """Quads for one side of the corridor: every row near the road, one quad per coarse block beyond."""
        if crows == 1 or not len(coarse_cols):
            both = list(fine_cols) + list(coarse_cols)
            return grid_faces(rows, range(min(both), max(both) + 1), ncols)
        r = np.array(rows)
        blk = r // crows
        ok = (blk < len(coarse_block))
        is_c = np.zeros(len(r), bool)
        is_c[ok] = coarse_block[blk[ok]]
        parts = [grid_faces(r, fine_cols, ncols)]
        if (~is_c).any():
            parts.append(grid_faces(r[~is_c], coarse_cols, ncols))
        starts = r[is_c & (r % crows == 0)]
        if len(starts):
            i_, j_ = np.meshgrid(starts, np.array(coarse_cols), indexing="ij")
            a_ = (i_ * ncols + j_).ravel()
            parts.append(np.stack([a_, a_ + crows * ncols, a_ + crows * ncols + 1, a_ + 1], axis=1))
        return np.concatenate(parts)

    V = np.stack([E - e0, N - n0, Z - z0], axis=2).reshape(-1, 3)
    # UVs in metres (u across, v along); config/materials.yaml scales them per material and per texture
    # layer at export. The race surface gets u = 0..1 across the carriageway instead, so its texture can
    # carry edge grime and wheel tracks wherever the road is narrow or wide.
    # v14: u is measured along the slope (3-D distance across the row), not the horizontal offset, so steep
    # banks and cuttings carry the texture at its true size instead of stretched up the slope (Run 12 stills).
    if cfg["corridor"].get("slope_uv", True):
        across = np.hypot(np.diff(off2, axis=1), np.diff(Z, axis=1))
        u_across = np.concatenate([np.zeros((nst, 1)), np.cumsum(across, axis=1)], axis=1)
    else:
        u_across = off2 - off2[:, :1]
    UV = np.stack([u_across, np.broadcast_to(st[:, None], (nst, ncols))], axis=2).reshape(-1, 2)
    rw = off2[:, c_road1] - off2[:, c_road0]
    UV_road = np.stack([(off2 - off2[:, c_road0:c_road0 + 1]) / np.where(np.abs(rw) > 1e-6, rw, 1.0)[:, None],
                        np.broadcast_to(st[:, None], (nst, ncols))], axis=2).reshape(-1, 2)

    obj = Obj()
    chunk = int(round(road["chunk_m"] / road["station_step_m"]))
    assert chunk % crows == 0, "road.chunk_m must be a whole number of corridor.coarse_rows"
    pit_cols = 0
    if pit:
        pit_cols = int(np.searchsorted(side, pit["width_m"] + 1e-6))  # ribbon columns the strip covers
        if not np.isclose(side[pit_cols - 1], pit["width_m"], atol=0.01):   # review-v16h 4.1: 11.5 gave 9 m of tarmac
            raise SystemExit(f"build_track: pit width_m {pit['width_m']} is not a corridor column "
                             f"({[round(float(x), 2) for x in side]}); the strip would be {side[pit_cols - 1]:.2f} m")
    # Ground (verges and terrain) is shaded as one continuous surface: normals averaged across chunks and materials,
    # hard only where two faces differ by more than this angle (a kerb face, a wall-like cutting).
    ground_crease = float(cfg["corridor"].get("smooth_crease_deg", 50.0))

    # scenery.verge_strips (14 Dec): (from, to in build stations, left?, width m, material) for ground_mats
    vs_cfg_ = (cfg.get("scenery") or {}).get("verge_strips") or {}
    verge_strips_ = []
    if vs_cfg_.get("enabled", False):
        for v_ in vs_cfg_.get("strips") or []:
            if not v_.get("enabled", True):
                continue
            a_, b_ = float(v_["from"]), float(v_["to"])
            if to_new is not None:
                a_, b_ = float(to_new(np.array([a_]))[0]), float(to_new(np.array([b_]))[0])
            for sd_ in (("L", "R") if v_.get("side", "B") == "B" else (v_["side"],)):
                verge_strips_.append((a_, b_, sd_ == "L", float(v_.get("width_m", vs_cfg_.get("width_m", 2.0))),
                                      str(v_.get("material", vs_cfg_.get("material", "verge_stone")))))

    def add_ground(name, default, verts, uvs, faces, beyond_of=None):
        """Add faces, split by ground material when scenery is on."""
        if scn is None or not len(faces):
            obj.add(name, default, verts, uvs, faces, smooth=ground_crease)
            return
        mats = ground_mats(verts, faces, default, beyond_of)
        for m in np.unique(mats):
            sel = mats == m
            obj.add(name if m == default else f"{name}_{m}", m, verts, uvs, faces[sel], smooth=ground_crease)

    def ground_mats(verts, faces, default, beyond_of=None):
        """Ground material of each face (scenery on)."""
        cen = verts[faces].mean(axis=1)
        e_, n_ = cen[:, 0] + e0, cen[:, 1] + n0
        if beyond_of is not None:
            ba, bb, left_side, rows_ = beyond_of(faces)
            mats = scn.face_material(ba, bb, left_side, rows_, default, e_, n_)
        else:
            mats = scn.classify(e_, n_, default)
        # the hill line: unmapped ground above horizon.moor_above_m is moorland, as in the far distance
        moor = float((cfg.get("horizon") or {}).get("moor_above_m", 230.0))
        high = cen[:, 2] + z0 > moor
        if beyond_of is not None:
            high &= np.minimum(np.abs(ba), np.abs(bb)) >= 4.9          # the mown verge by the road stays grass
        moorish = np.isin(mats, ("grass_terrain", "grass_verge"))
        # 12 Dec (look pass): the satellite land cover calls the open Mountain "grass", which was drawn as green
        # field: every verge and a third of the terrain between Guthrie's and Kate's (the 2023 onboard has pale moor
        # grass and heather to the road's edge). Above the moor line "field" is moor too, unless the map has an
        # enclosed meadow or farmland there (scenery.in_pasture).
        # It keeps the way it drove: `moor_grass` is the moor's look on the grass surface (config/surfaces.yaml);
        # `scrub` (rough grass) stays where it was. The 5 m beside the road becomes `moor_verge`, the same turf
        # greener and without heather.
        out_ = np.where(high & moorish, "scrub", mats)
        import hedges_r2
        lv_ = hedges_r2.part(cfg["scenery"], "lowland_verge")
        if lv_ is not None and beyond_of is not None:
            # hedges round 2 (T-058, scenery.hedges_r2.lowland_verge): below the moor line the land cover's scrub (ESA
            # shrub, mapped heath) reached the road edge and drew the verge in the moor's ochre mosaic (render 18,470 m,
            # both sides; the 2023 and 2022 films show green mown grass there). The faces within within_m of the road
            # edge are the grass verge, as the Mountain's verge already is (moor_verge). Look and drive (rough grass ->
            # grass) of that strip only. false = as round 1.
            low_ = cen[:, 2] + z0 <= moor
            near_v = np.minimum(np.abs(ba), np.abs(bb)) < float(lv_["within_m"])
            out_ = np.where((out_ == "scrub") & low_ & near_v, "grass_verge", out_)
        if cfg["scenery"].get("moor_look", True):
            hi_all = cen[:, 2] + z0 > moor
            fld = hi_all & np.isin(mats, ("field", "grass_verge"))
            if fld.any():
                fld[fld] = ~scn.in_pasture(e_[fld], n_[fld])
                near_ = np.minimum(np.abs(ba), np.abs(bb)) < 4.9 if beyond_of is not None else np.zeros(len(mats), bool)
                out_ = np.where(fld & near_, "moor_verge", out_)
                import moor_verge                      # T-134 scenery.mountain_verge_material: the Mountain's own
                out_ = moor_verge.own_material(out_, fld & near_, e_, n_)
                out_ = np.where(fld & ~near_ & (mats == "field"), "moor_grass", out_)
        if beyond_of is not None and verge_strips_:
            # gravel and stone verge strips where the films show them (scenery.verge_strips, 14 Dec): the verge faces
            # within width_m of the edge at those stations take the strip's material (not kerbs, pavements or mouths)
            srow_ = s_map[np.minimum(rows_, len(s_map) - 1)]
            hi_ = np.maximum(np.abs(ba), np.abs(bb))
            for a_, b_, lft_, wd_, mt_ in verge_strips_:
                if lft_ != bool(left_side):
                    continue
                sel_ = (srow_ >= a_) & (srow_ <= b_) & (hi_ <= wd_ + 1e-6) & \
                    ~np.isin(mats, ("kerb", "pavement", "road_mouth", "road_side", "carpark", "hardstanding"))
                out_ = np.where(sel_, mt_, out_)
        # T-064 (materials.yaml rough_grazing): straw moor ground the map calls field below the moor line -> moor_grass
        import moortint
        out_ = moortint.rough_ground(e_, n_, mats, out_,
                                     np.minimum(np.abs(ba), np.abs(bb)) if beyond_of is not None else None)
        return out_

    beyond_flat = beyond.ravel()

    def beyond_right(faces):
        return beyond_flat[faces[:, 0]], beyond_flat[faces[:, 3]], False, faces[:, 0] // ncols

    def beyond_left(faces):
        return beyond_flat[faces[:, 0]], beyond_flat[faces[:, 3]], True, faces[:, 0] // ncols

    # Full lap: objects are grouped into sectors, one OBJ file each, so no single file is unmanageable.
    sector_chunks = None
    if closed and cfg.get("output", {}).get("sector_km"):
        sector_chunks = max(1, int(round(cfg["output"]["sector_km"] * 1000 / road["chunk_m"])))
    group_of = (lambda k_: f"s{k_ // sector_chunks + 1:02d}") if sector_chunks else (lambda k_: "")
    nchunks = len(range(0, nst - 1, chunk))

    # Wear layer: in the patched zones every road surface that has a *_patched twin in config/materials.yaml
    # wears it (same grip; only the 512 m overlay differs). road_surface itself is left as it is (road_age reads it).
    mats_cfg = yaml.safe_load((root / "config/materials.yaml").read_text()).get("materials", {})
    patched = wear_zone(s_map, road["station_step_m"], scn, track, root)
    road_mat = road_surface.copy()
    for i_ in np.flatnonzero(patched[:nst]):
        twin = f"{road_surface[i_] or 'road_asphalt'}_patched"
        if twin in mats_cfg:
            road_mat[i_] = twin
    stats_wear = {"patched_m": round(float(patched[:nst - 1].sum() * road["station_step_m"])),
                  "by_surface_m": {k_: round(float((road_mat[:nst - 1] == k_).sum() * road["station_step_m"]))
                                   for k_ in sorted(set(road_mat[:nst - 1]))}}
    print(f"Wear layer: patched overlay on {stats_wear['patched_m']} m; {stats_wear['by_surface_m']}", flush=True)

    for k, r0 in enumerate(range(0, nst - 1, chunk)):
        obj.group = group_of(k)
        rows = range(r0, min(r0 + chunk, nst - 1))
        road_faces = grid_faces(rows, range(c_road0, c_road1), ncols)
        kind_ = road_mat[road_faces[:, 0] // ncols]             # stretches with their own grip settings or wear
        for m_ in sorted(set(kind_)):
            # rF2 instance names stop at 31 characters: the wear twins are named "<surface without tarmac_/road_>_wp"
            nm_ = m_[:-len("_patched")].replace("tarmac_", "").replace("road_", "") + "_wp" if m_.endswith("_patched") else m_
            obj.add(f"RaceSurface_{k + 1:03d}" + (f"_{nm_}" if m_ else ""), m_ or "road_asphalt", V, UV_road, road_faces[kind_ == m_])
        right = verge_faces(rows, range(max(ns - 1 - jc, 0), c_road0), range(0, max(ns - 1 - jc, 0)))
        left = verge_faces(rows, range(c_road1, min(c_road1 + 1 + jc, ncols - 1)), range(min(c_road1 + 1 + jc, ncols - 1), ncols - 1))
        if pit:
            ps_ = left if pit_left else right
            col = (ps_[:, 0] % ncols) - c_road1 if pit_left else (c_road0 - 1) - (ps_[:, 0] % ncols)
            row = ps_[:, 0] // ncols
            in_pit = (col < pit_cols) & (pit_shift[row] > 0) & (pit_shift[np.minimum(row + 1, nst - 1)] > 0)
            xl_ = pit.get("exit_lane") or {}
            narrow = np.zeros(len(in_pit), bool)
            if xl_.get("enabled", False):
                # pit.exit_lane: where the strip has narrowed, only the columns out to the first one past its width are
                # pit surface (the corridor has columns at 2, 5 and 9 m: a 4 m lane draws 5 m, the wall stands on the
                # last metre); beyond, verge as anywhere. In the exit lane's own material (the film's grey lane)
                wr = np.maximum(pit_shift[row], pit_shift[np.minimum(row + 1, nst - 1)])
                kc = np.minimum(np.searchsorted(side, wr - 1e-6) + 1, pit_cols)
                rel_ = (st[row] - (s0 + pit["start_m"])) % lap if closed else st[row] - (s0 + pit["start_m"])
                past = rel_ >= float(xl_["from_m"]) - float(pit["start_m"])        # the exit only; the entry taper as before
                narrow = in_pit & past & (wr < pit["width_m"] - 1e-6)
                in_pit &= (col < kc) | ~past
                narrow &= in_pit
            if (in_pit & ~narrow).any():
                obj.add(f"PitLane_{k + 1:03d}", "road_pitlane", V, UV, ps_[in_pit & ~narrow])
            if narrow.any():
                obj.add(f"PitLane_{k + 1:03d}_exit", str(xl_.get("material", "road_pitlane")), V, UV, ps_[narrow])
            if pit_left:
                left = ps_[~in_pit]
            else:
                right = ps_[~in_pit]
        add_ground(f"VergeR_{k + 1:03d}", "grass_verge", V, UV, right, beyond_right)
        add_ground(f"VergeL_{k + 1:03d}", "grass_verge", V, UV, left, beyond_left)

    # ---- collision verges (collision.mesh in config/track.yaml): what the car drives on beside the road
    # is a second, lighter mesh that is not drawn. It follows the drawn verge to within verge_tol_m near
    # the road and verge_far_tol_m further out, keeps every row at the road edge (so it meets the road
    # without a crack) and changes material exactly where the drawn verge does. rf2_files.py then takes
    # the collision off the drawn verge of the same chunk. Chunks with the pit lane keep the drawn mesh.
    colc = {"mesh": True, "verge_tol_m": 0.02, "verge_far_tol_m": 0.10, "verge_span_m": 12.0, "verge_far_span_m": 30.0,
            "verge_inner_m": 2.0, **(track.get("collision") or {})}
    coll_verge = {"triangles": 0, "drawn_triangles": 0, "chunks": 0}
    if colc["mesh"] and scn is not None:
        n_in = 1 + int(np.searchsorted(side, float(colc["verge_inner_m"]), side="right"))
        starts = np.arange(0, nst - 1, chunk)
        active = np.array([pit_shift[r0:min(r0 + chunk, nst - 1) + 1].max() == 0 for r0 in starts])
        Pg = np.stack([E, N, Z], axis=2)
        for name_side, cols_out, beyond_of in (("R", np.arange(c_road0, -1, -1), beyond_right),
                                               ("L", np.arange(c_road1, ncols), beyond_left)):
            lo = int(cols_out.min())
            fine = grid_faces(range(nst - 1), range(lo, lo + len(cols_out) - 1), ncols)
            M = ground_mats(V, fine, "grass_verge", beyond_of).reshape(nst - 1, len(cols_out) - 1)
            fcol = np.minimum(cols_out[:-1], cols_out[1:]) - lo       # fine-face column of each outward strip
            M = M[:, fcol]                                            # [row, outward strip]
            must = np.zeros(nst, bool)
            must[starts] = True
            must[-1] = True
            must[1:-1] |= (M[1:] != M[:-1]).any(axis=1)
            P = Pg[:, cols_out]
            rows_far = keep_rows(P[:, n_in:], float(colc["verge_far_tol_m"]), int(colc["verge_far_span_m"] / road["station_step_m"]), must)
            must_in = must.copy()
            must_in[rows_far] = True
            rows_in = keep_rows(P[:, 1:n_in], float(colc["verge_tol_m"]), int(colc["verge_span_m"] / road["station_step_m"]), must_in)
            tris, trow, tstrip = [], [], []

            def quads(rows_, q0, q1):
                """Quads between the kept rows, for outward strips q0..q1-1."""
                a_, b_ = rows_[:-1], rows_[1:]
                for q in range(q0, q1):
                    c0, c1 = cols_out[q], cols_out[q + 1]
                    v00, v10, v11, v01 = a_ * ncols + c0, b_ * ncols + c0, b_ * ncols + c1, a_ * ncols + c1
                    tris.extend([np.stack([v00, v10, v11], axis=1), np.stack([v00, v11, v01], axis=1)])
                    trow.extend([a_, a_])
                    tstrip.extend([np.full(len(a_), q)] * 2)

            def fan(dense, sparse, q):
                """Strip q between a column with rows `dense` and the next one out with rows `sparse` (a
                subset): every dense edge is kept, so the two meet exactly."""
                c0, c1 = cols_out[q], cols_out[q + 1]
                pos = np.searchsorted(dense, sparse)
                for k_ in range(len(sparse) - 1):
                    d_ = dense[pos[k_]:pos[k_ + 1] + 1]
                    h_ = (len(d_) - 1 + 1) // 2
                    s0, s1 = sparse[k_] * ncols + c1, sparse[k_ + 1] * ncols + c1
                    apex = np.where(np.arange(len(d_) - 1) < h_, s0, s1)
                    t_ = np.stack([d_[:-1] * ncols + c0, d_[1:] * ncols + c0, apex], axis=1)
                    t_ = np.vstack([t_, [[d_[h_] * ncols + c0, s1, s0]]])
                    tris.append(t_)
                    trow.append(np.full(len(t_), sparse[k_]))
                    tstrip.append(np.full(len(t_), q))

            fan(np.arange(nst), rows_in, 0)
            quads(rows_in, 1, n_in - 1)
            if len(cols_out) > n_in:
                fan(rows_in, rows_far, n_in - 1)
                quads(rows_far, n_in, len(cols_out) - 1)
            T = np.concatenate(tris)
            trow, tstrip = np.concatenate(trow), np.concatenate(tstrip)
            nz = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])[:, 2]
            T[nz < 0] = T[nz < 0][:, ::-1]
            ok = active[np.minimum(trow // chunk, len(active) - 1)] & (np.abs(nz) > 1e-9)
            T, trow, tstrip = T[ok], trow[ok], tstrip[ok]
            tmat = M[np.minimum(trow, nst - 2), tstrip]
            for k in np.unique(trow // chunk):
                obj.group = group_of(int(k))
                in_k = trow // chunk == k
                for m in np.unique(tmat[in_k]):
                    obj.add(f"CollVerge{name_side}_{k + 1:03d}" + ("" if m == "grass_verge" else f"_{m}"), m, V, UV, T[in_k & (tmat == m)])
            coll_verge["triangles"] += int(len(T))
        coll_verge["chunks"] = int(active.sum())
        obj.group = ""
        print(f"collision verges: {coll_verge['triangles']:,} triangles in {coll_verge['chunks']} of {len(active)} chunks "
              f"(tolerance {colc['verge_tol_m']} m near, {colc['verge_far_tol_m']} m far)")

    # ---- far terrain: grid from the elevation model, with the road corridor cut out. Coarse cells
    # (far_terrain.grid_m) are subdivided to near_grid_m within near_m of the road, so the ground beside the
    # corridor follows the corridor edge instead of a 30 m facet. Coarse cell edges stay straight lines
    # (their mid nodes are interpolated), so the two resolutions meet without cracks.
    g = far["grid_m"]
    f = max(1, int(round(g / far.get("near_grid_m", g))))
    gs = g / f
    xs = np.arange(pe.min() - far["margin_m"], pe.max() + far["margin_m"] + g, g)
    ys = np.arange(pn.min() - far["margin_m"], pn.max() + far["margin_m"] + g, g)
    nx_, ny_ = len(xs) - 1, len(ys) - 1
    xf, yf = xs[0] + np.arange(nx_ * f + 1) * gs, ys[0] + np.arange(ny_ * f + 1) * gs
    nxf, nyf = len(xf), len(yf)
    GX, GY = np.meshgrid(xf, yf, indexing="ij")
    GZ = ground_height(GX.ravel(), GY.ravel())
    d, ci = cKDTree(np.c_[pe, pn]).query(np.c_[GX.ravel(), GY.ravel()])
    edge = float(half.max()) + side[-1]
    # Corridor edge on the grid point's own side of the road (it is squeezed inside tight bends).
    left_side = (GX.ravel() - pe[ci]) * le[ci] + (GY.ravel() - pn[ci]) * ln[ci] > 0
    local_edge = np.abs(np.where(left_side, off2[ci, -1], off2[ci, 0]))
    GZ = GZ + delta_ground[ci] * (1 - smoothstep((d - half[ci]) / ground_fade))   # same correction as the corridor
    if bank:  # same bank limit as the corridor, so the two meet at the corridor edge
        lim = bank * np.clip(d - half[ci] - shoulder, 0, None) + 0.3
        GZ = zc[ci] + np.clip(GZ - zc[ci], -lim, lim)
    shapes = ground_shapes(rib, s_map, to_new)      # again: on a closed lap the rows have been trimmed since
    if shapes is not None:  # the same caps as the corridor, so the two meet at the corridor edge
        GZ = shapes(GZ, ci, d - half[ci], left_side, zc[ci])
    GZ = GZ - far["sink_m"] * (1 - smoothstep((d - local_edge) / (2 * g)))  # tuck under the corridor edge
    if jl is not None:                                  # T-009: the same junction level as the corridor
        GZ = jl.level(GX.ravel(), GY.ravel(), GZ)
    G = GZ.reshape(nxf, nyf)

    cx, cy = np.meshgrid(xs[:-1] + g / 2, ys[:-1] + g / 2, indexing="ij")
    cd, _ = cKDTree(np.c_[pe, pn]).query(np.c_[cx.ravel(), cy.ravel()])
    fine = (cd.reshape(nx_, ny_) < far.get("near_m", 0.0)) if f > 1 else np.zeros((nx_, ny_), bool)
    if f > 1 and far.get("flat_tol_m"):
        # A fine cell whose ground lies within flat_tol_m of its coarse cell's two triangles adds nothing
        # but triangles: draw it coarse, unless it is within always_fine_m of the road (the ground there
        # follows the corridor edge). Crack-free as before: a coarse cell's edges are straightened below.
        I, J = np.where(fine & (cd.reshape(nx_, ny_) >= far.get("always_fine_m", 60.0)))
        a_, b_ = np.meshgrid(np.arange(f + 1), np.arange(f + 1), indexing="ij")
        u_, v_ = a_ / f, b_ / f
        blk = G[(I * f)[:, None, None] + a_, (J * f)[:, None, None] + b_]
        g00, g10, g01, g11 = blk[:, 0, 0, None, None], blk[:, f, 0, None, None], blk[:, 0, f, None, None], blk[:, f, f, None, None]
        flat = np.where(u_ >= v_, g00 + u_ * (g10 - g00) + v_ * (g11 - g10), g00 + v_ * (g01 - g00) + u_ * (g11 - g01))
        dev = np.abs(blk - flat).max(axis=(1, 2))
        demote = dev < far["flat_tol_m"]
        fine[I[demote], J[demote]] = False
        print(f"terrain: {int(demote.sum()):,} of {len(I):,} fine cells beyond {far.get('always_fine_m', 60.0):.0f} m "
              f"drawn coarse (flat within {far['flat_tol_m']} m)")

    def straight_coarse_edges(G):
        if f == 1:
            return G
        I, J = np.where(~fine)
        for k in range(1, f):
            t = k / f
            for (ia, ja, ib, jb, di, dj) in ((0, 0, 1, 0, k, 0), (0, 1, 1, 1, k, f), (0, 0, 0, 1, 0, k), (1, 0, 1, 1, f, k)):
                a_ = G[(I + ia) * f, (J + ja) * f]
                b_ = G[(I + ib) * f, (J + jb) * f]
                G[I * f + di, J * f + dj] = a_ * (1 - t) + b_ * t
        return G

    G = straight_coarse_edges(G)
    # Lower the grid just enough that the triangulated terrain stays below every corridor vertex
    # (0.4 m under the road, 0.15 m under the verge), so it never shows through.
    jp = jl.ground_points() if jl is not None else np.zeros((0, 3))   # T-009: and under every junction pad
    G = lower_terrain(G, xf, yf, np.r_[E.ravel(), jp[:, 0]], np.r_[N.ravel(), jp[:, 1]], np.r_[Z.ravel(), jp[:, 2]],
                      np.r_[np.where((beyond <= 0).ravel(), 0.4, 0.15), np.full(len(jp), 0.2)])
    G = straight_coarse_edges(G)
    GZ = G.ravel()
    gv = np.c_[GX.ravel() - e0, GY.ravel() - n0, GZ - z0]
    guv = np.c_[GX.ravel(), GY.ravel()]          # metres, like the corridor (see UV above)
    node = lambda i_, j_: i_ * nyf + j_  # noqa: E731
    quads = []
    I, J = np.where(fine)
    for a_ in range(f):
        for b_ in range(f):
            i_, j_ = I * f + a_, J * f + b_
            quads.append(np.stack([node(i_, j_), node(i_ + 1, j_), node(i_ + 1, j_ + 1), node(i_, j_ + 1)], 1))
    I, J = np.where(~fine)
    quads.append(np.stack([node(I * f, J * f), node(I * f + f, J * f), node(I * f + f, J * f + f), node(I * f, J * f + f)], 1))
    q = np.concatenate(quads)
    size = np.abs(GX.ravel()[q[:, 2]] - GX.ravel()[q[:, 0]])
    keep = (d[q] > local_edge[q] - size[:, None] * 0.5).any(axis=1)  # drop cells wholly under the corridor
    if far.get("max_distance_m") and closed:
        keep &= (d[q] < far["max_distance_m"]).any(axis=1)             # a lap's bounding box is mostly far from the road
    q = q[keep]
    # Written as explicit triangles (split on the same diagonal Surface.terrain assumes), so objects placed on
    # the terrain by the scenery layer sit exactly on it whatever the importer does with quads.
    tris = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    if closed and far.get("split_m"):
        # one terrain object per split_m of road, each cell going to the stretch of road it is nearest to
        per = max(1, int(round(far["split_m"] / road["chunk_m"])))
        piece = np.minimum(ci[q[:, 0]] // chunk, nchunks - 1) // per
        piece = np.concatenate([piece, piece])
        for g_ in np.unique(piece):
            obj.group = group_of(int(g_) * per)
            add_ground(f"Terrain_{int(g_) + 1:03d}", "grass_terrain", gv, guv, tris[piece == g_])
        # item 2a-1: drawn verges into their terrain piece at write time (corridor.ground_merge; off = as v16u).
        # Never when the terrain collides (collision.terrain), as the drawn verge then would too.
        gmc = {"enabled": False, "verges_into_terrain": True, "max_tris": 16000, **(cfg["corridor"].get("ground_merge") or {})}
        if gmc["enabled"] and gmc["verges_into_terrain"] and not (track.get("collision") or {}).get("terrain"):
            obj.ground_merge = {"per": per, "max_tris": int(gmc["max_tris"])}
    else:
        obj.group = ""
        add_ground("Terrain_Far", "grass_terrain", gv, guv, tris)
    terrain_grid = dict(xf=xf, yf=yf, G=G, f=f, fine=fine, g=g)

    # ---- timing gates: vertical planes across the road, named as the game requires
    # Sized as stock (Loch Drummond's xfinish: a plane about 137 m across, 10 m below to 15 m above the road).
    # Up to v16 ours spanned only the road, 0 to 5 m up, and no car was ever timed (results XML: no
    # point= lines in any Snaefell run; trace: TimeIntoLap -1 after 9 km). Both faces, so a crossing in
    # either direction meets a front face. Pit gates widen only away from the road, so a car on the
    # course never crosses a PITSTOP gate (track.yaml timing.gate).
    _g = track.get("timing", {}).get("gate") or {}   # review-v16d: the grid passed 2.4 m from xpitin
    pit_inset = float(_g.get("pit_inset_m", (track.get("pits") or {}).get("wall_gap_m", 0.0)))
    gcfg = {"below_m": 10.0, "above_m": 15.0, "beyond_m": 30.0, **(track.get("timing", {}).get("gate") or {})}

    def gate(name, station_m, c0, c1, material="gate", out_side=None):
        i = int(np.clip(round((station_m - st[0]) / step), 1, nst - 2))
        a, b = V[i * ncols + c0].copy(), V[i * ncols + c1].copy()
        across = (b - a) / (np.linalg.norm(b - a) + 1e-9)
        ext = float(gcfg["beyond_m"])
        if out_side is None:                 # road gates: both sides
            a, b = a - across * ext, b + across * ext
        elif out_side == "a":                # pit gates: only on the side away from the road, and from the
            a = a - across * ext             # pit wall, not the road edge, so grid cars beside it never cross one
            b = b - across * pit_inset
        else:
            b = b + across * ext
            a = a + across * pit_inset
        lo, hi = np.array([0, 0, -float(gcfg["below_m"])]), np.array([0, 0, float(gcfg["above_m"])])
        obj.add(name, material, np.array([a + lo, b + lo, b + hi, a + hi]),
                np.array([[0, 0], [1, 0], [1, 1], [0, 1]]), np.array([[0, 1, 2, 3], [3, 2, 1, 0]]))

    length = s1 - s0
    obj.group = "gates" if sector_chunks else ""
    fin = sec["finish_m"]
    gate("xfinish", s0 + fin if fin >= 0 else s1 + fin, c_road0, c_road1)
    splits, split_names = [s0 + length / 3, s0 + 2 * length / 3], ["one third", "two thirds"]
    timing = track.get("timing", {})
    if closed and len(timing.get("splits", [])) == 2:        # named places, found on the course by position
        found = []
        for name in timing["splits"]:
            pt = timing["points"][name]
            s_pt, d_pt = nearest_station(pt["lat"], pt["lon"], st[:-1], pe[:-1], pn[:-1])
            if d_pt > 150.0:
                raise SystemExit(f"timing point {name} is {d_pt:.0f} m from the course: check its position")
            found.append(s_pt)
        if not 0 < found[0] < found[1] < length:
            raise SystemExit(f"timing splits {timing['splits']} are not in lap order: {found}")
        splits, split_names = found, list(timing["splits"])
    gate("xsector1", splits[0], c_road0, c_road1)
    gate("xsector2", splits[1], c_road0, c_road1)
    if pit:
        pc0, pc1 = (c_road1, c_road1 + pit_cols) if pit_left else (c_road0 - pit_cols, c_road0)
        wrap = (lambda s_: s_ % lap) if closed else (lambda s_: s_)
        away = "b" if pit_left else "a"      # the pit columns sit beyond c_road1 when the lane is left, below c_road0 when right
        into = float(_g.get("pit_into_lane_m", 0.0))   # into the parallel lane, where the pit wall closes the gap (review-v16e 2-3)
        gate("xpitin", wrap(s0 + pit["start_m"] + pit["taper_m"] + into), pc0, pc1, out_side=away)
        x_out = s0 + pit["start_m"] + pit["length_m"] - pit["taper_m"] - into
        xl_ = pit.get("exit_lane") or {}
        if xl_.get("enabled", False):              # pit.exit_lane: out of the pit while the strip is still full width
            x_out = min(x_out, s0 + float(xl_["from_m"]))
        gate("xpitout", wrap(x_out), pc0, pc1, out_side=away)

    # ---- start lights and pit lights (their own file: track_lights.obj)
    lights = []
    lcfg = track.get("start_lights", {})
    if lcfg.get("enabled", True) and closed:
        def frame(station_m):
            i = int(np.clip(round((station_m % lap - st[0]) / step), 1, nst - 2))
            c = np.array([pe[i] - e0, pn[i] - n0, zc[i] - z0])
            return c, np.array([te[i], tn[i], 0.0]), np.array([le[i], ln[i], 0.0]), float(half[i])
        up = np.array([0.0, 0.0, 1.0])
        c, fwd, lft, hw = frame(s0 + sec["finish_m"] + lcfg.get("after_line_m", 6.0))
        hgt, post = lcfg.get("height_m", 6.0), 0.15
        gl, gr = hw + lcfg.get("post_beyond_edge_m", 1.0), hw + lcfg.get("post_beyond_edge_m", 1.0)
        gantry = [box_quads(c + lft * gl + up * hgt / 2, fwd * post, lft * post, up * hgt / 2),
                  box_quads(c - lft * gr + up * hgt / 2, fwd * post, lft * post, up * hgt / 2),
                  box_quads(c + lft * (gl - gr) / 2 + up * hgt, fwd * post, lft * (gl + gr) / 2, up * post)]
        nl = int(track.get("session", {}).get("starting_lights", 2))
        size, gap = lcfg.get("lamp_m", 0.5), 0.25
        parts = [("gantry", np.concatenate(gantry))]
        for k in range(nl):                              # lamps hang under the beam, facing the grid
            off = (k - (nl - 1) / 2) * (size + gap)
            lc = c + lft * off + up * (hgt - post - size / 2 - 0.05) - fwd * (post + 0.02)
            a, b = lft * size / 2, up * size / 2
            parts.append((f"RDLT{chr(65 + k)}", np.array([[lc + a - b, lc - a - b, lc - a + b, lc + a + b]])))
        lights.append(("StartLight", parts))
        if pit and lcfg.get("pit_lights", True):         # a post with one lamp at each end of the pit lane
            side_ = 1.0 if pit_left else -1.0
            for name, station_m, face_fwd in (("PITLIGHTIN", s0 + pit["start_m"] + pit["taper_m"], -1.0),
                                              ("PITLIGHTOUT", min(s0 + pit["start_m"] + pit["length_m"] - pit["taper_m"],
                                                                  s0 + float((pit.get("exit_lane") or {}).get("from_m", 1e9))
                                                                  if (pit.get("exit_lane") or {}).get("enabled") else 1e9), -1.0)):
                c, fwd, lft, hw = frame(station_m)
                pc = c + lft * side_ * (hw + pit["width_m"] + 0.6)
                lamp_c = pc + up * 2.6 + fwd * face_fwd * 0.12
                a, b = lft * 0.2 * face_fwd, up * 0.2          # faces the cars coming along the pit lane
                lights.append((name, [("gantry", box_quads(pc + up * 1.4, fwd * 0.08, lft * 0.08, up * 1.4)),
                                      ("pitlight_lamp", np.array([[lamp_c - a - b, lamp_c + a - b, lamp_c + a + b, lamp_c - a + b]]))]))

    if scn is not None:
        from scenery import COLOURS
        materials = {**COLOURS, **cfg["materials"]}
        import moor_verge                                 # T-134: the Mountain verge's own material, when drawn
        if (moor_verge.MATERIAL[0] or {}).get("used") and "moor_verge" in materials:
            materials.setdefault(moor_verge.MATERIAL[0]["material"], materials["moor_verge"])
    else:
        materials = cfg["materials"]
    for old in list(out.glob("track*.obj")) + list(out.glob("scenery*.obj")) + list(out.glob("lod1*.obj")):
        old.unlink()                                      # a rebuild may produce fewer files than the last one
    # item 4: the track (ground) is written after the scenery build, so the ground can be darkened at the feet the
    # scenery writes to contact_feet.npz. Nothing in the scenery build reads track*.obj from disk (checked 13 Dec).
    (out / "contact_feet.npz").unlink(missing_ok=True)     # only this build's feet count

    scenery_info = {}
    if scn is not None:
        from scenery import Surface, write_obj, write_scn
        surface = Surface(pe, pn, te, tn, off2, Z, terrain_grid)
        chunk_tree = cKDTree(np.c_[pe, pn])
        chunk_of = lambda e_, n_: min(int(chunk_tree.query([e_, n_])[1] // chunk), nchunks - 1) + 1  # noqa: E731
        # two-level instances (item 2b, performance.lod in config/track.yaml): which kinds get a LOD1
        from scenery import Layer as _Layer
        lodc = (track.get("performance") or {}).get("lod") or {}
        _Layer.lod_kinds = set(__import__("life3d").lod_kinds(lodc.get("kinds"))) if lodc.get("enabled") and lodc.get("object_lodding", True) else set()
        lay = scn.build(surface, chunk_of, (e0, n0, z0), out)
        from scenery import clear_carriageway
        kc = {"margin_m": 0.3, "height_m": 4.2, **(cfg["scenery"].get("keep_road_clear") or {})}
        cleared = clear_carriageway(lay, surface, half, st, (e0, n0, z0), out, kc["margin_m"], kc["height_m"])
        print(f"carriageway kept clear: faces removed {cleared or 'none'} (build/{section_name}/carriageway_cleared.csv)")
        # T-042: plants kept behind race boards and barriers (scenery.keep_barriers_clear; enabled: false = as 0.36.0)
        kb = {"enabled": True, "rise_m": 0.3, "ahead_m": 0.05, **(cfg["scenery"].get("keep_barriers_clear") or {})}
        if kb["enabled"]:
            from scenery import clear_barrier_faces
            bcl = clear_barrier_faces(lay, surface, half, st, (e0, n0, z0), out, kb["rise_m"], kb["ahead_m"],
                                      kb.get("solid", "setback"))
            print(f"barriers kept clear of plants: faces removed {bcl or 'none'} (build/{section_name}/barrier_cleared.csv)")
        # road islands kept clear of race-day kit (road.islands `clear_kinds`, e.g. [RaceDay, Crowds]; 0.20.0, Governor's
        # Bridge: the corner boards ran over the pillar's island, where the 2023 film has them stop at a stone block)
        from scenery import clear_islands
        isl_clear = []
        for isl_ in road.get("islands") or []:
            if isl_.get("enabled", True) and isl_.get("clear_kinds"):
                c_ = island_centre(isl_, root, pe, pn)
                if c_ is not None:
                    r_ = float(isl_["radius_m"]) + float(isl_.get("clear_margin_m", 0.5))
                    kl_ = isl_.get("keep_looks") or {}
                    if kl_.get("enabled", False) and kl_.get("looks"):
                        # T-071 fourth part (Governor's pillar island): these looks' materials are kept by the
                        # clearing (the padded block and its print against the pillar), as a roundabout keeps its own
                        isl_clear.append((c_[0], c_[1], r_, list(isl_["clear_kinds"]), island_keep_materials(kl_["looks"])))
                    else:
                        isl_clear.append((c_[0], c_[1], r_, list(isl_["clear_kinds"])))
        # islands drawn by a landmark beside the course (config/landmarks.yaml type: roundabout; Governor's Bridge, 14 Dec)
        isl_clear += list(getattr(scn, "extra_island_clear", []) or [])
        if isl_clear:
            print(f"road islands kept clear: faces removed {clear_islands(lay, isl_clear, (e0, n0, z0))}")
        lod1 = lay.lod1_layer()
        if lod1.parts:      # the far level is kept off the road too (its own list, so LOD0's is not overwritten)
            (out / "lod1").mkdir(exist_ok=True)
            clear_carriageway(lod1, surface, half, st, (e0, n0, z0), out / "lod1", kc["margin_m"], kc["height_m"])
            if kb["enabled"]:
                clear_barrier_faces(lod1, surface, half, st, (e0, n0, z0), out / "lod1", kb["rise_m"], kb["ahead_m"],
                                      kb.get("solid", "setback"))
        scn.stats["lod1"] = {"objects": len(lod1.parts), "triangles": int(sum(m.tris for m in lod1.parts.values())),
                             "orphans_dropped": int(getattr(lay, "lod1_orphans", 0)), "kinds": sorted(_Layer.lod_kinds),
                             "lod1_requests_with_lod_off": int(lay.lod1_dropped)}
        print(f"two-level instances (performance.lod): {scn.stats['lod1']}")
        if normals.ON[0]:
            sm = normals.smooth_meshes(lay.parts)
            if lod1.parts:
                normals.smooth_meshes(lod1.parts)
            scn.stats["smooth_normal_corners"] = {k: int(v) for k, v in sm.items()}
            scn.stats["card_normal_corners"] = int(sum(len(m.vn_given) for m in lay.parts.values()))
        import hedge_forms             # T-133 relief (scenery.hedge_forms_t133): hedge and bank faces lit as lumps
        hedge_forms.apply_relief(lay.parts, normals.mesh_normals, scn.stats)
        if lod1.parts:
            hedge_forms.apply_relief(lod1.parts, normals.mesh_normals)
        names, sfaces, scenery_files = [], 0, []
        if sector_chunks:   # same sectors as the track files
            for prefix, src, sfx in (("scenery", lay, ""), ("lod1", lod1, "_LOD1")):
                by_sector: dict[str, dict] = {}
                for key, mesh in src.parts.items():
                    # chunk names end in their 1-based chunk number, plus a cell letter where scenery.chunk_grid cuts
                    # a kind into cells ("..._168a"): read the leading digits only
                    k_ = int(re.match(r"\d+", key[0].rsplit("_", 1)[1]).group()) - 1
                    by_sector.setdefault(group_of(k_), {})[key] = mesh
                for grp, parts in sorted(by_sector.items()):
                    part_layer = type("Part", (), {"parts": parts})()
                    n_, f_ = write_obj(out / f"{prefix}_{grp}.obj", part_layer, materials, suffix=sfx)
                    names += n_
                    sfaces += f_
                    scenery_files.append(f"{prefix}_{grp}.obj")
        else:
            names, sfaces = write_obj(out / "scenery.obj", lay, materials)
            scenery_files = ["scenery.obj"]
            if lod1.parts:
                n_, f_ = write_obj(out / "lod1.obj", lod1, materials, suffix="_LOD1")
                names += n_
                sfaces += f_
                scenery_files.append("lod1.obj")
        write_scn(out / "scn_scenery.txt", [n_ for n_ in names if not n_.endswith("_LOD1")])
        from styles import write_atlases
        write_atlases(out / "textures")          # bld_wall / bld_roof / veg_leaf atlases (TGA for the game, PNG to look at)
        scenery_info = {**scn.stats, "scenery_objects": len(names), "scenery_faces": sfaces,
                        "scenery_files": scenery_files}

    obj.contact, cstat = load_contact(out / "contact_feet.npz", (e0, n0), cfg)
    nfaces, track_files = obj.write(out / "track.obj", materials)
    if obj.contact is not None:
        cstat["mean_factor_within_1m"] = round(cstat.pop("near_sum") / max(cstat.pop("near_n"), 1), 3)
        print(f"contact darkening of the ground (item 4): {cstat}")
        scenery_info["contact_darkening"] = cstat
    else:
        print(f"contact darkening of the ground (item 4): none ({cstat})")
    if lights:
        write_lights(out / "track_lights.obj", lights)
        track_files.append("track_lights.obj")
    write_scn_instances(out / "scn_instances.txt", [o[0] for o in obj.objects])

    with (out / "centreline.csv").open("w", newline="") as f:
        wr = csv.writer(f)
        # road.crossfall_table on: tilt_pct (+ = left side up) and crown_pct per station at the end (aiw.py reads them)
        wr.writerow(["station_m", "x_east", "y_north", "z_up", "heading_deg", "height_asl_m", "width_m", "map_station_m"]
                    + (["tilt_pct", "crown_pct"] if crossfall_on else []))
        for i in range(nst):
            wr.writerow([f"{st[i]:.2f}", f"{pe[i] - e0:.3f}", f"{pn[i] - n0:.3f}", f"{zc[i] - z0:.3f}",
                         f"{math.degrees(heading[i]) % 360:.2f}", f"{zc[i]:.2f}", f"{width[i]:.2f}", f"{s_map[i]:.2f}"]
                        + ([f"{100 * tilt[i]:.3f}", f"{100 * crown_f[i]:.3f}"] if crossfall_on else []))

    lon0, lat0 = TO_LONLAT.transform(e0, n0)
    info = {
        "section": section_name, **provenance, "length_m": round(float(length), 1), "stations": nst, "faces": int(nfaces),
        "origin_lat": round(lat0, 6), "origin_lon": round(lon0, 6), "origin_height_asl_m": round(z0, 2),
        "height_min_asl_m": round(float(zc.min()), 1), "height_max_asl_m": round(float(zc.max()), 1),
        "road_width_m": [round(float(width.min()), 2), round(float(width.max()), 2)],
        "tightest_radius_m": round(float(min_radius), 1), "corridor_half_width_m": round(float(edge), 1),
        "corridor_folds": bool(((room_l < side[-1] * 0.15) | (room_r < side[-1] * 0.15)).any()),
        "corridor_squeezed_m": int(((fit_l < 0.98) | (fit_r < 0.98)).sum() * road["station_step_m"]),
        "height_source": "logged drives" if drive_cover > 0 else "open 30 m data",
        "drive_coverage_pct": round(100 * drive_cover, 1),
        "measured_widths_used": n_widths, "road_events_used": n_events, "profile_shapes_used": n_profile_shapes,
        "measured_bumps_used": n_bump_shapes,
        "vertical_g": {"limit": float(ecfg.get("max_vertical_g", 1.0)), "worst_before_limit": round(float(np.abs(g_before[core]).max()), 2),
                       "sharpest_places": worst_g},
        "shaded_road_km": round(shaded_m / 1000.0, 2), "adverse_camber_m": round(camber_m), "wear_layer": stats_wear,
        "sector_splits_m": [round(float(x - s0), 1) for x in splits], "sector_split_names": split_names,
        "finish_m": round(float((fin if fin >= 0 else length + fin)), 1),   # the timing line, from station 0
        "closed_lap": closed, "loop_closure_mm_before_snap": round(closure_mm, 2),
        "objects": len(obj.objects), "track_files": track_files, "ground_merge": obj.merge_stats or None,
        "pit": ({"side": "left" if pit_left else "right", "from_m": round(float(pit["start_m"]), 1),
                 "length_m": pit["length_m"], "width_m": pit["width_m"]} if pit else None),
        **scenery_info,
    }
    if crossfall_on:   # road.crossfall_table: what the crossfall table and the banking rule did
        core_t = tilt[:-1] if closed else tilt
        info["crossfall"] = {**{k: (round(v, 1) if isinstance(v, float) else v) for k, v in (cross_stats or {}).items()},
                             "max_tilt_pct": round(100 * float(np.abs(core_t).max()), 2),
                             "min_crown_pct": round(100 * float(crown_f.min()), 2),
                             "max_tilt_rate_pct_per_m": round(100 * float(np.abs(np.diff(tilt)).max() / step), 3)}
    (out / "build_info.yaml").write_text(yaml.safe_dump(info, sort_keys=False))
    preview(out / "preview.png", st - s0, pe - e0, pn - n0, zc, section_name)
    for k, v in info.items():
        print(f"  {k}: {v}")
    if info["corridor_folds"]:
        print("  WARNING: a bend is tighter than the corridor width; the verge mesh overlaps itself there.")
    return info


def lower_terrain(G, xs, ys, pe, pn, pz, margin, iterations=30):
    """Lower grid corners until the triangulated terrain (diagonal (i,j)-(i+1,j+1)) lies at least `margin`
    below each point (pe, pn, pz). Minimal-norm correction per offending point, repeated."""
    g = xs[1] - xs[0]
    fx = np.clip((pe - xs[0]) / g, 0, len(xs) - 1.001)
    fy = np.clip((pn - ys[0]) / g, 0, len(ys) - 1.001)
    i, j = fx.astype(int), fy.astype(int)
    u, v = fx - i, fy - j
    upper = u >= v
    # corner indices and barycentric weights of the triangle holding each point
    c1 = np.where(upper, 1, 0)  # second corner: (i+1, j) or (i, j+1)
    ci = np.stack([i, i + c1, i + 1], 1)
    cj = np.stack([j, j + 1 - c1, j + 1], 1)
    w = np.where(upper[:, None], np.stack([1 - u, u - v, v], 1), np.stack([1 - v, v - u, u], 1))
    G = G.copy()
    for _ in range(iterations):
        t = (G[ci, cj] * w).sum(1)
        excess = t - (pz - margin)
        bad = excess > 1e-3
        if not bad.any():
            break
        k = w[bad] * (excess[bad] / (w[bad] ** 2).sum(1))[:, None]
        drop = np.zeros_like(G)
        np.maximum.at(drop, (ci[bad].ravel(), cj[bad].ravel()), k.ravel())
        G -= drop
    return G


def write_scn_instances(path: Path, names: list[str]):
    """One SCN Instance block per mesh, to paste into the track's .scn (replacing the example's objects).
    Surfaces the car touches get collision and HAT (height) targets; timing gates are invisible."""
    with path.open("w") as f:
        f.write("// generated by pipeline/build_track.py: paste below the example track's View/Light blocks\n\n")
        for n in names:
            gate = n.startswith("x")
            coll = "CollTarget=False HATTarget=False" if gate else "CollTarget=True HATTarget=True"
            f.write(f"Instance={n}\n{{\n  Moveable=False\n  MeshFile={n}.gmt {coll}\n")
            if gate:
                f.write("  Render=False\n")
            f.write("}\n\n")


def profile_is_shaped(path: Path) -> bool:
    """data/road_profile.csv carries the accelerometer's crests and dips (fuse_drives.py, drives.shape)."""
    with path.open() as f:
        return "shaped" in f.readline().strip().split(",")


def map_line_heights(s_all, e_all, n_all, spans, dem, cfg, prof_path: Path, margin_m=150.0):
    """Heights along the map line over each span (with margin_m either side), made as the lap's own road profile is:
    the height model smoothed over elevation.profile_smooth_m, corrected by data/road_profile.csv (all its rows: here
    they are this line's), smoothed as a shaped profile. Returns a function f(e, n) -> height at the nearest point of
    those stretches of the map line, or None when there is no span."""
    if not spans:
        return None
    ecfg = cfg["elevation"]
    sig = float(ecfg["profile_smooth_m"])
    pts, zs = [], []
    for a_, b_, _ in spans:
        ss = np.arange(a_ - margin_m - 4 * sig, b_ + margin_m + 4 * sig, 1.0)
        ee, nn = np.interp(ss, s_all, e_all), np.interp(ss, s_all, n_all)
        zo = gaussian_filter1d(dem.at(ee, nn), sig, mode="nearest")
        dz, _ = drive_delta(prof_path, ss, zo, ecfg)
        sm = ecfg.get("drive_smooth_shaped_m", 2.0) if profile_is_shaped(prof_path) else ecfg.get("drive_smooth_m", 0.0)
        if sm:
            dz = gaussian_filter1d(dz, float(sm), mode="nearest")
        keep = (ss >= a_ - margin_m) & (ss <= b_ + margin_m)
        pts.append(np.c_[ee[keep], nn[keep]])
        zs.append((zo + dz)[keep])
    P_, Z_ = np.concatenate(pts), np.concatenate(zs)
    tree = cKDTree(P_)

    def f(e, n):
        _, i = tree.query(np.c_[np.ravel(e), np.ravel(n)])
        return Z_[i]
    return f


def drive_delta(path: Path, st: np.ndarray, z_open: np.ndarray, ecfg: dict, reverse_length=None, period=None,
                exclude=None):
    """Correction to add to the open-data profile, from data/road_profile.csv (see fuse_drives.py).

    Across a gap in the drives the correction runs straight from one side to the other, and in a long
    gap it also fades to zero so the road rejoins the open-data profile. `period` is the lap length of a
    closed course: the profile then wraps, so the start line is treated like any other place.
    """
    rows = list(csv.DictReader(path.open()))
    ps = np.array([float(r["station_m"]) for r in rows])
    ph = np.array([float(r["height_m"]) for r in rows])
    pn = np.array([int(r["n_passes"]) for r in rows])
    if reverse_length is not None:
        ps, ph, pn = reverse_length - ps[::-1], ph[::-1], pn[::-1]
    keep = pn >= ecfg.get("min_passes", 1)
    # exclude: [(from_m, to_m)] map stations whose logged heights belong to another road (road.reroutes measured_road:
    # false, T-037: Chris's car laps drove the A18 where the course takes the lane); the gap is bridged straight (below)
    for a_, b_ in exclude or []:
        keep &= ~((ps > a_ + 0.5) & (ps < b_ - 0.5))
    ps, ph = ps[keep], ph[keep]
    if len(ps) < 2:
        return np.zeros(len(st)), 0.0
    step = float(np.median(np.diff(ps)))
    if period:
        st = np.mod(st, period)
        keep = (ps >= 0) & (ps < period)
        ps, ph = ps[keep], ph[keep]
        ps, ph = np.r_[ps - period, ps, ps + period], np.r_[ph, ph, ph]
    xs, first = np.unique(st, return_index=True)        # np.interp needs increasing stations
    dp = ph - np.interp(ps, xs, z_open[first], period=period)   # correction at every profile station
    i = np.searchsorted(ps, st).clip(1, len(ps) - 1)
    a, b = ps[i - 1], ps[i]
    da, db = np.abs(st - a), np.abs(b - st)
    dist = np.minimum(da, db)                           # distance to the nearest covered station
    covered = ((b - a <= 2.5 * step) & (st >= a) & (st <= b)) | (dist < 1e-6)
    t = np.clip((st - a) / np.maximum(b - a, 1e-9), 0.0, 1.0)
    across = dp[i - 1] * (1 - t) + dp[i] * t            # straight across the gap (or the profile itself)
    outside = (st < ps[0]) | (st > ps[-1])
    across = np.where(outside, np.where(st < ps[0], dp[0], dp[-1]), across)
    reach = ecfg.get("drive_fade_m", 200.0)
    # inside a gap: no fade at either end, deepest in the middle, smooth throughout
    fade = 1 - smoothstep((b - a) / 2 / reach) * np.sin(np.pi * t) ** 2
    fade = np.where(b - a >= 2 * reach, 1 - smoothstep(dist / reach), fade)    # long gap: fully back to open data
    fade = np.where(outside, 1 - smoothstep(dist / reach), fade)
    # an excluded span (another road's heights) is bridged straight, with no fade back to the open data: the height
    # model is a surface model (tree tops; the Nook lane runs under a closed canopy) and cannot tell two roads 6-25 m
    # apart, so its bias is taken as it is measured at both ends (T-037: faded, the lane rose 2 m above the A18 where
    # the 2023 onboard shows an earth bank rising on its left)
    for a_, b_ in exclude or []:
        u_ = np.mod(st, period) if period else st
        fade = np.where((u_ > a_) & (u_ < b_), 1.0, fade)
    return np.where(covered, across, across * fade), float(covered.mean())


def preview(path, s, x, y, z, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (a, b) = plt.subplots(2, 1, figsize=(10, 8), height_ratios=[2, 1])
    a.plot(x, y, color="#333", lw=2)
    a.scatter([x[0]], [y[0]], color="green", zorder=3, label="start")
    a.scatter([x[-1]], [y[-1]], color="red", zorder=3, label="end")
    a.set_aspect("equal"); a.set_title(f"{title}: plan view (metres, north up)"); a.legend(); a.grid(alpha=.3)
    b.plot(s, z, color="#1f77b4"); b.set_xlabel("distance along section (m)"); b.set_ylabel("height above sea level (m)")
    b.set_title("road height profile"); b.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


if __name__ == "__main__":
    import argparse
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    ap = argparse.ArgumentParser()
    ap.add_argument("section", nargs="?", default="pilot")
    ap.add_argument("--config", default=None, help="course config (default config/course.yaml)")
    a = ap.parse_args()
    build(a.section, a.config)
