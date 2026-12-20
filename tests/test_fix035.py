"""0.35.0 fixes (review-v0.34.0 plan 3-6): switch terms, leaf-card trim, the start-wall head count from the note."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def test_switch_terms():
    import scenery
    c = {"a": True, "b": False}
    assert scenery.switch_on(c, "") and scenery.switch_on(c, None)
    assert scenery.switch_on(c, "a") and not scenery.switch_on(c, "b")
    assert scenery.switch_on(c, "!b") and not scenery.switch_on(c, "!a")
    assert scenery.switch_on(c, "a&!b") and not scenery.switch_on(c, "a&b")
    assert scenery.switch_on(c, "unknown")              # a missing key counts as on


class _Mesh:
    def __init__(self):
        self.faces = []

    def face(self, pts, nrm, uv, tint=None, vn=None):
        self.faces.append((np.array(pts, float), np.array(uv, float), tint, vn))


def test_card_trim_keeps_the_uv_mapping():
    import trees
    P = lambda e, n, z: np.array([e, n, z])             # noqa: E731
    rect = trees.crown_rect("sycamore", 0)
    full, cut = _Mesh(), _Mesh()
    args = (P, (0.0, 0.0, 0.0), np.array([1.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0]), 4.0, 6.0, rect)
    trees._card(full, *args)
    trees._card(cut, *args, trim=(0.1, 0.2, 0.9, 0.95))
    (pf, uf, _, _), (pc, uc, _, _) = full.faces[0], cut.faces[0]
    # the trimmed quad lies inside the full one, and each corner's UV is the full card's UV at that point
    assert pc[:, 0].min() >= pf[:, 0].min() - 1e-9 and pc[:, 0].max() <= pf[:, 0].max() + 1e-9
    assert np.isclose(pc[:, 2].min(), 0.2 * 6.0) and np.isclose(pc[:, 2].max(), 0.95 * 6.0)
    for p, u in zip(pc, uc):
        fx, fy = (p[0] - pf[0, 0]) / 4.0, p[2] / 6.0
        want = np.array([rect[0] + (rect[2] - rect[0]) * fx, rect[1] + (rect[3] - rect[1]) * fy])
        assert np.allclose(u, want)
    # area: 0.8 x 0.75 of the full card
    assert np.isclose((pc[:, 0].max() - pc[:, 0].min()) * (pc[:, 2].max() - pc[:, 2].min()), 0.6 * 24.0)


def test_trim_lookup_mirrors():
    import trees
    rect = trees.crown_rect("sycamore", 0)
    i = trees.CROWN_CELL[("sycamore", 0)]
    trees.TRIM.clear()
    trees.TRIM["veg_crowns"] = {i: (0.1, 0.0, 0.7, 1.0)}
    try:
        assert trees._trim_of("veg_crowns", rect, trees.CROWN_GX, trees.CROWN_GY) == (0.1, 0.0, 0.7, 1.0)
        m = trees._trim_of("veg_crowns", trees._mirrored(rect), trees.CROWN_GX, trees.CROWN_GY)
        assert np.allclose(m, (0.3, 0.0, 0.9, 1.0))
        assert trees._trim_of("veg_clusters", rect, trees.GRID, trees.GRID) is None
    finally:
        trees.TRIM.clear()


def test_atlas_trim_file_covers_both_atlases():
    import json
    d = json.loads((ROOT / "data/atlas_trim.json").read_text(encoding="utf-8"))["atlases"]
    import trees
    assert len(d["veg_crowns"]["cells"]) == len(trees.CROWN_CELL)
    assert len(d["veg_clusters"]["cells"]) == len(trees.CLUSTER_CELL)
    for a in d.values():
        for fx0, fy0, fx1, fy1 in a["cells"].values():
            assert 0.0 <= fx0 < fx1 <= 1.0 and 0.0 <= fy0 < fy1 <= 1.0


def test_start_wall_counts_from_the_note():
    import raceday
    rd = raceday.RaceDay(ROOT)
    fixes = [{"from_m": 30, "to_m": 70, "side": "L", "film": "video_2023", "heads": 100, "enabled": True}]
    by_fix = rd.film_heads(fixes=fixes)
    by_note = rd.film_heads(fixes=fixes, note_first=True)
    # the 2023 row 36-66 L says "about 30" over 30 m: 10 a 10 m cell; the fix would make it 25
    assert np.isclose(by_fix[("L", 4)][0], 25.0)
    assert np.isclose(by_note[("L", 4)][0], 10.0)
