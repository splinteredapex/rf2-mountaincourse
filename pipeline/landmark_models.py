"""Detailed models for the named course landmarks (config/landmarks.yaml `model:`), and the small parts
they are made of (framed sash windows, doors with surrounds, porches, dormers, chimney stacks with pots,
pub benches, shop fronts, bay windows).

Footprints and positions stay MEASURED (map). Everything a model adds is ESTIMATED from the 2011 onboard
film and general knowledge of the place: storey counts, dormer counts, window sizes, colours, the
Grandstand's seating and control tower, the scoreboard grid, the tram car. Each model reads its options
from the landmark's `model_opts:` so a photo can correct it without touching code.

Parts use the atlas cells, the textured wall families and the drawn-window atlas (bld_window), so a detailed
building costs no extra materials.
"""
from __future__ import annotations
import math
import numpy as np
import shapely
from shapely.geometry import Point

from styles import Frame, roof_function, window_uv

KIND = "Buildings"


# ---------------------------------------------------------------------- primitives
def _abox(lay, kind, look, x, y, z, P, sx, sy, sz, heading, top=True):
    """A box (as scenery.abox) whose faces use the textured wall family where the look has one."""
    c, s = math.cos(heading), math.sin(heading)
    ax, ay = np.array([c, s]) * sx / 2, np.array([-s, c]) * sy / 2
    corners = [np.array([x, y]) + u * ax + v * ay for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        nrm = (a + b) / 2 - [x, y]
        rect(lay, look, (x, y), a, b, z, z + sz, nrm / max(np.linalg.norm(nrm), 1e-9), P, 0.0, kind)
    if top:
        lay.textured(kind, look, x, y, [P(*p, z + sz) for p in corners], np.array([0, 0, 1.0]), corners=False)


def _up():
    return np.array([0.0, 0.0, 1.0])


def _prism(lay, kind, look, pts, z0, z1, P, top=True, glaze=None):
    """An upright prism on a convex plan (2D points in order): side faces, and a top. glaze = (style, bay_m, z_from):
    the sides above z_from are drawn as a row of windows from the bld_window atlas instead of the look."""
    pts = [np.asarray(q, float) for q in pts]
    cen = np.mean(pts, axis=0)
    for k in range(len(pts)):
        a, b = pts[k], pts[(k + 1) % len(pts)]
        ln = float(np.linalg.norm(b - a))
        if ln < 1e-6:
            continue
        t = (b - a) / ln
        out = np.array([t[1], -t[0]])
        if float(np.dot(out, (a + b) / 2 - cen)) < 0:
            out, a, b, t = -out, b, a, -t
        zs = z1 if not glaze else glaze[2]
        if zs > z0:
            rect(lay, look, cen, a, b, z0, zs, out, P, 0.0, kind)
        if glaze:
            n = max(1, int(round(ln / glaze[1])))
            for i in range(n):
                rect(lay, "win:" + glaze[0], cen, a + t * ln * i / n, a + t * ln * (i + 1) / n, zs, z1, out, P, 0.0, kind)
    if top:
        for i in range(1, len(pts) - 1):
            lay.look(kind, look, cen[0], cen[1], [P(*pts[0], z1), P(*pts[i], z1), P(*pts[i + 1], z1)], _up(), corners=False)


def rect(lay, look, c, a, b, z0, z1, out, P, off=0.03, kind=KIND):
    """A flat rectangle on a wall: from 2D a to b, z0 to z1, pushed `off` metres out along `out`."""
    a2, b2 = a + out * off, b + out * off
    pts = [P(*a2, z0), P(*b2, z0), P(*b2, z1), P(*a2, z1)]
    if look.startswith("win:"):                    # a drawn window or shop front from the bld_window atlas
        lay.mesh(kind, "bld_window", c[0], c[1]).face(pts, np.array([*out, 0.0]), window_uv(look[4:]))
    else:                                          # textured wall family where the look has one, else atlas
        lay.textured(kind, look, c[0], c[1], pts, np.array([*out, 0.0]))


def brand_image(pid):
    """The branding panel `pid` when images are on (config/branding.yaml), else None (draw the block letters)."""
    import branding
    return pid if pid and branding.enabled(pid) else None


def brand(lay, c, a, b, z0, z1, out, P, pid, off=0.03, kind=KIND):
    """A branding panel (pipeline/branding.py atlas, material bld_brand: a logo on its band colour, or cut-out painted
    lettering) on a wall from 2D a (the viewer's left) to b, z0 to z1, pushed `off` metres out along `out`."""
    import branding
    a2, b2 = np.asarray(a, float) + out * off, np.asarray(b, float) + out * off
    pts = [P(*a2, z0), P(*b2, z0), P(*b2, z1), P(*a2, z1)]
    lay.mesh(kind, branding.MATERIAL, c[0], c[1]).face(pts, np.array([*out, 0.0]), branding.panel_uv(pid))


def _brand_aspect(pid):
    import branding
    return branding.aspect(pid)


def brand_at(lay, c, mid, t, out, z0, h, pid, P, max_w=None, off=0.06, kind=KIND):
    """A branding panel centred at mid (t: the viewer's right along the wall), bottom at z0, h high and as wide as
    its shape gives (config/branding.yaml size_m), narrowed with its height to max_w. Returns its width."""
    import branding
    w = h * branding.aspect(pid)
    if max_w and w > max_w:
        h, w = h * max_w / w, max_w
    brand(lay, c, mid - t * w / 2, mid + t * w / 2, z0, z0 + h, out, P, pid, off, kind)
    return w


def window(lay, c, mid, t, out, z0, w, h, P, frame="frame_white", bars=False, sill=True, kind=KIND, style="sash_white",
           sill_look="sill_stone"):
    """Window: a drawn window (bld_window atlas: frame, bars and glass in the texture) in a painted
    surround, with a stone sill. bars=True adds modelled glazing bars over plain glass instead."""
    fw = 0.09
    rect(lay, "window" if bars else "win:" + style, c, mid - t * w / 2, mid + t * w / 2, z0, z0 + h, out, P, 0.03, kind)
    rect(lay, frame, c, mid - t * (w / 2 + fw), mid - t * w / 2, z0, z0 + h + fw, out, P, 0.05, kind)
    rect(lay, frame, c, mid + t * w / 2, mid + t * (w / 2 + fw), z0, z0 + h + fw, out, P, 0.05, kind)
    rect(lay, frame, c, mid - t * w / 2, mid + t * w / 2, z0 + h, z0 + h + fw, out, P, 0.05, kind)
    if bars:
        rect(lay, frame, c, mid - t * 0.025, mid + t * 0.025, z0, z0 + h, out, P, 0.045, kind)
        rect(lay, frame, c, mid - t * w / 2, mid + t * w / 2, z0 + h * 0.5 - 0.03, z0 + h * 0.5 + 0.03, out, P, 0.045, kind)
    if sill:
        q = mid + out * 0.07
        _abox(lay, kind, sill_look, q[0], q[1], z0 - 0.1, P, w + 0.3, 0.16, 0.1, math.atan2(t[1], t[0]))


def arch_head(lay, c, mid, t, out, zs, w, P, frame="frame_white", hood="trim_black", hood_w=0.13, segments=7, kind=KIND):
    """A semicircular head on a window of width w whose top is at zs: glass in the half-round (stacked slices of the
    plain window glass), the frame round it and a hood mould standing proud over it, in `hood` (painted black at
    Ginger Hall). About 4 + 3 x segments faces. Shape SEEN; radius (half the window) and hood width ESTIMATED."""
    r = w / 2
    k_ = 4
    for i in range(k_):                                              # glass: horizontal slices under the arc
        y0, y1 = r * i / k_, r * (i + 1) / k_
        hw = math.sqrt(max(r * r - ((y0 + y1) / 2) ** 2, 0.0))
        rect(lay, "window", c, mid - t * hw, mid + t * hw, zs + y0, zs + y1, out, P, 0.03, kind)
    th = np.linspace(0.0, math.pi, segments + 1)
    for look_, r0, r1, off in ((frame, r, r + 0.09, 0.05), (hood, r + 0.09, r + 0.09 + hood_w, 0.08)):
        for j in range(segments):
            a0, a1 = th[j], th[j + 1]
            p_ = [(r0, a0), (r0, a1), (r1, a1), (r1, a0)]
            pts = [P(*(mid + t * (rr * math.cos(aa)) + out * off), zs + rr * math.sin(aa)) for rr, aa in p_]
            lay.textured(kind, look_, c[0], c[1], pts[::-1], np.array([*out, 0.0]))
    for sd in (-1, 1):                                               # the hood's short drops at the springing
        e = mid + t * sd * (r + 0.09 + hood_w / 2)
        rect(lay, hood, c, e - t * hood_w / 2, e + t * hood_w / 2, zs - 0.12, zs, out, P, 0.08, kind)


def door(lay, c, mid, t, out, z0, P, look="door", frame="frame_white", w=1.0, h=2.1, fanlight=True, kind=KIND):
    """Panelled door with a painted surround, a fanlight over it and a stone step."""
    rect(lay, look, c, mid - t * w / 2, mid + t * w / 2, z0, z0 + h, out, P, 0.03, kind)
    top = z0 + h
    if fanlight:
        rect(lay, "window", c, mid - t * w / 2, mid + t * w / 2, top + 0.08, top + 0.45, out, P, 0.03, kind)
        top += 0.45
    sw = 0.14
    rect(lay, frame, c, mid - t * (w / 2 + sw), mid - t * w / 2, z0, top + sw, out, P, 0.06, kind)
    rect(lay, frame, c, mid + t * w / 2, mid + t * (w / 2 + sw), z0, top + sw, out, P, 0.06, kind)
    rect(lay, frame, c, mid - t * w / 2, mid + t * w / 2, top, top + sw, out, P, 0.06, kind)
    if fanlight:
        rect(lay, frame, c, mid - t * w / 2, mid + t * w / 2, z0 + h, z0 + h + 0.08, out, P, 0.05, kind)
    q = mid + out * 0.25
    _abox(lay, kind, "sill_stone", q[0], q[1], z0 - 0.25, P, w + 0.5, 0.45, 0.25, math.atan2(t[1], t[0]))


def gable_roof(lay, look, c, p0, p1, half_w, z_eave, rise, P, kind="Roofs", ends_look=None):
    """A small pitched roof over the line p0 -> p1 (ridge), half_w either side; optional gable ends."""
    t = (p1 - p0) / max(np.linalg.norm(p1 - p0), 1e-9)
    n = np.array([-t[1], t[0]])
    for s in (1, -1):
        e0, e1 = p0 + n * s * half_w, p1 + n * s * half_w
        pts = [P(*e0, z_eave), P(*e1, z_eave), P(*p1, z_eave + rise), P(*p0, z_eave + rise)]
        lay.look(kind, look, c[0], c[1], pts if s > 0 else pts[::-1], np.array([*(n * s), 1.0]), corners=True)
    if ends_look:
        for p, s in ((p0, -1), (p1, 1)):
            a, b = p - n * half_w, p + n * half_w
            lay.look(KIND, ends_look, c[0], c[1], [P(*a, z_eave), P(*b, z_eave), P(*p, z_eave + rise)],
                     np.array([*(t * s), 0.0]), corners=False)


def chimney(lay, c, xy, z0, top, P, heading, look="chimney_render", pots=2, size=(0.75, 0.9), pot_look="pot_terracotta"):
    """Stack with a projecting cap and pots (terracotta unless `pot_look`: pot_buff, Kate's road gable, 15 Dec)."""
    _abox(lay, "Roofs", look, xy[0], xy[1], z0, P, size[0], size[1], top - z0, heading)
    _abox(lay, "Roofs", "sill_stone", xy[0], xy[1], top, P, size[0] + 0.12, size[1] + 0.12, 0.1, heading)
    if pots:
        u = np.array([math.cos(heading), math.sin(heading)])
        v = np.array([-u[1], u[0]])
        for k in range(pots):
            off = (k - (pots - 1) / 2) * min(0.32, size[1] / max(pots, 1))
            q = xy + v * off
            _abox(lay, "Roofs", pot_look, q[0], q[1], top + 0.1, P, 0.2, 0.2, 0.45, heading)


def bench(lay, c, xy, heading, z, P):
    """Pub picnic bench: table with a seat each side."""
    u = np.array([math.cos(heading), math.sin(heading)])
    v = np.array([-u[1], u[0]])
    _abox(lay, "RaceDay", "pole_wood", xy[0], xy[1], z + 0.7, P, 1.8, 0.75, 0.05, heading)
    for s in (-1, 1):
        q = xy + v * s * 0.62
        _abox(lay, "RaceDay", "pole_wood", q[0], q[1], z + 0.42, P, 1.8, 0.26, 0.04, heading)
        q2 = xy + u * s * 0.7
        _abox(lay, "RaceDay", "pole_wood", q2[0], q2[1], z, P, 0.08, 1.5, 0.7, heading, top=False)



# ---------------------------------------------------------------------- painted lettering
# 3 x 5 block font for names painted on walls and gables (pub names, place names). Each glyph is 5 rows
# of 3 cells, "1" = painted. Unknown characters draw as a solid bar.
FONT = {
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"], "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"], "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"], "H": ["101", "101", "111", "101", "101"], "I": ["111", "010", "010", "010", "111"],
    "J": ["001", "001", "001", "101", "010"], "K": ["101", "110", "100", "110", "101"], "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"], "N": ["110", "101", "101", "101", "101"], "O": ["010", "101", "101", "101", "010"],
    "P": ["110", "101", "110", "100", "100"], "Q": ["010", "101", "101", "110", "011"], "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"], "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"], "W": ["101", "101", "111", "111", "101"], "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"], "Z": ["111", "001", "010", "100", "111"], "-": ["000", "000", "111", "000", "000"],
    "'": ["1", "1", "0", "0", "0"], "&": ["010", "101", "010", "101", "011"], ".": ["000", "000", "000", "000", "010"],
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"], "2": ["110", "001", "010", "100", "111"],
    "3": ["110", "001", "010", "001", "110"], "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "110", "101", "010"], "7": ["111", "001", "010", "010", "010"], "8": ["010", "101", "010", "101", "010"],
    "9": ["010", "101", "011", "001", "110"],
    "+": ["010", "111", "010", "010", "010"],          # a cross (T-047: the Parish of Lezayre's sign, our own drawing)
}


