"""Run a Race start in ModDev with nobody at the PC, and log what the game does.

    python windows/race_test.py --track "Loch Drummond"      # control: a stock track
    python windows/race_test.py --track Snaefell --aiw build/lap/aiw_variants/xxx.aiw

Starts `rFactor2 Mod Mode.exe +path=".\\ModDev" +trace=3` if it is not running, drives the game's own
web UI REST service on localhost:5397 (the calls the menus make: pick the track, set the session
settings, start the event, skip to the Race, get in the car), then reads the shared-memory scoring
buffer (windows/rf2_state.py) for `--watch` seconds: game phase, start lights, yellow state, and how
many cars are still running. At the end it quits the game through the same service, so rF2 exits
cleanly and writes its trace. Writes out/race_test_<track>_<time>.csv and prints a verdict.

Steam shows a prompt ("an external program is launching rFactor 2 with arguments") the first time; it
needs one click, so start this when someone is at the PC, or start ModDev by hand first (8 Dec: the
unattended launch stopped at that prompt).

`--aiw` copies an .aiw over the installed layout's .aiw first (the previous one is kept as .aiw.bak and
put back afterwards), so the variants in build/lap/aiw_variants can be bisected one run each.

REST paths found in Bin/Bundles/*.jar (the UI's JavaScript): /rest/race/track (GET list, POST id),
/rest/sessions (GET settings), /rest/sessions/settings (POST {sessionSetting, value: +-1 step}),
/rest/race/startRace, /navigation/state, /navigation/action/NAV_NEXT_SESSION, /rest/garage/drive,
/rest/race/quitGame.
"""
from __future__ import annotations
import argparse
import csv
import json
import mmap
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rf2_state  # noqa: E402

RF2 = Path(r"C:\Program Files (x86)\Steam\steamapps\common\rFactor 2")
BASE = "http://localhost:5397"
ROOT = Path(__file__).resolve().parents[1]


def call(method, path, body=None, timeout=10, raw=False):
    """raw=True sends a string body unquoted, as the menu's axios does for an id (form content type)."""
    if raw:
        data, ctype = str(body).encode(), "application/x-www-form-urlencoded"
    else:
        data, ctype = (None if body is None else json.dumps(body).encode()), "application/json"
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": ctype, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return raw.decode("utf-8", "replace")


def say(*a):
    print(f"{datetime.now():%H:%M:%S}", *a, flush=True)


