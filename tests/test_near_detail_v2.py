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
