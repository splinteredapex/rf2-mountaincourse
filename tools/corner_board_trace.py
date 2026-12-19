"""Trace the road sketch of the official TT corner boards into data/corner_board_sketches.csv.

Chris, 13 Dec 2026: "Don't invent the corner sketch for the boards. They can be researched on the official website."
The IoMTT official shop (shop.iomttraces.com) sells replicas of some corner boards (metal signs) and pin badges of
others. Their product photographs are downloaded by hand into work/corner_boards/shop/ (git-ignored, never committed;
see docs/corner-boards.md for the fetch). This tool reads them as data, finds the board's orange panel, takes the white
road ribbon (two white lanes with a thin orange divider), closes it into one band, thins it to its centre line and
writes that line, normalised to the panel (x 0..1 left to right, y 0..1 top to bottom, the approach at the bottom),
with the ribbon's width. pipeline/corner_boards.py redraws the board from these numbers in our own drawing.

    python tools/corner_board_trace.py              # all boards in SHOP below, writes data/corner_board_sketches.csv
    python tools/corner_board_trace.py --check out/corner_boards   # also writes a trace overlay per board

Only numbers leave the image: the panel shape and the ribbon's centre line. The images stay in work/.
"""
from __future__ import annotations
import argparse
import csv
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SHOP_DIR = ROOT / "work/corner_boards/shop"
OUT = ROOT / "data/corner_board_sketches.csv"
BASE = "https://shop.iomttraces.com/products/"

# board name as written | product handle | image file (flat, straight-on shot) | how to trace | features
SHOP = [
    ("HAIRPIN", "tt-races-hairpin-metal-sign-orange", "S003195E-0090-IOM_2.jpg", "skeleton", ""),
    ("BUNGALOW", "tt-races-bungalow-metal-sign-orange", "S003189E-0090-IOM_2.jpg", "skeleton", ""),
    ("GLEN HELEN", "tt-races-glen-helen-metal-sign-orange", "S003193E-0090-IOM_2.jpg", "skeleton", ""),
    ("GOOSENECK", "tt-races-gooseneck-metal-sign-orange", "S003192E-0090-IOM_2_7d9d73a9-0e6d-4417-8343-0af876bcfeb0.jpg", "skeleton", ""),
    ("KATE'S COTTAGE", "tt-races-kates-cottage-metal-sign-orange", "S003190E-0090-IOM_2.jpg", "skeleton", ""),
    ("GRANDSTAND", "tt-races-grandstand-metal-sign-orange", "S003196E-0090-IOM_2.jpg", "rows", "chequers:0.43:0.55"),
    ("BALLAUGH BRIDGE", "tt-races-ballaugh-pin-badge-orange", "S003184E-0004-IOM_2.jpg", "rows", "bridge:0.55:0.75"),
    ("CREG NY BAA", "tt-races-creg-ny-baa-pin-badge-orange", "S003185E-0004-IOM_2.jpg", "skeleton", ""),
]


def zhang_suen(img):
    """Thin a 0/1 image to one-pixel lines (Zhang and Suen 1984)."""
    img = img.copy().astype(np.uint8)
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            P = np.pad(img, 1)
            p2, p3, p4, p5 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:], P[2:, 2:]
            p6, p7, p8, p9 = P[2:, 1:-1], P[2:, :-2], P[1:-1, :-2], P[:-2, :-2]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(n.astype(int) for n in nb)
            seq = nb + [p2]
            A = sum(((seq[k] == 0) & (seq[k + 1] == 1)).astype(int) for k in range(8))
            c = ((p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)) if step == 0 else ((p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0))
            m = (img == 1) & (B >= 2) & (B <= 6) & (A == 1) & c
            if m.any():
                img[m] = 0
                changed = True
    return img


