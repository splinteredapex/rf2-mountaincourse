"""Moor plant cards filled from CC0 plant photos: the alternative to the drawn veg_moor atlas (re-texture phase 2).

Chris, 13 Dec: heather, gorse and bracken (green and dead) from free single-plant photos, as a switchable alternative
to pipeline/moorart.py's drawing. No CC0 photo of these plants comes with a clean cut-out, so each card keeps the
drawn plant's silhouette (moorart's coverage, our own drawing) and takes its texture from a frame-filling CC0 photo
of the same plant (assets/cc0/plants/<name>/photo.jpg, Wikimedia Commons CC0; credits assets/cc0/CREDITS.md):

  colour   the photo, scaled per channel so its mean over the plant equals the drawn cell's mean (the drawn colours
           were set against the 2023 onboard, s_42500-s_54000), so the moor keeps its tone and the photo brings
           twigs, needles, fronds and the odd late gorse flower in their own relative colours
  shading  the drawn cell's large-scale shading (darker at the foot) multiplied in
  edge     the silhouette's outer band is cut by the photo's own dark gaps, so the top line breaks up like a real
           plant instead of a smooth dome (alpha 1 or 0; alpha_ref 191 as the drawn atlas)

Switch: config/materials.yaml cc0.moor_photo.enabled (default false: the drawn atlas, as today). Same atlas size and
layout, so no geometry, UV or memory change.
"""
from pathlib import Path

import numpy as np
from PIL import Image

import texgen

ROOT = Path(__file__).resolve().parents[1]
PLANTS = ROOT / "assets/cc0/plants"
W = np.array([0.2126, 0.7152, 0.0722])


def fill_cell(rgb, cov, photo, edge_px=20.0, ragged=True, match="colour", sat=1.0, contrast=1.0):
    """One atlas cell (rgb (n,n,3), cov (n,n) 0..1) filled from `photo` (n,n,3). Returns rgb, cov. ragged: break the
    outer band of the silhouette up (mounds: heather, gorse); off for cells already drawn as fine parts (fronds).
    match: "colour" = the photo scaled per channel to the drawn cell's mean colour; "lum" = only to its mean luminance,
    keeping the photo's own hue (dead bracken is russet, the drawn cell is green), with saturation x `sat`."""
    m = cov > 0.5
    if m.sum() < 16:
        return rgb, cov
    p = photo.astype(float)
    if contrast != 1.0:   # tone the photo's light and shade down toward its mean (sunlit close-ups are harsher than a card)
        pmean = p[m].mean(0)
        p = np.clip(pmean + contrast * (p - pmean), 0, 1)
    pm, dm = p[m].mean(0), rgb[m].mean(0)
    if match == "lum":
        Lp_ = (p @ W)[..., None]
        p = Lp_ + sat * (p - Lp_)
        col = p * (float(dm @ W) / max(float(p[m].mean(0) @ W), 1e-3))
    else:
        col = p * (dm / np.maximum(pm, 1e-3))
    Ld = rgb @ W
    low = texgen.blur(np.where(m, Ld, Ld[m].mean()), 12.0)
    shade = np.clip(low / max(Ld[m].mean(), 1e-3), 0.6, 1.3)
    col = col * shade[..., None]
    # ragged edge: in the outer band of the silhouette, drop texels where the photo is darker than its surroundings
    soft = texgen.blur(m.astype(float), edge_px)
    Lp = p @ W
    hp = (Lp - texgen.blur(Lp, 4.0)) / (Lp.std() + 1e-6)
    band = (soft < 0.97) if ragged else np.zeros_like(m)
    keep = ~band | (hp + (soft - 0.65) * 8.0 > 0)
    cov2 = np.where(m & keep, 1.0, 0.0)
    return np.clip(col, 0, 1), cov2


def apply(atlas, cfg, cells, cell_px, grid, pad):
    """atlas: moorart.atlas() RGBA; cfg: {cell name: {photo: <assets/cc0/plants name>, ragged: true}}; cells:
    moorart.CELLS. Returns a new atlas."""
    import trees
    out = atlas.copy()
    for name, spec in (cfg or {}).items():
        spec = spec if isinstance(spec, dict) else {"photo": spec}
        photo = spec["photo"]
        if name not in cells:
            print(f"  moor photo: no cell {name}")
            continue
        f = PLANTS / photo / "photo.jpg"
        if not f.exists():
            print(f"  moor photo: {photo} missing; {name} stays drawn")
            continue
        i = cells.index(name)
        c, r = i % grid, i // grid
        ys, xs = slice(r * cell_px, (r + 1) * cell_px), slice(c * cell_px, (c + 1) * cell_px)
        ph = np.asarray(Image.open(f).convert("RGB").resize((cell_px, cell_px), Image.LANCZOS), float) / 255
        rgb, cov = fill_cell(out[ys, xs, :3], out[ys, xs, 3], ph, ragged=bool(spec.get("ragged", True)),
                             match=spec.get("match", "colour"), sat=float(spec.get("sat", 1.0)),
                             contrast=float(spec.get("contrast", 1.0)))
        p = int(pad * cell_px)
        cov[:p], cov[-p:], cov[:, :p], cov[:, -p:] = 0, 0, 0, 0
        out[ys, xs, :3] = trees._dilate_colour(rgb, cov)
        out[ys, xs, 3] = cov
        print(f"  moor photo: {name} <- plants/{photo}")
    return out
