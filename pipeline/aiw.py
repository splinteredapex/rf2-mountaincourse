"""Write a first rFactor 2 AI file (.aiw) for a closed lap: the AI path, grid spots, pit lane, pit boxes
and garage spots, all placed from the built centreline.

    python pipeline/aiw.py lap

Reads build/<section>/centreline.csv and build_info.yaml. Writes
build/<section>/rf2/<Venue>/<Venue>_<Layout>/<Venue>_<Layout>.aiw.

The fastest path is a racing line worked out from the road's shape: the smoothest line that stays
inside the road edges less a margin (ai.edge_margin_m), with a speed for every waypoint from corner
radius, crests and dips, braking and acceleration (ai.* in config/track.yaml). build/<section>/ai_line.csv
lists it for checking.

STATUS: the file loads in the game; the line, the speeds and the heading convention are not yet checked
there. The file layout follows what a working open-source converter writes (HelmetPlusOne/ac2rf2,
GPL-3.0, used as a format reference only; no code is copied). Two things the game decides, not us:
whether it reads wp_test_speed or works speeds out again from the path, and which way a positive path
offset goes (written here as towards wp_perp, the driver's right).

Game axes: x = east, y = up, z = north. wp_perp points to the driver's right.
"""
from __future__ import annotations
import csv, math, sys
from pathlib import Path
import numpy as np
import yaml

# What the file does where the working files and our earlier builds differ. The default is the v12 fix
# for the hang with AI cars (Run 11); each entry of VARIANTS changes ONE of these, so the Windows side
# can find the culprit by swapping files (python pipeline/aiw.py lap --variants).
OPTS = dict(
    aux="two",              # "two": auxspots=8 and two [AUX] spots, as every working file; "empty": the v11 empty section; "none": v5
    box_stubs="self",       # pit-box waypoints. "self": each box points to itself, as v5 (Run 12: loads with AI, no warning);
                            # "none": v12, loads but "No pit box waypoints found, AI cars will be unable to pit"; "onward": v11
    main_wp_pitlane=1,      # wp_pitlane on racing-line waypoints: 1 as the working files, 0 as v5
    pitlanepaths="(2,3)",   # working files; v5 had (1,1)
    trackstate=395,         # working files; v5 had 4507
    header_keys=True,       # DelayPitCrewLoad, ultracarefulyellow, SafetyCarReleaseDist, AIDraftStickiness
    block_path=True,        # the fourth path, BLOCK
    teleportwp="near_line", # a waypoint just before the line; "-1" as the old IoM mod
    pit_branch_ptr="none",  # third pointer of a pit-lane waypoint: -1 (no branch); "near": the racing-line waypoint
                            # beside it, as v5-v11 wrote. That made every pit waypoint a junction back to the lap,
                            # the likeliest cause of an endless path search once the game used the pit lane
    reverb=True,            # wp_reverb from build/<section>/sound_zones.csv (config/sound.yaml); False: 0 as v12
    # v15, from the stock LochDrummond_Long.AIW (review-v14 5.1 A, D, E):
    stock_heights=True,     # grid-spot waypoints 0.075 m and pit-box waypoints 0.100 m above their [GRID] Pos / PitPos, as
                            # every stock file; flush (v15) the trace says "AIW DEV- reseting Waypoints for grid and pit
                            # because they are found to be different than set locations" after a 60 s stall (10 Dec)
    grid_branches=True,     # each [GRID] spot gets a two-waypoint branch (the spot, a lead-in 4.9 m behind it) whose
                            # lead-in hangs off a racing-line waypoint's third pointer, as stock. Up to v14: none, and
                            # the game read every car's lap distance as its offset from the nearest waypoint
    box_links="stock",      # pit boxes tied to the lane as stock: lane waypoint -> approach (third pointer), approach
                            # and box -> the lane waypoints ahead. "none": up to v14 (no cross-links)
    header_order="stock",   # teleportwp, pitlanepaths, number_waypoints, lap_length as stock; "ours": up to v14
    spacing=None,           # metres between lap waypoints; None: config/track.yaml ai.spacing_m (default 5)
    # 0.20.0 (13 Dec), the 55 s load stall: pit-box branch IDs. "stock": from 106, as stock LochDrummond_Long (boxes
    # 106-125 with grid branches 2-103) and as our files up to v14 (boxes 106-116; no stall, no pit-box warning, seen in
    # every trace to 10 Dec 20:17). "after_grid": 2 + cars (34-44), v15 to 0.19.2: from the first load with it (10 Dec
    # 21:03) every load logs "No pit box waypoints found!", stalls 53-61 s, then "AIW DEV- reseting Waypoints for grid
    # and pit because they are found to be different than set locations": the game takes branches 34-44 for grid spots
    # 32-42, which [GRID] does not have, and finds no pit box (docs/performance.md "Load time, 13 Dec")
    box_ids="stock",
)
VARIANTS = {
    "v11_exact_should_hang": dict(aux="empty", box_stubs="onward", pit_branch_ptr="near"),
    "v5_like_should_load": dict(aux="none", pit_branch_ptr="near", main_wp_pitlane=0, pitlanepaths="(1,1)", trackstate=4507, header_keys=False),
    "aux_empty_section": dict(aux="empty"),
    "aux_none": dict(aux="none"),
    "box_stubs_v11": dict(box_stubs="onward"),
    "box_stubs_none_v12": dict(box_stubs="none"),
    "wp_pitlane_0_on_racing_line": dict(main_wp_pitlane=0),
    "pitlanepaths_1_1": dict(pitlanepaths="(1,1)"),
    "trackstate_4507": dict(trackstate=4507),
    "no_header_keys": dict(header_keys=False),
    "no_block_path": dict(block_path=False),
    "teleportwp_minus1": dict(teleportwp="-1"),
    "pit_branch_ptr_v11_near": dict(pit_branch_ptr="near"),
    "reverb_off": dict(reverb=False),
    "no_grid_branches_v14": dict(grid_branches=False),
    "box_links_none_v14": dict(box_links="none"),
    "header_order_v14": dict(header_order="ours"),
    "spacing_10m": dict(spacing=10.0),
    "v14_structure": dict(grid_branches=False, box_links="none", header_order="ours"),
    "flush_heights_v15": dict(stock_heights=False),
    "box_ids_after_grid_v15": dict(box_ids="after_grid"),   # 0.19.2 as installed: expect the 55 s stall back
}

