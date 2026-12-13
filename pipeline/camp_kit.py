"""Race-day camp kit, modelled and textured (Chris, 13 Dec 2026, 0.19.2 lap: "Camper vans, tents, motorbikes, portaloos
need improved modelling and textures"): camper vans and coachbuilt motorhomes with rounded bodies, windows, wheels, a
roof line and plain liveries (white or cream with stripes, no brands); dome, tunnel and bell tents with their poles,
seams, doors and guy lines drawn on; portable toilets with a moulded cabin, door, vent and roof cap, no logos.

All of it is ONE opaque material, `camp_kit` (one 2048 x 2048 colour map, our own drawings, made here), so each chunk
gets one more object at most. Tents and toilets are drawn in light neutral tones and coloured by vertex colour, as the
crowd atlas does; the vans carry their own liveries. Motorbikes stay in the crowd cut-out atlas (pipeline/crowds.py:
draw_bike, bike_body), drawn afresh with a solid tank, seat and bars.

Switches: config/crowds.yaml `camp_kit` (enabled, campers, tents, portaloos, bikes); off = the 0.19.2 models.
Sizes ESTIMATED from common UK models (panel-van conversions about 5.4 x 2.0 x 2.6 m, coachbuilt motorhomes about
6.8 x 2.3 x 3.0 m with an over-cab luton; dome tents 2.2-3.4 m; tunnel tents 3.6-5 m; a portable toilet 1.1 m square,
2.3 m high). Seen in the 2023 film: blue and green toilet cabins with white roofs (984.4 s Black Hut; data/raceday_survey.csv
rows), campsites of mixed tents and white vans (Braddan, Glen Lough).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
MAT = "camp_kit"
AW = AH = 2048
S = 2                                  # supersampling of the drawings

CELLS: dict[str, tuple[int, int, int, int]] = {}
for _k in range(4):
    CELLS[f"camper_{_k}"] = (_k * 512, 0, 512, 256)
    CELLS[f"motorhome_{_k}"] = (_k * 512, 256, 512, 256)
    CELLS[f"camper_back_{_k}"] = (_k * 256, 512, 256, 256)
    CELLS[f"motorhome_back_{_k}"] = (1024 + _k * 256, 512, 256, 256)
    CELLS[f"camper_front_{_k}"] = (_k * 256, 1536, 256, 256)
    CELLS[f"motorhome_front_{_k}"] = (1024 + _k * 256, 1536, 256, 256)
CELLS["dome"] = (0, 768, 512, 256)
CELLS["tunnel"] = (512, 768, 512, 256)
CELLS["tunnel_end"] = (1024, 768, 256, 256)
CELLS["bell"] = (1280, 768, 512, 256)
CELLS["loo_side"] = (0, 1024, 256, 512)
CELLS["loo_door"] = (256, 1024, 256, 512)
CELLS["loo_roof"] = (512, 1024, 256, 256)
CELLS["body"] = (1792, 768, 64, 64)
CELLS["glass"] = (1856, 768, 64, 64)
CELLS["dark"] = (1920, 768, 64, 64)
CELLS["roof"] = (1984, 768, 64, 64)
CELLS["grey"] = (1792, 832, 64, 64)

# vehicles: length, width, height (m); the side cell spans L x L/2
VANS = {"camper": (5.4, 2.0, 2.6), "motorhome": (6.8, 2.3, 3.0)}
R_WHEEL = {"camper": 0.34, "motorhome": 0.37}
WHEELS = {"camper": (0.95, 5.4 - 1.25), "motorhome": (1.0, 6.8 - 2.05)}


def profile(name):
    """Side outline, nose at along = 0, clockwise in (along, height) from the front foot."""
    L, _, H = VANS[name]
    if name == "camper":       # panel-van conversion with a high top: bonnet, raked screen, rounded roof cap
        return [(0.06, 0.32), (0.0, 0.55), (0.02, 0.85), (0.12, 0.98), (0.55, 1.08), (0.80, 1.16), (1.30, 1.92),
                (1.42, 2.30), (1.60, 2.52), (1.85, H), (L - 0.25, H), (L - 0.08, 2.52), (L, 2.35), (L, 0.42),
                (L - 0.06, 0.32)]
    return [(0.06, 0.34), (0.0, 0.58), (0.02, 0.88), (0.14, 1.0), (0.55, 1.10), (0.78, 1.18), (1.25, 1.95),   # coachbuilt
            (1.10, 2.12), (0.65, 2.22), (0.40, 2.40), (0.42, 2.70), (0.62, 2.92), (0.95, H), (L - 0.2, H),
            (L - 0.04, 2.9), (L, 2.7), (L, 0.45), (L - 0.08, 0.34)]


# four plain liveries, no brands: base colour, stripes (colour, height of the band's centre at the front and the back, width)
LIVERIES = [
    ((0.94, 0.94, 0.93), [((0.42, 0.43, 0.46), 0.70, 1.25, 0.16), ((0.55, 0.12, 0.14), 0.88, 1.45, 0.06)]),
    ((0.92, 0.89, 0.80), [((0.45, 0.30, 0.18), 0.95, 0.95, 0.12), ((0.85, 0.50, 0.15), 1.10, 1.10, 0.05)]),
    ((0.95, 0.95, 0.95), [((0.12, 0.30, 0.55), 0.80, 1.55, 0.10), ((0.15, 0.55, 0.60), 0.97, 1.75, 0.05)]),
    ((0.76, 0.78, 0.79), [((0.30, 0.31, 0.33), 0.55, 0.55, 0.34), ((0.70, 0.10, 0.10), 0.80, 0.80, 0.03)]),
]


def cfg():
    c = (yaml.safe_load((ROOT / "config/crowds.yaml").read_text()) or {}).get("camp_kit") or {}
    return c


def on(part):
    c = cfg()
    return bool(c.get("enabled", False)) and bool(c.get(part, True))


def uv(cell, a, b, pad=1.5):
    """OBJ (u, v) of the point (a, b) in 0..1 shares of a cell (a left to right, b bottom to top)."""
    x, y, w, h = CELLS[cell]
    a = min(max(a, 0.0), 1.0)
    b = min(max(b, 0.0), 1.0)
    return ((x + pad + a * (w - 2 * pad)) / AW, 1 - (y + h - pad - b * (h - 2 * pad)) / AH)


def uv_solid(cell):
    return [uv(cell, 0.3, 0.3), uv(cell, 0.7, 0.3), uv(cell, 0.7, 0.7), uv(cell, 0.3, 0.7)]


# ----------------------------------------------------------------------------- drawing
def _c(rgb, a=1.0):
    return tuple(int(round(255 * max(0.0, min(1.0, v)))) for v in rgb) + (int(255 * a),)


class _Pen:
    """Draws in metres into a cell: (along, height) with height up; `span` metres across the cell width."""

    def __init__(self, w, h, span_w, span_h, bg=(0.5, 0.5, 0.5)):
        self.W, self.H = w * S, h * S
        self.im = Image.new("RGBA", (self.W, self.H), _c(bg))
        self.d = ImageDraw.Draw(self.im)
        self.sw, self.sh = span_w, span_h

    def X(self, a):
        return a / self.sw * self.W

    def Y(self, b):
        return self.H - b / self.sh * self.H

    def poly(self, pts, col, outline=None, width=1):
        self.d.polygon([(self.X(a), self.Y(b)) for a, b in pts], fill=_c(col) if col else None,
                       outline=_c(outline) if outline else None, width=width * S)

    def rect(self, a0, b0, a1, b1, col, r=0.0, outline=None, width=1):
        box = [self.X(min(a0, a1)), self.Y(max(b0, b1)), self.X(max(a0, a1)), self.Y(min(b0, b1))]
        if r > 0:
            self.d.rounded_rectangle(box, radius=r / self.sw * self.W, fill=_c(col) if col else None,
                                     outline=_c(outline) if outline else None, width=width * S)
        else:
            self.d.rectangle(box, fill=_c(col) if col else None, outline=_c(outline) if outline else None, width=width * S)

    def line(self, pts, col, w_m):
        self.d.line([(self.X(a), self.Y(b)) for a, b in pts], fill=_c(col), width=max(1, int(w_m / self.sw * self.W)))

    def disc(self, a, b, r, col):
        self.d.ellipse([self.X(a - r), self.Y(b + r), self.X(a + r), self.Y(b - r)], fill=_c(col))

    def ring(self, a, b, r, col, w_m):
        self.d.ellipse([self.X(a - r), self.Y(b + r), self.X(a + r), self.Y(b - r)], outline=_c(col),
                       width=max(1, int(w_m / self.sw * self.W)))

    def array(self):
        return np.asarray(self.im.convert("RGB"), float) / 255


def _grime(arr, rng, bottom=0.25, streaks=0, top_light=0.06, mud=(0.33, 0.30, 0.25), amount=0.35):
    """Road dirt rising from the foot of a drawing, a little light from above, and optional dark run streaks."""
    h, w = arr.shape[:2]
    ys = np.linspace(1.0, 0.0, h)[:, None]                         # 1 at the top row, 0 at the foot
    from texgen import noise
    n = noise((h, w), (4.0, 2.0), rng, f_lo=1, f_hi=20, beta=1.8)
    band = np.clip(1 - (ys + 0.03 * n) / bottom, 0, 1) ** 1.3 * amount
    arr = arr * (1 - band[..., None]) + np.asarray(mud) * band[..., None]
    arr *= (1 - top_light + 2 * top_light * ys)[..., None] ** 0.5
    for _ in range(streaks):
        x0 = int(rng.uniform(0, w))
        y0 = int(rng.uniform(0.1, 0.6) * h)
        ln = int(rng.uniform(0.1, 0.35) * h)
        wd = max(1, int(rng.uniform(0.002, 0.006) * w))
        fall = np.linspace(0.35, 0.0, ln)[:, None]
        arr[y0:y0 + ln, x0:x0 + wd] *= (1 - fall[:arr[y0:y0 + ln, x0:x0 + wd].shape[0]])[..., None]
    return np.clip(arr, 0, 1)


def _down(arr, w, h):
    return np.asarray(Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), float) / 255


def draw_side(name, k, rng):
    """A camper's or motorhome's side, livery k: body, stripes, cab and habitation windows, door, lights, wheels."""
    _, _, w, h = CELLS[f"{name}_{k}"]
    L, _, H = VANS[name]
    span_h = L * h / w
    base, stripes = LIVERIES[k]
    pen = _Pen(w, h, L, span_h, bg=base)
    pts = profile(name)
    pen.poly(pts, base)
    # stripes: drawn into their own layer, then kept to the body (the profile as a mask)
    lay = Image.new("RGBA", pen.im.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    for col, z0, z1, wd in stripes:
        top = [(pen.X(a), pen.Y(z0 + (z1 - z0) * (a / L) ** 1.6 + wd / 2)) for a in np.linspace(0, L, 40)]
        bot = [(pen.X(a), pen.Y(z0 + (z1 - z0) * (a / L) ** 1.6 - wd / 2)) for a in np.linspace(L, 0, 40)]
        dl.polygon(top + bot, fill=_c(col))
    mask = Image.new("L", pen.im.size, 0)
    ImageDraw.Draw(mask).polygon([(pen.X(a), pen.Y(b)) for a, b in pts], fill=255)
    pen.im.paste(lay, (0, 0), Image.composite(lay, Image.new("RGBA", lay.size, (0, 0, 0, 0)), mask).split()[3])
    glass = (0.08, 0.10, 0.12)
    frame = (0.22, 0.22, 0.23)
    grey = (0.35, 0.36, 0.38)
    if name == "camper":
        pen.poly([(0.92, 1.22), (1.25, 1.84), (1.95, 1.88), (1.95, 1.22)], glass)                  # cab door window
        pen.line([(1.98, 0.45), (1.98, 1.92)], frame, 0.012)                                       # cab door shut line
        pen.line([(0.97, 0.45), (0.92, 1.2)], frame, 0.012)
        pen.rect(0.78, 1.38, 0.90, 1.58, (0.12, 0.12, 0.13))                                       # mirror
        pen.rect(2.15, 0.48, 3.25, 2.02, None, r=0.04, outline=frame, width=1)                     # sliding door
        pen.rect(2.35, 1.45, 3.05, 1.92, glass, r=0.08, outline=frame, width=2)                    # its window
        pen.rect(3.05, 1.12, 3.16, 1.16, frame)                                                    # handle
        pen.rect(3.55, 1.45, 4.85, 1.95, glass, r=0.09, outline=frame, width=2)                    # rear window
        pen.rect(4.0, 2.42, 5.0, 2.5, (0.70, 0.70, 0.70))                                          # awning rail
        pen.rect(3.7, 0.7, 4.1, 0.95, None, outline=grey, width=1)                                 # filler / hook-up flap
    else:
        pen.poly([(0.92, 1.24), (1.22, 1.88), (1.75, 1.88), (1.75, 1.24)], glass)                  # cab window
        pen.line([(1.78, 0.45), (1.78, 1.92)], frame, 0.012)
        pen.rect(0.76, 1.40, 0.88, 1.62, (0.12, 0.12, 0.13))
        pen.rect(0.55, 2.48, 1.05, 2.72, glass, r=0.06, outline=frame, width=2)                    # luton window
        pen.rect(2.3, 1.55, 3.4, 2.15, glass, r=0.1, outline=frame, width=2)
        pen.rect(3.7, 0.42, 4.3, 2.15, (0.90, 0.90, 0.89), r=0.05, outline=frame, width=1)         # habitation door
        pen.rect(3.82, 1.55, 4.18, 1.98, glass, r=0.06)
        pen.rect(4.18, 1.15, 4.25, 1.22, frame)
        pen.rect(4.7, 1.55, 6.2, 2.15, glass, r=0.1, outline=frame, width=2)
        pen.rect(2.6, 2.62, 6.55, 2.86, (0.86, 0.86, 0.85), outline=(0.55, 0.55, 0.56), width=1)  # awning cassette
        for a0 in (2.2, 5.3):                                                                      # locker hatches
            pen.rect(a0, 0.55, a0 + 0.7, 1.0, None, r=0.03, outline=grey, width=1)
    # black streaks below the window corners (the caravan look)
    for a0 in ((3.55, 4.85) if name == "camper" else (2.3, 3.4, 4.7, 6.2)):
        pen.line([(a0, 1.45 if name == "camper" else 1.55), (a0 + 0.02, 1.0)], (0.55, 0.55, 0.55), 0.01)
    # bumpers, arches, sills
    pen.rect(-0.05, 0.30, 0.55, 0.58, (0.14, 0.14, 0.15), r=0.05)
    pen.rect(L - 0.5, 0.30, L + 0.05, 0.56, (0.14, 0.14, 0.15), r=0.05)
    pen.rect(0.4, 0.30, L - 0.4, 0.42, (0.28, 0.28, 0.30))
    r = R_WHEEL[name]
    for wx in WHEELS[name]:
        pen.disc(wx, r, r + 0.07, (0.06, 0.06, 0.06))
        pen.disc(wx, r, r, (0.05, 0.05, 0.05))
        pen.disc(wx, r, r * 0.62, (0.62, 0.63, 0.65))
        pen.disc(wx, r, r * 0.22, (0.30, 0.30, 0.32))
        for j in range(5):
            t = 2 * math.pi * j / 5
            pen.disc(wx + math.cos(t) * r * 0.42, r + math.sin(t) * r * 0.42, r * 0.07, (0.36, 0.36, 0.38))
    pen.rect(0.03, 0.82, 0.12, 0.95, (0.90, 0.90, 0.82))                                           # headlamp edge
    pen.rect(L - 0.06, 0.70, L + 0.01, 1.30, (0.62, 0.08, 0.06))                                   # tail light
    pen.rect(1.9, 0.62, 1.98, 0.66, (0.95, 0.55, 0.05))                                            # side marker
    arr = pen.array()
    arr = _grime(arr, rng, bottom=0.22, streaks=6, amount=0.3)
    return _down(arr, w, h)


def draw_end(name, k, rng, back=True):
    """The back (or front) of a camper or motorhome, livery k, centred in a square cell `H` metres a side."""
    cell = f"{name}_{'back' if back else 'front'}_{k}"
    _, _, w, h = CELLS[cell]
    L, Wd, H = VANS[name]
    base, stripes = LIVERIES[k]
    pen = _Pen(w, h, H, H, bg=base)
    c = H / 2
    x0, x1 = c - Wd / 2, c + Wd / 2
    for col, z0, z1, wd in stripes:
        z = z1 if back else z0
        pen.rect(0, z - wd / 2, H, z + wd / 2, col)
    glass = (0.08, 0.10, 0.12)
    dark = (0.14, 0.14, 0.15)
    if back:
        if name == "camper":       # van rear doors: two windows, split line, handle
            pen.rect(x0 + 0.18, 1.45, c - 0.04, 2.0, glass, r=0.06)
            pen.rect(c + 0.04, 1.45, x1 - 0.18, 2.0, glass, r=0.06)
            pen.line([(c, 0.5), (c, 2.25)], (0.3, 0.3, 0.3), 0.012)
            pen.rect(c + 0.06, 1.15, c + 0.2, 1.2, dark)
        else:                      # coachbuilt rear wall: wide window, ladder, high brake light
            pen.rect(x0 + 0.35, 1.75, x1 - 0.35, 2.35, glass, r=0.1)
            pen.rect(c - 0.25, 2.78, c + 0.25, 2.84, (0.75, 0.08, 0.06))
            for xx in (x1 - 0.42, x1 - 0.12):
                pen.line([(xx, 1.0), (xx, 2.95)], (0.45, 0.46, 0.48), 0.025)
            for zz in np.arange(1.1, 2.95, 0.3):
                pen.line([(x1 - 0.42, zz), (x1 - 0.12, zz)], (0.45, 0.46, 0.48), 0.02)
        for s in (-1, 1):
            xx = c + s * (Wd / 2 - 0.1)
            pen.rect(xx - 0.07, 0.62, xx + 0.07, 1.35, (0.62, 0.08, 0.06), r=0.02)
            pen.rect(xx - 0.07, 0.95, xx + 0.07, 1.05, (0.95, 0.55, 0.05))
        pen.rect(x0 - 0.02, 0.30, x1 + 0.02, 0.58, dark, r=0.05)
        pen.rect(c - 0.26, 0.62, c + 0.26, 0.74, (0.95, 0.85, 0.20))                               # blank rear plate
    else:
        top = 1.92 if name == "camper" else 1.95
        low = 1.16 if name == "camper" else 1.18
        pen.poly([(x0 + 0.12, low), (x1 - 0.12, low), (x1 - 0.2, top), (x0 + 0.2, top)], glass)       # windscreen
        pen.line([(c - 0.55, low + 0.03), (c - 0.05, low + 0.12)], dark, 0.015)                     # wipers
        pen.line([(c + 0.05, low + 0.03), (c + 0.55, low + 0.12)], dark, 0.015)
        pen.rect(c - 0.55, 0.60, c + 0.55, 0.86, dark, r=0.04)                                      # grille
        for j in range(4):
            pen.line([(c - 0.5, 0.65 + j * 0.055), (c + 0.5, 0.65 + j * 0.055)], (0.25, 0.25, 0.27), 0.01)
        for s in (-1, 1):
            xx = c + s * (Wd / 2 - 0.22)
            pen.rect(xx - 0.18, 0.78, xx + 0.18, 0.95, (0.80, 0.82, 0.84), r=0.04)                  # headlamps
            pen.rect(xx - 0.12, 0.81, xx + 0.12, 0.92, (0.95, 0.95, 0.92), r=0.03)
        pen.rect(x0 - 0.02, 0.30, x1 + 0.02, 0.58, dark, r=0.05)
        pen.rect(c - 0.26, 0.40, c + 0.26, 0.52, (0.95, 0.95, 0.93))                                # blank front plate
        if name == "motorhome":
            pen.rect(c - 0.6, 2.45, c + 0.6, 2.72, glass, r=0.08)                                   # luton window
    arr = _grime(pen.array(), rng, bottom=0.18, streaks=2, amount=0.3)
    return _down(arr, w, h)


def draw_tent(kind, rng):
    """Tent fabric, light neutral (tinted per tent): u round (dome, bell) or along (tunnel), v ground to crown."""
    _, _, w, h = CELLS[kind]
    fabric = (0.92, 0.92, 0.91)
    dark = (0.45, 0.45, 0.46)
    if kind == "tunnel_end":
        pen = _Pen(w, h, 1.0, 1.0, bg=fabric)
        pen.rect(0, 0, 1, 0.07, (0.35, 0.35, 0.36))                                                 # hem
        pen.d.chord([pen.X(0.22), pen.Y(0.82), pen.X(0.78), pen.Y(-0.75)], 180, 360, outline=_c(dark), width=3 * S)
        pen.line([(0.5, 0.05), (0.5, 0.8)], dark, 0.008)                                            # door zip
        pen.rect(0.36, 0.55, 0.64, 0.72, (0.30, 0.31, 0.33), r=0.05)                                # vent
        arr = _grime(pen.array(), rng, bottom=0.12, amount=0.25)
        return _down(arr, w, h)
    pen = _Pen(w, h, 8.0, 1.0, bg=fabric)                                                           # 8 panels across u
    if kind == "bell":
        canvas = (0.93, 0.90, 0.82)
        pen = _Pen(w, h, 8.0, 1.0, bg=canvas)
        pen.rect(0, 0, 8, 0.03, (0.40, 0.36, 0.30))
        for j in range(8):
            pen.line([(j, 0.2), (j, 1.0)], (0.78, 0.75, 0.68), 0.02)                                # cone seams
            pen.disc(j + 0.5, 0.2, 0.02, (0.35, 0.33, 0.30))                                        # guy ring at the wall top
            pen.line([(j + 0.5, 0.2), (j + 0.85, 0.02)], (0.55, 0.52, 0.46), 0.006)                 # guy line, shadowed on the wall
        pen.rect(0.15, 0.0, 0.85, 0.55, (0.80, 0.77, 0.70))                                         # door flap
        pen.line([(0.5, 0.0), (0.5, 0.55)], (0.45, 0.42, 0.38), 0.012)
        pen.rect(0, 0.18, 8, 0.205, (0.80, 0.77, 0.70))                                             # wall-to-roof seam
        arr = _grime(pen.array(), rng, bottom=0.14, amount=0.35, top_light=0.03)
        from texgen import noise
        mild = np.clip(noise(arr.shape[:2], (8.0, 1.0), rng, f_lo=0.5, f_hi=3, beta=2) - 0.8, 0, 1) * 0.07
        arr *= (1 - mild)[..., None]
        return _down(arr, w, h)
    if kind == "dome":
        pen.rect(0, 0, 8, 0.07, (0.33, 0.33, 0.34))                                                 # contrasting hem
        for j in range(8):
            pen.line([(j, 0.0), (j, 1.0)], (0.82, 0.82, 0.81), 0.03)                                # panel seams
        for j in (1, 3, 5, 7):                                                                      # pole sleeves (two crossing poles)
            pen.line([(j, 0.0), (j, 1.0)], (0.70, 0.70, 0.70), 0.1)
            pen.rect(j - 0.06, 0.5, j + 0.06, 0.56, (0.30, 0.30, 0.31))                             # guy-out tab
            pen.line([(j, 0.53), (j + 0.45, 0.0)], (0.30, 0.30, 0.31), 0.012)                       # guy line, against the fly
            pen.line([(j, 0.53), (j - 0.45, 0.0)], (0.30, 0.30, 0.31), 0.012)
        pen.d.chord([pen.X(0.08), pen.Y(0.78), pen.X(0.92), pen.Y(-0.7)], 180, 360, fill=_c((0.80, 0.80, 0.80)),
                    outline=_c(dark), width=2 * S)                                                  # door
        pen.rect(0.3, 0.45, 0.7, 0.66, (0.25, 0.26, 0.28), r=0.05)                                  # mesh window
        pen.line([(4.5, 0.07), (4.5, 0.6)], dark, 0.01)                                             # rear vent zip
    else:                                                                                           # tunnel: u along, v round the arch
        pen.rect(0, 0, 8, 0.06, (0.33, 0.33, 0.34))
        pen.rect(0, 0.94, 8, 1.0, (0.33, 0.33, 0.34))
        for a in (1.6, 4.0, 6.4):                                                                   # hoop sleeves
            pen.line([(a, 0.0), (a, 1.0)], (0.68, 0.68, 0.68), 0.12)
            for b in (0.3, 0.7):
                pen.rect(a - 0.07, b - 0.03, a + 0.07, b + 0.03, (0.30, 0.30, 0.31))
                pen.line([(a, b), (a + 0.5, 0.0 if b < 0.5 else 1.0)], (0.30, 0.30, 0.31), 0.012)
        pen.rect(4.6, 0.2, 6.0, 0.34, (0.25, 0.26, 0.28), r=0.04)                                   # side window
        pen.rect(4.6, 0.66, 6.0, 0.80, (0.25, 0.26, 0.28), r=0.04)
    arr = pen.array()
    h_, w_ = arr.shape[:2]
    ys = np.linspace(1.0, 0.0, h_)[:, None]
    if kind == "tunnel":            # dirt at both hems (v = 0 and v = 1 both touch the ground)
        from texgen import noise
        n = noise((h_, w_), (8.0, 1.0), rng, f_lo=1, f_hi=30, beta=1.8)
        d = np.clip(1 - (np.minimum(ys, 1 - ys) + 0.02 * n) / 0.12, 0, 1) * 0.3
        arr = arr * (1 - d[..., None]) + np.array([0.33, 0.30, 0.25]) * d[..., None]
    else:
        arr = _grime(arr, rng, bottom=0.14, amount=0.3, top_light=0.04)
    return _down(arr, w, h)


def draw_loo(kind, rng):
    """Portable toilet panels, light neutral (tinted per cabin; the roof stays white): moulded ribs, vent, door."""
    _, _, w, h = CELLS[kind]
    lite = (0.90, 0.90, 0.90)
    if kind == "loo_roof":
        pen = _Pen(w, h, 1.0, 1.0, bg=(0.93, 0.93, 0.91))
        for r_ in (0.12, 0.25, 0.38):
            pen.ring(0.5, 0.5, r_, (0.80, 0.80, 0.78), 0.01)
        pen.rect(0.0, 0.0, 1.0, 1.0, None, outline=(0.70, 0.70, 0.68), width=3)
        arr = pen.array()
        from texgen import noise
        n = np.clip(noise(arr.shape[:2], (1.0, 1.0), rng, f_lo=2, f_hi=20, beta=2) - 0.6, 0, 2) * 0.1
        return _down(np.clip(arr * (1 - n[..., None]), 0, 1), w, h)
    pen = _Pen(w, h, 1.1, 2.1, bg=lite)
    edge = (0.70, 0.70, 0.70)
    if kind == "loo_side":
        for j in range(1, 7):                                                                       # moulded vertical ribs
            a = j * 1.1 / 7
            pen.rect(a - 0.025, 0.15, a + 0.025, 1.85, (0.80, 0.80, 0.80))
            pen.line([(a + 0.025, 0.15), (a + 0.025, 1.85)], (0.97, 0.97, 0.97), 0.006)
        pen.rect(0.15, 1.9, 0.95, 2.02, (0.25, 0.26, 0.27))                                         # louvred vent band
        for j in range(8):
            pen.line([(0.17, 1.915 + j * 0.013), (0.93, 1.915 + j * 0.013)], (0.55, 0.56, 0.57), 0.004)
        pen.rect(0.0, 1.86, 1.1, 1.88, edge)
    else:                                                                                           # the door
        pen.rect(0.07, 0.1, 1.03, 1.98, (0.86, 0.86, 0.86), r=0.04, outline=edge, width=2)
        pen.rect(0.2, 0.3, 0.9, 1.75, None, r=0.05, outline=(0.78, 0.78, 0.78), width=2)            # moulded panel
        pen.rect(0.0, 0.1, 0.07, 1.98, (0.62, 0.62, 0.64))                                          # hinge strip
        pen.rect(0.88, 0.98, 0.98, 1.12, (0.25, 0.25, 0.26), r=0.02)                                # handle
        pen.rect(0.89, 1.16, 0.97, 1.21, (0.25, 0.55, 0.25))                                        # vacant / engaged
        pen.rect(0.3, 1.82, 0.8, 1.94, (0.25, 0.26, 0.27))                                          # door vent
        for j in range(4):
            pen.line([(0.32, 1.84 + j * 0.025), (0.78, 1.84 + j * 0.025)], (0.55, 0.56, 0.57), 0.004)
    pen.rect(0.0, 0.0, 1.1, 0.1, (0.40, 0.40, 0.41))                                                # base moulding
    arr = _grime(pen.array(), rng, bottom=0.12, streaks=3, amount=0.35, top_light=0.04)
    return _down(arr, w, h)


def atlas(seed=11):
    """The whole camp_kit colour map, (AH, AW, 3) 0..1."""
    rng = np.random.default_rng(seed)
    out = np.full((AH, AW, 3), 0.5)

    def put(name, img):
        x, y, w, h = CELLS[name]
        out[y:y + h, x:x + w] = img

    for k in range(4):
        for nm in VANS:
            put(f"{nm}_{k}", draw_side(nm, k, rng))
            put(f"{nm}_back_{k}", draw_end(nm, k, rng, back=True))
            put(f"{nm}_front_{k}", draw_end(nm, k, rng, back=False))
    for nm in ("dome", "tunnel", "tunnel_end", "bell"):
        put(nm, draw_tent(nm, rng))
    for nm in ("loo_side", "loo_door", "loo_roof"):
        put(nm, draw_loo(nm, rng))
    for nm, col in (("body", (0.92, 0.92, 0.91)), ("glass", (0.08, 0.10, 0.12)), ("dark", (0.08, 0.08, 0.09)),
                    ("roof", (0.80, 0.80, 0.79)), ("grey", (0.45, 0.46, 0.48))):
        x, y, w, h = CELLS[nm]
        out[y:y + h, x:x + w] = col
    return out


# ----------------------------------------------------------------------------- geometry
def camper(mesh, P, x, y, z, fwd, name, livery, tint=None):
    """A parked camper or motorhome, closed: the outline extruded across the width, both sides showing the drawn side,
    the run round it textured by what it faces (the drawn front on the bonnet, grille and screen; roof; dark underside),
    the drawn back, and four 8-sided wheels. fwd: unit 2-vector, nose at -fwd (as crowds.vehicle). Returns triangles."""
    L, Wd, H = VANS[name]
    cell = f"{name}_{livery}"
    _, _, cw, ch = CELLS[cell]
    hc = L * ch / cw
    f = np.array([fwd[0], fwd[1], 0.0])
    s = np.array([-fwd[1], fwd[0], 0.0])
    up = np.array([0.0, 0.0, 1.0])
    c = np.array([x, y, z])
    pts = profile(name)
    from crowds import _triangulate
    W = lambda a, h, k, inset=0.0: c + f * (a - L / 2) + s * k * (Wd / 2 - inset) + up * h      # noqa: E731
    side_uv = lambda a, h: uv(cell, a / L, h / hc, pad=0.5)                                       # noqa: E731
    front = f"{name}_front_{livery}"
    front_uv = lambda k, h: uv(front, 0.5 + k * Wd / (2 * H), h / H, pad=0.5)                      # noqa: E731
    n = 0
    for k in (-1, 1):
        for t in _triangulate(pts):
            mesh.face([P(*W(*pts[i], k)) for i in t], s * k, [side_uv(*pts[i]) for i in t], tint)
            n += 1
    m = len(pts)
    for i in range(m):
        (a0, h0), (a1, h1) = pts[i], pts[(i + 1) % m]
        d = np.array([a1 - a0, h1 - h0])
        ln = float(np.hypot(*d)) or 1.0
        nz, nf = d[0] / ln, -d[1] / ln                # outward normal: nz up, nf along +f (towards the tail)
        quad = [W(a0, h0, -1), W(a1, h1, -1), W(a1, h1, 1), W(a0, h0, 1)]
        if nf < -0.45 and max(h0, h1) <= 2.0 + (0.0 if name == "camper" else 1.2):   # faces the front: the drawn front
            uvq = [front_uv(-1, h0), front_uv(-1, h1), front_uv(1, h1), front_uv(1, h0)]
        elif nz > 0.6:
            uvq = uv_solid("roof" if min(h0, h1) > 2.0 else "body")
        elif nz < -0.6 and max(h0, h1) < 1.0:
            uvq = uv_solid("dark")
        else:
            uvq = uv_solid("body")
        mesh.face([P(*q) for q in quad], up * nz + f * nf, uvq, tint)
        n += 2
    # the drawn back, 1.5 cm proud of the tail, to the body's height there
    back = f"{name}_back_{livery}"
    h_tail = max(hh for a, hh in pts if a >= L - 0.1)
    bc = c + f * (L / 2 + 0.015)
    q = [bc - s * Wd / 2 + up * 0.3, bc + s * Wd / 2 + up * 0.3, bc + s * Wd / 2 + up * h_tail, bc - s * Wd / 2 + up * h_tail]
    uvb = [uv(back, 0.5 - Wd / (2 * H), 0.3 / H), uv(back, 0.5 + Wd / (2 * H), 0.3 / H),
           uv(back, 0.5 + Wd / (2 * H), h_tail / H), uv(back, 0.5 - Wd / (2 * H), h_tail / H)]
    # the back is seen from behind: +s on the viewer's left, so mirror u
    uvb = [uvb[1], uvb[0], uvb[3], uvb[2]]
    mesh.face([P(*p_) for p_ in q], f, uvb, tint)
    n += 2
    r_w = R_WHEEL[name]
    low = min(hh for _, hh in pts)
    for wa in WHEELS[name]:
        for k in (-1, 1):
            ring_o, ring_i = [], []
            for j in range(8):
                t_ = 2 * np.pi * j / 8 + np.pi / 8
                da, dh = r_w * np.cos(t_), r_w + r_w * np.sin(t_)
                ring_o.append((wa + da, dh))
                ring_i.append(W(wa + da, dh, k, 0.26))
            cap = [W(a_, h_, k, 0.0) - s * k * 0.01 for a_, h_ in ring_o]
            cap = [cc + s * k * 0.02 for cc in cap]   # the tyre's sidewall a touch proud of the body
            for j in range(1, 7):
                ids = (0, j, j + 1)
                mesh.face([P(*cap[i]) for i in ids], s * k, [side_uv(*ring_o[i]) for i in ids], None)
            n += 6
            for j in range(8):
                j2 = (j + 1) % 8
                if min(ring_o[j][1], ring_o[j2][1]) > low + 0.05:
                    continue
                mid = (np.array(ring_o[j]) + np.array(ring_o[j2])) / 2 - (wa, r_w)
                mesh.face([P(*cap[j]), P(*cap[j2]), P(*ring_i[j2]), P(*ring_i[j])], f * mid[0] + up * mid[1],
                          uv_solid("dark"), None)
                n += 2
    return n


def _uvq(cell, a0, a1, b0, b1):
    return [uv(cell, a0, b0), uv(cell, a1, b0), uv(cell, a1, b1), uv(cell, a0, b1)]


def tent(mesh, P, x, y, z, rr, tints):
    """A dome (half), tunnel (three in ten) or bell tent (two in ten) at (x, y, z), turned at random. Returns triangles."""
    a0 = rr.uniform(0, 2 * math.pi)
    e1, e2 = np.array([math.cos(a0), math.sin(a0), 0.0]), np.array([-math.sin(a0), math.cos(a0), 0.0])
    up = np.array([0.0, 0.0, 1.0])
    c = np.array([x, y, z - 0.05])
    u_ = rr.random()
    n = 0
    if u_ < 0.2:                                          # bell tent: cotton canvas, natural colour
        R, wall, apex, N = rr.uniform(1.8, 2.5), 0.6, 3.0, 8
        ring = [c + R * (math.cos(2 * math.pi * j / N) * e1 + math.sin(2 * math.pi * j / N) * e2) for j in range(N + 1)]
        top = c + up * apex
        for j in range(N):
            q0, q1 = ring[j], ring[j + 1]
            out = (q0 + q1) / 2 - c
            mesh.face([P(*q0), P(*q1), P(*(q1 + up * wall)), P(*(q0 + up * wall))], out,
                      _uvq("bell", j / N, (j + 1) / N, 0.0, 0.2), None)
            mesh.face([P(*(q0 + up * wall)), P(*(q1 + up * wall)), P(*top)], out + up * 1.2,
                      [uv("bell", j / N, 0.2), uv("bell", (j + 1) / N, 0.2), uv("bell", (j + 0.5) / N, 1.0)], None)
            n += 3
        return n
    tint = tints[int(rr.integers(len(tints)))]
    if u_ < 0.5:                                          # tunnel tent: three hoops, sloped ends
        Lt = rr.uniform(3.6, 5.0)
        Wt, Ht = rr.uniform(2.2, 2.6), rr.uniform(1.35, 1.7)
        st = [0.0, 0.2, 0.35, 0.5, 0.65, 0.8, 1.0]
        sc = [(0.88, 0.55), (1.0, 1.0), (0.97, 0.93), (1.0, 1.0), (0.97, 0.93), (1.0, 1.0), (0.88, 0.55)]
        M = 6
        th = [math.pi * (1 - i / M) for i in range(M + 1)]

        def pt(k, i):
            return c + e1 * (st[k] - 0.5) * Lt + e2 * math.cos(th[i]) * Wt / 2 * sc[k][0] + up * math.sin(th[i]) * Ht * sc[k][1]
        for k in range(len(st) - 1):
            for i in range(M):
                q = [pt(k, i), pt(k + 1, i), pt(k + 1, i + 1), pt(k, i + 1)]
                out = np.mean(q, axis=0) - (c + e1 * (np.mean(st[k:k + 2]) - 0.5) * Lt)
                mesh.face([P(*v) for v in q], out, _uvq("tunnel", st[k], st[k + 1], i / M, (i + 1) / M), tint)
                n += 2
        for k, sg in ((0, -1.0), (len(st) - 1, 1.0)):
            cen = c + e1 * (st[k] - 0.5) * Lt
            for i in range(M):
                a_, b_ = pt(k, i), pt(k, i + 1)
                ua = lambda p_: uv("tunnel_end", 0.5 + float(np.dot(p_ - cen, e2)) / Wt, float(np.dot(p_ - cen, up)) / Ht)   # noqa: E731
                mesh.face([P(*a_), P(*b_), P(*cen)], e1 * sg, [ua(a_), ua(b_), ua(cen)], tint)
                n += 1
        return n
    Lt = rr.uniform(2.2, 3.4)                             # dome tent: two crossing poles
    Wt, Ht = Lt * rr.uniform(0.75, 0.9), min(1.45, Lt * 0.48)
    N, rings = 8, (0.0, 0.3, 0.6, 0.85, 1.0)

    def pt(j, t_):
        sag = 0.96 if j % 2 == 0 else 1.0                 # the fly sags a little between the poles
        r_ = math.cos(t_ * math.pi / 2) * (sag if 0 < t_ < 1 else 1.0)
        return c + up * Ht * math.sin(t_ * math.pi / 2) + r_ * (
            Lt / 2 * math.cos(2 * math.pi * j / N) * e1 + Wt / 2 * math.sin(2 * math.pi * j / N) * e2)
    for i in range(len(rings) - 1):
        for j in range(N):
            q = [pt(j, rings[i]), pt(j + 1, rings[i]), pt(j + 1, rings[i + 1]), pt(j, rings[i + 1])]
            out = np.mean(q, axis=0) - c
            uvs = _uvq("dome", j / N, (j + 1) / N, rings[i], rings[i + 1])
            if rings[i + 1] >= 1.0:
                mesh.face([P(*q[0]), P(*q[1]), P(*q[2])], out, [uvs[0], uvs[1], uv("dome", (j + 0.5) / N, 1.0)], tint)
                n += 1
            else:
                mesh.face([P(*v) for v in q], out, uvs, tint)
                n += 2
    return n


def portaloo(lay, x, y, z, t, f, P, colour=(0.20, 0.36, 0.72), kind="Spectators"):
    """A portable toilet cabin, door to the road: skid base, moulded cabin 1.1 m square, roof cap with a lip, vent pipe at
    the back. About 60 triangles."""
    mesh = lay.mesh(kind, MAT, x, y)
    f = np.array([f[0], f[1]], float) if f is not None else np.array([1.0, 0.0])
    f /= np.linalg.norm(f) or 1.0
    r = np.array([-f[1], f[0]])
    c = np.array([x, y])
    up = np.array([0.0, 0.0, 1.0])
    n = 0

    def box_ring(hw):
        return [c + (f * a + r * b) * hw for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))]

    def side(a, b, z0, z1, cell, tint, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
        out = (a + b) / 2 - c
        mesh.face([P(*a, z0), P(*b, z0), P(*b, z1), P(*a, z1)], np.array([*out, 0.0]), _uvq(cell, u0, u1, v0, v1), tint)
    base = box_ring(0.59)
    for k in range(4):
        side(base[k], base[(k + 1) % 4], z - 0.1, z + 0.1, "dark", None)
    mesh.face([P(*p_, z + 0.1) for p_ in base], up, uv_solid("dark"))
    n += 10
    cab = box_ring(0.55)
    for k in range(4):           # k = 0: the face towards the road (+f), the door
        side(cab[k], cab[(k + 1) % 4], z + 0.1, z + 2.17, "loo_door" if k == 0 else "loo_side", colour)
        n += 2
    lip = box_ring(0.61)
    for k in range(4):
        a, b = lip[k], lip[(k + 1) % 4]
        side(a, b, z + 2.15, z + 2.27, "loo_roof", None, 0.0, 1.0, 0.0, 0.08)
        out = np.array([*((a + b) / 2 - c), 0.0])
        mesh.face([P(*cab[k], z + 2.15), P(*cab[(k + 1) % 4], z + 2.15), P(*b, z + 2.15), P(*a, z + 2.15)], -up + out * 0.1,
                  uv_solid("roof"))
        n += 4
    capt = box_ring(0.36)
    ru = lambda p_: uv("loo_roof", 0.5 + float(np.dot(p_ - c, r)) / 1.22, 0.5 + float(np.dot(p_ - c, f)) / 1.22)   # noqa: E731
    for k in range(4):
        a, b, a2, b2 = lip[k], lip[(k + 1) % 4], capt[k], capt[(k + 1) % 4]
        out = np.array([*((a + b) / 2 - c), 0.0])
        mesh.face([P(*a, z + 2.27), P(*b, z + 2.27), P(*b2, z + 2.43), P(*a2, z + 2.43)], out + up * 1.5,
                  [ru(a), ru(b), ru(b2), ru(a2)])
        n += 2
    mesh.face([P(*p_, z + 2.43) for p_ in capt], up, [ru(p_) for p_ in capt])
    n += 2
    v = c - f * 0.40 + r * 0.32                              # vent pipe at the back corner
    ang = np.linspace(0, 2 * np.pi, 7)[:-1]
    ring = [v + 0.045 * (math.cos(a) * f + math.sin(a) * r) for a in ang]
    for k in range(6):
        a, b = ring[k], ring[(k + 1) % 6]
        mesh.face([P(*a, z + 2.3), P(*b, z + 2.3), P(*b, z + 2.72), P(*a, z + 2.72)], np.array([*((a + b) / 2 - v), 0.0]),
                  uv_solid("dark"))
        n += 2
    mesh.face([P(*p_, z + 2.72) for p_ in ring], up, [uv("dark", 0.5, 0.5)] * 6)
    return n + 4


# ----------------------------------------------------------------------------- motorbikes (crowd atlas, cut-out)
# per kind: wheel radius, seat height, tank (along from, to; top), tail (along, height), bars (along, height),
# fairing / screen top, panniers. Front at along = L (the drawing's right). ESTIMATED from common machines (a 1000 cc
# sports bike, a naked roadster, a 1250 adventure bike, a 1600 tourer).
BIKE_SPEC = {
    "bike_sport": dict(r=0.30, seat=0.84, tank=(0.95, 1.42, 0.98), tail=(0.18, 0.98), bars=(1.45, 0.92), screen=1.12,
                       fairing=True, panniers=False, spokes=False),
    "bike_naked": dict(r=0.30, seat=0.82, tank=(0.95, 1.48, 1.0), tail=(0.25, 0.90), bars=(1.55, 1.08), screen=None,
                       fairing=False, panniers=False, spokes=False),
    "bike_adv": dict(r=0.34, seat=0.88, tank=(1.0, 1.55, 1.08), tail=(0.25, 1.0), bars=(1.62, 1.22), screen=1.45,
                     fairing=True, panniers=True, spokes=True),
    "bike_tourer": dict(r=0.32, seat=0.78, tank=(1.0, 1.58, 1.02), tail=(0.2, 0.95), bars=(1.65, 1.12), screen=1.40,
                        fairing=True, panniers=True, spokes=False),
}


def draw_bike(name, w, h, L):
    """A parked motorbike's side, RGBA 0..1 (w x h px covering L x L h/w m): tyres, rims and disc, fork, swingarm,
    engine and cases, exhaust, chain, tank and seat, tail, bars and mirror, fairing and screen, side stand. Body panels
    near white (tinted per bike); rubber, engine and seat dark."""
    sp = BIKE_SPEC[name]
    S4 = 4
    im = Image.new("RGBA", (w * S4, h * S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ppm = w * S4 / L
    X = lambda a: a * ppm                                                    # noqa: E731
    Y = lambda b: h * S4 - 1 - b * ppm                                       # noqa: E731
    P_ = lambda pts: [(X(a), Y(b)) for a, b in pts]                          # noqa: E731
    lw = lambda m: max(1, int(m * ppm))                                      # noqa: E731
    body, dark, metal, black = (0.88, 0.88, 0.88), (0.16, 0.16, 0.17), (0.55, 0.56, 0.58), (0.05, 0.05, 0.05)
    r = sp["r"]
    xr, xf = r + 0.03, L - r - 0.03
    pivot = (xr + 0.58, r + 0.12)
    head = (sp["bars"][0] - 0.06, sp["bars"][1] - 0.12)
    # wheels: tyre, rim, (front) disc, spokes or cast spokes
    for wx, front in ((xr, False), (xf, True)):
        d.ellipse([X(wx - r), Y(2 * r), X(wx + r), Y(0)], fill=_c(black))
        d.ellipse([X(wx - r * 0.74), Y(r * 1.74), X(wx + r * 0.74), Y(r * 0.26)], fill=_c((0.20, 0.20, 0.21)))
        d.ellipse([X(wx - r * 0.74), Y(r * 1.74), X(wx + r * 0.74), Y(r * 0.26)], outline=_c(metal), width=lw(0.02))
        if front:
            d.ellipse([X(wx - r * 0.55), Y(r * 1.55), X(wx + r * 0.55), Y(r * 0.45)], outline=_c((0.70, 0.70, 0.72)), width=lw(0.03))
        for j in range(12 if sp["spokes"] else 5):
            t = 2 * math.pi * j / (12 if sp["spokes"] else 5)
            d.line([(X(wx), Y(r)), (X(wx + math.cos(t) * r * 0.72), Y(r + math.sin(t) * r * 0.72))], fill=_c(metal),
                   width=lw(0.006 if sp["spokes"] else 0.025))
        d.ellipse([X(wx - 0.04), Y(r + 0.04), X(wx + 0.04), Y(r - 0.04)], fill=_c(metal))
    d.line([(X(xr), Y(r)), (X(pivot[0]), Y(pivot[1]))], fill=_c(dark if name != "bike_sport" else metal), width=lw(0.06))   # swingarm
    d.line([(X(xr), Y(r + 0.03)), (X(pivot[0] + 0.05), Y(pivot[1] + 0.02))], fill=_c(black), width=lw(0.015))            # chain
    d.line([(X(pivot[0] - 0.1), Y(pivot[1] + 0.05)), (X(pivot[0] - 0.2), Y(sp["seat"] - 0.05))], fill=_c((0.75, 0.55, 0.1)), width=lw(0.035))   # shock
    d.line([(X(xf), Y(r)), (X(head[0]), Y(head[1]))], fill=_c((0.62, 0.55, 0.25) if name == "bike_sport" else metal), width=lw(0.055))  # fork
    # engine and cases
    eng = [(pivot[0] - 0.05, r - 0.02), (pivot[0] + 0.55, r - 0.05), (pivot[0] + 0.68, r + 0.25), (pivot[0] + 0.45, sp["seat"] - 0.12),
           (pivot[0] + 0.05, sp["seat"] - 0.15)]
    d.polygon(P_(eng), fill=_c(dark))
    for k in range(4):
        y_ = r + 0.08 + k * 0.07
        d.line([(X(pivot[0] + 0.22), Y(y_)), (X(pivot[0] + 0.58), Y(y_ + 0.04))], fill=_c((0.30, 0.30, 0.32)), width=lw(0.012))
    d.ellipse([X(pivot[0] + 0.05), Y(r + 0.16), X(pivot[0] + 0.30), Y(r - 0.04)], fill=_c((0.42, 0.42, 0.44)))   # clutch case
    # exhaust: header under the engine, can at the back
    d.line([(X(pivot[0] + 0.62), Y(r + 0.1)), (X(pivot[0] + 0.2), Y(0.18)), (X(xr + 0.25), Y(0.30))], fill=_c(metal), width=lw(0.04))
    can = [(xr + 0.45, 0.30), (xr + 0.02, 0.48), (xr - 0.04, 0.58), (xr + 0.05, 0.62), (xr + 0.5, 0.40)] if name != "bike_sport" else \
        [(xr + 0.55, 0.36), (xr + 0.10, 0.52), (xr + 0.08, 0.62), (xr + 0.6, 0.48)]
    d.polygon(P_(can), fill=_c((0.62, 0.63, 0.65)))
    # rear subframe, tail, seat, tank
    tl = sp["tail"]
    d.polygon(P_([(tl[0], tl[1]), (tl[0] + 0.1, tl[1] - 0.1), (pivot[0] + 0.05, sp["seat"] - 0.18), (sp["tank"][0], sp["seat"] - 0.1),
                  (sp["tank"][0], sp["seat"])]), fill=_c(body))
    d.polygon(P_([(tl[0] + 0.05, tl[1] - 0.01), (sp["tank"][0] + 0.05, sp["seat"] + 0.02), (sp["tank"][0] + 0.1, sp["seat"] + 0.06),
                  (sp["tank"][0] - 0.2, sp["seat"] + 0.07), (tl[0] + 0.15, tl[1] + 0.02)]), fill=_c((0.07, 0.07, 0.08)))   # seat
    t0, t1, tt = sp["tank"]
    d.polygon(P_([(t0, sp["seat"] + 0.02), (t0 + 0.08, tt), (t1 - 0.12, tt + 0.02), (t1, tt - 0.08), (t1 - 0.05, sp["seat"] - 0.18),
                  (t0 + 0.05, sp["seat"] - 0.16)]), fill=_c(body))
    d.line([(X(t0 + 0.1), Y(tt - 0.02)), (X(t1 - 0.14), Y(tt))], fill=_c((0.97, 0.97, 0.97)), width=lw(0.02))   # highlight
    d.rectangle([X(tl[0] - 0.02), Y(tl[1] - 0.02), X(tl[0] + 0.06), Y(tl[1] - 0.08)], fill=_c((0.7, 0.06, 0.05)))   # tail light
    if sp["panniers"]:
        d.rounded_rectangle([X(tl[0] - 0.05), Y(tl[1] - 0.12), X(tl[0] + 0.5), Y(0.42)], radius=lw(0.04),
                            fill=_c(metal if name == "bike_adv" else body), outline=_c(dark), width=lw(0.012))
    # front: fairing and screen, or a round lamp; bars, mirror
    bx, by = sp["bars"]
    if sp["fairing"]:
        fr = [(t1 - 0.05, sp["seat"] - 0.25), (t1 - 0.02, tt - 0.04), (bx + 0.05, by - 0.02), (L - 0.02, by - 0.18),
              (L + 0.02, by - 0.38), (L - 0.12, sp["seat"] - 0.32), (t1 + 0.1, r + 0.18)]
        if name == "bike_adv":
            fr = [(t1 - 0.05, sp["seat"] - 0.2), (t1, tt - 0.04), (bx + 0.08, by - 0.08), (L - 0.05, by - 0.3),
                  (L - 0.08, sp["seat"] - 0.25), (t1 + 0.15, sp["seat"] - 0.3)]
            d.polygon(P_([(L - 0.04, by - 0.28), (L + 0.08, by - 0.42), (L - 0.15, by - 0.4)]), fill=_c(body))   # beak
        d.polygon(P_(fr), fill=_c(body))
        d.polygon(P_([(bx + 0.02, by - 0.02), (bx + 0.12, sp["screen"]), (bx + 0.22, sp["screen"] - 0.04), (L - 0.04, by - 0.16)]),
                  fill=_c((0.25, 0.30, 0.36)))                                                            # screen
        d.ellipse([X(L - 0.16), Y(by - 0.2), X(L - 0.02), Y(by - 0.3)], fill=_c((0.85, 0.86, 0.88)))      # headlamp
    else:
        d.ellipse([X(bx + 0.02), Y(by - 0.10), X(bx + 0.20), Y(by - 0.28)], fill=_c((0.85, 0.86, 0.88)))
        d.ellipse([X(bx + 0.02), Y(by - 0.10), X(bx + 0.20), Y(by - 0.28)], outline=_c(dark), width=lw(0.02))
    d.line([(X(bx - 0.08), Y(by)), (X(bx + 0.05), Y(by + 0.05))], fill=_c(dark), width=lw(0.03))           # bar end and grip
    d.line([(X(bx), Y(by + 0.03)), (X(bx - 0.02), Y(by + 0.2))], fill=_c(dark), width=lw(0.01))            # mirror stalk
    d.ellipse([X(bx - 0.08), Y(by + 0.26), X(bx + 0.04), Y(by + 0.18)], fill=_c(dark))
    d.line([(X(pivot[0] + 0.15), Y(0.32)), (X(pivot[0] - 0.05), Y(0.0))], fill=_c(dark), width=lw(0.02))   # side stand
    d.line([(X(pivot[0] + 0.1), Y(r + 0.05)), (X(pivot[0] + 0.0), Y(r + 0.05))], fill=_c(metal), width=lw(0.02))   # footpeg
    from crowds import _finish
    arr = np.asarray(im, float) / 255
    ys = np.linspace(1.06, 0.82, arr.shape[0])[:, None]
    arr[..., :3] *= ys[..., None]
    return _finish(arr, w, h)


def bike_body(mesh, P, base, f3, lean, s3, name, L, cell_uv, hc, tint, white_uv):
    """The solid middle of a parked bike (tank, seat and tail as a 0.3 m wide box whose sides show the drawing) and its
    handlebar, so it has width from the front and back. About 22 triangles."""
    sp = BIKE_SPEC[name]
    t0, t1, tt = sp["tank"]
    a0, a1 = sp["tail"][0] + 0.1, t1 - 0.02
    z0, z1 = sp["seat"] - 0.16, tt - 0.03
    hw = 0.14
    W = lambda a, z, k: base + f3 * (a - L / 2) + lean * z + s3 * k * hw          # noqa: E731
    n = 0
    for k in (-1, 1):
        q = [W(a0, z0, k), W(a1, z0, k), W(a1, z1, k), W(a0, z1, k)]
        mesh.face([P(*v) for v in q], s3 * k, [cell_uv(a0, z0), cell_uv(a1, z0), cell_uv(a1, z1), cell_uv(a0, z1)], tint)
        n += 2
    for (pa, pb), nrm in (((W(a0, z1, -1), W(a1, z1, -1)), lean), ((W(a0, z0, -1), W(a1, z0, -1)), -lean)):
        q = [pa, pb, pb + s3 * 2 * hw, pa + s3 * 2 * hw]
        mesh.face([P(*v) for v in q], nrm, white_uv, tint if nrm is lean else (0.1, 0.1, 0.1))
        n += 2
    for a_, sg in ((a0, -1.0), (a1, 1.0)):
        q = [W(a_, z0, -1), W(a_, z0, 1), W(a_, z1, 1), W(a_, z1, -1)]
        mesh.face([P(*v) for v in q], f3 * sg, white_uv, tint)
        n += 2
    bx, by = sp["bars"]                                                           # handlebar: a 4-sided bar 0.72 m across
    c = base + f3 * (bx - L / 2) + lean * by
    for j in range(4):
        o0 = (f3 * math.cos(j * math.pi / 2) + lean * math.sin(j * math.pi / 2)) * 0.016
        o1 = (f3 * math.cos((j + 1) * math.pi / 2) + lean * math.sin((j + 1) * math.pi / 2)) * 0.016
        q = [c - s3 * 0.36 + o0, c + s3 * 0.36 + o0, c + s3 * 0.36 + o1, c - s3 * 0.36 + o1]
        mesh.face([P(*v) for v in q], o0 + o1, white_uv, (0.08, 0.08, 0.08))
        n += 2
    return n
