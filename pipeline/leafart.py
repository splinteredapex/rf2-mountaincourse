"""Foliage drawn from scanned leaves (look pass, v16r): every crown, leaf cluster, shrub, hedge face and hedge
fringe is composed by us from single-leaf photo scans (ambientCG "LeafSet" atlases, CC0; credited in
docs/textures.md and docs/photo-sources.md), stamped at their real size in depth layers with baked shade:
dark leaves deep in the crown, lit ones on the outside of each bough, sky showing between the boughs.

Why: v16q drew each leaf as a flat ellipse 20-30 cm across in three colours, on round crowns ("budget polygonal
bushes that look like they belong on a gameboy", Chris 11 Dec; captures drive_20261211_2129 c009_011, c010_027).

Leaf scans are looked for in LEAF_DIRS (private/photo_textures/leaves/<asset>/, fetched by
`python pipeline/textures.py fetch --only leaves`). Without them (the cloud) a leaf shape drawn by code is
used, so the build never fails; the look is then estimated only.
"""
import math
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

import texgen

ROOT = Path(__file__).resolve().parents[1]
LEAF_DIRS = [ROOT / "private/photo_textures/leaves", ROOT / "work/look/leafsets"]
ROTS = 16

# species or use -> (ambientCG asset, real length of one scanned piece in metres). ESTIMATED lengths (typical
# June leaf sizes); the asset is the nearest leaf shape among the CC0 scans, not always the same species.
LEAF_SET = {
    "oak": ("LeafSet016", 0.10), "ash": ("LeafSet005", 0.10), "ash_dying": ("LeafSet005", 0.10),
    "sycamore": ("LeafSet010", 0.14), "beech": ("LeafSet014", 0.08), "copper_beech": ("LeafSet014", 0.08),
    "lime": ("LeafSet004", 0.09), "cherry": ("LeafSet001", 0.09), "birch": ("LeafSet001", 0.05),
    "hawthorn": ("LeafSet016", 0.045), "spruce": ("LeafSet019", 0.30), "douglas_fir": ("LeafSet019", 0.32),
    "larch": ("LeafSet019", 0.26), "leylandii": ("LeafSet019", 0.22), "pine": ("LeafSet019", 0.30),
    "horse_chestnut": ("LeafSet005", 0.20), "alder": ("LeafSet024", 0.08), "willow": ("LeafSet013", 0.10),
    "rowan": ("LeafSet005", 0.07), "holly": ("LeafSet024", 0.06), "elder": ("LeafSet022", 0.09),
    "monterey_cypress": ("LeafSet019", 0.25),
    "gorse": ("LeafSet019", 0.14), "gorse_flower": ("LeafSet019", 0.14), "heather": ("LeafSet019", 0.08),
    "bracken": ("LeafSet019", 0.55),
    "fuchsia": ("LeafSet001", 0.05), "bramble": ("LeafSet022", 0.08), "grass": ("LeafSet013", 0.30),
    "hedge": ("LeafSet016", 0.045), "hedge2": ("LeafSet024", 0.05), "hedge3": ("LeafSet001", 0.05),
}
ASSETS = sorted({v[0] for v in LEAF_SET.values()})

_cache = {}


def find_set(asset):
    for d in LEAF_DIRS:
        f = d / asset
        col = next(iter(sorted(f.glob("*olor.jpg")) + sorted(f.glob("*olor.png"))), None) if f.exists() else None
        opa = next(iter(sorted(f.glob("*pacity.jpg")) + sorted(f.glob("*pacity.png"))), None) if f.exists() else None
        if col and opa:
            return col, opa
    return None


def have_photos():
    return all(find_set(a) for a in ASSETS)


def _drawn_leaf(asp=1.8, n=96):
    """Fallback leaf (no scans on this machine): a pointed oval with a midrib and veins."""
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    w = (1 - yy ** 2) ** 0.8 / asp
    m = np.abs(xx) < w
    shade = 0.9 + 0.1 * np.cos(xx * 9) - 0.25 * (np.abs(xx) < 0.03) - 0.1 * (np.abs(((yy * 6) % 1) - np.abs(xx) * 1.2) < 0.06)
    rgb = np.stack([0.42 * shade, 0.55 * shade, 0.25 * shade], -1)
    return [np.dstack([rgb, m.astype(float)])]


def scans(asset):
    """The single leaves (or sprays) of one atlas: list of RGBA float arrays, cropped, colour bled past the edge."""
    if asset in _cache:
        return _cache[asset]
    from scipy import ndimage
    found = find_set(asset)
    if not found:
        _cache[asset] = _drawn_leaf(3.0 if asset == "LeafSet013" else 1.7)
        return _cache[asset]
    col = np.asarray(Image.open(found[0]).convert("RGB"), float) / 255
    opa = np.asarray(Image.open(found[1]).convert("L"), float) / 255
    lab, n = ndimage.label(opa > 0.5)
    out = []
    big = max(ndimage.sum(opa > 0.5, lab, range(1, n + 1)))
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        m = lab[sl] == k
        if m.sum() < 0.12 * big:
            continue
        m2 = ndimage.binary_erosion(m, iterations=2)          # the scan's dark rim
        rgb = col[sl].copy()
        rgb[~m2] = rgb[m2].mean(0)
        out.append(np.dstack([rgb, m2.astype(float)]))
    _cache[asset] = out or _drawn_leaf()
    return _cache[asset]


def sprites(asset, length_px, rng_seed=0):
    """Rotated, resized stamps of an atlas's leaves: list (per leaf) of ROTS (rgb (h,w,3) with mean 1, mask (h,w))."""
    key = (asset, round(float(length_px), 1))
    if key in _cache:
        return _cache[key]
    out = []
    for s in scans(asset):
        h, w = s.shape[:2]
        k = length_px / max(h, w)
        im = Image.fromarray((np.clip(s, 0, 1) * 255).astype(np.uint8), "RGBA")
        mean = s[..., :3][s[..., 3] > 0.5].mean(0)
        per = []
        for r in range(ROTS):
            q = im.rotate(360.0 * r / ROTS, resample=Image.BICUBIC, expand=True)
            q = q.resize((max(2, int(round(q.width * k))), max(2, int(round(q.height * k)))), Image.BOX if k < 0.5 else Image.BILINEAR)
            a = np.asarray(q, float) / 255
            mask = a[..., 3] > 0.45
            if not mask.any():
                mask[a.shape[0] // 2, a.shape[1] // 2] = True
            per.append((a[..., :3] / mean, mask))
        out.append(per)
    _cache[key] = out
    return out


class Canvas:
    """RGB + coverage + a depth map (0 back .. 1 front) that leaves are stamped into; wrap=True for seamless tiles."""

    def __init__(self, h, w, wrap=False):
        self.rgb = np.zeros((h, w, 3))
        self.cov = np.zeros((h, w))
        self.depth = np.zeros((h, w))
        self.wrap = wrap
        self.ids = None             # form v2: which stamp (leaf) wrote each texel, when set to an int array
        self.nid = 0

    def stamp(self, spr, cx, cy, colour, depth=1.0):
        rgb, mask = spr
        h, w = mask.shape
        H, W = self.cov.shape
        x0, y0 = int(cx) - w // 2, int(cy) - h // 2
        if self.wrap:
            ys = np.arange(y0, y0 + h)[:, None]
            xs = (np.arange(x0, x0 + w) % W)[None, :]
            Y, X = np.broadcast_arrays(ys % H if self.wrap != "x" else ys, xs)
            Y, X = Y[mask], X[mask]
            if self.wrap == "x":
                ok = (Y >= 0) & (Y < H)
                Y, X = Y[ok], X[ok]
                self.rgb[Y, X] = (rgb * colour)[mask][ok]
                self.cov[Y, X] = 1
                self.depth[Y, X] = depth
                return
            self.rgb[Y, X] = rgb[mask] * colour
            self.cov[Y, X] = 1
            self.depth[Y, X] = depth
            return
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
        if xa >= xb or ya >= yb:
            return
        m = mask[ya - y0:yb - y0, xa - x0:xb - x0]
        self.rgb[ya:yb, xa:xb][m] = (rgb[ya - y0:yb - y0, xa - x0:xb - x0] * colour)[m]
        self.cov[ya:yb, xa:xb][m] = 1
        self.depth[ya:yb, xa:xb][m] = depth
        if self.ids is not None:
            self.nid += 1
            self.ids[ya:yb, xa:xb][m] = self.nid


LIGHT = np.array([-0.25, -0.80, 0.55]) / np.linalg.norm([-0.25, -0.80, 0.55])   # image x right, y down, z to the eye


def _leaf_colour(pal, rng, shade):
    """One leaf's colour: a palette entry, a little hue wander, the bough's shade; a few pale (underside, sunlit through)."""
    k = rng.choice(3, p=[0.30, 0.45, 0.25])
    c = pal[k] * rng.uniform(0.90, 1.10)
    if rng.random() < 0.07:
        c = c * np.array([1.22, 1.18, 0.95])
    return c * shade


def bough(cv, spr, pal, rng, cx, cy, rx, ry, z, dens=1.0, top=1.0, ragged=0.28, relief=1.0):
    """One bough of leaves: an ellipsoid lit from above, leaves stamped dark-first so the lit ones lie on top.
    z -1 (far side of the crown) .. 1 (near side) dims it; top 0..1 scales the light (lower boughs are shaded).
    relief 0..1: how much of the dome's own light-to-rim shading is kept (1 = as drawn since v16; under 1 the
    leaves keep their leaf-to-leaf variation but the bough no longer reads as a lit ball)."""
    mask0 = spr[0][0][1]
    leaf_area = max(mask0.sum() * 0.8, 4.0)
    n = int(np.pi * rx * ry / leaf_area * 2.6 * dens)
    if n <= 0:
        return
    t = rng.uniform(0, 2 * np.pi, n)
    lobes = 1 + ragged * (np.sin(3 * t + rng.uniform(0, 6.3)) * 0.6 + np.sin(7 * t + rng.uniform(0, 6.3)) * 0.4)
    d = rng.uniform(0, 1, n) ** 0.62 * lobes * np.where(rng.random(n) < 0.06, rng.uniform(1.0, 1.35, n), 1.0)   # thinner toward the rim, a few strays
    dx, dy = np.cos(t) * d, np.sin(t) * d
    nz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0.02, 1))
    lam = np.clip(dx * LIGHT[0] + dy * LIGHT[1] + nz * LIGHT[2], 0, 1)
    s_dome = 0.46 + 0.74 * lam
    if relief != 1.0:
        s_dome = 0.83 + (s_dome - 0.83) * relief
    shade = s_dome * (0.72 + 0.28 * (z + 1) / 2) * (0.74 + 0.26 * top)
    shade *= rng.uniform(0.82, 1.12, n)                          # leaf to leaf: angle to the light                 # the rim falls away into the crown
    order = np.argsort(shade + rng.normal(0, 0.10, n))
    ns, nr = len(spr), ROTS
    si, ri = rng.integers(0, ns, n), rng.integers(0, nr, n)
    for j in order:
        cv.stamp(spr[si[j]][ri[j]], cx + dx[j] * rx, cy + dy[j] * ry, _leaf_colour(pal, rng, shade[j]), 0.5 + 0.25 * (z + 1))


