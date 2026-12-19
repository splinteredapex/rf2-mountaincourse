"""The stone walls beside the road, stone by stone along the top (16 Dec 2026; Chris: "the shape is not realistic,
especially the top"). Docs: docs/stone-walls.md. Data: data/wall_tops.csv. Switch: scenery.stone_walls.

Up to 0.35.1 every bare stone wall ended in a sharp tent-shaped ridge over a height that waved by +-19 %, or in one long
smooth slab. No film frame shows either. Read run by run (147 runs, 14.5 km), the tops are of nine kinds:

  rounded  weathered stones and boulders stood side by side across the wall (start straight, Milntown, 41,010 L)
  slate    thin slates on end, tipped, with jagged tops (Kate's Cottage 54,446 R, 40,260 R, Sulby 32,119 R)
  spaced   short uprights about a stone apart on a level top (Braddan 2,079 L, Governor's 60,115 R)
  double   two rows of upright slates with earth and turf between (Lambfell 16,410 L)
  slabs    flat stones laid across, ragged, a little proud of the face (Greeba 9,852 L, Westwood 16,630 L)
  flat     a level dressed or concrete slab coping, proud of the face
  cap      a rounded mortar cap (Sarah's Cottage 15,600 L, the Gooseneck 40,819 L)
  saddle   a thick concrete cap sloped to the road (Signpost 57,629, both sides)
  sod      turf and moss over the top (the Neb at Laurel Bank 13,563 R)

Each kind is drawn in LOD0 only; LOD1 is a plain flat-topped wall of the same height. Every coping stone wears one whole
stone of the dry-stone texture (SLATES, BOULDERS), turned to its long axis, with rounded shading normals, so no new texture and
no new material is needed (made copings wear the pack's concrete, wall_industrial). SEEN: the kind, per run (the csv).
ESTIMATED: every size, and the kind where no run is read.
"""
from __future__ import annotations

import csv
import math
import re

import numpy as np

import verdure
from styles import rng_for

KINDS = ("rounded", "slate", "spaced", "double", "slabs", "flat", "cap", "saddle", "sod")

# one whole stone each of the stone texture's 4 m tile (details.stone with wall_variety), in metres: u0, u1 from the
# tile's left edge, v0, v1 from its top. Read off d_stone (our CC0 scans rock_wall_05 and stacked_stone_wall).
TILE_M = 4.0
OWN_U = 4000.0              # added to the u of every face that carries its own UVs: scenery.write_obj takes it off again and
#                             projects every other face of the wall materials in metres, as before
_PX = 400.0
SLATES = [tuple(v / _PX for v in r) for r in (
    (212, 328, 397, 443), (272, 396, 537, 588), (292, 408, 667, 723), (147, 248, 477, 513), (462, 573, 413, 438),
    (502, 606, 264, 287), (442, 523, 682, 723), (402, 518, 602, 638))]
BOULDERS = [tuple(v / _PX for v in r) for r in (
    (907, 993, 264, 313), (977, 1133, 422, 463), (1062, 1238, 534, 573), (1152, 1248, 274, 313), (1022, 1133, 250, 281),
    (1082, 1150, 147, 188), (947, 1103, 697, 730), (1032, 1163, 600, 638), (1277, 1443, 482, 510), (1347, 1463, 517, 556),
    (1257, 1346, 277, 313), (1212, 1318, 327, 363))]

DEFAULTS = {
    "enabled": True, "file": "data/wall_tops.csv",
    "height_vary": 0.035,          # the top's long wander, share of the height (was 0.19 with the 0.35.1 sines)
    "piece_m": 24.0,               # a wall is drawn in pieces, each in the object where its middle stands
    "max_piece_tris": 5000,        # a piece over this takes longer stones (GMT limit)
    "seen_within_m": 8.0,          # the film runs are read for walls this near the road edge, not for a field wall behind
    "stones_within_m": 30.0,       # a wall running off across a field is plain (flat-topped) beyond this from the road edge
    "made_material": "wall_industrial",   # flat, cap and saddle copings: the pack's concrete (SEEN: pale concrete, mortar)
    "back_caps": False,            # the stones' far faces (only seen from the field)
    "bed_tint": 0.55,              # the bed between the stones: earth in shade
    "tone": [0.74, 0.97],          # each stone's own tone
    "rule": {                      # where no film run is read: the kind by the film note's words, else by these shares
        "rough": {"slabs": 0.5, "rounded": 0.4, "slate": 0.1},
        "rough_mountain": {"slate": 0.4, "rounded": 0.35, "slabs": 0.25},
        "none": {"slabs": 0.40, "flat": 0.20, "cap": 0.15, "sod": 0.15, "rounded": 0.10},
        "mountain_from_m": 39300, "mountain_to_m": 56500},
    # along: length along the wall; stand: height over the bed; gap; tip: lean along the wall, degrees (a range: a run of
    # stones leans one way by that much; one figure: either way up to it), +-tip_each; proud: beyond the face; round: how
    # far the road face is lit as a pillow (1 = a boulder, 0.3 = a flat-faced slate)
    "rounded": {"along": [0.15, 0.34], "stand": [0.17, 0.30], "gap": [0.0, 0.03], "tip": 9.0, "tip_each": 8.0, "proud": [0.0, 0.05], "round": 0.75},
    "slate":   {"along": [0.05, 0.13], "stand": [0.17, 0.33], "gap": [0.0, 0.015], "tip": [14.0, 36.0], "tip_each": 7.0, "proud": [0.0, 0.05], "round": 0.3},
    "spaced":  {"along": [0.12, 0.20], "stand": [0.14, 0.20], "gap": [0.09, 0.17], "tip": 0.0, "tip_each": 4.0, "proud": [-0.03, 0.01], "round": 0.6},
    "double":  {"along": [0.06, 0.14], "stand": [0.18, 0.32], "gap": [0.0, 0.04], "tip": 5.0, "tip_each": 8.0, "proud": [0.0, 0.03], "round": 0.3},
    "slabs":   {"along": [0.30, 0.85], "stand": [0.05, 0.11], "gap": [0.0, 0.01], "proud": [0.0, 0.05], "jitter": 0.015},
    "flat":    {"along": [0.60, 0.95], "stand": 0.09, "proud": 0.04, "tone": [0.70, 0.86]},
    "cap":     {"along": [0.70, 1.10], "stand": 0.15, "lip": 0.05, "proud": 0.05, "tone": [0.62, 0.76]},
    "saddle":  {"along": [0.90, 1.60], "stand": 0.30, "lip": 0.07, "proud": 0.06, "tone": [0.68, 0.82]},
    "sod":     {"stand": 0.14},
}


