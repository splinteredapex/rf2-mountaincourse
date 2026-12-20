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
