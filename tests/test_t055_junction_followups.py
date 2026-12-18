"""T-055 (review-v0.37.0 plan 5, 6, 7, 13): the data fixes at Braddan, Kirk Braddan, Ballacraine and Kennaa stay put."""
import csv
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    return list(csv.DictReader((ROOT / "data" / name).open(encoding="utf-8")))


def test_kirk_braddan_signs_before_the_give_way_line():
    # the course's give-way line at Kirk Braddan is at 2,770 m (data/road_paint_survey.csv, hand-placed in T-034)
    adds = [r for r in rows("sign_audit.csv") if r["verdict"] == "add" and 2750 <= float(r["map_station_m"]) <= 2800
            and r["sign"] in ("give_way", "mini_roundabout")]
    assert len(adds) == 2
    assert all(float(r["map_station_m"]) < 2770 for r in adds)


def test_braddan_road_wall_starts_along_the_course():
    j = yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))
    j = j if isinstance(j, list) else j.get("junctions", j)
    bb = next(x for x in j if x["name"].startswith("Braddan Bridge"))
    line = bb["walls"][0]["line"]
    assert line[0] == [54.1610674, -4.504656]          # 2,591 m, where the survey's wall along the course stops


def test_stale_survey_rows_corrected_and_locked():
    r = rows("roadside_survey.csv")
    walls = [x for x in r if x["side"] == "R" and x["kind"] == "edge" and x["value"] == "stone_wall"
             and 2570 <= float(x["station_from_m"]) <= 2600]
    assert walls and all(float(x["station_to_m"]) <= 2600 and x["placed"].startswith("hand@") for x in walls)
    bc = [x for x in r if x["side"] == "L" and x["notes"].startswith("dry stone wall with grass top; spectators")]
    assert len(bc) == 1 and float(bc[0]["station_to_m"]) <= 12240 and bc[0]["placed"] == "hand@12238"


def test_kennaa_wall_starts_at_11205():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    runs = [x for x in c["scenery"]["front_garden_walls"]["runs"] if x.get("switch") == "kennaa_cottages"]
    assert runs and runs[0]["from_m"] == 11205 and runs[0]["pieces"][0]["from_m"] == 11205
