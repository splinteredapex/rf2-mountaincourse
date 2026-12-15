"""Race-day life beside the course (config/crowds.yaml, data/viewing_spots.csv): spectators by
published viewing spot and by settlement, marshals, flags and bunting, car parks full of cars and
motorbikes, campsites with tents and camper vans, cars on house drives, and sheep on the Mountain.

Everything is drawn from ONE cut-out atlas (material `crowd`, drawn here, our own art): people,
vehicles, tents, flags and sheep are alpha-tested cards, so a whole 100 m chunk of life is one object
per kind. Kinds (config/track.yaml performance): Crowds (people, flags, tents; High), Parked (cars,
bikes, vans; Medium), Livestock (sheep; High). None of them collide (they are not in SOLID).

Every placement is ESTIMATED (right kind of thing at a published spot, not a surveyed position).
build/<section>/crowd_spots.csv lists each spot with its resolved build station, side and head count;
build/<section>/life_items.csv lists every group placed.
"""
from __future__ import annotations

import csv
import math
import os
from pathlib import Path

import numpy as np
import shapely
import yaml
from PIL import Image, ImageDraw

import camp_kit

MAT = "crowd"
AW = AH = 4096                       # atlas size (px); v16m: 4096 for the rendered people (was 2048)
PERSON_CELL = (128, 256)             # one person: 1.0 m x 2.0 m card
PERSON_COLS = 16

