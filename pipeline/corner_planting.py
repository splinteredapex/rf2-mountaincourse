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


LARGE = [None]        # config/landmarks.yaml corner_planting_t105_4.large_round (T-105 slice 4), read by set_switch

# T-105 slice 4 (race_day.slice4.barrier_keepout): the plan footprints of the race barriers drawn so far (air fences,
# bales, water blocks, printed boards), as dressing.Dressing.keepout() leaves them: (triangles n x 3 x 2 in the OBJ's
# plan metres, {cell: [triangle index]} on 1 m cells, gap_m). A clipped shrub drawn after that (the junction layouts'
# island planting) is drawn smaller to stand gap_m clear of them, or not at all under min_share of its size: the
# shrubs stood up to 1.0 m into the Nook island's air fence at Governor's (lap 0.40.14, 59,796-59,824 L: the fence
# read as holed). None = as lap 0.40.15.
KEEP_OUT = [None]


def keepout_room(cx, cy, reach):
    """Distance from the plan point (cx, cy) (OBJ plan metres) to the nearest barrier footprint within `reach`, 0 when
    inside one, None when none is near or the keep-out is off."""
    ko = KEEP_OUT[0]
    if not ko:
        return None
    T, grid = ko[0], ko[1]
    ids = set()
    for gx in range(int(math.floor(cx - reach)), int(math.floor(cx + reach)) + 1):
        for gy in range(int(math.floor(cy - reach)), int(math.floor(cy + reach)) + 1):
            ids.update(grid.get((gx, gy), ()))
    if not ids:
        return None
    best = None
    p = np.array([cx, cy])
    for i in ids:
        a, b, c = T[i]
        d0 = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d0) > 1e-12:
            l1 = ((b[1] - c[1]) * (cx - c[0]) + (c[0] - b[0]) * (cy - c[1])) / d0
            l2 = ((c[1] - a[1]) * (cx - c[0]) + (a[0] - c[0]) * (cy - c[1])) / d0
            if min(l1, l2, 1 - l1 - l2) >= 0:
                return 0.0
        for u, v in ((a, b), (b, c), (c, a)):
            e = v - u
            t = float(np.clip(np.dot(p - u, e) / max(np.dot(e, e), 1e-12), 0, 1))
            d = float(np.linalg.norm(p - (u + t * e)))
            best = d if best is None else min(best, d)
    return best


def set_switch(c):
    ON[0] = bool((c or {}).get("corner_planting_t102", False))
    STATS.clear()
    # T-105 slice 4 (19 Dec): the large island shrubs at Governor's (the Nook island, 59,797-59,840 L, lap 0.40.11 render
    # at 59,815: "still cut like gems") are this module's clipped_shrub at r up to 1.1 m: eight sides of 0.8 m each and
    # a cone crown read as a cut stone from 3-5 m. config/landmarks.yaml `corner_planting_t105_4.large_round` draws a
    # shrub of r >= from_r_m with more sides, a fourth ring and a rounded crown, its outline loosened (lump_m), so it reads
    # as the films' loose rhododendron mound (2023 onboard 1,238.0-1,238.5 s). false = as lap 0.40.15.
    import yaml
    from pathlib import Path
    LARGE[0] = None
    p_ = Path(__file__).resolve().parents[1] / "config/landmarks.yaml"
    if p_.exists():
        lr = ((yaml.safe_load(p_.read_text(encoding="utf-8")) or {}).get("corner_planting_t105_4") or {}).get("large_round") or {}
        if lr.get("enabled", False):
            LARGE[0] = lr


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
    if KEEP_OUT[0]:                     # T-105 slice 4: clear of the race barriers (KEEP_OUT); the draws above are kept
        c0 = P(x, y, z)
        rr = max(sx, sy)
        gap = float(KEEP_OUT[0][2])
        room = keepout_room(float(c0[0]), float(c0[1]), rr + gap + 0.5)
        if room is not None and room < rr + gap:
            share = (room - gap) / rr
            if share < float(KEEP_OUT[0][3]):
                STATS["keepout_dropped"] = STATS.get("keepout_dropped", 0) + 1
                return
            sx, sy = sx * share, sy * share
            STATS["keepout_shrunk"] = STATS.get("keepout_shrunk", 0) + 1
    lr = LARGE[0]
    if form is None and lr and max(sx, sy) >= float(lr.get("from_r_m", 0.7)) and \
            (not lr.get("within") or any(math.hypot(x - w_[0], y - w_[1]) <= w_[2] for w_ in lr["within"])):
        # T-105 slice 4: a large shrub as a loose mound (set_switch): `sides` round, six rings on an ellipsoid from the
        # foot to a low rounded top, the outline lumpier. 16 sides: 16 x 5 quads + 16, 176 triangles (40 before).
        # ESTIMATED shape.
        bel = float(np.clip(old[:, 2].mean() * 0.78, 0.33, 0.43))
        form = {"sides": int(lr.get("sides", 16)),
                "rings": [(0.84, None), (0.98, bel * 0.55), (1.0, bel), (0.93, 0.62), (0.76, 0.80), (0.45, 0.94)],
                "shade": [0.62, 0.84, 0.94, 1.0, 1.04, 1.07], "lump": float(lr.get("lump", 0.10))}
        STATS["large_round"] = STATS.get("large_round", 0) + 1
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
    p3 = it.get("pad3") or {}
    s4 = it.get("slice4") or {}
    if p3.get("enabled", False) and s4.get("enabled", False):
        # T-105 slice 4: the block against the pillar where the films have it (the road lane's island clearing keeps its
        # looks since T-071's fourth part), the stub between drum and block following it. false = as lap 0.40.15
        p3 = dict(p3, at=s4["pad_at"], heading_deg=float(s4.get("pad_heading_deg", p3.get("heading_deg", 0.0))))
        if s4.get("stub_from") and it.get("stub"):
            it = dict(it, stub=dict(it["stub"], **{"from": s4["stub_from"], "to": s4["stub_to"],
                                                    "height_m": s4.get("stub_height_m", it["stub"].get("height_m"))}))
        STATS["nose_slice4"] = 1
    if p3.get("enabled", False):            # T-105 slice 3: the block nearer the pillar, softer, printed, and the stub
        pd = p3
        st_ = it.get("stub") or {}
        if st_.get("enabled", False) and float(np.min((sc.pe - float(st_["from"][0])) ** 2 + (sc.pn - float(st_["from"][1])) ** 2)) <= 60.0 ** 2:
            _wall_stub(sc, lay, surface, P, st_)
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
            STATS["nose_pad_at"] = (round(float(e), 2), round(float(n), 2))
            if pd is p3:
                _soft_block(lay, P, pd.get("look", "board_blue"), e, n, z - 0.05, L, D, H + 0.05, hd, float(pd.get("round_m", 0.12)))
                if pd.get("print"):
                    _block_print(lay, P, e, n, z, L, D, hd, pd["print"])
            else:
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


