"""Detail tiles for the 3D people (config/crowds.yaml `life3d.detail.texture`; docs/crowds.md "3D people: detail").

Twenty 64 x 64 px tiles (x the crowd atlas scale) drawn here from numbers, our own art: faces (plain, female, sunglasses,
beard, older), torsos (T-shirt, printed T-shirt, zipped jacket, hoodie, check shirt, bike leathers, fleece), legs
(jeans, plain trousers, leathers), a sleeve, skin, shoe, hair and a cap. They are near white and grey (the `white`
cell's 0.88 as the mid tone) and are multiplied by the person's vertex colours, so one tile serves every colour of
shirt or skin; the colours stay those read from the person's rendered card (pipeline/life3d.py clothes()).

UV layout of every wrapped tile (pipeline/life3d.py stack(), sphere()): u runs once round the body part from the back
seam (u 0 and 1) through the person's right side (0.25) to the front centre (0.5) and the left side (0.75); v runs
along the part, 0 at its lower end (crotch, ankle, wrist; the chin for the head) and 1 at its upper end. Faces: the
head's polar angle from the crown maps to 1 - v, so the eyes sit at v 0.52 (the head ellipsoid's equator).

The tiles sit in the free corners of the crowd atlas (pipeline/crowds.py BODY_TILES), so the atlas keeps its size and
the texture budget is unchanged. ESTIMATED: every pattern, by eye against the 2023 onboard film (Bray Hill 27.5 s:
caps, sunglasses, T-shirts, knee-length shorts; Braddan 81-83 s: seated rows in light tops, sunglasses).
"""
from __future__ import annotations

import numpy as np

TILES = ("hd_m", "hd_f", "hd_sun", "hd_beard", "hd_old",
         "tr_tee", "tr_print", "tr_jacket", "tr_hoodie", "tr_shirt", "tr_leather", "tr_fleece",
         "lg_jeans", "lg_plain", "lg_leather", "ar_sleeve", "sk_skin", "sh_shoe", "hair", "cap")
BASE = 0.88                 # the white cell's value: a tile's mid tone, so colours read as before on average


class Canvas:
    """A tile drawn at 2x and box-filtered down; u to the right (0..1), v up (0..1)."""

    def __init__(self, n, seed):
        self.n = int(n)
        self.S = 2 * self.n
        self.rng = np.random.default_rng(seed)
        s = (np.arange(self.S) + 0.5) / self.S
        self.u, self.v = np.meshgrid(s, 1.0 - s)            # image row 0 = v 1
        self.img = np.full((self.S, self.S, 3), BASE)

    def noise(self, cells, amp, aniso=(1, 1)):
        """Smooth value noise, `cells` across the tile (wraps in u), +-amp."""
        cu, cv = max(1, int(cells * aniso[0])), max(1, int(cells * aniso[1]))
        g = self.rng.uniform(-1, 1, (cv + 1, cu + 1))
        g[:, -1] = g[:, 0]
        x = self.u * cu
        y = (1 - self.v) * cv
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - x0, y - y0
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        x0, y0 = np.clip(x0, 0, cu - 1), np.clip(y0, 0, cv - 1)
        a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
        b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
        return (a * (1 - fy) + b * fy) * amp

    def mul(self, f):
        self.img *= np.asarray(f, float)[..., None] if np.ndim(f) == 2 else np.asarray(f, float)

    def paint(self, mask, val):
        m = np.clip(mask, 0, 1)[..., None]
        self.img = self.img * (1 - m) + np.asarray(val, float) * m

    # masks ------------------------------------------------------------------
    def seg(self, u0, v0, u1, v1, w, soft=0.6):
        """Distance mask of a segment, width w (tile units), with a soft edge `soft` x w."""
        p = np.stack([self.u, self.v], -1)
        a, b = np.array([u0, v0]), np.array([u1, v1])
        d = b - a
        t = np.clip(((p - a) @ d) / max(d @ d, 1e-12), 0, 1)
        dist = np.linalg.norm(p - (a + t[..., None] * d), axis=-1)
        return np.clip((w / 2 + w * soft / 2 - dist) / max(w * soft, 1e-6), 0, 1)

    def ell(self, uc, vc, ru, rv, soft=0.3):
        r = np.sqrt(((self.u - uc) / ru) ** 2 + ((self.v - vc) / rv) ** 2)
        return np.clip((1 - r) / soft, 0, 1)

    def band_v(self, v0, v1, soft=0.01):
        return np.clip((self.v - v0) / soft, 0, 1) * np.clip((v1 - self.v) / soft, 0, 1)

    def band_u(self, u0, u1, soft=0.01):
        return np.clip((self.u - u0) / soft, 0, 1) * np.clip((u1 - self.u) / soft, 0, 1)

    def du(self, uc):
        """Distance in u to uc, across the seam."""
        d = np.abs(self.u - uc)
        return np.minimum(d, 1 - d)

    def done(self):
        im = np.clip(self.img, 0, 1)
        n = self.n
        im = im.reshape(n, 2, n, 2, 3).mean((1, 3))
        return np.dstack([im, np.ones((n, n))])


