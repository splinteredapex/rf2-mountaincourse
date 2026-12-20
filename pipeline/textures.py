"""Texture set for rFactor 2: DDS maps per material and materials.json for the GMT export.

    python pipeline/textures.py lap [--config course.yaml] [--photo] [--only tarmac,verge] [--preview] [--no-cc0]
        -> build/lap/textures/*.dds, build/lap/textures/materials.json, build/lap/textures/textures_preview.png
    --config: the course config build_track.py used for the section (default config/course.yaml): the textures go
        into <its workdir>/build/<section>/textures, beside that section's OBJs, never into another build.
    --only a,b: only the DDS files whose name contains one of these parts are written, and only the materials that can
        write such a file (their name, maps_of or detail in the file name) are made; every other material keeps its
        entry in the existing materials.json and its IBL JSON (T-031 hazard, 18 Dec: `--only` still made every
        material, a near-full texture build). Files a material writes under other names (shared atlases such as
        s_leaf) need the material's own name in --only.
    python pipeline/textures.py fetch [--only tarmac,...]
        -> private/photo_textures/<detail>/ (CC0 photos from Poly Haven / ambientCG; run on the PC)

Settings, per-material choices and colours are in config/materials.yaml. Generators are in
pipeline/texgen.py. Materials are read from the build's .mtl files, so every material the build
writes gets an entry (unknown ones take `default`).

Output files (DXT1 with a full mip chain; normal maps in the DirectX convention, green down):
    d_<detail>.dds    grain, shared by every material that uses it     (sBase1 / two-stage detail)
    n_<detail>.dds    normal map of the grain                          (sBump)
    b_<material>.dds  macro colour of a two-stage material             (sBase)
    s_<material>.dds  specular map                                     (sSpec)
    c_<material>.dds  colour of a one-stage (bump) material, grain baked in
    flat_spec.dds, flat_nm.dds, white.dds   neutral fillers (every shader slot must hold a file)
"""
import argparse
import csv
import io
import json
import struct
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import texgen  # noqa: E402
import wear  # noqa: E402
import materials_json  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
COURSE_CFG = [ROOT / "config/course.yaml"]   # the course config of the section being textured (--config; build())
PHOTO = ROOT / "private/photo_textures"
PHOTO_DIRS = [PHOTO, ROOT / "work/look/photo_textures"]   # the fetch target, then sets fetched by a worktree (work/ is shared)
SHADERS = {"two_stage": "L2BUMPSPECMAPT0XT1", "bump": "L2BUMPSPECMAPT0", "plain": "L2DIFFUSET0", "atlas": "L2DIFFUSET0"}


# ----------------------------------------------------------------------------- DDS
def _dxt1_blocks(img: Image.Image, fmt="DXT1") -> bytes:
    w, h = img.size
    if w < 4 or h < 4:
        img = img.resize((max(4, w), max(4, h)), Image.NEAREST)
    b = io.BytesIO()
    img.convert("RGB" if fmt == "DXT1" else "RGBA").save(b, "DDS", pixel_format=fmt)
    data = b.getvalue()[128:]
    return data[:max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * (8 if fmt == "DXT1" else 16)]


ALPHA_REF = 191   # the alpha-test threshold Studio 397's own cut-outs use


def _keep_coverage(alpha, target):
    """Scale a mip's alpha so the share of texels passing ALPHA_REF matches the full-size map, so
    cut-out leaves neither thin out nor fill in with distance (what texconv -keepcoverage does)."""
    lo, hi = 0.0, 8.0
    for _ in range(24):
        mid = (lo + hi) / 2
        if (np.clip(alpha * mid, 0, 1) >= ALPHA_REF / 255).mean() < target:
            lo = mid
        else:
            hi = mid
    return np.clip(alpha * hi, 0, 1)


# Block-compressed (BC1/BC3) maps need a top level whose width and height are multiples of 4: Direct3D 11 refuses to
# create one that is not (pre-flight 15 Dec: 0.31.0-0.33.0's c_ad_banner_print.dds was 2048 x 410, the only one, never
# loaded in the game). True: such a map is resampled to the next multiple of 4 (UVs are normalised, so nothing moves);
# config/materials.yaml settings.bc_multiple_of_4: false = as 0.32.0.
BC_FIT4 = True
# Fit to the next power of two instead (0.29.0, the last build seen in the game, had no map that was not a power of two in
# each side, so the game's loader is untested with one; settings.bc_pow2: false = the next multiple of 4).
BC_POW2 = True


