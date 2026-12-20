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


# ================================================================ step 2: hedge bodies

import hedge_bodies  # noqa: E402
import hedge_bushes  # noqa: E402
import verdure  # noqa: E402
import hedgerow  # noqa: E402

HB = SC["hedge_bodies_t140"]


def test_hedge_bodies_block_on_after_banks_r2_and_wall_faults():
    keys = list(SC.keys())
    assert keys.index("hedge_bodies_t140") > keys.index("banks_r2")
    assert keys.index("hedge_bodies_t140") > keys.index("wall_faults_t140")
    assert HB["enabled"] is True
    for name in ("lumps", "ends", "clipped", "fixes"):
        assert HB[name]["enabled"] is True, name
        assert hedge_bodies.part(SC, name) is not None
    block = TEXT[TEXT.index("# T-140 step 2"):TEXT.index("  hedge_bodies_t140:")]
    assert "= as lap 0.40.23" in block
    assert "low_row" not in HB                         # tried and dropped (creases at 10,640 L): docs/hedges.md "T-140"
    assert hedge_bodies.part({}, "lumps") is None
    assert hedge_bodies.part({"hedge_bodies_t140": {**HB, "enabled": False}}, "lumps") is None
    assert hedge_bodies.part({"hedge_bodies_t140": {**HB, "ends": {"enabled": False}}}, "ends") is None


def test_lumps_only_draw_in_within_amplitude():
    p = hedge_bodies.part(SC, "lumps")
    rng = np.random.default_rng(1)
    P = rng.uniform(-50, 50, (4000, 3))
    for h in (0.8, 2.0, 4.0):
        r, amp = hedge_bodies.lump_depth(P, np.full(len(P), h), p)
        assert (r >= 0).all() and (r <= amp + 1e-12).all()
        assert p["amp_m"][0] - 1e-12 <= amp.min() and amp.max() <= p["amp_m"][1] + 1e-12
        assert (r == 0).mean() > 0.05 and r.max() > 0.5 * amp.max()    # masses untouched, pockets between them
        rise = hedge_bodies.lump_rise(P, np.full(len(P), h), p)
        assert np.abs(rise).max() <= p["v_amp_m"][1] + 1e-12
    # smooth at the leaf-mass scale: neighbours 0.25 m apart differ far less than the amplitude
    Q = np.c_[np.arange(0, 40, 0.25), np.zeros(160), np.full(160, 1.0)]
    r, amp = hedge_bodies.lump_depth(Q, np.full(160, 2.0), p)
    assert np.abs(np.diff(r)).max() < 0.5 * amp.max()


def test_end_pull_and_dome():
    p = hedge_bodies.part(SC, "ends")
    fs = np.linspace(0, 20, 81)
    pull = hedge_bodies.end_pull(fs, 20.0, p)
    assert pull[0] == 1.0 and pull[-1] == 1.0 and (pull[(fs > p["end_m"]) & (fs < 20 - p["end_m"])] == 0).all()
    F, T, C, G = (np.array(v, float) for v in ([0, 0.6, -0.2], [0, 0.5, 2.2], [0, 0.0, 2.5], [0, -0.6, -0.2]))
    tk = np.array([-1.0, 0.0, 0.0])                    # the hedge runs along +x: its start faces -x
    Q = hedge_bodies.end_dome(F, T, C, G, tk, p)
    h = 2.7
    assert np.isclose(Q[0], -p["cap_bulge"] * h)       # bulged out along the hedge, a little
    assert Q[2] < 0.25 * (F + T + C + G)[2]            # and lowered: a rounded end, not a box
    for x in (F, T, C, G):
        n = hedge_bodies.dome_normal(x, Q, tk)
        assert np.isclose(np.linalg.norm(n), 1.0) and np.dot(n, tk) > 0.3
    uv = hedge_bodies.dome_uv([F, T, Q], tk, -0.2, 1.0)
    assert np.isclose(uv[0][1], 0.2) and np.isclose(uv[1][1], 2.6)   # metres up the end, as the face's leaves


def test_clipped_wander_within_centimetres():
    p = hedge_bodies.part(SC, "clipped")
    P = np.random.default_rng(2).uniform(-30, 30, (3000, 3))
    din, rise, u = hedge_bodies.clipped_wander(P, p)
    assert (din >= 0).all() and din.max() <= p["amp_m"] + 1e-12 and din.max() > 0.5 * p["amp_m"]
    assert np.abs(rise).max() <= p["v_amp_m"] + 1e-12
    assert p["amp_m"] <= 0.15 and p["v_amp_m"] <= 0.1  # a clean cut face: centimetres, not lumps


