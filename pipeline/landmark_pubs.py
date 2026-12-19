"""Dedicated builder for the roadside pubs whose shape the generic `inn` and `wings` models cannot express
(14 Dec 2026, docs/landmarks/: The Raven, the Sulby Glen Hotel, Ginger Hall, Creg-ny-Baa).

config/landmarks.yaml `model: blocks` (with `model_only: true`). The building is drawn as a set of BLOCKS placed in
metres in a frame tied to the footprint and the road:

    u  along the front, from the footprint's corner the rider reaches first (bounding box of the footprint)
    v  back from the front, away from the road (0 = the footprint's front-most point)

The front is the footprint edge whose outward normal is nearest `front_bearing_deg`; the frame's origin is the corner
of the footprint's bounding box in that frame, so u and v can be read straight off the map footprint (the docs give
each footprint's corners in u, v). Each block:

    rect: [u0, u1, v0, v1]            its plan (a rectangle), optional cant: {corner: start_front | end_front, m}
    eave: m above the highest ground  look: wall look        plinth: look (false: none), plinth_h
    z0: m above the highest ground where the walls start (a dormer or a gable on a roof; no plinth), default the ground
    seat: own | [u0, u1, v0, v1]: heights from the highest ground under this block (or that rectangle), not the outline's
    switch: <scenery key> (or "!key") on any list item (block, chimney, box, opening ...): drawn only while it is on
    roof: {type: gable | hipped | flat | lean | none, ridge: u | v, pitch, look, over,
           parapet: {h, look, coping, crenel: {w, gap, h}, slats: {n, gap, t} (horizontal boards, not a solid wall)},
           ends: true (gable ends drawn), kneelers: {look, w, h}, barge: {look, w} (boards up the gable rakes),
           high: back | front | start | end (lean: the side the lean-to rises to)}
    faces: {front | back | start | end | cant: {openings, grid, bands, panels, signs, eyebrows}}
           positions along a face are u on front/back, v on start/end, a share (0-1) on the cant;
           an opening's kind: window (default), door, arched, shop, lancet (a pointed church window or door: glass,
           head, bars, surround; T-103)
    spire: {h, sides: 8 | 4, over, look}  a slated spire on the block's wall top, octagonal with corner broaches or
                                       a pyramid (a church tower: roof type none; T-103, Sulby Methodist Church)
    chimneys: [{u, v, z0, top, size, pots, look, pot_look}]    (z0 / top in m above the highest ground)
    canted_bays: [{face, at, w, depth, storeys, sh, top, pitch, look, above_eave}]
    porticos: [{face, at, w, depth, h, cols, col_look, top_look, rail}]
    canopies: [{face, from, to, depth, z, rise, look, fascia}]
    turrets: [{u, v, r, top, sides, look, crenel: {w, h}, cap}]   round or polygonal turrets (Greeba Castle)
    boxes: [{u, v, z, size: [along u, along v, up], look}]
    rooflights: [{at, s, w, h, look}]  (per block, gable roofs) flush panes on a slope: `at` along the ridge (u or v),
                                       s = m up the slope from the eaves, signed: + the slope towards +u / -v (front),
                                       - the other one; w along the ridge, h up the slope (Kate's Cottage, 15 Dec)
    gates: [{u0, v0, u1, v1, h, look, post: {at: 0|1, look, band}}]  a five-bar steel field gate on the ground between
                                       two plan points, with optional hanging and banded posts (Kate's Cottage, 15 Dec)

`base: wings` draws the landmark's `wings` model first (config as for `model: wings`) and the blocks and boxes after
it, in the same frame (Creg-ny-Baa: kneelers on the coped gable).

MEASURED: the footprint (map). SEEN / ESTIMATED: per landmark in its config notes and docs/landmarks/<name>.md.
Parts are drawn with the helpers of pipeline/landmark_models.py (atlas cells, textured wall families, the drawn-window
atlas and the branding atlas), so a block building adds no material.
"""
from __future__ import annotations

import math

import numpy as np

import landmark_models as M

KIND = M.KIND


class Frame2:
    """The u, v frame of a footprint (see the module docstring)."""

    def __init__(self, lm, poly, surface, o):
        g = M.geom_of(lm, poly, surface)
        self.g, self.surface = g, surface
        fb = math.radians(float(o.get("front_bearing_deg", 0.0)))
        want = np.array([math.sin(fb), math.cos(fb)])
        edges = M.facade_edges(g, 1.0)
        a, b, ln, out, facing, t = max(edges, key=lambda e: float(np.dot(e[3], want)) * min(e[2], 30.0))
        ka = int(surface.station_offset(np.array([a[0]]), np.array([a[1]]))[0][0])
        kb = int(surface.station_offset(np.array([b[0]]), np.array([b[1]]))[0][0])
        if lm.sc.st[ka] > lm.sc.st[kb]:                              # u runs the way the riders go
            t = -t
        self.T, self.OUT = np.asarray(t, float), np.asarray(out, float)
        ext = g["ext"]
        self.u0 = float((ext @ self.T).min())
        self.v0 = float((ext @ self.OUT).max())
        self.c = (g["cx"], g["cy"])
        self.hd = math.atan2(self.T[1], self.T[0])

    def w(self, u, v):
        """World (east, north) of local (u, v)."""
        return self.T * (self.u0 + float(u)) + self.OUT * (self.v0 - float(v))

    def local(self, p):
        return float(np.dot(p, self.T)) - self.u0, self.v0 - float(np.dot(p, self.OUT))


