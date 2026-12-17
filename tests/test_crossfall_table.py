"""tools/crossfall_table.py: merging, the fixed gates, the film and rule tests, and the committed table."""
import csv
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "pipeline"))
import crossfall_table as ct  # noqa: E402


def _rows(spec):
    return [{"map_station_m": s, "tilt_pct": t, "sigma_pct": sg, "passes": 1, "directions": d, "source": "x"}
            for s, t, sg, d in spec]


def _bin(s, t, sg, d):
    return {"s": s, "tilt": t, "sigma": sg, "dirs": d, "passes": 2, "src": ""}


def test_race_and_reverse_average_cancels_the_crown_assumption():
    # true tilt 1.0, true crown 3.5 against the assumed 2.5: race reads t + (2.5 - c), reverse t + (c - 2.5)
    b = ct.combine_measured([_rows([(105, 1.0 + (2.5 - 3.5), 1.0, "race")]),
                             _rows([(105, 1.0 + (3.5 - 2.5), 1.0, "reverse")])])
    v = b[ct.bin_key(105)]
    assert v["dirs"] == "both" and v["tilt"] == pytest.approx(1.0) and v["sigma"] == pytest.approx(0.5 * np.sqrt(2))


def test_one_way_rows_are_dropped_where_both_ways_exist():
    b = ct.combine_measured([_rows([(5, 2.0, 1.0, "both"), (5, 9.0, 1.0, "reverse")])])
    assert b[0]["dirs"] == "both" and b[0]["tilt"] == pytest.approx(2.0)


def test_inverse_variance_within_a_direction():
    b = ct.combine_measured([_rows([(5, 0.0, 1.0, "reverse")]), _rows([(5, 3.0, 2.0, "reverse")])])
    assert b[0]["tilt"] == pytest.approx(0.6) and b[0]["dirs"] == "reverse"


