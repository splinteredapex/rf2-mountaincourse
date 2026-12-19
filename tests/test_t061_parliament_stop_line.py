"""T-061 (19 Dec 2026): Parliament Square's signal stop line across the course's lane at lap 38,140 (the row tagged
"[T-061 stop line]", switch markings.parliament_stop_line_t061; SEEN in the 2022 car film, the 2023 onboard and the
2025 360 lap)."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import markings  # noqa: E402

TAG = "[T-061 stop line]"
PAINT = list(csv.DictReader((ROOT / "data/road_paint_survey.csv").open(encoding="utf-8")))
ADD = list(csv.DictReader((ROOT / "data/paint_survey_additions.csv").open(encoding="utf-8")))
TRACK = (ROOT / "config/track.yaml").read_text(encoding="utf-8")


def test_row_appended_tagged_and_sourced():
    rows = [r for r in PAINT if TAG in r["notes"]]
    assert len(rows) == 1                                                 # appended, never inserted: only later
    k = next(i for i, r_ in enumerate(PAINT) if r_ is rows[0])            # place tasks' tagged rows follow it (T-111)
    assert all("[T-" in r_["notes"] for r_ in PAINT[k + 1:])
    r = rows[0]
    assert (r["kind"], r["side"], r["value"], r["confidence"]) == ("crossing", "C", "signal_stop_line", "high")
    assert float(r["station_from_m"]) == 38140 and "[car2022 paint]" in r["notes"]
    assert markings.survey_marking(r) == "signal_stop_line"
    assert "opposing" not in r["notes"] and "oncoming" not in r["notes"]  # the course's own lane (race direction)
    add = [a for a in ADD if TAG in a["notes"]]
    assert len(add) == 1 and ADD[-1] is add[0] and "SEEN" in add[0]["basis"] and "ESTIMATED" in add[0]["basis"]


def _drawn(on):
    class Sc:
        work = ROOT
        root = ROOT
        st = np.arange(37900.0, 38400.0, 1.0)
        s_map = None
        to_new = None

    p = markings.Paint.__new__(markings.Paint)
    p.sc, p.c, p.step, p.stats = Sc(), {"parliament_stop_line_t061": on, "use_paint_survey": True}, 1.0, {}
    return sum(TAG in (r.get("notes") or "") for _, r, _ in p.rows())


def test_switch():
    assert _drawn(True) == 1 and _drawn(False) == 0
    mk = yaml.safe_load(TRACK)["markings"]
    assert mk["parliament_stop_line_t061"] is True and "false = the paint of 0.40.14" in TRACK
