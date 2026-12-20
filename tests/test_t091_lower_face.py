"""T-091 sixth part (19 Dec 2026): the lower face of a shaped hedge without panels (scenery.hedges_r4.lower_face).
pipeline/hedge_bushes.py _lower_rows; the sprays in scenery._wall; docs/hedges.md "Round 4, sixth part"."""
import sys
from collections import Counter, defaultdict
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
        self.faces.append((np.asarray(pts, float), np.asarray(vn, float), np.asarray(tint, float)))


def _hedge(n=16, hw=0.6, h=2.4):
    """A straight hedge along +x, road toward +y (as tests/test_t091_bush_shapes.py)."""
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


def _cfg(lower=True):
    c = {"hedges_r4": {"enabled": True, "bush_form": {"enabled": True}, "skyline": {"enabled": True},
                       "bush_light": {"enabled": True}, "bush_shapes": {"enabled": True}}}
    if lower:
        c["hedges_r4"]["lower_face"] = {"enabled": True} if lower is True else lower
    return c


def _draw(lower=True, **kw):
    d, z, hk, rows, cz, fz, out_u, s = _hedge(**kw)
    c = _cfg(lower)
    m = _Mesh()
    far = {"foot": d - out_u * 0.6, "tint": None, "u0": 37.3}
    cols = np.full((len(d), 5, 3), 0.7)
    tris = hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, cols, (1, 2),
                             hedge_bushes.part(c), False, sky=hedge_bushes.sky_part(c), far=far,
                             light=hedge_bushes.light_part(c), shapes=hedge_bushes.shapes_part(c),
                             lower=hedge_bushes.lower_part(c))
    return m, tris, (d, z, hk, rows, s)


def test_switches_off_unless_asked():
    assert hedge_bushes.lower_part({}) is None
    assert hedge_bushes.lower_part({"hedges_r4": {"enabled": True}}) is None
    assert hedge_bushes.lower_part({"hedges_r4": {"enabled": False, "lower_face": {"enabled": True}}}) is None
    assert hedge_bushes.lower_part({"hedges_r4": {"lower_face": False}}) is None
    assert hedge_bushes.lower_part(_cfg()) is not None


def test_config_on_with_comment():
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    c = yaml.safe_load(text)
    assert hedge_bushes.lower_part(c.get("scenery", c)) is not None
    assert "false = the lower face and sprays as lap 0.40.16's base" in text


def test_off_draws_as_the_fifth_part():
    """lower=None is the bush_shapes drawing, face for face."""
    a, ta, _ = _draw(lower=False)
    d, z, hk, rows, cz, fz, out_u, s = _hedge()
    c = _cfg(False)
    b = _Mesh()
    tb = hedge_bushes.draw(b, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, np.full((len(d), 5, 3), 0.7),
                           (1, 2), hedge_bushes.part(c), False, sky=hedge_bushes.sky_part(c),
                           far={"foot": d - out_u * 0.6, "tint": None, "u0": 37.3}, light=hedge_bushes.light_part(c),
                           shapes=hedge_bushes.shapes_part(c))
    assert ta == tb and len(a.faces) == len(b.faces)
    assert all(np.array_equal(x[0], y[0]) and np.array_equal(x[1], y[1]) for x, y in zip(a.faces, b.faces))


def test_never_toward_the_road_and_costs_two_triangles_a_segment():
    on, t_on, (d, z, hk, rows, s) = _draw()
    off, t_off, _ = _draw(lower=False)
    env = np.maximum.reduce([rows[r][:, 1] for r in ("foot", "bulge", "shoulder", "top")])
    for pts, _vn, _t in on.faces:
        assert (pts[:, 1] <= np.interp(pts[:, 0], s, env) + 1e-9).all()
    assert (t_on - t_off) == 2 * (len(s) - 1)
    # the face is drawn in somewhere by more than 0.1 m below the shoulder (relief), never out
    low_on = np.concatenate([f[0][f[0][:, 2] < 0.6 * hk[0]] for f in on.faces if (f[0][:, 2] < 0.6 * hk[0]).any()])
    lim = np.interp(low_on[:, 0], s, env)
    assert (lim - low_on[:, 1]).max() > 0.1


def test_no_seam_below_the_shoulder():
    """A foot or bulge point carries one normal and one colour in every face that uses it (the panels' vertical
    seams were the polygon's bush choosing them). The two end caps keep their own."""
    on, _, (d, z, hk, rows, s) = _draw()
    off, _, _ = _draw(lower=False)

    def split_count(m):
        seen = defaultdict(list)
        for pts, vn, tint in m.faces:
            for p_, n_, c_ in zip(pts, vn, tint):
                if p_[2] < 0.6 * hk[0] and p_[1] > 0.3 and 0.1 < p_[0] < s[-1] - 0.1:   # foot and bulge, not the end caps
                    seen[tuple(np.round(p_, 6))].append((n_, c_))
        bad = 0
        for v in seen.values():
            n0, c0 = v[0]
            bad += any(np.dot(n0, n_) < 0.999 or np.abs(c0 - c_).max() > 1e-6 for n_, c_ in v[1:])
        return bad, len(seen)
    b_on, n_on = split_count(on)
    b_off, _ = split_count(off)
    assert b_off > 0                 # the fifth part split them (the measured cause)
    assert b_on == 0 and n_on > 20


def test_lower_normals_out_of_the_sky():
    """The foot's and bulge's shading normals lean less to the sky than bush_light's (up 0.65)."""
    on, _, (d, z, hk, rows, s) = _draw()
    off, _, _ = _draw(lower=False)

    def mean_up(m):
        v = [n_[2] for pts, vn, _ in m.faces for p_, n_ in zip(pts, vn) if p_[2] < 0.6 * hk[0] and p_[1] > 0.3]
        return float(np.mean(v))
    assert mean_up(on) < mean_up(off) - 0.1
    assert mean_up(on) < 0.35


def test_no_open_seams_between_faces():
    on, _, _ = _draw()
    edges = Counter()
    for pts, _vn, _t in on.faces:
        k = [tuple(np.round(p_, 6)) for p_ in pts]
        for a, b in zip(k, k[1:] + k[:1]):
            edges[tuple(sorted((a, b)))] += 1
    once = [e for e, c in edges.items() if c == 1]
    assert len(once) <= 2 * 15 + 10, len(once)
