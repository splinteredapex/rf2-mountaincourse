"""Road crossfall from the 2022 road-car film, read from true verticals (crossfall work, 15 Dec 2026).

    python tools/film_crossfall.py extract [--fps 5] [--workers 8]   # video -> out/crossfall/segments_*.npz
    python tools/film_crossfall.py fit                               # -> out/crossfall/film_roll.csv (+ film_roll_frames.csv)
    python tools/film_crossfall.py overlay --n 24                    # frames with the verticals drawn, out/crossfall/overlay/

The camera is fixed inside the car (work/video_car2022/car2022_raw.mp4, 1920 x 1080, 30 fps; docs/film-2022-car.md).
True verticals in the picture (poles, building corners, door and window edges, gateposts) all point at the vertical
vanishing point, so their lean in the frame gives the camera's roll against gravity:

    roll_left_up = road crossfall in the left lane (tilt - crown) + body roll + camera mount constant
                   (+ the rolling-shutter skew while the car yaws, see below)

Sign convention (task brief, the code's `tilt`): + = the LEFT side up. A segment's lean is measured top-to-the-right
positive; a camera whose left side is up sees verticals with their tops to the left, so roll = -lean at the centre.

Model per segment at (px, py) from the principal point (y down), with world-up in camera coordinates (a, -1, c):
    lean = atan2(f a - px c, f + py c)       (exact pinhole; a = -tan(roll), c carries the pitch)
plus a global lens term k (barrel distortion bends an off-centre vertical by about 2 k px py / f^2).
Fit by iteratively reweighted least squares with a Tukey biweight, length-weighted, per window of road.

Not done here, on purpose (the next agent tests this series blind against the car runs): no use of the phone's
accelerometer roll, out/car_runs/roll*, camber*, data/crossfall_measured_*. Body roll is reported separately from a
prior (ESTIMATED), never fitted on the course's bends.

Nothing from the film is committed: frames, segments and overlays stay in out/crossfall (out/ is not in git).
The output is keyed by course station only (map_station_m), no film times.
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / "work/video_car2022/car2022_raw.mp4"
OUT = ROOT / "out/crossfall"
FILM = "video_car2022"
T0, T_END = 15.0, 3228.5          # station 0 and the Nook (FILM_END in tools/film_survey.py)
W, H = 1920, 1080
CX, CY = W / 2, H / 2
F_PX = 1500.0                     # focal length, px: ESTIMATED (26 mm-equivalent phone lens plus a stabiliser crop)
MAX_LEAN_DEG = 20.0               # segments kept as candidate verticals
MIN_LEN_PX = 25.0                 # stored; fence and marker posts on the Mountain are 25-60 px tall
HORIZON_Y = 860.0                 # stored: everything above the dashboard band; the road's own lines are dropped at fit
                                  # time by the vanishing-point zone (prepare). A first run kept only lines reaching above
                                  # row 500 and lost every fence and marker post below the horizon (15 Dec).
DASH_ROI = (1000, 900, 1920, 1080)   # x0, y0, x1, y1: the bonnet edge and scuttle vent, fixed to the car
FOG = (46200.0, 54800.0)          # thick hill fog, docs/film-2022-car.md section 1 (SEEN)


# ---------------------------------------------------------------- geometry

def lean_deg(x1, y1, x2, y2):
    """Lean of a segment from the image vertical, degrees, top-to-the-right positive (image y down)."""
    x1, y1, x2, y2 = (np.asarray(v, float) for v in (x1, y1, x2, y2))
    top_x = np.where(y1 < y2, x1, x2)
    bot_x = np.where(y1 < y2, x2, x1)
    dy = np.abs(y2 - y1)
    return np.degrees(np.arctan2(top_x - bot_x, dy))


def predict_lean(px, py, a, c, f=F_PX):
    """Exact pinhole lean (deg) of a world vertical through image point (px, py) (from the principal point, y down)
    when world-up in camera coordinates is proportional to (a, -1, c)."""
    px, py = np.asarray(px, float), np.asarray(py, float)
    return np.degrees(np.arctan2(f * a - px * c, f + py * c))


def roll_from_a(a):
    """Camera roll, left side up, degrees, from a = up_x / -up_y."""
    return -np.degrees(np.arctan(a))


def project_vertical(roll_left_up_deg, pitch_down_deg, x_world, z_world, y0=-1.0, y1=3.0, cam_h=1.2, f=F_PX):
    """Synthetic test helper: image end points of a world vertical (x right, z ahead, y up from the road) seen by a
    camera cam_h above the road, pitched down and rolled left-side-up. Returns (u1, v1, u2, v2) in pixels."""
    r, p = math.radians(roll_left_up_deg), math.radians(pitch_down_deg)
    # world -> camera: camera axes x right, y down, z forward.
    def cam(xw, yw, zw):
        X, Y, Z = xw, -(yw - cam_h), zw                          # y down, at the camera height
        Y, Z = Y * math.cos(p) - Z * math.sin(p), Y * math.sin(p) + Z * math.cos(p)   # pitch down: the view tips down
        # left side up = the camera turns clockwise seen from behind; the world turns the other way in the frame
        X, Y = X * math.cos(r) + Y * math.sin(r), -X * math.sin(r) + Y * math.cos(r)
        return CX + f * X / Z, CY + f * Y / Z
    u1, v1 = cam(x_world, y0, z_world)
    u2, v2 = cam(x_world, y1, z_world)
    return u1, v1, u2, v2


# ---------------------------------------------------------------- the robust fit

def fit_roll(px, py, lean, w=None, f=F_PX, k_lens=0.0, c_scale=4.685, iters=12, min_n=6, c_fixed=None):
    """Robust fit of (a, c) to segment leans (deg). Returns dict(roll, sigma, n, inliers, c, resid_scale) or None.

    Linearised Gauss-Newton on the exact model with Tukey biweight; the lens term k_lens * px * py / f^2 (deg) is
    removed from the leans first. w: prior weights (1 / variance). c_fixed: hold the pitch term (fit roll only).
    sigma: the sandwich standard error of roll, as if every segment were independent (it is not: see cmd_fit)."""
    px, py, lean = (np.asarray(v, float) for v in (px, py, lean))
    n = len(lean)
    if n < min_n:
        return None
    w0 = np.ones(n) if w is None else np.asarray(w, float)
    w0n = w0 / np.median(w0)
    y = lean - k_lens * px * py / f ** 2
    # start: median lean, no pitch term
    a = math.tan(math.radians(-0.0 + float(np.median(y))))
    c = 0.0 if c_fixed is None else float(c_fixed)
    nf = 2 if c_fixed is None else 1
    ridge = np.diag([1e-9, 1e-3])[:nf, :nf]
    wt = w0.copy()
    scale = None
    for _ in range(iters):
        pred = predict_lean(px, py, a, c, f)
        r = y - pred
        z = r * np.sqrt(w0n)                          # residual in units of the segment's own expected scatter
        mad = 1.4826 * np.median(np.abs(z - np.median(z))) + 1e-6
        scale = max(mad, 0.3)                         # never trust a scale below 0.3 deg (pole and edge noise)
        u = z / (c_scale * scale)
        wt = w0 * np.where(np.abs(u) < 1, (1 - u ** 2) ** 2, 0.0)
        if (wt > 0).sum() < min_n:
            return None
        # Jacobian, deg per unit a and c
        eps = 1e-5
        ja = (predict_lean(px, py, a + eps, c, f) - pred) / eps
        jc = (predict_lean(px, py, a, c + eps, f) - pred) / eps
        J = np.c_[ja, jc][:, :nf]
        A = J.T @ (J * wt[:, None]) + ridge          # weak ridge on c (pitch): it is poorly held by few columns
        b = J.T @ (wt * r)
        try:
            sol = np.linalg.solve(A, b)
        except np.linalg.LinAlgError:
            return None
        da, dc = float(sol[0]), (float(sol[1]) if nf == 2 else 0.0)
        a, c = a + da, c + dc
        if abs(da) < 1e-7 and abs(dc) < 1e-6:
            break
    pred = predict_lean(px, py, a, c, f)
    r = y - pred
    inl = wt > 0
    # standard error of the roll: sandwich estimate with the biweight
    ja = (predict_lean(px, py, a + 1e-5, c, f) - pred) / 1e-5
    jc = (predict_lean(px, py, a, c + 1e-5, f) - pred) / 1e-5
    J = np.c_[ja, jc][:, :nf]
    A = J.T @ (J * wt[:, None]) + ridge
    try:
        Ai = np.linalg.inv(A)
    except np.linalg.LinAlgError:
        return None
    B = J.T @ (J * ((wt * r) ** 2)[:, None])
    cov = Ai @ B @ Ai
    da_ = math.sqrt(max(cov[0, 0], 0.0))
    droll = abs(math.degrees(math.atan(a + da_)) - math.degrees(math.atan(a)))
    return {"roll": float(roll_from_a(a)), "sigma": float(droll), "n": int(n), "inliers": int(inl.sum()),
            "a": float(a), "c": float(c), "resid_scale": float(scale)}


# ---------------------------------------------------------------- segment filters

def vertical_candidates(lines, max_lean=MAX_LEAN_DEG, min_len=MIN_LEN_PX, horizon_y=HORIZON_Y):
    """lines: (n, 4) x1 y1 x2 y2 (full-resolution px). Keep near-vertical segments that reach above the horizon row
    (the road and its paint lie below it) and stay out of the dashboard band."""
    if lines is None or len(lines) == 0:
        return np.zeros((0, 4))
    L = np.asarray(lines, float).reshape(-1, 4)
    x1, y1, x2, y2 = L.T
    ln = np.hypot(x2 - x1, y2 - y1)
    lean = lean_deg(x1, y1, x2, y2)
    top = np.minimum(y1, y2)
    bot = np.maximum(y1, y2)
    keep = (ln >= min_len) & (np.abs(lean) <= max_lean) & (top < horizon_y) & (bot < DASH_ROI[1] - 20)
    return L[keep]


# ---------------------------------------------------------------- extract (video -> segments)

def _gray(frame):
    import cv2
    return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)


# The scuttle edge at the foot of the windscreen (light above, the dark vent below), in DASH_ROI coordinates:
# y = DASH_P[0] x^2 + DASH_P[1] x + DASH_P[2], MEASURED on the median of 40 frames spread over the film.
DASH_P = (-8.10345381e-05, -1.22091517e-01, 1.83209516e+02)
DASH_X = np.arange(150.0, 890.0, 10.0)
DASH_XC = 520.0


def dash_candidates(gray_roi, search=40, min_step=1.5):
    """Light-to-dark steps down each sampled column near the reference edge: (column index, dy from the reference, strength)."""
    import cv2
    yr = np.polyval(DASH_P, DASH_X)
    g = cv2.GaussianBlur(gray_roi.astype(np.float32), (0, 0), 1.5)
    d = g[1:] - g[:-1]
    out = []
    for j, (x, y0) in enumerate(zip(DASH_X, yr)):
        a = max(int(y0 - search), 1)
        b = min(int(y0 + search), d.shape[0] - 2)
        if b - a < 3:
            continue
        col = -d[a:b, int(x) - 2:int(x) + 3].mean(axis=1)
        for i in range(1, len(col) - 1):
            if col[i] > min_step and col[i] >= col[i - 1] and col[i] >= col[i + 1]:
                den = col[i - 1] - 2 * col[i] + col[i + 1]
                off = -0.5 * (col[i + 1] - col[i - 1]) / den if den != 0 else 0.0
                out.append((j, a + i + off + 0.5 - y0, col[i]))
    return np.array(out, float).reshape(-1, 3)


def dash_fit(c, tol=1.5, tries=300, seed=0):
    """RANSAC line through the candidates' offsets: (rotation deg, shift px, columns used, rms px) or None.
    Rotation + = the edge's right end lower in the frame (the picture turned clockwise against the car)."""
    if len(c) < 10:
        return None
    rng = np.random.default_rng(seed)
    xs = DASH_X[c[:, 0].astype(int)] - DASH_XC
    dy = c[:, 1]
    best = None
    for _ in range(tries):
        i, k = rng.choice(len(c), 2, replace=False)
        if abs(xs[i] - xs[k]) < 200:
            continue
        m = (dy[k] - dy[i]) / (xs[k] - xs[i])
        b = dy[i] - m * xs[i]
        inl = np.abs(dy - (m * xs + b)) < tol
        sc = len(np.unique(c[inl, 0]))
        if best is None or sc > best[0]:
            best = (sc, inl)
    if best is None or best[0] < 20:
        return None
    inl = best[1]
    A = np.c_[xs[inl], np.ones(inl.sum())]
    m, b = np.linalg.lstsq(A, dy[inl], rcond=None)[0]
    res = dy[inl] - A @ np.array([m, b])
    return math.degrees(math.atan(m)), float(b), int(best[0]), float(res.std())


