"""Where can the rider see the sea? Sight lines from the road against the ground and what stands on it.

    python tools/sea_sightlines.py <build dir> [--from 0 --to 800 --step 50] [--horizon other/scenery_horizon.obj]
                                   [--obj scenery_s01.obj,scenery_s12.obj,scenery_s13.obj] [--eye 0.9] [--csv out.csv]

The v16r test (Chris, v16q: "why can I see the sea coming down Bray Hill?"), made a tool for 0.19.3. From the eye
(--eye m over the centre line) at each station, sight lines every --az-step degrees to --side degrees either side
of the road's heading, out to --reach m (the game's far clip, 13 km). A line "sees the sea" when a point of the sea
sheet (-0.5 m above sea level, curvature and refraction allowed for) stands above everything nearer on that line.

Rows, one per case (stations x lines):
  island        the true island: elevation model everywhere (land above 0.3 m), nothing standing on it
  drawn ground  the ground the build draws: the near terrain (to far_terrain.max_distance_m from the road and inside
                the lap's box + margin_m) and the island mesh (pipeline/horizon.py near_cover; with fill_terrain_gap
                false the 600-1,200 m hole at the lap's extremes); elsewhere the sea sheet
  + scenery     drawn ground and every solid thing in the build's OBJs near Douglas (buildings, roofs, walls, hedges,
                single trees, far woods, far hedges and copses, far buildings), rasterised to 5 m cells at their
                own height. Tree cards count as solid. Not the game's renderer: no LODs, no transparency.
Lines that see the sea print with their station, bearing (true, degrees from north) and distance to the sea.
"""
import argparse
import csv
import math
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

SOLID = ("Buildings", "BldBack", "Roofs", "HouseTrim", "Trees", "TreesFar", "TreesNear", "Walls", "Hedges", "Shrubs",
         "Bridges", "FarHedges", "FarWoods", "FarBuildings")


