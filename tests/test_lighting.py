"""Scenery lighting pass (14 Dec, docs/lighting-test.md): scenery IBL groups, the stock slot layout, the installed-package
flip back to legacy (windows/ibl_switch.py) and the film-matched lighting switches (config/track.yaml lighting_film)."""
import json
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "windows"))
import materials_json  # noqa: E402
import textures  # noqa: E402
import rf2_files  # noqa: E402
import ibl_switch  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
PB = CFG["pbr"]
PS = PB["scenery"]
TEX = {"albedo": "a", "aospec": "b", "mr": "c", "normal": "d", "overlay": "e"}


def test_every_scenery_material_in_exactly_one_group():
    seen = {}
    for g, names in PS["group_members"].items():
        for n in names:
            assert n not in seen, f"{n} in {seen.get(n)} and {g}"
            seen[n] = g
    missing = [n for n in PS["materials"] if n not in seen]
    assert not missing, f"no group: {missing}"
    stray = [n for n in seen if n not in PS["materials"]]
    assert not stray, f"group names a material pbr.scenery.materials lacks: {stray}"


def test_default_everything_on():
    """Chris, 14 Dec night: scenery IBL on, every group, crash fix and stock layout in."""
    assert PB["enabled"] and PS["enabled"]
    assert PS["groups"] == ["all"] and PS["vcol_group"] is True and not PS.get("legacy") and not PS.get("only")
    assert PS["albedo_format"] != "bc1_srgb"     # DXGI 72: the format the game died loading (0.19.1 dump)
    assert PS["stock_slots"] is True
    mgl = PS.get("moor_ground_legacy") or {}         # T-029: the open moor's ground back on legacy (its own switch)
    held = set(mgl.get("materials") or []) if mgl.get("enabled") else set()
    assert set(textures.scenery_pbr_selection(PB)) == {k for k, v in PS["materials"].items()
                                                         if (v or {}).get("enabled", True)} - held


def test_groups_switch_selects_only_named_groups():
    ps = dict(PS, groups=["kit", "water"])
    sel = textures.scenery_pbr_selection(dict(PB, scenery=ps))
    gof = materials_json.scenery_group_of(PS)
    assert sel and {gof[k] for k in sel} == {"kit", "water"}
    assert not textures.scenery_pbr_selection(dict(PB, scenery=dict(PS, groups=[])))
    # vertex-colour groups still need vcol_group
    sel = textures.scenery_pbr_selection(dict(PB, scenery=dict(PS, groups=["ground"], vcol_group=False)))
    assert not sel


def test_stock_slot_layout():
    """Loch Drummond (read 14 Dec): STANDARD files 4-6 entries, ARMCOA = 4 maps + :5, :6; BLEND always 9, the 5 maps
    then :6, :7, :8 NONTEXTUREDMAP, :9. Placeholders are inactive, no texture, Flags null."""
    std = materials_json.standard_json("x", TEX, PS, {})
    bl = materials_json.blend_json("x", TEX, PS, {})
    assert [t["Name"] for t in std["textures"]] == ["albedoMap", "aoSpecularMap", "metalRoughMap", "normalMap", ":5", ":6"]
    assert [t["Name"] for t in bl["textures"]][5:] == [":6", ":7", ":8", ":9"]
    assert [t["StageType"] for t in bl["textures"]][5:] == ["CUBETST_BUMPMAP", "CUBETST_BUMPMAP",
                                                           "CUBETST_NONTEXTUREDMAP", "CUBETST_BUMPMAP"]
    for t in std["textures"][4:] + bl["textures"][5:]:
        assert t["inactive"] and t["Texture"] == "" and t["Flags"] is None and not t["hasDefault"]
    for t in std["textures"][:4] + bl["textures"][:5]:   # every live slot still names a file
        assert t["Texture"] and not t["inactive"]
    off = dict(PS, stock_slots=False)
    assert len(materials_json.standard_json("x", TEX, off, {})["textures"]) == 4
    assert len(materials_json.blend_json("x", TEX, off, {})["textures"]) == 5


