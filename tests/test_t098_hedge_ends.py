"""T-098: hedges_r4.mouth_cut - a hedge's line stops where it crosses junction tarmac well back from the course."""
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import hedges_r4  # noqa: E402

P = {"enabled": True, "beyond_m": 4.0, "step_m": 0.5, "min_piece_m": 1.0}


def far(e, n):
    return np.full(len(np.atleast_1d(e)), 10.0)


def test_nothing_cut_returns_none():
    d = np.array([[0.0, 0.0], [20.0, 0.0]])
    assert hedges_r4.cut_pieces(d, lambda e, n: np.zeros(len(e), bool), far, P) is None


def test_line_cut_at_the_tarmac():
    d = np.array([[0.0, 0.0], [20.0, 0.0]])
    pcs = hedges_r4.cut_pieces(d, lambda e, n: (e > 8.0) & (e < 12.0), far, P)
    assert len(pcs) == 2
    assert pcs[0][:, 0].max() <= 8.0 and pcs[1][:, 0].min() >= 12.0
    assert pcs[0][0, 0] == 0.0 and pcs[1][-1, 0] == 20.0


def test_near_the_course_not_cut():
    """Within beyond_m of the course's edge the mouth rows decide (a film hedge may run into a bellmouth)."""
    d = np.array([[0.0, 0.0], [20.0, 0.0]])
    near = lambda e, n: np.full(len(e), 2.0)  # noqa: E731
    assert hedges_r4.cut_pieces(d, lambda e, n: np.ones(len(e), bool), near, P) is None


def test_short_pieces_dropped_and_all_on_tarmac_empty():
    d = np.array([[0.0, 0.0], [20.0, 0.0]])
    pcs = hedges_r4.cut_pieces(d, lambda e, n: e > 0.6, far, P)
    assert pcs == []


def test_switch_in_config_and_off():
    c = yaml.safe_load((Path(__file__).resolve().parents[1] / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert hedges_r4.part(c, "mouth_cut") is not None
    off = {"hedges_r4": {**c["hedges_r4"], "mouth_cut": {"enabled": False}}}
    assert hedges_r4.part(off, "mouth_cut") is None
    assert hedges_r4.part({"hedges_r4": {"enabled": False}}, "mouth_cut") is None
