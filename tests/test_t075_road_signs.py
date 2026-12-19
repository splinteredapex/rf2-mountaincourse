"""T-075 (Chris's drive of 0.39.1): speed pairs level, the partner of a single added from the films, UK bend glyphs,
the Mountain's race-period signs covered. docs/road-signs-t075.md."""
import csv
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import signs  # noqa: E402
from sign_faces import Faces, SYMBOLS, UK_GLYPHS  # noqa: E402


def _bare(cfg=None):
    s = signs.Signs.__new__(signs.Signs)
    s.c = signs.load_cfg() if cfg is None else cfg
    s.faces = Faces(px_per_m=128)
    s.stats = {}
    return s


def _course(n=200, step=1.0, slope=0.0):
    """A straight course going east, 7 m wide, cross-slope `slope` (z rises to the left)."""
    st = np.arange(n) * step
    sc = SimpleNamespace(pe=st.copy(), pn=np.zeros(n), le=np.zeros(n), ln=np.ones(n), half=np.full(n, 3.5), st=st)
    return sc, (lambda x, y: np.array([slope * y]))


def _rec(i, side, h0, ground, what="speed_terminal", text="40|30"):
    return {"i": i, "side": side, "d": 1, "what": what, "text": text, "_place": ((0.0, 0.0), ground, 0.0, h0)}


def _levelled(cfg_extra=None, slope=0.0, grounds=(0.0, 0.0), heights=(2.1, 1.5)):
    s = _bare({"pair_level": {"enabled": True, "kinds": ["speed_terminal", "speed"], "max_gap_m": 15,
                              "max_raise_m": 0.8, **(cfg_extra or {})}})
    s.sc, s.surface = _course(slope=slope)
    s.s_map, s.step = s.sc.st, 1.0
    a, b = _rec(50, 1, heights[0], grounds[0]), _rec(53, -1, heights[1], grounds[1])
    s.recs = [a, b, _rec(150, 1, 1.5, 0.0)]                 # a single far down the road
    s.pair_level()
    return s, a, b


def test_union_mills_pair_one_height():
    """The 0.39.1 fault: footway 2.1 m on the left, verge 1.5 m on the right, plates 0.6 m apart. Now one height."""
    s, a, b = _levelled()
    za, zb = a["_place"][1] + a["_place"][3], b["_place"][1] + b["_place"][3]
    assert abs(za - zb) < 1e-6 and abs(a["_place"][3] - 2.1) < 1e-6 and abs(b["_place"][3] - 2.1) < 1e-6
    assert s.stats["speed_pairs_levelled"] == 1 and s.stats["speed_signs_single"] == 1
    assert a["pair_with"].endswith("R") and b["pair_with"].endswith("L")


def test_cross_slope_tops_level_and_never_below_own_height():
    s, a, b = _levelled(slope=0.1, grounds=(0.4, -0.3), heights=(1.5, 1.5))   # raise 0.7 m, under max_raise_m
    za, zb = a["_place"][1] + a["_place"][3], b["_place"][1] + b["_place"][3]
    assert abs(za - zb) < 1e-6
    assert a["_place"][3] >= 1.5 - 1e-6 and b["_place"][3] >= 1.5 - 1e-6


def test_steep_cross_slope_keeps_own_edge_height():
    s, a, b = _levelled(slope=0.5, grounds=(2.0, -2.0), heights=(1.5, 1.5))
    assert s.stats["speed_pairs_not_level_steep"] == 1
    assert b["_place"][3] - 1.5 <= 0.8 + 1e-6


def test_pair_level_off_is_0391():
    s, a, b = _levelled(cfg_extra={"enabled": False})
    assert a["_place"][3] == 2.1 and b["_place"][3] == 1.5 and "pair_with" not in a


def test_pair_key_reads_limits_and_covered_text():
    s = _bare({"pair_level": {"kinds": ["speed_terminal", "speed"]}})
    assert s.pair_key({"what": "speed_terminal", "text": "50|NSL", "d": 1}) == ("50", 1)
    assert s.pair_key({"what": "speed_terminal", "text": "50 (covered: race-period sign, video_car2022)", "d": 1}) == ("50", 1)
    assert s.pair_key({"what": "speed:30", "text": "30 terminal on a yellow board", "d": -1}) == ("30", -1)
    assert s.pair_key({"what": "bend_left", "text": "", "d": 1}) is None


def test_overlay_replaces_and_adds(tmp_path):
    (tmp_path / "ov.csv").write_text("sign,map_station_m,side,replaces\nboard,100,L,speed_terminal@100@L\nspeed_terminal,200,R,\n",
                                     encoding="utf-8")
    s = _bare()
    s.sc = SimpleNamespace(root=tmp_path, work=tmp_path)
    rows = [{"sign": "speed_terminal", "map_station_m": "100", "side": "L"},
            {"sign": "speed_terminal", "map_station_m": "100", "side": "R"}]
    out = s.audit_overlay(rows, {"overlay": {"enabled": True, "csv": "ov.csv"}})
    assert [(r["sign"], r["side"]) for r in out] == [("speed_terminal", "R"), ("board", "L"), ("speed_terminal", "R")]
    assert all("replaces" not in r for r in out)
    assert s.audit_overlay(rows, {"overlay": {"enabled": False, "csv": "ov.csv"}}) is rows
    with pytest.raises(RuntimeError):
        s.audit_overlay(rows[1:], {"overlay": {"enabled": True, "csv": "ov.csv"}})


