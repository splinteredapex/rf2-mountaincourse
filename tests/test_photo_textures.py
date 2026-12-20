"""T-113 photo-texture trial (config/materials.yaml texture_budget items `photo_*`; docs/photo-textures.md).

Each item swaps a generated grain, or a scan used as brightness only, for a CC0 photo scan. The checks: every item is a
switch whose off state leaves the configuration exactly as before (so the textures are byte-identical: the build is a
function of this configuration), no item touches the road surface or the road paint, every set an item names is
committed and credited as CC0, and the grains it makes keep the material's mean colour while carrying some of the
photo's own colour."""
import copy
import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import texbudget  # noqa: E402
import textures  # noqa: E402

RAW = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
ITEMS = {k: v for k, v in RAW["texture_budget"]["items"].items() if k.startswith("photo_")}
# the road surface and its paint: every material drawn in the road's grains (tarmac, paint) or on the road's UVs, but
# the footway (pavement), which T-113 gives a grain of its own (the road keeps d_tarmac)
ROAD_MATS = [m for m, s in RAW["materials"].items() if isinstance(s, dict) and m != "pavement"
             and (s.get("uv") == "road" or s.get("detail") in textures.PROTECTED_DETAILS or m.startswith("line_"))]
# items left off on the evidence of the trial renders (docs/photo-textures.md): no visible gain at the driver's eye
OFF_BY_EVIDENCE = {"photo_grass_colour", "photo_crowns", "photo_crowns_detail"}   # crowns: round 2 review, the fill flattens the drawn sub-clumps


def _applied(off=()):
    cfg = copy.deepcopy(RAW)
    for k in off:
        cfg["texture_budget"]["items"][k] = {**cfg["texture_budget"]["items"][k], "on": False}
    return texbudget.apply(cfg)


def _without_photo_items():
    cfg = copy.deepcopy(RAW)
    for k in ITEMS:
        del cfg["texture_budget"]["items"][k]
    return texbudget.apply(cfg)


def test_items_exist_and_ship_on():
    assert {"photo_kerb", "photo_footway", "photo_woodland", "photo_render", "photo_whitewash",
            "photo_stone_colour", "photo_grass_colour"} <= set(ITEMS)
    for k, e in ITEMS.items():
        assert texbudget.item_on(e) == (k not in OFF_BY_EVIDENCE), k


def test_switches_off_restore_the_base_exactly():
    """All photo items off = the configuration without them (so every texture is byte-identical to the base); each item
    off alone changes back only what it set."""
    base = _without_photo_items()
    off = _applied(off=list(ITEMS))
    off.pop("texture_budget"), base.pop("texture_budget")
    assert off == base
    for k in ITEMS:
        one = _applied(off=[k])
        one.pop("texture_budget")
        assert one != base or not ITEMS[k].get("set"), k


def test_road_surface_and_paint_untouched():
    on, base = _applied(), _without_photo_items()
    for m in ROAD_MATS:
        assert on["materials"][m] == base["materials"][m], m
    for d in textures.PROTECTED_DETAILS:
        assert on["details"][d] == base["details"][d], d
        assert d not in (on.get("cc0") or {}).get("details", {}), d
    for k, e in ITEMS.items():
        for path in (e.get("set") or {}):
            parts = path.split(".")
            assert not (parts[0] == "materials" and parts[1] in ROAD_MATS), (k, path)
            dname = parts[1] if parts[0] == "details" else (parts[2] if parts[:2] == ["cc0", "details"] else None)
            assert dname not in textures.PROTECTED_DETAILS, (k, path)
            # pbr: only a scenery material's own entry (round 3: the overlay size of the hedge and the grass), never the
            # road's PBR block or a road material
            assert not parts[0] == "pbr" or (parts[1:3] == ["scenery", "materials"] and parts[3] not in ROAD_MATS), (k, path)


def test_new_details_are_complete_and_credited():
    on = _applied()
    credits = (ROOT / "assets/cc0/CREDITS.md").read_text(encoding="utf-8")
    period = float(on["settings"]["period_m"])
    for m in on["materials"].values():
        if isinstance(m, dict) and m.get("detail"):
            d = on["details"][m["detail"]]
            assert d.get("gen") and d.get("tile_m") and d.get("size")      # the generator fallback is defined
            assert period % float(d["tile_m"]) == 0
    for dname, e in on["cc0"]["details"].items():
        folder = ROOT / "assets/cc0" / e["set"]
        for f in ("albedo.jpg", "normal.jpg", "rah.jpg", "source.json"):
            assert (folder / f).exists(), (dname, f)
        meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
        assert meta["licence"].startswith("CC0") and meta["url"] in credits, dname
        assert meta["source"] in ("Poly Haven", "ambientCG", "Wikimedia Commons"), dname   # Commons: CC0 photos (round 2)


def test_photo_grain_keeps_mean_and_some_colour():
    on = _applied()
    C = dict(on["cc0"])
    for dname in ("kerbstone", "footway", "forest"):
        e = dict(C["details"][dname], size=256)
        g, tile, ao = textures.cc0_detail(dname, dict(C, details={dname: e}), 256)
        rgb = g["rgb"]
        assert np.allclose(rgb.reshape(-1, 3).mean(0), 1, atol=1e-6), dname    # the material colour sets the mean
        assert np.abs(rgb[..., 0] - rgb[..., 1]).mean() > 1e-3, dname          # chroma > 0: the photo's own hues
        assert 64 % tile == 0 and ao.min() > 0


def test_material_pass_stitch_keeps_materials(tmp_path):
    """tools/render_offline.py --depth-grid writes the material under each sampled pixel (T-113 screen-share audit)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import render_offline
    parts = []
    for k, v in zip("LCR", (1, 2, 3)):
        p = tmp_path / f"x_{k}.depth.json"
        json.dump({"k": 8, "dist": [[v]], "kind": [["Walls"]], "mat": [[f"m{v}"]]}, open(p, "w"))
        parts.append(p)
    out = tmp_path / "x.depth.json"
    render_offline.stitch_depth(parts, out)
    assert json.load(open(out))["mat"] == [["m1", "m2", "m3"]]