def limb(cv, rng, x0, y0, x1, y1, w0, w1, colour, sag=0.0):
    """A tapering, slightly crooked limb from (x0, y0) to (x1, y1), bark-streaked."""
    L = max(int(math.hypot(x1 - x0, y1 - y0)), 2)
    col = np.asarray(colour, float)
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    bend = rng.normal(0, 0.06) * L
    H, W = cv.cov.shape
    for i in range(L + 1):
        t = i / L
        x = x0 + (x1 - x0) * t + nx * bend * math.sin(np.pi * t)
        y = y0 + (y1 - y0) * t + ny * bend * math.sin(np.pi * t) + sag * math.sin(np.pi * t)
        w = w0 + (w1 - w0) * t
        xa, xb = int(round(x - w)), int(round(x + w)) + 1
        ya, yb = int(round(y - max(w * 0.5, 0.5))), int(round(y + max(w * 0.5, 0.5))) + 1
        xa, xb, ya, yb = max(xa, 0), min(xb, W), max(ya, 0), min(yb, H)
        if xa < xb and ya < yb:
            k = 0.78 + 0.3 * (np.arange(xa, xb) - xa) / max(xb - xa - 1, 1)       # lit on one side
            cv.rgb[ya:yb, xa:xb] = col * k[None, :, None] * rng.uniform(0.9, 1.08)
            cv.cov[ya:yb, xa:xb] = 1
            cv.depth[ya:yb, xa:xb] = 0.4


def crown(species, sp, rng, n, variant=0, bark=(62, 52, 44)):
    """Side view of one tree on an n x n cell: trunk, limbs, boughs of scanned leaves with sky between them."""
    if FORM_V2[0] and species in FORM:
        return crown_v2(species, sp, rng, n, variant, bark)
    if FORM_V2[0] and species == "pine":
        return pine_v2(species, sp, rng, n, variant, bark)
    asset, leaf_m = LEAF_SET.get(species, LEAF_SET["sycamore"])
    pal = np.array(sp["pal"], float) / 255.0
    o = sp["outline"]
    cv = Canvas(n, n)
    barkc = np.array(bark) / 255.0
    crown_m = {"cone": 16.0, "umbrella": 12.0}.get(o, 10.0)        # metres the cell stands for (ESTIMATED typical card)
    lpx = float(np.clip(leaf_m / crown_m * n * 1.25, 4.5, 26.0))    # leaves a little over size so they survive the mips
    spr = sprites(asset, lpx)
    dens = sp.get("dens", 1.0)
    boughs = []                                                     # (cx, cy, rx, ry, z)
    if o == "cone":
        tiers = sp.get("tiers", 10)
        if variant:
            tiers = max(5, int(tiers * rng.uniform(0.7, 0.9)))
        top_y, bot_y = n * 0.04, n * (0.93 if not variant else 0.80)
        half_w = n * (0.40 if not variant else 0.31) * (0.62 if sp.get("dense") else 1.0)
        if CONIFER_V2[0]:                   # T-057: the clipped cypress drawn broader, and every cone a step lighter
            half_w = n * (0.40 if not variant else 0.31) * (CONIFER["dense_half_w"] if sp.get("dense") else 1.0)
            pal = np.clip(pal * CONIFER["pal_lift"], 0, 1)
        limb(cv, rng, n / 2, n * 0.995, n / 2 + rng.normal(0, 2), top_y + 4, n * 0.016, 1.0, barkc)
        for k in range(tiers):
            t = (k + 0.6) / tiers
            y = top_y + (bot_y - top_y) * t
            half = half_w * (0.08 + 0.92 * t) * rng.uniform(0.85, 1.1)
            th = (bot_y - top_y) / tiers
            m = 1 if half < n * 0.06 else int(rng.integers(2, 4)) + (2 if sp.get("dense") else 0)
            for j in range(m):
                u = (j + 0.5) / m * 2 - 1 + rng.normal(0, 0.12)
                if not sp.get("dense") and abs(u) > 0.2:
                    limb(cv, rng, n / 2, y - th * 0.2, n / 2 + u * half, y + abs(u) * th * 0.5, 1.6, 0.6, barkc * 0.8)
                boughs.append((n / 2 + u * half * 0.8, y + abs(u) * th * 0.55, max(half / m * 1.15, n * 0.035),
                               th * (0.78 if not sp.get("airy") else 0.55), rng.uniform(-1, 1), 1 - 0.5 * abs(u)))
        dens *= 1.0 if not sp.get("airy") else 0.6
    else:
        if o == "umbrella":
            RX, RY, CY = n * 0.42, n * (0.20 if not sp.get("dense") else 0.30), n * (0.26 if not sp.get("dense") else 0.36)
            if variant:
                RX, RY, CY = n * 0.34, n * 0.14, n * 0.18
            trunk_top = CY + RY * 0.3
            nb = 9 if not sp.get("dense") else 14
        else:
            RX = n * {"oval": 0.34, "narrow": 0.26, "dome": 0.44, "weeping": 0.42, "windswept": 0.36}.get(o, 0.42)
            # the crown fills the cell down to its foot: the card starts at the crown base, so any bare stem drawn
            # here lifts the leaves off the 3D trunk (v16r pilot: balls on poles)
            RY = n * (0.45 if o != "dome" else 0.40)
            CY = n * (0.50 if o != "dome" else 0.46)
            trunk_top = (CY + RY * 0.55) if o != "narrow" else CY + RY * 0.2
            nb = 15
            if variant:                                              # older, high-crowned, lopsided
                RX *= rng.uniform(0.74, 0.86)
                RY *= rng.uniform(0.70, 0.80)
                CY = n * 0.06 + RY
                trunk_top = CY + RY * 0.5
                nb = 11
        CX = n * (0.5 if o != "windswept" else 0.52) + (n * rng.choice([-1, 1]) * rng.uniform(0.03, 0.07) if variant else 0)
        tx = n * 0.5
        limb(cv, rng, tx, n * 0.995, tx + (CX - tx) * 0.4, trunk_top, n * 0.024, n * 0.013, barkc)
        # boughs: spread over the outline, big ones inside and smaller ones pushing out past it unevenly
        for k in range(nb):
            a = 2 * np.pi * (k + rng.uniform(0, 0.8)) / nb
            d = rng.uniform(0.25, 0.80) if k % 3 else rng.uniform(0.0, 0.35)
            r = rng.uniform(0.20, 0.40) * min(RX, RY) * (1.25 - 0.45 * d)
            bx, by = CX + math.cos(a) * d * RX, CY + math.sin(a) * d * RY * (1.0 if math.sin(a) < 0 else 0.8)
            if o == "windswept":
                bx += (CY + RY - by) * 0.16
            boughs.append((bx, by, r * rng.uniform(1.0, 1.35), r * rng.uniform(0.75, 1.0), rng.uniform(-1, 1),
                           float(np.clip(1 - (by - (CY - RY)) / (2 * RY), 0, 1))))
        if not variant and o != "umbrella":                          # low boughs hanging below the crown's widest part
            for k in range(5):
                bx = CX + rng.uniform(-0.8, 0.8) * RX
                boughs.append((bx, CY + RY * rng.uniform(0.62, 0.92), RX * rng.uniform(0.16, 0.26), RY * rng.uniform(0.10, 0.18),
                               rng.uniform(-1, 1), 0.25))
        if o == "weeping":
            for k in range(9):
                bx = CX + rng.uniform(-0.95, 0.95) * RX
                boughs.append((bx, CY + RY * rng.uniform(0.3, 0.9), RX * 0.10, RY * rng.uniform(0.35, 0.6), rng.uniform(-1, 1), 0.4))
        # limbs from the trunk top to the boughs (seen through the gaps)
        lx, ly = tx + (CX - tx) * 0.4, trunk_top
        for bx, by, rx_, ry_, z, _ in sorted(boughs, key=lambda b: -b[4])[: (9 if not sp.get("twigs") else 14)]:
            limb(cv, rng, lx, ly + rng.uniform(0, n * 0.06), bx, by, n * 0.010, 1.0, barkc * rng.uniform(0.8, 1.0))
        if sp.get("twigs"):                                          # ash dieback: bare grey twigs out of the top
            for _ in range(22):
                a = rng.uniform(-2.6, -0.5)
                limb(cv, rng, CX + rng.uniform(-0.5, 0.5) * RX, CY, CX + math.cos(a) * RX * rng.uniform(0.7, 1.1),
                     CY + math.sin(a) * RY * rng.uniform(0.7, 1.1), 1.2, 0.5, np.array([0.50, 0.48, 0.44]))
    # deep interior first: small dark boughs behind everything, so gaps show shaded leaves, not only sky
    for bx, by, rx_, ry_, z, top in boughs:
        if rng.random() < 0.6 * min(dens + 0.1, 1.0):
            bough(cv, spr, pal * 0.42, rng, bx + rng.normal(0, rx_ * 0.3), by + rng.normal(0, ry_ * 0.3), rx_ * 0.7, ry_ * 0.7,
                  -1.0, dens=0.4 * dens, top=0.3)
    for bx, by, rx_, ry_, z, top in sorted(boughs, key=lambda b: b[4]):
        bough(cv, spr, pal, rng, bx, by, rx_, ry_, z, dens=dens, top=top)
    if sp.get("flowers"):
        _flowers(cv, rng, sp)
    return cv.rgb, cv.cov


