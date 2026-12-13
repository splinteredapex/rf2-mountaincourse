"""Film against game, corner by corner: one sheet per named corner with the open-roads slow lap, the
Hickman onboard and our own still from the same place, so what is wrong at each corner can be seen
rather than guessed (docs/knowledge.md, suggestion 10 of 8 Dec).

    python windows/lap_sheets.py                                   # films only, every corner
    python windows/lap_sheets.py --capture out/capture/run13_...   # with our stills (needs a state log)
    python windows/lap_sheets.py --only "Ballaugh,Sulby"           # a few corners

Films (reference only, never textures; private, not in git):
  slow lap   out/video/slow/slow_gFDvRHlwDPA.mp4, time -> station from work/car/frames_placed.csv
  Hickman    out/video/hick/hick_31RZ5wU-Fg0.mp4, time -> station from work/hick/frames_placed.csv
Stations in those files and in data/pace_notes.csv are map stations; the game's lap distance is the
built station, converted with build/lap/centreline.csv (station_m, map_station_m).

Our stills: windows/capture_lap.ps1 writes c<chunk>_<k>.jpg and chunks.csv (chunk start times);
windows/rf2_state.py (or race_test.py) logs the player's lap distance twice a second to
out/rf2_state_*.csv. Each still gets the lap distance logged nearest its time. The film frame is taken
`--ahead` metres before the corner, as a driver sees it on the approach.

With --capture, the title line also gives the fps of the 500 m around the station, when the test bed
wrote <capture>/fps_by_km.csv (windows/fps.py).

Writes out/sheets/<nn>_<corner>.jpg (private: film frames). Needs ffmpeg (winget Gyan.FFmpeg).
"""
from __future__ import annotations
import argparse
import csv
import glob
import os
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from fps import fps_at

ROOT = Path(__file__).resolve().parents[1]
FILMS = [("open-roads slow lap", ROOT / "out/video/slow/slow_gFDvRHlwDPA.mp4", ROOT / "work/car/frames_placed.csv"),
         ("Hickman onboard", ROOT / "out/video/hick/hick_31RZ5wU-Fg0.mp4", ROOT / "work/hick/frames_placed.csv")]
W, H = 960, 540


def ffmpeg():
    f = shutil.which("ffmpeg")
    if f:
        return f
    hits = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\**\ffmpeg.exe"), recursive=True)
    if not hits:
        raise SystemExit("ffmpeg not found: winget install Gyan.FFmpeg")
    return hits[0]


def time_at(placed: Path, station: float, max_gap_m=400.0):
    """Film time (s) at a map station, from frames placed on the course; None in a gap of the placing."""
    t, s = [], []
    for r in csv.DictReader(placed.open()):
        if r["station_m"] not in ("", "nan"):
            t.append(float(r["t_s"]))
            s.append(float(r["station_m"]))
    t, s = np.array(t), np.array(s)
    keep = np.r_[True, np.diff(s) > 0]                  # monotonic part only (the car stops, the film cuts)
    t, s = t[keep], s[keep]
    j = np.searchsorted(s, station)
    if j == 0 or j >= len(s) or s[j] - s[j - 1] > max_gap_m:
        return None
    return float(np.interp(station, s, t))


def film_frame(ff, video: Path, t: float):
    out = ROOT / "out/sheets/_tmp.jpg"
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video),
                    "-frames:v", "1", "-vf", f"scale={W}:{H}", str(out)], check=True)
    return Image.open(out).convert("RGB")


def game_stills(capture: Path, built_to_map):
    """(map station, path of the centre screen crop) for each still whose lap distance is known."""
    chunks = {}
    for row in csv.reader((capture / "chunks.csv").open()):
        chunks[int(row[0])] = (datetime.fromisoformat(row[1]), float(row[2]))
    logs = sorted(glob.glob(str(ROOT / "out/rf2_state_*.csv")) + glob.glob(str(ROOT / "out/race_test_*.csv")))
    ts, ld = [], []
    for p in logs:
        day = datetime.fromtimestamp(os.path.getmtime(p)).date()
        for r in csv.DictReader(open(p)):
            if r.get("lapdist") in (None, "", "None") or "time" not in r:
                continue
            ts.append(datetime.combine(day, datetime.strptime(r["time"], "%H:%M:%S.%f" if "." in r["time"] else "%H:%M:%S").time()).timestamp())
            ld.append(float(r["lapdist"]))
    if not ts:
        raise SystemExit("no lap distance logged: run windows/rf2_state.py while capturing")
    ts, ld = np.array(ts), np.array(ld)
    o = np.argsort(ts)
    ts, ld = ts[o], ld[o]
    out = []
    for p in sorted(capture.glob("c*_*.jpg")):
        c, k = p.stem[1:].split("_")
        if int(c) not in chunks:
            continue
        t0, every = chunks[int(c)]
        t = (t0 + timedelta(seconds=(int(k) - 1) * every)).timestamp()
        i = int(np.argmin(np.abs(ts - t)))
        if abs(ts[i] - t) < 2.0:
            out.append((float(built_to_map(ld[i])), p))
    return out


