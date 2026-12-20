"""Near-field hedgerow foliage (14 Dec 2026): 3D tufts that break the outline and clothe the faces of the hedges, sod
banks and ivy-covered walls nearest the road, so that at riding distance they read as real Manx hedges and hedge banks
and not as textured shells.

Chris, 14 Dec: "ruthless pursuit of realism, with a consistent 60 fps". Up to 0.32 a roadside hedge within 20 m was a
leaf-textured shell with a fringe strip, a sod bank a turf mesh with a few shrub clumps (scenery._wall, _manx_bank,
_shrubs). The 2023 and 2025 onboards (Handley's 418.9 s, Sulby 634.4 s, Glen Vine 125 s 2025) show at TT time:
sprigs and whippy shoots standing out of every uncut hedge face and top, hawthorn in blossom, long grass, cow parsley,
red campion and ferns at the foot and on bank faces, gorse on the sod-bank tops, ivy over stone walls.

What it places (scenery.near_tufts in config/course.yaml; kind NearTufts, material veg_hedge, pipeline/hedgeart.py):

    hedge   face sprigs (hawthorn, blossom, bramble, shoots) rooted inside the face and leaning out toward the road;
            shoots and sprigs out of the top (the silhouette); at a hedge that stands on the ground, long grass, cow
            parsley, campion and nettles at its road-side foot
    bank    on the road face: grass, ferns, campion, foxgloves, gorse (where the notes or the stretch say gorse); on a
            bank with no hedge on it, gorse, grass and foxgloves along the top; at the foot as a hedge
    wall    only where the survey notes say ivy or fern: ivy trailing over the top and mats on the face; ferns in the face

Placement: every hedge, bank and wall the build drew (Scenery.edge_log) whose road face is within reach_m of the road
edge, density from the film survey's row for that 10 m and side (value, class, notes: clipped hedges almost bare, dense
or overgrown ones more, species from the words), none above scenery.moor_bank_above_m (MoorCover dresses the Mountain)
unless moor: true, none on tarmac, side roads or the pit strip, and never reaching past the road edge.

Cost control: one shared atlas (2048 px), objects cut into chunk_grid cells (config/course.yaml chunk_grid NearTufts)
so the game's per-object range acts at that scale; two levels (config/track.yaml performance.lod.kinds NearTufts):
LOD0 every tuft (2 crossed cards) to the switch, LOD1 the tallest share of them as one card facing the road to
performance.draw_m NearTufts; Full track detail only; no shadow. Density low | high.

SEEN: the plants and where they grow (films, survey notes). ESTIMATED: every rate, size, share and position.
"""
import csv
import math
import re
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import hedgeart
import edge_heights

KIND = "NearTufts"
TINT = (0.95, 0.95, 0.88)           # as the film hedges' leaf_tint (scenery.manx_banks): the drawn greens a little dulled
MAT = "veg_hedge"

DEFAULTS = {
    "enabled": True,
    "density": "high",
    "reach_m": 6.0,                 # the edge's road face within this of the road edge (survey setbacks 0-5 m)
    "moor": False,                  # True: also above scenery.moor_bank_above_m
    "step_m": 0.5,                  # resampling of each edge for placement
    "lod1_share": 0.3,              # of the LOD0 tufts, the tallest this share also get a LOD1 card
    "unsurveyed": 0.6,              # rate factor where the survey has no row (map or rule edges)
    "levels": {
        # per metre of edge: face (sprigs or face plants), top (silhouette), foot (long grass and flowers at its foot)
        "low": {"face_per_m": 0.45, "top_per_m": 0.25, "foot_per_m": 0.6, "ivy_per_m": 0.5},
        "high": {"face_per_m": 0.9, "top_per_m": 0.5, "foot_per_m": 1.2, "ivy_per_m": 1.0},
    },
    "blossom_share": 0.35,          # hawthorn sprigs in flower (2023 film: late May, Handley's)
    "flower_share": 0.25,           # foot and bank plants that are campion, cow parsley or foxglove where nothing is said
    # Clipped hedges stay clipped (15 Dec, review-v0.32.0 finding 2, Chris's card 1): see _Rates. enabled: false = 0.32.0.
    "clipped_v2": {"enabled": True, "any_row": True, "face": 0.03, "top": 0.0, "foot": 0.15, "bank_face": 0.15,
                   "top_above_m": 0.15, "wild_top_above_m": 0.45, "wild_top_scale": 0.75},
}
CLIPPED = re.compile(r"clipped|trimmed|neat|privet|manicured|cut hedge|laurel|leylandii|conifer|topiary|box hedge", re.I)
DENSE = re.compile(r"dense|overgrown|thick|untrimmed|unkempt|wild|tall|tangled|bushy|lush", re.I)
MOWN = re.compile(r"mown|short grass|neat grass|lawn", re.I)
WORDS = {"gorse": re.compile(r"gorse|whin|furze", re.I), "bramble": re.compile(r"bramble|blackberr", re.I),
         "fern": re.compile(r"fern|bracken", re.I), "foxglove": re.compile(r"foxglove", re.I),
         "ivy": re.compile(r"\bivy|ivy-", re.I), "hawthorn": re.compile(r"hawthorn|thorn|may\b", re.I),
         "flowers": re.compile(r"flower|campion|cow parsley|wildflower|bluebell", re.I),
         "grass": re.compile(r"long grass|tall grass|rough grass|grassy", re.I), "nettle": re.compile(r"nettle|dock", re.I)}