# ----------------------------------------------------------------------------- faces
def _face(c, kind):
    """A face round the front of the head tile (u 0.5); hair texture over the crown and back."""
    female = kind == "hd_f"
    v_up = c.v
    c.v = 1.0 - v_up                    # drawn in t, the polar share from the crown (eyes 0.48, mouth 0.71)
    # hair strands over the crown and the back (only the faces coloured as hair show them as hair)
    strands = c.noise(28, 0.10, aniso=(1.0, 0.25)) + c.noise(9, 0.05)
    hairzone = np.clip((0.36 - c.v) * 12, 0, 1) + np.clip((c.du(0.5) - 0.20) * 12, 0, 1) * np.clip((0.66 - c.v) * 12, 0, 1)
    c.mul(1 + strands * np.clip(hairzone, 0, 1))
    c.mul(1 + c.noise(14, 0.025))                                        # skin tone variation
    fu = lambda x: 0.5 + x                                               # noqa: E731  face u from centre
    E, ET = 0.058, 0.48                                                  # eye centres (u from the centre) and t
    # cheeks a touch warm (sunburn in June)
    for sd in (-1, 1):
        c.paint(c.ell(fu(0.085 * sd), 0.585, 0.045, 0.06, 1.0) * 0.35, (BASE * 1.0, BASE * 0.80, BASE * 0.76))
    # eye sockets: soft shade
    for sd in (-1, 1):
        c.paint(c.ell(fu(E * sd), ET, 0.046, 0.038, 1.0) * 0.45, BASE * 0.62)
    if kind == "hd_sun":
        lens = np.maximum(c.ell(fu(E), ET + 0.005, 0.044, 0.032, 0.25), c.ell(fu(-E), ET + 0.005, 0.044, 0.032, 0.25))
        lens = np.maximum(lens, c.seg(fu(-0.03), ET - 0.012, fu(0.03), ET - 0.012, 0.010))
        c.paint(lens, 0.07)
        c.paint(c.ell(fu(E - 0.018), ET - 0.01, 0.012, 0.007, 0.8) * 0.5, 0.5)        # a glint
        for sd in (-1, 1):
            c.paint(c.seg(fu((E + 0.04) * sd), ET - 0.01, fu(0.24 * sd), ET + 0.0, 0.008), 0.10)   # arms to the ears
    else:
        for sd in (-1, 1):
            c.paint(c.ell(fu(E * sd), ET, 0.022, 0.012, 0.5), 0.80 if not female else 0.85)       # eye white
            c.paint(c.ell(fu(E * sd - 0.002 * sd), ET, 0.010, 0.011, 0.5), 0.12)                 # iris
            if female:
                c.paint(c.seg(fu((E - 0.024) * sd), ET - 0.012, fu((E + 0.025) * sd), ET - 0.010, 0.008), 0.12)  # lashes
            if kind == "hd_old":
                c.paint(c.ell(fu(E * sd), ET + 0.03, 0.03, 0.008, 0.8) * 0.4, BASE * 0.72)        # bags
    # brows
    bw = 0.010 if female else (0.016 if kind == "hd_old" else 0.013)
    bv = 0.36 if female else 0.42
    for sd in (-1, 1):
        c.paint(c.seg(fu(0.026 * sd), 0.435, fu((E + 0.032) * sd), 0.43 - (0.006 if female else 0.0), bw), bv)
    # nose: a shade down one side, the tip light, nostrils
    c.paint(c.seg(fu(0.016), ET + 0.03, fu(0.019), 0.625, 0.016) * 0.4, BASE * 0.72)
    c.paint(c.ell(fu(0.0), 0.615, 0.018, 0.014, 1.0) * 0.4, BASE * 1.06)
    c.paint(c.ell(fu(0.0), 0.648, 0.024, 0.008, 1.0) * 0.5, BASE * 0.70)                     # under the nose
    for sd in (-1, 1):
        c.paint(c.ell(fu(0.013 * sd), 0.635, 0.008, 0.006, 0.6) * 0.8, 0.38)
    # mouth
    lip = (BASE * 0.92, BASE * 0.55, BASE * 0.55) if female else (BASE * 0.86, BASE * 0.62, BASE * 0.60)
    c.paint(c.ell(fu(0.0), 0.71, 0.042, 0.016, 0.6), lip)
    c.paint(c.seg(fu(-0.040), 0.708, fu(0.040), 0.708, 0.007), 0.30)
    c.paint(c.ell(fu(0.0), 0.77, 0.034, 0.014, 1.0) * 0.4, BASE * 0.78)  # under the lower lip
    # ears at the sides (u 0.25, 0.75)
    for ue in (0.25, 0.75):
        c.paint(c.ell(ue, 0.53, 0.028, 0.065, 0.35) * 0.55, BASE * 0.80)
        c.paint(c.ell(ue, 0.53, 0.014, 0.040, 0.5) * 0.5, BASE * 0.62)
    if kind == "hd_beard":
        beard = np.clip((0.16 - c.du(0.5)) / 0.03, 0, 1) * np.clip((c.v - 0.60) * 14, 0, 1)
        beard *= np.clip((c.v - 0.47 - 1.2 * c.du(0.5)) * 10, 0, 1)       # up the jaw to the ears
        beard = np.maximum(beard, c.ell(fu(0.0), 0.675, 0.05, 0.022, 0.6))                        # moustache
        c.paint(beard * (0.82 + c.noise(30, 0.15)), 0.30)
        c.paint(c.ell(fu(0.0), 0.71, 0.032, 0.010, 0.6), lip)             # the lips show through
    if kind == "hd_old":
        for k_ in range(3):                                               # forehead lines
            c.paint(c.seg(fu(-0.05), 0.37 + 0.022 * k_, fu(0.05), 0.37 + 0.022 * k_, 0.005) * 0.5, BASE * 0.70)
        for sd in (-1, 1):                                                # smile lines, crow's feet
            c.paint(c.seg(fu(0.034 * sd), 0.625, fu(0.050 * sd), 0.70, 0.007) * 0.6, BASE * 0.70)
            c.paint(c.seg(fu(0.092 * sd), 0.47, fu(0.11 * sd), 0.455, 0.005) * 0.5, BASE * 0.70)
    # chin and jaw shade towards the neck
    c.mul(1 - 0.18 * np.clip((c.v - 0.85) / 0.15, 0, 1))
    c.v = v_up


