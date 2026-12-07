"""Race-day advertising: one artwork per slot, so any slot can be swapped for a real sponsor later.

    python pipeline/hoardings.py     -> assets/hoardings/ad_NN.png + assets/hoardings/hoardings.csv

Rule (Chris, 2026-12-07): no real brands, logos or TT / event marks. House brands use their own
artwork (SplinteredApex wordmark from splinteredapex-hub brand/assets, The Sim Centre logo supplied by
Chris); the rest are invented names in a believable race-day style. To put a real sponsor in a slot,
replace its PNG (4:1, any size, e.g. 2048x512) with permission and rebuild the textures. Adding
slots: list the new ad_NN and af_ad_NN in config/surfaces.yaml (barrier and air_fence).

Each board is 4 m x 1 m of print, repeated along banners and air fences. Slots are spread along the
lap by weight, house brands heavier at the Grandstand, Bray Hill, Ballaugh, Parliament Square,
the Bungalow and Creg-ny-Baa (pipeline/scenery.py ad_slot()).
"""
import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/hoardings"
SRC = OUT / "source"
HUB_FONTS = Path("/home/user/splinteredapex-hub/brand/assets/fonts")   # Saira, OFL (optional)
W, H = 2048, 512

# slot, name shown, kind, weight, house brand?, background, text colour, accent, tagline
BRANDS = [
    ("01", "SPLINTEREDAPEX", "house", 4, True, "#07090C", "#E8ECF1", "#00D4FA", "Telemetry Analysis and Setup Engineering"),
    ("02", "THE SIM CENTRE", "house", 4, True, "#0B0B0D", "#F4F4F4", "#D0202C", ""),
    ("03", "THE PEOPLE'S BIKE", "house", 3, True, "#F5B800", "#111111", "#111111", ""),
    ("04", "3L4W", "house", 3, True, "#101820", "#FFFFFF", "#E10600", "FORMULA 1 PODCAST"),
    ("05", "TORQHAVEN", "tooling", 2, False, "#C8102E", "#FFFFFF", "#111111", "PROFESSIONAL TOOLS"),
    ("06", "IRONCASK", "tooling", 1, False, "#1E1E1E", "#F2A900", "#F2A900", "TORQUE WRENCHES  SOCKETS  STANDS"),
    ("07", "VELMORA", "bike maker", 2, False, "#0A2240", "#FFFFFF", "#7FB3E8", "MOTORCYCLES"),
    ("08", "KESTREL MOTO", "bike maker", 1, False, "#FFFFFF", "#202020", "#2E7D32", "BUILT TO BE RIDDEN"),
    ("09", "CORVANE", "engine maker", 2, False, "#2B2B2B", "#E0E0E0", "#FF6A00", "POWERTRAIN"),
    ("10", "NORTHSTRAND", "fuel", 2, False, "#006241", "#FFFFFF", "#FFD100", "FUELS"),
    ("11", "VISCARA", "oil", 2, False, "#111111", "#FFC72C", "#FFC72C", "RACING LUBRICANTS"),
    ("12", "GRINDELL", "tyres", 2, False, "#FFD200", "#0A0A0A", "#0A0A0A", "TYRES"),
    ("13", "ARDENT", "tyres", 1, False, "#0B3D91", "#FFFFFF", "#FFFFFF", "ROAD AND TRACK TYRES"),
    ("14", "SNAEFELL COAST", "tourism", 2, False, "#00507A", "#FFFFFF", "#9CD8F0", "ISLAND HOLIDAYS"),
    ("15", "KERROO", "drinks", 1, False, "#E8F4FA", "#00507A", "#00A0DC", "SPRING WATER"),
    ("16", "RAMSEY QUAY ALES", "local", 1, False, "#4A2511", "#F3E3C3", "#F3E3C3", "BREWED ON THE ISLAND"),
    ("17", "GLENFADA MOTORS", "local", 1, False, "#FFFFFF", "#8B0000", "#8B0000", "SALES  SERVICE  MOT"),
    ("18", "BRAMWELL & SONS", "local", 1, False, "#1C3F2B", "#F5F5F0", "#C9A227", "BUILDERS MERCHANTS"),
]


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


