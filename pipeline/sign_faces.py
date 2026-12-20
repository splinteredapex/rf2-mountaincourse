"""UK road sign faces (TSRGD 2016 designs), drawn by our own code into one texture atlas.

Nothing is copied: no Crown sign artwork files, no game or map art. Each face is drawn from the
shapes the regulations describe (red-bordered triangles, red-ringed roundels, the octagon, the
inverted triangle, white-on-black chevrons, white place-name and street-name plates) with simple
geometry and an open-licence font (Inter, SIL OFL 1.1; Liberation Sans or DejaVu Sans as fallbacks),
which stands in for the Transport typeface. Symbols are simplified to read at driving distance.

    faces = Faces(px_per_m=256)
    key = faces.add("warn", symbol="bend_right", size_m=0.9)
    ...
    faces.pack(); faces.save(folder)        # sign_atlas.png (RGBA) + sign_atlas_preview.png
    u0, v0, u1, v1 = faces.uv(key)          # OBJ v up, image row 0 at the top

Shapes and their backs: every face also has a grey back of the same outline (the same alpha at the
same UVs), so a sign seen from behind shows a plain galvanised plate of the right shape.
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# BS 381C / TSRGD colours as they look in daylight (retroreflective white is never paper white)
RED = (200, 16, 46)
BLUE = (0, 94, 184)
GREEN = (0, 112, 60)
YELLOW = (255, 209, 0)
BLACK = (20, 20, 22)
WHITE = (240, 240, 236)
GREY = (138, 141, 143)       # back of a sign plate, galvanised posts
AMBER = (255, 160, 0)

SS = 2                       # supersampling for anti-aliased edges

FONT_DIRS = [Path(__file__).resolve().parents[1] / "assets/fonts", Path("/usr/share/fonts/opentype/inter"),
             Path("/usr/share/fonts/truetype/liberation"), Path("/usr/share/fonts/truetype/dejavu"),
             Path("C:/Windows/Fonts")]
HEAVY = ["Inter-Bold.otf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf"]       # Transport Heavy
MEDIUM = ["Inter-SemiBold.otf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf"]  # Transport Medium
ITALIC = ["Inter-SemiBoldItalic.otf", "LiberationSans-BoldItalic.ttf", "DejaVuSans-BoldOblique.ttf", "arialbi.ttf"]
SERIF = ["LiberationSerif-Regular.ttf", "DejaVuSerif.ttf", "georgia.ttf", "times.ttf"]       # parish welcome signs


def font(names, px):
    for d in FONT_DIRS:
        for n in names:
            p = d / n
            if p.exists():
                return ImageFont.truetype(str(p), max(6, int(px)))
    return ImageFont.load_default(size=max(6, int(px)))


def font_name(names):
    for d in FONT_DIRS:
        for n in names:
            if (d / n).exists():
                return n
    return "PIL default"


def cap_px(names, size_px):
    """Height of a capital letter in pixels for a font size, so text can be sized by x-height."""
    f = font(names, size_px)
    b = f.getbbox("H")
    return b[3] - b[1]


def text_width_m(text, x_height_m, names=HEAVY):
    """Width of a line of text in metres at a given x-height (x-height = height of a lower-case x)."""
    ref = 400
    f = font(names, ref)
    xb = f.getbbox("x")
    xh = xb[3] - xb[1]
    w = f.getlength(text)
    return w / xh * x_height_m


# ---------------------------------------------------------------------------- geometry helpers
def rounded(points, r, n=6):
    """Polygon with its corners rounded by radius r (px)."""
    P = np.asarray(points, float)
    out = []
    for k in range(len(P)):
        a, b, c = P[k - 1], P[k], P[(k + 1) % len(P)]
        u, v = (a - b), (c - b)
        u /= np.linalg.norm(u)
        v /= np.linalg.norm(v)
        ang = math.acos(np.clip(u @ v, -1, 1))
        d = r / math.tan(ang / 2)
        p0, p1 = b + u * d, b + v * d
        bis = (u + v) / np.linalg.norm(u + v)
        centre = b + bis * (r / math.sin(ang / 2))
        a0 = math.atan2(*(p0 - centre)[::-1])
        a1 = math.atan2(*(p1 - centre)[::-1])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for t in np.linspace(0, 1, n):
            ang_ = a0 + da * t
            out.append((centre[0] + r * math.cos(ang_), centre[1] + r * math.sin(ang_)))
    return out


def inset(points, d):
    """Polygon shrunk towards its centroid so every edge moves in by d (convex, regular-ish shapes)."""
    P = np.asarray(points, float)
    c = P.mean(0)
    def cr(a, b):
        return a[0] * b[1] - a[1] * b[0]
    r_in = min(abs(cr(P[(k + 1) % len(P)] - P[k], c - P[k])) / np.linalg.norm(P[(k + 1) % len(P)] - P[k])
               for k in range(len(P)))
    s = (r_in - d) / r_in
    return [tuple(c + (p - c) * s) for p in P]


def thick(draw, pts, w, fill=BLACK, caps=True):
    """A band w wide along pts; caps: round ends (False = cut square, as the UK bend symbols)."""
    draw.line([tuple(p) for p in pts], fill=fill, width=int(w), joint="curve")
    for p in ((pts[0], pts[-1]) if caps else ()):
        draw.ellipse([p[0] - w / 2.05, p[1] - w / 2.05, p[0] + w / 2.05, p[1] + w / 2.05], fill=fill)


def arrowhead(draw, tip, direction, size, fill=BLACK):
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    n = np.array([-d[1], d[0]])
    tip = np.asarray(tip, float)
    draw.polygon([tuple(tip), tuple(tip - d * size + n * size * 0.7), tuple(tip - d * size - n * size * 0.7)], fill=fill)


def centred_text(draw, text, cx, cy, names, cap_h_px, fill, max_w=None):
    """Text centred on (cx, cy) with capitals cap_h_px high, squeezed to max_w if given."""
    size = cap_h_px / max(cap_px(names, 200) / 200, 1e-6)
    f = font(names, size)
    w = f.getlength(text)
    if max_w and w > max_w:
        f = font(names, size * max_w / w)
        w = f.getlength(text)
    hb = f.getbbox("H")
    draw.text((cx - w / 2, cy - (hb[1] + hb[3]) / 2), text, font=f, fill=fill)


def text_width_px(draw, text, names, cap_h_px):
    """Width in pixels of a line drawn by centred_text at the same capital height (no squeeze)."""
    return font(names, cap_h_px / max(cap_px(names, 200) / 200, 1e-6)).getlength(text)


# ---------------------------------------------------------------------------- symbols
# Drawn into the white field of a warning triangle: (draw, cx, cy, s) where s is the symbol's height
# in pixels and (cx, cy) its centre. Thick black strokes, as the regulations' symbols are.
def _bend(draw, cx, cy, s, right):
    w = s * 0.17
    sg = 1 if right else -1
    pts = [(cx - sg * s * 0.12, cy + s * 0.5)]
    for t in np.linspace(0, 1, 14):           # straight up then curving over to the side
        a = t * math.pi / 2
        pts.append((cx - sg * s * 0.12 + sg * s * 0.3 * (1 - math.cos(a)), cy + s * 0.05 - s * 0.3 * math.sin(a)))
    thick(draw, pts, w)
    tip = (cx - sg * s * 0.12 + sg * s * 0.52, cy - s * 0.25)
    arrowhead(draw, tip, (sg, 0), s * 0.22)


def _double_bend(draw, cx, cy, s, first_right):
    w = s * 0.17
    sg = 1 if first_right else -1
    pts = [(cx - sg * s * 0.05 + sg * s * 0.22 * math.sin(math.pi * 2 * t) * (t > 0.15), cy + s * 0.5 - s * 0.82 * t)
           for t in np.linspace(0, 1, 40)]
    thick(draw, pts[:-4], w)
    d = np.array(pts[-1]) - np.array(pts[-5])
    arrowhead(draw, np.array(pts[-1]) + d / np.linalg.norm(d) * s * 0.06, d, s * 0.2)


# The UK bend symbols (T-075, Chris's drive of 0.39.1, 18 Dec 2026: "Windy road sign before Greeba doesn't accurately
# match the highway code variant"). The glyphs above are the continental style: a wavy line ending in an arrowhead. The
# UK designs (TSRGD 2016 Schedule 2, diagrams 512 bend and 513 double bend; the Highway Code's "Warning signs" page)
# have NO arrowhead: one thick black band of constant width, cut square at both ends, straight up from the foot of the
# symbol, then for 513 a short, tight S-step sideways and straight up again to the top (a stepped line, not a wave);
# for 512 a quarter-turn to the side, the band ending square. SEEN on the Island: the Greeba sign, 8,930 L (video_car2022
# 569.9-570.2 s, zoomed: double bend first to the LEFT, stepped, no arrowhead, on a yellow backing board), and the
# Mountain double bend 50,044 L (video_2023 1037.4 s: stepped, no arrowhead, with a distance plate). Our own drawing to
# the published design (Crown copyright, Open Government Licence v3.0; docs/signs.md). ESTIMATED: the exact
# proportions (from the published diagram and the zoomed frames, not measured on the drawing sheet).
def _bend_uk(draw, cx, cy, s, right):
    w = s * 0.19
    sg = 1 if right else -1
    x0 = cx - sg * s * 0.14
    r = s * 0.30
    pts = [(x0, cy + s * 0.5), (x0, cy - s * 0.02)]
    for t in np.linspace(0, 1, 16)[1:]:               # a quarter turn to the side, radius r
        a = t * math.pi / 2
        pts.append((x0 + sg * r * (1 - math.cos(a)), cy - s * 0.02 - r * math.sin(a)))
    pts.append((pts[-1][0] + sg * s * 0.14, pts[-1][1]))
    thick(draw, pts, w, caps=False)


def _double_bend_uk(draw, cx, cy, s, first_right):
    w = s * 0.19
    sg = 1 if first_right else -1
    dx = s * 0.17                                     # half the sideways step
    y_lo, y_hi = cy + s * 0.12, cy - s * 0.12         # the step from y_lo up to y_hi
    pts = [(cx - sg * dx, cy + s * 0.5), (cx - sg * dx, y_lo)]
    for t in np.linspace(0, 1, 18)[1:]:               # a tight S: smooth step across, as drawn in diagram 513
        u = (1 - math.cos(math.pi * t)) / 2
        pts.append((cx - sg * dx + sg * 2 * dx * u, y_lo - (y_lo - y_hi) * t))
    pts.append((cx + sg * dx, cy - s * 0.5))
    thick(draw, pts, w, caps=False)


def _crossroads(draw, cx, cy, s):
    thick(draw, [(cx, cy + s * 0.5), (cx, cy - s * 0.5)], s * 0.2)
    thick(draw, [(cx - s * 0.38, cy - s * 0.02), (cx + s * 0.38, cy - s * 0.02)], s * 0.13)


def _side_road(draw, cx, cy, s, right):
    sg = 1 if right else -1
    thick(draw, [(cx, cy + s * 0.5), (cx, cy - s * 0.5)], s * 0.2)
    thick(draw, [(cx, cy - s * 0.02), (cx + sg * s * 0.4, cy - s * 0.02)], s * 0.13)


def _staggered(draw, cx, cy, s, left_first):
    sg = -1 if left_first else 1
    thick(draw, [(cx, cy + s * 0.5), (cx, cy - s * 0.5)], s * 0.2)
    thick(draw, [(cx, cy + s * 0.15), (cx + sg * s * 0.38, cy + s * 0.15)], s * 0.12)
    thick(draw, [(cx, cy - s * 0.2), (cx - sg * s * 0.38, cy - s * 0.2)], s * 0.12)


def _t_junction(draw, cx, cy, s):
    thick(draw, [(cx, cy + s * 0.5), (cx, cy - s * 0.25)], s * 0.2)
    thick(draw, [(cx - s * 0.42, cy - s * 0.28), (cx + s * 0.42, cy - s * 0.28)], s * 0.17)


def _roundabout(draw, cx, cy, s):
    r = s * 0.3
    w = s * 0.11
    for k in range(3):
        a0 = math.radians(90 + k * 120 + 20)
        pts = [(cx + r * math.cos(a0 - t), cy - r * math.sin(a0 - t)) for t in np.linspace(0, math.radians(75), 10)]
        thick(draw, pts, w)
        d = np.array(pts[-1]) - np.array(pts[-2])
        arrowhead(draw, np.array(pts[-1]) + d / np.linalg.norm(d) * s * 0.1, d, s * 0.14)


def _signals(draw, cx, cy, s):
    w, h = s * 0.36, s * 0.95
    draw.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=w * 0.25, fill=BLACK)
    for k, col in enumerate((RED, AMBER, GREEN)):
        y = cy - h / 2 + h * (k + 0.5) / 3
        r = w * 0.32
        draw.ellipse([cx - r, y - r, cx + r, y + r], fill=col)


def _person(draw, x, y, s, stride=1.0, fill=BLACK):
    """A walking figure, feet at (x, y), s tall."""
    w = s * 0.13
    hd = s * 0.1
    draw.ellipse([x - hd, y - s, x + hd, y - s + 2 * hd], fill=fill)
    hip = (x, y - s * 0.45)
    neck = (x + s * 0.02, y - s * 0.78)
    thick(draw, [neck, hip], w * 1.3, fill)
    thick(draw, [hip, (x - s * 0.2 * stride, y)], w, fill)
    thick(draw, [hip, (x + s * 0.18 * stride, y - s * 0.02)], w, fill)
    thick(draw, [(neck[0], neck[1] + s * 0.05), (x - s * 0.18, y - s * 0.5)], w * 0.85, fill)
    thick(draw, [(neck[0], neck[1] + s * 0.05), (x + s * 0.2, y - s * 0.52)], w * 0.85, fill)


def _pedestrians(draw, cx, cy, s):
    for k in range(4):                         # the crossing stripes under the figure
        draw.rectangle([cx - s * 0.42 + k * s * 0.24, cy + s * 0.38, cx - s * 0.3 + k * s * 0.24, cy + s * 0.5], fill=BLACK)
    _person(draw, cx, cy + s * 0.33, s * 0.8)


def _children(draw, cx, cy, s):
    _person(draw, cx - s * 0.18, cy + s * 0.5, s * 0.92)
    _person(draw, cx + s * 0.2, cy + s * 0.5, s * 0.72)


def _uneven(draw, cx, cy, s):
    top = [(cx - s * 0.48 + s * 0.96 * t, cy + s * 0.12 - s * 0.26 * math.sin(t * math.pi * 2) ** 2 * (t < 0.5)
            - s * 0.26 * math.sin(t * math.pi * 2) ** 2 * (t >= 0.5)) for t in np.linspace(0, 1, 60)]
    draw.polygon(top + [(cx + s * 0.48, cy + s * 0.35), (cx - s * 0.48, cy + s * 0.35)], fill=BLACK)


def _hump_bridge(draw, cx, cy, s):
    pts = [(cx - s * 0.48 + s * 0.96 * t, cy + s * 0.25 - s * 0.35 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 30)]
    poly = pts + [(cx + s * 0.48, cy + s * 0.4), (cx - s * 0.48, cy + s * 0.4)]
    draw.polygon(poly, fill=BLACK)


def _slippery(draw, cx, cy, s):
    # a car from behind-left and two skid lines
    draw.rounded_rectangle([cx - s * 0.3, cy - s * 0.4, cx + s * 0.3, cy - s * 0.05], radius=s * 0.08, fill=BLACK)
    draw.rectangle([cx - s * 0.22, cy - s * 0.48, cx + s * 0.2, cy - s * 0.3], fill=BLACK)
    for sg in (-1, 1):
        pts = [(cx + sg * s * 0.18 + s * 0.12 * math.sin(t * 7), cy + s * 0.05 + s * 0.45 * t) for t in np.linspace(0, 1, 20)]
        thick(draw, pts, s * 0.07)


def _narrows(draw, cx, cy, s, side="both"):
    w = s * 0.12
    l_in = 0.3 if side in ("both", "left") else 0.0
    r_in = 0.3 if side in ("both", "right") else 0.0
    thick(draw, [(cx - s * 0.32, cy + s * 0.5), (cx - s * 0.32, cy + s * 0.1), (cx - s * 0.32 + s * l_in * 0.6, cy - s * 0.15),
                 (cx - s * 0.32 + s * l_in * 0.6, cy - s * 0.5)], w)
    thick(draw, [(cx + s * 0.32, cy + s * 0.5), (cx + s * 0.32, cy + s * 0.1), (cx + s * 0.32 - s * r_in * 0.6, cy - s * 0.15),
                 (cx + s * 0.32 - s * r_in * 0.6, cy - s * 0.5)], w)


def _tram(draw, cx, cy, s):
    draw.rounded_rectangle([cx - s * 0.42, cy - s * 0.25, cx + s * 0.42, cy + s * 0.28], radius=s * 0.05, fill=BLACK)
    for k in range(4):
        x0 = cx - s * 0.36 + k * s * 0.19
        draw.rectangle([x0, cy - s * 0.18, x0 + s * 0.13, cy - s * 0.02], fill=WHITE)
    thick(draw, [(cx, cy - s * 0.25), (cx - s * 0.12, cy - s * 0.45)], s * 0.05)
    thick(draw, [(cx - s * 0.12, cy - s * 0.45), (cx + s * 0.12, cy - s * 0.45)], s * 0.05)
    draw.rectangle([cx - s * 0.48, cy + s * 0.36, cx + s * 0.48, cy + s * 0.42], fill=BLACK)


def _steep_down(draw, cx, cy, s, pct="10%"):
    draw.polygon([(cx - s * 0.45, cy - s * 0.25), (cx + s * 0.45, cy + s * 0.35), (cx - s * 0.45, cy + s * 0.35)], fill=BLACK)
    centred_text(draw, pct, cx + s * 0.12, cy - s * 0.15, HEAVY, s * 0.22, BLACK)


def _exclaim(draw, cx, cy, s):
    draw.polygon([(cx - s * 0.08, cy - s * 0.45), (cx + s * 0.08, cy - s * 0.45), (cx + s * 0.04, cy + s * 0.18),
                  (cx - s * 0.04, cy + s * 0.18)], fill=BLACK)
    r = s * 0.08
    draw.ellipse([cx - r, cy + s * 0.32 - r, cx + r, cy + s * 0.32 + r], fill=BLACK)


def _two_way(draw, cx, cy, s):
    for sg in (-1, 1):
        x = cx + sg * s * 0.15
        thick(draw, [(x, cy + s * 0.45), (x, cy - s * 0.3)][::sg], s * 0.1)
        arrowhead(draw, (x, cy - sg * s * 0.48), (0, -sg), s * 0.18)


SYMBOLS = {
    "bend_left": lambda d, x, y, s: _bend(d, x, y, s, False),
    "bend_right": lambda d, x, y, s: _bend(d, x, y, s, True),
    "double_bend_left": lambda d, x, y, s: _double_bend(d, x, y, s, False),
    "double_bend_right": lambda d, x, y, s: _double_bend(d, x, y, s, True),
    "crossroads": _crossroads,
    "side_road_left": lambda d, x, y, s: _side_road(d, x, y, s, False),
    "side_road_right": lambda d, x, y, s: _side_road(d, x, y, s, True),
    "staggered_left": lambda d, x, y, s: _staggered(d, x, y, s, True),
    "staggered_right": lambda d, x, y, s: _staggered(d, x, y, s, False),
    "t_junction": _t_junction,
    "roundabout": _roundabout,
    "signals": _signals,
    "pedestrians": _pedestrians,
    "children": _children,
    "uneven": _uneven,
    "hump_bridge": _hump_bridge,
    "slippery": _slippery,
    "narrows": _narrows,
    "tram": _tram,
    "steep_down": _steep_down,
    "danger": _exclaim,
    "two_way": _two_way,
}
# TSRGD 2016 Schedule 2 diagram numbers, for the sign log
DIAGRAM = {"bend_left": "512", "bend_right": "512", "double_bend_left": "513", "double_bend_right": "513",
           "crossroads": "504.1", "side_road_left": "506.1", "side_road_right": "506.1", "staggered_left": "507",
           "staggered_right": "507", "t_junction": "505.1", "roundabout": "510", "signals": "543",
           "pedestrians": "544", "children": "545", "uneven": "556", "hump_bridge": "528", "slippery": "557",
           "narrows": "516", "tram": "773", "steep_down": "523.1", "danger": "562", "two_way": "521",
           "speed": "670", "national": "671", "give_way": "602", "stop": "601.1", "no_overtaking": "632",
           "mini_roundabout": "611.1", "keep_left": "610", "chevron": "515.2", "bus_stop": "970",
           "place": "2402.1", "street": "street nameplate", "direction": "2101 (flag type)",
           "direction_map": "2105 (map type)", "parish_welcome": "parish welcome (not TSRGD)", "direction_stack": "2104 (stack type)", "plate": "plate",
           "corner_board": "TT course board", "mile_board": "TT course mile marker"}


# ---------------------------------------------------------------------------- faces
def _tri_points(W, H, up=True):
    pts = [(W / 2, 0), (W, H), (0, H)] if up else [(0, 0), (W, 0), (W / 2, H)]
    return pts


UK_GLYPHS = {"bend_left": lambda d, x, y, s: _bend_uk(d, x, y, s, False),
             "bend_right": lambda d, x, y, s: _bend_uk(d, x, y, s, True),
             "double_bend_left": lambda d, x, y, s: _double_bend_uk(d, x, y, s, False),
             "double_bend_right": lambda d, x, y, s: _double_bend_uk(d, x, y, s, True)}


def draw_warning(img, symbol, glyph="", **kw):
    """A warning triangle with its symbol. glyph "uk": the UK bend symbols (512 / 513, no arrowhead; config signs.yaml
    warning_glyphs); "" = as 0.39.1."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    outer = rounded(_tri_points(W, H), W * 0.045)
    d.polygon(outer, fill=RED + (255,))
    d.polygon(rounded(inset(_tri_points(W, H), H * 0.125), W * 0.02), fill=WHITE + (255,))
    s = H * 0.42
    ((UK_GLYPHS.get(symbol) if glyph == "uk" else None) or SYMBOLS[symbol])(d, W / 2, H * 0.64, s)


