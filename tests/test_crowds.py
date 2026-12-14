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


def test_film_heads_from_the_survey_notes():
    import raceday
    # counts summed, ranges at their middle, over the row (at least a 20 m frame); stations and vehicles are not people
    assert abs(raceday.heads_per10("1 standing, 5-6 sitting or lying on grass bank, 3 standing in hedge gap", 56) - 1.70) < 0.01
    assert abs(raceday.heads_per10("about 10 seated on grass bank", 29) - 3.45) < 0.01
    assert raceday.heads_per10("about 12 per 20 m", 100) == 6.0
    assert raceday.heads_per10("scattered 2-4 seated on grass bank every 20-40 m, 1-2 standing", 128) == 1.5
    assert raceday.heads_per10("2 seated, 2 motorbikes parked on verge", 19) == 1.0
    assert raceday.heads_per10("1-3 per frame behind low wall", 39) == 1.0
    assert raceday.heads_per10("", 50) is None
    assert raceday.heads_per10("standing, beside marshal", 22) is None


def test_crowds_config_has_the_film_fit_switches():
    import yaml
    c = yaml.safe_load((ROOT / "config/crowds.yaml").read_text())
    sp = c["edges"]["support"]
    for k in ("verge_seated", "staging", "bank_form"):
        assert "enabled" in sp[k], k
    assert sp["staging"]["max_run_m"] <= 15.0
    assert set(sp["staging"]["places"]) <= {"wall", "garden", "pavement", "grandstand"}
    cap = c["film"]["cap"]
    assert "enabled" in cap and cap["max_ratio"] <= 1.5


def test_thin_film_stretches_switches():
    # review-v0.26.0 finding 1 / plan 5, review-v0.25.0 delta 5: top-up of thin film stretches, seated rows at Braddan
    import yaml
    c = yaml.safe_load((ROOT / "config/crowds.yaml").read_text())
    tu = c["film"]["cap"]["top_up"]
    assert "enabled" in tu and 0.7 <= tu["min_ratio"] <= tu["target_ratio"] <= c["film"]["cap"]["max_ratio"]
    se = c["film"]["busy"]["seated"]
    assert "enabled" in se
    for r in se["rows"]:
        assert float(r["from_m"]) < float(r["to_m"]) and r["side"] in ("L", "R", "B")


def test_house_only_boards_use_house_brands():
    import adverts
    house = {a["slot"] for a in adverts.slots() if a["house"] == "1"}
    if not house:
        return
    for st in range(2700, 2900, 7):
        m = adverts.ad_slot(float(st), "banner", house_only=True)
        assert m is None or m in house, (st, m)
    # the Braddan boards (config/dressing.yaml extra) carry the house brands only
    import yaml
    d = yaml.safe_load((ROOT / "config/dressing.yaml").read_text())
    ex = [e for e in d["race_day"]["survey_barriers"]["extra"] if float(e["from_m"]) == 2786 and e["side"] == "L"]
    assert ex and ex[0].get("brands") == "house"
