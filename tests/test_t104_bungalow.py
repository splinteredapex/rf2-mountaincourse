"""T-104: the Bungalow tram crossing. The course's paint as the 2025 films show it (rows tagged "[Bungalow T-104]",
switch markings.bungalow_paint_t104) and the rails across the road as flush dark lines (markings.tram_rail_grooves_t104)."""
import csv
import inspect
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import markings  # noqa: E402

PAINT = list(csv.DictReader((ROOT / "data/road_paint_survey.csv").open(encoding="utf-8")))
NEW = [r for r in PAINT if "[Bungalow T-104]" in r["notes"]]
OLD = [r for r in PAINT if "[before Bungalow T-104]" in r["notes"]]
TRACK = (ROOT / "config/track.yaml").read_text(encoding="utf-8")
MK = yaml.safe_load(TRACK)["markings"]


def _key(r):
    return (r["kind"], r["side"], r["value"], float(r["station_from_m"]), float(r["station_to_m"]))


def test_rows_tagged_and_sourced():
    assert len(NEW) == 8 and all(r["film"] == "video_lap360_2025" for r in NEW)
    assert all(markings.survey_marking(r) for r in NEW)
    add = [r for r in csv.DictReader((ROOT / "data/paint_survey_additions.csv").open(encoding="utf-8"))
           if "[Bungalow T-104]" in r["notes"]]
    assert sorted(map(_key, add)) == sorted(map(_key, NEW))
    assert all("T-104" in r["basis"] and "SEEN" in r["basis"] for r in add)
    # the replaced rows are the 2023 film's six through the crossing; none is also a new row
    assert len(OLD) == 6 and all(r["film"] == "video_2023" and 49540 <= float(r["station_from_m"]) <= 49710 for r in OLD)
    assert not any("[Bungalow T-104]" in r["notes"] for r in OLD)


def test_what_the_films_show():
    k = {(r["kind"], r["side"], r["value"]): r for r in NEW if r["kind"] != "crossing"}
    dw = k[("centre", "C", "double_solid")]
    assert (float(dw["station_from_m"]), float(dw["station_to_m"])) == (49610, 49671)   # over both tracks (49,641-49,646)
    stops = sorted((float(r["station_from_m"]), "opposing" in r["notes"]) for r in NEW if r["value"] == "signal_stop_line")
    assert stops == [(49622, False), (49667, True)]                 # before the rails, and the opposing lane's after them
    assert float(k[("edge", "L", "broken")]["station_to_m"]) == float(k[("edge", "L", "solid")]["station_from_m"]) == 49650
    assert float(k[("edge", "R", "solid")]["station_to_m"]) == float(k[("edge", "R", "broken")]["station_from_m"]) == 49664
    # the 2023 rows retired: the double white 22 m short, the stop line 16 m early, no left edge, the right edge's gap
    assert {(_key(r)[0], _key(r)[1], _key(r)[2]) for r in OLD} == {
        ("centre", "C", "double_solid"), ("crossing", "C", "signal_stop_line"), ("edge", "L", "none"),
        ("edge", "R", "broken"), ("edge", "R", "solid"), ("edge", "R", "none")}


def _rows(on):
    class Sc:
        work = ROOT
        root = ROOT
        st = np.arange(49300.0, 50000.0, 1.0)
        s_map = None
        to_new = None

    p = markings.Paint.__new__(markings.Paint)
    p.sc, p.c, p.step, p.stats = Sc(), {"bungalow_paint_t104": on, "use_paint_survey": True}, 1.0, {}
    notes = [r.get("notes") or "" for _, r, _ in p.rows()]
    return sum("[Bungalow T-104]" in n for n in notes), sum("[before Bungalow T-104]" in n for n in notes)


def test_paint_switch():
    assert _rows(True) == (8, 0)
    assert _rows(False) == (0, 6)
    assert MK["bungalow_paint_t104"] is True and "false = the paint of 0.40.12" in TRACK


def test_grooves_config():
    g = MK["tram_rail_grooves_t104"]
    assert g["enabled"] is True and g["material"] == "line_black" and g["classes"] == ["light_rail"]
    assert g["window_m"][0] < 49641 and g["window_m"][1] > 49646 and abs(g["gauge_m"] - 1.067) < 1e-9
    assert "as 0.40.12" in TRACK


def test_grooves_flank_each_rail():
    """A straight track along +x: four dark lines each side of the centre, beside each rail's head, nothing else."""
    p = markings.Paint.__new__(markings.Paint)
    got = []

    def wp(mat, rect, zpad, reach_m=30.0, beyond=True):
        assert mat == "line_black" and beyond is False
        ys = [c[1] for c in rect.exterior.coords]
        got.append((round(min(ys), 4), round(max(ys), 4)))
        return rect.area
    p.world_paint = wp
    d = np.array([[0.0, 0.0], [1.0, 0.0], [2.0, 0.0]])
    area = p._groove_rails(d, 1.067, 0.035, 0.04, 0.03, "line_black")
    bands = sorted(set(got))
    h = 1.067 / 2
    want = sorted({(round(s * a, 4), round(s * b, 4)) if s > 0 else (round(s * b, 4), round(s * a, 4))
                   for s in (-1, 1) for a, b in ((h - 0.035 - 0.04, h - 0.035), (h + 0.035, h + 0.035 + 0.03))})
    assert bands == want
    assert abs(area - 2 * 2 * (0.04 + 0.03)) < 1e-9          # two rails, 2 m of track, 70 mm of dark line per rail


def test_grooves_off_and_world_paint_default():
    p = markings.Paint.__new__(markings.Paint)
    p.c, p.stats = {"tram_rail_grooves_t104": {"enabled": False}}, {}
    assert p.tram_grooves() == 0.0 and p.stats == {}
    p.c = {}
    assert p.tram_grooves() == 0.0 and p.stats == {}
    assert inspect.signature(markings.Paint.world_paint).parameters["beyond"].default is True
