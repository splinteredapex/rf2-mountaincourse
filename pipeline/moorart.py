"""The Mountain's low plants as cut-out card art (atlas veg_moor; Mountain look v2, 13 Dec 2026).

Chris, 13 Dec: "Over the mountain, the landscape and nearby gorse/shrubbery etc looks underwhelming". The moor clumps
were the lowland shrub atlas (veg_shrubs: leafy blobs from leaf scans, straight lime grass blades), so the open moor
read as dark balls on a lawn (evaluation-20261213 3.2). This module draws the moor's own plants, every blade and twig
by our code (no photo, no copied art), as the 2023 onboard shows them in race week (s_42500-s_54000):

    tussock   purple moor-grass / tufted hair-grass: arching blades, green at the heart, last year's straw outside,
              a few seed heads standing above (June)
    rush      soft rush: stiff upright dark-green stems, brown tips
    heather   ling, not yet in flower: a low twiggy mound, dark olive-brown with lighter new shoots
    bracken   fresh fronds, still unfurling in places
    gorse     dark spiny mass with a few late flowers
    bilberry  low bright-green mound of small leaves
    fringe    long grass with seed heads as a strip that tiles along its length (the verge fringe ribbon)

Atlas 2048 x 2048, RGBA: rows 0-2 hold twelve 512 px cells (CELLS), the bottom 512 px two strips 2048 x 256 (STRIPS)
that run the full width so a ribbon quad maps u 0..1 and the next quad carries on. SEEN: which plants stand where
and their June colours (2023 onboard 42.5-54 km). ESTIMATED: every shape, size and colour level.
"""
import math

import numpy as np

SIZE = 2048
CELL = 512
GRID = 4
PAD = 6 / CELL
CELLS = ["tussock_a", "tussock_b", "tussock_c", "rush_a",
         "rush_b", "heather_a", "heather_b", "heather_c",
         "bracken_a", "bracken_b", "gorse_a", "bilberry_a"]
LOOKS = {"tussock": ["tussock_a", "tussock_b", "tussock_c"], "rush": ["rush_a", "rush_b"],
         "heather": ["heather_a", "heather_b", "heather_c"], "bracken": ["bracken_a", "bracken_b"],
         "gorse": ["gorse_a"], "bilberry": ["bilberry_a"]}
# share of the cell's height the plant fills (the card is drawn this much taller than the plant)
FILL = {"tussock": 0.92, "rush": 0.95, "heather": 0.62, "bracken": 0.85, "gorse": 0.78, "bilberry": 0.55}
STRIPS = ["fringe_straw", "fringe_green"]
STRIP_H = 256

# Colours of the drawn plants, by palette (config/materials.yaml moor_art.palette). "v2" = as 0.19.2. "film" (capture
# review 0.19.2 WP5/WP6: the moor read lime, the tussocks and the fringe bright yellow-green, c028_001, c026_015): the
# 2023 and 2025 onboards' moor grass at 46.9, 51.2, 52.2 and 53.3 km is tawny straw over olive, green only at the
# heart and on the verge; measured vegetation sRGB about 122, 117, 84 (saturation 0.31; Mountain look v2). The tips
# move from lime (118, 132, 70: G-R +14, saturation 0.47) to olive-straw, more of last year's dead blades stand in each
# tussock, the fringe's green strip is the verge's straw-green. SEEN: the hues (films). ESTIMATED: every level.
PALETTES = {
    "v2": {"tussock": dict(base=(52, 70, 34), tip=(118, 132, 70), dead=(0.45, 0.65), straw=(168, 152, 104)),
           "rush": dict(base=(40, 58, 30), tip=(74, 96, 46)),
           "fringe_straw": dict(base=(54, 74, 34), tip=(112, 132, 64), dead=0.55, straw=(170, 156, 108)),
           "fringe_green": dict(base=(54, 74, 34), tip=(96, 128, 52), dead=0.3, straw=(150, 146, 96))},
    "film": {"tussock": dict(base=(58, 66, 38), tip=(126, 122, 78), dead=(0.62, 0.80), straw=(166, 150, 106)),
             "rush": dict(base=(46, 58, 34), tip=(80, 92, 52)),
             "fringe_straw": dict(base=(58, 70, 38), tip=(122, 124, 74), dead=0.65, straw=(168, 154, 110)),
             "fringe_green": dict(base=(56, 72, 38), tip=(108, 120, 66), dead=0.4, straw=(152, 144, 100))},
}
# "film2" (14 Dec, the moor colour pass; config/materials.yaml texture_budget.items.moor_film): "film" with the verge
# fringe darker and greener. MEASURED: the 2023 film's near verge at 44,000-55,000 averages sRGB 128, 121, 87 (G/R 0.95);
# the 0.26.0 render's verge strip 162-184, 159-181, 106-148 (the flat sward in full sun plus the straw ribbon). SEEN:
# green blades with straw seed heads at the tarmac. ESTIMATED: the levels (about a tenth darker, less dead straw).
PALETTES["film2"] = dict(PALETTES["film"],
                         fringe_straw=dict(base=(56, 68, 36), tip=(112, 116, 70), dead=0.55, straw=(150, 140, 98)),
                         fringe_green=dict(base=(54, 70, 36), tip=(100, 116, 62), dead=0.35, straw=(140, 134, 92)))
