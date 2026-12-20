"""T-128: what height the build drew for the roadside edge, per 10 m cell and side, read from the scenery meshes.

Reads build/<name>/scenery_s*.obj (OBJ axes: east, up, -north) and the build's centreline.csv, and for every vertex of
an edge object (Hedges, Walls, the hedge cards in Shrubs) within `--band` m beyond the road's edge records, per
(side, 10 m cell of lap station, object group), the highest point above the road at that station and the nearest
offset. Writes <out>.csv: side, cell_m, group, top_m (above the road centre), foot_m (lowest), edge_off_m (offset
beyond the road edge of the nearest vertex). Read-only on the build.

    python tools/edge_height_audit.py out/backup/build_lap_v0.40.20 work/edge_heights/drawn_v0.40.20.csv
    python tools/edge_height_audit.py build/eh_a work/edge_heights/drawn_eh_a.csv --map-stations
"""
import argparse
import csv
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

KEEP = re.compile(r"^(Hedges|Walls|Shrubs)_\d+_(.*)$")


def _group(name):
    m = KEEP.match(name)
    if not m:
        return None
    g, mat = m.group(1), m.group(2)
    if g == "Shrubs" and not mat.startswith("hedge"):
        return None
    if g == "Walls" and mat in ("grass_verge",):
        return None
    return f"{g}:{mat}"


def _centre(build, map_st):
    rows = list(csv.DictReader((Path(build) / "centreline.csv").open(encoding="utf-8")))
    st = np.array([float(r["map_station_m" if map_st else "station_m"]) for r in rows])
    lap = np.array([float(r["station_m"]) for r in rows])
    xy = np.array([[float(r["x_east"]), float(r["y_north"])] for r in rows])
    z = np.array([float(r["z_up"]) for r in rows])
    half = np.array([float(r["width_m"]) for r in rows]) / 2
    return lap, st, xy, z, half


def _one(args):
    obj, build, band, map_st = args
    lap, _st, xy, z, half = _centre(build, map_st)
    tan = np.gradient(xy, axis=0)
    tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-9)
    tree = cKDTree(xy)
    out = {}
    cur, buf = None, []

    def flush():
        if cur is None or not buf:
            return
        v = np.array([[float(t) for t in ln.split()[1:4]] for ln in buf])
        p = np.c_[v[:, 0], -v[:, 2]]
        _, i = tree.query(p)
        dv = p - xy[i]
        off = tan[i, 0] * dv[:, 1] - tan[i, 1] * dv[:, 0]       # + left
        beyond = np.abs(off) - half[i]
        ok = (beyond >= -0.5) & (beyond <= band)
        if not ok.any():
            return
        hgt = v[:, 1] - z[i]
        cell = (lap[i] // 10).astype(int) * 10
        side = np.where(off > 0, "L", "R")
        for s_, c_, h_, b_ in zip(side[ok], cell[ok], hgt[ok], beyond[ok]):
            k = (s_, int(c_), cur)
            o = out.get(k)
            if o is None:
                out[k] = [h_, h_, b_]
            else:
                o[0] = max(o[0], h_)
                o[1] = min(o[1], h_)
                o[2] = min(o[2], b_)

    with open(obj, encoding="utf-8", errors="replace") as f:
        for ln in f:
            if ln.startswith("o "):
                flush()
                cur, buf = _group(ln[2:].strip()), []
            elif cur is not None and ln.startswith("v "):
                buf.append(ln)
        flush()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("out")
    ap.add_argument("--band", type=float, default=7.0)
    ap.add_argument("--map-stations", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args(argv)
    objs = sorted(Path(a.build).glob("scenery_s*.obj")) or sorted(Path(a.build).glob("scenery*.obj"))
    res = {}
    with ProcessPoolExecutor(a.jobs) as ex:
        for o in ex.map(_one, [(str(p), a.build, a.band, a.map_stations) for p in objs]):
            for k, v in o.items():
                r = res.get(k)
                res[k] = v if r is None else [max(r[0], v[0]), min(r[1], v[1]), min(r[2], v[2])]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["side", "cell_m", "group", "top_m", "foot_m", "edge_off_m"])
        for (s, c, g), (t, b, e) in sorted(res.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2])):
            w.writerow([s, c, g, round(t, 2), round(b, 2), round(e, 2)])
    print(f"{len(res)} cells -> {a.out}")


if __name__ == "__main__":
    sys.exit(main())