# ----------------------------------------------------------------------------- torsos
BELT = 0.38                 # the torso's waist (life3d torso rings: 1.09 m of 0.84-1.48 m)


def _trouser_top(c):
    lo = c.band_v(-1, BELT - 0.005)
    c.paint(c.seg(0.5, 0.0, 0.5, BELT - 0.06, 0.010) * lo * 0.7, BASE * 0.62)   # fly
    for sd in (-1, 1):
        c.paint(c.seg(0.5 + 0.14 * sd, BELT - 0.01, 0.5 + 0.20 * sd, BELT - 0.14, 0.010) * 0.7, BASE * 0.62)   # pockets
    for uc in (0.06, 0.94):                                               # back pockets
        m = c.band_u(uc - 0.05, uc + 0.05, 0.006) * c.band_v(0.08, BELT - 0.07, 0.006)
        edge = m - c.band_u(uc - 0.043, uc + 0.043, 0.006) * c.band_v(0.087, BELT - 0.077, 0.006)
        c.paint(np.clip(edge, 0, 1) * 0.7, BASE * 0.65)
    c.paint(c.band_v(BELT - 0.035, BELT + 0.0, 0.006), 0.32)            # belt
    c.paint(c.ell(0.5, BELT - 0.018, 0.018, 0.014, 0.3), 0.70)           # buckle


