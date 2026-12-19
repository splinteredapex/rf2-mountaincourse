"""Hedges v2 (T-014, 18 Dec 2026; docs/hedges.md): bush-crown tops, deeper lumps, square clipped ends (scenery.hedges_v2)
and the hedge face's light in masses (texture_budget hedge_face_v3, hedgeart.mass_light). Each part behind a switch, on by
default; off gives the 0.37.0 drawing."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import hedgeart  # noqa: E402
import texbudget  # noqa: E402
import texgen  # noqa: E402
from scenery import Scenery, hedge_billow, hedges_v2_part  # noqa: E402


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def test_switches_on_by_default():
    hv = _course()["scenery"]["hedges_v2"]
    assert hv["enabled"] is True
    for part in ("billow", "depth", "clipped_ends", "tint"):
        assert hv[part]["enabled"] is True, part
    lt = hv["tint"]["leaf_tint"]                    # review-v0.37.0 5.3: less yellow than manx_banks.leaf_tint, as dark
    old = _course()["scenery"]["manx_banks"]["leaf_tint"]
    lum = lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    assert lt[0] / lt[1] < 1.0 < old[0] / old[1] and abs(lum(lt) - lum(old)) < 0.01
    assert _course()["scenery"]["keep_barriers_clear"]["solid"] == "setback"
    items = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))["texture_budget"]["items"]
    assert texbudget.item_on(items["hedge_face_v3"])
    cfg = texbudget.load()
    args = cfg["details"]["hedge"]["args"]
    assert args["masses"]["light"] > 0 and args["bough_m"] == [0.12, 0.34]   # v3 adds to v2's args, keeps them


def test_parts_off():
    assert hedges_v2_part({}, "billow") is None
    assert hedges_v2_part({"hedges_v2": {"enabled": False, "billow": {"enabled": True}}}, "billow") is None
    assert hedges_v2_part({"hedges_v2": {"enabled": True, "billow": {"enabled": False}}}, "billow") is None
    assert hedges_v2_part({"hedges_v2": {"enabled": True, "billow": {"amp": {}}}}, "billow") == {"amp": {}}
    s = np.arange(0, 40, 2.0)
    assert not hedge_billow(s, (1.0, 2.0), "r", {}).any()


def test_billow_crowns_keep_the_mean_height():
    c = _course()["scenery"]
    s = np.arange(0, 120, 2.0)
    b = hedge_billow(s, (10.0, 20.0), "r", c)
    amp = c["hedges_v2"]["billow"]["amp"]["r"]
    assert abs(float(b.mean())) < 1e-9                       # the class height stays the mean
    assert 0.3 * amp < float(b.max() - b.min()) <= amp + 1e-9
    assert np.array_equal(b, hedge_billow(s, (10.0, 20.0), "r", c))   # same seed, same top
    assert not np.array_equal(b, hedge_billow(s, (11.0, 20.0), "r", c))
    # a ragged hedge billows more than a plain one; a short stub not at all
    assert np.ptp(hedge_billow(s, (10.0, 20.0), "-", c)) < np.ptp(b) + 1e-9
    assert not hedge_billow(np.arange(0, 6, 2.0), (10.0, 20.0), "r", c).any()


def test_depth_deeper_on_uncut_only():
    s_ = Scenery.__new__(Scenery)
    c = _course()["scenery"]
    s_.c = {k: c[k] for k in ("hedge_depth", "hedges_v2")}
    s = np.arange(0, 60, 2.0)
    hol, mas, hd = s_._hedge_lumps(s, (1.0, 2.0), False, "-")
    assert hd["inset_m"] == c["hedges_v2"]["depth"]["inset_m"] > c["hedge_depth"]["inset_m"]
    assert hd["hollow_dark"] > c["hedge_depth"]["hollow_dark"] and "inset_max_share" in hd
    _h, _m, hdc = s_._hedge_lumps(s, (1.0, 2.0), True, "c")
    assert hdc["inset_m"] == c["hedge_depth"]["inset_m"] and "inset_max_share" not in hdc     # clipped: as 0.37.0
    _h, _m, hdt = s_._hedge_lumps(s, (1.0, 2.0), False, "c")   # a tall clipped hedge loosened on top: still as 0.37.0
    assert hdt["inset_m"] == c["hedge_depth"]["inset_m"] and "inset_max_share" not in hdt
    s_.c = {"hedge_depth": c["hedge_depth"], "hedges_v2": {**c["hedges_v2"], "enabled": False}}
    _h, _m, hd0 = s_._hedge_lumps(s, (1.0, 2.0), False, "-")
    assert hd0 == c["hedge_depth"]


def test_mass_light_spreads_the_light_and_keeps_the_mean():
    rng = np.random.default_rng(3)
    n = 256
    rgb = 1.0 + 0.15 * rng.standard_normal((n, n, 3))
    d = {"rgb": texgen.norm_rgb(rgb), "height": np.zeros((n, n)), "rough": np.full((n, n), 0.8)}
    out = hedgeart.mass_light(d, (n, n), (4.0, 4.0), light=0.5, deep=0.5, mass_m=(0.45, 1.8), height_m=0.05)
    assert out["rgb"].shape == rgb.shape and np.isfinite(out["rgb"]).all()
    assert np.allclose(out["rgb"].reshape(-1, 3).mean(0), 1.0, atol=1e-6)

    def coarse_spread(a):                                  # light and shade at about 25 cm (what survives the mips)
        L = a.mean(2).reshape(n // 16, 16, n // 16, 16).mean((1, 3))
        return float(np.percentile(L, 90) - np.percentile(L, 10))
    assert coarse_spread(out["rgb"]) > 2.0 * coarse_spread(d["rgb"])
    assert float(np.ptp(out["height"])) > 0.0
    # its own random numbers: the same call gives the same map
    out2 = hedgeart.mass_light(d, (n, n), (4.0, 4.0), light=0.5, deep=0.5, mass_m=(0.45, 1.8), height_m=0.05)
    assert np.array_equal(out["rgb"], out2["rgb"])


def test_texgen_hedge_mass_without_masses_is_unchanged():
    import leafart
    kw = dict(bough_m=(0.12, 0.34), layers=((-1.0, 1.0), (1.0, 0.5)), scale=1.25)
    a = texgen.hedge_mass((96, 96), (1.0, 1.0), np.random.default_rng(5), **kw)
    b = leafart.hedge_mass((96, 96), (1.0, 1.0), np.random.default_rng(5), **kw)
    assert np.array_equal(a["rgb"], b["rgb"])
    c = texgen.hedge_mass((96, 96), (1.0, 1.0), np.random.default_rng(5), masses={"light": 0.5, "deep": 0.5}, **kw)
    assert not np.array_equal(a["rgb"], c["rgb"]) and c["rgb"].shape == a["rgb"].shape


def test_barrier_guard_cuts_cards_and_sets_solid_surfaces_back(tmp_path):
    """review-v0.37.0 section 6: the plant guard cut faces out of closed hedges and banks (holes). Now only cards are cut;
    a closed surface's corners in front of a board go back behind its face, and nothing is removed from it."""
    import scenery

    class _Surf:                                         # a straight road along +east: offset = north, station = east
        pe, pn = np.arange(0.0, 10.0), np.zeros(10)
        te, tn = np.ones(10), np.zeros(10)

        def station_offset(self, e, n):
            i = np.clip(np.round(e).astype(int), 0, 9)
            return i, n - self.pn[i], e - self.pe[i]

    class _Lay:
        def __init__(self):
            self.parts = {}

    def mesh(v, f):
        m = scenery.Mesh()
        m.v, m.f = [tuple(map(float, p)) for p in v], f
        m.tris = sum(len(x) - 2 for x in f)
        return m

    def run(solid):
        lay = _Lay()
        bv = [(e, 5, z) for e in range(2, 7) for z in (0, 1.2)]                # a board with a corner at every row
        lay.parts[("RaceDay_001", "board_blue")] = mesh(bv, [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(4)])
        quad = [(3, 4.5, 0.0), (5, 4.5, 0.0), (5, 4.5, 0.9), (3, 4.5, 0.9)]
        lay.parts[("Hedges_001", "hedge")] = mesh(quad, [[0, 1, 2], [0, 2, 3]])
        lay.parts[("Walls_001", "bank")] = mesh(quad, [[0, 1, 2], [0, 2, 3]])
        lay.parts[("NearTufts_001", "veg_hedge")] = mesh(quad, [[0, 1, 2], [0, 2, 3]])
        scenery.clear_barrier_faces(lay, _Surf(), np.full(10, 3.0), np.arange(10.0), (0, 0, 0), tmp_path, solid=solid)
        return lay

    lay = run("setback")
    assert lay.parts[("NearTufts_001", "veg_hedge")].f == []                      # a card: cut
    for k in (("Hedges_001", "hedge"), ("Walls_001", "bank")):
        m = lay.parts[k]
        assert len(m.f) == 2                                                     # closed surface: no face removed
        v = np.asarray(m.v)
        assert np.all(v[v[:, 2] > 0.3, 1] >= 5.0) and np.all(v[v[:, 2] <= 0.3, 1] == 4.5) and np.isfinite(v).all()
    assert ",hedge," not in (tmp_path / "barrier_cleared.csv").read_text()
    assert ",hedge," in (tmp_path / "barrier_setback.csv").read_text()
    lay = run("cut")                                                             # as 0.37.0
    assert lay.parts[("Hedges_001", "hedge")].f == []
