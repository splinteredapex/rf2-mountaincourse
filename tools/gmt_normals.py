"""Do a GMT's vertices carry normals, and are they the OBJ's?

    python tools/gmt_normals.py <file.gmt | folder> ...            count vertices with a unit / a zero normal
    python tools/gmt_normals.py --against <file.obj> <object name> <file.gmt>
                                                                   angle between each GMT vertex normal and the OBJ's
                                                                   vn (and the face normal) for that object

The Studio-397 Blender add-on writes each vertex as position (3 floats) then normal (3 floats). This finds every
place in the file where a position of the mesh (inside its own bounds, more than 1 m from the origin on some axis)
is followed by a unit vector (a normal) or by exactly (0, 0, 0) (no normal), and counts both. A mesh exported
without loop normals computed has only zeros (found 12 Dec: every mesh whose shader has no bump map, so all atlas
and cut-out meshes, in every build up to v16r)."""
import os
import sys

import numpy as np


def count(path):
    d = open(path, "rb").read()
    a = np.frombuffer(d[:len(d) // 4 * 4], "<f4").astype(np.float64)
    a = np.where(np.isfinite(a) & (np.abs(a) < 1e7), a, 9e9)
    if len(a) < 12:
        return 0, 0
    w = np.lib.stride_tricks.sliding_window_view(a, 6)
    p, n = w[:, :3], w[:, 3:]
    big = np.abs(p).max(axis=1)
    pos = (big > 1.0) & (big < 1e6) & (np.abs(p - np.round(p)).max(axis=1) > 1e-4)       # not small integers
    ln = np.sqrt((np.clip(n, -2, 2) ** 2).sum(axis=1))
    unit = pos & (np.abs(ln - 1) < 2e-4) & (np.abs(n).max(axis=1) <= 1.0001)
    zero = pos & (np.abs(n).max(axis=1) == 0)
    # a real vertex stream repeats at a fixed stride: keep hits whose neighbour one stride on is a hit too
    def strided(mask):
        idx = np.flatnonzero(mask)
        if len(idx) < 2:
            return 0
        gaps = np.diff(idx)
        vals, cnt = np.unique(gaps, return_counts=True)
        return int(cnt.max()) + 1 if cnt.max() >= 2 else 0
    return strided(unit), strided(zero)


def against(gmt, obj, name=None, show=6):
    d = open(gmt, "rb").read()
    a = np.frombuffer(d[:len(d) // 4 * 4], "<f4").astype(np.float64)
    V, VN, F, on = [], [], [], name is None
    v0 = n0 = 0; nv = nn = 0
    for l in open(obj):
        if l.startswith("o "):
            if on and name is not None and V: break
            on = name is None or l.split()[1] == name
            if on: v0, n0 = nv, nn
        elif l.startswith("v "):
            nv += 1
            if on: V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("vn "):
            nn += 1
            if on: VN.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("f ") and on:
            F.append([[int(q) if q else 0 for q in (c.split("/") + ["", ""])[:3]] for c in l.split()[1:]])
    V = np.array(V) * [1, 1, -1]; VN = np.array(VN) * [1, 1, -1] if VN else None
    # corner list: position, expected normal
    exp = []
    for f in F:
        p = np.array([V[c[0] - 1 - v0] for c in f])
        fn = np.cross(p[1] - p[0], p[2] - p[0]); fn = fn / (np.linalg.norm(fn) or 1) * -1   # z flip reverses winding
        for c in f:
            exp.append((V[c[0] - 1 - v0], VN[c[2] - 1 - n0] if VN is not None and c[2] else None, fn))
    # all candidate vertex records: any index i where a[i:i+3] is a vertex position and a[i+3:i+6] is unit length
    from scipy.spatial import cKDTree
    P = np.lib.stride_tricks.sliding_window_view(np.nan_to_num(a, nan=1e9, posinf=1e9, neginf=1e9), 6)
    unit = np.abs(np.linalg.norm(P[:, 3:], axis=1) - 1) < 1e-3
    cand = P[unit & np.isfinite(P).all(axis=1) & (np.abs(P[:, :3]).max(axis=1) < 1e7)]
    tree = cKDTree(cand[:, :3])
    ang_vn, ang_fn, miss = [], [], 0
    for pos, vn, fn in exp:
        idx = tree.query_ball_point(pos, 2e-3)
        if not idx:
            miss += 1; continue
        ns = cand[idx, 3:]
        if vn is not None:
            ang_vn.append(np.degrees(np.arccos(np.clip(ns @ (vn / np.linalg.norm(vn)), -1, 1))).min())
        ang_fn.append(np.degrees(np.arccos(np.clip(ns @ fn, -1, 1))).min())
    print(f"{gmt.split('/')[-1]}: {len(d)} bytes, {len(exp)} corners, {miss} not found, {int(unit.sum())} candidate records")
    if ang_vn:
        print("  GMT normal vs OBJ vn: max %.2f deg, mean %.3f deg" % (max(ang_vn), np.mean(ang_vn)))
    print("  GMT normal vs face normal: max %.2f deg, mean %.3f deg" % (max(ang_fn), np.mean(ang_fn)))
    return ang_vn, ang_fn

if __name__ == "__main__":
    if sys.argv[1:2] == ["--against"]:
        against(sys.argv[4], sys.argv[2], sys.argv[3])
        sys.exit(0)

    files = []
    for p in sys.argv[1:]:
        files += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith(".gmt")] if os.path.isdir(p) else [p]
    tot = [0, 0, 0]
    by = {}
    for f in files:
        u, z = count(f)
        kind = os.path.basename(f).split("_")[0]
        k = by.setdefault(kind, [0, 0, 0])
        state = 0 if u and u >= z else 1 if z else 2
        k[state] += 1
        tot[state] += 1
        if len(files) <= 12:
            print(f"{os.path.basename(f)}: vertices with a unit normal {u}, with a zero normal {z}")
    if len(files) > 12:
        print("kind: files with normals / with zero normals / undecided")
        for kind, k in sorted(by.items()):
            print(f"  {kind}: {k[0]} / {k[1]} / {k[2]}")
    print(f"total: {tot[0]} with normals, {tot[1]} with zero normals, {tot[2]} undecided, of {len(files)}")
