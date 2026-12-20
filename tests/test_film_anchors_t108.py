"""T-108 (19 Dec 2026, docs/film-anchors-applied.md): the twice-read film anchors applied, the wrong ones retired, the
locked and hand-set rows kept, and what is keyed to the moved rows moved with them (tools/film_rekey.py)."""
import csv
import re
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import film_survey as fs  # noqa: E402


def _anchors():
    return list(csv.DictReader(open(ROOT / "data/film_anchors.csv", encoding="utf-8")))


def _find(film, t):
    return [r for r in _anchors() if r["film"] == film and abs(float(r["video_s"]) - t) < 0.005]


def test_the_twice_read_anchors_are_applied():
    second = list(csv.DictReader(open(ROOT / "data/film_anchor_second_reading.csv", encoding="utf-8")))
    applied = left = 0
    for r in second:
        if r["role"] != "proposal" or not r["anchor_to_apply"].strip():
            continue
        t, s = (float(x) for x in r["anchor_to_apply"].split("="))
        got = _find(r["film"], t)
        if r["film"] == "video_car2022" and r["check_point"].startswith("P065"):
            assert not got, "P065 is left out: 27 then 7 m/s against the stream-bridge and Laurel Bank anchors"
            left += 1
            continue
        assert len(got) == 1 and got[0]["source"] == "checked" and abs(float(got[0]["station_m"]) - s) < 0.5, r["check_point"]
        assert "docs/film-anchor-second-reading.md" in got[0]["evidence"]
        applied += 1
    assert (applied, left) == (50, 1)


def test_glencrutchery_road_by_the_count():
    for t, s in ((1254.35, 60039), (1256.5, 60104), (1258.6, 60194), (1261.3, 60349), (1262.2, 60404), (1263.1, 60462)):
        got = _find("video_2023", t)
        assert len(got) == 1 and got[0]["source"] == "checked" and float(got[0]["station_m"]) == s
    assert _find("video_2023", 1265.3)[0]["source"] == "candidate"
    assert _find("video_2023", 1258.9)[0]["source"] == "retired"
    for t in (1252.7, 1264.4):
        assert _find("video_2023", t)[0]["source"] == "checked"


@pytest.mark.parametrize("film,t", [("video_2023", 100.7), ("video_2023", 792.2), ("video_2023", 794.6),
                                    ("video_2023", 1195.7), ("video_car2022", 1340.0), ("video_car2022", 2083.0),
                                    ("video_car2022", 1699.6), ("video_car2022", 308.0), ("video_car2022", 1817.8)])
def test_retired(film, t):
    got = _find(film, t)
    assert len(got) == 1 and got[0]["source"] == "retired" and "T-108" in got[0]["evidence"]


def test_kept_anchors():
    """Vernon Road is right (the audit was wrong to retire it); 468.7 s stays until a settled replacement."""
    assert _find("video_2023", 790.7)[0]["source"] == "checked"
    assert _find("video_2023", 468.7)[0]["source"] == "checked"


def test_the_curve_runs_through_the_new_anchors_and_forwards():
    for film in fs.FILMS:
        m = fs.Alignment(film)           # exits if the film would run backwards
        for t, s, src, ev in m.anchors:
            if "T-108" in ev:
                assert abs(float(m.station(t)) - s) < 0.5