PAL = dict(PALETTES["v2"])


def cell_rect(name):
    i = CELLS.index(name)
    c, r = i % GRID, i // GRID
    u0, u1 = (c + PAD) / GRID, (c + 1 - PAD) / GRID
    v1, v0 = 1 - (r + PAD) / GRID, 1 - (r + 1 - PAD) / GRID    # OBJ v up; image row 0 at the top
    return u0, v0, u1, v1


def strip_rect(name):
    """u 0..1 along the strip, v over its height (a little padding off the top and bottom)."""
    k = STRIPS.index(name)
    y0 = 3 * CELL + k * STRIP_H
    p = 3 / SIZE
    return 0.0, 1 - (y0 + STRIP_H) / SIZE + p, 1.0, 1 - y0 / SIZE - p


def _c(*rgb):
    return np.array(rgb, float) / 255.0


def _stamp(rgb, cov, hgt, xs, ys, cols, rad, order_h, wrap_x=False):
    """Stamp discs of radius rad (px, per point) at (xs, ys) with colours cols (N,3), painter's order by order_h."""
    h, w = cov.shape
    o = np.argsort(order_h, kind="stable")
    xs, ys, cols, rad, order_h = xs[o], ys[o], cols[o], rad[o], order_h[o]
    R = int(np.ceil(rad.max()))
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            m = dx * dx + dy * dy <= rad * rad + 0.25
            if not m.any():
                continue
            xi = np.round(xs[m]).astype(int) + dx
            yi = np.round(ys[m]).astype(int) + dy
            if wrap_x:
                xi %= w
                ok = (yi >= 0) & (yi < h)
            else:
                ok = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
            rgb[yi[ok], xi[ok]] = cols[m][ok]
            cov[yi[ok], xi[ok]] = 1.0
            hgt[yi[ok], xi[ok]] = order_h[m][ok]


