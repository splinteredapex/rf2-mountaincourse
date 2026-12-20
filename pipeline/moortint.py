"""The open moor's measured colour pattern on the near terrain (T-029, 17 Dec 2026; docs/far-view.md "The Mountain").

Chris, 17 Dec, after driving 0.36.0: "distant views over the mountain section are far too basic". His stills
(46,284, 48,347, 49,558, 52,122 m) show the hills within 1.5 km of the road as one smooth grey-brown. The near terrain's
moor drew only a made-up pattern (pipeline/vcol.py moor_patches: drifts 18-160 m across, placed by sine waves), while
the far land beyond 1.5 km already carried the measured one (pipeline/farland.py). From orbit the Mountain is anything
but even: dark heather blocks on North Barrule, Clagh Ouyr and Slieau Ouyr, pale straw grass over Snaefell and Beinn y
Phott, green intakes, dark plantations, stream gullies. The 2023 onboard (48,300 m, 52,200 m) shows the same as green
and gold slopes with brown heather.

Here every moor vertex (materials in `materials`, config/materials.yaml `moor_measured`) further than `from_m` from the
course's centre line takes a multiplier from the Sentinel-2 colour under it (16 May 2025, 20 m, data/far_land_colour.png,
as farland.py and fieldtint.py use it): the pixel's colour over the median of the moor round the Mountain road,
`strength` of the way, clipped to `clip`, eased in to full by `to_m` (nearer the road the plants and the made-up drifts
carry the look, and the 20 m pixels there hold the tarmac). SEEN: the colours, measured from orbit, three weeks before
race week. ESTIMATED: strength, clip, the two distances, the reference area.

Distance from the road is to data/course_centreline.csv (committed, BNG), so build_track.py needs nothing new: it
already sets fieldtint.ORIGIN, the build's local origin. Settings: config/materials.yaml `moor_measured`
(enabled: false = the 0.36.0 moor, made-up drifts only).
"""
from __future__ import annotations

import csv
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
CENTRELINE = ROOT / "data/course_centreline.csv"


@lru_cache(maxsize=1)
def settings():
    p = ROOT / "config/materials.yaml"
    if not p.exists():
        return {}
    return yaml.safe_load(p.read_text(encoding="utf-8")).get("moor_measured") or {}


@lru_cache(maxsize=1)
def _road():
    """(N, 2) BNG points of the course centre line and their stations, densified to about 10 m."""
    from scipy.spatial import cKDTree
    rows = list(csv.DictReader(open(CENTRELINE, encoding="utf-8")))
    st = np.array([float(r["station_m"]) for r in rows])
    p = np.array([(float(r["easting"]), float(r["northing"])) for r in rows])
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    pts, sts = [p[:1]], [st[:1]]
    for k, L in enumerate(seg):
        n = max(1, int(np.ceil(L / 10.0)))
        t = (np.arange(1, n + 1) / n)[:, None]
        pts.append(p[k] + (p[k + 1] - p[k]) * t)
        sts.append(st[k] + (st[k + 1] - st[k]) * t[:, 0])
    P, S = np.concatenate(pts), np.concatenate(sts)
    return cKDTree(P), P, S


