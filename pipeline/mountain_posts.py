"""The Mountain's edge marker posts, post by post from the films (T-084 round 2, 20 Dec 2026).

Chris, drive of 0.39.1 (18 Dec): "I feel like the right hand edge of the mountain road has more regularly space white
posts with black and red tops; review their placement". Round 1 drew them by a rule (every 40-60 m, from frames read
every 10 m). Round 2 timed every post in the 2025 360 lap film (docs/mountain-edge.md, "Round 2"): on the open moor
they stand about 9-10 m apart, one per centre-line dash and gap, not 40-60 m. data/mountain_marker_posts.csv holds
one row per post (lap station, side, set-back, band, SEEN or ESTIMATED); this module draws them.

Switches (config/course.yaml scenery):
- mountain_posts_film (data file: mountain_posts_data): the Mountain's posts come from the data file. Inside mountain_marker_posts'
  from_m-to_m the switch's rows (the round 1 rule) are not drawn. false = the round 1 rows, as lap 0.40.16.
- mountain_post_look_2025: the post as the 2025 films show it (a black foot, a black top band carrying a reflector on
  the face to the traffic: white on the right-hand posts, red on the left; the right-hand posts show red on the face to
  the road). false = 0.40.16's post (white, a black band and a red band all round, white tip).
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

import street_furniture as sf
from landmark_models import _abox, rect

KIND = "Furniture"


def load(path):
    """Rows of the data file as dicts (station_m float, side, beyond_m, height_m, band)."""
    p = Path(path)
    if not p.exists():
        return []
    out = []
    for r in csv.DictReader(p.open(encoding="utf-8")):
        try:
            out.append({"station_m": float(r["station_m"]), "side": r["side"].strip().upper(),
                        "beyond_m": float(r.get("beyond_m") or 0.8), "height_m": float(r.get("height_m") or 1.0),
                        "band": (r.get("band") or "black").strip(), "status": (r.get("status") or "").strip(),
                        "source": ("%s %s s" % (r.get("film") or "", r.get("film_t_s") or "")).strip()})
        except (KeyError, ValueError):
            continue
    return out


def on(cfg, key):
    """True when scenery switch `key` (a dict with enabled, or a bool) is on."""
    v = (cfg or {}).get(key)
    if isinstance(v, dict):
        return bool(v.get("enabled", False))
    return bool(v)


def post(lay, x, y, z, t, f, P, h=1.0, side="R", band="black", look2025=True):
    """One marker post at ground (x, y, z); t along the road (race direction), f from the post towards the road.

    look2025 (scenery.mountain_post_look_2025): white body 0.12 m square, a black foot to 0.2 m, a black top band of
    0.3 m with the reflector on the face to the traffic (white on a right-hand post, red on a left-hand one) and the
    other colour on the far face (SEEN 360 lap 2025 2912.6 and 2921.9-2922.7 s ahead, zoomed;
    the 2025 Mountain drive 185 s; left posts at Brandywell 3202-3216 s). Sizes ESTIMATED from the frames (a post about
    1 m high beside a 0.1 m edge line). Else the 0.40.16 post (dressing.marker_posts)."""
    hd = sf._hd(t)
    if not look2025:
        _abox(lay, KIND, "frame_white", x, y, z - 0.1, P, 0.12, 0.12, h + 0.1, hd)
        if band == "red":
            _abox(lay, KIND, "sign_red", x, y, z + h - 0.3, P, 0.13, 0.13, 0.25, hd)
        else:
            _abox(lay, KIND, "trim_black", x, y, z + h - 0.35, P, 0.13, 0.13, 0.15, hd)
            _abox(lay, KIND, "sign_red", x, y, z + h - 0.18, P, 0.13, 0.13, 0.1, hd)
        return
    _abox(lay, KIND, "frame_white", x, y, z + 0.2, P, 0.12, 0.12, h - 0.5, hd, top=False)
    _abox(lay, KIND, "trim_black", x, y, z - 0.1, P, 0.125, 0.125, 0.3, hd, top=False)
    _abox(lay, KIND, "trim_black", x, y, z + h - 0.3, P, 0.125, 0.125, 0.3, hd)
    t = np.asarray(t, float)
    f = np.asarray(f, float)
    c = np.array([x, y])
    lat = np.array([-t[1], t[0]])                       # across the road, either way: the face's own width
    z0, z1 = z + h - 0.25, z + h - 0.07
    # the face to the traffic (the driver comes from behind: -t)
    front = c - t * 0.066
    rect(lay, "steel_white" if side == "R" else "sign_red", (x, y), front - lat * 0.04, front + lat * 0.04, z0, z1,
         -t, P, 0.0, KIND)
    # the far face, to the oncoming traffic: red on a right-hand post, white on a left-hand one (ESTIMATED: the UK
    # rule, the post being on the oncoming driver's left or right). The face to the road carries none: the 360 lap
    # 2025 2921.9-2922.7 s, zoomed, shows a white body and black band from the approach and across (0.40.16 drew red)
    back = c + t * 0.066
    rect(lay, "sign_red" if side == "R" else "steel_white", (x, y), back + lat * 0.04, back - lat * 0.04, z0, z1,
         t, P, 0.0, KIND)


def draw(dress, data, look2025):
    """Draws every post of the data file that falls on this build (lap stations, through Dressing.idx). Returns the
    number drawn. Posts on a junction mouth or the pit are left out (as dressing.marker_posts)."""
    sc = dress.sc
    root = getattr(sc, "work", sc.root)
    rows = load(Path(root) / (data or "data/mountain_marker_posts.csv"))
    n = 0
    lo, hi = float(np.min(dress.data_station())), float(np.max(dress.data_station()))
    for r in rows:
        if not lo - 1.0 <= r["station_m"] <= hi + 1.0:
            continue
        i = dress.idx(r["station_m"])
        if i is None:
            continue
        col = 0 if r["side"] == "L" else 1
        if dress.block[i, col] or sc.pit_rows[i]:
            continue
        x, y, z, t, f = dress.at(int(i), col, r["beyond_m"])
        post(dress.lay, x, y, z, t, f, dress.P, h=r["height_m"], side=r["side"], band=r["band"], look2025=look2025)
        dress.log("marker_post", int(i), col, r["source"] or "film", r["status"])
        n += 1
    sc.stats["mountain_posts_film"] = n
    return n