def raster_objs(paths, box, cell):
    """Max height (local z) per cell of every triangle of the SOLID objects, sampled every <= cell/2 m across it."""
    x0, y0, x1, y1 = box
    nx, ny = int((x1 - x0) / cell), int((y1 - y0) / cell)
    H = np.full((nx, ny), -1e9, np.float32)
    for path in paths:
        V, faces, keep = [], [], False
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                c = line[:2]
                if c == "v ":
                    V.append(line)
                elif c == "o ":
                    keep = line[2:].split("_")[0].strip() in SOLID
                elif c == "f " and keep:
                    faces.append([int(t.split("/")[0]) for t in line.split()[1:]])
        idx = sorted({i for fc in faces for i in fc})
        P = {}
        for i in idx:
            a = V[i - 1].split()
            P[i] = (float(a[1]), -float(a[3]), float(a[2]))
        tris = []
        for fc in faces:
            for k in range(1, len(fc) - 1):
                tris.append((P[fc[0]], P[fc[k]], P[fc[k + 1]]))
        if not tris:
            continue
        T = np.array(tris)                                           # (n, 3 corners, xyz)
        inb = (T[:, :, 0].max(1) > x0) & (T[:, :, 0].min(1) < x1) & (T[:, :, 1].max(1) > y0) & (T[:, :, 1].min(1) < y1)
        T = T[inb]
        span = np.max([np.hypot(*(T[:, a, :2] - T[:, b, :2]).T) for a, b in ((0, 1), (1, 2), (2, 0))], axis=0)
        kk = np.clip(np.ceil(span / (cell / 2)).astype(int), 1, 200)
        for k in np.unique(kk):
            S = T[kk == k]
            u, v = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij")
            m = (u + v) <= k
            u, v = u[m] / k, v[m] / k
            pts = S[:, None, 0] * (1 - u - v)[None, :, None] + S[:, None, 1] * u[None, :, None] + S[:, None, 2] * v[None, :, None]
            px = ((pts[..., 0] - x0) / cell).astype(int).ravel()
            py = ((pts[..., 1] - y0) / cell).astype(int).ravel()
            pz = pts[..., 2].ravel().astype(np.float32)
            ok = (px >= 0) & (px < nx) & (py >= 0) & (py < ny)
            np.maximum.at(H, (px[ok], py[ok]), pz[ok])
        print(f"  {Path(path).name}: {len(T):,} solid triangles in the box", flush=True)
    return H


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--from", dest="s0", type=float, default=0.0)
    ap.add_argument("--to", dest="s1", type=float, default=800.0)
    ap.add_argument("--step", type=float, default=50.0)
    ap.add_argument("--side", type=float, default=110.0, help="degrees either side of the heading")
    ap.add_argument("--az-step", type=float, default=2.1)
    ap.add_argument("--eye", type=float, default=0.9)
    ap.add_argument("--reach", type=float, default=13000.0)
    ap.add_argument("--obj", default="scenery_s01.obj,scenery_s12.obj,scenery_s13.obj")
    ap.add_argument("--horizon", default=None, help="scenery_horizon.obj to use instead of the build's")
    ap.add_argument("--no-fill", action="store_true", help="drawn ground as 0.19.2 (fill_terrain_gap false)")
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()
    build = Path(a.build)

    from project import read
    import build_track as bt
    import horizon as hz
    from scipy.spatial import cKDTree
    cfg, root, _ = read(None)
    info = yaml.safe_load((build / "build_info.yaml").read_text())
    import scenery as sc
    e0, n0 = sc.TO_GRID.transform(info["origin_lon"], info["origin_lat"])
    z0 = float(info["origin_height_asl_m"])
    rows = list(csv.DictReader(open(build / "centreline.csv")))
    CL = np.array([(float(r["station_m"]), float(r["x_east"]), float(r["y_north"]), float(r["z_up"])) for r in rows])
    cl_all = CL[:, 1:3] + [e0, n0]
    tree = cKDTree(cl_all[::4])
    dem = bt.Dem(root / cfg["data"]["dem"], cfg["elevation"]["dem_smooth_px"], cfg["elevation"].get("ground_opening_px", 0))
    hc = {**hz.DEFAULTS, **(cfg.get("horizon") or {})}
    if a.no_fill:
        hc["fill_terrain_gap"] = False

    st = np.arange(a.s0, a.s1 + 0.1, a.step)
    eyes = []
    for s in st:
        i = int(np.argmin(np.abs(CL[:, 0] - s)))
        j = int(np.argmin(np.abs(CL[:, 0] - (s + 20))))
        hd = math.atan2(CL[j, 1] - CL[i, 1], CL[j, 2] - CL[i, 2])      # bearing, radians from north
        eyes.append((s, CL[i, 1], CL[i, 2], CL[i, 3] + a.eye, hd))
    ex = np.array([e[1] for e in eyes])
    ey = np.array([e[2] for e in eyes])

    # ground, 10 m cells, over everything the lines reach
    g = 10.0
    gx0, gy0 = ex.min() - a.reach - 50, ey.min() - a.reach - 50
    gx1, gy1 = ex.max() + a.reach + 50, ey.max() + a.reach + 50
    gxs, gys = np.arange(gx0, gx1, g), np.arange(gy0, gy1, g)
    GX, GY = np.meshgrid(gxs + e0, gys + n0, indexing="ij")
    print(f"ground {GX.shape[0]} x {GX.shape[1]} cells", flush=True)
    Z = dem.at(GX.ravel(), GY.ravel()).reshape(GX.shape) - z0
    D = tree.query(np.c_[GX.ravel(), GY.ravel()])[0].reshape(GX.shape)
    land = Z + z0 > 0.3
    # what the build draws: the near terrain where cover > 0, the island mesh over land where cover < 2 cells of 150 m
    near = hz.near_cover(cfg, {**hc, "fill_terrain_gap": True}, cl_all, GX, GY, D) > 0
    island_mesh = land & (hz.near_cover(cfg, hc, cl_all, GX, GY, D) < 2 * float(hc["cell_m"]))
    drawn = near | island_mesh
    sea_z = -0.5 - z0

    # what stands on it, 5 m cells within 6 km of the stations
    ob_cell = 5.0
    box = (ex.min() - 6000, ey.min() - 6000, ex.max() + 6000, ey.max() + 6000)
    paths = [build / p for p in a.obj.split(",") if p]
    paths.append(Path(a.horizon) if a.horizon else build / "scenery_horizon.obj")
    print("scenery:", flush=True)
    OB = raster_objs(paths, box, ob_cell)

    R = 6371000.0 / 0.87                                               # curvature less refraction
    dd = np.arange(5.0, a.reach, 5.0)
    drop = dd * dd / (2 * R)
    offs = np.arange(-a.side, a.side + 1e-6, a.az_step)
    cases = {"island": None, "drawn ground": None, "+ scenery": None}
    counts = {k: 0 for k in cases}
    seen = []
    for s, x, y, z, hd in eyes:
        az = hd + np.radians(offs)
        PX = x + np.sin(az)[:, None] * dd[None, :]
        PY = y + np.cos(az)[:, None] * dd[None, :]
        gi = np.clip(((PX - gx0) / g).astype(int), 0, len(gxs) - 1)
        gj = np.clip(((PY - gy0) / g).astype(int), 0, len(gys) - 1)
        zg, ld, dr = Z[gi, gj], land[gi, gj], drawn[gi, gj]
        oi = ((PX - box[0]) / ob_cell).astype(int)
        oj = ((PY - box[1]) / ob_cell).astype(int)
        inb = (oi >= 0) & (oi < OB.shape[0]) & (oj >= 0) & (oj < OB.shape[1])
        zo = np.where(inb, OB[np.clip(oi, 0, OB.shape[0] - 1), np.clip(oj, 0, OB.shape[1] - 1)], -1e9)
        for case in cases:
            if case == "island":
                sea = ~ld
                top = np.where(sea, sea_z, zg)
            else:
                sea = ~dr | (~ld & ~near[gi, gj])
                top = np.where(sea, sea_z, zg)
                if case == "+ scenery":
                    top = np.maximum(top, zo)
            ang = (top - z - drop) / dd
            prev = np.maximum.accumulate(np.c_[np.full(len(az), -1e9), ang[:, :-1]], axis=1)
            vis = sea & (ang >= prev)
            hit = vis.any(axis=1)
            counts[case] += int(hit.sum())
            if case == "+ scenery":
                for k in np.where(hit)[0]:
                    first = int(np.argmax(vis[k]))
                    seen.append((s, round(float(np.degrees(az[k])) % 360, 1), round(float(offs[k]), 1), int(dd[first])))
    n = len(eyes) * len(offs)
    print(f"\nstations {a.s0:.0f}-{a.s1:.0f} every {a.step:.0f} m, {len(offs)} lines each ({a.side:.0f} degrees either side), "
          f"eye {a.eye} m, reach {a.reach / 1000:.0f} km, fill_terrain_gap {not a.no_fill}")
    for k, v in counts.items():
        print(f"  sea in view, {k:13s}: {v:5d} of {n}")
    for r in seen[:60]:
        print(f"    station {r[0]:6.0f}  bearing {r[1]:5.1f} ({r[2]:+.0f} from heading)  sea at {r[3]} m")
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["station_m", "bearing_deg", "off_heading_deg", "sea_at_m"])
            w.writerows(seen)


if __name__ == "__main__":
    main()