def draw_give_way(img, **kw):
    W, H = img.size
    d = ImageDraw.Draw(img)
    d.polygon(rounded(_tri_points(W, H, False), W * 0.045), fill=RED + (255,))
    d.polygon(rounded(inset(_tri_points(W, H, False), H * 0.125), W * 0.02), fill=WHITE + (255,))
    centred_text(d, "GIVE", W / 2, H * 0.2, HEAVY, H * 0.095, BLACK)
    centred_text(d, "WAY", W / 2, H * 0.36, HEAVY, H * 0.095, BLACK)


def _octagon(W, H):
    a = [math.radians(22.5 + 45 * k) for k in range(8)]
    return [(W / 2 + W / 2 * math.cos(t) / math.cos(math.radians(22.5)), H / 2 + H / 2 * math.sin(t) / math.cos(math.radians(22.5)))
            for t in a]


def draw_stop(img, **kw):
    W, H = img.size
    d = ImageDraw.Draw(img)
    d.polygon(_octagon(W, H), fill=WHITE + (255,))
    d.polygon(inset(_octagon(W, H), W * 0.03), fill=RED + (255,))
    centred_text(d, "STOP", W / 2, H / 2, HEAVY, H * 0.22, WHITE, max_w=W * 0.74)


def draw_roundel(img, ring=RED, field=WHITE, ring_w=0.1):
    W, H = img.size
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, W - 1, H - 1], fill=ring + (255,))
    k = W * ring_w
    d.ellipse([k, k, W - 1 - k, H - 1 - k], fill=field + (255,))
    return d