def _folds(c, n, amp, v0, v1, slant=0.0, seed_u=0.0):
    for k_ in range(n):
        uc = (seed_u + k_ / n + c.rng.uniform(-0.03, 0.03)) % 1.0
        vc = c.rng.uniform(v0, v1)
        L = c.rng.uniform(0.05, 0.12)
        m = c.seg(uc - L, vc - slant * L, uc + L, vc + slant * L, c.rng.uniform(0.012, 0.025), 1.2)
        c.mul(1 - amp * m)
        c.mul(1 + amp * 0.5 * c.seg(uc - L, vc - slant * L + 0.02, uc + L, vc + slant * L + 0.02, 0.012, 1.2))


def _torso(c, kind):
    top = c.band_v(BELT, 2)
    c.mul(1 + c.noise(40, 0.03))                                          # weave
    _trouser_top(c)
    # side seams and under-arm folds; waist wrinkles
    for us in (0.25, 0.75):
        c.paint(c.seg(us, BELT, us, 0.98, 0.006) * top * 0.5, BASE * 0.75)
        sg = 1 if us < 0.5 else -1
        for k_ in range(3):                                               # drag folds from under the arm
            c.mul(1 - 0.12 * top * c.seg(us + 0.03 * sg, 0.86 - 0.05 * k_, us + 0.13 * sg, 0.80 - 0.07 * k_, 0.018, 1.5))
    _folds(c, 7, 0.10, BELT + 0.03, BELT + 0.16, 0.05)
    c.mul(1 - 0.10 * np.clip((c.v - 0.88) / 0.12, 0, 1))                  # shoulder top shade
    if kind in ("tr_tee", "tr_print"):
        c.paint(c.seg(0.43, 0.985, 0.5, 0.955, 0.012) * 0.8, BASE * 0.70)  # crew neck
        c.paint(c.seg(0.5, 0.955, 0.57, 0.985, 0.012) * 0.8, BASE * 0.70)
        c.paint(c.band_v(BELT, BELT + 0.04) * 0.5, BASE * 0.80)           # hem
        if kind == "tr_print":
            # a plain graphic on the chest, like a rally T-shirt's: a chevron over three bars of "lettering" (no word,
            # no mark)
            c.paint(c.seg(0.43, 0.80, 0.5, 0.85, 0.022), 0.25)
            c.paint(c.seg(0.5, 0.85, 0.57, 0.80, 0.022), 0.25)
            for k_, (w_, v_) in enumerate(((0.085, 0.74), (0.065, 0.695), (0.045, 0.655))):
                c.paint(c.band_u(0.5 - w_, 0.5 + w_, 0.004) * c.band_v(v_ - 0.014, v_ + 0.014, 0.004), 0.30 + 0.1 * k_)
    elif kind == "tr_jacket":
        c.paint(c.seg(0.5, BELT - 0.08, 0.5, 1.0, 0.010) * 1.0, 0.25)     # zip
        c.paint(c.ell(0.5, 0.93, 0.006, 0.02, 0.3), 0.85)                  # zip pull
        c.mul(1 - 0.15 * c.band_v(BELT - 0.08, BELT - 0.03, 0.01))         # the jacket's hem over the belt
        for sd in (-1, 1):
            c.paint(c.seg(0.5 + 0.10 * sd, BELT + 0.06, 0.5 + 0.15 * sd, BELT + 0.20, 0.010), 0.35)  # pocket welts
            c.paint(c.seg(0.5 + 0.12 * sd, BELT, 0.5 + 0.13 * sd, 0.90, 0.006) * 0.6, BASE * 0.72)  # panel seams
            c.paint(c.seg(0.5 + 0.02 * sd, 0.99, 0.5 + 0.13 * sd, 0.90, 0.018) * 0.6, BASE * 0.65)  # collar
        c.paint(c.band_v(0.90, 0.915, 0.005) * (c.du(0.5) > 0.2), BASE * 0.70)                     # yoke behind
    elif kind == "tr_hoodie":
        pouch = c.band_u(0.36, 0.64, 0.01) * c.band_v(BELT + 0.04, BELT + 0.24, 0.01)
        inner = c.band_u(0.375, 0.625, 0.01) * c.band_v(BELT + 0.05, BELT + 0.225, 0.01)
        c.paint(np.clip(pouch - inner, 0, 1) * 0.8, BASE * 0.62)
        c.mul(1 - 0.08 * pouch)
        for sd in (-1, 1):
            c.paint(c.seg(0.5 + 0.03 * sd, 0.98, 0.5 + 0.035 * sd, 0.80, 0.008), 1.0)             # drawstrings
            c.paint(c.ell(0.5 + 0.035 * sd, 0.80, 0.008, 0.012, 0.3), 0.95)
        c.paint(c.band_v(BELT, BELT + 0.05, 0.005) * 0.6, BASE * 0.70)    # ribbed hem
        hood = np.clip((c.v - 0.82) / 0.18, 0, 1) * np.clip((c.du(0.0) - 0.0) * -6 + 1.6, 0, 1)
        c.mul(1 - 0.22 * hood * (0.5 + c.noise(10, 0.5)))                 # the hood's folds on the back
    elif kind == "tr_shirt":
        # a check shirt: two sets of stripes, multiplied (light and dark through the shirt's own colour)
        hu = (np.sin(c.u * 2 * np.pi * 9) > 0.55).astype(float) * 0.14 + (np.sin(c.u * 2 * np.pi * 9 + 1.3) > 0.85) * 0.12
        hv = (np.sin(c.v * 2 * np.pi * 7) > 0.55).astype(float) * 0.14 + (np.sin(c.v * 2 * np.pi * 7 + 1.3) > 0.85) * 0.12
        c.mul(1 - (hu + hv) * top)
        c.paint(c.seg(0.5, BELT, 0.5, 0.99, 0.022) * 0.35, BASE)          # placket
        for k_ in range(5):
            c.paint(c.ell(0.5, BELT + 0.07 + 0.11 * k_, 0.006, 0.008, 0.4), 0.95)                 # buttons
        for sd in (-1, 1):
            c.paint(c.seg(0.5 + 0.015 * sd, 0.97, 0.5 + 0.10 * sd, 0.92, 0.02) * 0.9, BASE * 0.95)  # collar
            c.paint(c.seg(0.5 + 0.10 * sd, 0.92, 0.5 + 0.14 * sd, 0.985, 0.008) * 0.6, BASE * 0.6)
    elif kind == "tr_leather":
        c.img *= 1 + c.noise(6, 0.08)[..., None]                          # leather sheen
        c.paint(c.seg(0.5, BELT - 0.1, 0.5, 1.0, 0.008), 0.30)            # zip
        for sd in (-1, 1):
            c.paint(c.seg(0.5 + 0.06 * sd, 0.98, 0.5 + 0.22 * sd, 0.70, 0.008) * 0.8, 0.40)       # panels
            c.paint(c.seg(0.5 + 0.22 * sd, 0.70, 0.5 + 0.12 * sd, BELT, 0.008) * 0.8, 0.40)
            c.paint(c.seg(0.5 + 0.30 * sd, 0.95, 0.5 + 0.30 * sd, BELT, 0.006) * 0.6, 0.45)
            c.paint(c.ell(0.5 + 0.13 * sd, 0.78, 0.035, 0.06, 1.0) * 0.35, 1.0)                   # highlights
        c.mul(1 - 0.12 * c.band_v(0.55, 0.62, 0.02))                      # the stretch panel at the waist
        hump = c.ell(0.0, 0.92, 0.12, 0.10, 0.9) + c.ell(1.0, 0.92, 0.12, 0.10, 0.9)
        c.mul(1 + 0.10 * np.clip(hump, 0, 1))
    elif kind == "tr_fleece":
        c.mul(1 + c.noise(64, 0.07) + c.noise(22, 0.03))                  # pile
        c.paint(c.seg(0.5, 0.78, 0.5, 1.0, 0.010), 0.28)                  # half zip
        c.paint(c.band_v(0.95, 1.0, 0.005) * 0.6, BASE * 0.70)            # stand collar
        c.paint(c.band_v(BELT, BELT + 0.05, 0.005) * 0.6, BASE * 0.72)


