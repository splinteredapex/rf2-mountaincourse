"""T-074 (scenery.crown_open): crowns read as interlocking slats in the game (Chris's drive of 0.39.1).

The fault, from his stills and the 0.39.1 crown atlas: near-solid broadleaf drawings (0.82-0.90 of their outline), drawings
cut straight by their cell, and crossed cards lit and tinted each on its own, so a straight step in tone shows where two
cards cross. These tests hold the three parts of the fix and the switch that restores 0.39.1."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))

import leafart  # noqa: E402
import normals  # noqa: E402
import trees  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


@pytest.fixture
def leaf_state():
    saved = (trees.LEAF_ART, trees.ATLAS_SCALE, leafart.FORM_V2[0], leafart.FORM_V3[0], leafart.CONIFER_V2[0],
             leafart.OPEN[0], dict(leafart.OPEN_K), trees.CROWN_ROUND[0], trees.CROWN_HUE[0])
    yield
    (trees.LEAF_ART, trees.ATLAS_SCALE, leafart.FORM_V2[0], leafart.FORM_V3[0], leafart.CONIFER_V2[0], leafart.OPEN[0]) = saved[:6]
    leafart.OPEN_K.clear(); leafart.OPEN_K.update(saved[6])
    trees.CROWN_ROUND[0], trees.CROWN_HUE[0] = saved[7], saved[8]


def test_switch_is_on_and_names_its_trim_file():
    co = CFG["scenery"]["crown_open"]
    assert co["enabled"] is True
    assert trees.trim_file(CFG["scenery"]) == co["trim_file"] == "data/atlas_trim_open.json"
    off = dict(CFG["scenery"], crown_open=dict(co, enabled=False))
    assert trees.trim_file(off) == "data/atlas_trim.json"


def test_leaf_border_drops_whole_leaves_at_the_cells_edge():
    cv = leafart.Canvas(64, 64)
    cv.ids = np.zeros((64, 64), int)
    cv.cov[30:34, 1:12] = 1                      # leaf 1 reaches the left edge
    cv.ids[30:34, 1:12] = 1
    cv.cov[20:24, 25:35] = 1                     # leaf 2 in the middle
    cv.ids[20:24, 25:35] = 2
    dropped = leafart.leaf_border(cv, 0.03, pad=0.0)
    assert dropped == 44                          # all of leaf 1, not only its texels in the band
    assert cv.cov[30:34, 1:12].sum() == 0 and cv.cov[20:24, 25:35].sum() == 40


def _crossing_normals(round_k):
    """Shading normals of two crown cards crossing at 90 degrees, at a point on their common line (the crown's axis,
    half-way up), on the faces a viewer at 45 degrees between them sees."""
    up = np.array([0.0, 0.0, 1.0])
    out = []
    for a in (0.0, np.pi / 2):
        right = np.array([np.cos(a), np.sin(a), 0.0])
        face = np.cross(right, up)
        if np.dot(face, [1.0, 1.0, 0.0]) < 0:
            face = -face
        q = np.array([0.0, 0.0, 6.0]) + np.array([1.0, 1.0, 0.0]) / np.sqrt(2) * 0.5   # just off the axis, toward the eye
        out.append(normals.card_normal([q], (0.0, 0.0, 6.0), 0.45, face, round_k)[0])
    return out


def test_crossed_cards_agree_where_they_cross_with_crown_round():
    a0, b0 = _crossing_normals(None)              # scenery.card_round (0.45): each card lit by its own face
    k = CFG["scenery"]["crown_open"]["card_round"]
    a1, b1 = _crossing_normals(k)
    ang0 = np.degrees(np.arccos(np.clip(np.dot(a0, b0), -1, 1)))
    ang1 = np.degrees(np.arccos(np.clip(np.dot(a1, b1), -1, 1)))
    assert ang1 < 0.4 * ang0, (ang0, ang1)                       # 0.39.1: 64 degrees apart; 3.0: 22


class _Mesh:
    def __init__(self):
        self.tints, self.vn = [], []

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        self.tints.append(tint)
        self.vn.append(vn)


def _crown(hue, round_k):
    far = _Mesh()
    P = lambda e, n, z: np.array([e, n, z])  # noqa: E731
    nr = {"rng": np.random.default_rng(1), "tint": (0.9, 0.9, 0.85), "shade": (0.7, 1.0), "hue_card": 0.05}
    trees.CROWN_HUE[0], trees.CROWN_ROUND[0] = hue, round_k
    trees.crown_cards(far, None, P, np.random.default_rng(2), "oak", 0, 0, 0, 10, 4, 3, 10, near=nr)
    return far


def test_one_hue_per_crown_and_the_same_draws(leaf_state):
    per_card = _crown(True, None)
    one = _crown(False, 1.2)
    assert len(per_card.tints) == len(one.tints) == 6               # three cards, two faces each: nothing added
    assert len({t[2] for t in per_card.tints}) > 1                   # 0.39.1: each card its own hue
    assert len({t[2] for t in one.tints}) == 1                       # one hue per crown (top corner of every face)
    assert len({t[0] for t in one.tints}) == 1


def _draw_cell(species, variant, on, n=512):
    leafart.FORM_V2[0] = True
    leafart.FORM_V3[0] = True
    leafart.OPEN[0] = on
    rng = np.random.default_rng(7 * 1000 + list(trees.SPECIES).index(species))
    if variant:
        rng = np.random.default_rng(rng.integers(1 << 30) + 77)
    rgb, cov = leafart.crown(species, trees.SPECIES[species], rng, n, variant, trees.BARK_PX.get(species, (62, 52, 44)))
    p = int(round(trees.PAD * n))
    cov[:p], cov[-p:], cov[:, :p], cov[:, -p:] = 0, 0, 0, 0
    return cov > 0.5, p


def _fill_in_hull(m):
    from scipy.spatial import ConvexHull
    ys, xs = np.nonzero(m[::2, ::2])
    return m[::2, ::2].sum() / ConvexHull(np.c_[xs, ys]).volume


@pytest.mark.parametrize("species,variant", [("hawthorn", 1), ("sycamore", 1), ("oak", 0)])
def test_open_drawings_are_not_cut_by_their_cell_and_are_more_open(leaf_state, species, variant):
    """hawthorn's and sycamore's woodland-edge drawings were cut straight by the cell's side in 0.39.1 (341 and 139 of
    1,024 rows); oak's first drawing filled 0.88 of its outline."""
    if not leafart.have_photos():
        pytest.skip("leaf scans not on this machine")
    leafart.OPEN_K.update({k: float(v) for k, v in CFG["scenery"]["crown_open"].items()
                           if k in ("gap", "gap_max", "interior", "border")})
    off, p = _draw_cell(species, variant, False)
    on, _ = _draw_cell(species, variant, True)
    n = on.shape[0]
    cut_on = on[:, p].sum() + on[:, n - p - 1].sum() + on[p, :].sum() + on[n - p - 1, :].sum()
    assert cut_on == 0
    assert _fill_in_hull(on) < _fill_in_hull(off) - 0.02


