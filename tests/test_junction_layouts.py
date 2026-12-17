"""Junction layouts (T-009): the pad meets the course only on its own side, holds the ground level, arms never
steeper than allowed, and the layout owns the map pieces it replaces."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import junction_layouts as jl  # noqa: E402

TO_LL = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)
E0, N0 = 228700.0, 481850.0


def ll(pts):
    """Grid offsets from (E0, N0) -> [[lat, lon], ...] as the data file writes them."""
    out = []
    for e, n in pts:
        lon, lat = TO_LL.transform(E0 + e, N0 + n)
        out.append([lat, lon])
    return out


def course(z=50.0):
    """A straight course northwards along e = E0, rows every metre, 7 m wide, level at z."""
    n = np.arange(-200.0, 201.0)
    pe, pn = np.full(len(n), E0), N0 + n
    le, ln = np.full(len(n), -1.0), np.zeros(len(n))       # left of northward travel is west
    half = np.full(len(n), 3.5)
    return pe, pn, le, ln, half, np.full(len(n), z), np.full(len(n), z)


def spec(**kw):
    s = {"name": "Test", "centre": ll([(0.0, 0.0)])[0], "type": "signalled_crossroads",
         "arms": [{"id": "west", "name": "West arm", "width_m": 7.0, "run_m": 150, "kerb_m": 60,
                   "footway": {"L": 1.8, "R": 1.8}, "stop_m": 10.0,
                   "path": ll([(0.0, 0.0), (-150.0, 0.0)])}],
         "corners": [{"arms": ["in", "west"], "radius_m": 8}],
         "signals": [{"at": "arm", "arm": "west", "s_m": 9, "side": "R", "faces": [{"arm": "west", "lit": "red"}]},
                     {"at": "course", "station_m": 190, "side": "L", "faces": [{"arm": "in", "lit": "green"}]}],
         "bollards": {"points": ll([(-6.0, 6.0)])}}
    s.update(kw)
    return s


def falling_ground(e, n):
    """Ground falling 0.1 m per metre westwards: a side road built on it would drop away."""
    return 50.0 - 0.1 * np.clip(E0 - np.asarray(e, float), 0, None)


def junction(**kw):
    c = jl.Course(*course())
    c.s_map = np.arange(len(c.pe), dtype=float)
    return jl.Junction(spec(**kw), c, falling_ground)


def test_resample_and_grade_limited():
    p, s = jl.resample([(0, 0), (10, 0)], 1.0)
    assert len(p) == 11 and s[-1] == pytest.approx(10.0)
    z = jl.grade_limited(10.0, np.full(50, 0.0), 1.0, 5, 0.05)
    assert np.all(z[:5] == 10.0)
    assert np.max(np.abs(np.diff(z))) <= 0.05 + 1e-9


def test_sector_takes_the_short_way_round():
    s = jl.sector(np.zeros(2), np.array([1.0, 0.0]), np.array([0.0, 1.0]), 10.0)
    assert s.area == pytest.approx(np.pi * 100 / 4, rel=0.02)


def test_pad_on_its_own_side_and_meets_the_edge():
    j = junction()
    assert j.pad.area > 150 * 7 * 0.9
    assert not j.pad.intersects(j.course_poly.buffer(-0.1))       # never on the carriageway
    x0, _, x1, _ = j.pad.bounds
    assert x1 <= E0 - 3.4 and x1 >= E0 - 3.6                      # stops at the course's west edge
    assert j.fillets[0][3].area > 5                               # the corner is rounded


def test_arm_holds_then_never_steeper_than_allowed():
    j = junction()
    a = j.arms["west"]
    assert a.z0 == pytest.approx(50.0)
    k = a.k0 + 20
    assert a.z[k] == pytest.approx(50.0, abs=0.05)               # held level at the mouth
    g = np.abs(np.diff(a.z))
    assert g.max() <= jl.LEVEL["max_grade"] + 1e-3
    assert a.z[-1] < 49.0                                         # then follows the ground down, gently


def test_level_holds_ground_and_leaves_road_and_far_side():
    j = junction()
    e = np.array([E0 - 20.0, E0 - 0.0, E0 + 20.0, E0 - 20.0])
    n = np.array([N0, N0, N0, N0 + 150.0])
    g = falling_ground(e, n)
    out = j.level(e, n, g)
    assert out[0] == pytest.approx(50.0 - jl.LEVEL["sink_m"] - 0.03, abs=0.1)   # under the pad: held at its level
    assert out[1] == g[1]                                          # the carriageway: untouched
    assert out[2] == g[2]                                          # the far side: untouched
    assert out[3] == g[3]                                          # well away: untouched


def test_contact_rows_and_ownership():
    j = junction()
    c = j.course
    rows = j.contact_rows(c.pe, c.pn, c.le, c.ln, c.half)
    assert rows[200, 0] and not rows[200, 1]                       # left (west) at the node, not right
    assert not rows[100, 0]                                         # 100 m south: no mouth
    assert j.owns_point("traffic_signals", E0 - 10, N0)
    assert j.owns_point("mouth_end", E0 - 10, N0)
    assert not j.owns_point("traffic_signals", E0 - 100, N0)
    assert not j.owns_point("bench", E0 - 10, N0)
    assert j.owns_line(np.array([[E0 - 3.5, N0], [E0 - 60, N0]]))
    assert not j.owns_line(np.array([[E0 - 3.5, N0 + 120], [E0 - 60, N0 + 120]]))


class _Mesh:
    def __init__(self, log):
        self.log = log

    def face(self, pts, normal):
        self.log.append(len(pts))


class _Lay:
    def __init__(self):
        self.log = []
        self.kinds = set()

    def mesh(self, kind, material, *a, **k):
        self.kinds.add(kind)
        return _Mesh(self.log)

    def look(self, kind, look, *a, **k):          # street_furniture's and landmark_models' textured faces
        self.kinds.add(kind)
        self.log.append(0)

    textured = look


class _Sc:
    buildings = []

    def junction_material(self, past):
        return "asphalt"


def test_build_draws_pad_kerbs_paint_signals_bollards():
    j = junction()
    lay = _Lay()
    st = j.build(_Sc(), lay, None, lambda e, n, z: (e, n, z), "RoadPaint")
    assert st["pad_tris"] > 50 and st["kerb_m"] > 100
    assert st["paint_pieces"] > 10 and st["signal_poles"] == 2 and st["signal_heads"] == 2
    assert st["bollards"] == 1
    assert {"SideRoads", "RoadPaint"} <= lay.kinds


def test_for_build_switch_and_section():
    pe, pn, le, ln, half, zl, zr = course()
    args = (pe, pn, le, ln, half, zl, zr, np.arange(len(pe), dtype=float), falling_ground)
    assert jl.for_build({"scenery": {"junction_layouts": {"enabled": False}}}, ROOT, *args) is None
    # the real data file: Ballacraine is not on this made-up section
    assert jl.for_build({"scenery": {"junction_layouts": {"enabled": True}}}, ROOT, *args) is None


def test_data_file_and_switch_default_on():
    cfg = yaml.safe_load((ROOT / "config" / "course.yaml").read_text(encoding="utf-8"))
    sw = cfg["scenery"]["junction_layouts"]
    assert sw["enabled"] is True
    data = yaml.safe_load((ROOT / sw["file"]).read_text(encoding="utf-8"))
    names = [j["name"] for j in data["junctions"]]
    assert "Ballacraine" in names
    for j in data["junctions"]:
        for a in j["arms"]:
            assert a.get("notes") or a.get("why"), a["id"]
            assert len(a["path"]) >= 2
        for sg in j.get("signals") or []:
            assert sg.get("why") or sg.get("notes"), sg
            for f in sg.get("faces") or []:
                assert f["arm"] in ({"in", "out"} | {a["id"] for a in j["arms"]})