def test_locked_rows_survive():
    """Counts after T-108: roadside 37 (31 + the four T-007 Ballacraine rows, hand-moved 18 Dec and now locked, + the
    2023 fence row 247.1 s L kept at 12,213 behind the car film's wall, test_t007, + the Garey Road speed sign 705.7 s L
    kept with its pad by the 34,938 roundels), paint 46 (7 + 37 held by
    data/paint_survey_holds.csv + Strang Road and Lheaney Road kept on their mouths + the Jubilee Oak give-way and its
    centre row, 76.0 s, kept at 2,623 where the car film and the mapped ring agree), race day 17 (12 + five film pads
    round sign posts kept on their drawn posts: tests/test_sign_reverse.py, and Garey Road 705.7 s by the 34,938
    roundels the section build dropped it from)."""
    # T-108 slice 3: the 2023 roadside, race-day and paint rows at the Bungalow (49,500-49,760) are locked at their 0.40.13
    # stations, the Bungalow as T-103, T-104, T-105 and T-110 fitted it, when the tram-crossing anchor (1028.6 s) came in
    # and every other 2023 paint row the slice-3 anchors moved (43, 1-9 m at 29.5-30.95 km and on the Bungalow's
    # approach): the road paint and track.obj stay as the base
    bung = "T-108 slice 3: kept at its 0.40.13 stations"
    n = {p.name: sum(1 for r in fs.read_csv(p) if fs.locked(r) and bung not in r["notes"])
         for p in (fs.SURVEY, fs.PAINT, fs.RACEDAY)}
    assert n == {"roadside_survey.csv": 37, "road_paint_survey.csv": 48, "raceday_survey.csv": 17}
    b = {p.name: sum(1 for r in fs.read_csv(p) if fs.locked(r) == "hand" and bung in r["notes"]
                     and r["film"] == "video_2023") for p in (fs.SURVEY, fs.PAINT, fs.RACEDAY)}
    assert b == {"roadside_survey.csv": 16, "road_paint_survey.csv": 61, "raceday_survey.csv": 21}
    paint = fs.read_csv(fs.PAINT)
    for t, side, value, st in (("97.7", "R", "give_way_line", "3619"), ("112.0", "R", "give_way_line", "4182"),
                               ("795.1", "L", "stop_line", "38833"), ("76.0", "C", "give_way_line", "2623")):
        r = [x for x in paint if x["film"] == "video_2023" and x["t_from_s"] == t and x["side"] == side
             and x["value"] == value]
        assert len(r) == 1 and r[0]["station_from_m"] == st and fs.locked(r[0]) == "hand"
    race = fs.read_csv(fs.RACEDAY)
    for t, side, st in (("58.8", "R", "1999"), ("93.7", "R", "3320"), ("228.0", "L", "11086"), ("594.3", "R", "29015"),
                         ("705.7", "L", "34933")):
        r = [x for x in race if x["film"] == "video_2023" and x["t_from_s"] == t and x["side"] == side
             and x["value"] == "padding" and fs.locked(x)]
        assert len(r) == 1 and r[0]["station_from_m"] == st
    road = [x for x in fs.read_csv(fs.SURVEY) if x["film"] == "video_2023" and x["t_from_s"] == "247.1" and x["side"] == "L"]
    assert len(road) == 1 and road[0]["station_from_m"] == "12213" and fs.locked(road[0]) == "hand"
    sign = [x for x in fs.read_csv(fs.SURVEY) if x["film"] == "video_2023" and x["t_from_s"] == "705.7" and x["side"] == "L"
            and x["value"] == "road_sign"]
    assert len(sign) == 1 and sign[0]["station_from_m"] == "34933" and fs.locked(sign[0]) == "hand"


def test_hand_rows_left():
    """Rows set by hand against things the anchors do not move stay put and are listed as left in the ledger."""
    led = [r for r in _ledger() if r["rule"] == "left"]
    for f, line in [("data/edge_heights_film.csv", n) for n in (2, 3, 4, 5, 6)] + \
                   [("data/building_fronts.csv", n) for n in (37, 38, 39, 92, 93, 94, 95)]:
        assert any(r["file"] == f and r["line"] == str(line) for r in led), (f, line)
    eh = list(csv.DictReader(open(ROOT / "data/edge_heights_film.csv", encoding="utf-8")))
    assert [(r["from_m"], r["to_m"]) for r in eh[:5]] == [("19080", "19160"), ("19100", "19160"), ("19090", "19160"),
                                                          ("19090", "19100"), ("19100", "19160")]
    # sign audit rows are drawn at their map_station_m: none of them moves
    assert not any(r["file"] == "data/sign_audit.csv" and r["rule"] != "left" for r in _ledger())
    # the marker posts' start is held clear of the Mountain Box lay-by
    assert "from_m: 46245, to_m: 46650" in (ROOT / "config/course.yaml").read_text(encoding="utf-8")


def test_merge_moves_nothing():
    """The survey files are placed by the anchors as committed (roadside and race day; paint needs build/lap)."""
    for path in (fs.SURVEY, fs.RACEDAY):
        rows = fs.read_csv(path)
        if path == fs.SURVEY:
            rows = fs.split_additions(rows, fs.additions())
        models = fs.models_for(rows)
        before = [(r["station_from_m"], r["station_to_m"]) for r in rows]
        fs.place_survey(rows, models)
        moved = [b for b, r in zip(before, rows) if (float(b[0]), float(b[1])) != (float(r["station_from_m"]), float(r["station_to_m"]))]
        assert not moved, f"{path.name}: {len(moved)} rows off their film placement"


