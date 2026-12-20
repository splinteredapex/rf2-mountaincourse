"""T-134: the Mountain's verges round 3 (pipeline/moor_verge.py band and own_material; config/course.yaml
scenery.mountain_band and scenery.mountain_verge_material; config/materials.yaml texture_budget moor_verge_rough)."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tests"))

import moor_verge  # noqa: E402
import texbudget  # noqa: E402
from test_t130_mountain_verges_r2 import _Lay, _Sc, _Surface, _centre  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
BAND = CFG["scenery"]["mountain_band"]
MAT = CFG["scenery"]["mountain_verge_material"]


def test_switches_on_after_banks_r2_and_say_what_false_restores():
    keys = list(CFG["scenery"].keys())
    for k in ("mountain_band", "mountain_verge_material"):
        assert CFG["scenery"][k]["enabled"] is True
        assert keys.index(k) > keys.index("banks_r2")
        a, b = CFG["scenery"][k]["stations"]
        assert a >= 42700 and b <= 55950                  # 42,264 and before, Brandish (56,426 on): not touched
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    block = text[text.index("T-134 (20 Dec 2026"):text.index("mountain_band: {")]
    assert block.count("false =") >= 2 and "as lap 0.40.23" in block
    assert BAND["max_h_m"] <= 0.35                         # the marker posts' reflectors stand above it
    assert BAND["kind"] == "MoorCover"                     # LOD0 to 60 m + its cell, LOD1 thinned: thins with distance


def test_own_material_copies_moor_verge_and_lowland_keeps_its_maps():
    c = texbudget.load()
    m, v = c["materials"]["moor_verge_mtn"], c["materials"]["moor_verge"]
    for k in ("colour", "vcol", "moor_patches", "detail", "shader", "spec"):
        assert m[k] == v[k], k                             # the same turf, only its own maps
    assert v.get("maps_of") == "scrub" and not m.get("maps_of")
    pm, pv = c["pbr"]["scenery"]["materials"]["moor_verge_mtn"], c["pbr"]["scenery"]["materials"]["moor_verge"]
    assert pm["group"] == pv["group"] == "vcol" and pm["overlay_chroma"] == pv["overlay_chroma"]
    assert "overlay_px" not in pv and "overlay" not in pv  # plain moor_verge's overlay as lap 0.40.22
    raw = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    for names in raw["pbr"]["scenery"]["group_members"].values():
        assert "moor_verge_mtn" not in names              # exists only through the item (tests/test_lighting.py)
    assert "moor_verge_mtn" not in raw["materials"]
    surf = yaml.safe_load((ROOT / "config/surfaces.yaml").read_text(encoding="utf-8"))
    grass = [s for s in surf["surfaces"].values() if "moor_verge" in s["materials"]] if "surfaces" in surf else \
        [s for s in surf.values() if isinstance(s, dict) and "moor_verge" in (s.get("materials") or [])]
    assert grass and all("moor_verge_mtn" in s["materials"] for s in grass)   # drives as moor_verge


def test_copy_of_follows_earlier_items():
    cfg = {"materials": {"a": {"colour": [1, 2, 3], "maps_of": "x"}},
           "texture_budget": {"enabled": True, "items": {
               "one": {"on": True, "set": {"materials.a.colour": [4, 5, 6]}},
               "two": {"on": True, "set": {"materials.b": {"copy_of": "materials.a", "maps_of": None}}}}}}
    out = texbudget.apply(cfg)
    assert out["materials"]["b"] == {"colour": [4, 5, 6], "maps_of": None}
    assert out["materials"]["a"]["maps_of"] == "x"        # a deep copy: the source is untouched


def test_item_off_no_material_and_switch_does_nothing():
    raw = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    raw["texture_budget"]["items"]["moor_verge_rough"]["on"] = False
    c = texbudget.apply(raw)
    assert "moor_verge_mtn" not in c["materials"] and c["materials"]["moor_verge"]["maps_of"] == "scrub"
    old = moor_verge.MATERIAL[0]
    try:
        assert moor_verge.configure_material({"scenery": {"mountain_verge_material": {**MAT, "enabled": False}}}) is None
        out = np.array(["moor_verge", "scrub"])
        assert moor_verge.own_material(out, np.array([True, False]), np.zeros(2), np.zeros(2)) is out
    finally:
        moor_verge.MATERIAL[0] = old


def test_own_material_only_on_the_mountain():
    old = moor_verge.MATERIAL[0]
    try:
        assert moor_verge.configure_material(CFG)["material"] == "moor_verge_mtn"
        pts = []
        for a in (41500, 47250, 49500, 56900):             # Guthrie's side, Black Hut, the Bungalow, Brandish
            _, p = _centre(a, a + 1)
            pts.append(p[0])
        pts = np.array(pts)
        out = np.array(["moor_verge"] * 4 + ["scrub"])
        sel = np.array([True] * 4 + [False])
        e = np.r_[pts[:, 0], 0.0]
        n = np.r_[pts[:, 1], 0.0]
        res = moor_verge.own_material(out, sel, e, n)
        assert list(res) == ["moor_verge", "moor_verge_mtn", "moor_verge_mtn", "moor_verge", "scrub"]
    finally:
        moor_verge.MATERIAL[0] = old


def test_vertex_colour_is_moor_verges():
    import fieldtint
    import vcol
    assert moor_verge.ALIAS["moor_verge_mtn"] == "moor_verge"
    old = fieldtint.ORIGIN[0]
    try:
        _, p = _centre(47250, 47251)
        fieldtint.ORIGIN[0] = (float(p[0, 0]) - 5.0, float(p[0, 1]))
        xy = np.array([[1.0, 2.0], [5.0, 0.5], [40.0, 3.0]])
        a, b = vcol.colours("moor_verge", xy), vcol.colours("moor_verge_mtn", xy)
        assert a is not None and np.array_equal(a, b)
    finally:
        fieldtint.ORIGIN[0] = old


@pytest.fixture
def banded():
    import moortint
    moortint._road()
    old = moor_verge.BAND[0]
    moor_verge.configure_band(CFG)
    st, pts = _centre(47150, 47350)
    sc, surf, lay = _Sc(st, pts, 2.0), _Surface(pts), _Lay()
    n = moor_verge.band(sc, lay, surf, lambda *q: q, 0, 1.0, np.ones(len(st), bool), -1e9)
    yield sc, surf, lay, n
    moor_verge.BAND[0] = old


def test_band_continuous_at_the_tarmac_low_and_clear_of_the_fence(banded):
    sc, surf, lay, (n0, n1) = banded
    assert lay.kinds == {"MoorCover"}
    assert 1000 < n0 < 2600                                 # about 10 card-metres a metre of road, cut at the fence
    assert 0 < n1 < 0.2 * n0                                # the far level: a quarter of the pieces, end to end
    f0 = [f[1] for f in lay.faces if f[0] == 0]
    feet = np.concatenate([f[:2] for f in f0])[:, :2]
    _, o, _ = surf.station_offset(feet[:, 0], feet[:, 1])
    past = o - 3.3
    assert past.min() > 0.03 and past.max() < 2.0 - 0.4 + 0.01   # from the edge line, not on the tarmac; 0.4 m clear of the fence at 2 m
    tops = np.concatenate([f[2:] for f in f0])
    assert tops[:, 2].max() <= BAND["max_h_m"] - 0.05 + 1e-6   # never over max_h_m (feet 0.05 m below the ground)
    assert tops[:, 2].std() > 0.03                         # tops vary card by card
    # the near half-metre covered along most of the 200 m
    s_near = np.unique(np.round(surf.station_offset(feet[past < 0.5, 0], feet[past < 0.5, 1])[0]))
    assert len(s_near) > 0.8 * 200


def test_band_is_short_slanted_pieces_not_rows(banded):
    """The coordinator's reading of round 3's first pass: six long rows read as terraces. Now short pieces slanting
    across the band at varied offsets: no offset holds a long run of cards along the road."""
    sc, surf, lay, _ = banded
    f0 = [f[1] for f in lay.faces if f[0] == 0]
    a = np.array([f[0, :2] for f in f0])
    b = np.array([f[1, :2] for f in f0])
    _, oa, _ = surf.station_offset(a[:, 0], a[:, 1])
    _, ob, _ = surf.station_offset(b[:, 0], b[:, 1])
    slant = np.abs(ob - oa)
    assert (slant > 0.05).mean() > 0.5                     # most cards cross the band at an angle
    hist, _ = np.histogram(oa - 3.3, bins=np.arange(0.0, 2.0, 0.1))
    assert hist.max() < 3.0 * hist[hist > 0].mean()        # no row: the offsets spread, no level ridges


def test_band_pieces_settings():
    pc = CFG["scenery"]["mountain_band"]["pieces"]
    assert 0.0 <= pc["v_from"] <= 0.35                     # a little of the strip's foot left off
    lo, hi = pc["len_m"]
    assert 0.5 <= lo < hi <= 5.0 and pc["slant"] > 0       # short pieces at an angle, not long rows
    assert pc["edge_pow"] >= 1.0                           # more of them at the edge


def test_ribbon_v_from_default_unchanged():
    import moorart

    class M:
        def __init__(self):
            self.uv = []

        def face(self, pts, n, uv, tint=None, vn=None):
            self.uv.append(uv)
    m0, m1 = M(), M()
    pts, z, h = np.array([[0.0, 0.0], [1.0, 0.0]]), np.zeros(2), np.full(2, 0.3)
    tw = np.array([[0.0, 1.0], [0.0, 1.0]])
    t = [(1.0, 1.0, 1.0)] * 2
    moorart.ribbon(m0, lambda *q: q, pts, z, h, tw, "fringe_green", t, t)
    moorart.ribbon(m1, lambda *q: q, pts, z, h, tw, "fringe_green", t, t, v_from=0.0)
    assert m0.uv == m1.uv and m0.uv[0][0][1] == moorart.strip_rect("fringe_green")[1]   # the lowland swards as before


def test_band_not_off_the_mountain_and_off_restores():
    import moortint
    moortint._road()
    old = moor_verge.BAND[0]
    try:
        moor_verge.configure_band(CFG)
        for a in (41700, 57000):
            st, pts = _centre(a, a + 150)
            lay = _Lay()
            assert moor_verge.band(_Sc(st, pts, 5.0), lay, _Surface(pts), lambda *q: q, 0, 1.0,
                                   np.ones(len(st), bool), -1e9) == (0, 0), a
        assert moor_verge.configure_band({"scenery": {"mountain_band": {**BAND, "enabled": False}}}) is None
        assert moor_verge.band(None, None, None, None, 0, 1.0, np.ones(3, bool), 0.0) == (0, 0)
    finally:
        moor_verge.BAND[0] = old
