"""T-125 photo textures round 5: the hedgerow plant cards and the shrub atlas's gorse from committed CC0 photos
(config/materials.yaml texture_budget items photo_hedgerow, photo_shrubs_gorse; pipeline/textures.py plant_fill and the
veg_hedge hook; docs/photo-textures.md "Round 5"). Shipped on; off = the config without them; alpha never changed; the
photos committed, CC0 and credited; no road material touched."""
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
NAMES = ("photo_hedgerow", "photo_shrubs_gorse")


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


def test_items_ship_on_directly_after_fences_t122():
    keys = list(RAW["texture_budget"]["items"])
    for i, k in enumerate(NAMES):
        assert keys.index(k) == keys.index("fences_t122") + 1 + i, k
        assert texbudget.item_on(RAW["texture_budget"]["items"][k]), k


def test_switches_off_restore_the_base_exactly():
    base, off = _without(), _applied(off=NAMES)
    off.pop("texture_budget"), base.pop("texture_budget")
    assert off == base
    assert "veg_hedge" not in (base["settings"].get("photo_fill") or {})
    assert "plant_fill" not in base["settings"]
    for k in NAMES:
        one = _applied(off=[k])
        one.pop("texture_budget")
        assert one != base, k


def test_on_changes_only_the_plant_settings():
    on, base = _applied(), _without()
    for part in ("materials", "details", "pbr", "cc0"):
        assert on[part] == base[part], part
    changed = {k for k in set(on["settings"]) | set(base["settings"]) if on["settings"].get(k) != base["settings"].get(k)}
    assert changed == {"photo_fill", "plant_fill"}
    assert set(on["settings"]["plant_fill"]) == {"veg_hedge", "veg_shrubs"}
    pf_on, pf_base = on["settings"]["photo_fill"], base["settings"]["photo_fill"]
    assert {k for k in pf_on if pf_on[k] != pf_base.get(k)} == {"veg_hedge"}


def test_photos_committed_cc0_and_credited():
    on = _applied()
    photos = {c["photo"] for a in on["settings"]["plant_fill"].values() for c in a["cells"].values()}
    assert photos == {"gorse"}
    credits = (ROOT / "assets/cc0/CREDITS.md").read_text(encoding="utf-8")
    for p in photos:
        d = ROOT / "assets/cc0/plants" / p
        assert (d / "photo.jpg").exists()
        src = json.loads((d / "source.json").read_text(encoding="utf-8"))
        assert "CC0" in json.dumps(src), p
    hp = on["settings"]["photo_fill"]["veg_hedge"]["set"]
    assert (ROOT / "assets/cc0" / hp / "albedo.jpg").exists()
    assert "CC0" in (ROOT / "assets/cc0" / hp / "source.json").read_text(encoding="utf-8")
    assert "hedge_photo" in credits


def _rgba(n=4, cell=64, seed=0):
    rng = np.random.default_rng(seed)
    a = np.zeros((n * cell, n * cell, 4))
    a[..., :3] = rng.uniform(0.05, 0.4, (n * cell, n * cell, 3)) * [0.7, 1.0, 0.6]
    yy, xx = np.mgrid[0:n * cell, 0:n * cell] % cell
    a[..., 3] = (((yy - cell / 2) ** 2 + (xx - cell / 2) ** 2) < (cell * 0.35) ** 2).astype(float)
    return a


def test_plant_fill_never_changes_alpha_and_keeps_flowers():
    a = _rgba()
    a[10:14, 20:24, :3] = [0.9, 0.75, 0.15]          # a drawn yellow flower in cell 0
    out = textures.plant_fill(a, {"cells": {0: {"photo": "gorse", "keep_flowers": True}, 5: {"photo": "gorse"}}}, 4)
    assert np.array_equal(out[..., 3], a[..., 3])
    assert np.array_equal(out[10:14, 20:24], a[10:14, 20:24])
    # only the named cells change, and inside them only covered texels
    ch = np.any(out[..., :3] != a[..., :3], axis=2)
    assert ch[:64, :64].any() and ch[64:128, 64:128].any()
    ch[:64, :64] = False
    ch[64:128, 64:128] = False
    assert not ch.any()
    assert not np.any(out[..., :3][a[..., 3] <= 0.5] != a[..., :3][a[..., 3] <= 0.5])


def test_plant_fill_keeps_the_cell_mean_colour():
    a = _rgba(seed=3)
    out = textures.plant_fill(a, {"cells": {0: {"photo": "gorse", "contrast": 0.8}}}, 4)
    m = a[:64, :64, 3] > 0.5
    before, after = a[:64, :64, :3][m].mean(0), out[:64, :64, :3][m].mean(0)
    assert np.allclose(after, before, rtol=0.15, atol=0.02)


def test_hedgerow_photo_fill_keeps_alpha_and_only_its_cells():
    import hedgeart
    on = _applied()
    a = hedgeart.atlas()
    pf = on["settings"]["photo_fill"]["veg_hedge"]
    out = textures.photo_fill(a, pf, seed=sum(map(ord, "veg_hedge")))
    out = textures.plant_fill(out, on["settings"]["plant_fill"]["veg_hedge"], hedgeart.GRID)
    assert np.array_equal(out[..., 3], a[..., 3])
    n = hedgeart.CELL
    done = set(pf["cells"]) | set(on["settings"]["plant_fill"]["veg_hedge"]["cells"])
    for i in range(hedgeart.GRID ** 2):
        r, c = divmod(i, hedgeart.GRID)
        same = np.array_equal(out[r * n:(r + 1) * n, c * n:(c + 1) * n], a[r * n:(r + 1) * n, c * n:(c + 1) * n])
        assert same == (i not in done), (i, hedgeart.CELLS[i])


def test_no_road_material_touched():
    on, base = _applied(), _without()
    for m in on["pbr"]["road"]["materials"]:
        assert on["materials"][m] == base["materials"][m]
    for d in ("tarmac", "paint"):
        assert on["details"].get(d) == base["details"].get(d)
