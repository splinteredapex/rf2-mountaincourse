"""Race-day advertising: one artwork per slot, so any slot can be swapped for another sponsor.

    python pipeline/hoardings.py     -> house boards: assets/hoardings/ad_NN.png (public)
                                        partner boards: private/hoardings/ad_NN.png (git-ignored)
                                        assets/hoardings/hoardings.csv (slot, brand, weight) + sheet

Slots, brands, colours and weights: config/hoardings.yaml. House brands (SplinteredApex, The Sim
Centre, The People's Bike, 3LEGS4WHEELS) use Chris's own artwork from assets/hoardings/source. Partner brands
(Chris, 2026-12-08: the brands agreed to their logos being used) use their official logo files, which
are kept out of this public repository: <logo>.svg or .png in the first of LOGO_DIRS that has it.
A partner board without its logo yet is a plain placeholder with the brand name.

Each board is 4 m x 1 m of print, repeated along banners and air fences (pipeline/scenery.py ad_slot()).
"""
import csv
from pathlib import Path

import numpy as np
import yaml

from PIL import ImageOps, Image, ImageColor, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/hoardings"
SRC = OUT / "source"
HUB_FONTS = Path("/home/user/splinteredapex-hub/brand/assets/fonts")   # Saira, OFL (optional)
W, H = 2048, 512

LOGO_DIRS = [ROOT / "private/brand_logos", Path("/mnt/project-files/rf2-mountaincourse/brand_logos")]
PRIVATE_OUT = ROOT / "private/hoardings"

# house boards keep their own designs: slot -> (name, bg, fg, accent, tagline)
HOUSE = {
    "01": ("SPLINTEREDAPEX", "#07090C", "#E8ECF1", "#00D4FA", "Telemetry Analysis and Setup Engineering"),
    "02": ("THE SIM CENTRE", "#0B0B0D", "#F4F4F4", "#D0202C", ""),
    "03": ("THE PEOPLE'S BIKE", "#141414", "#FFFFFF", "#FFFFFF", ""),          # white logo on near-black
    "04": ("3LEGS4WHEELS", "#FFFFFF", "#2B1720", "#2B1720", "FORMULA 1 PODCAST"),  # the logo's own plum on white
    "18": ("SPLINTEREDAPEX", "#00D4FA", "#07090C", "#07090C", ""),
}


def font(names, size):
    for n in names:
        for p in (HUB_FONTS / n, Path("/usr/share/fonts/truetype/dejavu") / n,
                  Path("/usr/share/fonts/truetype/liberation") / n):
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size=size)


BOLD_IT = ["Saira-BoldItalic.ttf", "LiberationSans-BoldItalic.ttf", "DejaVuSans-Bold.ttf"]
BOLD = ["Saira-Bold.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"]
PLAIN = ["Saira-SemiBold.ttf", "LiberationSans-Bold.ttf", "DejaVuSans.ttf"]
SERIF = ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"]


