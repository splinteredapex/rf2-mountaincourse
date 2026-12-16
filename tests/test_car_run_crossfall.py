"""tools/car_run_crossfall.py on synthetic phone runs with known banking, crown, mount and body roll.

No real run data is needed: a course and the phone's accelerometer and gyro are simulated, then the tool's own chain
(car axes, slope, body roll per g, mount constant, tilt per bin) must give the truth back.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import car_run_crossfall as cf  # noqa: E402

G = cf.G
FS = cf.FS
CROWN = 2.5


# ----------------------------------------------------------------------------- synthetic world
def make_course(tmp_path):
    """An open course of straights and bends (1 m stations), written as a map-line CSV."""
    parts = [(300, 0), (140, 1 / 150), (220, 0), (160, -1 / 120), (260, 0), (220, 1 / 300), (300, 0), (170, -1 / 200),
             (250, 0), (150, 1 / 100), (300, 0), (200, -1 / 250), (300, 0)]
    kappa = np.concatenate([np.full(n, k) for n, k in parts] * 2)
    kappa = gaussian_filter1d(kappa, 8.0)
    h = np.cumsum(kappa)
    e = np.r_[0, np.cumsum(np.cos(h[:-1]))] + 200000
    n = np.r_[0, np.cumsum(np.sin(h[:-1]))] + 400000
    s = np.arange(len(kappa), dtype=float)
    p = tmp_path / "line.csv"
    pd.DataFrame(dict(station_m=s, easting=e, northing=n)).to_csv(p, index=False)
    course = cf.Course(p)
    return course, kappa[: len(course.s)]


def truth_tilt(course, kappa, bank_pct=3.0):
    """Banked into every bend (right-hander: +), plus a 2 % fall to the right on one straight (not tied to a bend)."""
    t = np.where(np.abs(kappa) > 1 / 400, -np.sign(kappa) * bank_pct, 0.0)
    t[3100:3400] = 2.0
    return gaussian_filter1d(t, 5.0)


def make_run(course, kappa, tilt, segments, name="run_x", k_true=7.0, mount_roll_pct=1.2, seed=0,
             rot=(12.0, -76.0, 3.0), noise=True):
    """A run: standstill, then the given (from_m, to_m) passes (direction from the order), with stops between them.
    Returns a cf.Run with the simulated device-frame accelerometer and gyro."""
    rng = np.random.default_rng(seed)
    R = Rotation.from_euler("xyz", rot, degrees=True).as_matrix()     # car -> device (phone in a tilted mount)
    S, V, D, P, OM, AL = [], [], [], [], [], []

    def stop(s0, secs=12):
        n = int(secs * FS)
        S.append(np.full(n, s0)); V.append(np.zeros(n)); D.append(np.zeros(n, int)); P.append(np.full(n, -1))
        OM.append(np.zeros(n)); AL.append(np.zeros(n))

    stop(segments[0][0])
    for k, (a, b) in enumerate(segments):
        d = 1 if b > a else -1
        s, v_ = [float(a)], []
        while (s[-1] - b) * d < 0:
            v = 14.0 + 4.0 * np.sin(s[-1] / 170.0 + k)                    # speed changes along the road
            ramp = np.sqrt(2 * 2.0 * min(abs(s[-1] - a), abs(b - s[-1])))  # pull away and stop at 2 m/s^2
            v = max(min(v, ramp), 0.4)
            v_.append(v)
            s.append(s[-1] + d * v / FS)
        s = np.array(s[:-1]); v = np.array(v_)
        kv = np.interp(s, course.s, kappa)
        steer = gaussian_filter1d(rng.normal(0, 1, len(s)), FS * 0.8)
        steer *= 0.012 / max(steer.std(), 1e-9)                          # the driver's own line: rad/s
        om = d * v * kv + steer
        al = np.gradient(v, 1 / FS)
        S.append(s); V.append(v); D.append(np.full(len(s), d)); P.append(np.full(len(s), k)); OM.append(om); AL.append(al)
        stop(s[-1])
    s, v, dn, pid, om, al = (np.concatenate(x) for x in (S, V, D, P, OM, AL))
    a_lat = v * om
    tl = np.interp(s, course.s, tilt)
    slope = np.where(dn != 0, dn * tl, tl) - CROWN + mount_roll_pct + k_true * a_lat / G
    ang = np.arctan(slope / 100.0)
    f_car = np.c_[al, a_lat + G * np.sin(ang), G * np.cos(ang)]
    acc = f_car @ R.T
    gyr = np.c_[np.zeros_like(om), np.zeros_like(om), om] @ R.T + np.array([0.001, -0.002, 0.0015])
    if noise:
        acc = acc + rng.normal(0, 0.15, acc.shape)
        gyr = gyr + rng.normal(0, 0.003, gyr.shape)
    n = len(s)
    t = np.arange(n) / FS
    tf = t[:: int(FS)]
    on = pid >= 0
    run = cf.Run(name=name, t=t, acc=acc, gyr=gyr, mag=None, t_fix=tf, v_fix=v[:: int(FS)],
                 s=np.where(on, s, np.nan), lat=np.where(on, dn * 1.75, np.nan), pass_id=pid, dirn=dn,
                 matched=np.ones(n, bool), passes=[dict(n_fixes=0) for _ in segments], s_any=s, lat_any=dn * 1.75)
    return run


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    course, kappa = make_course(tmp_path_factory.mktemp("crossfall"))
    tilt = truth_tilt(course, kappa)
    return course, kappa, tilt


def bins_truth(course, tilt, table):
    return np.interp(table.map_station_m.to_numpy(), course.s, gaussian_filter1d(tilt, 20.0))


# ----------------------------------------------------------------------------- tests
def test_slope_sign_convention():
    # left side up by 3 %: the specific force has +g sin(atan 0.03) along the vehicle's left
    assert cf.pct_from_force(G * np.sin(np.arctan(0.03))) == pytest.approx(3.0, abs=1e-6)
    assert cf.deg_per_g(100 * np.tan(np.radians(4.0))) == pytest.approx(4.0, abs=1e-9)


def test_two_directions_recover_tilt_without_knowing_mount_or_crown(world):
    course, kappa, tilt = world
    run = make_run(course, kappa, tilt, [(400, 4600), (4600, 400)], mount_roll_pct=1.7)
    sol, B, per_run, _ = cf.analyse(None, course, runs_loaded=[run], smooth_m=20.0)
    T = sol.table
    both = T.directions == "both"
    assert both.sum() * cf.BIN > 3500
    truth = bins_truth(course, tilt, T)
    err = (T.tilt_pct - truth)[both]
    assert np.sqrt(np.mean(err ** 2)) < 0.9
    # the long straight with a 2 % fall to the right, away from any bend
    m = both & T.map_station_m.between(3150, 3350)
    assert T.tilt_pct[m].mean() == pytest.approx(2.0, abs=0.4)
    # the car's "up" is the run's own mean attitude, so the mount never needs to be known: another mount roll
    # gives the same tilt
    run2 = make_run(course, kappa, tilt, [(400, 4600), (4600, 400)], mount_roll_pct=-2.4)
    sol2, *_ = cf.analyse(None, course, runs_loaded=[run2], smooth_m=20.0)
    d = (sol2.table.tilt_pct - T.tilt_pct)[both]
    assert np.abs(d).max() < 0.15


def test_banking_free_body_roll_beats_the_on_course_trap(world):
    course, kappa, tilt = world
    for seed in (3, 11):
        run = make_run(course, kappa, tilt, [(400, 4600), (4600, 400)], k_true=7.0, seed=seed)
        sol, *_ = cf.analyse(None, course, runs_loaded=[run])
        k_trap = sol.diag["k"]["on_course_trap"]["k"]
        # banking into the bends goes with the cornering force, so the plain fit takes it for negative body roll
        assert k_trap < 7.0 - 8.0
        # the k the tool uses (IV and the two-direction sum, neither of which can see banking) is near the truth
        assert abs(sol.k - 7.0) < max(3.0, 3 * sol.sigma_k)
        assert abs(sol.k - 7.0) < abs(k_trap - 7.0) / 3
        assert np.isfinite(sol.diag["k"]["iv"]["k"])


def test_injected_banking_comes_back(world):
    """The recovery test on synthetic data: 4 % injected into every bend through the raw accelerometer."""
    course, kappa, tilt = world
    run = make_run(course, kappa, tilt, [(400, 4600), (4600, 400)], seed=5)
    fn, _ = cf.bend_banking(course, amp=4.0)
    base, *_ = cf.analyse(None, course, runs_loaded=[run])
    test, *_ = cf.analyse(None, course, runs_loaded=[run], inject=fn)
    r = cf.recovery(base, test, fn, course)
    assert r["n"] > 50
    assert 0.75 < r["slope"] < 1.15
    trap0, *_ = cf.analyse(None, course, runs_loaded=[run], k_method="on_course")
    trap1, *_ = cf.analyse(None, course, runs_loaded=[run], inject=fn, k_method="on_course")
    assert cf.recovery(trap0, trap1, fn, course)["slope"] < r["slope"] - 0.2


def test_one_direction_pass_uses_its_runs_mount(world):
    course, kappa, tilt = world
    # both ways on 400-2400, then on alone (race direction) to 4600: the mount comes from the two-way part
    run = make_run(course, kappa, tilt, [(400, 2400), (2400, 400), (400, 4600)], mount_roll_pct=-0.8, seed=7)
    sol, *_ = cf.analyse(None, course, runs_loaded=[run])
    T = sol.table
    assert sol.c_method[run.name].startswith("both")
    one = (T.directions == "race") & T.map_station_m.between(2600, 4500)
    assert one.sum() > 100
    err = (T.tilt_pct - bins_truth(course, tilt, T))[one]
    assert abs(err.mean()) < 0.5
    # a one-direction bin carries more sigma than a two-direction one
    assert T.sigma_pct[one].median() > T.sigma_pct[T.directions == "both"].median()


def test_run_with_no_two_way_part_falls_back_to_the_prior_and_says_so(world):
    course, kappa, tilt = world
    run = make_run(course, kappa, tilt, [(4600, 600)], name="run_rev_only", seed=9)
    sol, *_ = cf.analyse(None, course, runs_loaded=[run])
    assert sol.c_method["run_rev_only"].startswith("prior")
    assert sol.sigma_c["run_rev_only"] >= 0.5
    cov = cf.coverage_table(sol, course, gate_sigma=1.5)
    rev = cov[cov.directions == "reverse"]
    assert len(rev) and rev.lacks.str.contains("race direction").all()
    assert rev.lacks.str.contains("prior").all()
    assert (cov[cov.directions == "none"].lacks == "no run: drive it both ways").all()


def test_trim_keeps_a_pass_across_the_start_line():
    L = 1000.0
    st = np.r_[np.arange(900, 1000, 10.0), np.arange(0, 300, 10.0)]
    n = len(st)
    passes = cf.trim_passes(st, np.full(n, 10.0), np.zeros(n), np.ones(n, bool), np.ones(n), L, min_len=300)
    assert len(passes) == 1 and len(passes[0]) == n


def test_committed_table_schema():
    p = ROOT / "data/crossfall_measured_20261213.csv"
    if not p.exists():
        pytest.skip("table not written yet")
    t = pd.read_csv(p)
    assert list(t.columns)[:6] == ["map_station_m", "tilt_pct", "sigma_pct", "passes", "directions", "source"]
    assert list(t.columns)[6:] in ([], ["flags"])                # optional quality flags: stop, lane (review 15 Dec)
    if "flags" in t:
        assert set(";".join(t["flags"].fillna("")).split(";")) <= {"", "stop", "lane"}
    L = pd.read_csv(ROOT / "data/course_centreline.csv").station_m.max()
    assert t.map_station_m.between(0, L).all() and t.map_station_m.is_monotonic_increasing
    assert set(t.directions) <= {"both", "race", "reverse"}
    assert (t.sigma_pct > 0).all() and (t.sigma_pct <= 1.5).all()
    assert t.tilt_pct.abs().max() < 15
    assert (t.passes >= 1).all()


# ----------------------------------------------------------------------------- review findings, 15 Dec
def test_stop_bins_flag_100_m_round_an_on_course_stop(world):
    """Bins within 100 m of an on-course stop (under 2 m/s for 5 s or more) are flagged; the run's own stops between
    passes (12 s at 400 and 4,600 m in the synthetic run) are found, nothing else."""
    course, kappa, tilt = world
    run = make_run(course, kappa, tilt, [(400, 4600), (4600, 400)], seed=13)
    b = cf.stop_bins(run, course)
    centres = np.array(sorted(b)) * cf.BIN + cf.BIN / 2
    assert len(b)
    assert all(min(abs(c - 400), abs(c - 4600)) <= cf.STOP_REACH_M + 1 for c in centres)
    assert any(abs(c - 400) < 20 for c in centres) and any(abs(c - 4600) < 20 for c in centres)
    assert not any(1000 < c < 4000 for c in centres)
    sol, *_ = cf.analyse(None, course, runs_loaded=[run])
    T = sol.table
    assert T.stop_flag[T.map_station_m.between(380, 420)].all() and not T.stop_flag[T.map_station_m.between(1500, 3000)].any()


def test_lane_term_and_flag():
    """A car within 1 m of the map line straddles the crown: the bin is lane-flagged and its sigma takes crown/2 both
    ways (whole crown one way) in quadrature."""
    n = 4
    out = pd.DataFrame(dict(b=np.arange(n), t_race=[1.0] * n, t_rev=[1.0, 1.0, 1.0, np.nan], n_race=[1, 1, 1, 1],
                            n_rev=[1, 1, 1, 0], a_race=[0.0] * n, a_rev=[0.0] * n,
                            runs_race=["r"] * n, runs_rev=["r", "r", "r", ""],
                            lat_race=[1.8, 0.5, 1.8, 0.3], lat_rev=[-1.8, -1.8, -0.2, np.nan]))
    f = cf.finish(out, 0.0, 0.0, {"r": 0.0}, {"r": 0.0}, sigma_n=1.0)
    assert list(f.lane_flag) == [False, True, True, True]
    base = np.sqrt(1.0 / 2)                                      # both ways, one pass each, sigma_n 1
    assert f.sigma_pct[0] == pytest.approx(base)
    assert f.sigma_pct[1] == pytest.approx(np.hypot(base, cf.LANE_CROWN_PCT / 2))
    assert f.sigma_pct[2] == pytest.approx(np.hypot(base, cf.LANE_CROWN_PCT / 2))
    assert f.sigma_pct[3] == pytest.approx(np.hypot(1.0, cf.LANE_CROWN_PCT))   # one way: the whole crown


def test_combine_k_widens_sigma_by_the_estimator_spread():
    """Review finding: the body-roll estimators disagree (-7.7 to +7.5 %/g) far beyond the IV sigma. Their spread joins
    sigma; k itself is unchanged."""
    est = {"iv": {"k": 1.18, "sigma": 2.82}, "iv_hp10": {"k": -1.15, "sigma": 2.9}, "iv_hp3": {"k": 0.57, "sigma": 2.4},
           "two_direction": {"k": 7.47, "sigma": 5.77}}
    k0, s0, _ = cf.combine_k({k: dict(v) for k, v in est.items()})
    k1, s1, how = cf.combine_k({k: dict(v) for k, v in est.items()}, others=[-7.26, -6.95, -7.72, -1.82, float("nan")])
    assert k1 == pytest.approx(k0)
    pool = [1.18, -1.15, 0.57, 7.47, -7.26, -6.95, -7.72, -1.82]
    assert s1 > 5.0 and s1 >= np.std(pool, ddof=1)
    assert "spread of 8 estimators" in how
