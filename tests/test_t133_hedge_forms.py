"""T-133 (20 Dec 2026): faceted lumps and flat hedge walls - round crowns, the billow's body share, relief and the
wooded bank set back behind its verge (scenery.hedge_forms_t133; pipeline/hedge_forms.py; docs/hedges.md "T-133")."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import hedge_forms as hf  # noqa: E402
import hedge_bushes  # noqa: E402

PARTS = ("round_crowns", "billow", "crown_sprays", "fringe_trim", "wooded_banks", "relief")


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def _on(**parts):
    hf.configure({"hedge_forms_t133": {"enabled": True, **parts}})


def teardown_function(_):
    hf.CFG[0] = None


def test_off_unless_asked():
    hf.configure({})
    assert all(hf.part(p) is None for p in PARTS)
    hf.configure({"hedge_forms_t133": {"enabled": False, "relief": {"enabled": True}}})
    assert hf.part("relief") is None
    _on(relief={"enabled": False})
    assert hf.part("relief") is None
    assert hf.part("round_crowns") is not None        # a part missing from the block takes its default


def test_config_on_after_banks_r2_with_comments():
    c = _course()
    blk = c["scenery"]["hedge_forms_t133"]
    assert blk["enabled"] is True
    for p in PARTS:
        assert blk[p]["enabled"] is True
    keys = list(c["scenery"])
    assert keys.index("hedge_forms_t133") > keys.index("banks_r2")
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    i = text.index("  hedge_forms_t133:\n")
    assert i < text.index("\nsections:")
    block = text[text.rindex("# T-133 (20 Dec", 0, i):i]
    assert "false" in block and "0.40.23" in block
    e = blk["wooded_banks"]["entries"][0]
    assert e["side"] == "R" and e["from_m"] < 30040 < e["to_m"] and "why" in e
    assert "|r|" not in e.get("traits", "")                 # not "ragged": its peaks stood over the frame's 3.0 m


def test_smax_never_below_max_and_rounds_the_dip():
    a = np.linspace(-1, 1, 201)
    x, y = 1 - (a + 0.5) ** 2, 1 - (a - 0.5) ** 2          # two round crowns meeting in a V at 0
    hard, soft = np.maximum(x, y), hf.smax(x, y, 0.35)
    assert np.all(soft >= hard - 1e-12)
    assert np.allclose(hf.smax(x, y, 0.0), hard)
    # the slope's jump at the dip is gone
    jump = lambda v: np.max(np.abs(np.diff(v, 2)))  # noqa: E731
    assert jump(soft) < 0.25 * jump(hard)


def test_notch_shape_soft_at_the_join():
    q = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])
    s = hf.notch_shape(q, 2.0)
    assert s[2] == 0 and s[0] == 1 and s[-1] == 1 and np.allclose(s[1], 0.25)


def test_skyline_rounded_with_round_crowns():
    sky = {**hedge_bushes.SKY_DEFAULTS, "enabled": True}
    s = np.arange(0.0, 40.0, 0.25)
    h = np.full(len(s), 3.0)
    hf.configure({})
    b0, _ = hedge_bushes.skyline_bump(s, s[-1], h, (1.0, 2.0), sky)
    _on()
    b1, _ = hedge_bushes.skyline_bump(s, s[-1], h, (1.0, 2.0), sky)
    k = lambda v: np.percentile(np.abs(np.diff(v, 2)), 99)  # noqa: E731
    assert k(b1) < k(b0)
    assert abs(float(np.mean(b1))) < 0.1                   # the mean height still taken out


def test_split_billow():
    bw = np.array([-0.4, 0.0, 0.3, 0.9])
    body, fr = hf.split_billow(bw, {"body_share": 0.45, "fringe_m": 0.25})
    assert np.allclose(body, 0.45 * bw)
    assert np.all(fr >= 0) and np.all(fr <= 0.25) and fr[0] == 0 and fr[1] == 0


class _M:
    def __init__(self, v, vn, vc=None, tinted=False):
        self.v, self.f = list(map(np.asarray, v)), [list(range(len(v)))]
        self.vn, self.vn_given, self.tinted = np.asarray(vn, float), {}, tinted
        self.vc = vc if vc is not None else [(0.2, 0.3, 0.4)] * len(v)     # untinted: anything may stand here


def test_relief_seamless_untinted_white_and_zero_normals_kept():
    _on()
    P = [(0, 0, 1), (1, 0, 1), (1, 1, 1.2), (0, 1, 1)]
    up = [(0, 0, 1)] * 4
    a = _M(P, up)
    b = _M(P[::-1], up[::-1])                               # the same points in another object
    z = _M(P, [(0, 0, 0)] * 4)
    other = _M(P, up)
    parts = {("Hedges_001", "hedge"): a, ("Hedges_002", "hedge"): b, ("Walls_003", "bank#2"): z,
             ("Buildings_001", "bld_wall"): other}
    n = hf.apply_relief(parts, lambda m: m.vn)
    assert n == 12
    assert np.allclose(a.vn, np.asarray(b.vn)[::-1])          # same point, same normal in another object: no seam
    assert not np.allclose(a.vn, up)
    assert np.allclose(np.linalg.norm(a.vn, axis=1), 1.0)
    assert np.allclose(z.vn, 0.0) and all(c == (1.0, 1.0, 1.0) for c in z.vc)
    assert all(max(c) <= 1.0 + 1e-9 for c in a.vc) and a.tinted
    assert np.allclose(other.vn, up) and not other.tinted   # not a hedge or bank: untouched
    hf.configure({})
    c = _M(P, up)
    assert hf.apply_relief({("Hedges_001", "hedge"): c}, lambda m: m.vn) == 0 and np.allclose(c.vn, up)


def test_relief_same_point_same_tilt():
    p = {"scale_m": [1.3, 0.55], "weights": [1.0, 0.5], "seed": 133}
    P = np.array([[10.0, 5.0, 2.0], [10.0, 5.0, 2.0], [10.3, 5.1, 2.2]])
    V = hf.relief_field(P, p)
    assert np.allclose(V[0], V[1]) and not np.allclose(V[0], V[2])
    assert np.all(np.abs(V) <= 1.0)


def test_wooded_sets_back_keeps_height_and_kind():
    _on(wooded_banks={"enabled": True, "entries": [{"from_m": 29975, "to_m": 30115, "side": "R", "setback": "1.5",
                                                     "notes": "wooded bank, ivy, trees", "why": "test"}]})
    g = (6, "hedge_bank", "high", "0", "@3.0@", "", "")
    best = {("R", 3004): g, ("L", 3004): g, ("R", 3020): g, ("R", 3005): (6, "stone_wall", "low", "0", "", "", "")}
    claims = {("R", 3004): [(29923.0, 30118.0, g)]}
    n = hf.apply_wooded(best, claims, 6000, lambda v, nt: "t:" + nt[:6])
    assert n == 1
    assert best[("R", 3004)][:3] == g[:3] and best[("R", 3004)][3] == "1.5" and best[("R", 3004)][4] == "@3.0@"
    assert best[("R", 3004)][6] == "t:wooded" and claims[("R", 3004)][-1][2] == best[("R", 3004)]
    assert best[("L", 3004)] == g and best[("R", 3020)] == g
    assert best[("R", 3005)][3] == "0"                     # a wall is not moved
    hf.configure({})
    assert hf.apply_wooded(best, claims, 6000, lambda v, nt: "") == 0


def test_wooded_traits_code_wins_over_notes():
    _on(wooded_banks={"enabled": True, "entries": [{"from_m": 29975, "to_m": 30115, "side": "R", "setback": "1.5",
                                                     "notes": "wooded bank", "traits": "-|-|grass|0||1", "why": "t"}]})
    g = (6, "hedge_bank", "high", "0", "@3.0@", "", "")
    best = {("R", 3004): g}
    assert hf.apply_wooded(best, {}, 6000, lambda v, nt: "from notes") == 1
    assert best[("R", 3004)][6] == "-|-|grass|0||1"
    best = {("R", 3004): g}
    hf.apply_wooded(best, {}, 6000, lambda v, nt: "from notes", verdure_on=False)
    assert best[("R", 3004)][6] == ""                       # film_verdure off: the look as the rows gave it


class _F:
    def __init__(self):
        self.faces = []

    def face(self, pts, n, uv, tint=None, vn=None):
        self.faces.append((pts, n, uv, tint, vn))


def test_crown_spray_one_card_toward_the_road():
    d = np.array([[0.0, 0.0], [2.0, 0.0]])
    Et = d + np.array([0.0, -0.6])
    z, hk = np.zeros(2), np.full(2, 2.0)
    un = np.array([0.0, 1.0])
    m = _F()
    p = {**hf.DEFAULTS["crown_sprays"]}
    n = hf.crown_spray(m, lambda x, y, zz: (x, y, zz), d, z, hk, Et, un, -1.0, 0,
                       [(0.0, 0.0), (2.0, 0.0), (2.0, 1.0), (0.0, 1.0)], (1, 2), p)
    assert n == 2 and len(m.faces) == 1
    pts, nrm, uv, _, vn = m.faces[0]
    zs = [q[2] for q in pts]
    assert np.allclose(zs[:2], 2.0 - p["foot_down_m"])            # the foot just under the top edge
    assert min(zs[2:]) >= 2.0 + p["tip_up_m"] - p["tip_jit_m"] - 1e-9  # the tips above it
    assert nrm[1] < 0 and nrm[2] > 0                                # out toward the road (sg -1) and up
    assert [v for _, v in uv] == [0.0, 0.0, 1.0, 1.0]
