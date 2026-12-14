"""Telegraph and power pole audit (14 Dec 2026; review-v0.21.0: 489 telegraph poles and 29 power poles by rule).

    python tools/pole_audit.py osm [--out out/pole_audit/osm_poles.csv]
        the map's power poles, utility poles and overhead lines within 60 m of the course, with station, side, offset,
        and where a mapped line crosses the course
    python tools/pole_audit.py inventory <build>
        every pole a build places (dressing_items.csv, placements.csv, the roadside-log rows the scenery draws), with
        its source
    python tools/pole_audit.py audit <build> [--out data/pole_audit.csv]
        each pole of a build against the films: the per-side pole lines of the strip pass (config/dressing.yaml
        poles.film_lines), the survey's telegraph_pole rows (data/roadside_survey.csv) and the race-day pads round poles
        (data/raceday_survey.csv); one row per pole with its verdict, plus the poles the films show and the build lacks
    python tools/pole_audit.py strip <from_m> <to_m> [--every 100] [--film video_2023]
        frames by true station, 3 x 3 a page, 480 px tiles (the strip pass; out/pole_audit/strips)
    python tools/pole_audit.py sheet <station> [...] [--side L|R]
        both films at 45, 28 and 12 m before each station (tools/furniture_audit.py sheet)

Frames are cut at the film time of the checked alignment (tools/film_survey.py Alignment.time_at), never by frame file
name. Sheets and strips go to out/pole_audit/ (not committed).
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
MAIN = ROOT.parents[2] if ROOT.parent.name == "worktrees" else ROOT    # a worktree writes to the main checkout's out/
OUT = MAIN / "out/pole_audit"
FILM_NAMES = {"video_2023": "2023", "video_harrison": "2025"}


# ---------------------------------------------------------------------------------------------------------- course
class Course:
    """The data-station line (data/course_centreline.csv, BNG metres): station and signed offset (+ left) of points."""

    def __init__(self):
        rows = list(csv.DictReader((ROOT / "data/course_centreline.csv").open(encoding="utf-8")))
        self.s = np.array([float(r["station_m"]) for r in rows])
        self.p = np.array([[float(r["easting"]), float(r["northing"])] for r in rows])
        # densify to 2 m so the nearest vertex is close to the foot of the perpendicular
        L = self.s[-1]
        ss = np.arange(0.0, L, 2.0)
        self.ds = ss
        self.dp = np.c_[np.interp(ss, self.s, self.p[:, 0]), np.interp(ss, self.s, self.p[:, 1])]
        d = np.gradient(self.dp, axis=0)
        self.t = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        from scipy.spatial import cKDTree
        self.kd = cKDTree(self.dp)
        self.lap = L

    def locate(self, x, y):
        _, i = self.kd.query([x, y])
        v = np.array([x, y]) - self.dp[i]
        t = self.t[i]
        along = float(v @ t)
        off = float(t[0] * v[1] - t[1] * v[0])        # + = left of travel
        return float(self.ds[i] + along), off


def osm(out=None, reach=60.0):
    """Map power poles, utility poles and overhead lines near the course."""
    import pyarrow.parquet as pq
    from pyproj import Transformer
    from shapely import wkb
    from shapely.geometry import LineString
    to_grid = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
    C = Course()
    t = pq.read_table(ROOT / "data/raw/iom_infrastructure.parquet").to_pylist()
    course = LineString(C.p)
    rows = []
    for r in t:
        if r["class"] not in ("power_pole", "utility_pole", "minor_line", "line", "cable", "tower"):
            continue
        g = wkb.loads(r["geometry"])
        xy = np.array(g.coords if g.geom_type in ("Point", "LineString") else [])
        if not len(xy):
            continue
        e, n = to_grid.transform(xy[:, 0], xy[:, 1])
        xy = np.c_[e, n]
        if g.geom_type == "Point":
            s, o = C.locate(*xy[0])
            if abs(o) <= reach:
                rows.append(dict(kind=r["class"], station_m=round(s, 1), side="L" if o > 0 else "R", offset_m=round(o, 1),
                                 crosses="", osm_id=r["id"]))
        else:
            ln = LineString(xy)
            if ln.distance(course) > reach:
                continue
            x = ln.intersection(course)
            pts = [x] if x.geom_type == "Point" else list(getattr(x, "geoms", []))
            for p in pts:
                s, _ = C.locate(p.x, p.y)
                rows.append(dict(kind=r["class"] + "_crossing", station_m=round(s, 1), side="B", offset_m=0.0,
                                 crosses="yes", osm_id=r["id"]))
            # the line's run beside the course: its vertices within reach
            for k, (xx, yy) in enumerate(xy):
                s, o = C.locate(xx, yy)
                if abs(o) <= reach:
                    rows.append(dict(kind=r["class"] + "_vertex", station_m=round(s, 1), side="L" if o > 0 else "R",
                                     offset_m=round(o, 1), crosses="", osm_id=r["id"]))
    rows.sort(key=lambda r: r["station_m"])
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(out, Counter(r["kind"] for r in rows))
    return rows


# ---------------------------------------------------------------------------------------------------------- inventory
EVERY_LOG_M = 55.0                    # pipeline/street_furniture.EVERY_M["telegraph_pole"]


def inventory(build):
    """Every pole a build places: (kind, station, side, offset or '', source, notes)."""
    import yaml
    items = []
    di = list(csv.DictReader((build / "dressing_items.csv").open(encoding="utf-8")))
    for r in di:
        k, n = r["kind"], r.get("notes", "")
        if k in ("telegraph_pole", "power_pole", "film_pole"):
            items.append(dict(kind=k, station_m=float(r["station_m"]), side=r["side"], source=r["source"], notes=n,
                              generator="dressing.poles"))
        elif k == "film_padding" and n.startswith("telegraph_pole"):
            items.append(dict(kind="telegraph_pole (under a film pad)", station_m=float(r["station_m"]), side=r["side"],
                              source=r["source"], notes=n, generator="dressing.film_padding"))
    pl = build / "placements.csv"
    if pl.exists():
        for r in csv.DictReader(pl.open()):
            if r["kind"] == "power_pole":
                items.append(dict(kind="power_pole", station_m=float(r["station_m"]),
                                  side="L" if float(r["offset_m"]) > 0 else "R", source="map (OSM power_pole point)",
                                  notes=f"offset {r['offset_m']} m", generator="scenery.FURNITURE"))
    bi = yaml.safe_load((build / "build_info.yaml").read_text(encoding="utf-8")) if (build / "build_info.yaml").exists() else {}
    if (bi.get("film_log_by_kind") or {}).get("telegraph_pole"):
        for r in csv.DictReader((ROOT / "data/roadside_reference.csv").open(encoding="utf-8")):
            if r["feature"] != "telegraph_pole":
                continue
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            single = r["continuity"] == "single"
            ats = [(a + b) / 2] if single else list(np.arange(a + 2.0, b, EVERY_LOG_M)) or [(a + b) / 2]
            sides = {"L": ("L",), "R": ("R",)}.get(r["side"], ("L",) if single else ("L", "R"))
            for s in ats:
                for sd in sides:
                    items.append(dict(kind="telegraph_pole", station_m=float(s), side=sd,
                                      source="roadside log (data/roadside_reference.csv)", notes=r["notes"][:80],
                                      generator="scenery._log_items"))
    items.sort(key=lambda r: r["station_m"])
    return items


def planned(root=ROOT):
    """The poles poles.mode film places on the whole lap, from the config and the film rows alone (no build): the
    lines at their spacing, the survey poles no line covers, the crossings' poles, the map poles kept. Positions are
    stations before the generator slides a pole off a mouth or a building (up to 12 m), so a lap audit of this set
    is the plan, not the build."""
    pc = _read_section(root)
    NOT = re.compile(r"lamp|sign|traffic|flag|green pole|signal|tram|marker post|white marker", re.I)
    items = []
    placed = {"L": [], "R": []}

    def put(s, sd, src, note=""):
        placed[sd].append(s)
        items.append(dict(kind="film_pole", station_m=float(s), side=sd, source=src, notes=note, generator="dressing.poles_from_films"))

    for ln in pc.get("film_lines") or []:
        if not ln.get("enabled", True):
            continue
        a, b, sp = float(ln["from_m"]), float(ln["to_m"]), float(ln.get("spacing_m", 50))
        n_ = max(1, int(round((b - a) / sp)))
        for sd in ("L", "R") if ln["side"] == "B" else (ln["side"],):
            for k in range(n_ + 1):
                put(a + (b - a) * k / n_, sd, f"film line {a:.0f}-{b:.0f} {sd}, station estimated", ln.get("type", "lv"))
    rows = [r for r in _film_rows(root / "data/roadside_survey.csv") + _film_rows(root / "data/survey_additions.csv")
            if r["kind"] == "furniture" and r["value"] == "telegraph_pole" and r["confidence"] in ("med", "high")
            and not NOT.search(r.get("notes", ""))]
    rows.sort(key=lambda r: (r["film"] != "video_2023", r["confidence"] != "high"))
    for r in rows:
        s = (r["a"] + r["b"]) / 2
        for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
            if not any(abs(s - q) < float(pc.get("dedupe_m", 25)) for q in placed[sd]):
                put(s, sd, f"seen (film {FILM_NAMES.get(r['film'], r['film'])} {float(r['t_from_s']):.0f} s)", r.get("notes", ""))
    for x in pc.get("crossings") or []:
        for sd in ("L", "R"):
            if not any(abs(float(x["at_m"]) - q) < 30 for q in placed[sd]):
                put(float(x["at_m"]), sd, f"film crossing {x['at_m']}", x.get("film", ""))
    far = float(pc.get("map_far_m", 20))
    for r in osm():
        if r["kind"] not in ("power_pole", "utility_pole"):
            continue
        s, sd = r["station_m"], r["side"]
        if abs(r["offset_m"]) < far and not any(abs(s - q) < 30 for q in placed[sd]):
            continue
        if any(abs(s - q) < 10 for q in placed[sd]):
            continue
        items.append(dict(kind="power_pole", station_m=s, side=sd, source="map", notes=f"offset {r['offset_m']} m", generator="dressing.poles_from_films"))
    items.sort(key=lambda r: r["station_m"])
    return items


# ---------------------------------------------------------------------------------------------------------- film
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


def film_lines(root=ROOT):
    import yaml
    c = yaml.safe_load((root / "config/dressing.yaml").read_text(encoding="utf-8"))
    return (c.get("poles") or {}).get("film_lines") or []


class Films:
    """Film evidence of poles: the strip pass's pole lines (config), survey rows, race-day pads round poles."""

    POLE_PAD = re.compile(r"telegraph|wooden pole|timber pole|\bpole\b", re.I)
    NOT_POLE = re.compile(r"lamp|sign|traffic|flag|green pole|signal", re.I)

    def __init__(self, root=ROOT):
        rows = _film_rows(root / "data/roadside_survey.csv") + _film_rows(root / "data/survey_additions.csv")
        self.poles = [r for r in rows if r["kind"] == "furniture" and r["value"] == "telegraph_pole"]
        self.edges = {"L": [], "R": []}
        for r in rows:
            if r["kind"] == "edge" and r["confidence"] in ("med", "high") and r["value"] != "unclear":
                for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                    self.edges[sd].append((r["a"], r["b"]))
        self.pads = [r for r in _film_rows(root / "data/raceday_survey.csv")
                     if r["kind"] == "barrier" and r["value"] == "padding" and self.POLE_PAD.search(r.get("notes", ""))
                     and not self.NOT_POLE.search(r.get("notes", ""))]
        self.lines = [ln for ln in film_lines(root) if ln.get("enabled", True)]

    def line_at(self, side, s, pad=5.0):
        return next((ln for ln in self.lines if ln["side"] in (side, "B") and ln["from_m"] - pad <= s <= ln["to_m"] + pad), None)

    def none_at(self, side, s):
        """The strip pass read this side here and saw no pole line (config poles.film_none)."""
        return next((ln for ln in self.no_lines if ln["side"] in (side, "B") and ln["from_m"] <= s <= ln["to_m"]), None)

    def near(self, rows, side, s, reach):
        hit = []
        for r in rows:
            if side not in (("L", "R") if r["side"] == "B" else (r["side"],)):
                continue
            d = 0.0 if r["a"] <= s <= r["b"] else min(abs(s - r["a"]), abs(s - r["b"]))
            if d <= reach:
                hit.append((d, r))
        hit.sort(key=lambda t: (t[0], t[1]["film"] != "video_2023"))
        return hit


