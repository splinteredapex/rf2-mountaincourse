"""T-127: the Mountain's verges as moor, not lawn (pipeline/moor_verge.py, config/course.yaml scenery.mountain_verges)."""
import csv
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import fieldtint  # noqa: E402
import moor_verge  # noqa: E402
import vcol  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
ST = CFG["scenery"]["mountain_verges"]


def _point(station, off_m):
    """World (e, n) off_m to the left of the course centre line at station."""
    rows = list(csv.DictReader(open(ROOT / "data/course_centreline.csv", encoding="utf-8")))
    s = np.array([float(r["station_m"]) for r in rows])
    p = np.array([(float(r["easting"]), float(r["northing"])) for r in rows])
    k = int(np.searchsorted(s, station))
    t = p[k + 1] - p[k - 1]
    t /= np.linalg.norm(t)
    return p[k] + off_m * np.array([-t[1], t[0]])


@pytest.fixture
def world():
    """Local = world coordinates, the switch as configured; restored after."""
    old_o, old_s = fieldtint.ORIGIN[0], moor_verge.SETTINGS[0]
    fieldtint.ORIGIN[0] = (0.0, 0.0)
    moor_verge.configure(CFG)
    yield
    fieldtint.ORIGIN[0], moor_verge.SETTINGS[0] = old_o, old_s


def _both(material, xy):
    on = vcol.colours(material, xy)
    keep = moor_verge.SETTINGS[0]
    moor_verge.SETTINGS[0] = None
    try:
        off = vcol.colours(material, xy)
    finally:
        moor_verge.SETTINGS[0] = keep
    return on, off


def test_switch_on_and_placed_after_banks_r2():
    keys = list(CFG["scenery"].keys())
    assert ST["enabled"] is True
    assert keys.index("mountain_verges") > keys.index("banks_r2")
    assert set(ST["materials"]) <= {"moor_verge", "moor_grass", "scrub"}     # ground only, never a road material
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    assert "as lap 0.40.21" in text[text.index("T-127 (20 Dec 2026"):text.index("mountain_verges: {")]


def test_off_changes_nothing():
    assert moor_verge.configure({"scenery": {"mountain_verges": {**ST, "enabled": False}}}) is None
    out = np.full((3, 3), 0.8)
    assert moor_verge.apply("moor_verge", np.zeros((3, 2)), out) is out


@pytest.mark.parametrize("station", [44000, 47250, 50620])
def test_mountain_verge_in_film_band(world, station):
    xy = np.array([_point(station, d) for d in (4.0, 6.0, 8.0, 12.0, -5.0, -9.0)])
    for m in ("moor_verge", "moor_grass"):
        on, off = _both(m, xy)
        gr_on, gr_off = on[:, 1] / on[:, 0], off[:, 1] / off[:, 0]
        assert np.all((gr_on >= 0.97) & (gr_on <= 1.065)), (m, gr_on)   # the film's straw-olive band, lawn or not before
        if m == "moor_grass":                                          # hue and saturation, not brightness
            lum = np.array([0.2126, 0.7152, 0.0722])
            assert np.all(np.abs(on @ lum - off @ lum) < 0.03)


def test_no_seam_between_verge_and_moor(world):
    xy = np.array([_point(47250, d) for d in (6.0, 7.5, -6.5)])     # past the edge band
    v, _ = _both("moor_verge", xy)
    g, _ = _both("moor_grass", xy)
    assert np.abs(v - g).max() < 0.02


@pytest.mark.parametrize("station", [16900, 30000, 56800, 57000])
def test_lowlands_unchanged(world, station):
    xy = np.array([_point(station, d) for d in (4.0, 8.0, -6.0)])
    for m in ("moor_verge", "moor_grass", "grass_verge", "field"):
        on, off = _both(m, xy)
        if off is None:
            assert on is None
            continue
        assert np.allclose(on, off)


def test_far_moor_unchanged(world):
    xy = np.array([_point(47250, d) for d in (60.0, 120.0, -80.0)])
    on, off = _both("moor_grass", xy)
    assert np.allclose(on, off)


def test_road_untouched(world):
    xy = np.array([_point(47250, d) for d in (0.0, 2.0)])
    for m in ("road_asphalt", "line_white", "road_side"):
        on, off = _both(m, xy)
        assert (on is None and off is None) or np.allclose(on, off)
