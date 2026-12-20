"""T-138: the far land's field colours in June's range (pipeline/farland.june_fields, config/course.yaml
horizon.far_land.june_fields_t138) and the far mapped walls (pipeline/far_walls.py, scenery.far_walls_t138)."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import far_walls  # noqa: E402
import farland  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
FL = CFG["horizon"]["far_land"]
JF = FL["june_fields_t138"]
FW = CFG["scenery"]["far_walls_t138"]


# ---------------------------------------------------------------- far-land colours

def test_june_fields_switch_on_in_far_land_block_and_says_what_false_restores():
    assert JF["enabled"] is True
    assert list(FL.keys()).index("june_fields_t138") > list(FL.keys()).index("mountain_haze")
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    block = text[text.index("# june_fields_t138 (T-138"):text.index("june_fields_t138: {")]
    assert "as lap 0.40.22" in block
    assert 60 < JF["hue_floor"] < JF["hue_knee"] <= 80     # HSV 60 is pure yellow: the floor sits above it
    assert 0 < JF["straw_sat"] < JF["free_sat"] < 0.6


def test_far_sea_colour_untouched():
    # the owner likes the far sea: T-138 must not change it (sea_blue as T-052 set it)
    assert FL["sea_blue"] == {"enabled": True, "sea_rgb": [38, 70, 124], "sea_haze_max": 0.35}
    assert FL["sea_rgb"] == [64, 100, 132]
    src = (ROOT / "pipeline/farland.py").read_text(encoding="utf-8")
    sea = src[src.index("    def sea(self"):src.index("def mountain_distance")]
    assert "june" not in sea


def test_hsv_round_trip():
    rng = np.random.default_rng(1)
    x = rng.random((2000, 3))
    h, s, v = farland._rgb_hsv(x)
    assert np.allclose(farland._hsv_rgb(h, s, v), x, atol=1e-9)


def test_warm_fields_moved_into_june_range_greens_untouched():
    jf = dict(JF)
    bare = np.array([133, 113, 84]) / 255.0           # MEASURED median of the hue-under-40 parcels (May 2025)
    rape = np.array([170, 150, 40]) / 255.0           # saturated yellow
    green = np.array([80, 94, 56]) / 255.0            # the near terrain's grass target: hue 82
    out = farland.june_fields(np.stack([bare, rape, green]), jf)
    h, s, v = farland._rgb_hsv(out)
    h0, s0, v0 = farland._rgb_hsv(np.stack([bare, rape, green]))
    assert (h[:2] >= jf["hue_floor"] - 1e-9).all() and (h[:2] < jf["hue_knee"]).all()
    assert (s[:2] <= np.maximum(jf["free_sat"], s0[:2]) + 1e-9).all() and s[1] < s0[1]
    assert v[0] < v0[0] and v[0] > jf["value_ref"]     # bare soil (0.52) pulled toward the swards, still a pale field
    assert np.allclose(out[2], green)                   # a green parcel is not touched
    dark = farland._hsv_rgb(np.array([40.0]), np.array([0.35]), np.array([0.30]))
    assert np.isclose(farland._rgb_hsv(farland.june_fields(dark, jf))[2][0], 0.30)   # a dark field keeps its lightness


def test_hue_order_kept_and_continuous_at_the_knee():
    jf = dict(JF)
    hues = np.linspace(0, jf["hue_knee"] - 0.01, 200)
    rgb = farland._hsv_rgb(hues, np.full_like(hues, 0.35), np.full_like(hues, 0.45))
    h2 = farland._rgb_hsv(farland.june_fields(rgb, jf))[0]
    assert (np.diff(h2) >= -1e-6).all()                 # a browner field stays the strawier one
    assert abs(h2[-1] - jf["hue_knee"]) < 0.1


def test_switch_off_leaves_tiles_alone():
    src = (ROOT / "pipeline/farland.py").read_text(encoding="utf-8")
    assert 'jf.get("enabled", False)' in src
    assert farland.DEFAULTS.get("june_fields_t138") is None   # absent config = the May colours, as 0.40.22


# ---------------------------------------------------------------- far walls

def test_far_walls_switch_after_banks_r2_and_never_within_60_m():
    keys = list(CFG["scenery"].keys())
    assert FW["enabled"] is True
    assert keys.index("far_walls_t138") > keys.index("banks_r2")
    assert FW["from_m"] >= far_walls.MIN_M == 60.0
    assert FW["from_m"] < FW["full_m"] < FW["drop_m"]
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    block = text[text.index("# far_walls_t138 (T-138"):text.index("far_walls_t138: {")]
    assert "as lap 0.40.22" in block or "walls of lap 0.40.22" in block
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    assert src.count('__import__("far_walls").apply(self, lay, Mesh)') == 1


class _Mesh:
    def __init__(self):
        self.v, self.f, self.vt, self.vc = [], [], [], []
        self.tinted, self.tris, self.vn, self.vn_given, self.near_f = False, 0, None, {}, []

    def quad(self, x, y, h=1.2, w=0.4, tint=0.6):
        """A wall's side face at (x, y), facing +x."""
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
        self.c = {"far_walls_t138": c}
        ys = np.arange(-200.0, 4000.0, 5.0)
        self.pe, self.pn = np.zeros_like(ys) + 1000.0, ys + 5000.0     # a straight road along x = 0 (local)
        self._origin_en = (1000.0, 5000.0)
        self.stats = {}


