"""Rewrite the layout files and copy them into ModDev, without the mesh export: for frame-rate steps tonight.

    python windows/layout_only.py --step 2     # performance steps 1-2 of config/perf_profiles.yaml
    python windows/layout_only.py --step 0     # back to config/track.yaml as it is
    python windows/layout_only.py --step 1 --aiw   # also rewrite the .aiw (only if the AI or pit settings changed)
    python windows/layout_only.py --variant fog_exp    # the .scn of build/lap/rf2/variants/fog_exp.scn instead
    python windows/layout_only.py --variant haze_stock # a .gdb variant (sky haze); --step 0 alone goes back to default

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
                         "sky_variants), e.g. fog_exp, fog_exp_half, haze_stock; may be given twice (one .scn, one .gdb)")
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
    exts = (".scn", ".gdb", ".wet") + ((".aiw",) if a.aiw else ())
    var = ROOT / "build" / "lap" / "rf2" / "variants"
    use = {}
    for v in a.variant:
        hits = [f for f in var.glob(v + ".*")] if var.exists() else []
        if not hits:
            sys.exit(f"no variant {v} in {var}: see scene_fog.variants and sky_variants in config/track.yaml")
        for f in hits:
            use[f.suffix] = f
    for ext in exts:
        shutil.copy2(use.get(ext, src / (LAYOUT + ext)), MODDEV / (LAYOUT + ext))
    print(f"step {a.step}: {', '.join(LAYOUT + e for e in exts)} copied to {MODDEV}"
          + (f" (variants: {', '.join(f.name for f in use.values())})" if use else ""))


if __name__ == "__main__":
    main()
