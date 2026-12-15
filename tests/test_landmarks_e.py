"""Landmark pass E (15 Dec 2026, docs/landmarks/): switches as lists, look swaps, per-fix switches, per-item switches
inside model_opts, the timber deck kept out of the bld_timber family, and every new switch present in course.yaml."""
import sys
from pathlib import Path
from types import SimpleNamespace

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import landmark_pubs  # noqa: E402
import landmarks  # noqa: E402
import styles  # noqa: E402
from scenery import fix_on  # noqa: E402

PASS_E = ["hairpin_edge_film", "greeba_terrace", "guthrie_seat", "cnm_house_to_road", "tile_dark_brown",
          "kates_buff_pots", "ps_swan_wall", "ps_hall_no_wall", "railway_deck", "ballacraine_details"]


def _sc(**c):
    return SimpleNamespace(c=c)


def test_pass_e_switches_default_on():
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    for k in PASS_E:
        assert sc.get(k) is True, k


def test_switch_list_needs_every_key():
    sc = _sc(a=True, b=False)
    assert landmarks.switched_on(sc, {"switch": ["a"]})
    assert not landmarks.switched_on(sc, {"switch": ["a", "b"]})
    assert landmarks.switched_on(sc, {"switch": ["a", "!b"]})
    assert landmarks.switched_on(sc, {"switch": ["missing"]})          # absent keys default on


def test_swap_looks_only_while_on():
    it = {"looks_when": {"switch": "tile_dark_brown", "swap": {"tile_brown": "tile_dark_brown"}},
          "style": {"roof": "tile_brown", "wall": "render_white"}, "model_opts": {"x": ["tile_brown"]}}
    landmarks.swap_looks(_sc(tile_dark_brown=False), it)
    assert it["style"]["roof"] == "tile_brown"
    landmarks.swap_looks(_sc(tile_dark_brown=True), it)
    assert it["style"]["roof"] == "tile_dark_brown" and it["style"]["wall"] == "render_white"
    assert it["model_opts"]["x"] == ["tile_dark_brown"]


def test_fix_on():
    assert fix_on({}, {})
    assert not fix_on({}, {"enabled": False})
    assert not fix_on({"k": False}, {"switch": "k"})
    assert fix_on({"k": True}, {"switch": "k"})


def test_switched_filters_list_items():
    o = {"blocks": [{"rect": 1, "switch": "x"}, {"rect": 2, "switch": "!x"}, {"rect": 3}],
         "front_boxes": [{"at": 0.5, "switch": "x"}]}
    on = landmark_pubs.switched(_sc(x=True), o)
    off = landmark_pubs.switched(_sc(x=False), o)
    assert [b["rect"] for b in on["blocks"]] == [1, 3] and len(on["front_boxes"]) == 1
    assert [b["rect"] for b in off["blocks"]] == [2, 3] and off["front_boxes"] == []


def test_timber_deck_does_not_brighten_timber_family():
    # as bld_timber's brightest look the deck raised FAMILY_RGB and darkened every timber_dark face on the lap
    assert styles.LOOK_FAMILY.get("timber_deck") != "bld_timber"
    assert styles.family_of("timber_dark")[1] == (1.0, 1.0, 1.0)


def test_family_only_looks_stay_under_family_atlas_max():
    atlas = {n: rgb for cells in styles.ATLAS.values() for n, rgb in cells}
    for fam, looks in styles.FAMILY.items():
        in_atlas = [atlas[l] for l in looks if l in atlas]
        if not in_atlas:
            continue
        top = [max(rgb[k] for rgb in in_atlas) for k in range(3)]
        for l in looks:
            if l in styles.FAMILY_ONLY:
                assert all(styles.FAMILY_ONLY[l][k] <= top[k] + 1e-9 for k in range(3)), (fam, l)


def test_swap_looks_top_level_look_and_creg_cream():
    """review-v0.32.0 finding 3: a cabin's own `look` swaps too (the Creg race box); the Creg's cream stays a
    family-only look under its family's brightest channel."""
    it = {"looks_when": {"switch": "creg_cream", "swap": {"pebbledash_buff": "pebbledash_tan"}}, "look": "pebbledash_buff"}
    landmarks.swap_looks(_sc(creg_cream=False), it)
    assert it["look"] == "pebbledash_buff"
    landmarks.swap_looks(_sc(creg_cream=True), it)
    assert it["look"] == "pebbledash_tan"
    assert "render_creg_cream" in styles.FAMILY_ONLY and "pebbledash_tan" in styles.FAMILY_ONLY
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert sc.get("creg_cream") is True and sc.get("braddan_bridge_wall_end") is True
