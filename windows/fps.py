"""Frame rate round the lap: PresentMon's frame times joined to the lap distance the logger wrote.

    python windows/fps.py --capture out/capture/<run>                     # again, after a drive
    python windows/fps.py --capture out/capture/<run> --state out/rf2_state_<time>.csv

The game does not report fps, so the test bed (windows/testbed.py) runs Intel's PresentMon (v2.6.1,
signed release, approved by Chris 13 Dec 2026; git-ignored at PRESENTMON below) for the whole drive:
one row per frame the game presents, written to <capture>/presentmon.csv. After the drive each frame
gets the lap distance from out/rf2_state_<time>.csv (windows/rf2_state.py: wall-clock time, session
time `et`, phase, in-car flag `realtime`, lapdist), and this writes

    <capture>/fps_by_km.csv     per 500 m of built station: frames, seconds, average fps, 1 % low, worst frame
    <capture>/fps_summary.txt   the same text the test bed prints

Only frames with the player in the car count (`realtime` true and a lap distance): menus, the garage
and the monitor screen are left out. Frame time is PresentMon's MsBetweenPresents (the time between two
frames the game hands to Windows). Average fps = frames / seconds; the 1 % low is 1000 / the 99th
percentile frame time (the 0.1 % low likewise with the 99.9th).

Places are built stations (build/lap/centreline.csv), not the game's lap distance: that starts at the
timing line 150 m before station 0 and runs along the AI waypoints (windows/stations.py). Files written
before 13 Dec 2026 binned raw lap distance (no `basis` column); fps_at reads both.

Pass mark (docs/performance.md, review-v16w): 60+ fps on the Sim Centre rigs (RTX 3080) reads as about
100-110 fps on the test PC at the worst places, judged on the 1 % lows.
"""
from __future__ import annotations
import argparse
import csv
import os
import re
import signal
import subprocess
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

try:
    from stations import Stations       # windows/stations.py: lap distance -> built station
except ImportError:                     # run from elsewhere (testbed imports this with windows/ on the path)
    Stations = None

ROOT = Path(__file__).resolve().parents[1]
PRESENTMON = ROOT / "work" / "tools" / "presentmon" / "PresentMon-2.6.1-x64.exe"
GAME_EXE = "rFactor2 Mod Mode.exe"
SESSION = "TestBedFps"                  # our own ETW session name, so a stale one can be stopped by name
BIN_M = 500.0
FLOOR = (100.0, 110.0)                  # test-PC fps for 60 on the rigs (docs/performance.md)
AIM_FLOOR = 220.0                       # test-PC fps for the 120 fps aim on the rigs (Chris, 15 Dec 2026; 120 x 1.83)
# Named places: (label, pace-note corners whose stations bound it, metres before the first, metres after the last)
PLACES = [("Quarterbridge", ["Quarterbridge"], 400, 150),
          ("Glen Helen", ["Glen Helen"], 400, 150),
          ("Kirk Michael", ["Kirk Michael"], 200, 800),
          ("Ramsey", ["Parliament Square", "Ramsey Hairpin"], 400, 150),
          ("the Verandah", ["Verandah"], 400, 400),
          ("Windy Corner", ["Windy Corner"], 400, 150),
          ("Creg-ny-Baa", ["Creg-ny-Baa"], 400, 150)]


