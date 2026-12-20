"""What the cut-out foliage costs from the rider's eye: objects, triangles and alpha-tested screen area per view.

    python tools/alpha_cost.py build/<section> <station> [<station> ...] [--kinds NearTufts,Tufts,...] [--csv out.csv]
        [--sections s02,s03,s04] [--bands 25,50,100,200,400] [--draw-m TreesNear=200]

--sections reads only those lap OBJs (sNN = 5 km: s01 0-5 km; take the station's own and the next, as the kinds reach
2.2 km; much faster and lighter than the whole lap). --bands splits each kind's alpha by the face's distance from the eye
and by material. --draw-m tries other draw distances. (0.36, docs/performance.md "Fill-rate switches (0.36)".)

For each station: the eye 1.15 m over the road centre, looking along the road; the rig's three 1920 x 1080 screens
(5760 x 1080; the test PC's ViewParams geometry: sides turned 48 degrees, 27.8 x 46.8 degrees a screen, as
tools/render_offline.py --triple). An object is drawn as the game would draw it from the .scn rules: within its kind's
performance.draw_m + its radius of its centre and not behind the car; two-level kinds (performance.lod.kinds) at LOD0
within switch_m + radius, LOD1 beyond. Per kind: objects, triangles, and the alpha area: the screen pixels the
front faces of its cut-out materials (veg_*, hedge_edge) cover, summed over faces (so 2.0 = every pixel shaded twice by
that kind's cards). Alpha-tested cards are shaded over their whole quad before the test discards the clear texels, so
the quad area is the fill cost; the covered (opaque) share is lower. Faces closer than 0.3 m are skipped.

An estimate: no occlusion (a card behind a wall still counts: the GPU shades it unless early depth rejects it, which
alpha-tested draws defeat only for the cards' own pixels), no frustum test beyond the face's centre.
"""
import argparse
import csv
import math
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
ALPHA_MATS = ("veg_", "hedge_edge")
W_PX, H_PX = 1920, 1080


def lod_kinds_of(lodc):
    """performance.lod.kinds as the build uses them: with life3d's Crowds level added while the 3D people are on
    (config/crowds.yaml life3d.switch_m; pipeline/life3d.lod_kinds, read by build_track, rf2_files and render_offline).
    Without it the 3D bodies were counted to the Crowds draw distance (review-v0.32.0: 161,194 Crowds triangles at
    station 0 against about 29,000 under the build's rule)."""
    if not (lodc.get("enabled") and lodc.get("object_lodding", True)):
        return {}
    import sys
    sys.path.insert(0, str(ROOT / "pipeline"))
    import life3d
    return life3d.lod_kinds(lodc.get("kinds"))


def screens(w=0.597, h=0.341, eye=0.690, angle=48.0, bezel=0.007):
    """[(yaw rad, tan half-hfov, tan half-vfov, shift)] as render_offline.triple_screens (centre screen 46.8 deg wide)."""
    a = math.radians(angle)
    ex, ey = w / 2 + bezel, eye
    ux, uy = math.cos(a), -math.sin(a)
    nx, ny = math.sin(a), math.cos(a)
    dist = ex * nx + ey * ny
    shift = (ex * ux + ey * uy + w / 2) / w
    return [(a, w / 2 / dist, h / 2 / dist, -shift), (0.0, w / 2 / eye, h / 2 / eye, 0.0), (-a, w / 2 / dist, h / 2 / dist, shift)]