def panel(a):
    """The orange panel's box (x0, y0, x1, y1) in a product photograph (RGB int array)."""
    import cv2
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    orange = (r > 190) & (b < 140) & (g < 200) & (r - b > 90)
    o8 = cv2.morphologyEx(orange.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(o8)
    big = st[1:, 4].max()
    js = [i for i in range(1, n) if st[i, 4] > 0.05 * big]
    x = min(st[i, 0] for i in js)
    y = min(st[i, 1] for i in js)
    w = max(st[i, 0] + st[i, 2] for i in js) - x
    h = max(st[i, 1] + st[i, 3] for i in js) - y
    sub = a[y:y + h, x:x + w]
    navy = ((sub[..., 2] > sub[..., 0] + 20) & (sub[..., 0] < 120)).mean(axis=1)    # the name band and foot
    rows = np.flatnonzero((orange[y:y + h, x:x + w].mean(axis=1) > 0.12) & (navy < 0.3))
    run = max(np.split(rows, np.flatnonzero(np.diff(rows) > 3) + 1), key=len)
    y, h = y + int(run[0]), int(run[-1] - run[0] + 1)
    return x + 3, y + 3, x + w - 3, y + h - 3


def trace(path: Path, mode="skeleton", overlay: Path | None = None):
    import cv2
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    x0, y0, x1, y1 = panel(a)
    pan = a[y0:y1, x0:x1]
    W, H = x1 - x0, y1 - y0
    white = ((pan[..., 0] > 205) & (pan[..., 1] > 205) & (pan[..., 2] > 205)).astype(np.uint8)
    k = max(3, int(W * 0.05)) | 1
    rib = cv2.morphologyEx(white, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(rib)
    rib = np.isin(lab2, [i for i in range(1, n2) if st2[i, 4] > 0.01 * rib.size]).astype(np.uint8)
    dt = cv2.distanceTransform(rib, cv2.DIST_L2, 5)
    if mode == "rows":                     # a ribbon that only climbs: the middle of the white in each row
        pts = []
        for yy in range(0, H, 2):
            xs = np.flatnonzero(rib[yy])
            if len(xs):
                pts.append((xs.mean(), yy))
        P = np.array(pts[::-1], float)
        half = float(np.median([dt[int(y_), int(x_)] for x_, y_ in P]))
    else:
        sk = zhang_suen(rib)
        ys, xs = np.nonzero(sk)
        half = float(np.median(dt[ys, xs]))
        pts = np.c_[xs, ys].astype(float)
        start = int(np.argmax(pts[:, 1] - 0.001 * np.abs(pts[:, 0] - W / 2)))       # the approach: lowest point
        order, used, cur = [start], np.zeros(len(pts), bool), pts[start]
        used[start] = True
        while True:
            d = np.hypot(*(pts - cur).T)
            d[used] = 1e9
            i = int(np.argmin(d))
            if d[i] > 6:
                break
            used[i] = True
            order.append(i)
            cur = pts[i]
        P = pts[order]
        cut = max(1, int(len(P) * 0.03))   # drop the thinning's spurs at both ends
        P = P[cut:-cut]
    if len(P) > 9:
        ker = np.ones(9) / 9
        P = np.c_[np.convolve(np.pad(P[:, 0], 4, mode="edge"), ker, "valid"),
                  np.convolve(np.pad(P[:, 1], 4, mode="edge"), ker, "valid")]
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    s = np.arange(0, seg[-1] + 1e-6, 0.03 * W)
    P = np.c_[np.interp(s, seg, P[:, 0]), np.interp(s, seg, P[:, 1])]
    P = _to_edge(P, W, H)
    if overlay is not None:
        vis = cv2.cvtColor(pan.astype(np.uint8), cv2.COLOR_RGB2BGR).copy()
        cv2.polylines(vis, [P.astype(np.int32)], False, (255, 0, 0), 2)
        overlay.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(overlay), vis)
    return dict(aspect=H / W, ribbon_w=2 * half / W, points=[(px / W, py / H) for px, py in P])


def _to_edge(P, W, H, reach=0.06):
    """Carry an end that stops just short of the panel's edge on to it (the road runs off the board)."""
    out = [P]
    for end, nxt, front in ((P[0], P[min(3, len(P) - 1)], False), (P[-1], P[max(-4, -len(P))], True)):
        d = end - nxt
        d = d / (np.hypot(*d) + 1e-9)
        gaps = [(-end[0]) / d[0] if d[0] < -1e-6 else np.inf, (W - end[0]) / d[0] if d[0] > 1e-6 else np.inf,
                (-end[1]) / d[1] if d[1] < -1e-6 else np.inf, (H - end[1]) / d[1] if d[1] > 1e-6 else np.inf]
        t = min(gaps)
        if 0 < t < reach * max(W, H):
            q = end + d * (t + 2)
            out = [*out, q[None]] if front else [q[None], *out]
    return np.vstack(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", help="folder for trace overlays")
    a = ap.parse_args()
    rows = []
    for name, handle, img, mode, feats in SHOP:
        p = SHOP_DIR / f"{handle}__{img}"
        if not p.exists():
            print(f"missing {p.name}: fetch it first (docs/corner-boards.md)")
            continue
        t = trace(p, mode, Path(a.check) / f"trace_{handle}.png" if a.check else None)
        rows.append([name, BASE + handle, "https://cdn.shopify.com/s/files/1/0852/4408/4505/files/" + img,
                     f"{t['aspect']:.3f}", f"{t['ribbon_w']:.4f}", feats,
                     " ".join(f"{x:.4f}:{y:.4f}" for x, y in t["points"])])
        print(f"{name:16s} panel h/w {t['aspect']:.2f}  ribbon {t['ribbon_w']:.3f} of the width  {len(t['points'])} points")
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["board", "product_url", "image_url", "panel_aspect", "ribbon_w", "features", "points"])
        w.writerows(rows)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(rows)} boards)")


if __name__ == "__main__":
    main()
