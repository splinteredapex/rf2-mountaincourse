"""Survey alignment check: do the film survey's rows stand where the map has the same things?

Runs in every `tools/film_survey.py merge` and in every build (Scenery.build), per film:

* each `junction_road` row of med or high confidence against the nearest mapped mouth on its side (build/<section>/junctions.csv): a public
  road's, or one of any class (service road, track) within 25 m, since the films call many of those a road. Drives
  and tracks further off are too many to tell apart;
* each `building` row of med or high confidence against the nearest mapped footprint on its side within 45 m of
  the road edge: 0 where the row's stations overlap the footprint's, otherwise the gap along the road.

The offset is row minus map (positive: the film row stands further round the lap than the map). A row with nothing
mapped within `reach_m` is counted as unmatched and not scored: the films show junctions and buildings the map
lacks. Per kilometre and film it reports the median and the worst offset; a kilometre whose median over three rows
or more (all rows, or the junction rows alone) is over `fail_m` FAILS, and the merge or the build stops. A single row over `fail_m` is listed as a warning:
it is either a row to look at or a thing the map has elsewhere. Written to build/<section>/survey_alignment.csv.

In a town the nearest mouth or footprint is never far, so rows 90 m out can each read as 10 m. The check therefore
also slides each kilometre's rows along the road (-150 to +150 m): if they fit the map clearly better somewhere
else, that distance is the kilometre's drift (see drift()): a warning, and a FAIL when it is over `fail_m`, saves
10 m of mean offset or more and rests on twelve rows or more. Run on the survey as it stood before the accuracy
passes of 12 Dec it names the kilometres the four sectors then corrected by hand (5, 7, 10, 16, 23, 24, 37). It
cannot see a stretch with no mapped building or road junction (Barregarrow, the Mountain), nor the last 20 m:
checked anchors (data/film_anchors.csv) do that.
MEASURED: the map side (junction mouths, footprints). SEEN: the film rows. Knobs: scenery.survey_alignment
(fail_m, reach_m, strict).
"""
from __future__ import annotations
import csv
from pathlib import Path

import numpy as np

ROAD_CLASSES = {"trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street"}
NOT_BUILDINGS = {"other", "campsite", "caravan_site", "ruin"}
FAIL_M, REACH_M, MIN_ROWS, NEAR_M = 40.0, 150.0, 3, 25.0
DRIFT_GAIN_FAIL, DRIFT_FAIL_ROWS = 10.0, 12   # a slide must save this many metres of mean offset, over this many
#                                               rows or more, to FAIL a kilometre; below that it is a warning (with 8
#                                               or 9 rows the same kilometre read 40 m on before and after a 95 m move)
COLS = ["film", "km", "rows", "median_m", "worst_m", "worst_at_m", "junction_rows", "junction_median_m",
        "junction_worst_m", "building_rows", "building_median_m", "building_worst_m", "unmatched", "drift_m", "status"]


class MapSide:
    """The map's junction mouths and footprints by side, and the offset of a film row from the nearest one."""

    def __init__(self, junctions, buildings):
        # a film junction is matched to a public road's mouth, or to a mouth of any class (service road, track)
        # that stands within NEAR_M of it: the films call many of those a road
        self.jroad = {sd: np.array(sorted(s for s, side, cls, _ in junctions if side == sd and cls in ROAD_CLASSES))
                      for sd in "LR"}
        self.jany = {sd: np.array(sorted(s for s, side, cls, _ in junctions if side == sd)) for sd in "LR"}
        self.b = {sd: np.array(sorted((a, b) for a, b, side in buildings if side == sd)).reshape(-1, 2) for sd in "LR"}

    def offset(self, kind, a, b, sd, reach=REACH_M):
        """Row minus map (m) for a junction at a, or a building from a to b, on side sd; None if nothing in reach."""
        if kind == "junction":
            d = np.r_[a - self.jroad[sd], [x for x in a - self.jany[sd] if abs(x) <= NEAR_M]]
        else:
            bs = self.b[sd]
            d = np.where(bs[:, 0] > b, b - bs[:, 0], np.where(bs[:, 1] < a, a - bs[:, 1], 0.0)) if len(bs) else np.array([])
        if not len(d):
            return None
        k = int(np.argmin(np.abs(d)))
        return float(d[k]) if abs(d[k]) <= reach else None


