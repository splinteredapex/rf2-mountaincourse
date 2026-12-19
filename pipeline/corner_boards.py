"""The TT course's corner name boards: where they stand (data/corner_boards.csv) and what they look like.

Chris, 13 Dec 2026: "start placing the corner name boards around the course (in accurate places). It's always an
orange background, a depiction of the corner in white, the corner name, and the TT logo at the top." His photo of the
MD'S board and the IoMTT official shop's replicas give the design (2024 onward), top to bottom on a tall board:
  navy band with the TT logo (19 %), white band with the name in navy capitals (11 %), the orange panel with the road
  drawn as a white ribbon, two lanes with a thin orange divider and a thin yellow line outside (59 %), navy foot with
  MOUNTAIN COURSE in orange and EST. 1911 (10 %). Board 0.68 x 2.0 m (the shop boards' 1 : 2.94; Chris's photo
  about 2.0 m tall), one round post behind it (2025 onboard at Brandish), foot about 0.8 m up.

The road sketch: from the official board where the shop sells it (data/corner_board_sketches.csv, traced by
tools/corner_board_trace.py; Chris: "Don't invent the corner sketch ... They can be researched on the official
website"); otherwise from our centre line through the corner, marked ESTIMATED in build/<section>/corner_boards.csv.

Branding: the TT logo and the board design are reproduced under the project's branding exception (CLAUDE.md; Chris
has permission). The logo is assets/branding/tt.png (the official vector, see assets/branding/SOURCES.md); every
other mark is drawn here.

Drawing: one atlas (build/<section>/corner_board_atlas.png -> corner_boards.dds, material `corner_boards`, cut-out
for the rounded corners); each board is one quad each side (front face, grey back) in the Signs object of its chunk
(not collidable), and a steel post in the Poles object (collidable, as lamp posts). About 20 triangles a board.
Knobs: config/signs.yaml `tt_corner_boards`.
"""
from __future__ import annotations
import csv
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from sign_faces import font, HEAVY

MATERIAL = "corner_boards"
KIND = "Signs"
ROOT = Path(__file__).resolve().parents[1]
SS = 3                                     # supersampling when drawing a board

DEFAULTS = dict(
    enabled=True, estimated=True, width_m=0.68, height_m=2.0, foot_m=0.8, offset_m=1.5, toe_in_deg=8.0,
    px_per_m=160, atlas_px=2048, post_m=0.076,
    bands=[0.193, 0.109, 0.591, 0.104],                      # navy top, white name band, orange panel, navy foot
    navy=[36, 48, 118], orange=[240, 106, 22], line=[250, 162, 30], white=[236, 238, 236], divider=[226, 84, 12],
    back=[132, 136, 138], ribbon=dict(lane=0.087, divider=0.014, gap=0.012, line=0.0165),
    age=dict(fade=[0.03, 0.09], dirt=[0.06, 0.18], dirt_h=0.16),
)


def cfg_of(signs_cfg: dict) -> dict:
    c = dict(DEFAULTS)
    c.update(signs_cfg.get("tt_corner_boards") or {})
    return c


# ---------------------------------------------------------------------------- the road sketches
def load_sketches(root: Path) -> dict:
    """data/corner_board_sketches.csv -> {board name as written: dict(points, ribbon_w, features, url)}."""
    p = root / "data/corner_board_sketches.csv"
    out = {}
    if not p.exists():
        return out
    for r in csv.DictReader(p.open(encoding="utf-8")):
        pts = [tuple(float(v) for v in q.split(":")) for q in r["points"].split()]
        out[r["board"].strip().upper()] = dict(points=pts, ribbon_w=float(r["ribbon_w"]), features=r["features"] or "",
                                               url=r["product_url"], aspect=float(r["panel_aspect"]))
    return out


