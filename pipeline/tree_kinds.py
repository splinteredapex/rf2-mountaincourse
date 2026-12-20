"""Roadside tree kinds read from the films, run by run and side (T-015, 17 Dec 2026; docs/trees.md).

data/tree_kinds.csv: per side, runs of road and the KIND of trees within about 30 m of the road edge, read from the 2023
onboard film's contact sheets (every sheet of the lowland lap; one in three on the open Mountain), stations converted
from the sheet labels with work/video_2023/survey/frames_true.csv. Every row is SEEN. Kinds:

    wood_full   broadleaf wood or belt whose leaves come down to the bank: trunks hidden by leaves, ivy and undergrowth
    tunnel      tall broadleaf trees whose crowns meet over the road; stems at the edge ivy-clad, undergrowth below
    hedgerow    single or scattered trees in a hedge, bank or wall line, field or sky between; crowns from 2-4 m
    parkland    high-crowned specimen trees with clear trunks over grass, a lawn, or behind a wall or railings
    garden      village trees: ornamental, garden conifers, palms, small trees behind house walls
    conifer     conifer plantation or belt
    scrub       low wind-shaped trees or scrub, 2-5 m, on exposed ground
    none        no tree within about 30 m

`form(...)` turns a tree's kind into how it is drawn (pipeline/scenery.py Scenery._tree): where its leaves start, which
crown drawing, how dark its stem stands in the shade, how often ivy climbs it, its species, and whether a tree in the
woods behind gets the cheaper two-card crown. Where no row covers a tree (beyond `reach_m` of the edge, or a run no row
logs), the RULE decides: a tree in a block of canopy (the canopy-height raster) is drawn as a wood tree, others as
before. ESTIMATED: every number in FORMS and in config/course.yaml scenery.tree_kinds.

Switch: scenery.tree_kinds.enabled (config/course.yaml). false = every tree as 0.36.0.
"""
from __future__ import annotations

import csv
from bisect import bisect_right
from pathlib import Path

import numpy as np

KINDS = ("wood_full", "tunnel", "hedgerow", "parkland", "garden", "conifer", "scrub", "none")

# Per kind (ESTIMATED from the films' look; the crown starts are the agents' readings, docs/trees.md):
#   crown_from: (lo, hi) metres above the ground where a broadleaf crown's leaves start, for a tree within reach_m;
#               None = the species' own crown base (styles.SPECIES base), as before.
#   full: the species' full crown drawing on every card (no high-crowned second drawing, which is a third bare stem).
#   bark: the stem's value in the shade (vertex colour x this): a stem under a closed canopy is dark, not pale grey.
#   ivy: share of broadleaf stems ivy-clad where the row says "unknown" ("yes": ivy_yes, "no": ivy_no).
#   broadleaf: a conifer the canopy rule picked is redrawn as a broadleaf of the stretch's mix.
#   low: every crown card shows the species' woodland-edge drawing (tree form v3, leafart.V3: leaves to the card's foot).
FORMS = {
    "wood_full": dict(crown_from=(0.6, 1.6), full=True, bark=0.55, ivy=0.5, broadleaf=True, low=True),
    "tunnel":    dict(crown_from=(2.8, 4.2), full=True, bark=0.6, ivy=0.6, broadleaf=True, low=False),
    "hedgerow":  dict(crown_from=(1.6, 3.0), full=True, bark=0.75, ivy=0.5, broadleaf=True, low=True),
    "parkland":  dict(crown_from=None, full=True, bark=0.85, ivy=0.25, broadleaf=True, low=False),
    "garden":    dict(crown_from=(1.0, 2.4), full=True, bark=0.85, ivy=0.15, broadleaf=False, low=True),
    "conifer":   dict(crown_from=None, full=False, bark=0.6, ivy=0.0, broadleaf=False, low=False),
    "scrub":     dict(crown_from=(0.3, 1.0), full=True, bark=0.75, ivy=0.1, broadleaf=False, low=True),
    # the rule, where no row covers the tree: woods (a block of canopy) and the rest
    "rule_wood": dict(crown_from=(1.0, 2.5), back_from=(2.5, 4.5), full=True, bark=0.6, ivy=0.3, broadleaf=False, low=True),
    "rule_open": dict(crown_from=None, full=False, bark=0.85, ivy=0.3, broadleaf=False, low=False),
}
IVY_YES, IVY_NO = 0.85, 0.1
BROADLEAF_MIX = {"sycamore": 4, "ash": 3, "beech": 2, "oak": 1}
CONIFER_MIX = {"spruce": 2, "douglas_fir": 2, "pine": 1, "larch": 0.5}
SCRUB_MIX = {"hawthorn": 5, "elder": 1, "willow": 1, "rowan": 1}
CONES = ("spruce", "douglas_fir", "larch", "leylandii", "pine", "monterey_cypress")