def _plan(F, bl):
    u0, u1, v0, v1 = (float(x) for x in bl["rect"])
    pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    cn = bl.get("cant")
    if cn:                                                       # cut one front corner at 45 degrees
        m = float(cn.get("m", 1.5))
        if cn.get("corner", "end_front") == "end_front":
            pts = [(u0, v0), (u1 - m, v0), (u1, v0 + m), (u1, v1), (u0, v1)]
        else:
            pts = [(u0 + m, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0 + m)]
    W = [F.w(*p) for p in pts]
    # counter-clockwise in the world, so each edge a -> b has its outward normal (t1, -t0) and t is the viewer's right
    area = sum(W[k][0] * W[(k + 1) % len(W)][1] - W[(k + 1) % len(W)][0] * W[k][1] for k in range(len(W)))
    if area < 0:
        W, pts = W[::-1], pts[::-1]
    return W, pts


def _faces(F, W):
    """{name: (a, b, out, t)} of a block's plan: front, back, start, end, cant."""
    named = {}
    dirs = {"front": F.OUT, "back": -F.OUT, "start": -F.T, "end": F.T}
    for k in range(len(W)):
        a, b = W[k], W[(k + 1) % len(W)]
        ln = float(np.linalg.norm(b - a))
        if ln < 0.05:
            continue
        t = (b - a) / ln
        out = np.array([t[1], -t[0]])
        best = max(dirs, key=lambda n: float(np.dot(out, dirs[n])))
        name = best if float(np.dot(out, dirs[best])) > 0.95 else "cant"
        named[name] = (a, b, out, t)
    return named


def _point(F, face, a, b, at):
    """The point on face a -> b at `at`: u on front/back, v on start/end, a share on the cant."""
    if face == "cant":
        return a + (b - a) * float(at)
    la, lb = F.local(a), F.local(b)
    k = 0 if face in ("front", "back") else 1
    d = lb[k] - la[k]
    s = 0.5 if abs(d) < 1e-6 else (float(at) - la[k]) / d
    return a + (b - a) * s


def _oval(lay, look, c, mid, t, out, zc, w, h, P, off=0.04):
    """A flat oval panel (12-sided) on a wall, centred at mid, zc."""
    m = mid + out * off
    pts = [P(*(m + t * (w / 2) * math.cos(2 * math.pi * k / 12)), zc + (h / 2) * math.sin(2 * math.pi * k / 12)) for k in range(12)]
    lay.textured(KIND, look, c[0], c[1], pts, np.array([*out, 0.0]), corners=False)


def _opening(lay, c, F, face, a, b, out, t, op, zg, frame, wstyle):
    mid = _point(F, face, a, b, op["at"])
    z0 = zg + float(op.get("z", 0.85))
    w, h = float(op.get("w", 1.0)), float(op.get("h", 1.35))
    kind = op.get("kind", "window")
    fr = op.get("frame", frame)
    if kind == "door":
        M.door(lay, c, mid, t, out, z0, _P[0], op.get("look", "door"), fr, w=w, h=h,
               fanlight=bool(op.get("fanlight", False)))
    elif kind == "arched":                                       # round-headed under a hood mould (Ginger Hall)
        if op.get("door"):
            M.rect(lay, op.get("look", "trim_black"), c, mid - t * w / 2, mid + t * w / 2, z0, z0 + h, out, _P[0], 0.03)
            M.rect(lay, fr, c, mid - t * (w / 2 + 0.09), mid - t * w / 2, z0, z0 + h, out, _P[0], 0.05)
            M.rect(lay, fr, c, mid + t * w / 2, mid + t * (w / 2 + 0.09), z0, z0 + h, out, _P[0], 0.05)
        else:
            M.window(lay, c, mid, t, out, z0, w, h, _P[0], fr, style=op.get("style", wstyle), sill_look=op.get("sill_look", "sill_stone"))
        M.arch_head(lay, c, mid, t, out, z0 + h, w, _P[0], fr, op.get("hood", "trim_black"), float(op.get("hood_w", 0.13)),
                    int(op.get("segments", 7)))
    elif kind == "lancet":                                       # a pointed church window or door (T-103, Sulby)
        # glass: the look inside the surround (`door_red` for a pointed door), head: the point's height / width,
        # bars: glazing bars as landmark_models.lancet (mullions, transoms, y), surround: the dressed-stone frame
        M.lancet(lay, c, mid, t, out, z0, w, h, _P[0], surround=op.get("surround", "sill_stone"), glass=op.get("glass", "window"),
                 head=float(op.get("head", 0.9)), bars=op.get("bars"))
    elif kind == "shop":                                         # a big plate-glass pane in a dark frame
        M.rect(lay, fr, c, mid - t * (w / 2 + 0.12), mid + t * (w / 2 + 0.12), z0 - 0.12, z0 + h + 0.12, out, _P[0], 0.03)
        M.rect(lay, "win:" + op.get("style", "shopfront"), c, mid - t * w / 2, mid + t * w / 2, z0, z0 + h, out, _P[0], 0.05)
    else:
        M.window(lay, c, mid, t, out, z0, w, h, _P[0], fr, style=op.get("style", wstyle), sill=op.get("sill", True),
                 sill_look=op.get("sill_look", "sill_stone"))
    eb = op.get("eyebrow")
    if eb:                                                       # a painted head over the window (Ginger Hall: black)
        ztop = z0 + h + (w / 2 + 0.22 if kind == "arched" else 0.09)
        M.rect(lay, eb, c, mid - t * (w / 2 + 0.2), mid + t * (w / 2 + 0.2), ztop + 0.04, ztop + 0.2, out, _P[0], 0.07)


