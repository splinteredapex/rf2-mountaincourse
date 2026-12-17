"""docs/sections.md: where each of the 12 sections of the lap stands, from the checks and data we already have.

    python tools/section_report.py                  # newest film check and newest fps capture; writes docs/sections.md
    python tools/section_report.py --check out/film_check/v0.37.0 --fps out/capture/<run>

Run it after each build's film check and after each drive. Sections and Chris's verdicts: data/sections.csv.
"""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tasks as tk  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def newest(main: Path, pattern: str) -> Path | None:
    """The newest match in the main checkout or any worktree."""
    found = [*main.glob(pattern), *main.glob(f".claude/worktrees/*/{pattern}")]
    return max(found, key=lambda p: p.stat().st_mtime).parent if found else None


def within(rs, key, sec):
    return [r for r in rs if sec["from"] <= float(r[key]) < sec["to"]]


def sections(root: Path = ROOT) -> list[dict]:
    return [{**r, "from": float(r["from_m"]), "to": float(r["to_m"])} for r in rows(root / "data" / "sections.csv")]


def figures(sec, cells, runs, bends, bumps, widths, fps) -> dict:
    c = within(cells, "station_m", sec)
    b = within(bends, "from_m", sec)
    low = [float(r["low1_fps"]) for r in within(fps, "from_m", sec)]
    return {"agree": 100 * sum(r["verdict"] == "agree" for r in c) / len(c) if c else None,
            "runs": len(within(runs, "from_m", sec)) if cells else None,
            "banked": sum(r["status"] == "use" for r in b), "held": sum(r["status"] == "held" for r in b),
            "bumps": len({r["place_m"] for r in within(bumps, "place_m", sec)}),
            "widths": len(within(widths, "station_m", sec)),
            "fps": min(low) if low else None}


def report(root: Path, check: Path | None, fps_dir: Path | None, tasks: dict) -> str:
    cells = rows(check / "accuracy.csv") if check else []
    runs = rows(check / "accuracy_runs.csv") if check else []
    fps = rows(fps_dir / "fps_by_km.csv") if fps_dir else []
    data = root / "data"
    bends, bumps = rows(data / "crossfall_bends_20261216.csv"), rows(data / "measured_bump_shapes.csv")
    widths = rows(data / "road_width.csv")
    show = lambda v, f: "-" if v is None else format(v, f)  # noqa: E731
    out = ["# Sections: where each stretch of the lap stands", "",
           f"**Generated** {date.today().isoformat()} by `tools/section_report.py`; do not edit. Sections and Chris's "
           "verdicts are in `data/sections.csv`.", "",
           f"Film check: {check.name if check else 'none'}. Frame rate: {fps_dir.name if fps_dir else 'none'}.", "",
           "| Section | km | Edges agree % | Runs wrong | Bends banked / held | Short bumps | Film width rows | "
           "Lowest 1 % fps | Chris's verdict | Open tasks |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for s in sections(root):
        f = figures(s, cells, runs, bends, bumps, widths, fps)
        todo = [t["id"] for t in tasks.values() if s["id"] in t["sections"] and t["status"] not in ("validated", "dropped")]
        verdict = f"{s['verdict']} ({s['verdict_build']})" if s["verdict"] else "not given"
        out.append(f"| {s['id']} {s['name']} | {s['from'] / 1000:.1f}-{s['to'] / 1000:.1f} | {show(f['agree'], '.1f')} | "
                   f"{show(f['runs'], 'd')} | {f['banked']} / {f['held']} | {f['bumps']} | {f['widths']} | "
                   f"{show(f['fps'], '.0f')} | {verdict} | {', '.join(sorted(todo)) or '-'} |")
    out += ["", "## Reading it", "",
            "- **Edges agree** says the *kind* of edge (wall, hedge, bank, open) is what the film shows. It does not judge how "
            "the edge looks: a flat, badly coloured bank still agrees. So a high figure is \"checked\", not \"validated\".",
            "- **Runs wrong**: stretches of 30 m or more whose edge does not agree.",
            "- **Bends held**: banking measured but not good enough to build (`docs/car-run-20261216.md`).",
            "- **Film width rows**: the 2011 roof-camera widths (`data/road_width.csv`). None means the width there is a class width "
            "or a film-majority stretch (`road.width_sections`), ESTIMATED.",
            "- **Lowest 1 % fps**: the worst 500 m on the test PC; the floor is 110 (`docs/fps-run.md`).",
            "- **Open tasks** lists only tasks tied to the section; lap-wide ones are on the board (`python tools/tasks.py`).", ""]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", type=Path, help="a film check folder (default: the newest)")
    ap.add_argument("--fps", type=Path, help="a capture folder with fps_by_km.csv (default: the newest)")
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "sections.md")
    a = ap.parse_args(argv)
    top = tk.main_checkout()
    text = report(ROOT, a.check or newest(top, "out/film_check/*/accuracy.csv"),
                  a.fps or newest(top, "out/capture/*/fps_by_km.csv"), tk.load(top / "docs" / "tasks"))
    a.out.write_text(text, encoding="utf-8", newline="\n")
    print(f"{a.out} written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
