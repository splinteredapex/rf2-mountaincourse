"""Hedges round 4, second part (T-091, 19 Dec 2026): the road face and top of a hedge as bushes with their own form.

Chris, driving 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". After rounds 3 and 4
(first part) offline renders still read as big faceted lumps with straight ridges and dark triangles at the foot
(docs/hedges.md "Round 4, second part"). The causes, SEEN in section renders beside the 2022 car film and the 2023
onboard at 9,590, 18,500, 33,300 and 59,580 m:

  - the road face is four rows of points 2 m apart (foot, bulge at 0.45 of the height, shoulder at 0.78, top edge) and
    a crown, each row level along the hedge, so every 2 m x 0.5-0.8 m quad is one flat plane: the rows read as straight
    level creases and the shoulder-to-top quads (tilted up) as pale flat bevels on every mass;
  - the in-and-out of rounds 2-3 (masses 0.35 m out, hollows up to 0.5 m in) is done with those same 2 m points, so a
    mass is a faceted wedge, not a rounded bush, and the smoothed normals (normals.py) follow the wedge;
  - on a hedge over its bank the foot hangs further at masses than at hollows (hedges_r3.soft_foot), and the bank's
    face shows between them as grey-green triangles;
  - one brightness from foot to top (no shade at the foot), and leaves drawn a little large on the face.

What this does (normals, colours, UVs and the foot's height only; no new faces, no alpha, the plan unchanged), on the
road face and road-side crown of a film-styled hedge, `form: rows` (the default, the cheap route):

  - the shading normals: one per point and row, shared by the quads that meet there, the surface's own normal (geo)
    blended with the face's outward direction (face) and up (up, more toward the top), so the face is lit smoothly and
    from above, as leaf masses are, and its 2 m facets and level creases do not show in the light;
  - vertex colour: the foot darker (foot_dark) and the low bulge a little (low_dark), over the rows' existing shading;
  - on a hanging foot every point hangs as low as its lowest neighbour (foot_fill: no bank triangles), in the same plan;
  - the face's UVs scaled by uv_scale (smaller leaves, as the films show at arm's length; the leaf texture unchanged).
  Every point stands where it stood, so the plan outline the collision is built from (collision.py) is the same.

`form: lattice` (tried first, 19 Dec; kept behind the key, not used): a staggered lattice of bush centres about 1 m
apart (lower ones at the midpoints at low_h, upper ones at the points at up_h on the old outline, gaps at the top edge),
each triangle's normals radiating from its nearest bush's centre core_m inside the hedge, the same 8n - 8 triangles.
Offline it read worse: a sawtooth top and every triangle visible as a lit or shaded facet (the normals change at each
bush's edge), so it is not the default.

Config: scenery.hedges_r4.bush_form (config/course.yaml). false = the road face as 0.40.4.
SEEN: the films at the stations above. ESTIMATED: every size, share and tint here.
"""
import numpy as np

from styles import rng_for

DEFAULTS = {"enabled": False, "form": "rows", "geo": 0.35, "clipped_k": 0.3, "low_h": 0.42, "up_h": 0.76, "top_h": 0.97, "jitter_h": 0.06,
            "fullness": [0.45, 1.0], "gap_in": 0.35, "dip": 0.07, "core_m": 0.55, "radial": 0.8, "face": 0.45,
            "up": 0.25, "edge_dark": 0.22, "foot_dark": 0.72, "low_dark": 0.9, "uv_scale": 1.4, "foot_fill": True}