def test_overlay_file_replaces_rows_that_exist_and_is_evidenced():
    audit = list(csv.DictReader((ROOT / "data/sign_audit.csv").open(encoding="utf-8")))
    keys = {f"{r['sign']}@{r['map_station_m']}@{r['side']}" for r in audit}
    over = list(csv.DictReader((ROOT / "data/sign_audit_t075.csv").open(encoding="utf-8")))
    assert over
    for r in over:
        if r["replaces"].strip():
            assert r["replaces"].strip() in keys, r["replaces"]
        assert "video_" in " ".join(r.values()), r                 # each row names its film


def test_uk_bend_glyphs_dispatch_and_draw():
    s = _bare({"warning_glyphs": "uk"})
    for sym in ("bend_left", "bend_right", "double_bend_left", "double_bend_right"):
        assert sym in UK_GLYPHS and s.glyph_kw(sym) == {"glyph": "uk"}
    assert _bare({"warning_glyphs": ""}).glyph_kw("bend_left") == {}
    other = next(k for k in SYMBOLS if k not in UK_GLYPHS)
    assert s.glyph_kw(other) == {}
    F = Faces(px_per_m=128)
    uk = F.add("warn", 0.866, 0.75, symbol="double_bend_left", glyph="uk")
    old = F.add("warn", 0.866, 0.75, symbol="double_bend_left")
    keys = [uk, old] + [F.add("cover", 0.95, 1.0, colour=c) for c in ("white", "black")]
    keys += [F.add("backed_disc", 0.75, 1.0, disc="turn_left")]
    img = F.pack()
    assert uk != old and all(F.rects[k] for k in keys)
    tiles = [F._render(F.items[k]) for k in (uk, old)]
    assert np.abs(np.asarray(tiles[0], float) - np.asarray(tiles[1], float)).mean() > 1.0   # the drawing changed


def test_race_period_covered_and_off():
    cfg = {"race_period_signs": {"mode": "covered", "match_m": 12,
                                 "signs": [{"sign": "one_way", "side": "R", "station_m": 1000, "cover": "white"}]}}
    for mode, n in (("covered", 2), ("off", 1), ("shown", 2)):
        s = _bare({**cfg, "race_period_signs": {**cfg["race_period_signs"], "mode": mode}})
        s.s_map = np.arange(2000.0)
        face = s.faces.add("speed", 0.6, 0.6, mph=30)
        s.recs = [{"i": 1005, "side": -1, "what": "one_way", "text": "ahead", "front": [face], "rear": []},
                  {"i": 1005, "side": 1, "what": "one_way", "text": "ahead", "front": [face], "rear": []}]
        s.race_period()
        assert len(s.recs) == n, mode
        r = next(x for x in s.recs if x["side"] == 1)
        assert r["front"] == [face]                                 # the left one is not listed
        if mode == "covered":
            c = next(x for x in s.recs if x["side"] == -1)
            assert s.faces.items[c["front"][0]]["kind"] == "cover" and c["rear"] == c["front"]
            assert "covered" in c["text"]


def test_config_switches_on():
    c = signs.load_cfg()
    assert c["pair_level"]["enabled"] and c["warning_glyphs"] == "uk"
    assert c["sign_audit"]["overlay"]["enabled"] and c["race_period_signs"]["mode"] == "covered"
    assert len(c["race_period_signs"]["signs"]) >= 10


def test_sign_level_check_finds_a_plate(tmp_path):
    """tools/sign_level_check.py reads a plate's lower edge and its post foot from the OBJ (x east, y up, z -north)."""
    import sign_level_check as slc
    obj = ["o Signs_s01_road_signs",
           "v 10 2.0 -5", "v 10.6 2.0 -5", "v 10.6 2.6 -5", "v 10 2.6 -5",          # plate 0.6 x 0.6, lower edge 2.0
           "v 10.28 0.2 -5", "v 10.32 0.2 -5", "v 10.32 2.0 -5", "v 10.28 2.0 -5",  # post from 0.2
           "f 1 2 3 4", "f 5 6 7 8"]
    (tmp_path / "scenery.obj").write_text("\n".join(obj) + "\n", encoding="utf-8")
    P = slc.sign_plates(tmp_path)
    assert len(P) == 1
    cx, cy, foot, top, w, post = P[0]
    assert abs(foot - 2.0) < 1e-6 and abs(top - 2.6) < 1e-6 and abs(w - 0.6) < 1e-6 and abs(post - 0.2) < 1e-6
    assert abs(cy - 5.0) < 1e-6
