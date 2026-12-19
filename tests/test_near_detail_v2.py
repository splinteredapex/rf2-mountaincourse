"""Near detail pass (15 Dec): house extras and wall detail v2 switches."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))

import house_detail  # noqa: E402
from scenery import WALL_V2, wall_v2  # noqa: E402


def test_extras_config_merges_parts_and_switches_off():
    c = house_detail.config({"bins": {"share": 0.5}})
    assert c["enabled"] and c["bins"]["share"] == 0.5 and c["bins"]["room_m"] == 2.5
    assert c["cars"]["share"] == house_detail.DEFAULTS["cars"]["share"]
    assert house_detail.config(False) == {"enabled": False}
    assert house_detail.config(None)["porch_glazed"]["enabled"]


def test_wall_v2_defaults_on_and_off():
    v = wall_v2({})
    assert v["enabled"] and v["edge_coping"]["enabled"] and v["village"]["copings"] == WALL_V2["village"]["copings"]
    v = wall_v2({"near_detail": {"walls": {"detail_v2": {"moss": {"enabled": False}}}}})
    assert not v["moss"]["enabled"] and v["moss"]["foot_tint"] == WALL_V2["moss"]["foot_tint"]
    assert not wall_v2({"near_detail": {"walls": {"detail_v2": False}}})["enabled"]


class _H:
    """A minimal drawing frame recording what the extras draw."""

    def __init__(self):
        self.o, self.t, self.inw = np.zeros(2), np.array([1.0, 0.0]), np.array([0.0, 1.0])
        self.near, self.stats, self.room, self.faces = True, {}, 8.0, []
        self.xc = house_detail.config({k: {"share": 1.0} for k in ("porch_glazed", "aerial", "dish", "nameplate", "bins",
                                                                   "planters", "cars")} | {"cars": {"enabled": False}})
        self.gz = lambda x, d: 0.0

    def flat(self, look, pts, normal, kind="HouseTrim"):
        self.faces.append((look, pts))

    def box(self, look, *a, **k):
        self.faces.append((look, a))

    def glass(self, *a, **k):
        self.faces.append(("glass", a))

    door = glass

    def roof(self, look, pts, normal):
        self.faces.append((look, pts))


def test_extras_draw_every_part_at_share_one_and_nothing_when_off():
    h = _H()
    looks = dict(wall="render_white", door="door_black", trim="frame_white")
    house_detail.extras(h, "detached", 0.0, 9.0, 8.0, 0.3, -0.5, 5.9, 8.5, 4.5, looks, {}, [], [(0.4, 9.6)])
    for part in ("porch_glazed", "aerial", "dish", "bins", "planters"):
        assert h.stats.get(part, 0) >= 1, part
    assert "cars" not in h.stats
    h2 = _H()
    h2.xc = house_detail.config(False)
    house_detail.extras(h2, "detached", 0.0, 9.0, 8.0, 0.3, -0.5, 5.9, 8.5, 4.5, looks, {}, [], [])
    assert not h2.faces and not h2.stats


def test_edge_coping_seen_only_switch():
    """review-v0.32.0 finding 3: stones on edge only where a note names them; the note regex no longer reads "apron
    edge" as "on edge"; seen_only false = as 0.32.0."""
    from scenery import EDGE_NOTE, edge_seen_only
    v = wall_v2({})
    so = edge_seen_only(v)
    assert so is not None and so["thick_m"][1] <= 0.08 and so["village_copings"]["wall_white"] == "flat"
    assert edge_seen_only(wall_v2({"near_detail": {"walls": {"detail_v2": {"edge_coping": {"seen_only": False}}}}})) is None
    assert edge_seen_only(wall_v2({"near_detail": {"walls": {"detail_v2": {"edge_coping": {"enabled": False}}}}})) is None
    assert not EDGE_NOTE.search("stone wall bay ~0.8 m at the apron edge, then paved drive")
    assert EDGE_NOTE.search("stone wall with crenellated coping and pillar") and EDGE_NOTE.search("stones on edge")
    assert not EDGE_NOTE.search("stone garden wall of the castellated house")
    import yaml
    cfg = yaml.safe_load((Path(__file__).resolve().parents[1] / "config/course.yaml").read_text())["scenery"]
    assert edge_seen_only(wall_v2(cfg)) is not None


def test_coping_choice_seen_only_never_by_rule():
    import scenery
    sc = scenery.Scenery.__new__(scenery.Scenery)
    sc.c = {"near_detail": {"walls": {"coping_share": {"rough": 1.0}}}}
    picks = set()
    for i in range(40):
        sc._edge_note = None
        sc._edge_at = (100.0, "L")
        picks.add(sc._coping((float(i), 0.0)))
    assert picks == {"rough"}
    sc._edge_note = "rubble wall with stones on edge"
    assert sc._coping((1.0, 2.0)) == "edge"
    sc._edge_note = None
    sc.c["near_detail"]["walls"]["detail_v2"] = {"edge_coping": {"seen_only": {"seen": [[90, 110, "L"]]}}}
    assert sc._coping((1.0, 2.0)) == "edge"
    sc.c["near_detail"]["walls"]["detail_v2"] = {"edge_coping": {"seen_only": False}}
    picks = {sc._coping((float(i), 0.0)) for i in range(40)}
    assert "edge" in picks and "rough" in picks          # 0.32.0: share_of_rough 0.6 of the rough tops on edge