_MEMO = {}
SPACING = 5.0            # metres between waypoints (stock tracks use 4.5 to 5)
SECTORS = 3
G = 9.81


def racing_line(E, N, lo, hi, ai):
    """Offset from the centre line (metres, + = driver's right) of the smoothest line that stays
    ai.edge_margin_m inside the road edges. Least squares on the second difference of the line's points,
    which is its curvature; a small pull to the centre stops it wandering on straights.

    The second difference is curvature times the point spacing squared. Where the line runs on the inside of a
    tight corner its points bunch (5 m on the centre, 3 m at Quarterbridge's apex), so a plain solve finds the
    inside cheap and cuts in: up to v16s the line was tighter than the road's own centre at the slow corners
    (Quarterbridge 10.7 m against 11.7 m; review road-shape-v16s 4.3). The cause was this, not the solver
    stopping early (max_iter 60 and 5,000 give the same cost). So the solve is repeated ai.line_passes times,
    each row weighted by (5 m / its spacing on the last line) ** ai.line_even_power: 2 makes each row the
    curvature itself; 3 also favours a wide arc at the slowest corners, where lap time is lost."""
    from scipy.sparse import diags, vstack, identity
    from scipy.optimize import lsq_linear
    n = len(E)
    fe, fn = np.roll(E, -1) - np.roll(E, 1), np.roll(N, -1) - np.roll(N, 1)
    h = np.hypot(fe, fn)
    re_, rn = fn / h, -fe / h                                   # unit vector to the driver's right
    D2 = diags([np.ones(n - 1), -2 * np.ones(n), np.ones(n - 1), [1.0], [1.0]], [-1, 0, 1, n - 1, -(n - 1)],
               shape=(n, n), format="csr")
    spacing = float(np.median(np.hypot(np.diff(E), np.diff(N))))
    power, passes = float(ai.get("line_even_power", 3.0)), max(1, int(ai.get("line_passes", 3)))
    wt = np.ones(n)
    for _ in range(passes):
        Wd = diags(wt)
        A = vstack([Wd @ D2 @ diags(re_), Wd @ D2 @ diags(rn), identity(n) * (0.02 * ai.get("line_smooth", 0.15))]).tocsr()
        b = np.r_[-(Wd @ D2 @ E), -(Wd @ D2 @ N), np.zeros(n)]
        sol = lsq_linear(A, b, bounds=(np.minimum(lo, -0.05), np.maximum(hi, 0.05)), lsmr_tol="auto",
                         max_iter=int(ai.get("line_max_iter", 200)))
        lx, ly = E + re_ * sol.x, N + rn * sol.x
        ds = np.hypot(np.roll(lx, -1) - lx, np.roll(ly, -1) - ly)
        wt = (spacing / np.clip((ds + np.roll(ds, 1)) / 2, spacing * 0.2, spacing * 2.0)) ** power
    return sol.x, re_, rn


def speed_profile(X, Y, Z, ai, brake_scale=None, corner_scale=None, careful=None, flat=None, cap=None, ref=None):
    """Speed (m/s) at each point of a closed line: the corner limit from grip and radius, less grip over
    crests and more in dips, then what braking and acceleration allow either side of each corner."""
    n = len(X)
    d = lambda a: np.roll(a, -1) - np.roll(a, 1)               # noqa: E731
    ds = np.hypot(np.roll(X, -1) - X, np.roll(Y, -1) - Y)
    ds_c = (ds + np.roll(ds, 1)) / 2
    head = np.unwrap(np.arctan2(d(Y), d(X)), period=2 * np.pi)
    kh = np.abs((np.roll(head, -1) - np.roll(head, 1) + np.pi) % (2 * np.pi) - np.pi) / (2 * ds_c)
    from scipy.ndimage import gaussian_filter1d
    zs = gaussian_filter1d(Z, 1.5, mode="wrap")
    kv = (np.roll(zs, -1) - 2 * zs + np.roll(zs, 1)) / ds_c ** 2   # + = dip, - = crest
    if flat is not None:          # jumps the record car takes flat (ai.crest_flat_at): the crest neither caps the
        kv = np.where(flat, np.maximum(kv, 0.0), kv)   # speed nor takes grip; the car flies straight for a moment
    mu, cc = ai.get("grip_g", 1.25), ai.get("crest_caution", 1.0)
    top = ai.get("top_speed_kph", 275) / 3.6
    den = kh - mu * cc * kv                                     # v^2 * kh <= mu * (g + v^2 * kv)
    v2 = np.where(den > 1e-6, mu * G / np.maximum(den, 1e-6), top ** 2)
    unload = ai.get("crest_unload_max", 0.6)                    # share of the weight a crest may take off (0.6 keeps 40 %)
    bend = kh > 1.0 / ai.get("crest_bend_radius_m", 1e9)       # crests inside bends keep more weight on the tyres (review-v16e 6)
    if careful is not None:                                    # named crests with side load (ai.crest_careful_at)
        bend = bend | careful
    unload = np.where(bend, min(unload, ai.get("crest_unload_bend_max", unload)), unload)
    crest2 = np.where(kv * cc < -1e-5, unload * G / np.maximum(-kv * cc, 1e-9), top ** 2)
    v2 = np.minimum(v2, crest2)
    if ref is not None:           # a filmed car's speed (ai.pace_reference, m/s before speed_scale, NaN = none): the
        lat2 = ai.get("pace_reference", {}).get("max_lat_g", 1.5) * G / np.maximum(kh, 1e-9)   # corner limit rises
        v2 = np.where(np.isfinite(ref), np.maximum(v2, np.minimum(np.nan_to_num(ref) ** 2, np.minimum(lat2, crest2))), v2)
    v = np.sqrt(np.clip(v2, 4.0 ** 2, top ** 2))
    if corner_scale is not None:
        v = v * corner_scale
    if cap is not None:           # a speed the car must not pass (ai.crest_flat_at third value: the jump it flies)
        v = np.minimum(v, cap)
    bs = np.ones(n) if brake_scale is None else brake_scale
    corner = v.copy()

    def room(i, vi):          # share of the grip left for braking or accelerating at speed vi
        lat = vi * vi * kh[i] / (mu * (G + vi * vi * kv[i] * cc) + 1e-9)
        return math.sqrt(max(0.0, 1.0 - min(lat, 1.0) ** 2))
    brake, accel = ai.get("brake_g", 1.1) * G, ai.get("accel_g", 0.45) * G
    for _ in range(2):                                          # twice round, so the start line is consistent
        for i in range(n - 1, -1, -1):                          # braking: backwards from each corner
            j = (i + 1) % n
            v[i] = min(v[i], math.sqrt(v[j] ** 2 + 2 * brake * bs[i] * room(j, v[j]) * ds[i]))
        for i in range(n):                                      # acceleration: forwards
            j = (i - 1) % n
            a_ = accel * room(j, v[j]) * max(0.0, 1.0 - (v[j] / top) ** 2)
            v[i] = min(v[i], math.sqrt(v[j] ** 2 + 2 * a_ * ds[j]))
    return v * ai.get("speed_scale", 0.92), corner, ds


