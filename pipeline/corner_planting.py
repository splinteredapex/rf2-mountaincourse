"""Corner planting (T-102, 19 Dec 2026): clipped shrubs that read as shrubs, and what stands on Governor's hairpin nose.

Switch: config/course.yaml `scenery.corner_planting_t102` (read by landmarks.Landmarks at the start of every build into
ON). false = exactly lap 0.40.10: the old dome and no `corner_nose` / `clipped_row` landmark pieces.

1. `clipped_shrub`: the clipped garden or island shrub (hedge material, opaque). Until now every one of them was
   hedges_r2._dome: six sides, two rings and a pointed apex, lit facet by facet (("Shrubs", "hedge") has no smooth
   class in normals.py), so on open lawn it read as a cut gem (review-v0.40.4 finding 3: Cronk-ny-Mona 58,335 L).
   Now: eight sides, a foot, a full belly and a rounded shoulder closing on a low crown, every corner lit as part of
   an ellipsoid (the generator's own normals, as the leaf cards do), the foot shaded and the crown lighter. It draws
   from the caller's generator exactly the numbers the old dome drew (a0, the two radii, three per side), so nothing
   else the caller places moves. Its own extra jitter comes from a generator seeded from those numbers.
   Cost: 40 triangles a shrub against 18 (8 x 2 quads and an 8-triangle crown); opaque, so no leaf (alpha) cost.
2. `corner_nose` (config/landmarks.yaml): a place's corner pieces from the films. Governor's Bridge hairpin: `clear`
   takes out the hedge remnant that stood alone on the nose behind the boards (a 3.5 m hedge piece 3 m high, lap
   59,835 R, the "dark faceted mass" of review-v0.40.4; SEEN 2023 onboard 1,240.0-1,242.4 s: boards along the kerb,
   the round white pillar, a low wall stub and a big blue padded block, the marshals' paving and the trees behind; no
   hedge on the nose), and `pad` draws the blue padded block beside the pillar where film_padding stood a 0.4 m round
   pad on its own on the lawn (it read as a blue board on end, T-105).
3. `clipped_row` (config/landmarks.yaml): clipped shrubs at given map points (Cronk-ny-Mona's clipped conifers behind
   the wall, SEEN 2023 1,196.4-1,197.4 s and 2022 car film 3,152.0-3,154.0 s).

Every place is a map point (EPSG:27700), not a station: a section runs on map stations 2-6 m off the lap's, so a key by
station hits in one and misses in the other; a map point is the same in both.
"""
import math

import numpy as np

ON = [False]          # scenery.corner_planting_t102 (set by landmarks.Landmarks.__init__ for each build)
STATS = {}


def set_switch(c):
    ON[0] = bool((c or {}).get("corner_planting_t102", False))
    STATS.clear()


TALL = {"sides": 12, "rings": [(0.80, None), (1.0, 0.22), (0.95, 0.48), (0.82, 0.72), (0.52, 0.90)],
        "shade": [0.62, 0.88, 0.97, 1.03, 1.07], "lump": 0.07}       # clipped_row: a rounded column (clipped conifer)


