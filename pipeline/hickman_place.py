"""Place bike onboard laps along the course: hick (Hickman 2023, flying lap) and todd (Davey Todd, helmet cam).

Reference only. Anchors are video seconds at recognised landmarks; between them a bike-tuned point-mass
model is stretched to hit each anchor. Writes work/hick/frames_placed.csv (t_s, station_m)."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import video_reference as vr

ANCHORS = [  # (video t_s, landmark)
    (8, "Start line"), (54, "Braddan Bridge"), (191, "Ballacraine"), (438, "Ballaugh Bridge"),
    (608, "Parliament Square"), (638, "Ramsey Hairpin"), (906, "Creg-ny-Baa"), (1005, "Finish line"),
]

FILMS = {
    "hick": dict(anchors=ANCHORS, t0=8, t1=1005),
    "todd": dict(t0=88, t1=1122, anchors=[(88, "Start line"), (127, "Quarterbridge"), (143, "Braddan Bridge"),
        (170, "Union Mills"), (286, "Ballacraine"), (541, "Ballaugh Bridge"), (718, "Parliament Square"),
        (747, "Ramsey Hairpin"), (1026, "Creg-ny-Baa"), (1122, "Finish line")]),
    # raised trailing (tail-pole) camera on a bike, slower lap (~21 min); camera rolls with the bike
    "trail": dict(t0=12, t1=1267, anchors=[(12, "Start line"), (80, "Braddan Bridge"), (250, "Ballacraine"),
        (565, "Ballaugh Bridge"), (776, "Parliament Square"), (813, "Ramsey Hairpin"), (1145, "Creg-ny-Baa"),
        (1267, "Finish line")]),
}

def main(film="hick"):
    cfg = FILMS[film]
    course = vr.load_course()
    lm = {l["name"]: l["station_m"] for l in vr.landmark_stations(course)}
    s, t = vr.speed_model(course, a_lat=14.0, a_acc=6.0, a_brk=11.0, v_max=88.0)
    f = vr.time_to_station([(a, lm[n]) for a, n in cfg["anchors"]], s, t)
    ts = np.arange(cfg["t0"], cfg["t1"] + 0.5, 1.0)
    out = pd.DataFrame({"t_s": ts, "station_m": np.round(f(ts), 0)})
    p = vr.ROOT / "work" / film / "frames_placed.csv"; out.to_csv(p, index=False)
    for (a, n), (b, m) in zip(cfg["anchors"], cfg["anchors"][1:]):
        print(f"{n:>18} -> {m:<18} {(lm[m]-lm[n])/(b-a)*3.6:5.0f} km/h")
    print(p)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "hick")
