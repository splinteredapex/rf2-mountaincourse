"""The Quarterbridge pub (config/landmarks.yaml `model: quarterbridge`, model_only), rebuilt from photographs and the
onboard films (14 Dec 2026, Chris: "a really iconic building ... I don't think we've nailed the modelling of it").

The building is three parts, not one hipped block on the whole mapped footprint (docs/landmarks/quarterbridge.md):

- main block: two storeys of cream render under a hipped slate roof, its long front facing north-north-west across
  the junction (three 6-over-6 sashes over the ground floor), its blank east end facing the riders coming down
  Quarterbridge Road with OKELL'S / FINE ALES painted on it (2023 onboard 55.6-56.8 s);
- west wing: a taller Victorian block whose whole front is one canted bay (two lights on the face, one on each
  splay), tall square-headed sashes on the ground floor between pilasters, round-headed sashes in moulded surrounds
  above a navy string course, a bracketed eaves cornice and its own hipped slate roof with red ridge and hip tiles
  (photographs 2011, 2018);
- rear: a flat-roofed extension along the south side, about one tall storey, a tall rendered stack against the main
  block's south wall (2023 onboard 56.3 s: the lower block and the stack left of the east end).

The front also has a flat-roofed bar front with a wide four-light window under a dark canopy, the name in black
Roman capitals over the door at the east end, a low rendered yard wall with navy coping and white railings at the
north-east corner, gooseneck lamps, navy plinth, sills and gutters.

Every dimension is in model_opts (metres; `a` along the front from the footprint's east end towards the west, `n`
from the front of the bay backwards, so n <= 0), so a photograph can correct it without touching code. MEASURED: the
footprint (map) and the front's bearing. SEEN: the parts, their order, the openings, colours and lettering. ESTIMATED:
every height and depth (scaled off the photographs), the rear's height, the yard's extent.
"""
from __future__ import annotations

import math

import numpy as np
import shapely

from landmark_models import (KIND, _abox, _brand_aspect, arch_head, brand_at, brand_image, chimney, door, geom_of,
                             letters, rect, window)


def _tan(out):
    """The wall's along direction for an outward normal, as landmark_models.rect and window expect it."""
    return np.array([-out[1], out[0]])


def hip_roof(lay, look, c, eave_pts, r0, r1, ze, zr, P, ridge_look=None, ridge_w=0.13):
    """A hipped roof over a convex plan (2D points in order) with its ridge from r0 to r1 (2D; equal for a pyramid):
    an edge running along the ridge rises to both ridge ends, every other edge to the nearer end. The faces are
    planar when the ridge sits half the plan's width in from each side. ridge_look: tiles along the ridge and every
    hip (the wing's red ridge and hip tiles, photograph 2018). Returns the hip lines."""
    pts = [np.asarray(p, float) for p in eave_pts]
    r0, r1 = np.asarray(r0, float), np.asarray(r1, float)
    rd = r1 - r0
    rl = float(np.linalg.norm(rd))
    rdir = rd / rl if rl > 1e-6 else np.array([1.0, 0.0])
    cen = np.mean(pts, axis=0)
    hips = []
    for k in range(len(pts)):
        a, b = pts[k], pts[(k + 1) % len(pts)]
        e = b - a
        el = float(np.linalg.norm(e))
        if el < 1e-6:
            continue
        along = rl > 0.05 and abs(float(np.dot(e / el, rdir))) > 0.9 and el > rl * 0.8
        if along:
            ra = r0 if np.linalg.norm(a - r0) < np.linalg.norm(a - r1) else r1
            rb = r1 if ra is r0 else r0
            face = [P(*a, ze), P(*b, ze), P(*rb, zr), P(*ra, zr)]
        else:
            m = (a + b) / 2
            rr = r0 if np.linalg.norm(m - r0) <= np.linalg.norm(m - r1) else r1
            face = [P(*a, ze), P(*b, ze), P(*rr, zr)]
        out2 = (a + b) / 2 - cen
        nrm = np.array([*(out2 / max(np.linalg.norm(out2), 1e-9)), 1.0])
        lay.look("Roofs", look, c[0], c[1], face, nrm, corners=False)
        rr_a = r0 if np.linalg.norm(a - r0) < np.linalg.norm(a - r1) else r1
        hips.append((a, rr_a))
    if ridge_look:                                          # tiles along every hip and the ridge
        lines = [(a, ze, rr, zr) for a, rr in hips] + ([(r0, zr, r1, zr)] if rl > 0.05 else [])
        for p0, z0, p1, z1 in lines:
            d = p1 - p0
            dl = float(np.linalg.norm(d))
            if dl < 1e-6:
                continue
            nn = np.array([-d[1], d[0]]) / dl
            for s in (1, -1):                               # a shallow inverted V along the line
                q0, q1 = p0 + nn * s * ridge_w, p1 + nn * s * ridge_w
                face = [P(*p0, z0 + 0.08), P(*p1, z1 + 0.08), P(*q1, z1 - 0.02), P(*q0, z0 - 0.02)]
                lay.look("Roofs", ridge_look, c[0], c[1], face, np.array([*(nn * s), 1.0]), corners=False)
    return hips


