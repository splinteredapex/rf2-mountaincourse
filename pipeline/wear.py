"""Wear and ageing baked into the colour maps of race-day kit and printed boards (Chris, 13 Dec 2026, 0.19.2 lap: "All
tyre barriers need 'ageing'. They look too perfect right now ... scuffed, worn, rubber marks etc, especially at the
bottom. This should apply to lamppost wraps too. And sponsor hoardings.").

The scenery IBL materials are off (pbr.scenery.enabled: false), so everything here lives in the legacy maps: the albedo
(c_*.dds), the specular map (dirt and spray are matt) and a normal map of the creases. Switches: config/materials.yaml
`ageing` (enabled, barriers, pads, hoardings); off = the textures and UVs exactly as 0.19.2.

What the onboard films show (2023 slow lap and Hickman onboard, sheets 03_Quarterbridge and 04_Braddan_Bridge; 2025
onboard): red-and-white blocks and air fences with a grey-brown grime band at the foot, darkest in the bottom 10-20 cm
and fading out by 30-50 cm, road spray speckle above it, black tyre and footrest smears low down, the white panels
greyed (never paper white), the reds faded toward brick and pink, rain streaks from the top seam, and the covers
creased and slack between the straps. Printed boards (MOTUL etc. at Quarterbridge): the print faded, a dirty foot, the
banner slack between its ties. SEEN: where the wear sits and its colour. ESTIMATED: every amount, size and count.

Image convention: (H, W, 3) arrays with row 0 at the TOP of the face (v = 1), the ground at the bottom row (v = 0).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

import texgen

ROOT = Path(__file__).resolve().parents[1]
MUD = np.array([0.30, 0.27, 0.22])          # road film: grey-brown (sheets 03, 04: the foot of the white blocks)
RUBBER = np.array([0.045, 0.043, 0.042])    # tyre and footrest smears
_CFG = None


def cfg():
    """config/materials.yaml `ageing`, with defaults; {} parts read as on."""
    global _CFG
    if _CFG is None:
        import texbudget          # config/materials.yaml with the texture_budget items applied (ageing.barriers.size)
        c = texbudget.load().get("ageing") or {}
        _CFG = c
    return _CFG


def on(part):
    """Is ageing switched on for `part` (barriers, pads, hoardings)?"""
    c = cfg()
    if not c.get("enabled", False):
        return False
    p = c.get(part, {})
    return bool(p.get("enabled", True)) if isinstance(p, dict) else bool(p)


def part(name):
    c = cfg().get(name, {})
    return c if isinstance(c, dict) else {}


_LOOK = None


def look():
    """config/materials.yaml `barrier_look` (air-fence and board base look, 13 Dec 2026), or {} when it is off."""
    global _LOOK
    if _LOOK is None:
        import texbudget
        c = texbudget.load().get("barrier_look") or {}
        _LOOK = c if c.get("enabled", False) else {}
    return _LOOK


def look_spec(name, spec):
    """A material's entry with the barrier_look values laid over it (colour, reflect, spec); as given when off."""
    o = (look().get("materials") or {}).get(name)
    return {**spec, **o} if (o and spec is not None) else spec


def aged_barrier_materials():
    """Materials whose faces carry their own UVs (u metres along, v 0 at the foot to 1 at the top) when ageing is on."""
    return set(part("barriers").get("materials", [])) if on("barriers") else set()


