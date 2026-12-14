"""Race day: what the films saw (people, race barriers by type) against what the build actually placed.

    python tools/raceday_check.py build/lap [--out build/lap/raceday_check] [--from 2800 --to 7800]

The film side is data/raceday_survey.csv read as the generators read it (pipeline/raceday.py): per 10 m cell and
side, people present or absent (a marshal sighting counts as somebody there) and the barrier classes seen (blocks,
air, bales, boards, panels, fence, tape; med or high confidence). The build side is measured from its meshes, not
from the generators' intent:

    people   every person card of the Crowds objects (spectators and marshals, 1.7-2.05 m high) within 25 m of the
             road edge: a flat card is one quad 0.85-1.02 m wide (to 0.19.2); from 0.20.0 a card is folded down its
             middle (pipeline/crowds.py body_card), two half quads 0.40-0.53 m wide sharing the centre foot, each
             double-sided. Each person counts once, at the card's centre foot
    blocks   RaceDay vertices in the atlas material running 6 m or more along the cell and under 1.5 m high (the
             red-and-white modules; pole wraps, huts and posts are points or taller), or barrier_red_white standing
             0.45 m or more high (the tape is the same material, a strip at 1 m: tape)
    air      air_fence*, af_ad_* under 1.45 m high (padded modules and sheeted blocks);  fence: the same over 1.45 m,
             and fence_mesh
    bales    straw, bale_*          boards   ad_*, banner, board_*          panels   barrier_yellow

Scores, per sector and for the lap (film rows are placed to about 20 m, so a film cell is met by the build within
one cell either way; an absence is only broken by the build in the cell itself with no sighting within one cell):

    people    of cells where the film shows somebody: share where the build has somebody (present found);
              of cells where the film shows nobody: share where the build has nobody (absent kept);
              agreement = both together over every covered cell
    barriers  per class: found = film cells of the class with the same class built; false = built cells of the class
              with the film covering and not showing it; and, over all film barrier cells, the share with the right
              class built (type agreement), plus present/absent agreement as for people
"""
import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import raceday  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
from material_classes import Unclassified, raceday_class  # noqa: E402

SECTORS = [(0, 12300, "Grandstand - Ballacraine"), (12300, 27500, "Ballacraine - Ballaugh"),
           (27500, 38500, "Ballaugh - Ramsey"), (38500, 61000, "Ramsey - Grandstand (Mountain)")]
CLASSES = ("blocks", "air", "bales", "boards", "panels", "fence", "tape")


def mat_class(mat):
    """The RaceDay class of a material before the height and run tests (tools/material_classes.py raceday_class)."""
    return raceday_class(mat)[0]


PERSON_MATS = ("crowd", "marshal_wave")      # marshal_wave: the flag wavers' flip-book cards (0.21.0)


def _people(quads):
    """Person feet (x, y) from the vertical quads of one Crowds object, each a list of 4 (x, y, z). A flat card
    (0.85-1.02 m) is a person at its foot's middle; folded cards (two halves 0.40-0.53 m wide) are a person at the
    foot point the halves share. Front and back faces (the same points, another order) count once."""
    seen, out, ends = set(), [], {}
    for q in quads:
        zs = sorted(range(4), key=lambda i: q[i][2])
        lo, hi = [q[i] for i in zs[:2]], [q[i] for i in zs[2:]]
        if abs(lo[0][2] - lo[1][2]) > 0.01 or abs(hi[0][2] - hi[1][2]) > 0.01:
            continue
        h = hi[0][2] - lo[0][2]
        w = np.hypot(lo[1][0] - lo[0][0], lo[1][1] - lo[0][1])
        if not 1.7 <= h <= 2.05:
            continue
        a_, b_ = (tuple(round(c, 2) for c in p[:2]) for p in lo)
        key = (min(a_, b_), max(a_, b_))
        if key in seen:                              # the back face of a quad already counted
            continue
        seen.add(key)
        if 0.85 <= w <= 1.02:
            out.append(((lo[0][0] + lo[1][0]) / 2, (lo[0][1] + lo[1][1]) / 2))
        elif 0.40 <= w <= 0.53:
            for e in key:
                ends[e] = ends.get(e, 0) + 1
    out += [e for e, n in ends.items() if n >= 2]   # the centre foot: shared by both halves of one card
    return out


