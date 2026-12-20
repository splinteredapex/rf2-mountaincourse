"""T-114: the Mountain's ground and plants from CC0 photographs (config/materials.yaml texture_budget items `moor_photo_*`;
docs/photo-textures.md "The Mountain (T-114)").

The checks: every item is a switch that ships on and whose off state leaves the configuration exactly as without it (the
build is a function of this configuration, so off = the textures before T-114 byte for byte), no item touches the road
surface or its paint, every scan and plant photo it names is committed, CC0 and credited, the grains keep the material's
mean colour, and the plant cards' alpha coverage is equal or lower with no pale fringe."""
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
ITEMS = {k: v for k, v in RAW["texture_budget"]["items"].items() if k.startswith("moor_photo_")}
ROAD_MATS = [m for m, s in RAW["materials"].items() if isinstance(s, dict)
             and (s.get("uv") == "road" or s.get("detail") in textures.PROTECTED_DETAILS or m.startswith(("line_", "road_", "tarmac_")))]
MOOR_MATS = ("scrub", "moor_grass", "moor_verge", "moor_bank")


def _applied(off=()):
    cfg = copy.deepcopy(RAW)
    for k in off:
        cfg["texture_budget"]["items"][k] = {**cfg["texture_budget"]["items"][k], "on": False}
    return texbudget.apply(cfg)


def _without():
    cfg = copy.deepcopy(RAW)
    for k in ITEMS:
        del cfg["texture_budget"]["items"][k]
    return texbudget.apply(cfg)


def test_items_exist_and_ship_on():
    assert set(ITEMS) == {"moor_photo_ground", "moor_photo_bank", "moor_photo_plants"}
    for k, e in ITEMS.items():
        assert texbudget.item_on(e), k


def test_switches_off_restore_the_base_exactly():
    base, off = _without(), _applied(off=list(ITEMS))
    off.pop("texture_budget"), base.pop("texture_budget")
    assert off == base
    for k in ITEMS:
        one = _applied(off=[k])
        one.pop("texture_budget")
        assert one != base, k                        # each item changes something while the others are on
    # the base itself: the drawn plant atlas and the drawn bank grain, as before T-114
    assert not base["cc0"]["moor_photo"]["enabled"]
    assert base["materials"]["moor_bank"]["detail"] == "moor_tussock"
    assert "moor" not in base["cc0"]["details"]


def test_road_surface_and_paint_untouched():
    on, base = _applied(), _without()
    assert ROAD_MATS
    for m in ROAD_MATS:
        assert on["materials"][m] == base["materials"][m], m
    for d in textures.PROTECTED_DETAILS:
        assert on["details"][d] == base["details"][d], d
        assert d not in on["cc0"]["details"], d
    for k, e in ITEMS.items():
        for path in e["set"]:
            parts = path.split(".")
            assert not (parts[0] == "materials" and parts[1] not in MOOR_MATS), (k, path)   # only the moor materials
            dname = parts[1] if parts[0] == "details" else (parts[2] if parts[:2] == ["cc0", "details"] else None)
            assert dname not in textures.PROTECTED_DETAILS, (k, path)
            assert parts[0] in ("materials", "details", "cc0"), (k, path)                 # no shader or settings change
    # the moor ground's colours stay the measured ones (moor_film): T-114 changes structure, not the mean
    for m in MOOR_MATS:
        assert on["materials"][m]["colour"] == base["materials"][m]["colour"], m


def test_sets_and_photos_committed_and_credited():
    on = _applied()
    credits = (ROOT / "assets/cc0/CREDITS.md").read_text(encoding="utf-8")
    sets = {on["cc0"]["details"]["moor"]["set"], on["cc0"]["details"]["moor_bankgrass"]["set"],
            on["cc0"]["details"]["moor_bankgrass"]["mix"]["set"]}
    for s in sets:
        folder = ROOT / "assets/cc0" / s
        for f in ("albedo.jpg", "normal.jpg", "rah.jpg", "source.json"):
            assert (folder / f).exists(), (s, f)
        meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
        assert meta["licence"].startswith("CC0") and meta["url"] in credits, s
    for cell, spec in on["cc0"]["moor_photo"]["cells"].items():
        folder = ROOT / "assets/cc0/plants" / spec["photo"]
        assert (folder / "photo.jpg").exists(), cell
        meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
        assert meta["licence"].upper().startswith("CC0") or meta["licence"].lower().startswith("public domain"), cell
        assert meta["source"] == "Wikimedia Commons" and meta["url"] in credits, cell
    # the bank grain keeps a generator fallback on the same tile
    d = on["details"]["moor_bankgrass"]
    assert d["gen"] and float(on["settings"]["period_m"]) % float(d["tile_m"]) == 0


def test_grains_keep_the_mean_and_the_tile():
    on = _applied()
    C = dict(on["cc0"])
    for dname, tile_was in (("moor", 4.0), ("moor_bankgrass", 4.0)):
        e = dict(C["details"][dname], size=256)
        g, tile, ao = textures.cc0_detail(dname, dict(C, details={dname: e}), 256)
        assert np.allclose(g["rgb"].reshape(-1, 3).mean(0), 1, atol=1e-6), dname   # the material colour sets the mean
        assert tile == tile_was, dname                                              # same UVs as the grain it replaces
        assert ao.min() > 0


def test_plant_cards_alpha_not_higher_and_no_pale_fringe():
    import moorart
    import plantphoto
    on = _applied()
    mp = on["cc0"]["moor_photo"]
    base = moorart.atlas(palette=str(on["cc0"]["moor_art"]["palette"]))
    out = plantphoto.apply(base, mp["cells"], moorart.CELLS, moorart.CELL, moorart.GRID, moorart.PAD)
    W = np.array([0.2126, 0.7152, 0.0722])
    for name in mp["cells"]:
        i = moorart.CELLS.index(name)
        r, c = divmod(i, moorart.GRID)
        sl = (slice(r * moorart.CELL, (r + 1) * moorart.CELL), slice(c * moorart.CELL, (c + 1) * moorart.CELL))
        a0, a1 = base[sl][..., 3] > 0.5, out[sl][..., 3] > 0.5
        assert a1.sum() <= a0.sum(), name                                 # alpha coverage equal or lower
        # the colour under the clear texels next to the edge is bled from the plant's own edge texels (what bilinear
        # filtering and the mips blend in at the cut-out's rim), not left pale
        from scipy import ndimage
        ring = ndimage.binary_dilation(a1, iterations=2) & ~a1
        edge = a1 & ndimage.binary_dilation(~a1, iterations=2)
        if ring.any() and edge.any():
            lr, le = (out[sl][..., :3][ring] @ W).mean(), (out[sl][..., :3][edge] @ W).mean()
            assert lr <= le * 1.15 + 0.01, (name, lr, le)
