"""Small roadside items, modelled: Manx milestones, Mountain marker posts, traffic signals, the Bungalow tram-crossing
signals (lx_signal), bus shelters,
the Mountain windsock, marshal huts and posts, phone and post boxes, lamp posts, telegraph poles,
railings, painted kerbs, yellow posts and the Bob McIntyre memorial.

Placed by scenery.Scenery._log_items from data/roadside_reference.csv (film log + 2008 circuit guide),
and by the OSM furniture points (scenery.FURNITURE). Every model is built from atlas cells, so none adds
a material (except the race-day pole pads, in the existing `barrier_red_white` material). Sizes and colours are ESTIMATED (UK/Manx standard items; film frames for the windsock and
the marshal huts) unless a row gives a height.

Conventions: (x, y, z) is the foot of the item; `t` is the unit road direction; `f` is the unit vector
from the item towards the road (the side a sign or window faces).
"""
from __future__ import annotations
import math
import re
import numpy as np

from landmark_models import _abox, rect
import wear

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


SIGNAL_LIT = "green"        # aspect drawn lit (scenery.signals_lit); ESTIMATED: films show signals working on race day


def _disc(lay, look, ctr, o, n, z, r, P, sides=10):
    """Flat round lens facing `o` (unit 2-vector), centre ctr (2D) at height z."""
    ang = np.linspace(0, 2 * np.pi, sides + 1)[:-1]
    pts = [P(*(ctr + n * math.cos(a) * r), z + math.sin(a) * r) for a in ang]
    if np.cross(np.array([*n, 0.0]), np.array([0, 0, 1.0])) @ np.array([*o, 0.0]) < 0:
        pts = pts[::-1]
    lay.look(KIND, look, ctr[0], ctr[1], pts, np.array([*o, 0.0]), corners=False)


def _visor(lay, ctr, o, n, z, r, L, P, seg=6):
    """Tube visor over a lens: the upper 3/4 of a cylinder, `L` long, both faces drawn."""
    ang = np.linspace(-0.25 * np.pi, 1.25 * np.pi, seg + 1)
    for a0, a1 in zip(ang[:-1], ang[1:]):
        p = [ctr + n * math.cos(a0) * r, ctr + n * math.cos(a1) * r]
        zz = [z + math.sin(a0) * r, z + math.sin(a1) * r]
        q = [P(*p[0], zz[0]), P(*p[1], zz[1]), P(*(p[1] + o * L), zz[1] - 0.012), P(*(p[0] + o * L), zz[0] - 0.012)]
        mid = (a0 + a1) / 2
        nrm = np.array([*(n * math.cos(mid)), math.sin(mid)])
        lay.look(KIND, "trim_black", ctr[0], ctr[1], q, nrm, corners=False)
        lay.look(KIND, "trim_black", ctr[0], ctr[1], q[::-1], -nrm, corners=False)


def traffic_signals(lay, x, y, z, t, f, P, lit=None):
    """UK three-aspect signal (Chris 11 Dec: they were flat): grey 8-sided pole with a cap, and for each
    direction a black housing with depth on a short bracket, a backboard with a white border all round,
    round lenses with tube visors, one aspect lit (`lit`: red, amber, green or none), the others dark
    tinted glass. About 230 triangles. Sizes ESTIMATED (UK standard 200 mm aspects, 300 mm housing)."""
    lit = (lit or SIGNAL_LIT).lower()
    _octo(lay, "steel_grey", x, y, z - 0.2, z + 3.15, 0.057, P=P, sides=8)
    _octo(lay, "trim_black", x, y, z + 3.15, z + 3.22, 0.065, P=P, sides=8)
    hd = _hd(t)
    zh = z + 2.15                                       # foot of the housing
    c = np.array([x, y])
    for s in (-1, 1):                                   # one head facing each way along the road
        o = t * s
        n = np.array([-o[1], o[0]])
        q = c + o * 0.20                                # housing centre: in front of the pole on a bracket
        _abox(lay, KIND, "steel_grey", (c + o * 0.06)[0], (c + o * 0.06)[1], zh + 0.40, P, 0.10, 0.05, 0.12, hd)
        _abox(lay, KIND, "trim_black", q[0], q[1], zh, P, 0.22, 0.32, 0.96, hd)
        face = q + o * 0.11                             # front of the housing
        # backboard just behind the front face, white border on all four sides
        bb = q - o * 0.115                             # backboard behind the housing
        rect(lay, "trim_black", c, bb - n * 0.30, bb + n * 0.30, zh - 0.12, zh + 1.08, o, P, 0.0, KIND)
        rect(lay, "trim_black", c, bb + n * 0.30, bb - n * 0.30, zh - 0.12, zh + 1.08, -o, P, 0.0, KIND)
        for a, b, z0, z1 in ((-0.30, -0.255, zh - 0.12, zh + 1.08), (0.255, 0.30, zh - 0.12, zh + 1.08),
                             (-0.30, 0.30, zh - 0.12, zh - 0.075), (-0.30, 0.30, zh + 1.035, zh + 1.08)):
            rect(lay, "frame_white", c, bb + n * a, bb + n * b, z0, z1, o, P, 0.004, KIND)   # Furniture, not Buildings
        for k, (col, on) in enumerate((("green", "lamp_green"), ("amber", "lamp_amber"), ("red", "lamp_red"))):
            zc = zh + 0.18 + k * 0.30
            _disc(lay, on if lit == col else f"lens_{col}_off", face + o * 0.004, o, n, zc, 0.10, P)
            _visor(lay, face, o, n, zc, 0.115, 0.20, P)


def _panel(lay, look, c, n, o, quad, P, off=0.0, kind=KIND):
    """A flat polygon in the vertical plane through 2D point c, spanned by the horizontal unit n and up; quad is
    a list of (along n, height) corners. Faces `o` (the face fixes its own winding from the normal)."""
    pts = [P(*(c + n * u + o * off), h) for u, h in quad]
    lay.look(kind, look, c[0], c[1], pts, np.array([*o, 0.0]), corners=False)


def _chequer_border(lay, c, n, o, u0, u1, z0, z1, P, w=0.06, block=0.13, looks=("sign_red", "steel_white"), off=0.0):
    """A border of alternating red and white blocks round the rectangle u0..u1 (along n), z0..z1, `w` wide, facing o."""
    def run(a, b, fixed, horizontal, k0):
        L = b - a
        nb = max(1, int(round(L / block)))
        for k in range(nb):
            p, q = a + L * k / nb, a + L * (k + 1) / nb
            if horizontal:
                quad = [(p, fixed), (q, fixed), (q, fixed + w), (p, fixed + w)]
            else:
                quad = [(fixed, p), (fixed + w, p), (fixed + w, q), (fixed, q)]
            _panel(lay, looks[(k + k0) % 2], c, n, o, quad, P, off)
        return nb
    k = run(u0, u1, z0, True, 0)
    k += run(z0 + w, z1 - w, u1 - w, False, k)
    k += run(u0, u1, z1 - w, True, k)
    run(z0 + w, z1 - w, u0, False, k)


def _lx_assembly(lay, x, y, z, t, f, P, o, opposite=False):
    """Road signals at the Bungalow tram crossing (Snaefell Mountain Railway), facing traffic coming along -o.

    SEEN (2023 onboard 1028.3-1028.4 s, the post on the riders' left before the rails, 3x crops): a grey steel post
    cranked over at the top; on a bracket at its head two signal heads side by side, each a black three-lens housing
    on a black backboard with a red-and-white chequered border; under the crank a St Andrew's cross (white, red
    border) and under that a small blue plate. Since April 2022 the crossing is controlled by these lights (red when a
    tram crosses; Manx Radio 19 Apr 2022, 'Drivers now required to stop for red light while tram crosses'; flashing,
    Manx Radio 29 Mar 2024). Race day: no trams cross the road, so every lens is drawn dark.
    ESTIMATED: all sizes (UK 300 mm-lens housings, Traffic Signs Manual mounting heights), the colour of each dark
    lens (red, amber, red: not readable in the film), the plate's wording (not drawn). About 420 triangles.

    opposite: the assembly for traffic coming down from the Mountain (riders see its back). SEEN in the 2026 TT film
    (docs/film-2026-explained.md, shot 364 s, long lens from the junction): straight post, chequer-bordered head, the
    St Andrew's cross ON TOP of the post and a white KEEP CROSSING CLEAR plate under the heads (lettering as strokes)."""
    c = np.array([x, y])
    n = np.array([-o[1], o[0]])                          # across the face, horizontal
    lean = f * (0.0 if opposite else 0.3)                # the crank leans the heads out towards the road (seen)
    _octo(lay, "steel_grey", x, y, z - 0.2, z + 2.75, 0.057, P=P, sides=8)
    top = c + lean
    # cranked section: a short slanted tube from the post top to the bracket under the heads
    for k_ in range(4):
        a0, a1 = 2 * math.pi * k_ / 4 + math.pi / 4, 2 * math.pi * (k_ + 1) / 4 + math.pi / 4
        e0 = np.array([math.cos(a0), math.sin(a0)]) * 0.05
        e1 = np.array([math.cos(a1), math.sin(a1)]) * 0.05
        lay.look(KIND, "steel_grey", x, y, [P(*(c + e0), z + 2.75), P(*(c + e1), z + 2.75), P(*(top + e1), z + 3.15),
                                            P(*(top + e0), z + 3.15)], np.array([*(e0 + e1), 0.0]), corners=False)
    zh = z + 3.38                                          # foot of the backboards
    # the post carries on up between the two heads (seen: a light vertical between them), with short arms to each
    _octo(lay, "steel_grey", top[0], top[1], z + 3.15, zh + (1.75 if opposite else 1.10), 0.05, P=P, sides=6)
    for zb in (zh + 0.15, zh + 0.95):
        _abox(lay, KIND, "steel_grey", top[0], top[1], zb, P, 0.06, 0.70, 0.06, _hd(o))
    for s in (-1, 1):
        q = top + n * s * 0.33                             # head centre
        _abox(lay, KIND, "trim_black", q[0], q[1], zh + 0.08, P, 0.22, 0.34, 1.0, _hd(o))
        face = q + o * 0.11
        bb = q - o * 0.10                                  # backboard behind the housing
        _panel(lay, "trim_black", bb, n, o, [(-0.30, zh), (0.30, zh), (0.30, zh + 1.16), (-0.30, zh + 1.16)], P)
        _panel(lay, "trim_black", bb, n, -o, [(-0.30, zh), (0.30, zh), (0.30, zh + 1.16), (-0.30, zh + 1.16)], P)
        _chequer_border(lay, bb, n, o, -0.30, 0.30, zh, zh + 1.16, P, off=0.004)
        for k, col in enumerate(("red", "amber", "red")):  # top to bottom; all dark on race day
            zc = zh + 0.90 - k * 0.32
            _disc(lay, f"lens_{col}_off", face + o * 0.004, o, n, zc, 0.10, P)
            _visor(lay, face, o, n, zc, 0.115, 0.18, P)
    # St Andrew's cross (UK level-crossing cross: white arms with a red border), centred on the post
    cc, zc, L, Wd = top + o * 0.07, (zh + 1.45) if opposite else (z + 2.48), 0.36, 0.12   # arm half-length, width
    for ang in (math.radians(32), math.radians(-32)):
        ca, sa = math.cos(ang), math.sin(ang)
        for look, wd, ln, off in (("sign_red", Wd, L, 0.0), ("steel_white", Wd - 0.05, L - 0.04, 0.003)):
            hw = wd / 2
            quad = [(-ln * ca + hw * sa, zc - ln * sa - hw * ca), (ln * ca + hw * sa, zc + ln * sa - hw * ca),
                    (ln * ca - hw * sa, zc + ln * sa + hw * ca), (-ln * ca - hw * sa, zc - ln * sa + hw * ca)]
            _panel(lay, look, cc, n, o, quad, P, off + (0.006 if ang < 0 else 0.0))
            if look == "sign_red":
                _panel(lay, "steel_grey", cc, n, -o, quad, P, 0.004)    # the back, just behind (off runs along -o)
    if opposite:                                           # KEEP CROSSING CLEAR: white plate, black lettering
        pc = c + o * 0.07
        quad = [(-0.30, z + 2.45), (0.30, z + 2.45), (0.30, z + 2.95), (-0.30, z + 2.95)]
        _panel(lay, "steel_white", pc, n, o, quad, P)
        _panel(lay, "steel_grey", pc, n, -o, quad, P, 0.004)
        for zs in (z + 2.53, z + 2.67, z + 2.81):
            _strokes(lay, "trim_black", c, pc + o * 0.004, n, o, zs, 0.46, 0.07, P, n=3)
        return
    # small blue plate under the cross (wording not legible in the film; not drawn)
    pc = c + o * 0.07
    _panel(lay, "sign_blue", pc, n, o, [(-0.21, z + 1.86), (0.21, z + 1.86), (0.21, z + 2.22), (-0.21, z + 2.22)], P)
    _panel(lay, "steel_grey", pc, n, -o, [(-0.21, z + 1.86), (0.21, z + 1.86), (0.21, z + 2.22), (-0.21, z + 2.22)], P, 0.004)
    _strokes(lay, "steel_white", c, pc + o * 0.004, n, o, z + 1.95, 0.32, 0.045, P, n=3)
    _strokes(lay, "steel_white", c, pc + o * 0.004, n, o, z + 2.07, 0.32, 0.045, P, n=3)


def lx_signal(lay, x, y, z, t, f, P):
    """Tram-crossing road signals facing the riders (traffic going the course's way)."""
    _lx_assembly(lay, x, y, z, t, f, P, -np.asarray(t, float))


def lx_signal_back(lay, x, y, z, t, f, P):
    """The same assembly for traffic coming the other way: the riders see its back."""
    _lx_assembly(lay, x, y, z, t, f, P, np.asarray(t, float), opposite=True)


def _lx_head(lay, q, o, n, zh, P):
    """One tram-crossing signal head at q (plan), facing o, its backboard's foot at zh: a black three-lens housing on a
    black backboard with a red-and-white chequered border, the lenses dark (race day), as _lx_assembly draws each head."""
    _abox(lay, KIND, "trim_black", q[0], q[1], zh + 0.08, P, 0.22, 0.34, 1.0, _hd(o))
    face = q + o * 0.11
    bb = q - o * 0.10
    _panel(lay, "trim_black", bb, n, o, [(-0.30, zh), (0.30, zh), (0.30, zh + 1.16), (-0.30, zh + 1.16)], P)
    _panel(lay, "trim_black", bb, n, -o, [(-0.30, zh), (0.30, zh), (0.30, zh + 1.16), (-0.30, zh + 1.16)], P)
    _chequer_border(lay, bb, n, o, -0.30, 0.30, zh, zh + 1.16, P, off=0.004)
    for k, col in enumerate(("red", "amber", "red")):
        zc = zh + 0.90 - k * 0.32
        _disc(lay, f"lens_{col}_off", face + o * 0.004, o, n, zc, 0.10, P)
        _visor(lay, face, o, n, zc, 0.115, 0.18, P)


def _lx_cross(lay, cc, o, n, zc, P):
    """The St Andrew's cross (white arms, red border), its back grey, centred at cc, zc, facing o."""
    L, Wd = 0.36, 0.12
    for ang in (math.radians(32), math.radians(-32)):
        ca, sa = math.cos(ang), math.sin(ang)
        for look, wd, ln, off in (("sign_red", Wd, L, 0.0), ("steel_white", Wd - 0.05, L - 0.04, 0.003)):
            hw = wd / 2
            quad = [(-ln * ca + hw * sa, zc - ln * sa - hw * ca), (ln * ca + hw * sa, zc + ln * sa - hw * ca),
                    (ln * ca - hw * sa, zc + ln * sa + hw * ca), (-ln * ca - hw * sa, zc - ln * sa + hw * ca)]
            _panel(lay, look, cc, n, o, quad, P, off + (0.006 if ang < 0 else 0.0))
            if look == "sign_red":
                _panel(lay, "steel_grey", cc, n, -o, quad, P, 0.004)


def _lx_keep_clear(lay, c, z, o, n, P):
    """KEEP CROSSING CLEAR: a white plate 0.6 x 0.5 m from z up, black lettering as strokes, its back grey."""
    pc = c + o * 0.07
    quad = [(-0.30, z), (0.30, z), (0.30, z + 0.5), (-0.30, z + 0.5)]
    _panel(lay, "steel_white", pc, n, o, quad, P)
    _panel(lay, "steel_grey", pc, n, -o, quad, P, 0.004)
    for zs in (z + 0.08, z + 0.22, z + 0.36):
        _strokes(lay, "trim_black", c, pc + o * 0.004, n, o, zs, 0.46, 0.07, P, n=3)


def _lx_stacked(lay, x, y, z, t, f, P, o, opposite=False):
    """The Bungalow tram-crossing signals as the films of 2022 and 2025 show them (T-103, data/roadside_reference.csv rows
    lx_signal_stacked / lx_signal_back_one, switch scenery.bungalow_signals_t103).
    Riders' signal (facing -t): SEEN 2022 car film 2,742.5 s, June 2025 Mountain film 315.0 s, April 2025 360 lap
    3,145.0 s: one straight grey post, two heads ONE ABOVE THE OTHER (not side by side), each a black three-lens housing
    on a chequer-bordered backboard, the St Andrew's cross between them (2022) and a white KEEP CROSSING CLEAR plate
    below (2022). Other way (riders see its back): SEEN 2022 car film 2,743.5 s, 360 lap 3,146.0 s: a straight post, one
    head, the cross on top, a plate below. ESTIMATED: the heights (the riders' post about 5.3 m, read off the June 2025
    frame against a 1.16 m backboard), every size; lenses dark (no tram crosses on race day). About 330 triangles
    (riders') and 190 (other way)."""
    c = np.array([x, y])
    n = np.array([-o[1], o[0]])
    if opposite:
        _octo(lay, "steel_grey", x, y, z - 0.2, z + 4.15, 0.057, P=P, sides=8)
        q = c + o * 0.12
        _lx_head(lay, q, o, n, z + 2.95, P)
        _lx_cross(lay, c + o * 0.07, o, n, z + 4.45, P)
        _abox(lay, KIND, "steel_grey", x, y, z + 4.15, P, 0.06, 0.06, 0.15, _hd(o))
        _lx_keep_clear(lay, c, z + 2.3, o, n, P)
        return
    _octo(lay, "steel_grey", x, y, z - 0.2, z + 5.35, 0.057, P=P, sides=8)
    q = c + o * 0.12
    for zh in (z + 2.50, z + 4.15):
        _lx_head(lay, q, o, n, zh, P)
    _lx_cross(lay, c + o * 0.07, o, n, z + 3.90, P)
    _lx_keep_clear(lay, c, z + 1.85, o, n, P)


