"""T-064 moor_far (20 Dec 2026): the open moor's hillsides at 100 m to 3 km (docs/far-view.md "T-064 (20 Dec 2026)").

Two switches, both on:
  texture_budget.items.moor_far_luma   the open moor's IBL overlay (smc_scrub/moor_grass/moor_verge_Ova) carries brightness
                                       only (pipeline/materials_json.write_scenery, overlay_chroma)
  moor_measured.near_reach             the measured Sentinel-2 pattern eased in at 20-70 m from the centre line instead of
                                       40-160 m (pipeline/moortint.reach / weight)
The checks: each ships on; off, the configuration and the maps / vertex colours are exactly as before; brightness-only
keeps the overlay's brightness and mean; no road material is named; the sea, the far coast and the far land are not
touched; the film tone keeps its old distances."""
import copy
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import fieldtint  # noqa: E402
import materials_json  # noqa: E402
import moortint  # noqa: E402
import texbudget  # noqa: E402
import textures  # noqa: E402

RAW = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
ITEM = RAW["texture_budget"]["items"]["moor_far_luma"]
MOOR_OPEN = {"scrub", "moor_grass", "moor_verge"}


def _applied(off=False):
    cfg = copy.deepcopy(RAW)
    if off:
        cfg["texture_budget"]["items"]["moor_far_luma"] = {**ITEM, "on": False}
    return texbudget.apply(cfg)


def _without():
    cfg = copy.deepcopy(RAW)
    del cfg["texture_budget"]["items"]["moor_far_luma"]
    return texbudget.apply(cfg)


def test_switches_ship_on():
    assert texbudget.item_on(ITEM)
    assert RAW["moor_measured"]["near_reach"]["enabled"] is True
    cfg = _applied()
    for m in MOOR_OPEN:
        assert cfg["pbr"]["scenery"]["materials"][m]["overlay_chroma"] == 0.0


def test_luma_off_is_the_config_before():
    off, base = _applied(off=True), _without()
    off.pop("texture_budget"), base.pop("texture_budget")
    assert off == base
    for m, e in base["pbr"]["scenery"]["materials"].items():
        assert "overlay_chroma" not in (e or {}), m


def test_item_names_only_the_open_moor():
    paths = list(ITEM["set"])
    assert {p.split(".")[3] for p in paths} == MOOR_OPEN
    assert all(p.startswith("pbr.scenery.materials.") and p.endswith(".overlay_chroma") for p in paths)
    road = {m for m, s in RAW["materials"].items() if isinstance(s, dict) and (
        s.get("uv") == "road" or s.get("detail") in textures.PROTECTED_DETAILS or m.startswith(("line_", "road_", "tarmac_")))}
    assert not road & MOOR_OPEN
    for p in paths:   # nothing of the sea, the far coast or the far land
        assert not any(w in p for w in ("sea", "coast", "far_land", "horizon", "farmarks"))


def _ova(m, macro):
    got = {}
    materials_json.write_scenery("t", lambda n, a, **k: got.__setitem__(n, np.array(a)), "two_stage", "moor",
                                 np.full((8, 8, 3), 0.4), (np.ones((8, 8, 3)), np.full((8, 8), 0.5), None, 2.0, "", None),
                                 macro, {"overlay": 1.0, "overlay_rough": 0.3}, m, True)
    return got["smc_t_Ova.dds"]


def test_overlay_off_is_byte_identical_and_luma_keeps_brightness():
    rng = np.random.default_rng(3)
    macro = np.clip(rng.normal(1.0, 0.15, (64, 64, 3)) * [1.1, 1.0, 0.7], 0.05, None)
    old = macro / macro.reshape(-1, 3).mean(0)     # the formula before T-064
    old = np.clip(1.0 * (old - 1) * 0.5 + 0.5, 0, 1)
    off = _ova({}, macro)
    assert np.array_equal(off[..., :3], old)
    assert np.array_equal(_ova({"overlay_chroma": 1.0}, macro), off)
    on = _ova({"overlay_chroma": 0.0}, macro)
    assert np.allclose(on[..., 0], on[..., 1]) and np.allclose(on[..., 1], on[..., 2])   # grey: brightness only
    w = np.array([0.2126, 0.7152, 0.0722])
    assert np.allclose(on[..., :3] @ w, off[..., :3] @ w, atol=1e-9)                       # the same brightness
    assert abs(on[..., :3].mean() - 0.5) < 0.01


