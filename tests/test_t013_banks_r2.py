"""T-013 round 2: cut-bank ends, faces, outcrop blocks and the bank under a shaped hedge (scenery.banks_r2)."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import banks_r2  # noqa: E402
from styles import rng_for  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
PARTS = ("end_taper", "face_shape", "outcrop_blocks", "hedge_bank_clear", "fence_ends")


class _Mesh:
    def __init__(self):
        self.faces = []

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        assert uv is None or len(uv) == len(pts)
        self.faces.append((np.array(pts, float), np.asarray(normal, float)))


def test_switches_present_and_on():
    c_ = CFG["banks_r2"]
    assert c_["enabled"] is True
    for p in PARTS:
        assert c_[p]["enabled"] is True, p
        assert banks_r2.part(CFG, p) is not None, p


def test_off_restores():
    assert banks_r2.part({}, "end_taper") is None                       # no block: the old drawing
    off = {"banks_r2": {**CFG["banks_r2"], "enabled": False}}
    for p in PARTS:
        assert banks_r2.part(off, p) is None
        one = {"banks_r2": {**CFG["banks_r2"], p: {**CFG["banks_r2"][p], "enabled": False}}}
        assert banks_r2.part(one, p) is None
        assert all(banks_r2.part(one, q) is not None for q in PARTS if q != p)   # each part on its own switch


def test_end_taper_runs_out_to_the_verge():
    p = banks_r2.part(CFG, "end_taper")
    n, step = 40, 2.0                                    # a made-up 78 m bank, 1.2 m high
    f = banks_r2.end_factor(n, step, p["length_m"])
    h = banks_r2.end_height(np.full(n, 1.2), f, p["floor"])
    assert h[0] == 0.0 and h[-1] == 0.0                  # 0.40.19: 6 % of the height at the end
    assert np.allclose(h[n // 2], 1.2)
    k_full = int(np.ceil(p["length_m"] / step))
    assert np.all(h[k_full:n - k_full] == 1.2)           # full height from length_m in
    assert np.all(np.diff(h[:k_full + 1]) >= 0)          # rising all the way, no step
    slope = np.max(np.diff(h[:k_full + 1])) / step
    assert slope < 0.15                                  # gentler than 1 in 7 along the road (was 8 m: about 1 in 5)
    # the ground-hugging lift fades with it: at the end the row is its own line, mid-run it is max(line, ground)
    base, over_v = np.array([0.0, 0.5, 0.5]), np.array([0.3, 0.8, 0.2])
    z = banks_r2.hug(base, over_v, np.array([0.0, 1.0, 1.0]))
    assert np.allclose(z, [0.0, 0.8, 0.5])


def test_crest_wanders_and_is_stable():
    p = banks_r2.part(CFG, "face_shape")
    s = np.arange(44700.0, 44900.0, 2.0)
    dz, do = banks_r2.crest_wander(s, rng_for(("t", 1)), p)
    assert np.abs(dz).max() <= p["crest_z"] + 1e-9 and np.abs(do).max() <= p["crest_out"] + 1e-9
    assert np.ptp(dz) > 0.5 * p["crest_z"]               # a broken top edge, not a ruled line
    assert np.abs(np.diff(dz)).max() > 0.02              # it breaks at the 2 m stations too
    dz2, do2 = banks_r2.crest_wander(s, rng_for(("t", 1)), p)
    assert np.array_equal(dz, dz2) and np.array_equal(do, do2)


def test_lumps_on_the_face_none_on_a_run_out():
    p0 = banks_r2.part(CFG, "face_shape")
    sa_ = np.arange(0.0, 100.0, 2.0)
    at0, _ = banks_r2.lump_sites(sa_, np.full(len(sa_), 2.5), np.full(len(sa_), 1.2), rng_for(("t", 2)), p0)
    assert len(at0) == 0                                # as shipped: rates 0, no lumps (faceted near the eye)
    p = {**p0, "face_per_m2": 0.10}                     # the code path, if a rate is set again
    sa = np.arange(0.0, 100.0, 2.0)
    face = np.full(len(sa), 2.5)
    face[:5] = 0.3                                      # a run-out end: too low a face for lumps
    top = np.full(len(sa), 1.2)
    at, q = banks_r2.lump_sites(sa, face, top, rng_for(("t", 2)), p)
    assert len(at) > 0.5 * 100 * (2.5 * p["face_per_m2"])     # about face_per_m2 over the face
    assert at.min() >= sa[4]                            # none on the run-out
    assert ((q > 0) & (q < 2)).all()


def test_a_lump_is_closed_and_faces_out():
    m = _Mesh()
    c = np.array([0.0, 0.0, 0.0])
    t, u, n = np.array([1.0, 0, 0]), np.array([0, 0.6, 0.8]), np.cross([1.0, 0, 0], [0, 0.6, 0.8])
    tris = banks_r2.lump(m, lambda *a: np.array(a), c, t, u, n, 0.4, 0.2, rng_for(("t", 3)), sides=5)
    assert tris == 15 and len(m.faces) == 10
    top = max(float(np.max((pts - c) @ n)) for pts, _ in m.faces)
    assert 0.15 < top <= 0.21                           # stands h out of the face
    low = min(float(np.min((pts - c) @ n)) for pts, _ in m.faces)
    assert low < 0                                      # its foot sunk into the face: no gap at the edge
    for pts, nrm in m.faces:                            # every face's wanted normal points out of the lump
        assert nrm @ (pts.mean(axis=0) - (c + 0.08 * n)) > 0


def test_outcrop_block_rises_above_its_band():
    m = _Mesh()
    c = np.zeros(3)
    t, u = np.array([1.0, 0, 0]), np.array([0, 0.5, 0.866])
    n = np.cross(t, u)
    banks_r2.lump(m, lambda *a: np.array(a), c, t, u, n, 0.3, 0.2, rng_for(("t", 4)), sides=4, angular=True, rise=0.25)
    hi = max(float(np.max((pts - c) @ u)) for pts, _ in m.faces)
    assert hi > 0.3 + 0.1                               # the block's top stands above where its base ring reaches


def test_face_swells_without_lumps_near_the_eye():
    p = banks_r2.part(CFG, "face_shape")
    assert float(p["face_per_m2"]) == 0.0                                # no free-standing lump on the face (facets at 3-10 m)
    s = np.arange(0.0, 200.0, 2.0)
    toe, brow = banks_r2.face_swell(s, rng_for(("t", 1)), p)
    toe2, _ = banks_r2.face_swell(s, rng_for(("t", 1)), p)
    assert np.allclose(toe, toe2)                                        # stable per seed
    for a in (toe, brow):
        assert 0.02 < np.std(a) and np.abs(a).max() < 3 * float(p["swell_m"])
        assert np.abs(np.diff(a)).max() < float(p["swell_m"])           # a swell, not a step: under 1 in 20 per 2 m
    for r in np.linspace(*p["r_m"], 5):                                  # any hump drawn is low and wide (under 1 to 6)
        assert 2 * r / float(p["flat"]) <= 2 * r / 6.0


def test_fence_ends_put_a_post_at_each_end_and_both_faces_together():
    p = banks_r2.part(CFG, "fence_ends")
    pm, pw = float(p["post_m"]), float(p["post_w_m"])
    for L in (0.9, 7.3, 12.0, 41.37, 448.39):
        s = np.linspace(0.0, L, 17)
        u = banks_r2.fence_u(s, pm, pw)
        back = u[0] + u[-1] - u
        posts = lambda v: np.mod(v / pm, 1.0)                          # 0.5 = the middle of a post in the texture
        assert abs(posts(u[0]) - (0.5 - 0.5 * pw / pm)) < 1e-9          # the first post whole, its edge at the end
        assert abs(posts(u[-1]) - (0.5 + 0.5 * pw / pm)) < 1e-9
        k = np.mod(u + back, pm)                                         # the far face's posts on the front's
        assert np.all((k < 1e-9) | (k > pm - 1e-9))
        bay = (u[-1] - u[0] - pw) / max(1, round(L / pm))
        assert abs(bay - pm) < 1e-9
    assert banks_r2.part({"banks_r2": {**CFG["banks_r2"], "fence_ends": {"enabled": False}}}, "fence_ends") is None
