"""2022 road-car film roadside pass (15 Dec 2026): the barrier-backing rule and the switches' data."""
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import scenery  # noqa: E402


def _rows():
    base = dict(kind="edge", height="mid", setback="0", notes="", t_from_s="10", t_to_s="12")
    return [dict(base, station_from_m="100", station_to_m="200", side="L", value="barrier_temp", film="video_2023",
                 confidence="high", notes="blue barrier"),
            dict(base, station_from_m="80", station_to_m="260", side="L", value="stone_wall", film="video_car2022",
                 confidence="med", notes="wall")]


class _Sc:
    def __init__(self, c):
        self.c, self.stats = c, {}


def test_barrier_backing_from_film():
    sc = _Sc({})
    out = scenery.Scenery._behind_barriers(sc, _rows())
    behind = [r for r in out if r["film"] == "video_2023" and r["value"] == "stone_wall"]
    assert len(behind) == 1 and behind[0]["confidence"] == "low"
    assert (behind[0]["station_from_m"], behind[0]["station_to_m"]) == ("100", "200")
    assert sc.stats["survey_edge_behind_barrier"]["from_film"] == 1
    sc = _Sc({"barrier_backing_from_film": False})
    scenery.Scenery._behind_barriers(sc, _rows())
    assert sc.stats["survey_edge_behind_barrier"]["from_film"] == 0


def test_switches_on_and_used():
    sc_ = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    keys = ("car2022_edges", "barrier_backing_from_film", "car2022_buildings", "car2022_furniture",
            "car2022_mile_plates", "car2022_landmark_moves")
    assert all(sc_[k] is True for k in keys)
    signs = yaml.safe_load((ROOT / "config/signs.yaml").read_text(encoding="utf-8"))
    miles = signs["mile_boards_film"]
    assert len({m["mile"] for m in miles}) == len(miles)
    assert all(m["side"] in ("L", "R") and m["t_s"] for m in miles)


def test_barrier_backing_floor():
    """0.35.1: a backing edge stands no nearer than the barrier's set-back + floor_m; 2022 rows below med or in fog are
    no neighbours (review-v0.35.0 finding 2: the Bungalow, Kate's car park, Laurel Bank exit)."""
    base = dict(kind="edge", height="mid", notes="", t_from_s="10", t_to_s="12")
    rows = [dict(base, station_from_m="100", station_to_m="200", side="R", value="barrier_temp", film="video_2023",
                 confidence="high", setback="3-5", notes="blue barrier"),
            dict(base, station_from_m="80", station_to_m="260", side="R", value="sod_bank", film="video_car2022",
                 confidence="high", setback="0", notes="bank behind the blocks")]
    sc = _Sc({"barrier_backing_floor": {"enabled": True, "floor_m": 0.5}})
    out = scenery.Scenery._behind_barriers(sc, rows)
    behind = [r for r in out if r["film"] == "video_2023" and r["value"] == "sod_bank"]
    assert behind and scenery.setback_m(behind[0]["setback"]) >= 3.5 + 0.5
    fog = [dict(base, station_from_m="100", station_to_m="200", side="R", value="barrier_temp", film="video_2023",
                confidence="high", setback="3-5", notes="blue tyre barriers"),
           dict(base, station_from_m="20", station_to_m="90", side="R", value="fence_post_wire", film="video_car2022",
                confidence="low", setback="1", notes="verge and fence; fog")]
    sc = _Sc({"barrier_backing_floor": {"enabled": True}})
    out = scenery.Scenery._behind_barriers(sc, fog)
    assert not [r for r in out if "from a neighbour" in r.get("notes", "")]
    sc = _Sc({})
    out = scenery.Scenery._behind_barriers(sc, fog)
    assert [r for r in out if "from a neighbour" in r.get("notes", "")]


def test_setback_helpers():
    assert scenery.setback_m("3-5") == 4.0 and scenery.setback_m("2.3") == 2.3 and scenery.setback_m("", 7.0) == 7.0
    assert scenery.setback_class(4.0) == "3-5" and scenery.setback_class(0.75) == "1" and scenery.setback_class(2.3) == "2.3"
