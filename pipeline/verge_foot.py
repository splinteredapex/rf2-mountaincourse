"""The verge strip at the foot of hedges, banks and walls (T-012, 19 Dec 2026; scenery.verge_foot).

Chris, 19 Dec, after the drive of 0.39.1 and the 2018 game video (docs/game-video-2018-technique.md lesson 3, "the foot
is never seen"): within 5 m the foot of every hedge, sod bank and wall met flat ground on a hard line. The near-field
tufts (pipeline/hedgerow.py) put about one plant a metre at a hedge's foot, each two small crossed cards: a dotted line,
not a strip. review-v0.40.4 finding 5: Glen Helen's left bank (15,300 L) and the Nook lane (59,610 L) read as painted
planes where the films show fern and bracken over the whole face.

What the films show (data/verge_survey.csv, 19 Dec: the 2023 onboard every 250 m and the 2025 Harrison onboard every
500 m of the lowland lap, each side read at full size; SEEN): along the rural hedges and banks a strip of long grass
0.3-1 m tall, 0.3-1.5 m wide, with seed heads, bracken and fern in it in the glens and on the banks (18,500 L, 15,300 L,
15,750 R, 59,610 L); short mown grass on some wide verges (Ballaugh 27,000); nothing at all in the villages and towns
(kerb and footway to the wall). **No umbellifers**: in race fortnight the cow parsley is over; the white in the hedges
is hawthorn blossom, and the one or two white specks at a foot (11,750 L, 30,000 R) are uncertain. So the strip is long
grass with fern, not the game video's white froth; cow parsley only where a survey row flags it.

What is drawn (kind NearTufts, material veg_hedge: the hedgerow tufts' own cells and objects, no new texture, no new
object kind; Full detail only, no shadow, no collision):

    back row   cut-out cards of long grass standing along the foot, every `back.every_m`, each turned a little toward the
               road and overlapping the next, so the join of ground and face is behind growth; fern tufts in it where
               the row says fern, nettle and bramble where it says so, cow parsley where it says umbel
    front row  shorter grass cards toward the road, every `front.every_m` (long and fern strips only)
    fern banks the faces the review named, covered in fern tufts in rows up the face (`fern_banks`, SEEN entries)

Two levels: LOD0 every card (to performance.lod.kinds NearTufts switch_m + the cell's radius), LOD1 every `lod1_every`
back-row card (to draw_m NearTufts, 160 m). Never on tarmac, a pavement row, a junction or mouth row, a side road, the
pit strip, within `sign_clear_m` of a sign on that side, or within `clear_m` of the road edge (any vertex); none above
scenery.moor_bank_above_m (the Mountain has its own moor fringe) nor in `skip_m` (2.0-2.5 km: the one stretch under the
fps floor; 40.9-55.4 km: the Mountain). Every card is listed in build/<section>/verge_foot.csv.

SEEN: where each strip kind grows and its width and height class (the survey rows, film and time in each row).
ESTIMATED: the rule where no row is near (long grass at an uncut hedge or bank, short at a clipped hedge or wall), card
sizes, spacing, turns, the fern banks' row heights. Switch: scenery.verge_foot.enabled (false = the ground as lap 0.40.12).
"""
import csv
import math
from pathlib import Path

import numpy as np

import hedgeart

KIND = "NearTufts"
MAT = "veg_hedge"
TINT = (0.95, 0.95, 0.88)          # as hedgerow.TINT: the drawn greens a little dulled

DEFAULTS = {
    "enabled": False,
    "data": "data/verge_survey.csv",
    "films": ["video_2023", "video_harrison"],     # in order of trust
    "near_m": 80.0,                 # a "none" row (village, kerb) holds this far either way
    "hold_m": 130.0,                # any other row holds this far (the survey is every 250 m)
    "skip_m": [[2000, 2500], [40900, 55400]],
    "clear_m": 0.3,                 # no vertex nearer the road edge than this
    "face_clear_m": 0.1,            # on a bank's lower face at the road edge (no verge): its cards stand along the face
    "sign_clear_m": 4.0,            # no card within this (along the road) of a sign on that side
    "step_m": 0.15,                 # edge resampling
    "width_m": [0.5, 1.5],          # the strip's width, clamped (SEEN class 0.3-3 m)
    "lod1_every": 3,
    "lod1_margin": 3.0,             # a cell keeps a LOD1 only where its LOD0 has this many times its triangles
    "lod1_min_tris": 40,            # and at least this many (a cell of a few cards: LOD0 alone)
    "foot": 0.55,                   # card foot shade (share of the tint): the dark foot that hides the join
    "back": {"every_m": 0.45, "card_w": [0.75, 1.05], "turn": [0.25, 0.6]},
    "front": {"every_m": 0.9, "card_w": [0.6, 0.9], "scale": 0.6},
    "heights": {"short": [0.15, 0.3], "long": [0.45, 0.9], "fern": [0.5, 0.85]},
    "shares": {"fern_in_long": 0.22, "fern_in_fern": 0.55, "nettle": 0.15, "umbel": 0.15},
    "walls": True,                  # the foot of rural stone walls (rows that say long or fern; rule: short)
    "fern_banks": [],
    # T-012 part 2: the skirt on a hedge's lower face where it stands at the kerb, and the band (see _skirt, _band)
    "skirt": {"enabled": False},
    "band": {"enabled": False},
}


def cfg_of(sc_cfg):
    c = {**DEFAULTS, **(sc_cfg.get("verge_foot") or {})}
    for k in ("back", "front", "heights", "shares"):
        c[k] = {**DEFAULTS[k], **((sc_cfg.get("verge_foot") or {}).get(k) or {})}
    return c


# ----------------------------------------------------------------------------- the survey
def load_survey(path, films):
    """side -> sorted list of (station, strip, width_m, height_m, umbel, fern, bramble, film, t_s, edge) from
    data/verge_survey.csv: rows of the named films whose strip is read (not unclear) and confidence not low."""
    out = {"L": [], "R": []}
    path = Path(path)
    if not path.exists():
        return out
    rank = {f: i for i, f in enumerate(films)}
    for r in csv.DictReader(path.open(encoding="utf-8")):
        if r["film"] not in rank or r["side"] not in out:
            continue
        if r["strip"] in ("unclear", "") or r.get("confidence") == "low":
            continue
        strip = "none" if r["edge"] in ("pavement", "building") else r["strip"]
        out[r["side"]].append((float(r["station_m"]), strip, float(r["width_m"] or 0), float(r["height_m"] or 0),
                               int(r["umbel"] or 0), int(r["fern"] or 0), int(r["bramble"] or 0), r["film"],
                               r["t_s"], r["edge"], rank[r["film"]]))
    for k in out:
        out[k].sort()
    return out


