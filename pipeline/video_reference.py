"""Turn onboard and trackside race footage into frames placed on the course, so roadside features and
corner notes can be logged by station.

    python pipeline/video_reference.py frames  work/video/part_*.mp4 [--every 1.0]
    python pipeline/video_reference.py shots   work/video/part_*.mp4      # cuts + one overview sheet per part
    python pipeline/video_reference.py anchors                             # template: config/video_anchors.yaml
    python pipeline/video_reference.py sync                                # places every frame from the layout
    python pipeline/video_reference.py sheets  [--step 100]                # per-km sheets, all passes side by side
    python pipeline/video_reference.py transcript FILE [--part youtube]    # commentary -> stations
    python pipeline/video_reference.py check                               # validates data/roadside_reference.csv

Footage may be cut between several laps and trackside cameras. config/video_anchors.yaml describes it:
- runs:  continuous onboard stretches, each with one or more landmark anchors (time -> station).
- spots: trackside shots, each pinned to one station and side.
Frames in neither (titles, crowd, pits, replays) stay unplaced.

Within a run, a point-mass lap model (corner speed from centreline curvature, capped acceleration and
braking) gives the shape of time-vs-distance between anchors, and each stretch is scaled to hit its
anchors. With anchors every few km that lands within roughly 20 to 60 m.

The footage is a reference for observation only: nothing from it is copied into the track. Race footage
is on closed roads: bales, air fences, marshal posts and banners are logged with race_only=1 so they
can be toggled, and the build includes them by default (the course is built in race trim).
Work files go to work/video/ (git-ignored).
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
LANDMARKS = ROOT / "config" / "video_landmarks.yaml"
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
    "masonry_shelter", "traffic_signals",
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


def speed_model(course: pd.DataFrame, step=5.0, a_lat=10.0, a_acc=3.0, a_brk=8.0, v_max=69.0):
    """Point-mass lap tuned for a fast road car (WRX class): returns (station grid, model time at each
    station). Only the shape matters; anchors set the scale."""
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
    """anchors: (video_t, station) within one continuous onboard run. Returns video time -> station.

    Two or more anchors: model time is stretched per stretch to hit every anchor; beyond the first and
    last anchor the nearest stretch's scale carries on. One anchor: model time at race pace, unscaled
    (low confidence)."""
    anchors = sorted(anchors)
    if not anchors:
        raise ValueError("a run needs at least one anchor")
    vt = np.array([a[0] for a in anchors]); vs = np.array([a[1] for a in anchors])
    if np.any(np.diff(vs) <= 0):
        raise ValueError("anchors must increase in both time and station")
    mt = np.interp(vs, s_grid, t_model)
    if len(anchors) == 1:
        real_t = vt[0] + (t_model - mt[0])
    else:
        seg = np.clip(np.searchsorted(vs, s_grid, side="right") - 1, 0, len(vs) - 2)
        scale = (vt[seg + 1] - vt[seg]) / (mt[seg + 1] - mt[seg])
        real_t = vt[seg] + (t_model - mt[seg]) * scale

    def f(t):
        return np.interp(t, real_t, s_grid, left=np.nan, right=np.nan)
    return f


# ---------------------------------------------------------------- footage layout
def part_key(p) -> str:
    return Path(p).stem


def load_layout(path: Path = ANCHORS) -> dict:
    cfg = yaml.safe_load(path.read_text()) or {}
    cfg["runs"] = cfg.get("runs") or []; cfg["spots"] = cfg.get("spots") or []
    return cfg


def resolve_at(item: dict, lm_index: dict) -> float:
    if "station_m" in item and item["station_m"] is not None:
        return float(item["station_m"])
    name = item.get("at")
    if name not in lm_index:
        raise ValueError(f"unknown landmark '{name}' (see config/video_landmarks.yaml)")
    return lm_index[name] + float(item.get("plus_m", 0))


def place_frames(frames: pd.DataFrame, layout: dict, course: pd.DataFrame) -> pd.DataFrame:
    """Adds station_m, kind (onboard/trackside), source (run/spot id) and side to each frame.
    Frames in no run or spot are left unplaced (title cards, crowd, pits, replays)."""
    lm_index = {l["name"]: l["station_m"] for l in landmark_stations(course)}
    s, t = speed_model(course)
    fr = frames.copy()
    fr["station_m"] = np.nan; fr["lap_s"] = np.nan; fr["kind"] = ""; fr["source"] = ""; fr["side"] = ""
    plen = float(layout.get("part_length_s", 600.0))

    def gtime(part, tt):
        """Time on the whole film: parts are equal-length cuts named part_NN."""
        return int(part_key(part).split("_")[-1]) * plen + np.asarray(tt, float)

    g_all = np.array([gtime(p, x) for p, x in zip(fr.part, fr.t_s)]) if len(fr) else np.array([])
    for i, run in enumerate(layout["runs"]):
        if "from" in run:      # may span several parts: everything in global film time
            g0, g1 = gtime(run["from"]["part"], run["from"]["t"]), gtime(run["to"]["part"], run["to"]["t"])
            anchors = [(float(gtime(a["part"], a["t"])), resolve_at(a, lm_index)) for a in run.get("anchors", [])]
            f = time_to_station(anchors, s, t)
            m = (g_all >= g0) & (g_all <= g1)
            fr.loc[m, "station_m"] = np.round(f(g_all[m]), 1)
            fr.loc[m, "kind"] = "onboard"
            fr.loc[m, "source"] = run.get("id", f"run{i:02d}")
            continue
        part = part_key(run["part"])
        anchors = [(float(a["t"]), resolve_at(a, lm_index)) for a in run.get("anchors", [])]
        f = time_to_station(anchors, s, t)
        m = (fr.part == part) & (fr.t_s >= run["from_t"]) & (fr.t_s <= run["to_t"])
        fr.loc[m, "station_m"] = np.round(f(fr.loc[m, "t_s"].to_numpy()), 1)
        fr.loc[m, "kind"] = "onboard"
        fr.loc[m, "source"] = run.get("id", f"run{i:02d}")
    lap = layout.get("lap")
    clock_file = WORK / "shot_clock.csv"
    if lap and lap.get("anchors"):
        anchors = [(float(x["lap_s"]), resolve_at(x, lm_index)) for x in lap["anchors"]]
        f = time_to_station(anchors, s, t)
        # segments: stretches of the edit that follow the lap clock (cutaways included), with
        # offset = lap time - video time. Without segments, only shots where the clock was read.
        # Shots where the clock was read come first (they also catch replays of other moments);
        # segments then fill cutaways without a readable clock.
        parts = []
        if clock_file.exists():
            parts.append(pd.read_csv(clock_file))
        if lap.get("segments"):
            parts.append(pd.DataFrame([{"part": part_key(x["part"]), "t_start": x["from_t"], "t_end": x["to_t"],
                                        "offset": x["offset"]} for x in lap["segments"]]))
        if len(parts) == 2:
            # A clock offset far from the segment's is almost always a misread leading digit
            # ("15:05.40" read as "5.40"), so it is dropped and the segment covers that shot.
            clk, sg = parts
            def agrees(r):
                m = sg[(sg.part == r.part) & (sg.t_start <= r.t_start) & (sg.t_end >= r.t_start)]
                return m.empty or abs(float(m.offset.iloc[0]) - r.offset) <= 5
            parts[0] = clk[[agrees(r) for r in clk.itertuples()]]
        segs = pd.concat(parts) if parts else pd.DataFrame(columns=["part", "t_start", "t_end", "offset"])
        for r in segs.itertuples():
            m = (fr.part == r.part) & (fr.t_s >= r.t_start) & (fr.t_s < r.t_end) & fr.station_m.isna()
            fr.loc[m, "lap_s"] = fr.loc[m, "t_s"] + r.offset
            fr.loc[m, "station_m"] = np.round(f(fr.loc[m, "lap_s"].to_numpy()), 1)
            fr.loc[m, "kind"] = "onboard"
            fr.loc[m, "source"] = lap.get("id", "lap")
    for i, sp in enumerate(layout["spots"]):
        part = part_key(sp["part"])
        m = (fr.part == part) & (fr.t_s >= sp["from_t"]) & (fr.t_s <= sp["to_t"])
        fr.loc[m, "station_m"] = resolve_at(sp, lm_index)
        fr.loc[m, "kind"] = "trackside"
        fr.loc[m, "source"] = sp.get("id", f"spot{i:02d}")
        fr.loc[m, "side"] = sp.get("side", "")
    return fr


def run_report(layout: dict, course: pd.DataFrame) -> list[str]:
    """Average speed between anchors per run, flagging implausible values (a mistyped time)."""
    lm_index = {l["name"]: l["station_m"] for l in landmark_stations(course)}
    out = []
    for i, run in enumerate(layout["runs"]):
        plen = float(layout.get("part_length_s", 600.0))
        gt = lambda a: int(part_key(a["part"]).split("_")[-1]) * plen + float(a["t"]) if "part" in a else float(a["t"])
        an = sorted((gt(a), resolve_at(a, lm_index)) for a in run.get("anchors", []))
        rid = run.get("id", f"run{i:02d}")
        if len(an) < 2:
            out.append(f"  {rid}: one anchor only, placed at model race pace (low confidence)")
        for (t0, s0), (t1, s1) in zip(an, an[1:]):
            kmh = (s1 - s0) / (t1 - t0) * 3.6
            flag = "  <- check" if not 40 <= kmh <= 300 else ""
            out.append(f"  {rid}: {s0/1000:6.2f}-{s1/1000:6.2f} km  avg {kmh:4.0f} km/h{flag}")
    return out


# ---------------------------------------------------------------- on-screen lap clock
CLOCK_BOX = (0.70, 0.78, 0.875, 0.89)       # x0, y0, x1, y1 as fractions of the frame (bottom right)


def parse_clock(text: str):
    import re
    m = re.fullmatch(r"(?:(\d{1,2})[:.])?(\d{1,2})[.,:](\d{2})", text.strip().replace(" ", ""))
    if not m:
        return None
    mi = int(m.group(1) or 0)
    se = int(m.group(2))
    if se >= 60:
        return None
    return mi * 60 + se + int(m.group(3)) / 100


def shot_clock_offsets(clock: pd.DataFrame, shots: pd.DataFrame, min_reads=2, tol=0.6) -> pd.DataFrame:
    """Per shot: offset = lap clock - video time, when enough readings agree (the clock runs in real
    time, so within one shot the offset is constant). Returns part, shot, t_start, t_end, offset, n."""
    out = []
    for r in shots.itertuples():
        c = clock[(clock.part == r.part) & (clock.t_s >= r.t_start) & (clock.t_s < r.t_end)].dropna(subset=["lap_s"])
        if len(c) < min_reads:
            continue
        off = (c.lap_s - c.t_s).to_numpy()
        med = np.median(off)
        good = np.abs(off - med) <= tol
        if good.sum() >= min_reads and good.mean() >= 0.6:
            out.append({"part": r.part, "shot": r.shot, "t_start": r.t_start, "t_end": r.t_end,
                        "offset": round(float(np.median(off[good])), 2), "n": int(good.sum())})
    return pd.DataFrame(out, columns=["part", "shot", "t_start", "t_end", "offset", "n"])


def cmd_clock(a):
    """Reads the burned-in lap timer once a second and gives every shot that shows it a lap time."""
    from rapidocr_onnxruntime import RapidOCR
    ocr = RapidOCR()
    rows = []
    for video in a.videos:
        key = part_key(video)
        tmp = WORK / "clock_crops" / key
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        x0, y0, x1, y1 = a.box
        crop = f"crop=iw*{x1 - x0}:ih*{y1 - y0}:iw*{x0}:ih*{y0}"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-vf", f"fps=1/{a.every},{crop}",
                        str(tmp / "c_%06d.png")], check=True)
        for i, p in enumerate(sorted(tmp.glob("c_*.png"))):
            res = ocr(str(p))[0] or []
            vals = [(parse_clock(t), float(c)) for _, t, c in res]
            vals = [v for v in vals if v[0] is not None and v[1] >= 0.6]
            rows.append({"part": key, "t_s": round(i * a.every + a.every / 2, 3),
                         "lap_s": vals[0][0] if vals else np.nan})
        print(f"{key}: {sum(not np.isnan(r['lap_s']) for r in rows if r['part'] == key)} clock readings")
    clock = pd.DataFrame(rows)
    old = WORK / "clock.csv"
    if old.exists():
        prev = pd.read_csv(old); clock = pd.concat([prev[~prev.part.isin(clock.part)], clock])
    clock.to_csv(old, index=False)
    shots = pd.read_csv(WORK / "shots.csv")
    offs = shot_clock_offsets(clock, shots)
    offs.to_csv(WORK / "shot_clock.csv", index=False)
    print(f"{len(offs)} of {len(shots)} shots carry the lap clock -> {WORK / 'shot_clock.csv'}")


# ---------------------------------------------------------------- commands
def cmd_frames(a):
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg not found")
    rows = []
    for video in a.videos:
        key = part_key(video)
        out = WORK / "frames" / key
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video),
                        "-vf", f"fps=1/{a.every},scale={a.width}:-2", "-q:v", "3",
                        str(out / "f_%06d.jpg")], check=True)
        files = sorted(out.glob("f_*.jpg"))
        rows += [{"part": key, "file": f"{key}/{p.name}", "t_s": round(i * a.every + a.every / 2, 3)}
                 for i, p in enumerate(files)]
        print(f"{key}: {len(files)} frames")
    old = WORK / "frames.csv"
    df = pd.DataFrame(rows)
    if old.exists():                                   # keep frames of parts not re-extracted
        prev = pd.read_csv(old)
        df = pd.concat([prev[~prev.part.isin(df.part)][["part", "file", "t_s"]], df])
    df.sort_values(["part", "t_s"]).to_csv(old, index=False)


def detect_cuts(video: str, threshold: float) -> list[float]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf",
                        f"scale=320:-2,select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    import re
    return [float(m) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)]


def video_length(video: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(video)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def cmd_shots(a):
    """Cuts every part into shots and makes one overview sheet per part (a frame from each shot)."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=18)
    fr = pd.read_csv(WORK / "frames.csv")
    rows = []
    for video in a.videos:
        key = part_key(video)
        cuts = [0.0] + [c for c in detect_cuts(video, a.threshold) if c > 0.5] + [video_length(video)]
        k = 0
        for t0, t1 in zip(cuts, cuts[1:]):
            if t1 - t0 < a.min_s:
                continue
            rows.append({"part": key, "shot": k, "t_start": round(t0, 2), "t_end": round(t1, 2),
                         "length_s": round(t1 - t0, 1)})
            k += 1
        print(f"{key}: {k} shots")
    shots = pd.DataFrame(rows)
    shots.to_csv(WORK / "shots.csv", index=False)
    out = WORK / "shot_sheets"; out.mkdir(parents=True, exist_ok=True)
    for key, grp in shots.groupby("part"):
        pf = fr[fr.part == key]
        tiles = []
        for r in grp.itertuples():
            mid = (r.t_start + r.t_end) / 2
            j = (pf.t_s - mid).abs().idxmin()
            tiles.append((Image.open(WORK / "frames" / pf.loc[j, "file"]).resize((480, 270)), r))
        cols = 6
        for page in range(0, len(tiles), 48):
            chunk = tiles[page:page + 48]
            rows_n = int(np.ceil(len(chunk) / cols))
            sheet = Image.new("RGB", (480 * cols, 270 * rows_n), "black")
            d = ImageDraw.Draw(sheet)
            for n, (im, r) in enumerate(chunk):
                x, y = (n % cols) * 480, (n // cols) * 270
                sheet.paste(im, (x, y))
                d.rectangle([x, y, x + 330, y + 22], fill="black")
                d.text((x + 6, y + 4), f"#{r.shot}  {r.t_start:.0f}-{r.t_end:.0f}s ({r.length_s:.0f}s)", fill="yellow", font=font)
            sheet.save(out / f"{key}_shots_{page // 48:02d}.jpg", quality=80)
    print(f"{len(shots)} shots -> {WORK / 'shots.csv'}, sheets in {out}")


def cmd_anchors(a):
    lms = landmark_stations(load_course())
    lines = [
        "# Where each piece of footage is on the course. Times are seconds from the start of that part.",
        "#",
        "# runs:  continuous onboard stretches (no cut). Give 2+ anchors where you can; 1 works at lower",
        "#        confidence. An anchor names a landmark (at:, optional plus_m:) or a station_m.",
        "# spots: trackside / off-board shots. Every frame in the span gets that one station.",
        "#",
        "# Landmarks (station m):",
    ]
    lines += [f"#   {r['station_m']:7.0f}  {r['name']}" + (f"  ({r['how']})" if r['how'] != 'road name' else "")
              for r in lms]
    lines += ["",
              "runs: []",
              "#  - {id: lap1_start, part: part_00, from_t: 12, to_t: 248,",
              "#     anchors: [{t: 14, at: Start line}, {t: 95, at: Braddan Bridge}, {t: 240, at: Crosby}]}",
              "",
              "spots: []",
              "#  - {id: creg_crowd, part: part_00, from_t: 248, to_t: 256, at: Creg-ny-Baa, side: R, note: from the pub}",
              ""]
    if ANCHORS.exists() and not a.force:
        raise SystemExit(f"{ANCHORS} exists; use --force to overwrite")
    ANCHORS.write_text("\n".join(lines))
    print(f"wrote {ANCHORS}")


def cmd_sync(a):
    course = load_course()
    layout = load_layout()
    fr = place_frames(pd.read_csv(WORK / "frames.csv"), layout, course)
    fr.to_csv(WORK / "frames_placed.csv", index=False)
    ok = fr.station_m.notna()
    print(f"{ok.sum()} of {len(fr)} frames placed "
          f"({(fr.kind == 'onboard').sum()} onboard, {(fr.kind == 'trackside').sum()} trackside)")
    if ok.any():
        km = np.floor(fr.loc[ok, "station_m"] / 1000).astype(int)
        print(f"  km covered: {km.nunique()} of {int(np.ceil(course.station_m.iloc[-1] / 1000))}")
    print("\n".join(run_report(layout, course)))


def cmd_sheets(a):
    """One sheet per stretch of course: for each station step, one frame from every pass/spot that
    covers it, so several laps and trackside views of the same place sit side by side."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=18)
    fr = pd.read_csv(WORK / "frames_placed.csv").dropna(subset=["station_m"])
    if fr.empty:
        raise SystemExit("no placed frames: fill config/video_anchors.yaml and run sync")
    out = WORK / "sheets"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    fr["bin"] = np.floor(fr.station_m / a.step).astype(int)
    pick = (fr.assign(d=(fr.station_m - (fr.bin + 0.5) * a.step).abs())
              .sort_values("d").groupby(["bin", "source"]).head(1).sort_values(["bin", "source"]))
    per = max(1, int(a.per_sheet // a.step))
    w, h = 640, 360
    for b0 in range(int(pick.bin.min()), int(pick.bin.max()) + 1, per):
        grp = pick[(pick.bin >= b0) & (pick.bin < b0 + per)]
        if grp.empty:
            continue
        cols = int(min(4, grp.groupby("bin").size().max()))
        rows = []
        for _, g in grp.groupby("bin"):
            g = g.head(cols)
            rows.append(list(g.itertuples()))
        sheet = Image.new("RGB", (w * cols, h * len(rows)), "black")
        d = ImageDraw.Draw(sheet)
        for y, row in enumerate(rows):
            for x, r in enumerate(row):
                sheet.paste(Image.open(WORK / "frames" / r.file).resize((w, h)), (x * w, y * h))
                tag = "TS " + str(r.side) if r.kind == "trackside" else "OB"
                d.rectangle([x * w, y * h, x * w + 380, y * h + 22], fill="black")
                d.text((x * w + 6, y * h + 2), f"{r.station_m/1000:.2f} km  {tag}  {r.part} {r.t_s:.0f}s",
                       fill="yellow", font=font)
        sheet.save(out / f"sheet_{b0 * a.step / 1000:06.2f}km.jpg", quality=80)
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
    """Places commentary lines on the course. Times are matched to runs in the layout for --part
    (use a pseudo part such as 'youtube' with its own runs when the transcript comes from another cut).
    Lines that name a landmark are also tagged with it, which works even without timing."""
    course = load_course()
    lms = landmark_stations(course)
    lines = parse_transcript(Path(a.file).read_text(encoding="utf-8", errors="replace"))
    frames = pd.DataFrame({"part": part_key(a.part), "file": "", "t_s": [x[0] for x in lines]})
    placed = place_frames(frames, load_layout(), course) if ANCHORS.exists() else frames.assign(station_m=np.nan)
    rows = []
    for (tt, txt), st in zip(lines, placed.station_m):
        low = txt.lower()
        named = [l["name"] for l in lms if l["name"].lower().split(" (")[0] in low]
        near = [l["name"] for l in lms if not np.isnan(st) and l["station_m"] <= st]
        rows.append({"t_s": round(tt, 1), "station_m": None if np.isnan(st) else round(st),
                     "after_landmark": near[-1] if near else "", "names": "; ".join(named), "text": txt})
    out = WORK / f"commentary_{part_key(a.part)}.csv"
    WORK.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"{len(rows)} lines, {sum(r['station_m'] is not None for r in rows)} placed by time, "
          f"{sum(bool(r['names']) for r in rows)} name a landmark -> {out}")


def check_reference(path: Path = REFERENCE) -> list[str]:
    errs = []
    df = pd.read_csv(path, dtype=str).fillna("")
    if list(df.columns) not in (COLUMNS, COLUMNS + ["switch"]):
        return [f"columns must be {COLUMNS} (optionally then 'switch', a scenery switch the row stands behind)"]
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


def features_at(station_m: float, side: str | None = None, include_race_only=True) -> pd.DataFrame:
    """For the track build: what stands beside the road at a station. The course is built in race
    trim, so race-day items (bales, air fences, barriers, banners) are included unless turned off."""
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
    f = sub.add_parser("frames"); f.add_argument("videos", nargs="+"); f.add_argument("--every", type=float, default=1.0)
    f.add_argument("--width", type=int, default=960); f.set_defaults(fn=cmd_frames)
    sh = sub.add_parser("shots"); sh.add_argument("videos", nargs="+")
    sh.add_argument("--threshold", type=float, default=0.35); sh.add_argument("--min-s", type=float, default=1.0)
    sh.set_defaults(fn=cmd_shots)
    ck = sub.add_parser("clock"); ck.add_argument("videos", nargs="+"); ck.add_argument("--every", type=float, default=1.0)
    ck.add_argument("--box", type=float, nargs=4, default=CLOCK_BOX); ck.set_defaults(fn=cmd_clock)
    an = sub.add_parser("anchors"); an.add_argument("--force", action="store_true"); an.set_defaults(fn=cmd_anchors)
    sub.add_parser("sync").set_defaults(fn=cmd_sync)
    se = sub.add_parser("sheets"); se.add_argument("--step", type=float, default=100)
    se.add_argument("--per-sheet", type=float, default=1000); se.set_defaults(fn=cmd_sheets)
    tr = sub.add_parser("transcript"); tr.add_argument("file"); tr.add_argument("--part", default="youtube")
    tr.set_defaults(fn=cmd_transcript)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    a = p.parse_args(); a.fn(a)


if __name__ == "__main__":
    main()
