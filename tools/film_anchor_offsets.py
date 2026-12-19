"""The film placement audit's own measure, before and after an anchor change (T-108, docs/film-anchors-applied.md).

    python tools/film_anchor_offsets.py [--before data/film_anchors_before_t108.csv] [--csv out.csv]

For each check point of data/film_placement_audit.csv (191 map points; med and high readings) the film time the
reader found the thing abeam is placed by the old and by the new anchors; the offset is that station less the map
station, less the audit's convention bias (2023 8 m, car 4 m; docs/film-placement-audit.md "Method"). The second
reading (data/film_anchor_second_reading.csv, each film's own convention, no bias) is measured the same way.
+ = the film's rows land late. Per film and 5 km: median, worst and the points over 10 and 20 m.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from film_rekey import Curves, BEFORE  # noqa: E402

BIAS = {"video_2023": 8.0, "video_car2022": 4.0, "video_harrison": 0.0}


def points():
    out = []
    for r in csv.DictReader(open(ROOT / "data/film_placement_audit.csv", encoding="utf-8")):
        if r["film_time_s"] and r["confidence"] in ("med", "high") and not r["note"].startswith("MAP DOUBT"):
            out.append(("first", r["film"], r["check_point"], float(r["map_station_m"]), float(r["film_time_s"]),
                        BIAS[r["film"]]))
    for r in csv.DictReader(open(ROOT / "data/film_anchor_second_reading.csv", encoding="utf-8")):
        if r["second_time_s"] and r["second_conf"] in ("med", "high"):
            out.append(("second", r["film"], r["check_point"], float(r["map_station_m"]), float(r["second_time_s"]), 0.0))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", default=str(BEFORE))
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()
    cur = Curves(a.before)
    rows = []
    for which, film, cp, s, t, bias in points():
        o = float(cur.old[film].station(t)) - s - bias
        n = float(cur.new[film].station(t)) - s - bias
        rows.append(dict(reading=which, film=film, check_point=cp, map_station_m=int(s), film_time_s=t,
                         offset_before_m=round(o), offset_after_m=round(n)))
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    for which in ("first", "second"):
        print(f"## {which} reading ({'audit, bias-corrected' if which == 'first' else 'blind second reading'})")
        print("| film | km | points | median before | median after | worst before | worst after | over 10 m before/after | over 20 m before/after |")
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for film in BIAS:
            sub = [r for r in rows if r["reading"] == which and r["film"] == film]
            if not sub:
                continue
            for k0 in list(range(0, 60000, 5000)) + ["all"]:
                g = sub if k0 == "all" else [r for r in sub if k0 <= r["map_station_m"] < k0 + 5000]
                if not g:
                    continue
                b = np.array([r["offset_before_m"] for r in g])
                n = np.array([r["offset_after_m"] for r in g])
                wb, wn = g[int(np.argmax(np.abs(b)))], g[int(np.argmax(np.abs(n)))]
                km = "all" if k0 == "all" else f"{k0 // 1000}-{k0 // 1000 + 5}"
                print(f"| {film} | {km} | {len(g)} | {np.median(b):+.0f} | {np.median(n):+.0f} | "
                      f"{wb['offset_before_m']:+d} @ {wb['map_station_m']} | {wn['offset_after_m']:+d} @ {wn['map_station_m']} | "
                      f"{int((np.abs(b) > 10).sum())}/{int((np.abs(n) > 10).sum())} | {int((np.abs(b) > 20).sum())}/{int((np.abs(n) > 20).sum())} |")
        print()


if __name__ == "__main__":
    main()
