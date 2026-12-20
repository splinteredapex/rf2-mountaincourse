"""Log the race phase and start lights while rFactor 2 runs, to see where a race start stops.

    python windows/rf2_state.py

Needs the shared-memory plugin on in ModDev: in ModDev\\UserData\\player\\CustomPluginVariables.JSON,
"rFactor2SharedMemoryMapPlugin64.dll": {" Enabled": 1}. Prints a line whenever the session, phase,
yellow state or start lights change, and writes twice a second to out/rf2_state_<time>.csv,
with the player's lap distance (for placing lap stills, windows/capture_lap.ps1, and frames, windows/fps.py;
the time column has milliseconds from 13 Dec).
Stops when rFactor 2 closes.

Offsets are from the plugin's rF2Scoring buffer (#pragma pack 4; header of three 4-byte fields,
then rF2ScoringInfo). The track name is printed first, as a check that the offsets are right.
"""
import csv
import mmap
import os
import struct
import subprocess
import time
from datetime import datetime

NAME = "$rFactor2SMMP_Scoring$"
SIZE = 128
FULL = 560 + 128 * 584       # rF2Scoring: 12-byte header + 548-byte info + 128 vehicles of 584 (measured; a bigger view is refused)
VEH0 = 560                   # first vehicle record: 12-byte header + 548-byte rF2ScoringInfo
PHASES = {0: "before session", 1: "reconnaissance laps", 2: "grid walk-through", 3: "formation lap",
          4: "start-light countdown", 5: "green flag", 6: "full-course yellow / safety car",
          7: "session stopped", 8: "session over", 9: "paused"}
