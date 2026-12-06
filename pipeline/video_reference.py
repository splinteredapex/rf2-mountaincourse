"""Turn an onboard lap video into station-keyed frames, so roadside features can be logged by position.

    python pipeline/video_reference.py frames  VIDEO.mp4 [--every 1.0] [--width 960]
    python pipeline/video_reference.py anchors                      # writes config/video_anchors.yaml to fill in
    python pipeline/video_reference.py sync                         # time -> station for every frame
    python pipeline/video_reference.py sheets  [--step 100] [--per-sheet 1000]
    python pipeline/video_reference.py transcript FILE              # commentary -> station-keyed lines
    python pipeline/video_reference.py check                        # validates data/roadside_reference.csv

Work files go to work/video/ (git-ignored). The only committed outputs are config/video_anchors.yaml
and data/roadside_reference.csv.

How the sync works
------------------
A few frames are matched by eye to named landmarks (config/landmarks.yaml), giving (time, station)
anchors. Between anchors the car does not travel at constant speed, so a simple point-mass lap model
(corner speed from centreline curvature, capped acceleration and braking) gives the *shape* of the
time-vs-distance curve, and each stretch is stretched to hit its two anchors exactly. With anchors
every few km this lands within roughly 20 to 60 m, which is plenty for walls, hedges and buildings.
Add an anchor wherever a sheet looks out of step (a junction or bridge is easy to spot).

The video is a reference for observation only. Nothing from it is copied into the track. A race lap is
on closed roads, so straw bales, air fences, marshal posts and banners are logged with race_only=1.
"""
from __future__ import annotations
import argparse, csv, json, shutil, subprocess, sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work" / "video"
CENTRELINE = ROOT / "data" / "course_centreline.csv"
LANDMARKS = ROOT / "config" / "landmarks.yaml"
ANCHORS = ROOT / "config" / "video_anchors.yaml"
REFERENCE = ROOT / "data" / "roadside_reference.csv"

# ---------------------------------------------------------------- reference schema
COLUMNS = ["station_from_m", "station_to_m", "side", "feature", "offset_m", "height_m",
           "continuity", "race_only", "confidence", "video_t_s", "notes"]
SIDES = {"L", "R", "B"}                       # driver's left / right in the race direction, B = both
CONTINUITY = {"continuous", "intermittent", "single"}
CONFIDENCE = {"high", "med", "low"}
FEATURES = {
    # boundaries: what the car would hit
    "stone_wall", "rendered_wall", "earth_bank", "hedge_bank", "hedge", "fence_wire", "fence_timber",
    "railings", "armco", "building_frontage", "kerb_footpath", "open_verge", "ditch", "rock_cutting",
    # openings
    "junction", "entrance", "bridge_parapet", "layby",
    # vegetation and land
    "trees_dense", "trees_sparse", "gorse_moor", "grass_field", "garden",
    # street furniture
    "lamp_post", "telegraph_pole", "road_sign", "bus_shelter", "phone_box", "post_box", "bench",
    "milestone", "pub_or_shop", "church", "house",
    # race-only (race_only must be 1)
    "straw_bales", "air_fence", "marshal_post", "banner", "spectator_fence", "temp_barrier",
}
RACE_ONLY = {"straw_bales", "air_fence", "marshal_post", "banner", "spectator_fence", "temp_barrier"}


# ---------------------------------------------------------------- course geometry
def load_course() -> pd.DataFrame:
    return pd.read_csv(CENTRELINE)


def resample(course: pd.DataFrame, step: float = 5.0):
    s = course.station_m.to_numpy()
    grid = np.arange(0.0, s[-1], step)
    x = np.interp(grid, s, course.easting.to_numpy())
    y = np.interp(grid, s, course.northing.to_numpy())
    return grid, x, y


