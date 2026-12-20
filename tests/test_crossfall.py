"""Crossfall and banking (pipeline/road_crossfall.py, build_track.py, aiw.py; road.crossfall_* in config/course.yaml).

Sign convention: tilt + = the LEFT side up (falls to the right); height at o metres left = z - crown |o| + tilt o.
The unit tests drive the pure functions with synthetic bends; the lap tests (skipped without the elevation data)
build the real lap with build(..., profile_only=True); the .aiw test writes a synthetic circular lap.
"""
from __future__ import annotations
import copy, csv, math, re, sys
from pathlib import Path
import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import road_crossfall as rc  # noqa: E402

C0 = 0.025
TCFG = {"max_gap_m": 40.0, "ease_m": 30.0, "max_rate_pct_per_m": 0.15}
HEAD = "map_station_m,tilt_pct,crown_pct,source,confidence,seen_or_estimated,status,note\n"


def table(tmp_path, rows, name="crossfall.csv"):
    p = tmp_path / name
    p.write_text(HEAD + "".join(f"{s},{t},{c},{src},test,ESTIMATED,{st},synthetic\n" for s, t, c, src, st in rows))
    return p


def all_on():
    return {"table": True, "measured": True, "film": True, "guide": True, "rule": False}


def resolve(tmp_path, rows, s=None, lap=None, guide=None, switches=None, cfg=None):
    s = np.arange(0.0, 3000.0, 1.0) if s is None else s
    g = np.zeros(len(s)) if guide is None else guide
    path = table(tmp_path, rows)
    return s, *rc.resolve(s, 1.0, np.zeros(len(s)), g, (np.abs(g) > 0).astype(float), C0, switches or all_on(),
                          cfg or {"table": TCFG}, path, lap, lap is not None)


# ----------------------------------------------------------------------------- the table
def test_banked_right_hander_left_side_up(tmp_path):
    s, tilt, crown, st = resolve(tmp_path, [(x, 4.0, "", "measured_both", "use") for x in range(1000, 1101, 20)])
    i = 1050
    assert tilt[i] == pytest.approx(0.04)
    assert crown[i] == pytest.approx(0.0)                       # standard transition: one plane once tilt >= crown
    h = 3.5
    zl, zr = rc.section_heights(0.0, tilt[i], crown[i], h, h), rc.section_heights(0.0, tilt[i], crown[i], h, -h)
    assert zl == pytest.approx(0.14) and zr == pytest.approx(-0.14)
    assert rc.section_heights(5.0, tilt[i], crown[i], h, 0.0) == 5.0      # rotation about the centre line
    assert st["table_runs"] == 1 and st["table_rows_used"] == 6


def test_left_hander_negative_and_crown_transition(tmp_path):
    s, tilt, crown, _ = resolve(tmp_path, [(x, -1.5, "", "film", "use") for x in range(1000, 1101, 20)])
    assert tilt[1050] == pytest.approx(-0.015)
    assert crown[1050] == pytest.approx(0.010)                   # 2.5 - 1.5: the outer (right) half partly rotated
    h = 3.5
    # the low (left, inside) edge stays where the crown had it; the high (right) edge rises
    assert rc.section_heights(0.0, tilt[1050], crown[1050], h, h) == pytest.approx(-C0 * h)
    assert rc.section_heights(0.0, tilt[1050], crown[1050], h, -h) == pytest.approx(-(0.010 - 0.015) * h)


def test_s_bend_crosses_zero_continuously(tmp_path):
    rows = [(1000, -3, "", "measured_both", "use"), (1020, -3, "", "measured_both", "use"), (1040, 0, "", "measured_both", "use"),
            (1060, 3, "", "measured_both", "use"), (1080, 3, "", "measured_both", "use")]
    s, tilt, crown, _ = resolve(tmp_path, rows)
    assert tilt[1040] == pytest.approx(0.0, abs=1e-9)
    assert crown[1040] == pytest.approx(C0)                      # full crown where the tilt passes through zero
    assert tilt[1000] < -0.02 and tilt[1080] > 0.02
    assert np.abs(np.diff(tilt)).max() <= 0.0015 + 1e-12         # 0.15 %/m
    assert np.abs(np.diff(crown)).max() <= 0.0015 + 1e-12


