"""Rough verges from the film survey (review-v0.29.0 finding 8, plan item 7; 15 Dec 2026).

0.29.0 gave five hand-listed stretches (1.2 side-km: Brandish, Cronk-y-Voddy, Rhencullen) the moor verge's straw turf
and low tussock clumps (config/course.yaml scenery.verge_strips and scenery.moor_cover.patches, "Lowland rough
verges"). The 2023 onboard shows long, rough or dry grass along much more of the lowland course. This module reads
data/roadside_survey.csv for 2023 rows (high or med confidence) whose note says so ("long grass verge", "dry grass
bank", "tall grass bank", "rough grass/bracken bank", "wildflower verge", "overgrown verge") on an edge that faces the
road with grass (sod bank, open grass, hedge, hedge bank, post-and-wire fence), joins neighbours on each side, and
adds one verge strip and one plant patch per stretch to the config before the build reads it.

SEEN: where (the rows, their film times in each entry's `why`). ESTIMATED: the strip width, the plant mix, density and
sizes (the 0.29.0 Brandish entries'). Hand entries win: a stretch is not added where one already lies.
Switch: scenery.rough_verges_survey.enabled (false = the hand list only, as 0.30.0).

Lush (fix32, 15 Dec; scenery.rough_verges_survey.lush): the 2023 onboard at Brandish (1163-1166 s) shows the rough
verges and banks as dense, green, seeding long grass in June, not the moor's tan straw. With lush on, every rough
stretch (hand entries and survey ones alike: a moor_cover patch flagged rough, or lying beside a rough verge strip on
its side) takes green tints per plant look, a little more and larger plants (m2_scale, height_scale, width_scale),
and the ground under it (moor_verge strip, moor_bank bank face and top) a vertex-colour tint (zone_tint, read by
pipeline/vcol.py for the materials listed). SEEN: the colour against the road in the same frame (docs/scenery.md
"Rough verges: lush"). ESTIMATED: plant sizes and density. lush.enabled: false = as staging-0.31.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROUGH = re.compile(r"\b(?:long|tall|rough|dry|overgrown|uncut|seeding|unkempt)(?: and \w+)?[ /]+(?:\w+ )?(?:grass|verge)"
                   r"|wild ?flower|bracken|tussock", re.I)
NOT_ROUGH = re.compile(r"roughcast|mown|clipped verge|lawn", re.I)
VALUES = ("sod_bank", "open_grass", "hedge", "hedge_bank", "fence_post_wire")
TINTS = {"tussock": [1.0, 0.9, 0.66], "bracken": [1.0, 0.76, 0.48], "rush": [0.95, 0.92, 0.7]}


def stretches(rows, cfg_rv):
    """[(from, to, side, [(t_from_s, note), ...])] of rough-grass survey rows, joined where under join_m apart."""
    skip = [tuple(map(float, s_)) for s_ in cfg_rv.get("skip_m") or []]
    join_m = float(cfg_rv.get("join_m", 30.0))
    min_m = float(cfg_rv.get("min_len_m", 25.0))
    got = {"L": [], "R": []}
    for r in rows:
        if r.get("kind") != "edge" or r.get("film") != "video_2023" or r.get("confidence") not in ("high", "med"):
            continue
        if r.get("value") not in VALUES:
            continue
        note = r.get("notes") or ""
        if not ROUGH.search(note) or NOT_ROUGH.search(note):
            continue
        try:
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        except ValueError:
            continue
        if any(s0 <= (a + b) / 2 <= s1 for s0, s1 in skip):
            continue
        for sd in ("L", "R") if r["side"] in ("B", "both") else (r["side"],):
            if sd in got:
                got[sd].append((a, b, r.get("t_from_s", ""), note, r["value"]))
    out = []
    for sd, lst in got.items():
        lst.sort()
        cur = None
        for a, b, t, note, val in lst:
            if cur and a - cur[1] <= join_m:
                cur[1] = max(cur[1], b)
                cur[3].append((t, note, val))
            else:
                if cur:
                    out.append(tuple(cur))
                cur = [a, b, sd, [(t, note, val)]]
        if cur:
            out.append(tuple(cur))
    return [o for o in out if o[1] - o[0] >= min_m]


def expand(cfg, work):
    """Add the survey's rough stretches to cfg['scenery'] verge_strips.strips and moor_cover.patches (in place).
    Returns the stretches added."""
    sc = cfg.setdefault("scenery", {})
    rv = sc.get("rough_verges_survey") or {}
    if not rv.get("enabled", False):
        lush(cfg)
        lowland_banks(cfg)
        return []
    path = Path(work) / "data/roadside_survey.csv"
    if not path.exists():
        lush(cfg)
        lowland_banks(cfg)
        return []
    vs = sc.setdefault("verge_strips", {})
    strips = vs.setdefault("strips", [])
    patches = sc.setdefault("moor_cover", {}).setdefault("patches", [])
    have = {"L": [], "R": []}
    for s_ in strips:
        if s_.get("rough") and s_.get("enabled", True):
            for sd in ("L", "R") if s_.get("side", "B") == "B" else (s_["side"],):
                have[sd].append((float(s_["from"]), float(s_["to"])))
    added = []
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for a, b, sd, src in stretches(rows, rv):
        # hand entries win: trim a stretch to what no hand entry covers (keep the longer free piece)
        pieces = [(a, b)]
        for h0, h1 in have[sd]:
            nxt = []
            for p0, p1 in pieces:
                if h1 <= p0 or h0 >= p1:
                    nxt.append((p0, p1))
                    continue
                if h0 > p0:
                    nxt.append((p0, h0))
                if h1 < p1:
                    nxt.append((h1, p1))
            pieces = nxt
        for p0, p1 in pieces:
            if p1 - p0 < float(rv.get("min_len_m", 25.0)):
                continue
            ts = ", ".join(sorted({str(t) for t, _, _ in src if t}))
            why = f"survey rough grass (2023 {ts} s): " + "; ".join(sorted({n[:60] for _, n, _ in src}))[:160]
            strips.append({"from": round(p0), "to": round(p1), "side": sd, "material": rv.get("material", "moor_verge"),
                           "width_m": float(rv.get("width_m", 2.0)), "rough": True, "enabled": True, "why": why})
            patches.append({"from_m": round(p0), "to_m": round(p1), "side": sd, "from_edge_m": 0.3,
                            "to_edge_m": float(rv.get("to_edge_m", 4.0)), "m2": float(rv.get("m2", 3.0)),
                            "height_scale": float(rv.get("height_scale", 0.55)), "width_scale": 1.2, "foot": 0.8,
                            "tarmac_clear_m": 0.3, "tints": TINTS,
                            # a grass bank in the moor ground's dry turf, not lowland moss-on-rock (Brandish approach)
                            "bank_moor": bool(rv.get("bank_moor", True)) and (any(v == "sod_bank" for _, _, v in src) or any(
                                f_.get("enabled", True) and f_.get("value") == "sod_bank" and f_.get("side") in (sd, "B")
                                and float(f_["from_m"]) < p1 and float(f_["to_m"]) > p0
                                for f_ in sc.get("survey_edge_fixes") or [])),
                            "mix": dict(rv.get("mix") or {"tussock": 0.7, "rush": 0.1, "bracken": 0.12, "gorse": 0.08}),
                            "rough": True, "enabled": True, "why": why})
            added.append((round(p0), round(p1), sd, why))
    sc["_rough_verges_added"] = added
    lush(cfg)
    lowland_banks(cfg)
    return added


def lowland_banks(cfg):
    """scenery.rough_verges_survey.lowland_bank_face (15 Dec, review-v0.33.0 finding 4): a rough stretch's film sod bank
    drawn in the lowland bank face (`bank`, turf top grass_verge) instead of the Mountain's cut-bank face (moor_bank,
    bank_moor). The bank_moor flag gave the lowland rough-grass banks (6,347-36,155 and 56,104-59,219: 18 stretches,
    11 of them named by the review) the moor face, which since 0.33.0 is the Mountain's grass-and-heather face; the 2023
    onboard at 146.7, 152.7, 171.2, 377.9, 445.6, 474.3, 501.5, 540.7, 589.7, 693.3 and 731.4 s shows green long-grass
    banks (dry and straw-pale at 146.7 and 589.7 s), wildflowers, bracken, gorse and hawthorn, no heather. The long-grass
    cards (lush, sward) stay. Patches that are not rough (the Gooseneck's inside, 40,910-41,012 R: gorse, dead bracken
    and heather on the Mountain's edge) keep bank_moor. In place; returns how many patches it changed. enabled: false
    (or absent) = as 0.33.0."""
    sc = cfg.get("scenery") or {}
    lb = (sc.get("rough_verges_survey") or {}).get("lowland_bank_face") or {}
    if not lb.get("enabled", False):
        return 0
    strips = (sc.get("verge_strips") or {}).get("strips") or []
    n = 0
    for p_ in (sc.get("moor_cover") or {}).get("patches") or []:
        if p_.get("enabled", True) and p_.get("bank_moor") and _is_rough(p_, strips):
            p_["bank_moor"] = False
            n += 1
    sc["_rough_banks_lowland"] = n
    return n


def _is_rough(p_, strips):
    """A moor_cover patch that is a lowland rough verge: flagged so, or beside an enabled rough verge strip on its side."""
    if p_.get("rough"):
        return True
    a, b, sd = float(p_["from_m"]), float(p_["to_m"]), p_.get("side", "B")
    for s_ in strips:
        if not (s_.get("rough") and s_.get("enabled", True)):
            continue
        ss = s_.get("side", "B")
        if (sd == ss or "B" in (sd, ss)) and float(s_["from"]) < b and float(s_["to"]) > a:
            return True
    return False


def lush(cfg):
    """scenery.rough_verges_survey.lush: green, denser rough verges (see the module notes). In place; returns how many
    patches it changed. Off (or absent): nothing changes."""
    sc = cfg.get("scenery") or {}
    lu = (sc.get("rough_verges_survey") or {}).get("lush") or {}
    ZONES[0] = None
    if not lu.get("enabled", False):
        return 0
    strips = (sc.get("verge_strips") or {}).get("strips") or []
    n = 0
    for p_ in (sc.get("moor_cover") or {}).get("patches") or []:
        if not p_.get("enabled", True) or not _is_rough(p_, strips):
            continue
        p_["tints"] = {**(p_.get("tints") or {}), **{k: list(v) for k, v in (lu.get("tints") or {}).items()}}
        p_["m2"] = float(p_.get("m2", 2.0)) * float(lu.get("m2_scale", 1.0))
        if lu.get("height_scale") is not None:
            p_["height_scale"] = float(lu["height_scale"])
        if lu.get("width_scale") is not None:
            p_["width_scale"] = float(lu["width_scale"])
        p_["lush"] = True
        sw_ = lu.get("sward") or {}
        if sw_.get("enabled", False):            # continuous long-grass rows (scenery._rough_sward); absent = 0.32.0
            p_["sward"] = dict(sw_)
            p_["m2"] = float(p_["m2"]) * float(sw_.get("clump_m2_scale", 1.0))
        n += 1
    sc["_rough_verges_lush"] = n
    return n


# The ground tint of the lush rough stretches, by place (set by build_track once the centreline is known; read by
# vcol.colours for lush.materials). None = off.
ZONES = [None]


def set_zones(cfg, pe, pn, te, tn, s_map, origin, to_new=None):
    """Register the lush stretches' ground tint for vcol: the rough verge strips (data stations, mapped by to_new to
    the build's) on their side, out to lush.reach_m from the centre line. pe, pn, te, tn: the build's centre line
    (world metres) and unit tangent; origin: the build's local origin (east, north)."""
    ZONES[0] = None
    lu = (((cfg.get("scenery") or {}).get("rough_verges_survey") or {}).get("lush")) or {}
    if not lu.get("enabled", False) or not lu.get("ground_tint"):
        return 0
    import numpy as np
    s_map = np.asarray(s_map, float)
    keep = np.zeros((len(s_map), 2), bool)                 # [:, 0] left, [:, 1] right
    for s_ in ((cfg.get("scenery") or {}).get("verge_strips") or {}).get("strips") or []:
        if not (s_.get("rough") and s_.get("enabled", True)):
            continue
        a_, b_ = float(s_["from"]), float(s_["to"])
        if to_new is not None:
            a_, b_ = float(to_new(np.array([a_]))[0]), float(to_new(np.array([b_]))[0])
        if not (np.isfinite(a_) and np.isfinite(b_)):
            continue
        inr = (s_map >= a_) & (s_map <= b_)
        sd = s_.get("side", "B")
        if sd in ("L", "B"):
            keep[:, 0] |= inr
        if sd in ("R", "B"):
            keep[:, 1] |= inr
    if not keep.any():
        return 0
    from scipy.spatial import cKDTree
    xy = np.c_[np.asarray(pe, float) - origin[0], np.asarray(pn, float) - origin[1]]
    ZONES[0] = dict(tree=cKDTree(xy), xy=xy, t=np.c_[te, tn], keep=keep, reach=float(lu.get("reach_m", 14.0)),
                    tint=np.asarray(lu["ground_tint"], float), mats=set(lu.get("materials") or ("moor_verge", "moor_bank")))
    return int(keep.sum())


def zone_tint(material, xy_local):
    """(N,3) vertex-colour multipliers (1 outside the lush stretches) for material at local xy, or None when off or
    the material is not one lush tints."""
    z = ZONES[0]
    if z is None or material not in z["mats"] or not len(xy_local):
        return None
    import numpy as np
    xy = np.asarray(xy_local, float).reshape(-1, 2)
    d, j = z["tree"].query(xy)
    rel = xy - z["xy"][j]
    left = (z["t"][j, 0] * rel[:, 1] - z["t"][j, 1] * rel[:, 0]) > 0
    on = z["keep"][j, np.where(left, 0, 1)] & (d <= z["reach"])
    out = np.ones((len(xy), 3))
    out[on] = z["tint"]
    return out


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from project import read
    cfg, root, work = read(sys.argv[1] if len(sys.argv) > 1 else None)
    got = expand(cfg, work)
    for g in got:
        print(*g)
    by = {"L": 0, "R": 0}
    for a, b, sd, _ in got:
        by[sd] += b - a
    print(f"{len(got)} stretches, L {by['L'] / 1000:.2f} km, R {by['R'] / 1000:.2f} km")