def draw_speed(img, mph=30, **kw):
    W, H = img.size
    d = draw_roundel(img)
    centred_text(d, str(int(mph)), W / 2, H / 2, HEAVY, H * 0.42, BLACK, max_w=W * 0.68)


def draw_national(img, **kw):
    W, H = img.size
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, W - 1, H - 1], fill=BLACK + (255,))
    k = W * 0.035
    d.ellipse([k, k, W - 1 - k, H - 1 - k], fill=WHITE + (255,))
    band = Image.new("L", img.size, 0)
    bd = ImageDraw.Draw(band)
    w = W * 0.17
    bd.polygon([(W * 0.22 - w / 2, H * 0.92), (W * 0.22 + w / 2, H * 0.92), (W * 0.78 + w / 2, H * 0.08), (W * 0.78 - w / 2, H * 0.08)], fill=255)
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([k, k, W - 1 - k, H - 1 - k], fill=255)
    m = Image.fromarray(np.minimum(np.asarray(band), np.asarray(disc)))
    img.paste(Image.new("RGBA", img.size, BLACK + (255,)), (0, 0), m)


def draw_no_overtaking(img, **kw):
    W, H = img.size
    d = draw_roundel(img)
    for x, col in ((W * 0.33, RED), (W * 0.67, BLACK)):
        d.rounded_rectangle([x - W * 0.12, H * 0.38, x + W * 0.12, H * 0.62], radius=W * 0.04, fill=col)
        d.rectangle([x - W * 0.08, H * 0.3, x + W * 0.08, H * 0.42], fill=col)
        for sg in (-1, 1):
            d.rectangle([x + sg * W * 0.09 - W * 0.025, H * 0.6, x + sg * W * 0.09 + W * 0.025, H * 0.68], fill=col)


def draw_blue_disc(img, kind="mini_roundabout", **kw):
    W, H = img.size
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, W - 1, H - 1], fill=WHITE + (255,))
    k = W * 0.025
    d.ellipse([k, k, W - 1 - k, H - 1 - k], fill=BLUE + (255,))
    cx, cy, s = W / 2, H / 2, H * 0.9
    if kind == "mini_roundabout":
        r = s * 0.24
        for j in range(3):
            a0 = math.radians(90 + j * 120 + 15)
            pts = [(cx + r * math.cos(a0 + t), cy - r * math.sin(a0 + t)) for t in np.linspace(0, math.radians(80), 10)]
            thick(d, pts, s * 0.08, WHITE)
            dd = np.array(pts[-1]) - np.array(pts[-2])
            arrowhead(d, np.array(pts[-1]) + dd / np.linalg.norm(dd) * s * 0.08, dd, s * 0.11, WHITE)
    elif kind == "turn_right":   # diagram 606: a white arrow pointing right (Kate's Cottage, 2023 onboard 1127.1 s)
        thick(d, [(cx - s * 0.3, cy), (cx + s * 0.08, cy)], s * 0.11, WHITE)
        arrowhead(d, (cx + s * 0.32, cy), (1, 0), s * 0.2, WHITE)
    elif kind == "turn_left":    # diagram 606 reversed (T-075: 41,045 R, the 2023 onboard 864.1 s: arrow left, "One way")
        thick(d, [(cx + s * 0.3, cy), (cx - s * 0.08, cy)], s * 0.11, WHITE)
        arrowhead(d, (cx - s * 0.32, cy), (-1, 0), s * 0.2, WHITE)
    else:   # keep left: a white arrow pointing down and to the left
        a, b = (cx + s * 0.2, cy - s * 0.2), (cx - s * 0.12, cy + s * 0.12)
        thick(d, [a, b], s * 0.1, WHITE)
        arrowhead(d, (cx - s * 0.25, cy + s * 0.25), (-1, 1), s * 0.18, WHITE)


def draw_backed_disc(img, disc="turn_right", plate="One way", **kw):
    """A blue mandatory disc over a white text plate, both on a yellow backing board (Kate's Cottage, the 2023 onboard
    1127.1 s: the turn-right disc and its "One way" plate on one yellow board). Built from draw_blue_disc and draw_plate."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    rr = min(W, H) * 0.05
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=rr, fill=YELLOW + (255,))
    m = int(W * 0.1)
    dd = W - 2 * m
    sub = Image.new("RGBA", (dd, dd), (0, 0, 0, 0))
    draw_blue_disc(sub, disc)
    img.alpha_composite(sub, (m, m))
    ph = int(H * 0.17)
    if plate and ph > 4:
        pw = int(W * 0.7)
        sub = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        draw_plate(sub, (plate,), x_px=ph * 0.42)
        img.alpha_composite(sub, ((W - pw) // 2, H - m // 2 - ph - int(H * 0.03)))


def draw_cover(img, colour="white", label=True, **kw):
    """A race-period sign covered outside the TT fortnight (T-075; config signs.yaml race_period_signs): the 2022 open-roads
    film (video_car2022, April 2022) shows the Mountain's one-way-system signs bagged in white (Guthrie's 2437.6 s, the
    Bungalow 2793.0 s, 39,445 R 2263.8 s) or sheeted in black with a white label (40,211 / 40,216 2306.3 s, 41,045 R
    2354.7 s). A plain sheet with soft folds; black ones carry a small white label. Our own drawing; ESTIMATED: the folds."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    base = np.array((226, 226, 222) if colour == "white" else (34, 34, 36), float)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=min(W, H) * 0.08, fill=tuple(int(v) for v in base) + (255,))
    for k in range(5):                                   # a few vertical folds, a shade darker
        x = W * (0.12 + 0.19 * k)
        sh = tuple(int(v * 0.86) for v in base) + (255,)
        d.line([(x, H * 0.06), (x + W * 0.04, H * 0.94)], fill=sh, width=max(1, int(W * 0.03)))
    d.rectangle([0, H * 0.9, W - 1, H - 1], fill=tuple(int(v * 0.8) for v in base) + (255,))    # gathered at the foot
    if label and colour != "white":
        d.rectangle([W * 0.3, H * 0.32, W * 0.7, H * 0.48], fill=(236, 236, 232, 255))


