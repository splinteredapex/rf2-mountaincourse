"""T-136 (20 Dec 2026): edges too open - the verge held level before a set-back film edge, the QA's places fixed from both
films, park trees dropped on open rows, two fence gaps closed (scenery.edges_open_t136; pipeline/edges_open.py;
docs/hedges.md "T-136")."""
import re
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import edges_open as eo  # noqa: E402

PARTS = ("level_verge", "fixes", "open_runs", "fence_through")


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def _p(**kw):
    return {**eo.DEFAULTS["level_verge"], "enabled": True, **kw}


def test_off_unless_asked():
    assert eo.settings({}) is None
    assert all(eo.part({}, p) is None for p in PARTS)
    off = {"edges_open_t136": {"enabled": False, "level_verge": {"enabled": True},
                               "fixes": {"enabled": True, "entries": [{"from_m": 1, "to_m": 2}]}}}
    assert eo.part(off, "level_verge") is None and eo.edge_fixes(off) == [] and eo.open_runs(off) == []
    part_off = {"edges_open_t136": {"enabled": True, "fixes": {"enabled": False, "entries": [{"from_m": 1, "to_m": 2}]}}}
    assert eo.edge_fixes(part_off) == []
    assert eo.part({"edges_open_t136": {"enabled": True}}, "level_verge") is None   # a missing part is off


def test_config_on_after_banks_r2_with_comments():
    c = _course()
    blk = c["scenery"]["edges_open_t136"]
    assert blk["enabled"] is True
    for p in PARTS:
        assert blk[p]["enabled"] is True
    keys = list(c["scenery"])
    assert keys.index("edges_open_t136") > keys.index("banks_r2")
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    i = text.index("  edges_open_t136:\n")
    assert i < text.index("\nsections:")
    block = text[text.rindex("# T-136 (20 Dec", 0, i):i]
    assert "false" in block and "0.40.23" in block and "SEEN" in block and "ESTIMATED" in block


def test_every_fix_names_both_films_or_says_estimated():
    c = _course()["scenery"]
    fixes = eo.edge_fixes(c)
    assert len(fixes) >= 20
    for f in fixes:
        assert f["side"] in ("L", "R", "B") and float(f["from_m"]) < float(f["to_m"])
        assert re.search(r"\d+(\.\d)? s", f["why"]), f
        assert ("2023" in f["why"] and "car" in f["why"]) or "ESTIMATED" in f["why"], f
    at = {(f["side"], round((f["from_m"] + f["to_m"]) / 2, -1)) for f in fixes}
    for side, st in (("R", 14240), ("R", 31510), ("L", 21375), ("R", 15205), ("R", 35642), ("L", 51460)):
        assert any(s == side and abs(m - st) < 200 for s, m in at), (side, st)
    runs = eo.open_runs(c)
    assert any(r["side"] == "L" and r["from_m"] <= 18265 <= r["to_m"] for r in runs)


def test_winners_take_rank_then_fixes():
    rows = [{"kind": "edge", "film": "a", "confidence": "high", "side": "R", "station_from_m": "0", "station_to_m": "30",
             "value": "hedge", "setback": "3-5", "notes": "hedge"},
            {"kind": "edge", "film": "b", "confidence": "high", "side": "B", "station_from_m": "0", "station_to_m": "20",
             "value": "stone_wall", "setback": "1", "notes": "wall"}]
    rank = {("a", "high"): 5, ("b", "high"): 2}
    w = eo.winners(rows, rank, [{"from_m": 20, "to_m": 30, "side": "R", "value": "sod_bank", "setback": "2"}], [], 5)
    assert w[("R", 0)][0] == "hedge" and w[("L", 0)][0] == "stone_wall" and w[("R", 2)][:2] == ("sod_bank", "2")


def _strip(n=60, fall=2.0):
    """A straight road, half width 3 m; columns at the corridor's offsets each side; the land falls 1 in 2 past 2 m."""
    cols = np.array([0.0, 3.05, 3.5, 5.0, 8.0, 12.0, 17.0])
    off = np.r_[cols, -cols[1:]][None, :].repeat(n, 0)
    h2 = np.full_like(off, 3.0)
    beyond = np.abs(off) - 3.0
    Z = -np.clip(beyond - 2.0, 0, None) * fall / 2.0
    Z[np.abs(off) < 3.0] = 0.0
    return Z, off, h2, beyond


