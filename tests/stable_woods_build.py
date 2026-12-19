"""Section builds for the stable-woods test (T-065): the same short section built twice, once as config/course.yaml has it
and once with an unrelated change far from the place compared (canopy trees dropped on a stretch: scenery.open_runs).

    python tests/stable_woods_build.py <name> <start_km> <end_km> [--change FROM_M TO_M] [--off] [--reach M]

Writes a scratch config (config/course.yaml plus a section <name>, the change, and with --off scenery.stable_woods
off) to build/<name>/../<name>.yaml and builds it into build/<name> (build_track only: road, scenery, dressing).
Not a test module itself (no test_ prefix); tests/test_t065_stable_woods.py calls build()."""
import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def config(name, start_km, end_km, change=None, off=False, reach=None):
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    cfg["sections"] = {name: {"start_km": float(start_km), "end_km": float(end_km), "finish_m": 100}}
    sc = cfg["scenery"]
    if off:
        sc["stable_woods"] = {**(sc.get("stable_woods") or {}), "enabled": False}
    if reach:                    # scenery.section_trees_reach_m: the lap's reach in a section with the switch off
        sc["section_trees_reach_m"] = float(reach)
    if change:
        a, b = change
        sc["open_runs"] = list(sc.get("open_runs") or []) + [
            {"from_m": float(a), "to_m": float(b), "side": "B", "to_edge_m": 150.0, "drop": ["trees"]}]
    path = ROOT / "build" / f"{name}.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    return path


def build(name, start_km, end_km, change=None, off=False, reach=None):
    import build_track
    path = config(name, start_km, end_km, change, off, reach)
    build_track.build(name, str(path))
    return ROOT / "build" / name


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("start_km", type=float)
    ap.add_argument("end_km", type=float)
    ap.add_argument("--change", type=float, nargs=2, default=None)
    ap.add_argument("--off", action="store_true")
    ap.add_argument("--reach", type=float, default=None, help="scenery.section_trees_reach_m (with --off)")
    a = ap.parse_args()
    print(build(a.name, a.start_km, a.end_km, a.change, a.off, a.reach))
