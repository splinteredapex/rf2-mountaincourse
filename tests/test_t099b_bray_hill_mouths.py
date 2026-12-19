"""T-099 (second part, 19 Dec 2026): front-garden walls stop at side-road mouths (scenery.garden_walls_stop_at_mouths).

MEASURED on the 0.40.3 lap and section b099a (0.0-1.3 km, tools/walls_on_pad.py): the hand pieces of
scenery.front_garden_walls ran across the mouths of High View Road (565 R), Inner Circle (672 R), Hildesley Road (737 L)
and High View Road's lower end (803 R) at the top of Bray Hill. With the switch on the four objects left the tarmac.
docs/piers-and-gates.md (T-099b) and docs/junctions/bray-hill-side-roads.md."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def _scenery_cfg():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def _fake(junc_rows=(), tarmac=None):
    """A straight road east along y = 0, a station a metre, 3 m half width; the right side's mouth rows given."""
    from scenery import Scenery

    class Fake:
        pass

    f = Fake()
    f.st = np.arange(0.0, 101.0)
    f.pe, f.pn = f.st.copy(), np.zeros_like(f.st)
    f.le, f.ln = np.zeros_like(f.st), np.ones_like(f.st)      # left normal: north
    f.half = np.full(len(f.st), 3.0)
    f.junc = np.zeros((len(f.st), 2), bool)
    for r in junc_rows:
        f.junc[r, 1] = True
    f.stats = {}
    f._on_junction_tarmac = (lambda e, n: np.zeros(len(e), bool)) if tarmac is None else tarmac
    f.cut = lambda *a: Scenery._garden_piece_mouths(f, *a)

    def at(s_, off):
        i = int(np.argmin(np.abs(f.st - s_)))
        return np.array([f.pe[i] + f.le[i] * off, f.pn[i] + f.ln[i] * off]), i

    def off_at(s_):
        _, i = at(s_, 0.0)
        return -(f.half[i] + 2.0 + 0.125), i
    return f, at, off_at


def test_switch_on_in_config():
    c = _scenery_cfg()
    assert c["garden_walls_stop_at_mouths"] is True
    # the Bray Hill hand pieces it acts on are still there (the rule cuts them, the data is unchanged)
    runs = c["front_garden_walls"]["runs"]
    assert any(r["side"] == "R" and r["from_m"] == 444 for r in runs)
    assert any(r["side"] == "L" and r["from_m"] == 690 for r in runs)


def test_piece_stops_at_the_mouth_corners_with_a_pier_each_side():
    f, at, off_at = _fake(junc_rows=range(45, 56))           # mouth rows 45-55 m on the right
    lens, piers, gates = f.cut(1, 20.0, 80.0, 0.25, off_at, at, [(20.0, 30.0), (31.0, 80.0)], [20.0, 30.0, 31.0, 80.0],
                               [(30.0, 31.0)])
    assert len(lens) == 3
    assert lens[0] == (20.0, 30.0)
    assert lens[1][0] == 31.0 and 44.0 < lens[1][1] < 45.0      # stops just short of the first mouth row
    assert 55.0 < lens[2][0] < 56.0 and lens[2][1] == 80.0
    assert any(abs(p - lens[1][1]) < 0.05 for p in piers) and any(abs(p - lens[2][0]) < 0.05 for p in piers)
    assert gates == [(30.0, 31.0)]
    assert f.stats["garden_walls_mouth_cuts"] == 1


def test_gate_and_piers_inside_a_mouth_go():
    f, at, off_at = _fake(junc_rows=range(45, 56))
    lens, piers, gates = f.cut(1, 20.0, 80.0, 0.25, off_at, at, [(20.0, 49.0), (51.0, 80.0)], [20.0, 49.0, 51.0, 80.0],
                               [(49.0, 51.0)])
    assert gates == []
    assert not any(45.0 <= p <= 55.0 for p in piers)
    assert all(not (s0 < 50.0 < s1) for s0, s1 in lens)


def test_ribbon_beyond_the_rows_counts():
    # a slanted way's ribbon under the wall beyond its mouth rows (_on_junction_tarmac), no rows on this side
    f, at, off_at = _fake(tarmac=lambda e, n: (e > 60.0) & (e < 66.0))
    lens, _, _ = f.cut(1, 20.0, 80.0, 0.25, off_at, at, [(20.0, 80.0)], [20.0, 80.0], [])
    # within a station step (the wall's points snap to the nearest station, as in the build)
    assert len(lens) == 2 and lens[0][1] < 61.0 and lens[1][0] > 65.0


def test_nothing_blocked_returns_the_piece_unchanged():
    f, at, off_at = _fake(junc_rows=range(45, 56))
    args = ([(60.0, 70.0), (71.0, 80.0)], [60.0, 70.0, 71.0, 80.0], [(70.0, 71.0)])
    assert f.cut(1, 60.0, 80.0, 0.25, off_at, at, *args) == args
    f2, at2, off2 = _fake(junc_rows=range(45, 56))
    # the left side's rows are empty: a left piece over the same stations is untouched
    assert f2.cut(0, 20.0, 80.0, 0.25, off2, at2, [(20.0, 80.0)], [20.0, 80.0], []) == ([(20.0, 80.0)], [20.0, 80.0], [])
    assert "garden_walls_mouth_cuts" not in f.stats
