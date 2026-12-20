"""Street furniture audit (13 Dec 2026, Chris: "review the position of all lampposts, gates and yellow barriers around
the course ... and if all lampposts have padding or not").

    python tools/furniture_audit.py sheet <station> [<station> ...] [--side L|R] [--out out/furniture_audit]
        film sheet: the 2023 and 2025 onboards at the true stations 45, 28 and 12 m before each station (the item is
        10-45 m ahead of the bike), one row per film
    python tools/furniture_audit.py strip <from_m> <to_m> [--every 20] [--film video_2023]
        a village strip: one frame every `every` m of true station, 3 x 3 a page
    python tools/furniture_audit.py audit <build> [--out data/furniture_audit.csv]
        every lamp, gate, yellow item and pole pad of a build (its dressing_items.csv and build_info.yaml, the roadside
        log rows the scenery places) checked against the film rows (data/roadside_survey.csv, data/raceday_survey.csv:
        both films, read from every sheet); one row per item with its verdict and the film evidence (film, time)

Frames are cut from the films at the film time the checked alignment gives (tools/film_survey.py frame_at); never by
frame file name (about 32 m off). Sheets go to out/furniture_audit/ (not committed).
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import film_survey as fsv  # noqa: E402

LEADS = (45.0, 28.0, 12.0)          # bike this far before the item: it stands 10-45 m ahead in the frame
FILM_NAMES = {"video_2023": "2023", "video_harrison": "2025"}


def _cap(film):
    import cv2
    return cv2.VideoCapture(str(fsv.WORK / film / fsv.FILMS[film]))


def _frame(cap, t, w=640):
    import cv2
    cap.set(cv2.CAP_PROP_POS_MSEC, float(t) * 1000.0)
    ok, img = cap.read()
    if not ok:
        return None
    h = int(round(img.shape[0] * w / img.shape[1]))
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)


def _label(img, text, y=22):
    import cv2
    cv2.putText(img, text, (8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(img, text, (8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)


def sheet(stations, side="", out=ROOT / "out/furniture_audit", films=("video_2023", "video_harrison"), tag=""):
    import cv2
    out.mkdir(parents=True, exist_ok=True)
    al = {f: fsv.Alignment(f) for f in films}
    caps = {f: _cap(f) for f in films}
    paths = []
    for s in stations:
        rows = []
        for f in films:
            tiles = []
            for lead in LEADS:
                t = float(al[f].time_at(s - lead))
                img = _frame(caps[f], t)
                if img is None:
                    img = np.zeros((360, 640, 3), np.uint8)
                _label(img, f"{FILM_NAMES[f]} film {t:.1f} s, bike {s - lead:.0f} m (item {s:.0f} {side} {lead:.0f} m ahead)")
                tiles.append(img)
            rows.append(np.hstack(tiles))
        page = np.vstack(rows)
        p = out / f"sheet_{int(round(s)):05d}{side}{tag}.jpg"
        cv2.imwrite(str(p), page, [cv2.IMWRITE_JPEG_QUALITY, 85])
        paths.append(p)
        print(p)
    return paths


def strip(a, b, every=20.0, film="video_2023", out=ROOT / "out/furniture_audit", w=640):
    import cv2
    out.mkdir(parents=True, exist_ok=True)
    al, cap = fsv.Alignment(film), _cap(film)
    ss = list(np.arange(a, b + 0.1, every))
    for p0 in range(0, len(ss), 9):
        tiles = []
        for s in ss[p0:p0 + 9]:
            t = float(al.time_at(s))
            img = _frame(cap, t, w)
            _label(img, f"{FILM_NAMES[film]} {t:.1f} s  bike at {s:.0f} m")
            tiles.append(img)
        while len(tiles) % 3:
            tiles.append(np.zeros_like(tiles[0]))
        page = np.vstack([np.hstack(tiles[k:k + 3]) for k in range(0, len(tiles), 3)])
        p = out / f"strip_{FILM_NAMES[film]}_{int(ss[p0]):05d}.jpg"
        cv2.imwrite(str(p), page, [cv2.IMWRITE_JPEG_QUALITY, 85])
        print(p)


# ---------------------------------------------------------------------------------------------------------- audit
def _film_rows(path):
    out = []
    if not path.exists():
        return out
    for r in csv.DictReader(path.open(encoding="utf-8")):
        try:
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        except (TypeError, ValueError):
            continue
        r["a"], r["b"] = a, b
        out.append(r)
    return out


def _ev(r):
    return f"{FILM_NAMES.get(r['film'], r['film'])} film {float(r['t_from_s']):.1f} s"


class Films:
    """The film rows (data/roadside_survey.csv, survey_additions.csv, raceday_survey.csv), with lookups by kind,
    value, side and station."""

    def __init__(self, root=ROOT):
        self.rows = _film_rows(root / "data/roadside_survey.csv") + _film_rows(root / "data/survey_additions.csv")
        self.race = _film_rows(root / "data/raceday_survey.csv")
        self.edges = {"L": [], "R": []}
        for r in self.rows:
            if r["kind"] == "edge" and r["confidence"] in ("med", "high") and r["value"] != "unclear":
                for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                    self.edges[sd].append((r["a"], r["b"]))

    def covered(self, side, s, pad=10.0):
        return any(a - pad <= s <= b + pad for a, b in self.edges.get(side, []))

    def near(self, rows, kind, values, side, s, reach, conf=("low", "med", "high"), notes=None):
        hit = []
        for r in rows:
            if r["kind"] != kind or (values and r["value"] not in values) or r["confidence"] not in conf:
                continue
            if side and side not in (("L", "R") if r["side"] == "B" else (r["side"],)):
                continue
            if notes and not re.search(notes, r.get("notes", ""), re.I):
                continue
            d = 0.0 if r["a"] <= s <= r["b"] else min(abs(s - r["a"]), abs(s - r["b"]))
            if d <= reach:
                hit.append((d, r))
        hit.sort(key=lambda t: (t[0], t[1]["film"] != "video_2023"))
        return hit


def _runs_cfg(root=ROOT):
    import yaml
    c = yaml.safe_load((root / "config/dressing.yaml").read_text(encoding="utf-8"))
    return (c.get("lamps") or {}).get("film_runs") or []


def audit(build, out):
    """One row per lamp, gate, yellow item and pole pad of a build, with its verdict against the films."""
    import yaml
    F = Films()
    runs = _runs_cfg()
    rows = []

    def in_run(side, s):
        return next((r for r in runs if r.get("enabled", True) and r["side"] in (side, "B") and r["from_m"] - 5 <= s <= r["to_m"] + 5), None)

    def add(cls, kind, s, side, source, tag, verdict, why, ev=""):
        rows.append(dict(cls=cls, kind=kind, station_m=round(float(s), 1), side=side, source=source, tag=tag,
                         verdict=verdict, why=why, film_evidence=ev))

    di = list(csv.DictReader((build / "dressing_items.csv").open(encoding="utf-8")))
    placed_lamps = {"L": [], "R": []}
    # ---- lamps
    lamp_items = [(float(r["station_m"]), r["side"], r["source"], r.get("notes", "")) for r in di if r["kind"] == "street_lamp"]
    lamp_items += [(float(r["station_m"]), r["side"], r["source"], "lamp column under a film pad") for r in di
                   if r["kind"] == "film_padding" and r.get("notes", "").startswith("lamp")]
    pl = build / "placements.csv"
    if pl.exists():
        for r in csv.DictReader(pl.open()):
            if r["kind"] == "street_lamp":
                lamp_items.append((float(r["station_m"]), "L" if float(r["offset_m"]) > 0 else "R", "map (OSM street_lamp)", ""))
    bi = yaml.safe_load((build / "build_info.yaml").read_text(encoding="utf-8")) if (build / "build_info.yaml").exists() else {}
    log_lamps = ((bi.get("film_log_by_kind") or {}).get("lamp_post", 0))
    if log_lamps:
        for r in csv.DictReader((ROOT / "data/roadside_reference.csv").open(encoding="utf-8")):
            if r["feature"] == "lamp_post":
                a, b = float(r["station_from_m"]), float(r["station_to_m"])
                for s in np.arange(a + 2.0, b, 35.0):
                    for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                        lamp_items.append((s, sd, "roadside log (2008 guide / old film log), every 35 m", r["notes"]))
    for s, sd, src, note in lamp_items:
        placed_lamps[sd].append(s)
        seen = F.near(F.rows, "furniture", ("street_lamp",), sd, s, 30.0, conf=("med", "high"))
        pad = F.near(F.race, "barrier", ("padding",), sd, s, 15.0, notes=r"lamp")
        other = F.near(F.rows, "furniture", ("street_lamp",), "R" if sd == "L" else "L", s, 30.0, conf=("med", "high"))
        run = in_run(sd, s)
        tag = "SEEN" if src.startswith("seen") or "pad" in note else "ESTIMATED"
        if seen:
            add("lamp", "street_lamp", s, sd, src, tag, "keep", f"film lamp {seen[0][0]:.0f} m away", _ev(seen[0][1]))
        elif pad:
            add("lamp", "street_lamp", s, sd, src, tag, "keep", "film pad round a lamp", _ev(pad[0][1]))
        elif run:
            add("lamp", "street_lamp", s, sd, src, tag, "keep", f"in a run of columns the strips show ({run['why'][:60]})", run.get("film", ""))
        elif other:
            add("lamp", "street_lamp", s, sd, src, tag, "wrong_side", "the films show the lamp on the other side", _ev(other[0][1]))
        elif F.covered(sd, s):
            add("lamp", "street_lamp", s, sd, src, tag, "remove", "both films cover this side; no lamp column here")
        else:
            add("lamp", "street_lamp", s, sd, src, tag, "unverified", "no film reads this side")
    for r in F.rows:
        if r["kind"] == "furniture" and r["value"] == "street_lamp" and r["confidence"] in ("med", "high"):
            s = (r["a"] + r["b"]) / 2
            for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                if not any(abs(s - q) <= 20 for q in placed_lamps[sd]):
                    add("lamp", "street_lamp", s, sd, "film survey", "SEEN", "missing", "film lamp with no lamp built within 20 m", _ev(r))
    # ---- pads
    for r in di:
        if r["kind"] not in ("bale_wrap", "film_padding", "lamp_pad"):
            continue
        s, sd = float(r["station_m"]), r["side"]
        pad = F.near(F.race, "barrier", ("padding",), sd, s, 25.0)
        what = (r.get("notes") or "").split(":")[0]
        if r["kind"] == "film_padding" or r["kind"] == "lamp_pad" and r["source"].startswith("seen"):
            v, why = "keep", f"pad seen ({what or 'lamp'})"
            if what == "telegraph_pole" and in_run(sd, s):
                v, why = "retype", "an 8.5 m timber pole with a cross-arm under a pad in a run of lamp columns: the film shows a lamp column"
            add("pad", r["kind"], s, sd, r["source"], "SEEN", v, why, _ev(pad[0][1]) if pad else "")
        elif pad and pad[0][0] <= 10:
            add("pad", r["kind"], s, sd, r["source"], "SEEN", "keep", f"film pad {pad[0][0]:.0f} m away", _ev(pad[0][1]))
        elif pad:
            add("pad", r["kind"], s, sd, r["source"], "ESTIMATED", "move", f"pad drawn on a rule pole {pad[0][0]:.0f} m from the film's pad", _ev(pad[0][1]))
        else:
            add("pad", r["kind"], s, sd, r["source"], "ESTIMATED", "remove" if F.covered(sd, s) else "unverified", "no pad in the films here")
    # ---- gates
    for r in di:
        if r["kind"] not in ("field_gate", "garden_gate", "driveway"):
            continue
        s, sd = float(r["station_m"]), r["side"]
        op = F.near(F.rows, "opening", None, sd, s, 30.0)
        gate_ok = [o for o in op if o[1]["value"] in ("field_gate", "junction_lane") or
                   o[1]["value"] == "drive" and "gate" in o[1]["notes"].lower()]
        if r["kind"] == "driveway" and F.near(F.rows, "opening", None, sd, s, 20.0):
            # a driveway is a gap in a front wall, not a gate: any film opening within 20 m bears it out
            o = F.near(F.rows, "opening", None, sd, s, 20.0)[0]
            add("gate", r["kind"], s, sd, r["source"], "ESTIMATED", "keep", f"film {o[1]['value']} {o[0]:.0f} m away (a gap, no gate)", _ev(o[1]))
        elif gate_ok:
            o = gate_ok[0]
            add("gate", r["kind"], s, sd, r["source"], "ESTIMATED", "keep", f"film {o[1]['value']} {o[0]:.0f} m away: {o[1]['notes'][:50]}", _ev(o[1]))
        elif op:
            o = op[0]
            add("gate", r["kind"], s, sd, r["source"], "ESTIMATED", "remove",
                f"the film's opening is a {o[1]['value']} with no gate ({o[1]['notes'][:40]}): a five-bar gate across it is wrong", _ev(o[1]))
        elif F.covered(sd, s):
            add("gate", r["kind"], s, sd, r["source"], "ESTIMATED", "remove", "the films show an unbroken edge: no opening within 30 m")
        else:
            add("gate", r["kind"], s, sd, r["source"], "ESTIMATED", "unverified", "no film reads this side")
    rank = {("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3, ("video_harrison", "med"): 2}
    gates = [r for r in F.rows if r["kind"] == "opening" and r["value"] in ("field_gate", "drive") and rank.get((r["film"], r["confidence"]), 0) >= 2]
    gates.sort(key=lambda r: -rank[(r["film"], r["confidence"])])
    kept = []
    for r in gates:
        s = (r["a"] + r["b"]) / 2
        for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
            dup = next((k for k in kept if k[0] == sd and k[2] == r["value"] and k[3] != r["film"] and abs(k[1] - s) < 25), None)
            what = "field_gate (five-bar gate in a film opening)" if r["value"] == "field_gate" else "drive (pillars in a film opening)"
            if dup:
                add("gate", what, s, sd, "film survey opening", "SEEN", "remove",
                    f"the same opening read by the other film {abs(dup[1] - s):.0f} m away: drawn twice", _ev(r))
            else:
                kept.append((sd, s, r["value"], r["film"]))
                add("gate", what, s, sd, "film survey opening", "SEEN", "keep", r["notes"][:70], _ev(r))
    # ---- yellow
    for r in di:
        if r["kind"] != "grit_bin":
            continue
        s, sd = float(r["station_m"]), r["side"]
        g = F.near(F.rows, "furniture", ("grit_bin",), sd, s, 30.0)
        if g:
            add("yellow", "grit_bin", s, sd, r["source"], "ESTIMATED", "keep", g[0][1]["notes"][:60], _ev(g[0][1]))
        else:
            add("yellow", "grit_bin", s, sd, r["source"], "ESTIMATED", "remove" if F.covered(sd, s) else "unverified",
                "yellow box by rule at a junction; the films show no grit bin within 30 m")
    if (bi.get("film_log_by_kind") or {}).get("posts_yellow"):
        for r in csv.DictReader((ROOT / "data/roadside_reference.csv").open(encoding="utf-8")):
            if r["feature"] == "posts_yellow":
                for s in np.arange(float(r["station_from_m"]) + 2.0, float(r["station_to_m"]), 6.0):
                    add("yellow", "posts_yellow", s, r["side"], "roadside log (2008 circuit guide)", "ESTIMATED", "remove",
                        "2023 film 1112-1118 s and 2025 film 919-924 s show white marker posts with red reflectors (no yellow paint) on the right before Keppel Gate", "2023 film 1115.0 s")
    for r in di:
        if r["kind"] == "yellow_gap_barrier" or r["kind"] == "kerb_barrier_yellow":
            s, sd = float(r["station_m"]), r["side"]
            y = F.near(F.race, "barrier", ("crowd_barrier_yellow",), sd, s, 15.0)
            add("yellow", r["kind"], s, sd, r["source"], "SEEN" if y else "ESTIMATED", "keep" if y else
                ("remove" if F.covered(sd, s) else "unverified"), "film shows yellow barriers here" if y else "no yellow barrier in the films", _ev(y[0][1]) if y else "")
    # yellow panels across mouths by rule (scenery._gap_barriers) where the race-day films do not cover the mouth
    jp = build / "junctions.csv"
    if jp.exists() and not any(r["kind"] == "yellow_gap_barrier" for r in di):
        import sys as _s
        _s.path.insert(0, str(ROOT / "pipeline"))
        import raceday
        cells = raceday.RaceDay(ROOT).barrier_cells()
        for r in csv.DictReader(jp.open()):
            s, sd, m = float(r["station_m"]), r["side"], float(r["mouth_m"] or 8)
            cs = range(int((s - m / 2) // 10), int((s + m / 2) // 10) + 1)
            if all((sd, c) in cells for c in cs):
                continue                                 # the films decide this mouth
            y = F.near(F.race, "barrier", ("crowd_barrier_yellow",), sd, s, 15.0)
            add("yellow", "yellow_gap_barrier", s, sd, "rule (scenery._gap_barriers: every mouth the race-day films do not cover)",
                "ESTIMATED", "keep" if y else ("remove" if F.covered(sd, s) else "unverified"),
                f"{r['class']} {r['name']}: " + ("film shows yellow barriers" if y else "no race-day film row covers this mouth"), _ev(y[0][1]) if y else "")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["cls"], r["station_m"])))
    from collections import Counter
    c = Counter((r["cls"], r["kind"].split(" ")[0], r["verdict"]) for r in rows)
    for k in sorted(c):
        print(*k, c[k])
    print(out)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["sheet", "strip", "audit"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--side", default="")
    ap.add_argument("--every", type=float, default=20.0)
    ap.add_argument("--film", default="video_2023")
    ap.add_argument("--out", default=None)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    if a.cmd == "sheet":
        sheet([float(x) for x in a.args], a.side, Path(a.out) if a.out else ROOT / "out/furniture_audit", tag=a.tag)
    elif a.cmd == "strip":
        strip(float(a.args[0]), float(a.args[1]), a.every, a.film, Path(a.out) if a.out else ROOT / "out/furniture_audit")
    else:
        audit(Path(a.args[0]), Path(a.out) if a.out else ROOT / "data/furniture_audit.csv")


if __name__ == "__main__":
    main()
