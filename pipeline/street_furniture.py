"""Small roadside items, modelled: Manx milestones, Mountain marker posts, traffic signals, bus shelters,
the Mountain windsock, marshal huts and posts, phone and post boxes, lamp posts, telegraph poles,
railings, painted kerbs, yellow posts and the Bob McIntyre memorial.

Placed by scenery.Scenery._log_items from data/roadside_reference.csv (film log + 2008 circuit guide),
and by the OSM furniture points (scenery.FURNITURE). Every model is built from atlas cells, so none adds
a material. Sizes and colours are ESTIMATED (UK/Manx standard items; film frames for the windsock and
the marshal huts) unless a row gives a height.

Conventions: (x, y, z) is the foot of the item; `t` is the unit road direction; `f` is the unit vector
from the item towards the road (the side a sign or window faces).
"""
from __future__ import annotations
import math
import numpy as np

from landmark_models import _abox, rect

KIND = "Furniture"


def _hd(v):
    return math.atan2(v[1], v[0])


def _octo(lay, look, x, y, z0, z1, r0, r1=None, P=None, kind=KIND, sides=8, top=True):
    """An upright n-sided prism (tapered if r1 differs): posts, pillar boxes, poles."""
    r1 = r0 if r1 is None else r1
    ang = np.linspace(0, 2 * np.pi, sides + 1)[:-1] + np.pi / sides
    for a0, a1 in zip(ang, np.roll(ang, -1)):
        c0, c1 = np.array([math.cos(a0), math.sin(a0)]), np.array([math.cos(a1), math.sin(a1)])
        pts = [P(x + c0[0] * r0, y + c0[1] * r0, z0), P(x + c1[0] * r0, y + c1[1] * r0, z0),
               P(x + c1[0] * r1, y + c1[1] * r1, z1), P(x + c0[0] * r1, y + c0[1] * r1, z1)]
        lay.look(kind, look, x, y, pts, np.array([*(c0 + c1), 0.0]), corners=False)
    if top:
        lay.look(kind, look, x, y, [P(x + math.cos(a) * r1, y + math.sin(a) * r1, z1) for a in ang[::-1]],
                 np.array([0, 0, 1.0]), corners=False)


def _strokes(lay, look, c, mid, t, out, z0, w, h, P, n=2, kind=KIND):
    """Painted lettering as short dark bars (reads as text at driving distance)."""
    for k in range(n):
        u = (k - (n - 1) / 2) * w / max(n, 1)
        rect(lay, look, c, mid + t * (u - w / (2.6 * n)), mid + t * (u + w / (2.6 * n)), z0, z0 + h, out, P, 0.012, kind)


# ---------------------------------------------------------------------- point items
def milestone(lay, x, y, z, t, f, P, h=0.6):
    """Manx highway milestone: a white-painted stone with a black-painted top and the miles in black
    on the face to the road (the TT course's published mile points)."""
    c = np.array([x, y])
    hd = _hd(t)
    _abox(lay, KIND, "render_white", x, y, z - 0.2, P, 0.36, 0.24, h + 0.2 - 0.07, hd)
    _abox(lay, KIND, "trim_black", x, y, z + h - 0.07, P, 0.38, 0.26, 0.07, hd)
    mid = c + f * 0.12
    _strokes(lay, "trim_black", c, mid, t, f, z + h * 0.45, 0.2, h * 0.28, P, n=2)


def marker_post(lay, x, y, z, t, f, P, top="sign_red"):
    """Mountain edge marker: white post with a coloured top, about 1 m."""
    hd = _hd(t)
    _abox(lay, KIND, "steel_white", x, y, z - 0.2, P, 0.1, 0.1, 1.05, hd)
    _abox(lay, KIND, top, x, y, z + 0.65, P, 0.11, 0.11, 0.2, hd, top=False)


def yellow_post(lay, x, y, z, t, f, P):
    _abox(lay, KIND, "banner_yellow", x, y, z - 0.2, P, 0.12, 0.12, 1.2, _hd(t))