# 5 x 7 font for lettering big enough to read from the road (h >= FINE_FROM_M): pub and brewery names on walls and
# gables (review-v16v 4: OKELL'S at Quarterbridge pixelated at 20 m in the 3 x 5 font). Rounded bowls, diagonals.
FONT7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["111", "010", "010", "010", "010", "010", "111"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "-": ["0000", "0000", "0000", "1111", "0000", "0000", "0000"],
    "'": ["1", "1", "1", "0", "0", "0", "0"], ".": ["0", "0", "0", "0", "0", "0", "1"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
}
FINE_FROM_M = 0.28      # letters this tall or taller use FONT7


def _glyph_rects(rows):
    """Cover a glyph's painted cells with few rectangles: horizontal runs of two or more cells per row, then the
    remaining single cells merged down their column. Returns (col0, col1, row0, row1), rows counted from the top."""
    nr, nc = len(rows), len(rows[0])
    used = [[False] * nc for _ in range(nr)]
    out = []
    for r, bits in enumerate(rows):
        k = 0
        while k < nc:
            if bits[k] == "1":
                e = k
                while e + 1 < nc and bits[e + 1] == "1":
                    e += 1
                if e > k:
                    out.append((k, e + 1, r, r + 1))
                    for q in range(k, e + 1):
                        used[r][q] = True
                k = e + 1
            else:
                k += 1
    for k in range(nc):
        r = 0
        while r < nr:
            if rows[r][k] == "1" and not used[r][k]:
                e = r
                while e + 1 < nr and rows[e + 1][k] == "1" and not used[e + 1][k]:
                    e += 1
                out.append((k, k + 1, r, e + 1))
                r = e + 1
            else:
                r += 1
    return out


def letters(lay, c, mid, t, out, z0, h, text, ink, P, kind=KIND, off=0.06, arch=0.0):
    """Paint `text` centred on a wall at mid (letters h high, bottom at z0) as block-font strokes: the 5 x 7 font
    from FINE_FROM_M up, the 3 x 5 font below it. arch (5 x 7 font only): the middle glyph stands this much higher
    than the ends, the line bowed on a parabola (CREG-NY-BAA over the second line, 2023 onboard 1145.5 s)."""
    text = str(text).upper()
    if h >= FINE_FROM_M:
        pz = h / 7.0
        px = pz * 0.92                                  # cells a touch narrow: about as wide overall as the 3 x 5 font
        advs = [px * (len(FONT7.get(ch, ["11111"])[0]) + 1) for ch in text]
        w = sum(advs) - px
        left = mid - t * w / 2
        xs = np.concatenate([[0.0], np.cumsum(advs)[:-1]])
        for j, ch in enumerate(text):
            if ch == " ":
                continue
            x0 = left + t * float(xs[j])
            gw = px * len(FONT7.get(ch, ["11111"])[0])
            xc = (float(xs[j]) + gw / 2 - w / 2) / max(w / 2, 1e-6)
            zz = z0 + arch * (1.0 - xc * xc)
            for c0, c1, r0, r1 in _glyph_rects(FONT7.get(ch, ["11111"] * 7)):
                rect(lay, ink, c, x0 + t * (c0 * px), x0 + t * (c1 * px), zz + h - r1 * pz, zz + h - r0 * pz, out, P, off, kind)
        return w
    px = h / 5.0
    # each glyph advances its own width plus one cell (the apostrophe is one cell wide, 13 Dec: OKELL'S at Quarterbridge
    # read with a letter-wide gap)
    advs = [px * (len(FONT.get(ch, ["111"])[0]) + 1) for ch in text]
    w = sum(advs) - px
    left = mid - t * w / 2
    xs = np.concatenate([[0.0], np.cumsum(advs)[:-1]])
    for j, ch in enumerate(text):
        if ch == " ":
            continue
        rows = FONT.get(ch, ["111"] * 5)
        x0 = left + t * float(xs[j])
        for r, bits in enumerate(rows):
            zt = z0 + h - r * px
            k = 0
            nb = len(bits)
            while k < nb:
                if bits[k] == "1":
                    e = k
                    while e + 1 < nb and bits[e + 1] == "1":
                        e += 1
                    rect(lay, ink, c, x0 + t * (k * px), x0 + t * ((e + 1) * px), zt - px, zt, out, P, off, kind)
                    k = e + 1
                else:
                    k += 1
    return w

# ---------------------------------------------------------------------- facade helpers
def facade_edges(g, min_len=2.2):
    """Wall edges of a footprint: (a, b, length, outward, facing the road -1..1, along-unit)."""
    ext = g["ext"]
    out = []
    for k in range(len(ext)):
        a, b = ext[k], ext[(k + 1) % len(ext)]
        ln = float(np.linalg.norm(b - a))
        if ln < min_len:
            continue
        t = (b - a) / ln
        o = np.array([t[1], -t[0]])
        out.append((a, b, ln, o, float(np.dot(o, g["to_road"])), t))
    return out


def wall_top(g, xy):
    return g["eave"] + float(g["fr"](np.atleast_2d(xy))[0])


def shopfront(lay, c, a, b, t, out, z0, P, fascia="sign_cream", frame="trim_black", kind=KIND):
    """Victorian shop front: stall riser, glazing with mullions, pilasters each end, fascia board."""
    ln = float(np.linalg.norm(b - a))
    a, b = a + t * 0.35, b - t * 0.35
    ln -= 0.7
    if ln < 2.0:
        return
    rect(lay, frame, c, a, b, z0, z0 + 0.55, out, P, 0.05, kind)                      # stall riser
    rect(lay, "shopfront", c, a, b, z0 + 0.55, z0 + 2.6, out, P, 0.03, kind)          # glass
    n = max(1, int(ln // 1.4))
    for k in range(n + 1):
        q = a + t * (ln * k / n)
        rect(lay, frame, c, q - t * 0.05, q + t * 0.05, z0 + 0.55, z0 + 2.6, out, P, 0.05, kind)
    rect(lay, frame, c, a, b, z0 + 2.15, z0 + 2.22, out, P, 0.05, kind)               # transom
    for q in (a, b):                                                                    # pilasters
        rect(lay, frame, c, q - t * 0.22, q + t * 0.22, z0, z0 + 3.35, out, P, 0.09, kind)
    rect(lay, fascia, c, a - t * 0.2, b + t * 0.2, z0 + 2.7, z0 + 3.3, out, P, 0.1, kind)
    rect(lay, frame, c, a - t * 0.25, b + t * 0.25, z0 + 3.3, z0 + 3.4, out, P, 0.12, kind)  # cornice


def bay_window(lay, c, mid, t, out, z0, z1, P, w=2.2, depth=0.7, wall="render_white", frame="frame_white",
               roof="lead_grey", kind=KIND, style="sash_white"):
    """Canted bay: three glazed faces (front and two angled sides) from z0 to z1, lead roof on top."""
    hw, fw = w / 2, w / 2 - depth * 0.8
    p = [mid - t * hw, mid - t * fw + out * depth, mid + t * fw + out * depth, mid + t * hw]
    hd = math.atan2(t[1], t[0])
    for k in range(3):
        a, b = p[k], p[k + 1]
        ln = float(np.linalg.norm(b - a))
        tt = (b - a) / ln
        oo = np.array([tt[1], -tt[0]])
        rect(lay, wall, c, a, b, z0 - 0.2, z1, oo, P, 0.0, kind)                        # body
        window(lay, c, (a + b) / 2, tt, oo, z0 + 0.6, max(ln - 0.35, 0.4), z1 - z0 - 1.0, P, frame, sill=False, kind=kind,
               style=style)
    zt = z1
    lay.look("Roofs", roof, c[0], c[1], [P(*p[0], zt + 0.35), P(*p[1], zt), P(*p[2], zt), P(*p[3], zt + 0.35)],
             np.array([*out, 1.0]), corners=False)
    _ = hd


def canted_tower(lay, c, mid, t, out, zb, zg, ztop, P, w=3.4, depth=1.1, storeys=2, sh=2.9, wall="render_white", frame="frame_white",
                 style="sash_white", sill_m=0.85, win_h=1.35, top="gable", roof="slate_grey", bands=None, trim="trim_black",
                 plinth=None, pitch_deg=45.0):
    """A canted bay rising the full height of a front: three faces (the front one and two splayed at about 45
    degrees), a sash on every face at every floor, and on top either a gable standing over the front face with a
    small roof running back to the main roof, or a three-sided hipped cap. Shape SEEN (photographs named in the
    landmark's notes); width, depth and pitch ESTIMATED."""
    hw = w / 2
    fw = max(hw - depth, 0.5)                                       # half the front face: the sides splay at 45 degrees
    p = [mid - t * hw, mid - t * fw + out * depth, mid + t * fw + out * depth, mid + t * hw]
    for k in range(3):
        a, b = p[k], p[k + 1]
        ln = float(np.linalg.norm(b - a))
        tt = (b - a) / ln
        oo = np.array([tt[1], -tt[0]])
        rect(lay, wall, c, a, b, zb, ztop, oo, P, 0.0)
        if plinth:
            rect(lay, plinth, c, a, b, zb, zg + 0.45, oo, P, 0.02)
        for bd in bands or []:
            if not bd.get("out_m"):
                z0 = zg + float(bd["z"])
                rect(lay, bd.get("look", trim), c, a, b, z0, z0 + float(bd.get("h", 0.25)), oo, P, 0.04)
        for s_ in range(storeys):
            z0 = zg + sill_m + s_ * sh
            if z0 + win_h + 0.25 < ztop:
                window(lay, c, (a + b) / 2, tt, oo, z0, min(max(ln - 0.5, 0.45), 1.15), win_h if s_ == 0 else win_h * 0.9, P, frame,
                       style=style, sill=k == 1)
    f0, f1 = p[1], p[2]
    if top == "gable":
        # the gable oversails the splays: its front spans the bay's full width at the front face
        g0, g1 = mid - t * (hw + 0.15) + out * (depth + 0.1), mid + t * (hw + 0.15) + out * (depth + 0.1)
        rise = (hw + 0.15) * math.tan(math.radians(pitch_deg))
        apex = (g0 + g1) / 2
        lay.textured(KIND, wall, c[0], c[1], [P(*g0, ztop), P(*g1, ztop), P(*apex, ztop + rise)], np.array([*out, 0.0]), corners=False)
        lay.textured(KIND, wall, c[0], c[1], [P(*g0, ztop), P(*g1, ztop), P(*(mid + t * hw), ztop), P(*(mid - t * hw), ztop)],
                     np.array([0, 0, -1.0]), corners=False)                                    # soffit over the splays
        gable_roof(lay, roof, c, apex + out * 0.25, mid - out * 3.0, hw + 0.35, ztop - 0.12, rise * (hw + 0.35) / (hw + 0.15), P)
        rect(lay, frame, c, mid - t * 0.3, mid + t * 0.3, ztop + rise * 0.25, ztop + rise * 0.25 + 0.55, out, P, depth + 0.13)   # attic light
    else:
        zc = ztop + 0.9
        r0, r1 = mid - t * (hw - 0.3), mid + t * (hw - 0.3)
        lay.look("Roofs", roof, c[0], c[1], [P(*p[0], ztop), P(*f0, ztop), P(*r0, zc)], np.array([*(-t + out), 1.0]), corners=False)
        lay.look("Roofs", roof, c[0], c[1], [P(*f0, ztop), P(*f1, ztop), P(*r1, zc), P(*r0, zc)], np.array([*out, 1.0]), corners=False)
        lay.look("Roofs", roof, c[0], c[1], [P(*f1, ztop), P(*p[3], ztop), P(*r1, zc)], np.array([*(t + out), 1.0]), corners=False)


def veranda(lay, c, p0, p1, t, out, zg, P, depth=2.2, h=2.7, look="timber_dark", roof="slate_grey", rail=True, every=2.6, surface=None):
    """Open timber veranda against a front wall from p0 to p1: square posts, a head beam, a lean-to roof from the wall
    down to the beam, a handrail between the posts (not across the middle bay, where the door is)."""
    ln = float(np.linalg.norm(p1 - p0))
    if ln < 2.0:
        return
    hd = math.atan2(t[1], t[0])
    n = max(2, int(round(ln / every)))
    e0, e1 = p0 + out * depth, p1 + out * depth
    for k in range(n + 1):
        q = e0 + t * (ln * k / n)
        zq = float(surface(q[0], q[1])[0]) if surface is not None else zg
        _abox(lay, KIND, look, q[0], q[1], min(zq, zg) - 0.2, P, 0.14, 0.14, zg + h - min(zq, zg) + 0.2, hd, top=False)
    m = (e0 + e1) / 2
    _abox(lay, KIND, look, m[0], m[1], zg + h, P, ln + 0.2, 0.16, 0.18, hd)
    zw = zg + h + 0.18 + depth * 0.32
    lay.look("Roofs", roof, c[0], c[1], [P(*(e0 + out * 0.25 - t * 0.2), zg + h + 0.1), P(*(e1 + out * 0.25 + t * 0.2), zg + h + 0.1),
                                         P(*(p1 + t * 0.2), zw), P(*(p0 - t * 0.2), zw)], np.array([*out, 2.0]), corners=True)
    lay.look(KIND, look, c[0], c[1], [P(*(e0 - t * 0.2), zg + h + 0.08), P(*(p0 - t * 0.2), zw - 0.03), P(*(p1 + t * 0.2), zw - 0.03),
                                      P(*(e1 + t * 0.2), zg + h + 0.08)], np.array([0, 0, -1.0]), corners=False)       # the underside
    if rail:
        for k in range(n):
            if n >= 3 and k == n // 2:
                continue
            a, b = e0 + t * (ln * k / n), e0 + t * (ln * (k + 1) / n)
            for zz in (zg + 0.95, zg + 0.45):
                rect(lay, look, c, a, b, zz, zz + 0.07, out, P, 0.0)
                rect(lay, look, c, b, a, zz, zz + 0.07, -out, P, 0.0)


def _bearing_hit(out, bearings, tol=40.0):
    """True when the outward normal `out` (east, north) points within tol degrees of one of the compass bearings."""
    if bearings is None:
        return False
    b = math.degrees(math.atan2(out[0], out[1])) % 360.0
    return any(abs((b - float(q) + 180.0) % 360.0 - 180.0) <= tol for q in (bearings if isinstance(bearings, list) else [bearings]))


def bar_front(lay, c, a, t, ln, out, zg, P, spec, wall):
    """Single-storey flat-roofed bar or shop projection on a front wall (Quarterbridge, photographs 2018-2020): a
    rendered box with one wide glazed band, a dark canopy fascia and a flat roof.
    spec: {along: [f0, f1], depth, h, look, fascia, window: style, sill_m}."""
    f0, f1 = spec.get("along", [0.2, 0.7])
    p0, p1 = a + t * ln * float(f0), a + t * ln * float(f1)
    w = float(np.linalg.norm(p1 - p0))
    dep, h = float(spec.get("depth", 2.0)), float(spec.get("h", 3.0))
    look = spec.get("look", wall)
    m = (p0 + p1) / 2 + out * dep / 2
    hd = math.atan2(t[1], t[0])
    _abox(lay, KIND, look, m[0], m[1], zg - 0.3, P, w, dep, h + 0.3, hd, top=False)
    q0, q1 = p0 + out * dep, p1 + out * dep
    lay.look("Roofs", spec.get("roof", "flat_grey"), c[0], c[1], [P(*p0, zg + h), P(*q0, zg + h), P(*q1, zg + h), P(*p1, zg + h)],
             _up(), corners=False)
    sill = float(spec.get("sill_m", 0.9))
    n = max(1, int(round((w - 1.0) / 1.6)))
    for k in range(n):                                              # one wide band of lights
        x0, x1 = q0 + t * (0.5 + (w - 1.0) * k / n), q0 + t * (0.5 + (w - 1.0) * (k + 1) / n)
        rect(lay, "win:" + spec.get("window", "casement_white"), c, x0, x1, zg + sill, zg + h - 0.75, out, P, 0.03)
    fz = float(spec.get("fascia_h", 0.55))
    fm = (q0 + q1) / 2 + out * 0.15
    _abox(lay, KIND, spec.get("fascia", "trim_black"), fm[0], fm[1], zg + h - fz, P, w + 0.3, 0.3 + 2 * 0.15, fz, hd)
    if spec.get("plinth"):
        rect(lay, spec["plinth"], c, q0, q1, zg - 0.3, zg + 0.45, out, P, 0.03)


# ---------------------------------------------------------------------- building models
def inn(lm, it, poly, st, lay, surface, P):
    """Manx inn, hotel or cottage on its measured footprint: framed sash windows on every wall a driver
    sees, a door with surround (and porch), plinth and eaves bands, dormers on the front slope, chimney
    stacks with pots, picnic benches out front."""
    g = st.get("_geom")
    if not g:
        return 0
    from landmark_pubs import switched          # lazy: landmark_pubs imports this module
    o = switched(lm.sc, it.get("model_opts") or {})
    c = (g["cx"], g["cy"])
    frame_look = o.get("frame", "frame_white")
    trim = o.get("trim", "trim_black")
    edges = facade_edges(g)
    if not edges:
        return 0
    front = max(edges, key=lambda e: e[4] * min(e[2], 10.0))
    if o.get("front") in ("approach", "departure"):
        # the front faces up or down the road, not across it (Ballacraine: the three-bay front faces the riders
        # coming from Douglas; the wall along the road is a plain gable)
        want = -g["road_dir"] if o["front"] == "approach" else g["road_dir"]
        front = max(edges, key=lambda e: float(np.dot(e[3], want)) * min(e[2], 10.0))
    if o.get("front_bearing_deg") is not None:
        # the front faces a compass bearing read off the map and photographs (Quarterbridge: the bar front faces
        # north-north-west across the junction, while the longest road-facing wall is the blank east end)
        fb = math.radians(float(o["front_bearing_deg"]))
        want = np.array([math.sin(fb), math.cos(fb)])
        front = max(edges, key=lambda e: float(np.dot(e[3], want)) * min(e[2], 10.0))
    storeys = max(1, int(o.get("storeys", st.get("storeys", 2))))
    sh = float(o.get("storey_h", st.get("storey_h", 2.9)))
    zg = g["top_ground"]
    win_w, win_h = float(o.get("window_w", 1.0)), float(o.get("window_h", 1.35))
    n = 0
    for a, b, ln, out, facing, t in edges:
        if facing < -0.3:
            continue
        is_front = a is front[0]
        rect(lay, o.get("plinth", trim), c, a, b, g["base"], zg + 0.45, out, P, 0.02)       # painted plinth
        gable = abs(float(np.dot(t, g["frame"].u))) < 0.5 and g["shape"] == "gabled"
        if not gable:                                                                       # eaves band
            # blank_trim: the eaves band on a blank wall (Quarterbridge's east end: a thin dark gutter line in the 2023
            # onboard 55.8 s, not the front's navy band)
            blank_ = _bearing_hit(out, o.get("blank_bearing_deg"))
            rect(lay, o.get("blank_trim", trim) if blank_ else trim, c, a, b,
                 g["eave"] - (float(o.get("blank_trim_h", 0.28)) if blank_ else 0.28), g["eave"], out, P, 0.05)
        count = int(min((ln - 0.8) // float(o.get("window_pitch_m", 2.4)), 9))
        if _bearing_hit(out, o.get("blank_bearing_deg")):           # a wall photographs or films show without windows
            continue
        if is_front and o.get("bays"):
            count = int(o["bays"])                                  # window columns counted on a film frame
        elif not is_front and o.get("side_bays") is not None:
            count = min(count, int(o["side_bays"]))
        if count < 1 and o.get("canted_corner") and 1.6 <= ln <= 4.0 and not is_front:
            count = 1                                                # the bay on the canted corner (Ballacraine)
        if count < 1:
            continue
        ts = (np.arange(count) + 0.5) / count * ln
        if not is_front and o.get("side_bays_at") is not None and ln > 4.0:      # e.g. 0.2: the column(s) near one corner
            ts = np.array([ln * float(o["side_bays_at"]) + k_ * 2.4 for k_ in range(count)])
        for s_ in range(storeys):
            z0 = zg + float(o.get("sill_m", 0.85)) + s_ * sh
            for tt in ts:
                if is_front and s_ == 0 and abs(tt - ln * float(o.get("door_at", 0.5))) < 1.4 and o.get("door", True):
                    continue
                if is_front and s_ == 0 and any(abs(tt - ln * float(p_.get("at", 0.5))) < float(p_.get("w", 2.2)) / 2 + 0.6
                                                for p_ in o.get("porches") or []):
                    continue                                    # a flat-roofed porch stands there (The Mitre)
                q = a + t * tt
                if z0 + win_h + 0.3 > wall_top(g, q - out * 0.1):
                    continue
                ww_ = float(o.get("ground_window_w", win_w)) if s_ == 0 else win_w     # Glen Helen: wide ground-floor windows
                window(lay, c, q, t, out, z0, ww_, win_h if s_ == 0 else win_h * float(o.get("upper_h_share", 0.9)), P, frame_look,
                       style=o.get("window_style", "sash_white"), sill_look=o.get("sill_look", "sill_stone"))
                n += 1
                ar = o.get("arched")
                if ar and s_ in (ar["floor"] if isinstance(ar.get("floor"), list) else [int(ar.get("floor", 0))]):
                    # round-headed window under a hood mould (Ginger Hall, 2023 onboard 657.2 s: black arched hoods)
                    arch_head(lay, c, q, t, out, z0 + (win_h if s_ == 0 else win_h * float(o.get("upper_h_share", 0.9))), ww_, P, frame_look, ar.get("hood", "trim_black"),
                              float(ar.get("hood_w", 0.13)), int(ar.get("segments", 7)))
                if s_ == 0 and is_front and o.get("window_guards"):
                    # low iron railings standing in front of the ground-floor windows (Ballacraine: photographs 2019, 2023)
                    gl, gh, go = o["window_guards"] if isinstance(o["window_guards"], str) else "trim_black", 1.0, 0.45
                    g0, g1 = q - t * (win_w / 2 + 0.25) + out * go, q + t * (win_w / 2 + 0.25) + out * go
                    for zz in (zg + gh - 0.05, zg + 0.12):
                        for sd in (1, -1):
                            rect(lay, gl, c, *((g0, g1) if sd > 0 else (g1, g0)), zz, zz + 0.05, out * sd, P, 0.0)
                    for kk in range(int((win_w + 0.5) // 0.14) + 1):
                        gq = g0 + t * min(kk * 0.14, win_w + 0.5)
                        rect(lay, gl, c, gq - t * 0.012, gq + t * 0.012, zg, zg + gh + 0.08, out, P, 0.0)
                        rect(lay, gl, c, gq + t * 0.012, gq - t * 0.012, zg, zg + gh + 0.08, -out, P, 0.0)
                    for ge in (g0, g1):                              # returns to the wall
                        rect(lay, gl, c, ge - out * go, ge, zg + gh - 0.05, zg + gh, t, P, 0.0)
                        rect(lay, gl, c, ge, ge - out * go, zg + gh - 0.05, zg + gh, -t, P, 0.0)
        pq = o.get("plaque")
        if pq and not is_front and facing > 0.2:                     # a small dark plaque between the floors (Ballacraine)
            q = a + t * float(ts[0]) if len(ts) else (a + b) / 2
            zp = zg + float(pq.get("z", sh + 0.2))
            rect(lay, pq.get("look", "plaque_bronze"), c, q - t * float(pq.get("w", 0.7)) / 2, q + t * float(pq.get("w", 0.7)) / 2,
                 zp, zp + float(pq.get("h", 0.45)), out, P, 0.04)
    # cornice and parapet (Ballacraine, Georgian town houses): a moulded band standing proud at the eaves and a
    # low parapet above it that hides a shallow roof
    cor = o.get("cornice")
    if cor:
        ch, cp_, par = float(cor.get("h", 0.45)), float(cor.get("proj", 0.18)), float(cor.get("parapet", 0.0))
        look_ = cor.get("look", st.get("wall", "render_white"))
        for a_, b_, ln_, out_, facing_, t_ in facade_edges(g, 0.5):     # every wall: the parapet is seen from all round
            m_ = (a_ + b_) / 2 + out_ * cp_ / 2
            _abox(lay, KIND, look_, m_[0], m_[1], g["eave"] - ch, P, ln_ + 2 * cp_, cp_, ch, math.atan2(t_[1], t_[0]))
            if par > 0:
                pl_ = cor.get("parapet_look", look_)                # Ballacraine: a dark grey fascia band above the cornice
                rect(lay, pl_, c, a_, b_, g["eave"], g["eave"] + par, out_, P, 0.0)
                rect(lay, pl_, c, b_, a_, g["eave"], g["eave"] + par, -out_, P, 0.0)
    # string courses / painted bands (Ginger Hall's black bands, Quarterbridge's blue and red)
    for bd in o.get("bands", []) or []:
        for a_, b_, ln_, out_, facing_, t_ in edges:
            if facing_ < -0.3 or (bd.get("front_only") and a_ is not front[0]):
                continue
            z0 = zg + float(bd["z"])
            # out_m: 0.04 stands proud of the windows (a string course); 0.015 lies behind them, so a band a storey
            # high repaints that storey (Ramsey Town Hall: buff ground floor, cream first floor)
            rect(lay, bd.get("look", trim), c, a_, b_, z0, min(z0 + float(bd.get("h", 0.25)), wall_top(g, (a_ + b_) / 2 - out_ * 0.1)),
                 out_, P, float(bd.get("out_m", 0.04)))
    # quoins: painted corner strips (Halfway House cream quoins)
    if o.get("quoins"):
        for a_, b_, ln_, out_, facing_, t_ in edges:
            if facing_ < -0.3:
                continue
            for p_, s_ in ((a_, 1), (b_, -1)):
                top_ = min(wall_top(g, p_ + t_ * s_ * 0.2 - out_ * 0.1), g["eave"])
                rect(lay, o["quoins"], c, p_, p_ + t_ * s_ * 0.4, zg, top_, out_, P, 0.035)
    # names painted on the walls a driver sees (e.g. GINGER HALL HOTEL above the ground-floor windows)
    for wt in ([o["wall_text"]] if o.get("wall_text") else []) + list(o.get("wall_texts") or []):
        rows = wt["rows"] if isinstance(wt.get("rows"), list) else [wt.get("text", "")]
        faces = [e for e in edges if e[4] > float(wt.get("min_facing", 0.3))]
        if wt.get("at") == "front":
            faces = [front]
        if wt.get("bearing_deg") is not None:                       # the wall facing a compass bearing (longest such)
            faces = sorted([e for e in facade_edges(g) if _bearing_hit(e[3], wt["bearing_deg"], 30.0)
                            and (not wt.get("len_m") or wt["len_m"][0] <= e[2] <= wt["len_m"][1])], key=lambda e: -e[2])[:1]
        for a_, b_, ln_, out_, facing_, t_ in faces:
            mid_ = a_ + t_ * ln_ * float(wt.get("along", 0.5))
            if brand_image(wt.get("image")):                         # the lettering as an image (config/branding.yaml)
                # w_share: the panel's width as a share of the wall (as read off a film frame), its height from its shape
                h_ = ln_ * float(wt["w_share"]) / _brand_aspect(wt["image"]) if wt.get("w_share") else float(wt.get("h", 0.55))
                w_ = min(h_ * _brand_aspect(wt["image"]), ln_ * 0.9)
                # kept on its own wall: a panel that would run past the edge's end slides back along it (The
                # Quarterbridge's front steps forward east of the name; v16 lost THE behind that step)
                f_ = min(max(float(wt.get("along", 0.5)) * ln_, w_ / 2 + 0.3), ln_ - w_ / 2 - 0.3)
                brand_at(lay, c, a_ + t_ * f_, t_, out_, zg + float(wt.get("z", 2.45)), h_, wt["image"], P, max_w=ln_ * 0.9, off=0.07)
                continue
            for i_, r_ in enumerate(rows):
                hh = min(float(wt.get("h", 0.55)), ln_ * 0.85 / max(len(r_) * 0.8, 1))
                z0 = zg + float(wt.get("z", 2.45)) - i_ * (hh * 1.35)
                if wt.get("panel"):
                    w_ = hh * 0.8 * len(r_) + 0.4
                    rect(lay, wt["panel"], c, mid_ - t_ * w_ / 2, mid_ + t_ * w_ / 2, z0 - 0.15, z0 + hh + 0.15, out_, P, 0.05)
                letters(lay, c, mid_, t_, out_, z0, hh, r_, wt.get("ink", "trim_black"), P, off=0.07)
    # first-floor balcony across the front (Creg-ny-Baa): deck on posts with white railings
    bal = o.get("balcony")
    if bal and front[4] > 0:
        a_, b_, ln_, out_, facing_, t_ = front
        f0, f1 = bal.get("along", [0.05, 0.95])
        p0, p1 = a_ + t_ * ln_ * f0, a_ + t_ * ln_ * f1
        dep = float(bal.get("depth", 2.0))
        zb = zg + float(bal.get("z", 3.0))
        hd = math.atan2(t_[1], t_[0])
        m_ = (p0 + p1) / 2 + out_ * dep / 2
        _abox(lay, KIND, bal.get("deck", "concrete"), m_[0], m_[1], zb - 0.25, P, float(np.linalg.norm(p1 - p0)), dep, 0.25, hd)
        rail = bal.get("rail", "frame_white")
        for k in range(int(np.linalg.norm(p1 - p0) // 3.0) + 1):
            q = p0 + t_ * min(k * 3.0, float(np.linalg.norm(p1 - p0))) + out_ * (dep - 0.15)
            _abox(lay, KIND, rail, q[0], q[1], zg - 0.2, P, 0.18, 0.18, zb - zg + 0.2, hd)
        e0, e1 = p0 + out_ * dep, p1 + out_ * dep
        for zz in (zb + 0.95, zb + 0.5):
            rect(lay, rail, c, e0, e1, zz, zz + 0.07, out_, P, 0.0)
            rect(lay, rail, c, e1, e0, zz, zz + 0.07, -out_, P, 0.0)
        for k in range(int(np.linalg.norm(e1 - e0) // 0.6) + 1):
            q = e0 + t_ * min(k * 0.6, float(np.linalg.norm(e1 - e0)))
            rect(lay, rail, c, q - t_ * 0.03, q + t_ * 0.03, zb, zb + 1.0, out_, P, 0.0)
    # corner turret (Quarterbridge): octagonal tower with arched windows and a pyramid roof
    tur = o.get("turret")
    if tur:
        a_, b_, ln_, out_, facing_, t_ = front
        cen = a_ + t_ * ln_ * float(tur.get("at", 1.0)) + out_ * float(tur.get("out", 0.4))
        r_ = float(tur.get("r", 2.3))
        h_ = float(tur.get("h", g["eave"] - zg + 0.6))
        look_ = tur.get("look", st.get("wall", "render_cream"))
        ang = np.linspace(0, 2 * np.pi, 9)[:-1] + np.pi / 8
        pts = [cen + r_ * np.array([math.cos(q_), math.sin(q_)]) for q_ in ang]
        for k in range(8):
            p_, q_ = pts[k], pts[(k + 1) % 8]
            nn = (p_ + q_) / 2 - cen
            nn = nn / np.linalg.norm(nn)
            rect(lay, look_, c, p_, q_, g["base"], zg + h_, nn, P, 0.0)
            if float(np.dot(nn, g["to_road"])) > -0.4:
                tt_ = (q_ - p_) / np.linalg.norm(q_ - p_)
                mq = (p_ + q_) / 2
                for s_ in range(storeys):
                    z0 = zg + 0.85 + s_ * sh
                    window(lay, c, mq, tt_, nn, z0, min(0.9, np.linalg.norm(q_ - p_) * 0.55), win_h, P, frame_look,
                           style=o.get("window_style", "sash_white"))
                for bd in o.get("bands", []) or []:
                    rect(lay, bd.get("look", trim), c, p_, q_, zg + float(bd["z"]), zg + float(bd["z"]) + float(bd.get("h", 0.25)), nn, P, 0.04)
        ap = P(*cen, zg + h_ + float(tur.get("roof_h", 3.0)))
        for k in range(8):
            p_, q_ = pts[k] * 1.0 + (pts[k] - cen) * 0.08, pts[(k + 1) % 8] + (pts[(k + 1) % 8] - cen) * 0.08
            nn = (p_ + q_) / 2 - cen
            lay.look("Roofs", tur.get("roof", st.get("roof", "slate_grey")), c[0], c[1], [P(*p_, zg + h_), P(*q_, zg + h_), ap],
                     np.array([*nn, 1.0]), corners=False)
    # gabled bays on the front (The Crosby: two black-and-white timbered gables to the road; photographs 2020-2023)
    fg = o.get("front_gables")
    if fg:
        a_, b_, ln_, out_, facing_, t_ = front
        wg, dep = float(fg.get("w", 5.0)), float(fg.get("depth", 1.0))
        look_, glook = fg.get("look", st.get("wall", "render_white")), fg.get("gable_look", st.get("wall", "render_white"))
        rise_ = wg / 2 * math.tan(math.radians(float(fg.get("pitch_deg", 45.0))))
        hd_ = math.atan2(t_[1], t_[0])
        ze = g["eave"]
        for f_ in fg.get("at", [0.25, 0.75]):
            m_ = a_ + t_ * ln_ * float(f_)
            q_ = m_ + out_ * dep / 2
            _abox(lay, KIND, look_, q_[0], q_[1], g["base"], P, wg, dep, ze - g["base"], hd_, top=False)
            gable_roof(lay, st["roof"], c, m_ + out_ * (dep + 0.25), m_ - out_ * float(fg.get("back_m", 4.0)), wg / 2 + 0.25, ze - 0.1,
                       rise_ * (wg / 2 + 0.25) / (wg / 2), P)
            f0, f1 = m_ - t_ * wg / 2 + out_ * (dep + 0.01), m_ + t_ * wg / 2 + out_ * (dep + 0.01)
            lay.look(KIND, glook, c[0], c[1], [P(*f0, ze), P(*f1, ze), P(*((f0 + f1) / 2), ze + rise_)], np.array([*out_, 0.0]), corners=False)
            for s_ in range(storeys):
                window(lay, c, m_ + out_ * dep, t_, out_, zg + float(o.get("sill_m", 0.85)) + s_ * sh, min(wg * 0.45, 2.2), win_h, P, frame_look,
                       style=o.get("window_style", "sash_white"), sill_look=o.get("sill_look", "sill_stone"))
    # canted bay towers the full height of the front, each under its own gable or hipped cap (Sulby Glen Hotel:
    # two on the east block, photographs 2016-2026; Ginger Hall and the Swan have one)
    cb = o.get("canted_bays")
    if cb:
        a_, b_, ln_, out_, facing_, t_ = front
        for f_ in cb.get("at", [0.5]):
            canted_tower(lay, c, a_ + t_ * ln_ * float(f_), t_, out_, g["base"], zg, g["eave"] + float(cb.get("above_eave_m", 0.0)), P,
                         w=float(cb.get("w", 3.4)), depth=float(cb.get("depth", 1.1)), storeys=int(cb.get("storeys", storeys)), sh=sh,
                         wall=cb.get("look", st.get("wall", "render_white")), frame=frame_look, style=o.get("window_style", "sash_white"),
                         sill_m=float(o.get("sill_m", 0.85)), win_h=win_h, top=cb.get("top", "gable"), roof=st["roof"],
                         bands=o.get("bands"), trim=trim, plinth=o.get("plinth", trim), pitch_deg=float(cb.get("pitch_deg", 45.0)))
    # an open timber veranda along part of the front: posts, a rail and a lean-to roof (Sulby Glen Hotel)
    ver = o.get("veranda")
    if ver:
        a_, b_, ln_, out_, facing_, t_ = front
        f0, f1 = ver.get("along", [0.05, 0.6])
        veranda(lay, c, a_ + t_ * ln_ * float(f0), a_ + t_ * ln_ * float(f1), t_, out_, zg, P, depth=float(ver.get("depth", 2.2)),
                h=float(ver.get("h", 2.7)), look=ver.get("look", "timber_dark"), roof=ver.get("roof", st["roof"]),
                rail=ver.get("rail", True), every=float(ver.get("posts_m", 2.6)), surface=surface)
    # flat-roofed rendered porches on the front, each with its door (The Mitre: two, photographs 2020 and Okell's 2026)
    a_, b_, ln_, out_, facing_, t_ = front
    hd_ = math.atan2(t_[1], t_[0])
    for pc in o.get("porches") or []:
        pw, pd, ph = float(pc.get("w", 2.2)), float(pc.get("d", 1.3)), float(pc.get("h", 2.8))
        m_ = a_ + t_ * ln_ * float(pc.get("at", 0.5))
        q_ = m_ + out_ * pd / 2
        _abox(lay, KIND, pc.get("look", st.get("wall", "render_white")), q_[0], q_[1], g["base"], P, pw, pd, zg + ph - g["base"], hd_)
        q_ = m_ + out_ * (pd / 2 + 0.06)
        _abox(lay, KIND, pc.get("roof", "lead_grey"), q_[0], q_[1], zg + ph, P, pw + 0.24, pd + 0.24, 0.16, hd_)   # the flat roof's slab
        door(lay, c, m_ + out_ * pd, t_, out_, zg, P, pc.get("door_look", o.get("door_look", "door")), frame_look,
             w=float(pc.get("door_w", 1.0)), h=float(pc.get("door_h", 2.1)), fanlight=bool(pc.get("fanlight", False)))
    # wall lamps under the eaves over the front windows (The Mitre: black lanterns on short arms, Okell's 2026 photograph)
    wl = o.get("wall_lamps")
    if wl:
        nl = int(wl.get("n", 3))
        for k in range(nl):
            q_ = a_ + t_ * ln_ * (k + 0.5) / nl + out_ * 0.12
            zl = g["eave"] - float(wl.get("below_eave_m", 0.45))
            _abox(lay, KIND, wl.get("look", "trim_black"), q_[0], q_[1], zl, P, 0.06, 0.3, 0.06, hd_)            # the arm
            q2 = a_ + t_ * ln_ * (k + 0.5) / nl + out_ * 0.3
            _abox(lay, KIND, wl.get("look", "trim_black"), q2[0], q2[1], zl - 0.28, P, 0.2, 0.2, 0.3, hd_)     # the lantern
    # small boxes on the front wall (15 Dec, landmark pass E; Ballacraine: a lantern by the hotel door, the climbing
    # plant over the cottage door, 2023 onboard 249-250 s): at = share along the front, z = bottom above the ground,
    # w x h on the wall, d out from it. Each may carry its own switch (landmark_pubs.switched).
    for fb_ in o.get("front_boxes") or []:
        w_, h_, d_ = float(fb_.get("w", 0.3)), float(fb_.get("h", 0.4)), float(fb_.get("d", 0.2))
        q_ = a_ + t_ * ln_ * float(fb_.get("at", 0.5)) + out_ * (float(fb_.get("out", 0.0)) + d_ / 2)
        _abox(lay, KIND, fb_.get("look", "trim_black"), q_[0], q_[1], zg + float(fb_.get("z", 2.2)), P, w_, d_, h_, hd_)
    # a low dark timber fence along the front's foot (Glen Helen: 2023 onboard 326.9 s, boards between the wall and the kerb)
    ff = o.get("front_fence")
    if ff:
        oo = float(ff.get("out_m", 0.6))
        f0, f1 = (ff.get("along") or [0.0, 1.0])
        p0, p1 = a_ + t_ * ln_ * float(f0) + out_ * oo, a_ + t_ * ln_ * float(f1) + out_ * oo
        z0f = float(surface(np.array([(p0[0] + p1[0]) / 2]), np.array([(p0[1] + p1[1]) / 2]))[0])
        h_ = float(ff.get("h", 1.0))
        rect(lay, ff.get("look", "timber_dark"), c, p0, p1, z0f - 0.2, z0f + h_, out_, P, 0.0)
        rect(lay, ff.get("look", "timber_dark"), c, p1, p0, z0f - 0.2, z0f + h_, -out_, P, 0.0)
        for e_ in (p0, p1):
            rect(lay, ff.get("look", "timber_dark"), c, e_ - out_ * 0.04, e_ + out_ * 0.04, z0f - 0.2, z0f + h_, t_, P, 0.0)
    a, b, ln, out, facing, t = front
    if o.get("bar_front"):
        bar_front(lay, c, a, t, ln, out, zg, P, o["bar_front"], st.get("wall", "render_cream"))
    if o.get("gable_sign"):
        gable_sign(lay, c, g, edges, o["gable_sign"], P)
    if facing > 0 or o.get("front"):
        mid = a + t * ln * float(o.get("door_at", 0.5))
        if o.get("door", True):
            door(lay, c, mid, t, out, zg, P, o.get("door_look", st.get("door_look", "door")), frame_look,
                 h=float(o.get("door_h", 2.1)))
        if o.get("portico"):                                                                  # Georgian portico
            hd = math.atan2(t[1], t[0])
            for s in (-1, 1):
                q = mid + t * s * 0.85 + out * 1.1
                _abox(lay, KIND, frame_look, q[0], q[1], zg - 0.2, P, 0.25, 0.25, 2.95, hd)
            q = mid + out * 0.65
            _abox(lay, KIND, frame_look, q[0], q[1], zg + 2.75, P, 2.2, 1.3, 0.3, hd)
            gable_roof(lay, "lead_grey", c, mid + out * 1.3, mid + out * 0.02, 1.1, zg + 3.05, 0.45, P, ends_look=frame_look)
        if o.get("porch"):
            q = mid + out * 0.75
            hd = math.atan2(t[1], t[0])
            for s in (-1, 1):                                                                 # porch cheeks
                p2 = q + t * s * 1.05
                _abox(lay, KIND, st["wall"], p2[0], p2[1], zg - 0.2, P, 0.2, 1.5, 2.75, hd)
            gable_roof(lay, st["roof"], c, mid, mid + out * 1.6, 1.3, zg + 2.75, float(o.get("porch_rise", 0.8)), P,
                       ends_look=o.get("porch_look", st["wall"]))
        if o.get("benches", 0):
            nb = int(o["benches"])
            hd = math.atan2(t[1], t[0])
            for k in range(nb):
                tt = ln * (k + 0.5) / nb
                if abs(tt - ln * float(o.get("door_at", 0.5))) < 1.8:
                    continue
                q = a + t * tt + out * float(o.get("bench_out_m", 2.2))
                kk, oo, _ = surface.station_offset(np.array([q[0]]), np.array([q[1]]))
                if abs(float(oo[0])) - lm.sc.half[int(kk[0])] < 1.2:
                    continue
                bench(lay, c, q, hd, float(surface(q[0], q[1])[0]), P)
    # dormers on the front slope
    nd = int(o.get("dormers", 0))
    fr_, frame = g["fr"], g["frame"]
    if nd and g["shape"] in ("gabled", "hipped") and g["rise"] > 1.5:
        span = ln * 0.8
        for k in range(nd):
            q0 = a + t * (ln * 0.1 + span * (k + 0.5) / nd) - out * 0.45
            zr = wall_top(g, q0)
            slope = wall_top(g, q0 - out) - zr
            if slope < 0.25:
                continue
            hgt, wd = 1.55, 1.7
            dep = min(hgt / slope + 0.2, frame.W)
            zt = zr + hgt
            l0, r0 = q0 - t * wd / 2, q0 + t * wd / 2
            l1, r1 = l0 - out * dep, r0 - out * dep
            rect(lay, st["wall"], c, l0, r0, zr - 0.3, zt, out, P, 0.0)
            for p_, q_ in ((l1, l0), (r0, r1)):
                tt = (q_ - p_) / np.linalg.norm(q_ - p_)
                rect(lay, st["wall"], c, p_, q_, zr - 0.3, zt, np.array([tt[1], -tt[0]]), P, 0.0)
            window(lay, c, q0, t, out, zr + 0.25, 0.9, 1.0, P, frame_look, sill=False, style=o.get("window_style", "sash_white"))
            gable_roof(lay, st["roof"], c, q0 + out * 0.15, q0 - out * dep, wd / 2 + 0.15, zt, 0.65, P, ends_look=None)
            lay.look(KIND, st["wall"], c[0], c[1], [P(*(l0 + out * 0.01), zt), P(*(r0 + out * 0.01), zt), P(*(q0 + out * 0.01), zt + 0.65)],
                     np.array([*out, 0.0]), corners=False)
    # tall stacks rising through the parapet at each end wall (Georgian block with a hidden roof: Ballacraine)
    es = o.get("end_stacks")
    if es:
        a_, b_, ln_, out_, facing_, t_ = front
        back = float(es.get("back_m", frame.W if abs(float(np.dot(t_, frame.u))) > 0.5 else frame.L))
        cs = es.get("size", [0.7, 1.7])
        for p_, s_ in ((a_, 1.0), (b_, -1.0)):
            xy = p_ + t_ * s_ * (cs[0] / 2 + float(es.get("inset_m", 0.25))) - out_ * back
            chimney(lay, c, xy, g["eave"] - 0.2, g["eave"] + float(es.get("h", 2.4)), P, math.atan2(t_[1], t_[0]),
                    es.get("look", st.get("wall", "chimney_render")), int(es.get("pots", 4)), size=tuple(cs))
    # chimney stacks with pots at the ridge ends
    if int(o.get("chimneys", 2)) and g["shape"] in ("gabled", "hipped") and g["rise"] > 1.0:
        k_ = max(frame.L - frame.W, 0.0) if g["shape"] == "hipped" else frame.L
        hd = math.atan2(frame.u[1], frame.u[0])
        ends_ = (-1, 1) if int(o.get("chimneys", 2)) >= 2 else (1,)
        if o.get("chimney_ends") in ("first", "last"):            # the stack on the gable the lap reaches first / last
            f_ = _first_end(lm, frame, surface)
            ends_ = (f_,) if o["chimney_ends"] == "first" else (-f_,)
        for s in ends_:
            xy = frame.to_world(np.array([max(k_ - 0.5, 0.0) * s]), np.array([0.0]))[0]
            if not shapely.contains_xy(poly, xy[0], xy[1]):
                continue
            ridge = g["eave"] + g["rise"]
            cs = o.get("chimney_size", [0.75, 0.9])
            chimney(lay, c, xy, ridge - 1.2, ridge + float(o.get("chimney_h", 1.1)), P, hd,
                    o.get("chimney_look", st.get("chimney", "chimney_render")), int(o.get("pots", 2)), size=tuple(cs))
    return n


def _glazing_bars(lay, c, mid, t, out, z0, w, h, P, b, kind, head_h):
    """Glazing bars on a lancet's glass (see lancet): flat strips 0.01 m proud of the glass, one face each."""
    look, bw = b.get("look", "frame_white"), float(b.get("w", 0.05))
    m_ = mid + out * 0.06
    nrm = np.array([*out, 0.0])

    def strip(a0, z0_, a1, z1_):                       # a bar from (along a0, height z0_) to (a1, z1_)
        d = np.array([a1 - a0, z1_ - z0_])
        d /= max(float(np.linalg.norm(d)), 1e-9)
        e = np.array([-d[1], d[0]]) * bw / 2
        pts = [(a0 - e[0], z0_ - e[1]), (a1 - e[0], z1_ - e[1]), (a1 + e[0], z1_ + e[1]), (a0 + e[0], z0_ + e[1])]
        q = [P(*(m_ + t * a), zz) for a, zz in pts]
        if float(np.cross(np.array([*t, 0.0]), np.array([0.0, 0.0, 1.0])) @ nrm) > 0:
            q = q[::-1]
        lay.look(kind, look, c[0], c[1], q, nrm, corners=False)
    nm, nt = int(b.get("mullions", 0)), int(b.get("transoms", 0))
    for k in range(nm):
        a = -w / 2 + w * (k + 1) / (nm + 1)
        top = z0 + h + (head_h * 0.55 if b.get("y") and abs(a) < 1e-6 else head_h * 0.9 if abs(a) < 1e-6 else 0.0)
        strip(a, z0, a, top)
    for k in range(nt):
        zz = z0 + h * (k + 1) / (nt + 1)
        strip(-w / 2, zz, w / 2, zz)
    if b.get("y"):                                     # the fork in the head (Kirk Michael chapel, 2023 488.7 s)
        zf = z0 + h + head_h * 0.55
        for s in (-1, 1):
            strip(0.0, zf, s * w * 0.32, z0 + h + head_h * 0.92)
        strip(-w / 2, z0 + h, w / 2, z0 + h)          # the springing line
    sp = float(b.get("lattice", 0.0))
    if sp > 0:                                         # diamond leading over the rectangular part (Kerrowmoar, 669.9 s)
        for s in (-1, 1):
            k0 = -int(math.ceil(h / sp)) - 1
            for k in range(k0, int(math.ceil(w / sp)) + 2):
                # the line a = -w/2 + k*sp + s*(z - z0) (45 degrees), clipped to the glass rectangle
                pts = []
                for zz in (z0, z0 + h):
                    pts.append((-w / 2 + k * sp + s * (zz - z0), zz))
                (a0, za), (a1, zb) = pts
                lo, hi = 0.0, 1.0
                for a_e, sgn in ((-w / 2, 1), (w / 2, -1)):
                    da = a1 - a0
                    if abs(da) < 1e-9:
                        continue
                    f = (a_e - a0) / da
                    if sgn * da > 0:
                        lo = max(lo, f)
                    else:
                        hi = min(hi, f)
                if hi - lo < 0.05:
                    continue
                strip(a0 + (a1 - a0) * lo, za + (zb - za) * lo, a0 + (a1 - a0) * hi, za + (zb - za) * hi)


def lancet(lay, c, mid, t, out, z0, w, h, P, surround="sill_stone", kind=KIND, glass="window", head=0.9, round_head=False,
           bars=None):
    """Pointed church window: dark glass in a stone surround with a pointed head (head = its height / width; about
    0.5 reads as a round head). round_head: a true semicircular head of 8 segments instead (Kirk Michael chapel).
    bars: glazing bars over the glass, a dict of look, mullions (vertical bars), transoms (horizontal), y (a Y fork of
    the centre mullion in the head), lattice (diamond leading: diagonal bars this far apart, metres) and w (bar width)."""
    rect(lay, surround, c, mid - t * (w / 2 + 0.12), mid + t * (w / 2 + 0.12), z0 - 0.12, z0 + h, out, P, 0.03, kind)
    rect(lay, glass, c, mid - t * w / 2, mid + t * w / 2, z0, z0 + h, out, P, 0.05, kind)
    if bars:
        _glazing_bars(lay, c, mid, t, out, z0, w, h, P, bars, kind, (w / 2) if round_head else w * head)
    if round_head:
        for look_, r_, o_ in ((surround, w / 2 + 0.12, 0.03), (glass, w / 2, 0.05)):
            m_ = mid + out * o_
            arc = [P(*(m_ + t * r_ * math.cos(math.pi * k / 8)), z0 + h + r_ * math.sin(math.pi * k / 8)) for k in range(9)]
            lay.look(kind, look_, c[0], c[1], [P(*(m_ - t * r_), z0 + h)] + arc[:-1], np.array([*out, 0.0]), corners=False)
        return
    if head <= 0:
        return                                   # square-headed (a sash window: the castellated house at Crosby, 15 Dec)
    a, b = mid - t * (w / 2 + 0.12) + out * 0.03, mid + t * (w / 2 + 0.12) + out * 0.03
    lay.look(kind, surround, c[0], c[1], [P(*a, z0 + h), P(*b, z0 + h), P(*(mid + out * 0.03), z0 + h + w * head + 0.12)],
             np.array([*out, 0.0]), corners=False)
    a, b = mid - t * w / 2 + out * 0.05, mid + t * w / 2 + out * 0.05
    lay.look(kind, glass, c[0], c[1], [P(*a, z0 + h), P(*b, z0 + h), P(*(mid + out * 0.05), z0 + h + w * head)],
             np.array([*out, 0.0]), corners=False)


def _first_end(lm, fr, surface):
    """-1 or +1: the end of the footprint's long axis (fr.u) that the lap reaches first."""
    ka = int(surface.station_offset(np.array([(fr.o - fr.u * fr.L)[0]]), np.array([(fr.o - fr.u * fr.L)[1]]))[0][0])
    kb = int(surface.station_offset(np.array([(fr.o + fr.u * fr.L)[0]]), np.array([(fr.o + fr.u * fr.L)[1]]))[0][0])
    return -1.0 if lm.sc.st[ka] <= lm.sc.st[kb] else 1.0


def chapel(lm, it, poly, st, lay, surface, P):
    """Gabled chapel or village hall on its measured footprint (model_only): a plain rectangular hall under one
    pitched roof with its gable front to a compass bearing (or to the road), stepped round- or pointed-headed windows
    in the gable, windows down the sides, optional door, bargeboards and a lower gabled porch range in front.
    As Ebenezer Methodist and the hall beside it at Kirk Michael (2023 onboard 483.8-484.2 s, photographs 2015-16)."""
    o = it.get("model_opts") or {}
    g = geom_of(lm, poly, surface)
    fr = Frame(poly)
    c = (g["cx"], g["cy"])
    u, v, L, W = fr.u, fr.v, fr.L, fr.W
    if o.get("front_bearing_deg") is not None:
        fb = math.radians(float(o["front_bearing_deg"]))
        want = np.array([math.sin(fb), math.cos(fb)])
    else:
        want = g["to_road"]
    if abs(float(np.dot(v, want))) > abs(float(np.dot(u, want))) and not o.get("keep_axis"):
        u, v, L, W = v, -u, W, L                                    # the gable front is the wall facing `want`
    sf = 1.0 if float(np.dot(u, want)) > 0 else -1.0
    z = g["top_ground"]
    wall, side, roof = o.get("wall", "stone_manx"), o.get("side_wall", o.get("wall", "stone_manx")), o.get("roof", "slate_grey")
    hw = float(o.get("wall_m", 5.0))
    rise = math.tan(math.radians(float(o.get("pitch_deg", 40.0)))) * W
    sur = o.get("surround", "sill_stone")
    head = float(o.get("head", 0.5))

    def pt(a, b):
        return fr.o + u * a + v * b
    # road_openings (keep_axis chapels whose long wall faces the road): the openings of the road-side wall in the
    # order the lap reaches them, "window" or "door", spaced evenly; the far side keeps side_windows. A door has a
    # pointed (or round, by head) head like the windows (Kerrowmoar chapel, 2023 onboard 669.8-670.1 s).
    s_road = 1 if float(np.dot(v, g["to_road"])) > 0 else -1
    ka, kb = (int(surface.station_offset(np.array([q_[0]]), np.array([q_[1]]))[0][0]) for q_ in (pt(-L, 0), pt(L, 0)))
    first = -1.0 if lm.sc.st[ka] <= lm.sc.st[kb] else 1.0           # the end of u the lap reaches first
    sw_ = float(o.get("side_window_w", 0.8))
    rnd = o.get("arch") == "round"                                  # true round heads (Kirk Michael chapel, 2023 488.7 s)
    for s_ in (-1, 1):                                              # side walls and their windows
        n = v * s_
        p0, p1 = (pt(-L, s_ * W), pt(L, s_ * W)) if s_ < 0 else (pt(L, s_ * W), pt(-L, s_ * W))
        rect(lay, side, c, p0, p1, g["base"], z + hw, n, P, 0.0)
        ops = list(o.get("road_openings") or []) if s_ == s_road else []
        ns = len(ops) if ops else int(o.get("side_windows", 3))
        for k in range(ns):
            at = pt(first * (-L + 2 * L * (k + 0.5) / ns), s_ * W)
            if ops and ops[k] == "door":
                lancet(lay, c, at, u, n, z, float(o.get("door_w", 1.1)), float(o.get("door_h", 2.1)), P, sur,
                       glass=o.get("door_look", "door"), head=head, round_head=rnd)
                continue
            lancet(lay, c, at, u, n, z + float(o.get("side_sill_m", 1.6)), sw_,
                   max(hw - float(o.get("side_sill_m", 1.6)) - 1.3, 0.8), P, sur, head=head, round_head=rnd,
                   bars=o.get("bars"))
    for s_ in (-1, 1):                                              # gable walls
        n = u * s_
        lk = wall if s_ == sf else side
        p0, p1 = (pt(s_ * L, W), pt(s_ * L, -W)) if s_ < 0 else (pt(s_ * L, -W), pt(s_ * L, W))
        rect(lay, lk, c, p0, p1, g["base"], z + hw, n, P, 0.0)
        lay.textured(KIND, lk, c[0], c[1], [P(*p0, z + hw), P(*p1, z + hw), P(*pt(s_ * L, 0), z + hw + rise)], np.array([*n, 0.0]),
                     corners=False)
    gable_roof(lay, roof, c, pt(-L - 0.3, 0), pt(L + 0.3, 0), W + 0.3, z + hw - 0.15, rise * (W + 0.3) / W, P)
    # the front: door, stepped windows, flanking lights, bargeboards
    n, tt = u * sf, v * sf
    fm = pt(sf * L, 0)
    zs = z + float(o.get("sill_m", 2.2))
    if o.get("door", False):
        door(lay, c, fm, tt, n, z, P, o.get("door_look", "door"), sur, w=1.5, h=2.3, fanlight=False)
        zs = max(zs, z + 3.2)
    nw = int(o.get("front_windows", 3))
    ww = float(o.get("window_w", 1.0))
    for k in range(nw):
        off = (k - (nw - 1) / 2) * (ww + 0.55)
        tall = hw + rise * 0.45 - (zs - z) - abs(off) * 0.55
        lancet(lay, c, fm + tt * off, tt, n, zs, ww, max(tall, 1.0), P, sur, head=head, bars=o.get("bars"))
    if o.get("flank_windows", False):
        for s_ in (-1, 1):
            lancet(lay, c, fm + tt * s_ * (W - 1.3), tt, n, zs, 0.7, max(hw - (zs - z) - 1.2, 0.8), P, sur, head=head)
    bb = o.get("bargeboards")
    if bb:
        ap = pt(sf * (L + 0.32), 0)
        for s_ in (-1, 1):
            e = pt(sf * (L + 0.32), s_ * (W + 0.3))
            pts = [P(*e, z + hw - 0.15), P(*ap, z + hw - 0.15 + rise * (W + 0.3) / W), P(*ap, z + hw - 0.4 + rise * (W + 0.3) / W), P(*e, z + hw - 0.4)]
            lay.look(KIND, bb, c[0], c[1], pts if s_ * sf > 0 else pts[::-1], np.array([*n, 0.0]), corners=False)
    pr = o.get("porch")
    if pr:                                                          # a lower gabled range across the front
        pw, pd, ph = float(pr.get("w", W * 1.2)), float(pr.get("d", 2.5)), float(pr.get("h", 2.6))
        q = fm + n * pd / 2
        _abox(lay, KIND, pr.get("wall", wall), q[0], q[1], g["base"], P, pd, pw, z + ph - g["base"], math.atan2(n[1], n[0]), top=False)
        gable_roof(lay, pr.get("roof", roof), c, fm + n * (pd + 0.25), fm - n * 0.05, pw / 2 + 0.2, z + ph - 0.1,
                   pw / 2 * math.tan(math.radians(float(pr.get("pitch_deg", 40.0)))), P, ends_look=pr.get("wall", wall))
        door(lay, c, fm + n * pd, tt, n, z, P, pr.get("door_look", "door"), sur, w=1.3, h=2.1, fanlight=False)
    return 1


def castellated(lm, it, poly, st, lay, surface, P):
    """Battlemented stone block in parts of different height along its footprint (model_only): the Old Courthouse at
    Kirk Michael (2023 onboard 480.9 s, estate agent photograph of about 2016-19): flat roofs hidden behind
    crenellated parapets, tall pointed windows on the road wall. model_opts.parts: [from, to, height_m, windows,
    window_h] with from/to as fractions of the length, starting at the end the lap reaches first."""
    o = it.get("model_opts") or {}
    g = geom_of(lm, poly, surface)
    fr = Frame(poly)
    c = (g["cx"], g["cy"])
    u, v, L, W = fr.u, fr.v, fr.L, fr.W
    s0 = _first_end(lm, fr, surface)
    s_road = 1.0 if float(np.dot(v, g["to_road"])) > 0 else -1.0
    z = g["top_ground"]
    wall = o.get("wall", "stone_manx")
    hd = math.atan2(u[1], u[0])
    mw, mh, md, gap = float(o.get("merlon_w", 0.7)), float(o.get("merlon_h", 0.55)), 0.35, float(o.get("merlon_gap", 0.6))

    def pt(f, b):
        return fr.o + u * s0 * (L - 2 * L * f) + v * b
    for f0, f1, h, nwin, wh in o.get("parts", [[0.0, 1.0, 6.5, 3, 3.2]]):
        cs = [pt(f0, -W), pt(f1, -W), pt(f1, W), pt(f0, W)]
        _prism(lay, KIND, wall, cs, g["base"], z + h + 0.5, P, top=False)                       # walls and the parapet's solid course
        lay.look("Roofs", o.get("roof", "flashing_lead"), c[0], c[1], [P(*q, z + h) for q in cs], _up(), corners=False)
        cen = np.mean(cs, axis=0)
        for k in range(4):                                                                       # merlons
            a, b = cs[k], cs[(k + 1) % 4]
            ln = float(np.linalg.norm(b - a))
            t = (b - a) / ln
            nrm = np.array([t[1], -t[0]])
            if float(np.dot(nrm, (a + b) / 2 - cen)) < 0:
                nrm = -nrm
            if float(np.dot(nrm, g["to_road"])) < -0.5:
                continue                                                                         # the back is not seen
            nm = max(2, int(round((ln + gap) / (mw + gap))))
            for j in range(nm):
                q = a + t * (mw / 2 + (ln - mw) * j / (nm - 1)) - nrm * md / 2
                _abox(lay, KIND, wall, q[0], q[1], z + h + 0.5, P, mw, md, mh, math.atan2(t[1], t[0]))
        n = v * s_road
        # window_sills_m (15 Dec, the castellated house at Crosby): a row of windows at each sill height (a house of
        # three floors) instead of one row at sill_m; window_head 0 = square heads (sashes), default 0.8 = pointed
        for sill_ in o.get("window_sills_m") or [o.get("sill_m", 1.3)]:
            if z + float(sill_) + float(wh) > z + h:
                continue                                                                         # above this part's roof
            for j in range(int(nwin)):                                                           # windows, road wall
                f = f0 + (f1 - f0) * (j + 0.5) / nwin
                lancet(lay, c, pt(f, s_road * W), u, n, z + float(sill_), float(o.get("window_w", 1.25)), float(wh), P,
                       o.get("surround", "sill_stone"), glass=o.get("glass", "window"), head=float(o.get("window_head", 0.8)))
    if o.get("door_end") in ("last", "first"):                                                   # plank door in an end wall
        f = 1.0 if o["door_end"] == "last" else 0.0
        n = u * s0 * (1.0 if f else -1.0)
        door(lay, c, pt(f, 0.0), v, n, z, P, o.get("door_look", "door"), "sill_stone", w=1.1, h=2.1, fanlight=False)
    _ = hd
    return 1


def church(lm, it, poly, st, lay, surface, P):
    """Victorian stone parish church on its measured footprint (model_only), as Kirk Braddan in the 2023 onboard
    (81-83 s): a tall nave under a steep slate roof, lower lean-to aisles with lancets, an apse at one end and a
    square tower with louvred belfry openings and a low pyramid cap at the end the rider reaches first."""
    o = it.get("model_opts") or {}
    g = geom_of(lm, poly, surface)
    fr = Frame(poly)
    c = (g["cx"], g["cy"])
    z = g["base"] + 0.3
    L, W = fr.L, fr.W
    u, v = fr.u, fr.v
    wall, roof = o.get("wall", "stone_manx"), o.get("roof", "slate_dark")
    hd = math.atan2(u[1], u[0])
    # which end is reached first, and which side faces the road
    ka = int(surface.station_offset(np.array([(fr.o - u * L)[0]]), np.array([(fr.o - u * L)[1]]))[0][0])
    kb = int(surface.station_offset(np.array([(fr.o + u * L)[0]]), np.array([(fr.o + u * L)[1]]))[0][0])
    s_app = -1.0 if lm.sc.st[ka] <= lm.sc.st[kb] else 1.0
    if o.get("tower_end") == "far":
        s_app = -s_app
    s_road = 1.0 if float(np.dot(v, g["to_road"])) > 0 else -1.0
    tw = o.get("tower", {})
    beside = bool(tw.get("beside_apse"))
    if o.get("apse_bearing_deg") is not None:
        # the apse end by compass (Kirk Braddan: the apse faces north-east, to the road, and the tower stands on the
        # south side of the chancel beside it; photographs and the 2023 onboard at 81.3-82.5 s)
        ab = math.radians(float(o["apse_bearing_deg"]))
        s_app = -1.0 if float(np.dot(u, [math.sin(ab), math.cos(ab)])) > 0 else 1.0
    if tw.get("side_bearing_deg") is not None:
        sb = math.radians(float(tw["side_bearing_deg"]))
        s_road = 1.0 if float(np.dot(v, [math.sin(sb), math.cos(sb)])) > 0 else -1.0
    ts = float(tw.get("size", 6.0))
    th = float(tw.get("height", 24.0))
    nave_w = float(o.get("nave_share", 0.56)) * W                  # half width of the nave
    hw = float(o.get("nave_wall_m", 9.0))
    ah = float(o.get("aisle_wall_m", 4.2))
    pitch = math.radians(float(o.get("pitch_deg", 52.0)))
    rise = math.tan(pitch) * nave_w
    apse = float(o.get("apse_m", min(4.0, L * 0.25)))
    a0, a1 = -s_app * (L - apse), s_app * (L if beside else L - ts)    # nave from the apse to the tower (along u)
    lo, hi = min(a0, a1), max(a0, a1)

    def pt(a, b):
        return fr.o + u * a + v * b
    # nave walls above the aisles, gables, roof
    for s in (-1, 1):
        n = v * s
        p0, p1 = (pt(lo, s * nave_w), pt(hi, s * nave_w)) if s < 0 else (pt(hi, s * nave_w), pt(lo, s * nave_w))
        rect(lay, wall, c, p0, p1, z + ah, z + hw, n, P, 0.0)
        for a in np.arange(lo + 2.5, hi - 1.5, 4.0):               # clerestory lancet pairs
            lancet(lay, c, pt(a, s * nave_w), u, n, z + ah + 1.6, 0.5, max(hw - ah - 3.2, 0.8), P)
    for a, s in ((lo, -1), (hi, 1)):
        n = u * s
        p0, p1 = (pt(a, nave_w), pt(a, -nave_w)) if s < 0 else (pt(a, -nave_w), pt(a, nave_w))
        rect(lay, wall, c, p0, p1, z - 0.3, z + hw, n, P, 0.0)
        lay.textured(KIND, wall, c[0], c[1], [P(*p0, z + hw), P(*p1, z + hw), P(*pt(a, 0), z + hw + rise)], np.array([*n, 0.0]),
                     corners=False)
    gable_roof(lay, roof, c, pt(lo - 0.3, 0), pt(hi + 0.3, 0), nave_w + 0.35, z + hw - 0.2, rise + 0.2, P)
    # aisles: lean-to each side, lancets between buttresses
    for s in (-1, 1):
        n = v * s
        e0, e1 = pt(lo, s * W), pt(hi, s * W)
        p0, p1 = (e0, e1) if s < 0 else (e1, e0)
        rect(lay, wall, c, p0, p1, z - 0.3, z + ah, n, P, 0.0)
        for a, se in ((lo, -1), (hi, 1)):                          # aisle end walls
            q0, q1 = pt(a, s * nave_w), pt(a, s * W)
            if (se < 0) == (s > 0):
                q0, q1 = q1, q0
            rect(lay, wall, c, q0, q1, z - 0.3, z + ah, u * se, P, 0.0)
            lay.textured(KIND, wall, c[0], c[1], [P(*pt(a, s * W), z + ah), P(*pt(a, s * nave_w), z + ah),
                                                 P(*pt(a, s * nave_w), z + ah + 1.6)][:: (1 if (se < 0) == (s < 0) else -1)],
                         np.array([*(u * se), 0.0]), corners=False)
        i0, i1 = pt(lo, s * nave_w), pt(hi, s * nave_w)
        pts = [P(*pt(lo, s * (W + 0.3)), z + ah - 0.1), P(*pt(hi, s * (W + 0.3)), z + ah - 0.1), P(*i1, z + ah + 1.6), P(*i0, z + ah + 1.6)]
        lay.look("Roofs", roof, c[0], c[1], pts if s < 0 else pts[::-1], np.array([*n, 1.5]), corners=True)
        if float(np.dot(n, g["to_road"])) > -0.3 or o.get("all_sides"):
            for a in np.arange(lo + 2.0, hi - 1.0, 4.0):
                lancet(lay, c, pt(a, s * W), u, n, z + 1.3, 0.6, 1.7, P)
                q = pt(a + 2.0, s * (W + 0.25))
                _abox(lay, KIND, wall, q[0], q[1], z - 0.3, P, 0.5, 0.5, ah - 0.3, hd)             # buttress
    # apse: half an octagon, three lancets, its own roof
    ca = pt(-s_app * (L - apse), 0)
    ring = [ca + v * (nave_w * math.cos(q_)) * 1.0 + (-s_app) * u * (apse * math.sin(q_)) for q_ in (0.0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi)]
    for k in range(4):
        p0, p1 = ring[k], ring[k + 1]
        n = (p0 + p1) / 2 - ca
        n = n / max(np.linalg.norm(n), 1e-9)
        tt = (p1 - p0) / max(np.linalg.norm(p1 - p0), 1e-9)
        if float(np.dot(np.array([tt[1], -tt[0]]), n)) < 0:
            p0, p1, tt = p1, p0, -tt
        rect(lay, wall, c, p0, p1, z - 0.3, z + hw - 1.5, n, P, 0.0)
        lancet(lay, c, (p0 + p1) / 2, tt, n, z + 2.0, 0.6, 2.6, P)
        lay.look("Roofs", roof, c[0], c[1], [P(*(p0 + n * 0.3), z + hw - 1.6), P(*(p1 + n * 0.3), z + hw - 1.6), P(*ca, z + hw + rise * 0.55)],
                 np.array([*n, 1.0]), corners=False)
    # tower at the end reached first, on the road side
    tq = pt(s_app * (L - ts / 2), s_road * (W - ts / 2) * float(tw.get("to_road", 1.0)))
    if beside:                                                     # against the chancel, just short of the apse
        tq = pt(-s_app * (L - apse - ts / 2 - float(tw.get("from_apse_m", 0.5))), s_road * (W - ts / 2 + float(tw.get("out_m", 0.0))))
    _abox(lay, KIND, tw.get("look", wall), tq[0], tq[1], z - 0.3, P, ts, ts, th + 0.3, hd, top=False)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = u * sx + v * sy
        t_ = np.array([-n[1], n[0]])
        f = tq + n * ts / 2
        for zz in (z + th * 0.33, z + th * 0.62):                  # string courses
            rect(lay, "sill_stone", c, f - t_ * ts / 2, f + t_ * ts / 2, zz, zz + 0.25, n, P, 0.06)
        for dx in (-ts * 0.2, ts * 0.2):                           # belfry louvres
            lancet(lay, c, f + t_ * dx, t_, n, z + th * 0.68, 0.7, th * 0.17, P)
        lancet(lay, c, f, t_, n, z + th * 0.4, 0.6, th * 0.1, P)
        rect(lay, tw.get("look", wall), c, f - t_ * (ts / 2 + 0.15), f + t_ * (ts / 2 + 0.15), z + th, z + th + 0.9, n, P, 0.15)   # parapet
    for sx in (-1, 1):                                             # corner buttress strips
        for sy in (-1, 1):
            q = tq + u * sx * (ts / 2) + v * sy * (ts / 2)
            _abox(lay, KIND, tw.get("look", wall), q[0], q[1], z - 0.3, P, 0.9, 0.9, th * 0.66, hd)
    cap = float(tw.get("cap_m", 3.5))
    cs = [tq + u * sx * (ts / 2) + v * sy * (ts / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if cap <= 0:                                                   # flat top behind the parapet (Kirk Braddan: the spire blew down in 1886)
        lay.look("Roofs", tw.get("cap", "flashing_lead"), c[0], c[1], [P(*q_, z + th + 0.3) for q_ in cs], _up(), corners=False)
    for k in range(4 if cap > 0 else 0):
        a_, b_ = cs[k], cs[(k + 1) % 4]
        lay.look("Roofs", tw.get("cap", roof), c[0], c[1], [P(*a_, z + th + 0.3), P(*b_, z + th + 0.3), P(*tq, z + th + 0.3 + cap)],
                 np.array([*((a_ + b_) / 2 - tq), 1.0]), corners=False)
    # west door in the tower's road face
    n = v * s_road
    door(lay, c, tq + n * (ts / 2), u, n, z + 0.1, P, "door", "sill_stone", w=1.4, h=2.4, fanlight=False)
    return 1


def shelter(lm, it, poly, st, lay, surface, P):
    """Graham Memorial-style open stone shelter (model_only): corner piers, low side walls, solid back,
    open front to the road, pyramid slate roof with overhang, bench and plaque inside."""
    o = it.get("model_opts") or {}
    g = geom_of(lm, poly, surface)
    fr = Frame(poly, g["road_dir"])
    c = (g["cx"], g["cy"])
    z = g["base"]
    L, W = fr.L, fr.W
    h = float(o.get("wall_h", 2.6))
    look = o.get("wall", "stone_manx")
    hd = math.atan2(fr.u[1], fr.u[0])
    front_s = 1.0 if np.dot(fr.v, g["to_road"]) > 0 else -1.0
    corners = [fr.to_world(np.array([a * (L - 0.3)]), np.array([b * (W - 0.3)]))[0] for a in (-1, 1) for b in (-1, 1)]
    for q in corners:
        _abox(lay, KIND, look, q[0], q[1], z, P, 0.6, 0.6, h + 0.3, hd)
    back = [fr.to_world(np.array([a * L]), np.array([-front_s * (W - 0.15)]))[0] for a in (-1, 1)]
    _abox(lay, KIND, look, *(back[0] + back[1]) / 2, z, P, 2 * L, 0.3, h + 0.3, hd)
    for a in (-1, 1):
        side = fr.to_world(np.array([a * (L - 0.15)]), np.array([0.0]))[0]
        _abox(lay, KIND, look, side[0], side[1], z, P, 0.3, 2 * W, 1.0, hd)
    bq = fr.to_world(np.array([0.0]), np.array([-front_s * (W - 0.7)]))[0]
    _abox(lay, KIND, "pole_wood", bq[0], bq[1], z, P, 2 * L - 1.2, 0.45, 0.45, hd)
    pq = fr.to_world(np.array([0.0]), np.array([-front_s * (W - 0.32)]))[0]
    rect(lay, "plaque_bronze", c, pq - fr.u * 0.4, pq + fr.u * 0.4, z + 1.3, z + 1.9, fr.v * front_s, P, 0.02)
    # pyramid roof with 0.4 m overhang, slab under it
    ov = 0.4
    zt = z + h + 0.3
    _abox(lay, KIND, "sill_stone", c[0], c[1], zt, P, 2 * L + 2 * ov, 2 * W + 2 * ov, 0.15, hd)
    rc = [fr.to_world(np.array([a * (L + ov)]), np.array([b * (W + ov)]))[0] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    apex = fr.to_world(np.array([0.0]), np.array([0.0]))[0]
    rise = float(o.get("roof_rise", 1.8))
    if o.get("roof_shape") == "gabled":          # steep alpine gable, ridge at right angles to the road
        p0 = fr.to_world(np.array([0.0]), np.array([-(W + ov)]))[0]
        p1 = fr.to_world(np.array([0.0]), np.array([W + ov]))[0]
        gable_roof(lay, o.get("roof", "slate_dark"), c, p0, p1, L + ov, zt + 0.15, rise, P, ends_look=None)
        for p_, s in ((p0, -1), (p1, 1)):        # timber-boarded gable triangles
            q = fr.to_world(np.array([0.0]), np.array([s * W]))[0]
            a2, b2 = q - fr.u * L, q + fr.u * L
            lay.look(KIND, o.get("gable", "timber_dark"), c[0], c[1], [P(*a2, zt + 0.15), P(*b2, zt + 0.15), P(*q, zt + 0.15 + rise * W / (W + ov))],
                     np.array([*(fr.v * s), 0.0]), corners=False)
        return 1
    for k in range(4):
        a, b = rc[k], rc[(k + 1) % 4]
        lay.look("Roofs", o.get("roof", "slate_dark"), c[0], c[1], [P(*a, zt + 0.15), P(*b, zt + 0.15), P(*apex, zt + 0.15 + rise)],
                 np.array([*((a + b) / 2 - apex), 0.5]), corners=False)
    return 1


def glazed_hut(lm, it, poly, st, lay, surface, P):
    """Small single-storey marshals' hut on its measured footprint (model_only), as the Gooseneck's in the 2023 onboard
    (862.5 s): dark timber walls to about 0.9 m, a band of big windows above on the road side and both ends (dark
    frames), a solid back, a low hipped roof with a deep overhang, a slatted bench along the front. model_opts:
    wall, frame, roof, eave_h, sill_h, roof_rise, overhang, bench, roof_footprint (the map outline is the roof's, the
    walls stand the overhang inside it). Everything but the footprint ESTIMATED.
    Registers itself as a marshal hut, so the race-day survey's sighting of the same hut is not drawn a second time."""
    o = it.get("model_opts") or {}
    g = geom_of(lm, poly, surface)
    fr = Frame(poly, g["road_dir"])
    c = (g["cx"], g["cy"])
    z = g["base"]
    zg = z + 0.3                                         # ground at the lowest corner (geom_of sinks the base 0.3 m)
    L, W = fr.L, fr.W
    if o.get("roof_footprint"):
        # the mapped outline is the roof seen from above (traced from aerial imagery): the walls stand the overhang
        # inside it, and the roof's eaves land on the outline (Gooseneck, 13 Dec: the hut read long and low)
        ov_ = float(o.get("overhang", 0.45))
        L, W = max(L - ov_, 0.8), max(W - ov_, 0.8)
    eave, sill = float(o.get("eave_h", 2.4)), float(o.get("sill_h", 0.9))
    wall, frame = o.get("wall", "timber_dark"), o.get("frame", "trim_black")
    front_s = 1.0 if np.dot(fr.v, g["to_road"]) > 0 else -1.0
    hd = math.atan2(fr.u[1], fr.u[0])
    q = lambda a, b: fr.to_world(np.array([a]), np.array([b]))[0]
    # four walls: (start, end, outward normal, glazed)
    # model_opts.glazed: which walls carry the window band, of "front" (the road side) and "ends" (default both, as the
    # Gooseneck's hut); ["front"] = the ends solid wall (Windy Corner, 14 Dec: glass on three sides read as a dark
    # octagonal pavilion; the 2023 onboard 1104.6-1105 s shows stone walls and one big window towards the road)
    gl = set(o.get("glazed", ["front", "ends"]))
    sides = [(q(-L, front_s * W), q(L, front_s * W), fr.v * front_s, "front" in gl),
             (q(L, -front_s * W), q(-L, -front_s * W), -fr.v * front_s, False),
             (q(-L, -front_s * W), q(-L, front_s * W), -fr.u, "ends" in gl),
             (q(L, front_s * W), q(L, -front_s * W), fr.u, "ends" in gl)]
    for a, b, out, glazed in sides:
        if glazed:
            rect(lay, wall, c, a, b, z, zg + sill, out, P, 0.0)
            rect(lay, wall, c, a, b, zg + eave - 0.25, zg + eave, out, P, 0.0)
            rect(lay, "window", c, a, b, zg + sill, zg + eave - 0.25, out, P, 0.0)
            ln = float(np.linalg.norm(b - a))
            n = max(2, int(round(ln / 1.4)))
            for k in range(1, n):                                 # mullions between the panes
                m = a + (b - a) * k / n
                tt = (b - a) / ln
                rect(lay, frame, c, m - tt * 0.05, m + tt * 0.05, zg + sill, zg + eave - 0.25, out, P, 0.03)
            rect(lay, frame, c, a, b, zg + sill - 0.08, zg + sill, out, P, 0.03)   # sill rail
        else:
            rect(lay, wall, c, a, b, z, zg + eave, out, P, 0.0)
    for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):            # corner posts
        p_ = q(a_ * (L - 0.06), b_ * (W - 0.06))
        _abox(lay, KIND, frame, p_[0], p_[1], z, P, 0.14, 0.14, zg + eave - z, hd, top=False)
    # hipped roof: a short ridge along the longer side (a pyramid on a square plan)
    ov, rise = float(o.get("overhang", 0.45)), float(o.get("roof_rise", 1.1))
    ze = zg + eave
    roof = o.get("roof", "slate_dark")
    Lr, Wr = L + ov, W + ov
    r_ = max(Lr - Wr, 0.0)
    e = [q(-Lr, -Wr), q(Lr, -Wr), q(Lr, Wr), q(-Lr, Wr)]
    r0, r1 = q(-r_, 0.0), q(r_, 0.0)
    cxy = np.array(c)
    faces = [(e[0], e[1], r1, r0), (e[2], e[3], r0, r1), (e[1], e[2], r1, None), (e[3], e[0], r0, None)]
    for a, b, t1, t2 in faces:
        nrm = np.array([*((a + b) / 2 - cxy), 0.6])
        if t2 is None or r_ < 0.05:
            pts = [P(*a, ze), P(*b, ze), P(*(t1 if t2 is None else (t1 + t2) / 2), ze + rise)]
        else:
            pts = [P(*a, ze), P(*b, ze), P(*t1, ze + rise), P(*t2, ze + rise)]
        lay.look("Roofs", roof, c[0], c[1], pts, nrm, corners=False)
    lay.look("Roofs", roof, c[0], c[1], [P(*p_, ze) for p_ in e[::-1]], np.array([0.0, 0.0, -1.0]), corners=False)   # soffit
    if o.get("bench", True):                                        # slatted bench along the front, under the windows
        bq = q(0.0, front_s * (W + 0.45))
        _abox(lay, KIND, "pole_wood", bq[0], bq[1], zg + 0.42, P, 2 * L * 0.7, 0.42, 0.05, hd)
        bb = q(0.0, front_s * (W + 0.25))
        _abox(lay, KIND, "pole_wood", bb[0], bb[1], zg + 0.5, P, 2 * L * 0.7, 0.05, 0.45, hd, top=False)
        for s_ in (-1, 1):
            lq = q(s_ * L * 0.65, front_s * (W + 0.45))
            _abox(lay, KIND, "pole_wood", lq[0], lq[1], zg - 0.1, P, 0.06, 0.4, 0.52, hd, top=False)
    k_ = int(surface.station_offset(np.array([g["cx"]]), np.array([g["cy"]]))[0][0])
    lm.marshal_points = getattr(lm, "marshal_points", []) + [(float(lm.sc.st[k_]), 0 if np.dot(g["to_road"], [lm.sc.le[k_], lm.sc.ln[k_]]) < 0 else 1)]
    return 1


def _grandstand_ads(lay, ends, z0, z1, out, P, salt, station_m=300.0):
    """Sponsor boards along a Grandstand band (fascia, front rail): ~8 m boards, every one printed."""
    import adverts
    a, b = (np.asarray(e_, float) for e_ in ends)
    n = max(2, int(np.linalg.norm(b - a) / 2.0) + 1)
    d = a + (b - a) * np.linspace(0, 1, n)[:, None]
    o = np.repeat(np.asarray(out, float)[None, :2], n, 0)
    st_ = station_m + np.linspace(0, np.linalg.norm(b - a), n)
    adverts.board_runs(lay, "RaceDay", "grandstand", st_, d, np.full(n, z0), np.full(n, z1), o, P, piece_m=8.0, salt=salt * 97)


def _flag(lay, c, q, z0, h, t, look, P, kind=KIND, k=0):
    """A thin flagpole with a flag flying along t. With the flying flags on (config/crowds.yaml flags.animated) it is
    the crowd's animated flag (pipeline/flags.py: frames played by the game, one of four phase materials, the cloth
    bent in a shallow S; design k-th of flags.NAMES, ESTIMATED: the film shows a row of national flags, not which).
    Chris, 13 Dec 0.19.2 lap: "flags are still rigid" - the Grandstand's flags were plain coloured boards."""
    import flags as flags_mod
    fc = flags_mod.config()
    rr = np.random.default_rng(1319 + int(k))
    scale = 1.0
    sp = (fc.get("poles") or {}).get("stand") if (fc.get("poles") or {}).get("enabled") else None
    if sp:
        # the Grandstand's white poles (2023 onboard 1266.6 s: tall, slim, the flags small on them and hanging in
        # the light wind; heights and sizes ESTIMATED from the frame against the 1.1 m rail)
        h = rr.uniform(*[float(v) for v in sp.get("h_m", [6.0, 7.0])])
        scale = float(sp.get("flag_m", flags_mod.FLAG_M[0])) / flags_mod.FLAG_M[0]
    _abox(lay, kind, "steel_white", q[0], q[1], z0, P, 0.07, 0.07, h, 0.0, top=False)
    if not fc.get("animated", True):
        for s_ in (1, -1):
            rect(lay, look, c, q, q + t * 1.1, z0 + h - 0.75, z0 + h - 0.05, np.array([-t[1], t[0]]) * s_, P, 0.0, kind)
        return
    m = lay.mesh(kind, flags_mod.phase_mat(k), q[0], q[1])
    # design k-th of the flying flags (ESTIMATED: the films show a row of national flags, not which); the wind
    # direction of the crowd's flags when flags.wind is on, else along the stand as before
    names = flags_mod.FLYING if fc.get("drape") else flags_mod.NAMES[:4]
    along = flags_mod.heading_dir(rr, fc, fallback=t)
    droop = rr.uniform(*[float(v) for v in fc.get("stand_droop_deg", [55, 75])]) if fc.get("drape") else 0.0
    flags_mod.flag_mesh(m, P, (q[0], q[1], z0 + h - 0.05), along, names[k % len(names)], rr, fc, scale=scale, droop=droop)


def grandstand(lm, it, poly, st, lay, surface, P):
    """Douglas Grandstand on its measured footprint (model_only), as the 2023 onboard shows it at 1266-1268 s:
    a red-brick building with a pale sponsor band along its top, OPEN seating terraces rising behind it (no
    canopy), white rails, a row of flags along the back, and the race-control tower standing at the front:
    a brick shaft carrying three glazed floors with dark bands between them and a lattice mast.
    canopy: true brings back the pre-v16r mono-pitch canopy (not seen in the films)."""
    o = it.get("model_opts") or {}
    g = geom_of(lm, poly, surface)
    fr = Frame(poly, g["road_dir"])
    c = (g["cx"], g["cy"])
    z = g["base"] + 0.3
    L, W = fr.L, fr.W
    fs = 1.0 if np.dot(fr.v, g["to_road"]) > 0 else -1.0       # +v towards the road?
    H = float(o.get("height_m", 9.5))
    depth = min(float(o.get("seating_depth_m", 16.0)), 2 * W)    # seating occupies the front of the footprint
    tiers = int(o.get("tiers", 14))
    z_front = z + float(o.get("front_wall_m", 3.4))
    z_back = z + H - 1.2
    hd = math.atan2(fr.u[1], fr.u[0])
    u = fr.u
    vf = fr.v * fs                                                # towards the road

    def pt(a, b):                                                 # a along, b = metres back from the front line
        return fr.o + u * a + vf * (W - b)
    wall = o.get("wall", "brick_red")
    band = o.get("band", "steel_white")
    canopy = bool(o.get("canopy", False))
    # brick front under the first row: doors and windows along it, a pale band on top carrying the boards
    rect(lay, wall, c, pt(-L, 0), pt(L, 0), z - 0.3, z_front - 0.9, vf, P, 0.0)
    rect(lay, band, c, pt(-L, 0), pt(L, 0), z_front - 0.9, z_front, vf, P, 0.0)
    _grandstand_ads(lay, [pt(-L, 0) + vf * 0.04, pt(L, 0) + vf * 0.04], z_front - 0.85, z_front - 0.05, vf, P, 1)
    for k_, a in enumerate(np.arange(-L + 3.0, L - 2.0, 6.0)):   # openings in the brick front (ESTIMATED rhythm)
        q = pt(a, 0)
        if k_ % 3 == 1:
            rect(lay, "trim_black", c, q - u * 1.2, q + u * 1.2, z, z + 2.3, vf, P, 0.03)       # roller door
        else:
            window(lay, c, q, u, vf, z + 0.9, 1.6, 1.1, P, "frame_white", style="modern_dark")
    for zz in (z_front + 0.55, z_front + 1.05):                    # white rail along the front of the seating
        rect(lay, "steel_white", c, pt(-L, 0), pt(L, 0), zz, zz + 0.06, vf, P, 0.0)
    for a in np.arange(-L, L + 0.1, 2.5):
        q = pt(min(a, L), 0)
        rect(lay, "steel_white", c, q - u * 0.03, q + u * 0.03, z_front, z_front + 1.1, vf, P, 0.0)
    # seating tiers: pale plastic seats (film: light grey-pink rows), a concrete tread every fourth
    for k in range(tiers):
        b0, b1 = depth * k / tiers, depth * (k + 1) / tiers
        z0 = z_front + (z_back - z_front) * k / tiers
        z1 = z_front + (z_back - z_front) * (k + 1) / tiers
        lay.look(KIND, o.get("seat", "sill_stone") if k % 4 else o.get("tread", "concrete"), c[0], c[1],
                 [P(*pt(-L, b0), z0), P(*pt(L, b0), z0), P(*pt(L, b1), z0), P(*pt(-L, b1), z0)], _up())
        rect(lay, o.get("riser", "concrete"), c, pt(L, b1), pt(-L, b1), z0, z1, vf, P, 0.0)   # riser faces the road
    # race-day crowd on the tiers: figures facing the road, aisles clear. ESTIMATED fill; knob crowd_fill
    # (0 = none). 0.45 from v16r: the 2023 film on a practice day shows the rows about half taken.
    fill = float(o.get("crowd_fill", 0.45))
    import crowds
    if fill > 0 and lm.sc.c.get("race_day", True) and crowds.life_on():
        rr = np.random.default_rng(4242)
        cells = [k for k in crowds.STANDING if k not in crowds.BACKS]
        right = np.array([-vf[1], vf[0]])                    # the viewer's right, seen from the road
        aisles = np.arange(-L + 7.5, L - 3, 15.0)
        for k in range(tiers):
            b0 = depth * k / tiers + 0.35
            z0 = z_front + (z_back - z_front) * k / tiers
            for a in np.arange(-L + 0.6, L - 0.5, 0.62):
                if rr.random() > fill or np.min(np.abs(aisles - a)) < 0.9:
                    continue
                q = pt(a + rr.uniform(-0.12, 0.12), b0 + rr.uniform(0.0, 0.25))
                sc_ = rr.uniform(0.92, 1.05) * 0.8             # seated: the card stands about 1.3 m off the tread
                crowds.card(lay.mesh("Crowds", crowds.MAT, *q), P, (q[0], q[1], z0 - 0.02), right, sc_, 2.0 * sc_,
                            f"p{int(rr.choice(cells))}")
                lm.sc.stats["grandstand_people"] = lm.sc.stats.get("grandstand_people", 0) + 1
    # aisle stairs every 15 m (lighter strips)
    for a in np.arange(-L + 7.5, L - 3, 15.0):
        q0, q1 = pt(a - 0.6, 0), pt(a + 0.6, 0)
        for k in range(tiers):
            b0 = depth * k / tiers
            z1 = z_front + (z_back - z_front) * (k + 1) / tiers
            lay.look(KIND, "steel_white", c[0], c[1], [P(*(q0 - vf * b0), z1 - 0.12 + 0.02), P(*(q1 - vf * b0), z1 - 0.12 + 0.02),
                                                       P(*(q1 - vf * (b0 + 0.2)), z1 + 0.02), P(*(q0 - vf * (b0 + 0.2)), z1 + 0.02)],
                     _up(), corners=False)
    # back wall and the building behind the seating
    rect(lay, wall, c, pt(L, depth), pt(-L, depth), z - 0.3, z + H, vf, P, 0.0)
    rect(lay, wall, c, pt(-L, 2 * W), pt(L, 2 * W), z - 0.3, z + H, -vf, P, 0.0)
    for s in (-1, 1):                                             # end walls, stepped with the seating
        n = u * s
        for k in range(tiers):
            b0, b1 = depth * k / tiers, depth * (k + 1) / tiers
            z1 = z_front + (z_back - z_front) * (k + 1) / tiers
            a_, b_ = (pt(s * L, b1), pt(s * L, b0)) if s > 0 else (pt(s * L, b0), pt(s * L, b1))
            rect(lay, wall, c, a_, b_, z - 0.3, z1 + 1.1, n, P, 0.0)
            rect(lay, wall, c, b_, a_, z1, z1 + 1.1, -n, P, 0.0)   # inside face of the end screen
        a_, b_ = (pt(s * L, 2 * W), pt(s * L, depth)) if s > 0 else (pt(s * L, depth), pt(s * L, 2 * W))
        rect(lay, wall, c, a_, b_, z - 0.3, z + H, n, P, 0.0)
        if canopy:                                                # upper part of the end screen under the canopy
            lay.look(KIND, wall, c[0], c[1], [P(*pt(s * L, 0), z_front + 1.0), P(*pt(s * L, depth), z_back + 1.1),
                                               P(*pt(s * L, depth), z + H + 2.5), P(*pt(s * L, 0), z + H + 1.3)][:: (1 if s > 0 else -1)],
                     np.array([*n, 0.0]), corners=False)
    lay.look("Roofs", "flat_grey", c[0], c[1], [P(*pt(-L, depth), z + H), P(*pt(L, depth), z + H), P(*pt(L, 2 * W), z + H),
                                                P(*pt(-L, 2 * W), z + H)], _up(), corners=False)
    if canopy:
        # canopy: from above the back wall, falling 1.2 m to an edge 2 m in front of the front wall
        ov = float(o.get("canopy_overhang_m", 2.0))
        zc_b, zc_f = z + H + 2.5, z + H + 1.3
        cb, cf = [pt(-L - 0.5, depth), pt(L + 0.5, depth)], [pt(-L - 0.5, -ov), pt(L + 0.5, -ov)]
        top = [P(*cb[0], zc_b + 0.25), P(*cb[1], zc_b + 0.25), P(*cf[1], zc_f + 0.25), P(*cf[0], zc_f + 0.25)]
        lay.look("Roofs", o.get("roof", "metal_grey"), c[0], c[1], top, np.array([*(vf * 0.1), 1.0]), corners=False)
        lay.look(KIND, "steel_white", c[0], c[1], [P(*cb[0], zc_b), P(*cf[0], zc_f), P(*cf[1], zc_f), P(*cb[1], zc_b)],
                 np.array([0, 0, -1.0]), corners=False)
        rect(lay, o.get("fascia", "sign_green"), c, cf[0], cf[1], zc_f - 0.9, zc_f + 0.25, vf, P, 0.0)   # fascia board
        _grandstand_ads(lay, [cf[0] + vf * 0.04, cf[1] + vf * 0.04], zc_f - 0.85, zc_f + 0.2, vf, P, 2)
        for a in np.arange(-L + 4, L - 2, float(o.get("column_pitch_m", 9.0))):                          # columns
            q = pt(a, -ov + 0.6)
            _abox(lay, KIND, "steel_white", q[0], q[1], z - 0.3, P, 0.3, 0.3, zc_f - z + 0.3, hd)
    else:
        # flags along the back of the open stand (film: a row of national flags on white poles)
        fl = o.get("flags", ["sign_red", "sign_blue", "steel_white", "banner_yellow", "sign_green"])
        import crowds
        if fl and lm.sc.c.get("race_day", True) and crowds.life_on():
            for k_, a in enumerate(np.arange(-L + 2.0, L - 1.0, float(o.get("flag_pitch_m", 7.0)))):
                _flag(lay, c, pt(a, depth - 0.3), z + H, 4.5, u, fl[k_ % len(fl)], P, k=k_)
        for zz in (z + H + 0.55, z + H + 1.05):                    # rail along the top row
            rect(lay, "steel_white", c, pt(-L, depth - 0.1), pt(L, depth - 0.1), zz, zz + 0.06, vf, P, 0.0)
    # race-control tower, rebuilt 13 Dec (Chris: "it's actually a four-sided building"; docs/model-makeovers.md
    # "Grandstand tower"). Photographs (Commons 19 Dec 2020; Geograph 8155090 of 6 Oct 2023, 8170923 of 6 Oct 2025,
    # 7993065 of 3 Oct 2023, 4613938 of 10 Aug 2015, 3620121 of 25 Aug 2013) and the 2023 onboard (1266.0-1266.6 s):
    # - a free-standing four-sided red-brick block (the core) the full depth of the map footprint's step at the back,
    #   rising above the stand, flat roof with a rail, a tall glazed stair strip on its side, the lattice mast on top;
    # - at its front, the control box: wider than the core and standing forward of it over the apron on two concrete
    #   columns, a front face with canted corners and side faces running back to the core, two floors of white-framed
    #   glazing between three deep sponsor bands (top RST, middle MONSTER ENERGY, bottom SURE since 2023; plain brick
    #   bands in 2020), the bands and glazing wrapping round all its faces;
    # - under the box, a glazed floor set back at the level of the stand's deck.
    tw = o.get("tower", {"w": 7.7, "h": 16.0})
    if tw:
        k0 = int(surface.station_offset(np.array([pt(-L, 0)[0]]), np.array([pt(-L, 0)[1]]))[0][0])
        k1 = int(surface.station_offset(np.array([pt(L, 0)[0]]), np.array([pt(L, 0)[1]]))[0][0])
        s_end = -1 if lm.sc.st[k0] < lm.sc.st[k1] else 1          # the end the rider reaches first
        w_t = float(tw.get("w", 7.7))
        la, lb = fr.to_local(np.asarray(poly.exterior.coords)[:, :2])
        rear = la[lb * fs < -W + 2.0]                             # the map footprint's rear projection: the tower's back
        if tw.get("along") is not None:                           # 0 = the end reached first, 1 = the far end
            a_t = -s_end * (2 * float(tw["along"]) - 1) * (L - w_t / 2)
        elif len(rear) >= 2 and float(rear.max() - rear.min()) < 0.4 * L:
            a_t = float((rear.max() + rear.min()) / 2)            # MAP: where the footprint steps out at the back
            lm.sc.stats["grandstand_tower_from_footprint_m"] = round(float(L + s_end * -a_t if s_end < 0 else L - a_t), 1)
        else:
            a_t = (-s_end if tw.get("at") == "far_end" else s_end) * (L - w_t / 2)
        # the core is as deep as the stand (photographs 2020, 2025: seen from the approach its brick side is about as
        # deep as it is wide); the footprint's step behind the stand (MAP) is a lower block at the stand's height
        b_back = float(np.max(W - lb * fs))
        dt = float(tw.get("d", 2 * W))
        th = float(tw.get("h", 16.0))                             # top of the brick core above the apron
        tlook = tw.get("look", wall)
        hw = w_t / 2
        bx = tw.get("box") or {}
        hb = float(bx.get("w", w_t + 2.6)) / 2                    # the box oversails the core at the sides
        fwd = float(bx.get("forward_m", tw.get("forward_m", 2.5)))  # its front stands this far before the core's front
        bback = float(bx.get("back_m", 3.2))                      # its sides run back to here along the core
        ch = float(bx.get("chamfer_m", tw.get("chamfer_m", 1.8)))
        bandh = float(bx.get("band_h", tw.get("band_h", 1.1)))
        glh = float(bx.get("glass_h", 1.55))
        nfl = int(bx.get("floors", 2))
        z_s = z + float(bx.get("soffit_m", 7.6))                  # underside of the box
        z_bt = z_s + nfl * (bandh + glh) + bandh                  # top of the box (top band)
        th = max(th, z_bt - z + 1.2)
        # -- the core: brick walls, its top stepping down towards the back (`steps`: [share of the depth, height above
        # the apron], front first; Street View Oct 2010 and Geograph 8170923: the front part rises above the box with a
        # rail, the back part lower, about the box's top, then lower again), coping on each step
        steps = [(float(f_), float(h_)) for f_, h_ in (tw.get("steps") or [[1.0, th]])]
        th = max(th, steps[0][1])
        b0 = 0.0
        for k_, (f_, h_) in enumerate(steps):
            b1 = dt * f_
            seg = [pt(a_t - hw, b0), pt(a_t + hw, b0), pt(a_t + hw, b1), pt(a_t - hw, b1)]
            h_ = max(h_, z_bt - z - 0.5) if k_ == 0 else h_
            _prism(lay, KIND, tlook, seg, z - 0.3, z + h_, P)
            _prism(lay, KIND, tw.get("coping", "sill_stone"), seg, z + h_, z + h_ + 0.25, P)
            if k_ == 0:                                           # rail round the tall front part
                cc = np.mean(seg, axis=0)
                for j_ in range(4):
                    a_, b_ = seg[j_], seg[(j_ + 1) % 4]
                    nn = (a_ + b_) / 2 - cc
                    nn = nn / max(np.linalg.norm(nn), 1e-9)
                    a2, b2 = a_ - nn * 0.3, b_ - nn * 0.3
                    for zz in (z + h_ + 0.85, z + h_ + 1.25):
                        rect(lay, "steel_grey", c, a2, b2, zz, zz + 0.05, nn, P, 0.0)
                        rect(lay, "steel_grey", c, b2, a2, zz, zz + 0.05, -nn, P, 0.0)
            b0 = b1
        if b_back - dt > 1.0:
            _prism(lay, KIND, tlook, [pt(a_t - hw, dt), pt(a_t + hw, dt), pt(a_t + hw, min(b_back, dt + 10.0)),
                                      pt(a_t - hw, min(b_back, dt + 10.0))], z - 0.3, z + H + 1.0, P)
        # side walls of the core. The side facing the approach carries tall vertical banners (Street View Oct 2010:
        # three Monster Energy claws one above the other on a dark banner, no windows); the far side the tall glazed
        # stair strip near the front (Geograph 8170923, 2025). `side_banner`: {image, w, from_m (back from the core's
        # front), z0, z1}; without it (or with branding off) both sides get the strip as before.
        sbn = tw.get("side_banner") or {}
        for sx in (-1, 1):
            n_ = u * sx
            if sx == s_end and brand_image(sbn.get("image")):
                bw_, b_c = float(sbn.get("w", 1.8)), float(sbn.get("from_m", bback + 1.6))
                tr_ = np.array([-n_[1], n_[0]])                   # the viewer's right on this face
                m_ = pt(a_t + sx * hw, b_c)
                brand(lay, c, m_ - tr_ * bw_ / 2, m_ + tr_ * bw_ / 2, z + float(sbn.get("z0", 8.0)), z + float(sbn.get("z1", 15.5)), n_, P, sbn["image"], 0.04)
                continue
            if sx == s_end and sbn:
                continue
            rect(lay, "win:" + tw.get("glazing", "casement_white"), c, pt(a_t + sx * hw, min(bback + 0.8, dt - 1.8)),
                 pt(a_t + sx * hw, min(bback + 2.4, dt - 0.2)), z_front, z + steps[0][1] - 1.0, n_, P, 0.04)
            if not tw.get("side_windows", True):
                continue
            for zz in np.arange(z_front + 0.9, z + th - 2.0, 3.0):
                for bb in np.arange(bback + 4.0, dt - 1.0, 3.5):
                    window(lay, c, pt(a_t + sx * hw, bb), vf, n_, zz, 1.2, 1.1, P, "frame_white", style="modern_dark")
        # back wall of the core: glazed stair strip (photograph 3620121)
        rect(lay, "win:" + tw.get("glazing", "casement_white"), c, pt(a_t - 1.0, dt), pt(a_t + 1.0, dt), z + 1.0,
             z + steps[-1][1] - 1.0, -vf, P, 0.04)
        # -- the recessed glazed floor under the box, on the core's front at the stand's deck level
        rect(lay, "win:" + tw.get("glazing", "casement_white"), c, pt(a_t - hw + 0.4, 0), pt(a_t + hw - 0.4, 0), z_front + 0.2,
             z_s - 0.35, vf, P, 0.04)
        rect(lay, "frame_white", c, pt(a_t - 0.6, 0), pt(a_t + 0.6, 0), z, z + 2.3, vf, P, 0.05)       # white door at the foot
        for sx in (-1, 1):                                        # concrete columns under the box's front corners
            q = pt(a_t + sx * (hb - max(ch, 0.5) * 0.6), -fwd + 0.5)
            _abox(lay, KIND, "concrete", q[0], q[1], z - 0.3, P, 0.55, 0.55, z_s - z + 0.3, hd, top=False)
        # -- the control box. Plan, front first from the approach side round to the far side. `bay` (photographs Geograph
        # 7993065 of 3 Oct 2023, frontal, and 8170923 of 2025): a flat front each side of a central bay that projects
        # `out` m, its centre facet `w` m wide between two canted facets each `cant_along` m along the front, so five
        # facets across the front; the sides run back to the core. Without `bay`: the flat front with chamfered corners.
        bay = bx.get("bay")
        if bay:
            bw2, bo, bca = float(bay.get("w", 2.6)) / 2, float(bay.get("out", 0.9)), float(bay.get("cant_along", 0.7))
            plan = [pt(a_t - hb, bback), pt(a_t - hb, -fwd + ch), pt(a_t - hb + ch, -fwd), pt(a_t - bw2 - bca, -fwd),
                    pt(a_t - bw2, -fwd - bo), pt(a_t + bw2, -fwd - bo), pt(a_t + bw2 + bca, -fwd), pt(a_t + hb - ch, -fwd),
                    pt(a_t + hb, -fwd + ch), pt(a_t + hb, bback)]
            kinds = ["side", "corner", "flat", "cant", "centre", "cant", "flat", "corner", "side"]
        else:
            plan = [pt(a_t - hb, bback), pt(a_t - hb, -fwd + ch), pt(a_t - hb + ch, -fwd),
                    pt(a_t + hb - ch, -fwd), pt(a_t + hb, -fwd + ch), pt(a_t + hb, bback)]
            kinds = ["side", "cant", "front", "cant", "side"]
        dedup = [plan[0]]                                         # a zero chamfer leaves repeated corners: drop them
        kinds2 = []
        for q_, k2 in zip(plan[1:], kinds):
            if float(np.linalg.norm(np.asarray(q_) - np.asarray(dedup[-1]))) > 1e-3:
                dedup.append(q_)
                kinds2.append(k2)
        plan, kinds = dedup, kinds2
        cen_t = np.mean([pt(a_t - hb, bback), pt(a_t + hb, bback), pt(a_t + hb, -fwd), pt(a_t - hb, -fwd)], axis=0)
        lay.look(KIND, "concrete", cen_t[0], cen_t[1], [P(*q, z_s) for q in plan][::-1], np.array([0, 0, -1.0]), corners=False)

        def _face(fa, fb):
            fa_, fb_ = np.asarray(fa, float), np.asarray(fb, float)
            ln_ = float(np.linalg.norm(fb_ - fa_))
            t_ = (fb_ - fa_) / max(ln_, 1e-9)
            nn = np.array([t_[1], -t_[0]])
            if float(np.dot(nn, (fa_ + fb_) / 2 - cen_t)) < 0:
                nn, t_, fa_, fb_ = -nn, -t_, fb_, fa_
            return fa_, fb_, ln_, t_, nn

        faces = [(plan[i], plan[i + 1], kinds[i]) for i in range(len(plan) - 1)]
        bands = tw.get("bands") or [{"look": tw.get("band", "trim_black")}] * (nfl + 1)
        plate = tw.get("plate_glass")                             # {pane_m, frame, glass}: big panes, thin frames
        zz = z_s
        for k_ in range(nfl + 1):
            bd = bands[min(k_, len(bands) - 1)]
            _prism(lay, KIND, bd.get("look", "trim_black"), plan, zz, zz + bandh, P, top=False)
            # the band's print: each face its image (`images` by face kind), else block letters
            for fa, fb, kind_ in faces:
                imgs_ = bd.get("images") or {}
                img_ = brand_image(imgs_.get(kind_) or (imgs_.get("front") if kind_ == "flat" and not bay else None))
                if img_:
                    fa_, fb_, ln_, t_, nn = _face(fa, fb)
                    brand(lay, c, fa_, fb_, zz, zz + bandh, nn, P, img_, 0.02)
                    continue
                if imgs_ and brand_image(next(iter(imgs_.values()))):
                    continue                                      # images on: a face without one is plain band
                rows = (bd.get("rows") if kind_ in ("front", "centre") else bd.get(kind_)) or []
                if not rows or kind_ == "corner":
                    continue
                fa_, fb_, ln_, t_, nn = _face(fa, fb)
                mid_ = (fa_ + fb_) / 2
                hs = [float(h_) for h_ in (bd.get("row_h") or [0.5, 0.25])]
                tot = sum(hs[min(i_, len(hs) - 1)] for i_ in range(len(rows))) + 0.12 * (len(rows) - 1)
                ztop = zz + bandh / 2 + tot / 2
                for i_, r_ in enumerate(rows):
                    hh = min(hs[min(i_, len(hs) - 1)], (ln_ - 0.3) / max(len(r_) * 0.8, 1))
                    ink = (bd.get("inks") or [bd.get("ink", "steel_white")])
                    letters(lay, c, mid_, t_, nn, ztop - hh, hh, r_, ink[min(i_, len(ink) - 1)], P, off=0.05)
                    ztop -= hh + 0.12
            zz += bandh
            if k_ < nfl:
                if plate:
                    # plate glass (2023/2025 photographs: one large pane per facet on the bay, about 1 m panes on
                    # the flats and sides, thin white frames): a glass face and white bars at the pane joints
                    pm, fr_, gl_ = float(plate.get("pane_m", 1.05)), plate.get("frame", "frame_white"), plate.get("glass", "glass")
                    for fa, fb, kind_ in faces:
                        fa_, fb_, ln_, t_, nn = _face(fa, fb)
                        rect(lay, gl_, c, fa_, fb_, zz, zz + glh, nn, P, 0.0)
                        n_p = 1 if ln_ < 2.0 * pm + 0.6 else int(round(ln_ / pm))
                        for j_ in range(n_p + 1):
                            q_ = fa_ + t_ * ln_ * j_ / n_p
                            rect(lay, fr_, c, q_ - t_ * 0.05, q_ + t_ * 0.05, zz, zz + glh, nn, P, 0.03)
                        for z0_ in (zz, zz + glh - 0.08):
                            rect(lay, fr_, c, fa_, fb_, z0_, z0_ + 0.08, nn, P, 0.03)
                else:
                    _prism(lay, KIND, bd.get("look", "trim_black"), plan, zz, zz + glh, P, top=False,
                           glaze=(tw.get("glazing", "casement_white"), float(tw.get("bay_m", 1.4)), zz))
                zz += glh
        roof = [cen_t + (np.asarray(q) - cen_t) * 1.02 for q in plan]
        _prism(lay, KIND, tw.get("roof", "flashing_lead"), roof, z_bt, z_bt + 0.2, P)
        for k_ in range(len(plan) - 1):                           # rail on the box roof (not along the core)
            fa_, fb_, ln_, t_, nn = _face(plan[k_], plan[k_ + 1])
            for zr_ in (z_bt + 0.75, z_bt + 1.1):
                rect(lay, "steel_grey", c, fa_, fb_, zr_, zr_ + 0.05, nn, P, 0.0)
                rect(lay, "steel_grey", c, fb_, fa_, zr_, zr_ + 0.05, -nn, P, 0.0)
        for j_, (fa_, fb_, hh_) in enumerate(tw.get("roof_aerials") or []):   # thin poles on the box roof (Street View 2010)
            q = pt(a_t + float(fa_) * hb, -fwd + float(fb_) * (fwd + bback))
            _abox(lay, KIND, "steel_grey", q[0], q[1], z_bt + 0.2, P, 0.06, 0.06, float(hh_), hd, top=False)
        mh = float(tw.get("mast_m", 8.0))                         # lattice mast with aerials on the core's roof
        if mh > 0:
            mf = float(tw.get("mast_at", 0.0))                    # share of the core's depth; 0 = as before
            mb = dt * mf if mf > 0 else min(dt - 2.5, bback + 4.0)
            zr = z + next((h_ for f_, h_ in steps if mb <= dt * f_ + 1e-6), steps[-1][1]) + 0.25
            mq = pt(a_t, mb)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    q = mq + u * sx * 0.45 + vf * sy * 0.45
                    _abox(lay, KIND, "steel_grey", q[0], q[1], zr, P, 0.08, 0.08, mh, hd, top=False)
            for zz in np.arange(zr + 1.2, zr + mh, 1.3):
                _abox(lay, KIND, "steel_grey", mq[0], mq[1], zz, P, 0.98, 0.98, 0.07, hd)
            for k_, fz in enumerate((0.6, 0.78, 0.92)):          # panel aerials on the upper part
                for sx in (-1, 1):
                    q = mq + (u if k_ % 2 else vf) * sx * 0.62
                    _abox(lay, KIND, "steel_white", q[0], q[1], zr + mh * fz, P, 0.3, 0.3, 1.1, hd)
            _abox(lay, KIND, "steel_white", mq[0], mq[1], zr + mh, P, 0.06, 0.06, 2.5, hd, top=False)
    return 1


# ---------------------------------------------------------------------- the pit lane at the Grandstand
def pit_wall(lay, d, z, P, h=1.0, w=0.3, look="concrete", kind="Walls"):
    """The wall between the road and the pit lane: a smooth cast-concrete barrier with a level top, following the
    road (film 2023, 1266.0-1268.0 s: a grey concrete top above the banners; photograph 2020: dark road face)."""
    d = np.asarray(d, float)
    t = np.gradient(d, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    n = np.c_[-t[:, 1], t[:, 0]] * (w / 2)
    lft, rgt = d + n, d - n
    c = d[len(d) // 2]
    for k in range(len(d) - 1):
        z0, z1 = z[k], z[k + 1]
        for a, b, nn in ((lft[k + 1], lft[k], n[k]), (rgt[k], rgt[k + 1], -n[k])):
            za, zb = (z1, z0) if a is lft[k + 1] else (z0, z1)
            lay.look(kind, look, c[0], c[1], [P(*a, za - 0.2), P(*b, zb - 0.2), P(*b, zb + h), P(*a, za + h)], np.array([*nn, 0.0]))
        lay.look(kind, look, c[0], c[1], [P(*rgt[k], z0 + h), P(*rgt[k + 1], z1 + h), P(*lft[k + 1], z1 + h), P(*lft[k], z0 + h)],
                 _up(), corners=False)
    for k, sg in ((0, -1.0), (len(d) - 1, 1.0)):                   # closed ends
        a, b = (lft[k], rgt[k]) if sg < 0 else (rgt[k], lft[k])
        lay.look(kind, look, c[0], c[1], [P(*a, z[k] - 0.2), P(*b, z[k] - 0.2), P(*b, z[k] + h), P(*a, z[k] + h)],
                 np.array([*(t[k] * sg), 0.0]))


def fuel_stand(lay, q, t, n, z, P, number=None, o=None, kind="Furniture"):
    """One refuelling stand behind the pit wall (film 2023, 1266.0-1268.0 s; photographs 2013, 2020, 2023): a tall galvanised
    post with a hose arm, a numbered head board, and a stepped frame with a handrail rising along the wall to
    a small platform. q = foot of the post at the wall's pit face, t along the road, n into the pit lane.
    Sizes ESTIMATED from the film (post about 3 m, platform about 1.5 m up)."""
    o = o or {}
    steel = o.get("look", "sill_stone")                      # galvanised: pale grey (a flat atlas colour, no new material)
    hd = math.atan2(t[1], t[0])
    ph, plat = float(o.get("post_m", 3.0)), float(o.get("platform_m", 1.45))
    dep = float(o.get("depth_m", 0.5))
    p = q + n * 0.10
    _abox(lay, kind, steel, p[0], p[1], z - 0.1, P, 0.10, 0.10, ph + 0.1, hd, top=False)                 # post
    _abox(lay, kind, steel, p[0], p[1], z + ph, P, 0.16, 0.16, 0.06, hd)                                # cap
    arm = p + t * 0.3
    _abox(lay, kind, steel, arm[0], arm[1], z + ph - 0.25, P, 0.6, 0.05, 0.05, hd, top=False)           # hose arm
    if number is not None:                                                                              # head board
        m = q + n * 0.17
        for sd in (1.0, -1.0):
            rect(lay, "steel_white", q, m - t * 0.24 * sd, m + t * 0.24 * sd, z + ph - 0.75, z + ph - 0.35, n * sd, P, 0.0, kind)
            letters(lay, q, m, t * sd, n * sd, z + ph - 0.66, 0.22, str(number), "trim_black", P, kind=kind, off=0.012)
    run = float(o.get("run_m", 1.5))                                                                    # the steps, along the wall
    f0, f1 = q - t * (run + 0.55), q - t * 0.55
    for off in (0.06, dep):                                                                             # two stringers
        a, b = f0 + n * off, f1 + n * off
        for sd in (1.0, -1.0):
            pts = [P(*a, z), P(*b, z + plat), P(*b, z + plat + 0.10), P(*a, z + 0.10)]
            lay.look(kind, steel, q[0], q[1], pts if sd > 0 else pts[::-1], np.array([*(n * sd), 0.0]), corners=False)
    nt = int(o.get("treads", 5))
    for i in range(nt):                                                                                 # treads
        fr_ = (i + 0.5) / nt
        m = f0 + (f1 - f0) * fr_
        zt = z + plat * fr_ + 0.06
        lay.look(kind, steel, q[0], q[1], [P(*(m - t * 0.11 + n * 0.06), zt), P(*(m + t * 0.11 + n * 0.06), zt),
                                           P(*(m + t * 0.11 + n * dep), zt), P(*(m - t * 0.11 + n * dep), zt)], _up(), corners=False)
    pm = q - t * 0.05 + n * (dep / 2 + 0.03)                                                            # platform by the post
    _abox(lay, kind, steel, pm[0], pm[1], z + plat, P, 1.0, dep, 0.05, hd)
    for off in (0.06, dep):                                                                             # platform legs
        lg = q + t * 0.4 + n * off
        _abox(lay, kind, steel, lg[0], lg[1], z - 0.1, P, 0.05, 0.05, plat + 0.1, hd, top=False)
    a, b = f0 + n * dep, f1 + n * dep                                                                   # handrail, pit side
    e = q + t * 0.43 + n * dep
    for sd in (1.0, -1.0):
        for z_a, z_b in ((0.95, 1.0), (0.5, 0.54)):
            pts = [P(*a, z + z_a), P(*b, z + plat + z_a), P(*b, z + plat + z_b), P(*a, z + z_b)]
            lay.look(kind, steel, q[0], q[1], pts if sd > 0 else pts[::-1], np.array([*(n * sd), 0.0]), corners=False)
            rect(lay, steel, q, *((b, e) if sd > 0 else (e, b)), z + plat + z_a, z + plat + z_b, n * sd, P, 0.0, kind)
    for qq, zz in ((a, z), (b, z + plat), (e, z + plat)):                                               # rail posts
        _abox(lay, kind, steel, qq[0], qq[1], zz, P, 0.04, 0.04, 1.0, hd, top=False)


def low_wall(lay, a, b, z0, z1, P, h=0.85, w=0.25, look="render_white", cap=None, kind="Walls"):
    """A straight length of low painted wall from a to b (ground z0 to z1), with ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ln = float(np.linalg.norm(b - a))
    if ln < 0.3:
        return
    t = (b - a) / ln
    n = np.array([-t[1], t[0]]) * (w / 2)
    c = (a + b) / 2
    for p0, p1, nn, za, zb in ((b + n, a + n, n, z1, z0), (a - n, b - n, -n, z0, z1)):
        lay.look(kind, look, c[0], c[1], [P(*p0, za - 0.2), P(*p1, zb - 0.2), P(*p1, zb + h), P(*p0, za + h)], np.array([*nn, 0.0]))
    lay.look(kind, cap or look, c[0], c[1], [P(*(a - n), z0 + h), P(*(b - n), z1 + h), P(*(b + n), z1 + h), P(*(a + n), z0 + h)],
             _up(), corners=False)
    for p0, p1, tt, zz in ((a + n, a - n, -t, z0), (b - n, b + n, t, z1)):
        lay.look(kind, look, c[0], c[1], [P(*p0, zz - 0.2), P(*p1, zz - 0.2), P(*p1, zz + h), P(*p0, zz + h)], np.array([*tt, 0.0]))


def exit_hut(lay, q, t, n, z, P, o=None, kind=KIND):
    """The brown flat-roofed hut at the end of the pit wall with the chequered board on a pole beside it
    (film 2023, 1268.4 s). Size ESTIMATED from the frame."""
    o = o or {}
    hd = math.atan2(t[1], t[0])
    ln, wd, h = float(o.get("length_m", 3.0)), float(o.get("width_m", 1.7)), float(o.get("height_m", 2.9))
    _abox(lay, kind, o.get("look", "tram_teak"), q[0], q[1], z - 0.2, P, ln, wd, h + 0.2, hd, top=False)
    _abox(lay, kind, o.get("roof", "trim_black"), q[0], q[1], z + h, P, ln + 0.3, wd + 0.3, 0.12, hd)
    p = q + t * (ln / 2 + 1.2)
    ph = float(o.get("pole_m", 4.6))
    _abox(lay, kind, "steel_grey", p[0], p[1], z - 0.2, P, 0.09, 0.09, ph + 0.2, hd, top=False)
    cs = 0.2                                                          # 3 x 3 chequers, 0.6 m square, facing up and down the road
    for sd in (1.0, -1.0):
        for i in range(3):
            for j in range(3):
                a = p + n * (i - 1.5) * cs
                rect(lay, "trim_black" if (i + j) % 2 else "banner_yellow", p, *((a, a + n * cs) if sd < 0 else (a + n * cs, a)),
                     z + ph - 0.6 + j * cs, z + ph - 0.6 + (j + 1) * cs, t * sd, P, 0.05, kind)


def station(lm, it, poly, st, lay, surface, P):
    """Bungalow tram station: veranda on posts along the side facing the road, valance and name board."""
    g = st.get("_geom")
    if not g:
        return 0
    o = it.get("model_opts") or {}
    c = (g["cx"], g["cy"])
    edges = facade_edges(g, 3.0)
    if not edges:
        return 0
    a, b, ln, out, facing, t = max(edges, key=lambda e: e[4] * e[2])
    zg = g["top_ground"]
    dep = float(o.get("veranda_m", 2.2))
    hd = math.atan2(t[1], t[0])
    zw, zp = zg + 3.0, zg + 2.6
    lay.look("Roofs", o.get("veranda_roof", "slate_grey"), c[0], c[1],
             [P(*a, zw), P(*(a + out * dep), zp), P(*(b + out * dep), zp), P(*b, zw)][::-1], np.array([*out, 1.0]), corners=False)
    lay.look(KIND, "tram_cream", c[0], c[1], [P(*a, zw - 0.05), P(*b, zw - 0.05), P(*(b + out * dep), zp - 0.05), P(*(a + out * dep), zp - 0.05)],
             np.array([0, 0, -1.0]), corners=False)
    rect(lay, o.get("valance", "tram_cream"), c, a + out * dep, b + out * dep, zp - 0.35, zp, out, P, 0.02)
    for k in range(int(ln // 2.5) + 1):
        q = a + t * min(k * 2.5 + 0.15, ln - 0.15) + out * (dep - 0.1)
        _abox(lay, KIND, "frame_white", q[0], q[1], zg - 0.2, P, 0.14, 0.14, zp - zg + 0.2, hd)
    mid = (a + b) / 2
    for s in (-1, 1):
        window(lay, c, mid + t * s * ln * 0.3, t, out, zg + 0.9, 1.2, 1.3, P, o.get("frame", "frame_white"), style="casement_white")
    door(lay, c, mid, t, out, zg, P, o.get("door_look", "door_green"), o.get("frame", "frame_white"), fanlight=False)
    rect(lay, o.get("sign_look", "sign_blue"), c, mid - t * 1.6, mid + t * 1.6, zg + 2.62, zg + 2.95, out, P, 0.06)
    if o.get("sign_text"):                                         # the board's lettering (BOOKING OFFICE, photographs)
        letters(lay, c, mid, t, out, zg + 2.67, 0.23, o["sign_text"], o.get("sign_ink", "trim_black"), P, off=0.09)
    return 1


def mountain_station(lm, it, poly, st, lay, surface, P):
    """Bungalow Station as rebuilt in 2001-02 (15 Dec; model_only): rubble-stone walls to about 2.4 m, a dark stained
    boarded band over them to the eaves, a very steep slate roof whose ridge runs the footprint's length with deep
    dark fascias, boarded gables, a big glazed panel high in the gable nearest the road, small dark-framed windows and a
    glazed door in the stone, a dark timber palisade along the long side facing the road, a cream BOOKING OFFICE board.
    SEEN in photographs (Geograph 1925920 of 19 Jul 2007; 8016412, 8016402, 8016393, 8016122 of 3 Oct 2023; 7634778 of
    25 Oct 2023) and the 2023 onboard (1027.6 s: dark walls, the steep roof, the gable to the approach). ESTIMATED:
    every height and the pitch (52 deg), the overhangs, window and door places, the glazed panel's size."""
    o = it.get("model_opts") or {}
    fr = Frame(poly)
    c = (fr.o[0], fr.o[1])
    ext = np.asarray(shapely.orient_polygons(poly).exterior.coords)[:-1, :2]
    zs = surface(ext[:, 0], ext[:, 1])
    base, zg = float(zs.min()) - 0.3, float(zs.max())
    L, W = fr.L, fr.W                                     # half length (ridge), half width
    z_stone = zg + float(o.get("stone_m", 2.4))
    z_eave = zg + float(o.get("eave_m", 3.1))
    pitch = math.radians(float(o.get("pitch_deg", 52.0)))
    rise = W * math.tan(pitch)
    ov, vo = float(o.get("eave_overhang_m", 0.6)), float(o.get("verge_overhang_m", 0.35))
    wall, band, roof = o.get("wall", "stone_manx"), o.get("band", "timber_dark"), o.get("roof", "slate_dark")
    hd = math.atan2(fr.u[1], fr.u[0])
    corners = [fr.o + fr.u * a * L + fr.v * b * W for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = 0
    for k in range(4):                                    # walls: stone below, boards above
        a, b = corners[k], corners[(k + 1) % 4]
        nrm = (a + b) / 2 - fr.o
        nrm = nrm / np.linalg.norm(nrm)
        rect(lay, wall, c, a, b, base, z_stone, nrm, P, 0.0)
        rect(lay, band, c, a, b, z_stone, z_eave, nrm, P, 0.0)
        n += 2
    # the road: which long side faces it, which gable is nearest
    k_, o_, _ = surface.station_offset(np.array([fr.o[0]]), np.array([fr.o[1]]))
    k_ = int(k_[0])
    road_xy = np.array([lm.sc.pe[k_], lm.sc.pn[k_]])
    to_road = road_xy - fr.o
    to_road = to_road / max(np.linalg.norm(to_road), 1e-9)
    sv = 1.0 if float(np.dot(fr.v, to_road)) >= 0 else -1.0    # the long side facing the road
    su = 1.0 if float(np.dot(fr.u, to_road)) >= 0 else -1.0    # the gable nearest the road
    # gables: boarded triangles from the eaves to the ridge
    for s_ in (-1, 1):
        p = fr.o + fr.u * s_ * L
        a, b = p - fr.v * W, p + fr.v * W
        lay.look(KIND, band, c[0], c[1], [P(*a, z_eave), P(*b, z_eave), P(*p, z_eave + rise)][::(1 if s_ > 0 else -1)],
                 np.array([*(fr.u * s_), 0.0]), corners=False)
        n += 1
    # roof: two slopes carried past the walls (ov at the eaves, vo at the verges), dark fascias and soffits
    z_low = z_eave - ov * math.tan(pitch)
    for s in (1, -1):
        e0 = fr.o - fr.u * (L + vo) + fr.v * s * (W + ov)
        e1 = fr.o + fr.u * (L + vo) + fr.v * s * (W + ov)
        r0, r1 = fr.o - fr.u * (L + vo), fr.o + fr.u * (L + vo)
        pts = [P(*e0, z_low), P(*e1, z_low), P(*r1, z_eave + rise), P(*r0, z_eave + rise)]
        lay.look("Roofs", roof, c[0], c[1], pts if s > 0 else pts[::-1], np.array([*(fr.v * s), 1.0]), corners=True)
        # soffit under the slope (seen from below at the road), then the fascia board on the eaves
        w0, w1 = fr.o - fr.u * (L + vo) + fr.v * s * W, fr.o + fr.u * (L + vo) + fr.v * s * W
        sp = [P(*e0, z_low - 0.03), P(*e1, z_low - 0.03), P(*w1, z_eave - 0.03), P(*w0, z_eave - 0.03)]
        lay.look(KIND, band, c[0], c[1], sp[::-1] if s > 0 else sp, np.array([0.0, 0.0, -1.0]), corners=False)
        rect(lay, o.get("fascia", "trim_black"), c, e0 if s > 0 else e1, e1 if s > 0 else e0, z_low - 0.22, z_low + 0.02, fr.v * s, P, 0.0, "Roofs")
        n += 3
    for s_ in (-1, 1):                                    # bargeboards up each verge
        for s in (-1, 1):
            q0 = fr.o + fr.u * s_ * (L + vo) + fr.v * s * (W + ov)
            q1 = fr.o + fr.u * s_ * (L + vo)
            lay.look("Roofs", o.get("fascia", "trim_black"), c[0], c[1],
                     [P(*q0, z_low - 0.2), P(*q1, z_eave + rise - 0.2), P(*q1, z_eave + rise + 0.05), P(*q0, z_low + 0.05)][::(1 if s * s_ > 0 else -1)],
                     np.array([*(fr.u * s_), 0.0]), corners=False)
            n += 1
    # the glazed panel high in the gable nearest the road (8016412: a big dark-framed window in the boarded gable)
    gw, gz0, gz1 = float(o.get("gable_glass_w", 3.4)), z_eave + 0.25, z_eave + min(float(o.get("gable_glass_h", 2.6)), rise * 0.62)
    p = fr.o + fr.u * su * L
    tg = fr.v * su                                        # the viewer's right, facing the gable
    rect(lay, "glass", c, p - tg * gw / 2, p + tg * gw / 2, gz0, gz1, fr.u * su, P, 0.04)
    for k in range(4):                                    # mullions and a transom, dark
        q = p - tg * gw / 2 + tg * gw * k / 3
        rect(lay, band, c, q - tg * 0.05, q + tg * 0.05, gz0, gz1, fr.u * su, P, 0.06)
    for zz in (gz0, (gz0 + gz1) / 2, gz1):
        rect(lay, band, c, p - tg * (gw / 2 + 0.05), p + tg * (gw / 2 + 0.05), zz - 0.05, zz + 0.05, fr.u * su, P, 0.06)
    n += 8
    # the long side facing the road: small dark windows in the stone, a glazed door and the board
    ln = 2 * L
    t_ = fr.u * (-sv)                                     # the viewer's right, facing that side
    a = fr.o - t_ * L + fr.v * sv * W                     # its left end
    out = fr.v * sv
    for f_ in o.get("windows_at", [0.12, 0.3, 0.72, 0.9]):
        window(lay, c, a + t_ * ln * float(f_), t_, out, zg + 0.9, 0.8, 1.0, P, band, style="modern_dark", sill_look="sill_stone")
        n += 5
    dm = a + t_ * ln * float(o.get("door_at", 0.5))
    rect(lay, "glass", c, dm - t_ * 0.9, dm + t_ * 0.9, zg, zg + 2.2, out, P, 0.03)
    rect(lay, band, c, dm - t_ * 1.0, dm + t_ * 1.0, zg + 2.2, zg + 2.35, out, P, 0.05)
    rect(lay, band, c, dm - t_ * 0.05, dm + t_ * 0.05, zg, zg + 2.2, out, P, 0.05)
    n += 3
    if o.get("sign_text") or brand_image(o.get("sign_image")):
        sm = a + t_ * ln * float(o.get("sign_at", 0.3))
        if brand_image(o.get("sign_image")):
            brand_at(lay, c, sm, t_, out, zg + 1.0, float(o.get("sign_h", 0.4)), o["sign_image"], P, off=0.6)
        else:
            rect(lay, o.get("sign_look", "sign_cream"), c, sm - t_ * 1.0, sm + t_ * 1.0, zg + 0.95, zg + 1.45, out, P, 0.6)
            letters(lay, c, sm, t_, out, zg + 1.05, 0.25, o["sign_text"], o.get("sign_ink", "trim_black"), P, off=0.63)
    # a dark timber palisade along that side (photographs 2007-2023: about 1.1 m, vertical boards), gap at the door
    pal = o.get("palisade", {"out_m": 1.6, "h": 1.1})
    if pal:
        po, ph = float(pal.get("out_m", 1.6)), float(pal.get("h", 1.1))
        for f0, f1 in ((-0.1, 0.42), (0.58, 1.1)):
            p0, p1 = a + t_ * ln * f0 + out * po, a + t_ * ln * f1 + out * po
            zf = float(surface(np.array([(p0[0] + p1[0]) / 2]), np.array([(p0[1] + p1[1]) / 2]))[0])
            rect(lay, band, c, p0, p1, zf - 0.2, zf + ph, out, P, 0.0)
            rect(lay, band, c, p1, p0, zf - 0.2, zf + ph, -out, P, 0.0)
            n += 2
    return n


def tram_car(lay, xy, t, z, P, o=None):
    """Snaefell Mountain Railway car (1895 type): long wooden body on two bogies, varnished teak lower
    panels, cream window band and clerestory roof, bow collector on top. Sizes ESTIMATED from photos
    in general knowledge: 13.5 m x 2.2 m body."""
    o = o or {}
    L, Wd = float(o.get("length_m", 13.5)), float(o.get("width_m", 2.2))
    hd = math.atan2(t[1], t[0])
    n = np.array([-t[1], t[0]])
    c = xy
    for s in (-1, 1):                                           # bogies
        q = xy + t * s * (L / 2 - 2.6)
        _abox(lay, "Rail", "trim_black", q[0], q[1], z + 0.1, P, 2.4, 1.5, 0.75, hd)
    _abox(lay, "Rail", "trim_black", xy[0], xy[1], z + 0.85, P, L, Wd - 0.1, 0.12, hd)     # underframe
    lo, hi = z + 0.97, z + 2.0
    _abox(lay, "Rail", o.get("lower", "tram_teak"), xy[0], xy[1], lo, P, L, Wd, hi - lo, hd)
    wt = z + 3.05
    _abox(lay, "Rail", o.get("upper", "tram_cream"), xy[0], xy[1], hi, P, L, Wd, wt - hi, hd, top=False)
    for s in (-1, 1):                                           # side windows
        nn = n * s
        for k in range(8):
            q = xy + t * (-L / 2 + 1.3 + k * (L - 2.6) / 7) + nn * (Wd / 2 + 0.01)
            rect(lay, "window", c, q - t * 0.6, q + t * 0.6, hi + 0.15, wt - 0.2, nn, P, 0.0, "Rail")
        e = xy + t * s * (L / 2 + 0.01)                         # end windows
        for k in (-1, 1):
            q = e + n * k * 0.5
            rect(lay, "window", c, q - n * 0.38, q + n * 0.38, hi + 0.15, wt - 0.2, t * s, P, 0.0, "Rail")
    _abox(lay, "Rail", "tram_cream", xy[0], xy[1], wt, P, L + 0.3, Wd + 0.2, 0.12, hd)      # roof
    _abox(lay, "Rail", "tram_cream", xy[0], xy[1], wt + 0.12, P, L - 1.5, 1.1, 0.4, hd)      # clerestory
    for s in (-1, 1):                                           # clerestory glazing
        q = xy + n * s * 0.56
        rect(lay, "window", c, q - t * (L / 2 - 1.0), q + t * (L / 2 - 1.0), wt + 0.18, wt + 0.46, n * s, P, 0.0, "Rail")
    _abox(lay, "Rail", "steel_grey", xy[0], xy[1], wt + 0.52, P, 0.12, 1.6, 0.9, hd, top=False)      # bow collector frame
    _abox(lay, "Rail", "steel_grey", xy[0] + t[0] * 0.4, xy[1] + t[1] * 0.4, wt + 1.4, P, 0.9, 1.6, 0.06, hd)


def scoreboard(sc, lay, d, road_pts, surface, P, sb):
    """The Grandstand scoreboard opposite the stands: a long board on a plinth, columns of white number
    plates and lap boxes on dark green, a row of clock faces along the top, a shallow roof over it.
    Layout ESTIMATED (not on the map; the real board has one column per rider)."""
    h = float(sb.get("height_m", 7.0))
    z = surface(d[:, 0], d[:, 1])
    c = d[len(d) // 2]
    for k in range(len(d) - 1):
        a, b = d[k], d[k + 1]
        ln = float(np.linalg.norm(b - a))
        if ln < 0.2:
            continue
        t = (b - a) / ln
        out = np.array([t[1], -t[0]])
        if np.dot(out, road_pts[k] - a) < 0:
            out = -out
        z0 = min(z[k], z[k + 1]) - 0.2
        hd = math.atan2(t[1], t[0])
        m = (a + b) / 2
        back = m - out * 0.6
        _abox(lay, KIND, "concrete", back[0], back[1], z0, P, ln + 0.02, 1.2, 1.2, hd)                # plinth
        _abox(lay, KIND, "score_green", back[0], back[1], z0 + 1.2, P, ln + 0.02, 1.0, h - 1.7, hd)   # board body
        # number plates: two columns per 2 m step, five rows
        for col in (-0.5, 0.5):
            q = m + t * col * ln / 2
            for r in range(5):
                zr = z0 + 1.55 + r * 0.82
                rect(lay, "score_white", c, q - t * 0.36, q + t * 0.36, zr, zr + 0.55, out, P, -0.07)
        # clock faces every other step along the top band
        if k % 2 == 0:
            rect(lay, "score_white", c, m - t * 0.45, m + t * 0.45, z0 + h - 1.35, z0 + h - 0.6, out, P, -0.07)
            rect(lay, "trim_black", c, m - t * 0.04, m + t * 0.04, z0 + h - 1.0, z0 + h - 0.68, out, P, -0.06)
        # roof
        r0, r1 = a - out * 1.3, b - out * 1.3
        f0, f1 = a + out * 0.6, b + out * 0.6
        lay.look("Roofs", "metal_green", *c, [P(*r0, z0 + h + 0.2), P(*r1, z0 + h + 0.2), P(*f1, z0 + h - 0.3), P(*f0, z0 + h - 0.3)][::-1],
                 np.array([*out, 1.0]), corners=False)
    return len(d) - 1


def bridge_piers(lay, d, h, w, look, surface, P, kind="Walls"):
    """Coping along a parapet and a square pier with a cap at each end (stone bridges)."""
    from landmarks import awall
    z = surface(d[:, 0], d[:, 1])
    awall(lay, d, -0.06, w + 0.14, "sill_stone", lambda x, y: surface(x, y) + h + 0.18, P, kind)   # bottom z+h-0.02, top z+h+0.12
    t0 = d[1] - d[0]
    hd = math.atan2(t0[1], t0[0])
    for k in (0, len(d) - 1):
        _abox(lay, kind, look, d[k][0], d[k][1], z[k] - 0.2, P, 0.6, w + 0.16, h + 0.45, hd)
        _abox(lay, kind, "sill_stone", d[k][0], d[k][1], z[k] + h + 0.25, P, 0.72, w + 0.28, 0.12, hd)


def memorial_tower(lm, it, lay, surface, P, x, y, z, hd):
    """Guthrie's Memorial-style cairn: stepped base, tapering stone shaft with a cap, a bronze plaque
    facing the road, a flagpole beside it. Shape ESTIMATED."""
    o = it.get("model_opts") or {}
    look = o.get("look", "stone_manx")
    h = float(it.get("height_m", 4.5))
    if o.get("form") == "war_cross":
        # Lezayre parish memorial (1923): red sandstone cross on a pillar about 6 m high, white marble
        # name tablets on the pedestal, a bowed WWI soldier on a ledge at the front (published description)
        look = o.get("look", "sandstone_red")
        cen = np.array([x, y])
        road = it.get("_to_road", np.array([math.cos(hd), math.sin(hd)]))
        tt = np.array([-road[1], road[0]])
        zz = z
        for s_ in (3.0, 2.4, 1.8):                                     # three steps
            _abox(lay, KIND, look, x, y, zz, P, s_, s_, 0.3, hd)
            zz += 0.3
        _abox(lay, KIND, look, x, y, zz, P, 1.2, 1.2, 1.3, hd)          # pedestal
        for u in (road, -road, tt, -tt):
            v = np.array([-u[1], u[0]])
            q = cen + u * 0.6
            rect(lay, "score_white", (x, y), q - v * 0.42, q + v * 0.42, zz + 0.2, zz + 1.1, u, P, 0.02)
        zz += 1.3
        _abox(lay, KIND, look, x, y, zz, P, 1.4, 1.4, 0.18, hd)         # cornice
        zz += 0.18
        q = cen + road * 0.95                                           # ledge and soldier, head bowed
        _abox(lay, KIND, look, q[0], q[1], zz - 0.55, P, 0.7, 0.6, 0.15, math.atan2(tt[1], tt[0]))
        _abox(lay, KIND, "memorial_granite", q[0], q[1], zz - 0.4, P, 0.34, 0.24, 1.25, math.atan2(tt[1], tt[0]))
        hq = q + road * 0.06
        _abox(lay, KIND, "memorial_granite", hq[0], hq[1], zz + 0.85, P, 0.2, 0.2, 0.22, math.atan2(tt[1], tt[0]))
        _abox(lay, KIND, "memorial_granite", hq[0], hq[1], zz + 1.04, P, 0.34, 0.34, 0.05, math.atan2(tt[1], tt[0]))
        sh = float(o.get("shaft_h", 3.0))
        b0, b1 = 0.6, 0.4                                               # tapering pillar
        c_, s2 = math.cos(hd), math.sin(hd)
        u_, v_ = np.array([c_, s2]), np.array([-s2, c_])
        lo = [cen + u_ * a * b0 / 2 + v_ * b * b0 / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hi = [cen + u_ * a * b1 / 2 + v_ * b * b1 / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):
            j = (k + 1) % 4
            lay.look(KIND, look, x, y, [P(*lo[k], zz), P(*lo[j], zz), P(*hi[j], zz + sh), P(*hi[k], zz + sh)],
                     np.array([*((lo[k] + lo[j]) / 2 - cen), 0.05]))
        zz += sh
        ch = math.atan2(tt[1], tt[0])                                    # cross faces the road
        _abox(lay, KIND, look, x, y, zz, P, 0.28, 0.22, 1.3, ch)
        _abox(lay, KIND, look, x, y, zz + 0.7, P, 0.9, 0.22, 0.26, ch)
        return
    if o.get("form") == "cairn_pillar":
        _cairn_pillar(lay, it, o, surface, P, x, y, z, hd)
        return
    if o.get("form") == "cairn_obelisk":
        # rough stone cairn (stacked courses, each turned a little) with a slender stone obelisk on top
        zz = z
        for k, (s_, hh) in enumerate(((3.4, 0.7), (2.7, 0.6), (2.0, 0.55), (1.3, 0.45))):
            _abox(lay, KIND, look, x, y, zz, P, s_, s_ * 0.92, hh, hd + 0.18 * k)
            zz += hh
        cen = np.array([x, y])
        c_, s2 = math.cos(hd), math.sin(hd)
        u, v = np.array([c_, s2]), np.array([-s2, c_])
        b0, b1, top = 0.6, 0.32, zz + float(o.get("obelisk_h", 3.6))
        lo = [cen + u * a * b0 / 2 + v * b * b0 / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hi = [cen + u * a * b1 / 2 + v * b * b1 / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4):
            j = (k + 1) % 4
            lay.look(KIND, o.get("obelisk_look", "memorial_granite"), x, y, [P(*lo[k], zz), P(*lo[j], zz), P(*hi[j], top), P(*hi[k], top)],
                     np.array([*((lo[k] + lo[j]) / 2 - cen), 0.1]))
        for k in range(4):
            j = (k + 1) % 4
            lay.look(KIND, o.get("obelisk_look", "memorial_granite"), x, y, [P(*hi[k], top), P(*hi[j], top), P(x, y, top + 0.4)],
                     np.array([*((hi[k] + hi[j]) / 2 - cen), 0.5]), corners=False)
        road = it.get("_to_road", u)
        pq = cen + road * 1.36
        tt = np.array([-road[1], road[0]])
        rect(lay, "plaque_bronze", (x, y), pq - tt * 0.4, pq + tt * 0.4, z + 0.8, z + 1.4, road, P, 0.05)
        return
    zz = z
    for k, s in enumerate((3.2, 2.6, 2.0)):
        _abox(lay, KIND, "sill_stone" if k else look, x, y, zz, P, s, s, 0.3 if k else 0.5, hd)
        zz += 0.3 if k else 0.5
    c, s_ = math.cos(hd), math.sin(hd)
    u, v = np.array([c, s_]), np.array([-s_, c])
    b0, b1 = 1.3, 0.7
    top = zz + h - 1.4
    cen = np.array([x, y])
    lo = [cen + u * a * b0 / 2 + v * b * b0 / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [cen + u * a * b1 / 2 + v * b * b1 / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        j = (k + 1) % 4
        nrm = (lo[k] + lo[j]) / 2 - cen
        lay.look(KIND, look, x, y, [P(*lo[k], zz), P(*lo[j], zz), P(*hi[j], top), P(*hi[k], top)], np.array([*nrm, 0.2]))
    _abox(lay, KIND, "sill_stone", x, y, top, P, b1 + 0.25, b1 + 0.25, 0.25, hd)
    ap = P(x, y, top + 1.0)
    cc = [cen + u * a * (b1 + 0.2) / 2 + v * b * (b1 + 0.2) / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        j = (k + 1) % 4
        lay.look(KIND, look, x, y, [P(*cc[k], top + 0.25), P(*cc[j], top + 0.25), ap], np.array([*((cc[k] + cc[j]) / 2 - cen), 0.4]),
                 corners=False)
    road = it.get("_to_road", u)
    pq = cen + road * (b0 / 2 - 0.05)
    tt = np.array([-road[1], road[0]])
    rect(lay, "plaque_bronze", (x, y), pq - tt * 0.35, pq + tt * 0.35, zz + 0.6, zz + 1.2, road, P, 0.1)
    fp = cen + tt * 2.4
    _abox(lay, KIND, "steel_white", fp[0], fp[1], z, P, 0.1, 0.1, 8.0, hd)


def _cairn_pillar(lay, it, o, surface, P, x, y, z, hd):
    """Guthrie's Memorial as the photographs and the 2023 onboard show it (15 Dec 2026, docs/landmarks/guthries-memorial.md):
    a rounded cairn of big rough slate stones (a jittered cone of `rings` courses), a plain square tapered stone pillar
    with a flat top standing on it, a dark inscribed slab on the cairn's road face, a small white plaque at its foot,
    on a flagged platform with a low coped stone wall round its road side. SEEN: Geograph 37732 (Andy Stephenson,
    14 Aug 2005, CC BY-SA 2.0), 2023 onboard 903.2-903.7 s. ESTIMATED: every size (cairn 2.6 m across, 2.1 m high;
    pillar 1.9 m; platform 6.4 x 4.6 m; wall 0.6 m), the stones' jitter."""
    cen = np.array([x, y])
    road = np.asarray(it.get("_to_road", np.array([math.cos(hd), math.sin(hd)])), float)
    tt = np.array([-road[1], road[0]])
    zg = float(surface(x, y)[0])
    look = o.get("look", "stone_manx")
    # the flagged platform, its front edge `front_m` from the cairn's centre towards the road
    pw, pd, fr = float(o.get("platform_w", 6.4)), float(o.get("platform_d", 4.6)), float(o.get("front_m", 2.4))
    pc = cen + road * (fr - pd / 2)
    corners = [pc + road * a * pd / 2 + tt * b * pw / 2 for a in (-1, 1) for b in (-1, 1)]
    zs_ = [float(surface(q[0], q[1])[0]) for q in corners + [cen]]
    zp = zs_[-1] + 0.1                                  # a level platform at the cairn's ground, cut into the slope (uphill side buried)
    if o.get("platform_seat") == "mean":
        # at the mean of its corners' ground (15 Dec, landmark pass E): on the falling ground at Guthrie's the centre's
        # level left about 1.5 m of stone face at the downhill end where the 2023 onboard (903.35-903.5 s) shows the
        # platform near the ground, a low coped wall on it; the uphill corner is cut in
        zp = float(np.mean(zs_[:-1])) + float(o.get("platform_rise", 0.1))
    zlo = min(zs_) - 0.3
    _abox(lay, KIND, o.get("paving", "slate_grey"), pc[0], pc[1], zlo, P, pd, pw, zp - zlo, math.atan2(road[1], road[0]))
    zg = zlo + 0.3
    # the low coped wall round the road side and the two ends (open at the back), and its slate coping
    wh, wt = float(o.get("wall_h", 0.6)), float(o.get("wall_t", 0.45))
    a0, a1 = cen + road * fr - tt * pw / 2, cen + road * fr + tt * pw / 2
    b0, b1 = a0 - road * (pd - 0.6), a1 - road * (pd - 0.6)
    for p_, q_ in ((b0, a0), (a0, a1), (a1, b1)):
        ln = float(np.linalg.norm(q_ - p_))
        m = (p_ + q_) / 2
        h_ = math.atan2(*(q_ - p_)[::-1])
        _abox(lay, KIND, look, m[0], m[1], zg - 0.3, P, ln + wt, wt, zp + wh - (zg - 0.3), h_)
        _abox(lay, KIND, o.get("coping", "slate_dark"), m[0], m[1], zp + wh, P, ln + wt + 0.1, wt + 0.12, 0.09, h_)
    # the cairn: a cone of rough courses, each ring's stones pushed in and out (stable per landmark)
    rng = np.random.default_rng(int(o.get("seed", 1939)))
    rings = int(o.get("rings", 4))
    nside = int(o.get("sides", 10))
    r0, r1, ch = float(o.get("cairn_r", 1.3)), float(o.get("cairn_top_r", 0.42)), float(o.get("cairn_h", 2.1))
    prof = []
    for i in range(rings + 1):
        f = i / rings
        if o.get("profile") == "dome":
            # a beehive (15 Dec, landmark pass E): full shoulders, the radius falling as a quarter ellipse to the top
            # ring, so the cairn reads rounded, not conical, at a distance (2023 onboard 903.35-903.5 s)
            r = r1 + (r0 - r1) * math.sqrt(max(0.0, 1.0 - f ** float(o.get("dome_p", 2.0))))
        else:
            r = r0 + (r1 - r0) * (f ** float(o.get("bulge", 0.8)))   # >1 gives a beehive, <1 a fuller cone
        jit = 0.0 if i in (0, rings) else float(o.get("jitter", 0.18))
        prof.append([(r * (1.0 + rng.uniform(-jit, jit)), zp + ch * f + (0.0 if i in (0, rings) else rng.uniform(-0.08, 0.08)))
                     for _ in range(nside)])
    ang = [2 * math.pi * k / nside + 0.2 for k in range(nside)]
    for i in range(rings):
        for k in range(nside):
            j = (k + 1) % nside
            (ra, za), (rb, zb_), (rc, zc), (rd, zd) = prof[i][k], prof[i][j], prof[i + 1][j], prof[i + 1][k]
            pa = cen + ra * np.array([math.cos(ang[k]), math.sin(ang[k])])
            pb = cen + rb * np.array([math.cos(ang[j]), math.sin(ang[j])])
            pc_ = cen + rc * np.array([math.cos(ang[j]), math.sin(ang[j])])
            pd_ = cen + rd * np.array([math.cos(ang[k]), math.sin(ang[k])])
            nrm = (pa + pb) / 2 - cen
            lay.look(KIND, look, x, y, [P(*pa, za), P(*pb, zb_), P(*pc_, zc), P(*pd_, zd)], np.array([*nrm, 0.5]))
    ztop = zp + ch
    top = [cen + prof[rings][k][0] * np.array([math.cos(ang[k]), math.sin(ang[k])]) for k in range(nside)]
    for k in range(1, nside - 1):
        lay.look(KIND, look, x, y, [P(*top[0], ztop), P(*top[k], ztop), P(*top[k + 1], ztop)], _up(), corners=False)
    # the pillar: square, tapering a little, flat topped
    b0_, b1_, sh = float(o.get("pillar_w", 0.44)), float(o.get("pillar_top_w", 0.36)), float(o.get("pillar_h", 2.1))
    u_, v_ = road, tt
    lo = [cen + u_ * a * b0_ / 2 + v_ * b * b0_ / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [cen + u_ * a * b1_ / 2 + v_ * b * b1_ / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    plook = o.get("pillar_look", "memorial_granite")
    z0, z1 = ztop - 0.3, ztop + sh
    for k in range(4):
        j = (k + 1) % 4
        nrm = (lo[k] + lo[j]) / 2 - cen
        lay.look(KIND, plook, x, y, [P(*lo[k], z0), P(*lo[j], z0), P(*hi[j], z1), P(*hi[k], z1)], np.array([*nrm, 0.05]))
    lay.look(KIND, plook, x, y, [P(*q, z1) for q in hi], _up(), corners=False)
    # the inscribed slab on the road face, leaning back with the cairn, and the small white plaque at the foot
    r_mid = r0 + (r1 - r0) * 0.45
    q = cen + road * (r_mid + 0.12)
    zs = zp + ch * 0.42
    rect(lay, o.get("slab", "slate_dark"), (x, y), q - tt * 0.45, q + tt * 0.45, zs, zs + 0.55, road, P, 0.02)
    qf = cen + road * (r0 + 0.35)
    _abox(lay, KIND, "score_white", qf[0], qf[1], zp, P, 0.18, 0.55, 0.3, math.atan2(road[1], road[0]))


def gable_sign(lay, c, g, edges, spec, P):
    """Painted name on a gable end (e.g. THE RAVEN, CREG-NY-BAA): a light panel with dark letter strokes.
    spec: {at: road|approach|both, look: panel look, rows: lines of text (only their lengths are drawn)}."""
    frame = g["frame"]
    gables = [e for e in edges if abs(float(np.dot(e[5], frame.u))) < 0.5] or edges
    at = spec.get("at", "road")
    if at == "approach":       # the gable a driver sees first: facing back down the road
        pick = [max(gables, key=lambda e: -float(np.dot(e[3], g["road_dir"])))]
    elif at == "departure":    # the gable facing on down the road (seen in the mirrors / by oncoming traffic)
        pick = [max(gables, key=lambda e: float(np.dot(e[3], g["road_dir"])))]
    elif at == "both":         # the two most road-facing gables at opposite ends of the house
        srt = sorted([e for e in gables if e[2] > 4.0] or gables, key=lambda e: -e[4] * min(e[2], 10.0))
        pick = srt[:1] + [e for e in srt[1:] if float(np.dot(e[3], srt[0][3])) < -0.5][:1]
    else:
        pick = [max(gables, key=lambda e: e[4])]
    rows0 = spec.get("rows", ["XXXXXXXX"])
    if brand_image(spec.get("image")):        # the lettering as our own drawn panel (config/branding.yaml; T-054, The Central)
        for a, b, ln, out, facing, t in pick:
            h_ = float(spec.get("h", 1.6))                        # foot_eave: m over the eaves of the panel's foot
            foot = g["eave"] + float(spec["foot_eave"]) if spec.get("foot_eave") is not None else g["eave"] - 0.25 - h_
            brand_at(lay, c, (a + b) / 2, t, out, foot, h_, spec["image"], P, max_w=ln * 0.85, off=0.03)   # painted: close to the wall
        return
    for gi, (a, b, ln, out, facing, t) in enumerate(pick):
        rows = spec.get("rows_second", rows0) if gi == 1 else rows0      # Creg: a different line on each gable
        mid = (a + b) / 2
        w = min(ln * 0.75, 0.42 * max(len(r) for r in rows) + 0.6)
        z_top = g["eave"] - 0.2
        h = 0.65 * len(rows) + 0.3
        if spec.get("full"):                      # whole gable painted (Halfway House, The Raven: cream gables)
            w, h = ln * 0.97, z_top - g["top_ground"] - 0.3
        if spec.get("look"):                      # full gables sit behind the windows (0.012), panels in front
            rect(lay, spec["look"], c, mid - t * w / 2, mid + t * w / 2, z_top - h, z_top, out, P,
                 0.012 if spec.get("full") else 0.05)
        for i, r in enumerate(rows):
            zr = z_top - 0.25 - (i + 1) * 0.65
            if set(r) <= {"X", " "}:                 # placeholder rows (no real name): plain strokes
                n = len(r)
                for j, ch in enumerate(r):
                    if ch == " ":
                        continue
                    q = mid + t * ((j - (n - 1) / 2) * 0.42)
                    rect(lay, spec.get("ink", "trim_black"), c, q - t * 0.15, q + t * 0.15, zr + 0.05, zr + 0.5, out, P, 0.07)
            else:
                hh = min(0.5, ln * 0.8 / max(len(r) * 0.8, 1))
                letters(lay, c, mid, t, out, zr + 0.05, hh, r, spec.get("ink", "trim_black"), P, off=0.07)


def cabin(lm, it, lay, surface, P):
    """Two-storey timekeepers' / commentary box (dark cladding, window bands) beside the road."""
    sc = lm.sc
    k, _ = lm._anchor(it)
    side = 1.0 if it.get("side", "R") == "L" else -1.0
    o = sc.half[k] + float(it.get("beyond_edge_m", 3.0)) + float(it.get("d", 3.0)) / 2
    xy = np.array([sc.pe[k] + sc.le[k] * side * o, sc.pn[k] + sc.ln[k] * side * o])
    t = np.array([sc.te[k], sc.tn[k]])
    out = -side * np.array([sc.le[k], sc.ln[k]])
    hd = math.atan2(t[1], t[0])
    z = float(surface(xy[0], xy[1])[0]) - 0.2
    w, d, fl = float(it.get("w", 6.0)), float(it.get("d", 3.0)), int(it.get("floors", 2))
    look = it.get("look", "trim_black")
    glazed = int(it.get("glazed_floors", 0))           # top floors glazed all round (Creg race box)
    fw_ = it.get("framed_windows")
    for f in range(fl):
        zf = z + f * 2.7
        _abox(lay, KIND, look, xy[0], xy[1], zf, P, w, d, 2.7, hd)
        if fw_:
            # framed windows instead of the plain band (the Grandstand timekeepers' box, 2023 onboard 1265.9 s: white-
            # framed casements, two up and one down on the end facing the approach, a row on the road face)
            for face_, nrm, tt, ln_ in (("road", out, t, w), ("approach", -t, out, d)):
                cnt = (fw_.get(face_) or [0, 0])[min(f, 1)]
                fc = xy + nrm * ((d if face_ == "road" else w) / 2)
                for j in range(int(cnt)):
                    q = fc + tt * ((j + 0.5) / cnt - 0.5) * ln_ * 0.8
                    window(lay, (xy[0], xy[1]), q, tt, nrm, zf + 1.0, float(fw_.get("w", 0.9)), float(fw_.get("h", 1.1)), P,
                           fw_.get("frame", "frame_white"), style=fw_.get("style", "casement_white"), sill=False)
            continue
        if f >= fl - glazed:
            for sgn, ax, ln_ in ((1, out, w), (-1, out, w), (1, t, d), (-1, t, d)):
                nrm = ax * sgn
                tt = np.array([-nrm[1], nrm[0]])
                face = xy + nrm * ((d if ax is out else w) / 2)
                rect(lay, "window", (xy[0], xy[1]), face - tt * (ln_ / 2 - 0.25), face + tt * (ln_ / 2 - 0.25),
                     zf + 0.8, zf + 2.4, nrm, P, 0.03)
            continue
        face = xy + out * (d / 2)
        for j in range(4):
            q = face + t * ((j - 1.5) * w / 4.2)
            rect(lay, "window", (xy[0], xy[1]), q - t * 0.55, q + t * 0.55, zf + 0.9, zf + 2.2, out, P, 0.03)
    ov = float(it.get("roof_overhang_m", 0.2))
    _abox(lay, KIND, it.get("roof_look", "steel_grey"), xy[0], xy[1], z + fl * 2.7, P, w + 2 * ov, d + 2 * ov,
          float(it.get("roof_h", 0.15)), hd)
    if it.get("roof_shape") == "pyramid":               # marshals' shelters on the Mountain: a slate pyramid over the eaves slab
        top = z + fl * 2.7 + float(it.get("roof_h", 0.15))
        corners = [xy + t * a * (w / 2 + ov) + out * b * (d / 2 + ov) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        apex = P(xy[0], xy[1], top + float(it.get("roof_rise", 1.4)))
        for i in range(4):
            a, b = corners[i], corners[(i + 1) % 4]
            n3 = np.array([*((a + b) / 2 - xy), 0.5])
            lay.look("Roofs", it.get("roof_look", "steel_grey"), xy[0], xy[1], [P(*a, top), P(*b, top), apex], n3, corners=False)
    for door_ in it.get("doors") or []:
        # [face, floor, along share(, look)]: a door on the road, approach or departure face (the timekeepers' box: a white
        # panelled door on the end facing away from the riders, photograph Geograph 8397402 of 6 Oct 2025)
        face_, f_, al_ = door_[:3]
        nrm, tt, ln_ = {"road": (out, t, w), "approach": (-t, out, d), "departure": (t, -out, d)}[face_]
        q = xy + nrm * ((d if face_ == "road" else w) / 2) + tt * (float(al_) - 0.5) * ln_
        zd = z + 0.2 + int(f_) * 2.7
        dl = door_[3] if len(door_) > 3 else it.get("door_look", "trim_black")
        rect(lay, dl, (xy[0], xy[1]), q - tt * 0.45, q + tt * 0.45, zd, zd + 2.05, nrm, P, 0.03)
        if dl != "trim_black":                           # a painted surround
            rect(lay, it.get("trim_look", "frame_white"), (xy[0], xy[1]), q - tt * 0.55, q + tt * 0.55, zd + 2.05, zd + 2.15, nrm, P, 0.04)
    if it.get("trim_look"):                               # painted corner boards up each corner (white, 8397402)
        for sa in (-1, 1):
            for sb in (-1, 1):
                q = xy + t * sa * (w / 2) + out * sb * (d / 2)
                _abox(lay, KIND, it["trim_look"], q[0], q[1], z, P, 0.14, 0.14, fl * 2.7, hd, top=False)
    rl = it.get("rails")
    if rl:
        # tall white tubular rails round the road face and the approach end (2023 onboard 1265.9 s: a cage of horizontal
        # bars on posts standing about a metre off the walls, as high as the upper floor's sills). ESTIMATED: sizes.
        ro, rh, nb = float(rl.get("out_m", 0.9)), float(rl.get("h", 2.4)), int(rl.get("bars", 6))
        rlook = rl.get("look", "steel_white")
        zr = z + 0.2
        c0 = xy + out * (d / 2 + ro) - t * (w / 2 + ro)          # the corner nearest the road on the approach end
        c1 = xy + out * (d / 2 + ro) + t * (w / 2 + float(rl.get("past_m", 4.0)))
        c2 = xy - out * (d / 2) - t * (w / 2 + ro)
        for p0, p1 in ((c0, c1), (c2, c0)):
            seg = p1 - p0
            sl = float(np.linalg.norm(seg))
            tt = seg / sl
            nn = np.array([tt[1], -tt[0]])
            for i in range(nb):
                zb = zr + 0.25 + (rh - 0.25) * i / max(nb - 1, 1)
                rect(lay, rlook, (xy[0], xy[1]), p0, p1, zb, zb + 0.05, nn, P, 0.0)
                rect(lay, rlook, (xy[0], xy[1]), p1, p0, zb, zb + 0.05, -nn, P, 0.0)
            for kk in range(int(sl // 2.5) + 1):
                q = p0 + tt * min(kk * 2.5, sl)
                _abox(lay, KIND, rlook, q[0], q[1], zr - 0.2, P, 0.06, 0.06, rh + 0.25, hd, top=False)
    cq = it.get("chequer")
    if cq:
        # the chequered flag board on the top corner facing the approach (2023 onboard 1265.9 s: black and amber)
        s_, nq = float(cq.get("size", 0.75)), 4
        q0 = xy - t * (w / 2 + 0.03) + out * (d / 2 - 0.15 - s_)
        zt = z + fl * 2.7 - 0.15 - s_
        for i in range(nq):
            for j in range(nq):
                lk = cq.get("dark", "trim_black") if (i + j) % 2 else cq.get("light", "banner_yellow")
                a_ = q0 + out * s_ * i / nq
                rect(lay, lk, (xy[0], xy[1]), a_, a_ + out * s_ / nq, zt + s_ * j / nq, zt + s_ * (j + 1) / nq, -t, P, 0.0)
    lm.rows.append(lm._row(it, Point(*xy), "cabin", "landmark model"))


def name_board(lm, it, lay, surface, P):
    """A plain name board on two posts beside the road (an entrance sign seen in a film): our own block lettering
    on a painted panel, no logo or brand art. Faces the riders coming (`faces: approach`, default) or the road.
    `rows` are drawn in `ink`, or row by row in `inks` (a list; rows past its end take `ink`)."""
    sc = lm.sc
    k, _ = lm._anchor(it)       # raises _NotFound outside this section (it stood at a section's end, 15 Dec)
    side = 1.0 if it.get("side", "L") == "L" else -1.0
    o = side * (sc.half[k] + float(it.get("beyond_edge_m", 3.0)))
    xy = np.array([sc.pe[k] + sc.le[k] * o, sc.pn[k] + sc.ln[k] * o])
    t = np.array([sc.te[k], sc.tn[k]])
    lft = np.array([sc.le[k], sc.ln[k]])
    faces_ = it.get("faces", "approach")
    out = -t if faces_ == "approach" else (t if faces_ == "departure" else -side * lft)
    yaw = math.radians(float(it.get("turn_deg", 25.0))) * side      # turned a little towards the road
    if faces_ in ("approach", "departure"):
        # departure (T-047, Milntown's gate): faces the traffic going the other way, so the rider sees its back
        out = out * math.cos(yaw) - side * lft * math.sin(abs(yaw))
        out /= np.linalg.norm(out)
    along = np.array([-out[1], out[0]])
    z = float(surface(xy[0], xy[1])[0])
    w, h, z0 = float(it.get("w", 2.4)), float(it.get("h", 1.2)), float(it.get("clear_m", 0.9))
    hd = math.atan2(along[1], along[0])
    c = (xy[0], xy[1])
    if it.get("single_post"):
        # a pub sign on one tall post, the board framed on its top (The Mitre, Okell's photograph 2026): post under the
        # middle, a black frame round the board
        pw_ = float(it.get("post_w", 0.14))
        _abox(lay, KIND, it.get("post", "trim_black"), xy[0], xy[1], z - 0.2, P, pw_, pw_, z0 + 0.2, hd)
        fr_ = float(it.get("frame_w", 0.07))
        q = xy - out * 0.0
        _abox(lay, KIND, it.get("post", "trim_black"), q[0], q[1], z + z0 - fr_, P, w + 2 * fr_, 0.1, h + 2 * fr_, hd)
    else:
        for s_ in (-1, 1):
            q = xy + along * s_ * (w / 2 - 0.1) - out * 0.06
            _abox(lay, KIND, it.get("post", "pole_wood"), q[0], q[1], z - 0.2, P, 0.1, 0.1, z0 + h + 0.2, hd)
    if brand_image(it.get("image")):                  # the board's face as a branding panel, both faces (config/branding.yaml)
        brand(lay, c, xy - along * w / 2, xy + along * w / 2, z + z0, z + z0 + h, out, P, it["image"], off=0.06)
        brand(lay, c, xy + along * w / 2, xy - along * w / 2, z + z0, z + z0 + h, -out, P, it["image"], off=0.06)
        lm.rows.append(lm._row(it, Point(*xy), "name board", "film"))
        return
    # on one post the face stands proud of the frame box (0.1 deep), or the frame would hide it (T-047)
    f0, f1 = (0.06, 0.06) if it.get("single_post") else (0.0, 0.12)
    rect(lay, it.get("look", "sign_green"), c, xy - along * w / 2, xy + along * w / 2, z + z0, z + z0 + h, out, P, f0)
    rect(lay, it.get("look", "sign_green"), c, xy + along * w / 2, xy - along * w / 2, z + z0, z + z0 + h, -out, P, f1)
    rows = it.get("rows") or [it.get("text", "")]
    inks = list(it.get("inks") or [])                 # one ink per row (T-047, Milntown: a green title over black lines)
    lh = min(float(it.get("letter_h", 0.3)), (h - 0.2) / max(len(rows), 1) / 1.35)
    for i_, r_ in enumerate(rows):
        hh = min(lh, w * 0.9 / max(len(r_) * 0.8, 1))
        zt = z + z0 + h - 0.15 - (i_ + 1) * lh * 1.35 + (lh - hh) / 2 + lh * 0.2
        ink_ = inks[i_] if i_ < len(inks) else it.get("ink", "frame_white")
        letters(lay, c, xy, along, out, zt, hh, r_, ink_, P, off=0.03 + f0)
    lm.rows.append(lm._row(it, Point(*xy), "name board", "film"))


def _bezier(p0, p1, p2, n):
    s = np.linspace(0.0, 1.0, n)[:, None]
    return (1 - s) ** 2 * p0 + 2 * (1 - s) * s * p1 + s ** 2 * p2


def estate_gate(lm, it, lay, surface, P):
    """An estate entrance set back from the road (T-047, Milntown, Chris 19 Dec 2026): two square white piers with a
    stepped cap, a pointed top and a finial, a pair of iron gate leaves between them (open: swung back inwards, or
    closed across), and a rubble wall on each side curving in from the road's wall line to the piers (a bellmouth).
    `station_ref`: the gate's middle; `gap_m` the clear width between the piers; `setback_m` the piers' road face beyond
    the edge; `wall_edge_m` where the bellmouth walls meet the road's wall line (centre, beyond the edge); `splay_m` how
    far along the road from the pier's outer face each wall meets it. All sizes are the entry's (ESTIMATED unless noted)."""
    sc = lm.sc
    k, _ = lm._anchor(it)
    side = 1.0 if it.get("side", "L") == "L" else -1.0
    t = np.array([sc.te[k], sc.tn[k]])
    u = side * np.array([sc.le[k], sc.ln[k]])                     # away from the road
    base = np.array([sc.pe[k], sc.pn[k]]) + t * float(it.get("shift_m", 0.0))
    half = float(sc.half[k])

    def at(a, e):                                                 # a along the road, e beyond the edge
        return base + t * a + u * (half + e)

    gap, st_ = float(it.get("gap_m", 3.6)), float(it.get("setback_m", 5.5))
    pw, ph = float(it.get("pier_w_m", 0.6)), float(it.get("pier_h_m", 1.45))
    look, gl = it.get("pier_look", "render_white"), it.get("gate_look", "metal_green")
    hd = math.atan2(t[1], t[0])
    for s in (-1.0, 1.0):
        q = at(s * (gap / 2 + pw / 2), st_ + pw / 2)
        z = float(np.atleast_1d(surface(q[0], q[1]))[0])
        _abox(lay, "Walls", look, q[0], q[1], z - 0.2, P, pw, pw, ph + 0.2, hd)                  # shaft
        _abox(lay, "Walls", look, q[0], q[1], z + ph, P, pw + 0.12, pw + 0.12, 0.08, hd)         # cornice
        _abox(lay, "Walls", look, q[0], q[1], z + ph + 0.08, P, pw - 0.04, pw - 0.04, 0.12, hd)  # step
        zb, zt = z + ph + 0.20, z + ph + 0.52                                                    # pointed top
        r_ = (pw - 0.04) / 2
        cs = [q + (t * a_ + u * b_) * r_ for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        apex = P(q[0], q[1], zt)
        for j in range(4):
            a2, b2 = cs[j], cs[(j + 1) % 4]
            nrm = np.array([*((a2 + b2) / 2 - q), r_ * 0.6])
            lay.look("Walls", look, q[0], q[1], [P(*a2, zb), P(*b2, zb), apex], nrm, corners=False)
        if it.get("finial", True):
            _abox(lay, "Walls", look, q[0], q[1], zt - 0.04, P, 0.07, 0.07, 0.08, hd)            # finial neck
            _abox(lay, "Walls", look, q[0], q[1], zt + 0.04, P, 0.14, 0.14, 0.12, hd)            # finial knob
        pq = it.get("plaque")
        if pq:                                                                                   # a dark plaque on the road face
            pw_, phh = float(pq.get("w", 0.36)), float(pq.get("h", 0.45))
            zc = z + float(pq.get("z", ph * 0.62))
            f_ = q - u * (pw / 2 + 0.012)
            lay.look("Walls", pq.get("look", "trim_black"), q[0], q[1],
                     [P(*(f_ + t * pw_ / 2), zc - phh / 2), P(*(f_ - t * pw_ / 2), zc - phh / 2),
                      P(*(f_ - t * pw_ / 2), zc + phh / 2), P(*(f_ + t * pw_ / 2), zc + phh / 2)][::int(side)],
                     np.array([*(-u), 0.0]), corners=False)
        if not it.get("bellmouth", True):                    # piers standing in the road's own wall line: no walls of
            continue                                         # their own and no gate leaves (Bishopscourt Glen, T-112)
        # the bellmouth wall: from the road's wall line round into the pier's outer face
        a_p = s * (gap / 2 + pw)
        e0, sp = float(it.get("wall_edge_m", 1.2)), float(it.get("splay_m", 6.0))
        # curve_k: 1 = a full quarter curve (tangent to the road's wall line), 0 = a straight splay
        ck = float(it.get("curve_k", 1.0))
        p0_, p2_ = np.array([a_p + s * sp, e0]), np.array([a_p - s * 0.15, st_ + pw / 2])
        ctrl = np.array([p0_, ck * np.array([a_p, e0]) + (1 - ck) * (p0_ + p2_) / 2, p2_])
        ab = _bezier(ctrl[0], ctrl[1], ctrl[2], int(it.get("wall_points", 9)))
        d = np.array([at(a_, e_) for a_, e_ in ab])
        wh, ww = float(it.get("wall_h_m", 1.1)), float(it.get("wall_w_m", 0.45))
        if hasattr(sc, "_wall") and it.get("wall_material", "stone_wall"):
            note0_ = getattr(sc, "_edge_note", None)
            sc._edge_note = it.get("wall_note") or None
            sc._wall(lay, d, wh, ww, it.get("wall_material", "stone_wall"), surface, P, kind="Walls")
            sc._edge_note = note0_
        else:
            from landmarks import awall
            awall(lay, d, wh, ww, it.get("wall_look", "render_white"), surface, P, "Walls")
        # a gate leaf, hung on the pier's inner face: open = swung back inwards along the drive, closed = across
        if not it.get("gate", True):
            continue
        lw = gap / 2 - 0.03
        hinge = at(s * gap / 2, st_ + pw / 2)
        dirn = u if it.get("gate_open", True) else -s * t
        z = float(np.atleast_1d(surface(hinge[0], hinge[1]))[0])
        gh = float(it.get("gate_h_m", 1.3))
        hd_l = math.atan2(dirn[1], dirn[0])
        for z_rail in (z + 0.12, z + gh - 0.06):                                               # bottom and top rails
            m_ = hinge + dirn * (lw / 2)
            _abox(lay, "Furniture", gl, m_[0], m_[1], z_rail, P, lw, 0.05, 0.06, hd_l)
        nb = max(2, int(lw / 0.14))
        for j in range(nb + 1):                                                                # the bars
            m_ = hinge + dirn * (0.03 + (lw - 0.06) * j / nb)
            _abox(lay, "Furniture", gl, m_[0], m_[1], z + 0.06, P, 0.03, 0.03, gh, hd_l, top=False)
    lm.rows.append(lm._row(it, Point(*at(0.0, st_)), "estate gate", "film"))


def block_run(lm, it, lay, surface, P):
    """A row of printed blocks on the verge along the road (0.34, Signpost Corner's yellow and dark shield blocks): from
    station_ref [a, b] on `side`, `beyond_edge_m` from the road edge, blocks `w` wide, `h` high and `d` deep standing
    side by side and following the road, each a plain box in its look with its road face (and, `back_print`, its far
    face) printed with a branding panel (config/branding.yaml, drawn by us). `images` and `looks` alternate block by
    block. ESTIMATED: every size; the stations come from the film rows."""
    sc = lm.sc
    from landmarks import _rows, _NotFound
    rows = _rows(sc, it)
    if len(rows) < 2:
        raise _NotFound
    side = 1.0 if it.get("side", "L") == "L" else -1.0
    w, h, d = float(it.get("w", 1.25)), float(it.get("h", 1.0)), float(it.get("d", 0.6))
    gap = float(it.get("gap_m", 0.04))
    be = float(it.get("beyond_edge_m", 3.0)) + d / 2
    o = side * (sc.half[rows] + be)
    xs, ys = sc.pe[rows] + sc.le[rows] * o, sc.pn[rows] + sc.ln[rows] * o
    s = np.r_[0.0, np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]
    imgs = list(it.get("images") or [])
    looks = list(it.get("looks") or ["trim_black"])
    n = int((s[-1] + gap) // (w + gap))
    if n < 1:
        raise _NotFound
    s0 = (s[-1] - (n * (w + gap) - gap)) / 2
    for i in range(n):
        m = s0 + i * (w + gap) + w / 2
        x, y = float(np.interp(m, s, xs)), float(np.interp(m, s, ys))
        x1, y1 = float(np.interp(min(m + 0.5, s[-1]), s, xs)), float(np.interp(min(m + 0.5, s[-1]), s, ys))
        x0, y0 = float(np.interp(max(m - 0.5, 0.0), s, xs)), float(np.interp(max(m - 0.5, 0.0), s, ys))
        t = np.array([x1 - x0, y1 - y0])
        t /= max(np.linalg.norm(t), 1e-9)
        lft = np.array([-t[1], t[0]])
        out = -side * lft                                   # towards the road
        z = float(surface(np.array([x]), np.array([y]))[0])
        c = (x, y)
        look = looks[i % len(looks)]
        _abox(lay, KIND, look, x, y, z - 0.15, P, w, d, h + 0.15, math.atan2(t[1], t[0]))
        pid = imgs[i % len(imgs)] if imgs else None
        if pid and brand_image(pid):
            xy = np.array([x, y])
            along = np.array([-out[1], out[0]])            # the viewer's right, facing the print
            q = xy + out * (d / 2)
            brand(lay, c, q - along * (w / 2), q + along * (w / 2), z, z + h, out, P, pid, 0.012)
            if it.get("back_print", False):
                q = xy - out * (d / 2)
                brand(lay, c, q + along * (w / 2), q - along * (w / 2), z, z + h, -out, P, pid, 0.012)
    k = int(rows[len(rows) // 2])
    lm.rows.append(lm._row(it, Point(float(sc.pe[k]), float(sc.pn[k])), f"block run ({n})", "film"))


def totem(lm, it, lay, surface, P):
    """A free-standing shop totem sign (14 Dec, Co-op Food and Costa at Crosby): a slab `w` wide, `depth` thick and `h`
    high on the ground `beyond_edge_m` from the road edge at station_ref on `side`, its broad faces turned to the riders
    coming (`faces: approach`, turned `turn_deg` towards the road) or to the road. Each broad face carries the branding
    panel `image` (config/branding.yaml, drawn by us: no logo file); `topper` (another panel, cut-out) stands on top,
    `topper_h` high, on both faces. With branding images off: the slab in `look` with `text` in block letters."""
    sc = lm.sc
    k, _ = lm._anchor(it)       # raises _NotFound outside this section (it stood at a section's end, 15 Dec)
    side = 1.0 if it.get("side", "L") == "L" else -1.0
    o = side * (sc.half[k] + float(it.get("beyond_edge_m", 4.0)))
    xy = np.array([sc.pe[k] + sc.le[k] * o, sc.pn[k] + sc.ln[k] * o])
    t = np.array([sc.te[k], sc.tn[k]])
    lft = np.array([sc.le[k], sc.ln[k]])
    if it.get("faces", "approach") == "approach":
        yaw = math.radians(float(it.get("turn_deg", 20.0)))
        out = -t * math.cos(yaw) - side * lft * math.sin(yaw)
    else:
        out = -side * lft
    out = out / np.linalg.norm(out)
    along = np.array([-out[1], out[0]])                          # the viewer's right, facing the front
    z = float(surface(xy[0], xy[1])[0])
    w, d, h = float(it.get("w", 1.0)), float(it.get("depth", 0.3)), float(it.get("h", 3.5))
    c = (float(xy[0]), float(xy[1]))
    _abox(lay, KIND, it.get("look", "trim_black"), xy[0], xy[1], z - 0.2, P, w, d, h + 0.2, math.atan2(along[1], along[0]))
    for s_ in (1.0, -1.0):                                       # front and back faces, each read the right way round
        n_, r_ = out * s_, along * s_
        q = xy + n_ * (d / 2)
        if brand_image(it.get("image")):
            brand(lay, c, q - r_ * (w / 2), q + r_ * (w / 2), z, z + h, n_, P, it["image"], 0.02)
        elif it.get("text"):
            hh = min(float(it.get("letter_h", 0.22)), w * 0.9 / max(len(it["text"]) * 0.8, 1))
            letters(lay, c, q, r_, n_, z + h - 0.2 - hh, hh, it["text"], it.get("ink", "frame_white"), P, off=0.03)
        if it.get("topper") and brand_image(it["topper"]):
            th = float(it.get("topper_h", w))
            brand_at(lay, c, xy + n_ * 0.01, r_, n_, z + h, th, it["topper"], P, off=0.0)
    lm.rows.append(lm._row(it, Point(*xy), "totem", "film"))


def lamp_standard(lm, it, lay, surface, P):
    """Victorian cast-iron lamp standard on a small island (Parliament Square): stepped base, fluted
    column, three arms with lanterns, finial. Shape ESTIMATED from the road-car film."""
    sc = lm.sc
    k, p = lm._anchor(it)
    xy = np.array([p.x, p.y]) if p is not None else np.array([sc.pe[k], sc.pn[k]])
    xy = xy + np.asarray(it.get("shift_m", [0.0, 0.0]), float)
    kk, oo, _ = surface.station_offset(np.array([xy[0]]), np.array([xy[1]]))
    if abs(float(oo[0])) < sc.half[int(kk[0])] + 2.5:          # never on the racing road
        lm.rows.append(dict(name=it["name"], type="lamp standard", status="skipped: point on the road", station_m="",
                            offset_m="", measured=it.get("measured", ""), estimated=it.get("estimated", ""), source=""))
        return
    z = float(surface(xy[0], xy[1])[0])
    hd = 0.0
    lk = it.get("look", "trim_black")
    _abox(lay, KIND, "sill_stone", xy[0], xy[1], z - 0.2, P, 2.4, 2.4, 0.35, hd)           # island kerb
    _abox(lay, KIND, lk, xy[0], xy[1], z + 0.15, P, 0.7, 0.7, 0.9, hd)                       # base
    _abox(lay, KIND, lk, xy[0], xy[1], z + 1.05, P, 0.32, 0.32, 3.4, hd)                     # column
    _abox(lay, KIND, lk, xy[0], xy[1], z + 4.45, P, 0.45, 0.45, 0.2, hd)                     # collar
    for j in range(3):
        a = hd + j * 2 * math.pi / 3
        u = np.array([math.cos(a), math.sin(a)])
        q = xy + u * 0.55
        _abox(lay, KIND, lk, q[0], q[1], z + 4.55, P, 1.1, 0.08, 0.08, a)                   # arm
        q2 = xy + u * 1.05
        _abox(lay, KIND, "sign_cream", q2[0], q2[1], z + 4.2, P, 0.35, 0.35, 0.5, a)        # lantern glass
        _abox(lay, KIND, lk, q2[0], q2[1], z + 4.7, P, 0.45, 0.45, 0.12, a)                 # lantern cap
    _abox(lay, KIND, lk, xy[0], xy[1], z + 4.65, P, 0.12, 0.12, 0.9, hd)                     # finial
    lm.rows.append(lm._row(it, Point(*xy), "lamp standard", "landmark model"))


def stand(lm, it, lay, surface, P):
    """Small covered spectator stand beside the road (Hillberry): stepped seating rows on a steel frame,
    open front to the road, mono-pitch roof on posts, closed back and ends. roof: none = open race-week
    scaffold stand (no roof or fascia). Rows and size ESTIMATED."""
    sc = lm.sc
    k, _ = lm._anchor(it)
    side = 1.0 if it.get("side", "L") == "L" else -1.0
    L, D = float(it.get("length_m", 24.0)), float(it.get("depth_m", 6.0))
    rows, rise = int(it.get("rows", 6)), float(it.get("row_rise_m", 0.45))
    # the map point is approximate: move along the road / back from it until the footprint is clear of
    # mapped buildings (nearest clear spot wins)
    step = float(np.median(np.diff(sc.st)))
    best = None
    tree = getattr(sc, "_btree", None)
    for dm in (0, 10, -10, 20, -20, 30, -30, 45, -45, 60, -60):
        for be in (float(it.get("beyond_edge_m", 6.0)), 10.0, 14.0):
            kk = int(np.clip(k + round(dm / step), 0, len(sc.st) - 1))
            o = sc.half[kk] + be + D / 2
            c = np.array([sc.pe[kk] + sc.le[kk] * side * o, sc.pn[kk] + sc.ln[kk] * side * o])
            t = np.array([sc.te[kk], sc.tn[kk]])
            f = -side * np.array([sc.le[kk], sc.ln[kk]])
            foot = shapely.Polygon([c + t * a * (L / 2 + 1) + f * b * (D / 2 + 1.5) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            if tree is None or not len(tree.query(foot, predicate="intersects")):
                best = (kk, c, t, f)
                break
        if best:
            break
    if best is None:
        lm.rows.append(dict(name=it["name"], type="stand", status="skipped: no clear spot", station_m="", offset_m="",
                            measured=it.get("measured", ""), estimated=it.get("estimated", ""), source=""))
        return
    k, c, t, f = best
    hd = math.atan2(t[1], t[0])
    zg = float(surface(c[0], c[1])[0])
    # where the ground falls away from the road (Glen Helen approach, 14.5 km: the stand stood in the valley, below
    # the rider's sight), the lowest row stands just under road level and the frame runs down to the ground (12 Dec)
    ze = float(surface(sc.pe[k] + sc.le[k] * side * sc.half[k], sc.pn[k] + sc.ln[k] * side * sc.half[k])[0])
    z = max(zg, ze - 0.3)
    frame, seat = it.get("frame", "steel_grey"), it.get("seat", "seat_blue")
    rd = D / rows
    for r in range(rows):                                       # treads stepping up away from the road
        q = c + f * (D / 2 - rd * (r + 0.5))
        _abox(lay, KIND, "concrete", q[0], q[1], zg - 0.2, P, L, rd, z - zg + 0.2 + rise * (r + 1), hd)
        sq = q + f * (rd * 0.15)
        _abox(lay, KIND, seat, sq[0], sq[1], z + rise * (r + 1), P, L - 0.4, 0.35, 0.42, hd)
    back = c - f * D / 2
    # back_h (T-094, 19 Dec): how far the back and end walls and the front posts rise over the top row; default 2.6 m as
    # before (a covered stand's back). A low raised terrace (the Black Dub, 2023 onboard 303.6-304.4 s) has only a rail.
    top = z + rise * rows + float(it.get("back_h", 2.6))
    rect(lay, it.get("back", "cladding_grey"), (c[0], c[1]), back + t * L / 2, back - t * L / 2, zg - 0.2, top, -f, P, 0.0)
    rect(lay, it.get("back", "cladding_grey"), (c[0], c[1]), back - t * L / 2, back + t * L / 2, zg - 0.2, top, f, P, 0.0)
    for s_ in (-1, 1):
        e = c + t * s_ * L / 2
        for nn in (t * s_, -t * s_):
            lay.look(KIND, it.get("back", "cladding_grey"), c[0], c[1],
                     [P(*(e - f * D / 2), zg - 0.2), P(*(e + f * D / 2), zg - 0.2), P(*(e + f * D / 2), z + 1.0),
                      P(*(e - f * D / 2), top)], np.array([*nn, 0.0]), corners=False)
    for j in np.linspace(-L / 2, L / 2, int(L // 6) + 1):           # front posts
        q = c + f * (D / 2 + 0.3) + t * j
        _abox(lay, KIND, frame, q[0], q[1], zg - 0.2, P, 0.15, 0.15, top - zg - 0.1, hd)
    if str(it.get("roof", "metal_grey")).lower() == "none":    # open scaffold stand (Creg-ny-Baa): no roof, no fascia
        lm.rows.append(lm._row(it, Point(*c), "stand", "landmark model"))
        return
    fr = c + f * (D / 2 + 0.8)
    pts = [P(*(back - t * (L / 2 + 0.3)), top + 0.1), P(*(back + t * (L / 2 + 0.3)), top + 0.1),
           P(*(fr + t * (L / 2 + 0.3)), top - 0.4), P(*(fr - t * (L / 2 + 0.3)), top - 0.4)]
    lay.look("Roofs", it.get("roof", "metal_grey"), c[0], c[1], pts, np.array([0, 0, 1.0]), corners=True)
    lay.look("Roofs", it.get("roof", "metal_grey"), c[0], c[1], pts, np.array([0, 0, -1.0]), corners=True)
    fq = fr + f * 0.02
    rect(lay, it.get("fascia", "sign_green"), (c[0], c[1]), fq - t * (L / 2 + 0.3), fq + t * (L / 2 + 0.3),
         top - 0.9, top - 0.4, f, P, 0.0)
    lm.rows.append(lm._row(it, Point(*c), "stand", "landmark model"))


def lattice_footbridge(lay, kind, c0, t, lft, reach, zr, zq_of, P, look="steel_white", clear=5.5, deck_w=2.0, along=None,
                       pitch_deg=37.0, stair_w=1.2):
    """Steel footbridge: deck with Warren-truss sides, open stair towers each end. `along` ({"L": -1 or 1, "R": ...}):
    on that side a trestle under the deck end and a straight stair running down ALONG the road instead of a tower
    (-1 towards the approaching riders, +1 away from them), e.g. the Ramsey TT Shop bridge (2023 onboard 784.7 s)."""
    along = along or {}
    span = 2 * reach + 3.0
    hd = math.atan2(lft[1], lft[0])
    zd = zr + clear
    _abox(lay, kind, look, c0[0], c0[1], zd, P, span, deck_w, 0.25, hd)
    th = 1.5
    for s in (-1, 1):
        side = c0 + t * s * (deck_w / 2)
        for zz in (zd + 0.25, zd + th):                                         # bottom and top chords
            _abox(lay, kind, look, side[0], side[1], zz, P, span, 0.1, 0.1, hd)
        nseg = max(4, int(span / 1.8))
        for j in range(nseg + 1):
            q = side + lft * (-span / 2 + span * j / nseg)
            _abox(lay, kind, look, q[0], q[1], zd + 0.3, P, 0.08, 0.08, th - 0.2, hd)      # verticals
        for j in range(nseg):                                                    # diagonals
            q0 = side + lft * (-span / 2 + span * j / nseg)
            q1 = side + lft * (-span / 2 + span * (j + 1) / nseg)
            lo, hi = (zd + 0.35, zd + th) if j % 2 == 0 else (zd + th, zd + 0.35)
            nrm = np.array([*(t * s), 0.0])
            for dz in (0.0,):
                lay.textured(kind, look, *c0, [P(*(q0 - lft * 0.05), lo), P(*(q0 + lft * 0.05), lo),
                                               P(*(q1 + lft * 0.05), hi), P(*(q1 - lft * 0.05), hi)], nrm, corners=False)
    for s in (-1, 1):                                                            # stair towers: posts + landings
        q = c0 + lft * s * (reach + 1.5)
        zq = zq_of(q)
        d_al = along.get("L" if s > 0 else "R")
        if d_al:
            # trestle under the deck end (four legs, X-braced across the road) and a stair down along the road
            for a in (-1, 1):
                for b in (-1, 1):
                    p2 = q + lft * a * 0.7 + t * b * (deck_w / 2 - 0.1)
                    _strut(lay, kind, look, p2, zq_of(p2) - 0.2, p2, zd, P, 0.16)
                for zz0, zz1 in ((zq + 0.3, (zq + zd) / 2), ((zq + zd) / 2, zd - 0.1)):
                    pa, pb = q + lft * a * 0.7 - t * (deck_w / 2 - 0.1), q + lft * a * 0.7 + t * (deck_w / 2 - 0.1)
                    _strut(lay, kind, look, pa, zz0, pb, zz1, P, 0.07)
                    _strut(lay, kind, look, pb, zz0, pa, zz1, P, 0.07)
            u = t * float(d_al)
            _abox(lay, kind, look, *(q + u * (deck_w / 2 + 0.6)), zd, P, 1.2, stair_w + 0.2, 0.25, math.atan2(u[1], u[0]))   # top landing
            _flight(lay, kind, look, q + u * (deck_w / 2 + 1.2), u, zd + 0.25, P, zq_of, pitch_deg, stair_w)
            continue
        for a in (-1, 1):
            for b in (-1, 1):
                p2 = q + lft * a * 1.4 + t * b * 1.4
                _abox(lay, kind, look, p2[0], p2[1], zq - 0.2, P, 0.15, 0.15, zd - zq + th + 0.2, hd)
        for zz in np.arange(zq + 1.4, zd, 1.4):
            _abox(lay, kind, look, q[0], q[1], zz, P, 3.0, 3.0, 0.08, hd)
        for b in (-1, 1):                                                        # side rails on the towers
            p2 = q + t * b * 1.45
            _abox(lay, kind, look, p2[0], p2[1], zq + 0.9, P, 3.0, 0.06, 0.06, hd)


def forecourt(lm, it, poly, st, lay, surface, P):
    """An open filling-station forecourt on a mapped footprint (model_only): a flat canopy on columns over pump
    islands, plain coloured stripe, no brand. Size and bearing from the footprint's rectangle (MEASURED: its place;
    ESTIMATED: that the canopy fills `fill` of it, the height)."""
    import street_furniture as sf
    o = it.get("model_opts") or {}
    rc = np.asarray(poly.minimum_rotated_rectangle.exterior.coords)[:4, :2]
    e1, e2 = rc[1] - rc[0], rc[2] - rc[1]
    if np.linalg.norm(e1) < np.linalg.norm(e2):
        e1, e2 = e2, e1
    if o.get("along_road"):
        # along_road (0.40.1, 19 Dec 2026): the canopy's long side follows the road, whichever side of the footprint
        # is the longer. Ramsey's old garage is 29.8 x 25.9 m with its longer side at right angles to the road, so the
        # canopy stood end-on and its shop fascia faced along the road (lap render of 0.40.0 at 38,205 m). SEEN 2023
        # onboard 778.3-779.3 s: the long red band faces the road. Without the option: the longer side, as before.
        k0, _, _ = surface.station_offset(np.array([rc.mean(0)[0]]), np.array([rc.mean(0)[1]]))
        tr0 = np.array([lm.sc.te[int(k0[0])], lm.sc.tn[int(k0[0])]])
        if abs(float(np.dot(e2, tr0))) / np.linalg.norm(e2) > abs(float(np.dot(e1, tr0))) / np.linalg.norm(e1):
            e1, e2 = e2, e1
    L, D = float(np.linalg.norm(e1)), float(np.linalg.norm(e2))
    t = e1 / L
    f = np.array([-t[1], t[0]])
    cen = rc.mean(0) + t * L * float(o.get("shift_along", 0.0)) + f * D * float(o.get("shift_across", 0.0))
    w, d = min(L * float(o.get("fill", 0.75)), float(o.get("max_w", 24.0))), min(D * float(o.get("fill", 0.75)), float(o.get("max_d", 12.0)))
    z = float(surface(cen[0], cen[1])[0])
    # brand (T-086, 19 Dec 2026): a brand of config/course.yaml scenery.petrol_brands drawn on this canopy (fascia panel,
    # band, kiosk fascia, price totem), as the sites by station do for the rule's canopies; None while petrol_brands is
    # off or the entry names none (as 0.40.0: plain canopy, thin stripe). t runs the riders' way.
    br = None
    pb = (lm.sc.c.get("petrol_brands") or {}) if hasattr(lm.sc, "c") else {}
    if o.get("brand") and pb.get("enabled", False) and (pb.get("brands") or {}).get(o["brand"]):
        br = dict(pb["brands"][o["brand"]])
        br.update(o.get("brand_opts") or {})
        k, off, _ = surface.station_offset(np.array([cen[0]]), np.array([cen[1]]))
        k, off = int(k[0]), float(off[0])
        tr = np.array([lm.sc.te[k], lm.sc.tn[k]])
        if float(np.dot(t, tr)) < 0:
            t, f = -t, -f
        lft = np.array([lm.sc.le[k], lm.sc.ln[k]])
        br["road"] = -lft if off > 0 else lft
        br["road_m"] = abs(off) - float(lm.sc.half[k])
    sf.petrol_station(lay, cen[0], cen[1], z, t, f, P, w=w, d=d, kind=KIND, stripe=o.get("stripe", "sign_red"),
                      h=float(o.get("h", 4.6)), brand=br)
    return 1


def statue(lm, it, lay, surface, P, x, y, z, hd):
    """A bronze of a rider sitting on his machine, helmet off and arms folded, on a chamfered base over a rubble
    plinth (the Joey Dunlop memorial at the Bungalow, unveiled 2002; Art UK and Wikipedia describe it, photograph
    Geograph 7548353). Our own blocky figure: no likeness, no lettering. Sizes ESTIMATED (life size)."""
    o = it.get("model_opts") or {}
    br = o.get("bronze", "plaque_bronze")
    road = np.asarray(it.get("_to_road", np.array([math.cos(hd), math.sin(hd)])), float)
    u = np.array([-road[1], road[0]])                                # the machine stands side-on to the road
    cen = np.array([x, y])
    ph = float(o.get("plinth_h", 1.1))
    _abox(lay, KIND, o.get("plinth", "stone_manx"), x, y, z, P, 3.0, 1.5, ph, math.atan2(u[1], u[0]))
    _abox(lay, KIND, o.get("base", "memorial_granite"), x, y, z + ph, P, 2.5, 1.0, 0.18, math.atan2(u[1], u[0]))
    rect(lay, "plaque_bronze", cen, cen - u * 0.45 + road * 0.75, cen + u * 0.45 + road * 0.75, z + 0.35, z + 0.8, road, P, 0.01)
    z0 = z + ph + 0.18
    hu = math.atan2(u[1], u[0])

    def wheel(cx_, r=0.32, wd=0.14):
        q = cen + u * cx_
        pts = [(math.cos(a_) * r, math.sin(a_) * r) for a_ in np.linspace(0, 2 * np.pi, 9)[:-1]]
        for sgn in (1, -1):
            lay.look(KIND, br, x, y, [P(*(q + u * px + road * sgn * wd / 2), z0 + r + pz) for px, pz in (pts if sgn > 0 else pts[::-1])],
                     np.array([*(road * sgn), 0.0]), corners=False)
        for k in range(8):
            (ax, az), (bx, bz) = pts[k], pts[(k + 1) % 8]
            lay.look(KIND, br, x, y, [P(*(q + u * ax - road * wd / 2), z0 + r + az), P(*(q + u * bx - road * wd / 2), z0 + r + bz),
                                      P(*(q + u * bx + road * wd / 2), z0 + r + bz), P(*(q + u * ax + road * wd / 2), z0 + r + az)],
                     np.array([*(u * (ax + bx)), az + bz]), corners=False)
    wheel(-0.72)
    wheel(0.72)
    for cx_, cz, sx, sy, sz in ((0.0, 0.42, 0.95, 0.34, 0.42),      # engine and frame
                                (0.18, 0.84, 0.62, 0.36, 0.22),     # tank
                                (-0.42, 0.80, 0.6, 0.3, 0.12),      # seat and tail
                                (0.62, 0.78, 0.2, 0.5, 0.5),        # fairing and screen
                                (0.72, 0.36, 0.08, 0.2, 0.55),      # forks
                                (-0.12, 0.92, 0.3, 0.42, 0.62),     # torso
                                (-0.02, 1.2, 0.2, 0.56, 0.16),      # folded arms
                                (-0.12, 1.54, 0.22, 0.2, 0.26),     # head
                                (-0.05, 0.45, 0.16, 0.6, 0.5)):     # legs either side
        q = cen + u * cx_
        _abox(lay, KIND, br, q[0], q[1], z0 + cz, P, sx, sy, sz, hu)
    return 1


def arched_footbridge(lay, kind, c0, t, lft, reach, zr, zq_of, P, look="copper_green", clear=5.3, deck_w=2.2, rise=0.7,
                      truss=1.9, legs_out=4.0):
    """A permanent steel footbridge whose deck rises in a shallow camber over the road between open lattice sides
    (top chord, posts and crossed diagonals), carried on a splayed lattice trestle each side and reached by a
    lattice-sided ramp running down along the road (the green bridge between Signpost Corner and Bedstead, 2023
    onboard 1218.6-1219.0 s; photograph Geograph 3936898). SEEN: the camber, the blue-green paint, the open lattice
    sides, the trestles, a ramp on each bank (the left one comes down towards the approaching riders).
    ESTIMATED: every dimension."""
    span = 2 * reach + 3.0
    n = 12
    xs = np.linspace(-span / 2, span / 2, n + 1)
    zs = zr + clear + rise * (1 - (2 * xs / span) ** 2)
    cen = np.asarray(c0, float)

    def q2(x_, s_):
        return cen + lft * x_ + t * s_

    def q3(x_, s_, z_):
        return P(*q2(x_, s_), z_)
    for k in range(n):
        x0, x1, z0, z1 = xs[k], xs[k + 1], zs[k], zs[k + 1]
        up = np.array([*(-lft * (z1 - z0)), x1 - x0])
        lay.look(kind, look, cen[0], cen[1], [q3(x0, -deck_w / 2, z0), q3(x1, -deck_w / 2, z1), q3(x1, deck_w / 2, z1), q3(x0, deck_w / 2, z0)],
                 up, corners=False)                                                             # walking surface
        lay.look(kind, look, cen[0], cen[1], [q3(x0, -deck_w / 2, z0 - 0.25), q3(x0, deck_w / 2, z0 - 0.25), q3(x1, deck_w / 2, z1 - 0.25),
                                              q3(x1, -deck_w / 2, z1 - 0.25)], -up, corners=False)      # soffit
        for s_ in (-1, 1):
            e = s_ * deck_w / 2
            a = [q3(x0, e, z0 - 0.25), q3(x1, e, z1 - 0.25), q3(x1, e, z1), q3(x0, e, z0)]      # deck edge beam
            lay.look(kind, look, cen[0], cen[1], a, np.array([*(t * s_), 0.0]), corners=False)
            lay.look(kind, look, cen[0], cen[1], a[::-1], np.array([*(-t * s_), 0.0]), corners=False)
            _strut(lay, kind, look, q2(x0, e), z0 + truss, q2(x1, e), z1 + truss, P, 0.12)      # top chord
            _strut(lay, kind, look, q2(x0, e), z0 + 1.05, q2(x1, e), z1 + 1.05, P, 0.06)       # handrail
            _strut(lay, kind, look, q2(x0, e), z0, q2(x0, e), z0 + truss, P, 0.09)              # post
            if k % 2 == 0:
                _strut(lay, kind, look, q2(x0, e), z0, q2(x1, e), z1 + truss, P, 0.07)          # diagonals, alternating
            else:
                _strut(lay, kind, look, q2(x0, e), z0 + truss, q2(x1, e), z1, P, 0.07)
            if k == n - 1:
                _strut(lay, kind, look, q2(x1, e), z1, q2(x1, e), z1 + truss, P, 0.09)
    hd = math.atan2(lft[1], lft[0])
    for s in (-1, 1):                                                # trestles: four legs splayed along the road, braced
        q = cen + lft * s * (span / 2 - 0.6)
        zq = zq_of(q)
        ztop = zs[0] - 0.25
        feet = [q + t * b * legs_out / 2 + lft * a * 0.9 for a in (-1, 1) for b in (-1, 1)]
        heads = [q + t * b * deck_w / 2 + lft * a * 0.6 for a in (-1, 1) for b in (-1, 1)]
        for f_, h_ in zip(feet, heads):
            _strut(lay, kind, look, f_, zq - 0.2, h_, ztop, P, 0.16)
        for a in (0, 2):                                             # X bracing and a mid rail on the two faces
            _strut(lay, kind, look, feet[a], zq + 0.3, heads[a + 1], ztop - 0.2, P, 0.09)
            _strut(lay, kind, look, feet[a + 1], zq + 0.3, heads[a], ztop - 0.2, P, 0.09)
            ma, mb = (feet[a] + heads[a]) / 2, (feet[a + 1] + heads[a + 1]) / 2
            _strut(lay, kind, look, ma, (zq + ztop) / 2, mb, (zq + ztop) / 2, P, 0.09)
        # the ramp down along the road from the bridge head: towards the approaching riders on the left bank, away
        # from them on the right (film 1218.6 s)
        dr = -t * s
        drop = ztop + 0.25 - zq
        rl = min(drop / 0.13, 28.0)
        r0, r1 = q + lft * s * 1.6, q + lft * s * 1.6 + dr * rl
        z0r, z1r = ztop + 0.25, zq_of(r1) + max(0.0, drop - rl * 0.13)
        lay.look(kind, look, cen[0], cen[1], [P(*(r0 - lft * 0.9), z0r), P(*(r0 + lft * 0.9), z0r), P(*(r1 + lft * 0.9), z1r),
                                              P(*(r1 - lft * 0.9), z1r)], _up(), corners=False)
        lay.look(kind, look, cen[0], cen[1], [P(*(r0 - lft * 0.9), z0r - 0.15), P(*(r1 - lft * 0.9), z1r - 0.15), P(*(r1 + lft * 0.9), z1r - 0.15),
                                              P(*(r0 + lft * 0.9), z0r - 0.15)], -_up(), corners=False)
        m = max(3, int(rl / 2.4))
        for b in (-1, 1):
            for j in range(m):
                pa, pb = r0 + (r1 - r0) * j / m + lft * b * 0.9, r0 + (r1 - r0) * (j + 1) / m + lft * b * 0.9
                za, zb_ = z0r + (z1r - z0r) * j / m, z0r + (z1r - z0r) * (j + 1) / m
                _strut(lay, kind, look, pa, za + 1.15, pb, zb_ + 1.15, P, 0.07)
                _strut(lay, kind, look, pa, za, pa, za + 1.15, P, 0.07)
                _strut(lay, kind, look, pa, za, pb, zb_ + 1.15, P, 0.05)
                if j in (m // 3, 2 * m // 3):                        # ramp trestle legs
                    _strut(lay, kind, look, pa, zq_of(pa) - 0.2, pa, za, P, 0.14)
        _abox(lay, kind, look, *(q + lft * s * 1.0), ztop, P, 2.4, deck_w, 0.25, hd)             # landing joining deck and ramp


def _flight(lay, kind, look, p0, u, z_top, P, zq_of, pitch_deg=36.0, w=1.2, z_end=None, rail=True, legs_every=3.2):
    """One straight open steel stair flight from p0 (2D, its top) running along unit u down at pitch_deg, to the
    ground (z_end None) or to the height z_end. Stringers, open treads, a bar balustrade each side, braced legs
    under it. Returns (end point, end height)."""
    p0, u = np.asarray(p0, float), np.asarray(u, float)
    v = np.array([-u[1], u[0]])
    tg = math.tan(math.radians(pitch_deg))
    run = 0.0
    while run < 30.0:                                                  # down until the line meets the end height
        z_here = z_top - run * tg
        tgt = (zq_of(p0 + u * run) + 0.05) if z_end is None else z_end
        if z_here <= tgt:
            break
        run += 0.1
    run = max(run, 0.6)
    p1, z1 = p0 + u * run, z_top - run * tg
    for b in (-1, 1):                                                  # stringers (deep channel)
        _strut(lay, kind, look, p0 + v * b * w / 2, z_top - 0.12, p1 + v * b * w / 2, z1 - 0.12, P, 0.22)
    n_tr = max(2, int(run / 0.27))
    for j in range(n_tr):                                              # open treads (top and underside)
        a, c = p0 + u * (run * j / n_tr), p0 + u * (run * j / n_tr + 0.24)
        z_ = z_top - (run * j / n_tr) * tg - 0.01
        q = [P(*(a - v * w / 2), z_), P(*(a + v * w / 2), z_), P(*(c + v * w / 2), z_), P(*(c - v * w / 2), z_)]
        lay.look(kind, look, a[0], a[1], q, _up(), corners=False)
        lay.look(kind, look, a[0], a[1], q[::-1], -_up(), corners=False)
    if rail:
        for b in (-1, 1):                                              # balustrade: posts, top and mid rails, bars
            e0, e1 = p0 + v * b * w / 2, p1 + v * b * w / 2
            _strut(lay, kind, look, e0, z_top + 1.0, e1, z1 + 1.0, P, 0.06)
            _strut(lay, kind, look, e0, z_top + 0.1, e1, z1 + 0.1, P, 0.05)
            nb = max(2, int(run / 0.3))
            for j in range(nb + 1):
                f = j / nb
                q = e0 + (e1 - e0) * f
                zz = z_top + (z1 - z_top) * f
                _strut(lay, kind, look, q, zz + 0.1, q, zz + 1.0, P, 0.07 if j % 5 == 0 else 0.03)
    nl = int(run / legs_every)
    for j in range(1, nl + 1):                                         # braced legs under the flight
        f = j / (nl + 1)
        q = p0 + u * run * f
        zz = z_top - run * f * tg - 0.2
        zg = zq_of(q)
        if zz - zg < 0.6:
            continue
        a, c = q - v * w / 2, q + v * w / 2
        _strut(lay, kind, look, a, zg - 0.2, a, zz, P, 0.12)
        _strut(lay, kind, look, c, zg - 0.2, c, zz, P, 0.12)
        _strut(lay, kind, look, a, zg + 0.2, c, zz - 0.1, P, 0.06)
        _strut(lay, kind, look, c, zg + 0.2, a, zz - 0.1, P, 0.06)
    return p1, z1


def stair_footbridge(lay, kind, c0, t, lft, half, zq_of, P, o, rows=None):
    """The Bungalow footbridge: a flat steel span with a solid fascia that carries the sponsor banner on both faces,
    on a four-legged X-braced trestle each side, with open steel stairs in line with the span (across the road, not
    along it): one straight flight down the bank on the left, and on the right a flight down to a landing and a
    second flight turning back beside it, on the side towards the approaching riders. Blue ahead-only signs on the
    road-side legs, facing the riders.
    SEEN (2023 onboard 1029.8-1031.2 s; photograph Geograph 8403065, D. Dixon, 8 Oct 2025, CC BY-SA 2.0): all the
    above, the dark grey steel, the black banner with MONSTER ENERGY twice in white and green, the bar balustrades.
    ESTIMATED: every dimension (photo scale from the deck: span between trestles about 12 m, landing about 3 m up)."""
    c0, t, lft = np.asarray(c0, float), np.asarray(t, float), np.asarray(lft, float)
    look, fas = o.get("look", "flashing_lead"), o.get("fascia", "trim_black")
    dw = float(o.get("deck_width_m", 1.5))
    tw = float(o.get("trestle_m", 1.2))
    sw = float(o.get("stair_width_m", 1.1))
    hd = math.atan2(lft[1], lft[0])
    be = {1: float(o.get("beyond_edge_l_m", o.get("beyond_edge_m", 2.0))),
          -1: float(o.get("beyond_edge_r_m", o.get("beyond_edge_m", 2.0)))}
    xe = {s: half + be[s] + tw for s in (1, -1)}                       # deck end (outer face of the trestle)
    # clearance over the highest point of the carriageway under the span (review: at least 5.5 m)
    zroad = max(zq_of(c0 + lft * x) for x in np.linspace(-half, half, 9))
    zd = zroad + float(o.get("clearance_m", 5.6))                      # deck underside
    ztop = zd + 0.3                                                    # walking surface
    mid = c0 + lft * (xe[1] - xe[-1]) / 2
    span = xe[1] + xe[-1]
    _abox(lay, kind, look, *mid, zd, P, span, dw, 0.3, hd)
    lay.look(kind, look, *mid, [P(*(mid + lft * span / 2 + t * dw / 2), zd), P(*(mid - lft * span / 2 + t * dw / 2), zd),
                                 P(*(mid - lft * span / 2 - t * dw / 2), zd), P(*(mid + lft * span / 2 - t * dw / 2), zd)],
             -_up(), corners=False)                                    # soffit, seen from the road
    zf0, zf1 = zd - 0.2, ztop + float(o.get("fascia_h_m", 1.15))
    banner = o.get("banner") or {}
    for s in (-1, 1):                                                  # fascia (the banner) on both faces
        out = t * s
        a, b = mid - lft * span / 2 + out * (dw / 2 + 0.02), mid + lft * span / 2 + out * (dw / 2 + 0.02)
        rect(lay, fas, mid, a, b, zf0, zf1, out, P, 0.0, kind)
        rect(lay, fas, mid, b - out * 0.04, a - out * 0.04, zf0, zf1, -out, P, 0.0, kind)
        _strut(lay, kind, look, a + out * 0.03, zf1 + 0.03, b + out * 0.03, zf1 + 0.03, P, 0.07)      # top rail
        if banner and brand_image(banner.get("image")):              # the banner's print as an image, the span's length
            along = lft * s
            brand(lay, mid, mid - along * span / 2 + out * (dw / 2 + 0.02), mid + along * span / 2 + out * (dw / 2 + 0.02),
                  zf0, zf1, out, P, banner["image"], 0.02, kind)
        elif banner:
            # our block letters for the banner's words (config/branding.yaml enabled: false)
            along = lft * s                                            # reading direction (viewer's right) on this face
            words, ink, sub, sub_ink = banner.get("text", "MONSTER"), banner.get("ink", "steel_white"), \
                banner.get("sub", "ENERGY"), banner.get("sub_ink", "lamp_green")
            h1, h2 = float(banner.get("h_m", 0.42)), float(banner.get("sub_h_m", 0.16))
            zc = (zf0 + zf1) / 2
            for f in banner.get("at", [-0.24, 0.24]):
                m_ = mid + lft * span * f + out * (dw / 2 + 0.02)
                wd = letters(lay, m_, m_, along, out, zc + 0.02, h1, words, ink, P, kind, 0.02)
                letters(lay, m_, m_, along, out, zc - h2 - 0.1, h2, sub, sub_ink, P, kind, 0.02)
                if banner.get("claw_ink"):                             # three green strokes before the word
                    for j in range(3):
                        q = m_ - along * (wd / 2 + 0.25 + j * 0.13)
                        rect(lay, banner["claw_ink"], m_, q - along * 0.04, q + along * 0.04, zc - 0.3, zc + h1 + 0.02, out, P, 0.02, kind)
    for s in (-1, 1):                                                  # trestles: four legs, X-braced across
        xc = s * (xe[s] - tw / 2)
        for a in (-1, 1):
            for b in (-1, 1):
                q = c0 + lft * (xc + a * tw / 2 * 0.85) + t * b * (dw / 2 - 0.08)
                _strut(lay, kind, look, q, zq_of(q) - 0.2, q, zd, P, 0.16)
        for b in (-1, 1):
            qa = c0 + lft * (xc - tw / 2 * 0.85) + t * b * (dw / 2 - 0.08)
            qb = c0 + lft * (xc + tw / 2 * 0.85) + t * b * (dw / 2 - 0.08)
            za, zb = zq_of(qa), zq_of(qb)
            zm = (max(za, zb) + zd) / 2
            for z0_, z1_ in ((max(za, zb) + 0.3, zm), (zm, zd - 0.1)):
                _strut(lay, kind, look, qa, z0_, qb, z1_, P, 0.07)
                _strut(lay, kind, look, qb, z0_, qa, z1_, P, 0.07)
            _strut(lay, kind, look, qa, zm, qb, zm, P, 0.07)
        sg = o.get("signs")
        if sg:                                                         # ahead-only sign on the road-side leg
            q = c0 + lft * (xc - s * tw / 2 * 0.85) - t * (dw / 2 + 0.1)
            zg = zq_of(q) + float(sg.get("z_m", 2.3))
            sz = float(sg.get("size_m", 0.6))
            rect(lay, "sign_blue", q, q + lft * sz / 2, q - lft * sz / 2, zg, zg + sz, -t, P, 0.0, kind)
            rect(lay, "steel_grey", q, q - lft * sz / 2 + t * 0.02, q + lft * sz / 2 + t * 0.02, zg, zg + sz, t, P, 0.0, kind)
            rect(lay, "steel_white", q, q + lft * 0.05, q - lft * 0.05, zg + 0.1, zg + 0.36, -t, P, 0.01, kind)
            hq = q - t * 0.01
            lay.look(kind, "steel_white", *q, [P(*(hq + lft * 0.17), zg + 0.36), P(*(hq - lft * 0.17), zg + 0.36), P(*hq, zg + 0.52)],
                     np.array([*(-t), 0.0]), corners=False)
    # stairs in line with the span, from each deck end outward
    for s, side in ((1, "L"), (-1, "R")):
        u = lft * s
        p, z = c0 + lft * s * xe[s], ztop
        flights = (o.get("stairs") or {}).get(side) or [{}]
        off = 0.0
        for fl in flights:
            if fl.get("back"):                                         # turn back beside the last flight
                u = -u
                off -= sw + 0.15
                p = p + (-t) * (sw + 0.15)
            zl = None
            if fl.get("landing_m") is not None:
                zl = zq_of(p + u * 6.0) + float(fl["landing_m"])
            p_end, z_end = _flight(lay, kind, look, p, u, z, P, zq_of, float(fl.get("pitch_deg", 36.0)), sw, zl)
            if zl is not None:                                         # the landing: platform, legs, rail round it
                L = sw + 0.2
                cen = p_end + u * L / 2 - t * (sw + 0.15) / 2
                Wt = 2 * sw + 0.15
                hd_l = math.atan2(u[1], u[0])
                _abox(lay, kind, look, *cen, z_end - 0.15, P, L, Wt, 0.15, hd_l)
                for a in (-1, 1):
                    for b in (-1, 1):
                        q = cen + u * a * (L / 2 - 0.08) + t * b * (Wt / 2 - 0.08)
                        _strut(lay, kind, look, q, zq_of(q) - 0.2, q, z_end - 0.15, P, 0.12)
                far = cen + u * L / 2
                for e0, e1 in ((far + t * Wt / 2, far - t * Wt / 2),
                               (cen - u * L / 2 + t * Wt / 2, far + t * Wt / 2),
                               (cen - u * L / 2 - t * Wt / 2, far - t * Wt / 2)):
                    _strut(lay, kind, look, e0, z_end + 1.0, e1, z_end + 1.0, P, 0.06)
                    nb = max(2, int(np.linalg.norm(e1 - e0) / 0.3))
                    for j in range(nb + 1):
                        q = e0 + (e1 - e0) * j / nb
                        _strut(lay, kind, look, q, z_end, q, z_end + 1.0, P, 0.03)
                p, z = p_end + u * 0.0, z_end
            else:
                p, z = p_end, z_end
        if rows is not None:
            rows.append((side, float(np.linalg.norm(p - c0)), z - zq_of(p)))
    return zd - zroad


def _strut(lay, kind, look, a, za, b, zb, P, w=0.12):
    """A square steel member from (a, za) to (b, zb): two crossed strips, each seen from both sides."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    ln = float(np.linalg.norm(d))
    n = np.array([-d[1], d[0]]) / ln if ln > 1e-6 else np.array([1.0, 0.0])
    m = d / ln if ln > 1e-6 else np.array([0.0, 1.0])
    for ax in (n, m if ln < 1e-6 or abs(zb - za) > 0.25 * ln else None):
        if ax is None:
            # a mostly level member: the second strip lies flat
            pts = [P(*a, za - w / 2), P(*b, zb - w / 2), P(*b, zb + w / 2), P(*a, za + w / 2)]
            lay.look(kind, look, a[0], a[1], pts, np.array([*n, 0.0]), corners=False)
            lay.look(kind, look, a[0], a[1], pts[::-1], np.array([*(-n), 0.0]), corners=False)
            continue
        pts = [P(*(a - ax * w / 2), za), P(*(a + ax * w / 2), za), P(*(b + ax * w / 2), zb), P(*(b - ax * w / 2), zb)]
        nn = np.array([-ax[1], ax[0]])
        lay.look(kind, look, a[0], a[1], pts, np.array([*nn, 0.0]), corners=False)
        lay.look(kind, look, a[0], a[1], pts[::-1], np.array([*(-nn), 0.0]), corners=False)


# ---------------------------------------------------------------------- shared geometry
def geom_of(lm, poly, surface):
    """Road-relative facts of a footprint (for model_only landmarks that skip the generic building)."""
    sc = lm.sc
    ext = np.asarray(shapely.orient_polygons(poly).exterior.coords)[:-1, :2]
    zg = surface(ext[:, 0], ext[:, 1])
    cx, cy = poly.centroid.x, poly.centroid.y
    i_, o_, _ = surface.station_offset(np.array([cx]), np.array([cy]))
    i_, o_ = int(i_[0]), float(o_[0])
    return dict(ext=ext, base=float(zg.min()) - 0.3, top_ground=float(zg.max()), cx=cx, cy=cy,
                road_dir=np.array([sc.te[i_], sc.tn[i_]]),
                to_road=-np.sign(o_ or 1.0) * np.array([sc.le[i_], sc.ln[i_]]), dist_road=abs(o_) - sc.half[i_])


def _balustrade(lay, c, p0, p1, out, z0, P, h=0.95, look="frame_white", pitch=0.3):
    """White balustrade along p0 -> p1 facing `out`: plinth rail, top rail and square balusters (both faces)."""
    ln = float(np.linalg.norm(p1 - p0))
    if ln < 0.3:
        return
    t = (p1 - p0) / ln
    for z_, h_ in ((z0, 0.12), (z0 + h - 0.12, 0.12)):
        rect(lay, look, c, p0, p1, z_, z_ + h_, out, P, 0.0)
        rect(lay, look, c, p1, p0, z_, z_ + h_, -out, P, 0.0)
    for k in range(int(ln // pitch) + 1):
        q = p0 + t * min(k * pitch + 0.1, ln - 0.05)
        rect(lay, look, c, q - t * 0.05, q + t * 0.05, z0 + 0.12, z0 + h - 0.12, out, P, 0.0)
        rect(lay, look, c, q + t * 0.05, q - t * 0.05, z0 + 0.12, z0 + h - 0.12, -out, P, 0.0)


def _panel_rail(lay, c, p0, p1, out, z0, P, h=1.0, frame="lead_grey", panel="metal_grey", every=1.5):
    """Balcony railing of infill panels (glass or sheet, both faces) between slim posts under a slim top rail, along
    p0 -> p1 facing `out` (the Joey Dunlop Foundation's balcony in 2023)."""
    ln = float(np.linalg.norm(p1 - p0))
    if ln < 0.3:
        return
    t = (p1 - p0) / ln
    n = max(1, int(round(ln / every)))
    rect(lay, panel, c, p0, p1, z0 + 0.08, z0 + h - 0.08, out, P, 0.0)
    rect(lay, panel, c, p1, p0, z0 + 0.08, z0 + h - 0.08, -out, P, 0.0)
    for a_, b_, o_ in ((p0, p1, out), (p1, p0, -out)):
        rect(lay, frame, c, a_, b_, z0 + h - 0.06, z0 + h, o_, P, 0.03)
    for k in range(n + 1):
        q = p0 + t * min(max(ln * k / n, 0.03), ln - 0.03)
        rect(lay, frame, c, q - t * 0.03, q + t * 0.03, z0, z0 + h, out, P, 0.035)
        rect(lay, frame, c, q + t * 0.03, q - t * 0.03, z0, z0 + h, -out, P, 0.035)


def wings(lm, it, poly, st, lay, surface, P):
    """A pub of gabled wings along one front (Creg-ny-Baa, 13 Dec; docs/model-makeovers.md "Creg-ny-Baa rebuilt"):
    the front is the footprint edge facing `front_bearing_deg`; `wings` cut it into ranges by fractions measured from the
    end the rider reaches first, each a rectangle `depth_m` back with its own eaves and roof (`ridge: across` turns a
    gable to the front, `along` runs the ridge along it), windows in columns, a plinth, lettering on a gable (`sign`).
    `bay` adds a projecting ground-floor bay with a balustrade on its flat roof, `colonnade` a single-storey loggia on
    square piers with a balustraded flat roof, `chimneys` stacks at given spots, `benches` picnic benches in front.
    What the wings do not cover of the footprint is a single-storey flat-roofed back range."""
    o = it.get("model_opts") or {}
    g = geom_of(lm, poly, surface)
    c = (g["cx"], g["cy"])
    zb, zg = g["base"], g["top_ground"]
    wall = o.get("wall", st.get("wall", "render_cream"))
    roof = o.get("roof", st.get("roof", "slate_grey"))
    frame = o.get("frame", "frame_white")
    wstyle = o.get("window_style", "sash_white")
    plinth = o.get("plinth", "trim_black")
    fb = math.radians(float(o.get("front_bearing_deg", 0.0)))
    want = np.array([math.sin(fb), math.cos(fb)])
    edges = facade_edges(g, 2.0)
    a, b, ln, out, facing, t = max(edges, key=lambda e: float(np.dot(e[3], want)) * min(e[2], 30.0))
    ka = int(surface.station_offset(np.array([a[0]]), np.array([a[1]]))[0][0])
    kb = int(surface.station_offset(np.array([b[0]]), np.array([b[1]]))[0][0])
    if lm.sc.st[ka] > lm.sc.st[kb]:                              # fractions run from the end reached first
        a, b, t = b, a, -t
    hd = math.atan2(t[1], t[0])
    D = float(o.get("depth_m", 12.0))

    def at(f, back=0.0):
        return a + t * ln * float(f) - out * back

    taken = []
    for wg in o.get("wings", []):
        f0, f1 = wg["along"]
        sb = float(wg.get("set_back_m", 0.0))                    # front wall this far behind the footprint's front
        d = float(wg.get("depth_m", D)) - sb
        p0, p1 = at(f0, sb), at(f1, sb)
        w = float(np.linalg.norm(p1 - p0))
        ze = zg + float(wg.get("eave_m", 5.6))
        rect_ = [p0, p1, p1 - out * d, p0 - out * d]
        taken.append(shapely.Polygon(rect_))
        if sb > 0:                                               # the strip in front stays open (a veranda, a balcony)
            taken.append(shapely.Polygon([at(f0), at(f1), p1, p0]))
        _prism(lay, KIND, wg.get("look", wall), rect_, zb, ze, P, top=False)
        pitch = math.radians(float(wg.get("pitch_deg", 40.0)))
        if wg.get("ridge", "across") == "across":
            mid = (p0 + p1) / 2
            rise = w / 2 * math.tan(pitch)
            gable_roof(lay, wg.get("roof", roof), c, mid, mid - out * d, w / 2 + 0.25, ze, rise * (w / 2 + 0.25) / (w / 2), P,
                       ends_look=None)
            for p_, s_ in ((mid, 1.0), (mid - out * d, -1.0)):   # gable ends in the wall look, flush with the walls
                lay.look(KIND, wg.get("look", wall), c[0], c[1], [P(*(p_ - t * w / 2), ze), P(*(p_ + t * w / 2), ze), P(*p_, ze + rise)][::int(s_)],
                         np.array([*(out * s_), 0.0]), corners=False)
            if wg.get("coped"):                                  # a raised coped gable (the downhill wing)
                for s_ in (-1, 1):
                    e_ = mid + t * s_ * (w / 2 + 0.05) + out * 0.05
                    lay.look(KIND, wg.get("coping", "sill_stone"), c[0], c[1],
                             [P(*e_, ze - 0.05), P(*(e_ + out * 0.0), ze + 0.25), P(*(mid + out * 0.05), ze + rise + 0.3), P(*(mid + out * 0.05), ze + rise)][::(1 if s_ > 0 else -1)],
                             np.array([*out, 0.0]), corners=False)
            top_ridge = ze + rise
            ridge = (mid, mid - out * d)
            ridge_z = ze + rise * (w / 2 + 0.25) / (w / 2)
            if wg.get("barge"):                                  # dark bargeboards up both raking edges of the gable
                for s_ in (-1, 1):
                    e_ = mid + t * s_ * (w / 2 + 0.25) + out * 0.06
                    _strut(lay, KIND, wg["barge"], e_, ze - 0.05, mid + out * 0.06, ze + rise * (w / 2 + 0.25) / (w / 2) - 0.05, P,
                           w=0.22)
        else:
            rise = d / 2 * math.tan(pitch)
            gable_roof(lay, wg.get("roof", roof), c, p0 - out * d / 2, p1 - out * d / 2, d / 2 + 0.3, ze, rise * (d / 2 + 0.3) / (d / 2), P,
                       ends_look=wg.get("look", wall))
            top_ridge = ze + rise
            ridge = (p0 - out * d / 2, p1 - out * d / 2)
            ridge_z = ze + rise * (d / 2 + 0.3) / (d / 2)
        if wg.get("ridge_look"):                                 # a ridge of tiles in another colour (orange clay)
            r0_, r1_ = ridge
            rl_ = float(np.linalg.norm(r1_ - r0_))
            rm_ = (r0_ + r1_) / 2
            _abox(lay, "Roofs", wg["ridge_look"], rm_[0], rm_[1], ridge_z - 0.04, P, rl_, 0.26, 0.14,
                  math.atan2(*(r1_ - r0_)[::-1]))
        for dm in wg.get("dormers", []) or []:                   # wall dormers rising through the eave (ridge: along)
            q0 = at(f0 + (f1 - f0) * float(dm["at"]), sb)
            wd, z_lo, z_hi = float(dm.get("w", 1.9)), zg + float(dm.get("from_m", 3.0)), zg + float(dm.get("to_m", 5.6))
            dep = (z_hi - ze) / max(math.tan(pitch), 0.2) + 0.3
            l0, r0 = q0 - t * wd / 2, q0 + t * wd / 2
            l1, r1 = l0 - out * dep, r0 - out * dep
            rect(lay, dm.get("look", wg.get("look", wall)), c, l0, r0, z_lo, z_hi, out, P, 0.0)
            for p_, q_ in ((l1, l0), (r0, r1)):
                tt = (q_ - p_) / np.linalg.norm(q_ - p_)
                rect(lay, dm.get("look", wg.get("look", wall)), c, p_, q_, ze - 0.1, z_hi, np.array([tt[1], -tt[0]]), P, 0.0)
            drise = (wd / 2 + 0.2) * math.tan(math.radians(float(dm.get("pitch_deg", 45.0))))
            gable_roof(lay, wg.get("roof", roof), c, q0 + out * 0.3, q0 - out * dep, wd / 2 + 0.2, z_hi, drise, P, ends_look=None)
            lay.look(KIND, dm.get("look", wg.get("look", wall)), c[0], c[1],
                     [P(*(l0 + out * 0.01), z_hi), P(*(r0 + out * 0.01), z_hi), P(*(q0 + out * 0.01), z_hi + drise * wd / 2 / (wd / 2 + 0.2))],
                     np.array([*out, 0.0]), corners=False)
            if dm.get("barge"):
                for s_ in (-1, 1):
                    _strut(lay, KIND, dm["barge"], q0 + t * s_ * (wd / 2 + 0.2) + out * 0.32, z_hi - 0.05, q0 + out * 0.32,
                           z_hi + drise - 0.05, P, w=0.16)
            gw = float(dm.get("glass_w", wd - 0.5))
            window(lay, c, q0, t, out, z_lo + 0.05, gw, z_hi - z_lo - 0.35, P, dm.get("frame", frame), sill=False,
                   style=dm.get("window_style", wstyle))
        rect(lay, plinth, c, p0, p1, zb, zg + 0.45, out, P, 0.02)
        # windows: columns on the front, storeys high; on the outer side faces (first wing: its start; last: its end)
        storeys = int(wg.get("storeys", 2))
        sh = float(wg.get("storey_h", 2.8))
        for op in wg.get("openings", []) or []:                  # openings set one by one (replace the columns)
            q_ = p0 + (p1 - p0) * float(op["at"])
            z_ = zg + float(op.get("z", 0.85))
            ow, oh = float(op.get("w", 1.0)), float(op.get("h", 1.3))
            if op.get("door"):
                door(lay, c, q_, t, out, z_, P, op.get("look", "trim_black"), op.get("frame", frame), w=ow, h=oh, fanlight=False)
            elif op.get("arched"):                               # round-headed: h is the straight part, the arch adds w/2
                lancet(lay, c, q_, t, out, z_, ow, oh, P, surround=op.get("surround", "chimney_brick"),
                       glass=op.get("glass", "window"), round_head=True, bars=op.get("bars"))
            else:
                window(lay, c, q_, t, out, z_, ow, oh, P, op.get("frame", frame), style=op.get("style", wstyle),
                       sill=op.get("sill", True))
        cols = wg.get("cols")
        if wg.get("openings") is not None:
            cols = []
        if cols is None:
            n_ = max(1, int((w - 0.8) // 2.4))
            cols = [(k_ + 0.5) / n_ for k_ in range(n_)]
        for s_ in range(storeys):
            z0 = zg + 0.85 + s_ * sh
            for f_ in cols:
                if s_ == 0 and wg.get("door_at") is not None and abs(f_ - float(wg["door_at"])) < 0.05:
                    door(lay, c, p0 + (p1 - p0) * f_, t, out, zg, P, wg.get("door_look", "trim_black"), frame, fanlight=False)
                    continue
                window(lay, c, p0 + (p1 - p0) * f_, t, out, z0, float(wg.get("window_w", 1.0)), 1.35 if s_ == 0 else 1.25, P, frame,
                       style=wstyle)
        for side_, end_ in (("side_start", p0), ("side_end", p1)):
            sc_ = wg.get(side_)
            if not sc_:
                continue
            n_ = -t if side_ == "side_start" else t
            tt_ = out if side_ == "side_start" else -out
            rect(lay, plinth, c, end_, end_ - out * d, zb, zg + 0.45, n_, P, 0.02)
            for s_ in range(storeys):
                for bk in sc_:
                    q = end_ - out * float(bk)
                    window(lay, c, q, tt_, n_, zg + 0.85 + s_ * sh, 1.0, 1.3, P, frame, style=wstyle)
        sg = wg.get("sign")
        if sg and brand_image(sg.get("image")):                     # the gable's name as an image (config/branding.yaml)
            h_ = w * float(sg["image_w_share"]) / _brand_aspect(sg["image"]) if sg.get("image_w_share") else float(sg.get("image_h", 1.75))
            # `at`: the sign's centre as a share of the wing's front from its start (default the middle; 14 Dec, Co-op)
            brand_at(lay, c, p0 + (p1 - p0) * float(sg.get("at", 0.5)), t, out, zg + float(sg.get("image_z", 5.3)), h_, sg["image"], P,
                     max_w=w - 0.4, off=0.07)
        elif sg:
            mid = (p0 + p1) / 2
            rows = sg.get("rows", [])
            zt = zg + float(sg.get("z", ze - zg + 0.4))
            for i_, r_ in enumerate(rows):
                hh = min(float((sg.get("h") or [0.5, 0.4])[min(i_, len(sg.get("h") or [0.5, 0.4]) - 1)]), (w - 0.6) / max(len(r_) * 0.8, 1))
                ink = (sg.get("inks") or [sg.get("ink", "trim_black")])
                arc_ = (sg.get("arch") or [0.0])
                letters(lay, c, mid, t, out, zt, hh, r_, ink[min(i_, len(ink) - 1)], P, off=0.07,
                        arch=float(arc_[min(i_, len(arc_) - 1)]))
                zt -= hh + 0.25
        for side_, end_ in (("sign_start", p0), ("sign_end", p1)):
            # a branding image on the wing's end wall (14 Dec, Co-op Food, Crosby: the clover on the end facing the riders
            # coming): {image, image_z, image_h, at (share of the depth from the front, default 0.5)}
            se = wg.get(side_)
            if not se or not brand_image(se.get("image")):
                continue
            n_ = -t if side_ == "sign_start" else t
            tr_ = np.array([-n_[1], n_[0]])                      # the viewer's right, facing that end
            brand_at(lay, c, end_ - out * d * float(se.get("at", 0.5)), tr_, n_, zg + float(se.get("image_z", 2.5)),
                     float(se.get("image_h", 1.5)), se["image"], P, max_w=d - 0.6, off=0.07)
        for ch_ in wg.get("chimneys", []) or []:
            xy = at(f0 + (f1 - f0) * float(ch_.get("at", 0.5)), float(ch_.get("back_m", 0.5)))
            chimney(lay, c, xy, ze, top_ridge + float(ch_.get("above_m", 0.9)), P, hd, ch_.get("look", "chimney_render"),
                    int(ch_.get("pots", 2)), size=tuple(ch_.get("size", [0.8, 1.0])))
    # projecting ground-floor bay with a balustraded flat roof
    for by in ([o["bay"]] if isinstance(o.get("bay"), dict) else o.get("bay") or []):
        m_ = at(float(by["at"]))
        w_, dep, h_ = float(by.get("w", 3.6)), float(by.get("depth", 1.4)), float(by.get("h", 3.2))
        q = m_ + out * dep / 2
        _abox(lay, KIND, by.get("look", wall), q[0], q[1], zb, P, w_, dep, zg + h_ - zb, hd)
        rect(lay, plinth, c, m_ - t * w_ / 2 + out * dep, m_ + t * w_ / 2 + out * dep, zb, zg + 0.45, out, P, 0.02)
        for f_ in by.get("windows", [-0.27, 0.0, 0.27]):
            window(lay, c, m_ + t * w_ * float(f_) + out * dep, t, out, zg + 0.9, float(by.get("window_w", 0.85)),
                   float(by.get("window_h", 1.4)), P, by.get("frame", frame), style=by.get("window_style", wstyle), sill=False)
        cn = by.get("canopy")
        if cn:                                                   # a slate lean-to canopy over the bay, no balustrade
            cw, cp = w_ + 2 * float(cn.get("over_m", 0.25)), dep + float(cn.get("over_m", 0.25))
            z_lo, z_hi = zg + h_, zg + h_ + float(cn.get("rise_m", 0.6))
            e0, e1 = m_ - t * cw / 2 + out * cp, m_ + t * cw / 2 + out * cp
            w0, w1 = m_ - t * cw / 2, m_ + t * cw / 2
            lay.look("Roofs", cn.get("look", roof), c[0], c[1], [P(*e0, z_lo), P(*e1, z_lo), P(*w1, z_hi), P(*w0, z_hi)],
                     np.array([*out, 1.5]), corners=True)
            for a_, b_, s_ in ((w0, e0, -1), (e1, w1, 1)):      # the canopy's triangular cheeks
                lay.look(KIND, by.get("look", wall), c[0], c[1], [P(*a_, z_lo), P(*b_, z_lo), P(*a_, z_hi)][::(1 if s_ < 0 else -1)],
                         np.array([*(t * s_), 0.0]), corners=False)
            rect(lay, cn.get("fascia", "trim_black"), c, e0, e1, z_lo - 0.18, z_lo, out, P, 0.01)
            continue
        _abox(lay, KIND, "trim_black", q[0], q[1], zg + h_ - 0.3, P, w_ + 0.1, dep + 0.1, 0.3, hd)       # dark fascia
        e0, e1 = m_ - t * w_ / 2 + out * (dep - 0.1), m_ + t * w_ / 2 + out * (dep - 0.1)
        _balustrade(lay, c, e0, e1, out, zg + h_, P)
        for e_, s_ in ((m_ - t * (w_ / 2 - 0.1), -1), (m_ + t * (w_ / 2 - 0.1), 1)):
            _balustrade(lay, c, e_, e_ + out * (dep - 0.1), t * s_, zg + h_, P)
    # single-storey colonnade (loggia) with a balustraded flat roof
    col = o.get("colonnade")
    if col:
        f0, f1 = col["along"]
        p0, p1 = at(f0), at(f1)
        dep, h_ = float(col.get("depth", 2.6)), float(col.get("h", 3.1))
        w_ = float(np.linalg.norm(p1 - p0))
        q = (p0 + p1) / 2 + out * dep / 2
        _abox(lay, KIND, col.get("look", wall), q[0], q[1], zg + h_ - 0.4, P, w_, dep, 0.4, hd)
        lay.look(KIND, col.get("look", wall), q[0], q[1], [P(*(p0 + out * dep), zg + h_ - 0.4), P(*(p1 + out * dep), zg + h_ - 0.4), P(*p1, zg + h_ - 0.4), P(*p0, zg + h_ - 0.4)],
                 np.array([0, 0, -1.0]), corners=False)            # soffit
        n_p = max(2, int(round(w_ / float(col.get("pier_m", 3.2)))) + 1)
        for k_ in range(n_p):
            pq = p0 + (p1 - p0) * (k_ / (n_p - 1)) + out * (dep - 0.3)
            _abox(lay, KIND, col.get("pier", "frame_white"), pq[0], pq[1], zb, P, 0.45, 0.45, zg + h_ - 0.4 - zb, hd, top=False)
        _balustrade(lay, c, p0 + out * (dep - 0.1), p1 + out * (dep - 0.1), out, zg + h_, P)
        for e_, s_ in ((p0, -1), (p1, 1)):
            _balustrade(lay, c, e_ + t * -s_ * 0.1, e_ + t * -s_ * 0.1 + out * (dep - 0.1), t * s_, zg + h_, P)
        for f_ in col.get("doors", []):
            door(lay, c, p0 + (p1 - p0) * float(f_), t, out, zg, P, col.get("door_look", "trim_black"), frame, fanlight=False)
    # first-floor balcony over a ground-floor veranda (the Joey Dunlop Foundation, 14 Dec): a deck `depth` deep from the
    # footprint's front, carried on posts at its outer edge, a railing round it, a fascia board along its front edge
    # with a branding panel on it (config/branding.yaml), and the deck's underside as the veranda ceiling
    bl = o.get("balcony")
    if bl:
        f0, f1 = bl["along"]
        dep, zd = float(bl.get("depth", 2.0)), zg + float(bl.get("deck_m", 3.0))
        e0, e1 = at(f0) + out * float(bl.get("out_m", 0.0)), at(f1) + out * float(bl.get("out_m", 0.0))
        w0, w1 = e0 - out * dep, e1 - out * dep
        w_ = float(np.linalg.norm(e1 - e0))
        fh = float(bl.get("fascia_h", 0.5))
        q = (e0 + e1) / 2 - out * dep / 2
        _abox(lay, KIND, bl.get("deck_look", "concrete"), q[0], q[1], zd - fh, P, w_, dep, fh, hd)
        rect(lay, bl.get("fascia_look", "trim_black"), c, e0, e1, zd - fh, zd, out, P, 0.01)
        for e_, s_ in ((e0, -1), (e1, 1)):                      # the fascia's ends
            rect(lay, bl.get("fascia_look", "trim_black"), c, e_ - out * dep, e_, zd - fh, zd, t * s_, P, 0.01)
        sg = bl.get("sign")
        if sg and brand_image(sg.get("image")):
            m_ = at(f0 + (f1 - f0) * float(sg.get("at", 0.5))) + out * float(bl.get("out_m", 0.0))
            tr = np.array([-out[1], out[0]])                     # the viewer's right, facing the front (t may run either way)
            brand_at(lay, c, m_, tr, out, zd - fh + float(sg.get("inset_m", 0.04)), fh - 2 * float(sg.get("inset_m", 0.04)),
                     sg["image"], P, max_w=float(sg.get("max_w", w_ - 0.4)), off=0.03)
        n_p = max(2, int(round(w_ / float(bl.get("post_m", 3.0)))) + 1)
        for k_ in range(n_p):
            pq = e0 + (e1 - e0) * (k_ / (n_p - 1)) - out * 0.15 - t * (0.1 if k_ == n_p - 1 else -0.1 if k_ == 0 else 0.0)
            _abox(lay, KIND, bl.get("post_look", "frame_white"), pq[0], pq[1], zb, P, 0.16, 0.16, zd - fh - zb, hd, top=False)
        rl = bl.get("rail_look", "frame_white")
        rh = float(bl.get("rail_h", 1.0))
        runs = [(e0 - out * 0.05, e1 - out * 0.05, out)]
        for e_, s_ in ((e0, -1), (e1, 1)):
            if s_ < 0 and bl.get("rail_start", True) or s_ > 0 and bl.get("rail_end", True):
                runs.append((e_ - out * 0.05, e_ - out * dep, t * s_))
        for r0_, r1_, n_ in runs:
            if bl.get("rail_style") == "panels":                 # infill panels between slim posts, a slim top rail
                _panel_rail(lay, c, r0_, r1_, n_, zd, P, h=rh, frame=rl, panel=bl.get("panel_look", "metal_grey"),
                            every=float(bl.get("panel_m", 1.5)))
            else:
                _balustrade(lay, c, r0_, r1_, n_, zd, P, h=rh, look=rl, pitch=float(bl.get("rail_pitch", 0.3)))
        for op in bl.get("ground", []) or []:                   # doors and windows on the wall under the veranda
            q_ = w0 + (w1 - w0) * float(op["at"])
            if op.get("door"):
                door(lay, c, q_, t, out, zg, P, op.get("look", "trim_black"), op.get("frame", frame), w=float(op.get("w", 1.0)),
                     h=float(op.get("h", 2.1)), fanlight=False)
            else:
                window(lay, c, q_, t, out, zg + float(op.get("z", 0.8)), float(op.get("w", 1.2)), float(op.get("h", 1.4)), P,
                       op.get("frame", frame), style=op.get("style", wstyle))
    # a range behind the mapped footprint (seen on an aerial, not mapped): `rear: {depth_m, along, eave_m, pitch_deg}`,
    # a plain box under a roof whose ridge runs along the front
    rr = o.get("rear")
    if rr:
        f0, f1 = rr.get("along", [0.0, 1.0])
        q0, q1 = at(f0, D), at(f1, D)
        dr = float(rr.get("depth_m", 6.0))
        ze_r = zg + float(rr.get("eave_m", 3.5))
        _prism(lay, KIND, rr.get("look", wall), [q0, q1, q1 - out * dr, q0 - out * dr], zb, ze_r, P, top=False)
        rise_r = dr / 2 * math.tan(math.radians(float(rr.get("pitch_deg", 35.0))))
        gable_roof(lay, rr.get("roof", roof), c, q0 - out * dr / 2, q1 - out * dr / 2, dr / 2 + 0.3, ze_r,
                   rise_r * (dr / 2 + 0.3) / (dr / 2), P, ends_look=rr.get("look", wall))
    # the rest of the footprint: a single-storey flat-roofed back range
    if taken:
        rest = poly.difference(shapely.unary_union(taken).buffer(0.05))
        for part in getattr(rest, "geoms", [rest]):
            if part.is_empty or part.area < 6.0:
                continue
            r_ = part.minimum_rotated_rectangle
            pts = np.asarray(r_.exterior.coords)[:-1, :2]
            _prism(lay, KIND, o.get("back_look", wall), list(pts), zb, zg + float(o.get("back_h", 3.3)), P)
    nb = int(o.get("benches", 0))
    for k_ in range(nb):
        q = at((k_ + 0.5) / nb) + out * float(o.get("bench_out_m", 4.5))
        kk, oo, _ = surface.station_offset(np.array([q[0]]), np.array([q[1]]))
        if abs(float(oo[0])) - lm.sc.half[int(kk[0])] < 1.5:
            continue
        bench(lay, c, q, hd, float(surface(q[0], q[1])[0]), P)
    return 1


MODELS = {"chapel": chapel, "mountain_station": mountain_station, "castellated": castellated, "church": church, "inn": inn, "cottage": inn, "shelter": shelter, "glazed_hut": glazed_hut, "grandstand": grandstand, "station": station,
          "forecourt": forecourt, "wings": wings}

# The Quarterbridge pub has its own builder (three parts: main block, canted-bay wing, rear), pipeline/quarterbridge.py
from quarterbridge import quarterbridge  # noqa: E402  (imports the parts above)
MODELS["quarterbridge"] = quarterbridge


def _blocks(*a):
    """Pubs drawn as blocks in a footprint frame (pipeline/landmark_pubs.py; 14 Dec, docs/landmarks/)."""
    import landmark_pubs
    return landmark_pubs.blocks(*a)


MODELS["blocks"] = _blocks


def _outline(*a):
    """A building on its own map outline with a designed front, curved fronts included (pipeline/landmark_fronts.py;
    15 Dec, Ramsey Town Hall, docs/landmarks/parliament-square.md)."""
    import landmark_fronts
    return landmark_fronts.outline(*a)


MODELS["outline"] = _outline