def _blades(w, h, rng, n, base_x, base_y, ang_sd, length, droop, width, col_base, col_tip, dead, col_dead, seed=0.0,
            seed_col=None, wrap_x=False, stiff=False, len_pow=1.0, len_mod=None):
    """Grass-like blades from the bottom: each a curve from (bx, by) leaning `ang` from vertical, arching over by
    `droop` (more for the leaning ones), tapering from `width` px. Returns rgb, cov (h, w)."""
    rgb = np.zeros((h, w, 3))
    cov = np.zeros((h, w))
    hgt = np.zeros((h, w))
    K = 220
    t = np.linspace(0, 1, K)[None, :]
    bx = base_x(n)[:, None]
    by = base_y(n)[:, None]
    ang = rng.normal(0, ang_sd, n)[:, None]
    L = (length[0] + (length[1] - length[0]) * rng.random(n) ** len_pow)[:, None] * h
    if len_mod is not None:                                 # taller and shorter stretches along x (a ragged top line)
        L = L * len_mod(bx)
    dr = droop * (0.4 + np.abs(ang) / max(ang_sd, 1e-6)) * rng.uniform(0.6, 1.4, (n, 1)) * (0.25 if stiff else 1.0)
    a = ang + np.sign(ang + 1e-6) * dr * t ** 1.5           # bends over away from the heart
    dxs = np.sin(a) * L / K
    dys = -np.cos(a) * L / K
    xs = bx + np.cumsum(dxs, 1)
    ys = by + np.cumsum(dys, 1)
    is_dead = rng.random(n) < dead
    cb = np.where(is_dead[:, None], col_dead * 0.75, col_base) * rng.uniform(0.85, 1.12, (n, 1))
    ct = np.where(is_dead[:, None], col_dead * rng.uniform(0.95, 1.12, (n, 1)), col_tip * rng.uniform(0.85, 1.12, (n, 1)))
    cols = cb[:, None, :] + (ct - cb)[:, None, :] * (t[..., None] ** 0.8)
    rad = (width * (1 - 0.75 * t) * 0.5 * rng.uniform(0.8, 1.2, (n, 1))).clip(0.5, None)
    order = rng.random((n, 1)) + t * 0.05
    _stamp(rgb, cov, hgt, xs.ravel(), ys.ravel(), cols.reshape(-1, 3), rad.ravel(), order.ravel(), wrap_x)
    if seed > 0 and seed_col is not None:                   # seed heads on the tallest, straightest stems
        m = (rng.random(n) < seed)
        for i in np.flatnonzero(m):
            k = int(K * rng.uniform(0.72, 0.95))
            hx, hy = xs[i, k:], ys[i, k:]
            sx = np.repeat(hx, 3) + rng.normal(0, 1.6, len(hx) * 3)
            sy = np.repeat(hy, 3) + rng.normal(0, 0.8, len(hy) * 3)
            sc = np.tile(seed_col * rng.uniform(0.85, 1.1), (len(sx), 1))
            _stamp(rgb, cov, hgt, sx, sy, sc, np.full(len(sx), 0.9), np.full(len(sx), 2.0), wrap_x)
    return rgb, cov


def _shade_y(rgb, cov, lo=0.72):
    """Darker toward the foot (the plant shades itself)."""
    h = rgb.shape[0]
    y = np.arange(h)[:, None, None] / h
    ys = np.where(cov.any(1))[0]
    if not len(ys):
        return rgb
    top, bot = ys.min() / h, ys.max() / h
    f = np.clip((y - top) / max(bot - top, 1e-6), 0, 1)
    return rgb * (1 - (1 - lo) * f ** 1.4)


def tussock(rng, n=CELL):
    pt = PAL["tussock"]
    straw = _c(*pt["straw"]) * rng.uniform(0.92, 1.05)
    rgb, cov = _blades(n, n, rng, int(rng.integers(700, 900)),
                       lambda k: n * 0.5 + rng.normal(0, n * 0.08, k), lambda k: n * 0.985 - rng.uniform(0, n * 0.03, k),
                       0.62, (0.30, 0.80), 1.2, 3.4, _c(*pt["base"]), _c(*pt["tip"]), rng.uniform(*pt["dead"]), straw,
                       seed=0.025, seed_col=_c(132, 112, 92))
    return _shade_y(rgb, cov, 0.62), cov


def rush(rng, n=CELL):
    rgb, cov = _blades(n, n, rng, int(rng.integers(160, 220)),
                       lambda k: n * 0.5 + rng.normal(0, n * 0.06, k), lambda k: n * 0.985 - rng.uniform(0, n * 0.02, k),
                       0.22, (0.55, 0.95), 0.25, 3.0, _c(*PAL["rush"]["base"]), _c(*PAL["rush"]["tip"]), 0.12, _c(120, 104, 70),
                       seed=0.10, seed_col=_c(104, 82, 52), stiff=True)
    return _shade_y(rgb, cov, 0.7), cov


def _dome_mask(n, rng, top_frac, width_frac, lumps=14):
    yy, xx = np.mgrid[0:n, 0:n] / n
    cx = 0.5
    prof = np.zeros(n)
    x = np.arange(n) / n
    for _ in range(lumps):
        c0 = rng.uniform(0.5 - width_frac / 2.4, 0.5 + width_frac / 2.4)
        s = rng.uniform(0.12, 0.26)
        prof = np.maximum(prof, rng.uniform(0.5, 1.0) * np.exp(-((x - c0) / s) ** 2))
    prof *= np.clip(1 - ((x - cx) / (width_frac / 2 + 0.04)) ** 2, 0, 1) ** 0.5
    top = 1 - prof * top_frac                                  # image row of the top edge (0..1)
    return yy >= top[None, :]


