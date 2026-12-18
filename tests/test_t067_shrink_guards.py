"""T-067: the grow-and-shrink steps check their result (review-v0.39.0, 2.5). The geometry library's shrink can fail and
return nothing; on the 0.39.0 lap build it did, for a junction pad. The collision outlines and the corner fillets did the
same thing unchecked."""
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import collision  # noqa: E402
import junction_layouts as jl  # noqa: E402

EMPTY = lambda p, d: Polygon()  # noqa: E731  (a shrink that fails as the 0.39.0 lap's did)


def test_collision_closing_is_as_before_when_the_shrink_works():
    two = unary_union([box(0, 0, 2, 0.3), box(2.3, 0, 4, 0.3)])          # two panels, a 0.3 m joint
    r, how = collision.close_gaps(two, 0.25)
    assert how == 0
    assert r.equals(two.buffer(0.25, join_style="mitre").buffer(-0.25, join_style="mitre"))
    assert r.geom_type == "Polygon"                                       # the joint is bridged


def test_collision_closing_survives_a_failed_shrink():
    two = unary_union([box(0, 0, 2, 0.3), box(2.3, 0, 4, 0.3)])
    r, how = collision.close_gaps(two, 0.25, (EMPTY, *collision.GAP_CLOSINGS[1:]))
    assert how == 1 and r.area >= two.area                               # the next way closed it
    r, how = collision.close_gaps(two, 0.25, (EMPTY, EMPTY))
    assert how == -1 and r.equals(two)                                   # no way worked: the outline as it was


def test_a_wall_keeps_its_collision_when_the_shrink_fails(monkeypatch):
    v = np.array([[0, 0, 0], [6, 0, 0], [6, 0.5, 0], [0, 0.5, 0], [0, 0, 1], [6, 0, 1], [6, 0.5, 1], [0, 0.5, 1]], float)
    faces = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6]]
    c = dict(collision.DEFAULTS)
    notes = {}
    good = collision.proxy(v, faces, c, None, notes)
    assert good and notes["closing"] == 0 and notes["footprint_m2"] > 2.5
    monkeypatch.setattr(collision, "GAP_CLOSINGS", (EMPTY, EMPTY, EMPTY))
    monkeypatch.setattr(collision.close_gaps, "__defaults__", (collision.GAP_CLOSINGS,))
    notes = {}
    still = collision.proxy(v, faces, c, None, notes)
    assert still and notes["closing"] == -1                               # a wall to hit, and the build can say so


def test_fillet_is_as_before_and_survives_a_failed_shrink():
    arms = unary_union([box(0, -3, 40, 3), box(-3, 0, 3, 40)])            # two strips meeting at a right angle
    r = 6.0
    before = arms.buffer(r, quad_segs=8).buffer(-r, quad_segs=8).difference(arms)
    assert jl.fillet(arms, r).equals(before) and before.area > 5.0
    again = jl.fillet(arms, r, (EMPTY, *jl.FILLETS[1:]))
    assert abs(again.area - before.area) < 0.05 * before.area             # the next way rounds the same corner
    assert jl.fillet(arms, r, (EMPTY, EMPTY)).is_empty                    # none worked: no fillet, never a lost pad


def test_kerbs_and_footways_stop_short_of_the_course():
    # T-080: a kerb line ending beside the course, its footway pointing into the carriageway (Parliament Square 38,180 L)
    road = box(0, -3.65, 100, 3.65)
    d = np.array([[50.0, 4.05], [50.0, 5.0], [50.0, 6.0]])
    into = np.array([[0.0, -1.0]] * 3)                                    # towards the road
    r = jl.clear_of(road, d, into, np.array([2.15, 2.15, 2.15]))
    assert abs(r[0] - 0.35) < 1e-6 and abs(r[1] - 1.30) < 1e-6           # stops 0.05 m short of the edge
    assert r[2] == 2.15                                                   # this one never reached the road
    assert not shapely.contains_xy(road, *(d + into * r[:, None]).T).any()
    away = jl.clear_of(road, d, -into, np.array([2.15, 2.15, 2.15]))
    assert (away == 2.15).all()                                           # pointing away: untouched
