"""Near-field hedgerow plants as cut-out card art (atlas veg_hedge; near-field foliage, 14 Dec 2026).

Hedges and sod banks within about 20 m of the rider read as textured shapes (a leaf-textured shell, a turf bank, a
few shrub clumps). This atlas holds the small plants that break their outline and clothe their faces at riding
distance, drawn by our code (stems, fronds, flowers, ivy leaves) with leaves stamped from the CC0 single-leaf scans
pipeline/leafart.py already uses (ambientCG LeafSet, CC0; a drawn leaf when the scans are missing). No photo of a
plant and no game art is copied. What the 2023 and 2025 onboards show at TT time (late May, early June):

    hawthorn_a/b   leafy thorn sprigs out of the hedge face and top; b with May blossom (2023 film 418.9 s, Handley's:
                   white blossom along both hedges)
    shoot_a        long whippy new shoots (hazel, ash, sycamore seedlings) standing out of an uncut hedge top
    bramble_a      an arching bramble cane with leaves and a few pale flowers
    gorse_a/b      gorse sprigs, a in flower, b dark (sod-bank tops, Barregarrow, Sulby)
    fern_a         male / buckler fern: a shuttlecock of fronds (bank faces in the glens and under hedges)
    fern_b         hart's-tongue fern: glossy strap leaves (stone faces of banks and walls)
    foxglove_a     a foxglove spike over its rosette (bank faces, June)
    campion_a      red campion: pink flowers over soft leaves (the pink of every Manx hedge bank in late May)
    cowparsley_a   cow parsley: white umbels over ferny leaves (the white froth at hedge feet, 2023 film 407 s)
    grass_a/b      long June grass with seed heads, green (a) and with buff heads and a dock leaf or two (b)
    ivy_hang       ivy trailing down over a wall top (stone walls and hedges the notes call ivy-covered)
    ivy_patch      a flat mat of ivy leaves on a wall or bank face
    nettle_a       nettles and dock at a hedge foot

Atlas 2048 x 2048 RGBA, 4 x 4 cells of 512 px (CELLS). Each look's card is drawn CARD_M metres square, so leaves and
flowers are stamped at their real size. SEEN: which plants stand where and their colours (films; the survey notes).
ESTIMATED: every shape, size and colour level.
"""
import math

import numpy as np

SIZE = 2048
CELL = 512
GRID = 4
PAD = 6 / CELL
CELLS = ["hawthorn_a", "hawthorn_b", "shoot_a", "bramble_a",
         "gorse_a", "gorse_b", "fern_a", "fern_b",
         "foxglove_a", "campion_a", "cowparsley_a", "grass_a",
         "grass_b", "ivy_hang", "ivy_patch", "nettle_a"]
LOOKS = {"hawthorn": ["hawthorn_a", "hawthorn_b"], "blossom": ["hawthorn_b"], "shoot": ["shoot_a"], "bramble": ["bramble_a"],
         "gorse": ["gorse_a", "gorse_b"], "fern": ["fern_a", "fern_b"], "hartstongue": ["fern_b"], "fern_male": ["fern_a"], "foxglove": ["foxglove_a"],
         "campion": ["campion_a"], "cowparsley": ["cowparsley_a"], "grass": ["grass_a", "grass_b"], "ivy": ["ivy_patch"],
         "ivy_hang": ["ivy_hang"], "nettle": ["nettle_a"]}
# metres the card's square spans (leaf sizes are stamped to it); the plant fills FILL of its height
CARD_M = {"fern_male": 0.9, "hawthorn": 0.9, "blossom": 0.9, "shoot": 1.4, "bramble": 1.3, "gorse": 0.9, "fern": 0.9, "hartstongue": 0.6,
          "foxglove": 1.5, "campion": 0.8, "cowparsley": 1.2, "grass": 0.9, "ivy": 1.0, "ivy_hang": 1.0, "nettle": 0.9}
FILL = {"fern_male": 0.8, "hawthorn": 0.9, "blossom": 0.9, "shoot": 0.95, "bramble": 0.8, "gorse": 0.85, "fern": 0.8, "hartstongue": 0.7,
        "foxglove": 0.95, "campion": 0.85, "cowparsley": 0.92, "grass": 0.9, "ivy": 0.95, "ivy_hang": 0.95, "nettle": 0.85}


def cell_rect(name):
    i = CELLS.index(name)
    c, r = i % GRID, i // GRID
    u0, u1 = (c + PAD) / GRID, (c + 1 - PAD) / GRID
    v1, v0 = 1 - (r + PAD) / GRID, 1 - (r + 1 - PAD) / GRID    # OBJ v up; image row 0 at the top
    return u0, v0, u1, v1


def _c(*rgb):
    return np.array(rgb, float) / 255.0


