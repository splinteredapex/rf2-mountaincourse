"""A building drawn on its own map outline, whatever its shape, with a designed front (15 Dec 2026, docs/landmarks/
parliament-square.md): config/landmarks.yaml `model: outline` (with `model_only: true`).

The `blocks` builder (pipeline/landmark_pubs.py) draws rectangles in a frame square to the road; it cannot follow a
curved front. Ramsey Town Hall's front is a curve of three straight runs round the north side of Parliament Square,
and the shops beside it carry the same curve on. Here the walls follow every edge of the footprint, and the edges that
face the road (or the square) carry the designed front, bay by bay:

    eave: m above the highest ground          wall: look above `ground.h`; ground: {look, h} the ground floor's look
    plinth: {look, h}                         front_min: an edge is a front when its outward normal . to_road >= this
    front_near: [[e, n], ...]                 or: only the edges within near_m of these points are fronts (British
                                              National Grid metres, as landmarks.csv e, n: the same in a lap and a section)
    bay_m: window spacing along a front       corner_m: no opening nearer a corner than this
    floors: [{z, h, w, kind: window | arched | shop | arcade | door, style, frame, recess: {look, pad},
              balcony: {look, floor, depth, h}, every: n (every n-th bay), skip_first, skip_last}]
    bands: [{z, h, look, proj}]               panels: [{z, size, look, every}] (a frieze of square panels)
    strips: [{look, w, z0, z1, every, out_m}] upright strips between the bays (downpipes; T-044, St Ninian's)
    roof: {type: mansard | flat, inset, rise, look, top} the mansard's steep slope runs in `inset` m and up `rise`
    dormers: {every, w, h, style, cheek, z: up the slope (share), top}
    centre: {near: [e, n], w, depth, top, pitch, look, pediment, coping, clock: {z, r}, arch: {w, h, z}, door: {w, h}}
            a projecting entrance bay with a pediment, a clock in the pediment and a tall round-headed window

MEASURED: the outline (map). SEEN / ESTIMATED: per landmark in its config notes and docs/landmarks/<name>.md. Parts use
the helpers of pipeline/landmark_models.py (textured wall families, the drawn-window atlas), so it adds no material.
"""
from __future__ import annotations

import math

import numpy as np
import shapely

import landmark_models as M

KIND = M.KIND


def _inset(ext, d):
    """Each vertex of a counter-clockwise outline moved d metres inwards along its mitre (clamped at sharp corners)."""
    n = len(ext)
    out = []
    for k in range(n):
        a, b, c = ext[k - 1], ext[k], ext[(k + 1) % n]
        t0, t1 = (b - a) / max(np.linalg.norm(b - a), 1e-9), (c - b) / max(np.linalg.norm(c - b), 1e-9)
        n0, n1 = np.array([t0[1], -t0[0]]), np.array([t1[1], -t1[0]])
        m = n0 + n1
        dd = 1.0 + float(np.dot(n0, n1))
        v = -m / dd if dd > 0.3 else -m / max(np.linalg.norm(m), 1e-9) * 1.8
        out.append(b + v * d)
    return np.array(out)


def _fronts(g, o, ext):
    """Indices of the edges that carry the designed front."""
    n = len(ext)
    idx = []
    near = o.get("front_near")
    for k in range(n):
        a, b = ext[k], ext[(k + 1) % n]
        ln = float(np.linalg.norm(b - a))
        if ln < 1.5:
            continue
        t = (b - a) / ln
        out = np.array([t[1], -t[0]])
        if near:
            mid = (a + b) / 2
            if min(float(np.linalg.norm(mid - np.asarray(p, float))) for p in near) <= float(o.get("near_m", 6.0)):
                idx.append(k)
        elif float(np.dot(out, g["to_road"])) >= float(o.get("front_min", 0.25)):
            idx.append(k)
    return idx


def _cross(u, v):
    return float(u[0] * v[1] - u[1] * v[0])


