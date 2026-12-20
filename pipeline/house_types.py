"""Manx house types (improvement item 1, Chris 12 Dec 2026; accuracy pass: about 30 places a sector stop at 2 of 3
because houses are plain extruded boxes).

A building near the road whose footprint is close to a rectangle is drawn as one of a small set of house types
instead of the extruded footprint of Scenery._building. The type comes from the film row beside it
(data/roadside_survey.csv `building` rows: value and notes; SEEN), else from the style rule's kind (pipeline/styles.py;
ESTIMATED). Colour, storeys and roof look still come from the film row or the rule, as before.

Types, and the 2023 onboard frames (work/video_2023/survey/frames/s_<station>.jpg) each was drawn from:

  semi       pair under one hipped roof, a two-storey canted bay each side, doors paired in the middle under one
             canopy, one shared stack on the ridge at the party wall. Crosby, s_07200, s_07240, s_07280, s_07320
             (159-161 s): cream pairs, red tile roofs and tile-hung bay aprons, central stacks. A long mapped run is
             split into pairs. A mapped half is drawn as one half (bay, door at the party side).
  terrace    split into houses 4.5 to 6 m wide: each its own door, sash windows, colour (the film's colours where
             it names several), eaves height and floor (the floor follows the street), a stack with pots on the
             ridge at each party wall. Kirk Michael, s_23160, s_23240, s_23260, s_23280, s_23320 (484-488 s).
  cottage    low two or one-and-a-half storeys, small windows deep in thick walls, end stacks, slate.
             Glen Vine s_06400 (147.5 s: white, small sashes, end stacks), Kirk Michael s_23280.
  bungalow   one storey, low pitch, wide windows, sometimes dormers or a gabled porch. Glen Vine s_05780, s_06160,
             s_06300 (137-146 s).
  detached   the plain two-storey three-bay house, door in the middle, end stacks. s_23480 (white, 490 s), s_23320.
  villa      large detached: hipped roof, tall sashes, ground-floor bays, a flat-roofed porch on posts, a band at
             the first floor. s_23240 (the bayed houses on the right), Crosby s_07140-07180 (158.5 s).
  farmhouse  detached layout in stone or white with a lower stone outbuilding on one gable (s_07720, 166.8 s:
             "whitewashed Manx cottage, chimney, stone barn").
  shop       shopfront across the ground floor: pilasters, stallriser, glass, fascia and cornice, strokes for
             lettering (no real name or brand). s_23500 (wide shop window, 491 s), s_06540 (149.6 s).
  pub        large ground-floor windows in surrounds, doorcase, painted fascia band between the floors with strokes
             for lettering, dark plinth, hanging sign. s_23020 (481.5 s), s_07680 (166 s).

SEEN: which type, colour, storeys, bays/porch/dormers where the notes name them. ESTIMATED: every dimension below
(proportions read off the frames, not measured), the number and place of windows, which side the door is on.

Budget: three levels. Within `near_m` of the road edge the front wall has real openings (windows and doors set back
in reveals) and the small parts (sills, surrounds, pots, steps, fascia boards) go into the kind `HouseTrim`, which
has a short draw distance (config/track.yaml performance.draw_m), so a far house costs its shell only. From `near_m`
to `reach_m` windows and doors are flat panels and there is no trim. Beyond `reach_m`, on landmarks, and on footprints
that are not near-rectangular, Scenery._building draws the building as before. Trim uses atlas colours only, so it is
one object per chunk pair.

Knobs: scenery.house_types in config/course.yaml (enabled, reach_m, near_m, min_fill). Called from Scenery._building
(house_types.draw) and Scenery.build (house_types.report, writes <out>/house_types.csv).
"""
from __future__ import annotations
import copy
import csv
import math
import re

import numpy as np

import house_detail
from styles import CELLS, DOOR_STYLES, LOOK_FAMILY, cell_uv, door_uv, window_uv
import styles as _styles

TRIM = "HouseTrim"
UP = np.array([0.0, 0.0, 1.0])
HOUSE_KINDS = ("detached", "semi", "terrace", "cottage", "pub", "shop")
VALUE_TYPE = {"house_semi": "semi", "terrace": "terrace", "bungalow": "bungalow", "cottage": "cottage",
              "farm": "farmhouse", "pub": "pub", "hotel": "pub", "shop": "shop", "cafe": "shop",
              "house_detached": "detached"}
DEFAULTS = dict(enabled=True, reach_m=60.0, near_m=28.0, min_fill=0.6, door_hoods=0.5)   # door_hoods: share of near doors
# with no porch that get a flat hood (village depth pass 13 Dec; 0 = none, as v16w; ESTIMATED share)
PASTELS = ["render_white", "render_cream", "render_magnolia", "pastel_blue", "pastel_pink", "pastel_yellow",
           "pastel_green", "pebbledash_grey"]


# ------------------------------------------------------------------------------------------ drawing frame
class H:
    """One building's drawing frame: x along the front wall, d into the building from the front wall (negative =
    towards the road), z up."""

    def __init__(self, lay, P, c, o, t, inw, tint, roof_tint, near):
        self.lay, self.P, self.c = lay, P, c
        self.o, self.t, self.inw = np.asarray(o, float), np.asarray(t, float), np.asarray(inw, float)
        self.tint, self.roof_tint, self.near = tint, roof_tint, near

    def xy(self, x, d):
        return self.o + self.t * x + self.inw * d

    def pt(self, x, d, z):
        q = self.o + self.t * x + self.inw * d
        return self.P(q[0], q[1], z)

    def n3(self, nx, nd, nz=0.0):
        v = self.t * nx + self.inw * nd
        return np.array([v[0], v[1], nz])

    def turned(self, x1):
        """The frame turned a quarter: x runs from the front wall to the back, d from x1 back towards x = 0."""
        g = copy.copy(self)
        g.o, g.t, g.inw = self.o + self.t * x1, self.inw, -self.t
        return g

    def wall(self, look, pts, normal, tint=None):
        sp = getattr(self, "split", None)
        if sp and look == sp[0] and len(pts) == 4 and abs(normal[2]) < 1e-6:
            # a ground floor in another colour (st_ wall_ground; review-v0.27.0 finding 2): an upright wall face that
            # spans the first floor is cut there, the part below in the ground floor's look
            zs = sorted({round(p[2], 4) for p in pts})
            if len(zs) == 2 and zs[0] < sp[1] < zs[1]:
                lo = [(p[0], p[1], min(p[2], sp[1])) for p in pts]
                hi = [(p[0], p[1], max(p[2], sp[1])) for p in pts]
                for lk, q in ((sp[2], lo), (look, hi)):
                    self.lay.textured("Buildings", lk, self.c[0], self.c[1], [self.pt(*p) for p in q], self.n3(*normal),
                                      house=tint or self.tint)
                return
            if len(zs) == 2 and zs[1] <= sp[1]:
                look = sp[2]
        self.lay.textured("Buildings", look, self.c[0], self.c[1], [self.pt(*p) for p in pts], self.n3(*normal),
                          house=tint or self.tint)

    def roof(self, look, pts, normal):
        self.lay.textured("Roofs", look, self.c[0], self.c[1], [self.pt(*p) for p in pts], self.n3(*normal),
                          corners=False, house=self.roof_tint)

    def flat(self, look, pts, normal, kind=TRIM):
        """A face in a flat atlas colour (never a textured family: one object for all the trim)."""
        atlas, _ = CELLS[look]
        self.lay.mesh(kind, atlas, self.c[0], self.c[1]).face([self.pt(*p) for p in pts], self.n3(*normal),
                                                              cell_uv(look, True, len(pts)))

    def glass(self, style, pts, normal, inset=False):
        """inset: the opening has real reveals, so the cell's painted reveal ring is left out (styles.WINDOW_RING)."""
        self.lay.mesh("Buildings", "bld_window", self.c[0], self.c[1]).face([self.pt(*p) for p in pts], self.n3(*normal),
                                                                            window_uv(style, inset))

    def door(self, style, pts, normal, inset=False):
        self.lay.mesh("Buildings", "bld_door", self.c[0], self.c[1]).face([self.pt(*p) for p in pts], self.n3(*normal),
                                                                          door_uv(style, inset))

    def box(self, look, x0, x1, d0, d1, z0, z1, kind=TRIM, faces="flrt", textured=False, tint=None):
        """A box; faces: f front (d0), b back (d1), l (x0), r (x1), t top, u underside. Atlas colour unless textured."""
        q = {"f": ([(x0, d0, z0), (x1, d0, z0), (x1, d0, z1), (x0, d0, z1)], (0, -1, 0)),
             "b": ([(x0, d1, z0), (x1, d1, z0), (x1, d1, z1), (x0, d1, z1)], (0, 1, 0)),
             "l": ([(x0, d0, z0), (x0, d1, z0), (x0, d1, z1), (x0, d0, z1)], (-1, 0, 0)),
             "r": ([(x1, d0, z0), (x1, d1, z0), (x1, d1, z1), (x1, d0, z1)], (1, 0, 0)),
             "t": ([(x0, d0, z1), (x1, d0, z1), (x1, d1, z1), (x0, d1, z1)], (0, 0, 1)),
             "u": ([(x0, d0, z0), (x1, d0, z0), (x1, d1, z0), (x0, d1, z0)], (0, 0, -1))}
        for f in faces:
            pts, nrm = q[f]
            if textured:
                if kind == "Roofs":
                    self.lay.textured("Roofs", look, self.c[0], self.c[1], [self.pt(*p) for p in pts], self.n3(*nrm),
                                      corners=(f != "t"), house=tint or self.tint)
                else:
                    self.wall(look, pts, nrm, tint)
            else:
                self.flat(look, pts, nrm, kind)


# ------------------------------------------------------------------------------------------ parts
def front_wall(h, look, x0, x1, zb, zt, openings, reveal, tint):
    """The front wall from x0 to x1, zb to zt, with its windows and doors. Near the road the wall is cut round each
    opening and the glass stands `reveal` back, with jambs, head and sill; further off they are flat panels.
    openings: dicts x0, x1, z0, z1, what ('win' or 'door'), style."""
    ops = [o for o in openings if o["x0"] > x0 + 0.05 and o["x1"] < x1 - 0.05 and o["z1"] < zt - 0.1 and o["z0"] >= zb]
    if not h.near or not ops:
        h.wall(look, [(x0, 0, zb), (x1, 0, zb), (x1, 0, zt), (x0, 0, zt)], (0, -1, 0), tint)
        for o in ops:
            q = [(o["x0"], -0.03, o["z0"]), (o["x1"], -0.03, o["z0"]), (o["x1"], -0.03, o["z1"]), (o["x0"], -0.03, o["z1"])]
            (h.door if o["what"] == "door" else h.glass)(o["style"], q, (0, -1, 0))
        return ops
    xs = sorted({x0, x1, *[o["x0"] for o in ops], *[o["x1"] for o in ops]})
    zs = sorted({zb, zt, *[round(o["z0"], 3) for o in ops], *[round(o["z1"], 3) for o in ops]})
    for j in range(len(zs) - 1):
        za, zc = zs[j], zs[j + 1]
        zm = (za + zc) / 2
        run = None
        for i in range(len(xs) - 1):
            xm = (xs[i] + xs[i + 1]) / 2
            hole = any(o["x0"] < xm < o["x1"] and o["z0"] - 1e-6 < zm < o["z1"] + 1e-6 for o in ops)
            if not hole:
                run = [xs[i], xs[i + 1]] if run is None else [run[0], xs[i + 1]]
            if (hole or i == len(xs) - 2) and run is not None:
                h.wall(look, [(run[0], 0, za), (run[1], 0, za), (run[1], 0, zc), (run[0], 0, zc)], (0, -1, 0), tint)
                run = None
    for o in ops:
        a, b, z0, z1, r = o["x0"], o["x1"], o["z0"], o["z1"], reveal
        q = [(a, r, z0), (b, r, z0), (b, r, z1), (a, r, z1)]
        (h.door if o["what"] == "door" else h.glass)(o["style"], q, (0, -1, 0), inset=True)
        h.wall(look, [(a, 0, z0), (a, r, z0), (a, r, z1), (a, 0, z1)], (1, 0, 0), tint)
        h.wall(look, [(b, 0, z0), (b, r, z0), (b, r, z1), (b, 0, z1)], (-1, 0, 0), tint)
        h.wall(look, [(a, 0, z1), (b, 0, z1), (b, r, z1), (a, r, z1)], (0, 0, -1), tint)
        h.wall(look, [(a, 0, z0), (b, 0, z0), (b, r, z0), (a, r, z0)], (0, 0, 1), tint)
    return ops