def draw_chevron(img, right=True, colour="black", n=3, **kw):
    W, H = img.size
    d = ImageDraw.Draw(img)
    # black: white chevrons on black, white edge; black_yellow: the same with a yellow border (the 2023 film's Mountain
    # and Glen Helen boards, 14 Dec reverse check); yellow: black chevrons on yellow; else red
    bg, fg = {"black": (BLACK, WHITE), "black_yellow": (BLACK, WHITE), "yellow": (YELLOW, BLACK)}.get(colour, (RED, WHITE))
    d.rectangle([0, 0, W, H], fill=bg + (255,))
    k = H * 0.04
    if colour == "black_yellow":
        k = H * 0.08
        d.rectangle([0, 0, W, H], outline=YELLOW, width=max(1, int(k)))
    else:
        d.rectangle([k, k, W - k, H - k], outline=fg, width=max(1, int(k * 0.6)))
    cw = (W - 2 * k) / n
    sg = 1 if right else -1
    for j in range(n):
        x0 = k + j * cw
        cx = x0 + cw / 2
        a = cw * 0.28
        pts = [(cx - sg * a, H * 0.12), (cx + sg * a * 0.9, H * 0.5), (cx - sg * a, H * 0.88)]
        thick(d, pts, cw * 0.24, fg)


def draw_plate(img, lines=("",), bg=WHITE, fg=BLACK, border=True, names=HEAVY, x_px=None, italic_last=False,
               band=None, band_frac=0.0, foot=None, foot_frac=0.0, **kw):
    """Rectangular plate with centred lines of text (place names, street names, distances). band: a colour
    band across the top (band_frac of the height), the text below it: the TT course boards' 2024 layout."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    rr = min(W, H) * 0.06
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=rr, fill=(fg if border else bg) + (255,))
    b = max(2, min(W, H) * 0.035) if border else 0
    if border:
        d.rounded_rectangle([b, b, W - 1 - b, H - 1 - b], radius=max(1, rr - b), fill=bg + (255,))
    top = 0.0
    if band and band_frac > 0:
        top = H * float(band_frac)
        d.rectangle([b, b, W - 1 - b, top], fill=tuple(band) + (255,))
        d.line([b, top, W - 1 - b, top], fill=fg + (255,), width=max(1, int(b * 0.6)))
    bot = H
    if foot and foot_frac > 0:
        bot = H * (1 - float(foot_frac))
        d.rectangle([b, bot, W - 1 - b, H - 1 - b], fill=tuple(foot) + (255,))
    Ht = bot - top
    n = len(lines)
    for j, t in enumerate(lines):
        small = italic_last and j == n - 1 and n > 1
        cap = (x_px or Ht / (2.2 * n)) * 1.4 * (0.75 if small else 1.0)
        cy = top + Ht * (j + 0.5) / n
        centred_text(d, t, W / 2, cy, ITALIC if small else names, cap, fg, max_w=W * 0.9)


def draw_direction(img, text="", ref="", right=True, x_px=40, style="white", **kw):
    """Flag-type direction sign, pointed end towards the turn. style white (local and non-primary routes): white,
    black border and text, a route number in brackets (the road leads to that route). style green (primary route,
    the colour the Manx onboard films show at most A-road junctions; data/direction_sign_audit.csv): green, white
    border and text, the route number in yellow."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    tip = H * 0.45
    b = H * 0.05
    tb = b * math.hypot(tip, H / 2) / (H / 2)          # the border measured along the point's axis

    def flag(e):
        pts = [(e, e), (W - tip, e), (W - e * tb / b, H / 2), (W - tip, H - e), (e, H - e)]
        return pts if right else [(W - x, y) for x, y in pts]
    green = style == "green"
    d.polygon(flag(0), fill=(WHITE if green else BLACK) + (255,))
    d.polygon(flag(b), fill=(GREEN if green else WHITE) + (255,))
    cx = (W - tip) / 2 if right else tip + (W - tip) / 2
    if green and ref:
        label, rlab = f"{text}  ", f"({ref})"
        wt = text_width_px(d, label, HEAVY, x_px * 1.4)
        wr = text_width_px(d, rlab, HEAVY, x_px * 1.4)
        x0 = cx - (wt + wr) / 2
        centred_text(d, label, x0 + wt / 2, H / 2, HEAVY, x_px * 1.4, WHITE, max_w=(W - tip) * 0.9)
        centred_text(d, rlab, x0 + wt + wr / 2, H / 2, HEAVY, x_px * 1.4, YELLOW, max_w=(W - tip) * 0.9)
        return
    label = f"{text}  ({ref})" if ref else text
    centred_text(d, label, cx, H / 2, HEAVY, x_px * 1.4, WHITE if green else BLACK, max_w=(W - tip) * 0.9)


def parse_map_spec(spec):
    """A map-type advance direction sign (TSRGD diagram 2105-style; data/direction_sign_audit.csv style green_map):
    `ahead=plane:Castletown;The South|A5 / left=Douglas / right=Peel|A1 / symbol=double_roundabout`. Each arm:
    lines split by `;`, a route number after `|` (drawn yellow in brackets), `plane:` for the airport symbol.
    symbol: roundabout, double_roundabout or mini_roundabout (else a plain crossroads), or mini_roundabout_y: a
    three-armed Y about a mini-roundabout (Braddan, 2,456 m), its arms to the left and upper right, the route numbers
    on their own line under the names, no brackets (Google Street View May 2017). `hospital:` before an arm's names
    draws the hospital H square and a red A&E panel; `x=0.095` sets the sign's x-height in metres."""
    out = {"symbol": "roundabout"}
    for part in spec.split(" / "):
        k, _, v = part.partition("=")
        k, v = k.strip(), v.strip()
        if k == "symbol":
            out["symbol"] = v
            continue
        if k == "x":                                 # x-height of this sign in metres (signs.audit_rules), not drawn
            out["x"] = float(v)
            continue
        txt, _, ref = v.partition("|")
        plane = txt.startswith("plane:")
        hosp = txt.startswith("hospital:")
        out[k] = dict(lines=[s.strip() for s in txt.removeprefix("plane:").removeprefix("hospital:").split(";") if s.strip()],
                      ref=ref.strip(), plane=plane)
        if hosp:                                     # hospital H square and a red A&E panel above the names
            out[k]["hospital"] = True
    return out


def map_sign_layout(spec, measure=None):
    """Sizes and positions of a map-type sign in x-height units (x = 1): returns (w, h, parts). measure(text) is the
    text width in x-heights (text_width_m at x = 1). Capitals 1.4 x, lines 2.2 x apart, the map 7 x square."""
    measure = measure or (lambda t: text_width_m(t, 1.0))
    s = parse_map_spec(spec)
    m, lh = 1.2, 2.2
    if s["symbol"] == "mini_roundabout_y":
        # Braddan (Street View 2017): about square, the names in the top corners, the Y in the lower half
        wl = max([measure(t) for t in (s.get("left") or {}).get("lines", [])] + [0.0])
        wr = max([measure(t) for t in (s.get("right") or {}).get("lines", [])] + [3.6 if (s.get("right") or {}).get("hospital") else 0.0])
        w = max(15.5, wl + wr + 2 * m + 4.0)
        return w, round(w * 0.88, 2), dict(spec=s, m=m, lh=lh, mapw=0.0, wa=0.0, wl=wl, wr=wr, ha=0.0)
    mapw = 10.0 if s["symbol"] == "double_roundabout" else 7.0

    def block_w(a):
        if not a:
            return 0.0
        w = max(measure(t) for t in a["lines"]) if a["lines"] else 0.0
        if a["ref"]:
            w = max(w, measure(a["lines"][-1] + f"  ({a['ref']})")) if a["lines"] else measure(f"({a['ref']})")
        return w + (2.4 if a["plane"] else 0.0)

    def block_h(a):
        return lh * max(1, len(a["lines"])) if a else 0.0
    wa, wl, wr = block_w(s.get("ahead")), block_w(s.get("left")), block_w(s.get("right"))
    w = max(wa + 2 * m, wl + wr + mapw + 2 * m + 1.6)
    ha = block_h(s.get("ahead"))
    h = m + ha + 0.4 + mapw + m * 0.6
    return w, h, dict(spec=s, m=m, lh=lh, mapw=mapw, wa=wa, wl=wl, wr=wr, ha=ha)


def _plane(d, cx, cy, s, fill):
    """Airport symbol (a plane seen from above, nose up), s = its height in pixels."""
    d.polygon([(cx - s * 0.06, cy - s * 0.5), (cx + s * 0.06, cy - s * 0.5), (cx + s * 0.07, cy - s * 0.1),
               (cx + s * 0.5, cy + s * 0.12), (cx + s * 0.5, cy + s * 0.22), (cx + s * 0.07, cy + s * 0.08),
               (cx + s * 0.06, cy + s * 0.34), (cx + s * 0.2, cy + s * 0.45), (cx + s * 0.2, cy + s * 0.5),
               (cx - s * 0.2, cy + s * 0.5), (cx - s * 0.2, cy + s * 0.45), (cx - s * 0.06, cy + s * 0.34),
               (cx - s * 0.07, cy + s * 0.08), (cx - s * 0.5, cy + s * 0.22), (cx - s * 0.5, cy + s * 0.12),
               (cx - s * 0.07, cy - s * 0.1)], fill=fill)