class TreeKinds:
    """The csv's rows by side, looked up by station."""

    def __init__(self, rows):
        self.by_side = {"L": [], "R": []}
        for r in rows:
            try:
                a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
            except (KeyError, ValueError):
                continue
            if r.get("kind") not in KINDS:
                continue
            for sd in ("L", "R") if r.get("side") == "B" else (r.get("side"),):
                if sd in self.by_side:
                    self.by_side[sd].append((a, b, r))
        for sd in self.by_side:
            self.by_side[sd].sort(key=lambda t: t[0])
        self._starts = {sd: [t[0] for t in v] for sd, v in self.by_side.items()}

    @classmethod
    def load(cls, path):
        path = Path(path)
        if not path.exists():
            return cls([])
        return cls(list(csv.DictReader(path.open(encoding="utf-8"))))

    def __len__(self):
        return sum(len(v) for v in self.by_side.values())

    def at(self, station, side, tol=10.0):
        """The row covering `station` on `side` (the shortest where rows overlap; within tol metres of a run's ends when
        none covers it), or None."""
        runs = self.by_side.get(side) or []
        if not runs:
            return None
        k = bisect_right(self._starts[side], station + tol)
        best = None
        for a, b, r in runs[max(0, k - 40):k]:
            if a - tol <= station <= b + tol:
                d = 0.0 if a <= station <= b else min(abs(station - a), abs(station - b))
                key = (d, b - a)
                if best is None or key < best[0]:
                    best = (key, r)
        return best[1] if best else None


def pick(rng, mix):
    keys = list(mix)
    p = np.array([float(mix[k]) for k in keys])
    return keys[int(rng.choice(len(keys), p=p / p.sum()))]


# Species that stand out by colour or shape (dark red, palm, blossom, gold): one tree of them is noticed in a run, so the
# film's naming one means "one or two here", not "a share of every tree". Drawn only where a film row names them, at most
# one per strong_per_m (scenery.tree_kinds) of that run and side; the placer's own choice of one elsewhere near the road is
# swapped for a common broadleaf. Coordinator review 17 Dec 2026: Union Mills (4,165-4,360 m) drew a dark copper crown in
# every fifth tree where the 2023 onboard shows one.
STRONG = ("copper_beech", "cordyline", "cherry", "monterey_cypress")

# words a reader used for "trees of no particular species": they keep the placer's own choice
GENERIC = ("broadleaf", "shrubs", "mixed", "trees")


def _named_species(row, species_ok):
    """Species the row names that the model draws (e.g. "ash;sycamore" -> [ash, sycamore]). A generic word
    ("broadleaf") gives None: the placer's own species, so "broadleaf;copper beech" is mostly the placer's trees."""
    out = []
    for s in str(row.get("species") or "").lower().replace(" ", "_").split(";"):
        s = s.strip()
        if s in GENERIC:
            out.append(None)
            continue
        s = {"copper_beech": "copper_beech", "copper": "copper_beech", "scots_pine": "pine", "horse_chestnut": "horse_chestnut",
             "cypress": "leylandii", "golden_cypress": "leylandii", "leylandii": "leylandii", "fir": "douglas_fir",
             "monterey": "monterey_cypress", "palm": "cordyline"}.get(s, s)
        if s in species_ok:
            out.append(s)
    return out


