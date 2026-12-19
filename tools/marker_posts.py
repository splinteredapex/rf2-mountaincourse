"""Roadside marker posts on a built lap or section: count per side per km, spacing and set-back (T-084, 19 Dec 2026).

    python tools/marker_posts.py <build dir> [--from 40000 --to 56500] [--csv out.csv]

Chris, drive of 0.39.1 (18 Dec): "I feel like the right hand edge of the mountain road has more regularly space white
posts with black and red tops; review their placement". This reads the built scenery (scenery_s*.obj on a lap,
scenery.obj on a section; OBJ rows are `v x z -y`) and finds the marker posts by their shape, whichever generator drew
them (dressing.marker_posts, white with a black band and a red band; the roadside log's intermittent markers,
street_furniture.marker_post): a free-standing cluster of Furniture faces at most 0.16 m across and 0.95-1.35 m high.
Each is placed by the build's centreline.csv: station, side and set-back from the road's edge.

Prints, per km and side, the posts and the median spacing between neighbours, then per side the total, the median and
the spread (10th-90th percentile) of the spacing and of the set-back. Stations are the build's centreline.csv
station_m (lap stations on a lap build, map stations on a section build).
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fence_runs import Line, files_near  # noqa: E402
from lone_piers import clusters, kind_mat, objects, shape_of  # noqa: E402


def find_posts(build, a=-1e9, b=1e9, line=None):
    """[(station, side "L"/"R", set-back m, height m)] of the marker posts near stations a-b."""
    line = line or Line(build)
    out = []
    for path in files_near(build, line, a, b):
        for _name, v, _uv, faces in objects(path, lambda n: kind_mat(n)[0] == "Furniture"):
            faces = [f_ for f_ in faces if len(f_[0]) >= 3 and max(f_[0]) < len(v)]
            if not faces:
                continue
            s_all, _, sb_all = line.place(v[:, :2])
            if not ((s_all >= a - 50) & (s_all <= b + 50) & (sb_all < 30)).any():
                continue
            lab = clusters(v, faces)
            for k in np.unique(lab):
                fi = np.flatnonzero(lab == k)
                p = v[np.unique(np.concatenate([faces[i][0] for i in fi]))]
                L, W, _ = shape_of(p)
                H = float(np.ptp(p[:, 2]))
                if not (L <= 0.16 and W >= 0.07 and 0.95 <= H <= 1.35):
                    continue
                s, side, sb = line.place(p[:, :2].mean(axis=0, keepdims=True))
                if a <= s[0] <= b and sb[0] < 15:
                    out.append((float(s[0]), "LR"[int(side[0])], float(sb[0]), H))
    return sorted(out)


def stats(posts, a, b):
    """{side: {"n", "per_km": {km: n}, "spacing_med", "spacing_p10", "spacing_p90", "setback_med"}}."""
    res = {}
    for side in "LR":
        s = np.array([p[0] for p in posts if p[1] == side])
        sb = np.array([p[2] for p in posts if p[1] == side])
        d = np.diff(s) if len(s) > 1 else np.zeros(0)
        d = d[d < 200]                                        # spacing within a run of posts, not between runs
        km = {}
        for x in s:
            km[int(x // 1000)] = km.get(int(x // 1000), 0) + 1
        res[side] = {"n": int(len(s)), "per_km": km,
                     "spacing_med": round(float(np.median(d)), 1) if len(d) else None,
                     "spacing_p10": round(float(np.percentile(d, 10)), 1) if len(d) else None,
                     "spacing_p90": round(float(np.percentile(d, 90)), 1) if len(d) else None,
                     "setback_med": round(float(np.median(sb)), 2) if len(sb) else None}
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("build")
    ap.add_argument("--from", dest="a", type=float, default=-1e9)
    ap.add_argument("--to", dest="b", type=float, default=1e9)
    ap.add_argument("--csv", help="write every post here")
    a = ap.parse_args()
    posts = find_posts(a.build, a.a, a.b)
    res = stats(posts, a.a, a.b)
    kms = sorted(set(k for r in res.values() for k in r["per_km"]))
    print("km      L    R")
    for k in kms:
        print(f"{k:>3}  {res['L']['per_km'].get(k, 0):>4} {res['R']['per_km'].get(k, 0):>4}")
    for side, r in res.items():
        print(f"{side}: {r['n']} posts, spacing median {r['spacing_med']} m (10-90 %: {r['spacing_p10']}-"
              f"{r['spacing_p90']}), set-back median {r['setback_med']} m")
    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["station_m", "side", "setback_m", "height_m"])
            for p in posts:
                w.writerow([f"{p[0]:.1f}", p[1], f"{p[2]:.2f}", f"{p[3]:.2f}"])


if __name__ == "__main__":
    main()