def test_ease_and_no_interpolation_across_a_gap(tmp_path):
    rows = [(x, 3.0, "", "measured_both", "use") for x in range(1000, 1101, 20)] + \
           [(x, 3.0, "", "measured_both", "use") for x in range(1300, 1401, 20)]
    s, tilt, crown, st = resolve(tmp_path, rows)
    assert st["table_runs"] == 2
    assert tilt[1200] == 0.0 and crown[1200] == C0               # the middle of the 200 m gap is the plain road
    assert 0.0 < tilt[1110] < 0.03                               # eased out after the last row
    assert tilt[1000 - 31] == 0.0 and tilt[1100 + 31] == 0.0     # 30 m ease (3 % needs 1.5 x 3 / 0.15 = 30 m)
    assert np.abs(np.diff(tilt)).max() <= 0.0015 + 1e-12


def test_run_across_the_start_line(tmp_path):
    lap = 5000.0
    s = np.arange(0.0, lap, 1.0)
    rows = [(x, 2.0, "", "guide", "use") for x in (4960, 4980, 0, 20, 40)]
    s, tilt, crown, st = resolve(tmp_path, rows, s=s, lap=lap)
    assert st["table_runs"] == 1
    assert tilt[0] == pytest.approx(0.02) and tilt[4970] == pytest.approx(0.02) and tilt[4999] == pytest.approx(0.02)
    d = np.abs(np.diff(np.r_[tilt, tilt[:1]]))                    # round the lap, through the start line
    assert d.max() <= 0.0015 + 1e-12
    assert tilt[2500] == 0.0


def test_held_rows_and_source_switches(tmp_path):
    rows = [(x, 4.0, "", "film", "use") for x in range(1000, 1101, 20)] + [(1050, -9.0, "", "measured_both", "held")]
    s, tilt, _, st = resolve(tmp_path, rows)
    assert tilt[1050] == pytest.approx(0.04) and st["table_rows_held"] == 1
    sw = all_on() | {"film": False}
    s, tilt, crown, st = resolve(tmp_path, rows, switches=sw)
    assert not tilt.any() and (crown == C0).all() and st["table_rows_source_off"] == 6


def test_explicit_crown(tmp_path):
    s, tilt, crown, _ = resolve(tmp_path, [(x, -1.5, 2.0, "film", "use") for x in range(1000, 1101, 20)])
    assert crown[1050] == pytest.approx(0.020) and tilt[1050] == pytest.approx(-0.015)


def test_rows_replace_the_guide_tilt_and_nothing_acting_is_bit_identical(tmp_path):
    s = np.arange(0.0, 3000.0, 1.0)
    guide = np.where((s > 900) & (s < 1200), 0.03, 0.0)
    s, tilt, crown, _ = resolve(tmp_path, [(x, -2.0, "", "measured_both", "use") for x in range(1000, 1101, 20)], guide=guide)
    assert tilt[1050] == pytest.approx(-0.02)                    # replaced, not added
    assert tilt[600] == 0.0
    # nothing acting: the very same array back, and the default crown
    g2 = np.sin(s / 50.0) * 0.03
    path = table(tmp_path, [], name="empty.csv")
    t2, c2, _ = rc.resolve(s, 1.0, np.zeros(len(s)), g2, np.zeros(len(s)), C0, all_on(), {"table": TCFG}, path, None, False)
    assert t2 is g2 and (c2 == C0).all()
    t3, c3, _ = rc.resolve(s, 1.0, np.zeros(len(s)), g2, np.zeros(len(s)), C0, {"table": False}, {}, path, None, False)
    assert t3 is g2 and (c3 == C0).all()


