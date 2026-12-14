"""staging-0.29 open items (review-v0.27.0 findings 5, 6, 10): garden flowers are not paint, the Bungalow's mapped grass
as moor turf only over the map's lawn, a bank note's height measured on the bank under its hedge, Snugborough's
town houses as hand rows with a house type."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import film_buildings  # noqa: E402
import landmarks  # noqa: E402
import scenery  # noqa: E402

PINK = "grey slate bungalow below road level, pink flowers"


def test_flowers_are_not_paint_film_buildings():
    try:
        film_buildings.SKIP_PLANTS[0] = True
        assert "pastel_pink" not in film_buildings.read_notes("bungalow", PINK)[0]
        assert film_buildings.read_notes("house_detached", "white house with pink flowers")[0] == ["render_white"]
        film_buildings.SKIP_PLANTS[0] = False
        assert film_buildings.read_notes("bungalow", PINK)[0] == ["pastel_pink"]          # the switch off: as 0.27.0
    finally:
        film_buildings.SKIP_PLANTS[0] = True


def test_flowers_are_not_paint_scenery():
    try:
        scenery.FILM_SKIP_PLANTS[0] = True
        assert scenery.film_building_style("bungalow", PINK).get("wall") != "pastel_pink"
        assert scenery.film_building_style("house_detached", "pink house, white flowers")["wall"] == "pastel_pink"
    finally:
        scenery.FILM_SKIP_PLANTS[0] = True


def test_ground_only_over_lawn():
    class Sc:
        ground = [("field", box(0, 0, 10, 10)), ("lawn", box(2, 2, 8, 8)), ("carpark", box(4, 4, 6, 6))]
    g = landmarks._ground_now(Sc, ["lawn"])
    assert abs(g.area - (36 - 4)) < 1e-6                 # the lawn, less the car park laid over it
    assert landmarks._ground_now(Sc, ["water"]).is_empty


def test_bungalow_entry_and_switch():
    items = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
    it = next(i for i in items if i.get("name") == "Bungalow, mapped grass as moor turf")
    assert it["type"] == "ground" and it["only_over"] == ["lawn"] and it["material"] == "moor_verge"
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert sc[it["switch"]] is True and sc["film_colour_skip_plants"] is True


def test_bank_note_measured_under_its_hedge():
    import film_check
    assert film_check.BANK_THEN_HEDGE.search("grass bank about 1 m, gorse, foxglove, hedge on top")
    assert not film_check.BANK_THEN_HEDGE.search("grass bank about 1 m with wire fence posts on top")
    # a 1 m bank under a 1.5 m hedge: the bank group counts both, bank_body the bank alone
    n = 40
    o = np.r_[np.linspace(0.0, 1.5, n), np.linspace(0.5, 1.0, n)]
    z = np.r_[np.linspace(-0.2, 1.0, n), np.linspace(1.0, 2.5, n)]
    g = np.array(["bank"] * n + ["hedge"] * n)
    res = film_check.cell_heights(g, o, z)
    assert res["bank"][0] > 2.0 and abs(res["bank_body"][0] - 1.0) < 0.25


def test_snugborough_hand_rows():
    rows = [r for r in csv.DictReader(open(ROOT / "data/building_fronts.csv", encoding="utf-8"))
            if r["side"] == "R" and 3770 <= float(r["station_from_m"]) <= 3810]
    adds = [r for r in rows if r["action"] == "add"]
    assert len(adds) == 4 and all(r["type"] == "detached" and r["storeys"] == "3" and r["wall_ground"] for r in adds)
    assert any(r["action"] == "remove" and r["map_id"] == "309c8ca1" for r in rows)
    # a house as deep as it is wide draws its gable to the road (house_types: across when width < 0.72 depth)
    assert all(float(r["station_to_m"]) - float(r["station_from_m"]) < 0.72 * float(r["depth_m"]) for r in adds)