def _flowers(cv, rng, sp, size=(2, 4)):
    f = np.array(sp["flowers"]) / 255.0
    ys, xs = np.nonzero((cv.cov > 0) & (cv.depth > 0.6))
    if not len(xs):
        return
    for j in rng.integers(0, len(xs), int(len(xs) * sp["fl"] / 30)):
        r = int(rng.integers(*size))
        y, x = ys[j], xs[j]
        cv.rgb[max(y - r, 0):y + r, max(x - r, 0):x + r] = f * rng.uniform(0.8, 1.0)


def cluster(species, sp, rng, n):
    """A spray of boughs seen close (the cards on a crown's surface): leaves at about 7 mm a texel, twigs showing."""
    asset, leaf_m = LEAF_SET.get(species, LEAF_SET["sycamore"])
    pal = np.array(sp["pal"], float) / 255.0
    cv = Canvas(n, n)
    if FORM_V2[0]:
        cv.ids = np.zeros((n, n), int)
    card_m = 3.6                                                    # ESTIMATED: cards are 0.8-1.05 x the crown radius
    lpx = float(np.clip(leaf_m / card_m * n, 7.0, 40.0))
    spr = sprites(asset, lpx)
    c = n / 2
    twig = np.array([0.24, 0.20, 0.16])
    pts = []
    for k in range(7):
        a = 2 * np.pi * (k + rng.uniform(0, 0.7)) / 7
        d = rng.uniform(0.30, 0.62) * n * 0.5 if k else 0.0
        pts.append((c + math.cos(a) * d, c + math.sin(a) * d, rng.uniform(0.17, 0.27) * n, rng.uniform(-1, 1)))
    for x, y, r, z in pts[1:]:
        limb(cv, rng, c, c + n * 0.05, x, y, 2.2, 0.8, twig)
    dens = sp.get("dens", 1.0)
    for x, y, r, z in pts:
        bough(cv, spr, pal * 0.45, rng, x, y, r * 0.8, r * 0.8, -1, dens=0.45 * dens, top=0.4)
    for x, y, r, z in sorted(pts, key=lambda p: p[3]):
        bough(cv, spr, pal, rng, x, y, r * rng.uniform(1.0, 1.25), r * rng.uniform(0.8, 1.0), z, dens=0.9 * dens,
              top=float(np.clip(1 - y / n, 0, 1)), ragged=0.4)
    if FORM_V2[0]:
        # form v2: the spray's heart and underside in shade, as the crown drawings (a lit ball read as a pale blob), a
        # lobed outline (not the square card filled edge to edge) and a few windows through it, twigs left showing
        if sp.get("flowers") and V2_FIX.get("flowers"):                # own generator: the windows stay as in 0.32.0
            _flower_heads(cv, np.random.default_rng(zlib.crc32(species.encode())), sp, (3, 7))
        crown_occlusion(cv, n * 0.08, n * 0.92, 0.30, 0.38)
        yy, xx = np.mgrid[0:n, 0:n] + 0.5
        th = np.arctan2(yy - c, xx - c)
        rr = np.hypot(yy - c, xx - c) / (n * 0.5)
        lobe = 0.80 + 0.10 * np.sin(3 * th + rng.uniform(0, 6.3)) + 0.07 * np.sin(5 * th + rng.uniform(0, 6.3)) \
            + 0.05 * np.sin(8 * th + rng.uniform(0, 6.3))
        win = texgen.noise((n, n), (1.0, 1.0), rng, f_lo=2, f_hi=8, beta=1.4)
        keep = (rr < lobe) & (win > np.quantile(win, 0.16))
        # whole leaves come out (a leaf whose middle falls in a window or outside the outline), so every edge is
        # leaf-shaped; cutting the texels left smooth, cheese-hole edges (first try, 15 Dec)
        ids = cv.ids.ravel()
        cnt = np.bincount(ids, minlength=cv.nid + 1).astype(float)
        cy_ = np.bincount(ids, weights=yy.ravel(), minlength=cv.nid + 1) / np.maximum(cnt, 1)
        cx_ = np.bincount(ids, weights=xx.ravel(), minlength=cv.nid + 1) / np.maximum(cnt, 1)
        ok = keep[np.clip(cy_.astype(int), 0, n - 1), np.clip(cx_.astype(int), 0, n - 1)]
        ok[0] = True
        cv.cov *= ok[cv.ids]
    if sp.get("flowers") and not (FORM_V2[0] and V2_FIX.get("flowers")):
        _flowers(cv, rng, sp, (3, 7))
    return cv.rgb, cv.cov


