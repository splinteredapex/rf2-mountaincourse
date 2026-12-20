"""Procedural, seamlessly tiling texture generators (numpy only).

Every generator works on a periodic grid, so the result tiles with no seam: noise is shaped in
the frequency domain (an inverse FFT is periodic by construction) and cell patterns measure
distances with wrap-around. Each returns a dict with some of:

    rgb     (H, W, 3) linear-ish colour, mean about 1.0 per channel (a multiplier on the tint)
    height  (H, W)    relief for the normal map, in metres
    rough   (H, W)    0 smooth .. 1 rough (specular is derived from it)

`size_m` is the physical size of the tile (width, height) in metres, so features have real sizes.
"""
import numpy as np
from scipy.spatial import cKDTree


def rng_for(name, seed=0):
    return np.random.default_rng(abs(hash((name, seed))) % (2 ** 32) if not isinstance(name, int) else name)


# ----------------------------------------------------------------------------- noise
def noise(shape, size_m, rng, f_lo=0.0, f_hi=None, beta=2.0, aniso=(1.0, 1.0)):
    """Periodic coloured noise, zero mean, unit std. Frequencies in cycles per metre:
    amplitude ~ f^(-beta/2) between f_lo and f_hi (soft edges). aniso stretches features
    (x, y): (1, 4) makes them 4x longer along y."""
    h, w = shape
    fy = np.fft.fftfreq(h, d=size_m[1] / h)[:, None] * aniso[1]
    fx = np.fft.rfftfreq(w, d=size_m[0] / w)[None, :] * aniso[0]
    f = np.sqrt(fx ** 2 + fy ** 2)
    f[0, 0] = 1e9
    amp = f ** (-beta / 2)
    if f_lo:
        amp *= 1 - np.exp(-(f / f_lo) ** 4)
    if f_hi:
        amp *= np.exp(-(f / f_hi) ** 2)
    amp[0, 0] = 0
    spec = amp * np.exp(2j * np.pi * rng.random(amp.shape)) * rng.normal(1, 0.25, amp.shape)
    out = np.fft.irfft2(spec, s=shape)
    return (out - out.mean()) / (out.std() + 1e-12)


def blur(a, px):
    """Periodic gaussian blur, sigma in pixels (per axis allowed)."""
    if np.isscalar(px):
        px = (px, px)
    h, w = a.shape[:2]
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    k = np.exp(-2 * np.pi ** 2 * ((fx * px[0]) ** 2 + (fy * px[1]) ** 2))
    if a.ndim == 3:
        return np.stack([np.fft.irfft2(np.fft.rfft2(a[..., c]) * k, s=(h, w)) for c in range(a.shape[2])], -1)
    return np.fft.irfft2(np.fft.rfft2(a) * k, s=(h, w))