@lru_cache(maxsize=1)
def _image():
    """The Sentinel-2 colour map (sRGB 0..1), lightly smoothed (one 20 m pixel), with a mask of good pixels."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    import farland
    img = np.asarray(Image.open(farland.COLOUR).convert("RGB"), np.float32) / 255.0
    good = (img.sum(2) > 0.02).astype(np.float32)
    sig = float(settings().get("smooth_px", 0.8))
    if sig > 0:
        w = gaussian_filter(good, sig)
        img = np.stack([gaussian_filter(img[..., c] * good, sig) for c in range(3)], axis=2) / np.maximum(w, 1e-4)[..., None]
        good = (w > 0.3).astype(np.float32)
    return img, good


def sample(e, n):
    """Bilinear Sentinel-2 colour at BNG points (e, n): (N, 3) sRGB 0..1 and (N,) True where the data is good."""
    import farland
    img, good = _image()
    W, S, E, N = farland.BOUNDS
    x = (np.asarray(e, float) - W) / 20.0 - 0.5
    y = (N - np.asarray(n, float)) / 20.0 - 0.5
    h, w = good.shape
    x0 = np.clip(np.floor(x).astype(int), 0, w - 2)
    y0 = np.clip(np.floor(y).astype(int), 0, h - 2)
    fx = np.clip(x - x0, 0, 1)[:, None]
    fy = np.clip(y - y0, 0, 1)[:, None]
    c = (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy
         + img[y0 + 1, x0 + 1] * fx * fy)
    ok = (good[y0, x0] + good[y0, x0 + 1] + good[y0 + 1, x0] + good[y0 + 1, x0 + 1]) > 3.5
    inside = (x >= 0) & (x <= w - 1) & (y >= 0) & (y <= h - 1)
    return c, ok & inside


@lru_cache(maxsize=1)
def reference():
    """The moor's median colour: Sentinel-2 over the ground within ref_m of the road between the stations ref_stations
    (Ramsey hairpin to Creg-ny-Baa by default), on a 40 m grid, leaving out green fields (G over R above ref_max_gr)
    and the darkest pixels (water, plantation shade). (3,) sRGB 0..1."""
    st = settings()
    _, P, S = _road()
    a, b = st.get("ref_stations", [42500, 55500])
    r = float(st.get("ref_m", 1500.0))
    sel = P[(S >= a) & (S <= b)]
    if not len(sel):
        return np.array([0.35, 0.33, 0.27])
    x0, y0 = sel.min(0) - r
    x1, y1 = sel.max(0) + r
    gx, gy = np.meshgrid(np.arange(x0, x1, 40.0), np.arange(y0, y1, 40.0))
    g = np.c_[gx.ravel(), gy.ravel()]
    from scipy.spatial import cKDTree
    d, _ = cKDTree(sel).query(g)
    g = g[d < r]
    c, ok = sample(g[:, 0], g[:, 1])
    c = c[ok]
    lum = c @ np.array([0.2126, 0.7152, 0.0722])
    keep = (c[:, 1] / np.maximum(c[:, 0], 1e-3) < float(st.get("ref_max_gr", 1.25))) & (lum > np.percentile(lum, 10))
    return np.median(c[keep], axis=0) if keep.any() else np.median(c, axis=0)


def reach(tone=False):
    """(from_m, to_m) of the measured pattern's ease-in. near_reach (T-064 moor_far, 20 Dec), when on, brings the
    pattern (and the made-up drifts' hand-over, vcol.colours) nearer the road; the film tone (tone=True) keeps
    from_m / to_m. Off, or tone: from_m, to_m as before."""
    st = settings()
    nr = st.get("near_reach") or {}
    if not tone and nr.get("enabled", False):
        return float(nr.get("from_m", 20.0)), float(nr.get("to_m", 70.0))
    return float(st.get("from_m", 40.0)), float(st.get("to_m", 160.0))


def weight(e, n, tone=False):
    """0 at from_m from the course centre line, easing to 1 at to_m (smoothstep). tone: the film tone's distances
    (reach)."""
    tree, _, _ = _road()
    d, _ = tree.query(np.c_[e, n])
    a, b = reach(tone)
    t = np.clip((d - a) / max(b - a, 1e-6), 0, 1)
    return t * t * (3 - 2 * t)


def tint(material, xy_local):
    """(N,2) local metres -> (N,3) multipliers for a moor material's vertex colour, or None when off, not a listed
    material, or the build's origin is unknown."""
    st = settings()
    if not st.get("enabled", False) or material not in (st.get("materials") or ()) or not len(xy_local):
        return None
    import fieldtint
    if fieldtint.ORIGIN[0] is None:
        return None
    e0, n0 = fieldtint.ORIGIN[0]
    xy = np.asarray(xy_local, float).reshape(-1, 2) + np.array([e0, n0])
    c, ok = sample(xy[:, 0], xy[:, 1])
    rel = c / np.maximum(reference(), 1e-3)
    lo, hi = st.get("clip", [0.55, 1.35])
    rel = np.clip(rel, float(lo), float(hi))
    # luma and chroma separately: luma_k x the brightness difference, chroma_k x the hue and saturation difference
    lum_w = np.array([0.2126, 0.7152, 0.0722])
    lr = np.maximum(rel @ lum_w, 1e-3)
    chroma = rel / lr[:, None]
    k_l, k_c = float(st.get("luma_k", 0.8)), float(st.get("chroma_k", 0.8))
    mul = (1 + k_l * (lr - 1))[:, None] * (1 + k_c * (chroma - 1))
    w = weight(xy[:, 0], xy[:, 1]) * float(st.get("strength", 1.0))
    w = np.where(ok, w, 0.0)
    return 1 + w[:, None] * (mul - 1)


def film_tone(material, xy=None):
    """moor_measured.film_tone[material]: an (r, g, b) multiplier on the moor ground's whole vertex colour, set so the
    offline render (whose grade was fitted to the game's legacy shaders) matches the 2023 film's moor hue and level at
    the ten Mountain viewpoints (docs/far-view.md "The Mountain"). None when off or not listed.

    film_tone_near (T-052, review-v0.37.0 section 4): with xy ((N,2) local metres, as vcol.colours gets them) the warming
    is only this share of itself near the road, rising to the full tone where the measured pattern is full (weight(),
    from_m to to_m from the centre line): an (N,3) array. The verges and the slopes within 160 m of the road read
    ochre and orange in the 0.37.0 renders at the Verandah and the Bungalow, where both films show green grass and
    olive-green to straw; the far slopes do read straw. 1 = the tone everywhere, as 0.37.0."""
    st = settings()
    t = (st.get("film_tone") or {}) if st.get("enabled", False) else {}
    if material not in t:
        return None
    tone = np.asarray(t[material], float)
    k = float(st.get("film_tone_near", 1.0))
    import fieldtint
    if xy is None or k == 1.0 or fieldtint.ORIGIN[0] is None:
        return tone
    w = weight(*(np.asarray(xy, float).reshape(-1, 2) + np.array(fieldtint.ORIGIN[0])).T, tone=True)
    share = k + (1 - k) * np.asarray(w, float).reshape(-1)
    return 1 + (tone - 1)[None, :] * share[:, None]



def rough_settings():
    """config/materials.yaml `rough_grazing` (T-064), or {}."""
    p = ROOT / "config/materials.yaml"
    if not p.exists():
        return {}
    return yaml.safe_load(p.read_text(encoding="utf-8")).get("rough_grazing") or {}


def rough_ground(e, n, mats, out, verge_d=None, st=None):
    """T-064: land cover the map calls field or grass, below the moor line, that Sentinel-2 sees as straw moor ground.

    Review-v0.40.0 (plan 8): the inside of the Gooseneck and the ground up to Guthrie's drew an even lawn green
    (`field`), a park. The 2023 onboard (866.7 s, 41,100 m) shows rough straw grazing with gorse there (hue 50, saturation
    0.27-0.31, R/G 1.04-1.06), and Sentinel-2 (16 May 2025) measures the moor's own colour (107-112, 106-119, 85-90,
    G/R 0.95-1.10) where the pasture across the road is green (73, 99, 66, G/R 1.35). The rule moor_above_m (230 m) leaves
    this ground, at 160-200 m, as field.

    Faces whose material is in `materials`, whose nearest course station lies in one of `stations` ([a, b] m), at least
    `beyond_m` past the road edge (verge_d: (N,) distance past the edge, or None for ground off the corridor), and whose
    Sentinel-2 colour has G/R at or below `max_gr`, become `to` (moor_grass: the moor's look on the same grass surface,
    so the drive is unchanged). (e, n) BNG face centres; mats the map's class; out the materials so far. Returns out."""
    st = rough_settings() if st is None else st
    if not st.get("enabled", False) or not len(out):
        return out
    out = np.asarray(out, dtype=object)
    sel = np.isin(out, tuple(st.get("materials", ("field", "grass_terrain"))))
    if verge_d is not None:
        sel &= np.asarray(verge_d, float) >= float(st.get("beyond_m", 4.9))
    if not sel.any():
        return out
    e, n = np.asarray(e, float), np.asarray(n, float)
    tree, _, S = _road()
    _, k = tree.query(np.c_[e[sel], n[sel]])
    s = S[k]
    win = np.zeros(len(s), bool)
    for a, b in st.get("stations", []):
        win |= (s >= float(a)) & (s <= float(b))
    c, ok = sample(e[sel], n[sel])
    gr = c[:, 1] / np.maximum(c[:, 0], 1e-3)
    hit = win & ok & (gr <= float(st.get("max_gr", 1.15)))
    idx = np.flatnonzero(sel)[hit]
    out[idx] = st.get("to", "moor_grass")
    return out