def draw_direction_map(img, text="", x_px=40, **kw):
    """Map-type advance direction sign on a primary route: green, white border, white map and names, route numbers
    yellow in brackets (TSRGD 2016 schedule 13; seen at Quarterbridge in the 2023 onboard and a Geograph photo).
    Layout from map_sign_layout: the ahead destinations on top, the junction map beneath with the left and right
    destinations beside their arms."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    w_x, h_x, L = map_sign_layout(text)
    u = min(W / w_x, H / h_x)                        # pixels per x-height (the face is sized from the same layout)
    b = max(2, u * 0.35)
    d.rectangle([0, 0, W - 1, H - 1], fill=WHITE + (255,))
    d.rectangle([b, b, W - 1 - b, H - 1 - b], fill=GREEN + (255,))
    s, m, lh, mapw = L["spec"], L["m"], L["lh"], L["mapw"]
    cap = 1.4 * u
    if s.get("symbol") == "mini_roundabout_y":
        _map_y(d, W, H, u, s)
        return

    def block(a, x0, y0, align):
        """Lines of one destination from (x0, y0) top; align 'l', 'r' or 'c' about x0."""
        if not a:
            return
        lines = a["lines"] or [""]
        for k, t in enumerate(lines):
            label = t + (f"  ({a['ref']})" if a["ref"] and k == len(lines) - 1 else "")
            tw = text_width_px(d, label, HEAVY, cap)
            pw = 2.4 * u if a["plane"] and k == 0 else 0.0
            x_left = {"l": x0, "r": x0 - tw - pw, "c": x0 - (tw + pw) / 2}[align]
            cy = y0 + (k + 0.5) * lh * u
            if pw:
                _plane(d, x_left + 1.0 * u, cy, 1.9 * u, WHITE)
            main = t
            mw = text_width_px(d, main + ("  " if a["ref"] and k == len(lines) - 1 else ""), HEAVY, cap)
            centred_text(d, main, x_left + pw + text_width_px(d, main, HEAVY, cap) / 2, cy, HEAVY, cap, WHITE)
            if a["ref"] and k == len(lines) - 1:
                rl = f"({a['ref']})"
                centred_text(d, rl, x_left + pw + mw + text_width_px(d, rl, HEAVY, cap) / 2, cy, HEAVY, cap, YELLOW)
    # the map: stem from the bottom edge, the junction symbol, arms left, right and ahead with arrowheads
    cx = (m + L["wl"] + 0.8 + mapw / 2) * u
    if not s.get("left"):
        cx = W / 2
    top_map = (m + L["ha"] + 0.4) * u
    cy = top_map + mapw * 0.55 * u
    arm = 0.9 * u
    r = mapw * 0.16 * u
    sym = s.get("symbol", "roundabout")
    if sym == "double_roundabout":
        r = 1.1 * u
        rings = [(cx - r * 1.2, cy), (cx + r * 1.2, cy)]        # the driver enters the left ring, ahead leaves the right
    else:
        rings = [(cx, cy)]
        if sym == "mini_roundabout":
            r *= 0.6
    xs_in, xs_ahead = rings[0][0], rings[-1][0]
    d.rectangle([xs_in - arm / 2, cy, xs_in + arm / 2, H - b], fill=WHITE)              # stem (from the driver)
    if s.get("ahead"):
        d.rectangle([xs_ahead - arm / 2, top_map + 1.2 * u, xs_ahead + arm / 2, cy], fill=WHITE)
        arrowhead(d, (xs_ahead, top_map), (0, -1), 1.3 * u, WHITE)
    xl, xr = cx - mapw / 2 * u, cx + mapw / 2 * u
    if s.get("left"):
        d.rectangle([xl + 1.2 * u, cy - arm / 2, rings[0][0], cy + arm / 2], fill=WHITE)
        arrowhead(d, (xl, cy), (-1, 0), 1.3 * u, WHITE)
    if s.get("right"):
        d.rectangle([rings[-1][0], cy - arm / 2, xr - 1.2 * u, cy + arm / 2], fill=WHITE)
        arrowhead(d, (xr, cy), (1, 0), 1.3 * u, WHITE)
    if sym in ("roundabout", "double_roundabout", "mini_roundabout"):
        for (x, y) in rings:
            d.ellipse([x - r - arm / 2, y - r - arm / 2, x + r + arm / 2, y + r + arm / 2], fill=WHITE)
            d.ellipse([x - r + arm / 2, y - r + arm / 2, x + r - arm / 2, y + r - arm / 2],
                      fill=(WHITE if sym == "mini_roundabout" else GREEN) + (255,))
    # names beside their arms (below the arm), the ahead names on top, centred over the ahead arm
    xa = min(max(cx, (L["wa"] / 2 + m) * u), W - (L["wa"] / 2 + m) * u)
    block(s.get("ahead"), xa, m * u * 0.8, "c")
    yl = cy + arm / 2 + 0.3 * u
    block(s.get("left"), xl - 0.4 * u, yl, "r")
    block(s.get("right"), xr + 0.4 * u, yl, "l")


def _hospital(d, x1, y0, u):
    """Hospital symbol right-aligned at x1 from y0 down: a red square with a white H and edge, then a red A&E panel
    with white letters (Braddan sign, Street View 2017). Returns the y below it."""
    sq = 3.0 * u
    e = max(1, 0.18 * u)
    d.rectangle([x1 - sq, y0, x1, y0 + sq], fill=WHITE + (255,))
    d.rectangle([x1 - sq + e, y0 + e, x1 - e, y0 + sq - e], fill=RED + (255,))
    k, hw = sq * 0.22, sq * 0.13                       # the H: two uprights and a bar
    d.rectangle([x1 - sq + k, y0 + k, x1 - sq + k + hw, y0 + sq - k], fill=WHITE + (255,))
    d.rectangle([x1 - k - hw, y0 + k, x1 - k, y0 + sq - k], fill=WHITE + (255,))
    d.rectangle([x1 - sq + k, y0 + sq / 2 - hw / 2, x1 - k, y0 + sq / 2 + hw / 2], fill=WHITE + (255,))
    y = y0 + sq + 0.3 * u
    pw = max(4.2 * u, text_width_px(d, "A&E", HEAVY, 0.9 * u) + 1.0 * u)
    ph = 1.5 * u
    d.rectangle([x1 - pw, y, x1, y + ph], fill=WHITE + (255,))
    d.rectangle([x1 - pw + e, y + e, x1 - e, y + ph - e], fill=RED + (255,))
    centred_text(d, "A&E", x1 - pw / 2, y + ph / 2, HEAVY, 0.9 * u, WHITE)
    return y + ph


def _map_y(d, W, H, u, s):
    """Map-type sign with a three-armed Y about a mini-roundabout (Braddan, 2,456 m L; Google Street View May 2017,
    reference only): the left arm's names in the top left, the upper-right arm's (with the hospital symbol) in the top
    right, route numbers yellow on their own line, no brackets; the Y in the lower half, a white ring with a green
    dot where the arms meet, the stem running out at the bottom edge. Proportions read from the screenshot."""
    cap = 1.2 * u
    b = max(2, u * 0.35)
    xl, xr = 0.085 * W, W - 0.085 * W

    def names(a, x, y, align):
        for k, t in enumerate(list(a.get("lines") or []) + ([a["ref"]] if a.get("ref") else [])):
            col = YELLOW if a.get("ref") and k == len(a.get("lines") or []) else WHITE
            tw = text_width_px(d, t, HEAVY, cap)
            cx = x + tw / 2 if align == "l" else x - tw / 2
            centred_text(d, t, cx, y + (k + 0.5) * lh, HEAVY, cap, col)
    lh = 2.1 * u
    left, right = s.get("left"), s.get("right")
    if left:
        names(left, xl, 0.33 * H, "l")
    if right:
        y = 0.07 * H
        if right.get("hospital"):
            y = _hospital(d, xr, y, u) + 0.15 * u
        names(right, xr, y, "r")
    cx, cy = 0.47 * W, 0.72 * H
    wj, we = 0.065 * W, 0.095 * W                       # arm width at the ring and at its (wider) end

    def arm(ex, ey):
        v = np.array([ex - cx, ey - cy], float)
        n = np.array([-v[1], v[0]]) / np.linalg.norm(v)
        d.polygon([(cx + n[0] * wj / 2, cy + n[1] * wj / 2), (ex + n[0] * we / 2, ey + n[1] * we / 2),
                   (ex - n[0] * we / 2, ey - n[1] * we / 2), (cx - n[0] * wj / 2, cy - n[1] * wj / 2)], fill=WHITE + (255,))
    if left:
        arm(0.16 * W, 0.68 * H)
    if right:
        arm(0.74 * W, 0.53 * H)
    arm(0.43 * W, 0.94 * H)                             # the stem, from the driver
    r = 0.07 * W
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE + (255,))
    rd = 0.03 * W
    d.ellipse([cx - rd, cy - rd, cx + rd, cy + rd], fill=GREEN + (255,))


def parish_lines(text):
    """`Braddan / Failt Erriu dys Braddan` -> ("Welcome to", "BRADDAN", "Failt Erriu dys Braddan")."""
    name, _, manx = (t.strip() for t in text.partition("/"))
    return "Welcome to", name.upper(), manx


PARISH_INK = (24, 52, 110)          # dark blue lettering (Braddan sign, Street View 2017: dark blue serif)
PARISH_NAME = (36, 82, 160)         # the parish name, a brighter blue
PARISH_EDGE = (110, 128, 150)       # thin blue-grey decorative border


def draw_parish_welcome(img, text="", **kw):
    """Parish welcome sign, as they stand where the course crosses a parish boundary (Braddan, 2,456 m L; Chris 14 Dec
    2026): white panel, a thin blue-grey double border with small corner scrolls, a small blue emblem at the top,
    "Welcome to" in dark blue serif, the parish name larger in blue serif capitals, the Manx line small beneath.
    Our own drawing from text and shapes: the emblem is a plain stylised shield (a wave and a cross), NOT the
    parish's crest (ESTIMATED); lettering and layout from the Braddan sign."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    welcome, name, manx = parish_lines(text)
    rr = min(W, H) * 0.03
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=rr, fill=WHITE + (255,))
    e = min(W, H)
    for k, wd in ((0.035, 0.012), (0.06, 0.006)):        # outer and inner rule
        g = e * k
        d.rectangle([g, g, W - 1 - g, H - 1 - g], outline=PARISH_EDGE + (255,), width=max(1, int(e * wd)))
    q = e * 0.085                                        # corner scrolls: quarter rings inside each corner
    for (cx_, cy_, a0) in ((e * 0.06, e * 0.06, 0), (W - e * 0.06, e * 0.06, 90),
                           (W - e * 0.06, H - e * 0.06, 180), (e * 0.06, H - e * 0.06, 270)):
        d.arc([cx_ - q, cy_ - q, cx_ + q, cy_ + q], a0, a0 + 90, fill=PARISH_EDGE + (255,), width=max(1, int(e * 0.01)))
    # emblem: a small blue shield, a white cross over a white wave (our own, not the crest)
    sw, sh = H * 0.13, H * 0.17
    ex, ey = W / 2, H * 0.1
    shield = [(ex - sw / 2, ey), (ex + sw / 2, ey), (ex + sw / 2, ey + sh * 0.55), (ex, ey + sh), (ex - sw / 2, ey + sh * 0.55)]
    d.polygon(shield, fill=PARISH_NAME + (255,))
    t = max(1, sw * 0.12)
    d.rectangle([ex - t / 2, ey + sh * 0.12, ex + t / 2, ey + sh * 0.62], fill=WHITE + (255,))
    d.rectangle([ex - sw * 0.28, ey + sh * 0.28, ex + sw * 0.28, ey + sh * 0.28 + t], fill=WHITE + (255,))
    d.line([(ex - sw * 0.3, ey + sh * 0.72), (ex - sw * 0.1, ey + sh * 0.66), (ex + sw * 0.1, ey + sh * 0.76),
            (ex + sw * 0.3, ey + sh * 0.70)], fill=WHITE + (255,), width=max(1, int(t * 0.8)))
    centred_text(d, welcome, W / 2, H * 0.47, SERIF, H * 0.115, PARISH_INK, max_w=W * 0.8)
    centred_text(d, name, W / 2, H * 0.665, SERIF, H * 0.15, PARISH_NAME, max_w=W * 0.84)
    if manx:
        centred_text(d, manx, W / 2, H * 0.845, SERIF, H * 0.055, PARISH_INK, max_w=W * 0.8)


