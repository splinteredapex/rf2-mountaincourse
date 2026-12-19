"""T-064: rough grazing below the moor line (config/materials.yaml rough_grazing, pipeline/moortint.rough_ground)."""
import csv
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import moortint  # noqa: E402

COLOUR = ROOT / "data/far_land_colour.png"


def cfg():
    return yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))["rough_grazing"]


def at(station, off):
    """BNG point `off` m left (+) or right (-) of the course centre line at a lap station."""
    rows = list(csv.DictReader(open(ROOT / "data/course_centreline.csv", encoding="utf-8")))
    st = np.array([float(r["station_m"]) for r in rows])
    e = np.array([float(r["easting"]) for r in rows])
    n = np.array([float(r["northing"]) for r in rows])
    p = np.array([np.interp(station, st, e), np.interp(station, st, n)])
    q = np.array([np.interp(station + 5, st, e), np.interp(station + 5, st, n)])
    d = (q - p) / np.linalg.norm(q - p)
    return p + np.array([-d[1], d[0]]) * off


def test_switch_on_and_documented():
    c = cfg()
    assert c["enabled"] is True
    assert c["to"] == "moor_grass"
    assert set(c["materials"]) <= {"field", "grass_terrain"}
    text = (ROOT / "config/materials.yaml").read_text(encoding="utf-8")
    assert "enabled: false = as 0.40.3" in text.split("rough_grazing:")[0][-3000:]


def test_moor_grass_drives_as_field():
    """The swap must not change how anything drives: moor_grass and field share one surface."""
    s = (ROOT / "config/surfaces.yaml").read_text(encoding="utf-8")
    line = next(l for l in s.splitlines() if "materials:" in l and "moor_grass" in l)
    assert "field" in line and "grass_terrain" in line


def test_off_returns_input():
    out = np.array(["field", "field"], dtype=object)
    r = moortint.rough_ground([0, 0], [0, 0], out, out, None, st={"enabled": False})
    assert list(r) == ["field", "field"]


@pytest.mark.skipif(not COLOUR.exists(), reason="Sentinel-2 colour map not present")
def test_gooseneck_inside_becomes_moor_pasture_stays():
    """SEEN: inside the Gooseneck (left at 41,100-41,300) Sentinel-2 is straw moor; the pasture right is green."""
    pts = [at(41100, 150), at(41300, 250), at(41100, -150), at(41100, -250)]
    e, n = np.array(pts).T
    mats = np.array(["field"] * 4, dtype=object)
    out = moortint.rough_ground(e, n, mats, mats.copy(), np.full(4, 50.0), st=cfg())
    assert list(out) == ["moor_grass", "moor_grass", "field", "field"]


@pytest.mark.skipif(not COLOUR.exists(), reason="Sentinel-2 colour map not present")
def test_outside_window_and_verge_untouched():
    c = cfg()
    e, n = at(41100, 150)
    mats = np.array(["field"], dtype=object)
    # the verge strip stays as it is
    assert list(moortint.rough_ground([e], [n], mats, mats.copy(), np.array([2.0]), st=c)) == ["field"]
    # a lowland station outside the window is never touched, whatever its colour
    lo = dict(c, stations=[[1000, 2000]])
    assert list(moortint.rough_ground([e], [n], mats, mats.copy(), np.array([50.0]), st=lo)) == ["field"]
    # other materials are never touched
    w = np.array(["woodland"], dtype=object)
    assert list(moortint.rough_ground([e], [n], w, w.copy(), np.array([50.0]), st=c)) == ["woodland"]
