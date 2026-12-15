"""White walls v2 (15 Dec, review-v0.32.0 finding 7): white walls the notes name with words between "white" and
"wall" are drawn white; the Crosby crenellated wall and the Swan's whitewashed rubble, each behind its own switch."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

from scenery import Scenery, WHITE_WALL, WHITE_WALL_ADJ, white_by_adj  # noqa: E402

ON = {"white_walls_v2": {"enabled": True, "not_white": [[630, 654, "R"]]}}


def test_adjectives_between_white_and_wall():
    for n in ("white retaining wall, car on drive above", "white garden wall", "white rendered low wall with planting",
              "low white render wall; spectators on top", "low white garden walls and pavement",
              "white painted low wall, terrace cottages behind", "white block wall and outbuildings"):
        assert WHITE_WALL_ADJ.search(n), n
        assert not WHITE_WALL.search(n), n           # the 0.32.0 test missed every one
    for n in ("white house with low wall", "low stone wall with white gate pillars", "stone gateposts with white caps",
              "white gate and low wall", "low white/stone garden walls", "rubble wall; white house behind",
              "white car on drive, stone wall"):
        assert not WHITE_WALL_ADJ.search(n), n


def test_switch_and_not_white():
    assert white_by_adj(ON, "white garden wall", "R", 6151, 6176)
    assert not white_by_adj({}, "white garden wall", "R", 6151, 6176)                        # off by default in code
    assert not white_by_adj({"white_walls_v2": {"enabled": False}}, "white garden wall", "R", 6151, 6176)
    assert not white_by_adj(ON, "white rendered low wall", "R", 630, 654)                      # frame: grey render
    assert white_by_adj(ON, "white rendered low wall", "L", 630, 654)                          # the other side


def test_config_switches_on_and_rows_read():
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert sc["white_walls_v2"]["enabled"] and sc["swan_wall_rubble"] and sc["crosby_crenel_wall"]
    seen = sc["near_detail"]["walls"]["detail_v2"]["edge_coping"]["seen_only"]["seen"]
    assert [7538, 7570, "R", "crenel", "crosby_crenel_wall"] in seen
    # every row the broadened test turns white is either read white or listed not_white (21 rows, 15 Dec);
    # the 2022 car film's rows (merged 15 Dec) are left out: they only fill cells no better film covers
    n = 0
    for r in csv.DictReader((ROOT / "data/roadside_survey.csv").open(encoding="utf-8")):
        if r["film"] != "video_car2022" and r["kind"] == "edge" and r["value"] in ("stone_wall", "rendered_wall", "garden_wall_low", "bridge_parapet",
                                                  "brick_wall") and WHITE_WALL_ADJ.search(r["notes"]) and \
                not WHITE_WALL.search(r["notes"]):
            n += 1
    assert n == 21


def test_swan_wall_material_switch():
    lm = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))
    items = [it for v in lm.values() if isinstance(v, list) for it in v if isinstance(it, dict)]
    sw = [it for it in items if it.get("name") == "The Swan, white-painted corner wall"]
    assert sw and sw[0]["material"] == "wall_white" and sw[0]["material_switch"] == "swan_wall_rubble"


def test_seen_entry_style_and_switch():
    so = {"seen": [[7538, 7570, "R", "crenel", "crosby_crenel_wall"], [100, 200, "L"]]}
    s = Scenery.__new__(Scenery)
    s.c = {}
    s._edge_at = (7566.0, "R")
    assert s._edge_seen_at(so) and s._edge_seen_at(so, "crenel") and not s._edge_seen_at(so, "tight")
    s._edge_at = (150.0, "L")
    assert s._edge_seen_at(so, "tight") and not s._edge_seen_at(so, "crenel")
    s.c = {"crosby_crenel_wall": False}
    s._edge_at = (7566.0, "R")
    assert not s._edge_seen_at(so)
