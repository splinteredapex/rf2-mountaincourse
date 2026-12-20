"""T-013 round 2 (20 Dec 2026): the shapes of the Mountain's cut banks and three known faults.

Config: scenery.banks_r2 (config/course.yaml), first built in lap 0.40.20. Each part has its own switch; the block or a
part off (or missing) draws that part as lap 0.40.19 did, byte for byte.

Parts:
    end_taper        the ends of a merged cut-slope strip (scenery._cut_slopes_merged). The height ran out over 8 m to
                     6 % at the end, but every row of the face is lifted to the ground 1 m round it + 0.12 m (over(), so
                     the verge cannot cut through the face), while the face's width (height x 1.33) shrank with the
                     height: at the first station the face was 0.2-0.4 m tall and 0.08 m deep, a sheer end, and over the
                     next 6 m a steep wedge (MEASURED, section build 49.35-49.95 km: the Bungalow bank 49,690 L, foot
                     -0.42, toe -0.01, crest +0.01 against the verge at -0.14 at 6.0-6.1 m out). SEEN (2023 onboard
                     1,027-1,030 s; 2022 car film 2,743-2,746 s): a low grass bank rising gently out of the verge.
                     Now the height runs out over length_m to `floor`, and the lift and the ground-hugging excess fade
                     with the same factor, so the strip's end lies on the ground. ESTIMATED: length_m.
    face_shape       a Mountain cut slope's face (moor) read as a smooth even slab once T-114 gave it a grass photograph
                     (sheets 44,800 L, 54,200 L). SEEN (2023 onboard 937.7 s at 44,800, 1,116.7 s at 54,200; 2022 car film
                     2,516 s, 2,944 s): a broken top edge with long grass over it, tussocks and bilberry lumps standing out
                     of the face. Now the crest row wanders in height (crest_z x the height) and in plan (crest_out x the
                     face's depth) station by station; the face's own toe and brow rows swell in and out by up to
                     swell_m along the face's normal (two wanders, swell_scale_m and half of it), so the face undulates
                     with no new vertex and no edge (smooth shared normals). The first try put free-standing lumps on
                     the face and top: within 3-10 m of the eye they showed faceted edges and planes (coordinator, sheet
                     54,200 L), worse than the plain face. Lumps stay in the code as low wide turf humps (height under
                     width / flat, `sides` sides, normals blended), but both rates are 0 by default: on the top they are
                     hidden from the road by the crest, and on the face no shape that few triangles allow reads as turf
                     near the eye. No plant cards: Chris's T-076 (18 Dec) took plant clumps off the Mountain.
                     ESTIMATED: every size and rate.
    outcrop_blocks   a rock cutting's outcrops (cuttings.py) were one band of rock from the foot to a toe row, a flat grey
                     slab with a level top at Kate's 53,720 L (lap 0.40.4). SEEN (2023 onboard 1,105.8-1,107.4 s; 2022
                     car film 2,919.5-2,923.4 s): grey rock breaking through the heather in blocks. Now angular blocks
                     stand out of the band, their tops above and below the toe row, in `rock`, in a non-solid Spectators
                     object. ESTIMATED: sizes and spacing.
    hedge_bank_clear a sod bank under a shaped hedge (hedges_r4 lower_face) showed bare triangles of turf through the
                     hedge's lower face (Kerrowmoar 33,280-33,350 R): the hedge's face is drawn IN from its old line by up
                     to relief_m + hole_in_m (0.30 m) but its old line stands only just in front of the bank's face (the
                     hedge's foot_clear), so the bank's rings 1-2 (0.45 and 0.80 of its height) poked through
                     (MEASURED, section build 33.15-33.65 km at 33,300 R: bank ring 2 at 4.03 m out and 0.70 m up, the
                     hedge's face at 4.04 m). Now, under a hedge that gets the lower face, the bank's road-face rings 1-3
                     are drawn set_back_m further back; the hedge reads the bank's old section (it stands where it did).
                     The bank is hidden by the hedge there. ESTIMATED: set_back_m.
    fence_ends       a post-and-wire fence (scenery._wall, material fence_wire) is a cut-out board whose posts are in the
                     texture, one in the middle of each post_m of u. With u in metres from the run's start, the first and
                     last posts stood half a bay in from the ends, so the wires ran on past them into the air, and the far
                     face (u read back from the other end) put its posts elsewhere unless the run was a whole number of
                     bays: a doubled post in every bay (coordinator, sheet 49,680 L: wires about 2 m past the first pair
                     of posts). Now u is stretched to a whole number of bays and offset by half a bay less half a post
                     (post_w_m): a whole post at each end of every run, the two faces' posts on the same spots.
                     Lap-wide, every wire fence. No new triangle.
                     ESTIMATED: post_m (the texture's own bay, pipeline/textures.py wire_fence).
"""
from __future__ import annotations

import numpy as np

import verdure

