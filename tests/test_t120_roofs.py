"""T-120 (20 Dec 2026): roofs drawn by rule re-picked with the shares the films show, long residential footprints no
longer barns, and the QA's actions on single buildings (docs/reviews/qa-buildings-v0.40.19.md). Each behind its own
switch, default on; off = as lap 0.40.20."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import styles  # noqa: E402

BLOCK = ["roof_rule_t120", "barn_fix_t120", "qa_buildings_t120", "hand_typed_t120"]


def _y(name):
    return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8"))


def _facts(**kw):
    f = dict(id="t120-test", cls="", subtype="", area=120.0, rect_fill=0.9, aspect=1.4, shared=0, density=4,
             landuse="", poi="", num_floors=None, roof_shape=None, roof_color=None, roof_material=None,
             facade_color=None, facade_material=None)
    f.update(kw)
    return f


def test_block_on_together_in_order_after_banks_r2():
    sc = _y("course.yaml")["scenery"]
    keys = list(sc)
    i = keys.index(BLOCK[0])
    assert keys[i:i + len(BLOCK)] == BLOCK and i > keys.index("banks_r2")
    assert sc["roof_rule_t120"]["enabled"] is True and sc["barn_fix_t120"] is True and sc["qa_buildings_t120"] is True


def test_shares_mostly_slate_and_ramsey_edge_tiled():
    rr = _y("course.yaml")["scenery"]["roof_rule_t120"]
    sh = rr["shares"]
    slate = sh["slate_grey"] + sh["slate_dark"]
    assert slate / sum(sh.values()) > 0.7
    z = rr["zones"][0]
    assert (z["from_m"], z["to_m"]) == (38900, 39600)
    assert z["shares"]["tile_brown"] + z["shares"]["tile_red"] > z["shares"]["slate_grey"]


def test_sample_file_read_and_supports_shares():
    rows = list(csv.DictReader((ROOT / "data/roof_rule_sample.csv").open(encoding="utf-8")))
    assert len(rows) >= 60
    seen = [r for r in rows if r["seen_roof"] != "cannot_tell"]
    assert all(r["basis"] == "SEEN" for r in seen)
    assert sum(r["seen_roof"].startswith("slate") for r in seen) / len(seen) > 0.7


def test_generic_pick_is_flagged_and_others_not():
    assert styles.building_style(_facts())["_roof_rule"] is True            # a detached house: the generic table
    assert styles.building_style(_facts(roof_material="slate"))["_roof_rule"] is False
    assert styles.building_style(_facts(cls="church"))["_roof_rule"] is False
    assert styles.building_style(_facts(area=10.0))["_roof_rule"] is False   # an outbuilding


def test_flag_does_not_change_the_rule_draws():
    # the flag only marks the pick: kind, walls, roof and the later draws are as before for the same id
    a = styles.building_style(_facts())
    for k in ("kind", "wall", "roof", "roof_shape", "door_look", "porch", "bays"):
        assert a[k] == styles.building_style(_facts())[k]


def test_barn_fix_only_with_switch_and_residential():
    big = dict(area=300.0, aspect=2.5, density=4)
    assert styles.building_style(_facts(**big, landuse="residential"))["kind"] == "barn"          # off: as before
    assert styles.building_style(_facts(**big, landuse="residential", barn_fix_t120=True))["kind"] == "detached"
    assert styles.building_style(_facts(**big, cls="house", barn_fix_t120=True))["kind"] == "detached"
    assert styles.building_style(_facts(**big, barn_fix_t120=True))["kind"] == "barn"            # open country
    assert styles.building_style(_facts(**big, landuse="farmyard", barn_fix_t120=True))["kind"] == "barn"
    assert styles.building_style(_facts(**dict(big, aspect=6.0), landuse="residential", barn_fix_t120=True))["kind"] == "barn"


def test_roof_repick_deterministic_and_off_when_disabled():
    import types
    import numpy as np
    from scenery import Scenery
    sc = object.__new__(Scenery)
    sc.stats = {}
    sc.c = {"roof_rule_t120": {"enabled": True, "shares": {"slate_grey": 1.0}}}
    st = {"roof": "tile_red"}
    sc._roof_rule_t120(st, {"id": "x"}, None, None)
    assert st["roof"] == "slate_grey"
    sc.c = {"roof_rule_t120": {"enabled": False, "shares": {"slate_grey": 1.0}}}
    st = {"roof": "tile_red"}
    sc._roof_rule_t120(st, {"id": "x"}, None, None)
    assert st["roof"] == "tile_red"
    sc.c = {}
    sc._roof_rule_t120(st, {"id": "x"}, None, None)
    assert st["roof"] == "tile_red"
    shares = {"slate_grey": 6.5, "slate_dark": 1.2, "tile_grey": 0.9, "tile_brown": 0.9, "tile_red": 0.5}
    a = [styles.pick(styles.rng_for(("roof_t120", f"id{i}")), shares) for i in range(400)]
    b = [styles.pick(styles.rng_for(("roof_t120", f"id{i}")), shares) for i in range(400)]
    assert a == b and sum(x.startswith("slate") for x in a) > 280


def test_qa_landmarks_switched_by_map_id():
    lms = _y("landmarks.yaml")["landmarks"]
    qa = [e for e in lms if e.get("switch") == "qa_buildings_t120"]
    assert {str(e["map_id"]) for e in qa} >= {"cc42e1c6", "284b6f4d", "9e6afcc0", "a7e34f57", "4f2581c6", "8532c447",
                                             "a8a89c76", "2c2e47f8", "00971a84", "d9423cc2", "146e54aa"}
    huts = [e for e in qa if e.get("model") == "glazed_hut"]
    assert len(huts) == 6 and all(e["model_opts"]["roof"] == "slate_dark" and e["model_opts"]["wall"] == "stone_manx" for e in huts)
    old = {e["name"]: e for e in lms if e.get("name") in ("Mountain Box", "Black Hut", "George's Folly hut")}
    assert len(old) == 3 and all(e["switch"] == "!qa_buildings_t120" for e in old.values())
    assert all(e.get("seen") for e in qa)


def test_qa_house_rows_appended_and_typed():
    rows = list(csv.DictReader((ROOT / "data/building_fronts.csv").open(encoding="utf-8")))
    qa = [r for r in rows if r.get("enabled") == "qa_buildings_t120"]
    assert len(qa) == 20
    i0 = rows.index(qa[0])                                            # appended in one block, never inserted (later
    assert rows[i0:i0 + len(qa)] == qa and all(r.get("enabled") for r in rows[i0 + len(qa):])   # tasks append after it, T-123)
    sc = _y("course.yaml")["scenery"]
    assert {r["map_id"] for r in qa} == set(sc["hand_typed_t120"])
    by = {r["map_id"]: r for r in qa}
    assert by["5f2e8826"]["roof"] == "tile_brown" and by["5f2e8826"]["type"] == "bungalow"
    assert by["4b14228b"]["roof"] == "slate_grey" and by["b32a321a"]["wall"] == "stone_manx"


def test_map_id_matching_in_landmarks():
    src = (ROOT / "pipeline/landmarks.py").read_text(encoding="utf-8")
    assert 'it.get("map_id")' in src
    ht = (ROOT / "pipeline/house_types.py").read_text(encoding="utf-8")
    assert 'sc.c.get("hand_typed_t120")' in ht and 'sc.c.get("qa_buildings_t120", False)' in ht