def test_rate_limiter():
    d = np.r_[np.zeros(5), np.ones(5), -np.ones(5), np.zeros(5)]
    y = rc.limit_rate(d, 0.25, True)
    assert np.abs(np.diff(np.r_[y, y[:1]])).max() <= 0.25 + 1e-12
    assert (y[:5] == 0).all() and (y[15:] == 0).all()            # support never grows
    assert (np.abs(y) <= np.abs(d) + 1e-12).all()


def test_rule_banks_into_the_bend():
    k = np.r_[np.zeros(200), np.full(200, -1 / 50.0), np.zeros(200), np.full(200, 1 / 80.0), np.zeros(200)]   # right, then left
    cfg = {"smooth_m": 5, "gain_pct_m": 300, "cap_pct": 4.0, "ignore_radius_over_m": 400}
    t, c = rc.rule_tilt(k, 1.0, C0, cfg, False)
    assert t[300] == pytest.approx(0.04)                         # right-hander R50: 6 % capped at 4 %, left side up
    assert t[700] == pytest.approx(-0.0375)                      # left-hander R80: 3.75 %, right side up
    assert t[100] == 0.0 and c[100] == C0 and c[300] == 0.0


# ----------------------------------------------------------------------------- the real lap (profile only)
DEM = ROOT / "data/raw"
needs_dem = pytest.mark.skipif(not (ROOT / "data/course_centreline.csv").exists() or not any(DEM.glob("*.tif")),
                               reason="the elevation data (data/raw) is not here")


def lap_profile(road_over: dict):
    import build_track, project
    cfg, root, work = project.read(None)
    cfg = copy.deepcopy(cfg)
    cfg["road"].update(road_over)
    real = project.read
    project.read = lambda c=None: (cfg, root, work)
    try:
        return build_track.build("lap", profile_only=True), cfg
    finally:
        project.read = real


@pytest.fixture(scope="module")
def laps(tmp_path_factory):
    if not (ROOT / "data/course_centreline.csv").exists() or not any(DEM.glob("*.tif")):
        pytest.skip("the elevation data (data/raw) is not here")
    t = tmp_path_factory.mktemp("cf")
    rows = [(x, 4.0, "", "measured_both", "use") for x in range(32181, 32302, 20)]          # a right-hander
    rows += [(x, -3.0, "", "film", "use") for x in range(2584, 2685, 20)]                  # a left-hander
    rows += [(x, 2.0, "", "guide", "use") for x in (60760, 60775, 60790, 5, 20, 35)]       # across the start line
    rows += [(x, -1.5, 2.0, "film", "use") for x in range(60560, 60681, 20)]               # the pit straight
    path = table(t, rows)
    out = ROOT / "build/lap"
    before = {p: p.stat().st_mtime_ns for p in out.glob("*")} if out.exists() else {}
    off, _ = lap_profile({"crossfall_table": False})
    on0, _ = lap_profile({"crossfall_table": True, "crossfall_file": str(t / "none.csv"), "crossfall_rule": False})
    # the film switch is forced on here (config ships it off: the film channel failed its gate), so the synthetic
    # film rows act; nofilm repeats the table with the switch off
    syn, cfg = lap_profile({"crossfall_table": True, "crossfall_file": str(path), "crossfall_rule": False,
                            "crossfall_film": True})
    nofilm, _ = lap_profile({"crossfall_table": True, "crossfall_file": str(path), "crossfall_rule": False,
                             "crossfall_film": False})
    after = {p: p.stat().st_mtime_ns for p in out.glob("*")} if out.exists() else {}
    return off, on0, syn, cfg, before, after, nofilm


@needs_dem
def test_lap_unchanged_where_no_row_acts(laps):
    off, on0, syn, *_ = laps
    for k in ("zc", "Z", "E", "N", "off2", "tilt", "crown"):
        assert np.array_equal(off[k], on0[k]), k                 # main switch on, nothing acting: bit-identical
    far = np.abs(((syn["s_map"] - 30000.0 + 15000) % 60798.93) - 15000) < 5000          # 25-35 km: no synthetic row
    far &= np.abs(((syn["s_map"] - 32241.0 + 30000) % 60798.93) - 30000) > 300
    assert np.array_equal(off["Z"][far], syn["Z"][far])