BROWN = (100, 56, 32)               # tourist signs (white on brown)


def parse_stack(spec):
    """Stack-type advance direction sign (green_stack; Ballacraine, Street View Apr 2010): panels top to bottom split by
    ` // `, each `arrow|names|route|symbol`: arrow up/left/right, names split by `;`, the route yellow on the first
    line (beside the name when the arrow is right, else beneath it), symbol tourist (a red roundel, right), plane (the
    airport, right) or heritage (a brown square with a white V, left). `x=0.09` sets the x-height in metres."""
    panels, x = [], None
    for part in spec.split(" // "):
        if part.strip().startswith("x="):
            x = float(part.strip()[2:])
            continue
        f = [t.strip() for t in part.split("|")] + ["", "", "", ""]
        panels.append(dict(arrow=f[0], lines=[t for t in f[1].split(";") if t], ref=f[2], sym=f[3]))
    return panels, x


def stack_layout(spec, measure=None):
    """(w, h, rows) of a stack sign in x-heights: each panel 2.2 x per text line + 1.4 x, one width for all."""
    measure = measure or (lambda t: text_width_m(t, 1.0))
    panels, _ = parse_stack(spec)
    rows, w = [], 0.0
    for pn in panels:
        n = len(pn["lines"]) + (1 if pn["ref"] and pn["arrow"] != "right" and len(pn["lines"]) < 2 else 0)
        tw = max([measure(t) for t in pn["lines"]] + [0.0])
        if pn["ref"] and pn["arrow"] == "right":
            tw = max(tw, measure(pn["lines"][0] + "  " + pn["ref"]) if pn["lines"] else 0.0)
        w = max(w, tw + 3.4 + 3.2 + 1.6)               # arrow, symbol, margins
        rows.append(2.2 * max(n, 1) + 1.4)
    return round(w, 2), round(sum(rows), 2), rows


def _stack_arrow(d, x, cy, u, way):
    """A white direction arrow about 2.4 x long, centred at (x, cy)."""
    L, t = 2.4 * u, 0.42 * u
    if way == "up":
        d.rectangle([x - t / 2, cy - L / 2 + 0.9 * u, x + t / 2, cy + L / 2], fill=WHITE + (255,))
        arrowhead(d, (x, cy - L / 2), (0, -1), 1.0 * u, WHITE)
    else:
        sg = -1 if way == "left" else 1
        x0, x1 = x - sg * L / 2, x + sg * L / 2
        d.rectangle([min(x0, x1 - sg * 0.9 * u), cy - t / 2, max(x0, x1 - sg * 0.9 * u), cy + t / 2], fill=WHITE + (255,))
        arrowhead(d, (x1, cy), (sg, 0), 1.0 * u, WHITE)


def draw_direction_stack(img, text="", **kw):
    """Stack-type advance direction sign (Ballacraine, 12,140 m L): green panels with a white border and white rules
    between them, white names, yellow route numbers, an arrow per panel. Symbols are our own plain shapes: a red
    roundel with a white ring (the tourist-route roundel), the airport plane, a brown square with a white V (the
    heritage sign); none copied."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    w_x, h_x, rows = stack_layout(text)
    panels, _ = parse_stack(text)
    u = min(W / w_x, H / h_x)
    b = max(2, u * 0.3)
    d.rectangle([0, 0, W - 1, H - 1], fill=WHITE + (255,))
    cap = 1.4 * u
    y = 0.0
    for pn, rh in zip(panels, rows):
        y0, y1 = y + (b if y == 0 else b / 2), y + rh * u - (b if pn is panels[-1] else b / 2)
        d.rectangle([b, y0, W - 1 - b, y1], fill=GREEN + (255,))
        cy = (y0 + y1) / 2
        right = pn["arrow"] == "right"
        if right:
            _stack_arrow(d, W - b - 1.9 * u, y0 + 1.8 * u, u, "right")
        else:
            _stack_arrow(d, b + 1.7 * u, y0 + 1.8 * u, u, pn["arrow"] or "up")
        x_text = b + 3.4 * u
        if pn["sym"] == "heritage":                   # brown square, white V, at the left
            s_ = 2.2 * u
            d.rectangle([b + 0.6 * u, y0 + 0.6 * u, b + 0.6 * u + s_, y0 + 0.6 * u + s_], fill=BROWN + (255,))
            cxv, cyv = b + 0.6 * u + s_ / 2, y0 + 0.6 * u + s_ / 2
            thick(d, [(cxv - s_ * 0.3, cyv - s_ * 0.3), (cxv, cyv + s_ * 0.32), (cxv + s_ * 0.3, cyv - s_ * 0.3)], s_ * 0.12, WHITE + (255,))
        elif pn["sym"] == "tourist":                  # red roundel, white ring, white star: our own
            r = 1.25 * u
            cx_, cy_ = W - b - 1.8 * u, cy
            d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=WHITE + (255,))
            d.ellipse([cx_ - r * 0.86, cy_ - r * 0.86, cx_ + r * 0.86, cy_ + r * 0.86], fill=RED + (255,))
            pts = [(cx_ + r * 0.5 * (1 if k % 2 == 0 else 0.45) * math.sin(k * math.pi / 5),
                    cy_ - r * 0.5 * (1 if k % 2 == 0 else 0.45) * math.cos(k * math.pi / 5)) for k in range(10)]
            d.polygon(pts, fill=WHITE + (255,))
        elif pn["sym"] == "plane":
            d_ = ImageDraw.Draw(img)
            _plane_right(d_, W - b - 1.8 * u, cy, 2.2 * u, WHITE)
        lines = pn["lines"]
        for k, t in enumerate(lines):
            ty = y0 + 0.7 * u + (k + 0.5) * 2.2 * u
            tw = text_width_px(d, t, HEAVY, cap)
            centred_text(d, t, x_text + tw / 2, ty, HEAVY, cap, WHITE)
            if pn["ref"] and right and k == 0:
                rw = text_width_px(d, pn["ref"], HEAVY, cap)
                centred_text(d, pn["ref"], x_text + tw + 1.2 * u + rw / 2, ty, HEAVY, cap, YELLOW)
        if pn["ref"] and not right:
            k = len(lines) if len(lines) < 2 else len(lines) - 1
            ty = y0 + 0.7 * u + (k + 0.5) * 2.2 * u
            rw = text_width_px(d, pn["ref"], HEAVY, cap)
            centred_text(d, pn["ref"], x_text + rw / 2, ty, HEAVY, cap, YELLOW)
        y += rh * u


def _plane_right(d, cx, cy, s, fill):
    """The airport plane, nose to the right (as beside a left-arrow panel, Ballacraine)."""
    pts = [(cx - s * 0.06, cy - s * 0.5), (cx + s * 0.06, cy - s * 0.5), (cx + s * 0.07, cy - s * 0.1),
           (cx + s * 0.5, cy + s * 0.12), (cx + s * 0.5, cy + s * 0.22), (cx + s * 0.07, cy + s * 0.08),
           (cx + s * 0.06, cy + s * 0.34), (cx + s * 0.2, cy + s * 0.45), (cx + s * 0.2, cy + s * 0.5),
           (cx - s * 0.2, cy + s * 0.5), (cx - s * 0.2, cy + s * 0.45), (cx - s * 0.06, cy + s * 0.34),
           (cx - s * 0.07, cy + s * 0.08), (cx - s * 0.5, cy + s * 0.22), (cx - s * 0.5, cy + s * 0.12),
           (cx - s * 0.07, cy - s * 0.1)]
    d.polygon([(cx - (y - cy), cy + (x - cx)) for x, y in pts], fill=fill)


def draw_bus_stop(img, **kw):
    """Bus stop flag: white flag, red ring round a black bus, BUS STOP beneath (Manx operator panel
    left plain; ESTIMATED)."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=WHITE + (255,))
    d.rectangle([0, 0, W - 1, H - 1], outline=BLACK, width=max(1, int(W * 0.02)))
    r = W * 0.3
    cx, cy = W / 2, H * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    d.ellipse([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78], fill=WHITE)
    d.rounded_rectangle([cx - r * 0.55, cy - r * 0.35, cx + r * 0.55, cy + r * 0.3], radius=r * 0.08, fill=BLACK)
    for k in range(3):
        x0 = cx - r * 0.47 + k * r * 0.32
        d.rectangle([x0, cy - r * 0.26, x0 + r * 0.24, cy - r * 0.05], fill=WHITE)
    centred_text(d, "BUS STOP", W / 2, H * 0.82, HEAVY, H * 0.1, BLACK, max_w=W * 0.86)


