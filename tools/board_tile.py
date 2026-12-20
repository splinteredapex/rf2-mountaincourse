"""Make a close-board fence tile from CC0 plank scans (T-116 photo textures round 4, 20 Dec 2026).

    python -I tools/board_tile.py --name fence_boards --tile-m 2 --size 2048 \
        --src work/cc0_dl/brown_planks_03:1.0:0.7 --src work/cc0_dl/wood_planks_grey:1.5:0.3

Each --src is `<download folder>:<real width of the scan in metres>:<share of the boards taken from it>`; the folder holds
what a Poly Haven fetch wrote (albedo.jpg, normal_dx.jpg, rough.jpg, ao.jpg, height.jpg, source.json: CC0 only). Treat
it as untrusted data: run this from the repo root with `python -I`, never from inside the download.

Why not the scan as it is: a plank scan is one metre of boards that repeats every metre along a fence (the same nine
boards, the same knots), and most scans' boards are 200-300 mm wide, where a close-board fence has feather-edge boards
of 100-150 mm (75 mm of each lapped under the next: 100-125 mm showing). So the tile is laid board by board:
  1. the board seams of each scan are found (the height map's column minima) and every board is cut out between them;
     a board wider than 150 mm is split down its grain into strips of about 120 mm;
  2. the tile (tile_m square, vertical boards) is filled left to right with boards of 100-130 mm showing (ESTIMATED,
     a standard 125 mm feather-edge board lapped about 20 mm), each a strip chosen at random (by --src share),
     stretched to its width, rolled up or down at random (the scans tile vertically), mirrored at random, and given its
     own brightness (x0.88-1.12) and warmth (greyer or browner by up to 4 %): old fences are re-boarded a board at a time,
     and each board weathers on its own;
  3. the lap: the thick edge of each board throws a dark line on the board beside it (3 mm, x0.55) and the board's
     face tapers across its width (feather-edge), which the normal map shows as a faint ramp; the scan's own relief
     (grain, splits, knots) is kept inside each board.
Albedo is the scans' own sRGB colour (pipeline/textures.cc0_detail normalises it to mean 1 and keeps `chroma` of it
around the material's colour); normal (DirectX), and rough / AO / height packed in rah.jpg, in the layout
tools/cc0_import.py writes. Writes assets/cc0/<name>/{albedo.jpg, normal.jpg, rah.jpg, source.json}.
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
W3 = np.array([0.2126, 0.7152, 0.0722])


def _img(path: Path, mode):
    for ext in ("jpg", "png", "jpeg"):
        p = path.with_suffix("." + ext)
        if p.exists():
            return np.asarray(Image.open(p).convert(mode), float) / 255.0
    return None


def _resize(a, w, h):
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((w, h), Image.LANCZOS), float)
    return np.dstack([_resize(a[..., k], w, h) for k in range(a.shape[2])])


def boards_of(folder: Path, real_m, max_board_m=0.15, split_m=0.12):
    """Every board of a vertical-plank scan as a dict of strips (rgb, normal, rough, ao, height), cut between the seams
    (height-map column minima at least 70 mm apart), wider boards split down the grain into strips of about split_m."""
    meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
    assert "CC0" in meta.get("licence", "") or meta.get("source") == "Poly Haven", f"{folder}: not CC0"
    alb = _img(folder / "albedo", "RGB")
    nrm = _img(folder / "normal_dx", "RGB")
    rough = _img(folder / "rough", "L")
    ao = _img(folder / "ao", "L")
    hgt = _img(folder / "height", "L")
    n = alb.shape[1]
    px_m = n / real_m
    for k, a in (("rough", rough), ("ao", ao), ("height", hgt)):
        if a is not None and a.shape[:2] != alb.shape[:2]:
            raise SystemExit(f"{folder}: {k} map size differs from the albedo")
    rough = rough if rough is not None else np.full(alb.shape[:2], 0.8)
    ao = ao if ao is not None else np.ones(alb.shape[:2])
    hgt = hgt if hgt is not None else (alb @ W3)
    prof = hgt.mean(0)
    k = 9
    prof = np.convolve(np.r_[prof[-k:], prof, prof[:k]], np.ones(k) / k, "same")[k:-k]
    gap = int(0.07 * px_m)
    lo = np.percentile(prof, 30)
    seams = [i for i in range(n) if prof[i] < lo and prof[i] == prof[np.arange(i - gap, i + gap) % n].min()]
    seams = sorted(set(seams))
    edge = max(2, int(0.006 * px_m))                     # leave the scan's own gap out of the strip
    out = []
    for a, b in zip(seams, seams[1:] + [seams[0] + n]):
        cols = np.arange(a + edge, b - edge) % n
        w_m = len(cols) / px_m
        if w_m < 0.06:
            continue
        parts = max(1, int(round(w_m / split_m))) if w_m > max_board_m else 1
        for c in np.array_split(cols, parts):
            out.append({"rgb": alb[:, c], "normal": nrm[:, c], "rough": rough[:, c], "ao": ao[:, c],
                        "height": hgt[:, c], "px_m": px_m, "src": meta["asset"]})
    return out, meta


def lay(pools, shares, tile_m, size, rng, width_m=(0.100, 0.130), tone=(0.88, 1.12), warm=0.04,
        lap_px_m=0.003, lap_dark=0.55, taper=0.004):
    """Fill a tile_m square (size px) with vertical boards, left to right (see the module doc)."""
    px_m = size / tile_m
    widths = []
    while sum(widths) < tile_m:
        widths.append(rng.uniform(*width_m))
    widths = np.array(widths) * tile_m / sum(widths)      # exactly fill the tile (each within a few % of its draw)
    xs = np.round(np.r_[0, np.cumsum(widths)] * px_m).astype(int)
    rgb = np.zeros((size, size, 3))
    nxy = np.zeros((size, size, 2))
    rough = np.zeros((size, size))
    ao = np.zeros((size, size))
    hgt = np.zeros((size, size))
    p = np.array(shares, float) / sum(shares)
    used = []
    for i in range(len(widths)):
        x0, x1 = xs[i], xs[i + 1]
        w = x1 - x0
        k = int(rng.choice(len(pools), p=p))
        b = pools[k][int(rng.integers(len(pools[k])))]
        used.append(b["src"])
        reps = max(1, int(round(tile_m / (b["rgb"].shape[0] / b["px_m"]))))   # the scan's height fills the tile
        hh = size // reps
        flip = bool(rng.random() < 0.5)
        roll = int(rng.integers(size))
        def fit(a):                                       # noqa: E306
            a = _resize(a, w, hh)
            a = np.concatenate([a] * reps, 0)[:size]
            if a.shape[0] < size:
                a = np.concatenate([a, a[: size - a.shape[0]]], 0)
            a = np.roll(a, roll, 0)
            return a[:, ::-1] if flip else a
        c = fit(b["rgb"])
        L = c @ W3
        c = c / max(float(L.mean()), 1e-6) * 0.5         # every board to one mean brightness first, then its own tone
        wv = rng.uniform(-warm, warm)
        c = c * float(rng.uniform(*tone)) * np.array([1 + wv, 1 + 0.3 * wv, 1 - wv])
        nn = fit(b["normal"]) * 2 - 1
        if flip:
            nn[..., 0] = -nn[..., 0]
        t = (np.arange(w) + 0.5) / w                      # feather-edge: thin edge (left) to thick edge (right)
        if flip:
            t = t[::-1]
        ramp = t * taper
        # the board's own slope across its face: d(height)/dx = taper / width, as a normal tilt (DX: x is -dh/dx)
        tilt = -(taper / (w / px_m))
        rgb[:, x0:x1] = c
        nxy[:, x0:x1] = nn[..., :2] + np.array([tilt, 0.0])
        rough[:, x0:x1] = fit(b["rough"])
        ao[:, x0:x1] = fit(b["ao"])
        hgt[:, x0:x1] = fit(b["height"]) * 0.6 + ramp[None, :] / taper * 0.4
    # the lap line: the thick edge of each board shades the next board's thin edge (3 mm), and a little AO there
    lp = max(1, int(round(lap_px_m * px_m)))
    for x in xs[1:-1]:
        for j in range(lp):
            f = lap_dark + (1 - lap_dark) * j / lp
            rgb[:, (x + j) % size] *= f
            ao[:, (x + j) % size] *= 0.6 + 0.4 * j / lp
            hgt[:, (x + j) % size] *= 0.5
    rgb[:, 0:lp] *= np.linspace(lap_dark, 1, lp)[None, :, None]
    z = np.ones((size, size))
    v = np.dstack([nxy, z])
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    return rgb, v * 0.5 + 0.5, np.clip(rough, 0, 1), np.clip(ao, 0, 1), np.clip(hgt, 0, 1), widths, used


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--tile-m", type=float, default=2.0)
    ap.add_argument("--size", type=int, default=2048)
    ap.add_argument("--src", action="append", required=True, help="folder:real_m:share")
    ap.add_argument("--seed", type=int, default=116)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    pools, shares, metas = [], [], []
    for s in a.src:
        f, real, share = s.rsplit(":", 2)
        bs, meta = boards_of(ROOT / f if not Path(f).is_absolute() else Path(f), float(real))
        print(f"{meta['asset']}: {len(bs)} boards, {np.mean([b['rgb'].shape[1] / b['px_m'] for b in bs]) * 1000:.0f} mm mean")
        pools.append(bs)
        shares.append(float(share))
        metas.append((meta, float(real)))
    rgb, nrm, rough, ao, hgt, widths, used = lay(pools, shares, a.tile_m, a.size, rng)
    out = ROOT / "assets/cc0" / a.name
    out.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out / "albedo.jpg", quality=90, subsampling=0)
    Image.fromarray((np.clip(nrm, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out / "normal.jpg", quality=90, subsampling=0)
    half = a.size // 2
    rah = np.dstack([_resize(c, half, half) for c in (rough, ao, hgt)])
    Image.fromarray((np.clip(rah, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out / "rah.jpg", quality=90, subsampling=0)
    names = [m["name"] for m, _ in metas]
    authors = sorted({x for m, _ in metas for x in m.get("authors", [])})
    rec = {"asset": a.name, "name": "Close-board fence (feather-edge boards laid from " + " and ".join(names) + ")",
           "source": metas[0][0]["source"], "authors": authors,
           "url": ", ".join(m["url"] for m, _ in metas), "licence": "CC0 1.0 (public domain dedication)",
           "fetched": str(datetime.date.today()), "real_m": a.tile_m, "tile_m": a.tile_m, "size": a.size,
           "sources": [{"asset": m["asset"], "name": m["name"], "url": m["url"], "authors": m.get("authors", []),
                        "licence": "CC0 1.0", "real_m": r, "boards_used": used.count(m["asset"])} for m, r in metas],
           "boards": len(widths), "board_mm": [round(float(widths.min()) * 1000), round(float(widths.max()) * 1000)],
           "edges_m": [round(float(x), 4) for x in np.r_[0, np.cumsum(widths)]],
           "maps": {"albedo": "albedo.jpg", "normal_dx": "normal.jpg", "rough_ao_height": "rah.jpg"},
           "stored": "albedo and normal full size; rah half size",
           "processed": f"boards cut between the scans' seams, laid vertically at 100-130 mm (seed {a.seed}), each "
                        "rolled, mirrored, toned and warmed on its own; lap line and feather-edge taper added; "
                        "tools/board_tile.py"}
    (out / "source.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    mb = sum(p.stat().st_size for p in out.iterdir()) / 2 ** 20
    print(f"{a.name}: {len(widths)} boards {widths.min() * 1000:.0f}-{widths.max() * 1000:.0f} mm over {a.tile_m} m, "
          f"{mb:.1f} MB -> {out}")


if __name__ == "__main__":
    sys.exit(main())