def roof(h, look, wall_look, x0, x1, D, eave, rise, hips=(False, False), verge=(0.2, 0.2), gables=(True, True),
         over=0.3, tint=None, trim="frame_white"):
    """Pitched roof over x0..x1, 0..D, ridge along x. hips: a hip at the x0 / x1 end (else a gable there, with the
    gable wall drawn when `gables` says so). Eaves carried `over` past the walls on the slope."""
    W = D / 2
    s = rise / W
    zo = eave - over * s
    L = x1 - x0
    zr = eave + rise
    rx0 = x0 + W if hips[0] else x0 - verge[0]
    rx1 = x1 - W if hips[1] else x1 + verge[1]
    if rx0 > rx1:                                   # hips meet: a pyramid over a short footprint
        if hips[0] and hips[1]:
            rx0 = rx1 = (x0 + x1) / 2
            zr = eave + s * L / 2
        elif hips[0]:
            rx0 = rx1
            zr = eave + s * min(W, L + verge[1])
        else:
            rx1 = rx0
            zr = eave + s * min(W, L + verge[0])
    ex0 = x0 - over if hips[0] else x0 - verge[0]
    ex1 = x1 + over if hips[1] else x1 + verge[1]
    wm = (zr - eave) / s                            # depth at which the slope reaches the ridge height
    for sg in (1, -1):                              # front slope, back slope
        d_e, d_r = (-over, wm) if sg > 0 else (D + over, D - wm)
        pts = [(ex0, d_e, zo), (ex1, d_e, zo), (rx1, d_r, zr), (rx0, d_r, zr)]
        if abs(rx1 - rx0) < 1e-6:
            pts = pts[:3]
        h.roof(look, pts, (0, -sg * s, 1))
    for k, (hip, xe, sg) in enumerate(((hips[0], x0, -1), (hips[1], x1, 1))):
        rx = rx0 if k == 0 else rx1
        if hip:
            xo = xe + sg * over
            pts = [(xo, -over, zo), (xo, D + over, zo), (rx, D - wm, zr), (rx, wm, zr)]
            if abs(D - 2 * wm) < 1e-6:
                pts = pts[:3]
            h.roof(look, pts, (sg * s, 0, 1))
        elif gables[k]:
            h.wall(wall_look, [(xe, 0, eave), (xe, D, eave), (xe, W, eave + rise)], (sg, 0, 0), tint)
            if h.near and verge[k] > 0.05:          # barge boards under the verge
                xv = xe + sg * verge[k]
                for d_e, d_r in ((-over, W), (D + over, W)):
                    h.flat(trim, [(xv, d_e, zo - 0.16), (xv, d_r, zr - 0.16), (xv, d_r, zr), (xv, d_e, zo)], (sg, 0, 0))
    if h.near:                                      # fascia board and soffit along the front eave
        h.flat(trim, [(ex0, -over, zo - 0.16), (ex1, -over, zo - 0.16), (ex1, -over, zo + 0.02), (ex0, -over, zo + 0.02)],
               (0, -1, 0))
        h.flat(trim, [(ex0, -over, zo - 0.03), (ex1, -over, zo - 0.03), (ex1, 0, eave - 0.03), (ex0, 0, eave - 0.03)],
               (0, 0, -1))
        h.flat("trim_black", [(ex0, -over - 0.1, zo - 0.08), (ex1, -over - 0.1, zo - 0.08), (ex1, -over - 0.1, zo + 0.03),
                              (ex0, -over - 0.1, zo + 0.03)], (0, -1, 0))                  # gutter
        h.flat("trim_black", [(ex0, -over - 0.1, zo + 0.03), (ex1, -over - 0.1, zo + 0.03), (ex1, -over, zo + 0.03),
                              (ex0, -over, zo + 0.03)], (0, 0, 1))
    return zr


def chimney(h, look, x, d, z0, z1, w=0.6, wd=0.75, pots=2, tint=None, rng=None):
    """A stack on the ridge with a cap and pots (pots only near the road)."""
    h.box(look, x - w / 2, x + w / 2, d - wd / 2, d + wd / 2, z0, z1, kind="Roofs", faces="fblr", textured=True, tint=tint)
    h.box(look, x - w / 2 - 0.05, x + w / 2 + 0.05, d - wd / 2 - 0.05, d + wd / 2 + 0.05, z1, z1 + 0.1, kind="Roofs",
          faces="fblrt", textured=True, tint=tint)
    if h.near:
        for k in range(pots):
            dd = d + (k - (pots - 1) / 2) * min(0.3, wd / max(pots, 1))
            ph = 0.42 if rng is None else float(rng.uniform(0.3, 0.5))
            h.box("pot_terracotta" if rng is None or rng.random() < 0.8 else "pot_buff", x - 0.1, x + 0.1, dd - 0.1, dd + 0.1,
                  z1 + 0.1, z1 + 0.1 + ph, faces="fblr")


def sill(h, o, look, proud=0.08):
    h.box(look, o["x0"] - 0.07, o["x1"] + 0.07, -proud, 0.0, o["z0"] - 0.07, o["z0"], faces="flrtu")


def surround(h, o, look, w=0.12):
    """A painted or stone band round an opening, a little proud of the wall."""
    a, b, z0, z1, p = o["x0"], o["x1"], o["z0"], o["z1"], -0.025
    h.flat(look, [(a - w, p, z0), (a, p, z0), (a, p, z1 + w), (a - w, p, z1 + w)], (0, -1, 0))
    h.flat(look, [(b, p, z0), (b + w, p, z0), (b + w, p, z1 + w), (b, p, z1 + w)], (0, -1, 0))
    h.flat(look, [(a, p, z1), (b, p, z1), (b, p, z1 + w), (a, p, z1 + w)], (0, -1, 0))


TUDOR_INK = "tram_teak"         # the red-brown of painted mock-Tudor timbers (2023 onboard 22.3 s, Bray Hill right)


def timbering(h, xa, xb, z0, z1, d, skip=(), ink=TUDOR_INK, every=0.55):
    """Mock-Tudor timbering on a white panel from xa to xb, z0 to z1, standing at depth d (negative = proud of the
    wall): a rail top and bottom and studs between, left out across the x ranges in `skip` (windows)."""
    spans, x = [], xa
    for a, b in sorted(skip):
        if a > x + 0.05:
            spans.append((x, min(a, xb)))
        x = max(x, b)
    if x < xb - 0.05:
        spans.append((x, xb))
    for a, b in spans:
        h.flat("render_white", [(a, d, z0), (b, d, z0), (b, d, z1), (a, d, z1)], (0, -1, 0), kind="Buildings")
        n = max(1, int(round((b - a) / every)))
        for k in range(n + 1):
            xs = min(max(a + (b - a) * k / n, a + 0.045), b - 0.045)
            h.flat(ink, [(xs - 0.045, d - 0.015, z0), (xs + 0.045, d - 0.015, z0), (xs + 0.045, d - 0.015, z1),
                         (xs - 0.045, d - 0.015, z1)], (0, -1, 0), kind="Buildings")
    for zr in (z0, z1 - 0.1):
        h.flat(ink, [(xa, d - 0.015, zr), (xb, d - 0.015, zr), (xb, d - 0.015, zr + 0.1), (xa, d - 0.015, zr + 0.1)], (0, -1, 0),
               kind="Buildings")


