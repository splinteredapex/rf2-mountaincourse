"""Place the 2023 bike onboard (Hickman, BMW M1000RR, one flying lap, continuous) along the course.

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

def main():
    course = vr.load_course()
    lm = {l["name"]: l["station_m"] for l in vr.landmark_stations(course)}
    s, t = vr.speed_model(course, a_lat=14.0, a_acc=6.0, a_brk=11.0, v_max=88.0)
    f = vr.time_to_station([(a, lm[n]) for a, n in ANCHORS], s, t)
    ts = np.arange(8, 1005.5, 1.0)
    out = pd.DataFrame({"t_s": ts, "station_m": np.round(f(ts), 0)})
    p = vr.ROOT / "work" / "hick" / "frames_placed.csv"; out.to_csv(p, index=False)
    for (a, n), (b, m) in zip(ANCHORS, ANCHORS[1:]):
        print(f"{n:>18} -> {m:<18} {(lm[m]-lm[n])/(b-a)*3.6:5.0f} km/h")
    print(p)

if __name__ == "__main__":
    main()