def landmark_stations(course: pd.DataFrame) -> list[dict]:
    from pyproj import Transformer
    to_grid = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
    end = float(course.station_m.iloc[-1])
    named = course.dropna(subset=["name"])
    first = named.groupby("name").station_m.min()
    last = named.groupby("name").station_m.max()
    out = []
    for lm in yaml.safe_load(LANDMARKS.read_text())["landmarks"]:
        rec = {"name": lm["name"], "how": "", "snap_m": 0.0}
        if "station_m" in lm:
            rec["station_m"] = end if lm["station_m"] == "end" else float(lm["station_m"])
            rec["how"] = "fixed"
        elif "road" in lm:
            if lm["road"] not in first:
                print(f"  ! road '{lm['road']}' not on the centreline, skipped")
                continue
            rec["station_m"] = float(first[lm["road"]])
            rec["how"] = "road name"
        elif "road_end" in lm:
            if lm["road_end"] not in last:
                print(f"  ! road '{lm['road_end']}' not on the centreline, skipped")
                continue
            rec["station_m"] = float(last[lm["road_end"]])
            rec["how"] = "road name end"
        else:
            ex, ny = to_grid.transform(lm["lon"], lm["lat"])
            d = np.hypot(course.easting - ex, course.northing - ny)
            i = int(d.idxmin())
            rec["station_m"] = float(course.station_m[i])
            rec["snap_m"] = float(d[i])
            rec["how"] = "approx" if d[i] <= 150 else "APPROX, CHECK"
        out.append(rec)
    return sorted(out, key=lambda r: r["station_m"])


def speed_model(course: pd.DataFrame, step=5.0, a_lat=11.0, a_acc=4.0, a_brk=9.0, v_max=75.0):
    """Point-mass lap: returns (station grid, model time at each station). Only the shape matters."""
    s, x, y = resample(course, step)
    dx, dy = np.gradient(x), np.gradient(y)
    hd = np.unwrap(np.arctan2(dy, dx))
    kappa = np.abs(gaussian_filter1d(np.gradient(hd), 3)) / step
    v = np.minimum(v_max, np.sqrt(a_lat / np.maximum(kappa, 1e-6)))
    for i in range(1, len(v)):                        # acceleration limit
        v[i] = min(v[i], np.sqrt(v[i - 1] ** 2 + 2 * a_acc * step))
    for i in range(len(v) - 2, -1, -1):               # braking limit
        v[i] = min(v[i], np.sqrt(v[i + 1] ** 2 + 2 * a_brk * step))
    t = np.concatenate([[0.0], np.cumsum(step / np.maximum(0.5 * (v[1:] + v[:-1]), 1.0))])
    return s, t


def time_to_station(anchors: list[tuple[float, float]], s_grid, t_model):
    """anchors: (video_t, station). Returns a function mapping video time -> station."""
    anchors = sorted(anchors)
    if len(anchors) < 2:
        raise SystemExit("need at least two anchors with a time")
    vt = np.array([a[0] for a in anchors]); vs = np.array([a[1] for a in anchors])
    if np.any(np.diff(vs) <= 0):
        raise SystemExit("anchors must increase in both time and station")
    mt = np.interp(vs, s_grid, t_model)
    # Real time at each grid station: piecewise stretch of model time between anchors.
    seg = np.clip(np.searchsorted(vs, s_grid, side="right") - 1, 0, len(vs) - 2)
    scale = (vt[seg + 1] - vt[seg]) / (mt[seg + 1] - mt[seg])
    real_t = vt[seg] + (t_model - mt[seg]) * scale
    inside = (s_grid >= vs[0]) & (s_grid <= vs[-1])
    rt, rs = real_t[inside], s_grid[inside]

    def f(t):
        return np.interp(t, rt, rs, left=np.nan, right=np.nan)
    return f