def bay(h, xc, z0, storeys, sh, wall_look, style, roof_look, tint, w=2.5, depth=0.75, apron=None, tudor=False, gable=False):
    """Canted bay window: three faces, glass on each floor, a small hipped roof against the wall. tudor: the bay
    carries a gable instead, white with dark studs (the inter-war semis of Douglas: Bray Hill, 2023 onboard 22.3 s).
    gable (fix32; semi_1930s range key bay_gable): the same front-facing gable in the house's own wall, no studs (St
    Ninian's 440-565 R, 2023 onboard 22.3-24.0 s: two-storey bays under plain rendered gables). Costs 3 triangles a
    bay more than the hipped bay roof."""
    c = 0.55
    plan = [(xc - w / 2, 0.0), (xc - w / 2 + c, -depth), (xc + w / 2 - c, -depth), (xc + w / 2, 0.0)]
    zt = z0 + (storeys - 1) * sh + 2.45
    for k in range(3):
        (xa, da), (xb, db) = plan[k], plan[k + 1]
        ln = math.hypot(xb - xa, db - da)
        nrm = ((db - da) / ln, -(xb - xa) / ln, 0)                 # outward (towards the road)
        h.wall(wall_look, [(xa, da, z0 - 0.4), (xb, db, z0 - 0.4), (xb, db, zt), (xa, da, zt)], nrm, tint)
        ux, ud = (xb - xa) / ln, (db - da) / ln
        m = 0.1
        for s_ in range(storeys):
            zs = z0 + s_ * sh + 0.8
            q = [(xa + ux * m + nrm[0] * 0.03, da + ud * m + nrm[1] * 0.03, zs),
                 (xb - ux * m + nrm[0] * 0.03, db - ud * m + nrm[1] * 0.03, zs),
                 (xb - ux * m + nrm[0] * 0.03, db - ud * m + nrm[1] * 0.03, zs + 1.45),
                 (xa + ux * m + nrm[0] * 0.03, da + ud * m + nrm[1] * 0.03, zs + 1.45)]
            if k == 1 and ln > 1.7:                 # the wide middle light as two sashes
                xm, dm = (q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2
                h.glass(style, [q[0], (xm, dm, zs), (xm, dm, zs + 1.45), q[3]], nrm)
                h.glass(style, [(xm, dm, zs), q[1], q[2], (xm, dm, zs + 1.45)], nrm)
            else:
                h.glass(style, q, nrm)
            if apron and s_ > 0 and h.near:         # tile-hung apron between the floors (Crosby, s_07200)
                za = z0 + s_ * sh
                h.flat(apron, [(xa + nrm[0] * 0.04, da + nrm[1] * 0.04, za - 0.45), (xb + nrm[0] * 0.04, db + nrm[1] * 0.04, za - 0.45),
                               (xb + nrm[0] * 0.04, db + nrm[1] * 0.04, za + 0.7), (xa + nrm[0] * 0.04, da + nrm[1] * 0.04, za + 0.7)], nrm)
    if gable and not tudor:
        hw = w / 2 + 0.25
        rise = hw * 0.8
        dg = -depth - 0.12                           # the gable front oversails the bay a little
        h.wall(wall_look, [(xc - hw, dg, zt), (xc + hw, dg, zt), (xc, dg, zt + rise)], (0, -1, 0), tint)
        for sg in (-1, 1):                           # the two slopes running back into the main roof
            h.roof(roof_look, [(xc + sg * (hw + 0.1), dg - 0.15, zt), (xc, dg - 0.15, zt + rise + 0.1),
                               (xc, 1.6, zt + rise + 0.1), (xc + sg * (hw + 0.1), 1.6, zt)][::sg], (sg * 0.8, 0, 1))
        h.flat("render_white", [(xc - hw, dg, zt), (xc + hw, dg, zt), (xc + hw, 0.0, zt), (xc - hw, 0.0, zt)], (0, 0, -1),
               kind="Buildings")
        return
    if tudor:
        hw = w / 2 + 0.25
        rise = hw * 0.8
        dg = -depth - 0.12                           # the gable front oversails the bay a little
        h.flat("render_white", [(xc - hw, dg, zt), (xc + hw, dg, zt), (xc, dg, zt + rise)], (0, -1, 0), kind="Buildings")
        for k in range(-3, 4):                       # studs, shortened under the rake
            xs = xc + k * hw / 4
            top = zt + rise * (1 - abs(xs - xc) / hw) - 0.05
            if top > zt + 0.15:
                h.flat(TUDOR_INK, [(xs - 0.045, dg - 0.015, zt), (xs + 0.045, dg - 0.015, zt), (xs + 0.045, dg - 0.015, top),
                                   (xs - 0.045, dg - 0.015, top)], (0, -1, 0), kind="Buildings")
        h.flat(TUDOR_INK, [(xc - hw, dg - 0.015, zt), (xc + hw, dg - 0.015, zt), (xc + hw, dg - 0.015, zt + 0.12),
                           (xc - hw, dg - 0.015, zt + 0.12)], (0, -1, 0), kind="Buildings")
        for sg in (-1, 1):                           # barge boards and the two slopes running back into the main roof
            h.flat(TUDOR_INK, [(xc + sg * (hw + 0.1), dg - 0.02, zt - 0.02), (xc + sg * (hw + 0.1), dg - 0.02, zt + 0.16),
                               (xc, dg - 0.02, zt + rise + 0.18), (xc, dg - 0.02, zt + rise)][::sg], (0, -1, 0), kind="Buildings")
            h.roof(roof_look, [(xc + sg * (hw + 0.1), dg - 0.15, zt), (xc, dg - 0.15, zt + rise + 0.1),
                               (xc, 1.6, zt + rise + 0.1), (xc + sg * (hw + 0.1), 1.6, zt)][::sg], (sg * 0.8, 0, 1))
        h.flat("render_white", [(xc - hw, dg, zt), (xc + hw, dg, zt), (xc + hw, 0.0, zt), (xc - hw, 0.0, zt)], (0, 0, -1),
               kind="Buildings")
        return
    zc = zt + 0.5
    a, b, c_, d_ = [(p[0], p[1], zt) for p in plan]
    h.roof(roof_look, [a, b, (plan[0][0] + 0.15, 0.0, zc)], (-0.6, -0.4, 1))
    h.roof(roof_look, [b, c_, (plan[3][0] - 0.15, 0.0, zc), (plan[0][0] + 0.15, 0.0, zc)], (0, -0.6, 1))
    h.roof(roof_look, [c_, d_, (plan[3][0] - 0.15, 0.0, zc)], (0.6, -0.4, 1))


def porch_gabled(h, xc, z0, wall_look, roof_look, door_style, tint, w=1.9, depth=1.25):
    """An enclosed porch with its own gable to the road and the front door in it (Glen Vine, s_06400, s_06640)."""
    a, b, ze, rise = xc - w / 2, xc + w / 2, z0 + 2.25, 0.62
    h.wall(wall_look, [(a, -depth, z0 - 0.4), (b, -depth, z0 - 0.4), (b, -depth, ze), (a, -depth, ze)], (0, -1, 0), tint)
    h.wall(wall_look, [(a, -depth, ze), (b, -depth, ze), (xc, -depth, ze + rise)], (0, -1, 0), tint)
    h.wall(wall_look, [(a, -depth, z0 - 0.4), (a, 0, z0 - 0.4), (a, 0, ze), (a, -depth, ze)], (-1, 0, 0), tint)
    h.wall(wall_look, [(b, -depth, z0 - 0.4), (b, 0, z0 - 0.4), (b, 0, ze), (b, -depth, ze)], (1, 0, 0), tint)
    h.door(door_style, [(xc - 0.46, -depth - 0.03, z0), (xc + 0.46, -depth - 0.03, z0), (xc + 0.46, -depth - 0.03, z0 + 2.08),
                        (xc - 0.46, -depth - 0.03, z0 + 2.08)], (0, -1, 0))
    o = 0.15
    sl = rise / (w / 2)
    h.roof(roof_look, [(a - o, -depth - o, ze - o * sl), (a - o, 0, ze - o * sl), (xc, 0, ze + rise), (xc, -depth - o, ze + rise)],
           (-sl, 0, 1))
    h.roof(roof_look, [(b + o, -depth - o, ze - o * sl), (b + o, 0, ze - o * sl), (xc, 0, ze + rise), (xc, -depth - o, ze + rise)],
           (sl, 0, 1))


def porch_flat(h, xc, z0, look="frame_white", w=2.2, depth=1.3):
    """A flat-roofed porch on two posts (villas; s_23240)."""
    k = "Buildings"
    h.box(look, xc - w / 2, xc + w / 2, -depth, 0.0, z0 + 2.45, z0 + 2.7, kind=k, faces="flrtu")
    for sx in (-1, 1):
        x = xc + sx * (w / 2 - 0.16)
        h.box(look, x - 0.1, x + 0.1, -depth + 0.06, -depth + 0.26, z0 - 0.3, z0 + 2.45, kind=k, faces="fblr")


def door_hood(h, o, look, depth=0.42):
    """A flat hood over a front door on two hidden brackets (Manx terraces: painted or lead-topped timber hoods and
    concrete canopies, 2023 onboard Kirk Michael 23.3-23.7 km, Ramsey 37.9-38.3 km; sizes ESTIMATED). HouseTrim:
    near houses only, 10 triangles."""
    h.box(look, o["x0"] - 0.22, o["x1"] + 0.22, -depth, 0.0, o["z1"] + 0.10, o["z1"] + 0.21, faces="flrtu")


def canopy(h, xa, xb, z0, roof_look, depth=0.9):
    """A tiled lean-to canopy over a pair of doors (semis)."""
    h.roof(roof_look, [(xa, -depth, z0 + 2.3), (xb, -depth, z0 + 2.3), (xb, 0, z0 + 2.75), (xa, 0, z0 + 2.75)], (0, -0.45, 1))
    h.flat("frame_white", [(xa, -depth, z0 + 2.28), (xb, -depth, z0 + 2.28), (xb, 0, z0 + 2.28), (xa, 0, z0 + 2.28)], (0, 0, -1),
           kind="Buildings")
    h.flat("frame_white", [(xa, -depth, z0 + 2.16), (xb, -depth, z0 + 2.16), (xb, -depth, z0 + 2.3), (xa, -depth, z0 + 2.3)],
           (0, -1, 0), kind="Buildings")
    for x, sg in ((xa, -1), (xb, 1)):
        h.flat("frame_white", [(x, -depth, z0 + 2.28), (x, 0, z0 + 2.28), (x, 0, z0 + 2.75)], (sg, 0, 0), kind="Buildings")


def dormer(h, xc, eave, s, wall_look, roof_look, style, tint, w=1.5):
    """A gabled dormer on the front slope (s = slope rise per metre)."""
    d0 = 0.9
    zb = eave + d0 * s
    zt = zb + 1.15
    d1 = d0 + 1.15 / s
    a, b = xc - w / 2, xc + w / 2
    h.wall(wall_look, [(a, d0, zb), (b, d0, zb), (b, d0, zt), (a, d0, zt)], (0, -1, 0), tint)
    h.wall(wall_look, [(a, d0, zt), (b, d0, zt), (xc, d0, zt + 0.5)], (0, -1, 0), tint)
    h.glass(style, [(a + 0.2, d0 - 0.03, zb + 0.12), (b - 0.2, d0 - 0.03, zb + 0.12), (b - 0.2, d0 - 0.03, zt - 0.05),
                    (a + 0.2, d0 - 0.03, zt - 0.05)], (0, -1, 0))
    h.wall(wall_look, [(a, d0, zb), (a, d1, zt), (a, d0, zt)], (-1, 0, 0), tint)
    h.wall(wall_look, [(b, d0, zb), (b, d1, zt), (b, d0, zt)], (1, 0, 0), tint)
    d2 = d0 + 1.65 / s
    h.roof(roof_look, [(a - 0.12, d0 - 0.15, zt - 0.08), (a - 0.12, d1, zt - 0.08), (xc, d2, zt + 0.5), (xc, d0 - 0.15, zt + 0.5)],
           (-0.6, 0, 1))
    h.roof(roof_look, [(b + 0.12, d0 - 0.15, zt - 0.08), (b + 0.12, d1, zt - 0.08), (xc, d2, zt + 0.5), (xc, d0 - 0.15, zt + 0.5)],
           (0.6, 0, 1))


def steps(h, xc, z_floor, z_ground, room, w=1.3):
    """Stone steps from the ground to the door, where the floor stands above it."""
    n = int(min(max(math.ceil((z_floor - z_ground) / 0.19), 0), 6, max(int((room - 0.4) / 0.3), 0)))
    for k in range(n):
        zt = z_floor - k * (z_floor - z_ground) / n
        h.box("sill_stone", xc - w / 2, xc + w / 2, -0.3 * (k + 1), -0.3 * k, z_ground - 0.2, zt, kind="Buildings", faces="flrt")


def strokes(h, xa, xb, z0, z1, ink, proud, rng):
    """Strokes for lettering on a fascia: reads as a name at road speed; no real name or brand is written."""
    n = int(min(max((xb - xa) * 1.1, 4), 14))
    q0 = (xa + xb) / 2 - n * 0.32 / 2
    for k in range(n):
        if rng.random() < 0.12:
            continue
        a = q0 + k * 0.32 + 0.06
        h.flat(ink, [(a, -proud, z0), (a + 0.18, -proud, z0), (a + 0.18, -proud, z1), (a, -proud, z1)], (0, -1, 0))


def shopfront(h, x0, x1, z0, sign, rng):
    """Shopfront across the ground floor: pilasters, stallriser, glass between them, fascia and cornice."""
    k = "Buildings"
    zf = z0 + 2.6
    for a in (x0 + 0.15, x1 - 0.45):
        h.box(sign, a, a + 0.3, -0.14, 0.0, z0 - 0.3, zf, kind=k, faces="flr")
    h.box(sign, x0 + 0.45, x1 - 0.45, -0.1, 0.0, z0 - 0.3, z0 + 0.45, kind=k, faces="ft")
    n = max(1, int(round((x1 - x0 - 0.9) / 2.6)))
    w = (x1 - x0 - 0.9) / n
    door_at = int(rng.integers(n)) if n > 1 else -1
    for i in range(n):
        a = x0 + 0.45 + i * w
        if i == door_at:
            h.door(str(rng.choice(["door_black", "door_green", "door_navy", "door_red"])),
                   [(a + w / 2 - 0.5, -0.03, z0), (a + w / 2 + 0.5, -0.03, z0), (a + w / 2 + 0.5, -0.03, z0 + 2.15),
                    (a + w / 2 - 0.5, -0.03, z0 + 2.15)], (0, -1, 0))
            continue
        h.glass("shopfront" if rng.random() < 0.6 else "shopfront_timber",
                [(a + 0.04, -0.04, z0 + 0.45), (a + w - 0.04, -0.04, z0 + 0.45), (a + w - 0.04, -0.04, zf - 0.05),
                 (a + 0.04, -0.04, zf - 0.05)], (0, -1, 0))
    h.box(sign, x0 + 0.1, x1 - 0.1, -0.16, 0.0, zf, zf + 0.6, kind=k, faces="flru")
    h.box(sign, x0 + 0.05, x1 - 0.05, -0.23, 0.0, zf + 0.6, zf + 0.68, kind=k, faces="flrtu")
    if h.near:
        ink = "trim_black" if sign in ("sign_cream", "render_white", "score_white", "frame_white") else "score_white"
        strokes(h, x0 + 0.4, x1 - 0.4, zf + 0.13, zf + 0.47, ink, 0.175, rng)
    return zf + 0.68


# ------------------------------------------------------------------------------------------ one house
def _columns(typ, w):
    """Window columns across a front of width w: (centres, index of the door column or None)."""
    if typ in ("terrace", "semi_half"):
        if w < 3.9:
            return [w / 2], 0
        return [0.95, (1.75 + w) / 2], 0
    if typ == "bungalow":
        return ([w * 0.22, w * 0.5, w * 0.78], 1) if w >= 7.5 else ([w * 0.28, w * 0.72], 1)
    if typ == "modern":                             # picture window, door, window (1960s-70s; St Ninian's 25.43 s)
        return ([w * 0.24, w * 0.53, w * 0.8], 1) if w >= 9.0 else ([w * 0.32, w * 0.76], 1)
    if typ == "pub":
        n = max(3, int(round(w / 3.3)))
        return [w * (i + 0.5) / n for i in range(n)], n // 2
    if w >= 11.5:
        return [w * f for f in (0.11, 0.3, 0.5, 0.7, 0.89)], 2
    if w >= 6.2:
        return [w * 0.2, w * 0.5, w * 0.8], 1
    return [w * 0.27, w * 0.73], 0


def house(h, typ, x0, x1, D, zf, zb, S, sh, looks, rng, opts):
    """One house (or one house of a terrace) on x0..x1, depth D, floor at zf, walls down to zb.
    looks: wall, roof, chimney, win (window style), door (door style), trim (sill and surround colour).
    opts: hips, verge, gables (as roof), ends (draw the left / right end wall), stacks (x positions on the ridge,
    relative to x0), bays (storeys of bay, 0 = none), porch ('gabled', 'flat', None), dormers, mirror, pitch, reveal,
    surrounds, ground (z of the ground at the door), ridge_across (gable to the road), band."""
    w = x1 - x0
    zb = min(zb, zf - 0.6)
    wall, tint = looks["wall"], looks.get("tint", h.tint)
    full = int(S)                                   # whole storeys; a half storey has low windows under the eaves
    half = S - full > 0.2
    eave = zf + full * sh + (1.15 if half else 0.25)
    pitch = math.radians(opts.get("pitch", 35.0))
    across = opts.get("ridge_across", False)
    span = w if across else D
    rise = min(math.tan(pitch) * span / 2, 5.5)
    win_w, win_h, sill_z = opts.get("win", (1.0, 1.35, 0.85))
    cols, door_i = _columns(typ, w)
    if opts.get("mirror"):
        cols = [w - c for c in cols][::-1]
        door_i = len(cols) - 1 - door_i if door_i is not None else None
    if typ == "shop":
        door_i = None
    bay_cols = []
    nb = int(opts.get("bays", 0))
    if nb:
        bay_cols = [i for i, c in enumerate(cols) if i != door_i and 1.4 < c < w - 1.4][: (2 if typ != "terrace" else 1)]
        if typ in ("villa", "detached", "semi_half", "semi") and len(cols) >= 3:
            bay_cols = [i for i in bay_cols if i in (0, len(cols) - 1)]
        if opts.get("bay_max") is not None:         # a chalet's one front gable (pass G)
            bay_cols = bay_cols[: int(opts["bay_max"])]
    ops = []
    door_x = None
    zdoor = zf
    for s_ in range(full + (1 if half else 0)):
        for i, c in enumerate(cols):
            if s_ == 0 and typ == "shop":
                continue
            if s_ == 0 and i == door_i:
                if opts.get("porch") != "gabled":
                    ops.append(dict(x0=x0 + c - 0.47, x1=x0 + c + 0.47, z0=zdoor, z1=zdoor + 2.1, what="door", style=looks["door"]))
                door_x = x0 + c
                continue
            if i in bay_cols and s_ < nb:
                continue
            ww, hh, zs = win_w, win_h, sill_z
            if s_ == 0 and typ in ("bungalow", "pub"):
                ww, hh = (min(1.9, w * 0.26), 1.3) if typ == "bungalow" else (1.5, 1.65)
            if typ == "modern":                     # wide windows: a picture window below, wide lights above
                gw, gh, gs = opts.get("win_ground", (2.6, 1.55, 0.55))
                lim = w * (0.42 if len(cols) == 2 else 0.26)
                ww, hh, zs = (min(gw, lim), gh, gs) if s_ == 0 else (min(ww, lim), hh, zs)
                if s_ > 0 and i == door_i:
                    ww = 0.9
            if s_ >= full:                          # under the eaves of a one-and-a-half storey cottage
                hh, zs = 0.7, 0.3
            if s_ > 0 and i == door_i and typ in ("semi_half", "semi"):
                ww = 0.8
            z0 = zf + s_ * sh + zs
            if z0 + hh > eave - 0.12:
                continue
            n_l = 2 if ww > 1.45 else 1             # a wide window as two lights, so the drawn frame keeps its shape
            for q in range(n_l):
                a = x0 + c - ww / 2 + q * ww / n_l
                ops.append(dict(x0=a, x1=a + ww / n_l, z0=z0, z1=z0 + hh, what="win", style=looks["win"], first=q == 0,
                                last=q == n_l - 1))
    zt_front = eave
    if typ == "shop":
        shopfront(h, x0, x1, zf, looks.get("sign", "sign_cream"), rng)
    done = front_wall(h, wall, x0, x1, zb, zt_front, ops, opts.get("reveal", 0.12), tint)
    if h.near:
        for o in done:
            if o["what"] == "win":
                sill(h, o, looks["trim"])
                if opts.get("surrounds"):
                    surround(h, o, looks["trim"])
            else:
                if opts.get("surrounds"):
                    surround(h, o, looks["trim"], 0.15)
                pick_ = np.random.default_rng(int(abs(h.o[0] * 37.0 + h.o[1] * 11.0 + o["x0"] * 101.0) * 10) % 2 ** 32)
                if not opts.get("porch") and typ != "shop" and pick_.random() < float(opts.get("door_hoods", 0.0)):
                    door_hood(h, o, looks["trim"])
    # end walls and the back
    ends = opts.get("ends", (True, True))
    if ends[0]:
        h.wall(wall, [(x0, 0, zb), (x0, D, zb), (x0, D, eave), (x0, 0, eave)], (-1, 0, 0), tint)
    if ends[1]:
        h.wall(wall, [(x1, 0, zb), (x1, D, zb), (x1, D, eave), (x1, 0, eave)], (1, 0, 0), tint)
    h.wall(wall, [(x0, D, zb), (x1, D, zb), (x1, D, eave), (x0, D, eave)], (0, 1, 0), tint)
    if opts.get("end_windows") and D >= 5.0:        # a window or two in each end wall: the wall a rider sees first
        for xe, sg, on in ((x0, -1, ends[0]), (x1, 1, ends[1])):
            for s_ in range(full):
                if not on or rng.random() > 0.55:
                    continue
                dm, z0 = D * (0.3 if rng.random() < 0.5 else 0.7), zf + s_ * sh + sill_z
                ww, hh = min(win_w, 0.9), min(win_h, 1.2)
                if z0 + hh > eave - 0.1:
                    continue
                xo = xe + sg * 0.03
                h.glass(looks["win"], [(xo, dm - sg * ww / 2, z0), (xo, dm + sg * ww / 2, z0), (xo, dm + sg * ww / 2, z0 + hh),
                                       (xo, dm - sg * ww / 2, z0 + hh)], (sg, 0, 0))
                if h.near:
                    h.flat(looks["trim"], [(xo + sg * 0.05, dm - ww / 2 - 0.07, z0 - 0.07), (xo + sg * 0.05, dm + ww / 2 + 0.07, z0 - 0.07),
                                           (xo + sg * 0.05, dm + ww / 2 + 0.07, z0), (xo + sg * 0.05, dm - ww / 2 - 0.07, z0)], (sg, 0, 0))
    if h.near and w > 3.0:                          # a black downpipe at one front corner
        xp = x0 + 0.18 if not opts.get("mirror") else x1 - 0.18
        h.box("trim_black", xp - 0.04, xp + 0.04, -0.1, -0.02, zb, eave - 0.1, faces="flr")
    hips = opts.get("hips", (False, False))
    stacks_at = []                                  # (x, top) of each stack on the ridge (house_detail: aerials)
    if across:
        g = h.turned(x1)
        zr = roof(g, looks["roof"], wall, 0.0, D, w, eave, rise, hips=(False, False), verge=(0.2, 0.2), tint=tint)
        for sx in opts.get("stacks", []):
            chimney(g, looks["chimney"], D * 0.65, w / 2, zr - 0.7, zr + 1.0, tint=tint, rng=rng)
            break
    else:
        zr = roof(h, looks["roof"], wall, x0, x1, D, eave, rise, hips=hips, verge=opts.get("verge", (0.2, 0.2)),
                  gables=opts.get("gables", ends), tint=tint)
        lo_, hi_ = (D / 2 if hips[0] else 0.0), (w - D / 2 if hips[1] else w)
        for sx in opts.get("stacks", []):
            sx = float(np.clip(sx, lo_, hi_)) if lo_ <= hi_ else w / 2     # on the ridge, not over a hip
            wd = opts.get("stack_w", 0.75)
            chimney(h, looks["chimney"], x0 + sx, D / 2, zr - 0.7, zr + opts.get("stack_h", 1.05), w=0.6, wd=wd,
                    pots=opts.get("pots", 2), tint=tint, rng=rng)
            stacks_at.append((x0 + sx, zr + opts.get("stack_h", 1.05) + 0.1))
        if opts.get("dormers") and rise > 1.6:
            for c in [cols[i] for i in range(len(cols)) if i != door_i and not (opts.get("dormer_skip_bays") and i in bay_cols)][:2]:
                dormer(h, x0 + c, eave, rise / (D / 2), wall, looks["roof"], looks["win"], tint)
    for i in bay_cols:
        bay(h, x0 + cols[i], zf, nb, sh, wall, looks["win"], looks["roof"] if opts.get("bay_roof") else "lead_grey", tint,
            w=min(2.5, w * 0.42), apron=opts.get("apron"), tudor=bool(opts.get("tudor")), depth=float(opts.get("bay_depth", 0.75)),
            gable=bool(opts.get("bay_gable")))
    if opts.get("tudor") and full >= 2:
        # the upper floor white with dark studs between the windows (film row notes: "mock-Tudor", "half-timbered")
        bw = min(2.5, w * 0.42) / 2
        skip = [(o["x0"] - 0.08, o["x1"] + 0.08) for o in done if o["what"] == "win" and o["z0"] > zf + sh] + \
               [(x0 + cols[i] - bw, x0 + cols[i] + bw) for i in bay_cols if nb >= 2]
        timbering(h, x0 + 0.02, x1 - 0.02, zf + sh - 0.1, eave - 0.05, -0.03, skip)
    zg = opts.get("ground", zf)
    if door_x is not None:
        if opts.get("porch") == "gabled":
            porch_gabled(h, door_x, zf, wall, looks["roof"], looks["door"], tint)
        elif opts.get("porch") == "flat":
            porch_flat(h, door_x, zf)
        if h.near and zf - zg > 0.22 and opts.get("porch") != "gabled":
            steps(h, door_x, zf, zg, opts.get("room", 3.0))
    if opts.get("band") and h.near:                 # a painted band at the first floor
        zb_ = zf + sh - 0.05
        h.flat(opts["band"], [(x0, -0.03, zb_), (x1, -0.03, zb_), (x1, -0.03, zb_ + 0.2), (x0, -0.03, zb_ + 0.2)], (0, -1, 0))
    if h.near and getattr(h, "xc", None) is not None:
        # near-field detail (house_detail.py, scenery.house_types.extras): porches, heads, aerials, dishes, plates,
        # planters, bins, cars on drives; seeded by the house's place, never from rng (off = as before)
        house_detail.extras(h, typ, x0, x1, D, zf, zb, eave, zr, door_x, looks, opts, done, stacks_at)
    return dict(eave=eave, ridge=zr, door_x=door_x)


# ------------------------------------------------------------------------------------------ 1960s-70s house
def modern(h, fl, depth, zf, zb, S, sh, looks, rng, opts, ew, hipped, dist, mf):
    """A 1960s-70s Douglas house (forms_v031; Chris 15 Dec, review-v0.29.0 finding 2): a low-pitch roof with wide
    verges (gabled, or a shallow hip), a wide picture window and wide lights above, a flat canopy over the door and
    picture window (a balcony on top of it on balcony_share of the houses, as at St Ninian's 25.43 s), white uPVC
    frames, at most one plain stack. SEEN: St Ninian's 612-668 R (2023 onboard 25.43-25.9 s), Ago's Leap 1,395 L
    (38.9 s). ESTIMATED: every size here (read off the frames), which houses get a hip, a stack or a balcony."""
    looks = dict(looks, win="casement_white", trim="frame_white")
    stack = rng.random() < float(mf.get("stack_share", 0.5))
    res = house(h, "modern", 0.0, fl, depth, zf, zb, S, min(sh, 2.7), looks, rng,
                dict(opts, **ew, hips=(hipped, hipped), stacks=[fl - 0.6] if stack else [], pitch=float(mf.get("pitch_deg", 22.0)),
                     verge=(float(mf.get("verge_m", 0.45)),) * 2, win=(1.9, 1.2, 0.85), surrounds=False, reveal=0.08,
                     win_ground=tuple(mf.get("win_ground", (2.6, 1.55, 0.55))), stack_w=0.6, pots=1, stack_h=0.7,
                     door_hoods=0.0))
    dx = res.get("door_x")
    if dx is None or dist < 1.2:
        return res
    # the canopy: a flat slab from the door across the picture window, at the first floor (Buildings: seen from afar)
    pw = fl * (0.24 if fl >= 9.0 else 0.32)
    xa, xb = max(0.15, min(dx - 0.9, pw - 1.5)), min(fl - 0.15, max(dx + 0.9, pw + 1.5))
    cd = min(float(mf.get("canopy_depth_m", 1.0)), max(dist - 0.4, 0.5))
    zc = zf + min(sh, 2.7) - 0.05
    h.box("frame_white", xa, xb, -cd, 0.0, zc - 0.16, zc, kind="Buildings", faces="flrtu")
    if rng.random() < float(mf.get("balcony_share", 0.4)) and h.near:
        # a balcony rail on the canopy: a white top rail and a dark glass or panel infill (25.43 s)
        h.box("frame_white", xa, xb, -cd, -cd + 0.06, zc + 0.95, zc + 1.0, faces="flrtu")
        h.flat("trim_black", [(xa, -cd + 0.03, zc), (xb, -cd + 0.03, zc), (xb, -cd + 0.03, zc + 0.95), (xa, -cd + 0.03, zc + 0.95)],
               (0, -1, 0))
    return res


# ------------------------------------------------------------------------------------------ choosing the type
def film_row(sc, poly):
    """The film `building` row beside this footprint (same side, stations overlapping within 8 m; the best film
    and confidence first, then the nearest), or None. Same matching as Scenery._film_style."""
    rows = getattr(sc, "film_rows", None)
    if not rows:
        return None, None
    tree = getattr(sc, "_ht_tree", None)
    if tree is None:
        from scipy.spatial import cKDTree
        tree = sc._ht_tree = cKDTree(np.c_[sc.pe, sc.pn])
    ext = np.asarray(poly.exterior.coords)[:, :2]
    _, i = tree.query(ext)
    o = (ext[:, 0] - sc.pe[i]) * sc.le[i] + (ext[:, 1] - sc.pn[i]) * sc.ln[i]
    k = int(np.argmin(np.abs(o) - sc.half[i]))
    dist, side = float(abs(o[k]) - sc.half[i[k]]), "L" if o[k] > 0 else "R"
    s0, s1, sm = float(sc.st[i].min()), float(sc.st[i].max()), float(sc.st[i[k]])
    best = None
    for fr in rows:
        if fr["side"] != side or s1 < fr["a"] - 8 or s0 > fr["b"] + 8 or fr["value"] not in VALUE_TYPE:
            continue
        if fr["setback"] in ("0", "1", "2") and dist > 14:
            continue
        own = getattr(sc, "film_single", {}).get((fr["film"], fr["a"], fr["b"], fr["side"], fr["value"]))
        if own is not None and own != (round(float(poly.centroid.x), 1), round(float(poly.centroid.y), 1)):
            continue                                # a one-building row given to another footprint (film_buildings.apply)
        key = (fr["q"], -abs(sm - (fr["a"] + fr["b"]) / 2))
        if best is None or key > best[0]:
            best = (key, fr)
    return (best[1] if best else None), (sm, side)


def pick_type(st_, row, fl, depth):
    """(type, where it came from). The film row's value first (SEEN), else the rule's kind (ESTIMATED)."""
    storeys = float(st_.get("storeys") or 2)
    notes = (row or {}).get("notes", "").lower()
    if row is not None:
        typ = VALUE_TYPE[row["value"]]
        src = f"film:{row['film'].replace('video_', '')}@{row['t']}s"
        if st_["kind"] in ("pub", "shop") and typ not in ("pub", "shop"):
            typ = st_["kind"]                       # the map's pub or shop stays one (as Scenery._film_style)
        if typ == "detached" and re.search(r"\bcottages?\b", notes):
            typ = "cottage"
        if typ == "farmhouse" and re.search(r"barn|shed|outbuilding", notes) and not re.search(r"house|cottage", notes):
            return None, src
    else:
        typ = {"semi": "semi", "terrace": "terrace", "cottage": "cottage", "detached": "detached", "pub": "pub",
               "shop": "shop"}.get(st_["kind"])
        src = "rule"
        if typ == "shop" and not st_.get("shopfront"):
            typ = "terrace" if fl < 8 else "detached"
    if typ is None:
        return None, src
    if typ == "detached":
        if storeys < 1.4:
            typ = "bungalow"
        elif st_.get("roof_shape") in ("hipped", "pyramid") and fl >= 8.5 or re.search(r"\bbig\b|large|villa|victorian", notes):
            typ = "villa"
    if typ == "bungalow" and storeys >= 2:
        typ = "detached"
    if typ == "cottage" and storeys >= 3:
        typ = "terrace"
    return typ, src


# ------------------------------------------------------------------------------------------ Bray Hill, 1930s
TILE_NAMED = ((r"slate", None), (r"red[- ]til|terracotta|orange til", "tile_red"), (r"brown[- ]til|brown roof", "tile_brown"),
              (r"gr[ea]y til|concrete til|grey roof|gray roof", "tile_grey"))
WALL_WORDS_1930 = re.compile(r"white|cream|pebble|brick|render|stone|gr[ea]y|roughcast|pink|blue|yellow|green|magnolia|"
                             r"beige|buff|brown", re.I)


def _sw_on(sw, it):
    """An item's `switch: key` (or "!key") against the scenery config sw (landmark pass F: a range or type entry
    behind its own scenery switch); no switch or no config = on."""
    if isinstance(it.get("switch"), (list, tuple)):     # every key must hold (pass G: [bedstead_estate, bedstead_chalets])
        return all(_sw_on(sw, {"switch": k}) for k in it["switch"])
    key = str(it.get("switch") or "")
    if not key or sw is None:
        return True
    return (not sw.get(key[1:], True)) if key.startswith("!") else bool(sw.get(key, True))


def zone_1930s(c, where, sw=None):
    """The semi_1930s settings (config scenery.house_types.semi_1930s) if this house's station lies in one of its
    ranges, else None. sw: the scenery config, for a range's `switch` (landmark pass F)."""
    z = c.get("semi_1930s")
    if not z or not z.get("enabled", True) or not where or where[0] is None:
        return None
    s = float(where[0])
    fv = z.get("forms_v031") or {}
    ranges = fv.get("ranges") if fv.get("enabled", False) and fv.get("ranges") else z.get("ranges")
    for r in ranges or []:
        if isinstance(r, dict):
            # a range with its own palette (review-v0.27.0 finding 6: St Ninian's and Ago's Leap, the Douglas suburbs past
            # Bray Hill): from, to, side (L, R or B), and any of the zone's keys (walls, roofs, max_storeys, ...);
            # semis_as: detached draws a semi footprint as one detached house (the films' 1960s-70s detached houses)
            if float(r["from"]) <= s <= float(r["to"]) and r.get("side", "B") in ("B", where[1]) and r.get("enabled", True) \
                    and _sw_on(sw, r):
                r = _swap_when({"_sw": sw}, r)
                return {**z, **{k: v for k, v in r.items() if k not in ("from", "to", "side", "why", "enabled", "switch",
                                                                        "looks_when")},
                        "_sw": sw}
        elif float(r[0]) <= s <= float(r[1]):
            return z
    return None


_WARNED = set()


def _drawable(look, family_ok):
    """A look a house can be drawn in: an atlas cell, or (family_ok) a look drawn only with a textured family
    (styles.FAMILY_ONLY, e.g. tile_dark_brown: walls and roofs are always drawn textured)."""
    return look in CELLS or (family_ok and look in LOOK_FAMILY)


def _pick(rng, weights, family_ok=False, fallback="tile_brown"):
    """A look drawn from a palette's weights. family_ok (scenery.house_family_looks, landmark pass G): textured-family
    looks count too; before it, tile_dark_brown in the Bedstead range's roofs was silently dropped. A weight naming
    a look that cannot be drawn is reported once (it used to vanish without a word)."""
    keys = [k for k in weights if _drawable(k, family_ok)]
    for k in weights:
        if k not in keys and k not in _WARNED:
            _WARNED.add(k)
            print(f"house_types: palette weight names {k!r}, not a house look here "
                  f"({'unknown look' if k not in LOOK_FAMILY else 'family-only; scenery.house_family_looks is off'}): dropped")
    if not keys:
        return fallback
    p = np.array([float(weights[k]) for k in keys])
    return keys[int(rng.choice(len(keys), p=p / p.sum()))]


def _swap_when(z, o):
    """`looks_when: {switch: key, swap: {old: new}}` on a semi_1930s range or type entry (landmark pass G, Bedstead's
    dark tile): while the scenery switch is on, the entry's walls / roofs weights and its wall / roof are swapped."""
    lw = o.get("looks_when")
    if not lw or not _sw_on(z.get("_sw"), lw):
        return o
    sw = dict(lw.get("swap") or {})
    o = dict(o)
    for k in ("walls", "roofs"):
        if isinstance(o.get(k), dict):
            nw = {}
            for look, wt in o[k].items():
                nw[sw.get(look, look)] = nw.get(sw.get(look, look), 0.0) + float(wt)
            o[k] = nw
    for k in ("wall", "roof"):
        if isinstance(o.get(k), str):
            o[k] = sw.get(o[k], o[k])
    return o


def apply_1930s(z, st_, row, typ, where, poly, stats, edge_m=0.0):
    """Bray Hill's inter-war houses (see config/course.yaml scenery.house_types.semi_1930s). Changes st_ (wall, roof,
    storeys, chimney, roof_shape) and returns (type, extras): extras carries tudor, bay depth, the apron look and
    whether detached houses and bungalows get bays. Draws from its own random stream (the house's place), so the
    house's own stream, and every house outside the ranges, are as before."""
    notes = (row or {}).get("notes", "").lower()
    rng = np.random.default_rng(int(abs(float(poly.centroid.x) * 7.31 + float(poly.centroid.y) * 13.17) * 10) % 2 ** 32)
    ex = dict(tudor=False, bay_depth=float(z.get("bay_depth_m", 0.75)), bays_all=True, bay_gable=bool(z.get("bay_gable")),
              apron=(str(z.get("apron_look", "tile_brown")) if rng.random() < float(z.get("apron_share", 0.4)) else None))
    if typ == "villa" and not re.search(r"villa|victorian|large|\bbig\b", notes):
        typ = "detached"                            # the rule's "hipped and wide" villa: a 1930s detached house
    fv = z.get("forms_v031") or {}
    fv_on = bool(fv.get("enabled", False))
    for o in ((fv.get("types") or []) if fv_on else []) + list(z.get("types") or []):
        if not _sw_on(z.get("_sw"), o):
            continue
        o = _swap_when(z, o)
        if o.get("side") == where[1] and abs(float(o["station_m"]) - float(where[0])) <= float(o.get("tol_m", 6.0)) and \
                float(edge_m) <= float(o.get("max_edge_m", 1e9)):
            typ = o.get("type", typ)
            for k in ("wall", "roof"):
                if o.get(k):
                    st_[k] = o[k]
            if o.get("storeys"):
                st_["storeys"] = float(o["storeys"])
            ex["tudor"] = bool(o.get("tudor"))
            ex["fixed"] = True
            if o.get("chalet"):                     # a chalet bungalow (pass G, Bedstead): one and a half storeys
                ex["chalet"] = dict(o["chalet"]) if isinstance(o["chalet"], dict) else {}
            if isinstance(o.get("modern"), dict):   # this house's own modern form (forms_v031 types: 1,395 L no balcony)
                ex["modern_own"] = dict(o["modern"])
            if o.get("roof") and fv.get("note_roof_wins", False):
                # forms_v031.note_roof_wins (review-v0.31.0 finding 6, colour stability): where the film note names the
                # roof's colour ("half-timbered gable house, red tile roof", 1,399 R, 2023 38.9 s), the note wins over a
                # type entry's roof
                nm_ = next((look for pat, look in TILE_NAMED if re.search(pat, notes)), "none")
                if nm_ not in ("none", None) and nm_ != st_["roof"]:
                    st_["roof"] = nm_
                    stats["note_roof_kept"] = stats.get("note_roof_kept", 0) + 1
                    lw_ = o.get("looks_when")       # the type's own swap holds for the note's look too (pass G)
                    if lw_ and _sw_on(z.get("_sw"), lw_):
                        st_["roof"] = dict(lw_.get("swap") or {}).get(st_["roof"], st_["roof"])
            if o.get("form") == "modern" and fv_on:
                typ = "modern"
            stats["semi_1930s_typed"] = stats.get("semi_1930s_typed", 0) + 1
            break
    if typ in ("semi", "semi_half", "villa") and z.get("semis_as") == "detached" and not ex.get("fixed"):
        typ = "detached"
        stats["semi_1930s_as_detached"] = stats.get("semi_1930s_as_detached", 0) + 1
    if z.get("as_bungalow") and typ in ("semi", "semi_half", "villa", "detached") and not ex.get("fixed"):
        typ = "bungalow"                            # a bungalow estate (pass G: Signpost Corner, 2023 1209.4-1210.2 s)
        stats["semi_1930s_as_bungalow"] = stats.get("semi_1930s_as_bungalow", 0) + 1
    if fv_on and z.get("form") == "modern" and typ in ("semi", "semi_half", "villa", "detached") and not ex.get("fixed"):
        typ = "modern"                              # a 1960s-70s house (forms_v031: St Ninian's 612-668 R, 25.4-25.9 s)
    if typ == "modern":
        stats["modern_1960s"] = stats.get("modern_1960s", 0) + 1
    if typ not in ("semi", "semi_half", "bungalow", "detached", "modern"):
        return typ, None
    src = st_.get("source", "")
    film_wall = "film" in src.split(";type")[0] and bool(WALL_WORDS_1930.search(notes))
    if fv.get("colour_streams", False):
        # forms_v031.colour_streams (review-v0.31.0 finding 6): the wall and the roof each drawn from a stream of their
        # own, seeded by the house's place and what is drawn, so a change in the draws before them (a retyped house's
        # apron, a new range's form) cannot move them. false = the house's one stream, as 0.32.0
        seed_ = int(abs(float(poly.centroid.x) * 7.31 + float(poly.centroid.y) * 13.17) * 10)
        rng_w = np.random.default_rng((seed_ + 1013) % 2 ** 32)
        rng_r = np.random.default_rng((seed_ + 2027) % 2 ** 32)
    else:
        rng_w = rng_r = rng
    fam_ok = _sw_on(z.get("_sw"), {"switch": "house_family_looks"})
    if not ex.get("fixed"):
        if not film_wall:
            # no film colour reached this house (the rule's pastels and stone, or a row that names no wall): the street's
            st_["wall"] = "pebbledash_buff" if re.search(r"\bbrown\b", notes) else _pick(rng_w, z.get("walls") or {"pebbledash_buff": 1}, fam_ok, "pebbledash_buff")
        elif st_["wall"] == "pebbledash_grey" and re.search(r"pebble", notes) and not re.search(r"gr[ea]y|roughcast", notes):
            st_["wall"] = "pebbledash_buff"         # "pebble-dash": brown in the films (s_00700 L, s_00840 L)
        named = next((look for pat, look in TILE_NAMED if re.search(pat, notes)), "none")
        if named is None and st_["roof"].startswith("slate"):
            pass                                    # the row names slate
        elif named not in ("none", None):
            st_["roof"] = named
        else:
            st_["roof"] = _pick(rng_r, z.get("roofs") or {"tile_brown": 1}, fam_ok)
        if not re.search(r"(three|3)[- ]store?y", notes):
            st_["storeys"] = min(float(st_.get("storeys") or 2), float(z.get("max_storeys", 2)))
    w = st_["wall"]
    st_["chimney"] = "chimney_stone" if w.startswith("stone") else ("chimney_brick" if w.startswith("brick") else "chimney_render")
    if st_["roof"].startswith("tile") and typ != "modern":
        st_["roof_shape"] = "hipped"
    if typ == "modern":                             # low-pitch: gabled or a shallow hip (hip_share, ESTIMATED)
        # the range's own modern settings (review-v0.31.0 finding 7: 612-668 R hipped, SEEN 2023 25.43 s), then the
        # house's own (types); forms_v031.modern for the rest
        mf = {**(fv.get("modern") or {}), **(z.get("modern_range") or {}), **ex.pop("modern_own", {})}
        st_["roof_shape"] = "hipped" if rng.random() < float(mf.get("hip_share", 0.35)) else "gabled"
        st_["storeys"] = min(float(st_.get("storeys") or 2), 2.0)
        ex["modern"] = dict(mf)
    if typ == "bungalow":
        st_["storeys"] = 1.0
    if ex.get("chalet") is not None:
        typ = "bungalow"
        st_["storeys"] = 1.5
        st_["roof_shape"] = "gabled"
        stats["chalet_bungalow"] = stats.get("chalet_bungalow", 0) + 1
    stats["semi_1930s"] = stats.get("semi_1930s", 0) + 1
    return typ, ex


# ------------------------------------------------------------------------------------------ the hook
def draw(sc, lay, r, poly, surface, P, st_, facts, idx, ctx):
    """Draws the building as a house type and returns True, or returns False for Scenery._building to draw it.
    ctx: hr (the building's random stream), wall_tint, roof_tint, base, top_ground, to_road, dist_road, override."""
    c = sc.c.get("house_types")
    c = dict(DEFAULTS) if c is None or c is True else ({"enabled": False} if c is False else {**DEFAULTS, **c})
    if not c.get("enabled", True):          # not "on": YAML reads a bare on as true, the key
        return False
    override = ctx.get("override")
    # hand_typed_t117 (T-117, Crosby roofs): a data/building_fronts.csv look on a building no film row styles (`_hand`)
    # made it a plain block (as a landmark); the map ids listed keep their house type under the hand row's look
    # hand_typed_t120 (T-120, the QA of lap 0.40.19): the same for the QA's houses, while scenery.qa_buildings_t120 is on
    # hand_typed_t123 (T-123, buildings round 3): the same, while scenery.qa_buildings_t123 is on
    typed_ids = list(sc.c.get("hand_typed_t117") or []) + \
        (list(sc.c.get("hand_typed_t120") or []) if sc.c.get("qa_buildings_t120", False) else []) + \
        (list(sc.c.get("hand_typed_t123") or []) if sc.c.get("qa_buildings_t123", False) else [])
    hand_typed = override and override.get("_hand") and \
        str(r.get("id", ""))[:8] in {str(i_)[:8] for i_ in typed_ids}
    if override and not str(override.get("_source", "")).startswith("film") and not hand_typed:
        return False                                # a landmark keeps its own look and model
    lm = getattr(sc, "landmarks", None)
    if lm is not None and lm.for_building(idx):
        return False
    stats = sc.stats.setdefault("house_types", {})
    if st_.get("front_look") or st_.get("brand") or st_["kind"] not in HOUSE_KINDS + ("barn",):
        return False
    dist = float(ctx["dist_road"])
    rect = poly.minimum_rotated_rectangle
    rc = np.asarray(rect.exterior.coords)[:4, :2]
    if dist > c["reach_m"] or rect.area < 1.0:
        return False
    row, where = film_row(sc, poly)
    if st_["kind"] == "barn" and not (row is not None and row["value"] == "farm"):
        return False
    if poly.area / rect.area < c["min_fill"]:
        stats["not_rectangular"] = stats.get("not_rectangular", 0) + 1
        return False
    to_road = np.asarray(ctx["to_road"], float)
    cen = rc.mean(0)
    best = None
    for k in range(4):
        a, b = rc[k], rc[(k + 1) % 4]
        ln = float(np.linalg.norm(b - a))
        if ln < 0.5:
            return False
        out = np.array([b[1] - a[1], -(b[0] - a[0])]) / ln
        if np.dot(out, (a + b) / 2 - cen) < 0:
            out = -out
        sc_ = float(np.dot(out, to_road))
        if best is None or sc_ > best[0]:
            best = (sc_, a, b, ln, out)
    _, a, b, fl, out = best
    depth = rect.area / fl
    # how far the front wall stands from the road edge (ctx dist_road is the middle of the footprint), and that the
    # rectangle does not reach nearer the road than the footprint itself does (a footprint trimmed off the road, an L)
    tree = getattr(sc, "_ht_tree", None)
    if tree is None:
        from scipy.spatial import cKDTree
        tree = sc._ht_tree = cKDTree(np.c_[sc.pe, sc.pn])

    def edge_m(xy):
        _, j = tree.query(xy)
        return float((np.abs((xy[:, 0] - sc.pe[j]) * sc.le[j] + (xy[:, 1] - sc.pn[j]) * sc.ln[j]) - sc.half[j]).min())
    front = edge_m(a + np.outer(np.linspace(0.0, 1.0, max(2, int(fl // 2) + 1)), b - a))
    own = edge_m(np.asarray(poly.exterior.coords)[:, :2])
    back = max(own, 0.3) - min(front, edge_m(rc))
    if back > 0.05:                                 # set the front wall back to where the footprint's nearest point is
        if back > 2.5 or depth - back < 3.5:
            stats["front_off_footprint"] = stats.get("front_off_footprint", 0) + 1
            return False
        a, b, depth, front = a - out * back, b - out * back, depth - back, front + back
    dist = front
    depth = max(poly.area / fl, min(depth, 4.5))    # an L or T plan: the front wall where it is, the depth of its area
    if not (3.4 <= fl <= 90.0 and 3.5 <= depth <= 18.0):
        stats["odd_size"] = stats.get("odd_size", 0) + 1
        return False
    typ, src = pick_type(st_, row, fl, depth)
    # a data/building_fronts.csv row's `type` (Snugborough's town houses, 3,778-3,809 R: the nearest film rows say
    # "terrace" and "semi", the frame shows separate gabled houses): that house type. Blank = the film row's, as before
    hand_t = str(((r or {}).get("hand") or {}).get("type") or "").strip()
    if hand_t and hand_t in VALUE_TYPE.values():
        typ, src = hand_t, src + ";hand"
    if typ is None or (fl > 22.0 and typ in ("bungalow", "cottage", "detached", "villa", "farmhouse", "modern")):
        return False                                # no single house is that long: a hall or a shed, as the footprint
    z30 = zone_1930s(c, where, sc.c)
    x30 = None
    if z30:
        typ, x30 = apply_1930s(z30, st_, row, typ, where, poly, stats, edge_m=dist)
    notes = (row or {}).get("notes", "").lower()
    if typ == "farmhouse":                          # a farmhouse the rule took for a shed: stone and slate (ESTIMATED)
        if st_["wall"].startswith(("cladding", "timber", "concrete")):
            st_["wall"], st_["chimney"] = "stone_manx", "chimney_stone"
        if st_["roof"].startswith(("metal", "felt")):
            st_["roof"] = "slate_grey"
        st_["storeys"] = max(float(st_.get("storeys") or 2), 2.0)
    hr = ctx["hr"]
    near = dist <= c["near_m"]
    cx, cy = poly.centroid.x, poly.centroid.y
    t = (b - a) / fl
    h = H(lay, P, (cx, cy), a, t, -out, ctx["wall_tint"], ctx["roof_tint"], near)

    def ground(x):
        q = h.xy(x, -0.6)
        return float(surface(np.array([q[0]]), np.array([q[1]]))[0])

    xc_ = house_detail.config(c.get("extras"))
    if xc_.get("enabled", True):                    # near-field detail (house_detail.py)
        h.xc, h.stats, h.room = xc_, sc.stats.setdefault("house_extras", {}), dist

        def _gz(x, d):
            q = h.xy(x, d)
            return float(surface(np.array([q[0]]), np.array([q[1]]))[0])
        h.gz = _gz

    zb = float(ctx["base"])
    top_ground = float(ctx["top_ground"])
    S = float(st_.get("storeys") or 2)
    sh = float(st_.get("storey_h", 2.8))
    stone = st_["wall"].startswith(("stone", "sandstone"))
    brick = st_["wall"].startswith("brick")
    looks = dict(wall=st_["wall"], roof=st_["roof"], chimney=st_.get("chimney", "chimney_render"),
                 win="sash_white", door="door_black", trim="sill_stone" if stone or brick else "frame_white",
                 sign=st_.get("sign_look") or ("sign_cream" if st_["kind"] == "shop" else "trim_black"))
    ds = list(DOOR_STYLES)
    dw = np.array([DOOR_STYLES[k] for k in ds], float)

    def door_style():
        return ds[int(hr.choice(len(ds), p=dw / dw.sum()))]

    looks["door"] = door_style()
    if st_.get("wall_ground") and st_["wall_ground"] in CELLS and st_["wall_ground"] != st_["wall"]:
        # two colours: the ground floor's walls (to the first floor, at the ground at the front + one storey) in
        # wall_ground, the upper storey and gables in wall (H.wall)
        h.split = (st_["wall"], max(min(top_ground, ground(fl / 2) + 0.6), ground(fl / 2) + 0.1) + sh, st_["wall_ground"])
        stats["two_tone"] = stats.get("two_tone", 0) + 1
    shape = st_.get("roof_shape", "gabled")
    hipped = shape in ("hipped", "pyramid") or "hipped" in notes
    ew = dict(end_windows=True)
    if shape in ("flat", "mono"):
        return False                                # a flat-roofed block: as the footprint, as before
    wants_bay = bool(st_.get("bays")) or bool(re.search(r"\bbays?\b|bay window", notes))
    wants_porch = bool(re.search(r"porch", notes)) or (row is None and bool(st_.get("porch")))
    wants_dormer = bool(re.search(r"dormer", notes))
    tudor = bool(re.search(r"tudor|half.timber|timbered gable|timbering", notes)) or bool(x30 and x30["tudor"])
    bay_room = dist > 1.5                           # a bay needs the pavement clear of it
    zg_mid = ground(fl / 2)
    zf1 = max(min(top_ground, zg_mid + 0.6), zg_mid + 0.1)      # one house: floor just above the ground at its front
    units = 1
    opts = dict(ground=zg_mid, room=dist, door_hoods=float(c.get("door_hoods", 0.0)))
    apron = "chimney_brick" if st_["roof"].startswith("tile") else None
    x_bay = {}
    if x30:                                         # Bray Hill (semi_1930s): deeper bays, tile-hung or plain aprons
        apron = x30["apron"]
        x_bay = dict(bay_depth=x30["bay_depth"], bay_gable=bool(x30.get("bay_gable")))
    if typ == "terrace":
        n = max(1, int(round(fl / 5.25)))
        if fl / n > 6.4:
            n += 1
        units = n
        wu = fl / n
        cots = bool(re.search(r"cottage", notes))    # "white cottages": low storeys, small windows deep in the wall
        sh = min(sh, 2.4 if cots else 2.6)          # village terraces are low (s_23260, s_23280: eaves about 5 m)
        film_walls = [w_ for w_ in (st_.get("film_walls") or []) if w_ in CELLS]
        zfs = [ground((i + 0.5) * wu) + 0.12 for i in range(n)]
        eaves, specs = [], []
        # "blue-grey house then white cottages": the colours in the order the rider meets them (villages pass 12 Dec)
        order = bool(st_.get("film_order")) and len(film_walls) > 1
        ja, jb = (int(tree.query(q_)[1]) for q_ in (a, b))
        fwd = sc.st[jb] >= sc.st[ja]
        # T-137 (scenery.paint_t137): a colour the film row names goes to one house of the terrace, not every other one
        paint_ = None if order or "film_plural" not in st_ else _styles.paint_units(
            _styles.rng_for(("paint_units", facts["id"])), film_walls, n, bool(st_.get("film_plural")))
        for i in range(n):
            lk = dict(looks)
            lk["door"] = door_style()
            if order:
                lk["wall"] = film_walls[min(i if fwd else n - 1 - i, len(film_walls) - 1)]
            elif len(film_walls) > 1:
                lk["wall"] = str(hr.choice(film_walls))
                if paint_:
                    lk["wall"] = paint_[i]
            elif row is None and not stone and not brick and n > 1 and hr.random() < 0.45:
                lk["wall"] = _styles.paint_keep(str(hr.choice(PASTELS)), PASTELS, ("terrace_unit", facts["id"], i))
            elif paint_:
                lk["wall"] = paint_[i]
            g_ = float(hr.uniform(0.9, 1.0))
            lk["tint"] = tuple(g_ * v for v in (1.0, 1.0, 1.0))
            lk["chimney"] = "chimney_stone" if lk["wall"].startswith("stone") else (
                "chimney_brick" if lk["wall"].startswith("brick") else "chimney_render")
            lk["trim"] = "sill_stone" if lk["wall"].startswith(("stone", "brick")) else "frame_white"
            lk["win"] = "cottage_white" if cots else str(hr.choice(["sash_white", "sash_white", "casement_white", "sash_black",
                                                                    "cottage_white"]))
            jit = float(hr.uniform(-0.18, 0.22)) if n > 1 else 0.0
            specs.append((lk, jit))
            eaves.append(zfs[i] + int(S) * sh + 0.25 + jit)
        for i in range(n):
            lk, jit = specs[i]
            left_hi = i == 0 or eaves[i] > eaves[i - 1] + 0.04
            right_hi = i == n - 1 or eaves[i] > eaves[i + 1] + 0.04
            o_ = dict(ends=(left_hi, right_hi), gables=(left_hi, right_hi),
                      verge=(0.15 if i == 0 else 0.0, 0.15 if i == n - 1 else 0.0),
                      stacks=[0.35 if i == 0 else 0.0] + ([wu - 0.35] if i == n - 1 else []), stack_w=0.95,
                      pots=int(hr.integers(2, 5)), mirror=bool(i % 2), bays=(1 if wants_bay and bay_room and wu >= 4.7 else 0),
                      win=(0.8, 1.0, 0.95) if cots else (1.0, 1.35, 0.85), reveal=0.22 if cots else 0.12,
                      ground=ground((i + 0.5) * wu), surrounds=(not cots) and hr.random() < 0.4, pitch=36.0,
                      porch=("gabled" if wants_porch and dist > 2.2 and hr.random() < 0.6 else None))
            # the storey height carries each house's own eaves height
            house(h, "terrace", i * wu, (i + 1) * wu, depth, zfs[i], zb, S, sh + jit / max(int(S), 1), lk, hr, o_)
    elif typ == "semi":
        hipped = hipped or "map:roof_shape" not in st_.get("source", "")     # the films' semis are hipped (Crosby, s_07200)
        pairs = max(1, int(round(fl / 14.5)))
        if fl < 9.0:                                # the map has this half on its own
            typ = "semi_half"
            mirror = hr.random() < 0.5
            j_ = [j for j in sc._btree.query(poly.buffer(0.6)) if j != idx and sc._bpolys[j].distance(poly) < 0.6] \
                if hasattr(sc, "_btree") else []
            if j_:
                nb_ = sc._bpolys[j_[0]].centroid
                mirror = float(np.dot(np.array([nb_.x, nb_.y]) - a, t)) < fl / 2     # the door goes to the party side
            lk = dict(looks, win="casement_white")
            house(h, "semi_half", 0.0, fl, depth, zf1, zb, S, sh, lk, hr,
                  dict(opts, **ew, tudor=tudor, hips=(hipped and not mirror, hipped and mirror), ends=(True, True), mirror=not mirror,
                       stacks=[0.4 if mirror else fl - 0.4],
                       bays=(min(int(S), 2) if bay_room else 0), bay_roof=True,
                       apron=apron, win=(1.0, 1.3, 0.9), pitch=35.0, **x_bay))
        else:
            units = pairs * 2
            gap = 2.6 if pairs > 1 else 0.0
            wp = (fl - gap * (pairs - 1)) / pairs
            film_walls = [w_ for w_ in (st_.get("film_walls") or []) if w_ in CELLS]
            # T-137 (scenery.paint_t137): a colour the film row names goes to one pair, not every other one
            paint_ = None if "film_plural" not in st_ else _styles.paint_units(
                _styles.rng_for(("paint_units", facts["id"])), film_walls, pairs, bool(st_.get("film_plural")))
            for p_ in range(pairs):
                xa = p_ * (wp + gap)
                lk = dict(looks, win="casement_white")
                if len(film_walls) > 1:
                    lk["wall"] = str(hr.choice(film_walls))
                    if paint_:
                        lk["wall"] = paint_[p_]
                g_ = float(hr.uniform(0.9, 1.0))
                lk["tint"] = (g_, g_, g_)
                zf = (ground(xa + wp / 2) + 0.25) if pairs > 1 else zf1
                kw = dict(end_windows=True, tudor=tudor, bays=(min(int(S), 2) if bay_room else 0), bay_roof=True, win=(1.0, 1.3, 0.9), pitch=35.0,
                          apron=apron, ground=ground(xa + wp / 2), **x_bay)
                house(h, "semi_half", xa, xa + wp / 2, depth, zf, zb, S, sh, dict(lk, door=door_style()), hr,
                      dict(kw, hips=(hipped, False), ends=(True, False), gables=(True, False), verge=(0.2, 0.0),
                           mirror=True, stacks=[wp / 2], stack_w=1.3, pots=4))
                house(h, "semi_half", xa + wp / 2, xa + wp, depth, zf, zb, S, sh, dict(lk, door=door_style()), hr,
                      dict(kw, hips=(False, hipped), ends=(False, True), gables=(False, True), verge=(0.0, 0.2),
                           mirror=False, stacks=[]))
                if depth > 5 and dist > 1.8:
                    canopy(h, xa + wp / 2 - 1.75, xa + wp / 2 + 1.75, zf, st_["roof"])
    elif typ == "bungalow" and x30 and x30.get("chalet") is not None:
        # a chalet bungalow (landmark pass G, Bedstead 59,255 and 59,270 R; SEEN 2023 onboard 1221.6 and 1222.6 s):
        # eaves at one storey and a knee wall, a steep gabled roof with dormers, a front gable over a one-storey bay
        # (mock-Tudor where the type says). ESTIMATED: pitch, dormer count (house() puts one over each window column
        # but the door's, two at most), knee wall (house(): 1.15 m for the half storey).
        ch_ = x30["chalet"]
        looks["win"] = "casement_white"
        house(h, "bungalow", 0.0, fl, depth, zf1, zb, 1.5, 2.45, looks, hr,
              dict(opts, **ew, hips=(False, False), stacks=[fl * 0.3], pitch=float(ch_.get("pitch_deg", 42.0)), pots=1,
                   dormers=bool(ch_.get("dormers", True)), win=(1.2, 1.25, 0.9), stack_h=0.8, tudor=bool(x30.get("tudor")),
                   bay_max=1, dormer_skip_bays=True, **dict(x_bay, bays=1, bay_roof=True, bay_gable=True)))
    elif typ == "bungalow":
        looks["win"] = "casement_white"
        across = fl < 0.72 * depth
        house(h, "bungalow", 0.0, fl, depth, zf1, zb, 1, 2.45, looks, hr,
              dict(opts, **ew, hips=(hipped, hipped), stacks=[fl * 0.3] if hr.random() < 0.6 else [], pitch=27.0, pots=1,
                   dormers=wants_dormer, porch="gabled" if wants_porch and dist > 2.2 else None, ridge_across=across and not x30,
                   win=(1.2, 1.25, 0.9), stack_h=0.8, **(dict(x_bay, bays=1, bay_roof=True) if x30 and bay_room else {})))
    elif typ == "cottage":
        looks["win"] = "cottage_white"
        Sc = S if S in (1.0, 1.5, 2.0) else min(S, 2.0)
        house(h, "cottage", 0.0, fl, depth, zf1, zb, Sc, 2.4, looks, hr,
              dict(opts, **ew, stacks=[0.4, fl - 0.4] if fl > 6 else [0.4], pitch=40.0, reveal=0.22, win=(0.8, 1.0, 0.95),
                   porch="gabled" if wants_porch and dist > 2.2 else None, verge=(0.1, 0.1), pots=1, stack_w=0.8))
    elif typ in ("detached", "farmhouse"):
        out_w = 0.0
        if typ == "farmhouse" and fl >= 13.0:       # a lower stone outbuilding on one gable, inside the footprint
            out_w = min(5.0, fl * 0.33)
            x_o = (fl - out_w, fl) if hr.random() < 0.5 else (0.0, out_w)
            ho = H(lay, P, (cx, cy), a, t, -out, ctx["wall_tint"], ctx["roof_tint"], near)
            ze = zf1 + 2.5
            lo = dict(looks, wall="stone_manx", roof="slate_grey")
            ho.wall("stone_manx", [(x_o[0], 0.6, zb), (x_o[1], 0.6, zb), (x_o[1], 0.6, ze), (x_o[0], 0.6, ze)], (0, -1, 0))
            ho.door("door_green", [(sum(x_o) / 2 - 0.6, 0.57, zf1), (sum(x_o) / 2 + 0.6, 0.57, zf1), (sum(x_o) / 2 + 0.6, 0.57, zf1 + 2.0),
                                   (sum(x_o) / 2 - 0.6, 0.57, zf1 + 2.0)], (0, -1, 0))
            for xe, sg in ((x_o[0], -1), (x_o[1], 1)):
                ho.wall("stone_manx", [(xe, 0.6, zb), (xe, depth - 0.6, zb), (xe, depth - 0.6, ze), (xe, 0.6, ze)], (sg, 0, 0))
            ho.wall("stone_manx", [(x_o[0], depth - 0.6, zb), (x_o[1], depth - 0.6, zb), (x_o[1], depth - 0.6, ze),
                                   (x_o[0], depth - 0.6, ze)], (0, 1, 0))
            g = copy.copy(ho)
            g.o = ho.o + ho.inw * 0.6
            roof(g, lo["roof"], "stone_manx", x_o[0], x_o[1], depth - 1.2, ze, min(math.tan(math.radians(35)) * (depth - 1.2) / 2, 3.0),
                 verge=(0.1, 0.1))
            hx = (0.0, fl - out_w) if x_o[0] > 0 else (out_w, fl)
        else:
            hx = (0.0, fl)
        w_ = hx[1] - hx[0]
        across = w_ < 0.72 * depth and typ == "detached"
        house(h, "detached", hx[0], hx[1], depth, zf1, zb, S, sh, looks, hr,
              {**dict(opts, **ew, hips=(hipped, hipped), stacks=([0.4, w_ - 0.4] if w_ > 8 and not hipped else [w_ - 0.4 if not hipped else w_ / 2]),
                      porch=("gabled" if wants_porch and dist > 2.2 else None), bays=(1 if wants_bay and bay_room else 0),
                      dormers=wants_dormer, ridge_across=across, win=(1.0, 1.35, 0.85), pitch=37.0,
                      surrounds=stone or hr.random() < 0.3),
               **(dict(x_bay, bays=min(int(S), 2), bay_roof=True, tudor=tudor, ridge_across=False, apron=apron)
                  if x30 and typ == "detached" and bay_room else {})})
    elif typ == "modern":
        modern(h, fl, depth, zf1, zb, S, sh, looks, hr, opts, ew, hipped, dist, (x30 or {}).get("modern") or {})
    elif typ == "villa":
        house(h, "villa", 0.0, fl, depth, zf1, zb, max(S, 2), max(sh, 3.0), looks, hr,
              dict(opts, **ew, hips=(True, True) if fl > depth * 0.9 else (False, False),
                   stacks=[fl * 0.25, fl * 0.75] if fl > 9 else [fl / 2], bays=(1 if bay_room and fl >= 8.5 else 0),
                   porch="flat" if dist > 2.4 else None, win=(1.05, 1.7, 0.75), pitch=33.0, surrounds=True,
                   band="frame_white" if not stone else "sill_stone", stack_w=1.0, pots=3, dormers=wants_dormer))
    elif typ in ("shop", "pub"):
        if S < 2:
            S = 2.0 if typ == "pub" else S
        if typ == "shop" and S < 2:
            # a single-storey shop: the shopfront under a parapet-height wall
            sh = 3.4
        looks["win"] = "sash_white"
        res = house(h, typ, 0.0, fl, depth, zf1, zb, S, max(sh, 3.0) if typ == "pub" else sh, looks, hr,
                    dict(opts, **ew, hips=(hipped, hipped), stacks=[0.45, fl - 0.45] if fl > 9 else [0.45], pitch=36.0,
                         surrounds=typ == "pub", win=(1.05, 1.5, 0.85), stack_w=0.95, pots=3))
        if typ == "pub":
            sign = st_.get("sign_look") or "trim_black"
            zs = zf1 + max(sh, 3.0) - 0.42
            h.box(sign, 0.25, fl - 0.25, -0.05, 0.0, zs, zs + 0.55, kind="Buildings", faces="flrtu")
            h.flat("trim_black" if not stone else "sill_stone", [(0, -0.015, zb), (fl, -0.015, zb), (fl, -0.015, zf1 + 0.55),
                                                                  (0, -0.015, zf1 + 0.55)], (0, -1, 0), kind="Buildings")
            if near:
                ink = "trim_black" if sign in ("sign_cream", "render_white", "score_white", "frame_white") else "score_white"
                strokes(h, 0.6, fl - 0.6, zs + 0.12, zs + 0.43, ink, 0.06, hr)
                # doorcase: pilasters and a hood
                dx = res["door_x"]
                if dx is not None:
                    for sx in (-1, 1):
                        h.box("frame_white", dx + sx * 0.62 - 0.09, dx + sx * 0.62 + 0.09, -0.1, 0.0, zf1, zf1 + 2.3, faces="flr")
                    h.box("frame_white", dx - 0.85, dx + 0.85, -0.3, 0.0, zf1 + 2.3, zf1 + 2.45, faces="flrtu")
                # hanging sign on a bracket
                h.box("trim_black", 0.57, 0.63, -1.0, 0.0, zf1 + 3.9, zf1 + 3.96, faces="lrtu")
                h.box(st_.get("sign_look") or "sign_red", 0.57, 0.63, -0.95, -0.2, zf1 + 3.0, zf1 + 3.85, faces="lrfbu")
    else:
        return False
    st_["house_type"] = typ
    st_["source"] = (st_.get("source", "rule") + ";") + f"type:{typ}({src})"
    stats[typ] = stats.get(typ, 0) + 1
    stats["from_film" if row is not None else "from_rule"] = stats.get("from_film" if row is not None else "from_rule", 0) + 1
    stats["near" if near else "mid"] = stats.get("near" if near else "mid", 0) + 1
    if not hasattr(sc, "house_type_rows"):
        sc.house_type_rows = []
    sc.house_type_rows.append(dict(station_m=int(where[0]) if where else "", side=where[1] if where else "", type=typ,
                                   houses=units, front_m=round(fl, 1), depth_m=round(depth, 1), storeys=S,
                                   wall=st_["wall"], roof=st_["roof"], edge_m=round(dist, 1), level="near" if near else "mid",
                                   film_setback=(row or {}).get("setback", ""),
                                   source=src, notes=(row or {}).get("notes", "")[:80]))
    return True


def report(sc, out):
    """Writes <out>/house_types.csv: every building drawn as a house type, and where its type came from."""
    rows = sorted(getattr(sc, "house_type_rows", []), key=lambda r_: (r_["station_m"] if r_["station_m"] != "" else 0))
    if out is None or not rows:
        return
    with open(out / "house_types.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    s = sc.stats.get("house_types", {})
    print("house types: " + ", ".join(f"{k} {v}" for k, v in sorted(s.items())), flush=True)
    x_ = sc.stats.get("house_extras")
    if x_:
        print("house extras: " + ", ".join(f"{k} {v}" for k, v in sorted(x_.items())), flush=True)
