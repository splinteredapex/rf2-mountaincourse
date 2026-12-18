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


# ---------------------------------------------------------------------- islands, give-way, crossings, walls (T-033)
def gw_spec(**kw):
    """A priority T-junction: one give-way arm west, no signals."""
    s = spec(type="mini_roundabout", signals=[], bollards={})
    s["arms"] = [dict(s["arms"][0], stop_m=None, give_way_m=8.0, triangle=True)]
    s["arms"][0].pop("stop_m")
    s.update(kw)
    return s


def gw_junction(**kw):
    c = jl.Course(*course())
    c.s_map = np.arange(len(c.pe), dtype=float)
    return jl.Junction(gw_spec(**kw), c, falling_ground)


def test_mini_disc_on_the_course_handed_to_markings():
    j = gw_junction(islands=[{"kind": "mini", "station_m": 200, "offset_m": 2.5, "diameter_m": 4.0, "why": "test"}],
                    own_radius_m=30)
    (c, d, why), = j.mini_discs()
    assert c[0] == pytest.approx(E0 - 2.5, abs=0.05) and c[1] == pytest.approx(N0, abs=0.05)   # left (west) of the line
    assert d == 4.0 and why == "test"
    st = j.build(_Sc(), _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint")
    assert st["mini_discs"] == 1
    # markings.py's view: the layout's disc (clipped at the edge) replaces the config entry inside its radius only
    L = jl.Layouts([j], {})
    crs = course()
    out = L.mini_discs(crs[0], crs[1], np.arange(len(crs[0]), dtype=float), [[205, 0.0, 3.0], [60, 0.0, 3.0, "far"]])
    assert len(out) == 2
    s_, o_, d_, w_, clip = out[0]
    assert s_ == pytest.approx(200, abs=0.05) and o_ == pytest.approx(2.5, abs=0.05) and clip
    assert out[1][0] == 60 and out[1][3] == "far" and not out[1][4]


def test_race_day_removed_mini_disc_is_not_painted():
    j = gw_junction(islands=[{"kind": "mini", "station_m": 200, "offset_m": 0.0, "race_day": "removed"}])
    assert j.mini_discs() == []


def test_kerbed_island_cut_from_pad_and_drawn_with_bollards():
    poly = ll([(-12, -1.5), (-12, 1.5), (-20, 1.5), (-20, -1.5)])
    isl = {"kind": "kerbed", "polygon": poly, "top": "paving", "why": "test",
           "bollards": [{"at": ll([(-12.5, 0.0)])[0], "kind": "keep_left"}]}
    plain = gw_junction()
    j = gw_junction(islands=[isl])
    assert j.islands[0]["stands"] and j.islands[0]["drawn_here"]
    assert plain.pad.area - j.pad.area == pytest.approx(24.0, rel=0.1)      # the island is not paved over
    assert not j.covers(E0 - 16, N0)[0]
    st = j.build(_Sc(), _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint")
    assert st["islands"] == 1 and st["bollards"] == 1 and st["kerb_m"] > plain.build(
        _Sc(), _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint")["kerb_m"]


def test_island_lifted_for_race_day_is_recorded_not_drawn():
    poly = ll([(-12, -1.5), (-12, 1.5), (-20, 1.5), (-20, -1.5)])
    j = gw_junction(islands=[{"kind": "kerbed", "polygon": poly, "race_day": "removed"}])
    assert not j.islands[0]["stands"]
    assert j.covers(E0 - 16, N0)[0]                                       # the pad runs on over its place
    st = j.build(_Sc(), _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint")
    assert st["islands"] == 0 and st["islands_race_day_removed"] == 1


def test_island_drawn_by_another_module_keeps_the_ground_up():
    isl = {"kind": "kerbed", "drawn_by": "road.islands", "circle": {"centre": ll([(-16.0, 0.0)])[0], "radius_m": 2.0}}
    j = gw_junction(islands=[isl])
    assert j.islands[0]["stands"] and not j.islands[0]["drawn_here"]
    e, n = np.array([E0 - 16.0, E0 - 16.0]), np.array([N0, N0 - 3.1])
    out = j.level(e, n, falling_ground(e, n))
    assert out[0] == pytest.approx(50.0, abs=0.05)                         # level with the pad, not sunk under it
    assert out[1] < 50.0 - 0.1                                             # the pad beside it: sunk as usual
    st = j.build(_Sc(), _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint")
    assert st["islands"] == 0


def test_give_way_triangle_and_crossing_paint():
    base = gw_junction(arms=[dict(gw_spec()["arms"][0], triangle=False)])
    tri = gw_junction()
    cross = gw_junction(arms=[dict(gw_spec()["arms"][0], crossings=[{"s_m": 50.0}])])
    run = lambda j: j.build(_Sc(), _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint")["paint_pieces"]
    p0, p1, p2 = run(base), run(tri), run(cross)
    assert p0 > 10 and p1 > p0 and p2 > p1 + 20                # two rows of studs and two stop lines


def test_centre_line_starts_beyond_centre_from():
    a0 = gw_spec()["arms"][0]
    run = lambda **k: gw_junction(arms=[dict(a0, **k)]).build(_Sc(), _Lay(), None, lambda e, n, z: (e, n, z),
                                                                "RoadPaint")["paint_pieces"]
    assert run(centre_from_m=40.0) < run()


def test_outbound_signal_faces_back_to_the_junction():
    j = gw_junction()
    pos = np.array([E0 - 40.0, N0 - 5.0])
    inbound = j._face_dir(pos, "west")
    outbound = j._face_dir(pos, "west", True, 40.0)
    assert inbound[0] < -0.5                                   # looks out along the arm (west)
    assert outbound[0] > 0.5                                   # looks back towards the junction (east)


class _ScWall(_Sc):
    def __init__(self):
        self.walls = []

    def _wall(self, lay, d, h, w, mat, surface, P, kind=None, **k):
        self.walls.append((len(d), h, w, mat, kind))


def test_walls_drawn_with_the_scenery_wall_builder():
    j = gw_junction(walls=[{"line": ll([(-6, 6), (-6, 40)]), "height_m": 2.2, "width_m": 0.6, "why": "test"}])
    sc = _ScWall()
    st = j.build(sc, _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint")
    assert sc.walls == [(35, 2.2, 0.6, "stone_wall", "Walls")]
    assert st["walls_m"] == pytest.approx(34.0, abs=0.2)


def test_data_file_islands_and_walls_have_reasons():
    cfg = yaml.safe_load((ROOT / "config" / "course.yaml").read_text(encoding="utf-8"))
    data = yaml.safe_load((ROOT / cfg["scenery"]["junction_layouts"]["file"]).read_text(encoding="utf-8"))
    names = [j["name"] for j in data["junctions"]]
    assert "Quarterbridge (Peel Road)" in names and "Quarterbridge (New Castletown Road)" in names
    for j in data["junctions"]:
        for isl in j.get("islands") or []:
            assert isl.get("why"), isl
            assert isl.get("kind", "kerbed") in ("mini", "kerbed")
            assert str(isl.get("race_day", "kept")) in ("kept", "removed")
        for w in j.get("walls") or []:
            assert w.get("why") and len(w["line"]) >= 2
    qb = {j["name"]: j for j in data["junctions"]}
    discs = [i for n in ("Quarterbridge (Peel Road)", "Quarterbridge (New Castletown Road)")
             for i in qb[n]["islands"] if i["kind"] == "mini"]
    assert len(discs) == 2


# ---------------------------------------------------------------------- Signpost Corner (T-036)
def test_furniture_beside_an_arm_and_its_switch():
    furn = [{"at": "arm", "arm": "west", "s_m": 20.0, "side": "L", "kind": "lamp", "why": "test"},
            {"at": "arm", "arm": "west", "s_m": 15.0, "side": "R", "out_m": 1.0, "kind": "grit_bin", "why": "test"},
            {"at": "course", "station_m": 210, "side": "L", "kind": "litter_bin", "why": "test"},
            {"at": "arm", "arm": "west", "s_m": 15.0, "side": "R", "kind": "piano", "why": "not a kind: skipped"}]
    j = gw_junction(furniture=furn)
    spots = j.furniture_spots()
    assert len(spots) == 3
    lamp, pos, road = spots[0]
    assert pos[1] < N0 - 3.5                       # walking out west, L is south of the arm
    assert road[1] > 0.9                           # the lamp's arm reaches back over the road (north)
    _, pos_c, road_c = spots[2]
    assert pos_c[0] < E0 - 3.5 and road_c[0] > 0.9  # beside the course on its left (west), facing it
    st = j.build(_Sc(), _Lay(), lambda e, n: np.full(len(np.atleast_1d(e)), 50.0), lambda e, n, z: (e, n, z), "RoadPaint")
    assert st["furniture"] == 3
    st = j.build(_Sc(), _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint", furniture=False)
    assert st["furniture"] == 0


def test_mouth_rows_and_side_boundaries_opt_in():
    d = np.array([[E0 - 3.5, N0], [E0 - 60, N0]])
    j = gw_junction()
    assert not j.owns_mouth(d) and j.rule_boundaries(d)           # the default: as before T-036
    j = gw_junction(mouth_rows="layout", side_boundaries="none")
    assert j.owns_mouth(d) and not j.rule_boundaries(d)
    far = np.array([[E0 - 3.5, N0 + 120], [E0 - 60, N0 + 120]])   # a road the layout does not replace
    assert not j.owns_mouth(far) and j.rule_boundaries(far)
    lays = jl.Layouts([j, gw_junction()], {})
    sc = type("S", (), {})()
    sc.pe, sc.pn, sc.le, sc.ln, sc.half = course()[:5]
    assert lays.owns_mouth(d) and not lays.rule_boundaries(d)
    assert (lays.contact_rows(sc, own_mouth_only=True) <= lays.contact_rows(sc)).all()
    assert not jl.Layouts([gw_junction()], {}).contact_rows(sc, own_mouth_only=True).any()


def test_signpost_layout_data():
    cfg = yaml.safe_load((ROOT / "config" / "course.yaml").read_text(encoding="utf-8"))
    sw = cfg["scenery"]["junction_layouts"]
    assert sw.get("furniture", True) is True and cfg["scenery"].get("junction_signs") is True
    data = yaml.safe_load((ROOT / sw["file"]).read_text(encoding="utf-8"))
    sp = {j["name"]: j for j in data["junctions"]}["Signpost Corner"]
    assert sp["type"] == "mini_roundabout" and sp["mouth_rows"] == "layout" and sp["side_boundaries"] == "none"
    (a39,) = sp["arms"]
    assert a39["give_way_m"] < a39["centre_from_m"] and a39["notes"]
    isl = {i["name"]: i for i in sp["islands"]}
    assert str(isl["approach splitter island (lifted for racing)"].get("race_day")) == "removed"  # SEEN gone in 2023
    assert str(isl["A39 splitter island"].get("race_day", "kept")) == "kept"
    assert isl["Signpost disc"]["station_m"] == 58905 and isl["Signpost disc"]["offset_m"] == 0.0  # the 0.36.0 paint
    for f in sp["furniture"]:
        assert f.get("why") and f["kind"] in jl.Junction.FURNITURE_KINDS
    rows = (ROOT / "data" / "signs_manual.csv").read_text(encoding="utf-8").splitlines()
    assert any(r.startswith("58893,L,F,mini_roundabout") and r.endswith("junction_signs") for r in rows)


# ---------------------------------------------------------------------- the square's lamp and bollards (T-035)
def test_lamp_standard_on_its_island_and_chained_bollards():
    isl = {"kind": "kerbed", "name": "lamp island", "top": "paving", "kerb_h_m": 0.15,
           "polygon": ll([(-14.0, 8.0), (-8.0, 8.0), (-8.0, 14.0), (-14.0, 14.0)]), "why": "test"}
    furn = [{"at": "point", "point": ll([(-11.0, 11.0)])[0], "kind": "lamp_standard", "why": "test"}]
    runs = [{"name": "row", "line": ll([(-6.0, 20.0), (-6.0, 40.0)]), "spacing_m": 2.5, "chain": True, "why": "test"},
            {"name": "plain", "line": ll([(-30.0, 20.0), (-30.0, 25.0)]), "spacing_m": 2.5, "why": "test"}]
    j = gw_junction(islands=[isl], furniture=furn, bollard_runs=runs)
    (it, pos, road), = j.furniture_spots()
    assert pos[0] == pytest.approx(E0 - 11.0, abs=0.05) and road[0] > 0.9      # a map point; it faces the course
    assert j._island_at(*pos) is not None and j._island_at(E0 - 6.0, N0 + 30.0) is None
    lay = _Lay()
    st = j.build(_Sc(), lay, None, lambda e, n, z: (e, n, z), "RoadPaint")
    assert st["furniture"] == 1 and st["islands"] == 1
    assert st["chained_bollards"] == 9 + 3 and st["chain_m"] == pytest.approx(20.0, abs=0.1)   # 20 m at 2.5 m; no chain on the plain row
    assert isinstance(st["kerb_m"], int)
    st = j.build(_Sc(), _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint", bollard_runs=False)
    assert st["chained_bollards"] == 0 and st["chain_m"] == 0.0


def test_a_layout_with_its_own_switch(tmp_path):
    pe, pn, le, ln, half, zl, zr = course()
    args = (pe, pn, le, ln, half, zl, zr, np.arange(len(pe), dtype=float), falling_ground)
    (tmp_path / "jl.yaml").write_text(yaml.safe_dump({"junctions": [gw_spec(switch="test_square")]}), encoding="utf-8")
    on = {"scenery": {"junction_layouts": {"enabled": True, "file": "jl.yaml"}}}
    assert jl.for_build(on, tmp_path, *args) is not None                       # a switch not set: drawn
    on["scenery"]["test_square"] = True
    assert jl.for_build(on, tmp_path, *args) is not None
    on["scenery"]["test_square"] = False
    assert jl.for_build(on, tmp_path, *args) is None


def test_parliament_square_layout_data():
    cfg = yaml.safe_load((ROOT / "config" / "course.yaml").read_text(encoding="utf-8"))
    sc = cfg["scenery"]
    assert sc["parliament_square_layout"] is True and sc["junction_layouts"].get("bollard_runs", True) is True
    data = yaml.safe_load((ROOT / sc["junction_layouts"]["file"]).read_text(encoding="utf-8"))
    ps = {j["name"]: j for j in data["junctions"]}["Parliament Square"]
    assert ps["switch"] == "parliament_square_layout" and ps["mouth_rows"] == "layout"
    # race-day kit kept with the layout (Chris 15 Dec: barriers and padding stay; SEEN 2023 onboard)
    assert sc["parliament_square_race_barriers"] is True and ps["race_day"]["switch"] == "parliament_square_race_barriers"
    assert ps["race_day"]["keep_barriers"] and all(c_.get("why") for c_ in ps["race_day"]["covers"])
    arms = {a["id"]: a for a in ps["arms"]}
    bow, par = arms["bowring"], arms["parliament_st"]
    (cr,) = bow["crossings"]
    assert cr["s_m"] < bow["stop_m"] < cr["s_m"] + 3.5                         # the crossing's stop line is the junction's
    assert "stop_m" not in par and "give_way_m" not in par                     # one-way away from the square
    assert len(ps["signals"]) >= 6 and all(s.get("why") for s in ps["signals"])
    for f in ps["furniture"]:
        assert f.get("why") and f["kind"] in jl.Junction.FURNITURE_KINDS
    assert ps["bollard_runs"] and all(r.get("why") and r.get("chain") for r in ps["bollard_runs"])
    (isl,) = ps["islands"]
    assert isl["kind"] == "kerbed" and str(isl.get("race_day", "kept")) == "kept"
    # the landmark lamp gives way to the layout's own (it stood on the wrong side of the course)
    lms = yaml.safe_load((ROOT / "config" / "landmarks.yaml").read_text(encoding="utf-8"))
    lamp = [lm for lm in (lms.get("landmarks") or lms) if isinstance(lm, dict) and lm.get("name") == "Parliament Square lamp standard"]
    assert lamp and lamp[0]["switch"] == "!parliament_square_layout"


def test_race_day_kit_keeps_barriers_and_covers_behind_its_switch():
    isl = {"kind": "kerbed", "name": "lamp island", "polygon": ll([(-14.0, 8.0), (-8.0, 8.0), (-8.0, 14.0), (-14.0, 14.0)]),
           "why": "test"}
    rd = {"switch": "test_race_kit", "keep_barriers": [{"side": "L", "from_m": 195, "to_m": 215}],
          "covers": [{"around": ll([(-11.0, 11.0)])[0], "size_m": [3.0, 2.0], "why": "test"}]}
    j = gw_junction(islands=[isl], race_day=rd)
    st = np.arange(401, dtype=float)
    keep = j.barrier_keep(st, {})
    assert keep[195:216, 0].all() and not keep[:195, 0].any() and not keep[:, 1].any()
    assert not j.barrier_keep(st, {"test_race_kit": False}).any()
    assert (jl.Layouts([j], {}).barrier_keep(st, {}) == keep).all()

    class _ScW(_ScWall):
        c = {}
    sc = _ScW()
    out = j.build(sc, _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint")
    assert out["race_covers"] == 1 and sc.walls[-1][3] == "air_fence_blue" and sc.walls[-1][4] == "RaceDay"
    sc = _ScW()
    sc.c = {"test_race_kit": False}
    assert j.build(sc, _Lay(), None, lambda e, n, z: (e, n, z), "RoadPaint")["race_covers"] == 0
    assert not gw_junction().barrier_keep(st, {}).any()                         # no race_day block: the mouth cuts, as before
