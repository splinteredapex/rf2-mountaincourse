"""T-091 part 1: the bush form of the roadside hedges (scenery.hedges_r4.bush_form, pipeline/hedge_bushes.py)."""
import csv
import sys
from pathlib import Path

import numpy as np
import pytest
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


def _hedge(n=12, hw=0.6, h=1.8):
    """A straight hedge along +x, road toward +y, with bush masses and hollows on its road face."""
    s = np.arange(n) * 2.0
    d = np.c_[s, np.zeros(n)]
    rng = np.random.default_rng(3)
    wob = rng.uniform(-0.2, 0.35, n)
    out_u = np.tile([0.0, 1.0], (n, 1))
    rows = {"foot": d + out_u * hw, "bulge": d + out_u * (hw * 1.2 + wob)[:, None],
            "shoulder": d + out_u * (hw * 1.1 + wob)[:, None], "top": d + out_u * (hw * 0.8 + 0.5 * wob)[:, None],
            "crown": d + out_u * 0.05}
    z = np.zeros(n)
    hk = np.full(n, h)
    foot_z = -0.2 - rng.uniform(0.0, 0.5, n)
    return d, z, hk, rows, z + hk + 0.25, foot_z, out_u, s


def _cfg(**kw):
    return {"hedges_r4": {"enabled": True, "bush_form": {"enabled": True, **kw}}}


def test_switch():
    assert hedge_bushes.part({}) is None
    assert hedge_bushes.part({"hedges_r4": {"enabled": True}}) is None
    assert hedge_bushes.part({"hedges_r4": {"enabled": False, "bush_form": {"enabled": True}}}) is None
    assert hedge_bushes.part({"hedges_r4": {"bush_form": False}}) is None
    p = hedge_bushes.part(_cfg())
    assert p is not None and p["form"] == "rows"


def test_config_on_with_comment():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    sc = c.get("scenery", c)
    assert hedge_bushes.part(sc) is not None
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    assert "false = the road face as 0.40.4" in text


@pytest.mark.parametrize("form", ["rows", "lattice"])
def test_same_triangles_as_the_quads_it_replaces(form):
    d, z, hk, rows, cz, fz, out_u, s = _hedge()
    m = _Mesh()
    p = hedge_bushes.part(_cfg(form=form))
    tris = hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, None, (1, 2), p, False)
    n = len(d)
    assert tris == 8 * (n - 1)          # before: four quads (eight triangles) a segment on the road face and crown
    face_tris = sum(len(f[0]) - 2 for f in m.faces)
    assert face_tris == tris


@pytest.mark.parametrize("form", ["rows", "lattice"])
def test_nothing_further_toward_the_road_than_the_old_rows(form):
    """The collision outline (collision.py: the plan footprint of the drawn hedge) cannot grow, and edge_keep's limit
    (applied to the old rows) still holds: no new point stands further out than the furthest old row at its place."""
    d, z, hk, rows, cz, fz, out_u, s = _hedge()
    m = _Mesh()
    p = hedge_bushes.part(_cfg(form=form))
    hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, None, (1, 2), p, False)
    env = np.maximum.reduce([rows[r][:, 1] for r in ("foot", "bulge", "shoulder", "top")])
    for pts, _vn, _t in m.faces:
        lim = np.interp(pts[:, 0], d[:, 0], env)
        assert (pts[:, 1] <= lim + 1e-6).all()


def test_rows_normals_smooth_and_up():
    """form rows: one normal per point and row, shared by the quads that meet there (no facets), lit from above."""
    d, z, hk, rows, cz, fz, out_u, s = _hedge()
    m = _Mesh()
    p = hedge_bushes.part(_cfg())
    hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, None, (1, 2), p, False)
    seen = {}
    for pts, vn, _t in m.faces:
        for q, v in zip(pts, vn):
            k = tuple(np.round(q, 4))
            if k in seen:
                assert np.allclose(seen[k], v)
            seen[k] = v
            assert v[2] > 0.0 and v[1] > -0.05            # up-biased, toward the road


def test_foot_darker_than_top():
    d, z, hk, rows, cz, fz, out_u, s = _hedge()
    m = _Mesh()
    p = hedge_bushes.part(_cfg())
    hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0, None, (1, 2), p, False)
    lo = [np.mean(t) for pts, _v, tint in m.faces for q, t in zip(pts, tint) if q[2] < -0.1]
    hi = [np.mean(t) for pts, _v, tint in m.faces for q, t in zip(pts, tint) if q[2] > 1.7]
    assert max(lo) < min(hi)


def test_foot_filled_hangs_as_low_as_its_neighbours_in_the_same_plan():
    fz = np.array([-0.2, -0.7, -0.2, -0.2, -0.6])
    fo = np.array([0.6, 0.9, 0.6, 0.6, 0.8])
    env = np.array([0.7, 1.0, 0.65, 0.9, 0.9])
    z2, o2 = hedge_bushes.foot_filled(fz, fo, env)
    assert np.allclose(z2, [-0.7, -0.7, -0.7, -0.6, -0.6])
    assert np.allclose(o2, fo)                    # the plan (and so the collision outline) does not move
    z3, o3 = hedge_bushes.foot_filled(fz, fo, env, on=False)
    assert np.allclose(z3, fz) and np.allclose(o3, fo)


# ---- the edge line on a built section (T-091 acceptance): runs when a section build is present ----

def hedge_overhang(build, narrow_m=7.5):
    """Hedge vertices of a build against the course's edge line: the largest distance (m) any Hedges vertex stands
    inside the edge line where the road is under narrow_m wide, and how many stand more than 0.1 m inside."""
    from scipy.spatial import cKDTree
    import collision
    with (build / "centreline.csv").open() as f:
        cl = np.array([(float(r["x_east"]), float(r["y_north"]), float(r["width_m"])) for r in csv.DictReader(f)])
    tree = cKDTree(cl[:, :2])
    worst, over = -1e9, 0
    for path in sorted(build.glob("scenery*.obj")):
        for o in collision.read_objects(path, ("Hedges",)):
            v = np.asarray(o["v"], float)
            if not len(v):
                continue
            dist, i = tree.query(v[:, :2])
            narrow = cl[i, 2] < narrow_m
            inside = cl[i, 2] / 2 - dist
            if narrow.any():
                worst = max(worst, float(inside[narrow].max()))
                over += int((inside[narrow] > 0.1).sum())
    return worst, over


SECTIONS = [p for p in (ROOT / "build").glob("h091*") if (p / "centreline.csv").exists()] if (ROOT / "build").exists() else []


@pytest.mark.skipif(not SECTIONS, reason="no T-091 section build in build/ (pipeline/build_track.py h091a ...)")
@pytest.mark.parametrize("build", SECTIONS, ids=[p.name for p in SECTIONS])
def test_no_hedge_vertex_over_the_edge_line_on_narrow_roads(build):
    worst, over = hedge_overhang(build)
    assert over == 0, f"{over} hedge vertices more than 0.1 m inside the edge line (worst {worst:.2f} m)"