# ----------------------------------------------------------------------------- atlas layout
# name -> (x, y, w, h) in atlas pixels, image row 0 at the top
CELLS: dict[str, tuple[int, int, int, int]] = {}
for _i in range(96):
    # v16m: people rendered from 3D figures (tools/render_crowd.py, assets/crowd/people.png) at 256 x 512 in the
    # right half and the bottom-left quarter; their side views (s<i>, the second card of the front rows) at
    # 128 x 256 where the drawn people were
    if _i < 64:
        CELLS[f"p{_i}"] = (2048 + (_i % 8) * 256, (_i // 8) * 512, 256, 512)
    else:
        CELLS[f"p{_i}"] = ((_i - 64) % 8 * 256, 2048 + (_i - 64) // 8 * 512, 256, 512)
    CELLS[f"s{_i}"] = ((_i % PERSON_COLS) * 128, (_i // PERSON_COLS) * 256, 128, 256)
for _k, _n in enumerate(("saloon", "hatch", "estate", "suv")):
    CELLS[_n] = (_k * 384, 1536, 384, 128)
CELLS["car_end"] = (1536, 1536, 128, 128)
CELLS["roof"] = (1664, 1536, 128, 128)
CELLS["tent_dome"] = (1792, 1536, 256, 128)
for _k, _n in enumerate(("van", "camper", "motorhome")):
    CELLS[_n] = (_k * 384, 1664, 384, 192)
CELLS["tent_bell"] = (1152, 1664, 256, 192)
CELLS["van_end"] = (1408, 1664, 192, 192)
CELLS["camper_end"] = (1600, 1664, 192, 192)
CELLS["pole"] = (1792, 1664, 32, 192)
CELLS["white"] = (1856, 1664, 64, 64)
# detail tiles of the 3D people (pipeline/people_tiles.py, config/crowds.yaml life3d.detail.texture; 15 Dec): 64 x 64 in
# the atlas's free corners: twelve along the bottom of the vehicle rows, six beside the white cell's column, two right of it
BODY_TILES = ("hd_m", "hd_f", "hd_sun", "hd_beard", "hd_old",
              "tr_tee", "tr_print", "tr_jacket", "tr_hoodie", "tr_shirt", "tr_leather", "tr_fleece",
              "lg_jeans", "lg_plain", "lg_leather", "ar_sleeve", "sk_skin", "sh_shoe", "hair", "cap")
_BT_XY = [(1280 + 64 * _k, 1984) for _k in range(12)] + [(1856 + 64 * (_k % 3), 1728 + 64 * (_k // 3)) for _k in range(6)] \
    + [(1920, 1664), (1984, 1664)]
for _n, (_x, _y) in zip(BODY_TILES, _BT_XY):
    CELLS[_n] = (_x, _y, 64, 64)
for _k, _n in enumerate(("bike_sport", "bike_naked", "bike_adv", "bike_tourer")):
    CELLS[_n] = (_k * 256, 1856, 256, 128)
for _k, _n in enumerate(("flag_manx", "flag_union", "flag_ireland", "flag_chequered")):
    CELLS[_n] = (1024 + _k * 256, 1856, 256, 128)
for _k in range(6):
    CELLS[f"sheep{_k}"] = (_k * 128, 1984, 128, 64)
CELLS["bunting"] = (768, 1984, 512, 64)

# people cells by use
STANDING = list(range(0, 48))
BACKS = list(range(48, 64))
SEATED = list(range(64, 76))
KIDS = list(range(76, 84))
MARSHALS = list(range(84, 92))
FLAG_WAVERS = list(range(92, 96))

# Course marshals (Chris, 13 Dec 2026: "orange boiler suit outfits, work in clusters ... and also wave flags";
# tools/render_marshals.py, tools/pack_marshals.py). The static set (assets/crowd/marshals.png) goes in the 8 marshal
# cells above; the flag wavers are a flip-book: material `marshal_wave`, frames marshal_wave00..NN.dds, each frame the
# 4 wavers side by side at the people's scale (256 px a metre), each waver's loop started a quarter later than the last,
# so a card's phase is its cell. config/crowds.yaml marshals.look / marshals.wave.
WAVE_MAT = "marshal_wave"
WAVERS = 4
WAVE_CELL = (512, 768)               # 2 x 3 m: room above the head for the flag
WAVE_FRAME = (2048, 1024)            # the 4 cells side by side at the foot of a power-of-two frame
WAVE_CARD_M = (2.0, 3.0)
ROOT = Path(__file__).resolve().parents[1]


def _cfg():
    p = ROOT / "config/crowds.yaml"
    return (yaml.safe_load(p.read_text()) or {}) if p.exists() else {}


def life_on():
    """config/crowds.yaml `enabled` (false from 0.36.0, Chris 15 Dec 2026): race-day people, flags and vehicles anywhere."""
    return bool(_cfg().get("enabled", True))


# White plastic chairs (review-v0.28.0 finding 7: Braddan's seated row sits on white plastic chairs, SEEN 2023 onboard
# 82.28-83.21 s; the rendered people sit on red and blue camping chairs). With crowds.yaml film.busy.seated.white_chairs
# these seated cells get their chair recoloured white in the atlas (cell -> chair hue, hue tolerance, least saturation:
# the cells whose clothes share no hue with the chair) and are kept for the seated rows; every other seated person
# uses the rest. ESTIMATED: the white's shade (0.86).
WHITE_CHAIR_CELLS = {64: (0.0, 0.04, 0.35), 67: (0.0, 0.04, 0.35), 68: (0.6, 0.06, 0.3), 70: (0.6, 0.06, 0.3)}


_WHITE_ON = {}


def white_chairs_on():
    """crowds.yaml film.busy.seated.white_chairs (false = as 0.28.0: every seated cell, coloured chairs)."""
    if "on" in _WHITE_ON:
        return _WHITE_ON["on"]
    sc_ = ((((_cfg().get("film") or {}).get("busy") or {}).get("seated")) or {})
    _WHITE_ON["on"] = bool(sc_.get("enabled", False) and sc_.get("white_chairs", False)) and os.environ.get("CROWD_SEATED", "1") != "0"
    return _WHITE_ON["on"]


def seated_cells(white=False):
    """The seated cells to draw from: the white-chair cells for film.busy.seated rows, the others elsewhere."""
    if not white_chairs_on():
        return sorted(CAMP_CUT_CELLS) if chair_back_cfg() else SEATED
    if white:
        return sorted(WHITE_CHAIR_CELLS)
    if chair_back_cfg():                    # people.chair_back: low-backed camping chairs and the white monoblocs
        return sorted(set(CAMP_CUT_CELLS) | set(WHITE_CHAIR_CELLS))
    return [i for i in SEATED if i not in WHITE_CHAIR_CELLS]


# The chair's form (15 Dec, review-v0.30.0 finding 1): the rendered seated people sit on folding camping chairs whose
# fabric back is a 0.52 m panel to 1.09 m, as high as the sitter's shoulders and above a child's head. Dark, it reads as
# a chair; white, it read from the saddle as a white board behind each person. The film's chairs are white monobloc
# garden chairs (SEEN 2023 82.28 s, crop: low backs at the sitters' shoulder blades, arms, splayed white legs, grass
# between them). crowds.yaml film.busy.seated.monobloc: the white chair's back is cut to back_top_m and narrowed to
# back_half_w_m either side of the sitter's centre, its top corners rounded (corner_m). ESTIMATED: 0.82 m and 0.24 m
# (a common monobloc: back top 0.80-0.88 m, back 0.42-0.48 m wide). false = as 0.30.0 (the full camping-chair back).
MONOBLOC = {"back_top_m": 0.82, "back_half_w_m": 0.24, "corner_m": 0.08}


def monobloc_cfg():
    """crowds.yaml film.busy.seated.monobloc: None when off, else MONOBLOC updated from the config's dict."""
    sc_ = ((((_cfg().get("film") or {}).get("busy") or {}).get("seated")) or {})
    m = sc_.get("monobloc", True)
    if m is False or os.environ.get("CROWD_MONOBLOC", "1") == "0":
        return None
    out = dict(MONOBLOC)
    if isinstance(m, dict):
        if not m.get("enabled", True):
            return None
        out.update({k: float(v) for k, v in m.items() if k in MONOBLOC})
    return out


def _whiten_chair(img, hue, tol, smin, white=(0.86, 0.86, 0.84), form=None):
    """img (RGBA floats) with the chair's pixels (its hue, saturated) turned white plastic, keeping their shading.
    form (monobloc_cfg()): the chair pixels above the monobloc's back, or beside its narrower back, are cut away. The
    cell is a 1 x 2 m card (its height is 2 m), feet at the bottom row."""
    import matplotlib.colors as mc
    rgb = np.clip(img[..., :3], 0, 1)
    hsv = mc.rgb_to_hsv(rgb)
    dh = np.abs(((hsv[..., 0] - hue + 0.5) % 1.0) - 0.5)
    m = (dh < tol) & (hsv[..., 1] > smin) & (img[..., 3] > 0.05)
    if not m.any():
        return img
    lum = np.clip(hsv[..., 2] / float(np.median(hsv[..., 2][m])), 0.4, 1.25)[..., None] * np.array(white)
    out = img.copy()
    out[..., :3] = np.where(m[..., None], np.clip(lum, 0, 1), rgb)
    if form:
        h, w = img.shape[:2]
        ppm = h / 2.0
        zz = (h - 1 - np.arange(h))[:, None] / ppm                 # height above the feet, m
        cols = np.where(m.any(0))[0]
        cx = (cols.min() + cols.max()) / 2.0 if len(cols) else w / 2.0
        xx = np.abs(np.arange(w)[None, :] - cx) / ppm               # sideways from the chair's centre, m
        top, hw_, r = form["back_top_m"], form["back_half_w_m"], form["corner_m"]
        # the back (above the arms, 0.62 m) narrowed; its top corners rounded with radius r
        back = zz > 0.62
        dx_, dz_ = np.maximum(xx - (hw_ - r), 0.0), np.maximum(zz - (top - r), 0.0)
        cut = (zz > top) | (back & (xx > hw_)) | (back & (dx_ * dx_ + dz_ * dz_ > r * r))
        cut = cut & m
        out[..., 3] = np.where(cut, 0.0, out[..., 3])
    return out


# The camping chairs' backs (review-v0.31.0 finding 6: St Ninian's 600 L, Rhencullen, Handley's: the seated card's
# 0.62 m red, blue or grey fabric back, top 1.09 m and 0.52 m wide, reads from the saddle as a coloured board behind
# the sitter's head, lap-wide, not only Braddan's white chairs). crowds.yaml people.chair_back: the seated cells whose
# clothes share no colour with their chair (CAMP_CUT_CELLS: cell -> chair hue, hue tolerance, least saturation) get the
# chair's back cut above back_top_m and beyond back_half_w_m, corners rounded (a low back at the shoulder blades, hidden
# by the sitter); the cells whose shirt matches the chair (grey on grey, red on red, blue on blue: a cut would hole the
# shirt) are not drawn, and the white monobloc cells (already cut, film.busy.seated.monobloc) join the seated mix
# lap-wide (white garden chairs are common in the gardens along the course: ESTIMATED). SEEN: the board in the 0.31.0
# renders. ESTIMATED: 0.84 m / 0.26 m. false (or CROWD_CHAIR_BACK=0) = as 0.32.0. The 3D chairs (life3d.chair) are 0.89 m.
CHAIR_BACK = {"back_top_m": 0.84, "back_half_w_m": 0.26, "corner_m": 0.07}
CAMP_CUT_CELLS = {65: (0.6, 0.06, 0.3), 69: (0.6, 0.06, 0.3), 73: (0.0, 0.04, 0.35)}


def chair_back_cfg():
    """crowds.yaml people.chair_back: None when off, else CHAIR_BACK updated from the config's dict."""
    m = ((_cfg().get("people") or {}).get("chair_back"))
    if not isinstance(m, dict) or not m.get("enabled", False) or os.environ.get("CROWD_CHAIR_BACK", "1") == "0":
        return None
    out = dict(CHAIR_BACK)
    out.update({k: float(v) for k, v in m.items() if k in CHAIR_BACK})
    return out


def _cut_chair_back(img, hue, tol, smin, form):
    """img (RGBA floats) with its chair's back (its hue, saturated) cut to form, colours kept (_whiten_chair's cut)."""
    import matplotlib.colors as mc
    rgb = np.clip(img[..., :3], 0, 1)
    hsv = mc.rgb_to_hsv(rgb)
    dh = np.abs(((hsv[..., 0] - hue + 0.5) % 1.0) - 0.5)
    m = (dh < tol) & (hsv[..., 1] > smin) & (img[..., 3] > 0.05)
    if not m.any():
        return img
    h, w = img.shape[:2]
    ppm = h / 2.0
    zz = (h - 1 - np.arange(h))[:, None] / ppm
    cols = np.where(m.any(0))[0]
    cx = (cols.min() + cols.max()) / 2.0
    xx = np.abs(np.arange(w)[None, :] - cx) / ppm
    top, hw_, r = form["back_top_m"], form["back_half_w_m"], form["corner_m"]
    back = zz > 0.62
    dx_, dz_ = np.maximum(xx - (hw_ - r), 0.0), np.maximum(zz - (top - r), 0.0)
    cut = ((zz > top) | (back & (xx > hw_)) | (back & (dx_ * dx_ + dz_ * dz_ > r * r))) & m
    out = img.copy()
    out[..., 3] = np.where(cut, 0.0, out[..., 3])
    return out


def marshal_cfg():
    """config/crowds.yaml `marshals`; MARSHALS=0200 in the environment gives the 0.20.0 marshals (old look, the every_m
    rule, groups up to 4, no wavers) without touching the config, to build a before for comparison."""
    m = _cfg().get("marshals") or {}
    if os.environ.get("MARSHALS") == "0200":
        m = {"per_post": m.get("per_post", 2), "every_m": m.get("every_m", 320), "max_group": 4, "look": {"enabled": False}}
    return m


def tabard_cfg():
    """config/crowds.yaml marshals.tabards, None when off (MARSHALS=0200, enabled false, or no rendered sheet)."""
    t = (marshal_cfg().get("tabards") or {})
    if os.environ.get("MARSHALS") == "0200" or not t.get("enabled", False) or not (ROOT / "assets/crowd/marshal_tabards.png").exists():
        return None
    return t


def marshal_cells(s_):
    """The atlas cells a marshal at lap station s_ is drawn from (review-v0.21.0 item 8). With marshals.tabards on, the
    tabard figures (assets/crowd/marshal_tabards.png, pasted over the marshal cells `cells`) stand in the groups of the
    corners the films show them at (`at`, lap stations) and, by `elsewhere`, nowhere else (the overalls and jackets read
    right at a distance); off = the 8 marshal cells everywhere, as 0.21.0."""
    t = tabard_cfg()
    if t is None:
        return MARSHALS
    tab = [MARSHALS[int(c)] for c in t.get("cells", [1, 3, 4])]
    if any(float(z["from_m"]) <= s_ <= float(z["to_m"]) for z in t.get("at") or [] if z.get("enabled", True)):
        return tab
    return MARSHALS if t.get("elsewhere", False) else [c for c in MARSHALS if c not in tab]


def wave_frames():
    """The waving marshals' animation: a list of RGBA frames (WAVE_FRAME), cut from assets/crowd/marshal_wave.png
    (one row of WAVERS cells a frame). [] when the sheet is missing."""
    p = ROOT / "assets/crowd/marshal_wave.png"
    if not p.exists():
        return []
    sh = np.asarray(Image.open(p).convert("RGBA"), float) / 255
    cw, ch = WAVE_CELL
    n = sh.shape[0] // ch
    out = []
    for f in range(n):
        fr = np.zeros((WAVE_FRAME[1], WAVE_FRAME[0], 4))
        fr[WAVE_FRAME[1] - ch:, :cw * WAVERS] = sh[f * ch:(f + 1) * ch, :cw * WAVERS]
        out.append(fr)
    return out


def wave_uv(c, mirror=False, pad=1.0):
    """(u0, v0, u1, v1) of waver c in a frame, OBJ v up; mirror swaps u (the flag in the other hand)."""
    cw, ch = WAVE_CELL
    W, H = WAVE_FRAME
    u0, u1 = (c * cw + pad) / W, ((c + 1) * cw - pad) / W
    v0, v1 = pad / H, (ch - pad) / H
    return (u1, v0, u0, v1) if mirror else (u0, v0, u1, v1)

# vehicle sizes: length, width, height (m); the side cell spans length x length/aspect
VEHICLES = {"saloon": (4.6, 1.8, 1.45), "hatch": (4.1, 1.75, 1.48), "estate": (4.8, 1.82, 1.5), "suv": (4.6, 1.88, 1.7),
            "van": (5.2, 2.0, 2.05), "camper": (5.4, 2.0, 2.6), "motorhome": (6.8, 2.3, 3.0)}
BIKES = {"bike_sport": (2.05, 1.12), "bike_naked": (2.1, 1.1), "bike_adv": (2.3, 1.45), "bike_tourer": (2.4, 1.4)}
END_SPEC = {"car_end": (1.8, 1.48), "van_end": (2.0, 2.05), "camper_end": (2.3, 3.0)}   # drawn width, height (m)
END_CELL = {"saloon": "car_end", "hatch": "car_end", "estate": "car_end", "suv": "car_end", "van": "van_end",
            "camper": "camper_end", "motorhome": "camper_end"}


HIDDEN = ("hidden",)        # Crowd.where: behind an edge too tall to see over, on ground that does not rise (nobody drawn)


def rect_uv(name, pad=1.0):
    """(u0, v0, u1, v1) of a cell, OBJ v up, inset by pad pixels."""
    x, y, w, h = CELLS[name]
    return ((x + pad) / AW, 1 - (y + h - pad) / AH, (x + w - pad) / AW, 1 - (y + pad) / AH)


# ----------------------------------------------------------------------------- drawing helpers
SKIN = [(0.94, 0.80, 0.69), (0.88, 0.71, 0.58), (0.80, 0.62, 0.48), (0.66, 0.48, 0.35), (0.47, 0.33, 0.24), (0.95, 0.84, 0.76)]
HAIR = [(0.12, 0.09, 0.07), (0.30, 0.20, 0.12), (0.50, 0.36, 0.22), (0.70, 0.58, 0.40), (0.55, 0.55, 0.55), (0.82, 0.82, 0.80), (0.45, 0.20, 0.10)]
TOPS = [(0.08, 0.08, 0.09), (0.10, 0.10, 0.12), (0.16, 0.18, 0.26), (0.12, 0.15, 0.30), (0.45, 0.47, 0.50),
        (0.62, 0.64, 0.66), (0.85, 0.85, 0.84), (0.72, 0.10, 0.10), (0.15, 0.35, 0.20), (0.20, 0.40, 0.70),
        (0.95, 0.80, 0.12), (0.80, 0.40, 0.10), (0.35, 0.25, 0.18), (0.55, 0.12, 0.25), (0.10, 0.30, 0.35),
        (0.92, 0.92, 0.90), (0.06, 0.06, 0.06), (0.25, 0.25, 0.27)]
LEGS = [(0.18, 0.24, 0.38), (0.24, 0.31, 0.46), (0.13, 0.17, 0.26), (0.07, 0.07, 0.08), (0.42, 0.38, 0.30),
        (0.30, 0.30, 0.32), (0.10, 0.10, 0.12), (0.20, 0.26, 0.40)]
ACCENT = [(0.85, 0.10, 0.10), (0.95, 0.95, 0.95), (0.10, 0.30, 0.75), (0.95, 0.75, 0.05), (0.10, 0.55, 0.25), (0.95, 0.45, 0.05)]
CHAIRS = [(0.10, 0.20, 0.35), (0.12, 0.25, 0.15), (0.08, 0.08, 0.09), (0.55, 0.10, 0.10), (0.30, 0.30, 0.32)]


def _c(rgb, a=1.0):
    return tuple(int(round(255 * max(0.0, min(1.0, v)))) for v in rgb) + (int(255 * a),)


def _vary(rgb, rng, s=0.08):
    return tuple(float(np.clip(v * (1 + rng.uniform(-s, s)), 0, 1)) for v in rgb)


def _shade_figure(img: np.ndarray, cx: float, half_w: float, top: float, bot: float, rng):
    """Cylindrical light across the body, light from above, a little grain."""
    h, w = img.shape[:2]
    xs = (np.arange(w) - cx) / max(half_w, 1.0)
    across = np.clip(1.0 - 0.30 * xs ** 2 + 0.06 * xs, 0.62, 1.06)
    ys = (np.arange(h) - top) / max(bot - top, 1.0)
    down = np.clip(1.06 - 0.20 * ys, 0.80, 1.08)
    f = down[:, None] * across[None, :] * (1 + 0.035 * rng.standard_normal((h, w)))
    img[..., :3] *= f[..., None]


def _finish(big: np.ndarray, w: int, h: int) -> np.ndarray:
    """Supersampled RGBA -> cell size, colour bled into the clear parts so mips have no dark fringe."""
    a = big[..., 3:4]
    pm = np.dstack([big[..., :3] * a, a])
    im = Image.fromarray((np.clip(pm, 0, 1) * 255).astype(np.uint8), "RGBA").resize((w, h), Image.LANCZOS)
    s = np.asarray(im, float) / 255
    a = s[..., 3:4]
    rgb = np.where(a > 0.02, s[..., :3] / np.maximum(a, 1e-3), 0)
    from scipy.ndimage import gaussian_filter
    num = np.dstack([gaussian_filter(rgb[..., k] * (a[..., 0] > 0.02), 3) for k in range(3)])
    den = gaussian_filter((a[..., 0] > 0.02).astype(float), 3)[..., None]
    fill = np.where(den > 1e-3, num / np.maximum(den, 1e-3), np.mean(rgb[a[..., 0] > 0.02], 0) if (a > 0.02).any() else 0.3)
    rgb = np.where(a > 0.02, rgb, fill)
    return np.dstack([np.clip(rgb, 0, 1), a[..., 0]])


# ----------------------------------------------------------------------------- people
def draw_person(rng, kind="standing", back=False):
    """One person, front (or back) view, on a 1.0 x 2.0 m card. Returns an RGBA float array 128 x 256."""
    S = 4                                            # supersample
    W, H = 128 * S, 256 * S
    ppm = H / 2.0                                    # pixels per metre
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = W / 2 + rng.uniform(-4, 4) * S
    ground = H - 2 * S
    kid = kind == "kid"
    seated = kind == "seated"
    marshal = kind == "marshal"
    height = rng.uniform(1.05, 1.40) if kid else rng.uniform(1.60, 1.88)
    bulk = rng.uniform(0.9, 1.18) if not kid else rng.uniform(0.85, 1.0)
    skin = _vary(SKIN[int(rng.integers(len(SKIN)))], rng, 0.04)
    hair = HAIR[int(rng.integers(len(HAIR)))]
    top = TOPS[int(rng.integers(len(TOPS)))]
    legs = LEGS[int(rng.integers(len(LEGS)))]
    if kid:
        top = [(0.90, 0.20, 0.20), (0.20, 0.45, 0.85), (0.95, 0.75, 0.10), (0.25, 0.65, 0.30), (0.90, 0.40, 0.65)][int(rng.integers(5))]
    if marshal:
        top = (0.97, 0.42, 0.05)
        legs = (0.08, 0.08, 0.10)
    y = lambda m: ground - m * ppm                    # noqa: E731
    hw = lambda m: m * ppm / 2                        # noqa: E731
    H_ = height
    sh_w = 0.235 * H_ * bulk
    hip_w = 0.19 * H_ * bulk
    head_h = 0.13 * H_
    z_sh, z_hip, z_knee = 0.815 * H_, 0.49 * H_, 0.28 * H_
    shoes = (0.08, 0.08, 0.08) if rng.random() < 0.7 else (0.85, 0.85, 0.85)
    shorts = (not marshal) and rng.random() < 0.15
    if seated:
        seat = 0.42
        chair = CHAIRS[int(rng.integers(len(CHAIRS)))]
        # chair: back panel behind the person, seat, armrests, legs
        d.rectangle([cx - hw(0.56), y(seat + 0.62), cx + hw(0.56), y(seat - 0.02)], fill=_c(chair))
        for s in (-1, 1):
            d.line([cx + s * hw(0.52), y(0.0), cx + s * hw(0.40), y(seat)], fill=_c((0.55, 0.55, 0.56)), width=int(0.025 * ppm))
            d.rectangle([cx + s * hw(0.60) - 0.03 * ppm, y(seat + 0.25), cx + s * hw(0.60) + 0.03 * ppm, y(seat + 0.21)],
                        fill=_c((0.2, 0.2, 0.2)))
        z_hip = seat + 0.05
        z_sh = z_hip + 0.30 * H_
        # lower legs from knee (seat front) to floor, thighs seen end-on as a band
        lw = 0.065 * H_
        for s in (-1, 1):
            lx = cx + s * hw(hip_w * 0.5)
            d.rectangle([lx - hw(lw), y(seat + 0.05), lx + hw(lw), y(0.06)], fill=_c(legs if not shorts else skin))
            d.ellipse([lx - hw(lw * 1.4), y(0.07), lx + hw(lw * 1.4), y(-0.01)], fill=_c(shoes))
        d.rectangle([cx - hw(hip_w * 1.05), y(seat + 0.12), cx + hw(hip_w * 1.05), y(seat - 0.02)], fill=_c(legs))
    else:
        lw = 0.07 * H_
        stance = rng.uniform(0.0, 0.06)
        for s in (-1, 1):
            lx0 = cx + s * hw(hip_w * 0.48)
            lx1 = cx + s * hw(hip_w * 0.48 + stance)
            col = legs
            d.polygon([(lx0 - hw(lw), y(z_hip)), (lx0 + hw(lw), y(z_hip)), (lx1 + hw(lw * 0.8), y(0.05)), (lx1 - hw(lw * 0.8), y(0.05))],
                      fill=_c(col))
            if shorts:
                d.polygon([(lx0 - hw(lw * 0.85), y(z_knee - 0.02)), (lx0 + hw(lw * 0.85), y(z_knee - 0.02)),
                           (lx1 + hw(lw * 0.7), y(0.06)), (lx1 - hw(lw * 0.7), y(0.06))], fill=_c(skin))
            d.ellipse([lx1 - hw(lw * 1.25), y(0.08), lx1 + hw(lw * 1.25), y(-0.005)], fill=_c(shoes))
        d.rectangle([cx - hw(hip_w), y(z_hip + 0.06), cx + hw(hip_w), y(z_hip - 0.08)], fill=_c(legs))
    # torso: jacket / top, slightly wider at the shoulders
    jacket_len = rng.uniform(0.0, 0.10) if not seated else 0.0
    torso = [(cx - hw(sh_w), y(z_sh)), (cx + hw(sh_w), y(z_sh)), (cx + hw(hip_w * 1.05), y(z_hip - jacket_len)),
             (cx - hw(hip_w * 1.05), y(z_hip - jacket_len))]
    d.polygon(torso, fill=_c(top))
    d.ellipse([cx - hw(sh_w), y(z_sh + 0.05), cx + hw(sh_w), y(z_sh - 0.07)], fill=_c(top))
    style = rng.random()
    if marshal:
        # tabard over a dark jacket: two silver reflective bands
        for zz in (z_sh - 0.17, z_hip + 0.08):
            d.rectangle([cx - hw(sh_w * 0.98), y(zz + 0.03), cx + hw(sh_w * 0.98), y(zz - 0.01)], fill=_c((0.85, 0.86, 0.86)))
    elif not back and style < 0.25:                 # open jacket over a t-shirt
        tee = TOPS[int(rng.integers(len(TOPS)))]
        d.polygon([(cx - hw(0.07), y(z_sh - 0.02)), (cx + hw(0.07), y(z_sh - 0.02)), (cx + hw(0.09), y(z_hip)),
                   (cx - hw(0.09), y(z_hip))], fill=_c(tee))
    elif style < 0.42:                               # biker / team jacket: coloured panels
        acc = ACCENT[int(rng.integers(len(ACCENT)))]
        d.polygon([(cx - hw(sh_w), y(z_sh - 0.10)), (cx + hw(sh_w), y(z_sh - 0.04)), (cx + hw(sh_w), y(z_sh - 0.12)),
                   (cx - hw(sh_w), y(z_sh - 0.18))], fill=_c(acc))
        if rng.random() < 0.5:
            d.rectangle([cx - hw(sh_w * 0.95), y(z_hip + 0.18), cx + hw(sh_w * 0.95), y(z_hip + 0.13)], fill=_c(acc))
    elif style < 0.48:                               # hi-vis vest
        d.polygon(torso, fill=_c((0.85, 0.95, 0.10)))
    # arms
    pose = "down" if seated else ["down", "down", "down", "pockets", "crossed", "phone", "cup", "wave"][int(rng.integers(8))]
    if marshal:
        pose = "flag" if rng.random() < 0.4 else "down"
    if kind == "flag":
        pose = "flagup"
    aw = 0.075 * H_ * bulk                                  # arm thickness (m)
    sleeve = top if not marshal else (0.08, 0.08, 0.10)
    W_ = int(aw * ppm)

    def limb(p0, p1, col, w=W_):
        d.line([p0, p1], fill=_c(col), width=w)
        r = w / 2
        d.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=_c(col))

    def hand(p):
        r = W_ * 0.55
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=_c(skin))

    for s in (-1, 1):
        sx = cx + s * (hw(sh_w) - W_ * 0.45)
        shp = (sx, y(z_sh - 0.03))
        d.ellipse([sx - W_ * 0.6, shp[1] - W_ * 0.5, sx + W_ * 0.6, shp[1] + W_ * 0.7], fill=_c(sleeve))
        elbow_down = (sx + s * W_ * 0.35, y(z_sh - 0.30))
        this = pose if (s == 1 or pose in ("down", "pockets", "crossed")) else "down"
        if seated:
            this = "lap"
        if this == "down":
            hp = (sx + s * W_ * 0.2, y(z_hip - 0.08))
            limb(shp, elbow_down, sleeve)
            limb(elbow_down, hp, sleeve)
            hand(hp)
        elif this == "pockets":
            hp = (sx - s * W_ * 0.2, y(z_hip + 0.02))
            limb(shp, elbow_down, sleeve)
            limb(elbow_down, hp, sleeve)
        elif this == "lap":
            el = (sx + s * W_ * 0.2, y(z_sh - 0.28))
            hp = (cx + s * hw(0.12), y(z_hip + 0.04))
            limb(shp, el, sleeve)
            limb(el, hp, sleeve)
            hand(hp)
        elif this == "crossed":
            limb(shp, elbow_down, sleeve)
            hp = (cx - s * hw(sh_w * 0.55), y(z_sh - 0.24))
            limb(elbow_down, hp, sleeve)
            hand(hp)
        elif this == "phone":
            limb(shp, elbow_down, sleeve)
            hp = (cx + s * hw(0.10), y(z_sh + 0.02))
            limb(elbow_down, hp, sleeve)
            d.rectangle([hp[0] - hw(0.07), hp[1] - 0.14 * ppm, hp[0] + hw(0.07), hp[1] + 0.01 * ppm], fill=_c((0.05, 0.05, 0.06)))
            hand(hp)
        elif this == "cup":
            limb(shp, elbow_down, sleeve)
            hp = (sx + s * W_ * 0.9, y(z_sh - 0.45))
            limb(elbow_down, hp, sleeve)
            d.rectangle([hp[0] - hw(0.07), hp[1] - 0.12 * ppm, hp[0] + hw(0.07), hp[1] + 0.02 * ppm], fill=_c((0.95, 0.95, 0.93)))
            hand(hp)
        elif this in ("wave", "flagup"):
            el = (sx + s * hw(0.16), y(z_sh + 0.22))
            hp = (sx + s * hw(0.10), y(z_sh + 0.48))
            limb(shp, el, sleeve)
            limb(el, hp, sleeve)
            hand(hp)
            if this == "flagup":                      # Manx-red flag held overhead on a short stick
                d.line([hp, (hp[0], hp[1] - 0.25 * ppm)], fill=_c((0.4, 0.3, 0.2)), width=max(2, W_ // 4))
                x0 = hp[0] if s > 0 else hp[0] - 0.42 * ppm
                d.rectangle([x0, hp[1] - 0.25 * ppm, x0 + 0.42 * ppm, hp[1] - 0.02 * ppm], fill=_c((0.80, 0.08, 0.10)))
        elif this == "flag":                          # marshal's yellow flag, furled, held across
            hp = (sx + s * W_ * 0.9, y(z_hip + 0.05))
            limb(shp, elbow_down, sleeve)
            limb(elbow_down, hp, sleeve)
            hand(hp)
            d.line([(hp[0] - s * hw(0.1), hp[1] + 0.25 * ppm), (hp[0] + s * hw(0.15), hp[1] - 0.45 * ppm)],
                   fill=_c((0.98, 0.85, 0.05)), width=max(3, W_ // 2))
    # neck and head
    d.rectangle([cx - hw(0.05), y(z_sh + 0.06), cx + hw(0.05), y(z_sh - 0.02)], fill=_c(skin))
    hx0, hx1 = cx - hw(0.15 * H_ / 1.75), cx + hw(0.15 * H_ / 1.75)
    hy0, hy1 = y(z_sh + 0.04 + head_h), y(z_sh + 0.04)
    d.ellipse([hx0, hy0, hx1, hy1], fill=_c(skin))
    hat = rng.random()
    if back:
        d.ellipse([hx0 - 2, hy0 - 2, hx1 + 2, hy1 - (hy1 - hy0) * 0.15], fill=_c(hair))
    else:
        d.chord([hx0 - 2, hy0 - 3, hx1 + 2, hy1 - (hy1 - hy0) * 0.25], 180, 360, fill=_c(hair))
        if rng.random() < 0.3 and not kid:            # sunglasses
            d.rectangle([hx0 + (hx1 - hx0) * 0.12, hy0 + (hy1 - hy0) * 0.38, hx1 - (hx1 - hx0) * 0.12, hy0 + (hy1 - hy0) * 0.5],
                        fill=_c((0.05, 0.05, 0.06)))
    if hat < 0.25 and not marshal:                    # cap
        cap = TOPS[int(rng.integers(len(TOPS)))]
        d.chord([hx0 - 3, hy0 - 6, hx1 + 3, hy0 + (hy1 - hy0) * 0.55], 180, 360, fill=_c(cap))
        if not back:
            d.rectangle([hx0, hy0 + (hy1 - hy0) * 0.26, hx1 + (hx1 - hx0) * 0.05, hy0 + (hy1 - hy0) * 0.33], fill=_c(cap))
    elif hat < 0.33:                                  # beanie
        d.chord([hx0 - 3, hy0 - 8, hx1 + 3, hy0 + (hy1 - hy0) * 0.62], 180, 360, fill=_c(TOPS[int(rng.integers(len(TOPS)))]))
    arr = np.asarray(im, float) / 255
    _shade_figure(arr, cx, hw(sh_w), y(H_), ground, rng)
    return _finish(arr, 128, 256)


# ----------------------------------------------------------------------------- vehicles, tents, flags, sheep
def _canvas(w, h, S=4):
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im), S


def profile(name):
    """Side outline of a parked vehicle, nose at x = 0: ([(x, h)...] clockwise from the front foot,
    belt height, wheel centres along, wheel radius). The drawing (draw_vehicle) and the closed body (vehicle) share it."""
    L, _, Hh = VEHICLES[name]
    r_w = 0.33 if name not in ("motorhome",) else 0.38
    belt = 0.52 * Hh if name in ("saloon", "hatch", "estate", "suv") else 0.48 * Hh
    if name in ("saloon", "hatch", "estate", "suv"):
        nose, tail = 0.12, (0.25 if name == "saloon" else 0.05)
        cab0 = 0.30 * L if name != "hatch" else 0.32 * L
        cab1 = (0.74 if name == "saloon" else 0.92) * L
        lo = 0.22
        pts = [(nose, lo), (0.05, belt * 0.85), (0.20, belt), (cab0, belt + 0.02), (cab0 + 0.55, Hh), (cab1 - 0.25, Hh),
               (cab1, belt + 0.05), (L - tail * 0.4, belt + 0.02), (L - 0.02, belt * 0.85), (L - 0.05, lo)]
        wheels = (0.85, L - 0.85)
    else:
        lo = 0.28
        cab = 1.05 if name == "van" else 1.2
        pts = [(0.05, lo), (0.02, belt), (0.35, belt + 0.15), (cab, Hh * 0.92), (cab + 0.2, Hh), (L - 0.05, Hh), (L - 0.02, lo)]
        wheels = (0.9, L - 1.1)
    return pts, belt, wheels, r_w


def _triangulate(pts):
    """Ear clipping of a simple polygon [(x, y)...]: index triples."""
    idx = list(range(len(pts)))
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in idx)
    if a < 0:
        idx.reverse()
    cr = lambda o, p, q: (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])   # noqa: E731
    out, guard = [], 0
    while len(idx) > 3 and guard < 500:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            A, B, C = pts[i0], pts[i1], pts[i2]
            if cr(A, B, C) <= 1e-9:
                continue
            if any(cr(A, B, pts[j]) >= 0 and cr(B, C, pts[j]) >= 0 and cr(C, A, pts[j]) >= 0
                   for j in idx if j not in (i0, i1, i2)):
                continue
            out.append((i0, i1, i2))
            idx.pop(k)
            break
        else:
            break
    if len(idx) == 3:
        out.append(tuple(idx))
    return out


def draw_vehicle(name, rng):
    x, y0, w, h = CELLS[name]
    L, _, Hh = VEHICLES[name]
    im, d, S = _canvas(w, h)
    ppm = w * S / L
    gy = h * S - 1
    Y = lambda m: gy - m * ppm                        # noqa: E731
    X = lambda m: m * ppm                             # noqa: E731
    body = (0.90, 0.90, 0.90)
    glass = (0.10, 0.12, 0.14)
    r_w = 0.33 if name not in ("motorhome",) else 0.38
    belt = 0.52 * Hh if name in ("saloon", "hatch", "estate", "suv") else 0.48 * Hh
    if name in ("saloon", "hatch", "estate", "suv"):
        nose, tail = 0.12, (0.25 if name == "saloon" else 0.05)
        cab0 = 0.30 * L if name != "hatch" else 0.32 * L
        cab1 = (0.74 if name == "saloon" else 0.92) * L
        lo = 0.22
        d.polygon([(X(a), Y(b)) for a, b in profile(name)[0]], fill=_c(body))
        d.polygon([(X(cab0 + 0.12), Y(belt + 0.06)), (X(cab0 + 0.58), Y(Hh - 0.06)), (X(cab1 - 0.28), Y(Hh - 0.06)),
                   (X(cab1 - 0.08), Y(belt + 0.06))], fill=_c(glass))
        d.line([(X(cab0 + 1.25), Y(Hh - 0.05)), (X(cab0 + 1.25), Y(belt + 0.06))], fill=_c(body), width=int(0.07 * ppm))
        d.line([(X(cab0 + 1.25), Y(belt)), (X(cab0 + 1.25), Y(lo + 0.05))], fill=_c((0.6, 0.6, 0.6)), width=max(2, int(0.012 * ppm)))
        wheels = (0.85, L - 0.85)
    else:
        lo = 0.28
        cab = 1.05 if name == "van" else 1.2
        d.polygon([(X(a), Y(b)) for a, b in profile(name)[0]], fill=_c(body))
        d.polygon([(X(0.42), Y(belt + 0.18)), (X(cab - 0.05), Y(Hh * 0.88)), (X(cab + 0.6), Y(Hh * 0.88)), (X(cab + 0.6), Y(belt + 0.10))],
                  fill=_c(glass))
        if name != "van":
            for k in range(2 if name == "camper" else 3):
                x0 = cab + 1.2 + k * 1.5
                d.rectangle([X(x0), Y(Hh * 0.78), X(x0 + 0.9), Y(Hh * 0.55)], fill=_c(glass))
            if name == "motorhome":
                d.rectangle([X(0.0), Y(Hh * 0.98), X(cab + 0.4), Y(Hh * 0.80)], fill=_c(body))   # luton over the cab
                d.rectangle([X(cab + 0.6), Y(Hh * 0.45), X(L - 0.1), Y(Hh * 0.41)], fill=_c((0.55, 0.35, 0.25)))
        else:
            d.line([(X(cab + 1.0), Y(Hh - 0.05)), (X(cab + 1.0), Y(lo + 0.05))], fill=_c((0.6, 0.6, 0.6)), width=max(2, int(0.012 * ppm)))
        wheels = (0.9, L - 1.1)
    for wx in wheels:
        d.ellipse([X(wx - r_w), Y(2 * r_w), X(wx + r_w), Y(0)], fill=_c((0.06, 0.06, 0.06)))
        d.ellipse([X(wx - r_w * 0.55), Y(r_w * 1.55), X(wx + r_w * 0.55), Y(r_w * 0.45)], fill=_c((0.55, 0.56, 0.58)))
    d.rectangle([X(0.02), Y(belt * 0.9), X(0.12), Y(belt * 0.75)], fill=_c((0.95, 0.95, 0.85)))
    d.rectangle([X(L - 0.10), Y(belt * 0.9), X(L - 0.01), Y(belt * 0.72)], fill=_c((0.75, 0.05, 0.05)))
    arr = np.asarray(im, float) / 255
    ys = np.linspace(1.08, 0.78, arr.shape[0])[:, None]
    arr[..., :3] *= ys[..., None]
    return _finish(arr, w, h)


def draw_end(name, rng):
    """Back of a vehicle, seen end on: body, rear window, lights, plate (blank)."""
    x, y0, w, h = CELLS[name]
    im, d, S = _canvas(w, h)
    W, Hc = w * S, h * S
    spec = END_SPEC[name]
    span = max(spec)
    ppm = W / span
    cx = W / 2
    gy = Hc - 1
    Y = lambda m: gy - m * ppm                        # noqa: E731
    bw, bh = spec
    body = (0.90, 0.90, 0.90)
    if name == "car_end":
        d.polygon([(cx - bw / 2 * ppm, Y(0.25)), (cx + bw / 2 * ppm, Y(0.25)), (cx + bw / 2 * ppm, Y(0.80)),
                   (cx + bw * 0.38 * ppm, Y(bh)), (cx - bw * 0.38 * ppm, Y(bh)), (cx - bw / 2 * ppm, Y(0.80))], fill=_c(body))
        d.polygon([(cx - bw * 0.40 * ppm, Y(0.85)), (cx + bw * 0.40 * ppm, Y(0.85)), (cx + bw * 0.34 * ppm, Y(bh - 0.06)),
                   (cx - bw * 0.34 * ppm, Y(bh - 0.06))], fill=_c((0.10, 0.12, 0.14)))
    else:
        d.rectangle([cx - bw / 2 * ppm, Y(bh), cx + bw / 2 * ppm, Y(0.28)], fill=_c(body))
        d.rectangle([cx - bw * 0.40 * ppm, Y(bh * 0.88), cx + bw * 0.40 * ppm, Y(bh * 0.62)], fill=_c((0.10, 0.12, 0.14)))
        d.line([(cx, Y(bh)), (cx, Y(0.3))], fill=_c((0.55, 0.55, 0.55)), width=max(2, int(0.015 * ppm)))
    for s in (-1, 1):
        d.rectangle([cx + s * bw * 0.44 * ppm - 0.06 * ppm, Y(0.80), cx + s * bw * 0.44 * ppm + 0.06 * ppm, Y(0.55)],
                    fill=_c((0.75, 0.05, 0.05)))
        d.rectangle([cx + s * bw * 0.36 * ppm - 0.12 * ppm, Y(0.28), cx + s * bw * 0.36 * ppm + 0.12 * ppm, Y(0.0)],
                    fill=_c((0.05, 0.05, 0.05)))
    d.rectangle([cx - 0.26 * ppm, Y(0.52), cx + 0.26 * ppm, Y(0.40)], fill=_c((0.95, 0.85, 0.20)))   # UK rear plate, blank
    arr = np.asarray(im, float) / 255
    return _finish(arr, w, h)


def draw_bike(name, rng):
    x, y0, w, h = CELLS[name]
    L, Hh = BIKES[name]
    im, d, S = _canvas(w, h)
    ppm = w * S / L
    gy = h * S - 1
    Y = lambda m: gy - m * ppm                        # noqa: E731
    X = lambda m: m * ppm                             # noqa: E731
    r = 0.31 if name != "bike_adv" else 0.34
    body = (0.88, 0.88, 0.88)
    dark = (0.07, 0.07, 0.08)
    for wx in (r + 0.02, L - r - 0.02):
        d.ellipse([X(wx - r), Y(2 * r), X(wx + r), Y(0)], fill=_c(dark))
        d.ellipse([X(wx - r * 0.7), Y(r * 1.7), X(wx + r * 0.7), Y(r * 0.3)], fill=_c((0.45, 0.45, 0.47)))
    # engine and frame
    d.polygon([(X(0.75), Y(0.25)), (X(1.30), Y(0.25)), (X(1.40), Y(0.62)), (X(0.70), Y(0.62))], fill=_c((0.25, 0.25, 0.27)))
    d.line([(X(L - r - 0.02), Y(r)), (X(L - 0.62), Y(Hh * 0.82))], fill=_c((0.5, 0.5, 0.5)), width=int(0.05 * ppm))
    d.line([(X(r), Y(r)), (X(0.85), Y(0.45))], fill=_c((0.3, 0.3, 0.3)), width=int(0.05 * ppm))
    if name == "bike_sport":                          # full fairing, tail up
        d.polygon([(X(0.20), Y(0.82)), (X(0.75), Y(0.80)), (X(1.0), Y(0.70)), (X(1.55), Y(0.95)), (X(1.95), Y(1.08)),
                   (X(2.0), Y(0.70)), (X(1.65), Y(0.35)), (X(1.0), Y(0.38))], fill=_c(body))
        d.polygon([(X(1.62), Y(1.0)), (X(1.90), Y(1.12)), (X(1.80), Y(0.98))], fill=_c((0.2, 0.25, 0.3)))
    elif name == "bike_naked":
        d.polygon([(X(0.25), Y(0.85)), (X(0.80), Y(0.82)), (X(1.05), Y(0.95)), (X(1.45), Y(0.98)), (X(1.55), Y(0.80)),
                   (X(1.05), Y(0.62))], fill=_c(body))
        d.ellipse([X(1.65), Y(1.02), X(1.85), Y(0.82)], fill=_c((0.85, 0.85, 0.80)))
    else:                                             # adventure / tourer: tall screen, panniers
        d.polygon([(X(0.20), Y(0.95)), (X(0.85), Y(0.90)), (X(1.15), Y(1.05)), (X(1.60), Y(1.05)), (X(1.85), Y(Hh)),
                   (X(1.95), Y(Hh - 0.05)), (X(1.90), Y(0.75)), (X(1.20), Y(0.55)), (X(0.6), Y(0.62))], fill=_c(body))
        d.rectangle([X(0.05), Y(0.95), X(0.60), Y(0.50)], fill=_c((0.15, 0.15, 0.16) if name == "bike_adv" else body))
    d.rectangle([X(0.55), Y(0.92), X(1.05), Y(0.84)], fill=_c(dark))    # seat
    arr = np.asarray(im, float) / 255
    return _finish(arr, w, h)


def _triskelion(d, cx, cy, r, col, gold):
    """Three bent armoured legs around a centre, running the same way (the Manx flag's emblem)."""
    for k in range(3):
        a = math.radians(90 + 120 * k)
        thigh = (cx + r * math.cos(a), cy - r * math.sin(a))
        b = a - math.radians(80)
        knee = thigh
        foot = (knee[0] + 0.8 * r * math.cos(b), knee[1] - 0.8 * r * math.sin(b))
        wdt = max(2, int(r * 0.34))
        d.line([(cx, cy), knee], fill=col, width=wdt)
        d.line([knee, foot], fill=col, width=wdt)
        c_ = b - math.radians(70)
        toe = (foot[0] + 0.32 * r * math.cos(c_), foot[1] - 0.32 * r * math.sin(c_))
        d.line([foot, toe], fill=col, width=wdt)
        d.ellipse([knee[0] - wdt * 0.6, knee[1] - wdt * 0.6, knee[0] + wdt * 0.6, knee[1] + wdt * 0.6], fill=gold)
    d.ellipse([cx - r * 0.18, cy - r * 0.18, cx + r * 0.18, cy + r * 0.18], fill=col)


_FLAG_SURVEY = {}


def flag_survey(c=None):
    """data/flags.csv by (film, t_from_s, side): design (flags.NAMES, ';' for several), mount (garden, spectator,
    bracket, none) and their bases, for each flagpole row of data/raceday_survey.csv. {} with flags.survey off."""
    fc = (c or {}).get("flags") or {}
    if not fc.get("survey", False):
        return {}
    if not _FLAG_SURVEY:
        import csv
        p = ROOT / "data/flags.csv"
        if p.exists():
            for r in csv.DictReader(open(p, encoding="utf-8")):
                _FLAG_SURVEY[(r["film"], r["t_from_s"], r["side"])] = r
        _FLAG_SURVEY.setdefault(("", "", ""), {})
    return _FLAG_SURVEY


def draw_flag(name, rng, size=None, shade=True):
    """A flag, flat; `size` (w, h) for pipeline/flags.py, which lights its own folds (shade=False)."""
    x, y0, w, h = CELLS.get(name, (0, 0, 256, 128))
    if size:
        w, h = size
    if name == "flag_manx" and not size:
        # the static atlas cell (flags.animated off): the Commons SVG raster when flags.manx_svg is on
        import flags as flags_mod
        if flags_mod.config().get("manx_svg"):
            img = flags_mod.manx_image(w, h)
            if img is not None:
                return np.dstack([img, np.ones(img.shape[:2])])
    im, d, S = _canvas(w, h)
    W, Hc = w * S, h * S
    if name == "flag_manx":
        d.rectangle([0, 0, W, Hc], fill=_c((0.80, 0.07, 0.10)))
        _triskelion(d, W / 2, Hc / 2, Hc * 0.30, _c((0.97, 0.97, 0.95)), _c((0.95, 0.78, 0.20)))
    elif name == "flag_england":                       # St George's cross (seen: "white with red cross", 27,536 L)
        t = Hc / 5
        d.rectangle([0, 0, W, Hc], fill=_c((1, 1, 1)))
        d.rectangle([W / 2 - t / 2, 0, W / 2 + t / 2, Hc], fill=_c((0.81, 0.08, 0.17)))
        d.rectangle([0, Hc / 2 - t / 2, W, Hc / 2 + t / 2], fill=_c((0.81, 0.08, 0.17)))
    elif name == "flag_scotland":                      # saltire
        d.rectangle([0, 0, W, Hc], fill=_c((0.0, 0.37, 0.72)))
        d.line([(0, 0), (W, Hc)], fill=_c((1, 1, 1)), width=int(Hc / 5))
        d.line([(0, Hc), (W, 0)], fill=_c((1, 1, 1)), width=int(Hc / 5))
    elif name == "flag_germany":
        for k, c in enumerate(((0.0, 0.0, 0.0), (0.87, 0.0, 0.0), (1.0, 0.81, 0.0))):
            d.rectangle([0, Hc * k / 3, W, Hc * (k + 1) / 3], fill=_c(c))
    elif name == "flag_union":
        blue, red, white = _c((0.0, 0.14, 0.42)), _c((0.80, 0.07, 0.15)), _c((1, 1, 1))
        d.rectangle([0, 0, W, Hc], fill=blue)
        t = Hc / 5
        d.line([(0, 0), (W, Hc)], fill=white, width=int(t))
        d.line([(0, Hc), (W, 0)], fill=white, width=int(t))
        d.line([(0, 0), (W, Hc)], fill=red, width=int(t / 3))
        d.line([(0, Hc), (W, 0)], fill=red, width=int(t / 3))
        d.rectangle([W / 2 - t * 0.85, 0, W / 2 + t * 0.85, Hc], fill=white)
        d.rectangle([0, Hc / 2 - t * 0.85, W, Hc / 2 + t * 0.85], fill=white)
        d.rectangle([W / 2 - t / 2, 0, W / 2 + t / 2, Hc], fill=red)
        d.rectangle([0, Hc / 2 - t / 2, W, Hc / 2 + t / 2], fill=red)
    elif name == "flag_ireland":
        for k, c in enumerate(((0.0, 0.60, 0.29), (1, 1, 1), (1.0, 0.53, 0.24))):
            d.rectangle([W * k / 3, 0, W * (k + 1) / 3, Hc], fill=_c(c))
    else:
        n = 8
        for i in range(n):
            for j in range(4):
                c = (0.05, 0.05, 0.05) if (i + j) % 2 else (0.97, 0.97, 0.97)
                d.rectangle([W * i / n, Hc * j / 4, W * (i + 1) / n, Hc * (j + 1) / 4], fill=_c(c))
    arr = np.asarray(im, float) / 255
    if shade:
        xs = np.arange(arr.shape[1]) / arr.shape[1]
        wave = 0.88 + 0.14 * np.sin(xs * 2 * np.pi * 1.6 + 0.5)
        arr[..., :3] *= wave[None, :, None]
    return _finish(arr, w, h)


def draw_sheep(k, rng):
    x, y0, w, h = CELLS[f"sheep{k}"]
    im, d, S = _canvas(w, h)
    W, Hc = w * S, h * S
    ppm = W / 1.5
    gy = Hc - 1
    Y = lambda m: gy - m * ppm                        # noqa: E731
    X = lambda m: m * ppm                             # noqa: E731
    loaghtan = k >= 4
    fleece = (0.48, 0.33, 0.22) if loaghtan else _vary((0.86, 0.84, 0.76), rng, 0.05)
    face = (0.30, 0.20, 0.13) if loaghtan else ((0.10, 0.09, 0.08) if k % 2 else (0.90, 0.88, 0.82))
    grazing = k in (1, 3, 5)
    for lx in (0.34, 0.46, 0.98, 1.08):
        d.rectangle([X(lx), Y(0.34), X(lx + 0.07), Y(0.0)], fill=_c((0.14, 0.11, 0.09)))
    d.ellipse([X(0.15), Y(0.68), X(1.22), Y(0.24)], fill=_c(fleece))
    if grazing:
        d.polygon([(X(1.05), Y(0.60)), (X(1.20), Y(0.55)), (X(1.32), Y(0.16)), (X(1.18), Y(0.14))], fill=_c(fleece))
        d.ellipse([X(1.16), Y(0.26), X(1.40), Y(0.04)], fill=_c(face))
    else:
        d.ellipse([X(1.08), Y(0.72), X(1.40), Y(0.46)], fill=_c(face))
        d.ellipse([X(1.10), Y(0.72), X(1.18), Y(0.64)], fill=_c(face))
    if loaghtan:                                      # horns
        hy = (0.26, 0.04) if grazing else (0.72, 0.46)
        d.arc([X(1.10), Y(hy[0] + 0.05), X(1.30), Y(hy[1] + 0.05)], 150, 390, fill=_c((0.78, 0.70, 0.55)), width=int(0.04 * ppm))
    arr = np.asarray(im, float) / 255
    ys = np.linspace(1.08, 0.82, arr.shape[0])[:, None]
    arr[..., :3] *= ys[..., None] * (1 + 0.05 * rng.standard_normal(arr.shape[:2]))[..., None]
    return _finish(arr, w, h)


def draw_tent(name, rng):
    x, y0, w, h = CELLS[name]
    im, d, S = _canvas(w, h)
    W, Hc = w * S, h * S
    fabric = (0.90, 0.90, 0.90)
    if name == "tent_dome":
        d.chord([0.03 * W, 0.08 * Hc, 0.97 * W, 1.9 * Hc], 180, 360, fill=_c(fabric))
        d.chord([0.36 * W, 0.40 * Hc, 0.64 * W, 1.6 * Hc], 180, 360, fill=_c((0.55, 0.55, 0.55)))
        d.line([(0.5 * W, 0.08 * Hc), (0.5 * W, Hc)], fill=_c((0.7, 0.7, 0.7)), width=S * 2)
    else:                                             # bell tent: canvas cone on a short wall
        d.polygon([(0.5 * W, 0.02 * Hc), (0.97 * W, 0.70 * Hc), (0.97 * W, Hc), (0.03 * W, Hc), (0.03 * W, 0.70 * Hc)],
                  fill=_c(fabric))
        d.polygon([(0.5 * W, 0.45 * Hc), (0.62 * W, Hc), (0.38 * W, Hc)], fill=_c((0.45, 0.42, 0.38)))
    arr = np.asarray(im, float) / 255
    ys = np.linspace(1.06, 0.80, arr.shape[0])[:, None]
    arr[..., :3] *= ys[..., None]
    return _finish(arr, w, h)


def draw_bunting(rng):
    x, y0, w, h = CELLS["bunting"]
    im, d, S = _canvas(w, h)
    W, Hc = w * S, h * S
    n = 12
    cols = [(0.80, 0.07, 0.10), (0.97, 0.97, 0.95), (0.95, 0.75, 0.10), (0.10, 0.30, 0.70), (0.10, 0.55, 0.25)]
    sag = lambda u: 0.10 * Hc + 0.18 * Hc * math.sin(math.pi * u)    # noqa: E731
    d.line([(i, sag(i / W)) for i in range(0, W, 8)], fill=_c((0.85, 0.85, 0.85)), width=S * 2)
    for k in range(n):
        u0, u1 = (k + 0.1) / n, (k + 0.9) / n
        um = (u0 + u1) / 2
        d.polygon([(u0 * W, sag(u0)), (u1 * W, sag(u1)), (um * W, sag(um) + 0.62 * Hc)], fill=_c(cols[k % len(cols)]))
    return _finish(np.asarray(im, float) / 255, w, h)


ATLAS_SCALE = 1   # texture budget tier 2 (config/materials.yaml settings.crowd_atlas_scale, set by pipeline/textures.py)


def atlas(seed=7) -> np.ndarray:
    """The whole `crowd` atlas, RGBA floats 0..1 (AW x AH; x ATLAS_SCALE). With ATLAS_SCALE k > 1 every cell is drawn k
    times larger at k times its place, so the UVs (rect_uv, from the unscaled CELLS) do not change. The rendered people
    come from assets/crowd/people.png: used as they are when the sheet is k x 4096 wide (tools/pack_crowd.py at
    k x 256 x 512 a person), else enlarged (no new detail until the people are rendered larger)."""
    global AW, AH
    k = int(ATLAS_SCALE)
    if k <= 1:
        return _atlas(seed)
    saved, aw, ah = dict(CELLS), AW, AH
    try:
        for n_, (x, y, w, h) in saved.items():
            CELLS[n_] = (x * k, y * k, w * k, h * k)
        AW, AH = aw * k, ah * k
        return _atlas(seed, k)
    finally:
        CELLS.clear()
        CELLS.update(saved)
        AW, AH = aw, ah


def _atlas(seed=7, k=1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = np.zeros((AH, AW, 4))

    def put(name, img):
        x, y, w, h = CELLS[name]
        out[y:y + h, x:x + w] = img

    sheet_path = ROOT / "assets/crowd/people.png"
    if sheet_path.exists():                   # rendered people (tools/render_crowd.py, tools/pack_crowd.py)
        im = Image.open(sheet_path).convert("RGBA")
        ks = max(1, im.size[0] // 4096)                 # the sheet's own scale (pack_crowd at ks x 256 x 512 a person)
        if ks != k:
            im = im.resize((im.size[0] * k // ks, im.size[1] * k // ks), Image.LANCZOS)
        sheet = np.asarray(im, float) / 255
        for i in range(96):
            fx, fy = (i % 16) * 256 * k, (i // 16) * 512 * k
            put(f"p{i}", sheet[fy:fy + 512 * k, fx:fx + 256 * k])
            sx, sy = (i % 32) * 128 * k, (6 * 512 + (i // 32) * 256) * k
            put(f"s{i}", sheet[sy:sy + 256 * k, sx:sx + 128 * k])
    else:                                     # the drawn people (up to v16l)
        for i in range(96):
            kind = ("seated" if i in SEATED else "kid" if i in KIDS else "marshal" if i in MARSHALS else
                    "flag" if i in FLAG_WAVERS else "standing")
            img = draw_person(rng, kind, back=i in BACKS)
            put(f"s{i}", img)
            big = np.asarray(Image.fromarray((img * 255).astype(np.uint8), "RGBA").resize((256, 512), Image.LANCZOS), float) / 255
            put(f"p{i}", big)
    cb_ = chair_back_cfg()
    if cb_:
        for i, (h_, t_, s_) in CAMP_CUT_CELLS.items():
            for nm_ in (f"p{i}", f"s{i}"):
                x, y, w, h = CELLS[nm_]
                out[y:y + h, x:x + w] = _cut_chair_back(out[y:y + h, x:x + w], h_, t_, s_, cb_)
    if white_chairs_on():
        for i, (h_, t_, s_) in WHITE_CHAIR_CELLS.items():
            for nm_ in (f"p{i}", f"s{i}"):
                x, y, w, h = CELLS[nm_]
                out[y:y + h, x:x + w] = _whiten_chair(out[y:y + h, x:x + w], h_, t_, s_, form=monobloc_cfg())
    mpath = ROOT / "assets/crowd/marshals.png"
    if (marshal_cfg().get("look") or {}).get("enabled", True) and mpath.exists():
        # the course marshals (tools/render_marshals.py): orange overalls or jackets, caps, radios; standing, arms
        # folded, leaning on a wall, a furled yellow flag, a radio to the ear. look.enabled: false = the 0.20.0 renders
        ms = np.asarray(Image.open(mpath).convert("RGBA"), float) / 255
        # the sheet is drawn at 256 x 512 a figure: scaled to the atlas's scale k (texture budget crowd_atlas_scale; the
        # loop used `k` for the figure and put scale-1 cells into a scale-2 atlas)
        for m_, i in enumerate(MARSHALS):
            img = ms[:, m_ * 256:(m_ + 1) * 256]
            im8 = Image.fromarray((img * 255).astype(np.uint8), "RGBA")
            if k != 1:
                img = np.asarray(im8.resize((256 * k, 512 * k), Image.LANCZOS), float) / 255
            put(f"p{i}", img)
            put(f"s{i}", np.asarray(im8.resize((128 * k, 256 * k), Image.LANCZOS), float) / 255)
        tc = tabard_cfg()
        if tc is not None:
            # the tabard marshals (render_marshals.py --tabard) over the marshal cells config names; marshal_cells()
            # sends the corner groups to them and the rest to the other cells
            ts = np.asarray(Image.open(ROOT / "assets/crowd/marshal_tabards.png").convert("RGBA"), float) / 255
            for m_, c_ in enumerate(tc.get("cells", [1, 3, 4])[: ts.shape[1] // 256]):
                i = MARSHALS[int(c_)]
                im8 = Image.fromarray((ts[:, m_ * 256:(m_ + 1) * 256] * 255).astype(np.uint8), "RGBA")
                put(f"p{i}", np.asarray(im8.resize((256 * k, 512 * k), Image.LANCZOS), float) / 255 if k != 1
                    else ts[:, m_ * 256:(m_ + 1) * 256])
                put(f"s{i}", np.asarray(im8.resize((128 * k, 256 * k), Image.LANCZOS), float) / 255)
    for n in VEHICLES:
        put(n, draw_vehicle(n, rng))
    for n in ("car_end", "van_end", "camper_end"):
        put(n, draw_end(n, rng))
    import camp_kit
    new_bikes = camp_kit.on("bikes")         # 0.20.0: drawn afresh (camp_kit.draw_bike); config/crowds.yaml camp_kit.bikes
    for n in BIKES:
        put(n, camp_kit.draw_bike(n, CELLS[n][2], CELLS[n][3], BIKES[n][0]) if new_bikes else draw_bike(n, rng))
    for n in ("flag_manx", "flag_union", "flag_ireland", "flag_chequered"):
        put(n, draw_flag(n, rng))
    for k in range(6):
        put(f"sheep{k}", draw_sheep(k, rng))
    for n in ("tent_dome", "tent_bell"):
        put(n, draw_tent(n, rng))
    put("bunting", draw_bunting(rng))
    x, y, w, h = CELLS["pole"]
    out[y:y + h, x:x + w] = np.dstack([np.full((h, w, 3), 0.78), np.ones((h, w))])
    for n in ("roof", "white"):
        x, y, w, h = CELLS[n]
        out[y:y + h, x:x + w] = np.dstack([np.full((h, w, 3), 0.88), np.ones((h, w))])
    import life3d
    if life3d.on("people") or life3d.on("marshals"):
        if life3d.detail("texture"):
            # the 3D people's detail tiles (faces, clothes, hair; near white, tinted by their vertex colours)
            import people_tiles
            for n in BODY_TILES:
                put(n, people_tiles.draw(n, CELLS[n][2]))
    return out


# ----------------------------------------------------------------------------- geometry
def card(mesh, P, base, right, w, h, cell, tint=None, up=None, lift=0.0, uvr=None):
    """Double-sided quad: bottom-middle at base, width along `right` (unit 2-vector or 3-vector)."""
    r = np.array([right[0], right[1], 0.0]) if len(right) == 2 else np.asarray(right, float)
    u = np.array([0.0, 0.0, 1.0]) if up is None else np.asarray(up, float)
    b = np.asarray(base, float) + np.array([0, 0, lift])
    a0, a1 = b - r * w / 2, b + r * w / 2
    pts = [P(*a0), P(*a1), P(*(a1 + u * h)), P(*(a0 + u * h))]
    u0, v0, u1, v1 = rect_uv(cell) if uvr is None else uvr
    uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    n = np.cross(r, u)
    mesh.face(pts, n, uv, tint)
    mesh.face(pts, -n, uv, tint)
    return 4


def body_card(mesh, P, base, right, face, w, h, cell, vol, uvr=None):
    """A person card with some body to it (Chris, 13 Dec 0.19.2 lap: "the crowd looks 2D"): folded down its middle
    so the centre line stands `bend_m` (of a 1 m card) nearer the road than the edges, a shallow V that turns with
    the view instead of a flat board; shading normals rounded across it like a torso (edges turned `round_deg`
    sideways, all tilted up a little), and a vertex colour from `foot_shade` at the feet (the ground's occlusion)
    to full at the head. Double-sided. 8 triangles (the flat card: 4). ESTIMATED values."""
    r = np.array([right[0], right[1], 0.0])
    fc = np.array([face[0], face[1], 0.0])
    up = np.array([0.0, 0.0, 1.0])
    b = np.asarray(base, float)
    bend = float(vol.get("bend_m", 0.10)) * w
    rd = math.radians(float(vol.get("round_deg", 50.0)))
    tilt = float(vol.get("tilt_up", 0.25))
    fs = float(vol.get("foot_shade", 0.72))
    u0, v0, u1, v1 = rect_uv(cell) if uvr is None else uvr
    um = (u0 + u1) / 2
    cols = [(-1.0, u0), (0.0, um), (1.0, u1)]
    pts_b = [b + r * w / 2 * k + fc * (bend if k == 0 else 0.0) for k, _ in cols]
    nrm = [fc * math.cos(rd * k) + r * math.sin(rd * k) + up * tilt for k, _ in cols]
    nrm = [n / np.linalg.norm(n) for n in nrm]
    lo, hi = (fs, fs, fs), (1.0, 1.0, 1.0)
    for a_, c_ in ((0, 1), (1, 2)):
        pts = [P(*pts_b[a_]), P(*pts_b[c_]), P(*(pts_b[c_] + up * h)), P(*(pts_b[a_] + up * h))]
        uv = [(cols[a_][1], v0), (cols[c_][1], v0), (cols[c_][1], v1), (cols[a_][1], v1)]
        vn = [nrm[a_], nrm[c_], nrm[c_], nrm[a_]]
        n0 = np.cross(pts_b[c_] - pts_b[a_], up)
        n0 = n0 if np.dot(n0, fc) > 0 else -n0
        tint = [lo, lo, hi, hi]
        mesh.face(pts, n0, uv, tint, vn=vn)
        mesh.face(pts, -n0, uv, tint, vn=[-v for v in vn])
    return 8


def flat(mesh, P, corners, cell, tint=None):
    """Horizontal quad (roof), double-sided."""
    pts = [P(*c) for c in corners]
    u0, v0, u1, v1 = rect_uv(cell, pad=3)
    uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    mesh.face(pts, np.array([0, 0, 1.0]), uv, tint)
    mesh.face(pts, np.array([0, 0, -1.0]), uv, tint)


BODY_TINTS = [(0.95, 0.95, 0.95), (0.20, 0.20, 0.22), (0.62, 0.63, 0.66), (0.40, 0.42, 0.45), (0.70, 0.12, 0.10),
              (0.15, 0.25, 0.50), (0.85, 0.85, 0.88), (0.10, 0.10, 0.11), (0.30, 0.38, 0.30), (0.55, 0.50, 0.45)]
BIKE_TINTS = [(0.85, 0.10, 0.10), (0.10, 0.10, 0.11), (0.95, 0.95, 0.95), (0.15, 0.30, 0.75), (0.95, 0.55, 0.05),
              (0.20, 0.55, 0.20), (0.60, 0.62, 0.65)]
TENT_TINTS = [(0.20, 0.45, 0.25), (0.15, 0.30, 0.60), (0.85, 0.50, 0.10), (0.70, 0.12, 0.10), (0.55, 0.55, 0.50),
              (0.30, 0.35, 0.30), (0.95, 0.90, 0.75)]


def tyre(mesh, P, cen, f, up, side, r, width, n=6):
    """A dark 6-sided tyre tread round `cen` in the (f, up) plane, `width` across `side`."""
    wu0, wv0, wu1, wv1 = rect_uv("white", pad=3)
    ring = [f * r * math.cos(2 * math.pi * j / n + math.pi / n) + up * r * math.sin(2 * math.pi * j / n + math.pi / n)
            for j in range(n)]
    for j in range(n):
        a, b = ring[j], ring[(j + 1) % n]
        q = [cen + a - side * width / 2, cen + b - side * width / 2, cen + b + side * width / 2, cen + a + side * width / 2]
        mesh.face([P(*v) for v in q], a + b, [(wu0, wv0), (wu1, wv0), (wu1, wv1), (wu0, wv1)], (0.10, 0.10, 0.10))
    return 2 * n


GLASS_TINT = (0.16, 0.18, 0.21)
TYRE_TINT = (0.10, 0.10, 0.10)
# config/crowds.yaml car_shape, set by Life: tumblehome_m pulls each side in by up to this much from the belt line to
# the roof (vans and campers half of it), so a parked car's glasshouse leans in as real ones do, not a slab-sided box
CAR_SHAPE = {"tumblehome_m": 0.0}


def vehicle(mesh, P, x, y, z, fwd, name, tint):
    """A parked vehicle, closed: the side outline (profile) extruded across the width, its sides showing the drawn
    side cell, the run round it in body colour with glass on the screens, a dark underside, the drawn back end just
    proud of the tail, and four 6-sided wheels capped with the drawn wheel. fwd: unit 2-vector, nose at -fwd."""
    L, Wd, Hh = VEHICLES[name]
    _, _, cw, ch = CELLS[name]
    hc = L * ch / cw                                  # the side cell's height in metres
    f = np.array([fwd[0], fwd[1], 0.0])
    s = np.array([-fwd[1], fwd[0], 0.0])
    up = np.array([0.0, 0.0, 1.0])
    c = np.array([x, y, z])
    pts, belt, wheels, r_w = profile(name)
    u0, v0, u1, v1 = rect_uv(name)
    wu0, wv0, wu1, wv1 = rect_uv("white", pad=3)
    W = lambda a, h, k, inset=0.0: c + f * (a - L / 2) + s * k * (Wd / 2 - inset) + up * h        # noqa: E731
    UV = lambda a, h: (u0 + (u1 - u0) * a / L, v0 + (v1 - v0) * h / hc)                          # noqa: E731
    # tumblehome (CAR_SHAPE): the side pulled in from the belt line to the roof; same triangles
    top_ = max(h for _, h in pts)
    tum_ = float(CAR_SHAPE.get("tumblehome_m", 0.0)) * (1.0 if name in ("saloon", "hatch", "estate", "suv") else 0.5)
    tin = lambda h: tum_ * min(1.0, max(0.0, (h - belt) / max(top_ - belt, 1e-6)))                 # noqa: E731
    tris = _triangulate(pts)
    n = 0
    for k in (-1, 1):                                 # the two sides: the drawing (planar unless tumblehome)
        for t in tris:
            mesh.face([P(*W(*pts[i], k, tin(pts[i][1]))) for i in t], s * k, [UV(*pts[i]) for i in t], tint)
            n += 1
    m = len(pts)
    for i in range(m):                                # the run round the outline
        (a0, h0), (a1, h1) = pts[i], pts[(i + 1) % m]
        d = np.array([a1 - a0, h1 - h0])
        nrm = up * d[0] - f * d[1]                    # outward: the outline runs clockwise in (along, height)
        screen = min(h0, h1) >= belt - 0.01 and abs(h1 - h0) > 0.2 and abs(a1 - a0) > 0.05
        bottom = max(h0, h1) < belt * 0.5 and abs(h1 - h0) < 0.01
        col = GLASS_TINT if screen else TYRE_TINT if bottom else tint
        quad = [W(a0, h0, -1, tin(h0)), W(a1, h1, -1, tin(h1)), W(a1, h1, 1, tin(h1)), W(a0, h0, 1, tin(h0))]
        mesh.face([P(*q) for q in quad], nrm, [(wu0, wv0), (wu1, wv0), (wu1, wv1), (wu0, wv1)], col)
        n += 2
    import life3d
    if life3d.on("vans") and name in ("van", "saloon", "hatch", "estate", "suv"):
        # life3d.vans: a front (bumper, grille, lamps, plate, wing mirrors) on the run round the nose
        nose_h = max(h for a, h in pts if a <= 0.25)
        scr = [a for a, h in pts if h >= belt + 0.05]
        o3 = life3d.Out(mesh, P, [(wu0, wv0), (wu1, wv0), (wu1, wv1), (wu0, wv1)])
        life3d.vehicle_front(o3, c, f, s, up, L, Wd, belt, nose_h, min(scr) if scr else L * 0.3, tint)
        n += o3.tris
    endc = END_CELL[name]                             # the back end, drawn: lights, glass, blank plate
    bw, bh = END_SPEC[endc]
    span = max(bw, bh) * Wd / bw                      # the drawing scaled so its body is the vehicle's width
    h_tail = max(h for a, h in pts if a >= L - 0.15) + 0.03     # cropped at the body's height at the tail
    hc_ = min(span, h_tail)                           # (review-v16m: camper end too big, saloon's over the boot)
    eu0, ev0, eu1, ev1 = rect_uv(endc)
    ev1 = ev0 + (ev1 - ev0) * hc_ / span
    back = c + f * (L / 2 + 0.015)
    q = [back - s * span / 2, back + s * span / 2, back + s * span / 2 + up * hc_, back - s * span / 2 + up * hc_]
    mesh.face([P(*p_) for p_ in q], f, [(eu0, ev0), (eu1, ev0), (eu1, ev1), (eu0, ev1)], tint)
    n += 2
    for wa in wheels:                                 # wheels: 6-sided, outer cap shows the drawn wheel
        for k in (-1, 1):
            ring_o, ring_i = [], []
            for j in range(6):
                t_ = np.pi * 2 * j / 6 + np.pi / 6
                da, dh = r_w * np.cos(t_), r_w + r_w * np.sin(t_)
                ring_o.append((wa + da, dh))
                ring_i.append(W(wa + da, dh, k, 0.24))
            cap = [W(a_, h_, k, 0.01) for a_, h_ in ring_o]
            for j in range(1, 5):
                ids = (0, j, j + 1)
                mesh.face([P(*cap[i]) for i in ids], s * k, [UV(*ring_o[i]) for i in ids], None)
            n += 4
            low = min(h for _, h in pts)                  # the body's underside
            for j in range(6):
                j2 = (j + 1) % 6
                if min(ring_o[j][1], ring_o[j2][1]) > low:  # tread inside the closed body: never seen (review-v16m)
                    continue
                mid = (np.array(ring_o[j]) + np.array(ring_o[j2])) / 2 - (wa, r_w)
                nrm = f * mid[0] + up * mid[1]
                mesh.face([P(*cap[j]), P(*cap[j2]), P(*ring_i[j2]), P(*ring_i[j])], nrm,
                          [(wu0, wv0), (wu1, wv0), (wu1, wv1), (wu0, wv1)], TYRE_TINT)
                n += 2
    return n


# ----------------------------------------------------------------------------- placement
def _ranges(rows, s, key, default):
    for r in rows or []:
        if r["from"] <= s < r["to"]:
            return r[key]
    return default


class Life:
    def __init__(self, dr, cfg_path: Path):
        self.d = dr
        self.sc = dr.sc
        self.c = yaml.safe_load(cfg_path.read_text()) if cfg_path.exists() else {}
        self.rng = np.random.default_rng(int(self.c.get("seed", 2026)))
        # film.spot_when_film_empty under 1 (Chris, 14 Dec card): the spot crowd where the films show nobody is drawn at
        # full density with self.rng as before and thinned by this stream, so every other draw of the build is unchanged
        self.thin_rng = np.random.default_rng(int(self.c.get("seed", 2026)) + 71)
        self._thin = None
        cs_ = self.c.get("car_shape") or {}
        CAR_SHAPE["tumblehome_m"] = float(cs_.get("tumblehome_m", 0.0)) if cs_.get("enabled", False) else 0.0
        self.groups = []                    # (what, station, side, count, source, note)
        self.spot_rows = []
        self.people = 0
        self.dbg = {}
        self.taken = np.zeros((dr.n, 2), bool)        # stations already given a spot crowd
        self.placed = []                    # (x, y, tag) of every person, for the behind-the-edge check
        self.feet = []                      # (x, y, feet z, ground z, support, tag): the float check
        self.feet_seen = []                 # per person: placed where a film saw people (crowd_people.csv)
        self.vis = []                       # per person: (head clearance seen from the saddle m, card top above road m)
        # lift_mode support (crowds.yaml edges.support): the drawn supports film-seen people stand on behind a tall edge,
        # per (index, side col): (far face, depth, top z, style) or None where none fits; and who stands on which
        self.sup = {}
        self.sup_of = {}                    # index into self.feet -> (j, col) of the support under them
        self.sup_info = {}                  # (j, col) -> (edge height in front, support top above the edge's foot)
        self.sup_rows = []                  # crowd_supports.csv: one row per support drawn
        self._seen = None                   # crowd_line: (film-seen?, crowd kind) of the people being placed
        if os.environ.get("CROWD_FILM_FIT", "1") == "0":
            # the four parts of review-v0.22.0 item 2 off for one build, to measure against (as 0.22.0)
            sp_ = ((self.c.get("edges") or {}).get("support") or {})
            for k_ in ("verge_seated", "staging", "bank_form"):
                if isinstance(sp_.get(k_), dict):
                    sp_[k_]["enabled"] = False
            if isinstance((self.c.get("film") or {}).get("cap"), dict):
                self.c["film"]["cap"]["enabled"] = False
        e0 = self.c.get("edges") or {}
        self.sup_skip = np.zeros(dr.n, bool)
        ds0 = dr.data_station()
        for a_, b_ in ((e0.get("support") or {}).get("skip_data_m") or []):
            self.sup_skip |= (ds0 >= float(a_)) & (ds0 < float(b_))
        e = self.c.get("edges") or {}
        self.behind = bool(e.get("behind_edges", True)) and os.environ.get("CROWD_BEHIND_EDGES", "1") != "0"
        self.tag = "crowd"
        # race day as the films show it (data/raceday_survey.csv, pipeline/raceday.py): people, marshals, flags and
        # parked vehicles from the survey first; the published spots and the background rule only where no film covers
        self.film = getattr(dr, "film", None)
        self.film_on = bool(getattr(dr, "film_on", False)) and bool((self.c.get("film") or {}).get("enabled", True))
        self.fstat = {}
        # film.weak_empty (0.31, Chris's card 14 Dec, review-v0.29.0 finding 3): where the race-day film's rows over a
        # film-empty cell all note it did not really see the verge (out of frame, camera rolled, blur, reflections), the
        # rule spot crowd keeps `share` there, not film.spot_when_film_empty. The same thinning stream decides, so every
        # other draw of the build is unchanged. Empty = as 0.30.0.
        we_ = (self.c.get("film") or {}).get("weak_empty") or {}
        self.weak_cells = self.film.weak_empty(we_.get("match", "out of frame")) \
            if self.film_on and self.film is not None and we_.get("enabled", False) else set()
        self.weak_share = float(we_.get("share", 0.5))
        # film.sure_empty (review-v0.31.0 finding 8, card 1, recommended option): where both films log nobody at high
        # confidence over a 10 m cell (and the race-day film's "nobody" has no caveat), the rule spot crowd keeps
        # nobody there, not film.spot_when_film_empty. The same thinning stream decides. Empty = as 0.32.0.
        se_ = (self.c.get("film") or {}).get("sure_empty") or {}
        self.sure_cells = self.film.sure_empty(tuple(se_.get("confidence", ["high"])), weak=self.weak_cells) \
            if self.film_on and self.film is not None and se_.get("enabled", False) \
            and os.environ.get("CROWD_SURE_EMPTY", "1") != "0" else set()
        self._need_seen = False             # film.cap.top_up.floor.seen_only: a try a rider would not see is not drawn
        # edges.support.wall_top (0.31, review-v0.29.0 finding 3: Handley's 19,120 R, film 2023 399.4 s "2-3 seated on
        # raised wall top behind steel railing", placed nobody behind the 3.3-3.6 m wall): where a film row says the people
        # are on the wall top, the support behind the wall is raised to the wall's own top (not show_above_m below it), past
        # its kind's max_m, so they sit at the level the film shows. Empty = as 0.30.0.
        wt_ = ((e.get("support") or {}).get("wall_top")) or {}
        self.wall_top = self.film.notes_cells(wt_.get("match", "wall top")) \
            if self.film_on and self.film is not None and wt_.get("enabled", False) else set()
        self.wall_top_cfg = wt_
        self.apron = self.apron_setup()
        # closed to spectators (config `closed`; Chris 12 Dec: no crowd on the Mountain, only marshals): per index, side
        self.closed = np.zeros((dr.n, 2), bool)
        cz = self.c.get("closed") or {}
        if cz.get("enabled", True):
            ds = dr.data_station()
            for z_ in cz.get("zones") or []:
                if not z_.get("enabled", True):
                    continue
                inz = (ds >= float(z_["from"])) & (ds < float(z_["to"]))
                zs_ = z_.get("side", "B")                          # a zone may close one side only (0.20.0)
                self.closed[inz, :] = True if zs_ == "B" else self.closed[inz, :]
                if zs_ in ("L", "R"):
                    self.closed[inz, 0 if zs_ == "L" else 1] = True
                for k_ in z_.get("keep") or []:
                    ink = (ds >= float(k_["from"])) & (ds < float(k_["to"]))
                    for col in ((0, 1) if k_.get("side", "B") == "B" else (0,) if k_["side"] == "L" else (1,)):
                        self.closed[ink, col] = False
        self.shut_n = {}
        # The Mountain's spectators as the films show them (config `mountain`, 14 Dec): seated groups spaced along the
        # bank, numbers from the films, parked cars in one line on level ground. Per index: inside the stretch.
        self.mtn = dict(self.c.get("mountain") or {})
        self.mtn_on = bool(self.mtn.get("enabled", False)) and os.environ.get("MOUNTAIN_SPECTATORS", "1") != "0"
        ds_ = dr.data_station()
        self.in_mtn = (ds_ >= float(self.mtn.get("from", 0))) & (ds_ < float(self.mtn.get("to", 0))) if self.mtn_on \
            else np.zeros(dr.n, bool)
        self.mstat = {}
        # closed side-road mouths where the films show a crowd behind barriers across the mouth (config
        # `side_road_crowds`, 0.21.0): people may stand on the side road there, inside the strip from the course edge
        # out to depth_m. Everywhere else free() keeps them off side roads, as before.
        self.mouth_ok = None
        polys = []
        ds = dr.data_station()
        for z_ in self.c.get("side_road_crowds") or []:
            if not z_.get("enabled", True):
                continue
            k_ = np.flatnonzero((ds >= float(z_["from"])) & (ds <= float(z_["to"])))
            if len(k_) < 2:
                continue
            sd_ = 1.0 if z_.get("side", "L") == "L" else -1.0
            sc_ = self.sc
            near = [(sc_.pe[j] + sd_ * sc_.le[j] * sc_.half[j], sc_.pn[j] + sd_ * sc_.ln[j] * sc_.half[j]) for j in k_]
            o_ = [sc_.half[j] + float(z_.get("depth_m", 12.0)) for j in k_[::-1]]
            far = [(sc_.pe[j] + sd_ * sc_.le[j] * o, sc_.pn[j] + sd_ * sc_.ln[j] * o) for j, o in zip(k_[::-1], o_)]
            from shapely.geometry import Polygon
            pg = Polygon(near + far)
            polys.append(pg if pg.is_valid else pg.buffer(0))
        if polys:
            from shapely.ops import unary_union
            self.mouth_ok = unary_union(polys)

    def film_cap_setup(self):
        """crowds.yaml film.cap (14 Dec, review-v0.22.0 item 2a: 2,170 people stood on the supports where the films
        show 784; the spots' race-day density had no cap off the Mountain). Per station and side where a film saw
        people: the heads it shows per 10 m (RaceDay.film_heads: counted from the survey notes, else the class's middle)
        and the surveyed stretch (row) the cell belongs to. crowd_line places film-seen people at no more than `rate`
        times those heads, and never more than `max_ratio` times the heads of a stretch in all (a budget per stretch,
        shared by the published spots and film_people). Off on the Mountain (its own `mountain.film_class_cap`) with
        skip_mountain. SEEN: the heads; ESTIMATED: the rate and ratio."""
        fc = (self.c.get("film") or {}).get("cap") or {}
        self.fcap = None
        if not (self.film_on and fc.get("enabled", False)):
            return
        import raceday
        d, sc = self.d, self.sc
        fh = self.film.film_heads(notes=bool(fc.get("heads_from_notes", True)), fixes=fc.get("heads_fixes"),
                                  note_first=bool(fc.get("note_count_first", False)))
        cell = (sc.st // raceday.CELL).astype(int)
        rate = np.full((d.n, 2), np.nan)
        seg = np.full((d.n, 2), -1, int)
        for col, sd in enumerate("LR"):
            for c_ in np.unique(cell):
                got = fh.get((sd, int(c_)))
                if got is not None:
                    k = cell == c_
                    rate[k, col], seg[k, col] = got[0], got[1]
        if fc.get("skip_mountain", True):
            rate[self.in_mtn, :], seg[self.in_mtn, :] = np.nan, -1
        mr = float(fc.get("max_ratio", 1.5))
        heads = {}
        for col in (0, 1):
            for j in np.flatnonzero(seg[:, col] >= 0):
                key = (int(seg[j, col]), col)
                heads[key] = heads.get(key, 0.0) + float(rate[j, col]) * d.step / 10.0
        self.fcap = dict(rate=rate, seg=seg, ratio=float(fc.get("rate", 1.0)), heads=heads, placed={},
                         left={}, visible={}, count_visible=bool(fc.get("count_visible", False)) and self.sight_on)
        # a stretch's budget: max_ratio times its heads, rounded down; a stretch under one budgeted head gets one person
        # with that chance (its own generator, so the rest of the crowd draws as before)
        rr_ = np.random.default_rng(int(self.c.get("seed", 2026)) + 17)
        for k_, h_ in sorted(heads.items()):
            b_ = int(math.floor(mr * h_ + 1e-6))
            self.fcap["left"][k_] = b_ if b_ >= 1 else int(rr_.random() < mr * h_)

    def film_cell(self, j, col):
        """The joined film entry (RaceDay.people) for station j, side col: dict(den, place, back, ...) or None."""
        if not self.film_on:
            return None
        import raceday
        return self.film.people().get(("LR"[col], int(self.sc.st[j] // raceday.CELL)))

    def verge_seat(self, j, col):
        """crowds.yaml edges.support.verge_seated (14 Dec, review-v0.22.0 item 2b): where the film saw people seated on
        the verge in front of the hedge (place `verge`, setback 0-2 m), metres beyond the road edge to seat one there, on
        the drawn ground in front of the first edge (a hedge, wall or Manx hedge bank); None where there is no edge,
        padding or a pavement in front, or less verge than min_from_road_m + gap_m (each reason counted in the build
        log). SEEN: the place and setback class; ESTIMATED: the spot within it."""
        v = ((self.c.get("edges") or {}).get("support") or {}).get("verge_seated") or {}
        why = None
        gs = self.d.edges_at(j, col)
        if self.sc.pav[j, col] or self.sc.pit_rows[j]:
            why = "pavement"
        elif not gs:
            why = "no_edge"
        elif gs[0][4]:
            why = "padding_in_front"                       # air fence, bales, blocks: people stay behind them
        lo = float(v.get("min_from_road_m", 1.0))
        hi = min(float(gs[0][0]) - float(v.get("gap_m", 0.35)), float(v.get("max_from_road_m", 2.5))) if gs else 0.0
        if why is None and hi < lo:
            why = "verge_too_narrow"
            self.__dict__.setdefault("_vs_near", []).append(float(gs[0][0]))
        if why is not None:
            self.dbg["verge_seat_" + why] = self.dbg.get("verge_seat_" + why, 0) + 1
            return None
        return float(self.rng.uniform(lo, hi))

    def shut(self, x, y, what):
        """True where the road is closed to spectators (config `closed`): the caller places nothing. Marshals pass."""
        if not self.closed.any() or self.tag == "marshal":
            return False
        i, o, _ = self.d.surface.station_offset(np.array([x]), np.array([y]))
        if self.closed[int(i[0]), 0 if o[0] > 0 else 1]:
            self.shut_n[what] = self.shut_n.get(what, 0) + 1
            return True
        return False

    def mesh(self, kind, x, y):
        return self.d.lay.mesh(kind, MAT, x, y)

    # .............................................................. helpers
    def pos(self, i, col, beyond, along=0.0):
        sc = self.sc
        side = 1.0 if col == 0 else -1.0
        o = side * (sc.half[i] + beyond)
        t = np.array([sc.te[i], sc.tn[i]])
        x = sc.pe[i] + sc.le[i] * o + t[0] * along
        y = sc.pn[i] + sc.ln[i] * o + t[1] * along
        f = -side * np.array([sc.le[i], sc.ln[i]])     # facing the road
        return x, y, float(self.d.surface(np.array([x]), np.array([y]))[0]), t, f

    def free(self, x, y, r):
        ok_road = self.mouth_ok is not None and bool(shapely.contains_xy(self.mouth_ok, x, y))
        return self.d.clear_of_buildings(x, y, r, side_road_ok=ok_road)

    def lift_support(self, lift):
        """What holds up someone lifted by `lift` (Crowd.where): nothing ('ground') when not lifted; a drawn spectator
        bank in lift_mode ground (the only lift left there); the assumed higher field in the old lift mode."""
        if lift <= 0.0:
            return "ground"
        return "bank" if str((self.c.get("edges") or {}).get("lift_mode", "lift")) in ("ground", "support") else "assumed_field"

    def life3d_person(self, x, y, z, f, face, k, s, j, col, u, hint=None):
        """A 3D person (config life3d, pipeline/life3d.py) within reach_m of the road edge: drawn into the Crowds LOD0
        (near detail, never copied into LOD1) and True, so the caller puts the card into LOD1. Pose and colour
        variation from the place, never from self.rng. False = draw the card as before."""
        import life3d
        marshal = self.tag == "marshal" or k in MARSHALS
        if not life3d.on("marshals" if marshal else "people"):
            return False
        c3 = life3d.cfg()
        if u > float(c3.get("reach_m", 35.0)):
            return False
        if not hasattr(self, "_ds3"):
            self._ds3 = self.d.data_station()
        if not life3d.in_zone(float(self._ds3[j])):
            return False
        rr = life3d.hrng(x, y, k)
        cl = life3d.clothes(k, rr, marshal=marshal)
        seat = ("ground" if hint == "ground_seat" else "chair") if k in SEATED else None
        kid = k in KIDS
        # life3d.detail (15 Dec): tiles, stance, hair, kit and baked shade from a stream of its own (pose and colours
        # unchanged); the head turned up the road, to the side `face` is already turned to (towards the bikes coming)
        cl["dt"] = life3d.detail_pick(k, cl, life3d.hrng(x, y, k, 15), kid=kid, seat=seat, marshal=marshal)
        look = 1.0 if (f[0] * face[1] - f[1] * face[0]) >= 0 else -1.0
        pose, lean, fc = "stand", None, face
        if seat is None and not kid:
            pose = life3d.pick(rr, life3d.MARSHAL_POSES if marshal else life3d.STAND_POSES)
            # leaning on the wall, fence or rail just in front (forearms on its top), facing the road
            pc = c3.get("people") or {}
            if not marshal and rr.random() < float(pc.get("lean", 0.5)):
                best = None
                for g in self.d.edges_at(j, col):
                    if g[4] or g[1] > u + 1e-6:
                        continue
                    if best is None or g[1] > best[1]:
                        best = g
                if best is not None and 0.2 <= u - best[1] <= 0.85:
                    zg = self.pos(j, col, (best[0] + best[1]) / 2)[2]
                    h_ = float(best[2]) + zg - (float(z) - 0.03)
                    if float(pc.get("lean_min_m", 0.8)) <= h_ <= float(pc.get("lean_max_m", 1.25)):
                        lean = (u - best[1], h_)
                        a_ = math.radians(rr.uniform(-10, 10))
                        fc = f * math.cos(a_) + np.array([-f[1], f[0]]) * math.sin(a_)
                        self.dbg["life3d_leaning"] = self.dbg.get("life3d_leaning", 0) + 1
        tiles = {n: rect_uv(n, pad=3) for n in BODY_TILES} if (cl["dt"] and cl["dt"]["tx"]) else None
        o = life3d.Out(self.d.lay.mesh("Crowds", MAT, x, y), self.d.P, self._white4(), tiles=tiles)
        F = life3d.Frame((x, y, z - 0.03), fc)
        o.m.mark_near = True
        try:
            if seat == "chair":
                white = k in WHITE_CHAIR_CELLS and white_chairs_on()
                life3d.chair(o, F, (0.88, 0.88, 0.86) if white else life3d.CHAIRS[int(rr.integers(len(life3d.CHAIRS)))], white=white)
            h_s = 1.04 * s * float(rr.uniform(0.96, 1.04)) * (0.68 if kid else 1.0)
            life3d.human(o, F, cl, pose, h_s, rr, seat=seat, lean=lean, kid=kid, look=look)
        finally:
            o.m.mark_near = False
        key = "life3d_marshals" if marshal else "life3d_people"
        self.dbg[key] = self.dbg.get(key, 0) + 1
        self.dbg["life3d_tris"] = self.dbg.get("life3d_tris", 0) + o.tris
        return True

    def _white4(self):
        wu0, wv0, wu1, wv1 = rect_uv("white", pad=3)
        return [(wu0, wv0), (wu1, wv0), (wu1, wv1), (wu0, wv1)]

    def apron_setup(self):
        """crowds.yaml film.busy.pit_rows.apron (15 Dec, review-v0.32.0 finding 1.1: a dozen spectators on the pit-lane
        entry apron at 60,540-60,580 L, where the 2023 frame at 1265.6 s shows it empty and the crowd behind the wall).
        The pit lane's entry is closed to spectators: on the pit side, from entry_m before the pit strip starts to where
        it reaches its full width (the taper), nobody stands within the strip's full width plus pit_rows.apron_m of the
        road edge, unless a film row at high confidence shows people in that 10 m cell. Marshals are not affected.
        Returns (per-station mask, band m, open cells) or None when off. ESTIMATED: entry_m (the paddock's "Pit Lane"
        mouth, OSM, is 26 m before the strip at 60,544 L)."""
        pr = self.busy_cfg().get("pit_rows") or {}
        ap = pr.get("apron") or {}
        sc = self.sc
        if not ap.get("enabled", False) or os.environ.get("CROWD_APRON", "1") == "0" or getattr(sc, "pit_rows", None) is None:
            return None
        ps = np.asarray(getattr(sc, "pit_shift", np.zeros(self.d.n)), float)
        rows = np.asarray(sc.pit_rows, bool)
        if len(ps) != self.d.n or not rows.any():
            return None
        st = np.asarray(sc.st, float)
        full = float(ps.max())
        zone = np.zeros(self.d.n, bool)
        entry = float(ap.get("entry_m", 30.0))
        for i0 in np.flatnonzero(rows & ~np.roll(rows, 1)):        # where the strip starts (in lap order)
            k = i0 - 1
            while k >= 0 and st[i0] - st[k] <= entry:
                zone[k] = True
                k -= 1
            k = i0
            while k < self.d.n and rows[k] and ps[k] < 0.99 * full:  # the taper up to the full width
                zone[k] = True
                k += 1
        band = full + float(pr.get("apron_m", 1.5))
        seen = set()
        if self.film is not None and ap.get("film_opens", True):
            for r in self.film.rows:
                if r["kind"] == "people" and r["confidence"] == "high" and \
                        not r["value"].partition("@")[0] in ("none", "unclear"):
                    for sd in self.film.sides(r):
                        seen.update((sd, c) for c in self.film.cells(r))
        return zone, band, seen

    def apron_shut(self, j, col, u):
        """True: the pit-lane entry apron (film.busy.pit_rows.apron) at station j, side col, u m beyond the road edge."""
        if self.apron is None or self.tag == "marshal" or col != getattr(self.sc, "pit_side", 0):
            return False
        zone, band, seen = self.apron
        if not zone[j] or u >= band:
            return False
        return ("LR"[col], int(self.sc.st[j] // 10)) not in seen

    def edge_clear(self, x, y, z, k, j, col, u):
        """crowds.yaml people.edge_clear (15 Dec, review-v0.32.0 finding 1.1: a seated man at 60,600 R cut off at the
        waist by the hedge top in front of him, his legs in the hedge). Nobody's body inside an edge: a seated person's
        legs reach seat_reach_m towards the road from their feet point and the chair back_m behind it; a standing
        person's feet stand_m either way. Where an edge group (wall, hedge, bank, barrier) overlaps that and its top
        stands over the feet by more than over_m, the person moves back from the road until clear of its far face (by
        clear_m), on the ground drawn there, if there is room before the next edge and no building; if not, or if a
        seated head would then be hidden from the saddle (edges.sight), a seated person stands (a standing figure
        drawn by a hash of the place, not the build's streams). People held up by a support are only stood, never moved.
        Returns (x, y, z, k, u). ESTIMATED: every distance."""
        ec = (self.c.get("people") or {}).get("edge_clear") or {}
        if not ec.get("enabled", False) or os.environ.get("CROWD_EDGE_CLEAR", "1") == "0" or u <= 0.0:
            return x, y, z, k, u
        seated = k in SEATED
        lo, hi = ((u - float(ec.get("seat_reach_m", 0.65)), u + float(ec.get("back_m", 0.3))) if seated else
                  (u - float(ec.get("stand_m", 0.15)), u + float(ec.get("stand_m", 0.15))))
        over = float(ec.get("over_m", 0.3))
        zf = float(z) - 0.03
        gs = self.d.edges_at(j, col, hard=True)
        hit = None
        for g in gs:
            if g[1] < lo or g[0] > hi:
                continue
            top = self.pos(j, col, (g[0] + g[1]) / 2)[2] + float(g[2])
            if top > zf + over:
                hit = g if hit is None or g[1] > hit[1] else hit
        if hit is None:
            return x, y, z, k, u
        key = "seated" if seated else "standing"
        self.dbg[f"edge_clear_{key}_in_edge"] = self.dbg.get(f"edge_clear_{key}_in_edge", 0) + 1
        gz = float(self.d.surface(np.array([x]), np.array([y]))[0])
        on_ground = abs(zf - gz) < 0.1
        u2 = float(hit[1]) + float(ec.get("clear_m", 0.1)) + (u - lo)
        moved = False
        if on_ground:
            nxt = [g for g in gs if g[0] > hit[1] + 1e-6]
            room = (min(g[0] for g in nxt) if nxt else 1e9) - (u2 + (hi - u))
            side = 1.0 if col == 0 else -1.0
            nx_, ny_ = side * self.sc.le[j], side * self.sc.ln[j]
            x2, y2 = x + nx_ * (u2 - u), y + ny_ * (u2 - u)
            if room >= 0.0 and self.free(x2, y2, 0.3):
                z2 = float(self.d.surface(np.array([x2]), np.array([y2]))[0]) + (float(z) - gz)
                hidden = seated and self.sight_on and \
                    self.sight_margin(j, col, u2, z2 - 0.03, 1.2, strict=False) < 0.0
                if not hidden:
                    x, y, z, u, moved = x2, y2, z2, u2, True
                    self.dbg[f"edge_clear_{key}_moved"] = self.dbg.get(f"edge_clear_{key}_moved", 0) + 1
        if not moved and seated:
            rr_ = np.random.default_rng([abs(int(round(float(v) * 10))) % (2 ** 31) for v in (x, y, k)] + [5151])
            k = int(rr_.choice(STANDING + BACKS))
            self.dbg["edge_clear_seated_stood"] = self.dbg.get("edge_clear_seated_stood", 0) + 1
        elif not moved:
            self.dbg["edge_clear_standing_left"] = self.dbg.get("edge_clear_standing_left", 0) + 1
        return x, y, z, k, u

    def person(self, x, y, z, f, t, cells, scale=(0.88, 1.0), front_row=False, support="ground", wave=None, on=None,
               hint=None):
        """One person card facing the road, turned towards oncoming cars so it never shows edge-on. Front-row
        and pavement people (Chris 11 Dec: front rows first) get a second card at right angles with their side
        view, so they keep a body as the car passes them."""
        if self.shut(x, y, "people"):
            return
        rr = self.rng
        turn = math.radians(self.c.get("people", {}).get("turn_to_traffic_deg", 35) + rr.uniform(-20, 20))
        # facing f; rotate towards -t (where the cars come from)
        face = f * math.cos(turn) - t * math.sin(turn)
        # the viewer's right as seen from the road (looking along -face): card() puts the image's left edge at
        # base - right, so the picture reads the right way round (review-v16m: the fronts were mirrored)
        right = np.array([-face[1], face[0]])
        k = int(rr.choice(cells))
        s = rr.uniform(*scale)
        i_, o_, _ = self.d.surface.station_offset(np.array([x]), np.array([y]))
        j_, c_ = int(i_[0]), (0 if o_[0] > 0 else 1)
        u_ = float(abs(o_[0]) - self.sc.half[j_])
        if wave is None:
            x, y, z, k, u_ = self.edge_clear(x, y, z, k, j_, c_, u_)
        if self.sight_on and k in SEATED and self.tag == "crowd" and u_ > 0.0 \
                and self.sight_margin(j_, c_, u_, float(z) - 0.03, 1.2, strict=False) < 0.0:
            # seated where a rider would not see the head over the wall (edges.sight): they stand to watch, as the
            # films show at the rail (Gooseneck, 2023 858.5 s)
            k = int(rr.choice(STANDING + BACKS))
            self.dbg["sight_seated_stood"] = self.dbg.get("sight_seated_stood", 0) + 1
        if self.apron is not None and self.apron_shut(j_, c_, u_):
            # film.busy.pit_rows.apron: the pit-lane entry is closed to spectators (after every self.rng draw of this
            # person, so the rest of the build draws as before)
            self.dbg["pit_apron_closed"] = self.dbg.get("pit_apron_closed", 0) + 1
            return
        thin_ = self._thin
        if thin_ is not None and self.weak_cells and ("LR"[c_], int(self.sc.st[j_] // 10)) in self.weak_cells:
            thin_ = max(thin_, self.weak_share)
            self.dbg["film_empty_weak_tried"] = self.dbg.get("film_empty_weak_tried", 0) + 1
        if thin_ is not None and self.sure_cells and ("LR"[c_], int(self.sc.st[j_] // 10)) in self.sure_cells:
            thin_ = 0.0                     # film.sure_empty: both films sure nobody stands here
            self.dbg["film_sure_empty_dropped"] = self.dbg.get("film_sure_empty_dropped", 0) + 1
        if thin_ is not None and float(self.thin_rng.random()) >= thin_:
            # film.spot_when_film_empty: a rule spot person where the films show nobody, not kept (after every self.rng
            # draw of this person, so the rest of the build draws as at 1.0)
            self.dbg["film_empty_thinned"] = self.dbg.get("film_empty_thinned", 0) + 1
            return
        if self._need_seen and u_ > 0.0 and self.sight_margin(j_, c_, u_, float(z) - 0.03, 1.2 if k in SEATED else None,
                                                             strict=False) < 0.0:
            # film.cap.top_up.floor.seen_only (review-v0.31.0 finding 3): the floor adds people for a rider to see; a
            # try whose head the saddle would not see (the vis test below) is not drawn (Ballaugh 28,020 L: 30 kept)
            self.dbg["film_floor_hidden_dropped"] = self.dbg.get("film_floor_hidden_dropped", 0) + 1
            return
        m = self.mesh("Crowds", x, y)
        if wave is None and self.life3d_person(x, y, z, f, face, k, s, j_, c_, u_, hint):
            # 3D near the road (life3d): the body went into LOD0; the card below is LOD1 (beyond the switch)
            m = self.d.lay.mesh("Crowds", MAT, x, y, lod=1)
        vol = (self.c.get("people") or {}).get("volume") or {}
        if wave is not None:
            # a flag-waving marshal (marshals.wave): the flip-book material, a 2 x 3 m card; cell = phase, mirrored at
            # random (flag in the left hand). Folded like the others when the body is on.
            wm = self.d.lay.mesh("Crowds", WAVE_MAT, x, y)
            c_, mir = int(wave) % WAVERS, bool((int(wave) // WAVERS) % 2)
            w_, h_ = WAVE_CARD_M
            if vol.get("enabled", False):
                body_card(wm, self.d.P, (x, y, z - 0.03), right, face, w_ * s, h_ * s, None, {**vol, "bend_m": float(vol.get("bend_m", 0.1)) / 2}, uvr=wave_uv(c_, mir))
            else:
                card(wm, self.d.P, (x, y, z - 0.03), right, w_ * s, h_ * s, None, uvr=wave_uv(c_, mir))
            self.dbg["marshal_wavers"] = self.dbg.get("marshal_wavers", 0) + 1
            front_row = False
        elif vol.get("enabled", False):
            body_card(m, self.d.P, (x, y, z - 0.03), right, face, 1.0 * s, 2.0 * s, f"p{k}", vol)
            self.dbg["volume_cards"] = self.dbg.get("volume_cards", 0) + 1
        else:
            card(m, self.d.P, (x, y, z - 0.03), right, 1.0 * s, 2.0 * s, f"p{k}")
        if front_row and k not in BACKS and (self.c.get("people") or {}).get("side_card", False):
            # side view, the figure's front towards `face` (the render shows it facing image-left); cropped to the
            # middle 60 % of the cell so the cross with the front card is small (review-v16m: crossed boards)
            u0, v0, u1, v1 = rect_uv(f"s{k}")
            c0, c1 = u0 + (u1 - u0) * 0.2, u0 + (u1 - u0) * 0.8
            b = np.array([x, y, z - 0.03])
            r3 = np.array([-face[0], -face[1], 0.0]) * 0.3 * s
            h3 = np.array([0.0, 0.0, 2.0 * s])
            pts = [self.d.P(*(b - r3)), self.d.P(*(b + r3)), self.d.P(*(b + r3 + h3)), self.d.P(*(b - r3 + h3))]
            uv = [(c0, v0), (c1, v0), (c1, v1), (c0, v1)]
            n3 = np.array([face[1], -face[0], 0.0])
            m.face(pts, n3, uv, None)
            m.face(pts, -n3, uv, None)
            self.dbg["side_cards"] = self.dbg.get("side_cards", 0) + 1
        self.people += 1
        if self._seen is not None and self._seen[0]:
            self.dbg["people_film_seen"] = self.dbg.get("people_film_seen", 0) + 1
        self.placed.append((x, y, self.tag))
        # the float check (every build): feet against the ground drawn under them
        gz = float(self.d.surface(np.array([x]), np.array([y]))[0])
        if on is not None:
            self.sup_of[len(self.feet)] = on
        self.feet.append((x, y, float(z) - 0.03, gz, support, self.tag))
        self.feet_seen.append(bool(self._seen is not None and self._seen[0]))
        # seen from the saddle (review-v0.24.0 finding 2, every build): the head's clearance over what stands in front,
        # and the card's top above the road edge beside them (the review's "sunk": under road + 0.9 m)
        hd_ = 1.2 if k in SEATED else None
        clear_ = self.sight_margin(j_, c_, u_, float(z) - 0.03, hd_, strict=False) if u_ > 0.0 else 1e9
        top_ = float(z) - 0.03 + 2.0 * s - self.pos(j_, c_, 0.0)[2]
        self.vis.append((round(min(clear_, 99.0), 2), round(top_, 2)))

    # .............................................................. behind the real edge
    def where(self, j, col, setback, depth=0.0, need=None, open_ok=False, allow_hidden=False):
        """Where someone at station j stands (Chris, v16q: "always behind barriers, walls, verges"): behind the
        nearest wall, hedge, bank, fence or barrier the build has drawn there (Dressing.behind_edge), `setback`
        behind its far face plus `depth` for the rows, held inside the room before the next edge. Returns
        (metres beyond the road edge, lift) or None when there is nowhere. lift: behind an edge taller than
        `see_over_m` people stand on the higher ground of the field or garden behind it (ESTIMATED: Manx
        fields mostly lie above the road; without it the published spots behind hedges would show nobody);
        on a spectator bank they stand on its top. With no edge at all: None, or with open_ok the open ground
        `open_back_m` away (the moor, a field with no boundary).

        lift_mode "ground" (Chris, 13 Dec 0.19.2 lap: "floating crowd at Kirk Michael"; config edges.lift_mode): nobody is
        lifted above the ground the build draws. Behind an edge they could not see over (the edge's height above the
        ground they stand on, which counts the real rise of the field behind) they would be hidden: HIDDEN is returned
        (crowd_line and the groups skip them), or with allow_hidden (marshals at their post) they stand there anyway.
        On a spectator bank they stand on its top at the bank's own height (not a hedge's or wall's merged with it).
        lift_mode "lift" = as 0.19.2 (the higher field was assumed, not drawn: up to max_lift_m of air under them)."""
        d = self.d
        e = self.c.get("edges") or {}
        if not self.behind:                                   # the v16q rule, kept to measure against
            return d.boundary(j, col) + setback + depth, 0.0
        got = d.behind_edge(j, col, need if need is not None else setback + 0.5)
        mu_ = self.pit_min_u(j, col) if self.sc.pit_rows[j] else 0.0
        if mu_:
            # in the pit rows on the pit side (film.busy.pit_rows): behind the first real edge past the pit lane
            got = None
            gs_ = d.edges_at(j, col, hard=True)
            if self.sf_step_on() and not any(mu_ - 0.2 <= g_[0] <= mu_ + setback + max(depth, 0.0) + 1.0 for g_ in gs_):
                # film.busy.start_finish.step: nothing stands where they would (the white apron wall at Glencrutchery
                # Road, the stone wall past the pit exit, are at the strip's edge, in front of them): on the step at
                # pit-lane level behind it, as the films show them (heads and shoulders over the pit wall)
                return self._sf_where(j, col, mu_, setback, depth)
            for k_, g_ in enumerate(gs_):
                room_ = gs_[k_ + 1][0] - g_[1] if k_ + 1 < len(gs_) else 1e9
                if g_[0] >= mu_ - 1.6 and room_ >= setback + 0.5:
                    got = (g_[1], room_, max(g__[2] for g__ in gs_[:k_ + 1]), None, None)
                    break
            if got is None and self.sf_on() and not any(g_[1] > mu_ - 1.6 for g_ in gs_):
                # film.busy.start_finish: nothing logged past the strip (Glencrutchery Road: the low white apron wall
                # the films show in front of them is drawn, config/track.yaml grandstand.apron_wall, but not logged as
                # an edge here): on the ground just past the strip and its apron, as the film shows them
                return mu_ + setback + float(self.rng.uniform(0.0, max(depth, 0.0) + 0.6)), 0.0
            if got is None:
                return None
        if got is None:
            if not open_ok:
                return None
            lo, hi = e.get("open_back_m", [5.0, 9.0])
            b_ = float(self.rng.uniform(lo, hi)) + depth
            if self.sight_on and not allow_hidden and str(e.get("lift_mode", "lift")) in ("ground", "support") \
                    and self.sight_margin(j, col, b_, self.pos(j, col, b_)[2], strict=False) < 0.0:
                # open ground falling away out of sight (edges.sight): nearer the road if that shows them, else nobody
                b2_ = float(lo)
                if b2_ < b_ and self.sight_margin(j, col, b2_, self.pos(j, col, b2_)[2], strict=False) >= 0.0:
                    return b2_, 0.0
                self.dbg["sight_hidden_open"] = self.dbg.get("sight_hidden_open", 0) + 1
                return HIDDEN
            return b_, 0.0
        far, room, tall, bank, bank_h = (tuple(got) + (None,))[:5]
        mode = str(e.get("lift_mode", "lift"))
        ground = mode in ("ground", "support")
        if bank is not None:                                  # enclosure bank: on the top, a metre either way
            top = (bank_h if (ground and bank_h is not None) else tall) - 0.1
            return bank + float(self.rng.uniform(-0.9, 0.9)), max(top, 0.0)
        beyond = far + setback + min(depth, max(room - setback - 0.4, 0.0))
        beyond = max(beyond, min(float(e.get("min_from_road_m", 1.5)), far + max(room - 0.4, setback)))
        see = float(e.get("see_over_m", 1.25))
        if ground and self.sight_on:
            return self._where_sight(j, col, beyond, far, room, tall, mode, allow_hidden)
        if ground:
            if tall > see:
                # the edge's top above the ground they would stand on (the field's own rise, as drawn, counts)
                z_edge = self.pos(j, col, far)[2]
                z_here = self.pos(j, col, beyond)[2]
                if tall - (z_here - z_edge) > see:
                    if mode == "support" and not allow_hidden and self._seen is not None and self._seen[0]:
                        got_ = self.support_at(j, col, far, room, tall, z_edge)
                        if got_ is not None:
                            far_, dep_, ztop, _ = got_
                            # on the support: inside its top, a step in from either side
                            b_ = float(np.clip(beyond, far_ + 0.45, far_ + dep_ - 0.45))
                            self.dbg["support_people"] = self.dbg.get("support_people", 0) + 1
                            return b_, ztop - self.pos(j, col, b_)[2], (j, col)
                    self.dbg["hidden_behind_edge"] = self.dbg.get("hidden_behind_edge", 0) + 1
                    if self._seen is not None and self._seen[0]:
                        self.dbg["hidden_film_seen"] = self.dbg.get("hidden_film_seen", 0) + 1
                    return (beyond, 0.0) if allow_hidden else HIDDEN
            return beyond, 0.0
        lift = float(np.clip(tall - float(e.get("show_above_m", 1.15)), 0.0, e.get("max_lift_m", 1.3))) if tall > see else 0.0
        return beyond, lift

    def busy_cfg(self):
        """crowds.yaml film.busy (review-v0.24.0 finding 2 and plan item 4): the film-busy stretches the build left thin."""
        return ((self.c.get("film") or {}).get("busy") or {}) if os.environ.get("CROWD_BUSY", "1") != "0" else {}

    def stand_pit_ok(self, j, col):
        """film.busy.pit_rows.stands_past_wall: a film stand may stand in the pit rows past the end of the pit wall
        (config/track.yaml grandstand pit_wall.to_m: the Grandstand's stands at 66-101 L), behind the pit lane."""
        pr = self.busy_cfg().get("pit_rows") or {}
        if not (pr.get("enabled", False) and pr.get("stands_past_wall", False)):
            return False
        w_ = (getattr(self.sc, "gs", None) or {}).get("pit_wall") or {}
        st_ = float(self.sc.st[j])
        lap_ = float(getattr(self.sc, "lap_m", None) or (self.sc.st[-1] - self.sc.st[0] + self.d.step))
        rel_ = st_ - lap_ if st_ > lap_ / 2 else st_
        return "to_m" in w_ and rel_ > float(w_["to_m"])

    def sf_on(self):
        """crowds.yaml film.busy.start_finish (Chris, 14 Dec: the start/finish crowd follows the films). CROWD_SF=0 = off."""
        return bool((self.busy_cfg().get("start_finish") or {}).get("enabled", False)) \
            and os.environ.get("CROWD_SF", "1") != "0"

    def sf_step_cfg(self):
        """crowds.yaml film.busy.start_finish.step: what the start/finish crowd stands on ({} when off)."""
        if not self.sf_on():
            return {}
        st_ = (self.busy_cfg().get("start_finish") or {}).get("step") or {}
        return st_ if st_.get("enabled", False) and os.environ.get("CROWD_SF_STEP", "1") != "0" else {}

    def sf_step_on(self):
        return bool(self.sf_step_cfg())

    def sf_behind_wall(self, j):
        """crowds.yaml film.busy.start_finish.step.behind_wall at station j: {} off or outside the start-line wall
        (config/track.yaml grandstand.exit_wall, from_m-to_m), else the config with wall_back_m (the wall's back face,
        metres beyond the strip: beyond_strip_m + width_m / 2). Review-v0.30.0 finding 2: the step's front stood
        0.15 m in front of the wall (front_beyond_strip_m 0.6 against the wall's near face at 0.75), so the rider saw a
        0.6-0.7 m concrete band under the wall, and the step raised to 0.58-0.73 m showed the crowd from the waist up
        where the film (2023 14.06 s) shows them chest-up in two or three rows. CROWD_SF_WALL=0 = as 0.30.0."""
        bw = (self.sf_step_cfg().get("behind_wall") or {})
        if not bw.get("enabled", False) or os.environ.get("CROWD_SF_WALL", "1") == "0":
            return {}
        xw = (getattr(self.sc, "gs", None) or {}).get("exit_wall") or {}
        if not xw.get("enabled", False):
            return {}
        st_ = float(self.sc.st[j])
        lap_ = float(getattr(self.sc, "lap_m", None) or (self.sc.st[-1] - self.sc.st[0] + self.d.step))
        rel_ = st_ - lap_ if st_ > lap_ / 2 else st_
        if not (float(xw.get("from_m", 0.0)) - 1.0 <= rel_ <= float(xw.get("to_m", 0.0)) + 1.0):
            return {}
        return {**bw, "wall_back_m": float(xw.get("beyond_strip_m", 0.4)) + float(xw.get("width_m", 0.5)) / 2}

    def sf_step(self, j, col, u=None):
        """film.busy.start_finish.step at station j, side col (the pit side in the pit rows): (front face, depth, top z,
        "step"), made once per station and side and drawn by draw_supports with the supports. Glencrutchery Road
        (0.26.0 lap): the drawn ground behind the pit strip falls 0.2-0.7 m below the road (the elevation model), so
        the film's people stood with their heads under the pit wall's top seen from the saddle and the render showed
        none. The films show them on the paved apron at about pit-lane level, the low white wall at their waist (2023
        1265.6 s) and their heads and shoulders over the pit wall (2025 1047.4-1048.0 s; at the Grandstand wall heads
        0.6 m over the 1.1 m stone wall, 2023 13.9 s). The step's top: the strip's outer edge plus top_m, raised in
        0.1 m steps (up to raise_max_m) until a rider sees the head of someone standing `u` beyond the road edge
        (edges.sight); front face against the back of the wall at the strip's edge, depth_m deep, cut short at a
        building. SEEN: the people and their level against the walls. ESTIMATED: the step, its top, depth and front."""
        key = (int(j), int(col))
        if key in self.sup:
            return self.sup[key]
        cf = self.sf_step_cfg()
        mu_ = self.pit_min_u(j, col) if (cf and self.sc.pit_rows[j]) else None
        if not mu_:
            self.sup[key] = None
            return None
        ap_ = float((self.busy_cfg().get("pit_rows") or {}).get("apron_m", 1.5))
        strip = mu_ - ap_                                       # the pit strip's width here
        far_ = strip + float(cf.get("front_beyond_strip_m", 0.6))
        dep = float(cf.get("depth_m", 4.0))
        bw_ = self.sf_behind_wall(j)
        if bw_:
            # behind_wall: the step's front behind the start-line wall's back face, its depth the rows'
            far_ = strip + bw_["wall_back_m"] + float(bw_.get("gap_m", 0.05))
            dep = float(bw_.get("first_row_m", 0.35)) + float(bw_.get("row_pitch_m", 0.55)) * (int(bw_.get("rows", 3)) - 1) + 0.45
        ok_ = 0.0
        for q in np.arange(0.3, dep + 0.01, 0.5):               # clear of buildings (the Grandstand) along its depth
            x, y, *_ = self.pos(j, col, far_ + q)
            if not self.free(x, y, 0.3):
                break
            ok_ = q
        dep = min(dep, ok_ + 0.2)
        if dep < 1.3:
            self.sup[key] = None
            return None
        z_ref = self.pos(j, col, max(strip - 0.3, 0.0))[2]     # the pit lane at its outer edge (on the road plane)
        top = z_ref + float(cf.get("top_m", 0.0))
        u_ = float(np.clip(u if u is not None else far_ + 1.5, far_ + 0.45, far_ + dep - 0.45))
        # clear_m / test_back (0.29, review-v0.28.0 finding 3): the step was raised until the first person asked for
        # cleared the wall by 0.00 m, so everyone deeper on it stayed 0.01-0.03 m hidden (22 of 172 seen at 30-69 L).
        # test_back: raise for someone at the step's back; clear_m: by this much (heads and shoulders). 0 / false = as 0.28.
        need_ = float(cf.get("clear_m", 0.0))
        if cf.get("test_back", False):
            u_ = far_ + dep - 0.45
        if bw_ and self.sight_on:
            # behind_wall: raised (0.05 m at a time) until a rider sees the back row from chest_m above its feet up, over
            # the wall at its drawn height (level top: no edge_scale / edge_add_m, which allow for a wandering top)
            u_ = far_ + dep - 0.45
            chest_ = float(bw_.get("chest_m", 1.25))
            wu_ = bw_.get("waist_up") or {}
            if wu_.get("enabled", False) and os.environ.get("CROWD_SF_WAIST", "1") != "0":
                # waist_up (0.34, the 0.33.0 lap's "30-69 L: 100 heads in the film, none seen from the saddle"): raised
                # until the back row shows from show_from_m above its feet (the waist), as the film does
                chest_ = float(wu_.get("show_from_m", chest_))
                self.dbg["sf_step_waist_up"] = self.dbg.get("sf_step_waist_up", 0) + 1
            for k_ in range(int(round(float(cf.get("raise_max_m", 0.3)) / 0.05)) + 1):
                if self.sight_margin(j, col, u_, top + 0.05 * k_, head=chest_, strict=False,
                                     true_edges=float(bw_.get("edge_add_m", 0.05))) >= 0.0:
                    if k_:
                        self.dbg["sf_step_raised"] = self.dbg.get("sf_step_raised", 0) + 1
                    top += 0.05 * k_
                    break
            else:
                self.dbg["sf_step_hidden"] = self.dbg.get("sf_step_hidden", 0) + 1
            self.dbg["sf_step_behind_wall"] = self.dbg.get("sf_step_behind_wall", 0) + 1
        elif self.sight_on:
            for k_ in range(int(round(float(cf.get("raise_max_m", 0.3)) / 0.1)) + 1):
                if self.sight_margin(j, col, u_, top + 0.1 * k_, strict=False) >= need_:
                    if k_:
                        self.dbg["sf_step_raised"] = self.dbg.get("sf_step_raised", 0) + 1
                    top += 0.1 * k_
                    break
            else:
                self.dbg["sf_step_hidden"] = self.dbg.get("sf_step_hidden", 0) + 1
        # never under the drawn ground along its depth
        zg_ = max(self.pos(j, col, far_ + q)[2] for q in np.arange(0.0, dep + 0.01, 0.5))
        top = max(top, zg_ + 0.05)
        self.sup[key] = (float(far_), float(dep), float(top), "step")
        self.sup_info[key] = (0.0, round(top - z_ref, 2))
        return self.sup[key]

    def _sf_where(self, j, col, mu_, setback, depth):
        """where() on the start/finish step (film.busy.start_finish.step): (metres beyond the road edge, lift, (j, col))."""
        u = mu_ + setback + float(self.rng.uniform(0.0, max(depth, 0.0) + 0.6))
        got = self.sf_step(j, col, u)
        if got is None:                                         # no room for the step: as before it (on the ground)
            return u, 0.0
        far_, dep_, top, _ = got
        u = float(np.clip(u, far_ + 0.45, far_ + dep_ - 0.45))
        bw_ = self.sf_behind_wall(j)
        if bw_:
            # in rows behind the wall, shoulder to shoulder (SEEN 2023 14.06 s: two to three rows, the front one at the wall)
            n_ = max(int(bw_.get("rows", 3)), 1)
            k_ = int(self.rng.integers(n_))
            u = far_ + float(bw_.get("first_row_m", 0.35)) + float(bw_.get("row_pitch_m", 0.55)) * k_ \
                + float(self.rng.uniform(-0.08, 0.08))
        self.dbg["sf_step_people"] = self.dbg.get("sf_step_people", 0) + 1
        return u, top - self.pos(j, col, u)[2], (int(j), int(col))

    def pit_min_u(self, j, col):
        """film.busy.pit_rows: metres beyond the road edge before which nobody stands at station j on side col: past the
        pit lane and its apron (the pit strip's width plus apron_m) in the pit rows on the pit side; 0 elsewhere. None
        where the pit rows stay closed to the crowd (as 0.24.0: nobody in the pit rows, either side)."""
        if not self.sc.pit_rows[j]:
            return 0.0
        pr = self.busy_cfg().get("pit_rows") or {}
        if not pr.get("enabled", False):
            return None
        if col != getattr(self.sc, "pit_side", 0):
            return 0.0
        w_ = float(getattr(self.sc, "pit_width", 14.0))
        ps_ = getattr(self.sc, "pit_shift", None)
        if self.sf_on() and ps_ is not None and len(ps_) == self.d.n and float(ps_[j]) > 0:
            # film.busy.start_finish: the strip as drawn here (narrower where the exit lane tapers into the road, from
            # +50 m: the Grandstand wall's crowd, film 2023 13.9-15.0 s, stands right behind the wall past the lane)
            w_ = float(ps_[j])
        return w_ + float(pr.get("apron_m", 1.5))

    # .............................................................. seen from the saddle (review-v0.24.0 item 3)
    @property
    def sight_on(self):
        return bool(((self.c.get("edges") or {}).get("sight") or {}).get("enabled", False)) \
            and os.environ.get("CROWD_SIGHT", "1") != "0"

    def sight_margin(self, j, col, u, zf, head=None, strict=True, true_edges=None):
        """How far (m) the head of someone with their feet at height zf, u metres beyond the road edge at station j on
        side col, clears what stands between them and a rider (crowds.yaml edges.sight): the eye eye_m above the road
        edge, eye_across times the half-width in from it (the road's middle), look_along_m back along the road; the
        line to the point head_m above the feet must pass over every edge drawn in front of them (the top of each edge
        group's near and far face) and over the drawn ground between. Negative: hidden. Review-v0.24.0 finding 2: at the
        Gooseneck the ground falls up to 3 m behind a 1 m wall, and the old test (an edge over see_over_m) passed it."""
        s = (self.c.get("edges") or {}).get("sight") or {}
        sc = self.sc
        if head is None and getattr(self, "_seat", False):
            head = 0.95 if strict else 1.2                  # film.busy.seated: a seated head and shoulders
        if head is None:
            head = float(s.get("head_m", 1.35)) if strict else float(s.get("seen_head_m", 1.6))
        ue = -float(sc.half[j]) * float(s.get("eye_across", 1.0))
        ze = self.pos(j, col, ue)[2] + float(s.get("eye_m", 1.1))
        L = float(s.get("look_along_m", 20.0))
        zp = float(zf) + head
        dp = math.hypot(L, u - ue)
        us, hs = [], []
        for g in self.d.edges_at(j, col):
            if g[1] > u - 0.05:                     # at or behind them (the bank they stand on, the hedge behind)
                break
            for uk in (g[0], g[1]):
                us.append(float(uk))
                if true_edges is not None:          # a level-topped edge drawn at its logged height (+ true_edges m)
                    hs.append(float(g[2]) + float(true_edges))
                else:
                    hs.append(float(g[2]) * float(s.get("edge_scale", 1.0)) + float(s.get("edge_add_m", 0.0)))
        step = float(s.get("ground_step_m", 1.0))
        for uk in np.arange(0.5, u - 0.5, step):    # the drawn ground itself (a crest, the lip of a falling field)
            us.append(float(uk))
            hs.append(0.0)
        if not us:
            return 1e9
        us_, hs_ = np.array(us), np.array(hs)
        side = 1.0 if col == 0 else -1.0
        o = side * (sc.half[j] + us_)
        zg = self.d.surface(sc.pe[j] + sc.le[j] * o, sc.pn[j] + sc.ln[j] * o)
        ray = ze + (zp - ze) * np.hypot(L, us_ - ue) / dp
        return float(np.min(ray - (np.asarray(zg, float) + hs_))) - (float(s.get("min_clear_m", 0.0)) if strict else 0.0)

    def sight_fallback(self):
        """crowds.yaml edges.sight.film_fallback ({} when off or CROWD_SIGHT_FALLBACK=0)."""
        fb_ = ((self.c.get("edges") or {}).get("sight") or {}).get("film_fallback") or {}
        return fb_ if fb_.get("enabled", False) and os.environ.get("CROWD_SIGHT_FALLBACK", "1") != "0" else {}

    def _where_sight(self, j, col, beyond, far, room, tall, mode, allow_hidden):
        """where() with edges.sight: placed where the drawn ground puts them if a rider sees their head there; else, for
        people the films show, the nearest spot nearer the edge from which the head shows (the top of a falling field
        or garden, just behind the wall: SEEN at the Gooseneck, 2023 858.5 s, people at road level behind the rail),
        else a support behind the edge as lift_mode support does, else hidden (HIDDEN; nobody drawn). Marshals at their
        post (allow_hidden) stand where they are. ESTIMATED: the eye, the head height, the spot."""
        e = self.c.get("edges") or {}
        s = e.get("sight") or {}
        z_here = self.pos(j, col, beyond)[2]
        seen = self._seen is not None and self._seen[0]
        if self.sight_margin(j, col, beyond, z_here, strict=False) >= 0.0:      # their head shows: as placed
            return beyond, 0.0
        if allow_hidden:
            return beyond, 0.0
        self.dbg["sight_hidden_tries"] = self.dbg.get("sight_hidden_tries", 0) + 1
        if seen and s.get("step_forward", True):
            lo = max(far + float(s.get("behind_edge_m", 0.45)), float(e.get("min_from_road_m", 1.5)))
            for b_ in np.arange(beyond - 0.5, lo - 0.01, -0.5).tolist() + [lo]:
                if b_ < lo - 1e-6 or b_ >= beyond:
                    continue
                if self.sight_margin(j, col, b_, self.pos(j, col, b_)[2]) >= 0.0:
                    self.dbg["sight_stepped_forward"] = self.dbg.get("sight_stepped_forward", 0) + 1
                    return float(b_), 0.0
        if seen and mode == "support" and s.get("support", True):
            z_edge = self.pos(j, col, far)[2]
            got_ = self.support_at(j, col, far, room, tall, z_edge)
            if got_ is not None:
                far_, dep_, ztop, sty_ = got_
                b_ = float(np.clip(beyond, far_ + 0.45, far_ + dep_ - 0.45))
                if (int(j), int(col)) in self.__dict__.get("_wall_top_keys", ()):
                    # edges.support.wall_top: on the wall's top, where the film shows them (SEEN); the sight test's
                    # scaled edge (edge_scale, edge_add_m) would hide anyone level with the wall they sit on
                    self.dbg["support_people"] = self.dbg.get("support_people", 0) + 1
                    return float(far_ + 0.45), ztop - self.pos(j, col, float(far_ + 0.45))[2], (j, col)
                if self.sight_margin(j, col, b_, ztop) < 0.0:
                    # raise the support (never past its kind's max_m above the edge's foot) to the lowest top from
                    # which a rider sees them: a wall drawn taller than its logged height, or a rider below them
                    mx_ = float(((e.get("support") or {}).get("max_m") or {}).get(sty_, 1.6))
                    for zt_ in np.arange(ztop + 0.1, z_edge + mx_ + 0.001, 0.1):
                        if self.sight_margin(j, col, b_, float(zt_)) >= 0.0:
                            ztop = float(zt_)
                            self.sup[(int(j), int(col))] = (far_, dep_, ztop, sty_)
                            self.sup_info[(int(j), int(col))] = (round(float(tall), 2), round(ztop - z_edge, 2))
                            self.dbg["sight_support_raised"] = self.dbg.get("sight_support_raised", 0) + 1
                            break
                if self.sight_margin(j, col, b_, ztop) >= 0.0:
                    self.dbg["support_people"] = self.dbg.get("support_people", 0) + 1
                    return b_, ztop - self.pos(j, col, b_)[2], (j, col)
                fb_ = self.sight_fallback()
                if fb_:
                    # edges.sight.film_fallback (review-v0.26.0 finding 1: 24 film stretches, 184 heads, none seen): the
                    # films show these people, so their support may rise past its kind's max_m, up to the fallback's,
                    # until a rider sees their heads (not the shoulders' 0.45 m margin). Brandish inside, 57,830 R: the
                    # 2025 film's 30+ on the bank top under the trees, behind a hedge on a bank, the field falling
                    # 2-3 m behind it
                    fmx_ = float((fb_.get("max_m") or {}).get(sty_, mx_))
                    for zt_ in np.arange(ztop, z_edge + fmx_ + 0.001, 0.1):
                        if self.sight_margin(j, col, b_, float(zt_), strict=False) >= 0.0:
                            ztop = float(zt_)
                            self.sup[(int(j), int(col))] = (far_, dep_, ztop, sty_)
                            self.sup_info[(int(j), int(col))] = (round(float(tall), 2), round(ztop - z_edge, 2))
                            self.dbg["sight_fallback_support"] = self.dbg.get("sight_fallback_support", 0) + 1
                            return b_, ztop - self.pos(j, col, b_)[2], (j, col)
        if seen and self.sight_fallback() and s.get("step_forward", True):
            # edges.sight.film_fallback, no support: nearer the edge, to the first spot a rider sees their head from
            lo = max(far + float(s.get("behind_edge_m", 0.45)), float(e.get("min_from_road_m", 1.5)))
            for b_ in np.arange(beyond, lo - 0.01, -0.5).tolist() + [lo]:
                if b_ >= lo - 1e-6 and self.sight_margin(j, col, b_, self.pos(j, col, b_)[2], strict=False) >= 0.0:
                    self.dbg["sight_fallback_forward"] = self.dbg.get("sight_fallback_forward", 0) + 1
                    return float(b_), 0.0
        self.dbg["hidden_behind_edge"] = self.dbg.get("hidden_behind_edge", 0) + 1
        if seen:
            self.dbg["hidden_film_seen"] = self.dbg.get("hidden_film_seen", 0) + 1
        return HIDDEN

    SUPPORT_STYLE = {"hedge_top": "bank", "bank": "bank", "field": "bank", "hillside": "bank", "car_park": "bank",
                     "campsite": "bank", "perch": "staging", "pub": "staging", "pavement": "staging", "seats": "staging"}

    # by the film's place where the survey names one (data/raceday_survey.csv), else by the spot's kind
    PLACE_STYLE = {"bank_top": "bank", "verge": "bank", "field": "bank", "hillside": "bank", "behind_barrier": "bank",
                   "wall": "staging", "garden": "staging", "building": "staging", "pavement": "staging",
                   "junction": "staging", "grandstand": "staging"}

    def support_at(self, j, col, far, room, tall, z_edge, style=None):
        """lift_mode support (crowds.yaml edges.support; 14 Dec, after 0.20.0 hid 752 film-seen people behind tall
        edges): what film-seen people behind an edge they cannot see over stand on, at station j and side col, made
        once per station and side and drawn by draw_supports. Real TT crowds stand on banks, field rises, wall tops,
        benches, trailers and steps behind the hedges and walls. Its top is `show_above_m` below the edge's top, so
        heads and shoulders show over it as the films show them; its style follows the film's place (bank top, field,
        verge, hillside: the drawn ground raised as an earth bank; wall, garden, building, pavement: timber staging,
        a step or trailer bed). None where no support fits (taller than max_m, no room behind the edge, a building in
        the way): those people stay hidden. SEEN: that people stand there (station, side, density, place).
        ESTIMATED: the support itself, its height, depth and kind."""
        key = (int(j), int(col))
        if key in self.sup:
            return self.sup[key]
        e = self.c.get("edges") or {}
        sp = e.get("support") or {}
        stg_ = sp.get("staging") or {}
        if style is None and self._seen is not None:
            if stg_.get("enabled", False):
                # timber only where the film's place is one (14 Dec, review-v0.22.0 item 2c: 56-98 m decks in the
                # country at Crosby and Sulby, where the films show grass verges and hedges): the place of the film
                # row, or of the film cell here (the published spots pass none); an earth bank everywhere else
                pl_ = self._seen[2] or getattr(self, "_place_j", None) or ""
                style = "staging" if pl_ in set(stg_.get("places", [])) else "bank"
            else:
                style = self.PLACE_STYLE.get(self._seen[2] or "") or self.SUPPORT_STYLE.get(self._seen[1], "bank")
        style = style or "bank"
        # the edge's height over a few metres either way (a hedge's top wanders): the support's top runs level-ish
        talls = [float(tall)]
        for k in range(int(j) - 3, int(j) + 4):
            if k != j and 0 <= k < self.d.n:
                g_ = self.d.behind_edge(k, col, 1.5)
                if g_ is not None and g_[3] is None:
                    talls.append(float(g_[2]))
        need = float(np.median(talls)) - float(e.get("show_above_m", 1.15))
        got = None
        mx_ = float((sp.get("max_m") or {}).get(style, 1.6))
        on_top = bool(self.wall_top) and self._seen is not None and self._seen[0] and need > mx_ and \
            ("LR"[int(col)], int(self.sc.st[int(j)] // 10)) in self.wall_top
        if on_top:            # edges.support.wall_top: a wall too tall for a support; on its top, as the film shows them
            style = str(self.wall_top_cfg.get("style", style))
            need = float(np.median(talls)) - float(self.wall_top_cfg.get("below_top_m", 0.05))
            mx_ = max(mx_, need + 0.01)
            self.dbg["wall_top_supports"] = self.dbg.get("wall_top_supports", 0) + 1
            self.__dict__.setdefault("_wall_top_keys", set()).add(key)
        if self._seen is not None and self._seen[0]:          # edges.sight.film_fallback: film-seen people
            mx_ = max(mx_, float((self.sight_fallback().get("max_m") or {}).get(style, mx_)))
        if not self.sup_skip[j] and need <= mx_:
            dep = min(float(sp.get("depth_m", 3.0)), float(room) - 0.3)
            # clear of buildings and side roads along its depth (sampled every 0.5 m); cut short at the first clash
            ok_ = 0.0
            for q in np.arange(0.3, dep + 0.01, 0.5):
                x, y, *_ = self.pos(j, col, far + q)
                if not self.free(x, y, 0.3):
                    break
                ok_ = q
            dep = min(dep, ok_)
            if dep >= float(sp.get("min_depth_m", 1.3)):
                got = (float(far) + 0.08, float(dep), float(z_edge) + max(need, 0.25), style)
                self.sup_info[key] = (round(float(tall), 2), round(max(need, 0.25), 2))
        self.sup[key] = got
        return got

    def support_try(self, j, col, style):
        """A support at station j on side col where nobody was placed (to join the supports of a run or round off its
        ends): as support_at, from the edge drawn there. None where there is no edge or no room."""
        if not 0 <= j < self.d.n:
            return None
        if self.sc.pit_rows[j]:
            # the start/finish step runs on between the people on it (film.busy.start_finish.step); nothing else here
            g = self.sf_step(j, col) if style == "step" else None
            return g if (g is not None and g[3] == style) else None
        if (int(j), int(col)) in self.sup:
            g = self.sup[(int(j), int(col))]
            return g if (g is not None and g[3] == style) else None
        got = self.d.behind_edge(j, col, 1.5)
        if got is None or got[3] is not None:
            self.sup[(int(j), int(col))] = None
            return None
        far, room, tall = got[0], got[1], got[2]
        return self.support_at(j, col, far, room, tall, self.pos(j, col, far)[2], style)

    def draw_supports(self):
        """Draw the supports support_at made (only those somebody stands on), run by run along each side: an earth bank
        (kind Spectators) or timber staging (`fence` deck and skirts). Behind an edge taller than see_over_m, so no car
        reaches them: drawn, not solid (the edge in front is). Returns {style: metres}.
        14 Dec (review-v0.22.0 item 2c, 2d; crowds.yaml edges.support): staging runs longer than staging.max_run_m keep
        timber only along the stretch of that length with the most people on it, the rest is an earth bank at the same
        top; bank runs taper to the ground over bank_form.taper_m past each end (where the ground there is free) instead
        of a vertical cut, and with bank_form.grass every face is `grass_verge` (was a `bank` earth back slope and ends):
        they read as Manx earth banks, not plinths. ESTIMATED: the form."""
        d, sc, P = self.d, self.sc, self.d.P
        used = set(self.sup_of.values())
        self.sup_drawn = set()
        made = {}
        tris0 = 0
        sp = (self.c.get("edges") or {}).get("support") or {}
        stg = sp.get("staging") or {}
        bf = sp.get("bank_form") or {}
        bf_on = bool(bf.get("enabled", False))
        for col in (0, 1):
            side = 1.0 if col == 0 else -1.0
            js = sorted(j for (j, c_) in used if c_ == col)
            if not js:
                continue
            gap = max(1, int(round(float(sp.get("join_m", 12.0)) / d.step)))
            pad = max(1, int(round(float(sp.get("pad_m", 1.5)) / d.step)))
            # runs of stations with a support of one style: gaps up to join_m between people are filled where a
            # support fits there too (one bank or staging along the stretch, not a mound under each person), and each
            # run goes on pad_m past its last person
            runs, cur = [], [int(js[0])]
            for j in js[1:]:
                j = int(j)
                st_ = self.sup[(j, col)][3]
                if st_ == self.sup[(cur[-1], col)][3] and j - cur[-1] <= gap:
                    fill = [k for k in range(cur[-1] + 1, j)]
                    if all(self.support_try(k, col, st_) is not None for k in fill):
                        cur.extend(fill + [j])
                        continue
                runs.append(cur)
                cur = [j]
            runs.append(cur)
            pieces = []
            for run in runs:
                st_ = self.sup[(run[0], col)][3]
                for k in range(1, pad + 1):
                    if self.support_try(run[0] - 1, col, st_) is None:
                        break
                    run.insert(0, run[0] - 1)
                for k in range(1, pad + 1):
                    if self.support_try(run[-1] + 1, col, st_) is None:
                        break
                    run.append(run[-1] + 1)
                mx_ = int(float(stg.get("max_run_m", 0.0)) / d.step) if stg.get("enabled", False) else 0
                min_p = int(stg.get("min_people", 0)) if stg.get("enabled", False) else 0
                if st_ == "staging" and min_p > 0:
                    # edges.support.staging.min_people (review-v0.28.0 finding 6): timber staging only under three or more;
                    # fewer stand on an earth bank at the same top (the films show one or two on a bank, garden or field
                    # edge, not on a brown box)
                    on_run = sum(1 for v in self.sup_of.values() if v[1] == col and v[0] in set(run))
                    if on_run < min_p:
                        for k in run:
                            g_ = self.sup[(k, col)]
                            if g_ is not None:
                                self.sup[(k, col)] = (g_[0], g_[1], g_[2], "bank")
                        st_ = "bank"
                        self.dbg["staging_few_to_bank"] = self.dbg.get("staging_few_to_bank", 0) + 1
                if st_ == "staging" and mx_ > 0 and len(run) > mx_:
                    # timber along the busiest max_run_m only; the rest an earth bank at the same top
                    on_k = np.array([sum(1 for v in self.sup_of.values() if v == (k, col)) for k in run])
                    best = int(np.argmax(np.convolve(on_k, np.ones(mx_), mode="valid")))
                    for q, k in enumerate(run):
                        if not best <= q < best + mx_:
                            g_ = self.sup[(k, col)]
                            self.sup[(k, col)] = (g_[0], g_[1], g_[2], "bank")
                    self.dbg["staging_to_bank_m"] = self.dbg.get("staging_to_bank_m", 0) + (len(run) - mx_) * d.step
                    if best > 0:
                        pieces.append(run[:best])
                    pieces.append(run[best:best + mx_])
                    if best + mx_ < len(run):
                        pieces.append(run[best + mx_:])
                else:
                    pieces.append(run)
            for ks in pieces:
                ks = list(ks)
                self.sup_drawn.update((k, col) for k in ks)
                style = self.sup[(ks[0], col)][3]
                fr = np.array([self.sup[(k, col)][0] for k in ks])
                dp = np.array([self.sup[(k, col)][1] for k in ks])
                zt = np.array([self.sup[(k, col)][2] for k in ks])
                al = np.zeros(len(ks))
                fz = np.ones(len(ks))                       # share of the top's height above the ground kept (taper)
                if len(ks) == 1:
                    ks, fr, dp, zt, al, fz = ks * 2, np.r_[fr, fr], np.r_[dp, dp], np.r_[zt, zt], np.array([-0.75, 0.75]), np.ones(2)
                else:
                    al[0], al[-1] = -d.step / 2, d.step / 2
                taper = float(bf.get("taper_m", 2.0)) if (bf_on and style == "bank") else 0.0
                if taper > 0:
                    # past each end: the top eases down to the ground (smoothstep), sampled every half taper; stops at the
                    # first sample whose back is not free (a building, a side road)
                    nseg = max(1, int(bf.get("taper_steps", 2)))
                    head, tail = [], []
                    for end, sgn in ((0, -1.0), (len(ks) - 1, 1.0)):
                        got_ = []
                        for q in range(1, nseg + 1):
                            u = q / nseg
                            a_ = al[end] + sgn * taper * u
                            xb, yb, *_ = self.pos(ks[end], col, fr[end] + dp[end], a_)
                            if not self.free(xb, yb, 0.3):
                                break
                            got_.append((ks[end], fr[end], dp[end], zt[end], a_, 1.0 - u * u * (3 - 2 * u)))
                        (head if end == 0 else tail).extend(got_)
                    head = head[::-1]
                    if head or tail:
                        self.dbg["bank_ends_tapered"] = self.dbg.get("bank_ends_tapered", 0) + (1 if head else 0) + (1 if tail else 0)
                        ks = [h_[0] for h_ in head] + list(ks) + [t_[0] for t_ in tail]
                        fr = np.r_[[h_[1] for h_ in head], fr, [t_[1] for t_ in tail]]
                        dp = np.r_[[h_[2] for h_ in head], dp, [t_[2] for t_ in tail]]
                        zt = np.r_[[h_[3] for h_ in head], zt, [t_[3] for t_ in tail]]
                        al = np.r_[[h_[4] for h_ in head], al, [t_[4] for t_ in tail]]
                        fz = np.r_[[h_[5] for h_ in head], fz, [t_[5] for t_ in tail]]
                pts = lambda off: [self.pos(k, col, o_, a_)[:3] for k, o_, a_ in zip(ks, off, al)]
                A = pts(fr)                                  # front foot, against the back of the edge
                B = pts(fr + dp)                             # back of the top
                zA = np.array([p_[2] for p_ in A])
                zB = np.array([p_[2] for p_ in B])
                # the top's front and back edges: level at zt along the people, eased to the ground over the taper
                # (a hair under it at the tip, so no sliver shows)
                zt1 = np.where(fz < 1.0, zA - 0.05 + (zt - zA + 0.05) * fz, zt)
                zt2 = np.where(fz < 1.0, zB - 0.05 + (zt - zB + 0.05) * fz, zt)
                xm, ym = A[len(A) // 2][0], A[len(A) // 2][1]
                su = np.r_[0.0, np.cumsum([math.hypot(A[i + 1][0] - A[i][0], A[i + 1][1] - A[i][1]) for i in range(len(A) - 1)])]
                L = float(su[-1])
                if style == "bank":
                    back = np.maximum(zt2 - zB, 0.05) * 1.2 + 0.3
                    C = pts(fr + dp + back)
                    zC = np.array([p_[2] for p_ in C]) - 0.15
                    top_m = d.lay.mesh("Spectators", "grass_verge", xm, ym)
                    face_m = top_m if (bf_on and bf.get("grass", True)) else d.lay.mesh("Spectators", "bank", xm, ym)
                    rows_ = [([(a[0], a[1], z_ - 0.15) for a, z_ in zip(A, zA)], face_m),
                             ([(a[0], a[1], z_) for a, z_ in zip(A, zt1)], top_m),
                             ([(b[0], b[1], z_) for b, z_ in zip(B, zt2)], face_m),
                             ([(c[0], c[1], z_) for c, z_ in zip(C, zC)], None)]
                else:
                    # timber staging; the start/finish step (film.busy.start_finish.step) in its own look, concrete
                    deck = d.lay.mesh("Spectators", str(self.sf_step_cfg().get("look", "bld_concrete")) if style == "step"
                                      else "fence", xm, ym)
                    open_ = style == "staging" and bool((stg.get("open") or {}).get("enabled", False))
                    if open_:
                        # edges.support.staging.open (0.30.0, review-v0.28.0 finding 6 / plan 5: "give timber staging
                        # planks and a rail, not a solid block"): a plank deck `deck_m` thick on legs, with a hand rail
                        # along its back; the ground shows under it. ESTIMATED: every size (scaffold-board staging).
                        th_ = float(stg["open"].get("deck_m", 0.12))
                        rows_ = [([(a[0], a[1], z_ - th_) for a, z_ in zip(A, zt)], deck),
                                 ([(a[0], a[1], z_) for a, z_ in zip(A, zt)], deck),
                                 ([(b[0], b[1], z_) for b, z_ in zip(B, zt)], deck),
                                 ([(b[0], b[1], z_ - th_) for b, z_ in zip(B, zt)], None)]
                        n_fr = self.staging_frame(deck, A, B, zA, zB, zt, su, th_, stg["open"], P)
                        tris0 += n_fr
                        self.dbg["staging_frame_tris"] = self.dbg.get("staging_frame_tris", 0) + n_fr
                    else:
                        rows_ = [([(a[0], a[1], z_ - 0.1) for a, z_ in zip(A, zA)], deck),
                                 ([(a[0], a[1], z_) for a, z_ in zip(A, zt)], deck),
                                 ([(b[0], b[1], z_) for b, z_ in zip(B, zt)], deck),
                                 ([(b[0], b[1], z_ - 0.1) for b, z_ in zip(B, zB)], None)]
                vv = [0.0]
                for r0, r1 in zip(rows_[:-1], rows_[1:]):
                    vv.append(vv[-1] + float(np.mean([math.dist(p0, p1) for p0, p1 in zip(r0[0], r1[0])])))
                face_n = np.array([-side * sc.le[ks[len(ks) // 2]], -side * sc.ln[ks[len(ks) // 2]], 0.0])
                for b_ in range(3):
                    r0, m_ = rows_[b_]
                    r1 = rows_[b_ + 1][0]
                    nn = np.array([0, 0, 1.0]) if b_ == 1 else (face_n if b_ == 0 else -face_n)
                    for i in range(len(ks) - 1):
                        m_.face([P(*r0[i]), P(*r0[i + 1]), P(*r1[i + 1]), P(*r1[i])],
                                nn + np.array([0, 0, 0.3]), uv=[(su[i], vv[b_]), (su[i + 1], vv[b_]), (su[i + 1], vv[b_ + 1]), (su[i], vv[b_ + 1])])
                        tris0 += 2
                # closed ends: the cross-section as a fan, facing out along the road (after a taper only a sliver)
                for i, sgn in ((0, -1.0), (len(ks) - 1, 1.0)):
                    tt = np.array([sc.te[ks[i]], sc.tn[ks[i]], 0.0]) * sgn
                    ring = [rows_[0][0][i], rows_[1][0][i], rows_[2][0][i], rows_[3][0][i]]
                    (face_m if style == "bank" else deck).face([P(*q) for q in ring], tt)
                    tris0 += 2
                made[style] = made.get(style, 0.0) + max(L, 1.5)
                core = [k for k, f_ in zip(ks, fz) if f_ >= 1.0]
                on_ = sum(1 for v in self.sup_of.values() if v[1] == col and v[0] in set(core))
                inf = [self.sup_info.get((k, col)) for k in core if self.sup_info.get((k, col))]
                self.sup_rows.append((round(float(sc.st[ks[0]]), 1), round(float(sc.st[ks[-1]]), 1), "LR"[col], style,
                                      round(max(L, 1.5), 1), on_, max((i_[0] for i_ in inf), default=""),
                                      round(float(np.mean([i_[1] for i_ in inf])), 2) if inf else "",
                                      round(float(np.mean(dp)), 2), "ESTIMATED support for film-seen people (SEEN)"))
                self.sup_runs = getattr(self, "sup_runs", 0) + 1
        # people on timber turned to bank keep their place and height; their float-check label follows the support
        for k_, on in self.sup_of.items():
            g_ = self.sup.get(on)
            if g_ is not None and self.feet[k_][4] != "support_" + g_[3]:
                f_ = self.feet[k_]
                self.feet[k_] = (f_[0], f_[1], f_[2], f_[3], "support_" + g_[3], f_[5])
        self.dbg["support_tris"] = tris0
        return {k_: int(round(v)) for k_, v in made.items()}

    @staticmethod
    def staging_frame(m, A, B, zA, zB, zt, su, th, cfg, P):
        """Legs under an open staging deck (front and back edge, every leg_every_m) and a hand rail along its back (posts,
        a top and a mid rail), all in the deck's mesh (no new object). A, B: the deck's front and back edge points along
        the run, zA, zB the ground there, zt the deck top, su the run's arc lengths. Returns the triangles drawn.
        ESTIMATED: sizes (legs 0.09 m square, rail 1.0 m high; scaffold-board staging)."""
        A, B = np.asarray(A, float)[:, :2], np.asarray(B, float)[:, :2]
        su = np.asarray(su, float)
        L = float(su[-1])
        every = float(cfg.get("leg_every_m", 2.0))
        lw, rw = float(cfg.get("leg_m", 0.09)) / 2, float(cfg.get("rail_m", 0.06)) / 2
        rh = float(cfg.get("rail_h_m", 1.0))
        n = max(1, int(round(L / every)))
        at = np.linspace(0.0, L, n + 1) if L > 0.3 else np.array([0.0])
        tris = 0

        def ip(E, s):
            return np.array([np.interp(s, su, E[:, 0]), np.interp(s, su, E[:, 1])])

        def post(p, z0, z1, h):
            nonlocal tris
            cs = [p + np.array(o_) * h for o_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for k in range(4):
                a, b = cs[k], cs[(k + 1) % 4]
                nn = (a + b) / 2 - p
                m.face([P(*a, z0), P(*b, z0), P(*b, z1), P(*a, z1)], np.array([*nn, 0.0]))
                tris += 2

        def bar(p, q, z, h):
            nonlocal tris
            t_ = q - p
            ln_ = float(np.linalg.norm(t_))
            if ln_ < 0.05:
                return
            nv = np.array([-t_[1], t_[0]]) / ln_ * h
            for (o0, z0), (o1, z1) in (((nv, z + h), (-nv, z + h)), ((-nv, z + h), (-nv, z - h)),
                                       ((-nv, z - h), (nv, z - h)), ((nv, z - h), (nv, z + h))):
                m.face([P(*(p + o0), z0), P(*(q + o0), z0), P(*(q + o1), z1), P(*(p + o1), z1)],
                       np.array([*(o0 + o1), (z0 + z1) / 2 - z]))
                tris += 2

        ztop = np.interp(at, su, zt)
        for s_, zt_ in zip(at, ztop):
            for E, zg in ((A, zA), (B, zB)):
                post(ip(E, s_), float(np.interp(s_, su, zg)) - 0.1, float(zt_) - th, lw)
            post(ip(B, s_), float(zt_), float(zt_) + rh, rw)
        if cfg.get("rail", True):
            for s0, s1, z0_, z1_ in zip(at[:-1], at[1:], ztop[:-1], ztop[1:]):
                zz = (z0_ + z1_) / 2
                for hgt in (rh, rh * 0.5):
                    bar(ip(B, s0), ip(B, s1), float(zz) + hgt, rw)
        return tris

    def edge_line(self, j, col, reach_m=20.0):
        """Far face (metres beyond the road edge) of the nearest real edge drawn within `reach_m` along the road on
        that side, or None: the line of the wall or hedge on either side of an opening."""
        d = self.d
        for k in range(1, int(reach_m / d.step) + 1):
            for jj in (j - k, j + k):
                if 0 <= jj < d.n:
                    gs = d.edges_at(jj, col, hard=True)
                    if gs:
                        return float(gs[0][1])
        return None

    def base(self, j, col):
        """Far face of the first real edge at station j (the nominal boundary where none is drawn): car parks,
        campsites, stands, flags and bunting start from here."""
        if self.behind:
            got = self.d.behind_edge(j, col, 2.0)
            if got is not None:
                return max(got[0], self.d.boundary(j, col))
        return self.d.boundary(j, col)

    def spot_fence(self, run, col, kind):
        """A published viewing spot with nothing drawn between it and the road gets what stands there on race
        days: crowd barriers along the kerb where the crowd is on a pavement (film 2025, bottom of Bray Hill),
        else stakes and red-and-white tape `open_fence_m` off the road (the prohibited-area line; ESTIMATED
        position and kind). The edge map is rebuilt, so the spot's people stand behind it."""
        import street_furniture as sf
        d, sc = self.d, self.sc
        e = self.c.get("edges") or {}
        if not self.behind or not e.get("spot_fence", True):
            return
        run = np.asarray(run)
        run = run[~self.closed[run, col]]                      # no tape where the road is closed to spectators
        if e.get("spot_fence_film", True) and getattr(d, "film_on", False):
            # The films first (0.21.0, docs/crowds.md "Race-day dressing at the spots"): where a race-day film covers
            # the barrier cell, the typed rows of data/raceday_survey.csv (pipeline/dressing.py) draw what stands there
            # (yellow or grey crowd barriers, tape, bales, air fence) or nothing; the rule's line only where no film
            # covers. 23 of the 30 rule panels of 0.20.0 stood where both films show no barrier.
            unseen = np.array([d.film_barrier(int(j), col) is None for j in run], bool)
            self.dbg["spot_fence_film_m"] = self.dbg.get("spot_fence_film_m", 0) + int((~unseen).sum() * d.step)
            run = run[unseen]
        if not len(run):
            return
        bare = np.array([d.behind_edge(int(j), col, 0.0) is None for j in run]) & ~d.block[run, col] & ~sc.pit_rows[run]
        side = 1.0 if col == 0 else -1.0
        every = max(1, int(round(2.0 / d.step)))
        made = False
        for pav in (True, False):
            ss = run[bare & (sc.pav[run, col] == pav)]
            if not len(ss):
                continue
            for s2 in np.split(ss, np.where(np.diff(ss) > 1)[0] + 1):
                if len(s2) * d.step < 4.0:
                    continue
                k = s2[::every]
                o = sc.half[k] + (float(e.get("kerb_barrier_m", 0.35)) if pav else float(e.get("open_fence_m", 3.0)))
                dd = np.c_[sc.pe[k] + side * sc.le[k] * o, sc.pn[k] + side * sc.ln[k] * o]
                ok = np.flatnonzero(np.array([self.free(x, y, 0.3) for x, y in dd]))
                if not len(ok):
                    continue
                for s3 in np.split(ok, np.where(np.diff(ok) > 1)[0] + 1):
                    if len(s3) < 2:
                        continue
                    if pav:
                        sc._panels(d.lay, dd[s3], "barrier_yellow", d.surface, d.P)
                        # logged for tools/furniture_audit.py (yellow items by rule)
                        d.log("kerb_barrier_yellow", int(s2[int(s3[0]) * every] if int(s3[0]) * every < len(s2) else s2[0]), col,
                              "rule (published viewing spot on a pavement)", f"{len(s3) * every * d.step:.0f} m")
                    else:
                        sf.tape_fence(d.lay, dd[s3], d.surface(dd[s3, 0], dd[s3, 1]), d.P)
                        sc.__dict__.setdefault("edge_log", []).append((dd[s3], 1.0, 0.05, "tape", "RaceDay", 0.0))
                    key = "kerb_barrier_m" if pav else "tape_fence_m"
                    self.dbg[key] = self.dbg.get(key, 0) + int(len(s3) * every * d.step)
                    made = True
        if made:
            d.build_edges()

    def edge_check(self):
        """The measure (every build): people nearer the carriageway than the nearest edge drawn at their station,
        and people with no edge at all within reach who stand closer than 4 m to the road."""
        d, sc = self.d, self.sc
        out = {}
        if not self.placed:
            return out
        xy = np.array([(x, y) for x, y, _ in self.placed])
        tags = np.array([t for _, _, t in self.placed])
        i, o, _ = d.surface.station_offset(xy[:, 0], xy[:, 1])
        ed = np.abs(o) - sc.half[i]
        col = np.where(o > 0, 0, 1)
        front = np.zeros(len(ed), bool)
        bare = np.zeros(len(ed), bool)
        opening = np.zeros(len(ed), bool)
        for k in range(len(ed)):
            gs = d.edges_at(i[k], col[k], hard=True)       # padding alone (air fence, blocks) does not count
            if not gs:
                # in an opening (gateway, junction mouth) behind the line of the edge beside it: not bare ground
                line_ = self.edge_line(int(i[k]), int(col[k])) if ed[k] < 4.0 else None
                bare[k] = ed[k] < 4.0 and (line_ is None or line_ > 3.3 or ed[k] < line_ + 0.3)
                opening[k] = ed[k] < 4.0 and not bare[k]
            else:
                # in front of the first edge (standing on a spectator bank counts as behind its front face)
                front[k] = ed[k] < (gs[0][0] if gs[0][3] is not None else gs[0][1] - 0.05)
        self.check_rows = [(round(float(sc.st[i[k]]), 1), "LR"[col[k]], str(tags[k]), round(float(ed[k]), 2),
                            "front" if front[k] else "bare") for k in np.flatnonzero(front | bare)]
        for t in sorted({str(t_) for t_ in tags}):
            m = tags == t
            out[t] = {"people": int(m.sum()), "in_front_of_edge": int((front & m).sum()),
                      "no_edge_within_4m_of_road": int((bare & m).sum()),
                      "in_opening_behind_edge_line": int((opening & m).sum()),
                      "share_pct": round(100.0 * float(((front | bare) & m).sum()) / max(int(m.sum()), 1), 1)}
        return out

    def group_counts(self, idx, per10, size, spread_m, depth_m=(0.0, 0.0)):
        """People per station of idx gathered in groups (config `mountain.groups`): the same expected number as the
        even spread (per10 per 10 m), drawn as groups of size[0]..size[1], one group to each equal share of the run
        (its centre in the middle 70 %), members within about spread_m of the centre along the road, each group
        depth_m[0]..depth_m[1] further back than the front row (members within 1 m of it). Returns {station index:
        [extra depth of each person]}."""
        d, rr = self.d, self.rng
        idx = np.asarray(idx)
        total = int(rr.poisson(per10 * len(idx) * d.step / 10.0))
        if total <= 0 or not len(idx):
            return {}
        lo, hi = int(size[0]), int(size[1])
        sizes = []
        while sum(sizes) < total:
            sizes.append(int(min(rr.integers(lo, hi + 1), total - sum(sizes))))
        g = len(sizes)
        out = {}
        for k, n_ in enumerate(sizes):
            c_ = (k + 0.15 + 0.7 * rr.random()) / g * len(idx)
            dep_ = float(rr.uniform(float(depth_m[0]), float(depth_m[1])))
            for _ in range(n_):
                p_ = int(np.clip(round(c_ + rr.normal(0.0, spread_m / 2.0) / d.step), 0, len(idx) - 1))
                out.setdefault(int(idx[p_]), []).append(max(0.0, dep_ + float(rr.uniform(-1.0, 1.0))))
        self.mstat["groups"] = self.mstat.get("groups", 0) + g
        return out

    def crowd_line(self, idx, col, per10, rows, kind, mix, bare_m=None, seen=False, place=None, groups=None):
        """Spectators along stations idx on one side: rows behind the boundary, density per 10 m. bare_m: where no
        edge is drawn at all, people the film saw stand this far off the road (never under min_from_road_m).
        groups: (size range, spread m) gathers them in groups (config `mountain`) instead of an even spread."""
        d, sc, c = self.d, self.sc, self.c
        pk = (c.get("kinds") or {}).get(kind, {})
        setback = pk.get("setback_m", 1.0)
        row_m = pk.get("row_m", 0.9)
        n0 = self.people
        self._seen = (bool(seen), kind, place)
        gc = self.group_counts(idx, per10, *groups) if groups else None
        fcap = getattr(self, "fcap", None) if seen else None
        vs_ = ((c.get("edges") or {}).get("support") or {}).get("verge_seated") or {}
        vs_on = bool(seen) and bool(vs_.get("enabled", False)) and self.behind
        vs_places = set(vs_.get("places", ["verge"]))
        vs_backs = {str(b_) for b_ in vs_.get("setbacks", ["0", "1", "2"])}
        seat_rows_ = self.seated_rows() if seen else []
        mix0_ = mix
        for j in idx:
            if sc.pit_rows[j] and (not seen or self.pit_min_u(j, col) is None):
                continue
            # film.busy.seated: the film shows them seated on chairs behind the barrier (Braddan, 2023 82.9 s)
            self._seat = bool(seat_rows_) and any(a_ <= float(sc.st[j]) <= b_ and s_ in ("LR"[col], "B")
                                                  for a_, b_, s_ in seat_rows_)
            mix = seated_cells(white=True) if self._seat else mix0_
            # junction mouths: people stand either side of the side road (free() refuses the side road)
            lam = per10 * d.step / 10.0
            seg_ = None
            if fcap is not None and fcap["seg"][j, col] >= 0:
                # film.cap: never more than `rate` times the heads the film shows here (and the stretch's budget below)
                seg_ = (int(fcap["seg"][j, col]), col)
                lam = min(lam, fcap["ratio"] * float(fcap["rate"][j, col]) * d.step / 10.0)
            n = len(gc.get(int(j), [])) if gc is not None else self.rng.poisson(lam)
            pav = bool(sc.pav[j, col])
            pw = float(sc.c.get("pavement_width_m", 1.8))
            fe_ = self.film_cell(j, col) if (vs_on or seen) else None
            self._place_j = (fe_ or {}).get("place") or None
            for q_n in range(n):
                if seg_ is not None and fcap["left"].get(seg_, 0) <= 0:
                    self.dbg["film_cap_dropped"] = self.dbg.get("film_cap_dropped", 0) + 1
                    continue
                p0_ = self.people
                if vs_on and fe_ is not None and fe_.get("den") and fe_.get("place") in vs_places \
                        and str(fe_.get("back", "")) in vs_backs:
                    # seated on the verge in front of the hedge, as the film shows them: no support, no lift
                    b_ = self.verge_seat(j, col)
                    if b_ is not None:
                        x, y, z, t, f = self.pos(j, col, b_, self.rng.uniform(-d.step / 2, d.step / 2))
                        if self.free(x, y, 0.4):
                            tag0, self.tag = self.tag, "verge_seated"
                            self.person(x, y, z, f, t, seated_cells(), scale=(0.9, 1.0), hint="ground_seat")
                            self.tag = tag0
                            if self.people > p0_:
                                self.dbg["verge_seated"] = self.dbg.get("verge_seated", 0) + 1
                                if seg_ is not None:
                                    self._cap_take(seg_)
                            continue
                self._crowd_one(j, col, q_n, gc, rows, setback, row_m, pav, pw, bare_m, mix)
                rt_ = int(self.busy_cfg().get("retries", 0)) if (seen and seg_ is not None) else 0
                if rt_ and self.people == p0_:
                    # film.busy.retries: no room here (a building, a side road, an edge too tall): the same film-seen
                    # person at another station of the same surveyed stretch, up to `retries` tries
                    alt_ = np.flatnonzero(fcap["seg"][:, col] == seg_[0])
                    for _ in range(rt_):
                        if not len(alt_):
                            break
                        j2_ = int(self.rng.choice(alt_))
                        if sc.pit_rows[j2_] and self.pit_min_u(j2_, col) is None:
                            continue
                        self._crowd_one(j2_, col, 0, None, rows, setback, row_m, bool(sc.pav[j2_, col]), pw, bare_m, mix)
                        if self.people > p0_:
                            self.dbg["busy_retry_placed"] = self.dbg.get("busy_retry_placed", 0) + 1
                            break
                if seg_ is not None and self.people > p0_:
                    self._cap_take(seg_)
        self._seen = None
        self._place_j = None
        self._seat = False
        return self.people - n0

    def seated_rows(self):
        """crowds.yaml film.busy.seated (review-v0.26.0 finding 1, plan item 5): stretches where the films show the
        film-seen people seated on chairs behind a barrier or low wall: [(from, to, side)], [] when off. There they are
        drawn from the seated cells, and the sight test (edges.sight) asks whether a rider sees a seated head (1.2 m over
        the feet; shoulders 0.95 m), so a support raises them only as far as a seated head needs. SEEN: seated, where.
        ESTIMATED: the head heights."""
        cf = self.busy_cfg().get("seated") or {}
        if not cf.get("enabled", False) or os.environ.get("CROWD_SEATED", "1") == "0":
            return []
        return [(float(r["from_m"]), float(r["to_m"]), str(r.get("side", "B"))) for r in cf.get("rows") or []
                if r.get("enabled", True)]

    def _cap_take(self, seg_):
        """film.cap: one film-seen person placed on stretch seg_. With film.cap.count_visible (review-v0.24.0 item 3) only
        a person whose head a rider sees (edges.sight) uses up the stretch's budget; all are counted in `placed`."""
        fcap = self.fcap
        fcap["placed"][seg_] = fcap["placed"].get(seg_, 0) + 1
        vis_ = bool(self.vis) and self.vis[-1][0] >= 0.0
        if vis_:
            fcap["visible"][seg_] = fcap["visible"].get(seg_, 0) + 1
        if vis_ or not fcap.get("count_visible", False):
            fcap["left"][seg_] -= 1

    def _crowd_one(self, j, col, q_n, gc, rows, setback, row_m, pav, pw, bare_m, mix):
        """One spectator of crowd_line at station j, side col (as before 14 Dec, split out for film.cap)."""
        d, c = self.d, self.c
        extra_ = gc[int(j)][q_n] if gc is not None else 0.0
        r = min(int(self.rng.exponential(rows / 2.2)), rows - 1)
        along = self.rng.uniform(-d.step / 2, d.step / 2)
        # behind the wall or hedge, nearer rows first if the spot is taken by a building; on a
        # pavement (closed road, crowd barriers at the kerb) people stand on the pavement itself
        if self.behind:
            # behind the edge drawn at this station, the deeper rows first; nobody where there is none
            tries = [self.where(j, col, setback, k * row_m + self.rng.uniform(0.0, 0.35) + extra_) for k in range(r, -1, -1)]
            if extra_ > 0:          # a group set back up the bank: if there is no room there, the front rows
                tries += [self.where(j, col, setback, k * row_m + self.rng.uniform(0.0, 0.35)) for k in range(r, -1, -1)]
            hidden = any(v is HIDDEN for v in tries)
            tries = [v for v in tries if v is not None and v is not HIDDEN]
            mu_ = self.pit_min_u(j, col) if self.sc.pit_rows[j] else 0.0
            if not tries and bare_m is not None and not hidden:
                lo_ = max(float(bare_m), float((c.get("film") or {}).get("bare_min_m", 4.0)), float(mu_ or 0.0))
                tries = [(lo_ + k * row_m + self.rng.uniform(0.0, 0.35), 0.0) for k in range(r, -1, -1)]
                if self.sight_on:
                    # no edge, but the ground may fall out of sight (edges.sight): only spots a rider sees
                    tries = [v for v in tries if self.sight_margin(j, col, v[0], self.pos(j, col, v[0])[2], strict=False) >= 0.0]
                    if not tries:
                        self.dbg["sight_hidden_open"] = self.dbg.get("sight_hidden_open", 0) + 1
                        return
            pv_ = self.busy_cfg().get("pavement") or {}
            if pv_.get("enabled", False) and self._seen is not None and self._seen[0] and not mu_ \
                    and (getattr(self, "_place_j", None) or self._seen[2] or "") in set(pv_.get("places", [])):
                # film.busy.pavement: the film shows them on the pavement along a building front (Sulby Glen Hotel,
                # 2023 626 s): on the drawn ground between min_from_road_m and the first hard edge or the building,
                # after the spots behind the edge (the building is not an edge, so those fall inside it)
                gs_ = d.edges_at(j, col, hard=True)
                hi_ = min(float(pv_.get("max_from_road_m", 4.0)), (float(gs_[0][0]) - 0.3) if gs_ else 1e9)
                lo_p = float(pv_.get("min_from_road_m", 1.5))
                if hi_ >= lo_p:
                    tries = tries + [(float(b_), 0.0, None, "pavement_film") for b_ in np.arange(hi_, lo_p - 0.01, -0.4)]
                    self.dbg["pavement_tries"] = self.dbg.get("pavement_tries", 0) + 1
            if not tries and hidden:              # an edge is drawn, too tall to see over: nobody (not the bare rule)
                return
        else:
            tries = [(d.boundary(j, col) + setback + k * row_m + self.rng.uniform(-0.25, 0.35), 0.0) for k in range(r, -1, -1)]
            if pav:
                tries.append((self.rng.uniform(min(1.0, pw - 0.4), max(1.1, pw - 0.2)), 0.0))
        if not tries:
            self.dbg["no_edge"] = self.dbg.get("no_edge", 0) + 1
            return
        for q_, v_ in enumerate(tries):
            beyond, lift = v_[0], v_[1]
            on = v_[2] if len(v_) > 2 else None
            x, y, z, t, f = self.pos(j, col, beyond, along)
            if self.free(x, y, 0.4):
                if on is not None:          # on a drawn support: its level top, whatever the ground does
                    self.person(x, y, self.sup[on][2], f, t, mix, front_row=(q_ >= r),
                                support="support_" + self.sup[on][3], on=on)
                else:
                    tag0_ = self.tag
                    if len(v_) > 3 and v_[3]:      # film.busy.pavement: reported apart by the edge check
                        self.tag = v_[3]
                    self.person(x, y, z + lift, f, t, mix, front_row=(q_ >= r),
                                support=self.lift_support(lift))   # row 0, or the pavement
                    self.tag = tag0_
                break
        else:
            self.dbg["no_room"] = self.dbg.get("no_room", 0) + 1

    def mix(self, kind):
        m = (self.c.get("kinds") or {}).get(kind, {})
        seated = m.get("seated_share", 0.15)
        out = STANDING * 3 + BACKS
        out += seated_cells() * max(0, int(round(seated * 10 * len(SEATED) / len(seated_cells()))))
        out += KIDS
        out += FLAG_WAVERS if m.get("flags", True) else []
        return out

    def mix_mountain(self):
        """The Mountain's mix (config `mountain.seated_share`): that share of people on chairs or sitting, the rest
        standing or seen from behind, a few children; no flag wavers."""
        s_ = float(np.clip(float(self.mtn.get("seated_share", 0.6)), 0.0, 0.95))
        stand = STANDING + BACKS + KIDS
        m_ = int(round(s_ * len(stand) / max(len(seated_cells()) * (1.0 - s_), 1e-6)))
        return stand + seated_cells() * max(m_, 0)

    def mtn_groups(self, spot=None):
        """(size, spread m, depth m) of the Mountain's groups (config `mountain.groups`); a spot in `mountain.spots`
        may set its own depth_m (how far up the field behind the front row the groups spread)."""
        g_ = self.mtn.get("groups") or {}
        if not g_.get("enabled", True):
            return None
        dep_ = ((self.mtn.get("spots") or {}).get(spot) or {}).get("depth_m", g_.get("depth_m", [0.0, 0.0]))
        return (g_.get("size", [2, 6]), float(g_.get("spread_m", 3.0)), tuple(dep_))

    # .............................................................. spots
    def spots(self, out: Path):
        d, sc, c = self.d, self.sc, self.c
        path = getattr(sc, "work", sc.root) / "data/viewing_spots.csv"
        if not path.exists():
            return
        lm = getattr(sc, "landmarks", None)
        scale = float(c.get("density_scale", 1.0))
        for r in csv.DictReader(path.open()):
            i = d.idx(float(r["station_m"]))
            m_ = float(d.to_new(np.array([float(r["station_m"])]))[0]) if d.to_new is not None else float(r["station_m"])
            if i is None or abs(float(d.data_station()[i]) - m_) > 50:      # not in this section
                continue
            note = ""
            if r.get("building") and lm is not None:
                hits = lm._match_buildings({"building": r["building"]})
                if hits:
                    g = sc._bpolys[hits[0]].centroid
                    k_, o_, _ = d.surface.station_offset(np.array([g.x]), np.array([g.y]))
                    i = int(k_[0])
                    note = f"centred on mapped building {r['building']}"
                else:
                    note = f"building {r['building']} not found; station used"
            half = int(float(r["length_m"]) / 2 / d.step)
            run = np.arange(max(0, i - half), min(d.n, i + half + 1))
            cols = (0, 1) if r["side"] == "B" else ((0,) if r["side"] == "L" else (1,))
            per10 = float(r["people_per_10m"]) * scale
            rows = int(r.get("rows") or 2)
            kind = r["kind"]
            total = 0
            film_note = []
            # the Mountain (config `mountain`): the films' numbers, seated groups, one line of cars on the level
            mtn_ = self.mtn_on and bool(self.in_mtn[i]) and kind != "seats"
            if mtn_:
                ov_ = (self.mtn.get("spots") or {}).get(r["name"])
                if ov_ is not None:
                    per10 = float(ov_.get("per10", per10)) * scale
                    rows = int(ov_.get("rows", rows))
                    film_note.append(f"mountain: {ov_.get('per10')} per 10 m")
                self.mstat["spots"] = self.mstat.get("spots", 0) + 1
            for col in cols:
                p = per10                                   # people_per_10m is per side
                # The films first (Chris, 12 Dec): where a film covers the spot, people stand only where it shows
                # them. The published density is the race-day figure (the 2023 lap is a quieter session), so where
                # the film shows people the spot keeps a share of it by what the film saw (ESTIMATED); where the
                # film shows nobody, nobody (film.spot_when_film_empty brings a share back). No film: the old rule.
                parts = [(run, p, False)]          # (stations, people per 10 m, film-seen)
                cov = np.zeros(len(run), bool)
                thin_ix = None                     # the film-empty part thinned by film.spot_when_film_empty
                if self.film_on:
                    import raceday
                    fc = self.c.get("film") or {}
                    share = fc.get("spot_share") or {}
                    cov = d.f_cov[run, col]
                    eff = np.maximum(d.f_den[run, col], d.f_low[run, col])     # at a published spot a faint sighting counts
                    parts = [(run[~cov], p, False)]
                    # by the film's class: the Mountain's own cap (config mountain), and off it film.cap.class_cap (14 Dec,
                    # review-v0.22.0 item 2a: the lowland spots stood at their full published density where the films
                    # show a few people; e.g. Crosby 18 per 10 m on a `group` stretch)
                    fcc_ = (fc.get("cap") or {})
                    cap_ = (self.mtn.get("film_class_cap") or {}) if mtn_ else \
                        ((fcc_.get("class_cap") or {}) if fcc_.get("enabled", False) else {})
                    for cls, nm in ((1, "few"), (2, "group"), (3, "crowd")):
                        pv_ = max(raceday.PER10[cls], p * float(share.get(nm, (0.3, 0.6, 1.0)[cls - 1])))
                        if nm in cap_:          # never far past what the film's class saw
                            pv_ = min(pv_, float(cap_[nm])) if not mtn_ else max(raceday.PER10[cls], min(pv_, float(cap_[nm])))
                        parts.append((run[cov & (eff == cls)], pv_, True))
                    when_empty_ = float(self.mtn.get("film_empty_share", fc.get("spot_when_film_empty", 0.0))) if mtn_ \
                        else float(fc.get("spot_when_film_empty", 0.0))
                    if when_empty_ > 0:
                        # off the Mountain (Chris, 14 Dec card, review-v0.27.0 finding 1): a share under 1 thins the
                        # people drawn at the full density (Life.person, self._thin) instead of lowering the density, so
                        # the build's other draws stay as at 1.0; stands keep their tiers (the films count them there)
                        thin_ = when_empty_ < 1.0 and not mtn_ and kind != "seats"
                        emp_ = cov & (eff == 0)
                        if not thin_ and self.sure_cells and (not mtn_ or (fc.get("sure_empty") or {}).get("mountain", True)):
                            # film.sure_empty where the share is a density (the Mountain, stands): nobody there
                            sure_ = np.array([("LR"[col], int(sc.st[j_] // 10)) in self.sure_cells for j_ in run], bool)
                            self.dbg["film_sure_empty_m"] = self.dbg.get("film_sure_empty_m", 0) + int((emp_ & sure_).sum() * d.step)
                            emp_ = emp_ & ~sure_
                        parts.append((run[emp_], p if thin_ else p * when_empty_, False))
                        if thin_:
                            thin_ix = parts[-1][0]
                    film_note.append(f"{'LR'[col]}: film covers {100 * cov.mean():.0f} %, people seen on {100 * (cov & (eff > 0)).mean():.0f} %")
                    self.fstat["spot_m_film_empty"] = self.fstat.get("spot_m_film_empty", 0) + int((cov & (eff == 0)).sum() * d.step)
                    self.fstat["spot_m_film_people"] = self.fstat.get("spot_m_film_people", 0) + int((cov & (eff > 0)).sum() * d.step)
                parts = [(np.sort(ix), pv, sn, ix is thin_ix) for ix, pv, sn in parts if len(ix)]
                live = np.sort(np.concatenate([ix for ix, *_ in parts])) if parts else np.array([], int)
                if kind not in ("seats",) and len(live):
                    self.spot_fence(live, col, kind)
                if kind == "seats":
                    # the scaffold stand itself: where no film covers, or the film shows a stand or people here
                    seen = self.film_on and self.film.near("furniture", ("stand",), "LR"[col], float(sc.st[run[0]]), float(sc.st[run[-1]]), 60.0)
                    if not self.film_on or len(live) or seen:
                        p_st = sum(len(ix) * pv for ix, pv, *_ in parts) / max(len(run), 1) if self.film_on else p
                        total += self.stand(run, col, p_st, rows)
                elif kind in ("car_park", "campsite"):
                    for ix, pv, sn, th_ in parts:
                        self._thin = when_empty_ if th_ else None
                        if mtn_:                            # the override is the head count itself (no 0.6)
                            total += self.crowd_line(ix, col, pv if (self.mtn.get("spots") or {}).get(r["name"]) else pv * 0.6,
                                                     rows, "field", self.mix_mountain(), seen=sn, groups=self.mtn_groups(r["name"]))
                        else:
                            total += self.crowd_line(ix, col, pv * 0.6, rows, "field", self.mix("field"), seen=sn)
                    self._spot_name = r["name"]
                    self.vehicles_area(run, col, kind, mtn=mtn_)      # the field behind the boundary: no film sees it (ESTIMATED)
                    self._spot_name = None
                else:
                    for ix, pv, sn, th_ in parts:
                        self._thin = when_empty_ if th_ else None
                        total += self.crowd_line(ix, col, pv, rows, kind, self.mix_mountain() if mtn_ else self.mix(kind),
                                                 bare_m=2.0 if self.film_on else None, seen=sn, groups=self.mtn_groups(r["name"]) if mtn_ else None)
                self._thin = None
                if not self.film_on or cov.mean() < 0.5:    # flags and bunting by rule only where no film covers
                    if kind in ("pub", "campsite", "car_park", "seats", "bank"):
                        self.flags(run, col, kind)
                    if kind == "pub":
                        self.bunting(run, col)
                self.taken[run, col] = True
            note = "; ".join([v for v in [note] + film_note if v])
            self.spot_rows.append(dict(name=r["name"], station_m=round(float(sc.st[i]), 1), data_station_m=r["station_m"],
                                       side=r["side"], length_m=r["length_m"], density=r["density"], kind=kind,
                                       people=total, notes=note))
        with (out / "crowd_spots.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["name", "station_m", "data_station_m", "side", "length_m", "density", "kind",
                                              "people", "notes"])
            w.writeheader()
            w.writerows(self.spot_rows)

    def stand(self, run, col, per10, rows):
        """Temporary scaffold grandstand (Braddan, the Creg): timber tiers rising away from the road, a
        seated crowd on them."""
        import street_furniture as sf
        d, sc = self.d, self.sc
        pk = (self.c.get("kinds") or {}).get("seats", {})
        tier_d, tier_h = pk.get("tier_depth_m", 0.85), pk.get("tier_rise_m", 0.42)
        seg = max(1, int(round(pk.get("segment_m", 5.0) / d.step)))
        n0 = self.people
        self.tag = "stand"
        bz_ = self.busy_cfg().get("stands") or {}
        fcap = getattr(self, "fcap", None) if bz_.get("enabled", False) else None
        for a in range(0, len(run) - seg, seg):
            j = int(run[a + seg // 2])
            film_here_ = fcap is not None and fcap["seg"][j, col] >= 0
            if (sc.pit_rows[j] and not self.stand_pit_ok(j, col)) or self.closed[j, col] \
                    or (d.block[j, col] and not (film_here_ and bz_.get("over_mouths", False))):
                # film.busy.stands.over_mouths: where the film counts people, a mapped road mouth near the stand (d.block:
                # any mapped road within 9 m, parallel ones too) does not stop it; free() still keeps it off the road
                continue
            b0 = self.base(j, col)
            mu_ = self.pit_min_u(j, col) if sc.pit_rows[j] else 0.0
            if mu_:
                b0 = max(b0, float(mu_))
            per10_ = per10
            seg_ = None
            if fcap is not None and fcap["seg"][j, col] >= 0:
                # film.busy.stands (review-v0.24.0 item 4: Braddan churchyard, 118 heads on tiered seating, 20 built):
                # the tiers hold the heads the film counts here (rate x its heads per 10 m, never under the spot's own
                # figure), and they count against the stretch's budget like any film-seen person
                seg_ = (int(fcap["seg"][j, col]), col)
                per10_ = max(per10, fcap["ratio"] * float(fcap["rate"][j, col]) / float(bz_.get("tier_fill", 1.4)))
            x0, y0, z0, t, f = self.pos(j, col, b0 + pk.get("setback_m", 2.0))
            ok = all(self.free(*self.pos(j, col, b0 + 2.0 + k * tier_d)[:2], 1.0) for k in (0, rows - 1))
            if not ok:
                self.dbg["stand_segments_no_room"] = self.dbg.get("stand_segments_no_room", 0) + 1
                continue
            hd = math.atan2(t[1], t[0])
            side = 1.0 if col == 0 else -1.0
            for k in range(rows):
                x, y, z, _, _ = self.pos(j, col, b0 + 2.0 + (k + 0.5) * tier_d)
                sf._abox(d.lay, "Spectators", "pole_wood", x, y, z0 - 0.2, d.P, seg * d.step - 0.05, tier_d, 0.2 + (k + 1) * tier_h, hd)
                lam = per10_ * seg * d.step / 10.0 / rows * 1.4
                for _ in range(self.rng.poisson(lam)):
                    if seg_ is not None and fcap["left"].get(seg_, 0) <= 0:
                        self.dbg["film_cap_dropped"] = self.dbg.get("film_cap_dropped", 0) + 1
                        continue
                    al = self.rng.uniform(-seg * d.step / 2 + 0.4, seg * d.step / 2 - 0.4)
                    px, py = x + t[0] * al - side * sc.le[j] * 0.1, y + t[1] * al - side * sc.ln[j] * 0.1
                    # standing on the tier (review-v16m: chair figures sunk 0.35 m showed their chairs through the
                    # boards); seats on a scaffold stand are benches, and people stand for the bikes
                    p0_ = self.people
                    self.person(px, py, z0 + (k + 1) * tier_h, f, t, STANDING, scale=(0.95, 1.03), support="stand")
                    if seg_ is not None and self.people > p0_:
                        self._cap_take(seg_)
        self.tag = "crowd"
        return self.people - n0

    def level_ok(self, x, y, fwd, half_l=2.3, half_w=1.0, count=True):
        """True where the ground under a parked car is level enough (config `mountain.vehicles`): the spread of the
        ground heights at its four corners and centre is at most max_rise_m."""
        mv = self.mtn.get("vehicles") or {}
        lim = float(mv.get("max_rise_m", 0.6))
        fwd = np.asarray(fwd, float)
        fwd = fwd / (np.linalg.norm(fwd) or 1.0)
        sd_ = np.array([-fwd[1], fwd[0]])
        pts = [(x, y)] + [(x + fwd[0] * a * half_l + sd_[0] * b * half_w, y + fwd[1] * a * half_l + sd_[1] * b * half_w)
                          for a in (-1, 1) for b in (-1, 1)]
        z = self.d.surface(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]))
        ok = float(np.max(z) - np.min(z)) <= lim
        if not ok and count:
            self.mstat["cars_not_level"] = self.mstat.get("cars_not_level", 0) + 1
        return ok

    def vehicles_area(self, run, col, kind, mtn=False):
        """Car park or campsite in the field behind the boundary: rows of cars and bikes, or tents and vans.
        mtn (config `mountain.vehicles`): the films' one line of cars on level ground, not rows up the bank."""
        d, sc, c = self.d, self.sc, self.c
        v = dict((c.get("kinds") or {}).get(kind, {}))
        if mtn and (self.mtn.get("vehicles") or {}).get("enabled", True):
            mv = self.mtn.get("vehicles") or {}
            v.update({k_: mv[k_] for k_ in ("start_m", "row_gap_m", "spacing_m", "fill", "bike_share") if k_ in mv})
            v["depth_m"] = float(v.get("row_gap_m", 6.5)) * int(mv.get("rows", 1)) - 0.01
        # crowds.yaml spot_vehicle_fixes: a published spot's field set back where the films show something else at the
        # road (Braddan Bridge TT campsite, review-v0.28.0 finding 7)
        for fx_ in self.c.get("spot_vehicle_fixes") or []:
            if fx_.get("enabled", True) and fx_.get("name") == getattr(self, "_spot_name", None):
                v.update({k_: fx_[k_] for k_ in ("start_m", "depth_m", "fill") if k_ in fx_})
                self.dbg["spot_vehicle_fixes"] = self.dbg.get("spot_vehicle_fixes", 0) + 1
        depth = v.get("depth_m", 40.0)
        start = v.get("start_m", 6.0)
        row_gap = v.get("row_gap_m", 6.5)
        rr = self.rng
        placed = 0
        stride = max(1, int(round(v.get("spacing_m", 3.0) / d.step)))
        for b in np.arange(start, start + depth, row_gap):
            row_dir = 1.0 if rr.random() < 0.5 else -1.0     # one heading a row, nose in (review-v16m)
            for a in range(0, len(run), stride):
                j = int(run[a])
                if rr.random() > v.get("fill", 0.6):
                    continue
                beyond = self.base(j, col) + b + rr.uniform(-0.8, 0.8)
                al_ = rr.uniform(-0.5, 0.5)
                x, y, z, t, f = self.pos(j, col, beyond, al_)
                if mtn:
                    # the first level place within search_m further back (config mountain.vehicles), else none
                    for db_ in np.arange(0.0, float((self.mtn.get("vehicles") or {}).get("search_m", 0.0)) + 0.1, 3.0):
                        x, y, z, t, f = self.pos(j, col, beyond + db_, al_)
                        if self.free(x, y, 3.0) and self.level_ok(x, y, t, count=False):
                            break
                    else:
                        self.mstat["cars_not_level"] = self.mstat.get("cars_not_level", 0) + 1
                        continue
                elif not self.free(x, y, 3.0):
                    continue
                u = rr.random()
                if kind == "campsite":
                    if u < v.get("tent_share", 0.55):
                        self.tent(x, y, z, rr)
                    elif u < v.get("tent_share", 0.55) + v.get("camper_share", 0.25):
                        self.parked(x, y, z, t, f, rr.choice(["camper", "motorhome", "van"]), "Crowds")
                    else:
                        self.bikes(x, y, z, t, f, int(rr.integers(1, 4)))
                else:
                    if u < v.get("bike_share", 0.4):
                        self.bikes(x, y, z, t, f, int(rr.integers(2, 6)))
                    else:
                        hd = row_dir * (1.0 if rr.random() < 0.85 else -1.0)     # a few reversed in
                        wob = rr.uniform(-0.08, 0.08)
                        fwd = (f * math.cos(wob) + t * math.sin(wob)) * hd
                        self.parked(x, y, z, t, f, rr.choice(["saloon", "hatch", "estate", "suv", "suv", "van", "camper"]), "Parked",
                                    fwd=fwd)
                placed += 1
        self.groups.append((kind, round(float(d.data_station()[run[0]]), 1), "L" if col == 0 else "R", placed, "rule", ""))

    def parked(self, x, y, z, t, f, name, kind="Parked", fwd=None):
        if self.shut(x, y, "vehicles"):
            return
        rr = self.rng
        if fwd is None:
            ang = rr.choice([0.0, math.pi / 2, -math.pi / 2, math.pi]) + rr.uniform(-0.15, 0.15)
            fwd = t * math.cos(ang) + f * math.sin(ang)
        fwd = fwd / np.linalg.norm(fwd)
        tint = BODY_TINTS[int(rr.integers(len(BODY_TINTS)))]
        if name in ("camper", "motorhome") and camp_kit.on("campers"):
            # 0.20.0: modelled campers in the camp_kit material, four plain liveries (config/crowds.yaml camp_kit)
            liv = int(rr.integers(4))
            tint = tuple(float(v) for v in rr.uniform(0.93, 1.0, 3))
            L, Wd, _ = camp_kit.VANS[name]
            zs = [float(self.d.surface(np.array([x + fwd[0] * k * L / 2]), np.array([y + fwd[1] * k * L / 2]))[0]) for k in (-1, 1)]
            camp_kit.camper(self.d.lay.mesh(kind, camp_kit.MAT, x, y), self.d.P, x, y, min(zs + [z]) - 0.04, fwd, name, liv, tint)
            return
        if name in ("camper", "motorhome"):
            tint = tuple(min(1.0, 0.25 + 0.75 * c_) for c_ in tint) if rr.random() < 0.3 else (0.95, 0.95, 0.94)
        L, Wd, _ = VEHICLES[name]
        zs = [float(self.d.surface(np.array([x + fwd[0] * k * L / 2]), np.array([y + fwd[1] * k * L / 2]))[0]) for k in (-1, 1)]
        vehicle(self.mesh(kind, x, y), self.d.P, x, y, min(zs + [z]) - 0.04, fwd, name, tint)

    def bikes(self, x, y, z, t, f, n):
        """Bikes side by side, nose to the fence: the drawn side card, leaning on the stand, with two 6-sided tyres."""
        if self.shut(x, y, "bike_groups"):
            return
        rr = self.rng
        new_bikes = camp_kit.on("bikes")
        ang = rr.uniform(0.9, 1.4)
        fwd = t * math.cos(ang) + f * math.sin(ang)
        side = np.array([-fwd[1], fwd[0]])
        for k in range(n):
            nm = list(BIKES)[int(rr.integers(len(BIKES)))]
            L, Hh = BIKES[nm]
            px, py = x + side[0] * (k - n / 2) * 0.95, y + side[1] * (k - n / 2) * 0.95
            pz = float(self.d.surface(np.array([px]), np.array([py]))[0])
            lean = np.array([side[0] * 0.18, side[1] * 0.18, 1.0])
            lean /= np.linalg.norm(lean)
            _, _, cw, ch = CELLS[nm]
            m = self.mesh("Parked", px, py)
            base = np.array([px, py, pz - 0.03])
            tint_b = BIKE_TINTS[int(rr.integers(len(BIKE_TINTS)))]
            f3 = np.array([fwd[0], fwd[1], 0.0])
            import life3d
            if life3d.on("bikes"):
                # life3d.bikes: a modelled bike on the side stand in place of the side card (same place, type, colour)
                o3 = life3d.Out(m, self.d.P, self._white4())
                life3d.bike(o3, base, f3, lean, nm, tint_b)
                self.dbg["life3d_bikes"] = self.dbg.get("life3d_bikes", 0) + 1
                self.dbg["life3d_bike_tris"] = self.dbg.get("life3d_bike_tris", 0) + o3.tris
                continue
            card(m, self.d.P, base, fwd, L, L * ch / cw, nm, tint_b, up=lean)
            s3 = np.cross(lean, f3)
            s3 /= np.linalg.norm(s3)
            r = 0.31 if nm != "bike_adv" else 0.34
            for wa in (r + 0.02, L - r - 0.02):       # the drawing's nose is at -fwd (card: u0 at base - fwd L/2)
                cen = base + f3 * (wa - L / 2) + lean * r
                tyre(m, self.d.P, cen, f3, lean, s3, r, 0.15 if nm == "bike_sport" else 0.13)
            if new_bikes:                             # 0.20.0: a solid tank, seat and bars (camp_kit.bike_body)
                u0, v0, u1, v1 = rect_uv(nm)
                hc = L * ch / cw
                wu0, wv0, wu1, wv1 = rect_uv("white", pad=3)
                camp_kit.bike_body(m, self.d.P, base, f3, lean, s3, nm, L,
                                   lambda a_, h_: (u0 + (u1 - u0) * a_ / L, v0 + (v1 - v0) * h_ / hc), hc, tint_b,
                                   [(wu0, wv0), (wu1, wv0), (wu1, wv1), (wu0, wv1)])

    def tent(self, x, y, z, rr):
        """A dome tent (hooped dome, door panel) or a bell tent (canvas wall, cone roof, door)."""
        if self.shut(x, y, "tents"):
            return
        if camp_kit.on("tents"):                      # 0.20.0: dome, tunnel and bell tents, textured (camp_kit.tent)
            camp_kit.tent(self.d.lay.mesh("Crowds", camp_kit.MAT, x, y), self.d.P, x, y, z, rr, TENT_TINTS)
            return
        m = self.mesh("Crowds", x, y)
        P = self.d.P
        wu0, wv0, wu1, wv1 = rect_uv("white", pad=3)
        uv4 = [(wu0, wv0), (wu1, wv0), (wu1, wv1), (wu0, wv1)]
        a0 = rr.uniform(0, 2 * math.pi)
        e1, e2 = np.array([math.cos(a0), math.sin(a0), 0.0]), np.array([-math.sin(a0), math.cos(a0), 0.0])
        up = np.array([0.0, 0.0, 1.0])
        c = np.array([x, y, z - 0.05])
        if rr.random() < 0.2:                         # bell tent: cotton canvas
            canvas, door = (0.93, 0.90, 0.82), (0.45, 0.42, 0.38)
            R, wall, apex, N = 2.0, 0.6, 3.0, 8
            ring = [c + R * (math.cos(2 * math.pi * j / N) * e1 + math.sin(2 * math.pi * j / N) * e2) for j in range(N)]
            for j in range(N):
                q0, q1 = ring[j], ring[(j + 1) % N]
                out = (q0 + q1) / 2 - c
                m.face([P(*q0), P(*q1), P(*(q1 + up * wall)), P(*(q0 + up * wall))], out, uv4, door if j == 0 else canvas)
                m.face([P(*(q0 + up * wall)), P(*(q1 + up * wall)), P(*(c + up * apex))], out + up * 1.2, uv4[:3], canvas)
            return
        tint = TENT_TINTS[int(rr.integers(len(TENT_TINTS)))]
        Lt = rr.uniform(2.2, 3.4)
        Wt, Ht = Lt * 0.8, min(1.4, Lt * 0.45)
        N, rings = 8, (0.0, 0.45, 0.80, 1.0)          # 8 round, 3 bands from the ground to the crown
        pt = lambda j, t_: c + up * Ht * math.sin(t_ * math.pi / 2) + math.cos(t_ * math.pi / 2) * (     # noqa: E731
            Lt / 2 * math.cos(2 * math.pi * j / N) * e1 + Wt / 2 * math.sin(2 * math.pi * j / N) * e2)
        for i in range(len(rings) - 1):
            for j in range(N):
                q = [pt(j, rings[i]), pt(j + 1, rings[i]), pt(j + 1, rings[i + 1]), pt(j, rings[i + 1])]
                out = np.mean(q, axis=0) - c
                col = tuple(v * 0.35 for v in tint) if (j == 0 and i == 0) else tint
                if rings[i + 1] >= 1.0:
                    m.face([P(*q[0]), P(*q[1]), P(*q[2])], out, uv4[:3], col)
                else:
                    m.face([P(*v) for v in q], out, uv4, col)

    def flagpole(self, x, y, z, rr, which=None, mount="garden"):
        if self.shut(x, y, "flagpoles"):
            return
        import flags as flags_mod
        fc = {**flags_mod.DEFAULTS, **(self.c.get("flags") or {})}
        nm = which or rr.choice(["flag_manx"] * 5 + ["flag_union", "flag_ireland", "flag_chequered"])
        # pole by mount (flags.poles: garden 6 m, spectator's fence pole, lamp bracket); off = the 0.22.0 pole
        h, rb, rt, scale = flags_mod.pole_spec(mount, rr, fc)
        m = self.mesh("Crowds", x, y)
        P_ = self.d.P
        u0, v0, u1, v1 = rect_uv("pole")
        r = flags_mod.heading_dir(rr, fc)
        if mount == "bracket" and (fc.get("poles") or {}).get("enabled"):
            # a lamp-post bracket flag (Ramsey, seen 38,271-38,410): a short pole leaning out over the pavement from
            # 3 m up a post, the flag hanging from its end. The post is drawn thin (the lamp itself may stand there)
            z0 = z + 3.0
            lean = np.array([r[0] * 0.7, r[1] * 0.7, 0.7]) / np.linalg.norm([r[0] * 0.7, r[1] * 0.7, 0.7])
            tip = np.array([x, y, z0]) + lean * h
            for a_, b_, rad in (((x, y, z - 0.1), (x, y, z0), 0.05), ((x, y, z0), tuple(tip), rt)):
                a3, b3 = np.array(a_), np.array(b_)
                ax_ = b3 - a3
                ax_ /= np.linalg.norm(ax_)
                e1 = np.cross(ax_, [0.0, 0.0, 1.0]) if abs(ax_[2]) < 0.99 else np.array([1.0, 0.0, 0.0])
                e1 /= np.linalg.norm(e1)
                e2 = np.cross(ax_, e1)
                for k_ in range(4):
                    c0 = math.cos(k_ * math.pi / 2) * e1 + math.sin(k_ * math.pi / 2) * e2
                    c1 = math.cos((k_ + 1) * math.pi / 2) * e1 + math.sin((k_ + 1) * math.pi / 2) * e2
                    m.face([P_(*(a3 + c0 * rad)), P_(*(a3 + c1 * rad)), P_(*(b3 + c1 * rad)), P_(*(b3 + c0 * rad))],
                           c0 + c1, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            fm = self.d.lay.mesh("Crowds", flags_mod.phase_mat(int(rr.integers(0, flags_mod.PHASES))), x, y)
            flags_mod.flag_mesh(fm, P_, tip - np.array([0, 0, 0.05]), r, nm, rr, fc, scale=scale,
                                droop=float(rr.uniform(*[float(v) for v in fc.get("bracket_droop_deg", [45, 70])])))
            self.dbg["flag_" + mount] = self.dbg.get("flag_" + mount, 0) + 1
            return
        ang = np.linspace(0, 2 * np.pi, 7)[:-1]
        for k_, (a0, a1) in enumerate(zip(ang, np.roll(ang, -1))):     # round pole, 6 sides, tapering a little
            c0, c1 = np.array([math.cos(a0), math.sin(a0)]), np.array([math.cos(a1), math.sin(a1)])
            pts = [P_(x + c0[0] * rb, y + c0[1] * rb, z - 0.1), P_(x + c1[0] * rb, y + c1[1] * rb, z - 0.1),
                   P_(x + c1[0] * rt, y + c1[1] * rt, z + h), P_(x + c0[0] * rt, y + c0[1] * rt, z + h)]
            m.face(pts, np.array([*(c0 + c1), 0.0]), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        fr_ = max(0.05, rt * 2.0)
        for k_ in range(4):                                              # ball finial: a small diamond
            a0 = k_ * math.pi / 2
            c0, c1 = np.array([math.cos(a0), math.sin(a0)]) * fr_, np.array([math.cos(a0 + math.pi / 2), math.sin(a0 + math.pi / 2)]) * fr_
            for zz, sg in ((z + h + 0.12, 1.0), (z + h, -1.0)):
                pts = [P_(x + c0[0], y + c0[1], z + h + 0.06), P_(x + c1[0], y + c1[1], z + h + 0.06), P_(x, y, zz)]
                m.face(pts, np.array([*(c0 + c1), sg * 0.05]), [(u0, v0), (u1, v0), (u1, v1)])
        self.dbg["flag_" + mount] = self.dbg.get("flag_" + mount, 0) + 1
        if fc.get("animated", True):
            # flying flag: animated texture (pipeline/flags.py), hoist edge at the pole; one of four phase materials,
            # so neighbouring flags do not wave in step (review-v16m: all in unison); the cloth caught mid-wave
            # (flags.cloth_quads), drooping and sized by flags.drape / poles, the Manx back cell on its back face
            fm = self.d.lay.mesh("Crowds", flags_mod.phase_mat(int(rr.integers(0, flags_mod.PHASES))), x, y)
            flags_mod.flag_mesh(fm, P_, (x, y, z + h - 0.05), r, nm, rr, fc, scale=scale)
            return
        card(m, self.d.P, (x + r[0] * 0.75, y + r[1] * 0.75, z + h - 0.85), r, 1.5, 0.75,
             nm if nm in CELLS else "flag_manx")

    def flags(self, run, col, kind):
        d, rr = self.d, self.rng
        every = float((self.c.get("flags") or {}).get("every_m", {}).get(kind, 45.0))
        for a in range(int(rr.integers(0, max(1, int(every / d.step)))), len(run), max(1, int(every / d.step))):
            j = int(run[a])
            if d.block[j, col] or self.sc.pit_rows[j]:
                continue
            x, y, z, t, f = self.pos(j, col, self.base(j, col) + rr.uniform(2.5, 6.0))
            if self.free(x, y, 1.0):
                self.flagpole(x, y, z, rr, mount=((self.c.get("flags") or {}).get("mount_by_kind") or {}).get(kind, "garden"))

    def bunting(self, run, col):
        d = self.d
        seg = max(1, int(4.0 / d.step))
        for a in range(0, len(run) - seg, seg):
            j0, j1 = int(run[a]), int(run[a + seg])
            if d.block[j0, col] or d.block[j1, col]:
                continue
            if self.closed[j0, col] or self.closed[j1, col]:
                self.shut_n["bunting"] = self.shut_n.get("bunting", 0) + 1
                continue
            x0, y0, z0, _, _ = self.pos(j0, col, self.base(j0, col) + 0.6)
            x1, y1, z1, _, _ = self.pos(j1, col, self.base(j1, col) + 0.6)
            r = np.array([x1 - x0, y1 - y0])
            L = float(np.linalg.norm(r))
            if L < 1:
                continue
            m = self.mesh("Crowds", x0, y0)          # a cord hung between two points: follows the ground, sags 0.2 m
            u0, v0, u1, v1 = rect_uv("bunting")
            nrm = np.array([-r[1] / L, r[0] / L, 0.0])
            hb = L / 8
            pts = []
            for i in range(5):
                t = i / 4
                pts.append((np.array([x0 + r[0] * t, y0 + r[1] * t, z0 + (z1 - z0) * t + 2.1 - 0.8 * t * (1 - t)]),
                            u0 + (u1 - u0) * t))
            for (p0, ua), (p1, ub) in zip(pts, pts[1:]):
                q = [d.P(*p0), d.P(*p1), d.P(*(p1 + [0, 0, hb])), d.P(*(p0 + [0, 0, hb]))]
                uv = [(ua, v0), (ub, v0), (ub, v1), (ua, v1)]
                m.face(q, nrm, uv, None)
                m.face(q, -nrm, uv, None)

    # .............................................................. background crowds
    def background(self):
        d, sc, c = self.d, self.sc, self.c
        b = c.get("background") or {}
        if not b.get("enabled", True):
            return
        ds = d.data_station()
        rr = self.rng
        clump = int(round(b.get("clump_m", 60) / d.step))
        n0 = self.people
        for col in (0, 1):
            for a in range(0, d.n, clump):
                seg = np.arange(a, min(d.n, a + clump))
                seg = seg[~self.taken[seg, col]]
                if self.film_on:
                    seg = seg[~d.f_cov[seg, col]]           # the films cover it: film_people() places who they saw
                if not len(seg):
                    continue
                j = int(seg[len(seg) // 2])
                if d.mountain[j]:
                    base = b.get("mountain", 0.12)
                elif d.town[j, col]:
                    base = b.get("town", 0.8)
                elif d.village[j, col]:
                    base = b.get("village", 1.2)
                else:
                    base = b.get("rural", 0.3)
                base *= _ranges(b.get("stretch_scale"), float(ds[j]), "scale", 1.0)
                # clumped: most 60 m stretches empty, a few with a group
                lam = base * len(seg) * d.step / 10.0
                if rr.random() > b.get("clump_share", 0.45):
                    continue
                n = rr.poisson(lam / b.get("clump_share", 0.45))
                if n == 0:
                    continue
                k = int(rr.choice(seg))
                if sc.pit_rows[k] or d.block[k, col]:
                    continue
                mix = self.mix("field")
                e_ = c.get("edges") or {}
                open_ok = bool(d.mountain[k] or not (d.town[k, col] or d.village[k, col]))
                for _ in range(n):
                    kk = int(np.clip(k + rr.integers(-3, 4), 0, d.n - 1))
                    if not self.behind:
                        w_ = (d.boundary(kk, col) + rr.uniform(0.8, 2.6), 0.0)
                    else:
                        # behind the edge; where it is too tall to see over, nobody (a group behind a 2 m hedge is
                        # not seen, and is not lifted as the published spots are); on open ground well back
                        w_ = self.where(kk, col, rr.uniform(0.6, 1.2), rr.uniform(0.0, 1.6), open_ok=open_ok)
                        if w_ is None or w_ is HIDDEN or w_[1] > float(e_.get("background_max_lift_m", 0.35)):
                            self.dbg["background_skipped"] = self.dbg.get("background_skipped", 0) + 1
                            continue
                    x, y, z, t, f = self.pos(kk, col, w_[0], rr.uniform(-1, 1))
                    if self.free(x, y, 0.4):
                        self.person(x, y, z + w_[1], f, t, mix, support=self.lift_support(w_[1]))
                if n >= b.get("chairs_from", 4) and rr.random() < 0.3:
                    x, y, z, t, f = self.pos(k, col, self.base(k, col) + 5.0)
                    if self.free(x, y, 3.0):
                        self.parked(x, y, z, t, f, rr.choice(["saloon", "hatch", "estate", "van"]))
        self.groups.append(("background", 0.0, "B", self.people - n0, "rule", "groups along the whole lap"))

    # .............................................................. marshals
    def marshals(self):
        """Course marshals (orange overalls; config `marshals`): at every race-day marshal post, where the films show
        them (SEEN station, side and head count, up to max_group), and by the ESTIMATED post rule where no film shows
        any (posts_rule: the TT's ~600 marshals at 100+ posts, each in sight of the next). With marshals.wave on, a
        post at a SEEN flag point (a marshal_flag row, or a marshal row naming a flag in hand) gets flag wavers
        (the flip-book `marshal_wave`, one of 4 loop phases each), and a share of the other groups one. Wave choices
        and the rule posts draw from their own random streams (the wave per place), so switching them changes nothing else."""
        d, rr = self.d, self.rng
        m = marshal_cfg() if os.environ.get("MARSHALS") == "0200" else (self.c.get("marshals") or {})
        n0 = self.people
        self.tag = "marshal"
        seed = int(self.c.get("seed", 2026))
        wrng = np.random.default_rng(seed + 77)
        wv = m.get("wave") or {}
        wave_on = bool(wv.get("enabled", False)) and (ROOT / "assets/crowd/marshal_wave.png").exists() \
            and os.environ.get("MARSHAL_WAVE", "1") != "0"
        sc = self.sc
        flag_pts = []
        if self.film_on:
            for r in self.film.points("flag", ("marshal_flag",)):
                flag_pts.append(((r["a"] + r["b"]) / 2, r["side"]))
            for r in self.film.points("marshal", None):
                n_ = r["notes"].lower()
                if "flag" in n_ and "no flag" not in n_ and "flag panel" not in n_ and "flagpole" not in n_:
                    flag_pts.append(((r["a"] + r["b"]) / 2, r["side"]))
        reach = float(wv.get("flag_point_m", 40.0))

        def wavers(s_, col, n_, post=False):
            """How many of a group of n_ wave a flag, and their cells (loop phases half a loop apart)."""
            if not wave_on or n_ < 1:
                return []
            side = "LR"[col]
            # drawn per place (seed, station, side), so a section build waves where the lap does
            wrng = np.random.default_rng([seed + 77, int(round(s_)), int(col)])
            if any(abs(a_ - s_) <= reach and sd_ in (side, "B") for a_, sd_ in flag_pts):
                k = int(wv.get("at_flag_points", 1)) + (1 if n_ >= 4 else 0)
                self.dbg["marshal_flag_points"] = self.dbg.get("marshal_flag_points", 0) + 1
            elif (post or n_ >= int(wv.get("min_group", 3))) and wrng.random() < float(wv.get("at_posts_share", 0.35)):
                k = 1
            else:
                return []
            k = max(0, min(k, n_, int(wv.get("max_per_post", 2))))
            c0 = int(wrng.integers(0, WAVERS))
            return [(c0 + 2 * i + (i // 2)) % WAVERS + WAVERS * int(wrng.random() < 0.5) for i in range(k)]

        for (x, y, z, t, f) in getattr(d, "marshal_spots", []):
            n_ = int(m.get("per_post", 2))
            i_, o_, _ = d.surface.station_offset(np.array([x]), np.array([y]))
            wl = wavers(float(sc.st[int(i_[0])]), 0 if o_[0] > 0 else 1, n_, post=True)
            for k in range(n_):
                px, py = x + t[0] * (k * 1.2 - 0.6) - f[0] * 0.3, y + t[1] * (k * 1.2 - 0.6) - f[1] * 0.3
                pz = float(d.surface(np.array([px]), np.array([py]))[0])
                self.person(px, py, pz, f, t, marshal_cells(float(sc.st[int(i_[0])])), front_row=True, wave=wl[k] if k < len(wl) else None)
        # people a landmark placed from the films (config/landmarks.yaml type: roundabout `people`; Governor's Bridge,
        # 14 Dec): marshals in front of the far boards, spectators behind the yellow barriers. SEEN where and how many;
        # ESTIMATED the exact spots. Standing on the landmark's level pad (z given), facing the given way.
        for (x, y, z, f, kind_, st_) in getattr(sc, "landmark_people", []) or []:
            f = np.asarray(f, float) / max(float(np.linalg.norm(f)), 1e-9)
            t = np.array([f[1], -f[0]])
            cells = marshal_cells(float(st_)) if kind_ == "marshal" else self.mix("field")
            self.person(x, y, z, f, t, cells, front_row=True)
        if self.film_on:
            # marshals where the films show them (orange overalls; count from the row's notes, else 2): SEEN station and
            # side, ESTIMATED offset. Not again within 15 m of a post that already has its two.
            import raceday
            posts = np.array([(x, y) for x, y, *_ in getattr(d, "marshal_spots", [])]) if getattr(d, "marshal_spots", []) else np.zeros((0, 2))
            nf = 0
            for r in self.film.unique("marshal", ("marshals", "medic", "police")):
                s_ = (r["a"] + r["b"]) / 2
                if not sc.st[0] - 5 <= s_ <= sc.st[-1] + 5:
                    continue
                j = int(np.clip(np.searchsorted(sc.st, s_), 0, d.n - 1))
                n_ = int(np.clip(raceday.head_count(r["notes"], 2), 1, int(m.get("max_group", 4))))
                for col in ((0, 1) if r["side"] == "B" else (0,) if r["side"] == "L" else (1,)):
                    if sc.pit_rows[j]:
                        continue
                    w_ = self.where(j, col, 0.7, allow_hidden=True)
                    if w_ is None:
                        # nothing drawn at their station. The films put these marshals in a gateway, a junction mouth,
                        # at a bus shelter (review-v16r: 11 stood on bare ground 4 m out): they stand in the opening,
                        # behind the line of the wall, hedge or bank that ends beside it (SEEN: station, side and the
                        # opening in the row's notes; ESTIMATED: the exact spot). With no edge within 20 m either,
                        # on the open verge clear of the road.
                        line_ = self.edge_line(j, col)
                        if line_ is not None and line_ <= 3.3:
                            w_ = (max(line_ + 0.7, 1.6), 0.0)
                            self.fstat["marshals_in_openings"] = self.fstat.get("marshals_in_openings", 0) + 1
                        else:
                            w_ = (max(raceday.BACK_M.get(r["setback"], 2.0), float((self.c.get("film") or {}).get("bare_min_m", 4.0)) + 0.3), 0.0)
                            self.fstat["marshals_on_open_verge"] = self.fstat.get("marshals_on_open_verge", 0) + 1
                    x0, y0, *_ = self.pos(j, col, w_[0])
                    if len(posts) and np.hypot(posts[:, 0] - x0, posts[:, 1] - y0).min() < 15.0:
                        continue
                    k0 = self.people
                    wl = wavers(s_, col, n_)
                    for k in range(n_):
                        # a step back where something stands in the way; in front of a building that fills the
                        # ground behind (the pavement at the air fence, 1,988 m L), a step towards the road
                        for back_ in (0.0, 1.0, 2.0, 3.0, -0.9, -1.8):
                            if w_[0] + back_ < 1.6:
                                continue
                            x, y, z, t, f = self.pos(j, col, w_[0] + back_, (k - (n_ - 1) / 2) * 0.9)
                            # the mouth of a side road is closed with the course: marshals stand on it (Quarterbridge)
                            if d.btree is None or not len(d.btree.query(shapely.Point(x, y).buffer(0.5), predicate="intersects")):
                                self.person(x, y, z + min(w_[1], 0.4), f, t, marshal_cells(s_), front_row=True,
                                            support=self.lift_support(w_[1]), wave=wl[k] if k < len(wl) else None)
                                break
                    nf += self.people - k0
                    self.groups.append(("film_marshals", round(float(sc.st[j]), 1), "LR"[col], self.people - k0, r["src"], r["notes"][:80]))
            self.fstat["marshals_from_film"] = nf
        pr = m.get("posts_rule") or {}
        if pr.get("enabled", False):
            self.rule_posts(pr, wrng, wavers)
        else:
            every = int(round(float(m.get("every_m", 320)) / d.step))
            for col in (0, 1):
                off = int(rr.integers(0, every))
                for j in range(off + col * every // 2, d.n, every):
                    if d.block[j, col] or self.sc.pit_rows[j]:
                        continue
                    if self.film_on and d.f_cov[j, col]:        # the rule only where no film covers
                        continue
                    w_ = self.where(j, col, 0.7, open_ok=True, allow_hidden=True)     # behind the edge; on open ground, well off the road
                    x, y, z, t, f = self.pos(j, col, w_[0])
                    if self.free(x, y, 0.6):
                        self.person(x, y, z + min(w_[1], 0.4), f, t, marshal_cells(float(sc.st[j])), front_row=True,
                                    support=self.lift_support(w_[1]))
        self.tag = "crowd"
        self.groups.append(("marshals", 0.0, "B", self.people - n0, "rule", "posts, films, rule posts"))

    def rule_posts(self, pr, wrng, wavers):
        """ESTIMATED marshal posts where no film shows any (config marshals.posts_rule): the TT has about 600 marshals at
        100+ posts round the 60.7 km, each post in sight of the next. Every gap longer than `max_gap_m` between marshals
        the films (either film, either side, any confidence) or the race-day posts show gets posts spread evenly at
        about `spacing_m`, a cluster of `cluster` marshals each, on the side with an edge to stand behind (else the
        outside, at random), behind that edge. Gaps are measured lap-wide, so a section build places what the lap would."""
        d, sc = self.d, self.sc
        seen = []
        if self.film_on:
            seen += [(r["a"] + r["b"]) / 2 for r in self.film.points("marshal", None, low=True)]
        for (x, y, *_r) in getattr(d, "marshal_spots", []):
            i_, _o, _ = d.surface.station_offset(np.array([x]), np.array([y]))
            seen.append(float(sc.st[int(i_[0])]))
        seen = sorted(set(round(s_, 1) for s_ in seen))
        if len(seen) < 2:
            return
        gap_max, spacing = float(pr.get("max_gap_m", 600.0)), float(pr.get("spacing_m", 450.0))
        lo, hi = (pr.get("cluster") or [2, 3])[:2]
        n_posts = n_people = 0
        for a_, b_ in zip(seen[:-1], seen[1:]):
            if b_ - a_ <= gap_max:
                continue
            k = int(math.ceil((b_ - a_) / spacing)) - 1
            for i in range(1, k + 1):
                s_ = a_ + (b_ - a_) * i / (k + 1)
                if not sc.st[0] <= s_ <= sc.st[-1]:
                    continue
                j = int(np.clip(np.searchsorted(sc.st, s_), 0, d.n - 1))
                cols = [c_ for c_ in (0, 1) if not d.block[j, c_] and d.behind_edge(j, c_, 1.2) is not None] or [0, 1]
                col = int(wrng.choice(cols))
                if d.block[j, col] or sc.pit_rows[j]:
                    continue
                w_ = self.where(j, col, 0.7, open_ok=True, allow_hidden=True)
                n_ = int(wrng.integers(int(lo), int(hi) + 1))
                wl = wavers(s_, col, n_, post=True)
                k0 = self.people
                for q in range(n_):
                    x, y, z, t, f = self.pos(j, col, w_[0], (q - (n_ - 1) / 2) * 0.9)
                    if self.free(x, y, 0.5):
                        self.person(x, y, z + min(w_[1], 0.4), f, t, marshal_cells(float(sc.st[j])), front_row=True,
                                    support=self.lift_support(w_[1]), wave=wl[q] if q < len(wl) else None)
                if self.people > k0:
                    n_posts += 1
                    n_people += self.people - k0
                    self.groups.append(("rule_marshal_post", round(float(sc.st[j]), 1), "LR"[col], self.people - k0,
                                        "rule (ESTIMATED: posts in sight of each other)", f"gap {a_:.0f}-{b_:.0f} m"))
        self.fstat["rule_marshal_posts"] = n_posts
        self.fstat["rule_marshals"] = n_people

    # .............................................................. people and race-day life from the films
    def film_people(self):
        """Spectators where the films show them and no published spot has placed them: per 10 m cell and side, the
        survey's density class (few 1, group 3.5, crowd 9 people per 10 m; the middle of each class, ESTIMATED) at
        the survey's place (wall, bank top, garden, verge, behind barrier ...), behind the edge drawn there, or at
        the surveyed setback where nothing is drawn. Station, side, density class and place are SEEN."""
        import raceday
        d, sc = self.d, self.sc
        pp = self.film.people()
        cell = (sc.st // raceday.CELL).astype(int)
        scale = float((self.c.get("film") or {}).get("density_scale", 1.0))
        n0 = self.people
        for col, sd in enumerate("LR"):
            todo = d.f_cov[:, col] & (d.f_den[:, col] > 0) & ~self.taken[:, col]
            if self.sf_on() and col == getattr(sc, "pit_side", 0):
                # film.busy.start_finish: a published spot claims the pit rows but places nobody there (the pit strip),
                # so the film's people on the pit side (Glencrutchery Road 60,640-60,679 L, film 2025 1048 s) were lost
                todo |= d.f_cov[:, col] & (d.f_den[:, col] > 0) & sc.pit_rows
            for c_ in np.unique(cell[todo]):
                e = pp[(sd, int(c_))]
                idx = np.flatnonzero(todo & (cell == c_))
                kind = raceday.PLACE_KIND.get(e["place"], "bank")
                mtn_ = self.mtn_on and bool(self.in_mtn[idx[len(idx) // 2]])
                got = self.crowd_line(idx, col, raceday.PER10[e["den"]] * scale, e["den"], kind,
                                      self.mix_mountain() if mtn_ else self.mix(kind),
                                      bare_m=raceday.BACK_M.get(e["back"], 2.0), seen=True, place=e["place"])
                self.groups.append(("film_people", round(float(sc.st[idx[len(idx) // 2]]), 1), sd, got, e["src"],
                                    f"{('', 'few', 'group', 'crowd')[e['den']]}@{e['place']}; head count ESTIMATED within the class"))
        self.fstat["people_from_film"] = self.people - n0
        self.fstat["cells_people_seen"] = int(sum(1 for e in pp.values() if e["den"]))
        self.fstat["cells_seen_empty"] = int(sum(1 for e in pp.values() if not e["den"]))

    def film_extras(self):
        """Flags, bunting, parked vans, cars and bikes, stands and campsites where the films show them (med or high
        confidence; a sighting in both films within 40 m is one thing). Kind, side and station SEEN; which flag
        (unless the notes say), vehicle types, counts beyond the notes and offsets ESTIMATED."""
        import re
        import raceday
        d, sc, rr = self.d, self.sc, self.rng
        cnt = {}

        def spot(r):
            s_ = (r["a"] + r["b"]) / 2
            if not sc.st[0] - 5 <= s_ <= sc.st[-1] + 5:
                return None
            j = int(np.clip(np.searchsorted(sc.st, s_), 0, d.n - 1))
            return None if sc.pit_rows[j] else j

        def cols(r):
            return (0, 1) if r["side"] == "B" else (0,) if r["side"] == "L" else (1,)

        def run_of(r, min_m):
            a, b = r["a"], r["b"]
            if b - a < min_m:
                a, b = (a + b - min_m) / 2, (a + b + min_m) / 2
            return np.flatnonzero((sc.st >= a) & (sc.st <= b))

        for r in self.film.unique("flag", ("flagpole", "feather_flag", "bunting")):
            j = spot(r)
            if j is None:
                continue
            n_ = r["notes"].lower()
            for col in cols(r):
                if r["value"] == "bunting":
                    run = run_of(r, 12.0)
                    if len(run) > 2:
                        self.bunting(run, col)
                        cnt["bunting"] = cnt.get("bunting", 0) + 1
                    continue
                if "windsock" in n_:
                    # a marshals' windsock the film logged as a "flagpole" (Windy Corner 52,148 m, 2023 1077.0 s; the
                    # Mountain at 46,062 m, 2023 956.5 s): built as the windsock model and never dropped by the
                    # spectator-closed zone (it is the marshals', not the crowd's). One within 80 m on a side, and none
                    # where the old roadside log already put one (data/roadside_reference.csv).
                    s_ = float(sc.st[j])
                    near_ = [m_ for ft_, m_, c_ in getattr(sc, "_log_points", []) if ft_ == "windsock" and c_ == col]
                    near_ += [m_ for m_, c_ in getattr(self, "_socks", []) if c_ == col]
                    if any(abs(m_ - s_) < 80.0 for m_ in near_):
                        continue
                    import street_furniture as sf
                    x, y, z, t, f = self.pos(j, col, max(self.base(j, col) + 1.0, raceday.BACK_M.get(r["setback"], 2.0)))
                    orange = bool(re.search(r"orange", n_))
                    sf.windsock(d.lay, x, y, z, t, f, d.P, h=6.5, colours=("lamp_amber" if orange else "sign_red", "steel_white"))
                    self._socks = getattr(self, "_socks", []) + [(s_, col)]
                    cnt["windsocks"] = cnt.get("windsocks", 0) + 1
                    continue
                which = "flag_manx" if re.search(r"manx|three legs|triskel", n_) else "flag_union" if "union" in n_ else \
                    "flag_ireland" if re.search(r"irish|ireland|tricolou?r", n_) else "flag_chequered" if "chequer" in n_ else None
                # data/flags.csv (flags.survey): which flag and how it is mounted, per sighting, SEEN or ESTIMATED
                fs = flag_survey(self.c).get((r.get("film", ""), str(r.get("t_from_s", "")), r["side"]))
                designs, mount = [which], "garden"
                if fs:
                    designs = [d_ for d_ in fs["design"].split(";") if d_] or [which]
                    mount = fs["mount"] or mount
                if mount == "none":                     # hung on a wall, in a window, over a hedge or a barrier
                    cnt["flags_not_on_poles"] = cnt.get("flags_not_on_poles", 0) + 1
                    continue
                for k in range(int(np.clip(max(raceday.head_count(r["notes"], 1), len(designs)), 1, 4))):
                    back_ = raceday.BACK_M.get(r["setback"], 2.0)
                    if mount == "bracket":              # on the lamp post or house front: at the pavement's back
                        back_ = min(back_, 1.0)
                    x, y, z, t, f = self.pos(j, col, max(self.base(j, col) + (0.6 if mount == "bracket" else 1.0), back_), k * 2.5)
                    if self.free(x, y, 0.6):
                        self.flagpole(x, y, z, rr, designs[k % len(designs)], mount=mount)
                        cnt["flagpoles"] = cnt.get("flagpoles", 0) + 1
        for r in self.film.unique("furniture", ("van", "cars", "burger_van")):
            j = spot(r)
            if j is None:
                continue
            n_ = r["notes"].lower()
            for col in cols(r):
                back = max(self.base(j, col) + 2.6, raceday.BACK_M.get(r["setback"], 2.0) + 1.3)
                if r["value"] != "cars":
                    x, y, z, t, f = self.pos(j, col, back)
                    if self.free(x, y, 2.4):
                        self.parked(x, y, z, t, f, "van", fwd=t)
                        cnt["vans"] = cnt.get("vans", 0) + 1
                    continue
                k_ = int(np.clip(raceday.head_count(r["notes"], 3), 1, 10))
                mtn_car = self.mtn_on and bool(self.in_mtn[j]) and (self.mtn.get("vehicles") or {}).get("enabled", True)
                if mtn_car:
                    # the Mountain (2023 film 1023.8 s, the Bungalow: "about 15 cars, vans and campers parked in the field
                    # behind the spectators"): the line stands behind the people, on the level
                    back = max(back, self.base(j, col) + float((self.mtn.get("vehicles") or {}).get("start_m", 14.0)))
                if re.search(r"bike|motorcycle", n_) and not re.search(r"\bcars?\b", n_):
                    x, y, z, t, f = self.pos(j, col, back - 1.0)
                    if self.free(x, y, 1.5):
                        self.bikes(x, y, z, t, f, k_)
                        cnt["bikes"] = cnt.get("bikes", 0) + k_
                    continue
                for k in range(k_):
                    x, y, z, t, f = self.pos(j, col, back + 0.6, (k - (k_ - 1) / 2) * 2.8)
                    if mtn_car:
                        for db_ in np.arange(0.0, float((self.mtn.get("vehicles") or {}).get("search_m", 0.0)) + 0.1, 3.0):
                            x, y, z, t, f = self.pos(j, col, back + 0.6 + db_, (k - (k_ - 1) / 2) * 2.8)
                            if self.free(x, y, 2.2) and self.level_ok(x, y, f, count=False):
                                break
                        else:
                            self.mstat["cars_not_level"] = self.mstat.get("cars_not_level", 0) + 1
                            continue
                    if self.free(x, y, 2.2):
                        self.parked(x, y, z, t, f, rr.choice(["saloon", "hatch", "hatch", "estate", "suv", "van"]), fwd=-f)
                        cnt["cars"] = cnt.get("cars", 0) + 1
        bz_ = self.busy_cfg()
        for r in self.film.unique("furniture", ("stand", "campsite"), dedupe=float(bz_.get("stand_dedupe_m", 80.0))):
            for col in cols(r):
                run = run_of(r, 15.0 if r["value"] == "stand" else 40.0)
                if len(run):
                    run = run[~sc.pit_rows[run] | np.array([r["value"] == "stand" and self.stand_pit_ok(int(k_), col) for k_ in run], bool)]
                if len(run) < 4 or self.taken[run, col].any():
                    continue                                    # a published spot has built it
                if r["value"] == "stand":
                    den = int(d.f_den[run, col].max())
                    n_ = self.stand(run, col, max(raceday.PER10[den], 3.0), 4)
                    self.groups.append(("film_stand", round(float(sc.st[run[len(run) // 2]]), 1), "LR"[col], n_, r["src"], r["notes"][:80]))
                else:
                    self.vehicles_area(run, col, "campsite")
                cnt[r["value"] + "s"] = cnt.get(r["value"] + "s", 0) + 1
                self.taken[run, col] = True
        self.fstat.update(cnt)

    # .............................................................. everyday life
    def house_cars(self):
        d, rr = self.d, self.rng
        h = self.c.get("house_cars") or {}
        n = 0
        for (i, col, depth) in getattr(d, "drives", []):
            if rr.random() > h.get("share", 0.65):
                continue
            x, y, z, t, f = self.pos(i, col, d.boundary(i, col) + depth + 3.1)
            if not self.free(x, y, 2.4):
                continue
            self.parked(x, y, z, t, f, rr.choice(["saloon", "hatch", "hatch", "estate", "suv", "suv", "van"]), fwd=-f)
            n += 1
        self.groups.append(("house_car", 0.0, "B", n, "rule", "on mapped-house drives"))

    def sheep(self):
        d, sc, rr = self.d, self.sc, self.rng
        s = self.c.get("sheep") or {}
        if not s.get("enabled", True):
            return
        ds = d.data_station()
        every = int(round(float(s.get("group_every_m", 140)) / d.step))
        n = 0
        for col in (0, 1):
            for j in range(int(rr.integers(0, every)), d.n, every):
                if not d.mountain[j] or rr.random() > s.get("share", 0.6):
                    continue
                if any(a <= ds[j] < b for a, b in s.get("skip", [])):
                    continue
                cx, cy, _, t, f = self.pos(j, col, rr.uniform(*s.get("from_edge_m", [18, 160])))
                if not self.free(cx, cy, 6.0):
                    continue
                for _ in range(int(rr.integers(*s.get("group_size", [2, 9])))):
                    x, y = cx + rr.normal(0, 5), cy + rr.normal(0, 5)
                    if not self.free(x, y, 1.0):
                        continue
                    z = float(d.surface(np.array([x]), np.array([y]))[0])
                    a = rr.uniform(0, 2 * math.pi)
                    r = np.array([math.cos(a), math.sin(a)])
                    k = int(rr.choice([0, 1, 2, 3, 0, 1, 2, 3, 4, 5]))
                    m = self.mesh("Livestock", x, y)
                    card(m, d.P, (x, y, z - 0.04), r, 1.5, 0.75, f"sheep{k}")
                    card(m, d.P, (x, y, z - 0.04), np.array([-r[1], r[0]]), 0.55, 0.75, f"sheep{k}")
                    n += 1
        self.groups.append(("sheep", 0.0, "B", n, "rule", "open Mountain, both sides"))

    def float_check(self, out: Path, tol=0.3):
        """The float measure (every build; Chris, 13 Dec 0.19.2 lap: "floating crowd at Kirk Michael"): everyone whose
        feet stand more than `tol` above the ground the build draws under them (Dressing.surface: terrain, verges and
        the course). Those on something drawn (a scaffold stand's tiers, the top of a spectator bank) are counted by
        support; any other is `unsupported` and listed in crowd_float_check.csv with its station, side and height."""
        sc = self.sc
        rows, by = [], {}
        if self.feet:
            xy = np.array([(x, y) for x, y, *_ in self.feet])
            i, o, _ = self.d.surface.station_offset(xy[:, 0], xy[:, 1])
            drawn = getattr(self, "sup_drawn", set())
            for k, (x, y, fz, gz, sup, tag) in enumerate(self.feet):
                up = fz - gz
                if sup.startswith("support_"):
                    # on a drawn support (lift_mode support): only if it was drawn under them, at their feet's height
                    on = self.sup_of.get(k)
                    g_ = self.sup.get(on) if on is not None else None
                    if on not in drawn or g_ is None or abs(fz + 0.03 - g_[2]) > 0.1:
                        sup = "unsupported_" + sup
                if up > tol:
                    by[sup] = by.get(sup, 0) + 1
                    rows.append((round(float(sc.st[i[k]]), 1), "L" if o[k] > 0 else "R", tag, sup, round(up, 2),
                                 round(float(abs(o[k]) - sc.half[i[k]]), 2)))
        with (out / "crowd_float_check.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["station_m", "side", "who", "held_up_by", "feet_above_ground_m", "beyond_road_edge_m"])
            w.writerows(sorted(rows))
        # every person placed (14 Dec, for the per-stretch counts against the films; review-v0.22.0 item 7)
        if self.feet:
            with (out / "crowd_people.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["station_m", "side", "who", "held_up_by", "film_seen", "beyond_road_edge_m", "feet_above_ground_m",
                            "head_clear_m", "top_above_road_m"])
                w.writerows(sorted((round(float(sc.st[i[k]]), 1), "L" if o[k] > 0 else "R", ft[5], ft[4],
                                    int(self.feet_seen[k]) if k < len(self.feet_seen) else 0,
                                    round(float(abs(o[k]) - sc.half[i[k]]), 2), round(ft[2] - ft[3], 2),
                                    *(self.vis[k] if k < len(self.vis) else ("", "")))
                                   for k, ft in enumerate(self.feet)))
            # the sight measure (review-v0.24.0 plan item 3): spectators whose card tops out under road + 0.9 m, and
            # whose head a rider cannot see
            cr_ = [v_ for v_, ft in zip(self.vis, self.feet) if ft[5] in ("crowd", "verge_seated", "stand", "pavement_film")]
            if cr_:
                self.dbg["sight_sunk_share_pct"] = round(100.0 * sum(1 for v_ in cr_ if v_[1] < 0.9) / len(cr_), 2)
                self.dbg["sight_hidden_share_pct"] = round(100.0 * sum(1 for v_ in cr_ if v_[0] < 0.0) / len(cr_), 2)
                print(f"crowd seen from the saddle (edges.sight {'on' if self.sight_on else 'off'}): {len(cr_)} spectators, "
                      f"card top under road + 0.9 m {self.dbg['sight_sunk_share_pct']} %, head hidden "
                      f"{self.dbg['sight_hidden_share_pct']} %; stepped forward {self.dbg.get('sight_stepped_forward', 0)}, "
                      f"hidden tries {self.dbg.get('sight_hidden_tries', 0)}")
        uns = sum(v for k_, v in by.items() if k_ not in ("stand", "bank", "support_bank", "support_staging", "support_step"))
        return {"people": len(self.feet), "over_m": tol, "by_support": by, "unsupported": uns}

    def film_top_up(self):
        """crowds.yaml film.cap.top_up (review-v0.25.0 delta 5, review-v0.26.0 finding 1: Governor's slope, Hillberry,
        28,600 L and the start's stretches stayed under 0.7 of the film's heads although there was room). After the spots,
        film_people and the film's stands: on every surveyed stretch of min_heads or more where a rider sees fewer than
        min_ratio times the film's heads, more film-seen people are tried along the same stretch (crowd_line, at the
        stretch's own class, place and set-back, behind the drawn edge as everyone else) until target_ratio times its heads
        are seen, `passes` times at most; never past the stretch's film.cap budget. Its own random generator, so the rest
        of the build draws as before. SEEN: the heads, places and stretches. ESTIMATED: the ratios.
        enabled: false (or CROWD_TOP_UP=0) = as staging-0.28."""
        cf = (((self.c.get("film") or {}).get("cap") or {}).get("top_up")) or {}
        fc = getattr(self, "fcap", None)
        if fc is None or not cf.get("enabled", False) or os.environ.get("CROWD_TOP_UP", "1") == "0":
            return
        import raceday
        sc = self.sc
        lo, tgt = float(cf.get("min_ratio", 0.8)), float(cf.get("target_ratio", 1.0))
        passes, min_h = int(cf.get("passes", 4)), float(cf.get("min_heads", 3.0))
        scale = float((self.c.get("film") or {}).get("density_scale", 1.0))
        pp = self.film.people()
        cell = (sc.st // raceday.CELL).astype(int)
        rng0, self.rng = self.rng, np.random.default_rng(int(self.c.get("seed", 2026)) + 41)

        def seen_(k_):
            return fc["visible"].get(k_, 0) if fc.get("count_visible") else fc["placed"].get(k_, 0)
        n_str, n_add = 0, 0
        for (sid, col), h in sorted(fc["heads"].items()):
            key = (sid, col)
            if h < min_h or seen_(key) >= lo * h:
                continue
            js = np.flatnonzero(fc["seg"][:, col] == sid)
            ents = [pp.get(("LR"[col], int(c_))) for c_ in np.unique(cell[js])]
            ents = [e for e in ents if e and e.get("den")]
            if not len(js) or not ents:
                continue
            e = max(ents, key=lambda e_: e_["den"])
            left0, v0 = fc["left"].get(key, 0), seen_(key)
            fc["left"][key] = min(left0, int(math.ceil(tgt * h - 1e-6)) - v0)
            kind = raceday.PLACE_KIND.get(e["place"], "bank")
            mr_ = float(((self.c.get("film") or {}).get("cap") or {}).get("max_ratio", 1.5))
            # seen_only (review-v0.31.0 finding 3: Ballaugh 28,020-28,039 L, one film head, 3 placed in a bank, none seen):
            # the top-up adds people a rider would see, so a try whose head is hidden is not drawn. false = as 0.32.0
            self._need_seen = bool(cf.get("seen_only", False))
            for _ in range(passes):
                if fc["left"][key] <= 0 or fc["placed"].get(key, 0) >= mr_ * h:
                    break                   # enough seen, or as many placed (seen or not) as the stretch's budget
                self.crowd_line(js, col, raceday.PER10[e["den"]] * scale, e["den"], kind, self.mix(kind),
                                bare_m=raceday.BACK_M.get(e["back"], 2.0), seen=True, place=e["place"])
            self._need_seen = False
            fc["left"][key] = left0 - (seen_(key) - v0)
            n_str += 1
            n_add += seen_(key) - v0
        n_floor = self._film_floor(cf.get("floor") or {}, fc, pp, cell, seen_)
        self.rng = rng0
        self.dbg["film_floor_seen"] = n_floor
        self.dbg["film_top_up_stretches"], self.dbg["film_top_up_seen"] = n_str, n_add
        print(f"film top-up (crowds.yaml film.cap.top_up): {n_str} stretches under {lo} x their heads, {n_add} more seen")

    def _film_floor(self, cf, fc, pp, cell, seen_):
        """crowds.yaml film.cap.top_up.floor (0.31, review-v0.29.0 finding 3: eight film stretches of 1.5-3.3 heads placed
        nobody in 0.29.0, e.g. Ballacraine 12,810 L "about 3 heads behind wall end", 2023 265 s). After the top-up's
        passes, a stretch of min_heads or more that a rider still sees nobody on gets its people one at a time, station by
        station along it in a shuffled order (then up to reach_m past either end, on the same side), each tried as any
        film-seen person (behind the drawn edge, on a support, stepped forward) until min(max_people, its heads rounded)
        are seen. The top-up's own random stream. SEEN: the stretch, its class, place and heads. ESTIMATED: the spots.
        Returns the people a rider sees that it added; 0 when off."""
        if not cf.get("enabled", False):
            return 0
        import raceday
        sc, d = self.sc, self.d
        pw = float(sc.c.get("pavement_width_m", 1.8))
        reach = int(round(float(cf.get("reach_m", 10.0)) / d.step))
        added = 0
        for (sid, col), h in sorted(fc["heads"].items()):
            key = (sid, col)
            if h < float(cf.get("min_heads", 1.0)) or seen_(key) > 0:
                continue
            js = np.flatnonzero(fc["seg"][:, col] == sid)
            ents = [pp.get(("LR"[col], int(c_))) for c_ in np.unique(cell[js])] if len(js) else []
            ents = [e for e in ents if e and e.get("den")]
            if not ents:
                continue
            e = max(ents, key=lambda e_: e_["den"])
            kind = raceday.PLACE_KIND.get(e["place"], "bank")
            pk = (self.c.get("kinds") or {}).get(kind, {})
            want = int(min(float(cf.get("max_people", 3)), max(1.0, round(h))))
            near = np.r_[np.arange(js.min() - reach, js.min()), np.arange(js.max() + 1, js.max() + reach + 1)]
            near = near[(near >= 0) & (near < d.n)]
            order = np.r_[self.rng.permutation(js), self.rng.permutation(near)].astype(int)
            self._seen, self._place_j = (True, kind, e["place"]), e["place"]
            # seen_only / obey_cap (review-v0.31.0 finding 3, plan 2): only people a rider sees are drawn, and never
            # more placed on the stretch than film.cap.max_ratio x its heads (the top-up's own budget). Off = as 0.31
            self._need_seen = bool(cf.get("seen_only", False))
            cap_n = float(((self.c.get("film") or {}).get("cap") or {}).get("max_ratio", 1.5)) * h \
                if cf.get("obey_cap", False) else 1e9
            got = 0
            for j in order:
                if got >= want or fc["placed"].get(key, 0) >= cap_n:
                    break
                if sc.pit_rows[j] or self.closed[j, col]:
                    continue
                p0 = self.people
                self._crowd_one(int(j), col, 0, None, max(int(e["den"]), 1), pk.get("setback_m", 1.0), pk.get("row_m", 0.9),
                                bool(sc.pav[j, col]), pw, raceday.BACK_M.get(e["back"], 2.0), self.mix(kind))
                if self.people > p0:
                    self._cap_take(key)
                    if self.vis and self.vis[-1][0] >= 0.0:
                        got += 1
            self._seen, self._place_j = None, None
            self._need_seen = False
            added += got
            self.dbg["film_floor_stretches"] = self.dbg.get("film_floor_stretches", 0) + (1 if got else 0)
            self.dbg["film_floor_still_none"] = self.dbg.get("film_floor_still_none", 0) + (0 if got else 1)
        print(f"film floor (crowds.yaml film.cap.top_up.floor): {added} seen added on stretches a rider saw nobody on")
        return added

    def film_cap_write(self, out: Path):
        """crowd_film_cap.csv (every build with film.cap): per surveyed stretch and side where the films saw people, the
        heads the film shows (SEEN, from the notes or the class), the film-seen people placed there (published spots and
        film_people) and their ratio, which film.cap.max_ratio bounds."""
        fc, sc = self.fcap, self.sc
        rows = []
        for (sid, col), h in sorted(self.fcap["heads"].items()):
            js = np.flatnonzero(fc["seg"][:, col] == sid)
            n_ = fc["placed"].get((sid, col), 0)
            r_ = self.film.rows[sid]
            v_ = fc["visible"].get((sid, col), 0)
            rows.append((round(float(sc.st[js[0]]), 1), round(float(sc.st[js[-1]]), 1), "LR"[col], r_["value"],
                         round(h, 1), n_, round(n_ / max(h, 1e-6), 2), r_["src"], (r_.get("notes") or "")[:80], v_,
                         round(v_ / max(h, 1e-6), 2)))
        with (out / "crowd_film_cap.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["from_station_m", "to_station_m", "side", "film_class", "film_heads", "people", "ratio", "source", "notes",
                        "visible_heads", "visible_ratio"])
            w.writerows(sorted(rows))
        tot_h = sum(r[4] for r in rows)
        tot_p = sum(r[5] for r in rows)
        worst = max((r[6] for r in rows), default=0.0)
        self.dbg["film_cap_heads"], self.dbg["film_cap_people"], self.dbg["film_cap_worst_ratio"] = round(tot_h), tot_p, worst
        print(f"film cap (crowds.yaml film.cap): {len(rows)} stretches the films saw people on, heads {tot_h:.0f}, "
              f"people placed there {tot_p} ({tot_p / max(tot_h, 1e-6):.2f} x), worst stretch {worst:.2f} x; "
              f"dropped {self.dbg.get('film_cap_dropped', 0)}; seated on the verge {self.dbg.get('verge_seated', 0)} "
              f"(not seated: " + ", ".join(f"{k_[11:]} {v_}" for k_, v_ in sorted(self.dbg.items()) if k_.startswith("verge_seat_")) + ")" +
              (f"; edge's near face where too narrow, quartiles {np.round(np.percentile(self._vs_near, [25, 50, 75]), 2).tolist()} m"
               if getattr(self, "_vs_near", None) else ""))
        # review-v0.31.0 tooling gap 1: a stretch placed far past its heads (film.cap.worst_warn x) is a build warning
        ww_ = float(((self.c.get("film") or {}).get("cap") or {}).get("worst_warn", 0) or 0)
        for r in (sorted(rows) if ww_ else []):
            if r[4] >= 1.0 and r[6] > ww_:
                print(f"WARNING film cap: stretch {r[0]:.0f}-{r[1]:.0f} {r[2]} placed {r[5]} for {r[4]:.1f} heads "
                      f"({r[6]:.2f} x, over film.cap.worst_warn {ww_:g} x)")
        # review-v0.26.0 finding 1: a film stretch with 5+ heads where a rider sees nobody is a build warning
        blind = [r for r in rows if r[4] >= 5.0 and r[9] == 0]
        self.dbg["film_cap_blind_stretches"] = len(blind)
        self.dbg["film_cap_blind_heads"] = round(sum(r[4] for r in blind), 1)
        for r in sorted(blind):
            print(f"WARNING film stretch {r[0]:.0f}-{r[1]:.0f} {r[2]} ({r[3]}, {r[7]}): {r[4]:.0f} heads in the film, "
                  f"{r[5]} placed, none seen from the saddle")

    # .............................................................. run
    def build(self, out: Path, race_day: bool):
        if not self.c.get("enabled", True):
            # every person, marshal, campsite, car park, parked or drive car, flag, bunting, gazebo and spectator bank
            # off (Chris, 15 Dec 2026: "not adding any immersion due to their low quality"); the sheep are not race-day
            # life and stay unless sheep.keep_when_off is false
            if not (self.c.get("sheep") or {}).get("keep_when_off", True):
                return {}
            self.sheep()
            with (out / "life_items.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["what", "station_m", "side", "count", "source", "notes"])
                w.writerows(self.groups)
            return {"people": 0, "sheep": sum(r[3] for r in self.groups if r[0] == "sheep")}
        self.d.build_edges()                 # every edge drawn so far (scenery, front gardens, race-day boards)
        self.film_cap_setup()
        if race_day:
            self.spots(out)
            if self.film_on:
                self.film_people()
            self.background()
            self.marshals()
            if self.film_on:
                self.film_extras()
                self.film_top_up()
                print("people and race-day life from the films: " + ", ".join(f"{k_} {v}" for k_, v in sorted(self.fstat.items())))
        if self.sup_of:
            self.dbg["support_m"] = self.draw_supports()
            with (out / "crowd_supports.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["from_station_m", "to_station_m", "side", "support", "length_m", "people_on", "edge_height_m",
                            "top_above_edge_foot_m", "depth_m", "notes"])
                w.writerows(sorted(self.sup_rows))
            self.dbg["support_runs"] = getattr(self, "sup_runs", 0)
            print(f"crowd supports (lift_mode support): {len(self.sup_of)} film-seen people on drawn supports, "
                  f"{self.dbg['support_runs']} runs, metres {self.dbg['support_m']}, {self.dbg.get('support_tris', 0)} triangles; "
                  f"film-seen still hidden {self.dbg.get('hidden_film_seen', 0)} tries")
        if getattr(self, "fcap", None) is not None:
            self.film_cap_write(out)
        if self.mtn_on:
            print("mountain spectators (config mountain): " + (", ".join(f"{k_} {v}" for k_, v in sorted(self.mstat.items())) or "none"))
        self.house_cars()
        self.sheep()
        with (out / "life_items.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["what", "station_m", "side", "count", "source", "notes"])
            w.writerows(self.groups)
        chk = self.edge_check()
        if self.closed.any():
            print("closed to spectators (config closed): skipped " + ", ".join(f"{k_} {v}" for k_, v in sorted(self.shut_n.items())))
        with (out / "crowd_edge_check.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["station_m", "side", "who", "beyond_road_edge_m", "what"])
            w.writerows(getattr(self, "check_rows", []))
        flt = self.float_check(out)
        print("crowd float check (people with feet over 0.3 m above the ground drawn under them, by what holds them up): " +
              (", ".join(f"{k_} {v}" for k_, v in sorted(flt["by_support"].items())) or "none") +
              f"; unsupported {flt['unsupported']}")
        print("crowd behind the edge (people / in front of the edge / no edge and under 4 m from the road): " +
              "; ".join(f"{t_} {v['people']} / {v['in_front_of_edge']} / {v['no_edge_within_4m_of_road']} ({v['share_pct']} %)"
                        for t_, v in chk.items()))
        return {"people": self.people, "spots": len(self.spot_rows), "no_room": self.dbg.get("no_room", 0),
                "edge_check": chk, "float_check": flt, "closed_skipped": dict(self.shut_n), "mountain": dict(self.mstat), **{k_: v for k_, v in self.dbg.items() if k_ != "no_room"},
                **{g: sum(r[3] for r in self.groups if r[0] == g) for g in ("house_car", "sheep", "car_park", "campsite")}}