def fit(draw, text, fonts, max_w, size):
    while size > 20:
        f = font(fonts, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 6
    return font(fonts, size)


def centre_text(d, text, f, cx, cy, fill):
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    d.text((cx - (r - l) / 2 - l, cy - (b - t) / 2 - t), text, font=f, fill=fill)


def house_board(slot):
    name, bg, fg, acc, tag = HOUSE[slot]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    if slot in ("01", "18"):   # SplinteredApex lockup, unaltered, with clear space (dark or light version)
        wm = Image.open(SRC / ("splinteredapex-wordmark-dark.png" if slot == "01" else "splinteredapex-wordmark-light.png")).convert("RGBA")
        if slot == "18":
            img = Image.new("RGB", (W, H), "#F4F6F8")
            d = ImageDraw.Draw(img)
        wm = wm.resize((int(W * 0.8), int(W * 0.8 * wm.height / wm.width)), Image.LANCZOS)
        img.paste(wm, ((W - wm.width) // 2, (H - wm.height) // 2 - (30 if tag else 0)), wm)
        if tag:
            centre_text(d, tag.upper(), font(PLAIN, 40), W / 2, H - 70, "#A9B4C2")
        return img
    if slot == "02":   # The Sim Centre: supplied logo (200 px) at native-ish size, name typeset sharp
        logo = Image.open(SRC / "sim-centre-logo.jpg").convert("RGB")
        img = Image.new("RGB", (W, H), logo.getpixel((3, 3)))   # the logo's own black, so no square shows
        d = ImageDraw.Draw(img)
        logo = logo.resize((H - 40, H - 40), Image.LANCZOS)
        for x0 in (40, W - H + 0):
            img.paste(logo, (x0, 20))
        f = fit(d, "THE SIM CENTRE", BOLD_IT, W - 2 * H - 40, 220)
        centre_text(d, "THE SIM CENTRE", f, W / 2, H / 2 - 10, fg)
        d.rectangle([H + 20, H - 90, W - H - 20, H - 78], fill=acc)
        return img
    if slot == "03":   # The People's Bike: supplied logo (white on transparent), three across
        logo = Image.open(SRC / "peoples-bike-logo.png").convert("RGBA")
        h = H - 120
        logo = logo.resize((int(h * logo.width / logo.height), h), Image.LANCZOS)
        gap = (W - 3 * logo.width) / 4
        for k in range(3):
            img.paste(logo, (int(gap + k * (logo.width + gap)), 60), logo)
        return img
    # 04: 3LEGS4WHEELS Formula 1 Podcast: supplied logo cropped to its artwork, plum rules top and bottom
    logo = Image.open(SRC / "3l4w-logo.jpg").convert("RGB")
    logo = logo.crop(ImageOps.invert(logo.convert("L")).point(lambda v: 255 if v > 55 else 0).getbbox())
    h = H - 110
    logo = logo.resize((int(h * logo.width / logo.height), h), Image.LANCZOS)
    img.paste(logo, ((W - logo.width) // 2, (H - h) // 2))
    d.rectangle([0, 0, W, 18], fill=acc)
    d.rectangle([0, H - 18, W, H], fill=acc)
    return img


def find_logo(stem):
    for d_ in LOGO_DIRS:
        for ext in (".svg", ".png", ".webp", ".jpg", ".jpeg"):
            p = d_ / f"{stem}{ext}"
            if p.exists():
                return p
    return None


def load_logo(path, width=2400, key=None):
    """Official logo as RGBA, transparent margins trimmed. SVG is rasterised (cairosvg) at `width`."""
    if path.suffix == ".svg":
        import io
        import cairosvg
        im = Image.open(io.BytesIO(cairosvg.svg2png(url=str(path), output_width=width))).convert("RGBA")
    else:
        im = Image.open(path).convert("RGBA")
    a = np.asarray(im)[..., 3]
    if a.min() == 255:                       # opaque file: its corner colour (or `key`) is the background
        rgb = np.asarray(im)[..., :3].astype(int)
        corner = np.array(ImageColor.getrgb(key)) if key else rgb[2, 2]
        a = (np.abs(rgb - corner).sum(-1) > 40).astype(np.uint8) * 255
    m = a > 8                                # trim to the logo; ignore specks (a stray dot on a tile)
    cols = np.nonzero(m.sum(0) > 0.02 * m.shape[0])[0]
    rows = np.nonzero(m.sum(1) > 0.004 * m.shape[1])[0]
    if len(cols) and len(rows):
        im = im.crop((cols.min(), rows.min(), cols.max() + 1, rows.max() + 1))
    return im


def partner_board(b):
    """Official logo centred on the brand colour; variant boards show it twice, smaller, with a rule."""
    bg, fg = b.get("bg", "#FFFFFF"), b.get("fg", "#000000")
    path = find_logo(b["logo"])
    if path is None:                         # placeholder until the official logo arrives
        img = Image.new("RGB", (W, H), bg)
        d = ImageDraw.Draw(img)
        name = b["brand"].upper()
        centre_text(d, name, fit(d, name, BOLD, W - 300, 280), W / 2, H / 2, fg)
        return img, False
    src = Image.open(path).convert("RGBA") if path.suffix != ".svg" else None
    if src is not None and np.asarray(src)[..., 3].min() == 255:   # opaque file: board takes its own colour
        bg = b.get("logo_bg") or "#%02x%02x%02x" % tuple(int(v) for v in np.asarray(src)[2, 2, :3])
    logo = load_logo(path, key=b.get("logo_bg") if src is not None and np.asarray(src)[..., 3].min() == 255 else None)
    if src is not None and np.asarray(src)[..., 3].min() == 255 and not b.get("logo_bg"):
        # cut-out on the file's own colour; keep the colours inside the logo
        pass
    img = Image.new("RGB", (W, H), bg)
    box_w, box_h = (W * 0.82, H * float(b.get("logo_h", 0.66))) if not b.get("variant") else (W * 0.38, H * 0.56)
    k = min(box_w / logo.width, box_h / logo.height)
    lg = logo.resize((max(1, int(logo.width * k)), max(1, int(logo.height * k))), Image.LANCZOS)
    if b.get("variant"):
        xs = [W * 0.25, W * 0.75]
    else:                                    # compact logos repeat across the board instead of floating alone
        n = 1 if lg.width > W * 0.42 else (2 if lg.width > W * 0.26 else 3)
        xs = [W * (k_ + 0.5) / n for k_ in range(n)]
    for cx in xs:
        img.paste(lg, (int(cx - lg.width / 2), int(H / 2 - lg.height / 2)), lg)
    if b.get("variant"):
        ImageDraw.Draw(img).rectangle([W / 2 - 4, H * 0.2, W / 2 + 4, H * 0.8], fill=fg)
    return img, True


def main():
    cfg = yaml.safe_load((ROOT / "config/hoardings.yaml").read_text())["boards"]
    OUT.mkdir(parents=True, exist_ok=True)
    PRIVATE_OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("ad_*.png"):         # partner boards never live in the public folder
        if old.stem.split("_")[1] not in HOUSE:
            old.unlink()
    rows, imgs = [], []
    for b in cfg:
        slot = b["slot"]
        if b.get("house"):
            img, origin, dest = house_board(slot), "house artwork", OUT
        else:
            img, have = partner_board(b)
            origin, dest = ("official logo" if have else "placeholder (logo missing)"), PRIVATE_OUT
        img.save(dest / f"ad_{slot}.png")
        imgs.append(img)
        rows.append({"slot": f"ad_{slot}", "name": b["brand"], "weight": b["weight"], "house": int(bool(b.get("house"))),
                     "origin": origin})
    with (OUT / "hoardings.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    sheet = Image.new("RGB", (W // 4 * 3, H // 4 * ((len(imgs) + 2) // 3)), "#202020")
    for i, im in enumerate(imgs):
        sheet.paste(im.resize((W // 4, H // 4)), ((i % 3) * W // 4, (i // 3) * H // 4))
    sheet.save(PRIVATE_OUT / "hoardings_sheet.png")       # shows partner logos: private
    missing = [r["name"] for r in rows if r["origin"].startswith("placeholder")]
    print(f"{len(rows)} boards: house in {OUT}, partners in {PRIVATE_OUT}; logos missing: {sorted(set(missing)) or 'none'}")
    return missing


if __name__ == "__main__":
    main()
