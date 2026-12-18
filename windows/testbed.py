"""The test bed in one step: what TestBed.exe (repo root) runs.

    python windows/testbed.py [--name run15] [--every 2] [--no-capture] [--no-sheets] [--no-fps] [--keep-hdr]

1. Turns Windows HDR off on every screen that has it on (stills come out washed out with HDR on),
   and remembers which, to turn them back on at the end.
2. Closes Steam if it is open: rFactor 2 launched with arguments never appears when Steam is already
   running (Run 14); with Steam closed the game starts Steam itself.
3. Starts the screen capture (windows/capture_lap.ps1: a still of all three screens every --every s)
   and the lap-distance logger (windows/rf2_state.py). Both wait for the game and stop when it closes.
   With them, PresentMon records every frame the game presents (windows/fps.py; it keeps recording
   through Steam's restart of the game and is stopped once the game has closed).
4. Starts ModDev: rFactor2 Mod Mode.exe +path=".\\ModDev" +trace=3.
5. Waits for you to drive and close the game (quit from the menu, so the trace is written).
6. Turns HDR back on where it was on, joins the frame times to lap distance (<capture>/fps_by_km.csv:
   average fps, 1 % low and worst frame per 500 m), makes the film-against-game sheets
   (windows/lap_sheets.py --capture <this run's stills>, with the fps at each) and opens the folder.
7. Prints the fps summary: whole lap, named places, worst 10 km, against the 100-110 fps floor.
"""
from __future__ import annotations
import argparse
import ctypes
import glob
import os
import shutil
import subprocess
import sys
import time
from ctypes import wintypes
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RF2 = Path(r"C:\Program Files (x86)\Steam\steamapps\common\rFactor 2")
PY = sys.executable
sys.path.insert(0, str(ROOT / "windows"))
try:
    import fps  # noqa: E402  (windows/fps.py: PresentMon and the fps by lap distance)
except Exception as _e:                         # noqa: BLE001: the drive goes on without fps
    fps = None
    print("fps recording off:", _e)


def say(*a):
    print(f"{datetime.now():%H:%M:%S}", *a, flush=True)


# ---------- HDR (Windows "advanced colour"), through the DisplayConfig API ----------
class LUID(ctypes.Structure):
    _fields_ = [("LowPart", wintypes.DWORD), ("HighPart", wintypes.LONG)]


class PATH_SOURCE(ctypes.Structure):
    _fields_ = [("adapterId", LUID), ("id", ctypes.c_uint32), ("modeInfoIdx", ctypes.c_uint32),
                ("statusFlags", ctypes.c_uint32)]


class RATIONAL(ctypes.Structure):
    _fields_ = [("Numerator", ctypes.c_uint32), ("Denominator", ctypes.c_uint32)]


class PATH_TARGET(ctypes.Structure):
    _fields_ = [("adapterId", LUID), ("id", ctypes.c_uint32), ("modeInfoIdx", ctypes.c_uint32),
                ("outputTechnology", ctypes.c_uint32), ("rotation", ctypes.c_uint32),
                ("scaling", ctypes.c_uint32), ("refreshRate", RATIONAL),
                ("scanLineOrdering", ctypes.c_uint32), ("targetAvailable", wintypes.BOOL),
                ("statusFlags", ctypes.c_uint32)]


class PATH_INFO(ctypes.Structure):
    _fields_ = [("sourceInfo", PATH_SOURCE), ("targetInfo", PATH_TARGET), ("flags", ctypes.c_uint32)]


class MODE_INFO(ctypes.Structure):
    _fields_ = [("infoType", ctypes.c_uint32), ("id", ctypes.c_uint32), ("adapterId", LUID),
                ("info", ctypes.c_byte * 48)]


class HEADER(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("size", ctypes.c_uint32), ("adapterId", LUID),
                ("id", ctypes.c_uint32)]


class GET_COLOR(ctypes.Structure):          # DISPLAYCONFIG_GET_ADVANCED_COLOR_INFO
    _fields_ = [("header", HEADER), ("value", ctypes.c_uint32), ("colorEncoding", ctypes.c_uint32),
                ("bitsPerColorChannel", ctypes.c_uint32)]


class SET_COLOR(ctypes.Structure):          # DISPLAYCONFIG_SET_ADVANCED_COLOR_STATE
    _fields_ = [("header", HEADER), ("value", ctypes.c_uint32)]


def _targets():
    u = ctypes.windll.user32
    n_path, n_mode = ctypes.c_uint32(), ctypes.c_uint32()
    if u.GetDisplayConfigBufferSizes(2, ctypes.byref(n_path), ctypes.byref(n_mode)):  # QDC_ONLY_ACTIVE_PATHS
        return []
    paths, modes = (PATH_INFO * n_path.value)(), (MODE_INFO * n_mode.value)()
    if u.QueryDisplayConfig(2, ctypes.byref(n_path), paths, ctypes.byref(n_mode), modes, None):
        return []
    return [(p.targetInfo.adapterId, p.targetInfo.id) for p in paths[:n_path.value]]


