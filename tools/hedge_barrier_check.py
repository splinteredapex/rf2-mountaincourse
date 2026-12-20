"""Foliage standing inside a race barrier's footprint: the footprint test of T-105 slice 4, made a tool (T-049).

    python tools/hedge_barrier_check.py <build dir> [--csv out.csv] [--near 59800:59990] [--quiet]

For every RaceDay air fence, bale, water block and printed board (objects RaceDay_* whose material matches BARRIER)
the plan footprint is its up- or down-facing triangles (|normal z| >= 0.6). A foliage vertex (objects Shrubs_* and
Hedges_*, the faces' corners only) counts when it stands inside such a triangle in plan (barycentric >= 0.02) and
below that triangle's height less 0.05 m, and no more than 1.5 m below it: a hedge drawn through an air fence, as the
coordinator's render of lap 0.40.15 at 59,854 L showed it. Growth leaning over a barrier's top is allowed.

The hits are grouped in 15 m plan cells per barrier object and foliage kind (object kind + material, e.g.
Hedges_hedge, Shrubs_hedge_edge): one row per cluster, with its station, side and offset from the build's
centreline.csv. Reads scenery*.obj of the build (a lap build: scenery_sNN.obj; a section build: the same), never the
LOD1 files. Exit code 1 when anything is found. Written from work/race_dressing_4/intrude.py (slice 4's scratch test),
which counted the same way.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

BARRIER = re.compile(r"^RaceDay_.*(air_fence|af_|bale|water|print|ad_)")
FOLIAGE = re.compile(r"^(Shrubs|Hedges)_")


def foliage_kind(obj):
    """Hedges_012_hedge -> Hedges_hedge (kind and material, the chunk dropped)."""
    p = obj.split("_")
    return p[0] + "_" + "_".join(p[2:])


def read(path):
    """(vertices (n, 3) east, north, up; barrier faces [(object, [vertex index])]; {foliage vertex index: kind})."""
    V, bar, fol, cur, kind = [], [], {}, None, None
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            c = line[:2]
            if c == "v ":
                p = line.split()
                V.append((float(p[1]), -float(p[3]), float(p[2])))
            elif c == "o ":
                cur = line[2:].strip()
                kind = "b" if BARRIER.match(cur) else ("f" if FOLIAGE.match(cur) else None)
            elif c == "f " and kind:
                ix = [int(t.split("/")[0]) - 1 for t in line.split()[1:]]
                if kind == "b":
                    bar.append((cur, ix))
                else:
                    k_ = foliage_kind(cur)
                    for q in ix:
                        fol[q] = k_
    return np.asarray(V, float).reshape(-1, 3), bar, fol


def footprint(V, bar):
    """Plan triangles of the barriers ([(a, b, c, object)], each a, b, c (3,)) and a 1 m cell index of them."""
    tris = []
    for o, ix in bar:
        P = V[ix]
        for k in range(1, len(ix) - 1):
            a, b, c = P[0], P[k], P[k + 1]
            n = np.cross(b - a, c - a)
            ln = np.linalg.norm(n)
            if ln < 1e-9 or abs(n[2]) / ln < 0.6:
                continue
            tris.append((a, b, c, o))
    H = defaultdict(list)
    for t, (a, b, c, _) in enumerate(tris):
        lo = np.floor(np.minimum(np.minimum(a, b), c)[:2])
        hi = np.floor(np.maximum(np.maximum(a, b), c)[:2])
        for gx in range(int(lo[0]), int(hi[0]) + 1):
            for gy in range(int(lo[1]), int(hi[1]) + 1):
                H[(gx, gy)].append(t)
    return tris, H


def hits(V, tris, H, fol):
    """[(x, y, z, barrier object, foliage kind)] for every foliage vertex inside a footprint, below its top."""
    out = []
    for i, k_ in fol.items():
        x, y, z = V[i]
        for t in H.get((int(np.floor(x)), int(np.floor(y))), ()):
            a, b, c, o = tris[t]
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-12:
                continue
            l1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
            l2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
            l3 = 1 - l1 - l2
            if min(l1, l2, l3) >= 0.02 and z < l1 * a[2] + l2 * b[2] + l3 * c[2] - 0.05 and \
                    z > min(a[2], b[2], c[2]) - 1.5:
                out.append((x, y, z, o, k_))
                break
    return out


class Stations:
    """Station, side and offset of plan points from the build's centreline.csv (None when there is none)."""

    def __init__(self, build):
        p = Path(build) / "centreline.csv"
        self.ok = p.exists()
        if not self.ok:
            return
        R = list(csv.DictReader(open(p, encoding="utf-8")))
        self.P = np.array([[float(r["x_east"]), float(r["y_north"])] for r in R])
        self.S = np.array([float(r["station_m"]) for r in R])
        self.H = np.radians([float(r["heading_deg"]) for r in R])

    def at(self, x, y):
        if not self.ok:
            return None, "", 0.0
        k = int(np.hypot(self.P[:, 0] - x, self.P[:, 1] - y).argmin())
        off = (x - self.P[k, 0]) * -np.sin(self.H[k]) + (y - self.P[k, 1]) * np.cos(self.H[k])
        return float(self.S[k]), "L" if off > 0 else "R", abs(float(off))


