import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import import_gpx  # noqa: E402

GPX = """<?xml version="1.0"?><gpx xmlns="http://www.topografix.com/GPX/1/1"><trk><trkseg>
<trkpt lat="54.1600" lon="-4.5600"><ele>40.0</ele><time>2026-06-01T08:00:00Z</time></trkpt>
<trkpt lat="54.1601" lon="-4.5600"><ele>40.5</ele><time>2026-06-01T08:00:01Z</time></trkpt>
<trkpt lat="54.1602" lon="-4.5600"><ele>41.0</ele><time>2026-06-01T08:00:02Z</time></trkpt>
</trkseg></trk></gpx>"""


def test_import(tmp_path):
    f = tmp_path / "ride.gpx"
    f.write_text(GPX)
    import_gpx.main([str(f), "--out", str(tmp_path / "drives")])
    t = pd.read_csv(tmp_path / "drives/gpx_ride/track.csv")
    assert len(t) == 3
    assert t["h_ellipsoid_m"].iloc[0] == 40.0 + import_gpx.GEOID_SEPARATION_M
    assert (t["t_ns"].diff().dropna() == 1_000_000_000).all()
    assert 10 < t["speed_mps"].iloc[1] < 12  # 0.0001 deg of latitude is about 11 m
