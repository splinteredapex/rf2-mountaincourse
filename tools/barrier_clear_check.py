"""Plants drawn through or in front of race boards and barriers: vegetation measured against each barrier's road face.

    python tools/barrier_clear_check.py <build dir> [--rise 0.3] [--ahead 0.05] [--csv out.csv]

T-042 (Chris, 17 Dec drive: "grass through barriers on left after Sarah's Cottage", 15,841 m L). A board or barrier
stands at its set-back; the permanent edge behind it (bank, hedge, verge planting, tufts, shrubs, trunks) must stay
behind its face. This reads what was built: for each race-day board and barrier object (RaceDay_*, materials ad_*,
board_*, barrier_*, air_fence*, *_banner_print) the road face is the nearest vertex to the road in each 1 m station
bin, with the barrier's foot and top. A vegetation vertex counts when it stands in such a bin on the same side, more
than --ahead metres road-side of that face, beyond the road's half width, and between --rise metres above the foot and
the barrier's top: so it shows against the board's face (low grass at the foot is allowed, as in life). Offending bins
within 3 m of each other on one side make one place. One row per place, with the layers involved.

Exit code 1 when anything is found.
"""
import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

BARRIER = re.compile(r"^(ad(_\d+)?|ad_banner_print|af_banner_print|board_\w+|barrier_\w+|air_fence\w*)$")
VEG_KINDS = ("NearTufts", "Tufts", "Shrubs", "Hedges", "Walls", "Trees", "TreesNear", "MoorCover", "MoorMid",
             "MoorTall", "MoorFringe")
VEG_WALLS = re.compile(r"bank|grass|hedge|verge|veg|ivy|fern")       # Walls_* materials that are plants or turf
CHUNK = re.compile(r"_(\d{3})")


def read_obj(path, want):
    """{object name: (vertices (n, 3) east, north, up)} for objects want(name); only the vertices its faces use."""
    V, used, cur = [], {}, None
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            c = line[:2]
            if c == "v ":
                p = line.split()
                V.append((float(p[1]), -float(p[3]), float(p[2])))
            elif c == "o ":
                name = line.split()[1]
                cur = used.setdefault(name, set()) if want(name) else None
            elif c == "f " and cur is not None:
                cur.update(int(t.split("/")[0]) - 1 for t in line.split()[1:])
    V = np.asarray(V, float).reshape(-1, 3)
    return {n: V[sorted(ix)] for n, ix in used.items() if ix}


def objects(build):
    """{object name: row} from the build's objects.csv (a lap build), else from scenery.obj (a short section build)."""
    if (build / "objects.csv").exists():
        return {r["name"]: r for r in csv.DictReader(open(build / "objects.csv", encoding="utf-8"))}
    out, cur = {}, None
    with open(build / "scenery.obj", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("o "):
                cur = line.split()[1]
                out[cur] = {"name": cur, "file": "scenery.obj", "material": "", "kind": ""}
            elif line.startswith("usemtl ") and cur:
                out[cur]["material"] = line.split()[1]
    return out


class Line:
    """Station and signed offset (left of travel positive) of points, from the build's centreline.csv."""

    def __init__(self, build):
        rows = list(csv.DictReader(open(build / "centreline.csv", encoding="utf-8")))
        self.st = np.array([float(r["station_m"]) for r in rows])
        self.p = np.array([[float(r["x_east"]), float(r["y_north"])] for r in rows])
        self.half = np.array([float(r.get("width_m") or 7.0) / 2 for r in rows])
        d = np.gradient(self.p, axis=0)
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        self.left = np.c_[-d[:, 1], d[:, 0]]
        self.tree = cKDTree(self.p)

    def where(self, xy):
        _, i = self.tree.query(xy)
        off = np.einsum("ij,ij->i", xy - self.p[i], self.left[i])
        return i, off


def check(build, rise=0.3, ahead=0.05):
    build = Path(build)
    line = Line(build)
    kind = objects(build)
    files = sorted({r["file"] for r in kind.values() if r["file"].startswith("scenery")})
    barriers = {n for n, r in kind.items() if n.startswith("RaceDay_") and BARRIER.match(r["material"])}
    chunks = {m.group(1) for n in barriers for m in [CHUNK.search(n)] if m}
    near = {f"{int(c) + k:03d}" for c in chunks for k in (-1, 0, 1)}

    def is_veg(n):
        k = n.split("_")[0]
        if k not in VEG_KINDS or n.endswith("_LOD1") or kind.get(n, {}).get("kind") == "lod1":
            return False
        if k == "Walls" and not VEG_WALLS.search(kind.get(n, {}).get("material", "")):
            return False
        m = CHUNK.search(n)
        return bool(m and m.group(1) in near)

    # each barrier's face per (side, 1 m bin): nearest offset to the road, foot and top
    face = {}
    veg = {}
    for f in files:
        got = read_obj(build / f, lambda n: n in barriers or is_veg(n))
        for n, V in got.items():
            if n in barriers:
                i, off = line.where(V[:, :2])
                for side in (1, -1):
                    m = np.sign(off) == side
                    for b in np.unique(i[m]):
                        mm = m & (i == b)
                        a = np.abs(off[mm])
                        cur = face.get((side, int(b)))
                        lo, z0, z1 = float(a.min()), float(V[mm, 2].min()), float(V[mm, 2].max())
                        if cur is None or lo < cur[0]:
                            face[(side, int(b))] = (lo, min(z0, cur[1]) if cur else z0, max(z1, cur[2]) if cur else z1)
            else:
                veg[n] = V
    bins = defaultdict(set)
    for n, V in veg.items():
        i, off = line.where(V[:, :2])
        for k in np.flatnonzero(np.abs(off) > line.half[i]):
            key = (int(np.sign(off[k])), int(i[k]))
            fc = face.get(key)
            if fc is None:
                continue
            lo, z0, z1 = fc
            if abs(off[k]) < lo - ahead and z0 + rise < V[k, 2] < z1:
                bins[key].add(n.split("_")[0] + ":" + kind.get(n, {}).get("material", ""))
    places = []
    for side in (1, -1):
        ks = sorted(b for s, b in bins if s == side)
        run = []
        for b in ks + [None]:
            if run and (b is None or line.st[b] - line.st[run[-1]] > 3.0):
                lay = sorted(set().union(*(bins[(side, x)] for x in run)))
                places.append(dict(station_m=round(float(line.st[run[0]])), to_m=round(float(line.st[run[-1]])),
                                   side="L" if side > 0 else "R", bins=len(run), layers=" ".join(lay)))
                run = []
            if b is not None:
                run.append(b)
    sides = {(s, b) for s, b in face}
    return sorted(places, key=lambda r: r["station_m"]), len(sides)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--rise", type=float, default=0.3, help="ignore plants lower than this above the barrier's foot")
    ap.add_argument("--ahead", type=float, default=0.05, help="metres road-side of the face that count")
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()
    places, nbins = check(a.build, a.rise, a.ahead)
    for r in places:
        print(f"{r['station_m']:>6}-{r['to_m']:<6} {r['side']} {r['bins']:>3} m  {r['layers']}")
    print(f"barrier faces: {nbins} m of board and barrier; plants through or in front: {len(places)} places, "
          f"{sum(r['bins'] for r in places)} m")
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["station_m", "to_m", "side", "bins", "layers"])
            w.writeheader()
            w.writerows(places)
    sys.exit(1 if places else 0)


if __name__ == "__main__":
    main()