def traffic_signals(lay, x, y, z, t, f, P):
    """UK three-aspect signal: grey pole, black head on a backboard with a white border, lamps both ways."""
    _octo(lay, "steel_grey", x, y, z - 0.2, z + 3.1, 0.06, P=P, sides=6)
    hd = _hd(t)
    zh = z + 2.2
    _abox(lay, KIND, "trim_black", x, y, zh, P, 0.26, 0.24, 0.85, hd)
    c = np.array([x, y])
    for s in (-1, 1):                                   # faces up and down the road
        o = t * s
        n = np.array([-o[1], o[0]])
        mid = c + o * 0.12
        rect(lay, "trim_black", c, mid - n * 0.3, mid + n * 0.3, zh - 0.15, zh + 1.0, o, P, 0.01)
        for a, b in ((-0.3, -0.26), (0.26, 0.3)):
            rect(lay, "frame_white", c, mid + n * a, mid + n * b, zh - 0.15, zh + 1.0, o, P, 0.02)
        for k, lamp in enumerate(("lamp_green", "lamp_amber", "lamp_red")):
            zc = zh + 0.15 + k * 0.27
            rect(lay, lamp, c, mid - n * 0.09, mid + n * 0.09, zc - 0.09, zc + 0.09, o, P, 0.03)
            q = mid + o * 0.09
            _abox(lay, KIND, "trim_black", q[0], q[1], zc + 0.1, P, 0.16, 0.22, 0.03, hd)   # hood


def bus_shelter(lay, x, y, z, t, f, P, h=2.5, w=3.0, d=1.3, look="metal_green"):
    """Bus shelter, open to the road: four posts, glass back and ends, sloping roof, perch seat.
    Green frame (Snugborough and Glen Vine, road-car film)."""
    c = np.array([x, y])
    hd = _hd(t)
    back, front = c - f * d / 2, c + f * d / 2
    for p in (back - t * w / 2, back + t * w / 2, front - t * w / 2, front + t * w / 2):
        _abox(lay, KIND, look, p[0], p[1], z - 0.1, P, 0.07, 0.07, h + 0.1, hd)
    rect(lay, "glass", c, back - t * w / 2, back + t * w / 2, z + 0.1, z + h - 0.1, f, P, 0.0)
    rect(lay, "glass", c, back + t * w / 2, back - t * w / 2, z + 0.1, z + h - 0.1, -f, P, 0.0)
    for s in (-1, 1):                                   # half-depth glass ends
        e = c + t * s * w / 2
        a, b = e - f * d / 2, e + f * d * 0.05
        rect(lay, "glass", c, a, b, z + 0.1, z + h - 0.1, t * s, P, 0.0)
        rect(lay, "glass", c, b, a, z + 0.1, z + h - 0.1, -t * s, P, 0.0)
    # roof: thin slab, a little over the posts
    rc = c
    _abox(lay, KIND, look, rc[0], rc[1], z + h, P, w + 0.25, d + 0.3, 0.1, hd)
    q = back + f * 0.25
    _abox(lay, KIND, look, q[0], q[1], z + 0.6, P, w * 0.7, 0.3, 0.05, hd)


def windsock(lay, x, y, z, t, f, P, h=6.0, wind=(0.7, 0.7)):
    """Mast with a red and white windsock blowing downwind (prevailing south-westerly)."""
    _octo(lay, "steel_grey", x, y, z - 0.2, z + h, 0.06, P=P, sides=6)
    wv = np.array(wind) / np.linalg.norm(wind)
    nv = np.array([-wv[1], wv[0]])
    n_band, L = 5, 2.2
    r0, r1 = 0.32, 0.14
    for k in range(n_band):
        a, b = k / n_band, (k + 1) / n_band
        ra, rb = r0 + (r1 - r0) * a, r0 + (r1 - r0) * b
        ca = np.array([x, y]) + wv * (0.1 + L * a)
        cb = np.array([x, y]) + wv * (0.1 + L * b)
        za, zb = z + h - 0.35 - 0.25 * a * a, z + h - 0.35 - 0.25 * b * b      # droops a little
        look = "sign_red" if k % 2 == 0 else "steel_white"
        ang = np.linspace(0, 2 * np.pi, 7)[:-1]
        for a0, a1 in zip(ang, np.roll(ang, -1)):
            def ring(cc, zz, rr, aa):
                return P(*(cc + nv * math.cos(aa) * rr), zz + math.sin(aa) * rr)
            nn = np.array([*(nv * (math.cos(a0) + math.cos(a1))), math.sin(a0) + math.sin(a1)])
            lay.look(KIND, look, x, y, [ring(ca, za, ra, a0), ring(cb, zb, rb, a0), ring(cb, zb, rb, a1),
                                        ring(ca, za, ra, a1)], nn, corners=False)


