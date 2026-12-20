"""T-123 (20 Dec 2026): buildings round 3. A film row styles the outline it describes, not a neighbour
(pipeline/film_buildings.py t123_reject), the QA's houses behind the Old Courthouse, and tile_red drawn as the films'
dull red-brown. Each behind its own switch, default on; off = as lap 0.40.20."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import film_buildings as fb  # noqa: E402
import styles  # noqa: E402

KEYS = ["film_match_t123", "qa_buildings_t123", "hand_typed_t123", "tile_red_t123"]


def _sc():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def _row(value, notes, setback=""):
    return {"value": value, "notes": notes, "setback": setback}


def test_switches_on_and_after_banks_r2():
    sc = _sc()
    keys = list(sc)
    for k in KEYS:
        assert k in sc and keys.index(k) > keys.index("banks_r2")
    assert sc["film_match_t123"]["enabled"] is True
    assert sc["qa_buildings_t123"] is True
    assert sc["tile_red_t123"]["enabled"] is True


def test_subject_is_what_the_row_is_about():
    assert fb.row_subject("car2022 stretch 4; Keppel stone shelter: pyramid roof, glazed; blue portaloo beside") \
        .strip().startswith("Keppel stone shelter")
    assert "portaloo" not in fb.row_subject("stone shelter with slate pyramid roof and verandah; portable toilet")


def test_portaloo_row_styles_no_steel_store():
    r = _row("other", "blue portable marshal cabin, behind low concrete wall", "3-5")
    cfg = {"portable_max_m2": 12.0, "kerb_reach_m": 14.0}
    assert fb.t123_reject(r, 7.0, 19.0, cfg=cfg) == "portable"      # 42,039 R a8a89c76, the green steel store
    assert fb.t123_reject(r, 7.0, 6.0, cfg=cfg) == ""                # an outline the size of a cabin
    shelter = _row("other", "car2022 stretch 4; Keppel Gate hut: grey timber, hipped roof; blue portaloo", "2")
    assert fb.t123_reject(shelter, 1.0, 20.0, cfg=cfg) == ""


def test_kerb_row_styles_no_house_far_back():
    r = _row("public_building", "car2022 stretch 2; castellated grey stone Old Courthouse hard at the footway (anchor 22989)", "0")
    cfg = {"portable_max_m2": 12.0, "kerb_reach_m": 14.0}
    assert fb.t123_reject(r, 15.1, 97.0, cfg=cfg) == "kerb"        # e6ed0571
    assert fb.t123_reject(r, 21.4, 40.0, cfg=cfg) == "kerb"        # 651d7a4c
    assert fb.t123_reject(r, 0.2, 174.0, cfg=cfg) == ""            # the Courthouse itself
    # a home at the kerb keeps its own rule (front_reach_m, with the far-house fallback); a farm row names several
    assert fb.t123_reject(_row("terrace", "white terrace at the pavement", "0"), 20.0, 200.0, cfg=cfg) == ""
    assert fb.t123_reject(_row("farm", "stone farm buildings and barn", "1"), 17.0, 600.0, cfg=cfg) == ""


def test_one_outline_unless_several():
    assert fb.t123_one(_row("other", "white gabled distillery building with KELLA DISTILLERS on end wall"))
    assert fb.t123_one(_row("public_building", "castellated grey stone Old Courthouse"))
    assert not fb.t123_one(_row("other", "stone farm buildings"))
    assert not fb.t123_one(_row("house_detached", "white house"))


def test_qa_rows_appended_with_their_switch():
    rows = list(csv.DictReader((ROOT / "data/building_fronts.csv").open(encoding="utf-8")))
    mine = [r for r in rows if r["enabled"] == "qa_buildings_t123"]
    assert {r["map_id"] for r in mine} == {"651d7a4c", "e6ed0571"}
    assert all(r["wall"] == "render_white" and r["roof"] == "slate_grey" for r in mine)
    i = rows.index(mine[0])                                           # appended, not inserted (T-129 and T-137 rows follow)
    assert rows[i:i + len(mine)] == mine and all(r["enabled"] in ("qa_buildings_t129", "qa_buildings_t137")
                                                 for r in rows[i + len(mine):])
    assert set(_sc()["hand_typed_t123"]) == {"651d7a4c", "e6ed0571"}


def test_tile_red_brown_keeps_the_family_and_reads_as_the_films():
    r, g, b = styles.FAMILY_ONLY["tile_red_brown"]
    fam = styles.FAMILY_RGB["bld_tile"]
    assert r <= fam[0] and g <= fam[1] and b <= fam[2]
    assert 0.62 <= g / r <= 0.74 and 0.55 <= b / r <= 0.68          # films: G/R 0.67-0.70, B/R 0.65
    old = styles.TILE_RED_AS[0]
    try:
        styles.TILE_RED_AS[0] = None
        off = styles.family_of("tile_red")
        styles.TILE_RED_AS[0] = "tile_red_brown"
        on = styles.family_of("tile_red")
        assert on[0] == off[0] == "bld_tile" and on[1] != off[1]
    finally:
        styles.TILE_RED_AS[0] = old
