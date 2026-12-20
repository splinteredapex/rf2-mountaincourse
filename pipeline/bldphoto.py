"""Window glass and door leaves from CC0 photographs (T-115, 20 Dec 2026; docs/photo-textures.md "Buildings (T-115)").

Chris, 19 Dec 2026: the other track's texture use is "much better", "more photography, rather than building vectors";
the photographic textures work is "going to be critical". The houses' windows and doors were drawn (pipeline/textures.py
windows() and doors()). This module fills parts of those drawn cells from CC0 photographs (assets/cc0/building/<name>/
photo.jpg, Wikimedia Commons, each with its own source.json; credits assets/cc0/CREDITS.md), the same way
pipeline/plantphoto.py fills the moor plant cards: the drawn cell keeps its layout, outline, UVs, colours and depth.

  glass   (photo_windows) every glazed block of a window cell (each sash of a sash window, the whole glazing of a
          casement or cottage window, each pane column of a shopfront) takes a crop of real glass: reflections of
          sky, trees and the houses opposite, net curtains, curtains and blinds. The drawn frames, glazing bars,
          meeting rail, sill, reveal ring, normal map, AO, head and jamb shadow and the spec map (glass 0.85, so
          the glass still shines as glass with no reflection shader) are drawn over it exactly as before. The crop
          is scaled to the drawn glass's mean brightness x `level`, keeping `chroma` of its own colour.
  leaf    (photo_doors) the door leaf takes the light and shade of a photographed panelled door: mouldings, paint
          runs, wear. Luminance only (mean 1 over the leaf), multiplied into the drawn paint, so each of the eight
          door colours stays its own colour. The photo is warped piecewise-linearly so its panels land on the drawn
          panels (whose normal map and height are unchanged); the drawn letterbox and knob are painted on top.

Switches: config/materials.yaml texture_budget.items.photo_windows / photo_doors set cc0.bld_photo.windows / .doors.
Without them (the base config has no cc0.bld_photo) every function here returns None and windows() and doors() run
exactly as before: byte-identical maps (tests/test_bld_photo.py).
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PHOTOS = ROOT / "assets/cc0/building"
W = np.array([0.2126, 0.7152, 0.0722])


def _cfg(part):
    import texbudget
    e = ((texbudget.load().get("cc0") or {}).get("bld_photo") or {}).get(part)
    if not e or not e.get("enabled", True):
        return None
    return e


def windows_cfg():
    """cc0.bld_photo.windows when switched on (texture_budget item photo_windows), else None."""
    return _cfg("windows")


def doors_cfg():
    """cc0.bld_photo.doors when switched on (texture_budget item photo_doors), else None."""
    return _cfg("doors")


_cache = {}


def crop(spec):
    """A crop of a stored photo as float RGB 0..1. spec: [photo name, x0, y0, x1, y1] (fractions of the stored photo)."""
    name, box = spec[0], tuple(float(t) for t in spec[1:5])
    key = (name, box)
    if key not in _cache:
        f = PHOTOS / name / "photo.jpg"
        if not f.exists():
            raise FileNotFoundError(f"bld_photo: assets/cc0/building/{name}/photo.jpg missing")
        im = Image.open(f).convert("RGB")
        w, h = im.size
        _cache[key] = im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))
    return _cache[key]


def _fit(spec, shape):
    """The crop resized to shape (rows, cols), float RGB."""
    im = crop(spec).resize((int(shape[1]), int(shape[0])), Image.LANCZOS)
    return np.asarray(im, float) / 255


def _pick(pool, key):
    """A crop from `pool` chosen by a stable hash of `key` (the same atlas every build)."""
    h = sum((i + 1) * ord(c) for i, c in enumerate(key))
    return pool[h % len(pool)]


def _blocks(name, u, v, nc, rail, shop, fw):
    """Glazed blocks of a window cell: (role, mask) in the cell's pixels. u, v: the window inside its reveal ring."""
    inner = (u > fw) & (u < 1 - fw) & (v > fw) & (v < 1 - fw * (1.6 if not shop else 3.0))
    if shop:   # each pane column: the street reflected above, darker glass (the shop's floor, the pavement) below
        cols = [inner & (u >= k / nc) & (u < (k + 1) / nc) for k in range(nc)]
        return [("shop", c & (v < 0.5)) for c in cols] + [("shop_low", c & (v >= 0.5)) for c in cols]
    if rail:
        return [("upper", inner & (v < 0.5)), ("lower", inner & (v >= 0.5))]
    return [("whole", inner)]


