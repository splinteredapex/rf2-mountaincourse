"""T-115 round 2: the walls and the trims (config/materials.yaml texture_budget items photo_walls_weather, photo_trims;
pipeline/bldphoto.py walls_cfg / weather / wall_albedo / trims_cfg / trim_cells; docs/photo-textures.md "Buildings, round 2").
Switched on, shipped on; off = the 0.40.18 maps and JSONs exactly; sources CC0 and credited; no road material touched."""
import copy
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import bldphoto  # noqa: E402
import materials_json  # noqa: E402
import styles  # noqa: E402
import texbudget  # noqa: E402
import textures  # noqa: E402

RAW = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
NAMES = ("photo_walls_weather", "photo_trims")
ITEMS = {k: RAW["texture_budget"]["items"][k] for k in NAMES}
WEATHERING = ROOT / "assets/cc0/weathering"
W = np.array([0.2126, 0.7152, 0.0722])


def _applied(off=()):
    cfg = copy.deepcopy(RAW)
    for k in off:
        cfg["texture_budget"]["items"][k] = {**cfg["texture_budget"]["items"][k], "on": False}
    return texbudget.apply_white(texbudget.apply(cfg))


def _without():
    cfg = copy.deepcopy(RAW)
    for k in NAMES:
        del cfg["texture_budget"]["items"][k]
    return texbudget.apply_white(texbudget.apply(cfg))


def _small(C, **k):
    """The walls config at a test size (the build draws 4096 px)."""
    return {**C, "px": 256, **k}


def test_items_exist_ship_on_and_sit_after_round_one():
    keys = list(RAW["texture_budget"]["items"])
    assert keys.index("photo_walls_weather") == keys.index("photo_roofs") + 1
    assert keys.index("photo_trims") == keys.index("photo_roofs") + 2
    for k, e in ITEMS.items():
        assert texbudget.item_on(e), k


def test_switches_off_restore_the_base_exactly():
    base, off = _without(), _applied(off=NAMES)
    off.pop("texture_budget"), base.pop("texture_budget")
    assert off == base
    assert "walls" not in base["cc0"]["bld_photo"] and "trims" not in base["cc0"]["bld_photo"]
    for k in NAMES:
        one = _applied(off=[k])
        one.pop("texture_budget")
        assert one != base, k


def test_hooks_return_none_when_off(monkeypatch):
    off = _applied(off=NAMES)
    monkeypatch.setattr(texbudget, "load", lambda: copy.deepcopy(off))
    assert bldphoto.walls_cfg() is None and bldphoto.trims_cfg() is None
    on = _applied()
    monkeypatch.setattr(texbudget, "load", lambda: copy.deepcopy(on))
    assert bldphoto.walls_cfg()["materials"] == ["bld_render"]
    assert bldphoto.trims_cfg() is not None


def test_off_json_is_the_old_json():
    """albedo_uv None (the switch off) writes exactly the JSON of the code before it: albedo on the grain's UV_B."""
    tex = {"albedo": "smc_x_Alb", "aospec": "a", "mr": "m", "normal": "n"}
    P = RAW["pbr"]["scenery"]
    a = materials_json.standard_json("bld_render", tex, P, {"standard": True}, uv="UV_B", vcol=True)
    b = materials_json.standard_json("bld_render", tex, P, {"standard": True}, uv="UV_B", vcol=True, albedo_uv=None)
    assert a == b and a["preprocessorFlags"]["ALBEDOUV"] == "UV_B"
    c = materials_json.standard_json("bld_render", tex, P, {"standard": True}, uv="UV_B", vcol=True, albedo_uv="UV_A")
    assert c["preprocessorFlags"]["ALBEDOUV"] == "UV_A"
    assert {k: v for k, v in c["preprocessorFlags"].items() if k != "ALBEDOUV"} == \
           {k: v for k, v in a["preprocessorFlags"].items() if k != "ALBEDOUV"}       # normal, AO, roughness stay on UV_B


def test_the_hook_reads_the_switch_only_for_a_standard_material():
    src = (ROOT / "pipeline/textures.py").read_text(encoding="utf-8")
    assert "bldphoto.walls_cfg() if pbr_scen[name].get(\"standard\") else None" in src
    assert RAW["pbr"]["scenery"]["materials"]["bld_render"].get("standard") is True


def test_weather_mean_one_deterministic_and_bounded():
    C = _small(_applied()["cc0"]["bld_photo"]["walls"])
    a = bldphoto.weather(C, 256, 32.0, key="bld_render")
    b = bldphoto.weather(C, 256, 32.0, key="bld_render")
    assert np.array_equal(a, b)
    assert abs(float((a.reshape(-1, 3) @ W).mean()) - 1) < 1e-3
    assert 0.5 < a.min() and a.max() < 1.4
    assert float((a.reshape(-1, 3) @ W).std()) > 0.01                   # it does vary
    blue_dark = (1 - a[..., 2]).mean() >= (1 - a[..., 0]).mean() - 1e-6
    assert blue_dark                                                     # warm stains, not blue ones