# ----------------------------------------------------------------------------- drawing primitives
class _Paint:
    """Points to stamp (discs), painted back to front by `order` in one pass (moorart._stamp)."""

    def __init__(self):
        self.x, self.y, self.c, self.r, self.o = [], [], [], [], []

    def dots(self, x, y, col, rad, order):
        x = np.atleast_1d(np.asarray(x, float))
        n = len(x)
        self.x.append(x)
        self.y.append(np.broadcast_to(np.asarray(y, float), (n,)).copy())
        col = np.asarray(col, float)
        self.c.append(np.broadcast_to(col, (n, 3)).copy() if col.ndim == 1 else col)
        self.r.append(np.broadcast_to(np.asarray(rad, float), (n,)).copy())
        self.o.append(np.broadcast_to(np.asarray(order, float), (n,)).copy())

    def line(self, pts, w0, w1, c0, c1, order, step=0.6):
        """A polyline (K, 2) as discs every `step` px, width w0 -> w1 px, colour c0 -> c1."""
        pts = np.asarray(pts, float)
        seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        s = np.r_[0.0, np.cumsum(seg)]
        if s[-1] < 0.5:
            return
        t = np.arange(0, s[-1], step) / s[-1]
        x, y = np.interp(t * s[-1], s, pts[:, 0]), np.interp(t * s[-1], s, pts[:, 1])
        col = np.asarray(c0, float)[None, :] * (1 - t[:, None]) + np.asarray(c1, float)[None, :] * t[:, None]
        self.dots(x, y, col, np.maximum((w0 + (w1 - w0) * t) * 0.5, 0.5), order + t * 0.01)

    def draw(self, n):
        import moorart
        rgb, cov, hgt = np.zeros((n, n, 3)), np.zeros((n, n)), np.zeros((n, n))
        if self.x:
            moorart._stamp(rgb, cov, hgt, np.concatenate(self.x), np.concatenate(self.y), np.concatenate(self.c),
                           np.concatenate(self.r), np.concatenate(self.o))
        return rgb, cov


def _curve(x0, y0, ang, length, bend, k=40):
    """Points of a stem from (x0, y0) leaving at `ang` (radians from straight up, + to the right), its direction
    turning by `bend` radians over its length (gravity: + bends right/down for a stem leaning right)."""
    t = np.linspace(0, 1, k)
    a = ang + bend * t ** 1.6
    dx, dy = np.sin(a) * length / (k - 1), -np.cos(a) * length / (k - 1)
    return np.c_[x0 + np.r_[0, np.cumsum(dx[:-1])], y0 + np.r_[0, np.cumsum(dy[:-1])]]


def _leaf_sprites(look, n):
    """leafart sprites at the look's real leaf size in this card (scans if present, else a drawn leaf)."""
    import leafart
    asset, leaf_m = {"hawthorn": leafart.LEAF_SET["hawthorn"], "shoot": leafart.LEAF_SET["hedge2"],
                     "bramble": leafart.LEAF_SET["bramble"], "campion": leafart.LEAF_SET["hedge3"],
                     "nettle": leafart.LEAF_SET["elder"], "foxglove": leafart.LEAF_SET["willow"]}[look]
    card = CARD_M["blossom" if look == "blossom" else look]
    return leafart.sprites(asset, float(np.clip(leaf_m / card * n * (1.6 if look in ("foxglove", "nettle") else 1.0), 6.0, 120.0)))


def _shade_y(rgb, cov, lo=0.7):
    import moorart
    return moorart._shade_y(rgb, cov, lo)


def _canvas_over(rgb, cov):
    """A leafart.Canvas that paints over an existing picture (stems first, leaves on top)."""
    import leafart
    cv = leafart.Canvas(*cov.shape)
    cv.rgb, cv.cov = rgb, cov
    return cv