@needs_dem
def test_lap_banked_rows_and_rotation_about_centre(laps):
    off, _, syn, *_ = laps
    s, Z, off2, half, zc = syn["s_map"], syn["Z"], syn["off2"], syn["half"], syn["zc"]
    assert np.array_equal(zc, off["zc"]) and np.array_equal(syn["E"], off["E"]) and np.array_equal(syn["N"], off["N"])
    r_ = np.arange(len(s))
    iL, iR = np.argmin(np.abs(off2 - half[:, None]), axis=1), np.argmin(np.abs(off2 + half[:, None]), axis=1)
    ic = np.argmin(np.abs(off2), axis=1)
    assert np.allclose(Z[r_, ic], zc)                            # the centre line does not move
    i = int(np.argmin(np.abs(s - 32241)))                        # right-hander: left edge up
    assert Z[i, iL[i]] - zc[i] == pytest.approx(0.04 * half[i], abs=1e-6)
    assert Z[i, iR[i]] - zc[i] == pytest.approx(-0.04 * half[i], abs=1e-6)
    i = int(np.argmin(np.abs(s - 2634)))                         # left-hander: right edge up
    assert Z[i, iR[i]] > Z[i, iL[i]]
    i = int(np.argmin(np.abs(s - 60620)))                        # pit straight, explicit crown
    assert syn["crown"][i] == pytest.approx(0.02) and syn["tilt"][i] == pytest.approx(-0.015)
    # the lap still closes exactly and the tilt runs smoothly through the start line
    assert np.array_equal(Z[0], Z[-1]) and syn["tilt"][0] == syn["tilt"][-1]
    d = syn["tilt"] - off["tilt"]
    assert (np.abs(np.diff(d)) / np.diff(syn["st"])).max() <= 0.0015 + 1e-9
    i0 = int(np.argmin(np.abs(((s - 0.0 + 30000) % 60798.93) - 30000)))
    assert syn["tilt"][i0] == pytest.approx(0.02)


@needs_dem
def test_profile_only_writes_nothing(laps):
    *_, before, after, _ = laps
    assert before == after


@needs_dem
def test_paint_sits_on_the_banked_surface_and_does_not_move_in_plan(laps):
    """markings.Paint (and road_age, which inherits it) reads its heights from the road mesh: on a banked row the paint
    lies on the tilted plane, and its plan position is the same as with the switch off."""
    import markings
    off, _, syn, *_ = laps

    class SC:
        pass

    def paint(g):
        sc = SC()
        sl = slice(32100, 32400)
        sc.st, sc.half, sc.pe, sc.pn = g["st"][sl], g["half"][sl], g["pe"][sl], g["pn"][sl]
        sc.le, sc.ln = g["le"][sl], g["ln"][sl]
        sc.te, sc.tn = sc.ln, -sc.le

        class Su:
            off2, Z = g["off2"][sl], g["Z"][sl]
        return markings.Paint(sc, None, Su, lambda e, n, z: (e, n, z), {}), sl
    p_on, sl = paint(syn)
    p_off, _ = paint(off)
    k = int(np.argmin(np.abs(syn["s_map"][sl] - 32241)))
    h = float(syn["half"][sl][k])
    for o in (h - 0.15, 0.0, -(h - 0.15)):                       # edge line left, centre line, edge line right
        e1, n1, z1 = p_on.pt(k, o)
        e0, n0, z0 = p_off.pt(k, o)
        assert (e1, n1) == (e0, n0)
        zc = float(syn["zc"][sl][k])
        expect = rc.section_heights(zc, float(syn["tilt"][sl][k]), float(syn["crown"][sl][k]), h, o)
        assert z1 - p_on.c["lift_m"] == pytest.approx(expect, abs=2e-3)