def _read_section(root=ROOT):
    import yaml
    c = yaml.safe_load((root / "config/dressing.yaml").read_text(encoding="utf-8"))
    return (c.get("poles") or {})


def audit(build, out):
    F = Films()
    pc = _read_section()
    F.no_lines = [dict(from_m=a, to_m=b, side="B", why="strip pass: 2023 film every 100 m (Mountain 150 m), 2025 every 200 m",
                       film="out/pole_audit/strips") for a, b in (pc.get("film_read_m") or [])]
    inv = planned() if str(build) == "plan" else inventory(build)
    osm_rows = [r for r in osm() if r["kind"] in ("power_pole", "utility_pole")]
    lo, hi = -1e9, 1e9
    if str(build) != "plan" and (build / "centreline.csv").exists():   # a section build: its own stretch only
        cl = [float(r["station_m"]) for r in csv.DictReader((build / "centreline.csv").open())]
        if cl[-1] - cl[0] < 50000:
            lo, hi = cl[0] + 30.0, cl[-1] - 30.0
    inv = [it for it in inv if lo <= it["station_m"] <= hi]
    rows = []

    def add(**k):
        rows.append(k)

    placed = {"L": [], "R": []}
    for it in inv:
        s, sd = it["station_m"], it["side"]
        placed[sd].append(s)
        line = F.line_at(sd, s)
        seen = F.near(F.poles, sd, s, 30.0)
        pad = F.near(F.pads, sd, s, 15.0)
        none = F.none_at(sd, s)
        other = F.line_at("R" if sd == "L" else "L", s)
        tag = "SEEN" if it["source"].startswith("seen") or it["source"].startswith("film") else "ESTIMATED"
        base = dict(kind=it["kind"], station_m=round(s, 1), side=sd, source=it["source"], generator=it["generator"], tag=tag)
        far = None
        if it["source"].startswith("map"):
            near_osm = [r for r in osm_rows if r["side"] == sd and abs(r["station_m"] - s) < 15.0]
            far = abs(near_osm[0]["offset_m"]) if near_osm else None
        if it["source"].startswith("seen") or it["source"].startswith("film "):
            v, why, ev = "keep", "placed from the films (" + it["source"] + ")", it["source"]
        elif far is not None and far >= float(pc.get("map_far_m", 20.0)) and not line:
            v, why, ev = "keep", f"map pole {far:.0f} m off the road: background line (ESTIMATED; the films show distant poles, not each one)", ""
        elif line:
            v, why, ev = "keep", f"film pole line {line['from_m']}-{line['to_m']} {line['side']}: {line.get('type', 'timber')}", line.get("film", "")
        elif seen:
            v, why, ev = "keep", f"film pole {seen[0][0]:.0f} m away ({seen[0][1]['notes'][:40]})", _ev(seen[0][1])
        elif pad:
            v, why, ev = "keep", f"race-day pad round a pole {pad[0][0]:.0f} m away", _ev(pad[0][1])
        elif other:
            v, why, ev = "wrong_side", f"the films show the pole line on the other side ({other['from_m']}-{other['to_m']})", other.get("film", "")
        elif none:
            v, why, ev = "remove", "no pole line on this side in the strips and no survey pole within 30 m", none.get("film", "")
        else:
            v, why, ev = "unverified", "no film reading of poles on this side here", ""
        add(**base, verdict=v, why=why, film_evidence=ev)
    # poles the films show that the build lacks: survey rows (med/high) and film lines' length
    for r in F.poles:
        if r["confidence"] not in ("med", "high"):
            continue
        s = (r["a"] + r["b"]) / 2
        for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
            if not any(abs(s - q) <= 30 for q in placed[sd]):
                add(kind="telegraph_pole", station_m=round(s, 1), side=sd, source="film survey row", generator="",
                    tag="SEEN", verdict="missing", why=f"film pole with none built within 30 m ({r['notes'][:40]})", film_evidence=_ev(r))
    for ln in F.lines:
        sp = float(ln.get("spacing_m", 55))
        for sd in ("L", "R") if ln["side"] == "B" else (ln["side"],):
            for s in np.arange(ln["from_m"], ln["to_m"] + 1, sp):
                if not any(abs(s - q) <= sp * 0.6 for q in placed[sd]) and not any(
                        abs(s - r["station_m"]) <= sp * 0.6 and r["verdict"] == "missing" and r["side"] == sd for r in rows):
                    add(kind="telegraph_pole", station_m=round(float(s), 1), side=sd, source="film pole line", generator="",
                        tag="SEEN", verdict="missing", why=f"in the film pole line {ln['from_m']}-{ln['to_m']} {ln['side']}, none built within {sp * 0.6:.0f} m",
                        film_evidence=ln.get("film", ""))
    rows = [r for r in rows if lo <= r["station_m"] <= hi]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["station_m"], r["side"])))
    c = Counter((r["kind"].split(" ")[0], r["source"].split(" ")[0], r["verdict"]) for r in rows)
    for k in sorted(c):
        print(*k, c[k])
    print(Counter(r["verdict"] for r in rows))
    print(out)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["osm", "inventory", "audit", "strip", "sheet"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--side", default="")
    ap.add_argument("--every", type=float, default=100.0)
    ap.add_argument("--film", default="video_2023")
    ap.add_argument("--out", default=None)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    import furniture_audit as fa
    if a.cmd == "osm":
        osm(Path(a.out) if a.out else OUT / "osm_poles.csv")
    elif a.cmd == "inventory":
        inv = inventory(Path(a.args[0]))
        print(Counter((r["kind"], r["source"].split(" (")[0]) for r in inv))
    elif a.cmd == "audit":
        audit(Path(a.args[0]), Path(a.out) if a.out else ROOT / "data/pole_audit.csv")
    elif a.cmd == "strip":
        fa.strip(float(a.args[0]), float(a.args[1]), a.every, a.film, Path(a.out) if a.out else OUT / "strips", w=480)
    else:
        fa.sheet([float(x) for x in a.args], a.side, Path(a.out) if a.out else OUT, tag=a.tag)


if __name__ == "__main__":
    main()
