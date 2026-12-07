"""Move stations from one traced centreline to another.

Data logged against an earlier trace of the course (roadside log, measured widths, ride heights) is keyed
by distance along that trace. When the trace changes (the lap now takes the dip at Governor's Bridge) the
same place has a different station. Each old station is moved to the nearest point of the new line.

    from restation import Restation
    to_new = Restation(old_csv, new_csv)
    new_station = to_new(old_station)        # NaN where the old line is not on the new one
"""
from __future__ import annotations
import csv
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree


def _line(path: Path):
    rows = list(csv.DictReader(Path(path).open()))
    s = np.array([float(r["station_m"]) for r in rows])
    e = np.array([float(r["easting"]) for r in rows])
    n = np.array([float(r["northing"]) for r in rows])
    keep = np.r_[True, np.diff(s) > 0.01]
    return s[keep], e[keep], n[keep]


class Restation:
    def __init__(self, old_csv: Path, new_csv: Path, max_offset_m: float = 8.0, max_shift_m: float = 150.0):
        so, eo, no = _line(old_csv)
        sn, en, nn = _line(new_csv)
        self.old_length, self.new_length = float(so[-1]), float(sn[-1])
        self.identity = len(so) == len(sn) and np.allclose(eo, en) and np.allclose(no, nn)
        fo = np.arange(0.0, so[-1], 1.0)                    # the old line every metre
        fn = np.arange(0.0, sn[-1], 0.5)
        d, i = cKDTree(np.c_[np.interp(fn, sn, en), np.interp(fn, sn, nn)]).query(
            np.c_[np.interp(fo, so, eo), np.interp(fo, so, no)])
        new = fn[i]
        ok = (d <= max_offset_m) & (np.abs(new - fo) <= max_shift_m)    # same road, same part of the lap
        self._old, self._new = fo[ok], new[ok]

    def __call__(self, station):
        st = np.atleast_1d(np.asarray(station, float))
        if self.identity:
            return st
        out = np.interp(st, self._old, self._new)
        j = np.searchsorted(self._old, st).clip(1, len(self._old) - 1)
        gap = np.minimum(np.abs(st - self._old[j - 1]), np.abs(self._old[j] - st))
        return np.where(gap <= 2.0, out, np.nan)


def reference(cfg: dict, root: Path, work: Path):
    """The Restation for files keyed to data.station_reference, or None when there is no such line."""
    ref = (cfg.get("data") or {}).get("station_reference")
    if not ref or not (root / ref).exists():
        return None
    return Restation(root / ref, work / "data/course_centreline.csv")