# ----------------------------------------------------------------------------- legs, arms, skin, shoes, hair, cap
def _legs(c, kind):
    c.mul(1 + c.noise(50, 0.035, aniso=(1, 2)))
    if kind == "lg_jeans":
        c.mul(1 + 0.10 * np.exp(-(c.du(0.5) / 0.12) ** 2) * np.clip((c.v - 0.35) / 0.4, 0, 1))   # fade on the thigh
        c.mul(1 + c.noise(90, 0.05, aniso=(0.3, 2)))                      # twill streaks
        for us in (0.25, 0.75):
            c.paint(c.seg(us, 0.0, us, 1.0, 0.012) * 0.8, BASE * 0.72)    # seams (out and in)
            c.paint(c.seg(us + 0.012, 0.0, us + 0.012, 1.0, 0.004) * 0.5, BASE * 1.05)
        for k_ in range(4):                                               # knee creases
            vc = 0.47 + 0.025 * k_
            c.mul(1 - 0.12 * c.seg(0.38, vc, 0.62, vc + 0.01, 0.015, 1.4))
        c.paint(c.band_v(0.0, 0.035, 0.005) * 0.7, BASE * 0.72)           # turned hem
        for k_ in range(3):                                               # whiskers at the top
            c.mul(1 + 0.10 * c.seg(0.42 + 0.03 * k_, 0.97, 0.47 + 0.02 * k_, 0.90, 0.012, 1.4))
    elif kind == "lg_plain":
        c.paint(c.seg(0.5, 0.0, 0.5, 1.0, 0.008) * 0.6, BASE * 1.08)      # pressed crease
        for us in (0.25, 0.75):
            c.paint(c.seg(us, 0.0, us, 1.0, 0.008) * 0.6, BASE * 0.75)
            m = c.band_u(us - 0.07, us + 0.07, 0.006) * c.band_v(0.62, 0.78, 0.006)               # cargo pocket
            inner = c.band_u(us - 0.062, us + 0.062, 0.006) * c.band_v(0.628, 0.772, 0.006)
            c.paint(np.clip(m - inner, 0, 1) * 0.8, BASE * 0.65)
            c.paint(c.band_u(us - 0.07, us + 0.07, 0.006) * c.band_v(0.75, 0.78, 0.006) * 0.6, BASE * 0.72)
        for k_ in range(3):
            c.mul(1 - 0.10 * c.seg(0.40, 0.48 + 0.03 * k_, 0.60, 0.49 + 0.03 * k_, 0.015, 1.4))
        c.paint(c.band_v(0.0, 0.03, 0.005) * 0.6, BASE * 0.75)
    elif kind == "lg_leather":
        c.img *= 1 + c.noise(5, 0.08)[..., None]
        knee = c.band_u(0.40, 0.60, 0.01) * c.band_v(0.40, 0.60, 0.01)
        c.paint(knee * 0.8, BASE * 0.55)                                  # knee slider panel
        for k_ in range(4):
            c.paint(c.band_u(0.95, 1.0, 0.004) * c.band_v(0.44 + 0.035 * k_, 0.455 + 0.035 * k_, 0.004), BASE * 0.6)
            c.paint(c.band_u(0.0, 0.05, 0.004) * c.band_v(0.44 + 0.035 * k_, 0.455 + 0.035 * k_, 0.004), BASE * 0.6)
        for us in (0.25, 0.75):
            c.paint(c.seg(us, 0.0, us, 1.0, 0.010), 0.42)
        c.paint(c.ell(0.5, 0.80, 0.05, 0.12, 1.0) * 0.3, 1.0)