def hdr_state():
    """[(adapter, target id, supported, on)] for every active screen."""
    out = []
    for adapter, tid in _targets():
        g = GET_COLOR()
        g.header.type, g.header.size, g.header.adapterId, g.header.id = 9, ctypes.sizeof(GET_COLOR), adapter, tid
        if ctypes.windll.user32.DisplayConfigGetDeviceInfo(ctypes.byref(g)) == 0:
            out.append((adapter, tid, bool(g.value & 1), bool(g.value & 2)))
    return out


class SDR_WHITE(ctypes.Structure):          # DISPLAYCONFIG_SDR_WHITE_LEVEL
    _fields_ = [("header", HEADER), ("SDRWhiteLevel", ctypes.c_ulong)]


def sdr_white(adapter, tid):
    """Nits at which Windows draws SDR white on an HDR screen (Settings: "SDR content brightness"), or None."""
    g = SDR_WHITE()
    g.header.type, g.header.size, g.header.adapterId, g.header.id = 11, ctypes.sizeof(SDR_WHITE), adapter, tid
    if ctypes.windll.user32.DisplayConfigGetDeviceInfo(ctypes.byref(g)) or not g.SDRWhiteLevel:
        return None
    return g.SDRWhiteLevel / 1000 * 80


def hdr_capture_args(state=None, white=sdr_white):
    """Extra arguments for capture_lap.ps1 when HDR is left on (--keep-hdr): [] with HDR off everywhere,
    ["-Hdr", "-SdrWhite", nits] with it on everywhere, None when the screens differ (no one chain fits)."""
    state = hdr_state() if state is None else state
    on = [(adapter, tid) for adapter, tid, _supported, is_on in state if is_on]
    if not on:
        return []
    if len(on) != len(state):
        return None
    nits = [white(adapter, tid) or 240.0 for adapter, tid in on]
    return ["-Hdr", "-SdrWhite", f"{sum(nits) / len(nits):.0f}"]


def hdr_set(adapter, tid, on):
    s = SET_COLOR()
    s.header.type, s.header.size, s.header.adapterId, s.header.id = 10, ctypes.sizeof(SET_COLOR), adapter, tid
    s.value = 1 if on else 0
    return ctypes.windll.user32.DisplayConfigSetDeviceInfo(ctypes.byref(s)) == 0