def marshal_hut(lay, x, y, z, t, f, P, kind_of="hut", h=None, w=None, race=False):
    """Marshal huts and roadside shelters. kind_of: cabinet (green steel cabinet), hut (timber shed,
    window to the road, mono-pitch felt roof), stone (stone hut, slate roof), building (small rendered
    block, e.g. the Mountain Box), caravan (white touring caravan, race week)."""
    c = np.array([x, y])
    hd = _hd(t)
    k = "RaceDay" if race else KIND
    if kind_of == "cabinet":
        _abox(lay, k, "metal_green", x, y, z - 0.1, P, 1.1, 0.5, (h or 1.3) + 0.1, hd)
        return
    if kind_of == "caravan":
        _abox(lay, k, "steel_white", x, y, z + 0.35, P, 5.0, 2.2, 2.2, hd)
        rect(lay, "window", c, c + f * 1.12 - t * 2.0, c + f * 1.12 + t * 1.6, z + 1.35, z + 2.0, f, P, 0.0, k)
        rect(lay, "sign_cream", c, c + f * 1.12 - t * 2.5, c + f * 1.12 + t * 2.5, z + 0.75, z + 0.95, f, P, 0.0, k)
        for s in (-1, 1):
            q = c + t * s * 1.0
            _abox(lay, k, "trim_black", q[0], q[1], z, P, 0.5, 2.0, 0.35, hd)
        return
    w = w or (2.4 if kind_of == "hut" else 3.5)
    d = 2.0 if kind_of == "hut" else 3.0
    h = h or (2.2 if kind_of == "hut" else 2.6)
    wall = {"hut": "timber_dark", "stone": "stone_manx", "building": "render_white"}.get(kind_of, "timber_dark")
    _abox(lay, k, wall, x, y, z - 0.2, P, w, d, h + 0.2, hd, top=False)
    front = c + f * d / 2
    rect(lay, "win:modern_dark" if kind_of != "stone" else "win:casement_white", c,
         front - t * w * 0.35, front + t * w * 0.2, z + 1.0, z + 1.8, f, P, 0.03, k)
    rect(lay, "door_green" if kind_of != "hut" else "door", c, front + t * (w * 0.25), front + t * (w * 0.25 + 0.8),
         z, z + 1.95, f, P, 0.03, k)
    if kind_of == "hut":                                   # mono-pitch, high side to the road
        b0, b1 = c - f * (d / 2 + 0.15), c + f * (d / 2 + 0.25)
        pts = [P(*(b0 - t * (w / 2 + 0.15)), z + h - 0.25), P(*(b0 + t * (w / 2 + 0.15)), z + h - 0.25),
               P(*(b1 + t * (w / 2 + 0.15)), z + h + 0.2), P(*(b1 - t * (w / 2 + 0.15)), z + h + 0.2)]
        if np.cross(np.r_[t, 0], np.r_[f, 0])[2] < 0:
            pts = pts[::-1]
        lay.look("Roofs", "felt_dark", x, y, pts, np.array([*(-f * 0.4), 1.0]), corners=True)
    else:                                                  # low gable along the road
        from landmark_models import gable_roof
        gable_roof(lay, "slate_grey" if kind_of == "stone" else "felt_dark", c, c - t * (w / 2 + 0.2),
                   c + t * (w / 2 + 0.2), d / 2 + 0.25, z + h, 0.9, P, ends_look=wall)
    if kind_of == "hut":                                   # post number board
        q = front + t * (-w * 0.35)
        rect(lay, "frame_white", c, q - t * 0.4, q + t * 0.4, z + h - 0.15, z + h + 0.15, f, P, 0.05, k)
        _strokes(lay, "trim_black", c, q, t, f, z + h - 0.1, 0.5, 0.2, P, n=2, kind=k)


