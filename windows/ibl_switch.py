"""Flip an INSTALLED track's scenery between the IBL shaders and the legacy shaders, by group, in seconds.

    python windows/ibl_switch.py --status
    python windows/ibl_switch.py --legacy all             # every scenery material back on the legacy shader
    python windows/ibl_switch.py --legacy foliage,junctions
    python windows/ibl_switch.py --ibl all                # undo: everything parked goes back
    python windows/ibl_switch.py --legacy kit --venue out # the staging copy in out/ instead of ModDev

Why this works without a build (docs/lighting-test.md): the game reads Assets/Materials/<name>.json in place of the GMT's
own material of that name. Every GMT still carries its legacy material (L2BUMPSPECMAPT0 / ...XT1 with the c_/b_/s_/n_
maps), so a scenery material whose JSON is not in Assets/Materials is drawn exactly as 0.19.2 drew it. "Legacy" here
moves the JSON to <venue>/_ibl_parked/ (outside Assets, never read by the game); "ibl" moves it back. Nothing else
changes: no GMT export, no texture step, no layout files. Restart the game (or reload the track) after a flip.

Only scenery files (shader L2IBLSTANDARD / L2IBLSTANDARDBLEND) are touched: the road's L2IBLROAD files never move.
Groups are config/materials.yaml pbr.scenery.group_members (kit, water, buildings, foliage, junctions, ground, walls,
houses, bark); a file no group names is "other". A full reinstall (build_mod.py --moddev) puts back whatever the build
holds, so a flip lasts until the next install: to make it stick, set pbr.scenery.groups in config and rebuild.

Known side effect of a flip to legacy (estimated, small): the scenery build leaves contact darkening out of the vertex
colour of materials drawn on IBL without VERTEXCOLOR (textures.vertex_colour_ignored: the kit group, water, foliage,
the window/door/brand atlases, junctions), so those parked back on legacy show no darkening at their feet until a
rebuild with their group off.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
sys.path.insert(0, os.path.join(ROOT, "windows"))
from build_mod import RF2, VENUE  # noqa: E402

PARK = "_ibl_parked"
SCENERY_SHADERS = ("L2IBLSTANDARD", "L2IBLSTANDARDBLEND")


def group_of(cfg_path=None):
    """{material: group} from config/materials.yaml pbr.scenery (same rule as pipeline/materials_json.scenery_group_of)."""
    cfg = yaml.safe_load(open(cfg_path or os.path.join(ROOT, "config", "materials.yaml"), encoding="utf-8")) or {}
    PS = ((cfg.get("pbr") or {}).get("scenery")) or {}
    out = {}
    for g, names in (PS.get("group_members") or {}).items():
        for n in names or []:
            out[n] = g
    return out


def venue_dir(arg):
    if arg in (None, "moddev"):
        return os.path.join(RF2, "ModDev", "Locations", VENUE)
    if arg == "out":
        return os.path.join(ROOT, "out", VENUE)
    return os.path.abspath(arg)


def scenery_files(folder):
    """{material name: path} of the scenery IBL JSONs in a folder (road files excluded by their shader)."""
    out = {}
    if not os.path.isdir(folder):
        return out
    for f in sorted(os.listdir(folder)):
        if not f.lower().endswith(".json"):
            continue
        p = os.path.join(folder, f)
        try:
            sh = json.load(open(p, encoding="utf-8")).get("shader", "")
        except (OSError, ValueError):
            continue
        if sh in SCENERY_SHADERS:
            out[f[:-5]] = p
    return out


def pick(names, groups, gof):
    """Materials among `names` in any of `groups` ("all" = every one)."""
    if "all" in groups:
        return sorted(names)
    return sorted(n for n in names if gof.get(n, "other") in groups)


def game_running():
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq rFactor2 Mod Mode.exe"], capture_output=True, text=True)
        return "rFactor2 Mod Mode.exe" in r.stdout
    except OSError:
        return False


def flip(venue, to_legacy, groups, gof, dry=False):
    """Move the chosen groups' JSONs between Assets/Materials and _ibl_parked. Returns the names moved."""
    live = os.path.join(venue, "Assets", "Materials")
    park = os.path.join(venue, PARK)
    src, dst = (live, park) if to_legacy else (park, live)
    files = scenery_files(src)
    names = pick(files, groups, gof)
    if names and not dry:
        os.makedirs(dst, exist_ok=True)
    for n in names:
        if not dry:
            shutil.move(files[n], os.path.join(dst, n + ".json"))
    return names


def status(venue, gof):
    live = scenery_files(os.path.join(venue, "Assets", "Materials"))
    parked = scenery_files(os.path.join(venue, PARK))
    groups = sorted(set(gof.values()) | {gof.get(n, "other") for n in list(live) + list(parked)})
    rows = []
    for g in groups:
        a = [n for n in live if gof.get(n, "other") == g]
        b = [n for n in parked if gof.get(n, "other") == g]
        if a or b:
            rows.append((g, len(a), len(b)))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--legacy", help="groups to put back on the legacy shader (comma list, or all)")
    ap.add_argument("--ibl", help="groups to put back on the IBL shaders (comma list, or all)")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--venue", default="moddev", help="moddev (default), out, or a path to the venue folder")
    ap.add_argument("--config", default=None, help="materials.yaml to read the groups from (default config/)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    venue = venue_dir(a.venue)
    if not os.path.isdir(os.path.join(venue, "Assets")):
        sys.exit(f"no installed track at {venue}")
    gof = group_of(a.config)
    known = set(gof.values()) | {"all", "other"}
    for opt in (a.legacy, a.ibl):
        bad = [g for g in (opt or "").split(",") if g and g not in known]
        if bad:
            sys.exit(f"unknown group(s) {bad}; groups: {sorted(known)}")
    if (a.legacy or a.ibl) and not a.dry_run and game_running():
        print("rFactor 2 (Mod Mode) is running: the flip takes effect at the next track load (restart the game).")
    for opt, to_legacy in ((a.legacy, True), (a.ibl, False)):
        if opt:
            moved = flip(venue, to_legacy, [g for g in opt.split(",") if g], gof, a.dry_run)
            verb = "would move" if a.dry_run else "moved"
            print(f"{verb} {len(moved)} material file(s) to {'legacy' if to_legacy else 'IBL'}: {', '.join(moved) or '-'}")
    print(f"{venue}\n  group        on IBL  parked (legacy)")
    for g, n_on, n_off in status(venue, gof):
        print(f"  {g:12s} {n_on:6d}  {n_off:6d}")


if __name__ == "__main__":
    main()