DEFAULTS = {
    "enabled": True,
    "end_taper": {"enabled": True, "length_m": 15.0, "floor": 0.0},
    "face_shape": {"enabled": True, "crest_z": 0.10, "crest_out": 0.12, "crest_scale_m": 3.5, "jitter": 0.35,
                   "swell_m": 0.12, "swell_scale_m": 6.0,
                   "face_per_m2": 0.0, "top_per_m2": 0.0, "r_m": [0.35, 0.60], "h_m": [0.04, 0.10], "flat": 7.0,
                   "sides": 8, "min_face_m": 0.6},
    "outcrop_blocks": {"enabled": True, "every_m": [0.8, 2.0], "w_m": [0.60, 1.30], "out_m": [0.15, 0.35],
                       "top_rise": [0.0, 0.25], "at": [0.45, 0.95], "sides": 4},
    "hedge_bank_clear": {"enabled": True, "set_back_m": 0.36},
    "fence_ends": {"enabled": True, "post_m": 2.5, "post_w_m": 0.12},
}


def settings(c):
    """scenery.banks_r2, or None when the block is missing or off."""
    s = (c or {}).get("banks_r2")
    if not isinstance(s, dict) or not s.get("enabled", False):
        return None
    return s


def part(c, name):
    """One part's settings over its defaults, or None when it (or the block) is off or missing."""
    s = settings(c)
    if s is None:
        return None
    p = s.get(name)
    if not isinstance(p, dict) or not p.get("enabled", False):
        return None
    return {**DEFAULTS[name], **p}


