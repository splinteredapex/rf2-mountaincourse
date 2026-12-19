"""Hedges round 4, first part (T-091, 19 Dec 2026): hedge leaves kept off the edge line, and the seam on a bank's face
hidden under growth.

The review of 0.40.0 (docs/reviews/review-v0.40.0.md section 3) MEASURED hedge tops 0.16-0.27 m over the carriageway's
edge line, 0.7-2.5 m up, at 9,594 R and 32,704-34,324 R (worst 0.27 m at 34,106 R, road 7.3 m): round 3's bush masses
lean overhang_m (0.35 m) toward the road, and a hedge set at the edge (setback 0) then hangs over the tarmac. The
collision is 0.3 m inside the leaves; a car's mirror passing through leaves is the fault. It SAW (`v_59580.png`) the
Nook lane's bank at 59,580 L with a level, ruled seam the length of the view: the bank's steep lower face (fern-rock,
stone or earth) meets the turf above it on one ring of the bank's section, level to within 5 %.

Config: scenery.hedges_r4 (config/course.yaml); each part has its own switch, and `enabled: false` on the block or a
part draws that part as 0.40.1 did.

Parts:
    edge_keep   every hedge vertex (foot, bulge, shoulder, top edge and crown, both faces) that would stand more than
                allow_narrow_m inside the edge line where the road is under narrow_road_m wide (allow_wide_m elsewhere)
                is drawn back toward the verge, along the road's own normal. A soft knee (knee_m), not a hard clamp:
                a point knee_m short of the limit moves not at all, one far over it comes to just short of it, so the
                masses still stand out of the hollows and nothing is planed flat along the edge line. Hedges with room
                in front of them do not move. Vertex positions only.
    bank_seam   a Manx sod bank's steep lower face ends at a ring that wandered 5 % over 10 m: where that face is in
                another material (fern-rock, stone, bare earth) the line read as ruled. The ring is made ragged point by
                point (ragged x the height), and growth from the face's plants (the note's ferns, ivy, bramble, grass)
                hangs over the seam every every_m where the materials meet; bare earth at the foot fades into the turf
                above in vertex colour. Vertex positions and colours, plus cards in the existing Shrubs mesh.

    mouth_cut   (T-098, 19 Dec) a hedge's line is cut where it crosses a side road's or a junction's tarmac (the side
                road pieces, a junction layout's pad, a roundabout landmark's pad) more than beyond_m past the course's
                edge: the hedge stops at the tarmac's edge instead of standing on it. Nearer the course the mouth rows
                (Scenery.junctions, scenery.junction_fixes) already decide where an edge stops, and a film's hedge that
                runs on into a bellmouth stays. Pieces shorter than min_piece_m are dropped. Only lines that are cut
                change (resampled every step_m); every other hedge is drawn as before.
    foot_ground (T-091 third part, 19 Dec) bush_form's foot_fill (every point of the road foot as low as its lowest
                neighbour) took the lowest neighbour's height above the sea, not its drop below its own ground: on a
                slope the foot sank 0.04-0.25 m deeper into the ground than the usual 0.2 m (MEASURED, sections at
                1,800-4,000 m and 36,660 m: the tops unchanged, the third-lowest foot vertex 0.04-0.17 m lower), and the
                film check's height (foot to top) rose across its 0.6 m mark at six banks on lap 0.40.5. Now each point
                takes its neighbours' drop below their own ground. The top is not touched.
    foot_clear  (T-091 third part) on a hedge over its bank, a road-foot (or low bulge) point that stood inside the
                bank's section is lifted to the bank's surface at its offset (+ margin_m), in the same plan. The hedge's
                foot hung on masses and not in hollows (hedges_r3.soft_foot), so in a hollow the face ran from a foot
                0.3 m inside the bank up to its bulge in front of it, and the bank's grassed face showed through the
                lower metre of the hedge as a flat grey-green panel (SEEN render 18,500 R, 0.40.5 and section builds;
                MEASURED 18,504 R: foot 0.20 m up at 5.49 m, the bank's face there 0.5 m up).

SEEN: the review's measurements and renders; the 2023 onboard at 59,580 m (1,231.0 s: the bank under ferns and shrubs,
no line). ESTIMATED: every size and rate here.
"""
import numpy as np

DEFAULTS = {
    "enabled": True,
    "edge_keep": {"enabled": True, "narrow_road_m": 7.5, "allow_narrow_m": 0.1, "allow_wide_m": 0.0, "knee_m": 0.12,
                  "max_pull_m": 0.6},
    "bank_seam": {"enabled": True, "ragged": 0.12, "every_m": [0.7, 1.6], "size": 0.8, "lift": 0.06},
    "mouth_cut": {"enabled": True, "beyond_m": 4.0, "step_m": 0.5, "min_piece_m": 1.0},
    # T-091 third part: off unless the config turns them on (false = as 0.40.8)
    "foot_ground": {"enabled": False},
    "foot_clear": {"enabled": False, "margin_m": 0.04},
}


def settings(c):
    """scenery.hedges_r4 over DEFAULTS, or None when the block is off."""
    v = (c or {}).get("hedges_r4")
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


def allowed(width, p):
    """How far inside the edge line a hedge vertex may stand (m), per point: allow_narrow_m where the road is under
    narrow_road_m wide, allow_wide_m elsewhere."""
    width = np.asarray(width, float)
    return np.where(width < float(p["narrow_road_m"]), float(p["allow_narrow_m"]), float(p["allow_wide_m"]))


