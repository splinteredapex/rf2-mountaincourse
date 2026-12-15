"""Leaf-card trim (0.35.0, review-v0.34.0 finding 4, plan 5): the opaque part of each cell of the crown and cluster atlases.

    python tools/atlas_trim.py <build>/textures [--out data/atlas_trim.json] [--margin 0.02] [--alpha 8]
    python tools/atlas_trim.py <build>/textures --check      # a built atlas against the file (textures.py runs this)

An alpha-tested card is shaded over its whole quad before the test discards the clear texels (tools/alpha_cost.py), and a
crown or cluster drawing fills 60-90 % of its cell's box, so about a quarter of every leaf card's fill is clear margin.
For each cell this measures the box round the texels with alpha >= --alpha (of 255; well under the game's 191 test, so
the softer texels of the lower mips stay inside), as shares of the cell's rect (pipeline/trees.cell_rect, inside its
pad; x left to right, y from the foot up), widened by --margin each side. pipeline/trees._card cuts the cards to it when
scenery.leaf_card_trim is on: the same texels on screen, less fill. COMPUTED from the atlases the build wrote.
--check: every cell's drawing must lie inside the file's box (exit 1 and the cells otherwise: re-run without --check).
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
ATLASES = {"veg_crowns": "CROWN", "veg_clusters": "CLUSTER"}


def grid_of(name):
    import trees
    return (trees.CROWN_GX, trees.CROWN_GY) if name == "veg_crowns" else (trees.GRID, trees.GRID)


def boxes(alpha, gx, gy, thr, margin):
    """{cell index: [fx0, fy0, fx1, fy1]} for the cells with any texel at or over thr."""
    import trees
    H, W = alpha.shape
    cw, ch = W / gx, H / gy
    out = {}
    for r in range(gy):
        for c in range(gx):
            x0, x1 = (c + trees.PAD) * cw, (c + 1 - trees.PAD) * cw
            yt, yb = (r + trees.PAD) * ch, (r + 1 - trees.PAD) * ch
            m = alpha[int(round(yt)):int(round(yb)), int(round(x0)):int(round(x1))] >= thr
            if not m.any():
                continue
            ys, xs = np.nonzero(m)
            w_, h_ = m.shape[1], m.shape[0]
            fx0, fx1 = xs.min() / w_ - margin, (xs.max() + 1) / w_ + margin
            fy0, fy1 = (h_ - ys.max() - 1) / h_ - margin, (h_ - ys.min()) / h_ + margin
            out[r * gx + c] = [round(float(np.clip(v, 0.0, 1.0)), 4) for v in (fx0, fy0, fx1, fy1)]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("textures")
    ap.add_argument("--out", default=str(ROOT / "data/atlas_trim.json"))
    ap.add_argument("--margin", type=float, default=0.02)
    ap.add_argument("--alpha", type=int, default=8)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    tex = Path(a.textures)
    if a.check:
        have = json.loads(Path(a.out).read_text(encoding="utf-8")).get("atlases") or {}
        bad = []
        for name in ATLASES:
            f = tex / f"{name}.dds"
            if not f.exists() or name not in have:
                continue
            gx, gy = grid_of(name)
            now = boxes(np.asarray(Image.open(f).convert("RGBA"))[:, :, 3], gx, gy, a.alpha, 0.0)
            for i, b in now.items():
                t = have[name]["cells"].get(str(i))
                if t is None or b[0] < t[0] - 1e-4 or b[1] < t[1] - 1e-4 or b[2] > t[2] + 1e-4 or b[3] > t[3] + 1e-4:
                    bad.append(f"{name} cell {i}: drawing {b} outside the trim {t}")
        print("\n".join(bad) if bad else "atlas trim: every drawing inside its trim")
        sys.exit(1 if bad else 0)
    res = {"source": f"tools/atlas_trim.py on {tex.as_posix()} ({datetime.date.today().isoformat()}); COMPUTED",
           "alpha_min": a.alpha, "margin": a.margin, "atlases": {}}
    for name in ATLASES:
        f = tex / f"{name}.dds"
        if not f.exists():
            sys.exit(f"missing {f}")
        im = Image.open(f).convert("RGBA")
        gx, gy = grid_of(name)
        cells = boxes(np.asarray(im)[:, :, 3], gx, gy, a.alpha, a.margin)
        area = [(b[2] - b[0]) * (b[3] - b[1]) for b in cells.values()]
        res["atlases"][name] = {"grid": [gx, gy], "size": list(im.size), "cells": {str(k): v for k, v in sorted(cells.items())}}
        print(f"{name}: {len(cells)} cells, kept area {np.mean(area):.2f} of the rect on average (min {min(area):.2f})")
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
