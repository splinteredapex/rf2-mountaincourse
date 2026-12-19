"""T-105 (19 Dec 2026): race-week circuit dressing where the films confirm it. Chris: "add barriers, marshall huts, tyre
walls, and bales ... wherever we're confident they exist"; crowds, campsites and cars stay off, and (card, 19 Dec)
marshal figures, flags on poles and bunting too. The fixed kinds have their own switches; nothing peopled comes back."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import street_furniture as sf  # noqa: E402

DRESS = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))
CROWDS = yaml.safe_load((ROOT / "config/crowds.yaml").read_text(encoding="utf-8"))
RD = DRESS["race_day"]


def test_people_vehicles_tents_stay_off():
    assert RD["life"] is False                  # people, tents, toilets, vans, campsites and the rule kinds
    assert CROWDS["enabled"] is False           # every person, marshal figure, flag, bunting, car and sheep


def test_fixed_kinds_have_their_own_switches_on():
    fx = RD["fixed"]
    assert set(fx) == {"marshal_posts", "marshal_huts", "scaffold_platforms", "tv_towers"}
    assert all(v is True for v in fx.values())
    for k in ("tyre_stack", "scaffold_platform", "post_colour", "hut_from_notes", "bale", "air_fence", "pole_pad", "island_bales"):
        assert RD["models"][k] is True
    for k in ("bale_groups", "scaffold", "huts", "post_boards", "flag_panels"):
        assert RD["audit"][k] is True
    assert RD["mouth_fixes"]["t105"] is True


def test_rule_kinds_are_not_unlocked_by_the_fixed_switches():
    """The rule-placed kinds (no film row: ESTIMATED) stay with life: the fixed switches must not draw them."""
    import dressing
    src = (ROOT / "pipeline/dressing.py").read_text(encoding="utf-8")
    assert 'if c.get("marshal_posts_at_corners", True) and life_on:' in src
    assert 'for name in (c.get("tv_towers", []) if life_on else []):' in src
    assert 'for name in (c.get("enclosures", []) if life_on else []):' in src
    assert hasattr(dressing.Dressing, "fixed_switches")


class _Lay:
    """Counts faces by (kind, look)."""

    def __init__(self):
        self.n = {}

    def look(self, kind, look, e, n, pts, normal=None, corners=True):
        self.n[(kind, look)] = self.n.get((kind, look), 0) + 1

    def textured(self, kind, look, e, n, pts, normal=None, corners=True, house=(1.0, 1.0, 1.0)):
        self.look(kind, look, e, n, pts)

    def mesh(self, kind, mat, e, n):
        lay = self

        class M:
            def face(self, pts, normal=None, uv=None, tint=None, vn=None):
                lay.n[(kind, mat)] = lay.n.get((kind, mat), 0) + 1
        return M()


def P(x, y, z):
    return (x, y, z)


T, F = np.array([1.0, 0.0]), np.array([0.0, 1.0])


def test_new_models_are_solid_racday_and_not_primitive():
    for fn in (lambda l_: sf.tyre_stack_real(l_, 0, 0, 0, P, n=4),
               lambda l_: sf.scaffold_platform(l_, 0, 0, 0, T, F, P, board="sign_red"),
               lambda l_: sf.site_cabin(l_, 0, 0, 0, T, F, P)):
        lay = _Lay()
        fn(lay)
        kinds = {k for k, _ in lay.n}
        assert kinds == {"RaceDay"}                       # solid: collision.py and rf2_files.py SOLID
        assert sum(lay.n.values()) > 40                   # more than a box


def test_tyre_stack_is_stacked_tyres():
    lay = _Lay()
    sf.tyre_stack_real(lay, 0, 0, 0, P, n=4, strap=False)
    # 12 sides x 3 bands a tyre, 4 tyres, and the top's sidewall and bead hole
    assert lay.n[("RaceDay", "trim_black")] == 4 * 36 + 24


def test_post_board_colour_from_notes():
    assert sf.post_board_look("3 marshals, red board with yellow lettering") == ("sign_red", "banner_yellow")
    assert sf.post_board_look("orange board, trailer") == ("sign_red", "score_white")
    assert sf.post_board_look("yellow-black board at junction") == ("banner_yellow", "trim_black")
    assert sf.post_board_look("red-and-white board at bend")[0] == "frame_white"


def test_audit_file_is_the_source_with_seen_on_every_row():
    import csv
    rows = list(csv.DictReader((ROOT / RD["audit"]["file"]).open(encoding="utf-8")))
    assert len(rows) > 400
    assert all(r["film"] in ("video_2023", "video_harrison") and r["t_s"] for r in rows)
    peopled = {"people", "spectators", "marshals", "cars", "van", "tent", "gazebo", "portaloo", "campsite", "flag", "bunting"}
    assert not any(r["kind"] in peopled for r in rows)


# ---- slice 2 (19 Dec): matte bales, slumped sacks, water-filled blocks, lettering, film rows first, the 2025 Mountain drive

def test_slice2_switches_on():
    for k in ("island_sacks", "bale_rows", "water_blocks", "lettering", "ring_boards_ground"):
        assert RD["models"][k] is True
    assert RD["survey_barriers"]["film_row_first"] is True
    assert RD["mouth_fixes"]["t105_2"] is True
    assert RD["audit"]["mountain2025"]["enabled"] is True


def test_water_blocks_segmented_and_alternating():
    lay = _Lay()
    d = np.array([[0.0, 0.0], [12.0, 0.0]])
    n = sf.water_block_run(lay, d, np.zeros(2), P, look="board_red|bale_white")
    assert n == 10                                         # 1.2 m blocks
    assert lay.n[("RaceDay", "board_red")] == lay.n[("RaceDay", "bale_white")] > 0
    assert lay.n[("RaceDay", "trim_black")] == n           # a filler cap on each


def test_bale_sack_is_a_soft_lump():
    lay = _Lay()
    sf.bale_sack(lay, 0.0, 0.0, 0.0, T, P)
    assert {k for k, _ in lay.n} == {"RaceDay"}
    assert sum(lay.n.values()) == 10 * 7                   # 10 round, 7 up (the crown as triangles)


def test_mouth_fix_can_change_a_rows_kind():
    import raceday
    rows = [{"film": "video_2023", "side": "R", "value": "air_fence", "kind": "barrier", "station_from_m": "49596",
             "station_to_m": "49661"}]
    out, hit = raceday.apply_row_fixes(rows, {"rows": [{"film": "video_2023", "side": "R", "value": "air_fence",
                                                         "from_m": 49596, "to_m": 49661, "to_to_m": 49625,
                                                         "to_value": "water_blocks"}]})
    assert hit == 1 and out[0]["value"] == "water_blocks" and out[0]["station_to_m"] == "49625"
    assert "water_blocks" in raceday.BARRIER


def test_gooseneck_is_bales_on_end_not_tyres():
    row = next(r for r in RD["round_bales"] if r["at_m"] == 40950)
    assert RD["models"]["bale_rows"] is True             # the film block speaks over slice 1's `tyres` keys
    assert row["film"]["upright"] is True and row["film"]["count"] == 6
    drops = [e for e in RD["mouth_fixes"]["rows"] if e.get("value") == "tyre_stack" and e.get("from_m") == 40986]
    assert drops and drops[0]["drop"] is True


def test_bale_material_is_matte():
    mats = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    txt = (ROOT / "config/materials.yaml").read_text(encoding="utf-8")
    assert "bale_wrap_gloss: {shader: bump, detail: wrap_smooth, colour: [28, 29, 30], reflect: 0.02, spec: [0.16, 8]}" in txt
    assert "bale_wrap_gloss: {roughness: [0.55, 0.70]}" in txt
    assert mats is not None