def _soffit(lay, look, c, wall_pts, eave_pts, ze, P):
    """The underside of an overhang: a ring of quads from the wall line out to the eaves, facing down."""
    for k in range(len(wall_pts)):
        a, b = wall_pts[k], wall_pts[(k + 1) % len(wall_pts)]
        ea, eb = eave_pts[k], eave_pts[(k + 1) % len(eave_pts)]
        lay.look("Roofs", look, c[0], c[1], [P(*a, ze), P(*ea, ze), P(*eb, ze), P(*b, ze)][::-1],
                 np.array([0.0, 0.0, -1.0]), corners=False)


def _offset(pts, d):
    """A convex plan pushed out by d (mitred corners)."""
    poly = shapely.Polygon(pts)
    big = poly.buffer(d, join_style="mitre", mitre_limit=3.0)
    ring = np.asarray(big.exterior.coords)[:-1, :2]
    # keep the original order and count: for each original vertex, the offset vertex nearest to it
    return [ring[int(np.argmin(np.linalg.norm(ring - np.asarray(p), axis=1)))] for p in pts]


def _walls(lay, look, c, pts, z0, z1, P, skip=()):
    """Upright walls round a convex plan; returns [(a, b, out, t, length)] for each side, skip: side indices left out."""
    cen = np.mean(pts, axis=0)
    sides = []
    for k in range(len(pts)):
        a, b = np.asarray(pts[k], float), np.asarray(pts[(k + 1) % len(pts)], float)
        ln = float(np.linalg.norm(b - a))
        if ln < 1e-6:
            continue
        t = (b - a) / ln
        out = np.array([t[1], -t[0]])
        if float(np.dot(out, (a + b) / 2 - cen)) < 0:
            out, a, b, t = -out, b, a, -t
        if k not in skip:
            rect(lay, look, c, a, b, z0, z1, out, P, 0.0)
        sides.append((a, b, out, t, ln))
    return sides


