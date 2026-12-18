"""Film | before | after at ten Mountain viewpoints, Guthrie's to Creg-ny-Baa (T-029, 17 Dec 2026; docs/far-view.md).

    python tools/mountain_views.py frames <frames dir>                       # cut the 2023 film frame at each viewpoint
    python tools/mountain_views.py sheet <frames dir> <before build> <after build> <out dir> [names] [--after-textures DIR]

`frames` runs tools/film_survey.py frame --grab for the ten lap stations (film frames are reference only: keep them in
work/ or outside the repo, never commit them). `sheet` renders each viewpoint from both builds with
tools/render_offline.py (the objects the game draws from there, its draw distances, the game-fitted grade; no game
haze, no IBL probe) from behind and above the rider as the 2023 camera sits, and writes one JPEG a viewpoint: film on
top, before, after. A section build is rendered at its own station (lap station + its offset from the lap's
centreline.csv map_station_m) with --after-textures as the fallback texture folder.

What each view should show (ESTIMATED from the 30 m height model, work/refpack/mountain_views.csv; checked against the
film in docs/far-view.md "The Mountain"): VIEWS below.
"""
import csv
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]

# name: (lap station m, what the film shows there)
VIEWS = {
    "01_guthries":       (43066, "Guthrie's: North Barrule's flank right, the northern plain and the sea behind"),
    "02_mountain_mile":  (44500, "Mountain Mile: the moor rising ahead, Snaefell's shoulder, the Sulby valley side"),
    "03_mountain_box":   (46284, "Mountain Box: Clagh Ouyr right, the long climb, the western hills far left"),
    "04_black_hut":      (47100, "Black Hut: the Verandah's slopes, Clagh Ouyr close right"),
    "05_verandah":       (48347, "Verandah: the sea far left past Slieau Lhean, Snaefell's slopes right"),
    "06_bungalow":       (49594, "Bungalow: Snaefell's flank left, the tram crossing, Beinn y Phott ahead"),
    "07_hailwoods":      (50800, "Hailwood's Height: the south of the island ahead, South Barrule far right"),
    "08_windy_corner":   (52212, "Windy Corner: Slieau Lhost ahead, the sea left, the Laxey valley and fields right"),
    "09_keppel_kates":   (53600, "Keppel Gate to Kate's: the sea across the view, Douglas Head right"),
    "10_creg_ny_baa":    (54900, "Creg-ny-Baa approach: Onchan, Douglas Bay, Langness far ahead"),
}


def cmd_frames(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    st = [str(v[0]) for v in VIEWS.values()]
    subprocess.run([sys.executable, str(ROOT / "tools/film_survey.py"), "frame", "video_2023", *st, "--grab", str(out_dir)],
                   check=True)


def map_offset(build, lap_station):
    """A section build's own station for a lap station: the lap's map station there (map_station_m) is what the
    section counts in. Lap builds (closed) need none."""
    rows = list(csv.DictReader(open(Path(build) / "centreline.csv")))
    if "map_station_m" not in rows[0]:
        return lap_station
    st = np.array([float(r["station_m"]) for r in rows])
    ms = np.array([float(r["map_station_m"]) for r in rows])
    return float(np.interp(lap_station, st, ms)) if np.ptp(st - ms) > 1 else lap_station


def is_lap(build):
    """True for a whole-lap build (its stations run the full 60 km), False for a section."""
    st = [float(r["station_m"]) for r in csv.DictReader(open(Path(build) / "centreline.csv"))]
    return max(st) - min(st) > 50000


def render(build, station, out_png, textures=None, extra=()):
    cmd = [sys.executable, str(ROOT / "tools/render_offline.py"), str(build), f"{station:.1f}", str(out_png),
           "--res", "1600x900", "--lens", "13", "--height", "2.2", "--ahead", "60", *extra]
    if textures:
        cmd += ["--textures", str(textures)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def cmd_sheet(frames, before, after, out_dir, names, after_textures=None, before_textures=None, lap_ref=None,
              before_extra=()):
    from PIL import Image, ImageDraw
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    lap_ref = Path(lap_ref or before)
    for name in names:
        st, what = VIEWS[name]
        film = Path(frames) / f"video_2023_at_{st}.jpg"
        ms = map_offset(lap_ref, st)          # the map station: what a section build counts in
        panes = [(f"2023 onboard at {st} m (film frame: reference only, not for release)", Image.open(film).convert("RGB"))]
        for tag, b, tx, ex in (("before", before, before_textures, before_extra), ("after", after, after_textures, ())):
            png = out_dir / f"{name}_{tag}.png"
            s_ = st if is_lap(b) else ms
            if not png.exists():
                render(b, s_, png, tx, ex)
            note = " without vertex colour on IBL, as the game draws it" if ex else ""
            panes.append((f"{tag}: {Path(b).name} at {s_:.0f} m, offline render{note} (no game haze)",
                          Image.open(png).convert("RGB")))
        W, H = 1280, 720
        sh = Image.new("RGB", (W, (H + 28) * len(panes)), (20, 20, 20))
        dr = ImageDraw.Draw(sh)
        for k, (cap, im) in enumerate(panes):
            sh.paste(im.resize((W, H)), (0, k * (H + 28) + 28))
            dr.text((10, k * (H + 28) + 8), f"{name}: {cap}", fill=(240, 240, 240))
        sh.save(out_dir / f"{name}.jpg", quality=88)
        print("sheet", out_dir / f"{name}.jpg", "|", what, flush=True)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["frames", "sheet"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--after-textures", default=None)
    ap.add_argument("--before-textures", default=None)
    ap.add_argument("--lap-ref", default=None, help="a lap build whose centreline.csv gives the map stations")
    ap.add_argument("--before-no-vcol", action="store_true", help="draw the before build's IBL scenery without vertex "
                    "colour, as the 0.36.0 captures show the game does (render_offline.py --no-vcol all)")
    a = ap.parse_args()
    if a.cmd == "frames":
        cmd_frames(a.args[0])
    else:
        frames, before, after, out = a.args[:4]
        names = a.args[4].split(",") if len(a.args) > 4 else list(VIEWS)
        cmd_sheet(frames, before, after, out, names, a.after_textures, a.before_textures, a.lap_ref,
                  ("--no-vcol", "all") if a.before_no_vcol else ())
