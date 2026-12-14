"""tools/film_check.cell_heights: a wall with coping stones reads its real height (review-v0.23.0 plan item 3)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import film_check  # noqa: E402


def _w03_cell(group="wallc", seed=3):
    """One 10 m cell of W03 (data/mountain_white_walls.csv: 0.95 m, round coping 0.30 m) as pipeline/mountain_walls.py
    draws it: the body's faces 0.6 m off the edge, sunk 0.25 m, battered 0.05 m, 0.5 m wide; then about 40 coping
    stones of 30 vertices each on its top, inset from the face."""
    rng = np.random.default_rng(seed)
    o, z = [], []
    body_top = 0.95 - 0.30
    for _ in range(6):                                  # vertices every 2 m: road face, back face, top
        o += [0.6, 0.65, 1.1, 1.08]
        z += [-0.25, body_top, -0.25, body_top]
    for _ in range(40):                                 # the stones: a dense cloud between the body top and the coping top
        o += list(rng.uniform(0.6 + 0.05 + 0.02, 1.08 - 0.02, 30))
        z += list(rng.uniform(body_top - 0.03, body_top + 0.30 * rng.uniform(0.75, 1.2), 30))
    return np.array([group] * len(o)), np.array(o), np.array(z)


def test_coped_wall_reads_its_height():
    g, o, z = _w03_cell()
    h, o0 = film_check.cell_heights(g, o, z)["wall"]
    assert 0.8 <= h <= 1.05, h                          # stands 0.8-0.95 m over the verge (0.1-0.3 m before the fix)
    assert o0 == 0.6


def test_plain_wall_measure_unchanged():
    # a plain wall (no coping stones): the road-side half's 5th percentile, as before
    o = np.array([0.5, 0.5, 0.9, 0.9] * 6)
    z = np.array([-0.2, 1.0, -0.2, 1.0] * 6)
    g = np.array(["wall"] * len(o))
    h, _ = film_check.cell_heights(g, o, z)["wall"]
    assert abs(h - 1.0) < 0.05
