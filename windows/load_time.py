"""Track load time from rFactor 2 trace logs (+trace=3; written on a clean exit).

    python windows/load_time.py [--last 5] [--track SnaefellMountain]

For each trace in ModDev\\UserData\\Log, times the load from the trace's own clock (seconds since the
game started):
  scene    "Loading Scene File" of the track -> "Loading Trackside Camera File" (meshes, textures, collision)
  init     cameras -> "Entered Game::Restart()" (sound, render and on-screen set-up)
  session  Game::Restart -> the last "Entered Slot::Restart" within 60 s (AIW, grid, the cars)
  total    scene start -> session end: what the driver waits through after choosing the track
A trace that holds several loads (a track change) gives one row per load. Times only, nothing changed.
"""
import argparse
import re
from pathlib import Path

LOG = Path(r"C:\Program Files (x86)\Steam\steamapps\common\rFactor 2\ModDev\UserData\Log")
T = re.compile(r"^\s*(\d+\.\d+)s\s")


def loads(path: Path, track: str):
    rows, cur = [], None
    for line in path.read_text(errors="replace").splitlines():
        m = T.match(line)
        if not m:
            continue
        t = float(m.group(1))
        if "Loading Scene File" in line and track.lower() in line.lower():
            if cur and cur.get("restart"):
                rows.append(cur)
            cur = {"scene": t}
        elif cur is None:
            continue
        elif "Loading Trackside Camera File" in line and "cams" not in cur:
            cur["cams"] = t
        elif "Entered Game::Restart()" in line and "restart" not in cur:
            cur["restart"] = t
        elif "Entered Slot::Restart(" in line and "restart" in cur and t - cur["restart"] < 60:
            cur["slots"] = t
        elif "AIW Generate Related WP Time" in line:
            cur["aiw_s"] = float(line.rsplit(":", 1)[1])
    if cur and cur.get("restart"):
        rows.append(cur)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--last", type=int, default=5)
    ap.add_argument("--track", default="SnaefellMountain")
    ap.add_argument("--log", default=str(LOG))
    a = ap.parse_args()
    files = sorted(Path(a.log).glob("trace_*.txt"), key=lambda p: p.stat().st_mtime)[-a.last:]
    print(f"{'trace':40s} {'scene':>7s} {'init':>6s} {'session':>8s} {'total':>7s}")
    for f in files:
        for r in loads(f, a.track):
            c, s = r.get("cams", r["restart"]), r.get("slots", r["restart"])
            print(f"{f.name:40s} {c - r['scene']:6.1f}s {r['restart'] - c:5.1f}s {s - r['restart']:7.1f}s "
                  f"{s - r['scene']:6.1f}s" + (f"  (AIW related-WP {r['aiw_s']:.1f} s)" if "aiw_s" in r else ""))


if __name__ == "__main__":
    main()