_P = [None]                                                      # the projection of the current build (set by blocks)


def _roof(lay, F, bl, W, pts, zb, ze, wall, c):
    P = _P[0]
    rf = bl.get("roof") or {"type": "gable"}
    typ = rf.get("type", "gable")
    look = rf.get("look", "slate_grey")
    ov = float(rf.get("over", 0.25))
    u0, u1, v0, v1 = (float(x) for x in bl["rect"])
    pitch = math.radians(float(rf.get("pitch", 35.0)))
    par = rf.get("parapet")
    if par:                                                      # a parapet round the top hides a low roof
        ph = float(par.get("h", 0.9))
        pl = par.get("look", wall)
        for k in range(len(W)):
            a, b = W[k], W[(k + 1) % len(W)]
            ln = float(np.linalg.norm(b - a))
            if ln < 0.05:
                continue
            t = (b - a) / ln
            out = np.array([t[1], -t[0]])
            sl = par.get("slats")
            if sl:
                # horizontal boards with gaps between them (15 Dec, landmark pass E: the Railway Inn's race-day deck,
                # the 2023 onboard at 107.25 s; the terrace screen at Ballacraine, 250.4 s): n boards over the height
                n_, gap_, th_ = int(sl.get("n", 5)), float(sl.get("gap", 0.06)), float(sl.get("t", 0.05))
                bh_ = (ph - (n_ - 1) * gap_) / max(n_, 1)
                m_ = (a + b) / 2 - out * (th_ / 2 + 0.02)
                for j in range(n_):
                    M._abox(lay, KIND, pl, m_[0], m_[1], ze + j * (bh_ + gap_), P, ln, th_, bh_, math.atan2(t[1], t[0]))
            else:
                M.rect(lay, pl, c, a, b, ze, ze + ph, out, P, 0.0)
                M.rect(lay, pl, c, b - out * 0.3, a - out * 0.3, ze, ze + ph, -out, P, 0.0)
            m = (a + b) / 2 - out * 0.12
            M._abox(lay, KIND, par.get("coping", "sill_stone"), m[0], m[1], ze + ph, P, ln + 0.1, 0.42, 0.12, math.atan2(t[1], t[0]))
            cr = par.get("crenel")
            if cr:                                               # merlons on the parapet (a castellated house, 15 Dec)
                mw, gap, mh = float(cr.get("w", 0.7)), float(cr.get("gap", 0.6)), float(cr.get("h", 0.5))
                nm = max(2, int(round((ln + gap) / (mw + gap))))
                for j in range(nm):
                    q = a + t * (mw / 2 + (ln - mw) * j / (nm - 1)) - out * 0.15
                    M._abox(lay, KIND, pl, q[0], q[1], ze + ph + 0.12, P, mw, 0.3, mh, math.atan2(t[1], t[0]))
    if typ == "flat" or typ == "none":
        if typ == "flat":
            zt = ze + (0.15 if par else 0.0)
            ctr = np.mean(W, axis=0)
            for k in range(len(W)):
                lay.look("Roofs", look, c[0], c[1], [P(*ctr, zt), P(*W[k], zt), P(*W[(k + 1) % len(W)], zt)], np.array([0, 0, 1.0]),
                         corners=False)
        return ze
    if typ == "lean":                                            # a lean-to: one slope, rising to `high` (15 Dec)
        hi = rf.get("high", "back")
        if hi in ("back", "front"):
            lo_e = [F.w(u0 - ov, v0 - ov), F.w(u1 + ov, v0 - ov)] if hi == "back" else [F.w(u1 + ov, v1 + ov), F.w(u0 - ov, v1 + ov)]
            hi_e = [F.w(u1 + ov, v1), F.w(u0 - ov, v1)] if hi == "back" else [F.w(u0 - ov, v0), F.w(u1 + ov, v0)]
            run, n_ = (v1 - v0), (F.OUT if hi == "back" else -F.OUT)
            sides = [((F.w(u0, v0), F.w(u0, v1)), -F.T), ((F.w(u1, v0), F.w(u1, v1)), F.T)]
        else:
            lo_e = [F.w(u1 + ov, v1 + ov), F.w(u1 + ov, v0 - ov)] if hi == "start" else [F.w(u0 - ov, v0 - ov), F.w(u0 - ov, v1 + ov)]
            hi_e = [F.w(u0, v0 - ov), F.w(u0, v1 + ov)] if hi == "start" else [F.w(u1, v1 + ov), F.w(u1, v0 - ov)]
            run, n_ = (u1 - u0), (F.T if hi == "start" else -F.T)
            sides = [((F.w(u0, v0), F.w(u1, v0)), F.OUT), ((F.w(u0, v1), F.w(u1, v1)), -F.OUT)]
        rise = run * math.tan(pitch)
        zl = ze - ov * math.tan(pitch)
        lay.look("Roofs", look, c[0], c[1], [P(*lo_e[0], zl), P(*lo_e[1], zl), P(*hi_e[0], ze + rise), P(*hi_e[1], ze + rise)],
                 np.array([*n_, 1.5]), corners=True)
        for (p_lo, p_hi), nn in sides:                           # the triangles over the side walls
            if hi in ("front", "start"):
                p_lo, p_hi = p_hi, p_lo
            lay.textured(KIND, wall, c[0], c[1], [P(*p_lo, ze), P(*p_hi, ze), P(*p_hi, ze + rise)], np.array([*nn, 0.0]), corners=False)
            lay.textured(KIND, wall, c[0], c[1], [P(*p_hi, ze + rise), P(*p_hi, ze), P(*p_lo, ze)], np.array([*(-nn), 0.0]), corners=False)
        return ze + rise
    ridge = rf.get("ridge", "u")
    if ridge == "u":
        half, a0, a1, vm = (v1 - v0) / 2, u0, u1, (v0 + v1) / 2
        p0, p1 = F.w(a0 - ov, vm), F.w(a1 + ov, vm)
    else:
        half, a0, a1, um = (u1 - u0) / 2, v0, v1, (u0 + u1) / 2
        p0, p1 = F.w(um, a0 - ov), F.w(um, a1 + ov)
    rise = half * math.tan(pitch)
    hw = half + ov
    zr = ze + rise
    if typ == "gable":
        M.gable_roof(lay, look, c, p0, p1, hw, ze - ov * math.tan(pitch), rise * hw / half, P)   # eaves below the wall top
        ends = []
        if ridge == "u":
            ends = [(F.w(u0, v0), F.w(u0, v1), F.w(u0, (v0 + v1) / 2), -F.T), (F.w(u1, v0), F.w(u1, v1), F.w(u1, (v0 + v1) / 2), F.T)]
        else:
            ends = [(F.w(u0, v0), F.w(u1, v0), F.w((u0 + u1) / 2, v0), F.OUT), (F.w(u0, v1), F.w(u1, v1), F.w((u0 + u1) / 2, v1), -F.OUT)]
        for e0, e1, ap, n in ends:
            if bl.get("roof", {}).get("ends", True):
                lay.textured(KIND, wall, c[0], c[1], [P(*e0, ze), P(*e1, ze), P(*ap, ze + rise)], np.array([*n, 0.0]), corners=False)
            kn = rf.get("kneelers")
            if kn:                                               # raised coping up the rakes, shoulders at the eaves
                kw, kh = float(kn.get("w", 0.5)), float(kn.get("h", 0.35))
                for e_ in (e0, e1):
                    q = e_ + n * 0.04
                    M._abox(lay, KIND, kn.get("look", "sill_stone"), q[0], q[1], ze - 0.1, P, kw, kw, kh + 0.1,
                            math.atan2(n[1], n[0]))
                    M._strut(lay, KIND, kn.get("look", "sill_stone"), e_ + n * 0.04, ze + kh, ap + n * 0.04, ze + rise + 0.2, P, w=0.3)
            bg = rf.get("barge")
            if bg:                                               # bargeboards up the rakes, at the roof's edge (The Crosby)
                bw = float(bg.get("w", 0.22))
                tz = math.tan(pitch)
                ao = ap + n * ov
                for e_ in (e0, e1):
                    eo = e_ + (e_ - ap) / max(float(np.linalg.norm(e_ - ap)), 1e-6) * ov + n * ov
                    M._strut(lay, KIND, bg.get("look", "trim_black"), eo, ze - ov * tz - bw / 2, ao, ze + rise - bw / 2, P, w=bw)
        return zr
    # hipped: two sloping trapezoids (or triangles) along the ridge and two hip ends
    lng = (a1 - a0) + 2 * ov
    inset = min(hw, lng / 2)
    if ridge == "u":
        c0, c1, c2, c3 = F.w(u0 - ov, v0 - ov), F.w(u1 + ov, v0 - ov), F.w(u1 + ov, v1 + ov), F.w(u0 - ov, v1 + ov)
        r0, r1 = F.w(u0 - ov + inset, (v0 + v1) / 2), F.w(u1 + ov - inset, (v0 + v1) / 2)
        sides = [((c0, c1, r1, r0), F.OUT), ((c2, c3, r0, r1), -F.OUT), ((c3, c0, r0), -F.T), ((c1, c2, r1), F.T)]
    else:
        c0, c1, c2, c3 = F.w(u0 - ov, v0 - ov), F.w(u0 - ov, v1 + ov), F.w(u1 + ov, v1 + ov), F.w(u1 + ov, v0 - ov)
        r0, r1 = F.w((u0 + u1) / 2, v0 - ov + inset), F.w((u0 + u1) / 2, v1 + ov - inset)
        sides = [((c0, c1, r1, r0), -F.T), ((c2, c3, r0, r1), F.T), ((c3, c0, r0), F.OUT), ((c1, c2, r1), -F.OUT)]
    ze_o = ze - ov * math.tan(pitch)                             # the eaves overhang, below the wall top
    zr = ze_o + inset * math.tan(pitch)
    for poly_, n in sides:
        zz = [ze_o if i < 2 else zr for i in range(len(poly_))]
        lay.look("Roofs", look, c[0], c[1], [P(*p, z) for p, z in zip(poly_, zz)], np.array([*n, 1.0]), corners=len(poly_) == 4)
    return zr


