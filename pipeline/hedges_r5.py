"""Hedges round 5 (T-091, 20 Dec 2026): four follow-ups the photo-texture and banks sessions left for the hedge's geometry.

Chris after 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". Rounds 4 (bush shapes,
lower face), T-113 (photographic leaves, bush masses in a 128 m macro) and T-013 round 2 (the sod bank set back under a
shaped hedge) left these, each its own switch in scenery.hedges_r5 (config/course.yaml); `enabled: false` on the block
or a part draws that part as lap 0.40.20 did, byte for byte.

Parts:
    spray_tone   the band at 33,300 R (Kerrowmoar): a lighter leafy layer with a scalloped lower edge along tall shaped
                 hedges about two-thirds up. MEASURED (section build 33.1-33.5 km, renders with one cause off at a time,
                 docs/hedges.md "Round 5"): it is not the top fringe strip (that stands on the hedge's centre line,
                 behind the crown: hiding it leaves the band) but the leaning sprays (hedge_edge cards, one per 2 m,
                 from a quarter of the height to the top edge, 0.35 m out): their upper half stands out of the shaped
                 face, which bush_shapes draws in and lowers at every join, and they carried no vertex colour (white)
                 and flat normals tilted to the sky, where the face under them carries the bush tone of its row. Now
                 each spray corner takes the face's own colour at its row (the foot of the spray the bulge's, its middle
                 the shoulder's, its tips the top edge's), times `gain` per row, and a shading normal out of the face
                 turned up by `up` per row, so the sprays read as the face's leaves standing out of it. The tips keep the
                 top edge's light (the brightest row below the crown). Vertex colours and normals only.
    foot_on_bank the hole at the hedge's foot, 33,300-33,320 R. MEASURED (section build 32.6-34.0 km, 33,304 R): the
                 shaped hedge's road foot hung at 0.50 m over the verge at 3.99 m from the centre line, its neighbours
                 2 m either side on the ground (-0.00 m at 3.75 m), so a triangle 2 m wide and 0.5 m tall opened under
                 the face. Cause: hedges_r4.foot_clear lifts a foot point standing over the bank to the bank's surface,
                 read from the bank's section as it was (_bank_prof); banks_r2.hedge_bank_clear then sets the bank's
                 road-face rings back 0.36 m under the hedge, so the surface the foot was lifted to is no longer there
                 (the bank there is 0.02 m up at 3.99 m). Now the profile the foot reads is the set-back one: the foot
                 sits on the bank as drawn. The hedge's plan is not moved. Heights of foot points only.
    clipped_material  clipped garden hedges (those the survey or the films call clipped, hedge_clipped in
                 scenery) of at least `min_run_m` metres draw their body in `material` (hedge_clipped): the same
                 textures and shader as `hedge` but no 128 m bush-mass macro (config/materials.yaml block
                 hedge_clipped_t091), so a garden's clipped face reads even, not as a field hedge's masses. One more
                 object per run that qualifies; geometry, collision (surface `hedge`, config/surfaces.yaml) unchanged.
    conker_tone  the Conker Fields' neat right bank (T-049 round 2, conker_bank_neat_t049): the ivy over the bank keeps
                 its own tint (`ivy_tint`, at least the ivy face's), the bank's stone takes a darker, mossier tint
                 (`stone_tint`) so it reads less as a dressed wall, closer to the 2022 car film's low dark bank.
                 Vertex colours only.

SEEN: the renders named in docs/hedges.md "Round 5"; the 2023 onboard and the 2022 car film at 33,300 R for the look.
ESTIMATED: every number.
"""
import numpy as np

DEFAULTS = {
    "enabled": True,
    "spray_tone": {"enabled": False, "gain": [1.0, 1.0, 1.1], "up": [0.1, 0.2, 0.6], "normals": True},
    "foot_on_bank": {"enabled": False},
    "clipped_material": {"enabled": False, "material": "hedge_clipped", "min_run_m": 20.0},
    "conker_tone": {"enabled": False, "ivy_tint": [1.0, 1.0, 1.0], "stone_tint": [0.6, 0.66, 0.54]},
}


def settings(c):
    """scenery.hedges_r5 over DEFAULTS, or None when the block is off or missing."""
    v = (c or {}).get("hedges_r5")
    if v is None or v is False or (isinstance(v, dict) and not v.get("enabled", True)):
        return None
    v = v if isinstance(v, dict) else {}
    out = dict(DEFAULTS)
    for k, d in DEFAULTS.items():
        if isinstance(d, dict):
            p = v.get(k, {"enabled": False})
            out[k] = {**d, **(p if isinstance(p, dict) else {"enabled": bool(p)})}
    return out


def part(c, name):
    """One part's settings, or None when it (or the block) is off."""
    s = settings(c)
    if s is None:
        return None
    p = s.get(name)
    return p if isinstance(p, dict) and p.get("enabled", False) else None


def set_back_profile(prof, new_offs):
    """foot_on_bank: the bank profile a hedge's foot reads (hedges_r4.bank_floor) with the road-face rings where
    hedge_bank_clear draws them. prof (d, out, offs (4 x m), hz (4 x m)); new_offs (>= 4 x m) the drawn offsets of
    rings 0.. (toe first). The offsets are made non-increasing from the toe up, as the original profile's."""
    d, out, offs, hz = prof
    k = np.asarray(offs).shape[0]
    return (d, out, np.minimum.accumulate(np.asarray(new_offs, float)[:k], axis=0), hz)


def spray_colours(face_rows, p):
    """spray_tone: the colours of the sprays' three rows of corners (foot, middle, tips) from the face's colours at the
    bulge, shoulder and top edge (each n x 3, after the bush tone), times gain per row, clipped to 1 keeping the hue."""
    out = []
    for c, g in zip(face_rows, p["gain"]):
        c = np.asarray(c, float) * float(g)
        out.append(np.clip(c / np.maximum(c.max(axis=1, keepdims=True), 1.0), 0.0, 1.0))
    return out


def spray_normal(out_dir, row, p):
    """spray_tone: a spray corner's shading normal: out of the face (unit, toward its side) turned up by up[row]."""
    v = np.array([float(out_dir[0]), float(out_dir[1]), float(p["up"][row])])
    return v / max(np.linalg.norm(v), 1e-9)
