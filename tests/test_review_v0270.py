"""review-v0.27.0 fixes: the two-colour house wall, the suburb ranges with their own palette, the film-open mask for
far-flank shells, and the frame heights file."""
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import house_types  # noqa: E402
import horizon  # noqa: E402


class _Lay:
    def __init__(self):
        self.faces = []

    def textured(self, kind, look, cx, cy, pts, normal, house=None, corners=True):
        self.faces.append((look, [p[2] for p in pts]))


def _h(split=None):
    lay = _Lay()
    h = house_types.H(lay, lambda x, y, z: (x, y, z), (0.0, 0.0), (0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1, 1, 1), (1, 1, 1), True)
    if split:
        h.split = split
    return h, lay


def test_wall_one_colour_without_split():
    h, lay = _h()
    h.wall("render_navy", [(0, 0, 0), (5, 0, 0), (5, 0, 6), (0, 0, 6)], (0, -1, 0))
    assert [f[0] for f in lay.faces] == ["render_navy"]


def test_wall_split_at_first_floor():
    h, lay = _h(("render_navy", 2.8, "render_white"))
    h.wall("render_navy", [(0, 0, 0), (5, 0, 0), (5, 0, 6), (0, 0, 6)], (0, -1, 0))
    looks = {f[0]: f[1] for f in lay.faces}
    assert set(looks) == {"render_navy", "render_white"}
    assert max(looks["render_white"]) == 2.8 and min(looks["render_navy"]) == 2.8
    # a face wholly below the split takes the ground floor's look; another look is never split
    h.wall("render_navy", [(0, 0, 0.5), (1, 0, 0.5), (1, 0, 2.0), (0, 0, 2.0)], (0, -1, 0))
    h.wall("frame_white", [(0, 0, 0), (1, 0, 0), (1, 0, 6), (0, 0, 6)], (0, -1, 0))
    assert lay.faces[-2][0] == "render_white" and lay.faces[-1][0] == "frame_white"


def test_zone_ranges_with_own_palette():
    c = {"semi_1930s": {"enabled": True, "walls": {"brick_red": 1}, "ranges": [
        [420, 1240], {"from": 1240, "to": 1460, "side": "L", "walls": {"render_cream": 1}, "semis_as": "detached"}]}}
    assert house_types.zone_1930s(c, (600, "R"))["walls"] == {"brick_red": 1}
    z = house_types.zone_1930s(c, (1300, "L"))
    assert z["walls"] == {"render_cream": 1} and z["semis_as"] == "detached"
    assert house_types.zone_1930s(c, (1300, "R")) is None
    assert house_types.zone_1930s(c, (2000, "L")) is None


def test_film_open_mask_spares_woods_and_far_points():
    # a straight road north along x = 0, stations = y; the survey's rows decide each side
    cl = np.c_[np.zeros(601), np.arange(601.0)]
    st = np.arange(601.0)
    f = horizon.film_open_mask(ROOT, cl, st, {"within_m": 160, "window_m": 60})
    m = f(np.array([100.0, 100.0, 400.0]), np.array([300.0, 300.0, 300.0]))
    assert m.shape == (3,) and m.dtype == bool
    assert not m[2]                                   # 400 m off: beyond within_m, never cleared


def test_edge_heights_rows():
    rows = list(csv.DictReader(open(ROOT / "data/edge_heights_film.csv", encoding="utf-8")))
    assert rows and all(r["side"] in ("L", "R", "B") and 0.4 <= float(r["height_m"]) <= 4.0 for r in rows)
    assert all(r["basis"].startswith("seen") and "estimated" in r["basis"] for r in rows)
