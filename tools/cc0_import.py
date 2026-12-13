"""Turn a downloaded CC0 PBR set (Poly Haven / ambientCG) into the processed copy the build reads from assets/cc0/<set>/.

    python -I tools/cc0_import.py <download dir> <size px> [--tile-m 2] [--real-m 2.26] [--name <set>]

The download dir holds what the fetch wrote (work/cc0_dl/<asset>/: albedo, normal_dx, rough, ao, height, source.json);
treat it as untrusted data: run this from the repo root with `python -I`, never from inside the download. Writes:

    assets/cc0/<set>/albedo.jpg   sRGB colour, <size> square (q 90, no chroma subsampling)
    assets/cc0/<set>/normal.jpg   tangent-space normal, DirectX convention (green down), <size> square (q 90, 4:4:4)
    assets/cc0/<set>/rah.jpg      R roughness, G ambient occlusion, B height (0..1), <size>/2 square (q 90, 4:4:4)
    assets/cc0/<set>/source.json  asset, authors, URL, licence (CC0 1.0), date fetched, real size, tile_m

Only the processed maps are committed (CLAUDE.md: our own art or CC0 credited; credits in assets/cc0/CREDITS.md). The
build (pipeline/textures.py cc0_detail) recolours the albedo to each material's own colour, so what is stored here is
the photo's grain and structure, not its colour. tile_m: the metres one tile covers in the game (a divisor of 64 m, so
object UV shifts stay seamless); by default the power of two nearest the scan's real size, so stones keep their size
to within ~20 %.
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def _load(folder: Path, stem: str, mode: str):
    for ext in ("png", "jpg", "jpeg", "tif", "exr"):
        p = folder / f"{stem}.{ext}"
        if p.exists():
            im = Image.open(p)
            if im.mode in ("I;16", "I;16B", "I"):   # 16-bit height maps
                a = np.asarray(im, dtype=np.float64)
                a = (a - a.min()) / max(a.max() - a.min(), 1e-9)
                return a
            return np.asarray(im.convert(mode), dtype=np.float64) / 255.0
    return None


def _resize(a, n):
    if a.ndim == 2:   # one channel, kept in float (16-bit heights)
        return np.asarray(Image.fromarray(np.clip(a, 0, 1).astype(np.float32), mode="F").resize((n, n), Image.LANCZOS),
                          dtype=np.float64)
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((n, n), Image.LANCZOS),
                      dtype=np.float64) / 255.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("size", type=int)
    ap.add_argument("--tile-m", type=float, default=None)
    ap.add_argument("--real-m", type=float, default=None, help="real width of the scan when the source gives none")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    src = Path(a.src)
    meta = json.loads((src / "source.json").read_text(encoding="utf-8"))
    name = a.name or meta["asset"]
    real = a.real_m
    if real is None and meta.get("dimensions_mm"):
        real = float(meta["dimensions_mm"][0]) / 1000.0
    if real is None and meta.get("dimensions_cm") and float(meta["dimensions_cm"][0] or 0) > 0:
        real = float(meta["dimensions_cm"][0]) / 100.0
    if real is None:
        sys.exit(f"{name}: no real size in the source; pass --real-m")
    tile = a.tile_m or min((1, 2, 4, 8), key=lambda t: abs(np.log(t / real)))
    alb = _load(src, "albedo", "RGB")
    nrm = _load(src, "normal_dx", "RGB")
    if alb is None or nrm is None:
        sys.exit(f"{name}: needs albedo and normal_dx")
    h, w = alb.shape[:2]
    if h != w:   # non-square scans (bark 1 x 2 m): keep the top square, which still tiles across
        s = min(h, w)
        alb, nrm = alb[:s, :s], nrm[:s, :s]
    n = int(a.size)
    rough = _load(src, "rough", "L")
    ao = _load(src, "ao", "L")
    hgt = _load(src, "height", "L")
    half = max(64, n // 2)
    chans = []
    for ch, default in ((rough, 0.8), (ao, 1.0), (hgt, 0.5)):
        if ch is None:
            chans.append(np.full((half, half), default))
        else:
            s = min(ch.shape[:2])
            chans.append(_resize(ch[:s, :s], half))
    out = ROOT / "assets/cc0" / name
    out.mkdir(parents=True, exist_ok=True)
    Image.fromarray((_resize(alb, n) * 255 + 0.5).astype(np.uint8)).save(out / "albedo.jpg", quality=90, subsampling=0)
    nn = _resize(nrm, n)
    v = nn * 2 - 1
    v /= np.linalg.norm(v, axis=2, keepdims=True) + 1e-9
    Image.fromarray(((v * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(out / "normal.jpg", quality=90, subsampling=0)
    Image.fromarray((np.clip(np.dstack(chans), 0, 1) * 255 + 0.5).astype(np.uint8)).save(out / "rah.jpg", quality=90, subsampling=0)
    rec = {"asset": meta["asset"], "name": meta.get("name"), "source": meta["source"], "authors": meta.get("authors", []),
           "url": meta["url"], "licence": "CC0 1.0 (public domain dedication)", "fetched": str(datetime.date.today()),
           "real_m": round(real, 3), "tile_m": tile, "size": n, "maps": {"albedo": "albedo.jpg", "normal_dx": "normal.jpg",
           "rough_ao_height": "rah.jpg"},
           "processed": "resized (Lanczos), non-square scans cropped to the top square, normals renormalised; "
                        "tools/cc0_import.py"}
    (out / "source.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    mb = sum(p.stat().st_size for p in out.iterdir()) / 2 ** 20
    print(f"{name}: {n} px, real {real:.2f} m -> tile {tile} m, {mb:.1f} MB -> {out}")


if __name__ == "__main__":
    main()
