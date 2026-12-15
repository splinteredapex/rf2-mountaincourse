"""tools/film_survey.py: the committed survey is the source of truth (15 Dec 2026, docs/film-survey.md "Locked rows
and the ingest ledger"). merge never moves a locked row (column `placed` hand or kept) and still re-places the film's
rows when an anchor changes; ingest reads each stretch file in work/ once (data/survey_ingested.csv)."""
import csv
import sys
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import film_survey as fs  # noqa: E402

FILM = "video_2023"


def _write(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _row(t0, t1, side, kind, value, s0, s1, placed="", notes=""):
    return {"station_from_m": str(s0), "station_to_m": str(s1), "side": side, "kind": kind, "value": value,
            "height": "", "setback": "", "notes": notes, "confidence": "high", "film": FILM,
            "t_from_s": str(t0), "t_to_s": str(t1), "placed": placed}


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A film whose baseline puts the bike at 10 m per second (station = label = 10 t), no anchors, three survey
    files in tmp_path, no build/lap (no map check), stretch folders in tmp_path/work."""
    d = tmp_path / "data"
    d.mkdir()
    _write(d / "film_alignment.csv", ["film", "video_s", "label_m", "station_m"],
           [{"film": FILM, "video_s": t, "label_m": 10 * t, "station_m": 10 * t} for t in range(0, 101, 10)])
    _write(d / "film_anchors.csv", ["film", "video_s", "station_m", "source", "evidence"], [])
    survey = [_row(10, 12, "L", "edge", "hedge", 100, 120),
              _row(30, 32, "L", "edge", "stone_wall", 300, 320),
              _row(50, 52, "R", "building", "pub", 560, 575, placed="hand@500", notes="13 Dec: moved by hand"),
              _row(52, 55, "R", "edge", "stone_wall", 520, 550),
              _row(70, 71, "R", "edge", "hedge", 700, 710)]
    _write(d / "roadside_survey.csv", fs.SURVEY_COLS, survey)
    _write(d / "raceday_survey.csv", fs.SURVEY_COLS,
           [_row(50, 50, "L", "people", "few@verge", 495, 495, placed="kept@500")])
    paint = [{"station_from_m": "300", "station_to_m": "400", "kind": "edge", "side": "L", "value": "solid",
              "colour": "white", "confidence": "high", "notes": "", "film": FILM, "t_from_s": "30", "t_to_s": "40",
              "prelim_from_m": "300", "prelim_to_m": "400", "snapped_to": "", "placed": ""}]
    _write(d / "road_paint_survey.csv", fs.PAINT_COLS, paint)
    w = tmp_path / "work"
    for sub in ("survey_out", "raceday_out", "paint_out"):
        (w / sub).mkdir(parents=True)
    for name, path in (("ALIGN", d / "film_alignment.csv"), ("ANCHORS", d / "film_anchors.csv"),
                       ("HOLDS", d / "paint_survey_holds.csv"), ("SURVEY", d / "roadside_survey.csv"),
                       ("PAINT", d / "road_paint_survey.csv"), ("RACEDAY", d / "raceday_survey.csv"),
                       ("ADDS", d / "survey_additions.csv"), ("PADDS", d / "paint_survey_additions.csv"),
                       ("INGESTED", d / "survey_ingested.csv"), ("BUILD", tmp_path / "build/lap"),
                       ("OUT", w / "survey_out"), ("RACEDAY_OUT", w / "raceday_out"), ("PAINT_OUT", w / "paint_out")):
        monkeypatch.setattr(fs, name, path)
    monkeypatch.delenv("RACEDAY_OUT_EXTRA", raising=False)
    return tmp_path


def _args(**k):
    base = dict(dry_run=False, list=0, tag="hand", tol=1.0, max=300, reingest=[], mark_done=False,
                film=None, t_from=None, t_to=None, file=None)
    base.update(k)
    return types.SimpleNamespace(**base)


def _stations(path):
    return {(r["t_from_s"], r["kind"]): (r["station_from_m"], r["station_to_m"], r["placed"]) for r in fs.read_csv(path)}


def test_merge_keeps_locked_rows_and_is_a_fixed_point(world):
    fs.cmd_merge(_args())
    s = _stations(fs.SURVEY)
    assert s[("50", "building")] == ("560", "575", "hand@500")          # hand-placed: kept
    assert s[("52", "edge")][:2] == ("520", "550")                       # the film's placement
    assert s[("10", "edge")][:2] == ("100", "120")
    assert _stations(fs.RACEDAY)[("50", "people")][:2] == ("495", "495")  # kept
    first = Path(fs.SURVEY).read_bytes()
    fs.cmd_merge(_args())
    assert Path(fs.SURVEY).read_bytes() == first                        # run twice it moves nothing


def test_dry_run_writes_nothing(world):
    a = _row(40, 41, "L", "edge", "hedge", 999, 999)
    rows = fs.read_csv(fs.SURVEY) + [a]
    _write(fs.SURVEY, fs.SURVEY_COLS, rows)
    before = Path(fs.SURVEY).read_bytes()
    fs.cmd_merge(_args(dry_run=True))
    assert Path(fs.SURVEY).read_bytes() == before


def test_new_anchor_moves_film_rows_between_its_neighbours_only(world, capsys):
    with open(fs.ANCHORS, "a", newline="", encoding="utf-8") as f:
        f.write(f"{FILM},20.0,200.0,checked,start\n{FILM},50.0,540.0,checked,scratch\n{FILM},80.0,800.0,checked,end\n")
    fs.cmd_merge(_args(list=10))
    s = _stations(fs.SURVEY)
    assert s[("10", "edge")][:2] == ("100", "120")                       # outside the anchors' spans: no change
    assert s[("30", "edge")][:2] == ("313", "336")                       # 20-50 s: +40 m spread linearly
    assert s[("52", "edge")][:2] == ("557", "583")                       # 50-80 s
    assert s[("70", "edge")][:2] == ("713", "722")
    assert s[("50", "building")] == ("560", "575", "hand@500")          # locked: not moved
    assert _stations(fs.RACEDAY)[("50", "people")][:2] == ("495", "495")
    out = capsys.readouterr().out
    assert "the film's placement under them has moved" in out and "film 500 -> 540" in out
    p = fs.read_csv(fs.PAINT)[0]
    assert (p["station_from_m"], p["station_to_m"]) == ("313", "427")     # paint follows the same model


def test_lock_finds_hand_edits_and_guards_against_anchor_changes(world):
    rows = fs.read_csv(fs.SURVEY)
    rows[0]["station_from_m"] = "95"                                     # a person moves the hedge by 5 m
    rows[0]["notes"] = "moved 15 Dec, frame check"
    rows[1]["station_to_m"] = "330"                                      # and a wall's end, no note
    _write(fs.SURVEY, fs.SURVEY_COLS, rows)
    fs.cmd_lock(_args(tag="auto"))
    s = _stations(fs.SURVEY)
    assert s[("10", "edge")] == ("95", "120", "hand@100")
    assert s[("30", "edge")] == ("300", "330", "kept@300")
    assert s[("70", "edge")][2] == ""
    fs.cmd_merge(_args())
    assert _stations(fs.SURVEY)[("10", "edge")][:2] == ("95", "120")
    # an anchor change not yet merged makes many rows differ: lock refuses
    with open(fs.ANCHORS, "a", newline="", encoding="utf-8") as f:
        f.write(f"{FILM},60.0,640.0,checked,scratch\n")
    before = Path(fs.SURVEY).read_bytes()
    with pytest.raises(SystemExit):
        fs.cmd_lock(_args(max=1))
    assert Path(fs.SURVEY).read_bytes() == before


def test_unlock_lets_merge_place_the_row_again(world):
    fs.cmd_unlock(_args(film=FILM, t_from=49.0, t_to=51.0, file="roadside"))
    fs.cmd_merge(_args())
    assert _stations(fs.SURVEY)[("50", "building")] == ("500", "520", "")
    assert _stations(fs.RACEDAY)[("50", "people")][2] == "kept@500"     # other file untouched


def test_ingest_reads_each_stretch_file_once(world):
    stretch = Path(fs.OUT) / f"{FILM}__00000_01000.csv"
    new = [_row(60, 61, "L", "furniture", "bus_shelter", 600, 600), _row(70, 71, "R", "edge", "hedge", 700, 710)]
    _write(stretch, fs.SURVEY_COLS[:-1], new)
    fs.cmd_ingest(_args())
    rows = fs.read_csv(fs.SURVEY)
    assert sum(r["kind"] == "furniture" for r in rows) == 1               # new row taken, the known one not doubled
    assert sum(r["t_from_s"] == "70" for r in rows) == 1
    led = fs.read_csv(fs.INGESTED)
    assert led[0]["file"] == f"survey_out/{stretch.name}" and led[0]["taken"] == "1"
    # the data is corrected (the shelter is on the right); the old stretch file must not bring the left one back
    for r in rows:
        if r["kind"] == "furniture":
            r["side"] = "R"
    _write(fs.SURVEY, fs.SURVEY_COLS, rows)
    fs.cmd_ingest(_args())
    assert sum(r["kind"] == "furniture" for r in fs.read_csv(fs.SURVEY)) == 1
    # a stretch file changed after ingest is named and skipped, unless re-ingested by name
    _write(stretch, fs.SURVEY_COLS[:-1], new + [_row(80, 81, "L", "edge", "sod_bank", 800, 810)])
    fs.cmd_ingest(_args())
    assert not any(r["t_from_s"] == "80" for r in fs.read_csv(fs.SURVEY))
    fs.cmd_ingest(_args(reingest=[f"survey_out/{stretch.name}"]))
    rows = fs.read_csv(fs.SURVEY)
    assert any(r["t_from_s"] == "80" for r in rows)
    assert sum(r["kind"] == "furniture" for r in rows) == 2               # re-ingest is by key: the old L row returns


def test_mark_done_records_without_reading(world):
    stretch = Path(fs.RACEDAY_OUT) / f"{FILM}__00000_01000.csv"
    _write(stretch, fs.SURVEY_COLS[:-1], [_row(60, 61, "L", "people", "crowd@verge", 600, 600)])
    fs.cmd_ingest(_args(mark_done=True))
    fs.cmd_ingest(_args())
    assert not any(r["t_from_s"] == "60" for r in fs.read_csv(fs.RACEDAY))


def test_dry_run_writes_no_alignment_csv_into_build(world, monkeypatch):
    seen = []

    class FakeCheck:
        @staticmethod
        def check(rows, junc, bld, out_csv=None):
            seen.append(out_csv)
            return [], []

    monkeypatch.setattr(fs, "map_side", lambda: (FakeCheck, [], []))
    fs.cmd_merge(_args(dry_run=True))
    fs.cmd_merge(_args())
    assert seen == [None, fs.BUILD / "survey_alignment.csv"]
