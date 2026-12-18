"""Landmarks in the far view from the Mountain (T-052, 18 Dec 2026; docs/far-view.md "The Mountain, round 2").

Called by pipeline/horizon.py; the objects go into scenery_horizon.obj. Chris, 17 Dec: the distant views over the
Mountain are "critical for immersion" and "far too basic". Round 1 (T-029) put the moor's colours right; this adds
what a regular knows stands in the view and the model lacked:

  FarMasts_*   the masts on the skyline (data/far_marks.csv): Snaefell's two summit towers, the mast above
               Creg-ny-Baa, Carnane and Beary Park. A tapering square shaft, a wider band where the aerials hang, a
               thin pole on top; solid faces about half the lattice's width, so its coverage against the sky is about
               a lattice's (ESTIMATED). Atlas colours (bld_wall, legacy shader): no vertex colour needed.
  FarRail_*    the Snaefell Mountain Railway's bed where it runs further than near_m from the course (the near part,
               ballast, rails and poles, is landmarks.py's tramway, drawn to 600 m): a dark strip on the hillside, as
               the 2023 film shows it across the slope opposite the Verandah (1001.8 s) and climbing from the Bungalow
               (1028 s). Position: the map (OpenStreetMap via Overture, ODbL); width and colour ESTIMATED.
  FarPoles_*   its overhead-line poles beyond the near tramway's poles (landmarks detail_m), every pole_spacing_m,
               drawn to performance.draw_m FarPoles (they are under a pixel wide beyond that).
  FarCoasts_*  the land across the sea (Galloway, Cumbria, Wales, the Mournes) as a faint backdrop, from the skyline
               tools/far_coasts.py measured over the Copernicus heights from above the Bungalow (data/far_coasts.csv).
               The game's world is flat and drawn to 40 km, so the coasts 80-140 km off are drawn nearer, as a gentle
               slope from near_m to far_m from that eye whose top edge stands at the skyline's angle and whose foot
               sits on the sea's horizon; lying almost flat, it is lit as the sea is, not dark on the shaded side. Its
               own switch (coasts.enabled): they show only on clear days. Colour ESTIMATED (pale atlas blue).

Knobs: config/course.yaml horizon.far_marks (each part has its own `enabled`; false = as 0.37.0).
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]

DEFAULTS = {
    "masts": {"enabled": True, "file": "data/far_marks.csv", "width_k": 0.5, "tile_m": 6000.0},
    "coasts": {"enabled": True, "file": "data/far_coasts.csv", "eye": [239633.0, 486813.0, 422.0], "near_m": 27000.0,
               "far_m": 33000.0, "look": "pastel_blue", "max_gap_deg": 1.0},
    "mountain_railway": {"enabled": True, "names": ["Snaefell Mountain Railway"], "near_m": 400.0, "width_m": 3.2,
                         "lift_m": 0.4, "step_m": 12.0, "look": "tram_rail", "tile_m": 1500.0,
                         "poles": {"enabled": True, "from_m": 90.0, "spacing_m": 30.0, "height_m": 7.4, "width_m": 0.3,
                                   "side_m": 2.2, "look": "pole_wood", "arm_m": 3.6, "arm_look": "pot_terracotta"}},
}


def settings(c: dict | None) -> dict:
    """horizon.far_marks over DEFAULTS, one level of nesting deep (and the poles' block)."""
    c = c or {}
    out = {}
    for k, v in DEFAULTS.items():
        out[k] = {**v, **(c.get(k) or {})}
    mr = out["mountain_railway"]
    mr["poles"] = {**DEFAULTS["mountain_railway"]["poles"], **((c.get("mountain_railway") or {}).get("poles") or {})}
    return out


def read_marks(path: Path) -> list[dict]:
    """data/far_marks.csv rows with numbers parsed; rows without a height are skipped."""
    out = []
    if not path.exists():
        return out
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if not (r.get("height_m") or "").strip():
            continue
        out.append({**r, "east": float(r["east"]), "north": float(r["north"]), "height_m": float(r["height_m"]),
                    "base_w_m": float(r.get("base_w_m") or 0) or float(r["height_m"]) * 0.06})
    return out


class Faces:
    """Faces in atlas cells (styles.cell_uv, centre UVs: a flat colour each) for one material."""

    def __init__(self):
        self.v, self.uv, self.f = [], [], []

    def add(self, pts, look):
        import styles
        k = len(self.v)
        self.v.extend(pts)
        self.uv.extend(styles.cell_uv(look, False, len(pts)))
        self.f.append((k, k + 1, k + 2))
        if len(pts) == 4:
            self.f.append((k, k + 2, k + 3))

    def box(self, x, y, z0, z1, w0, w1, look, axis=0.0):
        """A tapering square shaft (four sides, no caps) centred on (x, y) from z0 to z1, w0 wide at the foot and w1 at
        the top, turned by axis radians."""
        c, s = np.cos(axis), np.sin(axis)
        def corners(w):
            h = w / 2
            return [(x + c * a - s * b, y + s * a + c * b) for a, b in ((-h, -h), (h, -h), (h, h), (-h, h))]
        lo, hi = corners(w0), corners(w1)
        for k in range(4):
            j = (k + 1) % 4
            self.add([(*lo[k], z0), (*lo[j], z0), (*hi[j], z1), (*hi[k], z1)], look)

    def tris(self):
        return len(self.f)


def masts(out, c, ground, origin, rows) -> dict:
    """FarMasts_<n>: every row of data/far_marks.csv, one object per tile_m square. Returns stats."""
    e0, n0, z0 = origin
    tiles: dict = {}
    k_ = float(c["width_k"])
    for r in rows:
        x, y, h = r["east"], r["north"], r["height_m"]
        zg = float(np.min(ground(np.array([x - 3, x + 3, x, x]), np.array([y, y, y - 3, y + 3]))))
        w0 = r["base_w_m"] * k_
        kind = (r.get("kind") or "lattice").strip()
        f = tiles.setdefault((int(x // c["tile_m"]), int(y // c["tile_m"])), Faces())
        ax = np.radians(float(r.get("turn_deg") or 0.0))
        if kind == "guyed":                              # a thin even shaft, the aerials at the top
            f.box(x, y, zg - 0.5, zg + h * 0.9, w0, w0, "steel_grey", ax)
            f.box(x, y, zg + h * 0.82, zg + h * 0.9, w0 * 1.6, w0 * 1.6, "steel_white", ax)
            f.box(x, y, zg + h * 0.9, zg + h, w0 * 0.3, w0 * 0.2, "steel_grey", ax)
        else:                                            # a lattice tower tapering to about 40 % at its top
            top = zg + h * 0.88
            f.box(x, y, zg - 0.5, top, w0, w0 * 0.4, "steel_grey", ax)
            f.box(x, y, zg + h * 0.72, zg + h * 0.86, w0 * 0.75, w0 * 0.6, "steel_white", ax)   # the aerials
            f.box(x, y, top, zg + h, w0 * 0.12, w0 * 0.06, "steel_grey", ax)
    n_t, tri = 0, 0
    for key in sorted(tiles):
        f = tiles[key]
        n_t += 1
        v = np.array(f.v) - np.array([e0, n0, z0])
        out.add(f"FarMasts_{n_t:02d}", "bld_wall", v, np.array(f.uv), np.array(f.f), shift=False)
        tri += f.tris()
    return {"far_masts": len(rows), "far_mast_objects": n_t, "far_mast_triangles": tri}


def mountain_railway(out, c, ground, origin, root, course_line) -> dict:
    """FarRail_<n> (the bed) and FarPoles_<n> (the overhead line's poles) of the mapped Snaefell Mountain Railway where
    it lies further from the course than near_m (bed) or poles.from_m (poles). Returns stats."""
    import shapely
    import scenery as sc
    e0, n0, z0 = origin
    names = set(c.get("names") or [])
    area = course_line.buffer(20000.0)
    segs = [g for r, g in sc.load(root / "data/raw/iom_segments.parquet", area,
                                  lambda r: r.get("subtype") == "rail" and r.get("class") == "light_rail"
                                  and ((r.get("names") or {}).get("primary") if r.get("names") else None) in names)]
    segs = [p for g in segs for p in getattr(g, "geoms", [g]) if p.geom_type == "LineString" and p.length > 200]
    near, lift, half = float(c["near_m"]), float(c["lift_m"]), float(c["width_m"]) / 2
    pc = c["poles"]
    T = float(c["tile_m"])
    beds: dict = {}
    poles: dict = {}
    bed_m = 0.0
    n_poles = 0
    for k_seg, g in enumerate(sorted(segs, key=lambda g_: -g_.length)):
        d = np.asarray(shapely.segmentize(g, float(c["step_m"])).coords)[:, :2]
        dist = shapely.distance(shapely.points(d), course_line)
        tt = np.gradient(d, axis=0)
        tt /= np.maximum(np.linalg.norm(tt, axis=1, keepdims=True), 1e-9)
        nrm = np.c_[-tt[:, 1], tt[:, 0]]
        z = ground(d[:, 0], d[:, 1]) + lift
        for j in range(len(d) - 1):
            if min(dist[j], dist[j + 1]) < near:
                continue
            a0, a1 = d[j] + nrm[j] * half, d[j + 1] + nrm[j + 1] * half
            b0, b1 = d[j] - nrm[j] * half, d[j + 1] - nrm[j + 1] * half
            f = beds.setdefault((int(d[j, 0] // T), int(d[j, 1] // T)), Faces())
            f.add([(*b0, z[j]), (*b1, z[j + 1]), (*a1, z[j + 1]), (*a0, z[j])], c["look"])
            bed_m += float(np.linalg.norm(d[j + 1] - d[j]))
        if not pc.get("enabled", True) or k_seg > 0:
            continue                                     # one row of poles, beside the longest track
        s_all = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
        for s_ in np.arange(float(pc["spacing_m"]) / 2, s_all[-1], float(pc["spacing_m"])):
            i = int(np.searchsorted(s_all, s_) - 1)
            i = min(max(i, 0), len(d) - 2)
            if dist[i] < float(pc["from_m"]):
                continue
            p = d[i] + (d[i + 1] - d[i]) * (s_ - s_all[i]) / max(s_all[i + 1] - s_all[i], 1e-6) + nrm[i] * float(pc["side_m"])
            zg = float(ground(np.array([p[0]]), np.array([p[1]]))[0])
            f = poles.setdefault((int(p[0] // T), int(p[1] // T)), Faces())
            w = float(pc["width_m"])
            ax = float(np.arctan2(tt[i, 1], tt[i, 0]))
            f.box(p[0], p[1], zg - 0.3, zg + float(pc["height_m"]), w, w * 0.7, pc["look"], ax)
            # the cross-arm over the tracks: a thin bar from the pole across (2023 film 1028 s; photograph Geograph 8385399)
            za = zg + float(pc["height_m"]) - 0.9
            q0, q1 = p, p - nrm[i] * float(pc["arm_m"])
            o = np.array([-nrm[i, 1], nrm[i, 0]]) * 0.06
            f.add([(*(q0 - o), za), (*(q1 - o), za), (*(q1 - o), za + 0.14), (*(q0 - o), za + 0.14)], pc["arm_look"])
            n_poles += 1
    n_b = n_p = tri = 0
    for key in sorted(beds):
        n_b += 1
        f = beds[key]
        out.add(f"FarRail_{n_b:02d}", "bld_wall", np.array(f.v) - np.array([e0, n0, z0]), np.array(f.uv), np.array(f.f), shift=False)
        tri += f.tris()
    for key in sorted(poles):
        n_p += 1
        f = poles[key]
        out.add(f"FarPoles_{n_p:02d}", "bld_wall", np.array(f.v) - np.array([e0, n0, z0]), np.array(f.uv), np.array(f.f), shift=False)
        tri += f.tris()
    return {"far_rail_m": round(bed_m), "far_rail_poles": n_poles, "far_rail_objects": n_b + n_p, "far_rail_triangles": tri}


def coasts(out, c, origin, root) -> dict:
    """FarCoasts_01: the land across the sea as a pale strip (see the module notes). Returns stats."""
    import math
    e0, n0, z0 = origin
    path = root / c["file"]
    if not path.exists():
        return {"far_coast_rows": 0}
    rows = [r for r in csv.DictReader(l for l in open(path, encoding="utf-8") if not l.startswith("#"))]
    head = open(path, encoding="utf-8").readline()
    dip = float(head.split("sea horizon ")[1].split(" deg")[0]) if "sea horizon" in head else -0.6
    ex, ey, ez = (float(v) for v in c["eye"])
    a0, a1 = float(c["near_m"]), float(c["far_m"])
    f = Faces()
    az = [float(r["azimuth_deg"]) for r in rows]
    ang = [float(r["angle_deg"]) for r in rows]
    for k in range(len(rows)):
        j = (k + 1) % len(rows)
        gap = (az[j] - az[k]) % 360
        if gap == 0 or gap > float(c["max_gap_deg"]):
            continue                                  # open sea between two coasts
        pts = []
        for i_, d_, zf in ((k, a0, None), (j, a0, None), (j, a1, 1), (k, a1, 1)):
            a = math.radians(az[i_])
            t = math.tan(math.radians(ang[i_] if zf else dip))
            pts.append((ex + math.sin(a) * d_, ey + math.cos(a) * d_, ez + d_ * t))
        f.add(pts, c["look"])
    if not f.f:
        return {"far_coast_rows": len(rows)}
    out.add("FarCoasts_01", "bld_wall", np.array(f.v) - np.array([e0, n0, z0]), np.array(f.uv), np.array(f.f), shift=False)
    return {"far_coast_rows": len(rows), "far_coast_triangles": f.tris()}


def build(out, cfg_far_marks, ground, origin, root, course_line) -> dict:
    """Everything above that is switched on. Returns stats for horizon_info.yaml."""
    c = settings(cfg_far_marks)
    stats = {}
    if c["masts"].get("enabled", True):
        stats.update(masts(out, c["masts"], ground, origin, read_marks(root / c["masts"]["file"])))
    if c["mountain_railway"].get("enabled", True):
        stats.update(mountain_railway(out, c["mountain_railway"], ground, origin, root, course_line))
    if c["coasts"].get("enabled", True):
        stats.update(coasts(out, c["coasts"], origin, root))
    return stats