def test_open_trim_file_holds_the_open_drawings(leaf_state):
    """data/atlas_trim_open.json is measured from the open drawings (tools/atlas_trim.py --draw with crown_open on)."""
    if not leafart.have_photos():
        pytest.skip("leaf scans not on this machine")
    import atlas_trim
    import texbudget
    import textures
    have = json.loads((ROOT / "data/atlas_trim_open.json").read_text(encoding="utf-8"))["atlases"]["veg_crowns"]
    textures.leaf_settings(texbudget.load()["settings"], ROOT / "config/course.yaml")    # as the build draws them
    assert leafart.OPEN[0]
    cells = {trees.CROWN_CELL[("hawthorn", 1)], trees.CROWN_CELL[("oak", 0)]}
    al = trees.atlas("crowns", only=cells)[..., 3] * 255.0
    assert not atlas_trim.check_alpha("veg_crowns", al, have, cells=cells)


def test_open_woodland_edge_drawing_keeps_leaves_near_its_foot(leaf_state):
    """T-015's woodland-edge drawing has leaves to the card's foot; the open drawing leaves only the border band clear."""
    if not leafart.have_photos():
        pytest.skip("leaf scans not on this machine")
    leafart.OPEN_K.update({k: float(v) for k, v in CFG["scenery"]["crown_open"].items()
                           if k in ("gap", "gap_max", "interior", "border")})
    for name in ("oak", "sycamore", "beech"):
        on, _ = _draw_cell(name, 1, True, n=256)
        n = on.shape[0]
        assert float(on[int(n * 0.80):int(n * 0.95)].mean()) > 0.2, name
