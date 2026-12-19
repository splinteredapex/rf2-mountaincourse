"""Leaf-card trees: alpha-tested crown cards per species, as stock rFactor 2 tracks draw trees.

Two atlases (RGBA, cut out by the alpha test at 191 like Studio 397's own trees):
    veg_crowns    side-view crown silhouettes, 8 x 4 cells (4096 x 2048): one per species (22) plus a second
                  drawing of the 10 commonest (VARIANTS), mixed on each tree; trunk and branches carry
                  bark shading (crossed vertical cards, seen from any distance; the only thing drawn far away)
    veg_clusters  one round leaf cluster per broadleaf species (cards on the crown surface that give
                  volume close up; separate "TreesNear" objects with a short LOD distance)

    pipeline/textures.py writes the atlases (tree_atlases); pipeline/scenery.py places the cards
    (crown_cards). Leaves are drawn here procedurally (ours, CC0-equivalent).

Per tree: trunk (scenery's bark, 6 triangles) + 3 crossed silhouettes (12) in "Trees", and 6 surface
clusters (24, ash dieback 3) in "TreesNear". 40,000 trees = 0.7 M triangles beyond the near distance;
inside it only the trees within that distance add clusters.
"""
import math
from pathlib import Path

import numpy as np

import leafart
import texgen
from normals import card_normal

CELL = 512
GRID = 4          # 4 x 4 cells in a 2048 atlas
# Texture budget (config/materials.yaml settings.leaf_atlas_scale, set by pipeline/textures.py): the atlases are drawn at
# CELL x ATLAS_SCALE px a cell. Cells keep their place and padding as a share of the cell, so the UVs (CELL, PAD) and
# the geometry do not change; 1 = 512 px cells as before.
ATLAS_SCALE = 1
PAD = 6 / CELL

# June colours (sRGB 0-255): leaf palette (light, mid, dark), leaf size px, leaf aspect, density,
# crown outline. Leaf sizes are exaggerated so the clusters read at driving distance.
SPECIES = {
    "oak":          dict(pal=[(96, 122, 52), (72, 98, 40), (48, 70, 30)], leaf=8, asp=1.6, dens=0.95, outline="round"),
    "ash":          dict(pal=[(128, 148, 70), (100, 124, 54), (70, 92, 40)], leaf=6, asp=2.6, dens=0.75, outline="oval"),
    "ash_dying":    dict(pal=[(140, 150, 84), (112, 124, 64), (84, 92, 50)], leaf=6, asp=2.6, dens=0.32, outline="oval", twigs=True),
    "sycamore":     dict(pal=[(84, 114, 46), (62, 90, 36), (42, 64, 26)], leaf=9, asp=1.1, dens=0.95, outline="round"),
    "beech":        dict(pal=[(120, 152, 58), (92, 126, 44), (60, 90, 32)], leaf=7, asp=1.5, dens=0.95, outline="round"),
    "copper_beech": dict(pal=[(120, 64, 62), (92, 46, 48), (62, 32, 36)], leaf=7, asp=1.5, dens=0.95, outline="round"),
    "lime":         dict(pal=[(110, 140, 56), (84, 112, 44), (58, 82, 32)], leaf=8, asp=1.1, dens=0.9, outline="oval"),
    "cherry":       dict(pal=[(96, 104, 46), (74, 80, 38), (66, 48, 40)], leaf=7, asp=1.8, dens=0.85, outline="round"),
    "birch":        dict(pal=[(146, 160, 78), (116, 136, 58), (84, 104, 44)], leaf=5, asp=1.3, dens=0.6, outline="oval"),
    "hawthorn":     dict(pal=[(70, 98, 44), (54, 78, 34), (36, 56, 24)], leaf=5, asp=1.2, dens=1.0, outline="windswept"),
    "spruce":       dict(pal=[(58, 82, 62), (40, 62, 46), (26, 42, 32)], outline="cone", tiers=11),
    "douglas_fir":  dict(pal=[(64, 88, 56), (44, 66, 42), (28, 46, 30)], outline="cone", tiers=9),
    "larch":        dict(pal=[(122, 150, 72), (96, 124, 56), (68, 92, 42)], outline="cone", tiers=8, airy=True),
    "leylandii":    dict(pal=[(64, 92, 50), (46, 72, 38), (30, 52, 28)], outline="cone", tiers=16, dense=True),
    "pine":         dict(pal=[(70, 96, 70), (50, 74, 52), (32, 52, 36)], outline="umbrella"),
    # v12: more Manx species (ESTIMATED colours for early June)
    "horse_chestnut": dict(pal=[(88, 118, 50), (62, 92, 38), (40, 64, 28)], leaf=11, asp=1.4, dens=1.0, outline="dome",
                           flowers=(236, 232, 220), fl=0.03, flower_form="candle"),   # last candles of the year
    "alder":        dict(pal=[(66, 92, 44), (48, 72, 34), (32, 52, 26)], leaf=6, asp=1.1, dens=0.9, outline="narrow"),
    "willow":       dict(pal=[(132, 150, 98), (106, 126, 80), (78, 98, 62)], leaf=6, asp=4.0, dens=0.85, outline="weeping"),
    "rowan":        dict(pal=[(116, 144, 62), (88, 116, 48), (62, 88, 36)], leaf=4, asp=3.0, dens=0.7, outline="oval"),
    "holly":        dict(pal=[(46, 72, 38), (32, 54, 28), (20, 38, 20)], leaf=5, asp=1.6, dens=1.0, outline="narrow"),
    "elder":        dict(pal=[(96, 122, 56), (72, 98, 44), (50, 72, 32)], leaf=7, asp=2.0, dens=0.85, outline="windswept",
                         flowers=(226, 222, 190), fl=0.045),             # elderflower is out in June
    "monterey_cypress": dict(pal=[(56, 80, 46), (40, 62, 36), (26, 44, 26)], outline="umbrella", dense=True),
}
# Crown atlas: 8 x 4 cells of 512 px (4096 x 2048). Every species has one drawing; the common ones a second
# (variant 1) so neighbouring trees of a species differ in outline.
VARIANTS = ("oak", "ash", "sycamore", "beech", "lime", "hawthorn", "spruce", "douglas_fir", "pine", "birch")
CROWN_GX, CROWN_GY = 8, 4
CROWN_CELL = {k: i for i, k in enumerate([(s, 0) for s in SPECIES] + [(s, 1) for s in VARIANTS])}   # 32 cells
CLUSTER_CELL = {s: i for i, s in enumerate(s for s, v in SPECIES.items() if v["outline"] not in ("cone", "umbrella"))}
assert len(CROWN_CELL) <= CROWN_GX * CROWN_GY and len(CLUSTER_CELL) <= GRID * GRID