HEDGE_VALUES = {"hedge", "hedge_bank", "trees_no_boundary"}
BANK_VALUES = {"sod_bank", "hedge_bank", "rock_cutting", "open_grass"}
WALL_VALUES = {"stone_wall", "rendered_wall", "garden_wall_low", "bridge_parapet"}


def says_clipped(note):
    """The note calls the hedge clipped, trimmed, neat, manicured (or a garden hedge kind), and not unclipped."""
    note = note or ""
    return bool(CLIPPED.search(note)) and not re.search(r"unclipped|untrimmed|not clipped|overgrown|ragged", note, re.I)


def survey_cells(path):
    """(side, 10 m cell) -> (value, height class, notes, clipped_any) of the best film row there (ranks as
    scenery._survey_edges); clipped_any: True where ANY film row covering the cell (either film, any confidence) calls
    the hedge clipped (says_clipped). Review-v0.32.0 finding 2: where the films disagree (60,546-60,644 R: Harrison "low
    hedge and pavement", 2023 "clipped green hedge") the row without the word could win."""
    from scenery import FILM_RANK, with_car2022
    rank = with_car2022(FILM_RANK)          # the 2022 road car below the newer films, while scenery.film.car2022 is on
    best = {}
    clip = set()
    path = Path(path)
    if not path.exists():
        return {}
    for r in csv.DictReader(path.open(encoding="utf-8")):
        q = rank.get((r["film"], r["confidence"]), 0)
        if r["kind"] != "edge" or q <= 0 or r["value"] == "unclear":
            continue
        a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        c_ = says_clipped(r.get("notes"))
        for side in ("L", "R") if r["side"] == "B" else (r["side"],):
            for c10 in range(max(0, int(a // 10)), int(np.ceil(b / 10)) + (1 if a == b else 0)):
                if c_:
                    clip.add((side, c10))
                if q >= 1 and q > best.get((side, c10), (0,))[0]:
                    best[(side, c10)] = (q, r["value"], r["height"], r.get("notes") or "")
    return {k: (*v[1:], k in clip) for k, v in best.items()}


def _profile(kind, f):
    """Road face of the section at height share f, in shares of the half-width out from the centre line (scenery._wall:
    bank rings 1.0/0.80/0.50/0.17/0 at 0/0.45/0.80/0.96/1.0 of the height; hedge foot 1.0, bulge 1.24 at 0.45,
    shoulder 1.1 at 0.78, top 0.8)."""
    if kind == "bank":
        return np.interp(f, [0.0, 0.45, 0.80, 0.96, 1.0], [1.0, 0.80, 0.50, 0.17, 0.0])
    if kind == "hedge":
        return np.interp(f, [0.0, 0.45, 0.78, 1.0], [1.0, 1.24, 1.1, 0.8])
    return 1.0 - 0.15 * np.asarray(f)                               # a wall: battered to 0.85 at the top


def clipped_cfg(cfg):
    """near_tufts.clipped_v2 over its default; {"enabled": False} when switched off (false or enabled: false)."""
    v = cfg.get("clipped_v2", DEFAULTS["clipped_v2"])
    if not isinstance(v, dict):
        v = {"enabled": bool(v)}
    return {**DEFAULTS["clipped_v2"], **v}


class _Rates:
    """What one survey row (value, class, notes[, clipped_any]) asks for, as factors on the level's rates and a mix of
    looks.

    Clipped hedges stay clipped (near_tufts.clipped_v2, 15 Dec; review-v0.32.0 finding 2, Chris's card 1). In 0.32.0 a
    clipped hedge kept a quarter of the face sprigs, a tenth of the top sprigs and 0.6 of the foot plants (long grass,
    cow parsley, campion, nettles): 116 tufts on the 110 m clipped hedge at Cronk y Voddy 16,760-16,870 L, 79 of them at
    its foot. The 2023 frames of the four clipped hedges the review names (358 s Cronk y Voddy, 479.8 s Kirk Michael,
    625.9 s Sulby, 1265.6 s Grandstand; SEEN) show smooth faces with nothing standing out of them, a level top against
    the sky and a clean foot at the kerb or pavement. With clipped_v2 on: clipped when ANY covering film row says so
    (any_row); a clipped hedge's face sprigs x `face`, no top sprigs (x `top`), only short grass at its foot (x `foot`),
    and a bank face in that cell (the bank under the hedge, or beside it) grass only, x `bank_face`. ESTIMATED: the
    factors. enabled: false = as 0.32.0."""

    def __init__(self, cfg, row, flav):
        self.value, self.hclass, note = row[:3] if row else ("", "", "")
        any_clip = bool(row[3]) if row and len(row) > 3 else False
        self.surveyed = bool(row)
        w = {k: bool(p.search(note)) for k, p in WORDS.items()}
        self.w = w
        cv = self.cv = clipped_cfg(cfg)
        self.v2 = bool(cv.get("enabled", False))
        self.clipped = bool(CLIPPED.search(note)) and not re.search(r"unclipped|untrimmed|not clipped", note, re.I)
        if self.v2 and cv.get("any_row", True) and any_clip:
            self.clipped = True
        self.dense = bool(DENSE.search(note))
        self.mown = bool(MOWN.search(note))
        base = 1.0 if self.surveyed else float(cfg["unsurveyed"])
        if self.v2 and self.clipped:
            self.face = base * float(cv["face"])
            self.top = base * float(cv["top"])
            self.foot = base * float(cv["foot"])
            self.bank_face = base * float(cv["bank_face"])
        else:
            self.face = base * (0.25 if self.clipped else 1.4 if self.dense else 1.0)
            self.top = base * (0.1 if self.clipped else 1.5 if self.dense else 1.0)
            self.foot = base * (0.3 if self.mown else 0.6 if self.clipped else 1.0)
            self.bank_face = self.face
        gb = float(flav.get("gorse_banks", 0.0) or 0.0)
        self.gorse = 0.55 if w["gorse"] else min(0.35, gb * 0.5)
        fl = float(cfg["flower_share"]) * (1.8 if w["flowers"] or w["foxglove"] else 1.0)
        self.flowers = min(fl, 0.6)
        self.blossom = float(cfg["blossom_share"]) * (1.5 if w["hawthorn"] else 1.0)

    def sprig(self, rng):
        if self.w["bramble"] and rng.random() < 0.35:
            return "bramble"
        if self.w["gorse"] and rng.random() < 0.25:
            return "gorse"
        u = rng.random()
        if u < 0.15:
            return "bramble"
        if u < 0.35 and not self.clipped:
            return "shoot"
        if self.v2 and self.clipped:
            return "hawthorn"               # a clipped hedge does not flower on its face (the cut takes the buds)
        return "blossom" if rng.random() < self.blossom else "hawthorn"

    def top_look(self, rng, bank):
        if bank:
            if rng.random() < self.gorse:
                return "gorse"
            u = rng.random()
            return "foxglove" if u < 0.12 else "fern" if (self.w["fern"] and u < 0.4) else "grass"
        u = rng.random()
        if self.w["bramble"] and u < 0.3:
            return "bramble"
        return "shoot" if u < 0.55 else "blossom" if rng.random() < self.blossom else "hawthorn"

    def face_look(self, rng):
        """A plant on a bank's road face."""
        if self.v2 and self.clipped:
            return "grass"                  # under or beside a clipped hedge: the bank is kept as the hedge is
        if rng.random() < self.gorse * 0.6:
            return "gorse"
        if rng.random() < (0.45 if self.w["fern"] else 0.18):
            return "fern"
        if rng.random() < self.flowers:
            return str(rng.choice(["campion", "foxglove", "campion", "cowparsley"]))
        if self.w["ivy"] and rng.random() < 0.15:
            return "nettle"                 # an ivy mat as crossed cards read as a dark square: ivy only flat, on walls
        return "grass"

    def foot_look(self, rng):
        if self.v2 and self.clipped:
            return "grass"                  # a clipped hedge's foot: short grass at most (drawn half height)
        if rng.random() < self.flowers:
            return str(rng.choice(["cowparsley", "campion", "cowparsley", "foxglove"]))
        if rng.random() < (0.25 if self.w["nettle"] else 0.08):
            return "nettle"
        if rng.random() < (0.3 if self.w["fern"] else 0.06):
            return "fern"
        return "grass"


SIZE = {   # look -> (height m), (half-width m) ESTIMATED from the films at riding distance
    "hawthorn": ((0.35, 0.7), (0.25, 0.45)), "blossom": ((0.35, 0.7), (0.25, 0.45)), "shoot": ((0.5, 1.1), (0.2, 0.4)),
    "bramble": ((0.4, 0.8), (0.3, 0.55)), "gorse": ((0.35, 0.75), (0.25, 0.5)), "fern": ((0.3, 0.6), (0.25, 0.45)),
    "hartstongue": ((0.2, 0.35), (0.15, 0.25)), "foxglove": ((0.8, 1.4), (0.2, 0.35)), "campion": ((0.35, 0.65), (0.2, 0.35)),
    "cowparsley": ((0.6, 1.1), (0.25, 0.45)), "grass": ((0.3, 0.7), (0.2, 0.4)), "nettle": ((0.4, 0.8), (0.2, 0.35)),
    "ivy": ((0.4, 0.8), (0.3, 0.5)), "ivy_hang": ((0.5, 1.0), (0.35, 0.6)),
    "fern_male": ((0.5, 0.9), (0.25, 0.45)),   # T-012 (verge_foot fern banks); not chosen by the hedgerow tufts
}


def place(sc, lay, surface, P):
    """Lay the near-field tufts for every hedge, bank and (ivy) wall drawn so far. Returns stats (also sc.stats)."""
    cfg = {**DEFAULTS, **(sc.c.get("near_tufts") or {})}
    cfg["levels"] = {**DEFAULTS["levels"], **(cfg.get("levels") or {})}
    if not cfg.get("enabled", False):
        return {}
    lv = cfg["levels"][str(cfg.get("density", "high"))]
    from styles import rng_for
    rng = rng_for(("near_tufts", round(float(sc.pe[0]), 1), round(float(sc.pn[0]), 1), str(cfg.get("density"))))
    stable = sc.stable_woods() if hasattr(sc, "stable_woods") else False
    cells = survey_cells(Path(getattr(sc, "work", sc.root)) / "data/roadside_survey.csv")
    moor_z = float(sc.c.get("moor_bank_above_m", 230.0))
    reach = float(cfg["reach_m"])
    step = float(cfg["step_m"])
    crest_ids = sc.__dict__.get("_slope_crest_ids", set())
    logs = list(sc.__dict__.get("edge_log", []))
    # hedges standing on banks (base > 0): their banks get no top growth (the hedge is the top)
    hp = [np.asarray(d, float) for d, h, w, mat, kind, base in logs if mat == "hedge" and float(base) > 0.2 and len(d) > 1]
    # scenery._wall logs a hedge before it decides to draw it as a bank with a hedge (or a Manx bank with hedge pieces and
    # gaps) on top; those parts are logged again as drawn. The first entry is not drawn as such: skip it (it put sprigs in
    # the air over every gap of a Manx bank). Matched by the bank logged on the same line.
    def _key(d_):
        d_ = np.asarray(d_, float)
        return (len(d_), round(float(d_[0, 0]), 2), round(float(d_[0, 1]), 2), round(float(d_[-1, 0]), 2), round(float(d_[-1, 1]), 2))
    bank_keys = {_key(d) for d, h, w, mat, kind, base in logs if mat == "bank" and len(d) > 1}
    htree = cKDTree(np.concatenate(hp)) if hp else None
    if not hasattr(sc, "_hull_kd") or sc._hull_kd is None:
        sc._hull_kd = cKDTree(np.c_[sc.pe, sc.pn])
    st = {"tufts": 0, "lod1": 0, "by_look": {}, "by_part": {}, "edges": 0, "edge_m": 0.0, "skipped_moor_m": 0.0,
          "skipped_far_m": 0.0, "area0_m2": 0.0, "area1_m2": 0.0}
    lod1_share = float(cfg["lod1_share"])
    # walls_v2 (15 Dec, review-v0.33.0 finding 6 / plan 4): flat ivy mats laid on a wall's face, 0.6-1.2 m, about one a
    # metre, read as stickers on the stone (Greeba Castle 9,380 R against the 2023 frame at 194.0 s, where the wall is
    # entirely under ivy). face_mats false: no mats on the face, only ivy trailing over the top (ivy_hang) and the rare
    # hart's-tongue fern; on a wall scenery.ivy_walls covers with the ivy face, none at all (the face is ivy). vn_up: the
    # hanging card's shading normal tilted up this much (0.6 lit it brighter than the shaded face it lies on). ESTIMATED.
    # enabled: false = as 0.33.0.
    wv2 = cfg.get("walls_v2") or {}
    ivy_rows = sc._ivy_wall_rows() if wv2.get("enabled", False) and hasattr(sc, "_ivy_wall_rows") else []
    # hedges round 2 (T-058, scenery.hedges_r2.near_groups): plants in groups of one kind, shaded, blossom high up
    import hedges_r2
    ng = hedges_r2.part(sc.c, "near_groups")
    rows = []                       # build/<section>/near_tufts.csv: every tuft (where, what, on which edge)
    cur = ["", -1]

    def emit(look, x, y, z, h, r, toward, lean, part, cards=2, hang=False, tint=None, limit=None, foot=0.8):
        m0 = lay.mesh(KIND, MAT, x, y)
        m0.mark_near = True
        tall = (h > 0.6) or part == "top"
        m1 = lay.mesh(KIND, MAT, x, y, lod=1) if (rng.random() < lod1_share * (1.6 if tall else 0.5)) else None
        t_ = tint if tint is not None else tuple(float(v) * c_ for v, c_ in zip(rng.uniform([0.86, 0.88, 0.84], [1.04, 1.04, 1.0]), TINT))
        a0, a1 = hedgeart.tuft(m0, m1, P, rng, look, x, y, z, h, r, t_, toward, lean=lean, cards=cards, hang=hang, limit=limit,
                               foot=foot)
        lp = P(x, y, z)
        rows.append((round(float(lp[0]), 2), round(float(lp[1]), 2), round(float(lp[2]), 2), look, part, round(float(h), 2), cur[0], cur[1], int(m1 is not None)))
        st["tufts"] += 1
        st["lod1"] += int(m1 is not None)
        st["area0_m2"] += float(a0)
        st["area1_m2"] += float(a1)
        st["by_look"][look] = st["by_look"].get(look, 0) + 1
        st["by_part"][part] = st["by_part"].get(part, 0) + 1

    def flat(look, a, b, ztop_a, ztop_b, zbot_a, zbot_b, toward, ivy_tint):
        """A card lying on a wall face (ivy): corners a, b along the face at the top heights, down to the bottom heights."""
        m0 = lay.mesh(KIND, MAT, *((a + b) / 2))
        m0.mark_near = True
        rect = hedgeart.cell_rect(hedgeart.LOOKS[look][0])
        u0, v0, u1, v1 = rect
        if rng.random() < 0.5:
            u0, u1 = u1, u0
        tw = np.array([toward[0], toward[1], 0.0])
        pts = [np.array([*a, zbot_a]), np.array([*b, zbot_b]), np.array([*b, ztop_b]), np.array([*a, ztop_a])]
        up_ = float(wv2.get("vn_up", 0.6)) if wv2.get("enabled", False) else 0.6
        m0.face([P(*q) for q in pts], tw, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], tint=[ivy_tint] * 4,
                vn=[tuple(tw * 0.8 + np.array([0, 0, up_]))] * 4)
        st["tufts"] += 1
        st["area0_m2"] += float(np.linalg.norm(b - a) * abs((ztop_a + ztop_b - zbot_a - zbot_b) / 2))
        st["by_look"][look] = st["by_look"].get(look, 0) + 1
        st["by_part"]["ivy_flat"] = st["by_part"].get("ivy_flat", 0) + 1

    for li, (d, h, w, mat, kind, base) in enumerate(logs):
        mat = str(mat)
        if mat == "hedge":
            if float(base) <= 0.2 and len(d) > 1 and _key(d) in bank_keys:
                st["phantom_hedges"] = st.get("phantom_hedges", 0) + 1
                continue
            ek = "hedge"
        elif mat == "bank" and float(w) >= 1.0 and id(d) not in crest_ids:
            ek = "bank"
        elif mat.startswith(("stone_wall", "wall_moor", "wall_house")) and kind in ("Walls", None):
            ek = "wall"
        else:
            continue
        cur[0], cur[1] = ek, li
        d = np.asarray(d, float)
        if len(d) < 2:
            continue
        s0 = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        if s0[-1] < 1.0:
            continue
        if stable:
            # T-065 (scenery.stable_woods): each edge its own numbers, by its kind, material and two ends, so an edge added
            # or changed anywhere does not re-draw the tufts of every edge logged after it (emit and flat read this rng)
            rng = rng_for(("near_tufts", ek, mat, len(d), str(cfg.get("density")),
                           *(int(round(float(v) * 10)) for v in (d[0, 0], d[0, 1], d[-1, 0], d[-1, 1]))))
        si = np.arange(rng.uniform(0, step), s0[-1], step)
        q = np.c_[np.interp(si, s0, d[:, 0]), np.interp(si, s0, d[:, 1])]
        tg = np.c_[np.interp(si, s0, np.gradient(d[:, 0])), np.interp(si, s0, np.gradient(d[:, 1]))]
        tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9)
        nr = np.c_[-tg[:, 1], tg[:, 0]]
        i_, o_, _ = surface.station_offset(q[:, 0], q[:, 1])
        toward = -np.sign(o_)[:, None] * np.c_[sc.le[i_], sc.ln[i_]]
        fn = nr * np.sign((nr * toward).sum(1) + 1e-9)[:, None]      # the edge's face normal on the road side
        # rounded ends (scenery._wall hedge_round_ends): the last 1.4 m of a hedge or bank is drawn lower and narrower
        e_ = np.clip(np.minimum(si, s0[-1] - si) / 1.4, 0, 1) ** 0.6 if (ek != "wall" and s0[-1] > 4.0) else np.ones(len(si))
        hk_ = float(h) * (0.3 + 0.7 * e_)
        hwk = float(w) / 2 * (0.45 + 0.55 * e_)
        hw = float(w) / 2
        past = np.abs(o_) - sc.half[i_]                              # the edge's centre line past the road edge
        face_d = past - hw * (1.24 if ek == "hedge" else 1.0)
        zg = surface(q[:, 0], q[:, 1])
        ok = (face_d <= reach) & (face_d > -0.5)
        st["skipped_far_m"] += float((~ok).sum() * step)
        if not cfg.get("moor", False):
            hi = zg > moor_z
            st["skipped_moor_m"] += float((ok & hi).sum() * step)
            ok &= ~hi
        if not ok.any():
            continue
        z = zg + float(base)
        side = np.where(o_ > 0, "L", "R")
        stn = sc.st[i_]
        under_hedge = None
        if ek == "bank" and htree is not None:
            under_hedge = htree.query(q, distance_upper_bound=max(hw, 0.6))[0] < np.inf
        st["edges"] += 1
        st["edge_m"] += float(ok.sum() * step)
        rate_cache = {}
        for k in np.flatnonzero(ok):
            key = (side[k], int(stn[k] // 10))
            R = rate_cache.get(key)
            if R is None:
                R = rate_cache[key] = _Rates(cfg, cells.get(key), sc.flavour(int(i_[k])))
                # T-128 (scenery.edge_heights_t128.ivy_in_places): ivy the note puts "in places" on a wall, at a share
                R.ivy_k = edge_heights.ivy_share(sc.c, (cells.get(key) or ("", "", ""))[2])
            tw = toward[k]
            f_n = fn[k]
            h, hw = hk_[k], hwk[k]
            room = max(float(face_d[k]) - 0.25, 0.0)                 # how far toward the road a plant may reach
            pk = float(past[k])

            def lim(off_, margin=0.2):
                # metres from a root `off_` out of the edge's centre line to `margin` short of the road edge
                return max(pk - off_ - margin, 0.0)
            # ---------------------------------------------------------------- walls: ivy and ferns only where noted
            if ek == "wall":
                if not (R.w["ivy"] or R.w["fern"]) or float(h) < 0.5:
                    continue
                if ivy_rows and any(sd_ == side[k] and a_ <= float(stn[k]) <= b_ for sd_, a_, b_ in ivy_rows):
                    st["wall_under_ivy_skipped"] = st.get("wall_under_ivy_skipped", 0) + 1
                    continue
                if R.w["ivy"] and rng.random() < float(lv["ivy_per_m"]) * getattr(R, "ivy_k", 1.0) * step:
                    L = float(rng.uniform(0.6, 1.2))
                    along = tg[k] * L / 2
                    hang = float(min(rng.uniform(0.5, 1.0), float(h) * 0.9))
                    out_t = hw * 0.85 + 0.04
                    out_b = hw * (1 - 0.15 * (1 - hang / float(h))) + 0.04
                    c_t = q[k] + f_n * out_t
                    c_b = q[k] + f_n * out_b
                    zt = float(z[k] + h + 0.06)
                    tint_ = tuple(float(v) for v in rng.uniform([0.85, 0.88, 0.82], [1.0, 1.02, 0.98]))
                    if rng.random() < 0.6 or (wv2.get("enabled", False) and not wv2.get("face_mats", True)):
                        flat("ivy_hang", c_t - along, c_t + along, zt, zt, zt - hang, zt - hang, f_n, tint_)
                    else:
                        zb_ = float(z[k] + rng.uniform(0.05, 0.4) * h)
                        flat("ivy", c_b - along, c_b + along, min(zt - 0.1, zb_ + L), min(zt - 0.1, zb_ + L), zb_, zb_, f_n, tint_)
                if R.w["fern"] and rng.random() < float(lv["face_per_m"]) * 0.3 * step:
                    fz = float(rng.uniform(0.2, 0.8))
                    pt = q[k] + f_n * (hw * float(_profile("wall", fz)) - 0.05)
                    (h0, h1), (r0, r1) = hedgeart_size("hartstongue")
                    emit("hartstongue", pt[0], pt[1], float(z[k] + fz * h), rng.uniform(h0, h1), rng.uniform(r0, r1), f_n,
                         0.5, "wall_fern", limit=lim(hw * float(_profile("wall", fz)) - 0.05))
                continue
            # ---------------------------------------------------------------- face
            fr = float(lv["face_per_m"]) * (R.bank_face if ek == "bank" else R.face) * step
            # under a hedge only the bank's steep lower face shows (scenery._wall: the hedge grows down to 45 %)
            hidden = ek == "bank" and under_hedge is not None and bool(under_hedge[k])
            if hidden:
                fr *= 0.5
            grp = ng is not None and not (R.v2 and R.clipped)
            if grp and rng.random() < fr * float(ng["keep"]) / hedges_r2.group_mean(ng):
                # a group of one plant (hedges_r2.near_groups): n plants within spread_m along the edge, at about one
                # height on the face, smaller, darker, darker still at the foot; blossom only on the upper face
                n_g = hedges_r2.group_n(rng, ng)
                look_g = R.sprig(rng) if ek == "hedge" else R.face_look(rng)
                fz_g = float(rng.uniform(0.3, 0.95)) if ek == "hedge" else float(rng.uniform(0.05, 0.4 if hidden else 0.8) ** 1.3)
                shade_g = float(ng["shade"]) * float(rng.uniform(0.94, 1.06))
                for _j in range(n_g):
                    qk = q[k] + tg[k] * float(rng.uniform(-1.0, 1.0)) * float(ng["spread_m"])
                    fz = float(np.clip(fz_g + rng.uniform(-0.08, 0.08), 0.05, 0.95))
                    look = look_g
                    if look == "blossom" and fz < float(ng["blossom_from"]):
                        look = "hawthorn"
                    (h0, h1), (r0, r1) = hedgeart_size(look)
                    hh = float(rng.uniform(h0, h1)) * float(ng["size"])
                    t_ = tuple(float(v) * c_ * shade_g for v, c_ in zip(rng.uniform([0.9, 0.92, 0.88], [1.0, 1.02, 0.98]), TINT))
                    if ek == "hedge":
                        lean = float(rng.uniform(0.5, 0.95))
                        if R.v2:
                            cap_ = (float(h) * (1.0 - fz) + float(R.cv["wild_top_above_m"])) / 0.9
                            hh = max(min(hh, cap_), min(0.12, cap_))
                        lean = min(lean, room / max(hh / hedgeart.FILL[look], 0.1))
                        off = hw * float(_profile("hedge", fz)) * 0.75
                        pt = qk + f_n * off
                        emit(look, pt[0], pt[1], float(z[k] + fz * h) - 0.12 * hh, hh, float(rng.uniform(r0, r1)) * float(ng["size"]),
                             f_n, lean, "face", tint=t_, limit=lim(off), foot=float(ng["foot"]))
                    else:
                        hh *= 0.5 if R.mown and look == "grass" else 1.0
                        off = hw * float(_profile("bank", fz)) - 0.12
                        pt = qk + f_n * off
                        emit(look, pt[0], pt[1], float(z[k] + fz * h) - 0.1, hh, float(rng.uniform(r0, r1)) * float(ng["size"]), f_n,
                             min(0.15, room / max(hh, 0.1)), "face", tint=t_, limit=lim(off), foot=float(ng["foot"]))
            elif not grp and rng.random() < fr:
                if ek == "hedge":
                    look = R.sprig(rng)
                    fz = float(rng.uniform(0.3, 0.95))
                    (h0, h1), (r0, r1) = hedgeart_size(look)
                    hh = float(rng.uniform(h0, h1))
                    lean = float(rng.uniform(0.55, 1.0))                  # sprigs stand out of the face toward the light
                    if R.v2 and R.clipped:                                # a missed sprig of a cut face: short, close in
                        hh *= 0.6
                        lean *= 0.4
                    if R.v2:
                        # an upper-face sprig stood up to 1 m over the hedge's top: against the sky a dark sticker
                        # (review-v0.32.0 finding 2). At most wild_top_above_m (top_above_m clipped) over the drawn top
                        # root at z + fz h - 0.1 hh, top at root + hh: top <= z + h + above  <=>  0.9 hh <= h (1 - fz) + above
                        cap_ = (float(h) * (1.0 - fz) + float(R.cv["top_above_m" if R.clipped else "wild_top_above_m"])) / 0.9
                        hh = max(min(hh, cap_), min(0.12, cap_))
                    lean = min(lean, room / max(hh / hedgeart.FILL[look], 0.1))   # never past the road edge
                    off = hw * float(_profile("hedge", fz)) * 0.75
                    pt = q[k] + f_n * off
                    emit(look, pt[0], pt[1], float(z[k] + fz * h) - 0.1 * hh, hh, float(rng.uniform(r0, r1)), f_n, lean, "face",
                         limit=lim(off))
                else:
                    look = R.face_look(rng)
                    fz = float(rng.uniform(0.05, 0.4 if hidden else 0.8) ** 1.3)
                    (h0, h1), (r0, r1) = hedgeart_size(look)
                    hh = float(rng.uniform(h0, h1)) * (0.5 if R.mown and look == "grass" else 1.0)
                    off = hw * float(_profile("bank", fz)) - 0.08
                    pt = q[k] + f_n * off
                    emit(look, pt[0], pt[1], float(z[k] + fz * h) - 0.05, hh, float(rng.uniform(r0, r1)), f_n,
                         min(0.2, room / max(hh, 0.1)), "face", limit=lim(off))
            # ---------------------------------------------------------------- top (silhouette)
            tr = float(lv["top_per_m"]) * R.top * step
            if ek == "bank" and under_hedge is not None and under_hedge[k]:
                tr = 0.0
            if grp and rng.random() < tr * float(ng["keep"]) / hedges_r2.group_mean(ng):
                # a group on the top (hedges_r2.near_groups): on an uncut hedge leafy sprigs (no bare shoots) standing up
                # to crown_above_m over the drawn top, so the top line breaks in clumps; on a bank one plant's patch
                n_g = hedges_r2.group_n(rng, ng)
                look_g = R.top_look(rng, ek == "bank")
                if ek == "hedge" and look_g == "shoot":
                    look_g = "hawthorn"
                shade_g = float(ng["shade"]) * float(rng.uniform(1.0, 1.12))      # the crown is in the sun
                for _j in range(n_g):
                    qk = q[k] + tg[k] * float(rng.uniform(-1.0, 1.0)) * float(ng["spread_m"]) * 1.5
                    (h0, h1), (r0, r1) = hedgeart_size(look_g)
                    hh = float(rng.uniform(h0, h1)) * float(ng["size"])
                    off = float(rng.uniform(-0.2, 0.5)) * hw * (0.8 if ek == "hedge" else 0.3)
                    pt = qk + f_n * off
                    zt = float(z[k] + h * (0.78 if ek == "hedge" else 0.9))
                    if ek == "hedge":
                        hh = max(min(hh, float(z[k] + h) + float(ng["crown_above_m"]) - zt), 0.1)
                    t_ = tuple(float(v) * c_ * shade_g for v, c_ in zip(rng.uniform([0.9, 0.92, 0.88], [1.0, 1.02, 0.98]), TINT))
                    emit(look_g, pt[0], pt[1], zt, hh, float(rng.uniform(r0, r1)) * float(ng["size"]), f_n,
                         float(rng.uniform(-0.1, 0.2)), "top", tint=tuple(min(1.0, v) for v in t_), limit=lim(off),
                         foot=float(ng["foot"]) + 0.2)
            elif not grp and rng.random() < tr:
                look = R.top_look(rng, ek == "bank")
                (h0, h1), (r0, r1) = hedgeart_size(look)
                hh = float(rng.uniform(h0, h1))
                off = float(rng.uniform(-0.2, 0.6)) * hw * (0.8 if ek == "hedge" else 0.3)
                pt = q[k] + f_n * off
                zt = float(z[k] + h * (0.75 if ek == "hedge" else 0.9))     # below the wandering top (hk -10..-22 %)
                if R.v2 and ek == "hedge":
                    # review-v0.32.0 finding 2: dark spiky sprigs standing high over the hedge top read as stickers
                    # against the sky (r_10640 L). Shorter, and never more than wild_top_above_m (top_above_m on a
                    # clipped hedge) above the drawn top. ESTIMATED.
                    hh *= float(R.cv["wild_top_scale"]) if not R.clipped else 1.0
                    above = float(R.cv["top_above_m"] if R.clipped else R.cv["wild_top_above_m"])
                    hh = max(min(hh, float(z[k] + h) + above - zt), 0.1)
                emit(look, pt[0], pt[1], zt, hh, float(rng.uniform(r0, r1)), f_n, float(rng.uniform(-0.1, 0.25)), "top",
                     limit=lim(off))
            # ---------------------------------------------------------------- foot
            if float(base) > 0.3 or room <= 0.05:
                continue
            ftr = float(lv["foot_per_m"]) * R.foot * step
            if rng.random() < ftr:
                look = R.foot_look(rng)
                (h0, h1), (r0, r1) = hedgeart_size(look)
                hh = float(rng.uniform(h0, h1)) * (0.5 if R.mown or (R.v2 and R.clipped) else 1.0)
                rr_ = float(rng.uniform(r0, r1))
                out = hw * (1.24 if ek == "hedge" else 1.0) * 0.9 + float(rng.uniform(0.0, min(0.35, room)))
                pt = q[k] + f_n * out
                if sc.on_tarmac(surface, np.array([pt[0]]), np.array([pt[1]]), margin=0.2)[0]:
                    continue
                emit(look, pt[0], pt[1], float(surface(np.array([pt[0]]), np.array([pt[1]]))[0]), hh, rr_, f_n,
                     float(rng.uniform(0.0, 0.15)), "foot", limit=lim(out, 0.1))
    out = getattr(sc, "out_dir", None)
    if out is not None:
        with (Path(out) / "near_tufts.csv").open("w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["x_local", "y_local", "z_local", "look", "part", "height_m", "edge", "edge_log_index", "lod1"])
            wr.writerows(rows)
    sc.stats["near_tufts"] = {k: (round(float(v), 1) if isinstance(v, (float, np.floating)) else v) for k, v in st.items()}
    return st


def hedgeart_size(look):
    return SIZE[look]
