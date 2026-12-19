"""T-108 follow-up: a map bridge's parapet stops at a junction mouth on its side (scenery.bridge_parapet_mouth_cut)."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import landmarks  # noqa: E402


class _Sc:
    def __init__(self, mouth_rows, col):
        self.st = np.arange(0.0, 100.0)
        self._jm = np.zeros((100, 2), bool)
        self._jm[mouth_rows, col] = True
        self.stats = {}

    def junctions(self):
        return self._jm


def _pieces(sc, rows, side):
    lm = landmarks.Landmarks.__new__(landmarks.Landmarks)
    lm.sc = sc
    return lm._mouth_pieces(np.asarray(rows), side, "test")


def test_parapet_stops_at_the_mouth_on_its_side():
    sc = _Sc(range(50, 61), 1)                       # a mouth on the right, rows 50-60
    out = _pieces(sc, range(40, 66), -1.0)           # right-hand parapet 40-65
    assert [(int(p[0]), int(p[-1])) for p in out] == [(40, 49), (61, 65)]
    assert sc.stats["bridge_parapet_mouth_cuts"] == 1
    assert sc.parapet_cuts == [("test", "R", 50.0, 60.0)]


def test_other_side_and_no_mouth_untouched():
    sc = _Sc(range(50, 61), 1)
    rows = np.arange(40, 66)
    out = _pieces(sc, rows, 1.0)                     # the left parapet: the mouth is on the right
    assert len(out) == 1 and (out[0] == rows).all()
    assert "bridge_parapet_mouth_cuts" not in sc.stats


def test_short_remnant_dropped():
    sc = _Sc(range(41, 60), 0)
    out = _pieces(sc, range(40, 62), 1.0)            # one row before the mouth: dropped; 60-61 kept
    assert [(int(p[0]), int(p[-1])) for p in out] == [(60, 61)]


def test_switch_on_and_exempt_styles_keep_runs_or_flare():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    assert c["scenery"]["bridge_parapet_mouth_cut"] is True
    lm = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))
    br = next(v for k, v in _walk(lm) if k == "styles" and isinstance(v, list) and any("station_ref" in x for x in v))
    # Ballaugh (both sides from runs, flared) and Kirk Michael's right are drawn from explicit runs: never cut
    bal = [s for s in br if s.get("station_ref") == 27496 and s.get("switch")]
    assert bal and all(s.get("runs", {}).get("L") and s.get("runs", {}).get("R") for s in bal)
    km = [s for s in br if s.get("station_ref") == 21943 and s.get("runs")]
    assert km and km[0]["runs"]["R"] == [21939, 21945]


def _walk(d):
    if isinstance(d, dict):
        for k, v in d.items():
            yield k, v
            yield from _walk(v)
    elif isinstance(d, list):
        for v in d:
            yield from _walk(v)