# ---------- PresentMon: start and stop (never fails the drive) ----------
def presentmon_start(out_csv: Path, say=print):
    """Start PresentMon for the game, writing out_csv; returns the process or None (with a message)."""
    if not PRESENTMON.exists():
        say(f"fps: PresentMon not found at {PRESENTMON}; no fps this run. "
            "Put Intel's PresentMon-2.6.1-x64.exe there (git-ignored) to record it.")
        return None
    try:
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        log = open(out_csv.with_suffix(".log"), "w")
        # No --terminate_on_proc_exit: Steam restarts the game (the first Mod Mode process exits within
        # seconds), so PresentMon keeps waiting for any process of that name until we stop it.
        p = subprocess.Popen([str(PRESENTMON), "--process_name", GAME_EXE, "--output_file", str(out_csv),
                              "--no_console_stats", "--date_time", "--session_name", SESSION,
                              "--stop_existing_session"],
                             stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                             creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        time.sleep(1.0)
        if p.poll() is not None:
            say(f"fps: PresentMon stopped at once (code {p.returncode}); see {out_csv.with_suffix('.log')}")
            return None
        return p
    except OSError as e:
        say(f"fps: PresentMon did not start ({e}); no fps this run")
        return None


def presentmon_stop(p, say=print):
    """Stop PresentMon so it finishes the CSV: Ctrl+Break, then stop its session by name, then kill."""
    if p is None:
        return
    try:
        if p.poll() is None:
            os.kill(p.pid, signal.CTRL_BREAK_EVENT)
            try:
                p.wait(timeout=15)
            except subprocess.TimeoutExpired:
                subprocess.run([str(PRESENTMON), "--terminate_existing_session", "--session_name", SESSION],
                               capture_output=True, timeout=30)
                try:
                    p.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    p.kill()
                    say("fps: PresentMon had to be killed; the CSV may miss its last frames")
    except Exception as e:                                     # noqa: BLE001: never fail the drive
        say(f"fps: stopping PresentMon: {e}")


# ---------- reading ----------
def _epoch(s: str) -> float:
    """'2026-12-13 20:57:32.853568200' (PresentMon --date_time, nanoseconds; a 'T' also read) -> seconds since the epoch."""
    s = s.strip().replace("T", " ")
    head, _, frac = s.partition(".")
    return datetime.strptime(head, "%Y-%m-%d %H:%M:%S").timestamp() + (float("0." + frac) if frac else 0.0)


# PresentMon's CSV columns differ by version and metrics set (strings in PresentMon-2.6.1-x64.exe, 14 Dec 2026):
# --v1_metrics writes TimeInDateTime and msBetweenPresents; the 2.x sets write CPUStartDateTime with MsBetweenPresents
# or FrameTime. The first of each list that the file has is used (case-insensitive).
TIME_COLS = ["TimeInDateTime", "CPUStartDateTime"]
FRAME_COLS = ["MsBetweenPresents", "FrameTime"]


def _col(cols, wanted):
    low = {c.lower(): c for c in cols}
    return next((low[w.lower()] for w in wanted if w.lower() in low), None)


def read_presentmon(path: Path, exe: str = GAME_EXE):
    """(frame times as epoch seconds, frame times in ms) for the game's busiest swap chain."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = csv.DictReader(f)
        cols = rows.fieldnames or []
        tcol, fcol = _col(cols, TIME_COLS), _col(cols, FRAME_COLS)
        if tcol is None or fcol is None:
            raise SystemExit(f"{path}: no {' / '.join(TIME_COLS)} or no {' / '.join(FRAME_COLS)} column "
                             f"(PresentMon must run with --date_time); columns: {', '.join(cols[:16])} ...")
        app, pid, sc_ = _col(cols, ["Application"]), _col(cols, ["ProcessID"]), _col(cols, ["SwapChainAddress"])
        chains = {}
        for r in rows:
            if r[app].lower() != exe.lower() or r[fcol] in ("", "NA"):
                continue
            chains.setdefault((r[pid], r[sc_]), []).append((_epoch(r[tcol]), float(r[fcol])))
    if not chains:
        return np.zeros(0), np.zeros(0)
    # One process at a time draws the game; Steam's restart makes a second process. Keep, per process,
    # the swap chain with the most frames, and all processes.
    best = {}
    for (pid, sc), v in chains.items():
        if len(v) > len(best.get(pid, [])):
            best[pid] = v
    frames = sorted(x for v in best.values() for x in v)
    a = np.array(frames)
    return a[:, 0], a[:, 1]


def _log_day(path: Path) -> date:
    m = re.search(r"(\d{8})_\d{4}", path.name)
    return datetime.strptime(m.group(1), "%Y%m%d").date() if m else datetime.fromtimestamp(path.stat().st_mtime).date()


def read_state(path: Path):
    """The logger's rows as arrays: wall time (epoch s), lap distance (nan if none), in car (bool).

    Logs written before 13 Dec have whole-second times; for those the time of each row is refined
    from the game's session time `et` (0.1 s), which runs with the wall clock while a session runs."""
    day = _log_day(path)
    t, et, ld, live, sess = [], [], [], [], []
    prev, fine = None, False
    for r in csv.DictReader(open(path, newline="")):
        if not r.get("time"):
            continue
        fine = fine or "." in r["time"]
        tm = datetime.strptime(r["time"], "%H:%M:%S.%f" if "." in r["time"] else "%H:%M:%S")
        ts = datetime.combine(day, tm.time()).timestamp()
        if prev is not None and ts < prev - 43200:              # past midnight
            day += timedelta(days=1)
            ts += 86400
        prev = ts
        t.append(ts)
        et.append(float(r["et"] or 0))
        ld.append(float(r["lapdist"]) if r.get("lapdist") not in (None, "", "None") else np.nan)
        live.append(r.get("realtime") == "True")
        sess.append(r.get("session", ""))
    t, et, ld, live = np.array(t), np.array(et), np.array(ld), np.array(live)
    if len(t) and not fine:
        t = _refine(t, et, sess)
    return t, ld, live


def _refine(t, et, sess):
    """Whole-second wall times -> sub-second, from `et`: within a run of rows where et and the wall clock
    advance together, wall = et + c, and each row bounds c to [t - et, t + 1 - et)."""
    out = t + 0.5
    start = 0
    for i in range(1, len(t) + 1):
        brk = i == len(t) or sess[i] != sess[i - 1] or not (0 < et[i] - et[i - 1] < 3) \
            or abs((t[i] - t[i - 1]) - (et[i] - et[i - 1])) > 1.6
        if not brk:
            continue
        seg = slice(start, i)
        if i - start >= 4:
            lo = t[seg] - et[seg] - 0.05
            hi = t[seg] + 1 - et[seg] + 0.05
            a, b = np.quantile(lo, 0.95), np.quantile(hi, 0.05)
            c = (a + b) / 2 if a <= b else float(np.median((lo + hi) / 2))
            out[seg] = et[seg] + c
        start = i
    return out


# ---------- the join ----------
def join(ft, fms, st, sld, slive, max_gap=1.5):
    """Lap distance of each frame (nan when not driving or no log row near it)."""
    keep = np.isfinite(sld) & slive
    st, sld = st[keep], sld[keep]
    if len(st) < 2:
        return np.full(len(ft), np.nan)
    o = np.argsort(st)
    st, sld = st[o], sld[o]
    j = np.clip(np.searchsorted(st, ft), 1, len(st) - 1)
    t0, t1, d0, d1 = st[j - 1], st[j], sld[j - 1], sld[j]
    w = np.clip((ft - t0) / np.maximum(t1 - t0, 1e-6), 0, 1)
    smooth = (d1 >= d0) & (d1 - d0 < 300) & (t1 - t0 < max_gap * 2)
    near = np.where(np.abs(ft - t0) <= np.abs(ft - t1), d0, d1)
    d = np.where(smooth, d0 + w * (d1 - d0), near)
    gap = np.minimum(np.abs(ft - t0), np.abs(ft - t1))
    inside = (ft >= t0 - max_gap) & (ft <= t1 + max_gap)
    d[(gap > max_gap) | ~inside] = np.nan
    return d


def stats(ms):
    """frames, seconds, average fps, 1 % low, 0.1 % low, worst frame ms."""
    if len(ms) == 0:
        return dict(frames=0, seconds=0.0, avg_fps=np.nan, low1_fps=np.nan, low01_fps=np.nan, worst_ms=np.nan)
    s = ms.sum() / 1000
    return dict(frames=len(ms), seconds=round(s, 1), avg_fps=round(len(ms) / s, 1),
                low1_fps=round(1000 / np.percentile(ms, 99), 1), low01_fps=round(1000 / np.percentile(ms, 99.9), 1),
                worst_ms=round(float(ms.max()), 1))


def places_built():
    """[(label, from built m, to built m)] from data/pace_notes.csv (map stations) and build/lap/centreline.csv."""
    try:
        cl = list(csv.DictReader((ROOT / "build/lap/centreline.csv").open()))
        notes = {r["corner"]: float(r["station_m"]) for r in csv.DictReader((ROOT / "data/pace_notes.csv").open())}
    except OSError:
        return []
    built = np.array([float(r["station_m"]) for r in cl])
    mapst = np.array([float(r["map_station_m"]) for r in cl])
    lap = mapst.max()

    def to_built(m):
        return float(built[np.argmin(np.abs((mapst - m + lap / 2) % lap - lap / 2))])
    out = []
    for label, corners, before, after in PLACES:
        st = [notes[c] for c in corners if c in notes]
        if st:
            out.append((label, max(to_built(min(st)) - before, 0.0), to_built(max(st)) + after))
    return out


def verdict(fps):
    if not np.isfinite(fps):
        return "no figure"
    if fps >= AIM_FLOOR:
        return "PASS 120"           # the 120 fps aim met even at the slow end of the 3080 estimate
    if fps >= FLOOR[1]:
        return "PASS"
    return "MARGINAL" if fps >= FLOOR[0] else "SHORT"


def analyse(pm_csv: Path, state_csv: Path, out_dir: Path) -> str:
    ft, fms = read_presentmon(pm_csv)
    st, sld, slive = read_state(state_csv)
    lines = [f"fps from {pm_csv.name} ({len(ft)} game frames) and {state_csv.name}"]
    if len(ft) == 0:
        lines.append("no frames from the game in the PresentMon file")
        return "\n".join(lines)
    d = join(ft, fms, st, sld, slive)
    ok = np.isfinite(d)
    lines.append(f"frames on the lap (in the car): {ok.sum()} of {len(ft)}; "
                 f"{(fms[~ok].sum() / 1000):.0f} s in menus, garage or unlogged left out")
    if ok.sum() == 0:
        return "\n".join(lines)
    d, ms = d[ok], fms[ok]
    try:
        d = Stations(ROOT).station(d)                    # lap distance from the timing line -> built station
        basis = "built station"
    except Exception as e:                           # noqa: BLE001: no build/lap here; bin raw lap distance
        d, basis = np.maximum(d, 0.0), "lapdist"
        lines.append(f"no built stations ({e}): places are lap distance from the timing line, ~150 m off")
    nb = int(np.ceil(max(d.max(), 1) / BIN_M))
    rows = []
    for k in range(nb):
        sel = (d >= k * BIN_M) & (d < (k + 1) * BIN_M)
        if sel.any():
            rows.append(dict(from_m=int(k * BIN_M), to_m=int((k + 1) * BIN_M), basis=basis, **stats(ms[sel])))
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "fps_by_km.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["from_m", "to_m", "frames", "seconds", "avg_fps", "low1_fps",
                                          "low01_fps", "worst_ms", "basis"])
        w.writeheader()
        w.writerows(rows)
    whole = stats(ms)
    lines.append(f"whole lap: average {whole['avg_fps']:.0f} fps, 1 % low {whole['low1_fps']:.0f}, "
                 f"0.1 % low {whole['low01_fps']:.0f}, worst frame {whole['worst_ms']:.0f} ms "
                 f"({whole['frames']} frames, {whole['seconds']:.0f} s)")
    lines.append("at named places (average / 1 % low / worst frame):")
    for label, a, b in places_built():
        s = stats(ms[(d >= a) & (d < b)])
        lines.append(f"  {label:14s} {a / 1000:5.1f}-{b / 1000:5.1f} km  " +
                     (f"{s['avg_fps']:5.0f} / {s['low1_fps']:4.0f} fps / {s['worst_ms']:4.0f} ms  {verdict(s['low1_fps'])}"
                      if s["frames"] else "not driven"))
    # worst 10 km stretches, 1 km steps, by 1 % low (each counted where at least half of it was driven)
    win = []
    for a in np.arange(0, max(d.max() - 5000, 1), 1000.0):
        sel = (d >= a) & (d < a + 10000)
        if sel.sum() and np.ptp(d[sel]) > 5000:
            win.append((stats(ms[sel]), a))
    win.sort(key=lambda x: x[0]["low1_fps"])
    if win:
        lines.append("worst 10 km stretches (1 % low):")
        picked = []
        for s, a in win:
            if all(abs(a - p) >= 10000 for p in picked):
                picked.append(a)
                lines.append(f"  {a / 1000:4.0f}-{(a + 10000) / 1000:3.0f} km  average {s['avg_fps']:.0f}, "
                             f"1 % low {s['low1_fps']:.0f}, worst frame {s['worst_ms']:.0f} ms")
            if len(picked) == 3:
                break
    bins = [r for r in rows if r["seconds"] >= 3]
    if bins:
        wb = min(bins, key=lambda r: r["low1_fps"])
        lines.append(f"worst 500 m: {wb['from_m'] / 1000:.1f}-{wb['to_m'] / 1000:.1f} km, average {wb['avg_fps']:.0f}, "
                     f"1 % low {wb['low1_fps']:.0f}")
        lines.append(f"against the test-PC floor of {FLOOR[0]:.0f}-{FLOOR[1]:.0f} fps (60 fps on the Sim Centre "
                     f"rigs): worst 500 m 1 % low {wb['low1_fps']:.0f} -> {verdict(wb['low1_fps'])}; "
                     f"whole-lap 1 % low {whole['low1_fps']:.0f} -> {verdict(whole['low1_fps'])}")
    lines.append(f"per 500 m: {out_dir / 'fps_by_km.csv'}")
    text = "\n".join(lines)
    (out_dir / "fps_summary.txt").write_text(text + "\n")
    return text