def _layer():
    lay = _Lay()
    m, m1 = _Mesh(), _Mesh()
    for x in (8.0, 40.0, 59.0, 120.0, 500.0, 1500.0, 3000.0):
        m.quad(x, 100.0)
        m.quad(x + 0.4, 100.0)                          # LOD0's near detail (the far face): LOD1 is lighter
        m1.quad(x, 100.0)
    lay.parts[("Walls_181", "wall_moor")] = m
    lay.parts_lod1[("Walls_181", "wall_moor")] = m1
    lay.parts[("Walls_181", "moor_bank")] = _Mesh()
    lay.parts[("Walls_181", "moor_bank")].quad(500.0, 0.0)
    return lay


def test_far_walls_off_changes_nothing():
    lay = _layer()
    before = {k: (list(m.v), list(m.vc)) for k, m in lay.parts.items()}
    far_walls.apply(_Sc({**FW, "enabled": False}), lay, _Mesh)
    assert {k: (list(m.v), list(m.vc)) for k, m in lay.parts.items()} == before


def test_far_walls_split_bend_lift_and_drop():
    lay = _layer()
    sc = _Sc(dict(FW))
    far_walls.apply(sc, lay, _Mesh)
    near = lay.parts[("Walls_181", "wall_moor")]
    xs = sorted({round(p[0]) for p in near.v})
    assert xs == [8, 40, 59, 120]                       # under from_m (150 m): untouched, in place
    assert all(c == (0.6, 0.6, 0.6) for c in near.vc) and not near.vn_given
    far = {k: m for k, m in lay.parts.items() if "#f" in k[1]}
    assert far and all(k[0] == "Walls_181" for k in far)
    tgt = "wall_moor" if FW["to"] in ("keep", None, "") else FW["to"]
    assert all(k[1].startswith(tgt + "#f") for k in far)
    fxs = sorted({round(p[0]) for m in far.values() for p in m.v})
    assert fxs == [500, 1500]                           # 3,000 m is past drop_m: not drawn
    for m in far.values():
        assert all(c == (1.0, 1.0, 1.0) for c in m.vc) and not m.tinted     # no foot darkening at that range
        n = np.array(list(m.vn_given.values()))
        assert len(n) == len(m.v) and (n[:, 2] > 0.5).all()                  # lit about as the ground it stands on
        assert np.allclose(np.linalg.norm(n, axis=1), 1.0)
    # LOD1 split the same way, by the same keys
    assert {k for k, m in lay.parts_lod1.items() if "#f" in k[1]} == set(far)
    assert sorted({round(p[0]) for p in lay.parts_lod1[("Walls_181", "wall_moor")].v}) == [8, 40, 59, 120]
    # other wall materials (the sod bank) are not touched
    assert lay.parts[("Walls_181", "moor_bank")].v[0][0] == 500.0
    st = sc.stats["far_walls_t138"]
    assert st["faces_moved"] == 4 and st["faces_dropped"] == 2


def test_far_lod1_no_lighter_than_lod0_is_dropped():
    lay = _layer()
    for k, m in list(lay.parts_lod1.items()):
        lay.parts_lod1[k] = lay.parts[k]                # LOD1 as heavy as LOD0 (plain walls): rf2_files would refuse it
    far_walls.apply(_Sc(dict(FW)), lay, _Mesh)
    assert not [k for k in lay.parts_lod1 if "#f" in k[1]]


def test_far_walls_never_touch_a_face_within_60_m_even_if_asked():
    lay = _layer()
    far_walls.apply(_Sc({**FW, "from_m": 10.0, "full_m": 50.0}), lay, _Mesh)
    near = lay.parts[("Walls_181", "wall_moor")]
    assert sorted({round(p[0]) for p in near.v}) == [8, 40, 59]


def test_heavy_far_cell_is_cut_and_lod1_follows():
    lay = _Lay()
    m, m1 = _Mesh(), _Mesh()
    for k in range(9000):                               # 18,000 triangles of far wall in one 2 km cell
        y = 100.0 + (k % 900) * 2.0
        x = 400.0 + (k // 900) * 50.0
        m.quad(x, y)
        if k % 2 == 0:
            m1.quad(x, y)
    lay.parts[("Walls_181", "wall_moor")] = m
    lay.parts_lod1[("Walls_181", "wall_moor")] = m1
    far_walls.apply(_Sc(dict(FW)), lay, _Mesh)
    far = {k: v for k, v in lay.parts.items() if "#f" in k[1]}
    assert len(far) > 1 and max(v.tris for v in far.values()) <= far_walls.MAX_TRIS
    assert sum(v.tris for v in far.values()) == 18000
    l1 = {k for k, v in lay.parts_lod1.items() if "#f" in k[1] and v.f}
    assert l1 <= set(far)                               # every LOD1 piece pairs with a LOD0 piece of the same cell