# ---------------------------------------------------------------- commands
def cmd_frames(a):
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg not found")
    out = WORK / "frames"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    vf = f"fps=1/{a.every},scale={a.width}:-2"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(a.video), "-vf", vf, "-q:v", "3",
                    str(out / "f_%06d.jpg")], check=True)
    files = sorted(out.glob("f_*.jpg"))
    with open(WORK / "frames.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["file", "t_s"])
        for i, p in enumerate(files):
            w.writerow([p.name, round(i * a.every + a.every / 2, 3)])   # fps filter samples mid-interval
    (WORK / "source.json").write_text(json.dumps({"video": str(Path(a.video).resolve()), "every": a.every}))
    print(f"{len(files)} frames -> {out}")


def cmd_anchors(a):
    lms = landmark_stations(load_course())
    lines = ["# Video time (seconds from the start of the file) for each landmark you can see.",
             "# Leave t empty where you can't tell. Start and finish lines matter most.",
             "# Stations come from config/landmarks.yaml; 'APPROX, CHECK' ones need a look before use.",
             "video: ''", "anchors:"]
    for r in lms:
        lines.append(f"  - {{name: {json.dumps(r['name'])}, station_m: {r['station_m']:.0f}, t: null}}"
                     f"   # {r['how']}" + (f", snapped {r['snap_m']:.0f} m" if r['snap_m'] else ""))
    if ANCHORS.exists() and not a.force:
        print(f"{ANCHORS} exists; use --force to overwrite. Template:\n")
        print("\n".join(lines)); return
    ANCHORS.write_text("\n".join(lines) + "\n")
    print(f"wrote {ANCHORS}")
    for r in lms:
        print(f"  {r['station_m']:8.0f}  {r['name']:<20} {r['how']}" + (f" ({r['snap_m']:.0f} m)" if r['snap_m'] else ""))


def cmd_sync(a):
    course = load_course()
    cfg = yaml.safe_load(ANCHORS.read_text())
    anchors = [(float(x["t"]), float(x["station_m"])) for x in cfg["anchors"] if x.get("t") is not None]
    s, t = speed_model(course)
    f = time_to_station(anchors, s, t)
    fr = pd.read_csv(WORK / "frames.csv")
    fr["station_m"] = np.round(f(fr.t_s.to_numpy()), 1)
    fr.to_csv(WORK / "frames.csv", index=False)
    ok = fr.station_m.notna()
    print(f"{ok.sum()} of {len(fr)} frames placed, stations {fr.station_m.min():.0f} to {fr.station_m.max():.0f} m")
    # Check: implied average speed between anchors (catches a mistyped time).
    an = sorted(anchors)
    for (t0, s0), (t1, s1) in zip(an, an[1:]):
        kmh = (s1 - s0) / (t1 - t0) * 3.6
        flag = "  <- check" if not 40 <= kmh <= 260 else ""
        print(f"  {s0/1000:6.2f}-{s1/1000:6.2f} km  avg {kmh:5.0f} km/h{flag}")


def cmd_sheets(a):
    from PIL import Image, ImageDraw, ImageFont
    fr = pd.read_csv(WORK / "frames.csv").dropna(subset=["station_m"])
    if fr.empty:
        raise SystemExit("no synced frames: run sync first")
    out = WORK / "sheets"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    targets = np.arange(np.ceil(fr.station_m.min() / a.step) * a.step, fr.station_m.max(), a.step)
    pick = [fr.iloc[int(np.abs(fr.station_m - s).argmin())] for s in targets]
    font = ImageFont.load_default(size=22) if hasattr(ImageFont, "load_default") else None
    per = int(a.per_sheet // a.step)
    for k in range(0, len(pick), per):
        group = pick[k:k + per]
        ims = [Image.open(WORK / "frames" / r.file) for r in group]
        w, h = ims[0].size; cols = 2; rows = int(np.ceil(len(ims) / cols))
        sheet = Image.new("RGB", (w * cols, h * rows), "black")
        for j, (im, r) in enumerate(zip(ims, group)):
            x, y = (j % cols) * w, (j // cols) * h
            sheet.paste(im, (x, y))
            d = ImageDraw.Draw(sheet)
            label = f"{r.station_m/1000:.2f} km   t={r.t_s:.0f}s"
            d.rectangle([x, y, x + 300, y + 32], fill="black")
            d.text((x + 8, y + 4), label, fill="yellow", font=font)
        s0 = group[0].station_m
        sheet.save(out / f"sheet_{s0/1000:06.2f}km.jpg", quality=80)
    print(f"{len(list(out.glob('*.jpg')))} sheets -> {out}")


def parse_transcript(text: str) -> list[tuple[float, str]]:
    """Reads YouTube's 'Show transcript' copy-paste (time on its own line or before the text),
    or .srt / .vtt captions. Returns [(seconds, text)]."""
    import re
    ts = re.compile(r"^(?:(\d+):)?(\d{1,2}):(\d{2})(?:[.,](\d{1,3}))?")
    out: list[tuple[float, str]] = []
    pending = None
    for raw in text.splitlines():
        line = raw.strip().lstrip("\ufeff")
        if not line or line.isdigit() or line.upper().startswith("WEBVTT"):
            continue
        m = ts.match(line)
        if m:
            h, mi, se = int(m.group(1) or 0), int(m.group(2)), int(m.group(3))
            pending = h * 3600 + mi * 60 + se + (int(m.group(4).ljust(3, "0")) / 1000 if m.group(4) else 0)
            rest = line[m.end():]
            if "-->" in rest:                       # caption cue: text follows on later lines
                continue
            rest = rest.strip(" -\t")
            if rest:
                out.append((pending, rest)); pending = None
            continue
        if pending is not None:
            out.append((pending, line)); pending = None
        elif out:                                   # wrapped caption line
            out[-1] = (out[-1][0], out[-1][1] + " " + line)
    # captions often repeat rolling text; drop exact repeats
    dedup = [x for i, x in enumerate(out) if i == 0 or x[1] != out[i - 1][1]]
    return dedup


def cmd_transcript(a):
    course = load_course()
    cfg = yaml.safe_load(ANCHORS.read_text())
    anchors = [(float(x["t"]), float(x["station_m"])) for x in cfg["anchors"] if x.get("t") is not None]
    s, t = speed_model(course)
    f = time_to_station(anchors, s, t)
    lines = parse_transcript(Path(a.file).read_text(encoding="utf-8", errors="replace"))
    lms = landmark_stations(course)
    rows = []
    for tt, txt in lines:
        st = float(f(tt))
        near = [l["name"] for l in lms if not np.isnan(st) and l["station_m"] <= st]
        rows.append({"t_s": round(tt, 1), "station_m": None if np.isnan(st) else round(st),
                     "after_landmark": near[-1] if near else "", "text": txt})
    out = WORK / "commentary.csv"
    WORK.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"{len(rows)} lines, {sum(r['station_m'] is not None for r in rows)} placed on the course -> {out}")


def check_reference(path: Path = REFERENCE) -> list[str]:
    errs = []
    df = pd.read_csv(path, dtype=str).fillna("")
    if list(df.columns) != COLUMNS:
        return [f"columns must be {COLUMNS}"]
    for i, r in df.iterrows():
        row = i + 2
        try:
            s0, s1 = float(r.station_from_m), float(r.station_to_m)
            if s1 < s0: errs.append(f"row {row}: station_to before station_from")
        except ValueError:
            errs.append(f"row {row}: stations must be numbers")
        if r.side not in SIDES: errs.append(f"row {row}: side '{r.side}'")
        if r.feature not in FEATURES: errs.append(f"row {row}: unknown feature '{r.feature}'")
        if r.continuity not in CONTINUITY: errs.append(f"row {row}: continuity '{r.continuity}'")
        if r.confidence not in CONFIDENCE: errs.append(f"row {row}: confidence '{r.confidence}'")
        if r.race_only not in {"0", "1"}: errs.append(f"row {row}: race_only must be 0 or 1")
        elif (r.feature in RACE_ONLY) != (r.race_only == "1"):
            errs.append(f"row {row}: race_only does not match feature '{r.feature}'")
        for c in ("offset_m", "height_m", "video_t_s"):
            if r[c]:
                try: float(r[c])
                except ValueError: errs.append(f"row {row}: {c} must be a number or empty")
    return errs


def features_at(station_m: float, side: str | None = None, include_race_only=False) -> pd.DataFrame:
    """For the track build: what stands beside the road at a station."""
    df = pd.read_csv(REFERENCE)
    m = (df.station_from_m <= station_m) & (df.station_to_m >= station_m)
    if side:
        m &= df.side.isin([side, "B"])
    if not include_race_only:
        m &= df.race_only == 0
    return df[m]


def cmd_check(a):
    errs = check_reference()
    if errs:
        print("\n".join(errs)); sys.exit(1)
    df = pd.read_csv(REFERENCE)
    print(f"ok: {len(df)} rows, {df.feature.nunique()} feature types, "
          f"{df.station_from_m.min() if len(df) else 0:.0f} to {df.station_to_m.max() if len(df) else 0:.0f} m")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("frames"); f.add_argument("video"); f.add_argument("--every", type=float, default=1.0)
    f.add_argument("--width", type=int, default=960); f.set_defaults(fn=cmd_frames)
    an = sub.add_parser("anchors"); an.add_argument("--force", action="store_true"); an.set_defaults(fn=cmd_anchors)
    sub.add_parser("sync").set_defaults(fn=cmd_sync)
    sh = sub.add_parser("sheets"); sh.add_argument("--step", type=float, default=100)
    sh.add_argument("--per-sheet", type=float, default=1000); sh.set_defaults(fn=cmd_sheets)
    tr = sub.add_parser("transcript"); tr.add_argument("file"); tr.set_defaults(fn=cmd_transcript)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    a = p.parse_args(); a.fn(a)


if __name__ == "__main__":
    main()
