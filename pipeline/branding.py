"""Branding drawn as images on landmarks: one small alpha-tested atlas (material bld_brand) of panels from
config/branding.yaml (the Grandstand tower bands, the Quarterbridge and Creg-ny-Baa lettering, the Bungalow banner).

    python pipeline/branding.py      -> assets/branding/panels/<id>.png (committed) and out/branding_sheet.png

The panels are rendered once from the logo files in assets/branding (sources: assets/branding/SOURCES.md) and system
fonts, and committed, so a build needs neither fonts nor the logo converter. A build packs them into the atlas
(atlas(), cached) and pipeline/landmark_models.py draws a panel as a quad with that cell's UVs (panel_uv()).
config/branding.yaml `enabled: false` puts the block letters back everywhere.
"""
from __future__ import annotations

import functools
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageColor, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/branding"
PANELS = ASSETS / "panels"
MATERIAL = "bld_brand"
FONT_DIRS = [Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/truetype/liberation"),
             Path("/usr/share/fonts/truetype/liberation2")]
# BRANDING_FONTS=<dir>: a folder of extra fonts for re-rendering the panels (e.g. the OFL UnifrakturMaguntia for Ginger
# Hall's blackletter, assets/branding/SOURCES.md); the rendered panels are committed, so a build never needs it
import os as _os
if _os.environ.get("BRANDING_FONTS"):
    FONT_DIRS.insert(0, Path(_os.environ["BRANDING_FONTS"]))


@functools.lru_cache(maxsize=1)
def config():
    p = ROOT / "config/branding.yaml"
    return yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else {"enabled": False, "panels": {}}


def enabled(pid=None):
    """True when images are on (config/branding.yaml) and, if given, the panel exists."""
    c = config()
    return bool(c.get("enabled")) and (pid is None or pid in (c.get("panels") or {}))


def _font(names, size):
    for n in names:
        for d in FONT_DIRS:
            if (d / n).exists():
                return ImageFont.truetype(str(d / n), size)
    return ImageFont.load_default(size=size)


def _logo(name):
    """A logo from assets/branding as RGBA, trimmed to its art (pipeline/hoardings.load_logo), with stray specks
    (isolated blobs under 0.05 % of the art, e.g. the dots in the Commons Monster Energy file) cleared."""
    import hoardings
    from scipy import ndimage
    im = hoardings.load_logo(ASSETS / name)
    a = np.asarray(im).copy()
    lab, n = ndimage.label(a[..., 3] > 8)
    if n > 1:
        sizes = ndimage.sum(np.ones(lab.shape), lab, index=np.arange(1, n + 1))
        small = np.isin(lab, np.nonzero(sizes < 0.0005 * lab.size)[0] + 1)
        a[small, 3] = 0
        im = Image.fromarray(a)
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    return im


def _text_mask(text, font_names, spacing=0.0, arch=0.0):
    """The text as a big greyscale mask, letters set one by one (spacing: share of the size added between them).
    arch: share of the mask's height by which the middle glyph stands above the ends (letters stay upright)."""
    size = 400
    f = _font(font_names, size)
    glyphs = [(ch, f.getlength(ch), f.getbbox(ch)) for ch in text]
    caps = f.getbbox("H")
    y0 = min([g[2][1] for g in glyphs if g[0].strip()] + [caps[1]])
    y1 = max([g[2][3] for g in glyphs if g[0].strip()] + [caps[3]])
    adv = [g[1] + spacing * size for g in glyphs]
    tw, th = sum(adv) - spacing * size, y1 - y0
    a_ = min(max(arch, 0.0), 0.8)
    raise_ = int(th * a_ / (1 - a_))
    pad = int(size * 0.2)
    big = Image.new("L", (int(tw) + 2 * pad, int(th + raise_) + 2 * pad), 0)
    d = ImageDraw.Draw(big)
    x = pad
    for (ch, a1, _), a2 in zip(glyphs, adv):
        xc = ((x - pad + a1 / 2) - tw / 2) / max(tw / 2, 1)
        d.text((x, pad + raise_ - raise_ * (1 - xc * xc) - y0), ch, font=f, fill=255)
        x += a2
    return big.crop(big.getbbox() or (0, 0, 1, 1))


