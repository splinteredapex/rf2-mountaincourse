"""T-124: bank run-outs on the Mountain (scenery.banks_r3): the fence carried across, the run-out outside the surveyed
bank, Kate's rocks small and round."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import banks_r2  # noqa: E402
import banks_r3  # noqa: E402
from styles import rng_for  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
PARTS = ("fence_runout", "runout_outside", "kate_rocks")


class _Mesh:
    def __init__(self):
        self.faces = []

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        assert uv is None or len(uv) == len(pts)
        self.faces.append(np.array(pts, float))


def test_block_after_banks_r2_and_parts_on():
    keys = list(CFG)
    assert keys.index("banks_r3") > keys.index("banks_r2")
    assert CFG["banks_r3"]["enabled"] is True
    for p in PARTS:
        assert CFG["banks_r3"][p]["enabled"] is True, p
        assert banks_r3.part(CFG, p) is not None, p


def test_off_restores():
    assert banks_r3.part({}, "fence_runout") is None
    off = {"banks_r3": {**CFG["banks_r3"], "enabled": False}}
    for p in PARTS:
        assert banks_r3.part(off, p) is None
        one = {"banks_r3": {**CFG["banks_r3"], p: {**CFG["banks_r3"][p], "enabled": False}}}
        assert banks_r3.part(one, p) is None
        assert all(banks_r3.part(one, q) is not None for q in PARTS if q != p)


def test_runout_outside_keeps_the_surveyed_height():
    p = banks_r3.part(CFG, "runout_outside")
    step = 1.0
    n_max = int(round(p["length_m"] / step))
    have = np.zeros(200, bool)
    have[50:90] = True                                   # a surveyed bank 40 m long
    have[100:140] = True                                 # the next, 10 stations on
    room = np.ones(200, bool)
    room[30:45] = False                                  # another edge stands 5 m before the first bank
    ext = banks_r3.extensions(have, room, n_max)
    (r0, lo0, hi0), (r1, lo1, hi1) = ext
    assert lo0 == 5                                      # only the free stations before it
    assert hi0 == 5 and lo1 == 5                         # half the 10 free stations each: the run-outs never overlap
    assert hi1 == n_max                                  # open moor beyond: the whole run-out outside
    for r, lo, hi in ext:
        n = len(r) + lo + hi
        f = banks_r3.end_factor(n, step, *banks_r3.runout_lengths(lo, hi, step, p))
        h = banks_r2.end_height(np.full(n, 1.0), f, 0.0)
        surveyed = h[lo:lo + len(r)]
        k_in = int(np.ceil(max(p["min_m"] - min(lo, hi) * step, 0.0) / step))
        assert np.all(surveyed[k_in:len(r) - k_in] == 1.0)   # the surveyed bank at full height, bar min_m's share
        assert h[0] == 0.0 and h[-1] == 0.0
    # with room for min_m at both ends the surveyed length is whole
    have2 = np.zeros(100, bool)
    have2[30:60] = True
    (r, lo, hi), = banks_r3.extensions(have2, np.ones(100, bool), n_max)
    assert lo == hi == n_max
    f = banks_r3.end_factor(len(r) + lo + hi, step, *banks_r3.runout_lengths(lo, hi, step, p))
    assert np.all(f[lo:lo + len(r)] == 1.0)


def test_runout_off_is_banks_r2():
    f2 = banks_r2.end_factor(40, 2.0, 15.0)
    f3 = banks_r3.end_factor(40, 2.0, 15.0, 15.0)
    assert np.allclose(f2, f3)


def test_fence_runout_holds_its_line_on_the_ground():
    full = np.array([False, False, False, True, True, True, True, False, False])
    o_line = np.array([6.0, 6.0, 6.0, 9.0, 9.5, 9.5, 9.0, 6.0, 6.0])     # the tie line comes in as the bank runs out
    o_tail = np.array([5.0, 6.5, 8.0, 9.0, 9.5, 9.5, 9.0, 9.4, 7.0])
    o = banks_r3.fence_offsets(full, o_line, o_tail, 0.3)
    assert np.allclose(o[3:7], o_line[3:7])               # the full bank: its own fence line
    assert np.allclose(o[:3], 9.0) and o[8] == 9.0         # the run-out holds the set-back of the nearest full station
    assert np.isclose(o[7], 9.7)                           # never nearer the road than the run-out's tail + clear_m
    assert np.all(o[~full] >= o_tail[~full] + 0.3 - 1e-9)
    assert np.allclose(banks_r3.fence_offsets(np.zeros(3, bool), o_line[:3], o_tail[:3], 0.3), o_tail[:3] + 0.3)


def test_kate_rocks_fewer_smaller_round():
    p = banks_r3.part(CFG, "kate_rocks")
    ob = banks_r2.part(CFG, "outcrop_blocks")
    r = banks_r3.rocks(ob, p)
    assert np.mean(r["every_m"]) >= 2 * np.mean(ob["every_m"])        # fewer
    assert max(r["w_m"]) < min(ob["w_m"]) + 0.1 and max(r["out_m"]) < max(ob["out_m"])   # smaller
    assert r["angular"] is False and r["sides"] >= 6 and r["top_rise"] == [0.0, 0.0]     # round, low
    assert max(r["at"]) <= 0.6                                        # low on the band (the film: at its foot)
    m = _Mesh()
    c, t, u, n = np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 0.6, 0.8]), np.array([0, -0.8, 0.6])
    tris = banks_r2.lump(m, lambda *a: np.array(a), c, t, u, n, 0.5 * max(r["w_m"]), max(r["out_m"]), rng_for(("t", 9)),
                         sides=int(r["sides"]), angular=r["angular"])
    pts = np.concatenate(m.faces)
    assert tris == 3 * int(r["sides"])
    assert float(np.max((pts - c) @ n)) <= max(r["out_m"]) + 1e-6      # stands out no more than out_m


def test_fence_runout_meets_the_fence_beyond():
    full = np.array([False, False, False, True, True, True, False, False])
    end_f = np.array([0.0, 0.3, 0.7, 1.0, 1.0, 1.0, 0.5, 0.0])
    o_tail = np.full(8, 6.0)
    o = banks_r3.fence_offsets(full, np.full(8, 12.0), o_tail, 0.3)
    m = banks_r3.toward_neighbours(o, full, end_f, o_tail, (8.0, None), 0.3)
    assert np.isclose(m[0], 8.0)                          # on the line of the fence beyond, at the strip's end
    assert np.all(np.diff(m[:4]) >= 0)                    # moving steadily back to the bank's own line
    assert np.allclose(m[3:], 12.0)                        # no fence beyond the far end: held
    m2 = banks_r3.toward_neighbours(o, full, end_f, o_tail, (2.0, None), 0.3)
    assert np.all(m2 >= o_tail + 0.3 - 1e-9)               # never in front of the run-out's tail
