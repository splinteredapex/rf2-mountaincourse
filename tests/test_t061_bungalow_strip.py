"""T-061 (19 Dec 2026, a fault of lap 0.40.14): the Bungalow's left strip. A layout area with `edges_behind: true`
pulls the film survey's edges out behind it (Junction.edge_pull, fed to scenery.island_edge_pull) and levels the ground
only under itself and 1 m beyond; `course_contact: false` keeps it from making a mouth on the course (which hid the
survey's bank and let the old roadside log's fence stand at the strip's edge). The data's `when_on` and its switch."""
import sys
from pathlib import Path

import numpy as np
import yaml
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tests"))

import junction_layouts as jl  # noqa: E402
from test_junction_layouts import E0, N0, course, ll  # noqa: E402


def bungalow_strip(sc_cfg):
    d = yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))
    b = next(j for j in d["junctions"] if j["name"] == "The Bungalow")
    s = jl.switched(b, sc_cfg)
    return next(a for a in s["areas"] if a["name"].startswith("tarmac strip beyond the left edge line"))


def test_switch_and_when_on():
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert sc["bungalow_left_strip_t061"] is True
    on = bungalow_strip({"bungalow_left_strip_t061": True})
    off = bungalow_strip({"bungalow_left_strip_t061": False})
    assert on["course_contact"] is False and on["edges_behind"] is True
    assert "course_contact" not in off and "edges_behind" not in off           # false = the strip of lap 0.40.14
    a_on = Polygon(jl.to_grid(on["polygon"])).buffer(0)
    a_off = Polygon(jl.to_grid(off["polygon"])).buffer(0)
    # the films' strip narrows from 49,696 and is gone by 49,716: smaller than 0.40.14's, and inside it
    assert a_on.area < a_off.area - 10.0
    assert a_on.difference(a_off.buffer(0.3)).area < 0.5


def strip_spec(**area_kw):
    """A strip 2 m wide beyond the left (west) edge of a straight course 7 m wide, n -30..30."""
    area = {"name": "strip", "polygon": ll([(-3.0, -30.0), (-5.5, -30.0), (-5.5, 30.0), (-3.0, 30.0)])}
    area.update(area_kw)
    return {"name": "Strip", "centre": ll([(0.0, 0.0)])[0], "type": "forecourt_and_merge", "kerbs": "none",
            "arms": [], "level": {"sink_m": 0.08}, "areas": [area]}


def rising_ground(e, n):
    """Ground rising 0.2 m per metre westwards (the hill behind the Bungalow's left strip)."""
    return 50.0 + 0.2 * np.clip(E0 - np.asarray(e, float), 0, None)


def junction(**area_kw):
    c = jl.Course(*course())
    c.s_map = np.arange(len(c.pe), dtype=float)
    return jl.Junction(strip_spec(**area_kw), c, rising_ground), c


def test_edge_pull_only_with_the_key():
    j, c = junction(edges_behind=True)
    p = j.edge_pull(c.pe, c.pn, c.le, c.ln, c.half)
    mid = np.abs(c.pn - N0) < 25
    assert np.allclose(p[mid, 0], 2.0, atol=0.15) and not p[:, 1].any()
    assert not p[np.abs(c.pn - N0) > 35].any()
    j0, c0 = junction()
    assert not j0.edge_pull(c0.pe, c0.pn, c0.le, c0.ln, c0.half).any()


def test_no_mouth_rows_with_course_contact_false():
    j, c = junction(course_contact=False, edges_behind=True)
    assert not j.contact_rows(c.pe, c.pn, c.le, c.ln, c.half).any()
    j0, c0 = junction()
    assert j0.contact_rows(c0.pe, c0.pn, c0.le, c0.ln, c0.half)[:, 0].any()


def test_ground_held_only_near_an_edges_behind_strip():
    e = np.array([E0 - 4.5, E0 - 7.0, E0 - 12.0])         # under the strip, 1.5 m and 6.5 m beyond it
    n = np.full(3, N0)
    g0 = rising_ground(e, n)
    j, _ = junction(edges_behind=True)
    g = j.level(e, n, g0)
    assert g[0] < g0[0]                                      # under the strip: at its level, sunk
    assert np.allclose(g[1:], g0[1:])                        # behind it: the hill as it is
    j0, _ = junction()
    g_old = j0.level(e, n, g0)
    assert g_old[2] < g0[2] - 0.5                            # the whole pad's shoulder and fade flattened it
