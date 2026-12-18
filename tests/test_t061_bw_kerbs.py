"""T-061 (18 Dec 2026): black-and-white painted kerbs at Signpost Corner and Parliament Square (review-v0.38.0 section 5,
plan 9). Raised kerb_painted rows in data/roadside_reference.csv behind scenery.junction_bw_kerbs; on a pavement the
blocks are the corridor's own raised kerb, and a run is split at a junction mouth (scenery.painted_kerb_on_pavement_kerb).
The road's line, heights and paint are not touched."""
import csv
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import scenery  # noqa: E402
import street_furniture as sf  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def _rows():
    with open(ROOT / "data/roadside_reference.csv", encoding="utf-8", newline="") as fh:
        return [r for r in csv.DictReader(fh) if r.get("switch") == "junction_bw_kerbs"]


def test_switches_on_and_documented():
    sc = CFG["scenery"]
    assert sc["junction_bw_kerbs"] is True
    assert sc["painted_kerb_on_pavement_kerb"] is True
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    for key in ("junction_bw_kerbs", "painted_kerb_on_pavement_kerb"):
        block = text[text.index(f"  # {key}:"):text.index(f"\n  {key}: true")]
        assert "false =" in block


def test_rows_where_the_films_show_them():
    rows = _rows()
    assert len(rows) == 3
    got = {(r["side"], int(float(r["station_from_m"]) // 1000)) for r in rows}
    assert got == {("R", 58), ("R", 38), ("L", 38)}
    for r in rows:
        assert r["feature"] == "kerb_painted" and r["continuity"] == "continuous"
        assert "SEEN" in r["notes"] and "ESTIMATED" in r["notes"] and "T-061" in r["notes"]
        a, b = float(r["station_from_m"]), float(r["station_to_m"])
        assert 20 <= b - a <= 150
    sign = next(r for r in rows if float(r["station_from_m"]) > 50000)
    assert 58840 <= float(sign["station_from_m"]) < 58901 < float(sign["station_to_m"]) <= 58960   # round the apex
    swan = next(r for r in rows if r["side"] == "R" and float(r["station_from_m"]) < 50000)
    assert float(swan["station_from_m"]) < 38144 < float(swan["station_to_m"])                  # round the Swan's corner
    assert sign["race_only"] == "1"           # the 2022 car film (April) shows Signpost's kerb plain


def test_painted_kerb_top_per_point(monkeypatch):
    calls = []
    monkeypatch.setattr(sf, "_abox", lambda lay, kind, look, x, y, z, P, sx, sy, sz, hd, **kw: calls.append((look, z, sz)))
    d = np.c_[np.arange(0.0, 6.0), np.zeros(6)]
    sf.painted_kerb(None, d, np.zeros(6), None)
    assert [c[0] for c in calls[:2]] == ["steel_white", "trim_black"]
    assert all(abs(c[1] + 0.1) < 1e-9 and abs(c[2] - 0.25) < 1e-9 for c in calls)      # as before T-061
    calls.clear()
    sf.painted_kerb(None, d, np.zeros(6), None, top=np.full(6, 0.135))
    assert all(abs(c[2] - 0.235) < 1e-9 for c in calls)


def _fake(n=20, mouth=(8, 11), pav=True):
    junc = np.zeros((n, 2), bool)
    junc[mouth[0]:mouth[1], 1] = True
    return SimpleNamespace(
        junc=junc, pav=np.full((n, 2), pav), half=np.full(n, 3.0), pe=np.arange(float(n)), pn=np.zeros(n),
        le=np.zeros(n), ln=np.ones(n), c={"kerb_height_m": 0.12}, stats={})


def test_runs_split_at_mouths_and_sit_on_the_kerb(monkeypatch):
    calls = []
    monkeypatch.setattr(sf, "painted_kerb", lambda lay, d, z, P, top=0.15, **kw: calls.append((d.copy(), np.array(z), np.array(top))))
    fake = _fake()
    surface = lambda e, n: np.where(np.abs(np.asarray(n)) > 3.0, 0.12, 0.0)   # road at 0, kerb top 0.12 beyond the edge
    scenery.Scenery._painted_kerb_runs(fake, None, np.arange(20), 1, -1.0, surface, None)
    assert len(calls) == 2                                          # either side of the mouth
    assert fake.stats["painted_kerb_mouth_rows_skipped"] == 3
    for d, z, top in calls:
        assert np.allclose(d[:, 1], -3.075)                         # over the kerb's face, from the road's edge
        assert np.allclose(z, 0.0) and np.allclose(top, 0.135)      # from the road's edge, just above the kerb top
    assert fake.stats["painted_kerb_on_pavement_m"] == 17


def test_runs_without_pavement_as_before(monkeypatch):
    calls = []
    monkeypatch.setattr(sf, "painted_kerb", lambda lay, d, z, P, top=0.15, **kw: calls.append((d.copy(), np.array(top))))
    fake = _fake(mouth=(0, 0), pav=False)
    scenery.Scenery._painted_kerb_runs(fake, None, np.arange(20), 0, 1.0, lambda e, n: np.zeros(len(e)), None)
    assert len(calls) == 1
    d, top = calls[0]
    assert np.allclose(d[:, 1], 3.1) and np.allclose(top, 0.15)