def shrub(look, sp, rng, n):
    """Gorse, heather, bracken: a low ragged clump rising from the foot of the cell; no dome outline."""
    asset, leaf_m = LEAF_SET.get(look, LEAF_SET["gorse"])
    pal = np.array(sp["pal"], float) / 255.0
    cv = Canvas(n, n)
    card_m = 1.6 if not sp.get("fronds") else 1.3
    spr = sprites(asset, float(np.clip(leaf_m / card_m * n, 8.0, 240.0)))
    if sp.get("fronds"):                                             # bracken: whole fronds arching out of the ground
        k = int(rng.integers(16, 24))
        for j in sorted(range(k), key=lambda _: rng.random()):
            x = n * rng.uniform(0.18, 0.82)
            y = n * rng.uniform(0.50, 0.86)
            shade = rng.uniform(0.55, 1.0) * (0.6 + 0.4 * (1 - y / n))
            s = spr[int(rng.integers(len(spr)))]
            # fronds stand up and lean: the scans lie flat, so use the rotations near vertical
            r = int(rng.choice([3, 4, 5, 11, 12, 13]))
            cv.stamp(s[r], x, y, _leaf_colour(pal, rng, shade), 0.6)
        cv.cov[int(n * 0.985):] = 0
        return cv.rgb, cv.cov
    if sp.get("blades"):                                             # long June grass: a tussock of blades, seed heads above
        seed = np.array(sp.get("seed", (176, 160, 104)), float) / 255.0
        k = int(rng.integers(260, 330))
        for j in range(k):
            x0 = n * float(np.clip(0.5 + rng.normal(0, 0.20), 0.04, 0.96))
            lean = rng.normal(0, 0.22) + (x0 / n - 0.5) * 0.9
            L = n * rng.uniform(0.25, 0.80) * (1 - 0.45 * min(abs(x0 / n - 0.5) * 2, 1) ** 2)
            shade = rng.uniform(0.55, 1.05)
            c = _leaf_colour(pal, rng, shade)
            x1, y1 = x0 + lean * L, n * 0.99 - L * math.cos(min(abs(lean), 1.2))
            limb(cv, rng, x0, n * 0.99, x1, y1, rng.uniform(2.2, 4.0), 0.6, c, sag=-abs(lean) * L * 0.10)
            if rng.random() < 0.22 and L > n * 0.5:                  # a seed head: buff, a little above the blade
                for q in range(int(rng.integers(5, 9))):
                    yy, xx = int(y1 - q * 2.2), int(x1 + lean * q * 1.5 + rng.normal(0, 1.0))
                    if 1 <= yy < n - 2 and 1 <= xx < n - 2:
                        cv.rgb[yy:yy + 2, xx - 1:xx + 2] = seed * rng.uniform(0.85, 1.1)
                        cv.cov[yy:yy + 2, xx - 1:xx + 2] = 1
        cv.cov[int(n * 0.985):] = 0
        return cv.rgb, cv.cov
    d = sp.get("dome", 0.6)
    stem = np.array([0.22, 0.19, 0.14])
    tops = []
    if sp.get("arch"):                                               # bramble: long shoots arching out and down
        for k in range(int(rng.integers(5, 8))):
            x1 = n * rng.uniform(0.06, 0.94)
            y1 = n * rng.uniform(0.35, 0.8)
            limb(cv, rng, n * rng.uniform(0.4, 0.6), n * 0.99, x1, y1, 1.6, 0.7, stem * 1.5, sag=-n * rng.uniform(0.10, 0.22))
            for q in range(4):
                t = (q + 1) / 4
                bough(cv, spr, pal * rng.uniform(0.8, 1.0), rng, n * 0.5 + (x1 - n * 0.5) * t, n * 0.99 + (y1 - n * 0.99) * t - n * 0.16 * math.sin(np.pi * t),
                      n * 0.07, n * 0.05, rng.uniform(-1, 1), dens=0.7, top=0.8, ragged=0.5)
    for k in range(int(rng.integers(7, 11))):
        x = n * rng.uniform(0.16, 0.84)
        hgt = d * rng.uniform(0.45, 1.0) * (1 - 0.5 * abs(x / n - 0.5) * 2)
        tops.append((x, n * (1 - hgt), rng.uniform(0.09, 0.17) * n, rng.uniform(-1, 1)))
        limb(cv, rng, n * 0.5 + (x - n * 0.5) * 0.3, n * 0.99, x, n * (1 - hgt), 2.0, 0.8, stem)
    for x, y, r, z in sorted(tops, key=lambda p: p[3]):
        yb = y
        while yb < n * 0.97:                                        # leaves down the whole stem to the ground
            t = (yb - y) / max(n - y, 1)
            bough(cv, spr, pal * (0.5 if z < -0.3 else 1.0), rng, x + (n * 0.5 - x) * 0.3 * t, yb, r * (1 + 0.5 * t), r * 0.8, z,
                  dens=0.8, top=1 - t, ragged=0.45)
            yb += r * 0.9
    if sp.get("flowers"):
        _flowers(cv, rng, sp, (2, 4))
    cv.cov[int(n * 0.985):] = 0
    return cv.rgb, cv.cov


def leaf_mass(shape, size_m, rng, sets=("hedge", "hedge2", "hedge3"), pal=((104, 128, 62), (80, 104, 48), (58, 80, 38)),
              gaps=0.10, scale=1.0):
    """Seamless tile of a hedge or canopy face: scanned leaves at real size in three depth layers, dark gaps
    between them. Returns the detail dict texgen generators return (rgb mean 1, height m, roughness)."""
    H, W = shape
    cv = Canvas(H, W, wrap=True)
    pal = np.array(pal, float) / 255.0
    px_m = W / size_m[0]
    clump = texgen.noise(shape, size_m, rng, f_lo=0.5, f_hi=5, beta=1.8)       # boughs and hollows over 0.3-2 m
    cv.rgb[:] = pal[2] * 0.42
    for layer, (shade, cover) in enumerate(((0.50, 0.9), (0.74, 0.9), (1.0, 0.75))):
        for name in sets:
            asset, leaf_m = LEAF_SET[name]
            spr = sprites(asset, max(leaf_m * px_m * scale, 4.0))
            area = max(spr[0][0][1].sum() * 0.8, 4.0)
            n = int(H * W / area * cover * 1.5 / len(sets))
            xs, ys = rng.uniform(0, W, n), rng.uniform(0, H, n)
            keep = clump[ys.astype(int) % H, xs.astype(int) % W] > (0.45 * layer - 1.7 + rng.uniform(-0.8, 0.8, n)) if layer else np.ones(n, bool)
            si, ri = rng.integers(0, len(spr), n), rng.integers(0, ROTS, n)
            for j in np.nonzero(keep)[0]:
                lit = shade * (0.85 + 0.15 * np.clip(clump[int(ys[j]) % H, int(xs[j]) % W], -1, 1))
                cv.stamp(spr[si[j]][ri[j]], xs[j], ys[j], _leaf_colour(pal, rng, lit), (layer + 1) / 3)
    hole = cv.depth < 0.2
    hole &= texgen.noise(shape, size_m, rng, f_lo=1, f_hi=12, beta=1.5) > (1.6 - 6 * gaps)
    height = texgen.blur(cv.depth, 1.0) * 0.05
    return dict(rgb=texgen.norm_rgb(cv.rgb), height=height, rough=np.full(shape, 0.82), depth=cv.depth)