def glass(C, name, g, u, v, nc, rail, shop, fw):
    """Window cell `name`'s glass picture g (cell, cell, 3) with every glazed block filled from a photo crop.
    C: cc0.bld_photo.windows {cells: {name: {role: [crop, ...]}} (the n-th block of a role takes the n-th crop),
    pools: {role: [crop, ...]} (cells without their own list: a crop chosen by a stable hash), level, chroma, contrast}.
    Roles: upper / lower (sashes), whole (casement, cottage, modern), shop / shop_low (shopfront pane columns)."""
    pools = C.get("pools") or {}
    over = (C.get("cells") or {}).get(name) or {}
    out = g.copy()
    seen = {}
    for k, (role, m) in enumerate(_blocks(name, u, v, nc, rail, shop, fw)):
        n = seen[role] = seen.get(role, -1) + 1
        if m.sum() < 16:
            continue
        if over.get(role):
            spec = over[role][n % len(over[role])]
        elif pools.get(role):
            spec = _pick(pools[role], f"{name}:{role}:{k}")
        else:
            continue
        ys, xs = np.nonzero(m)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        p = _fit(spec, (y1 - y0, x1 - x0))
        mm = m[y0:y1, x0:x1]
        Lp = p @ W
        if float(C.get("contrast", 1.0)) != 1.0:
            mL = Lp[mm].mean()
            p = np.clip(p + (float(C["contrast"]) - 1) * (Lp - mL)[..., None], 0, 1)
            Lp = p @ W
        Lp3 = Lp[..., None]
        p = Lp3 + float(C.get("chroma", 0.7)) * (p - Lp3)
        target = float((g[y0:y1, x0:x1][mm] @ W).mean()) * float(C.get("level", 1.0))
        p = np.clip(p * (target / max(float(Lp[mm].mean()), 1e-3)), 0, 1)
        blk = out[y0:y1, x0:x1]
        blk[mm] = p[mm]
    return out


