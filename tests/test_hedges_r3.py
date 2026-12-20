"""Hedges round 3 (T-063, 18 Dec 2026; docs/hedges.md "Round 3"): the road face of an uncut hedge as bushes (masses
leaning out, hollows in), a soft foot, and thorn breaking through the top (scenery.hedges_r3). Each part behind a
switch, on by default; off draws as round 2."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import hedges_r3  # noqa: E402

PARTS = ("bush_face", "soft_foot", "breakers")


def _c():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def _line(n=40, hw=0.6):
    nrm = np.tile([0.0, hw], (n, 1))
    return nrm


def test_switches_on_by_default():
    c = _c()
    assert c["hedges_r3"]["enabled"] is True
    for p in PARTS:
        assert c["hedges_r3"][p]["enabled"] is True, p
        assert hedges_r3.part(c, p) is not None, p


def test_parts_off():
    for p in PARTS:
        assert hedges_r3.part({}, p) is None
        assert hedges_r3.part({"hedges_r3": {"enabled": False}}, p) is None
        assert hedges_r3.part({"hedges_r3": {"enabled": True, p: {"enabled": False}}}, p) is None
        assert hedges_r3.part({"hedges_r3": {"enabled": True, p: False}}, p) is None
        assert hedges_r3.part({"hedges_r3": {"enabled": True}}, p) is not None


def test_bush_states_repeatable_and_mixed():
    p = hedges_r3.part(_c(), "bush_face")
    a = hedges_r3.bush_states(200, (12.3, 4.5), p)
    b = hedges_r3.bush_states(200, (12.3, 4.5), p)
    assert np.array_equal(a, b)
    assert not np.array_equal(a, hedges_r3.bush_states(200, (99.0, 4.5), p))
    assert ((a >= 0.5) & (a <= 1.0) | (a <= -0.6) & (a >= -1.0)).all()
    share = float((a > 0).mean())
    assert 0.45 < share < 0.85                      # more mass than hollow, both present
    # masses span one to several points; no long runs of hollow
    runs, r = [], 0
    for v in a:
        if v < 0:
            r += 1
        elif r:
            runs.append(r)
            r = 0
    assert max(runs) <= 5


def test_shape_masses_out_hollows_in_mean_height_kept():
    p = hedges_r3.part(_c(), "bush_face")
    v = hedges_r3.bush_states(60, (1.0, 2.0), p)
    nrm = _line(60)
    bu, sh, tp, dh = hedges_r3.shape(v, nrm, 1.0, 2.5, None, p)
    assert (sh[v > 0] > 0).all() and (sh[v < 0] < 0).all()
    assert sh.max() <= float(p["overhang_m"]) + 1e-9
    assert (bu <= sh + 1e-9).all()                  # the bulge stands out less than the shoulder: an overhang
    assert -sh.min() <= float(p["hollow_in"]) * 0.6 + 1e-9    # never deeper than hollow_in x the half-width
    assert abs(dh.mean()) < 1e-9
    assert float(np.ptp(dh)) > 0.2                   # crowns and dips a bush apart, not a smooth line


def test_shape_fades_to_nothing_at_the_ends():
    p = hedges_r3.part(_c(), "bush_face")
    v = np.ones(10)
    ends = np.r_[0.0, 0.5, np.ones(6), 0.5, 0.0]
    bu, sh, tp, dh = hedges_r3.shape(v, _line(10), 1.0, 2.0, ends, p)
    assert sh[0] == 0 and sh[-1] == 0 and tp[0] == 0 and bu[-1] == 0
    assert dh[0] == 0 and dh[-1] == 0


def test_soft_foot_hangs_only_over_a_bank():
    p = hedges_r3.part(_c(), "soft_foot")
    v = np.r_[np.ones(5), -np.ones(5)]
    out, dz = hedges_r3.foot(v, _line(10, 0.5), 0.0, False, None, p)
    assert (dz == 0).all()
    assert (out[:5] == 0).all() and (out[5:] < 0).all()
    out, dz = hedges_r3.foot(v, _line(10, 0.5), 0.5, True, None, p)
    assert (dz < 0).all() and (dz >= -0.45 - 1e-9).all()     # never below the bank's foot (base - 0.05)
    assert dz[:4].mean() < dz[6:].mean()                    # the masses hang lowest, the hollows hang_floor of it
    assert (out[:5] > 0).all()
    assert float(np.abs(np.diff(dz)).max()) < 0.2           # smoothed: no single-point drops (grass triangles)


def test_scenery_uses_the_switches():
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    for p in PARTS:
        assert f'hedges_r3.part(self.c, "{p}")' in src, p
