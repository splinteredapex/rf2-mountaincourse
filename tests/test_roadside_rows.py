"""Data and note rules behind review-v0.24.0 findings 1 and 4 (Kirk Michael blue front wall, Mountain marker posts)."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def test_blue_wall_note():
    import scenery
    rows = [r for r in csv.DictReader((ROOT / "data/survey_additions.csv").open(encoding="utf-8"))
            if r["station_from_m"] == "23889" and r["side"] == "R"]
    assert rows, "the blue house's front wall row is in data/survey_additions.csv"
    note = rows[0]["notes"]
    assert scenery.BLUE_WALL.search(note) and not scenery.WHITE_WALL.search(note)
    assert not scenery.BLUE_WALL.search("blue sign on the wall")
    assert not scenery.BLUE_WALL.search("blue-grey painted house behind a stone wall")


def test_marker_post_rows():
    rows = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))["marker_posts"]
    for r in rows:
        assert float(r["from_m"]) < float(r["to_m"])
        assert r.get("side", "B") in ("L", "R", "B")
        assert r.get("band", "black") in ("black", "red")
    # the 2023 film's "every 40 m" stretch on the right, the Verandah to Keppel Gate (review-v0.24.0 finding 4)
    assert any(r.get("side") == "R" and r["from_m"] <= 49800 and r["to_m"] >= 54200 and r["every_m"] == 40 for r in rows)