def draw_stripes(img, bands=11, **kw):
    """Black and white bands (Belisha beacon poles), the top band black."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    for k in range(bands):
        d.rectangle([0, H * k / bands, W, H * (k + 1) / bands], fill=(BLACK if k % 2 == 0 else WHITE) + (255,))


def draw_solid(img, colour=AMBER, **kw):
    ImageDraw.Draw(img).rectangle([0, 0, img.size[0], img.size[1]], fill=tuple(colour) + (255,))


def draw_under_panel(img, colour="brown", header="", arrow="", sym="", **kw):
    """A plain panel hung under a direction sign (0.29, review-v0.27.0 finding 7: Ballacraine's stack, 2023 film 244.7 s):
    white border, the ground colour, an optional header in white capitals (only where the film reads it), an optional
    white arrow at the right and the heritage V at the left. Lines the film cannot read are not invented: the rest of
    the panel is plain."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    ground = {"brown": BROWN, "blue": BLUE, "green": GREEN}.get(colour, BROWN)
    b = max(2, min(W, H) * 0.06)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=b * 1.5, fill=WHITE + (255,))
    d.rounded_rectangle([b, b, W - 1 - b, H - 1 - b], radius=b, fill=ground + (255,))
    u = min(H - 2 * b, W * 0.3)
    if header:
        cap = min(H * 0.11, W * 0.08)
        centred_text(d, header, W * 0.42, b + cap * 1.6, HEAVY, cap, WHITE, max_w=W * 0.6)
    if sym == "heritage":                       # the white V of the heritage sign, our own plain shape
        s_ = u * 0.55
        cx, cy = b + s_ * 0.9, H / 2
        thick(d, [(cx - s_ * 0.35, cy - s_ * 0.35), (cx, cy + s_ * 0.4), (cx + s_ * 0.35, cy - s_ * 0.35)], s_ * 0.14, WHITE + (255,))
    if arrow in ("left", "right"):
        _stack_arrow(d, W - b - u * 0.75 if arrow == "right" else b + u * 0.75, H / 2, u * 0.32, arrow)


BOARD = {"yellow": YELLOW, "black": BLACK, "white": WHITE}

# Colours of the non-road boards along the course (0.29: data/sign_audit.csv sign `board`), as they look in the 2023 film
BOARD_INK = {"white": WHITE, "black": BLACK, "maroon": (122, 28, 40), "red": RED, "blue": BLUE, "green": GREEN,
             "brown": BROWN, "faded_brown": (128, 96, 82), "grey": GREY, "silver": (176, 178, 178)}


def parse_board(spec):
    """A non-road board's spec (data/sign_audit.csv `text` of a `board` row): ';'-separated, the first item its size
    'WxH' in metres, then key=value: bg, fg (the text colour), frame (edge colour), lines (text lines split by '/',
    only what the film reads), band (a colour band across the top), arrow (left / right, a black arrow on a white
    strip at the foot), crest (a plain emblem above the text), off (metres back from the road edge),
    lower_edge (the board's lower edge above the ground). Returns (w, h, params)."""
    items = [x.strip() for x in (spec or "").split(";") if x.strip()]
    w, h = (float(v) for v in items[0].lower().split("x"))
    p = {}
    for it in items[1:]:
        k, _, v = it.partition("=")
        p[k.strip()] = v.strip()
    return w, h, p


def draw_board(img, bg="white", fg="black", frame="", lines="", band="", arrow="", crest="", **kw):
    """A plain non-road board (a club, venue or car-park board on posts; 0.29, film pads round sign posts): the
    ground colour, an optional frame and top band, a plain emblem (crest) and the lines the film reads, and an arrow
    strip at the foot. Nothing the film does not show is invented: an unread board stays plain."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    ink = lambda c: BOARD_INK.get(c, BLACK)
    fr = max(2, min(W, H) * 0.03) if frame else 0
    d.rectangle([0, 0, W - 1, H - 1], fill=(ink(frame) if frame else ink(bg)) + (255,))
    d.rectangle([fr, fr, W - 1 - fr, H - 1 - fr], fill=ink(bg) + (255,))
    top, bot = fr, H - fr
    if band:
        d.rectangle([fr, fr, W - 1 - fr, fr + H * 0.18], fill=ink(band) + (255,))
        top = fr + H * 0.18
    if arrow in ("left", "right"):
        bot = H - fr - H * 0.3
        d.line([fr * 2, bot, W - fr * 2, bot], fill=GREY + (255,), width=max(1, int(H * 0.012)))
        ay, u = bot + H * 0.15, H * 0.09
        sg = -1 if arrow == "left" else 1
        x0, x1 = W / 2 - sg * W * 0.22, W / 2 + sg * W * 0.22
        d.rectangle([min(x0, x1), ay - u * 0.2, max(x0, x1), ay + u * 0.2], fill=BLACK + (255,))
        arrowhead(d, (x1 + sg * u * 0.6, ay), (sg, 0), u * 0.9, BLACK)
    ls = [x for x in lines.split("/") if x] if lines else []
    if crest:                                            # a plain shield in the text colour, our own shape
        s = (bot - top) * 0.28
        cx, cy = W / 2, top + s * 0.75
        d.polygon([(cx - s * 0.4, cy - s * 0.45), (cx + s * 0.4, cy - s * 0.45), (cx + s * 0.4, cy + s * 0.05),
                   (cx, cy + s * 0.5), (cx - s * 0.4, cy + s * 0.05)], fill=ink(fg) + (255,))
        top = cy + s * 0.6
    for j, t in enumerate(ls):
        cap = min((bot - top) / (2.4 * max(1, len(ls))), H * 0.09)
        centred_text(d, t, W / 2, top + (bot - top) * (j + 0.5) / len(ls), HEAVY, cap, ink(fg), max_w=W * 0.86)


def draw_no_entry(img, **kw):
    """Diagram 616: a red disc with a white bar (Ramsey and the Mountain side roads, 2023 film; 14 Dec reverse check)."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, W - 1, H - 1], fill=WHITE + (255,))
    k = W * 0.02
    d.ellipse([k, k, W - 1 - k, H - 1 - k], fill=RED + (255,))
    d.rectangle([W * 0.18, H * 0.41, W * 0.82, H * 0.59], fill=WHITE + (255,))