def check(build, near=None):
    """Clusters [{file, barrier, foliage, x, y, vertices, station, side, offset_m}] and totals for a build."""
    build = Path(build)
    st = Stations(build)
    rows, tot = [], {"barrier_faces": 0, "foliage_vertices": 0, "inside": 0}
    for fn in sorted(build.glob("scenery*.obj")):
        if "coll" in fn.name:
            continue
        V, bar, fol = read(fn)
        tris, H = footprint(V, bar)
        hs = hits(V, tris, H, fol)
        tot["barrier_faces"] += len(tris)
        tot["foliage_vertices"] += len(fol)
        cl = defaultdict(list)
        for x, y, z, o, k_ in hs:
            cl[(round(x / 15), round(y / 15), o, k_)].append((x, y))
        for (_, _, o, k_), v in cl.items():
            v = np.asarray(v)
            x, y = float(v[:, 0].mean()), float(v[:, 1].mean())
            s, sd, off = st.at(x, y)
            if near and s is not None and not (near[0] <= s <= near[1]):
                continue
            rows.append({"file": fn.name, "barrier": o, "foliage": k_, "x": round(x, 1), "y": round(y, 1),
                         "vertices": len(v), "station": None if s is None else round(s), "side": sd,
                         "offset_m": round(off, 1)})
            tot["inside"] += len(v)
    rows.sort(key=lambda r: (r["station"] if r["station"] is not None else 0, r["file"]))
    by = defaultdict(int)
    for r in rows:
        by[r["foliage"]] += r["vertices"]
    tot["clusters"] = len(rows)
    tot["by_foliage"] = dict(sorted(by.items()))
    return rows, tot


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("build")
    ap.add_argument("--csv")
    ap.add_argument("--near", help="only clusters between these stations, a:b")
    ap.add_argument("--quiet", action="store_true", help="totals only")
    a = ap.parse_args()
    near = tuple(float(s) for s in a.near.split(":")) if a.near else None
    rows, tot = check(a.build, near)
    if not a.quiet:
        for r in rows:
            print(f"{r['station']}\t{r['side']} {r['offset_m']}m\t{r['vertices']}\t{r['foliage']}\t{r['barrier']}\t{r['file']}")
    print(f"# {a.build}: {tot['barrier_faces']} barrier faces, {tot['foliage_vertices']} foliage vertices, "
          f"{tot['inside']} inside in {tot['clusters']} clusters {tot['by_foliage']}")
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["station"])
            w.writeheader()
            w.writerows(rows)
    return 1 if rows else 0


if __name__ == "__main__":
    sys.exit(main())