def _twigs(mask, rng, pal, n_twig, length_px, width, ang_sd, flowers=None, fl=0.0, dots=None, dot_share=0.0):
    n = mask.shape[0]
    rgb = np.zeros((n, n, 3))
    cov = np.zeros((n, n))
    hgt = np.zeros((n, n))
    ys, xs = np.nonzero(mask)
    pick = rng.integers(0, len(xs), n_twig)
    x0, y0 = xs[pick].astype(float), ys[pick].astype(float)
    K = 10
    t = np.linspace(0, 1, K)[None, :]
    ang = rng.normal(0, ang_sd, n_twig)[:, None]
    L = rng.uniform(*length_px, n_twig)[:, None]
    px = x0[:, None] + np.sin(ang) * L * t
    py = y0[:, None] - np.cos(ang) * L * t
    k = rng.choice(len(pal), n_twig)
    light = 1 - (y0 - y0.min()) / max(np.ptp(y0), 1)       # lighter on top
    cols = (pal[k] * (0.78 + 0.35 * light[:, None]) * rng.uniform(0.85, 1.1, (n_twig, 1)))[:, None, :].repeat(K, 1)
    order = (light[:, None] + 0.3 * rng.random((n_twig, 1))) + t * 0.01
    inside = mask[np.clip(py[:, :1], 0, n - 1).astype(int), np.clip(px[:, :1], 0, n - 1).astype(int)].repeat(K, 1)
    inside &= mask[np.clip(py + 6, 0, n - 1).astype(int), np.clip(px, 0, n - 1).astype(int)]   # ragged: twigs poke out a little
    _stamp(rgb, cov, hgt, px[inside], py[inside], cols[inside], np.full(int(inside.sum()), width), order[inside])
    if dots is not None and dot_share > 0:                     # small leaves / new shoots on the outside
        m = rng.random(len(xs)) < dot_share
        lt = 1 - (ys[m] - ys.min()) / max(np.ptp(ys), 1)
        m2 = rng.random(m.sum()) < lt ** 1.5
        dx, dy = xs[m][m2].astype(float), ys[m][m2].astype(float)
        kc = rng.choice(len(dots), len(dx))
        _stamp(rgb, cov, hgt, dx, dy, dots[kc] * rng.uniform(0.9, 1.1, (len(dx), 1)), np.full(len(dx), 1.2),
               np.full(len(dx), 3.0))
    if flowers is not None and fl > 0:
        cy, cx = np.nonzero(cov > 0)
        sel = rng.integers(0, len(cx), int(len(cx) * fl / 8))
        lt = 1 - (cy[sel] - cy.min()) / max(np.ptp(cy), 1)
        sel = sel[rng.random(len(sel)) < lt]
        _stamp(rgb, cov, hgt, cx[sel].astype(float), cy[sel].astype(float), np.tile(flowers, (len(sel), 1)),
               np.full(len(sel), 1.6), np.full(len(sel), 4.0))
    return rgb, cov


def heather(rng, n=CELL):
    mask = _dome_mask(n, rng, rng.uniform(0.50, 0.62), rng.uniform(0.80, 0.95))
    pal = np.array([_c(92, 86, 58), _c(114, 106, 70), _c(74, 70, 50), _c(102, 98, 62)])   # v2a renders: black shapes at 0.7x
    rgb, cov = _twigs(mask, rng, pal, 26000, (5, 16), 1.1, 0.5, dots=np.array([_c(118, 124, 70), _c(102, 110, 60)]),
                      dot_share=0.05)
    return _shade_y(rgb, cov, 0.62), cov


def gorse(rng, n=CELL):
    mask = _dome_mask(n, rng, rng.uniform(0.70, 0.80), 0.92, lumps=18)
    pal = np.array([_c(56, 76, 36), _c(72, 96, 44), _c(44, 60, 30)])
    rgb, cov = _twigs(mask, rng, pal, 30000, (6, 14), 1.0, 0.9, flowers=_c(222, 186, 48), fl=0.05)
    return _shade_y(rgb, cov, 0.6), cov


def bilberry(rng, n=CELL):
    mask = _dome_mask(n, rng, 0.52, 0.9, lumps=16)
    pal = np.array([_c(86, 116, 46), _c(104, 134, 56), _c(68, 94, 38)])
    rgb, cov = _twigs(mask, rng, pal, 16000, (3, 7), 1.6, 1.2)
    return _shade_y(rgb, cov, 0.62), cov


