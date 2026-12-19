"""Speed-limit sign heights and pairs, measured on a build's meshes (T-075, Chris's drive of 0.39.1, 18 Dec 2026:
"40mph signs are different heights at union mills", "unlevel 50 mph signs at start of cronk y voddy", "some isolated
speed limit signs").

    python tools/sign_level_check.py <build folder> [--out <csv>] [--kinds speed_terminal,speed]

For every speed-limit sign in <build>/signs.csv it finds the sign's plates in the built meshes (the Signs_*_road_signs
objects of scenery_s*.obj: vertical quads at least 0.3 m square near the sign's station and side) and measures:
- foot_z: the lowest plate's lower edge, absolute (m, the build's height datum);
- foot_over_ground_m: that above the foot of its post (the post starts 0.3 m under the ground, pipeline/signs.py _post);
- foot_over_centre_m: that above the road's centre line at the station (centreline.csv z_up).
Signs of the same limit text on opposite sides within --pair-m (default 15 m) are a pair; for a pair it gives the
difference of foot_z (level across the road) and of foot_over_ground_m (one height). A sign with no partner is listed
as single; a single whose signs.csv row has single_seen (T-095: data/sign_audit_t095.csv, the film frames that show it
alone) is listed as "single (film)" and is not a fault; any other single is. Read-only; prints a table and writes it to --out (default <build>/sign_levels.csv).
OBJ axes: x = east, y = up, z = -north (pipeline/objexport)."""
from __future__ import annotations

import argparse
import csv
import glob
from pathlib import Path

import numpy as np