def board(slot, name, kind, bg, fg, acc, tag):
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    if slot == "01":   # SplinteredApex wordmark, unaltered, on carbon with clear space
        wm = Image.open(SRC / "splinteredapex-wordmark-dark.png").convert("RGBA")
        wm = wm.resize((int(W * 0.8), int(W * 0.8 * wm.height / wm.width)), Image.LANCZOS)
        img.paste(wm, ((W - wm.width) // 2, (H - wm.height) // 2 - 30), wm)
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
    if slot == "03":
        f = fit(d, "THE PEOPLE'S BIKE", BOLD_IT, W - 160, 260)
        centre_text(d, "THE PEOPLE'S BIKE", f, W / 2, H / 2, fg)
        return img
    if slot == "04":
        f = font(BOLD_IT, 330)
        centre_text(d, "3L4W", f, W * 0.3, H / 2, fg)
        d.polygon([(W * 0.55, 60), (W * 0.57, 60), (W * 0.54, H - 60), (W * 0.52, H - 60)], fill=acc)
        f2 = fit(d, "FORMULA 1", BOLD, W * 0.38, 150)
        centre_text(d, "FORMULA 1", f2, W * 0.78, H * 0.36, fg)
        centre_text(d, "PODCAST", fit(d, "PODCAST", PLAIN, W * 0.38, 130), W * 0.78, H * 0.68, acc)
        return img
    # invented brands: a few layout families so the lap doesn't read as one template
    fam = int(slot) % 4
    serif = kind in ("local",)
    fonts_ = SERIF if serif else (BOLD_IT if fam in (0, 2) else BOLD)
    if fam == 0:     # name left, tagline right under an accent bar
        f = fit(d, name, fonts_, W * 0.6, 300)
        centre_text(d, name, f, W * 0.34, H / 2, fg)
        d.rectangle([W * 0.66, H * 0.3, W * 0.67, H * 0.7], fill=acc)
        centre_text(d, tag, fit(d, tag, PLAIN, W * 0.3, 90), W * 0.835, H / 2, acc)
    elif fam == 1:   # big centred name, tagline below
        f = fit(d, name, fonts_, W - 200, 280)
        centre_text(d, name, f, W / 2, H * 0.42, fg)
        centre_text(d, tag, fit(d, tag, PLAIN, W - 400, 80), W / 2, H * 0.82, acc)
    elif fam == 2:   # slanted stripe and name
        d.polygon([(0, H), (W * 0.18, 0), (W * 0.24, 0), (W * 0.06, H)], fill=acc)
        f = fit(d, name, fonts_, W * 0.62, 300)
        centre_text(d, name, f, W * 0.58, H * 0.44, fg)
        centre_text(d, tag, fit(d, tag, PLAIN, W * 0.6, 70), W * 0.58, H * 0.84, fg)
    else:            # framed panel
        d.rectangle([24, 24, W - 24, H - 24], outline=acc, width=14)
        f = fit(d, name, fonts_, W - 300, 260)
        centre_text(d, name, f, W / 2, H * 0.42, fg)
        centre_text(d, tag, fit(d, tag, PLAIN, W - 500, 72), W / 2, H * 0.8, acc)
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for slot, name, kind, wt, house, bg, fg, acc, tag in BRANDS:
        board(slot, name, kind, bg, fg, acc, tag).save(OUT / f"ad_{slot}.png")
        rows.append({"slot": f"ad_{slot}", "name": name, "kind": kind, "weight": wt,
                     "house": int(house), "origin": "supplied artwork" if slot in ("01", "02") else
                     ("named by Chris, typeset" if house else "invented")})
    with (OUT / "hoardings.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    sheet = Image.new("RGB", (W // 4 * 3, H // 4 * 6), "#202020")
    for i, r in enumerate(rows):
        im = Image.open(OUT / f"{r['slot']}.png").resize((W // 4, H // 4))
        sheet.paste(im, ((i % 3) * W // 4, (i // 3) * H // 4))
    sheet.save(OUT / "hoardings_sheet.png")
    print(f"{len(rows)} boards in {OUT}")


if __name__ == "__main__":
    main()