def cell_rect(i, gx=GRID, gy=GRID):
    c, r = i % gx, i // gx
    u0, u1 = (c + PAD) / gx, (c + 1 - PAD) / gx
    v1, v0 = 1 - (r + PAD) / gy, 1 - (r + 1 - PAD) / gy   # OBJ v up; image row 0 at the top
    return u0, v0, u1, v1


def crown_rect(species, variant=0):
    i = CROWN_CELL.get((species, variant), CROWN_CELL.get((species, 0), CROWN_CELL[("sycamore", 0)]))
    return cell_rect(i, CROWN_GX, CROWN_GY)


# ----------------------------------------------------------------------------- textures
def _leaves(mask, pal, leaf, asp, dens, rng, light):
    """Stamp leaves where mask > 0. Returns rgb (n,n,3) 0..1 and alpha (n,n)."""
    n = mask.shape[0]
    rgb = np.zeros((n, n, 3))
    cov = np.zeros((n, n))
    pal = np.array(pal) / 255.0
    ys, xs = np.nonzero(mask > 0.5)
    if not len(xs):
        return rgb, cov
    count = int(len(xs) / (leaf * leaf / asp) * 1.6 * dens)
    pick = rng.integers(0, len(xs), count)
    for j in pick:
        cx, cy = xs[j], ys[j]
        r = leaf * rng.uniform(0.7, 1.3)
        a = rng.uniform(0, np.pi)
        R = int(r) + 1
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
        u = (xx * np.cos(a) + yy * np.sin(a)) / r
        v = (-xx * np.sin(a) + yy * np.cos(a)) / (r / asp)
        m = u * u + v * v <= 1
        X, Y = cx + xx[m], cy + yy[m]
        ok = (X >= 0) & (X < n) & (Y >= 0) & (Y < n)
        X, Y = X[ok], Y[ok]
        # light from above and the outside of the crown; vein darker
        k = rng.choice(3, p=[0.3, 0.45, 0.25])
        col = pal[k] * (0.75 + 0.5 * light[Y, X])[:, None] * rng.uniform(0.9, 1.1)
        col = col * (1 - 0.12 * (np.abs(v[m][ok]) < 0.12))[:, None]
        rgb[Y, X] = col
        cov[Y, X] = 1
    return rgb, cov


def _blob_mask(n, rng, cx, cy, rx, ry, lumps=28, rough=0.22):
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    field = np.zeros((n, n))
    for _ in range(lumps):
        t = rng.uniform(0, 2 * np.pi)
        d = rng.uniform(0, 0.75)
        bx, by = cx + math.cos(t) * d * rx, cy + math.sin(t) * d * ry
        br = rng.uniform(0.25, 0.45) * min(rx, ry) * 1.3
        field += np.exp(-((xx - bx) ** 2 + (yy - by) ** 2) / (2 * br * br))
    edge = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    field *= np.clip(1.3 - edge, 0, 1)
    nz = texgen.noise((n, n), (1.0, 1.0), rng, f_lo=6, f_hi=60, beta=1.2)
    return (field + nz * rough * field.max() * 0.4) > field.max() * 0.35


def _light(n, mask_c=None):
    yy, xx = np.mgrid[0:n, 0:n] / n
    return np.clip(1.0 - yy * 0.9, 0, 1)        # brighter at the top (row 0)


# trunk and branch colour drawn on the crown cards, per species (matches the 3D trunk's bark family)
BARK_PX = {"birch": (196, 192, 182), "beech": (118, 116, 108), "copper_beech": (112, 108, 100), "rowan": (112, 108, 100),
           "holly": (108, 106, 98), "sycamore": (112, 102, 96), "cherry": (108, 66, 52), "pine": (92, 80, 70),
           "monterey_cypress": (88, 76, 66), "douglas_fir": (84, 72, 64)}   # 12 Dec: (128, 76, 50) and its kin read as orange poles (Glen Helen)


def _trunk(rgb, cov, n, base_x, base_y, top_y, colour, width):
    """Tapered main stem from the card's foot up into the crown."""
    col = np.array(colour) / 255.0
    for y in range(int(top_y), int(base_y)):
        t = (base_y - y) / max(base_y - top_y, 1)
        w = max(1.0, width * (1 - 0.6 * t))
        x0, x1 = int(base_x - w), int(base_x + w) + 1
        rgb[y, x0:x1] = col
        cov[y, x0:x1] = 1


def _barkify(rgb, mask, rng, n):
    """Bark on the drawn trunks and branches: vertical streaks, darker fissures, a lit side."""
    if not mask.any():
        return rgb
    streak = texgen.noise((n, n), (1.0, 1.0), rng, f_lo=20, f_hi=200, beta=1.0, aniso=(1, 0.12))
    fleck = texgen.noise((n, n), (1.0, 1.0), rng, f_lo=60, beta=0.6)
    xx = np.mgrid[0:n, 0:n][1]
    side = 0.92 + 0.16 * np.sin(xx * 0.9)          # alternating light across thin stems
    k = np.clip(0.82 + 0.22 * streak - 0.25 * np.clip(-streak - 0.8, 0, 1) + 0.05 * fleck, 0.45, 1.25) * side
    out = rgb.copy()
    out[mask] = rgb[mask] * k[mask][:, None]
    return out


