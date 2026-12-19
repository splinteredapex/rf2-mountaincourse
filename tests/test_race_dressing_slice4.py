"""T-105 slice 4 (19 Dec 2026): Governor's nose and island as the films show them, the sentry box's form, banded bales
with flat ends, the Bungalow's blocks and bales placed again against the mapped buildings, St Ninian's air fence as a
cushion, Milntown's closure, and shrubs kept out of the race barriers. Every piece behind its own switch; false = lap
0.40.15."""
import math
import re
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import corner_planting as cp  # noqa: E402
import raceday  # noqa: E402
import street_furniture as sf  # noqa: E402

DRESS = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))
LMK = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))
RD = DRESS["race_day"]
TEXT = (ROOT / "config/dressing.yaml").read_text(encoding="utf-8")


class _Lay:
    def __init__(self):
        self.n, self.v = {}, []

    def look(self, kind, look, e, n, pts, normal=None, corners=True):
        self.n[(kind, look)] = self.n.get((kind, look), 0) + 1
        self.v += [tuple(p) for p in pts]

    def textured(self, kind, look, e, n, pts, normal=None, corners=True, house=(1.0, 1.0, 1.0)):
        self.look(kind, look, e, n, pts)

    def mesh(self, kind, mat, e, n):
        lay = self

        class M:
            def face(self, pts, normal=None, uv=None, tint=None, vn=None):
                lay.n[(kind, mat)] = lay.n.get((kind, mat), 0) + 1
                lay.v += [tuple(p) for p in pts]
        return M()


def P(x, y, z):
    return np.array([float(x), float(y), float(z)])


def test_slice4_switches_on_and_appended_last():
    s4 = RD["slice4"]
    for k in ("sentry_box", "clips", "bales", "bungalow", "air_rows", "mouth_closures", "barrier_keepout"):
        assert s4.get(k) is True, k
    # appended after bungalow_t103, so the lines the film-anchor ledgers pin do not move
    keys = list(RD)
    assert keys.index("slice4") > keys.index("bungalow_t103")
    for k in ("slice4_clip", "slice4_bale_poses", "slice4_row_moves", "slice4_run_setback", "slice4_piece_moves",
              "slice4_air_rows", "slice4_mouth_closures", "slice4_keepout"):
        assert keys.index(k) > keys.index("bungalow_t103"), k
    # every switch says what false restores
    for k in s4:
        assert re.search(rf"#\s+{k}:.*", TEXT), k


def test_governors_air_fence_clipped_on_the_left_only():
    (c,) = RD["slice4_clip"]
    assert c["side"] == "L" and c["kinds"] == ["air"] and c["from_m"] <= 59797 and c["to_m"] >= 59895
    assert "1,237.0-1,242.8" in c["why"]


def test_bungalow_row_moved_clear_of_the_rails():
    raceday._MF.clear()
    try:
        mf = raceday.mouth_fixes()
    finally:
        raceday._MF.clear()
    e = next(e for e in mf["rows"] if e.get("side") == "R" and float(e.get("from_m", 0)) == 49596)
    assert float(e["to_from_m"]) == 49604 and float(e["to_to_m"]) == 49639
    # the near tram rail crosses the forecourt at 16 m right from 49,644: the blocks end before it
    assert float(e["to_to_m"]) < 49644
    (rs,) = RD["slice4_run_setback"]
    assert rs["was_from_m"] == 49596 and rs["from_m"] == 49604 and rs["to_m"] == 49639
    (pm,) = RD["slice4_piece_moves"]
    assert pm["from_m"] == 49592 and pm["count"] == 5 and pm["to_to_m"] < 49604
    # the original rows stay where they were, unswitched (false = as 0.40.15)
    assert any(e.get("to_to_m") == 49625 for e in RD["mouth_fixes"]["rows"] if e.get("from_m") == 49596)


def test_st_ninians_air_row_is_a_cushion():
    (ar,) = RD["slice4_air_rows"]
    assert (ar["from_m"], ar["to_m"], ar["side"]) == (395, 430, "R")
    assert 1.0 <= ar["h_m"] <= 1.25 and ar["depth_m"] > 0.6 and ar["no_banner"] is True
    assert any(e["from_m"] == 395 and e["to_m"] == 430 and e["side"] == "R" for e in RD["survey_barriers"]["extra"])


