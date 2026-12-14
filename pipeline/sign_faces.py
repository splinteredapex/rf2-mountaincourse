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


def thick(draw, pts, w, fill=BLACK):
    draw.line([tuple(p) for p in pts], fill=fill, width=int(w), joint="curve")
    for p in (pts[0], pts[-1]):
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
           "direction_map": "2105 (map type)", "plate": "plate",
           "corner_board": "TT course board", "mile_board": "TT course mile marker"}


# ---------------------------------------------------------------------------- faces
def _tri_points(W, H, up=True):
    pts = [(W / 2, 0), (W, H), (0, H)] if up else [(0, 0), (W, 0), (W / 2, H)]
    return pts


def draw_warning(img, symbol, **kw):
    W, H = img.size
    d = ImageDraw.Draw(img)
    outer = rounded(_tri_points(W, H), W * 0.045)
    d.polygon(outer, fill=RED + (255,))
    d.polygon(rounded(inset(_tri_points(W, H), H * 0.125), W * 0.02), fill=WHITE + (255,))
    s = H * 0.42
    SYMBOLS[symbol](d, W / 2, H * 0.64, s)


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


def draw_chevron(img, right=True, colour="black", n=3, **kw):
    W, H = img.size
    d = ImageDraw.Draw(img)
    bg, fg = (BLACK, WHITE) if colour == "black" else (RED, WHITE)
    d.rectangle([0, 0, W, H], fill=bg + (255,))
    k = H * 0.04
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
    symbol: roundabout, double_roundabout or mini_roundabout (else a plain crossroads)."""
    out = {"symbol": "roundabout"}
    for part in spec.split(" / "):
        k, _, v = part.partition("=")
        k, v = k.strip(), v.strip()
        if k == "symbol":
            out["symbol"] = v
            continue
        txt, _, ref = v.partition("|")
        plane = txt.startswith("plane:")
        out[k] = dict(lines=[s.strip() for s in txt.removeprefix("plane:").split(";") if s.strip()],
                      ref=ref.strip(), plane=plane)
    return out


def map_sign_layout(spec, measure=None):
    """Sizes and positions of a map-type sign in x-height units (x = 1): returns (w, h, parts). measure(text) is the
    text width in x-heights (text_width_m at x = 1). Capitals 1.4 x, lines 2.2 x apart, the map 7 x square."""
    measure = measure or (lambda t: text_width_m(t, 1.0))
    s = parse_map_spec(spec)
    m, lh = 1.2, 2.2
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


DRAW = {"stripes": draw_stripes, "solid": draw_solid, "warn": draw_warning, "give_way": draw_give_way, "stop": draw_stop, "speed": draw_speed,
        "national": draw_national, "no_overtaking": draw_no_overtaking, "mini_roundabout": draw_blue_disc,
        "keep_left": lambda img, **kw: draw_blue_disc(img, "keep_left"), "chevron": draw_chevron,
        "turn_right": lambda img, **kw: draw_blue_disc(img, "turn_right"), "backed_disc": draw_backed_disc,
        "plate": draw_plate, "place": draw_plate, "street": draw_plate, "corner_board": draw_plate,
        "mile_board": draw_plate, "direction": draw_direction, "direction_map": draw_direction_map,
        "bus_stop": draw_bus_stop}
SHAPE = {"warn": "tri", "give_way": "inv_tri", "stop": "oct", "speed": "disc", "national": "disc",
         "no_overtaking": "disc", "mini_roundabout": "disc", "keep_left": "disc", "turn_right": "disc", "direction": "own"}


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
