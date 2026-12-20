"""T-140: the Mountain's wall faults (pipeline/wall_faults.py, far_walls.mid_part; config/course.yaml
scenery.wall_faults_t140) and the hedge bodies (pipeline/hedge_bodies.py; scenery.hedge_bodies_t140)."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import far_walls  # noqa: E402
import wall_faults  # noqa: E402

TEXT = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
CFG = yaml.safe_load(TEXT)
SC = CFG["scenery"]
WF = SC["wall_faults_t140"]


# ---------------------------------------------------------------- step 1: switches

def test_wall_faults_block_on_after_banks_r2_and_says_what_false_restores():
    keys = list(SC.keys())
    assert keys.index("wall_faults_t140") > keys.index("banks_r2")
    assert WF["enabled"] is True
    for name in ("peat_foot", "wall_shift", "mid_walls"):
        assert WF[name]["enabled"] is True
    block = TEXT[TEXT.index("# T-140 step 1"):TEXT.index("  wall_faults_t140:")]
    assert "false = as lap 0.40.23" in block and "false = the map's line" in block


def test_parts_off_when_block_or_part_off():
    c = {"wall_faults_t140": {**WF, "enabled": False}}
    assert wall_faults.part(c, "peat_foot", wall_faults.PEAT_DEFAULTS) is None
    assert far_walls.mid_part(c) is None
    c = {"wall_faults_t140": {**WF, "mid_walls": {**WF["mid_walls"], "enabled": False}}}
    assert far_walls.mid_part(c) is None
    assert wall_faults.part({}, "wall_shift") is None
    assert far_walls.mid_part({}) is None


# ---------------------------------------------------------------- step 1: peat foot (44,301 L)

KINDS = ["peat", "rock", "gravel"]


def test_peat_foot_caps_foot_band_scars_only():
    p = {**wall_faults.PEAT_DEFAULTS, **WF["peat_foot"]}
    n = 6
    lo = np.array([0.0, 0.0, 0.0, 0.3, 0.0, np.nan])
    hi = np.array([0.22, 0.18, 0.2, 0.6, 0.22, np.nan])
    kind = np.array([0, 0, 0, 0, 1, 0])
    z_toe = np.zeros(n) + 0.4
    z_brow = z_toe + 2.5
    out = wall_faults.cap_foot_scars(lo, hi, kind, KINDS, z_toe, z_brow, p, z_foot=np.zeros(n))
    # the toe is 0.4 m above the foot row, over max_m (0.3): the cut face keeps no peat, the foot band holds it
    assert np.allclose(out[:3], 0.0)
    assert out[3] == hi[3]                    # a scar up the face (lo > 0): not a foot band, untouched
    assert out[4] == hi[4]                    # rock: not capped
    assert np.isnan(out[5])
    # measured from the toe: max_m up the face, the row's own wander kept (scaled), never above the cap
    out = wall_faults.cap_foot_scars(lo, hi, kind, KINDS, z_toe, z_brow, p)
    cap = p["max_m"] / 2.5
    assert np.all(out[:3] <= cap + 1e-9) and out[0] > out[1]


def test_peat_foot_band_split_and_tint():
    p = {**wall_faults.PEAT_DEFAULTS, **WF["peat_foot"]}
    fi, fj = wall_faults.foot_band_split(-0.29, -0.29, 0.31, 0.11, 0, KINDS, p)
    assert np.isclose(fi, p["max_m"] / 0.6) and np.isclose(fj, p["max_m"] / 0.4)
    assert wall_faults.foot_band_split(-0.29, -0.29, 0.31, 0.31, 1, KINDS, p) == (1.0, 1.0)      # rock
    assert wall_faults.foot_band_split(-0.29, -0.29, 0.31, 0.31, 0, KINDS, None) == (1.0, 1.0)   # off
    t = wall_faults.foot_tint([np.array([0.24, 0.22, 0.22]), np.array([0.5, 0.5, 0.5])], ["peat", "rock"], p)
    assert np.allclose(t[0], p["tint"]) and np.allclose(t[1], 0.5)
    assert min(p["tint"]) > 0.24              # lighter than the near-black peat of lap 0.40.23


def test_scenery_hooks_present_once():
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    assert src.count("wall_faults.cap_foot_scars(") == 1
    assert src.count("wall_faults.foot_band_split(") == 1
    assert src.count("wall_faults.shift_wall(") == 1
    assert "T140_DEBUG" not in src


# ---------------------------------------------------------------- step 1: wall shift (53,469 L)

def _straight(n=200, x=12.0):
    s = np.arange(n) * 2.0 + 53300.0
    d = np.c_[np.zeros(n) - x, s.copy()]          # a wall x m to the left of a road running north along x = 0
    le = np.zeros(n) - 1.0                        # left = -east
    ln = np.zeros(n)
    return d, s, np.zeros(n) + x, le, ln


def test_wall_shift_moves_only_its_side_and_range_and_keeps_wander():
    e = dict(WF["wall_shift"]["entries"][0])
    assert e["side"] == "L" and e["from_m"] < 53469 < e["to_m"]
    d, s, o, le, ln = _straight()
    out, moved = wall_faults.shift_wall(d, s, o, le, ln, [e])
    off = -out[:, 0]
    mid = (s > e["from_m"] + e["fade_m"]) & (s < e["to_m"] - e["fade_m"])
    want = e["to_off_m"] + e.get("keep_k", 0.0) * (12.0 - e["to_off_m"])
    assert np.allclose(off[mid], want)
    assert np.allclose(off[(s < e["from_m"]) | (s > e["to_m"])], 12.0)        # outside the range: the map's line
    assert np.all(np.diff(off[(s >= e["from_m"]) & (s <= e["from_m"] + e["fade_m"])]) <= 1e-9)   # faded in
    assert np.allclose(out[:, 1], d[:, 1]) and np.isclose(moved, 12.0 - want)
    # the right side is not touched; a point already nearer than to_off_m stays; one past reach stays
    _, moved_r = wall_faults.shift_wall(d, s, -o, le, ln, [e])
    assert moved_r == 0.0
    d2, s2, o2, le2, ln2 = _straight(x=6.0)
    assert wall_faults.shift_wall(d2, s2, o2, le2, ln2, [e])[1] == 0.0
    d3, s3, o3, le3, ln3 = _straight(x=e["reach_m"] + 5.0)
    assert wall_faults.shift_wall(d3, s3, o3, le3, ln3, [e])[1] == 0.0
    assert wall_faults.shift_wall(d, s, o, le, ln, [{**e, "enabled": False}])[1] == 0.0


def test_wall_shift_entry_has_film_evidence():
    for e in WF["wall_shift"]["entries"]:
        assert "2023" in e["why"] and e["to_off_m"] >= 6.0     # never onto the verge


# ---------------------------------------------------------------- step 1: mid walls (41,500, 44,810 L, 55,000)

class _Mesh:
    def __init__(self):
        self.v, self.f, self.vt, self.vc = [], [], [], []
        self.tinted, self.tris, self.vn, self.vn_given, self.near_f = False, 0, None, {}, []

    def quad(self, x, y, h=1.2, tint=0.4):
        k = len(self.v)
        self.v += [(x, y, 0.0), (x, y + 2, 0.0), (x, y + 2, h), (x, y, h)]
        self.vt += [(0, 0)] * 4
        self.vc += [(tint, tint, tint)] * 4
        self.f.append(list(range(k, k + 4)))
        self.tris += 2
        self.tinted = True


class _Lay:
    def __init__(self):
        self.parts, self.parts_lod1 = {}, {}


class _Sc:
    def __init__(self, c):
        self.c = c
        ys = np.arange(-200.0, 4000.0, 5.0)
        self.pe, self.pn = np.zeros_like(ys) + 1000.0, ys + 5000.0
        self._origin_en = (1000.0, 5000.0)
        self.stats = {}


def test_mid_walls_lift_and_bend_between_from_m_and_far_walls_beside_car_untouched():
    lay = _Lay()
    m = _Mesh()
    for x in (8.0, 20.0, 58.0, 120.0):
        m.quad(x, 100.0)
    lay.parts[("Walls_007", "wall_moor")] = m
    c = {"far_walls_t138": {**SC["far_walls_t138"], "enabled": False}, "wall_faults_t140": WF}
    sc = _Sc(c)
    far_walls.apply(sc, lay, _Mesh)
    out = lay.parts[("Walls_007", "wall_moor")]
    assert len(out.f) == 4 and len(lay.parts) == 1          # in place: no object added
    by_x = {}
    for f in out.f:
        x = round(out.v[f[0]][0])
        by_x[x] = (np.mean([out.vc[i][0] for i in f]), [out.vn_given.get(i) for i in f])
    assert np.isclose(by_x[8][0], 0.4) and by_x[8][1] == [None] * 4      # beside the car: untouched
    assert np.isclose(by_x[20][0], 0.4)
    assert 0.4 < by_x[58][0] < by_x[120][0] <= 1.0                     # lifted, more with distance
    n58 = np.array(by_x[58][1], float)
    n120 = np.array(by_x[120][1], float)
    assert (n120[:, 2] > n58[:, 2]).all() and (n58[:, 2] > 0.0).all()    # bent toward the sky, more with distance
    # off: nothing changes
    lay2 = _Lay()
    m2 = _Mesh()
    m2.quad(58.0, 100.0)
    lay2.parts[("Walls_007", "wall_moor")] = m2
    far_walls.apply(_Sc({"far_walls_t138": {**SC["far_walls_t138"], "enabled": False},
                         "wall_faults_t140": {**WF, "mid_walls": {**WF["mid_walls"], "enabled": False}}}), lay2, _Mesh)
    assert lay2.parts[("Walls_007", "wall_moor")].vc == [(0.4, 0.4, 0.4)] * 4
