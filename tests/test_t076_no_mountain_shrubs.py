"""T-076: no plant clumps above the moor line (Chris, 18 Dec 2026, after his drive of 0.39.1: "Remove shrubs over the
mountains they're popping in too much and not adding much value"). scenery.moor_cover.v2.no_mountain_shrubs."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import scenery  # noqa: E402


class _Mesh:
    def __init__(self, log, kind):
        self.log, self.kind = log, kind

    def face(self, *a, **k):
        self.log.append(self.kind)

    def __getattr__(self, name):                       # quad, tri, card...: any drawing call counts
        return lambda *a, **k: self.log.append(self.kind)


class _Lay:
    def __init__(self):
        self.log = []

    def mesh(self, kind, *a, **k):
        self.log.append(kind)
        return _Mesh(self.log, kind)


def _scenery(v2):
    sc = scenery.Scenery.__new__(scenery.Scenery)
    sc.c = {"moor_cover": {"v2": v2}, "moor_look": True, "moor_bank_above_m": 230.0, "leaf_cards": True}
    sc.stats = {}
    sc.rng = np.random.default_rng(7)
    return sc


def _P(x, y, z):
    return np.array([x, y, z], float)


def test_the_lap_ships_with_no_shrubs_over_the_mountain():
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]["moor_cover"]["v2"]
    assert cfg["enabled"] and cfg["no_mountain_shrubs"] is True
    assert cfg["fringe"]["enabled"], "the long grass at the road's edge stays"


def test_switch_needs_the_v2_moor():
    assert _scenery({"enabled": True, "no_mountain_shrubs": True})._no_mountain_shrubs()
    assert not _scenery({"enabled": True})._no_mountain_shrubs(), "left out of the config = the plants as 0.39.1"
    assert not _scenery({"enabled": True, "no_mountain_shrubs": False})._no_mountain_shrubs()
    assert not _scenery({"enabled": False, "no_mountain_shrubs": True})._no_mountain_shrubs()


def test_no_clump_is_drawn_above_the_moor_line_and_the_lowland_keeps_its_shrubs():
    sc = _scenery({"enabled": True, "shrubs_above": True, "no_mountain_shrubs": True})
    lay = _Lay()
    sc._clump(lay, 100.0, 200.0, 300.0, _P, 0.8, 0.9, "gorse")        # 300 m: on the Mountain
    assert lay.log == [] and sc.stats["moor_shrubs_left_out"] == 1
    sc._clump(lay, 100.0, 200.0, 120.0, _P, 0.8, 0.9, "gorse")        # 120 m: the lowland, as before
    assert lay.log and set(lay.log) == {"Shrubs"}
    assert sc.stats["moor_shrubs_left_out"] == 1
