"""tools/fps_report.py and windows/fps.py's PresentMon reader, on small synthetic files (no real captures).

Two minutes of driving at 50 m/s: the first minute at 8 ms a frame (125 fps on the test PC, PASS for 60 on a 3080),
the second at 12 ms (83 fps, SHORT), after 20 s in the menus that must be left out."""
import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "windows"))
import fps  # noqa: E402
import fps_report  # noqa: E402

T0 = datetime(2026, 12, 15, 20, 0, 0)


def _frames():
    """[(datetime, ms)]: 20 s of menu at 5 ms, then 60 s at 8 ms, then 60 s at 12 ms."""
    out, t = [], 0.0
    for until, ms in ((20.0, 5.0), (80.0, 8.0), (140.0, 12.0)):
        while t < until:
            t += ms / 1000
            out.append((T0 + timedelta(seconds=t), ms))
    return out


def write_presentmon(path: Path, v1=False):
    tcol, fcol = ("TimeInDateTime", "msBetweenPresents") if v1 else ("CPUStartDateTime", "MsBetweenPresents")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Application", "ProcessID", "SwapChainAddress", "PresentRuntime", tcol, fcol])
        for i, (t, ms) in enumerate(_frames()):
            w.writerow(["rFactor2 Mod Mode.exe", 4242, "0x1", "DXGI", t.strftime("%Y-%m-%d %H:%M:%S.%f") + "000", ms])
            if i % 50 == 0:                                       # another program's frames: ignored
                w.writerow(["Discord.exe", 77, "0x9", "DXGI", t.strftime("%Y-%m-%d %H:%M:%S.%f"), 1.0])


def write_state(path: Path):
    """The lap logger, twice a second: in the car from 20 s, 50 m/s from the timing line."""
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "track", "track_len", "session", "et", "vehicles", "phase", "yellow", "start_light",
                    "red_lights", "realtime", "lapdist"])
        for k in range(0, 2 * 141):
            s = k / 2
            car = s >= 20
            w.writerow([(T0 + timedelta(seconds=s)).strftime("%H:%M:%S.%f")[:-3], "Snaefell Mountain Course", 60822.7,
                        10, s, 1, 5, 0, 0, 0, car, (s - 20) * 50 if car else ""])


@pytest.fixture
def run(tmp_path):
    cap = tmp_path / "fps_full_20261215_2000"
    cap.mkdir()
    write_presentmon(cap / "presentmon.csv")
    st = tmp_path / "rf2_state_20261215_2000.csv"
    write_state(st)
    return cap, st


def test_reader_takes_v1_and_v2_columns(tmp_path):
    for v1 in (False, True):
        p = tmp_path / f"pm_{v1}.csv"
        write_presentmon(p, v1=v1)
        ft, ms = fps.read_presentmon(p)
        assert len(ft) == len(_frames())                      # Discord's rows left out
        assert set(ms) == {5.0, 8.0, 12.0}
        assert ft[0] == pytest.approx((T0 + timedelta(seconds=0.005)).timestamp(), abs=1e-3)


def test_reader_names_missing_columns(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("Application,ProcessID,SwapChainAddress,TimeInSeconds,MsBetweenPresents\nx,1,0x1,0.1,8\n")
    with pytest.raises(SystemExit, match="date_time"):
        fps.read_presentmon(p)


def test_by_km_and_verdicts(run):
    cap, st = run
    r = fps_report.analyse_run("Full", cap / "presentmon.csv", st, bin_m=1000, use_stations=False)
    assert r["unit"] == "km" and r["basis"] == "lap distance"
    rows = {x["from_"]: x for x in r["rows"]}
    assert sorted(rows) == [0, 1, 2, 3, 4, 5]                 # 120 s at 50 m/s = 6 km
    assert rows[0]["verdict"] == "PASS"     # km 0 also takes up to 1.5 s of menu frames next to the first in-car row
    for k in (1, 2):
        assert rows[k]["avg_fps"] == pytest.approx(125, abs=1)
        assert rows[k]["low1_fps"] == pytest.approx(125, abs=1)
        assert rows[k]["verdict"] == "PASS"
        assert rows[k]["rig_low1_lo"] == pytest.approx(125 * 60 / 110, abs=0.2)   # ESTIMATED 3080 range
        assert rows[k]["rig_low1_hi"] == pytest.approx(125 * 60 / 100, abs=0.2)
    for k in (4, 5):
        assert rows[k]["low1_fps"] == pytest.approx(83.3, abs=0.5)
        assert rows[k]["verdict"] == "SHORT"
    # the menu (20 s of 5 ms frames, 4,000) is left out but for the join's 1.5 s edge (windows/fps.py join)
    assert r["whole"]["frames"] == pytest.approx(60 / 0.008 + 60 / 0.012, rel=0.03)
    text = fps_report.render([r])
    assert "ESTIMATED" in text and "**SHORT**" in text


def test_marginal_band():
    assert fps_report.verdict(105) == "MARGINAL"
    assert fps_report.verdict(111) == "PASS"
    assert fps_report.verdict(99) == "SHORT"
    assert fps_report.verdict(230) == "PASS 120"
    assert fps_report.verdict(219) == "PASS"


def test_no_lap_trace_reports_by_minute(run, tmp_path, monkeypatch):
    cap, _st = run
    monkeypatch.setattr(fps_report, "find_state", lambda ft, logs_dir=None: None)
    r = fps_report.analyse_run("Full", cap / "presentmon.csv", None)
    assert r["unit"] == "min" and len(r["rows"]) == 3
    assert any("no lap trace" in n for n in r["notes"])


def test_finds_the_log_that_covers_the_frames(run, tmp_path):
    cap, st = run
    other = tmp_path / "rf2_state_20261214_2000.csv"          # the night before: no overlap
    other.write_text(st.read_text())
    ft, _ = fps.read_presentmon(cap / "presentmon.csv")
    assert fps_report.find_state(ft, tmp_path) == st


def test_command_line_two_runs(run, tmp_path):
    cap, st = run
    cap2 = tmp_path / "fps_high"
    cap2.mkdir()
    write_presentmon(cap2 / "presentmon.csv")
    out = tmp_path / "report"
    # one --state is refused with two runs; with one run it is used
    with pytest.raises(SystemExit):
        fps_report.main([f"Full={cap}", f"High={cap2}", "--state", str(st)])
    assert fps_report.main([f"Full={cap}", "--state", str(st), "--out", str(out), "--no-stations"]) == 0
    text = (out / "fps_report.md").read_text(encoding="utf-8")
    assert "| Full |" in text and (out / "fps_by_km_Full.csv").exists()
