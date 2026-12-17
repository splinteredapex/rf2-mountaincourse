"""Measured road shape (17 Dec 2026): tools/car_run_shape.py, the shape fuse, measured events and banked bends."""
import csv, sys
from pathlib import Path
import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
for d in ("pipeline", "tools"):
    sys.path.insert(0, str(ROOT / d))
import build_track  # noqa: E402
import car_run_shape as shape  # noqa: E402
import crossfall_table  # noqa: E402
import fuse_drives  # noqa: E402
import road_crossfall  # noqa: E402

STEP = 2.0


def curvature(z):
    return np.gradient(np.gradient(z, STEP), STEP)


def test_shape_profile_finds_a_crest_the_heights_blur():
    s = np.arange(0, 6000, STEP)
    hill = 20 * np.sin(2 * np.pi * s / 3000)
    crest = 0.6 * np.exp(-0.5 * ((s - 3000) / 15) ** 2)
    rng = np.random.default_rng(1)
    blurred = fuse_drives.gaussian_filter1d(crest, 45 / STEP)               # what a pressure height keeps of it
    heights = hill + blurred + rng.normal(0, 0.3, len(s))
    assert blurred.max() < 0.2
    z, share = fuse_drives.shape_profile(heights, curvature(hill + crest), STEP)
    d = z - hill
    i = len(s) // 2
    assert share.min() > 0.9
    assert (d[i] - (d[i - 40] + d[i + 40]) / 2) == pytest.approx(0.6, abs=0.2)
    assert np.sqrt(np.mean((d - crest)[200:-200] ** 2)) < 0.15           # the hills stay the heights' own


def test_shape_profile_without_curvature_is_the_smoothed_heights():
    s = np.arange(0, 4000, STEP)
    hill = 15 * np.sin(2 * np.pi * s / 2000)
    z, share = fuse_drives.shape_profile(hill, np.full(len(s), np.nan), STEP)
    assert share.max() == 0.0
    assert np.abs(z - hill)[200:-200].max() < 0.05


def test_line_up_finds_the_offset_and_move_takes_it_out():
    rng = np.random.default_rng(2)
    k = shape.nan_lowpass(rng.normal(0, 1, 3000), 5)
    d = shape.line_up(k, shape.move(k, np.full(len(k), -8.0)))
    assert np.median(d) == pytest.approx(8.0, abs=2.0)
    assert np.isnan(shape.move(np.array([1.0, np.nan, 3.0, 4.0]), np.zeros(4))[1])


def test_pass_curvature_recovers_a_dip_at_any_speed():
    s = np.arange(0, 2000, 0.25)
    k_true = 2e-3 * np.exp(-0.5 * ((s - 1000) / 20) ** 2)
    for v in (12.0, 25.0):
        rows, k, ok = shape.pass_curvature(s, np.full(len(s), v), shape.cx.G + v ** 2 * k_true, 2000)
        assert k[ok].max() - np.median(k[ok]) == pytest.approx(2e-3, rel=0.05)
        assert rows[ok][np.argmax(k[ok])] * STEP == pytest.approx(1000, abs=4)


def test_car_pass_settings_per_file_and_weight(tmp_path):
    (tmp_path / "data").mkdir()
    s = np.arange(100, 900, 2.0)
    for name in ("car_profile_a", "car_profile_b"):
        with (tmp_path / f"data/{name}.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["pass", "direction", "station_m", "h_baro_m", "speed_mps"])
            w.writerows([1, "race", x, 50 + 0.01 * 400, 20.0] for x in s)
    cfg = {**fuse_drives.DRIVE_DEFAULTS, "car_runs": {"baro_speed_k": 0.01, "lag_s": 0.0, "weight": 2.0,
                                                      "per_file": {"car_profile_b": {"baro_speed_k": 0.0}}}}
    got = list(fuse_drives.car_passes(tmp_path, np.arange(0, 1000, 2.0), cfg))
    assert [w for _, w, _ in got] == [2.0, 2.0]
    assert np.nanmedian(got[0][2]) == pytest.approx(50.0, abs=0.01)
    assert np.nanmedian(got[1][2]) == pytest.approx(54.0, abs=0.01)


def test_shaped_profile_is_recognised(tmp_path):
    p = tmp_path / "p.csv"
    p.write_text("station_m,height_m,n_passes,spread_m\n0,1,1,\n")
    assert not build_track.profile_is_shaped(p)
    p.write_text("station_m,height_m,n_passes,spread_m,shaped\n0,1,1,,1.00\n")
    assert build_track.profile_is_shaped(p)


def test_measured_events_replace_the_guesses():
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["elevation"]
    files = [ROOT / "data" / f for f in ("road_events.csv", "pace_events.csv", "film_jumps.csv")]
    new = ROOT / cfg["measured_events"]
    names = {r["corner"] for f in files for r in csv.DictReader(f.open(encoding="utf-8"))}
    rows = list(csv.DictReader(new.open(encoding="utf-8")))
    assert all(r["corner"] in names or r["corner"].startswith("Measured rough ") for r in rows)
    s = np.arange(0, 60800, 1.0)
    speed, flat = np.full(len(s), 60.0), np.zeros(len(s))
    built = []
    dz, surface, _ = build_track.road_events(s, files + [new], cfg, speed=speed, zc=flat, report=built)
    at = {b["corner"]: b for b in built}
    for corner in ("Doran's Bend dip", "Ballagarey", "Black Dub", "Ballacrye", "Bottom of Barregarrow"):
        assert at[corner]["height_built_m"] == 0.0
    assert at["Ballaugh Bridge"]["height_built_m"] > 0.3
    # Chris, 17 Dec: measurement over driver notes. Nothing a guide alone names may shape a road the car has measured.
    short = {c for c, b in at.items() if b["height_built_m"] > 0}
    assert short == {r["corner"] for r in rows if r["event"] != "bumpy_section" and float(r["amp_m_guess"]) > 0}
    assert np.abs(dz[13600:13800]).max() == 0.0
    assert (surface[40100:40600] != "tarmac_bumpy").all()                # Waterworks: measured smooth
    assert (surface[20850:21150] == "tarmac_bumpy").all()


def test_only_measured_guide_cambers_act():
    cam = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))["camber"]
    assert cam["guide_rows"] == ["Selborne Drive"]                        # measured 13 Dec in the guide's direction


def test_bend_rows_bank_into_the_bend_and_have_their_own_switch(tmp_path):
    bends = list(csv.DictReader((ROOT / "data/crossfall_bends_20261216.csv").open(encoding="utf-8")))
    line = crossfall_table.course_line()
    for b in bends:
        mid = np.linspace(float(b["from_m"]), float(b["to_m"]), 9)[2:-2]
        k, _ = crossfall_table.curvature_at(mid, line)
        assert np.sign(float(b["tilt_pct"])) == -np.sign(k[np.argmax(np.abs(k))]), b
    rows = crossfall_table.bend_rows(bends)
    for b in bends:                                                       # nothing outside the bend, no step at its ends
        q = [float(r["tilt_pct"]) for r in rows if float(b["from_m"]) <= float(r["map_station_m"]) <= float(b["to_m"])]
        assert q[0] == q[-1] == 0.0 and max(map(abs, q)) <= abs(float(b["tilt_pct"]))
    on, _ = road_crossfall.load_table(ROOT / "data/crossfall.csv", {"measured": True, "bends": True, "guide": True})
    off, _ = road_crossfall.load_table(ROOT / "data/crossfall.csv", {"measured": True, "bends": False, "guide": True})
    assert len(on) == sum(r["status"] == "use" for r in rows) > 0 and not off
