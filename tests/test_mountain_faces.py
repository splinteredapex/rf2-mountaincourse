"""Mountain cut-bank faces (15 Dec, texture_budget moor_bank_face) and the film hedge heights of the same pass.
The switch is on, off gives the ground's maps (maps_of scrub) as before, the face keeps the moor's mean colour, and
the face macro has no near-black rings or blue cast."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import texbudget  # noqa: E402
import texgen  # noqa: E402


def test_switch_on_and_off():
    cfg = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    item = cfg["texture_budget"]["items"]["moor_bank_face"]
    assert texbudget.item_on(item)
    assert cfg["materials"]["moor_bank"]["maps_of"] == "scrub"        # off: the ground's maps, as 0.32.0
    on = texbudget.load()["materials"]["moor_bank"]
    # moor_face_v2 (15 Dec) swaps the grain for moor_tussock, T-114 moor_photo_bank (20 Dec) for moor_bankgrass (a CC0
    # grass scan); the macro generator stays moor_face
    assert on.get("maps_of") is None and on["detail"] in ("moor_face", "moor_tussock", "moor_bankgrass") and on["macro"]["gen"] == "moor_face"
    assert on["colour"] == texbudget.load()["materials"]["scrub"]["colour"]   # same colour: same mean albedo
    assert "moor_value" not in on                                          # moor_value untouched (Chris)
    assert "moor_face" in cfg["details"] and cfg["details"]["moor_face"]["luma_only"]
    assert float(512) % float(on["macro"]["tile_m"]) == 0


def test_face_macro_keeps_the_moor_hue_and_has_no_black():
    rng = np.random.default_rng(5)
    f = texgen.macro_moor_face((256, 256), (32, 32), rng)
    g = texgen.macro_moor_mosaic((256, 256), (32, 32), np.random.default_rng(6))
    mf, mg = f.reshape(-1, 3).mean(0), g.reshape(-1, 3).mean(0)
    # the material colour sets the mean, so the layers keep their hue only if the chroma ratios match the ground's
    assert abs(mf[1] / mf[0] - mg[1] / mg[0]) < 0.05 and abs(mf[2] / mf[1] - mg[2] / mg[1]) < 0.05
    L = f @ np.array([0.2126, 0.7152, 0.0722])
    assert np.percentile(L, 1) / L.mean() > 0.55                          # no near-black rims or scars
    assert (f[..., 2] <= f[..., 1] * 1.02).mean() > 0.99                  # no blue-grey drift


def test_face_grain_is_brightness_only_and_soft():
    g = texgen.moor_face((256, 256), (2, 2), np.random.default_rng(3))
    assert np.allclose(g["rgb"].reshape(-1, 3).mean(0), 1.0, atol=1e-6)
    L = g["rgb"] @ np.array([0.2126, 0.7152, 0.0722])
    assert L.std() < 0.25


def test_film_hedge_heights_rows():
    rows = list(csv.DictReader((ROOT / "data/edge_heights_film.csv").open(encoding="utf-8")))
    # regressions 0.33.0: Park Avenue from 210 (the garden wall holds the 200-210 cell), Union Mills drawn as its low
    # stone base with the hedge on it to 2.5 m (top h), so the base is not lost to the ivy face
    want = {("210", "R"): 2.4, ("4406", "R"): 0.5, ("29923", "R"): 3.0}   # T-108: 4,381 and 29,905 before the anchors; 29,925 before slice 3
    got = {(r["from_m"], r["side"]): r for r in rows if (r["from_m"], r["side"]) in want}
    assert set(got) == set(want)
    assert got[("4406", "R")]["value"] == "stone_wall" and got[("4406", "R")]["top"] == "h" and \
        float(got[("4406", "R")]["hedge_total_m"]) == 2.5
    assert got[("210", "R")]["look"] == "basis"
    for k, h in want.items():
        assert float(got[k]["height_m"]) == h and got[k]["enabled"] == "true"
        assert got[k]["basis"].startswith("seen:") and "estimated" in got[k]["basis"]
        assert got[k]["switch"] == "film_hedge_heights_v2"
    course = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    assert course["scenery"]["film_hedge_heights_v2"] is True
    sys.path.insert(0, str(ROOT / "tools"))
    import film_check
    assert film_check._row_switch_on(got[("210", "R")]) and film_check._row_switch_on({"switch": ""})
