"""Windows stage: build/lap to an rFactor 2 track, see docs/windows-toolchain.md.

    python windows/build_mod.py [--build build/lap] [--skip-gmt] [--moddev] [--mas]

Steps:
  1. GMT meshes and flat textures (Blender 3.6, windows/export_gmt.py) to out/<venue>/Assets.
  2. Layout files (.scn, .gdb, .aiw) from build/lap/rf2 to out/<venue>/<layout>.
  3. <venue>.tdf: a stock Studio-397 .tdf with our material names added to its surfaces.
  4. --moddev: copy out/<venue> to ModDev/Locations/<venue> (loose files, for testing in ModDev).
     Only that folder is touched.
  5. --mas: MAS archives with ModMgr in out/mas (GMTs, maps, layout).

The .rfcmp is still built by hand in MAS2 ("Create single cmp package") from out/mas.
"""
import argparse
import os
import shutil
import subprocess
import sys

RF2 = os.environ.get("RF2_DIR", r"C:\Program Files (x86)\Steam\steamapps\common\rFactor 2")
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 3.6\blender.exe")
VENUE = "SnaefellMountain"
LAYOUT = "SnaefellMountain_Lap"
STOCK_TDF = os.path.join(RF2, "ModDev", "Locations", "Joesville", "Joesville_Speedway.tdf")

# Our material names, added to the stock surface whose Materials= token is the key.
# Stock tokens already match some names as substrings (road, gras, wall); listed anyway.
SURFACES = {
    "road": ["road_asphalt", "road_pitlane", "road_side", "carpark", "hardstanding"],
    "pcrb": ["kerb", "pavement"],
    "gras": ["field", "lawn", "grass_terrain", "water"],
    "grxs": ["woodland", "scrub"],
    "grvl": ["sand"],
    "cem,wall,cmwl": ["stone_wall", "wall_brick", "wall_house", "wall_industrial", "bank",
                      "hedge", "rock", "marshal_hut", "gate"],
    "HayB": ["straw"],
    "twal": ["air_fence"],
    "grdr": ["barrier_red_white", "fence", "fence_mesh", "banner"],
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd, **kw):
    print(">", " ".join(f'"{c}"' if " " in c else c for c in cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def write_tdf(dst):
    lines = open(STOCK_TDF, encoding="latin-1").read().splitlines()
    done = set()
    for i, line in enumerate(lines):
        if line.startswith("Materials="):
            key = line[len("Materials="):].strip()
            if key in SURFACES:
                lines[i] = line.rstrip() + "," + ",".join(SURFACES[key])
                done.add(key)
    missing = set(SURFACES) - done
    if missing:
        sys.exit(f"stock .tdf has no Materials= line for {sorted(missing)}")
    with open(dst, "w", encoding="latin-1", newline="\r\n") as fh:
        fh.write("// Based on the stock Joesville_Speedway.tdf; Snaefell material names added.\n")
        fh.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default=os.path.join(ROOT, "build", "lap"))
    ap.add_argument("--out", default=os.path.join(ROOT, "out"))
    ap.add_argument("--skip-gmt", action="store_true")
    ap.add_argument("--moddev", action="store_true")
    ap.add_argument("--mas", action="store_true")
    a = ap.parse_args()
    venue = os.path.join(a.out, VENUE)
    assets = os.path.join(venue, "Assets")

    if not a.skip_gmt:
        run([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1",
             "--python", os.path.join(ROOT, "windows", "export_gmt.py"), "--", a.build, assets])

    layout_src = os.path.join(a.build, "rf2", VENUE, LAYOUT)
    layout = os.path.join(venue, LAYOUT)
    os.makedirs(layout, exist_ok=True)
    for ext in (".scn", ".gdb", ".aiw"):
        shutil.copy2(os.path.join(layout_src, LAYOUT + ext), layout)
    write_tdf(os.path.join(venue, VENUE + ".tdf"))
    print(f"layout and .tdf in {venue}")

    if a.moddev:
        dst = os.path.join(RF2, "ModDev", "Locations", VENUE)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(venue, dst)
        print(f"copied to {dst}")

    if a.mas:
        mgr = os.path.join(RF2, "Bin64", "ModMgr.exe")
        mas = os.path.join(a.out, "mas")
        os.makedirs(mas, exist_ok=True)
        for name, folder in ((f"{VENUE}_GMT.mas", os.path.join(assets, "GMTs")),
                             (f"{VENUE}_MAPS.mas", os.path.join(assets, "MAPs")),
                             (f"{LAYOUT}.mas", layout)):
            target = os.path.join(mas, name)
            if os.path.exists(target):
                os.remove(target)
            files = os.path.join(folder, "*.*")
            tdf = [os.path.join(venue, VENUE + ".tdf")] if folder == layout else []
            run([mgr, "-q", f"-m{target}", files] + tdf)
            print(f"{name}: {os.path.getsize(target) / 2**20:.0f} MiB")


main()