def dash_pose(gray):
    """The scuttle edge against its reference: (rotation deg, shift px, columns, rms px). The edge is fixed to the
    car body, so its rotation is the picture's rotation against the car (mount slip, holder swing or a stabiliser).
    car roll (left up) = camera roll from the verticals + this rotation."""
    x0, y0, x1, y1 = DASH_ROI
    r = dash_fit(dash_candidates(gray[y0:y1, x0:x1]))
    return r if r else (np.nan, np.nan, 0, np.nan)


def frame_yaw_px(g0, g1):
    """Sideways image shift (px, full resolution) of the upper band between two consecutive frames (1/30 s)."""
    import cv2
    a = cv2.resize(g0[120:520], None, fx=0.25, fy=0.25).astype(np.float32)
    b = cv2.resize(g1[120:520], None, fx=0.25, fy=0.25).astype(np.float32)
    win = cv2.createHanningWindow(a.shape[::-1], cv2.CV_32F)
    (dx, dy), resp = cv2.phaseCorrelate(a, b, win)
    return 4 * dx, 4 * dy, resp


def _extract_chunk(args):
    t_a, t_b, step_frames, idx = args
    import cv2
    cap = cv2.VideoCapture(str(VIDEO))
    fps = cap.get(cv2.CAP_PROP_FPS)
    f0 = int(round(t_a * fps))
    f1 = int(round(t_b * fps))
    f0 = f0 - f0 % step_frames + (step_frames if f0 % step_frames else 0)
    cap.set(cv2.CAP_PROP_POS_FRAMES, f0)
    lsd = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
    segs, frames = [], []
    fi = f0
    prev = None
    while fi <= f1:
        ok, fr = cap.read()
        if not ok:
            break
        g = _gray(fr)
        if (fi % step_frames) == 1 and prev is not None:   # the frame after a sampled one: image shift for yaw
            dx, dy, resp = frame_yaw_px(prev, g)
            frames[-1][5:8] = [dx, dy, resp]
        if fi % step_frames == 0:
            L = lsd.detect(g)[0]
            L = vertical_candidates(None if L is None else np.asarray(L).reshape(-1, 4))
            t = fi / fps
            for x1, y1, x2, y2 in L:
                segs.append((t, x1, y1, x2, y2))
            ang, sy, ncol, rms = dash_pose(g)
            frames.append([t, ang, sy, ncol, rms, np.nan, np.nan, np.nan, float(g[:500].mean()), len(L)])
            prev = g
        fi += 1
    out = OUT / f"segments_{idx:02d}.npz"
    np.savez_compressed(out, segs=np.array(segs, dtype=np.float32).reshape(-1, 5),
                        frames=np.array(frames, dtype=np.float64).reshape(-1, 10))
    return str(out), len(frames), len(segs)