def _block(lay, lm, F, bl, o, c):
    P = _P[0]
    g = F.g
    zb, zg = g["base"], g["top_ground"]
    seat = bl.get("seat")
    if seat is not None:
        # heights from this block's own ground, not the whole outline's top (15 Dec, landmark pass E: Greeba Castle's
        # front range stood a storey and more above its ground on a hillside that falls across the 48 m outline).
        # `seat: own` = the highest ground under the block's corners, `seat: [u0, u1, v0, v1]` under that rectangle's
        # (a terrace seated at the house's floor level)
        Ws, _ = _plan(F, {"rect": bl["rect"] if seat == "own" else seat})
        zg = max(float(F.surface(q[0], q[1])[0]) for q in Ws)
    wall = bl.get("look", o.get("wall", "render_white"))
    frame = bl.get("frame", o.get("frame", "frame_white"))
    wstyle = bl.get("window_style", o.get("window_style", "sash_white"))
    ze = zg + float(bl.get("eave", 5.6))
    raised = bl.get("z0") is not None                            # a dormer or a gable standing on a roof (15 Dec)
    zw = zg + float(bl["z0"]) if raised else zb
    W, pts = _plan(F, bl)
    faces = _faces(F, W)
    for k in range(len(W)):                                      # walls
        a, b = W[k], W[(k + 1) % len(W)]
        ln = float(np.linalg.norm(b - a))
        if ln < 0.05:
            continue
        t = (b - a) / ln
        out = np.array([t[1], -t[0]])
        M.rect(lay, wall, c, a, b, zw, ze, out, P, 0.0)
        pl = False if raised else bl.get("plinth", o.get("plinth", "trim_black"))
        if pl:                                                   # the plinth follows the ground along the wall
            ph = float(bl.get("plinth_h", 0.45))
            n_ = max(1, int(ln // 2.0))
            for j in range(n_):
                p0, p1 = a + (b - a) * j / n_ + out * 0.02, a + (b - a) * (j + 1) / n_ + out * 0.02
                z0_, z1_ = (min(float(F.surface(q[0], q[1])[0]), zg) + ph for q in (p0, p1))
                lay.textured(KIND, pl, c[0], c[1], [P(*p0, zb), P(*p1, zb), P(*p1, z1_), P(*p0, z0_)], np.array([*out, 0.0]))
    zr = _roof(lay, F, bl, W, pts, zb, ze, wall, c)
    _rooflights(lay, F, bl, ze, c)
    for name, spec in (bl.get("faces") or {}).items():
        if name not in faces:
            continue
        a, b, out, t = faces[name]
        ops = list(spec.get("openings") or [])
        for gr in spec.get("grid") or []:                        # columns x floors
            for z_ in gr.get("z", [0.85]):
                for at in gr["at"]:
                    ops.append({**{k: v for k, v in gr.items() if k not in ("z", "at")}, "at": at, "z": z_})
        for op in ops:
            _opening(lay, c, F, name, a, b, out, t, op, zg, frame, wstyle)
        for bd in spec.get("bands") or []:                       # string courses, cornices (proj: a moulded box)
            z0 = zg + float(bd["z"])
            h = float(bd.get("h", 0.25))
            ln = float(np.linalg.norm(b - a))
            f0, f1 = bd.get("span", [0.0, 1.0])
            a_, b_ = a + (b - a) * float(f0), a + (b - a) * float(f1)
            if bd.get("proj"):
                pr = float(bd["proj"])
                m = (a_ + b_) / 2 + out * pr / 2
                ret = float(bd.get("ret", pr))
                M._abox(lay, KIND, bd.get("look", "trim_black"), m[0], m[1], z0, P, ln * (float(f1) - float(f0)) + 2 * ret, pr, h,
                        math.atan2(t[1], t[0]))
            else:
                M.rect(lay, bd.get("look", "trim_black"), c, a_, b_, z0, z0 + h, out, P, float(bd.get("out_m", 0.04)))
        for pn in spec.get("panels") or []:                      # recessed or painted panels (oval cartouches at Sulby)
            for at in pn["at"]:
                mid = _point(F, name, a, b, at)
                w_, h_ = float(pn.get("w", 1.0)), float(pn.get("h", 0.4))
                if pn.get("oval"):
                    _oval(lay, pn.get("look", "render_dark_grey"), c, mid, t, out, zg + float(pn["z"]), w_, h_, P)
                else:
                    M.rect(lay, pn.get("look", "render_dark_grey"), c, mid - t * w_ / 2, mid + t * w_ / 2, zg + float(pn["z"]) - h_ / 2,
                           zg + float(pn["z"]) + h_ / 2, out, P, 0.04)
        for sg in spec.get("signs") or []:                       # lettering: our own image (config/branding.yaml), else blocks
            mid = _point(F, name, a, b, sg.get("at", 0.5) if name == "cant" else sg["at"])
            z0 = zg + float(sg["z"])
            if M.brand_image(sg.get("image")):
                M.brand_at(lay, c, mid, t, out, z0, float(sg.get("h", 0.6)), sg["image"], P, max_w=sg.get("max_w"), off=0.07)
            else:
                rows = sg.get("rows") or [sg.get("text", "")]
                hh = float(sg.get("text_h", sg.get("h", 0.6) / max(len(rows), 1) * 0.75))
                for i_, r_ in enumerate(rows):
                    M.letters(lay, c, mid, t, out, z0 + (len(rows) - 1 - i_) * hh * 1.35, hh, r_, sg.get("ink", "trim_black"), P, off=0.07)
    for ch in bl.get("chimneys") or []:
        xy = F.w(ch["u"], ch["v"])
        z0 = zg + float(ch.get("z0", float(bl.get("eave", 5.6)) - 0.5))
        M.chimney(lay, c, xy, z0, zg + float(ch["top"]), P, F.hd + (math.pi / 2 if ch.get("across") else 0.0), ch.get("look", "chimney_render"),
                  int(ch.get("pots", 2)), size=tuple(ch.get("size", [0.8, 1.0])), pot_look=ch.get("pot_look", "pot_terracotta"))
    for tu in bl.get("turrets") or []:                          # turrets at the corners, crenellated (Greeba Castle)
        xy = F.w(tu["u"], tu["v"])
        r_, n_ = float(tu.get("r", 1.2)), int(tu.get("sides", 8))
        ring = [xy + r_ * np.array([math.cos(2 * math.pi * (j + 0.5) / n_), math.sin(2 * math.pi * (j + 0.5) / n_)]) for j in range(n_)]
        look = tu.get("look", wall)
        zt = zg + float(tu["top"])
        M._prism(lay, KIND, look, ring, zb, zt, P, top=True)
        cr = tu.get("crenel")
        if cr:
            for j in range(n_):
                a_, b_ = ring[j], ring[(j + 1) % n_]
                m_ = (a_ + b_) / 2
                t_ = (b_ - a_) / max(float(np.linalg.norm(b_ - a_)), 1e-6)
                M._abox(lay, KIND, look, m_[0], m_[1], zt, P, min(float(cr.get("w", 0.6)), float(np.linalg.norm(b_ - a_)) * 0.6), 0.3,
                        float(cr.get("h", 0.5)), math.atan2(t_[1], t_[0]))
        if tu.get("cap"):                                        # a small spire or finial
            cap = float(tu["cap"])
            for j in range(n_):
                a_, b_ = ring[j], ring[(j + 1) % n_]
                lay.look("Roofs", tu.get("cap_look", "lead_grey"), c[0], c[1], [P(*a_, zt), P(*b_, zt), P(*xy, zt + cap)],
                         np.array([*((a_ + b_) / 2 - xy), 0.5]), corners=False)
    if bl.get("spire"):
        _spire(lay, F, bl, ze, c)
    for cb in bl.get("canted_bays") or []:
        a, b, out, t = faces[cb.get("face", "front")]
        mid = _point(F, cb.get("face", "front"), a, b, cb["at"])
        M.canted_tower(lay, c, mid, t, out, zb, zg, ze + float(cb.get("above_eave", 0.0)), P, w=float(cb.get("w", 3.0)),
                       depth=float(cb.get("depth", 0.9)), storeys=int(cb.get("storeys", 2)), sh=float(cb.get("sh", 2.9)),
                       wall=cb.get("look", wall), frame=frame, style=wstyle, sill_m=float(cb.get("sill", 0.85)),
                       win_h=float(cb.get("win_h", 1.35)), top=cb.get("top", "gable"), roof=(bl.get("roof") or {}).get("look", "slate_grey"),
                       bands=cb.get("bands"), trim=cb.get("trim", "trim_black"), plinth=bl.get("plinth", o.get("plinth", "trim_black")),
                       pitch_deg=float(cb.get("pitch", 45.0)))
    for pt in bl.get("porticos") or []:                          # columns, an entablature and an iron balcony rail on top
        a, b, out, t = faces[pt.get("face", "front")]
        mid = _point(F, pt.get("face", "front"), a, b, pt["at"])
        w_, dep, h_ = float(pt.get("w", 3.0)), float(pt.get("depth", 1.6)), float(pt.get("h", 3.0))
        n_ = int(pt.get("cols", 2))
        r_ = float(pt.get("r", 0.2))
        for k_ in range(n_):
            q = mid + t * (-w_ / 2 + 0.3 + (w_ - 0.6) * (k_ / max(n_ - 1, 1))) + out * (dep - 0.3)
            ring = [q + r_ * np.array([math.cos(2 * math.pi * j / 8), math.sin(2 * math.pi * j / 8)]) for j in range(8)]
            M._prism(lay, KIND, pt.get("col_look", "render_white"), ring, zb, zg + h_, P, top=False)
            M._abox(lay, KIND, pt.get("cap_look", "render_dark_grey"), q[0], q[1], zg + h_ - 0.25, P, 2.4 * r_ + 0.1, 2.4 * r_ + 0.1, 0.25,
                    math.atan2(t[1], t[0]))
        m = mid + out * dep / 2
        M._abox(lay, KIND, pt.get("top_look", "render_white"), m[0], m[1], zg + h_, P, w_, dep, 0.45, math.atan2(t[1], t[0]))
        if pt.get("rail"):
            z_ = zg + h_ + 0.45
            e0, e1 = mid - t * (w_ / 2 - 0.05) + out * (dep - 0.05), mid + t * (w_ / 2 - 0.05) + out * (dep - 0.05)
            M._balustrade(lay, c, e0, e1, out, z_, P, h=0.9, look=pt["rail"], pitch=0.22)
            for e_, s_ in ((e0, -1), (e1, 1)):
                M._balustrade(lay, c, e_, e_ - out * (dep - 0.1), t * s_, z_, P, h=0.9, look=pt["rail"], pitch=0.22)
    for cn in bl.get("canopies") or []:                          # a slate lean-to canopy over the ground floor
        a, b, out, t = faces[cn.get("face", "front")]
        p0, p1 = _point(F, cn.get("face", "front"), a, b, cn["from"]), _point(F, cn.get("face", "front"), a, b, cn["to"])
        dep, z_, rise = float(cn.get("depth", 1.2)), zg + float(cn.get("z", 2.9)), float(cn.get("rise", 0.5))
        e0, e1 = p0 + out * dep, p1 + out * dep
        lay.look("Roofs", cn.get("look", "slate_grey"), c[0], c[1], [P(*e0, z_), P(*e1, z_), P(*p1, z_ + rise), P(*p0, z_ + rise)],
                 np.array([*out, 2.0]), corners=True)
        M.rect(lay, cn.get("fascia", "trim_black"), c, e0, e1, z_ - 0.18, z_, out, P, 0.0)
        for e_, w_, s_ in ((e0, p0, -1), (e1, p1, 1)):
            lay.textured(KIND, wall, c[0], c[1], [P(*w_, z_), P(*e_, z_), P(*w_, z_ + rise)], np.array([*(t * s_), 0.0]), corners=False)
    return zr


def _spire(lay, F, bl, ze, c):
    """A slated spire on a tower block (T-103, Sulby Methodist Church; see the module docstring): `spire: {h, sides,
    over, look}`. sides 8 (default): an octagonal spire on the square tower, with a broach (a sloping triangle) at each
    of the tower's corners; sides 4: a plain pyramid. Its foot stands `over` metres beyond the walls (an eaves flare)
    at the wall top. 8 sides draw 12 triangles, 4 sides draw 4."""
    P = _P[0]
    sp = bl["spire"]
    u0, u1, v0, v1 = (float(x) for x in bl["rect"])
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    ov = float(sp.get("over", 0.2))
    hu, hv = (u1 - u0) / 2 + ov, (v1 - v0) / 2 + ov
    zt = ze + float(sp.get("h", 6.0))
    apex = F.w(um, vm)
    look = sp.get("look", "slate_dark")
    n = int(sp.get("sides", 8))
    if n == 4:
        ring = [F.w(um + a * hu, vm + b * hv) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    else:
        r = min(hu, hv)
        ring = [F.w(um + r * math.cos(2 * math.pi * k / n), vm + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        nrm = (a + b) / 2 - apex
        lay.look("Roofs", look, c[0], c[1], [P(*a, ze), P(*b, ze), P(*apex, zt)], np.array([*nrm, 0.6]), corners=False)
    if n == 8:                                                   # broaches over the tower's four corners
        zb = ze + (zt - ze) * 0.2
        r = min(hu, hv)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q = F.w(um + a * hu, vm + b * hv)
            e0, e1 = F.w(um + a * r, vm), F.w(um, vm + b * r)
            top = F.w(um + a * r * 0.62, vm + b * r * 0.62)
            lay.look("Roofs", look, c[0], c[1], [P(*e0, ze), P(*q, ze), P(*e1, ze), P(*top, zb)], np.array([*(q - apex), 1.0]),
                     corners=False)


def _rooflights(lay, F, bl, ze, c):
    """Flush roof lights on a gable roof (see the module docstring): a dark pane in a thin frame lying on the slope."""
    rf = bl.get("roof") or {}
    if not bl.get("rooflights") or rf.get("type", "gable") != "gable":
        return
    P = _P[0]
    u0, u1, v0, v1 = (float(x) for x in bl["rect"])
    tp = math.tan(math.radians(float(rf.get("pitch", 35.0))))
    ridge = rf.get("ridge", "u")
    for rl in bl["rooflights"]:
        at, s_, w, h = float(rl["at"]), float(rl["s"]), float(rl.get("w", 0.6)), float(rl.get("h", 0.9))
        sg, s0 = (1.0 if s_ >= 0 else -1.0), abs(s_)
        pts = []
        for da, ds in ((-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h)):
            hs = (s0 + ds) / math.sqrt(1 + tp * tp)              # horizontal run from the eaves line
            if ridge == "u":                                     # slopes face the front (v0) and the back (v1)
                xy = F.w(at + da, v0 + hs if sg > 0 else v1 - hs)
            else:                                                # slopes face the start (u0) and the end (u1)
                xy = F.w(u0 + hs if sg < 0 else u1 - hs, at + da)
            pts.append((xy, ze + hs * tp + 0.04))
        if (ridge == "u" and sg < 0) or (ridge != "u" and sg > 0):
            pts = pts[::-1]
        n_ = np.cross(np.array([*(pts[1][0] - pts[0][0]), pts[1][1] - pts[0][1]]),
                      np.array([*(pts[3][0] - pts[0][0]), pts[3][1] - pts[0][1]]))
        if n_[2] < 0:
            pts, n_ = pts[::-1], -n_
        lay.look("Roofs", rl.get("look", "trim_black"), c[0], c[1], [P(*xy, z) for xy, z in pts], n_, corners=True)


def _gates(lay, F, o, c):
    """Five-bar steel field gates (see the module docstring), drawn as square members on the ground."""
    P = _P[0]
    for gt in o.get("gates") or []:
        a, b = F.w(float(gt["u0"]), float(gt["v0"])), F.w(float(gt["u1"]), float(gt["v1"]))
        look, h = gt.get("look", "steel_grey"), float(gt.get("h", 1.15))
        za, zb = float(F.surface(a[0], a[1])[0]), float(F.surface(b[0], b[1])[0])
        for k in range(5):                                       # the five bars, closer together low down
            f = [0.12, 0.3, 0.48, 0.7, 1.0][k] * h
            M._strut(lay, KIND, look, a, za + f, b, zb + f, P, w=0.05)
        M._strut(lay, KIND, look, a, za + 0.12 * h, b, zb + h, P, w=0.05)       # the diagonal brace
        m_ = a + (b - a) * 0.5
        M._strut(lay, KIND, look, m_, (za + zb) / 2 + 0.12 * h, m_, (za + zb) / 2 + h, P, w=0.05)
        for e_, z_ in ((a, za), (b, zb)):                        # the stiles
            M._strut(lay, KIND, look, e_, z_ + 0.05, e_ + 1e-4, z_ + h + 0.05, P, w=0.07)
        pst = gt.get("post")
        if pst:                                                  # a square post, banded black and white
            e_ = a if int(pst.get("at", 1)) == 0 else b
            d_ = (b - a) / max(float(np.linalg.norm(b - a)), 1e-6)
            q = e_ + d_ * 0.18
            z_ = za if e_ is a else zb
            ph = float(pst.get("h", 1.4))
            M._abox(lay, KIND, pst.get("look", "score_white"), q[0], q[1], z_, P, 0.16, 0.16, ph, math.atan2(d_[1], d_[0]))
            for k in range(int(pst.get("bands", 2))):
                M._abox(lay, KIND, pst.get("band", "trim_black"), q[0], q[1], z_ + ph * (0.3 + 0.4 * k), P, 0.17, 0.17, ph * 0.2,
                        math.atan2(d_[1], d_[0]))


def _boxes(lay, F, o, c):
    P = _P[0]
    zg = F.g["top_ground"]
    for bx in o.get("boxes") or []:
        xy = F.w(bx["u"], bx["v"])
        sx, sy, sz = (float(x) for x in bx.get("size", [0.5, 0.5, 0.5]))
        M._abox(lay, KIND, bx.get("look", "render_white"), xy[0], xy[1], zg + float(bx.get("z", 0.0)), P, sx, sy, sz, F.hd)


def switched(sc, x):
    """x with every list item that names a scenery switch which is off left out, at any depth (`switch: key` stands
    while the key is on, `switch: "!key"` while it is off; landmarks.switched_on). Lets one block, chimney, box or
    opening of a landmark come and go with its own switch (15 Dec, landmark pass E), the rest of the entry unchanged."""
    from landmarks import switched_on
    if isinstance(x, dict):
        return {k: switched(sc, v) for k, v in x.items()}
    if isinstance(x, list):
        return [switched(sc, v) for v in x if not (isinstance(v, dict) and v.get("switch") and not switched_on(sc, v))]
    return x


def blocks(lm, it, poly, st, lay, surface, P):
    o = switched(lm.sc, it.get("model_opts") or {})
    _P[0] = P
    n = 0
    if o.get("base") == "wings":
        M.wings(lm, it, poly, st, lay, surface, P)
        n += 1
    F = Frame2(lm, poly, surface, o)
    for bl in o.get("blocks") or []:
        _block(lay, lm, F, bl, o, F.c)
        n += 1
    _boxes(lay, F, o, F.c)
    _gates(lay, F, o, F.c)
    nb = int(o.get("benches_n", 0))                              # picnic benches out front (u from, to; v in front, negative)
    if nb:
        u_a, u_b = o.get("benches_u", [0.0, 10.0])
        for k_ in range(nb):
            q = F.w(float(u_a) + (float(u_b) - float(u_a)) * (k_ + 0.5) / nb, -float(o.get("benches_out", 3.0)))
            kk, oo, _ = surface.station_offset(np.array([q[0]]), np.array([q[1]]))
            if abs(float(oo[0])) - lm.sc.half[int(kk[0])] < 1.2:
                continue
            M.bench(lay, F.c, q, F.hd, float(surface(q[0], q[1])[0]), P)
    return n