def cells(shape, size_m, n, rng, stretch=(1.0, 1.0), jitter=1.0, rows=None):
    """Periodic Voronoi. Returns F1, F2 (metres, in stretched space) and the cell index per pixel.
    stretch (sx, sy) > 1 squashes cells along that axis (cells become longer along the other).
    rows: lay seeds in rows of this height (metres) for coursed stone and slates."""
    h, w = shape
    W, H = size_m
    if rows:
        nrow = max(1, int(round(H / rows)))
        per = max(1, int(round(n / nrow)))
        ry = (np.arange(nrow)[:, None] + 0.5 + rng.uniform(-0.15, 0.15, (nrow, per)) * jitter) * H / nrow
        rx = (np.arange(per)[None, :] + 0.5 + (np.arange(nrow)[:, None] % 2) * 0.5
              + rng.uniform(-0.3, 0.3, (nrow, per)) * jitter) * W / per
        pts = np.c_[rx.ravel() % W, ry.ravel() % H]
    else:
        pts = rng.random((n, 2)) * [W, H]
    tiled = np.concatenate([pts + [dx * W, dy * H] for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    idx = np.tile(np.arange(len(pts)), 9)
    sx, sy = stretch
    tree = cKDTree(tiled * [sx, sy])
    yy, xx = np.mgrid[0:h, 0:w]
    q = np.c_[(xx.ravel() + 0.5) * W / w * sx, (yy.ravel() + 0.5) * H / h * sy]
    d, i = tree.query(q, k=2, workers=-1)
    return d[:, 0].reshape(shape), d[:, 1].reshape(shape), idx[i[:, 0]].reshape(shape), len(pts)


# Solid strokes (15 Dec 2026; docs/textures.md "Faces pass", the open dotted-blade bug): strokes() drew every blade
# as 10 samples whatever its length, so a blade longer than ~10 px came out as a dotted line (straw: 20-61 px, dots
# 2-6 px apart; grass at 2048 px over 2 m: 41-123 px, dots 4-12 px; moor_face: up to 240 px, dots 24 px). Now one
# sample a pixel, as _blades (moor_tussock). config/materials.yaml settings.strokes_solid (default true); false = the
# dotted strokes as before (the same random draw either way).
STROKES_SOLID = [True]


def strokes(shape, size_m, n, rng, length_m, width_px, angle_sd, colours, weights, lean=0.0, bend=0.3):
    """Painter's-order blades/fibres: n short strokes with random colour from `colours` (K,3) by
    `weights`. Returns rgb (H,W,3), height (H,W) (stroke order = height), coverage (H,W). Each stroke is a
    continuous line (a sample every pixel of its length; STROKES_SOLID)."""
    h, w = shape
    W, H = size_m
    rgb = np.zeros((h, w, 3))
    hgt = np.zeros((h, w))
    cov = np.zeros((h, w))
    k = rng.choice(len(colours), size=n, p=np.asarray(weights) / np.sum(weights))
    x0 = rng.random(n) * w
    y0 = rng.random(n) * h
    L = rng.uniform(*length_m, n) / (W / w)
    ang = np.pi / 2 + lean + rng.normal(0, angle_sd, n)
    curve = rng.normal(0, bend, n)
    shade = rng.uniform(0.75, 1.15, n)
    order = np.argsort(rng.random(n))
    chunk = 20000
    if STROKES_SOLID[0]:                       # keep a chunk's samples about 20000 x 10 whatever the blade length
        chunk = max(500, int(chunk * 10 / max(10, int(np.max(L, initial=0) * 1.2) + 2)))
    for j0 in range(0, n, chunk):
        sl = order[j0:j0 + chunk]
        # one sample a pixel along the blade (a line, not dots); 10 samples whatever the length when off
        steps = max(10, int(np.max(L[sl]) * 1.2) + 2) if STROKES_SOLID[0] else 10
        t = np.linspace(0, 1, steps)
        a = ang[sl][:, None] + curve[sl][:, None] * t[None, :]
        px = x0[sl][:, None] + np.cos(a) * L[sl][:, None] * t[None, :]
        py = y0[sl][:, None] - np.sin(a) * L[sl][:, None] * t[None, :]
        col = colours[k[sl]] * shade[sl][:, None]
        tip = (0.85 + 0.3 * t)[None, :, None]
        for ox in range(-(width_px // 2), width_px - width_px // 2):
            xi = (np.round(px).astype(int) + ox) % w
            yi = np.round(py).astype(int) % h
            rgb[yi, xi] = (col[:, None, :] * tip)
            hgt[yi, xi] = (j0 + np.arange(len(sl)))[:, None] / n + t[None, :] * 0.2
            cov[yi, xi] = 1
    return rgb, hgt, cov


def ellipses(shape, size_m, n, rng, r_m, aspect, colours, weights):
    """Stamped ellipses (leaves, petals) in painter's order. Returns rgb, height, coverage."""
    h, w = shape
    W = size_m[0]
    rgb = np.zeros((h, w, 3))
    hgt = np.zeros((h, w))
    cov = np.zeros((h, w))
    k = rng.choice(len(colours), size=n, p=np.asarray(weights) / np.sum(weights))
    for j in range(n):
        r = rng.uniform(*r_m) / (W / w)
        a = rng.uniform(0, np.pi)
        cx, cy = rng.random() * w, rng.random() * h
        R = int(np.ceil(r)) + 1
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
        u = (xx * np.cos(a) + yy * np.sin(a)) / r
        v = (-xx * np.sin(a) + yy * np.cos(a)) / (r / aspect)
        m = u * u + v * v <= 1
        if not m.any():
            continue
        xi = (int(cx) + xx[m]) % w
        yi = (int(cy) + yy[m]) % h
        vein = 1 - 0.15 * (np.abs(v[m]) < 0.08)
        rgb[yi, xi] = colours[k[j]] * rng.uniform(0.8, 1.15) * vein[:, None]
        hgt[yi, xi] = j / n + 0.3 * (1 - u[m] ** 2 - v[m] ** 2)
        cov[yi, xi] = 1
    return rgb, hgt, cov


def norm_rgb(rgb):
    """Scale so each channel's mean is 1 (the texture becomes a multiplier on the tint)."""
    return rgb / (rgb.reshape(-1, 3).mean(0) + 1e-9)


def mix(a, b, t):
    t = np.clip(t, 0, 1)[..., None] if np.ndim(t) == 2 else t
    return a * (1 - t) + b * t


def c(*hexes):
    """sRGB hex colours -> (K,3) linear-ish 0..1 floats."""
    return np.array([[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] for h in hexes])


# ----------------------------------------------------------------------------- detail generators
def tarmac_grain(shape, size_m, rng, chip_mm=10, binder=0.42, light_chips=0.06, tone_sd=0.13, light_gain=1.7):
    """UK hot-rolled asphalt / surface dressing: packed angular chips in dark binder.
    tone_sd: spread of the chips' brightness; light_gain: how much brighter the light_chips share is (the white
    speckle). The defaults draw the grain of 0.36.0; T-040 (settings.tarmac_grain_t040) lowers both for the road.
    The random draws do not depend on them, so the chips stay where they were."""
    W, H = size_m
    n = int(W * H / (chip_mm / 1000) ** 2 * 0.55)
    f1, f2, idx, npts = cells(shape, size_m, n, rng, jitter=1.0)
    edge = np.clip((f2 - f1) / (chip_mm / 1000 * 0.35), 0, 1)
    tone = rng.normal(1.0, 0.13, npts)
    if tone_sd != 0.13:
        tone = 1.0 + (tone - 1.0) * (tone_sd / 0.13)
    tone[rng.random(npts) < light_chips] *= light_gain
    warm = rng.normal(0, 0.03, npts)
    chip = tone[idx]
    gap = edge ** 0.6
    fine = noise(shape, size_m, rng, f_lo=200, beta=1.0) * 0.06
    lum = binder + (chip - binder) * gap + fine
    rgb = np.stack([lum * (1 + warm[idx]), lum, lum * (1 - warm[idx] * 0.7)], -1)
    height = gap * (chip_mm / 1000) * 0.4 * rng.uniform(0.6, 1.0, npts)[idx]
    rough = 0.55 + 0.35 * gap
    return dict(rgb=norm_rgb(rgb), height=height, rough=rough)


def paint_grain(shape, size_m, rng):
    """Road paint over chips: the chips show through as a faint texture."""
    t = tarmac_grain(shape, size_m, rng, chip_mm=8)
    t["rgb"] = norm_rgb(0.85 + 0.15 * t["rgb"])
    t["height"] = t["height"] * 0.6
    t["rough"] = t["rough"] * 0.7
    return t


def concrete(shape, size_m, rng, slabs_m=None):
    lum = 1 + noise(shape, size_m, rng, f_lo=3, beta=1.6) * 0.06 + noise(shape, size_m, rng, f_lo=80, beta=0.5) * 0.05
    pits = (noise(shape, size_m, rng, f_lo=150, beta=0.2) > 2.6).astype(float)
    lum = lum - pits * 0.25
    height = -pits * 0.002 + noise(shape, size_m, rng, f_lo=40, beta=1.2) * 0.0007
    if slabs_m:
        h, w = shape
        yy, xx = np.mgrid[0:h, 0:w]
        gx = ((xx + 0.5) * size_m[0] / w) % slabs_m
        gy = ((yy + 0.5) * size_m[1] / h) % slabs_m
        joint = (np.minimum(gx, slabs_m - gx) < 0.006) | (np.minimum(gy, slabs_m - gy) < 0.006)
        lum = lum * np.where(joint, 0.6, 1.0)
        height = height - joint * 0.004
    rgb = np.repeat(lum[..., None], 3, -1)
    return dict(rgb=norm_rgb(rgb), height=height, rough=np.full(shape, 0.8))


def grass(shape, size_m, rng, density=1.0, length=(0.03, 0.08), dead=0.12, weeds=0.05, soil_show=0.25, lean=0.0):
    """Grass blades over soil, looking down. dead: share of straw-coloured blades."""
    W, H = size_m
    n = int(W * H * 9000 * density)
    cols = c("3f6a26", "4f7d2c", "5e8a33", "36591f", "75944a", "a39a5c", "8c7f48", "6b8f3a")
    wts = [1.0, 1.2, 0.8, 0.9, 0.4, dead * 3, dead * 2, weeds * 4]
    rgb, hgt, cov = strokes(shape, size_m, n, rng, length, max(2, shape[1] // 700), 0.9, cols, wts, lean=lean)
    soil = c("4a3b2a")[0] * (0.8 + 0.3 * (noise(shape, size_m, rng, f_lo=20, beta=1.2)[..., None] * 0.2 + 1))
    under = mix(soil, c("2e4519")[0], 1 - soil_show)
    rgb = np.where(cov[..., None] > 0, rgb, under)
    rgb = blur(rgb, 0.6)
    ao = 0.75 + 0.25 * blur(hgt, 2) / (hgt.max() + 1e-9)
    rgb = rgb * ao[..., None]
    return dict(rgb=norm_rgb(rgb), height=blur(hgt, 1.0) * 0.01, rough=np.full(shape, 0.9))


def moorland(shape, size_m, rng):
    """Manx upland in early June: green moor grass with last year's straw through it, darker rush
    tussocks, and heather clumps (dark, not in flower), bilberry green in places. Run 12: the earlier
    straw-dominated mix (and a mud-and-leaves photo) read as beige gravel. ESTIMATED shares (film frames
    above Ramsey Hairpin and on the Mountain Mile: olive-green with brown, never bare)."""
    g = grass(shape, size_m, rng, density=1.2, length=(0.05, 0.14), dead=0.35, weeds=0.02, soil_show=0.05)
    clump = noise(shape, size_m, rng, f_lo=0.6, f_hi=6, beta=2.2)
    heather = np.clip((clump - 0.7) * 0.8, 0, 0.6)
    hcol = c("3e3530", "4d4236", "34402a")
    hn = noise(shape, size_m, rng, f_lo=40, beta=0.8)
    hrgb = mix(hcol[0], hcol[1], (hn > 0).astype(float)) * (0.85 + 0.15 * hn[..., None].clip(-1, 1))
    hrgb = mix(hrgb, hcol[2], np.clip(noise(shape, size_m, rng, f_lo=5, beta=1.5) * 0.5, 0, 1))
    # rush tussocks: small dark-green clumps
    tus = np.clip((noise(shape, size_m, rng, f_lo=3, f_hi=12, beta=1.6) - 1.3) * 1.5, 0, 0.7)
    base = mix(g["rgb"] * c("a8a478")[0], c("44552c")[0], tus)
    rgb = mix(base, hrgb, heather)
    return dict(rgb=norm_rgb(rgb), height=g["height"] + heather * 0.04 + tus * 0.03, rough=np.full(shape, 0.95))


def moor_face(shape, size_m, rng, density=1.4, length=(0.08, 0.24), angle_sd=0.30, dead=0.35, under=0.6,
              relief=0.006, contrast=0.9, clumps=0.14):
    """Grain for the Mountain's cut-bank faces (moor_bank; mountain faces, 15 Dec 2026): long moor grass hanging down
    a 30-45 degree face, seen side-on at 2-30 m. The ground's own grain (d_moor, the photo of short grass seen from
    above, 2 m tile) is pale fibres over dark gaps, and on a face seen square-on its 1 mm speckle and strong normal map
    read as gravel. Here: blades 6-20 cm, laid along v (up and down the face, as bank grass falls), dense (a few per
    cent of ground showing), the gaps a shaded green-brown `under` of the blades' mean rather than black, and a
    shallow relief (normal map). Brightness only when the detail is luma_only (the colour is the macro's and the
    vertex colour's). SEEN (2023 onboard 44,500 L, 46,600 L, 52,640 L, 53,600 L): grass and heather grown over every
    face, the blades falling down it. ESTIMATED: lengths, density, angles."""
    W, H = size_m
    n = int(W * H * 9000 * density)
    cols = c("5a7a34", "6b8a3c", "4c6a2c", "7d8f4a", "a39a5c", "8c7f48", "b0a468")
    wts = [1.0, 1.0, 0.8, 0.6, dead * 2.5, dead * 2.0, dead * 1.2]
    rgb, hgt, cov = strokes(shape, size_m, n, rng, length, max(2, shape[1] // 900), angle_sd, cols, wts, bend=0.2)
    base = rgb[cov > 0].mean(0) if (cov > 0).any() else c("5a7a34")[0]
    rgb = np.where(cov[..., None] > 0, rgb, base * under)
    rgb = blur(rgb, 0.5)
    ao = 0.82 + 0.18 * blur(hgt, 2) / (hgt.max() + 1e-9)
    rgb = norm_rgb(rgb * ao[..., None])
    rgb = 1.0 + (rgb - 1.0) * contrast         # contrast: the blade-to-gap range (1 = as drawn)
    # clumps: the grass grows in soft tufts 0.12-0.5 m (lit tops, shaded between; no outline), longer down the face
    cl = noise(shape, size_m, rng, f_lo=2.0, f_hi=8.0, beta=1.4, aniso=(1.0, 1.45))
    rgb = rgb * (1 + clumps * np.clip(cl, -2, 2))[..., None]
    return dict(rgb=norm_rgb(rgb), height=blur(hgt, 1.0) * relief + cl * relief * 1.5,
                rough=np.full(shape, 0.92))



MOOR_TUSSOCK_MEAN = np.zeros(3)


def _blades(rgb, hgt, x0, y0, ang, L, width_px, col, h0, steps=4, curve=None, taper=True):
    """Draw blades (painter's order, in the order given) from (x0, y0) px at angle `ang` (0 = +x, pi/2 = -y), length
    L px, colour col (n, 3) brightening a little to the tip; height h0 (n,) + 0.2 along the blade. In place."""
    h, w = hgt.shape
    n = len(x0)
    curve = np.zeros(n) if curve is None else curve
    for j0 in range(0, n, 4000):
        sl = slice(j0, j0 + 4000)
        t = np.linspace(0, 1, max(steps, int(np.max(L[sl]) * 1.2) + 2))   # a sample every pixel: a line, not dots
        a = ang[sl][:, None] + curve[sl][:, None] * t[None, :]
        px = x0[sl][:, None] + np.cos(a) * L[sl][:, None] * t[None, :]
        py = y0[sl][:, None] - np.sin(a) * L[sl][:, None] * t[None, :]
        cc = col[sl][:, None, :] * (0.80 + 0.32 * t)[None, :, None]
        for ox in range(-(width_px // 2), width_px - width_px // 2):
            if taper and ox != 0:                       # the outer columns stop short: a pointed blade
                m_ = t[None, :].repeat(px.shape[0], 0) < 0.6
            else:
                m_ = np.ones(px.shape, bool)
            xi = (np.round(px).astype(int) + ox) % w
            yi = np.round(py).astype(int) % h
            rgb[yi[m_], xi[m_]] = np.broadcast_to(cc, px.shape + (3,))[m_]
            hgt[yi[m_], xi[m_]] = np.broadcast_to(h0[sl][:, None] + 0.2 * t[None, :], px.shape)[m_]


def moor_tussock(shape, size_m, rng, clumps_m2=16.0, r_m=(0.10, 0.26), heather=0.20, straw=0.45, blades=900,
                 blade_m=(0.07, 0.22), blade_px=2, droop=0.55, gap=0.50, top_light=0.22, shoots=900, contrast=1.0,
                 relief=0.03, gain=1.0):
    """Grain v2 for the Mountain's cut-bank faces (moor_bank; texture_budget.items.moor_face_v2, 15 Dec 2026), seen
    head-on at 3-15 m. moor_face (v1) drew blades 2 mm wide and 8-24 cm long laid evenly over the tile with soft
    0.12-0.5 m brightness tufts: past 3 m the blades average out (the game's mips) and the face reads as an even
    speckle with soft blotches, smooth sand (review-v0.33.0 finding 4). The films (2023 onboard 44,500 L, 46,600 L,
    52,640 L, 53,600 L, 54,450 L) show the face as separate tussocks and heather clumps, 0.2-0.5 m, each lit on top and
    shaded underneath, with shadowed gaps between and straw falling down the face.
    Here, in colour (not luma only; normalised per channel, so the material's colour sets the mean):
      tussocks  `clumps_m2` clumps a square metre, radius `r_m`; each a fan of `blades` blades `blade_m` long and
                `blade_px` px wide (3 mm at 2048 px over 2 m) rising from its foot and drooping down the face
                (`droop`); green, olive and straw (`straw` of the blades dead), lit on top (`top_light`)
      heather   `heather` of the clumps are heather instead: dark brown-olive woody shoots (`shoots` short twigs a
                clump), no straw
      gaps      between clumps: shaded litter and moss at `gap` of the blades' mean, green-brown, never black
    `relief` (m) sets the normal map's clump domes. `gain` scales the map (1 = mean 1 per channel; below 1 keeps the
    linear mean albedo when the contrast raises it). SEEN: the kinds, that they grow in clumps, the shaded gaps.
    ESTIMATED: every size, share and colour."""
    h, w = shape
    W, H = size_m
    pxm = w / W                                                   # px a metre
    n = max(4, int(W * H * clumps_m2))
    f1, f2, idx, npts = cells(shape, size_m, n, rng, jitter=1.0)
    # the clump centres again (cells() does not return them): rebuild from the same draw is not possible, so place
    # the clumps from the cell index's centroid
    yy, xx = np.mgrid[0:h, 0:w]
    cx = np.zeros(npts); cy = np.zeros(npts); cnt = np.bincount(idx.ravel(), minlength=npts).astype(float)
    # circular means (the tile wraps)
    for arr, pos, size in ((cx, xx, w), (cy, yy, h)):
        th = pos.ravel() / size * 2 * np.pi
        s_ = np.bincount(idx.ravel(), np.sin(th), npts); c_ = np.bincount(idx.ravel(), np.cos(th), npts)
        arr[:] = (np.arctan2(s_, c_) % (2 * np.pi)) / (2 * np.pi) * size
    rad = rng.uniform(*r_m, npts) * pxm
    is_h = rng.random(npts) < heather
    rad[is_h] *= 1.25
    # gaps: shaded litter, moss and dead grass, mottled at 2-10 cm
    # colours are multipliers on the material's colour (which sets the mean; moor_film [94, 91, 78] is near-neutral and
    # the vertex colour makes it olive), so they are drawn around grey and each kind is set by its ratios to the drawn
    # mean: grass G/R about 1.1 x, straw about 0.95 x with B/G 0.9 x (yellow, not pink), heather a little brown, the
    # shaded gaps a little blue (shade)
    gcol = np.array([[0.46, 0.47, 0.41], [0.40, 0.42, 0.37], [0.50, 0.48, 0.42]])
    gm = noise(shape, size_m, rng, f_lo=8, f_hi=60, beta=1.0)
    rgb = mix(gcol[0], gcol[1], np.clip(gm * 0.5 + 0.5, 0, 1))
    rgb = mix(rgb, gcol[2], np.clip(noise(shape, size_m, rng, f_lo=3, f_hi=20, beta=1.2) - 0.6, 0, 1))
    rgb = rgb * (gap / 0.46)
    hgt = np.zeros(shape)
    order = rng.permutation(npts)
    # grass tussocks: blade bases within the inner 60 % of the clump, leaning out and drooping down the face (+y)
    gcols = np.array([[0.90, 1.03, 0.80], [0.96, 1.08, 0.84], [0.82, 0.95, 0.74], [1.00, 1.12, 0.86],
                      [1.20, 1.17, 0.84], [1.10, 1.06, 0.78], [1.32, 1.29, 0.95]])
    gw = np.array([1.0, 0.9, 0.8, 0.6, straw * 2.2, straw * 1.8, straw * 1.0])
    hcols = np.array([[0.60, 0.58, 0.45], [0.68, 0.64, 0.49], [0.54, 0.56, 0.43], [0.76, 0.72, 0.55], [0.58, 0.60, 0.45]])
    hw = np.array([1.0, 0.9, 0.7, 0.5, 0.5])
    X0, Y0, A, Lp, C, H0, CV = [], [], [], [], [], [], []
    for rank, k in enumerate(order):
        r = rad[k]
        if is_h[k]:
            m = int(shoots * (r / (0.16 * pxm)) ** 2)
            th = rng.uniform(0, 2 * np.pi, m)
            ph = rng.uniform(0, 2 * np.pi, 3)                     # ragged outline: lobes 2-5 round the clump
            lobe = 1 + 0.22 * np.sin(2 * th + ph[0]) + 0.16 * np.sin(3 * th + ph[1]) + 0.10 * np.sin(5 * th + ph[2])
            rr = r * np.sqrt(rng.random(m)) * lobe
            X0.append(cx[k] + rr * np.cos(th)); Y0.append(cy[k] + rr * np.sin(th) * 0.85)
            A.append(rng.uniform(0, 2 * np.pi, m))                # twiggy: every way
            Lp.append(rng.uniform(0.015, 0.05, m) * pxm)
            col = hcols[rng.choice(len(hcols), m, p=hw / hw.sum())] * rng.uniform(0.75, 1.2, m)[:, None]
            # the top of the clump lighter, the underside darker
            col = col * (1 + top_light * np.clip(-(Y0[-1] - cy[k]) / r, -1, 1))[:, None]
            C.append(col); H0.append(rank / npts + 0.3 * (1 - rr / r)); CV.append(rng.normal(0, 0.6, m))
        else:
            m = int(blades * (r / (0.16 * pxm)) ** 2)
            rr = r * 0.6 * np.sqrt(rng.random(m)); th = rng.uniform(0, 2 * np.pi, m)
            bx, by = cx[k] + rr * np.cos(th) * 0.85, cy[k] + rr * np.sin(th) * 1.2 - 0.15 * r   # taller than wide
            # out from the centre, then down the face: angle between radial and straight down (-pi/2 in py terms)
            radial = np.arctan2(-(by - cy[k]), bx - cx[k])
            up = np.pi / 2 + rng.normal(0, 0.35, m)               # grass first rises (image -y)...
            a0 = np.where(rng.random(m) < droop, -np.pi / 2 + rng.normal(0, 0.45, m), up)   # ...then flops down (+y)
            ang = np.angle(np.exp(1j * a0) * 0.6 + np.exp(1j * radial) * 0.4)
            X0.append(bx); Y0.append(by); A.append(ang)
            Lp.append(rng.uniform(*blade_m, m) * pxm * (0.6 + 0.4 * (1 - rr / (0.6 * r + 1e-9))))
            sk = np.clip(straw + rng.normal(0, 0.22), 0.02, 0.9)          # this clump's share of dead blades
            gk = gw * np.r_[np.full(4, 1 - sk), np.full(3, sk)] / np.r_[np.full(4, max(1 - straw, 1e-3)), np.full(3, max(straw, 1e-3))]
            col = gcols[rng.choice(len(gcols), m, p=gk / gk.sum())] * rng.uniform(0.78, 1.15, m)[:, None]
            col = col * rng.uniform(0.85, 1.12)                               # clump to clump
            col = col * (1 + top_light * np.clip(-(by - cy[k]) / r, -1, 1))[:, None]
            C.append(col); H0.append(rank / npts + 0.3 * (1 - rr / r) + rng.random(m) * 0.05)
            CV.append(rng.normal(0, 0.35, m))
    X0, Y0, A, Lp, C, H0, CV = (np.concatenate(v) for v in (X0, Y0, A, Lp, C, H0, CV))
    hb = np.zeros(shape)
    _blades(rgb, hb, X0, Y0, A, Lp, blade_px, C, H0 + 0.01, curve=CV)
    cov = hb > 0
    # gaps shaded: darker where far from any clump edge; clumps shaded by their own dome (AO toward the foot)
    dome = np.clip(1 - f1 / rad[idx], 0, 1)
    ao = np.where(cov, 0.62 + 0.45 * dome, 1.0)
    rgb = rgb * ao[..., None]
    rgb = blur(rgb, 0.6)
    m0 = rgb.reshape(-1, 3).mean(0)
    MOOR_TUSSOCK_MEAN[:] = m0                   # the drawn mean before normalising (G/R, B/G against the material colour)
    rgb = norm_rgb(rgb)
    if contrast != 1.0:
        rgb = 1.0 + (rgb - 1.0) * contrast
    height = (dome ** 0.7) * relief + blur(np.where(cov, hb - np.floor(hb), 0), 1.0) * 0.004
    return dict(rgb=np.clip(rgb, 0.02, None) * gain, height=height, rough=np.full(shape, 0.93))


def earth_face(shape, size_m, rng, clods=1.0, stones=0.12, runnels=0.18, roots=0.10, relief=0.008, contrast=1.0):
    """Grain for bare earth on the Mountain's cut-bank faces (moor_earth; mountain scars, 15 Dec 2026): the cut face
    of a peaty mineral soil seen side-on at 3-30 m. Crumbly clods 2-8 cm (lit tops, shaded between, no black joints),
    a few small slate stones, rain runnels down the face (along v, the face's up-and-down) and fine dead rootlets
    hanging from the turf. Brightness only (luma_only): the colour is the material's and the kind's tint. SEEN (2023
    onboard 44,500 L and 44,600 L, 933-935 s): a dry pale-brown earth face, finely broken, a few stones, streaked down
    the face; 51,550 L: a darker peat lip. ESTIMATED: every size and share."""
    W, H = size_m
    f1, f2, idx, npts = cells(shape, size_m, int(W * H * 1400 * clods), rng, jitter=1.0)
    edge = np.clip((f2 - f1) / 0.012, 0, 1)
    tone = rng.uniform(0.82, 1.14, npts)[idx]
    lum = tone * (0.80 + 0.20 * edge)                                      # a clod: lit, its edges a little shaded
    lum = lum * (1 + 0.10 * noise(shape, size_m, rng, f_lo=3, f_hi=40, beta=1.3))
    run = noise(shape, size_m, rng, f_lo=1.0, f_hi=14, beta=1.2, aniso=(1.0, 7.0))       # long down the face
    lum = lum * (1 - runnels * np.clip(run, -1.5, 2.5) / 2.5)
    rgb = np.repeat(lum[..., None], 3, axis=2)
    g1, g2, gidx, gn = cells(shape, size_m, int(W * H * 300 * stones), rng)
    gr = rng.uniform(0.006, 0.018, gn)[gidx]
    st = g1 < gr
    rgb = np.where(st[..., None], (rng.uniform(0.85, 1.25, gn)[gidx] * 1.05)[..., None] * np.array([0.92, 0.95, 1.0]), rgb)
    if roots > 0:                                                          # dead rootlets: short thin dark strokes
        ro = noise(shape, size_m, rng, f_lo=20, f_hi=120, beta=0.6, aniso=(1.0, 4.0))
        rgb = rgb * (1 - roots * np.clip(ro - 1.4, 0, 1))[..., None]
    rgb = blur(rgb, 0.5)
    rgb = norm_rgb(rgb)
    rgb = 1.0 + (rgb - 1.0) * contrast
    height = edge * 0.6 * relief + np.where(st, gr - g1, 0) * 0.5 + run * relief * 0.4
    return dict(rgb=norm_rgb(rgb), height=height, rough=np.full(shape, 0.95))

def leaf_litter(shape, size_m, rng, moss=0.25):
    W, H = size_m
    cols = c("6b4a2b", "7d5a32", "8a6a3a", "4f3a24", "9a7b45", "5a5a2a")
    soil = np.ones(shape + (3,)) * c("3b2e22")[0]
    rgb1, h1, cov1 = ellipses(shape, size_m, int(W * H * 220), rng, (0.02, 0.045), 1.8, cols, [1, 1, 0.7, 0.8, 0.4, 0.3])
    rgb = np.where(cov1[..., None] > 0, rgb1, soil)
    m = np.clip((noise(shape, size_m, rng, f_lo=1.5, f_hi=12, beta=2) - (1 - 2 * moss)) * 0.6, 0, 0.6)
    mossc = c("4d6b25")[0] * (0.85 + 0.25 * noise(shape, size_m, rng, f_lo=100, beta=0.5)[..., None].clip(-1, 1))
    rgb = mix(rgb, mossc, m)
    rgb = blur(rgb, 0.5)
    return dict(rgb=norm_rgb(rgb), height=blur(h1, 1) * 0.008 + m * 0.005, rough=np.full(shape, 0.9))


def soil_gravel(shape, size_m, rng, stones=0.3, base="5a4a38"):
    W, H = size_m
    lum = 1 + noise(shape, size_m, rng, f_lo=4, beta=1.5) * 0.12
    rgb = np.ones(shape + (3,)) * c(base)[0] * lum[..., None]
    f1, f2, idx, npts = cells(shape, size_m, int(W * H * 400 * stones), rng)
    r = rng.uniform(0.006, 0.02, npts)[idx]
    st = f1 < r
    tone = rng.uniform(0.7, 1.3, npts)[idx]
    rgb = np.where(st[..., None], c("8a8478")[0] * tone[..., None], rgb)
    height = np.where(st, (r - f1), 0) + noise(shape, size_m, rng, f_lo=20, beta=1.5) * 0.002
    return dict(rgb=norm_rgb(rgb), height=height, rough=np.full(shape, 0.95))


def stone_wall(shape, size_m, rng, course_m=0.16, mortar=False, lichen=0.35):
    """Manx dry-stone / rubble wall: slate and granite in rough courses, deep dark joints."""
    W, H = size_m
    n = int(W * H / (course_m * course_m * 2.2))
    f1, f2, idx, npts = cells(shape, size_m, n, rng, stretch=(0.55, 1.0), rows=course_m)
    gap = np.clip((f2 - f1) / 0.025, 0, 1)
    pal = c("7a7a78", "6b6e70", "8a8276", "5e5f63", "93897a", "6f6a62")
    tone = pal[rng.integers(0, len(pal), npts)] * rng.uniform(0.8, 1.15, npts)[:, None]
    face = tone[idx] * (1 + 0.12 * noise(shape, size_m, rng, f_lo=30, beta=1.2)[..., None])
    joint = c("2a2a28")[0] if not mortar else c("9a958a")[0]
    g = gap ** (0.5 if not mortar else 1.5)
    rgb = mix(joint, face, g)
    lic = np.clip((noise(shape, size_m, rng, f_lo=3, f_hi=40, beta=1.6) - (1.6 - 2 * lichen)) * 2, 0, 1) * g
    rgb = mix(rgb, c("b5b48a")[0], lic * 0.7)
    rgb = mix(rgb, c("d8d6c8")[0], np.clip(noise(shape, size_m, rng, f_lo=25, beta=1.0) - 1.6, 0, 1) * g)
    height = g * 0.04 + noise(shape, size_m, rng, f_lo=10, beta=1.4) * 0.004 * g
    return dict(rgb=norm_rgb(rgb), height=height, rough=0.85 + 0.1 * g)


def sod_bank(shape, size_m, rng):
    """Manx sod hedge: stone-faced earth bank with turf, ferns and grass growing out of it."""
    st = stone_wall(shape, size_m, rng, course_m=0.22, lichen=0.2)
    gr = grass(shape, size_m, rng, density=0.8, length=(0.05, 0.15), dead=0.25, weeds=0.2, lean=0.0)
    m = np.clip((noise(shape, size_m, rng, f_lo=0.8, f_hi=10, beta=2) + 0.4) * 1.2, 0, 1)
    rgb = mix(st["rgb"] * c("8a8478")[0], gr["rgb"] * c("4f7230")[0], m)
    return dict(rgb=norm_rgb(rgb), height=mix(st["height"][..., None], gr["height"][..., None], m)[..., 0],
                rough=np.full(shape, 0.9))


def render(shape, size_m, rng, pebble=False):
    """Painted render / pebbledash."""
    lum = 1 + noise(shape, size_m, rng, f_lo=60, beta=0.6) * (0.08 if pebble else 0.03)
    lum += noise(shape, size_m, rng, f_lo=0.5, f_hi=4, beta=2, aniso=(1, 0.25)) * 0.04   # rain streaks
    height = noise(shape, size_m, rng, f_lo=100, beta=0.8) * (0.002 if pebble else 0.0006)
    rgb = np.repeat(lum[..., None], 3, -1)
    return dict(rgb=norm_rgb(rgb), height=height, rough=np.full(shape, 0.85))


def brick(shape, size_m, rng):
    h, w = shape
    W, H = size_m
    yy, xx = np.mgrid[0:h, 0:w]
    y = (yy + 0.5) * H / h
    x = (xx + 0.5) * W / w
    row = np.floor(y / 0.075).astype(int)
    xo = x + (row % 2) * 0.1125
    col = np.floor(xo / 0.225).astype(int)
    jy = np.minimum(y % 0.075, 0.075 - y % 0.075) < 0.005
    jx = np.minimum(xo % 0.225, 0.225 - xo % 0.225) < 0.005
    bid = (row * 1000 + col) % 9973
    tone = rng.uniform(0.75, 1.2, 9973)[bid]
    rgb = np.stack([tone, tone * rng.uniform(0.9, 1.0, 9973)[bid], tone * 0.95], -1) * c("8a4a35")[0]
    rgb = rgb * (1 + noise(shape, size_m, rng, f_lo=80, beta=0.6)[..., None] * 0.05)
    joint = jx | jy
    rgb = np.where(joint[..., None], c("a49c8e")[0], rgb)
    return dict(rgb=norm_rgb(rgb), height=np.where(joint, 0.0, 0.006), rough=np.full(shape, 0.85))


def slate_roof(shape, size_m, rng, exposed=0.2, width=0.3):
    """Welsh/Manx slate: overlapping rows, each slate a slightly different blue-grey."""
    h, w = shape
    W, H = size_m
    yy, xx = np.mgrid[0:h, 0:w]
    y = (yy + 0.5) * H / h
    x = (xx + 0.5) * W / w
    row = np.floor(y / exposed).astype(int)
    xo = x + (row % 2) * width / 2
    col = np.floor(xo / width).astype(int)
    sid = (row * 977 + col) % 7919
    tone = rng.uniform(0.8, 1.2, 7919)[sid]
    hue = rng.normal(0, 0.04, 7919)[sid]
    base = c("4a5058")[0]
    rgb = np.stack([tone * (1 - hue), tone, tone * (1 + hue)], -1) * base
    fy = (y % exposed) / exposed
    shadow = np.clip(fy / 0.12, 0, 1) * 0.35 + 0.65
    gapx = np.minimum(xo % width, width - xo % width) < 0.003
    rgb = rgb * shadow[..., None] * np.where(gapx, 0.5, 1.0)[..., None]
    lic = np.clip(noise(shape, size_m, rng, f_lo=4, f_hi=40, beta=1.6) - 1.4, 0, 1)
    rgb = mix(rgb, c("a8a77a")[0], lic * 0.6)
    height = fy * 0.006 - gapx * 0.003
    return dict(rgb=norm_rgb(rgb), height=height, rough=np.full(shape, 0.6))


def bark(shape, size_m, rng):
    """Rough furrowed bark (oak, ash, lime, hawthorn, spruce): interlacing vertical ridges, dark furrows."""
    n = noise(shape, size_m, rng, f_lo=4, f_hi=60, beta=1.6, aniso=(0.15, 1))
    n2 = noise(shape, size_m, rng, f_lo=8, f_hi=80, beta=1.3, aniso=(0.25, 1))
    fiss = np.clip(-n - 0.3, 0, 1) + np.clip(-n2 - 1.0, 0, 1) * 0.6
    ridge = np.clip(n - 0.6, 0, 1)
    lum = 1 - fiss * 0.7 + ridge * 0.15 + noise(shape, size_m, rng, f_lo=40, beta=0.8) * 0.06
    rgb = np.stack([lum, lum * 0.92, lum * 0.82], -1)
    moss = np.clip(noise(shape, size_m, rng, f_lo=2, f_hi=20, beta=2) - 1.1, 0, 1)
    rgb = mix(rgb, c("6a8a3a")[0] * 1.6, moss * 0.5)
    return dict(rgb=norm_rgb(rgb), height=-fiss * 0.01, rough=np.full(shape, 0.95))


def bark_smooth(shape, size_m, rng, lenticels=0.0):
    """Smooth bark (beech, sycamore, cherry): soft grey mottling, faint horizontal creases, lichen patches;
    lenticels > 0 adds the horizontal dashes of cherry bark."""
    h, w = shape
    lum = 1 + noise(shape, size_m, rng, f_lo=1, f_hi=12, beta=2.2) * 0.09 + noise(shape, size_m, rng, f_lo=30, beta=0.8) * 0.03
    crease = np.clip(noise(shape, size_m, rng, f_lo=6, f_hi=50, beta=1.2, aniso=(1, 0.12)) - 1.2, 0, 1)
    lum = lum - crease * 0.25
    rgb = np.repeat(lum[..., None], 3, -1)
    if lenticels:
        y, x = np.mgrid[0:h, 0:w]
        for _ in range(int(lenticels * 60 * size_m[0] * size_m[1])):
            cy, cx = rng.integers(0, h), rng.integers(0, w)
            L, T = rng.integers(w // 60, w // 20), max(1, h // 300)
            rgb[cy:cy + T, cx:cx + L] *= 0.55
    lic = np.clip(noise(shape, size_m, rng, f_lo=3, f_hi=30, beta=1.6) - 1.0, 0, 1)
    rgb = mix(rgb, c("9aa585")[0] * 2.4, lic * 0.45)
    moss = np.clip(noise(shape, size_m, rng, f_lo=1, f_hi=10, beta=2) - 1.3, 0, 1)
    rgb = mix(rgb, c("5f7d34")[0] * 2.4, moss * 0.5)
    return dict(rgb=norm_rgb(blur(rgb, 0.5)), height=-crease * 0.004 + lic * 0.001, rough=np.full(shape, 0.85))


def bark_birch(shape, size_m, rng):
    """Silver birch: white papery bark with dark horizontal lenticels and black fissured patches."""
    h, w = shape
    lum = 1 + noise(shape, size_m, rng, f_lo=2, f_hi=20, beta=1.8) * 0.05
    rgb = np.repeat(lum[..., None], 3, -1) * np.array([1.0, 0.99, 0.95])
    for _ in range(int(220 * size_m[0] * size_m[1])):
        cy, cx = rng.integers(0, h), rng.integers(0, w)
        L, T = rng.integers(w // 40, w // 10), max(1, int(rng.integers(1, 4) * h / 512))
        rgb[cy:cy + T, cx:cx + L] *= rng.uniform(0.25, 0.6)
    patch = noise(shape, size_m, rng, f_lo=1.5, f_hi=14, beta=1.8, aniso=(1, 0.6)) > 1.7
    fiss = np.clip(noise(shape, size_m, rng, f_lo=10, f_hi=60, beta=1.2, aniso=(0.2, 1)), 0, 1)
    rgb = np.where(patch[..., None], (0.12 + 0.12 * fiss)[..., None] * np.ones(3), rgb)
    return dict(rgb=norm_rgb(blur(rgb, 0.4)), height=-(patch * 0.004) - fiss * patch * 0.004, rough=np.full(shape, 0.7))


def bark_plates(shape, size_m, rng):
    """Pine / Douglas fir: red-brown plates split by deep dark vertical fissures, flaking edges."""
    n = noise(shape, size_m, rng, f_lo=1.5, f_hi=14, beta=1.8, aniso=(0.35, 1))     # long vertical fissures
    m = noise(shape, size_m, rng, f_lo=2.5, f_hi=20, beta=1.6, aniso=(1, 0.4))      # cross splits into plates
    crack = np.clip(1 - np.abs(n) * 3.0, 0, 1) ** 2 + np.clip(1 - np.abs(m) * 4.0, 0, 1) ** 3 * 0.5
    crack = np.clip(crack, 0, 1)
    plate = 1 + noise(shape, size_m, rng, f_lo=8, f_hi=60, beta=1.0) * 0.08
    rgb = np.stack([plate * 1.08, plate * 0.95, plate * 0.85], -1) * (1 - crack * 0.75)[..., None]
    flake = np.clip(noise(shape, size_m, rng, f_lo=10, f_hi=80, beta=1.1) - 1.6, 0, 1)
    rgb = mix(rgb, c("d29a74")[0] * 2.0, flake * 0.5)
    return dict(rgb=norm_rgb(blur(rgb, 0.5)), height=-crack * 0.012, rough=np.full(shape, 0.95))


def foliage(shape, size_m, rng, leaf_m=(0.025, 0.05), dark=0.4):
    W, H = size_m
    cols = c("2f4a1c", "3d5e22", "4c6e2a", "26391a", "5a7d33", "6d8a3c")
    base = np.ones(shape + (3,)) * c("16220f")[0]
    rgb, hgt, cov = ellipses(shape, size_m, int(W * H * 2600 / (leaf_m[1] / 0.04) ** 2), rng, leaf_m, 2.0,
                             cols, [1, 1.2, 0.9, dark * 2, 0.5, 0.3])
    rgb = np.where(cov[..., None] > 0, rgb, base)
    clump = noise(shape, size_m, rng, f_lo=1, f_hi=8, beta=2)
    rgb = rgb * (0.75 + 0.25 * np.clip(clump + 1, 0, 2) / 2)[..., None]
    return dict(rgb=norm_rgb(blur(rgb, 0.4)), height=blur(hgt, 1) * 0.02 + clump * 0.02, rough=np.full(shape, 0.8))


def straw(shape, size_m, rng):
    W, H = size_m
    cols = c("c9a75c", "b89650", "d8bb72", "a38443", "e0c98a")
    rgb, hgt, cov = strokes(shape, size_m, int(W * H * 30000), rng, (0.04, 0.12), max(1, shape[1] // 900), 0.25,
                            cols, [1, 1, 0.8, 0.6, 0.3], lean=np.pi / 2, bend=0.1)
    rgb = np.where(cov[..., None] > 0, rgb, c("6e5a30")[0])
    return dict(rgb=norm_rgb(blur(rgb, 0.4)), height=blur(hgt, 1) * 0.004, rough=np.full(shape, 0.95))


def vinyl(shape, size_m, rng, seam_m=2.0):
    """Air fence / barrier cover: PVC sheet with seams and creases."""
    h, w = shape
    W, H = size_m
    crease = noise(shape, size_m, rng, f_lo=1, f_hi=10, beta=2, aniso=(1, 0.3))
    xx = (np.arange(w) + 0.5) * W / w
    seam = (np.minimum(xx % seam_m, seam_m - xx % seam_m) < 0.01)[None, :].repeat(h, 0)
    lum = 1 + crease * 0.05 - seam * 0.25
    rgb = np.repeat(lum[..., None], 3, -1)
    dirt = np.clip(noise(shape, size_m, rng, f_lo=0.5, f_hi=6, beta=2) - 1.0, 0, 1)
    rgb = mix(rgb, c("8a7d6a")[0] * 1.6, dirt * 0.3)
    return dict(rgb=norm_rgb(rgb), height=crease * 0.01 - seam * 0.005, rough=np.full(shape, 0.45))


def metal(shape, size_m, rng):
    lum = 1 + noise(shape, size_m, rng, f_lo=2, f_hi=60, beta=1.8) * 0.08
    rgb = np.repeat(lum[..., None], 3, -1)
    rust = np.clip(noise(shape, size_m, rng, f_lo=3, f_hi=40, beta=1.6) - 1.8, 0, 1)
    rgb = mix(rgb, c("7a4a2a")[0] * 1.5, rust)
    return dict(rgb=norm_rgb(rgb), height=noise(shape, size_m, rng, f_lo=20, beta=1.5) * 0.0005, rough=0.35 + rust * 0.5)


def timber(shape, size_m, rng):
    n = noise(shape, size_m, rng, f_lo=3, f_hi=80, beta=1.4, aniso=(1, 0.05))
    lum = 1 + n * 0.12
    rgb = np.stack([lum, lum * 0.9, lum * 0.78], -1)
    return dict(rgb=norm_rgb(rgb), height=n * 0.002, rough=np.full(shape, 0.9))



def cladding(shape, size_m, rng, pitch_m=0.25):
    """Profiled steel sheet (box-profile): vertical trapezoidal ribs, sheet laps, streaks and rust spots."""
    h, w = shape
    W, H = size_m
    x = (np.mgrid[0:h, 0:w][1] + 0.5) * W / w
    t = (x % pitch_m) / pitch_m
    rib = np.clip(1 - np.abs(t - 0.5) / 0.18, 0, 1)                   # raised crown
    crease = np.clip(np.abs(t - 0.5) - 0.28, 0, 0.04) / 0.04            # sloping webs catch the light differently
    lum = 1 + 0.08 * rib - 0.12 * crease * (t < 0.5) + 0.06 * crease * (t >= 0.5)
    lum += noise(shape, size_m, rng, f_lo=0.5, f_hi=6, beta=2, aniso=(0.2, 1)) * 0.05   # vertical streaks
    rgb = np.repeat(lum[..., None], 3, -1)
    rust = np.clip(noise(shape, size_m, rng, f_lo=3, f_hi=40, beta=1.6) - 2.0, 0, 1)
    rgb = mix(rgb, c("7a4a2a")[0] * 1.5, rust)
    return dict(rgb=norm_rgb(rgb), height=rib * 0.02, rough=0.4 + rust * 0.5)


def boards(shape, size_m, rng, board_m=0.16):
    """Horizontal timber weatherboard: lapped boards, each a slightly different tone, grain along."""
    h, w = shape
    W, H = size_m
    y = (np.mgrid[0:h, 0:w][0] + 0.5) * H / h
    row = np.floor(y / board_m).astype(int)
    tone = rng.uniform(0.85, 1.12, 997)[row % 997]
    fy = (y % board_m) / board_m
    shade = 0.7 + 0.3 * np.clip(fy / 0.15, 0, 1)                        # shadow under each lap
    g = noise(shape, size_m, rng, f_lo=3, f_hi=80, beta=1.4, aniso=(1, 0.05))
    lum = tone * shade * (1 + g * 0.1)
    rgb = np.stack([lum, lum * 0.92, lum * 0.82], -1)
    return dict(rgb=norm_rgb(rgb), height=fy * 0.01, rough=np.full(shape, 0.85))


def rock_face(shape, size_m, rng):
    n1 = noise(shape, size_m, rng, f_lo=0.5, f_hi=20, beta=2.2)
    n2 = noise(shape, size_m, rng, f_lo=5, f_hi=80, beta=1.4)
    ridge = 1 - np.abs(n1)
    lum = 0.85 + 0.25 * ridge + 0.08 * n2
    rgb = np.stack([lum, lum * 0.97, lum * 0.93], -1)
    lic = np.clip(noise(shape, size_m, rng, f_lo=3, f_hi=30, beta=1.6) - 1.2, 0, 1)
    rgb = mix(rgb, c("a6a57a")[0] * 1.3, lic * 0.5)
    return dict(rgb=norm_rgb(rgb), height=ridge * 0.15 + n2 * 0.01, rough=np.full(shape, 0.9))


def water(shape, size_m, rng):
    n = noise(shape, size_m, rng, f_lo=1, f_hi=30, beta=2.5, aniso=(1, 0.4))
    rgb = np.repeat((1 + n * 0.05)[..., None], 3, -1)
    return dict(rgb=norm_rgb(rgb), height=n * 0.01, rough=np.full(shape, 0.05))


def flat(shape, size_m, rng):
    lum = 1 + noise(shape, size_m, rng, f_lo=5, beta=1.5) * 0.02
    return dict(rgb=np.repeat(lum[..., None], 3, -1), height=np.zeros(shape), rough=np.full(shape, 0.6))


def chain_link(shape, size_m, rng, mesh_m=0.05):
    h, w = shape
    W, H = size_m
    yy, xx = np.mgrid[0:h, 0:w]
    x = (xx + 0.5) * W / w
    y = (yy + 0.5) * H / h
    a = ((x + y) % mesh_m) / mesh_m
    b = ((x - y) % mesh_m) / mesh_m
    wire = (np.minimum(a, 1 - a) < 0.07) | (np.minimum(b, 1 - b) < 0.07)
    lum = np.where(wire, 1.15, 0.55)   # no alpha test yet: the gaps read as shadowed see-through
    rgb = np.repeat(lum[..., None], 3, -1)
    return dict(rgb=norm_rgb(rgb), height=wire * 0.002, rough=np.full(shape, 0.4))


def leaf_mass(shape, size_m, rng, **kw):
    """Hedge and canopy faces from scanned leaves at real size (pipeline/leafart.py; v16r look pass)."""
    import leafart
    return leafart.leaf_mass(shape, size_m, rng, **kw)


def hedge_mass(shape, size_m, rng, **kw):
    """Hedge face as a loose leafy mass: boughs 0.2-0.6 m with dark gaps and lit tips (pipeline/leafart.py; 13 Dec)."""
    import leafart
    masses = kw.pop("masses", None)        # hedges v2 (T-014): masses lit from above (hedgeart.mass_light); None = as 0.37.0
    d = leafart.hedge_mass(shape, size_m, rng, **kw)
    if masses:
        import hedgeart
        d = hedgeart.mass_light(d, shape, size_m, **masses)
    return d


DETAIL = {f.__name__: f for f in (leaf_mass, hedge_mass, bark_smooth, bark_birch, bark_plates, tarmac_grain, paint_grain, concrete, grass, moorland, moor_face, moor_tussock, earth_face, leaf_litter, soil_gravel,
                                  stone_wall, sod_bank, render, brick, slate_roof, bark, foliage, straw, vinyl,
                                  metal, timber, rock_face, water, flat, chain_link, cladding, boards)}


# ----------------------------------------------------------------------------- macro (base) generators
def macro_ground(shape, size_m, rng, var=0.12, hue=0.06, patches=None, rough_earth=None, tufts=None):
    """Large-scale tonal and hue drift across a field or hillside (64 m tile).
    rough_earth (15 Dec, review-v0.30.0 finding 6: Windy's bare-earth strip was smooth and even where the 2023 film,
    1077.0 s, shows pale grey-beige earth broken by dark wet hollows, ruts and grass tufts): {wet: share of the ground in
    dark wet patches, wet_dark: their brightness, mottle: the metre-scale light and dark blotching, tufts: share in
    green tufts}; drawn after the drift, so a material without it is unchanged."""
    a = noise(shape, size_m, rng, f_lo=0.03, f_hi=0.6, beta=2.4)
    b = noise(shape, size_m, rng, f_lo=0.05, f_hi=1.0, beta=2.0)
    lum = 1 + a * var
    rgb = np.stack([lum * (1 + b * hue), lum, lum * (1 - b * hue * 0.5)], -1)
    if patches is not None:
        p = np.clip((noise(shape, size_m, rng, f_lo=0.05, f_hi=0.8, beta=2.2) - 0.6) * 2, 0, 1)
        rgb = mix(rgb, rgb * np.asarray(patches), p)
    if rough_earth:
        re_ = dict(rough_earth)
        mot = noise(shape, size_m, rng, f_lo=0.2, f_hi=1.5, beta=2.0)
        rgb = rgb * (1 + float(re_.get("mottle", 0.18)) * mot)[..., None]
        w_ = noise(shape, size_m, rng, f_lo=0.1, f_hi=0.9, beta=2.4)
        thr = np.quantile(w_, 1.0 - float(re_.get("wet", 0.2)))
        wet = np.clip((w_ - thr) * 4.0, 0, 1)
        rgb = mix(rgb, rgb * float(re_.get("wet_dark", 0.68)), wet[..., None] * np.ones(3))
        t_ = noise(shape, size_m, rng, f_lo=0.3, f_hi=1.5, beta=1.8)
        tthr = np.quantile(t_, 1.0 - float(re_.get("tufts", 0.06)))
        tuft = np.clip((t_ - tthr) * 5.0, 0, 1)
        rgb = mix(rgb, rgb * np.array([0.84, 0.94, 0.70]), tuft[..., None] * np.ones(3))
    if tufts:
        # T-113 round 3 (photo_verge): grass in clumps as the films show it beside the road and in the fields (2023
        # onboard at 18,500 and 35,880: darker tussocks and lighter flattened or flowering patches 0.3-1.5 m across), so
        # the sward does not mip to one flat green past 10 m. amp: the clumps' light and shade; size_m: [lo, hi] metres;
        # dark: share of the area in darker tussocks (a little bluer), their extra darkening dark_k. Drawn last.
        t_ = dict(tufts)
        lo_, hi_ = (float(v) for v in t_.get("size_m", [0.3, 1.5]))
        mot = noise(shape, size_m, rng, f_lo=1.0 / hi_, f_hi=1.0 / lo_, beta=1.8)
        rgb = rgb * (1 + float(t_.get("amp", 0.12)) * mot)[..., None]
        c_ = noise(shape, size_m, rng, f_lo=1.0 / hi_, f_hi=1.5 / lo_, beta=2.0)
        thr = np.quantile(c_, 1.0 - float(t_.get("dark", 0.2)))
        tus = np.clip((c_ - thr) * 3.0, 0, 1)
        k_ = float(t_.get("dark_k", 0.2))
        rgb = rgb * (1 - k_ * tus[..., None] * np.array([1.0, 0.95, 0.85]))
    return rgb


def macro_road(shape, size_m, rng, kind="main"):
    """Road surface across the full width (u 0..1) and along `size_m[1]` metres.
    Wheel tracks (two per lane) are darker and smoother; edges carry grit and dirt; a faint
    longitudinal joint near the centre; occasional cracks; patches on bumpy roads.
    kind "fresh" (recent resurfacing, tarmac_fresh: the films' Hairpin to Waterworks run is one even near-black
    surface, review-v16t 4.1): faint wheel tracks and edge grime only; no joints, cracks, oil, resurfacing runs
    or overbands.
    Wear layer (Chris, 12 Dec: approved wear-layer proposal; review-v16t 4.2):
    kind "plain" (country and the open Mountain): wheel tracks, edge grime and the ragged margin only; no
        resurfacing runs, transverse joints, centre joint, cracks, oil or repairs. The films show plain road there
        (Cronk y Voddy 16,800 sheet 05, Bray Hill 830, Glen Helen 15,300, the Verandah, the Bungalow).
    kind "patched" (villages and Glencrutchery Road, where the films show repairs and sealing; F23 and F17 notes):
        plain wear plus rectangular repairs, bitumen crack sealing and a sealed centre joint on some runs. Still no
        tone runs or transverse joints: a resurfacing joint is drawn only where a film shows a run ending (the
        RoadAge joint_seal_across items at the ends of tarmac_fresh).
    "+shaded" adds moss and leaves at the edges to any kind; "+bumpy" alone keeps the old look (runs and repairs).
    "main" and "bumpy" without "plain" or "patched" draw exactly as before."""
    h, w = shape
    flags = set((kind or "").split("+"))
    fresh = "fresh" in flags
    W, H = size_m
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h
    U = np.broadcast_to(u[None, :], shape)
    lum = np.ones(shape)
    rough = np.full(shape, 0.7)
    wander = noise((h, 1), (1, H), rng, f_lo=0.02, f_hi=0.3, beta=2.5)[:, 0] * 0.015
    for c0 in (0.13, 0.37, 0.63, 0.87):
        d = np.abs(U - c0 - wander[:, None]) / 0.06
        tr = np.exp(-d ** 2)
        lum -= (0.03 if fresh else 0.07) * tr
        rough -= (0.12 if fresh else 0.25) * tr
    edge = np.minimum(U, 1 - U)
    grime = np.exp(-(edge / 0.05) ** 2)
    lum = lum * (1 - 0.12 * grime) + 0.0
    lum *= 1 + noise(shape, (W, H), rng, f_lo=0.2, f_hi=3, beta=2) * 0.035
    # edge break-up: ragged darker margin
    rag = noise(shape, (W, H), rng, f_lo=1, f_hi=10, beta=1.5)
    lum = np.where(edge < 0.015 + 0.01 * rag, lum * 0.82, lum)
    if fresh:
        return np.repeat(lum[..., None], 3, axis=-1), np.clip(rough, 0.05, 1)
    if flags & {"plain", "patched"}:
        return _road_wear(lum, rough, flags, U, u, edge, grime, (W, H), rng)
    # longitudinal joint just off centre and thin cracks
    # (Run 12 stills: one dark crack down the centre on almost every stretch, the same each time, because
    # this tile repeats every 512 m. Now the joint shows only on some resurfacing runs, at a slightly
    # different offset on each, and the cracks are rarer and fainter, so the repeat no longer reads.)
    vv0 = (np.arange(h) + 0.5) / h
    runs = np.sort(rng.uniform(0, 1, max(2, int(H / 90))))
    rseg = np.searchsorted(runs, vv0) % len(runs)
    show = (rng.random(len(runs)) < 0.35)[rseg]
    shift = rng.uniform(-0.03, 0.03, len(runs))[rseg]
    joint = show[:, None] & (np.abs(U - 0.5 - shift[:, None]
                                    - 0.004 * noise((h, 1), (1, H), rng, f_lo=0.5, beta=2)[:, 0][:, None]) < 0.002)
    lum = np.where(joint, lum * 0.94, lum)
    cr = np.abs(noise(shape, (W, H), rng, f_lo=0.5, f_hi=4, beta=2.2))
    crack = (cr < 0.012) & (noise(shape, (W, H), rng, f_lo=0.1, f_hi=1, beta=2) > 1.05)
    lum = np.where(crack, lum * 0.8, lum)
    oil = np.clip(noise(shape, (W, H), rng, f_lo=1, f_hi=6, beta=2) - 2.2, 0, 1) * np.exp(-((U - 0.25) / 0.05) ** 2 - ((U - 0.75) / 0.05) ** 2 * 0)
    lum *= 1 - oil * 0.2
    tint = np.zeros(shape + (3,))
    vv = (np.arange(h) + 0.5) / h
    # Resurfacing history: the road is laid in runs of 40-200 m of different age, each a slightly
    # different tone, met by a sharp transverse joint sealed with a dark overband.
    cuts = np.sort(rng.uniform(0, 1, max(2, int(H / 110))))
    seg = np.searchsorted(cuts, vv) % len(cuts)
    age = rng.uniform(0.9, 1.08, len(cuts))[seg]
    lum *= age[:, None]
    for c_ in cuts:
        dv = np.abs(((vv - c_ + 0.5) % 1) - 0.5) * H
        band = np.exp(-(dv / 0.08) ** 2)[:, None]
        lum *= 1 - 0.35 * band
        rough = rough - 0.4 * band
    # Overbanding along the centre joint on some runs (shiny black strip)
    ob = (rng.random(len(cuts)) < 0.08)[seg][:, None] & (np.abs(U - 0.5) < 0.008)
    lum = np.where(ob, lum * 0.8, lum)
    rough = np.where(ob, 0.35, rough)
    flags = set(kind.split("+")) if kind else set()
    if flags & {"bumpy", "patched"}:
        # rectangular repairs: darker, newer, sharp-edged
        for _ in range(int(H / 5)):
            u0 = rng.uniform(0.05, 0.75)
            uw = rng.uniform(0.15, 0.45)
            v0 = rng.uniform(0, 1)
            vl = rng.uniform(1.0, 6.0) / H
            inv = ((vv - v0) % 1) < vl
            inu = (u >= u0) & (u <= min(u0 + uw, 0.98))
            m = inv[:, None] & inu[None, :]
            f = rng.uniform(0.78, 0.9)
            lum = np.where(m, lum * f, lum)
            rough = np.where(m, rough * 0.85, rough)
        # bitumen crack sealing: black squiggles
        seal = (np.abs(noise(shape, (W, H), rng, f_lo=0.3, f_hi=3, beta=2.3)) < 0.03) & \
               (noise(shape, (W, H), rng, f_lo=0.1, f_hi=1, beta=2) > 0.3)
        seal = blur(seal.astype(float), 1.0) > 0.25
        lum = np.where(seal, lum * 0.45, lum)
        rough = np.where(seal, 0.3, rough)
    if "shaded" in flags:
        moss = np.clip((noise(shape, (W, H), rng, f_lo=0.5, f_hi=8, beta=2) + 0.5) * grime * 1.5, 0, 1)
        tint = tint + moss[..., None] * (np.array([-0.03, 0.02, -0.035]))   # halved: a green cast in the shade (review-v16g, green road)
        lum *= 1 - 0.08 * np.exp(-(edge / 0.15) ** 2)
        leaves = (noise(shape, (W, H), rng, f_lo=10, f_hi=40, beta=1) > 1.9) & (edge < 0.2)
        tint = tint + leaves[..., None] * np.array([0.10, 0.02, -0.08])
    rgb = lum[..., None] * (1 + tint)
    return rgb, np.clip(rough, 0.05, 1)


def _road_wear(lum, rough, flags, U, u, edge, grime, size_m, rng):
    """The wear layer's plain and patched kinds (see macro_road): `lum`/`rough` already carry the wheel tracks,
    edge grime and ragged margin."""
    W, H = size_m
    shape = lum.shape
    h = shape[0]
    vv = (np.arange(h) + 0.5) / h
    tint = np.zeros(shape + (3,))
    if "patched" in flags:
        # a sealed centre joint on some runs (Crosby, Milntown: F26 f_0059, f_0104), the seal a little shiny
        runs = np.sort(rng.uniform(0, 1, max(2, int(H / 90))))
        rseg = np.searchsorted(runs, vv) % len(runs)
        show = (rng.random(len(runs)) < 0.4)[rseg]
        shift = rng.uniform(-0.03, 0.03, len(runs))[rseg]
        joint = show[:, None] & (np.abs(U - 0.5 - shift[:, None]
                                        - 0.004 * noise((h, 1), (1, H), rng, f_lo=0.5, beta=2)[:, 0][:, None]) < 0.003)
        lum = np.where(joint, lum * 0.8, lum)
        rough = np.where(joint, 0.4, rough)
        # rectangular repairs, newer (darker) and older (near the road's tone), sharp-edged: about 50 per km
        # (ESTIMATED from "more patches in Kirk Michael, Ramsey and Glencrutchery Road", F17), most in the lanes
        for _ in range(int(H / 20)):
            u0 = rng.uniform(0.05, 0.75)
            uw = rng.uniform(0.12, 0.4)
            v0 = rng.uniform(0, 1)
            vl = rng.uniform(1.0, 5.0) / H
            inv = ((vv - v0) % 1) < vl
            inu = (u >= u0) & (u <= min(u0 + uw, 0.98))
            m = inv[:, None] & inu[None, :]
            f = rng.uniform(0.84, 0.97)
            lum = np.where(m, lum * f, lum)
            rough = np.where(m, rough * 0.88, rough)
        # bitumen crack sealing: dark squiggles, rarer and less black than the old bumpy kind
        seal = (np.abs(noise(shape, (W, H), rng, f_lo=0.3, f_hi=3, beta=2.3)) < 0.02) & \
               (noise(shape, (W, H), rng, f_lo=0.1, f_hi=1, beta=2) > 0.6)
        seal = blur(seal.astype(float), 1.0) > 0.25
        lum = np.where(seal, lum * 0.6, lum)
        rough = np.where(seal, 0.35, rough)
    if "shaded" in flags:
        moss = np.clip((noise(shape, (W, H), rng, f_lo=0.5, f_hi=8, beta=2) + 0.5) * grime * 1.5, 0, 1)
        tint = tint + moss[..., None] * (np.array([-0.03, 0.02, -0.035]))
        lum *= 1 - 0.08 * np.exp(-(edge / 0.15) ** 2)
        leaves = (noise(shape, (W, H), rng, f_lo=10, f_hi=40, beta=1) > 1.9) & (edge < 0.2)
        tint = tint + leaves[..., None] * np.array([0.10, 0.02, -0.08])
    return lum[..., None] * (1 + tint), np.clip(rough, 0.05, 1)


def macro_wall(shape, size_m, rng, streak=0.06, var=0.08, hue=0.03):
    """hue: warm-to-cold drift across the wall (0.03 suits stone and brick; painted render wants about 0.005,
    or a white house reads as blue-and-tan stone: accuracy pass 12 Dec, Ballacraine)."""
    a = noise(shape, size_m, rng, f_lo=0.1, f_hi=2, beta=2.2)
    s = noise(shape, size_m, rng, f_lo=0.2, f_hi=3, beta=2, aniso=(1, 0.15))
    lum = 1 + a * var - np.clip(s, 0, None) * streak
    b = noise(shape, size_m, rng, f_lo=0.1, f_hi=2, beta=2)
    return np.stack([lum * (1 + hue * b), lum, lum * (1 - hue * b)], -1)


def macro_moor_mosaic(shape, size_m, rng, tussock_per_m2=1.3, tussock_r=(0.16, 0.42), heather=0.12, rush=0.08,
                      bilberry=0.05, tracks=6, peat=0.012, stones=0.004, drift=1.0, contrast=1.0,
                      drift_tone=None):
    """Manx moor seen from 1-300 m (Mountain look v2, 13 Dec; evaluation-20261213 item 2): the mosaic the films show
    between the 2 m grain and the 10-160 m colour drifts (vertex colour, pipeline/vcol.py). One 256 m tile, 4096 px
    (6 cm a texel). Layers, all smaller than ~20 m so the 256 m repeat has nothing large to give it away:
      sward       short green-straw grass between everything, with a 2-20 m wet/dry field (greener where wet)
      tussocks    irregular clumps 0.3-0.85 m across with streaks radiating from the heart, straw tops (last year's
                  purple moor-grass) over a dark shaded rim, about tussock_per_m2 seeds a square metre, fewer where wet
      rush        dark green clumps 0.4-1.5 m in the wet hollows
      heather     dark olive patches 1-6 m with a fine twiggy texture, on the dry ground
      bilberry    bright green patches 0.4-2 m in and beside the heather
      sheep paths 0.25-0.4 m wide, paler and barer, wandering across the tile
      peat, stone the odd bare peat scar 0.5-2.5 m, small grey stones
    The palette is held near the moor's own mean hue (low saturation), so normalising to the material colour does not
    push any layer purple or orange. SEEN (2023 onboard 42.5-53.5 km, s_43000-s_53500): straw tussocks to the verge,
    darker heather in patches, bright green bilberry, rushes in wet ground, paths and bare peat at the bank tops.
    ESTIMATED: every size, share and colour (relative only: the material's colour sets the mean). Returns a colour
    multiplier (H, W, 3)."""
    from scipy.spatial import cKDTree as _T
    h, w = shape
    W, H = size_m
    f32 = np.float32
    col = lambda *v: np.array(v, f32)
    straw, straw2 = col(0.62, 0.585, 0.44), col(0.68, 0.645, 0.49)
    sward, sward_wet = col(0.46, 0.48, 0.36), col(0.41, 0.47, 0.33)
    base_dk = col(0.31, 0.32, 0.24)
    rush_c = col(0.27, 0.32, 0.21)
    heath, heath2 = col(0.30, 0.305, 0.235), col(0.39, 0.38, 0.29)
    bilb = col(0.40, 0.48, 0.28)
    path_c = col(0.56, 0.53, 0.45)
    peat_c = col(0.25, 0.21, 0.18)
    stone_c = col(0.60, 0.59, 0.56)
    yy, xx = np.mgrid[0:h, 0:w].astype(f32)
    X = (xx + 0.5) * f32(W / w)
    Y = (yy + 0.5) * f32(H / h)
    del xx, yy
    # wet/dry field 2-20 m, and a slower one for how tussocky the ground is
    wet = noise(shape, size_m, rng, f_lo=0.05, f_hi=0.5, beta=2.2).astype(f32)
    tus_amt = noise(shape, size_m, rng, f_lo=0.06, f_hi=0.4, beta=2.0).astype(f32)
    fine = noise(shape, size_m, rng, f_lo=2.0, f_hi=8.0, beta=1.0).astype(f32)
    rgb = sward[None, None, :] + (sward_wet - sward)[None, None, :] * np.clip(wet * 0.5 + 0.5, 0, 1)[..., None]
    rgb = rgb * (1 + 0.08 * fine[..., None])
    # straw through the sward everywhere (last year's dead grass), more on the dry ground
    st_mix = np.clip(0.38 - 0.18 * wet + 0.14 * noise(shape, size_m, rng, f_lo=0.5, f_hi=4, beta=1.5).astype(f32), 0, 0.75)
    rgb = rgb + (straw - rgb) * st_mix[..., None]
    del st_mix
    # tussocks: nearest seed per texel (wrapped), its offset gives angle and distance for an irregular, streaky clump
    n = int(W * H * tussock_per_m2)
    pts = rng.random((n, 2)) * [W, H]
    tiled = np.concatenate([pts + [dx * W, dy * H] for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    d, i = _T(tiled).query(np.c_[X.ravel(), Y.ravel()], workers=-1)
    idx = (i % n).reshape(shape)
    dx = (X.ravel() - tiled[i, 0]).reshape(shape).astype(f32)
    dy = (Y.ravel() - tiled[i, 1]).reshape(shape).astype(f32)
    del d, i, tiled
    th = np.arctan2(dy, dx)
    dist = np.sqrt(dx * dx + dy * dy)
    del dx, dy
    r_cell = rng.uniform(*tussock_r, n).astype(f32)
    ph = rng.uniform(0, 2 * np.pi, (n, 3)).astype(f32)
    kk = rng.integers(7, 13, n).astype(f32)
    tone = rng.uniform(0.0, 1.0, n).astype(f32)
    p_ = ph[idx]
    r = r_cell[idx] * (1 + 0.22 * np.sin(3 * th + p_[..., 0]) + 0.12 * np.sin(5 * th + p_[..., 1]))
    t = dist / r
    keep = (tus_amt * 0.6 + 0.55 - 0.25 * wet) > rng.uniform(0, 1, n).astype(f32)[idx]
    inside = np.clip((1.0 - t) / 0.15, 0, 1) * keep                       # soft edge
    blades = np.sin(kk[idx] * th + p_[..., 2] + 3.0 * t) * 0.5 + 0.5    # streaks radiating, a little swirled
    top = straw[None, None, :] + (straw2 - straw)[None, None, :] * tone[idx][..., None]
    top = top + (sward - top) * (0.25 * (1 - tone[idx]))[..., None]   # some tussocks greener
    tcol = top * (0.86 + 0.20 * blades[..., None])
    tcol = tcol + (base_dk - tcol) * np.clip((t - 0.55) / 0.45, 0, 1)[..., None] ** 1.5   # shaded rim
    tcol = tcol * (0.92 + 0.08 * np.clip(t * 2, 0, 1))[..., None]                      # the heart a little shaded too
    ring = np.clip(1 - np.abs(t - 1.08) / 0.18, 0, 1) * keep                       # shadow on the sward at the foot
    rgb = rgb * (1 - 0.18 * ring)[..., None]
    rgb = rgb + (tcol - rgb) * inside[..., None]
    del th, dist, t, r, p_, blades, top, tcol, ring, inside, keep, idx
    # rush clumps in the wet hollows
    rn = noise(shape, size_m, rng, f_lo=0.6, f_hi=3.0, beta=1.6).astype(f32)
    rmask = np.clip((rn + 1.2 * wet - (2.4 - rush * 6)) * 2.5, 0, 1)
    streak = noise(shape, size_m, rng, f_lo=5, f_hi=8, beta=0.5).astype(f32)
    rgb = rgb + (rush_c * (1 + 0.15 * streak[..., None]) - rgb) * rmask[..., None]
    del rn, rmask
    # heather patches on the dry ground
    hn = noise(shape, size_m, rng, f_lo=0.15, f_hi=1.0, beta=2.0).astype(f32)
    thr = 1.6 - heather * 4.5
    edge_n = noise(shape, size_m, rng, f_lo=1.5, f_hi=6, beta=1.2).astype(f32)
    hmask = np.clip((hn - 0.6 * wet + 0.25 * edge_n - thr) * 3.0, 0, 1)
    tw = noise(shape, size_m, rng, f_lo=3, f_hi=8, beta=0.8).astype(f32)
    hcol = heath[None, None, :] + (heath2 - heath)[None, None, :] * np.clip(tw * 0.6 + 0.4, 0, 1)[..., None]
    hcol = hcol + (straw - hcol) * np.clip(fine * 0.25 + 0.05, 0, 0.3)[..., None]    # straw through the heather
    rgb = rgb + (hcol - rgb) * hmask[..., None]
    del hcol, edge_n
    # bilberry, beside and in the heather
    bn = noise(shape, size_m, rng, f_lo=0.5, f_hi=2.5, beta=1.6).astype(f32)
    bmask = np.clip((bn + 0.8 * hn - (2.6 - bilberry * 8)) * 3.0, 0, 1)
    rgb = rgb + (bilb * (1 + 0.12 * tw[..., None]) - rgb) * bmask[..., None]
    del bn, hn, tw, bmask, hmask
    # sheep paths: wandering lines across the tile (wrapped), paler and barer
    pp = []
    for _ in range(tracks):
        p = rng.uniform(0, 1, 2) * [W, H]
        a = rng.uniform(0, 2 * np.pi)
        for _ in range(int(rng.uniform(60, 200) / 0.2)):
            a += rng.normal(0, 0.06)
            p = p + 0.2 * np.array([np.cos(a), np.sin(a)])
            pp.append(p % [W, H])
    if pp:
        P_ = np.asarray(pp)
        P_ = np.concatenate([P_ + [dx_ * W, dy_ * H] for dx_ in (-1, 0, 1) for dy_ in (-1, 0, 1)])
        d = _T(P_).query(np.c_[X.ravel(), Y.ravel()], distance_upper_bound=0.5, workers=-1)[0].reshape(shape).astype(f32)
        pw = 0.15 + 0.05 * noise(shape, size_m, rng, f_lo=0.1, f_hi=1, beta=2).astype(f32)
        pm = np.clip((pw - d) / 0.06, 0, 1) * np.clip(0.45 + 0.3 * fine, 0, 0.7)
        rgb = rgb + (path_c - rgb) * pm[..., None]
        del d, pm, pw
    del X, Y
    # bare peat scars and stones
    pn = noise(shape, size_m, rng, f_lo=0.3, f_hi=2.0, beta=1.8).astype(f32)
    pmask = np.clip((pn - (3.6 - peat * 60)) * 4.0, 0, 1)
    rgb = rgb + (peat_c - rgb) * pmask[..., None]
    sn = noise(shape, size_m, rng, f_lo=3, f_hi=8, beta=0.5).astype(f32)
    smask = np.clip((sn - (3.6 - stones * 100)) * 4.0, 0, 1) * np.clip(pmask * 2 + 0.2, 0, 1)
    rgb = rgb + (stone_c - rgb) * smask[..., None]
    # drift at 7-40 m (tone and straw-against-green), so the hillside beyond the mosaic's reach is not one flat sheet
    # once the mips have averaged the small layers away; still nothing near the 256 m repeat
    dl = noise(shape, size_m, rng, f_lo=0.025, f_hi=0.15, beta=2.0).astype(f32)
    dh = noise(shape, size_m, rng, f_lo=0.025, f_hi=0.15, beta=2.0).astype(f32)
    # drift_tone: the brightness part alone (default = drift); the hue part keeps drift, so the colour is unchanged
    dt = drift if drift_tone is None else float(drift_tone)
    rgb = rgb * (1 + dt * 0.10 * dl)[..., None] * (1 + drift * 0.06 * dh[..., None] * np.array([1.0, 0.2, -1.2], f32))
    if contrast != 1.0:
        m = rgb.reshape(-1, 3).mean(0)
        rgb = m + (rgb - m) * contrast
    return np.clip(rgb, 0.02, None).astype(np.float64)


def macro_moor_face(shape, size_m, rng, heather=0.22, bilberry=0.07, bracken=0.06, straw=0.30, peat=0.0,
                    streak=0.28, contrast=1.0, clump_heather=0.0, clump_m=0.8, clump_gap=0.12, clump_tone=0.10,
                    heath_tone=None, stones=0.0, stone_m=(0.06, 0.30), peat_c=None, peat_m=0.6):
    """The Mountain's cut-bank faces (moor_bank; mountain faces, 15 Dec 2026), seen side-on at 2-30 m. The faces drew
    the ground's mosaic (macro_moor_mosaic), a top-down view: tussocks as round clumps with dark rims, sheep paths, grey
    stones and peat scars, and a blue-grey 7-40 m drift. Stood up on a face at 5-30 m those read as cobbles in a raw cut
    (44,500 L, 46,600 L, 53,000 L renders of 0.31.0). The films show the faces grown over: grass, straw, heather in
    soft drifts, the odd bright patch of bilberry or bracken, and bare earth only where the survey notes it. Here, in
    the mosaic's own palette (the material colour sets the mean, so the mean albedo is unchanged):
      sward/straw  green grass and last year's straw, mixed over 0.3-4 m, drawn in streaks along v (the grass falls
                   down the face; `streak` = how much longer than wide)
      heather      dark olive drifts 0.6-4 m with ragged edges (`heather` of the face)
      bilberry     bright green patches 0.3-1.5 m in and beside the heather
      bracken      fresh green fronds in patches 0.5-2 m
      peat         bare dark earth scars (0 by default: the films show them only in places, a geometry matter);
                   `peat_c` their colour, `peat_m` their size (metres)
      stones       (cut faces v3, 0.36) grey-brown stones `stone_m` across showing through the turf, `stones` of the
                   face, each lit on its top edge and shaded under it (the cut faces' "earth and rock", 54,456 L)
      heath_tone   (cut faces v3) the heather colours x these (browner and darker: the films' heather on the faces
                   reads brown-olive, G/R 0.88, against the grass's 0.95)
    No tussock rings, no stones, no sheep paths, no blue drift. ESTIMATED: every share and size; SEEN: the kinds and
    that they lie in drifts (2023 onboard 44,500-54,400). Returns a colour multiplier (H, W, 3)."""
    f32 = np.float32
    col = lambda *v: np.array(v, f32)
    straw_c, straw2 = col(0.62, 0.585, 0.44), col(0.68, 0.645, 0.49)
    sward, sward2 = col(0.46, 0.48, 0.36), col(0.42, 0.47, 0.32)
    heath, heath2 = col(0.31, 0.335, 0.215), col(0.38, 0.39, 0.26)     # olive, a little greener than the ground's
    bilb = col(0.42, 0.50, 0.29)
    brack = col(0.40, 0.50, 0.26)
    peat_c = col(*(peat_c or (0.36, 0.30, 0.24)))
    if heath_tone is not None:
        heath, heath2 = heath * col(*heath_tone), heath2 * col(*heath_tone)
    an = (1.0, 1.0 + float(streak))          # features longer along v than along u
    wet = noise(shape, size_m, rng, f_lo=0.1, f_hi=1.0, beta=2.0).astype(f32)
    fine = noise(shape, size_m, rng, f_lo=2.0, f_hi=10.0, beta=1.0, aniso=(1.0, 1.0 + 2 * float(streak))).astype(f32)
    rgb = sward[None, None, :] + (sward2 - sward)[None, None, :] * np.clip(wet * 0.5 + 0.5, 0, 1)[..., None]
    sn = noise(shape, size_m, rng, f_lo=0.25, f_hi=3.0, beta=1.6, aniso=an).astype(f32)
    st_mix = np.clip(straw + 0.22 * sn - 0.10 * wet, 0, 0.85)
    stc = straw_c[None, None, :] + (straw2 - straw_c)[None, None, :] * np.clip(fine * 0.4 + 0.5, 0, 1)[..., None]
    rgb = rgb + (stc - rgb) * st_mix[..., None]
    rgb = rgb * (1 + 0.07 * fine[..., None])
    del st_mix, stc
    hn = noise(shape, size_m, rng, f_lo=0.25, f_hi=1.6, beta=2.0, aniso=an).astype(f32)
    edge_n = noise(shape, size_m, rng, f_lo=1.0, f_hi=5.0, beta=1.2, aniso=an).astype(f32)
    thr = 1.6 - heather * 4.5
    hmask = np.clip((hn - 0.4 * wet + 0.15 * edge_n - thr) * 1.6, 0, 0.95)   # soft, ragged, never quite solid
    tw = noise(shape, size_m, rng, f_lo=3, f_hi=10, beta=0.8).astype(f32)
    hcol = heath[None, None, :] + (heath2 - heath)[None, None, :] * np.clip(tw * 0.5 + 0.5, 0, 1)[..., None]
    rgb = rgb + (hcol - rgb) * hmask[..., None]
    del hcol
    bn = noise(shape, size_m, rng, f_lo=0.3, f_hi=1.8, beta=1.6).astype(f32)
    bmask = np.clip((bn + 0.7 * hn - (2.6 - bilberry * 8)) * 2.5, 0, 1)
    rgb = rgb + (bilb * (1 + 0.10 * tw[..., None]) - rgb) * bmask[..., None]
    kn = noise(shape, size_m, rng, f_lo=0.4, f_hi=2.5, beta=1.8).astype(f32)
    kmask = np.clip((kn - 0.5 * hn - (2.6 - bracken * 8)) * 2.5, 0, 1)
    rgb = rgb + (brack * (1 + 0.12 * fine[..., None]) - rgb) * kmask[..., None]
    del bn, kn, bmask, kmask, hn, tw, edge_n
    if peat > 0:
        pn = noise(shape, size_m, rng, f_lo=0.3 * 0.6 / peat_m, f_hi=2.0 * 0.6 / peat_m, beta=1.8).astype(f32)
        pmask = np.clip((pn - (3.6 - peat * 60)) * 3.0, 0, 1)
        rgb = rgb + (peat_c - rgb) * pmask[..., None]
    if clump_heather > 0:
        # clumps (moor_face_v2, 15 Dec): the face as separate clumps `clump_m` across, as the films show it at 3-15 m
        # (2023 onboard 53,600 L, 54,450 L): `clump_heather` of them dark heather (more inside the heather drifts), the
        # rest grass and straw a little lighter or darker each (`clump_tone`), shaded where two clumps meet
        # (`clump_gap`). The grain (texgen.moor_tussock) draws what is inside a clump.
        W_, H_ = size_m
        n_ = max(16, int(W_ * H_ / (clump_m ** 2 * 0.8)))
        c1, c2, ci, cn = cells(shape, size_m, n_, rng, stretch=(1.0, 1.0 / (1.0 + 0.6 * float(streak))))
        ht = np.zeros(cn, f32)
        np.add.at(ht, ci.ravel()[::97], (hmask.ravel()[::97] > 0.3).astype(f32))
        cnt = np.bincount(ci.ravel()[::97], minlength=cn).astype(f32)
        hshare = ht / np.maximum(cnt, 1)                                   # the clump's share inside a heather drift
        is_h = rng.random(cn) < np.clip(clump_heather + 0.5 * (hshare - hshare.mean()), 0, 0.9)
        tone = (1 + clump_tone * rng.uniform(-1, 1, cn)).astype(f32)
        hc = (heath * rng.uniform(0.85, 1.1, cn)[:, None]).astype(f32)
        edge = np.clip((c2 - c1) / (0.08 * clump_m), 0, 1).astype(f32)      # 0 where two clumps meet
        px_ = shape[1] / W_                                                    # texels a metre
        rag = noise(shape, size_m, rng, f_lo=2.0 / clump_m, f_hi=8.0 / clump_m, beta=1.0).astype(f32)
        hm = blur(is_h[ci].astype(f32), 0.05 * clump_m * px_)                 # soft, ragged clump outlines, no polygons
        hm = np.clip((hm - 0.5 + 0.18 * rag) * 3.0 + 0.5, 0, 1).astype(f32)
        tf = blur(tone[ci], 0.08 * clump_m * px_).astype(f32)
        hcf = blur(hc[ci], 0.05 * clump_m * px_).astype(f32)
        rgb = rgb * tf[..., None]
        rgb = rgb + (hcf - rgb) * (hm * (0.6 + 0.3 * edge))[..., None]
        rgb = rgb * (1 - clump_gap * (1 - edge) * (0.6 + 0.4 * np.clip(rag + 0.5, 0, 1)))[..., None]
        del c1, c2, ci, edge, rag, hm, tf, hcf
    if stones > 0:
        # stones through the turf (cut faces v3): flattened ellipses, pale grey-brown, a lit top edge and a dark lip
        # under each, so they read as stone set in the face, not as pale blotches. ESTIMATED sizes and share.
        W_, H_ = size_m
        px_ = shape[1] / W_
        n_st = int(W_ * H_ * stones / (np.pi * (np.mean(stone_m) / 2) ** 2 * 0.6))
        st_c = [col(0.56, 0.54, 0.48), col(0.48, 0.46, 0.41), col(0.62, 0.58, 0.50)]
        srgb, sh_, scov = ellipses(shape, size_m, n_st, rng, (stone_m[0] / 2, stone_m[1] / 2), 1.7, st_c, [1.0, 0.8, 0.5])
        scov = scov.astype(f32)
        lip = np.clip(np.roll(scov, -max(1, int(0.03 * px_)), axis=0) - scov, 0, 1)    # the shade just under a stone
        top = np.clip(scov - np.roll(scov, max(1, int(0.02 * px_)), axis=0), 0, 1)     # its lit upper edge
        rgb = rgb * (1 - scov[..., None]) + srgb.astype(f32) * (0.92 + 0.08 * fine[..., None]) * scov[..., None]
        rgb = rgb * (1 - 0.45 * lip[..., None]) * (1 + 0.18 * top[..., None])
        del srgb, sh_, scov, lip, top
    if contrast != 1.0:
        m = rgb.reshape(-1, 3).mean(0)
        rgb = m + (rgb - m) * contrast
    return np.clip(rgb, 0.02, None).astype(np.float64)


def macro_paint_wear(shape, size_m, rng, var=0.06, hue=0.0, grime=0.10, grime_rgb=(0.86, 0.84, 0.80), worn=0.10,
                     worn_level=0.50, speckle=0.06, cracks=0.30, crack_level=0.55, fade_rgb=(1.0, 1.0, 1.0), fade=0.0):
    """Worn road paint (T-041; Chris, 17 Dec 2026 after 0.36.0: "Line paintings are too perfect: we need to add some
    general wear and discolouration to them"). A colour multiplier for the paint's base map, in world metres (the paint
    takes ground UVs, scenery.metre_uvs), 1.0 = the clean paint of 0.36.0. Not normalised to mean 1 by textures.py
    (`keep_level`): the paint as a whole comes out a little darker and dirtier, as the films show it. Layers:
      grime   low-frequency dirt and tyre grime, darker and warmer (grime: its depth, grime_rgb its colour);
      worn    blotches where the paint is worn thin, towards the asphalt under it (worn: share of the area, worn_level:
              their brightness as a share of the clean paint; asphalt is about 0.45 of white paint);
      speckle small chips where the aggregate shows through (share of the area);
      cracks  thin lines where the road's cracks run through the paint (cracks: strength 0..1, crack_level: brightness);
      fade    the paint's own colour bleached in patches (fade_rgb: what a fully faded texel is multiplied by, e.g. a
              yellow line going pale: (1.02, 1.04, 1.9); fade: how far, 0..1).
    SEEN (docs/road-paint.md "Wear and discolouration"): 2022 car film and 2023 onboard. ESTIMATED: every size and level."""
    h, w = shape
    one = np.ones(shape)
    lum = 1 + var * noise(shape, size_m, rng, f_lo=0.05, f_hi=0.8, beta=2.2)
    rgb = np.stack([lum * (1 + hue * 0.5), lum, lum * (1 - hue * 0.5)], -1)
    # grime: a 1-4 m mottle, dirt settling where tyres leave it
    g_ = noise(shape, size_m, rng, f_lo=0.15, f_hi=1.2, beta=2.0)
    g_ = np.clip(0.5 + 0.35 * g_, 0, 1)
    rgb = rgb * (1 - grime * g_[..., None] * (1 - np.asarray(grime_rgb)))
    rgb = rgb * (1 - grime * 0.6 * g_)[..., None]
    # worn blotches: 5-40 cm patches, soft-edged
    b_ = noise(shape, size_m, rng, f_lo=1.0, f_hi=6.0, beta=2.2) + 0.6 * noise(shape, size_m, rng, f_lo=0.3, f_hi=1.5, beta=2.0)
    thr = np.quantile(b_, 1.0 - max(min(worn, 0.95), 0.0)) if worn > 0 else np.inf
    wb = np.clip((b_ - thr) * 2.5, 0, 1)
    rgb = mix(rgb, rgb * worn_level, wb[..., None] * one[..., None])
    # chips: 1-3 cm specks
    s_ = noise(shape, size_m, rng, f_lo=12.0, f_hi=40.0, beta=1.0)
    sthr = np.quantile(s_, 1.0 - max(min(speckle, 0.9), 0.0)) if speckle > 0 else np.inf
    sp = np.clip((s_ - sthr) * 3.0, 0, 1)
    rgb = mix(rgb, rgb * (worn_level * 0.9), sp[..., None] * one[..., None])
    # cracks: the zero contours of a 0.3-2 m noise, a texel or two wide, broken up along their length
    if cracks > 0:
        c_ = noise(shape, size_m, rng, f_lo=0.4, f_hi=2.5, beta=2.6)
        line = np.exp(-(c_ / 0.03) ** 2)                 # about 2-3 % of the area near a zero contour (ESTIMATED)
        brk = np.clip(noise(shape, size_m, rng, f_lo=0.5, f_hi=3.0, beta=2.0) + 0.3, 0, 1)
        cr = np.clip(line * brk * cracks * 1.6, 0, 1)
        rgb = mix(rgb, rgb * crack_level, cr[..., None] * one[..., None])
    # fade: the pigment bleached in broad patches (yellow lines go pale cream)
    if fade > 0:
        f_ = np.clip(0.5 + 0.5 * noise(shape, size_m, rng, f_lo=0.1, f_hi=0.8, beta=2.0), 0, 1) * fade
        rgb = rgb * (1 + f_[..., None] * (np.asarray(fade_rgb) - 1))
    return np.clip(rgb, 0.02, None).astype(np.float64)


def macro_hedge(shape, size_m, rng, lump_m=(1.4, 4.2), cover=1.6, squash=0.8, light=(0.25, 0.75, 0.6), lit=0.9,
                deep=1.6, amp=0.22, hue=0.05, fine=0.06, warp=0.2, clump=0.12):
    """T-113 round 3: a hedge face's light and shade in bushes, as a macro multiplied over the photographic leaf tile
    (the hedge's sBase / IBL overlay, its own UV scale, 64-128 m a tile: no repeat a rider can follow). The 4 m leaf
    tile carries leaves only (photo_hedge_face evens the photo's light); this carries the masses the films show (2023
    onboard at 9,590 and 33,300 R: lumps 1-3 m across lit from above, dark hollows between and under them).
    Domes lump_m across (UV metres: the hedge's face UVs are metres x uv_scale 1.4), cover x the area, squash: height
    over width; their union is a height field, shaded by a light from above and in front (light: across, up, out) with
    lit x its slope, the hollows (below the field's local mean) darkened by deep. Normalised to mean 1 with a standard
    deviation of amp; hue: the lit tops a little warmer, the hollows a little bluer; fine: soft sub-lump mottle; warp,
    clump: the outlines and tops broken up (below).
    Image row 0 is the top (high v), so up is -row. Periodic."""
    h, w = shape
    W, H = size_m
    px = w / W
    A = W * H
    rad = []
    area = 0.0
    while area < cover * A:
        r = float(rng.uniform(*lump_m)) / 2
        rad.append(r)
        area += np.pi * r * r * squash
    n = len(rad)
    pts = rng.random((n, 2)) * [W, H]
    hf = np.zeros((h, w))
    for (cx, cy), r in zip(pts, rad):
        rx, ry = r, r * squash
        x0, x1 = int(np.floor((cx - rx) * px)), int(np.ceil((cx + rx) * px))
        y0, y1 = int(np.floor((cy - ry) * px)), int(np.ceil((cy + ry) * px))
        xs = np.arange(x0, x1 + 1)
        ys = np.arange(y0, y1 + 1)
        dx = ((xs + 0.5) / px - cx) / rx
        dy = ((ys + 0.5) / px - cy) / ry
        d2 = dx[None, :] ** 2 + dy[:, None] ** 2
        z = np.sqrt(np.clip(1 - d2, 0, None)) * ry * (0.7 + 0.6 * rng.random())
        yi, xi = np.ix_(ys % h, xs % w)
        hf[yi, xi] = np.maximum(hf[yi, xi], z)
    # the outlines and tops broken up: a domain warp (warp UV m, about 1 m features) and clumps of growth (clump x the
    # height, 0.5-1.4 m), so the masses are leafy bushes, not smooth balls
    if warp:
        wx = noise(shape, size_m, rng, f_lo=0.4, f_hi=2.0, beta=2.0) * warp * px
        wy = noise(shape, size_m, rng, f_lo=0.4, f_hi=2.0, beta=2.0) * warp * px
        yy, xx = np.mgrid[0:h, 0:w]
        hf = hf[(yy + wy).astype(int) % h, (xx + wx).astype(int) % w]
    if clump:
        hf = hf + clump * float(np.mean(rad)) * squash * noise(shape, size_m, rng, f_lo=0.7, f_hi=2.0, beta=1.8) * (hf > 0)
    hf = blur(hf, 0.06 * px)
    gy, gx = np.gradient(hf, 1.0 / px)
    up_slope = -gy                       # d(height)/d(v): rows run down
    L = np.asarray(light, float)
    L = L / np.linalg.norm(L)
    nrm = np.stack([-gx, -up_slope, np.ones_like(hf)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    lam = np.clip(nrm @ L, 0, 1)
    shade = (1 - lit) + lit * lam / max(float(lam.mean()), 1e-6)
    hol = blur(hf, 0.8 * px) - hf        # hollows: below the local mean height
    shade = shade * np.clip(1 - deep * np.clip(hol, 0, None), 0.25, 1)
    shade = shade * (1 + fine * noise(shape, size_m, rng, f_lo=1.0, f_hi=4.0, beta=1.6))
    lum = shade / shade.mean()
    lum = 1 + (lum - 1) * (amp / (lum.std() + 1e-9))
    t = np.clip(lum - 1, -1, 1)
    rgb = np.stack([lum * (1 + hue * t), lum, lum * (1 - 1.5 * hue * t)], -1)
    return np.clip(rgb, 0.05, None)


MACRO = {"ground": macro_ground, "road": macro_road, "wall": macro_wall, "moor_mosaic": macro_moor_mosaic,
         "moor_face": macro_moor_face, "paint_wear": macro_paint_wear}   # paint_wear: T-041 (worn road paint)
MACRO["hedge"] = macro_hedge   # T-113 round 3 (photo_hedge_masses)
