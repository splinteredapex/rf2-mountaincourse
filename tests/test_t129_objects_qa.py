"""T-129 (20 Dec 2026, objects lane): the QA of lap 0.40.20's buildings and race-week barriers. Glen Vine's cottages,
the green store at 7,636 L and Sulby's bungalow (data/building_fronts.csv rows behind scenery.qa_buildings_t129); Gorse
Lea's air fence ending where the 2023 onboard shows it, drawn as a printed red cushion, and Kate's green cabin that
neither film shows (config/dressing.yaml race_day.t129). Each default on; off = as lap 0.40.21."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import raceday  # noqa: E402
import texbudget  # noqa: E402

PRINT = "air_fence_print_red"


def _sc():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def _t129():
    return yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))["race_day"]["t129"]


def test_switch_on_and_after_banks_r2():
    sc = _sc()
    keys = list(sc)
    assert sc["qa_buildings_t129"] is True
    assert keys.index("qa_buildings_t129") > keys.index("banks_r2")


def test_building_rows_name_their_outline_and_film():
    rows = [r for r in csv.DictReader((ROOT / "data/building_fronts.csv").open(encoding="utf-8"))
            if r["enabled"] == "qa_buildings_t129"]
    ids = {r["map_id"]: r for r in rows}
    assert {"0d00ad74", "fd71f598", "418fc3a6", "97a61007", "fd2a6568", "70079105"} <= set(ids)
    for r in rows:
        assert r["film"] in ("video_2023", "video_car2022") and float(r["t_s"]) > 0
        assert "SEEN" in r["basis"] and "ESTIMATED" in r["basis"]
    assert ids["0d00ad74"]["action"] == "move" and float(ids["0d00ad74"]["setback_m"]) >= 5.0
    assert all(float(ids[i]["storeys"]) == 1.5 for i in ("0d00ad74", "fd71f598", "418fc3a6", "97a61007"))
    assert ids["fd2a6568"]["wall"] == "cladding_green"
    assert (ids["70079105"]["wall"], ids["70079105"]["roof"], ids["70079105"]["roof_shape"]) == \
        ("render_putty", "tile_brown", "hipped")


def test_rows_appended_not_inserted():
    """Data rows are pinned by line (tools/film_rekey.py): the T-129 rows come after every earlier row (later rounds,
    T-137 on, append after them)."""
    rows = list(csv.DictReader((ROOT / "data/building_fronts.csv").open(encoding="utf-8")))
    tags = [r["enabled"] for r in rows]
    first = tags.index("qa_buildings_t129")
    later = ("qa_buildings_t129", "qa_buildings_t137")
    assert all(t in later for t in tags[first:])


def test_race_day_t129_is_last_in_race_day():
    rd = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))["race_day"]
    keys = list(rd)
    assert keys.index("t129") > keys.index("t117") and all(k in ("t137",) for k in keys[keys.index("t129") + 1:])
    assert rd["t129"]["enabled"] is True


def _row(film, side, value, a, b, kind="barrier"):
    return {"film": film, "side": side, "kind": kind, "value": value, "station_from_m": str(a), "station_to_m": str(b),
            "notes": "", "height": "", "setback": ""}


def test_row_fixes_drop_the_late_2025_fence_and_kates_cabin():
    t = _t129()
    rows = [_row("video_2023", "L", "air_fence", 11458, 11539), _row("video_harrison", "L", "air_fence", 11540, 11594),
            _row("video_2023", "R", "hut", 54680, 54680, kind="marshal"),
            _row("video_2023", "R", "marshals", 54663, 54680, kind="marshal")]
    out, hit = raceday.apply_row_fixes(rows, {"rows": t["rows"]})
    assert hit == 2
    kept = {(r["film"], r["value"], r["station_from_m"]) for r in out}
    assert ("video_2023", "air_fence", "11458") in kept and ("video_2023", "marshals", "54663") in kept
    assert ("video_harrison", "air_fence", "11540") not in kept and ("video_2023", "hut", "54680") not in kept


def test_air_row_keys_the_2023_row():
    surv = list(csv.DictReader((ROOT / "data/raceday_survey.csv").open(encoding="utf-8")))
    ar = _t129()["air_rows"][0]
    assert ar["mat"] == PRINT and 1.0 <= ar["h_m"] <= 1.3
    assert any(r["film"] == "video_2023" and r["value"] == "air_fence" and r["side"] == ar["side"]
               and float(r["station_from_m"]) == ar["from_m"] and float(r["station_to_m"]) == ar["to_m"] for r in surv)


def test_print_material_defined_aged_and_soft():
    m = texbudget.load()
    raw = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    item = raw["texture_budget"]["items"]["air_fence_print_t129"]
    on = texbudget.item_on(item)
    # the print is off until real lettering is drawn (coordinator, 20 Dec): off = no such material, plain air_fence
    assert (PRINT in m["materials"]) == on
    assert (PRINT in m["ageing"]["barriers"]["materials"]) == on
    assert PRINT in item["set"]["ageing.barriers.materials"] and "materials." + PRINT in item["set"]
    # the six plain barriers keep their own UVs
    for k in ("air_fence", "air_fence_blue", "air_fence_white", "board_red", "board_blue", "board_black"):
        assert k in m["ageing"]["barriers"]["materials"]
    surf = yaml.safe_load((ROOT / "config/surfaces.yaml").read_text(encoding="utf-8"))["surfaces"]
    assert PRINT in surf["air_fence"]["materials"]


def test_print_art_is_red_with_white_lettering_that_spells_nothing():
    import textures
    img = textures.air_print_art((0.69, 0.24, 0.18), (1024, 128), (16.0, 1.3))
    assert img.shape == (128, 1024, 3)
    white = (img.min(axis=2) > 0.85)
    share = white.mean()
    assert 0.03 < share < 0.25                       # a row of letters, not a white board
    rows = np.flatnonzero(white.any(axis=1))
    assert rows.min() > 128 * 0.2 and rows.max() < 128 * 0.8   # at mid height, clear of the foot and the top
    red = img[~white]
    assert (red[:, 0] > red[:, 1] + 0.3).all()


def test_milntown_pieces_from_the_films():
    d = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))
    p = d["pieces_t129"]
    assert p["enabled"] is True and list(d)[-1] == "pieces_t129"
    kinds = {(x["kind"], x["side"]) for x in p["pieces"]}
    assert kinds == {("litter_bin", "L"), ("bench", "L")}
    assert all(37130 <= x["at_m"] <= 37180 for x in p["pieces"])