@needs_dem
def test_surface_sampler_follows_the_tilt(laps):
    """scenery.Surface (signs, dressing, landmarks, kerbs, furniture: everything placed by surface(e, n)) on the road."""
    from scenery import Surface
    _, _, syn, *_ = laps
    sl = slice(32000, 32500)
    te, tn = syn["ln"][sl], -syn["le"][sl]
    su = Surface(syn["pe"][sl], syn["pn"][sl], te, tn, syn["off2"][sl], syn["Z"][sl], None)
    su.terrain = lambda e, n: np.full(len(np.atleast_1d(e)), np.nan)
    k = int(np.argmin(np.abs(syn["s_map"][sl] - 32241)))
    h = float(syn["half"][sl][k])
    for o in (h * 0.9, -h * 0.9):
        e = syn["pe"][sl][k] + syn["le"][sl][k] * o
        n = syn["pn"][sl][k] + syn["ln"][sl][k] * o
        z = float(su(e, n)[0])
        assert z == pytest.approx(rc.section_heights(float(syn["zc"][sl][k]), 0.04, 0.0, h, o), abs=3e-3)


# ----------------------------------------------------------------------------- the .aiw on a synthetic lap
def circle_lap(tmp_path, tilt_pct, crown_pct, columns=True):
    R, nrow = 400.0, 2513
    lap = 2 * math.pi * R
    work = tmp_path / "work"
    (work / "build/lap").mkdir(parents=True, exist_ok=True)
    (work / "data").mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(nrow + 1):
        a = 2 * math.pi * (i % nrow) / nrow
        r = {"station_m": f"{lap * i / nrow:.2f}", "x_east": f"{R * math.cos(a):.3f}", "y_north": f"{R * math.sin(a):.3f}",
             "z_up": f"{2.0 * math.sin(a):.3f}", "heading_deg": f"{math.degrees(a + math.pi / 2) % 360:.2f}",
             "height_asl_m": "50.00", "width_m": "7.00", "map_station_m": f"{lap * i / nrow:.2f}"}
        if columns:
            r["tilt_pct"], r["crown_pct"] = f"{tilt_pct:.3f}", f"{crown_pct:.3f}"
        rows.append(r)
    with (work / "build/lap/centreline.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    info = {"closed_lap": True, "length_m": round(lap, 1), "finish_m": round(lap - 150, 1),
            "pit": {"side": "left", "from_m": -220.0, "length_m": 310, "width_m": 14.0}}
    (work / "build/lap/build_info.yaml").write_text(yaml.safe_dump(info))
    return work


def write_aiw(tmp_path, work, plane_on, strip_on=False):
    import aiw
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text())
    cfg["workdir"] = str(work)
    cfg["road"]["crossfall_table"] = plane_on
    cfg["road"]["pit_spots_on_plane"] = strip_on
    cfg["data"]["station_reference"] = None
    pit = cfg["sections"]["lap"]["pit"]
    pit["exit_lane"] = {**(pit.get("exit_lane") or {}), "enabled": False}
    pit["width_m"] = 14.0
    cp = tmp_path / f"course_{plane_on}_{strip_on}.yaml"
    cp.write_text(yaml.safe_dump(cfg, sort_keys=False))
    aiw._MEMO.clear()
    target = tmp_path / f"lap_{plane_on}_{strip_on}.aiw"
    aiw.main("lap", str(cp), opts={"spacing": 25.0}, dest=target, quiet=True)   # 25 m waypoints: a quicker racing line
    aiw._MEMO.clear()
    return target.read_text().splitlines()


def spots(lines, key):
    return [tuple(map(float, re.findall(r"-?\d+\.\d+", ln))) for ln in lines if ln.startswith(key + "=")]