def clipped_shrub(mesh, P, x, y, z, h, r, rng, tint, n_old=6, form=None):
    """A clipped shrub of height h and radius r at (x, y, z) in the hedge material (see the module note). Draws the
    same numbers from rng as hedges_r2._dome with n_old sides. form: None (eight sides, foot, belly, shoulder and a low
    crown: 40 triangles) or TALL (twelve sides, five rings: 108 triangles)."""
    a0 = rng.uniform(0, 2 * np.pi)
    sx, sy = r * rng.uniform(0.85, 1.25), r * rng.uniform(0.85, 1.25)
    old = np.array([[rng.uniform(0.95, 1.08), rng.uniform(0.95, 1.08), rng.uniform(0.42, 0.55)] for _ in range(n_old)])
    own = np.random.default_rng(int(abs(a0 * 1e6 + sx * 1e4 + sy * 1e3)) % (2 ** 32))
    fm = form or {"sides": 8, "rings": [(0.80, None), (1.0, float(np.clip(old[:, 2].mean() * 0.78, 0.33, 0.43))),
                                        (0.74, 0.80)], "shade": [0.62, 0.94, 1.04], "lump": 0.04}
    n = int(fm["sides"])
    ang = a0 + np.arange(n) * 2 * np.pi / n
    # the old dome's per-side numbers, carried round the sides as a gentle lumpiness of the outline, and a little of
    # the shrub's own on each ring so the rings do not stack as a prism
    src = (np.arange(n) * n_old / n).astype(int) % n_old
    lump = (old[src, 0] + old[src, 1]) / 2
    lj = float(fm.get("lump", 0.04))
    rings = [(s_, (-0.08 / max(h, 0.1)) if f_ is None else f_) for s_, f_ in fm["rings"]]
    zc, hz = z + h * 0.40, h * 0.62

    def ring_pts(share, hf):
        k_ = lump * own.uniform(1 - lj, 1 + lj, n)
        return [np.array([x + math.cos(t) * sx * share * k_[i], y + math.sin(t) * sy * share * k_[i], z + h * hf])
                for i, t in enumerate(ang)]

    def nrm(p):
        v = np.array([(p[0] - x) / max(sx, 0.05) ** 2, (p[1] - y) / max(sy, 0.05) ** 2, (p[2] - zc) / max(hz, 0.05) ** 2])
        v[2] = max(v[2], -0.2 * np.linalg.norm(v[:2]))            # the foot is lit as the side, not from below
        return v / max(np.linalg.norm(v), 1e-9)

    R = [ring_pts(s_, f_) for s_, f_ in rings]
    top = np.array([x, y, z + h])
    base = np.array([float(v) for v in tint])
    shade = fm["shade"]                                          # foot dark, belly, shoulder in the light
    t_top = tuple(float(min(1.0, v * 1.10)) for v in base)
    per = 0.5                                                    # texture metres a side (as the old dome)
    for b in range(len(R) - 1):
        lo, hi = R[b], R[b + 1]
        tl, th = tuple(base * shade[b]), tuple(base * shade[b + 1])
        v0, v1 = 0.2 + h * max(rings[b][1], 0.0) * 0.5, 0.2 + h * rings[b + 1][1] * 0.5
        for k in range(n):
            j = (k + 1) % n
            out = (lo[k] + lo[j] + hi[k] + hi[j]) / 4 - np.array([x, y, zc])
            u0, u1 = k * per, (k + 1) * per
            pts = [lo[k], lo[j], hi[j], hi[k]]
            mesh.face([P(*p) for p in pts], out, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
                      tint=[tl, tl, th, th], vn=[nrm(p) for p in pts])
    hi = R[-1]
    th = tuple(base * shade[-1])
    v1 = 0.2 + h * rings[-1][1] * 0.5
    for k in range(n):
        j = (k + 1) % n
        out = (hi[k] + hi[j]) / 2 - np.array([x, y, zc]) + np.array([0.0, 0.0, r])
        u0, u1 = k * per, (k + 1) * per
        mesh.face([P(*hi[k]), P(*hi[j]), P(*top)], out, [(u0, v1), (u1, v1), ((u0 + u1) / 2, v1 + r * 0.5)],
                  tint=[th, th, t_top], vn=[nrm(hi[k]), nrm(hi[j]), np.array([0.0, 0.0, 1.0])])
    STATS["clipped_shrubs"] = STATS.get("clipped_shrubs", 0) + 1


class _AllBut:
    """A `keep` set for scenery.clear_islands that keeps every material but the named ones."""

    def __init__(self, only):
        self.only = set(only)

    def __contains__(self, m):
        return m not in self.only


