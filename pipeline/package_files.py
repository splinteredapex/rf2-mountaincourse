"""Packaging: loading screen, track map, thumbnail, icon, description and credits for the install file.

    python pipeline/package_files.py lap

Needs only build/<section>/centreline.csv and build_info.yaml. Images go to build/<section>/packaging
and copies with the names the game looks for go to the layout folder. Names and sizes as in the stock
ModDev layouts (checked 8 Dec): `<layout>_loading.jpg` 1920x1080, `<layout>Thmb.tga` 190x128, `<layout>icon.tga`
102x87, `<layout>SMicon.dds` 512, and `<venue>Icon.dds` beside the layout folder. No stock track has a mini-map file.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import yaml  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from PIL import Image  # noqa: E402

BG, INK, DIM, ACCENT = "#0d1117", "#f2f4f7", "#8b95a5", "#f5c518"
SPOTS = ["Bray Hill", "Ballacraine", "Glen Helen", "Kirk Michael", "Ballaugh Bridge", "Sulby Bridge",
         "Parliament Square", "Ramsey Hairpin", "Gooseneck", "Bungalow", "Windy Corner", "Creg-ny-Baa",
         "Governor's Bridge"]

CREDITS = """{name}  v{version}
{author}

{description}

SOURCES AND LICENCES
Road layout, buildings, walls, land use, rivers, side roads, speed limits:
  (c) OpenStreetMap contributors, via Overture Maps Foundation. Open Database Licence (ODbL) 1.0.
  openstreetmap.org/copyright
Terrain:
  Copernicus DEM GLO-30 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018,
  provided under COPERNICUS by the European Union and ESA; all rights reserved.
Land cover:
  (c) ESA WorldCover project 2021. Contains modified Copernicus Sentinel data (2021) processed by the
  ESA WorldCover consortium. CC BY 4.0.
Tree and hedge heights:
  Global Canopy Height maps, Meta and World Resources Institute. CC BY 4.0.
Ground colours:
  Contains modified Copernicus Sentinel data 2025.
Road heights:
  GPS and barometer recordings of the lap given by riders for this project, used with their
  consent. The recordings themselves are not distributed.
Textures:
  Generated for this project. Where photo textures are used: Poly Haven and ambientCG (CC0).
Spectators and marshals:
  Rendered for this project from MakeHuman figures and clothes (CC0 system assets, makehumancommunity.org)
  with the MPFB add-on for Blender; posed and recoloured here.
Ambient sound:
  Wind, birds, streams and crowd loops synthesised for this project (no recordings). Any CC0
  recording that replaces one is credited in docs/sound.md.
Road markings:
  Positions from study of onboard films (reference only, nothing copied); sizes from the UK Traffic
  Signs Regulations and General Directions 2016.
Adverts:
  SplinteredApex, Sim Centre and partner brands, shown with the brands' permission. Their names and
  logos remain the property of their owners.

