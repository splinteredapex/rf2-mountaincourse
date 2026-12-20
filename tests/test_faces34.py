"""Faces pass (15 Dec, review-v0.33.0 findings 3, 4, 11): the Mountain cut-bank tussock grain, the lowland banks off
the moor face, bank face v3, the Mountain wall albedo, hedge face UVs, the rock cutting face and the white bags. Each is
behind its own switch, on by default."""
import copy
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import rough_verges  # noqa: E402
import texbudget  # noqa: E402
import texgen  # noqa: E402


def _mat():
    return yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))


def test_texture_items_on_and_values():
    cfg = _mat()
    items = cfg["texture_budget"]["items"]
    for k in ("moor_face_v2", "bank_face_v3", "wall_moor_v2"):
        assert texbudget.item_on(items[k]), k
    on = texbudget.load()["materials"]
    # T-114 moor_photo_bank (20 Dec) swaps the drawn tussock grain for a CC0 grass scan (moor_bankgrass); the macro keeps
    # its heather clumps, softer
    assert on["moor_bank"]["detail"] in ("moor_tussock", "moor_bankgrass") and on["moor_bank"]["macro"]["clump_heather"] > 0
    assert on["moor_bank"]["colour"] == on["scrub"]["colour"]          # the moor's mean albedo unchanged
    assert "moor_value" not in on["moor_bank"]
    assert on["bank"]["colour"] == [78, 94, 54]
    assert on["wall_moor"]["colour"] == [90, 86, 80]
    assert cfg["materials"]["wall_moor"]["colour"] == [78, 75, 70]     # off: 0.33.0's
    assert "moor_tussock" in cfg["details"]


def test_tussock_grain_is_normalised_and_not_dotted():
    g = texgen.moor_tussock((256, 256), (1, 1), np.random.default_rng(4), clumps_m2=16.0, blades=200, shoots=200)
    rgb = g["rgb"]
    assert np.allclose(rgb.reshape(-1, 3).mean(0), 1.0, atol=0.02)
    # the drawn palette before normalising is green-grey, not purple: G over R, B under G
    m = texgen.MOOR_TUSSOCK_MEAN
    assert m[1] > m[0] and m[2] < m[1]
    L = rgb @ np.array([0.2126, 0.7152, 0.0722])
    assert L.std() > 0.05                                                # clumps and gaps, not a flat wash


def test_lowland_banks_switch():
    sc = {"rough_verges_survey": {"lowland_bank_face": {"enabled": True}},
          "verge_strips": {"strips": []},
          "moor_cover": {"patches": [{"from_m": 6000, "to_m": 6100, "side": "L", "bank_moor": True, "rough": True},
                                     {"from_m": 40910, "to_m": 41012, "side": "R", "bank_moor": True}]}}
    cfg = {"scenery": sc}
    off = copy.deepcopy(cfg)
    off["scenery"]["rough_verges_survey"]["lowland_bank_face"]["enabled"] = False
    assert rough_verges.lowland_banks(off) == 0
    assert rough_verges.lowland_banks(cfg) == 1
    p = sc["moor_cover"]["patches"]
    assert p[0]["bank_moor"] is False and p[1]["bank_moor"] is True     # the Gooseneck's inside keeps the moor face


def test_scenery_and_dressing_switches():
    course = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert course["hedge_face_uv"]["enabled"] is True
    rc = course["rock_cutting_face"]
    assert rc["enabled"] is True and len(rc["tint"]) == 3 and max(rc["tint"]) <= 1.0
    assert "gorse" not in rc["growth"]["looks"]
    assert course["rough_verges_survey"]["lowland_bank_face"]["enabled"] is True
    dr = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))
    wb = None
    stack = [dr]
    while stack:                                       # wherever the race barrier block sits
        d = stack.pop()
        if isinstance(d, dict):
            if "white_bags" in d:
                wb = d["white_bags"]
            stack.extend(d.values())
    assert wb is not None and wb["enabled"] is True
    import re
    assert re.search(wb["match"], "about 6 white bags (sandbags or wrapped bales) at foot of rock cutting")
    assert not re.search(wb["match"], "row of white rounded wraps at foot of banner; bales or sandbags unclear")