def pit_strip_width(pit, rel):
    """Width (m beyond the road edge) of the pit strip at `rel` metres past the pit's start (sections.<s>.pit in
    config/course.yaml): the full width_m, eased in and out over taper_m, and with pit.exit_lane enabled narrowed
    past the pit wall's end to the one exit lane the film shows (review-v0.28.0 finding 4: 2023 onboard 11.3-15.1 s,
    one grey lane about 3.5-4 m between the road's edge line and the stone wall from about +10 m). exit_lane: from_m
    (lap stations, as start_m) where the strip starts to narrow, to_m where it is width_m. Used by build_track (the
    drawn strip, the walls and crowd behind it) and here (the pit-lane waypoints)."""
    rel = np.asarray(rel, dtype=float)
    tp, pl = float(pit["taper_m"]), float(pit["length_m"])
    w = float(pit["width_m"]) * np.clip(np.minimum(rel / tp, (pl - rel) / tp), 0.0, 1.0)
    xl = pit.get("exit_lane") or {}
    if xl.get("enabled", False):
        a = float(xl["from_m"]) - float(pit["start_m"])
        b = float(xl["to_m"]) - float(pit["start_m"])
        u = np.clip((rel - a) / max(b - a, 1e-6), 0.0, 1.0)
        u = u * u * (3.0 - 2.0 * u)
        w = np.minimum(w, float(pit["width_m"]) + (float(xl["width_m"]) - float(pit["width_m"])) * u)
    return w


def yaw_of(fx, fz):
    """Heading as the game writes it for a car facing along (fx, fz)."""
    return (math.atan2(fx, fz) + 2 * math.pi) % (2 * math.pi) - math.pi


def reverb_lookup(out: Path, root: Path, lap: float):
    """station -> the wp_reverb text, from build/<section>/sound_zones.csv (pipeline/sound.py) and
    config/sound.yaml aiw_reverb (level / flag / off). '0' everywhere when either is missing."""
    zpath, cpath = out / "sound_zones.csv", root / "config/sound.yaml"
    mode = (yaml.safe_load(cpath.read_text()) or {}).get("aiw_reverb", "off") if cpath.exists() else "off"
    if mode == "off" or not zpath.exists():
        return lambda s: "0"
    rows = list(csv.DictReader(zpath.open()))
    zs = np.array([float(r["station_m"]) for r in rows])
    zl = np.array([float(r["level"]) for r in rows])
    thr = float((yaml.safe_load(cpath.read_text()) or {}).get("flag_threshold", 0.45))

    def at(s):
        v = float(np.interp(np.mod(s, lap), zs, zl))
        return ("1" if v >= thr else "0") if mode == "flag" else f"{v:.3f}"
    return at