def _bays(ln, bay, corner):
    """Centres of the bays along an edge ln long."""
    room = ln - 2 * corner
    if room < 0.8:
        return []
    k = max(1, int(round(room / bay)))
    return [corner + room * (i + 0.5) / k for i in range(k)]


def outline(lm, it, poly, st, lay, surface, P):
    o = it.get("model_opts") or {}
    g = M.geom_of(lm, poly, surface)
    ext = g["ext"]
    if not shapely.Polygon(ext).exterior.is_ccw:              # counter-clockwise: each edge's outward is (t1, -t0)
        ext = ext[::-1]
    c = (g["cx"], g["cy"])
    zb, zg = g["base"], g["top_ground"]
    ze = zg + float(o.get("eave", 7.0))
    wall = o.get("wall", "render_white")
    gr = o.get("ground") or {}
    gl, gh = gr.get("look", wall), float(gr.get("h", 0.0))
    n = len(ext)
    fronts = set(_fronts(g, o, ext))
    centre = o.get("centre")
    cpt = np.asarray(centre["near"], float) if centre else None
    for k in range(n):                                            # walls (two-tone: ground floor, upper)
        a, b = ext[k], ext[(k + 1) % n]
        ln = float(np.linalg.norm(b - a))
        if ln < 0.05:
            continue
        t = (b - a) / ln
        out = np.array([t[1], -t[0]])
        if gh > 0 and k in fronts:
            M.rect(lay, gl, c, a, b, zb, zg + gh, out, P, 0.0)
            M.rect(lay, wall, c, a, b, zg + gh, ze, out, P, 0.0)
        else:
            M.rect(lay, wall if k not in fronts or gh <= 0 else gl, c, a, b, zb, ze, out, P, 0.0)
        pl = o.get("plinth")
        if pl and k in fronts:
            M.rect(lay, pl.get("look", "trim_black"), c, a, b, zb, zg + float(pl.get("h", 0.4)), out, P, 0.02)
    # ---- the designed front, edge by edge
    bay, corner = float(o.get("bay_m", 4.0)), float(o.get("corner_m", 1.0))
    frame, wstyle = o.get("frame", "frame_white"), o.get("window_style", "sash_white")
    for k in sorted(fronts):
        a, b = ext[k], ext[(k + 1) % n]
        ln = float(np.linalg.norm(b - a))
        t = (b - a) / ln
        out = np.array([t[1], -t[0]])
        cs = _bays(ln, bay, corner)
        if centre is not None:                                    # no window where the centre bay stands
            s_c = float(np.dot(cpt - a, t))
            off = abs(float(np.dot(cpt - a, out)))
            if -2 <= s_c <= ln + 2 and off < 4.0:
                half = float(centre.get("w", 6.0)) / 2 + 0.6
                cs = [s for s in cs if abs(s - s_c) > half]
        for bd in o.get("bands") or []:
            z0, h = zg + float(bd["z"]), float(bd.get("h", 0.25))
            if bd.get("proj"):
                pr = float(bd["proj"])
                m = (a + b) / 2 + out * pr / 2
                M._abox(lay, KIND, bd.get("look", "sill_stone"), m[0], m[1], z0, P, ln + 2 * pr, pr, h, math.atan2(t[1], t[0]))
            else:
                M.rect(lay, bd.get("look", "trim_black"), c, a, b, z0, z0 + h, out, P, float(bd.get("out_m", 0.03)))
        for pn in o.get("panels") or []:                          # a frieze of square panels between the bays
            sz = float(pn.get("size", 0.45))
            ev = float(pn.get("every", bay / 2))
            for s in np.arange(corner + ev / 2, ln - corner, ev):
                mid = a + t * float(s)
                M.rect(lay, pn.get("look", "render_dark_grey"), c, mid - t * sz / 2, mid + t * sz / 2, zg + float(pn["z"]) - sz / 2,
                       zg + float(pn["z"]) + sz / 2, out, P, 0.04)
        for fl in o.get("floors") or []:
            every = int(fl.get("every", 1))
            for i, s in enumerate(cs):
                if i % every:
                    continue
                if (fl.get("skip_first") and i == 0) or (fl.get("skip_last") and i == len(cs) - 1):
                    continue
                mid = a + t * s
                z0 = zg + float(fl.get("z", 0.9))
                w, h = float(fl.get("w", 1.2)), float(fl.get("h", 1.6))
                kind = fl.get("kind", "window")
                fr = fl.get("frame", frame)
                rc = fl.get("recess")
                if rc:                                            # a recessed panel (or arch) behind the opening
                    pad = float(rc.get("pad", 0.3))
                    top = z0 + h + (w / 2 + pad if kind in ("arched", "arcade") else pad)
                    M.rect(lay, rc.get("look", "render_dark_grey"), c, mid - t * (w / 2 + pad), mid + t * (w / 2 + pad),
                           z0 - float(rc.get("below", 0.15)), top - (w / 2 + pad if kind in ("arched", "arcade") else 0.0), out, P, 0.015)
                    if kind in ("arched", "arcade"):
                        M.arch_head(lay, c, mid, t, out, z0 + h, w + 2 * pad - 0.18, P, rc.get("look", "render_dark_grey"),
                                    rc.get("look", "render_dark_grey"), 0.01, 5)
                if kind == "shop":
                    M.rect(lay, fr, c, mid - t * (w / 2 + 0.1), mid + t * (w / 2 + 0.1), z0 - 0.1, z0 + h + 0.1, out, P, 0.03)
                    M.rect(lay, "win:" + fl.get("style", "shopfront"), c, mid - t * w / 2, mid + t * w / 2, z0, z0 + h, out, P, 0.05)
                elif kind == "door":
                    M.door(lay, c, mid, t, out, z0, P, fl.get("look", "door"), fr, w=w, h=h, fanlight=bool(fl.get("fanlight", True)))
                elif kind in ("arched", "arcade"):
                    if kind == "arcade":                          # an open arch: a dark shop front in it
                        M.rect(lay, "win:" + fl.get("style", "shopfront"), c, mid - t * w / 2, mid + t * w / 2, z0, z0 + h, out, P, 0.04)
                    else:
                        M.window(lay, c, mid, t, out, z0, w, h, P, fr, style=fl.get("style", wstyle), sill=bool(fl.get("sill", True)),
                                 sill_look=fl.get("sill_look", "sill_stone"))
                    M.arch_head(lay, c, mid, t, out, z0 + h, w, P, fr, fl.get("hood", fr), float(fl.get("hood_w", 0.06)), 6)
                else:
                    M.window(lay, c, mid, t, out, z0, w, h, P, fr, style=fl.get("style", wstyle), sill=bool(fl.get("sill", True)),
                             sill_look=fl.get("sill_look", "sill_stone"))
                bc = fl.get("balcony")
                if bc:                                            # a small iron balcony on a stone slab
                    dep, bw = float(bc.get("depth", 0.45)), w + float(bc.get("extra", 0.4))
                    zf = z0 + float(bc.get("floor", -0.05))
                    q = mid + out * dep / 2
                    M._abox(lay, KIND, bc.get("slab", "sill_stone"), q[0], q[1], zf - 0.12, P, bw, dep, 0.12, math.atan2(t[1], t[0]))
                    e0, e1 = mid - t * bw / 2 + out * dep, mid + t * bw / 2 + out * dep
                    M._balustrade(lay, c, e0, e1, out, zf, P, h=float(bc.get("h", 0.9)), look=bc.get("look", "trim_black"),
                                  pitch=float(bc.get("pitch", 0.22)))
                    for e_, s_ in ((e0, -1), (e1, 1)):
                        M._balustrade(lay, c, e_, e_ - out * (dep - 0.03), t * s_, zf, P, h=float(bc.get("h", 0.9)),
                                      look=bc.get("look", "trim_black"), pitch=float(bc.get("pitch", 0.22)))
        for sp in o.get("strips") or []:                          # downpipes between the bays (T-044, St Ninian's)
            sw, ev = float(sp.get("w", 0.14)), int(sp.get("every", 1))
            z0, z1 = zg + float(sp.get("z0", 0.0)), zg + float(sp.get("z1", float(o.get("eave", 7.0))))
            for i in range(len(cs) - 1):
                if i % ev:
                    continue
                mid = a + t * ((cs[i] + cs[i + 1]) / 2)
                M.rect(lay, sp.get("look", "sign_blue"), c, mid - t * sw / 2, mid + t * sw / 2, z0, z1, out, P,
                       float(sp.get("out_m", 0.06)))
    # ---- roof
    rf = o.get("roof") or {"type": "flat"}
    zt = ze
    if rf.get("type") == "mansard":
        d, rise = float(rf.get("inset", 1.4)), float(rf.get("rise", 2.6))
        inn = _inset(ext, d)
        for k in range(n):
            a, b, a2, b2 = ext[k], ext[(k + 1) % n], inn[k], inn[(k + 1) % n]
            t = (b - a) / max(np.linalg.norm(b - a), 1e-9)
            out = np.array([t[1], -t[0]])
            lay.look("Roofs", rf.get("look", "slate_grey"), c[0], c[1], [P(*a, ze), P(*b, ze), P(*b2, ze + rise), P(*a2, ze + rise)],
                     np.array([*out, d / rise]), corners=True)
        zt = ze + rise
        top = shapely.Polygon(inn)
        if top.is_valid and top.area > 1.0:
            for tri in shapely.constrained_delaunay_triangles(top).geoms:
                q = np.asarray(tri.exterior.coords)[:3, :2]
                if _cross(q[1] - q[0], q[2] - q[1]) < 0:
                    q = q[::-1]
                lay.look("Roofs", rf.get("top", "felt_dark"), c[0], c[1], [P(*p, zt) for p in q], np.array([0, 0, 1.0]), corners=False)
        dm = o.get("dormers")
        if dm:
            ev = int(dm.get("every", 1))
            for k in sorted(fronts):
                a, b = ext[k], ext[(k + 1) % n]
                ln = float(np.linalg.norm(b - a))
                t = (b - a) / ln
                out = np.array([t[1], -t[0]])
                cs = _bays(ln, bay, corner + 0.4)
                if centre is not None:
                    s_c = float(np.dot(cpt - a, t))
                    if abs(float(np.dot(cpt - a, out))) < 4.0:
                        cs = [s for s in cs if abs(s - s_c) > float(centre.get("w", 6.0)) / 2 + 0.6]
                for i, s in enumerate(cs):
                    if i % ev:
                        continue
                    _dormer(lay, c, a + t * s, t, out, ze, d, rise, P, dm)
    elif rf.get("type") == "flat":
        top = shapely.Polygon(ext)
        if top.is_valid:
            for tri in shapely.constrained_delaunay_triangles(top).geoms:
                q = np.asarray(tri.exterior.coords)[:3, :2]
                if _cross(q[1] - q[0], q[2] - q[1]) < 0:
                    q = q[::-1]
                lay.look("Roofs", rf.get("look", "felt_dark"), c[0], c[1], [P(*p, ze) for p in q], np.array([0, 0, 1.0]), corners=False)
    if centre is not None:
        _centre(lay, c, ext, cpt, zb, zg, ze, zt, P, centre)
    return 1


