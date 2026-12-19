"""Edge faces v2 (15 Dec, review-v0.31.0 delta 3: hedges and banks read as moss on rock). The switches are on, off gives
the 0.32.0 maps, and the v2 hedge face has no near-black ball outlines."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import leafart  # noqa: E402
import texbudget  # noqa: E402


def _face(**kw):
    return leafart.hedge_mass((192, 192), (1.5, 1.5), np.random.default_rng(7), **kw)


def test_switches_on_and_applied():
    cfg = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    items = cfg["texture_budget"]["items"]
    assert texbudget.item_on(items["hedge_face_v2"]) and texbudget.item_on(items["bank_face_v2"])
    on = texbudget.load()
    assert on["details"]["hedge"]["args"]["relief"] < 1.0
    assert on["materials"]["bank"]["macro"]["var"] < cfg["materials"]["bank"]["macro"]["var"]
    assert on["cc0"]["details"]["sod"]["mix"]["share"] < cfg["cc0"]["details"]["sod"]["mix"]["share"]
    course = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    assert course["scenery"]["edge_faces"]["enabled"] is True


def test_off_draws_the_old_face():
    """The new arguments at their defaults draw exactly what hedge_mass drew before (hedge_face_v2 off)."""
    a = _face()
    b = _face(interior=0.34, hole=0.26, relief=1.0, blotch=0.0)
    assert np.array_equal(a["rgb"], b["rgb"]) and np.array_equal(a["height"], b["height"])


def test_v2_face_has_no_black_hollows():
    """v2: the darkest texels stay a saturated green, not near black; the normal-map domes are lower."""
    # the v2 item's own args; hedge_face_v3's `masses` (T-014) is a post-process in texgen.hedge_mass, tested in
    # tests/test_hedges_v2.py
    args = {k: v for k, v in texbudget.load()["details"]["hedge"]["args"].items() if k != "masses"}
    old, new = _face(), _face(**args)
    lum = np.array([0.2126, 0.7152, 0.0722])

    def p5(g):
        return float(np.percentile(g["rgb"] @ lum / (g["rgb"] @ lum).mean(), 5))
    assert p5(new) > p5(old) + 0.1
    assert new["height"].max() < old["height"].max()
