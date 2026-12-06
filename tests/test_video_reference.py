import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import video_reference as vr


def test_speed_model_is_monotonic_and_plausible():
    s, t = vr.speed_model(vr.load_course())
    assert np.all(np.diff(t) > 0)
    avg_kmh = s[-1] / t[-1] * 3.6
    assert 100 < avg_kmh < 230


def test_sync_hits_anchors_and_is_monotonic():
    s, t = vr.speed_model(vr.load_course())
    anchors = [(10.0, 0.0), (400.0, 20000.0), (1100.0, 60000.0)]
    f = vr.time_to_station(anchors, s, t)
    for ta, sa in anchors:
        assert abs(f(ta) - sa) < 6          # grid step is 5 m
    st = f(np.linspace(10, 1100, 500))
    assert np.all(np.diff(st) >= 0)
    assert f(5.0) < 1 or np.isnan(f(5.0))       # before the first anchor: extrapolated or off course


def test_single_anchor_run_uses_model_pace():
    s, t = vr.speed_model(vr.load_course())
    f = vr.time_to_station([(100.0, 10000.0)], s, t)
    assert abs(f(100.0) - 10000) < 6
    assert f(110.0) > 10000


def test_place_frames_runs_and_spots():
    import pandas as pd
    course = vr.load_course()
    frames = pd.DataFrame({"part": ["part_00"] * 6 + ["part_01"] * 2, "file": [""] * 8,
                           "t_s": [1, 20, 60, 100, 130, 200, 5, 9]})
    layout = {"runs": [{"id": "a", "part": "part_00.mp4", "from_t": 10, "to_t": 110,
                        "anchors": [{"t": 20, "at": "Start line"}, {"t": 100, "at": "Braddan Bridge"}]}],
              "spots": [{"id": "s", "part": "part_01", "from_t": 0, "to_t": 10, "at": "Crosby", "side": "R"}]}
    fr = vr.place_frames(frames, layout, course)
    assert np.isnan(fr.station_m[0]) and np.isnan(fr.station_m[4])       # outside any run
    assert abs(fr.station_m[1]) < 6 and abs(fr.station_m[3] - 2644) < 6
    assert 0 < fr.station_m[2] < 2644
    assert set(fr.loc[6:7, "kind"]) == {"trackside"} and set(fr.loc[6:7, "side"]) == {"R"}
    assert np.allclose(fr.loc[6:7, "station_m"], 7521, atol=1)


def test_landmarks_resolve_in_order():
    lms = vr.landmark_stations(vr.load_course())
    names = [r["name"] for r in lms]
    assert names[0] == "Start line" and names[-1] == "Finish line"
    assert names.index("Ballacraine") < names.index("Kirk Michael") < names.index("Ramsey Hairpin") < names.index("Bungalow")
    assert all(r["snap_m"] <= 150 for r in lms)


def test_reference_checker(tmp_path):
    good = tmp_path / "ok.csv"
    good.write_text(",".join(vr.COLUMNS) + "\n"
                    "2700,2950,L,stone_wall,0.5,1.2,continuous,0,high,412,mossy\n"
                    "2700,2720,R,straw_bales,0.3,,single,1,med,,on the wall\n")
    assert vr.check_reference(good) == []
    bad = tmp_path / "bad.csv"
    bad.write_text(",".join(vr.COLUMNS) + "\n"
                   "2950,2700,X,castle,a,,often,0,sure,,\n"
                   "1,2,L,straw_bales,,,single,0,low,,\n")
    errs = vr.check_reference(bad)
    assert len(errs) >= 7
    assert any("race_only" in e for e in errs)


def test_parse_transcript_formats():
    yt = "0:00\nwelcome aboard\n0:12\nflat out down Bray Hill\n1:02:05\nlast line"
    assert vr.parse_transcript(yt) == [(0, "welcome aboard"), (12, "flat out down Bray Hill"), (3725, "last line")]
    inline = "0:05 into Quarterbridge, first gear\n0:09 hard on the gas"
    assert vr.parse_transcript(inline) == [(5, "into Quarterbridge, first gear"), (9, "hard on the gas")]
    srt = "1\n00:00:03,500 --> 00:00:05,000\nBraddan Bridge\nleft then right\n\n2\n00:00:06,000 --> 00:00:07,000\nUnion Mills"
    assert vr.parse_transcript(srt) == [(3.5, "Braddan Bridge left then right"), (6.0, "Union Mills")]