def cmd_extract(args):
    from multiprocessing import Pool
    OUT.mkdir(parents=True, exist_ok=True)
    step = int(round(30 / args.fps))
    edges = np.linspace(T0, T_END, args.chunks + 1)
    jobs = [(edges[i], edges[i + 1] - 1e-3, step, i) for i in range(args.chunks)]
    with Pool(args.workers) as p:
        for out, nf, ns in p.imap_unordered(_extract_chunk, jobs):
            print(f"{out}: {nf} frames, {ns} segments", flush=True)


def load_segments():
    segs, frames = [], []
    for p in sorted(OUT.glob("segments_*.npz")):
        d = np.load(p)
        segs.append(d["segs"])
        frames.append(d["frames"])
    if not segs:
        sys.exit("fit: no out/crossfall/segments_*.npz; run extract first")
    S = np.concatenate(segs).astype(np.float64)
    Fr = np.concatenate(frames)
    return S[np.argsort(S[:, 0], kind="stable")], Fr[np.argsort(Fr[:, 0])]


# ---------------------------------------------------------------- course: station, speed, curvature

def film_station():
    """Film time -> map station, the one alignment model of tools/film_survey.py (anchors authoritative)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import film_survey
    al = film_survey.Alignment(FILM)
    return al.station


def course_curvature(step=2.0, smooth_m=20.0):
    """Map station grid and curvature (1/m, + = turning left) of data/course_centreline.csv."""
    from scipy.ndimage import gaussian_filter1d
    rows = list(csv.DictReader(open(ROOT / "data/course_centreline.csv")))
    s = np.array([float(r["station_m"]) for r in rows])
    e = np.array([float(r["easting"]) for r in rows])
    n = np.array([float(r["northing"]) for r in rows])
    keep = np.r_[True, np.diff(s) > 0.01]
    s, e, n = s[keep], e[keep], n[keep]
    g = np.arange(0.0, s[-1], step)
    ge, gn = np.interp(g, s, e), np.interp(g, s, n)
    ge = gaussian_filter1d(ge, smooth_m / step / 2, mode="nearest")
    gn = gaussian_filter1d(gn, smooth_m / step / 2, mode="nearest")
    hd = np.unwrap(np.arctan2(np.gradient(gn), np.gradient(ge)))
    k = np.gradient(hd, g)
    return g, gaussian_filter1d(k, smooth_m / step / 2, mode="nearest")


# ---------------------------------------------------------------- fit (segments -> roll per station)

PITCH_SIGMA = 0.01                 # ESTIMATED: error of the held pitch term (c), about 0.6 deg of camera pitch
BODY_ROLL_DEG_PER_G = (4.0, 1.5)   # ESTIMATED: road car, 2.5-5.5 deg/g typical; Chris's car measured 3.3-4.4 (section 2)
READOUT_S = (0.020, 0.010)         # ESTIMATED: phone rolling-shutter readout of a 1080p frame, 10-30 ms


def rs_skew_deg(yaw_rate, readout=READOUT_S[0], f=F_PX):
    """Lean (deg, top-to-right) of a true vertical when the camera yaws at yaw_rate (rad/s, + = turning left) during
    a top-to-bottom readout: the picture slides right while turning left, so the bottom rows sit further right and
    the top leans left. Returned as left-up roll it is + for a left turn (the same sign as body roll)."""
    shift = f * yaw_rate * readout                  # px between the top and the bottom row
    return np.degrees(np.arctan2(shift, H))         # as roll_left_up, deg


def car_roll(camera_roll_deg, dash_rot_deg):
    """The car body's roll (left side up) from the camera's roll against gravity (from the verticals) and the
    picture's rotation against the car (the scuttle edge, + = turned clockwise). Holds for a camera slipping on its
    mount and for a stabiliser turning the picture alike: both move the verticals and the scuttle edge together."""
    return camera_roll_deg + dash_rot_deg


DASH_MIN_COLS, DASH_MAX_RMS = 40, 1.2


def frame_dash(Fr, max_gap_s=0.35):
    """Per sampled frame the scuttle rotation (deg); frames where the edge was not found take the nearest good
    frames' value within max_gap_s, else NaN (their segments are dropped)."""
    t, rot = Fr[:, 0], Fr[:, 1].copy()
    good = (Fr[:, 3] >= DASH_MIN_COLS) & (Fr[:, 4] <= DASH_MAX_RMS) & np.isfinite(rot)
    if good.sum() < 2:
        return np.full(len(t), np.nan), good
    tg, rg = t[good], rot[good]
    filled = np.interp(t, tg, rg)
    i = np.clip(np.searchsorted(tg, t), 1, len(tg) - 1)
    gap = np.minimum(np.abs(t - tg[i - 1]), np.abs(tg[i] - t))
    filled[(~good) & (gap > max_gap_s)] = np.nan
    return filled, good


