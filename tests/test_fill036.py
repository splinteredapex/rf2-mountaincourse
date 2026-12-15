"""Fill-rate switches (0.36): card hull cuts, deep crowns and clusters, thin far hedge lines; alpha_cost bands."""
import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import trees  # noqa: E402


class _Mesh:
    def __init__(self):
        self.faces = []

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        self.faces.append((np.asarray(pts, float), uv, tint, vn))


def _area(poly):
    x, y = poly[:, 0], poly[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def test_card_outline_cuts_corners_counter_clockwise():
    box = (0.1, 0.0, 0.9, 1.0)
    assert trees.card_outline(box) == [(0.1, 0.0), (0.9, 0.0), (0.9, 1.0), (0.1, 1.0)]
    out = trees.card_outline(box, [("tl", 0.2, 0.3), ("br", 0.1, 0.1)])
    assert len(out) == 6
    p = np.array(out)
    # counter-clockwise (positive signed area) and the cut triangles gone
    signed = 0.5 * (np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1)))
    assert signed > 0
    assert np.isclose(_area(p), 0.8 - 0.2 * 0.3 / 2 - 0.1 * 0.1 / 2)


def test_hull_card_keeps_the_uv_mapping_and_mirrors():
    rect = trees.crown_rect("sycamore", 0)
    i = trees.CROWN_CELL[("sycamore", 0)]
    trees.TRIM.clear()
    trees.CUTS.clear()
    trees.TRIM["veg_crowns"] = {i: (0.1, 0.0, 0.9, 1.0)}
    trees.CUTS["veg_crowns"] = {i: {"tl": (0.2, 0.3, 0.03), "br": (0.1, 0.1, 0.005), "bl": (0.05, 0.05, 0.00125)}}
    old = trees.HULL[0]
    try:
        trees.HULL[0] = 2
        cuts = trees._cuts_of("veg_crowns", rect, trees.CROWN_GX, trees.CROWN_GY)
        assert [c[0] for c in cuts] == ["tl", "br"]                 # the two largest
        mc = trees._cuts_of("veg_crowns", trees._mirrored(rect), trees.CROWN_GX, trees.CROWN_GY)
        assert [c[0] for c in mc] == ["tr", "bl"]                   # left and right swap on a mirrored drawing
        m = _Mesh()
        P = lambda e, n, z: np.array([e, n, z])                     # noqa: E731
        trim = trees._trim_of("veg_crowns", rect, trees.CROWN_GX, trees.CROWN_GY)
        trees._card(m, P, (0, 0, 0), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 4.0, 6.0, rect, trim=trim, cuts=cuts)
        assert len(m.faces) == 2 and all(len(f[0]) == 6 for f in m.faces)   # both sides, six corners each
        pts, uv = m.faces[0][0], np.asarray(m.faces[0][1])
        for q, u in zip(pts, uv):                                   # UV still bilinear over the full card
            fx, fy = (q[0] + 2.0) / 4.0, q[2] / 6.0
            want = (rect[0] + (rect[2] - rect[0]) * fx, rect[1] + (rect[3] - rect[1]) * fy)
            assert np.allclose(u, want)
        trees.HULL[0] = 0
        assert trees._cuts_of("veg_crowns", rect, trees.CROWN_GX, trees.CROWN_GY) is None
    finally:
        trees.HULL[0] = old
        trees.TRIM.clear()
        trees.CUTS.clear()


def test_atlas_trim_file_has_cuts_inside_the_boxes():
    d = json.loads((ROOT / "data/atlas_trim.json").read_text(encoding="utf-8"))["atlases"]
    for name, a in d.items():
        assert set(a["cuts"]) == set(a["cells"]), name
        for k, cuts in a["cuts"].items():
            fx0, fy0, fx1, fy1 = a["cells"][k]
            for corner, (lx, ly, area) in cuts.items():
                assert corner in ("bl", "br", "tl", "tr")
                assert 0 <= lx <= (fx1 - fx0) / 2 + 1e-6 and 0 <= ly <= (fy1 - fy0) / 2 + 1e-6
                assert np.isclose(area, lx * ly / 2, atol=2e-4)