# ---------- processes ----------
def running(image):
    out = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {image}"], capture_output=True, text=True).stdout
    return image.lower() in out.lower()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", default=f"drive_{datetime.now():%Y%m%d_%H%M}", help="name of the capture folder")
    ap.add_argument("--every", type=float, default=2.0, help="seconds between stills")
    ap.add_argument("--no-capture", action="store_true", help="no screen capture or lap logger")
    ap.add_argument("--no-sheets", action="store_true", help="do not make the comparison sheets at the end")
    ap.add_argument("--no-fps", action="store_true", help="do not record frame times (PresentMon)")
    ap.add_argument("--keep-hdr", action="store_true",
                    help="leave HDR as it is; with HDR on, the stills are taken through the HDR chain of "
                         "capture_lap.ps1 (-Hdr). Run windows/hdr_capture_test.py once first: until it passes, "
                         "the colours of such stills are not proven")
    ap.add_argument("--main", action="store_true",
                    help="record the normal game (rFactor2.exe, started by you from Steam) instead of starting ModDev: "
                         "for driving another track, e.g. the Steam Workshop Mountain Course, to compare with ours")
    a = ap.parse_args()
    game = "rFactor2.exe" if a.main else "rFactor2 Mod Mode.exe"
    if a.main and fps:
        fps.GAME_EXE = game
    if a.main and not a.name.startswith("main_"):
        a.name = "main_" + a.name

    if running(game):
        raise SystemExit("rFactor 2 is already running: close it first, then start the test bed again.")

    turned_off = []
    if not a.keep_hdr:
        for adapter, tid, supported, on in hdr_state():
            if on:
                ok = hdr_set(adapter, tid, False)
                say(f"HDR off on screen {tid}" + ("" if ok else " FAILED: turn it off by hand (Win+Alt+B)"))
                if ok:
                    turned_off.append((adapter, tid))
        if not turned_off:
            say("HDR already off")
        time.sleep(2)
    hdr_args = []
    if a.keep_hdr:
        hdr_args = hdr_capture_args()
        if hdr_args is None:
            say("HDR is on for some screens and off for others: the stills of one or the other will be wrong. "
                "Set them alike, or run without --keep-hdr")
            hdr_args = []
        elif hdr_args:
            say(f"HDR left on; stills through the HDR chain, SDR white {hdr_args[-1]} nits")

    if running("steam.exe") and not a.main:
        say("closing Steam (the game will start it again)")
        subprocess.run(["taskkill", "/F", "/IM", "steam.exe", "/T"], capture_output=True)
        time.sleep(5)

    helpers = []
    capture_dir = None
    pm, pm_csv, fps_text = None, ROOT / "out" / f"presentmon_{a.name}.csv", None
    if not a.no_capture:
        before = set(glob.glob(str(ROOT / "out" / "capture" / "*")))
        logs_before = set(glob.glob(str(ROOT / "out" / "rf2_state_*.csv")))
        helpers.append(subprocess.Popen(
            ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "windows" / "capture_lap.ps1"),
             "-Every", str(a.every), "-Name", a.name, *hdr_args],
            cwd=str(ROOT), creationflags=subprocess.CREATE_NEW_CONSOLE))
        helpers.append(subprocess.Popen([PY, str(ROOT / "windows" / "rf2_state.py")], cwd=str(ROOT),
                                        creationflags=subprocess.CREATE_NEW_CONSOLE))
        say("screen capture and lap logger started (two small windows; leave them open)")
        if not a.no_fps and fps:
            pm = fps.presentmon_start(pm_csv, say)        # never stops the drive: None if it cannot run
            if pm:
                say("PresentMon recording the game's frame times (fps)")

    if a.main:
        say("now start rFactor 2 from Steam as usual, load the track you want to record, then drive")
    else:
        say("starting ModDev; click OK on any sound warning, then drive")
        subprocess.Popen([str(RF2 / "Bin64" / "rFactor2 Mod Mode.exe"), "+path=.\\ModDev", "+trace=3"], cwd=str(RF2))
    t0 = time.time()
    while not running(game):
        if time.time() - t0 > 180:
            say("the game has not started after 3 minutes: is Steam asking for permission?")
            t0 = time.time()
        time.sleep(2)
    say("game running. Drive, then quit from the menu (so the trace is written). Waiting ...")
    # The first Mod Mode process exits within seconds while Steam starts it again (10 Dec: HDR went back on
    # 3 s in). So "closed" means no game process for 60 s in a row.
    gone_since = None
    while True:
        if running(game):
            gone_since = None
        elif gone_since is None:
            gone_since = time.time()
        elif time.time() - gone_since > 60:
            break
        time.sleep(3)
    say("game closed")
    if pm:
        fps.presentmon_stop(pm, say)
    if not a.main:                              # the trace is ModDev's
        say("load time from this run's trace (scene = no user input in it; init may include time in the menus):")
        subprocess.run([PY, str(ROOT / "windows" / "load_time.py"), "--last", "1"], cwd=str(ROOT))

    for adapter, tid in turned_off:
        say(f"HDR back on, screen {tid}" + ("" if hdr_set(adapter, tid, True) else " FAILED (Win+Alt+B)"))

    if not a.no_capture:
        for h in helpers:                       # both stop by themselves when the game closes
            try:
                h.wait(timeout=90)
            except subprocess.TimeoutExpired:
                h.kill()
        new = sorted(set(glob.glob(str(ROOT / "out" / "capture" / "*"))) - before)
        capture_dir = new[-1] if new else None
        if capture_dir:
            n = len(glob.glob(os.path.join(capture_dir, "*.jpg")))
            say(f"{n} stills in {capture_dir}")
        if fps and pm_csv.exists():
            try:
                dest = Path(capture_dir) if capture_dir else ROOT / "out" / "capture" / f"{a.name}_fps"
                dest.mkdir(parents=True, exist_ok=True)
                for src in (pm_csv, pm_csv.with_suffix(".log")):
                    if src.exists():
                        shutil.move(str(src), str(dest / ("presentmon" + src.suffix)))
                logs = sorted(set(glob.glob(str(ROOT / "out" / "rf2_state_*.csv"))) - logs_before)
                if logs:
                    say("joining frame times to lap distance")
                    fps_text = fps.analyse(dest / "presentmon.csv", Path(logs[-1]), dest)
                else:
                    fps_text = "fps: no lap logger file from this run, so frames could not be placed on the lap"
            except (Exception, SystemExit) as e:        # noqa: BLE001: the fps must never fail the run
                fps_text = f"fps: could not be worked out ({e}); rerun: python windows/fps.py --capture <run folder>"
        if capture_dir and not a.no_sheets:
            say("making the film-against-game sheets (a few minutes)")
            r = subprocess.run([PY, str(ROOT / "windows" / "lap_sheets.py"), "--capture", capture_dir], cwd=str(ROOT))
            if r.returncode == 0:
                os.startfile(str(ROOT / "out" / "sheets"))
    if fps_text:
        print("\n" + fps_text + "\n", flush=True)
    say("done. Tell Claude the run name:", a.name)


if __name__ == "__main__":
    main()