def survey_rows(rows, lo=-1e9, hi=1e9):
    """(film, kind, from, to, side, what) of the rows the check uses: junction_road and building rows of med or
    high confidence between lo and hi."""
    out = []
    for r in rows:
        try:
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"] or r["station_from_m"])))
        except (TypeError, ValueError):
            continue
        if b < lo or a > hi or r.get("side") not in ("L", "R") or r.get("confidence") not in ("med", "high"):
            continue
        if r.get("kind") == "opening" and r.get("value") == "junction_road":
            out.append((r["film"], "junction", a, a, r["side"], (r.get("notes") or "")[:60]))
        elif r.get("kind") == "building" and r.get("value") not in NOT_BUILDINGS:
            out.append((r["film"], "building", a, b, r["side"], f"{r.get('value')}: {(r.get('notes') or '')[:50]}"))
    return out


def offsets(rows, junctions, buildings, lo=-1e9, hi=1e9, reach=REACH_M):
    """[(film, kind, station, side, offset or None, what)] for the junction and building rows between lo and hi.
    junctions: (station, side, class, name); buildings: (station from, station to, side)."""
    ms = MapSide(junctions, buildings)
    return [(film, kind, (a + b) / 2, sd, ms.offset(kind, a, b, sd, reach), what)
            for film, kind, a, b, sd, what in survey_rows(rows, lo, hi)]


