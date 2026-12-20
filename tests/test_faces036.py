"""Bank faces 0.36 (review-v0.35.0 delta 4 and 9, plan 8 and 9): the rock-bank face, Mountain cut faces v3, banks under
canopy, hedge depth and the scope of car2022_wall_under_growth. Each behind its own switch, on by default."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import texbudget  # noqa: E402
import texgen  # noqa: E402
import verdure  # noqa: E402


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def test_rock_and_canopy_codes_from_notes():
    d = verdure.decode(verdure.traits("sod_bank", "high moss- and ivy-covered rock bank under trees"))
    assert d["rock"] == "k" and d["canopy"]
    # white painted rocks at the foot are race kit, not the bank
    assert verdure.rock_code("steep bank with white painted rocks or bags at the foot") == ""
    assert verdure.rock_code("steep grass and fern bank; rock cutting patches near 14960-14980") == "p"
    assert verdure.rock_code("high grass-and-ivy bank under trees") == "f"
    # ivy on the trees is not ivy on the bank; trees beyond are not a canopy
    assert verdure.rock_code("grass bank with ivy-clad trees, open fields beyond") == ""
    assert verdure.canopy_code("grass bank, fields and trees beyond") == "0"
    # old four-field codes still decode (no rock, no canopy)
    d4 = verdure.decode("s|r|grass|1")
    assert d4["face"] == "s" and d4["rock"] == "" and not d4["canopy"]


def test_switches_on_by_default():
    sc = _course()["scenery"]
    for k in ("rock_bank_face", "bank_canopy_shade", "hedge_depth"):
        assert sc[k]["enabled"] is True, k
    assert "car2022_wall_under_growth_scope" in (sc.get("film") or {})
    items = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))["texture_budget"]["items"]
    assert texbudget.item_on(items["moor_face_v3"])


def test_bank_rock_material_is_registered():
    cfg = texbudget.load()
    assert cfg["materials"]["bank_rock"]["detail"] == "rockmoss"
    assert "moss" in cfg["cc0"]["details"]["rockmoss"]
    ps = cfg["pbr"]["scenery"]
    assert "bank_rock" in ps["group_members"]["ground"] and "bank_rock" in ps["materials"]
    surf = (ROOT / "config/surfaces.yaml").read_text(encoding="utf-8")
    assert "bank_rock" in surf
    import normals
    assert normals.smooth_class("Walls", "bank_rock") is not None


def test_moss_grain_keeps_hue_and_mean():
    import textures
    rng = np.random.default_rng(3)
    n = 128
    rgb = np.ones((n, n, 3)) + 0.1 * rng.standard_normal((n, n, 3))
    maps = {"height": rng.random((n, n)), "normal": np.full((n, n, 3), 0.5)}
    out, w, iv = textures._cc0_moss(rgb, maps, 4.0, {"share": 0.55, "ivy": 0.12, "ivy_leaves_m2": 50, "scale_m": 0.25, "earth": 0.1}, rng)
    assert out.shape == rgb.shape and 0.3 < float(w.mean()) < 0.8
    g = texgen.norm_rgb(out)
    # moss texels greener (G/R) than bare rock texels
    gr = g[..., 1] / g[..., 0]
    assert gr[w > 0.9].mean() > gr[w < 0.1].mean() + 0.1


def test_cut_face_macro_stones_and_peat():
    rng = np.random.default_rng(5)
    a = texgen.macro_moor_face((256, 256), (8, 8), rng)
    b = texgen.macro_moor_face((256, 256), (8, 8), np.random.default_rng(5), stones=0.03, peat=0.05, peat_m=0.4,
                               peat_c=[0.30, 0.24, 0.19], heath_tone=[1.02, 0.92, 0.86], clump_heather=0.45, clump_m=1.1)
    assert a.shape == b.shape and np.isfinite(b).all()
    assert float(b.std()) > float(a.std())          # more structure: clumps, stones, peat
