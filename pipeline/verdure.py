"""What grows on and beside the roadside edges, read from the film survey's notes (improvement item 5, 12 Dec 2026:
banks, hedges and trees as the films show them).

The survey (data/roadside_survey.csv) describes each stretch in words: "stone-faced bank topped with gorse",
"clipped beech hedge", "tall overgrown thorn hedge with ash trees", "fern-covered bank, trees overhead". Before this
module only a few of those words changed the build (a hedge or scrub flag on a sod bank). Here every edge row's note
becomes a small set of traits, and the generators (scenery._wall, _survey_edges, _survey_trees) shape the bank, the
hedge and the trees from them, so neighbouring stretches differ as they do in the films.

SEEN: the words (what the film shows at that stretch). ESTIMATED: every number a word is turned into (shares,
spacings, heights), and everything where the note is silent (the stretch's rule in config/scenery_style.yaml).
"""
from __future__ import annotations

import re

import numpy as np

# ---- plants on a bank or in a hedge: note word -> shrub look (pipeline/trees.SHRUBS)
_GROWTH = [(r"gorse|furze|whin", "gorse"), (r"fuchsia", "fuchsia"), (r"bracken|ferns?\b|ferny", "bracken"),
           (r"brambles?|briars?|ivy|honeysuckle|nettles?", "bramble"), (r"hawthorn|blackthorn|thorn\b|blossom|may\b", "hawthorn"),
           (r"heather|ling\b", "heather"), (r"long grass|rough grass|tall grass|grass(y|ed)?\b|rushes|weeds?|cow parsley|wild ?flowers?|foxgloves?", "grass"),
           (r"rhododendron|laurel|scrub|bushes|shrubs?\b|overgrown|undergrowth", "scrub")]
_TREE_WORDS = [(r"\bash\b", "ash"), (r"sycamores?", "sycamore"), (r"beech(es)?\b", "beech"), (r"copper beech", "copper_beech"),
               (r"\boaks?\b", "oak"), (r"willows?", "willow"), (r"alders?", "alder"), (r"birch(es)?", "birch"), (r"holl(y|ies)", "holly"),
               (r"hawthorns?|thorn trees?|blossom", "hawthorn"), (r"elders?\b", "elder"), (r"rowans?|mountain ash", "rowan"),
               (r"limes?\b", "lime"), (r"chestnuts?", "horse_chestnut"), (r"cherr(y|ies)", "cherry"),
               (r"pines?\b", "pine"), (r"spruces?|firs?\b|conifers?|evergreens?|plantation", "spruce"), (r"larch(es)?", "larch"),
               (r"leylandii|cypress(es)?|macrocarpa", "leylandii"), (r"palms?\b|cordylines?", "cordyline")]
_CONIFER = ("spruce", "douglas_fir", "pine", "larch", "leylandii", "monterey_cypress")

_CLIPPED = re.compile(r"clipped|trimmed|neat|manicured|tidy|cut hedge|garden hedge|privet|box hedge|low hedge|flailed", re.I)
_RAGGED = re.compile(r"overgrown|ragged|untrimmed|unkempt|wild|straggl|gappy|gaps\b|thin hedge|tall|thorn|hawthorn|bramble|"
                     r"scrub|bushes|outgrown|rough|ivy|trees", re.I)
_STONE = re.compile(r"stone[- ]faced|stone[- ]fac|faced (with|in) stone|stone (bank|hedge|revet|base|foot|footing|retaining)|"
                    r"(rubble|slate|dry[- ]stone|stone)[^,;.]{0,18}(under|below|at (the |its )?(foot|base)|beneath)|"
                    r"(bank|hedge)[^,;.]{0,12}(on|over|above|atop) [^,;.]{0,14}(wall|stone)|stone wall with [^,;.]{0,12}hedge|sod[- ]topped|sod top|turf[- ]topped|earth[- ]and[- ]stone|stone[- ]and[- ](earth|sod)", re.I)
