"""Measure road and roadside dimensions from fixed onboard cameras, scaled by the car itself.

    python pipeline/video_measure.py            # data/road_picks.yaml -> data/road_width.csv

Method (flat-road pinhole model)
--------------------------------
For a camera at height h above a flat road, with the horizon (vanishing point of the road edges)
at image row y_vp, a point on the road at image row y lies at distance Z = f*h / (y - y_vp), and a
horizontal span of dx pixels at that row is   W = dx * h / (y - y_vp).
The focal length cancels, so a width needs only the camera height and the vanishing row, and the
vanishing row is measured in each frame from two road lines (so car pitch under braking is handled).
A vertical object standing on the road edge (wall, kerb face, hedge) with its foot at row y_b and
its top at row y_t is   H = h * (y_b - y_t) / (y_b - y_vp).

The camera height comes from the car: the roof camera sits on a 2011 Subaru WRX STI saloon
(GV, roof 1.470 m, width 1.795 m, track 1.530 / 1.540 m; Subaru spec sheet), plus the mount.

Each pick in data/road_picks.yaml gives, for one frame, two lines (for the vanishing point) and the
x positions of features along one image row. Errors are estimated by Monte Carlo over the camera
height, pick precision and lens distortion; results go to data/road_width.csv with a 1-sigma error.
Use straight, level stretches only: on a bend or a crest the flat-road model breaks down.
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
PICKS = ROOT / "data" / "road_picks.yaml"
OUT = ROOT / "data" / "road_width.csv"

CAMERAS = {
    # height_m: camera above the road; sd: its uncertainty (mount height, suspension, ride on bumps)
    "roof": {"height_m": 1.53, "sd": 0.06,
             "note": "roof-front mount looking over the bonnet: WRX STI roof 1.470 m + about 6 cm mount"},
}
PIX_SD = 4.0          # pick precision, pixels (1280x720 frames)
DISTORTION_SD = 0.03  # residual lens distortion, as a fraction of the measured width


def intersect(l1, l2):
    """Intersection of two image lines, each given as ((x1, y1), (x2, y2))."""
    (x1, y1), (x2, y2) = l1
    (x3, y3), (x4, y4) = l2
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-9:
        raise ValueError("lines are parallel")
    a = x1 * y2 - y1 * x2
    b = x3 * y4 - y3 * x4
    return ((a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d)


def ground_width(dx_px: float, row: float, y_vp: float, h: float) -> float:
    return dx_px * h / (row - y_vp)


def object_height(y_base: float, y_top: float, y_vp: float, h: float) -> float:
    return h * (y_base - y_top) / (y_base - y_vp)


def camera_horizon(picks: list[dict], camera="roof") -> tuple[float, float]:
    """The fixed camera's horizon row: median of the per-frame vanishing rows, with its spread.
    Using it instead of each frame's own lines cuts the largest error (short line segments give a
    poorly fixed vanishing point); the spread covers pitch changes on a level road."""
    ys = [intersect(*[tuple(map(tuple, l)) for l in p["lines"]])[1]
          for p in picks if p.get("camera", "roof") == camera and "lines" in p]
    if not ys:
        raise ValueError("no picks with lines to fix the horizon")
    return float(np.median(ys)), max(float(np.std(ys)), 5.0)


def measure_pick(p: dict, horizon: tuple[float, float], n=4000, rng=None) -> dict:
    """Returns the measured spans for one pick, with Monte Carlo 1-sigma errors."""
    rng = rng or np.random.default_rng(0)
    cam = CAMERAS[p.get("camera", "roof")]
    xs = {k: float(v) for k, v in p["row_x"].items()}
    row = float(p["row"])
    spans = p.get("spans", {"road_width_m": ["left_edge", "right_edge"]})
    out = {}
    samples = {k: [] for k in spans}
    for _ in range(n):
        yv = rng.normal(*horizon)
        h = rng.normal(cam["height_m"], cam["sd"])
        dist = 1 + rng.normal(0, DISTORTION_SD)
        jx = {k: v + rng.normal(0, PIX_SD) for k, v in xs.items()}
        for name, (a, b) in spans.items():
            samples[name].append(ground_width(abs(jx[b] - jx[a]), row, yv, h) * dist)
    y_vp = horizon[0]
    for name, (a, b) in spans.items():
        nominal = ground_width(abs(xs[b] - xs[a]), row, y_vp, cam["height_m"])
        out[name] = (round(nominal, 2), round(float(np.std(samples[name])), 2))
    out["y_vp"] = round(y_vp, 1)
    return out


def lap_to_station():
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    import video_reference as vr
    course = vr.load_course()
    lay = vr.load_layout()
    lm = {l["name"]: l["station_m"] for l in vr.landmark_stations(course)}
    s, t = vr.speed_model(course)
    return vr.time_to_station([(float(a["lap_s"]), vr.resolve_at(a, lm)) for a in lay["lap"]["anchors"]], s, t)


def main():
    cfg = yaml.safe_load(PICKS.read_text())
    f = lap_to_station()
    horizon = camera_horizon(cfg["picks"])
    print(f"roof camera horizon row {horizon[0]:.0f} +/- {horizon[1]:.0f} px")
    rows = []
    for p in cfg["picks"]:
        if p.get("station_m") is None and p.get("lap_s") is not None:
            p["station_m"] = round(float(f(p["lap_s"])))
        m = measure_pick(p, horizon)
        for name, val in m.items():
            if name == "y_vp":
                continue
            rows.append({"station_m": p.get("station_m"), "part": p["part"], "t_s": p["t_s"],
                         "lap_s": p.get("lap_s"), "quantity": name, "value_m": val[0], "sd_m": val[1],
                         "y_vp": m["y_vp"], "note": p.get("note", "")})
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
