"""Rewrite the layout files and copy them into ModDev, without the mesh export: for frame-rate steps tonight.

    python windows/layout_only.py --step 2     # performance steps 1-2 of config/perf_profiles.yaml
    python windows/layout_only.py --step 0     # back to config/track.yaml as it is
    python windows/layout_only.py --step 1 --aiw   # also rewrite the .aiw (only if the AI or pit settings changed)
    python windows/layout_only.py --variant fog_exp    # the .scn of build/lap/rf2/variants/fog_exp.scn instead
    python windows/layout_only.py --variant haze_v032  # a .gdb variant (sky haze 1.2, as 0.32.0); --step 0 alone goes back to default
    python windows/layout_only.py --aiw-variant box_ids_after_grid_v15   # build/lap/aiw_variants/<name>.aiw as the .aiw
                                                       # (python pipeline/aiw.py lap --variants writes them); --aiw = default

What it runs: pipeline/rf2_files.py (the .scn with draw ranges, detail levels and shadow casters, plus .gdb and
.wet), and with --aiw pipeline/aiw.py; then it copies <layout>.scn/.gdb/.wet(/.aiw) from build/lap/rf2 into
ModDev\\Locations\\SnaefellMountain\\SnaefellMountain_Lap, as windows/build_mod.py does. The meshes are untouched,
so this only works for settings that live in the layout files. Run it with the game closed and no build running.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENUE, LAYOUT = "SnaefellMountain", "SnaefellMountain_Lap"
MODDEV = Path(r"C:\Program Files (x86)\Steam\steamapps\common\rFactor 2\ModDev\Locations") / VENUE / LAYOUT


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", type=int, default=0, help="performance steps to apply (config/perf_profiles.yaml)")
    ap.add_argument("--aiw", action="store_true", help="also rewrite the .aiw")
    ap.add_argument("--variant", action="append", default=[],
                    help="fog/haze A/B file from build/lap/rf2/variants (config/track.yaml scene_fog.variants, "
                         "sky_variants), e.g. fog_exp, fog_exp_half, haze_v032; may be given twice (one .scn, one .gdb)")
    ap.add_argument("--aiw-variant", default=None,
                    help="install build/lap/aiw_variants/<name>.aiw as the layout's .aiw (pipeline/aiw.py lap --variants)")
    ap.add_argument("--force", action="store_true",
                    help="copy even when a two-level instance's LOD ranges differ from the installed .scn (the GMTs "
                         "carry the old ranges: re-export them with windows/build_mod.py instead)")
    a = ap.parse_args()
    if subprocess.run(["tasklist", "/FI", "IMAGENAME eq rFactor2*"], capture_output=True, text=True).stdout.count("rFactor2"):
        sys.exit("close rFactor 2 first")
    env = dict(os.environ, PERF_STEP=str(a.step))
    steps = [[sys.executable, str(ROOT / "pipeline" / "rf2_files.py"), "lap"]]
    if a.aiw:
        steps.append([sys.executable, str(ROOT / "pipeline" / "aiw.py"), "lap"])
    for cmd in steps:
        r = subprocess.run(cmd, cwd=str(ROOT), env=env)
        if r.returncode:
            sys.exit(f"failed: {' '.join(cmd)}")
    src = ROOT / "build" / "lap" / "rf2" / VENUE / LAYOUT
    exts = (".scn", ".gdb", ".wet") + ((".aiw",) if a.aiw or a.aiw_variant else ())
    var = ROOT / "build" / "lap" / "rf2" / "variants"
    use = {}
    if a.aiw_variant:
        av = ROOT / "build" / "lap" / "aiw_variants" / (a.aiw_variant + ".aiw")
        if not av.exists():
            sys.exit(f"no {av}: run python pipeline/aiw.py lap --variants")
        use[".aiw"] = av
    for v in a.variant:
        hits = [f for f in var.glob(v + ".*")] if var.exists() else []
        if not hits:
            sys.exit(f"no variant {v} in {var}: see scene_fog.variants and sky_variants in config/track.yaml")
        for f in hits:
            use[f.suffix] = f
    # Two-level instances (ObjectLodding) carry their LOD ranges in the GMTs too (windows/export_gmt.py lod_ranges), and
    # the game refuses the track when LOD0 Out != LOD1 In there: a layout-only change may not move them (review-v16w:
    # "changing MoorCover draw distance alone in the .scn is not safe").
    moved = lod_moved(MODDEV / (LAYOUT + ".scn"), use.get(".scn", src / (LAYOUT + ".scn")))
    if moved and not a.force:
        sys.exit(f"{len(moved)} two-level instances change their LOD ranges (e.g. {', '.join(moved[:3])}): the GMTs "
                 "still carry the old ones. Re-export with windows/build_mod.py, or --force if you know better.")
    for ext in exts:
        shutil.copy2(use.get(ext, src / (LAYOUT + ext)), MODDEV / (LAYOUT + ext))
    print(f"step {a.step}: {', '.join(LAYOUT + e for e in exts)} copied to {MODDEV}"
          + (f" (variants: {', '.join(f.name for f in use.values())})" if use else ""))


def lod_ranges(scn):
    """{instance: [(mesh, LODIn, LODOut), ...]} for the two-level (ObjectLodding) instances of a .scn."""
    out, name, lodding, mfs = {}, None, False, []
    if not Path(scn).exists():
        return out

    def close():
        if name and lodding:
            out[name] = mfs

    for line in open(scn, encoding="utf-8", errors="replace"):
        t = line.strip()
        if t.startswith("Instance="):
            close()
            name, lodding, mfs = t[9:], False, []
        elif t.startswith("ObjectLodding=True"):
            lodding = True
        elif t.startswith("MeshFile=") and "LODOut=(" in t:
            lo = t.split("LODIn=(")[1].split(")")[0] if "LODIn=(" in t else "0"
            mfs.append((t.split("MeshFile=")[1].split()[0], lo, t.split("LODOut=(")[1].split(")")[0]))
    close()
    return out


def lod_moved(old_scn, new_scn):
    """Two-level instances in both files whose LOD ranges differ."""
    o, n = lod_ranges(old_scn), lod_ranges(new_scn)
    return sorted(k for k in o.keys() & n.keys() if o[k] != n[k])


if __name__ == "__main__":
    main()
