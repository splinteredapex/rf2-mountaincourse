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
    # road car on open roads, 5 parts joined (master t = 0, 664, 1328, 1992, 2652 s). On-screen captions
    # lead the named corner by 5-15 s, so anchors are the frames where the car is at the corner (checked by
    # eye), at stations from data/pace_notes.csv (map-snapped). The car leaves the course at Governor's
    # Bridge (open-road roundabout, no dip), so the placement stops there.
    "car": dict(t0=1, t1=3246, model=dict(a_lat=3.0, a_acc=1.5, a_brk=3.0, v_max=28.0), anchors=[
        (1, 0.0), (156, 1948.0), (205, 2626.0), (280, 4184.0), (757, 12264.0), (1322, 22937.0), (1589, 27474.0), (1843, 32244.0),
        (2172, 38162.0), (2257, 39342.0), (2348, 40950.0), (2738, 49594.0), (3005, 55446.0), (3246, 59866.0)]),
}

def main(film="hick"):
    cfg = FILMS[film]
    course = vr.load_course()
    lm = {l["name"]: l["station_m"] for l in vr.landmark_stations(course)}
    s, t = vr.speed_model(course, **cfg.get("model", dict(a_lat=14.0, a_acc=6.0, a_brk=11.0, v_max=88.0)))
    st = lambda n: n if isinstance(n, float) else lm[n]
    f = vr.time_to_station([(a, st(n)) for a, n in cfg["anchors"]], s, t)
    ts = np.arange(cfg["t0"], cfg["t1"] + 0.5, 1.0)
    out = pd.DataFrame({"t_s": ts, "station_m": np.round(f(ts), 0)})
    p = vr.ROOT / "work" / film / "frames_placed.csv"; out.to_csv(p, index=False)
    for (a, n), (b, m) in zip(cfg["anchors"], cfg["anchors"][1:]):
        print(f"{n!s:>18} -> {m!s:<18} {(st(m)-st(n))/(b-a)*3.6:5.0f} km/h")
    print(p)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "hick")
