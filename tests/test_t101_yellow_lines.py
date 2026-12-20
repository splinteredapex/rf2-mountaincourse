"""T-101 (19 Dec 2026; docs/yellow-lines.md): the yellow lines' drawing fixes, each behind its own switch in
config/track.yaml `markings`: yellow_side_dashes_are_kerb, yellow_tight, yellow_junction_returns and
union_mills_bus_stop_t101. Paint.build is run on a straight stub road (200 m, 3.5 m half width) with a public side road
leaving on the left at 100 m, and a survey of double yellows with white edge dashes inside them on the left."""
import csv
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import markings  # noqa: E402

N, HALF = 200, 3.5
COLS = ["station_from_m", "station_to_m", "kind", "side", "value", "colour", "confidence", "notes", "film"]


class _Mesh:
    def __init__(self, sink, mat):
        self.sink, self.mat = sink, mat

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        self.sink.append((self.mat, tuple(tuple(round(float(c), 6) for c in p) for p in pts)))


class _Lay:
    def __init__(self):
        self.faces = []
        self.parts = {}

    def mesh(self, kind, mat, e, n):
        return _Mesh(self.faces, mat)


class _Surface:
    def __init__(self):
        self.off2 = np.tile(np.array([-12.0, -8.0, -HALF, -1.75, 0.0, 1.75, HALF, 8.0, 12.0]), (N, 1))
        self.Z = np.zeros_like(self.off2)

    def station_offset(self, e, n):
        e, n = np.atleast_1d(e), np.atleast_1d(n)
        i = np.clip(np.round(e).astype(int), 0, N - 1)
        return i, n.astype(float), e - i

    def __call__(self, e, n):
        return np.zeros(len(np.atleast_1d(e)))


class _Sc:
    def __init__(self, root):
        self.root = self.work = root
        self.st = np.arange(N, dtype=float)
        self.pe, self.pn = self.st.copy(), np.zeros(N)
        self.te, self.tn = np.ones(N), np.zeros(N)
        self.le, self.ln = np.zeros(N), np.ones(N)          # left of travel = +y
        self.half = np.full(N, HALF)
        self.segments = []
        self.pit_rows = np.zeros(N, bool)
        self.pit_side = 1
        self.c = {"mouth_depth_m": 5.0}
        # a residential road leaving on the left at 100 m, 5.5 m wide, mouth 98-102 cut (mouth_gw), paved 94-106
        self.mouth = np.zeros((N, 2), bool)
        self.mouth[96:105, 0] = True
        self.mouth_gw = self.mouth.copy()
        self.junc = np.zeros((N, 2), bool)
        self.junc[94:107, 0] = True
        self._mouths = [("residential", 100, 0, 6)]
        y = np.arange(HALF - 1.0, 60.0, 2.0)
        d = np.c_[np.full(len(y), 100.0), y]
        self._side_pieces = [("residential", d, y - HALF)]
        self.junction_layouts = None

    def map_offset(self, i, o):
        return o