def seg_sigma(length_px, ybot_px):
    """Expected lean scatter (deg) of one segment, MEASURED on 3,000 frames' residuals (15 Dec): 1.6 deg at 50 px,
    0.95 at 75, 0.7 at 115, 0.55 at 190, 0.4 at 400 px; segments ending high in the frame (tree crowns) about 1.8 x."""
    return (0.35 + 60.0 / np.asarray(length_px, float)) * np.where(np.asarray(ybot_px) < -300, 1.8, 1.0)


def prepare(S, Fr, use_dash=True, min_len=MIN_LEN_PX, with_clean=False):
    """Segments -> (t, px, py, lean corrected to the car frame, weight = 1 / expected variance).
    Lean - scuttle rotation = car-frame lean. Drops the low middle of the frame (|px| < 300, bottom below 120 px above
    the centre): the far road's edges and walls run into the road's vanishing point there and read as leaning verticals
    (median residual -4 to -7 deg, 15 Dec)."""
    keep = S[:, 0] <= T_END
    S = S[keep]
    t = S[:, 0]
    x1, y1, x2, y2 = S[:, 1:5].T
    ln = np.hypot(x2 - x1, y2 - y1)
    lean = lean_deg(x1, y1, x2, y2)
    px = (x1 + x2) / 2 - CX
    py = (y1 + y2) / 2 - CY
    ybot = np.maximum(y1, y2) - CY
    ytop = np.minimum(y1, y2) - CY
    ok = (ln >= min_len) & ~road_zone(px, ybot, ytop)
    if use_dash:
        dash, _ = frame_dash(Fr)
        d_seg = np.interp(t, Fr[:, 0], dash)          # segments sit exactly on sampled frames
        ok &= np.isfinite(d_seg)
        lean = lean - np.nan_to_num(d_seg)            # roll = -lean, so this adds the scuttle rotation to the roll
    w = 1.0 / seg_sigma(ln, ybot) ** 2
    if with_clean:
        clean = (ln >= 40) & (ytop < -40)             # long and reaching above the horizon: the lens fit uses these
        return t[ok], px[ok], py[ok], lean[ok], w[ok], clean[ok]
    return t[ok], px[ok], py[ok], lean[ok], w[ok]


def road_zone(px, ybot, ytop):
    """True for segments that may be the road's own lines or kerbs: in the low middle of the frame, or wholly below
    the horizon near the frame's middle third, where lane lines and the far road edges run into the vanishing point."""
    return ((np.abs(px) < 300) & (ybot > -120)) | ((np.abs(px) < 520) & (ytop > 0) & (ybot > 60))


