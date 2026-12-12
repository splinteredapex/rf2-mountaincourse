"""Film frame beside the build's render at the same station, for the accuracy pass (docs/reviews/accuracy-*.md).

    python tools/accuracy_sheet.py <stations file> <out dir> <render dir> [<render dir 2>] [--per 3]

Film frame: the 2023 onboard survey frame (work/video_2023/survey/frames, one per 20 m of first-pass placing)
whose film time is nearest the time the merged survey (data/roadside_survey.csv, re-placed on junction
anchors) gives that station. Renders: r_<station>.png from tools/render_offline.py (centre crop). Frames stay
in work/ and out/ (never committed).
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]


def film_time(film="video_2023"):
    """station -> film time from the merged survey rows (median time per 50 m), monotone."""
    s, t = [], []
    for r in csv.DictReader(open(ROOT / "data/roadside_survey.csv", encoding="utf-8")):
        if r["film"] != film:
            continue
        try:
            a, b, ta, tb = float(r["station_from_m"]), float(r["station_to_m"]), float(r["t_from_s"]), float(r["t_to_s"])
        except ValueError:
            continue
        s += [a, b]
        t += [ta, tb]
    s, t = np.array(s), np.array(t)
    o = np.argsort(t)
    s, t = s[o], t[o]
    s = np.maximum.accumulate(s)
    keep = np.r_[True, np.diff(s) > 0.5]
    return s[keep], t[keep]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stations")
    ap.add_argument("out")
    ap.add_argument("renders", nargs="+")
    ap.add_argument("--per", type=int, default=3)
    ap.add_argument("--film", default="video_2023")
    a = ap.parse_args()
    if a.film == "none":
        S = T = np.array([-1.0])
        place = None
    else:
        S, T = film_time(a.film)
        place = np.genfromtxt(ROOT / f"work/{a.film}/survey/place.csv", delimiter=",", names=True)
    sts = [int(float(x)) for x in open(a.stations).read().split()]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    H = 300
    cells = []
    for st in sts:
        row = []
        if place is not None and 0 <= st <= S[-1]:
            t = float(np.interp(st, S, T))
            lab = int(place["station_m"][np.argmin(np.abs(place["t_s"] - t))])
            f = ROOT / f"work/{a.film}/survey/frames/s_{lab:05d}.jpg"
            if f.exists():
                im = Image.open(f).convert("RGB")
                row.append((im.resize((int(im.width * H / im.height), H)), f"film {t:.1f}s"))
        for k, rd in enumerate(a.renders):
            f = Path(rd) / f"r_{st:05d}.png"
            if f.exists():
                im = Image.open(f).convert("RGB")
                w = int(im.height * 1.9)                        # centre crop to about the film's field
                im = im.crop(((im.width - w) // 2, 0, (im.width + w) // 2, im.height))
                row.append((im.resize((int(im.width * H / im.height), H)), ["before", "after"][k] if len(a.renders) > 1 else "build"))
        cells.append((st, row))
    for p in range(0, len(cells), a.per):
        grp = cells[p:p + a.per]
        W = max(sum(im.width for im, _ in row) + 4 * len(row) for _, row in grp)
        sheet = Image.new("RGB", (W, (H + 4) * len(grp)), "white")
        d = ImageDraw.Draw(sheet)
        for j, (st, row) in enumerate(grp):
            x = 0
            for im, lab in row:
                sheet.paste(im, (x, j * (H + 4)))
                d.rectangle([x, j * (H + 4), x + 150, j * (H + 4) + 14], fill="black")
                d.text((x + 3, j * (H + 4) + 1), f"{st} m  {lab}", fill="yellow")
                x += im.width + 4
        sheet.save(out / f"sheet_{grp[0][0]:05d}.jpg", quality=80)
    print(len(cells), "places")


if __name__ == "__main__":
    main()