def test_milntown_closure():
    (mc,) = RD["slice4_mouth_closures"]
    assert mc["at_m"] == 36890 and mc["side"] == "R" and mc["mat"] == "barrier_yellow"
    assert "747" in mc["why"]


def test_sentry_box_v2_form():
    lay = _Lay()
    sf.sentry_box_v2(lay, 0.0, 0.0, 0.0, np.array([1.0, 0.0]), np.array([0.0, 1.0]), P)
    tris = sum(lay.n.values())
    assert 60 <= tris <= 400
    z = np.array(lay.v)[:, 2]
    assert 2.2 <= z.max() <= 2.6


def test_bale_bands_and_flat_ends():
    lay0, lay1 = _Lay(), _Lay()
    try:
        sf.BALE_V4[0] = False
        sf.round_bale(lay0, 0.0, 0.0, 0.0, np.array([1.0, 0.0]), P)
        sf.BALE_V4[0] = True
        sf.round_bale(lay1, 0.0, 0.0, 0.0, np.array([1.0, 0.0]), P)
    finally:
        sf.BALE_V4[0] = False
    assert sum(lay1.n.values()) > sum(lay0.n.values())
    for pz in [p for e in RD["slice4_bale_poses"] for p in e["poses"]]:
        assert pz in ("up", "along", "across")


def test_keepout_room_and_shrub():
    T = np.array([[[0.0, 0.0], [2.0, 0.0], [2.0, 0.6]], [[0.0, 0.0], [2.0, 0.6], [0.0, 0.6]]])
    grid = {}
    for i, t in enumerate(T):
        lo, hi = np.floor(t.min(axis=0)), np.floor(t.max(axis=0))
        for gx in range(int(lo[0]), int(hi[0]) + 1):
            for gy in range(int(lo[1]), int(hi[1]) + 1):
                grid.setdefault((gx, gy), []).append(i)
    try:
        cp.KEEP_OUT[0] = (T, grid, 0.1, 0.35)
        assert cp.keepout_room(1.0, 0.3, 1.0) == 0.0
        assert math.isclose(cp.keepout_room(1.0, 1.1, 1.0), 0.5, abs_tol=1e-6)
        assert cp.keepout_room(10.0, 10.0, 1.0) is None
        cp.STATS.clear()
        lay = _Lay()
        rng = np.random.default_rng(3)
        cp.clipped_shrub(lay.mesh("Shrubs", "hedge", 0, 0), P, 1.0, 0.4, 0.0, 0.8, 0.6, rng, (1, 1, 1))
        assert cp.STATS.get("keepout_dropped") == 1 and not lay.n      # inside the fence: not drawn
        rng = np.random.default_rng(3)
        cp.clipped_shrub(lay.mesh("Shrubs", "hedge", 0, 0), P, 1.0, 1.0, 0.0, 0.8, 0.6, rng, (1, 1, 1))
        assert cp.STATS.get("keepout_shrunk") == 1
        y = np.array(lay.v)[:, 1]
        assert y.min() > 0.6                                            # outside the fence (gap_m less the lumps)
    finally:
        cp.KEEP_OUT[0] = None
    # off: the same call draws the whole shrub
    rng = np.random.default_rng(3)
    lay = _Lay()
    cp.clipped_shrub(lay.mesh("Shrubs", "hedge", 0, 0), P, 1.0, 0.4, 0.0, 0.8, 0.6, rng, (1, 1, 1))
    assert lay.n


def test_governors_nose_and_island_switches():
    assert LMK["corner_planting_t105_4"]["large_round"]["enabled"] is True
    nose = next(l for l in LMK["landmarks"] if l.get("name") == "Governor's Bridge hairpin nose (T-102)")
    assert nose["slice4"]["enabled"] is True
    clear = next(l for l in LMK["landmarks"] if l.get("name", "").startswith("Governor's Bridge nose, kept clear of trees"))
    assert clear["enabled"] is True and clear["circle"]["radius_m"] <= 4.0
