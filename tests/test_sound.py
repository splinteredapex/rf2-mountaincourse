import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import sound  # noqa: E402
import soundgen  # noqa: E402
import cameras  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/sound.yaml").read_text())


def straight(length=1000.0, asl=100.0):
    st = np.arange(0.0, length + 1, 1.0)
    c = dict(station_m=st, x_east=st.copy(), y_north=np.zeros_like(st), z_up=np.zeros_like(st),
             height_asl_m=np.full_like(st, asl), width_m=np.full_like(st, 7.0), map_station_m=st.copy())
    c["te"], c["tn"] = np.ones_like(st), np.zeros_like(st)
    c["le"], c["ln"] = np.zeros_like(st), np.ones_like(st)       # left of travel (east) is north
    return c


def wall(x0, x1, y, h, step=1.0):
    x = np.arange(x0, x1, step)
    return np.c_[np.r_[x, x], np.full(2 * len(x), y), np.r_[np.zeros_like(x), np.full_like(x, h)]]


def test_village_both_sides_beats_one_wall_and_open():
    c = straight()
    groups = {"Walls": np.vstack([wall(100, 300, 6.0, 3.0), wall(100, 300, -6.0, 3.0), wall(500, 700, 6.0, 3.0)])}
    z = sound.analyse(c, groups, CFG["reverb"], 5.0)
    lvl = lambda s: z["level"][int(s / 5)]
    assert z["cls"][40] == "village" and z["cls"][120] == "one_wall" and z["cls"][180] == "open"
    assert lvl(200) > lvl(600) > lvl(900) + 0.15
    assert lvl(900) < 0.05


def test_far_or_low_surfaces_do_not_count():
    c = straight()
    groups = {"Walls": np.vstack([wall(100, 300, 40.0, 5.0), wall(400, 600, 6.0, 0.8)])}
    z = sound.analyse(c, groups, CFG["reverb"], 5.0)
    assert z["level"].max() < 0.01


def test_canopy_and_footbridge():
    c = straight()
    crowns = np.c_[np.arange(300, 500, 2.0), np.full(100, 5.0), np.full(100, 9.0)]
    lm = [dict(type="footbridge", station_m="800", measured="map")]
    z = sound.analyse(c, {"Trees": crowns}, CFG["reverb"], 5.0, lm)
    assert z["cls"][80] == "woods" and z["canopy"][80] > 0.8
    assert z["cls"][160] == "overhead"


def test_emitters_follow_height_canopy_and_spots():
    c = straight(3000, asl=380)
    crowns = np.c_[np.arange(1500, 2000, 2.0), np.full(250, 5.0), np.full(250, 9.0)]
    z = sound.analyse(c, {"Trees": crowns}, CFG["reverb"], 5.0)
    em = sound.emitters(c, z, {}, CFG["emitters"], [("Spot", 2500.0, "L", 90.0, 1.0, "test")])
    kinds = {r["kind"] for r in em}
    assert {"wind", "birds", "crowd"} <= kinds
    assert all(not (1500 <= r["station_m"] <= 2000) for r in em if r["kind"] == "wind")   # no wind under trees
    assert all(r["offset_m"] > 0 for r in em if r["kind"] == "crowd")                        # left side only


def test_cam_blocks(tmp_path):
    p = tmp_path / "ambient_sounds.csv"
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "volume", "a1", "a2", "a3", "x_east", "y_north", "z_up"])
        w.writeheader()
        w.writerow(dict(file="SMC_amb_wind.wav", volume=0.5, a1=0.75, a2=3, a3=0.022, x_east=10, y_north=20, z_up=30))
    b = cameras.ambient_blocks(p)[0]
    assert b.startswith("AMBIENTSOUND=generic\n{")
    assert "FILE=SMC_amb_wind.wav" in b and "POSITION=(10.000000, 30.000000, 20.000000)" in b   # east, up, north
    assert "ATTENUATION=(0.500000, 0.750000, 3.000000, 0.022000)" in b


def test_loops_are_seamless_and_levelled():
    for kind in ("wind", "stream", "birds_a"):
        y = soundgen.make(kind, 4.0, 1, -22.0)
        assert abs(20 * np.log10(np.sqrt(np.mean(y ** 2))) + 22) < 1.5
        step = np.abs(np.diff(y)).mean()
        assert abs(y[0] - y[-1]) < 8 * step + 1e-3
        assert np.abs(y).max() <= 0.9