def _fit4(a: np.ndarray) -> np.ndarray:
    """(H, W, C) floats resampled to the next multiple of 4 in each dimension (unchanged when already one)."""
    h, w = a.shape[:2]
    if BC_POW2:
        H, W = max(4, 1 << (h - 1).bit_length()), max(4, 1 << (w - 1).bit_length())
    else:
        H, W = max(4, -(-h // 4) * 4), max(4, -(-w // 4) * 4)
    if (H, W) == (h, w):
        return a
    return np.dstack([np.asarray(Image.fromarray(a[..., c].astype(np.float32), "F").resize((W, H), Image.BILINEAR))
                      for c in range(a.shape[2])])


def write_dds(path: Path, rgb: np.ndarray, normal=False, coverage=True, srgb=False):
    """(H, W, 3) floats 0..1 -> DXT1 DDS with every mip level; (H, W, 4) -> DXT5 with the alpha's
    alpha-test coverage kept down the mip chain. srgb: the same blocks under a DX10 header marked
    BC1/BC3 UNORM_SRGB (DXGI 72/78), as stock marks its colour maps (review-v16a 2.1 a). A top level that is not a
    multiple of 4 is resampled to one (BC_FIT4)."""
    if BC_FIT4:
        rgb = _fit4(np.asarray(rgb, float))
    a = np.clip(rgb, 0, 1)
    ch = a.shape[2]
    fmt = "DXT1" if ch == 3 else "DXT5"
    cover = (a[..., 3] >= ALPHA_REF / 255).mean() if ch == 4 and coverage else None
    levels = []
    while True:
        levels.append(a)
        h, w = a.shape[:2]
        if h == 1 and w == 1:
            break
        h2, w2 = max(1, h // 2), max(1, w // 2)
        a = a[:h2 * (h // h2), :w2 * (w // w2)].reshape(h2, h // h2, w2, w // w2, ch).mean(axis=(1, 3))
        if cover is not None and h2 * w2 >= 16:
            a[..., 3] = _keep_coverage(a[..., 3], cover)
        if normal:   # keep unit length down the chain
            v = a * 2 - 1
            v /= np.linalg.norm(v, axis=2, keepdims=True) + 1e-9
            a = v * 0.5 + 0.5
    blobs = [_dxt1_blocks(Image.fromarray((lv * 255 + 0.5).astype(np.uint8)), fmt) for lv in levels]
    h, w = rgb.shape[:2]
    hdr = struct.pack("<4sIIIIIII44x", b"DDS ", 124, 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x80000,
                      h, w, len(blobs[0]), 0, len(blobs))
    pf = struct.pack("<II4sIIIII", 32, 0x4, b"DX10" if srgb else fmt.encode(), 0, 0, 0, 0, 0)
    caps = struct.pack("<IIIII", 0x1000 | 0x8 | 0x400000, 0, 0, 0, 0)
    dx10 = struct.pack("<IIIII", 72 if fmt == "DXT1" else 78, 3, 0, 1, 0) if srgb else b""   # format, TEXTURE2D, flags, array 1
    with path.open("wb") as f:
        f.write(hdr + pf + caps + dx10 + b"".join(blobs))
    return path.stat().st_size


def _bc4_blocks(ch):
    """One channel (H, W) uint8 -> BC4 UNORM blocks: per 4x4 block its max and min as the two end points (max
    first: the eight-value mode) and a 3-bit index per texel to the nearest of the eight values."""
    h, w = ch.shape
    H, W = max(4, (h + 3) // 4 * 4), max(4, (w + 3) // 4 * 4)
    if (H, W) != (h, w):
        ch = np.pad(ch, ((0, H - h), (0, W - w)), mode="edge")
    b = ch.reshape(H // 4, 4, W // 4, 4).transpose(0, 2, 1, 3).reshape(-1, 16).astype(np.int32)
    r0, r1 = b.max(1), b.min(1)
    span = np.maximum(r0 - r1, 1)
    pos = np.clip(np.rint((r0[:, None] - b) * 7.0 / span[:, None]), 0, 7).astype(np.int64)   # 0 at r0 .. 7 at r1
    idx = np.where(pos == 0, 0, np.where(pos == 7, 1, pos + 1))
    idx = np.where((r0 == r1)[:, None], 0, idx)
    bits = (idx << (3 * np.arange(16, dtype=np.int64))[None, :]).sum(1)
    out = np.zeros((len(b), 8), np.uint8)
    out[:, 0], out[:, 1] = r0, r1
    for k in range(6):
        out[:, 2 + k] = (bits >> (8 * k)) & 0xFF
    return out


def write_bc5(path: Path, nm: np.ndarray):
    """Tangent-space normal map (H, W, 3) 0..1 -> BC5 UNORM (DXGI 83, DX10 header): X and Y only, at one byte a
    texel each (stock stores its IBL _NM maps so; the shader rebuilds Z). Unit length kept down the mips."""
    a = np.clip(np.asarray(nm, float)[..., :3], 0, 1)
    levels = []
    while True:
        levels.append(a)
        h, w = a.shape[:2]
        if h == 1 and w == 1:
            break
        h2, w2 = max(1, h // 2), max(1, w // 2)
        a = a[:h2 * (h // h2), :w2 * (w // w2)].reshape(h2, h // h2, w2, w // w2, 3).mean(axis=(1, 3))
        v = a * 2 - 1
        v /= np.linalg.norm(v, axis=2, keepdims=True) + 1e-9
        a = v * 0.5 + 0.5
    blobs = []
    for lv in levels:
        q = (lv * 255 + 0.5).astype(np.uint8)
        x, y = _bc4_blocks(q[..., 0]), _bc4_blocks(q[..., 1])
        blobs.append(np.concatenate([x, y], 1).tobytes())
    h, w = nm.shape[:2]
    hdr = struct.pack("<4sIIIIIII44x", b"DDS ", 124, 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x80000,
                      h, w, len(blobs[0]), 0, len(blobs))
    pf = struct.pack("<II4sIIIII", 32, 0x4, b"DX10", 0, 0, 0, 0, 0)
    caps = struct.pack("<IIIII", 0x1000 | 0x8 | 0x400000, 0, 0, 0, 0)
    dx10 = struct.pack("<IIIII", 83, 3, 0, 1, 0)   # BC5_UNORM, TEXTURE2D, flags, array 1
    with path.open("wb") as f:
        f.write(hdr + pf + caps + dx10 + b"".join(blobs))
    return path.stat().st_size


def normal_from_height(height, size_m, strength):
    """Tangent-space normal map from a periodic height field (metres), DirectX convention."""
    h, w = height.shape
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / (2 * size_m[0] / w)
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / (2 * size_m[1] / h)
    n = np.stack([-dx * strength, dy * strength, np.ones_like(height)], -1)   # image rows run down = +v down
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


# ----------------------------------------------------------------------------- colours
def srgb01(rgb255):
    return np.asarray(rgb255, float) / 255.0


def lum(rgb):
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def ground_tints():
    p = ROOT / "data/ground_tint.csv"
    if not p.exists():
        return {}
    return {r["class"]: [float(r["r"]), float(r["g"]), float(r["b"])] for r in csv.DictReader(p.open())}


def grade_green(rgb, G):
    """Greens toward the stock foliage and grass (Loch Drummond: saturation ~0.38, hue ~80 degrees;
    docs/pbr-materials.md): colours with a hue in G['band'] get saturation at most G['sat_max'] and
    their hue moved G['hue_pull'] of the way to G['hue'], keeping their luminance. sRGB 0..1."""
    import colorsys
    if not G:
        return rgb
    h, s_, v = colorsys.rgb_to_hsv(*np.clip(rgb, 0, 1))
    lo, hi = G.get("band", [55, 170])
    if not (lo <= h * 360 <= hi) or s_ <= 0:
        return rgb
    h2 = h + float(G.get("hue_pull", 0.6)) * (float(G.get("hue", 80)) / 360 - h)
    out = np.array(colorsys.hsv_to_rgb(h2, min(s_, float(G.get("sat_max", 0.40))), v))
    return np.clip(out * lum(rgb) / max(lum(out), 1e-6), 0, 1)


def paint_worn_on():
    """T-041: config/track.yaml markings.worn.enabled (worn road paint; false = the clean paint of 0.36.0)."""
    try:
        import yaml
        t = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8")) or {}
        return bool(((t.get("markings") or {}).get("worn") or {}).get("enabled", False))
    except (OSError, ValueError):
        return False


def target_colour(spec, tints, G=None):
    """Mean sRGB 0..1 the finished surface should have."""
    if spec.get("tint") and spec["tint"] in tints:
        t = np.array(tints[spec["tint"]]) * np.array(spec.get("tint_mul", [1.0, 1.0, 1.0]))   # e.g. less blue than the satellite
        t = t * (spec.get("lum", lum(t)) / lum(t)) / 255.0
    else:
        t = srgb01(spec.get("colour", [128, 128, 128]))
    return t if spec.get("grade") is False else grade_green(t, G)


# ----------------------------------------------------------------------------- photos (PC)
def photo_detail(name, d, shape):
    """Grain from a fetched CC0 photo set, as texgen would return it, or None."""
    if not d.get("photo") and not d.get("photo_from"):   # no photo listed (or taken off the list): procedural grain
        return None, None
    sub = d.get("photo_from", name)               # photo_from: borrow another detail's set (verge <- pasture)
    want = [c.split(":", 1)[1] for c in d.get("photo", []) if ":" in c] if not d.get("photo_from") else []
    best = None                                   # the folder holding the first-listed asset wins; else any fetched set
    for folder in PHOTO_DIRS:
        alb = next(iter(sorted((folder / sub).glob("albedo.*"))), None) if (folder / sub).exists() else None
        if alb is None:
            continue
        meta = json.loads((folder / sub / "source.json").read_text()) if (folder / sub / "source.json").exists() else {}
        rank = want.index(meta.get("asset")) if meta.get("asset") in want else len(want)
        if best is None or rank < best[0]:
            best = (rank, folder / sub, alb, meta)
    if best is None:
        return None, None
    _, folder, alb, meta = best
    if want and meta.get("asset") != want[0]:
        print(f"  photo {name}: using {meta.get('asset')}, not the first choice {want[0]} (run: python pipeline/textures.py fetch --only {name})")
    im = np.asarray(Image.open(alb).convert("RGB").resize(shape[::-1], Image.LANCZOS), float) / 255
    out = {"rgb": texgen.norm_rgb(im)}
    nrm = next(iter(sorted(folder.glob("normal_dx.*"))), None)
    if nrm is not None:
        out["normal"] = np.asarray(Image.open(nrm).convert("RGB").resize(shape[::-1], Image.LANCZOS), float) / 255
    rgh = next(iter(sorted(folder.glob("rough.*"))), None)
    out["rough"] = (np.asarray(Image.open(rgh).convert("L").resize(shape[::-1], Image.LANCZOS), float) / 255
                    if rgh is not None else np.full(shape, 0.8))
    out["height"] = np.zeros(shape)
    tile = d.get("photo_tile_m") or meta.get("tile_m")
    if tile:   # snap to a divisor of 64 m so object UV shifts stay seamless
        tile = min((1, 2, 4, 8, 16), key=lambda t: abs(np.log(t / tile)))
    return out, tile


# ----------------------------------------------------------------------------- CC0 scanned sets (committed)
CC0 = ROOT / "assets/cc0"
PROTECTED_DETAILS = ("tarmac", "paint")   # the road and its paint stay as the driver rates them (CLAUDE.md)


def _cc0_img(path: Path, n, mode="RGB"):
    im = Image.open(path).convert(mode)
    if im.size != (n, n):
        im = im.resize((n, n), Image.LANCZOS)
    return np.asarray(im, float) / 255


def _retile(maps, k, rng, blobs=0.35, sharp=4.0, copies=4):
    """Anti-tiling for stochastic scans (grass, moor, render): a k x k mosaic of the (seamless) scan, blended from
    `copies` randomly shifted mosaics under smooth periodic weights so no patch repeats within the new k x tile.
    Variance-preserving blend (out = mean + sum w_i (x_i - mean) / sqrt(sum w_i^2)), so the grain keeps its
    contrast instead of greying out where copies overlap. maps: {key: (n, n[, c]) array}; normals blend their xy
    and are renormalised. blobs: weight feature size as a share of the original tile."""
    n = next(iter(maps.values())).shape[0]
    N = n * k
    shifts = [(int(rng.integers(N)), int(rng.integers(N))) for _ in range(copies)]
    w = np.stack([np.exp(sharp * texgen.noise((N, N), (k, k), rng, f_hi=1.0 / blobs)) for _ in range(copies)])
    w /= w.sum(0, keepdims=True)
    norm = np.sqrt((w ** 2).sum(0)) + 1e-6
    out = {}
    for key, a in maps.items():
        big = np.tile(a, (k, k, 1) if a.ndim == 3 else (k, k))
        if key == "normal":
            big = big * 2 - 1
        mu = big.reshape(-1, *big.shape[2:]).mean(0)
        acc = np.zeros_like(big)
        for (dy, dx), wi in zip(shifts, w):
            acc += (wi[..., None] if big.ndim == 3 else wi) * (np.roll(big, (dy, dx), (0, 1)) - mu)
        r = mu + acc / (norm[..., None] if big.ndim == 3 else norm)
        if key == "normal":
            r[..., 2] = np.maximum(r[..., 2], 0.2)
            r /= np.linalg.norm(r, axis=2, keepdims=True) + 1e-9
            r = r * 0.5 + 0.5
        out[key] = r
    return out


def _mask(N, tile, scale_m, share, soft, rng):
    """Periodic blotch mask 0..1 over one tile: `share` of it set, blotches about `scale_m` across, edges `soft`."""
    f = texgen.noise((N, N), (tile, tile), rng, f_hi=1.0 / max(scale_m, 1e-3))
    t = np.quantile(f, 1 - share)
    return np.clip((f - t) / (max(soft, 1e-3) * f.std()) + 0.5, 0, 1)


def _cc0_mix(maps, tile, m, rng):
    """Blend a second scan into the first in blotches (`mix: {set, share, scale_m, soft}`): e.g. stone showing through
    the turf of a sod bank. The second scan is repeated to the first's tile (its tile must divide it)."""
    folder = CC0 / m["set"]
    meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
    N = maps["rgb"].shape[0]
    reps = max(1, int(round(tile / float(m.get("tile_m", meta["tile_m"])))))
    n2 = N // reps
    other = {"rgb": _cc0_img(folder / "albedo.jpg", n2), "normal": _cc0_img(folder / "normal.jpg", n2)}
    rah = _cc0_img(folder / "rah.jpg", n2)
    other.update(rough=rah[..., 0], ao=rah[..., 1], height=rah[..., 2])
    w = _mask(N, tile, float(m.get("scale_m", 1.0)), float(m.get("share", 0.2)), float(m.get("soft", 0.3)), rng)
    out = {}
    for key, a in maps.items():
        b = np.tile(other[key], (reps, reps, 1) if a.ndim == 3 else (reps, reps))
        if key == "rgb":   # the second scan at its own brightness relative to the first (stone paler than turf)
            b = b * float(m.get("brightness", 1.0))
        ww = w[..., None] if a.ndim == 3 else w
        r = a * (1 - ww) + b * ww
        if key == "normal":
            v = r * 2 - 1
            r = v / (np.linalg.norm(v, axis=2, keepdims=True) + 1e-9) * 0.5 + 0.5
        out[key] = r
    return out


def _cc0_moss(rgb, maps, tile, p, rng):
    """Moss, ivy and dark earth over a scanned rock face, IN COLOUR (`moss: {share, scale_m, ledge, ivy, ivy_m,
    earth, rock, moss, ivy_c, earth_c}`; rock-bank face, 0.36): the films' Laurel Bank and Glen Helen banks are rock
    grown over with moss in cushions and sheets (thickest on the ledges and in the hollows' lips, `ledge`: how much the
    scan's height steers it), ivy in dark leafy patches and dark earth in the joints. `rgb` is the scan's brightness
    grain (mean 1); each cover multiplies it by its own colour (multipliers around grey, `rock` for bare stone), and the
    result is normalised per channel by the caller, so the material's `colour` sets the mean and these set the hues
    against each other. Returns (rgb, cover weight 0..1, ivy weight) for the roughness and height. SEEN (2022 car film
    837.4 s and 2023 283 s, Laurel Bank): grey rock, yellow-green moss, dark ivy, brown earth. ESTIMATED: shares, sizes."""
    N = rgb.shape[0]
    col = lambda k, d: np.array(p.get(k, d), float)          # noqa: E731
    rock_c, moss_c, ivy_c, earth_c = col("rock", [1.10, 1.06, 1.00]), col("moss", [0.80, 1.02, 0.46]), \
        col("ivy_c", [0.42, 0.58, 0.30]), col("earth_c", [0.62, 0.50, 0.38])
    hgt = maps["height"]
    hz = (hgt - hgt.mean()) / max(float(hgt.std()), 1e-6)
    sc = max(float(p.get("scale_m", 0.35)), 1e-3)
    # patches: a broad field (where the face is grown over) broken up at a fifth of its size and steered by the rock's
    # relief (`ledge`: moss holds on the ledges and lips, the steep faces between stay bare)
    f = texgen.noise((N, N), (tile, tile), rng, f_hi=1.0 / sc) + \
        0.55 * texgen.noise((N, N), (tile, tile), rng, f_lo=1.0 / sc, f_hi=5.0 / sc, beta=1.2) + \
        float(p.get("ledge", 0.6)) * hz + 0.35 * texgen.noise((N, N), (tile, tile), rng, f_lo=4.0, f_hi=30.0, beta=1.0)
    t = np.quantile(f, 1 - float(p.get("share", 0.55)))
    w = np.clip((f - t) / (0.25 * f.std()) + 0.5, 0, 1)                      # moss cushions, soft-edged
    # the moss's own surface: cushions 1-4 cm with shaded gaps, and its colour drifting from yellow-green to dark olive
    cush = texgen.noise((N, N), (tile, tile), rng, f_lo=25.0, f_hi=100.0, beta=0.6)
    cush = np.clip(0.80 + 0.20 * cush - 0.18 * np.clip(-cush - 0.8, 0, 2), 0.4, 1.3)
    drift = np.clip(texgen.noise((N, N), (tile, tile), rng, f_lo=0.5, f_hi=6.0, beta=1.5) * 0.5 + 0.5, 0, 1)[..., None]
    moss_dark = col("moss_dark", [0.62, 0.74, 0.42])
    mc = moss_c[None, None, :] * (1 - drift) + moss_dark[None, None, :] * drift
    under = rgb ** float(p.get("rock_show", 0.5))                            # the rock's form still shows under the moss
    out = rgb * rock_c[None, None, :] * (1 - w[..., None]) + mc * (cush * 0.6 + 0.4)[..., None] * under * w[..., None]
    ivy_w = np.zeros((N, N))
    if float(p.get("ivy", 0.0)) > 0:
        # ivy in leafy patches: blotches `ivy_m` across, filled with 4-7 cm leaves (texgen.ellipses), dark and glossy
        blot = _mask(N, tile, float(p.get("ivy_m", 0.6)), float(p["ivy"]), 0.25, rng)
        blot = blot * np.clip(0.5 + 0.8 * texgen.noise((N, N), (tile, tile), rng, f_lo=2.0 / float(p.get("ivy_m", 0.6)),
                                                       f_hi=8.0 / float(p.get("ivy_m", 0.6)), beta=1.0), 0, 1)
        lv_rgb, lv_h, lv_cov = texgen.ellipses((N, N), (tile, tile), int(tile * tile * float(p.get("ivy_leaves_m2", 1000))), rng, (0.02, 0.035), 1.15,
                                               [ivy_c, ivy_c * 1.25, ivy_c * 0.8], [1.0, 0.5, 0.7])
        ivy_w = np.clip(blot * (0.35 + 0.65 * lv_cov), 0, 1)
        leaf = np.where(lv_cov[..., None] > 0, lv_rgb * (0.75 + 0.35 * np.clip(lv_h % 1.0, 0, 1))[..., None], ivy_c * 0.45)
        out = out * (1 - ivy_w[..., None]) + leaf * ivy_w[..., None]
    if float(p.get("earth", 0.0)) > 0:
        # dark earth and leaf litter in the joints and low hollows (the scan's lowest share)
        ew = np.clip((np.quantile(hz, float(p["earth"])) - hz) / 0.4 + 0.5, 0, 1) * (1 - w)
        out = out * (1 - ew[..., None]) + rgb * earth_c[None, None, :] * ew[..., None]
    return np.clip(out, 0.02, None), w, ivy_w


def _cc0_paint(rgb, tile, p, rng):
    """Whitewash over a scanned wall (`paint: {cover, flake, scale_m, stone}`): the paint hides `cover` of the stone's
    own tone (its relief and joints stay: normal map and baked AO), and in `flake` of the wall the paint is gone and the
    stone shows at `stone` x the paint's brightness. Brightness only, like every grain."""
    cover = float(p.get("cover", 0.85))
    out = 1 + (1 - cover) * (rgb - 1)
    if float(p.get("flake", 0)) > 0:
        w = _mask(rgb.shape[0], tile, float(p.get("scale_m", 0.4)), float(p["flake"]), 0.15, rng)[..., None]
        out = out * (1 - w) + rgb * float(p.get("stone", 0.45)) * w
    return texgen.norm_rgb(np.clip(out, 0.02, None))


def _cc0_pair(maps, tile, p, rng):
    """Wall variety (texture budget tier 2, `pair: {set, seam_m, height_k}`): a 2 x 2 tile of two scans of the same
    tile size, [A B / B A], so a long wall repeats every 2 tiles instead of every tile. Both scans run seamless under
    the whole tile; a periodic checkerboard, softened over `seam_m` and pushed by the scans' heights (the higher stone
    wins, so the join follows stone edges instead of a straight line), picks which shows. Each scan is first brought
    to the same mean brightness and contrast, so the blocks do not read as patches of different tone."""
    folder = CC0 / p["set"]
    meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
    assert abs(float(meta["tile_m"]) - tile) < 1e-6, f"pair {p['set']}: tile {meta['tile_m']} m, wanted {tile} m"
    n = maps["rgb"].shape[0]
    rah = _cc0_img(folder / "rah.jpg", n)
    other = {"rgb": _cc0_img(folder / "albedo.jpg", n), "normal": _cc0_img(folder / "normal.jpg", n),
             "rough": rah[..., 0], "ao": rah[..., 1], "height": rah[..., 2]}
    W = np.array([0.2126, 0.7152, 0.0722])
    for m_ in (maps, other):                    # same mean and contrast of brightness in both scans
        L = m_["rgb"] @ W
        m_["rgb"] = 1 + (m_["rgb"] / L.mean() - 1) * (0.18 / max(float((L / L.mean()).std()), 1e-6))
        m_["height"] = (m_["height"] - m_["height"].mean()) / max(float(m_["height"].std()), 1e-6)
    N = 2 * n
    x = (np.arange(N) + 0.5) / N
    # periodic checkerboard of the two scans, soft over seam_m (sin crosses 0 at each block edge)
    s = np.sin(2 * np.pi * x)
    c = s[None, :] * s[:, None]                 # > 0 on the A blocks (top-left, bottom-right), < 0 on the B blocks
    soft = float(p.get("seam_m", 0.3)) / (2 * tile) * np.pi * 2
    hk = float(p.get("height_k", 0.6))
    out = {}
    hA = np.tile(maps["height"], (2, 2)).astype(np.float32)
    hB = np.tile(other["height"], (2, 2)).astype(np.float32)
    w = np.clip(0.5 + c / max(soft, 1e-3) * 0.5 + (hA - hB) * hk * 0.25, 0, 1).astype(np.float32)   # weight of A
    for key in maps:
        a, b = maps[key], other[key]
        reps = (2, 2, 1) if a.ndim == 3 else (2, 2)
        A, B = np.tile(a, reps).astype(np.float32), np.tile(b, reps).astype(np.float32)
        ww = w[..., None] if a.ndim == 3 else w
        r = A * ww + B * (1 - ww)
        if key == "normal":
            v = r * 2 - 1
            v[..., 2] = np.maximum(v[..., 2], 0.2)
            r = v / (np.linalg.norm(v, axis=2, keepdims=True) + 1e-9) * 0.5 + 0.5
        out[key] = r
    return out


def cc0_detail(dname, C, n):
    """Grain for detail `dname` from a committed CC0 scan (assets/cc0/<set>, made by tools/cc0_import.py), as
    texgen would return it, plus its tile in metres and its ambient occlusion; or (None, None, None) when the detail
    has no `cc0.details` entry, the entry or the block is switched off, or the files are missing (then the photo
    grain or the generator is used, as before). Entry keys (config/materials.yaml `cc0`):
      set       folder under assets/cc0
      size      texels a side in the build (default the detail's `size`; x `retile`)
      tile_m    metres a tile covers (default the set's own, from source.json)
      chroma    share of the scan's own colour variation kept around the material's colour (1 = all, 0 = brightness
                only, the default cc0.chroma: two-stage colour belongs to the macro and vertex colour)
      contrast  scale of the grain's deviation from its mean (1 = as scanned)
      even_m    take out tone variation coarser than this (metres): the scan's own shading blotches, which repeat
      normal    normal-map strength (1 = as scanned)
      ao_keep   share of the scan's AO depth kept at all, baked and IBL alike (T-113; default 1 = as scanned)
      ao_bake   share of the scan's AO multiplied into the grain (the legacy shader has no AO slot); the rest goes
                to the IBL AO/specular map. Default cc0.ao_bake.
      retile    k: a k x k larger tile, blended from shifted copies (_retile); stochastic scans only, never walls
      mix       {set, share, scale_m, soft, brightness}: a second scan in blotches (_cc0_mix: stone through turf)
      paint     {cover, flake, scale_m, stone}: whitewash over the scan (_cc0_paint: whitewashed rubble)
      pair      {set, seam_m, height_k}: a 2 x 2 tile of this scan and a second one (_cc0_pair: wall variety)
      moss      {share, scale_m, ledge, ivy, ivy_m, earth, flatten, rock, moss, ivy_c, earth_c}: moss, ivy and earth
                over a rock scan, in colour (_cc0_moss: the rock-bank face, 0.36)
    The colour map is normalised to mean 1 per channel, so every material still shows its own `colour`/`tint` (the
    film-calibrated colours stay in charge); the scan brings structure, grain, relief, roughness and AO."""
    e = ((C or {}).get("details") or {}).get(dname)
    if not (C or {}).get("enabled", False) or not e or not e.get("enabled", True):
        return None, None, None
    folder = CC0 / e["set"]
    if not (folder / "albedo.jpg").exists():
        print(f"  cc0 {dname}: assets/cc0/{e['set']} missing; generator or photo grain instead")
        return None, None, None
    meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
    k = int(e.get("retile", 1))
    n = int(e.get("size", n)) // k // (2 if e.get("pair") else 1)
    tile = float(e.get("tile_m", meta["tile_m"]))
    alb = _cc0_img(folder / "albedo.jpg", n)
    nm = _cc0_img(folder / "normal.jpg", n)
    rah = _cc0_img(folder / "rah.jpg", n)
    maps = {"rgb": alb, "normal": nm, "rough": rah[..., 0], "ao": rah[..., 1], "height": rah[..., 2]}
    if k > 1:
        maps = _retile(maps, k, np.random.default_rng(sum(map(ord, dname)) * 31337))
        tile *= k
    if e.get("pair"):
        maps = _cc0_pair(maps, tile, e["pair"], np.random.default_rng(sum(map(ord, dname)) * 4421))
        tile *= 2
    if e.get("mix"):
        maps = _cc0_mix(maps, tile, e["mix"], np.random.default_rng(sum(map(ord, dname)) * 7907))
    W = np.array([0.2126, 0.7152, 0.0722])
    rgb = texgen.norm_rgb(maps["rgb"])
    if e.get("even_m"):
        L = rgb @ W
        low = texgen.blur(L, float(e["even_m"]) / tile * rgb.shape[0])
        rgb = texgen.norm_rgb(rgb / np.clip(low / low.mean(), 0.5, 2.0)[..., None])
    L = (rgb @ W)[..., None]
    rgb = L + float(e.get("chroma", C.get("chroma", 0.0))) * (rgb - L)
    rgb = 1 + float(e.get("contrast", 1.0)) * (rgb - 1)
    if e.get("paint"):
        rgb = _cc0_paint(rgb, tile, e["paint"], np.random.default_rng(sum(map(ord, dname)) * 6151))
    if e.get("moss"):
        # rock-bank face (0.36): moss, ivy and earth over the rock, in colour (the only cc0 grain that keeps hue: the
        # covers' colours against the bare rock's); the moss cushions flatten the scan's relief and are matt
        rgb, mw_, iw_ = _cc0_moss(rgb, maps, tile, e["moss"], np.random.default_rng(sum(map(ord, dname)) * 5413))
        flat_ = float(e["moss"].get("flatten", 0.6)) * np.clip(mw_ + iw_, 0, 1)[..., None]
        v_ = (maps["normal"] * (1 - flat_) + np.array([0.5, 0.5, 1.0]) * flat_) * 2 - 1
        maps["normal"] = v_ / (np.linalg.norm(v_, axis=2, keepdims=True) + 1e-9) * 0.5 + 0.5
        maps["rough"] = np.clip(maps["rough"] * (1 - 0.5 * mw_) + 0.95 * 0.5 * mw_, 0, 1)
        maps["ao"] = maps["ao"] * (1 - 0.5 * mw_) + 0.5 * mw_ * np.clip(maps["ao"] + 0.2, 0, 1)
    ao = np.clip(maps["ao"], 0.05, 1)
    if "ao_keep" in e:   # T-113: keep this share of the scan's occlusion depth (1 = as scanned; the pits of a white wall)
        ao = 1 - float(e["ao_keep"]) * (1 - ao)
    bake = float(e.get("ao_bake", C.get("ao_bake", 0.5)))
    rgb = texgen.norm_rgb(np.clip(rgb, 0.02, None) * (ao ** bake)[..., None])
    v = maps["normal"] * 2 - 1
    s = float(e.get("normal", 1.0))
    if s != 1.0:
        v[..., :2] *= s
        v /= np.linalg.norm(v, axis=2, keepdims=True) + 1e-9
    g = {"rgb": rgb, "normal": v * 0.5 + 0.5, "rough": np.clip(maps["rough"], 0, 1),
         "height": maps["height"] - maps["height"].mean()}
    assert 64 % tile == 0 or tile in (0.5, 1, 2, 4, 8, 16, 32, 64), f"cc0 {dname}: tile {tile} m must divide 64 m"
    return g, tile, ao ** (1 - bake)


# ----------------------------------------------------------------------------- T-113 round 2: photographic leaf fill
def _blur_masked(a, cov, sigma):
    """Normalised gaussian blur of a (H, W[, C]) over the covered texels only (cov 0..1): the masses' own colour and
    light carried a little past their edge, never the clear texels' colour."""
    w = texgen.blur(cov, sigma)
    num = texgen.blur(a * (cov[..., None] if a.ndim == 3 else cov), sigma)
    return num / np.clip(w, 1e-4, None)[..., None] if a.ndim == 3 else num / np.clip(w, 1e-4, None)


def photo_fill(rgba, e, seed=0):
    """Leaf-scale light and shade of a CC0 photo under a drawn leaf texture's masses (T-113 round 2, config/materials.yaml
    settings.photo_fill.<atlas>): out = the drawing blurred over `keep_px` (its masses, their lit tops and dark hearts, its
    colour) x the photo's own detail finer than that (each leaf's light and the dark gaps between leaves: the photo
    divided by its blur over keep_px), the photo tile scaled by `scale` and tiled over the atlas, on green texels only
    (limbs, stems and bark keep their drawing). Alpha untouched, so the
    cards' outlines, the trims (data/atlas_trim.json) and the leaf overdraw stay exactly as drawn. Keys: set (assets/cc0
    folder), scale (the photo tile is resized by it: leaf size in the atlas / in the photo), keep_px (texels), strength
    (exponent on the photo's detail), chroma (share of the photo's own hue variation kept), block_px (atlas cell, done one
    at a time), green_min (green over red and blue for a full leaf texel), replace (round 3: the share of the drawing's
    own detail finer than keep_px that the photo's replaces; 1, the default, all of it; below 1 the drawn sub-clumps stay
    and the photo's leaves are laid under them), cells (round 3: only these block_px cells, row-major; the broadleaf
    bushes of veg_shrubs, not its gorse, fern or grass). Returns a new RGBA array."""
    folder = CC0 / e["set"]
    im = Image.open(folder / "albedo.jpg").convert("RGB")
    k = float(e.get("scale", 1.0))
    n = max(16, int(round(im.size[0] * k)))
    P = np.asarray(im.resize((n, n), Image.LANCZOS), float) / 255.0
    H, W = rgba.shape[:2]
    rng = np.random.default_rng(seed)
    dy, dx = int(rng.integers(n)), int(rng.integers(n))
    P = np.take(np.take(P, (np.arange(H) + dy) % n, 0), (np.arange(W) + dx) % n, 1)
    keep = float(e.get("keep_px", 24))
    Wl = np.array([0.2126, 0.7152, 0.0722])
    Lp = P @ Wl
    hf = Lp / np.clip(texgen.blur(Lp, keep), 1e-4, None)
    hf = np.clip(hf, 0.05, 3.0) ** float(e.get("strength", 1.0))
    cp = P / np.clip(Lp, 1e-4, None)[..., None]
    cp = cp / np.clip(texgen.blur(cp, keep), 1e-4, None)
    cp = 1 + float(e.get("chroma", 0.3)) * (cp - 1)
    out = rgba.copy()
    B = int(float(e.get("block_px", 0))) or max(H, W)            # atlases: one cell at a time (cells are padded, alpha 0 between)
    only = e.get("cells")                                         # round 3: these cells only (row-major), or all
    for y0 in range(0, H, B):
        for x0 in range(0, W, B):
            if only is not None and (y0 // B) * ((W + B - 1) // B) + x0 // B not in only:
                continue
            sl = (slice(y0, y0 + B), slice(x0, x0 + B))
            a = rgba[sl]
            cov = (a[..., 3] > 0.02).astype(float)
            if not cov.any():
                continue
            lf = _blur_masked(a[..., :3], cov, keep)
            rep = float(e.get("replace", 1.0))   # T-113 round 3: share of the drawing's own fine detail replaced (1: all)
            base = lf if rep == 1.0 else a[..., :3] * (1 - rep) + lf * rep
            rgb = np.clip(base * hf[sl][..., None] * cp[sl], 0, 1)
            # leaves only: the drawn limbs, stems and bark (not green) keep their drawing
            d = a[..., :3]
            leaf = np.clip((d[..., 1] - np.maximum(d[..., 0], d[..., 2])) / float(e.get("green_min", 0.03)), 0, 1)[..., None]
            rgb = d + leaf * (rgb - d)
            out[sl][..., :3] = np.where(cov[..., None] > 0, rgb, lf)
    return out


def plant_fill(rgba, e, grid):
    """T-125 round 5 (config/materials.yaml settings.plant_fill.<atlas>): cells of a drawn plant atlas take their texture
    from a committed CC0 plant photo (assets/cc0/plants/<photo>/photo.jpg, as moor_photo_plants does for veg_moor),
    through plantphoto.fill_cell: the photo scaled to the drawn cell's mean colour (match colour) or luminance (lum),
    the drawn cell's broad shading multiplied in. ALPHA IS NEVER CHANGED (ragged edge off, the drawn alpha written
    back), so the outlines, the coverage and the overdraw stay exactly as drawn. keep_flowers: the drawn flower texels
    (yellow, white or pink: not green) keep their drawing. Keys: cells {row-major index: {photo, contrast, match, sat,
    keep_flowers, clip}}. Returns a new RGBA array."""
    import plantphoto
    out = rgba.copy()
    H = rgba.shape[0]
    n = H // int(grid)
    for idx, spec in (e.get("cells") or {}).items():
        spec = spec if isinstance(spec, dict) else {"photo": spec}
        f = plantphoto.PLANTS / spec["photo"] / "photo.jpg"
        if not f.exists():
            print(f"  plant fill: {spec['photo']} missing; cell {idx} stays drawn")
            continue
        i = int(idx)
        r, c = i // int(grid), i % int(grid)
        sl = (slice(r * n, (r + 1) * n), slice(c * n, (c + 1) * n))
        a = rgba[sl]
        ph = np.asarray(Image.open(f).convert("RGB").resize((n, n), Image.LANCZOS), float) / 255.0
        if spec.get("clip"):   # the photo's own highlights (a sunlit flower) held to clip x its median brightness: matched
            Lp = ph @ np.array([0.2126, 0.7152, 0.0722])          # to a green cell they turn into a lime glow
            ph = ph * np.minimum(1.0, float(spec["clip"]) * float(np.median(Lp)) / np.clip(Lp, 1e-4, None))[..., None]
        rgb, _ = plantphoto.fill_cell(a[..., :3], a[..., 3], ph, ragged=False, match=spec.get("match", "colour"),
                                      sat=float(spec.get("sat", 1.0)), contrast=float(spec.get("contrast", 1.0)))
        cov = a[..., 3] > 0.5
        if spec.get("keep_flowers"):
            d = a[..., :3]
            cov = cov & ((d[..., 1] - np.maximum(d[..., 0], d[..., 2])) > -0.02)
        out[sl][..., :3] = np.where(cov[..., None], rgb, a[..., :3])
    return out


# ----------------------------------------------------------------------------- build
def read_materials(build: Path):
    names = []
    for m in sorted(build.glob("*.mtl")):
        for line in m.read_text().splitlines():
            if line.startswith("newmtl "):
                n = line.split()[1]
                if n not in names:
                    names.append(n)
    return names


def is_lamp(name):
    return name.startswith("RDLT") or name.upper().startswith("PITLIGHT")


def pattern(name, rgb, size_m, opts=None):
    """Printed patterns on race-day kit (stripes, banner panels), over the grain."""
    h, w = rgb.shape[:2]
    x = (np.arange(w) + 0.5) / w * size_m[0]
    y = (np.arange(h) + 0.5) / h * size_m[1]
    if name == "stripes_red_white":   # 1 m blocks along the barrier
        red = (np.floor(x) % 2 == 0)[None, :].repeat(h, 0)
        col = np.where(red[..., None], [0.70, 0.10, 0.09], [0.86, 0.86, 0.84])
        return rgb / rgb.reshape(-1, 3).mean(0) * col
    if name == "wrap_diagonal":       # the Nook's white-wrapped block: grey diagonal wrap bands, a 1 m lattice (2023 1229.0 s)
        o_ = opts or {}
        bw = float(o_.get("band_m", 0.07))
        xx, yy = np.meshgrid(x, y)
        on = (np.abs((xx - yy) % 1.0 - 0.5) < bw / 2) | (np.abs((xx + yy) % 1.0 - 0.5) < bw / 2)
        col = np.where(on[..., None], [0.52, 0.53, 0.54], [0.86, 0.86, 0.84])
        return rgb / rgb.reshape(-1, 3).mean(0) * col
    if name == "chevron_right":       # the Nook's chevron block: one black chevron per 2 x 1 m panel on pale grey (2023 1229.0 s)
        xx, yy = np.meshgrid(x % 2.0, y % 1.0)
        # distance to the chevron's two arms, from (0.65, 0.12) to (1.30, 0.5) to (0.65, 0.88): symmetric in v, so a
        # flipped v reads the same; it points to +u
        def seg(ax, ay, bx, by):
            vx, vy = bx - ax, by - ay
            tt = np.clip(((xx - ax) * vx + (yy - ay) * vy) / (vx * vx + vy * vy), 0, 1)
            return np.hypot(xx - ax - tt * vx, yy - ay - tt * vy)
        on = np.minimum(seg(0.65, 0.12, 1.30, 0.5), seg(0.65, 0.88, 1.30, 0.5)) < 0.11
        col = np.where(on[..., None], [0.06, 0.06, 0.07], [0.80, 0.80, 0.78])
        return rgb / rgb.reshape(-1, 3).mean(0) * col
    if name == "mtn_white_wall":
        o_ = opts or {}
        return mtn_white_wall(rgb, size_m, band_lift=float(o_.get("band_lift_m", 0.0)),
                              band=tuple(float(v) for v in o_.get("band_m", (0.12, 0.12, 0.09))))
    if name == "banner":              # 4 m tile: two plain panels and one SPLINTERED APEX panel
        from PIL import ImageDraw, ImageFont
        img = Image.new("RGB", (w, h), (20, 40, 90))
        dr = ImageDraw.Draw(img)
        dr.rectangle([w // 2, 0, w, h], fill=(230, 230, 230))
        try:
            font = ImageFont.load_default(size=max(8, h // 26))
        except TypeError:
            font = ImageFont.load_default()
        for row in range(2):
            yy = int(h * (0.2 + 0.5 * row))
            dr.text((int(w * 0.05), yy), "SPLINTERED APEX", fill=(250, 200, 40), font=font)
            dr.text((int(w * 0.57), yy), "ISLE OF MAN", fill=(170, 20, 20), font=font)
        col = np.asarray(img, float) / 255
        return rgb / rgb.reshape(-1, 3).mean(0) * col
    return None


def _periodic_noise(shape, scale_px, rng):
    """Smooth noise that tiles both ways (an FFT-filtered random field), zero mean, unit spread."""
    h, w = shape
    f = np.fft.fft2(rng.normal(size=(h, w)))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    g = np.exp(-((fx * scale_px[0]) ** 2 + (fy * scale_px[1]) ** 2) * 2.0)
    n = np.real(np.fft.ifft2(f * g))
    return (n - n.mean()) / max(n.std(), 1e-9)


def _cap_px(a, px):
    """a (H, W) or (H, W, C) floats reduced by a whole factor (the mean of each k x k block, as the next mip level would
    be) until neither side is over px. px None or 0: a as it is."""
    px = int(px or 0)
    if px <= 0:
        return a
    k = 1
    while max(a.shape[0], a.shape[1]) // k > px and a.shape[0] % (2 * k) == 0 and a.shape[1] % (2 * k) == 0:
        k *= 2
    if k == 1:
        return a
    h, w = a.shape[0] // k, a.shape[1] // k
    return a.reshape(h, k, w, k, *a.shape[2:]).mean((1, 3))


def mtn_white_wall(rgb, size_m, v0=1.0, band_lift=0.0, band=(0.12, 0.12, 0.09)):
    """The Mountain's white culvert walls (pipeline/mountain_walls.py): u along the wall, v = height above the verge + v0
    (metres; tile size_m, 4 x 4 m: materials.yaml pattern_tile_m). Road face (v 0..2.2): earth below the verge, a road-spray foot, the black-yellow-black
    band from the verge up (black 0-0.10 m, yellow 0.10-0.22, black 0.22-0.31: ESTIMATED from the 2023 onboard at
    919.4 s, 2025 742 s and Street View 2010; the first renders' white foot and thin yellow read grey at speed), whitewash above with green-grey algae streaks hanging from the coping and chipped paint showing the
    grey stone. v 2.2 and up: weathered whitewash (back face, coping, end blocks). The stone grain (`rgb`) shows through
    as the rubble under the paint. band: the depths (m) of the lower black, the yellow and the upper black (materials.yaml
    band_m; the lower black also runs 0.02 m under the band's foot). SEEN: white, band colours and order. ESTIMATED:
    every height, the weathering."""
    h, w = rgb.shape[:2]
    rng = np.random.default_rng(1913)                 # fixed: the same wall every build
    y = (np.arange(h) + 0.5) / h * size_m[1]
    hv = (size_m[1] - y)[:, None].repeat(w, 1)        # v (metres) of each row: image row 0 is the top of the tile
    hg = hv - v0                                      # height above the verge on the road face
    lum = rgb.mean(-1) / rgb.mean()
    stone = np.clip(lum, 0.55, 1.4)
    px_m = w / size_m[0]
    n_big = _periodic_noise((h, w), (px_m * 0.6, px_m * 0.6), rng)
    n_mid = _periodic_noise((h, w), (px_m * 0.15, px_m * 0.15), rng)
    n_fine = _periodic_noise((h, w), (px_m * 0.03, px_m * 0.03), rng)
    n_vert = _periodic_noise((h, w), (px_m * 0.05, px_m * 1.2), rng)      # streaks: long down the face, thin across
    white = np.array([0.87, 0.87, 0.84])
    col = white[None, None, :] * (0.86 + 0.14 * stone[..., None]) * (1.0 + 0.025 * n_big[..., None])
    # mortar joints and hollows of the rubble hold dirt under the paint
    col *= (1.0 - 0.10 * np.clip(0.9 - stone, 0, 1)[..., None] * 3.0)
    face = hv < v0 + 1.2
    # chipped paint: grey stone showing in small patches
    chip = (n_mid + 0.6 * n_fine > 2.7)              # fewer than the first render (the film's faces read clean)
    grey = np.array([0.52, 0.51, 0.49])[None, None, :] * stone[..., None]
    col = np.where(chip[..., None], grey, col)
    # algae and dirt streaks from the coping down the road face (green-grey), and on the weathered region
    streak = np.clip(n_vert - 0.6, 0, None) * np.clip((hg - 0.25) / 0.6, 0, 1) * face
    streak += np.clip(n_vert - 1.0, 0, None) * 0.6 * ~face
    algae = np.array([0.46, 0.50, 0.40])
    a_ = np.clip(streak * 0.5, 0, 0.55)[..., None]
    col = col * (1 - a_) + algae[None, None, :] * stone[..., None] * a_
    # the band, its edges a little ragged (hand-painted), the yellow weathered
    wob = 0.006 * n_fine
    black = np.array([0.06, 0.06, 0.06])
    yellow = np.array([0.80, 0.64, 0.10]) * (1.0 + 0.04 * n_mid[..., None]) * (0.92 + 0.08 * stone[..., None])
    hb = hg + wob - band_lift                        # band_lift_m (materials.yaml): the band raised off the verge
    b1, b2 = band[0] - 0.02, band[0] - 0.02 + band[1]          # (0.12, 0.12, 0.09): black -0.02-0.10, yellow 0.10-0.22,
    b3 = b2 + band[2]                                          # black 0.22-0.31, as 0.21-0.25
    is_b = face & (((hb >= -0.02) & (hb < b1)) | ((hb >= b2) & (hb < b3)))
    is_y = face & (hb >= b1) & (hb < b2)
    bl = black[None, None, :] * (0.9 + 0.2 * stone[..., None])
    col = np.where(is_b[..., None] & ~chip[..., None], bl, col)
    col = np.where(is_y[..., None] & ~chip[..., None], yellow, col)
    # road spray at the foot: grey-brown, fading up to about 0.12 m, patchy (over the black, faint)
    spray = np.clip(1.0 - hg / (0.12 + 0.04 * n_mid), 0, 1) ** 1.5 * (0.35 + 0.2 * n_big).clip(0, 1) * face
    dirt = np.array([0.30, 0.28, 0.24])
    col = col * (1 - spray[..., None]) + dirt[None, None, :] * stone[..., None] * spray[..., None]
    # below the verge: earth
    soil = np.array([0.20, 0.18, 0.15])[None, None, :] * stone[..., None]
    col = np.where((face & (hg < -0.02))[..., None], soil, col)
    return np.clip(col, 0, 1)


def advert(name, tex, put, board_m=(4.0, 1.0), px=(1024, 256), allow_private=True):
    """A printed board from assets/hoardings/<name>.png: u along (one print every 4 m), v 0..1 up. px: one print's size
    (settings.hoarding_px; the art is drawn at 2048 x 512, pipeline/hoardings.py).
    The entry's `source` names the file the print came from and, when that is under private/, `private` holds its path
    (written to textures/private_sources.csv for tools/release_check.py). allow_private=False: the public fallback
    (the house art in assets/hoardings if the slot has one, else the plain grey board), for a public release."""
    px = tuple(int(v) for v in px)
    art = name.removeprefix("af_")          # air-fence boards print the same artwork
    src = ROOT / "private/hoardings" / f"{art}.png"          # partner brands (kept out of the public repo)
    if allow_private and not src.exists() and not (ROOT / "assets/hoardings" / f"{art}.png").exists():
        import hoardings                    # first build on this machine: make the boards now
        hoardings.main()
    if not allow_private or not src.exists():
        src = ROOT / "assets/hoardings" / f"{art}.png"       # house brands
    img = Image.open(src).convert("RGB").resize(px, Image.LANCZOS) if src.exists() else \
        Image.new("RGB", px, (200, 200, 200))
    a = np.asarray(img, float) / 255
    a = a * 0.92 + 0.02                         # printed vinyl, never pure white or black
    sc = [1 / board_m[0], 1.0]
    if wear.on("hoardings"):
        # 0.20.0 (Chris, 13 Dec: hoardings too perfect): two prints, each worn its own way (wear.board), 8 m a map, so
        # neighbouring prints along a run differ. Made here from the art, so the partner art never leaves the build.
        st = float(wear.part("hoardings").get("strength", 1.0))
        seed = sum(map(ord, art)) * 31
        a = np.hstack([wear.board(a, board_m, seed + k, strength=st) for k in (1, 2)])
        sc = [1 / (2 * board_m[0]), 1.0]
    put(f"c_{art}.dds", a)
    put("s_advert.dds", np.full((64, 64, 3), 0.35))
    e = {"shader": SHADERS["bump"], "kind": "bump", "detail": "advert",
         "source": src.relative_to(ROOT).as_posix() if src.exists() else "plain grey board (no art)",
         "slots": {"sBase": f"c_{art}.dds", "sSpec": "s_advert.dds", "sBump": "flat_nm.dds"},
         "uv": {k: sc for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
         "specular": [0.25] * 3, "specular_power": 20}
    if src.exists() and src.is_relative_to(ROOT / "private"):
        e["private"] = e["source"]
    return e


def banner_print(put, allow_private=True):
    """The race-day banner print the films show (config/dressing.yaml race_day.survey_barriers.banner_boards.print;
    Chris's card 14 Dec): the private art (adverts.banner_print: a file under private/, never committed), one print
    every print_m along, the board's full height, worn as the partner boards are. Without the art the board is the plain
    `fallback` colour (the dressing then draws the run in its plain material anyway). allow_private=False: that plain
    fallback even where the art is here (the public variant, tools/release_check.py --public)."""
    import adverts
    pr = adverts.banner_print() or {}
    if not allow_private:
        pr = {k: v for k, v in pr.items() if k != "art_path"}
    bm = (float(pr.get("print_m", 3.0)), float(pr.get("board_h_m", 1.2)))
    px = (1024, int(round(1024 * bm[1] / bm[0])))
    if pr.get("art_path"):
        a = np.asarray(Image.open(pr["art_path"]).convert("RGB").resize(px, Image.LANCZOS), float) / 255
    else:
        a = np.ones((px[1], px[0], 3)) * np.asarray(pr.get("fallback", [26, 64, 156]), float)[None, None, :] / 255
    a = a * 0.92 + 0.02                         # printed vinyl, never pure white or black
    sc = [1 / bm[0], 1.0]
    if wear.on("hoardings"):
        st = float(wear.part("hoardings").get("strength", 1.0))
        a = np.hstack([wear.board(a, bm, 7717 + k, strength=st) for k in (1, 2)])
        sc = [1 / (2 * bm[0]), 1.0]
    put("c_ad_banner_print.dds", a)
    put("s_advert.dds", np.full((64, 64, 3), 0.35))
    e = {"shader": SHADERS["bump"], "kind": "bump", "detail": "advert",
         "source": "plain fallback colour (banner_boards.print.fallback)",
         "slots": {"sBase": "c_ad_banner_print.dds", "sSpec": "s_advert.dds", "sBump": "flat_nm.dds"},
         "uv": {k: sc for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
         "specular": [0.25] * 3, "specular_power": 20}
    if pr.get("art_path"):
        e["source"] = e["private"] = Path(pr["art_path"]).resolve().relative_to(ROOT).as_posix() \
            if Path(pr["art_path"]).resolve().is_relative_to(ROOT) else str(pr["art_path"])
    return e


PRIVATE_SOURCES = "private_sources.csv"


def write_private_sources(tex: Path, entries: dict) -> int:
    """textures/private_sources.csv: one row per material whose colour map was made from a file under private/
    (partner hoarding boards, the banner print): material, the DDS it is in, the private file. Written by every texture
    run, header only when there are none, so tools/release_check.py can keep such a build out of a public release."""
    rows = [(n, e.get("slots", {}).get("sBase", ""), e["private"]) for n, e in sorted(entries.items()) if e.get("private")]
    with open(tex / PRIVATE_SOURCES, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["material", "dds", "private_source"])
        w.writerows(rows)
    return len(rows)


def aged_barrier(name, spec, colour, grain, grain_tile, put, reflect):
    """A plain barrier cover worn as the films show it (pipeline/wear.py; config/materials.yaml ageing.barriers): one map
    period_m along and the cover's full height, with its own specular and crease normal map. The faces carry u in
    metres along and v 0..1 foot to top (street_furniture.air_fence, sheeted_barrier)."""
    B = wear.part("barriers")
    P_ = float(B.get("period_m", 16.0))
    w, h = (int(v) for v in B.get("size", [4096, 512]))
    H = float((B.get("height_m") or {}).get(name, 1.3))
    rgb, rough, hgt = wear.barrier_map(colour, grain, grain_tile, (w, h), (P_, H), sum(map(ord, name)) * 7,
                                       strength=float(B.get("strength", 1.0)))
    put(f"c_{name}.dds", rgb, reflect=reflect)
    # config/materials.yaml barrier_look (13 Dec): the n_ and s_ maps at twice the old size and a softer crease relief, so the
    # legacy shader's specular is not magnified into 1-3 cm blocks at the rider's distance; off = a quarter size, 0.35
    L = wear.look()
    div = max(1, int(L.get("map_div", 4)))
    ns = float(L.get("normal_strength", 0.35))
    sm = np.asarray(Image.fromarray((np.clip(1.15 - rough, 0, 1) * 255).astype(np.uint8)).resize((w // div, h // div)), float) / 255
    put(f"s_{name}.dds", np.repeat(sm[..., None], 3, -1), reflect=reflect)
    hs = np.asarray(Image.fromarray(hgt.astype(np.float32)).resize((w // div, h // div), Image.BILINEAR), float)
    put(f"n_{name}.dds", normal_from_height(hs, (P_, H), ns), normal=True)   # gentle: the creases, not crinkles
    sc = [1 / P_, 1.0]
    lvl, pw = spec.get("spec", [0.3, 20])
    return {"shader": SHADERS["bump"], "kind": "bump", "detail": "aged (wear.py)", "source": "procedural (pipeline/wear.py)",
            "slots": {"sBase": f"c_{name}.dds", "sSpec": f"s_{name}.dds", "sBump": f"n_{name}.dds"},
            "uv": {k: sc for k in ("UV_A", "UV_B", "UV_C", "UV_D")}, "reflect": reflect,
            "specular": [float(lvl)] * 3, "specular_power": int(pw)}


AIR_PRINT_T129 = "air_fence_print_red"


def air_print_art(colour, size_px, size_m, every_m=16.0 / 3, letter_h=0.55, word_m=2.6, seed=129):
    """T-129 (QA of lap 0.40.20, Gorse Lea 11,458-11,539 L): the clean print of a red air-fence cover, our own drawing
    from observation (2023 onboard 234.2-234.9 s: a red cover with a row of large white capitals at mid height, a word
    about every 5 m). The sponsor's mark is not reproduced (no such art in the repo; partner logos stay in private/):
    each word is a stand-in of plain white block capitals of mixed widths and counters, which reads as lettering at
    the rider's distance and spells nothing. Returns (H, W, 3) in 0..1, u along, row 0 at the top. ESTIMATED: the
    letter height, the word length and spacing (from the frames, +-20 %)."""
    w, h = size_px
    W, H = size_m
    rng = np.random.default_rng(seed)
    u = (np.arange(w) + 0.5) / w * W
    z = (h - 0.5 - np.arange(h)) / h * H
    U, Z = np.meshgrid(u, z)
    img = np.broadcast_to(np.asarray(colour, float), (h, w, 3)).copy()
    ink = np.zeros((h, w), bool)
    z0 = 0.5 * H - letter_h / 2 + 0.05                   # a little above the middle, clear of the dirty foot
    n_words = int(round(W / every_m))
    for k in range(n_words):
        x = k * every_m + (every_m - word_m) / 2
        widths = rng.uniform(0.30, 0.52, 5)
        widths *= word_m / (widths.sum() + 0.09 * 4)
        stroke = 0.11
        for wd in widths:
            box = (U >= x) & (U < x + wd) & (Z >= z0) & (Z < z0 + letter_h)
            inner = (U >= x + stroke) & (U < x + wd - stroke) & (Z >= z0 + stroke) & (Z < z0 + letter_h - stroke)
            kind = int(rng.integers(0, 4))
            if kind == 0:                                 # an O: a ring
                glyph = box & ~inner
            elif kind == 1:                               # a U: open at the top
                glyph = box & ~(inner | ((U >= x + stroke) & (U < x + wd - stroke) & (Z >= z0 + stroke)))
            elif kind == 2:                               # a T: bar and stem
                glyph = box & ((Z >= z0 + letter_h - stroke) | (np.abs(U - (x + wd / 2)) < stroke / 2))
            else:                                         # an L
                glyph = box & ((U < x + stroke) | (Z < z0 + stroke))
            ink |= glyph
            x += wd + 0.09
    white = np.array([0.93, 0.93, 0.91])
    img[ink] = white
    return img


def air_fence_print(name, spec, colour, put, reflect):
    """T-129: the printed red air fence (config/materials.yaml texture_budget.items.air_fence_print_t129): the print
    of air_print_art aged as the plain barriers are (wear.kit: fade, grime, a road-film foot), one map period_m along
    and the cover's height, u metres along and v foot to top (street_furniture.air_fence), as aged_barrier."""
    B = wear.part("barriers")
    P_ = float(B.get("period_m", 16.0))
    w, h = (int(v) for v in spec.get("size_px", B.get("size", [4096, 512])))   # its own size: one short run
    H = float((B.get("height_m") or {}).get(name, 1.3))
    art = air_print_art(colour, (w, h), (P_, H))
    rgb, rough, hgt = wear.kit(art, (P_, H), sum(map(ord, name)) * 7, strength=float(B.get("strength", 1.0)))
    put(f"c_{name}.dds", rgb, reflect=reflect)
    L = wear.look()
    div = max(1, int(L.get("map_div", 4)))
    ns = float(L.get("normal_strength", 0.35))
    sm = np.asarray(Image.fromarray((np.clip(1.15 - rough, 0, 1) * 255).astype(np.uint8)).resize((w // div, h // div)), float) / 255
    put(f"s_{name}.dds", np.repeat(sm[..., None], 3, -1), reflect=reflect)
    hs = np.asarray(Image.fromarray(hgt.astype(np.float32)).resize((w // div, h // div), Image.BILINEAR), float)
    put(f"n_{name}.dds", normal_from_height(hs, (P_, H), ns), normal=True)
    lvl, pw = spec.get("spec", [0.3, 20])
    return {"shader": SHADERS["bump"], "kind": "bump", "detail": "printed (T-129)", "source": "procedural (pipeline/textures.py air_print_art)",
            "slots": {"sBase": f"c_{name}.dds", "sSpec": f"s_{name}.dds", "sBump": f"n_{name}.dds"},
            "uv": {k: [1 / P_, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")}, "reflect": reflect,
            "specular": [float(lvl)] * 3, "specular_power": int(pw)}


def race_pad(put):
    """Worn pole pads and foam blocks (pipeline/wear.py pad_atlas; config/materials.yaml ageing.pads), one atlas."""
    rgb, rough, hgt = wear.pad_atlas(strength=float(wear.part("pads").get("strength", 1.0)))
    put(f"c_{wear.PAD_MAT}.dds", rgb, reflect=0.04)
    sm = np.asarray(Image.fromarray((np.clip(1.15 - rough, 0, 1) * 255).astype(np.uint8)).resize((512, 256)), float) / 255
    put(f"s_{wear.PAD_MAT}.dds", np.repeat(sm[..., None], 3, -1), reflect=0.04)
    hs = np.asarray(Image.fromarray(hgt.astype(np.float32)).resize((1024, 512), Image.BILINEAR), float)
    put(f"n_{wear.PAD_MAT}.dds", normal_from_height(hs, (4 * 2.7, 2 * 1.05), 0.35), normal=True)
    return {"shader": SHADERS["bump"], "kind": "bump", "detail": "race pad atlas", "source": "procedural (pipeline/wear.py)",
            "slots": {"sBase": f"c_{wear.PAD_MAT}.dds", "sSpec": f"s_{wear.PAD_MAT}.dds", "sBump": f"n_{wear.PAD_MAT}.dds"},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")}, "reflect": 0.04,
            "specular": [0.3] * 3, "specular_power": 20}


def camp_kit_atlas(put):
    """Campers, tents and portable toilets (pipeline/camp_kit.py), one opaque atlas, our own drawings."""
    import camp_kit
    put("c_camp_kit.dds", camp_kit.atlas(), reflect=0.03)
    put("s_camp_kit.dds", np.full((64, 64, 3), 0.25), reflect=0.03)
    return {"shader": SHADERS["bump"], "kind": "bump", "detail": "camp kit atlas", "source": "pipeline/camp_kit.py",
            "slots": {"sBase": "c_camp_kit.dds", "sSpec": "s_camp_kit.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")}, "reflect": 0.03,
            "specular": [0.25] * 3, "specular_power": 16}


def dapple_texture(put, open_share=None, seed=31):
    """Leaf-gap mask for the dappled tree-shadow hulls (scenery.near_trees.dapple, 14 Dec): never drawn, only its
    alpha matters (cast as Texture). One tile = near_trees.dapple.tile_m on the ground (UVs from above). Gaps 0.3-2 m
    across, clumped (a crown is boughs with sky between them), open_share of the tile clear (each hull is two layers,
    so about open_share squared of the sun reaches the road through the middle of a crown, more at its rim).
    ESTIMATED, against the 2023 onboard at 28,800 m and 12,300 m (sun flecks a stride or two across)."""
    import yaml as _y
    c = ((_y.safe_load(COURSE_CFG[0].read_text(encoding="utf-8")).get("scenery") or {})
         .get("near_trees") or {}).get("dapple") or {}
    open_share = float(c.get("open_share", 0.42) if open_share is None else open_share)
    tile = float(c.get("tile_m", 9.0))
    n = 512
    rng = np.random.default_rng(seed)
    f = texgen.noise((n, n), (tile, tile), rng, f_lo=0.25, f_hi=3.0, beta=1.4) \
        + 0.35 * texgen.noise((n, n), (tile, tile), rng, f_lo=1.5, f_hi=6.0, beta=1.0)
    cut = np.quantile(f, open_share)
    rgba = np.zeros((n, n, 4))
    rgba[..., :3] = 0.1
    rgba[..., 3] = (f > cut).astype(float)        # solid leaves where the field is high, gaps below the cut
    put("shadow_dapple.dds", rgba)
    put("s_leaf.dds", np.full((64, 64, 3), 0.12))
    return {"shader": SHADERS["bump"], "kind": "cutout", "detail": "leaf-gap mask (shadow only)", "source": "pipeline/textures.py",
            "slots": {"sBase": "shadow_dapple.dds", "sSpec": "s_leaf.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "alpha_ref": ALPHA_REF, "specular": [0.0] * 3, "specular_power": 1}


def _trim_check(mat, a):
    """data/atlas_trim.json (scenery.leaf_card_trim, 0.35.0): the build STOPS when a cell's drawing reaches outside the box
    the scenery cut its cards to, or into one of its corner cuts (the drawings changed: renew the file with
    `python tools/atlas_trim.py --draw`, then rebuild the scenery, which cuts the cards). T-060: this was a WARNING, and
    0.38.0 shipped the T-057 cypress (veg_crowns cell 13) cut to flat vertical sides."""
    import json
    import sys as _sys
    import trees as _trees
    import yaml as _y
    sc_ = ((_y.safe_load(Path(COURSE_CFG[0]).read_text(encoding="utf-8")) or {}).get("scenery") or {}) if COURSE_CFG[0] else {}
    path = ROOT / _trees.trim_file(sc_)                  # T-074: data/atlas_trim_open.json with scenery.crown_open on
    if not path.exists():
        return
    have = (json.loads(path.read_text(encoding="utf-8")).get("atlases") or {}).get(mat)
    if not have:
        return
    _sys.path.insert(0, str(ROOT / "tools"))
    import atlas_trim
    bad = atlas_trim.check_alpha(mat, np.asarray(a)[..., 3] * 255.0, have)
    if bad:
        _sys.exit(f"atlas trim: the leaf-card boxes in {path.name} cut the drawings:\n  " + "\n  ".join(bad)
                  + "\nrenew them: python tools/atlas_trim.py --draw [--config <the course config>], then rebuild the scenery")


def tree_atlases(tex, put, keep=None, grade=None):
    """Leaf-card atlases (pipeline/trees.py) as alpha-tested materials; keep: dict to receive the RGBA
    arrays (for the PBR versions); grade: settings.leaf_grade, per atlas {lum, sat} toward the stock
    foliage levels (materials_json.calibrate, over the leaf texels only)."""
    import trees
    import leafart
    import texbudget
    out = {}
    src = "leaf scans (pipeline/leafart.py)" if trees.LEAF_ART and leafart.have_photos() else "pipeline/trees.py"
    for mat, kind in (("veg_crowns", "crowns"), ("veg_clusters", "clusters"), ("veg_shrubs", "shrubs")):
        a = trees.shrub_atlas() if kind == "shrubs" else trees.atlas(kind)
        if kind != "shrubs":
            _trim_check(mat, a)
        S_ = texbudget.load()["settings"]
        pf = (S_.get("photo_fill") or {}).get(mat)                       # T-113 round 2 (config/materials.yaml)
        if pf and pf.get("enabled", True):
            f_ = float(S_.get("leaf_atlas_scale", 1)) / 2.0              # the numbers are for leaf_atlas_scale 2
            pf = {**pf, **{k_: float(pf[k_]) * f_ for k_ in ("scale", "keep_px", "block_px") if k_ in pf}}
            a = photo_fill(a, pf, seed=sum(map(ord, mat)))
        pp = (S_.get("plant_fill") or {}).get(mat)                       # T-125 round 5 (config/materials.yaml)
        if pp:
            a = plant_fill(a, pp, trees.GRID)
        if grade and grade.get(mat):
            a = materials_json.calibrate(a, grade[mat], a[..., 3] >= ALPHA_REF / 255)
        if keep is not None:
            keep[mat] = a
        put(f"{mat}.dds", a)
        put("s_leaf.dds", np.full((64, 64, 3), 0.12))
        out[mat] = {"shader": SHADERS["bump"], "kind": "cutout", "detail": "leaf cards", "source": src,
                    "slots": {"sBase": f"{mat}.dds", "sSpec": "s_leaf.dds", "sBump": "flat_nm.dds"},
                    "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
                    "alpha_ref": ALPHA_REF, "specular": [0.08] * 3, "specular_power": 8}
    return out


WINDOW_LOOKS = {   # frame colour, frame width (share of cell), glazing columns x rows, meeting rail, curtains
    "sash_white":     ((0.92, 0.92, 0.90), 0.07, (2, 2), True),
    "casement_white": ((0.95, 0.95, 0.94), 0.09, (2, 1), False),
    "sash_timber":    ((0.36, 0.26, 0.18), 0.07, (2, 2), True),
    "modern_dark":    ((0.20, 0.21, 0.23), 0.05, (2, 1), False),
    "cottage_white":  ((0.90, 0.90, 0.86), 0.06, (3, 3), False),
    "sash_black":     ((0.08, 0.08, 0.08), 0.06, (1, 1), True),
    "shopfront":      ((0.10, 0.20, 0.16), 0.04, (3, 1), False),
    "shopfront_timber": ((0.86, 0.82, 0.70), 0.04, (2, 1), False),
}


# Depth painted into the window and door atlases (village depth pass, 13 Dec 2026; review-v16w north star 8: "windows
# flat"). Each non-shop cell has a REVEAL RING round its edge: the opening's return as the driver sees it at an angle,
# the head soffit in shadow, the jambs half lit, the sill top lit. Inside it the frame (raised, bevelled), the glazing
# bars, the glass set back behind them, and a soft shadow cast by the head and one jamb onto frame and glass. A height
# field of all that gives the normal map (n_bld_window / n_bld_door: legacy sBump and the IBL NORMALMAP) and an AO map
# (smc_*_Aos), so the IBL shader shades the reveal and the frame and each pane reflects the sky at its own slight tilt,
# as old glass does. Proportions ESTIMATED from the 2023 onboard (Kirk Michael 23.3-23.7 km, Ramsey 37.9-38.3 km,
# Union Mills 4.0-4.3 km: white uPVC or painted sashes set 10-15 cm into rendered walls, slate or concrete sills).
# Knobs: config/materials.yaml `village_depth` (ring share, recess, shadow strength, nets); `enabled: false` = the
# v16w flat atlases. Openings that already have real reveals (pipeline/house_types.py, near the road) take the cell
# without its ring (styles.window_uv(inset=True)).
DEPTH_DEFAULTS = dict(enabled=True, recess_m=0.12, head_shadow=0.38, jamb_shadow=0.22,
                      shade=0.30, ao=0.45, nets=0.5, normal_strength=1.0)


def depth_cfg():
    """config/materials.yaml village_depth, over DEPTH_DEFAULTS."""
    try:
        c = (yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8")).get("village_depth") or {})
    except Exception:
        c = {}
    from styles import WINDOW_RING, DOOR_RING      # the ring is fixed there, so the UVs and the atlas agree
    return {**DEPTH_DEFAULTS, **c, "ring": WINDOW_RING, "ring_door": DOOR_RING}


def _soft(x, w):
    """0 -> 1 ramp over [0, w] (smoothstep)."""
    s = np.clip(x / max(w, 1e-6), 0, 1)
    return s * s * (3 - 2 * s)


def _relief(height, size_m, D, light=(0.0, 0.55, 0.835)):
    """Normal map (0..1, DirectX), a Lambert shade factor about 1 (light from above and in front) and a cavity AO
    from a height field in metres over an atlas `size_m` wide and high."""
    nm = normal_from_height(height, size_m, float(D["normal_strength"]))
    n = nm * 2 - 1
    n[..., 1] *= -1                                   # back to +y up for the light
    L = np.array(light) / np.linalg.norm(light)
    lam = np.clip((n * L).sum(-1), 0, 1) / L[2]
    shade = 1 + float(D["shade"]) * (lam - 1)
    from scipy.ndimage import gaussian_filter
    px = height.shape[1] / size_m[0]
    cav = np.clip(gaussian_filter(height, 0.06 * px) - height, 0, None) / max(float(D["recess_m"]), 1e-3)
    ao = np.clip(1 - float(D["ao"]) * cav * 2.5, 0.35, 1)
    return nm, shade, ao


def windows(tex, put, cell=256, keep=None):
    """Window atlas (4 x 2 cells, order = styles.WINDOW_CELL): reveal ring (non-shop cells), frames, glazing bars, sill,
    and glass with a baked reflection of sky, the houses opposite and trees (darker low down) over a dim interior, net
    curtains in some, so windows read as glass without a reflection shader. Spec map: glass 0.85, frame 0.12.
    keep receives rgb, spec, nm (normal map), ao. See DEPTH_DEFAULTS for the depth."""
    from styles import WINDOW_CELL
    import bldphoto                                    # T-115 photo_windows: None when the switch is off
    PW = bldphoto.windows_cfg()
    D = depth_cfg()
    on = bool(D["enabled"])
    W, H = 4 * cell, 2 * cell
    rgb = np.zeros((H, W, 3))
    spec = np.zeros((H, W, 3))
    hgt = np.zeros((H, W))
    sh_cast = np.ones((H, W))
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:cell, 0:cell] / cell
    rec = float(D["recess_m"])
    for name, i in WINDOW_CELL.items():
        frame, fw, (nc, nr), rail = WINDOW_LOOKS[name]
        shop = name.startswith("shop")
        r = float(D["ring"]) if on and not shop else 0.0
        # u, v: the window inside its reveal ring (0..1 over the frame), x and y over the whole cell
        u = np.clip((xx - r) / (1 - 2 * r), 0, 1)
        v = np.clip((yy - r) / (1 - 2 * r), 0, 1)
        ring = (xx < r) | (xx > 1 - r) | (yy < r) | (yy > 1 - r)
        # glass: sky reflection fading to a dark interior, the roofline of the houses opposite, soft tree shapes,
        # one bright streak; each pane its own slight tilt of the same picture (old glass)
        npc, npr = nc, nr * (2 if rail else 1)
        pi = np.minimum((u * npc).astype(int), npc - 1) + npc * np.minimum((v * npr).astype(int), npr - 1)
        tilt = rng.uniform(-1, 1, (npc * npr + 1, 2)) * (0.04 if on else 0.0)
        vv = np.clip(v + tilt[pi, 1] + tilt[pi, 0] * (u - 0.5), 0, 1)
        sky = np.array([0.62, 0.70, 0.78]) * (1 - vv[..., None]) + np.array([0.14, 0.16, 0.19]) * vv[..., None]
        blobs = texgen.noise((cell, cell), (1.0, 1.0), rng, f_lo=2, f_hi=10, beta=2.0)
        horizon = 0.35 + 0.15 * rng.uniform()
        g = sky * (1 - 0.25 * np.clip(blobs + (vv - horizon) * 3, 0, 1)[..., None])
        if on and not shop:                            # the terrace opposite: a darker band with a ragged roofline
            roof_ = 0.30 + 0.06 * np.sin(u * 6.3 + rng.uniform(0, 6)) + 0.03 * np.round(np.sin(u * 17 + rng.uniform(0, 6)))
            g = np.where((vv > roof_)[..., None], g * 0.62, g)
        g += 0.10 * np.exp(-((u - vv * 0.6 - 0.3) / 0.06) ** 2)[..., None]
        if not shop and rng.random() < 0.7:          # curtains at the sides, colour per cell
            cur = np.array(rng.choice([(0.80, 0.76, 0.66), (0.55, 0.20, 0.18), (0.30, 0.34, 0.45), (0.70, 0.70, 0.68)]))
            side = (u < 0.2) | (u > 0.8)
            g = np.where(side[..., None], g * 0.5 + cur * 0.35, g)
        if on and not shop and name != "modern_dark" and rng.random() < float(D["nets"]):
            # net curtains over the lower sash (common on Manx terraces in the films): pale, a faint weave
            nets = (v > (0.52 if rail else 0.45)) & (v < 0.97)
            weave = 0.015 * np.sin(u * 160) * np.sin(v * 140)
            g = np.where(nets[..., None], g * 0.30 + (0.88 + weave)[..., None] * np.array([0.98, 0.97, 0.93]) * 0.62, g)
        if shop:                                       # lit goods behind the glass, low down
            goods = np.clip(texgen.noise((cell, cell), (1.0, 1.0), rng, f_lo=3, f_hi=12, beta=2.0), 0, 1)
            g += (0.10 * goods)[..., None] * np.array([1.0, 0.9, 0.7]) * (v > 0.55)[..., None]
        if PW:                                         # T-115: the glass from CC0 photographs (pipeline/bldphoto.py)
            g = bldphoto.glass(PW, name, g, u, v, nc, rail, shop, fw)
        sp = np.full((cell, cell), 0.85)
        # frame, bars, meeting rail, sill (in u, v: inside the ring)
        fr = (u < fw) | (u > 1 - fw) | (v < fw) | (v > 1 - fw * (1.6 if not shop else 3.0))
        bars = np.zeros_like(fr)
        bar = fw * 0.35
        for k in range(1, nc):
            bars |= np.abs(u - k / nc) < bar / 2
        for k in range(1, npr):
            bars |= np.abs(v - k / npr) < bar / 2
        if rail:
            bars |= np.abs(v - 0.5) < fw * 0.6
        if name == "casement_white":
            bars |= np.abs(v - 0.3) < bar / 2          # top light
        fr_all = fr | bars
        col = np.where(fr_all[..., None], np.array(frame) * (0.92 + 0.08 * (1 - v))[..., None], g)
        sp = np.where(fr_all, 0.12, sp)
        sill = v > 0.95
        col[sill] = (0.78, 0.76, 0.70) if not shop else (0.12, 0.12, 0.12)
        sp[sill] = 0.08
        # height (metres, 0 = the wall face): frame face recess back, bars a little behind it, glass behind both
        h_ = np.where(fr, -rec + 0.0, np.where(bars, -rec - 0.012, -rec - 0.025))
        cast = np.ones((cell, cell))
        if r > 0:
            # the reveal ring: head soffit (dark, top), jambs (half lit), sill top (lit, bottom), rendered white
            # (most Manx terraces; on stone houses it reads as a painted surround, which many have)
            ret = np.array([0.80, 0.79, 0.75])
            top, bot = yy < r, yy > 1 - r
            lr = ((xx < r) | (xx > 1 - r)) & ~top & ~bot
            rc = np.where(top[..., None], ret * 0.42, np.where(bot[..., None], np.array([0.74, 0.73, 0.70]) * 1.05,
                                                              ret * np.where(xx < 0.5, 0.62, 0.80)[..., None]))
            col = np.where(ring[..., None], rc, col)
            sp = np.where(ring, 0.06, sp)
            # the ring slopes from the wall face down to the frame: a bevel the normal map turns into a reveal
            d_in = np.minimum.reduce([xx, 1 - xx, yy, 1 - yy])
            h_ = np.where(ring, -rec * _soft(d_in, r), h_)
            # shadow cast by the head (sun high: a band under it) and the left jamb, onto frame and glass
            hs = 1 - float(D["head_shadow"]) * (1 - _soft(yy - r, 0.10 + 0.04 * rng.uniform()))
            js = 1 - float(D["jamb_shadow"]) * (1 - _soft(xx - r, 0.05))
            cast = np.where(ring, 1.0, hs * js)
        elif on and not shop:
            cast = 1 - float(D["head_shadow"]) * 0.6 * (1 - _soft(yy, 0.08))
        c, rr = i % 4, i // 4
        sl = (slice(rr * cell, (rr + 1) * cell), slice(c * cell, (c + 1) * cell))
        rgb[sl] = col
        spec[sl] = sp[..., None]
        hgt[sl] = h_
        sh_cast[sl] = cast
    if on:
        nm, shade, ao = _relief(hgt, (4.0, 2.0), D)
        rgb = rgb * (shade * sh_cast)[..., None]
        ao = ao * (0.55 + 0.45 * sh_cast)
    else:
        nm, ao = np.broadcast_to([0.5, 0.5, 1.0], (H, W, 3)).copy(), np.ones((H, W))
    put("bld_window.dds", np.clip(rgb, 0, 1))
    put("s_bld_window.dds", spec * (0.5 + 0.5 * sh_cast)[..., None])
    bump = "flat_nm.dds"
    if on:
        put("n_bld_window.dds", nm, normal=True)
        bump = "n_bld_window.dds"
    if keep is not None:
        keep.update(rgb=np.clip(rgb, 0, 1), spec=spec, nm=nm if on else None, ao=ao if on else None)
    return {"shader": SHADERS["bump"], "kind": "bump", "detail": "window atlas", "source": "procedural",
            "slots": {"sBase": "bld_window.dds", "sSpec": "s_bld_window.dds", "sBump": bump},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "specular": [0.9] * 3, "specular_power": 60}


DOOR_COLOURS = {"door_black": (0.07, 0.07, 0.08), "door_green": (0.10, 0.26, 0.18), "door_red": (0.50, 0.09, 0.09),
                "door_navy": (0.10, 0.15, 0.30), "door_white": (0.90, 0.90, 0.88), "door_oak": (0.42, 0.28, 0.16),
                "door_cream": (0.86, 0.82, 0.68), "door_grey": (0.38, 0.44, 0.48)}


def doors(tex, put, w=256, h=512, keep=None):
    """Front-door atlas (4 x 2, order = styles.DOOR_CELL): painted four-panel door under a glazed fanlight,
    in a white frame, with letterbox and knob, set back in a reveal ring as the windows (DEPTH_DEFAULTS).
    Gloss paint: spec 0.35, glass 0.85."""
    from styles import DOOR_CELL
    import bldphoto                                    # T-115 photo_doors: None when the switch is off
    PD = bldphoto.doors_cfg()
    D = depth_cfg()
    on = bool(D["enabled"])
    rgb = np.zeros((2 * h, 4 * w, 3))
    spec = np.zeros((2 * h, 4 * w, 3))
    hgt = np.zeros((2 * h, 4 * w))
    sh_cast = np.ones((2 * h, 4 * w))
    rng = np.random.default_rng(9)
    YY, XX = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    rx, ry = (float(D["ring_door"][0]), float(D["ring_door"][1])) if on else (0.0, 0.0)
    xx = np.clip((XX - rx) / (1 - 2 * rx), 0, 1)
    yy = np.clip((YY - ry) / (1 - ry), 0, 1)          # no ring at the foot: the door stands on its step
    ring = (XX < rx) | (XX > 1 - rx) | (YY < ry)
    rec = float(D["recess_m"])
    for name, i in DOOR_CELL.items():
        paint = np.array(DOOR_COLOURS[name])
        col = np.broadcast_to(paint, (h, w, 3)).copy()
        sp = np.full((h, w), 0.35)
        col *= (1 + 0.02 * texgen.noise((h, w), (1.0, 2.0), rng, f_lo=4, f_hi=40, beta=1.6))[..., None]
        if name == "door_oak":    # timber grain
            col *= (1 + 0.10 * texgen.noise((h, w), (1.0, 2.0), rng, f_lo=3, f_hi=80, beta=1.4, aniso=(0.05, 1)))[..., None]
            sp[:] = 0.15
        shade_ph = bldphoto.door_leaf(PD, name, xx, yy) if PD else None   # T-115: a photographed door's light and shade
        frame = (xx < 0.06) | (xx > 0.94) | (yy < 0.03)
        fan = (yy > 0.04) & (yy < 0.17) & (xx > 0.08) & (xx < 0.92)
        h_ = np.full((h, w), -rec - 0.03)              # the leaf, 3 cm behind its frame
        # four sunk panels: shadowed upper/left edges, lit lower/right
        for (x0, x1, y0, y1) in ((0.16, 0.46, 0.24, 0.52), (0.54, 0.84, 0.24, 0.52), (0.16, 0.46, 0.60, 0.94), (0.54, 0.84, 0.60, 0.94)):
            inside = (xx > x0) & (xx < x1) & (yy > y0) & (yy < y1)
            edge_d = (inside & ((xx - x0 < 0.025) | (yy - y0 < 0.012)))
            edge_l = (inside & ((x1 - xx < 0.025) | (y1 - yy < 0.012)))
            if shade_ph is None:                       # (with the photo, its own mouldings shade the panels)
                col[edge_d] *= 0.65
                col[edge_l] = col[edge_l] * 1.15 + 0.03
            h_[inside] -= 0.012
        if shade_ph is not None:
            col *= shade_ph[..., None]
        trans = frame | ((yy > 0.17) & (yy < 0.19))
        col[trans] = (0.92, 0.92, 0.90)
        h_[trans] = -rec
        sp[frame] = 0.2
        sky = np.array([0.55, 0.62, 0.70]) * (1 - (yy - 0.04) / 0.13)[..., None] + np.array([0.15, 0.17, 0.2]) * ((yy - 0.04) / 0.13)[..., None]
        col[fan] = sky[fan]
        sp[fan] = 0.85
        h_[fan] = -rec - 0.04
        bars = fan & (np.abs(xx - 0.5) < 0.01)
        col[bars] = (0.92, 0.92, 0.90)
        brass = np.array([0.70, 0.58, 0.30])
        lb = (np.abs(xx - 0.5) < 0.12) & (np.abs(yy - 0.56) < 0.012)
        knob = ((xx - 0.82) ** 2 * 4 + (yy - 0.57) ** 2 * 16) < 0.0016
        col[lb | knob] = brass
        sp[lb | knob] = 0.7
        h_[lb | knob] += 0.01
        cast = np.ones((h, w))
        if on:
            ret = np.array([0.80, 0.79, 0.75])
            top = YY < ry
            rc = np.where(top[..., None], ret * 0.42, ret * np.where(XX < 0.5, 0.62, 0.80)[..., None])
            col = np.where(ring[..., None], rc, col)
            sp = np.where(ring, 0.06, sp)
            d_in = np.minimum.reduce([XX / rx * ry if rx else XX, (1 - XX) / rx * ry if rx else 1 - XX, YY])
            h_ = np.where(ring, -rec * _soft(d_in, ry), h_)
            hs = 1 - float(D["head_shadow"]) * (1 - _soft(YY - ry, 0.06))
            js = 1 - float(D["jamb_shadow"]) * (1 - _soft(XX - rx, 0.05))
            cast = np.where(ring, 1.0, hs * js)
        c, r = i % 4, i // 4
        sl = (slice(r * h, (r + 1) * h), slice(c * w, (c + 1) * w))
        rgb[sl] = col
        spec[sl] = sp[..., None]
        hgt[sl] = h_
        sh_cast[sl] = cast
    if on:
        nm, shade, ao = _relief(hgt, (4.0, 4.2), D)
        rgb = rgb * (shade * sh_cast)[..., None]
        ao = ao * (0.55 + 0.45 * sh_cast)
    else:
        nm, ao = None, None
    put("bld_door.dds", np.clip(rgb, 0, 1))
    put("s_bld_door.dds", spec)
    bump = "flat_nm.dds"
    if on:
        put("n_bld_door.dds", nm, normal=True)
        bump = "n_bld_door.dds"
    if keep is not None:
        keep.update(rgb=np.clip(rgb, 0, 1), spec=spec, nm=nm, ao=ao)
    return {"shader": SHADERS["bump"], "kind": "bump", "detail": "door atlas", "source": "procedural",
            "slots": {"sBase": "bld_door.dds", "sSpec": "s_bld_door.dds", "sBump": bump},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "specular": [0.6] * 3, "specular_power": 40}


def mist(tex, put, length_m=800.0):
    """Hill fog (pipeline/horizon.py, Mist_*): a see-through sheet, clear at the bottom of the map (the
    cloud base) and thickening upwards, with soft patches along it. Alpha is the opacity of ONE shell;
    several are stacked. Needs alpha blending in the exporter (kind "blend"), which is not yet proven."""
    W, H = 1024, 128
    rng = np.random.default_rng(23)
    n = texgen.noise((1, W), (length_m, 1.0), rng, f_lo=1.0, f_hi=10, beta=1.6)[0]
    n = (n - n.min()) / max(np.ptp(n), 1e-9)
    up = np.linspace(1.0, 0.0, H)[:, None]                                # row 0 is v = 1 (well inside the cloud)
    edge = 0.15 + 0.35 * n[None, :]                                       # where the base sits wanders along the hill
    a = np.clip((up - edge * 0.6) / 0.5, 0, 1) ** 1.5 * (0.32 + 0.10 * n[None, :])
    a[-2:] = 0
    rgb = np.ones((H, W, 3)) * np.array([232, 236, 240]) / 255.0
    put("mist.dds", np.dstack([rgb, a]), coverage=False)
    put("s_mist.dds", np.zeros((4, 4, 3)), reflect=0.0)
    return {"shader": SHADERS["bump"], "kind": "blend", "detail": "hill fog", "source": "procedural",
            "slots": {"sBase": "mist.dds", "sSpec": "s_mist.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1 / length_m, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "specular": [0.0] * 3, "specular_power": 1}


HEDGE_EDGE_M = (8.0, 1.0)   # length and height of the hedge fringe strip (scenery.py draws it this tall)


def hedge_edge(tex, put, length_m=HEDGE_EDGE_M[0], height_m=HEDGE_EDGE_M[1], keep=None):
    """Leafy top fringe of a hedge as a cut-out strip, seamless along its length, from scanned leaves
    (pipeline/leafart.py): solid in the lowest part (inside the hedge), ragged sprays and long shoots above.
    v16q: a 4 m strip of flat oval leaves, 0.65 m tall."""
    import leafart
    import texbudget
    cfg = texbudget.load()
    fw, fh = (int(v) for v in cfg["settings"].get("hedge_edge_px", [2048, 256]))   # texture_budget: [4096, 512]
    rgba = leafart.fringe(fw, fh, length_m, height_m, np.random.default_rng(17))
    pf = (cfg["settings"].get("photo_fill") or {}).get("hedge_edge")             # T-113 round 2 (config/materials.yaml)
    if pf and pf.get("enabled", True):
        f_ = fw / 4096.0                                                  # the numbers are for hedge_edge_px [4096, 512]
        pf = {**pf, **{k_: float(pf[k_]) * f_ for k_ in ("scale", "keep_px") if k_ in pf}}
        rgba = photo_fill(rgba, pf, seed=17)
    g = (cfg["settings"].get("leaf_grade") or {}).get("hedge_edge")
    if g:
        rgba = materials_json.calibrate(rgba, g, rgba[..., 3] >= ALPHA_REF / 255)
    fs_ = cfg["settings"].get("hedge_edge_shade")                                 # T-113 round 3 (photo_fringe_shade)
    if fs_ and fs_.get("enabled", True):
        # the strip's foot in the hedge's own shade: where a tall hedge's fringe hangs over its face (sink up to 0.72 m)
        # its lower part stood out as a lit band above the darker face (33,300 R); the sprays against the sky keep their
        # light. Darkened by `dark` at v 0, eased to none at to_v (image row 0 is the top, v 1)
        v_ = 1.0 - (np.arange(fh) + 0.5) / fh
        t_ = np.clip(v_ / float(fs_.get("to_v", 0.7)), 0.0, 1.0)
        k_ = 1.0 - float(fs_.get("dark", 0.4)) * (1.0 - t_ * t_ * (3 - 2 * t_))
        rgba = rgba.copy()
        rgba[..., :3] *= k_[:, None, None]
    put("hedge_edge.dds", rgba)
    if keep is not None:
        keep["rgba"] = rgba
    return {"shader": SHADERS["bump"], "kind": "cutout", "detail": "hedge fringe",
            "source": "leaf scans" if leafart.have_photos() else "procedural",
            "slots": {"sBase": "hedge_edge.dds", "sSpec": "s_leaf.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1 / length_m, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "alpha_ref": ALPHA_REF, "specular": [0.08] * 3, "specular_power": 8}


def brand_atlas(put, PS=None, m=None):
    """Branding panels (pipeline/branding.py, config/branding.yaml): logos on their band colour and painted lettering
    as one alpha-tested atlas, material bld_brand. Legacy cut-out entry; with PS/m (pbr.scenery) also the
    L2IBLSTANDARD document: the albedo with the alpha test, matt vinyl and paint (roughness m.roughness, ESTIMATED)."""
    import branding
    rgba, _uv = branding.atlas()
    put("bld_brand.dds", rgba)
    put("s_bld_brand.dds", np.full((64, 64, 3), 0.25))
    e = {"shader": SHADERS["bump"], "kind": "cutout", "detail": "branding atlas", "source": "assets/branding (SOURCES.md)",
         "slots": {"sBase": "bld_brand.dds", "sSpec": "s_bld_brand.dds", "sBump": "flat_nm.dds"},
         "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
         "alpha_ref": ALPHA_REF, "specular": [0.2] * 3, "specular_power": 16}
    doc = None
    if m is not None:
        put("smc_bld_brand_Alba.dds", rgba)
        r = float(m.get("roughness", 0.7))
        put("smc_bld_brand_Mr.dds", np.dstack([np.zeros((64, 64)), np.full((64, 64), r), np.zeros((64, 64))]))
        put("smc_bld_brand_Aos.dds", np.dstack([np.full((64, 64), float(PS.get("specular_map", 0.5))), np.ones((64, 64)),
                                                np.zeros((64, 64))]))
        tex = {"albedo": "smc_bld_brand_Alba", "aospec": "smc_bld_brand_Aos", "mr": "smc_bld_brand_Mr", "normal": "flat_nm"}
        doc = materials_json.standard_json("bld_brand", tex, PS, m, cutout=True)
    return e, doc


def sign_atlas(out_dir, put, scale=1):
    """Road sign faces (pipeline/signs.py drew them into build/<section>/sign_atlas.png): one cut-out
    atlas, DXT5 so the shapes (triangles, discs, octagons, flag points) come from the alpha. Faces are
    retroreflective sheeting: a little more specular than paint. scale (settings.sign_atlas_scale, texture budget
    tier 2): the same atlas drawn larger by the scenery build (sign_atlas_x<k>.png, same UVs)."""
    src = out_dir / f"sign_atlas_x{int(scale)}.png"
    if int(scale) <= 1 or not src.exists():
        if int(scale) > 1:
            print(f"  road_signs: {src.name} missing (scenery built before the switch): the x1 atlas")
        src = out_dir / "sign_atlas.png"
    img = np.asarray(Image.open(src).convert("RGBA"), float) / 255
    put("road_signs.dds", img)
    put("s_road_signs.dds", np.full((64, 64, 3), 0.3))
    return {"shader": SHADERS["bump"], "kind": "cutout", "detail": "road sign atlas", "source": "pipeline/sign_faces.py",
            "slots": {"sBase": "road_signs.dds", "sSpec": "s_road_signs.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "alpha_ref": ALPHA_REF, "specular": [0.3] * 3, "specular_power": 24}


def corner_board_atlas(out_dir, put):
    """The TT corner boards (pipeline/corner_boards.py drew them into build/<section>/corner_board_atlas.png): one
    cut-out atlas (the boards' rounded corners), printed sheeting: as the road signs."""
    img = np.asarray(Image.open(out_dir / "corner_board_atlas.png").convert("RGBA"), float) / 255
    put("corner_boards.dds", img)
    put("s_road_signs.dds", np.full((64, 64, 3), 0.3))
    return {"shader": SHADERS["bump"], "kind": "cutout", "detail": "TT corner board atlas", "source": "pipeline/corner_boards.py",
            "slots": {"sBase": "corner_boards.dds", "sSpec": "s_road_signs.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "alpha_ref": ALPHA_REF, "specular": [0.25] * 3, "specular_power": 20}


def crowd_atlas(put):
    """Race-day life (pipeline/crowds.py): people, vehicles, tents, flags and sheep in one cut-out
    atlas, our own drawings. Vehicles and tents are drawn near-white and tinted by vertex colour."""
    import crowds
    put("crowd.dds", crowds.atlas())
    put("s_crowd.dds", np.full((64, 64, 3), 0.10))
    return {"shader": SHADERS["bump"], "kind": "cutout", "detail": "crowd atlas", "source": "pipeline/crowds.py",
            "slots": {"sBase": "crowd.dds", "sSpec": "s_crowd.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "alpha_ref": ALPHA_REF, "specular": [0.12] * 3, "specular_power": 12}


_FLAG_FRAMES = []


def flag_frames(put, phase=0):
    """Flying flags (pipeline/flags.py): the frames of a looping animated texture, flag_anim00.dds ..
    flag_animNN.dds. The material points at frame 00; windows/export_gmt.py sets the animation from `anim`,
    starting the loop `phase` quarters in (flag_anim_p0..p3 share the frames, written once)."""
    import flags
    c = flags.config()
    if not _FLAG_FRAMES:
        fr = flags.frames(c)
        for k, f in enumerate(fr):
            put(f"{flags.MAT}{k:02d}.dds", f)
        put("s_flag_anim.dds", np.full((64, 64, 3), 0.15))
        _FLAG_FRAMES.append(len(fr))
    n = _FLAG_FRAMES[0]
    return {"shader": SHADERS["bump"], "kind": "cutout", "detail": "flying flags, animated", "source": "pipeline/flags.py",
            "slots": {"sBase": f"{flags.MAT}00.dds", "sSpec": "s_flag_anim.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "alpha_ref": ALPHA_REF, "specular": [0.15] * 3, "specular_power": 16,
            "anim": {"frames": n, "fps": float(c["anim_fps"]), "start": (int(phase) * n) // flags.PHASES}}


_WAVE_FRAMES = []


def marshal_wave(put):
    """Flag-waving marshals (pipeline/crowds.py WAVE_MAT; tools/render_marshals.py): a flip-book like the flying flags,
    marshal_wave00.dds .. marshal_waveNN.dds, each frame the 4 wavers side by side, played in a loop (GMT texture
    animation, Cycle; windows/export_gmt.py writes the game's frame names, windows/gmt_anim_fix.py the frame count).
    The wavers' loops are offset inside the frames, so one material serves every phase. config/crowds.yaml
    marshals.wave (fps)."""
    import crowds
    if not _WAVE_FRAMES:
        fr = crowds.wave_frames()
        for k, f in enumerate(fr):
            put(f"{crowds.WAVE_MAT}{k:02d}.dds", f)
        put("s_marshal_wave.dds", np.full((64, 64, 3), 0.10))
        _WAVE_FRAMES.append(len(fr))
    n = _WAVE_FRAMES[0]
    fps = float((crowds.marshal_cfg().get("wave") or {}).get("fps", 12.0))
    return {"shader": SHADERS["bump"], "kind": "cutout", "detail": "flag-waving marshals, animated", "source": "tools/render_marshals.py",
            "slots": {"sBase": f"{crowds.WAVE_MAT}00.dds", "sSpec": "s_marshal_wave.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "alpha_ref": ALPHA_REF, "specular": [0.12] * 3, "specular_power": 12,
            **({"anim": {"frames": n, "fps": fps, "start": 0}} if n > 1 else {})}


def wire_fence(tex, put, post_m=2.5, height_m=1.1, post=None):
    """Post-and-wire stock fence as one cut-out strip: u in metres along (one post per post_m),
    v 0 at the foot (-0.2 m buried) to 1 at the top. Five strands, top one barbed. `post`: settings.wire_fence_post
    (T-116 photo_fence_posts; None = the drawn brown post, as 0.40.18): the post's colour from a CC0 timber photo."""
    W, H = 512, 256
    rng = np.random.default_rng(31)
    a = np.zeros((H, W))
    rgb = np.zeros((H, W, 3))
    vz = lambda z: int(round((1 - (z + 0.2) / (height_m + 0.2)) * (H - 1)))   # metres above ground -> row
    pw = int(W * 0.11 / post_m)                                                # 11 cm post
    x0 = W // 2 - pw // 2
    grain = 0.85 + 0.15 * rng.standard_normal((H, pw)).cumsum(0) / np.sqrt(H)
    a[:, x0:x0 + pw] = 1
    rgb[:, x0:x0 + pw] = np.array([0.42, 0.35, 0.27])[None, None] * grain[..., None]
    if post:                                                                   # T-116: weathered timber from a photo
        rgb[:, x0:x0 + pw] = wire_post(post, pw, H, height_m + 0.2)
    rgb[:, x0:x0 + 2] *= 0.7                                                   # shaded edge
    for i, z in enumerate((0.25, 0.48, 0.70, 0.90, 1.05)):
        r = vz(z) + (np.sin(np.linspace(0, 2 * np.pi, W)) * 1.5).astype(int)   # slight sag
        for x in range(W):
            for dy in (0, 1):
                a[r[x] + dy, x] = 1
                rgb[r[x] + dy, x] = 0.55 if dy == 0 else 0.38
        if i == 4:                                                             # barbs every ~12 cm
            for x in range(0, W, int(W * 0.12 / post_m)):
                a[r[x] - 3:r[x] + 5, x:x + 2] = 1
                rgb[r[x] - 3:r[x] + 5, x:x + 2] = 0.45
    put("fence_wire.dds", np.dstack([rgb, a]))
    put("s_fence_wire.dds", np.full((32, 32, 3), 0.1))
    return {"shader": SHADERS["bump"], "kind": "cutout", "detail": "wire fence", "source": "procedural",
            "slots": {"sBase": "fence_wire.dds", "sSpec": "s_fence_wire.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1 / post_m, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "alpha_ref": ALPHA_REF, "specular": [0.1] * 3, "specular_power": 10}


def wire_post(P, pw, H, height_m):
    """T-116 photo_fence_posts: the post column (pw x H texels, height_m tall) of the wire-fence strip from a CC0 timber
    scan (P: settings.wire_fence_post {set, board or x0, colour, chroma, contrast, round}): one board of the tile between
    its lap lines (`board`, its index in source.json edges_m) or an 11 cm strip from x0 metres, squeezed to the post, its
    grain vertical, brightness normalised to mean 1 with `chroma` of
    its own colour, times `colour` (stored 0..1, sRGB, as the drawn post's: the films' weathered grey), and a round post's light across its width
    (`round`: the lit face to the shaded side, mean 1)."""
    folder = CC0 / P["set"]
    meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
    tile = float(meta["tile_m"])
    img = Image.open(folder / "albedo.jpg").convert("RGB")
    n = img.size[0]
    px = n / tile
    e = meta.get("edges_m")
    if e and "board" in P:                       # one whole board's face between its lap lines (tools/board_tile.py)
        k = int(P["board"])
        a_, b_ = float(e[k]), float(e[k + 1])
        a_, b_ = a_ + 0.006, b_ - 0.004
    else:
        a_ = float(P.get("x0", 0.3))
        b_ = a_ + 0.11
    crop = img.crop((int(a_ * px), 0, int(b_ * px), int(min(height_m, tile) * px)))
    g = np.asarray(crop.resize((pw, H), Image.LANCZOS), float) / 255
    W3 = np.array([0.2126, 0.7152, 0.0722])
    L = g @ W3
    g = g / max(float(L.mean()), 1e-6)
    Lm = (g @ W3)[..., None]
    g = Lm + float(P.get("chroma", 0.3)) * (g - Lm)
    g = 1 + float(P.get("contrast", 1.0)) * (g - 1)
    t = (np.arange(pw) + 0.5) / pw
    r = float(P.get("round", 0.25))
    shade = 1 + r * np.cos(np.pi * (t - 0.35))                                 # lit a little left of centre
    shade = shade / shade.mean()
    return np.clip(g * shade[None, :, None] * np.array(P.get("colour", [0.40, 0.38, 0.35]), float)[None, None], 0, 1)


def heras_fence(put, panel_m=3.5):
    """Temporary mesh fence panels (Heras type) as one see-through cut-out strip (0.19.0; review-v0.18.0 finding 8: the
    opaque fence_mesh read as a solid grey sheet at Creg-ny-Baa, where the 2023 film sees through the panels). u: one
    panel per panel_m (the board UVs of Scenery._wall: metres along the run), v: 0 at the ground, 1 at the top. A
    galvanised tube frame (top, bottom about 0.1 m up on its feet, and both ends) round welded mesh, vertical wires about
    75 mm apart, horizontal about 225 mm. ESTIMATED: every size (no panel measured); the alpha coverage is kept down
    the mip chain (put coverage=True), so the mesh still reads as a faint grey screen at distance."""
    W, H = 512, 256
    rng = np.random.default_rng(37)
    a = np.zeros((H, W))
    rgb = np.full((H, W, 3), 0.60) * np.array([0.98, 1.0, 1.02])
    px_m = W / panel_m
    row = lambda v: int(round((1 - v) * (H - 1)))         # noqa: E731  v (0 ground .. 1 top) -> row
    # mesh between the frame tubes
    top_r, bot_r = row(0.985), row(0.07)
    for x in np.arange(0, W, 0.075 * px_m):
        a[top_r:bot_r, int(x):int(x) + 2] = 1
    for v in np.arange(0.07, 0.985, 0.225 / 1.8):
        r = row(v)
        a[r:r + 2, :] = 1
    # frame: 40 mm tube, drawn a little heavier (6 px) so it holds from a distance
    t = max(3, int(round(0.04 * px_m)))
    a[max(0, top_r - t // 2):top_r + t // 2 + 1, :] = 1
    a[bot_r - t // 2:bot_r + t // 2 + 1, :] = 1
    a[top_r:bot_r, :t] = 1
    a[top_r:bot_r, W - t:] = 1
    shade = 0.92 + 0.08 * rng.standard_normal((H, W)).clip(-2, 2) / 2
    rgb = rgb * shade[..., None]
    rgb[:, :t] *= 0.85                                      # the tube ends darker (couplers, weathering)
    rgb[:, W - t:] *= 0.85
    put("fence_heras.dds", np.dstack([np.clip(rgb, 0, 1), a]))
    put("s_fence_heras.dds", np.full((32, 32, 3), 0.25))
    return {"shader": SHADERS["bump"], "kind": "cutout", "detail": "temporary mesh fence panels", "source": "procedural",
            "slots": {"sBase": "fence_heras.dds", "sSpec": "s_fence_heras.dds", "sBump": "flat_nm.dds"},
            "uv": {k: [1 / panel_m, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
            "alpha_ref": ALPHA_REF, "specular": [0.25] * 3, "specular_power": 20}


def road_age_tones(cfg):
    """Mean colour (0-1) of each repair material: a share of the road colour it lies on (settings.road_age_tone,
    config/materials.yaml). None when the setting is absent: the old fixed tones (near-black seal)."""
    t = (cfg.get("settings") or {}).get("road_age_tone")
    if not t:
        return None
    mats = cfg.get("materials") or {}
    col = lambda m: np.asarray(mats[m]["colour"], float) / 255.0   # noqa: E731
    road, fresh = col(t.get("road", "road_asphalt")), col(t.get("fresh", "tarmac_fresh"))
    return {"age_patch_new": road * float(t["patch_new"]), "age_patch_old": road * float(t["patch_old"]),
            "age_seal": road * float(t["seal"]), "age_seal_joint": fresh * float(t["joint"])}


def road_age_textures(tex, put, reflect=0.03, tones=None):
    """Textures for pipeline/road_age.py, drawn here (ours):
    age_covers        1024 x 256 atlas of four cells: square manhole, round manhole in a square surround,
                      gully grate, small valve cover (cast iron, worn bright on the raised pattern)
    age_patch_new/old saw-cut repair tarmac, 2 m tile (new: darker and blacker; old: barely darker than the road)
    age_seal          bitumen over-banding / crack seal, 1 m tile, glossy black
    age_seal_joint    the same seal for the joints at the ends of fresh surfacing (toned to the fresh tarmac)
    tones: road_age_tones(cfg); given, the repairs and seals take those mean colours (old repairs, not black tar;
    Chris, 12 Dec, review-v16u finding 3) and keep their grain and sand.
    age_rubber_light/dark  tyre rubber: streaks along u (the direction of travel), alpha-tested"""
    out = {}
    N = 256
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N
    rng = np.random.default_rng(4242)
    atlas = np.zeros((N, 4 * N, 3))
    spec = np.zeros((N, 4 * N, 3))
    iron = np.array([0.20, 0.20, 0.21])
    rust = np.array([0.36, 0.24, 0.16])
    grime = texgen.noise((N, N), (1.0, 1.0), rng, f_lo=3, f_hi=40, beta=1.4)
    for cell in range(4):
        col = np.ones((N, N, 3)) * iron * (1 + 0.08 * grime[..., None])
        sp = np.full((N, N), 0.25)
        if cell in (0, 3):           # square cover: frame, then a raised chequer pattern
            frame = (np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) < 0.07)
            k = 14 if cell == 0 else 8
            chk = ((np.floor(xx * k) + np.floor(yy * k)) % 2 == 0) & ~frame
            col[chk] *= 1.45                                  # polished tops of the pattern
            sp[chk] = 0.55
            col[frame] = iron * 0.9
            gap = np.abs(np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) - 0.07) < 0.008
            col[gap] = 0.06
            if cell == 3:
                col[(np.abs(xx - 0.5) < 0.2) & (np.abs(yy - 0.5) < 0.04)] = 0.05   # lifting slot
        elif cell == 1:              # round cover in a square of newer, darker tarmac
            r = np.hypot(xx - 0.5, yy - 0.5)
            col[:] = np.array([0.24, 0.24, 0.24]) * (1 + 0.1 * grime[..., None])
            disc = r < 0.40
            ring = (r > 0.40) & (r < 0.45)
            col[ring] = iron * 0.85
            col[np.abs(r - 0.40) < 0.006] = 0.05
            ang = np.arctan2(yy - 0.5, xx - 0.5)
            pat = disc & (((r * 22) % 1 < 0.45) | ((ang * 6 / np.pi) % 1 < 0.12))
            col[disc] = iron
            col[pat] *= 1.5
            sp[pat] = 0.55
        else:                        # gully grate: frame and slots across (u = along the kerb)
            frame = (np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) < 0.09)
            slots = ~frame & ((xx * 9) % 1 < 0.55) & (np.abs(yy - 0.5) < 0.38)
            col[slots] = 0.03
            col[frame] *= 1.2
            sp[slots] = 0.05
        col = col * (1 + 0.06 * texgen.noise((N, N), (1.0, 1.0), rng, f_lo=30, beta=0.6))[..., None]
        edge_rust = np.clip(0.5 - np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) * 8, 0, 1) * np.clip(grime, 0, 1) * 0.5
        col = col * (1 - edge_rust[..., None]) + rust * edge_rust[..., None]
        atlas[:, cell * N:(cell + 1) * N] = np.clip(col, 0, 1)
        spec[:, cell * N:(cell + 1) * N] = sp[..., None]
    put("age_covers.dds", atlas, reflect=reflect)
    put("s_age_covers.dds", spec)
    out["age_covers"] = {"shader": SHADERS["bump"], "kind": "bump", "detail": "road age: covers atlas", "source": "procedural",
                         "slots": {"sBase": "age_covers.dds", "sSpec": "s_age_covers.dds", "sBump": "flat_nm.dds"},
                         "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")}, "reflect": reflect,
                         "specular": [0.35] * 3, "specular_power": 24}
    # repair tarmac: the same chip grain as the road, darker
    n = 512
    g = texgen.DETAIL["tarmac_grain"]((n, n), (2.0, 2.0), np.random.default_rng(77))
    nm = normal_from_height(g["height"], (2.0, 2.0), 1.0)
    put("n_age_patch.dds", nm, normal=True)
    for name, lum, warm in (("age_patch_new", 0.20, 0.0), ("age_patch_old", 0.29, 0.01)):
        rgb = g["rgb"] / g["rgb"].reshape(-1, 3).mean(0) * lum * np.array([1.0 + warm, 1.0, 1.0 - warm])
        if tones:
            rgb = g["rgb"] / g["rgb"].reshape(-1, 3).mean(0) * tones[name] * np.array([1.0 + warm, 1.0, 1.0 - warm])
        put(f"{name}.dds", np.clip(rgb, 0, 1), reflect=reflect)
        put(f"s_{name}.dds", np.full((64, 64, 3), 0.18))
        out[name] = {"shader": SHADERS["bump"], "kind": "bump", "detail": "road age: repair tarmac", "source": "procedural",
                     "slots": {"sBase": f"{name}.dds", "sSpec": f"s_{name}.dds", "sBump": "n_age_patch.dds"},
                     "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")}, "reflect": reflect,
                     "specular": [0.2] * 3, "specular_power": 16}
    # bitumen seal: near-black, glossy, with sand blinding
    m = 256
    sand = texgen.noise((m, m), (1.0, 1.0), np.random.default_rng(5), f_lo=60, beta=0.4) > 1.6
    rgb = np.full((m, m, 3), 0.055) * (1 + 0.15 * texgen.noise((m, m), (1.0, 1.0), np.random.default_rng(6), f_lo=4, f_hi=30)[..., None])
    rgb[sand] = 0.22
    put("s_age_seal.dds", np.full((32, 32, 3), 0.55))
    for name in ("age_seal", "age_seal_joint"):
        c = rgb if not tones else rgb / rgb.reshape(-1, 3).mean(0) * tones[name]
        put(f"{name}.dds", np.clip(c, 0, 1), reflect=reflect)
        out[name] = {"shader": SHADERS["bump"], "kind": "bump", "detail": "road age: bitumen seal", "source": "procedural",
                     "slots": {"sBase": f"{name}.dds", "sSpec": "s_age_seal.dds", "sBump": "flat_nm.dds"},
                     "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")}, "reflect": reflect,
                     "specular": [0.6] * 3, "specular_power": 40}
    # rubber: streaks along u, broken; light = sparse, dark = dense
    r_ = np.random.default_rng(9)
    streak = texgen.noise((n, n), (2.0, 2.0), r_, f_lo=1, f_hi=60, beta=1.2, aniso=(1, 0.06))   # long along u (image x)
    blot = texgen.noise((n, n), (2.0, 2.0), r_, f_lo=0.5, f_hi=6, beta=2.0)
    fine = texgen.noise((n, n), (2.0, 2.0), r_, f_lo=20, f_hi=200, beta=0.8, aniso=(1, 0.04))     # tyre-tread streaks
    for name, thr in (("age_rubber_light", 0.55), ("age_rubber_dark", -0.75)):
        dens = streak * 0.6 + blot * 0.5 + fine * 0.25
        a = (dens > thr).astype(float)
        shade = np.clip(0.22 - 0.05 * np.clip(streak * 0.7 + fine * 0.3, -1, 1.5), 0.12, 0.28)   # rubber smear, not paint
        rgb = np.repeat(shade[..., None], 3, -1) * np.array([1.0, 1.0, 1.04])
        put(f"{name}.dds", np.dstack([np.clip(rgb, 0, 1), a]))
        put("s_age_rubber.dds", np.full((32, 32, 3), 0.3))
        out[name] = {"shader": SHADERS["bump"], "kind": "cutout", "detail": "road age: braking rubber", "source": "procedural",
                     "slots": {"sBase": f"{name}.dds", "sSpec": "s_age_rubber.dds", "sBump": "flat_nm.dds"},
                     "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
                     "alpha_ref": ALPHA_REF, "specular": [0.3] * 3, "specular_power": 24}
    return out


def scenery_pbr_selection(PB):
    """config/materials.yaml pbr.scenery -> {material: its settings} for the materials drawn with the IBL shaders.
    A material is on when it is listed under `materials`, not `enabled: false`, not in `legacy`, and, if its entry
    says `group: vcol` (its look needs vertex colour: ground drift, moor patches, house and wall tints, contact
    darkening), only when `vcol_group` is true; only when its stage group (`group_members`) is in `groups` (14 Dec,
    docs/lighting-test.md); and, when `only` is a non-empty list (the load-crash bisect, 13 Dec), only if it is named
    there. Everything else stays on the legacy shader."""
    PS = (PB or {}).get("scenery") or {}
    if not (PB or {}).get("enabled") or not PS.get("enabled", True):
        return {}
    legacy = set(PS.get("legacy") or [])
    mgl = PS.get("moor_ground_legacy") or {}         # T-029 (17 Dec): the open moor's ground on the legacy shader
    if mgl.get("enabled", False):
        legacy |= set(mgl.get("materials") or [])
    vg = bool(PS.get("vcol_group", False))
    only = set(PS.get("only") or [])   # bisect switch: when set, only these (of those otherwise on) go on IBL
    group_of = materials_json.scenery_group_of(PS)   # staged switch (14 Dec): pbr.scenery.groups
    out = {}
    for k, v in (PS.get("materials") or {}).items():
        v = v or {}
        if k in legacy or not v.get("enabled", True) or (v.get("group") == "vcol" and not vg):
            continue
        if not materials_json.scenery_group_on(group_of[k], PS):
            continue
        if only and k not in only:
            continue
        out[k] = v
    return out


ATLAS_NO_VCOL = ("bld_door", "bld_window", "bld_brand")   # detail atlases on IBL (write_atlas, brand_atlas): no vertex colour


def scenery_vertex_colour_on(name, spec, m, PS):
    """VERTEXCOLOR for an IBL scenery material whose look uses it: vcol drift, or tints per house / species. `spec` is
    its config/materials.yaml `materials` entry, `m` its pbr.scenery.materials entry, PS the pbr.scenery block."""
    m = m or {}
    if name in ATLAS_NO_VCOL:
        return False                     # materials_json.write_atlas writes these without VERTEXCOLOR
    if "vertex_colour" in m:
        return bool(m["vertex_colour"])
    uses = float((spec or {}).get("vcol", 0)) > 0 or name.startswith(("bld_", "tree_bark_")) or m.get("group") == "vcol"
    return bool(PS.get("vertex_colour", True)) and uses


def vertex_colour_ignored(cfg=None):
    """Materials the game draws without their vertex colour: on an IBL shader (pbr.scenery selection) with VERTEXCOLOR
    off. Anything written into their vertex colour (contact darkening, tints) is lost in the game, so the scenery build
    leaves them alone (review-v16v 5, 13 Dec). Read from the same config as the JSONs, so the two cannot drift."""
    if cfg is None:
        cfg = yaml.safe_load((ROOT / "config/materials.yaml").read_text())
    PB = cfg.get("pbr") or {}
    PS = PB.get("scenery") or {}
    mats = cfg.get("materials") or {}
    return {k for k, v in scenery_pbr_selection(PB).items() if not scenery_vertex_colour_on(k, mats.get(k), v, PS)}


# file names a material can write, as patterns with X = its name, maps_of or detail (for --only)
_FILE_FORMS = ("X.dds", "b_X.dds", "s_X.dds", "c_X.dds", "d_X.dds", "n_X.dds", "smc_X_Albr.dds", "smc_X_Alb.dds",
               "smc_X_Alba.dds", "smc_X_Ova.dds", "smc_X_Aos.dds", "smc_X_Mr.dds", "smc_X_Nm.dds")
_ROAD_SHARED = ("smc_road_Rdt.dds", "smc_road_Gr.dds", "smc_road_Bwm.dds", "smc_road_Mdm.dds")


def only_wants(name, spec, only):
    """--only: can material `name` write a DDS whose name contains one of the parts in `only`?"""
    if not only:
        return True
    keys = {name} | {k for k in ((spec or {}).get("maps_of"), (spec or {}).get("detail")) if k}
    files = [f.replace("X", k) for k in keys for f in _FILE_FORMS]
    if (spec or {}).get("uv") == "road":
        files += list(_ROAD_SHARED)
    return any(o in f for o in only for f in files)


def section_dir(section, config=None):
    """build folder of `section` under the course config's workdir (as pipeline/build_track.py writes it)."""
    from project import read
    _cfg, _root, work = read(config)
    return work / "build" / section


def leaf_settings(S, course_cfg):
    """Set the leaf-card drawing switches (pipeline/trees.py, pipeline/leafart.py) as the build draws the atlases: S is
    config/materials.yaml settings (texbudget.load()), course_cfg the course config path (scenery.conifer_form). Shared
    with tests/test_t060_conifer_box.py, which draws cells with them and checks data/atlas_trim.json (T-060)."""
    import trees
    import leafart
    import yaml as _y
    trees.LEAF_ART = bool(S.get("leaf_art", True))
    trees.ATLAS_SCALE = int(S.get("leaf_atlas_scale", 1))     # leaf-card atlases drawn at this many times 512 px a cell
    leafart.FORM_V2[0] = bool(S.get("tree_form_v2", True))   # crowns from a branch skeleton, clusters with windows
    leafart.FORM_V3[0] = bool(S.get("tree_form_v3", False))  # T-015: rounder crowns, the woodland-edge second drawing
    sc_ = (_y.safe_load(Path(course_cfg).read_text(encoding="utf-8")) or {}).get("scenery") or {}
    cf_ = sc_.get("conifer_form") or {}
    co_ = sc_.get("crown_open") or {}
    leafart.OPEN[0] = bool(co_.get("enabled", False))          # T-074: open crowns, whole leaves at the cell's rim
    leafart.OPEN_K.update({k: float(co_[k]) for k in ("gap", "gap_max", "interior", "border") if k in co_})
    leafart.CONIFER_V2[0] = bool(cf_.get("enabled", False))   # T-057: broader, lighter cones (scenery.conifer_form)
    leafart.CONIFER.update({k: float(cf_[k]) for k in ("dense_half_w", "pal_lift") if k in cf_})
    fx_ = S.get("tree_form_v2_fix")
    fx_ = {k: bool(fx_) for k in leafart.V2_FIX} if not isinstance(fx_, dict) else fx_
    leafart.V2_FIX.update({k: bool(fx_.get(k, False)) for k in leafart.V2_FIX})   # review-v0.32.0 4: flowers, bark, stem


def build(section="lap", use_photo=False, only=None, preview=False, cc0=True, config=None):
    """config: the course config the section was built with (None = config/course.yaml)."""
    COURSE_CFG[0] = (Path(config) if config else ROOT / "config/course.yaml")
    if not COURSE_CFG[0].is_absolute():
        COURSE_CFG[0] = (Path.cwd() / COURSE_CFG[0]) if (Path.cwd() / COURSE_CFG[0]).exists() else ROOT / COURSE_CFG[0]
    import texbudget
    cfg = texbudget.load()      # config/materials.yaml with the texture_budget items applied (docs/texture-budget-plan.md)
    print(f"texture budget items on: {', '.join(texbudget.active()) or 'none'}")
    S = cfg["settings"]
    global BC_FIT4
    BC_FIT4 = bool(S.get("bc_multiple_of_4", True))
    global BC_POW2
    BC_POW2 = bool(S.get("bc_pow2", True))
    out_dir = section_dir(section, COURSE_CFG[0])
    names = read_materials(out_dir)
    if not names:
        sys.exit(f"no .mtl files in {out_dir}: run build_track.py {section}"
                 f"{' --config ' + str(config) if config else ''} first")
    tex = out_dir / "textures"
    tex.mkdir(parents=True, exist_ok=True)
    # --only: materials that cannot write a named file keep their old entry (materials.json) and IBL JSON, unmade
    old_entries = {}
    if only and (tex / "materials.json").exists():
        old_entries = json.loads((tex / "materials.json").read_text()).get("materials", {})
    skipped = []
    print(f"textures for {section} -> {tex}" + (f" (only files with: {', '.join(only)})" if only else ""))
    tints = ground_tints()
    gain = float(S.get("albedo_gain", 1.0))
    dmean = float(S["detail_mean"])
    x2 = float(S.get("two_stage_gain", 1.0))              # what the game's two-stage shader multiplies by
    keep_x2 = tuple(S.get("two_stage_keep", []))           # materials left as they were (road paint and edge)
    G = S.get("green_grade")
    use_photo = use_photo or bool(S.get("use_photo", False))
    texgen.STROKES_SOLID[0] = bool(S.get("strokes_solid", True))   # blades as lines, not dots (texgen.strokes)
    leaf_settings(S, COURSE_CFG[0])
    import crowds
    crowds.ATLAS_SCALE = int(S.get("crowd_atlas_scale", 1))   # crowd atlas drawn at this many times 4096 px (UVs unchanged)   # leaf-card atlases drawn at this many times 512 px a cell (UVs unchanged)
    photo_skip = set(S.get("photo_skip", []))
    C0 = dict(cfg.get("cc0") or {}) if cc0 else {}   # committed CC0 scanned sets (assets/cc0); cc0.enabled: false or --no-cc0 = off
    for k_ in [k_ for k_ in (C0.get("details") or {}) if k_ in PROTECTED_DETAILS]:
        sys.exit(f"cc0: detail {k_} is a road surface (tarmac, paint): not switchable here")
    materials_json.GRAIN_AO.clear()
    period = float(S["period_m"])
    sizes = {}

    # The game's shader adds a cube-map reflection scaled by the colour map's alpha (Run 11: with DXT1
    # maps, alpha 1 everywhere, the road mirrored a green environment). So every colour and spec map
    # carries its material's `reflect` as a constant alpha (DXT5); cut-outs keep their own alpha.
    reflect_default = float(S.get("reflect_default", 0.0))
    reflect_on = bool(S.get("reflect_alpha", True))

    srgb_albedo = bool(((cfg.get("pbr") or {}).get("road") or {}).get("albedo_srgb", False))
    # Load-crash fix (13 Dec night, docs/performance.md "Load time, 13 Dec" / docs/pbr-materials.md): the game died loading
    # the first scenery IBL albedo, smc_water_Alb (0.19.1 dump), the one format the road never used: BC1_UNORM_SRGB
    # (DXGI 72). bc3_srgb (default) writes the opaque _Alb maps as the road's own BC3_UNORM_SRGB (DXGI 78, loads since
    # v16a) with alpha 1; dxt1 = plain DXT1 FourCC (stock Loch Drummond's Barriers_Concwall_Alba is one); bc1_srgb = as 0.19.1
    alb_fmt = str(((cfg.get("pbr") or {}).get("scenery") or {}).get("albedo_format", "bc3_srgb"))
    # albedo_dxt1 (15 Dec, texture memory): materials whose opaque _Alb is written as plain DXT1 FourCC (half of BC3) while
    # the rest stay bc3_srgb: a one-material A/B of how the game reads a FourCC albedo's colour space (docs/textures.md
    # "Texture memory: IBL albedo formats"). [] = 0.32.0
    alb_dxt1 = {f"smc_{m_}_Alb.dds" for m_ in (((cfg.get("pbr") or {}).get("scenery") or {}).get("albedo_dxt1") or [])}

    def put(fname, rgb, normal=False, reflect=None, coverage=True):
        if only and not any(o in fname for o in only):
            return
        if fname.endswith("_Alb.dds") and np.asarray(rgb).shape[2] == 3 and alb_fmt != "bc1_srgb":
            if alb_fmt == "dxt1" or fname in alb_dxt1:
                sizes[fname] = write_dds(tex / fname, rgb, normal, coverage=False)
            else:
                sizes[fname] = write_dds(tex / fname, np.dstack([rgb, np.ones(rgb.shape[:2])]), normal, coverage=False,
                                         srgb=srgb_albedo)
            return
        if srgb_albedo and fname.endswith(("_Albr.dds", "_Alb.dds")):   # PBR colour maps: marked sRGB, alpha (roughness) stays as is
            sizes[fname] = write_dds(tex / fname, rgb, normal, coverage=False, srgb=True)
            return
        if fname.endswith("_Alba.dds"):   # PBR cut-out colour: sRGB, alpha-test coverage kept down the mips
            sizes[fname] = write_dds(tex / fname, rgb, normal, coverage=True, srgb=srgb_albedo)
            return
        if fname.startswith("smc_") and not normal:   # PBR data maps: no reflect alpha; alpha (roughness, masks) is data,
            sizes[fname] = write_dds(tex / fname, rgb, normal, coverage=False)   # not a cut-out (v16q rescaled it down the mips)
            return
        if reflect_on and not normal and rgb.shape[2] == 3:
            r_ = reflect_default if reflect is None else float(reflect)
            rgb = np.dstack([rgb, np.full(rgb.shape[:2], r_)])
            sizes[fname] = write_dds(tex / fname, rgb, normal, coverage=False)
            return
        sizes[fname] = write_dds(tex / fname, rgb, normal, coverage=coverage)

    def put_bc5(fname, nm):
        """BC5 normal map for the IBL scenery (pbr.scenery.bc5_normals); returns its name for the JSON."""
        if not (only and not any(o in fname for o in only)):
            sizes[fname] = write_bc5(tex / fname, nm)
        return fname[:-4]

    put("flat_spec.dds", np.zeros((4, 4, 3)))
    put("flat_nm.dds", np.broadcast_to([0.5, 0.5, 1.0], (4, 4, 3)).copy(), normal=True)
    put("white.dds", np.ones((4, 4, 3)))

    details, detail_tile = {}, {}

    def detail(dname):
        """Grain for `dname`: (rgb normalised to mean 1, height, rough, normal map, tile metres)."""
        if dname in details:
            return details[dname]
        d = cfg["details"][dname]
        n = int(d["size"])
        tile = float(d["tile_m"])
        g = None
        # CC0 scanned set from assets/cc0 (config `cc0`), before the private photo grain and the generator
        g, ctile, cao = cc0_detail(dname, C0, n)
        if g is not None:
            tile = ctile
            materials_json.GRAIN_AO[dname] = cao
        if g is None and use_photo and dname not in photo_skip:
            g, ptile = photo_detail(dname, d, (n, n))
            tile = ptile or tile
        src = ("cc0:" + C0["details"][dname]["set"]) if dname in materials_json.GRAIN_AO else ("photo" if g else "procedural")
        if g is None and d["gen"] == "leaf_mass":
            import leafart
            src = "leaf scans" if leafart.have_photos() else "procedural"
        if g is None:
            rng = np.random.default_rng(sum(map(ord, dname)) * 7919)
            g = texgen.DETAIL[d["gen"]]((n, n), (tile, tile), rng, **d.get("args", {}))
        if d.get("luma_only"):
            # Mountain look v2 (13 Dec; evaluation-20261213 item 2): the grain carries brightness only. A photo grain
            # normalised per channel kept its per-texel chroma (moor: mean |R-G| 16, |B-G| 27 of 255, lilac blades over
            # green), which tinted the near ground; the colour belongs to the macro and the vertex colour.
            L = g["rgb"] @ np.array([0.2126, 0.7152, 0.0722])
            g["rgb"] = np.repeat((L / max(L.mean(), 1e-9))[..., None], 3, -1)
        if d.get("even_m"):
            # Against a visible repeat (Chris 11 Dec: "the tarmac grain repeats very quickly"): take out everything
            # in the tile coarser than even_m (blotches a tile wide are what the eye picks up every 2 m), keeping
            # the chips, their contrast and the mean colour exactly. The large-scale variation belongs to the
            # non-repeating layers (the 512 m macro / overlay, the surface kinds, the RoadAge patches).
            L = g["rgb"] @ np.array([0.2126, 0.7152, 0.0722])
            low = texgen.blur(L, float(d["even_m"]) / tile * n)
            g["rgb"] = texgen.norm_rgb(g["rgb"] / np.clip(low / low.mean(), 0.5, 2.0)[..., None])
        nm = g.get("normal")
        if nm is None:
            nm = normal_from_height(g["height"], (tile, tile), float(d.get("normal", 1.0)))
        assert period % tile == 0, f"{dname}: tile {tile} m must divide period_m {period}"
        details[dname] = (g["rgb"], g["rough"], nm, tile, src, g.get("height"))
        return details[dname]

    PB = cfg.get("pbr") or {}
    pbr_road = set(PB.get("road", {}).get("materials", [])) if PB.get("enabled") else set()
    pbr_docs, pbr_shared = {}, {}
    PS = PB.get("scenery") or {}
    pbr_scen = scenery_pbr_selection(PB)

    def vcol_on(name, spec, m):
        return scenery_vertex_colour_on(name, spec, m, PS)
    entries = {}
    macro_done = {}   # maps_of on ground (Mountain look v2): one macro shared by several materials, made once
    t0 = time.time()
    for name in names:
        spec = wear.look_spec(name, cfg["materials"].get(name))   # config/materials.yaml barrier_look (air fences, boards)
        if only and name in old_entries and not only_wants(name, spec, only):
            entries[name] = old_entries[name]
            skipped.append(name)
            continue
        if name in ("veg_crowns", "veg_clusters", "veg_shrubs"):
            if "veg_crowns" not in entries:
                atl = {}
                entries.update(tree_atlases(tex, put, atl, S.get("leaf_grade")))
                for an, rgba in atl.items():
                    if an in pbr_scen and an in names:
                        pbr_docs[an] = materials_json.write_cutout(an, put, rgba, PS, pbr_scen[an],
                                                                   vcol_on(an, None, pbr_scen[an]))
                        entries[an]["pbr"] = "L2IBLSTANDARD"
            continue
        if name == "veg_moor":
            # the Mountain's low plants (Mountain look v2, 13 Dec; pipeline/moorart.py, our own drawing): cut-out cards
            # on the legacy shader, so the clumps keep their vertex colour (ground patch tint, darkened feet)
            import moorart
            a = moorart.atlas(palette=str((C0.get("moor_art") or {}).get("palette", "v2")))
            mp = (C0.get("moor_photo") or {})
            if mp.get("enabled", False):   # re-texture phase 2: cards filled from CC0 plant photos (pipeline/plantphoto.py)
                import plantphoto
                a = plantphoto.apply(a, mp.get("cells"), moorart.CELLS, moorart.CELL, moorart.GRID, moorart.PAD)
            gr = (S.get("leaf_grade") or {}).get(name)
            if gr:
                a = materials_json.calibrate(a, gr, a[..., 3] >= ALPHA_REF / 255)
            put(f"{name}.dds", a)
            put("s_leaf.dds", np.full((64, 64, 3), 0.12))
            entries[name] = {"shader": SHADERS["bump"], "kind": "cutout", "detail": "moor plants",
                             "source": "pipeline/moorart.py" + (" + CC0 plant photos (pipeline/plantphoto.py)" if mp.get("enabled") else ""),
                             "slots": {"sBase": f"{name}.dds", "sSpec": "s_leaf.dds", "sBump": "flat_nm.dds"},
                             "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
                             "alpha_ref": ALPHA_REF, "specular": [0.05] * 3, "specular_power": 6}
            continue
        if name == "veg_hedge":
            # near-field hedgerow plants (14 Dec; pipeline/hedgeart.py, our own drawing with CC0 leaf scans): cut-out cards.
            # Up to 0.32.0 always on the legacy shader, although config/materials.yaml lists veg_hedge in the IBL foliage
            # group (review-v0.32.0 finding 2: legacy plants on IBL hedge faces under IBL crowns). Now as hedge_edge and
            # the tree atlases: L2IBLSTANDARD when pbr.scenery selects it, with VERTEXCOLOR (its `group: vcol`: the tint
            # and darkened feet are vertex colour). Back to legacy: pbr.scenery.legacy [veg_hedge], or enabled: false
            # on its line (then `textures.py lap --only smc_`), or windows/ibl_switch.py --legacy foliage in the game.
            import hedgeart
            gr = (S.get("leaf_grade") or {}).get(name)
            cal = (lambda a: materials_json.calibrate(a, gr, a[..., 3] >= ALPHA_REF / 255)) if gr else None
            # T-125 round 5 (config/materials.yaml photo_hedgerow): the photo's leaves and the plant photos under the
            # drawn hedgerow plants, before the grade; alpha untouched. None = as 0.40.21.
            pfh = (S.get("photo_fill") or {}).get(name)
            pph = (S.get("plant_fill") or {}).get(name)
            if pfh or pph:
                cal0 = cal

                def cal(a, cal0=cal0, pfh=pfh, pph=pph):
                    if pfh:
                        a = photo_fill(a, pfh, seed=sum(map(ord, name)))
                    if pph:
                        a = plant_fill(a, pph, hedgeart.GRID)
                    return cal0(a) if cal0 else a
            keep = {}
            entries[name] = hedgeart.texture_entry(name, put, ALPHA_REF, SHADERS, cal, keep=keep)
            if name in pbr_scen and "rgba" in keep:
                pbr_docs[name] = materials_json.write_cutout(name, put, keep["rgba"], PS, pbr_scen[name],
                                                             vcol_on(name, None, pbr_scen[name]))
                entries[name]["pbr"] = "L2IBLSTANDARD"
            continue
        if name == "shadow_dapple":
            entries[name] = dapple_texture(put)
            continue
        if name == "mist":
            entries[name] = mist(tex, put)
            continue
        if name.startswith("far_land_"):
            # the far land's own colour map, one per Horizon tile (pipeline/farland.py wrote the PNG): the macro layer
            # of a two-stage ground material, under the pasture grain like the near terrain's grass
            import farland
            meta = json.loads((out_dir / "farland/tiles.json").read_text())
            img = np.asarray(Image.open(out_dir / "farland" / f"{name}.png").convert("RGB"), float) / 255.0
            rgb_d, _r, nm, dtile, _s, _h = detail("pasture")
            put("n_pasture.dds", nm, normal=True)
            put("d_pasture.dds", np.clip(rgb_d * dmean, 0, 1), reflect=cfg["details"]["pasture"].get("reflect"))
            put(f"b_{name}.dds", np.clip(img * gain / (dmean * x2), 0, 1), reflect=0.0)
            A, B = [1 / float(meta["sea_m"] if name == "far_land_sea" else meta["tile_m"])] * 2, [1 / dtile] * 2
            entries[name] = {"shader": SHADERS["two_stage"], "kind": "two_stage", "reflect": 0.0,
                             "slots": {"sBase": f"b_{name}.dds", "sBase1": "d_pasture.dds", "sSpec": "flat_spec.dds", "sBump": "n_pasture.dds"},
                             "uv": {"UV_A": A, "UV_B": B, "UV_C": A, "UV_D": B}, "specular": [0.03] * 3, "specular_power": 6,
                             "detail": "pasture", "source": "pipeline/farland.py (Sentinel-2 colours, mapped parcels)"}
            continue
        if name == "far_treeline":
            import farland
            rgba, length_m = farland.treeline()
            put("s_leaf.dds", np.full((64, 64, 3), 0.12))
            put("far_treeline.dds", rgba)
            entries[name] = {"shader": SHADERS["bump"], "kind": "cutout", "detail": "far tree line", "source": "procedural (pipeline/farland.py)",
                             "slots": {"sBase": "far_treeline.dds", "sSpec": "s_leaf.dds", "sBump": "flat_nm.dds"},
                             "uv": {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")},
                             "alpha_ref": ALPHA_REF, "specular": [0.04] * 3, "specular_power": 6}
            continue
        if name == "hedge_edge":
            put("s_leaf.dds", np.full((64, 64, 3), 0.12))
            keep = {}
            entries[name] = hedge_edge(tex, put, keep=keep)
            if name in pbr_scen and "rgba" in keep:
                pbr_docs[name] = materials_json.write_cutout(name, put, keep["rgba"], PS, pbr_scen[name],
                                                             vcol_on(name, None, pbr_scen[name]))
                entries[name]["pbr"] = "L2IBLSTANDARD"
            continue
        if name in ("bld_door", "bld_window"):
            keep = {}
            entries[name] = (doors if name == "bld_door" else windows)(tex, put, keep=keep)
            if name in pbr_scen and "rgb" in keep:
                pbr_docs[name] = materials_json.write_atlas(name, put, keep["rgb"], keep["spec"], PS, pbr_scen[name],
                                                            nm=keep.get("nm"), ao=keep.get("ao"))
                entries[name]["pbr"] = "L2IBLSTANDARD"
            continue
        if name == "bld_brand":
            entries[name], doc_ = brand_atlas(put, PS, pbr_scen.get(name))
            if doc_ is not None:
                pbr_docs[name] = doc_
                entries[name]["pbr"] = "L2IBLSTANDARD"
            continue
        if name == "road_signs":
            entries[name] = sign_atlas(out_dir, put, S.get("sign_atlas_scale", 1))
            continue
        if name == "corner_boards":
            entries[name] = corner_board_atlas(out_dir, put)
            continue
        if name == "crowd":
            entries[name] = crowd_atlas(put)
            continue
        if name == "flag_anim" or name.startswith("flag_anim_p"):
            entries[name] = flag_frames(put, int(name.rsplit("_p", 1)[1]) if "_p" in name else 0)
            continue
        if name == "marshal_wave":
            entries[name] = marshal_wave(put)
            continue
        if name == "fence_wire":
            entries[name] = wire_fence(tex, put, post=S.get("wire_fence_post"))   # T-116 photo_fence_posts (None: as drawn)
            continue
        if name == "fence_heras":
            entries[name] = heras_fence(put)
            continue
        if name.startswith("age_"):
            if name not in entries:
                entries.update(road_age_textures(tex, put, float(cfg.get("settings", {}).get("road_age_reflect", 0.03)),
                                                 road_age_tones(cfg)))
            continue
        if name in ("ad_banner_print", "af_banner_print"):
            entries[name] = banner_print(put)
            continue
        if spec is None and name.startswith(("ad_", "af_ad_")):
            entries[name] = advert(name, tex, put, px=S.get("hoarding_px", [1024, 256]))
            continue
        if name == wear.PAD_MAT:
            entries[name] = race_pad(put)
            continue
        if name == "camp_kit":
            entries[name] = camp_kit_atlas(put)
            continue
        if spec is not None and name == AIR_PRINT_T129 and name in wear.aged_barrier_materials():
            entries[name] = air_fence_print(name, spec, np.clip(target_colour(spec, tints, G) * gain, 0, 1), put,
                                            float(spec.get("reflect", reflect_default)))
            print(f"  {name:18s} printed   T-129      textures.air_print_art", flush=True)
            continue
        if spec is not None and name in wear.aged_barrier_materials():
            rgb_d, _r, _nm, dtile, _src, _h = detail(spec["detail"])
            entries[name] = aged_barrier(name, spec, np.clip(target_colour(spec, tints, G) * gain, 0, 1), rgb_d, dtile, put,
                                         float(spec.get("reflect", reflect_default)))
            print(f"  {name:18s} aged      {spec['detail']:10s} wear.py", flush=True)
            continue
        if spec is None:
            spec = {"shader": "plain"} if is_lamp(name) else cfg["default"]
        kind = spec["shader"]
        e = {"shader": SHADERS[kind], "kind": kind}
        if kind in ("plain", "atlas"):
            e["slots"] = {"sTex0": None}           # export keeps its own flat colour / atlas TGA
            e["uv"] = {k: [1.0, 1.0] for k in ("UV_A", "UV_B", "UV_C", "UV_D")}
            entries[name] = e
            continue
        rgb_d, rough_d, nm, dtile, src, _h = detail(spec["detail"])
        target = np.clip(target_colour(spec, tints, G) * gain, 0, 1)
        level, power = spec.get("spec", [0.1, 10])
        road = spec.get("uv") == "road"
        dname = spec["detail"]
        refl = float(spec.get("reflect", reflect_default))
        e["reflect"] = refl
        put(f"n_{dname}.dds", nm, normal=True)
        if kind == "two_stage":
            # the grain is shared: its alpha is details.<name>.reflect, or the default
            put(f"d_{dname}.dds", np.clip(rgb_d * dmean, 0, 1), reflect=cfg["details"][dname].get("reflect"))
            m = spec["macro"]
            if spec.get("macro_worn") and paint_worn_on():
                # T-041 (worn road paint): line_white / line_yellow take their worn macro while config/track.yaml
                # markings.worn.enabled is on; off = the clean macro of 0.36.0
                m = spec["macro_worn"]
            mt = float(m["tile_m"])
            assert period % mt == 0, f"{name}: macro tile {mt} m must divide period_m {period}"
            # maps_of (the wear layer, Chris 12 Dec): a road material that differs from `maps_of` only in its 512 m
            # wear overlay. It shares that material's legacy maps (b_, s_) and PBR albedo, so it costs one small
            # overlay map (_Ova, about 0.2 MB) instead of about 9 MB. Colour, grain, spec and tile must match.
            tname = spec.get("maps_of") or name
            mspec = cfg["materials"][tname] if tname != name else spec
            if tname != name:
                for k_ in ("detail", "colour", "tint", "tint_mul", "lum", "spec", "reflect", "uv"):
                    assert mspec.get(k_) == spec.get(k_), f"{name}: {k_} differs from maps_of {tname}"
                assert mspec["macro"]["tile_m"] == m["tile_m"], f"{name}: macro tile differs from maps_of {tname}"
            rng = np.random.default_rng(sum(map(ord, tname)) * 104729)
            overlay = None
            if m["gen"] != "road" and tname in macro_done:
                macro, rough_m = macro_done[tname]
            elif m["gen"] == "road":
                shape = tuple(S["road_base_size"])[::-1]
                macro, rough_m = texgen.macro_road(shape, (7.0, mt), rng, kind=mspec["macro"].get("kind", "main"))
                if tname != name:
                    overlay = texgen.macro_road(shape, (7.0, mt), np.random.default_rng(sum(map(ord, name)) * 104729),
                                                kind=m.get("kind", "main"))
            else:
                bs = int(m.get("size", S["base_size"]))   # size: this macro's own resolution (the moor mosaic: 4096)
                kw = {k: v for k, v in m.items() if k not in ("gen", "tile_m", "size", "keep_level")}
                t_ = time.time()
                macro = texgen.MACRO[m["gen"]]((bs, bs), (mt, mt), rng, **kw)
                if time.time() - t_ > 5:
                    print(f"  macro {m['gen']} {bs} px for {tname}: {time.time() - t_:.0f} s", flush=True)
                rough_m = np.full((bs, bs), float(np.mean(rough_d)))
                macro_done[tname] = (macro, rough_m)
            # the game shows base x grain x two_stage_gain: divide it out, so the surface shows `colour`
            # (v16q showed twice it: lime banks, white houses; plan-review-look-pass). Paint keeps its look.
            comp = 1.0 if name.startswith(keep_x2) else x2
            if not road and tname != name and not only:   # a material that now shares maps: its own old ones go, so the
                for f_ in (tex / f"b_{name}.dds", tex / f"s_{name}.dds"):   # export does not copy them (dead MB)
                    f_.unlink(missing_ok=True)
            shared_done = not road and macro_done.get(("written", tname))
            if not shared_done:
                # keep_level (T-041, the worn paint macro): the macro is a multiplier on the clean colour (1 = clean), so
                # it is not scaled to mean 1 and the worn paint comes out darker and dirtier on average, as the films show
                # (and the clean colour is clipped to the map's range first: the paint is kept at twice its colour, which
                # stores as 1.0, so a worn texel must darken from 1.0, or the map's own clipping would hide the wear)
                if m.get("keep_level"):
                    base = macro * np.clip(target / (dmean * comp), 0, 1)
                else:
                    base = macro / macro.reshape(-1, 3).mean(0) * (target / (dmean * comp))
                put(f"b_{tname}.dds", np.clip(base, 0, 1), reflect=refl)
                ss = int(S["spec_size"])
                sm = np.asarray(Image.fromarray((np.clip(1.15 - rough_m, 0, 1) * 255).astype(np.uint8)).resize(
                    (ss, ss if not road else ss * 4)), float) / 255
                put(f"s_{tname}.dds", np.repeat(sm[..., None], 3, -1), reflect=refl)
                if not road:
                    macro_done[("written", tname)] = True
            e["slots"] = {"sBase": f"b_{tname}.dds", "sBase1": f"d_{dname}.dds",
                          "sSpec": f"s_{tname}.dds", "sBump": f"n_{dname}.dds"}
            if road and name in pbr_road:
                if not pbr_shared:   # the road maps every road material shares
                    pbr_shared.update(materials_json.road_detail_maps(put, PB["road"], period))
                ov_, ovr_ = overlay if overlay is not None else (macro, rough_m)
                pbr_docs[name] = materials_json.write_road(
                    name, put, tex, spec, detail(dname), ov_, ovr_, target, PB["road"], period, pbr_shared,
                    albedo_of=tname)
                e["pbr"] = "L2IBLROAD"
            if road:   # OBJ u = 0..1 across the road, v = metres; the grain assumes a 7 m road
                A, B = [1.0, 1 / mt], [7.0 / dtile, 1 / dtile]
            else:
                A, B = [1 / mt, 1 / mt], [1 / dtile, 1 / dtile]
            e["uv"] = {"UV_A": A, "UV_B": B, "UV_C": A, "UV_D": B}
            if name in pbr_scen and not road:
                import bldphoto                        # T-115 round 2 photo_walls_weather: None when the switch is off
                PWW = bldphoto.walls_cfg() if pbr_scen[name].get("standard") else None
                alb_, alb_uv = np.clip(rgb_d * target, 0, 1), None
                if PWW and name in (PWW.get("materials") or []):   # the albedo over the macro tile, weathered (UV_A)
                    alb_, alb_uv = bldphoto.wall_albedo(PWW, name, alb_, dtile, mt), "UV_A"
                pbr_docs[name] = materials_json.write_scenery(
                    name, put, kind, dname, alb_, detail(dname), macro, PS,
                    pbr_scen[name], vcol_on(name, spec, pbr_scen[name]), put_bc5, albedo_uv=alb_uv)
                e["pbr"] = pbr_docs[name]["shader"]
        else:   # bump: one colour texture with the grain baked in
            col = rgb_d * target
            # pattern_tile_m: a pattern laid out in metres over a bigger tile than the detail's (mtn_white_wall: 4 m, its
            # v regions for the road face, back, coping and end blocks; the stone detail tiles every 2 m): the grain is
            # repeated to fill it at the same pixel count, and the UVs scale to the pattern's tile
            ptile = float(spec.get("pattern_tile_m", dtile)) if spec.get("pattern") else dtile
            if ptile != dtile:
                reps = max(1, int(round(ptile / dtile)))
                big = np.tile(rgb_d, (reps, reps, 1))
                hh_, ww_ = rgb_d.shape[:2]
                rgb_p = big.reshape(hh_, reps, ww_, reps, 3).mean((1, 3))
                p = pattern(spec["pattern"], rgb_p, (ptile, ptile), spec)
                col = p if p is not None else rgb_p * target
            elif spec.get("pattern"):
                p = pattern(spec["pattern"], rgb_d, (dtile, dtile), spec)
                col = p if p is not None else col
            sm = np.clip(1.15 - rough_d, 0, 1)
            # map_px / spec_px (texture_budget mtn_wall_trim, spec_trim; 14 Dec, review-v0.21.0 5): this material's colour
            # and spec maps at most this many pixels a side, drawn at the detail's size and then reduced (box filter),
            # so the UVs and the look stay and only detail finer than the rig can see from the nearest place it is
            # viewed from goes (docs/texture-budget-plan.md section 5c). None = the detail's size, as before.
            col = _cap_px(np.clip(col, 0, 1), spec.get("map_px"))
            sm = _cap_px(sm, spec.get("spec_px"))
            put(f"c_{name}.dds", col, reflect=refl)
            put(f"s_{name}.dds", np.repeat(sm[..., None], 3, -1), reflect=refl)
            e["slots"] = {"sBase": f"c_{name}.dds", "sSpec": f"s_{name}.dds", "sBump": f"n_{dname}.dds"}
            if name in pbr_scen:
                pbr_docs[name] = materials_json.write_scenery(
                    name, put, kind, dname, np.clip(col, 0, 1), detail(dname), None, PS,
                    pbr_scen[name], vcol_on(name, spec, pbr_scen[name]), put_bc5)
                e["pbr"] = "L2IBLSTANDARD"
            B = [1 / ptile, 1 / ptile]
            e["uv"] = {"UV_A": B, "UV_B": B, "UV_C": B, "UV_D": B}
        e["specular"] = [float(level)] * 3
        e["specular_power"] = int(power)
        if float(spec.get("emissive", 0) or 0) > 0:   # legacy Emit_Color (settings.white_paint.fill; windows/export_gmt.py)
            e["emissive"] = [float(spec["emissive"])] * 3
        e["detail"] = dname
        e["source"] = src
        entries[name] = e
        print(f"  {name:18s} {kind:9s} {dname:10s} {src}", flush=True)

    manifest = {"period_m": period, "materials": entries,
                "note": "written by pipeline/textures.py from config/materials.yaml; OBJ UVs are metres "
                        "(road surface: u 0..1 across), each layer = OBJ uv x scale"}
    (tex / "materials.json").write_text(json.dumps(manifest, indent=1))
    n_priv = write_private_sources(tex, entries)
    print(f"private sources: {n_priv} materials made from private/ files ({tex / PRIVATE_SOURCES}; "
          "keep this build out of public releases: tools/release_check.py)")
    # every JSON is rebuilt whatever --only says (only the DDS writes are filtered), so with `--only smc_` the files of
    # materials taken off IBL (pbr.scenery.only / legacy, the bisect) are removed too
    # (never when --only left materials unmade: their JSONs stay as they were)
    materials_json.write_all(out_dir, pbr_docs,
                             prune=not skipped and (not only or any(o.startswith("smc") for o in only)))
    if only:
        print(f"--only: {len(sizes)} DDS files written ({', '.join(sorted(sizes)) or 'none'}); "
              f"{len(skipped)} materials kept from the existing materials.json")
        if not sizes:
            print("WARNING: --only matched no file: check the names (a material, maps_of or detail name part)")
    total = sum(p.stat().st_size for p in tex.glob("*.dds"))
    print(f"textures: {len(list(tex.glob('*.dds')))} DDS files, {total / 2**20:.1f} MB on disk and in video "
          f"memory (DXT1/DXT5 + mips), {len(entries)} materials, {time.time() - t0:.0f} s -> {tex}")
    if preview:
        contact_sheet(tex, entries, details)
    return entries


def contact_sheet(tex, entries, details, cell=256):
    """Each material as the game would show a 4 m x 4 m patch (base x grain), for a quick look."""
    from PIL import ImageDraw
    items = [(n, e) for n, e in entries.items() if e["kind"] in ("two_stage", "bump", "cutout", "blend")]
    cols = 8
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 16)), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)

    def load(fn):
        return np.asarray(Image.open(tex / fn).convert("RGB"), float) / 255

    for i, (n, e) in enumerate(items):
        if e["kind"] == "two_stage":
            b, d = load(e["slots"]["sBase"]), load(e["slots"]["sBase1"])
            sa, sb = e["uv"]["UV_A"], e["uv"]["UV_B"]
            span = 4.0 if sa[0] < 1 else 1.0          # metres shown (road: u is the full width)
            yy, xx = np.mgrid[0:cell, 0:cell] / cell
            if sa[0] >= 1:   # road: across = full width, along 7 m
                ua, va = xx, yy * 7 * sa[1]
                ub, vb = xx * sb[0], yy * 7 * sb[1]
            else:
                ua, va = xx * span * sa[0], yy * span * sa[1]
                ub, vb = xx * span * sb[0], yy * span * sb[1]
            pa = b[(va * b.shape[0]).astype(int) % b.shape[0], (ua * b.shape[1]).astype(int) % b.shape[1]]
            pb = d[(vb * d.shape[0]).astype(int) % d.shape[0], (ub * d.shape[1]).astype(int) % d.shape[1]]
            img = pa * pb
        else:
            cimg = load(e["slots"]["sBase"])
            if n.startswith("ad_"):
                cimg = cimg[:, :]
            img = np.asarray(Image.fromarray((cimg * 255).astype(np.uint8)).resize((cell, cell)), float) / 255
        x0, y0 = (i % cols) * cell, (i // cols) * (cell + 16)
        sheet.paste(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)), (x0, y0 + 16))
        dr.text((x0 + 4, y0 + 2), n, fill=(230, 230, 230))
    sheet.save(tex / "textures_preview.png")
    print(f"preview: {tex / 'textures_preview.png'}")


# ----------------------------------------------------------------------------- fetch (PC)
UA = {"User-Agent": "rf2-mountaincourse-texture-fetch"}


def _get(url, timeout=120):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def fetch(only=None, res="2k", dest=None):
    """Download CC0 photo sets for the details that list `photo:` candidates. First candidate that
    exists wins; if none does, the best Poly Haven keyword match is used. Writes albedo, normal_dx,
    rough and source.json (asset, licence, url, real-world size) per detail."""
    cfg = yaml.safe_load((ROOT / "config/materials.yaml").read_text())
    global PHOTO
    PHOTO = Path(dest) if dest else PHOTO
    PHOTO.mkdir(parents=True, exist_ok=True)
    if not only or "leaves" in only:      # single-leaf scans for the foliage (pipeline/leafart.py)
        for aid in cfg["settings"].get("leaf_sets", []):
            folder = PHOTO / "leaves" / aid
            try:
                if not (folder / "source.json").exists():
                    folder.mkdir(parents=True, exist_ok=True)
                    z = zipfile.ZipFile(io.BytesIO(_get(f"https://ambientcg.com/get?file={aid}_1K-JPG.zip")))
                    for member in z.namelist():
                        for key in ("_Color.", "_Opacity."):
                            if key in member:
                                (folder / f"{aid}{key}jpg").write_bytes(z.read(member))
                    (folder / "source.json").write_text(json.dumps({"source": "ambientCG", "asset": aid, "licence": "CC0",
                                                                    "url": f"https://ambientcg.com/view?id={aid}"}, indent=1))
                print(f"  leaves     <- ambientcg:{aid}")
            except Exception as exc:
                print(f"  leaves     {aid}: {exc}")
    ph_index = None
    for dname, d in cfg["details"].items():
        if only and dname not in only:
            continue
        cands = list(d.get("photo", []))
        if not cands:
            continue
        done = False
        for cand in cands + ["search"]:
            try:
                if cand == "search":
                    if ph_index is None:
                        ph_index = json.loads(_get("https://api.polyhaven.com/assets?t=textures"))
                    kw = [k.lower() for k in d.get("keywords", [])]
                    score = {a: sum(k in (a + " " + " ".join(v.get("tags", []) + v.get("categories", []))).lower()
                                    for k in kw) for a, v in ph_index.items()}
                    best = max(score, key=score.get)
                    if score[best] == 0:
                        break
                    cand = "polyhaven:" + best
                src, aid = cand.split(":", 1)
                folder = PHOTO / dname
                folder.mkdir(parents=True, exist_ok=True)
                if src == "polyhaven":
                    files = json.loads(_get(f"https://api.polyhaven.com/files/{aid}"))
                    info = json.loads(_get(f"https://api.polyhaven.com/info/{aid}"))
                    want = {"albedo": ("Diffuse", "diff"), "normal_dx": ("nor_dx",), "rough": ("Rough", "rough")}
                    for out, keys in want.items():
                        k = next((k for k in keys if k in files), None)
                        if k is None:
                            continue
                        url = files[k][res]["jpg"]["url"]
                        (folder / f"{out}.jpg").write_bytes(_get(url))
                    dims = info.get("dimensions")          # millimetres [w, h]
                    tile = (dims[0] / 1000.0) if dims else None
                    meta = {"source": "Poly Haven", "asset": aid, "licence": "CC0",
                            "url": f"https://polyhaven.com/a/{aid}", "tile_m": tile}
                else:
                    z = zipfile.ZipFile(io.BytesIO(_get(f"https://ambientcg.com/get?file={aid}_{res.upper()}-JPG.zip")))
                    for member in z.namelist():
                        low = member.lower()
                        for key, out in (("_color.", "albedo"), ("_normaldx.", "normal_dx"), ("_roughness.", "rough")):
                            if key in low:
                                (folder / f"{out}.jpg").write_bytes(z.read(member))
                    meta = {"source": "ambientCG", "asset": aid, "licence": "CC0",
                            "url": f"https://ambientcg.com/view?id={aid}", "tile_m": None}
                if not (folder / "albedo.jpg").exists():
                    raise RuntimeError("no colour map in the download")
                (folder / "source.json").write_text(json.dumps(meta, indent=1))
                print(f"  {dname:10s} <- {cand} ({meta['tile_m'] or d['tile_m']} m)")
                done = True
                break
            except Exception as exc:   # try the next candidate
                print(f"  {dname:10s} {cand}: {exc}")
        if not done:
            print(f"  {dname:10s} no photo found; keeps the procedural grain")
    print(f"photos in {PHOTO} (private/, not committed; CC0, credited in docs/textures.md)")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", help="section to texture (lap, pilot, ...) or 'fetch'")
    ap.add_argument("--photo", action="store_true", help="use fetched photos where present")
    ap.add_argument("--only", default=None, help="comma list of details / file name parts")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--no-cc0", action="store_true", help="ignore config `cc0` (scanned sets): generator / photo grain as before")
    ap.add_argument("--dest", default=None, help="fetch: folder to fetch into (default private/photo_textures)")
    ap.add_argument("--config", default=None, help="course config the section was built with (default config/course.yaml): "
                                                   "textures go to <its workdir>/build/<section>/textures")
    a = ap.parse_args(argv)
    only = [o for o in a.only.split(",") if o] if a.only else None
    if a.what == "fetch":
        return fetch(only, dest=a.dest)
    return build(a.what, a.photo, only, a.preview, cc0=not a.no_cc0, config=a.config)


if __name__ == "__main__":
    main()
