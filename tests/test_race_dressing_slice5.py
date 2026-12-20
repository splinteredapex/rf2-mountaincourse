"""T-105 slice 5 (19 Dec 2026): marshals' huts and stores at the named corners, from a film survey of 74 corners
(data/marshal_huts.csv), behind race_day.slice5.marshal_huts; false = lap 0.40.15."""
import csv
import re
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import street_furniture as sf  # noqa: E402

TEXT = (ROOT / "config/dressing.yaml").read_text(encoding="utf-8")
RD = yaml.safe_load(TEXT)["race_day"]
ROWS = list(csv.DictReader((ROOT / "data/marshal_huts.csv").open(encoding="utf-8")))


class _Lay:
    def __init__(self):
        self.tris, self.v, self.kinds = 0, [], set()

    def look(self, kind, look, e, n, pts, normal=None, corners=True):
        self.tris += len(pts) - 2
        self.v += [tuple(p) for p in pts]
        self.kinds.add(kind)

    def textured(self, kind, look, e, n, pts, normal=None, corners=True, house=(1.0, 1.0, 1.0)):
        self.look(kind, look, e, n, pts)

    def mesh(self, kind, mat, e, n):
        lay = self

        class M:
            def face(self, pts, normal=None, uv=None, tint=None, vn=None):
                lay.look(kind, mat, e, n, pts)
        return M()


def P(x, y, z):
    return np.array([float(x), float(y), float(z)])


T, F = np.array([1.0, 0.0]), np.array([0.0, 1.0])


def test_switch_on_appended_last_and_documented():
    assert RD["slice5"]["marshal_huts"] is True
    keys = list(RD)
    assert keys.index("slice5") > keys.index("slice4_keepout")
    # T-117, T-129 and T-137 (20 Dec) appended their blocks after these
    assert [k for k in keys if k not in ("t117", "t129", "t137")][-2:] == ["slice5", "slice5_huts"]
    assert RD["slice5_huts"]["file"] == "data/marshal_huts.csv"
    assert re.search(r"#\s+marshal_huts:.*false = as lap 0\.40\.15", TEXT, re.S)


def test_rows_are_film_confirmed_and_off_the_road():
    assert len(ROWS) == 5
    for r in ROWS:
        assert r["side"] in ("L", "R")
        assert r["kind"] in ("timber_hut", "steel_store")
        assert r["confidence"] in ("high", "med")
        assert re.search(r"\d+(\.\d)? s", r["seen"]), r["station_m"]   # film time on every row (SEEN)
        assert r["estimated"]
        # the footprint's road face stands at least 2 m past the road edge
        assert float(r["beyond_m"]) - float(r["d_m"]) / 2 >= 2.0, r["station_m"]
    # one row per corner, none within 100 m of another on the same side
    st = sorted((r["side"], float(r["station_m"])) for r in ROWS)
    for (s1, a), (s2, b) in zip(st, st[1:]):
        assert s1 != s2 or b - a > 100


def test_ramsey_hut_is_on_the_right():
    # a reader called it left; the 360 lap abeam right at 2,617.6 s and the 2022 car film both have it on the right
    r = next(r for r in ROWS if r["station_m"] == "39336")
    assert r["side"] == "R" and r["roof"] == "gable" and r["hatch"] == "1"


def test_models_small_solid_and_feet_below_ground():
    cases = [lambda l: sf.steel_store(l, 0, 0, 5.0, T, F, P, vent=True),
             lambda l: sf.steel_store(l, 0, 0, 5.0, T, F, P, w=4.6, units=2, door_to_road=True),
             lambda l: sf.timber_hut(l, 0, 0, 5.0, T, F, P),
             lambda l: sf.timber_hut(l, 0, 0, 5.0, T, F, P, roof="gable", hatch=True)]
    for fn in cases:
        lay = _Lay()
        fn(lay)
        assert 0 < lay.tris <= 150
        assert lay.kinds == {"RaceDay"}
        z = np.array(lay.v)[:, 2]
        assert z.min() <= 5.0 - 0.25          # walls go into the ground: no floating foot on a slope
        assert z.max() <= 5.0 + 3.2


def test_hut_drawn_only_with_the_switch():
    import dressing
    src = Path(dressing.__file__).read_text(encoding="utf-8")
    assert 'if self.slice5("marshal_huts"):' in src
    assert "def slice5_huts(self)" in src


def test_sky_hill_cottage_omitted_where_the_films_show_the_stores():
    lm = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
    e = next(e for e in lm if e.get("name", "").startswith("Sky Hill, map outline by the marshals' stores"))
    assert e["omit"] is True and e["enabled"] is True and e["side"] == "L"
    a, b = e["station_ref"]
    assert a <= 36090 <= b and a <= 36096 <= b
    assert "2,040.8 s" in e["seen"]
    r = next(r for r in ROWS if r["station_m"] == "36090")
    assert r["side"] == "L" and r["units"] == "2"


def test_survey_row_18409_replaced_by_the_store_where_the_films_put_it():
    r = next(r for r in ROWS if r["station_m"] == "18350")
    assert r["replaces_survey_m"] == "18409" and r["side"] == "R"
    import dressing
    src = Path(dressing.__file__).read_text(encoding="utf-8")
    assert "slice5_survey_hut_replaced" in src