def centreline_sketch(sc, i_from, i_corner, aspect, before_m=100.0, after_m=100.0, ribbon_w=0.185, curv=None):
    """ESTIMATED road sketch from our centre line: the course from before_m before the corner's sharpest point (the
    tightest curvature within 60 m before and 150 m after the corner's station) to after_m past it, turned so the
    approach runs up from the bottom of the panel, scaled to fit (x 0..1, y 0..1, y down)."""
    n = len(sc.st)
    step = float(np.median(np.diff(sc.st)))
    if curv is not None:
        look = (np.arange(i_corner - int(60 / step), i_corner + int(150 / step))) % n
        i_corner = int(look[int(np.argmax(np.abs(curv[look])))])
    a = int(round(before_m / step))
    b = int(round(after_m / step))
    idx = (np.arange(i_corner - a, i_corner + b + 1)) % n
    p = np.c_[sc.pe[idx], sc.pn[idx]].astype(float)
    k = max(2, int(25 / step))
    t0 = p[min(k, len(p) - 1)] - p[0]
    t0 /= np.hypot(*t0) + 1e-9
    right = np.array([t0[1], -t0[0]])
    x = (p - p[0]) @ right
    y = (p - p[0]) @ t0
    # smooth: the boards show a stylised curve, not every kink
    w = max(3, int(15 / step)) | 1
    x = np.convolve(np.pad(x, w // 2, mode="edge"), np.ones(w) / w, "valid")
    y = np.convolve(np.pad(y, w // 2, mode="edge"), np.ones(w) / w, "valid")
    margin = 0.5 * ribbon_w + 0.06
    span_x = max(x.max() - x.min(), 1e-6)
    span_y = max(y.max() - y.min(), 1e-6)
    s = min((1 - 2 * margin) / span_x, aspect / span_y)       # panel units: width 1, height `aspect`
    X = 0.5 - s * (x.max() + x.min()) / 2 + s * x
    Y = (aspect - s * (y - y.min())) / aspect
    pts = list(zip(X, Y))
    # carry the far end on to the panel's edge, as the real boards' roads run off it
    d = np.array(pts[-1]) - np.array(pts[-4])
    d /= np.hypot(*d) + 1e-9
    q = np.array(pts[-1])
    for _ in range(200):
        if not (0 <= q[0] <= 1 and 0 <= q[1] <= 1):
            break
        q = q + d * 0.01
        pts.append(tuple(q))
    pts.insert(0, (pts[0][0], 1.02))
    return [(round(float(u), 4), round(float(v), 4)) for u, v in pts[::max(1, len(pts) // 60)]]


def parse_turns(spec):
    """data/corner_board_audit.csv `sketch_turns`: bends in order, each L or R, its turn in degrees and optionally its
    tightness (radius in metres) after a slash, e.g. "R90/25" or "L35 R60". Returns [(signed turn rad, radius m or None)]
    (+ = left) or None when empty."""
    out = []
    for tok in (spec or "").replace(",", " ").split():
        tok = tok.strip().upper()
        if not tok or tok[0] not in "LR":
            continue
        deg, _, rad = tok[1:].partition("/")
        a = math.radians(float(deg)) * (1 if tok[0] == "L" else -1)
        out.append((a, float(rad) if rad else None))
    return out or None


def corner_turns(sc, i_corner, before_m=90.0, after_m=110.0, curv=None, min_turn_deg=12.0, max_r=250.0):
    """The bends of our centre line round a corner, as a board draws them: [(signed turn rad, tightest radius m)] in
    order (+ = left). The heading is smoothed over 30 m first (the boards show a stylised road, not every kink); a bend is
    a run turning one way tighter than max_r; runs of one sense less than 20 m apart are one bend; bends turning less
    than min_turn_deg are left out (they show as straight road)."""
    n = len(sc.st)
    step = float(np.median(np.diff(sc.st)))
    if curv is not None:
        look = (np.arange(i_corner - int(60 / step), i_corner + int(150 / step))) % n
        i_corner = int(look[int(np.argmax(np.abs(curv[look])))])
    idx = (np.arange(i_corner - int(round(before_m / step)), i_corner + int(round(after_m / step)) + 1)) % n
    p = np.c_[sc.pe[idx], sc.pn[idx]].astype(float)
    d = np.diff(p, axis=0)
    hd = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    w = max(3, int(30 / step)) | 1
    hd = np.convolve(np.pad(hd, w // 2, mode="edge"), np.ones(w) / w, "valid")
    k = np.gradient(hd, step)
    sgn = np.where(np.abs(k) > 1.0 / max_r, np.sign(k), 0.0)
    runs = []
    j = 0
    while j < len(sgn):
        if sgn[j] == 0:
            j += 1
            continue
        e = j
        while e + 1 < len(sgn) and sgn[e + 1] == sgn[j]:
            e += 1
        if runs and runs[-1][2] == sgn[j] and (j - runs[-1][1]) * step < 20.0:
            runs[-1][1] = e
        else:
            runs.append([j, e, sgn[j]])
        j = e + 1
    out = []
    for a, b, _ in runs:
        turn = float(hd[min(b + 1, len(hd) - 1)] - hd[a])
        if abs(math.degrees(turn)) >= min_turn_deg:
            out.append((turn, float(1.0 / max(np.abs(k[a:b + 1]).max(), 1e-6))))
    if not out:                                      # a fast corner: its sharpest stretch, as one bend (never a bare straight)
        j = int(np.argmax(np.abs(k)))
        lo, hi = max(0, j - int(40 / step)), min(len(hd) - 1, j + int(40 / step))
        out.append((float(hd[hi] - hd[lo]), float(1.0 / max(abs(k[j]), 1e-6))))
    return out


def schematic_sketch(turns, aspect, ribbon_w=0.185, lead=1.0, tail=1.0, gap=0.35, r_scale=1.0 / 70.0, r_min=0.12,
                     r_max=1.1, max_turn_deg=150.0, min_turn_deg=0.0):
    """A simplified road for the board (0.29, review-v0.27.0 finding 9): a straight lead up from the bottom of the panel,
    each bend as one circular arc turning its own way and angle (clamped to max_turn_deg, so a corner never draws as a
    hairpin unless it is one), its radius in panel units from the bend's real tightness (radius_m * r_scale, kept within
    r_min..r_max: a tight corner a sharp bend, a fast one a sweep), straights of `gap` between bends and a tail. Fitted to
    the panel as centreline_sketch is (x 0..1, y 0..1, y down), the far end carried on to the panel's edge."""
    x, y, h = 0.0, 0.0, math.pi / 2                  # up the panel
    pts = [(x, y)]

    def straight(L):
        nonlocal x, y
        for _ in range(8):
            x += math.cos(h) * L / 8
            y += math.sin(h) * L / 8
            pts.append((x, y))

    straight(lead)
    for q, (a, r_m) in enumerate(turns):
        a = math.copysign(min(max(abs(a), math.radians(min_turn_deg)), math.radians(max_turn_deg)), a)
        r = float(np.clip((r_m if r_m else 40.0) * r_scale, r_min, r_max))
        nseg = max(6, int(abs(math.degrees(a)) / 6))
        for _ in range(nseg):
            h += a / nseg
            x += math.cos(h) * r * abs(a) / nseg
            y += math.sin(h) * r * abs(a) / nseg
            pts.append((x, y))
        if q < len(turns) - 1:
            straight(gap)
    straight(tail)
    P = np.array(pts)
    xs, ys = P[:, 0], P[:, 1]                         # ys up the panel
    margin = 0.5 * ribbon_w + 0.06
    span_x = max(xs.max() - xs.min(), 1e-6)
    span_y = max(ys.max() - ys.min(), 1e-6)
    s = min((1 - 2 * margin) / span_x, (aspect - 2 * margin) / span_y)
    X = 0.5 - s * (xs.max() + xs.min()) / 2 + s * xs
    off = (aspect - s * span_y) / 2                   # centred up and down; the lead is carried down to the foot
    Y = (aspect - off - s * (ys - ys.min())) / aspect
    pts = list(zip(X, Y))
    d = np.array(pts[-1]) - np.array(pts[-3])
    d /= np.hypot(*d) + 1e-9
    q = np.array(pts[-1])
    for _ in range(200):
        if not (0 <= q[0] <= 1 and 0 <= q[1] <= 1):
            break
        q = q + d * 0.01
        pts.append(tuple(q))
    pts.insert(0, (pts[0][0], 1.02))
    out = pts[::max(1, len(pts) // 80)]
    if out[-1] != pts[-1]:
        out.append(pts[-1])
    return [(round(float(u), 4), round(float(v), 4)) for u, v in out]


# ---------------------------------------------------------------------------- the face
_LOGO = None


def _logo():
    global _LOGO
    if _LOGO is None:
        p = ROOT / "assets/branding/tt.png"
        _LOGO = Image.open(p).convert("RGBA") if p.exists() else False
    return _LOGO


def _fit_text(d, text, names, box, fill, max_cap):
    """Centred text in box (x0, y0, x1, y1), capitals up to max_cap px high, shrunk to fit the width; two lines
    when one would be too small."""
    x0, y0, x1, y1 = box
    W = x1 - x0

    def size_for(lines, cap):
        f = font(names, int(cap * 1.38))
        return f, max(f.getlength(l) for l in lines)

    best = None
    for lines in ([text], _split(text)):
        if lines is None:
            continue
        cap = max_cap if len(lines) == 1 else max_cap * 0.72
        f, w = size_for(lines, cap)
        if w > W:
            cap *= W / w
            f, w = size_for(lines, cap)
        if best is None or cap > best[1] * 1.15:
            best = (lines, cap, f)
    lines, cap, f = best
    lh = cap * 1.35
    top = (y0 + y1) / 2 - lh * len(lines) / 2 + (lh - cap) / 2
    for j, l in enumerate(lines):
        bb = f.getbbox(l)
        d.text(((x0 + x1) / 2 - (bb[0] + bb[2]) / 2, top + j * lh - bb[1]), l, font=f, fill=tuple(fill) + (255,))


def _split(text):
    words = text.split()
    if len(words) < 2:
        return None
    best = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
    return [" ".join(words[:best]), " ".join(words[best:])]


def style_of(c: dict) -> str:
    """tt_corner_boards.style: 2023 (the boards the onboard films show; default) or 2024 (the refreshed navy design)."""
    return str(c.get("style", "2023"))


def _draw_tt(d, box, fill):
    """Our own plain "TT" lettering (not the official logo artwork): two heavy capitals, slanted by drawing them on a
    sheared baseline, centred in box."""
    x0, y0, x1, y1 = box
    cap = (y1 - y0) * 0.62
    f = font(HEAVY, int(cap * 1.38))
    bb = f.getbbox("TT")
    w = bb[2] - bb[0]
    if w > (x1 - x0) * 0.62:
        f = font(HEAVY, int(cap * 1.38 * (x1 - x0) * 0.62 / w))
        bb = f.getbbox("TT")
        w = bb[2] - bb[0]
    d.text(((x0 + x1) / 2 - w / 2 - bb[0], (y0 + y1) / 2 - (bb[1] + bb[3]) / 2), "TT", font=f, fill=tuple(fill) + (255,))


def _draw_emblem(d, box, fill):
    """Molyneux's red-topped board: a white emblem in the top band, drawn as a plain ring with a dot (our own; the film
    shows a white mark too small to read)."""
    x0, y0, x1, y1 = box
    r = min(x1 - x0, y1 - y0) * 0.30
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=tuple(fill) + (255,), width=max(2, int(r * 0.28)))
    d.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3], fill=tuple(fill) + (255,))


def draw_board(name, sketch, c, w_px, h_px, seed=0, features="", top=""):
    """One board face, RGBA, w_px x h_px. sketch: points (x, y) in the panel, 0..1, y down; ribbon width in sketch.
    style 2023 (c["style"]): black top band with our own white TT lettering, white name band with black capitals, the
    orange panel, a white foot with a chequered strip; top "red_emblem" (a row's `top`): red top band, white emblem.
    style 2024: the navy design with the TT logo and MOUNTAIN COURSE foot (as 0.27)."""
    if style_of(c) == "2023":
        return _draw_2023(name, sketch, c, w_px, h_px, seed, features, top)
    W, H = w_px * SS, h_px * SS
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    navy, orange, white = tuple(c["navy"]), tuple(c["orange"]), tuple(c["white"])
    b = np.cumsum([0.0] + list(c["bands"]))
    b = b / b[-1] * H
    r = int(W * 0.025)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=r, fill=navy + (255,))
    d.rectangle([0, b[1], W - 1, b[2]], fill=white + (255,))
    d.rectangle([0, b[2], W - 1, b[3]], fill=orange + (255,))
    # the TT logo, centred in the top band
    lg = _logo()
    if lg:
        lw = int(W * 0.74)
        lh = int(lw * lg.size[1] / lg.size[0])
        if lh > (b[1] - b[0]) * 0.62:
            lh = int((b[1] - b[0]) * 0.62)
            lw = int(lh * lg.size[0] / lg.size[1])
        im = lg.resize((lw, lh), Image.LANCZOS)
        img.alpha_composite(im, (int((W - lw) / 2), int((b[0] + b[1]) / 2 - lh / 2)))
    # the name, navy capitals on the white band
    _fit_text(d, name, HEAVY, (W * 0.07, b[1], W * 0.93, b[2]), navy, (b[2] - b[1]) * 0.36)
    pan = _panel(sketch, c, W, int(b[3] - b[2]), features)
    img.alpha_composite(pan, (0, int(b[2])))
    # the foot: MOUNTAIN COURSE in orange, EST. 1911 beneath
    fh = b[4] - b[3]
    _fit_text(d, "MOUNTAIN COURSE", HEAVY, (W * 0.12, b[3] + fh * 0.12, W * 0.88, b[3] + fh * 0.62), orange, fh * 0.26)
    _fit_text(d, "EST. 1911", HEAVY, (W * 0.3, b[3] + fh * 0.60, W * 0.7, b[3] + fh * 0.90), orange, fh * 0.13)
    # keep the rounded outline
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=r, fill=255)
    img.putalpha(mask)
    img = img.resize((w_px, h_px), Image.LANCZOS)
    return _age(img, c, seed)


def _panel(sketch, c, W, PH_, features=""):
    """The orange panel with the road ribbon, W x PH_ px (supersampled)."""
    orange = tuple(c["orange"])
    pan = Image.new("RGBA", (W, PH_), orange + (255,))
    pd = ImageDraw.Draw(pan)
    PW, PH = pan.size
    pts = [(x * PW, y * PH) for x, y in sketch["points"]]
    if len(pts) > 4:                           # the road runs on off the panel at both ends, as on the real boards
        Q = np.array(pts)
        for end, nxt in ((0, 3), (-1, -4)):
            dv = Q[end] - Q[nxt]
            dv /= np.hypot(*dv) + 1e-9
            q = tuple(Q[end] + dv * 0.25 * PW)
            pts = [q] + pts if end == 0 else pts + [q]
    rb = c["ribbon"]
    lane, div, gap, line = (rb["lane"] * PW, rb["divider"] * PW, rb["gap"] * PW, rb["line"] * PW)
    k_ = sketch.get("ribbon_w", 2 * rb["lane"] + rb["divider"]) / (2 * rb["lane"] + rb["divider"])
    lane, div = lane * k_, div * k_
    core = 2 * lane + div
    feats = dict(f.split(":", 1) for f in (features or "").split() if ":" in f)
    if "chequers" in feats:                   # the Grandstand board: chequered bands either side of the straight
        y0f, y1f = (float(v) for v in feats["chequers"].split(":"))
        y0, y1 = y0f * PH, y1f * PH
        sq = (y1 - y0) / 2
        for side in (0, 1):
            xs = np.arange(0, PW * 0.34, sq) if side == 0 else np.arange(PW, PW * 0.66, -sq) - sq
            for jx, x_ in enumerate(xs):
                for jy in range(2):
                    if (jx + jy) % 2 == 0:
                        pd.rectangle([x_, y0 + jy * sq, x_ + sq, y0 + (jy + 1) * sq], fill=tuple(c["line"]) + (255,))
    for width, col in ((core + 2 * (gap + line), c["line"]), (core + 2 * gap, c["orange"]), (core, c["white"]),
                       (div, c["divider"])):
        pd.line(pts, fill=tuple(col) + (255,), width=max(1, int(round(width))), joint="curve")
        rad = width / 2                        # round the bends where PIL's joints leave notches
        for (x, y) in pts[1:-1]:
            pd.ellipse([x - rad, y - rad, x + rad, y + rad], fill=tuple(col) + (255,))
    if "bridge" in feats:                     # Ballaugh: the bridge's parapets as angled ticks either side
        y0f, y1f = (float(v) for v in feats["bridge"].split(":"))
        P = np.array(pts)
        for yf in (y0f, y1f):
            k = int(np.argmin(np.abs(P[:, 1] - yf * PH)))
            cx, cy = P[k]
            for sgn in (-1, 1):                # a short rail beside the road and a splay away from it
                x0 = cx + sgn * (core / 2 + gap + line + PW * 0.06)
                x1 = x0 + sgn * PW * 0.09
                dy = PH * 0.045 if yf == y0f else -PH * 0.045
                pd.line([(x1, cy - dy), (x0, cy), (x0, cy + dy)], fill=tuple(c["line"]) + (255,),
                        width=max(2, int(line * 1.4)), joint="curve")
    return pan


def _draw_2023(name, sketch, c, w_px, h_px, seed, features, top):
    s23 = c.get("style_2023") or {}
    W, H = w_px * SS, h_px * SS
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    black = tuple(s23.get("black", [24, 24, 26]))
    white = tuple(c["white"])
    red_top = top == "red_emblem"
    topc = tuple(s23.get("red", [190, 34, 38])) if red_top else black
    b = np.cumsum([0.0] + list(s23.get("bands", [0.17, 0.10, 0.65, 0.08])))
    b = b / b[-1] * H
    r = int(W * 0.025)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=r, fill=white + (255,))
    d.rectangle([0, 0, W - 1, b[1]], fill=topc + (255,))
    if red_top:
        _draw_emblem(d, (0, b[0], W, b[1]), white)
    else:
        _draw_tt(d, (W * 0.1, b[0], W * 0.9, b[1]), white)
    _fit_text(d, name, HEAVY, (W * 0.07, b[1], W * 0.93, b[2]), black, (b[2] - b[1]) * 0.36)
    img.alpha_composite(_panel(sketch, c, W, int(b[3] - b[2]), features), (0, int(b[2])))
    # the foot: white, with one row of black and white chequers across it
    fh = b[4] - b[3]
    sq = fh * 0.42
    y0 = b[3] + (fh - sq) / 2
    for j, x_ in enumerate(np.arange(0, W, sq)):
        if j % 2 == 0:
            d.rectangle([x_, y0, x_ + sq, y0 + sq], fill=black + (255,))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=r, fill=255)
    img.putalpha(mask)
    img = img.resize((w_px, h_px), Image.LANCZOS)
    return _age(img, c, seed)


def _age(img, c, seed):
    """A little weather: the print fades towards grey, road dirt creeps up from the foot (Chris: ageing on everything)."""
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(float)
    rgb, al = a[..., :3], a[..., 3:]
    H, W = rgb.shape[:2]
    f = rng.uniform(*c["age"]["fade"])
    grey = rgb.mean(axis=2, keepdims=True)
    rgb = rgb * (1 - f) + (0.55 * grey + 0.45 * 200) * f
    dh = int(H * c["age"]["dirt_h"])
    if dh > 2:
        ramp = np.linspace(0, 1, dh)[:, None] ** 2
        noise = rng.random((dh, W))
        noise = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), float) / 255
        amt = rng.uniform(*c["age"]["dirt"]) * ramp * (0.6 + 0.8 * noise)
        dirt = np.array([92, 82, 62], float)
        rgb[-dh:] = rgb[-dh:] * (1 - amt[..., None]) + dirt * amt[..., None]
    speck = rng.random((H, W)) < 0.004
    rgb[speck] *= 0.85
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8), "RGBA")