def part(c):
    """scenery.hedges_r4.bush_form over DEFAULTS, or None when it (or hedges_r4) is off."""
    v = (c or {}).get("hedges_r4")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    p = (v if isinstance(v, dict) else {}).get("bush_form")
    if p is None or p is False:
        return None
    p = {**DEFAULTS, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return p if p.get("enabled", False) else None


def _unit(a):
    a = np.asarray(a, float)
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def lattice(d, z, hk, rows, crown_z, foot_z, out_u, seed, p, clipped):
    """The bush lattice of one hedge's road face. d (n x 2) the hedge's line; z ground, hk height (n); rows: dict of
    n x 2 plan points foot, bulge, shoulder, top, crown (after every earlier round); crown_z, foot_z (n): the crown's and
    the foot's heights; out_u (n x 2) unit vectors toward the road. Returns dict of rows, each (xyz (m x 3), s index
    float (m)): F, B, S, T, C (F, S, C at the points, B and T at the midpoints) and the bushes (centre xyz, s, z)."""
    d = np.asarray(d, float)
    n = len(d)
    k_ = float(p["clipped_k"]) if clipped else 1.0
    rng = rng_for(("hedge_bushes", *seed))

    def off(a):
        return np.einsum("ij,ij->i", np.asarray(a, float) - d, out_u)
    o = {r: off(rows[r]) for r in ("foot", "bulge", "shoulder", "top")}
    env = np.maximum.reduce([o["foot"], o["bulge"], o["shoulder"], o["top"]])
    # the foot: on a hanging foot every point as low and as far out as its furthest neighbour (no bank triangles),
    # never past the old outline
    fz = np.asarray(foot_z, float).copy()
    fo = o["foot"].copy()
    if p.get("foot_fill", True) and n > 2:
        fz = np.minimum.reduce([fz, np.r_[fz[:1], fz[:-1]], np.r_[fz[1:], fz[-1:]]])
    F = np.c_[rows["foot"] + out_u * (fo - o["foot"])[:, None], fz]
    # upper bush centres at the points: exactly on the old outline
    zS = z + hk * (float(p["up_h"]) + k_ * float(p["jitter_h"]) * rng.uniform(-1, 1, n))
    S = np.c_[rows["shoulder"] + out_u * (env - o["shoulder"])[:, None], zS]
    C = np.c_[rows["crown"], crown_z]
    # midpoints
    um = _unit(out_u[:-1] + out_u[1:])
    zm, hm = 0.5 * (z[:-1] + z[1:]), 0.5 * (hk[:-1] + hk[1:])
    envm = 0.5 * (env[:-1] + env[1:])
    bm = 0.5 * (rows["bulge"][:-1] + rows["bulge"][1:])
    obm = 0.5 * (o["bulge"][:-1] + o["bulge"][1:])
    lo_, hi_ = (float(x) for x in p["fullness"])
    full = rng.uniform(lo_ + (1.0 - k_) * (hi_ - lo_), hi_, n - 1)
    oB = np.minimum(obm + full * (envm - obm), envm)
    zB = zm + hm * (float(p["low_h"]) + k_ * float(p["jitter_h"]) * rng.uniform(-1, 1, n - 1))
    B = np.c_[bm + um * (oB - obm)[:, None], zB]
    tm = 0.5 * (rows["top"][:-1] + rows["top"][1:])
    otm = 0.5 * (o["top"][:-1] + o["top"][1:])
    hw_m = np.maximum(envm - 0.5 * (off(rows["crown"])[:-1] + off(rows["crown"])[1:]), 0.05)
    g = k_ * rng.uniform(0.4, 1.0, n - 1)
    oT = np.minimum(otm - float(p["gap_in"]) * hw_m * g, envm)
    zT = zm + hm * (float(p["top_h"]) - float(p["dip"]) * g)
    zT = np.minimum(zT, 0.5 * (crown_z[:-1] + crown_z[1:]) - 0.02)
    T = np.c_[tm + um * (oT - otm)[:, None], zT]
    si, sm = np.arange(n, dtype=float), np.arange(n - 1, dtype=float) + 0.5
    core = float(p["core_m"])
    bushes = [(B - np.c_[um * core, np.zeros(n - 1)], sm, zB), (S - np.c_[out_u * core, np.zeros(n)], si, zS)]
    return {"F": (F, si), "B": (B, sm), "S": (S, si), "T": (T, sm), "C": (C, si), "bushes": bushes, "env": env}


def triangles(n):
    """The lattice's triangles for n points: (row, index) corners, counter-clockwise seen from the road with the rows
    going up F, B, S, T, C. 8n - 8 of them."""
    order = ["F", "B", "S", "T", "C"]
    tris = []
    for a, b in zip(order[:-1], order[1:]):
        pts_low = a in ("F", "S", "C")                 # the lower row is at the points (n), the upper at the mids
        for k in range(n - 1):
            if pts_low:
                tris.append(((a, k), (a, k + 1), (b, k)))
            else:
                tris.append(((a, k), (b, k + 1), (b, k)))
        for k in range(1, n - 1):
            if pts_low:
                tris.append(((b, k - 1), (a, k), (b, k)))
            else:
                tris.append(((a, k - 1), (a, k), (b, k)))
    # close the two ends (the points rows step past the midpoint rows)
    for k, j in ((0, 0), (n - 1, n - 2)):
        tris.append((("F", k), ("B", j), ("S", k)))
        tris.append((("S", k), ("T", j), ("C", k)))
    return tris


ROW_N = {"F": 0, "B": 1, "S": 2, "T": 3, "C": 4}


def draw(m, P, d, z, hk, rows, crown_z, foot_z, out_u, s_all, u0, cols, seed, p, clipped, stats=None):
    """Draw the road face and road-side crown of one hedge into mesh m (in place of the four quads a segment).
    cols: n x 5 x 3 vertex colours at the points for the rows foot, bulge, shoulder, top edge, crown (None = white).
    Returns the number of triangles drawn."""
    d = np.asarray(d, float)
    n = len(d)
    if n < 3:
        return 0
    z, hk = np.asarray(z, float), np.asarray(hk, float)
    if str(p.get("form", "rows")) == "rows":
        return draw_rows(m, P, d, z, hk, rows, crown_z, foot_z, out_u, s_all, u0, cols, p, clipped, stats)
    L = lattice(d, z, hk, rows, np.asarray(crown_z, float), np.asarray(foot_z, float), out_u, seed, p, clipped)
    k_ = float(p["clipped_k"]) if clipped else 1.0
    s_all = np.asarray(s_all, float)
    uvk = float(p["uv_scale"])
    cols = np.ones((n, 5, 3)) if cols is None else np.asarray(cols, float)
    grad = np.array([float(p["foot_dark"]), float(p["low_dark"]), 1.0, 1.0, 1.0])
    # bush centres for the nearest-bush choice: (s index, height share)
    bc = np.r_[L["bushes"][0][0], L["bushes"][1][0]]
    bs = np.r_[L["bushes"][0][1], L["bushes"][1][1]]
    bz = np.r_[L["bushes"][0][2], L["bushes"][1][2]]
    bo = np.r_[_unit(out_u[:-1] + out_u[1:]), out_u]
    up = np.array([0.0, 0.0, 1.0])
    rad_k, face_k, up_k = float(p["radial"]) * (0.4 + 0.6 * k_), float(p["face"]), float(p["up"])
    edge_dark = float(p["edge_dark"]) * k_
    core = float(p["core_m"])
    zF_ = z - 0.2

    def s_of(idx):
        return float(np.interp(idx, np.arange(n), s_all))

    def vert(row, i):
        xyz, si = L[row]
        q = xyz[i]
        sv = si[i]
        a = int(np.floor(sv))
        b = min(a + 1, n - 1)
        f = sv - a
        zg = (1 - f) * zF_[a] + f * zF_[b]
        v = 0.2 + (q[2] - zg)
        if row == "C":
            v = v + 0.3
        col = (1 - f) * cols[a, ROW_N[row]] + f * cols[b, ROW_N[row]]
        return q, s_of(sv), v, col, sv
    drawn = 0
    for tri in triangles(n):
        cs = [vert(r, i) for r, i in tri]
        cen_s = np.mean([c[4] for c in cs])
        cen_z = np.mean([c[0][2] for c in cs])
        hh = max(float(np.interp(cen_s, np.arange(n), hk)), 0.4)
        j = int(np.argmin((bs - cen_s) ** 2 * 0.6 + ((bz - cen_z) / hh) ** 2 * 1.6))
        centre = bc[j]
        o3 = np.array([*bo[j], 0.0])
        pts, vn, uv, tint = [], [], [], []
        for (row_, _i), (q, s_m, v, col, _sv) in zip(tri, cs):
            r = q - centre
            ln = float(np.linalg.norm(r))
            ru = r / ln if ln > 1e-6 else o3
            nv = face_k * o3 + rad_k * ru + up_k * up
            vn.append(nv / max(float(np.linalg.norm(nv)), 1e-9))
            pts.append(P(*q))
            uv.append(((s_m + u0) * uvk, v * uvk))
            dist = float(np.clip((ln - core) / max(0.6 * hh, 0.3), 0.0, 1.0))
            fac = (1.0 - edge_dark * dist ** 1.5) * grad[ROW_N[row_]]
            tint.append(tuple(float(np.clip(cc * fac, 0.0, 1.0)) for cc in col))
        m.face(pts, (o3 + 0.3 * up), uv, tint=tint, vn=vn)
        drawn += 1
    if stats is not None:
        stats["hedges_r4_bush_form_m"] = stats.get("hedges_r4_bush_form_m", 0) + int(s_all[-1])
        stats["hedges_r4_bush_form_tris"] = stats.get("hedges_r4_bush_form_tris", 0) + drawn
    return drawn



def foot_filled(fz, fo, env, on=True):
    """The foot's heights with every point hanging as low as its lowest neighbour (no bank triangles between the
    hanging masses). The offsets stay as they were (a first try also moved the foot out to its neighbours' within env:
    the plan outline then grew by 1-2 cm slivers, 1.5-3.5 m2 a section; now the outline the collision is built from is
    the same). env is kept for the signature."""
    fz, fo = np.asarray(fz, float).copy(), np.asarray(fo, float).copy()
    if not on or len(fz) < 3:
        return fz, fo
    fz = np.minimum.reduce([fz, np.r_[fz[:1], fz[:-1]], np.r_[fz[1:], fz[-1:]]])
    return fz, fo


def row_normals(R3, out3, p):
    """Shading normals of the face's rows (list of n x 3 rows, foot to crown): the surface's own normal (geo) blended
    with the face's outward direction (face) and up (up), one per point and row, shared by the quads that meet there,
    so the face is lit smoothly and up-biased (as leaf masses are), not facet by facet."""
    n = len(R3[0])
    out = []
    for j, r in enumerate(R3):
        t = np.gradient(r, axis=0) if n > 1 else np.tile([1.0, 0, 0], (n, 1))
        lo, hi = R3[max(j - 1, 0)], R3[min(j + 1, len(R3) - 1)]
        sec = hi - lo
        g = _unit(np.cross(t, sec))
        g = np.where((np.einsum("ij,ij->i", g, out3) < 0)[:, None], -g, g)
        v = float(p["geo"]) * g + float(p["face"]) * out3 + float(p["up"]) * np.array([0.0, 0.0, 1.0]) * (1.0 + 0.5 * j / max(len(R3) - 1, 1))
        out.append(_unit(v))
    return out


def draw_rows(m, P, d, z, hk, rows, crown_z, foot_z, out_u, s_all, u0, cols, p, clipped, stats=None):
    """form rows: the road face's geometry as before (foot, bulge 0.45, shoulder 0.78, top edge, crown; four quads a
    segment), with the foot filled, smooth up-biased normals, the foot-to-top gradient and finer leaves."""
    d = np.asarray(d, float)
    n = len(d)
    z, hk = np.asarray(z, float), np.asarray(hk, float)
    out3 = np.c_[out_u, np.zeros(n)]

    def off(a):
        return np.einsum("ij,ij->i", np.asarray(a, float) - d, out_u)
    o = {r: off(rows[r]) for r in ("foot", "bulge", "shoulder", "top")}
    env = np.maximum.reduce([o["foot"], o["bulge"], o["shoulder"], o["top"]])
    fz, fo = foot_filled(foot_z, o["foot"], env, bool(p.get("foot_fill", True)))
    R3 = [np.c_[rows["foot"] + out_u * (fo - o["foot"])[:, None], fz],
          np.c_[rows["bulge"], z + 0.45 * hk], np.c_[rows["shoulder"], z + 0.78 * hk],
          np.c_[rows["top"], z + hk], np.c_[rows["crown"], np.asarray(crown_z, float)]]
    N = row_normals(R3, out3, p)
    cols = np.ones((n, 5, 3)) if cols is None else np.asarray(cols, float)
    grad = [float(p["foot_dark"]), float(p["low_dark"]), 1.0, 1.0, 1.0]
    uvk = float(p["uv_scale"])
    vv = [np.full(n, 0.0)]
    for j in range(1, 5):
        vv.append(vv[-1] + np.linalg.norm(R3[j] - R3[j - 1], axis=1))
    s_all = np.asarray(s_all, float)
    drawn = 0
    for k in range(n - 1):
        for j in range(4):
            a, b = (k, j), (k + 1, j)
            c_, e_ = (k + 1, j + 1), (k, j + 1)
            cs = (a, b, c_, e_)
            pts = [P(*R3[jj][kk]) for kk, jj in cs]
            uv = [((s_all[kk] + u0) * uvk, (0.2 + vv[jj][kk]) * uvk) for kk, jj in cs]
            tint = [tuple(float(np.clip(x, 0.0, 1.0)) for x in cols[kk, jj] * grad[jj]) for kk, jj in cs]
            vn = [N[jj][kk] for kk, jj in cs]
            nrm_ = out3[k] + (0.2 * j) * np.array([0.0, 0.0, 1.0]) if j < 3 else out3[k] * 0.6 + np.array([0.0, 0.0, 1.0])
            m.face(pts, nrm_, uv, tint=tint, vn=vn)
            drawn += 2
    if stats is not None:
        stats["hedges_r4_bush_form_m"] = stats.get("hedges_r4_bush_form_m", 0) + int(s_all[-1])
        stats["hedges_r4_bush_form_tris"] = stats.get("hedges_r4_bush_form_tris", 0) + drawn
    return drawn