def smooth01(t):
    t = np.clip(np.asarray(t, float), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def end_factor(n, step, length_m):
    """Per station of a strip of n stations step metres apart: 0 at either end, 1 from length_m in (smoothstep)."""
    a = np.arange(n)
    return smooth01(np.minimum(a, n - 1 - a) * float(step) / max(float(length_m), 1e-6))


def end_height(h, f, floor):
    """The strip's height with its ends run out: h x (floor + (1 - floor) x f)."""
    return np.asarray(h, float) * (float(floor) + (1.0 - float(floor)) * np.asarray(f, float))


def hug(base, over_v, f):
    """A face row's height: its own line (base) lifted toward the ground-hugging height over_v (the ground round it plus
    the lift) only by the share f. f = 1: max(base, over_v), as before; f = 0: base (the strip's end lies on the ground)."""
    base = np.asarray(base, float)
    return base + np.asarray(f, float) * np.maximum(np.asarray(over_v, float) - base, 0.0)


def crest_wander(s, rr, p):
    """Per station: (dz, dout), the crest's rise as a share of the bank's height and its move away from the road as a
    share of the face's depth. A wander over crest_scale_m and a per-station jitter (stations are 2 m apart)."""
    s = np.asarray(s, float)
    if len(s) < 2:
        return np.zeros(len(s)), np.zeros(len(s))
    j = float(p["jitter"])
    n1 = (1.0 - j) * verdure.wander(s, rr, float(p["crest_scale_m"]), 1.0) + j * rr.uniform(-1.0, 1.0, len(s))
    n2 = (1.0 - j) * verdure.wander(s, rr, float(p["crest_scale_m"]) * 1.6, 1.0) + j * rr.uniform(-1.0, 1.0, len(s))
    return float(p["crest_z"]) * n1, float(p["crest_out"]) * n2


def face_swell(s, rr, p):
    """Per station: (toe, brow), how far the face's toe and brow rows move out along the face's normal (m): two wanders,
    swell_scale_m and half of it, the brow's its own; about +-swell_m. No vertex is added."""
    s = np.asarray(s, float)
    if len(s) < 2:
        return np.zeros(len(s)), np.zeros(len(s))
    a_ = float(p["swell_m"])
    L_ = float(p["swell_scale_m"])
    toe = 0.65 * verdure.wander(s, rr, L_, a_) + 0.35 * verdure.wander(s, rr, 0.5 * L_, a_)
    brow = 0.65 * verdure.wander(s, rr, L_ * 1.3, a_) + 0.35 * verdure.wander(s, rr, 0.55 * L_, a_)
    return toe, brow


def fence_u(s, post_m, post_w_m):
    """fence_ends: u along a wire fence board from metres along it (s, from 0), so that a whole post (the texture has one
    in the middle of each post_m of u, post_w_m wide) stands at each end and the far face, which reads u back from the
    other end (u[0] + u[-1] - u), has its posts on the same spots: a whole number of bays, offset half a bay less half
    a post."""
    s = np.asarray(s, float)
    e_ = 0.5 * float(post_w_m)
    n_ = max(1, int(round(float(s[-1]) / float(post_m))))
    return 0.5 * post_m - e_ + s * ((n_ * post_m + 2 * e_) / float(s[-1]))


def lump(mesh, P, c, t, u, n, r, h, rr, sides=5, angular=False, uv0=(0.0, 0.0), rise=0.0):
    """One low lump standing out of a sloping surface: a base ring of `sides` points round c in the plane (t along, u up
    the slope), sunk 4 cm into it; a middle ring raised and drawn in; an apex h out along n (the surface's outward
    normal). angular: a rock block (a fuller middle ring, a flatter top, more jitter). rise: the top lifted up the
    slope by this many metres (a block standing above the band it grows from). UVs in metres in the (t, u) plane from
    uv0. Returns the triangles drawn."""
    c, t, u, n = (np.asarray(v_, float) for v_ in (c, t, u, n))
    a0 = rr.uniform(0, 2 * np.pi)
    ang = a0 + np.arange(sides) * 2 * np.pi / sides + rr.uniform(-0.25, 0.25, sides) * (2 * np.pi / sides)
    rj = r * rr.uniform(0.8, 1.15, sides) if angular else r * rr.uniform(0.7, 1.2, sides)      # lumpy, not a hexagon
    base = [c + rj[k] * (np.cos(ang[k]) * t + 0.85 * np.sin(ang[k]) * u) - 0.04 * n for k in range(sides)]
    mid_r, mid_h = (0.82, 0.88) if angular else (0.68, 0.62)
    hang = -0.15 * r * u if not angular else rise * u
    mid = [c + mid_r * rj[k] * (np.cos(ang[k]) * t + 0.85 * np.sin(ang[k]) * u) + mid_h * h * n
           + hang * (0.6 if not angular else 1.0) + (rr.uniform(-0.04, 0.04, 3) if angular else 0.0) for k in range(sides)]
    apex = c + h * n + hang + 0.1 * r * rr.uniform(-1, 1) * t
    ctr = c + 0.4 * h * n

    def uv(p_):
        d_ = p_ - c
        return (uv0[0] + float(d_ @ t), uv0[1] + float(d_ @ u))

    if angular:
        vb = vm = va = None                    # a rock block: faceted
    else:
        # a soft lump: shading normals that blend into the face at its foot (the face's own normal), lean out on the
        # middle ring and face out at the top, so it reads as a swelling of the turf, not a box (first try: hay bales)
        def unit(v_):
            return v_ / max(float(np.linalg.norm(v_)), 1e-9)
        vb = [n for _ in range(sides)]
        vm = [unit(n + 0.25 * unit(mid[k] - (c + mid_h * h * n))) for k in range(sides)]
        va = n
    tris = 0
    for k in range(sides):
        q = (k + 1) % sides
        quad = [base[k], base[q], mid[q], mid[k]]
        out = np.mean(quad, axis=0) - ctr
        mesh.face([P(*p_) for p_ in quad], out, uv=[uv(p_) for p_ in quad],
                  vn=None if vb is None else [vb[k], vb[q], vm[q], vm[k]])
        tri = [mid[k], mid[q], apex]
        out = np.mean(tri, axis=0) - ctr + 0.3 * n
        mesh.face([P(*p_) for p_ in tri], out, uv=[uv(p_) for p_ in tri],
                  vn=None if vm is None else [vm[k], vm[q], va])
        tris += 3
    return tris


def lump_sites(sa, face_len, top_len, rr, p):
    """Where the lumps stand on one strip: arrays (at, q) with at metres along the strip (sa: cumulative metres per
    station) and q the place across, 0-1 up the face (foot to crest) or 1-2 over the top (crest to shoulder).
    Poisson numbers from face_per_m2 and top_per_m2 over the strip's own face and top area (face_len, top_len: metres
    across per station). Faces under min_face_m (the run-out ends) take none."""
    sa = np.asarray(sa, float)
    if len(sa) < 2 or sa[-1] <= 0:
        return np.zeros(0), np.zeros(0)
    fl = np.asarray(face_len, float)
    tl = np.asarray(top_len, float)
    fl = np.where(fl >= float(p["min_face_m"]), fl, 0.0)
    tl = np.where(fl > 0, tl, 0.0)
    ds = np.diff(sa)
    af = float(np.sum(ds * (fl[:-1] + fl[1:]) / 2))
    at_ = float(np.sum(ds * (tl[:-1] + tl[1:]) / 2))
    nf = int(rr.poisson(af * float(p["face_per_m2"]))) if float(p["face_per_m2"]) > 0 else 0
    nt = int(rr.poisson(at_ * float(p["top_per_m2"])))
    out_a, out_q = [], []
    for k_, n_, w_ in ((0, nf, fl), (1, nt, tl)):
        if n_ <= 0 or w_.max() <= 0:
            continue
        # placed in proportion to the width there (a run-out end takes none)
        cw = np.r_[0.0, np.cumsum(ds * (w_[:-1] + w_[1:]) / 2)]
        x = rr.uniform(0, cw[-1], n_)
        out_a.append(np.interp(x, cw, sa))
        # clear of the crest (a lump across the convex edge stood out of it as a box, first try at 54,200 L)
        out_q.append(k_ + (rr.uniform(0.18, 0.72, n_) if k_ == 0 else rr.uniform(0.40, 0.80, n_)))
    if not out_a:
        return np.zeros(0), np.zeros(0)
    return np.concatenate(out_a), np.concatenate(out_q)
