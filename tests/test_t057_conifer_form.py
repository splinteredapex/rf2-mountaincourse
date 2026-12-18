"""T-057: broader, lighter conifer crowns (config/course.yaml scenery.conifer_form) and the Ballacraine approach row."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def _cf():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]["conifer_form"]


def test_switch_on_with_sane_numbers():
    cf = _cf()
    assert cf["enabled"] is True
    assert cf["cards"] == 2                                   # pays for the wider cards
    for sp, k in cf["width_k"].items():
        assert 1.0 <= k <= 1.5, sp
    assert 0.62 < cf["dense_half_w"] <= 1.0 and 1.0 <= cf["pal_lift"] <= 1.3


def test_card_area_not_above_037():
    # area seen from any side ~ cards x width: 3 cards at 60 degrees -> 2 at right angles, times the widest width_k
    cf = _cf()
    proj = lambda n, step: np.mean([sum(abs(np.cos(a + k * step)) for k in range(n)) for a in np.linspace(0, np.pi, 181)])
    ratio = proj(cf["cards"], np.pi / 2) / proj(3, np.pi / 3)
    assert ratio * max(cf["width_k"].values()) <= 1.0
    assert ratio * cf["width_k"]["spruce"] < 0.85              # the plantations (13-14 km) get cheaper


def test_cypress_drawing_broader_and_lighter():
    import leafart
    import trees
    sp = trees.SPECIES["leylandii"]

    def draw(on):
        leafart.CONIFER_V2[0] = on
        rgb, cov = leafart.crown("leylandii", sp, np.random.default_rng(3), 128)[:2]
        cols = np.nonzero(np.asarray(cov).max(axis=0) > 0.5)[0]
        lum = float(np.asarray(rgb)[np.asarray(cov) > 0.5].mean())
        return cols.max() - cols.min(), lum
    try:
        w0, l0 = draw(False)
        w1, l1 = draw(True)
    finally:
        leafart.CONIFER_V2[0] = False
    assert w1 > w0 * 1.15 and l1 > l0


def test_ballacraine_approach_left_open():
    rows = list(csv.DictReader((ROOT / "data/tree_kinds.csv").open(encoding="utf-8")))
    r = [r for r in rows if r["side"] == "L" and float(r["station_from_m"]) <= 12200 < float(r["station_to_m"])]
    assert len(r) == 1 and r[0]["kind"] == "none"