def _hedge(n=16, hw=0.6, h=2.4):
    s = np.arange(n) * 2.0
    d = np.c_[s, np.zeros(n)]
    wob = np.random.default_rng(5).uniform(-0.2, 0.35, n)
    out_u = np.tile([0.0, 1.0], (n, 1))
    rows = {"foot": d + out_u * hw, "bulge": d + out_u * (hw * 1.2 + wob)[:, None],
            "shoulder": d + out_u * (hw * 1.1 + wob)[:, None], "top": d + out_u * (hw * 0.8 + 0.5 * wob)[:, None],
            "crown": d + out_u * 0.05}
    z = np.zeros(n)
    hk = np.full(n, h)
    return d, z, hk, rows, z + hk + 0.25, z - 0.2, out_u, s


class _FMesh:
    def __init__(self):
        self.faces = []

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        assert uv is not None and len(pts) == len(uv)
        self.faces.append(np.asarray(pts, float))


def _draw(hb_on, clipped):
    c = {"hedges_r4": {"enabled": True, "bush_form": {"enabled": True}, "skyline": {"enabled": True},
                       "bush_light": {"enabled": True}, "bush_shapes": {"enabled": True}, "lower_face": {"enabled": True}}}
    hedge_bodies.configure({"hedge_bodies_t140": HB} if hb_on else {})
    try:
        d, z, hk, rows, cz, fz, out_u, s = _hedge()
        m = _FMesh()
        sky = None if clipped else hedge_bushes.sky_part(c)
        far = {"foot": d - out_u * 0.6, "tint": None, "u0": 37.3} if sky is not None else None
        st = {}
        hedge_bushes.draw(m, lambda *q: np.array(q), d, z, hk, rows, cz, fz, out_u, s, 0.0,
                          np.full((len(d), 5, 3), 0.7), (1, 2), hedge_bushes.part(c), clipped, st, sky=sky, far=far,
                          light=hedge_bushes.light_part(c), shapes=hedge_bushes.shapes_part(c) if sky else None,
                          lower=hedge_bushes.lower_part(c) if sky else None)
    finally:
        hedge_bodies.configure(None)
    return m, st


def test_shaped_hedge_never_grows_and_ends_are_domes():
    off_m, _ = _draw(False, False)
    on_m, st = _draw(True, False)
    y_off = max(f[:, 1].max() for f in off_m.faces)
    y_on = max(f[:, 1].max() for f in on_m.faces)
    assert y_on <= y_off + 1e-9                        # the outline (and the collision built from it) does not grow
    assert st["hedge_bodies_t140_lumps_m"] > 0 and st["hedge_bodies_t140_ends"] == 2
    tri_on = sum(len(f) - 2 for f in on_m.faces)
    tri_off = sum(len(f) - 2 for f in off_m.faces)
    assert 0 <= tri_on - tri_off <= 4                  # the two end quads became two four-face domes: +4 triangles
    # the ends are lower than the middle: no box end
    top_end = max(v[2] for f in on_m.faces for v in f if v[0] < 0.6)
    top_mid = max(v[2] for f in on_m.faces for v in f if 14 < v[0] < 16)
    assert top_end < top_mid - 0.3


def test_clipped_hedge_wanders_inward_only_same_triangles():
    off_m, _ = _draw(False, True)
    on_m, st = _draw(True, True)
    assert len(on_m.faces) == len(off_m.faces)
    assert st["hedge_bodies_t140_clipped_m"] == 30
    a = np.concatenate(off_m.faces)
    b = np.concatenate(on_m.faces)
    assert (b[:, 1] <= a[:, 1] + 1e-9).all()           # never out toward the road
    moved = np.abs(b - a).max(axis=1)
    assert moved.max() <= max(HB["clipped"]["amp_m"], HB["clipped"]["v_amp_m"]) + 1e-9 and moved.max() > 0.01


def test_fixes_entries_and_19010_not_read_as_clipped():
    fx = hedge_bodies.edge_fixes(SC)
    assert fx and all(f["side"] in ("L", "R") and f["from_m"] < f["to_m"] and f["why"] for f in fx)
    e = [f for f in fx if f["from_m"] <= 19020 <= f["to_m"] and f["side"] == "L"][0]
    assert e["value"] == "hedge"
    assert not hedgerow.CLIPPED.search(e["notes"]) and not verdure._CLIPPED.search(e["notes"])
    assert "2023" in e["why"] and "car" in e["why"]
    assert hedge_bodies.edge_fixes({"hedge_bodies_t140": {**HB, "fixes": {**HB["fixes"], "enabled": False}}}) == []


def test_hooks_once_and_no_debug_left():
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    assert src.count("hedge_bodies.configure(self.c)") == 1
    assert src.count("hedge_bodies.edge_fixes(self.c)") == 2
    assert src.count("hedge_bodies.end_dome(") == 1
    hb = (ROOT / "pipeline/hedge_bushes.py").read_text(encoding="utf-8")
    assert hb.count('hedge_bodies.cpart("clipped")') == 1 and hb.count("hedge_bodies.end_dome(") == 1
    for f in ("scenery.py", "hedge_bushes.py", "hedge_bodies.py", "wall_faults.py", "far_walls.py"):
        assert "T140_" not in (ROOT / "pipeline" / f).read_text(encoding="utf-8")