def door_leaf(C, name, xx, yy):
    """The light and shade of a photographed door, for door cell `name`: a luminance multiplier over doors()' xx, yy
    (the door inside its reveal, 0..1; arrays of the cell's shape), mean 1 over the leaf, 1 outside it. The drawn leaf
    (xx 0.06-0.94, yy 0.19-1.0) and its four panels (x 0.16-0.46, 0.54-0.84; y 0.24-0.52, 0.60-0.94) are the targets;
    C.photo: [photo, x0, y0, x1, y1] = the leaf in the photo, C.panels_x / panels_y: the photo's panel edges as fractions
    of that crop (4 each), so the photo's panels land on the drawn ones (piecewise-linear warp). C.contrast scales the
    shade about 1; C.clip bounds it."""
    from scipy.ndimage import map_coordinates, gaussian_filter
    leaf_x, leaf_y = (0.06, 0.94), (0.19, 1.0)
    dx = [leaf_x[0], 0.16, 0.46, 0.54, 0.84, leaf_x[1]]
    dy = [leaf_y[0], 0.24, 0.52, 0.60, 0.94, leaf_y[1]]
    e = {**C, **(((C.get("cells") or {}).get(name)) or {})}
    px = [0.0, *[float(t) for t in e["panels_x"]], 1.0]
    py = [0.0, *[float(t) for t in e["panels_y"]], 1.0]
    L = np.asarray(crop(e["photo"]), float) / 255 @ W
    ih, iw = L.shape
    for bx in e.get("mask") or []:     # the photo's own hardware (brass, keyholes): filled from the paint above and below
        x0, y0, x1, y1 = round(bx[0] * iw), round(bx[1] * ih), round(bx[2] * iw), round(bx[3] * ih)
        k = max(2, (y1 - y0) // 4)
        top, bot = L[max(0, y0 - k):y0, x0:x1].mean(0), L[y1:y1 + k, x0:x1].mean(0)
        t = np.linspace(0, 1, y1 - y0)[:, None]
        L[y0:y1, x0:x1] = top * (1 - t) + bot * t
    if e.get("even"):    # the photo's own light falloff (sun on one side, shade at the foot) out: the game lights it
        Lb = gaussian_filter(L, float(e["even"]) * ih)
        L = L / np.clip(Lb / Lb.mean(), 0.3, 3.0)
    rows = int((yy[:, 0] > leaf_y[0]).sum()) or 1
    L = gaussian_filter(L, max(0.0, 0.5 * ih / rows - 0.5))     # the photo is bigger than the leaf: no aliasing
    sx = np.interp(xx, dx, px) * (iw - 1)
    sy = np.interp(yy, dy, py) * (ih - 1)
    s = map_coordinates(L, [sy, sx], order=1, mode="nearest")
    inside = (xx > leaf_x[0]) & (xx < leaf_x[1]) & (yy > leaf_y[0])
    m = s / max(float(s[inside].mean()), 1e-3)
    m = 1 + float(e.get("contrast", 1.0)) * (m - 1)
    lo, hi = e.get("clip", [0.55, 1.35])
    return np.where(inside, np.clip(m, float(lo), float(hi)), 1.0)


# ---------------------------------------------------------------------------------------------------------------------
# Round 2 (T-115, 20 Dec 2026; docs/photo-textures.md "Buildings, round 2"): the walls and the trims.
#
#   walls  (photo_walls_weather) the rendered walls (bld_render) drawn in the game on L2IBLSTANDARD with the grain alone:
#          a 4 m tile of even colour, so every house read as one flat tone (the material's 32 m macro is drawn only by
#          the legacy shader, which the game no longer uses for it). Here the albedo becomes one map over the macro's
#          tile (UV_A, 32 m), the grain repeated inside it at its own size, times a wall-scale weathering layer: broad
#          tone drift (repainting, damp, sun) and rain streaks laid from CC0 ambientCG leak decals
#          (assets/cc0/weathering/<name>/mask.png), each a crop of a decal at its own width and drop, its top faded so
#          a streak starts softly. Brightness and a little warmth only: the house keeps its paint (vertex colour).
#          The UVs are world metres (pipeline/scenery.py metre_uvs: u along the face, v = height), so every wall
#          shows its own part of the 32 m map: no two neighbouring houses carry the same stain.
#   trims  (photo_trims) the bld_wall atlas (flat cells: poles, frames, fascias, sills, surrounds; each quad maps the
#          whole cell, styles.cell_uv) drawn at `cell_px` a cell with each cell's colour kept as its mean, under the
#          light and shade a painted part has: a darker rim at the face's edges (the joints and the shadow line a
#          flat-shaded box lacks), grime toward the foot of each face, and the brightness grain of a CC0 photograph
#          of painted surface (`scan`, a cc0 set already in assets/cc0), stretched with the face as paint runs are.
#
# Switches: config/materials.yaml texture_budget.items.photo_walls_weather / photo_trims set cc0.bld_photo.walls /
# .trims. Without them every function here returns None and the maps are exactly as before (tests/test_bld_photo_r2.py).
# ---------------------------------------------------------------------------------------------------------------------
WEATHER = ROOT / "assets/cc0/weathering"


def walls_cfg():
    """cc0.bld_photo.walls when switched on (texture_budget item photo_walls_weather), else None."""
    return _cfg("walls")


def trims_cfg():
    """cc0.bld_photo.trims when switched on (texture_budget item photo_trims), else None."""
    return _cfg("trims")


_masks = {}


def decal_mask(name):
    """A weathering decal's darkening mask, float32 0..1 (rows: top of the stain first)."""
    if name not in _masks:
        f = WEATHER / name / "mask.png"
        if not f.exists():
            raise FileNotFoundError(f"bld_photo: assets/cc0/weathering/{name}/mask.png missing")
        _masks[name] = np.asarray(Image.open(f).convert("L"), np.float32) / 255
    return _masks[name]


def _seed(key):
    return sum((i + 1) * ord(c) for i, c in enumerate(str(key))) * 7919


def weather(C, px, tile_m, key="wall"):
    """The wall-scale weathering layer: (px, px, 3) float32 multiplier, mean luminance 1, periodic over tile_m.
    C: tone (std of the broad drift), tone_m [lo, hi] (its feature sizes, m), tone_aniso (over 1: drifts taller than
    wide, as rain and damp lay them), patches (soft repairs per 100 m2,
    patch_m, patch_amp), decals [names], density (streaks per 100 m2), width_m / drop_m [lo, hi] (a streak's width
    and height), crop [lo, hi] (the share of a decal's width one streak takes), fade (the top share faded in),
    streak [lo, hi] (darkening at the mask's full value), dirt [r, g, b] (per-channel weight of the darkening:
    blue a little more = a warm grey-brown stain). Image row 0 is the top (high v)."""
    import texgen
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(_seed(key))
    ppm = px / tile_m
    lo, hi = C.get("tone_m", [1.5, 8.0])
    L = 1 + float(C.get("tone", 0.03)) * texgen.noise((px, px), (tile_m, tile_m), rng, f_lo=1 / hi, f_hi=1 / lo, beta=2.0,
                                                      aniso=(1.0, float(C.get("tone_aniso", 1.0)))).astype(np.float32)
    # soft patches: a repair or a repainted strip, a little lighter or darker than the wall round it
    n_p = rng.poisson(float(C.get("patches", 0.0)) * tile_m * tile_m / 100)
    if n_p:
        P = np.zeros((px, px), np.float32)
        for _ in range(n_p):
            w, h = (rng.uniform(*C.get("patch_m", [0.6, 2.5])) * ppm for _ in range(2))
            x0, y0 = rng.uniform(0, px), rng.uniform(0, px)
            ys = np.arange(int(y0), int(y0 + h)) % px
            xs = np.arange(int(x0), int(x0 + w)) % px
            P[np.ix_(ys, xs)] += rng.choice([-1, 1]) * rng.uniform(0.5, 1.0)
        P = gaussian_filter(P, 0.12 * ppm, mode="wrap")
        L = L + float(C.get("patch_amp", 0.02)) * P
    dark = np.zeros((px, px), np.float32)
    names = list(C.get("decals") or [])
    n_s = rng.poisson(float(C.get("density", 0.0)) * tile_m * tile_m / 100) if names else 0
    for _ in range(n_s):
        m = decal_mask(names[int(rng.integers(len(names)))])
        mh, mw = m.shape
        f = rng.uniform(*C.get("crop", [0.3, 0.6]))
        x0 = int(rng.uniform(0, 1 - f) * mw)
        sub = m[:, x0:x0 + max(8, int(f * mw))]
        W_, H_ = max(2, int(rng.uniform(*C.get("width_m", [0.6, 2.0])) * ppm)), \
            max(2, int(rng.uniform(*C.get("drop_m", [0.8, 2.2])) * ppm))
        s = np.asarray(Image.fromarray((sub * 255).astype(np.uint8)).resize((W_, H_), Image.BILINEAR), np.float32) / 255
        if rng.random() < 0.5:
            s = s[:, ::-1]
        t = np.clip(np.arange(H_) / max(1.0, float(C.get("fade", 0.3)) * H_), 0, 1)
        s = s * (t * t * (3 - 2 * t))[:, None]                       # the top faded in: no hard line where it starts
        tx = np.clip(np.minimum(np.arange(W_), np.arange(W_)[::-1]) / max(1.0, 0.15 * W_), 0, 1)
        s = s * tx[None, :]                                          # and its sides, so no cut edge shows
        s = s * rng.uniform(*C.get("streak", [0.10, 0.20]))
        yy, xx = int(rng.uniform(0, px)), int(rng.uniform(0, px))
        ys, xs = np.arange(yy, yy + H_) % px, np.arange(xx, xx + W_) % px
        dark[np.ix_(ys, xs)] = np.maximum(dark[np.ix_(ys, xs)], s)
    d = np.asarray(C.get("dirt", [0.95, 1.0, 1.15]), np.float32)
    rgb = L[..., None] * (1 - dark[..., None] * d)
    rgb /= float((rgb.reshape(-1, 3) @ W.astype(np.float32)).mean())
    return np.clip(rgb, 0.2, 1.6).astype(np.float32)


def wall_albedo(C, name, col, dtile, mt):
    """The rendered wall's albedo over the macro tile mt (UV_A): the grain map `col` (dtile m a side) repeated to fill
    it, times weather(), reduced to C.px a side (None = the grain's own texel size). The weathering is a multiplier
    of mean 1 (luminance), so the mean colour, and every house's paint, stay as they were."""
    reps = int(round(mt / dtile))
    assert abs(reps * dtile - mt) < 1e-6, f"{name}: the macro tile {mt} m is not a multiple of the grain's {dtile} m"
    big = np.tile(np.asarray(col, np.float32), (reps, reps, 1))
    px = int(C.get("px") or big.shape[0])
    if px != big.shape[0]:
        big = _resize_rgb(big, px)
    return np.clip(big * weather(C, px, mt, key=name), 0, 1)


def _resize_rgb(a, px):
    return np.dstack([np.asarray(Image.fromarray(a[..., c].astype(np.float32), mode="F").resize((px, px), Image.BOX))
                      for c in range(3)])


def trim_cells(C, img, names, grid, cell_px):
    """The bld_wall atlas (uint8 (grid*cell_px)^2 x 3, flat cells) with each listed cell given a painted part's light
    and shade, its mean kept at the flat colour. Every quad face maps a whole cell (styles.cell_uv: cell top = the face's
    top), so the shade follows each face: grime toward its foot (foot, over the lower foot_h of the face), a faint
    shadow line under its top edge (head, head_h), and the brightness grain of a CC0 scan already in assets/cc0
    (C.scan: a set's albedo.jpg, high-passed, std `grain`). No left/right rim: a pole's facets are quads side by side,
    and a rim on each would stripe it. C.cells: the cell names (default: every cell but the lamps, lenses and glass)."""
    from scipy.ndimage import gaussian_filter
    out = img.astype(np.float32) / 255
    v = (np.arange(cell_px) + 0.5) / cell_px                       # 0 at the cell's top row (the face's top)
    up = 1 - v                                                     # height up the face, 0 at its foot
    fh, hh = float(C.get("foot_h", 0.18)), float(C.get("head_h", 0.06))
    t = np.clip(up / fh, 0, 1)
    prof = 1 - float(C.get("foot", 0.10)) * (1 - t * t * (3 - 2 * t))
    prof = prof * (1 - float(C.get("head", 0.05)) * np.clip(1 - (1 - up) / hh, 0, 1))
    g = np.zeros((cell_px, cell_px), np.float32)
    if C.get("scan") and float(C.get("grain", 0)) > 0:
        a = np.asarray(Image.open(ROOT / "assets/cc0" / C["scan"] / "albedo.jpg").convert("L").resize(
            (cell_px * 4, cell_px * 4), Image.BOX), np.float32)
        a = a - gaussian_filter(a, cell_px * 0.5, mode="wrap")
        a = a / (a.std() + 1e-6)
    skip = tuple(C.get("skip") or ("lamp_", "lens_", "window", "shopfront"))
    want = set(C.get("cells") or names)
    for i, n in enumerate(names):
        if n not in want or n.startswith(skip):
            continue
        r, c = divmod(i, grid)
        if C.get("scan") and float(C.get("grain", 0)) > 0:          # each cell its own crop of the scan
            y0, x0 = (_seed(n) // 7) % (cell_px * 3), (_seed(n) // 13) % (cell_px * 3)
            g = a[y0:y0 + cell_px, x0:x0 + cell_px] * float(C["grain"])
        m = (prof[:, None] * (1 + g))[..., None]
        m = m / m.mean()
        blk = out[r * cell_px:(r + 1) * cell_px, c * cell_px:(c + 1) * cell_px]
        out[r * cell_px:(r + 1) * cell_px, c * cell_px:(c + 1) * cell_px] = np.clip(blk * m, 0, 1)
    return np.round(out * 255).astype(np.uint8)