def _dormer(lay, c, base, t, out, ze, d, rise, P, dm):
    """A flat-topped dormer standing on the mansard's steep slope: window face, slate cheeks, a lead top."""
    w, h = float(dm.get("w", 1.1)), float(dm.get("h", 1.3))
    xf = d * float(dm.get("z", 0.3))                            # in from the wall face
    z0 = ze + rise * xf / d
    z1 = min(z0 + h, ze + rise - 0.1)
    xb = d * (z1 - ze) / rise + 0.15                            # where the slope meets the dormer's top
    f = base - out * xf
    bk = base - out * min(xb, d)
    M.rect(lay, "win:" + dm.get("style", "sash_white"), c, f - t * w / 2, f + t * w / 2, z0 + 0.12, z1 - 0.12, out, P, 0.01)
    M.rect(lay, dm.get("frame", "frame_white"), c, f - t * (w / 2 + 0.12), f + t * (w / 2 + 0.12), z0, z1, out, P, -0.01)
    cheek = dm.get("cheek", "slate_grey")
    for s_ in (-1, 1):
        e = t * s_ * (w / 2 + 0.12)
        pts = [P(*(f + e), z0), P(*(bk + e), z1), P(*(f + e), z1)]
        lay.look(KIND, cheek, c[0], c[1], pts if s_ > 0 else pts[::-1], np.array([*(t * s_), 0.0]), corners=False)
    q0, q1 = f - t * (w / 2 + 0.2) + out * 0.1, f + t * (w / 2 + 0.2) + out * 0.1
    lay.look("Roofs", dm.get("top", "lead_grey"), c[0], c[1], [P(*q0, z1), P(*q1, z1), P(*(q1 - out * (xb - xf + 0.1)), z1 + 0.06),
                                                             P(*(q0 - out * (xb - xf + 0.1)), z1 + 0.06)], np.array([0, 0, 1.0]))