def _sleeve(c):
    c.mul(1 + c.noise(40, 0.035))
    for k_ in range(5):                                                   # elbow folds
        vc = 0.44 + 0.03 * k_ + c.rng.uniform(-0.01, 0.01)
        c.mul(1 - 0.13 * c.seg(0.30, vc, 0.70, vc + 0.02 * (k_ % 2 - 0.5), 0.016, 1.4))
    c.paint(c.band_v(0.0, 0.05, 0.005) * 0.6, BASE * 0.72)                # cuff
    c.paint(c.band_v(0.95, 0.97, 0.005) * 0.5, BASE * 0.74)               # shoulder seam
    c.paint(c.seg(0.0, 0.0, 0.0, 1.0, 0.012) * 0.5, BASE * 0.75)          # the underside seam


def _skin(c):
    c.mul(1 + c.noise(18, 0.03) + c.noise(60, 0.02))
    c.mul(1 - 0.08 * c.band_v(0.48, 0.52, 0.03))                          # a crease at the joint


def _shoe(c):
    c.mul(1 + c.noise(30, 0.05))
    for k_ in range(5):
        c.paint(c.seg(0.38, 0.55 + 0.07 * k_, 0.62, 0.56 + 0.07 * k_, 0.012) * 0.8, 1.0)          # laces
    c.paint(c.seg(0.1, 0.3, 0.9, 0.3, 0.008) * 0.6, BASE * 0.7)           # stitch line
    c.paint(c.ell(0.2, 0.55, 0.1, 0.12, 0.5) * 0.5, BASE * 0.75)          # a side panel