def bracken(rng, n=CELL):
    import trees
    pal = [(118, 146, 58), (94, 122, 46), (66, 90, 34)]
    rgb, cov = trees._fronds(n, rng, pal)
    return _shade_y(rgb, cov, 0.7), cov


def _ragged(x, w, rng):
    """A length factor 0.55..1.0 along a strip, periodic in w (so the strip still tiles): tufts and gaps in the top line
    (v2 renders, 51,000 R: a strip of even height read as a board)."""
    ph = rng.uniform(0, 2 * np.pi, 4)
    f = sum(np.sin(2 * np.pi * kk * x / w + ph[j]) / (j + 1) for j, kk in enumerate((3, 7, 13, 23)))
    return 0.775 + 0.225 * np.tanh(f)


def fringe(rng, green=False, w=SIZE, h=STRIP_H):
    """Long verge grass as a strip that tiles along x: straw-over-green blades with seed heads (2023 onboard 49,000 R,
    53,500 L: long straw grass with seed heads to the tarmac)."""
    pf = PAL["fringe_green" if green else "fringe_straw"]
    straw = _c(*pf["straw"])
    rgb, cov = _blades(w, h, rng, int(w * (2.2 if not green else 2.0)),
                       lambda k: rng.uniform(0, w, k), lambda k: h * 0.99 - rng.uniform(0, h * 0.04, k),
                       0.35, (0.25, 1.0), 0.6, 3.0, _c(*pf["base"]), _c(*pf["tip"]),
                       pf["dead"], straw, seed=0.06, seed_col=_c(136, 118, 92), wrap_x=True,
                       len_pow=1.8, len_mod=lambda x: _ragged(x, w, rng))
    return _shade_y(rgb, cov, 0.6), cov


DRAW = {"tussock": tussock, "rush": rush, "heather": heather, "bracken": bracken, "gorse": gorse, "bilberry": bilberry}


def atlas(seed=29, palette="v2"):
    """RGBA float 0..1, 2048 x 2048. palette: a key of PALETTES ("v2" = as 0.19.2)."""
    import trees
    PAL.clear()
    PAL.update(PALETTES.get(palette, PALETTES["v2"]))
    big = np.zeros((SIZE, SIZE, 4))
    for i, name in enumerate(CELLS):
        look = name.rsplit("_", 1)[0]
        rgb, cov = DRAW[look](np.random.default_rng(seed * 100 + i))
        p = int(PAD * CELL)
        cov[:p], cov[-p:], cov[:, :p], cov[:, -p:] = 0, 0, 0, 0
        rgb = trees._dilate_colour(rgb, cov)
        c, r = i % GRID, i // GRID
        big[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL, :3] = rgb
        big[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL, 3] = cov
    for k, name in enumerate(STRIPS):
        rgb, cov = fringe(np.random.default_rng(seed * 100 + 50 + k), green=name.endswith("green"))
        cov[:3], cov[-2:] = 0, 0
        rgb = trees._dilate_colour(rgb, cov)
        y0 = 3 * CELL + k * STRIP_H
        big[y0:y0 + STRIP_H, :, :3] = rgb
        big[y0:y0 + STRIP_H, :, 3] = cov
    return big


# ----------------------------------------------------------------------------- cards (pipeline/scenery.py places them)
# Plant sizes [height m], [half-width m] by look (ESTIMATED from the 2023 onboard: tussocks knee-high and wide, heather
# low and wide, rush upright, gorse the tallest).
SIZES = {"tussock": ((0.30, 0.60), (0.28, 0.55)), "heather": ((0.15, 0.35), (0.35, 0.80)), "rush": ((0.50, 0.90), (0.20, 0.40)),
         "bilberry": ((0.15, 0.30), (0.30, 0.60)), "bracken": ((0.40, 0.80), (0.30, 0.60)), "gorse": ((0.60, 1.20), (0.50, 0.90))}


def _quad(mesh, P, a, b, up_h, rect, tint_foot, tint_top, face_n, mass, double=True, up_weight=1.3):
    """A vertical (or leaning) card from foot corners a, b with top at a + up_h, b + up_h (world, metres)."""
    from normals import card_normal
    u0, v0, u1, v1 = rect
    world = [a, b, b + up_h, a + up_h]
    pts = [P(*q) for q in world]
    uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    tints = [tint_foot, tint_foot, tint_top, tint_top]
    for sgn in ((1.0, -1.0) if double else (1.0,)):
        mesh.face(pts, face_n * sgn, uv, tint=tints, vn=card_normal(world, mass, up_weight, face_n * sgn))