def hedge_mass(shape, size_m, rng, sets=("hedge", "hedge2", "hedge3"), pal=((104, 128, 62), (80, 104, 48), (58, 80, 38)),
               bough_m=(0.22, 0.55), layers=((-1.0, 1.7), (0.0, 0.9), (1.0, 0.55)), gap=0.05, tips=0.25,
               dome_m=0.22, scale=1.0, interior=0.34, hole=0.26, relief=1.0, blotch=0.0, blotch_m=(0.6, 2.5)):
    """Seamless tile of a hedge face read as a loose leafy mass (photo-realism phase, 13 Dec): boughs of scanned
    leaves 0.2-0.6 m across, each a dome lit from above and from the road, in three depth layers over a near-black
    interior that shows through the gaps between them; the outer leaves on the lit side of each dome are lighter and
    yellower (sun through and on the leaf tips). Returns the texgen detail dict, with `height` carrying the domes
    (`dome_m` tall) so the normal map reads as leaf masses rather than one leaf-deep plane.

    Why (hedge stream, 13 Dec): leaf_mass varies only at leaf scale (2-5 cm; light +-15 % over 0.3-2 m), so past
    ~20 m the mips average it to one flat green and the hedge reads as a planed slab; the film at Kerrowmoar 32,960 R
    (2023 669.5 s) shows clumps 0.3-1 m across with dark hollows, sRGB luminance p10/p50/p90 47/79/106.

    Edge faces v2 (15 Dec, review-v0.31.0 delta 3, config/materials.yaml texture_budget `hedge_face_v2`): the defaults
    drew each bough as a lit ball ringed by near-black hollows, which at 5-30 m read as mossy boulders (220 R, 28,000 L).
    interior / hole: the hollows' level as a share of the darkest palette green (0.34 / 0.26 = near black; the films'
    hedge shadows are a deep, still saturated green); relief: the share of each bough's ball shading kept (bough());
    blotch: a soft light-and-shade wander, +-blotch, over blotch_m metres, with no outline (sun and shade on an uneven
    face), so the face is not one flat green once the boughs are small."""
    H, W = shape
    cv = Canvas(H, W, wrap=True)
    pal = np.array(pal, float) / 255.0
    px_m = W / size_m[0]
    cv.rgb[:] = pal[2] * interior                                 # the hedge interior: twigs and deep shade
    dome = np.zeros(shape)
    sp = [sprites(LEAF_SET[n][0], max(LEAF_SET[n][1] * px_m * scale, 4.0)) for n in sets]
    tip = np.array([1.30, 1.24, 0.92])                            # sunlit leaf tips: lighter, a little yellower
    area = size_m[0] * size_m[1]
    for z, cover in layers:
        r_mean = float(np.mean(bough_m)) / 2
        n = int(area * cover / (np.pi * r_mean ** 2))
        for _ in range(n):
            cx, cy = rng.uniform(0, W), rng.uniform(0, H)
            rx = rng.uniform(*bough_m) / 2 * px_m
            ry = rx * rng.uniform(0.7, 1.0)
            pal_b = pal * rng.uniform(0.85, 1.12)
            if z > 0.5 and tips:
                # the front boughs: a lit outer skin (stamped last by bough's dark-first order) with pale tips
                pal_b = pal_b * (1 + tips * 0.25)
                pal_b[0] = np.clip(pal_b[0] * (1 + (tip - 1) * tips / 0.35), 0, 1)
            bough(cv, sp[int(rng.integers(len(sp)))], pal_b, rng, cx, cy, rx, ry, z, dens=0.85, top=1.0, ragged=0.35,
                  relief=relief)
            # dome height (metres) for the normal map: an ellipsoid cap, raised by the layer
            x0, x1 = int(cx - rx * 1.2), int(cx + rx * 1.2) + 1
            y0, y1 = int(cy - ry * 1.2), int(cy + ry * 1.2) + 1
            ys = np.arange(y0, y1) % H
            xs = np.arange(x0, x1) % W
            dy = (np.arange(y0, y1) - cy)[:, None] / (ry * 1.1)
            dx = (np.arange(x0, x1) - cx)[None, :] / (rx * 1.1)
            cap = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1)) * dome_m + (z + 1) * 0.04
            cap[dx * dx + dy * dy >= 1] = 0
            sub = dome[np.ix_(ys, xs)]
            dome[np.ix_(ys, xs)] = np.maximum(sub, cap)
    # gaps: where no leaf was stamped the interior shows; deepen a share of the shallow spots into dark holes
    holes = (cv.cov == 0) | ((cv.depth < 0.4) & (texgen.noise(shape, size_m, rng, f_lo=1.5, f_hi=10, beta=1.5) > (1.4 - 5 * gap)))
    cv.rgb[holes] = pal[2] * hole
    dome[holes] = 0
    if blotch > 0:
        b_ = texgen.noise(shape, size_m, rng, f_lo=1.0 / blotch_m[1], f_hi=1.0 / blotch_m[0], beta=1.6)
        b_ = (b_ - b_.mean()) / max(float(b_.std()), 1e-9)
        cv.rgb *= np.clip(1.0 + blotch * b_, 0.5, 1.6)[..., None]
    height = texgen.blur(dome, 1.5) + texgen.blur(cv.depth, 1.0) * 0.03
    rough = np.where(holes, 0.95, 0.80)
    return dict(rgb=texgen.norm_rgb(cv.rgb), height=height, rough=rough, depth=cv.depth)


def fringe(W, H, length_m, height_m, rng, solid=0.38):
    """Ragged top of a hedge as a cut-out strip, seamless along its length: solid leaves in the lowest `solid`
    of the height (it sits inside the hedge), above it uneven sprays and the odd long shoot. RGBA 0..1."""
    cv = Canvas(H, W, wrap="x")
    pal = np.array(((104, 128, 62), (80, 104, 48), (58, 80, 38)), float) / 255.0
    px_m = W / length_m
    stem = np.array([0.20, 0.17, 0.13])
    top = 0.60 + 0.16 * texgen.noise((1, W), (length_m, 1.0), rng, f_lo=0.25, f_hi=3.0, beta=1.4)[0]   # share of the height
    top = np.clip(top, 0.42, 0.86)
    sets = [sprites(*[LEAF_SET[k][0], max(LEAF_SET[k][1] * px_m, 4.0)]) for k in ("hedge", "hedge2", "hedge3")]
    for layer, shade in enumerate((0.45, 0.72, 1.0)):
        # the mass under the top line: boughs scattered evenly (v16r first try stacked them under each shoot, which
        # read as vertical stripes on the hedge face sprays, pilot render at station 3250)
        for s_ in range(int(length_m * height_m * 55)):
            x = rng.uniform(0, W)
            t = top[int(x) % W]
            y = H * (1 - t * rng.uniform(0.0, 1.0) ** 0.7)
            r = rng.uniform(0.05, 0.11) * px_m
            if y - r * 0.6 > 0:
                bough(cv, sets[int(rng.integers(3))], pal * shade, rng, x, y, r * rng.uniform(1.0, 1.5), r * 0.8, layer - 1.0,
                      dens=0.75, top=float(np.clip(1.2 - y / H, 0, 1)), ragged=0.5)
        if not layer:
            continue
        for s_ in range(int(length_m * 1.3)):                        # the odd shoot left to grow past the cut
            x = rng.uniform(0, W)
            t = min(top[int(x) % W] * rng.uniform(1.08, 1.4), 0.97)
            y_top = H * (1 - t)
            x_top = x + rng.normal(0, 0.06 * px_m)
            for i in range(int(H * 0.5)):
                yy = int(y_top + i)
                if yy >= H:
                    break
                cv.rgb[yy, int(x_top + (x - x_top) * i / (H * 0.5)) % W] = stem
                cv.cov[yy, int(x_top + (x - x_top) * i / (H * 0.5)) % W] = 1
            for q in range(3):
                r = rng.uniform(0.04, 0.07) * px_m
                if y_top + q * r - r > 0:
                    bough(cv, sets[int(rng.integers(3))], pal * shade, rng, x_top + rng.normal(0, r * 0.5), y_top + q * r * 1.2 + r, r, r * 0.9,
                          layer - 1.0, dens=0.6, top=1.0, ragged=0.6)
    cv.cov[int(H * (1 - solid)):] = 1
    fill = cv.rgb.sum(-1) == 0
    cv.rgb[fill] = pal[2] * 0.4
    return np.dstack([cv.rgb, cv.cov])


# ----------------------------------------------------------------------------- crown form v2 (15 Dec 2026)
# Roadside trees read as "blobby, uniformly lit crowns of leaf cards on thin straight trunks" (0.30.0 renders: Braddan
# Bridge, Glen Helen, Sarah's Cottage, Greeba Castle). The films show something else (2023 onboard 9,000 m Greeba,
# 15,900 m Creg Willey's, 28,800 m and 33,700 m Ballaugh-Sulby tunnels; Harrison 15,900 m): a thick, often leaning or
# forked stem; a few big limbs carrying separate masses of leaves with sky and dark limbs between them; each mass lit on
# its top and dark beneath; the crown's heart and underside near black-olive; one mass yellower or bluer than the next.
# crown_v2 draws that from a branch skeleton per species (FORM): trunk to a fork, primary limbs at the species' angle,
# secondaries to the rim, leaf masses at the limb ends. Then a crown-scale occlusion (the interior and the underside
# darkened from the drawn coverage). SEEN: the look in those frames. ESTIMATED: every number in FORM.
# Switch: config/materials.yaml settings.tree_form_v2 (textures.py sets FORM_V2); false = the v16r crowns.
FORM_V2 = [True]
# Tree form v2 fixes (review-v0.32.0 finding 4; config/materials.yaml settings.tree_form_v2_fix, set by textures.py).
# Each False = the 0.32.0 drawing.
#  flowers: 0.32.0 stamped the blossom (elder, horse chestnut) AFTER the crown-scale shade, as solid pale squares, so a
#    crown's dark heart and underside carried full-white 4-14 px squares (Crosby 7,280 L "confetti"). Now drawn before
#    the shade (the heart and underside take it like the leaves), only on the front leaves, as loose heads of florets
#    (elder: a flat umbel; horse chestnut: an upright candle), not squares.
#  bark_shade: limbs painted on a crown card took only half the crown shade (0.55 + 0.45 k), so from below they read as
#    flat pale tan planes against the darkened leaves (Ballaspur 12,540 overhead). Now the full shade, as the leaves.
#  stem: the stem painted from the card's foot to the fork was wider than the 3D trunk and stood on three crossed cards,
#    so beside a leaning 3D trunk it read as a flat tan box (7,300 L). Now no stem below the fork on the card (limbs
#    from the fork up as before); the 3D trunk reaches the fork instead (config/course.yaml
#    scenery.near_trees.form_v2.trunk_to_fork: keep the two on together).
V2_FIX = {"flowers": True, "bark_shade": True, "stem": True}

