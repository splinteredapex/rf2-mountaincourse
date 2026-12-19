"""fps by km round the lap, 1 % lows, and pass/fail at 60 fps (aim 120) on the Sim Centre's RTX 3080s, from PresentMon.

    python tools/fps_report.py out/capture/fps_full_<time> out/capture/fps_high_<time>
    python tools/fps_report.py Full=out/capture/fps_full_<time> High=out/capture/fps_high_<time> [--bin 1000]
    python tools/fps_report.py some/presentmon.csv --state out/rf2_state_<time>.csv

Each run is a capture folder that holds presentmon.csv (what TestBed.exe / windows/testbed.py writes) or a
PresentMon CSV itself; LABEL=run names it in the tables (default: the folder name). The lap trace is the lap
logger's out/rf2_state_<time>.csv (windows/rf2_state.py, started by the test bed): by default the log that
covers most of the run's frames; --state picks one (for one run). Without a lap trace the run is reported by
minute of the drive instead of by km.

Reading, joining and the statistics are windows/fps.py's (the test bed's own): frame time = PresentMon's
MsBetweenPresents (FrameTime in some 2.x sets), only frames with the player in the car, places as built stations
(build/lap/centreline.csv; raw lap distance if there is no build here). Average fps = frames / seconds;
1 % low = 1000 / the 99th-percentile frame time.

Pass mark (docs/performance.md, review-v16w), ESTIMATED, not measured on a rig: the test PC (RX 7900 XTX, 9800X3D)
is about 1.6-1.8 times an RTX 3080 in raster work at the same 7680 x 1440, so 60 fps on a rig reads as 100-110 fps
here. Each km's 1 % low is scaled to a 3080 range (XTX / 1.83 to XTX / 1.67): PASS when even the low end is 60 or
more (XTX 110+), MARGINAL when only the high end is (XTX 100-110), SHORT below. The lap is judged on its worst km.

Writes <out>/fps_report.md (default: beside the first run) and <out>/fps_by_km_<label>.csv per run, and prints
the report.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "windows"))
import fps  # noqa: E402  (windows/fps.py)

TARGET = 60.0                                   # fps on the Sim Centre rigs (RTX 3080)
XTX_FLOOR = fps.FLOOR                           # (100, 110): test-PC fps that reads as 60 on a rig (ESTIMATED)
K_LO, K_HI = XTX_FLOOR[0] / TARGET, XTX_FLOOR[1] / TARGET     # 1.67 .. 1.83: how much faster the XTX is (ESTIMATED)


def rig_range(xtx_fps: float):
    """Estimated RTX 3080 fps (low, high) for a test-PC figure."""
    return xtx_fps / K_HI, xtx_fps / K_LO


def verdict(xtx_low1: float) -> str:
    return fps.verdict(xtx_low1)


# ---------------------------------------------------------------- inputs
def parse_run(arg: str):
    """'LABEL=path' or 'path' -> (label, presentmon csv, folder for outputs)."""
    label, _, path = arg.rpartition("=") if "=" in arg and not Path(arg).exists() else ("", "", arg)
    p = Path(path)
    pm = p / "presentmon.csv" if p.is_dir() else p
    if not pm.exists():
        raise SystemExit(f"{pm}: no PresentMon CSV (give a capture folder holding presentmon.csv, or the CSV)")
    label = label or (p.name if p.is_dir() else p.parent.name or p.stem)
    return re.sub(r"[^\w.-]+", "_", label), pm, (p if p.is_dir() else p.parent)


def _log_time(p: Path):
    m = re.search(r"(\d{8})_(\d{4})", p.name)
    return datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M") if m else datetime.fromtimestamp(p.stat().st_mtime)


def find_state(ft: np.ndarray, logs_dir: Path = ROOT / "out"):
    """The lap logger file holding most of these frames (None if none does)."""
    if len(ft) == 0:
        return None
    t0, t1 = datetime.fromtimestamp(ft.min()), datetime.fromtimestamp(ft.max())
    best, n_best = None, 0
    for p in sorted(logs_dir.glob("rf2_state_*.csv")):
        if not (t0 - timedelta(hours=6) <= _log_time(p) <= t1 + timedelta(minutes=1)):
            continue
        st, _ld, _live = fps.read_state(p)
        if len(st) == 0:
            continue
        n = int(((ft >= st.min()) & (ft <= st.max())).sum())
        if n > n_best:
            best, n_best = p, n
    return best


# ---------------------------------------------------------------- analysis
def bins_of(pos, ms, width):
    rows = []
    if len(pos) == 0:
        return rows
    for k in range(int(np.ceil(max(pos.max(), 1) / width))):
        sel = (pos >= k * width) & (pos < (k + 1) * width)
        if sel.any():
            s = fps.stats(ms[sel])
            lo, hi = rig_range(s["low1_fps"])
            rows.append(dict(from_=k * width, to=(k + 1) * width, **s, rig_low1_lo=round(lo, 1),
                             rig_low1_hi=round(hi, 1), verdict=verdict(s["low1_fps"])))
    return rows


def analyse_run(label, pm_csv: Path, state_csv: Path | None, bin_m=1000.0, use_stations=True):
    """One run -> dict(label, basis, unit, rows, whole, places, notes)."""
    ft, fms = fps.read_presentmon(pm_csv)
    notes = [f"{pm_csv}: {len(ft)} game frames"]
    if len(ft) == 0:
        return dict(label=label, basis="none", unit="", rows=[], whole=fps.stats(fms), places=[], notes=notes + [
            "no frames from rFactor2 Mod Mode.exe in this file"])
    if state_csv is None:
        state_csv = find_state(ft)
    if state_csv is not None:
        st, sld, slive = fps.read_state(Path(state_csv))
        d = fps.join(ft, fms, st, sld, slive)
        ok = np.isfinite(d)
        notes.append(f"lap trace {Path(state_csv).name}: {ok.sum()} frames in the car; "
                     f"{fms[~ok].sum() / 1000:.0f} s of menus, garage or unlogged time left out")
    if state_csv is None or not ok.any():
        notes.append("no lap trace for these frames: reported by minute of the drive, not by km")
        t = (ft - ft.min()) / 60.0
        rows = bins_of(t, fms, 1.0)
        return dict(label=label, basis="minute", unit="min", rows=rows, whole=fps.stats(fms), places=[], notes=notes)
    d, ms = d[ok], fms[ok]
    basis = "lap distance"
    if use_stations:
        try:
            d = fps.Stations(ROOT).station(d)
            basis = "built station"
        except Exception as e:                                   # noqa: BLE001: no build/lap here
            notes.append(f"no built stations ({e}): km are lap distance from the timing line, about 150 m off")
    d = np.maximum(d, 0.0)
    rows = bins_of(d / 1000.0, ms, bin_m / 1000.0)
    places = []
    if basis == "built station":
        for name, a, b in fps.places_built():
            s = fps.stats(ms[(d >= a) & (d < b)])
            places.append((name, a / 1000, b / 1000, s))
    return dict(label=label, basis=basis, unit="km", rows=rows, whole=fps.stats(ms), places=places, notes=notes)


# ---------------------------------------------------------------- the report
def _f(x, nd=0):
    return "-" if x is None or not np.isfinite(x) else f"{x:.{nd}f}"


def render(runs) -> str:
    L = ["# fps report", "",
         f"Made {datetime.now():%Y-%m-%d %H:%M} by tools/fps_report.py. Test PC: RX 7900 XTX, Ryzen 7 9800X3D, "
         "7680 x 1440. **Rig figures are ESTIMATED** (XTX / 1.67-1.83, docs/performance.md, review-v16w), "
         f"not measured: PASS = 3080 1 % low {TARGET:.0f}+ even at the low end (XTX {XTX_FLOOR[1]:.0f}+), "
         f"MARGINAL = XTX {XTX_FLOOR[0]:.0f}-{XTX_FLOOR[1]:.0f}, SHORT = below; PASS 120 = the 120 fps aim met "
         f"(XTX {fps.AIM_FLOOR:.0f}+; projectors at 120 Hz, Chris 15 Dec 2026).", ""]
    L += ["## Summary", "", "| Run | Basis | Average fps | 1 % low | 0.1 % low | Worst frame ms | Worst bin (1 % low) "
          "| 3080 at worst bin (ESTIMATED) | Verdict |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in runs:
        w = r["whole"]
        real = [x for x in r["rows"] if x["seconds"] >= 3] or r["rows"]
        if real:
            wb = min(real, key=lambda x: x["low1_fps"])
            lo, hi = rig_range(wb["low1_fps"])
            where = f"{wb['from_']:g}-{wb['to']:g} {r['unit']}: {_f(wb['low1_fps'])}"
            rig, v = f"{_f(lo)}-{_f(hi)}", verdict(wb["low1_fps"])
        else:
            where, rig, v = "-", "-", "no figure"
        L.append(f"| {r['label']} | {r['basis']} | {_f(w['avg_fps'])} | {_f(w['low1_fps'])} | {_f(w['low01_fps'])} | "
                 f"{_f(w['worst_ms'])} | {where} | {rig} | **{v}** |")
    L.append("")
    for r in runs:
        L += [f"## {r['label']}", ""] + [f"- {n}" for n in r["notes"]] + [""]
        if r["places"]:
            L += ["| Place | km | Average | 1 % low | Worst frame ms | 3080 1 % low (ESTIMATED) | Verdict |",
                  "| --- | --- | --- | --- | --- | --- | --- |"]
            for name, a, b, s in r["places"]:
                if s["frames"]:
                    lo, hi = rig_range(s["low1_fps"])
                    L.append(f"| {name} | {a:.1f}-{b:.1f} | {_f(s['avg_fps'])} | {_f(s['low1_fps'])} | "
                             f"{_f(s['worst_ms'])} | {_f(lo)}-{_f(hi)} | {verdict(s['low1_fps'])} |")
                else:
                    L.append(f"| {name} | {a:.1f}-{b:.1f} | not driven | | | | |")
            L.append("")
        if r["rows"]:
            L += [f"| {r['unit']} | Seconds | Average | 1 % low | Worst frame ms | 3080 1 % low (ESTIMATED) | Verdict |",
                  "| --- | --- | --- | --- | --- | --- | --- |"]
            for x in r["rows"]:
                L.append(f"| {x['from_']:g}-{x['to']:g} | {_f(x['seconds'])} | {_f(x['avg_fps'])} | {_f(x['low1_fps'])} | "
                         f"{_f(x['worst_ms'])} | {_f(x['rig_low1_lo'])}-{_f(x['rig_low1_hi'])} | {x['verdict']} |")
            L.append("")
    if len(runs) > 1 and all(r["unit"] == "km" for r in runs):
        L += ["## Side by side (1 % low on the test PC, by km)", "",
              "| km | " + " | ".join(r["label"] for r in runs) + " |", "| --- |" + " --- |" * len(runs)]
        keys = sorted({x["from_"] for r in runs for x in r["rows"]})
        by = [{x["from_"]: x for x in r["rows"]} for r in runs]
        for k in keys:
            cells = [(_f(b[k]["low1_fps"]) + ("" if b[k]["verdict"] == "PASS" else f" {b[k]['verdict']}")) if k in b
                     else "-" for b in by]
            L.append(f"| {k:g} | " + " | ".join(cells) + " |")
        L.append("")
    return "\n".join(L)


def write_csv(path: Path, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["from", "to", "frames", "seconds", "avg_fps", "low1_fps", "low01_fps", "worst_ms",
                    "rig3080_low1_lo_est", "rig3080_low1_hi_est", "verdict"])
        for x in rows:
            w.writerow([x["from_"], x["to"], x["frames"], x["seconds"], x["avg_fps"], x["low1_fps"], x["low01_fps"],
                        x["worst_ms"], x["rig_low1_lo"], x["rig_low1_hi"], x["verdict"]])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", help="capture folder or PresentMon CSV, optionally LABEL=path")
    ap.add_argument("--state", help="the lap logger's out/rf2_state_<time>.csv (one run only; default: found)")
    ap.add_argument("--bin", type=float, default=1000.0, help="metres a row (default 1000: fps by km)")
    ap.add_argument("--out", help="folder for fps_report.md (default: the first run's folder)")
    ap.add_argument("--no-stations", action="store_true", help="bin raw lap distance, not built stations")
    a = ap.parse_args(argv)
    if a.state and len(a.runs) > 1:
        raise SystemExit("--state goes with one run only")
    parsed = [parse_run(r) for r in a.runs]
    runs = [analyse_run(lb, pm, Path(a.state) if a.state else None, a.bin, not a.no_stations) for lb, pm, _ in parsed]
    out = Path(a.out) if a.out else parsed[0][2]
    out.mkdir(parents=True, exist_ok=True)
    text = render(runs)
    (out / "fps_report.md").write_text(text + "\n", encoding="utf-8")
    for r in runs:
        write_csv(out / f"fps_by_{r['unit'] or 'none'}_{r['label']}.csv", r["rows"])
    print(text)
    print(f"\nwritten: {out / 'fps_report.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