def per_frame(t, px, py, lean, w, k_lens, min_n=5, c_seg=None):
    """Roll per sampled frame (diagnostics only). c_seg: the pitch term per segment (held), else fitted per frame."""
    order = np.argsort(t, kind="stable")
    t, px, py, lean, w = t[order], px[order], py[order], lean[order], w[order]
    cs = None if c_seg is None else np.asarray(c_seg)[order]
    ft, start = np.unique(t, return_index=True)
    end = np.r_[start[1:], len(t)]
    rows = []
    for tt, a, b in zip(ft, start, end):
        r = fit_roll(px[a:b], py[a:b], lean[a:b], w[a:b], k_lens=k_lens, min_n=min_n,
                     c_fixed=None if cs is None else float(cs[a]))
        if r:
            rows.append((tt, r["roll"], r["sigma"], r["inliers"], r["resid_scale"]))
    return np.array(rows).reshape(-1, 5)


def course_grade(build_dir, step=2.0, smooth_m=30.0):
    """Map station grid and road grade (fraction, + = uphill in race direction) from a built lap's centreline.csv
    (height_asl_m by map_station_m). Used only to steady the camera-pitch term; None if there is no build."""
    from scipy.ndimage import gaussian_filter1d
    p = Path(build_dir) / "centreline.csv"
    if not p.exists():
        return None
    rows = list(csv.DictReader(open(p)))
    s = np.array([float(r["map_station_m"]) for r in rows])
    z = np.array([float(r["height_asl_m"]) for r in rows])
    o = np.argsort(s)
    s, z = s[o], z[o]
    keep = np.r_[True, np.diff(s) > 0.01]
    s, z = s[keep], z[keep]
    g = np.arange(0.0, s[-1], step)
    zg = gaussian_filter1d(np.interp(g, s, z), smooth_m / step / 2, mode="nearest")
    return g, np.gradient(zg, g)


def pitch_track(st, px, py, lean, w, k_lens, lap_end, grade=None, window=30.0, step=10.0, smooth_m=150.0):
    """The pitch term c along the course. A window whose verticals sit on one side of the picture cannot separate roll
    from pitch (15 Dec overlays: 6,500 m and 58,800 m read 5-11 deg off). c follows the camera's pitch, which is the
    mount's pitch plus the car's (about the road grade): fit c = c0 + gain * grade on windows with verticals on both
    sides, then a running median of what is left over smooth_m. Returns (grid, c, sigma of c, c0, gain, windows used)."""
    half = window / 2
    centres = np.arange(0.0, lap_end + 1e-6, step)
    order = np.argsort(st)
    sts = st[order]
    cs, ss = [], []
    for s0 in centres:
        a, b = np.searchsorted(sts, s0 - half), np.searchsorted(sts, s0 + half)
        idx = order[a:b]
        if len(idx) < 20:
            continue
        L, R = idx[px[idx] < -200], idx[px[idx] > 200]
        if len(L) < 8 or len(R) < 8 or min(w[L].sum(), w[R].sum()) < 0.25 * w[idx].sum():
            continue
        r = fit_roll(px[idx], py[idx], lean[idx], w[idx], k_lens=k_lens, min_n=20)
        if r and abs(r["c"]) < 0.4:
            cs.append(r["c"])
            ss.append(s0)
    cs, ss = np.array(cs), np.array(ss)
    if len(cs) < 20:
        return centres, np.zeros_like(centres), 0.05, 0.0, 0.0, len(cs)
    if grade is not None:
        gr = np.interp(ss, grade[0], grade[1])
        A = np.c_[np.ones(len(cs)), gr]
        m = np.ones(len(cs), bool)
        for _ in range(6):                              # robust: drop the worst residuals and refit
            coef = np.linalg.lstsq(A[m], cs[m], rcond=None)[0]
            res = cs - A @ coef
            m = np.abs(res) < 3 * 1.4826 * np.median(np.abs(res[m])) + 1e-6
        c0, gain = float(coef[0]), float(coef[1])

        def prior(s_):
            return c0 + gain * np.interp(s_, grade[0], grade[1])
    else:
        c0, gain = float(np.median(cs)), 0.0

        def prior(s_):
            return np.full(np.shape(s_), c0)
    res = cs - prior(ss)
    sm = np.array([np.median(res[np.abs(ss - s0) <= smooth_m]) if np.any(np.abs(ss - s0) <= smooth_m) else 0.0
                   for s0 in centres])
    c_grid = prior(centres) + sm
    resid = cs - np.interp(ss, centres, c_grid)
    sig_c = float(1.4826 * np.median(np.abs(resid - np.median(resid))))
    return centres, c_grid, sig_c, c0, gain, len(cs)