def _sprig(rng, n, look="hawthorn", blossom=False):
    """Leafy twigs fanning up and out from the foot of the cell: the ragged growth that stands out of a hedge face or
    top. Leaves thick at the tips, thin near the base (the shell behind carries the mass)."""
    import leafart
    p = _Paint()
    bark = _c(78, 64, 50)
    tips = []
    k = int(rng.integers(5, 8)) if look != "shoot" else int(rng.integers(3, 5))
    for j in range(k):
        ang = float(np.clip(rng.normal(0, 0.45 if look != "shoot" else 0.25), -0.8, 0.8))
        L = n * rng.uniform(0.4, 0.7) * (1.0 if look != "shoot" else 1.15)
        x0 = n * 0.5 + rng.normal(0, n * 0.05)
        pts = _curve(x0, n * 0.985, ang, L, np.sign(ang) * rng.uniform(0.1, 0.5) if look != "shoot" else rng.normal(0, 0.15))
        p.line(pts, 4.5 if look != "shoot" else 3.2, 1.2, bark * 0.8, bark * 1.15, 0.1)
        for q in range(int(rng.integers(1, 4))):                       # side twigs
            i0 = int(rng.integers(len(pts) // 3, len(pts) - 4))
            a2 = ang + rng.choice([-1, 1]) * rng.uniform(0.4, 0.9)
            sp = _curve(pts[i0, 0], pts[i0, 1], a2, L * rng.uniform(0.2, 0.4), 0.2 * np.sign(a2))
            p.line(sp, 2.0, 0.8, bark, bark * 1.1, 0.12)
            tips.append((sp[-1, 0], sp[-1, 1], 0.6))
        tips.append((pts[-1, 0], pts[-1, 1], 1.0))
        for t_ in (0.45, 0.7):
            i_ = int(t_ * (len(pts) - 1))
            tips.append((pts[i_, 0], pts[i_, 1], 0.55))
    rgb, cov = p.draw(n)
    cv = _canvas_over(rgb, cov)
    spr = _leaf_sprites("shoot" if look == "shoot" else "hawthorn", n)
    pal = (np.array([(92, 122, 52), (74, 102, 42), (56, 80, 34)], float) if look != "shoot" else
           np.array([(118, 146, 62), (96, 126, 50), (74, 100, 40)], float)) / 255.0
    for x, y, w in sorted(tips, key=lambda t: t[2]):
        r = n * (0.10 if look != "shoot" else 0.08) * (0.6 + 0.6 * w)
        leafart.bough(cv, spr, pal, rng, x, y + r * 0.2, r, r * 0.85, rng.uniform(-0.6, 1.0) * w, dens=0.85, top=0.6 + 0.4 * w,
                      ragged=0.5)
    if blossom:                                                         # May blossom: clusters of small white flowers
        ys, xs = np.nonzero(cv.cov > 0)
        sel = rng.integers(0, len(xs), max(1, len(xs) // 260))
        p2 = _Paint()
        for j in sel:
            for _ in range(int(rng.integers(3, 7))):
                p2.dots(xs[j] + rng.normal(0, 3.5), ys[j] + rng.normal(0, 3.0), _c(236, 232, 218) * rng.uniform(0.86, 1.02),
                        rng.uniform(1.3, 2.2), 5.0)
        r2, c2 = p2.draw(n)
        m = c2 > 0
        cv.rgb[m], cv.cov[m] = r2[m], 1.0
    return _shade_y(cv.rgb, cv.cov, 0.72), cv.cov


def _bramble(rng, n):
    import leafart
    p = _Paint()
    cane = _c(104, 62, 54)
    tips = []
    for j in range(int(rng.integers(3, 5))):
        sg_ = rng.choice([-1, 1])
        ang = sg_ * rng.uniform(0.05, 0.35)
        pts = _curve(n * (0.5 - sg_ * rng.uniform(0.1, 0.25)), n * 0.985, ang, n * rng.uniform(0.85, 1.15), sg_ * rng.uniform(1.8, 2.6))
        pts = pts[(pts[:, 0] > 4) & (pts[:, 0] < n - 4) & (pts[:, 1] > 4)]
        if len(pts) < 4:
            continue
        p.line(pts, 3.6, 2.0, cane * 0.85, cane * 1.1, 0.1)
        tips += [(pts[i, 0], pts[i, 1]) for i in range(4, len(pts), 6)]
    rgb, cov = p.draw(n)
    cv = _canvas_over(rgb, cov)
    spr = _leaf_sprites("bramble", n)
    pal = np.array([(70, 98, 44), (56, 82, 36), (88, 112, 50)], float) / 255.0
    for x, y in tips:
        leafart.bough(cv, spr, pal, rng, x, y, n * 0.06, n * 0.05, rng.uniform(-0.5, 1.0), dens=0.7, top=0.8, ragged=0.5)
    p2 = _Paint()
    for x, y in tips[::3]:
        p2.dots(x + rng.normal(0, 4, 5), y + rng.normal(0, 4, 5), _c(232, 216, 222), 1.8, 5.0)
    r2, c2 = p2.draw(n)
    m = c2 > 0
    cv.rgb[m], cv.cov[m] = r2[m], 1.0
    return _shade_y(cv.rgb, cv.cov, 0.7), cv.cov


def _gorse(rng, n, flowers):
    """Gorse sprays as the rider sees them at a few metres: spiny shoots fanning out of the bank (a dome-shaped mass read
    as a dark trapezoid where a hedge or bank hid its foot), ragged at the outline, yellow flowers along the tips."""
    import moorart
    yy, xx = np.mgrid[0:n, 0:n] / n
    mask = np.zeros((n, n), bool)
    for j in range(int(rng.integers(12, 18))):                       # shoots: thin wedges from the foot
        a = rng.normal(0, 0.55)
        L = rng.uniform(0.4, 0.85)
        dx, dy = xx - 0.5, 0.98 - yy
        t = dx * math.sin(a) + dy * math.cos(a)
        d = np.abs(dx * math.cos(a) - dy * math.sin(a))
        mask |= (t > 0) & (t < L) & (d < 0.012 + 0.04 * np.sin(np.pi * np.clip(t / L, 0, 1)) ** 0.7)
    pal = np.array([_c(70, 92, 44), _c(88, 112, 52), _c(56, 74, 36)])
    rgb, cov = moorart._twigs(mask, rng, pal, 16000, (6, 16), 1.0, 0.9, flowers=_c(236, 196, 46) if flowers else None,
                              fl=0.14 if flowers else 0.0)
    return _shade_y(rgb, cov, 0.7), cov


def _fern(rng, n):
    """Male fern: 6-9 fronds from one crown, arching out, each with pinnae tapering to the tip."""
    p = _Paint()
    k = int(rng.integers(6, 10))
    for j in range(k):
        ang = (j / (k - 1) - 0.5) * 2.0 + rng.normal(0, 0.12)
        L = n * rng.uniform(0.55, 0.9) * (1 - 0.25 * abs(ang))
        pts = _curve(n * 0.5, n * 0.98, ang * 0.55, L, ang * rng.uniform(0.5, 0.9), k=60)
        depth = 1.0 - abs(ang) * 0.3 + rng.uniform(0, 0.2)
        green = _c(84, 124, 46) * rng.uniform(0.85, 1.08) * (0.8 + 0.25 * depth)
        p.line(pts, 3.0, 1.0, green * 0.7, green, depth)
        tng = np.gradient(pts, axis=0)
        tng /= np.maximum(np.linalg.norm(tng, axis=1, keepdims=True), 1e-9)
        for i in range(10, len(pts) - 1, 2):
            t = i / (len(pts) - 1)
            pl = n * 0.11 * math.sin(math.pi * min(1.0, (t - 0.12) / 0.88)) ** 0.8
            for sgn in (-1, 1):
                d = np.array([-tng[i, 1], tng[i, 0]]) * sgn
                d = d * 0.8 + tng[i] * 0.45
                pp = pts[i] + np.outer(np.linspace(0, 1, 8), d * pl)
                p.line(pp, 3.4, 1.2, green * 0.9, green * rng.uniform(1.0, 1.15), depth + 0.01)
    rgb, cov = p.draw(n)
    return _shade_y(rgb, cov, 0.6), cov


def _hartstongue(rng, n):
    """Hart's-tongue fern: glossy undivided strap leaves from one crown (stone faces, wet banks)."""
    p = _Paint()
    k = int(rng.integers(7, 12))
    for j in range(k):
        ang = (j / (k - 1) - 0.5) * 2.4 + rng.normal(0, 0.1)
        L = n * rng.uniform(0.45, 0.8)
        pts = _curve(n * 0.5, n * 0.97, ang * 0.45, L, ang * 1.1, k=40)
        t = np.linspace(0, 1, len(pts))
        wid = n * 0.075 * np.clip(t / 0.25, 0, 1) ** 0.7 * np.sqrt(np.clip(1 - t ** 3, 0, 1)) + 1.0
        green = _c(78, 122, 40) * rng.uniform(0.85, 1.1)
        for i in range(len(pts)):
            hl = 1.0 + 0.25 * (1 - abs(t[i] - 0.4))
            p.dots(pts[i, 0], pts[i, 1], green * hl, wid[i] * 0.5, j + t[i] * 0.01)
        p.line(pts, 1.2, 0.8, green * 0.7, green * 0.85, j + 0.5)
    rgb, cov = p.draw(n)
    return _shade_y(rgb, cov, 0.62), cov


def _blades(rng, n, buff=False):
    import moorart
    base, tip = _c(58, 84, 34), _c(118, 146, 62)
    # a tussock: blades from a narrow heart fanning out (a wide base read as a green block at the camera's feet)
    rgb, cov = moorart._blades(n, n, rng, int(rng.integers(380, 480)),
                               lambda k: n * 0.5 + rng.normal(0, n * 0.05, k), lambda k: n * 0.99 - rng.uniform(0, n * 0.02, k),
                               0.55, (0.35, 0.95), 0.9, 3.0, base, tip, 0.12 if not buff else 0.25, _c(150, 144, 100),
                               seed=0.08 if not buff else 0.16, seed_col=_c(150, 128, 98) if buff else _c(126, 120, 86),
                               len_pow=1.4)
    if buff:                                                         # a dock leaf or two at the foot
        p = _Paint()
        for _ in range(2):
            x0 = n * rng.uniform(0.3, 0.7)
            pts = _curve(x0, n * 0.98, rng.normal(0, 0.6), n * 0.32, rng.normal(0, 0.4))
            t = np.linspace(0, 1, len(pts))
            p.dots(pts[:, 0], pts[:, 1], _c(70, 96, 40) * rng.uniform(0.9, 1.05), n * 0.05 * np.sin(np.pi * t) ** 0.7 + 1, 0.05)
        r2, c2 = p.draw(n)
        m = (c2 > 0) & (cov == 0)
        rgb[m], cov[m] = r2[m], 1.0
    return _shade_y(rgb, cov, 0.62), cov


def _spike_plant(rng, n, kind):
    """Foxglove (one or two tall spikes of hanging pink-purple bells over broad leaves), red campion (branched stalks,
    pink five-petalled flowers) or cow parsley (white umbels over ferny leaves)."""
    import leafart
    p = _Paint()
    stem = _c(70, 98, 44)
    flowers = []
    if kind == "foxglove":
        for j in range(int(rng.integers(2, 4))):
            x0 = n * 0.5 + rng.normal(0, n * 0.12)
            pts = _curve(x0, n * 0.9, rng.normal(0, 0.06), n * rng.uniform(0.75, 0.88), rng.normal(0, 0.12))
            p.line(pts, 3.5, 1.5, stem * 0.9, stem, 1.0)
            for i in range(int(len(pts) * 0.35), len(pts) - 1):
                t = i / (len(pts) - 1)
                if rng.random() < 0.9:
                    sgn = rng.choice([-1, 1], p=[0.35, 0.65])
                    bx, by = pts[i, 0] + sgn * rng.uniform(2, 6), pts[i, 1]
                    col = (_c(196, 92, 160) if t < 0.85 else _c(130, 150, 80)) * rng.uniform(0.82, 1.05)
                    L = (19 if t < 0.85 else 8) * (1.25 - 0.55 * t)
                    bell = np.c_[bx + sgn * np.linspace(0, L * 0.6, 6), by + np.linspace(0, L, 6)]
                    p.line(bell, L * 0.55, L * 0.75, col * 0.85, col, 2.0 + t)
        rgb, cov = p.draw(n)
        cv = _canvas_over(rgb, cov)
        spr = _leaf_sprites("foxglove", n)
        pal = np.array([(78, 104, 52), (64, 90, 44), (92, 118, 60)], float) / 255.0
        for _ in range(4):
            leafart.bough(cv, spr, pal, rng, n * 0.5 + rng.normal(0, n * 0.1), n * 0.9, n * 0.14, n * 0.06, rng.uniform(-0.5, 1),
                          dens=0.9, top=0.6, ragged=0.4)
        return _shade_y(cv.rgb, cv.cov, 0.7), cv.cov
    tops = []
    for j in range(int(rng.integers(4, 8))):
        x0 = n * 0.5 + rng.normal(0, n * 0.1)
        L = n * rng.uniform(0.5, 0.9) if kind == "cowparsley" else n * rng.uniform(0.4, 0.8)
        pts = _curve(x0, n * 0.98, rng.normal(0, 0.25), L, rng.normal(0, 0.3))
        p.line(pts, 2.6, 1.2, stem * 0.85, stem, 1.0)
        tops.append(pts[-1])
        if kind == "campion" and rng.random() < 0.7:
            i0 = int(len(pts) * rng.uniform(0.5, 0.8))
            br = _curve(pts[i0, 0], pts[i0, 1], rng.choice([-1, 1]) * 0.6, L * 0.3, 0.0)
            p.line(br, 1.6, 1.0, stem, stem, 1.0)
            tops.append(br[-1])
    for x, y in tops:
        if kind == "cowparsley":                                     # an umbel: rays to a flat white head
            for a in np.linspace(-1.1, 1.1, 9):
                ex, ey = x + math.sin(a) * n * 0.07, y - math.cos(a) * n * 0.03
                p.line(np.c_[[x, ex], [y, ey]], 1.0, 0.8, stem, stem, 1.5)
                p.dots(ex + rng.normal(0, 2.5, 7), ey + rng.normal(0, 1.5, 7), _c(238, 236, 224) * rng.uniform(0.85, 1.0), 1.6, 3.0)
        else:                                                        # campion: a few pink flowers
            for _ in range(int(rng.integers(1, 4))):
                fx, fy = x + rng.normal(0, 5), y + rng.normal(0, 4)
                col = _c(214, 72, 132) * rng.uniform(0.85, 1.05)
                p.dots(fx + np.cos(np.arange(5) * 1.2566) * 3.2, fy + np.sin(np.arange(5) * 1.2566) * 3.2, col, 2.6, 3.0)
                p.dots(fx, fy, col * 0.7, 1.4, 3.1)
    rgb, cov = p.draw(n)
    if kind == "cowparsley":                                         # ferny leaves at the foot
        h2 = n // 2
        f_rgb, f_cov = _fern(rng, h2)
        x0 = (n - h2) // 2
        sl = (slice(n - h2, n), slice(x0, x0 + h2))
        m = (f_cov > 0) & (cov[sl] == 0)
        rgb[sl][m], cov[sl][m] = f_rgb[m] * np.array([1.05, 1.0, 0.95]), 1.0
        return _shade_y(rgb, cov, 0.7), cov
    cv = _canvas_over(rgb, cov)
    spr = _leaf_sprites("campion", n)
    pal = np.array([(82, 110, 50), (66, 94, 42), (96, 124, 58)], float) / 255.0
    for _ in range(5):
        leafart.bough(cv, spr, pal, rng, n * 0.5 + rng.normal(0, n * 0.12), n * rng.uniform(0.72, 0.9), n * 0.12, n * 0.08,
                      rng.uniform(-0.5, 1), dens=0.8, top=0.6, ragged=0.5)
    return _shade_y(cv.rgb, cv.cov, 0.7), cv.cov


def _ivy_leaf(px):
    """One ivy leaf sprite (drawn by us): three to five pointed lobes, dark glossy green, pale veins."""
    yy, xx = np.mgrid[0:px, 0:px] / (px - 1) * 2 - 1
    r = np.hypot(xx, yy)
    th = np.arctan2(xx, -yy)
    edge = 0.62 + 0.30 * np.cos(5 * th) ** 2 * (np.abs(th) < 2.4)
    m = r < edge
    vein = (np.abs(np.sin(5 * th / 2)) < 0.08) & (r < edge * 0.85)
    sh = 0.85 + 0.2 * (-yy) - 0.15 * r
    rgb = np.stack([0.20 * sh, 0.30 * sh, 0.13 * sh], -1)
    rgb[vein] = rgb[vein] * 1.6
    return rgb, m


def _ivy(rng, n, hang):
    """Ivy: hanging trails (hang: from the top edge down, as over a wall top) or a flat mat (patch)."""
    from PIL import Image
    rgb, cov = np.zeros((n, n, 3)), np.zeros((n, n))
    sprites = []
    for s in (20, 26, 32, 38):
        lr, lm = _ivy_leaf(s)
        for a in range(0, 360, 45):
            im = Image.fromarray((np.dstack([lr, lm]) * 255).astype(np.uint8), "RGBA").rotate(a, expand=True)
            q = np.asarray(im, float) / 255
            sprites.append((q[..., :3], q[..., 3] > 0.5))
    pts = []
    if hang:
        for j in range(int(rng.integers(7, 11))):
            x0 = n * rng.uniform(0.06, 0.94)
            L = n * rng.uniform(0.35, 0.95)
            pp = _curve(x0, n * 0.02, math.pi + rng.normal(0, 0.15), L, rng.normal(0, 0.3), k=50)
            pts += [(x, y, 1 - y / n) for x, y in pp[::2]]
        top = [(n * rng.uniform(0.02, 0.98), n * rng.uniform(0.0, 0.12), 1.0) for _ in range(180)]
        pts += top
    else:
        mask_c = np.hypot(rng.normal(0, 1, (1,)), 0)
        for _ in range(1300):
            x, y = n * rng.uniform(0.05, 0.95), n * rng.uniform(0.08, 0.98)
            if np.hypot((x / n - 0.5) / 0.48, (y / n - 0.55) / 0.46) + rng.normal(0, 0.08) < 1.0:
                pts.append((x, y, 0.5))
        del mask_c
    order = rng.permutation(len(pts))
    for k in order:
        x, y, lt = pts[k]
        sr, sm = sprites[int(rng.integers(len(sprites)))]
        h, w = sm.shape
        x0, y0 = int(x) - w // 2, int(y) - h // 2
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, n), min(y0 + h, n)
        if xa >= xb or ya >= yb:
            continue
        m = sm[ya - y0:yb - y0, xa - x0:xb - x0]
        shade = rng.uniform(0.7, 1.25) * (0.85 + 0.2 * lt)
        tint = np.array([rng.uniform(0.9, 1.1), 1.0, rng.uniform(0.85, 1.1)])
        rgb[ya:yb, xa:xb][m] = (sr[ya - y0:yb - y0, xa - x0:xb - x0] * shade * tint)[m]
        cov[ya:yb, xa:xb][m] = 1.0
    return rgb, cov


def _nettle(rng, n):
    import leafart
    p = _Paint()
    stem = _c(66, 90, 40)
    tops = []
    for j in range(int(rng.integers(5, 9))):
        pts = _curve(n * 0.5 + rng.normal(0, n * 0.12), n * 0.98, rng.normal(0, 0.2), n * rng.uniform(0.45, 0.85), rng.normal(0, 0.2))
        p.line(pts, 3.0, 1.4, stem * 0.85, stem, 1.0)
        tops += [tuple(pts[i]) for i in range(len(pts) // 3, len(pts), 6)]
    rgb, cov = p.draw(n)
    cv = _canvas_over(rgb, cov)
    spr = _leaf_sprites("nettle", n)
    pal = np.array([(62, 92, 38), (50, 78, 32), (76, 104, 44)], float) / 255.0
    for x, y in tops:
        leafart.bough(cv, spr, pal, rng, x, y, n * 0.05, n * 0.04, rng.uniform(-0.5, 1), dens=0.9, top=1 - y / n, ragged=0.4)
    return _shade_y(cv.rgb, cv.cov, 0.66), cv.cov


def draw(name, rng, n=CELL):
    look = name.rsplit("_", 1)[0]
    if look == "hawthorn":
        return _sprig(rng, n, "hawthorn", blossom=name.endswith("_b"))
    if look == "shoot":
        return _sprig(rng, n, "shoot")
    if look == "bramble":
        return _bramble(rng, n)
    if look == "gorse":
        return _gorse(rng, n, flowers=name.endswith("_a"))
    if look == "fern":
        return _fern(rng, n) if name.endswith("_a") else _hartstongue(rng, n)
    if look in ("foxglove", "campion", "cowparsley"):
        return _spike_plant(rng, n, look)
    if look == "grass":
        return _blades(rng, n, buff=name.endswith("_b"))
    if look == "ivy":
        return _ivy(rng, n, hang=name.endswith("hang"))
    if look == "nettle":
        return _nettle(rng, n)
    raise KeyError(name)


def atlas(seed=41):
    """RGBA float 0..1, SIZE x SIZE."""
    import trees
    big = np.zeros((SIZE, SIZE, 4))
    for i, name in enumerate(CELLS):
        rgb, cov = draw(name, np.random.default_rng(seed * 100 + i))
        p = int(PAD * CELL)
        cov = cov.copy()
        cov[:p], cov[-p:], cov[:, :p], cov[:, -p:] = 0, 0, 0, 0
        rgb = trees._dilate_colour(np.clip(rgb, 0, 1), cov)
        c, r = i % GRID, i // GRID
        big[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL, :3] = rgb
        big[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL, 3] = cov
    return big


def coverage():
    """Share of each cell's card (inside the padding) the alpha test keeps: the opaque part of a card's area (for the
    overdraw estimate). Computed from the atlas once and cached."""
    if "_cov" not in _CACHE:
        a = atlas()
        out = {}
        for i, name in enumerate(CELLS):
            c, r = i % GRID, i // GRID
            p = int(PAD * CELL)
            blk = a[r * CELL + p:(r + 1) * CELL - p, c * CELL + p:(c + 1) * CELL - p, 3]
            out[name] = float((blk >= 191 / 255).mean())
        _CACHE["_cov"] = out
    return _CACHE["_cov"]


_CACHE: dict = {}


def texture_entry(name, put, alpha_ref, shaders, calibrate=None, keep=None):
    """For pipeline/textures.py: draw the atlas, write <name>.dds (DXT5, alpha-test coverage kept down the mips) and
    return the materials.json entry for the legacy shader. keep: a dict that receives the atlas as "rgba", for the
    IBL version (textures.py writes it when veg_hedge is in the pbr.scenery foliage group)."""
    a = atlas()
    if calibrate is not None:
        a = calibrate(a)
    if keep is not None:
        keep["rgba"] = a
    put(f"{name}.dds", a)
    put("s_leaf.dds", np.full((64, 64, 3), 0.12))
    return {"shader": shaders["bump"], "kind": "cutout", "detail": "hedgerow plants",
            "source": "pipeline/hedgeart.py (our own drawing; leaves from CC0 ambientCG LeafSet scans via pipeline/leafart.py)",
            "slots": {"sBase": f"{name}.dds", "sSpec": "s_leaf.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "alpha_ref": alpha_ref, "specular": [0.05] * 3, "specular_power": 6}


# ----------------------------------------------------------------------------- cards (pipeline/hedgerow.py places them)
def _quad(mesh, P, a, b, up_h, rect, tint_foot, tint_top, face_n, mass, double=True, up_weight=1.0, flip=False):
    from normals import card_normal
    u0, v0, u1, v1 = rect
    if flip:
        u0, u1 = u1, u0
    world = [a, b, b + up_h, a + up_h]
    pts = [P(*q) for q in world]
    uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    tints = [tint_foot, tint_foot, tint_top, tint_top]
    for sgn in ((1.0, -1.0) if double else (1.0,)):
        mesh.face(pts, face_n * sgn, uv, tint=tints, vn=card_normal(world, mass, up_weight, face_n * sgn))


def tuft(m0, m1, P, rng, look, x, y, z, h, r, tint, toward, lean=0.0, cards=2, foot=0.8, hang=False, limit=None):
    """One plant. LOD0: `cards` crossed double-sided cards into m0 (4 triangles each), the first turned at 30-60 degrees
    to the road so none is seen edge-on from it; leaning `lean` (share of the height) toward the road (sprigs out of a
    hedge face). LOD1 (m1, or nothing when None): one single-sided card facing the road (2 triangles).
    hang: the card hangs down from (x, y, z) (ivy over a wall top). tint: (r, g, b) multiplied in; the foot `foot` of it.
    Returns the card areas drawn (m2, LOD0, LOD1) for the overdraw count."""
    names = LOOKS[look]
    H = h / FILL[look]
    t_top = tuple(float(c) for c in tint)
    t_foot = tuple(float(c) * foot for c in tint)
    tw = np.array([toward[0], toward[1], 0.0])
    tw /= max(np.linalg.norm(tw), 1e-9)
    side = np.array([-tw[1], tw[0], 0.0])
    base = np.array([x, y, z])
    upv = np.array([0.0, 0.0, -1.0 if hang else 1.0])
    mass = (x, y, z + (-0.4 if hang else 0.4) * h)
    w = 2 * r
    # limit: how far toward the road (metres from the root) any part of the plant may reach. A tight limit turns the
    # cards toward the line of the road and narrows them; nothing ever crosses the road edge (test_hedgerow).
    tight = limit is not None and limit < r + lean * H
    a0 = math.atan2(side[1], side[0]) + rng.choice([-1, 1]) * (rng.uniform(0.12, 0.35) if tight else rng.uniform(0.5, 1.05))
    if limit is not None:
        lean = max(min(lean, max(limit - 0.02, 0.0) / max(H, 1e-3)), 0.0)
    area0 = 0.0
    for j in range(cards):
        a = a0 + j * math.pi / cards + rng.uniform(-0.15, 0.15)
        right = np.array([math.cos(a), math.sin(a), 0.0])
        nrm = np.array([-right[1], right[0], 0.0])
        wj = w * rng.uniform(0.85, 1.1)
        Hj = H * rng.uniform(0.9, 1.1)
        if limit is not None:
            c_ = abs(float(right @ tw))
            room = max(limit - lean * Hj, 0.0)
            if c_ * wj / 2 > room:
                wj = 2 * room / max(c_, 1e-3)
            if wj < 0.3 * w:
                continue                    # a sliver: leave the card out
        up_h = upv * Hj + tw * lean * Hj
        rect = cell_rect(names[int(rng.integers(0, len(names)))])
        _quad(m0, P, base - right * wj / 2, base + right * wj / 2, up_h, rect, t_foot, t_top, nrm, mass, flip=rng.random() < 0.5)
        area0 += wj * Hj
    area1 = 0.0
    if m1 is not None:
        wj = w * 1.05
        rect = cell_rect(names[int(rng.integers(0, len(names)))])
        if limit is not None and lean * H > limit:
            lean = limit / max(H, 1e-3)
        _quad(m1, P, base - side * wj / 2, base + side * wj / 2, upv * H + tw * lean * H, rect, t_foot, t_top, tw, mass,
              double=False, flip=rng.random() < 0.5)
        area1 = wj * H
    return area0, area1



def mass_light(d, shape, size_m, seed=1914, light=0.30, deep=0.35, mass_m=(0.35, 1.4), height_m=0.05, lift=None):
    """Hedges v2 (T-014, 18 Dec 2026; config/materials.yaml texture_budget `hedge_face_v3`): the hedge face as leaf
    masses lit from above, not one flat plateau of lit leaves. leafart.hedge_mass stamps every bough's lit leaves last,
    so what shows is nearly all of one level: grain sRGB p10/p50/p90 62/102/109 at the film's mean (most of the face one
    value, 2.5 % of it dark). SEEN (2023 onboard, sunlit unclipped hedges, 5,150 m R 128.5 s and 3,150 m R 90.6 s):
    54/93/124 and 33/87/152, lit tops of masses 0.3-1.5 m over shaded undersides and dark gaps. Here a smooth field
    (masses mass_m across) is read as heights lit from above: its upper slopes brightened and lower slopes darkened by up
    to `light` (the brightening capped at `lift`, so lit tops do not turn to yellow patches: first try, 5,150 m R), its low ground (deep inside the hedge) darkened by up to `deep`; the heights go into the normal map
    (height_m). A post-process on the drawn leaves: same leaves, same size of map. d: hedge_mass's dict. ESTIMATED:
    every level. Own random numbers (seed), so the leaves drawn are unchanged."""
    import texgen
    rng = np.random.default_rng(int(seed))
    n_ = texgen.noise(shape, size_m, rng, f_lo=1.0 / float(mass_m[1]), f_hi=1.0 / float(mass_m[0]), beta=1.6)
    n_ = n_ + 0.35 * texgen.noise(shape, size_m, rng, f_lo=1.0 / (0.6 * float(mass_m[0])), f_hi=3.0 / float(mass_m[0]), beta=1.2)
    n_ = (n_ - n_.mean()) / max(float(n_.std()), 1e-9)
    # light from above: the field's slope up the map (row 0 is the top of the face)
    g_ = (np.roll(n_, 1, 0) - np.roll(n_, -1, 0)) * 0.5
    g_ = g_ / max(float(g_.std()), 1e-9)
    t_ = np.tanh(0.8 * g_)
    up_ = float(light) if lift is None else float(lift)
    lit = 1.0 + np.where(t_ > 0, up_, float(light)) * t_
    low = 1.0 - float(deep) * np.clip((-n_ - 0.3) / 1.3, 0.0, 1.0) ** 1.2
    k_ = lit * low
    rgb = np.asarray(d["rgb"], float) * k_[..., None]
    out = dict(d)
    out["rgb"] = texgen.norm_rgb(rgb)
    if "height" in d and height_m:
        out["height"] = np.asarray(d["height"], float) + float(height_m) * np.clip(n_, -2.5, 2.5) / 2.5
    return out

if __name__ == "__main__":
    # Preview / standalone write: python pipeline/hedgeart.py <out dir> [--png]
    #   writes veg_hedge.dds and a materials.json holding only its entry (for tools/render_offline.py --textures),
    #   and with --png a preview veg_hedge.png. The lap's textures are made by pipeline/textures.py <section> (full run).
    import json
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import textures
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    a = atlas()
    textures.write_dds(out / "veg_hedge.dds", a)
    textures.write_dds(out / "s_leaf.dds", np.dstack([np.full((64, 64, 3), 0.12), np.zeros((64, 64))]))
    if "--png" in sys.argv:
        from PIL import Image
        Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGBA").save(out / "veg_hedge.png")
    e = texture_entry("veg_hedge", lambda *a_, **k_: None, textures.ALPHA_REF, textures.SHADERS)
    (out / "materials.json").write_text(json.dumps({"materials": {"veg_hedge": e}}, indent=1))
    print("wrote", out, {k: round(v, 3) for k, v in coverage().items()})