def _ledger():
    return list(csv.DictReader(open(ROOT / "data/film_rekey_t108.csv", encoding="utf-8")))


def test_ledger_matches_the_data():
    """Every data move of the ledger stands in its file (so `film_rekey.py undo` can put it back)."""
    cache, last = {}, {}
    for r in _ledger():                  # a cell moved again by a later pass (T-108 slice 2): its last entry stands
        if not r["file"].startswith("data/") or r["rule"] == "left":
            continue
        last[(r["file"], r["line"], r["column"])] = r
    for r in last.values():
        rows = cache.setdefault(r["file"], list(csv.DictReader(open(ROOT / r["file"], encoding="utf-8"))))
        assert rows[int(r["line"]) - 2][r["column"]] == r["after"], r


def test_ledger_matches_the_config():
    """Every config move of the ledger stands in its file. The ledger's line number is only a hint (coordinator,
    19 Dec: three comment lines added to config/signs.yaml moved line 149 and failed this test): the line is found by
    its re-keyed text, as `film_rekey.py undo` finds it."""
    import film_rekey as fr
    groups = {}
    for r in _ledger():
        if r["file"].startswith("data/") or r["rule"] == "left" or r["before"] == "":
            continue
        groups.setdefault((r["file"], int(r["line"]), r["column"], fr.pass_of(r)), []).append((r["before"], r["after"]))
    assert groups
    # a line a later pass re-keyed holds that pass's text: the earlier pass's group is checked through it
    later = {(f, column) for (f, _, column, n) in groups if n > 1}
    def _superseded(f, column, pairs):
        text = fr.after_text(column, pairs)
        return any(f2 == f and c2 == text for (f2, c2) in later)
    lines = {}
    for (f, line, column, n), pairs in groups.items():
        if n == 1 and _superseded(f, column, pairs):
            continue
        ls = lines.setdefault(f, (ROOT / f).read_text(encoding="utf-8").split("\n"))
        text = fr.after_text(column, pairs)
        assert any(text in ln for ln in ls), (f, line, text)
        i = fr.locate_line(ls, line - 1, text, f)
        assert abs(i - (line - 1)) < 400, (f, line, i + 1, text)


def test_ledger_line_is_a_hint():
    import film_rekey as fr
    ls = ["a", "  - {from_m: 10, to_m: 25}", "b", "  - {from_m: 10, to_m: 25, t105: true}"]
    text = fr.after_text("from_m: 10, to_m: 20", [("20", "25")])
    assert text == "from_m: 10, to_m: 25"
    assert fr.locate_line(ls, 1, text, "t") == 1          # still on its line
    assert fr.locate_line(["x", "y"] + ls, 1, text, "t") == 3   # two lines added above: the nearest holder
    assert fr.locate_line(ls, 2, text, "t") in (1, 3)


def test_mouth_fix_keys_still_match_their_rows():
    """race_day.mouth_fixes rows match one survey row by film, side, value and stations (+-0.5 m): every key the
    ledger moved still finds its row."""
    led = {int(r["line"]) for r in _ledger() if r["file"] == "config/dressing.yaml" and "mouth_fixes" in r["key"]}
    assert led
    d = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))
    entries = d["race_day"]["mouth_fixes"]["rows"]
    text = (ROOT / "config/dressing.yaml").read_text(encoding="utf-8").split("\n")
    rd, rs = fs.read_csv(fs.RACEDAY), fs.read_csv(fs.SURVEY)
    checked = 0
    for ln in led:
        m = re.search(r"from_m: (\d+), to_m: (\d+)", text[ln - 1])
        e = next(x for x in entries if x.get("from_m") == int(m.group(1)) and x.get("to_m") == int(m.group(2))
                 and x.get("film") and f"film: {x['film']}" in text[ln - 1])
        rows = rs if e.get("kind") == "edge" else rd
        hit = [r for r in rows if r["film"] == e["film"] and r["side"] == e["side"] and r["value"] == e["value"]
               and abs(float(r["station_from_m"]) - e["from_m"]) <= 0.5 and abs(float(r["station_to_m"]) - e["to_m"]) <= 0.5]
        assert hit, e
        checked += 1
    assert checked == len(led)