def cmd_fit(args):
    S, Fr = load_segments()
    station = film_station()
    t, px, py, lean, w, clean = prepare(S, Fr, use_dash=not args.no_dash, min_len=args.min_len, with_clean=True)
    st = station(t)
    dash, dash_good = frame_dash(Fr)
    print(f"segments {len(t)}; frames {len(Fr)}, scuttle edge found on {dash_good.mean():.1%}")
    lap_end = float(station(T_END))
    grade = course_grade(args.build)

    # lens term and pitch track, twice: each steadies the other
    k_lens = -1.0 if args.k_lens is None else args.k_lens
    for _ in range(2):
        cg, cc, sig_c, c0, gain, nbal = pitch_track(st, px, py, lean, w, k_lens, lap_end, grade)
        if args.k_lens is None:
            k_lens = estimate_lens_k(t, px, py, lean, w, c_seg=np.interp(st, cg, cc), mask=clean)
    print(f"lens term k = {k_lens:.2f} deg per (px py / f^2)")
    print(f"pitch term: c = {c0:+.4f} {gain:+.3f} x grade (+ running median {150:.0f} m); {nbal} balanced windows; "
          f"their scatter {sig_c:.4f} ({'grade from ' + str(args.build) if grade else 'no grade'})")
    np.save(OUT / "pitch_track.npy", np.c_[cg, cc])

    FR = per_frame(t, px, py, lean, w, k_lens, c_seg=np.interp(st, cg, cc))
    np.save(OUT / "frames_fit.npy", FR)               # with film times: scratch only, never committed

    g, kap = course_curvature()
    tf = Fr[:, 0]
    sf = station(tf)
    v_f = (station(tf + 0.5) - station(tf - 0.5)) / 1.0          # film speed, steady between anchors: ESTIMATED
    yaw_flow = Fr[:, 5] * 30.0 / F_PX                             # rad/s, picture slides right = turning left
    half = args.window / 2
    rows = []
    for s0 in np.arange(0.0, lap_end + 1e-6, args.step):
        if FOG[0] <= s0 <= FOG[1] and args.no_fog:
            continue
        sel = (st >= s0 - half) & (st < s0 + half)
        fsel = (sf >= s0 - half) & (sf < s0 + half)
        nfr = int(fsel.sum())
        k0 = float(np.interp(s0, g, kap))
        v0 = float(np.median(v_f[fsel])) if nfr else float("nan")
        ay = v0 * v0 * k0                                         # m/s^2 towards the bend centre, + = left-hander
        body = BODY_ROLL_DEG_PER_G[0] * ay / 9.81                 # a left-hander rolls the body out: left side up, +
        body_sig = abs(ay) / 9.81 * math.hypot(BODY_ROLL_DEG_PER_G[1], BODY_ROLL_DEG_PER_G[0] * 0.5)   # gain, and v^2 +-25 %
        yaw = v0 * k0
        rs = float(rs_skew_deg(yaw))
        rs_sig = abs(rs) * READOUT_S[1] / READOUT_S[0] + 0.25 * abs(rs)
        yf = yaw_flow[fsel & (Fr[:, 7] > 0.3)] if nfr else np.array([])
        dsel = dash[fsel] if nfr else np.array([])
        dsel = dsel[np.isfinite(dsel)]
        row = dict(map_station_m=round(float(s0), 1), roll_left_up_deg="", sigma_deg="", n_verticals=int(sel.sum()),
                   quality="none", road_left_up_deg="", road_sigma_deg="",
                   body_roll_deg=_r(body), body_roll_sigma_deg=_r(body_sig), rs_skew_deg=_r(rs), rs_skew_sigma_deg=_r(rs_sig),
                   speed_mps=_r(v0, 2), curv_1pm=_r(k0, 5), yaw_flow_rps=_r(float(np.median(yf)) if len(yf) else float("nan"), 4),
                   dash_rot_deg=_r(float(np.median(dsel)) if len(dsel) else float("nan")),
                   split_diff_deg="", fb_diff_deg="", resid_scale_deg="", n_frames=nfr, formal_sigma_deg="", c_err_deg="", pitch_c="")
        if sel.sum() >= args.min_n:
            c_here = float(np.interp(s0, cg, cc))
            r = fit_roll(px[sel], py[sel], lean[sel], w[sel], k_lens=k_lens, min_n=args.min_n, c_fixed=c_here)
            if r:
                # the two halves of the picture see different objects; the pitch term is held at the track's
                L, R = sel & (px < 0), sel & (px >= 0)
                rl = fit_roll(px[L], py[L], lean[L], w[L], k_lens=k_lens, min_n=5, c_fixed=c_here)
                rr = fit_roll(px[R], py[R], lean[R], w[R], k_lens=k_lens, min_n=5, c_fixed=c_here)
                split = (rl["roll"] - rr["roll"]) if (rl and rr) else float("nan")
                # front and back halves of the window: different frames, partly different objects
                Fh, Bh = sel & (st < s0), sel & (st >= s0)
                rf = fit_roll(px[Fh], py[Fh], lean[Fh], w[Fh], k_lens=k_lens, min_n=5, c_fixed=c_here)
                rb = fit_roll(px[Bh], py[Bh], lean[Bh], w[Bh], k_lens=k_lens, min_n=5, c_fixed=c_here)
                fb = (rf["roll"] - rb["roll"]) if (rf and rb) else float("nan")
                fb_sig = math.hypot(rf["sigma"], rb["sigma"]) if (rf and rb) else float("nan")
                # what an error in the held pitch term does here: the verticals' weighted mean column
                wi = w[sel]
                pm = float((wi * px[sel]).sum() / wi.sum())
                c_err = math.degrees(PITCH_SIGMA * abs(pm) / F_PX)
                row.update(roll_left_up_deg=_r(r["roll"]), n_verticals=r["inliers"], formal_sigma_deg=_r(r["sigma"], 4),
                           c_err_deg=_r(c_err), pitch_c=_r(c_here, 4),
                           split_diff_deg=_r(split), fb_diff_deg=_r(fb), resid_scale_deg=_r(r["resid_scale"]), _fb_sig=fb_sig)
        rows.append(row)

    # Calibrate the error. The formal error treats every segment as independent; it is not (the same pole is seen in
    # 20-40 frames, trees lean). The front and back halves of a window are different frames and partly different
    # objects: inflate the formal error by their typical z-score. Still optimistic where an object is seen from both
    # halves; the left-right split (pitch held) is kept as a harsher check. MEASURED on this film.
    fb = np.array([float(r["fb_diff_deg"]) if r["fb_diff_deg"] != "" else np.nan for r in rows])
    fs = np.array([r.get("_fb_sig", np.nan) for r in rows], float)
    sp = np.array([float(r["split_diff_deg"]) if r["split_diff_deg"] != "" else np.nan for r in rows])
    ok = np.isfinite(fb) & np.isfinite(fs) & (fs > 0)
    z = fb[ok] / fs[ok]
    infl = float(1.4826 * np.median(np.abs(z - np.median(z)))) if ok.sum() > 20 else 5.0
    infl = max(infl, 1.0)
    mad = lambda x: float(1.4826 * np.median(np.abs(x - np.median(x))))
    print(f"error inflation from the front/back halves: x{infl:.2f} (windows {int(ok.sum())}; front-back MAD "
          f"{mad(fb[ok]):.2f} deg; left-right MAD {mad(sp[np.isfinite(sp)]):.2f} deg)")
    # Second check, harsher: windows that do not overlap (one window length apart) on near-straight road, where the
    # crossfall should change little. Their differences against the errors so far give a second factor; it is applied
    # in full (it also holds any real change of crossfall along a straight, so the errors come out on the safe side).
    sig1 = np.array([math.hypot(float(r["formal_sigma_deg"]) * infl, float(r["c_err_deg"] or 0)) if r["formal_sigma_deg"] != ""
                     else np.nan for r in rows])
    rl_ = np.array([float(r["roll_left_up_deg"]) if r["roll_left_up_deg"] != "" else np.nan for r in rows])
    kk = np.array([float(r["curv_1pm"]) if r["curv_1pm"] != "" else np.nan for r in rows])
    lag = int(round(args.window / args.step))
    zs = []
    for i in range(len(rows) - lag):
        j = i + lag
        if all(np.isfinite(v) for v in (rl_[i], rl_[j], sig1[i], sig1[j])) and sig1[i] < 0.6 and sig1[j] < 0.6 \
                and abs(kk[i]) < 1 / 1500 and abs(kk[j]) < 1 / 1500:
            zs.append((rl_[j] - rl_[i]) / math.hypot(sig1[i], sig1[j]))
    zs = np.array(zs)
    infl2 = max(1.0, float(1.4826 * np.median(np.abs(zs - np.median(zs))))) if len(zs) > 20 else 1.0
    print(f"second factor from neighbouring windows on straights: x{infl2:.2f} ({len(zs)} pairs)")
    for r in rows:
        r.pop("_fb_sig", None)
        if r["formal_sigma_deg"] == "":
            continue
        sig = math.hypot(float(r["formal_sigma_deg"]) * infl, float(r["c_err_deg"] or 0)) * infl2
        r["sigma_deg"] = _r(sig)
        # The rolling-shutter skew is not subtracted: the sensor's readout direction (top-down or bottom-up) is unknown
        # and a high-pass test of roll against the frame-to-frame yaw found no effect (corr -0.01, 15 Dec). Its size
        # goes into the error instead.
        road = float(r["roll_left_up_deg"]) - float(r["body_roll_deg"] or 0)
        r["road_left_up_deg"] = _r(road)
        r["road_sigma_deg"] = _r(math.sqrt(sig ** 2 + float(r["body_roll_sigma_deg"] or 0) ** 2 + float(r["rs_skew_sigma_deg"] or 0) ** 2))
        n = int(r["n_verticals"])
        spl = float(r["split_diff_deg"]) if r["split_diff_deg"] != "" else float("nan")
        q = "good" if (n >= 30 and sig <= 0.3) else "fair" if (n >= 12 and sig <= 0.6) else "poor"
        fbd = float(r["fb_diff_deg"]) if r["fb_diff_deg"] != "" else float("nan")
        lrd = float(r["split_diff_deg"]) if r["split_diff_deg"] != "" else float("nan")
        if np.isfinite(fbd) and abs(fbd) > 3 * 2 * sig and q != "poor":
            q = "fair" if q == "good" else "poor"     # the window's halves disagree by more than 3 sigma of their difference
        if np.isfinite(fbd) and abs(fbd) > 5 * 2 * sig:
            q = "poor"
        if np.isfinite(lrd) and abs(lrd) > 3.0 + 6 * sig:
            q = "poor"                                   # the two sides of the picture disagree grossly
        s0 = float(r["map_station_m"])
        if FOG[0] <= s0 <= FOG[1] and q == "good":
            q = "fair"                                   # fog: only the near roadside is seen
        r["quality"] = q
    cols = list(rows[0].keys())
    with open(OUT / "film_roll.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols)
        wr.writeheader()
        wr.writerows(rows)
    q = [r["quality"] for r in rows]
    print({k: q.count(k) for k in ("good", "fair", "poor", "none")}, "of", len(rows), "windows")
    return rows


def _r(v, nd=3):
    return round(float(v), nd) if v is not None and np.isfinite(v) else ""


def estimate_lens_k(t, px, py, lean, w, max_frames=4000, c_seg=None, mask=None):
    """One lens-distortion constant for the film: regress per-frame residuals on px*py/f^2 (pitch held at c_seg,
    only the segments in mask)."""
    if mask is not None:
        t, px, py, lean, w = t[mask], px[mask], py[mask], lean[mask], w[mask]
        c_seg = None if c_seg is None else c_seg[mask]
    ft = np.unique(t)
    rng = np.random.default_rng(0)
    if len(ft) > max_frames:
        ft = np.sort(rng.choice(ft, max_frames, replace=False))
    X, Y, Wt = [], [], []
    order = np.argsort(t)
    ts = t[order]
    for tt in ft:
        a, b = np.searchsorted(ts, tt), np.searchsorted(ts, tt, side="right")
        idx = order[a:b]
        r = fit_roll(px[idx], py[idx], lean[idx], w[idx], min_n=8,
                     c_fixed=None if c_seg is None else float(c_seg[idx[0]]))
        if not r:
            continue
        res = lean[idx] - predict_lean(px[idx], py[idx], r["a"], r["c"])
        ok = np.abs(res) < 3 * r["resid_scale"]
        X.append(px[idx][ok] * py[idx][ok] / F_PX ** 2)
        Y.append(res[ok])
        Wt.append(w[idx][ok])
    X, Y, Wt = np.concatenate(X), np.concatenate(Y), np.concatenate(Wt)
    return float((Wt * X * Y).sum() / (Wt * X * X).sum())


# ---------------------------------------------------------------- overlay

def cmd_overlay(args):
    """Frames with the segments drawn: green = used (inlier), red = rejected by the robust fit, grey = dropped by the
    filters (road's vanishing point, or no scuttle edge). Cyan: the fitted vertical through the centre (camera frame).
    Magenta box: the scuttle edge's region, with the found edge in yellow. File names carry the station only."""
    import cv2
    S, Fr = load_segments()
    station = film_station()
    k_lens = args.k_lens if args.k_lens is not None else -1.06
    ft = np.unique(S[:, 0])
    ft = ft[ft <= T_END]
    fst = station(ft)
    if args.stations:
        want = [float(x) for x in args.stations.split(",")]
        times = [float(ft[np.argmin(np.abs(fst - w_))]) for w_ in want]
    else:
        rng = np.random.default_rng(args.seed)
        times = sorted(rng.choice(ft, args.n, replace=False))
    od = OUT / "overlay"
    od.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(VIDEO))
    dash, _ = frame_dash(Fr)
    tP, pxP, pyP, leanP, wP = prepare(S, Fr)
    PT = np.load(OUT / "pitch_track.npy") if (OUT / "pitch_track.npy").exists() else None
    for tt in times:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(tt * 30)))
        ok, fr = cap.read()
        if not ok:
            continue
        allL = S[S[:, 0] == tt, 1:5]
        m = tP == tt
        px, py, lean, w = pxP[m], pyP[m], leanP[m], wP[m]
        c_fix = float(np.interp(station(tt), PT[:, 0], PT[:, 1])) if PT is not None else None
        r = fit_roll(px, py, lean, w, k_lens=k_lens, min_n=3, c_fixed=c_fix)
        for a_, b_, c_, d_ in allL:
            cv2.line(fr, (int(a_), int(b_)), (int(c_), int(d_)), (150, 150, 150), 2)
        used = []
        for j in range(len(px)):
            res = lean[j] - k_lens * px[j] * py[j] / F_PX ** 2 - predict_lean(px[j], py[j], r["a"], r["c"]) if r else 0.0
            inl = r is not None and abs(res) * math.sqrt(w[j] / np.median(w)) < 4.685 * r["resid_scale"]
            used.append(inl)
        # redraw used segments in colour (match by midpoint)
        mids = np.c_[(allL[:, 0] + allL[:, 2]) / 2 - CX, (allL[:, 1] + allL[:, 3]) / 2 - CY]
        for j in range(len(px)):
            i_ = int(np.argmin(np.hypot(mids[:, 0] - px[j], mids[:, 1] - py[j])))
            a_, b_, c_, d_ = allL[i_]
            cv2.line(fr, (int(a_), int(b_)), (int(c_), int(d_)), (0, 255, 0) if used[j] else (0, 0, 255), 3)
        x0, y0_, x1_, y1_ = DASH_ROI
        cv2.rectangle(fr, (x0, y0_), (x1_, y1_), (255, 0, 255), 2)
        g = _gray(fr)
        dp = dash_fit(dash_candidates(g[y0_:y1_, x0:x1_]))
        if dp:
            yr = np.polyval(DASH_P, DASH_X) + dp[1] + math.tan(math.radians(dp[0])) * (DASH_X - DASH_XC)
            for xx, yy in zip(DASH_X, yr):
                cv2.circle(fr, (int(xx + x0), int(yy + y0_)), 3, (0, 255, 255), -1)
        if r:
            ang = math.radians(-(r["roll"] - float(np.interp(tt, Fr[:, 0], dash))))   # camera-frame roll for drawing
            cv2.line(fr, (int(CX - 500 * math.sin(ang)), int(CY + 500)), (int(CX + 500 * math.sin(ang)), int(CY - 500)), (255, 255, 0), 2)
        s_ = float(station(tt))
        txt = (f"{s_:.0f} m  used {sum(used)}/{len(px)}  car roll {r['roll']:+.2f}  scuttle {float(np.interp(tt, Fr[:, 0], dash)):+.2f}"
               if r else f"{s_:.0f} m  {len(px)} lines, no fit")
        cv2.putText(fr, txt, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (255, 255, 255), 3)
        name = od / f"ov_{s_:05.0f}.jpg"
        cv2.imwrite(str(name), cv2.resize(fr, (1280, 720)))
        print(name.name, txt)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("extract")
    e.add_argument("--fps", type=float, default=5.0)
    e.add_argument("--workers", type=int, default=8)
    e.add_argument("--chunks", type=int, default=32)
    f = sub.add_parser("fit")
    f.add_argument("--window", type=float, default=40.0)
    f.add_argument("--step", type=float, default=10.0)
    f.add_argument("--min-n", type=int, default=12)
    f.add_argument("--k-lens", type=float, default=None)
    f.add_argument("--build", default=str(ROOT.parents[2] / "build/lap") if (ROOT.parents[2] / "build/lap").exists() else str(ROOT / "build/lap"),
                   help="built lap whose centreline.csv gives the road grade (steadies the pitch term)")
    f.add_argument("--min-len", type=float, default=MIN_LEN_PX)
    f.add_argument("--no-fog", action="store_true", help="leave the fog stretch out altogether")
    f.add_argument("--no-dash", action="store_true", help="skip the scuttle-edge correction (camera frame, for checks)")
    o = sub.add_parser("overlay")
    o.add_argument("--n", type=int, default=24)
    o.add_argument("--seed", type=int, default=1)
    o.add_argument("--stations", default="", help="comma-separated map stations (nearest sampled frame)")
    o.add_argument("--k-lens", type=float, default=None)
    a = ap.parse_args(argv)
    {"extract": cmd_extract, "fit": cmd_fit, "overlay": cmd_overlay}[a.cmd](a)


if __name__ == "__main__":
    main()