# limbs: primary limbs (lo, hi); angle: from vertical, degrees (lo, hi); mass: leaf mass radius as a share of the crown's
# smaller half-axis (lo, hi); flat: mass height / width; gap: share of the deep-interior fill left out (sky through the
# crown); masses: leaf masses per limb (lo, hi); fork: fork height from the card foot as a share of the crown height;
# sweep: limbs pushed toward +x (wind-bent); crook: limb kinks; ao: crown-scale occlusion strength; under: underside dark.
FORM = {
    "oak":      dict(limbs=(4, 6), angle=(48, 78), mass=(0.20, 0.30), flat=0.78, gap=0.30, masses=(2, 4), fork=0.20, crook=0.22, ao=0.41, under=0.44),
    "ash":      dict(limbs=(3, 4), angle=(22, 42), mass=(0.15, 0.23), flat=0.85, gap=0.50, masses=(2, 3), fork=0.26, crook=0.10, ao=0.34, under=0.36),
    "sycamore": dict(limbs=(4, 5), angle=(32, 58), mass=(0.25, 0.35), flat=0.82, gap=0.16, masses=(2, 3), fork=0.20, crook=0.12, ao=0.45, under=0.48),
    "beech":    dict(limbs=(4, 6), angle=(30, 55), mass=(0.22, 0.32), flat=0.62, gap=0.18, masses=(3, 4), fork=0.18, crook=0.08, ao=0.45, under=0.50, droop=0.35),
    "lime":     dict(limbs=(5, 6), angle=(18, 38), mass=(0.20, 0.28), flat=0.85, gap=0.18, masses=(2, 3), fork=0.16, crook=0.08, ao=0.41, under=0.44),
    "hawthorn": dict(limbs=(4, 6), angle=(40, 80), mass=(0.18, 0.26), flat=0.76, gap=0.12, masses=(3, 4), fork=0.14, crook=0.30, ao=0.41, under=0.48, sweep=0.45),
    "horse_chestnut": dict(limbs=(5, 6), angle=(35, 65), mass=(0.27, 0.36), flat=0.80, gap=0.08, masses=(2, 3), fork=0.16, crook=0.10, ao=0.46, under=0.52),
    "birch":    dict(limbs=(4, 6), angle=(15, 35), mass=(0.12, 0.18), flat=1.10, gap=0.50, masses=(2, 4), fork=0.40, crook=0.06, ao=0.26, under=0.32, droop=0.30),
    "willow":   dict(limbs=(4, 6), angle=(30, 60), mass=(0.20, 0.30), flat=1.0, gap=0.20, masses=(2, 3), fork=0.15, crook=0.20, ao=0.38, under=0.40, droop=0.60),
}
FORM.update({"ash_dying": dict(FORM["ash"], gap=0.65, mass=(0.12, 0.18)), "copper_beech": FORM["beech"], "cherry": dict(FORM["oak"], angle=(35, 60)),
             "rowan": dict(FORM["ash"], mass=(0.16, 0.24)), "alder": dict(FORM["lime"], gap=0.22), "holly": dict(FORM["lime"], gap=0.06, ao=0.45),
             "elder": dict(FORM["hawthorn"], sweep=0.2, gap=0.20)})


# Tree form v3 (T-015, 17 Dec 2026; docs/trees.md; config/materials.yaml settings.tree_form_v3, set by textures.py). Chris's
# drive of 0.36.0 (stills 2,571 m and the lowland stretches): "flat, pine-like crowns" on tall bare stems. SEEN in the
# crown atlas of 0.36.0: each broadleaf crown is a few big flat plates of leaves (mass height 0.62-0.85 of its width, kept
# 0.62 x their radii apart) with sky between them and the heart and underside near black: a bonsai or a Scots pine, not
# the 2023 onboard's sycamores, ash and beech (2,280-2,380 m, 9,000 m, 13,850 m R), which are billowing domes of many
# small overlapping clumps, lit yellow-green on top, with only small holes. And the second drawing of the common
# species was "older, high-crowned": a third of the card bare stem.
#   v3 crowns: more, smaller, rounder, overlapping masses (mass x MASS, flat + FLAT up to 1, spacing SPACING), fewer
#     holes (gap x GAP), a lighter heart and underside (ao, under x SHADE).
#   v3 second drawing ("low"): the woodland-edge tree the films show beside the road: leaves from the card's foot to its
#     top, a low fork, the lowest masses small and in shade (boughs and young growth). The scenery draws it on trees whose
#     run the films call wood_full, hedgerow, garden or scrub, and on the woods behind (pipeline/tree_kinds.py).
# ESTIMATED: every number. False = the v2 drawings (0.36.0).
FORM_V3 = [True]
# T-057 conifer form (config/course.yaml scenery.conifer_form, set by textures.py): the cone drawing of the dense cypress
# (leylandii) at dense_half_w of the cone's half-width (0.62 before) and every cone's palette x pal_lift. Review of
# 0.37.0, 3.1: slim near-black columns where the films have broad Leyland and Monterey cypress. ESTIMATED. False = 0.37.0.
CONIFER_V2 = [False]
CONIFER = dict(dense_half_w=0.82, pal_lift=1.15)
V3 = dict(MASS=0.78, FLAT=0.14, SPACING=0.47, GAP=0.7, SHADE=0.72, LOW_FORK=0.30, LOW_RX=0.97)
# Open crowns (T-074, 18 Dec 2026; config/course.yaml scenery.crown_open, set by textures.py). Chris's drive of 0.39.1:
# "Trees look like interlocking slats now." MEASURED in the 0.39.1 crown atlas (work/trees_r3_t074): the v3 broadleaf
# drawings fill 0.82-0.90 of their own outline (convex hull, alpha >= 191; 0.36.0: 0.65-0.80), so each crossed card is a
# near-solid board and the straight line where two boards cross, and each board's own light, show; and 14 of the 32 cells
# are cut flat by the cell's edge (hawthorn's woodland-edge drawing on 341 of 1,024 rows at its right side, sycamore's on
# 139 at its left), a straight-sided leaf sheet. SEEN in the stills of 0.39.1 (Glen Helen 13,870 m R, Braddan 2,287 m R,
# Ballaspur 12,717 m R): vertical straight steps in tone across the crowns, and pale flat sheets at a glancing angle.
#   gap: the v3 gap (holes through the crown, masses dropped by the low-frequency window field) times this, at most
#        gap_max; interior: the dark fill behind the masses drawn at this share of its density, so the holes between
#        masses go through the card and the crossed cards behind fill them, as one volume, not one board.
#   border: every leaf with a texel within this share of the cell of its edge (inside the pad) is left out whole, so no
#        drawing is cut straight by its cell; the crown's outline is leaf-shaped all round.
# ESTIMATED: every number. False = the 0.39.1 drawings.
OPEN = [False]
OPEN_K = dict(gap=2.2, gap_max=0.6, interior=0.45, border=0.03)


def leaf_border(cv, share, pad=6 / 512):
    """Open crowns (T-074): leave out whole every leaf (cv.ids) with a texel within `share` of the cell of its edge, inside
    the atlas pad (trees.PAD, which the atlas clears), and anything else drawn there (limbs), so the drawing's outline is
    leaf-shaped all round instead of cut straight by the cell."""
    n = cv.cov.shape[0]
    b = int(math.ceil((pad + share) * n))
    edge = np.zeros(cv.cov.shape, bool)
    edge[:b], edge[-b:], edge[:, :b], edge[:, -b:] = True, True, True, True
    hit = np.unique(cv.ids[edge & (cv.cov > 0)])
    hit = hit[hit > 0]
    drop = (np.isin(cv.ids, hit) | edge) & (cv.cov > 0)
    cv.cov[drop] = 0
    return int(drop.sum())