def clump(m0, m1, P, rng, look, x, y, z, h, r, tint, foot=0.62, facing=None, cards=2):
    """One moor plant: LOD0 `cards` crossed double-sided cards (4 triangles each) into m0; LOD1 one single-sided card
    facing `facing` (unit (e, n) toward the riders who see it, the way they come) into m1 (2 triangles), or nothing when
    m1 is None. tint: the ground patch colour the plant takes (r, g, b); the card's foot is `foot` of it (the plant's
    own shade where it meets the ground, in place of a shadow: MoorCover casts none)."""
    names = LOOKS[look]
    fill = FILL[look]
    H = h / fill
    t_top = tuple(float(c) for c in tint)
    t_foot = tuple(float(c) * foot for c in tint)
    a0 = rng.uniform(0, np.pi)
    base = np.array([x, y, z - 0.06])
    mass = (x, y, z + h * 0.4)
    upv = np.array([0.0, 0.0, 1.0])
    for j in range(cards):
        a = a0 + j * np.pi / cards + rng.uniform(-0.2, 0.2)
        right = np.array([math.cos(a), math.sin(a), 0.0])
        nrm = np.array([-right[1], right[0], 0.0])
        w = 2 * r * rng.uniform(0.85, 1.1)
        lean = nrm * rng.uniform(-0.08, 0.08) * H
        off = nrm * rng.uniform(-0.1, 0.1) * r
        rect = cell_rect(names[int(rng.integers(0, len(names)))])
        _quad(m0, P, base + off - right * w / 2, base + off + right * w / 2, upv * H * rng.uniform(0.92, 1.08) + lean,
              rect, t_foot, t_top, nrm, mass)
    if m1 is not None:
        f = np.array([facing[0], facing[1], 0.0]) if facing is not None else np.array([1.0, 0.0, 0.0])
        right = np.array([f[1], -f[0], 0.0])
        w = 2 * r * 1.05
        rect = cell_rect(names[int(rng.integers(0, len(names)))])
        _quad(m1, P, base - right * w / 2, base + right * w / 2, upv * H, rect, t_foot, t_top, f, mass, double=False)


def mound(m0, m1, P, rng, look, x, y, z, h, r, tint, foot=0.62, facing=None, parts=3, cards=3):
    """A gorse bush as a few overlapping lobes (Gooseneck, 14 Dec; Chris: the gorse on the right bank read as flat,
    faceted blobs). One wide low card pair drew a dome with a straight-edged silhouette that turned to a thin pale
    sliver edge-on; the 2023 onboard (852-858 s) shows gorse as lumpy masses of several rounded heads. LOD0: a central
    lobe (the full height, 0.7 of the spread) and parts - 1 lower lobes set round it, each `cards` crossed cards at
    180/cards degrees (2 per lobe: 3 per lobe drew more edge-on pale slivers); LOD1: one card of the whole bush, as
    clump. Triangles: parts x cards x 4 at LOD0 (Gooseneck 3 x 2 = 24, clump 8). ESTIMATED: lobe sizes and placing."""
    clump(m0, None, P, rng, look, x, y, z, h, r * 0.7, tint, foot=foot, cards=cards)
    a0 = rng.uniform(0, 2 * np.pi)
    for k in range(max(0, int(parts) - 1)):
        a = a0 + k * 2 * np.pi / max(1, int(parts) - 1) + rng.uniform(-0.5, 0.5)
        d = r * rng.uniform(0.35, 0.55)
        clump(m0, None, P, rng, look, x + math.cos(a) * d, y + math.sin(a) * d, z, h * rng.uniform(0.6, 0.85),
              r * rng.uniform(0.45, 0.6), tint, foot=foot, cards=cards)
    if m1 is not None:
        clump(None, m1, P, rng, look, x, y, z, h, r, tint, foot=foot, facing=facing, cards=0)


