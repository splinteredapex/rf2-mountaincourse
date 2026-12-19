"""T-094: the buildings left over from the 0.40.0 review (points 5, 12, 21): Ramsey Grammar School's long range and
corner, the Black Dub's sheeted building and the stand before it, the Crosby's side-road corners. Each is on behind
its own scenery switch, and the switch off gives 0.40.1."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

KEYS = ("ramsey_school_r3", "black_dub_sheeted", "crosby_corner_r3")


def _landmarks():
    return yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]


def _scenery():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def _sw(item):
    s = item.get("switch")
    return s if isinstance(s, list) else ([s] if s else [])


def test_switches_are_on_and_say_what_false_restores():
    c = _scenery()
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    for key in KEYS:
        assert c[key] is True
        note = text[text.index(f"# {key} (T-094"):text.index(f"  {key}: true")]
        assert "false = 0.40.1" in note


def test_each_replaced_entry_keeps_its_0401_twin():
    lm = _landmarks()
    for key, names in (("ramsey_school_r3", ["Ramsey Grammar School, the long range"]),
                       ("black_dub_sheeted", ["The Black Dub, sheeted building", "Glen Helen approach spectator"]),
                       ("crosby_corner_r3", ["The Crosby, garden palisade from the corner"])):
        for nm in names:
            on = [l for l in lm if l["name"].startswith(nm) and key in _sw(l)]
            off = [l for l in lm if l["name"].startswith(nm) and "!" + key in _sw(l)]
            assert len(on) == 1 and len(off) == 1, nm


def test_school_range_is_muted_and_low_and_the_hall_has_dark_gate_piers():
    import styles
    lm = _landmarks()
    rng = next(l for l in lm if l["name"].startswith("Ramsey Grammar School, the long range") and "ramsey_school_r3" in _sw(l))
    b = rng["model_opts"]["blocks"]
    assert all(x["look"] == "brick_school" and x["roof"]["look"] == "tile_mauve" for x in b)
    assert "grid" not in b[1].get("faces", {}).get("front", {})      # no upper windows seen from the road (2139.8 s)
    assert b[1]["eave"] - b[1]["z0"] < 2.5                          # the upper floor low behind the pent roof
    assert b[0]["faces"]["front"]["panels"][0]["look"] == "render_pale_cream"
    hall = next(l for l in lm if "old hall" in l["name"])
    piers = [x for x in hall["model_opts"]["boxes"] if x["look"] == "brick_school_dark"]
    assert len(piers) == 2 and all(x["switch"] == "ramsey_school_r3" for x in hall["model_opts"]["boxes"])
    # the new looks sit under their family's brightest look: no other face on the lap changes colour
    for look, fam in (("brick_school", "bld_brick_buff"), ("brick_school_dark", "bld_brick_buff"), ("tile_mauve", "bld_tile")):
        assert styles.LOOK_FAMILY[look] == fam
        assert all(styles._LOOK_RGB[look][k] <= styles.FAMILY_RGB[fam][k] for k in range(3))
    assert styles.FAMILY_RGB["bld_brick_buff"] == styles._LOOK_RGB["brick_buff"]
    fixes = [f for f in _scenery()["survey_edge_fixes"] if f.get("switch") == "ramsey_school_r3"]
    assert {f["value"] for f in fixes} == {"stone_wall", "hedge"} and all(f["side"] == "R" for f in fixes)


def test_black_dub_sheeted_building_and_low_terrace():
    lm = _landmarks()
    sh = next(l for l in lm if l["name"].startswith("The Black Dub, sheeted building") and "black_dub_sheeted" in _sw(l))
    assert "black_dub_house" in _sw(sh) and sh["model"] == "blocks"
    assert sh["model_opts"]["blocks"][0]["look"] == "cladding_grey"
    assert sh["model_opts"]["blocks"][0]["faces"]["start"]["signs"][0]["image"] == "black_dub_name"   # no new texture
    st = next(l for l in lm if l["name"].startswith("Glen Helen approach spectator") and "black_dub_sheeted" in _sw(l))
    assert st["type"] == "stand" and st["rows"] <= 2 and st["back_h"] <= 1.2 and st["roof"] == "none"
    assert st["station_ref"] + st["length_m"] / 2 < 14527            # ends before the house's forecourt


def test_stand_back_height_defaults_to_the_old_one():
    import inspect
    import landmark_models as M
    src = inspect.getsource(M.stand)
    assert 'it.get("back_h", 2.6)' in src


def test_crosby_corner():
    c = _scenery()
    d = [x for x in c["junction_return_drops"] if x.get("switch") == "crosby_corner_r3"]
    assert len(d) == 1 and d[0]["side"] == "R" and d[0]["from_m"] < 7660 < 7672 < d[0]["to_m"]
    pal = next(l for l in _landmarks() if l["name"].startswith("The Crosby, garden palisade from the corner")
               and "crosby_corner_r3" in _sw(l))
    assert pal["station_ref"][0] >= 7674                             # off the side road's tarmac (0.40.0: 7,665)


def test_junction_return_drop_matches_side_and_switch():
    from scenery import fix_on
    c = {"crosby_corner_r3": True, "junction_return_drops": [{"from_m": 7645, "to_m": 7685, "side": "R",
                                                              "switch": "crosby_corner_r3"}]}

    def dropped(c, st, col):                                          # the test _junction_ends makes (col 0 = left)
        return any(fix_on(c, d_) and d_.get("side", "B") in ("B", "L" if col == 0 else "R")
                   and float(d_["from_m"]) <= st <= float(d_["to_m"]) for d_ in c.get("junction_return_drops") or [])
    assert dropped(c, 7660, 1) and not dropped(c, 7660, 0) and not dropped(c, 7700, 1)
    assert not dropped({**c, "crosby_corner_r3": False}, 7660, 1)
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    assert 'd_.get("side", "B") in ("B", "L" if col == 0 else "R")' in src
