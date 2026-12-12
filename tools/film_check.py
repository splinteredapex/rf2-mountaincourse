"""Film check for every build (improvement item 6, 12 Dec 2026): how close the build is to the onboard films.

    python tools/film_check.py build/lap --tag v16s [--places key|all] [--no-render]

1. Runs tools/accuracy_check.py (film survey against the built meshes, per 10 m station and side) and appends the
   lap and per-sector figures to out/film_check/history.csv, so every build's score sits beside the last one's.
2. Renders the named places (data/corner_names_film.csv; `key` = the 30 a regular would judge first, `all` = all
   93) from the rider's eye 30 m before the place, and pairs each with the 2023 onboard frame at that station
   (station -> film time through the merged survey's alignment, data/roadside_survey.csv, so the frame follows
   when the survey is re-anchored). Sheets: out/film_check/<tag>/sheet_NN.jpg, plus
   out/film_check/<tag>/rate.csv, one row per place with empty score/notes columns: the sheet for Chris to rate
   (improvement item 7; 0 = wrong place, 3 = a regular would recognise it at once).
Renders take ~45 s each (Blender, offline): `key` ~25 min, `all` ~70 min. Frames and renders stay in out/ and work/
(never committed). Seen = the film frame; the render is the build.
"""
import argparse
import csv
import datetime
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from accuracy_sheet import film_time  # noqa: E402

KEY = ["Start line / Grandstand", "Bray Hill", "Quarterbridge", "Braddan Bridge", "Union Mills", "Glen Vine",
       "Crosby Crossroads", "Greeba Bridge", "Ballacraine", "Laurel Bank", "Glen Helen 1", "Sarah's Cottage",
       "Cronk Y Voddy", "Barregarrow (Bottom)", "Kirk Michael", "Rhencullen", "Ballaugh Bridge", "Quarry Bends",
       "Sulby Bridge", "Ginger Hall", "Parliament Square", "Ramsey Hairpin", "Gooseneck", "Guthrie's",
       "Verandah", "Bungalow", "Windy Corner", "Creg-ny-Baa", "Hillberry", "Governor's Bridge"]


def places(which):
    rows = list(csv.DictReader(open(ROOT / "data/corner_names_film.csv", encoding="utf-8")))
    if which == "key":
        norm = lambda s: re.sub(r"[^a-z]", "", s.lower())       # noqa: E731
        want = {norm(k) for k in KEY}
        rows = [r for r in rows if norm(r["name"]) in want]
    S, T = film_time("video_2023")
    out = []
    for r in rows:
        # the list's film_station_m is a lap station (its video_t_s is another film's time); the 2023 frame is
        # found through the merged survey's alignment: station -> 2023 film time
        st = float(r["film_station_m"] or 0)
        t = float(np.interp(st, S, T))
        out.append((r["name"], t, st))
    return out


def film_frame(t, H):
    place = np.genfromtxt(ROOT / "work/video_2023/survey/place.csv", delimiter=",", names=True)
    lab = int(place["station_m"][np.argmin(np.abs(place["t_s"] - t))])
    f = ROOT / f"work/video_2023/survey/frames/s_{lab:05d}.jpg"
    if not f.exists():
        return None
    im = Image.open(f).convert("RGB")
    return im.resize((int(im.width * H / im.height), H))


def accuracy(build, tag, out):
    r = subprocess.run([sys.executable, str(ROOT / "tools/accuracy_check.py"), str(build), "--out", str(out / "accuracy")],
                       capture_output=True, text=True)
    txt = r.stdout + r.stderr
    (out / "accuracy.txt").write_text(txt, encoding="utf-8")
    row = {"date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "tag": tag, "build": str(build)}
    part = "edges"
    for line in txt.splitlines():
        if line.startswith("Buildings"):
            part = "bld"
        m = re.match(r"\s+(.+?)\s+n=\s*\d+\s+(?:agree|present)\s+([\d.]+) %", line)
        if m:
            row[f"{part}:{m.group(1).strip()}"] = m.group(2)
        m = re.match(r"runs of 30 m or more not agreeing: (\d+)", line)
        if m:
            row["runs_30m"] = m.group(1)
    hist = ROOT / "out/film_check/history.csv"
    old = list(csv.DictReader(open(hist, encoding="utf-8"))) if hist.exists() else []
    keys = list(dict.fromkeys([k for o in old for k in o] + list(row)))
    with open(hist, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(old + [row])
    print(txt.strip().splitlines()[-1] if txt.strip() else "accuracy_check gave no output")
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--places", default="key", choices=["key", "all"])
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--back", type=float, default=30.0, help="camera this far before the place (m)")
    a = ap.parse_args()
    out = ROOT / "out/film_check" / a.tag
    out.mkdir(parents=True, exist_ok=True)
    row = accuracy(a.build, a.tag, out)
    print({k: v for k, v in row.items() if k.endswith("lap") or k == "runs_30m"})
    if a.no_render:
        return
    pl = places(a.places)
    H, cells = 360, []
    with open(out / "rate.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["place", "station_m", "film_t_s", "score_0_3", "notes"])
        for name, t, st in pl:
            w.writerow([name, round(st), t, "", ""])
    for name, t, st in pl:
        png = out / f"r_{int(st):05d}.png"
        if not png.exists():
            subprocess.run([sys.executable, str(ROOT / "tools/render_offline.py"), str(a.build), str(max(st - a.back, 0)), str(png)],
                           capture_output=True)
        row_ = []
        fr = film_frame(t, H)
        if fr is not None:
            row_.append((fr, f"film 2023, {t:.0f} s"))
        if png.exists():
            im = Image.open(png).convert("RGB")
            wd = int(im.height * 1.9)
            im = im.crop(((im.width - wd) // 2, 0, (im.width + wd) // 2, im.height))
            row_.append((im.resize((int(im.width * H / im.height), H)), f"{a.tag}"))
        cells.append((name, st, row_))
        print(f"{name}: {st:.0f} m", "ok" if png.exists() else "render failed")
    for p in range(0, len(cells), 3):
        grp = cells[p:p + 3]
        W = max(sum(im.width for im, _ in r) + 4 * len(r) for _, _, r in grp) or 800
        sheet = Image.new("RGB", (W, (H + 4) * len(grp)), "white")
        d = ImageDraw.Draw(sheet)
        for j, (name, st, r) in enumerate(grp):
            x = 0
            for im, lab in r:
                sheet.paste(im, (x, j * (H + 4)))
                d.rectangle([x, j * (H + 4), x + 330, j * (H + 4) + 16], fill="black")
                d.text((x + 3, j * (H + 4) + 2), f"{name}  {st:.0f} m  {lab}", fill="yellow")
                x += im.width + 4
        sheet.save(out / f"sheet_{p // 3 + 1:02d}.jpg", quality=82)
    print(f"{len(cells)} places -> {out}")


if __name__ == "__main__":
    main()
