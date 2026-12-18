"""T-082: what stands on a junction's tarmac takes its foot from the tarmac (Chris, drive of 0.39.1, 18 Dec 2026:
"Barriers are sunk into ground at ballacraine junction"). scenery.junction_layouts.barriers_on_pads."""
import sys
from pathlib import Path

import numpy as np
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import junction_layouts as jl  # noqa: E402
import scenery  # noqa: E402


class _Pad:
    """A 20 m square of tarmac at 10.0 m; the ground model under it lies 0.28 m lower."""
    pad = shapely.box(0, 0, 20, 20)

    def covers(self, e, n, margin=0.0):
        return shapely.contains_xy(self.pad, np.atleast_1d(e), np.atleast_1d(n))

    def z(self, e, n):
        return np.full(len(np.atleast_1d(e)), 10.0)


class _Ground(scenery.Surface):
    def __init__(self):
        pass

    def __call__(self, e, n):
        e = np.atleast_1d(np.asarray(e, float))
        return np.where((e >= -3) & (e <= 23), 9.72, 10.0)

    def station_offset(self, e, n):
        return "passed through"


def _layouts(**cfg):
    return jl.Layouts([_Pad()], cfg)


def test_switch_ships_on():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]["junction_layouts"]
    assert c["barriers_on_pads"] is True


def test_stand_lifts_only_the_points_on_a_pad():
    z = _layouts().stand([5.0, 19.9, 21.0, 100.0], [5.0, 10.0, 10.0, 5.0], [9.72, 9.72, 9.72, 10.0])
    assert np.allclose(z, [10.0, 10.0, 9.72, 10.0])
    assert np.allclose(_layouts().stand([5.0], [5.0], [10.4]), [10.4]), "never lowered (a kerbed island's top)"


def test_a_race_barrier_on_the_pad_stands_on_it_and_the_switch_restores_0391():
    sc = scenery.Scenery.__new__(scenery.Scenery)
    g = _Ground()
    sc.junction_layouts = _layouts()
    s = sc._on_pads(g)
    assert isinstance(s, scenery.OnPads) and np.allclose(s([5.0, 30.0], [5.0, 5.0]), [10.0, 10.0])
    assert s.station_offset(0, 0) == "passed through"
    sc.junction_layouts = _layouts(barriers_on_pads=False)
    assert sc._on_pads(g) is g and np.allclose(g([5.0], [5.0]), [9.72])
    sc.junction_layouts = None
    assert sc._on_pads(g) is g
    sc.junction_layouts = _layouts()
    fixed = lambda e, n: np.full(len(np.atleast_1d(e)), 3.0)       # noqa: E731  a landmark's own level
    assert sc._on_pads(fixed) is fixed