def test_aiw_on_the_true_plane(tmp_path):
    work = circle_lap(tmp_path, tilt_pct=4.0, crown_pct=0.0)
    on = write_aiw(tmp_path, work, True)
    off = write_aiw(tmp_path, work, False)
    rows = list(csv.DictReader((work / "build/lap/centreline.csv").open()))
    X = np.array([float(r["x_east"]) for r in rows])
    Y = np.array([float(r["y_north"]) for r in rows])
    Zc = np.array([float(r["z_up"]) for r in rows])

    def surface(x, z_north):                                     # the true plane: tilt 4 %, no crown
        i = int(np.argmin(np.hypot(X - x, Y - z_north)))
        o_left = -(np.hypot(x, z_north) - 400.0)                 # the circle runs anticlockwise: left is inward
        return Zc[i] + 0.04 * np.clip(o_left, -(3.5 + 2.0), 3.5 + 2.0)

    grid_on, grid_off = spots(on, "Pos"), spots(off, "Pos")
    assert len(grid_on) == len(grid_off) > 0
    for (x, y, z), (x0, y0, z0) in zip(grid_on, grid_off):
        assert (x, z) == (x0, z0)                                # nothing moves in plan
        assert y == pytest.approx(surface(x, z), abs=0.01)
    assert max(abs(a[1] - b[1]) for a, b in zip(grid_on, grid_off)) > 0.05      # the off writer ignores the tilt
    for x, y, z in spots(on, "PitPos"):
        assert y == pytest.approx(surface(x, z), abs=0.01)
    # wp_normal leans with the bank on the lap waypoints; the centre-line wp_pos do not move
    pos_on, pos_off = spots(on, "wp_pos"), spots(off, "wp_pos")
    perp, nrm = spots(on, "wp_perp"), spots(on, "wp_normal")
    nrm_off = spots(off, "wp_normal")
    n_lap = int(re.search(r"(\d+)", next(ln for ln in on if ln.startswith("number_waypoints"))).group(1))
    lap_wp = [i for i, ln in enumerate([ln for ln in on if ln.startswith("wp_branchID")]) if ln == "wp_branchID=(0)"]
    assert lap_wp and len(lap_wp) < n_lap
    for i in lap_wp[:50]:
        assert pos_on[i] == pos_off[i]
        n_, p_ = np.array(nrm[i]), np.array(perp[i])
        assert float(n_ @ p_) / n_[1] == pytest.approx(0.04, abs=2e-4)
        assert float(np.array(nrm_off[i]) @ p_) == pytest.approx(0.0, abs=2e-4)


def test_aiw_off_and_without_columns_is_the_old_writer(tmp_path):
    w1 = circle_lap(tmp_path / "a", tilt_pct=4.0, crown_pct=0.0, columns=True)
    w2 = circle_lap(tmp_path / "b", tilt_pct=0.0, crown_pct=0.0, columns=False)
    a = write_aiw(tmp_path / "a", w1, False)
    b = write_aiw(tmp_path / "b", w2, True)                      # switch on, but a centreline without the columns
    c = write_aiw(tmp_path / "b", w2, False)
    assert a == c and b == c


@needs_dem
def test_lap_film_switch_off_drops_film_rows(laps):
    off, _, syn, *_, nofilm = laps
    i = int(np.argmin(np.abs(syn["s_map"] - 2634)))              # the synthetic film left-hander
    assert syn["tilt"][i] != off["tilt"][i]
    assert nofilm["tilt"][i] == off["tilt"][i] and np.array_equal(nofilm["Z"][i], off["Z"][i])
    j = int(np.argmin(np.abs(syn["s_map"] - 32241)))             # the measured row still acts
    assert nofilm["tilt"][j] == pytest.approx(syn["tilt"][j])