def ribbon(mesh, P, pts, z, heights, toward, strip, tint_foot, tint_top, lean_m=0.10, u_per_m=0.5, u_start=0.0,
           v_from=0.0):
    """A run of long-grass strip quads standing on pts (n, 2) at ground heights z (n,), each `heights` tall (n,), facing
    the road (`toward` (n, 2) unit vectors from the grass to the road) and leaning a little away from it. Single-sided:
    the riders see it from the road. UVs run along the strip (u_per_m strips a metre) and wrap: the strip tiles.
    u_start: the u to begin at (a run cut into pieces carries on where the last piece stopped). v_from: the share of the strip's height left off at its foot (0 = the whole strip). Returns the u reached."""
    u0, v0, u1, v1 = strip_rect(strip)
    v0 = v0 + float(v_from) * (v1 - v0)     # T-134: the strip's solid base left out (the card starts in the blades)
    uu = float(u_start)
    upv = np.array([0.0, 0.0, 1.0])
    for i in range(len(pts) - 1):
        a = np.array([pts[i, 0], pts[i, 1], z[i] - 0.05])
        b = np.array([pts[i + 1, 0], pts[i + 1, 1], z[i + 1] - 0.05])
        L = float(np.linalg.norm(b[:2] - a[:2]))
        if L < 0.05:
            continue
        if uu > 32:
            uu = 0.0
        ua, ub = uu, uu + L * u_per_m
        uu = ub
        ta = np.array([toward[i, 0], toward[i, 1], 0.0])
        tb = np.array([toward[i + 1, 0], toward[i + 1, 1], 0.0])
        world = [a, b, b + upv * heights[i + 1] - tb * lean_m, a + upv * heights[i] - ta * lean_m]
        world[2] = b + upv * heights[i + 1] - tb * lean_m
        world[3] = a + upv * heights[i] - ta * lean_m
        n_ = (ta + tb) / 2
        n_ = n_ / max(np.linalg.norm(n_), 1e-9)
        vn = [(n_ * 0.55 + upv * 0.8) / np.linalg.norm(n_ * 0.55 + upv * 0.8)] * 4
        mesh.face([P(*q) for q in world], n_, [(ua, v0), (ub, v0), (ub, v1), (ua, v1)],
                  tint=[tint_foot[i], tint_foot[i + 1], tint_top[i + 1], tint_top[i]], vn=vn)
    return uu


# ----------------------------------------------------------------------------- patches (review-v0.28.0 finding 2)
# The plants stood as evenly spaced dots (a uniform scatter: "polka dots", r_46960, r_50420, r_52060); the 2023 film
# (1036.8, 1044.5, 1075.0 s) shows a continuous straw sward with the darker plants in patches of a few metres. A smooth
# world-space field (sum of plane waves of 3-25 m, unit standard deviation) thresholded softly gives a keep probability:
# candidates are drawn 1/share times as dense and kept by it, so the count stays as before and the plants gather in
# patches with open sward between. ESTIMATED: the wavelengths, share and edge softness.
_prng = np.random.default_rng(20261214)
_PD = _prng.normal(size=(16, 2))
_PD /= np.linalg.norm(_PD, axis=1, keepdims=True)
_PP = _prng.uniform(0, 2 * np.pi, 16)
_PU = _prng.uniform(0, 1, 16)


def patch_field(xy, waves_m=(3.0, 25.0), seed=0):
    """(N, 2) world metres -> (N,) smooth field of about unit standard deviation, features waves_m[0]-waves_m[1] across.
    seed shifts the phases (independent patterns for different plant sets)."""
    xy = np.asarray(xy, float).reshape(-1, 2)
    lo, hi = float(waves_m[0]), float(waves_m[1])
    w = np.exp(np.log(lo) + (np.log(hi) - np.log(lo)) * _PU)
    ph = xy @ _PD.T / w * 2 * np.pi + _PP + seed * 1.618
    return np.sin(ph).sum(1) / np.sqrt(8.0)


def patch_keep(xy, share, soft=0.6, waves_m=(3.0, 25.0), seed=0):
    """Keep probability 0..1 at each point: 1 inside the patches (about `share` of the ground), 0 between, a soft edge."""
    from scipy.stats import norm
    t = norm.ppf(1.0 - float(share))
    return np.clip((patch_field(xy, waves_m, seed) - t) / float(soft) + 0.5, 0.0, 1.0)


def foot_of(look, foot):
    """The darkened foot of a card, lighter for the low dark plants (heather, bilberry: their texture is dark already;
    v2a renders drew them as black shapes)."""
    return min(1.0, foot + (0.18 if look in ("heather", "bilberry", "gorse") else 0.0))
