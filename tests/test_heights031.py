"""0.31 height and verge items (review-v0.29.0 findings 4, 5, 7, 8): rough verges from the survey, junction fixes, the
Brandish two-way sign row, the film-height rows."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import rough_verges  # noqa: E402


def _row(a, b, side, value, note, conf="high", film="video_2023", t="1.0"):
    return {"kind": "edge", "station_from_m": str(a), "station_to_m": str(b), "side": side, "value": value,
            "notes": note, "confidence": conf, "film": film, "t_from_s": t}


def test_rough_rows_are_joined_and_filtered():
    rows = [_row(100, 200, "L", "sod_bank", "dry grass bank"),
            _row(220, 300, "L", "open_grass", "long grass verge falling to fields"),        # joined (20 m gap)
            _row(400, 500, "L", "stone_wall", "dry grass verge behind the wall"),           # a wall: not a grass edge
            _row(600, 700, "R", "sod_bank", "long white rendered wall"),                    # no rough grass
            _row(800, 900, "R", "sod_bank", "roughcast wall over a grass bank"),            # roughcast
            _row(1000, 1100, "R", "hedge_bank", "tall overgrown hedge bank with bracken"),
            _row(1200, 1300, "R", "sod_bank", "dry grass bank", conf="low"),                # low confidence
            _row(1400, 1500, "R", "sod_bank", "dry grass bank", film="video_harrison"),     # 2023 only
            _row(41500, 41600, "R", "sod_bank", "dry grass bank")]                          # the Mountain: skipped
    got = rough_verges.stretches(rows, {"skip_m": [[40900, 55400]], "join_m": 30})
    assert [(a, b, s) for a, b, s, _ in got] == [(100.0, 300.0, "L"), (1000.0, 1100.0, "R")]


def test_expand_adds_strips_and_patches_and_hand_entries_win(tmp_path):
    (tmp_path / "data").mkdir()
    with open(tmp_path / "data/roadside_survey.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(_row(0, 1, "L", "x", "y").keys()))
        w.writeheader()
        w.writerow(_row(100, 400, "L", "sod_bank", "dry grass bank"))
    cfg = {"scenery": {"rough_verges_survey": {"enabled": True},
                       "verge_strips": {"strips": [{"from": 300, "to": 500, "side": "L", "rough": True}]},
                       "moor_cover": {"patches": []}}}
    added = rough_verges.expand(cfg, tmp_path)
    assert [(a, b, s) for a, b, s, _ in added] == [(100, 300, "L")]
    st = cfg["scenery"]["verge_strips"]["strips"][-1]
    assert st["rough"] and st["material"] == "moor_verge" and (st["from"], st["to"]) == (100, 300)
    pa = cfg["scenery"]["moor_cover"]["patches"][-1]
    assert pa["bank_moor"] and (pa["from_m"], pa["to_m"], pa["side"]) == (100, 300, "L")
    # off: the hand list only
    cfg2 = {"scenery": {"rough_verges_survey": {"enabled": False}}}
    assert rough_verges.expand(cfg2, tmp_path) == [] and "verge_strips" not in cfg2["scenery"]


def test_config_switches_present():
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert sc["film_edge_taper"]["enabled"] and sc["hedge_bank_note_total"] and sc["junction_fixes"]["enabled"]
    assert sc["rough_verges_survey"]["enabled"]
    park = [e for e in sc["junction_fixes"]["entries"] if e["at_m"] == 224]
    assert park and park[0]["drop"] and park[0]["side"] == "R"


def test_handleys_starts_at_19090_and_old_rows_kept_off():
    # fix32 (15 Dec): the wall starts at about 19,090 (2023 398.7-398.92 s), not 19,100; the older rows stay, off
    rows = list(csv.DictReader(open(ROOT / "data/edge_heights_film.csv", encoding="utf-8")))
    h = [r for r in rows if r["to_m"] == "19160"]
    # 15 Dec (review-v0.33.0 finding 5): the 19,090 row is drawn while scenery.handleys_steps is off; with it on, the
    # 19,100 tall-wall row (and the 19,090-19,100 garden wall, the stepped path between) replace it
    assert {(r["from_m"], r["enabled"], r["switch"]) for r in h} == {
        ("19080", "false", ""), ("19100", "false", ""), ("19090", "true", "!handleys_steps"), ("19100", "true", "handleys_steps")}


def test_brandish_two_way_sign_row():
    rows = list(csv.DictReader(open(ROOT / "data/sign_audit.csv", encoding="utf-8")))
    r = [r for r in rows if r["station_m"] == "56520" and r["side"] == "L"]
    assert len(r) == 1 and r[0]["text"] == "two_way" and r[0]["board"] == "yellow" and r[0]["seen"] == "SEEN"