def _crown(cards=3, keep=None, seed=3):
    far, near = _Mesh(), _Mesh()
    rng = np.random.default_rng(seed)
    P = lambda e, n, z: np.array([e, n, z])                         # noqa: E731
    trees.crown_cards(far, near, P, rng, "sycamore", 0.0, 0.0, 0.0, 12.0, 4.0, 4.0, 12.0, clusters=6, cards=cards,
                      keep_clusters=keep)
    return far, near, rng.random()


def test_deep_crowns_and_clusters_draw_the_same_random_numbers():
    f3, n6, after3 = _crown()
    f2, n2, after2 = _crown(cards=2, keep=2)
    assert after3 == after2                       # nothing else in the scenery moves when the switches are turned
    assert len(f3.faces) == 6 and len(f2.faces) == 4                  # double-sided cards: 3 -> 2
    assert len(n6.faces) == 12 and len(n2.faces) == 4
    # the two cards stand at right angles
    d0 = f2.faces[0][0][1] - f2.faces[0][0][0]
    d1 = f2.faces[2][0][1] - f2.faces[2][0][0]
    assert abs(np.dot(d0[:2], d1[:2])) < 1e-6 * np.linalg.norm(d0) * np.linalg.norm(d1) + 1e-9


def test_fill_rate_switches_in_config():
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    fr = sc["scenery"]["fill_rate"]
    assert fr["card_hull"]["enabled"] in (True, False) and fr["card_hull"]["corners"] in (1, 2, 3, 4)
    assert fr["deep_crowns"]["enabled"] is False and fr["deep_clusters"]["enabled"] is False   # lossy: off by default
    assert sc["horizon"]["hedge_lines"]["enabled"] is True


def test_hedge_lines_are_thin_walls():
    import horizon
    out = horizon.Out()
    mask = np.zeros((6, 6), bool)
    lines = np.zeros((6, 6), bool)
    lines[2, 1:5] = True                         # a line of four cells running north ([east, north] cells)
    top = np.full((6, 6), 3.0)
    ground = lambda e, n: np.zeros(np.shape(e))  # noqa: E731
    soft = {"tint": lambda e, n: np.ones((np.size(e), 3)), "line": {"width_m": 1.6, "crown_k": 0.25}}
    n = horizon.shell(out, "FarHedges", "far_treeline", 0.0, 0.0, 7.5, mask, top, ground, 1000.0, (0.0, 0.0, 0.0),
                      soft=soft, lines=lines)
    assert n == 1
    _, _, v, uv, faces, col, _ = out.objects[0]
    xs = v[:, 0]
    assert xs.min() > 2 * 7.5 + 3.75 - 0.8 - 0.3 * 7.5 and xs.max() < 2 * 7.5 + 3.75 + 0.8 + 0.3 * 7.5   # about 1.6 m wide
    assert len(faces) == 3 * 5 + 2               # three pieces of five quads, a cap at each end of the line
    assert v[:, 2].max() <= 3.0 * 1.15 * 1.25 + 0.3 + 1e-6


def test_alpha_cost_reads_only_the_kinds_asked(tmp_path):
    import alpha_cost
    p = tmp_path / "scenery_s01.obj"
    p.write_text("o Trees_001_veg_crowns\nv 0 0 0\nv 1 0 0\nv 1 1 0\nusemtl veg_crowns\nf 1 2 3\n"
                 "o Walls_001_stone\nv 0 0 1\nv 1 0 1\nv 1 1 1\nusemtl stone\nf 4 5 6\n", encoding="utf-8")
    objs = alpha_cost.read_objs([p], {"Trees"})
    assert list(objs) == ["Trees_001_veg_crowns"]
    V, faces = objs["Trees_001_veg_crowns"]
    assert faces == [("veg_crowns", [0, 1, 2])] and len(V) == 6
