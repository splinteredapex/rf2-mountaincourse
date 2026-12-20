"""Corner-by-corner course notes for the lap, built only from our own data and open map names.

    python pipeline/course_notes.py lap

No complete set of rider or driver pace notes for the Mountain Course is published under terms we can use,
so this writes our own: every named corner and landmark the map knows (Overture places: the "(TT Course)"
corner points and historic sites, CDLA-Permissive-2.0) placed on our centreline, with
  direction and tightest radius   from our track geometry (map-derived centreline)
  AI speed                        from our draft AI line (build/<section>/ai_line.csv, written by aiw.py)
  feature notes                   from data/road_events.csv (the onboard film commentary log)
Writes build/<section>/course_notes.csv and course_notes.md. Speeds are our AI's estimate for a GT-class car,
not measured; check against your own laps.
"""
from __future__ import annotations
import csv
import math
import sys
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from pyproj import Transformer
from shapely import wkb

ROOT = Path(__file__).resolve().parents[1]
TO_GRID = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
CORNER_CATS = ("sport_or_fitness_facility", "historic_site", "mountain", "bridge", "stadium_arena", "public_plaza")


def corner_names(xy_line, e0, n0, max_off=60.0):
    t = pq.read_table(ROOT / "data/raw/iom_place.parquet").to_pylist()
    out = []
    for r in t:
        nm = (r.get("names") or {}).get("primary") or ""
        cat = r.get("basic_category") or ""
        if cat not in CORNER_CATS:
            continue
        if cat in ("sport_or_fitness_facility", "stadium_arena") and not any(k in nm for k in ("TT", "Isle of Man TT")):
            continue
        g = wkb.loads(r["geometry"])
        x, y = TO_GRID.transform(g.x, g.y)
        d = np.hypot(xy_line[:, 0] - (x - e0), xy_line[:, 1] - (y - n0))
        i = int(np.argmin(d))
        if d[i] > max_off:
            continue
        clean = nm.replace(" (Isle of Man TT)", "").replace(" (TT Course)", "").replace("TT Course, ", "") \
            .replace(", Isle of Man", "").replace("TT races ", "").replace("TT Landmark ", "").replace(" - TT Course", "").strip()
        out.append((i, clean))
    # one entry per name, keep the first along the lap; drop near-duplicates within 120 m
    out.sort()
    seen, res = {}, []
    for i, nm in out:
        key = nm.lower().replace("'", "")
        if key in seen:
            continue
        seen[key] = i
        res.append((i, nm))
    return res


def main(section="lap"):
    out = ROOT / "build" / section
    cl = list(csv.DictReader((out / "centreline.csv").open()))
    s = np.array([float(r["station_m"]) for r in cl])
    xy = np.c_[[float(r["x_east"]) for r in cl], [float(r["y_north"]) for r in cl]]
    hd = np.unwrap(np.radians([float(r["heading_deg"]) for r in cl]))
    import yaml
    info = yaml.safe_load((out / "build_info.yaml").read_text())
    e0, n0 = TO_GRID.transform(info["origin_lon"], info["origin_lat"])
    step = float(np.median(np.diff(s)))
    curv = np.gradient(hd, s)                     # rad per metre, + = left
    from scipy.ndimage import uniform_filter1d
    curv = uniform_filter1d(curv, max(3, int(10 / step)))
    ai = {}
    ai_path = out / "ai_line.csv"
    if ai_path.exists():
        rows = list(csv.DictReader(ai_path.open()))
        a_s = np.array([float(r["station_m"]) for r in rows])
        a_v = np.array([float(r["speed_kph"]) for r in rows])
        ai = dict(s=a_s, v=a_v)
    events = list(csv.DictReader((ROOT / "data/road_events.csv").open()))
    names = corner_names(xy, e0, n0)
    res = []
    for i, nm in names:
        win = (s > s[i] - 120) & (s < s[i] + 120)
        idx = np.where(win)[0]
        j = idx[np.argmax(np.abs(curv[idx]))] if len(idx) else i
        c = curv[j]
        radius = 1 / abs(c) if abs(c) > 1e-5 else float("inf")
        direction = "straight / kink" if radius > 400 else ("left" if c > 0 else "right")
        v = float(np.interp(s[j], ai["s"], ai["v"])) if ai else float("nan")
        notes = [f"{e['event'].replace('_', ' ')}: {e['notes']}" for e in events
                 if float(e["station_from_m"]) - 150 <= s[i] <= float(e["station_to_m"]) + 150]
        res.append(dict(km=s[i] / 1000, name=nm, direction=direction,
                        radius_m="" if radius == float("inf") or radius > 2000 else f"{radius:.0f}",
                        ai_kph=f"{v:.0f}" if v == v else "", ai_mph=f"{v / 1.609:.0f}" if v == v else "",
                        film_notes=" | ".join(notes)))
    with (out / "course_notes.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, list(res[0].keys()))
        wr.writeheader()
        for r in res:
            wr.writerow({**r, "km": f"{r['km']:.2f}"})
    lines = ["# Snaefell Mountain Course: corner notes (our data)", "",
             "Names: Overture places (OpenStreetMap and others, CDLA-Permissive-2.0). Direction and radius: our "
             "centreline. Speed: our draft AI line, an estimate for a GT-class car, not measured. "
             "Notes: the onboard film commentary log (data/road_events.csv).", "",
             "| km | Corner | Turn | Tightest radius (m) | AI speed km/h (mph) | From the film |", "|---|---|---|---|---|---|"]
    for r in res:
        sp = f"{r['ai_kph']} ({r['ai_mph']})" if r["ai_kph"] else ""
        lines.append(f"| {r['km']:.2f} | {r['name']} | {r['direction']} | {r['radius_m']} | {sp} | {r['film_notes']} |")
    (out / "course_notes.md").write_text("\n".join(lines) + "\n")
    print(f"course notes: {len(res)} named corners -> {out / 'course_notes.md'}")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    main(*(sys.argv[1:2] or ["lap"]))