# ----------------------------------------------------------------------------- review findings, 15 Dec
def test_pit_spots_on_plane_is_its_own_switch(tmp_path):
    """Review finding: the pit-spot height fix was tied to crossfall_table. With road.pit_spots_on_plane and the
    crossfall off, pit and garage spots sit on the plain crowned strip at their own offset (as the mesh is built);
    with it false they are at the road-edge height, as 0.35.1; the crossfall switch alone changes nothing there."""
    work = circle_lap(tmp_path, tilt_pct=0.0, crown_pct=2.5)
    old = write_aiw(tmp_path, work, False, strip_on=False)
    new = write_aiw(tmp_path, work, False, strip_on=True)
    rows = list(csv.DictReader((work / "build/lap/centreline.csv").open()))
    X = np.array([float(r["x_east"]) for r in rows])
    Y = np.array([float(r["y_north"]) for r in rows])
    Zc = np.array([float(r["z_up"]) for r in rows])

    def crown_at(x, z_north):
        i = int(np.argmin(np.hypot(X - x, Y - z_north)))
        return Zc[i] - 0.025 * abs(np.hypot(x, z_north) - 400.0)

    def edge_at(x, z_north):
        i = int(np.argmin(np.hypot(X - x, Y - z_north)))
        return Zc[i] - 0.025 * 3.5

    for key in ("PitPos",):
        p_new, p_old = spots(new, key), spots(old, key)
        assert len(p_new) == len(p_old) > 0
        for (x, y, z), (x0, y0, z0) in zip(p_new, p_old):
            assert (x, z) == (x0, z0)
            assert y == pytest.approx(crown_at(x, z), abs=0.01)          # on the strip
            assert y0 == pytest.approx(edge_at(x0, z0), abs=0.01)        # 0.35.1: the road-edge height
            assert y0 - y > 0.05
    g_new = spots(new, "GarPos")                                 # GarPos=(index,x,y,z): the index has no decimals
    assert g_new and all(y == pytest.approx(crown_at(x, z), abs=0.01) for x, y, z in g_new)
    # the plane switch on top of the strip switch moves no pit spot on an untilted road
    both = write_aiw(tmp_path, circle_lap(tmp_path / "c", tilt_pct=0.0, crown_pct=2.5), True, strip_on=True)
    assert np.allclose(np.array(spots(both, "PitPos")), np.array(spots(new, "PitPos")), atol=2e-3)


def test_guide_tilt_flip_is_rate_limited():
    """Review finding: where the bend under a guide row changes hand, tilt x tanh(curvature x 300 m) flipped by 5.4 % in
    4 m at the Quarterbridge exit. limit_rate (road.guide_tilt_rate_limit) turns it into a ramp through zero and never
    raises a peak."""
    s = np.arange(0.0, 200.0, 1.0)
    k = np.where(s < 100, 1 / 150.0, -1 / 150.0)
    k = np.convolve(k, np.ones(4) / 4, mode="same")
    t = 0.03 * np.tanh(k * 300.0) * (s > 20) * (s < 180)
    lim = rc.limit_rate(t, 0.0015, False)
    assert np.abs(np.diff(t)).max() > 0.01
    assert np.abs(np.diff(lim)).max() <= 0.0015 + 1e-12
    assert (np.abs(lim) <= np.abs(t) + 1e-12).all() and (np.sign(lim) * np.sign(t) >= 0).all()
    assert np.abs(lim[50]) == pytest.approx(np.abs(t[50]))         # away from the flip the tilt is kept


@needs_dem
def test_lap_guide_tilt_rate_limit_switch(monkeypatch):
    """The whole lap, crossfall table off: with road.guide_tilt_rate_limit the tilt changes by at most 0.15 %/m; without
    it the Quarterbridge exit flips at over 2 %/m, as 0.35.1. The centre line and plan never move."""
    import build_track
    track = build_track.track_settings(ROOT)
    track["camber"]["guide_rows"] = "all"                        # off in the model since 17 Dec; the limit is tested on them
    monkeypatch.setattr(build_track, "track_settings", lambda root: track)
    lim, _ = lap_profile({"crossfall_table": False, "guide_tilt_rate_limit": True})
    old, _ = lap_profile({"crossfall_table": False, "guide_tilt_rate_limit": False})
    step = float(np.median(np.diff(lim["st"])))
    r_lim = np.abs(np.diff(lim["tilt"])) / step
    r_old = np.abs(np.diff(old["tilt"])) / step
    assert r_lim.max() <= 0.0015 + 1e-9
    qb = (old["s_map"][:-1] > 1955) & (old["s_map"][:-1] < 1990)
    assert r_old[qb].max() > 0.02
    assert np.array_equal(lim["zc"], old["zc"]) and np.array_equal(lim["E"], old["E"]) and np.array_equal(lim["N"], old["N"])
    assert (np.abs(lim["tilt"]) <= np.abs(old["tilt"]) + 1e-12).all()