def _survey(tmp_path, rows):
    (tmp_path / "data").mkdir(exist_ok=True)
    with (tmp_path / "data/road_paint_survey.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow(dict(zip(COLS, r)))


ROWS = [("0", "199", "yellow", "L", "double", "yellow", "high", "", "video_2023"),
        ("0", "199", "edge", "L", "broken", "white", "high", "white dashes beside double yellow", "video_2023"),
        ("0", "199", "yellow", "R", "none", "", "high", "", "video_2023"),
        ("0", "199", "edge", "R", "solid", "white", "high", "", "video_2023"),
        ("0", "199", "centre", "C", "lane_dashes", "white", "high", "", "video_2023")]

ALL_OFF = {"yellow_side_dashes_are_kerb": {"enabled": False}, "yellow_tight": {"enabled": False},
           "yellow_junction_returns": {"enabled": False}, "union_mills_bus_stop_t101": False}
ALL_ON = {"yellow_side_dashes_are_kerb": {"enabled": True}, "yellow_tight": {"enabled": True, "inset_m": 0.12, "beside_kerb_paint_m": 0.20},
          "yellow_junction_returns": {"enabled": True, "into_m": 10.0, "reach_m": 8.0, "radius_max_m": 4.5},
          "union_mills_bus_stop_t101": True}


def _paint(tmp_path, cfg, rows=ROWS):
    _survey(tmp_path, rows)
    lay = _Lay()
    p = markings.Paint(_Sc(tmp_path), lay, _Surface(), lambda e, n, z: (e, n, z), {"collide": False, **cfg})
    stats = p.build()
    return lay.faces, stats, p


def _left_white_dash_faces(faces):
    """White faces lying along the left edge line's place (0.15-0.25 m inside the edge)."""
    return [f for m, f in faces if m == "line_white" and all(HALF - 0.26 <= p[1] <= HALF - 0.14 for p in f)]


def _yellow_offsets(faces, x0, x1):
    """The lowest and highest offsets of yellow paint on the course between x0 and x1 (left side)."""
    ys = [p[1] for m, f in faces if m == "line_yellow" for p in f if x0 <= p[0] <= x1 and 0 < p[1] <= HALF]
    return min(ys), max(ys)


def test_all_off_is_the_paint_of_0_40_4(tmp_path):
    """With every T-101 switch false the paint is face for face what it was without them (the code's defaults)."""
    off, _, _ = _paint(tmp_path, ALL_OFF)
    before, _, _ = _paint(tmp_path, {})
    assert off == before and len(off) > 100


def test_side_dashes_become_kerb_paint(tmp_path):
    off, s_off, _ = _paint(tmp_path, {"yellow_side_dashes_are_kerb": False})
    on, s_on, _ = _paint(tmp_path, {"yellow_side_dashes_are_kerb": True})
    assert len(_left_white_dash_faces(off)) > 50 and not _left_white_dash_faces(on)
    assert not any(m == "line_black" for m, _ in off)
    black = [f for m, f in on if m == "line_black"]
    assert black and all(HALF - 0.16 <= p[1] <= HALF + 1e-6 for f in black for p in f)     # 1 m blocks at 0-0.15 m
    assert s_on["yellow_side_dash_runs_removed"] >= 1 and s_on["edge_broken_km"] < s_off["edge_broken_km"]
    # a plain kerb: neither dashes nor kerb paint; a real edge line kept
    plain, _, _ = _paint(tmp_path, {"yellow_side_dashes_are_kerb": {"enabled": True, "plain_kerb_m": [[0, 199, "L", "x"]]}})
    assert not _left_white_dash_faces(plain) and not any(m == "line_black" for m, _ in plain)
    kept, _, _ = _paint(tmp_path, {"yellow_side_dashes_are_kerb": {"enabled": True, "keep_dashes_m": [[0, 199, "L", "x"]]}})
    assert _left_white_dash_faces(kept) == _left_white_dash_faces(off) and not any(m == "line_black" for m, _ in kept)
    # the right-hand solid edge line (no yellow there) and the centre dashes are untouched
    right = lambda fs: sorted(f for m, f in fs if m == "line_white" and all(p[1] < 0 for p in f))  # noqa: E731
    centre = lambda fs: sorted(f for m, f in fs if m == "line_white" and all(abs(p[1]) < 0.1 for p in f))  # noqa: E731
    assert right(on) == right(off) and centre(on) == centre(off)


def test_yellow_tight_insets(tmp_path):
    old, _, _ = _paint(tmp_path, {"yellow_tight": {"enabled": False}})
    tight, _, _ = _paint(tmp_path, {"yellow_tight": {"enabled": True, "inset_m": 0.12, "beside_kerb_paint_m": 0.20}})
    beside, _, _ = _paint(tmp_path, {"yellow_side_dashes_are_kerb": True,
                                     "yellow_tight": {"enabled": True, "inset_m": 0.12, "beside_kerb_paint_m": 0.20}})
    lo, hi = _yellow_offsets(old, 10, 80)
    assert abs((HALF - hi) - 0.25) < 1e-4 and abs((HALF - lo) - 0.475) < 1e-4       # 0.40.4: 0.25-0.475 m
    lo, hi = _yellow_offsets(tight, 10, 80)
    assert abs((HALF - hi) - 0.12) < 1e-4 and abs((HALF - lo) - 0.345) < 1e-4
    lo, hi = _yellow_offsets(beside, 10, 80)                                          # kerb paint at 0-0.15 m inside
    assert abs((HALF - hi) - 0.20) < 1e-4


def test_junction_returns_turn_into_the_side_road(tmp_path):
    off, _, _ = _paint(tmp_path, {"yellow_junction_returns": {"enabled": False}})
    on, s_on, p = _paint(tmp_path, {"yellow_junction_returns": {"enabled": True, "into_m": 10.0, "reach_m": 8.0,
                                                                "radius_max_m": 4.5}})
    beyond = lambda fs: [pt for m, f in fs if m == "line_yellow" for pt in f if pt[1] > HALF + 0.05]  # noqa: E731
    assert not beyond(off)
    b = beyond(on)
    assert b and max(pt[1] for pt in b) >= HALF + 9.0 and max(pt[1] for pt in b) <= HALF + 10.6   # about 10 m in
    # both corners, two lines each, on the side road's kerb lines (5.5 m wide: kerbs at x = 97.25 and 102.75)
    assert s_on["yellow_return_corners"] == 2 and s_on["yellow_return_mouths"] == 1
    deep = [pt for pt in b if pt[1] > HALF + 6.0]
    assert all(97.25 < pt[0] < 97.75 or 102.25 < pt[0] < 102.75 for pt in deep)
    # the course's line now ends at the corner (radius 3 m, the rule splay of a residential road) rather than at the cut
    course = [pt for m, f in on if m == "line_yellow" for pt in f if 0 < pt[1] <= HALF]
    assert not any(97.0 < pt[0] < 103.0 for pt in course)
    assert any(93.5 < pt[0] < 95.0 for pt in course) and any(105.0 < pt[0] < 106.5 for pt in course)
    assert any(r[0] == "yellow_return_L_near" for r in p.log) and any(r[0] == "yellow_return_L_far" for r in p.log)


def test_no_return_without_a_public_road(tmp_path):
    """A track or drive is not a public mouth: no return (its yellows ran on across it in 0.40.4 already)."""
    _survey(tmp_path, ROWS)
    lay = _Lay()
    sc = _Sc(tmp_path)
    sc._side_pieces = [("track", d, ed) for _, d, ed in sc._side_pieces]
    p = markings.Paint(sc, lay, _Surface(), lambda e, n, z: (e, n, z), {"collide": False, **ALL_ON})
    st = p.build()
    assert st.get("yellow_return_corners", 0) == 0


def test_union_mills_bus_stop_row():
    tagged = [r for r in csv.DictReader((ROOT / "data/road_paint_survey.csv").open(encoding="utf-8"))
              if "[T-101 bus stop]" in r["notes"]]
    assert len(tagged) == 1
    r = tagged[0]
    assert (r["kind"], r["side"], r["value"], r["confidence"]) == ("yellow", "L", "none", "high")
    assert float(r["station_from_m"]) <= 4176 and float(r["station_to_m"]) >= 4223
    assert r["film"] == "video_car2022" and "[car2022 paint]" in r["notes"]      # drawn last: it wins over the 2023 row
    add = [a for a in csv.DictReader((ROOT / "data/paint_survey_additions.csv").open(encoding="utf-8"))
           if "[T-101 bus stop]" in a["notes"]]
    assert len(add) == 1 and "T-101" in add[0]["basis"] and "111.5" in add[0]["basis"]


@pytest.mark.parametrize("on", [True, False])
def test_union_mills_switch(tmp_path, on):
    rows = [("4176", "4223", "yellow", "L", "single", "yellow", "low", "yellow bay border at bus stop", "video_2023"),
            ("4176", "4224", "yellow", "L", "none", "", "high", "[car2022 paint] [T-101 bus stop] bay", "video_car2022")]
    _survey(tmp_path, rows)
    sc = _Sc(tmp_path)
    sc.st = sc.st + 4100.0
    p = markings.Paint(sc, _Lay(), _Surface(), lambda e, n, z: (e, n, z), {"collide": False, "union_mills_bus_stop_t101": on})
    p.stats = {}
    got = [(r["marking"], r["_c22"]) for _, r, _ in p.rows() if r["kind"] == "yellow"]
    # rows() sorts the 2022 rows last: drawn last, the none row wins
    assert got == ([("yellow_line", 0), ("yellow_none", 1)] if on else [("yellow_line", 0)])


def test_switches_are_documented():
    text = (ROOT / "config/track.yaml").read_text(encoding="utf-8")
    m = yaml.safe_load(text)["markings"]
    assert m["yellow_side_dashes_are_kerb"]["enabled"] is True
    assert all(r[2] in "LR" and "SEEN" in r[3] for k in ("plain_kerb_m", "keep_dashes_m")
               for r in m["yellow_side_dashes_are_kerb"][k])
    assert m["yellow_tight"]["enabled"] is True and m["yellow_tight"]["inset_m"] == 0.12
    assert m["yellow_tight"]["beside_kerb_paint_m"] == 0.20 and m["yellow_inset_m"] == 0.25
    assert m["yellow_junction_returns"]["enabled"] is True and m["yellow_junction_returns"]["into_m"] == 10.0
    assert m["union_mills_bus_stop_t101"] is True
    for s_ in ("false = the white dashes of 0.40.4", "(0.25 m, as 0.40.4)", "false = the lines cut at the mouth, as 0.40.4",
               "false = the 48 m single yellow at the kerb of 0.40.4"):
        assert s_ in text


def test_two_mouths_in_one_cut_get_only_the_outer_corners(tmp_path):
    """Two public roads 8 m apart share one cut: the yellow comes round the first one's near corner and the last one's
    far corner, and is never drawn along the course between them (Alexander Drive, Bray Hill; Parliament Square)."""
    _survey(tmp_path, ROWS)
    sc = _Sc(tmp_path)
    sc.mouth[96:113, 0] = True
    sc.mouth_gw = sc.mouth.copy()
    sc.junc[94:115, 0] = True
    (cls, d, ed), = sc._side_pieces
    sc._side_pieces = [(cls, d, ed), (cls, d + np.array([8.0, 0.0]), ed)]
    p = markings.Paint(sc, _Lay(), _Surface(), lambda e, n, z: (e, n, z), {"collide": False, **ALL_ON})
    lay = p.lay
    st = p.build()
    assert st["yellow_return_corners"] == 2 and st["yellow_return_mouths"] == 2
    course = [pt for m, f in lay.faces if m == "line_yellow" for pt in f if 0 < pt[1] <= HALF]
    assert not any(98.0 < pt[0] < 110.0 for pt in course)
    assert {r[0] for r in p.log if r[0].startswith("yellow_return_")} == {"yellow_return_L_near", "yellow_return_L_far"}
