import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import crowds  # noqa: E402


def test_atlas_cells_fit_and_do_not_overlap():
    used = np.zeros((crowds.AH, crowds.AW), int)
    for name, (x, y, w, h) in crowds.CELLS.items():
        assert x >= 0 and y >= 0 and x + w <= crowds.AW and y + h <= crowds.AH, name
        used[y:y + h, x:x + w] += 1
    assert used.max() == 1


def test_viewing_spots_are_valid():
    rows = list(csv.DictReader((ROOT / "data/viewing_spots.csv").open()))
    assert len(rows) > 50
    kinds = {"pavement", "bank", "field", "hedge_top", "hillside", "perch", "pub", "seats", "car_park", "campsite"}
    for r in rows:
        assert 0 <= float(r["station_m"]) <= 60800, r["name"]
        assert r["side"] in ("L", "R", "B"), r["name"]
        assert r["kind"] in kinds, r["name"]
        assert 0 <= float(r["density"]) <= 1, r["name"]
        assert r["sources"] and r["evidence"], r["name"]
