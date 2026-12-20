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
    ap.add_argument("src", help="download dir, or `credits` to rewrite assets/cc0/CREDITS.md from every source.json")
    ap.add_argument("size", type=int, nargs="?", default=1024)
    ap.add_argument("--tile-m", type=float, default=None)
    ap.add_argument("--real-m", type=float, default=None, help="real width of the scan when the source gives none")
    ap.add_argument("--name", default=None)
    ap.add_argument("--photo", default=None, metavar="X0,Y0,X1,Y1",
                    help="a single CC0 photo (Wikimedia Commons, written by the survey's wm_get: photo.jpg + source.json): "
                         "crop this square (fractions of width and height), resize to <size>, store as "
                         "assets/cc0/plants/<name>/photo.jpg (pipeline/plantphoto.py fills plant cards from it)")
    ap.add_argument("--building", action="store_true",
                    help="with --photo: keep the crop's aspect, longest side <size>, and store it as "
                         "assets/cc0/building/<name>/photo.jpg (T-115: pipeline/bldphoto.py fills window glass and "
                         "door leaves from it)")
    ap.add_argument("--decal", action="store_true",
                    help="an ambientCG decal set (albedo + opacity, or albedo alone on white): store its darkening mask, "
                         "longest side <size>, as assets/cc0/weathering/<name>/mask.png with the stain's mean colour "
                         "(T-115 round 2: pipeline/bldphoto.py lays rain streaks on the rendered walls from it)")
    a = ap.parse_args()
    if a.src == "credits":
        return credits()
    if a.photo:
        return photo(a)
    if a.decal:
        return decal(a)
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


def credits():
    base = ROOT / "assets/cc0"
    rows, prow = [], []
    for d in sorted(p for p in base.iterdir() if p.is_dir() and p.name not in ("plants", "building", "weathering")):
        m = json.loads((d / "source.json").read_text(encoding="utf-8"))
        rows.append(f"| `{d.name}` | {m['name']} | {m['source']} | {', '.join(m['authors'])} | {m['url']} | CC0 1.0 | "
                    f"{m['fetched']} | {m['real_m']} m -> {m['tile_m']} m, {m['size']} px |")
    for d in sorted((base / "plants").iterdir()) if (base / "plants").exists() else []:
        m = json.loads((d / "source.json").read_text(encoding="utf-8"))
        prow.append(f"| `plants/{d.name}` | {m['title'].replace('|', '/')} | {m['source']} | {m['author']} | {m['url']} | "
                    f"{m['licence']} | {m['fetched']} | crop {m['crop']} -> {m['size']} px |")
    brow = []
    for d in sorted((base / "building").iterdir()) if (base / "building").exists() else []:
        m = json.loads((d / "source.json").read_text(encoding="utf-8"))
        brow.append(f"| `building/{d.name}` | {m['title'].replace('|', '/')} | {m['source']} | {m['author']} | {m['url']} | "
                    f"{m['licence']} | {m['fetched']} | crop {m['crop']} -> {m['size']} px |")
    wrow = []
    for d in sorted((base / "weathering").iterdir()) if (base / "weathering").exists() else []:
        m = json.loads((d / "source.json").read_text(encoding="utf-8"))
        wrow.append(f"| `weathering/{d.name}` | {m['title'].replace('|', '/')} | {m['source']} | {m['author']} | {m['url']} | "
                    f"{m['licence']} | {m['fetched']} | mask {m['size']} px |")
    txt = """# CC0 texture sources: credits

Every source below is released under **CC0 1.0** (public domain dedication: no conditions, no attribution required),
checked on its page when fetched. We credit the authors anyway, as a courtesy, here and in the release notes. Each
folder holds our processed copy (`tools/cc0_import.py`), not the original download; `source.json` in each folder
records the same facts. Regenerate this file with `python -I tools/cc0_import.py credits`.

## Scanned PBR sets (grain, relief, roughness, AO)

Resized, non-square scans cropped, normals renormalised, roughness / AO / height packed in `rah.jpg`. The build
recolours each scan to the material's own film-calibrated colour (`config/materials.yaml` `cc0`): brightness only,
or with part of the scan's own colour kept around that mean where a detail sets `chroma` (the T-113 photo-texture items).

| Folder | Set | Library | Authors | URL | Licence | Fetched | Real size -> tile, stored |
| --- | --- | --- | --- | --- | --- | --- | --- |
""" + "\n".join(rows) + """

## Single-plant photos (moor plant cards, `cc0.moor_photo`)

A square crop of a frame-filling photo of the plant; `pipeline/plantphoto.py` fills the drawn plant cards from it.

| Folder | File | Library | Author | URL | Licence | Fetched | Used |
| --- | --- | --- | --- | --- | --- | --- | --- |
""" + "\n".join(prow) + """

## Building photos (window glass and door leaves, T-115 `cc0.bld_photo`)

Photographs of real windows and doors, observed square-on; `pipeline/bldphoto.py` fills the drawn window panes and door
leaves of the `bld_window` / `bld_door` atlases from crops of them (the drawn frames, colours and depth are kept).

| Folder | File | Library | Author | URL | Licence | Fetched | Used |
| --- | --- | --- | --- | --- | --- | --- | --- |
""" + "\n".join(brow) + """

## Weathering decals (rain streaks on rendered walls, T-115 round 2 `cc0.bld_photo.walls`)

ambientCG decals of water staining ("a photo texture with PBR maps" on its pages; its API lists the creation method as
PBRProcedural, so how much is photographed is not stated). Only the stain's mask and mean colour are stored;
`pipeline/bldphoto.py` lays crops of them over the rendered walls' albedo as darkening, the house keeps its paint.

| Folder | Decal | Library | Author | URL | Licence | Fetched | Stored |
| --- | --- | --- | --- | --- | --- | --- | --- |
""" + "\n".join(wrow) + "\n"
    (base / "CREDITS.md").write_text(txt, encoding="utf-8")
    print(f"CREDITS.md: {len(rows)} sets, {len(prow)} photos, {len(brow)} building photos, {len(wrow)} decals")


