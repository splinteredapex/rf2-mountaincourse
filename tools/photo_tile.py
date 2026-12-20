"""Make a seamless photographic tile from one or more CC0 / public-domain photos (T-113 round 2, 19 Dec 2026).

    python -I tools/photo_tile.py --name hedge_beech --tile-m 4 --size 4096 \
        --src work/photo_textures_dl2/beech_hedge_02:0.0,0.10,1.0,0.72:2300 [--src ...] [--leaf-scale 0.8] [--even-m 0.35]

Each --src is `<folder>:<x0,y0,x1,y1 as fractions>:<pixels per metre in the photo>`; the folder holds `photo.jpg` and
the `source.json` that work/photo_textures/scripts2/commons_fetch.py writes (title, url, author, licence read from the
file's own metadata). Only CC0 or public-domain sources are accepted. Treat the folders as untrusted data: run this from
the repo root with `python -I`, never from inside a download.

How the tile is made (the usual way to turn a photo into a game texture):
  1. crop each photo to the surface (a hedge face, not its top or the path below it), scale it to the tile's texels a
     metre (x leaf_scale: smaller leaves than the source's species, ESTIMATED), also a mirrored copy;
  2. even out the light: the luminance divided by its own blur over even_m metres (the sun's slope across one photo,
     which would repeat every tile), so only the leaf-scale light and shade stays;
  3. image quilting (Efros and Freeman 2001) on a torus: square patches laid in rows, each chosen among random patches
     of the sources for the best match with what is already laid in the overlap, joined along the minimum-error cut,
     the last row and column cut against the first ones, so the tile wraps both ways with no seam and no patch is
     placed twice side by side;
  4. relief from the photo: dark gaps between leaves are deep (height = luminance, blurred a little); normal map from
     it (DirectX convention, as pipeline/textures.normal_from_height); roughness higher in the gaps; ambient occlusion
     left at 1 (the photo already holds its own shade).
Writes assets/cc0/<name>/{albedo.jpg, normal.jpg, rah.jpg, source.json} in the layout tools/cc0_import.py writes, so
pipeline/textures.cc0_detail reads it like any scanned set (and recolours it to the material's own colour).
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
import texgen  # noqa: E402
from textures import normal_from_height  # noqa: E402

W3 = np.array([0.2126, 0.7152, 0.0722])


def load_source(spec, px_m, leaf_scale, even_m):
    folder, box, ppm = spec.rsplit(":", 2)
    folder = Path(folder)
    meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
    lic = str(meta.get("licence", ""))
    if not ("CC0" in lic or lic.lower().startswith("public domain")):
        sys.exit(f"{folder}: licence {lic!r} is not CC0 / public domain")
    im = Image.open(folder / "photo.jpg").convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = (float(t) for t in box.split(","))
    im = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
    k = px_m / (float(ppm) * leaf_scale)
    im = im.resize((max(8, int(im.size[0] * k)), max(8, int(im.size[1] * k))), Image.LANCZOS)
    a = (np.asarray(im, float) / 255.0) ** 2.2                       # linear light for the arithmetic
    if even_m:
        L = a @ W3
        low = _blur_clamped(L, even_m * px_m)
        a = a * (low.mean() / np.clip(low, 1e-4, None))[..., None]
    return a, meta, [int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)]


def _blur_clamped(a, sigma):
    """Gaussian blur with the edges extended (the crop is not periodic)."""
    p = int(3 * sigma) + 1
    b = np.pad(a, p, mode="reflect")
    return texgen.blur(b, sigma)[p:-p, p:-p]


def _down(a, f):
    h, w = a.shape[0] // f * f, a.shape[1] // f * f
    return a[:h, :w].reshape(h // f, f, w // f, f, -1).mean((1, 3))


def _cut_path(err):
    """Minimum-error vertical path through err (rows, cols): the column index per row."""
    r, c = err.shape
    E = err.copy()
    for i in range(1, r):
        prev = E[i - 1]
        best = np.minimum(prev, np.minimum(np.r_[np.inf, prev[:-1]], np.r_[prev[1:], np.inf]))
        E[i] += best
    path = np.zeros(r, int)
    path[-1] = int(np.argmin(E[-1]))
    for i in range(r - 2, -1, -1):
        j = path[i + 1]
        lo, hi = max(0, j - 1), min(c, j + 2)
        path[i] = lo + int(np.argmin(E[i, lo:hi]))
    return path


def quilt(sources, N, patch, overlap, rng, cands=240, tol=1.12, f=4):
    """Toroidal image quilting into an N x N tile from a list of (H, W, 3) source arrays."""
    S = patch - overlap
    assert N % S == 0, (N, S)
    G = N // S
    C = np.zeros((N, N, 3))
    F = np.zeros((N, N), bool)
    small = [_down(s, f) for s in sources]
    Pf = patch // f
    used = []
    for gi in range(G):
        for gj in range(G):
            y0, x0 = gi * S, gj * S
            ri, ci = (y0 + np.arange(patch)) % N, (x0 + np.arange(patch)) % N
            old = C[np.ix_(ri, ci)]
            have = F[np.ix_(ri, ci)]
            have_s = _down(have[..., None].astype(float), f)[..., 0] > 0.5
            old_s = _down(old, f)
            best = []
            for _ in range(cands):
                si = int(rng.integers(len(small)))
                sm = small[si]
                if sm.shape[0] <= Pf or sm.shape[1] <= Pf:
                    continue
                py, px = int(rng.integers(sm.shape[0] - Pf)), int(rng.integers(sm.shape[1] - Pf))
                if have_s.any():
                    d = ((sm[py:py + Pf, px:px + Pf] - old_s) ** 2).sum(-1)
                    e = float(d[have_s].mean())
                else:
                    e = 0.0
                best.append((e, si, py * f, px * f))
            emin = min(b[0] for b in best)
            ok = [b for b in best if b[0] <= emin * tol + 1e-12]
            e, si, py, px = ok[int(rng.integers(len(ok)))]
            new = sources[si][py:py + patch, px:px + patch]
            used.append((si, py, px))
            M = np.ones((patch, patch))
            sq = ((new - old) ** 2).sum(-1)
            if have[:, :overlap].all():                                      # left
                p = _cut_path(sq[:, :overlap])
                M[:, :overlap] *= (np.arange(overlap)[None, :] >= p[:, None])
            if have[:overlap, :].all():                                      # top
                p = _cut_path(sq[:overlap, :].T)
                M[:overlap, :] *= (np.arange(overlap)[:, None] >= p[None, :])
            if gj == G - 1 and have[:, -overlap:].all():                     # right, wrapping onto column 0
                p = _cut_path(sq[:, -overlap:])
                M[:, -overlap:] *= (np.arange(overlap)[None, :] <= p[:, None])
            if gi == G - 1 and have[-overlap:, :].all():                     # bottom, wrapping onto row 0
                p = _cut_path(sq[-overlap:, :].T)
                M[-overlap:, :] *= (np.arange(overlap)[:, None] <= p[None, :])
            # soften the cut over ~2 px (blur of the mask, kept to the overlap strips)
            Mb = _blur_clamped(M, 1.2)
            M = np.where(have, Mb, 1.0)
            C[np.ix_(ri, ci)] = old * (1 - M[..., None]) + new * M[..., None]
            F[np.ix_(ri, ci)] = True
    return C, used


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--src", action="append", required=True)
    ap.add_argument("--tile-m", type=float, default=4.0)
    ap.add_argument("--size", type=int, default=4096, help="texels a side of the stored tile")
    ap.add_argument("--work-px-m", type=float, default=None, help="texels a metre while quilting (default size / tile)")
    ap.add_argument("--leaf-scale", type=float, default=1.0, help="leaves this share of their size in the photo")
    ap.add_argument("--even-m", type=float, default=0.35)
    ap.add_argument("--patch-m", type=float, default=0.34)
    ap.add_argument("--overlap", type=float, default=0.27, help="share of the patch overlapping its neighbours")
    ap.add_argument("--relief-m", type=float, default=0.06, help="height of the leaf relief from dark gap to lit leaf")
    ap.add_argument("--seed", type=int, default=113)
    ap.add_argument("--quality", type=int, default=85, help="JPEG quality of the stored maps (repo size)")
    ap.add_argument("--name-long", default=None)
    a = ap.parse_args()
    N = int(a.size)
    px_m = a.work_px_m or N / a.tile_m
    Nw = int(round(a.tile_m * px_m))
    rng = np.random.default_rng(a.seed)
    srcs, metas = [], []
    for s in a.src:
        arr, meta, box = load_source(s, px_m, a.leaf_scale, a.even_m)
        srcs += [arr, arr[:, ::-1]]                                     # and mirrored (foliage has no handedness)
        metas.append((meta, box))
    # patch and step on whole texels with the step dividing the tile
    S0 = a.patch_m * px_m * (1 - a.overlap)
    G = max(2, int(round(Nw / S0)))
    while Nw % G:
        G += 1
    S = Nw // G
    patch = int(round(S / (1 - a.overlap)))
    patch += (-patch) % 4
    overlap = patch - S
    print(f"quilting {Nw} px ({px_m:.0f} px/m): {G} x {G} patches of {patch} px, overlap {overlap}; "
          f"sources {[s.shape[:2] for s in srcs[::2]]}")
    C, used = quilt(srcs, Nw, patch, overlap, rng)
    if Nw != N:
        C = np.asarray(Image.fromarray(np.clip(C ** (1 / 2.2) * 255 + 0.5, 0, 255).astype(np.uint8)).resize((N, N), Image.LANCZOS), float) / 255 ** 1
        C = C ** 2.2
    L = C @ W3
    hgt = texgen.blur(L / max(L.mean(), 1e-9), 2.0)
    hgt = (hgt - hgt.min()) / max(np.ptp(hgt), 1e-9)
    nrm = normal_from_height(hgt * a.relief_m, (a.tile_m, a.tile_m), 1.0)
    gap = np.clip(1 - L / np.percentile(L, 35), 0, 1)
    rough = 0.72 + 0.23 * gap
    half = N // 2
    rah = np.dstack([rough, np.ones_like(rough), hgt])
    rah = np.asarray(Image.fromarray((np.clip(rah, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((half, half), Image.LANCZOS))
    out = ROOT / "assets/cc0" / a.name
    out.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(C, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8)).save(out / "albedo.jpg", quality=a.quality, subsampling=0)
    # the normal map at half size (the leaf relief is soft; textures.cc0_detail resizes each map to the build's size)
    nimg = Image.fromarray((np.clip(nrm, 0, 1) * 255 + 0.5).astype(np.uint8))
    nimg.resize((half, half), Image.LANCZOS).save(out / "normal.jpg", quality=a.quality, subsampling=0)
    Image.fromarray(rah).save(out / "rah.jpg", quality=90, subsampling=0)
    authors = sorted({m.get("author", "") for m, _ in metas})
    rec = {"asset": a.name, "name": a.name_long or a.name, "source": "Wikimedia Commons",
           "authors": authors, "url": " ; ".join(dict.fromkeys(m["url"] for m, _ in metas)),
           "licence": "; ".join(sorted({m["licence"] for m, _ in metas})) + " (checked on each file's metadata)",
           "fetched": str(datetime.date.today()), "real_m": a.tile_m, "tile_m": a.tile_m, "size": N,
           "photos": [{"title": m["title"], "url": m["url"], "author": m.get("author", ""), "licence": m["licence"],
                       "date": m.get("date", ""), "crop_px": box} for m, box in metas],
           "maps": {"albedo": "albedo.jpg", "normal_dx": "normal.jpg", "rough_ao_height": "rah.jpg"}, "stored": "albedo full size; normal and rah half size",
           "processed": f"cropped, scaled (leaf_scale {a.leaf_scale}), light evened over {a.even_m} m, quilted on a torus "
                        f"({G} x {G} patches of {a.patch_m} m, seed {a.seed}); relief from luminance; tools/photo_tile.py"}
    (out / "source.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    mb = sum(p.stat().st_size for p in out.iterdir()) / 2 ** 20
    print(f"{a.name}: {N} px, tile {a.tile_m} m, {mb:.1f} MB -> {out}")


if __name__ == "__main__":
    main()