def quarterbridge(lm, it, poly, st, lay, surface, P):
    o = it.get("model_opts") or {}
    g = geom_of(lm, poly, surface)
    c = (g["cx"], g["cy"])
    fb = math.radians(float(o.get("front_bearing_deg", 340.0)))
    v = np.array([math.sin(fb), math.cos(fb)])                  # out of the north front
    u = np.array([math.sin(fb - math.pi / 2), math.cos(fb - math.pi / 2)])   # along the front, east end -> west end
    ext = g["ext"]
    cen = np.array([g["cx"], g["cy"]])
    a_ = (ext - cen) @ u
    n_ = (ext - cen) @ v
    origin = cen + u * float(a_.min()) + v * float(n_.max())

    def pt(a, n):
        return origin + u * float(a) + v * float(n)

    def zs(*xy):
        arr = np.asarray(xy, float).reshape(-1, 2)
        return surface(arr[:, 0], arr[:, 1])

    wall = o.get("wall", "render_pale_cream")
    navy, white, black = o.get("trim", "sign_blue"), o.get("frame", "frame_white"), "trim_black"
    slate = o.get("roof", "slate_grey")
    n_faces = 0

    # ------------------------------------------------------------------ main block
    mb = o.get("main", {})
    ma0, ma1 = mb.get("a", [1.2, 12.1])
    mn0, mn1 = mb.get("n", [-10.0, -1.7])                        # back, front
    mpts = [pt(ma0, mn1), pt(ma1, mn1), pt(ma1, mn0), pt(ma0, mn0)]
    zg = float(max(zs(pt(ma0, mn1), pt(ma1, mn1)).max(), zs(pt(ma0, (mn0 + mn1) / 2)).max()))
    zb = float(zs(*mpts).min()) - 0.3
    ze = zg + float(mb.get("eave_m", 6.0))
    sides = _walls(lay, wall, c, mpts, zb, ze, P)
    # side 0: front (north), 1: west (against the wing), 2: back (south), 3: east end
    front, east = sides[0], sides[3]
    for a, b, out, t, ln in (front, east, sides[2]):            # navy plinth, and the gutter line
        rect(lay, navy, c, a, b, zb, zg + 0.4, out, P, 0.02)
    for a, b, out, t, ln in sides:
        rect(lay, navy if a is front[0] else o.get("east_gutter", navy), c, a, b, ze - (0.2 if a is front[0] else 0.14), ze,
             out, P, 0.04)
    ov = float(mb.get("overhang_m", 0.3))
    W2 = abs(mn1 - mn0) / 2
    rise = W2 * math.tan(math.radians(float(mb.get("pitch_deg", 32.0))))
    mid_n = (mn0 + mn1) / 2
    r0, r1 = pt(ma0 + W2, mid_n), pt(ma1 - W2, mid_n)
    eave_m = _offset(mpts, ov)
    hip_roof(lay, slate, c, eave_m, r0, r1, ze, ze + rise, P, ridge_look=o.get("main_ridge", "slate_dark"), ridge_w=0.1)
    _soffit(lay, navy, c, mpts, eave_m, ze, P)
    n_faces += 1

    # north front: three first-floor sashes, the door and the name at the east end, the bar front, a side door
    fa, fb_, fout, ft, fl = front                                # fa: the east end of the front (a = ma0)

    def fpt(a, off=0.0):                                         # a point on the front wall at `a` (pt frame)
        return pt(a, mn1) + v * off
    ft_ = _tan(v)
    for a in mb.get("sashes_a", [3.8, 6.9, 10.3]):
        window(lay, c, fpt(a), ft_, v, zg + float(mb.get("sash_sill_m", 3.95)), 0.95, 1.45, P, white,
               style=o.get("sash_style", "sash_white"), sill_look=navy)
    dd = mb.get("door", {"a": 3.6, "w": 0.95, "h": 2.2})
    door(lay, c, fpt(float(dd["a"])), ft_, v, zg, P, dd.get("look", "door"), white, w=float(dd["w"]), h=float(dd["h"]))
    nm = mb.get("name", {"a": 3.4, "z": 3.05, "h": 0.33, "image": "qb_name"})
    if brand_image(nm.get("image")):
        brand_at(lay, c, fpt(float(nm["a"])), ft_, v, zg + float(nm["z"]), float(nm["h"]), nm["image"], P, max_w=4.4, off=0.07)
    else:
        letters(lay, c, fpt(float(nm["a"])), ft_, v, zg + float(nm["z"]), float(nm["h"]), "THE QUARTERBRIDGE", black, P, off=0.07)
    bf = mb.get("bar", {"a": [5.9, 10.6], "depth": 1.0, "h": 3.0, "canopy_a": [3.0, 11.0], "canopy_out": 0.9})
    b0, b1 = bf["a"]
    bd, bh = float(bf["depth"]), float(bf["h"])
    bpts = [pt(b0, mn1 + bd), pt(b1, mn1 + bd), pt(b1, mn1), pt(b0, mn1)]
    _walls(lay, wall, c, bpts, zb, zg + bh, P, skip=(2,))
    q0, q1 = pt(b0 + 0.35, mn1 + bd), pt(b1 - 0.35, mn1 + bd)
    nl = 4
    for k in range(nl):                                          # the wide four-light window
        x0 = q0 + (q1 - q0) * k / nl + ft_ * 0.04
        x1 = q0 + (q1 - q0) * (k + 1) / nl - ft_ * 0.04
        rect(lay, "win:" + bf.get("window", "casement_white"), c, x0, x1, zg + 1.0, zg + 2.65, v, P, 0.03)
        rect(lay, white, c, x1, x1 + ft_ * 0.08, zg + 1.0, zg + 2.65, v, P, 0.04)
    rect(lay, white, c, q0 - ft_ * 0.08, q1 + ft_ * 0.08, zg + 0.92, zg + 1.0, v, P, 0.04)
    rect(lay, white, c, q0 - ft_ * 0.08, q1 + ft_ * 0.08, zg + 2.65, zg + 2.75, v, P, 0.04)
    rect(lay, navy, c, pt(b0, mn1 + bd), pt(b1, mn1 + bd), zb, zg + 0.4, v, P, 0.02)
    ca0, ca1 = bf.get("canopy_a", [3.0, 11.0])
    co = float(bf.get("canopy_out", 0.9))
    cm = (pt(ca0, mn1) + pt(ca1, mn1)) / 2 + v * (bd + co) / 2
    _abox(lay, KIND, black, cm[0], cm[1], zg + bh - 0.05, P, ca1 - ca0, bd + co, 0.2, math.atan2(u[1], u[0]))
    lay.look("Roofs", "flashing_lead", c[0], c[1], [P(*pt(b0, mn1), zg + bh), P(*pt(b1, mn1), zg + bh),
                                                    P(*pt(b1, mn1 + bd), zg + bh), P(*pt(b0, mn1 + bd), zg + bh)][::-1],
             np.array([0.0, 0.0, 1.0]), corners=False)
    lm_ = bf.get("ledge", {"a": [5.9, 11.4], "out": 0.45, "h": 0.5})  # the navy-topped ledge under the window
    lq = (pt(lm_["a"][0], mn1 + bd) + pt(lm_["a"][1], mn1 + bd)) / 2 + v * float(lm_["out"]) / 2
    _abox(lay, KIND, wall, lq[0], lq[1], zg - 0.2, P, lm_["a"][1] - lm_["a"][0], float(lm_["out"]), float(lm_["h"]) + 0.1,
          math.atan2(u[1], u[0]), top=False)
    _abox(lay, KIND, navy, lq[0], lq[1], zg + float(lm_["h"]) - 0.1, P, lm_["a"][1] - lm_["a"][0] + 0.06,
          float(lm_["out"]) + 0.06, 0.12, math.atan2(u[1], u[0]))
    sd = mb.get("side_door_a", 11.4)
    if sd is not None:
        door(lay, c, fpt(float(sd)), ft_, v, zg, P, "door", white, w=0.8, h=2.0, fanlight=False)
        window(lay, c, fpt(float(sd)), ft_, v, zg + 2.3, 0.45, 0.45, P, white, style="modern_dark", sill=False)
    for a, z in mb.get("lamps", [[2.3, 4.05], [5.1, 4.05]]):    # gooseneck lamps (black)
        q = fpt(float(a))
        arm = q + v * 0.3
        _abox(lay, KIND, black, arm[0], arm[1], zg + float(z), P, 0.05, 0.6, 0.05, math.atan2(u[1], u[0]))
        sh = q + v * 0.58
        _abox(lay, KIND, black, sh[0], sh[1], zg + float(z) - 0.25, P, 0.24, 0.24, 0.25, math.atan2(u[1], u[0]))

    # east end: blank but for the brewery's name (2023 onboard 55.6-56.8 s)
    ea, eb, eout, et, el = east
    et_ = _tan(eout)
    for wt in o.get("east_texts", [{"image": "qb_okells", "w_share": 0.34, "along": 0.56, "z": 5.05},
                                    {"image": "qb_fine_ales", "w_share": 0.20, "along": 0.56, "z": 4.62}]):
        # along: share of the east wall from its south (left, as the riders see it) end
        sth = pt(ma0, mn0)
        q = sth + (pt(ma0, mn1) - sth) * float(wt["along"])
        if brand_image(wt.get("image")):
            h_ = el * float(wt["w_share"]) / _brand_aspect(wt["image"])
            brand_at(lay, c, q, et_, eout, zg + float(wt["z"]), h_, wt["image"], P, max_w=el * 0.9, off=0.07)
        else:
            letters(lay, c, q, et_, eout, zg + float(wt["z"]), float(wt.get("h", 0.6)), wt.get("text", "OKELL'S"), black, P, off=0.07)
    for vz in o.get("east_fittings", [[0.29, 5.35]]):           # the small dark fitting left of OKELL'S (film 56.3 s)
        sth = pt(ma0, mn0)
        q = sth + (pt(ma0, mn1) - sth) * float(vz[0]) + eout * 0.08
        _abox(lay, KIND, black, q[0], q[1], zg + float(vz[1]), P, 0.32, 0.16, 0.22, math.atan2(et_[1], et_[0]))

    # ------------------------------------------------------------------ west wing with the canted bay
    wg = o.get("wing", {})
    wa0, wa1 = wg.get("a", [12.1, 18.0])
    wn0 = float(wg.get("back_n", -10.0))
    wfn = float(wg.get("front_n", -1.7))                         # where the splays leave the side walls
    face = wg.get("face_a", [13.9, 16.6])                        # the bay's front face, at n = 0
    wpts = [pt(wa0, wn0), pt(wa0, wfn), pt(face[0], 0.0), pt(face[1], 0.0), pt(wa1, wfn), pt(wa1, wn0)]
    zgw = float(zs(*wpts[1:5]).max()) - float(wg.get("ground_drop_m", 0.0))
    zbw = float(zs(*wpts).min()) - 0.3
    zew = zgw + float(wg.get("eave_m", 8.8))
    wsides = _walls(lay, wall, c, wpts, zbw, zew, P)
    # sides: 0 east (against the main block), 1 east splay, 2 face, 3 west splay, 4 west side, 5 back
    bay = [wsides[1], wsides[2], wsides[3]]
    wside = wsides[4]
    sc_z, sc_h = float(wg.get("string_z", 5.6)), float(wg.get("string_h", 0.3))
    for a, b, out, t, ln in bay + [wside, wsides[5]]:
        rect(lay, navy, c, a, b, zbw, zgw + 0.4, out, P, 0.02)                   # navy foot
        rect(lay, navy, c, a, b, zgw + sc_z, zgw + sc_z + sc_h, out, P, 0.07)    # string course
        rect(lay, navy, c, a, b, zew - 0.18, zew, out, P, 0.05)                  # gutter
    ovw = float(wg.get("overhang_m", 0.45))
    rw = float(wa1 - wa0) / 2
    risew = rw * math.tan(math.radians(float(wg.get("pitch_deg", 38.0))))
    am = (wa0 + wa1) / 2
    # ridge ends: half the width in from the face and from the back, so every face has the same pitch
    wr0, wr1 = pt(am, -rw * float(wg.get("front_hip_k", 1.0))), pt(am, wn0 + rw)
    eave_w = _offset(wpts, ovw)
    hip_roof(lay, slate, c, eave_w, wr0, wr1, zew, zew + risew, P, ridge_look=wg.get("ridge", "tile_red"))
    _soffit(lay, wall, c, wpts, eave_w, zew, P)
    for k in range(len(wpts)):                                   # fascia round the overhang (navy, 2018)
        a, b = eave_w[k], eave_w[(k + 1) % len(eave_w)]
        d = b - a
        dl = float(np.linalg.norm(d))
        if dl < 1e-6:
            continue
        out = np.array([d[1], -d[0]]) / dl
        if float(np.dot(out, (a + b) / 2 - np.mean(eave_w, axis=0))) < 0:
            out, a, b = -out, b, a
        rect(lay, navy, c, a, b, zew - 0.22, zew + 0.02, out, P, 0.0)
    # bracketed cornice: corbels under the overhang on the faces the junction sees (2011, 2018)
    br = float(wg.get("bracket_every_m", 0.65))
    for a, b, out, t, ln in bay + [wside]:
        nb = max(1, int(ln // br))
        for j in range(nb):
            q = a + t * (ln * (j + 0.5) / nb) + out * (ovw * 0.45)
            _abox(lay, KIND, wall, q[0], q[1], zew - 0.42, P, 0.13, ovw * 0.9, 0.4, math.atan2(t[1], t[0]), top=False)
    # windows: tall square-headed sashes below, round-headed above, white moulded surrounds, pilasters between
    gs, gh = float(wg.get("ground_sill_m", 1.5)), float(wg.get("ground_win_h", 2.7))
    us, uh = float(wg.get("upper_sill_m", 6.35)), float(wg.get("upper_win_h", 1.45))
    for (a, b, out, t, ln), nw in zip(bay, wg.get("bay_lights", [1, 2, 1])):
        for j in range(int(nw)):
            q = a + t * (ln * (j + 0.5) / nw)
            ww = min(1.05, ln / nw - 0.45)
            window(lay, c, q, t, out, zgw + gs, ww, gh, P, white, style=o.get("wing_ground_style", "sash_white"), sill_look=navy)
            rect(lay, white, c, q - t * (ww / 2 + 0.2), q + t * (ww / 2 + 0.2), zgw + gs + gh + 0.05, zgw + gs + gh + 0.3, out, P, 0.08)
            window(lay, c, q, t, out, zgw + us, ww, uh, P, white, style=o.get("sash_style", "sash_white"), sill_look=navy)
            arch_head(lay, c, q, t, out, zgw + us + uh, ww, P, white, white, 0.12, 6)
        for f in (0.0, 1.0):                                     # pilasters at the bay's corners
            q = a + t * (ln * f) + out * 0.06
            _abox(lay, KIND, wall, q[0], q[1], zgw + 0.4, P, 0.34, 0.12, sc_z - 0.4, math.atan2(t[1], t[0]))
            _abox(lay, KIND, wall, q[0], q[1], zgw + sc_z + sc_h, P, 0.3, 0.1, zew - zgw - sc_z - sc_h - 0.45, math.atan2(t[1], t[0]))
        if int(nw) == 2:                                         # and the one between the face's two lights
            q = a + t * (ln / 2) + out * 0.06
            _abox(lay, KIND, wall, q[0], q[1], zgw + 0.4, P, 0.3, 0.12, sc_z - 0.4, math.atan2(t[1], t[0]))
    a, b, out, t, ln = wside                                     # the west side: QB and one upper window
    for nn_ in wg.get("side_windows_n", [-6.4]):
        q = pt(wa1, float(nn_))
        window(lay, c, q, t, out, zgw + us, 1.0, uh, P, white, style=o.get("sash_style", "sash_white"), sill_look=navy)
        arch_head(lay, c, q, t, out, zgw + us + uh, 1.0, P, white, white, 0.12, 6)
    qb = wg.get("monogram", {"n": -3.4, "z": 6.3, "h": 0.95, "text": "QB"})
    if qb:
        letters(lay, c, pt(wa1, float(qb["n"])), t, out, zgw + float(qb["z"]), float(qb["h"]), qb["text"], black, P, off=0.06)
    for st_ in wg.get("stacks", [{"a": 12.6, "n": -6.0, "top_above_eave_m": 1.9, "size": [0.9, 1.1], "pots": 1}]):
        q = pt(float(st_["a"]), float(st_["n"]))
        chimney(lay, c, q, ze + 0.5, zew + float(st_["top_above_eave_m"]), P, math.atan2(u[1], u[0]),
                o.get("stack_look", "chimney_render"), int(st_.get("pots", 1)), size=tuple(st_.get("size", [0.9, 1.1])))

    # ------------------------------------------------------------------ rear: flat-roofed extension and the tall stack
    rr = o.get("rear", {})
    if rr:
        if rr.get("pts"):                                        # the footprint's south strip, east end first
            rpts = [pt(*q_) for q_ in rr["pts"]]
        else:
            ra0, ra1 = rr.get("a", [0.4, 15.6])
            rn0, rn1 = rr.get("n", [-16.2, -10.0])
            rpts = [pt(ra0, rn1), pt(ra1, rn1), pt(ra1, rn0), pt(ra0, rn0)]
        zr = zg + float(rr.get("h_m", 4.6))
        rsides = _walls(lay, wall, c, rpts, float(zs(*rpts).min()) - 0.3, zr, P, skip=(0,))
        lay.look("Roofs", "flat_grey", c[0], c[1], [P(*q, zr) for q in rpts][::-1], np.array([0.0, 0.0, 1.0]), corners=False)
        for k, (a, b, out, t, ln) in enumerate(rsides):          # dark fascia round the flat roof (not on the main block)
            if k:
                rect(lay, black, c, a, b, zr - 0.3, zr + 0.05, out, P, 0.04)
        gl = rr.get("east_glazing", {"from": 0.12, "to": 0.88, "z": [2.0, 3.9]})   # the dark-framed glazing (film 56.3 s)
        if gl:
            a, b, out, t, ln = max(rsides, key=lambda sd: float(np.dot(sd[2], -u)))   # the east face
            for k in range(4):
                x0 = a + t * ln * (gl["from"] + (gl["to"] - gl["from"]) * k / 4)
                x1 = a + t * ln * (gl["from"] + (gl["to"] - gl["from"]) * (k + 1) / 4)
                rect(lay, "win:modern_dark", c, x0, x1, zg + gl["z"][0], zg + gl["z"][1], out, P, 0.03)
            for zz in (gl["z"][1], gl["z"][0] - 0.12):
                rect(lay, black, c, a + t * ln * gl["from"], a + t * ln * gl["to"], zg + zz, zg + zz + 0.12, out, P, 0.04)
    for st_ in o.get("rear_stacks", [{"a": 2.6, "n": -10.55, "top_m": 8.0, "size": [1.1, 0.8], "pots": 2}]):
        q = pt(float(st_["a"]), float(st_["n"]))
        chimney(lay, c, q, zg + 3.0, zg + float(st_["top_m"]), P, math.atan2(u[1], u[0]), o.get("stack_look", "chimney_render"),
                int(st_.get("pots", 2)), size=tuple(st_.get("size", [1.1, 0.8])))

    # ------------------------------------------------------------------ the yard at the north-east corner
    yd = o.get("yard", {"pts": [[0.4, -3.2], [0.4, -0.2], [3.9, -0.2]], "pier_a": [3.9, 4.6], "h": 0.9, "rail_h": 0.8})
    if yd:
        pl = [pt(*q_) for q_ in yd["pts"]]
        h, rh = float(yd["h"]), float(yd["rail_h"])
        for k in range(len(pl) - 1):
            a, b = pl[k], pl[k + 1]
            ln = float(np.linalg.norm(b - a))
            t = (b - a) / ln
            m = (a + b) / 2
            hd = math.atan2(t[1], t[0])
            za = float(zs(m).max())
            _abox(lay, KIND, wall, m[0], m[1], za - 0.3, P, ln + 0.25, 0.25, h + 0.3, hd, top=False)
            _abox(lay, KIND, navy, m[0], m[1], za + h, P, ln + 0.3, 0.32, 0.08, hd)
            nrm = np.array([t[1], -t[0]])
            for zz in (za + h + 0.12, za + h + rh - 0.06):       # white railing: two rails, pickets
                for s_ in (1, -1):
                    rect(lay, white, c, *((a, b) if s_ > 0 else (b, a)), zz, zz + 0.05, nrm * s_, P, 0.0)
            npk = int(ln / 0.14)
            for j in range(npk + 1):
                q = a + t * min(j * 0.14, ln)
                for s_ in (1, -1):
                    rect(lay, white, c, q - t * 0.022 * s_, q + t * 0.022 * s_, za + h + 0.08, za + h + rh, nrm * s_, P, 0.0)
        for a in yd.get("pier_a", []):                           # the gate piers
            q = pt(float(a), -0.2)
            za = float(zs(q).max())
            _abox(lay, KIND, wall, q[0], q[1], za - 0.3, P, 0.45, 0.45, h + 0.55, math.atan2(u[1], u[0]), top=False)
            _abox(lay, KIND, navy, q[0], q[1], za + h + 0.25, P, 0.52, 0.52, 0.08, math.atan2(u[1], u[0]))
    return n_faces
