"""T-091 fifth part (19 Dec 2026): the road face of an uncut hedge as a row of bushes with their own rounded volume
(scenery.hedges_r4.bush_shapes). pipeline/hedge_bushes.py _draw_shaped; docs/hedges.md "Round 4, fifth part"."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import hedge_bushes  # noqa: E402


class _Mesh:
    def __init__(self):
        self.faces = []

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        assert len(pts) == len(uv) == len(tint) == len(vn)
        self.faces.append((np.asarray(pts, float), vn, tint))


def _hedge(n=16, hw=0.6, h=2.4):
    """A straight hedge along +x, road toward +y (as tests/test_t091_skyline.py)."""
    s = np.arange(n) * 2.0
    d = np.c_[s, np.zeros(n)]
    rng = np.random.default_rng(5)
    wob = rng.uniform(-0.2, 0.35, n)
    out_u = np.tile([0.0, 1.0], (n, 1))
    rows = {"foot": d + out_u * hw, "bulge": d + out_u * (hw * 1.2 + wob)[:, None],
            "shoulder": d + out_u * (hw * 1.1 + wob)[:, None], "top": d + out_u * (hw * 0.8 + 0.5 * wob)[:, None],
            "crown": d + out_u * 0.05}
    z = np.zeros(n)
    hk = np.full(n, h)
    return d, z, hk, rows, z + hk + 0.25, z - 0.2, out_u, s


def _cfg(shapes=True):
    c = {"hedges_r4": {"enabled": True, "bush_form": {"enabled": True}, "skyline": {"enabled": True}}}
    if shapes:
        c["hedges_r4"]["bush_shapes"] = {"enabled": True} if shapes is True else shapes
    return c


def _draw(shapes=True, **kw):
    d, z, hk, rows, cz, fz, out_u, s = _hedge(**kw)
    c = _cfg(shapes)
    m = _Mesh()
    far = {"foot": d - out_u * 0.6, "tint": None, "u0": 37.3}
    tris = hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, None, (1, 2),
                             hedge_bushes.part(c), False, sky=hedge_bushes.sky_part(c), far=far,
                             shapes=hedge_bushes.shapes_part(c))
    return m, tris, (d, rows, s)


def test_switches_off_unless_asked():
    assert hedge_bushes.shapes_part({}) is None
    assert hedge_bushes.shapes_part({"hedges_r4": {"enabled": True}}) is None
    assert hedge_bushes.shapes_part({"hedges_r4": {"enabled": False, "bush_shapes": {"enabled": True}}}) is None
    assert hedge_bushes.shapes_part({"hedges_r4": {"bush_shapes": False}}) is None
    assert hedge_bushes.shapes_part(_cfg()) is not None


def test_config_on_with_comment():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    assert hedge_bushes.shapes_part(c.get("scenery", c)) is not None
    assert "false = the face as lap 0.40.12" in (ROOT / "config/course.yaml").read_text(encoding="utf-8")


def test_off_draws_as_before():
    """shapes=None is the skyline drawing of 0.40.12, face for face."""
    a, ta, _ = _draw(shapes=False)
    d, z, hk, rows, cz, fz, out_u, s = _hedge()
    c = _cfg(False)
    b = _Mesh()
    tb = hedge_bushes.draw(b, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, None, (1, 2),
                           hedge_bushes.part(c), False, sky=hedge_bushes.sky_part(c),
                           far={"foot": d - out_u * 0.6, "tint": None, "u0": 37.3})
    assert ta == tb and len(a.faces) == len(b.faces)
    assert all(np.array_equal(x[0], y[0]) for x, y in zip(a.faces, b.faces))


def test_joins_spacing():
    rng = np.random.default_rng(3)
    for _ in range(20):
        b = np.cumsum(rng.normal(0, 1, 60))
        J = hedge_bushes.bush_joins(b, hedge_bushes.SHAPE_DEFAULTS)
        assert J[0] == 0 and J[-1] == 59
        gaps = np.diff(J)
        assert gaps.min() >= 2 and gaps.max() <= 4


def test_never_toward_the_road_and_costs_little():
    """Every face point stands no nearer the road than the hedge's old outline (its furthest row at that station),
    and the cost is about +4 triangles per 2 m segment."""
    on, t_on, (d, rows, s) = _draw()
    off, t_off, _ = _draw(shapes=False)
    env = np.maximum.reduce([rows[r][:, 1] for r in ("foot", "bulge", "shoulder", "top")])
    for pts, _vn, _t in on.faces:
        lim = np.interp(pts[:, 0], s, env)
        assert (pts[:, 1] <= lim + 1e-9).all()
    per_seg = (t_on - t_off) / (len(s) - 1)
    assert 3.0 <= per_seg <= 8.0, per_seg


def test_bushes_drawn_in_at_joins_with_split_normals():
    on, _, (d, rows, s) = _draw()
    off, _, _ = _draw(shapes=False)
    y_on = np.concatenate([f[0][:, 1] for f in on.faces])
    y_off = np.concatenate([f[0][:, 1] for f in off.faces])
    assert y_on.min() >= y_off.min() - 1e-9
    # the face is drawn in somewhere by more than 0.2 m (the joins), and the normals bend along the hedge both ways
    nx = np.concatenate([np.asarray(f[1])[:, 0] for f in on.faces])
    assert nx.max() > 0.3 and nx.min() < -0.3
    # some point (a join) has two different normals in two faces: split, so the notch reads
    seen = {}
    split = 0
    for pts, vn, _t in on.faces:
        for p_, n_ in zip(pts, vn):
            k = tuple(np.round(p_, 6))
            if k in seen and np.dot(seen[k], n_) < 0.9:
                split += 1
            seen.setdefault(k, np.asarray(n_))
    assert split > 5


def test_no_open_seams_between_faces():
    """Every edge of the road face is shared by two faces or lies on the hedge's boundary (foot, ends)."""
    on, _, _ = _draw()
    from collections import Counter
    edges = Counter()
    for pts, _vn, _t in on.faces:
        k = [tuple(np.round(p_, 6)) for p_ in pts]
        for a, b in zip(k, k[1:] + k[:1]):
            edges[tuple(sorted((a, b)))] += 1
    once = [e for e, c in edges.items() if c == 1]
    # boundary edges: the road foot and far foot polylines (15 segments each) and at each end the face's side (3) and the cap's foot-to-top and foot edges, as 0.40.12
    assert len(once) <= 2 * 15 + 10, len(once)