def strip_at(samples, s, near_m, hold_m):
    """The survey row that decides the strip at station s on one side, or None (then the rule): the nearest row of the
    most trusted film within hold_m (a "none" row only within near_m)."""
    best = None
    for row in samples:
        d = abs(row[0] - s)
        lim = near_m if row[1] == "none" else hold_m
        if d > lim:
            continue
        key = (row[10], d)
        if best is None or key < best[0]:
            best = (key, row)
    return best[1] if best else None


def rule_strip(ek, clipped):
    """ESTIMATED where no survey row is near: long grass at an uncut hedge or bank, short at a clipped hedge or wall."""
    if ek == "wall" or clipped:
        return "short"
    return "long"


def in_ranges(s, ranges):
    return any(float(a) <= s <= float(b) for a, b in ranges)


# ----------------------------------------------------------------------------- one card
def card(mesh, P, root, along, toward, w, h, look, rng, tint, foot, corners=None):
    """A single-sided cut-out card standing at root (x, y, z), spanning w along `along` (unit, horizontal), h tall
    (the plant's height; the card is h / FILL), facing `toward` (the road). Two triangles."""
    names = hedgeart.LOOKS[look]
    H = h / hedgeart.FILL[look]
    rect = hedgeart.cell_rect(names[int(rng.integers(0, len(names)))])
    a = np.asarray(root, float) - along * w / 2
    b = np.asarray(root, float) + along * w / 2
    up = np.array([0.0, 0.0, H])
    # the card's own normal, on the side the road sees (Mesh.face winds the quad to it)
    n = np.array([-along[1], along[0], 0.0])
    if float(n[0] * toward[0] + n[1] * toward[1]) < 0:
        n = -n
    t_top = tuple(float(c) for c in tint)
    t_foot = tuple(float(c) * foot for c in tint)
    hedgeart._quad(mesh, P, a, b, up, rect, t_foot, t_top, n, (root[0], root[1], root[2] + 0.4 * h), double=False,
                   flip=bool(rng.random() < 0.5))
    if corners is not None:
        corners.extend([a[:2], b[:2]])          # the card is upright: its top corners stand over these
    return w * H


def _turned(tg, toward, ang):
    """The along-edge unit vector turned by ang (radians) so the card's face looks a little toward the road."""
    c, s_ = math.cos(ang), math.sin(ang)
    v = np.array([tg[0] * c - tg[1] * s_, tg[0] * s_ + tg[1] * c, 0.0])
    return v / max(np.linalg.norm(v), 1e-9)


def reach(along, toward, w):
    """How far toward the road (metres from the root) a card of width w along `along` reaches."""
    return abs(float(along[0] * toward[0] + along[1] * toward[1])) * w / 2