def phone_box(lay, x, y, z, t, f, P):
    """Red K6 kiosk: glazed sides, white TELEPHONE panels under a domed top."""
    c = np.array([x, y])
    hd = _hd(t)
    _abox(lay, KIND, "sill_stone", x, y, z - 0.15, P, 1.05, 1.05, 0.2, hd)
    _abox(lay, KIND, "door_red", x, y, z + 0.05, P, 0.92, 0.92, 2.15, hd, top=False)
    for u in (t, -t, f, -f):
        v = np.array([-u[1], u[0]])
        mid = c + u * 0.46
        rect(lay, "window", c, mid - v * 0.3, mid + v * 0.3, z + 0.55, z + 1.95, u, P, 0.01)
        for zz in np.linspace(z + 0.55, z + 1.95, 7):
            rect(lay, "door_red", c, mid - v * 0.3, mid + v * 0.3, zz - 0.02, zz + 0.02, u, P, 0.02)
        rect(lay, "score_white", c, mid - v * 0.32, mid + v * 0.32, z + 2.0, z + 2.13, u, P, 0.02)
    _abox(lay, KIND, "door_red", x, y, z + 2.2, P, 1.0, 1.0, 0.12, hd)
    _abox(lay, KIND, "door_red", x, y, z + 2.32, P, 0.82, 0.82, 0.12, hd)
    _abox(lay, KIND, "door_red", x, y, z + 2.44, P, 0.5, 0.5, 0.1, hd)


def post_box(lay, x, y, z, t, f, P):
    """Pillar box: red, black plinth, domed cap, posting slot to the road."""
    c = np.array([x, y])
    _octo(lay, "trim_black", x, y, z - 0.2, z + 0.12, 0.3, P=P, top=False)
    _octo(lay, "post_red", x, y, z + 0.12, z + 1.42, 0.27, P=P, top=False)
    _octo(lay, "post_red", x, y, z + 1.42, z + 1.58, 0.31, 0.2, P=P)
    mid = c + f * 0.27
    v = np.array([-f[1], f[0]])
    rect(lay, "trim_black", c, mid - v * 0.11, mid + v * 0.11, z + 1.2, z + 1.24, f, P, 0.02)
    rect(lay, "score_white", c, mid - v * 0.08, mid + v * 0.08, z + 0.85, z + 1.0, f, P, 0.02)


def lamp_post(lay, x, y, z, t, f, P, h=8.0):
    """Street lamp: grey column, short arm over the road, flat lantern."""
    _octo(lay, "steel_grey", x, y, z - 0.2, z + h, 0.1, 0.06, P=P, sides=6)
    q = np.array([x, y]) + f * 0.9
    _abox(lay, KIND, "steel_grey", x + f[0] * 0.45, y + f[1] * 0.45, z + h - 0.05, P, 1.0, 0.06, 0.06, _hd(f))
    _abox(lay, KIND, "steel_grey", q[0], q[1], z + h - 0.12, P, 0.6, 0.28, 0.14, _hd(f))


def telegraph_pole(lay, x, y, z, t, f, P, h=8.5):
    """Wooden telegraph pole with a cross-arm."""
    _octo(lay, "pole_wood", x, y, z - 0.3, z + h, 0.14, 0.11, P=P, sides=6)
    _abox(lay, KIND, "pole_wood", x, y, z + h - 0.5, P, 1.4, 0.1, 0.1, _hd(t))


def memorial(lay, x, y, z, t, f, P):
    """Small roadside memorial: granite plinth with a bronze plaque to the road (Bob McIntyre
    memorial, Bungalow; form estimated)."""
    c = np.array([x, y])
    hd = _hd(t)
    _abox(lay, KIND, "memorial_granite", x, y, z - 0.2, P, 1.4, 0.9, 0.35, hd)
    _abox(lay, KIND, "memorial_granite", x, y, z + 0.15, P, 0.9, 0.55, 1.05, hd)
    _abox(lay, KIND, "sill_stone", x, y, z + 1.2, P, 1.0, 0.65, 0.08, hd)
    mid = c + f * 0.275
    rect(lay, "plaque_bronze", c, mid - t * 0.3, mid + t * 0.3, z + 0.5, z + 1.0, f, P, 0.02)


def marshal_post_board(lay, x, y, z, t, f, P):
    """Race-day marshal post: white board on two posts with a red flag box and a timber bench."""
    c = np.array([x, y])
    hd = _hd(t)
    for s in (-1, 1):
        q = c + t * s * 0.9
        _abox(lay, "RaceDay", "pole_wood", q[0], q[1], z - 0.2, P, 0.1, 0.1, 2.2, hd)
    rect(lay, "frame_white", c, c - t * 1.0, c + t * 1.0, z + 1.4, z + 2.0, f, P, 0.06, "RaceDay")
    rect(lay, "frame_white", c, c + t * 1.0, c - t * 1.0, z + 1.4, z + 2.0, -f, P, 0.06, "RaceDay")
    _strokes(lay, "trim_black", c, c + f * 0.06, t, f, z + 1.5, 1.4, 0.4, P, n=4, kind="RaceDay")
    q = c - f * 0.8
    _abox(lay, "RaceDay", "sign_red", q[0], q[1], z, P, 0.8, 0.5, 0.7, hd)
    q = c - f * 1.6
    _abox(lay, "RaceDay", "pole_wood", q[0], q[1], z + 0.42, P, 1.8, 0.35, 0.05, hd)