def corner_nose(lm, it, lay, surface, P):
    """config/landmarks.yaml type corner_nose (see the module note). Keys:
    `clear`: [{at: [e, n], radius_m, kinds: [...], materials: [...] (optional: only these)}] faces of those kinds with
    a corner inside the circle are left out after the build (scenery.clear_islands, as the roundabout's clearing);
    `pad`: {at: [e, n], heading_deg, length_m, depth_m, height_m, look, replaces_m}: a padded block standing on the
    ground at `at` (moved straight away from the course until clear of the tarmac), and film_padding's pads (material
    race_pad) within replaces_m of it left out."""
    if not ON[0]:
        return False
    sc = lm.sc
    for cl in it.get("clear") or []:
        e, n = (float(v) for v in cl["at"])
        if float(np.min((sc.pe - e) ** 2 + (sc.pn - n) ** 2)) > 60.0 ** 2:
            continue
        keep = _AllBut(cl["materials"]) if cl.get("materials") else set()
        sc.extra_island_clear = getattr(sc, "extra_island_clear", []) + \
            [(e, n, float(cl["radius_m"]), list(cl["kinds"]), keep)]
        STATS["nose_clears"] = STATS.get("nose_clears", 0) + 1
    pd = it.get("pad") or {}
    if pd:
        e, n = (float(v) for v in pd["at"])
        if float(np.min((sc.pe - e) ** 2 + (sc.pn - n) ** 2)) <= 60.0 ** 2:
            hd = math.radians(float(pd.get("heading_deg", 0.0)))
            L, D, H = float(pd.get("length_m", 2.0)), float(pd.get("depth_m", 0.8)), float(pd.get("height_m", 1.2))
            k, o, _ = surface.station_offset(np.array([e]), np.array([n]))
            k = int(k[0])
            away = np.sign(float(o[0])) * np.array([sc.le[k], sc.ln[k]])
            for _ in range(12):                                   # never on the tarmac (the road or a mouth)
                c, s = math.cos(hd), math.sin(hd)
                cx = [e + u * c * L / 2 - v * s * D / 2 for u in (-1, 1) for v in (-1, 1)]
                cy = [n + u * s * L / 2 + v * c * D / 2 for u in (-1, 1) for v in (-1, 1)]
                k2, o2, _ = surface.station_offset(np.array(cx), np.array(cy))
                inside = np.abs(o2) < np.asarray(sc.half)[np.asarray(k2, int)] + 0.15
                if not (inside.any() or sc.on_tarmac(surface, np.array(cx), np.array(cy), margin=0.1).any()):
                    break
                e, n = e + away[0] * 0.1, n + away[1] * 0.1
            z = float(surface(np.array([e]), np.array([n]))[0])
            _pad_block(lay, P, pd.get("look", "board_blue"), e, n, z - 0.05, L, D, H + 0.05, hd)
            STATS["nose_pads"] = STATS.get("nose_pads", 0) + 1
            if pd.get("replaces_m"):
                sc.extra_island_clear = getattr(sc, "extra_island_clear", []) + \
                    [(e, n, float(pd["replaces_m"]), ["RaceDay"], _AllBut(["race_pad"]))]
    return True


def _pad_block(lay, P, look, x, y, z, L, D, H, hd):
    """A padded block in a board material (uv 0-1 over the long faces, as the roundabout's boards): four sides, a top."""
    c, s = math.cos(hd), math.sin(hd)
    ax, ay = np.array([c, s]) * L / 2, np.array([-s, c]) * D / 2
    cs = [np.array([x, y]) + u * ax + v * ay for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m = lay.mesh("RaceDay", look, x, y)
    for k in range(4):
        a, b = cs[k], cs[(k + 1) % 4]
        out = np.array([*((a + b) / 2 - [x, y]), 0.0])
        u1 = 1.0 if k % 2 == 0 else D / max(L, 0.1)
        m.face([P(*a, z), P(*b, z), P(*b, z + H), P(*a, z + H)], out, uv=[(0, 0), (u1, 0), (u1, 1), (0, 1)])
    m.face([P(*p, z + H) for p in cs], np.array([0.0, 0.0, 1.0]), uv=[(0, 0.9), (1, 0.9), (1, 1), (0, 1)])


def clipped_row(lm, it, lay, surface, P):
    """config/landmarks.yaml type clipped_row: clipped shrubs (clipped_shrub) at `points` [[e, n, h_m, r_m], ...] on
    the ground, in the hedge material (kind Shrubs), each tinted from `tint` [r, g, b] (+-6 %)."""
    if not ON[0]:
        return False
    sc = lm.sc
    from styles import rng_for
    pts = [p for p in it.get("points") or []
           if float(np.min((sc.pe - float(p[0])) ** 2 + (sc.pn - float(p[1])) ** 2)) <= 60.0 ** 2]
    if not pts:
        return False
    mesh = lay.mesh("Shrubs", "hedge", float(pts[0][0]), float(pts[0][1]))
    base = np.array([float(v) for v in it.get("tint", [0.55, 0.62, 0.48])])
    for p in pts:
        e, n, h, r = (float(v) for v in p[:4])
        rng = rng_for(("clipped_row", it["name"], round(e, 1), round(n, 1)))
        z = float(surface(np.array([e]), np.array([n]))[0])
        tint = tuple(base * float(rng.uniform(0.94, 1.06)))
        clipped_shrub(mesh, P, e, n, z, h, r, rng, tint, form=TALL if it.get("form") == "tall" else None)
        STATS["row_shrubs"] = STATS.get("row_shrubs", 0) + 1
    return True
