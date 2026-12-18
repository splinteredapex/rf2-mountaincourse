"""Hedges round 2 (T-058, 18 Dec 2026; docs/hedges.md "Round 2"): grouped growth on banks and hedges, near-field plants
in groups, taller overgrown hedges, green lowland verges and garden shrubs (scenery.hedges_r2). Each part behind a
switch, on by default; off draws as round 1."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import hedges_r2  # noqa: E402
from scenery import Mesh  # noqa: E402


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


PARTS = ("grouped_growth", "near_groups", "tall_hedges", "lowland_verge", "garden_shrubs")


def test_switches_on_by_default():
    c = _course()["scenery"]
    hr = c["hedges_r2"]
    assert hr["enabled"] is True
    for p in PARTS:
        assert hr[p]["enabled"] is True, p
        assert hedges_r2.part(c, p) is not None, p


def test_parts_off():
    for p in PARTS:
        assert hedges_r2.part({}, p) is None
        assert hedges_r2.part({"hedges_r2": {"enabled": False}}, p) is None
        assert hedges_r2.part({"hedges_r2": {"enabled": True, p: {"enabled": False}}}, p) is None
        assert hedges_r2.part({"hedges_r2": {"enabled": True, p: False}}, p) is None
        assert hedges_r2.part({"hedges_r2": {"enabled": True}}, p) is not None


def test_groups_never_add_plants():
    """A group of n plants starts with chance rate x keep / mean n: the plants a metre are keep x the old rate."""
    for name in ("grouped_growth", "near_groups"):
        g = hedges_r2.part(_course()["scenery"], name)
        assert 0 < float(g["keep"]) <= 1.0
        assert float(g["keep"]) * float(g["size"]) ** 2 <= 1.0  # card area a metre never more than before
        rng = np.random.default_rng(1)
        n = [hedges_r2.group_n(rng, g) for _ in range(4000)]
        assert abs(np.mean(n) - hedges_r2.group_mean(g)) < 0.1
        assert min(n) >= int(g["group"][0]) and max(n) <= int(g["group"][1])


def test_tall_hedges_by_note():
    tg = hedges_r2.part(_course()["scenery"], "tall_hedges")
    h = float(tg["height_m"])
    assert hedges_r2.tall_height(tg, "hedge_bank", "high", "tall hedge bank with trees", "solid", False) == h
    assert hedges_r2.tall_height(tg, "hedge_bank", "high", "dense hedge and trees on bank", "default", False) == h
    # trees the note places behind the hedge are not the hedge's (33,440 R: film about 2-2.5 m)
    assert hedges_r2.tall_height(tg, "hedge", "high", "hedge with trees behind", "solid", False) is None
    # gorse banks keep their Manx form (56,400 R: 1.5-1.8 m); clipped, stated heights and other classes keep theirs
    assert hedges_r2.tall_height(tg, "hedge_bank", "high", "tall overgrown hedge bank with bracken and gorse", "tall_gorse", False) is None
    assert hedges_r2.tall_height(tg, "hedge", "high", "tall clipped hedge", "solid", False) is None
    assert hedges_r2.tall_height(tg, "hedge", "high", "tall hedge ~2 m", "solid", True) is None
    assert hedges_r2.tall_height(tg, "hedge", "mid", "tall hedge", "solid", False) is None
    assert hedges_r2.tall_height(tg, "stone_wall", "high", "tall wall with trees", "", False) is None
    assert hedges_r2.tall_height(None, "hedge", "high", "tall hedge", "solid", False) is None


def test_group_clumps_are_shaded_and_sunk():
    g = hedges_r2.part(_course()["scenery"], "grouped_growth")
    m = Mesh()
    P = lambda x, y, z: np.array([x, y, z], float)       # noqa: E731
    hedges_r2.bank_group_clump(m, P, np.random.default_rng(2), "bracken", 0.0, 0.0, 1.0, 0.8, 0.6, (1.0, 0.0), 0.3, g)
    hedges_r2.group_cards(m, P, np.random.default_rng(3), "gorse", 0.0, 0.0, 1.0, 0.8, 0.6, g)
    assert m.tris > 0
    v = np.asarray(m.v, float)
    assert v[:, 2].min() < 1.0 - 0.5 * float(g["sink_m"])      # the foot is in the bank, not on it
    cols = np.asarray([c for c in m.vc if c is not None], float) if hasattr(m, "vc") else None
    if cols is not None and len(cols):
        assert cols.min() < float(g["shade"]) * float(g["foot"]) + 0.08   # darker at the foot
        assert cols.max() <= 1.0


def test_dome_is_closed_and_cheap():
    m = Mesh()
    P = lambda x, y, z: np.array([x, y, z], float)       # noqa: E731
    hedges_r2._dome(m, P, 0.0, 0.0, 0.0, 1.0, 0.6, np.random.default_rng(4), (0.7, 0.75, 0.6))
    assert 0 < m.tris <= 24
    v = np.asarray(m.v, float)
    assert abs(v[:, 2].max() - 1.0) < 1e-9 and v[:, 2].min() < 0.0


def test_lowland_verge_setting():
    lv = hedges_r2.part(_course()["scenery"], "lowland_verge")
    assert 3.0 <= float(lv["within_m"]) <= 6.0
