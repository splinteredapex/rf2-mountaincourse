"""The game's lap distance as course stations: one helper for every tool that places logged data on the course.

rF2's lap distance (the logger's `lapdist`, rF2 mVehicle.mLapDist) is not a station:
  - it starts at the timing line, which is `sections.lap.finish_m` from station 0 (config/course.yaml, -150 since
    11 Dec), so lapdist 0 = built station 60,640 and built station 0 = lapdist ~150;
  - it is measured in 3D along the AI waypoints (each waypoint's `wp_score` in the .aiw), so a lap is 60,822.7 m
    against the 60,790.1 m plan centreline, and the stretch varies with the gradient.
This maps one to the other through the built .aiw: lap waypoint i stands at built station finish_m + i * lap / n
(pipeline/aiw.py) and its wp_score is its lap distance. Without the .aiw it falls back to the 3D length of
build/lap/centreline.csv from the timing line (within ~2 m of the .aiw). Checked against the 13 Dec 0.19.2 lap
(docs/capture-review-0.19.2.md): the driver's corner speed minima and the Quarterbridge and Braddan frames.

Built stations are those of build/lap/centreline.csv (`station_m`); map stations (`map_station_m`, as in
data/pace_notes.csv and the films' frames_placed.csv) are converted with the same file.
"""
from __future__ import annotations
import csv
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _finish_m(root: Path, section: str) -> float:
    """sections.<section>.finish_m from config/course.yaml (0 if unset)."""
    text = (root / "config/course.yaml").read_text(encoding="utf-8")
    try:
        import yaml
        return float(((yaml.safe_load(text).get("sections") or {}).get(section) or {}).get("finish_m", 0.0))
    except ImportError:                                  # plain scan: the section's own finish_m line
        m = re.search(rf"^sections:.*?^  {section}:\s*(?:#.*)?$(.*?)(?=^  \S|\Z)", text, re.M | re.S)
        f = re.search(r"^\s+finish_m:\s*(-?[\d.]+)", m.group(1), re.M) if m else None
        return float(f.group(1)) if f else 0.0


class Stations:
    """Lap distance <-> built station <-> map station, for one built section (default: the lap)."""

    def __init__(self, root: Path = ROOT, section: str = "lap", aiw: Path | None = None):
        cl = list(csv.DictReader((root / f"build/{section}/centreline.csv").open()))
        self.built = np.array([float(r["station_m"]) for r in cl])
        self.mapst = np.array([float(r["map_station_m"]) for r in cl])
        xyz = np.array([[float(r["x_east"]), float(r["y_north"]), float(r["z_up"])] for r in cl])
        self.lap = float(self.built.max())
        self.lap_map = float(self.mapst.max())
        self._map_unwrapped = np.unwrap(self.mapst, period=self.lap_map)
        self.finish_m = _finish_m(root, section)
        self.org = self.finish_m % self.lap               # built station of the timing line (lapdist 0)
        if aiw is None:
            hits = sorted((root / f"build/{section}/rf2").glob("*/*/*.aiw"))
            aiw = hits[0] if hits else None
        self.source = "centreline"
        if aiw is not None and Path(aiw).exists():
            sc = np.array([float(m.group(1)) for m in
                           re.finditer(r"^wp_score=\(\d+,([-\d.]+)\)", Path(aiw).read_text(errors="replace"), re.M)])
            m = re.search(r"^lap_length=([\d.]+)", Path(aiw).read_text(errors="replace"), re.M)
            if len(sc) > 2 and m:
                n = 2 + int(np.argmax(np.diff(sc[1:]) < 0)) if (np.diff(sc[1:]) < 0).any() else len(sc)
                self.game_lap = float(m.group(1))
                self.lapdist_k = np.r_[0.0, sc[1:n], self.game_lap]       # waypoint 0 holds the lap length
                self.plan_k = np.arange(n + 1) * self.lap / n              # plan metres from the timing line
                self.source = f"{Path(aiw).name} ({n} lap waypoints)"
        if self.source == "centreline":
            k = np.argsort((self.built - self.org) % self.lap)
            plan = ((self.built - self.org) % self.lap)[k]
            seg = np.sqrt((np.diff(xyz[k], axis=0) ** 2).sum(1))
            self.plan_k = np.r_[plan, self.lap]
            self.lapdist_k = np.r_[0.0, np.cumsum(seg), np.cumsum(seg)[-1] + float(np.linalg.norm(xyz[k[0]] - xyz[k[-1]]))]
            self.game_lap = float(self.lapdist_k[-1])

    # lap distance (game) <-> built station
    def station(self, lapdist):
        """Built station (m) of a game lap distance; nan stays nan."""
        d = np.mod(np.asarray(lapdist, dtype=float), self.game_lap)
        return np.mod(self.org + np.interp(d, self.lapdist_k, self.plan_k), self.lap)

    def lapdist(self, station):
        """Game lap distance (m) of a built station."""
        p = np.mod(np.asarray(station, dtype=float) - self.org, self.lap)
        return np.interp(p, self.plan_k, self.lapdist_k)

    # built station <-> map station
    def to_map(self, built):
        return np.mod(np.interp(np.asarray(built, dtype=float), self.built, self._map_unwrapped), self.lap_map)

    def to_built(self, map_m):
        """Built station nearest a map station."""
        m = np.asarray(map_m, dtype=float)
        if m.ndim == 0:
            return float(self.built[np.argmin(np.abs((self.mapst - m + self.lap_map / 2) % self.lap_map - self.lap_map / 2))])
        return np.array([self.to_built(x) for x in m])


if __name__ == "__main__":
    s = Stations()
    print(f"built lap {s.lap:.1f} m, game lap {s.game_lap:.1f} m, timing line at station {s.org:.1f} "
          f"(finish_m {s.finish_m:+.0f}), from {s.source}")
    for d in (0, 150, 1945, 30000, 60672.6, 60822.7):
        print(f"  lapdist {d:8.1f} -> built station {float(s.station(d)):8.1f}")