def read_objs(paths, kinds=None):
    """name -> (V (n, 3) world east, north, up; faces [(material, [vertex indices])]). kinds: keep only objects whose
    name starts with one of these kinds (the rest of each file's faces are skipped; its vertices are still read, as the
    face indices count through the whole file)."""
    out = {}
    for path in paths:
        V = []
        cur = None
        mat = ""
        names = []
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                c = line[:2]
                if c == "v ":
                    p = line.split()
                    V.append((float(p[1]), -float(p[3]), float(p[2])))     # OBJ x, y up, z = -north
                elif c == "f ":
                    if cur is not None:
                        cur[1].append((mat, [int(t.split("/")[0]) - 1 for t in line.split()[1:]]))
                elif c == "o ":
                    nm = line.split()[1]
                    if kinds is None or nm.split("_")[0] in kinds:
                        cur = (nm, [])
                        out[nm] = cur
                        names.append(nm)
                    else:
                        cur = None
                elif line.startswith("usemtl"):
                    mat = line.split()[1]
        Va = np.asarray(V, float)
        for k in names:
            out[k] = (Va, out[k][1])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("build")
    ap.add_argument("stations", type=float, nargs="+")
    ap.add_argument("--kinds", default="NearTufts,Tufts,Shrubs,TreesNear,Trees,MoorFringe,MoorCover,MoorMid,MoorTall,Hedges")
    ap.add_argument("--eye", type=float, default=1.15)
    ap.add_argument("--csv", default=None)
    ap.add_argument("--sections", default=None,
                    help="only these OBJ sections, e.g. s02,s03,s04 (each sNN is 20 chunks of 250 m: s01 0-5 km, s03 10-15 "
                         "km); default every scenery*.obj and lod1*.obj. Faster; pick the sections within the kinds' reach")
    ap.add_argument("--bands", default=None,
                    help="also print each kind's alpha by distance band of the face from the eye, metres, e.g. "
                         "25,50,100,200,400 (and by material); --csv then gets one row per kind, band and material")
    ap.add_argument("--draw-m", default=None,
                    help="draw distances to try instead of config/track.yaml performance.draw_m, e.g. TreesNear=200 "
                         "(a .scn-only knob: rf2_files.py, no scenery rebuild)")
    a = ap.parse_args()
    build = Path(a.build)
    perf = (yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8")) or {}).get("performance") or {}
    draw_m = dict(perf.get("draw_m") or {})
    for kv in (a.draw_m or "").split(","):
        if "=" in kv:
            k_, v_ = kv.split("=")
            draw_m[k_.strip()] = float(v_)
    default_m = float(perf.get("default_m", 1500))
    lodc = perf.get("lod") or {}
    lod_kinds = lod_kinds_of(lodc)
    kinds = [k for k in a.kinds.split(",") if k]
    files = sorted(build.glob("scenery*.obj")) + sorted(build.glob("lod1*.obj"))
    if a.sections:
        want = {x.strip() for x in a.sections.split(",") if x.strip()}
        files = [f for f in files if f.stem.split("_")[-1] in want]
    objs = read_objs(files, set(kinds))
    edges = [float(x) for x in a.bands.split(",")] if a.bands else None
    # per object: kind, centre, radius, faces
    info = {}
    for name, (V, faces) in objs.items():
        kd = name.split("_")[0]
        if kd not in kinds or not faces:
            continue
        idx = np.unique(np.concatenate([np.asarray(f_, int) for _, f_ in faces]))
        P = V[idx]
        c = (P.min(0) + P.max(0)) / 2
        r = float(np.linalg.norm(P - c, axis=1).max())
        info[name] = (kd, c, r, V, faces)
    cl = list(csv.DictReader(open(build / "centreline.csv")))
    st = np.array([float(r["station_m"]) for r in cl])
    C = np.array([[float(r["x_east"]), float(r["y_north"]), float(r["z_up"])] for r in cl])
    scr = screens()
    rows = []
    for s in a.stations:
        i = int(np.argmin(np.abs(st - s)))
        j = int(np.argmin(np.abs(st - (s + 25))))
        eye = C[i] + np.array([0, 0, a.eye])
        fw = C[j] - C[i]
        fw[2] = 0
        fw /= np.linalg.norm(fw)
        res = {k: [0, 0, 0.0, 0.0] for k in kinds}       # objects, triangles, alpha quad px, of which LOD1 tris
        band = {}                                         # (kind, band upper edge, material) -> alpha px
        for name, (kd, c, r, V, faces) in info.items():
            lod1 = name.endswith("_LOD1")
            base = name[:-5] if lod1 else name
            d = float(np.linalg.norm(c[:2] - eye[:2]))
            if (c[:2] - eye[:2]) @ fw[:2] < -r:
                continue
            out_ = float(draw_m.get(kd, default_m)) + r
            if kd in lod_kinds:
                b0 = info.get(base)
                cc, rr = (b0[1], b0[2]) if b0 else (c, r)
                dd = float(np.linalg.norm(cc[:2] - eye[:2]))
                sw = float((lod_kinds[kd] or {}).get("switch_m", 250)) + rr
                out_ = float(draw_m.get(kd, default_m)) + rr
                has1 = (base + "_LOD1") in info
                if lod1 and not (sw < dd <= out_):
                    continue
                if not lod1 and not (dd <= (sw if has1 else out_)):
                    continue
            elif d > out_:
                continue
            ntri = 0
            px = 0.0
            for mat, f_ in faces:
                pts = V[np.asarray(f_, int)]
                ntri += len(f_) - 2
                if not mat.startswith(ALPHA_MATS):
                    continue
                for t in range(1, len(f_) - 1):
                    tri = pts[[0, t, t + 1]]
                    nrm = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                    ctr = tri.mean(0)
                    v = ctr - eye
                    if nrm @ v >= 0 or np.linalg.norm(v) < 0.3:     # back face (culled) or at the eye
                        continue
                    q = _pixels(tri - eye, fw, scr)
                    px += q
                    if edges is not None and q > 0:
                        dist = float(np.linalg.norm(v[:2]))
                        b_ = next((e_ for e_ in edges if dist <= e_), float("inf"))
                        key = (kd, b_, mat)
                        band[key] = band.get(key, 0.0) + q
            res[kd][0] += 1
            res[kd][1] += ntri
            res[kd][2] += px
            if lod1:
                res[kd][3] += ntri
        for k in kinds:
            o, t_, px, t1 = res[k]
            rows.append({"station_m": int(s), "kind": k, "objects": o, "triangles": t_, "lod1_triangles": t1,
                         "alpha_px": int(px), "alpha_overdraw": round(px / (3 * W_PX * H_PX), 3)})
        if edges is not None:
            scr_px = 3 * W_PX * H_PX
            for k in kinds:
                ks = [(b_, m_, v_) for (k_, b_, m_), v_ in band.items() if k_ == k]
                if not ks:
                    continue
                by_b = {}
                for b_, m_, v_ in ks:
                    by_b[b_] = by_b.get(b_, 0.0) + v_
                print(f"  {k} by band: " + ", ".join(f"<={b_:g} {v_ / scr_px:.2f}" for b_, v_ in sorted(by_b.items())))
                by_m = {}
                for b_, m_, v_ in ks:
                    by_m[m_] = by_m.get(m_, 0.0) + v_
                print(f"  {k} by material: " + ", ".join(f"{m_} {v_ / scr_px:.2f}" for m_, v_ in sorted(by_m.items(), key=lambda t: -t[1])))
            for (k_, b_, m_), v_ in sorted(band.items(), key=lambda t: (t[0][0], t[0][1], t[0][2])):
                rows.append({"station_m": int(s), "kind": k_, "objects": "", "triangles": "", "lod1_triangles": "",
                             "alpha_px": int(v_), "alpha_overdraw": round(v_ / scr_px, 3), "band_m": b_, "material": m_})
        tot = {"objects": sum(res[k][0] for k in kinds), "triangles": sum(res[k][1] for k in kinds),
               "alpha_px": int(sum(res[k][2] for k in kinds))}
        print(f"{int(s)}: " + "; ".join(f"{k} {res[k][0]} obj {res[k][1]:,} tris {res[k][2] / (3 * W_PX * H_PX):.3f} alpha"
                                       for k in kinds if res[k][0]) + f"  | all {tot['objects']} obj {tot['triangles']:,} tris "
              f"{tot['alpha_px'] / (3 * W_PX * H_PX):.3f} alpha")
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            fields = list(rows[0]) + [k for k in ("band_m", "material") if k not in rows[0]]
            wr = csv.DictWriter(f, fieldnames=fields, restval="")
            wr.writeheader()
            wr.writerows(rows)


def _pixels(tri, fw, scr):
    """Screen pixels a world triangle (relative to the eye) covers on the three screens (pinhole; corners behind the
    screen plane clamp to it; each screen clipped to its rectangle by clamping the projected corners)."""
    total = 0.0
    up = np.array([0.0, 0.0, 1.0])
    for yaw, th, tv, shift in scr:
        cy, sy = math.cos(yaw), math.sin(yaw)
        f = np.array([fw[0] * cy - fw[1] * sy, fw[0] * sy + fw[1] * cy, 0.0])   # turned left by yaw
        rt = np.cross(f, up)
        z = tri @ f
        if (z > 0.3).sum() == 0:
            continue
        z = np.maximum(z, 0.3)
        x = (tri @ rt) / z / th            # -1..1 across the screen (before the lens shift)
        y = (tri @ up) / z / tv
        x = x - 2 * shift
        if np.all(x < -1) or np.all(x > 1) or np.all(y < -1) or np.all(y > 1):
            continue
        x = np.clip(x, -1, 1) * W_PX / 2
        y = np.clip(y, -1, 1) * H_PX / 2
        total += abs((x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])) / 2
    return total


if __name__ == "__main__":
    main()