YELLOW = {-1: "invalid", 0: "none", 1: "pending", 2: "pits closed", 3: "pit lead lap", 4: "pits open",
          5: "last lap", 6: "resume", 7: "race halt"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq rFactor2*"], capture_output=True, text=True).stdout
    return "rFactor2" in out


def _name_at(b, o):
    raw = b[o:o + 32].split(b"\0")[0]
    return raw.decode("latin-1") if 2 <= len(raw) < 32 and all(32 <= c < 127 for c in raw) else None


def vehicle_stride(b, n):
    """Bytes between vehicle records: the step at which every record has a small id and a printable name."""
    for stride in range(400, 1000, 4):
        if all(0 <= struct.unpack_from("<i", b, VEH0 + k * stride)[0] < 1000 and _name_at(b, VEH0 + 4 + k * stride)
               for k in range(min(n, 4))):
            return stride
    return None


def player_lapdist(b, n, stride, player):
    """Lap distance (m) of the vehicle whose driver name is the player's: mLapDist sits 104 bytes into a record."""
    for k in range(n):
        o = VEH0 + k * stride
        if _name_at(b, o + 4) == player:
            return round(struct.unpack_from("<d", b, o + 104)[0], 1)
    return None


def cars(b, n, stride):
    """Every car's scoring record (rF2VehicleScoring, plugin header rF2State.h, pack 4): offsets from
    the record start. mLapDist (+104) was checked against the steward's trace on Loch Drummond (Run 14)."""
    out = []
    if not stride:
        return out
    for k in range(n):
        o = VEH0 + k * stride
        laps, sector, finish = struct.unpack_from("<hbb", b, o + 100)   # mFinishStatus: 0 none, 1 finished, 2 DNF, 3 DQ
        vx, vy, vz = struct.unpack_from("<ddd", b, o + 288)            # mLocalVel (m/s)
        lapdist, lateral, edge = struct.unpack_from("<ddd", b, o + 104)
        is_player, control, in_pits, place = struct.unpack_from("<?b?B", b, o + 196)
        px, py, pz = struct.unpack_from("<ddd", b, o + 264)        # mPos (world metres)
        out.append(dict(slot=k, id=struct.unpack_from("<i", b, o)[0], name=_name_at(b, o + 4) or "",
                        laps=laps, sector=sector, lapdist=round(lapdist, 1), lateral=round(lateral, 2),
                        track_edge=round(edge, 2), in_pits=int(in_pits), place=place,
                        player=int(is_player), control=control,
                        x=round(px, 1), y=round(py, 1), z=round(pz, 1), finish=finish,
                        speed=round((vx * vx + vy * vy + vz * vz) ** 0.5, 1)))
    return out


def read(m, stride=None):
    m.seek(0)
    b = m.read(FULL)
    track = b[12:76].split(b"\0")[0].decode("latin-1")
    session, et = struct.unpack_from("<id", b, 76)
    track_len = struct.unpack_from("<d", b, 100)[0]          # rF2ScoringInfo.mLapDist: the track length
    nveh, phase, yellow = struct.unpack_from("<iBb", b, 116)
    start_light, red_lights, realtime = struct.unpack_from("<BB?", b, 125)
    player = b[128:160].split(b"\0")[0].decode("latin-1")
    stride = stride or (vehicle_stride(b, nveh) if nveh >= 2 else None)
    lapdist = player_lapdist(b, nveh, stride, player) if stride else None
    return dict(track=track, track_len=round(track_len, 1), session=session, et=round(et, 1), vehicles=nveh,
                phase=phase, yellow=yellow, start_light=start_light, red_lights=red_lights, realtime=realtime,
                lapdist=lapdist, _stride=stride, _b=b)


def main():
    out = os.path.join(ROOT, "out", f"rf2_state_{datetime.now():%Y%m%d_%H%M}.csv")
    out_cars = out.replace("rf2_state_", "rf2_cars_")             # one row per car per second
    os.makedirs(os.path.dirname(out), exist_ok=True)
    print("waiting for rFactor 2 and the shared-memory plugin ...")
    m = None
    while m is None:
        try:
            m = mmap.mmap(-1, FULL, tagname=NAME, access=mmap.ACCESS_READ)
            if not read(m)["track"]:
                m.close()
                m = None
                raise OSError
        except OSError:
            time.sleep(1)
    last, first, stride, tick = None, True, None, 0
    with open(out, "w", newline="") as f, open(out_cars, "w", newline="") as fc:
        w = None
        wc = None
        while running():
            s = read(m, stride)
            stride = s.pop("_stride") or stride
            b = s.pop("_b")
            tick += 1
            if tick % 2 == 0 and stride:
                for c in cars(b, s["vehicles"], stride):
                    row = {"time": f"{datetime.now():%H:%M:%S.%f}"[:-3], "et": s["et"], "phase": s["phase"], **c}
                    if wc is None:
                        wc = csv.DictWriter(fc, fieldnames=list(row))
                        wc.writeheader()
                    wc.writerow(row)
                fc.flush()
            if first:
                print(f"track: {s['track']!r}, length {s['track_len']} m (if these are wrong, so are the offsets)")
                first = False
            if w is None:
                w = csv.DictWriter(f, fieldnames=["time"] + list(s))
                w.writeheader()
            w.writerow({"time": f"{datetime.now():%H:%M:%S.%f}"[:-3], **s})   # ms: windows/fps.py joins frames to it
            f.flush()
            key = (s["session"], s["phase"], s["yellow"], s["start_light"], s["red_lights"], s["realtime"])
            if key != last:
                print(f"{datetime.now():%H:%M:%S} et {s['et']:7.1f}  session {s['session']}  "
                      f"phase {s['phase']} ({PHASES.get(s['phase'], '?')})  yellow {YELLOW.get(s['yellow'], s['yellow'])}  "
                      f"lights {s['start_light']}/{s['red_lights']}  in car {s['realtime']}  cars {s['vehicles']}",
                      flush=True)
                last = key
            time.sleep(0.5)
    print(f"rFactor 2 closed; log in {out}")


if __name__ == "__main__":
    main()