# ---------------------------------------------------------------------------- the atlas
class Atlas:
    """A grid of equal cells, one board each, plus one grey cell for the backs."""

    def __init__(self, n, c):
        self.c = c
        side = int(c["atlas_px"])
        ppm = float(c["px_per_m"])
        while True:
            self.w = int(round(c["width_m"] * ppm))
            self.h = int(round(c["height_m"] * ppm))
            self.cw, self.ch = self.w + 8, self.h + 8
            self.cols, self.rows = side // self.cw, side // self.ch
            if self.cols * self.rows >= n + 1 or ppm < 40:
                break
            ppm *= 0.92
        self.ppm = ppm
        self.img = np.zeros((side, side, 4), np.uint8)
        self.next = 0
        self.uvs = {}
        self.back = self.add_tile(np.dstack([np.full((self.h, self.w, 3), c["back"], np.uint8), np.full((self.h, self.w), 255, np.uint8)]))

    def add_tile(self, a):
        k = self.next
        self.next += 1
        cx, cy = (k % self.cols) * self.cw + 4, (k // self.cols) * self.ch + 4
        self.img[cy:cy + self.h, cx:cx + self.w] = a
        # bleed the edge colours into the gutter so mip maps do not pick up black
        self.img[cy - 4:cy, cx:cx + self.w, :3] = a[:1, :, :3]
        self.img[cy + self.h:cy + self.h + 4, cx:cx + self.w, :3] = a[-1:, :, :3]
        self.img[cy - 4:cy + self.h + 4, cx - 4:cx, :3] = self.img[cy - 4:cy + self.h + 4, cx:cx + 1, :3]
        self.img[cy - 4:cy + self.h + 4, cx + self.w:cx + self.w + 4, :3] = self.img[cy - 4:cy + self.h + 4, cx + self.w - 1:cx + self.w, :3]
        S = self.img.shape[0]
        return ((cx + 0.5) / S, 1 - (cy + self.h - 0.5) / S, (cx + self.w - 0.5) / S, 1 - (cy + 0.5) / S)

    def save(self, folder: Path):
        used = (self.next + self.cols - 1) // self.cols * self.ch
        side = self.img.shape[0]
        h = 1 << max(6, int(math.ceil(math.log2(max(used, 1)))))
        img = self.img[:min(h, side)]
        # transparent texels take their neighbours' colour, so the cut-out edge stays clean
        rgb = img[..., :3].astype(float)
        a = img[..., 3] > 0
        for _ in range(3):
            sh = [np.roll(np.roll(rgb, dy, 0), dx, 1) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            sa = [np.roll(np.roll(a, dy, 0), dx, 1) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            num = sum(s * m[..., None] for s, m in zip(sh, sa))
            cnt = sum(m.astype(float) for m in sa)
            fill = (~a) & (cnt > 0)
            rgb[fill] = num[fill] / cnt[fill][:, None]
            a = a | fill
        img = img.copy()
        img[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
        folder.mkdir(parents=True, exist_ok=True)
        Image.fromarray(img, "RGBA").save(folder / "corner_board_atlas.png")
        # uvs were computed against the full square: rescale v to the cropped height
        k = side / img.shape[0]
        self.uvs = {key: (u0, 1 - (1 - v0) * k, u1, 1 - (1 - v1) * k) for key, (u0, v0, u1, v1) in self.uvs.items()}
        self.back = (self.back[0], 1 - (1 - self.back[1]) * k, self.back[2], 1 - (1 - self.back[3]) * k)
        return img.shape


# ---------------------------------------------------------------------------- placing them
FILM_VERDICTS = ("keep", "add")


def load_rows(root: Path, c: dict):
    """The boards to place, as dicts with the columns of data/corner_boards.csv; None if the file is missing.

    mode film (14 Dec 2026, docs/sign-audit.md "TT corner boards"): the rows of data/corner_board_audit.csv whose
    verdict is keep (a board of data/corner_boards.csv that an onboard film shows, moved to the station and side the film
    gives) or add (a board the films show that the csv lacked); station_m and side there are the film's. Every other row
    of the csv is dropped. mode rule: data/corner_boards.csv as it stands (the build before the audit), where
    `estimated: false` keeps its SEEN rows only."""
    if str(c.get("mode", "rule")).lower() == "film":
        path = root / (c.get("audit_csv") or "data/corner_board_audit.csv")
        if not path.exists():
            return None
        return [r for r in csv.DictReader(path.open(encoding="utf-8"))
                if (r.get("verdict") or "").strip().lower() in FILM_VERDICTS]
    path = root / "data/corner_boards.csv"
    if not path.exists():
        return None
    return [r for r in csv.DictReader(path.open(encoding="utf-8"))
            if r["status"].upper() == "SEEN" or c.get("estimated", True)]


def run(signs, lay):
    """Place the boards of data/corner_boards.csv (called from signs.Signs.course_boards). Returns stats."""
    import street_furniture as sf
    sc, P = signs.sc, signs.P
    c = cfg_of(signs.c)
    stats = {}
    if not c.get("enabled", True):
        return stats
    root = getattr(sc, "work", sc.root)
    board_rows = load_rows(root, c)
    if board_rows is None:
        return stats
    sketches = load_sketches(root)
    rows = []
    for r in board_rows:
        i = signs.row_of(float(r["station_m"]))
        if i is None:
            continue
        ic = signs.row_of(float(r["corner_station_m"])) if (r.get("corner_station_m") or "").strip() else None
        rows.append((i, ic, r))
    if not rows:
        return stats
    atlas = Atlas(len(rows), c)
    panel_aspect = c["bands"][2] / sum(c["bands"]) * c["height_m"] / c["width_m"]
    log = []
    for n, (i, ic, r) in enumerate(rows):
        name = r["name"].strip()
        key = (r.get("sketch") or "centreline").strip().upper()
        if key != "CENTRELINE" and key in sketches:
            sk = sketches[key]
            sketch_src = f"IoMTT official shop, {sk['url']}"
        else:
            rw = 2 * c["ribbon"]["lane"] + c["ribbon"]["divider"]
            i_c = ic if ic is not None else signs.rows_ahead(i, 150)
            sch = c.get("schematic") or {}
            if sch.get("enabled", False):
                over = parse_turns(r.get("sketch_turns"))
                turns = over or corner_turns(sc, i_c, curv=signs.curv, min_turn_deg=float(sch.get("min_turn_deg", 12)),
                                             max_r=float(sch.get("max_radius_m", 250)))
                pts = schematic_sketch(turns, panel_aspect, ribbon_w=rw, r_scale=1.0 / float(sch.get("radius_m_per_unit", 70)),
                                       max_turn_deg=180.0 if over else float(sch.get("max_turn_deg", 150)),
                                       min_turn_deg=0.0 if over else float(sch.get("min_drawn_turn_deg", 30)))
                txt = " ".join(f"{'L' if a > 0 else 'R'}{abs(math.degrees(a)):.0f}/{rr:.0f}" if rr else
                               f"{'L' if a > 0 else 'R'}{abs(math.degrees(a)):.0f}" for a, rr in turns) or "straight"
                sketch_src = (f"ESTIMATED: simplified bend shape {txt} " +
                              ("(sketch_turns of the audit row, from the film)" if over else "(from our centre line)"))
            else:
                pts = centreline_sketch(sc, i, i_c, panel_aspect, curv=signs.curv)
                sketch_src = "ESTIMATED: our centre line through the corner (no official sketch found)"
            sk = dict(points=pts, ribbon_w=rw, features="")
        face = draw_board(name, sk, c, atlas.w, atlas.h, seed=sum(map(ord, name)) + n, features=sk.get("features", ""),
                          top=(r.get("top") or "").strip())
        uv = atlas.add_tile(np.asarray(face))
        atlas.uvs[n] = uv
        log.append([n, i, r, sketch_src])
    shape = atlas.save(signs.out)
    W, H = float(c["width_m"]), float(c["height_m"])
    tris = 0
    out_rows = []
    for n, i, r, sketch_src in log:
        side = 1 if r["side"].strip().upper().startswith("L") else -1
        t = np.array([sc.te[i], sc.tn[i]])
        lvec = np.array([sc.le[i], sc.ln[i]])
        off = float(r.get("offset_m") or c["offset_m"])
        xy = np.array([sc.pe[i], sc.pn[i]]) + lvec * side * (sc.half[i] + off + W / 2 * math.sin(math.radians(c["toe_in_deg"])))
        # face the oncoming rider, turned a little towards the road
        a = math.radians(c["toe_in_deg"]) * side
        f = -t
        f = np.array([f[0] * math.cos(a) - f[1] * math.sin(a), f[0] * math.sin(a) + f[1] * math.cos(a)])
        right = np.array([-f[1], f[0]])
        xy, moved = signs.off_road(xy, right, W, lvec * side, {"what": "tt_corner_board", "text": r["name"]})
        z = float(signs.surface(xy[0], xy[1])[0])
        z0 = z + float(r.get("foot_m") or c["foot_m"])
        mesh = lay.mesh(KIND, MATERIAL, xy[0], xy[1])
        A, B = xy - right * W / 2, xy + right * W / 2
        u0, v0, u1, v1 = atlas.uvs[n]
        mesh.face([P(*A, z0), P(*B, z0), P(*B, z0 + H), P(*A, z0 + H)], np.array([*f, 0.0]),
                  [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        A2, B2 = A - f * 0.012, B - f * 0.012
        bu0, bv0, bu1, bv1 = atlas.back
        mesh.face([P(*B2, z0), P(*A2, z0), P(*A2, z0 + H), P(*B2, z0 + H)], np.array([*(-f), 0.0]),
                  [(bu0, bv0), (bu1, bv0), (bu1, bv1), (bu0, bv1)])
        # one round post behind the board, collidable (Poles), from the ground to just under its top
        pc = xy - f * (0.012 + c["post_m"] / 2 + 0.01)
        sf._octo(lay, "steel_grey", pc[0], pc[1], z - 0.3, z0 + H * 0.92, c["post_m"] / 2, P=P, kind="Poles", sides=6)
        if hasattr(signs, "extra_posts"):
            signs.extra_posts.append((i, side, pc, z, z0 - z))
        tris += 4 + 6 * 2 + 4
        signs.log_extra.append(("tt_corner_board", i, side, 1, f"{r['status']} ({r['source']}); sketch: {sketch_src}", r["name"], ""))
        out_rows.append([f"{sc.st[i]:.0f}", f"{signs.s_map[i]:.0f}", r["side"], r["name"], r["status"], r["source"], sketch_src,
                         f"{moved:.2f}" if moved > 0.02 else ""])
    with (signs.out / "corner_boards.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["station_m", "map_station_m", "side", "name", "status", "placement_source", "sketch_source", "moved_off_road_m"])
        w.writerows(out_rows)
    stats.update(tt_corner_boards=len(log), tt_corner_boards_mode=str(c.get("mode", "rule")),
                 tt_corner_boards_style=style_of(c), tt_corner_boards_seen=sum(1 for _, _, r, _ in log if r["status"] == "SEEN"),
                 tt_corner_boards_shop_sketch=sum(1 for *_, s in log if s.startswith("IoMTT")),
                 tt_corner_boards_tris=tris, tt_corner_board_atlas=f"{shape[1]}x{shape[0]} at {atlas.ppm:.0f} px/m")
    return stats


def preview(root: Path, out: Path, names=None, c=None):
    """Draw boards without a build (for docs and checks): the shop boards and any names given, side by side."""
    c = c or cfg_of({})
    sk = load_sketches(root)
    names = names or list(sk)
    w, h = int(c["width_m"] * 200), int(c["height_m"] * 200)
    tiles = []
    for j, nme in enumerate(names):
        s = sk.get(nme.upper()) or dict(points=[(0.5, 1.02), (0.5, -0.02)], ribbon_w=0.188, features="")
        tiles.append(draw_board(nme, s, c, w, h, seed=j, features=s.get("features", "")))
    sheet = Image.new("RGB", ((w + 16) * len(tiles) + 16, h + 32), (90, 110, 90))
    for j, t in enumerate(tiles):
        sheet.paste(t, (16 + j * (w + 16), 16), t)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    return out


if __name__ == "__main__":
    import sys
    print(preview(ROOT, ROOT / "out/corner_boards/preview_shop.png", sys.argv[1:] or None))
