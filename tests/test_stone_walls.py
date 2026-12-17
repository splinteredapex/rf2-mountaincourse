"""Stone walls topped stone by stone (16 Dec 2026, pipeline/stone_walls.py, data/wall_tops.csv)."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import stone_walls as sw  # noqa: E402
from scenery import Layer  # noqa: E402


class _Sc:
    def __init__(self, c=None, table=()):
        self.c, self.root, self.stats, self._wall_tops = c or {}, ROOT, {}, list(table)
        self._edge_note = None


def _draw(kind, length=40.0, h=1.2, w=0.5, paint="", c=None, sg=1.0, tint=None):
    sc = _Sc(c, [(0.0, 1e6, "L", kind, paint)] if kind else [])
    Layer.lod_kinds = {"Walls"}
    try:
        lay = Layer(lambda e, n: 1)
        x = np.arange(0.0, length + 0.1, 5.0)
        d = np.c_[x, np.zeros(len(x))]
        sw.draw(sc, lay, "Walls", "stone_wall", d, np.zeros(len(x)), np.full(len(x), h), w, sg, "L", 100.0 + x,
                lambda a, b, z: (float(a), float(b), float(z)), (1.0, 2.0), tint=tint)
    finally:
        Layer.lod_kinds = set()
    return sc, lay


def test_table_reads_and_shortest_run_wins():
    t = sw.rows(ROOT / "data/wall_tops.csv")
    assert len(t) > 140 and {r[3] for r in t} == set(sw.KINDS)
    assert all(b > a and s in "LR" for a, b, s, _, _ in t)
    assert sw.seen_top(t, 54500, "R")[0] == "slate" and sw.seen_top(t, 57700, "L")[0] == "saddle"
    assert sw.seen_top(t, 350, "L")[0] == "spaced" and sw.seen_top(t, 300, "L")[0] == "rounded"
    assert sw.seen_top(t, 54500, "B") is None


@pytest.mark.parametrize("kind", sw.KINDS)
def test_each_top_stands_at_the_walls_height(kind):
    sc, lay = _draw(kind)
    v = np.concatenate([np.asarray(m.v) for m in lay.parts.values() if m.f])
    assert 1.1 < v[:, 2].max() < 1.45                          # the height as surveyed is the height as seen
    assert np.abs(v[:, 1]).max() < 0.25 + 0.12                  # nothing hangs far into the road
    far = np.concatenate([np.asarray(m.v) for m in lay.parts_lod1.values() if m.f])
    assert far[:, 2].max() == pytest.approx(1.2)
    tops = far[far[:, 2] > 1.19]
    assert np.ptp(np.abs(tops[:, 1])) < 1e-6                    # a flat lid: no ridge along the middle
    assert sum(m.tris for m in lay.parts_lod1.values()) < 0.2 * sum(m.tris for m in lay.parts.values())
    assert sc.stats["stone_wall_tops_m"] == {kind: 40.0} and sc.stats["stone_wall_tops_basis_m"] == {"seen": 40.0}


@pytest.mark.parametrize("kind", sw.KINDS)
def test_faces_are_sound_and_lit_outward(kind):
    _, lay = _draw(kind)
    for m in lay.parts.values():
        v = np.asarray(m.v, float)
        assert np.isfinite(v).all() and len(m.v) == len(m.vt) == len(m.vc)
        for f in m.f:
            g = [m.vn_given.get(i) for i in f]
            if any(x is None for x in g):
                continue
            n = np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]])
            assert np.dot(n, np.sum(g, axis=0)) > 0


def test_long_wall_stays_under_the_object_limit():
    _, lay = _draw("double", length=1500.0)
    assert max(m.tris for m in lay.parts.values()) <= Layer.MAX_TRIS
    assert set(k for k, m in lay.parts_lod1.items() if m.f) <= set(lay.parts)


def test_pieces_of_one_wall_meet():
    x = np.array([10.0, 20.0])
    assert np.allclose(sw.top_wander(x, x, 0.03), sw.top_wander(x.copy(), x.copy(), 0.03))
    assert np.abs(sw.top_wander(np.arange(500.0), np.zeros(500), 0.035) - 1).max() <= 0.036


def test_rule_follows_the_note_and_keeps_uprights_rare():
    cfg = sw.settings({})
    assert sw.rule_top(cfg, "stone wall, grass on top", 5000, (1,)) == ("sod", "note")
    assert sw.rule_top(cfg, "concrete-capped wall", 5000, (1,)) == ("flat", "note")
    assert sw.rule_top(cfg, "wall with crenellated coping", 5000, (1,)) == ("spaced", "note")
    assert sw.rule_top(cfg, "stone wall at the apron edge", 5000, (1,))[1] == "rule"
    picks = [sw.rule_top(cfg, None, 5000, (i,))[0] for i in range(300)]
    assert "slate" not in picks and "spaced" not in picks and picks.count("rounded") < 60


def test_painted_wall_keeps_its_paint_and_white_stones_are_white():
    _, lay = _draw("rounded", tint=(0.4, 0.5, 0.8))
    assert {tuple(t) for m in lay.parts.values() for t in m.vc} == {(0.4, 0.5, 0.8)}
    _, lay = _draw("rounded", paint="white")
    assert any(k[1].startswith("wall_white") and m.f for k, m in lay.parts.items())


def test_switch():
    assert sw.settings({})["enabled"] and not sw.settings({"stone_walls": False})["enabled"]
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert "stone_walls" in c and sw.settings(c)["enabled"]


def test_a_wall_running_off_into_the_field_goes_plain():
    sc = _Sc({}, [(0.0, 1e6, "L", "slate", "")])
    Layer.lod_kinds = {"Walls"}
    try:
        lay = Layer(lambda e, n: 1)
        y = np.arange(0.0, 100.1, 5.0)
        sw.draw(sc, lay, "Walls", "stone_wall", np.c_[np.zeros(len(y)), y], np.zeros(len(y)), np.full(len(y), 1.2), 0.5, 1.0, "L",
                np.full(len(y), 100.0), lambda a, b, z: (float(a), float(b), float(z)), (1.0, 2.0), off=y)
    finally:
        Layer.lod_kinds = set()
    assert sc.stats["stone_wall_tops_basis_m"]["seen"] <= 9 and 65 <= sc.stats["stone_wall_plain_far_m"] <= 72


def test_a_face_cut_into_five_corners_keeps_its_own_normal():
    """A pale block on the wall's foot (16 Dec): corners past the fourth were given a normal straight up."""
    import normals
    import vcol
    from scenery import Mesh
    m = Mesh()
    m.face([(0, 0, 0), (1, 0, 0), (1, 0, 1)], (0, -1, 0), vn=[(0, -1, 0)] * 3)                      # a stone: has its own normals
    m.face([(2, 0, 0), (4, 0, 0), (4, 0, 1), (2, 0, 1)], (0, -1, 0))                                # the wall's face, cut aslant
    vcol.split_faces(m, np.array([0, 0, 1, 0.0, 0.2, 1.2, 0.2]), [0.4])
    assert any(len(f) == 5 for f in m.f)
    assert np.allclose(normals.mesh_normals(m), (0, -1, 0))