def label(im, text):
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    d.rectangle([0, 0, W, 34], fill=(0, 0, 0))
    d.text((8, 5), text, fill=(255, 255, 255), font=font)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--capture", help="folder from windows/capture_lap.ps1")
    ap.add_argument("--only", help="comma-separated parts of corner names")
    ap.add_argument("--ahead", type=float, default=60.0, help="metres before the corner")
    a = ap.parse_args()
    ff = ffmpeg()
    (ROOT / "out/sheets").mkdir(parents=True, exist_ok=True)
    cl = list(csv.DictReader((ROOT / "build/lap/centreline.csv").open()))
    built = np.array([float(r["station_m"]) for r in cl])
    mapst = np.array([float(r["map_station_m"]) for r in cl])
    lap_map = mapst.max()
    unwrapped = np.unwrap(mapst, period=lap_map)
    built_to_map = lambda b: float(np.interp(b, built, unwrapped)) % lap_map   # noqa: E731
    map_to_built = lambda m: float(built[np.argmin(np.abs((mapst - m + lap_map / 2) % lap_map - lap_map / 2))])  # noqa: E731
    ours = game_stills(Path(a.capture), built_to_map) if a.capture else []
    our_s = np.array([s for s, _ in ours]) if ours else np.array([])
    corners = list(csv.DictReader((ROOT / "data/pace_notes.csv").open()))
    want = [w.strip().lower() for w in a.only.split(",")] if a.only else None
    made = 0
    for n, c in enumerate(corners):
        name = c["corner"]
        if want and not any(w in name.lower() for w in want):
            continue
        st = max(float(c["station_m"]) - a.ahead, 0.0)
        tiles = []
        for title, video, placed in FILMS:
            t = time_at(placed, st) if video.exists() and placed.exists() else None
            tiles.append(label(film_frame(ff, video, t), f"{title}  t={t:.0f} s") if t is not None
                         else label(Image.new("RGB", (W, H), (40, 40, 40)), f"{title}: no frame here"))
        if len(our_s):
            i = int(np.argmin(np.abs(our_s - st)))
            if abs(our_s[i] - st) < 40:
                im = Image.open(ours[i][1]).convert("RGB")
                w3 = im.width // 3
                im = im.crop((w3, 0, 2 * w3, im.height)).resize((W, H))
                tiles.append(label(im, f"our build  {ours[i][1].name}"))
            else:
                tiles.append(label(Image.new("RGB", (W, H), (40, 40, 40)), "our build: no still within 40 m"))
        sheet = Image.new("RGB", (W * len(tiles), H + 40), (0, 0, 0))
        for k, tl in enumerate(tiles):
            sheet.paste(tl, (k * W, 40))
        here = fps_at(Path(a.capture), map_to_built(st)) if a.capture else None   # windows/fps.py, 500 m bins
        fps_txt = f"   fps here {here[0]:.0f} (1 % low {here[1]:.0f})" if here else ""
        ImageDraw.Draw(sheet).text((8, 8), f"{name}   map station {st:.0f} m ({a.ahead:.0f} m before the corner){fps_txt}",
                                   fill=(255, 220, 0))
        safe = "".join(ch if ch.isalnum() else "_" for ch in name)[:40]
        sheet.save(ROOT / f"out/sheets/{n:02d}_{safe}.jpg", quality=85)
        made += 1
    (ROOT / "out/sheets/_tmp.jpg").unlink(missing_ok=True)
    print(f"{made} sheets in {ROOT / 'out/sheets'}")


if __name__ == "__main__":
    main()
