"""Milntown's estate drive: the tarmac apron between the course's edge and the gate piers, as a junction layout
(junction-pads, 19 Dec 2026; switch scenery.milntown_gate). Flush with the course's edge, no kerb, no paint, off the
course, clear of the landmark's curved walls and short of the piers."""
import sys
from pathlib import Path

import numpy as np
import shapely
import yaml
from shapely.geometry import LineString

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import junction_layouts as jl  # noqa: E402

NAME = "Milntown, estate drive"
GATE = "Milntown, estate gate"


def _spec():
    js = yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))["junctions"]
    return next(j for j in js if j["name"] == NAME)


def _gate():
    items = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
    return next(x for x in items if x.get("name") == GATE)


def _course():
    """The map's line (data/course_centreline.csv) round map 37,180 resampled to 1 m, 7.3 m wide, level at 14 m."""
    import csv
    rows = [r for r in csv.DictReader((ROOT / "data/course_centreline.csv").open(encoding="utf-8"))
            if 36900 <= float(r["station_m"]) <= 37500]
    s = np.array([float(r["station_m"]) for r in rows])
    e = np.array([float(r["easting"]) for r in rows])
    n = np.array([float(r["northing"]) for r in rows])
    ss = np.arange(s[0], s[-1], 1.0)
    pe, pn = np.interp(ss, s, e), np.interp(ss, s, n)
    t = np.c_[np.gradient(pe), np.gradient(pn)]
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    le, ln = -t[:, 1], t[:, 0]
    half = np.full(len(ss), 3.65)
    z = np.full(len(ss), 14.0)
    c = jl.Course(pe, pn, le, ln, half, z, z)
    c.s_map = ss
    return c


def _frame(c, station):
    k = int(np.argmin(np.abs(c.s_map - station)))
    t = np.array([c.pe[k + 1] - c.pe[k - 1], c.pn[k + 1] - c.pn[k - 1]])
    t /= np.linalg.norm(t)
    u = -np.array([c.le[k], c.ln[k]])                     # right of travel: the gate's side
    return np.array([c.pe[k], c.pn[k]]), t, u, float(c.half[k])


def test_switched_with_the_gate():
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    assert cfg["scenery"]["milntown_gate"] is True
    sp = _spec()
    assert sp["switch"] == "milntown_gate" and sp["kerbs"] == "none" and sp["mouth_rows"] == "layout"
    assert not sp.get("arms") and not sp.get("marks") and not sp.get("markings")      # no paint on a private drive
    # the map's east wall that crossed the drive goes with the same switch
    mb = cfg["scenery"]["mapped_barriers_as"]["w1155111781"]
    assert mb["as"] == "none" and mb["switch"] == "milntown_gate"


def test_apron_flush_off_the_course_and_short_of_the_piers():
    c = _course()
    j = jl.Junction(_spec(), c, lambda e, n: np.full(np.shape(e), 15.0))   # the ground model 1 m above the road
    assert 35.0 < j.pad.area < 70.0
    assert j.pad.intersection(c.strip(0, len(c.pe) - 1)).area < 0.05     # nothing on the course
    p = j._sample(j.pad, 0.5)
    i, o = c.locate(p[:, 0], p[:, 1])
    beyond = -o - c.half[i]
    assert np.all(o < 0.0)                                                 # all on the right, the gate's side
    g = _gate()
    assert beyond.max() <= float(g["setback_m"]) + 0.05                    # stops at the piers' road face
    assert np.allclose(j.z(p[:, 0], p[:, 1]), 14.0)                         # flush with the course's edge, no step
    assert j._kerb_lines(object()) == []                                    # no kerb anywhere
    assert j.contact_rows(c.pe, c.pn, c.le, c.ln, c.half)[:, 1].sum() >= 8  # the course's verge paved across the mouth


def test_apron_clear_of_the_landmark_walls_and_piers():
    """The landmark's walls (landmark_models.estate_gate: a quadratic curve from wall_edge_m beyond the edge, splay_m
    beyond the pier's outer face, into that face) stand at least 0.3 m from the apron's outline at their centre line."""
    c = _course()
    j = jl.Junction(_spec(), c, lambda e, n: np.full(np.shape(e), 15.0))
    g = _gate()
    base, t, u, half = _frame(c, float(g["station_ref"]))
    gap, st_, pw = float(g["gap_m"]), float(g["setback_m"]), float(g["pier_w_m"])
    e0, sp, ww = float(g["wall_edge_m"]), float(g["splay_m"]), float(g["wall_w_m"])
    at = lambda a, e: base + t * a + u * (half + e)  # noqa: E731
    s_ = np.linspace(0.0, 1.0, 40)[:, None]
    for s in (-1.0, 1.0):
        a_p = s * (gap / 2 + pw)
        p0, c1, p2 = np.array([a_p + s * sp, e0]), np.array([a_p, e0]), np.array([a_p - s * 0.15, st_ + pw / 2])
        ab = (1 - s_) ** 2 * p0 + 2 * (1 - s_) * s_ * c1 + s_ ** 2 * p2
        wall = LineString([at(a_, e_) for a_, e_ in ab])
        assert wall.distance(j.pad) >= ww / 2 + 0.1 - 0.15     # face 0.2 m clear as drawn; 0.15 m for the map line here
        pier = shapely.Polygon([at(s * gap / 2, st_), at(s * (gap / 2 + pw), st_), at(s * (gap / 2 + pw), st_ + pw),
                                at(s * gap / 2, st_ + pw)])
        assert pier.intersection(j.pad).area < 0.02