def _venue(tmp_path):
    mats = tmp_path / "Assets" / "Materials"
    mats.mkdir(parents=True)
    (mats / "road_asphalt.json").write_text(json.dumps({"shader": "L2IBLROAD"}))
    for n, sh in (("water", "L2IBLSTANDARD"), ("air_fence", "L2IBLSTANDARD"), ("road_mouth", "L2IBLSTANDARDBLEND"),
                  ("stone_wall", "L2IBLSTANDARDBLEND")):
        (mats / f"{n}.json").write_text(json.dumps({"shader": sh}))
    return tmp_path


def test_ibl_switch_flips_groups_and_never_the_road(tmp_path):
    v = _venue(tmp_path)
    mats = v / "Assets" / "Materials"
    ibl_switch.main(["--venue", str(v), "--legacy", "junctions,water"])
    assert sorted(p.stem for p in mats.glob("*.json")) == ["air_fence", "road_asphalt", "stone_wall"]
    assert sorted(p.stem for p in (v / ibl_switch.PARK).glob("*.json")) == ["road_mouth", "water"]
    ibl_switch.main(["--venue", str(v), "--legacy", "all"])
    assert [p.stem for p in mats.glob("*.json")] == ["road_asphalt"]
    ibl_switch.main(["--venue", str(v), "--ibl", "walls"])
    assert sorted(p.stem for p in mats.glob("*.json")) == ["road_asphalt", "stone_wall"]
    ibl_switch.main(["--venue", str(v), "--ibl", "all"])
    assert len(list(mats.glob("*.json"))) == 5 and not list((v / ibl_switch.PARK).glob("*.json"))


def test_ibl_switch_groups_match_pipeline():
    assert ibl_switch.group_of() == {k: g for k, g in materials_json.scenery_group_of(PS).items() if g != "other"}


def test_lighting_film_switches():
    track = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))
    t = rf2_files.apply_lighting_film(track)
    assert t["sky"]["HazeBaseScale"] == 0.8 and t["probe"]["above_m"] == 6.0
    assert t["sky"]["AirPollution"] == track["sky"]["AirPollution"]     # untouched keys kept
    off = dict(track, lighting_film={k: dict(v, enabled=False) for k, v in track["lighting_film"].items()})
    t0 = rf2_files.apply_lighting_film(off)
    assert t0["sky"] == track["sky"] and t0["probe"] == track["probe"]


def test_vertex_colour_is_written_as_a_mode():
    """T-053 (18 Dec): the game reads VERTEXCOLOR as a mode (AlbedoMultiply, ...); "@Null" drew no vertex colour."""
    for doc in (materials_json.standard_json("x", TEX, PS, {}, vcol=True), materials_json.blend_json("x", TEX, PS, {}, vcol=True)):
        assert doc["preprocessorFlags"]["VERTEXCOLOR"] == "AlbedoMultiply"
    for doc in (materials_json.standard_json("x", TEX, PS, {}), materials_json.blend_json("x", TEX, PS, {})):
        assert doc["preprocessorFlags"]["VERTEXCOLOR"] == "@Undef"
    old = dict(PS, vertex_colour_mode="@Null")                       # the switch back to 0.36.0
    assert materials_json.standard_json("x", TEX, old, {}, vcol=True)["preprocessorFlags"]["VERTEXCOLOR"] == "@Null"
    own = materials_json.standard_json("x", TEX, PS, {"vertex_colour_mode": "AoMultiply"}, vcol=True)
    assert own["preprocessorFlags"]["VERTEXCOLOR"] == "AoMultiply"
    with pytest.raises(ValueError):
        materials_json.standard_json("x", TEX, dict(PS, vertex_colour_mode="Multiply"), {}, vcol=True)
