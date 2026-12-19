"""The Mountain's white culvert walls (13 Dec 2026, Chris: "famous white painted stone wall with black and yellow lines").

Low whitewashed dry-stone walls where the A18 crosses a stream, both sides of the road, from Guthrie's to the Mountain
Box (data/mountain_white_walls.csv: one row per wall, film stations and what each film shows). Each wall is:

- a body of whitewashed rubble, battered a little on the road face, with a dirty foot, green algae streaks below the
  coping, chipped paint, and the black-yellow-black band painted along the road face near the foot (material
  wall_mtn_white, its colour map drawn by textures.pattern("mtn_white_wall"); UV v = height above the verge + 1 m);
- the castellated coping: a row of upright stones set on edge, each a seven-sided profile with a rounded (or, `square`,
  a flatter) top, varied in height, width and lean (22 triangles a stone, LOD0 only: within performance.lod Walls
  switch_m; beyond it a plain cap strip stands in);
- a big rounded end block at each end (an eight-sided post with a domed top).

SEEN (films, see the csv): where each wall stands and on which side, the white paint, the coping and its shape, the
band and its colours, that the walls are bare on race days. ESTIMATED: every size (height 0.9 m, band heights,
coping stones 0.25 m pitch, end blocks), the set-back, and the weathering.

Knobs: config/course.yaml scenery.mountain_white_walls (enabled, file, pitch, stone sizes, LOD cap). enabled: false =
as before (the survey's edges and the map's culvert parapets).
"""
from __future__ import annotations

import csv
import math
import zlib

import numpy as np

KIND = "Walls"
MAT = "wall_mtn_white"
V0 = 1.0                     # UV v = height above the verge + V0 (the texture's verge level; below it the buried foot,
                             # up to 1 m where a stream bank falls away under the wall; textures.mtn_white_wall v0)


def rows(path):
    if not path.exists():
        return []
    out = []
    for r in csv.DictReader(path.open(encoding="utf-8")):
        a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        out.append({**r, "a": a, "b": b})
    return out


def covered(sc, cfg):
    """(side, station_from, station_to) of every wall in the file, for the map's culvert parapets to stand down."""
    if not (cfg or {}).get("enabled", False):
        return []
    path = getattr(sc, "work", sc.root) / cfg.get("file", "data/mountain_white_walls.csv")
    return [(r["side"], r["a"], r["b"]) for r in rows(path)]


def _quad_uv(m, pts, normal, uv):
    m.face(pts, normal, uv)


