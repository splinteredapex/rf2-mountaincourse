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