_SOME_STONE = re.compile(r"\bstone|rubble|slate|rock", re.I)
_BARE = re.compile(r"\bmown|mowed|close-cropped|short grass|bare (earth|bank)|smooth grass|clean grass|neat grass", re.I)
_EARTH = re.compile(r"\bearth\b|bare (earth|soil)|eroded|worn|soil", re.I)
_LUSH = re.compile(r"overgrown|dense|thick|lush|covered|clothed|deep|heavy|tall (grass|fern|bracken)|ferny|wooded|shade", re.I)
_BIG_TREES = re.compile(r"large|big|tall|mature|huge|great|old|avenue|tunnel|overh|arch", re.I)
_SMALL_TREES = re.compile(r"small|young|sapling|scrubby|low|stunted|thin|sparse|spindly|few|scattered|odd tree|single", re.I)
_SPARSE = re.compile(r"scattered|sparse|few|odd|single|isolated|occasional|one or two|a tree|gappy|thin", re.I)
_DENSE = re.compile(r"dense|thick|continuous|wood(ed|land)?|tunnel|avenue|line of|row of|belt|plantation|heavy|canopy", re.I)
# rock-bank face (0.36, review-v0.35.0 delta 4 / plan 8): a bank the note calls rock or moss (Laurel Bank 13,563-14,280 L,
# car2022 "moss- and ivy-covered rock bank"; Glen Helen 15,139 L "steep earth and rock bank") is a mossy rock face, not
# turf; "rock ... patches" or "outcrops near" only in places; a fern- or ivy-covered bank (the face, not ivy-clad trees)
# shows the rock in places under the fronds. White painted rocks or bags at a foot are race kit, not the bank.
_ROCK_BANK = re.compile(r"\brock(s|y)?\b(?![- ]?(or|and) (white )?(bags|sandbags))(?! (or bags|bags))|\bmoss(y|-| |\b)|\bshale\b|"
                        r"\bslate (rock|face|outcrop)|\boutcrops?\b|\bcrags?\b", re.I)
_ROCK_PATCH = re.compile(r"(rock|outcrop)[^,;.]{0,24}(patch|near|in places)|outcrops? near|patches of rock", re.I)
_FERN_BANK = re.compile(r"\bferns?\b|\bferny\b|\bfern-|ivy[- ](covered|clad)?[^,;.]{0,20}\b(bank|rock|earth|face)\b|"
                        r"\b(bank|face)[^,;.]{0,12}\bivy\b(?![- ]clad trees)", re.I)
# canopy (0.36, review-v0.33.0 finding 3, carried to v0.35.0): the bank stands in the trees' shade; under canopy the films'
# banks are dark green (2023 306 s 30, 45, 20; 322 s 29, 41, 19), never lime. Not trees "beyond" or in the distance.
_CANOPY = re.compile(r"under (the )?(tall |mature |dark |big |large |dense |overhanging )?(trees|woodland|canopy|conifers|"
                     r"evergreens?|beech(es)?|sycamores?|wood)|(trees|woodland|wood|canopy|branches)[^,;.]{0,14}"
                     r"(above|overhead|overhang\w*|on top|over (the )?(road|bank))|tunnel|wooded|deep shade|\bshaded?\b|\bdark\b",
                     re.I)
_CANOPY_FAR = re.compile(r"(trees?|woodland|wood)[^;,.]{0,12}(beyond|in the distance|far\b)", re.I)


def rock_code(notes: str) -> str:
    """What the note says of a bank's face for the rock-bank face: k (rock or moss: all the face), p (rock in patches),
    f (ferns or ivy on the face: rock in places under them), "" (nothing). SEEN: the words."""
    low = (notes or "").lower()
    low = re.sub(r"white[- ]painted rocks?( or bags)?|rocks? or bags|white rocks?", "", low)
    if _ROCK_BANK.search(low):
        return "p" if _ROCK_PATCH.search(low) else "k"
    return "f" if _FERN_BANK.search(low) else ""


def canopy_code(notes: str) -> str:
    """1 where the note puts the edge under trees or in their shade (not trees far off), else 0. SEEN: the words."""
    low = (notes or "").lower()
    return "1" if (_CANOPY.search(low) and not (_CANOPY_FAR.search(low) and not re.search(r"under|above|overh|tunnel", low))) else "0"