def _both_block(n, t, sg=0.5, start=1000):
    return {start // 10 + i: _bin(start + 5 + 10 * i, t, sg, "both") for i in range(n)}


def test_gate_both_ways_significant_flat_and_neither():
    bins = _both_block(30, 0.0)
    bins[115]["tilt"] = 1.2                  # > 2 sigma (1.0)
    bins[116]["tilt"] = 1.3                  # > 2 sigma, same sign: 115-116 is a 20 m departure
    bins[118]["tilt"] = 0.6                  # neither: not > 1.0 and 0.6 + 1.0 > 1.0
    bins[119]["sigma"] = 0.9                 # 0 + 1.8 > 1.0: not shown flat
    st = ct.gate_measured(bins, hold=[])
    assert st[115][0] == "use" and "2 sigma" in st[115][1]
    assert st[116][0] == "use"
    assert st[114][0] == "use" and "flat" in st[114][1]      # 0 + 2 x 0.5 <= 1.0
    assert st[118][0] == "held" and st[119][0] == "held"


def test_gate_pass_end_and_hold_windows():
    bins = _both_block(30, 3.0)
    st = ct.gate_measured(bins, hold=[("X", 1150.0, 1170.0, "reserved")])
    assert st[100][0] == "held" and "pass end" in st[100][1]   # nothing before it: the coverage ends
    assert st[115][0] == "held" and "X" in st[115][1]
    assert st[112][0] == "use"
    bins[129] = _bin(1295, 3.0, 0.5, "reverse")                 # one direction 9 bins away: within 100 m
    assert ct.gate_measured(bins, hold=[])[120][0] == "held"


def test_gate_one_way_needs_sigma_and_40_m():
    one = {i: _bin(5 + 10 * i, 2.5, 1.0, "reverse") for i in range(10)}
    st = ct.gate_measured(one, hold=[])
    assert all(v[0] == "use" for v in st.values())
    short = {i: _bin(5 + 10 * i, 2.5 if 3 <= i < 6 else 0.0, 1.0, "reverse") for i in range(10)}   # 30 m only
    assert all(v[0] == "held" for v in ct.gate_measured(short, hold=[]).values())
    noisy = {i: _bin(5 + 10 * i, 5.0, 1.3, "reverse") for i in range(10)}                          # sigma > 1.0
    assert all(v[0] == "held" for v in ct.gate_measured(noisy, hold=[]).values())
    flip = {i: _bin(5 + 10 * i, 2.5 * (-1) ** (i // 3), 1.0, "reverse") for i in range(12)}         # sign flips every 30 m
    assert all(v[0] == "held" for v in ct.gate_measured(flip, hold=[]).values())


def _wave(s):
    return 2.0 * np.sin(2 * np.pi * s / 900.0) + 1.0 * np.sin(2 * np.pi * s / 370.0)


def test_film_gate_passes_a_true_channel_and_fails_noise():
    rng = np.random.default_rng(1)
    meas = {float(s): float(_wave(s)) for s in np.arange(5, 12200, 10.0)}
    good = {float(s): (float(_wave(s) - 2.5 - 1.1 + rng.normal(0, 0.3)), 0.3, "good") for s in np.arange(0, 12200, 10.0)}
    r = ct.film_test(good, meas, anchors=[3000, 9000], chance_offsets=[1000, 2000])
    assert r["pass"] and r["mount_pct"] == pytest.approx(-1.1, abs=0.1) and r["test"]["r"] > 0.9
    bad = {float(s): (float(rng.normal(-3.6, 2.0)), 2.0, "fair") for s in np.arange(0, 12200, 10.0)}
    assert not ct.film_test(bad, meas, anchors=[3000, 9000], chance_offsets=[1000])["pass"]


def test_film_shift_recovers_a_misaligned_gap():
    meas = {float(s): float(_wave(s)) for s in np.arange(5, 12200, 10.0)}
    film = {float(s): (float(_wave(s + (15.0 if s >= 6000 else 0.0)) - 2.5), 0.3, "good")
            for s in np.arange(0, 12200, 10.0)}
    r = ct.film_test(film, meas, anchors=[], chance_offsets=[])
    assert r["test_shifted"]["rms"] < r["test"]["rms"] and r["shifts_m"] == [15.0]


def _bends(n, gain, noise, seed=0):
    rng = np.random.default_rng(seed)
    s = np.arange(5.0, 400.0 * n, 10.0)
    k = np.zeros(len(s))
    for j in range(n):                       # a 100 m bend in each 400 m, alternating sides, radius 60-200 m
        sel = (s >= 400 * j + 150) & (s < 400 * j + 250)
        k[sel] = (-1) ** j / (60.0 + 140.0 * rng.random())
    t = ct.rule_form(k, gain) + rng.normal(0, noise, len(s))
    return s, t, k


def test_rule_ships_on_real_banking_and_not_on_noise():
    s, t, k = _bends(20, 300.0, 0.5)
    r = ct.rule_test(s, t, k, lap=1e6)
    assert r["ships"] and all(abs(f["gain_pct_m"] - 300) < 80 for f in r["folds"])
    s, t, k = _bends(20, 0.0, 1.5, seed=3)
    assert not ct.rule_test(s, t, k, lap=1e6)["ships"]


def test_rule_too_few_bends_stays_off():
    s, t, k = _bends(8, 300.0, 0.1)
    r = ct.rule_test(s, t, k, lap=1e6)
    assert not r["ships"] and "too few" in r["reason"]


def test_rule_form_matches_the_consumer():
    import road_crossfall
    k = np.r_[np.zeros(50), np.full(200, 1 / 120.0), np.zeros(50), np.full(200, -1 / 250.0), np.zeros(50)]
    cfg = {"smooth_m": 1e-6, "gain_pct_m": 300.0, "cap_pct": 4.0, "ignore_radius_over_m": 400.0}
    t_cons, _ = road_crossfall.rule_tilt(k, 1.0, 0.025, cfg, False)
    assert np.allclose(100 * t_cons, ct.rule_form(k, 300.0), atol=1e-6)


def test_committed_table_schema_and_reserved_rows():
    path = ROOT / "data/crossfall.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    assert rows and list(rows[0]) == ["map_station_m", "tilt_pct", "crown_pct", "source", "confidence",
                                      "seen_or_estimated", "status", "note"]
    for r in rows:
        assert r["source"] in ("measured_both", "measured_one", "measured_bend", "film", "guide")
        assert r["status"] in ("use", "held")
        assert r["seen_or_estimated"] in ("MEASURED", "SEEN", "ESTIMATED")
        s = float(r["map_station_m"])
        if r["source"] != "guide" and 1560.0 <= s <= 1840.0:
            assert r["status"] == "held"                       # Selborne Drive is Chris's call (and its tail, review 15 Dec)
        if "crown ASSUMED 2.5 %: a car within 1 m" in r["note"]:
            assert r["crown_pct"] == "2.50"                    # a lane-flagged bin does not carry a measured crown
        if r["source"] == "guide" and "measured here" in r["note"] and "(both" not in r["note"]:
            assert "ONE WAY ONLY" in r["note"]                 # one-way verdicts are conditional on the mount c
        if r["source"] == "measured_one" and r["status"] == "use":
            assert "sigma" in r["note"]
    import road_crossfall
    used, count = road_crossfall.load_table(path, {"measured": True, "bends": True, "film": True, "guide": True})
    assert count["bad"] == 0 and count["used"] == sum(r["status"] == "use" for r in rows)
    # the film failed its gate (docs/crossfall.md): no film row may be in the table
    assert not any(r["source"] == "film" for r in rows)


# ----------------------------------------------------------------------------- review findings, 15 Dec
def test_selborne_hold_covers_its_tail():
    """Review finding: the Selborne plateau's race reading falls off steadily to about 1,835 m; the 1,815 m bin was its
    tail on a straight and reached the road. The hold runs to 1,840 m."""
    assert ct.in_hold(1815.0) and ct.in_hold(1835.0) and ct.in_hold(1805.0)
    assert ct.in_hold(1845.0) is None
    rows = {float(r["map_station_m"]): r for r in csv.DictReader((ROOT / "data/crossfall.csv").open(encoding="utf-8"))
            if r["source"] == "measured_both"}
    if 1815.0 in rows:
        assert rows[1815.0]["status"] == "held" and "Selborne" in rows[1815.0]["note"]


def test_stop_flag_holds_a_restart_inside_coverage():
    """Review finding: at Bray Hill bottom a race pass restarted after a stop inside the other passes' coverage, so the
    pass-end hold did not fire. A bin the measurement flags "stop" is held, both ways or one way."""
    bins = _both_block(30, 3.0)
    assert ct.gate_measured(bins, hold=[])[112][0] == "use"
    for k in (111, 112, 113):
        bins[k]["flags"] = {"stop"}
    st = ct.gate_measured(bins, hold=[])
    assert all(st[k][0] == "held" and "stop" in st[k][1] for k in (111, 112, 113))
    assert st[115][0] == "use"
    merged = ct.combine_measured([[{"map_station_m": 945, "tilt_pct": 2.0, "sigma_pct": 0.8, "passes": 1,
                                    "directions": "both", "source": "x", "flags": "stop;lane"}]])
    assert merged[ct.bin_key(945)]["flags"] == {"stop", "lane"}


def test_isolated_departure_is_held():
    """Review finding: one 10 m bin past 2 sigma tilted 58 m of straight road at 1,815 m. A both-way departure needs a
    neighbour that departs with the same sign."""
    bins = _both_block(30, 0.0, sg=0.9)
    bins[110]["tilt"] = 2.0
    bins[120]["tilt"], bins[121]["tilt"] = 2.0, -2.0           # neighbours, but opposite signs
    bins[124]["tilt"], bins[125]["tilt"] = -2.1, -2.2          # a 20 m departure
    st = ct.gate_measured(bins, hold=[])
    assert st[110][0] == "held" and "isolated" in st[110][1]
    assert st[120][0] == "held" and st[121][0] == "held"
    assert st[124][0] == "use" and st[125][0] == "use"


def test_lane_flagged_bins_give_no_crown(tmp_path):
    """Review finding: at the Braddan approach the race car drove on the crown line, so the two-lane crown (1.3 %) was a
    lane-position artefact. Lane-flagged bins are left out of the crown and their row carries 2.5 %."""
    p = tmp_path / "by10.csv"
    with p.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["map_station_m", "directions", "crown_rel_pct"])
        for i in range(10):
            w.writerow([5 + 10 * i, "both", 1.0 if i >= 5 else 2.5])
    full = ct.crown_rel(p)
    skip = ct.crown_rel(p, skip={5, 6, 7, 8, 9})
    assert full[7] == pytest.approx(1.0) and full[6] == pytest.approx(1.3)
    assert 7 not in skip and skip[3] == pytest.approx(2.5) and skip[4] == pytest.approx(2.5)