def read_build(build, unknown=None):
    """People (x, y) and barrier vertices (x, y, z, class) from the scenery meshes. unknown
    (material_classes.Unclassified): counts the RaceDay objects whose material the classifier has no rule for."""
    people, bar = [], []
    files = sorted(Path(build).glob("scenery_s*.obj")) or [f for f in (Path(build) / "scenery.obj",) if f.exists()]
    for f in files:
        mode, quad, quads = None, [], []
        with open(f, "r", errors="ignore") as fh:
            for line in fh:
                if line.startswith("o "):
                    people += _people(quads)
                    m = re.match(r"([A-Za-z]+)_\d+_?(.*)$", line[2:].strip())
                    mode, quad, quads = None, [], []
                    if m and m.group(1) == "Crowds" and re.sub(r"_\d+$", "", m.group(2)) in PERSON_MATS:
                        mode = "people"
                    elif m and m.group(1) == "RaceDay":
                        mode, known = raceday_class(m.group(2))
                        if not known and unknown is not None:
                            unknown.add("RaceDay", m.group(2))
                elif mode and line.startswith("v "):
                    p = line.split()
                    x, y, z = float(p[1]), -float(p[3]), float(p[2])
                    if mode == "people":
                        quad.append((x, y, z))
                        if len(quad) % 4 == 0:
                            quads.append(quad[-4:])
                    else:
                        bar.append((x, y, z, mode))
        people += _people(quads)                     # the file's last object
    return np.array(people).reshape(-1, 2), bar


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--out", default=None)
    ap.add_argument("--from", dest="lo", type=float, default=None)
    ap.add_argument("--to", dest="hi", type=float, default=None)
    a = ap.parse_args()
    build = Path(a.build)
    out = Path(a.out) if a.out else build / "raceday_check"
    cl = np.genfromtxt(build / "centreline.csv", delimiter=",", names=True)
    st, xy, wid, zc = cl["station_m"], np.c_[cl["x_east"], cl["y_north"]], cl["width_m"], cl["z_up"]
    t = np.gradient(xy, axis=0)
    t /= np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)[:, None]
    left = np.c_[-t[:, 1], t[:, 0]]
    tree = cKDTree(xy)
    lo = max(float(st[0]), a.lo if a.lo is not None else -1e9)
    hi = min(float(st[-1]), a.hi if a.hi is not None else 1e9)

    unknown = Unclassified()
    people, bar = read_build(build, unknown)
    if unknown.total:                                # say so at once: a renamed material reads as a missing barrier
        unknown.report()
    built_p = defaultdict(int)                       # (side, cell) -> people
    if len(people):
        _, j = tree.query(people)
        lat = np.einsum("ij,ij->i", people - xy[j], left[j])
        ok = np.abs(lat) - wid[j] / 2 < 25.0
        for c, s in zip((st[j][ok] // 10).astype(int), np.where(lat[ok] > 0, "L", "R")):
            built_p[(s, int(c))] += 1
    built_b = defaultdict(set)                       # (side, cell) -> classes
    if bar:
        b = np.array([(x, y, z) for x, y, z, _ in bar])
        bc = np.array([c for *_, c in bar])
        _, j = tree.query(b[:, :2])
        lat = np.einsum("ij,ij->i", b[:, :2] - xy[j], left[j])
        ok = (np.abs(lat) - wid[j] / 2 < 14.0) & (np.abs(lat) - wid[j] / 2 > -0.5)
        key = [(s, int(c)) for c, s in zip((st[j] // 10).astype(int), np.where(lat > 0, "L", "R"))]
        up = b[:, 2] - zc[j]
        zmin, zmax, low, smin, smax = {}, {}, {}, {}, {}
        along = st[j] + np.einsum("ij,ij->i", b[:, :2] - xy[j], t[j])
        for k in np.flatnonzero(ok):
            kk = (key[k], bc[k])
            zmin[kk] = min(zmin.get(kk, 1e9), up[k])              # heights over the road at that station: the grade cancels
            zmax[kk] = max(zmax.get(kk, -1e9), up[k])
            low[kk] = min(low.get(kk, 1e9), up[k])
            smin[kk], smax[kk] = min(smin.get(kk, 1e9), along[k]), max(smax.get(kk, -1e9), along[k])
        for (cellkey, c), z0 in zmin.items():
            if c == "rw":
                c = "tape" if zmax[(cellkey, c)] - z0 < 0.45 else "blocks"
            elif c == "atlas":
                # red-and-white modules are drawn in atlas looks, as are pole wraps, huts and posts: a run, not a point
                if smax[(cellkey, c)] - smin[(cellkey, c)] < 6.0 or zmax[(cellkey, c)] - z0 > 1.5:
                    continue
                c = "blocks"
            elif c == "pad":
                c = "fence" if zmax[(cellkey, c)] - z0 > 1.45 else "air"
            built_b[cellkey].add(c)
        for v in built_b.values():                    # the posts and frames of a board run are atlas faces too
            if "boards" in v:
                v.discard("blocks")

    film = raceday.RaceDay(ROOT)
    pp = film.people()
    fb = film.barrier_cells()
    marsh = set()
    for r in film.points("marshal"):
        for sd in film.sides(r):
            marsh.update((sd, c) for c in film.cells(r))

    def near(d, key, test):
        sd, c = key
        return any(test(d.get((sd, c + k))) for k in (-1, 0, 1))

    rows = []
    for sd in "LR":
        for c in range(int(lo // 10), int(hi // 10) + 1):
            key = (sd, c)
            e = pp.get(key)
            fp = None if e is None else bool(e["den"] or key in marsh)
            bp = built_p.get(key, 0)
            pv = ""
            if fp is True:
                pv = "found" if near(built_p, key, lambda v: bool(v)) else "missing"
            elif fp is False:
                pv = "extra" if bp and not near(pp, key, lambda v: v is not None and v["den"] > 0) and \
                    not any((sd, c + k) in marsh for k in (-1, 0, 1)) else "kept"
            fbc = fb.get(key)
            bbc = built_b.get(key, set())
            scored = {x for x in (fbc or set()) if x in CLASSES}
            bv = ""
            if fbc is not None:
                if scored:
                    bv = "type" if any(near(built_b, key, lambda v, x=x: bool(v) and x in v) for x in scored) else \
                        "other" if near(built_b, key, lambda v: bool(v)) else "missing"
                elif not fbc:
                    bv = "extra" if bbc and not near(fb, key, lambda v: bool(v)) else "kept"
            rows.append(dict(station_m=c * 10, side=sd, film_people=("" if e is None else ("none", "few", "group", "crowd")[e["den"]]),
                             film_marshal=int(key in marsh), built_people=bp, people=pv,
                             film_barrier=" ".join(sorted(fbc)) if fbc else ("" if fbc is None else "none"),
                             built_barrier=" ".join(sorted(bbc)), barrier=bv))
    with open(f"{out}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    def pct(a_, b_):
        return f"{100.0 * a_ / b_:5.1f} %" if b_ else "    -  "

    summary = []
    print(f"{'sector':34s} {'people: present found':>24s} {'absent kept':>16s} {'agree':>8s} | {'barrier: right type':>22s} {'present found':>16s} {'absent kept':>16s} {'agree':>8s}  people built")
    for a0, b0, name in SECTORS + [(0, 1e9, "LAP")]:
        rs = [r for r in rows if a0 <= r["station_m"] < b0]
        if not rs:
            continue
        n = {k: sum(1 for r in rs if r["people"] == k) for k in ("found", "missing", "kept", "extra")}
        m = {k: sum(1 for r in rs if r["barrier"] == k) for k in ("type", "other", "missing", "kept", "extra")}
        pres, absn = n["found"] + n["missing"], n["kept"] + n["extra"]
        bpres, babs = m["type"] + m["other"] + m["missing"], m["kept"] + m["extra"]
        built = sum(r["built_people"] for r in rs)
        print(f"{name:34s} {n['found']:6d}/{pres:<6d} {pct(n['found'], pres)} {n['kept']:6d}/{absn:<6d}{pct(n['kept'], absn)} {pct(n['found'] + n['kept'], pres + absn)} | "
              f"{m['type']:5d}/{bpres:<5d} {pct(m['type'], bpres)} {pct(m['type'] + m['other'], bpres)} {m['kept']:6d}/{babs:<6d}{pct(m['kept'], babs)} {pct(m['type'] + m['kept'], bpres + babs)}  {built}")
        summary.append(dict(sector=name, people_present_cells=pres, people_found=n["found"], people_absent_cells=absn, people_kept=n["kept"],
                            people_agree_pct=round(100.0 * (n["found"] + n["kept"]) / max(pres + absn, 1), 1),
                            barrier_cells=bpres, barrier_right_type=m["type"], barrier_other_type=m["other"], barrier_missing=m["missing"],
                            no_barrier_cells=babs, no_barrier_kept=m["kept"],
                            barrier_agree_pct=round(100.0 * (m["type"] + m["kept"]) / max(bpres + babs, 1), 1), people_built=built))
    print("\nbarriers by class (lap): film cells / found within one cell; built cells / false (film covers, class not seen within one cell)")
    for c in CLASSES:
        fc = [r for r in rows if c in r["film_barrier"].split()]
        found = sum(1 for r in fc if near(built_b, (r["side"], r["station_m"] // 10), lambda v: bool(v) and c in v))
        bc_ = [r for r in rows if c in r["built_barrier"].split() and r["film_barrier"] != ""]
        false = sum(1 for r in bc_ if not near(fb, (r["side"], r["station_m"] // 10), lambda v: bool(v) and c in v))
        print(f"  {c:7s} film {len(fc):5d}  found {found:5d} {pct(found, len(fc))}   built {len(bc_):5d}  false {false:5d} {pct(false, len(bc_))}")
        summary.append(dict(sector="class " + c, barrier_cells=len(fc), barrier_right_type=found, no_barrier_cells=len(bc_), no_barrier_kept=len(bc_) - false))
    unknown.report()
    summary.append(dict(sector="unclassified materials", barrier_cells=unknown.total))
    with open(f"{out}_summary.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    print(f"\n{out}.csv, {out}_summary.csv")


if __name__ == "__main__":
    main()