def traits(value: str, notes: str) -> str:
    """Compact, hashable code of what an edge row's note says: `face|style|growth|lush|rock|canopy`.
    face: s (stone-faced), m (some stone showing), e (earth showing), b (bare or mown grass), - (not said);
    style (hedges): c (clipped), r (ragged, overgrown), - (not said);
    growth: looks named, in the note's order, comma separated; lush: 1 where the note says dense or overgrown;
    rock: rock_code (k, p, f or empty); canopy: canopy_code (1 or 0)."""
    nt = notes or ""
    low = nt.lower()
    if re.search(r"\bno (hedge|gorse|scrub|growth)", low):
        low = re.sub(r"\bno (hedge|gorse|scrub|growth)\w*", "", low)
    face = "s" if _STONE.search(low) else "b" if _BARE.search(low) else "e" if _EARTH.search(low) else \
        "m" if (value in ("sod_bank", "hedge_bank") and _SOME_STONE.search(low) and not re.search(r"stone wall (beyond|behind|after|then)", low)) else "-"
    style = "c" if _CLIPPED.search(low) and not re.search(r"overgrown|ragged|untrimmed", low) else "r" if _RAGGED.search(low) else "-"
    found = [(m.start(), look) for pat, look in _GROWTH for m in [re.search(pat, low)] if m]
    growth = []
    for _, look in sorted(found):
        if look not in growth:
            growth.append(look)
    if "gorse" in growth and re.search(r"yellow|flower|bloom", low):
        growth[growth.index("gorse")] = "gorse_flower"
    lush = "1" if _LUSH.search(low) else "0"
    return f"{face}|{style}|{','.join(growth)}|{lush}|{rock_code(nt)}|{canopy_code(nt)}"


def decode(code: str | None) -> dict:
    """traits() code -> dict(face, style, growth [looks], lush bool, rock (k/p/f/""), canopy bool, said bool).
    None or "" = nothing said. Codes of four fields (before 0.36) decode with no rock and no canopy."""
    if not code:
        return dict(face="-", style="-", growth=[], lush=False, rock="", canopy=False, said=False)
    face, style, growth, lush, rock, canopy = (code.split("|") + ["", "", "", "", "", ""])[:6]
    g = [x for x in growth.split(",") if x]
    return dict(face=face or "-", style=style or "-", growth=g, lush=lush == "1", rock=rock, canopy=canopy == "1",
                said=bool(g) or face != "-" or style != "-")


def growth_mix(tr: dict, flavour: dict, where: str) -> tuple[list, list]:
    """Looks and their shares for the clumps on a bank: `where` = "top" (the crest) or "face" (the side that looks at
    the road). What the note names takes 75 % between its plants; the rest is the stretch's own mix. Where the note
    names nothing: long grass and bracken on the face, the stretch's shrubs on the top (gorse on the exposed
    stretches: `gorse_banks`, `exposed`; fuchsia and bramble in the sheltered lowlands). ESTIMATED shares."""
    gorse = float(flavour.get("gorse_banks", 0.1))
    exposed = bool(flavour.get("exposed"))
    if where == "face":
        base = {"grass": 0.52, "bracken": 0.36 if not exposed else 0.22, "bramble": 0.06, "gorse": 0.04 + gorse * 0.3,
                "heather": 0.10 if exposed else 0.0}
    else:
        base = {"gorse": 0.14 + gorse, "gorse_flower": 0.04 + gorse * 0.3, "bracken": 0.22, "grass": 0.24,
                "bramble": 0.14 if not exposed else 0.05, "hawthorn": 0.12, "fuchsia": 0.07 if not exposed else 0.0,
                "heather": 0.16 if exposed else 0.0}
    named = {}
    for look in tr.get("growth", []):
        if look == "scrub":
            named.update({"bramble": 1.0, "hawthorn": 0.8, "gorse": 0.5})
        elif look == "hawthorn" and where == "face":
            named["bramble"] = named.get("bramble", 0) + 0.6
        elif look == "gorse_flower":
            named.update({"gorse_flower": 1.0, "gorse": 0.8})
        else:
            named[look] = named.get(look, 0) + 1.0
    tot_b = sum(base.values())
    mix = {k: 0.25 * v / tot_b for k, v in base.items()} if named else {k: v / tot_b for k, v in base.items()}
    tot_n = sum(named.values())
    for k, v in named.items():
        mix[k] = mix.get(k, 0.0) + 0.75 * v / tot_n
    looks = [k for k, v in mix.items() if v > 0]
    p = np.array([mix[k] for k in looks])
    return looks, list(p / p.sum())