def drift(rows, junctions, buildings, lo=-1e9, hi=1e9, window=1000.0, span=200.0, cap=60.0, gain=5.0, min_rows=6):
    """Per film and kilometre: the shift along the road at which the film's rows would fit the map best, if that
    fit is clearly better than where they stand. In a town the nearest mouth or footprint is never far, so rows
    90 m out can each read as 10 m; but slid back together they all land at once. For each shift of -span..span
    (10 m steps) the cost is the mean offset (capped at `cap`; a row with nothing in reach costs `cap`). A shift
    is reported when it lowers the cost by `gain` metres or more over `min_rows` rows or more; the single worst row
    is left out of the cost.
    Returns {(film, km): (shift_m, cost as placed, cost at the shift, rows)}; shift_m is what should be ADDED to
    the rows' stations (so the rows stand -shift_m from the map)."""
    ms = MapSide(junctions, buildings)
    by = {}
    for film, kind, a, b, sd, _ in survey_rows(rows, lo, hi):
        by.setdefault((film, int(((a + b) / 2) // window)), []).append((kind, a, b, sd))
    out = {}
    for key, v in by.items():
        if len(v) < min_rows:
            continue

        def cost(d):
            o, w = [], []
            for k, a, b, sd in v:
                if k == "junction":           # public roads only here, and counted three times: in a town a mouth
                    js = ms.jroad[sd]         # of some class is never far, and a terrace overlaps at any shift
                    o.append(min(cap, float(np.abs(a + d - js).min())) if len(js) else cap)
                    w.append(3.0)
                else:
                    x = ms.offset(k, a + d, b + d, sd, cap)
                    o.append(cap if x is None else abs(x))
                    w.append(1.0)
            o, w = np.array(o), np.array(w)
            i = int(np.argmax(o * w))         # the one worst row is left out: a single film-only house or junction
            o, w = np.delete(o, i), np.delete(w, i)      # must not read as drift
            return float((o * w).sum() / w.sum())
        c0 = cost(0.0)
        best = min(((cost(d), abs(d), d) for d in np.arange(-span, span + 1, 10.0)))
        if c0 - best[0] >= gain and best[2] != 0:
            out[key] = (float(best[2]), c0, best[0], len(v))
    return out


def table(offs, fail_m=FAIL_M, drifts=None):
    """Per film and kilometre: counts, median and worst absolute offset, the drift (see drift()), status (ok, warn,
    FAIL)."""
    drifts = drifts or {}
    by = {}
    for film, kind, s, sd, off, what in offs:
        by.setdefault((film, int(s // 1000)), []).append((kind, s, sd, off, what))
    out = []
    for (film, km), v in sorted(by.items()):
        m = [(abs(o), s) for _, s, _, o, _ in v if o is not None]
        row = {"film": film, "km": km, "rows": len(m), "unmatched": sum(1 for x in v if x[3] is None)}
        for name, kinds in (("", ("junction", "building")), ("junction_", ("junction",)), ("building_", ("building",))):
            ab = [abs(o) for k, _, _, o, _ in v if o is not None and k in kinds]
            if name:
                row[name + "rows"] = len(ab)
            row[name + "median_m"] = f"{np.median(ab):.0f}" if ab else ""
            row[name + "worst_m"] = f"{max(ab):.0f}" if ab else ""
        row["worst_at_m"] = f"{max(m)[1]:.0f}" if m else ""
        med = float(np.median([x[0] for x in m])) if m else 0.0
        jm = [abs(o) for k, _, _, o, _ in v if o is not None and k == "junction"]
        dr = drifts.get((film, km))
        row["drift_m"] = f"{-dr[0]:+.0f}" if dr else ""
        bad = (len(m) >= MIN_ROWS and med > fail_m) or (len(jm) >= MIN_ROWS and float(np.median(jm)) > fail_m) \
            or (dr is not None and abs(dr[0]) > fail_m and dr[1] - dr[2] >= DRIFT_GAIN_FAIL and dr[3] >= DRIFT_FAIL_ROWS)
        row["status"] = "FAIL" if bad else "warn" if dr is not None or (m and max(m)[0] > fail_m) else "ok"
        out.append(row)
    return out


def check(rows, junctions, buildings, lo=-1e9, hi=1e9, out_csv=None, fail_m=FAIL_M, reach=REACH_M, log=print):
    """Runs the check, writes out_csv, logs a summary. Returns (table rows, failed kilometres)."""
    offs = offsets(rows, junctions, buildings, lo, hi, reach)
    drifts = drift(rows, junctions, buildings, lo, hi)
    tab = table(offs, fail_m, drifts)
    for (film, km), (d, c0, c1, n) in sorted(drifts.items()):
        log(f"survey alignment {film} km {km}: the {n} rows fit the map better {abs(d):.0f} m "
            f"{'further on' if d > 0 else 'back'} (mean offset {c0:.0f} m as placed, {c1:.0f} m there)"
            + (" - FAIL" if abs(d) > fail_m and c0 - c1 >= DRIFT_GAIN_FAIL and n >= DRIFT_FAIL_ROWS else " - look at it"))
    if out_csv is not None:
        Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
        with open(out_csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLS)
            w.writeheader()
            w.writerows(tab)
    what = "junction and building rows" if buildings else "junction rows (no mapped buildings given)"
    for film in sorted({o[0] for o in offs}):
        fo = [o for o in offs if o[0] == film]
        for kind in ("junction", "building"):
            ab = np.array([abs(o[4]) for o in fo if o[1] == kind and o[4] is not None])
            if len(ab):
                log(f"survey alignment {film} {kind}s: {len(ab)} rows against the map, median {np.median(ab):.0f} m, "
                    f"90th percentile {np.percentile(ab, 90):.0f} m, worst {ab.max():.0f} m, over {fail_m:.0f} m "
                    f"{int((ab > fail_m).sum())}; unmatched {sum(1 for o in fo if o[1] == kind and o[4] is None)}")
        ft = [t for t in tab if t["film"] == film and t["rows"]]
        if ft:
            worst = max(ft, key=lambda t: float(t["median_m"]))
            log(f"survey alignment {film}: {len(ft)} km with {what}; worst km median {worst['median_m']} m "
                f"(km {worst['km']}); km over {fail_m:.0f} m: "
                f"{sum(1 for t in ft if t['status'] == 'FAIL')} failed, {sum(1 for t in ft if t['status'] == 'warn')} with a single row over")
        over = sorted((o for o in fo if o[4] is not None and abs(o[4]) > fail_m), key=lambda o: -abs(o[4]))
        if over:
            log(f"survey alignment {film}: rows over {fail_m:.0f} m (look at these, or the map has the thing elsewhere): " +
                "; ".join(f"{o[1]} {o[2]:.0f} {o[3]} {o[4]:+.0f} m" for o in over[:12]) +
                (f"; and {len(over) - 12} more" if len(over) > 12 else ""))
    failed = [t for t in tab if t["status"] == "FAIL"]
    if failed:
        log("SURVEY ALIGNMENT FAILED: " + "; ".join(
            f"{t['film']} km {t['km']}: median {t['median_m']} m over {t['rows']} rows, junctions {t['junction_median_m'] or '-'} m over {t['junction_rows']}, drift {t['drift_m'] or '-'} m" for t in failed) +
            f". The film rows there stand more than {fail_m:.0f} m from the map: add a checked anchor to "
            "data/film_anchors.csv (docs/film-survey.md, Alignment) and run tools/film_survey.py merge.")
    return tab, failed


def place_buildings(geoms, pe, pn, le, ln, half, st, reach=45.0):
    """(station from, station to, side) of each footprint within `reach` of the road edge."""
    import shapely
    from scipy.spatial import cKDTree
    tree = cKDTree(np.c_[pe, pn])
    out = []
    for g in geoms:
        xy = shapely.get_coordinates(g)[:, :2]
        if not len(xy):
            continue
        _, j = tree.query(xy)
        lat = (xy[:, 0] - pe[j]) * le[j] + (xy[:, 1] - pn[j]) * ln[j]
        if float((np.abs(lat) - half[j]).min()) > reach:
            continue
        jc = int(tree.query([g.centroid.x, g.centroid.y])[1])
        side = "L" if (g.centroid.x - pe[jc]) * le[jc] + (g.centroid.y - pn[jc]) * ln[jc] > 0 else "R"
        out.append((float(st[j].min()), float(st[j].max()), side))
    return out


def map_from_build(build: Path, root: Path):
    """(junctions, buildings, lo, hi) for a built section, without building: junctions.csv and centreline.csv of
    the build, footprints from data/raw/iom_building.parquet. Buildings is [] if the map data is not there."""
    import yaml
    cl = np.array([(float(r["station_m"]), float(r["x_east"]), float(r["y_north"]), float(r["width_m"]),
                    float(r["heading_deg"])) for r in csv.DictReader(open(build / "centreline.csv"))])
    info = yaml.safe_load((build / "build_info.yaml").read_text())
    st = cl[:, 0]                                  # lap stations; junctions.csv counts from the section's start
    junc = [(float(r["station_m"]) + float(st[0]), r["side"], r["class"], r.get("name", ""))
            for r in csv.DictReader(open(build / "junctions.csv", encoding="utf-8"))]
    bld = []
    raw = root / "data/raw/iom_building.parquet"
    if raw.exists():
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from pyproj import Transformer
        from shapely.geometry import LineString
        from scenery import load
        to_grid = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
        e0, n0 = to_grid.transform(info["origin_lon"], info["origin_lat"])
        pe, pn = cl[:, 1] + e0, cl[:, 2] + n0
        te, tn = np.gradient(pe), np.gradient(pn)
        nrm = np.hypot(te, tn)
        te, tn = te / nrm, tn / nrm
        geoms = [g for r, g in load(raw, LineString(np.c_[pe, pn]).buffer(80.0), lambda r: not r.get("is_underground"))]
        bld = place_buildings(geoms, pe, pn, -tn, te, cl[:, 3] / 2, st)
    return junc, bld, float(st[0]), float(st[-1])


def build_hook(sc, out: Path):
    """Called from Scenery.build: checks data/roadside_survey.csv against this build's junction mouths and mapped
    footprints, writes <out>/survey_alignment.csv, and stops the build if a kilometre fails (strict: false only
    logs it)."""
    c = sc.c.get("survey_alignment")
    c = {} if c is None or c is True else ({"on": False} if c is False else dict(c))
    path = getattr(sc, "work", sc.root) / "data/roadside_survey.csv"
    if not c.get("on", True) or not path.exists():
        return None
    sc.junctions()
    st = np.asarray(sc.st, float)
    junc = [(float(j["station_m"]) + float(st[0]), j["side"], j["class"], j["name"]) for j in sc.junction_list]
    geoms = [g for r, g in sc.buildings if not r.get("film_added")]
    bld = place_buildings(geoms, sc.pe, sc.pn, sc.le, sc.ln, sc.half, st)
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    fail_m = float(c.get("fail_m", FAIL_M))
    tab, failed = check(rows, junc, bld, float(st[0]), float(st[-1]), Path(out) / "survey_alignment.csv", fail_m,
                        float(c.get("reach_m", REACH_M)))
    scored = [float(t["median_m"]) for t in tab if t["rows"]]
    sc.stats["survey_alignment"] = {"km_checked": len(scored), "worst_km_median_m": max(scored) if scored else None,
                                    "km_failed": len(failed)}
    if failed and c.get("strict", True):
        raise SystemExit(f"build stopped: the film survey is more than {fail_m:.0f} m from the map in "
                         f"{len(failed)} km (see the lines above and {out}/survey_alignment.csv)")
    return tab
