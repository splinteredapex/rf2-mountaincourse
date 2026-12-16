"""tools/film_crossfall.py: the vertical-vanishing-point roll and its sign conventions (synthetic, no film needed)."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import film_crossfall as fc  # noqa: E402


def _scene(roll, pitch, n=60, seed=0, f=fc.F_PX):
    """World verticals beside a road, seen by a camera rolled left-side-up by `roll` and pitched down by `pitch`."""
    rng = np.random.default_rng(seed)
    L = []
    while len(L) < n:
        x = rng.choice([-1, 1]) * rng.uniform(3, 15)
        z = rng.uniform(6, 60)
        u1, v1, u2, v2 = fc.project_vertical(roll, pitch, x, z, y0=0.0, y1=rng.uniform(2.5, 8.0), f=f)
        if 0 <= min(u1, u2) and max(u1, u2) < fc.W and min(v1, v2) >= 0 and max(v1, v2) < fc.H:
            L.append((u1, v1, u2, v2))
    L = np.array(L)
    x1, y1, x2, y2 = L.T
    return (x1 + x2) / 2 - fc.CX, (y1 + y2) / 2 - fc.CY, fc.lean_deg(x1, y1, x2, y2)


def test_lean_sign():
    # a segment whose top is to the right of its bottom leans +
    assert fc.lean_deg(100, 500, 110, 300) > 0
    assert fc.lean_deg(110, 300, 100, 500) > 0          # end order does not matter
    assert fc.lean_deg(100, 500, 90, 300) < 0


def test_left_side_up_tips_verticals_left():
    # camera left side up: a vertical at the image centre column has its top to the LEFT (negative lean)
    u1, v1, u2, v2 = fc.project_vertical(2.0, 0.0, 0.0, 20.0)
    assert fc.lean_deg(u1, v1, u2, v2) == pytest.approx(-2.0, abs=1e-6)


@pytest.mark.parametrize("roll,pitch", [(0.0, 0.0), (1.5, 3.0), (-2.5, -2.0), (4.0, 6.0)])
def test_fit_recovers_roll_with_pitch(roll, pitch):
    px, py, lean = _scene(roll, pitch)
    r = fc.fit_roll(px, py, lean)
    assert r is not None
    assert r["roll"] == pytest.approx(roll, abs=0.02)


def test_fit_is_robust_to_leaning_trees():
    px, py, lean = _scene(1.0, 2.0, n=80, seed=3)
    rng = np.random.default_rng(1)
    bad = rng.random(len(lean)) < 0.25                   # a quarter of the "verticals" are trees, 5-15 deg off
    lean = lean + np.where(bad, rng.choice([-1, 1], len(lean)) * rng.uniform(5, 15, len(lean)), 0.0)
    lean = lean + rng.normal(0, 0.5, len(lean))          # detection noise
    r = fc.fit_roll(px, py, lean)
    assert r["roll"] == pytest.approx(1.0, abs=0.25)
    assert 0.0 < r["sigma"] < 0.3


def test_fit_needs_enough_lines():
    px, py, lean = _scene(1.0, 0.0, n=5)
    assert fc.fit_roll(px, py, lean, min_n=6) is None


def test_vertical_candidates_drops_road_paint_and_flat_lines():
    lines = np.array([
        [500, 600, 505, 300],      # a pole crossing the horizon row: kept
        [900, 900, 930, 700],      # centre line below the horizon: dropped
        [100, 400, 300, 380],      # a near-horizontal wall top: dropped
        [700, 450, 702, 430],      # too short: dropped
    ], float)
    k = fc.vertical_candidates(lines)
    assert len(k) == 1 and k[0][0] == 500


def test_rolling_shutter_sign():
    # turning left (yaw > 0): the picture slides right during readout, tops lean left: reads as left-up roll (+)
    assert fc.rs_skew_deg(0.3) > 0
    assert fc.rs_skew_deg(-0.3) < 0
    # 0.3 rad/s, 20 ms readout, f 1500 px: 9 px over 1080 rows = 0.48 deg
    assert fc.rs_skew_deg(0.3, readout=0.020, f=1500.0) == pytest.approx(math.degrees(math.atan(9.0 / 1080)), rel=1e-6)


def test_dash_fit_reads_rotation():
    # synthetic scuttle edge rotated by +0.5 deg (right end lower) and shifted 3 px down
    m = math.tan(math.radians(0.5))
    c = np.array([(j, m * (x - fc.DASH_XC) + 3.0, 5.0) for j, x in enumerate(fc.DASH_X)])
    rng = np.random.default_rng(0)
    junk = np.array([(j, rng.uniform(-40, 40), 3.0) for j in range(len(fc.DASH_X))])   # reflections, road paint
    rot, shift, ncol, rms = fc.dash_fit(np.r_[c, junk])
    assert rot == pytest.approx(0.5, abs=0.02)       # a stray junk point may fall inside the band
    assert shift == pytest.approx(3.0, abs=0.2)
    assert ncol >= len(fc.DASH_X) - 1


def test_car_roll_adds_picture_rotation():
    # a picture turned clockwise against the car (dash rotation +d) makes world verticals lean right by d,
    # which reads as camera roll -d; the car's roll is camera roll + d
    assert fc.car_roll(-0.4, 0.4) == pytest.approx(0.0)


def test_pitch_track_holds_one_sided_windows():
    """Windows with verticals on one side only get the pitch term from the balanced windows around them, so their
    roll comes out right; a free fit there would trade roll for pitch."""
    rng = np.random.default_rng(5)
    roll, pitch = -1.4, 2.0
    st, px, py, lean, w = [], [], [], [], []
    for s0 in np.arange(0, 2000, 10.0):
        one_sided = 800 <= s0 < 1200
        for _ in range(30):
            side = 1 if one_sided else rng.choice([-1, 1])
            x = side * rng.uniform(3, 15)
            z = rng.uniform(6, 60)
            u1, v1, u2, v2 = fc.project_vertical(roll, pitch, x, z, y0=0.0, y1=rng.uniform(2.5, 8.0))
            if not (0 <= min(u1, u2) and max(u1, u2) < fc.W and min(v1, v2) >= 0 and max(v1, v2) < fc.H):
                continue
            st.append(s0 + rng.uniform(0, 10))
            px.append((u1 + u2) / 2 - fc.CX)
            py.append((v1 + v2) / 2 - fc.CY)
            lean.append(float(fc.lean_deg(u1, v1, u2, v2)) + rng.normal(0, 0.8))
            w.append(1.0)
    st, px, py, lean, w = map(np.array, (st, px, py, lean, w))
    cg, cc, sig_c, c0, gain, nbal = fc.pitch_track(st, px, py, lean, w, 0.0, 2000.0)
    assert nbal > 50
    sel = (st >= 950) & (st < 1050)
    held = fc.fit_roll(px[sel], py[sel], lean[sel], w[sel], c_fixed=float(np.interp(1000, cg, cc)))
    assert held["roll"] == pytest.approx(roll, abs=0.15)