def _branches(rgb, cov, rng, n, base_x, base_y, top_y, count=7, colour=(58, 48, 40), width=3):
    col = np.array(colour) / 255.0
    for _ in range(count):
        ang = rng.uniform(-0.55, 0.55) - np.pi / 2
        L = rng.uniform(0.3, 0.55) * (base_y - top_y)
        for t in np.linspace(0, 1, int(L)):
            x = base_x + math.cos(ang) * L * t + rng.normal(0, 0.4)
            y = base_y + math.sin(ang) * L * t
            wpx = max(1, int(width * (1 - t * 0.7)))
            xi, yi = int(x), int(y)
            rgb[max(yi - wpx, 0):yi + 1, max(xi - wpx // 2, 0):xi + wpx // 2 + 1] = col
            cov[max(yi - wpx, 0):yi + 1, max(xi - wpx // 2, 0):xi + wpx // 2 + 1] = 1


def _flowers(rgb, cov, rng, sp, light):
    f = np.array(sp["flowers"]) / 255.0
    ys, xs = np.nonzero(cov > 0)
    if not len(xs):
        return
    for j in rng.integers(0, len(xs), int(len(xs) * sp["fl"] / 30)):
        x, y = xs[j], ys[j]
        if light[y, x] > 0.3:
            r = int(rng.integers(2, 5))
            yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
            m = xx * xx + yy * yy <= r * r
            Y, X = np.clip(y + yy[m], 0, rgb.shape[0] - 1), np.clip(x + xx[m], 0, rgb.shape[1] - 1)
            rgb[Y, X] = f * rng.uniform(0.85, 1.02)
            cov[Y, X] = 1


LEAF_ART = True   # v16r look pass: crowns, clusters and shrubs composed from scanned leaves (pipeline/leafart.py);
                  # False = the v16q drawing (flat oval leaves), settings.leaf_art in config/materials.yaml


def crown_texture(name, rng, n=CELL, variant=0):
    sp = SPECIES[name]
    if LEAF_ART:
        if variant:
            rng = np.random.default_rng(rng.integers(1 << 30) + 77)
        return leafart.crown(name, sp, rng, n, variant, BARK_PX.get(name, (62, 52, 44)))
    rgb = np.zeros((n, n, 3))
    cov = np.zeros((n, n))
    light = _light(n)
    o = sp["outline"]
    bark = BARK_PX.get(name, (62, 52, 44))
    if variant:                                     # second drawing: a different build of the same species
        rng = np.random.default_rng(rng.integers(1 << 30) + 77)
    if o in ("round", "oval", "windswept", "dome", "narrow", "weeping"):
        rx = n * {"oval": 0.40, "narrow": 0.32, "dome": 0.48, "weeping": 0.47}.get(o, 0.47)
        ry = n * (0.46 if o != "dome" else 0.47)
        cx = n * (0.5 if o != "windswept" else 0.56)
        cy = n * 0.5
        trunk_top = 0.55 if o != "narrow" else 0.35
        if variant:                                 # older, high-crowned and lopsided: more trunk, gappier crown
            rx *= rng.uniform(0.72, 0.84)
            ry *= rng.uniform(0.74, 0.82)
            cx += n * rng.choice([-1, 1]) * rng.uniform(0.04, 0.08)
            cy = n * 0.05 + ry
            trunk_top = (cy + ry * 0.4) / n
        mask = _blob_mask(n, rng, cx, cy, rx, ry, lumps=28 if not variant else 34)
        if o == "dome":                             # horse chestnut: broad dome, flat-ish bottom
            mask &= np.mgrid[0:n, 0:n][0] < n * 0.86
        if o == "weeping":                          # willow: lower edge hangs in curtains
            yy, xx = np.mgrid[0:n, 0:n]
            hang = texgen.noise((n, n), (1.0, 1.0), rng, f_lo=10, f_hi=40, beta=1.0, aniso=(1, 0.05))
            curtain = ((xx - cx) / (rx * 0.92)) ** 2 + ((yy - cy) / (ry * 1.25)) ** 2 < 1
            mask |= (yy > cy) & curtain & (hang > 0.35)
        _trunk(rgb, cov, n, n * 0.5, n * 0.995, n * trunk_top, bark, n * 0.022)
        by = n * 0.98 if not variant else n * min(trunk_top + 0.05, 0.98)   # high crowns branch from the stem top
        if sp.get("twigs") or sp["dens"] < 0.8:
            _branches(rgb, cov, rng, n, n * 0.5, by, n * 0.1, count=12 if sp.get("twigs") else 7,
                      colour=(110, 104, 92) if sp.get("twigs") else bark, width=2)
        else:
            _branches(rgb, cov, rng, n, n * 0.5, by, n * 0.2, count=6, colour=bark)
        rgb = _barkify(rgb, cov > 0, rng, n)
        holes = texgen.noise((n, n), (1.0, 1.0), rng, f_lo=3, f_hi=25, beta=1.6) > (1.4 - 1.6 * (1 - sp["dens"]) - 0.35 * variant)
        lr, lc = _leaves(mask & ~holes, sp["pal"], sp["leaf"], sp["asp"], 1.0, rng, light)
        rgb = np.where(lc[..., None] > 0, lr, rgb)
        cov = np.maximum(cov, lc)
        if sp.get("flowers"):
            _flowers(rgb, lc, rng, sp, light)
            cov = np.maximum(cov, lc)
    elif o == "cone":
        tiers = sp["tiers"]
        yy, xx = np.mgrid[0:n, 0:n] + 0.5
        dx = np.abs(xx - n / 2)
        mask = np.zeros((n, n), bool)
        top_y, bot_y = n * 0.03, n * 0.97
        if sp.get("dense"):     # leylandii: one solid clipped cone
            half = (yy - top_y) / (bot_y - top_y) * n * 0.44
            mask = (dx < half) & (yy > top_y) & (yy < bot_y)
        else:
            if variant:
                tiers = int(tiers * rng.uniform(0.75, 0.9))
            for k in range(tiers):
                t = (k + 0.7) / tiers                      # 0 top .. 1 bottom
                y0 = top_y + (bot_y - top_y) * t
                half = n * (0.47 if not variant else 0.36) * (0.1 + 0.9 * t) * rng.uniform(0.85, 1.08)
                th = (bot_y - top_y) / tiers * (0.85 if not sp.get("airy") else 0.7)
                r_ = np.clip(dx / half, 0, 1)
                droop = th * 0.9 * r_ ** 1.5
                band = (dx < half) & (yy > y0 - th * (1 - 0.6 * r_) + droop * 0.3) & (yy < y0 + th * 0.35 + droop)
                mask |= band
        nz = texgen.noise((n, n), (1.0, 1.0), rng, f_lo=8, f_hi=80, beta=1.0)
        mask &= nz > (-0.3 if not sp.get("airy") else 0.2)
        _trunk(rgb, cov, n, n / 2, n * 0.995, top_y, BARK_PX.get(name, (78, 58, 44)), n * 0.012)
        rgb = _barkify(rgb, cov > 0, rng, n)
        lr, lc = _leaves(mask, sp["pal"], 3.5, 3.5, 1.4, rng, light)
        rgb = np.where(lc[..., None] > 0, lr, rgb)
        cov = np.maximum(cov, lc)
    elif o == "umbrella":   # Scots/Corsican pine, Monterey cypress: flat irregular crown on the upper card
        dense = sp.get("dense")
        cyy, ryy = (n * 0.42, n * 0.36) if dense else (n * 0.35, n * 0.28)
        if variant:
            cyy, ryy = n * 0.22, n * 0.17       # taller, older pine: small high crown
        mask = _blob_mask(n, rng, n * (0.5 if not variant else 0.46), cyy, n * 0.46, ryy, lumps=20 if not dense else 30)
        _trunk(rgb, cov, n, n * 0.5, n * 0.995, cyy, BARK_PX.get(name, (128, 76, 50)), n * 0.02)
        _branches(rgb, cov, rng, n, n * 0.5, n * 0.98, n * 0.3, count=5, colour=BARK_PX.get(name, (120, 72, 46)))
        rgb = _barkify(rgb, cov > 0, rng, n)
        lr, lc = _leaves(mask, sp["pal"], 4, 3.0, 1.2 if not dense else 1.6, rng, light)
        rgb = np.where(lc[..., None] > 0, lr, rgb)
        cov = np.maximum(cov, lc)
    return rgb, cov


def cluster_texture(name, rng, n=CELL):
    sp = SPECIES[name]
    if LEAF_ART:
        return leafart.cluster(name, sp, rng, n)
    light = np.clip(1.0 - np.mgrid[0:n, 0:n][0] / n * 0.7, 0, 1)
    mask = _blob_mask(n, rng, n / 2, n / 2, n * 0.46, n * 0.46, lumps=14, rough=0.3)
    holes = texgen.noise((n, n), (1.0, 1.0), rng, f_lo=3, f_hi=25, beta=1.6) > (1.5 - 1.8 * (1 - sp["dens"]))
    rgb, cov = _leaves(mask & ~holes, sp["pal"], sp["leaf"] * 1.6, sp["asp"], 1.0, rng, light)
    if sp.get("flowers"):
        _flowers(rgb, cov, rng, sp, light)
    return rgb, cov


def _dilate_colour(rgb, cov, steps=12):
    """Spread leaf colour into the transparent texels so mips and filtering don't fringe."""
    rgb = rgb.copy()
    have = cov > 0
    for _ in range(steps):
        acc = np.zeros_like(rgb)
        cnt = np.zeros(cov.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(np.roll(rgb * have[..., None], dy, 0), dx, 1)
            cnt += np.roll(np.roll(have, dy, 0), dx, 1)
        fill = (~have) & (cnt > 0)
        rgb[fill] = acc[fill] / cnt[fill][:, None]
        have = have | fill
    rgb[~have] = rgb[have].mean(0) if have.any() else 0.3
    return rgb


def atlas(kind, seed=7, only=None):
    """RGBA 0..1: 'crowns' (2048, 4096, 4), 8 x 4 cells; 'clusters' (2048, 2048, 4), 4 x 4 cells. only: draw just these
    cell indices, the rest left clear (T-060 test of the leaf-card boxes; each cell has its own random numbers)."""
    crowns = kind == "crowns"
    cells = CROWN_CELL if crowns else CLUSTER_CELL
    gx, gy = (CROWN_GX, CROWN_GY) if crowns else (GRID, GRID)
    n = CELL * int(ATLAS_SCALE)
    big = np.zeros((gy * n, gx * n, 4))
    for key, i in cells.items():
        if only is not None and i not in only:
            continue
        name, variant = key if crowns else (key, 0)
        # seed by species (not cell number) so adding species does not redraw the existing ones
        rng = np.random.default_rng(seed * 1000 + (list(SPECIES).index(name)) + (500 if not crowns else 0))
        rgb, cov = crown_texture(name, rng, n=n, variant=variant) if crowns else cluster_texture(name, rng, n=n)
        p = int(round(PAD * n))
        cov[:p], cov[-p:], cov[:, :p], cov[:, -p:] = 0, 0, 0, 0
        rgb = _dilate_colour(rgb, cov)
        c, r = i % gx, i // gx
        big[r * n:(r + 1) * n, c * n:(c + 1) * n, :3] = rgb
        big[r * n:(r + 1) * n, c * n:(c + 1) * n, 3] = cov
    return big


# ----------------------------------------------------------------------------- geometry
# Leaf-card trim (0.35.0, review-v0.34.0 finding 4, plan 5; scenery.leaf_card_trim): atlas -> {cell index: (fx0, fy0, fx1,
# fy1)}, the opaque part of each cell's drawing as shares of its rect (x left to right, y foot to top), plus a margin; read
# from data/atlas_trim.json (tools/atlas_trim.py). An alpha-tested card is shaded over its whole quad, so the clear
# margin round each drawing (a quarter of a crown card's area) is fill the GPU pays for nothing; a trimmed card covers
# the same opaque texels, with the same UVs, corner normals and vertex colours where it is cut (bilinear in the full card).
# Empty = no trim (as 0.34.0).
TRIM = {}
# Card hull (0.36, scenery.fill_rate.card_hull): atlas -> {cell index: {corner: (leg along x, leg along y, area)}}, the
# triangles off each corner of the trimmed box that hold no texel of the drawing (data/atlas_trim.json "cuts",
# tools/atlas_trim.py; a supporting line of the drawing's convex hull pushed out by the margin). HULL[0]: how many corners
# a card loses (the largest first; 0 = the trimmed rectangle, as 0.35). Each corner cut adds a triangle per face.
CUTS = {}
HULL = [0]


def trim_file(scenery_cfg):
    """The leaf-card trim file (repo-relative) the scenery config's drawings go with: scenery.crown_open.trim_file while
    crown_open is on (T-074: the open crowns sit inside their cells, so their boxes and corner cuts are their own), else
    scenery.leaf_card_trim.file (data/atlas_trim.json, the 0.39.1 drawings). Shared by pipeline/scenery.py (the cards),
    pipeline/textures.py (the build's stop on a stale box) and tools/atlas_trim.py --draw (which file it renews)."""
    sc = scenery_cfg or {}
    co = sc.get("crown_open") or {}
    if co.get("enabled", False) and co.get("trim_file"):
        return str(co["trim_file"])
    return str((sc.get("leaf_card_trim") or {}).get("file", "data/atlas_trim.json"))


def load_trim(path):
    """Fill TRIM (and CUTS) from data/atlas_trim.json; empty when the file is missing."""
    import json
    TRIM.clear()
    CUTS.clear()
    path = Path(path)
    if path.exists():
        for atlas_, d in (json.loads(path.read_text(encoding="utf-8")).get("atlases") or {}).items():
            TRIM[atlas_] = {int(k): tuple(float(x) for x in v) for k, v in (d.get("cells") or {}).items()}
            CUTS[atlas_] = {int(k): {c_: tuple(float(x) for x in v_) for c_, v_ in v.items()}
                            for k, v in (d.get("cuts") or {}).items()}
    return TRIM


def _cuts_of(atlas_, rect, gx, gy):
    """The corner cuts of the cell `rect` lies in, HULL[0] largest first, as [(corner, a, b)] in geometry shares (a mirrored
    rect's left and right swapped), or None."""
    k = HULL[0]
    cells = CUTS.get(atlas_)
    if k <= 0 or not cells:
        return None
    u0, v0, u1, v1 = rect
    i = int(min(u0, u1) * gx + 1e-6) + gx * int((1.0 - max(v0, v1)) * gy + 1e-6)
    c = cells.get(i)
    if not c:
        return None
    best = sorted(((v_[2], k_, v_[0], v_[1]) for k_, v_ in c.items() if v_[2] > 0), reverse=True)[:k]
    flip = {"bl": "br", "br": "bl", "tl": "tr", "tr": "tl"}
    return [(flip[k_] if u0 > u1 else k_, a_, b_) for _, k_, a_, b_ in best]


def card_outline(trim, cuts=None):
    """The kept outline of a card in (fx, fy) shares, counter-clockwise from the foot's left: the trim box, minus each
    corner cut (corner, leg along x, leg along y)."""
    fx0, fy0, fx1, fy1 = trim
    cut = {k_: (a_, b_) for k_, a_, b_ in (cuts or [])}
    out = []
    for k_, (x_, y_), (sx, sy) in (("bl", (fx0, fy0), (1, 1)), ("br", (fx1, fy0), (-1, 1)), ("tr", (fx1, fy1), (-1, -1)),
                                   ("tl", (fx0, fy1), (1, -1))):
        if k_ not in cut:
            out.append((x_, y_))
            continue
        a_, b_ = cut[k_]
        p_x, p_y = (x_ + sx * a_, y_), (x_, y_ + sy * b_)
        out.extend([p_y, p_x] if k_ in ("bl", "tr") else [p_x, p_y])
    return out


def _trim_of(atlas_, rect, gx, gy):
    """The trim of the cell `rect` lies in (geometry shares, a mirrored rect's x flipped), or None."""
    cells = TRIM.get(atlas_)
    if not cells:
        return None
    u0, v0, u1, v1 = rect
    i = int(min(u0, u1) * gx + 1e-6) + gx * int((1.0 - max(v0, v1)) * gy + 1e-6)
    t = cells.get(i)
    if t is None:
        return None
    fx0, fy0, fx1, fy1 = t
    return (1.0 - fx1, fy0, 1.0 - fx0, fy1) if u0 > u1 else t


def _card(mesh, P, centre, right, up, w, h, rect, zoff=0.0, mass=None, up_weight=1.0, tint=None, trim=None, cuts=None,
          round_k=None):
    """Double-sided vertical/tilted quad, centre at the bottom-middle when zoff=0 else centred.
    Shading (12 Dec, pipeline/normals.py card_normal): each face keeps its own normal, turned part of the way
    out from `mass` (world point: the middle of the crown or clump; default the card's own foot) and up by
    up_weight, so the cards of one crown or clump are lit more alike.
    trim: (fx0, fy0, fx1, fy1) shares of the card kept (TRIM); UVs, normals and a per-corner tint as on the full card.
    cuts: corners cut off the trimmed box ([(corner, a, b)], _cuts_of): the card is then a 5-8 sided polygon.
    round_k: how far the normals turn toward "out of the mass and up" (normals.card_normal; None = scenery.card_round)."""
    u0, v0, u1, v1 = rect
    c = np.asarray(centre, float)
    a = c - right * w / 2 + up * zoff * h
    b = c + right * w / 2 + up * zoff * h
    world = [a, b, b + up * h, a + up * h]
    uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    nrm = np.cross(right, up)
    nrm = nrm / max(np.linalg.norm(nrm), 1e-9)
    if trim is None:
        pts = [P(*q) for q in world]
        for sgn in (1.0, -1.0):
            mesh.face(pts, nrm * sgn, uv, tint=tint, vn=card_normal(world, c if mass is None else mass, up_weight, nrm * sgn, round_k))
        return
    fr = card_outline(trim, cuts)

    def bl(q, fx, fy):                                   # bilinear over the full card's corners (a, b, top b, top a)
        q = [np.asarray(x_, float) for x_ in q]
        return (q[0] * (1 - fx) + q[1] * fx) * (1 - fy) + (q[3] * (1 - fx) + q[2] * fx) * fy

    world_t = [bl(world, fx, fy) for fx, fy in fr]
    pts = [P(*q) for q in world_t]
    uv_t = [tuple(bl(uv, fx, fy)) for fx, fy in fr]
    tint_t = tint
    if isinstance(tint, list) and len(tint) == 4:
        tint_t = [tuple(float(x_) for x_ in bl(tint, fx, fy)) for fx, fy in fr]
    for sgn in (1.0, -1.0):
        vn = card_normal(world, c if mass is None else mass, up_weight, nrm * sgn, round_k)
        vn_t = []
        for fx, fy in fr:
            n_ = bl(vn, fx, fy)
            vn_t.append(n_ / max(np.linalg.norm(n_), 1e-9))
        mesh.face(pts, nrm * sgn, uv_t, tint=tint_t, vn=vn_t)


def fork_share(species, first_only=False, low=False):
    """Highest fork (the stem's top) leafart.crown_v2 can draw on a crown card of this species, as a share of the card's
    height from its foot, or None for a species it does not draw (cones, pines, palms). The fork stands F["fork"] x
    0.8-1.2 of the crown's height above the crown's foot: on the first drawing the crown fills 0.04-0.96 of the cell
    (0.08-0.92 for a dome), on the second it is 0.77-0.87 of the cell from 0.04 down. first_only: the card shows only
    the first drawing (crown_cards full). The 3D trunk goes this high when the cards paint no stem (review-v0.32.0 4)."""
    F = leafart.FORM.get(species)
    if F is None or SPECIES.get(species, {}).get("outline") in ("cone", "umbrella"):
        return None
    fk = float(F["fork"]) * 1.2
    if low and leafart.FORM_V3[0] and (species, 1) in CROWN_CELL:
        # tree form v3's second drawing (leaves to the foot, leafart.V3 LOW_FORK): the crown fills 0.03-0.98 of the cell
        return 0.03 + 0.95 * fk * float(leafart.V3["LOW_FORK"])
    first = max(0.04 + 0.92 * fk, 0.08 + 0.84 * fk)
    second = max(1 - (0.04 + 2 * r * 0.84) + 2 * r * 0.94 * fk for r in (0.46, 0.42))
    return first if (first_only or (species, 1) not in CROWN_CELL) else max(first, second)


def _card_tint(tint, nr, trng):
    """The tree's tint with this card's own small hue wander (form v2 hue_card), or the tint as it is."""
    t = tuple(tint) if tint is not None else (1.0, 1.0, 1.0)
    h = float(nr.get("hue_card", 0.0) or 0.0)
    if h <= 0 or trng is None:
        return t
    d = float(trng.normal(0.0, h))
    return (min(t[0] * (1 + d), 1.0), t[1], min(t[2] * (1 - 1.5 * d), 1.0))


# Open crowns (T-074, scenery.crown_open; set by pipeline/scenery.py). Chris's drive of 0.39.1: "Trees look like interlocking
# slats now." SEEN in the stills (Braddan 2,287 m R, Ballaspur 12,717 m R, Glen Helen 13,870 m R): straight vertical steps
# in tone across the crowns, where two crossed crown cards meet. Each card was lit by its own face normal (turned only
# scenery.card_round, 0.45, toward the crown's middle) and took its own hue (form v2 hue_card), so the two sides of the
# line where the cards cross differ. CROWN_ROUND: the crown cards' turn instead (None = card_round, as 0.39.1); at about 1 and
# over the cards of one crown are lit as one rounded mass and agree where they cross. CROWN_HUE False: every card of a
# crown takes the tree's own tint (the per-card draw is still made, so nothing else on the tree moves).
CROWN_ROUND = [None]
CROWN_HUE = [True]


def _mirrored(rect):
    u0, v0, u1, v1 = rect
    return u1, v0, u0, v1


def crown_cards(far_mesh, near_mesh, P, rng, species, cx, cy, z, h, rad, cb, top, clusters=None, full=False, floor=None,
                near=None, cards=3, keep_clusters=None, drawing=None):
    """Crown of one tree. far_mesh: silhouettes (always drawn); near_mesh: clusters (or None). clusters: how many
    cluster cards (default 6; more for trees beside the road, makeover #9).
    full (item 5, 12 Dec): every silhouette is the species' full drawing, leaves down to the card's foot; the second
    drawing (an older, high-crowned tree: a third of the card bare stem) made roadside trees read as balls on poles.
    floor: no cluster card may hang below this height (a crown lifted clear of the carriageway).
    near (near-road trees, 14 Dec; scenery.near_trees): a dict for a tree within reach of the road, or None (as before).
        road: heading of the road beside the tree (radians, east = 0). The three silhouettes stand at 30, 90 and 150
              degrees to it, so none is edge-on to a rider looking along the road (with a random turn, one card in
              three was within 15 degrees of edge-on on the approach: review-v0.20.0 "crown card planes").
        rng: the tree's own generator (mirroring, tint), so the scenery's shared draws are not shifted.
        mirror: each card's drawing mirrored at random (left-right), so neighbouring trees of a species differ.
        tint: (r, g, b) vertex tint of this tree's cards and clusters (crowns too regular, too lime).
        face: (east, north) unit vector toward the approaching rider; the clusters turn face_w of the way to it.
        shade (form v2, 15 Dec): (foot, top) value of each silhouette's lower and upper corners (the crown dark beneath);
        cl_shade: (low, high) value of a cluster by the height of its corners in the crown; hue_card: per-card hue wander
        (one mass yellower, the next bluer). All vertex colour, times tint.
    cards (0.36, scenery.fill_rate.deep_crowns): 2 = two silhouettes at right angles instead of three at 60 degrees (a third
        less card area seen from any side). keep_clusters (scenery.fill_rate.deep_clusters): draw only the first this many
        clusters. Both draw the same random numbers as the full tree, so nothing else in the scenery moves.
    drawing (T-015, scenery.tree_kinds): every card shows this drawing of the species (1 = tree form v3's woodland-edge
        drawing, leaves to the foot) where the species has it; None = as before (full, or the two mixed)."""
    sp = SPECIES.get(species) or SPECIES["sycamore"]
    o = sp["outline"]
    if o == "cone":
        base, height, width = z + 0.3, top - z - 0.3, rad * 2.1
    elif o == "umbrella":
        base, height, width = cb - (top - cb) * 0.6, (top - cb) * 1.6, rad * 2.2
    else:
        base, height, width = cb - 0.2, (top - cb) + 0.4, rad * 2.15
    a0 = rng.uniform(0, np.pi)
    nr = near or {}
    trng = nr.get("rng")
    tint = nr.get("tint")
    if nr.get("road") is not None:
        a0 = float(nr["road"]) + np.pi / 6 + (trng.uniform(-0.12, 0.12) if trng is not None else 0.0)
    up = np.array([0.0, 0.0, 1.0])
    nv = 2 if (species, 1) in CROWN_CELL else 1
    v0 = int(rng.integers(0, nv))
    for k in range(3):
        a = a0 + k * np.pi / (2 if cards == 2 else 3)
        right = np.array([math.cos(a), math.sin(a), 0.0])
        rect = crown_rect(species, 0 if full else (v0 + k) % nv if k < 2 else v0)    # mix both drawings on one tree
        if drawing is not None:
            rect = crown_rect(species, drawing if (species, drawing) in CROWN_CELL else 0)
        if nr.get("mirror") and trng is not None and trng.random() < 0.5:
            rect = _mirrored(rect)
        ct = _card_tint(tint, nr, trng)
        if not CROWN_HUE[0]:
            ct = tuple(tint) if tint is not None else (1.0, 1.0, 1.0)
        if nr.get("shade") is not None:
            lo_, hi_ = nr["shade"]
            ct = [tuple(min(c_ * k_, 1.0) for c_ in ct) for k_ in (lo_, lo_, hi_, hi_)]
        w_k, h_k = width * rng.uniform(0.86, 1.1), height * rng.uniform(0.95, 1.04)
        if k >= cards:
            continue
        _card(far_mesh, P, (cx, cy, base), right, up, w_k, h_k, rect,
              mass=(cx, cy, (cb + top) / 2), up_weight=0.45, tint=ct if (tint is not None or nr.get("shade") is not None) else None,
              trim=_trim_of("veg_crowns", rect, CROWN_GX, CROWN_GY), cuts=_cuts_of("veg_crowns", rect, CROWN_GX, CROWN_GY),
              round_k=CROWN_ROUND[0])
    if near_mesh is None or species not in CLUSTER_CELL:
        return
    crect = cell_rect(CLUSTER_CELL[species])                      # 4 x 4 atlas
    n = 3 if species == "ash_dying" else (clusters or 6)
    mid = np.array([cx, cy, (cb + top) / 2])
    ry = (top - cb) / 2
    for j_cl in range(n):
        t = rng.uniform(0, 2 * np.pi)
        el = rng.uniform(-0.75, 0.9)                              # some hang below the middle (v16q: none below -0.3; balls on poles)
        d = np.array([math.cos(t) * math.cos(el), math.sin(t) * math.cos(el), math.sin(el)])
        pos = mid + d * np.array([rad, rad, ry]) * 0.72
        right = np.array([-math.sin(t), math.cos(t), 0.0])
        upv = np.cross(d, right)
        upv /= np.linalg.norm(upv) + 1e-9
        if nr.get("face") is not None:
            # near-road tree: each cluster turned part of the way toward the rider coming up the road, so the ones at
            # the crown's sides are not seen edge-on, as pale smeared strips (Glen Helen render, 14 Dec)
            f3 = np.array([nr["face"][0], nr["face"][1], 0.0])
            n_ = d + float(nr.get("face_w", 1.2)) * f3
            n_ /= np.linalg.norm(n_) + 1e-9
            right = np.cross([0.0, 0.0, 1.0], n_)
            if np.linalg.norm(right) > 1e-6:
                right /= np.linalg.norm(right)
                upv = np.cross(n_, right)
        s = rad * rng.uniform(0.65, 1.2)
        if floor is not None:
            s = min(s, max((top - floor) * 0.9, 1.0))
            pos[2] = max(pos[2], floor + s * 0.5)
        rc = _mirrored(crect) if (nr.get("mirror") and trng is not None and trng.random() < 0.5) else crect
        ct = tint
        if nr.get("cl_shade") is not None:
            lo_, hi_ = nr["cl_shade"]
            base_t = _card_tint(tint, nr, trng)
            span = max(top - cb, 0.5)
            zs = (pos[2] - 0.5 * s * upv[2], pos[2] + 0.5 * s * upv[2])
            ks = [lo_ + (hi_ - lo_) * float(np.clip((z_ - cb) / span, 0.0, 1.0)) for z_ in zs]
            ct = [tuple(min(c_ * k_, 1.0) for c_ in base_t) for k_ in (ks[0], ks[0], ks[1], ks[1])]
        if keep_clusters is not None and j_cl >= keep_clusters:
            continue
        _card(near_mesh, P, pos, right, upv, s, s, rc, zoff=-0.5, mass=mid, up_weight=0.45, tint=ct,
              trim=_trim_of("veg_clusters", rc, GRID, GRID), cuts=_cuts_of("veg_clusters", rc, GRID, GRID))


# ----------------------------------------------------------------------------- shrubs
# Low moorland and bank shrubs as crossed cut-out cards (atlas veg_shrubs). Two drawings per look so
# neighbouring clumps differ; early-June colours (race fortnight): gorse mostly over with a few late
# flowers, heather not yet in bloom, bracken fresh green and still unfurling.
SHRUBS = {
    "gorse":        dict(pal=[(66, 86, 40), (46, 66, 32), (30, 46, 24)], leaf=3.2, asp=4.0, dome=0.62),
    "gorse_flower": dict(pal=[(66, 86, 40), (46, 66, 32), (30, 46, 24)], leaf=3.2, asp=4.0, dome=0.62,
                         flowers=(226, 188, 46), fl=0.10),
    "heather":      dict(pal=[(96, 92, 60), (76, 74, 50), (54, 54, 40)], leaf=2.2, asp=3.0, dome=0.42),
    "bracken":      dict(pal=[(132, 156, 62), (104, 130, 48), (74, 98, 36)], fronds=True),
    # 12 Dec (item 5: banks as the films show them). What the 2023 onboard has on the lowland sod hedges besides gorse
    # and bracken: long June grass with seed heads on every face (15,100 m left; 54,800 m right), fuchsia in flower
    # (Manx hedges, from late May), bramble arching out of the top, and hawthorn left to grow (20,700 m right).
    # Our own drawings from the CC0 leaf scans; colours ESTIMATED from the film frames.
    "grass":        dict(pal=[(122, 158, 62), (94, 132, 48), (66, 100, 38)], blades=True, seed=(170, 158, 100)),
    "fuchsia":      dict(pal=[(74, 104, 50), (56, 84, 40), (38, 60, 30)], leaf=3.0, asp=1.8, dome=0.86,
                         flowers=(176, 30, 62), fl=0.07),
    "bramble":      dict(pal=[(84, 110, 52), (62, 88, 40), (42, 64, 30)], leaf=4.0, asp=1.3, dome=0.66, arch=True),
    "hawthorn":     dict(pal=[(74, 102, 46), (56, 82, 36), (38, 58, 26)], leaf=3.0, asp=1.2, dome=0.95),   # the may is over by race week
}
SHRUB_CELL = {(s, k): i for i, (s, k) in enumerate((s, k) for s in SHRUBS for k in range(2))}   # 16 cells: the 4 x 4 atlas is full
assert len(SHRUB_CELL) <= GRID * GRID


def _fronds(n, rng, pal):
    """Bracken: arching stems from the ground with paired leaflets, tips curling."""
    rgb, cov = np.zeros((n, n, 3)), np.zeros((n, n))
    pal = np.array(pal) / 255.0
    for _ in range(rng.integers(14, 20)):
        x0 = n * rng.uniform(0.3, 0.7)
        ang = rng.uniform(-1.0, 1.0)
        L = n * rng.uniform(0.4, 0.75)
        pts = []
        for t in np.linspace(0, 1, int(L)):
            a = -np.pi / 2 + ang * t * 1.4                     # leans outward as it rises
            pts.append((x0 + math.cos(a) * L * t * 0.7, n * 0.99 + math.sin(a) * L * t * (1 - 0.35 * t * t)))
        pts = np.array(pts)
        col_k = rng.integers(0, 3)
        for j, (x, y) in enumerate(pts):
            xi, yi = int(x), int(y)
            if 0 <= xi < n and 0 <= yi < n:
                rgb[yi, max(xi - 1, 0):xi + 1] = pal[2] * 0.8
                cov[yi, max(xi - 1, 0):xi + 1] = 1
            t = j / len(pts)
            if t > 0.3 and j % 9 == 0:                         # leaflets, shorter toward the tip
                ll = n * 0.07 * (1 - t) ** 0.7 + 3
                d = pts[min(j + 2, len(pts) - 1)] - pts[max(j - 2, 0)]
                d /= np.linalg.norm(d) + 1e-9
                nrm = np.array([-d[1], d[0]])
                for side in (1, -1):
                    for s in np.linspace(0, 1, int(ll)):
                        p = np.array([x, y]) + side * nrm * ll * s + d * ll * 0.25 * s
                        w = 2 if s < 0.6 else 1
                        xi, yi = int(p[0]), int(p[1])
                        if 0 <= xi < n - w and 0 <= yi < n - w:
                            rgb[yi:yi + w, xi:xi + w] = pal[col_k] * (0.85 + 0.3 * (1 - y / n))
                            cov[yi:yi + w, xi:xi + w] = 1
    return rgb, cov


def shrub_texture(look, rng, n=CELL):
    sp = SHRUBS[look]
    if LEAF_ART:
        return leafart.shrub(look, sp, rng, n)
    if sp.get("fronds"):
        return _fronds(n, rng, sp["pal"])
    d = sp["dome"]
    cy = n * (1 - d * 0.55)
    mask = _blob_mask(n, rng, n * 0.5, cy, n * 0.47, n * d * 0.75, lumps=22, rough=0.35)
    yy, xx = np.mgrid[0:n, 0:n] / n
    mask &= ((xx - 0.5) / 0.5) ** 2 + ((yy * n - cy) / (n * d * 0.85)) ** 2 < 1   # no stray leaves in the air
    mask[int(n * 0.985):] = False
    light = np.clip((1 - yy) / d, 0, 1)
    rgb, cov = _leaves(mask, sp["pal"], sp["leaf"], sp["asp"], 1.5, rng, light)
    if sp.get("flowers"):
        f = np.array(sp["flowers"]) / 255.0
        ys, xs = np.nonzero(cov > 0)
        for j in rng.integers(0, len(xs), int(len(xs) * sp["fl"] / 6)):
            x, y = xs[j], ys[j]
            if light[y, x] > 0.35:
                rgb[y:y + 2, x:x + 2] = f * rng.uniform(0.85, 1.05)
    return rgb, cov


def shrub_atlas(seed=11):
    n = CELL * int(ATLAS_SCALE)
    big = np.zeros((GRID * n, GRID * n, 4))
    for (look, k), i in SHRUB_CELL.items():
        rgb, cov = shrub_texture(look, np.random.default_rng(seed * 100 + i), n=n)
        p = int(round(PAD * n))
        cov[:p], cov[-p:], cov[:, :p], cov[:, -p:] = 0, 0, 0, 0
        rgb = _dilate_colour(rgb, cov)
        c, r = i % GRID, i // GRID
        big[r * n:(r + 1) * n, c * n:(c + 1) * n, :3] = rgb
        big[r * n:(r + 1) * n, c * n:(c + 1) * n, 3] = cov
    return big


# Long-grass cards (look "grass") at most this tall, their width scaled down with them (scenery.grass_card_max_m; set by
# Scenery). The atlas cell is a few broad blades filling the card, so a 0.5-1.0 m card drew blades a hand wide and a
# metre long ("giant grass-blade cards", capture review 0.19.2 WP2: Creg-ny-Baa to Brandish, 13-17 km). None = as 0.19.2.
GRASS_MAX_M = [None]


def _grass_cap(look, h, r):
    cap = GRASS_MAX_M[0]
    if cap is None or look != "grass" or h <= cap:
        return h, r
    return float(cap), r * float(cap) / h


def shrub_cards(mesh, P, rng, look, x, y, z, h, r, cards=None, tint=None):
    """One clump: 3 fanned cards (4 for wide clumps), each with its own drawing of the look, pushed a little off
    the centre and leaning out, so the clump has body from every side instead of a crossed X (makeover #14).
    cards: how many (2 for the small clumps that stand thick on a bank face: item 5, 12 Dec)."""
    look = look if look in SHRUBS else "gorse"
    h, r = _grass_cap(look, h, r)
    a0 = rng.uniform(0, np.pi)
    k = cards or (4 if r > 1.1 else 3)
    for j in range(k):
        a = a0 + j * np.pi / k + rng.uniform(-0.15, 0.15)
        right = np.array([math.cos(a), math.sin(a), 0.0])
        nrm = np.array([-right[1], right[0], 0.0])
        side = 1.0 if j % 2 == 0 else -1.0
        off = nrm * side * r * rng.uniform(0.12, 0.28)            # off the centre line
        up = np.array([0.0, 0.0, 1.0]) + nrm * side * rng.uniform(0.12, 0.30)   # leaning out
        up /= np.linalg.norm(up)
        rect = cell_rect(SHRUB_CELL[(look, int(rng.integers(0, 2)))])
        _card(mesh, P, (x + off[0], y + off[1], z - 0.12), right, up, 2 * r * rng.uniform(0.8, 1.05), h * 1.15 + 0.12, rect,
              mass=(x, y, z - 0.12), up_weight=1.3, tint=tint)


def bank_clump(mesh, P, rng, look, x, y, z, h, r, out, slope=0.0):
    """One clump growing on a bank's face (item 5, 12 Dec): two cards. One stands along the bank, leaning out a little;
    one stands across it, facing along the road, its foot following the face down toward the road (`slope`, radians
    below level; 0 at the foot, on the verge), so no card hangs in the air over a steep face with a straight-cut
    foot, as the fanned cards of shrub_cards did. out: unit vector (east, north) from the bank toward the road."""
    look = look if look in SHRUBS else "grass"
    h, r = _grass_cap(look, h, r)
    out3 = np.array([out[0], out[1], 0.0])
    along = np.array([-out[1], out[0], 0.0])
    up = np.array([0.0, 0.0, 1.0])
    a = rng.uniform(-0.35, 0.35)                                   # turned a little, so a row of clumps is not a fence
    ca, sa = math.cos(a), math.sin(a)
    al2, out2 = along * ca + out3 * sa, out3 * ca - along * sa
    lean = up + out3 * rng.uniform(0.10, 0.30)
    lean /= np.linalg.norm(lean)
    rect = cell_rect(SHRUB_CELL[(look, int(rng.integers(0, 2)))])
    _card(mesh, P, (x, y, z - 0.10), al2, lean, 2 * r * rng.uniform(0.85, 1.1), h * 1.1 + 0.10, rect)
    down = out2 * math.cos(slope) - up * math.sin(slope)           # across the face, falling toward the road
    rect = cell_rect(SHRUB_CELL[(look, int(rng.integers(0, 2)))])
    c = np.array([x, y, z]) + along * rng.uniform(-0.3, 0.3) * r
    _card(mesh, P, c - up * 0.10, down, up, 2 * r * rng.uniform(0.8, 1.0), h * 1.15 + 0.10, rect)