def photo(a):
    src = Path(a.src)
    meta = json.loads((src / "source.json").read_text(encoding="utf-8"))
    lic = meta["licence"]
    if not ("CC0" in lic or lic.lower().startswith("public domain")):
        sys.exit(f"{a.src}: licence {lic} is not CC0 / public domain")
    im = Image.open(next(f for f in sorted(src.glob("photo.*")) if f.suffix.lower() in (".jpg", ".jpeg", ".png"))).convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = (float(t) for t in a.photo.split(","))
    box = (int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))
    out = ROOT / "assets/cc0" / ("building" if a.building else "plants") / a.name
    out.mkdir(parents=True, exist_ok=True)
    c = im.crop(box)
    if a.building:   # keep the aspect: the window and door crops are taken from it in fractions
        k = a.size / max(c.size)
        c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
    else:
        c = c.resize((a.size, a.size), Image.LANCZOS)
    c.save(out / "photo.jpg", quality=90, subsampling=0)
    rec = {"title": meta["title"], "author": meta.get("author", ""), "licence": lic, "licence_url": meta.get("licence_url", ""),
           "url": meta.get("page") or meta["url"], "source": "Wikimedia Commons", "fetched": str(datetime.date.today()), "crop": box,
           "size": a.size, "processed": "cropped and resized; tools/cc0_import.py --photo"}
    (out / "source.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(f"{out.parent.name}/{a.name}: crop {box} of {w}x{h} -> {a.size} px, {(out / 'photo.jpg').stat().st_size / 2**20:.2f} MB")


def decal(a):
    """ambientCG decal (the fetch wrote albedo.jpg, opacity.jpg if the set has one, source.json): the darkening mask =
    the opacity, or 1 - the albedo's luminance where the decal is drawn on white; the stain's mean colour where the
    mask is over 0.3. Stored as an 8-bit grey PNG (longest side <size>) and source.json."""
    src = Path(a.src)
    meta = json.loads((src / "source.json").read_text(encoding="utf-8"))
    if meta.get("licence") != "CC0":
        sys.exit(f"{a.src}: licence {meta.get('licence')} is not CC0")
    alb = _load(src, "albedo", "RGB")
    op = _load(src, "opacity", "L")
    if op is None:
        L = alb @ [0.2126, 0.7152, 0.0722]
        op = np.clip((L.max() - L) / max(L.max() - L.min(), 1e-6), 0, 1)
    h, w = op.shape
    k = a.size / max(h, w)
    size = (max(1, round(w * k)), max(1, round(h * k)))
    m = np.asarray(Image.fromarray((np.clip(op, 0, 1) * 255 + 0.5).astype(np.uint8)).resize(size, Image.LANCZOS))
    sel = op > 0.3
    tint = [round(float(c), 4) for c in (alb[sel].mean(0) if sel.any() else alb.reshape(-1, 3).mean(0))]
    out = ROOT / "assets/cc0/weathering" / (a.name or meta["asset"])
    out.mkdir(parents=True, exist_ok=True)
    Image.fromarray(m).save(out / "mask.png", optimize=True)
    rec = {"title": meta.get("name") or meta["asset"], "asset": meta["asset"], "author": ", ".join(meta.get("authors", [])),
           "licence": "CC0 1.0 (public domain dedication)", "url": meta["url"], "source": meta["source"],
           "fetched": str(datetime.date.today()), "crop": [0, 0, w, h], "size": max(size), "tint": tint,
           "kind": meta.get("method"), "processed": "opacity (or 1 - luminance on white) resized (Lanczos) to a grey mask; "
                                                   "mean stain colour; tools/cc0_import.py --decal"}
    (out / "source.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(f"weathering/{out.name}: {w}x{h} -> {size}, tint {tint}, {(out / 'mask.png').stat().st_size / 2**20:.2f} MB")


if __name__ == "__main__":
    main()