def _hair(c):
    c.mul(1 + c.noise(40, 0.16, aniso=(1.0, 0.12)) + c.noise(12, 0.08, aniso=(1.0, 0.3)))
    c.mul(1 + 0.12 * np.clip((c.v - 0.6) / 0.4, 0, 1))                    # sheen at the top
    c.mul(1 - 0.12 * np.clip((0.2 - c.v) / 0.2, 0, 1))


def _cap(c):
    c.mul(1 + c.noise(40, 0.03))
    for k_ in range(6):                                                   # panel seams to the button
        uc = k_ / 6
        c.paint(c.seg(uc, 0.1, uc, 1.0, 0.008) * 0.6, BASE * 0.70)
    c.paint(c.band_v(0.95, 1.0, 0.01), BASE * 0.72)                       # the button
    c.paint(c.band_v(0.0, 0.10, 0.01) * 0.5, BASE * 0.78)                 # sweatband line
    c.paint(c.ell(0.5, 0.45, 0.12, 0.18, 0.3) * 0.7, BASE * 0.97)         # front panel (plain, no mark)


def draw(name, n=64):
    """One tile, RGBA floats n x n (alpha 1)."""
    c = Canvas(n, seed=7 + TILES.index(name))
    if name.startswith("hd_"):
        _face(c, name)
    elif name.startswith("tr_"):
        _torso(c, name)
    elif name.startswith("lg_"):
        _legs(c, name)
    elif name == "ar_sleeve":
        _sleeve(c)
    elif name == "sk_skin":
        _skin(c)
    elif name == "sh_shoe":
        _shoe(c)
    elif name == "hair":
        _hair(c)
    elif name == "cap":
        _cap(c)
    return c.done()


def sheet(n=64):
    """All tiles side by side (a contact sheet for checking)."""
    return np.concatenate([draw(t, n) for t in TILES], axis=1)
