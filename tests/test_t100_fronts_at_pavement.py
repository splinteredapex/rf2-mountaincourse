"""T-100 (19 Dec 2026): buildings the films show at the pavement that the map drew back or short.

The fix is data (data/building_fronts.csv rows whose `enabled` names the switch scenery.fronts_at_pavement_t100) plus
one generator rule: a building_fronts row's `enabled` may name a scenery switch (pipeline/scenery.py _fronts_by_hand).
"""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

from scenery import switch_on  # noqa: E402

KEY = "fronts_at_pavement_t100"


def _rows():
    return list(csv.DictReader((ROOT / "data/building_fronts.csv").open(encoding="utf-8")))


def _kept(c, rows):
    """The filter _fronts_by_hand applies to the rows' `enabled` column."""
    rows = [r for r in rows if str(r.get("enabled") or "true").strip().lower() != "false"]
    return [r for r in rows if str(r.get("enabled") or "").strip().lower() in ("", "true") or switch_on(c, r.get("enabled"))]


def test_switch_on_by_default():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert c.get(KEY) is True


def _terms(r):
    return [t.strip().lstrip("!") for t in (r.get("enabled") or "").split("&")]


def test_rows_behind_switch():
    t100 = [r for r in _rows() if KEY in _terms(r)]   # T-094 splits ea51f461 into two rows, "KEY&..." each
    got = {(r["map_id"], r["action"], r["side"]) for r in t100}
    assert got == {("31309559", "square", "L"), ("a9ff2a3c", "square", "L"), ("ea51f461", "square", "L")}
    for r in t100:
        assert r["film"] and r["t_s"] and r["basis"].startswith("seen")
        assert float(r["setback_m"]) >= 1.0          # never on the carriageway: the pavement rule keeps it behind


def test_switch_off_restores_rows():
    rows = _rows()
    on = _kept({KEY: True}, rows)
    off = _kept({KEY: False}, rows)
    base = [r for r in rows if str(r.get("enabled") or "true").strip().lower() != "false"
            and KEY not in _terms(r)]
    assert len(on) - len(off) == 3
    assert off == base                                 # off: exactly the rows before T-100 (0.40.3)


def test_switch_term_forms():
    assert switch_on({}, KEY)                          # a key not in config: on
    assert not switch_on({KEY: False}, KEY)
    assert switch_on({KEY: False}, "!" + KEY)