def _centre(lay, c, ext, cpt, zb, zg, ze, zt, P, o):
    """The entrance bay: a box standing `depth` proud of the wall at the outline's point nearest `near`, facing out of
    the corner there, up to `top` m with a pediment carrying a clock; a tall round-headed window over the door."""
    n = len(ext)
    best = None
    for k in range(n):                                          # the nearest point of the outline, and its outward
        a, b = ext[k], ext[(k + 1) % n]
        ln = float(np.linalg.norm(b - a))
        if ln < 1e-6:
            continue
        t = (b - a) / ln
        s = min(max(float(np.dot(cpt - a, t)), 0.0), ln)
        q = a + t * s
        dist = float(np.linalg.norm(q - cpt))
        if best is None or dist < best[0]:
            best = (dist, q, k, s, ln)
    _, q, k, s, ln = best
    a, b = ext[k], ext[(k + 1) % n]
    t = (b - a) / np.linalg.norm(b - a)
    out = np.array([t[1], -t[0]])
    if s < 0.5 or s > ln - 0.5:                                 # at a corner: face out of it (the bisector)
        j = (k + 1) % n if s > ln - 0.5 else (k - 1) % n
        a2, b2 = ext[j], ext[(j + 1) % n]
        t2 = (b2 - a2) / np.linalg.norm(b2 - a2)
        out = out + np.array([t2[1], -t2[0]])
        out = out / np.linalg.norm(out)
        t = np.array([-out[1], out[0]])
    w, dep = float(o.get("w", 6.0)), float(o.get("depth", 1.0))
    top = zg + float(o.get("top", 9.0))
    look = o.get("look", "render_white")
    hd = math.atan2(t[1], t[0])
    m = q + out * (dep / 2 - 0.6)                               # the box runs back into the building
    M._abox(lay, KIND, look, m[0], m[1], zb, P, w, dep + 1.2, top - zb, hd)
    face = q + out * dep
    for bd in o.get("bands") or []:
        M.rect(lay, bd.get("look", "sill_stone"), c, face - t * (w / 2 + 0.05), face + t * (w / 2 + 0.05), zg + float(bd["z"]),
               zg + float(bd["z"]) + float(bd.get("h", 0.25)), out, P, 0.04)
    pr = math.radians(float(o.get("pitch", 28.0)))
    rise = (w / 2) * math.tan(pr)
    pl = o.get("pediment", look)
    e0, e1 = face - t * (w / 2), face + t * (w / 2)
    back = face - out * (dep + 1.2)
    lay.look(KIND, pl, c[0], c[1], [P(*e0, top), P(*e1, top), P(*face, top + rise)], np.array([*out, 0.0]), corners=False)
    for s_ in (-1, 1):                                          # the pediment's two slopes, coped
        p0, p1 = face + t * s_ * (w / 2 + 0.15) + out * 0.15, back + t * s_ * (w / 2 + 0.15)
        pts = [P(*p0, top - 0.08), P(*p1, top - 0.08), P(*(back), top + rise + 0.05), P(*(face + out * 0.15), top + rise + 0.05)]
        lay.look("Roofs", o.get("coping", "sill_stone"), c[0], c[1], pts if s_ < 0 else pts[::-1], np.array([*(t * s_), 1.5]))
    lay.look(KIND, pl, c[0], c[1], [P(*(back + t * (w / 2)), top), P(*(back - t * (w / 2)), top), P(*back, top + rise)],
             np.array([*(-out), 0.0]), corners=False)
    cl = o.get("clock")
    if cl:                                                      # a clock: white face in a dark ring, two hands
        zc, r = top + float(cl.get("z", rise * 0.42)), float(cl.get("r", 0.55))
        _disc(lay, c, face, t, out, zc, r + 0.09, P, cl.get("ring", "trim_black"), 0.05)
        _disc(lay, c, face, t, out, zc, r, P, cl.get("face", "score_white"), 0.07)
        M.rect(lay, "trim_black", c, face - t * 0.025, face + t * 0.025, zc, zc + r * 0.75, out, P, 0.09)
        M.rect(lay, "trim_black", c, face, face + t * r * 0.55, zc - 0.025, zc + 0.025, out, P, 0.09)
    ar = o.get("arch")
    if ar:                                                      # the tall round-headed window over the door
        aw, ah, az = float(ar.get("w", 2.6)), float(ar.get("h", 3.0)), zg + float(ar.get("z", 3.6))
        M.rect(lay, ar.get("surround", "render_dark_grey"), c, face - t * (aw / 2 + 0.3), face + t * (aw / 2 + 0.3), az - 0.3, az + ah, out, P, 0.02)
        M.arch_head(lay, c, face, t, out, az + ah, aw + 0.6, P, ar.get("surround", "render_dark_grey"), ar.get("surround", "render_dark_grey"), 0.01, 7)
        M.window(lay, c, face, t, out, az, aw, ah, P, ar.get("frame", "trim_black"), style=ar.get("style", "modern_dark"), sill=False)
        M.arch_head(lay, c, face, t, out, az + ah, aw, P, ar.get("frame", "trim_black"), ar.get("frame", "trim_black"), 0.08, 7)
    dr = o.get("door")
    if dr:
        dw, dh = float(dr.get("w", 2.4)), float(dr.get("h", 2.6))
        M.rect(lay, dr.get("frame", "trim_black"), c, face - t * (dw / 2 + 0.12), face + t * (dw / 2 + 0.12), zg, zg + dh + 0.12, out, P, 0.03)
        M.rect(lay, "win:" + dr.get("style", "shopfront"), c, face - t * dw / 2, face + t * dw / 2, zg, zg + dh, out, P, 0.05)
    sg = o.get("sign")
    if sg and M.brand_image(sg.get("image")):                   # a name board over the door (T-054: Ramsey Town Hall)
        M.brand_at(lay, c, face, t, out, zg + float(sg.get("z", 2.95)), float(sg.get("h", 0.55)), sg["image"], P,
                   max_w=sg.get("max_w", w - 0.4), off=0.07)


def _disc(lay, c, mid, t, out, zc, r, P, look, off):
    m = mid + out * off
    pts = [P(*(m + t * r * math.cos(2 * math.pi * k / 16)), zc + r * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    lay.look(KIND, look, c[0], c[1], pts, np.array([*out, 0.0]), corners=False)