def settings(c):
    """scenery.stone_walls over DEFAULTS (each part's dict over its default)."""
    v = c.get("stone_walls")
    v = {"enabled": False} if v is False else v if isinstance(v, dict) else {}
    return {k: ({**d, **(v.get(k) or {})} if isinstance(d, dict) else v.get(k, d)) for k, d in DEFAULTS.items()}


def rows(path):
    """data/wall_tops.csv as (from, to, side, kind, paint), the shortest run first: where two overlap the short one is
    the closer read."""
    if not path.exists():
        return []
    out = []
    for r in csv.DictReader(path.open(encoding="utf-8")):
        if r["top"] not in KINDS:
            raise ValueError(f"{path.name}: unknown wall top '{r['top']}' at {r['station_from_m']}")
        out.append((float(r["station_from_m"]), float(r["station_to_m"]), r["side"], r["top"], (r.get("paint") or "").strip()))
    return sorted(out, key=lambda r: r[1] - r[0])


def seen_top(table, st, side):
    """(kind, paint) of the film run at this station and side, or None."""
    for a, b, sd, kind, paint in table:
        if a <= st <= b and sd == side:
            return kind, paint
    return None


_TURF = re.compile(r"(grass|turf|sod|fern|moss|vegetation)[a-z ,]*(top|on top)|grass-topped|grassy top|topped with (grass|turf)")
_FLAT = re.compile(r"railing|picket|fence on top|hedge on top|brick coping|slab|concrete[- ]?(capp|cap|cop)|flat[- ](top|cap|coping)")
_SPACED = re.compile(r"(crenell?ated|castellated) (coping|top|capping|cope)")
_EDGE = re.compile(r"\bon[- ]edge\b|\bon[- ]end\b|cock[- ]and[- ]hen|upright stones|vertical stones|stones set upright")
_CAP = re.compile(r"coping|capp|rounded|mortar")
_ROUGH = re.compile(r"rubble|rough|uneven|dry[- ]?stone|dry slate|\bdry\b")


def rule_top(cfg, note, st, seed):
    """(kind, basis) where no run is read: the note's own words, else a share by place. ESTIMATED."""
    n = (note or "").lower()
    ru = cfg["rule"]
    for rx, kind in ((_SPACED, "spaced"), (_EDGE, "slate"), (_TURF, "sod"), (_FLAT, "flat"), (_CAP, "cap")):
        if n and rx.search(n):
            return kind, "note"
    mountain = st is not None and ru["mountain_from_m"] <= st <= ru["mountain_to_m"]
    if mountain or (n and _ROUGH.search(n)):
        share = ru["rough_mountain"] if mountain else ru["rough"]
    else:
        share = ru["none"]
    ks = list(share)
    p = np.asarray([float(share[k]) for k in ks])
    return str(rng_for(("wall_top", *seed)).choice(ks, p=p / p.sum())), "rule"


def top_wander(x, y, vary):
    """The top line's wander as a share of the height: a function of the place alone, so pieces of one wall meet."""
    a = x * 0.83 + y * 0.56
    b = y * 0.83 - x * 0.56
    return 1.0 + vary * (0.6 * np.sin(a / 3.1 + 0.7) * np.cos(b / 4.3) + 0.4 * np.sin((a + b) / 1.3))