def sign_plates(build: Path):
    """[(centre east, north, foot z, top z, width, post-foot z)] of every vertical plate in the road_signs objects."""
    plates = []
    paths = sorted(glob.glob(str(build / "scenery_s*.obj"))) or [str(build / "scenery.obj")]    # lap / section build
    for path in paths:
        vi = 0
        V = {}
        cur = False
        faces = []
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                c = line[:2]
                if c == "v ":
                    vi += 1
                    if cur:
                        p = line.split()
                        V[vi] = (float(p[1]), float(p[2]), float(p[3]))
                elif c == "o ":
                    cur = line.strip().endswith("_road_signs") and line.startswith("o Signs_")
                    if cur:
                        faces.append([])
                elif c == "f " and cur:
                    faces[-1].append([int(t.split("/")[0]) for t in line.split()[1:]])
        for obj in faces:
            idx = sorted({k for fc in obj for k in fc})
            if not idx:
                continue
            P = np.array([V[k] for k in idx if k in V])
            for fc in obj:
                if len(fc) != 4 or any(k not in V for k in fc):
                    continue
                q = np.array([V[k] for k in fc])
                ys = q[:, 1]
                if ys.max() - ys.min() < 0.3:
                    continue
                lo = q[ys < ys.min() + 0.01]
                if len(lo) != 2:
                    continue
                w = float(np.hypot(lo[0, 0] - lo[1, 0], lo[0, 2] - lo[1, 2]))
                if w < 0.3:                      # posts are 0.05-0.1 m faces
                    continue
                cx, cz = float(q[:, 0].mean()), float(q[:, 2].mean())
                near = P[np.hypot(P[:, 0] - cx, P[:, 2] - cz) < max(0.25, w / 2 + 0.05)]
                post_foot = float(near[:, 1].min()) if len(near) else float("nan")
                plates.append((cx, -cz, float(ys.min()), float(ys.max()), w, post_foot))
    return np.array(plates) if plates else np.zeros((0, 6))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--out")
    ap.add_argument("--kinds", default="speed_terminal,speed")
    ap.add_argument("--pair-m", type=float, default=15.0)
    a = ap.parse_args()
    build = Path(a.build)
    kinds = tuple(a.kinds.split(","))
    cl = list(csv.DictReader((build / "centreline.csv").open()))
    st = np.array([float(r["station_m"]) for r in cl])
    E = np.array([float(r["x_east"]) for r in cl])
    N = np.array([float(r["y_north"]) for r in cl])
    Z = np.array([float(r["z_up"]) for r in cl])
    W = np.array([float(r["width_m"]) for r in cl])
    hd = np.radians(np.array([float(r["heading_deg"]) for r in cl]))
    plates = sign_plates(build)
    rows = []
    for r in csv.DictReader((build / "signs.csv").open()):
        if not r["sign"].split(":")[0] in kinds:
            continue
        s = float(r["station_m"])
        i = int(np.argmin(np.abs(st - s)))
        side = 1 if r["side"] == "L" else -1
        # left of the course = heading rotated +90 deg (heading: degrees from east, anticlockwise)
        t = np.array([np.cos(hd[i]), np.sin(hd[i])])
        lv = np.array([-t[1], t[0]])
        guess = np.array([E[i], N[i]]) + lv * side * (W[i] / 2 + 1.0)
        best, bd = None, 1e9
        for k, p in enumerate(plates):
            d = np.array([p[0], p[1]]) - np.array([E[i], N[i]])
            along, off = float(d @ t), float(d @ lv) * side
            if abs(along) < 10 and 0 < off < W[i] / 2 + 8:
                dist = float(np.hypot(*(np.array([p[0], p[1]]) - guess)))
                # the lowest plate of the sign: prefer the nearest, then the lowest
                if dist < bd - 0.3 or (abs(dist - bd) <= 0.3 and best is not None and p[2] < plates[best][2]):
                    best, bd = k, dist
        if best is None:
            rows.append(dict(station_m=r["station_m"], side=r["side"], sign=r["sign"], text=r["text"][:20], found="no",
                             single_seen=(r.get("single_seen") or "").strip()))
            continue
        p = plates[best]
        rows.append(dict(station_m=r["station_m"], side=r["side"], sign=r["sign"], text=r["text"][:20], found="yes",
                         foot_z=round(float(p[2]), 3), foot_over_ground_m=round(float(p[2] - (p[5] + 0.3)), 3),
                         foot_over_centre_m=round(float(p[2] - Z[i]), 3), plate_w_m=round(float(p[4]), 2),
                         single_seen=(r.get("single_seen") or "").strip()))
    # pairs: same limit text, opposite sides, within pair_m
    lim = lambda x: x["text"].split("|")[0].split(" ")[0]          # noqa: E731
    used = set()
    for a_, x in enumerate(rows):
        if a_ in used or x["found"] != "yes":
            continue
        cand = [(abs(float(y["station_m"]) - float(x["station_m"])), b) for b, y in enumerate(rows)
                if b != a_ and b not in used and y["found"] == "yes" and y["side"] != x["side"] and lim(y) == lim(x)
                and abs(float(y["station_m"]) - float(x["station_m"])) <= a.pair_m]
        if cand:
            b = min(cand)[1]
            used |= {a_, b}
            y = rows[b]
            for u, v in ((x, y), (y, x)):
                u["pair_with"] = v["station_m"] + v["side"]
                u["level_diff_m"] = round(abs(u["foot_z"] - v["foot_z"]), 3)
                u["height_diff_m"] = round(abs(u["foot_over_ground_m"] - v["foot_over_ground_m"]), 3)
    for x in rows:
        x.setdefault("pair_with", "single (film)" if x.get("single_seen") else "single")
    out = Path(a.out) if a.out else build / "sign_levels.csv"
    keys = ["station_m", "side", "sign", "text", "found", "foot_z", "foot_over_ground_m", "foot_over_centre_m",
            "plate_w_m", "pair_with", "level_diff_m", "height_diff_m", "single_seen"]
    with out.open("w", newline="") as f:
        wr = csv.DictWriter(f, keys)
        wr.writeheader()
        wr.writerows(rows)
    pairs = [x for x in rows if x.get("level_diff_m") is not None]
    n_film = sum(x["pair_with"] == "single (film)" for x in rows)
    print(f"{len(rows)} speed signs; {len(pairs) // 2} pairs; {sum(x['pair_with'] == 'single' for x in rows)} single"
          f" (faults); {n_film} single (film)")
    if pairs:
        print(f"pairs: level difference max {max(x['level_diff_m'] for x in pairs):.2f} m, "
              f"over 0.05 m: {sum(x['level_diff_m'] > 0.05 for x in pairs) // 2}; height difference max "
              f"{max(x['height_diff_m'] for x in pairs):.2f} m")
    for x in rows:
        print(f"{x['station_m']:>6} {x['side']} {x['sign'][:14]:14} {x['text'][:10]:10} "
              + (f"foot {x['foot_over_ground_m']:.2f} m over ground, z {x['foot_z']:.2f}, {x['pair_with']}"
                 + (f" level diff {x['level_diff_m']:.2f}" if x.get("level_diff_m") is not None else "")
                 if x["found"] == "yes" else "plate not found"))
    print(f"-> {out}")


if __name__ == "__main__":
    main()
