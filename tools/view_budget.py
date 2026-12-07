"""Rough per-view load for triple screens: objects and triangles the game would draw from points round
the lap, looking forward over 180 degrees, each object counted when its centre is within its kind's
draw distance (config/track.yaml performance.draw_m when present, else the defaults below).

    python tools/view_budget.py lap [--step 250]

An estimate for comparing builds, not a measurement: the game also culls by its own view frustum,
VisGroups and LOD, and an object whose centre is out of range can still be partly in view.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DRAW = {"TreesNear": 350, "Shrubs": 450, "Trees": 2200, "Buildings": 2000, "Roofs": 2000}
OTHER_DRAW = 1500.0


def objects(build):
    """name -> (kind, centre xyz (east, up, -north), radius, triangles) from every OBJ in the build."""
    out = []
    for f in sorted(build.glob("*.obj")):
        name, V, tris = None, [], 0

        def flush():
            if name and V:
                A = np.array(V)
                c = (A.min(0) + A.max(0)) / 2
                out.append((name.split("_")[0], c, float(np.linalg.norm(A.max(0) - c)), tris))
        for line in f.open():
            if line.startswith("o "):
                flush()
                name, V, tris = line.split()[1], [], 0
            elif line.startswith("v "):
                p = line.split()
                V.append((float(p[1]), float(p[2]), float(p[3])))
            elif line.startswith("f "):
                tris += len(line.split()) - 3
        flush()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("section", nargs="?", default="lap")
    ap.add_argument("--step", type=float, default=250.0)
    a = ap.parse_args()
    build = ROOT / "build" / a.section
    cfg = yaml.safe_load((ROOT / "config/track.yaml").read_text()) if (ROOT / "config/track.yaml").exists() else {}
    draw = {**DEFAULT_DRAW, **((cfg.get("performance") or {}).get("draw_m") or {})}
    objs = objects(build)
    kind = np.array([o[0] for o in objs])
    C = np.array([o[1] for o in objs])
    R = np.array([o[2] for o in objs])
    T = np.array([o[3] for o in objs])
    D = np.array([float(draw.get(k, OTHER_DRAW)) for k in kind]) + R
    cl = list(csv.DictReader((build / "centreline.csv").open()))
    st = np.array([float(r["station_m"]) for r in cl])
    P = np.array([[float(r["x_east"]), float(r["z_up"]), -float(r["y_north"])] for r in cl])
    rows = []
    for s in np.arange(0, st[-1], a.step):
        i = int(np.argmin(np.abs(st - s)))
        j = min(i + 10, len(st) - 1)
        fwd = P[j] - P[i]
        fwd[1] = 0
        fwd /= np.linalg.norm(fwd) + 1e-9
        d = C - P[i]
        dist = np.linalg.norm(d, axis=1)
        ahead = (d @ fwd) > -R                       # forward half (180 degrees), with the object's size
        vis = (dist < D) & ahead
        rows.append((s, int(vis.sum()), int(T[vis].sum())))
    rows = np.array(rows)
    k = np.argmax(rows[:, 1])
    m = np.argmax(rows[:, 2])
    print(f"{len(objs)} objects, {int(T.sum()):,} triangles in the build")
    print(f"per 180-degree view: objects median {int(np.median(rows[:, 1]))}, max {int(rows[k, 1])} at {rows[k, 0]:.0f} m; "
          f"triangles median {int(np.median(rows[:, 2])):,}, max {int(rows[m, 2]):,} at {rows[m, 0]:.0f} m")
    vis_k = (np.linalg.norm(C - P[int(np.argmin(np.abs(st - rows[k, 0])))], axis=1) < D)
    by = {}
    for kk, v in zip(kind, vis_k):
        if v:
            by[kk] = by.get(kk, 0) + 1
    print("busiest view by kind:", dict(sorted(by.items(), key=lambda x: -x[1])[:12]))


if __name__ == "__main__":
    sys.exit(main())
