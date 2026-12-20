"""T-084: the Mountain's marker posts and wire fences (docs/mountain-edge.md)."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import fence_runs  # noqa: E402
import marker_posts  # noqa: E402


def _scenery():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def test_switches_on_with_their_stretch():
    sc = _scenery()
    mp, mf = sc["mountain_marker_posts"], sc["mountain_one_fence"]
    assert mp["enabled"] is True and mf["enabled"] is True
    assert mp["from_m"] <= 43066 and mp["to_m"] >= 54368
    assert mf["from_m"] <= 40000 and mf["to_m"] >= 56500
    assert 0 < mf["close_gap_m"] <= 60 and mf["double_m"] >= 10


def test_marker_rows_follow_the_films():
    rows = _scenery()["mountain_marker_posts"]["rows"]
    # the rows in a row of posts are on the right; the left has only the short red-band rows by Windy Corner
    right = [r for r in rows if r["side"] == "R"]
    left = [r for r in rows if r["side"] == "L"]
    assert sum(r["to_m"] - r["from_m"] for r in right) > 7000
    assert all(r.get("band") == "red" and r["to_m"] - r["from_m"] <= 300 for r in left)
    assert not any(r["side"] == "B" for r in rows)
    # SEEN spacing 38-60 m; set back 0.5-1.5 m; none at the Mountain Box lay-by or 46.65-49.7 km
    assert all(35 <= r["every_m"] <= 60 and 0.5 <= r["beyond_m"] <= 1.5 for r in right)
    assert not any(r["from_m"] < 46230 < r["to_m"] for r in right)
    assert not any(r["from_m"] < 48000 < r["to_m"] for r in rows)
    assert all(r.get("source") for r in rows)


def test_runs_doubles_and_gaps():
    s = np.arange(0.0, 300.0, 2.0)
    near = np.c_[s, np.full_like(s, 4.0)]                       # a fence 4 m back, 0-300 m
    back = np.c_[s[50:120], np.full(70, 11.5)]                  # a second one 11.5 m back, 100-240 m
    later = np.c_[np.arange(330.0, 400.0, 2.0), np.full(35, 4.2)]   # after a 30 m break
    runs = fence_runs.runs_of(np.vstack([near, back, later]))
    assert len(runs) == 3
    dbl = fence_runs.doubles_of(runs, 15.0)
    assert len(dbl) == 1 and abs(dbl[0][0] - 100) <= 2 and abs(dbl[0][1] - 240) <= 2
    gaps = fence_runs.gaps_of(runs, set(), 1, 60.0)
    assert len(gaps) == 1 and 28 <= gaps[0][1] - gaps[0][0] <= 32 and gaps[0][2] == 0.0
    # a break lined by a wall is not open
    gaps = fence_runs.gaps_of(runs, {(1, c) for c in range(140, 170)}, 1, 60.0)
    assert gaps[0][2] > 0.9
    # the same fence a little ragged is one run, not a double
    rag = np.c_[s, 4.0 + 0.3 * np.sin(s)]
    assert len(fence_runs.runs_of(rag)) == 1 and not fence_runs.doubles_of(fence_runs.runs_of(rag))


def test_post_stats():
    posts = [(1000.0 + 40 * k, "R", 1.0, 1.1) for k in range(20)] + [(1500.0, "L", 1.2, 1.1)]
    st = marker_posts.stats(posts, 0, 2000)
    assert st["R"]["n"] == 20 and st["R"]["spacing_med"] == 40.0 and st["R"]["setback_med"] == 1.0
    assert st["L"]["n"] == 1 and st["L"]["spacing_med"] is None