def lx_signal_stacked(lay, x, y, z, t, f, P):
    """T-103: the riders' tram-crossing signal, heads one above the other (_lx_stacked)."""
    _lx_stacked(lay, x, y, z, t, f, P, -np.asarray(t, float))


def lx_signal_back_one(lay, x, y, z, t, f, P):
    """T-103: a tram-crossing signal for the other way, one head, the cross on top (_lx_stacked); the riders see its back."""
    _lx_stacked(lay, x, y, z, t, f, P, np.asarray(t, float), opposite=True)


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


def masonry_shelter(lay, x, y, z, t, f, P, h=2.3, w=3.2, d=1.5, look="render_cream", roof="slate_grey"):
    """A solid bus shelter open to the road (landmark pass F; SEEN 2023 onboard 566.8 s, Ballaugh 27,565 R: a
    cream-painted block shelter at the pavement with an open front and a timetable case; 58,474 R a small stone one):
    a back wall and two end walls 0.2 m thick, a flat slab roof with a small overhang, a bench inside, the timetable
    case on an end wall. ESTIMATED: every size."""
    c = np.array([x, y])
    hd = _hd(t)
    back = c - f * (d / 2 - 0.1)
    _abox(lay, KIND, look, back[0], back[1], z - 0.15, P, w, 0.2, h + 0.15, hd)
    for sgn in (-1, 1):
        e = c + t * sgn * (w / 2 - 0.1)
        _abox(lay, KIND, look, e[0], e[1], z - 0.15, P, 0.2, d, h + 0.15, hd)
    _abox(lay, KIND, roof, c[0], c[1], z + h, P, w + 0.3, d + 0.35, 0.14, hd)
    q = back + f * 0.3
    _abox(lay, KIND, "timber_dark", q[0], q[1], z + 0.45, P, w * 0.75, 0.35, 0.06, hd)
    tc = c + t * (w / 2 - 0.21) + f * 0.2
    _abox(lay, KIND, "trim_black", tc[0], tc[1], z + 1.2, P, 0.05, 0.6, 0.8, hd)


def windsock(lay, x, y, z, t, f, P, h=6.0, wind=(0.7, 0.7), colours=("sign_red", "steel_white")):
    """Mast with a red and white windsock blowing downwind (prevailing south-westerly). colours: the two band looks
    (the Mountain socks in the 2023 film are orange and white: lamp_amber)."""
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
        look = colours[k % 2]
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
    if kind_of in ("sentry", "sentry_white"):
        sentry_box(lay, x, y, z, t, f, P, k, wall="steel_white" if kind_of == "sentry_white" else "timber_dark")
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


SENTRY_V2 = [False]   # config/dressing.yaml race_day.slice4.sentry_box (T-105 slice 4), set by dressing.Dressing


def sentry_box(lay, x, y, z, t, f, P, kind="RaceDay", w=1.0, d=0.85, h=2.25, wall="timber_dark"):
    """The Mountain's marshal sentry box (0.19.0; review-v0.18.0 finding 7): a narrow upright timber shelter, open to
    the road, with a bench seat, on a low concrete plinth. SEEN 2023 onboard s_52120 (1076.6 s, true station 52,130):
    about as wide as the bend sign's yellow backing board beside it (about 1 m), about twice the seated marshal's
    height, open-fronted, weathered dark timber, on a slab. ESTIMATED: every size. About 70 triangles (the 2.4 m hut
    it replaces about 60)."""
    if SENTRY_V2[0]:
        return sentry_box_v2(lay, x, y, z, t, f, P, kind=kind, wall=wall)
    c = np.array([x, y])
    hd = _hd(t)
    z0 = z + 0.12
    _abox(lay, kind, "concrete", x, y, z - 0.15, P, w + 0.3, d + 0.35, 0.27, hd)          # slab
    b = c - f * (d / 2 - 0.04)
    _abox(lay, kind, wall, b[0], b[1], z0, P, w, 0.08, h, hd)                              # back
    for sg in (-1.0, 1.0):                                                                  # sides
        q = c + t * sg * (w / 2 - 0.04)
        _abox(lay, kind, wall, q[0], q[1], z0, P, 0.08, d, h, hd)
    q = c + f * 0.05
    _abox(lay, kind, "felt_dark", q[0], q[1], z0 + h, P, w + 0.12, d + 0.2, 0.08, hd)       # roof, a little over the front
    q = c - f * (d / 2 - 0.25)
    _abox(lay, kind, "timber_dark", q[0], q[1], z0 + 0.42, P, w - 0.16, 0.34, 0.05, hd)     # bench


def sentry_box_v2(lay, x, y, z, t, f, P, kind="RaceDay", w=1.25, d=1.0, h=2.3, wall="timber_dark"):
    """The marshals' sentry box as the films show it (T-105 slice 4, race_day.slice4.sentry_box): SEEN 2023 onboard
    1,237.0-1,237.5 s (Governor's approach, 59,806 L, crops in work/race_dressing_4/f): a dark stained timber box of
    vertical boards about 1.2-1.3 m wide and 2.3 m high on the grass, its front to the road open above a waist-high
    boarded front with a ledge (the marshal stands in it, a white sheet on the ledge), a tall window opening in the side
    that faces the oncoming riders (the marshal's orange seen through it), a flat felt roof falling to the back with a
    small overhang and a fascia board. ESTIMATED: every size, the board pitch (0.15 m), the back side's window.
    Built from boxes: the corner posts, the back and the two sides cut round their window, the low front and ledge, a
    lintel, the roof and fascia, cover strips on the boards (the boards' joints catch the light), a plinth. About 330
    triangles; kind RaceDay (solid). `w` along the road, `d` toward it (f)."""
    c = np.array([x, y])
    t = np.asarray(t, float) / max(np.linalg.norm(t), 1e-9)
    f = np.asarray(f, float) / max(np.linalg.norm(f), 1e-9)
    hd = _hd(t)
    z0 = z + 0.08
    th = 0.05                                                     # board thickness
    _abox(lay, kind, "concrete", x, y, z - 0.15, P, w + 0.16, d + 0.16, 0.23, hd)                       # plinth
    for su in (-1.0, 1.0):                                         # corner posts
        for sf_ in (-1.0, 1.0):
            q = c + t * su * (w / 2 - 0.04) + f * sf_ * (d / 2 - 0.04)
            _abox(lay, kind, wall, q[0], q[1], z0, P, 0.08, 0.08, h, hd)
    b = c - f * (d / 2 - th / 2)
    _abox(lay, kind, wall, b[0], b[1], z0, P, w - 0.1, th, h, hd)                                         # back
    wz0, wz1 = 1.15, 1.95                                         # side window, sill and head heights
    for su in (-1.0, 1.0):                                         # sides: boarded, a window opening in the upper half
        q = c + t * su * (w / 2 - th / 2)
        _abox(lay, kind, wall, q[0], q[1], z0, P, th, d - 0.1, wz0, hd)                                    # below the window
        _abox(lay, kind, wall, q[0], q[1], z0 + wz1, P, th, d - 0.1, h - wz1, hd)                          # above it
        qb = q - f * (d / 2 - 0.2)                                                                           # the back jamb
        _abox(lay, kind, wall, qb[0], qb[1], z0 + wz0, P, th, 0.3, wz1 - wz0, hd)
        _abox(lay, kind, "timber_dark", q[0], q[1], z0 + wz0 - 0.04, P, th + 0.06, d - 0.1, 0.04, hd)     # sill
    fr = c + f * (d / 2 - th / 2)
    _abox(lay, kind, wall, fr[0], fr[1], z0, P, w - 0.1, th, 1.0, hd)                                     # low front
    lg = c + f * (d / 2 - 0.12)
    _abox(lay, kind, "timber_dark", lg[0], lg[1], z0 + 1.0, P, w - 0.1, 0.3, 0.04, hd)                   # ledge
    _abox(lay, kind, wall, fr[0], fr[1], z0 + h - 0.28, P, w - 0.1, th, 0.28, hd)                        # lintel
    # cover strips on the boards: the two sides and the back, every 0.15 m, standing 1.5 cm proud
    for k in range(1, int((d - 0.1) / 0.15)):
        for su in (-1.0, 1.0):
            q = c + t * su * (w / 2 + 0.008) + f * (-(d / 2 - 0.05) + k * 0.15)
            for z_a, z_b in ((0.0, wz0), (wz1, h)):
                _abox(lay, kind, wall, q[0], q[1], z0 + z_a, P, 0.016, 0.03, z_b - z_a, hd, top=False)
    for k in range(1, int((w - 0.1) / 0.15)):
        q = c - f * (d / 2 + 0.008) + t * (-(w / 2 - 0.05) + k * 0.15)
        _abox(lay, kind, wall, q[0], q[1], z0, P, 0.03, 0.016, h, hd, top=False)
    # the roof: a felt slab falling 0.1 m to the back, 0.15 m over the front and 0.08 m over the sides, with a fascia
    zf_, zb_ = z0 + h + 0.12, z0 + h + 0.02
    ov_f, ov_s, ov_b = 0.15, 0.08, 0.06
    corners = [c + t * su * (w / 2 + ov_s) + f * sf_ for su, sf_ in ((-1, -(d / 2 + ov_b)), (1, -(d / 2 + ov_b)), (1, d / 2 + ov_f), (-1, d / 2 + ov_f))]
    zz = [zb_, zb_, zf_, zf_]
    top_ = [P(*corners[k], zz[k] + 0.05) for k in range(4)]
    bot_ = [P(*corners[k], zz[k]) for k in range(4)]
    up = np.array([*(-f * 0.1), 1.0])
    if np.cross(np.r_[t, 0], np.r_[f, 0])[2] < 0:
        lay.look(kind, "felt_dark", x, y, top_[::-1], up, corners=False)
        lay.look(kind, "felt_dark", x, y, bot_, -up, corners=False)
    else:
        lay.look(kind, "felt_dark", x, y, top_, up, corners=False)
        lay.look(kind, "felt_dark", x, y, bot_[::-1], -up, corners=False)
    for k in range(4):                                             # the roof's edges: a fascia board 0.12 m deep
        j = (k + 1) % 4
        nn = np.array([*((corners[k] + corners[j]) / 2 - c), 0.0])
        lay.look(kind, wall, x, y, [P(*corners[k], zz[k] - 0.07), P(*corners[j], zz[j] - 0.07),
                                    P(*corners[j], zz[j] + 0.05), P(*corners[k], zz[k] + 0.05)], nn)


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


def lamp_post(lay, x, y, z, t, f, P, h=8.0, kind=KIND):
    """Street lamp: tapered galvanised column, raked arm over the road, flat LED lantern (lamp_head)."""
    lamp_head(lay, x, y, z, t, f, P, "column", kind, h)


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


def post_board_look(notes):
    """The board colour and its lettering for a film marshal-post row (T-105): 'red board with yellow lettering' (2023
    onboard 144.8 s), 'red board' (195.1 s, 506.3 s), 'orange board' (1162.5 s), 'yellow-black board' (233.4 s), 'green
    box' (531.3 s), else white with black lettering (as before). SEEN: the colour words in the notes."""
    n = (notes or "").lower()
    if re.search(r"yellow[ -/]*(and )?black", n):
        return "banner_yellow", "trim_black"
    if re.search(r"\bred\b|orange", n) and "red-and-white" not in n and "red and white" not in n and "red/white" not in n:
        return "sign_red", ("banner_yellow" if "yellow" in n else "score_white")
    if "green" in n:
        return "metal_green", "score_white"
    return "frame_white", "trim_black"


def marshal_post_board(lay, x, y, z, t, f, P, look=None):
    """Race-day marshal post: a board on two posts with a red flag box and a timber bench. look: (board, lettering)
    looks from post_board_look (T-105, race_day.models.post_colour), None = white with black lettering, as before."""
    c = np.array([x, y])
    hd = _hd(t)
    board, ink = look or ("frame_white", "trim_black")
    for s in (-1, 1):
        q = c + t * s * 0.9
        _abox(lay, "RaceDay", "pole_wood", q[0], q[1], z - 0.2, P, 0.1, 0.1, 2.2, hd)
    q = c + f * 0.07                                  # 25 mm board in front of the posts
    _abox(lay, "RaceDay", board, q[0], q[1], z + 1.4, P, 2.0, 0.025, 0.6, hd)
    _strokes(lay, ink, c, c + f * 0.0825, t, f, z + 1.5, 1.4, 0.4, P, n=4, kind="RaceDay")
    q = c - f * 0.8
    _abox(lay, "RaceDay", "sign_red", q[0], q[1], z, P, 0.8, 0.5, 0.7, hd)
    q = c - f * 1.6
    _abox(lay, "RaceDay", "pole_wood", q[0], q[1], z + 0.42, P, 1.8, 0.35, 0.05, hd)


def flag_panel(lay, x, y, z, t, f, P):
    """Digital red-flag panel (fitted 2020s): a dark 1 m square screen in a grey cabinet with a sun hood, on a post.
    t runs along the road, f points at it; the screen faces oncoming riders (-t)."""
    c = np.array([x, y])
    hd = _hd(t)
    _abox(lay, "RaceDay", "metal_grey", c[0], c[1], z - 0.2, P, 0.1, 0.1, 3.0, hd)
    q = c - t * 0.12                                  # cabinet 0.2 m deep, clamped to the post
    _abox(lay, "RaceDay", "metal_grey", q[0], q[1], z + 1.95, P, 0.2, 1.1, 1.1, hd)
    q = c - t * 0.22                                  # the screen, inset in the front frame
    rect(lay, "trim_black", q, q - f * 0.48, q + f * 0.48, z + 2.0, z + 3.0, -t, P, 0.004, "RaceDay")
    q = c - t * 0.29                                  # sun hood over the screen
    _abox(lay, "RaceDay", "metal_grey", q[0], q[1], z + 3.05, P, 0.34, 1.16, 0.035, hd)
    for k in (-1, 1):                                 # hood cheeks
        e = q + f * k * 0.565
        _abox(lay, "RaceDay", "metal_grey", e[0], e[1], z + 2.75, P, 0.30, 0.03, 0.30, hd)


