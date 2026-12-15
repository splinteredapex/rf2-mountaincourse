"""pipeline/texgen.strokes draws each blade as a continuous line, not dots (15 Dec 2026, the dotted-blade bug of
docs/textures.md "Faces pass"; config/materials.yaml settings.strokes_solid)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import texgen  # noqa: E402


def _one_blade(solid, length_px=120):
    old = texgen.STROKES_SOLID[0]
    texgen.STROKES_SOLID[0] = solid
    try:
        _, _, cov = texgen.strokes((256, 256), (1.0, 1.0), 1, np.random.default_rng(1), (length_px / 256, length_px / 256),
                                   1, 0.0, texgen.c("808080"), [1.0], bend=0.0)
    finally:
        texgen.STROKES_SOLID[0] = old
    return cov


def _pieces(cov):
    """Runs of the one straight up-and-down blade (angle 0 spread, no bend) along its column, counting round the tile
    (it wraps: a blade may run off the top and on at the bottom)."""
    ys = np.unique(np.nonzero(cov)[0])
    assert len(np.unique(np.nonzero(cov)[1])) == 1        # one column: the blade stands straight up
    gaps = np.diff(np.r_[ys, ys[0] + cov.shape[0]]) > 1    # breaks between consecutive rows, round the tile
    return max(1, int(gaps.sum()))


def test_a_long_blade_is_one_line():
    cov = _one_blade(True)
    assert _pieces(cov) == 1
    assert (cov > 0).sum() >= 110                      # about a pixel for every pixel of its 120 px length


def test_switch_off_keeps_the_old_dotted_blade():
    cov = _one_blade(False)
    assert _pieces(cov) == 10 and (cov > 0).sum() == 10      # 10 samples 13 px apart, as before 15 Dec


def test_grass_grain_is_covered_by_blades_and_normalised():
    texgen.STROKES_SOLID[0] = True
    g = texgen.grass((512, 512), (1, 1), np.random.default_rng(4), length=(0.04, 0.12))
    assert np.allclose(g["rgb"].reshape(-1, 3).mean(0), 1.0, atol=1e-6)
    assert np.isfinite(g["height"]).all()
