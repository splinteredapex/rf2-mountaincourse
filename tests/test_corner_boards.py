"""The TT corner boards' film switch (config/signs.yaml tt_corner_boards.mode; docs/sign-audit.md "TT corner boards")."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import corner_boards  # noqa: E402

AUDIT = ROOT / "data/corner_board_audit.csv"


def test_rule_mode_is_the_csv():
    rows = corner_boards.load_rows(ROOT, {"mode": "rule", "estimated": True})
    with (ROOT / "data/corner_boards.csv").open(encoding="utf-8") as f:
        assert len(rows) == sum(1 for _ in csv.DictReader(f))


def test_film_mode_keeps_only_seen_boards():
    rows = corner_boards.load_rows(ROOT, {"mode": "film"})
    audit = list(csv.DictReader(AUDIT.open(encoding="utf-8")))
    assert len(rows) == sum(1 for r in audit if r["verdict"] in ("keep", "add"))
    for r in rows:
        assert r["seen"] == "SEEN" and r["film"] and r["film_t_s"]
        assert r["side"] in ("L", "R") and float(r["station_m"]) > 0
        assert r["name"].strip() and r["corner_station_m"].strip()


def test_audit_covers_every_csv_row():
    with (ROOT / "data/corner_boards.csv").open(encoding="utf-8") as f:
        names = [r["name"] for r in csv.DictReader(f)]
    audit = [r for r in csv.DictReader(AUDIT.open(encoding="utf-8")) if r["verdict"] != "add"]
    assert [r["name"] for r in audit] == names
    for r in audit:
        assert r["seen"] in ("SEEN", "NOT_SEEN", "UNCLEAR")
        assert (r["verdict"] == "keep") == (r["seen"] == "SEEN")