def render_panel(pid, spec, C=None):
    """One panel as an RGBA image at its pixel size. Text items with the same `group` share one letter size (the
    largest that fits every box of the group)."""
    C = C or config()
    ppm = float(spec.get("px_per_m", C.get("px_per_m", 160)))
    wm, hm = (float(v) for v in spec["size_m"])
    W, H = int(round(wm * ppm)), int(round(hm * ppm))
    maxw = int(C.get("atlas_w", 2048)) - 2 * int(C.get("pad_px", 8))
    if W > maxw:
        H, W = int(H * maxw / W), maxw
    bg = spec.get("bg")
    inks = [it["ink"] for it in spec.get("items", []) if it.get("ink")]
    if bg:
        img = Image.new("RGBA", (W, H), ImageColor.getrgb(bg) + (255,))
    else:   # cut-out lettering: colour the clear texels with the ink, so filtering never pulls in a fringe
        img = Image.new("RGBA", (W, H), ImageColor.getrgb(inks[0] if inks else "#000000") + (0,))
    fonts = C.get("fonts") or {}
    items = []
    for it in spec.get("items", []):
        x0, y0, x1, y1 = (float(v) for v in it.get("box", [0, 0, 1, 1]))
        bw, bh = (x1 - x0) * W, (y1 - y0) * H
        if it.get("rect"):                          # a plain filled box (a sign's ground, border or strip)
            src = Image.new("RGBA", (max(1, int(round(bw))), max(1, int(round(bh)))), ImageColor.getrgb(it["rect"]) + (255,))
        elif it.get("ellipse") or it.get("polygon"):
            # a drawn shape filling its box (14 Dec, Co-op and Costa signs drawn by us, no logo file): `ellipse` fills an
            # ellipse, `polygon` the points [[x, y], ...] as shares of the box; drawn 4x and scaled down (smooth edges)
            sw, shh = max(1, int(round(bw))), max(1, int(round(bh)))
            m4 = Image.new("L", (sw * 4, shh * 4), 0)
            d4 = ImageDraw.Draw(m4)
            if it.get("ellipse"):
                d4.ellipse((0, 0, sw * 4 - 1, shh * 4 - 1), fill=255)
            else:
                d4.polygon([(float(px_) * (sw * 4 - 1), float(py_) * (shh * 4 - 1)) for px_, py_ in it["points"]], fill=255)
            col = it.get("ellipse") or it.get("polygon")
            src = Image.new("RGBA", (sw, shh), ImageColor.getrgb(col) + (0,))
            src.putalpha(m4.resize((sw, shh), Image.LANCZOS))
        elif it.get("image"):
            src = _logo(it["image"])
            if it.get("crop"):                      # part of a logo (the Monster claw alone), shares of the trimmed logo
                cx0, cy0, cx1, cy1 = (float(v) for v in it["crop"])
                src = src.crop((int(cx0 * src.width), int(cy0 * src.height), int(cx1 * src.width), int(cy1 * src.height)))
                src = src.crop(src.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
            if it.get("tint"):                      # the logo in one colour (RST's white outline on a white sign)
                t_ = Image.new("RGBA", src.size, ImageColor.getrgb(it["tint"]) + (0,))
                t_.putalpha(src.getchannel("A"))
                src = t_
        else:
            src = _text_mask(str(it["text"]), fonts.get(it.get("font", "sans"), [it.get("font", "arial.ttf")]),
                       float(it.get("spacing", 0.0)), float(it.get("arch", 0.0)) / max(y1 - y0, 1e-6))
        items.append([it, (x0, y0, x1, y1, bw, bh), src, min(bw / src.width, bh / src.height)])
    for e in items:
        if e[0].get("group") is not None:
            e[3] = min(f[3] for f in items if f[0].get("group") == e[0]["group"])
    for it, (x0, y0, x1, y1, bw, bh), src, k in items:
        m = src.resize((max(1, int(src.width * k)), max(1, int(src.height * k))), Image.LANCZOS)
        if m.mode == "L":
            lay = Image.new("RGBA", m.size, ImageColor.getrgb(it.get("ink", "#000000")) + (0,))
            lay.putalpha(m)
        else:
            lay = m
        al = it.get("align", "centre")
        px = x0 * W if al == "left" else (x1 * W - lay.width if al == "right" else x0 * W + (bw - lay.width) / 2)
        py = y0 * H + (bh - lay.height) / 2
        if bg:
            img.alpha_composite(lay, (int(px), int(py)))
        else:
            a = img.getchannel("A")
            box = (int(px), int(py), int(px) + lay.width, int(py) + lay.height)
            if it.get("clear"):                     # a hole cut through the cut-out (a letter's counter)
                a.paste(Image.fromarray(np.minimum(np.asarray(a.crop(box)), 255 - np.asarray(lay.getchannel("A")))), box[:2])
            else:
                a.paste(Image.fromarray(np.maximum(np.asarray(a.crop(box)), np.asarray(lay.getchannel("A")))), box[:2])
            img.putalpha(a)
    return img


def panel_image(pid):
    """The committed panel (assets/branding/panels/<id>.png), rendered now if it is missing."""
    p = PANELS / f"{pid}.png"
    if p.exists():
        return Image.open(p).convert("RGBA")
    return render_panel(pid, config()["panels"][pid])


@functools.lru_cache(maxsize=1)
def atlas():
    """(RGBA float array, {panel id: (u0, v0, u1, v1)}) with OBJ v (0 at the bottom). Shelf-packed by height into
    atlas_w wide, height the next power of two; each cell padded with its own edge texels so mip levels do not bleed."""
    C = config()
    pad = int(C.get("pad_px", 8))
    AW = int(C.get("atlas_w", 2048))
    ims = {pid: panel_image(pid) for pid in (C.get("panels") or {})}
    # tall panels (a vertical banner) stand in a column at the right; the shelves fill the width beside them
    tall = sorted((k for k in ims if ims[k].height > 2.5 * ims[k].width and ims[k].height > 400), key=lambda k: k)
    col_pos, cx, col_h = {}, AW, 0
    for pid in tall:
        cx -= ims[pid].width + 2 * pad
        col_pos[pid] = (cx, 0)
        col_h = max(col_h, ims[pid].height + 2 * pad)

    def shelves(order):
        pos, x, y, row_h = dict(col_pos), 0, 0, 0
        for pid in order:
            if pid in col_pos:
                continue
            w, h = ims[pid].width + 2 * pad, ims[pid].height + 2 * pad
            if x + w > (cx if y < col_h else AW):
                x, y, row_h = 0, y + row_h, 0
            pos[pid] = (x, y)
            x += w
            row_h = max(row_h, h)
        return pos, max(y + row_h, col_h)
    # shelf packing, tallest first; of a few orders within a shelf height, the one that packs lowest (so adding or
    # renaming a panel does not tip the atlas into the next power of two by the luck of the order)
    tries = [sorted(ims, key=f) for f in (lambda k: (-ims[k].height, k), lambda k: (-ims[k].height, -ims[k].width, k),
                                          lambda k: (-ims[k].height, ims[k].width, k), lambda k: (-ims[k].width * ims[k].height, k))]
    pos, used = min((shelves(o) for o in tries), key=lambda r: r[1])

    def first_fit(order):
        # each panel on the first shelf with room for it (a shelf is as high as its first, tallest panel), a new shelf
        # only when none has: fills the ends of the shelves that the packing above leaves empty
        pos_, rows, y_next = dict(col_pos), [], 0
        for pid in order:
            if pid in col_pos:
                continue
            w, h = ims[pid].width + 2 * pad, ims[pid].height + 2 * pad
            for r in rows:
                if h <= r[1] and r[2] + w <= (cx if r[0] < col_h else AW):
                    pos_[pid] = (r[2], r[0])
                    r[2] += w
                    break
            else:
                rows.append([y_next, h, w])
                pos_[pid] = (0, y_next)
                y_next += h
        return pos_, max(y_next, col_h)

    def pow2(n):
        p = 1
        while p < n:
            p *= 2
        return p
    # T-068 (18 Dec 2026): used only when it keeps the atlas a power of two lower (the Swan's two panels tipped it from
    # 2048 to 4096 texels high with 51 rows to spare), so an atlas that fits keeps its layout and every UV
    ff = min((first_fit(o) for o in tries), key=lambda r: r[1])
    if pow2(ff[1]) < pow2(used):
        pos, used = ff
    AH = 1
    while AH < used:
        AH *= 2
    out = np.zeros((AH, AW, 4))
    uv = {}
    for pid, (x, y) in pos.items():
        a = np.asarray(ims[pid], float) / 255.0
        cut = a[..., 3].min() < 1.0
        a = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), mode="edge")
        if cut:                                   # lettering: the margin stays clear (no streaks from edge letters)
            a[:pad, :, 3] = a[-pad:, :, 3] = a[:, :pad, 3] = a[:, -pad:, 3] = 0
        out[y:y + a.shape[0], x:x + a.shape[1]] = a
        u0, u1 = (x + pad + 0.5) / AW, (x + a.shape[1] - pad - 0.5) / AW
        v1, v0 = 1 - (y + pad + 0.5) / AH, 1 - (y + a.shape[0] - pad - 0.5) / AH
        uv[pid] = (u0, v0, u1, v1)
    return out, uv


