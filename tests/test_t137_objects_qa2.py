"""T-137 (20 Dec 2026, objects lane): QA round 2 of lap 0.40.22. Paint colours toned and kept to one house per film
row (scenery.paint_t137), the grey tile roofs grey; Union Mills' blue house, Kirk Michael's white house, Barregarrow
chapel and the Crosby castellated house as the films show them (scenery.qa_buildings_t137); race-week pieces at Ginger
Hall, the Mountain Box, Ballaugh Bridge, Ballacrye, Barregarrow and the Halfway House (config/dressing.yaml
race_day.t137). Each default on; off = as lap 0.40.22."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import raceday  # noqa: E402
import styles  # noqa: E402


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def _rd():
    return yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))["race_day"]


def _with_paint(p):
    was = styles.PAINT_T137[0]
    styles.PAINT_T137[0] = p
    return was


def test_switches_on_and_after_banks_r2():
    s = _course()["scenery"]
    keys = list(s)
    assert s["paint_t137"]["enabled"] is True and s["paint_t137"]["one_per_row"] is True
    assert s["qa_buildings_t137"] is True
    for k in ("paint_t137", "qa_buildings_t137"):
        assert keys.index(k) > keys.index("banks_r2"), k
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    assert text.index("  paint_t137:\n") < text.index("\nsections:")
    assert "false = as lap 0.40.22" in text[text.index("  paint_t137:\n") - 3000:text.index("\nsections:")]


def test_tones_paler_and_under_the_family_max():
    p = _course()["scenery"]["paint_t137"]
    for look, rgb in p["tones"].items():
        fam = styles.LOOK_FAMILY[look]
        assert all(rgb[k] <= styles.FAMILY_RGB[fam][k] + 1e-9 for k in range(3)), look
        if look in styles.PAINT_COLOURS:
            sat_new = (max(rgb) - min(rgb)) / max(rgb)
            old = styles._LOOK_RGB[look]
            assert sat_new < (max(old) - min(old)) / max(old), look      # each colour less saturated than before
    t = p["tones"]["tile_grey"]
    fam = styles.FAMILY_RGB["bld_tile"]
    # on bld_tile's red-brown texture (128, 98, 94) the tint draws a near-neutral grey, green not the strongest channel
    drawn = [t[k] / fam[k] * c for k, c in enumerate((128, 98, 94))]
    assert drawn[1] <= drawn[0] and max(drawn) - min(drawn) < 8


def test_look_rgb_follows_the_switch():
    was = _with_paint(None)
    try:
        assert styles.look_rgb("pastel_blue") == styles._LOOK_RGB["pastel_blue"]
        styles.PAINT_T137[0] = {"tones": {"pastel_blue": [0.76, 0.81, 0.87]}}
        assert styles.look_rgb("pastel_blue") == (0.76, 0.81, 0.87)
        assert styles.look_rgb("render_white") == styles._LOOK_RGB["render_white"]
    finally:
        styles.PAINT_T137[0] = was


def test_paint_keep_leaves_plain_picks_and_cuts_colours():
    table = {"render_white": 4, "render_cream": 3, "pastel_blue": 2, "pastel_pink": 1}
    was = _with_paint(None)
    try:
        assert styles.paint_keep("pastel_blue", table, "k") == "pastel_blue"        # off: as before
        styles.PAINT_T137[0] = {"rule_colour_weight": 0.0}
        for i in range(30):
            assert styles.paint_keep("render_cream", table, i) == "render_cream"   # a plain pick never changes
            assert styles.paint_keep("pastel_pink", table, i) in ("render_white", "render_cream")
        styles.PAINT_T137[0] = {"rule_colour_weight": 1.0}
        assert styles.paint_keep("pastel_pink", table, 3) == "pastel_pink"
        styles.PAINT_T137[0] = {"rule_colour_weight": 0.2}
        kept = sum(styles.paint_keep("pastel_pink", table, i) == "pastel_pink" for i in range(400))
        assert 40 < kept < 130
        assert styles.paint_keep("pastel_pink", table, 7) == styles.paint_keep("pastel_pink", table, 7)  # seeded by key
    finally:
        styles.PAINT_T137[0] = was


def test_paint_units_one_house_per_colour():
    rng = np.random.default_rng(1)
    was = _with_paint(None)
    try:
        assert styles.paint_units(rng, ["pastel_blue", "render_white"], 6) is None              # off
        styles.PAINT_T137[0] = {"rule_colour_weight": 0.2}
        u = styles.paint_units(rng, ["pastel_blue", "render_white", "render_cream"], 6)
        assert u.count("pastel_blue") == 1 and set(u) - {"pastel_blue"} <= {"render_white", "render_cream"}
        u = styles.paint_units(rng, ["pastel_pink"], 5, plural=True)                            # "pink terrace"
        assert u == ["pastel_pink"] * 5
        u = styles.paint_units(rng, ["pastel_pink"], 5, plural=False)                           # "a pink house"
        assert u.count("pastel_pink") == 1 and u.count("render_white") == 4
        assert styles.paint_units(rng, ["render_white", "stone_manx"], 4) is None               # no colour named
    finally:
        styles.PAINT_T137[0] = was


def test_dark_taupe_in_render_family_without_moving_its_max():
    assert styles.LOOK_FAMILY["render_dark_taupe"] == "bld_render"
    rgb = styles._LOOK_RGB["render_dark_taupe"]
    assert rgb[0] > rgb[1] > rgb[2] and max(rgb) < 0.5
    others = [styles._LOOK_RGB[l] for l in styles.FAMILY["bld_render"] if l != "render_dark_taupe"]
    assert styles.FAMILY_RGB["bld_render"] == tuple(max(o[k] for o in others) for k in range(3))


def test_building_rows_appended_with_film_times():
    rows = list(csv.DictReader((ROOT / "data/building_fronts.csv").open(encoding="utf-8")))
    tags = [r["enabled"] for r in rows]
    first = tags.index("qa_buildings_t137")
    assert all(t == "qa_buildings_t137" for t in tags[first:])
    ids = {r["map_id"]: r for r in rows[first:]}
    assert ids["e5ebea46"]["wall"] == "render_blue" and ids["e5ebea46"]["side"] == "R"
    assert ids["49e32c6d"]["wall"] == "render_white" and ids["49e32c6d"]["side"] == "L"
    for r in ids.values():
        assert r["action"] == "keep" and r["film"] == "video_2023" and float(r["t_s"]) > 0
        assert "SEEN" in r["basis"] and "ESTIMATED" in r["basis"]


def test_landmarks_chapel_and_castellated_house():
    lms = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))
    items = [it for v in lms.values() if isinstance(v, list) for it in v if isinstance(it, dict)]
    ch = [it for it in items if it.get("building") == "Barregarrow Chapel"]
    assert sorted(it.get("switch") for it in ch) == ["!qa_buildings_t137", "qa_buildings_t137"]
    new = next(it for it in ch if it["switch"] == "qa_buildings_t137")
    assert new["model"] == "chapel" and new["model_only"] is True
    assert new["model_opts"]["wall"] == "render_white" and new["model_opts"]["head"] >= 0.8
    cr = next(it for it in items if it.get("name") == "Crosby, castellated house (right)")
    assert cr["looks_when"] == {"switch": "qa_buildings_t137", "swap": {"pebbledash_grey": "render_dark_taupe"}}


def test_race_day_t137_block_last_and_complete():
    rd = _rd()
    assert list(rd)[-1] == "t137"
    t = rd["t137"]
    assert t["enabled"] is True
    for k in ("rows", "add", "mouth_closures", "audit_scaffold"):
        assert t[k], k
    for e in t["rows"] + t["add"] + t["mouth_closures"] + t["audit_scaffold"]:
        assert "SEEN" in e["why"], e


def test_t137_rows_match_survey_rows():
    rows = list(csv.DictReader((ROOT / "data/raceday_survey.csv").open(encoding="utf-8")))
    t = _rd()["t137"]
    out, hit = raceday.apply_row_fixes(rows, {"rows": t["rows"], "add": t["add"]})
    assert hit == len(t["rows"]) == 7
    assert len(out) == len(rows) - 1 + len(t["add"])                    # the Ballaspur bale dropped, two added
    gh_r = [r for r in out if r["side"] == "R" and r["film"] == "video_2023" and r["kind"] == "barrier"
            and 32500 <= float(r["station_from_m"]) <= 32600 and r["value"] in ("sheeted_fence", "air_fence")]
    spans = sorted((float(r["station_from_m"]), float(r["station_to_m"]), r["value"]) for r in gh_r)
    assert spans == [(32557.0, 32566.0, "sheeted_fence"), (32566.0, 32629.0, "air_fence")]
    mb = [r for r in out if r["side"] == "L" and r["value"] == "air_fence" and r["film"] == "video_2023"
          and 45700 <= float(r["station_from_m"]) <= 45900]
    assert [(r["station_from_m"], r["station_to_m"]) for r in mb] == [("45807", "45826")]     # the film's 19 m
    assert not any(r["value"] == "straw_bales" and r["station_from_m"] == "12591" for r in out)
    bs = [r for r in out if r["side"] == "R" and r["value"] == "air_fence" and r["station_to_m"] == "12656"]
    assert bs and bs[0]["station_from_m"] == "12588" and "across" in bs[0]["notes"]
    bb2 = [r for r in out if r["side"] == "R" and r["station_from_m"] == "27494" and r["station_to_m"] == "27520"
           and r["kind"] == "barrier"]
    assert bb2 and bb2[0]["value"] == "sheeted_fence" and "blue" in bb2[0]["notes"]
    spots = _rd()["t137"]["bale_spots"][0]
    assert spots["at_m"] == 46160 and len(spots["offsets_m"]) == 4
    gaps = np.diff(sorted(spots["offsets_m"]))
    assert gaps.min() >= 1.5                                             # no two bales touching
    bb = [r for r in out if r.get("placed") == "fix" and r["value"] == "sheeted_fence" and r["side"] == "R"]
    assert bb and float(bb[0]["station_to_m"]) <= 27494


def test_mouth_fixes_carry_t137_when_on():
    raceday._MF.clear()
    try:
        mf = raceday.mouth_fixes()
        if not mf:
            return                                                       # mouth_fixes off: nothing to carry
        whys = [e.get("why", "") for e in mf.get("rows") or []] + [e.get("why", "") for e in mf.get("add") or []]
        assert any("Ginger Hall" in w for w in whys) and any("Ballacrye" in w for w in whys)
    finally:
        raceday._MF.clear()


def test_paint_other_white_or_cream():
    assert _course()["scenery"]["paint_t137"]["others"] == {"render_white": 2, "render_cream": 1}
    was = _with_paint(None)
    try:
        assert styles.paint_other(("row", 1)) is None                                           # off
        styles.PAINT_T137[0] = {"others": {"render_white": 2, "render_cream": 1}}
        got = [styles.paint_other(("row", i)) for i in range(60)]
        assert set(got) == {"render_white", "render_cream"} and got.count("render_white") > got.count("render_cream")
        assert styles.paint_other(("row", 5)) == styles.paint_other(("row", 5))
        styles.PAINT_T137[0] = {"rule_colour_weight": 0.2}
        assert styles.paint_other(("row", 1)) is None                                           # no `others`
    finally:
        styles.PAINT_T137[0] = was


def test_gates_t137_ballahutchin():
    s = _course()["scenery"]
    keys = list(s)
    g = s["gates_t137"]
    assert g["enabled"] is True and keys.index("gates_t137") > keys.index("banks_r2")
    (at, side, w), = g["at"]
    assert side == "L" and abs(at - 4854) <= 1 and w <= 10
    rows = list(csv.DictReader((ROOT / "data/roadside_survey.csv").open(encoding="utf-8")))
    hit = [r for r in rows if r["kind"] == "opening" and r["value"] == "field_gate" and r["side"] == side
           and abs((float(r["station_from_m"]) + float(r["station_to_m"])) / 2 - at) <= w]
    assert hit, "the survey's field gate row the switch names"