def main(section="lap", config=None, opts=None, dest=None, quiet=False):
    o = dict(OPTS, **(opts or {}))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from project import read
    cfg, root, work = read(config)
    out = work / "build" / section
    info = yaml.safe_load((out / "build_info.yaml").read_text())
    if not info.get("closed_lap"):
        sys.exit("aiw.py needs a closed lap")
    rf2 = cfg.get("rf2", {})
    venue = rf2.get("venue", "SnaefellMountain")
    layout = f"{venue}_{rf2.get('layout', 'Lap')}"
    tpath = root / "config/track.yaml"
    track = yaml.safe_load(tpath.read_text()) if tpath.exists() else {}
    ai, lim, pitcfg, ses = (track.get(k, {}) for k in ("ai", "limits", "pits", "session"))
    gridcfg = ses.get("grid", {})
    if "box_ids" not in (opts or {}):                     # config/track.yaml ai.pit_box_branch_ids (a variant overrides it)
        o["box_ids"] = ai.get("pit_box_branch_ids", o["box_ids"])
    cars = int(ses.get("max_vehicles", rf2.get("max_vehicles", 32)))
    GRID_ROW_M, GRID_SIDE_M = gridcfg.get("row_m", 9.0), gridcfg.get("side_m", 1.8)
    TEAM_SPACING_M, GARAGES = pitcfg.get("team_spacing_m", 20.0), int(pitcfg.get("garages_per_team", 3))
    legal, drivable = lim.get("legal_beyond_edge_m", 1.0), lim.get("drivable_beyond_edge_m", 3.0)

    rows = list(csv.DictReader((out / "centreline.csv").open()))[:-1]      # last row repeats the first
    s = np.array([float(r["station_m"]) for r in rows])
    E = np.array([float(r["x_east"]) for r in rows])
    N = np.array([float(r["y_north"]) for r in rows])
    Z = np.array([float(r["z_up"]) for r in rows])
    W = np.array([float(r["width_m"]) for r in rows])
    lap = float(info["length_m"])
    crossfall = cfg["road"]["crossfall"]
    # road.crossfall_table (config/course.yaml): the road's true plane from the build's per-station tilt and crown
    # (+ tilt = left side up; height at o metres left = z - crown |o| + tilt clip(o, +-(half + 2)), as build_track.py).
    # false, or a centreline.csv without the columns: the plain crown, as 0.35.1.
    plane = bool(cfg["road"].get("crossfall_table", False)) and bool(rows) and "tilt_pct" in rows[0]
    TI = np.array([float(r["tilt_pct"]) / 100.0 for r in rows]) if plane else np.zeros(len(rows))
    CR = np.array([float(r["crown_pct"]) / 100.0 for r in rows]) if plane else np.full(len(rows), crossfall)

    step = lap / len(s)                                 # rows are evenly spaced round the lap

    def samp(arr, u):
        k = (u % lap) / step
        i = int(k) % len(arr)
        t = k - int(k)
        return float(arr[i] * (1 - t) + arr[(i + 1) % len(arr)] * t)

    def at(station):
        """Position, forward and right unit vectors, and half width at a station (wraps round the lap)."""
        station = float(station)
        e, n, z, w = (samp(a, station) for a in (E, N, Z, W))
        fx = samp(E, station + 1.0) - samp(E, station - 1.0)
        fz = samp(N, station + 1.0) - samp(N, station - 1.0)
        fy = samp(Z, station + 1.0) - samp(Z, station - 1.0)
        h = math.hypot(fx, fz)
        return (e, z, n), (fx / h, fy / h, fz / h), (fz / h, -fx / h), w / 2.0

    def drop(station, off):
        """Height of the road surface `off` metres right (+) of the centre line, from the centre line's height."""
        if not plane:
            return -crossfall * abs(off)
        t, c, h = samp(TI, station), samp(CR, station), samp(W, station) / 2.0
        return -c * abs(off) - t * min(max(off, -(h + 2.0)), h + 2.0)     # right + is left -: the tilt term flips

    def drop_v(st_arr, off_arr):
        """drop() for arrays of stations and offsets."""
        if not plane:
            return -crossfall * np.abs(off_arr)
        return np.array([drop(u, o_) for u, o_ in zip(st_arr, off_arr)])

    def slope(station, off):
        """Rise of the surface per metre to the right at `off` (the mean of both halves on the centre line)."""
        if not plane:
            return 0.0                                          # 0.35.1: every wp_normal as for a level road
        t, c, h = samp(TI, station), samp(CR, station), samp(W, station) / 2.0
        return -t * (abs(off) < h + 2.0) - c * float(np.sign(off))

    def beside(station, off):
        """A point `off` metres to the right (+) or left (-) of the centre line, on the crowned road plane."""
        (x, y, z), f, (rx, rz), half = at(station)
        return (x + rx * off, y + drop(station, off), z + rz * off), f, (rx, rz), half

    # road.pit_spots_on_plane: pit, garage and aux spots and the pit-lane waypoints sit on the strip's surface at their
    # own offset (the road plane carried sideways, as build_track.py builds the strip): the true plane with
    # crossfall_table, the plain crown without it. Its own switch (review 15 Dec), so crossfall_table off/on compares
    # only the crossfall. false = 0.35.1: the road-edge height, 10-29 cm above the strip.
    strip_on_plane = bool(cfg["road"].get("pit_spots_on_plane", False))

    def on_strip(station, off, pos):
        """A pit-strip spot's height: the surface at its offset (road.pit_spots_on_plane), else the road-edge height."""
        if plane or strip_on_plane:
            return pos
        return (pos[0], at(station)[0][1] - crossfall * at(station)[3], pos[2])

    spacing = float(o["spacing"] or ai.get("spacing_m", SPACING))
    n = int(round(lap / spacing))
    org = float(info.get("finish_m", 0.0)) % lap          # waypoint 0 sits on the timing line (stock), wherever that is
    stations = org + np.arange(n) * lap / n
    idx = lambda x: int(round(np.mod(x - org, lap) / (lap / n))) % n      # noqa: E731  nearest lap waypoint
    pit = info["pit"]
    right = 1.0 if pit.get("side", "left") == "right" else -1.0
    p0, p1 = pit["from_m"], pit["from_m"] + pit["length_m"]              # pit strip, from station 0 (not the timing line, which is finish_m)
    pit_cfg = cfg["sections"][section]["pit"]
    taper = pit_cfg["taper_m"]
    xl = pit_cfg.get("exit_lane") or {}
    if xl.get("enabled", False) and xl.get("team_spacing_m"):
        TEAM_SPACING_M = float(xl["team_spacing_m"])       # pit.exit_lane: the boxes end before the strip narrows
    gap, lane_w = pitcfg.get("wall_gap_m", 0.0), pitcfg.get("lane_width_m", 5.0)
    at_wall = pitcfg.get("layout", "lane_at_wall") == "boxes_at_wall"
    if at_wall:
        # The real Grandstand pit lane (Chris, 12 Dec; photographs 2013-2023 and the 2023 onboard, docs/model-makeovers.md):
        # from the road, the pit wall, the stopping places against it beside the refuelling stands, then the fast
        # lane on the paddock side. Garage spots (the game needs them; the TT has no garages) stand beyond the lane.
        box_m = gap + float(pitcfg.get("box_from_wall_m", 1.8))            # box row centre from the road edge
        lane_m = gap + float(pitcfg.get("box_zone_m", 3.3)) + lane_w / 2   # fast lane centre
        gar_m = lane_m + lane_w / 2 + float(pitcfg.get("garage_from_lane_m", 2.0))
        if box_m + 1.0 > lane_m - lane_w / 2 + 1e-6:
            raise SystemExit(f"aiw: a car on a pit box reaches {box_m + 1.0:.1f} m from the road edge, the fast lane starts at "
                             f"{lane_m - lane_w / 2:.1f} m: raise pits.box_zone_m or lower pits.box_from_wall_m")
    else:
        lane_m = gap + lane_w / 2
        # Box row a fixed distance beyond the lane (review-v16h 4.1: halfway across the strip moved it with the width).
        box_m = gap + lane_w + float(pitcfg.get("box_from_lane_m", (pit["width_m"] - gap - lane_w) / 2))
        gar_m = box_m + 2.4                                # garage row 2.4 m behind the boxes
    lane_off = lambda half: right * (half + lane_m)        # noqa: E731  lane centre

    def lane_off_at(st_, half):
        """The lane centre at lap station st_: lane_m, brought in where pit.exit_lane narrows the strip (the car stays
        clear_m inside the strip's edge, where the exit wall stands beyond)."""
        if not xl.get("enabled", False):
            return lane_off(half)
        w_ = float(pit_strip_width(pit_cfg, np.mod(st_ - p0, lap)))
        return right * (half + max(min(lane_m, w_ - lane_w / 2 - float(xl.get("clear_m", 0.3))), 1.2))
    box_off = lambda half: right * (half + box_m)          # noqa: E731  box row centre
    gar_off = lambda half: right * (half + gar_m)          # noqa: E731  garage row centre
    reach = gar_m + 1.0                                    # a car about 2 m wide
    if reach > pit["width_m"] - 0.5:
        raise SystemExit(f"aiw: garage cars reach {reach:.1f} m from the road edge, the pit strip is {pit['width_m']:.1f} m: "
                         "widen sections.<s>.pit.width_m (config/course.yaml) or lower the pits.* offsets (config/track.yaml)")
    entry = idx(p0 + 5.0)              # main-path waypoints where the lane
    exit_ = idx(p1 - 5.0)              # leaves and rejoins
    lane_s = np.arange(p0 + taper + 5.0, p1 - taper - 4.9, min(spacing, SPACING))
    m = len(lane_s)

    # ---- the fastest path: racing line and speed at every lap waypoint
    wE, wN, wZ, wH = (np.array([samp(a_, u) for u in stations]) for a_ in (E, N, Z, W / 2.0))
    if ai.get("racing_line", True):
        room = np.maximum(wH - ai.get("edge_margin_m", 1.3), 0.05)
        lo, hi = -room, room.copy()
        beside_pit = np.mod(stations - p0, lap) < pit["length_m"]   # stay off the pit side beside the strip
        if right > 0:
            hi[beside_pit] = 0.3
        else:
            lo[beside_pit] = -0.3
        if _MEMO.get("n") != n:                      # the same for every variant of one spacing
            _MEMO.clear()
            _MEMO["n"] = n
        if "line" not in _MEMO:
            _MEMO["line"] = racing_line(wE, wN, lo, hi, ai)
        off, re_, rn = _MEMO["line"]
    else:
        off = np.zeros(n)
        fe_, fn_ = np.roll(wE, -1) - np.roll(wE, 1), np.roll(wN, -1) - np.roll(wN, 1)
        re_, rn = fn_ / np.hypot(fe_, fn_), -fe_ / np.hypot(fe_, fn_)
    lx, ly, lz = wE + re_ * off, wN + rn * off, wZ + drop_v(stations, off)
    # corners the guides flag (config/track.yaml ai.caution): softer braking on the approach, slower apex
    brake_scale, corner_scale, flagged = np.ones(n), np.ones(n), 0
    caution = ai.get("caution") or {}
    notes = root / "data/pace_notes.csv"
    if caution.get("corners") and notes.exists():
        from restation import reference
        to_new = reference(cfg, root, work)
        map_s = np.array([float(r["map_station_m"]) for r in rows])
        for r in csv.DictReader(notes.open()):
            c = caution["corners"].get(r["corner"])
            if not c:
                continue
            s_new = float(to_new(float(r["station_m"]))[0]) if to_new is not None else float(r["station_m"])
            if not np.isfinite(s_new):
                continue
            here = s[int(np.argmin(np.abs(map_s - s_new)))]            # built station of the corner
            rel = np.mod(here - stations, lap)                         # metres still to go to the corner
            approach = rel < caution.get("approach_m", 250.0)
            brake_scale[approach] = np.minimum(brake_scale[approach], c.get("brake_scale", 1.0))
            near = np.minimum(rel, lap - rel) < caution.get("corner_m", 40.0)
            corner_scale[near] = np.minimum(corner_scale[near], c.get("speed_scale", 1.0))
            flagged += 1
    if "speed" not in _MEMO:
        careful = np.zeros(n, bool)
        for s_c, half_c in ai.get("crest_careful_at") or []:   # built stations, metres either side
            careful |= np.abs((stations - s_c + lap / 2) % lap - lap / 2) <= half_c
        flat = np.zeros(n, bool)
        sc = ai.get("speed_scale", 0.92)
        cap = np.full(n, np.inf)
        for s_c, half_c, *kph in ai.get("crest_flat_at") or []:      # [station, half, optional top speed kph]
            zone = np.abs((stations - s_c + lap / 2) % lap - lap / 2) <= half_c
            flat |= zone
            if kph:
                cap[zone] = np.minimum(cap[zone], kph[0] / 3.6 / sc)
        ref = None
        pr = ai.get("pace_reference") or {}
        if pr.get("enabled") and (root / pr["file"]).exists():
            # A third pace reference (0.20.0): where a filmed car is faster than our profile, the AI corner speed rises
            # towards it inside the named zones (built stations), no faster than max_lat_g. AI speed only, not the line.
            prow = list(csv.DictReader((root / pr["file"]).open()))
            ps = np.array([float(r["station_m"]) for r in prow])
            pv = np.array([float(r["kph"]) for r in prow]) / 3.6
            ref = np.full(n, np.nan)
            at_s = np.mod(stations, lap)
            for z0, z1, *_ in pr.get("zones") or []:
                zone = (at_s >= z0) & (at_s <= z1)
                ref[zone] = np.interp(at_s[zone], ps, pv) * pr.get("blend", 1.0) / sc
        _MEMO["speed"] = speed_profile(lx, ly, lz, ai, brake_scale, corner_scale, careful, flat, cap, ref)
    speed, corner, seg = _MEMO["speed"]
    lap_time = float((seg / ((speed + np.roll(speed, -1)) / 2)).sum())
    with (out / "ai_line.csv").open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["station_m", "offset_right_m", "half_width_m", "speed_kph", "corner_limit_kph"])
        for i in range(n):
            wr.writerow([f"{stations[i] % lap:.1f}", f"{off[i]:.2f}", f"{wH[i]:.2f}", f"{speed[i] * 3.6:.1f}", f"{corner[i] * 3.6:.1f}"])
    splits = [float(np.mod(x - org, lap)) for x in (info.get("sector_splits_m") or [org + lap / SECTORS, org + lap * 2 / SECTORS])]
    # The game measures the lap in 3D along the waypoints (10 Dec: 60,833 m against our plan 60,792 m), so scores,
    # lap_length and sector lengths are 3D running distance from the line (review-v16d 4); sectors are still chosen on plan
    seg3 = np.sqrt(np.diff(np.r_[wE, wE[:1]]) ** 2 + np.diff(np.r_[wN, wN[:1]]) ** 2 + np.diff(np.r_[wZ, wZ[:1]]) ** 2)   # wp_pos is the centreline
    plan_k, cum3 = np.r_[np.arange(n) * lap / n, lap], np.r_[0.0, np.cumsum(seg3)]
    lap3 = float(cum3[-1])
    to3 = lambda d: float(np.interp(d, plan_k, cum3))        # noqa: E731  plan distance from the line -> 3D
    from3 = lambda d: float(np.interp(d, cum3, plan_k))      # noqa: E731

    teams = max(1, math.ceil(cars / GARAGES))
    box_s = p0 + taper + 20.0 + np.arange(teams) * TEAM_SPACING_M
    into = float(((track.get("timing") or {}).get("gate") or {}).get("pit_into_lane_m", 0.0))   # the pit gates (build_track.py)
    if box_s[-1] + 22.0 > p1 - taper - into:    # last garage spot and the two AUX spots before xpitout
        sys.exit(f"pit strip too short for {teams} teams: lengthen sections.{section}.pit.length_m")
    if xl.get("enabled", False):
        # pit.exit_lane: every garage spot on the full strip, and the AUX spots (box row) where the strip still holds them
        if box_s[-1] + 5.0 > float(xl["from_m"]):
            sys.exit(f"aiw: the last garage spot ({box_s[-1] + 5.0:.0f} m) is past pit.exit_lane.from_m: lower team_spacing_m")
        w_aux = float(pit_strip_width(pit_cfg, np.mod(box_s[-1] + 21.0 - p0, lap)))
        if w_aux < box_m + 1.0 + 0.5:
            sys.exit(f"aiw: the last AUX spot ({box_s[-1] + 21.0:.0f} m) is where the strip is {w_aux:.1f} m wide: lower team_spacing_m")

    L = []
    a = L.append
    a("//[[gMa1.002f (c)2015    ]] [[ generated by rf2-mountaincourse pipeline/aiw.py ]]")
    a("[Features]")
    a("pitlanes=1")
    a(f"startinggrid={cars}")
    a(f"pitspots={teams}")
    a(f"garagespots={GARAGES}")
    a("auxspots=%d" % (8 if o["aux"] == "two" else 0))
    a("acceptabledriverlinenoise=0.500000")
    a(f"StartingStretch={float(ai.get('starting_stretch_m', 20.0)):.6f}")   # 20 in the stock and working files
    paths = ("FASTEST", "LEFT", "RIGHT", "BLOCK") if o["block_path"] else ("FASTEST", "LEFT", "RIGHT")
    for name in paths:   # the steward lines cars up on BLOCK at the start
        a(f"definepath={name}")
        a(f"pathtime={lap_time:.4f}")        # every path carries the same speeds
    a("")

    grid = []
    first = gridcfg.get("first_row_m", 10.0)
    single = gridcfg.get("pattern", "pairs") == "single_file"
    for i in range(cars):
        if single:                                       # one behind the other down the middle of the road
            st, side_ = -first - i * GRID_ROW_M, 0.0
        else:                                            # two staggered columns, pole on the driver's right
            st = -first - (i // 2) * GRID_ROW_M - (i % 2) * GRID_ROW_M / 2
            side_ = GRID_SIDE_M if i % 2 == 0 else -GRID_SIDE_M
        st += org                                        # behind the timing line, not station 0
        pos, f, _, _ = beside(st, side_)
        grid.append((pos, yaw_of(f[0], f[2]), st, side_))
    for tag in ("GRID", "ALTGRID", "TELEPORT"):      # an empty block crashes the game
        a(f"[{tag}]")
        for i, (pos, yaw, _, _) in enumerate(grid):
            a(f"GridIndex={i}")
            a("Pos=(%.3f,%.3f,%.3f)" % pos)
            a(f"Ori=(0.000,{yaw:.3f},0.000)")
        a("")

    a("[PITS]")
    boxes = []
    for i, bs in enumerate(box_s):
        half = at(bs)[3]
        pos, f, _, _ = beside(bs, box_off(half))
        pos = on_strip(bs, box_off(half), pos)                             # the strip continues the road plane
        yaw = yaw_of(f[0], f[2])
        boxes.append((bs, pos, yaw))
        a(f"TeamIndex={i}")
        a("PitPos=(%.3f,%.3f,%.3f)" % pos)
        a(f"PitOri=(0.000,{yaw:.3f},0.000)")
        for g in range(GARAGES):
            gs = bs + (g - 1) * 5.0                # a row behind the box, 2.4 m further from the road, on the strip (review-v16g:
            gp, gf, _, gh = beside(gs, gar_off(at(gs)[3]))                 # beside it they overlapped the box by 1.85 m)
            gp = on_strip(gs, gar_off(gh), gp)
            a("GarPos=(%d,%.3f,%.3f,%.3f)" % (g, gp[0], gp[1], gp[2]))
            a("GarOri=(%d,0.000,%.3f,0.000)" % (g, yaw_of(gf[0], gf[2])))
    a("")

    if o["aux"] != "none":                   # every working file: auxspots=8 and two spots (safety car, off the road)
        a("[AUX]")
        if o["aux"] == "two":
            for i in range(2):
                st_aux = box_s[-1] + 15.0 + i * 6.0             # after the last garage, inside both pit gates (review-v16f)
                apos, af, _, ah = beside(st_aux, box_off(at(st_aux)[3]))
                apos = on_strip(st_aux, box_off(ah), apos)
                a(f"LocationIndex={i}")
                a("Pos=(%.3f,%.3f,%.3f)" % apos)
                a(f"Ori=(0.000,{yaw_of(af[0], af[2]):.3f},0.000)")
        a("")

    a("[Waypoint]")
    a(f"trackstate={o['trackstate']}")
    a("drivinglines=1")
    a("autogengridf=(-1.0,11.00)")        # -1: use the [GRID] spots above, do not generate a grid from the path
    a("autogenaltgridf=(-1.0,8.00)")
    stubs = o["box_stubs"] != "none"
    n_grid = 2 * cars if o["grid_branches"] else 0
    n_all = n + m + n_grid + (2 * teams if stubs else 0)
    tele = "teleportwp=(%s)" % ((n - 3) % n if o["teleportwp"] == "near_line" else o["teleportwp"])
    if o["header_order"] == "stock":
        a(tele)
        a(f"pitlanepaths={o['pitlanepaths']}")
        a(f"number_waypoints={n_all}")
    else:
        a(f"number_waypoints={n_all}")
        a(tele)
        a(f"pitlanepaths={o['pitlanepaths']}")
    a(f"lap_length={lap3:.6f}")
    a(f"sector_1_length={to3(splits[0]):.6f}")
    a(f"sector_2_length={to3(splits[1]):.6f}")
    a(f"LeftHandedPits={0 if right > 0 else 1}")
    a(f"FuelUse={max(10000.0, lap * 15.5):.6f}")
    if o["header_keys"]:
        a("DelayPitCrewLoad=0")
        a("ultracarefulyellow=0")
        a("SafetyCarReleaseDist=(0.8500, 0.9500)")
    a("AIBrakingStiffness=(%.4f,%.4f,%.4f)" % tuple(ai.get("braking_stiffness", (0.85, 0.85, 0.80))))
    if o["header_keys"]:
        a("AIDraftStickiness=(4.0000)")
    a("slowwhenpushed=1.00")
    a(f"LaneSpacing={float(ai.get('lane_spacing_m', 4.5)):.2f}")
    wmb = ai.get("worst_mid_best_adjust", (0.80, 0.98, 1.16))
    a(f"WorstAdjust=({wmb[0]:.4f})")
    a(f"MidAdjust=({wmb[1]:.4f})")
    a(f"BestAdjust=({wmb[2]:.4f})")
    a("AIRange=(0.1000)")
    a("AISpec=(0.0000,0.0000,1.0000,0.0000)")

    rev_at = reverb_lookup(out, root, lap) if o["reverb"] else (lambda s: "0")

    def waypoint(pos, f, r, offs, widths, speed, score, branch, bits, in_pit, ptrs, timing=None, rise=0.0):
        """`timing` = (seconds to the next waypoint, speed in m/s) per path, as the stock files have on
        every racing-line waypoint; without it the AI has no speed and never moves. Pit-lane waypoints
        carry -1, -1, also as the stock files do. `rise`: the surface's rise per metre to the right
        (road.crossfall_table), so wp_normal is the banked road's normal; 0 = level across, as 0.35.1."""
        pitch = -math.atan2(f[1], math.hypot(f[0], f[2]))
        yaw = yaw_of(f[0], f[2])
        up = np.cross([r[0], rise, r[1]], f)            # right x forward, in the game's left-handed axes
        up = up / np.linalg.norm(up) * (1 if up[1] > 0 else -1)
        a("wp_pos=(%.4f,%.4f,%.4f)" % pos)
        a("wp_perp=(%.4f,0.0000,%.4f)" % r)
        a("wp_normal=(%.4f,%.4f,%.4f)" % tuple(up))
        for pi, off in enumerate(offs):
            t_next, v_path = timing[pi] if timing else (-1.0, -1.0)
            a("wp_pathinfo2=(%d,%.4f,%.4f,%.4f)" % (pi, off, t_next, v_path))
            a("wp_oriantation=(%d,%.4f,%.4f,0.0000)" % (pi, pitch, yaw))
            a("wp_pathflags=(%d,0)" % pi)
        a("wp_width=(%.3f,%.3f,%.3f,%.3f)" % widths[:4])
        a("wp_dwidth=(%.3f,%.3f,0.000,0.000)" % widths[4:])
        a("wp_lockedAlpha=(0)")
        a("wp_test_speed=(%.6f)" % speed)
        a(f"wp_reverb=({rev_at(from3(score[1]) + org)})")   # zones are keyed by station; the score counts from the line
        a("wp_score=(%d,%.3f)" % score)
        a("wp_wpse=(0,0)")
        a("wp_branchID=(%d)" % branch)
        a("wp_bitfields=(%d)" % bits)
        a("wp_pitlane=(%d)" % in_pit)
        a("WP_PTRS=(%d,%d,%d,%d)" % ptrs)

    def score(station):
        d = float(np.mod(station - org, lap))
        if d < 1e-3:        # on the line: stock files score it as the last sector, just short of the lap length,
            return 2, lap3 - 0.05   # LochDrummond_Long wp 0 = (2,3274.210) of 3274.264. Ours wrote (0,0.000) and the game put
        return (0 if d < splits[0] else 1 if d < splits[1] else 2), to3(d)   # the grid at ld -2..0 m (Run 14)

    # the paths: the racing line, one either side of it that stays inside the road, and BLOCK
    side_w = np.minimum(ai.get("side_paths_m", 1.5), wH / 2)
    lim_ = np.maximum(wH - 1.0, 0.0)
    path_off = np.array([off, np.clip(off - side_w, -lim_, lim_), np.clip(off + side_w, -lim_, lim_),
                         off][:len(paths)])             # BLOCK: the racing line again
    path_t = []
    for po in path_off:                                 # seconds to the next waypoint along each path
        px, py = wE + re_ * po, wN + rn * po
        pz = wZ + drop_v(stations, po)
        d_next = np.sqrt((np.roll(px, -1) - px) ** 2 + (np.roll(py, -1) - py) ** 2 + (np.roll(pz, -1) - pz) ** 2)
        path_t.append(d_next / np.maximum(speed, 1.0))
    # grid branches (stock layout): spot k is branch 2+k, waypoints base_g+2k (the spot) and base_g+2k+1 (lead-in
    # 4.9 m behind it); the lead-in hangs off the racing-line waypoint about 12.5 m behind it (third pointer)
    base_g = n + m
    third = {}
    lead_from = {}
    if o["grid_branches"]:
        for k, (_, _, gst, _) in enumerate(grid):
            ri = idx(gst - 4.9 - 12.5)
            while ri in third or ri == entry:            # one branch per racing-line waypoint
                ri = (ri - 1) % n
            third[ri] = base_g + 2 * k + 1
            lead_from[k] = ri
    for i, st in enumerate(stations):                   # the lap itself: branch 0
        pos, f, r, half = at(st)
        dr = min(drivable, gap - 0.2) if beside_pit[i] else drivable   # escape corridor stops short of the pit gates
        waypoint(pos, f, r, tuple(float(po[i]) for po in path_off),       # (review-v16e: it overlapped xpitin by 0.9 m)
                 (half, half, half + legal, half + legal, half + dr, half + dr),
                 float(speed[i]), score(st), 0, 0,                     # wp_pitlane is 1 on every waypoint in the working files
                 1 if o["main_wp_pitlane"] else (1 if i == entry else 0),
                 ((i - 1) % n, (i + 1) % n, n if i == entry else third.get(i, -1), 0),
                 timing=[(float(pt[i]), float(speed[i])) for pt in path_t], rise=slope(st, 0.0))

    base = n + m + n_grid
    box_id0 = 2 + cars if (o["grid_branches"] and o["box_ids"] == "after_grid") else max(106, 2 + cars)
    lane_to_box = {}
    if stubs and o["box_links"] == "stock":
        for bi, (bs, _, _) in enumerate(boxes):
            nl = int(np.argmin(np.abs(lane_s - bs)))
            while nl in lane_to_box and nl > 0:
                nl -= 1
            lane_to_box[nl] = base + bi * 2 + 1            # the approach waypoint
    for j, st in enumerate(lane_s):                     # pit lane: branch 1, from `entry` to `exit_`
        half = at(st)[3]
        pos, f, r, _ = beside(st, lane_off_at(st, half))
        pos = on_strip(st, lane_off_at(st, half), pos)
        near = idx(st)
        waypoint(pos, f, r, (0.0, -1.0, 1.0, 0.0)[:len(paths)], (2.0, 2.0, 2.5, 2.5, 2.5, 2.5), -1.0, score(st), 1, 0,
                 1 if o["main_wp_pitlane"] else 0,
                 (entry if j == 0 else n + j - 1, exit_ if j == m - 1 else n + j + 1,
                  lane_to_box[j] if j in lane_to_box else near if o["pit_branch_ptr"] == "near" else -1, 1),
                 rise=slope(st, lane_off_at(st, half)))

    for k, (gpos, gyaw, gst, gside) in enumerate(grid if o["grid_branches"] else []):
        spot, lead = base_g + 2 * k, base_g + 2 * k + 1
        b_id = 2 + k
        lpos, lf, lr, _ = beside(gst - 4.9, gside)
        _, sf, sr, _ = at(gst)
        zero = (0.0, 0.0, 0.0, 0.0)[:len(paths)]
        wpos = (gpos[0], gpos[1] + (0.075 if o["stock_heights"] else 0.0), gpos[2])
        waypoint(wpos, sf, sr, zero, (1.8,) * 6, 0.0, score(gst), b_id, 1, 1, (lead, spot, -1, b_id), rise=slope(gst, gside))
        waypoint(lpos, lf, lr, zero, (1.8,) * 6, 0.0, score(gst - 4.9), b_id, 1, 1, (lead_from[k], spot, -1, b_id),
                 rise=slope(gst - 4.9, gside))

    for bi, (bs, bpos, _) in enumerate(boxes if stubs else []):          # each pit box: a stub off the lane, branches after the grid
        near_lane = int(np.argmin(np.abs(lane_s - bs)))
        half = at(bs)[3]
        lpos = beside(bs, lane_off(half))[0]
        _, f, r, _ = at(bs)
        mid = ((lpos[0] + bpos[0]) / 2, bpos[1], (lpos[2] + bpos[2]) / 2)
        box, appr = base + bi * 2, base + bi * 2 + 1          # stock order: the box, then its approach
        onward = n + near_lane + 1 if near_lane + 1 < m else exit_      # from the box back to the lane (v11), or to itself (v5)
        if o["box_stubs"] == "self":
            onward = box
        b_id = box_id0 + bi
        app_lane = next((jj for jj, t in lane_to_box.items() if t == appr), near_lane)
        stock = o["box_links"] == "stock"
        ahead = n + min(app_lane + 3, m - 1)                              # stock: lane waypoints ahead of the box
        bwp = (bpos[0], bpos[1] + (0.100 if o["stock_heights"] else 0.0), bpos[2])
        for pos, ptrs in ((bwp, (appr, onward, ahead + 1 if stock else -1)),
                          (mid, (n + app_lane, box, ahead if stock else -1))):
            waypoint(pos, f, r, (0.0, 0.0, 0.0, 0.0)[:len(paths)], (1.8, 1.8, 1.8, 1.8, 1.8, 1.8), 0.0, score(bs), b_id, 1, 1,
                     (ptrs[0], ptrs[1], ptrs[2], b_id), rise=slope(bs, box_off(half)))

    lay_dir = out / "rf2" / venue / layout
    lay_dir.mkdir(parents=True, exist_ok=True)
    target = Path(dest) if dest else lay_dir / f"{layout}.aiw"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(L) + "\n", newline="\r\n")
    if quiet:
        return target
    print(f"{n} lap waypoints, {m} pit lane waypoints, {teams} pit boxes, {cars} grid spots")
    print(f"pit layout {'boxes_at_wall' if at_wall else 'lane_at_wall'}, metres from the road edge: boxes {box_m:.2f}, "
          f"lane centre {lane_m:.2f} ({lane_w:.1f} wide), garages {gar_m:.2f}; boxes at stations "
          f"{box_s[0]:.0f} to {box_s[-1]:.0f} every {TEAM_SPACING_M:.1f} m; lane waypoints {lane_s[0]:.0f} to {lane_s[-1]:.0f}; "
          f"leaves the lap at waypoint {entry} ({stations[entry] % lap:.0f} m), rejoins at {exit_} ({stations[exit_] % lap:.0f} m)")
    mm, ss = divmod(lap_time, 60)
    print(f"racing line: up to {np.abs(off).max():.1f} m off the centre, at an edge limit for {100 * np.mean(np.abs(off) > wH - ai.get('edge_margin_m', 1.3) - 0.05):.0f} % of the lap")
    print(f"corners with caution from the pace notes: {flagged}")
    print(f"speed: {speed.min() * 3.6:.0f} to {speed.max() * 3.6:.0f} km/h, lap {int(mm)}:{ss:04.1f} "
          f"({lap / lap_time * 3.6:.0f} km/h, {lap / lap_time * 2.23694:.0f} mph average)")
    print(f"wrote {lay_dir.relative_to(work)}/{layout}.aiw")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("section", nargs="?", default="lap")
    ap.add_argument("--config", default=None)
    ap.add_argument("--variants", action="store_true", help="also write build/<section>/aiw_variants/<name>.aiw, one change each")
    a_ = ap.parse_args()
    main(a_.section, a_.config)
    if a_.variants:
        from project import read
        vdir = read(a_.config)[2] / "build" / a_.section / "aiw_variants"
        lines = ["Each file is the v12 .aiw with ONE thing changed. To test one: copy it over the .aiw in the",
                 "layout folder (keep the layout's file name), start a race with AI, note load / hang.", ""]
        for name, ch in VARIANTS.items():
            main(a_.section, a_.config, opts=ch, dest=vdir / f"{name}.aiw", quiet=True)
            lines.append(f"{name}.aiw: " + ", ".join(f"{k}={v}" for k, v in ch.items()))
        (vdir / "README.txt").write_text("\n".join(lines) + "\n")
        print(f"wrote {len(VARIANTS)} variants to {vdir}")