def test_wall_albedo_keeps_the_paint():
    C = _small(_applied()["cc0"]["bld_photo"]["walls"])
    rng = np.random.default_rng(1)
    col = np.clip(0.9 + 0.03 * rng.standard_normal((64, 64, 3)), 0, 1) * np.array([1.0, 0.97, 0.9])
    out = bldphoto.wall_albedo(C, "bld_render", col, 4.0, 32.0)
    assert out.shape == (256, 256, 3)
    assert np.allclose(out.reshape(-1, 3).mean(0), col.reshape(-1, 3).mean(0), atol=0.02)
    with pytest.raises(AssertionError):
        bldphoto.wall_albedo(C, "bld_render", col, 3.0, 32.0)          # the grain must divide the macro tile


def _atlases(tmp, cfg, monkeypatch):
    monkeypatch.setattr(texbudget, "load", lambda: copy.deepcopy(cfg))
    styles.write_atlases(tmp)
    return {n: (tmp / f"{n}.tga").read_bytes() for n in styles.ATLAS}


def test_trims_off_byte_identical_and_on_keeps_each_colour(tmp_path, monkeypatch):
    off = _atlases(tmp_path / "off", _applied(off=NAMES), monkeypatch)
    monkeypatch.setattr(bldphoto, "trim_cells", lambda *a, **k: (_ for _ in ()).throw(AssertionError("called")))
    flat = _atlases(tmp_path / "flat", _applied(off=NAMES), monkeypatch)
    assert off == flat                                                   # off: the hook does nothing
    monkeypatch.undo()
    on = _atlases(tmp_path / "on", _applied(), monkeypatch)
    assert on["bld_roof"] == off["bld_roof"] and on["veg_leaf"] == off["veg_leaf"]
    assert on["bld_wall"] != off["bld_wall"]
    from PIL import Image
    a = np.asarray(Image.open(tmp_path / "on/bld_wall.png").convert("RGB"), float)
    b = np.asarray(Image.open(tmp_path / "off/bld_wall.png").convert("RGB"), float)
    g, px = styles.GRID, styles.CELL_PX
    for i, (n, _) in enumerate(styles.ATLAS["bld_wall"]):
        r, c = divmod(i, g)
        ca, cb = a[r * px:(r + 1) * px, c * px:(c + 1) * px], b[r * px:(r + 1) * px, c * px:(c + 1) * px]
        if n.startswith(("lamp_", "lens_", "window", "shopfront")):
            assert np.array_equal(ca, cb), n                             # lamps, lenses and glass as drawn
        else:
            assert np.allclose(ca.reshape(-1, 3).mean(0), cb.reshape(-1, 3).mean(0), atol=3.0), n   # its own colour


def test_decals_committed_cc0_credited_and_used():
    credits = (ROOT / "assets/cc0/CREDITS.md").read_text(encoding="utf-8")
    used = set(_applied()["cc0"]["bld_photo"]["walls"]["decals"])
    assert len(used) >= 3
    for n in used:
        d = WEATHERING / n
        assert (d / "mask.png").exists(), n
        m = json.loads((d / "source.json").read_text(encoding="utf-8"))
        assert m["licence"].upper().startswith("CC0"), (n, m["licence"])
        assert "BY" not in m["licence"].upper().replace("CC0", ""), n
        assert m["url"].startswith("https://ambientcg.com/view?id="), n
        assert f"`weathering/{n}`" in credits, n
    for d in WEATHERING.iterdir():
        assert d.name in used, d.name                                     # nothing stored that is not used
    scan = _applied()["cc0"]["bld_photo"]["trims"]["scan"]
    assert (ROOT / "assets/cc0" / scan / "albedo.jpg").exists() and f"`{scan}`" in credits


def test_road_surface_and_paint_untouched():
    on, base = _applied(), _without()
    for m, s in base["materials"].items():
        if isinstance(s, dict) and (s.get("uv") == "road" or s.get("detail") in textures.PROTECTED_DETAILS
                                    or m.startswith(("line_", "road_", "tarmac_"))):
            assert on["materials"][m] == s, m
    for d in textures.PROTECTED_DETAILS:
        assert on["details"][d] == base["details"][d], d
    for k, e in ITEMS.items():
        for path in e["set"]:
            assert path.startswith("cc0.bld_photo."), (k, path)
    assert on["materials"] == base["materials"]                          # no material's own entry moves