# ---------------------------------------------------------------------- items along a stretch
def railings(lay, d, z, P, look="steel_white", h=1.05, post_every=2.0, kind="Walls"):
    """Railings along the points d (n x 2) at ground heights z: square posts, top and mid rails."""
    seg = np.linalg.norm(np.diff(d, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    if s[-1] < 1.0:
        return
    for at in np.arange(0, s[-1] + 0.01, post_every):
        x, y = np.interp(at, s, d[:, 0]), np.interp(at, s, d[:, 1])
        k = min(int(np.searchsorted(s, at, side="right")) - 1, len(seg) - 1)
        hd = math.atan2(*(d[k + 1] - d[k])[::-1])
        _abox(lay, kind, look, x, y, float(np.interp(at, s, z)) - 0.2, P, 0.06, 0.06, h + 0.2, hd)
    for k in range(len(d) - 1):
        a, b = d[k], d[k + 1]
        t = (b - a) / max(seg[k], 1e-9)
        n = np.array([-t[1], t[0]])
        c = (a + b) / 2
        for zr in (h - 0.05, h * 0.45):
            for o in (n, -n):
                pts = [P(*(a + o * 0.025), z[k] + zr - 0.04), P(*(b + o * 0.025), z[k + 1] + zr - 0.04),
                       P(*(b + o * 0.025), z[k + 1] + zr + 0.04), P(*(a + o * 0.025), z[k] + zr + 0.04)]
                if o is n:
                    pts = pts[::-1]
                lay.look(kind, look, c[0], c[1], pts, np.array([*o, 0.0]), corners=False)


def painted_kerb(lay, d, z, P, block=1.0, kind="Walls"):
    """Black-and-white painted kerb blocks along d: 0.15 m wide, 0.15 m high, alternating every metre."""
    seg = np.linalg.norm(np.diff(d, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    for j, at in enumerate(np.arange(0, s[-1] - block * 0.5, block)):
        m = at + block / 2
        x, y = np.interp(m, s, d[:, 0]), np.interp(m, s, d[:, 1])
        k = min(int(np.searchsorted(s, m, side="right")) - 1, len(seg) - 1)
        hd = math.atan2(*(d[k + 1] - d[k])[::-1])
        _abox(lay, kind, "trim_black" if j % 2 else "steel_white", x, y, float(np.interp(m, s, z)) - 0.1,
              P, block - 0.02, 0.15, 0.25, hd)


POINT = {"milestone": milestone, "traffic_signals": traffic_signals, "bus_shelter": bus_shelter,
         "windsock": windsock, "phone_box": phone_box, "post_box": post_box, "lamp_post": lamp_post,
         "telegraph_pole": telegraph_pole, "memorial": memorial, "marshal_hut": marshal_hut,
         "marshal_post": marshal_post_board, "posts": marker_post, "posts_yellow": yellow_post}
# spacing of the items along an intermittent row, metres
EVERY_M = {"milestone": 25.0, "telegraph_pole": 55.0, "lamp_post": 35.0, "posts": 10.0, "posts_yellow": 6.0}
OFFSET_M = {"milestone": 1.0, "traffic_signals": 0.8, "bus_shelter": 2.2, "windsock": 4.0, "phone_box": 2.0,
            "post_box": 1.0, "lamp_post": 0.8, "telegraph_pole": 2.5, "memorial": 3.0, "marshal_hut": 3.0,
            "marshal_post": 2.5, "posts": 0.8, "posts_yellow": 0.8}
LINEAR = ("railings", "kerb_painted")


def hut_kind(notes: str, race_only: bool) -> str:
    n = notes.lower()
    if "caravan" in n:
        return "caravan"
    if "cabinet" in n:
        return "cabinet"
    if "stone" in n:
        return "stone"
    if "building" in n:
        return "building"
    return "hut"
