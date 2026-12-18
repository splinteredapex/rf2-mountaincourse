"""T-052 (Mountain views, round 2), 18 Dec 2026: the far clip plane (track.yaml far_view), the landmarks in the far
view (pipeline/farmarks.py: masts, the Snaefell Mountain Railway beyond the near tramway), the far land's haze reckoned
from the Mountain (farland.mountain_distance) and the render's depth grid."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import farland  # noqa: E402
import farmarks  # noqa: E402
import rf2_files  # noqa: E402
import styles  # noqa: E402

COURSE = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
TRACK = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))


class Out:
    """Stand-in for horizon.Out: records what is added."""

    def __init__(self):
        self.objects = []

    def add(self, name, material, v, uv, faces, colours=None, shift=True):
        self.objects.append((name, material, np.asarray(v), np.asarray(uv), np.asarray(faces), shift))


def flat(z=100.0):
    return lambda e, n: np.full(np.shape(np.asarray(e, float)), z)


def test_switches_on_by_default():
    assert TRACK["far_view"]["enabled"] is True
    fm = COURSE["horizon"]["far_marks"]
    assert fm["masts"]["enabled"] is True and fm["mountain_railway"]["enabled"] is True
    assert COURSE["horizon"]["far_land"]["mountain_haze"]["enabled"] is True
    for k in ("FarMasts", "FarRail", "FarPoles"):
        assert k in TRACK["performance"]["draw_m"]


def test_far_view_clip_and_horizon_draw():
    assert rf2_files.far_view({}) == (13000.0, None)                       # off: as 0.37.0
    assert rf2_files.far_view({"far_view": {"enabled": False, "clip_m": 40000}}) == (13000.0, None)
    clip, hz = rf2_files.far_view(TRACK)
    assert clip >= 30000 and hz > clip                                        # the island drawn out to the clip plane
    head = rf2_files.SCN_HEADER.format(title="t", venue="v", layout="l", lighting="", cx=0.0, cy=0.0, cz=0.0, far_clip=clip)
    assert f"ClipPlanes=(0.50, {clip:.2f})" in head and "ClipPlanes=(0.50, 500.00)" in head   # the mirror keeps 500 m


def test_far_marks_csv_rows_have_sources():
    rows = list(csv.DictReader(open(ROOT / "data/far_marks.csv", encoding="utf-8")))
    assert len(rows) >= 3
    for r in rows:
        assert float(r["height_m"]) > 5 and r["source"] and ("SEEN" in r["seen"] or "ESTIMATED" in r["seen"])
        assert 213000 < float(r["east"]) < 252000 and 463000 < float(r["north"]) < 506000     # on the island
    assert any("Snaefell" in r["name"] and "SEEN" in r["seen"] for r in rows)


def test_masts_stand_on_the_ground_to_their_height():
    out = Out()
    rows = [{"name": "a", "kind": "lattice", "east": 1000.0, "north": 2000.0, "height_m": 40.0, "base_w_m": 4.0},
            {"name": "b", "kind": "guyed", "east": 9000.0, "north": 2000.0, "height_m": 60.0, "base_w_m": 1.0}]
    st = farmarks.masts(out, farmarks.settings(None)["masts"], flat(300.0), (0.0, 0.0, 250.0), rows)
    assert st["far_masts"] == 2 and st["far_mast_objects"] == 2               # two 6 km tiles
    for name, mat, v, uv, f, shift in out.objects:
        assert name.startswith("FarMasts_") and mat == "bld_wall" and not shift
        assert v[:, 2].min() < 50.5 and v[:, 2].max() > 89                  # 300 - 250 = 50 m local ground, up to the top
        assert f.max() < len(v) and len(f) <= 30                              # a few dozen triangles a mast
        # atlas cells, flat colour: every UV at a cell centre of the steel looks
        cells = {styles.cell_uv(k, False, 1)[0] for k in ("steel_grey", "steel_white")}
        assert {tuple(u) for u in uv} <= cells


def test_masts_off_draws_nothing():
    out = Out()
    st = farmarks.build(out, {"masts": {"enabled": False}, "mountain_railway": {"enabled": False}, "coasts": {"enabled": False}}, flat(), (0, 0, 0),
                        ROOT, None)
    assert st == {} and out.objects == []


def test_mountain_railway_beyond_the_near_tramway():
    """The bed only further than near_m from the course, poles only beyond poles.from_m, on the mapped line."""
    import shapely
    out = Out()
    smr = [(r, g) for r, g in __import__("scenery").load(ROOT / "data/raw/iom_segments.parquet",
                                                           shapely.box(236000, 483000, 244000, 490000),
                                                           lambda r: r.get("class") == "light_rail")]
    if not smr:                               # data/raw is not in git: nothing to check without it
        return
    # a stand-in course: the Mountain road near the Bungalow, as a straight line through it
    course = shapely.LineString([(239500, 486000), (240500, 489500)])
    st = farmarks.mountain_railway(out, farmarks.settings(None)["mountain_railway"], flat(350.0), (0.0, 0.0, 0.0), ROOT, course)
    assert st["far_rail_m"] > 1000 and st["far_rail_poles"] > 20
    for name, mat, v, uv, f, shift in out.objects:
        pts = shapely.points(v[:, :2])
        if name.startswith("FarRail_"):
            assert shapely.distance(pts, course).min() > 400 - 5
        elif name.startswith("FarPoles_"):
            assert shapely.distance(pts, course).min() > 90 - 5
        else:
            raise AssertionError(name)


def test_mountain_haze_distance():
    """Land far from the Mountain but near the lowland course is reckoned from k x its distance from the Mountain."""
    st = np.array([0.0, 50000.0, 52000.0])          # only the middle and last points are on the Mountain stretch
    xy = np.array([[0.0, 0.0], [10000.0, 0.0], [20000.0, 0.0]])
    dense = np.array([[x, 0.0] for x in np.linspace(0, 20000, 201)])
    ds = np.interp(dense[:, 0], xy[:, 0], st)
    c = {"mountain_haze": {"enabled": True, "k": 0.85, "stretch_m": [44000, 56200]}}
    f = farland.mountain_distance(c, None, dense, ds)
    # a point beside the lowland start: 1 km from the course, about 6.8 km from the Mountain's first station
    d_start = float(f(np.array([0.0]), np.array([1000.0]))[0])
    assert 1000 < d_start
    mtn0 = float(dense[ds >= 44000][0, 0])
    assert abs(d_start - 0.85 * np.hypot(mtn0, 1000.0)) < 150
    # beside the Mountain: the distance from the course
    assert abs(float(f(np.array([15000.0]), np.array([2000.0]))[0]) - 2000.0) < 1
    assert farland.mountain_distance({}, None, dense, ds) is None             # off: as 0.37.0


def test_render_depth_grid_stitch(tmp_path):
    import json
    import render_offline
    parts = []
    for k, v in zip("LCR", (1, 2, 3)):
        p = tmp_path / f"x_{k}.depth.json"
        json.dump({"k": 8, "dist": [[v, v], [v, -1]], "kind": [["Horizon", "Sea"], ["Terrain", ""]]}, open(p, "w"))
        parts.append(p)
    out = tmp_path / "x.depth.json"
    render_offline.stitch_depth(parts, out)
    g = json.load(open(out))
    assert g["dist"][0] == [1, 1, 2, 2, 3, 3] and g["kind"][1][-1] == "" and not parts[0].exists()