# ------------------------------------------------------------------ one stone
def _rect_uv(rect, upright, pts, inset=0.06):
    """UVs (metres) that lay one texture stone over the profile points `pts` (a, b): its long side along the profile's
    long side."""
    u0, u1, v0, v1 = rect
    p = np.asarray(pts, float)
    lo, hi = p.min(axis=0), p.max(axis=0)
    q = (p - lo) / np.maximum(hi - lo, 1e-6) * (1 - 2 * inset) + inset
    s, t = (q[:, 1], q[:, 0]) if upright else (q[:, 0], q[:, 1])
    return [(OWN_U + u0 + (u1 - u0) * a, TILE_M - (v0 + (v1 - v0) * (1 - b))) for a, b in zip(s, t)]


def _profile(kind, along, stand, rr):
    """The stone seen from the road: (a, b) from its foot, left to right over the top."""
    h = along / 2
    j = lambda k: float(rr.uniform(-k, k))        # noqa: E731
    if kind in ("slate", "double"):
        p = rr.uniform(0.2, 0.8) * (1 if rr.random() < 0.5 else -1)      # broken obliquely: where the high corner stands
        lo, hi = float(rr.uniform(0.62, 0.86)), float(rr.uniform(0.84, 0.97))
        a, b = (lo, hi) if p > 0 else (hi, lo)
        return [(-h, 0.0), (-h * (0.97 + j(0.05)), stand * a), (h * p, stand), (h * (0.97 + j(0.05)), stand * b), (h, 0.0)]
    if kind == "spaced":
        return [(-h, 0.0), (-h * 0.97, stand * 0.78), (-h * (0.55 + j(0.12)), stand), (h * (0.55 + j(0.12)), stand * (0.97 + j(0.04))),
                (h * 0.97, stand * 0.76), (h, 0.0)]
    return [(-h * 0.86, 0.0), (-h * (1.0 + j(0.06)), stand * (0.52 + j(0.10))), (-h * (0.52 + j(0.15)), stand * (0.94 + j(0.05))),
            (h * (0.42 + j(0.2)), stand * (0.98 + j(0.06))), (h * (1.0 + j(0.06)), stand * (0.56 + j(0.12))), (h * 0.86, 0.0)]


def _stone(m, P, o, tv, nv, z, prof, front, back, tip, tint, rect, back_cap, rnd=0.75):
    """One stone: the polygon `prof` (along, up) tipped by `tip` (radians), its road face at `front` metres along nv, its
    far side at `back`. The road face is drawn in a little and lit as a pillow, so the stone reads round."""
    c_, s_ = math.cos(tip), math.sin(tip)
    pr = np.asarray(prof, float)
    mid = np.array([0.0, pr[:, 1].max() * 0.45])
    cap = mid + (pr - mid) * np.array([1 - 0.20 * rnd, 1 - 0.13 * rnd])
    cap[0, 1] = cap[-1, 1] = 0.0

    def world(p, off):
        a, b = p[0] * c_ + p[1] * s_, -p[0] * s_ + p[1] * c_
        q = o + tv * a + nv * off
        return P(q[0], q[1], z + b)

    def radial(p, fwd):
        r = p - mid
        r = r / max(np.hypot(*r), 1e-6)
        a, b = r[0] * c_ + r[1] * s_, -r[0] * s_ + r[1] * c_
        v = np.array([tv[0] * a + nv[0] * fwd, tv[1] * a + nv[1] * fwd, b])
        return v / np.linalg.norm(v)
    n = len(pr)
    upright = pr[:, 1].max() > (pr[:, 0].max() - pr[:, 0].min())
    uv = _rect_uv(rect, upright, cap)
    cu = np.mean(uv, axis=0)
    uvb = [tuple(cu + (np.asarray(u) - cu) * 0.55) for u in uv]
    off = [front] * n
    F = [world(cap[k], off[k]) for k in range(n)]
    Fn = [radial(cap[k], 1.0 / max(rnd, 0.05)) for k in range(n)]
    B = [world(pr[k], back) for k in range(n)]
    Bn = [radial(pr[k], 0.0) for k in range(n)]
    face_n = np.array([nv[0], nv[1], 0.15])
    quads = [(0, 1, n - 2, n - 1)] + ([(1, 2, 3, 4)] if n == 6 else [(1, 2, 3)])
    for q in quads:
        m.face([F[k] for k in q], face_n, [uv[k] for k in q], tint=tint, vn=[Fn[k] for k in q])
        if back_cap:
            m.face([B[k] for k in q], -face_n, [uv[k] for k in q], tint=tint)
    for k in range(n - 1):
        out = radial((pr[k] + pr[k + 1]) / 2, 0.2)
        m.face([F[k], F[k + 1], B[k + 1], B[k]], out, [uv[k], uv[k + 1], uvb[k + 1], uvb[k]], tint=tint,
               vn=[Fn[k], Fn[k + 1], Bn[k + 1], Bn[k]])


