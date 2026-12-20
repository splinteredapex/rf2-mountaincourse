"""Timber fences and small edges as the films show them (T-122, 20 Dec 2026, edge lane).

Briefs from photo textures round 4 (docs/photo-textures.md "Round 4", "Briefs for other lanes") and T-117
(docs/landmarks/bishopscourt.md, docs/landmarks/bray-hill-filling-station.md). Each part has its own switch in
scenery.fences_t122 (config/course.yaml, the block at the end of `scenery:`); `enabled: false` on the block or a part
draws that part as lap 0.40.20 did, byte for byte.

Parts:
    grey_fence     close-board fences the survey notes call grey, weathered, silver or pale (survey `fence_timber` rows;
                   a top flag "Y") are drawn in `material` (fence_grey: the same board tile as `fence`, in the films'
                   silver-grey), as the "D" flag routes dark ones to bld_timber. A fix entry may set "Y" itself.
    stained_fence  a fix entry's top "E": the close-board drawn in `material` (fence_stained, red-brown).
    shape          fix entries (survey_edge_fixes form) for the fences whose shape the films show other than the rows
                   drew: their height ("@h@"), set-back, and the top flags "C" (a white capping rail along the top) and
                   "F" (a concrete gravel board at the foot). The rail and board are thin boxes along the fence, three
                   faces each (road face, top, back): 6 triangles per 2 m piece each.
    rail_grey      post-and-rail fences (top "rp") drawn in `look` (a grey atlas look) in place of pole_wood where the
                   row's note says grey or weathered, or the place is listed in `places` (lap stations, side).
    bray_wall      fix entries: the low brick wall at the Bray Hill filling station's kerb in place of the stone wall.
    post_box       the map's post box at Bishopscourt (25,205 L, on the lawn behind the wall) drawn at `at_m` in the
                   road face of a capped pier at the wall's head, `up_m` up, as a wall box (no pillar).

SEEN and ESTIMATED: in the config's comments and docs/fences.md "T-122".
"""
import numpy as np

DEFAULTS = {
    "enabled": True,
    "grey_fence": {"enabled": False, "material": "fence_grey", "match": r"\b(grey|gray|silver|silvery|weathered|pale)\b"},
    "stained_fence": {"enabled": False, "material": "fence_stained"},
    "shape": {"enabled": False, "fixes": [], "cap_h_m": 0.05, "cap_over_m": 0.04, "cap_look": "frame_white",
              "board_h_m": 0.25, "board_over_m": 0.03, "board_look": "concrete"},
    "rail_grey": {"enabled": False, "look": "steel_grey", "match": r"\b(grey|gray|silver|silvery|weathered)\b", "places": []},
    "bray_wall": {"enabled": False, "fixes": []},
    "post_box": {"enabled": False, "side": "L", "from_m": 25195.0, "to_m": 25215.0, "at_m": 25194.0,
                 "up_m": 0.5},
}


def settings(c):
    """scenery.fences_t122 over DEFAULTS, or None when the block is off or missing."""
    v = (c or {}).get("fences_t122")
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


def edge_fixes(c):
    """The survey_edge_fixes-form entries of the parts that are on (shape, bray_wall), in that order: [] when off."""
    out = []
    for name in ("shape", "bray_wall"):
        p = part(c, name)
        if p:
            out.extend(dict(f) for f in (p.get("fixes") or []) if f.get("enabled", True))
    return out


def fence_material(c, mat, top):
    """The close-board's material for a run whose top flags are `top`: fence_grey for "Y", fence_stained for "E"
    (each while its part is on), else `mat` unchanged."""
    if mat != "fence":
        return mat
    if "E" in top:
        p = part(c, "stained_fence")
        if p:
            return p["material"]
    if "Y" in top:
        p = part(c, "grey_fence")
        if p:
            return p["material"]
    return mat


def rail_look(c, look, side, station, note, top):
    """The look of a post-and-rail fence ("rp"): rail_grey's look where the note or top says grey or the place is
    listed; else `look` unchanged. Only pole_wood (the timber rails) is turned grey: white or metal rails stay."""
    import re
    p = part(c, "rail_grey")
    if not p or look != "pole_wood":
        return look
    if "Y" in top or re.search(p["match"], note or "", re.I) or any(
            str(q.get("side")) == side and float(q["from_m"]) <= station <= float(q["to_m"]) for q in p.get("places") or []):
        return p["look"]
    return look


def box_strip(lay, d, zlo, zhi, half_w, look, P, kind="Walls"):
    """A thin box along d (n x 2 plan points) from zlo to zhi (arrays, n): a face each side and the top, per piece
    between consecutive points (6 triangles a piece). Returns the number of triangles."""
    d = np.asarray(d, float)
    zlo = np.asarray(zlo, float)
    zhi = np.asarray(zhi, float)
    tris = 0
    for i in range(len(d) - 1):
        p0, p1 = d[i], d[i + 1]
        t = p1 - p0
        L = float(np.hypot(*t))
        if L < 1e-6:
            continue
        t = t / L
        n = np.array([-t[1], t[0]])
        c = (p0 + p1) / 2
        for o in (n, -n):
            a, b = p0 + o * half_w, p1 + o * half_w
            pts = [P(*a, zlo[i]), P(*b, zlo[i + 1]), P(*b, zhi[i + 1]), P(*a, zhi[i])]
            if o is n:
                pts = pts[::-1]
            lay.look(kind, look, c[0], c[1], pts, np.array([*o, 0.0]))
            tris += 2
        pts = [P(*(p0 - n * half_w), zhi[i]), P(*(p1 - n * half_w), zhi[i + 1]),
               P(*(p1 + n * half_w), zhi[i + 1]), P(*(p0 + n * half_w), zhi[i])]
        lay.look(kind, look, c[0], c[1], pts, np.array([0.0, 0.0, 1.0]))
        tris += 2
    return tris