def _blur(a, s):
    from scipy import ndimage
    return ndimage.gaussian_filter(a, s, mode="constant")


def crown_occlusion(cv, top_y, bot_y, ao=0.30, under=0.36, bark_full=None):
    """Crown-scale shade over everything drawn: the heart of the crown (dense coverage all round) and its underside
    dark, the sunlit outer top kept. top_y/bot_y: the crown's extent in rows."""
    n = cv.cov.shape[0]
    dense = _blur(cv.cov, n * 0.045)
    inner = np.clip((dense - 0.45) / 0.45, 0, 1)                      # 0 at the rim .. 1 deep inside
    yy = np.mgrid[0:n, 0:n][0].astype(float)
    t = np.clip((yy - top_y) / max(bot_y - top_y, 1.0), 0, 1)        # 0 top .. 1 bottom of the crown
    k = (1 - ao * inner ** 1.3) * (1 - under * t ** 1.8)
    if not (V2_FIX.get("bark_shade") if bark_full is None else bark_full):
        leaf = cv.depth > 0.41                                        # leaves, not the bark of trunk and limbs
        k = np.where(leaf, k, 0.55 + 0.45 * k)                        # 0.32.0: limbs took half the shade
    cv.rgb *= np.clip(k, 0.28, 1.0)[..., None]


def _flower_heads(cv, rng, sp, size=(2, 4)):
    """Blossom as loose heads of florets on the front leaves (V2_FIX flowers): elder a flat umbel (a disc of 1-2 px
    florets, wider than tall), horse chestnut an upright candle (sp flower_form "candle"). The head count is 0.32.0's
    (fl / 30 of the front-leaf texels); call it before crown_occlusion so the crown's heart and underside dim them.
    SEEN: elderflower out and the last chestnut candles in the late May / early June films. ESTIMATED: sizes, share."""
    f = np.array(sp["flowers"]) / 255.0
    ys, xs = np.nonzero((cv.cov > 0) & (cv.depth > 0.6))
    if not len(xs):
        return
    H, W = cv.cov.shape
    candle = sp.get("flower_form") == "candle"
    for j in rng.integers(0, len(xs), int(len(xs) * sp["fl"] / 30)):
        r = float(rng.integers(*size)) * 1.3
        rx, ry = (r * 0.55, r * 1.5) if candle else (r * 1.2, r * 0.7)
        k = int(rng.integers(5, 10)) if not candle else int(rng.integers(8, 14))
        u = rng.uniform(-1, 1, (k, 2))
        if candle:                                                   # a cone: narrow at the top
            u[:, 0] *= (1 + u[:, 1]) * 0.5
        y0, x0 = ys[j] - (ry * 0.6 if candle else 0.0), xs[j]
        for (ux, uy), s, c in zip(u, rng.integers(1, 3, k), rng.uniform(0.72, 1.0, k)):
            y, x = int(round(y0 + uy * ry)), int(round(x0 + ux * rx))
            if 0 <= y < H - 1 and 0 <= x < W - 1:
                cv.rgb[y:y + s, x:x + s] = f * c
                cv.cov[y:y + s, x:x + s] = 1
                cv.depth[y:y + s, x:x + s] = np.maximum(cv.depth[y:y + s, x:x + s], 0.7)


def crown_v2(species, sp, rng, n, variant=0, bark=(62, 52, 44)):
    """Side view of a broadleaf tree drawn from a branch skeleton (see FORM). Returns rgb, cov as crown()."""
    asset, leaf_m = LEAF_SET.get(species, LEAF_SET["sycamore"])
    pal = np.array(sp["pal"], float) / 255.0
    o = sp["outline"]
    F = FORM.get(species, FORM["sycamore"])
    cv = Canvas(n, n)
    barkc = np.array(bark) / 255.0
    lpx = float(np.clip(leaf_m / 10.0 * n * 1.25, 4.5, 26.0))
    spr = sprites(asset, lpx)
    dens = sp.get("dens", 1.0)
    RX = n * {"oval": 0.36, "narrow": 0.28, "dome": 0.46, "weeping": 0.44, "windswept": 0.40}.get(o, 0.44)
    RY = n * (0.46 if o != "dome" else 0.42)
    CY = n * 0.5
    v3 = bool(FORM_V3[0])
    low = v3 and bool(variant)
    opn = v3 and bool(OPEN[0])
    if v3:                                                            # rounder, denser crowns of smaller clumps (V3)
        F = dict(F, mass=(F["mass"][0] * V3["MASS"], F["mass"][1] * V3["MASS"]), flat=min(F["flat"] + V3["FLAT"], 1.0),
                 gap=F["gap"] * V3["GAP"], ao=F["ao"] * V3["SHADE"], under=F["under"] * V3["SHADE"])
    if opn:                                                           # T-074: holes through the crown, whole leaves at the rim
        F = dict(F, gap=min(F["gap"] * float(OPEN_K["gap"]), float(OPEN_K["gap_max"])))
        cv.ids = np.zeros((n, n), int)
    if low:                                                           # v3 second drawing: leaves from the foot to the top
        RX *= V3["LOW_RX"] * rng.uniform(0.94, 1.0)
        RY = n * 0.475
        CY = n * 0.505
        F = dict(F, fork=F["fork"] * V3["LOW_FORK"])
    elif variant:                                                     # a second build: narrower, lopsided, higher
        RX *= rng.uniform(0.80, 0.92)
        RY *= rng.uniform(0.84, 0.94)
        CY = n * 0.04 + RY
    sweep = float(F.get("sweep", 0.0))
    side = 1.0 if (sweep or not variant) else float(rng.choice([-1, 1]))
    CX = n * 0.5 + (n * side * rng.uniform(0.03, 0.06) if variant else 0.0) * (0.4 if low else 1.0) + sweep * RX * 0.25
    top_y, bot_y = CY - RY, CY + RY
    # trunk: from the card foot (the 3D trunk carries on under it) to the fork, thick, leaning a little to the crown
    fork_y = bot_y - (bot_y - top_y) * F["fork"] * rng.uniform(0.8, 1.2)
    fx = n * 0.5 + (CX - n * 0.5) * 0.5 + rng.normal(0, n * 0.01)
    w_tr = n * rng.uniform(0.024, 0.032)
    # V2_FIX stem: no stem below the fork on the card (the 3D trunk carries it there); drawn on a scratch canvas so the
    # random draws, and with them every leaf mass of the crown, stay as in 0.32.0
    stem_cv = cv if not V2_FIX.get("stem") else Canvas(n, n)
    limb(stem_cv, rng, n * 0.5, n * 0.999, fx, fork_y, w_tr, w_tr * 0.72, barkc)
    if rng.random() < 0.35 and species not in ("birch", "lime", "holly"):       # a twin stem from low down
        fy2 = fork_y + (n - fork_y) * 0.45
        limb(stem_cv, rng, n * 0.5, fy2, fx + rng.choice([-1, 1]) * RX * 0.35, fork_y - RY * 0.25, w_tr * 0.7, w_tr * 0.45, barkc * 0.92)
    if stem_cv is not cv:                                             # what stands above the fork stays (a twin's top)
        top_ = np.zeros(stem_cv.cov.shape, bool)
        top_[: max(int(fork_y) - 2, 0)] = True
        top_ &= stem_cv.cov > 0
        cv.rgb[top_], cv.cov[top_], cv.depth[top_] = stem_cv.rgb[top_], 1, stem_cv.depth[top_]
    small = min(RX, RY)
    r_lo, r_hi = small * F["mass"][0], small * F["mass"][1]
    # leaf masses spread over the crown's outline (wind-bent: flat-topped, the windward side cut back), dropped in
    # coherent windows by a low-frequency field so the gaps read as holes through the crown, not as speckle
    rx_in, ry_in = min(RX, n * 0.5 - r_hi * 1.15 - 6), RY - r_hi * 0.55
    holes = texgen.noise((n, n), (1.0, 1.0), rng, f_lo=2, f_hi=7, beta=1.4)
    cut = np.quantile(holes, F["gap"] * 0.75)
    cand = []
    for _ in range(4000):
        u, v = rng.uniform(-1, 1, 2)
        if (abs(u) ** 2.8 + abs(v) ** 2.8 > 1) if (low and v > 0) else (u * u + v * v > 1):
            continue                                                  # low: a broad foot (a squarer lower half)
        x, y = CX + u * rx_in, CY + v * ry_in
        if sweep and (y < top_y + RY * (0.80 - 0.70 * (x - CX + RX) / (2 * RX)) or x < CX - RX * 0.85):
            continue                                                  # wind-bent: low on the windward side, streaming to leeward
        r = rng.uniform(r_lo, r_hi) * (1.15 - 0.3 * max(v, 0))          # smaller masses low down
        if low and v > 0.55:                                          # the foot of a woodland-edge tree: a skirt of small
            r *= 0.8                                                  # boughs and young growth down to the ground
        if opn:                                                       # T-074: a mass near the cell's edge is drawn smaller, so
            room = min(x, n - x, y, n - y) - n * (6 / 512 + float(OPEN_K["border"]))   # none is cut straight by it and the
            r = min(r, max(room, 0.0) / (1.25 * 1.34))               # rim is small clumps (the leaves' reach: 1.25 x 1.34 r)
            if r < r_lo * 0.25:
                continue
        if all((x - c[0]) ** 2 + (y - c[1]) ** 2 > ((V3["SPACING"] if v3 else 0.62) * (r + c[2])) ** 2 for c in cand):
            cand.append((x, y, r))
    # trunk fork and primary limbs, each toward a sector of the crown
    nl = int(rng.integers(F["limbs"][0], F["limbs"][1] + 1))
    prim = []
    for k in range(nl):
        u = (k + rng.uniform(0.25, 0.75)) / nl * 2 - 1
        ang = math.radians(F["angle"][0] + (F["angle"][1] - F["angle"][0]) * abs(u) ** 0.8) * (1 if u >= 0 else -1)
        ang += sweep * 0.9 * (1 - abs(u)) + sweep * 0.3
        L = (fork_y - top_y) * rng.uniform(0.50, 0.70)
        x1 = float(np.clip(fx + math.sin(ang) * L * (RX / RY) ** 0.6, CX - RX * 0.75, CX + RX * 0.75))
        y1 = float(np.clip(fork_y - math.cos(ang) * L, top_y + RY * 0.3, fork_y - 6))
        limb(cv, rng, fx, fork_y + 2, x1, y1, w_tr * 0.60, w_tr * 0.28, barkc * rng.uniform(0.85, 1.0), sag=F["crook"] * L * rng.normal(0, 0.3))
        prim.append((fx, fork_y, x1, y1))
    masses = []                                                       # (x, y, rx, ry, z, top, hue)
    for x, y, r in cand:
        # the nearest point on a primary limb carries it: a secondary limb out to the mass (seen in the gaps)
        best = None
        for x0, y0, x1, y1 in prim:
            for t in (0.45, 0.75, 1.0):
                px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                d = (px - x) ** 2 + (py - y) ** 2
                if best is None or d < best[0]:
                    best = (d, px, py, t)
        drop = holes[int(np.clip(y, 0, n - 1)), int(np.clip(x, 0, n - 1))] < cut
        if not drop or rng.random() < 0.5:
            limb(cv, rng, best[1], best[2], x, y + (0 if drop else r * 0.3), w_tr * 0.26 * (1.1 - 0.4 * best[3]), 1.0,
                 barkc * rng.uniform(0.75, 0.95), sag=F.get("droop", 0) * r * 0.5)
        if drop:
            continue
        masses.append((x, y, r * rng.uniform(1.0, 1.25), r * F["flat"] * rng.uniform(0.85, 1.1), rng.uniform(-1, 1),
                       float(np.clip(1 - (y - top_y) / (2 * RY), 0, 1)), rng.normal(0, 0.05)))
    # deep interior: dark leaves behind the masses, with holes (sky) by the species' gap
    for x, y, rx, ry, z, tp, h in masses:
        if rng.random() > F["gap"]:
            bough(cv, spr, pal * 0.30, rng, x + rng.normal(0, rx * 0.2), y + ry * 0.25, rx * 0.8, ry * 0.7, -1.0,
                  dens=0.45 * dens * (float(OPEN_K["interior"]) if opn else 1.0), top=0.2)
    for x, y, rx, ry, z, tp, h in sorted(masses, key=lambda m: m[4]):
        p = pal * np.array([1 + h, 1.0, 1 - h * 1.5]) * rng.uniform(0.92, 1.06)
        bough(cv, spr, p, rng, x, y, rx, ry, z, dens=dens, top=tp, ragged=0.34)
    if sp.get("twigs"):                                               # ash dieback: bare grey twigs out of the top
        for _ in range(22):
            a = rng.uniform(-2.6, -0.5)
            limb(cv, rng, CX + rng.uniform(-0.5, 0.5) * RX, CY, CX + math.cos(a) * RX * rng.uniform(0.7, 1.1),
                 CY + math.sin(a) * RY * rng.uniform(0.7, 1.1), 1.2, 0.5, np.array([0.50, 0.48, 0.44]))
    if sp.get("flowers") and V2_FIX.get("flowers"):
        _flower_heads(cv, rng, sp)
    if opn:
        leaf_border(cv, float(OPEN_K["border"]))
    crown_occlusion(cv, top_y, bot_y, F["ao"], F["under"])
    if sp.get("flowers") and not V2_FIX.get("flowers"):
        _flowers(cv, rng, sp)
    return cv.rgb, cv.cov