# ----------------------------------------------------------------------------- building blocks
def _smooth(x, a, b):
    t = np.clip((x - a) / np.maximum(np.asarray(b, float) - a, 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def _grid(shape, size_m):
    """Metres along (u, left to right) and up (z, from the ground) for every texel."""
    h, w = shape
    u = (np.arange(w) + 0.5) / w * size_m[0]
    z = (h - 0.5 - np.arange(h)) / h * size_m[1]
    return np.broadcast_to(u[None, :], shape), np.broadcast_to(z[:, None], shape)


def _stamp(acc, shape, size_m, cx, cz, length, height, angle, strength, rng, wrap=True, streaky=True):
    """Add a soft elongated smear (alpha, 0..1) centred at (cx, cz) metres, `length` x `height`, into acc (max)."""
    h, w = shape
    W, H = size_m
    pu, pz = w / W, h / H
    R = int(np.ceil(max(length, height) * 0.6 * max(pu, pz))) + 2
    ci, rj = int(cx * pu), int(h - cz * pz)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    xm, zm = xx / pu, -yy / pz
    ca, sa = np.cos(angle), np.sin(angle)
    a = (xm * ca + zm * sa) / (length / 2)
    b = (-xm * sa + zm * ca) / (height / 2)
    r = a * a + b * b
    m = r < 1
    if not m.any():
        return
    val = (1 - r[m]) ** 0.6 * strength
    if streaky:            # tyre rubber goes on in streaks along the direction of the rub
        val = val * np.clip(0.75 + 0.25 * np.sin(b[m] * rng.uniform(5, 9) + rng.uniform(0, 6)), 0, 1)
    rows = rj + yy[m]
    cols = ci + xx[m]
    if wrap:
        cols %= w
        keep = (rows >= 0) & (rows < h)
    else:
        keep = (rows >= 0) & (rows < h) & (cols >= 0) & (cols < w)
    np.maximum.at(acc, (rows[keep], cols[keep]), val[keep])


def _lum(rgb):
    return rgb @ np.array([0.2126, 0.7152, 0.0722])


# ----------------------------------------------------------------------------- race-day kit
def kit(base, size_m, seed, strength=1.0, dirt_m=(0.30, 0.50), rubber=1.0, tile=True, white=None, grain=None):
    """Age a barrier cover. base: (H, W, 3) clean colour (or a colour triple; then `grain` (H, W) multiplies it).
    size_m: (metres along, metres high) of the map. Returns (rgb, rough, height): the aged colour, a roughness map
    (dirt is matt) and a crease height field in metres (for the normal map). tile: the map repeats along u (wrap the
    marks); white: treat as a white cover (greyed, shows dirt most) - None = from its brightness."""
    rng = np.random.default_rng(seed)
    if np.ndim(base) == 1:
        raise ValueError("kit: give an image")
    rgb = np.array(base, float)
    h, w = rgb.shape[:2]
    shape = (h, w)
    W, H = size_m
    u, z = _grid(shape, size_m)
    L0 = float(_lum(rgb.reshape(-1, 3)).mean())
    if white is None:
        white = L0 > 0.6
    s = float(strength)

    # 1. sun fade: toward a paler, greyer version of itself, patchy and stronger high up (the top faces the sky)
    patch = texgen.noise(shape, size_m, rng, f_lo=0.15, f_hi=2.0, beta=2.2)
    fade = np.clip((0.22 + 0.07 * patch + 0.08 * _smooth(z, 0.2, H)) * s, 0, 0.5)
    L = _lum(rgb)[..., None]
    pale = L * 0.82 + 0.16 if not white else L * 0.9
    rgb = rgb * (1 - fade[..., None]) + np.repeat(pale, 3, -1) * fade[..., None]
    if white:      # white PVC goes grey-cream: never paper white (sheet 04: the white blocks read about 0.75-0.8)
        rgb = rgb * np.array([0.90, 0.89, 0.86])

    # 2. general grime, blotchy
    blot = texgen.noise(shape, size_m, rng, f_lo=0.3, f_hi=5.0, beta=2.0)
    rgb *= (1 - (0.035 + 0.035 * white) * s * np.clip(blot + 0.6, 0, 2.5))[..., None]

    # 3. rain streaks from the top seam down
    streak = texgen.noise(shape, size_m, rng, f_lo=1.0, f_hi=40.0, beta=1.4, aniso=(1.0, 16.0))
    run = texgen.blur(np.clip(streak - 1.3, 0, 2), (1.5, 6)) * _smooth(z, 0.0, H * 0.9) ** 0.5
    rgb = rgb * (1 - 0.10 * s * (1 + white) * run)[..., None] + MUD * (0.04 * s * run)[..., None]

    # 4. road film at the foot: a band dirt_m high, its top ragged, darkest at the ground
    edge = texgen.noise((1, w), (W, 1.0), rng, f_lo=0.4, f_hi=6.0, beta=2.0)[0]
    top = dirt_m[0] + (dirt_m[1] - dirt_m[0]) * np.clip(0.5 + 0.35 * edge, 0, 1)
    rough_edge = texgen.noise(shape, size_m, rng, f_lo=4, f_hi=60, beta=1.6) * 0.04
    band = 1 - _smooth(z + rough_edge, 0.0, top[None, :])
    band = band ** 1.15
    foot = 1 - _smooth(z, 0.0, 0.12)                 # the bottom 10 cm: caked
    dirt = np.clip((0.6 + 0.12 * white) * band + 0.3 * foot, 0, 0.92) * s
    rgb = rgb * (1 - dirt[..., None]) + MUD * (0.85 + 0.2 * blot[..., None] * 0.2) * dirt[..., None]

    # 5. spray speckle above and in the band (dried droplets), thinning out by about 0.7 m
    sp = texgen.noise(shape, size_m, rng, f_lo=60, f_hi=300, beta=0.5)
    speck = (sp > 1.6) * (1 - _smooth(z, 0.05, 0.75)) * rng.uniform(0.35, 0.5)
    rgb = rgb * (1 - speck[..., None] * s) + MUD * 0.8 * (speck[..., None] * s)

    # 6. tyre and footrest rubber: black smears low down, rubbed along the road direction
    marks = np.zeros(shape)
    n = rng.poisson(max(1.0, W * 0.9 * rubber))
    for _ in range(n):
        cz = float(np.clip(rng.gamma(2.0, 0.12), 0.05, min(0.75, H * 0.65)))
        wide = rng.random() < 0.4          # a tyre's whole tread width rubbed on, or a narrow footrest / boot line
        _stamp(marks, shape, size_m, rng.uniform(0, W), cz, rng.uniform(0.3, 1.6), rng.uniform(0.10, 0.22) if wide else
               rng.uniform(0.03, 0.08), rng.normal(0, 0.12), rng.uniform(0.35, 0.7) if wide else rng.uniform(0.45, 0.9), rng, wrap=tile)
    for _ in range(rng.poisson(max(1.0, W * 0.6 * rubber))):     # thin black scuff lines (a bar end, a boot)
        _stamp(marks, shape, size_m, rng.uniform(0, W), float(np.clip(rng.gamma(2.0, 0.2), 0.05, H * 0.8)),
               rng.uniform(0.08, 0.5), 0.012, rng.normal(0, 0.35), rng.uniform(0.4, 0.75), rng, wrap=tile, streaky=False)
    marks *= min(1.0, s)
    rgb = rgb * (1 - marks[..., None]) + RUBBER * marks[..., None]

    # 7. abrasion: pale scratches on the colours, grey ones on the whites, mostly in the bottom half
    scr = np.zeros(shape)
    for _ in range(rng.poisson(W * 5 * s)):
        _stamp(scr, shape, size_m, rng.uniform(0, W), float(np.clip(rng.gamma(1.6, 0.25), 0.03, H * 0.95)),
               rng.uniform(0.03, 0.22), 0.006, rng.normal(0, 0.5), rng.uniform(0.3, 0.6), rng, wrap=tile, streaky=False)
    pale_scr = np.array([0.62, 0.60, 0.57]) if not white else np.array([0.45, 0.44, 0.42])
    rgb = rgb * (1 - scr[..., None]) + pale_scr * scr[..., None]

    # 8. creases: slack PVC between the straps, near-vertical folds and a few diagonal ones
    folds = texgen.noise(shape, size_m, rng, f_lo=1.5, f_hi=14, beta=2.2, aniso=(1.0, 4.0))
    diag = texgen.noise(shape, size_m, rng, f_lo=2.0, f_hi=10, beta=2.0, aniso=(0.5, 1.0))
    hgt = (folds * 0.008 + diag * 0.003)
    gx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * w / (2 * W)
    gz = (np.roll(hgt, 1, 0) - np.roll(hgt, -1, 0)) * h / (2 * H)
    shade = np.clip(1 + (-0.5 * gx + 0.8 * gz) * 0.25, 0.9, 1.08)
    rgb *= shade[..., None]

    rough = np.clip(0.45 + 0.4 * dirt + 0.25 * speck + 0.1 * run - 0.1 * marks, 0, 1)
    return np.clip(rgb, 0, 1), rough, hgt


def barrier_map(colour, grain_rgb, grain_tile_m, size_px, size_m, seed, strength=1.0, dirt_m=(0.3, 0.5)):
    """The aged map of a plain barrier material: `colour` (0..1) over its vinyl grain (resampled from the detail tile
    to this map's metres), then kit(). Returns rgb, rough, height."""
    w, h = size_px
    u, z = _grid((h, w), size_m)
    gh, gw = grain_rgb.shape[:2]
    gi = ((grain_tile_m - (z % grain_tile_m)) / grain_tile_m * gh).astype(int) % gh
    gj = ((u % grain_tile_m) / grain_tile_m * gw).astype(int) % gw
    g = grain_rgb[gi, gj]
    g = g / g.reshape(-1, 3).mean(0)
    g = 1 + (texgen.blur(g, 1.5) - 1) * 0.15   # the grain softened: the wear now carries the look
    base = np.clip(g * np.asarray(colour, float), 0, 1)
    return kit(base, size_m, seed, strength=strength, dirt_m=dirt_m)


# ----------------------------------------------------------------------------- printed boards
def board(art, size_m, seed, strength=1.0):
    """Age a printed board or banner (H, W, 3, 0..1; row 0 at the top of the print): the print faded, the banner slack
    between its ties (a gentle sag of the print and fold shading), stains and run marks, and a dirty foot. size_m:
    metres along and high of this image."""
    rng = np.random.default_rng(seed)
    a = np.array(art, float)
    h, w = a.shape[:2]
    shape = (h, w)
    W, H = size_m
    s = float(strength)
    u, z = _grid(shape, size_m)
    # sag: the print drops a little mid-span between ties (every ~2 m), a few pixels at most
    tie = float(rng.uniform(1.8, 2.4))
    ph = rng.uniform(0, tie)
    dip = np.sin(np.pi * (((u + ph) % tie) / tie)) ** 2 * 0.012 * s * (0.6 + 0.4 * z / H)    # metres
    dip += texgen.noise(shape, size_m, rng, f_lo=0.5, f_hi=3, beta=2.0) * 0.003 * s
    rows = np.clip(np.arange(h)[:, None] - dip * h / H, 0, h - 1)
    r0 = np.floor(rows).astype(int)
    r1 = np.minimum(r0 + 1, h - 1)
    t = (rows - r0)[..., None]
    cols = np.broadcast_to(np.arange(w)[None, :], shape)
    a = a[r0, cols] * (1 - t) + a[r1, cols] * t
    # fade: inks lose saturation and contrast, blacks lift (UV and rain)
    fade = np.clip((0.18 + 0.06 * texgen.noise(shape, size_m, rng, f_lo=0.2, f_hi=2, beta=2)) * s, 0, 0.4)[..., None]
    L = _lum(a)[..., None]
    a = a * (1 - fade) + (L * 0.85 + 0.12) * fade
    a = a * (1 - 0.06 * s) + 0.05 * s
    # folds: diagonal tension creases from the ties, and soft vertical slack
    fold = texgen.noise(shape, size_m, rng, f_lo=1.0, f_hi=8, beta=2.2, aniso=(1.0, 2.0))
    a *= np.clip(1 + 0.045 * s * fold, 0.85, 1.1)[..., None]
    # stains: soft brown blotches with a darker tide line, and run marks from the top
    st = np.zeros(shape)
    for _ in range(rng.poisson(W * 0.5 * s)):
        _stamp(st, shape, size_m, rng.uniform(0, W), rng.uniform(0.1, H), rng.uniform(0.1, 0.5), rng.uniform(0.08, 0.3),
               rng.uniform(0, np.pi), rng.uniform(0.1, 0.25), rng, streaky=False)
    a = a * (1 - st[..., None]) + MUD * 0.9 * st[..., None]
    streak = texgen.noise(shape, size_m, rng, f_lo=1.0, f_hi=40.0, beta=1.4, aniso=(1.0, 16.0))
    run = texgen.blur(np.clip(streak - 1.4, 0, 2), (1.5, 6)) * _smooth(z, 0.0, H)
    a *= (1 - 0.07 * s * run)[..., None]
    # the foot: road film over the bottom 20-30 cm of a board (half that on a high banner), speckle above
    edge = texgen.noise((1, w), (W, 1.0), rng, f_lo=0.4, f_hi=6.0, beta=2.0)[0]
    top = 0.2 + 0.1 * np.clip(0.5 + 0.35 * edge, 0, 1)
    band = (1 - _smooth(z, 0.0, top[None, :])) ** 1.5
    sp = texgen.noise(shape, size_m, rng, f_lo=60, f_hi=300, beta=0.5)
    speck = (sp > 1.7) * (1 - _smooth(z, 0.05, 0.5)) * 0.4
    dirt = np.clip(0.6 * band + speck, 0, 0.85) * s
    a = a * (1 - dirt[..., None]) + MUD * dirt[..., None]
    return np.clip(a, 0, 1)


# ----------------------------------------------------------------------------- the pad and block atlas
PAD_W, PAD_H = 2048, 1024
PAD_SIZE_M = (1.32, 1.6)            # a pole pad's sleeve: six sides of 0.22 m, 1.6 m high (street_furniture.POLE_PAD)
BLOCK_SIZE_M = (2.7, 1.05)          # a red or white foam block (street_furniture.block_barrier)
PAD_CELLS: dict[str, tuple[int, int, int, int]] = {}
for _k in range(4):
    PAD_CELLS[f"block_red_{_k}"] = (_k * 512, 0, 512, 256)
    PAD_CELLS[f"block_white_{_k}"] = (_k * 512, 256, 512, 256)
for _k, _n in enumerate(("pad_red_0", "pad_red_1", "pad_blue_0", "pad_banded_0", "pad_banded_1", "pad_white_0",
                         "pad_black_0", "pad_black_1")):      # black: the green posts' pads (film 2023 95-98 s)
    PAD_CELLS[_n] = (_k * 256, 512, 256, 512)
PAD_MAT = "race_pad"
# colours of the clean kit, 0..1 (atlas looks sign_red, steel_white, sign_blue as they were; the film's blocks are a
# brighter signal red, sheet 04)
PAD_RGB = {"red": (0.66, 0.11, 0.10), "white": (0.86, 0.86, 0.84), "blue": (0.12, 0.24, 0.52), "black": (0.07, 0.07, 0.075)}


def pad_uv(cell, a, b, pad=2.0):
    """OBJ (u, v) of the point (a, b) in 0..1 shares of a cell (a left to right, b ground to top), inset by pad px."""
    x, y, w, h = PAD_CELLS[cell]
    u = (x + pad + a * (w - 2 * pad)) / PAD_W
    v = 1 - (y + h - pad - b * (h - 2 * pad)) / PAD_H
    return (u, v)


def pad_cell(kind, x, y):
    """A cell for an item of `kind` (block_red, block_white, pad_red, pad_blue, pad_banded, pad_white) at (x, y),
    varied by place so neighbours never share a wear pattern."""
    names = [n for n in PAD_CELLS if n.rsplit("_", 1)[0] == kind]
    if not names:
        names = [n for n in PAD_CELLS if n.startswith("pad_red")]
    k = int(abs(x * 12.9898 + y * 78.233) * 43.7585) % len(names)
    return names[k]


def pad_atlas(seed=19, strength=1.0):
    """(rgb, rough, height) of the whole race_pad atlas (PAD_H x PAD_W)."""
    rgb = np.zeros((PAD_H, PAD_W, 3))
    rough = np.zeros((PAD_H, PAD_W))
    hgt = np.zeros((PAD_H, PAD_W))
    rng = np.random.default_rng(seed)
    grain = texgen.vinyl((256, 256), (1.0, 1.0), rng, seam_m=10.0)["rgb"]
    for i, (name, (x, y, w, h)) in enumerate(PAD_CELLS.items()):
        size_m = BLOCK_SIZE_M if name.startswith("block") else PAD_SIZE_M
        colour = name.split("_")[1]
        u, z = _grid((h, w), size_m)
        if colour == "banded":      # three bands, red-white-red, each a third of the sleeve
            band = np.floor(z / (size_m[1] / 3)).clip(0, 2)
            base = np.where((band % 2 == 0)[..., None], PAD_RGB["red"], PAD_RGB["white"])
        else:
            base = np.broadcast_to(np.asarray(PAD_RGB[colour]), (h, w, 3)).copy()
        gi = (np.arange(h) * 256 // h)[:, None] % 256
        gj = (np.arange(w) * 256 // w)[None, :] % 256
        g = grain[gi, gj]
        base = np.clip(base * (1 + (texgen.blur(g / g.mean(), 1.0) - 1) * 0.1), 0, 1)
        c, r, hh = kit(base, size_m, seed * 1000 + i, strength=strength,
                       dirt_m=(0.25, 0.45) if name.startswith("pad") else (0.30, 0.50),
                       rubber=0.6 if name.startswith("pad") else 1.0, tile=name.startswith("pad"),
                       white=colour == "white")
        if name.startswith("block"):  # a moulded block: a darker strap line 8 cm in from each end and soft shoulders
            for e in (0.08, size_m[0] - 0.08):
                c[:, np.abs(u[0] - e) < 0.012] *= 0.8
            c *= (1 - 0.12 * _smooth(z, size_m[1] * 0.85, size_m[1]))[..., None]
        rgb[y:y + h, x:x + w] = c
        rough[y:y + h, x:x + w] = r
        hgt[y:y + h, x:x + w] = hh
    return rgb, rough, hgt
