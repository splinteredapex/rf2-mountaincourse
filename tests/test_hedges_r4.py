"""Hedges round 4, first part (T-091, 19 Dec 2026; docs/hedges.md "Round 4, first part"): hedge leaves kept within
0.1 m of the edge line where the road is under 7.5 m wide (edge_keep), and a bank's face seam made ragged and hidden
under growth (bank_seam). Each part behind a switch in scenery.hedges_r4, on by default; off draws as 0.40.1."""
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import hedges_r4  # noqa: E402

PARTS = ("edge_keep", "bank_seam")


def _c():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def test_switches_on_by_default():
    c = _c()
    assert c["hedges_r4"]["enabled"] is True
    for p in PARTS:
        assert c["hedges_r4"][p]["enabled"] is True, p
        assert hedges_r4.part(c, p) is not None, p


def test_parts_off():
    for p in PARTS:
        assert hedges_r4.part({}, p) is None
        assert hedges_r4.part({"hedges_r4": {"enabled": False}}, p) is None
        assert hedges_r4.part({"hedges_r4": {"enabled": True, p: {"enabled": False}}}, p) is None
        assert hedges_r4.part({"hedges_r4": {"enabled": True, p: False}}, p) is None
        assert hedges_r4.part({"hedges_r4": {"enabled": True}}, p) is not None


def test_kept_soft_knee():
    p = hedges_r4.part(_c(), "edge_keep")
    x = np.linspace(-1.0, 1.0, 401)
    narrow = hedges_r4.kept(x, np.full_like(x, 6.7), p)
    assert (narrow <= 0.1 + 1e-9).all()                       # never more than 0.1 m inside on a narrow road
    assert (np.diff(narrow) >= -1e-12).all()                  # monotonic: a mass still stands out of a hollow
    still = x <= 0.1 - float(p["knee_m"])
    assert np.allclose(narrow[still], x[still])               # points with room in front do not move
    wide = hedges_r4.kept(x, np.full_like(x, 8.5), p)
    assert (wide <= 1e-9).all()                               # never over the edge line on a wide road
    assert (hedges_r4.pull(np.array([5.0]), np.array([6.7]), p) <= float(p["max_pull_m"]) + 1e-9).all()


def _road(width, bend=False):
    """A synthetic centreline at 0.5 m: straight along east, or a 60 m radius bend. Returns station_offset, half, tn, te
    and the line's points and unit normals."""
    s = np.arange(0.0, 80.0, 0.5)
    if bend:
        a = s / 60.0
        pe, pn = 60.0 * np.sin(a), 60.0 * (1 - np.cos(a))
    else:
        pe, pn = s, np.zeros_like(s)
    t = np.gradient(np.c_[pe, pn], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    te, tn = t[:, 0], t[:, 1]
    tree = cKDTree(np.c_[pe, pn])

    def station_offset(e, n):
        _, i = tree.query(np.c_[e, n])
        de, dn = e - pe[i], n - pn[i]
        return i, de * -tn[i] + dn * te[i], de * te[i] + dn * tn[i]

    half = np.full(len(s), width / 2.0)
    return station_offset, half, tn, te, np.c_[pe, pn], np.c_[-tn, te]


def _inside(pts, so, half):
    i, o, _ = so(pts[:, 0], pts[:, 1])
    return half[i] - np.abs(o)


def test_no_hedge_vertex_over_the_edge_line_on_a_narrow_road():
    """The acceptance of T-091 part (3): no hedge vertex more than 0.1 m inside the edge line where the road is under
    7.5 m wide. A hedge row at the edge whose bush masses lean 0.05-0.45 m over it (0.40.0 measured 0.16-0.27 m), on a
    straight road and on a bend, both sides."""
    p = hedges_r4.part(_c(), "edge_keep")
    rng = np.random.default_rng(7)
    for width in (6.7, 7.3):
        for bend in (False, True):
            so, half, tn, te, line, nrm = _road(width, bend)
            for side in (1.0, -1.0):
                k = np.arange(20, len(line) - 20, 3)
                over = rng.uniform(-0.3, 0.45, len(k))           # metres inside the edge line before
                pts = line[k] + nrm[k] * (side * (width / 2.0 - over))[:, None]
                assert _inside(pts, so, half).max() > 0.3       # the case is a real overhang
                q, mv = hedges_r4.keep_points(pts, so, half, tn, te, p)
                ins = _inside(q, so, half)
                assert ins.max() <= 0.1 + 1e-6, (width, bend, side, ins.max())
                back = over < 0.1 - float(p["knee_m"]) - 0.02
                assert np.allclose(q[back], pts[back], atol=1e-6)   # the hedge with room in front is not touched
                assert mv <= float(p["max_pull_m"]) + 1e-9


def test_wide_road_keeps_behind_the_edge_line():
    p = hedges_r4.part(_c(), "edge_keep")
    so, half, tn, te, line, nrm = _road(8.5)
    k = np.arange(20, len(line) - 20, 4)
    pts = line[k] + nrm[k] * (4.25 - 0.3)
    q, _ = hedges_r4.keep_points(pts, so, half, tn, te, p)
    assert _inside(q, so, half).max() <= 1e-6


def test_seam_rows_ragged_and_bounded():
    p = hedges_r4.part(_c(), "bank_seam")
    ring = np.full(50, 0.45)
    r = hedges_r4.seam_rows(ring, np.random.default_rng(3), p, lo=0.12, hi=np.full(50, 0.8))
    assert (r >= 0.12).all() and (r <= 0.7 + 1e-9).all()
    assert float(np.abs(np.diff(r)).mean()) > 0.04              # not a level ring any more
    assert abs(float(r.mean()) - 0.45) < 0.05                   # about where it was


def test_scenery_uses_the_switches():
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    for p in PARTS:
        assert f'hedges_r4.part(self.c, "{p}")' in src, p