def pine_v2(species, sp, rng, n, variant=0, bark=(128, 76, 50)):
    """Scots pine as the glens and shelter belts show it: a tall stem, grey-brown below and orange-red in the crown,
    a few long limbs and flat, separate plates of needles lit on top, dark beneath, sky between them."""
    asset, leaf_m = LEAF_SET.get(species, LEAF_SET["pine"])
    pal = np.array(sp["pal"], float) / 255.0
    cv = Canvas(n, n)
    spr = sprites(asset, float(np.clip(leaf_m / 12.0 * n * 1.25, 4.5, 26.0)))
    top_y = n * (0.04 if not variant else 0.03)
    base_y = n * (0.60 if not variant else 0.46)                      # lowest plate
    lean = rng.normal(0, n * 0.04)
    low = np.array([0.42, 0.36, 0.30]) * 0.95
    high = np.array([0.66, 0.40, 0.26])
    tx_top = n * 0.5 + lean
    for i in range(24):                                               # stem in pieces: grey-brown low, orange high
        t0, t1 = i / 24, (i + 1) / 24
        y0, y1 = n * 0.999 + (top_y + n * 0.06 - n * 0.999) * t0, n * 0.999 + (top_y + n * 0.06 - n * 0.999) * t1
        c = low + (high - low) * np.clip((t0 - 0.35) / 0.4, 0, 1)
        limb(cv, rng, n * 0.5 + lean * t0 ** 1.5, y0, n * 0.5 + lean * t1 ** 1.5, y1, n * (0.022 - 0.014 * t0), n * (0.022 - 0.014 * t1), c)
    plates = []
    k_ = int(rng.integers(7, 10))
    for k in range(k_):
        t = (k + rng.uniform(0.1, 0.9)) / k_
        y = top_y + (base_y - top_y) * t
        sx = n * 0.5 + lean * (1 - t) ** 1.5
        sgn = 1 if k % 2 else -1
        reach = n * rng.uniform(0.16, 0.40) * (0.5 + 0.5 * t) if k else n * 0.12
        x1 = float(np.clip(sx + sgn * reach, n * 0.06 + reach * 0.55, n * 0.94 - reach * 0.55))
        y1 = y - reach * rng.uniform(0.15, 0.45)
        limb(cv, rng, sx, y + n * 0.02, x1, y1, n * 0.007, 1.3, high * 0.9, sag=-reach * 0.1)
        plates.append((x1, y1, reach * rng.uniform(0.45, 0.65), reach * rng.uniform(0.16, 0.24)))
        if reach > n * 0.2 and rng.random() < 0.7:
            xm = sx + (x1 - sx) * 0.45
            plates.append((xm, y1 + (y - y1) * 0.4 - n * 0.02, reach * 0.35, reach * 0.14))
    plates.append((n * 0.5 + lean, top_y + n * 0.06, n * 0.12, n * 0.07))
    for x, y, rx, ry in plates:
        bough(cv, spr, pal * 0.32, rng, x, y + ry * 0.4, rx * 0.95, ry * 0.7, -1.0, dens=0.7, top=0.1)
    for x, y, rx, ry in plates:
        bough(cv, spr, pal * rng.uniform(0.92, 1.08), rng, x, y - ry * 0.15, rx, ry * 0.85, rng.uniform(-0.3, 1), dens=1.2, top=0.9, ragged=0.4)
    crown_occlusion(cv, top_y, base_y + n * 0.06, 0.35, 0.5, bark_full=False)   # the red stem stands out of the plates
    return cv.rgb, cv.cov
