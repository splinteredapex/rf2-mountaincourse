"""Landmark pass G (15 Dec 2026, docs/landmarks/): palette weights that cannot be drawn are reported (Bedstead's
tile_dark_brown used to vanish), looks_when swaps, list switches, the Signpost bungalow range, the lowland earth data,
and every new switch present in course.yaml and on."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import house_types  # noqa: E402

PASS_G = ["house_family_looks", "bedstead_dark_tile", "bedstead_chalets", "may_hill_greige", "km_bank_edge",
          "ballaugh_right_parapet_clear", "ballaugh_triangle", "sulby_bridge_v2", "bray_churches",
          "signpost_bungalows"]


def _course():
    return yaml.safe_load(open(ROOT / "config" / "course.yaml", encoding="utf-8"))


def test_switches_present_and_on():
    sc = _course()["scenery"]
    for k in PASS_G:
        assert sc.get(k) is True, k
    assert sc["lowland_scars"]["enabled"] is True


def test_pick_family_look_only_when_allowed(capsys):
    rng = np.random.default_rng(1)
    w = {"tile_dark_brown": 1.0}
    assert house_types._pick(rng, w, family_ok=True) == "tile_dark_brown"
    house_types._WARNED.discard("tile_dark_brown")
    assert house_types._pick(rng, w, family_ok=False, fallback="tile_brown") == "tile_brown"
    assert "tile_dark_brown" in capsys.readouterr().out


def test_pick_warns_on_unknown_look(capsys):
    house_types._WARNED.discard("no_such_look")
    rng = np.random.default_rng(2)
    assert house_types._pick(rng, {"no_such_look": 1.0, "tile_brown": 1.0}) == "tile_brown"
    assert "no_such_look" in capsys.readouterr().out


def test_swap_when_and_list_switch():
    o = {"roofs": {"tile_brown": 2.0, "tile_grey": 1.0}, "roof": "tile_brown",
         "looks_when": {"switch": "s1", "swap": {"tile_brown": "tile_dark_brown"}}}
    on = house_types._swap_when({"_sw": {"s1": True}}, o)
    assert on["roofs"] == {"tile_dark_brown": 2.0, "tile_grey": 1.0} and on["roof"] == "tile_dark_brown"
    assert house_types._swap_when({"_sw": {"s1": False}}, o) is o
    assert house_types._sw_on({"a": True, "b": False}, {"switch": ["a", "b"]}) is False
    assert house_types._sw_on({"a": True, "b": True}, {"switch": ["a", "b"]}) is True


def test_signpost_range_follows_switch():
    c = _course()
    ht = c["scenery"]["house_types"]
    sw = dict(c["scenery"])
    z = house_types.zone_1930s(ht, (58870, "L"), sw)
    assert z is not None and z.get("as_bungalow") is True
    sw["signpost_bungalows"] = False
    z = house_types.zone_1930s(ht, (58870, "L"), sw)
    assert z is None or not z.get("as_bungalow")


def test_lowland_scars_rows():
    rows = list(csv.DictReader(open(ROOT / "data" / "lowland_scars.csv", encoding="utf-8")))
    assert rows
    for r in rows:
        assert float(r["from_m"]) < float(r["to_m"]) and r["side"] in ("L", "R")
        assert r["band"] in ("foot", "face") and 0 < float(r["share"]) <= 1
        assert r["basis"] and r["source"]
