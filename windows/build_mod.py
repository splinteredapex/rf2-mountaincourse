"""Windows stage: build/lap to an rFactor 2 track, see docs/windows-toolchain.md.

    python windows/build_mod.py [--build build/lap] [--skip-gmt] [--moddev] [--mas]

Steps:
  1. GMT meshes and flat textures (Blender 3.6, windows/export_gmt.py) to out/<venue>/Assets.
  2. Layout files (.scn, .gdb, .aiw, .wet) from build/lap/rf2 to out/<venue>/<layout>.
  3. <venue>.tdf: a stock Studio-397 .tdf with our surfaces from config/surfaces.yaml (pipeline/tdf.py).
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd, **kw):
    print(">", " ".join(f'"{c}"' if " " in c else c for c in cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def write_tdf(dst, build):
    """Stock .tdf plus our surfaces: which material uses which surface, and the grip values, are in
    config/surfaces.yaml (see pipeline/tdf.py)."""
    sys.path.insert(0, os.path.join(ROOT, "pipeline"))
    import tdf
    tdf.main(STOCK_TDF, dst, os.path.join(build, "objects.csv"))


def preflight(build):
    """Check every OBJ before Blender starts (review-v16m plan 7; the v16l export ran 25 minutes before failing on
    a broken file): in each object, as many vt as v lines, and every face index inside the object's own vertices.
    Returns a list of problems (empty when all is well)."""
    bad = []
    for f in sorted(os.listdir(build)):
        if not (f.endswith(".obj") and (f.startswith("track_") or f.startswith("scenery_") or f.startswith("lod1"))):
            continue
        name, nv, nt, v0, t0 = None, 0, 0, 0, 0
        lo = hi = None

        def close():
            if name is not None:
                if nv - v0 != nt - t0:
                    bad.append(f"{f} {name}: {nv - v0} v but {nt - t0} vt")
                elif lo is not None and (lo <= v0 or hi > nv):
                    bad.append(f"{f} {name}: face index outside its vertices")
        with open(os.path.join(build, f), encoding="utf-8", errors="replace") as fh:
            for line in fh:
                c = line[:2]
                if c == "v ":
                    nv += 1
                elif c == "vt":
                    nt += 1
                elif c == "f ":
                    idx = [int(q.split("/")[0]) for q in line.split()[1:]]
                    a, b = min(idx), max(idx)
                    lo = a if lo is None else min(lo, a)
                    hi = b if hi is None else max(hi, b)
                elif c == "o ":
                    close()
                    name, v0, t0, lo, hi = line.split()[1], nv, nt, None, None
            close()
    return bad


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
        bad = preflight(a.build)
        if bad:
            print(f"PREFLIGHT FAILED: {len(bad)} problems in the OBJs, export not started:")
            for b in bad[:30]:
                print("  " + b)
            sys.exit(2)
        print("preflight: every OBJ object has v and vt in step and its faces in range", flush=True)
        gmts = os.path.join(assets, "GMTs")                 # Run 11: GMTs of earlier builds were left behind and copied on
        if os.path.isdir(gmts):
            shutil.rmtree(gmts)
        import yaml
        perf = (yaml.safe_load(open(os.path.join(ROOT, "config", "track.yaml"), encoding="utf-8")) or {}).get("performance") or {}
        extra = ["--packed-quads"] if (perf.get("export") or {}).get("packed_quads") else []
        run([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1",
             "--python", os.path.join(ROOT, "windows", "export_gmt.py"), "--", a.build, assets] + extra)

    # animated textures (the flags): the GMT field the game reads as the number of frame images, which the add-on
    # fills with its "Animation" enum (2); windows/gmt_anim_fix.py. Also on --skip-gmt, so an earlier export is fixed.
    if os.path.isdir(os.path.join(assets, "GMTs")):
        sys.path.insert(0, os.path.join(ROOT, "windows"))
        import gmt_anim_fix
        r_ = gmt_anim_fix.patch(assets)
        print(f"GMT texture animation: {r_['stages']} animated stages, {r_['patched']} given their frame count "
              f"({r_['no_frames']} without frame files)", flush=True)
    layout_src = os.path.join(a.build, "rf2", VENUE, LAYOUT)
    layout = os.path.join(venue, LAYOUT)
    os.makedirs(layout, exist_ok=True)
    for ext in (".scn", ".gdb", ".aiw", ".wet", ".cam"):
        src = os.path.join(layout_src, LAYOUT + ext)
        if os.path.exists(src) or ext not in (".wet", ".cam"):          # builds before the .wet was added have none
            shutil.copy2(src, layout)
    for f in os.listdir(layout_src):                      # loading screen, thumbnail, map, credits (pipeline/package_files.py),
        if f.lower().endswith((".jpg", ".tga", ".png", ".dds", ".txt", ".wav")):   # ambient sound loops (pipeline/sound.py)
            shutil.copy2(os.path.join(layout_src, f), layout)
    venue_src = os.path.dirname(layout_src)               # <venue>Icon.dds sits beside the layout folder, as in stock
    for f in os.listdir(venue_src):
        if f.lower().endswith(".dds"):
            shutil.copy2(os.path.join(venue_src, f), venue)
    # PBR material files (pipeline/materials_json.py) and their maps: the game reads Assets/Materials/<name>.json
    # in place of the GMT material of that name, so these install without a GMT re-export (--skip-gmt).
    mats = os.path.join(assets, "Materials")
    if os.path.isdir(mats):
        shutil.rmtree(mats)                               # a material taken out of config/materials.yaml pbr: goes too
    os.makedirs(mats)
    msrc = os.path.join(a.build, "materials")
    jsons = [f for f in os.listdir(msrc) if f.endswith(".json")] if os.path.isdir(msrc) else []
    for f in jsons:
        shutil.copy2(os.path.join(msrc, f), mats)
    tex = os.path.join(a.build, "textures")
    maps = os.path.join(assets, "MAPs")
    os.makedirs(maps, exist_ok=True)
    smc = [f for f in os.listdir(tex) if f.startswith("smc_") and f.endswith(".dds")] if os.path.isdir(tex) else []
    for f in smc:
        shutil.copy2(os.path.join(tex, f), maps)
    print(f"PBR: {len(jsons)} material files, {len(smc)} maps")
    write_tdf(os.path.join(venue, VENUE + ".tdf"), a.build)
    print(f"layout and .tdf in {venue}")

    if a.moddev:
        dst = os.path.join(RF2, "ModDev", "Locations", VENUE)
        if os.path.exists(dst):
            # Material files saved from the game's Material Editor live only in ModDev: keep a copy of any that
            # differ from what this install brings, so tuning done in the game is never lost (review-v16a).
            old_m = os.path.join(dst, "Assets", "Materials")
            if os.path.isdir(old_m):
                import filecmp
                import time
                # Edited in ModDev = differs from what the LAST install put there (out/installed_materials.json),
                # not merely from this install: otherwise every material that changed in the build reads as edited
                # in the game (review-v16v: 15 of v16u's own road files were flagged).
                import hashlib
                import json as _json
                def _h(f):
                    return hashlib.sha1(open(f, "rb").read()).hexdigest()
                man_p = os.path.join(ROOT, "out", "installed_materials.json")
                last = _json.load(open(man_p)) if os.path.isfile(man_p) else None
                changed = [f for f in os.listdir(old_m) if os.path.isfile(os.path.join(old_m, f))
                           and (last.get(f) != _h(os.path.join(old_m, f)) if last is not None else
                                (not os.path.isfile(os.path.join(mats, f))
                                 or not filecmp.cmp(os.path.join(old_m, f), os.path.join(mats, f), shallow=False)))]
                if changed:
                    keep = os.path.join(ROOT, "out", "backup", "materials_" + time.strftime("%Y%m%d_%H%M%S"))
                    shutil.copytree(old_m, keep)
                    print(f"kept {len(changed)} material file(s) edited in ModDev: {keep} -> copy the settings into "
                          f"config/materials.yaml (pbr) to make them stick")
            shutil.rmtree(dst)
        shutil.copytree(venue, dst)
        print(f"copied to {dst}")
        import hashlib
        import json as _json
        inst_m = os.path.join(dst, "Assets", "Materials")
        if os.path.isdir(inst_m):
            _json.dump({f: hashlib.sha1(open(os.path.join(inst_m, f), "rb").read()).hexdigest() for f in os.listdir(inst_m)
                        if os.path.isfile(os.path.join(inst_m, f))},
                       open(os.path.join(ROOT, "out", "installed_materials.json"), "w"), indent=0)
        # The game reads AMBIENTSOUND FILE= from ModDev\Sounds\Ambient, not the layout folder (Run 14 trace:
        # "Could not find audio file: ...\ModDev\Sounds\Ambient\SMC_AMB_WIND.WAV"), so the loops go there too.
        amb = os.path.join(RF2, "ModDev", "Sounds", "Ambient")
        loops = [f for f in os.listdir(layout) if f.lower().startswith("smc_amb") and f.lower().endswith(".wav")]
        for f in loops:
            shutil.copy2(os.path.join(layout, f), amb)
        print(f"{len(loops)} ambient loops copied to {amb}")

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
            tdf = ([os.path.join(venue, VENUE + ".tdf")]
                   + [os.path.join(venue, f) for f in os.listdir(venue) if f.lower().endswith(".dds")]) if folder == layout else []
            run([mgr, "-q", f"-m{target}", files] + tdf)
            print(f"{name}: {os.path.getsize(target) / 2**20:.0f} MiB")


if __name__ == "__main__":
    main()