# ---------------------------------------------------------------------- items along a stretch
def railings(lay, d, z, P, look="steel_white", h=1.05, post_every=2.0, kind="Walls", bars=0.0, hoops=0.0):
    """Railings along the points d (n x 2) at ground heights z: square posts, top and mid rails.
    bars > 0: vertical-bar iron railings instead (Braddan Bridge, 2023 onboard 74.7 s): a bar every `bars` metres from
    a bottom rail to the top rail, 20 mm square, standing 0.06 m proud of the top rail; no mid rail.
    hoops > 0: a row of overlapping half-hoops on the top rail, each `hoops` metres across, starting every hoops / 2
    (Ballaugh Bridge, 2023 onboard 564.4-564.7 s: the parapet railings' looped top; landmark pass F)."""
    seg = np.linalg.norm(np.diff(d, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    if s[-1] < 1.0:
        return
    if hoops > 0:
        r_ = hoops / 2
        for at in np.arange(0.0, s[-1] - hoops + 0.01, hoops / 2):
            k = min(int(np.searchsorted(s, at + r_, side="right")) - 1, len(seg) - 1)
            t = (d[k + 1] - d[k]) / max(seg[k], 1e-9)
            n = np.array([-t[1], t[0]])
            c = np.array([np.interp(at + r_, s, d[:, 0]), np.interp(at + r_, s, d[:, 1])])
            zc = float(np.interp(at + r_, s, z)) + h - 0.05
            angs = np.linspace(math.pi, 0.0, 6)
            for a0, a1 in zip(angs[:-1], angs[1:]):
                p0, p1 = c + t * r_ * math.cos(a0), c + t * r_ * math.cos(a1)
                z0, z1 = zc + r_ * 0.6 * math.sin(a0), zc + r_ * 0.6 * math.sin(a1)
                for o in (n, -n):
                    pts = [P(*(p0 + o * 0.01), z0 - 0.012), P(*(p1 + o * 0.01), z1 - 0.012),
                           P(*(p1 + o * 0.01), z1 + 0.012), P(*(p0 + o * 0.01), z0 + 0.012)]
                    if o is n:
                        pts = pts[::-1]
                    lay.look(kind, look, c[0], c[1], pts, np.array([*o, 0.0]), corners=False)
    for at in np.arange(0, s[-1] + 0.01, post_every):
        x, y = np.interp(at, s, d[:, 0]), np.interp(at, s, d[:, 1])
        k = min(int(np.searchsorted(s, at, side="right")) - 1, len(seg) - 1)
        hd = math.atan2(*(d[k + 1] - d[k])[::-1])
        _abox(lay, kind, look, x, y, float(np.interp(at, s, z)) - 0.2, P, 0.06, 0.06, h + 0.2, hd)
    if bars > 0:
        for at in np.arange(bars / 2, s[-1], bars):
            k = min(int(np.searchsorted(s, at, side="right")) - 1, len(seg) - 1)
            t = (d[k + 1] - d[k]) / max(seg[k], 1e-9)
            q = np.array([np.interp(at, s, d[:, 0]), np.interp(at, s, d[:, 1])])
            zb_, zt_ = float(np.interp(at, s, z)) + 0.08, float(np.interp(at, s, z)) + h + 0.06
            for o in (np.array([-t[1], t[0]]), np.array([t[1], -t[0]])):        # a face to each side of the run
                a_, b_ = q - t * 0.01 + o * 0.01, q + t * 0.01 + o * 0.01
                pts = [P(*a_, zb_), P(*b_, zb_), P(*b_, zt_), P(*a_, zt_)]
                if o[0] == -t[1] and o[1] == t[0]:
                    pts = pts[::-1]
                lay.look(kind, look, q[0], q[1], pts, np.array([*o, 0.0]), corners=False)
    for k in range(len(d) - 1):
        a, b = d[k], d[k + 1]
        t = (b - a) / max(seg[k], 1e-9)
        n = np.array([-t[1], t[0]])
        c = (a + b) / 2
        for zr in ((h - 0.05, 0.1) if bars > 0 else (h - 0.05, h * 0.45)):
            for o in (n, -n):
                pts = [P(*(a + o * 0.025), z[k] + zr - 0.04), P(*(b + o * 0.025), z[k + 1] + zr - 0.04),
                       P(*(b + o * 0.025), z[k + 1] + zr + 0.04), P(*(a + o * 0.025), z[k] + zr + 0.04)]
                if o is n:
                    pts = pts[::-1]
                lay.look(kind, look, c[0], c[1], pts, np.array([*o, 0.0]), corners=False)


def rail_piers(lay, d, z, P, h=1.6, every=3.2, size=0.55, look="stone_manx", kind="Walls"):
    """Square stone piers with a cap along a run of railings, one every `every` metres and at both ends (St Ninian's
    High School, Bray Hill: dark slate piers about 1.6 m between blue railing panels; 2023 onboard 22.3-23.2 s).
    SEEN: that there are piers, their stone. ESTIMATED: spacing, size. Returns the number drawn."""
    seg = np.linalg.norm(np.diff(d, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    if s[-1] < 2.0:
        return 0
    n = max(1, int(round(s[-1] / every)))
    for at in np.linspace(0, s[-1], n + 1):
        x, y = np.interp(at, s, d[:, 0]), np.interp(at, s, d[:, 1])
        k = min(int(np.searchsorted(s, at, side="right")) - 1, len(seg) - 1)
        hd = math.atan2(*(d[k + 1] - d[k])[::-1])
        z0 = float(np.interp(at, s, z))
        _abox(lay, kind, look, x, y, z0 - 0.3, P, size, size, h + 0.3, hd, top=False)
        _abox(lay, kind, look, x, y, z0 + h, P, size + 0.1, size + 0.1, 0.1, hd)
    return n + 1


def painted_kerb(lay, d, z, P, block=1.0, kind="Walls", top=0.15):
    """Black-and-white painted kerb blocks along d: 0.15 m wide, alternating every metre, their top `top` metres above
    z (0.15 by default; T-061: a scalar or one value per point of d, so a run can sit over the corridor's own raised
    kerb where it has a pavement, its top just above the kerb's). Each block reaches 0.1 m below z."""
    seg = np.linalg.norm(np.diff(d, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    top = np.broadcast_to(np.asarray(top, float), (len(d),))
    for j, at in enumerate(np.arange(0, s[-1] - block * 0.5, block)):
        m = at + block / 2
        x, y = np.interp(m, s, d[:, 0]), np.interp(m, s, d[:, 1])
        k = min(int(np.searchsorted(s, m, side="right")) - 1, len(seg) - 1)
        hd = math.atan2(*(d[k + 1] - d[k])[::-1])
        _abox(lay, kind, "trim_black" if j % 2 else "steel_white", x, y, float(np.interp(m, s, z)) - 0.1,
              P, block - 0.02, 0.15, float(np.interp(m, s, top)) + 0.1, hd)


# point kinds placed on a junction layout's tarmac at the pad's own height (scenery._log_items, T-103): the Bungalow's
# tram-crossing signals, added with scenery.bungalow_signals_t103 (every other kind stands on the ground, as before)
ON_PADS = {"lx_signal_stacked", "lx_signal_back_one"}

POINT = {"milestone": milestone, "traffic_signals": traffic_signals, "lx_signal": lx_signal,
         "lx_signal_back": lx_signal_back, "lx_signal_stacked": lx_signal_stacked, "lx_signal_back_one": lx_signal_back_one, "bus_shelter": bus_shelter, "masonry_shelter": masonry_shelter,
         "windsock": windsock, "phone_box": phone_box, "post_box": post_box, "lamp_post": lamp_post,
         "telegraph_pole": telegraph_pole, "memorial": memorial, "marshal_hut": marshal_hut,
         "marshal_post": marshal_post_board, "posts": marker_post, "posts_yellow": yellow_post}
# spacing of the items along an intermittent row, metres
EVERY_M = {"milestone": 25.0, "telegraph_pole": 55.0, "lamp_post": 35.0, "posts": 10.0, "posts_yellow": 6.0}
OFFSET_M = {"milestone": 1.0, "traffic_signals": 0.8, "lx_signal": 1.6, "lx_signal_back": 1.6, "lx_signal_stacked": 1.6, "lx_signal_back_one": 1.6, "bus_shelter": 2.2, "windsock": 4.0, "phone_box": 2.0,
            "post_box": 1.0, "lamp_post": 0.8, "telegraph_pole": 2.5, "memorial": 3.0, "marshal_hut": 3.0,
            "marshal_post": 2.5, "posts": 0.8, "posts_yellow": 0.8}
LINEAR = ("railings", "kerb_painted")


def hut_kind(notes: str, race_only: bool) -> str:
    n = notes.lower()
    if "sentry" in n:
        # a white-painted box (Creg-ny-Baa approach 55,347 R: 2023 onboard 1141.4 s) is the same shelter in white
        return "sentry_white" if "white" in n else "sentry"
    if "caravan" in n:
        return "caravan"
    if "cabinet" in n:
        return "cabinet"
    if "stone" in n:
        return "stone"
    if "building" in n:
        return "building"
    return "hut"


# ---------------------------------------------------------------------- v12 dressing models
def lamp_style(lay, x, y, z, t, f, P, style="column", kind="Poles"):
    """Street lamps by area. column: 8 m galvanised column, short arm, flat LED lantern (Douglas).
    column6: 6 m column with a slim post-top lantern (villages). swan: old concrete column with a
    swan-neck arm (Manx villages). heritage: black cast column with a lantern on a crook (Ramsey)."""
    lamp_head(lay, x, y, z, t, f, P, style, kind)       # v16r: modelled arms and lanterns (was boxes)


def wires(lay, a, b, za, zb, P, sag=0.5, n_wires=2, kind="Wires"):
    """Overhead wires between two pole tops: thin crossed strips that sag between the poles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = float(np.linalg.norm(d))
    if L < 1:
        return
    t = d / L
    nrm = np.array([-t[1], t[0]])
    seg = 4
    for w in range(n_wires):
        off = (w - (n_wires - 1) / 2) * 0.55
        pa, pb = a + nrm * off, b + nrm * off
        pts = []
        for k in range(seg + 1):
            s = k / seg
            xy = pa + (pb - pa) * s
            zz = za + (zb - za) * s - sag * 4 * s * (1 - s) - 0.15 * w
            pts.append((xy, zz))
        c = (pa + pb) / 2
        for k in range(seg):
            (p0, z0), (p1, z1) = pts[k], pts[k + 1]
            hw = 0.018
            lay.look(kind, "trim_black", c[0], c[1], [P(*p0, z0 - hw), P(*p1, z1 - hw), P(*p1, z1 + hw), P(*p0, z0 + hw)],
                     np.array([*nrm, 0.0]), corners=False)
            lay.look(kind, "trim_black", c[0], c[1], [P(*(p0 - nrm * hw), z0), P(*(p1 - nrm * hw), z1), P(*(p1 + nrm * hw), z1),
                                                      P(*(p0 + nrm * hw), z0)], np.array([0, 0, 1.0]), corners=False)


POLE_PAD = dict(radius=0.22, band_m=0.5, sides=6)   # ESTIMATED from film frames (Bray Hill, Ballaugh lamp posts)


def bale_wrap(lay, x, y, z, t, f, P, h=1.8, rng=None, look=None, cap=1.6):
    """Race-day padding round a pole or lamp beside the road: a padded sleeve in red and white bands.
    Seen in the films (docs/knowledge.md, "Known facts"): poles are padded red-white, not straw-baled; the
    earlier 1.3 x 1.1 x 1.8 m block in a flat atlas colour read as a plain cube (Run 12 stills). The
    `barrier_red_white` material stripes along U every metre, so U runs up the sleeve scaled to `band_m`.
    Eight sides and a top: 9 faces. Name kept so the dressing callers stay as they are.
    v16r (capture review, c009_008, c014_022: "striped pillars 2 m wide and 4 m high"): the stripe texture is
    laid in metres along each face by the OBJ writer, so the bands came out upright and a metre wide. The sleeve
    is now three bands in the atlas (red, white, red, each `band_m` high), 0.22 m in radius and 1.5 m high: the
    size of the pads in film 2023 (under 1 m wide).
    cap (furniture audit 13 Dec): the tallest sleeve drawn; 1.6 m as before, the street lamps pass the film's height
    (the Motul pads on Quarterbridge Road stand about 2 m, 2023 film 36.5-66 s)."""
    r, n = POLE_PAD["radius"], POLE_PAD["sides"]
    # race_day.models.pole_pad (T-105; the audit of 19 Dec: "8-sided sleeve", "a tall square red column" at
    # Quarterbridge): twelve sides lit smooth, so the foam sleeve reads round. false = six flat sides, as 0.40.5
    if race_models().get("pole_pad", False):
        n = 12
    h = min(h, cap)
    if wear.on("pads"):          # 0.20.0: worn, dirty pads from the race_pad atlas (config/materials.yaml ageing.pads)
        if look and look != "banded":
            colour = {"sign_red": "red", "post_red": "red", "sign_blue": "blue", "seat_blue": "blue",
                      "steel_white": "white", "frame_white": "white", "trim_black": "black"}.get(look, "red")
        elif look == "banded":
            colour = "banded"
        else:
            colour = ("banded", "blue", "red")[int(abs(x * 3.1 + y * 1.7)) % 3]
        _pad_sleeve(lay, wear.pad_cell("pad_" + colour, x, y), x, y, z - 0.05, z + h, r, n, P, "RaceDay",
                    vspan=h + 0.05 if colour == "banded" else wear.PAD_SIZE_M[1])
        return
    # seen, film 2023 f_0141 (Ballagarey): a plain blue pad on a telegraph pole and a plain red one on a post; the
    # banded red-and-white ones are in docs/knowledge.md. The mix by place is ESTIMATED (a third each).
    # look: the colour the film saw (pipeline/dressing.py pad_look): "banded" red-and-white, or one plain colour
    if look and look != "banded":
        _octo(lay, look, x, y, z - 0.05, z + h, r, P=P, kind="RaceDay", sides=n)
        return
    pick = 0 if look == "banded" else int(abs(x * 3.1 + y * 1.7)) % 3
    if pick:
        _octo(lay, "sign_blue" if pick == 1 else "sign_red", x, y, z - 0.05, z + h, r, P=P, kind="RaceDay", sides=n)
        return
    nb = 3
    for b_ in range(nb):
        z0, z1 = z - 0.05 + h * b_ / nb, z - 0.05 + h * (b_ + 1) / nb
        _octo(lay, "sign_red" if b_ % 2 == 0 else "steel_white", x, y, z0, z1, r, P=P, kind="RaceDay", sides=n, top=(b_ == nb - 1))


def _pad_sleeve(lay, cell, x, y, z0, z1, r, n, P, kind, vspan=1.6):
    """A pole pad from the race_pad atlas: n sides round (u round the sleeve), v = height over vspan from its foot, and a
    top. Started at a random side so neighbouring pads do not show one face to the road."""
    m = lay.mesh(kind, wear.PAD_MAT, x, y)
    a0 = (abs(x * 7.7 + y * 3.3) % 1.0) * 2 * np.pi
    ang = a0 + np.linspace(0, 2 * np.pi, n + 1)
    vt = min(1.0, (z1 - z0) / vspan)
    for j in range(n):
        c0, c1 = np.array([math.cos(ang[j]), math.sin(ang[j])]), np.array([math.cos(ang[j + 1]), math.sin(ang[j + 1])])
        pts = [P(x + c0[0] * r, y + c0[1] * r, z0), P(x + c1[0] * r, y + c1[1] * r, z0),
               P(x + c1[0] * r, y + c1[1] * r, z1), P(x + c0[0] * r, y + c0[1] * r, z1)]
        vn_ = [np.array([*c0, 0.0]), np.array([*c1, 0.0]), np.array([*c1, 0.0]), np.array([*c0, 0.0])] if n >= 12 else None
        m.face(pts, np.array([*(c0 + c1), 0.0]), [wear.pad_uv(cell, j / n, 0.0), wear.pad_uv(cell, (j + 1) / n, 0.0),
                                                   wear.pad_uv(cell, (j + 1) / n, vt), wear.pad_uv(cell, j / n, vt)], vn=vn_)
    m.face([P(x + math.cos(a) * r, y + math.sin(a) * r, z1) for a in ang[:-1][::-1]], np.array([0, 0, 1.0]),
           [wear.pad_uv(cell, 0.5, 0.97)] * n)


def trailer_screen(lay, x, y, z, t, f, P, w=2.6, h=1.8, bottom=1.1, turn_deg=65.0, kind="RaceDay"):
    """A mobile LED screen on a trailer, on the grass verge (film 2023 1186.0 s, 57,770 R: a white single-axle box
    trailer with a screen about 2.6 x 1.8 m standing on it, facing the riders coming down the road). The screen is
    drawn off (dark glass, the `window` look): no picture or mark. Sizes and the turn ESTIMATED from that frame.
    About 40 triangles."""
    import landmark_models as lm_
    f = np.asarray(f, float)
    t = np.asarray(t, float)
    a = math.radians(turn_deg)
    fr = f * math.cos(a) - t * math.sin(a)                 # face: from the road side, turned to face up the road
    tr = np.array([fr[1], -fr[0]])
    hd = math.atan2(tr[1], tr[0])
    c = np.array([x, y])
    lm_._abox(lay, kind, "trim_black", x, y, z, P, 0.5, 1.7, 0.45, hd)                 # axle and wheels
    lm_._abox(lay, kind, "steel_white", x, y, z + 0.3, P, w + 0.5, 1.5, 0.7, hd)       # white box trailer
    lm_._abox(lay, kind, "steel_white", x, y, z + 1.0, P, 0.5, 0.4, bottom - 0.9, hd)  # lift column
    q = c + fr * 0.05
    lm_._abox(lay, kind, "steel_white", q[0], q[1], z + bottom - 0.08, P, w + 0.16, 0.25, h + 0.16, hd)
    p0 = c + fr * 0.19
    lm_.rect(lay, "window", p0, p0 - tr * w / 2, p0 + tr * w / 2, z + bottom, z + bottom + h, fr, P, 0.02, kind)


def tape_fence(lay, d, z, P, h=1.0, stake_every=3.0, kind="RaceDay"):
    """Stakes and red-and-white barrier tape along the 2D line d (ground heights z): the line spectators stay
    behind where a viewing spot has no wall, hedge or bank of its own (pipeline/crowds.py spot_fence). Timber
    stakes every 3 m, one 75 mm tape at 1 m sagging a little between them, seen from both sides. About 5
    triangles a metre. ESTIMATED (the TT's prohibited-area tape and rope lines; not surveyed per spot)."""
    d = np.asarray(d, float)
    arc = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
    if arc[-1] < 1.5:
        return 0
    n = max(1, int(round(arc[-1] / stake_every)))
    s_ = np.linspace(0.0, arc[-1], n + 1)
    px, py, pz = np.interp(s_, arc, d[:, 0]), np.interp(s_, arc, d[:, 1]), np.interp(s_, arc, z)
    for x, y, zz in zip(px, py, pz):
        _octo(lay, "pole_wood", x, y, zz - 0.15, zz + h + 0.12, 0.03, 0.025, P=P, kind=kind, sides=4)
    m = lay.mesh(kind, "barrier_red_white", px[len(px) // 2], py[len(py) // 2])
    for k in range(n):
        a, b = np.array([px[k], py[k]]), np.array([px[k + 1], py[k + 1]])
        mid = (a + b) / 2
        L = float(np.linalg.norm(b - a))
        nrm = np.array([-(b - a)[1], (b - a)[0], 0.0]) / max(L, 1e-9)
        za, zb, zm = pz[k] + h, pz[k + 1] + h, (pz[k] + pz[k + 1]) / 2 + h - 0.06
        for (p0, z0, u0), (p1, z1, u1) in (((a, za, s_[k]), (mid, zm, s_[k] + L / 2)), ((mid, zm, s_[k] + L / 2), (b, zb, s_[k + 1]))):
            pts = [P(*p0, z0 - 0.04), P(*p1, z1 - 0.04), P(*p1, z1 + 0.04), P(*p0, z0 + 0.04)]
            uv = [(u0 * 2.5, 0.2), (u1 * 2.5, 0.2), (u1 * 2.5, 0.8), (u0 * 2.5, 0.8)]      # 0.2 m red, 0.2 m white
            m.face(pts, nrm, uv)
            m.face(pts, -nrm, uv)
    return n


# config/dressing.yaml race_day.round_bale_form, set by Scenery before landmarks and dressing draw (round_bale)
BALE_FORM = {}
_RACE_MODELS = []
BALE_V4 = [False]     # config/dressing.yaml race_day.slice4.bales (T-105 slice 4), set by dressing.Dressing


def race_models():
    """config/dressing.yaml race_day.models (T-105): {name: on} for the better race-week models, read once."""
    if not _RACE_MODELS:
        import yaml
        from pathlib import Path
        p_ = Path(__file__).resolve().parents[1] / "config/dressing.yaml"
        c_ = (yaml.safe_load(p_.read_text(encoding="utf-8")) or {}) if p_.exists() else {}
        _RACE_MODELS.append(dict(((c_.get("race_day") or {}).get("models") or {})))
    return _RACE_MODELS[0]


def round_bale(lay, x, y, z, t, P, d=1.25, length=1.2, look="bale_black_wrap", kind="RaceDay", sides=None, smooth=None,
               upright=False):
    """Race-week round bale in plastic wrap, lying with its axis along the road (`t`), as stacked by the
    marshals (seen, docs/film-2026-explained.md 2.7: Gooseneck, Sulby Bridge, the Mountain). Size ESTIMATED
    (farm round bales are about 1.2 m across and 1.2 m long). Eight sides and two ends: 10 faces.
    smooth (0.29, review-v0.27.0 finding 8: the Nook's bales read as octagonal rocks): a shading normal per corner,
    pointing out from the axis, so the barrel is lit as a cylinder (with sides=16, 18 faces); the ends stay flat.
    round_bale_form (15 Dec, review-v0.33.0 finding 10 / plan 6: Guthrie's 42,974 L and Ballaspur 12,556 R read as
    eight-sided grey nuts at 5 m; SEEN 2023 onboard 904.6 s: a round black bale, glossy wrap): when BALE_FORM is
    enabled, sides and smooth default to its own, the barrel's ends roll in over edge_m (a band each end, its normals
    half-way between the barrel's and the end's, as the wrap pulls round a bale's shoulder), and a look in look_map is
    drawn in its mapped material (bale_black_wrap -> bale_wrap_gloss: black, smooth, a broad sheen). 16 sides with the
    shoulders: 64 quads and two 16-gons, 124 triangles (0.33.0: 28). upright: standing on one end, axis vertical (SEEN
    2023 904.6 s: the bale at the start of the white wall at Guthrie's stands on end)."""
    fm = BALE_FORM if BALE_FORM.get("enabled", False) else {}
    sides = int(sides if sides is not None else fm.get("sides", 8))
    smooth = bool(smooth if smooth is not None else fm.get("smooth", False))
    look = (fm.get("look_map") or {}).get(look, look)
    edge = min(float(fm.get("edge_m", 0.0)), length / 4, d / 4)
    t = np.asarray(t, float) / max(np.linalg.norm(t), 1e-9)
    # race_day.models.bale (T-105; the audit of 19 Dec: "glossy drum that reads as an oil drum"): each bale a little
    # different in size (+-6 %) and turned up to 8 degrees off the road, settled on a flattened foot (its weight: the
    # lowest 12 % of the round pressed flat, the sides out 3 %), and the ends domed 6 cm as wrapped bales are, not flat
    # discs. SEEN: the films' bales sit squat and soft-edged (2023 onboard 904.6 s, 993.1 s, 1009.7 s); ESTIMATED: the
    # amounts. false = the regular drum, as 0.40.5
    soft = bool(race_models().get("bale", False)) and not upright
    if soft:
        rng_ = np.random.default_rng(int(abs(x * 31.7 + y * 17.3)) % 1000003)
        k_ = rng_.uniform(0.94, 1.06)
        d, length = d * k_, length * rng_.uniform(0.95, 1.05)
        a_ = math.radians(rng_.uniform(-8.0, 8.0))
        t = np.array([t[0] * math.cos(a_) - t[1] * math.sin(a_), t[0] * math.sin(a_) + t[1] * math.cos(a_)])
        edge = min(max(edge, 0.16), length / 4, d / 4)
    s = np.array([-t[1], t[0]])
    r = d / 2
    m = lay.mesh(kind, look, x, y)
    ang = [2 * math.pi * k / sides + math.pi / sides for k in range(sides)]
    c = np.array([x, y])
    # the axis and the two radial directions in 3D, and the centre: lying along t, or standing on end
    if upright:
        A3, E1, E2, C3 = np.array([0.0, 0.0, 1.0]), np.array([*s, 0.0]), np.array([*t, 0.0]), np.array([x, y, z + length / 2])
    else:
        A3, E1, E2, C3 = np.array([*t, 0.0]), np.array([*s, 0.0]), np.array([0.0, 0.0, 1.0]), np.array([x, y, z + (0.88 * r if soft else r)])
    # rings along the axis: (distance from the centre along t, radius, axial share of the shading normal)
    if edge > 0:
        rings = [(-length / 2, r - edge, -0.7), (-length / 2 + edge, r, 0.0), (length / 2 - edge, r, 0.0), (length / 2, r - edge, 0.7)]
    else:
        rings = [(-length / 2, r, 0.0), (length / 2, r, 0.0)]
    if BALE_V4[0] and edge > 0:
        # T-105 slice 4 (race_day.slice4.bales): the wrap's overlapping bands, as two low ridges round the barrel
        # (1.4 cm proud, 8 cm wide, their flanks lit tilted so each reads as a line of light and shade) as the films'
        # bales show them (2023 onboard 1,027.4-1,027.9 s, the Bungalow; 904.6 s, Guthrie's): the stretched film laid in
        # bands, not a smooth drum. ESTIMATED: the ridges' place and size. 16 sides: +256 triangles a bale
        span = length / 2 - edge
        mid = []
        for u_ in (-span * 0.36, span * 0.36):
            mid += [(u_ - 0.04, r, 0.0), (u_ - 0.01, r + 0.014, -0.4), (u_ + 0.01, r + 0.014, 0.4), (u_ + 0.04, r, 0.0)]
        rings = rings[:2] + mid + rings[2:]

    def pt(a_, ring):
        u_, rr_, _ = ring
        if soft:                                # the flattened foot and the sides pushed out by the weight
            cz = max(math.sin(a_), -0.88)
            return P(*(C3 + A3 * u_ + (E1 * math.cos(a_) * 1.03 + E2 * cz) * rr_))
        return P(*(C3 + A3 * u_ + (E1 * math.cos(a_) + E2 * math.sin(a_)) * rr_))

    def nv(a_, ring):
        ax_ = ring[2]
        n_ = (E1 * math.cos(a_) + E2 * math.sin(a_)) * (1 - abs(ax_)) + A3 * ax_
        return n_ / max(np.linalg.norm(n_), 1e-9)
    nb = len(rings) - 1
    for b in range(nb):
        r0, r1 = rings[b], rings[b + 1]
        for k in range(sides):
            a0, a1 = ang[k], ang[(k + 1) % sides]
            am = (a0 + a1) / 2
            nrm = E1 * math.cos(am) + E2 * math.sin(am) + A3 * (r0[2] + r1[2]) / 2
            vn = [nv(a0, r0), nv(a1, r0), nv(a1, r1), nv(a0, r1)] if (smooth or edge > 0) else None
            v0 = (b + 0.0) / nb
            v1 = (b + 1.0) / nb
            m.face([pt(a0, r0), pt(a1, r0), pt(a1, r1), pt(a0, r1)], nrm,
                   [(v0, k / sides), (v0, (k + 1) / sides), (v1, (k + 1) / sides), (v1, k / sides)], vn=vn)
    for ring, sg in ((rings[0], -1), (rings[-1], 1)):
        pts = [pt(a_, ring) for a_ in ang]
        rr_ = ring[1] / r
        if soft and not BALE_V4[0]:             # a low dome: a fan to the end's centre pushed out 6 cm (slice 4: flat
            # ends, as the films show them: 2023 onboard 1,027.9 s, the Bungalow, the near bale's flat top)
            cen = np.mean([np.asarray(q_, float) for q_ in pts], axis=0) + np.asarray(P(*(A3 * sg * 0.06)), float) - np.asarray(P(0.0, 0.0, 0.0), float)
            for k in range(sides):
                q0, q1 = pts[k], pts[(k + 1) % sides]
                tri = [q0, q1, cen] if sg > 0 else [q1, q0, cen]
                m.face(tri, A3 * sg + (E1 * math.cos(ang[k]) + E2 * math.sin(ang[k])) * 0.25,
                       [(0.5 + 0.5 * rr_ * math.cos(ang[k]), 0.5 + 0.5 * rr_ * math.sin(ang[k])),
                        (0.5 + 0.5 * rr_ * math.cos(ang[(k + 1) % sides]), 0.5 + 0.5 * rr_ * math.sin(ang[(k + 1) % sides])), (0.5, 0.5)])
            continue
        m.face(pts if sg > 0 else pts[::-1], A3 * sg,
               [(0.5 + 0.5 * rr_ * math.cos(a_), 0.5 + 0.5 * rr_ * math.sin(a_)) for a_ in (ang if sg > 0 else ang[::-1])])


def bale_sack(lay, x, y, z, t, P, length=1.15, width=0.95, h=0.78, lean=None, look="bale_black_wrap", kind="RaceDay",
              seed=0):
    """A soft black wrapped bale slumped on the ground (race_day.models.island_sacks, T-105): Governor's island ring as
    the film shows it, black plastic-wrapped bales sagging against each other like full sacks (2023 onboard 1241.4 s),
    not drums. A squashed ellipsoid `length` along t, `width` across, `h` high: the foot pressed flat and spread, the
    top sagging and leaning `lean` (a share of h, toward a seeded side; None = seeded), the skin rippled a few cm.
    10 x 7 grid, 140 triangles, lit smooth. SEEN: the form and the count (about ten); ESTIMATED: every size."""
    fm = BALE_FORM if BALE_FORM.get("enabled", False) else {}
    look = (fm.get("look_map") or {}).get(look, look)
    rng = np.random.default_rng(int(abs(x * 13.1 + y * 7.7)) % 1000003 + seed)
    t = np.asarray(t, float) / max(np.linalg.norm(t), 1e-9)
    s = np.array([-t[1], t[0]])
    L, W, H = length * rng.uniform(0.92, 1.08), width * rng.uniform(0.92, 1.08), h * rng.uniform(0.9, 1.1)
    ln_ = float(rng.uniform(0.10, 0.22) if lean is None else lean) * H
    la = rng.uniform(0, 2 * math.pi)
    lv = np.array([math.cos(la), math.sin(la)]) * ln_
    ph = rng.uniform(0, 2 * math.pi, 3)
    nu, nv = 10, 7                                       # around, and from the foot (v=0) to the crown (v=nv)
    m = lay.mesh(kind, look, x, y)

    def shape(i, j):
        """The point and its shading normal at (around i, up j)."""
        a = 2 * math.pi * i / nu
        e = -0.55 * math.pi / 2 + (math.pi / 2 + 0.55 * math.pi / 2) * j / nv   # elevation: from below the waist to the top
        ce, se = math.cos(e), max(math.sin(e), -0.55)
        rip = 1.0 + 0.035 * math.sin(3 * a + ph[0]) + 0.025 * math.sin(5 * a + ph[1]) * ce
        spread = 1.0 + 0.10 * max(0.0, -se)                  # the foot spreads under the weight
        hx, hy = L / 2 * ce * rip * spread, W / 2 * ce * rip * spread
        zz = H * (0.55 + 0.45 * se) if se >= 0 else H * 0.55 * (1 + se / 0.55)
        zz = max(zz, 0.0)
        sag = (zz / H) ** 2
        top = zz / H
        c2 = np.array([x, y]) + lv * sag + t * math.cos(a) * hx * (1 - 0.12 * top) + s * math.sin(a) * hy * (1 - 0.12 * top)
        n_ = np.array([*(t * math.cos(a) / max(L, 1e-6) + s * math.sin(a) / max(W, 1e-6)) * ce, se * 1.2 / max(H, 1e-6)])
        return P(*c2, z + zz - 0.02), n_ / max(np.linalg.norm(n_), 1e-9)

    g = [[shape(i, j) for j in range(nv + 1)] for i in range(nu)]
    for i in range(nu):
        i2 = (i + 1) % nu
        for j in range(nv):
            q = [g[i][j], g[i2][j], g[i2][j + 1], g[i][j + 1]]
            nn = np.mean([v[1] for v in q], axis=0)
            if j == nv - 1:                                  # the crown: one triangle to the shared top point
                m.face([q[0][0], q[1][0], q[2][0]], nn, [(i / nu, j / nv), ((i + 1) / nu, j / nv), (0.5, 1.0)],
                       vn=[q[0][1], q[1][1], q[2][1]])
                continue
            m.face([v[0] for v in q], nn, [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv),
                                           (i / nu, (j + 1) / nv)], vn=[v[1] for v in q])
    return 1


def wrapped_block(lay, x, y, z, t, P, length=2.4, h=1.0, depth=1.0, look="block_white_wrap", kind="RaceDay"):
    """A race-week block in printed plastic wrap standing with its long side along the road (`t`): the Nook's
    white-wrapped block with grey diagonal wrap and its chevron block (2023 onboard 1229.0 s; review-v0.25.0 plan 4).
    Each face's u runs left to right as seen from outside it, in metres (the material's pattern tile), v up from the
    foot, so a chevron printed pointing right points along the road on the face toward the road on the left side.
    Five faces (no bottom). Size ESTIMATED from the frame (about 2.4 x 1.0 x 1.0 m)."""
    t = np.asarray(t, float) / max(np.linalg.norm(t), 1e-9)
    s = np.array([-t[1], t[0]])
    c = np.array([x, y], float)
    m = lay.mesh(kind, look, x, y)
    cn = [c + t * a_ * length / 2 + s * b_ * depth / 2 for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for q in range(4):
        p0, p1 = cn[q], cn[(q + 1) % 4]
        mid = (p0 + p1) / 2 - c
        n2 = mid / max(np.linalg.norm(mid), 1e-9)
        right = np.array([n2[1], -n2[0]])            # (-n) x up: to the right of a viewer facing the face
        w_ = float(np.linalg.norm(p1 - p0))
        u0, u1 = float(np.dot(p0 - (p0 + p1) / 2, right)) + w_ / 2, float(np.dot(p1 - (p0 + p1) / 2, right)) + w_ / 2
        m.face([P(*p0, z), P(*p1, z), P(*p1, z + h), P(*p0, z + h)], np.array([*n2, 0.0]),
               [(u0, 0.0), (u1, 0.0), (u1, h), (u0, h)])
    m.face([P(*p_, z + h) for p_ in cn], np.array([0.0, 0.0, 1.0]),
           [(float(np.dot(p_ - c, t)) + length / 2, float(np.dot(p_ - c, s)) + depth / 2) for p_ in cn])


def five_bar_gate(lay, c, u, z, P, span=3.6, look="steel_grey", open_=False, kind="Furniture", post="pole_wood"):
    """Field gate: two posts and a five-bar gate with a diagonal brace, spanning `span` along u. `post`: the posts' look
    (T-083: scenery.piers_gates.post_look, the films' weathered timber; pole_wood, dark brown, as before)."""
    u = np.asarray(u, float) / max(np.linalg.norm(u), 1e-9)
    hd = _hd(u)
    for s in (-1, 1):
        q = c + u * s * (span / 2 + 0.12)
        _abox(lay, kind, post, q[0], q[1], z - 0.3, P, 0.2, 0.2, 1.65, hd)
    if open_:
        u = np.array([-u[1], u[0]])
        c = c - np.array([u[1], -u[0]]) * 0.0
    a = c - u * span / 2
    n = np.array([-u[1], u[0]])
    A = lambda q, h: np.array([q[0], q[1], h])         # noqa: E731
    for k in range(5):                                  # five bars, 70 x 45 mm
        zr = z + 0.25 + k * 0.24 + 0.035
        _beam(lay, kind, look, c, A(a, zr), A(a + u * span, zr), n, 0.045, 0.07, P)
    for t_ in (0.04, span - 0.04):                      # hanging and shutting stiles
        _beam(lay, kind, look, c, A(a + u * t_, z + 0.22), A(a + u * t_, z + 1.30), n, 0.06, 0.08, P)
    _beam(lay, kind, look, c, A(a + u * 0.08, z + 0.28), A(a + u * (span - 0.08), z + 1.25), n, 0.04, 0.07, P)   # brace


def tram_gate(lay, c, u, z, P, span, look="steel_white", disc="sign_red", kind="Rail"):
    """Bungalow tram-crossing gates: a pair of white tubular leaves closed across the tramway, hung from posts at the
    two ends of `span` (along u) and meeting in the middle, each leaf with a red disc near the meeting stiles, both faces.

    SEEN: 2023 onboard 1028.0-1028.6 s (riders' left, the summit line, 3x crops: white tubular gate of about six
    horizontal rails with a red disc, a cream timber hut behind) and the 2026 TT film shots 362-364 s (long lens: two
    leaves meeting, a red disc on each beside the meeting point, the summit tram waiting behind). ESTIMATED: height
    1.25 m, 50 mm tubes, disc 0.45 m, the brace. About 100 triangles a leaf."""
    u = np.asarray(u, float) / max(np.linalg.norm(u), 1e-9)
    n = np.array([-u[1], u[0]])
    A = lambda q, h: np.array([q[0], q[1], h])         # noqa: E731
    a = c - u * span / 2
    for s in (0.0, span):                              # hanging posts at the fence lines
        q = a + u * s
        _abox(lay, kind, look, q[0], q[1], z - 0.3, P, 0.1, 0.1, 1.7, _hd(u))
    half = span / 2 - 0.08
    for s0, sgn in ((0.06, 1.0), (span - 0.06, -1.0)):  # the two leaves, from each post towards the middle
        p0 = a + u * s0
        p1 = p0 + u * sgn * half
        for k in range(6):                             # six rails, the top one a little heavier
            zr = z + 0.12 + k * 0.215
            _beam(lay, kind, look, c, A(p0, zr), A(p1, zr), n, 0.05, 0.06 if k == 5 else 0.045, P)
        for q in (p0, p1):                             # hanging and meeting stiles
            _beam(lay, kind, look, c, A(q, z + 0.08), A(q, z + 1.25), n, 0.05, 0.06, P)
        _beam(lay, kind, look, c, A(p0, z + 0.15), A(p1, z + 1.2), n, 0.04, 0.045, P)   # brace
        dc = p1 - u * sgn * 0.42                       # red disc by the meeting stile, white rim, both faces
        for o_ in (n, -n):
            _disc(lay, "steel_white", dc + o_ * 0.035, o_, u, z + 0.72, 0.25, P, sides=10)
            _disc(lay, disc, dc + o_ * 0.04, o_, u, z + 0.72, 0.22, P, sides=10)


def _beam(lay, kind, look, c, p0, p1, n, thick, deep, P):
    """A rectangular bar from 3D p0 to p1: `thick` across the horizontal n, `deep` in the plane of the gate."""
    ax = (p1 - p0) / max(np.linalg.norm(p1 - p0), 1e-9)
    e1 = np.array([n[0], n[1], 0.0])
    e2 = np.cross(ax, e1)
    e2 /= max(np.linalg.norm(e2), 1e-9)
    off = [e1 * thick / 2 + e2 * deep / 2, -e1 * thick / 2 + e2 * deep / 2, -e1 * thick / 2 - e2 * deep / 2,
           e1 * thick / 2 - e2 * deep / 2]
    for j in range(4):
        o0, o1 = off[j], off[(j + 1) % 4]
        lay.look(kind, look, c[0], c[1], [P(*(p0 + o0)), P(*(p0 + o1)), P(*(p1 + o1)), P(*(p1 + o0))], o0 + o1, corners=False)

def grit_bin(lay, x, y, z, t, f, P):
    """Yellow highway grit bin with a sloping lid."""
    hd = _hd(t)
    _abox(lay, KIND, "banner_yellow", x, y, z - 0.1, P, 0.9, 0.6, 0.75, hd)
    _abox(lay, KIND, "banner_yellow", x, y, z + 0.65, P, 0.95, 0.65, 0.1, hd)


def bollard(lay, x, y, z, t, f, P, look="trim_black"):
    _octo(lay, look, x, y, z - 0.1, z + 0.95, 0.09, 0.08, P=P, sides=6)
    _octo(lay, "frame_white", x, y, z + 0.75, z + 0.82, 0.095, P=P, sides=6, top=False)


def bench(lay, x, y, z, t, f, P):
    """Roadside bench facing the road: timber seat and back on two metal ends."""
    hd = _hd(t)
    c = np.array([x, y])
    for s in (-1, 1):
        q = c + t * s * 0.8
        _abox(lay, KIND, "trim_black", q[0], q[1], z - 0.1, P, 0.06, 0.5, 0.55, hd)
    q = c + f * 0.05
    _abox(lay, KIND, "pole_wood", q[0], q[1], z + 0.42, P, 1.8, 0.42, 0.05, hd)
    q = c - f * 0.2
    _abox(lay, KIND, "pole_wood", q[0], q[1], z + 0.6, P, 1.8, 0.05, 0.4, hd)


def litter_bin(lay, x, y, z, t, f, P, look="metal_green"):
    _octo(lay, look, x, y, z - 0.1, z + 0.95, 0.26, 0.24, P=P, sides=8)
    _octo(lay, "trim_black", x, y, z + 0.95, z + 1.02, 0.27, 0.2, P=P, sides=8)


def bus_stop_flag(lay, x, y, z, t, f, P, bench_=False, bin_=False):
    """Bus stop: grey pole with a double-sided flag across the pavement and a timetable case.
    Flag colours ESTIMATED (white flag, red panel); no operator logo is drawn."""
    _octo(lay, "steel_grey", x, y, z - 0.2, z + 2.9, 0.045, P=P, sides=6)
    c = np.array([x, y])
    u = np.array([-f[1], f[0]])                         # flag stands across the pavement, faces along the road
    q = c + f * 0.25
    _abox(lay, KIND, "score_white", q[0], q[1], z + 2.25, P, 0.5, 0.03, 0.55, _hd(f))
    _abox(lay, KIND, "sign_red", q[0], q[1], z + 2.6, P, 0.52, 0.035, 0.16, _hd(f))
    _abox(lay, KIND, "trim_black", x, y, z + 1.2, P, 0.32, 0.08, 0.45, _hd(t))
    if bench_:
        b = c - f * 1.0 + t * 1.5
        bench(lay, b[0], b[1], z, t, f, P)
    if bin_:
        b = c - t * 1.2 - f * 0.3
        litter_bin(lay, b[0], b[1], z, t, f, P)


def gate_pillars(lay, c, u, z, P, gap, look="render_white", cap="sill_stone", h=1.15, kind="Walls"):
    """Pair of square pillars with caps either side of a driveway or garden gate."""
    u = np.asarray(u, float)
    hd = _hd(u)
    for s in (-1, 1):
        q = c + u * s * (gap / 2 + 0.22)
        _abox(lay, kind, look, q[0], q[1], z - 0.2, P, 0.44, 0.44, h + 0.2, hd)
        _abox(lay, kind, cap, q[0], q[1], z + h, P, 0.52, 0.52, 0.08, hd)


def garden_gate(lay, c, u, z, P, w=1.0, look="trim_black", kind="Furniture"):
    u = np.asarray(u, float)
    n = np.array([-u[1], u[0]])
    a = c - u * w / 2
    for nn in (n, -n):
        lay.look(kind, look, c[0], c[1], [P(*a, z + 0.1), P(*(a + u * w), z + 0.1), P(*(a + u * w), z + 1.0),
                                          P(*a, z + 1.0)], np.array([*nn, 0.0]), corners=False)


def tv_tower(lay, x, y, z, t, f, P, h=6.0, kind="Spectators"):
    """Race-week TV camera tower: scaffold legs and braces, a boarded platform with a rail, a camera
    under a small canopy facing the road."""
    c = np.array([x, y])
    hd = _hd(t)
    s = 1.25
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = c + t * a * s + f * b * s
        _abox(lay, kind, "steel_grey", q[0], q[1], z - 0.2, P, 0.06, 0.06, h + 1.3, hd)
    for zz in np.arange(z + 1.5, z + h, 1.5):
        for u in (t, f):
            for b in (-1, 1):
                v = np.array([-u[1], u[0]])
                q = c + v * b * s
                lay.look(kind, "steel_grey", x, y, [P(*(q - u * s), zz), P(*(q + u * s), zz), P(*(q + u * s), zz + 0.06),
                                                     P(*(q - u * s), zz + 0.06)], np.array([*v * b, 0.0]), corners=False)
    _abox(lay, kind, "pole_wood", x, y, z + h, P, 2 * s + 0.3, 2 * s + 0.3, 0.12, hd)
    for b in (-1, 1):                                   # side rails
        q = c + t * b * (s + 0.1)
        lay.look(kind, "steel_grey", x, y, [P(*(q - f * s), z + h + 1.0), P(*(q + f * s), z + h + 1.0),
                                            P(*(q + f * s), z + h + 1.08), P(*(q - f * s), z + h + 1.08)],
                 np.array([*t * b, 0.0]), corners=False)
    q = c + f * 0.5
    _abox(lay, kind, "trim_black", q[0], q[1], z + h + 0.12, P, 0.3, 0.3, 1.2, hd)
    _abox(lay, kind, "trim_black", q[0] + f[0] * 0.3, q[1] + f[1] * 0.3, z + h + 1.3, P, 0.35, 0.6, 0.3, hd)
    _abox(lay, kind, "steel_white", x, y, z + h + 2.2, P, 2 * s + 0.4, 2 * s + 0.4, 0.06, hd)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = c + t * a * s + f * b * s
        _abox(lay, kind, "steel_grey", q[0], q[1], z + h + 1.1, P, 0.05, 0.05, 1.1, hd)


def gazebo(lay, x, y, z, t, f, P, look="steel_white", kind="Spectators"):
    """3 x 3 m pop-up gazebo: four legs and a pyramid roof. With crowds.yaml life3d.gazebos: the modelled pop-up
    (life3d.gazebo: scissor truss, pitched canopy, valance, sandbags) on the same spot."""
    import life3d
    if life3d.on("gazebos"):
        return life3d.gazebo(lay, x, y, z, t, f, P, look=look, kind=kind)
    c = np.array([x, y])
    hd = _hd(t)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = c + t * a * 1.45 + f * b * 1.45
        _abox(lay, kind, "steel_grey", q[0], q[1], z - 0.1, P, 0.05, 0.05, 2.2, hd)
    cs = [c + t * a * 1.5 + f * b * 1.5 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    ap = P(x, y, z + 2.9)
    for k in range(4):
        a_, b_ = cs[k], cs[(k + 1) % 4]
        nn = np.array([*((a_ + b_) / 2 - c), 0.8])
        lay.look(kind, look, x, y, [P(*a_, z + 2.1), P(*b_, z + 2.1), ap], nn, corners=False)
        lay.look(kind, look, x, y, [P(*b_, z + 2.1), P(*a_, z + 2.1), ap], -nn, corners=False)
        lay.look(kind, look, x, y, [P(*a_, z + 1.85), P(*b_, z + 1.85), P(*b_, z + 2.1), P(*a_, z + 2.1)],
                 np.array([*((a_ + b_) / 2 - c), 0.0]), corners=False)


def petrol_station(lay, x, y, z, t, f, P, w=12.0, d=8.0, kind="Buildings", stripe="sign_green", h=4.8, pumps=True,
                   brand=None):
    """Forecourt canopy on four columns over two pump islands: a white slab with a thin coloured stripe round its
    fascia (no brand). Open underneath: the rider sees through it to the shop and the cars (Union Mills, 2023
    onboard 112.6 s and photograph Geograph 5736047 of 2018: white canopy, red stripe; Parliament Square 778.8 s).
    brand (14 Dec 2026, scenery.petrol_brands): a dict with `fascia` (full: the whole fascia in `look`, EVF's red;
    stripe: the stripe in `look`), `fascia_panel` (a branding panel on the fascia's approach end and road face),
    `totem` (a price totem panel, `totem_size` [w, h] m) and `road` (unit vector from the canopy to the road) and
    `road_m` (the road edge's distance from the canopy centre along it): the totem stands at the far end of the forecourt
    by the road, facing the riders coming. t is the riders' direction of travel."""
    if brand:
        stripe = brand.get("look", stripe)
        if brand.get("fascia") == "full":
            stripe = None
    c = np.array([x, y])
    hd = _hd(t)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = c + t * a * (w / 2 - 1.2) + f * b * (d / 2 - 1.0)
        _abox(lay, kind, "steel_white", q[0], q[1], z - 0.2, P, 0.35, 0.35, h + 0.2, hd, top=False)
    _abox(lay, kind, "steel_white", x, y, z + h, P, w, d, 0.9, hd)
    # the soffit: the box has no underside, and that is the face the rider sees
    lay.look(kind, "steel_white", x, y, [P(*(c + t * a * w / 2 + f * b * d / 2), z + h) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))],
             np.array([0, 0, -1.0]), corners=False)
    if stripe:
        for s in (f, -f, t, -t):
            v = np.array([-s[1], s[0]])
            L = w if abs(np.dot(s, t)) < 0.5 else d
            D = d if abs(np.dot(s, t)) < 0.5 else w
            q = c + s * (D / 2)
            # band_m (T-086): the stripe's bottom and top above the fascia's foot (Ramsey's broad red band, 2023 onboard
            # 778.8 s); default the thin stripe of 0.27.0
            b0, b1 = (float(v_) for v_ in (brand or {}).get("band_m", [0.12, 0.42]))
            rect(lay, stripe, c, q - v * L / 2, q + v * L / 2, z + h + b0, z + h + b1, s, P, 0.02, kind)
    if brand:
        _petrol_brand(lay, c, z, t, f, P, w, d, h, kind, brand)
    if not pumps:
        return
    for b in (-1, 1):
        q = c + f * b * (d / 2 - min(2.5, d * 0.3))
        _abox(lay, kind, "concrete", q[0], q[1], z - 0.1, P, min(5.0, w * 0.45), 1.0, 0.25, hd)
        for a in (-1, 1):
            p = q + t * a * min(1.3, w * 0.12)
            _abox(lay, kind, "steel_white", p[0], p[1], z + 0.15, P, 0.7, 0.45, 1.7, hd)
            rect(lay, (brand or {}).get("look") or stripe or "sign_green", c, p + f * 0.23 - t * 0.33, p + f * 0.23 + t * 0.33, z + 1.35, z + 1.6, f, P, 0.01, kind)
            rect(lay, "trim_black", c, p - f * 0.23 + t * 0.33, p - f * 0.23 - t * 0.33, z + 0.9, z + 1.3, -f, P, 0.01, kind)


def _petrol_brand(lay, c, z, t, f, P, w, d, h, kind, b):
    """The brand on a forecourt canopy (petrol_station brand=): a full-colour fascia, a panel on the fascia's approach
    end and road face, a price totem by the road at the far end. Panels from config/branding.yaml (drawn by us)."""
    from landmark_models import brand as brand_quad, brand_image
    import branding
    if b.get("fascia") == "full":                    # EVF: the whole fascia red (SEEN Ramsey 772.9 s, Kirk Michael 499.6 s)
        for s in (f, -f, t, -t):
            v = np.array([-s[1], s[0]])
            L = w if abs(np.dot(s, t)) < 0.5 else d
            D = d if abs(np.dot(s, t)) < 0.5 else w
            q = c + s * (D / 2)
            rect(lay, b.get("look", "sign_red"), c, q - v * (L / 2 + 0.01), q + v * (L / 2 + 0.01), z + h + 0.02, z + h + 0.88, s, P, 0.02, kind)
    road = np.asarray(b.get("road", f), float)
    road = road / max(np.linalg.norm(road), 1e-9)
    rs = f if np.dot(road, f) >= 0 else -f           # the canopy's face towards the road
    pid = brand_image(b.get("fascia_panel"))
    if pid:
        ph = 0.7
        pw = ph * branding.aspect(pid)
        for s, along in ((-t, None), (rs, None)):     # the approach end, then the road face near its far end
            v = np.array([-s[1], s[0]])                # the viewer's left to right along the face
            D = w if abs(np.dot(s, t)) > 0.5 else d
            L = d if abs(np.dot(s, t)) > 0.5 else w
            q = c + s * (D / 2)
            if abs(np.dot(s, t)) < 0.5:               # road face: the panel towards the far end
                q = q + t * max(0.0, L / 2 - pw / 2 - 0.6)
            pw_ = min(pw, L - 0.4)
            brand_quad(lay, c, q - v * pw_ / 2, q + v * pw_ / 2, z + h + 0.09, z + h + 0.09 + ph * pw_ / pw, s, P, pid, 0.05, kind)
    kid = brand_image(b.get("kiosk_panel"))
    if kid:
        # the forecourt shop's fascia at the back of the forecourt, under the canopy, facing the road (0.30.0, Union
        # Mills: "Kaneens" in red on the kiosk's white cladding, 2023 onboard 112.9-113.1 s): a white clad band across
        # the back of the forecourt with the lettering panel on it at kiosk_at along it. Where the map gives no
        # kiosk the band reads as its fascia over whatever stands behind. ESTIMATED: heights (band 2.45-3.1 m), length.
        bs = -rs                                       # the back of the forecourt
        dep = float(b.get("kiosk_depth_m", 0.6))       # the band stands this far in front of the canopy's back edge,
        q = c + bs * (d / 2 - dep)                     # clear of a mapped building's front along that edge
        L = w * float(b.get("kiosk_share", 0.8))
        v = np.array([rs[1], -rs[0]]) if np.dot(np.array([rs[1], -rs[0]]), t) >= 0 else -np.array([rs[1], -rs[0]])
        z0, z1 = z + 2.45, z + 3.1
        qb = q + bs * (dep / 2)
        _abox(lay, kind, "steel_white", qb[0], qb[1], z0, P, L, dep, z1 - z0, _hd(t))
        kh = 0.56
        kw = min(kh * branding.aspect(kid), L - 0.4)
        kh = kw / branding.aspect(kid)
        # kiosk_at: the lettering's centre as a share of the band from its approach end (v: the riders' direction);
        # 0.5 = mid band, where the 2023 film (113.0 s) shows it ahead under the canopy. ESTIMATED: the share.
        ka = min(1.0, max(0.0, float(b.get("kiosk_at", 0.5))))
        mid = q + v * np.clip((ka - 0.5) * L, -(L / 2 - kw / 2 - 0.2), L / 2 - kw / 2 - 0.2)
        lf = rs                                         # faces the road
        lv = np.array([-lf[1], lf[0]])                  # the viewer's left to right along the face
        brand_quad(lay, c, mid - lv * kw / 2, mid + lv * kw / 2, z0 + 0.04, z0 + 0.04 + kh, lf, P, kid, 0.02, kind)
        if b.get("kiosk_front"):
            # kiosk_front (0.40.1, 19 Dec 2026, Ramsey after Parliament Square): the band is the fascia of a shop front
            # that stands under it, so it no longer hangs clear where the mapped shop is well behind the canopy. SEEN
            # 2023 onboard 778.8-779.3 s: a white fascia with the red SPAR panel over a dark glazed front. ESTIMATED: a
            # white riser 0.45 m, glass up to the band, a dark mullion about every 2.2 m, white piers at the ends.
            zf = z - 0.2
            _abox(lay, kind, "steel_white", qb[0], qb[1], zf, P, L, dep, z0 - zf, _hd(t), top=False)
            g0, g1 = q - lv * (L / 2 - 0.35), q + lv * (L / 2 - 0.35)
            rect(lay, "shopfront", c, g0, g1, z + 0.45, z0 - 0.06, lf, P, 0.03, kind)
            gl = float(np.linalg.norm(g1 - g0))
            n = max(1, int(round(gl / 2.2)))
            for k_ in range(n + 1):
                m_ = g0 + (g1 - g0) * (k_ / n)
                rect(lay, "trim_black", c, m_ - lv * 0.04, m_ + lv * 0.04, z + 0.45, z0 - 0.06, lf, P, 0.05, kind)
    tid = brand_image(b.get("totem"))
    if tid:
        tw, th = (float(v_) for v_ in b.get("totem_size", [1.1, 3.6]))
        td = 0.35
        across = float(np.dot(rs, road)) * max(float(b.get("road_m", d / 2 + 2.0)) - 1.6, d / 2)
        # totem_at: start (T-086, 19 Dec 2026, Ramsey after Parliament Square: the pole sign stands at the forecourt's
        # approach corner, 2023 onboard 778.3 s); default end, the far end as before
        end_ = -1.0 if b.get("totem_at", "end") == "start" else 1.0
        # totem_out_m (T-117, 20 Dec 2026, Bray Hill): how far beyond the canopy's end the totem stands; 2.5 as before.
        # At Bray Hill the price totem stands at the canopy's approach corner by the road, just clear of the slab (SEEN
        # 2022 car film 41.5 s, 2023 onboard 21.4 s).
        xy = c + t * end_ * (w / 2 + float(b.get("totem_out_m", 2.5))) + rs * across
        yaw = math.radians(25.0)
        out = -t * math.cos(yaw) + rs * math.sin(yaw)
        out = out / np.linalg.norm(out)
        along = np.array([-out[1], out[0]])
        _abox(lay, kind, "steel_white", xy[0], xy[1], z - 0.2, P, tw, td, th + 0.2, math.atan2(along[1], along[0]))
        for s_ in (1.0, -1.0):
            n_, r_ = out * s_, along * s_
            q = xy + n_ * (td / 2)
            brand_quad(lay, (float(xy[0]), float(xy[1])), q - r_ * (tw / 2), q + r_ * (tw / 2), z, z + th, n_, P, tid, 0.02, kind)


# ---------------------------------------------------------------------- v16r race barriers and lamp heads
def _resample(d, z, every):
    """The 2D line d (ground heights z) at even spacing close to `every`: points, heights, arc lengths, unit
    tangents and left normals."""
    d = np.asarray(d, float)
    arc = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
    n = max(1, int(round(arc[-1] / every)))
    s = np.linspace(0.0, arc[-1], n + 1)
    p = np.c_[np.interp(s, arc, d[:, 0]), np.interp(s, arc, d[:, 1])]
    zz = np.interp(s, arc, np.asarray(z, float))
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    return p, zz, s, t, np.c_[-t[:, 1], t[:, 0]]


def _tube(lay, kind, look, p0, p1, r, P, sides=4, r1=None):
    """A thin n-sided tube between two 3D points (lamp arms, fence rails)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    ax = p1 - p0
    L = float(np.linalg.norm(ax))
    if L < 1e-6:
        return
    ax /= L
    e1 = np.cross(ax, [0.0, 0.0, 1.0])
    if np.linalg.norm(e1) < 1e-6:
        e1 = np.array([1.0, 0.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    r1 = r if r1 is None else r1
    off = [np.cos(a) * e1 + np.sin(a) * e2 for a in np.pi / sides + np.arange(sides) * 2 * np.pi / sides]
    for j in range(sides):
        o0, o1 = off[j], off[(j + 1) % sides]
        lay.look(kind, look, p0[0], p0[1], [P(*(p0 + o0 * r)), P(*(p0 + o1 * r)), P(*(p1 + o1 * r1)), P(*(p1 + o0 * r1))],
                 o0 + o1, corners=False)


def air_fence(lay, d, z, P, h, w, mat, kind="RaceDay", module_m=2.7, board=False):
    """Inflated air fence / foam safety barrier (race day). Chris, v16q lap: "blue barriers look like very thin
    pieces, often without an end or any depth"; the capture review found 2 to 3 m lumpy masses (the old log's
    1.6 m plus the bulge) with open ends. Now: modules `module_m` long, a flat-footed padded section with a
    rounded shoulder and top, squeezed in and a little lower at every join (the strap line), and a closed, rounded
    end at both ends of a run. Height is held to 1.3 m (the TT's air fences and Recticel blocks stand about
    1.2 m; film 2023 f_0258 Ballaspur, f_0308 Glen Helen). About 16 triangles a metre. `board`: printed cover,
    u = metres along (each side reads from its own side), v = 0 at the foot to 1 at the top. Returns the length."""
    h = min(float(h), 1.3)
    d = np.asarray(d, float)
    arc = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
    total = float(arc[-1])
    if total < 0.6:
        return 0.0
    nm = max(1, int(round(total / module_m)))
    L = total / nm
    pin = min(0.22, L / 4)
    s = np.unique(np.concatenate([[k * L, k * L + pin, (k + 1) * L - pin] for k in range(nm)] + [[total]]))
    p = np.c_[np.interp(s, arc, d[:, 0]), np.interp(s, arc, d[:, 1])]
    zz = np.interp(s, arc, np.asarray(z, float))
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    side = np.c_[-t[:, 1], t[:, 0]]
    ph = (s / L) % 1.0
    join = (np.minimum(ph, 1.0 - ph) * L) < 1e-6           # at a join between modules (and the two ends)
    # half section, left side up to the crown: (share of w/2, share of h)
    prof = [(1.0, -0.12 / h), (1.0, 0.68), (0.74, 0.94), (0.26, 1.0)]
    # race_day.models.air_fence (T-105; the audit of 19 Dec: "plain pillow, faceted"): a fuller, rounder section (a
    # slight belly at a third of the height, seven points a side) lit smooth across its faces, so the inflated
    # cushion reads round from the rider's eye. SEEN: the films' air fences are rounded cushions (2023 onboard 53.9 s
    # Quarterbridge, 75.8 s Braddan); ESTIMATED: the section. About 28 triangles a metre (was 16). false = as 0.40.5
    soft = bool(race_models().get("air_fence", False))
    if soft:
        prof = [(1.0, -0.12 / h), (1.03, 0.30), (1.0, 0.58), (0.93, 0.78), (0.78, 0.91), (0.54, 0.98), (0.22, 1.0)]
    prof = prof + [(-a, b) for a, b in prof[::-1]]
    pn_ = []                                             # the section's shading normal at each point (soft only)
    for q in range(len(prof)):
        a0, b0 = prof[max(q - 1, 0)]
        a1, b1 = prof[min(q + 1, len(prof) - 1)]
        na, nb_ = (b1 - b0) * h, -(a1 - a0) * (w / 2)      # outward normal of the chord through the neighbours
        if q == 0 or q == len(prof) - 1:
            na, nb_ = (1.0 if prof[q][0] > 0 else -1.0), 0.0
        ln_ = math.hypot(na, nb_) or 1.0
        pn_.append((na / ln_, nb_ / ln_))
    m = lay.mesh(kind, mat, *p[len(p) // 2])
    # u: metres along, started at a place-dependent offset so runs side by side do not repeat one wear pattern
    # (config/materials.yaml ageing.barriers; the OBJ writer uses these only for aged materials and printed boards)
    u_off = 0.0 if board else float(abs(p[0, 0] * 0.731 + p[0, 1] * 0.317) % 16.0)

    def ring(j, squeeze=1.0, low=1.0):
        return [P(*(p[j] + side[j] * (w / 2) * a * squeeze), zz[j] + h * b * (low if b > 0.5 else 1.0)) for a, b in prof]

    rings = [ring(j, 0.86 if join[j] else 1.0, 0.95 if join[j] else 1.0) for j in range(len(p))]
    for k in range(len(p) - 1):
        for q in range(len(prof) - 1):
            a0, b0 = prof[q]
            a1, b1 = prof[q + 1]
            left = a0 + a1 >= 0
            if abs(b1 - b0) < 1e-9:                       # the crown
                nn = np.array([0.0, 0.0, 1.0])
            else:
                nn = np.array([*(side[k] * (1.0 if left else -1.0)), 0.35 if min(b0, b1) > 0.6 else 0.0])
            A_, B_ = (total - s[k], total - s[k + 1]) if left else (s[k], s[k + 1])
            A_, B_ = A_ + u_off, B_ + u_off
            v0, v1 = float(np.clip(b0, 0.0, 1.0)), float(np.clip(b1, 0.0, 1.0))
            uv = [(A_, v0), (B_, v0), (B_, v1), (A_, v1)]
            vn_ = None
            if soft:
                def vnv(kk, qq):
                    sa, sb = pn_[qq]
                    v_ = np.array([*(side[kk] * sa), sb])
                    return v_ / max(np.linalg.norm(v_), 1e-9)
                vn_ = [vnv(k, q), vnv(k + 1, q), vnv(k + 1, q + 1), vnv(k, q + 1)]
            m.face([rings[k][q], rings[k + 1][q], rings[k + 1][q + 1], rings[k][q + 1]], nn, uv, vn=vn_)
    for j, sg in ((0, -1.0), (len(p) - 1, 1.0)):            # closed, rounded ends: a smaller ring 0.18 m out, then a cap
        tt = np.array([*t[j], 0.0]) * sg
        c2 = p[j] + t[j] * sg * 0.18
        cap = [P(*(c2 + side[j] * (w / 2) * a * 0.6), zz[j] + h * (b * 0.86 if b > 0.5 else b)) for a, b in prof]
        r0 = rings[j]
        for q in range(len(prof) - 1):
            mid = np.array([*(side[j] * np.sign(prof[q][0] + prof[q + 1][0])), 0.4]) + tt
            m.face([r0[q], r0[q + 1], cap[q + 1], cap[q]], mid, [(0.0, 0.0)] * 4 if board else
                   [(u_off + 0.3, float(np.clip(prof[q][1], 0, 1))), (u_off + 0.5, float(np.clip(prof[q + 1][1], 0, 1))),
                    (u_off + 0.5, float(np.clip(prof[q + 1][1], 0, 1))), (u_off + 0.3, float(np.clip(prof[q][1], 0, 1)))])
        cen = np.mean(cap, axis=0)
        for q in range(len(prof) - 1):
            m.face([cap[q], cap[q + 1], cen], tt, [(0.0, 0.0)] * 3 if board else
                   [(u_off + 0.3, float(np.clip(prof[q][1], 0, 1))), (u_off + 0.5, float(np.clip(prof[q + 1][1], 0, 1))),
                    (u_off + 0.4, 0.9)])
    return total


def sheeted_barrier(lay, d, z, P, h, depth, mat, kind="RaceDay", panel_m=3.0, posts=True, board=False, offset_of=None,
                    supports="behind"):
    """Plastic sheeting or a plain banner on a fence (film 2023: bright blue tarpaulin on the fence at Glen Helen,
    f_0308; dark blue banner on the rail fence at Braddan, f_0077; film 2025: one-colour boards at the slow
    corners). Drawn as a body `depth` thick (never a single sheet: Chris, v16q, "thin pieces without an end or
    any depth"): both faces, a top, closed ends, the sheet sagging between the posts (the top dips 5 cm at
    mid-panel and the faces belly out 3 cm), and a steel post standing 12 cm proud of the top at every panel
    joint and at both ends. About 9 triangles a metre. Sizes ESTIMATED from the frames. `board`: a printed
    hoarding (ad_NN): u = metres along, each face reading from its own side, v = 0 at the foot to 1 at the top.
    Supports (thin boards): a post at each joint and a raking foot, on the side AWAY from the road (Chris, 13 Dec 0.19.2
    lap: "metal angular frames ... holding up advertising boards, but the metal is track side"; up to 0.19.2 they stood
    on the -side face, which is the road side for every run drawn along the course on the left). offset_of: the
    course's station_offset(e, n) -> (row, signed offset, along), used to find the road; supports: "behind" (default),
    "none" (no posts or feet), "road_side" (as 0.19.2)."""
    total = float(np.linalg.norm(np.diff(np.asarray(d, float), axis=0), axis=1).sum())
    if total < 0.8:
        return 0.0
    n_pan = max(1, int(round(total / panel_m)))           # whole panels: a post at every second point
    p, zz, s, t, side = _resample(d, z, total / (2 * n_pan))
    m = lay.mesh(kind, mat, *p[len(p) // 2])
    mid = (np.arange(len(p)) % 2) == 1
    hw = depth / 2 + np.where(mid, 0.03, 0.0)
    top = zz + h - np.where(mid, 0.05, 0.0)
    Lf, Rf = p + side * hw[:, None], p - side * hw[:, None]
    vb = -0.1 / h
    u_off = 0.0 if board else float(abs(p[0, 0] * 0.731 + p[0, 1] * 0.317) % 16.0)   # see air_fence
    for k in range(len(p) - 1):
        nn = np.array([*side[k], 0.0])
        # UVs always (aged plain boards read them as printed boards do): u metres along, v 0 at the foot to 1 at the top
        A_, B_ = s[-1] - s[k] + u_off, s[-1] - s[k + 1] + u_off
        uvl = [(A_, vb), (B_, vb), (B_, 1.0), (A_, 1.0)]
        uvr = [(s[k] + u_off, vb), (s[k + 1] + u_off, vb), (s[k + 1] + u_off, 1.0), (s[k] + u_off, 1.0)]
        uvt = [(0.0, 0.0)] * 4 if board else [(A_, 0.98), (B_, 0.98), (B_, 0.99), (A_, 0.99)]
        m.face([P(*Lf[k], zz[k] - 0.1), P(*Lf[k + 1], zz[k + 1] - 0.1), P(*Lf[k + 1], top[k + 1]), P(*Lf[k], top[k])], nn, uvl)
        m.face([P(*Rf[k], zz[k] - 0.1), P(*Rf[k + 1], zz[k + 1] - 0.1), P(*Rf[k + 1], top[k + 1]), P(*Rf[k], top[k])], -nn, uvr)
        m.face([P(*Lf[k], top[k]), P(*Lf[k + 1], top[k + 1]), P(*Rf[k + 1], top[k + 1]), P(*Rf[k], top[k])], np.array([0, 0, 1.0]), uvt)
    for j, sg in ((0, -1.0), (len(p) - 1, 1.0)):
        m.face([P(*Lf[j], zz[j] - 0.1), P(*Rf[j], zz[j] - 0.1), P(*Rf[j], top[j]), P(*Lf[j], top[j])], np.array([*t[j], 0.0]) * sg,
                [(0.0, 0.0)] * 4 if board else [(u_off, vb), (u_off + depth, vb), (u_off + depth, 1.0), (u_off, 1.0)])
    if posts and supports != "none":
        # back[j] = +1 where +side points away from the road, -1 where it points at it (road_side: always -1, as 0.19.2)
        back = -np.ones(len(p))
        if supports != "road_side" and offset_of is not None:
            _, o0, _ = offset_of(p[:, 0], p[:, 1])
            _, o1, _ = offset_of(p[:, 0] + side[:, 0] * 0.3, p[:, 1] + side[:, 1] * 0.3)
            back = np.where(np.abs(o1) > np.abs(o0), 1.0, -1.0)
        for j in range(0, len(p), 2):
            q = p[j] + back[j] * side[j] * (depth / 2 + 0.03) if depth < 0.3 else p[j]
            _octo(lay, "steel_grey", q[0], q[1], zz[j] - 0.1, zz[j] + h + 0.12, 0.03, P=P, kind=kind, sides=4)
            if depth < 0.3:                               # a foot towards the back, as a banner frame stands
                b = q + back[j] * side[j] * 0.45
                _tube(lay, kind, "steel_grey", [q[0], q[1], zz[j] + h * 0.7], [b[0], b[1], zz[j] + 0.02], 0.02, P, sides=3)
    return float(s[-1])


def block_barrier(lay, d, z, P, h=1.05, depth=0.55, kind="RaceDay", module_m=2.7):
    """Red-and-white padded barrier (seen, film 2023: Union Mills f_0108, Ballagarey f_0141, Glen Vine f_0195,
    Kirk Michael f_0480, Glen Duff f_0712): foam modules about 2.7 m long and 1 m high standing end to end at
    the road edge, alternately red and white, square-sided with soft shoulders. Each module is its own closed
    box 3 cm from the next, so every run has ends and depth. 16 triangles a module (6 a metre). Module size
    ESTIMATED from the frames; colours from the atlas (no texture needed)."""
    p, zz, s, t, side = _resample(d, z, module_m)
    prof = [(1.0, -0.05 / h), (1.0, 0.82), (0.72, 1.0), (-0.72, 1.0), (-1.0, 0.82), (-1.0, -0.05 / h)]
    n = 0
    aged = wear.on("pads")       # 0.20.0: worn blocks from the race_pad atlas, each module its own cell
    for k in range(len(p) - 1):
        look = "sign_red" if k % 2 == 0 else "steel_white"
        tk = (p[k + 1] - p[k]) / max(np.linalg.norm(p[k + 1] - p[k]), 1e-9)
        sd = np.array([-tk[1], tk[0]])
        a, b = p[k] + tk * 0.015, p[k + 1] - tk * 0.015
        c = (a + b) / 2
        ra = [P(*(a + sd * (depth / 2) * u), zz[k] + h * v) for u, v in prof]
        rb = [P(*(b + sd * (depth / 2) * u), zz[k + 1] + h * v) for u, v in prof]
        if aged:
            cell = wear.pad_cell("block_red" if k % 2 == 0 else "block_white", *c)
            m = lay.mesh(kind, wear.PAD_MAT, c[0], c[1])
            hv = lambda v_: float(np.clip(v_ * h / wear.BLOCK_SIZE_M[1], 0.0, 1.0))      # noqa: E731
            for q in range(len(prof) - 1):
                u0, v0 = prof[q]
                u1, v1 = prof[q + 1]
                nn = np.array([0.0, 0.0, 1.0]) if abs(v1 - v0) < 1e-9 else np.array([*(sd * np.sign(u0 + u1)), 0.5 if min(v0, v1) > 0.5 else 0.0])
                left = u0 + u1 > 0                       # each long face reads left to right from its own side
                ua, ub = (1.0, 0.0) if left else (0.0, 1.0)
                m.face([ra[q], rb[q], rb[q + 1], ra[q + 1]], nn, [wear.pad_uv(cell, ua, hv(v0)), wear.pad_uv(cell, ub, hv(v0)),
                                                                  wear.pad_uv(cell, ub, hv(v1)), wear.pad_uv(cell, ua, hv(v1))])
            for ring, sg in ((ra, -1.0), (rb, 1.0)):     # the ends: the cell's first 20 cm (strap line and all)
                tt = np.array([*(tk * sg), 0.0])
                eu = lambda i_: wear.pad_uv(cell, 0.1 * (prof[i_][0] + 1) / 2 * 0.75, hv(prof[i_][1]))   # noqa: E731
                m.face([ring[0], ring[1], ring[4], ring[5]], tt, [eu(0), eu(1), eu(4), eu(5)])
                m.face([ring[1], ring[2], ring[3], ring[4]], tt, [eu(1), eu(2), eu(3), eu(4)])
            n += 1
            continue
        for q in range(len(prof) - 1):
            u0, v0 = prof[q]
            u1, v1 = prof[q + 1]
            nn = np.array([0.0, 0.0, 1.0]) if abs(v1 - v0) < 1e-9 else np.array([*(sd * np.sign(u0 + u1)), 0.5 if min(v0, v1) > 0.5 else 0.0])
            lay.look(kind, look, c[0], c[1], [ra[q], rb[q], rb[q + 1], ra[q + 1]], nn, corners=False)
        for ring, sg in ((ra, -1.0), (rb, 1.0)):
            tt = np.array([*(tk * sg), 0.0])
            lay.look(kind, look, c[0], c[1], [ring[0], ring[1], ring[4], ring[5]], tt, corners=False)
            lay.look(kind, look, c[0], c[1], [ring[1], ring[2], ring[3], ring[4]], tt, corners=False)
        n += 1
    return n


def water_block_run(lay, d, z, P, look="air_fence_blue", h=0.8, base=0.55, top=0.24, module_m=1.2, kind="RaceDay",
                    cap="trim_black"):
    """Segmented plastic water-filled barrier blocks standing end to end along the 2D line d (ground heights z)
    (race_day.models.water_blocks, T-105): the Bungalow's car-park mouth (2023 onboard 1027.4-1028.9 s: a low wall of
    segmented blue blocks, flat-topped, about 0.8 m), Kirk Michael's orange forecourt sections (499.6 s). Each block its
    own closed body `module_m` long, 4 cm from the next: an upright foot, faces sloping in to a flat top `top` wide,
    the ends drawn in at the top where the blocks interlock, and a dark filler cap on the top. Hard plastic: flat
    faces. About 30 triangles a block. `look`: one material, or several joined by "|" that the blocks take in turn.
    SEEN: the form, colour and height; ESTIMATED: the sizes."""
    p, zz, s, t, side = _resample(d, z, module_m)
    if len(p) < 2:
        return 0
    hb, ht = base / 2, top / 2
    # half section, one side from the foot to the top: (half-width, height share)
    prof = [(hb, -0.04 / h), (hb, 0.16), (hb * 0.62 + ht * 0.38, 0.58), (ht, 1.0)]
    full = prof + [(-a, b) for a, b in prof[::-1]]
    n = 0
    looks = [l_ for l_ in str(look).split("|") if l_]          # "board_red|bale_white": the blocks alternate
    ms = {l_: lay.mesh(kind, l_, *p[len(p) // 2]) for l_ in looks}
    for k in range(len(p) - 1):
        m = ms[looks[k % len(looks)]]
        tk = (p[k + 1] - p[k]) / max(np.linalg.norm(p[k + 1] - p[k]), 1e-9)
        sd = np.array([-tk[1], tk[0]])
        a, b = p[k] + tk * 0.02, p[k + 1] - tk * 0.02
        za, zb = zz[k], zz[k + 1]
        # the ends lean in 5 cm at the top (the interlocking lugs' shoulder)
        ring = lambda q, zq, sg: [P(*(q - tk * sg * 0.05 * max(v, 0.0) + sd * u), zq + h * v) for u, v in full]   # noqa: E731
        ra, rb = ring(a, za, -1.0), ring(b, zb, 1.0)
        L_ = float(np.linalg.norm(b - a))
        for q in range(len(full) - 1):
            u0, v0 = full[q]
            u1, v1 = full[q + 1]
            if abs(v1 - v0) < 1e-9:
                nn = np.array([0.0, 0.0, 1.0])
            else:
                dv = (v1 - v0) * h                            # outward: across by the rise, up by the step in
                nn = np.array([*(sd * np.sign(u0 + u1)), 0.0]) * abs(dv) + np.array([0.0, 0.0, 1.0]) * abs(u1 - u0)
            m.face([ra[q], rb[q], rb[q + 1], ra[q + 1]], nn, [(0.0, v0), (L_, v0), (L_, v1), (0.0, v1)])
        for r_, sg in ((ra, -1.0), (rb, 1.0)):            # the closed ends, as quads across the section
            tt = np.array([*(tk * sg), 0.0])
            npf = len(prof)
            for q in range(npf - 1):
                i0, i1 = q, q + 1
                j0, j1 = len(full) - 1 - q, len(full) - 2 - q
                m.face([r_[i0], r_[i1], r_[j1], r_[j0]], tt, [(0.0, full[i0][1]), (0.0, full[i1][1]),
                                                               (base, full[j1][1]), (base, full[j0][1])])
        c = (a + b) / 2                                     # the filler cap: a low dark disc on the top
        zc = (za + zb) / 2 + h
        pts = [P(*(c + tk * 0.09 * math.cos(2 * math.pi * i / 6) + sd * 0.09 * math.sin(2 * math.pi * i / 6)), zc + 0.025)
               for i in range(6)]
        lay.look(kind, cap, c[0], c[1], pts, np.array([0.0, 0.0, 1.0]), corners=False)
        n += 1
    return n


def _lantern(lay, kind, c, f, z, P, L=0.72, wd=0.28, th=0.09, look="steel_grey", tilt=0.06):
    """A flat LED street lantern: a wedge-shaped body along `f` from its spigot at c (2D), thicker at the
    column end, with a pale light panel underneath (the old head had no underside, so it was a hole from the
    road). 12 triangles."""
    c = np.asarray(c, float)
    v = np.array([-f[1], f[0]])
    a, b = c, c + f * L
    za, zb = z, z + L * tilt
    hw0, hw1 = wd * 0.32, wd / 2
    top = [P(*(a + v * hw0), za + th), P(*(b + v * hw1), zb + th * 0.55), P(*(b - v * hw1), zb + th * 0.55), P(*(a - v * hw0), za + th)]
    bot = [P(*(a + v * hw0), za), P(*(b + v * hw1), zb), P(*(b - v * hw1), zb), P(*(a - v * hw0), za)]
    lay.look(kind, look, c[0], c[1], top, np.array([0, 0, 1.0]), corners=False)
    lay.look(kind, "sign_cream", c[0], c[1], bot, np.array([0, 0, -1.0]), corners=False)
    for i0, i1, nrm in ((0, 1, v), (1, 2, f), (2, 3, -v), (3, 0, -f)):
        lay.look(kind, look, c[0], c[1], [bot[i0], bot[i1], top[i1], top[i0]], np.array([*nrm, 0.0]), corners=False)


def lamp_head(lay, x, y, z, t, f, P, style="column", kind="Poles", h=None, look=None):
    """Street lamps as the films show them (Chris, v16q: "the top of lamp-posts look terrible": a flat bar on a
    pole, no lantern). Seen: tall galvanised columns with a short raked arm and a flat LED lantern in Douglas and
    the villages (film 2023 f_0077 Braddan, slow lap), black columns with a hanging lantern in Ramsey; the
    concrete swan necks are ESTIMATED (older village columns). Heights and arm lengths ESTIMATED.
        column    8 m tapered column, 1.1 m arm rising 12 degrees, flat LED lantern        ~56 triangles
        column6   6 m column, lantern on a 0.3 m spigot at the top                         ~40
        swan      6.5 m concrete column, swan neck over the road, lantern hanging level    ~64
        heritage  5 m black column on a fluted base, crook arm, hexagonal lantern and cap  ~80
        pole      lantern on a short bracket high on an 8 m timber pole (Glen Vine, Ballaugh) ~36
    look: the column's paint where the films show one (furniture audit 13 Dec: blue on lower Bray Hill, green at Union
    Mills, teal in Ramsey; galvanised grey or black otherwise)."""
    f = np.asarray(f, float)
    c = np.array([x, y])
    if style == "pole":                                   # SEEN 2023 film 137.7-149 s, 558-571 s; sizes ESTIMATED
        h = h or 8.0
        _octo(lay, "pole_wood", x, y, z - 0.3, z + h, 0.14, 0.11, P=P, kind=kind, sides=6)
        _tube(lay, kind, look or "steel_grey", [x, y, z + h - 1.6], [*(c + f * 1.0), z + h - 1.35], 0.03, P)
        _lantern(lay, kind, c + f * 0.95, f, z + h - 1.45, P, L=0.55, wd=0.24)
        return
    if style == "heritage":
        k_ = look or "trim_black"
        _octo(lay, k_, x, y, z - 0.2, z + 0.9, 0.16, 0.11, P=P, kind=kind, top=False)
        _octo(lay, k_, x, y, z + 0.9, z + 5.0, 0.075, 0.055, P=P, kind=kind, sides=6)
        pts = [(0.0, 4.75), (0.25, 5.15), (0.5, 5.15), (0.6, 4.95)]                 # crook: up, over and down
        for (a0, h0), (a1, h1) in zip(pts, pts[1:]):
            _tube(lay, kind, k_, [*(c + f * a0), z + h0], [*(c + f * a1), z + h1], 0.025, P)
        q = c + f * 0.6
        _octo(lay, "sign_cream", q[0], q[1], z + 4.42, z + 4.82, 0.11, 0.17, P=P, kind=kind, sides=6, top=False)   # glass
        _octo(lay, k_, q[0], q[1], z + 4.82, z + 4.97, 0.2, 0.04, P=P, kind=kind, sides=6)                # cap
        _octo(lay, k_, q[0], q[1], z + 4.36, z + 4.42, 0.07, 0.11, P=P, kind=kind, sides=6, top=False)
        return
    if style == "column6":
        h = h or 6.0
        _octo(lay, look or "steel_grey", x, y, z - 0.2, z + h, 0.085, 0.05, P=P, kind=kind, sides=6, top=False)
        _tube(lay, kind, look or "steel_grey", [x, y, z + h - 0.02], [*(c + f * 0.3), z + h + 0.1], 0.03, P)
        _lantern(lay, kind, c + f * 0.25, f, z + h + 0.06, P, L=0.62, wd=0.26)
        return
    if style == "swan":
        h = h or 6.5
        _octo(lay, "concrete", x, y, z - 0.2, z + h, 0.13, 0.08, P=P, kind=kind, sides=6, top=False)
        pts = [(0.0, h), (0.15, h + 0.55), (0.55, h + 0.8), (1.0, h + 0.7), (1.25, h + 0.45)]
        for (a0, h0), (a1, h1) in zip(pts, pts[1:]):
            _tube(lay, kind, "concrete", [*(c + f * a0), z + h0], [*(c + f * a1), z + h1], 0.045, P)
        _lantern(lay, kind, c + f * 1.05, f, z + h + 0.32, P, L=0.6, wd=0.26, th=0.12, tilt=0.0)
        return
    h = h or 8.0                                          # "column"
    k_ = look or "steel_grey"
    _octo(lay, k_, x, y, z - 0.2, z + h, 0.1, 0.055, P=P, kind=kind, sides=6, top=False)
    _octo(lay, k_, x, y, z - 0.2, z + 1.1, 0.12, 0.12, P=P, kind=kind, sides=6, top=False)       # door section
    arm = [(0.0, h - 0.05), (0.45, h + 0.16), (1.1, h + 0.3)]
    for (a0, h0), (a1, h1) in zip(arm, arm[1:]):
        _tube(lay, kind, k_, [*(c + f * a0), z + h0], [*(c + f * a1), z + h1], 0.035, P)
    _lantern(lay, kind, c + f * 1.02, f, z + h + 0.26, P)


def portaloo(lay, x, y, z, t, f, P, look="sign_blue", kind="Spectators"):
    """Portable toilet cabin (seen at viewing spots in the 2023 and 2025 films; data/raceday_survey.csv): a
    1.1 m square cabin 2.2 m high with a white roof cap, door to the road. Size ESTIMATED.
    0.18.0: a dark skid base, a deeper roof cap with a lip and a vent pipe at the back (2023 film 984.4 s, Black Hut car
    park: blue cabin, white top), so it no longer reads as a plain box. About 50 triangles."""
    import camp_kit
    if camp_kit.on("portaloos"):     # 0.20.0: moulded cabin, door, vent and roof cap in the camp_kit material
        col = {"sign_blue": (0.20, 0.36, 0.72), "metal_green": (0.22, 0.50, 0.30)}.get(look, (0.20, 0.36, 0.72))
        camp_kit.portaloo(lay, x, y, z, t, f, P, colour=col, kind=kind)
        return
    hd = _hd(t)
    fx, fy = (float(f[0]), float(f[1])) if f is not None else (0.0, 0.0)
    _abox(lay, kind, "trim_black", x, y, z - 0.1, P, 1.18, 1.18, 0.2, hd)
    _abox(lay, kind, look, x, y, z + 0.08, P, 1.1, 1.1, 2.07, hd)
    _abox(lay, kind, "steel_white", x, y, z + 2.12, P, 1.22, 1.22, 0.16, hd)
    _octo(lay, "trim_black", x - fx * 0.35 + 0.3 * math.cos(hd), y - fy * 0.35 + 0.3 * math.sin(hd), z + 2.25, z + 2.6,
          0.05, P=P, kind=kind, sides=6)


def tyre_stack(lay, x, y, z, P, n=4, kind="RaceDay"):
    """A stack of car tyres (seen: 2023 film, a few wall ends and gateways; data/raceday_survey.csv): one black
    eight-sided drum 0.62 m across, 0.2 m a tyre. ESTIMATED size."""
    _octo(lay, "trim_black", x, y, z - 0.05, z + 0.2 * n, 0.31, P=P, kind=kind, sides=8)


# ---------------------------------------------------------------------- race-week fixed dressing (T-105, 19 Dec 2026)
def _stube(lay, kind, look, a, b, P, r=0.03):
    """A scaffold tube from 3D point a to b: a four-sided square-section bar (r half its width), no ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = float(np.linalg.norm(d))
    if L < 1e-6:
        return
    u = d / L
    ref = np.array([0.0, 0.0, 1.0]) if abs(u[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    e1 = np.cross(u, ref)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    cs = [e1 * r + e2 * r, -e1 * r + e2 * r, -e1 * r - e2 * r, e1 * r - e2 * r]
    for k in range(4):
        c0, c1 = cs[k], cs[(k + 1) % 4]
        nrm = (c0 + c1) / 2
        lay.look(kind, look, float(a[0]), float(a[1]), [P(*(a + c0)), P(*(a + c1)), P(*(b + c1)), P(*(b + c0))],
                 nrm, corners=False)


def tyre_stack_real(lay, x, y, z, P, n=4, kind="RaceDay", seed=0, strap=True):
    """A hand-stacked column of car tyres (T-105; SEEN 2023 onboard: the Gooseneck wall end 862.4 s, the lay-by island
    at 29,771 R 606.8 s, Ballacraine 251.2 s): each tyre its own 12-sided drum 0.62 m across and 0.2 m high with its
    shoulders rolled in, the next one set a few centimetres off centre as stacked by hand, the open bead (0.2 m radius)
    dark on top with the hole's inner wall, and a grey ratchet strap down two sides. ESTIMATED: sizes, the offsets, the
    strap. About 110 triangles a tyre. race_day.models.tyre_stack: false = the plain eight-sided drum (tyre_stack)."""
    rng = np.random.default_rng(int(abs(x * 7 + y * 13)) % 100000 + seed)
    R, Ri, H, sh = 0.31, 0.2, 0.2, 0.035
    sides = 12
    ang = np.linspace(0, 2 * np.pi, sides + 1)[:-1]
    cx, cy = x, y

    def face(pts, nrm):
        lay.look(kind, "trim_black", x, y, pts, np.asarray(nrm, float), corners=False)
    for k in range(n):
        cx_, cy_ = cx + rng.uniform(-0.035, 0.035), cy + rng.uniform(-0.035, 0.035)
        z0 = z - 0.03 + k * H
        rings = [(z0, R - sh), (z0 + sh, R), (z0 + H - sh, R), (z0 + H, R - sh)]
        for b in range(3):
            (za, ra), (zb, rb) = rings[b], rings[b + 1]
            for i in range(sides):
                a0, a1 = ang[i], ang[(i + 1) % sides]
                c0, c1 = np.array([math.cos(a0), math.sin(a0)]), np.array([math.cos(a1), math.sin(a1)])
                nz = -0.6 if b == 0 else 0.6 if b == 2 else 0.0
                face([P(cx_ + c0[0] * ra, cy_ + c0[1] * ra, za), P(cx_ + c1[0] * ra, cy_ + c1[1] * ra, za),
                        P(cx_ + c1[0] * rb, cy_ + c1[1] * rb, zb), P(cx_ + c0[0] * rb, cy_ + c0[1] * rb, zb)], np.array([*((c0 + c1) / 2), nz]))
        if k == n - 1:                                        # the top: the sidewall down to the bead, and the hole's wall
            zt = z0 + H
            for i in range(sides):
                a0, a1 = ang[i], ang[(i + 1) % sides]
                c0, c1 = np.array([math.cos(a0), math.sin(a0)]), np.array([math.cos(a1), math.sin(a1)])
                face([P(cx_ + c0[0] * (R - sh), cy_ + c0[1] * (R - sh), zt), P(cx_ + c1[0] * (R - sh), cy_ + c1[1] * (R - sh), zt),
                        P(cx_ + c1[0] * Ri, cy_ + c1[1] * Ri, zt - 0.02), P(cx_ + c0[0] * Ri, cy_ + c0[1] * Ri, zt - 0.02)], np.array([0.0, 0.0, 1.0]))
                face([P(cx_ + c0[0] * Ri, cy_ + c0[1] * Ri, zt - 0.02), P(cx_ + c1[0] * Ri, cy_ + c1[1] * Ri, zt - 0.02),
                        P(cx_ + c1[0] * Ri, cy_ + c1[1] * Ri, zt - 0.5), P(cx_ + c0[0] * Ri, cy_ + c0[1] * Ri, zt - 0.5)], np.array([*(-(c0 + c1) / 2), 0.0]))
    if strap:
        top = z - 0.03 + n * H
        for sg in (-1.0, 1.0):                                # strap down two opposite sides, over the top
            q = np.array([cx + sg * (R + 0.006), cy])
            _abox(lay, kind, "steel_grey", q[0], q[1], z - 0.03, P, 0.012, 0.05, n * H + 0.01, 0.0)
        _abox(lay, kind, "steel_grey", cx, cy, top - 0.005, P, 2 * R + 0.02, 0.05, 0.012, 0.0)


def scaffold_platform(lay, x, y, z, t, f, P, h=2.0, w=3.0, d=2.0, board=None, kind="RaceDay", ladder=True):
    """A race-week scaffold platform behind the road edge (T-105; SEEN 2023 onboard: Greeba 195.1 s "scaffold platform
    with red board", Glen Helen 294.4 s, Guthrie's 918.1 s "about 2 m high with steps", Verandah 993.5 s): galvanised
    standards at the corners and mid-span, ledgers and transoms at mid-height and under the deck, a diagonal brace on
    each end, a boarded deck, double guard rails and toe boards on the three open sides, a ladder at the back, and a
    board or banner across the road-side rail in the colour the notes give (board: a look, or None). Nobody on it.
    t along the road, f towards it. ESTIMATED: every size (the notes give 'about 2 m high'). About 330 triangles."""
    c = np.array([x, y])
    hd = _hd(t)
    tube = "steel_grey"
    hw, hdp = w / 2, d / 2
    zd = z + h
    legs = [c + t * a * hw + f * b * hdp for a in (-1, 0, 1) for b in (-1, 1)]
    for q in legs:                                            # standards to the top rail, a base plate each
        _abox(lay, kind, tube, q[0], q[1], z - 0.25, P, 0.05, 0.05, h + 1.25, hd)
        _abox(lay, kind, "concrete", q[0], q[1], z - 0.04, P, 0.2, 0.2, 0.06, hd)
    for zz in (z + 0.15, z + h / 2, zd - 0.06):                # ledgers along the road, transoms across
        for b in (-1, 1):
            a_, b_ = c - t * hw + f * b * hdp, c + t * hw + f * b * hdp
            _stube(lay, kind, tube, (*a_, zz), (*b_, zz), P)
        for a in (-1, 0, 1):
            a_, b_ = c + t * a * hw - f * hdp, c + t * a * hw + f * hdp
            _stube(lay, kind, tube, (*a_, zz), (*b_, zz), P)
    for a in (-1, 1):                                         # end braces
        p0, p1 = c + t * a * hw - f * hdp, c + t * a * hw + f * hdp
        _stube(lay, kind, tube, (*p0, z + 0.15), (*p1, zd - 0.06), P)
    for b in (-1, 1):                                         # long-side braces, one bay each
        p0, p1 = c - t * hw + f * b * hdp, c + f * b * hdp
        _stube(lay, kind, tube, (*p0, z + 0.15), (*p1, zd - 0.06), P)
    _abox(lay, kind, "pole_wood", x, y, zd, P, w + 0.1, d + 0.1, 0.06, hd)           # boarded deck
    for b, sides_ in ((1, "road"), (-1, "back")):
        q = c + f * b * hdp
        for zz in (zd + 0.5, zd + 1.0):
            _stube(lay, kind, tube, (*(q - t * hw), zz), (*(q + t * hw), zz), P)
        if sides_ == "road":
            _abox(lay, kind, "pole_wood", q[0], q[1], zd + 0.06, P, w, 0.03, 0.15, hd)   # toe board
    for a in (-1, 1):
        q = c + t * a * hw
        for zz in (zd + 0.5, zd + 1.0):
            _stube(lay, kind, tube, (*(q - f * hdp), zz), (*(q + f * hdp), zz), P)
        _abox(lay, kind, "pole_wood", q[0], q[1], zd + 0.06, P, 0.03, d, 0.15, hd)
    if board:                                                 # board or banner on the road-side rail
        q = c + f * (hdp + 0.04)
        rect(lay, board, c, q - t * (hw - 0.1), q + t * (hw - 0.1), zd + 0.2, zd + 1.0, f, P, 0.0, kind)
        rect(lay, board, c, q - t * (hw - 0.1), q + t * (hw - 0.1), zd + 0.2, zd + 1.0, -f, P, -0.01, kind)
    if ladder:                                                # ladder at the back, leaning in
        q = c - f * (hdp + 0.35) + t * (hw - 0.5)
        for s in (-0.22, 0.22):
            a_ = q + t * s
            _stube(lay, kind, tube, (*a_, z), (*(a_ + f * 0.35), zd + 0.9), P, r=0.025)
        for k in range(1, int(h / 0.3) + 1):
            u = k * 0.3 / (h + 0.9)
            a_ = q + f * 0.35 * u
            _stube(lay, kind, tube, (*(a_ - t * 0.22), z + k * 0.3), (*(a_ + t * 0.22), z + k * 0.3), P, r=0.015)


def scaffold_stand(lay, x, y, z, t, f, P, length=24.0, rows=5, rise=0.45, tread=0.8, bay=2.5, banner=None,
                   kind="RaceDay", seat="steel_grey", deck="pole_wood", tube="steel_grey", z_ground=None):
    """A race-week scaffold spectator stand, nobody on it (T-105 slice 3; SEEN 2023 onboard 13.1 s (opposite the pits),
    18.4 s (Glencrutchery Road), 25.4 s (Hillary Park, a bare frame), 81.0 s (Braddan churchyard), 501.9 s (Kirk
    Michael to Rhencullen, empty, a red banner on top)): galvanised standards on a `bay` grid along the road and at every
    row line across it, ledgers along each row, a raking transom down each bay line, timber footboards and a grey seat
    plank on every row, stepping up away from the road, double guard rails along the back and up both ends, diagonal
    braces in the end frames and the back, and a banner board on poles over the back rail when `banner` (a look) is
    given. Open: the tubes, decks and planks only, so the field and the sky read through it as in the films. (x, y, z):
    the middle of its front line on the ground; t along the road, f towards it. z_ground(x, y) gives each standard its
    own foot (else z). ESTIMATED: every size (rows, rise, tread, bay). About 60 triangles a bay and row."""
    c = np.array([x, y], float)
    t = np.asarray(t, float) / max(np.linalg.norm(t), 1e-9)
    f = np.asarray(f, float) / max(np.linalg.norm(f), 1e-9)
    hd = _hd(t)
    nb = max(1, int(round(length / bay)))
    hw = length / 2
    al = np.linspace(-hw, hw, nb + 1)                           # standard lines along the road
    back = [c - f * tread * k for k in range(rows + 1)]          # row lines, front (k = 0) to back (k = rows)
    zg = (lambda q: float(z_ground(q[0], q[1]))) if z_ground is not None else (lambda q: z)
    zt = [z + rise * (k + 1) for k in range(rows)]               # each row's footboard level

    def lvl(k):                                                 # top of the frame on row line k
        return zt[min(k, rows - 1)] if k < rows else zt[-1] + 1.05
    for a in al:                                                # standards, base plates
        for k in range(rows + 1):
            q = back[k] + t * a
            g = zg(q)
            top = lvl(k) if k < rows else zt[-1] + 1.05
            _abox(lay, kind, tube, q[0], q[1], g - 0.25, P, 0.05, 0.05, top - g + 0.25, hd)
            _abox(lay, kind, "concrete", q[0], q[1], g - 0.04, P, 0.18, 0.18, 0.06, hd)
    for k in range(rows + 1):                                   # ledgers along each line: under the row, and low
        q = back[k]
        zz = lvl(k) - 0.06 if k < rows else zt[-1] - 0.06
        _stube(lay, kind, tube, (*(q - t * hw), zz), (*(q + t * hw), zz), P)
        _stube(lay, kind, tube, (*(q - t * hw), zg(q) + 0.2), (*(q + t * hw), zg(q) + 0.2), P)
    for a in al:                                                # raking transom down each bay line, and a foot tie
        q0, q1 = back[0] + t * a, back[rows] + t * a
        _stube(lay, kind, tube, (*q0, zt[0] - 0.06), (*q1, zt[-1] - 0.06), P)
    for a in (al[0], al[-1]):                                   # end braces, one per bay of depth
        for k in range(rows):
            q0, q1 = back[k] + t * a, back[k + 1] + t * a
            _stube(lay, kind, tube, (*q0, zg(q0) + 0.2), (*q1, lvl(k + 1) - 0.1 if k + 1 < rows else zt[-1] - 0.1), P)
    for j in range(0, nb, 2):                                   # back braces, every other bay
        q0, q1 = back[rows] + t * al[j], back[rows] + t * al[j + 1]
        _stube(lay, kind, tube, (*q0, zg(q0) + 0.2), (*q1, zt[-1] - 0.1), P)
    for k in range(rows):                                       # footboards and the seat plank on each row
        q = c - f * (tread * (k + 0.5))
        _abox(lay, kind, deck, q[0], q[1], zt[k] - 0.05, P, length + 0.1, tread - 0.02, 0.05, hd)
        qs = c - f * (tread * (k + 0.78))
        _abox(lay, kind, seat, qs[0], qs[1], zt[k] + 0.40, P, length, 0.28, 0.04, hd)
        for a in al:                                            # the seat's legs on each standard line
            ql = qs + t * a
            _abox(lay, kind, tube, ql[0], ql[1], zt[k], P, 0.04, 0.04, 0.40, hd)
    qb = back[rows]
    for zz in (zt[-1] + 0.5, zt[-1] + 1.0):                     # back guard rails
        _stube(lay, kind, tube, (*(qb - t * hw), zz), (*(qb + t * hw), zz), P)
    for a in (-hw, hw):                                         # end guard rails, raking with the rows
        q0, q1 = back[0] + t * a, back[rows] + t * a
        for dz in (0.5, 1.0):
            _stube(lay, kind, tube, (*q0, zt[0] + dz), (*q1, zt[-1] + dz), P)
    if banner:                                                  # banner board on two poles over the back rail
        bw = min(4.0, length * 0.4)
        for s_ in (-1, 1):
            q = qb + t * s_ * bw / 2
            _stube(lay, kind, tube, (*q, zt[-1] + 1.0), (*q, zt[-1] + 2.9), P)
        q = qb + f * 0.04
        rect(lay, banner, c, q - t * bw / 2, q + t * bw / 2, zt[-1] + 2.0, zt[-1] + 2.8, f, P, 0.0, kind)
        rect(lay, banner, c, q - t * bw / 2, q + t * bw / 2, zt[-1] + 2.0, zt[-1] + 2.8, -f, P, -0.01, kind)


def site_cabin(lay, x, y, z, t, f, P, look="metal_green", kind="RaceDay", w=3.0, d=2.4, h=2.5):
    """A steel site cabin or container used as a marshals' post (T-105; SEEN 2023 onboard: 'green container or shelter
    behind marshals' 385.9 s, 'green cabin at lay-by' 935.0 s, 'dark green cabin or container' 1128.7 s): a box on
    timber bearers, ribbed walls (dark vertical ribs every 0.3 m on the long faces), a window with a white frame and a
    steel door on the road face, a shallow roof lip. ESTIMATED: every size (a 10 ft cabin). About 150 triangles.
    race_day.models.hut_from_notes: false = the 2.4 m timber hut."""
    c = np.array([x, y])
    hd = _hd(t)
    for s in (-1, 1):                                          # bearers
        q = c + t * s * (w / 2 - 0.3)
        _abox(lay, kind, "pole_wood", q[0], q[1], z - 0.1, P, 0.15, d, 0.25, hd)
    z0 = z + 0.15
    _abox(lay, kind, look, x, y, z0, P, w, d, h, hd)
    _abox(lay, kind, look, x, y, z0 + h, P, w + 0.08, d + 0.08, 0.08, hd)          # roof lip
    for b in (-1, 1):                                          # ribs on the long faces
        q = c + f * b * (d / 2)
        for u in np.arange(-w / 2 + 0.3, w / 2 - 0.2, 0.3):
            rect(lay, "trim_black" if look == "metal_green" else "steel_grey", c, q + t * (u - 0.015), q + t * (u + 0.015),
                 z0 + 0.05, z0 + h - 0.05, f * b, P, 0.012, kind)
    front = c + f * (d / 2)
    rect(lay, "frame_white", c, front - t * (w * 0.38), front + t * (w * 0.02), z0 + 1.0, z0 + 1.9, f, P, 0.02, kind)
    rect(lay, "win:modern_dark", c, front - t * (w * 0.35), front - t * (w * 0.01), z0 + 1.05, z0 + 1.85, f, P, 0.03, kind)
    rect(lay, "steel_grey", c, front + t * (w * 0.12), front + t * (w * 0.12 + 0.9), z0 + 0.02, z0 + 2.0, f, P, 0.03, kind)
    q = front + t * (w * 0.12 + 0.75)
    _abox(lay, kind, "trim_black", *(q + f * 0.05), z0 + 0.95, P, 0.05, 0.06, 0.15, hd)    # door handle


# ---------------------------------------------------------------------- T-105 slice 5: marshals' huts at the corners
def _tilted_slab(lay, kind, look, c, corners, zz, th, P, wall_look=None):
    """A thin roof slab over four plan corners (in order round the plan) at heights zz: top, underside, and its four
    edges (the fascia) in wall_look or the slab's look. 12 triangles."""
    top_ = [P(*corners[k], zz[k] + th) for k in range(4)]
    bot_ = [P(*corners[k], zz[k]) for k in range(4)]
    a, b = np.r_[corners[1] - corners[0], zz[1] - zz[0]], np.r_[corners[3] - corners[0], zz[3] - zz[0]]
    up = np.cross(a, b)
    if up[2] < 0:
        top_, bot_, up = top_[::-1], bot_[::-1], -up
    lay.look(kind, look, c[0], c[1], top_, up, corners=False)
    lay.look(kind, look, c[0], c[1], bot_[::-1], -up, corners=False)
    for k in range(4):
        j = (k + 1) % 4
        nn = np.array([*((corners[k] + corners[j]) / 2 - c), 0.0])
        lay.look(kind, wall_look or look, c[0], c[1], [P(*corners[k], zz[k]), P(*corners[j], zz[j]),
                                                       P(*corners[j], zz[j] + th), P(*corners[k], zz[k] + th)], nn)


def steel_store(lay, x, y, z, t, f, P, w=2.4, d=2.2, h=2.3, units=1, look="metal_green", kind="RaceDay", vent=False,
                door_to_road=False, sink=0.3):
    """A marshals' green steel store, the kind standing in a field behind a gate or on hard-standing at a junction
    (T-105 slice 5; SEEN 360 lap 1,334.0 s at 18,350 R: a plain box of vertical ribbed sheeting, no window on the road
    face, a flat roof with a thin lip; 1,434.8 s at Barregarrow, 20,340 R, with a white vent dome on its roof; the 2023
    onboard 731.5 s at Sky Hill, 36,090 L: two side by side, a door open to the road). `w` along the road (all units),
    `d` toward it (f), `h` to the roof. The walls go `sink` metres below z so the box sits on sloping ground with no gap.
    ESTIMATED: every size (about a 8 ft store), the rib pitch 0.3 m. About 45 triangles a unit."""
    c = np.array([x, y], float)
    t = np.asarray(t, float) / max(np.linalg.norm(t), 1e-9)
    f = np.asarray(f, float) / max(np.linalg.norm(f), 1e-9)
    hd = _hd(t)
    uw = w / max(units, 1)
    for k in range(max(units, 1)):
        cu = c + t * (-w / 2 + uw * (k + 0.5))
        _abox(lay, kind, look, cu[0], cu[1], z - sink, P, uw - 0.04, d, h + sink, hd)
        _abox(lay, kind, look, cu[0], cu[1], z + h, P, uw + 0.04, d + 0.08, 0.07, hd)            # roof lip
        for b in (-1.0, 1.0):                                                                     # ribs, road face and back
            q = cu + f * b * (d / 2)
            for u in np.arange(-uw / 2 + 0.3, uw / 2 - 0.15, 0.3):
                rect(lay, "trim_black", cu, q + t * (u - 0.02), q + t * (u + 0.02), z + 0.03, z + h - 0.05, f * b, P,
                     0.012, kind)
        if door_to_road and k == 0:                                                               # the door, open: dark
            q = cu + f * (d / 2)
            rect(lay, "trim_black", cu, q - t * 0.45, q + t * 0.45, z + 0.02, z + 1.95, f, P, 0.02, kind)
    e = c - t * (w / 2)                                                                           # a door on the near end
    rect(lay, "steel_grey", c, e + f * 0.45, e - f * 0.45, z + 0.02, z + 1.95, -t, P, 0.02, kind)
    if vent:                                                                                      # the white vent dome
        _octo(lay, "steel_white", x, y, z + h + 0.07, z + h + 0.22, 0.22, 0.12, P=P, kind=kind, sides=6)


def timber_hut(lay, x, y, z, t, f, P, w=2.4, d=1.9, h=2.25, roof="mono", hatch=False, wall="timber_dark",
               roof_look="felt_dark", kind="RaceDay", sink=0.3):
    """A small marshals' timber hut (T-105 slice 5): stained boarding with cover strips, a door on the end that faces
    the oncoming riders, and either a felt roof falling to the back (roof="mono"; SEEN 360 lap 950.6-950.9 s, Gorse Lea
    11,365 L: a brown box with a flat roof over-sailing its front, behind the bales) or a pitched slate roof along the
    road with a serving hatch and sill to the road (roof="gable", hatch=True; SEEN car 2022 2,256.5 s and 360 lap
    2,616.8-2,617.6 s, Ramsey Hairpin 39,336 R, beside the "2" board). `w` along the road, `d` toward it (f). Walls go
    `sink` below z for sloping ground. ESTIMATED: every size. About 60-75 triangles."""
    c = np.array([x, y], float)
    t = np.asarray(t, float) / max(np.linalg.norm(t), 1e-9)
    f = np.asarray(f, float) / max(np.linalg.norm(f), 1e-9)
    hd = _hd(t)
    _abox(lay, kind, wall, x, y, z - sink, P, w, d, h + sink, hd, top=roof != "mono")
    front = c + f * (d / 2)
    for u in np.arange(-w / 2 + 0.3, w / 2 - 0.15, 0.3):                                          # cover strips, road face
        rect(lay, wall, c, front + t * (u - 0.025), front + t * (u + 0.025), z, z + h - 0.02, f, P, 0.015, kind)
    if hatch:                                                                                     # hatch and sill
        rect(lay, "trim_black", c, front - t * (w * 0.32), front + t * (w * 0.32), z + 1.05, z + 1.8, f, P, 0.02, kind)
        q = front + f * 0.1
        _abox(lay, kind, "timber_dark", q[0], q[1], z + 1.0, P, w * 0.7, 0.25, 0.05, hd)
    e = c - t * (w / 2)                                                                           # door on the near end
    rect(lay, "door", c, e + f * 0.4, e - f * 0.4, z, z + 1.95, -t, P, 0.02, kind)
    if roof == "mono":                                                                            # falls 0.2 m to the back
        corners = [c + t * su * (w / 2 + 0.12) + f * sf_ for su, sf_ in ((-1, -(d / 2 + 0.1)), (1, -(d / 2 + 0.1)),
                                                                         (1, d / 2 + 0.3), (-1, d / 2 + 0.3))]
        _tilted_slab(lay, kind, roof_look, c, corners, [z + h - 0.2, z + h - 0.2, z + h, z + h], 0.08, P, wall_look=wall)
    else:                                                                                         # gable along the road
        rise, ov = 0.7, 0.2
        p0, p1 = c - t * (w / 2 + ov), c + t * (w / 2 + ov)
        n = f
        for s in (1, -1):
            e0, e1 = p0 + n * s * (d / 2 + ov), p1 + n * s * (d / 2 + ov)
            pts = [P(*e0, z + h - 0.1), P(*e1, z + h - 0.1), P(*p1, z + h + rise), P(*p0, z + h + rise)]
            lay.look(kind, roof_look, x, y, pts if s > 0 else pts[::-1], np.array([*(n * s), 1.0]), corners=True)
        for p, s in ((c - t * w / 2, -1), (c + t * w / 2, 1)):                                    # the gable ends
            a, b = p - n * d / 2, p + n * d / 2
            tri = [P(*a, z + h), P(*b, z + h), P(*p, z + h + rise * (d / 2) / (d / 2 + ov) + 0.05)]
            lay.look(kind, wall, x, y, tri if s > 0 else tri[::-1], np.array([*(t * s), 0.0]), corners=False)