def _soft_block(lay, P, look, x, y, z, L, D, H, hd, r):
    """A padded race block (T-105 slice 3, Governor's: SEEN 2023 onboard 1,241.8 s, a big blue cover over a padded core,
    its top edges rolled): upright faces to H - r, then the cover rolls over the top in three steps of a quarter round of
    radius r, lit smooth over the roll (per-corner normals), uv 0-1 over each long face as the boards (board print
    material). Ends closed the same way. About 44 triangles."""
    c, s = math.cos(hd), math.sin(hd)
    ax, ay = np.array([c, s]), np.array([-s, c])
    m = lay.mesh("RaceDay", look, x, y)
    ang = [0.0, math.pi / 6, math.pi / 3, math.pi / 2]
    # the section across the block (offset across, height, normal across, normal up), from one face over the top to the other
    sec = []
    for sg in (-1.0, 1.0):
        pts_ = [(sg * D / 2, 0.0, sg, 0.0), (sg * D / 2, H - r, sg, 0.0)]
        for a in ang[1:]:
            pts_.append((sg * (D / 2 - r + r * math.cos(a)), H - r + r * math.sin(a), sg * math.cos(a), math.sin(a)))
        sec.append(pts_ if sg < 0 else pts_[::-1])
    prof = sec[0] + sec[1]                    # -face foot ... -top edge, +top edge ... +face foot
    hl = L / 2 - r * 0.5
    for k in range(len(prof) - 1):
        (u0, h0, nu0, nz0), (u1, h1, nu1, nz1) = prof[k], prof[k + 1]
        if abs(u0 - u1) < 1e-9 and abs(h0 - h1) < 1e-9:
            continue
        p0 = [np.array([x, y]) + ax * a_ + ay * u0 for a_ in (-hl, hl)]
        p1 = [np.array([x, y]) + ax * a_ + ay * u1 for a_ in (-hl, hl)]
        n0 = np.array([*(ay * nu0), nz0])
        n1 = np.array([*(ay * nu1), nz1])
        v0, v1 = min(h0 / H, 1.0), min(h1 / H, 1.0)
        m.face([P(*p0[0], z + h0), P(*p0[1], z + h0), P(*p1[1], z + h1), P(*p1[0], z + h1)],
               (n0 + n1) / 2, uv=[(0, v0), (1, v0), (1, v1), (0, v1)], vn=[n0, n0, n1, n1])
    for sg in (-1.0, 1.0):                     # the two ends: a fan over the section, pushed out at the middle a little
        q = [np.array([x, y]) + ax * sg * hl + ay * u_ for u_, _, _, _ in prof]
        zz = [z + h_ for _, h_, _, _ in prof]
        cen = np.array([x, y]) + ax * sg * (hl + r * 0.5)
        zc = z + H * 0.5
        nrm = np.array([*(ax * sg), 0.0])
        for k in range(len(prof) - 1):
            if np.allclose(q[k], q[k + 1]) and abs(zz[k] - zz[k + 1]) < 1e-9:
                continue
            m.face([P(*q[k], zz[k]), P(*q[k + 1], zz[k + 1]), P(*cen, zc)], nrm, uv=[(0, 0.5), (0.2, 0.5), (0.1, 0.5)])


