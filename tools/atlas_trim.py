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

    python tools/atlas_trim.py --draw [--config <course.yaml>]   # T-060: draw the atlases as the build does, no textures

--draw (T-060, 18 Dec): the atlases are drawn here with the build's leaf settings (pipeline/textures.leaf_settings:
config/materials.yaml settings, scenery.conifer_form of --config), so the file can be renewed without a texture build.
textures.py stops the build when a drawing reaches outside its box or into a corner cut (check_alpha below; it only
warned before, and 0.38.0 shipped the T-057 cypress cut to flat sides), and tests/test_t060_conifer_box.py draws the
cone cells with conifer_form on and off and checks them against the file.

Corner cuts (0.36, scenery.fill_rate.card_hull): for each corner of the box, the largest triangle off it that holds no
texel of the drawing: a supporting line of the drawing's convex hull (alpha >= --alpha) moved out by --margin, its legs
along the box's edges at most half the edge. Written as "cuts": {cell: {bl|br|tl|tr: [leg x, leg y, area]}} in the same
shares; trees._card cuts the largest scenery.fill_rate.card_hull.corners of them off each card (the same texels on
screen, less fill; a 6-sided card at 2 corners). --check tests the cuts as well.
"""
import argparse
import datetime
import json
import math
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


def _cell_points(alpha, gx, gy, thr):
    """{cell index: (n, 2) texel centres with alpha >= thr, in shares of the cell inside its pad (x right, y up)}."""
    import trees
    H, W = alpha.shape
    cw, ch = W / gx, H / gy
    out = {}
    for r in range(gy):
        for c in range(gx):
            x0, x1 = (c + trees.PAD) * cw, (c + 1 - trees.PAD) * cw
            yt, yb = (r + trees.PAD) * ch, (r + 1 - trees.PAD) * ch
            m = alpha[int(round(yt)):int(round(yb)), int(round(x0)):int(round(x1))] >= thr
            if m.any():
                ys, xs = np.nonzero(m)
                out[r * gx + c] = np.c_[(xs + 0.5) / m.shape[1], (m.shape[0] - ys - 0.5) / m.shape[0]]
    return out


CORNERS = {"bl": (0, 1), "br": (2, 1), "tl": (0, 3), "tr": (2, 3)}      # (x index, y index) into the box


def corner_cuts(pts, box, margin, steps=90):
    """{corner: [leg x, leg y, area]} for the box: the largest clear triangle off each corner (see the module text)."""
    from scipy.spatial import ConvexHull
    hp = pts[ConvexHull(pts).vertices] if len(pts) >= 3 else pts
    w_, h_ = box[2] - box[0], box[3] - box[1]
    out = {}
    for k, (ix, iy) in CORNERS.items():
        cx, cy = box[ix], box[iy]
        sx, sy = (1.0 if ix == 2 else -1.0), (1.0 if iy == 3 else -1.0)       # the corner's outward directions
        best = (0.0, 0.0, 0.0)
        for ang in np.linspace(0.03, np.pi / 2 - 0.03, steps):
            nx, ny = math.cos(ang) * sx, math.sin(ang) * sy
            c = float((hp @ np.array([nx, ny])).max()) + margin           # the hull's supporting line, moved out
            d = cx * nx + cy * ny - c
            if d <= 0:
                continue
            a, b = min(d / abs(nx), w_ / 2), min(d / abs(ny), h_ / 2)
            if a * b / 2 > best[2]:
                best = (a, b, a * b / 2)
        if best[2] > 0:
            out[k] = [round(best[0] - 1e-4, 4), round(best[1] - 1e-4, 4), round(best[2], 5)]
    return out


def outside_cuts(pts, box, cuts):
    """How many of pts lie inside a cut triangle (0 = the cuts hold no texel of the drawing)."""
    bad = 0
    for k, (a, b, _) in (cuts or {}).items():
        ix, iy = CORNERS[k]
        dx, dy = np.abs(pts[:, 0] - box[ix]), np.abs(pts[:, 1] - box[iy])
        bad += int(((dx / max(a, 1e-9) + dy / max(b, 1e-9)) < 1.0).sum())
    return bad


def check_alpha(name, alpha, have, thr=8, cells=None):
    """The faults of one atlas against its entry in data/atlas_trim.json: ["<name> cell i: ..."], [] when every drawing
    lies inside its box and no texel in a corner cut. alpha: the atlas's alpha, 0-255; have: the file's entry for the
    atlas ({"cells", "cuts"}); cells: only these cell indices (None = all). Used by --check, pipeline/textures.py
    (which stops the build) and the tests."""
    gx, gy = grid_of(name)
    bad = []
    now = boxes(alpha, gx, gy, thr, 0.0)
    for i, b in now.items():
        if cells is not None and i not in cells:
            continue
        t = (have.get("cells") or {}).get(str(i))
        if t is None or b[0] < t[0] - 1e-4 or b[1] < t[1] - 1e-4 or b[2] > t[2] + 1e-4 or b[3] > t[3] + 1e-4:
            bad.append(f"{name} cell {i}: drawing {b} outside the trim {t}")
    cuts = have.get("cuts") or {}
    if cuts:
        for i, p_ in _cell_points(alpha, gx, gy, thr).items():
            if cells is not None and i not in cells:
                continue
            t, c_ = (have.get("cells") or {}).get(str(i)), cuts.get(str(i))
            if t is not None and c_ and outside_cuts(p_, t, c_):
                bad.append(f"{name} cell {i}: {outside_cuts(p_, t, c_)} texels of the drawing in a corner cut")
    return bad


def draw_atlases(config=None):
    """{atlas name: alpha 0-255} drawn as pipeline/textures.py draws them (its leaf_settings), without writing textures."""
    import texbudget
    import textures
    import trees
    textures.leaf_settings(texbudget.load()["settings"], Path(config) if config else ROOT / "config/course.yaml")
    return {name: trees.atlas("crowns" if name == "veg_crowns" else "clusters")[..., 3] * 255.0 for name in ATLASES}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("textures", nargs="?", default=None, help="a build's textures folder (not with --draw)")
    ap.add_argument("--draw", action="store_true", help="draw the atlases here (the build's settings) instead of reading DDS")
    ap.add_argument("--config", default=None, help="--draw: the course config (scenery.conifer_form); default config/course.yaml")
    ap.add_argument("--out", default=None, help="default: the file the course config's drawings go with (trees.trim_file: "
                    "data/atlas_trim_open.json with scenery.crown_open on, else data/atlas_trim.json)")
    ap.add_argument("--margin", type=float, default=0.02)
    ap.add_argument("--alpha", type=int, default=8)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if not a.draw and not a.textures:
        ap.error("give a textures folder or --draw")
    if a.out is None:
        import yaml
        import trees
        cfg_ = yaml.safe_load((Path(a.config) if a.config else ROOT / "config/course.yaml").read_text(encoding="utf-8")) or {}
        a.out = str(ROOT / trees.trim_file(cfg_.get("scenery") or {}))
    if a.draw:
        drawn = draw_atlases(a.config)
        src = f"tools/atlas_trim.py --draw{' --config ' + a.config if a.config else ''}"
    else:
        tex = Path(a.textures)
        drawn = {}
        for name in ATLASES:
            f = tex / f"{name}.dds"
            if f.exists():
                drawn[name] = np.asarray(Image.open(f).convert("RGBA"))[:, :, 3]
        src = f"tools/atlas_trim.py on {tex.as_posix()}"
    if a.check:
        have = json.loads(Path(a.out).read_text(encoding="utf-8")).get("atlases") or {}
        bad = []
        for name, al in drawn.items():
            if name in have:
                bad += check_alpha(name, al, have[name], a.alpha)
        print("\n".join(bad) if bad else "atlas trim: every drawing inside its trim")
        sys.exit(1 if bad else 0)
    res = {"source": f"{src} ({datetime.date.today().isoformat()}); COMPUTED",
           "alpha_min": a.alpha, "margin": a.margin, "atlases": {}}
    for name in ATLASES:
        if name not in drawn:
            sys.exit(f"missing {name}")
        al = drawn[name]
        gx, gy = grid_of(name)
        cells = boxes(al, gx, gy, a.alpha, a.margin)
        area = [(b[2] - b[0]) * (b[3] - b[1]) for b in cells.values()]
        pts = _cell_points(al, gx, gy, a.alpha)
        cuts = {i: corner_cuts(pts[i], cells[i], a.margin) for i in cells if i in pts}
        res["atlases"][name] = {"grid": [gx, gy], "size": [al.shape[1], al.shape[0]],
                                "cells": {str(k): v for k, v in sorted(cells.items())},
                                "cuts": {str(k): v for k, v in sorted(cuts.items())}}
        kept = {k_: np.mean([ar - sum(sorted((c_[2] for c_ in cuts.get(i, {}).values()), reverse=True)[:k_])
                             for i, ar in zip(cells, area)]) for k_ in (2, 4)}
        print(f"{name}: {len(cells)} cells, kept area {np.mean(area):.2f} of the rect on average (min {min(area):.2f}); "
              f"with corner cuts {kept[2]:.2f} at 2 corners, {kept[4]:.2f} at 4")
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