def tree_mix(notes: str, flavour: dict) -> tuple[dict, float, float]:
    """Species shares, size factor and spacing factor for the trees a film row puts at the roadside.
    Species the note names take 70 % between them, the stretch's mix (config/scenery_style.yaml `trees`) the rest;
    "conifers" spreads over spruce, Douglas fir and pine. Size: 1.25 where the note says large, mature, tall or a
    tunnel; 0.75 where it says small, young or scrubby. Spacing: 1.7 for scattered or the odd tree, 0.8 for dense, a
    line, an avenue. SEEN: the words; ESTIMATED: the numbers."""
    low = (notes or "").lower()
    base = dict(flavour.get("trees") or {"sycamore": 4, "ash": 4, "beech": 2, "oak": 1})
    base = {k: v for k, v in base.items() if k not in ("leylandii", "cordyline")} or {"sycamore": 1}   # garden trees are not hedgerow trees
    named = {}
    for pat, sp in _TREE_WORDS:
        if re.search(pat, low):
            if sp == "spruce" and not re.search(r"spruce", low):
                named.update({"spruce": 0.5, "douglas_fir": 0.3, "pine": 0.2})
            else:
                named[sp] = 1.0
    if "copper_beech" in named:
        named["beech"] = 0.3
    tb = sum(base.values())
    mix = {k: (0.3 if named else 1.0) * v / tb for k, v in base.items()}
    tn = sum(named.values())
    for k, v in named.items():
        mix[k] = mix.get(k, 0.0) + 0.7 * v / tn
    size = 1.25 if _BIG_TREES.search(low) and not _SMALL_TREES.search(low) else 0.75 if _SMALL_TREES.search(low) and not _BIG_TREES.search(low) else 1.0
    gap = 1.7 if _SPARSE.search(low) and not _DENSE.search(low) else 0.8 if _DENSE.search(low) and not _SPARSE.search(low) else 1.0
    return mix, size, gap


def pick(rng, mix: dict) -> str:
    keys = list(mix)
    p = np.array([mix[k] for k in keys], float)
    return str(keys[int(rng.choice(len(keys), p=p / p.sum()))])


def is_conifer(species: str) -> bool:
    return species in _CONIFER


# ---- shape: smooth random wander along an edge (no repeating wave, as the sine sums before had)
def wander(s, rng, scale_m, amp=1.0):
    """Value noise along distance s (metres): random knots every scale_m (jittered), eased between; about -amp..amp."""
    s = np.asarray(s, float)
    n = int(max(s[-1] - s[0], 0.0) / scale_m) + 3
    knots = s[0] + (np.arange(n) - 0.5 + rng.uniform(-0.3, 0.3, n)) * scale_m
    vals = rng.uniform(-1, 1, n)
    i = np.clip(np.searchsorted(knots, s) - 1, 0, n - 2)
    t = np.clip((s - knots[i]) / np.maximum(knots[i + 1] - knots[i], 1e-6), 0, 1)
    t = t * t * (3 - 2 * t)
    return amp * (vals[i] * (1 - t) + vals[i + 1] * t)


def events(s, rng, every_m, width_m, depth):
    """Now-and-then dips (depth < 0) or bursts (depth > 0) along an edge: one every `every_m` (min, max), each a smooth
    bump `width_m` (min, max) wide and up to `depth` deep. Returns the sum, 0 away from them."""
    s = np.asarray(s, float)
    out = np.zeros(len(s))
    at = s[0] + rng.uniform(0, every_m[1])
    while at < s[-1]:
        w = rng.uniform(*width_m)
        d = depth * rng.uniform(0.45, 1.0)
        x = np.clip(np.abs(s - at) / (w / 2), 0, 1)
        out += d * (1 - x * x * (3 - 2 * x))
        at += rng.uniform(*every_m)
    return out