def _block_print(lay, P, x, y, z, L, D, hd, pr):
    """The sponsor's mark on the block's face toward the riders as our own lettering (real branding along the course,
    Chris 13 Dec 2026): a white oval ring and the name in block capitals inside it, on the face whose outward normal is
    the block's -across direction (heading hd + 90 deg: the face drawn first). pr: {text, h_m, z_m, oval: [a, b, w], ink}.
    SEEN 2023 onboard 1,241.8 s: the white oval with Arai in it, on the blue cover, facing the riders. ESTIMATED: sizes."""
    import landmark_models as lmm
    c, s = math.cos(hd), math.sin(hd)
    ax, ay = np.array([c, s]), np.array([-s, c])
    out = -ay                                   # the face toward the riders
    along = np.array([-out[1], out[0]])          # left to right for a viewer facing that face
    if float(np.dot(along, ax)) < 0:
        along = -along
    mid = np.array([x, y]) + out * (D / 2)
    ink = str(pr.get("ink", "score_white"))
    zc = z + float(pr.get("z_m", 0.62))
    a_, b_, w_ = (float(v) for v in pr.get("oval", [0.75, 0.38, 0.06]))
    n_seg = 28
    for k in range(n_seg):                       # the oval ring, quads standing 1.5 cm off the face
        t0, t1 = 2 * math.pi * k / n_seg, 2 * math.pi * (k + 1) / n_seg
        pts = []
        for t_, rr in ((t0, 1.0), (t1, 1.0), (t1, 0.0), (t0, 0.0)):
            ea, eb = a_ - w_ * rr, b_ - w_ * rr
            q = mid + out * 0.015 + along * (ea * math.cos(t_))
            pts.append(P(*q, zc + eb * math.sin(t_)))
        lay.look("RaceDay", ink, x, y, pts, np.array([*out, 0.0]), corners=False)
    h_ = float(pr.get("h_m", 0.28))
    lmm.letters(lay, mid, mid, along, out, zc - h_ / 2, h_, str(pr.get("text", "")), ink, P, kind="RaceDay", off=0.018)


def _wall_stub(sc, lay, surface, P, st):
    """A low rubble wall stub on the ground between two map points (T-105 slice 3, Governor's nose: SEEN 2023 onboard
    1,241.8-1,242.4 s, between the white pillar and the blue block, pale whitewashed rubble, lower than the pillar),
    `height_m` [at from, at to], `thick_m`, in the whitewashed rubble material (wall_mtn_white, uv in metres, v above the
    texture's painted band). Kind Walls (solid). ESTIMATED: every size."""
    a, b = np.array(st["from"], float), np.array(st["to"], float)
    h0, h1 = (float(v) for v in st.get("height_m", [1.0, 0.9]))
    th = float(st.get("thick_m", 0.45))
    u = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    nrm = np.array([-u[1], u[0]])
    L = float(np.linalg.norm(b - a))
    za, zb = (float(v) for v in surface(np.array([a[0], b[0]]), np.array([a[1], b[1]])))
    m = lay.mesh("Walls", "wall_mtn_white", *a)
    V = 2.2
    rnd = 0.06                                  # the top's rounded arris
    for sg in (-1.0, 1.0):
        pa, pb = a + nrm * sg * th / 2, b + nrm * sg * th / 2
        m.face([P(*pa, za - 0.15), P(*pb, zb - 0.15), P(*pb, zb + h1 - rnd), P(*pa, za + h0 - rnd)], np.array([*(nrm * sg), 0.0]),
               uv=[(0, V - 0.15), (L, V - 0.15), (L, V + h1 - rnd), (0, V + h0 - rnd)])
        qa, qb = a + nrm * sg * (th / 2 - rnd), b + nrm * sg * (th / 2 - rnd)
        m.face([P(*pa, za + h0 - rnd), P(*pb, zb + h1 - rnd), P(*qb, zb + h1), P(*qa, za + h0)], np.array([*(nrm * sg * 0.7), 0.7]),
               uv=[(0, V + h0 - rnd), (L, V + h1 - rnd), (L, V + h1), (0, V + h0)])
    qa, qb = a + nrm * (th / 2 - rnd), b + nrm * (th / 2 - rnd)
    ra, rb = a - nrm * (th / 2 - rnd), b - nrm * (th / 2 - rnd)
    m.face([P(*ra, za + h0), P(*rb, zb + h1), P(*qb, zb + h1), P(*qa, za + h0)], np.array([0.0, 0.0, 1.0]),
           uv=[(0, V + 0.6), (L, V + 0.6), (L, V + 0.6 + th), (0, V + 0.6 + th)])
    for p_, zz, hh, sg in ((a, za, h0, -1.0), (b, zb, h1, 1.0)):
        c0, c1 = p_ + nrm * th / 2, p_ - nrm * th / 2
        m.face([P(*c0, zz - 0.15), P(*c1, zz - 0.15), P(*c1, zz + hh), P(*c0, zz + hh)], np.array([*(u * sg), 0.0]),
               uv=[(0, V - 0.15), (th, V - 0.15), (th, V + hh), (0, V + hh)])
    STATS["nose_stub"] = STATS.get("nose_stub", 0) + 1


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
