"""Where advertising goes and which board each spot gets (artwork: pipeline/hoardings.py).

Slots come from assets/hoardings/hoardings.csv (config/hoardings.yaml). Boards are denser and favour
the house brands at the hotspots: the Grandstand, Bray Hill, Ballaugh, Parliament Square, the Bungalow,
Creg-ny-Baa, plus every named TV camera corner in config/cameras.yaml. Carriers:
    banner     printed boards along the race-day banner runs (every board)
    air_fence  printed covers on air fences / tyre barriers (half of them, all of them at hotspots)
    bridge     banners hung on the road side of bridge parapets (hotspot bridges always, others 60 %)
    footbridge the side panels of footbridges over the course (always)
    grandstand the Grandstand fascia and front wall (always)
"""
from __future__ import annotations

import csv
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
AD_HOTSPOTS_M = (300, 1300, 27750, 38450, 50600, 55450)   # Grandstand, Bray Hill, Ballaugh, Parliament Sq, Bungalow, Creg
HOT_RADIUS_M = 450.0
CARRIER_SHARE = {"banner": 1.0, "air_fence": 0.5, "bridge": 0.6, "footbridge": 1.0, "grandstand": 1.0}
HOT_SHARE = {"air_fence": 0.95, "bridge": 1.0}


@lru_cache(maxsize=1)
def slots():
    p = ROOT / "assets/hoardings/hoardings.csv"
    return list(csv.DictReader(p.open())) if p.exists() else []


PRINT_MAT = "ad_banner_print"       # the films' race-day banner print (config/dressing.yaml banner_boards.print), on boards
PRINT_MAT_SOFT = "ad_banner_print_soft"     # the same print on banner padding: soft to the crowd, as air_fence_blue was


@lru_cache(maxsize=1)
def banner_print():
    """config/dressing.yaml race_day.survey_barriers.banner_boards.print, with `art` resolved to a file, or None when
    the switch is off or the art is missing. The art is a private asset (private/ is git-ignored): it is never made or
    kept in the repository, and a machine without it draws the plain board colour as 0.30.0 did."""
    p = ROOT / "config/dressing.yaml"
    c = (((yaml.safe_load(p.read_text()) or {}).get("race_day") or {}).get("survey_barriers") or {}) if p.exists() else {}
    pr = ((c.get("banner_boards") or {}).get("print")) or {}
    if not pr.get("enabled", False):
        return None
    art = ROOT / str(pr.get("art", ""))
    if not str(pr.get("art", "")).startswith("private/") or not art.is_file():
        return None
    return {**pr, "art_path": art}


@lru_cache(maxsize=1)
def hotspots():
    """Station (m) of each hotspot: the fixed list plus the named TV cameras' corners."""
    out = list(AD_HOTSPOTS_M)
    cams, notes = ROOT / "config/cameras.yaml", ROOT / "data/pace_notes.csv"
    if cams.exists() and notes.exists():
        st = {r["corner"]: float(r["station_m"]) for r in csv.DictReader(notes.open()) if r.get("station_m")}
        for c in (yaml.safe_load(cams.read_text()) or {}).get("cameras", []):
            s = st.get(c.get("corner"))
            if s is not None:
                out.append(s + float(c.get("ahead_m", 0.0)) * 0.5)
    return tuple(out)


def is_hot(station_m):
    return min(abs(station_m - h) for h in hotspots()) < HOT_RADIUS_M


def ad_slot(station_m, carrier, salt=0, house_only=False):
    """Material for one board at `station_m`: ad_NN (af_ad_NN on air fences), or None for no advert. house_only: only
    the house brands (Chris, 14 Dec 2026, docs/landmarks-top20-decisions.md: the films' sponsors are not reproduced)."""
    ads = [a for a in slots() if a["house"] == "1"] if house_only else slots()
    if not ads:
        return None
    r = np.random.default_rng(int(station_m * 7.3) + len(carrier) * 1009 + salt)
    hot = is_hot(station_m)
    share = HOT_SHARE.get(carrier, CARRIER_SHARE.get(carrier, 0.0)) if hot else CARRIER_SHARE.get(carrier, 0.0)
    if r.random() > share:
        return None
    w = np.array([float(a["weight"]) * (3.0 if hot and a["house"] == "1" else 1.0) for a in ads])
    slot = ads[int(r.choice(len(ads), p=w / w.sum()))]["slot"]
    return f"af_{slot}" if carrier == "air_fence" else slot


def board_strip(lay, kind, mat, d, z0, z1, out, P, e=None, n=None, u_scale=1.0):
    """A printed strip along the 2D polyline d (already at the board's face), bottom z0 / top z1 per
    point, facing `out` (per-point 2D unit vectors). UV: u = metres along from the start (one print per
    4 m, set by the material), v 0 at the bottom to 1 at the top, reading left to right from the front."""
    d = np.asarray(d, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
    c = d[len(d) // 2]
    m = lay.mesh(kind, mat, *(c if e is None else (e, n)))
    # reading direction: u must increase to the viewer's right, i.e. along cross(up, out)
    t = d[-1] - d[0]
    o = np.mean(out, axis=0)
    flip = (t[0] * o[1] - t[1] * o[0]) > 0          # out x t > 0 means t runs to the viewer's left
    u = ((s[-1] - s) if flip else s) * u_scale     # u_scale 1/h for an h-metre-tall board (prints keep 4:1)
    for k in range(len(d) - 1):
        nn = np.array([*(out[k] + out[k + 1]) / 2, 0.0])
        pts = [P(*d[k], z0[k]), P(*d[k + 1], z0[k + 1]), P(*d[k + 1], z1[k + 1]), P(*d[k], z1[k])]
        m.face(pts, nn, [(u[k], 0.0), (u[k + 1], 0.0), (u[k + 1], 1.0), (u[k], 1.0)])
    return m


def board_runs(lay, kind, carrier, stations, d, z0, z1, out, P, piece_m=12.0, salt=0):
    """Split a run into ~piece_m boards, each its own slot (or none). Returns the number of boards."""
    d = np.asarray(d, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
    n_b, i0 = 0, 0
    while i0 < len(d) - 1:
        i1 = int(np.searchsorted(s, s[i0] + piece_m))
        i1 = min(max(i1, i0 + 1), len(d) - 1)
        mat = ad_slot(float(stations[i0]), carrier, salt=salt + i0)
        if mat:
            board_strip(lay, kind, mat, d[i0:i1 + 1], z0[i0:i1 + 1], z1[i0:i1 + 1], out[i0:i1 + 1], P)
            n_b += 1
        i0 = i1
    return n_b