def fps_at(capture: Path, built_m: float):
    """(average fps, 1 % low) of the 500 m bin holding a built station, from <capture>/fps_by_km.csv; None if none."""
    p = capture / "fps_by_km.csv"
    if not p.exists():
        return None
    rows = list(csv.DictReader(p.open()))
    if rows and rows[0].get("basis") != "built station":          # an older file, binned by raw lap distance
        try:
            built_m = float(Stations(ROOT).lapdist(built_m))
        except Exception:                                          # noqa: BLE001
            pass
    for r in rows:
        if float(r["from_m"]) <= built_m < float(r["to_m"]):
            return float(r["avg_fps"]), float(r["low1_fps"])
    return None


def state_for(capture: Path):
    """The logger file that covers a capture folder's first still (chunks.csv), or the newest."""
    logs = sorted(ROOT.glob("out/rf2_state_*.csv"))
    if not logs:
        return None
    try:
        first = next(csv.reader((capture / "chunks.csv").open()))[1]
        t = datetime.fromisoformat(first)
        cands = [p for p in logs if datetime.strptime(p.stem[-13:], "%Y%m%d_%H%M") <= t + timedelta(minutes=2)]
        return cands[-1] if cands else logs[-1]
    except (OSError, StopIteration, ValueError):
        return logs[-1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--capture", required=True, help="the run's folder (holds presentmon.csv)")
    ap.add_argument("--pm", help="PresentMon CSV (default <capture>/presentmon.csv)")
    ap.add_argument("--state", help="the logger's out/rf2_state_<time>.csv (default: the one for this run)")
    a = ap.parse_args()
    cap = Path(a.capture)
    pm = Path(a.pm) if a.pm else cap / "presentmon.csv"
    state = Path(a.state) if a.state else state_for(cap)
    if not pm.exists() or state is None:
        raise SystemExit(f"need {pm} and a logger file out/rf2_state_*.csv")
    print(analyse(pm, state, cap))


if __name__ == "__main__":
    main()
