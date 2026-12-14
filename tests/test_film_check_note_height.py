"""tools/film_check.note_height: the height a film note states for the edge itself (review-v0.29.0 finding 4)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import film_check  # noqa: E402

nh = film_check.note_height


def test_verge_and_pavement_widths_are_not_heights():
    assert nh("hawthorn and bramble hedge with grass verge ~3 m; fence wire behind in places", "hedge") is None
    assert nh("tall hedge and trees on a wide grass verge ~4 m; Monster green lamp post at 3545", "hedge") is None
    assert nh("tall hedge and shrubs, trees (copper beech, ash), pavement ~1.5 m", "hedge") is None
    assert nh("rough hedge and bramble on bank, grass verge ~0.5 m", "hedge") is None
    assert nh("tall leafy hedge with ivy, verge ~1.5 m", "hedge") is None


def test_a_range_is_kept_as_a_range():
    assert nh("dense dark conifer hedge 3-5 m tall at grass verge", "hedge") == (3.0, 5.0)
    assert nh("very tall trimmed hedge about 2.5 to 3 m with trees over", "hedge") == (2.5, 3.0)
    assert nh("thorn/ash hedgerow ~2.5-3 m, fields visible through it; grass verge 3-4 m", "hedge") == (2.5, 3.0)


def test_a_fence_on_a_bank_is_not_the_bank():
    n = "steep grass bank; grey close-board timber fence about 1.8 m on top and tall clipped conifer hedge behind"
    assert nh(n, "bank") is None


def test_edge_heights_still_read():
    assert nh("dense clipped privet/green hedge ~2 m at pavement edge", "hedge") == (2.0, 2.0)
    assert nh("steep grass and wildflower bank about 1.5 m", "bank") == (1.5, 1.5)
    assert nh("low rubble stone wall ~0.6 m on a grass verge, tall clipped hedge ~2 m behind", "wall") == (0.6, 0.6)
    assert nh("dense ivy-covered hedge or wall about 1.2 m, trees above", "hedge") == (1.2, 1.2)
    assert nh("hedge 2 m high", "hedge") == (2.0, 2.0)


def test_the_edge_own_noun_wins():
    n = "low stone wall about 0.8 m, clipped hedge about 2 m on top"
    assert nh(n, "hedge") == (2.0, 2.0)
    assert nh(n, "wall") == (0.8, 0.8)


def test_wall_measure_is_the_nearest_wall():
    import numpy as np
    # a 1.3 m road wall 2.0-2.5 m off, and a garden wall 5-6 m back standing 2.8 m over the road (1,720 L in 0.29.0)
    o = np.array([2.0, 2.0, 2.5, 2.5] * 6 + [5.5, 5.5, 6.0, 6.0] * 6)
    z = np.array([-0.2, 1.3, -0.2, 1.3] * 6 + [1.0, 2.8, 1.0, 2.8] * 6)
    g = np.array(["wall"] * len(o))
    h, o0 = film_check.cell_heights(g, o, z)["wall"]
    assert abs(h - 1.3) < 0.05 and o0 == 2.0
