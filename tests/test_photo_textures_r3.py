"""T-113 round 3 (docs/photo-textures.md "Round 3"): the hedge's light and shade in bushes (a 128 m macro over the
photographic leaf tile), the shrub atlas's broadleaf bushes and the crowns filled with photographic leaves, and the grass
in clumps. Checks: each item is a switch; the hedge macro tiles seamlessly and keeps its mean; with the item off the hedge
is the round 2 bump material; the grass macro without `tufts` is unchanged; the leaf fill's `cells` and `replace` keys
leave the rest as it was and never touch alpha."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import texbudget  # noqa: E402
import texgen  # noqa: E402
import textures  # noqa: E402

RAW = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
R3 = ("photo_hedge_masses", "photo_shrubs", "photo_crowns_detail", "photo_verge")


def test_round3_items_are_switches():
    items = RAW["texture_budget"]["items"]
    for k in R3:
        assert k in items and texbudget.item_on(items[k]) in (True, False) and items[k].get("set"), k


def test_hedge_macro_wraps_and_keeps_its_mean():
    m = texgen.macro_hedge((256, 256), (32.0, 32.0), np.random.default_rng(3))
    assert m.shape == (256, 256, 3) and m.min() > 0
    assert abs(float(m[..., 1].mean()) - 1.0) < 0.03
    assert 0.15 < float(m[..., 1].std()) < 0.3
    inner = np.abs(np.diff(m[..., 1], axis=1)).mean()
    wrap = np.abs(m[:, 0, 1] - m[:, -1, 1]).mean()
    assert wrap < 2.5 * inner                       # periodic: no seam where the tile meets itself
    assert "hedge" in texgen.MACRO


def test_hedge_masses_off_is_round_two():
    cfg = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    cfg["texture_budget"]["items"]["photo_hedge_masses"]["on"] = False
    off = texbudget.apply(cfg)
    assert off["materials"]["hedge"]["shader"] == "bump" and "macro" not in off["materials"]["hedge"]
    on = texbudget.load()
    if texbudget.item_on(RAW["texture_budget"]["items"]["photo_hedge_masses"]):
        assert on["materials"]["hedge"]["shader"] == "two_stage" and on["materials"]["hedge"]["macro"]["gen"] == "hedge"
        assert 512 % int(on["materials"]["hedge"]["macro"]["tile_m"]) == 0


def test_ground_macro_without_tufts_unchanged():
    a = texgen.macro_ground((128, 128), (64.0, 64.0), np.random.default_rng(5), var=0.12, hue=0.06)
    b = texgen.macro_ground((128, 128), (64.0, 64.0), np.random.default_rng(5), var=0.12, hue=0.06, tufts=None)
    assert np.array_equal(a, b)
    c = texgen.macro_ground((128, 128), (64.0, 64.0), np.random.default_rng(5), var=0.12, hue=0.06,
                            tufts={"amp": 0.14, "size_m": [0.3, 1.5]})
    assert not np.array_equal(a, c) and abs(float(c.mean()) - float(a.mean())) < 0.08


def test_photo_fill_cells_and_replace():
    rng = np.random.default_rng(2)
    a = np.zeros((128, 256, 4))
    a[..., :3] = [0.25, 0.40, 0.15]
    a[..., :3] *= rng.uniform(0.6, 1.4, (128, 256, 1))        # drawn leaf-scale detail of its own
    a[..., 3] = rng.uniform(0.3, 1.0, (128, 256))
    e = {"set": "hedge_photo", "scale": 0.05, "keep_px": 6, "chroma": 0.3, "block_px": 128}
    b = textures.photo_fill(a, {**e, "cells": [1]}, seed=3)
    assert np.array_equal(b[..., 3], a[..., 3])
    assert np.array_equal(b[:, :128], a[:, :128]) and not np.array_equal(b[:, 128:], a[:, 128:])
    full = textures.photo_fill(a, e, seed=3)
    assert np.array_equal(textures.photo_fill(a, {**e, "replace": 1.0}, seed=3), full)
    half = textures.photo_fill(a, {**e, "replace": 0.5}, seed=3)
    assert np.array_equal(half[..., 3], a[..., 3]) and not np.array_equal(half, full)
