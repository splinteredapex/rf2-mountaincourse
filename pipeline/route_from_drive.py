"""Trace a point-to-point road from a logged drive: the drive picks the roads, the map gives the line.

    python pipeline/route_from_drive.py --config private/commute/course.yaml

Phone GPS is only good to about 5 to 10 m sideways, so it is never used as the road line itself.
Instead every map road is costed by how far it strays from the logged trace, and the cheapest path
from where the drive starts to where it ends is the route. Junctions and the road's real geometry
come from the map; the drive only decides which roads.

Input : the run named in route.from_drive (data/drives/<run>/track.csv, written by import_drive.py)
        data/raw/iom_segments.parquet (Overture Maps, OSM-derived, ODbL)
Output: <workdir>/data/course_centreline.csv  (station_m, lon, lat, easting, northing, name, ref, class)
        and a report of how closely the drive follows the traced line.
"""
from __future__ import annotations
import csv, heapq, math, sys
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from pyproj import Transformer
from scipy.spatial import cKDTree
from shapely import wkb

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project import load_config  # noqa: E402

TO_GRID = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
DRIVABLE = {"motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential",
            "living_street", "service", "unknown"}


def densify(x, y, step=5.0):
    d = np.r_[0.0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    s = np.arange(0.0, d[-1], step)
    return np.interp(s, d, x), np.interp(s, d, y)


def cut_mini_roundabouts(path, src, xy, span_m):
    """Small roundabouts are mapped as rings, but cars drive nearly straight across them.
    Where the path loops round and comes back out within `span_m` of where it went in,
    take the straight line instead. Larger roundabouts (real islands) are left alone."""
    pts = [src] + [u for u, _ in path]
    i = 0
    keep = []
    while i < len(path):
        a = pts[i]
        best, run = None, 0.0
        for j in range(i, min(i + 40, len(path))):
            run += path[j][1][2]
            if run > 4 * span_m:
                break
            b = pts[j + 1]
            straight = math.dist(xy[a], xy[b])
            if straight < span_m and run > 1.6 * max(straight, 1.0) and run > 12:
                best = (j, straight)
        if best:
            j, straight = best
            e = path[j][1]
            keep.append((pts[j + 1], (e[0], straight, straight, e[3], e[4], e[5])))
            print(f"  straight across a mini roundabout ({straight:.0f} m)")
            i = j + 1
        else:
            keep.append(path[i]); i += 1
    return keep


def main(argv=None):
    cfg, root, work = load_config(argv)
    rc = cfg["route"]["from_drive"]
    fx = pd.read_csv(work / "data/drives" / rc["run"] / "track.csv").sort_values("t_ns")
    fx = fx[fx["speed_mps"].fillna(0) >= 2.0]
    tx, ty = TO_GRID.transform(fx["lon"].to_numpy(), fx["lat"].to_numpy())
    tx, ty = densify(np.asarray(tx), np.asarray(ty))
    trace = cKDTree(np.c_[tx, ty])
    sigma, reach = rc.get("sigma_m", 12.0), rc.get("max_distance_m", 60.0)
    x0, x1, y0, y1 = tx.min() - 500, tx.max() + 500, ty.min() - 500, ty.max() + 500

    nodes: dict[tuple[int, int], int] = {}
    xy: list[tuple[float, float]] = []
    lonlat: list[tuple[float, float]] = []
    adj: list[list] = []

    def node(lon, lat):
        key = (round(lon * 1e7), round(lat * 1e7))
        i = nodes.get(key)
        if i is None:
            i = nodes[key] = len(xy)
            xy.append(TO_GRID.transform(lon, lat)); lonlat.append((lon, lat)); adj.append([])
        return i

    for r in pq.read_table(root / cfg["data"]["roads"]).to_pylist():
        if r["subtype"] != "road" or r["class"] not in DRIVABLE:
            continue
        g = wkb.loads(r["geometry"])
        if g.geom_type != "LineString":
            continue
        ex, ey = TO_GRID.transform(*np.array(g.coords).T)
        if ex.max() < x0 or ex.min() > x1 or ey.max() < y0 or ey.min() > y1:
            continue
        name = (r["names"] or {}).get("primary") or ""
        ref = ",".join(sorted({x.get("ref") for x in (r["routes"] or []) if x.get("ref")}))
        ids = [node(lon, lat) for lon, lat in g.coords]
        for a, b in zip(ids, ids[1:]):
            if a == b:
                continue
            (ax, ay), (bx, by) = xy[a], xy[b]
            d = math.hypot(bx - ax, by - ay)
            k = max(2, int(d / 5) + 1)
            far = trace.query(np.c_[np.linspace(ax, bx, k), np.linspace(ay, by, k)])[0].max()
            if far > reach:
                continue
            cost = d * (1.0 + (far / sigma) ** 2)
            adj[a].append((b, cost, d, name, ref, r["class"]))
            adj[b].append((a, cost, d, name, ref, r["class"]))

    xyarr = np.array(xy)
    usable = np.array([bool(a) for a in adj])
    tree = cKDTree(xyarr[usable])
    idx = np.where(usable)[0]
    src = int(idx[tree.query([tx[0], ty[0]])[1]])
    dst = int(idx[tree.query([tx[-1], ty[-1]])[1]])

    dist, prev, q = {src: 0.0}, {}, [(0.0, src)]
    while q:
        d, u = heapq.heappop(q)
        if u == dst:
            break
        if d > dist.get(u, 1e18):
            continue
        for e in adj[u]:
            nd = d + e[1]
            if nd < dist.get(e[0], 1e18):
                dist[e[0]] = nd; prev[e[0]] = (u, e); heapq.heappush(q, (nd, e[0]))
    if dst not in prev:
        sys.exit("No connected road path follows this drive. Try a larger route.from_drive.max_distance_m.")
    path, u = [], dst
    while u != src:
        p, e = prev[u]; path.append((u, e)); u = p
    path.reverse()

    path = cut_mini_roundabouts(path, src, xy, rc.get("mini_roundabout_m", 25.0))
    rows, s = [(0.0, src, path[0][1][3], path[0][1][4], path[0][1][5])], 0.0
    for u, e in path:
        s += e[2]; rows.append((s, u, e[3], e[4], e[5]))
    out = work / "data/course_centreline.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["station_m", "lon", "lat", "easting", "northing", "name", "ref", "class"])
        for st, i, name, ref, cls in rows:
            wr.writerow([f"{st:.2f}", f"{lonlat[i][0]:.7f}", f"{lonlat[i][1]:.7f}",
                         f"{xy[i][0]:.2f}", f"{xy[i][1]:.2f}", name, ref, cls])

    # How well does the drive sit on the traced line? (GPS error plus any wrong turn)
    lx, ly = densify(np.array([xy[r[1]][0] for r in rows]), np.array([xy[r[1]][1] for r in rows]), 1.0)
    off = cKDTree(np.c_[lx, ly]).query(np.c_[tx, ty])[0]
    back = trace.query(np.c_[lx, ly])[0]
    drive_len = float(np.sum(np.hypot(np.diff(tx), np.diff(ty))))
    print(f"traced {s / 1000:.2f} km of map road for a {drive_len / 1000:.2f} km drive")
    print(f"drive to line: median {np.median(off):.1f} m, 95 % within {np.percentile(off, 95):.1f} m, worst {off.max():.1f} m")
    print(f"line to drive: worst {back.max():.1f} m (large means the line leaves the driven road)")
    seq = []
    for r in rows:
        label = r[3] or r[2] or r[4]
        if not seq or seq[-1][0] != label:
            seq.append([label, r[0], r[0]])
        seq[-1][2] = r[0]
    print("roads used:")
    for label, a, b in seq:
        if b - a > 150:
            print(f"  {a / 1000:6.2f} to {b / 1000:6.2f} km  {label}")
    print(f"wrote {out.relative_to(root)} ({len(rows)} points)")


if __name__ == "__main__":
    main()
