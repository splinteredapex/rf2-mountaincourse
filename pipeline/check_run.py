"""
Release check for a Course Logger run (logger 1.1.0 or later).

    python pipeline/check_run.py path/to/run_YYYYMMDD_HHMMSS.zip   (or the unzipped folder)

Prints PASS / FAIL for each check in the release list and exits 1 if any fail.
Prints no coordinates: the output is safe to paste into an issue.
"""
from __future__ import annotations

import argparse
import gzip
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import pandas as pd


def open_run(path: Path) -> tuple[Path, Path | None]:
    if path.is_dir():
        return path, None
    tmp = Path(tempfile.mkdtemp(prefix="apexcheck_"))
    with zipfile.ZipFile(path) as z:
        z.extractall(tmp)
    dirs = [p for p in tmp.iterdir() if p.is_dir()]
    return (dirs[0] if len(dirs) == 1 else tmp), tmp


def has_decimals(s: pd.Series) -> float:
    """Share of values (0..1) that are not whole numbers."""
    s = pd.to_numeric(s, errors="coerce").dropna()
    if s.empty:
        return 0.0
    return float((s != s.round()).mean())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    run_dir, tmp = open_run(ap.parse_args().run)
    results: list[tuple[bool, str]] = []

    def check(ok: bool, text: str) -> None:
        results.append((bool(ok), text))

    try:
        loc = pd.read_csv(run_dir / "location.csv")
        ev = pd.read_csv(run_dir / "events.csv")
        meta = json.loads((run_dir / "run.json").read_text())

        # 1, 2: heights and accuracies carry decimals; the new columns exist
        for col in ("h_ellipsoid_m", "h_msl_m", "h_acc_m", "v_acc_m"):
            if col in loc and loc[col].notna().any():
                share = has_decimals(loc[col])
                check(share > 0.5, f"{col}: {share:.0%} of rows have decimals")
            else:
                check(False, f"{col}: column empty or missing")
        if "v_acc_m" in loc:
            n = loc["v_acc_m"].nunique()
            check(n > 1, f"v_acc_m: {n} distinct values")
        for col in ("speed_acc_mps", "bearing_deg", "bearing_acc_deg", "msl_acc_m", "fix_elapsed_ns"):
            check(col in loc.columns, f"location.csv has {col}")
        q = meta.get("gnss_quality", {})
        if q:
            print(f"  info: chip heights in whole metres {q.get('heights_whole_metres_pct')} %, "
                  f"NMEA GGA heights with decimals {q.get('nmea_gga_height_with_decimals_pct')} %")

        # 4, 6: marks and settle windows in events.csv
        kinds = ev["kind"].value_counts().to_dict()
        check(kinds.get("MARK", 0) > 0, f"events.csv: {kinds.get('MARK', 0)} mark taps")
        for col in ("lat", "lon", "speed_mps"):
            check(col in ev.columns and ev.loc[ev["kind"] == "MARK", col].notna().any(),
                  f"events.csv: marks carry {col}")
        check(kinds.get("SETTLE_START", 0) >= 1 and kinds.get("SETTLE_END", 0) >= 1,
              f"events.csv: settle windows ({kinds.get('SETTLE_START', 0)} start, {kinds.get('SETTLE_END', 0)} end)")

        # 3, 5, 7: run.json content
        caps = meta.get("gnss_capabilities", {})
        check(bool(caps) and "hasMeasurements" in caps, "run.json: GNSS capabilities")
        check("sensor_gaps" in meta, "run.json: sensor gap summary")
        check("run_notes" in meta, "run.json: run notes")
        if "sensor_gaps" in meta:
            for tag, g in meta["sensor_gaps"].items():
                if isinstance(g, dict):
                    print(f"  info: {tag}: {g.get('mean_hz')} Hz, {g.get('gaps_over_5x_median')} gaps, "
                          f"max {g.get('max_gap_ms')} ms")

        # L5 yes or no with a reason
        l5 = q.get("l5_seen")
        reason = ""
        if not l5:
            if caps.get("supports_l5") is False:
                reason = "chip reports no L5 support"
            elif q.get("raw_epochs", 0) == 0:
                reason = "no raw measurements"
            else:
                reason = "supported or unknown, but none tracked: check sky view and full tracking"
        check(l5 is not None, f"L5 seen: {'yes' if l5 else 'no'}" + (f" ({reason})" if reason else ""))
        if q:
            print(f"  info: carrier phase valid {q.get('adr_valid_pct')} %, "
                  f"{q.get('adr_cycle_slips_per_min')} cycle slips a minute, bands {q.get('signals_by_band')}")

        # One t_ns clock: every file's t_ns overlaps the run, and sensors sit on the same base
        spans = {"location.csv": (loc["t_ns"].min(), loc["t_ns"].max()),
                 "events.csv": (ev["t_ns"].min(), ev["t_ns"].max())}
        sens = run_dir / "sensors.csv.gz"
        if sens.exists():
            with gzip.open(sens, "rt") as f:
                s = pd.read_csv(f, usecols=["t_ns"])
            spans["sensors.csv.gz"] = (s["t_ns"].min(), s["t_ns"].max())
        nmea = run_dir / "nmea.txt"
        if nmea.exists():
            ts = [int(line.split(",", 1)[0]) for line in nmea.read_text().splitlines()[1:] if line[:1].isdigit()]
            if ts:
                spans["nmea.txt"] = (min(ts), max(ts))
        lo, hi = spans["events.csv"]
        for name, (a, b) in spans.items():
            check(a >= lo - 5e9 and b <= hi + 5e9, f"{name}: t_ns inside the run window")
        off = meta.get("sensor_gaps", {}).get("clock_offset_ns")
        if off is not None:
            check(abs(off) < 1e9, f"sensor clock offset {off / 1e6:.1f} ms")
    finally:
        if tmp is not None:
            shutil.rmtree(tmp, ignore_errors=True)

    for ok, text in results:
        print(("PASS  " if ok else "FAIL  ") + text)
    failed = sum(not ok for ok, _ in results)
    print(f"\n{len(results) - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