def draw_one_way(img, way="ahead", **kw):
    """Diagram 652 (one way, arrow ahead: portrait) or 810 (arrow to the side: landscape): a blue rectangle with a
    white border and a white arrow (Ramsey, Governor's Bridge and the Bungalow, 2023 film; 14 Dec reverse check)."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    rr = min(W, H) * 0.06
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=rr, fill=WHITE + (255,))
    b = min(W, H) * 0.04
    d.rounded_rectangle([b, b, W - 1 - b, H - 1 - b], radius=max(1, rr - b), fill=BLUE + (255,))
    cx, cy = W / 2, H / 2
    if way == "ahead":
        s = H
        thick(d, [(cx, cy + s * 0.36), (cx, cy - s * 0.12)], W * 0.2, WHITE)
        arrowhead(d, (cx, cy - s * 0.4), (0, -1), W * 0.42, WHITE)
    else:
        sg = -1 if way == "left" else 1
        s = W
        thick(d, [(cx - sg * s * 0.36, cy), (cx + sg * s * 0.12, cy)], H * 0.2, WHITE)
        arrowhead(d, (cx + sg * s * 0.4, cy), (sg, 0), H * 0.42, WHITE)


def draw_backed(img, inner="speed", board="yellow", plate="", plate_bg="white", plate_space=False, disc_frac=None, **kw):
    """A sign on a backing board (the Island's speed limits and warnings on yellow boards, the 2023 film throughout;
    14 Dec reverse check): the board, the inner face drawn by DRAW[inner] in its top part, a text plate beneath if
    given (plate_space: the plate's fifth left bare, the rear of a back-to-back board whose front has a plate). The
    inner face's own parameters pass through (mph, symbol, way, ...)."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    rr = min(W, H) * 0.05
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=rr, fill=BOARD.get(board, YELLOW) + (255,))
    m = int(W * 0.1)
    ph = int(H * 0.2) if plate or plate_space else 0
    iw = W - 2 * m
    ih = H - 2 * m - ph
    if inner == "warn":                                  # a triangle keeps its proportion
        th = min(ih, iw * math.sqrt(3) / 2)
        iw2, ih2 = int(th * 2 / math.sqrt(3)), int(th)
    elif inner == "one_way":
        iw2, ih2 = iw, ih
    else:                                                # a disc
        iw2 = ih2 = min(iw, ih)
        if disc_frac:                                    # a disc of this share of the board's width (signs.yaml terminal_board)
            iw2 = ih2 = min(int(W * float(disc_frac)), iw2)
    sub = Image.new("RGBA", (max(8, iw2), max(8, ih2)), (0, 0, 0, 0))
    DRAW[inner](sub, **kw)
    img.alpha_composite(sub, ((W - sub.size[0]) // 2, m + (ih - sub.size[1]) // 2))
    if plate and ph > 4:
        lines = tuple(plate.split("/"))
        pw = int(W * 0.82)
        sub = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        bgc = RED if plate_bg == "red" else WHITE
        draw_plate(sub, lines, bg=bgc, fg=WHITE if plate_bg == "red" else BLACK, border=plate_bg != "red",
                   x_px=ph * {1: 0.42, 2: 0.24}.get(len(lines), 0.16))
        img.alpha_composite(sub, ((W - pw) // 2, H - m // 2 - ph))


DRAW = {"cover": draw_cover, "stripes": draw_stripes, "solid": draw_solid, "warn": draw_warning, "give_way": draw_give_way, "stop": draw_stop, "speed": draw_speed,
        "national": draw_national, "no_overtaking": draw_no_overtaking, "mini_roundabout": draw_blue_disc,
        "keep_left": lambda img, **kw: draw_blue_disc(img, "keep_left"), "chevron": draw_chevron,
        "turn_right": lambda img, **kw: draw_blue_disc(img, "turn_right"), "backed_disc": draw_backed_disc,
        "no_entry": draw_no_entry, "one_way": draw_one_way, "backed": draw_backed,
        "plate": draw_plate, "place": draw_plate, "street": draw_plate, "corner_board": draw_plate,
        "mile_board": draw_plate, "direction": draw_direction, "direction_map": draw_direction_map,
        "bus_stop": draw_bus_stop, "parish_welcome": draw_parish_welcome, "direction_stack": draw_direction_stack,
        "under_panel": draw_under_panel, "board": draw_board}
SHAPE = {"warn": "tri", "give_way": "inv_tri", "stop": "oct", "speed": "disc", "national": "disc",
         "no_overtaking": "disc", "mini_roundabout": "disc", "keep_left": "disc", "turn_right": "disc", "direction": "own",
         "no_entry": "disc"}


class Faces:
    """All the sign faces of a build, packed into one RGBA atlas. Each distinct face is drawn once;
    `add` returns a key that the same parameters always map to."""

    def __init__(self, px_per_m=256, width=2048, pad=6, scale=1):
        # scale (texture budget tier 2, settings.sign_atlas_scale): every tile, pad and the width drawn `scale` times
        # larger from the same sizes rounded at px_per_m, so the packing and every UV are exactly those of scale 1
        self.k = int(scale)
        self.ppm, self.width, self.pad = px_per_m, width * self.k, pad * self.k
        self.items: dict[str, dict] = {}
        self.rects: dict[str, tuple] = {}
        self.img = None

    def add(self, kind, w_m, h_m, **params):
        key = kind + "|" + "|".join(f"{k}={params[k]}" for k in sorted(params)) + f"|{w_m:.3f}x{h_m:.3f}"
        if key not in self.items:
            self.items[key] = dict(kind=kind, w_m=w_m, h_m=h_m, params=params)
        return key

    def size_m(self, key):
        it = self.items[key]
        return it["w_m"], it["h_m"]

    def _render(self, it):
        w = max(8, int(round(it["w_m"] * self.ppm))) * self.k
        h = max(8, int(round(it["h_m"] * self.ppm))) * self.k
        big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
        DRAW[it["kind"]](big, **it["params"], **({"x_px": it["params"]["x_m"] * self.ppm * self.k * SS}
                                                   if "x_m" in it["params"] else {}))
        return big.resize((w, h), Image.LANCZOS)

    def pack(self):
        """Shelf packing, tallest first. Each face is followed by its grey back in the next slot, and a
        small solid grey cell serves the posts and plain backs."""
        tiles = {k: self._render(it) for k, it in self.items.items()}
        k = self.k
        for right in (True, False):                     # flag-type direction signs: one back per pointing way
            im = Image.new("RGBA", (256 * k * SS, 64 * k * SS), (0, 0, 0, 0))
            draw_direction(im, right=right, x_px=1)
            a = np.asarray(im.resize((256 * k, 64 * k), Image.LANCZOS))[..., 3]
            back = np.zeros(a.shape + (4,), np.uint8)
            back[..., :3] = GREY
            back[..., 3] = a
            tiles["#back_flag_" + ("r" if right else "l")] = Image.fromarray(back)
        n = 128 * k
        for shape, fn in (("tri", lambda d: d.polygon(rounded(_tri_points(n * SS, n * SS * 0.866), n * SS * 0.045), fill=GREY + (255,))),
                          ("inv_tri", lambda d: d.polygon(rounded(_tri_points(n * SS, n * SS * 0.866, False), n * SS * 0.045), fill=GREY + (255,))),
                          ("oct", lambda d: d.polygon(_octagon(n * SS, n * SS), fill=GREY + (255,))),
                          ("disc", lambda d: d.ellipse([0, 0, n * SS - 1, n * SS - 1], fill=GREY + (255,)))):
            h = int(128 * 0.866) * k if "tri" in shape else n
            im = Image.new("RGBA", (n * SS, h * SS), (0, 0, 0, 0))
            fn(ImageDraw.Draw(im))
            tiles["#back_" + shape] = im.resize((n, h), Image.LANCZOS)
        grey = np.zeros((32 * k, 32 * k, 4), np.uint8)
        grey[..., :3] = GREY
        grey[..., 3] = 255
        tiles["#post"] = Image.fromarray(grey)
        order = sorted(tiles, key=lambda k: (-tiles[k].size[1], k))
        x = y = shelf = 0
        p = self.pad
        pos = {}
        for k in order:
            w, h = tiles[k].size
            if x + w + 2 * p > self.width:
                x, y, shelf = 0, y + shelf, 0
            pos[k] = (x + p, y + p)
            x += w + 2 * p
            shelf = max(shelf, h + 2 * p)
        H = (1 << max(5, int(math.ceil(math.log2(max((y + shelf) // self.k, 1)))))) * self.k
        atlas = np.zeros((H, self.width, 4), np.uint8)
        for k, (px, py) in pos.items():
            t = np.asarray(tiles[k])
            h, w = t.shape[:2]
            atlas[py:py + h, px:px + w] = t
            # bleed the edge colours into the padding so mip maps do not pick up black
            atlas[py - p:py, px:px + w, :3] = t[:1, :, :3]
            atlas[py + h:py + h + p, px:px + w, :3] = t[-1:, :, :3]
            atlas[py - p:py + h + p, px - p:px, :3] = atlas[py - p:py + h + p, px:px + 1, :3]
            atlas[py - p:py + h + p, px + w:px + w + p, :3] = atlas[py - p:py + h + p, px + w - 1:px + w, :3]
            self.rects[k] = (px, py, w, h)
        # fill transparent texels' colour from their neighbours (dilation), so cut-out edges stay clean
        rgb = atlas[..., :3].astype(float)
        a = atlas[..., 3] > 0
        for _ in range(4 * self.k):
            sh = [np.roll(np.roll(rgb, dy, 0), dx, 1) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            sa = [np.roll(np.roll(a, dy, 0), dx, 1) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            num = sum(s * m[..., None] for s, m in zip(sh, sa))
            cnt = sum(m.astype(float) for m in sa)
            fill = (~a) & (cnt > 0)
            rgb[fill] = num[fill] / cnt[fill][:, None]
            a = a | fill
        atlas[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
        self.img = atlas
        return atlas

    def back(self, key):
        """Atlas key of the grey back of a face: its own for odd outlines, else the shape's."""
        sh = SHAPE.get(self.items[key]["kind"], "rect")
        if sh == "own":
            return "#back_flag_" + ("r" if self.items[key]["params"].get("right", True) else "l")
        return "#post" if sh == "rect" else "#back_" + sh

    def uv(self, key):
        """(u0, v0, u1, v1) of a face (or key + '#back', or '#post'), inset half a texel."""
        px, py, w, h = self.rects[key]
        H, W = self.img.shape[:2]
        return ((px + 0.5) / W, 1 - (py + h - 0.5) / H, (px + w - 0.5) / W, 1 - (py + 0.5) / H)

    def save(self, folder: Path):
        folder.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.img, "RGBA").save(folder / "sign_atlas.png")
        prev = Image.new("RGB", (self.img.shape[1], self.img.shape[0]), (90, 110, 90))
        prev.paste(Image.fromarray(self.img, "RGBA"), (0, 0), Image.fromarray(self.img[..., 3]))
        prev.save(folder / "sign_atlas_preview.png")
        return folder / "sign_atlas.png"
