"""Short bumps sized from the car's jolts (tools/car_run_bumps.py, elevation.measured_bumps; 17 Dec 2026)."""
import csv, sys
from pathlib import Path
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
for d in ("pipeline", "tools"):
    sys.path.insert(0, str(ROOT / d))
import build_track  # noqa: E402
import car_run_bumps as bumps  # noqa: E402

CAR = dict(f0=1.6, zeta=0.35, f_hop=12.5, mu=0.2, front=0.67, wheelbase=2.75)
SLOPE = 3.15


def test_long_waves_follow_the_road():
    f, v = 0.1, 20.0
    assert abs(bumps.response(f, v, CAR)) == pytest.approx((2 * np.pi * f) ** 2, rel=0.03)      # the scale is physics


def road(seed, rms=0.003, ds=0.05):
    """A road as rough as the real one: short-wave height 3 mm RMS (the lap's median is 3.7), slope 3.15 as fitted.
    On a glass-smooth road the Wiener weight takes a slow pass's bump for noise and halves it; no such road was driven."""
    n = int(1200 / ds)
    k = np.maximum(np.fft.rfftfreq(n, ds), 1 / 1200)
    r = np.random.default_rng(seed)
    z = np.fft.irfft(np.where(k < 1 / 80, 0, k ** (-SLOPE / 2)) * (r.normal(size=len(k)) + 1j * r.normal(size=len(k))), n)
    return 2400 + np.arange(n) * ds, z * rms / np.std(bumps.short_part(z, ds))


def make_pass(v, d, seed, places=(3000.0,), h=0.04, length=14.0, road_seed=5):
    """A pass over that road with one bump at each place."""
    g, zg = road(road_seed)
    for p in places:
        zg = zg + np.where(np.abs(g - p) < length / 2, h / 2 * (1 + np.cos(2 * np.pi * (g - p) / length)), 0.0)
    n = int(1190 / v * bumps.FS)
    s = 2402.0 + np.arange(n) * v / bumps.FS
    if d < 0:
        s = s[::-1]
    a = bumps.car_from_road(np.interp(s, g, zg), v, CAR) + np.random.default_rng(seed).normal(0, 0.05, n)
    return dict(day="20260101", d=d, s=s, a=a, v=np.full(n, v))


def test_the_size_does_not_depend_on_speed():
    g, z = road(5)
    z = z + np.where(np.abs(g - 3000) < 7, 0.02 * (1 + np.cos(2 * np.pi * (g - 3000) / 14)), 0.0)
    near = np.arange(-60, 60 + bumps.STEP / 2, bumps.STEP)
    true = bumps.height(bumps.short_part(np.interp(3000 + near, g, z))[90:151])
    got = []
    for v in (13.0, 18.0, 25.0):
        z, _ = bumps.shape_at(make_pass(v, 1, 3), 3000.0, CAR, SLOPE)
        c = len(z) // 2
        got.append(bumps.height(z[c - 30:c + 31]))
    assert np.allclose(got, true, rtol=0.25)
    assert max(got) < 1.2 * min(got)


def test_only_a_bump_both_lanes_share_is_built():
    off = (np.array([0.0]), np.array([0.0]))
    both = [make_pass(17.0, 1, 1), make_pass(21.0, -1, 2, road_seed=6)]
    t, shapes = bumps.size_places(both, [3000.0], CAR, SLOPE, off)
    assert t.built.tolist() == [True] and 3000.0 in shapes
    one = [make_pass(17.0, 1, 1), make_pass(21.0, -1, 2, places=(), road_seed=6)]
    t, shapes = bumps.size_places(one, [3000.0], CAR, SLOPE, off)
    assert t.built.tolist() == [False] and not shapes
    t, shapes = bumps.size_places(both[:1], [3000.0], CAR, SLOPE, off)      # one direction only: never built
    assert t.built.tolist() == [False] and not shapes


def test_shapes_go_into_the_road_as_they_are():
    s = np.arange(0, 60800, 1.0)
    dz, on, n = build_track.bump_shapes(s, ROOT / "data/measured_bump_shapes.csv")
    assert n >= 25 and 0.015 < dz.max() < 0.05 and np.abs(dz).max() < 0.06
    assert np.all(dz[~on] == 0) and np.abs(np.diff(dz)).max() < 0.02        # no step
    rows = list(csv.DictReader((ROOT / "data/measured_events_20261216.csv").open(encoding="utf-8")))
    left = [r["corner"] for r in rows if r["event"] != "bumpy_section" and float(r["amp_m_guess"]) > 0]
    assert left == ["Ballaugh Bridge"]                                      # nothing else is sized for a speed
    assert build_track.bump_shapes(s, ROOT / "data/none.csv")[2] == 0
