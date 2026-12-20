"""Hedges round 3 (T-063, 18 Dec 2026): an uncut hedge drawn as bushes, not as a planed, extruded slab.

Chris, after driving 0.39.1 (18 Dec): "Hedges generally look too blocky and underdeveloped, especially Vs road".
His stills of that drive beside the 2022 car film and the 2023 onboard at the same stations (docs/hedges.md "Round 3")
showed, worst first: the road face of an uncut hedge is one surface whose rows (foot, bulge at 0.45 of the height,
shoulder at 0.78, top edge) run level the length of the hedge, so it reads as a wall with horizontal creases; it meets
its bank or verge on one straight, level line; and its top is a smooth line that nothing grows through. The films show
a row of bushes: masses that lean out over the verge with shade under them, hollows between them, the foot lost in
growth, thorn and young trees standing out of the top.

Config: scenery.hedges_r3 (config/course.yaml); each part has its own switch and `enabled: false` on the block or a
part draws that part as round 2 (0.39) did.

Parts:
    bush_face   on the road face of every uncut, film-styled hedge, each survey point is in a bush mass or in a hollow
                (a two-state walk along the hedge: masses span one to three points, 2-6 m; hollows one point). A mass
                leans out toward the road at the shoulder and top edge (overhang_m) and is raised (lift); a hollow is
                pushed in at the bulge, shoulder and top edge (share of the half-width) and dipped (dip). Vertex
                positions only: no new face, no alpha. The hedge's mean height is kept.
    soft_foot   the foot of the road face follows the bushes: in a hollow it is drawn in (the shaded undercut); on a
                mass over a bank (a Manx hedge bank) the leaves hang down over the bank's face toward the verge,
                so the line where the hedge meets its bank wanders instead of running level. Vertex positions only.
    breakers    thorn and bramble bushes standing out of the top of an uncut hedge every every_m (ragged hedges
                every_ragged_m), as a ragged hedge's top bushes already were (hedges_r2 grouped top bushes: cards in
                the existing Shrubs mesh). Paid for by `sprays_on_masses`: the leaf sprays on the face (one 2 m
                card a segment) only where the face is a mass, which the bush_face geometry now carries.

SEEN: Chris's stills of 0.39.1 and the films at the stations in docs/hedges.md "Round 3". ESTIMATED: every size,
share and rate here.
"""
import numpy as np

from styles import rng_for

DEFAULTS = {
    "enabled": True,
    "bush_face": {"enabled": True, "stay_mass": 0.55, "stay_hollow": 0.2, "overhang_m": 0.35, "hollow_in": 0.45,
                  "lift": 0.07, "dip": 0.10, "bulge_out_share": 0.35},
    "soft_foot": {"enabled": True, "undercut": 0.3, "hang_m": 0.55, "hang_out_m": 0.12, "hang_floor": 0.5},
    "breakers": {"enabled": True, "every_m": [12.0, 34.0], "every_ragged_m": [6.0, 18.0], "sprays_on_masses": True},
}


def settings(c):
    """scenery.hedges_r3 over DEFAULTS, or None when the block is off."""
    v = (c or {}).get("hedges_r3")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    v = v if isinstance(v, dict) else {}
    out = dict(DEFAULTS)
    for k, d in DEFAULTS.items():
        if isinstance(d, dict):
            p = v.get(k, d)
            out[k] = {**d, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return out


def part(c, name):
    """One part's settings, or None when it (or the block) is off."""
    s = settings(c)
    if s is None:
        return None
    p = s.get(name)
    return p if isinstance(p, dict) and p.get("enabled", False) else None


def bush_states(n, seed, p):
    """Per survey point a signed weight: > 0 in a bush mass (0.5-1.0), < 0 in a hollow (-0.6 to -1.0).

    A two-state walk: a mass stays a mass with stay_mass, a hollow a hollow with stay_hollow, so masses span one to
    three points (2-6 m at the survey's 2 m) and hollows are mostly single points. Repeatable per hedge (seed)."""
    rng = rng_for(("hedges_r3_bush", *seed))
    out = np.zeros(n)
    mass = bool(rng.random() < 0.6)
    for i in range(n):
        out[i] = rng.uniform(0.5, 1.0) if mass else -rng.uniform(0.6, 1.0)
        stay = float(p["stay_mass"]) if mass else float(p["stay_hollow"])
        if rng.random() >= stay:
            mass = not mass
    return out


def shape(v, nrm, sg_f, h, ends, p):
    """The bush_face offsets: (out_m at the bulge, shoulder and top edge, toward the road; dh, height change a point).

    v: bush_states; nrm: the half-width vectors (|nrm| = half-width); sg_f: +1 when the +nrm face looks at the road.
    Outward offsets are metres along the road face's normal (negative = into the hedge). ends (0 at an end, 1 inside)
    fades every offset to nothing at the hedge's ends."""
    hw = np.linalg.norm(nrm, axis=1)
    k = np.ones(len(v)) if ends is None else np.clip(np.asarray(ends, float), 0.0, 1.0)
    pos, neg = np.clip(v, 0, None) * k, np.clip(-v, 0, None) * k
    oh, hin = float(p["overhang_m"]), float(p["hollow_in"])
    out_top = oh * pos - 0.6 * hin * hw * neg
    out_sh = oh * pos - hin * hw * neg
    out_bu = float(p["bulge_out_share"]) * oh * pos - hin * hw * neg
    dh = h * (float(p["lift"]) * pos - float(p["dip"]) * neg)
    if len(dh) > 2:
        dh = dh - dh.mean() * k                 # keep the hedge's mean height (the class or film height)
    return out_bu, out_sh, out_top, dh


def foot(v, nrm, base, over_bank, ends, p):
    """The soft_foot offsets of the road face's foot: (out_m toward the road, dz_m), a point each.

    In a hollow the foot is drawn in by undercut x the half-width. On a mass of a hedge over its bank (base > 0: the
    hedge starts part way up the bank) the foot hangs down by up to hang_m (never below the bank's foot) and out by
    hang_out_m past the bank's shoulder, so the leaves fall over the bank's face."""
    hw = np.linalg.norm(nrm, axis=1)
    k = np.ones(len(v)) if ends is None else np.clip(np.asarray(ends, float), 0.0, 1.0)
    pos, neg = np.clip(v, 0, None) * k, np.clip(-v, 0, None) * k
    out = -float(p["undercut"]) * hw * neg
    dz = np.zeros(len(v))
    if over_bank and base > 0.05:
        drop = min(float(p["hang_m"]), base - 0.05)
        # every point hangs some way (hang_floor), the masses most, smoothed over the neighbours: a hang at single
        # points between level ones showed the bank between them as sharp grass triangles (render 18,470 R, first try)
        sm = np.convolve(np.r_[pos[:1], pos, pos[-1:]], [0.25, 0.5, 0.25], mode="valid") if len(pos) > 1 else pos
        fl = float(p.get("hang_floor", 0.5))
        hang = (fl + (1.0 - fl) * sm) * k
        dz = -drop * hang
        # the bank under the hedge is hw / 0.84 wide at its shoulder (scenery._wall: the hedge is 0.84 of the bank)
        out = out + (hw / 0.84 - hw + float(p["hang_out_m"])) * hang
    return out, dz