def form(row, rng, species, d_edge, cfg, woodland=False, species_ok=()):
    """How one tree is drawn. row: its tree_kinds row or None; rng: the tree's own generator; species: the species the
    placer chose; d_edge: metres beyond the road edge; cfg: scenery.tree_kinds; woodland: the tree stands in a block of
    canopy (rule). Returns a dict: kind, basis ('film' or 'rule'), species, crown_from (metres or None), full, bark, ivy
    (share), back (True: a tree in the woods behind, two crown cards and few clusters), drop (True: not drawn)."""
    reach = float(cfg.get("reach_m", 35.0))
    near = row is not None and d_edge <= reach
    kind = row["kind"] if near else ("rule_wood" if woodland else "rule_open")
    front_conifer = mixed_conifer = False
    if near and kind == "conifer":
        # a conifer run whose conifers stand back, or that names broadleaf too: the front row is broadleaf in leaf to
        # the bank, and behind it the placer's own trees stay (no tree is turned into a conifer). SEEN: 2023 onboard
        # 13,757-13,932 R "plantation back, broadleaf near"; coordinator review 17 Dec 2026 (dark columns at 13,850 m)
        nm_ = _named_species(row, tuple(species_ok))
        if str(row.get("distance") or "") == "back" or any(n is None or n not in CONES for n in nm_):
            mixed_conifer = True
            if d_edge <= float(cfg.get("conifer_front_m", 12.0)):
                kind, front_conifer = "wood_full", True
    f = dict(FORMS[kind] if kind in FORMS else FORMS["rule_open"])
    out = dict(kind=kind, basis="film" if near else "rule", species=species, crown_from=None, full=f["full"], low=f["low"], under=False,
               bark=float(f["bark"]), ivy=float(f["ivy"]), back=False, drop=False)
    if kind == "none":
        # the film sees no tree on this side: the canopy map's tree is dropped within none_clear_m of the edge (further
        # back it may be a garden tree the film saw past)
        out.update(kind="none", full=False, low=False, bark=0.85, ivy=0.0)
        if d_edge <= float(cfg.get("none_clear_m", 8.0)) and row.get("confidence") in ("high", "med"):
            out["drop"] = True
        return out
    sp_ok = tuple(species_ok)
    if near:
        named = _named_species(row, sp_ok)
        if front_conifer:
            named = [n for n in named if n is None or n not in CONES] or [None]
        chosen = None
        if named and rng.random() < float(cfg.get("named_share", 0.6)):
            chosen = named[int(rng.integers(0, len(named)))]
        if chosen:
            out["species"] = chosen
        elif species in STRONG and species not in named:
            out["species"] = pick(rng, BROADLEAF_MIX)       # not seen in this run: a common broadleaf
            out["strong_swapped"] = True
        elif kind == "conifer" and species not in CONES and not mixed_conifer:
            out["species"] = pick(rng, CONIFER_MIX)
        elif kind == "scrub" and species not in SCRUB_MIX:
            out["species"] = pick(rng, SCRUB_MIX)
        elif f["broadleaf"] and species in CONES:
            out["species"] = pick(rng, BROADLEAF_MIX)
        iv = str(row.get("ivy") or "").lower()
        out["ivy"] = IVY_YES if iv == "yes" else IVY_NO if iv == "no" else out["ivy"]
        cf = f["crown_from"]
        if cf is not None:
            out["crown_from"] = float(rng.uniform(*cf))
        # undergrowth under the roadside crowns (scenery._tree): the films' wood_full and tunnel runs, unless the row saw none
        out["under"] = kind in ("wood_full", "tunnel") and str(row.get("undergrowth") or "").lower() != "no" \
            and d_edge <= float(cfg.get("under_within_m", 14.0))
    else:
        back = d_edge > float(cfg.get("back_from_m", 30.0))
        cf = f.get("back_from") if back else f["crown_from"]     # the front of the woods in leaf to the ground; behind, 2.5-4.5 m
        if cf is not None:
            out["crown_from"] = float(rng.uniform(*cf))
        if back:
            out["back"] = bool(cfg.get("back_cards", True))
    return out
