"""Race-day life in 3D near the road (config/crowds.yaml `life3d`; docs/crowds.md "3D people, marshals, gazebos, bikes").

Our own procedural models, no downloaded art:

- people and marshals: low-poly bodies (torso of elliptical rings, a ten-sided head, six-sided limbs, hands and
  shoes; 300-420 triangles with a chair, a phone or a furled flag), posed (standing, pockets, arms folded, hands on
  hips, hands behind the back, filming with a phone, leaning on the wall or rail in front, seated on a chair, seated
  on the grass; marshals: a radio to the ear, a furled flag), clothed by vertex colour in the crowd atlas's `white`
  cell (material `crowd`: no new texture, the same objects). Each person's colours are read from the rendered figure
  the card would show (assets/crowd/people.png, marshals.png, marshal_tabards.png), so the card that takes over past
  the LOD switch is the same person; marshals wear an orange tabard with a silver band.
  Detail (15 Dec, `life3d.detail`; detail_pick, docs/crowds.md "3D people: detail"): faces, clothes and hair from the
  detail tiles (pipeline/people_tiles.py) in the same atlas, a stance and the head turned up the road, shape by sex
  and age, hair, hoods, backpacks, soles, and darkening baked into the vertex colours (feet, crevices, undersides).
  The 3D body is LOD0 of the Crowds objects (performance.lod, kinds via lod_kinds()), the card LOD1, and only people
  within `reach_m` of the road edge are modelled: the cards beyond stay in both levels.
- gazebos (pop-up: telescopic legs, scissor truss, low pitched canopy, valance, sandbags; 3 x 3 m, or the size the
  film row gives, "3 x 6 m") and marquees (frame tent, the road side open, white PVC walls and gables) in the
  bld_wall / bld_roof atlas looks the old gazebo used.
- parked motorbikes on the side stand (wheels, forks, engine, tank, seat, tail, exhaust, bars, fairing by type)
  and a front for the parked vans and cars (bumper, grille, lamps, plate, wing mirrors).

Every placement is the existing one (positions and counts unchanged; only the drawing). Draws take no numbers from
the build's random streams: poses and variation come from a hash of the place, so switching a part changes nothing
else. ESTIMATED: every model and pose share; colours SEEN only as far as the rendered figures' palette is (TT crowd
palette, docs/crowds.md); film check of the palette at Braddan, 2023 onboard 82.7 s (docs/crowds.md).
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
UP = np.array([0.0, 0.0, 1.0])
PARTS = ("people", "marshals", "gazebos", "marquees", "bikes", "vans")
_CFG: dict = {}


def cfg():
    """config/crowds.yaml `life3d` (read once). LIFE3D=0 in the environment = every part off, as 0.32.0."""
    if "c" not in _CFG:
        p = ROOT / "config/crowds.yaml"
        c = ((yaml.safe_load(p.read_text()) or {}).get("life3d") or {}) if p.exists() else {}
        if os.environ.get("LIFE3D", "1") == "0":
            c = {**c, "enabled": False}
        _CFG["c"] = c
    return _CFG["c"]


def detail(part):
    """config life3d.detail.<part> (texture, shape, ao): the 3D people as people (15 Dec). LIFE3D_DETAIL=0 in the
    environment = every detail off, the people as staging-0.32 drew them."""
    if os.environ.get("LIFE3D_DETAIL", "1") == "0":
        return None
    if part == "form" and os.environ.get("LIFE3D_FORM", "1") == "0":      # the near form alone off (as 0.32.0)
        return None
    d = (cfg().get("detail") or {})
    if not d.get("enabled", True):
        return None
    p = d.get(part) or {}
    return p if p.get("enabled", False) else None


def on(part):
    c = cfg()
    if not c.get("enabled", False):
        return False
    return bool((c.get(part) or {}).get("enabled", False))


def lod_kinds(kinds):
    """performance.lod.kinds with the Crowds kind added while the 3D people or marshals are on (LOD0 the bodies, LOD1
    the cards). Read by build_track (the Layer), rf2_files (the .scn) and render_offline, so one switch does it."""
    kinds = dict(kinds or {})
    if on("people") or on("marshals"):
        kinds.setdefault("Crowds", {"switch_m": float(cfg().get("switch_m", 40.0))})
    return kinds


def grid(g):
    """scenery.chunk_grid with the Crowds cell added while the 3D people are on: the 250 m chunks are cut into
    `grid_m` cells, so the switch (switch_m + the object's radius) acts near the camera, not 160 m out."""
    g = dict(g or {})
    if (on("people") or on("marshals")) and float(cfg().get("grid_m", 0) or 0) > 0:
        g.setdefault("Crowds", float(cfg()["grid_m"]))
    return g


def in_zone(ds):
    """True where the 3D parts apply: lap-wide when `zones` is empty, else inside one of the data-station ranges."""
    z = cfg().get("zones") or []
    return not z or any(float(a) <= ds <= float(b) for a, b in z)


def hrng(*key):
    """A random stream from the place (no draw from the build's own streams)."""
    return np.random.default_rng([abs(int(round(float(k) * 10))) % (2 ** 31) for k in key] + [4242])


# ----------------------------------------------------------------------------- colours from the rendered figures
_PAL: dict = {}


def _bands(c):
    """(hair, face, upper, lower, shoes) medians of a figure cell (RGBA floats), by height share of its silhouette."""
    a = c[..., 3] > 0.5
    ys, xs = np.nonzero(a)
    if not len(ys):
        return None
    y0, y1 = ys.min(), ys.max()
    H = max(y1 - y0, 1)
    x0, x1 = xs.min(), xs.max()
    xm = (x0 + x1) / 2

    def band(f0, f1, narrow=False):
        r0, r1 = int(y0 + f0 * H), int(y0 + f1 * H) + 1
        m = a[r0:r1].copy()
        if narrow:
            m[:, : int(xm - (x1 - x0) * 0.12)] = False
            m[:, int(xm + (x1 - x0) * 0.12):] = False
        px = c[r0:r1][m][:, :3]
        return tuple(float(v) for v in np.median(px, 0)) if len(px) else None

    return band(0.0, 0.035, True), band(0.06, 0.10, True), band(0.22, 0.40), band(0.60, 0.84), band(0.95, 1.0)


def palette():
    """cell index -> dict(hair, skin, upper, lower, shoes, style, kind), from the sheets the atlas pastes in."""
    if _PAL:
        return _PAL
    from PIL import Image
    import crowds
    try:
        meta = json.loads((ROOT / "assets/crowd/people.json").read_text())
    except Exception:
        meta = [{} for _ in range(96)]
    sheet = ROOT / "assets/crowd/people.png"
    sh = np.asarray(Image.open(sheet).convert("RGBA"), float) / 255 if sheet.exists() else None
    ks = max(1, sh.shape[1] // 4096) if sh is not None else 1
    for i in range(96):
        b = None
        if sh is not None:
            fx, fy = (i % 16) * 256 * ks, (i // 16) * 512 * ks
            b = _bands(sh[fy:fy + 512 * ks, fx:fx + 256 * ks])
        m = meta[i] if i < len(meta) else {}
        _PAL[i] = {"bands": b, "style": m.get("style", "casual"), "kind": m.get("kind", "standing"),
                   "age": float(m.get("age", 0.5)), "gender": float(m.get("gender", 0.5))}
    mp = ROOT / "assets/crowd/marshals.png"
    if mp.exists():
        ms = np.asarray(Image.open(mp).convert("RGBA"), float) / 255
        for m_, i in enumerate(crowds.MARSHALS):
            if (m_ + 1) * 256 <= ms.shape[1]:
                _PAL[i]["bands"] = _bands(ms[:, m_ * 256:(m_ + 1) * 256])
                _PAL[i]["style"] = "marshal"
    tc = crowds.tabard_cfg()
    tp = ROOT / "assets/crowd/marshal_tabards.png"
    if tc is not None and tp.exists():
        ts = np.asarray(Image.open(tp).convert("RGBA"), float) / 255
        for m_, c_ in enumerate(tc.get("cells", [1, 3, 4])[: ts.shape[1] // 256]):
            i = crowds.MARSHALS[int(c_)]
            _PAL[i]["bands"] = _bands(ts[:, m_ * 256:(m_ + 1) * 256])
            _PAL[i]["style"] = "marshal"
    return _PAL


SKINS = [(0.86, 0.68, 0.58), (0.80, 0.62, 0.52), (0.74, 0.56, 0.46), (0.90, 0.74, 0.64), (0.56, 0.40, 0.30)]
HAIRS = [(0.10, 0.08, 0.07), (0.24, 0.17, 0.11), (0.42, 0.30, 0.18), (0.62, 0.50, 0.32), (0.55, 0.54, 0.52),
         (0.78, 0.77, 0.74)]
CAPS = [(0.06, 0.06, 0.07), (0.10, 0.14, 0.30), (0.62, 0.08, 0.07), (0.85, 0.85, 0.84), (0.90, 0.70, 0.08)]
CHAIRS = [(0.10, 0.20, 0.38), (0.12, 0.26, 0.16), (0.08, 0.08, 0.09), (0.55, 0.10, 0.10), (0.30, 0.30, 0.32)]
ORANGE = (0.95, 0.42, 0.06)
SILVER = (0.80, 0.80, 0.78)
FLAGS = [(0.95, 0.85, 0.05), (0.95, 0.85, 0.05), (0.95, 0.85, 0.05), (0.85, 0.10, 0.08), (0.20, 0.55, 0.25)]


def _lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def _orange(c):
    return c is not None and c[0] > 0.45 and c[0] > c[1] * 1.3 and c[1] > c[2] * 1.4


def clothes(k, rr, marshal=False):
    """Colours of the person drawn from cell k: the cell's own sampled bands (so the LOD1 card matches), varied a
    little per person; style from the render's people.json (tee: bare forearms; casual: some in shorts)."""
    p = palette().get(int(k)) or {"bands": None, "style": "casual"}
    b = p["bands"]
    gain = float(cfg().get("colour_gain", 1.0))

    def fix(c, fall):
        if c is None:
            return fall
        v = float(rr.uniform(0.93, 1.07))
        return tuple(float(min(1.0, x * gain * v)) for x in c)

    skin = SKINS[int(rr.integers(len(SKINS)))]
    if b is not None and b[1] is not None and _lum(b[1]) > 0.45 and b[1][0] > b[1][2] * 1.15:
        skin = fix(b[1], skin)                       # a face that reads as skin (front views)
    style = p.get("style", "casual")
    upper = fix(b[2] if b else None, (0.15, 0.15, 0.17))
    lower = fix(b[3] if b else None, (0.16, 0.20, 0.32))
    shoes = fix(b[4] if b else None, (0.12, 0.12, 0.13))
    if p.get("kind") == "seated":
        # the seated figure's lower band is the chair: trousers from the jeans/dark list
        lower = [(0.16, 0.22, 0.36), (0.08, 0.08, 0.09), (0.30, 0.30, 0.32), (0.40, 0.36, 0.28)][int(rr.integers(4))]
    age = float(p.get("age", 0.5))
    hair = HAIRS[int(rr.integers(4))] if age < 0.6 else HAIRS[int(rr.integers(2, 6))]
    out = {"skin": skin, "upper": upper, "lower": lower, "shoes": shoes, "hair": hair, "style": style,
           "bare_arms": style == "tee" or (style == "casual" and rr.random() < 0.45),
           "shorts": style in ("casual", "tee") and rr.random() < float(cfg().get("people", {}).get("shorts", 0.22)),
           "bald": p.get("gender", 0.5) > 0.5 and age > 0.55 and rr.random() < 0.3,
           "cap": CAPS[int(rr.integers(len(CAPS)))] if rr.random() < float(cfg().get("people", {}).get("cap", 0.25)) else None,
           "tabard": False, "stripe": None}
    if style == "leathers":
        out["bare_arms"] = out["shorts"] = False
        out["lower"] = upper if rr.random() < 0.6 else lower
        out["stripe"] = [(0.85, 0.10, 0.08), (0.95, 0.95, 0.95), (0.10, 0.30, 0.75), (0.95, 0.75, 0.05)][int(rr.integers(4))]
    if marshal or style == "marshal":
        # course marshals: orange overalls or an orange tabard with a silver band over dark clothes (SEEN: 2023 onboard
        # at Bray Hill 21.7 s, Braddan 82.7-83.5 s, "in orange"); the cell's sampled top tells which
        out.update(bare_arms=False, shorts=False, cap=None if rr.random() < 0.7 else (0.95, 0.45, 0.06))
        out["tabard"] = True
        overall = _orange(b[3] if b else None)
        if not _orange(upper):
            upper = (0.10, 0.10, 0.12) if rr.random() < 0.6 else (0.20, 0.24, 0.36)
            out["upper"] = upper
        out["lower"] = ORANGE if overall else ((0.10, 0.10, 0.12) if rr.random() < 0.6 else (0.18, 0.22, 0.34))
        out["vest"] = ORANGE
    return out


# ----------------------------------------------------------------------------- geometry helpers
class Frame:
    """Local person frame: x right, y forward (facing), z up; world point = base + x r + y f + z up."""

    def __init__(self, base, face):
        self.b = np.asarray(base, float)
        f = np.array([face[0], face[1], 0.0])
        self.f = f / max(np.linalg.norm(f), 1e-9)
        self.r = np.array([self.f[1], -self.f[0], 0.0])      # the person's right hand side

    def w(self, p):
        p = np.asarray(p, float)
        return self.b + self.r * p[0] + self.f * p[1] + UP * p[2]

    def d(self, v):
        v = np.asarray(v, float)
        return self.r * v[0] + self.f * v[1] + UP * v[2]


class Out:
    """Writes faces in world coordinates (P applied here), white-cell UVs, counts triangles.
    tiles: name -> (u0, v0, u1, v1) of the detail tiles (life3d.detail.texture; None = the white cell only); a face
    given `tile` and `st` (per corner, 0..1 in the tile) samples it. ao: f(point, normal, part, side) -> darkening,
    multiplied into each corner's colour (life3d.detail.ao); part and side say what is being drawn."""

    def __init__(self, mesh, P, uv4, tiles=None):
        self.m, self.P, self.uv4 = mesh, P, uv4
        self.tris = 0
        self.tiles = tiles
        self.ao = None
        self.part, self.side = "", 0

    def face(self, pts, normal, col, vn=None, tile=None, st=None):
        if tile is not None and self.tiles and tile in self.tiles:
            u0, v0, u1, v1 = self.tiles[tile]
            st = st if st is not None else [(0.5, 0.5)] * len(pts)
            uv = [(u0 + (u1 - u0) * min(max(a, 0.0), 1.0), v0 + (v1 - v0) * min(max(b, 0.0), 1.0)) for a, b in st]
        else:
            uv = (self.uv4 * 2)[: len(pts)] if len(pts) <= 8 else [self.uv4[0]] * len(pts)
        n0 = self.m.tris
        if self.ao is not None:
            ns = vn if vn is not None else [normal] * len(pts)
            tint = [tuple(float(c_ * self.ao(np.asarray(p, float), np.asarray(n_, float), self.part, self.side)) for c_ in col)
                    for p, n_ in zip(pts, ns)]
            self.m.face([self.P(*p) for p in pts], normal, uv, tint, vn=vn)
        else:
            self.m.face([self.P(*p) for p in pts], normal, uv, tuple(col), vn=vn)
        self.tris += self.m.tris - n0


def _perp(a, ref):
    e1 = ref - a * np.dot(ref, a)
    if np.linalg.norm(e1) < 1e-4:
        ref = np.array([0.0, 1.0, 0.0]) if abs(a[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
        e1 = ref - a * np.dot(ref, a)
    e1 /= np.linalg.norm(e1)
    return e1, np.cross(a, e1)


def stack(o, rings, cols, n, ref, cap0=False, cap1=False, cap_cols=None, tile=None, vr=(0.0, 1.0), seam=None):
    """A tube through ring centres with radii (rx, ry) each: rings = [(centre, rx, ry)], cols one per segment.
    Ellipse axes: rx along `ref` (made perpendicular to the local axis), ry across. Smooth normals.
    tile (life3d.detail.texture): the tube samples that detail tile, u once round from a seam vertex at angle `seam`
    (default pi: away from `ref`; the back for limbs, whose ref is the person's front), v from vr[0] at the first ring
    to vr[1] at the last by length. Without a tile the rings are drawn as before (vertices half a segment off ref)."""
    cen = [np.asarray(c, float) for c, _, _ in rings]
    loops, nrms = [], []
    tex = tile is not None and o.tiles
    for k, (c, rx, ry) in enumerate(rings):
        a = cen[min(k + 1, len(cen) - 1)] - cen[max(k - 1, 0)]
        a = a / max(np.linalg.norm(a), 1e-9)
        e1, e2 = _perp(a, np.asarray(ref, float))
        if tex:
            s0 = math.pi if seam is None else float(seam)
            th = [s0 + 2 * math.pi * j / n for j in range(n)]
        else:
            th = [2 * math.pi * (j + 0.5) / n for j in range(n)]
        loops.append([c + e1 * rx * math.cos(t) + e2 * ry * math.sin(t) for t in th])
        nrms.append([(e1 * math.cos(t) / max(rx, 1e-3) + e2 * math.sin(t) / max(ry, 1e-3)) for t in th])
    if tex:
        L = np.concatenate([[0.0], np.cumsum([np.linalg.norm(cen[k + 1] - cen[k]) for k in range(len(cen) - 1)])])
        vs = [vr[0] + (vr[1] - vr[0]) * (L[k] / max(L[-1], 1e-9)) for k in range(len(cen))]
    for k in range(len(rings) - 1):
        for j in range(n):
            j2 = (j + 1) % n
            q = [loops[k][j], loops[k][j2], loops[k + 1][j2], loops[k + 1][j]]
            vn = [nrms[k][j], nrms[k][j2], nrms[k + 1][j2], nrms[k + 1][j]]
            vn = [v / max(np.linalg.norm(v), 1e-9) for v in vn]
            out = sum(vn)
            if tex:
                st = [(j / n, vs[k]), ((j + 1) / n, vs[k]), ((j + 1) / n, vs[k + 1]), (j / n, vs[k + 1])]
                o.face(q, out, cols[k], vn=vn, tile=tile, st=st)
            else:
                o.face(q, out, cols[k], vn=vn)
    ax = cen[-1] - cen[0]
    ax = ax / max(np.linalg.norm(ax), 1e-9)
    cc = cap_cols or (cols[0], cols[-1])
    if cap0:
        o.face(loops[0][::-1], -ax, cc[0], tile=tile, st=[(0.02, vs[0])] * n if tex else None)
    if cap1:
        o.face(loops[-1], ax, cc[1], tile=tile, st=[(0.02, vs[-1])] * n if tex else None)


def limb(o, F, p0, p1, r0, r1, col, n=6, cap1=False, col1=None, tile=None, vr=(0.0, 1.0)):
    a, b = F.w(p0), F.w(p1)
    stack(o, [(a, r0, r0), (b, r1, r1)], [col], n, F.f, cap1=cap1, cap_cols=(col, col1 or col), tile=tile, vr=vr)


# detail.form (15 Dec, review-v0.32.0 finding 1.1): the head's ring rows as polar shares from the crown, on the face
# tile's own rows (pipeline/people_tiles.py: brow 0.43, eyes 0.48, nose tip 0.62, mouth 0.71), so the modelled brow,
# eye sockets, nose, mouth and chin fall where the tile paints them. Row 3 is the eyes.
FACE_ROWS = (0.0, 0.2, 0.37, 0.48, 0.61, 0.72, 0.86, 1.0)


def hand(o, F, wr, dv, s, col, sd, tile, pose="stand", thumb=False):
    """detail.form: a hand as a flat mitten (23 triangles; with `thumb` 30), not the 0.32.0 square stub (10): wrist,
    palm and finger rings flattened across the palm, the fingertips closed, the thumb forward and in. wr, dv: the wrist
    (local, scaled) and the forearm's direction (local, unit); sd: +1 the right hand. ESTIMATED: the sizes."""
    a, d = F.w(wr), F.d(dv)
    d = d / max(np.linalg.norm(d), 1e-9)
    rings = [(a, 0.030 * s, 0.020 * s), (a + d * 0.07 * s, 0.046 * s, 0.021 * s), (a + d * 0.15 * s, 0.034 * s, 0.013 * s)]
    stack(o, rings, [col, col], 5, F.f, cap1=True, tile=tile, vr=(0.0, 1.0))
    if not thumb:
        return
    b0 = a + d * 0.035 * s + F.f * 0.028 * s
    b1 = b0 + d * 0.05 * s + F.f * 0.018 * s - F.r * sd * 0.008 * s
    stack(o, [(b0, 0.013 * s, 0.013 * s), (b1, 0.009 * s, 0.009 * s)], [col], 3, F.r, cap1=True, tile=tile)


def box(o, c, ax, ay, az, col, tile=None, st=None):
    """A box: centre c, half-axis vectors ax, ay, az (world). tile: each side samples it whole, or at the one point
    st (u, v) when given."""
    c = np.asarray(c, float)
    for u, v, w in ((ax, ay, az), (-ax, ay, -az), (ay, az, ax), (-ay, az, -ax), (az, ax, ay), (-az, ax, -ay)):
        q = [c + u + s * v + t * w for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if tile is not None:
            o.face(q, u, col, tile=tile, st=[st] * 4 if st is not None else [(0, 0), (1, 0), (1, 1), (0, 1)])
        else:
            o.face(q, u, col)


def sphere(o, c, rx, ry, rz, F, cols_fn, nl=10, nb=6, tile=None, nose=0.0, chin=0.0, face=None):
    """Low-poly ellipsoid head: nl round, nb bands; cols_fn(band, j) -> colour.
    tile (life3d.detail.texture): the head samples a face tile, u round from a seam vertex at the back of the head
    (front centre u 0.5, a vertex), v = 1 - polar share; cols_fn(band, azimuth) then (radians from the person's right,
    pi/2 = front). nose: metres the front vertex column stands out at the eyes and below (a nose and a face profile);
    chin: metres the rings below the eyes are brought forward (the jaw and chin ahead of the neck, not under it).
    face (life3d.detail.form, 15 Dec, review-v0.32.0 finding 1.1): a modelled face instead: {"rows": polar shares of
    the ring rows from the crown (0 .. 1, the face tile's rows: brow, eyes, nose tip, mouth, chin), "eye": row index
    of the eyes, "s": scale}. The front column stands out as a nose from the brow to the tip, the columns either side
    sink at the eyes (sockets) under a brow brought forward, the cheeks stand out a little, the jaw narrows below the
    nose and the chin comes forward; nl and nb as given (12 round, len(rows) - 1 bands)."""
    c = np.asarray(c, float)
    tex = tile is not None and o.tiles
    ph = 1.5 * math.pi if tex else 0.0
    rows = None
    if face:
        rows = [float(t_) for t_ in face["rows"]]
        nb = len(rows) - 1

    def P_(b_, j):
        az = ph + 2 * math.pi * j / nl
        th = math.pi * (rows[b_] if rows else b_ / nb)
        if face:
            fs, eye = float(face.get("s", 1.0)), int(face["eye"])
            sa, ca = math.sin(az), math.cos(az)
            k_ = 1.0
            if b_ > eye + 1:                              # the jaw narrower than the cranium, below the nose
                k_ = 1.0 - 0.07 * (b_ - eye - 1)
            p = (c + F.r * rx * k_ * math.sin(th) * ca + F.f * ry * math.sin(th) * sa + UP * rz * math.cos(th))
            fr = j - nl // 2 if tex else None             # the front column (0) and its neighbours (+-1)
            if fr is not None:
                if fr == 0 and b_ in (eye - 1, eye, eye + 1):         # the nose: bridge, mid, tip
                    p = p + F.f * fs * (0.006, 0.011, 0.019)[b_ - eye + 1]
                elif abs(fr) == 1 and b_ == eye:                       # eye sockets
                    p = p - F.f * fs * 0.008
                elif abs(fr) <= 1 and b_ == eye - 1:                   # the brow over them
                    p = p + F.f * fs * 0.005
                elif abs(fr) == 1 and b_ == eye + 1:                   # cheeks
                    p = p + F.f * fs * 0.003
                if b_ >= eye + 2 and abs(fr) <= 2:                     # mouth and chin forward of the neck
                    p = p + F.f * fs * (0.006 if b_ == eye + 2 else 0.010) * (1.0 if abs(fr) <= 1 else 0.5)
            return p
        p = (c + F.r * rx * math.sin(th) * math.cos(az)
             + F.f * ry * math.sin(th) * math.sin(az)
             + UP * rz * math.cos(th))
        if nose and tex and j % nl == nl // 2 and b_ in (nb // 2, nb // 2 + 1):
            p = p + F.f * nose * (1.0 if b_ == nb // 2 else 0.7)
        if chin and tex and b_ > nb // 2:
            p = p + F.f * chin * (b_ - nb // 2) / (nb // 2)
        return p

    for b_ in range(nb):
        for j in range(nl):
            j2 = (j + 1) % nl
            if b_ == 0:
                q = [P_(0, 0), P_(1, j), P_(1, j2)]
                st = [((j + 0.5) / nl, 1.0), (j / nl, 1 - 1 / nb), ((j + 1) / nl, 1 - 1 / nb)]
            elif b_ == nb - 1:
                q = [P_(b_, j), P_(nb, 0), P_(b_, j2)]
                st = [(j / nl, 1 / nb), ((j + 0.5) / nl, 0.0), ((j + 1) / nl, 1 / nb)]
            else:
                q = [P_(b_, j), P_(b_ + 1, j), P_(b_ + 1, j2), P_(b_, j2)]
                st = [(j / nl, 1 - b_ / nb), (j / nl, 1 - (b_ + 1) / nb), ((j + 1) / nl, 1 - (b_ + 1) / nb),
                      ((j + 1) / nl, 1 - b_ / nb)]
            bc = b_
            if rows:
                # the tile's rows at the ring's own polar shares; colours by the band the old six-band head had there
                t0, t1 = 1 - rows[b_], 1 - rows[b_ + 1]
                if b_ == 0:
                    st = [((j + 0.5) / nl, t0), (j / nl, t1), ((j + 1) / nl, t1)]
                elif b_ == nb - 1:
                    st = [(j / nl, t0), ((j + 0.5) / nl, t1), ((j + 1) / nl, t0)]
                else:
                    st = [(j / nl, t0), (j / nl, t1), ((j + 1) / nl, t1), ((j + 1) / nl, t0)]
                bc =min(5, int((rows[b_] + rows[b_ + 1]) / 2 * 6))
            vn = [(p - c) / max(np.linalg.norm(p - c), 1e-9) for p in q]
            if tex:
                o.face(q, sum(vn), cols_fn(bc, ph + 2 * math.pi * (j + 0.5) / nl), vn=vn, tile=tile, st=st)
            else:
                o.face(q, sum(vn), cols_fn(bc, j), vn=vn)


# ----------------------------------------------------------------------------- poses
# joints for a 1.75 m adult, local metres; arms given as (elbow, wrist) for the right arm, the left mirrored unless
# the pose gives both. tilt: torso pitch forward (deg) about the hips.
POSES = {
    "stand": {"arms": ((0.23, -0.02, 1.12), (0.25, 0.03, 0.86))},
    "pockets": {"arms": ((0.25, -0.05, 1.14), (0.19, 0.05, 0.95)), "hands": False},
    "folded": {"arms": ((0.22, 0.07, 1.15), (-0.07, 0.17, 1.21)), "left": ((-0.22, 0.07, 1.13), (0.08, 0.15, 1.25))},
    "hips": {"arms": ((0.37, -0.04, 1.18), (0.19, 0.02, 1.00))},
    "behind": {"arms": ((0.22, -0.09, 1.12), (0.07, -0.17, 0.98))},
    "phone": {"arms": ((0.17, 0.24, 1.24), (0.08, 0.43, 1.44)), "left": ((-0.17, 0.22, 1.24), (-0.05, 0.43, 1.43)),
              "phone": True},
    "radio": {"arms": ((0.29, 0.06, 1.40), (0.13, 0.05, 1.60)), "left": ((-0.23, -0.02, 1.12), (-0.25, 0.03, 0.86))},
    "flag": {"arms": ((0.24, 0.04, 1.12), (0.25, 0.14, 0.92)), "left": ((-0.23, -0.02, 1.12), (-0.25, 0.03, 0.86)),
             "flag": True},
}
STAND_POSES = [("stand", 0.30), ("pockets", 0.18), ("folded", 0.22), ("hips", 0.08), ("behind", 0.07), ("phone", 0.15)]
MARSHAL_POSES = [("stand", 0.30), ("folded", 0.25), ("behind", 0.15), ("radio", 0.12), ("flag", 0.18)]


def pick(rr, table):
    r = rr.random() * sum(w for _, w in table)
    for n, w in table:
        r -= w
        if r <= 0:
            return n
    return table[-1][0]


HAIR_STYLE = {"long01": "long", "braid01": "long", "bob01": "bob", "bob02": "bob", "ponytail01": "pony"}
PACKS = [(0.08, 0.08, 0.09), (0.12, 0.14, 0.22), (0.30, 0.30, 0.32), (0.10, 0.16, 0.12), (0.45, 0.12, 0.10)]


def _share(d, key, default):
    return float((d or {}).get(key, default))


def detail_pick(k, cl, rd, kid=False, seat=None, marshal=False):
    """The detail of one person (config life3d.detail), from their own stream rd (a hash of the place, not the build's
    streams and not the stream that picked the pose and colours, so with every detail off nothing else changes):
    tiles for the head, torso and legs, hair style, hood, backpack, shoe soles, the turn of the head and the stance.
    Added to cl as cl['dt']; None when every detail is off. Shares ESTIMATED from the 2023 onboard (Bray Hill 27.5 s:
    two men at the barrier, caps, one in sunglasses with a backpack, knee-length shorts; Braddan 81-83 s: seated rows,
    light tops, sunglasses; a hot June day)."""
    tx, sh, ao = detail("texture"), detail("shape"), detail("ao")
    fm = detail("form")
    if not (tx or sh or ao or fm):
        return None
    p = palette().get(int(k)) or {}
    female = float(p.get("gender", 0.5)) < 0.5
    age = float(p.get("age", 0.5))
    style = cl.get("style", "casual")
    dt = {"tx": bool(tx), "sh": sh, "ao": ao, "fm": fm, "female": female, "age": age}
    # head
    sun = _share(tx, "sunglasses", 0.35) * (0.4 if kid else 1.0)
    if tx:
        if rd.random() < sun and not marshal:
            hd = "hd_sun"
        elif female:
            hd = "hd_f"
        elif not kid and rd.random() < _share(tx, "beard", 0.3):
            hd = "hd_beard"
        elif age > 0.6:
            hd = "hd_old"
        else:
            hd = "hd_m"
        lum = _lum(cl["upper"])
        if style == "tee":
            tr = "tr_print" if (lum > 0.3 and rd.random() < 0.45) else "tr_tee"
        elif style == "casual":
            tr = pick(rd, [("tr_hoodie", 0.3), ("tr_shirt", 0.25), ("tr_fleece", 0.2), ("tr_tee", 0.25)])
        elif style == "jacket":
            tr = "tr_jacket" if rd.random() < 0.8 else "tr_fleece"
        elif style == "leather_jacket":
            tr = "tr_leather" if rd.random() < 0.5 else "tr_jacket"
        elif style == "leathers":
            tr = "tr_leather"
        else:
            tr = "tr_jacket"                            # marshals: the tabard over a jacket
        lo = cl["lower"]
        if style == "leathers" and not marshal:
            lg = "lg_leather"
        elif marshal or cl.get("shorts"):
            lg = "lg_plain" if rd.random() < 0.6 else "lg_jeans"
        elif lo[2] > lo[0] * 1.1:
            lg = "lg_jeans"
        else:
            lg = "lg_plain" if rd.random() < 0.6 else "lg_jeans"
        dt.update(head=hd, torso=tr, legs=lg)
    else:
        dt.update(head=None, torso=None, legs=None)
    hs = str(p.get("hair", "short01")) if not marshal else "short01"
    dt["hair_style"] = HAIR_STYLE.get(hs, "short") if (sh and not cl.get("bald")) else "short"
    dt["hood"] = bool(sh) and dt.get("torso") == "tr_hoodie"
    dt["pack"] = PACKS[int(rd.integers(len(PACKS)))] if (sh and not marshal and seat is None and not kid
                                                          and rd.random() < _share(sh, "backpack", 0.12)) else None
    shoe_l = _lum(cl["shoes"])
    dt["sole"] = (0.86, 0.86, 0.84) if (shoe_l > 0.35 or rd.random() < 0.55) else (0.10, 0.10, 0.11)
    # the head turned up the road (towards the bikes coming), the stance (weight on one leg, feet turned out)
    dt["head_yaw"] = rd.uniform(*((sh or {}).get("head_yaw_deg", [-10, 40]))) if sh else 0.0
    dt["head_pitch"] = rd.uniform(-6, 6) if sh else 0.0
    dt["lead"] = 1 if rd.random() < 0.5 else -1
    dt["wide"] = rd.uniform(0.85, 1.5)
    dt["fwd"] = rd.uniform(-0.04, 0.12)
    dt["toe"] = (rd.uniform(4, 18), rd.uniform(4, 18))
    dt["hip"] = rd.uniform(0.0, 0.035)
    dt["roll"] = rd.uniform(0.0, 3.0)
    dt["yaw"] = rd.uniform(-8.0, 8.0)
    dt["belly"] = (not female) and age > 0.5 and rd.random() < 0.45
    return dt


def _smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def human(o, F, cl, pose="stand", s=1.0, rr=None, seat=None, lean=None, kid=False, look=0.0):
    """One person. F: their frame (feet at its base, facing F.f); cl: clothes(); s: height / 1.75 m.
    seat: None, 'chair' or 'ground'; lean: (rail distance ahead m, rail height m) for the leaning pose.
    cl['dt'] (detail_pick; config life3d.detail): tiles from the crowd atlas's detail cells (texture), the stance,
    shape by sex and age, hair, hood, backpack, soles, the head turned `look` (+1 / -1: the side the bikes come from)
    (shape), and darkening baked into the vertex colours at the feet, between the legs, under the arms and chin (ao).
    Without it the person is drawn as staging-0.32 drew them."""
    rr = rr or np.random.default_rng(0)
    dt = cl.get("dt")
    tx = bool(dt and dt["tx"] and o.tiles)
    shp = bool(dt and dt["sh"])
    fm = dt.get("fm") if dt else None
    nlimb = int(fm.get("limb_sides", 6)) if fm else 6     # detail.form: limb sides (6 = as 0.32.0)
    T_ = (lambda name: name if tx else None)                                   # noqa: E731
    g = float(rr.uniform(0.92, 1.12))                   # girth
    hs = 1.12 if kid else 1.0                           # a child's head is larger for the body
    up_c, lo_c, sk = cl["upper"], cl["lower"], cl["skin"]
    sh_c = cl["shoes"] if _lum(cl["shoes"]) < 0.75 or rr.random() < 0.5 else (0.15, 0.15, 0.16)
    vest = cl.get("vest")
    torso_c = vest if vest else up_c
    female = bool(shp and dt["female"])
    standing = seat is None and lean is None
    # body heights by the seat
    dz = 0.0
    tilt = 0.0
    if seat == "chair":
        dz, tilt = -0.47, -6.0
    elif seat == "ground":
        dz, tilt = -0.84, 8.0
    elif lean is not None:
        d_, _h = lean
        tilt = math.degrees(math.asin(float(np.clip((d_ - 0.25) / (0.465 * s), 0.0, 0.55))))
    hip = np.array([0.0, 0.0, 0.94 + dz])
    ct, st_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    # the stance (shape): weight on the `lead` leg, the hips shifted over it, the shoulders rolled the other way and
    # the torso turned a little; leaning and seated people keep their pose
    hx, roll, yaw = 0.0, 0.0, 0.0
    if shp and standing and not kid:
        hx = dt["lead"] * dt["hip"]
        roll, yaw = -dt["lead"] * dt["roll"], dt["yaw"]
    elif shp and seat is not None:
        yaw = dt["yaw"] * 0.5
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def T(p):                                           # torso point (local, unscaled) -> tilted about the hips, scaled
        p = np.asarray(p, float) + np.array([0, 0, dz])
        v = p - hip
        v = np.array([v[0], v[1] * ct + v[2] * st_, -v[1] * st_ + v[2] * ct])
        if roll or yaw or hx:
            v = np.array([v[0] * cr + v[2] * sr, v[1], -v[0] * sr + v[2] * cr])
            v = np.array([v[0] * cy - v[1] * sy, v[0] * sy + v[1] * cy, v[2]])
            return (hip + v + np.array([hx, 0.0, 0.0])) * s
        return (hip + v) * s

    def L(p):                                           # leg / free point, scaled only
        return np.asarray(p, float) * s

    # baked darkening (detail.ao): the ground at the feet, undersides, between the legs, under the arms, the neck
    if dt and dt["ao"]:
        A = dt["ao"]
        a_feet, a_under, a_crev, a_neck = (float(A.get("feet", 0.6)), float(A.get("under", 0.35)),
                                           float(A.get("crevice", 0.35)), float(A.get("neck", 0.8)))
        arms_down = pose in ("stand", "pockets", "behind", "hips", "flag", "radio") and standing

        def ao(p, n, part, side):
            q = p - F.b
            z = float(q @ UP) / s
            x = float(q @ F.r) / s
            nn = n / max(np.linalg.norm(n), 1e-9)
            nz, nx = float(nn @ UP), float(nn @ F.r)
            a = a_feet + (1 - a_feet) * _smooth(z / 0.55)
            if nz < -0.2 and z > 0.1:
                a *= 1 - a_under * min(1.0, -nz)
            if part == "leg" and 0.25 < z < 0.98 + dz:
                inward = -nx * side
                if inward > 0:
                    a *= 1 - a_crev * min(1.0, inward) * (0.5 + 0.5 * _smooth((z - 0.25) / max(0.7 + dz, 0.1)))
            elif part == "torso" and arms_down and 1.0 < z < 1.40 and abs(nx) > 0.45:
                a *= 1 - a_crev * 0.8 * (abs(nx) - 0.45) / 0.55
            elif part == "torso" and z < 0.95 + dz and abs(x) < 0.08:
                a *= 1 - a_crev * 0.6
            elif part == "arm" and arms_down and 0.8 < z < 1.40:
                inward = -nx * side
                if inward > 0.2:
                    a *= 1 - a_crev * 0.7 * min(1.0, inward)
            elif part == "neck":
                a *= a_neck
            elif part == "head_cap" and nz < 0.5:
                a *= 0.85
            return max(0.25, min(1.0, a))

        o.ao = ao
    o.part, o.side = "leg", 0
    # legs: hip -> knee -> ankle; shoes
    for sd in (-1, 1):
        o.side = sd
        hj = np.array([0.09 * sd, 0.0, 0.92 + dz])
        if seat == "chair":
            kn, an = (0.11 * sd, 0.44, 0.50), (0.12 * sd, 0.47, 0.09)
        elif seat == "ground":
            kn, an = (0.14 * sd, 0.30, 0.44), (0.12 * sd, 0.53, 0.08)
        else:
            kn, an = (0.10 * sd, 0.02 + (0.03 if lean else 0.0), 0.50), (0.11 * sd, 0.0, 0.08)
            if shp and standing and not kid:
                relaxed = sd != dt["lead"]
                hj = hj + np.array([hx, 0.0, 0.0])
                ax_ = 0.11 * sd * dt["wide"] + (0.0 if relaxed else hx * 0.5)
                ay_ = dt["fwd"] if relaxed else 0.0
                an = (ax_, ay_, 0.08)
                kn = ((hj[0] + ax_) / 2 + (0.015 * sd if relaxed else 0.0), ay_ / 2 + (0.05 if relaxed else 0.015),
                      0.50 - (0.012 if relaxed else 0.0))
        th_c = lo_c
        shin_c = sk if cl.get("shorts") else lo_c
        lg = T_(dt["legs"]) if dt else None
        limb(o, F, L(hj), L(kn), 0.085 * g * s, 0.058 * g * s, th_c, tile=lg, vr=(1.0, 0.5), n=nlimb)
        sh_t = (T_("sk_skin") if cl.get("shorts") else lg) if dt else None
        if fm and fm.get("calf", True):
            # detail.form: a calf, the shin's ring a third of the way down swollen and set back (not a straight tube)
            ka, kb = F.w(L(kn)), F.w(L(an))
            kc = ka + (kb - ka) * 0.35 - F.f * 0.012 * s
            stack(o, [(ka, 0.056 * g * s, 0.056 * g * s), (kc, 0.062 * g * s, 0.060 * g * s), (kb, 0.042 * s, 0.042 * s)],
                  [shin_c, shin_c], nlimb, F.f, tile=sh_t, vr=(0.5, 0.0))
        else:
            limb(o, F, L(kn), L(an), 0.056 * g * s, 0.042 * s, shin_c, n=nlimb, tile=sh_t, vr=(0.5, 0.0))
        if cl.get("shorts"):
            limb(o, F, L(kn) + L((0, 0, 0.12)), L(kn) - L((0, 0, 0.0)), 0.064 * g * s, 0.06 * g * s, lo_c,
                 tile=lg, vr=(0.62, 0.5))
        # shoe: heel to toe, flat on the ground (or angled up a little when seated on the grass)
        a = np.array(an)
        hz = 0.045 if seat != "ground" else 0.05
        o.part = "shoe"
        if shp:
            # a sole (white or dark) under the upper, the foot turned out
            ang = math.radians(dt["toe"][0 if sd < 0 else 1]) * sd
            fd = F.f * math.cos(ang) + F.r * math.sin(ang)
            rd_ = np.cross(fd, UP) * -1.0
            mid = a + (0, 0.06, -a[2])
            c0 = F.w(L(mid))
            box(o, c0 + UP * 0.0125 * s, fd * 0.118 * s, rd_ * 0.050 * s, UP * 0.0125 * s, dt["sole"])
            box(o, c0 + UP * (0.025 + (2 * hz - 0.025) / 2) * s, fd * 0.108 * s, rd_ * 0.046 * s,
                UP * (2 * hz - 0.025) / 2 * s, sh_c, tile=T_("sh_shoe"))
        else:
            heel, toe = a + (0, -0.05, -a[2] + hz), a + (0, 0.17, -a[2] + hz)
            c = F.w(L((heel + toe) / 2))
            box(o, c, F.f * 0.11 * s, F.r * 0.048 * s, UP * hz * s, sh_c)
        o.part = "leg"
    o.side = 0
    o.part = "torso"
    # torso rings: crotch, hip, belly, band, chest, shoulders, collar
    rings = [((0, 0.0, 0.84), 0.15, 0.10), ((0, 0.0, 0.97), 0.165, 0.115), ((0, 0.01, 1.09), 0.155, 0.105),
             ((0, 0.01, 1.15), 0.16, 0.108), ((0, 0.01, 1.29), 0.175, 0.115), ((0, 0.0, 1.42), 0.19, 0.10),
             ((0, 0.0, 1.48), 0.085, 0.07)]
    jacket = cl.get("style") in ("jacket", "leather_jacket") and not vest
    if shp:
        # sex and build: women narrower at the shoulders and waist, fuller at the hips and chest; some older men with
        # a belly; jackets hang loose over the belt
        sc = {0: (1.0, 1.0), 1: (1.0, 1.0), 2: (1.0, 1.0), 3: (1.0, 1.0), 4: (1.0, 1.0), 5: (1.0, 1.0), 6: (1.0, 1.0)}
        if female:
            sc.update({0: (1.03, 1.02), 1: (1.07, 1.05), 2: (0.94, 1.0), 3: (0.90, 1.02), 4: (0.94, 1.14), 5: (0.88, 1.0)})
        elif dt["belly"]:
            sc.update({2: (1.04, 1.22), 3: (1.03, 1.18), 4: (1.0, 1.05)})
        if jacket:
            for i_ in (1, 2):
                sc[i_] = (sc[i_][0] * 1.04, sc[i_][1] * 1.07)
        # sloping shoulders: the shoulder ring a little narrower, the collar ring wider and higher (the trapezius up
        # the neck), so the shoulders fall from the neck instead of standing square
        rings[5] = ((0, 0.0, 1.415), 0.182, 0.10)
        rings[6] = ((0, -0.005, 1.50), 0.105, 0.075)
        rings = [(c, rx * sc[i_][0], ry * sc[i_][1]) for i_, (c, rx, ry) in enumerate(rings)]
    rr_ = [(F.w(T(c)), rx * g * s, ry * g * s) for c, rx, ry in rings]
    cols = [lo_c, lo_c if not vest else lo_c, torso_c, torso_c, torso_c, torso_c]
    if cl.get("style") == "leathers" and not vest:
        cols = [lo_c, lo_c, up_c, up_c, up_c, up_c]
    if vest:
        cols = [lo_c, (ORANGE if _orange(lo_c) else vest), vest, SILVER, vest, vest]
    elif cl.get("stripe"):
        cols[3] = cl["stripe"]
    if shp and jacket:
        cols[1] = torso_c
    stack(o, rr_, cols, 8, F.r, cap0=True, cap_cols=(lo_c, torso_c), tile=T_(dt["torso"]) if dt else None,
          vr=(0.0, 1.0), seam=1.5 * math.pi)
    if dt and dt["hood"]:
        # the hood lying on the shoulders behind the neck: a low, wide fold
        box(o, F.w(T((0, -0.092 * g, 1.455))), F.r * 0.09 * g * s, F.f * 0.032 * s, UP * 0.032 * s, up_c,
            tile=T_("tr_hoodie"), st=(0.03, 0.93))
    if dt and dt["pack"] is not None:
        pc_ = dt["pack"]
        box(o, F.w(T((0, -0.115 * g - 0.075, 1.22))), F.r * 0.145 * s, F.f * 0.075 * s, UP * 0.21 * s, pc_,
            tile=T_("tr_fleece"), st=(0.03, 0.6))
        for sd in (-1, 1):                              # the straps over the shoulders
            p0, p1, p2 = T((0.10 * sd, -0.03, 1.47)), T((0.105 * sd, 0.112 * g, 1.33)), T((0.12 * sd, 0.105 * g, 1.13))
            limb(o, F, p0, p1, 0.02 * s, 0.02 * s, pc_, n=3)
            limb(o, F, p1, p2, 0.02 * s, 0.02 * s, pc_, n=3)
    # neck and head
    o.part = "neck"
    hz_ = 1.645 if shp else 1.665                        # shape: the head 2 cm lower on a shorter neck
    nk0, nk1 = F.w(T((0, 0.0, 1.45))), F.w(T((0, 0.01, hz_ - 0.095)))
    rn = 0.058 if shp else 0.055
    stack(o, [(nk0, rn * s, rn * s), (nk1, 0.05 * s, 0.05 * s)], [sk], 6, F.r, tile=T_("sk_skin") if dt else None)
    o.part = "head"
    hc = F.w(T((0, 0.015, hz_)))
    hair, cap = cl["hair"], cl.get("cap")
    bald = cl.get("bald")
    Fh = F
    if shp:
        a_ = math.radians(float(dt["head_yaw"]) * float(look) - yaw * 0.6)
        Fh = Frame(F.b, F.f * math.cos(a_) - F.r * math.sin(a_))
    hsz = 0.95 if female else 1.0

    def head_col(b_, j):
        front = 0 < j < 5                               # j around from the right, through the front (sin > 0)
        if cap is not None and b_ <= 1:
            return cap
        if b_ == 0:
            return sk if bald else hair
        if b_ in (1, 2) and not front:
            return sk if bald else hair
        if b_ == 1 and not bald:
            return hair
        return sk

    def head_col_az(b_, az):
        # by azimuth (textured heads): the face over the front +-70 deg, hair over the crown, sides and the back of
        # the head down to the nape
        sa = math.sin(az)
        if cap is not None and b_ <= 1:
            return cap
        if bald:
            return sk
        if b_ <= 1:
            return hair
        if b_ == 2:
            return sk if sa > 0.3 else hair
        if b_ == 3:
            return sk if sa > -0.5 else hair
        return sk

    if tx:
        o.part = "head_cap" if cap is not None else "head"
        fc_ = {"rows": fm.get("head_rows", FACE_ROWS), "eye": int(fm.get("eye_row", 3)), "s": s * hs * hsz} if fm else None
        sphere(o, hc, 0.083 * s * hs * hsz, 0.098 * s * hs * hsz, 0.115 * s * hs * hsz, Fh, head_col_az,
               tile=T_(dt["head"]), nose=0.012 * s if shp else 0.0, chin=0.014 * s if shp else 0.0,
               nl=int(fm.get("head_sides", 12)) if fm else 10, face=fc_)
        if fm and fm.get("ears", True):
            # ears: a small double-sided leaf either side at the eyes' height, set a little behind the middle
            o.part = "head"
            for sd_ in (-1, 1):
                ec = hc + Fh.r * sd_ * 0.081 * s * hs * hsz - Fh.f * 0.008 * s + UP * -0.012 * s
                ea, eb = Fh.f * 0.022 * s, UP * 0.032 * s
                q = [ec - ea - eb, ec + ea - eb * 0.8, ec + ea * 0.8 + eb, ec - ea + eb]
                nrm = Fh.r * sd_
                st_e = [(0.25 if sd_ > 0 else 0.75, 0.47)] * 4
                o.face(q if sd_ > 0 else q[::-1], nrm, sk, tile=T_(dt["head"]), st=st_e)
                o.face(q[::-1] if sd_ > 0 else q, -nrm, sk, tile=T_(dt["head"]), st=st_e)
    else:
        sphere(o, hc, 0.083 * s * hs * hsz, 0.098 * s * hs * hsz, 0.115 * s * hs * hsz, Fh, head_col)
    o.part = "head"
    if cap is not None:                                 # the peak
        a0 = hc + Fh.f * 0.06 * s + UP * 0.045 * s
        q = [a0 - Fh.r * 0.075 * s, a0 + Fh.r * 0.075 * s, a0 + Fh.r * 0.06 * s + Fh.f * 0.09 * s - UP * 0.015 * s,
             a0 - Fh.r * 0.06 * s + Fh.f * 0.09 * s - UP * 0.015 * s]
        o.face(q, UP, cap, tile=T_("cap"), st=[(0.5, 0.3)] * 4)
        o.face(q, -UP, cap, tile=T_("cap"), st=[(0.5, 0.3)] * 4)
    if shp and not bald and dt["hair_style"] in ("bob", "long"):
        # hair to the jaw (bob) or onto the back (long): an arc behind the head, both faces
        R = (0.083 * s * hsz * 1.07, 0.098 * s * hsz * 1.07)
        az_ = [math.radians(a) for a in np.linspace(195, 345, 5)]
        rows = [(hc + UP * 0.035 * s, 1.0), (hc - UP * 0.10 * s, 1.12)]
        if dt["hair_style"] == "long":
            rows.append((hc - UP * 0.30 * s - Fh.f * 0.05 * s, 1.25))
        pts = [[c_ + Fh.r * R[0] * k_ * math.cos(a) + Fh.f * R[1] * k_ * math.sin(a) for a in az_] for c_, k_ in rows]
        for r_ in range(len(rows) - 1):
            for i_ in range(len(az_) - 1):
                q = [pts[r_][i_], pts[r_][i_ + 1], pts[r_ + 1][i_ + 1], pts[r_ + 1][i_]]
                st = [(i_ / 4, 1 - r_ / 2), ((i_ + 1) / 4, 1 - r_ / 2), ((i_ + 1) / 4, 0.5 - r_ / 2), (i_ / 4, 0.5 - r_ / 2)]
                out = (q[0] + q[2]) / 2 - hc
                out[2] = 0.0
                o.face(q, out, hair, tile=T_("hair"), st=st)
                o.face(q, -out, hair, tile=T_("hair"), st=st)
    elif shp and not bald and dt["hair_style"] == "pony":
        p0 = hc - Fh.f * 0.085 * s + UP * 0.03 * s
        p1 = hc - Fh.f * 0.13 * s - UP * 0.17 * s
        stack(o, [(p0, 0.032 * s, 0.032 * s), (p1, 0.016 * s, 0.016 * s)], [hair], 5, Fh.f, cap1=True,
              tile=T_("hair"))
    # arms
    o.part = "arm"
    pz = POSES.get(pose, POSES["stand"])
    for sd in (1, -1):
        o.side = sd
        shx = (0.19 if not female else 0.175) if shp else 0.195
        shj = T((shx * sd, 0.0, 1.385 if shp else 1.405))
        if lean is not None:
            d_, h_ = lean
            el = np.array([0.21 * sd * s, (d_ - 0.12), h_ + 0.05])
            wr = np.array([0.11 * sd * s, (d_ + 0.12), h_ + 0.06])
        elif seat == "chair":
            el = np.array([0.22 * sd, 0.10, 0.70]) * s
            wr = np.array([0.14 * sd, 0.36, 0.60]) * s
        elif seat == "ground":
            el = np.array([0.21 * sd, 0.20, 0.42]) * s
            wr = np.array([0.08 * sd, 0.34, 0.44]) * s
        else:
            e_, w_ = pz.get("left") if (sd < 0 and pz.get("left")) else pz["arms"]
            if sd < 0 and not pz.get("left"):
                e_, w_ = (-e_[0], e_[1], e_[2]), (-w_[0], w_[1], w_[2])
            if female:
                e_, w_ = (e_[0] - 0.015 * sd, e_[1], e_[2]), (w_[0] - 0.01 * sd, w_[1], w_[2])
            el, wr = T(e_), T(w_)
        sl_c = up_c
        fa_c = sk if cl.get("bare_arms") else up_c
        if vest and cl.get("lower") is ORANGE:
            sl_c = fa_c = ORANGE
        if dt:
            # a T-shirt's sleeve ends above the elbow: the sleeve tile on the upper arm, skin below
            sl_t = T_("ar_sleeve")
            fa_t = T_("sk_skin") if fa_c is sk else T_("ar_sleeve")
        else:
            sl_t = fa_t = None
        ru_ = (0.061 if shp else 0.058) * g * s
        if fm and fm.get("shoulder", True):
            # detail.form: the top of the arm rounded over the shoulder (a dome above the joint, closed), not the open
            # square end of a tube standing out from the torso
            sa, ea = F.w(shj), F.w(el)
            ax_ = (sa - ea) / max(np.linalg.norm(sa - ea), 1e-9)
            top = sa + ax_ * 0.045 * s + F.r * (-0.012 * sd) * s
            stack(o, [(top, ru_ * 0.55, ru_ * 0.55), (sa, ru_, ru_), (ea, 0.047 * g * s, 0.047 * g * s)], [sl_c, sl_c],
                  nlimb, F.f, cap0=True, tile=sl_t, vr=(1.0, 0.5))
        else:
            limb(o, F, shj, el, ru_, 0.047 * g * s, sl_c, tile=sl_t, vr=(1.0, 0.5), n=nlimb)
        limb(o, F, el, wr, 0.046 * g * s, 0.036 * s, fa_c, tile=fa_t, vr=(0.5, 0.0), n=nlimb)
        if pz.get("hands", True) or seat or lean is not None:
            dv = (wr - el) / max(np.linalg.norm(wr - el), 1e-9)
            tip = wr + dv * 0.15 * s
            if fm:
                hand(o, F, wr, dv, s, sk, sd, T_("sk_skin"), pose=pose if (seat is None and lean is None) else "rest",
                     thumb=bool(fm.get("thumb", False)))
            else:
                limb(o, F, wr, tip, 0.038 * s, 0.03 * s, sk, n=4, cap1=True, tile=T_("sk_skin") if dt else None)
        o.part = "kit"
        if sd == 1 and pz.get("phone") and lean is None and not seat:
            pc = F.w(wr + np.array([-0.05, 0.06, 0.07]) * s)
            box(o, pc, F.r * 0.036 * s, F.f * 0.006, UP * 0.075 * s, (0.05, 0.05, 0.06))
        if sd == 1 and pz.get("flag") and lean is None and not seat:
            # a furled flag: the stick down and forward from the hand, the cloth rolled on its upper part
            fc = FLAGS[int(rr.integers(len(FLAGS)))]
            top, bot = wr + np.array([0.0, 0.10, 0.28]) * s, wr + np.array([0.02, 0.32, -0.55]) * s
            limb(o, F, top, bot, 0.012, 0.012, (0.25, 0.22, 0.18), n=4)
            mid = top + (bot - top) * 0.45
            limb(o, F, top + (bot - top) * 0.04, mid, 0.035, 0.03, fc, n=6, cap1=True)
        o.part = "arm"
    o.ao = None
    o.part, o.side = "", 0
    return o.tris


def chair(o, F, col, white=False):
    """A plastic garden chair (white, Braddan) or a folding camping chair under a seated person."""
    s_z = 0.44
    c = F.w((0, 0.02, s_z))
    if white:
        box(o, c, F.r * 0.24, F.f * 0.22, UP * 0.02, col)
        bk = F.w((0, -0.22, s_z + 0.24))
        box(o, bk, F.r * 0.22, F.f * 0.025 + UP * 0.0, UP * 0.22, col)
        for sx in (-1, 1):
            for sy in (-1, 1):
                limb(o, F, (0.21 * sx, 0.19 * sy, s_z), (0.24 * sx, 0.24 * sy, 0.0), 0.022, 0.018, col, n=3)
            box(o, F.w((0.25 * sx, 0.0, s_z + 0.20)), F.r * 0.025, F.f * 0.2, UP * 0.02, col)
    else:
        seat = [F.w((x, y, s_z - (0.04 if abs(x) < 0.1 else 0.0))) for x, y in ((-0.25, -0.2), (0.25, -0.2), (0.25, 0.22), (-0.25, 0.22))]
        o.face(seat, UP, col)
        o.face(seat[::-1], -UP, col)
        bk = [F.w(p) for p in ((-0.25, -0.2, s_z), (0.25, -0.2, s_z), (0.26, -0.30, s_z + 0.45), (-0.26, -0.30, s_z + 0.45))]
        o.face(bk, F.f, col)
        o.face(bk[::-1], -F.f, col)
        for sx in (-1, 1):
            limb(o, F, (0.26 * sx, -0.22, s_z + 0.02), (0.27 * sx, 0.25, 0.0), 0.012, 0.012, (0.15, 0.15, 0.16), n=3)
            limb(o, F, (0.26 * sx, 0.22, s_z + 0.02), (0.27 * sx, -0.25, 0.0), 0.012, 0.012, (0.15, 0.15, 0.16), n=3)
    return o.tris


# ----------------------------------------------------------------------------- motorbike on the side stand
BIKE_SHAPE = {
    # length, wheel radius, seat height, tank colour share, fairing, screen, upright bars
    "bike_sport": (2.05, 0.31, 0.83, True, True, False),
    "bike_naked": (2.10, 0.31, 0.81, False, False, True),
    "bike_adv": (2.30, 0.36, 0.88, True, False, True),
    "bike_tourer": (2.40, 0.33, 0.80, True, True, True),
}


def bike(o, base, fwd, lean, name, tint):
    """A motorbike on its side stand. base: ground point under the bike's middle; fwd: unit 3-vector, nose at -fwd
    (as the card bikes); lean: unit up-vector leaning onto the stand. About 230 triangles."""
    L, rw, seat_h, _paint_tank, fairing, upright = BIKE_SHAPE.get(name, BIKE_SHAPE["bike_naked"])
    nose = -np.asarray(fwd, float)
    nose[2] = 0.0
    nose /= np.linalg.norm(nose)
    up = np.asarray(lean, float)
    side = np.cross(up, nose)
    side /= np.linalg.norm(side)
    b = np.asarray(base, float)
    W = lambda a, h, s_=0.0: b + nose * a + up * h + side * s_          # noqa: E731  a: + towards the nose
    dark, tyre, metal, black = (0.12, 0.12, 0.13), (0.07, 0.07, 0.07), (0.62, 0.63, 0.65), (0.05, 0.05, 0.05)
    wb = L / 2 - rw - 0.05
    for a_, wr_ in ((wb, rw), (-wb, rw)):              # wheels: 10-sided tread and two rims
        n = 10
        cen = W(a_, wr_)
        ring = [cen + nose * wr_ * math.cos(2 * math.pi * j / n) + up * wr_ * math.sin(2 * math.pi * j / n) for j in range(n)]
        hw = 0.07 if name != "bike_sport" else 0.09
        for j in range(n):
            p0, p1 = ring[j], ring[(j + 1) % n]
            o.face([p0 - side * hw, p1 - side * hw, p1 + side * hw, p0 + side * hw], (p0 + p1) / 2 - cen, tyre)
        for sd in (-1, 1):
            rim = [cen + (p - cen) * 0.72 + side * sd * hw for p in ring]
            o.face(rim if sd > 0 else rim[::-1], side * sd, dark if name != "bike_adv" else metal)
            ann = [cen + (p - cen) + side * sd * hw for p in ring]
            for j in range(n):
                q = [ann[j], ann[(j + 1) % n], rim[(j + 1) % n], rim[j]]
                o.face(q, side * sd, tyre)
    # forks: from the front axle up and back to the head
    head = W(wb - 0.22, seat_h + 0.12)
    for sd in (-1, 1):
        stack(o, [(W(wb, rw, 0.09 * sd), 0.022, 0.022), (head + side * 0.08 * sd, 0.025, 0.025)], [metal if name != "bike_sport" else (0.70, 0.55, 0.10)], 4, side)
    # engine block, swing arm, frame
    box(o, W(0.02, rw + 0.10), nose * 0.22, side * 0.14, up * 0.16, dark)
    stack(o, [(W(-wb, rw), 0.03, 0.03), (W(-0.18, rw + 0.10), 0.035, 0.035)], [black], 4, side)
    # tank and seat, tail
    tank_c = tint
    stack(o, [(W(wb - 0.30, seat_h + 0.05), 0.12, 0.14), (W(0.18, seat_h + 0.06), 0.16, 0.15), (W(-0.05, seat_h - 0.02), 0.13, 0.10)],
          [tank_c, tank_c], 6, side, cap0=True, cap1=True, cap_cols=(tank_c, tank_c))
    box(o, W(-0.30, seat_h - 0.03), nose * 0.25, side * 0.13, up * 0.04, black)
    stack(o, [(W(-0.50, seat_h - 0.02), 0.08, 0.10), (W(-L / 2 + 0.15, seat_h + 0.08), 0.03, 0.05)], [tint], 5, side, cap1=True)
    # exhaust on the right (the far side from the stand)
    ex_s = -0.16
    stack(o, [(W(0.0, rw - 0.05, ex_s), 0.04, 0.04), (W(-0.55, rw + 0.12, ex_s - 0.02), 0.06, 0.06)],
          [metal], 6, up, cap1=True, cap_cols=(metal, black))
    # bars, mirrors
    bh = head + up * (0.16 if upright else 0.02) - nose * (0.08 if upright else 0.0)
    stack(o, [(bh - side * (0.38 if upright else 0.30), 0.014, 0.014), (bh + side * (0.38 if upright else 0.30), 0.014, 0.014)],
          [black], 4, up, cap0=True, cap1=True)
    # headlamp, fairing and screen
    if fairing:
        stack(o, [(W(wb - 0.05, seat_h + 0.02), 0.05, 0.06), (W(wb - 0.32, seat_h - 0.05), 0.20, 0.17), (W(wb - 0.52, rw + 0.05), 0.18, 0.12)],
              [tint, tint], 6, side, cap0=True, cap_cols=(tint, tint))
        scr = [W(wb - 0.10, seat_h + 0.13, -0.10), W(wb - 0.10, seat_h + 0.13, 0.10), W(wb - 0.30, seat_h + 0.32, 0.09),
               W(wb - 0.30, seat_h + 0.32, -0.09)]
        o.face(scr, nose + up, (0.18, 0.20, 0.24))
        o.face(scr[::-1], -nose - up, (0.18, 0.20, 0.24))
    else:
        stack(o, [(W(wb - 0.12, seat_h + 0.10), 0.09, 0.09), (W(wb - 0.20, seat_h + 0.10), 0.09, 0.09)],
              [black], 6, side, cap0=True, cap_cols=((0.85, 0.85, 0.80), black))
    # side stand: from under the left footrest to the ground
    stack(o, [(W(0.05, rw - 0.05, 0.12), 0.012, 0.012), (b + nose * 0.15 + side * 0.32 + UP * 0.01, 0.012, 0.012)], [black], 3, up)
    return o.tris


# ----------------------------------------------------------------------------- vehicle fronts
def vehicle_front(o, c, f, s, up, L, Wd, belt, nose_h, screen_a, tint):
    """Front of a parked car or van (nose at c - f L/2): bumper, grille, two lamps, a plate, wing mirrors. ~50 tris."""
    n = c - f * (L / 2)
    dark, lamp, plate = (0.08, 0.08, 0.09), (0.85, 0.86, 0.84), (0.92, 0.92, 0.90)
    box(o, n + up * 0.38 - f * 0.03, f * 0.06, s * (Wd / 2 - 0.02), up * 0.12, dark)
    g_h = min(belt - 0.15, nose_h - 0.12)
    box(o, n + up * (0.50 + (g_h - 0.50) / 2) - f * 0.005, f * 0.01, s * Wd * 0.22, up * max((g_h - 0.50) / 2, 0.05), dark)
    for k in (-1, 1):
        box(o, n + up * (g_h - 0.03) + s * k * Wd * 0.36 - f * 0.008, f * 0.01, s * 0.13, up * 0.06, lamp)
        m0 = c + f * (screen_a - L / 2) + s * k * (Wd / 2 + 0.10) + up * (belt + 0.10)
        box(o, m0, f * 0.04, s * 0.09, up * 0.07, tint)
    box(o, n + up * 0.38 - f * 0.095, f * 0.005, s * 0.26, up * 0.055, plate)
    return o.tris


# ----------------------------------------------------------------------------- gazebos and marquees
def _bar(lay, kind, look, x, y, P, a, b, r=0.025):
    """A square bar from a to b (world), in an atlas look."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = b - a
    ax /= max(np.linalg.norm(ax), 1e-9)
    e1, e2 = _perp(ax, np.array([0.0, 0.0, 1.0]) if abs(ax[2]) < 0.9 else np.array([1.0, 0.0, 0.0]))
    cs = [e1 * r + e2 * r, -e1 * r + e2 * r, -e1 * r - e2 * r, e1 * r - e2 * r]
    for k in range(4):
        q = [a + cs[k], a + cs[(k + 1) % 4], b + cs[(k + 1) % 4], b + cs[k]]
        lay.look(kind, look, x, y, [P(*p) for p in q], cs[k] + cs[(k + 1) % 4], corners=False)
    return 8


def _quad2(lay, kind, look, x, y, P, q, nrm):
    lay.look(kind, look, x, y, [P(*p) for p in q], nrm, corners=False)
    lay.look(kind, look, x, y, [P(*p) for p in q[::-1]], -np.asarray(nrm, float), corners=False)


def gazebo(lay, x, y, z, t, f, P, look="steel_white", kind="Spectators", size=(3.0, 3.0), surface=None):
    """A pop-up gazebo, `size` (along the road, across) m: telescopic legs (a leg every 3 m along), scissor truss
    between them under the eave, a low pitched canopy (hipped over a ridge when longer than wide), a 0.25 m valance,
    a sandbag at each foot. Same footprint centre as the old 3 x 3 m gazebo. ~250 triangles for 3 x 3 m."""
    t = np.array([t[0], t[1], 0.0]) / max(np.hypot(t[0], t[1]), 1e-9)
    f = np.array([f[0], f[1], 0.0]) / max(np.hypot(f[0], f[1]), 1e-9)
    c = np.array([x, y, z - 0.05])
    A, B = float(size[0]) / 2, float(size[1]) / 2
    eave, peak, val = 2.05, 2.05 + 0.24 * min(A, B) * 2 / 1.5 * 0.75, 0.25
    na = max(1, int(round(2 * A / 3.0)))
    legs = []
    for k in range(na + 1):
        a = -A + 2 * A * k / na
        for b in (-B, B):
            legs.append((a, b))
    for a, b in ((-A, 0.0), (A, 0.0)) if B > 2.0 else ():
        legs.append((a, b))
    gz = lambda a, b: float(surface(np.array([c[0] + t[0] * a + f[0] * b]), np.array([c[1] + t[1] * a + f[1] * b]))[0]) - 0.05 \
        if surface is not None else c[2]                                                       # noqa: E731
    W = lambda a, b, h: c + t * a + f * b + UP * h                                             # noqa: E731
    for a, b in legs:
        g0 = gz(a, b) - c[2] if surface is not None else 0.0
        _bar(lay, kind, "steel_grey", x, y, P, W(a, b, g0 - 0.25), W(a, b, eave), 0.022)
        # sandbag on the foot
        sb = W(a, b, g0 + 0.06)
        for q, nrm in _box_faces(sb, t * 0.16, f * 0.10, UP * 0.06):
            lay.look(kind, "trim_black", x, y, [P(*p) for p in q], nrm, corners=False)
    # scissor truss round the eave: an X in each bay
    ring = []
    for k in range(na):
        ring.append(((-A + 2 * A * k / na, -B), (-A + 2 * A * (k + 1) / na, -B)))
        ring.append(((-A + 2 * A * k / na, B), (-A + 2 * A * (k + 1) / na, B)))
    ring += [((-A, -B), (-A, B)), ((A, -B), (A, B))]
    for (a0, b0), (a1, b1) in ring:
        _bar(lay, kind, "steel_grey", x, y, P, W(a0, b0, eave - 0.30), W(a1, b1, eave), 0.015)
        _bar(lay, kind, "steel_grey", x, y, P, W(a0, b0, eave), W(a1, b1, eave - 0.30), 0.015)
    # canopy: hipped roof over a ridge along t (a point when square), both faces
    r0, r1 = (-(A - B), 0.0) if A > B else (0.0, 0.0)
    rA, rB = W(r0, 0.0, peak), W(-r0, 0.0, peak)
    corner = [W(-A, -B, eave), W(A, -B, eave), W(A, B, eave), W(-A, B, eave)]
    faces = [([corner[0], corner[1], rB, rA], -f), ([corner[2], corner[3], rA, rB], f),
             ([corner[1], corner[2], rB], t), ([corner[3], corner[0], rA], -t)]
    for q, d in faces:
        q = [p for k, p in enumerate(q) if k == 0 or np.linalg.norm(p - q[k - 1]) > 1e-6]
        nrm = d * 0.35 + UP
        if len(q) >= 3:
            _quad2(lay, kind, look, x, y, P, q, nrm)
    for k in range(4):
        a_, b_ = corner[k], corner[(k + 1) % 4]
        out = (a_ + b_) / 2 - c
        out[2] = 0.0
        _quad2(lay, kind, look, x, y, P, [a_ - UP * val, b_ - UP * val, b_, a_], out)


def _box_faces(c, ax, ay, az):
    out = []
    for u, v, w in ((ax, ay, az), (-ax, ay, -az), (ay, az, ax), (-ay, az, -ax), (az, ax, ay), (-az, ax, -ay)):
        out.append(([c + u + s * v + t_ * w for s, t_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], u))
    return out


def marquee(lay, x, y, z, t, f, P, length=9.0, width=6.0, kind="Spectators", wall_look="steel_white",
            roof_look="canvas_white", surface=None):
    """A frame marquee: aluminium uprights every 3 m, ridge roof (eave 2.3 m, ridge 2.3 + width / 5 m), white PVC
    walls and gables with a row of window panels, the side towards the road (f) open. Centre at (x, y)."""
    t = np.array([t[0], t[1], 0.0]) / max(np.hypot(t[0], t[1]), 1e-9)
    f = np.array([f[0], f[1], 0.0]) / max(np.hypot(f[0], f[1]), 1e-9)
    c = np.array([x, y, z - 0.05])
    A, B = length / 2, width / 2
    eave, ridge = 2.3, 2.3 + width / 5.0
    W = lambda a, b, h: c + t * a + f * b + UP * h                     # noqa: E731
    n = max(1, int(round(length / 3.0)))
    for k in range(n + 1):
        a = -A + length * k / n
        for b in (-B, B):
            _bar(lay, kind, "steel_grey", x, y, P, W(a, b, -0.3), W(a, b, eave), 0.04)
        _bar(lay, kind, "steel_grey", x, y, P, W(a, -B, eave), W(a, 0.0, ridge), 0.035)
        _bar(lay, kind, "steel_grey", x, y, P, W(a, B, eave), W(a, 0.0, ridge), 0.035)
    for b in (-B, B):
        sgn = 1.0 if b > 0 else -1.0
        _quad2(lay, kind, roof_look, x, y, P, [W(-A, b, eave), W(A, b, eave), W(A, 0.0, ridge), W(-A, 0.0, ridge)],
               f * sgn * 0.5 + UP)
    # walls: the far side (away from the road) and the two gables; the road side open
    for k in range(n):
        a0, a1 = -A + length * k / n, -A + length * (k + 1) / n
        _quad2(lay, kind, wall_look, x, y, P, [W(a0, -B, -0.3), W(a1, -B, -0.3), W(a1, -B, eave), W(a0, -B, eave)], -f)
        win = [W(a0 + 0.4, -B - 0.02, 1.0), W(a1 - 0.4, -B - 0.02, 1.0), W(a1 - 0.4, -B - 0.02, 1.8), W(a0 + 0.4, -B - 0.02, 1.8)]
        lay.look(kind, "window", x, y, [P(*p) for p in win[::-1]], -f, corners=False)
    for a in (-A, A):
        sg = 1.0 if a > 0 else -1.0
        _quad2(lay, kind, wall_look, x, y, P, [W(a, -B, -0.3), W(a, B, -0.3), W(a, B, eave), W(a, -B, eave)], t * sg)
        _quad2(lay, kind, wall_look, x, y, P, [W(a, -B, eave), W(a, B, eave), W(a, 0.0, ridge)], t * sg)


def tent_size(notes):
    """(kind, along, across) from a film row's notes: 'marquee' rows a frame marquee of the length given ('about
    15 m'; 9 m when none), else a gazebo of the size given ('3 x 6 m'; 3 x 3 when none). SEEN where the notes give it."""
    import re
    n_ = notes.lower()
    m2 = re.search(r"(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)\s*m", n_)
    m1 = re.search(r"about\s+(\d+(?:\.\d+)?)\s*m\b", n_)
    if "marquee" in n_ and "or hospitality building" not in n_:
        L_ = float(m1.group(1)) if m1 else 9.0
        L_ = float(np.clip(L_, 6.0, float((cfg().get("marquees") or {}).get("max_length_m", 30.0))))
        return "marquee", L_, 6.0 if not re.search(r"large|hospitality", n_) else 9.0
    if m2:
        a, b = sorted((float(m2.group(1)), float(m2.group(2))))
        return "gazebo", float(np.clip(b, 2.0, 9.0)), float(np.clip(a, 2.0, 6.0))
    return "gazebo", 3.0, 3.0