def panel_uv(pid):
    """UVs for a quad drawn [bottom left, bottom right, top right, top left] (landmark_models.rect's order)."""
    u0, v0, u1, v1 = atlas()[1][pid]
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def aspect(pid):
    """Panel width over height (from its size_m), to size a quad from its height."""
    w, h = config()["panels"][pid]["size_m"]
    return float(w) / float(h)


def main():
    C = config()
    PANELS.mkdir(parents=True, exist_ok=True)
    keep = set()
    for pid, spec in (C.get("panels") or {}).items():
        im = render_panel(pid, spec, C)
        im.save(PANELS / f"{pid}.png")
        keep.add(f"{pid}.png")
        print(f"{pid}: {im.width} x {im.height}")
    for old in PANELS.glob("*.png"):
        if old.name not in keep:
            old.unlink()
    atlas.cache_clear()
    a, uv = atlas()
    sheet = Image.new("RGB", (a.shape[1], a.shape[0]), (120, 30, 120))     # magenta shows the cut-out
    sheet.paste(Image.fromarray((a[..., :3] * 255).astype(np.uint8)), (0, 0),
                Image.fromarray((a[..., 3] * 255).astype(np.uint8)))
    (ROOT / "out").mkdir(exist_ok=True)
    sheet.save(ROOT / "out/branding_sheet.png")
    mb = a.shape[0] * a.shape[1] * 4 / 3 / 1e6     # DXT5 is 1 byte a texel, mips a third more
    print(f"atlas {a.shape[1]} x {a.shape[0]}, {len(uv)} panels, about {mb:.1f} MB per DXT5 map with mips -> out/branding_sheet.png")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