def draw(sc, lay, surface, P, cfg):
    """Draw every wall of the file within this section; mark its rows lined; log it as an edge. Returns stats."""
    path = getattr(sc, "work", sc.root) / cfg.get("file", "data/mountain_white_walls.csv")
    st = sc.st
    stats = {"walls": 0, "m": 0, "stones": 0, "end_blocks": 0}
    pitch = float(cfg.get("pitch_m", 0.27))
    seg = float(cfg.get("segment_m", 2.0))
    width = float(cfg.get("width_m", 0.5))
    batter = float(cfg.get("batter_m", 0.05))
    for r in rows(path):
        if r["b"] < st[0] + 2 or r["a"] > st[-1] - 2:
            continue
        col, sg = (0, 1.0) if r["side"] == "L" else (1, -1.0)
        sel = np.flatnonzero((st >= r["a"]) & (st <= r["b"]))
        if len(sel) < 2:
            continue
        # vertices every `seg` metres, both ends kept
        stp = float(np.median(np.diff(st)))
        every = max(1, int(round(seg / stp)))
        k = np.unique(np.r_[sel[::every], sel[-1]])
        total_h = float(r.get("height_m") or 0.9)
        cope_h = float(r.get("coping_h_m") or 0.28)
        body_h = max(total_h - cope_h, 0.35)
        back = float(r.get("setback_m") or 0.6)
        o_face = sc.half[k] + back                       # the road face at its foot
        le = np.c_[sc.le[k], sc.ln[k]] * sg               # unit vector away from the road
        base = np.c_[sc.pe[k], sc.pn[k]]
        fo = base + le * o_face[:, None]                  # road face, foot
        ft = base + le * (o_face + batter)[:, None]       # road face, top (battered)
        bo = base + le * (o_face + width)[:, None]        # back face, foot
        bt = base + le * (o_face + width - 0.02)[:, None]
        # verge level at the face: the ground there, but never more than 0.12 m under the road edge (the verge strip is
        # drawn at the road's level; where a stream bank falls away the band would ride up the face, 0.20.x renders)
        ed = base + le * sc.half[k][:, None]
        zgr = surface(fo[:, 0], fo[:, 1])
        zg = np.maximum(zgr, surface(ed[:, 0], ed[:, 1]) - 0.12)
        zb = np.minimum(zgr, surface(bo[:, 0], bo[:, 1])) - 0.25      # the foot goes down to the real ground
        ztop = zg + body_h
        s_al = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(fo, axis=0), axis=1))]
        mid = base[len(k) // 2] + le[len(k) // 2] * (o_face[len(k) // 2] + width / 2)
        m = lay.mesh(KIND, MAT, *mid, lod="both")
        up = np.array([0.0, 0.0, 1.0])
        for i in range(len(k) - 1):
            out_n = np.array([*(-le[i]), 0.0])            # road face looks at the road
            u0, u1 = s_al[i], s_al[i + 1]
            m.face([P(*fo[i], zb[i]), P(*fo[i + 1], zb[i + 1]), P(*ft[i + 1], ztop[i + 1]), P(*ft[i], ztop[i])], out_n,
                   [(u0, max(V0 + zb[i] - zg[i], 0.02)), (u1, max(V0 + zb[i + 1] - zg[i + 1], 0.02)), (u1, V0 + body_h), (u0, V0 + body_h)])
            m.face([P(*bo[i], zb[i]), P(*bo[i + 1], zb[i + 1]), P(*bt[i + 1], ztop[i + 1]), P(*bt[i], ztop[i])], -out_n,
                   [(u0, V0 + 1.2), (u1, V0 + 1.2), (u1, V0 + 1.2 + body_h), (u0, V0 + 1.2 + body_h)])
            m.face([P(*ft[i], ztop[i]), P(*ft[i + 1], ztop[i + 1]), P(*bt[i + 1], ztop[i + 1]), P(*bt[i], ztop[i])], up,
                   [(u0, V0 + 2.0), (u1, V0 + 2.0), (u1, V0 + 2.0 + width), (u0, V0 + 2.0 + width)])
        # LOD1 stand-in for the coping: a plain cap strip about the stones' mean height
        m1 = lay.mesh(KIND, MAT, *mid, lod=1)
        cap_h = 0.6 * cope_h
        for i in range(len(k) - 1):
            out_n = np.array([*(-le[i]), 0.0])
            u0, u1 = s_al[i], s_al[i + 1]
            a0, a1 = ft[i] + le[i] * 0.02, ft[i + 1] + le[i + 1] * 0.02
            c0, c1 = bt[i] - le[i] * 0.02, bt[i + 1] - le[i + 1] * 0.02
            m1.face([P(*a0, ztop[i]), P(*a1, ztop[i + 1]), P(*a1, ztop[i + 1] + cap_h), P(*a0, ztop[i] + cap_h)], out_n,
                    [(u0, V0 + body_h), (u1, V0 + body_h), (u1, V0 + body_h + cap_h), (u0, V0 + body_h + cap_h)])
            m1.face([P(*a0, ztop[i] + cap_h), P(*a1, ztop[i + 1] + cap_h), P(*c1, ztop[i + 1] + cap_h), P(*c0, ztop[i] + cap_h)], up,
                    [(u0, V0 + 2.0), (u1, V0 + 2.0), (u1, V0 + 2.5), (u0, V0 + 2.5)])
            m1.face([P(*c0, ztop[i]), P(*c1, ztop[i + 1]), P(*c1, ztop[i + 1] + cap_h), P(*c0, ztop[i] + cap_h)], -out_n,
                    [(u0, V0 + 1.2), (u1, V0 + 1.2), (u1, V0 + 1.2 + cap_h), (u0, V0 + 1.2 + cap_h)])
        # the castellated coping (LOD0 only)
        m0 = lay.mesh(KIND, MAT, *mid, lod=0)
        rng = np.random.default_rng(zlib.crc32(f"{r['id']}{r['side']}".encode()))
        square = (r.get("coping") or "round") == "square"
        e_ = float(cfg.get("end_block_m", 0.5))
        at = 0.15 + rng.uniform(0.0, 0.05)
        L_ = s_al[-1]
        while at < L_ - 0.15 - pitch / 2:
            wa = pitch * rng.uniform(0.78, 0.95)          # the stone's length along the wall
            hh = cope_h * rng.uniform(0.75, 1.2)
            p_f = np.array([np.interp(at, s_al, ft[:, 0]), np.interp(at, s_al, ft[:, 1])])
            p_b = np.array([np.interp(at, s_al, bt[:, 0]), np.interp(at, s_al, bt[:, 1])])
            j = min(int(np.searchsorted(s_al, at)), len(k) - 1)
            tdir = fo[min(j, len(k) - 1)] - fo[max(j - 1, 0)]
            tdir = tdir / max(np.linalg.norm(tdir), 1e-9)
            z0 = float(np.interp(at, s_al, ztop)) - 0.03
            inset = rng.uniform(0.02, 0.06)
            across = p_b - p_f
            wd = np.linalg.norm(across)
            across /= max(wd, 1e-9)
            pf = p_f + across * inset
            pb = p_b - across * rng.uniform(0.02, 0.06)
            lean = rng.normal(0, 0.03)                     # stones lean a little along the wall
            # profile (along, up): seven sides, rounded or squarer top
            if square:
                prof = [(-0.5, 0.0), (0.5, 0.0), (0.52, 0.85), (0.38, 1.0), (0.0, 1.02), (-0.38, 1.0), (-0.52, 0.85)]
            else:
                sh = rng.uniform(0.5, 0.65)
                prof = [(-0.5, 0.0), (0.5, 0.0), (0.48, sh), (0.33, sh + (1 - sh) * 0.8), (rng.uniform(-0.08, 0.08), 1.0),
                        (-0.33, sh + (1 - sh) * 0.8), (-0.48, sh)]
            pts_f, pts_b, uvs = [], [], []
            for x_, y_ in prof:
                dx = x_ * wa + lean * y_ * hh
                pts_f.append(P(*(pf + tdir * dx), z0 + y_ * hh))
                pts_b.append(P(*(pb + tdir * dx), z0 + y_ * hh))
                uvs.append((at + dx, V0 + body_h + y_ * hh))
            nf = np.array([*(-across), 0.0])
            m0.face(pts_f, nf, uvs)
            m0.face(pts_b, -nf, [(u, v + 1.5) for u, v in uvs])
            nprof = len(prof)
            for q in range(1, nprof):                      # the perimeter except the bottom edge
                a_, b_ = q, (q + 1) % nprof
                ea = np.array([prof[b_][0] - prof[a_][0], prof[b_][1] - prof[a_][1]])
                nrm2 = np.array([ea[1], -ea[0]])
                nrm3 = np.r_[tdir * nrm2[0], nrm2[1]]
                m0.face([pts_f[a_], pts_f[b_], pts_b[b_], pts_b[a_]], nrm3,
                        [(at, V0 + 2.0), (at + 0.1, V0 + 2.0), (at + 0.1, V0 + 2.0 + wd), (at, V0 + 2.0 + wd)])
            stats["stones"] += 1
            at += pitch * rng.uniform(0.92, 1.08)
        # rounded end blocks (both levels)
        nb = int(float(r.get("end_blocks") or 1))
        for end in (0, -1):
            jj = 0 if end == 0 else len(k) - 1
            tdir = fo[min(jj + 1, len(k) - 1)] - fo[max(jj - 1, 0)]
            tdir = tdir / max(np.linalg.norm(tdir), 1e-9) * (-1.0 if end == 0 else 1.0)    # outward along the wall
            for q in range(nb):
                c = (fo[jj] + bo[jj]) / 2 + tdir * (0.1 + 0.55 * q)
                _end_block(lay.mesh(KIND, MAT, *mid, lod="both"), P, c, tdir, le[jj], float(zg[jj]) - 0.2,
                           total_h + 0.05 - 0.15 * q, e_ * 0.6, width / 2 + 0.06, float(s_al[jj]), body_h)
                stats["end_blocks"] += 1
        # the edge the rest of the build sees: the walls stand here (no survey edge, rule or map parapet in front)
        sc.lined[sel, col] = True
        dcen = base + le * (o_face + width / 2)[:, None]
        sc.__dict__.setdefault("edge_log", []).append((np.asarray(dcen, float), float(total_h), float(width), MAT, KIND, 0.0))
        stats["walls"] += 1
        stats["m"] += int(round(L_))
    return stats


def _end_block(m, P, c, t, out, z0, h, ra, rb, u0, body_h, n=8):
    """An eight-sided post with a domed top: ra along the wall, rb across it."""
    nrm = np.array([-t[1], t[0]])
    ring = []
    for q in range(n):
        a = 2 * math.pi * (q + 0.5) / n
        ring.append(c + t * math.cos(a) * ra + nrm * math.sin(a) * rb)
    shoulder = z0 + h * 0.82
    top = z0 + h
    for q in range(n):
        p0, p1 = ring[q], ring[(q + 1) % n]
        on = (p0 + p1) / 2 - c
        on3 = np.array([on[0], on[1], 0.0])
        u_a, u_b = u0 + q * 0.2, u0 + (q + 1) * 0.2
        m.face([P(*p0, z0), P(*p1, z0), P(*p1, shoulder), P(*p0, shoulder)], on3,
               [(u_a, V0 + 1.2), (u_b, V0 + 1.2), (u_b, V0 + 1.2 + shoulder - z0), (u_a, V0 + 1.2 + shoulder - z0)])
        i0 = c + (p0 - c) * 0.62
        i1 = c + (p1 - c) * 0.62
        m.face([P(*p0, shoulder), P(*p1, shoulder), P(*i1, top - 0.03), P(*i0, top - 0.03)], np.array([on[0], on[1], 0.8]),
               [(u_a, V0 + 2.3), (u_b, V0 + 2.3), (u_b, V0 + 2.5), (u_a, V0 + 2.5)])
        m.face([P(*i0, top - 0.03), P(*i1, top - 0.03), P(*c, top)], np.array([0.0, 0.0, 1.0]),
               [(u_a, V0 + 2.5), (u_b, V0 + 2.5), ((u_a + u_b) / 2, V0 + 2.6)])