def kept(inside, width, p):
    """Each point's distance inside the edge line after edge_keep (m; > 0 over the road).

    A soft knee: up to (allow - knee_m) a point keeps its place; past it the distance approaches the allowance and
    never reaches it, monotonic (a point further out stays further out), continuous with slope 1 at the knee."""
    inside = np.asarray(inside, float)
    allow = allowed(np.broadcast_to(np.asarray(width, float), inside.shape), p)
    k = max(float(p["knee_m"]), 1e-3)
    x0 = allow - k
    out = inside.copy()
    m = inside > x0
    out[m] = allow[m] - k * np.exp(-(inside[m] - x0[m]) / k)
    return out


def pull(inside, width, p):
    """How far to move each point back from the road (m, >= 0), held to max_pull_m (a hedge standing on the road
    is a layout fault for tools/walls_on_pad.py, not something to hide here)."""
    inside = np.asarray(inside, float)
    return np.clip(inside - kept(inside, width, p), 0.0, float(p["max_pull_m"]))


def keep_points(pts, station_offset, half, tn, te, p, rounds=2):
    """pts (n x 2, east north) drawn back so that none stands more than the allowance inside the edge line.

    station_offset(e, n) -> (index, signed offset, along); half, tn, te: the road's half-width and unit tangent per
    centreline index. Moves along the road's normal at each point's nearest station, away from the centre line; a
    second round settles points on a bend. Returns (new points, the largest move in metres)."""
    q = np.array(pts, float)
    if not len(q):
        return q, 0.0
    moved = np.zeros(len(q))
    for _ in range(rounds):
        i, o, _a = station_offset(q[:, 0], q[:, 1])
        hw = np.asarray(half, float)[i]
        dl = pull(hw - np.abs(o), 2.0 * hw, p)
        dl = np.minimum(dl, float(p["max_pull_m"]) - moved)
        if not (dl > 1e-6).any():
            break
        sg = np.where(o >= 0, 1.0, -1.0)
        nrm = np.c_[-np.asarray(tn, float)[i], np.asarray(te, float)[i]]
        q = q + (sg * dl)[:, None] * nrm
        moved += dl
    return q, float(moved.max())


def seam_rows(ring, seed_rng, p, lo=0.12, hi=None):
    """The top of a bank's steep lower face (share of the height per point) made ragged: +- ragged per point, held
    between lo and hi (the next ring less 0.1)."""
    ring = np.asarray(ring, float)
    r = ring + float(p["ragged"]) * seed_rng.uniform(-1.0, 1.0, len(ring))
    top = (np.asarray(hi, float) - 0.1) if hi is not None else np.full(len(ring), 0.9)
    return np.clip(r, lo, np.maximum(top, lo))


def cut_pieces(d, on_tarmac, past_edge, p):
    """mouth_cut: the hedge line d (n x 2+, east north ...) cut where it stands on side-road or junction tarmac more than
    beyond_m past the course's edge. on_tarmac(e, n) -> bool per point; past_edge(e, n) -> metres past the course's edge
    line per point. Returns None when nothing is cut (draw d as it is), else the list of pieces (each n x 2, at least
    two points and min_piece_m long; possibly empty)."""
    d = np.asarray(d, float)
    if len(d) < 2:
        return None
    xy = d[:, :2]
    seg = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    cum = np.r_[0.0, np.cumsum(seg)]
    if cum[-1] <= 1e-6:
        return None
    n = max(int(np.ceil(cum[-1] / max(float(p["step_m"]), 0.05))), 1) + 1
    s = np.unique(np.r_[np.linspace(0.0, cum[-1], n), cum])
    q = np.c_[np.interp(s, cum, xy[:, 0]), np.interp(s, cum, xy[:, 1])]
    bad = np.asarray(on_tarmac(q[:, 0], q[:, 1]), bool) & (np.asarray(past_edge(q[:, 0], q[:, 1]), float) > float(p["beyond_m"]))
    if not bad.any():
        return None
    out = []
    keep = np.flatnonzero(~bad)
    if len(keep):
        for run in np.split(keep, np.flatnonzero(np.diff(keep) > 1) + 1):
            if len(run) >= 2 and s[run[-1]] - s[run[0]] >= float(p["min_piece_m"]):
                out.append(q[run])
    return out


def bank_floor(foot_xy, prof, margin=0.04):
    """Lowest height (m above the sea) each road-foot point of a hedge over its bank may stand at: the bank's surface at
    the point's offset across the bank, + margin; -inf where the point stands beyond the bank's toe (on the verge).
    prof: (d (m x 2) the bank's line, out (m x 2) unit vectors toward the road, offs (k x m) metres out from the line of
    each ring of the road side, toe first (decreasing), hz (k x m) their heights above the sea, the toe at its ground)."""
    foot_xy = np.asarray(foot_xy, float)
    dB, outB, offs, hz = (np.asarray(a, float) for a in prof)
    out = np.full(len(foot_xy), -np.inf)
    if not len(dB):
        return out
    i = np.argmin(((foot_xy[:, None, :] - dB[None, :, :]) ** 2).sum(-1), axis=1)
    off = np.einsum("ij,ij->i", foot_xy - dB[i], outB[i])
    for q in range(len(foot_xy)):
        o_, h_ = offs[:, i[q]], hz[:, i[q]]
        if off[q] >= o_[0]:
            continue                                   # in front of the bank's toe: on the verge
        oo, hh = o_[::-1], h_[::-1]                     # increasing offsets for np.interp
        out[q] = float(np.interp(off[q], oo, hh)) + margin
    return out