def test_level_reach_needs_setback_and_no_fall_note():
    st = np.arange(0.0, 60.0)
    p = _p()
    sb = {"0": 0.2, "1": 1.0, "2": 2.0, "3-5": 4.0}
    r = eo.level_reach(p, {("R", 1): ("hedge", "3-5", "hedge with wide grass verge"),
                           ("R", 2): ("hedge", "1", "hedge"),
                           ("R", 3): ("hedge", "3-5", "hedge; the field falls away below the road"),
                           ("L", 1): ("fence_timber", "3-5", "fence")}, st, lambda s, d: sb.get(s, d))
    assert r[15, 1] == 4.0 + eo.BACK_M["hedge"] + p["pad_m"]
    assert r[25, 1] == 0 and r[35, 1] == 0 and r[15, 0] == 0


def test_level_ground_only_raises_held_run_and_fades():
    Z, off, h2, beyond = _strip()
    reach = np.zeros((len(Z), 2))
    reach[20:40, 1] = 6.0                      # right side held out to 6 m past the edge
    skip = np.zeros_like(reach, bool)
    skip[38:40, 1] = True
    p = _p()
    Z2, held = eo.level_ground(p, Z, off, h2, reach, skip, 1.0)
    right = off < 0
    assert (Z2 >= Z - 1e-9).all()
    k = 30
    on = right[k] & (beyond[k] > 0.3) & (beyond[k] <= 9.1)
    assert (Z2[k][on] >= -p["drop_m"] - 1e-9).all() and Z[k][on].min() < -2.0
    assert Z2[k][right[k] & (beyond[k] > 10)].max() < -1.0           # the land past the edge's back still falls
    assert np.allclose(Z2[k][~right[k]], Z[k][~right[k]])            # the other side untouched
    assert np.allclose(Z2[5], Z[5])                                  # beyond the fade
    mid = Z2[15][right[15] & (np.abs(beyond[15] - 5.0) < 0.1)]
    assert Z[15][right[15] & (np.abs(beyond[15] - 5.0) < 0.1)] < mid < -p["drop_m"]   # fading in
    assert 15 <= held <= 20


def test_fence_through_keeps_only_far_wire_fence_in_its_entry():
    c = {"edges_open_t136": {"enabled": True, "fence_through": {"enabled": True, "entries": [
        {"from_m": 100, "to_m": 120, "side": "L"}]}}}
    st = np.arange(90.0, 131.0, 2.0)
    val = np.array(["fence_post_wire"] * len(st), dtype=object)
    sbk = np.array(["5+"] * len(st), dtype=object)
    sbk[st == 110] = "1"
    m = eo.fence_through(c, "L", st, val, sbk)
    assert m[(st >= 100) & (st <= 120) & (st != 110)].all() and not m[(st < 100) | (st > 120) | (st == 110)].any()
    assert not eo.fence_through(c, "R", st, val, sbk).any()
    assert not eo.fence_through({}, "L", st, val, sbk).any()
    cc = _course()["scenery"]
    assert eo.part(cc, "fence_through") and any(e["from_m"] <= 51434 and e["to_m"] >= 51484
                                                for e in cc["edges_open_t136"]["fence_through"]["entries"])
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    assert "gap &= ~edges_open.fence_through(self.c, side, st0, val, sbk)" in src


def test_scenery_and_build_track_call_it():
    src = (ROOT / "pipeline/scenery.py").read_text(encoding="utf-8")
    assert "def level_verges" in src and "edges_open.edge_fixes(self.c)" in src and "edges_open.open_runs(self.c)" in src
    bt = (ROOT / "pipeline/build_track.py").read_text(encoding="utf-8")
    assert bt.index("scn.level_verges(Z, off2, h2)") > bt.index("scn.kerb_raise(off2, h2, side)")