# ------------------------------------------------------------------ the wall
class _Line:
    """A wall's line: position, outward normal (toward the road), ground and top by metres along it."""

    def __init__(self, s, d, z, h, sg, st0=0.0):
        t = np.gradient(d, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        self.s, self.d, self.z, self.h, self.t = s, d, z, h, t
        # the faces' own UVs: metres along the wall and up it. The metre projection changes axis and origin with each
        # face's direction, so the masonry jumped at every 2 m joint of a bending wall
        self.u = OWN_U + (st0 % 400.0) + s
        self.n = np.c_[-t[:, 1], t[:, 0]] * sg

    def at(self, a):
        f = lambda v: float(np.interp(a, self.s, v))      # noqa: E731
        o = np.array([f(self.d[:, 0]), f(self.d[:, 1])])
        t = np.array([f(self.t[:, 0]), f(self.t[:, 1])])
        n = np.array([f(self.n[:, 0]), f(self.n[:, 1])])
        return o, t / max(np.linalg.norm(t), 1e-9), n / max(np.linalg.norm(n), 1e-9), f(self.z), f(self.h)


def _rate(cfg, kind):
    """Triangles a metre of a kind's coping (for the piece's budget)."""
    k = cfg[kind]
    if kind == "sod":
        return 4.0
    al = float(np.mean(k["along"]))
    if kind in ("flat", "cap", "saddle"):
        return {"flat": 8.0, "cap": 12.0, "saddle": 8.0}[kind] / al
    per = al + float(np.mean(k["gap"]))
    return {"rounded": 14.0, "spaced": 14.0, "slate": 11.0, "double": 22.0, "slabs": 10.0}[kind] / per


def cope_height(cfg, kind, h):
    """How much of a wall `h` metres high its coping takes."""
    st = cfg[kind]["stand"]
    c = float(np.mean(st)) if isinstance(st, (list, tuple)) else float(st)
    return min(c, 0.38 * h)


def draw(sc, lay, kind_, mat, d, z, hk, w, sg, side, stations, P, seed, tint=None, off=None):
    """Draw one wall: LOD0 (body, stones, coping by its kind) and LOD1 (a plain box), in pieces. d: the wall's line; z: the
    ground (and base) under it; hk: its full height at each point, coping included; sg: +1 when the road lies on the
    line's left normal, -1 on its right, 0 unknown; stations: the course station of each point;
    off: metres of each point beyond the road edge (None: beside the road)."""
    cfg = settings(sc.c)
    nd = (sc.c.get("near_detail") or {}).get("walls") or {}
    table = sc.__dict__.get("_wall_tops")
    if table is None:
        table = sc.__dict__["_wall_tops"] = rows(getattr(sc, "work", sc.root) / cfg["file"])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
    if s[-1] < 0.3:
        return
    step = float(nd.get("step_m", 2.0))
    si = np.unique(np.r_[np.linspace(0, s[-1], max(2, int(np.ceil(s[-1] / step)) + 1)), s])
    si = si[np.r_[True, np.diff(si) > 0.05]]
    ip = lambda a: np.interp(si, s, a)            # noqa: E731
    ln = _Line(si, np.c_[ip(d[:, 0]), ip(d[:, 1])], ip(z), ip(hk), sg or 1.0, float(np.min(stations)))
    sts = ip(np.asarray(stations, float))
    of = np.zeros(len(si)) if off is None else ip(np.asarray(off, float))
    note = getattr(sc, "_edge_note", None)
    if getattr(sc, "_level_top", False):
        note = note or "mortar coping"
    rule = None
    kinds = []
    for k in range(len(si) - 1):
        o_k = (of[k] + of[k + 1]) / 2
        if o_k > float(cfg["stones_within_m"]):
            kinds.append(("plain", "", "far"))
            continue
        got = seen_top(table, (sts[k] + sts[k + 1]) / 2, side) if o_k <= float(cfg["seen_within_m"]) else None
        if got is None:
            rule = rule or rule_top(cfg, note, float(np.median(sts)), seed)
            kinds.append((rule[0], "", rule[1]))
        else:
            kinds.append((*got, "seen"))
    a = 0
    while a < len(kinds):
        b = a + 1
        while b < len(kinds) and kinds[b] == kinds[a] and si[b + 1] - si[a] <= float(cfg["piece_m"]):
            b += 1
        _piece(sc, lay, cfg, nd, kind_, mat, ln, a, b, w, sg, kinds[a], P, (*seed, a), tint)
        a = b


def _piece(sc, lay, cfg, nd, kind_, mat, ln, a, b, w, sg, what, P, seed, tint):
    kind, paint, basis = what
    L = float(ln.s[b] - ln.s[a])
    st = sc.stats
    if kind == "plain":
        mid = ln.d[(a + b) // 2]
        lay.reserve(kind_, mat, *mid, (b - a) * 6 + 10)
        q = lay.mesh(kind_, mat, *mid)                           # not marked near: scenery._lod_fill copies it into LOD1
        if tint is not None:
            from scenery import _Tinted
            q = _Tinted(q, tint)
        _far(q, None, ln, a, b, w, nd, P)
        st["stone_wall_plain_far_m"] = round(st.get("stone_wall_plain_far_m", 0) + L, 1)
        return
    rr = rng_for(("stone_wall", *seed))
    mid = ln.d[(a + b) // 2]
    k_al = max(1.0, _rate(cfg, kind) * L / float(cfg["max_piece_tris"]))
    body_tris = (b - a) * 12 + 12
    est = int(_rate(cfg, kind) * L / k_al + body_tris) + 40
    est += 1500                          # room for the contact pass, which cuts the faces near the ground (GMT limit 20,000)
    lay.reserve(kind_, mat, *mid, est)
    m = lay.mesh(kind_, mat, *mid)
    far = lay.mesh(kind_, mat, *mid, lod=1)
    made = str(cfg["made_material"]) if kind in ("flat", "cap", "saddle") and tint is None else None
    own = "wall_white" if paint else made                        # the coping's material where it is not the wall's
    if own:
        lay.reserve(kind_, own, *mid, est - body_tris)
    stone = lay.mesh(kind_, own, *mid) if own else m
    turf = lay.mesh(kind_, "grass_verge", *mid) if kind in ("sod", "double") else None
    turf1 = lay.mesh(kind_, "grass_verge", *mid, lod=1) if kind == "sod" else None
    near = [x for x in {id(m): m, id(stone): stone, id(turf): turf}.values() if x is not None]
    for x in near:
        x.mark_near = True
    if tint is not None:                                         # a painted wall (BLUE_WALL): stones and all in its paint
        from scenery import _Tinted
        m, far = _Tinted(m, tint), _Tinted(far, tint)
        stone = stone if own else m
    try:
        _far(far, turf1, ln, a, b, w, nd, P)
        hc = _body(sc, m, cfg, nd, ln, a, b, w, sg, kind, rr, P, tint is not None)
        if kind == "sod":
            _sod(turf, ln, a, b, w, nd, hc, rr, P)
        elif kind in ("flat", "cap", "saddle"):
            _course(stone, cfg[kind], kind, ln, a, b, w, nd, hc, rr, P, cfg["tone"], tint is not None)
        else:
            _stones(sc, stone, turf, cfg, kind, ln, a, b, w, nd, hc, rr, P, k_al, tint is not None)
    finally:
        for x in near:
            x.mark_near = False
    st["near_wall_m"] = round(st.get("near_wall_m", 0) + L, 1)
    for key, name in (("stone_wall_tops_m", kind), ("stone_wall_tops_basis_m", basis)):
        t = st.setdefault(key, {})
        t[name] = round(t.get(name, 0) + L, 1)


def _half(w, nd, hh):
    """The wall's half width at height hh: battered, never under 60 % of the foot's."""
    return np.maximum(w / 2 - float(nd.get("batter", 0.08)) * np.asarray(hh, float), 0.3 * w)


def _far(far, turf, ln, a, b, w, nd, P):
    """LOD1: two battered faces and a flat lid at the same height as LOD0's coping."""
    idx = [a] + [k for k in range(a + 1, b) if (k - a) % 3 == 0] + [b]
    pt = lambda k, o, hh: P(*(ln.d[k] + ln.n[k] * o), ln.z[k] + hh)            # noqa: E731
    up = np.array([0.0, 0.0, 1.0])
    for i, j in zip(idx[:-1], idx[1:]):
        ti, tj = float(_half(w, nd, ln.h[i])), float(_half(w, nd, ln.h[j]))
        for sg in (1.0, -1.0):
            far.face([pt(i, sg * w / 2, -0.2), pt(j, sg * w / 2, -0.2), pt(j, sg * tj, ln.h[j]), pt(i, sg * ti, ln.h[i])],
                     np.array([*(ln.n[i] * sg), 0.0]), [(ln.u[i], -0.2), (ln.u[j], -0.2), (ln.u[j], ln.h[j]), (ln.u[i], ln.h[i])])
        (turf or far).face([pt(i, ti, ln.h[i]), pt(j, tj, ln.h[j]), pt(j, -tj, ln.h[j]), pt(i, -ti, ln.h[i])], up)
    for k, e in ((a, -1.0), (b, 1.0)):
        t = float(_half(w, nd, ln.h[k]))
        far.face([pt(k, w / 2, -0.2), pt(k, -w / 2, -0.2), pt(k, -t, ln.h[k]), pt(k, t, ln.h[k])], np.array([*(ln.t[k] * e), 0.0]))


def _body(sc, m, cfg, nd, ln, a, b, w, sg, kind, rr, P, painted):
    """The wall under its coping: the road face in three rows whose stones stand in and out, the far face plain, both ends
    and the bed. Returns the body's height at each point of the line (metres over ln.z)."""
    import scenery
    n = len(ln.s)
    hc = np.array([max(ln.h[k] - cope_height(cfg, kind, ln.h[k]), 0.25 * ln.h[k]) for k in range(n)])
    s = ln.s
    relief = float(nd.get("relief_m", 0.02))
    rel = -np.abs(verdure.wander(s, rr, 0.9, relief))
    midh = 0.4 + np.maximum(hc - 0.4, 0.0) * 0.5
    mo = scenery.wall_v2(sc.c)["moss"]
    foot = None if painted or not mo.get("enabled", True) else np.asarray(mo["foot_tint"], float)
    mk = np.clip(verdure.wander(s, rr, 3.0, 0.8) + 0.6, 0.0, 1.0)
    pt = lambda k, o, hh: P(*(ln.d[k] + ln.n[k] * o), ln.z[k] + hh)            # noqa: E731
    up = np.array([0.0, 0.0, 1.0])
    H = lambda k, hh: float(_half(w, nd, hh))                                   # noqa: E731
    rw = [lambda k: (w / 2, -0.2),
          lambda k: (H(k, min(0.4, 0.6 * hc[k])) + rel[k] * 0.5, min(0.4, 0.6 * hc[k])),
          lambda k: (H(k, midh[k]) + rel[k], min(midh[k], 0.8 * hc[k])),
          lambda k: (H(k, hc[k]), hc[k])]
    bt = (float(cfg["bed_tint"]),) * 3
    for k in range(a, b):
        for sd in (1.0, -1.0):
            nn = np.array([*(ln.n[k] * sd), 0.0])
            use = rw if (sd > 0 or not sg) else [rw[0], rw[3]]                  # the far face: one quad
            for q in range(len(use) - 1):
                (o0, h0), (o1, h1) = use[q](k), use[q](k + 1)
                (p0, g0), (p1, g1) = use[q + 1](k), use[q + 1](k + 1)
                tn = None
                if foot is not None and q == 0 and len(use) > 2:
                    f = [tuple(1.0 + (foot - 1.0) * mk[i]) for i in (k, k + 1)]
                    tn = [f[0], f[1], (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)]
                m.face([pt(k, o0 * sd, h0), pt(k + 1, o1 * sd, h1), pt(k + 1, p1 * sd, g1), pt(k, p0 * sd, g0)], nn,
                       [(ln.u[k], h0), (ln.u[k + 1], h1), (ln.u[k + 1], g1), (ln.u[k], g0)], tint=tn)
        if kind not in ("sod", "flat", "cap", "saddle"):
            i, j = H(k, hc[k]), H(k + 1, hc[k + 1])
            m.face([pt(k, i, hc[k]), pt(k + 1, j, hc[k + 1]), pt(k + 1, -j, hc[k + 1]), pt(k, -i, hc[k])], up,
                   tint=None if painted else bt)
    for k, e in ((a, -1.0), (b, 1.0)):
        t = H(k, hc[k])
        m.face([pt(k, w / 2, -0.2), pt(k, -w / 2, -0.2), pt(k, -t, hc[k]), pt(k, t, hc[k])], np.array([*(ln.t[k] * e), 0.0]))
    return hc


def _tone(rr, tone, painted):
    if painted:
        return None
    g = float(rr.uniform(*tone))
    q = float(rr.uniform(-0.03, 0.03))                                         # a little warmer or cooler
    return (min(g * (1 + q), 1.0), g, min(g * (1 - q), 1.0))


def _stones(sc, m, turf, cfg, kind, ln, a, b, w, nd, hc, rr, P, k_al, painted):
    """The stones of a rounded, slate, spaced, double or slabs coping, one by one along the piece."""
    c = cfg[kind]
    at, end = float(ln.s[a]) + 0.01, float(ln.s[b]) - 0.01
    al0, al1 = (float(v) * k_al for v in c["along"])
    st0, st1 = (float(v) for v in c["stand"])
    g0, g1 = (float(v) for v in c["gap"])
    pr0, pr1 = (float(v) for v in c["proud"])
    rects = SLATES if kind in ("slate", "double", "slabs") else BOULDERS
    # neighbours share a size and a lean, drifting along the wall (a builder's run of similar stones)
    ss = np.linspace(ln.s[a], ln.s[b], max(3, int((end - at) / 0.8) + 2))
    drift = verdure.wander(ss, rr, 4.0, 1.0)
    lean = verdure.wander(ss, rr, 6.0, 1.0)
    tp = c.get("tip", 0)
    if isinstance(tp, (list, tuple)):                                           # a run of slates all leaning one way
        lean = (1.0 if rr.random() < 0.5 else -1.0) * (float(tp[0]) + (float(tp[1]) - float(tp[0])) * (0.5 + 0.5 * lean))
    else:
        lean = lean * float(tp)
    rnd = float(c.get("round", 0.75))
    n = 0
    while at < end - 0.04:
        al = float(rr.uniform(al0, al1))
        if end - (at + al) < 0.6 * al0:
            al = end - at
        x = at + al / 2
        o, tv, nv, zz, hh = ln.at(x)
        top = float(np.interp(x, ln.s, hc))
        lim = max(hh - top, 0.04) / max((st0 + st1) / 2, 1e-6)                  # a low wall has a lower coping
        big = 0.5 + 0.5 * float(np.interp(x, ss, drift))
        half = float(_half(w, nd, top))
        tn = _tone(rr, cfg["tone"], painted)
        rect = rects[int(rr.integers(len(rects)))]
        if kind == "slabs":
            _slab(m, P, o, tv, nv, zz + top, al, (st0 + (st1 - st0) * float(rr.uniform())) * lim, half, rr, (pr0, pr1),
                  float(c.get("jitter", 0.02)), tn, rect)
        else:
            sth = (st0 + (st1 - st0) * float(np.clip(0.6 * big + 0.4 * rr.uniform() + rr.uniform(-0.15, 0.15), 0, 1))) * lim
            tip = math.radians(float(np.interp(x, ss, lean)) + float(rr.uniform(-1, 1)) * float(c.get("tip_each", 0)))
            # a tipped stone is as long as it needs to be to stand as high, and its raised foot goes down into the bed
            sth = sth / math.cos(tip)
            sink = 0.02 + abs(math.sin(tip)) * al / 2
            yaw = float(rr.uniform(-0.10, 0.10))
            tv2, nv2 = tv * math.cos(yaw) + nv * math.sin(yaw), nv * math.cos(yaw) - tv * math.sin(yaw)
            # tight stones stand into each other a little, so no slit of sky shows between them
            over = 1.08 if g1 < 0.05 else 1.0
            front = half + float(rr.uniform(pr0, pr1))
            if kind == "double":
                th = min(0.10, half * 0.6)
                for f, bk in ((front, half - th), (-half + th, -half)):
                    _stone(m, P, o, tv2, nv2, zz + top - sink, _profile(kind, al * over, sink + sth * float(rr.uniform(0.85, 1.1)), rr), f, bk, tip, tn,
                           rects[int(rr.integers(len(rects)))], cfg["back_caps"], rnd)
                    n += 1
            else:
                _stone(m, P, o, tv2, nv2, zz + top - sink, _profile(kind, al * over, sink + sth, rr), front, -half * float(rr.uniform(0.85, 1.05)),
                       tip, tn, rect, cfg["back_caps"], rnd)
        n += 1
        at += al + float(rr.uniform(g0, g1))
    if kind == "double" and turf is not None:                                   # the earth between the two rows
        up = np.array([0.0, 0.0, 1.0])
        for k in range(a, b):
            q = []
            for i, o_ in ((k, 1.0), (k + 1, 1.0), (k + 1, -1.0), (k, -1.0)):
                q.append(P(*(ln.d[i] + ln.n[i] * o_ * float(_half(w, nd, hc[i])) * 0.8), ln.z[i] + hc[i] + 0.09))
            turf.face(q, up, [(ln.s[k], 0.0), (ln.s[k + 1], 0.0), (ln.s[k + 1], 0.35), (ln.s[k], 0.35)])
    sc.stats["stone_wall_coping_stones"] = sc.stats.get("stone_wall_coping_stones", 0) + n


def _slab(m, P, o, tv, nv, z, al, th, half, rr, proud, jit, tn, rect):
    """A flat stone laid across the wall: its road edge (broken in two), its top, its end toward the oncoming rider."""
    h = al / 2 * 1.02
    z = z - 0.01
    dz = [float(rr.uniform(-jit, jit)) for _ in range(2)]
    f = [half + float(rr.uniform(*proud)) for _ in range(3)]
    f[1] = max(f[1], min(f[0], f[2]))
    t0, t1 = th + dz[0], th + dz[1]
    tm = (t0 + t1) / 2
    W = lambda a_, o_, b_: P(*(o + tv * a_ + nv * o_), z + b_)                  # noqa: E731
    lo = [W(-h, half - 0.005, 0.0), W(0.0, half - 0.005, 0.0), W(h, half - 0.005, 0.0)]
    hi = [W(-h, f[0], t0), W(0.0, f[1], tm), W(h, f[2], t1)]
    bk = [W(-h, -half, t0), W(h, -half, t1)]
    uv = _rect_uv(rect, False, [(-h, 0), (0, 0), (h, 0), (-h, th), (0, th), (h, th)])
    nf = np.array([nv[0], nv[1], 0.0])
    nt = np.array([nv[0] * 0.35, nv[1] * 0.35, 1.0])
    nt = nt / np.linalg.norm(nt)
    ne = np.array([nv[0], nv[1], 0.45])
    ne = ne / np.linalg.norm(ne)
    up = np.array([0.0, 0.0, 1.0])
    m.face([lo[0], lo[1], hi[1], hi[0]], nf, [uv[0], uv[1], uv[4], uv[3]], tint=tn, vn=[nf, nf, ne, ne])
    m.face([lo[1], lo[2], hi[2], hi[1]], nf, [uv[1], uv[2], uv[5], uv[4]], tint=tn, vn=[nf, nf, ne, ne])
    c0, c1 = (uv[0][1] + uv[3][1]) / 2, uv[3][1]
    m.face([hi[0], hi[1], hi[2], bk[1]], up, [uv[3], uv[4], uv[5], (uv[5][0], c0)], tint=tn, vn=[nt, nt, nt, up])
    m.face([hi[0], bk[1], bk[0]], up, [(uv[3][0], c1), (uv[5][0], c0), (uv[3][0], c0)], tint=tn, vn=[nt, up, up])
    for e, (l_, h_, b_) in ((-1.0, (lo[0], hi[0], bk[0])), (1.0, (lo[2], hi[2], bk[1]))):
        f_ = W(e * h, -half, 0.0)
        m.face([l_, h_, b_, f_], np.array([*(tv * e), 0.0]), [uv[0], uv[3], (uv[1][0], uv[3][1]), (uv[1][0], uv[0][1])], tint=tn)


def _course(m, c, kind, ln, a, b, w, nd, hc, rr, P, tone, painted):
    """A made coping: flat slabs, a rounded mortar cap, or a concrete saddle sloped to the road, in lengths along the wall."""
    cut = [float(ln.s[a])]
    while cut[-1] < ln.s[b] - 1e-6:
        x = cut[-1] + float(rr.uniform(*c["along"]))
        cut.append(x if ln.s[b] - x > 0.35 else float(ln.s[b]))
    pr = float(c["proud"])

    def section(x):
        o, _, nv, zz, hh = ln.at(x)
        top = float(np.interp(x, ln.s, hc))
        hf = float(_half(w, nd, top))
        c_h = hh - top
        if kind == "flat":                                                      # (out, up, normal out, normal up)
            sec = [(hf, 0.0, 0.3, -1.0), (hf + pr, 0.005, 1.0, 0.0), (hf + pr, c_h, 0.5, 0.7), (-hf - pr, c_h, -0.5, 0.7), (-hf - pr, 0.0, -1.0, 0.0)]
        elif kind == "cap":
            lip = min(float(c["lip"]), 0.5 * c_h)
            r = hf + pr
            sec = [(hf, 0.0, 0.3, -1.0), (r, 0.005, 1.0, 0.0), (r, lip, 0.9, 0.35), (0.62 * r, lip + 0.78 * (c_h - lip), 0.5, 0.85),
                   (0.0, c_h, 0.0, 1.0), (-0.62 * r, lip + 0.78 * (c_h - lip), -0.5, 0.85), (-r, lip, -0.9, 0.35)]
        else:
            lip = min(float(c["lip"]), 0.4 * c_h)
            sec = [(hf, 0.0, 0.3, -1.0), (hf + pr, 0.005, 1.0, 0.0), (hf + pr, lip, 0.8, 0.6), (-0.55 * hf, c_h, 0.4, 0.9), (-hf - 0.02, c_h, -0.4, 0.9),
                   (-hf - 0.02, 0.0, -1.0, 0.0)]
        pts = [P(*(o + nv * q[0]), zz + top + q[1]) for q in sec]
        nrm = [np.array([nv[0] * q[2], nv[1] * q[2], q[3]]) / math.hypot(q[2], q[3]) for q in sec]
        return pts, nrm, o, zz + top, sec
    smooth = kind == "cap"
    A = section(cut[0])
    for x0, x1 in zip(cut[:-1], cut[1:]):
        B = section(x1)
        tn = _tone(rr, c.get("tone", tone), painted)
        k_n = len(A[0])
        for k in range(k_n - 1):
            nn = A[1][k] + A[1][k + 1]
            m.face([A[0][k], B[0][k], B[0][k + 1], A[0][k + 1]], nn, tint=tn,
                   vn=[A[1][k], B[1][k], B[1][k + 1], A[1][k + 1]] if smooth and k else None)
        A = B
    for x, e in ((cut[0], -1.0), (cut[-1], 1.0)):                                # its two ends
        pts, _, o, zt, _ = section(x)
        t = ln.at(x)[1]
        for k in range(1, len(pts) - 1):
            m.face([pts[0], pts[k], pts[k + 1]], np.array([*(t * e), 0.0]))


def _sod(turf, ln, a, b, w, nd, hc, rr, P):
    """Turf over the top: a low uneven mound a hand proud of the stones."""
    up = np.array([0.0, 0.0, 1.0])
    s = ln.s
    lump = 1.0 + verdure.wander(s, rr, 1.7, 0.30) + verdure.wander(s, rr, 5.0, 0.2)
    edge = verdure.wander(s, rr, 1.3, 0.025)
    for k in range(a, b):
        for sd in (1.0, -1.0):
            R = []
            for i in (k, k + 1):
                h_, ch = hc[i], (ln.h[i] - hc[i]) * lump[i]
                hf = float(_half(w, nd, h_))
                R.append([P(*(ln.d[i] + ln.n[i] * sd * o_), ln.z[i] + zz) for o_, zz in (
                    (hf + 0.035 + edge[i], h_ - 0.05), (hf * 0.75 + edge[i], h_ + 0.65 * ch), (0.0, h_ + ch))])
            nn = np.array([*(ln.n[k] * sd), 0.0])
            for q, (na, vv) in enumerate(((nn + up * 0.5, (0.0, 0.2)), (up + nn * 0.25, (0.2, 0.45)))):
                turf.face([R[0][q], R[1][q], R[1][q + 1], R[0][q + 1]], na,
                          [(s[k], vv[0]), (s[k + 1], vv[0]), (s[k + 1], vv[1]), (s[k], vv[1])])
    for k, e in ((a, -1.0), (b, 1.0)):
        hf = float(_half(w, nd, hc[k]))
        turf.face([P(*(ln.d[k] + ln.n[k] * (hf + 0.035)), ln.z[k] + hc[k] - 0.05), P(*(ln.d[k] - ln.n[k] * (hf + 0.035)), ln.z[k] + hc[k] - 0.05),
                   P(*ln.d[k], ln.z[k] + hc[k] + (ln.h[k] - hc[k]) * lump[k])], np.array([*(ln.t[k] * e), 0.0]))
