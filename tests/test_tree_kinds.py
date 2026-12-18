"""Tree kinds (T-015, 17 Dec 2026): the films' tree kinds by run and side, their forms, and tree form v3's drawings."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import leafart  # noqa: E402
import tree_kinds  # noqa: E402
import trees  # noqa: E402

CSV = ROOT / "data/tree_kinds.csv"
HEADER = ["station_from_m", "station_to_m", "side", "kind", "species", "ivy", "undergrowth", "crown_from_m", "height_m",
          "distance", "confidence", "film", "t_s", "seen"]
CFG = {"reach_m": 35, "none_clear_m": 8, "named_share": 0.6, "back_from_m": 30, "back_cards": True}
SPECIES = ("oak", "ash", "sycamore", "beech", "spruce", "douglas_fir", "pine", "hawthorn", "larch", "elder", "willow", "rowan",
           "copper_beech", "leylandii")


def _rows():
    return list(csv.DictReader(CSV.open(encoding="utf-8")))


def test_csv_is_well_formed_and_seen():
    with CSV.open(encoding="utf-8") as f:
        assert next(csv.reader(f)) == HEADER
    rows = _rows()
    assert len(rows) > 900
    for r in rows:
        assert r["kind"] in tree_kinds.KINDS, r
        assert r["side"] in ("L", "R"), r
        assert int(r["station_from_m"]) < int(r["station_to_m"]), r
        assert r["confidence"] in ("high", "med", "low"), r
        assert r["film"].startswith("video_"), r           # every row is read from a film (SEEN)
        assert r["ivy"] in ("yes", "no", "unknown") and r["undergrowth"] in ("yes", "no", "unknown"), r


def test_csv_covers_both_sides_of_the_lap():
    rows = _rows()
    for side in ("L", "R"):
        runs = sorted((int(r["station_from_m"]), int(r["station_to_m"])) for r in rows if r["side"] == side)
        end, worst = 0, 0
        for a, b in runs:
            worst = max(worst, a - end)
            end = max(end, b)
        assert end > 60500, (side, end)
        assert worst <= 150, (side, worst)


def test_lookup_prefers_the_shortest_covering_run():
    tk = tree_kinds.TreeKinds([
        {"station_from_m": "0", "station_to_m": "500", "side": "L", "kind": "wood_full"},
        {"station_from_m": "200", "station_to_m": "260", "side": "L", "kind": "tunnel"},
        {"station_from_m": "0", "station_to_m": "500", "side": "R", "kind": "none"},
        {"station_from_m": "0", "station_to_m": "500", "side": "R", "kind": "not_a_kind"},
    ])
    assert tk.at(100, "L")["kind"] == "wood_full"
    assert tk.at(230, "L")["kind"] == "tunnel"
    assert tk.at(505, "L")["kind"] == "wood_full"       # within tol of the run's end
    assert tk.at(600, "L") is None
    assert tk.at(100, "R")["kind"] == "none"


def test_forms():
    rng = np.random.default_rng(3)
    wood = {"kind": "wood_full", "species": "broadleaf", "ivy": "yes", "confidence": "high"}
    f = tree_kinds.form(wood, rng, "spruce", 5.0, CFG, species_ok=SPECIES)
    assert f["basis"] == "film" and f["low"] and f["full"]
    assert f["species"] not in tree_kinds.CONES                       # no conifer in a broadleaf run
    assert 0.6 <= f["crown_from"] <= 1.6 and f["ivy"] == tree_kinds.IVY_YES and f["bark"] < 0.7
    con = {"kind": "conifer", "species": "conifer", "ivy": "no", "confidence": "med"}
    assert tree_kinds.form(con, rng, "sycamore", 5.0, CFG, species_ok=SPECIES)["species"] in tree_kinds.CONES
    none = {"kind": "none", "confidence": "high"}
    assert tree_kinds.form(none, rng, "ash", 4.0, CFG)["drop"]
    assert not tree_kinds.form(none, rng, "ash", 20.0, CFG)["drop"]   # beyond none_clear_m: a tree the film saw past
    assert not tree_kinds.form(dict(none, confidence="low"), rng, "ash", 4.0, CFG)["drop"]
    named = {"kind": "hedgerow", "species": "ash;sycamore", "ivy": "unknown", "confidence": "med"}
    got = {tree_kinds.form(named, np.random.default_rng(i), "oak", 3.0, CFG, species_ok=SPECIES)["species"] for i in range(40)}
    assert {"ash", "sycamore"} <= got
    # beyond reach: the rule; in the woods behind, the cheaper two-card crown
    r = tree_kinds.form(wood, rng, "beech", 50.0, CFG, woodland=True, species_ok=SPECIES)
    assert r["basis"] == "rule" and r["kind"] == "rule_wood" and r["back"]
    r = tree_kinds.form(None, rng, "beech", 12.0, CFG, woodland=False, species_ok=SPECIES)
    assert r["kind"] == "rule_open" and not r["back"] and r["crown_from"] is None


def test_config_switch_on_with_comment():
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    c = yaml.safe_load(text)["scenery"]["tree_kinds"]
    assert c["enabled"] is True and c["data"] == "data/tree_kinds.csv"
    assert "enabled: false = every tree as 0.36.0" in text
    s = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))["settings"]
    assert s["tree_form_v3"] is True


def _crown(name, variant, v3, n=128, open_=False):
    old = leafart.FORM_V3[0], leafart.OPEN[0]
    leafart.FORM_V3[0] = v3
    leafart.OPEN[0] = open_                         # T-074 crown_open: off here, the v3 drawings as T-015 made them
    try:
        return trees.crown_texture(name, np.random.default_rng(5), n=n, variant=variant)
    finally:
        leafart.FORM_V3[0], leafart.OPEN[0] = old


def test_v3_second_drawing_has_leaves_to_the_foot():
    for name in ("oak", "sycamore", "beech"):
        _, cov_v2 = _crown(name, 1, False)
        _, cov_v3 = _crown(name, 1, True)
        n = cov_v3.shape[0]
        foot_v2 = float((cov_v2[int(n * 0.85):] > 0.5).mean())
        foot_v3 = float((cov_v3[int(n * 0.85):] > 0.5).mean())
        assert foot_v3 > 0.25 and foot_v3 > 2 * foot_v2 + 0.05, (name, foot_v2, foot_v3)


def test_v3_crowns_are_fuller():
    for name in ("sycamore", "oak"):
        _, a = _crown(name, 0, False)
        _, b = _crown(name, 0, True)
        assert (b > 0.5).mean() > (a > 0.5).mean(), name


def test_low_fork_and_drawing_choice():
    old = leafart.FORM_V3[0]
    leafart.FORM_V3[0] = True
    try:
        assert trees.fork_share("oak", low=True) < 0.15 < trees.fork_share("oak")
        assert trees.fork_share("alder", low=True) == trees.fork_share("alder")   # no second drawing: as before
    finally:
        leafart.FORM_V3[0] = old

    class M:
        def __init__(self):
            self.uv = []

        def face(self, pts, normal=None, uv=None, tint=None, vn=None):
            self.uv.append(uv)
    P = lambda e, n, z: np.array([e, n, z])  # noqa: E731
    far = M()
    trees.crown_cards(far, None, P, np.random.default_rng(2), "oak", 0, 0, 0, 10, 4, 1, 10, drawing=1)
    u0, v0, u1, v1 = trees.crown_rect("oak", 1)
    assert all(min(u for u, _ in uv) >= min(u0, u1) - 1e-9 and max(u for u, _ in uv) <= max(u0, u1) + 1e-9 for uv in far.uv)


def test_strong_species_only_where_named():
    """A copper beech (or other species that stands out) is drawn near the road only where the run names it; a
    "broadleaf;copper beech" run keeps mostly the placer's trees (coordinator review 17 Dec 2026, Union Mills)."""
    rng = np.random.default_rng(5)
    plain = {"kind": "garden", "species": "", "ivy": "no", "confidence": "high"}
    got = {tree_kinds.form(plain, rng, "copper_beech", 5.0, CFG, species_ok=SPECIES)["species"] for _ in range(50)}
    assert "copper_beech" not in got
    mixed = {"kind": "wood_full", "species": "broadleaf;copper beech", "ivy": "yes", "confidence": "med"}
    n = sum(tree_kinds.form(mixed, rng, "sycamore", 5.0, CFG, species_ok=SPECIES)["species"] == "copper_beech"
            for _ in range(400))
    assert n < 400 * 0.4


def test_conifer_run_front_row_broadleaf():
    """A conifer run with its conifers at the back, or naming broadleaf, has broadleaf in front (Glen Helen 13,757 R)."""
    rng = np.random.default_rng(6)
    row = {"kind": "conifer", "species": "conifer;broadleaf", "ivy": "no", "confidence": "med", "distance": "back"}
    f = tree_kinds.form(row, rng, "spruce", 5.0, CFG, species_ok=SPECIES)
    assert f["kind"] == "wood_full" and f["species"] not in tree_kinds.CONES
    f = tree_kinds.form(row, rng, "sycamore", 25.0, CFG, species_ok=SPECIES)
    assert f["kind"] == "conifer" and f["species"] == "sycamore"          # behind: the placer's own tree, not a conifer