# ----------------------------------------------------------------------------- placing
def place(sc, lay, surface, P):
    """Lay the foot strip for every hedge, bank and wall drawn so far (Scenery.edge_log). Returns stats."""
    cfg = cfg_of(sc.c)
    if not cfg.get("enabled", False):
        return {}
    from styles import rng_for
    import hedgerow
    root_dir = Path(getattr(sc, "work", sc.root))
    samples = load_survey(root_dir / cfg["data"], list(cfg["films"]))
    cells = hedgerow.survey_cells(root_dir / "data/roadside_survey.csv")
    moor_z = float(sc.c.get("moor_bank_above_m", 230.0))
    clear = float(cfg["clear_m"])
    step = float(cfg["step_m"])
    w0, w1 = (float(v) for v in cfg["width_m"])
    skip = [tuple(map(float, r)) for r in cfg.get("skip_m") or []]
    sh = cfg["shares"]
    hts = cfg["heights"]
    bk, fr = cfg["back"], cfg["front"]
    l1_every = max(1, int(cfg["lod1_every"]))
    foot = float(cfg["foot"])
    sc.junctions()
    signs = {}
    for i_s, sd_s in getattr(sc, "_sign_rows", []) or []:
        signs.setdefault(sd_s, []).append(float(sc.st[int(i_s)]))
    signs = {k: np.array(sorted(v)) for k, v in signs.items()}
    fern_banks = [b for b in cfg.get("fern_banks") or [] if b.get("enabled", True)]
    crest_ids = sc.__dict__.get("_slope_crest_ids", set())
    logs = list(sc.__dict__.get("edge_log", []))

    def _key(d_):
        d_ = np.asarray(d_, float)
        return (len(d_), round(float(d_[0, 0]), 2), round(float(d_[0, 1]), 2), round(float(d_[-1, 0]), 2), round(float(d_[-1, 1]), 2))
    bank_keys = {_key(d) for d, h, w, mat, kind, base in logs if mat == "bank" and len(d) > 1}
    # banks that carry a hedge (the hedge is logged first with the bank's own line): the skirt takes their face too
    hedge_keys = {_key(d) for d, h, w, mat, kind, base in logs if mat == "hedge" and float(base) <= 0.2 and len(d) > 1}
    st = {"cards": 0, "lod1": 0, "fern_bank_tufts": 0, "by_kind_m": {}, "by_basis_m": {"SEEN": 0.0, "ESTIMATED": 0.0},
          "by_look": {}, "area0_m2": 0.0, "area1_m2": 0.0, "edges": 0}
    rows = []
    lod1_before = {k_: m_.tris for k_, m_ in getattr(lay, "parts_lod1", {}).items()}   # the cells this adds to, below
    st["min_clear_m"] = 99.0
    st["in_guard"] = 0

    def probe(pts):
        """(nearest corner past the road edge, on a guarded place) for points (n, 2), without counting."""
        pts = np.asarray(pts, float).reshape(-1, 2)
        j_, o2_, _ = surface.station_offset(pts[:, 0], pts[:, 1])
        mc = float(np.min(np.abs(o2_) - sc.half[j_]))
        c2_ = np.where(o2_ > 0, 0, 1)
        g = bool(sc.on_tarmac(surface, pts[:, 0], pts[:, 1], 0.0).any() or sc.on_side_road(pts[:, 0], pts[:, 1], 0.0).any())
        for nm_ in ("pav", "junc", "mouth_gw"):
            if getattr(sc, nm_, None) is not None:
                g |= bool(getattr(sc, nm_)[j_, c2_].any())
        return mc, g

    def fits(pts, need):
        """A card whose corners are all need m or more past the road edge and none on a guarded place."""
        mc, g = probe(pts)
        return (mc >= need - 0.005) and not g

    def audit(pts):
        """The card's nearest corner to the road edge (m past it; negative = over the tarmac) and whether any corner lies
        on a pavement, junction or mouth row, a mouth's or the pit's tarmac, or a side road (1 = yes). Written per card
        to verge_foot.csv and summed in the stats (verge_foot.check reads them)."""
        mc, g = probe(pts)
        st["min_clear_m"] = min(st["min_clear_m"], round(mc, 3))
        st["in_guard"] += int(g)
        return round(mc, 3), int(g)

    def look_count(look):
        st["by_look"][look] = st["by_look"].get(look, 0) + 1

    for li, (d, h, w, mat, kind, base) in enumerate(logs):
        mat = str(mat)
        if mat == "hedge":
            if float(base) <= 0.2 and len(d) > 1 and _key(d) in bank_keys:
                continue                     # logged before it was drawn as a bank with a hedge (hedgerow.place)
            ek = "hedge"
        elif mat in ("bank", "moor_bank", "rock") and float(w) >= 1.0 and id(d) not in crest_ids:
            ek = "bank"
        elif cfg.get("walls", True) and mat.startswith(("stone_wall", "wall_moor")) and kind in ("Walls", None):
            ek = "wall"
        else:
            continue
        if float(base) > 0.3:
            continue                         # a hedge standing on a bank: its foot is the bank's top
        d = np.asarray(d, float)
        if len(d) < 2:
            continue
        s0 = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d[:, :2], axis=0), axis=1))]
        if s0[-1] < 1.0:
            continue
        rng = rng_for(("verge_foot", ek, mat, len(d), *(int(round(float(v) * 10)) for v in (d[0, 0], d[0, 1], d[-1, 0], d[-1, 1]))))
        si = np.arange(rng.uniform(0, step), s0[-1], step)
        q = np.c_[np.interp(si, s0, d[:, 0]), np.interp(si, s0, d[:, 1])]
        tg = np.c_[np.interp(si, s0, np.gradient(d[:, 0])), np.interp(si, s0, np.gradient(d[:, 1]))]
        tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9)
        nr = np.c_[-tg[:, 1], tg[:, 0]]
        i_, o_, _ = surface.station_offset(q[:, 0], q[:, 1])
        toward = -np.sign(o_)[:, None] * np.c_[sc.le[i_], sc.ln[i_]]
        fn = nr * np.sign((nr * toward).sum(1) + 1e-9)[:, None]
        hw = float(w) / 2
        past = np.abs(o_) - sc.half[i_]              # the edge's centre line past the road edge
        room = past - hw                             # the foot's distance from the road edge
        zg = surface(q[:, 0], q[:, 1])
        col = np.where(o_ > 0, 0, 1)
        side = np.where(o_ > 0, "L", "R")
        stn = sc.st[i_]
        # ground: the strip stands on the verge in front of the foot; face: a bank to the road edge (no verge) takes it
        # on its lower face (the foot of Glen Helen's and Laurel Bank's banks stands at the white line)
        on_ground = room > clear + 0.15
        cf_ = float(cfg["face_clear_m"])
        on_face = ~on_ground & (ek == "bank") & (past - hw * float(hedgerow._profile("bank", 0.1)) + 0.04 > cf_ + 0.04)
        ok = (on_ground | on_face) & (room < 6.0) & (zg <= moor_z)
        base_ok = (room < 6.0) & (zg <= moor_z)          # the fern banks' guard (their tufts keep clear_m on their own)
        dr = st.setdefault("dropped_m", {})
        dr[ek + "_logged"] = round(dr.get(ek + "_logged", 0.0) + len(si) * step, 1)
        dr["no_room"] = round(dr.get("no_room", 0.0) + float((~(on_ground | on_face) | (room >= 6.0)).sum()) * step, 1)
        guard = np.ones(len(si), bool)
        # pavements, junctions and the mouths of public roads (mouth_gw), where set. Not scenery.mouth: it marks 5 rows
        # either side of every mapped way within 9 m (tracks, paths, drives): 513 m of 18.2-18.8 km; a drive or gate
        # is a gap in the edge, and the strip follows only the edge drawn
        for nm_ in ("pav", "junc", "mouth_gw"):
            if getattr(sc, nm_, None) is not None:
                g_ = getattr(sc, nm_)[i_, col]
                dr["by_" + nm_] = round(dr.get("by_" + nm_, 0.0) + float((ok & g_).sum()) * step, 1)
                guard &= ~g_
        sk_ = np.array([in_ranges(float(s_), skip) for s_ in stn], bool)
        dr["by_skip"] = round(dr.get("by_skip", 0.0) + float((ok & sk_).sum()) * step, 1)
        guard &= ~sk_
        for sd_, arr in signs.items():
            if len(arr):
                j_ = np.clip(np.searchsorted(arr, stn), 1, len(arr) - 1)
                near_ = np.minimum(np.abs(arr[j_] - stn), np.abs(arr[j_ - 1] - stn)) < float(cfg["sign_clear_m"])
                guard &= ~(near_ & (side == sd_))
        dr["guards"] = round(dr.get("guards", 0.0) + float((ok & ~guard).sum()) * step, 1)
        base_ok &= guard
        ok &= guard
        if not base_ok.any():
            continue
        st["edges"] += 1
        # the strip's kind, per sample (decided on the 10 m cell to keep runs, not per point)
        dec = {}
        bandw = {}
        drawn = set()
        last_back = -1e9
        last_front = -1e9
        n_back = 0
        fb_ = [b for b in fern_banks if ek == "bank"]
        fb_rep = [b for b in fb_ if b.get("replace_strip", False)]
        for k in np.flatnonzero(ok):
            key = (side[k], int(stn[k] // 10))
            if key not in dec:
                row = strip_at(samples[side[k]], float(stn[k]), float(cfg["near_m"]), float(cfg["hold_m"]))
                cl_ = cells.get(key)
                clipped = bool(cl_ and (cl_[3] or hedgerow.says_clipped(cl_[2])))
                if row is None:
                    kind_s, wid, hgt, flags, basis = rule_strip(ek, clipped), 0.8, 0.0, (0, 0, 0), "ESTIMATED"
                else:
                    kind_s, wid, hgt, flags = row[1], row[2], row[3], (row[4], row[5], row[6])
                    basis = f"SEEN {row[7]} {row[8]} s ({row[0]:.0f} m)"
                    if ek == "wall" and kind_s not in ("long", "fern"):
                        kind_s = "short" if kind_s in ("short", "umbel", "bramble") else kind_s
                if clipped and kind_s in ("long", "fern", "umbel", "bramble"):
                    kind_s = "short"                 # a clipped hedge's foot is kept (near_tufts.clipped_v2)
                if kind_s in ("umbel", "bramble"):
                    flags = (int(kind_s == "umbel") or flags[0], flags[1], int(kind_s == "bramble") or flags[2])
                    kind_s = "long"
                dec[key] = (kind_s, wid, hgt, flags, basis)
                bandw[key] = float(row[2]) if (row is not None and kind_s in ("long", "fern")) else 0.0
            kind_s, wid, hgt, flags, basis = dec[key]
            if kind_s not in ("short", "long", "fern"):
                continue
            if fb_rep and any(side[k] == b_.get("side", "L") and float(b_["from"]) <= float(stn[k]) <= float(b_["to"]) for b_ in fb_rep):
                continue                         # a fern bank with replace_strip: its fronds are the foot's cover there
            sk = float(si[k])
            tw = toward[k]
            f_n = fn[k]
            if on_ground[k]:
                width = float(np.clip(wid if wid > 0 else 0.8, w0, w1))
                width = min(width, float(room[k]) - clear)
                fz0 = 0.0
                x_foot = q[k] + f_n * hw                   # the face's foot on the road side
                z_foot = None
            else:
                # on the bank's lower face: rooted at fz0 of the height, the card turned along the bank
                fz0 = float(rng.uniform(0.06, 0.16))
                off0 = hw * float(hedgerow._profile("bank", fz0)) - 0.04
                width = float(past[k]) - off0 - cf_
                x_foot = q[k] + f_n * off0
                z_foot = float(zg[k]) + float(base) + fz0 * float(h) - 0.05
            if width < (0.15 if on_ground[k] else 0.03):
                continue
            st["by_kind_m"][kind_s] = st["by_kind_m"].get(kind_s, 0.0) + step
            st["by_basis_m"]["SEEN" if basis.startswith("SEEN") else "ESTIMATED"] += step
            tint = tuple(float(v) * c_ for v, c_ in zip(rng.uniform([0.86, 0.88, 0.84], [1.0, 1.02, 0.98]), TINT))
            # ---------------------------------------------------------------- back row
            every_b = float(bk["every_m"]) * (1.35 if kind_s == "short" else 1.0)
            if sk - last_back >= every_b:
                last_back = sk + float(rng.uniform(-0.1, 0.1))
                h0, h1 = hts[kind_s]
                if hgt and kind_s != "short":
                    # the row's height class (SEEN: 0.3, 0.5, 0.8, 1.2 m) sets the range: 0.7 to 1.5 of it
                    h0, h1 = max(0.25, 0.7 * hgt), min(1.3, max(0.45, 1.5 * hgt))
                look = "grass"
                if kind_s == "fern" and rng.random() < float(sh["fern_in_fern"]):
                    look = "fern"
                elif kind_s == "long" and flags[1] and rng.random() < float(sh["fern_in_long"]):
                    look = "fern"
                elif kind_s == "long" and flags[2] and rng.random() < float(sh["nettle"]):
                    look = "nettle"
                elif kind_s == "long" and flags[0] and rng.random() < float(sh["umbel"]):
                    look = "cowparsley"
                hh = float(rng.uniform(h0, h1))
                u = float(rng.uniform(-0.05, 0.3)) * width if on_ground[k] else 0.0   # out from the foot toward the road
                ang = float(rng.choice([-1, 1]) * (rng.uniform(*bk["turn"]) if on_ground[k] else rng.uniform(0.02, 0.1)))
                al = _turned(tg[k], tw, ang)
                cw = float(rng.uniform(*bk["card_w"])) * (0.8 if kind_s == "short" else 1.0)
                lim = width - u
                if reach(al, tw, cw) > lim:
                    al = _turned(tg[k], tw, ang * 0.3)
                    cw = min(cw, 2 * lim / max(abs(float(al[0] * tw[0] + al[1] * tw[1])), 1e-3))
                if cw >= 0.3:
                    px, py = x_foot + f_n * u
                    pz = float(surface(np.array([px]), np.array([py]))[0]) - 0.04 if z_foot is None else z_foot
                    root_ = np.array([px, py])
                    span_ = [root_ - al[:2] * cw / 2, root_ + al[:2] * cw / 2, root_ + tw * max(lim - 0.02, 0.0)]
                    need_ = clear if on_ground[k] else cf_
                    if fits(span_, need_) and not sc.on_side_road(np.array([px]), np.array([py]), 1.0)[0]:
                        m0 = lay.mesh(KIND, MAT, px, py)
                        m0.mark_near = True
                        cn_ = [np.array([px, py])]
                        if look == "fern":
                            # a fern is a shuttlecock: two crossed cards (hedgeart.tuft), not a flat strip; it reaches
                            # at most lim toward the road (tuft's limit)
                            cn_.append(np.array([px, py]) + tw * max(lim - 0.02, 0.0))
                            m1 = lay.mesh(KIND, MAT, px, py, lod=1) if n_back % l1_every == 0 else None
                            a0, a1 = hedgeart.tuft(m0, m1, P, rng, "fern", px, py, pz, hh, cw / 2 * 0.85, tint, tw,
                                                   lean=0.08, cards=2, foot=foot, limit=lim - 0.02)
                        else:
                            a0 = card(m0, P, (px, py, pz), al, tw, cw, hh, look, rng, tint, foot, corners=cn_)
                            a1 = 0.0
                            m1 = None
                            if n_back % l1_every == 0:
                                m1 = lay.mesh(KIND, MAT, px, py, lod=1)
                                a1 = card(m1, P, (px, py, pz), al, tw, cw, hh, look, rng, tint, foot)
                        n_back += 1
                        drawn.add(key)
                        st["cards"] += 1
                        st["lod1"] += int(m1 is not None)
                        st["area0_m2"] += float(a0)
                        st["area1_m2"] += float(a1)
                        look_count(look)
                        mc_, gd_ = audit(cn_)
                        lp = P(px, py, pz)
                        rows.append((mc_, gd_, round(float(lp[0]), 2), round(float(lp[1]), 2), round(float(lp[2]), 2), round(float(stn[k]), 1),
                                     side[k], ek, kind_s, "back", look, round(hh, 2), round(u + hw, 2), round(float(room[k]), 2),
                                     int(m1 is not None), basis))
            # ---------------------------------------------------------------- front row (long and fern strips)
            if on_ground[k] and kind_s != "short" and width >= 0.45 and sk - last_front >= float(fr["every_m"]):
                last_front = sk + float(rng.uniform(-0.15, 0.15))
                h0, h1 = hts["long"]
                hh = float(rng.uniform(h0, h1)) * float(fr["scale"])
                u = float(rng.uniform(0.45, 0.8)) * width
                ang = float(rng.choice([-1, 1]) * rng.uniform(0.1, 0.35))
                al = _turned(tg[k], tw, ang)
                cw = float(rng.uniform(*fr["card_w"]))
                lim = width - u
                cw = min(cw, 2 * lim / max(abs(float(al[0] * tw[0] + al[1] * tw[1])), 1e-3))
                if cw >= 0.3:
                    px, py = x_foot + f_n * u
                    pz = float(surface(np.array([px]), np.array([py]))[0]) - 0.04
                    root_ = np.array([px, py])
                    if fits([root_ - al[:2] * cw / 2, root_ + al[:2] * cw / 2], clear) and \
                            not sc.on_side_road(np.array([px]), np.array([py]), 1.0)[0]:
                        m0 = lay.mesh(KIND, MAT, px, py)
                        m0.mark_near = True
                        cn_ = [np.array([px, py])]
                        a0 = card(m0, P, (px, py, pz), al, tw, cw, hh, "grass", rng, tint, foot + 0.1, corners=cn_)
                        st["cards"] += 1
                        st["area0_m2"] += float(a0)
                        look_count("grass")
                        mc_, gd_ = audit(cn_)
                        lp = P(px, py, pz)
                        rows.append((mc_, gd_, round(float(lp[0]), 2), round(float(lp[1]), 2), round(float(lp[2]), 2), round(float(stn[k]), 1),
                                     side[k], ek, kind_s, "front", "grass", round(hh, 2), round(u + hw, 2), round(float(room[k]), 2), 0, basis))
        # -------------------------------------------------------------------- fern over the bank faces named (SEEN)
        if fb_ and float(h) >= 0.6:
            _fern_face(sc, lay, surface, P, rng, fb_, q, tg, fn, toward, base_ok, stn, side, past, hw, float(h), zg + float(base),
                       foot, st, rows, ek, room, si, float(cfg["face_clear_m"]), l1_every, audit, fits)
        rkey_ = (ek, mat, len(d), *(int(round(float(v) * 10)) for v in (d[0, 0], d[0, 1], d[-1, 0], d[-1, 1])))
        bcfg = cfg.get("band") or {}
        if bcfg.get("enabled", False) and bandw:
            _band(sc, lay, surface, P, rng_for(("verge_band",) + rkey_), bcfg, q, tg, fn, toward, ok & on_ground, stn, side,
                  past, hw, room, si, step, clear, dec, bandw, st, rows, ek, fits, audit, foot, l1_every)
        scfg = cfg.get("skirt") or {}
        hb_ = ek == "bank" and _key(d) in hedge_keys and mat == "bank"
        if scfg.get("enabled", False) and (ek == "hedge" or (hb_ and scfg.get("hedge_banks", True))):
            def decide_(k_):
                row_ = strip_at(samples[side[k_]], float(stn[k_]), float(scfg.get("near_m", 30.0)), float(cfg["hold_m"]))
                cl_ = cells.get((side[k_], int(stn[k_] // 10)))
                clipped_ = bool(cl_ and (cl_[3] or hedgerow.says_clipped(cl_[2])))
                if row_ is None:
                    return (rule_strip(ek, clipped_), 0.0, (0, 0, 0), "ESTIMATED") if scfg.get("rule", True) else ("none", 0.0, (0, 0, 0), "")
                ks_ = row_[1]
                if clipped_ and ks_ in ("long", "fern", "umbel", "bramble"):
                    ks_ = "short"
                if ks_ in ("umbel", "bramble"):
                    ks_ = "long"
                return ks_, float(row_[3]), (row_[4], row_[5], row_[6]), f"SEEN {row_[7]} {row_[8]} s ({row_[0]:.0f} m)"
            sk_s = np.array([in_ranges(float(s_), [tuple(map(float, r_)) for r_ in scfg.get("skip_m") or []]) for s_ in stn], bool)
            m_ = guard & ~on_ground & (room < 6.0) & (zg <= moor_z) & ~sk_s
            if hb_:
                # a hedge bank: only where the strip drew nothing on its face (its cell said none, or no row held)
                m_ &= np.array([(side[k_], int(stn[k_] // 10)) not in drawn for k_ in range(len(si))], bool)
            dr["skirt_skip"] = round(dr.get("skirt_skip", 0.0) + float((guard & ~on_ground & sk_s).sum()) * step, 1)
            if m_.any():
                _skirt(sc, lay, surface, P, rng_for(("verge_skirt",) + rkey_), scfg, q, tg, fn, toward, m_, stn, side, past, hw,
                       float(h), zg, room, si, decide_, fits, audit, st, rows, foot, l1_every, bank=hb_, base=float(base))
    # a cell whose LOD1 is not much lighter than its LOD0 keeps its LOD0 alone: rf2_files refuses a pair whose LOD1 is
    # not lighter, and the plant guard behind race boards (build_track: clear_barrier_faces) cuts LOD0 and LOD1 apart,
    # so a cell of a few cards can flip (13.0-14.0 km section: NearTufts_001i 4 = 4). Margin lod1_margin.
    from scenery import Mesh
    mg_ = float(cfg.get("lod1_margin", 3.0))
    for key_, m1_ in list(getattr(lay, "parts_lod1", {}).items()):
        m0_ = lay.parts.get(key_)
        if m1_.tris == lod1_before.get(key_, 0):
            continue                     # a cell this did not add a far card to: as it was
        if m1_.f and m0_ is not None and str(key_[0]).startswith(KIND) and m0_.tris < max(mg_ * m1_.tris, float(cfg.get("lod1_min_tris", 40))):
            lay.parts_lod1[key_] = Mesh()
            st["lod1_dropped_cells"] = st.get("lod1_dropped_cells", 0) + 1
    out = getattr(sc, "out_dir", None)
    if out is not None:
        with (Path(out) / "verge_foot.csv").open("w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["min_clear_m", "in_guard", "x_local", "y_local", "z_local", "station_m", "side", "edge", "strip", "part", "look", "height_m",
                         "from_edge_centre_m", "foot_to_road_m", "lod1", "basis"])
            wr.writerows(rows)
    st["by_kind_m"] = {k: round(v, 1) for k, v in st["by_kind_m"].items()}
    st["by_basis_m"] = {k: round(v, 1) for k, v in st["by_basis_m"].items()}
    sc.stats["verge_foot"] = {k: (round(float(v), 1) if isinstance(v, (float, np.floating)) else v) for k, v in st.items()}
    return st


def _fern_face(sc, lay, surface, P, rng, banks, q, tg, fn, toward, ok, stn, side, past, hw, h, z0, foot, st, rows, ek,
               room, si, cf, l1_every, audit, fits):
    """Fern and bracken over a bank's road face (review-v0.40.4 finding 5; the entries of scenery.verge_foot.fern_banks,
    each SEEN in the frames named in its `why`): male-fern cards (hedgeart fern_a) every `every_m` along the bank, in
    rows up the face at `rows_m` heights (m), rooted just inside the face (battered `batter_m` a metre from the foot), each
    turned a little off the line of the bank so the fronds overlap, none reaching nearer the road edge than face_clear_m.
    Glen Helen's face (section build): 0.2 m from the road edge at the ground, battered 0.2 m a metre to 2.2 m.
    ESTIMATED: spacing, rows, sizes, turns, shade."""
    for b in banks:
        every = float(b.get("every_m", 0.35))
        rows_m = [float(v) for v in b.get("rows_m", [0.1, 0.45, 0.8, 1.15, 1.5, 1.85, 2.2])]
        batter = float(b.get("batter_m", 0.2))
        h0, h1 = b.get("height_m", [0.6, 1.0])
        w0_, w1_ = b.get("card_w", [0.8, 1.1])
        a_, b_ = float(b["from"]), float(b["to"])
        last = -1e9
        for k in np.flatnonzero(ok):
            if side[k] != b.get("side", "L") or not (a_ <= float(stn[k]) <= b_):
                continue
            if float(si[k]) - last < every:
                continue
            last = float(si[k]) + float(rng.uniform(-0.08, 0.08))
            for j, zr in enumerate(rows_m):
                zr_ = float(zr) + float(rng.uniform(-0.15, 0.15))
                if zr_ > 0.92 * h or zr_ < 0.0:
                    continue
                off = hw - batter * zr_ + 0.03             # just inside the face: the root is hidden
                pt = q[k] + fn[k] * off + tg[k] * float(rng.uniform(-0.12, 0.12))
                lim = float(past[k]) - off - cf
                if lim <= 0.02:
                    continue
                hh = float(rng.uniform(float(h0), float(h1)))
                look = "fern_male" if rng.random() < float(b.get("fern_share", 0.85)) else "grass"
                ang = float(rng.choice([-1, 1]) * rng.uniform(0.08, 0.35))
                al = _turned(tg[k], toward[k], ang)
                cw = float(rng.uniform(float(w0_), float(w1_)))
                if reach(al, toward[k], cw) > lim:
                    cw = 2 * lim / max(abs(float(al[0] * toward[k][0] + al[1] * toward[k][1])), 1e-3)
                if cw < 0.35:
                    al = _turned(tg[k], toward[k], 0.0)
                    cw = float(rng.uniform(float(w0_), float(w1_)))
                zt = float(z0[k] + zr_) - 0.08
                if not fits([pt - al[:2] * cw / 2, pt + al[:2] * cw / 2], cf):
                    continue
                sh_ = float(b.get("shade", 0.8)) * float(rng.uniform(0.85, 1.08))       # under the glen's trees: no lime
                tint = tuple(float(v) * c_ * sh_ for v, c_ in zip(rng.uniform([0.86, 0.9, 0.84], [0.98, 1.0, 0.95]), TINT))
                m0 = lay.mesh(KIND, MAT, pt[0], pt[1])
                m0.mark_near = True
                cn_ = [np.array([pt[0], pt[1]])]
                a0 = card(m0, P, (pt[0], pt[1], zt), al, toward[k], cw, hh, look, rng, tint, foot + 0.15, corners=cn_)
                a1 = 0.0
                m1 = None
                if j < 3 and st["fern_bank_tufts"] % l1_every == 0:
                    m1 = lay.mesh(KIND, MAT, pt[0], pt[1], lod=1)
                    a1 = card(m1, P, (pt[0], pt[1], zt), al, toward[k], cw, hh, look, rng, tint, foot + 0.15)
                st["fern_bank_tufts"] += 1
                st["cards"] += 1
                st["lod1"] += int(m1 is not None)
                st["area0_m2"] += float(a0)
                st["area1_m2"] += float(a1)
                st["by_look"][look] = st["by_look"].get(look, 0) + 1
                mc_, gd_ = audit(cn_)
                lp = P(pt[0], pt[1], zt)
                rows.append((mc_, gd_, round(float(lp[0]), 2), round(float(lp[1]), 2), round(float(lp[2]), 2), round(float(stn[k]), 1),
                             side[k], ek, "fern_bank", "face", look, round(hh, 2), round(off, 2), round(float(room[k]), 2),
                             int(m1 is not None), "SEEN " + str(b.get("why", ""))[:60]))


def lean_card(mesh, P, root, along, toward, w, h, look, rng, tint, foot, lean):
    """card(), its top `lean` m toward the road (the grass falls out over a hedge's foot). Two triangles."""
    names = hedgeart.LOOKS[look]
    H = h / hedgeart.FILL[look]
    rect = hedgeart.cell_rect(names[int(rng.integers(0, len(names)))])
    a = np.asarray(root, float) - along * w / 2
    b = np.asarray(root, float) + along * w / 2
    up = np.array([toward[0] * lean, toward[1] * lean, H])
    n = np.array([-along[1], along[0], 0.0])
    if float(n[0] * toward[0] + n[1] * toward[1]) < 0:
        n = -n
    t_top = tuple(float(c) for c in tint)
    t_foot = tuple(float(c) * foot for c in tint)
    hedgeart._quad(mesh, P, a, b, up, rect, t_foot, t_top, n, (root[0], root[1], root[2] + 0.4 * h), double=False,
                   flip=bool(rng.random() < 0.5))
    return w * H


def _skirt(sc, lay, surface, P, rng, c, q, tg, fn, toward, mask, stn, side, past, hw, h, zg, room, si, decide, fits, audit,
           st, rows, foot, l1_every, bank=False, base=0.0):
    """T-012 part 2 (scenery.verge_foot.skirt): long grass over the lowest 0.3-0.8 m of a hedge's road face where the hedge
    stands at the kerb (its foot within the strip's clear_m + 0.15 of the road edge, so the strip found no ground), where
    the survey row (or, with rule, the ESTIMATED rule) says long grass or fern. Each card is rooted just inside the foot,
    turned only a little off the face's line, its top leaning out over the foot by lean_m: a ragged fringe that breaks
    the straight line where the face meets the tarmac or the kerb. No corner nearer the road than the hedge's own face
    at its bulge (bulge_share of the half-width, hedgerow._profile: 1.24 at 0.45 of the height) nor than clear_m (past
    the kerb's top: kerb blocks reach 0.175 m). A hedge bank (bank=True, the bank under a hedge, where the strip drew
    nothing) takes the cards on its lower face, as the strip's face mode. ESTIMATED: every size, share, lean and tint."""
    import hedgerow
    every = float(c.get("every_m", 0.3))
    h0, h1 = c.get("height_m", [0.3, 0.8])
    w0, w1 = c.get("card_w", [0.6, 0.95])
    t0, t1 = c.get("turn", [0.05, 0.3])
    l0, l1 = c.get("lean_m", [0.05, 0.2])
    need0 = float(c.get("clear_m", 0.25))
    bulge = float(c.get("bulge_share", 1.2))
    hide = float(c.get("max_inset_m", 0.2))
    shade = float(c.get("shade", 0.82))
    fern_sh = float(c.get("fern_share", 0.3))
    foot = float(c.get("foot", foot))
    dr = st.setdefault("dropped_m", {})
    if h < float(c.get("min_hedge_h", 0.8)):
        dr["skirt_low_hedge"] = round(dr.get("skirt_low_hedge", 0.0) + float(mask.sum()) * 0.15, 1)
        return
    last = -1e9
    n_ = 0
    for k in np.flatnonzero(mask):
        if float(si[k]) - last < every:
            continue
        kind_s, hgt, flags, basis = decide(k)
        if kind_s not in ("long", "fern"):
            dr["skirt_kind"] = round(dr.get("skirt_kind", 0.0) + every, 1)
            continue
        last = float(si[k]) + float(rng.uniform(-0.08, 0.08))
        tw = toward[k]
        if bank:
            # a hedge bank's face recedes from its foot (hedgerow._profile bank): the foot is its nearest point. The card
            # stands on the lower face at fz of the height, leaning out no nearer than the foot
            need = max(need0, float(room[k]))
            fz = float(rng.uniform(0.04, 0.12))
            root_d = float(past[k]) - hw * float(hedgerow._profile("bank", fz)) + 0.04
            z_root = float(zg[k]) + base + fz * h - 0.05
        else:
            need = max(need0, float(past[k]) - hw * bulge)
            root_d = max(float(room[k]) + 0.04, need + 0.03)       # the root's distance from the road edge
            z_root = None
        if root_d - float(room[k]) > hide or root_d - need < 0.03:
            dr["skirt_hidden"] = round(dr.get("skirt_hidden", 0.0) + every, 1)
            continue                                    # the face overhangs: a card there would stand inside the hedge
        x_r = q[k] + fn[k] * (float(past[k]) - root_d)  # from the edge's centre line out toward the road
        hh = float(rng.uniform(float(h0), float(h1)))
        if hgt:
            hh *= float(np.clip(hgt / 0.5, 0.7, 1.4))
        hh = min(hh, 0.45 * h) if not bank else hh
        look = "fern" if (kind_s == "fern" or flags[1]) and rng.random() < fern_sh else "grass"
        ang = float(rng.choice([-1, 1]) * rng.uniform(float(t0), float(t1)))
        al = _turned(tg[k], tw, ang)
        cw = float(rng.uniform(float(w0), float(w1)))
        lean = float(rng.uniform(float(l0), float(l1)))
        room_ = root_d - need                            # how far toward the road any corner may reach from the root
        if reach(al, tw, cw) + lean > room_:
            al = _turned(tg[k], tw, ang * 0.2)
            lean = max(0.0, min(lean, room_ - reach(al, tw, cw)))
        bot = [x_r - al[:2] * cw / 2, x_r + al[:2] * cw / 2]
        top = [b_ + tw * lean for b_ in bot]
        if not fits(bot + top, need):
            dr["skirt_fits"] = round(dr.get("skirt_fits", 0.0) + every, 1)
            continue
        pz = float(surface(np.array([x_r[0]]), np.array([x_r[1]]))[0]) - 0.04 if z_root is None else z_root
        tint = tuple(float(v) * c_ * shade for v, c_ in zip(rng.uniform([0.84, 0.86, 0.82], [0.98, 1.0, 0.95]), TINT))
        m0 = lay.mesh(KIND, MAT, x_r[0], x_r[1])
        m0.mark_near = True
        if look == "fern":
            m1 = lay.mesh(KIND, MAT, x_r[0], x_r[1], lod=1) if n_ % l1_every == 0 else None
            a0, a1 = hedgeart.tuft(m0, m1, P, rng, "fern", x_r[0], x_r[1], pz, hh, cw / 2 * 0.8, tint, tw,
                                   lean=0.05, cards=2, foot=foot, limit=room_ - 0.02)
        else:
            a0 = lean_card(m0, P, (x_r[0], x_r[1], pz), al, tw, cw, hh, look, rng, tint, foot, lean)
            a1 = 0.0
            m1 = None
            if n_ % l1_every == 0:
                m1 = lay.mesh(KIND, MAT, x_r[0], x_r[1], lod=1)
                a1 = lean_card(m1, P, (x_r[0], x_r[1], pz), al, tw, cw, hh, look, rng, tint, foot, lean)
        n_ += 1
        st["skirt_cards"] = st.get("skirt_cards", 0) + 1
        st["skirt_m"] = round(st.get("skirt_m", 0.0) + every, 1)
        st["cards"] += 1
        st["lod1"] += int(m1 is not None)
        st["area0_m2"] += float(a0)
        st["area1_m2"] += float(a1)
        st["by_look"][look] = st["by_look"].get(look, 0) + 1
        st["by_basis_m"]["SEEN" if basis.startswith("SEEN") else "ESTIMATED"] += every
        mc_, gd_ = audit(bot + top)
        lp = P(x_r[0], x_r[1], pz)
        rows.append((mc_, gd_, round(float(lp[0]), 2), round(float(lp[1]), 2), round(float(lp[2]), 2), round(float(stn[k]), 1),
                     side[k], "hedge_bank" if bank else "hedge", kind_s, "skirt", look, round(hh, 2), round(float(past[k]) - root_d, 2), round(float(room[k]), 2),
                     int(m1 is not None), basis))


def _band(sc, lay, surface, P, rng, c, q, tg, fn, toward, mask, stn, side, past, hw, room, si, step, clear, dec, bandw, st,
          rows, ek, fits, audit, foot, l1_every):
    """T-012 part 2 (scenery.verge_foot.band): where the survey row is SEEN long grass or fern at least min_width_m wide,
    the strip becomes a band from the foot to clear_m of the road edge (at most max_width_m): `cards` (on) adds rows of
    wider long-grass cards across it, turned little off the road's line so they overlap into one sward; `ground` (on)
    lays a strip of the bank's sod (material ground_mat, opaque, no alpha) 0.03 m over the verge under them, so the
    mown verge does not show between the clumps. ESTIMATED: every size, spacing and the ground's tint."""
    cc = c.get("cards") or {}
    gc = c.get("ground") or {}
    minw = float(c.get("min_width_m", 1.0))
    maxw = float(c.get("max_width_m", 2.5))
    ok_ = np.zeros(len(si), bool)
    W = np.zeros(len(si))
    for k in np.flatnonzero(mask):
        key = (side[k], int(stn[k] // 10))
        if key in dec and dec[key][0] in ("long", "fern") and bandw.get(key, 0.0) >= minw:
            W[k] = min(float(room[k]) - clear, maxw)
            ok_[k] = W[k] >= 0.5
    if not ok_.any():
        return
    st["band_m"] = round(st.get("band_m", 0.0) + float(ok_.sum()) * step, 1)
    x_foot = q + fn * hw
    # ---- ground: one quad per ground_every_m, from the foot to W, its corners on the ground + lift
    if gc.get("enabled", False):
        ge = float(gc.get("every_m", 1.0))
        lift = float(gc.get("lift_m", 0.03))
        mat = str(gc.get("material", "bank"))
        tint = tuple(float(v) for v in gc.get("tint", [1.0, 1.0, 1.0]))
        idx = np.flatnonzero(ok_)
        runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
        for run in runs:
            if len(run) < 2:
                continue
            pick = [run[0]]
            for k in run[1:]:
                if float(si[k]) - float(si[pick[-1]]) >= ge:
                    pick.append(k)
            if pick[-1] != run[-1]:
                pick.append(run[-1])
            for a_, b_ in zip(pick[:-1], pick[1:]):
                wa, wb = W[a_] - 0.05, W[b_] - 0.05
                pa0, pb0 = x_foot[a_] - fn[a_] * 0.1, x_foot[b_] - fn[b_] * 0.1     # tucked 0.1 m under the foot
                pa1, pb1 = x_foot[a_] + fn[a_] * wa, x_foot[b_] + fn[b_] * wb
                if not fits([pa1, pb1], clear):
                    continue
                pts2 = [pa0, pb0, pb1, pa1]
                zz = surface(np.array([p_[0] for p_ in pts2]), np.array([p_[1] for p_ in pts2])) + lift
                world = [P(p_[0], p_[1], z_) for p_, z_ in zip(pts2, zz)]
                cx, cy = (pa0 + pb1) / 2
                m0 = lay.mesh(KIND, mat, cx, cy)
                m0.mark_near = True
                sa, sb = float(si[a_]), float(si[b_])
                m0.face(world, np.array([0.0, 0.0, 1.0]), [(sa, -0.1), (sb, -0.1), (sb, wb), (sa, wa)], tint=tint)
                st["band_ground_quads"] = st.get("band_ground_quads", 0) + 1
                st["band_ground_m2"] = round(st.get("band_ground_m2", 0.0) + (sb - sa) * (wa + wb) / 2, 1)
    # ---- cards: rows across the band, wider and overlapping
    if cc.get("enabled", False):
        every = float(cc.get("every_m", 0.6))
        row_m = float(cc.get("row_m", 0.55))
        w0, w1 = cc.get("card_w", [1.0, 1.4])
        t0, t1 = cc.get("turn", [0.05, 0.2])
        h0, h1 = cc.get("height_m", [0.3, 0.6])
        last = {}
        n_ = 0
        for k in np.flatnonzero(ok_):
            key = (side[k], int(stn[k] // 10))
            kind_s, wid, hgt, flags, basis = dec[key]
            nrow = max(1, int(round(W[k] / row_m)))
            tw = toward[k]
            for j in range(nrow):
                if float(si[k]) - last.get(j, -1e9) < every:
                    continue
                last[j] = float(si[k]) + float(rng.uniform(-0.15, 0.15))
                u = (j + float(rng.uniform(0.25, 0.75))) * W[k] / nrow
                ang = float(rng.choice([-1, 1]) * rng.uniform(float(t0), float(t1)))
                al = _turned(tg[k], tw, ang)
                cw = float(rng.uniform(float(w0), float(w1)))
                hh = float(rng.uniform(float(h0), float(h1))) * (0.85 if j == nrow - 1 else 1.0)
                lim = W[k] - u
                if reach(al, tw, cw) > lim:
                    al = _turned(tg[k], tw, 0.0)
                px, py = x_foot[k] + fn[k] * u
                root_ = np.array([px, py])
                cn_ = [root_ - al[:2] * cw / 2, root_ + al[:2] * cw / 2]
                if not fits(cn_, clear):
                    continue
                pz = float(surface(np.array([px]), np.array([py]))[0]) - 0.04
                tint = tuple(float(v) * c_ for v, c_ in zip(rng.uniform([0.84, 0.87, 0.82], [0.98, 1.0, 0.95]), TINT))
                m0 = lay.mesh(KIND, MAT, px, py)
                m0.mark_near = True
                a0 = card(m0, P, (px, py, pz), al, tw, cw, hh, "grass", rng, tint, foot)
                a1 = 0.0
                m1 = None
                if n_ % (2 * l1_every) == 0:
                    m1 = lay.mesh(KIND, MAT, px, py, lod=1)
                    a1 = card(m1, P, (px, py, pz), al, tw, cw, hh, "grass", rng, tint, foot)
                n_ += 1
                st["band_cards"] = st.get("band_cards", 0) + 1
                st["cards"] += 1
                st["lod1"] += int(m1 is not None)
                st["area0_m2"] += float(a0)
                st["area1_m2"] += float(a1)
                st["by_look"]["grass"] = st["by_look"].get("grass", 0) + 1
                mc_, gd_ = audit(cn_)
                lp = P(px, py, pz)
                rows.append((mc_, gd_, round(float(lp[0]), 2), round(float(lp[1]), 2), round(float(lp[2]), 2), round(float(stn[k]), 1),
                             side[k], ek, kind_s, "band", "grass", round(hh, 2), round(u + hw, 2), round(float(room[k]), 2),
                             int(m1 is not None), basis))


def check(build_dir, min_clear=None):
    """The section's foot-strip cards against the guards (build/<section>/verge_foot.csv): how many have a corner nearer
    the road edge than min_clear (default scenery.verge_foot.face_clear_m, the least any card is given) or on a
    pavement, junction or mouth row, mouth or pit tarmac, or a side road. Returns (cards, too_near, in_guard, worst)."""
    p = Path(build_dir) / "verge_foot.csv"
    if not p.exists():
        return 0, 0, 0, None
    lim = DEFAULTS["face_clear_m"] if min_clear is None else float(min_clear)
    n = near = guard = 0
    worst = None
    for r in csv.DictReader(p.open(encoding="utf-8")):
        n += 1
        mc = float(r["min_clear_m"])
        worst = mc if worst is None else min(worst, mc)
        near += int(mc < lim - 0.01)
        guard += int(r["in_guard"] == "1")
    return n, near, guard, worst


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "check":
        bad = 0
        for b in sys.argv[2:]:
            n, near, guard, worst = check(b)
            print(f"{b}: {n} cards, {near} nearer the road edge than face_clear_m, {guard} on a guarded place, nearest {worst} m")
            bad += near + guard
        sys.exit(1 if bad else 0)
    print("python pipeline/verge_foot.py check build/<section> ...")