def wait_for(fn, what, timeout, every=2.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            v = fn()
            if v:
                return v
        except Exception:
            pass
        time.sleep(every)
    raise SystemExit(f"gave up waiting for {what} after {timeout} s")


def nav_state():
    s = call("GET", "/navigation/state")
    return s if isinstance(s, dict) else {"raw": s}


def find_track(name):
    tracks = call("GET", "/rest/race/track")
    hits = [t for t in tracks if name.lower() in json.dumps(t).lower()]
    if not hits:
        raise SystemExit("no track matches %r; have: %s" % (name, [t.get("name") for t in tracks][:40]))
    return hits[0]


def set_setting(key, target, settings):
    """Step a session setting (+1/-1, as the menu arrows do) until its value is `target`."""
    for _ in range(80):
        cur = settings.get(key, {})
        v = cur.get("currentValue")
        if v is None or v == target:
            return v
        try:
            nv = call("POST", "/rest/sessions/settings", {"sessionSetting": key, "value": 1 if v < target else -1})
        except Exception as e:
            say("  could not set", key, e)
            return v
        settings[key] = nv if isinstance(nv, dict) else call("GET", "/rest/sessions").get(key, {})
        if settings[key].get("currentValue") == v:
            say("  setting", key, "stuck at", v)
            return v
    return settings.get(key, {}).get("currentValue")


def open_scoring():
    m = mmap.mmap(-1, rf2_state.FULL, tagname=rf2_state.NAME, access=mmap.ACCESS_READ)
    return m


def grid_expect(aiw_path):
    """Lap distances (m, negative = behind the line) the [GRID] spots should read: each spot projected on
    its nearest racing-line (branch 0) waypoint's stored distance. A correctly localised grid matches."""
    import re
    import numpy as np
    t = Path(aiw_path).read_text(encoding="latin-1")
    lap = float(re.search(r"lap_length=([0-9.]+)", t).group(1))
    g = t[t.index("[GRID]"):t.index("[ALTGRID]")]
    spots = [tuple(map(float, p.split(","))) for p in re.findall(r"Pos=\(([^)]*)\)", g)]
    P, S = [], []
    for w in re.split(r"\n(?=wp_pos=)", t)[1:]:
        if re.search(r"wp_branchID=\(0\)", w):
            P.append(list(map(float, re.search(r"wp_pos=\(([^)]*)", w).group(1).split(","))))
            S.append(float(re.search(r"wp_score=\(\d+,([0-9.]+)", w).group(1)))
    P, S = np.array(P), np.array(S)
    out = []
    for x, y, z in spots:
        d = np.hypot(P[:, 0] - x, P[:, 2] - z)
        k = int(np.argmin(d))
        k2 = (k + 1) % len(P)                               # project along the segment to the next waypoint
        seg = P[k2] - P[k]
        u = float(np.dot([x - P[k, 0], 0, z - P[k, 2]], [seg[0], 0, seg[2]]) / max(seg[0] ** 2 + seg[2] ** 2, 1e-9))
        sd = S[k] + u * (np.hypot(seg[0], seg[2]))
        out.append(sd - lap if sd > lap / 2 else sd)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--track", required=True, help="part of the track or layout name")
    ap.add_argument("--opponents", type=int, default=5)
    ap.add_argument("--watch", type=int, default=150, help="seconds to watch the race session")
    ap.add_argument("--aiw", help="an .aiw to install over the layout's own for this run")
    ap.add_argument("--layout-dir", help="layout folder under the rF2 folder (default: found from --track; "
                    "Loch Drummond means its Long layout)")
    ap.add_argument("--game", choices=["moddev", "installed"], default="moddev",
                    help="installed: the normal game (Bin64/rFactor2.exe) with installed tracks, e.g. a third-party "
                         "track as a control; its .aiw may sit in an encrypted .mas, so no grid check then")
    ap.add_argument("--max-minutes", type=float, default=20.0,
                    help="watchdog: end the game if the whole run takes longer than this (unattended runs)")
    ap.add_argument("--keep-open", action="store_true", help="do not quit the game at the end")
    ap.add_argument("--wait", type=int, default=1800, help="seconds to wait for the game's menu to come up")
    a = ap.parse_args()

    exe = "rFactor2 Mod Mode.exe" if a.game == "moddev" else "rFactor2.exe"
    if a.game == "installed" and not a.layout_dir:
        hits = sorted(d for d in (RF2 / "Installed" / "Locations").glob("*/*") if d.is_dir()
                      and a.track.lower().replace(" ", "") in d.parent.name.lower().replace(" ", ""))
        a.layout_dir = str(hits[-1].relative_to(RF2)) if hits else "Installed"
    if a.aiw and a.game == "installed":
        raise SystemExit("--aiw works only with --game moddev")
    if not a.layout_dir:
        if "snaefell" in a.track.lower():
            a.layout_dir = r"ModDev\Locations\SnaefellMountain\SnaefellMountain_Lap"
        else:
            hits = sorted(d for d in (RF2 / "ModDev" / "Locations").glob("*/*") if d.is_dir()
                          and a.track.lower().replace(" ", "") in d.as_posix().lower().replace(" ", "")
                          and (any(d.glob("*.aiw")) or any(d.glob("*.AIW"))))
            hits = [d for d in hits if "long" in d.name.lower()] or hits
            if not hits:
                raise SystemExit(f"no layout folder matches {a.track!r}: give --layout-dir")
            a.layout_dir = str(hits[0].relative_to(RF2))
    say("layout folder:", a.layout_dir)

    if not a.keep_open:
        def watchdog():
            say(f"watchdog: run longer than {a.max_minutes:.0f} min, ending the game")
            subprocess.run(["taskkill", "/F", "/IM", exe, "/T"], capture_output=True)
        import threading
        dog = threading.Timer(a.max_minutes * 60, watchdog)
        dog.daemon = True
        dog.start()
    restore = None
    if a.aiw:
        lay = RF2 / a.layout_dir
        target = next(lay.glob("*.aiw"), None) or next(lay.glob("*.AIW"))
        shutil.copy2(target, str(target) + ".bak")
        shutil.copy2(a.aiw, target)
        restore = target
        say("installed", a.aiw, "as", target.name)

    try:
        if not rf2_state.running():
            # Run 14: with Steam already open, launching Mod Mode with arguments never brings up the game.
            # With Steam closed, the game starts Steam itself and opens. So close Steam first (Chris's OK, 8 Dec).
            if "steam.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq steam.exe"],
                                             capture_output=True, text=True).stdout.lower():
                say("closing Steam first (the game does not start when Steam is already open)")
                subprocess.run(["taskkill", "/F", "/IM", "steam.exe", "/T"], capture_output=True)
                time.sleep(5)
            if a.game == "installed":
                say("starting the normal game")
                subprocess.Popen([str(RF2 / "Bin64" / exe), "+trace=3"], cwd=str(RF2))
            else:
                say("starting ModDev")
                subprocess.Popen([str(RF2 / "Bin64" / exe), '+path=.\\ModDev', "+trace=3"], cwd=str(RF2))
        say("if Steam asks whether to allow the launch options, click OK (Steam asks whenever another program starts the game)")
        wait_for(lambda: call("GET", "/rest/race/track", timeout=5), "the game's web service", a.wait)
        say("web service up; state:", str(nav_state())[:200])
        tr = find_track(a.track)
        tid = tr.get("id") or tr.get("signature")
        say("track:", tr.get("name"), tid)
        call("POST", "/rest/race/track", tid, raw=True)    # RaceService-axios.js setTrack(id)
        st = call("GET", "/rest/sessions") or {}
        for k in ("SESSSET_formation", "SESSSET_Num_Opponents", "SESSSET_Race_Laps", "SESSSET_Finish_Criteria",
                  "SESSSET_pract", "SESSSET_qual", "SESSSET_practice", "SESSSET_flag_rules"):
            if k in st:
                v = st[k]
                say(f"  {k} = {v.get('currentValue')} ({v.get('stringValue', '')})")
        set_setting("SESSSET_Num_Opponents", a.opponents, st)
        say("starting the event")
        call("POST", "/rest/race/startRace", timeout=600)
        m = wait_for(lambda: (lambda mm: mm if rf2_state.read(mm)["track"] else None)(open_scoring()),
                     "the track to load (shared memory)", 900)
        s = rf2_state.read(m)
        say("loaded:", s["track"], "session", s["session"], "cars", s["vehicles"])
        for _ in range(6):                                  # skip practice/qualifying/warm-up to the Race
            s = rf2_state.read(m)
            if s["session"] >= 10:
                break
            say("session", s["session"], "-> next session")
            try:
                call("POST", "/navigation/action/NAV_NEXT_SESSION")
            except Exception as e:
                say("  next session failed:", e)
            time.sleep(15)
        s = rf2_state.read(m)
        say("race session" if s["session"] >= 10 else "NOT a race session", s["session"], "phase", s["phase"])
        for k in range(120):                                # the countdown waits for the player to be in the car;
            try:                                            # "drive" fails (500) while a warning dialog is open
                call("POST", "/rest/garage/drive")
            except Exception as e:
                if k == 0:
                    say("drive failed, retrying every 5 s (close any warning dialog):", e)
            time.sleep(5)
            if rf2_state.read(m)["realtime"]:
                say("in the car")
                break

        out = ROOT / "out" / f"race_test_{a.track.replace(' ', '_')}_{datetime.now():%Y%m%d_%H%M}.csv"
        out.parent.mkdir(exist_ok=True)
        seen_phase, stride = set(), None
        lay_aiw = a.aiw or next(iter((RF2 / a.layout_dir).glob("*.aiw")), None) or next(iter((RF2 / a.layout_dir).glob("*.AIW")), None)
        expect = None
        try:
            expect = sorted(grid_expect(lay_aiw)) if lay_aiw else None
        except Exception as e:
            say("could not read the grid from", lay_aiw, e)
        at_green, start_pos, gained, localised, retired, last_pos = None, None, {}, None, set(), {}
        cars_out = out.with_name(out.stem + "_cars.csv")
        with open(out, "w", newline="") as f, open(cars_out, "w", newline="") as fc:
            w = wc = None
            t0 = time.time()
            last = None
            while time.time() - t0 < a.watch and rf2_state.running():
                s = rf2_state.read(m, stride)
                stride = s.pop("_stride") or stride
                b = s.pop("_b")
                cs = rf2_state.cars(b, s["vehicles"], stride)
                for c in cs:
                    r = {"t": round(time.time() - t0, 1), "phase": s["phase"], **c}
                    if wc is None:
                        wc = csv.DictWriter(fc, fieldnames=list(r))
                        wc.writeheader()
                    wc.writerow(r)
                if s["phase"] in (2, 3, 4, 5) and start_pos is None and cs and expect and localised is None:   # on the grid
                    got = sorted(c["lapdist"] for c in cs)
                    exp = sorted(expect)[-len(got):]                # the occupied spots: nearest the line
                    diff = [g - e for g, e in zip(got, exp)]
                    off = sorted(diff)[len(diff) // 2]               # the game reads about 2.4 m short on stock
                    err = max(abs(d - off) for d in diff)
                    localised = err <= 2.0 and abs(off) <= 5.0
                    say(("LOCALISED" if localised else "NOT LOCALISED") + f": grid reads {got}, expected "
                        f"{[round(e, 1) for e in exp]} (offset {off:.1f} m, worst spread {err:.1f} m)")
                if s["phase"] == 5 and start_pos is None and cs:
                    start_pos = {c["slot"]: (c["x"], c["z"], c["lapdist"]) for c in cs}
                    last_pos = dict(start_pos)
                if start_pos:            # distance driven on the road since green: steps under 60 m (a retired car is
                    for c in cs:         # moved to its garage in one jump), out of the pits, not finished/DNF, moving
                        k = c["slot"]
                        if k not in start_pos or c["player"]:
                            continue
                        x0, z0, _ = last_pos[k]
                        step = ((c["x"] - x0) ** 2 + (c["z"] - z0) ** 2) ** 0.5
                        last_pos[k] = (c["x"], c["z"], c["lapdist"])
                        if c["finish"] != 0:
                            retired.add(k)
                        if step < 60 and not c["in_pits"] and c["finish"] == 0 and c["speed"] > 1.0:
                            d, _ = gained.get(k, (0.0, 0.0))
                            gained[k] = (d + step, c["lapdist"] - start_pos[k][2])
                row = {"t": round(time.time() - t0, 1), **s, "ai_moved_50m": sum(v[0] >= 50 for v in gained.values())}
                if w is None:
                    w = csv.DictWriter(f, fieldnames=list(row))
                    w.writeheader()
                w.writerow(row)
                seen_phase.add(s["phase"])
                key = (s["session"], s["phase"], s["yellow"], s["start_light"], s["red_lights"])
                if key != last:
                    say(f"phase {s['phase']} ({rf2_state.PHASES.get(s['phase'], '?')}) yellow "
                        f"{rf2_state.YELLOW.get(s['yellow'], s['yellow'])} lights {s['start_light']}/{s['red_lights']} "
                        f"in car {s['realtime']} cars {s['vehicles']} track {s['track_len']} m")
                    last = key
                time.sleep(0.5)
        moved = [k for k, v in gained.items() if v[0] >= 50]
        verdict = ((f"STARTED: {len(moved)} AI moved 50 m+ after green" if moved else "GREEN BUT NO AI MOVED")
                   if 5 in seen_phase else
                   "lights ran but no green" if 4 in seen_phase else "NO START: never reached the light countdown")
        lapgain = {k: round(v[1], 1) for k, v in gained.items()}
        if retired:
            verdict += f" | RETIRED: {len(retired)} AI"
        say(verdict, "| localised:", localised, "| AI lap-distance gain since green:", lapgain, "| log:", out)
    finally:
        if not a.keep_open:
            try:
                say("quitting the game (clean exit, so the trace is written)")
                call("POST", "/rest/race/quitGame", timeout=30)
            except Exception as e:
                say("quit call:", e)
            # Unattended runs must not leave the GPU working (Chris, 10 Dec: the room heats up): ask the
            # game to quit, then a window close after 60 s, then end it after 90 s.
            for k in range(45):
                if not rf2_state.running():
                    break
                if k == 30:
                    say("still open after 60 s: asking Windows to close it")
                    subprocess.run(["taskkill", "/IM", exe], capture_output=True)
                time.sleep(2)
            if rf2_state.running():
                say("forcing the game closed (the trace may be cut short)")
                subprocess.run(["taskkill", "/F", "/IM", exe, "/T"], capture_output=True)
                time.sleep(5)
            say("game closed" if not rf2_state.running() else "game still running")
        if restore is not None:
            if rf2_state.running():
                say("game still open; .aiw left installed, original at", str(restore) + ".bak")
            else:
                shutil.move(str(restore) + ".bak", restore)
                say("put the original .aiw back")


if __name__ == "__main__":
    main()