This track is an independent work. It is not affiliated with, endorsed by or licensed by any race
organiser, and uses no event names or marks. The map-derived data files in the project repository
remain under the ODbL.
"""


def font(weight):
    for f in font_manager.findSystemFonts():
        if f.endswith(f"Inter-{weight}.otf"):
            return font_manager.FontProperties(fname=f)
    return font_manager.FontProperties(weight="bold" if weight != "Regular" else "normal")


def draw_map(ax, E, N, Z, lw, labels=None, st=None, colour=True):
    seg = np.stack([np.c_[E[:-1], N[:-1]], np.c_[E[1:], N[1:]]], axis=1)
    if colour:
        lc = LineCollection(seg, cmap="YlOrRd_r", array=Z[:-1], linewidths=lw, capstyle="round")
    else:
        lc = LineCollection(seg, colors=INK, linewidths=lw, capstyle="round")
    ax.add_collection(lc)
    ax.plot(E[0], N[0], "s", color=INK, ms=lw * 2.2)
    pad = 0.06 * max(np.ptp(E), np.ptp(N))
    ax.set_xlim(E.min() - pad, E.max() + pad)
    ax.set_ylim(N.min() - pad, N.max() + pad)
    ax.set_aspect("equal")
    ax.axis("off")
    if labels:
        ce, cn = E.mean(), N.mean()
        for name, k in labels:
            v = np.array([E[k] - ce, N[k] - cn])
            v = v / np.linalg.norm(v) * 0.035 * np.ptp(E)
            ax.annotate(name, (E[k], N[k]), (E[k] + v[0], N[k] + v[1]), color=DIM, fontsize=9, fontproperties=font("Regular"),
                        ha="left" if v[0] > 0 else "right", va="center", arrowprops=dict(arrowstyle="-", color="#3a4352", lw=0.6))


def credits(fig, root):
    """"Created By" over the SplinteredApex wordmark, "Hosted By" over The Sim Centre logo."""
    from PIL import Image
    wm = np.asarray(Image.open(root / "assets/hoardings/source/splinteredapex-wordmark-dark.png").convert("RGBA")) / 255.0
    sc = np.asarray(Image.open(root / "assets/branding/the-sim-centre-logo.jpg").convert("RGB")) / 255.0
    # the logo file has its own near-black background: fade that out so no box shows on ours
    alpha = np.clip((sc.max(axis=2) - 0.06) / 0.10, 0, 1)
    sc = np.dstack([sc, alpha])
    yy, xx = np.nonzero(alpha > 0.5)                       # trim the empty margin around the shield
    sc = sc[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
    yy, xx = np.nonzero(wm[:, :, 3] > 0.05)
    wm = wm[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
    aspect = 19.2 / 10.8
    for x, head, img, h in ((0.05, "CREATED BY", wm, 0.050), (0.28, "HOSTED BY", sc, 0.10)):
        fig.text(x, 0.305, head, color=DIM, fontsize=11, fontproperties=font("SemiBold"))
        w = h * img.shape[1] / img.shape[0] / aspect
        a = fig.add_axes([x, 0.292 - h, w, h])
        a.imshow(img, interpolation="lanczos")
        a.axis("off")


def build_tag(info):
    """" (abc1234)" from build_info.yaml's git_commit, "+" after it when the tree had uncommitted changes, so the loading
    screen and the credits name the commit the build came from; "" for a build made before 0.21 (no commit recorded)."""
    c = (info or {}).get("git_commit")
    return f" ({c[:7]}{'+' if info.get('git_dirty') else ''})" if c else ""


def main(section="lap"):
    root = Path(__file__).resolve().parents[1]
    out = root / "build" / section
    pk = yaml.safe_load((root / "config/package.yaml").read_text())
    info = yaml.safe_load((out / "build_info.yaml").read_text())
    rows = list(csv.DictReader((out / "centreline.csv").open()))[::10]
    st, E, N, Z, sm = (np.array([float(r[k]) for r in rows]) for k in ("station_m", "x_east", "y_north", "height_asl_m", "map_station_m"))
    notes = {r["corner"]: float(r["station_m"]) for r in csv.DictReader((root / "data/pace_notes.csv").open())}
    labels = [(n_, int(np.argmin(np.abs(sm - notes[n_])))) for n_ in SPOTS if n_ in notes]
    dest = out / "packaging"
    dest.mkdir(exist_ok=True)
    km = info["length_m"] / 1000
    climb = float(np.clip(np.diff(Z), 0, None).sum())

    # ---- loading screen, 1920 x 1080
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG)
    ax = fig.add_axes([0.43, 0.20, 0.55, 0.76])
    draw_map(ax, E, N, Z, 3.2, labels)
    fig.text(0.05, 0.80, "SNAEFELL", color=INK, fontsize=74, fontproperties=font("ExtraBold"))
    fig.text(0.05, 0.70, "MOUNTAIN COURSE", color=INK, fontsize=44, fontproperties=font("Light"))
    fig.text(0.05, 0.645, "ISLE OF MAN", color=ACCENT, fontsize=18, fontproperties=font("SemiBold"))
    # Published figures, the ones followers of the course know: 37.739 miles, and 1,385 ft at
    # Hailwood's Height (the build's own line is 0.1 % longer and its highest point 4 m higher).
    rec = pk['lap_record']
    facts = [("37\u00be miles", f"37.739 miles ({pk.get('official_km', 60.72):.2f} km) of closed public road"),
             ("1,385 ft", "highest point, Hailwood's Height (422 m)"),
             (f"{rec['mph']:.3f} mph", f"outright lap record, {rec['rider']}, {rec['year']} ({rec['time']})")]
    for i, (big, small) in enumerate(facts):
        y = 0.555 - i * 0.085
        fig.text(0.05, y, big, color=INK, fontsize=34, fontproperties=font("SemiBold"))
        fig.text(0.05, y - 0.03, small, color=DIM, fontsize=13, fontproperties=font("Regular"))
    axp = fig.add_axes([0.05, 0.075, 0.90, 0.095], facecolor=BG)
    axp.fill_between(st / 1000, Z, 0, color="#1c2330")
    axp.plot(st / 1000, Z, color=ACCENT, lw=1.4)
    for name, k in labels:
        if name not in ("Ballacraine", "Kirk Michael", "Sulby Bridge", "Ramsey Hairpin", "Bungalow", "Creg-ny-Baa"):
            continue
        axp.text(st[k] / 1000, Z[k] + 45, name, color=DIM, fontsize=7.5, ha="center", fontproperties=font("Regular"))
    axp.set_xlim(0, km)
    axp.set_ylim(0, Z.max() * 1.35)
    axp.axis("off")
    # the game draws its loading bar across the bottom 6 % of the screen: nothing goes there
    credits(fig, root)
    fig.text(0.95, 0.19, f"v{pk['version']}{build_tag(info)}", color=DIM, fontsize=11, ha="right", fontproperties=font("Regular"))
    ax.annotate("N", (0.07, 0.20), (0.07, 0.08), xycoords="axes fraction", color=DIM, fontsize=11, ha="center", va="center",
                fontproperties=font("SemiBold"), arrowprops=dict(arrowstyle="->", color=DIM, lw=1.2))   # north is up
    fig.savefig(dest / "loading.png", facecolor=BG)
    plt.close(fig)
    Image.open(dest / "loading.png").convert("RGB").save(dest / "loading.jpg", quality=92)

    # ---- track map (transparent, white line), thumbnail and icon
    fig = plt.figure(figsize=(10.24, 10.24), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    draw_map(ax, E, N, Z, 5.0, colour=False)
    fig.savefig(dest / "trackmap.png", transparent=True)
    plt.close(fig)
    for name, px, lw in (("thumb", 512, 4.0), ("icon", 256, 3.0)):
        fig = plt.figure(figsize=(px / 100, px / 100), dpi=100, facecolor=BG)
        ax = fig.add_axes([0.04, 0.14, 0.92, 0.82])
        draw_map(ax, E, N, Z, lw)
        fig.text(0.5, 0.05, "SNAEFELL MOUNTAIN COURSE" if px > 300 else "SNAEFELL", color=INK, ha="center",
                 fontsize=px / 30, fontproperties=font("SemiBold"))
        fig.savefig(dest / f"{name}.png", facecolor=BG)
        plt.close(fig)
    Image.open(dest / "thumb.png").convert("RGB").save(dest / "thumb.jpg", quality=92)

    text = CREDITS.format(**{**pk, "version": f"{pk['version']}{build_tag(info)}"})
    (dest / "CREDITS.txt").write_text(text, newline="\r\n")
    (dest / "package.txt").write_text(
        f"Name={pk['name']}\nVersion={pk['version']}\nAuthor={pk['author']}\nCategory={pk['category']}\n"
        f"Description={pk['description']}\n", newline="\r\n")

    lay = next((p for p in (out / "rf2").glob("*/*") if p.is_dir()), None)
    if lay is not None:                                  # names and sizes as in the stock ModDev layouts (checked 8 Dec)
        L = lay.name
        for old in (f"{L}Thumb.jpg", f"{L}mini.tga"):    # names used before the check
            (lay / old).unlink(missing_ok=True)
        Image.open(dest / "loading.jpg").save(lay / f"{L}_loading.jpg", quality=92)
        tmap = Image.open(dest / "trackmap.png").convert("RGBA")

        def fit(im, w, h, bg=(0, 0, 0, 0)):
            im = im.copy()
            im.thumbnail((w, h), Image.LANCZOS)
            c = Image.new("RGBA", (w, h), bg)
            c.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2))
            return c
        fit(tmap, 190, 128).save(lay / f"{L}Thmb.tga")   # session thumbnail: outline on transparent
        fit(tmap, 102, 87).save(lay / f"{L}icon.tga")    # small layout icon
        Image.open(dest / "icon.png").convert("RGBA").resize((512, 512), Image.LANCZOS).save(lay / f"{L}SMicon.dds")
        Image.open(dest / "icon.png").convert("RGBA").resize((512, 512), Image.LANCZOS).save(lay.parent / f"{lay.parent.name}Icon.dds")
        (lay / "CREDITS.txt").write_text(text, newline="\r\n")
    print(f"packaging: loading screen, track map, thumbnail, icon, credits -> {dest}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "lap")