def _with_reach(enabled, fn):
    st = moortint.settings()
    old = st.get("near_reach")
    st["near_reach"] = {**(old or {}), "enabled": enabled}
    try:
        return fn()
    finally:
        if old is None:
            st.pop("near_reach")
        else:
            st["near_reach"] = old


def test_near_reach_on_and_off():
    _, P, S = moortint._road()
    p = P[np.argmin(abs(S - 54200))]
    d = np.array([0.0, 20.0, 45.0, 70.0, 100.0, 160.0, 400.0])
    e, n = p[0] + d, np.full_like(d, p[1])
    # the nearest centre-line point of a point due east may be a little nearer than d; compare with the formula
    dd, _ = moortint._road()[0].query(np.c_[e, n])

    def ease(a, b):
        t = np.clip((dd - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)
    assert _with_reach(False, lambda: moortint.reach()) == (40.0, 160.0)
    assert np.array_equal(_with_reach(False, lambda: moortint.weight(e, n)), ease(40.0, 160.0))
    assert _with_reach(True, lambda: moortint.reach()) == (20.0, 70.0)
    assert np.allclose(_with_reach(True, lambda: moortint.weight(e, n)), ease(20.0, 70.0))
    # the film tone keeps 40-160 either way
    for on in (False, True):
        assert _with_reach(on, lambda: moortint.reach(tone=True)) == (40.0, 160.0)
        assert np.array_equal(_with_reach(on, lambda: moortint.weight(e, n, tone=True)), ease(40.0, 160.0))


def test_near_reach_off_vertex_colour_identical():
    """Off: the moor's vertex colour (vcol.colours: measured tint, made-up drifts' hand-over, film tone) is exactly the
    0.40.17 one, at points from the verge to 600 m."""
    import vcol
    _, P, S = moortint._road()
    p = P[np.argmin(abs(S - 54200))]
    xy = p + np.c_[np.linspace(-600, 600, 241), np.linspace(-90, 90, 241)]
    old = fieldtint.ORIGIN[0]
    fieldtint.ORIGIN[0] = (0.0, 0.0)
    try:
        st = moortint.settings()
        saved = st.pop("near_reach", None)
        try:
            ref = {m: vcol.colours(m, xy) for m in ("scrub", "moor_grass")}
        finally:
            if saved is not None:
                st["near_reach"] = saved
        off = _with_reach(False, lambda: {m: vcol.colours(m, xy) for m in ("scrub", "moor_grass")})
        on = _with_reach(True, lambda: {m: vcol.colours(m, xy) for m in ("scrub", "moor_grass")})
    finally:
        fieldtint.ORIGIN[0] = old
    for m in ref:
        assert ref[m] is not None
        assert np.array_equal(off[m], ref[m]), m
        assert not np.array_equal(on[m], ref[m]), m          # on changes the moor within 160 m
    # far from the road (beyond 160 m) on and off agree
    dd, _ = moortint._road()[0].query(xy)
    far = dd > 165
    assert far.any()
    for m in ref:
        assert np.allclose(on[m][far], ref[m][far])


def test_near_reach_touches_only_the_moor_ground():
    assert set(RAW["moor_measured"]["materials"]) == {"scrub", "moor_grass"}
    old = fieldtint.ORIGIN[0]
    fieldtint.ORIGIN[0] = (0.0, 0.0)
    try:
        for m in ("field", "moor_verge", "far_land", "water"):
            assert moortint.tint(m, np.zeros((3, 2))) is None
    finally:
        fieldtint.ORIGIN[0] = old
