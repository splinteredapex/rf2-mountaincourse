"""Trackside dressing at real density (config/dressing.yaml): telegraph poles and overhead wires, street
lamps by area, front garden walls with driveways and gates, field gates at farm tracks, grit bins,
bollards, benches, bins and bus stops, petrol forecourts, race-week marshal posts, TV towers,
spectator enclosures and padding, and woodland depth (far crowns, understorey, scrubby edges).

Runs inside Scenery.build after the walls, hedges and logged items, so it only fills what is still
empty. Every item goes to build/lap/dressing_items.csv with its station, side and source
("map" = OpenStreetMap / Overture, "rule" = placed by a rule in config/dressing.yaml, ESTIMATED).
"""
from __future__ import annotations
import csv
import math
import re
from pathlib import Path

import numpy as np
import shapely
import yaml
from shapely.geometry import Point

import piers_gates as pg_mod
import street_furniture as sf

from styles import rng_for


def car2022_on():
    """scenery.film.car2022 (pipeline/scenery.py CAR2022_ON, set by Scenery from the course config)."""
    import scenery
    return bool(scenery.CAR2022_ON[0])


def _range_value(rows, s, key, default=None):
    out = default
    for r in rows or []:
        if r["from"] <= s < r["to"]:
            out = r[key]
    return out



class _BackM(dict):
    """Set-back classes in metres; a number given as a string ("8") is its own value in metres."""

    def get(self, k, d=None):
        if k in self:
            return self[k]
        try:
            return float(k)
        except (TypeError, ValueError):
            return d


# ---- T-007 survey_barriers.against_buildings ----
def against_buildings_mask(c, st, side):
    """config/dressing.yaml race_day.survey_barriers.against_buildings: True at the stations of `st` inside a stretch on
    `side`, where a race barrier run may stand at a building's foot though the mapped footprint reaches the course edge
    (Ballacraine 12,279-12,312 L, the HONDA fence along the hotel). All False when off."""
    st = np.asarray(st, float)
    m = np.zeros(len(st), bool)
    ab = (c or {}).get("against_buildings") or {}
    if not ab.get("enabled", False):
        return m
    for e in ab.get("stretches") or []:
        if e.get("enabled", True) and e.get("side", "B") in (side, "B"):
            m |= (st >= float(e["from_m"])) & (st <= float(e["to_m"]))
    return m
# ---- end T-007 ----


class Dressing:
    def __init__(self, sc, lay, surface, P, cfg_path: Path):
        self.sc, self.lay, self.surface, self.P = sc, lay, surface, P
        self.c = yaml.safe_load(cfg_path.read_text()) if cfg_path.exists() else {}
        sf.SENTRY_V2[0] = self.slice4("sentry_box")    # T-105 slice 4: the sentry box as the films show it
        sf.BALE_V4[0] = self.slice4("bales")            # T-105 slice 4: wrapped bales with bands and flat ends
        self.items = []
        self.rng = np.random.default_rng(12)
        n = len(sc.st)
        self.n = n
        self.step = float(np.median(np.diff(sc.st)))
        # stations in the data files -> index
        self.s_map = getattr(sc, "s_map", None)
        self.to_new = getattr(sc, "to_new", None)
        # settlement type per station and side
        st = self.c.get("settlement", {})
        dens = np.zeros((n, 2), int)
        every = max(1, int(round(10.0 / self.step)))
        for col, side in ((0, 1.0), (1, -1.0)):
            o = sc.half + 15.0
            pts = np.c_[sc.pe + side * sc.le * o, sc.pn + side * sc.ln * o][::every]
            cnt = np.array([len(x) for x in sc._ctree.query_ball_point(pts, 50.0)])
            dens[:, col] = np.repeat(cnt, every)[:n]
        self.dens = dens
        self.town = dens >= st.get("town_min", 9)
        self.village = (dens >= st.get("village_min", 3)) & ~self.town
        mt = st.get("mountain", [41000, 55400])
        self.mountain = (self.data_station() >= mt[0]) & (self.data_station() < mt[1])
        z = surface(sc.pe, sc.pn)
        self.grade = np.abs(np.gradient(z, sc.st)) * 100
        hd = np.unwrap(np.arctan2(sc.tn, sc.te))
        k = np.abs(np.gradient(hd, sc.st))
        from scipy.ndimage import uniform_filter1d
        k = uniform_filter1d(k, max(3, int(20 / self.step)))
        self.radius = 1.0 / np.maximum(k, 1e-5)
        self.turn = np.sign(np.gradient(hd, sc.st))          # +1 left-hander, -1 right-hander
        tree = getattr(sc, "_btree", None)
        self.btree = tree
        # junction mouths (Scenery.junctions) count as mouths too: nothing stands across them
        junc = sc.junctions() if hasattr(sc, "junctions") else None
        self.block = sc.mouth | junc if junc is not None else sc.mouth.copy()
        self.junc = junc if junc is not None else sc.mouth      # only the mouths of roads that really leave the course
        self.drives = []            # (index, side col, boundary depth) of every driveway: cars park there (pipeline/crowds.py)
        self.marshal_spots = []     # (x, y, z, t, f) of every race-day marshal post: marshals stand there
        # race day as the films show it (data/raceday_survey.csv; pipeline/raceday.py): people, marshals, typed
        # barriers and race furniture are placed from it first, the rules below only where no film covers
        import os
        import raceday
        fc = (self.c.get("race_day") or {}).get("film") or {}
        self.film = raceday.RaceDay(getattr(sc, "work", sc.root))
        self.film_on = bool(fc.get("enabled", True)) and self.film.ok and os.environ.get("RACEDAY_FROM_FILM", "1") != "0"
        self.f_cov, self.f_den, self.f_low = self.film.people_arrays(sc.st) if self.film_on else \
            (np.zeros((n, 2), bool), np.zeros((n, 2), int), np.zeros((n, 2), int))
        self.f_bar = self.film.barrier_cells() if self.film_on else {}
        self.film_stats = {}

    # ------------------------------------------------------------------ helpers
    def data_station(self):
        """Data-file station of every index (inverse of to_new, approximately: s_map)."""
        return self.s_map if self.s_map is not None else self.sc.st

    def idx(self, station):
        m = float(station)
        if self.to_new is not None:
            m = float(self.to_new(np.array([m]))[0])
        if self.s_map is None or not np.isfinite(m):
            return None
        return int(np.argmin(np.abs(self.s_map - m)))

    def t103(self):
        """config/dressing.yaml race_day.bungalow_t103 while its scenery switch (config/course.yaml scenery.<switch>,
        default bungalow_pads_t103) is on, else {} (T-103, the Bungalow's forecourt): `run_setback` (a
        survey run's set-back over a stretch: [{from_m, to_m, side, beyond_m}]) and `piece_moves` (a `pieces` entry's
        beyond_m: [{from_m, side, beyond_m}]). Off = as 0.40.13."""
        e = (self.c.get("race_day") or {}).get("bungalow_t103") or {}
        e = e if e and bool((getattr(self.sc, "c", None) or {}).get(e.get("switch", "bungalow_pads_t103"), True)) else {}
        if e and self.slice4("bungalow"):       # T-105 slice 4: the blocks' stretch as placed again (slice4_run_setback)
            rs4 = (self.c.get("race_day") or {}).get("slice4_run_setback") or []
            e = {**e, "run_setback": [next((r4 for r4 in rs4 if float(r4["was_from_m"]) == float(r_["from_m"])
                                            and r4.get("side") == r_.get("side")), r_) for r_ in e.get("run_setback") or []]}
        return e

    def zs(self):
        """The heights race runs and pieces stand on: the junction pads' own where they are, lap-wide, while the scenery
        switch race_day.bungalow_t103.on_pads names is on (T-103; the Bungalow's blue blocks and bales stood 0.07-0.14 m
        into the forecourt pad, as barrier panels did before T-082), else the build's ground as before."""
        key = ((self.c.get("race_day") or {}).get("bungalow_t103") or {}).get("on_pads")
        if key and bool((getattr(self.sc, "c", None) or {}).get(str(key), True)) and hasattr(self.sc, "_on_pads"):
            return self.sc._on_pads(self.surface)
        return self.surface

    def at(self, i, col, beyond):
        sc = self.sc
        side = 1.0 if col == 0 else -1.0
        o = side * (sc.half[i] + beyond)
        x, y = sc.pe[i] + sc.le[i] * o, sc.pn[i] + sc.ln[i] * o
        t = np.array([sc.te[i], sc.tn[i]])
        f = -side * np.array([sc.le[i], sc.ln[i]])
        return x, y, float(self.surface(x, y)[0]), t, f

    def boundary(self, i, col):
        sc = self.sc
        if sc.pav[i, col]:
            return sc.c["pavement_width_m"] + 0.3
        return float(sc.flavour(i).get("edge_to_boundary_m", 1.0))

    # ------------------------------------------------------------------ the real roadside edge
    def build_edges(self, reach=14.0, min_h=0.45, merge_m=0.9):
        """Where the physical edge really stands, per station and side, from every wall, hedge, bank, fence and
        barrier the build has drawn so far (Scenery.edge_log, filled by _wall and _panels). Chris, v16q lap: the
        crowd stood on the verge in front of the hedges, because people were placed at a nominal boundary
        (edge_to_boundary_m) and not behind what was drawn. Each station and side gets its edge groups, nearest
        first: (near face, far face, height, bank-top centre or None), in metres beyond the road edge; pieces
        closer than merge_m are one group (a hedge on its bank, an air fence against a wall). Air fences,
        sheeted blocks, bales and red-and-white blocks alone are impact padding, not somewhere to stand behind
        (pilot render, 3,060 m: a group stood on the verge behind 20 m of sheeted blocks with the hedge behind
        them): such a group is marked soft and behind_edge passes over it."""
        sc = self.sc
        soft_mats = ("air_fence", "af_ad_", "straw", "bale_", "barrier_red_white", "af_banner_print")
        I, C, LO, HI, H, BK, SF, BH, HG = [], [], [], [], [], [], [], [], []
        for pts, h, w, mat, kind, base in getattr(sc, "edge_log", []):
            if len(pts) < 2 or base > 0.5 or h < min_h:
                continue
            seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
            arc = np.r_[0.0, np.cumsum(seg)]
            if arc[-1] < 0.5:
                continue
            s_ = np.linspace(0.0, arc[-1], max(2, int(arc[-1] / min(0.8, self.step * 0.6)) + 1))
            x, y = np.interp(s_, arc, pts[:, 0]), np.interp(s_, arc, pts[:, 1])
            i, o, along = self.surface.station_offset(x, y)
            ed = np.abs(o) - sc.half[i]
            ok = (ed > -0.5) & (ed < reach) & (np.abs(along) < 2.0)
            if not ok.any():
                continue
            I.append(i[ok])
            C.append(np.where(o[ok] > 0, 0, 1))
            LO.append(ed[ok] - w / 2)
            HI.append(ed[ok] + w / 2)
            H.append(np.full(int(ok.sum()), h + base))
            BK.append(np.where(mat == "bank" and w >= 2.5, ed[ok], np.nan))     # a spectator bank: people stand on it
            BH.append(np.full(int(ok.sum()), h + base if (mat == "bank" and w >= 2.5) else np.nan))   # ... at its own height, not a hedge's beside it
            SF.append(np.full(int(ok.sum()), mat.startswith(soft_mats)))
            HG.append(np.full(int(ok.sum()), str(mat).startswith("hedge")))    # T-105 slice 4: its bushes lean out
        self.edge_groups = {}
        if not I:
            return
        I, C, LO, HI, H, BK, SF, BH, HG = (np.concatenate(v) for v in (I, C, LO, HI, H, BK, SF, BH, HG))
        # a sample also covers the next station each way (the stations are closer than the samples in bends)
        I = np.concatenate([I, np.clip(I + 1, 0, self.n - 1), np.clip(I - 1, 0, self.n - 1)])
        C, LO, HI, H, BK, SF, BH, HG = (np.tile(v, 3) for v in (C, LO, HI, H, BK, SF, BH, HG))
        key = I * 2 + C
        order = np.lexsort((LO, key))
        key, LO, HI, H, BK, SF, BH, HG = key[order], LO[order], HI[order], H[order], BK[order], SF[order], BH[order], HG[order]
        cuts = np.flatnonzero(np.diff(key)) + 1
        for a_, b_ in zip(np.r_[0, cuts], np.r_[cuts, len(key)]):
            groups = []
            for lo, hi, h, bk, sf_, bh, hg in zip(LO[a_:b_], HI[a_:b_], H[a_:b_], BK[a_:b_], SF[a_:b_], BH[a_:b_], HG[a_:b_]):
                bk = None if np.isnan(bk) else float(bk)
                bh = None if np.isnan(bh) else float(bh)
                if groups and lo <= groups[-1][1] + merge_m:
                    g = groups[-1]
                    groups[-1] = (g[0], max(g[1], float(hi)), max(g[2], float(h)), g[3] if g[3] is not None else bk,
                                  g[4] and bool(sf_), max(v for v in (g[5], bh, -1.0) if v is not None) if (g[5] or bh) else None,
                                  g[6] or bool(hg))
                else:
                    groups.append((float(lo), float(hi), float(h), bk, bool(sf_), bh, bool(hg)))
            self.edge_groups[int(key[a_])] = groups

    def edges_at(self, i, col, hard=False):
        gs = getattr(self, "edge_groups", {}).get(int(i) * 2 + int(col), [])
        return [g for g in gs if not g[4]] if hard else gs

    def behind_edge(self, i, col, need=1.0):
        """The nearest place behind a real edge with `need` metres of room at station i: (offset of the far face
        beyond the road edge, room behind it, height of the tallest thing in front, bank-top centre or None, height of
        that spectator bank itself or None).
        None where nothing is drawn within reach. Soft groups (padding only) are passed over."""
        gs = self.edges_at(i, col)
        tall = 0.0
        for k, g in enumerate(gs):
            tall = max(tall, g[2])
            room = gs[k + 1][0] - g[1] if k + 1 < len(gs) else 1e9
            if g[4]:
                continue
            if room >= need or g[3] is not None:
                return g[1], room, tall, g[3], (g[5] if len(g) > 5 else None)
        return None

    def film_barrier(self, i, col, classes=None, reach=0):
        """What the films saw of race barriers at station i: None where no film covers the cells within `reach`
        cells, else True if one of `classes` (any class when None) was seen there."""
        if not self.film_on:
            return None
        c0, sd = int(self.sc.st[i] // 10), "LR"[col]
        got = [self.f_bar.get((sd, c0 + k)) for k in range(-reach, reach + 1)]
        if all(v is None for v in got):
            return None
        return any(v and (classes is None or v & set(classes)) for v in got if v is not None)

    def film_spot(self, r, col, need=1.5, min_back=1.5, gap=0.6, bare_min=None, in_car_park=False):
        """Where a thing the film saw stands: at the row's station (slid up to 8 m clear of buildings and road
        mouths), at the surveyed setback, but behind any wall, hedge or barrier drawn nearer the road than that
        (never in it or in front of it). Returns (index, x, y, z, t, f) or None. Station and side SEEN; the
        offset is the survey's setback class, ESTIMATED within it."""
        import raceday
        sc = self.sc
        s_ = (r["a"] + r["b"]) / 2
        if not sc.st[0] - 5 <= s_ <= sc.st[-1] + 5:
            return None
        i = int(np.clip(np.searchsorted(sc.st, s_), 0, self.n - 1))
        back = max(raceday.BACK_M.get(r.get("setback", ""), 2.0), min_back)
        for di in (0, 4, -4, 8, -8):
            j = int(np.clip(i + round(di / self.step), 0, self.n - 1))
            # in_car_park: a thing the film saw standing in a car park stands in its mouth area (0.18.0, the Black Hut
            # portaloo, 47,490 R: the mouth rule pushed it up the bank behind the wall)
            if (self.block[j, col] and not in_car_park) or sc.pit_rows[j]:
                continue
            beyond = back
            if bare_min is not None:
                # people and what they use (posts, huts, towers, tents): behind the first real edge with room, as the
                # crowd (Chris, v16q: never in front of it); nothing drawn here: well off the road
                got = self.behind_edge(j, col, need + gap)
                if got is None:
                    beyond = max(back, bare_min)
                elif got[3] is not None:
                    beyond = got[3]
                else:
                    beyond = max(back, got[0] + gap + need / 2) if back < got[0] + got[1] - need / 2 else got[0] + gap + need / 2
            else:
                for g in self.edges_at(j, col, hard=True):
                    if g[0] - gap - need / 2 < beyond < g[1] + gap:          # inside or hard up against an edge: behind it
                        beyond = g[1] + gap + need / 2
            x, y, z, t, f = self.at(j, col, beyond)
            if self.clear_of_buildings(x, y, need / 2, side_road_ok=in_car_park):
                return j, x, y, z, t, f
        return None

    def clear_of_buildings(self, x, y, r, side_road_ok=False):
        """Free spot: no mapped building within r and not on a side road (unless side_road_ok: a car park)."""
        if not side_road_ok and hasattr(self.sc, "on_side_road") and bool(np.atleast_1d(self.sc.on_side_road(np.array([x]), np.array([y])))[0]):
            return False
        fc = getattr(self.sc, "film_clear", None)              # open in the films (config/landmarks.yaml `type: clear`):
        if fc is not None and r >= 2.0 and bool(shapely.contains_xy(fc, x, y)):   # no vehicles, tents or huts (r >= 2 m); people may stand there
            return False
        if self.btree is None:
            return True
        return not len(self.btree.query(Point(x, y).buffer(r), predicate="intersects"))

    def log(self, kind, i, col, source, note=""):
        self.items.append((kind, round(float(self.data_station()[i]), 1), "L" if col == 0 else "R", source, note))

    # ------------------------------------------------------------------ run
    def build(self, out: Path):
        sc = self.sc
        if self.c.get("poles", {}).get("enabled", True):
            self.poles()
        if self.c.get("lamps", {}).get("enabled", True):
            self.lamps()
        if self.c.get("front_boundaries", {}).get("enabled", True):
            self.front_boundaries()
        if self.c.get("field_gates", {}).get("enabled", True):
            self.field_gates()
        self.small()
        self.petrol()
        self.marker_posts()
        self.round_bales()
        if sc.c["race_day"]:
            self.race_day()
        self.keepout()                  # T-105 slice 4: the race barriers' footprints, for the shrubs drawn after them
        if self.c.get("woodland", {}).get("enabled", True):
            self.woodland()
        from crowds import Life
        life = Life(self, sc.root / "config/crowds.yaml").build(out, bool(sc.c["race_day"]))
        with (out / "dressing_items.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["kind", "station_m", "side", "source", "notes"])
            w.writerows(self.items)
        counts = {f"life_{k}": v for k, v in (life or {}).items()}
        for k, *_ in self.items:
            counts[k] = counts.get(k, 0) + 1
        return dict(sorted(counts.items(), key=lambda kv: kv[0]))

    # ------------------------------------------------------------------ poles and wires
    def poles(self):
        sc, c = self.sc, self.c["poles"]
        if c.get("mode", "rule") == "film":
            return self.poles_from_films()
        ds = self.data_station()
        skip = np.zeros(self.n, bool)
        for a, b in c.get("skip", []):
            skip |= (ds >= a) & (ds < b)
        sp = c["spacing_m"]
        rr = np.random.default_rng(3)
        prev = None
        at = 0.0
        L = sc.st[-1]
        while at < L:
            i = int(np.searchsorted(sc.st, at))
            if i >= self.n:
                break
            side = _range_value(c.get("side"), ds[i], "side", "L")
            col = 0 if side == "L" else 1
            ok = not skip[i] and not sc.pit_rows[i] and not self.mountain[i] and not self.town[i, col]
            ok = ok and (c.get("in_villages", True) or not self.village[i, col])
            lo, hi = max(0, i - 3), min(self.n, i + 4)
            ok = ok and not self.block[lo:hi, col].any()
            if ok:
                beyond = max(self.boundary(i, col) + c["beyond_boundary_m"], c["min_beyond_edge_m"])
                x, y, z, t, f = self.at(i, col, beyond)
                ok = self.clear_of_buildings(x, y, 1.0)
            if ok:
                self._pole(x, y, z, t, f, c["height_m"])
                self.log("telegraph_pole", i, col, "rule")
                # reach in 10 m cells: 2 drew a film pad on a rule pole up to 25 m from where the film saw it (furniture
                # audit: 11 of 45); 1 keeps it within about 15 m, else film_padding draws the pad and its pole in place
                seen_pad = self.film_barrier(i, col, ("padding", "bales"), reach=int(c.get("pad_reach_cells", 2)))
                if beyond <= c.get("race_wrap_within_m", 4.0) and sc.c["race_day"] and seen_pad is not False:
                    sf.bale_wrap(self.lay, x, y, z, t, f, self.P, look=self.film_pad_look(i, col))
                    self.log("bale_wrap", i, col, "rule" if seen_pad is None else "seen (film: padding within 25 m)")
                top = (np.array([x, y]), z + c["height_m"] - 0.45)
                if prev is not None and prev[2] == col and np.linalg.norm(top[0] - prev[0]) < sp * 1.8:
                    sf.wires(self.lay, prev[0], top[0], prev[1], top[1], self.P, sag=c["sag_m"], n_wires=c["wires"])
                prev = (top[0], top[1], col)
            else:
                prev = None
            at += sp + rr.uniform(-c["jitter_m"], c["jitter_m"])
        # map power poles near the road
        if c.get("map_lines", True):
            pts = []
            for r, g in sc.infra:
                if r["class"] in ("power_pole", "utility_pole") and g.geom_type == "Point":
                    i, o, along = self.surface.station_offset(np.array([g.x]), np.array([g.y]))
                    i, o = int(i[0]), float(o[0])
                    if 2.0 < abs(o) - sc.half[i] < 60.0 and abs(float(along[0])) < 2.0:
                        z = float(self.surface(g.x, g.y)[0])
                        col = 0 if o > 0 else 1
                        t = np.array([sc.te[i], sc.tn[i]])
                        self._pole(g.x, g.y, z, t, -np.sign(o) * np.array([sc.le[i], sc.ln[i]]), c["height_m"])
                        pts.append((g.x, g.y, z + c["height_m"] - 0.45))
                        self.log("power_pole", i, col, "map")
            if len(pts) > 1:
                from scipy.spatial import cKDTree
                A = np.array(pts)
                kd = cKDTree(A[:, :2])
                for k, (x, y, zt) in enumerate(pts):
                    d, j = kd.query([x, y], k=2)
                    if d[1] < 90 and j[1] > k:
                        sf.wires(self.lay, (x, y), A[j[1], :2], zt, A[j[1], 2], self.P, sag=c["sag_m"], n_wires=c["wires"])

    def _pole(self, x, y, z, t, f, h, kind="hv"):
        """A pole: `hv` timber with a 1.4 m cross-arm (as 0.21.0), `lv` timber with a short bracket (the low-voltage and
        telephone poles the films show in the villages), `concrete` grey with a cross-arm (Greeba)."""
        look = "concrete" if kind == "concrete" else "pole_wood"
        sf._octo(self.lay, look, x, y, z - 0.3, z + h, 0.14 if kind != "lv" else 0.12, 0.11 if kind != "lv" else 0.09,
                 P=self.P, kind="Poles", sides=6)
        if kind == "lv":
            sf._abox(self.lay, "Poles", "pole_wood", x, y, z + h - 0.45, self.P, 0.6, 0.08, 0.08, sf._hd(t))
        else:
            sf._abox(self.lay, "Poles", look, x, y, z + h - 0.5, self.P, 1.4, 0.1, 0.1, sf._hd(t))

    # ------------------------------------------------------------------ poles from the films (pole audit)
    POLE_PAD = re.compile(r"telegraph|wooden pole|timber pole|\bpole\b", re.I)
    NOT_POLE = re.compile(r"lamp|sign|traffic|flag|green pole|signal|tram|marker post|white marker", re.I)
    SETBACK_M = {"0": 0.8, "1": 1.0, "2": 2.0, "3-5": 4.0, "5+": 8.0}

    def poles_from_films(self):
        """Telegraph and power poles where the films show them (pole audit, 14 Dec 2026; docs/pole-audit.md). Before, a
        rule stood one every 58 m on one side of every rural stretch (489 poles: 0-16 km and 24-28 km on the left,
        28-37 km on the right); the 2023 film read every 100 m of the lap (2025 every 200 m) shows pole lines on only
        about 9 km of the lap, often on the other side, and none at all on the Cronk-y-Voddy straight, Glen Helen,
        Sulby Glen, Ramsey or Hillberry to Governor's.
          1. poles.film_lines: each pole line the strips show (side, from, to, spacing, type), poles at the line's
             spacing, wires between neighbours. The line is SEEN; each pole's station ESTIMATED (+-spacing/2);
          2. every telegraph_pole row of the film survey (med or high) that no line covers, at the row's set-back;
          3. poles.crossings: where the films show wires across the road, a pole each side (or the line's pole) joined
             by wires;
          4. map poles (OSM power_pole / utility_pole): kept where they stand at least `map_far_m` off the road (the
             background lines the films show at a distance), else only where a film pole stands within 30 m;
          5. no rule poles (the films read the whole lap; mode rule = 0.21.0).
        A race-day pad round a pole (data/raceday_survey.csv) is that line's pole: film_padding draws it, and the wires
        run to it."""
        import raceday
        sc, c = self.sc, self.c["poles"]
        st = sc.st
        lo, hi = float(st[0]) - 5.0, float(st[-1]) + 5.0
        fs = self.film_stats
        types = c.get("types") or {}

        def count(k):
            fs[k] = fs.get(k, 0) + 1

        def spot(s, col, setback=None, kind="lv"):
            """(j, x, y, z, t, f) for a pole near station s: behind the edge line, off mouths, clear of buildings."""
            i0 = int(np.clip(np.searchsorted(st, s), 0, self.n - 1))
            for dm in (0, 4, -4, 8, -8, 12, -12):
                j = int(np.clip(i0 + round(dm / self.step), 0, self.n - 1))
                # only the mouths of roads that really leave the course (self.junc): sc.mouth marks any mapped road
                # within 9 m of the edge and refused 25 of 27 Glen Vine poles in the first section build
                if sc.pit_rows[j] or self.junc[j, col]:
                    count("poles_slid_off_mouth")
                    continue
                beyond = min(max(self.boundary(j, col) + c["beyond_boundary_m"], c["min_beyond_edge_m"]), c.get("max_beyond_m", 8.0))
                if setback is not None:
                    beyond = max(beyond, setback)
                # behind the edge line, else at the back of the verge or pavement (village poles stand at the kerb
                # line where houses front the road: Ballaugh, 2023 film 566-573 s)
                for b_ in (beyond, 0.6):
                    x, y, z, t, f = self.at(j, col, b_)
                    if self.clear_of_buildings(x, y, 0.6):
                        return j, x, y, z, t, f
                count("poles_slid_off_building")
            return None

        placed = {"L": [], "R": []}                  # (station, xy, top z)
        self.pole_spots = {"L": [], "R": []}         # (station, x, y, z, t, f, height): lamps_from_films hangs lanterns on them
        # race-day pads round poles: film_padding draws the pole (race day); its spot anchors the line's wires
        pad_poles = {"L": [], "R": []}
        if self.film_on:
            for r in self.film.unique("barrier", ("padding",), dedupe=12.0):
                n_ = r["notes"]
                if not self.POLE_PAD.search(n_) or self.NOT_POLE.search(n_) or re.search(r"wall end|against wall|padded block|bale", n_, re.I):
                    continue
                s = (r["a"] + r["b"]) / 2
                if not lo <= s <= hi:
                    continue
                for sd in raceday.RaceDay.sides(r):
                    col = "LR".index(sd)
                    i0 = int(np.clip(np.searchsorted(st, s), 0, self.n - 1))
                    if "telegraph" not in n_.lower() and sc.pav[i0, col]:
                        continue                    # film_padding may draw a lamp column there: no wires to it
                    got = self.pad_spot(i0, col, r["setback"])
                    if got is not None:
                        pad_poles[sd].append((float(st[got[0]]), got[1], got[2], got[3], got[4], got[5]))

        def put(s, sd, src, note, kind, setback=None, h=None):
            col = "LR".index(sd)
            h = float(h or (types.get(kind) or {}).get("height_m", c["height_m"]))
            pad = next((p for p in pad_poles[sd] if abs(p[0] - s) < 12.0), None)
            if pad is not None:
                ps, x, y, z, t, f = pad
                if not sc.c["race_day"]:
                    self._pole(x, y, z, t, f, h, kind)
                count("poles_at_film_pad")
                j = int(np.clip(np.searchsorted(st, ps), 0, self.n - 1))
            else:
                got = spot(s, col, setback, kind)
                if got is None:
                    count("poles_no_room")
                    return None
                j, x, y, z, t, f = got
                self._pole(x, y, z, t, f, h, kind)
            p = (float(st[j]), np.array([x, y]), z + h - 0.45)
            placed[sd].append(p)
            self.pole_spots[sd].append((float(st[j]), x, y, z, t, f, h))
            self.log("film_pole" if src.startswith("seen") or src.startswith("film") else "power_pole", j, col, src, f"{kind} {note[:60]}".strip())
            return p

        def wire(p, q, n_wires):
            if p is None or q is None:
                return
            d = float(np.linalg.norm(q[1] - p[1]))
            if 3.0 < d <= c.get("max_span_m", 80.0):
                sf.wires(self.lay, p[1], q[1], p[2], q[2], self.P, sag=c["sag_m"], n_wires=n_wires)
                count("wire_spans")

        # 1. film lines
        lines = [ln for ln in (c.get("film_lines") or []) if ln.get("enabled", True)]
        for ln in lines:
            kind = ln.get("type", "lv")
            sp = float(ln.get("spacing_m", 50.0))
            nw = int(ln.get("wires", (types.get(kind) or {}).get("wires", c["wires"])))
            a, b = float(ln["from_m"]), float(ln["to_m"])
            if b < lo or a > hi:
                continue
            n_ = max(1, int(round((b - a) / sp)))
            for sd in ("L", "R") if ln["side"] == "B" else (ln["side"],):
                prev = None
                for k in range(n_ + 1):
                    s = a + (b - a) * k / n_
                    if not lo <= s <= hi:
                        prev = None
                        continue
                    p = put(s, sd, f"film line {a:.0f}-{b:.0f} {sd}, station estimated", ln.get("film", ""), kind)
                    wire(prev, p, nw)
                    prev = p if p is not None else prev
        # 2. survey poles no line covers
        dedupe = float(c.get("dedupe_m", 25.0))
        rows = [r for r in self.survey_rows() if r["kind"] == "furniture" and r["value"] == "telegraph_pole" and
                r["confidence"] in tuple(c.get("confidence", ("med", "high"))) and not self.NOT_POLE.search(r.get("notes", ""))]
        rows.sort(key=lambda r: (r["film"] != "video_2023", r["confidence"] != "high"))
        for r in rows:
            s = (r["a"] + r["b"]) / 2
            if not lo <= s <= hi:
                continue
            for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                if any(abs(s - q[0]) < dedupe for q in placed[sd]):
                    continue
                kind = "concrete" if "concrete" in r.get("notes", "").lower() else c.get("single_type", "lv")
                put(s, sd, self._src(r), r.get("notes", ""), kind, self.SETBACK_M.get(r.get("setback") or ""))
                count("poles_survey_single")
        # 3. wires across the road
        for x_ in (c.get("crossings") or []):
            s = float(x_["at_m"])
            if not lo <= s <= hi:
                continue
            ends = []
            for sd in ("L", "R"):
                near = [q for q in placed[sd] if abs(q[0] - s) < 30.0]
                q = min(near, key=lambda q_: abs(q_[0] - s)) if near else \
                    put(s, sd, f"film crossing {s:.0f}", x_.get("film", ""), x_.get("type", "lv"))
                ends.append(q)
            wire(ends[0], ends[1], int(x_.get("wires", 2)))
            count("crossings")
        # 4. map poles
        if c.get("map_lines", True):
            far = float(c.get("map_far_m", 20.0))
            pts = []
            for r, g in sc.infra:
                if r["class"] not in ("power_pole", "utility_pole") or g.geom_type != "Point":
                    continue
                i, o, along = self.surface.station_offset(np.array([g.x]), np.array([g.y]))
                i, o = int(i[0]), float(o[0])
                if not (2.0 < abs(o) - sc.half[i] < 60.0 and abs(float(along[0])) < 2.0):
                    continue
                sd = "L" if o > 0 else "R"
                s = float(st[i])
                if abs(o) - sc.half[i] < far and not any(abs(q[0] - s) < 30.0 for q in placed[sd]):
                    count("map_poles_dropped_near_no_film")
                    continue
                if any(abs(q[0] - s) < 10.0 for q in placed[sd]):
                    count("map_poles_already_drawn")
                    continue
                z = float(self.surface(g.x, g.y)[0])
                t = np.array([sc.te[i], sc.tn[i]])
                self._pole(g.x, g.y, z, t, -np.sign(o) * np.array([sc.le[i], sc.ln[i]]), c["height_m"], "hv")
                pts.append((g.x, g.y, z + c["height_m"] - 0.45))
                self.log("power_pole", i, 0 if o > 0 else 1, "map", f"OSM {r['class']} {abs(o):.0f} m off")
            if len(pts) > 1:
                from scipy.spatial import cKDTree
                A = np.array(pts)
                kd = cKDTree(A[:, :2])
                for k, (x, y, zt) in enumerate(pts):
                    d, j = kd.query([x, y], k=2)
                    if d[1] < 90 and j[1] > k:
                        sf.wires(self.lay, (x, y), A[j[1], :2], zt, A[j[1], 2], self.P, sag=c["sag_m"], n_wires=c["wires"])

    # ------------------------------------------------------------------ street lamps
    def lamps(self):
        if self.c["lamps"].get("mode", "rule") == "film" and self.survey_rows():
            return self.lamps_from_films()
        sc, c = self.sc, self.c["lamps"]
        ds = self.data_station()
        at, L = 0.0, sc.st[-1]
        flip = 0
        while at < L:
            i = int(np.searchsorted(sc.st, at))
            if i >= self.n:
                break
            town = self.town[i].any()
            vill = self.village[i].any()
            if not (town or vill) or sc.pit_rows[i] or self.mountain[i] and not town:
                at += 20.0
                continue
            if sc.pav[i].all() and town:
                col = flip % 2
                flip += 1
            elif sc.pav[i, 1] and not sc.pav[i, 0]:
                col = 1
            else:
                col = 0
            lo, hi = max(0, i - 2), min(self.n, i + 3)
            if not self.block[lo:hi, col].any():
                beyond = c["kerb_back_m"] if sc.pav[i, col] else c["verge_m"]
                x, y, z, t, f = self.at(i, col, beyond)
                if not self.clear_of_buildings(x, y, 0.3):
                    at += 6.0
                    continue
                style = _range_value(c.get("styles"), ds[i], "style", "column")
                sf.lamp_style(self.lay, x, y, z, t, f, self.P, style)
                self.log("street_lamp", i, col, "rule", style)
                seen_pad = self.film_barrier(i, col, ("padding", "bales"), reach=2)
                if sc.c["race_day"] and (seen_pad or (seen_pad is None and beyond <= c.get("race_wrap_within_m", 3.0) and not sc.pav[i, col])):
                    sf.bale_wrap(self.lay, x, y, z, t, f, self.P, look=self.film_pad_look(i, col))
                    self.log("bale_wrap", i, col, "rule" if seen_pad is None else "seen (film: padding within 25 m)")
            at += c["town_spacing_m"] if town else c["village_spacing_m"]

    # ------------------------------------------------------------------ the film survey (roadside rows)
    def survey_rows(self):
        """data/roadside_survey.csv and survey_additions.csv (lap stations, as sc.st), with a and b; cached."""
        if getattr(self, "_survey", None) is None:
            rows = []
            base = getattr(self.sc, "work", self.sc.root) / "data"
            for name in ("roadside_survey.csv", "survey_additions.csv"):
                p = base / name
                if not p.exists():
                    continue
                for r in csv.DictReader(p.open(encoding="utf-8")):
                    # the 2022 road car (car2022 merge, 15 Dec): only its named edges (film_covers: the film saw this
                    # side), and only while scenery.film.car2022 is on; its poles, lamps and other furniture are April
                    # 2022 and partly pre-TT kit, placed by hand rows (docs/film-2022-car.md), not by these rules
                    if r.get("film") == "video_car2022" and not (
                            r["kind"] == "edge" and r["value"] not in ("barrier_temp", "unclear") and car2022_on()):
                        continue
                    try:
                        a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
                    except (TypeError, ValueError):
                        continue
                    r["a"], r["b"] = a, b
                    rows.append(r)
            self._survey = rows
            cov = {"L": [], "R": []}
            for r in rows:
                if r["kind"] == "edge" and r["confidence"] in ("med", "high") and r["value"] != "unclear":
                    for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                        cov[sd].append((r["a"], r["b"]))
            self._survey_cov = {sd: np.array(v) if v else np.zeros((0, 2)) for sd, v in cov.items()}
        return self._survey

    def film_covers(self, side, s, pad=10.0):
        """True where a film's edge row (med or high) reads this side within `pad` m of lap station s."""
        self.survey_rows()
        v = self._survey_cov[side]
        return bool(len(v) and ((v[:, 0] - pad <= s) & (s <= v[:, 1] + pad)).any())

    def survey_near(self, kind, values, side, s, reach, conf=("low", "med", "high")):
        """Survey rows of a kind near lap station s on a side, nearest first: [(distance, row)]."""
        out = []
        for r in self.survey_rows():
            if r["kind"] != kind or (values and r["value"] not in values) or r["confidence"] not in conf:
                continue
            if side not in (("L", "R") if r["side"] == "B" else (r["side"],)):
                continue
            d = 0.0 if r["a"] <= s <= r["b"] else min(abs(s - r["a"]), abs(s - r["b"]))
            if d <= reach:
                out.append((d, r))
        out.sort(key=lambda t: (t[0], t[1]["film"] != "video_2023"))
        return out

    # ------------------------------------------------------------------ street lamps from the films (furniture audit)
    @staticmethod
    def _src(r):
        return f"seen ({r['film'].replace('video_', 'film ').replace('harrison', '2025')} {float(r['t_from_s']):.0f} s)"

    def lamps_from_films(self):
        """Street lamps where the films show them (furniture audit, 13 Dec 2026; docs/furniture-audit.md). Before, a rule
        put one every 32-40 m wherever the map had houses, on the left unless only the right had a pavement: 281 lamps,
        241 where both films show no column and 28 on the wrong side (Douglas to Crosby the columns stand on the right).
          1. every street_lamp row of the film survey (med or high, both films; one within `dedupe_m` on the same side
             in the other film is the same column), and every race-day pad the films say is round a lamp: SEEN;
          2. lamps.film_runs: stretches where the 2023 film shows a steady line of columns on one side that the survey
             logged only in part (tools/furniture_audit.py strip): filled at the run's spacing, at least 0.6 x spacing
             from a seen one. The run is SEEN, each filled column's station ESTIMATED;
          3. no lamp anywhere else (every village and town on the lap is read by both films; lamps.mode: rule = before).
        Style and colour: the run's, else the notes' (teal, green, blue; "pole" = lantern on a timber pole), else
        lamps.styles by stretch. Padding: a film pad within `pad_match_m` on that side wraps the lamp in its colour and
        height (SEEN); else the run's `pad` colour where the run says the films show every kerb column padded
        (ESTIMATED per column, SEEN per place); else bare (the films show columns behind a pavement or verge bare)."""
        import raceday
        sc, c = self.sc, self.c["lamps"]
        st = sc.st
        lo, hi = float(st[0]) - 5.0, float(st[-1]) + 5.0
        dedupe = float(c.get("dedupe_m", 15.0))
        runs = [r for r in (c.get("film_runs") or []) if r.get("enabled", True)]
        seen = {"L": [], "R": []}                       # (station, style, look, source, notes)
        rows = [r for r in self.survey_rows() if r["kind"] == "furniture" and r["value"] == "street_lamp" and
                r["confidence"] in tuple(c.get("confidence", ("med", "high")))]
        rows.sort(key=lambda r: (r["film"] != "video_2023", r["confidence"] != "high"))
        for r in rows:
            s = (r["a"] + r["b"]) / 2
            for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                if any(abs(s - q[0]) < dedupe for q in seen[sd]):
                    continue
                seen[sd].append((s, self._src(r), r.get("notes", "")))
        if self.film_on:
            for r in self.film.unique("barrier", ("padding",), dedupe=12.0):
                s = (r["a"] + r["b"]) / 2
                n_ = r["notes"].lower()
                for sd in raceday.RaceDay.sides(r):
                    # a pad round a lamp, or round a "pole" inside a run of lamp columns (Quarterbridge Road)
                    if not ("lamp" in n_ or "pole" in n_ and "telegraph" not in n_ and "sign" not in n_ and
                            "traffic" not in n_ and "green pole" not in n_ and self._lamp_run(runs, sd, s)):
                        continue
                    if not any(abs(s - q[0]) < dedupe for q in seen[sd]):
                        seen[sd].append((s, r["src"], r["notes"]))
        want = []                                       # (station, side, source, notes, run)
        for sd in ("L", "R"):
            for s, src, note in seen[sd]:
                want.append((s, sd, src, note, self._lamp_run(runs, sd, s)))
        for run in runs:
            every = float(run.get("every_m", 40.0))
            for sd in ("L", "R") if run["side"] == "B" else (run["side"],):
                for s in np.arange(float(run["from_m"]), float(run["to_m"]) + 0.1, every):
                    if any(abs(s - q[0]) < 0.6 * every for q in seen[sd]) or \
                            any(w[1] == sd and abs(s - w[0]) < 0.6 * every for w in want if w[2].startswith("film run")):
                        continue
                    want.append((float(s), sd, "film run, station estimated", run.get("why", "")[:60], run))
        self.lamp_pts = {"L": [], "R": []}
        self.lamp_padded = set()
        self.lamp_hosts = set()                         # film poles already carrying a lantern
        pads = list(self.film.unique("barrier", ("padding",), dedupe=12.0)) if self.film_on else []
        used_pads = set()
        pad_m = float(c.get("pad_match_m", 10.0))
        for s, sd, src, note, run in sorted(want, key=lambda w: w[0]):
            if not lo <= s <= hi:
                continue
            col = "LR".index(sd)
            i0 = int(np.clip(np.searchsorted(st, s), 0, self.n - 1))
            got = None
            for dm in (0, 3, -3, 6, -6, 9, -9):
                j = int(np.clip(i0 + round(dm / self.step), 0, self.n - 1))
                if sc.pit_rows[j] or self.junc[j, col]:
                    continue
                beyond = c["kerb_back_m"] if sc.pav[j, col] else c["verge_m"]
                x, y, z, t, f = self.at(j, col, beyond)
                if self.clear_of_buildings(x, y, 0.3):
                    got = (j, x, y, z, t, f, beyond)
                    break
            if got is None:
                self.film_stats["lamps_no_room"] = self.film_stats.get("lamps_no_room", 0) + 1
                continue
            j, x, y, z, t, f, beyond = got
            style, look = self._lamp_style(run, note, float(st[j]))
            host = None
            if style == "pole":
                # pole audit: a lantern on a timber pole hangs on the film pole line's pole when one stands within reach
                # (Glen Vine: the lanterns are on the poles that carry the wires, 2023 film 144.3 s), not on a second pole
                reach = 0.6 * float(run.get("every_m", 40.0)) if src.startswith("film run") else 20.0
                near = [p_ for p_ in getattr(self, "pole_spots", {}).get(sd, []) if abs(p_[0] - float(st[j])) < reach
                        and p_[0] not in self.lamp_hosts]
                host = min(near, key=lambda p_: abs(p_[0] - float(st[j]))) if near else None
            if host is not None:
                _, x, y, z, t, f, hp = host
                self.lamp_hosts.add(host[0])
                c_ = np.array([x, y])
                sf._tube(self.lay, "Poles", look or "steel_grey", [x, y, z + hp - 1.6], [*(c_ + f * 1.0), z + hp - 1.35], 0.03, self.P)
                sf._lantern(self.lay, "Poles", c_ + f * 0.95, f, z + hp - 1.45, self.P, L=0.55, wd=0.24)
                j = int(np.clip(np.searchsorted(st, host[0]), 0, self.n - 1))
                self.film_stats["lamps_on_film_poles"] = self.film_stats.get("lamps_on_film_poles", 0) + 1
            else:
                sf.lamp_head(self.lay, x, y, z, t, f, self.P, style, "Poles", look=look)
            self.lamp_pts[sd].append(float(st[j]))
            self.log("street_lamp", j, col, src, f"{style} {look or ''} {note[:50]}".strip())
            if not sc.c["race_day"]:
                continue
            pad = None
            for k, r in enumerate(pads):
                if k in used_pads or sd not in raceday.RaceDay.sides(r):
                    continue
                d = abs((r["a"] + r["b"]) / 2 - float(st[j]))
                if d <= pad_m and (pad is None or d < pad[0]):
                    pad = (d, k, r)
            if pad is not None:
                used_pads.add(pad[1])
                r = pad[2]
                h = float((c.get("pad_height_m") or {}).get(r.get("height") or "", 1.6))
                sf.bale_wrap(self.lay, x, y, z, t, f, self.P, h=h, look=self.pad_look(r["notes"]), cap=h)
                self.log("lamp_pad", j, col, r["src"], f"{h:.1f} m {r['notes'][:60]}")
                self.lamp_padded.add(float(st[j]))
            elif run and run.get("pad") and beyond <= float(c.get("race_wrap_within_m", 3.0)):
                h = float(run.get("pad_h_m", 1.6))
                sf.bale_wrap(self.lay, x, y, z, t, f, self.P, h=h, look=run["pad"], cap=h)
                self.log("lamp_pad", j, col, "rule (run: the films show its kerb columns padded)", f"{h:.1f} m {run['pad']}")
                self.lamp_padded.add(float(st[j]))
        self.film_stats["lamps_seen"] = sum(len(v) for v in seen.values())
        self.film_stats["lamps_placed"] = sum(len(v) for v in self.lamp_pts.values())

    @staticmethod
    def _lamp_run(runs, sd, s):
        return next((r for r in runs if r["side"] in (sd, "B") and float(r["from_m"]) - 10 <= s <= float(r["to_m"]) + 10), None)

    def _lamp_style(self, run, note, s):
        """(style, colour) of a lamp: its run's, else what the surveyor's notes say, else lamps.styles by stretch."""
        c = self.c["lamps"]
        if run and run.get("style"):
            return run["style"], run.get("look")
        n = (note or "").lower()
        if re.search(r"pole with lamp|lamp on pole|leaning pole", n):
            return "pole", None
        if "teal" in n:
            return "heritage", "render_teal"
        if "green" in n and "monster" not in n:
            return "column", "metal_green"
        if "blue" in n and "pad" not in n and "wrap" not in n:
            return "column", "sign_blue"
        return _range_value(c.get("film_styles") or c.get("styles"), s, "style", "column"), None

    # ------------------------------------------------------------------ front garden boundaries
    def front_boundaries(self):
        sc, c = self.sc, self.c["front_boundaries"]
        ds = self.data_station()
        # houses beside the road: centroid index and side
        cs = sc._ctree.data
        i_c, o_c, _ = self.surface.station_offset(cs[:, 0], cs[:, 1])
        ed = np.abs(o_c) - sc.half[i_c]
        near = (ed > 2.0) & (ed < c["house_within_m"])
        houses = {0: [], 1: []}
        for i, o in zip(i_c[near], o_c[near]):
            houses[0 if o > 0 else 1].append(int(i))
        for col, side in ((0, 1.0), (1, -1.0)):
            hs = np.zeros(self.n, bool)
            for i in houses[col]:
                hs[max(0, i - int(6 / self.step)):i + int(6 / self.step) + 1] = True
            # not where the film survey says the side is open or a building front (sc.surveyed): the rule put a garden
            # wall before houses the films show at the pavement (villages pass 12 Dec)
            free = hs & (self.town[:, col] | self.village[:, col]) & ~sc.lined[:, col] & ~self.block[:, col] & ~sc.pit_rows & \
                ~sc.surveyed[:, col]
            hpos = np.array(sorted(set(houses[col])))
            for run in _runs(free):
                if len(run) * self.step < c["min_run_m"]:
                    continue
                rr = rng_for(("front", col, int(run[0])))
                w8 = dict(c["types"])
                ov = _range_value(c.get("by_stretch"), ds[run[0]], "types")
                weights = {k: (ov or {}).get(k, v["weight"]) for k, v in w8.items()}
                names = list(weights)
                p = np.array([weights[k] for k in names], float)
                typ = names[int(rr.choice(len(names), p=p / p.sum()))]
                spec = c["types"][typ]
                # gaps: one per house frontage in this run
                gaps = []
                for hi in hpos[(hpos >= run[0]) & (hpos <= run[-1])]:
                    u = rr.random()
                    # the films decide (furniture audit): no gate or drive gap where a film reads the side and shows
                    # no opening within 20 m (5 of 6 driveways and 1 of 3 gates stood in an unbroken wall)
                    if c.get("film_check", True) and self.survey_rows() and self.film_covers("LR"[col], float(sc.st[hi])) and \
                            not self.survey_near("opening", ("drive", "field_gate", "junction_lane"), "LR"[col], float(sc.st[hi]), 20.0):
                        continue
                    if u < c["driveway_share"]:
                        gaps.append((hi, c["driveway_m"], "drive"))
                    elif u < c["driveway_share"] + c["gate_share"]:
                        gaps.append((hi, 1.0, "gate"))
                keep = np.ones(len(run), bool)
                for hi, g, _ in gaps:
                    keep &= np.abs(sc.st[run] - sc.st[hi]) > g / 2
                every = max(1, int(round(2.0 / self.step)))
                for sub in _runs_idx(run, keep):
                    if len(sub) < 2:
                        continue
                    k = sub[::every] if len(sub) > 2 * every else sub[[0, -1]]
                    o = sc.half[k] + np.array([self.boundary(int(j), col) for j in k]) + spec["w"] / 2
                    d = np.c_[sc.pe[k] + side * sc.le[k] * o, sc.pn[k] + side * sc.ln[k] * o]
                    sc._wall(self.lay, d, spec["h"], spec["w"], typ, self.surface, self.P)
                sc.lined[run, col] = True
                self.log("front_" + typ, int(run[0]), col, "rule", f"{len(run) * self.step:.0f} m")
                for hi, g, kind in gaps:
                    x, y, z, t, f = self.at(hi, col, self.boundary(hi, col) + spec["w"] / 2)
                    look = "stone_manx" if typ == "stone_wall" else "render_white"
                    if typ != "hedge" or kind == "drive":
                        sf.gate_pillars(self.lay, np.array([x, y]), t, z, self.P, g, look=look,
                                        h=max(spec["h"] + 0.2, 1.0))
                    if kind == "gate" and pg_mod.part(sc.c, "rule_gates_need_film") and not any(
                            pg_mod.names_gate(o_[1].get("notes", "")) for o_ in
                            (self.survey_near("opening", None, "LR"[col], float(sc.st[hi]), 20.0) if self.survey_rows() else [])):
                        # T-083: no film row names a gate here: the gap between the pillars stays open
                        self.film_stats["garden_gates_no_film_gate"] = self.film_stats.get("garden_gates_no_film_gate", 0) + 1
                    elif kind == "gate":
                        sf.garden_gate(self.lay, np.array([x, y]), t, z, self.P, w=g)
                    self.log("driveway" if kind == "drive" else "garden_gate", hi, col, "rule")
                    if kind == "drive":
                        self.drives.append((int(hi), col, spec["w"]))

    # ------------------------------------------------------------------ field gates
    def field_gates(self):
        sc, c = self.sc, self.c["field_gates"]
        gate_pts = [g for r, g in sc.infra if r["class"] in ("gate", "lift_gate", "kissing_gate") and g.geom_type == "Point"]
        gtree = shapely.STRtree(gate_pts) if gate_pts else None
        on_route = sc.line.buffer(2.5)
        done = []
        for r, g in sc.segments:
            if r["class"] not in c["classes"]:
                continue
            for part in (g.geoms if g.geom_type == "MultiLineString" else [g]):
                if part.length < 8 or on_route.intersection(part).length > 0.5 * part.length:
                    continue
                for end in (0.0, part.length):
                    p = part.interpolate(end)
                    i, o, along = self.surface.station_offset(np.array([p.x]), np.array([p.y]))
                    i, o = int(i[0]), float(o[0])
                    ed = abs(o) - sc.half[i]
                    if ed > 6.0 or abs(float(along[0])) > 3.0:
                        continue
                    col = 0 if o > 0 else 1
                    if self.town[i, col] or sc.pit_rows[i]:
                        continue
                    if any(abs(i - j) * self.step < 15 and cc == col for j, cc in done):
                        continue
                    # mapped gate on this track within 40 m of the course?
                    mapped = None
                    if gtree is not None:
                        for k in gtree.query(part.buffer(1.5)):
                            q = gate_pts[int(k)]
                            if q.distance(p) < 40:
                                mapped = q
                                break
                    rr = rng_for(("fgate", round(p.x, 1), round(p.y, 1)))
                    if mapped is None and rr.random() > c["share_without_map_gate"]:
                        continue
                    s_lap = float(sc.st[i])
                    if pg_mod.part(sc.c, "rule_gates_need_film"):
                        # T-083 (scenery.piers_gates.rule_gates_need_film): a gate stands here only where a film row on
                        # this side names one (16 of 16 on 0.39.1 were the rule's: five-bar gates across public lanes
                        # and drives the films show open); with no film reading the side, none
                        fm_ = float(c.get("film_match_m", 35.0))
                        op_ = [o_ for o_ in (self.survey_near("opening", None, "LR"[col], s_lap, fm_) if self.survey_rows() else [])
                               if pg_mod.names_gate(o_[1].get("notes", ""))]
                        if not op_ or op_[0][1]["value"] == "field_gate" and c.get("skip_if_film_gate", True):
                            self.film_stats["field_gates_no_film_gate"] = self.film_stats.get("field_gates_no_film_gate", 0) + 1
                            continue
                    # the films decide (furniture audit, 13 Dec 2026): where a film reads this side, a gate stands only
                    # if the film shows a field gate, lane or drive within film_match_m; a public road or car park mouth
                    # gets none. 107 of 144 gates stood in an unbroken wall or hedge (e.g. 1,716 L on Bray Hill, 10,550 L)
                    if c.get("film_check", True) and self.survey_rows() and self.film_covers("LR"[col], s_lap):
                        op = self.survey_near("opening", None, "LR"[col], s_lap, float(c.get("film_match_m", 35.0)))
                        o_ = op[0][1] if op else None
                        # a drive gets a five-bar gate only where the film's note names a gate (1,724 R on Bray Hill is
                        # "tarmac drive with parked car": the gate drawn there was a farm gate across a suburban drive)
                        if o_ is None or o_["value"] not in ("field_gate", "junction_lane", "drive") or \
                                o_["value"] == "drive" and "gate" not in o_.get("notes", "").lower():
                            self.film_stats["field_gates_film_shows_none"] = self.film_stats.get("field_gates_film_shows_none", 0) + 1
                            continue
                        if op[0][1]["value"] == "field_gate" and c.get("skip_if_film_gate", True):
                            # the film's own field gate is drawn in its opening by scenery._gateposts: not twice
                            self.film_stats["field_gates_drawn_by_survey"] = self.film_stats.get("field_gates_drawn_by_survey", 0) + 1
                            continue
                    if mapped is not None:
                        s_at = part.project(mapped)
                        q = mapped
                    else:
                        s_at = c["setback_m"] + (sc.half[i] - abs(o)) + 1.0
                        s_at = min(max(s_at, 0.0), part.length) if end == 0.0 else max(part.length - s_at, 0.0)
                        q = part.interpolate(s_at)
                    q2 = part.interpolate(min(s_at + 1.0, part.length))
                    q1 = part.interpolate(max(s_at - 1.0, 0.0))
                    along_v = np.array([q2.x - q1.x, q2.y - q1.y])
                    if np.linalg.norm(along_v) < 1e-6:
                        continue
                    across = np.array([-along_v[1], along_v[0]])
                    z = float(self.surface(q.x, q.y)[0])
                    look = "steel_grey" if rr.random() < c["galvanised_share"] else "pole_wood"
                    if c.get("film_check", True) and self.survey_rows() and self.film_covers("LR"[col], s_lap):
                        n_ = op[0][1].get("notes", "").lower()      # the look the film gives, where it gives one
                        look = "pole_wood" if re.search(r"timber|wood", n_) else "steel_white" if "white" in n_ else \
                            "steel_grey" if re.search(r"metal|galvan|steel", n_) else look
                    post_ = "pole_wood"
                    pgc_ = pg_mod.cfg(sc.c)
                    if pgc_ and pgc_.get("gate_looks", True) and pgc_.get("rule_gates_need_film", True):
                        look = pg_mod.gate_look(op_[0][1].get("notes", ""), pgc_.get("timber_look", "sill_stone"))
                        post_ = pgc_.get("post_look", "pole_wood")
                    sf.five_bar_gate(self.lay, np.array([q.x, q.y]), across, z, self.P, look=look, post=post_)
                    done.append((i, col))
                    self.log("field_gate", i, col, "map" if mapped is not None else "map track, gate by rule", r["class"])

    # ------------------------------------------------------------------ small furniture
    def small(self):
        sc, c = self.sc, self.c.get("small", {})
        reach = c.get("reach_m", 25)
        for r, g in sc.infra:
            if g.geom_type != "Point" or r["class"] not in ("bench", "waste_basket", "bollard"):
                continue
            i, o, along = self.surface.station_offset(np.array([g.x]), np.array([g.y]))
            i, o = int(i[0]), float(o[0])
            if abs(float(along[0])) > 2.0 or not (0.4 < abs(o) - sc.half[i] < reach):
                continue
            if r["class"] == "bollard" and abs(o) - sc.half[i] < sc.c["furniture_reach_m"]:
                continue                                     # already placed by Scenery's furniture pass
            col = 0 if o > 0 else 1
            z = float(self.surface(g.x, g.y)[0])
            t = np.array([sc.te[i], sc.tn[i]])
            f = -np.sign(o) * np.array([sc.le[i], sc.ln[i]])
            {"bench": sf.bench, "waste_basket": sf.litter_bin, "bollard": sf.bollard}[r["class"]](self.lay, g.x, g.y, z, t, f, self.P)
            self.log(r["class"], i, col, "map")
        # T-129 (QA of lap 0.40.20, 37,171 L): street furniture the films show where no map point or rule puts any,
        # one piece per entry (config/dressing.yaml pieces_t129, top level: at_m lap station, side, kind bench | litter_bin, beyond_m past the
        # road edge, look). false = none, as lap 0.40.21
        p129 = self.c.get("pieces_t129") or {}
        if p129.get("enabled", False):
            lo_, hi_ = float(sc.st[0]), float(sc.st[-1])
            for p_ in p129.get("pieces") or []:
                if not (lo_ <= float(p_["at_m"]) <= hi_):
                    continue
                i = int(np.argmin(np.abs(np.asarray(sc.st, float) - float(p_["at_m"]))))
                col = 0 if p_["side"] == "L" else 1
                x, y, z, t, f = self.at(i, col, float(p_.get("beyond_m", 2.5)))
                if p_["kind"] == "bench":
                    sf.bench(self.lay, x, y, z, t, f, self.P)
                else:
                    sf.litter_bin(self.lay, x, y, z, t, f, self.P, look=str(p_.get("look", "metal_green")))
                self.log(str(p_["kind"]), i, col, "seen (film, small.pieces_t129)")
        # grit bins and bollards at public junction mouths
        gb = c.get("grit_bins", {})
        for col in (0, 1):
            for run in _runs(sc.mouth_gw[:, col]):
                i = int(run[0])
                rr = rng_for(("junction", col, i))
                town = self.town[i, col]
                share = gb.get("mountain_share", 0.8) if self.mountain[i] else gb.get("at_public_junctions_share", 0.45)
                ok_ = (self.grade[run].max() >= gb.get("min_grade_pct", 4.0) or self.mountain[i]) and rr.random() < share
                if gb.get("film_check", True) and self.survey_rows() and self.film_covers("LR"[col], float(sc.st[i])):
                    # the films decide (furniture audit): the 21 yellow bins by rule stood where both films show none;
                    # a bin stands only where the survey logs one (13,820 R: orange lidded bin on the wall, 2023 284.3 s)
                    ok_ = bool(self.survey_near("furniture", ("grit_bin",), "LR"[col], float(sc.st[i]), 30.0, ("med", "high")))
                if ok_:
                    j = max(0, i - int(4 / self.step))
                    x, y, z, t, f = self.at(j, col, self.boundary(j, col) * 0.6 + 0.6)
                    sf.grit_bin(self.lay, x, y, z, t, f, self.P)
                    self.log("grit_bin", j, col, "rule")
                if town and sc.pav[i, col] and rr.random() < c.get("bollards_at_town_junctions_share", 0.35):
                    for j in (max(0, i - 1), min(self.n - 1, int(run[-1]) + 1)):
                        x, y, z, t, f = self.at(j, col, 0.45)
                        sf.bollard(self.lay, x, y, z, t, f, self.P)
                        self.log("bollard", j, col, "rule")

    # ------------------------------------------------------------------ petrol stations
    def petrol(self):
        sc = self.sc
        within = self.c.get("signs_on_buildings", {}).get("petrol_within_m", 45)
        done = []
        # the stripe round the canopy: the colour the films give for a forecourt within 120 m on that side (SEEN: Union
        # Mills 4,230 m L "red-trimmed canopy", 2023 film 112.8 s); green by rule where no film names one (ESTIMATED)
        seen = []
        sp = getattr(sc, "work", sc.root) / "data/roadside_survey.csv"
        if sp.exists():
            for r in csv.DictReader(sp.open(encoding="utf-8")):
                if r["kind"] == "building" and r["value"] == "petrol_station" and r["side"] in ("L", "R") and \
                        r["film"] != "video_car2022":        # 2022 colours may be gone: the newer films' only
                    n_ = (r.get("notes") or "").lower()
                    look = "sign_red" if re.search("red|orange", n_) else "banner_yellow" if "yellow" in n_ else \
                        "sign_blue" if "blue" in n_ else "sign_green" if "green" in n_ else None
                    if look:
                        seen.append((float(r["station_from_m"]), r["side"], look, r["confidence"] == "high"))

        def stripe(j, col):
            near = [(not hi, abs(a - sc.st[j]), look) for a, sd, look, hi in seen if sd == "LR"[col] and abs(a - sc.st[j]) < 120.0]
            return min(near)[2] if near else "sign_green"
        # One filling station per site (14 Dec 2026, Chris: Union Mills drew its forecourt twice). Three generators
        # draw forecourts: the film canopy on the mapped canopy footprint (film_buildings, sc.film_canopies), a
        # landmark forecourt (config/landmarks.yaml model: forecourt) and this one (map place or film sighting, a
        # canopy by rule). This one now stands back within `petrol_site_m` (either side: the map's points fell on the
        # wrong side at Kirk Michael 24,002 R and Ramsey 38,186 R, whose forecourts the films show on the left) of the
        # other two, and drops a map place where the films cover the road there and log no filling station within
        # `petrol_film_absent_m` (Ellan Vannin Fuels 23,510 L: the 2023 onboard 489.5-492.5 s shows houses only).
        # SEEN: Union Mills one forecourt, after the grey terrace, 2023 112.6-113.5 s, Harrison 2025 94.9-95.4 s.
        # petrol_one_per_site: false = as 0.27.0.
        one_site = bool(self.c.get("petrol_one_per_site", True))
        site_m = float(self.c.get("petrol_site_m", 150.0))
        sites = []
        if one_site:
            sites = [float(m_) for m_, *_ in (getattr(sc, "film_canopies", None) or [])]
            lm_ = getattr(sc, "landmarks", None)
            for bi, it in (getattr(lm_, "by_building", None) or {}).items():
                if it.get("model") == "forecourt" and bi < len(sc.buildings):
                    c_ = sc.buildings[bi][1].centroid
                    k_ = int(self.surface.station_offset(np.array([c_.x]), np.array([c_.y]))[0][0])
                    sites.append(float(sc.st[k_]))
        skipped = []

        def taken(i_, why):
            if not one_site:
                return False
            s_ = float(sc.st[i_])
            if any(abs(s_ - m_) < site_m for m_ in sites):
                skipped.append(f"{s_:.0f} ({why}: a film or landmark forecourt within {site_m:.0f} m)")
                return True
            return False
        for r, g in sc.places:
            if r.get("basic_category") != "gas_station" or g.geom_type != "Point":
                continue
            i, o, along = self.surface.station_offset(np.array([g.x]), np.array([g.y]))
            i, o = int(i[0]), float(o[0])
            ed = abs(o) - sc.half[i]
            if abs(float(along[0])) > 2.0 or ed > within or any(abs(i - j) * self.step < 80 for j in done):
                continue
            nm_ = (r.get("names") or {}).get("primary") or "map place"
            if taken(i, nm_):
                continue
            if one_site and self.survey_rows() and self.film_covers("L", float(sc.st[i])) and self.film_covers("R", float(sc.st[i])) \
                    and not self.survey_near("building", ("petrol_station",), "L", float(sc.st[i]), float(self.c.get("petrol_film_absent_m", 200.0))) \
                    and not self.survey_near("building", ("petrol_station",), "R", float(sc.st[i]), float(self.c.get("petrol_film_absent_m", 200.0))):
                skipped.append(f"{float(sc.st[i]):.0f} ({nm_}: the films cover both sides and log no filling station)")
                continue
            col = 0 if o > 0 else 1
            placed = False
            for be in (max(ed, 6.0), 8.0, 11.0, 14.0, 18.0):
                for di in (0, 6, -6, 12, -12, 20, -20):
                    j = int(np.clip(i + round(di / self.step), 0, self.n - 1))
                    x, y, z, t, f = self.at(j, col, be + 4.0)
                    foot = shapely.Polygon([np.array([x, y]) + t * a * 6.5 + f * b * 4.5 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                    if self.btree is None or not len(self.btree.query(foot, predicate="intersects")):
                        sf.petrol_station(self.lay, x, y, z, t, f, self.P, stripe=stripe(j, col))
                        self.log("petrol_forecourt", j, col, "map place, canopy by rule", (r.get("names") or {}).get("primary") or "")
                        done.append(i)
                        placed = True
                        break
                if placed:
                    break
        # forecourts the films saw that the map has no place for (count gaps: 7 sightings, 3 modelled), at their side
        # and station; skipped within 150 m of a forecourt already placed. ESTIMATED: size and depth, by rule.
        path = getattr(sc, "work", sc.root) / "data/roadside_survey.csv"
        if not path.exists() or not self.c.get("petrol_from_films", True):
            self._petrol_report(skipped)
            return
        st0 = sc.st                         # lap stations, as the survey
        for r in csv.DictReader(path.open(encoding="utf-8")):
            if r["kind"] != "building" or r["value"] != "petrol_station" or r["confidence"] not in ("med", "high") \
                    or r["side"] not in ("L", "R") or "distance" in (r.get("notes") or "") or r["film"] == "video_car2022":
                continue
            if not st0[0] <= float(r["station_from_m"]) <= st0[-1]:
                continue
            i = int(np.clip(np.searchsorted(st0, float(r["station_from_m"])), 0, self.n - 1))
            if any(abs(i - j) * self.step < 150 for j in done) or sc.pit_rows[i]:
                continue
            if taken(i, f"film row {r['film']} {r.get('t_from_s', '')} s"):
                continue
            col = 0 if r["side"] == "L" else 1
            for be in (6.0, 8.0, 11.0, 14.0):
                for di in (0, 6, -6, 12, -12, 20, -20):
                    j = int(np.clip(i + round(di / self.step), 0, self.n - 1))
                    x, y, z, t, f = self.at(j, col, be + 4.0)
                    foot = shapely.Polygon([np.array([x, y]) + t * a * 6.5 + f * b * 4.5 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                    if self.btree is None or not len(self.btree.query(foot, predicate="intersects")):
                        sf.petrol_station(self.lay, x, y, z, t, f, self.P, stripe=stripe(j, col))
                        self.log("petrol_forecourt", j, col, "film sighting, canopy by rule", r.get("notes", "")[:60])
                        done.append(i)
                        break
                else:
                    continue
                break
        self._petrol_report(skipped)

    def _petrol_report(self, skipped):
        """Prints and counts the forecourts petrol() left to another generator or dropped (stats petrol_skipped)."""
        self.sc.stats["petrol_skipped"] = list(skipped)
        if skipped:
            print("petrol: one forecourt per site, left out " + "; ".join(skipped), flush=True)

    # ------------------------------------------------------------------ race day
    def marker_posts(self):
        """Verge marker posts on open stretches (dressing.marker_posts): about 1 m, white with a black band
        and a red reflector band (or, with band: red, a red top band), set back from the road edge. Seen on the Mountain Mile in the 2025 onboard
        (docs/film-2025-harrison.md 2e), where they replaced the fences in 2023."""
        sc = self.sc
        rows = list(self.c.get("marker_posts") or [])
        mmp = sc.c.get("mountain_marker_posts") or {}
        if mmp.get("enabled", False):
            # T-084 (config/course.yaml scenery.mountain_marker_posts): the Mountain's rows are the switch's, SEEN per run;
            # dressing.yaml's rows inside its stretch give way. false = dressing.yaml's rows, as 0.39.1
            a_, b_ = float(mmp.get("from_m", 0)), float(mmp.get("to_m", 0))
            rows = [r for r in rows if not (a_ <= float(r["from_m"]) and float(r["to_m"]) <= b_)] + list(mmp.get("rows") or [])
            import mountain_posts                # T-084 round 2 (edge lane): the posts one by one from the films
            if mountain_posts.on(sc.c, "mountain_posts_film"):
                rows = rows[:len(rows) - len(mmp.get("rows") or [])]     # false = the rule rows above, as 0.40.16
                mountain_posts.draw(self, sc.c.get("mountain_posts_data"), mountain_posts.on(sc.c, "mountain_post_look_2025"))
        for r in rows:
            every = max(1, int(round(float(r.get("every_m", 60)) / self.step)))
            sides = (0, 1) if r.get("side", "B") == "B" else ((0,) if r["side"] == "L" else (1,))
            on = np.nonzero((sc.st >= float(r["from_m"])) & (sc.st <= float(r["to_m"])))[0]
            for col in sides:
                for i in on[(col * every // 2)::every]:        # the two sides staggered
                    if self.block[i, col] or sc.pit_rows[i]:
                        continue
                    x, y, z, t, f = self.at(int(i), col, float(r.get("beyond_m", 1.5)))
                    hd = sf._hd(t)
                    h = float(r.get("height_m", 1.0))
                    sf._abox(self.lay, "Furniture", "frame_white", x, y, z - 0.1, self.P, 0.12, 0.12, h + 0.1, hd)
                    if r.get("band") == "red":
                        # white with a red top band (the left-hand posts on the Windy approach and after the 32nd,
                        # 2023 film 1067-1078 s and 1118-1121 s)
                        sf._abox(self.lay, "Furniture", "sign_red", x, y, z + h - 0.3, self.P, 0.13, 0.13, 0.25, hd)
                    else:
                        sf._abox(self.lay, "Furniture", "trim_black", x, y, z + h - 0.35, self.P, 0.13, 0.13, 0.15, hd)
                        sf._abox(self.lay, "Furniture", "sign_red", x, y, z + h - 0.18, self.P, 0.13, 0.13, 0.1, hd)
                    self.log("marker_post", int(i), col, r.get("source", "rule (film 2025: Mountain Mile)"))

    def round_bales(self):
        """Rows of wrapped round bales (dressing.race_day.round_bales): each {at_m, side, count, gap_m,
        beyond_m, look}. Seen in the 2026 film (docs/film-2026-explained.md 2.7); stations ESTIMATED."""
        sc = self.sc
        rows_on = self.race_model("bale_rows")
        for r in (self.c.get("race_day", {}).get("round_bales") or []):
            # T-105 race_day.models.bale_rows: a row's `film` block (count, place, upright as a frame shows them) speaks
            # over the row, and rows marked film_only are drawn; false = the rows as 0.40.7
            if r.get("film_only") and not rows_on:
                continue
            if rows_on and r.get("film"):
                r = {**{k: v for k, v in r.items() if not k.startswith("tyres")}, **r["film"]}
            col = 0 if r.get("side", "L") == "L" else 1
            n, gap = int(r.get("count", 2)), float(r.get("gap_m", 1.3))
            # race_day.t137.bale_spots (T-137, 20 Dec): a row's bales at the offsets the films show (metres along the
            # road from at_m) instead of side by side; enabled false = as lap 0.40.22
            t137_ = (self.c.get("race_day") or {}).get("t137") or {}
            spots_ = next((q for q in t137_.get("bale_spots") or [] if t137_.get("enabled", False) and q.get("enabled", True)
                           and q["side"] == r.get("side", "L") and abs(float(q["at_m"]) - float(r["at_m"])) <= 1.0), None)
            offs_ = [float(v) for v in spots_["offsets_m"]] if spots_ else None
            if offs_:
                n = len(offs_)
            as_tyres = bool(r.get("tyres")) and self.race_model("tyre_stack")
            if as_tyres:                        # T-105: the row is tyre stacks in the film, not bales (its `tyres` note)
                n, gap = int(r["tyres"]), 0.64
            at = float(r["at_m"])
            if at < float(sc.st[0]) - 5.0 or at > float(sc.st[-1]) + 5.0:
                continue                        # outside this section (it stood at a section's end, 15 Dec)
            if offs_:
                self.film_stats["t137_bale_spots"] = self.film_stats.get("t137_bale_spots", 0) + 1
            off_k = (lambda k: offs_[k]) if offs_ else (lambda k: (k - (n - 1) / 2) * gap)
            for dm in [0] + [v for m_ in range(2, 32, 2) for v in (m_, -m_)]:   # slide clear of junction mouths, up to 30 m
                ks = [int(np.argmin(np.abs(sc.st - (at + dm + off_k(k))))) for k in range(n)]
                if not any(self.block[j, col] or sc.pit_rows[j] for j in ks):
                    at += dm
                    break
            for k in range(n):
                s = at + off_k(k)
                i = int(np.argmin(np.abs(sc.st - s)))
                if self.block[i, col] or sc.pit_rows[i]:
                    continue
                x, y, z, t, f = self.at(i, col, float(r.get("beyond_m", 1.0)))
                if as_tyres:
                    x, y, z, t, f = self.at(i, col, float(r.get("tyres_beyond_m", 0.6)))
                    sf.tyre_stack_real(self.lay, x, y, z, self.P, n=5, seed=k)
                    self.log("race_tyre_stack", i, col, r.get("tyres_why", r.get("why", "film")))
                    continue
                sf.round_bale(self.lay, x, y, z, t, self.P, look=r.get("look", "bale_black_wrap"),
                              upright=bool(r.get("upright", False)))
                self.log("round_bale", i, col, r.get("why", "film 2026"))

    def race_day(self):
        sc, c = self.sc, self.c.get("race_day", {})
        # race_day.life (Chris, 15 Dec 2026, after his 0.35.1 lap: the people, marshals, campsites, flags, cars and
        # bunting "are not adding any immersion due to their low quality"): false = no marshal posts, TV towers,
        # enclosures or film furniture (tents, gazebos, toilets, vans); the barriers, boards and flag panels stay.
        life_on = bool(c.get("life", True))
        self.build_edges()
        self.survey_barriers()               # first: marshal posts, enclosures and the crowd then stand behind them
        path = getattr(sc, "work", sc.root) / "data/pace_notes.csv"
        corners = {}
        if path.exists():
            for r in csv.DictReader(path.open()):
                try:
                    corners[r["corner"]] = (float(r["station_m"]), r.get("direction_shape") or "",
                                            float(r["min_radius_m"]) if r.get("min_radius_m") else None)
                except ValueError:
                    continue
        logged = []
        rpath = getattr(sc, "work", sc.root) / "data/roadside_reference.csv"
        if rpath.exists():
            logged = [float(r["station_from_m"]) for r in csv.DictReader(rpath.open()) if r["feature"] in ("marshal_post", "marshal_hut")]

        def outside(name):
            s, d, _ = corners[name]
            i = self.idx(s)
            if i is None:
                return None, None
            if d in ("L", "R"):
                col = 1 if d == "L" else 0                 # outside of a left-hander is the right
            else:
                col = 1 if self.turn[i] > 0 else 0
            return i, col

        if c.get("marshal_posts_at_corners", True) and life_on:
            for name, (s, d, rad) in corners.items():
                if any(abs(s - x) < c.get("marshal_skip_near_logged_m", 250) for x in logged) or name.startswith("Start"):
                    continue
                i, col = outside(name)
                if i is None or sc.pit_rows[i]:
                    continue
                if self.film_on and self.f_cov[i, col]:       # the film covers this corner: its marshal rows stand
                    self.film_stats["rule_marshal_posts_dropped"] = self.film_stats.get("rule_marshal_posts_dropped", 0) + 1
                    continue
                for di in (0, 8, -8, 16, -16):
                    j = int(np.clip(i + round(di / self.step), 0, self.n - 1))
                    if self.block[j, col]:
                        continue
                    # behind the wall, hedge or bank drawn there (v16q: posts and marshals stood on the verge in
                    # front of the edge, or in it); 2.5 m off the nominal boundary where nothing is drawn
                    got = self.behind_edge(j, col, 2.4)
                    x, y, z, t, f = self.at(j, col, got[0] + 1.2 if got is not None and got[3] is None else self.boundary(j, col) + 2.5)
                    if self.clear_of_buildings(x, y, 1.5):
                        sf.marshal_post_board(self.lay, x, y, z, t, f, self.P)
                        self.marshal_spots.append((x, y, z, t, f))
                        self.log("marshal_post", j, col, "rule (corner from pace notes)", name)
                        break
        fp = c.get("flag_panels") or {}
        if fp.get("count") and corners:
            named = sorted((s, name) for name, (s, _, _) in corners.items() if not name.startswith("Start"))
            st = np.array([s for s, _ in named])
            want = np.linspace(st[0], st[-1], int(fp["count"]))
            used = set()

            reach = float(fp.get("search_m", 40))   # towns: junction mouths and buildings fill the corner itself
            shifts = [0.0] + [v for d_ in np.arange(4.0, reach + 0.1, 4.0) for v in (-d_, d_)]

            clear = max(1, int(round(float(fp.get("mouth_clear_m", 6.0)) / self.step)))   # keep out of road mouths (review-v16f)

            def put(i, col, name, basis):
                for c_ in (col, 1 - col):            # outside of the bend first, then the inside
                    for di in shifts:
                        j = int(np.clip(i + round(di / self.step), 0, self.n - 1))
                        if self.block[max(0, j - clear):j + clear + 1, c_].any() or sc.pit_rows[j]:
                            continue
                        for sb_ in (fp.get("setback_m", 1.0), 0.4):
                            x, y, z, t, f = self.at(j, c_, self.boundary(j, c_) + sb_)
                            if self.clear_of_buildings(x, y, 1.0):
                                sf.flag_panel(self.lay, x, y, z, t, f, self.P)
                                self.log("flag_panel", j, c_, basis, name)
                                return True
                return False

            def place(name):
                i, col = outside(name)
                if i is None:
                    return False
                i = int(np.clip(i - round(fp.get("before_m", 10) / self.step), 0, self.n - 1))
                return put(i, col, name, "estimated (positions not published)")

            placed, failed = 0, []
            seen_s = [float(r["station_m"]) for r in fp.get("seen") or []]
            near_seen = float(fp.get("seen_spacing_m", 400.0))   # no corner panel this close to a seen one (the Creg pair)
            for k_, (s_, _) in enumerate(named):
                if any(abs(s_ - v) < near_seen for v in seen_s):
                    used.add(k_)
            for r in fp.get("seen") or []:           # panels seen in the films, placed as seen
                i = self.idx(float(r["station_m"]))
                m_ = float(self.to_new(np.array([float(r["station_m"])]))[0]) if self.to_new is not None else float(r["station_m"])
                if i is not None and abs(float(self.s_map[i]) - m_) > 20.0:
                    i = None                        # beyond the ends of a section build (idx gives the nearest end)
                if i is not None and put(i, 0 if r.get("side", "L") == "L" else 1, r.get("why", "seen"), "seen (film)"):
                    placed += 1
            # the rest spread over named corners (ESTIMATED), only if asked: none of the 39 stood where a film shows one
            want = np.linspace(st[0], st[-1], max(0, int(fp["count"]) - placed)) if fp.get("estimated", True) else []
            for w in want:                          # nearest free corner to each target that takes a panel
                for k in np.argsort(np.abs(st - w))[:6]:
                    if int(k) in used:
                        continue
                    used.add(int(k))
                    if place(named[int(k)][1]):
                        placed += 1
                        break
                    failed.append(named[int(k)][1])
            print(f"flag panels: {placed} of {fp['count']}; corners with no spot: {', '.join(failed) or 'none'}")
        for name in (c.get("tv_towers", []) if life_on else []):
            if name not in corners:
                continue
            i, col = outside(name)
            if i is None:
                continue
            if self.film_on and self.f_cov[i, col]:           # towers stand where the films show them (film_furniture)
                self.film_stats["rule_tv_towers_dropped"] = self.film_stats.get("rule_tv_towers_dropped", 0) + 1
                continue
            for di in (0, 15, -15, 30, -30, 45):
                j = int(np.clip(i + round(di / self.step), 0, self.n - 1))
                x, y, z, t, f = self.at(j, col, self.boundary(j, col) + c.get("tv_tower_setback_m", 9))
                if self.clear_of_buildings(x, y, 2.5):
                    sf.tv_tower(self.lay, x, y, z, t, f, self.P)
                    self.log("tv_tower", j, col, "rule", name)
                    break
        for name in (c.get("enclosures", []) if life_on else []):
            if name not in corners:
                continue
            i, col = outside(name)
            if i is None:
                continue
            half = int(c.get("enclosure_length_m", 70) / 2 / self.step)
            run = np.arange(max(0, i - half), min(self.n, i + half))
            run = run[~self.block[run, col] & ~sc.pit_rows[run]]
            if len(run) < 5:
                continue
            if self.film_on and self.f_cov[run, col].mean() > 0.5:    # a rule's bank, barriers and gazebos: the film decides
                self.film_stats["rule_enclosures_dropped"] = self.film_stats.get("rule_enclosures_dropped", 0) + 1
                continue
            side = 1.0 if col == 0 else -1.0
            every = max(1, int(round(2.0 / self.step)))
            k = run[::every]
            o = sc.half[k] + np.array([self.boundary(int(j), col) for j in k]) + c.get("enclosure_setback_m", 3.5) + 1.5
            d = np.c_[sc.pe[k] + side * sc.le[k] * o, sc.pn[k] + side * sc.ln[k] * o]
            ok = np.array([self.clear_of_buildings(x, y, 1.0) for x, y in d])
            for sub in _runs(ok):
                if len(sub) >= 4:
                    sc._wall(self.lay, d[sub], 1.0, 3.0, "bank", self.surface, self.P, kind="Spectators")
                    dd = d[sub] - np.c_[side * sc.le[k[sub]], side * sc.ln[k[sub]]] * 1.9
                    sc._panels(self.lay, dd, "barrier_yellow", self.surface, self.P)
            for g_ in range(3):
                j = int(run[int(len(run) * (g_ + 1) / 4)])
                x, y, z, t, f = self.at(j, col, self.boundary(j, col) + c.get("enclosure_setback_m", 3.5) + 5.0)
                if self.clear_of_buildings(x, y, 2.2):
                    sf.gazebo(self.lay, x, y, z, t, f, self.P, look=["steel_white", "sign_blue", "sign_red"][g_ % 3])
            self.log("spectator_enclosure", i, col, "rule", name)
        sb = c.get("slow_corner_bales") or {}
        if sb:
            named = sb.get("corners") or {}                 # film-placed corners: exactly these (review-v16d 6)
            for name, (s, d, rad) in corners.items():
                spec = named.get(name) if named else None
                if named and spec is None:
                    continue
                if not named and (rad is None or rad > sb.get("max_radius_m", 45)):
                    continue
                i, col0 = outside(name)
                if i is None:
                    continue
                spec = spec or {}
                sd = spec.get("side")                        # L, R or B (both) as the film; default the outside
                for col in ((0, 1) if sd == "B" else (0,) if sd == "L" else (1,) if sd == "R" else (col0,)):
                    # the typed survey rows draw this corner's boards where they saw them (no second run on top)
                    if self.film_barrier(i, col, ("boards", "air", "blocks", "panels", "fence"), reach=2):
                        self.film_stats["corner_runs_left_to_film"] = self.film_stats.get("corner_runs_left_to_film", 0) + 1
                        continue
                    self._board_run(sc, sb, spec, name, i, col, named)
        # race_day.fixed (T-105, Chris 19 Dec 2026: "barriers, marshall huts, tyre walls, and bales ... wherever we're
        # confident they exist"): the fixed, unpeopled film furniture each under its own switch, drawn with life off.
        # Life on draws everything as before (life is the master for people, tents, toilets and the rule kinds).
        fx = self.fixed_switches()
        if self.film_on and (life_on or any(fx.values())):
            self.film_furniture(life_on=life_on, fixed=fx)
        if c.get("pieces"):
            self.film_pieces()
        if self.film_on and any(((c.get("audit") or {}).get(k_, False)) for k_ in ("bale_groups", "scaffold", "huts", "post_boards", "flag_panels")):
            self.audit_pieces()
        if self.film_on and self.slice3("mouth_closures"):
            self.audit_mouth_closures()
        if self.film_on and self.slice4("mouth_closures"):
            self.slice4_mouth_closures()
        if self.film_on and self.slice3("stands"):
            self.scaffold_stands()
        if self.slice5("marshal_huts"):
            self.slice5_huts()
        if self.film_on:
            self.film_padding()
            self.film_screens()
            print("race day from the films: " + ", ".join(f"{k_} {v}" for k_, v in sorted(self.film_stats.items())))

    def film_tent3d(self, notes, x, y, z, t, f, look):
        """crowds.yaml life3d.marquees / gazebos: a film `tent` row drawn as the marquee or pop-up gazebo its notes
        describe (life3d.tent_size: "long white marquee about 15 m", "white gazebo, about 3 x 6 m"), grown away from the
        road from the old 3 x 3 m spot and shortened in 3 m bays until it clears the buildings. Returns "marquee",
        "gazebo" or None (off: the old gazebo). SEEN: kind, colour and the size where the notes give it; ESTIMATED: the
        rest (9 m marquee, 6 m or 9 m wide, 3 x 3 m gazebo)."""
        import life3d
        if not (life3d.on("marquees") or life3d.on("gazebos")):
            return None
        kind_, A_, B_ = life3d.tent_size(notes)
        t2 = np.array([t[0], t[1]]) / max(float(np.hypot(t[0], t[1])), 1e-9)
        f2 = np.array([f[0], f[1]]) / max(float(np.hypot(f[0], f[1])), 1e-9)
        fs = self.film_stats

        def fits(L_, W_):
            cx, cy = np.array([x, y]) - f2 * max(W_ / 2 - 1.5, 0.0)
            for a in np.linspace(-L_ / 2, L_ / 2, max(2, int(L_ / 3) + 1)):
                for b in np.linspace(-W_ / 2, W_ / 2, max(2, int(W_ / 3) + 1)):
                    if not self.clear_of_buildings(cx + t2[0] * a + f2[0] * b, cy + t2[1] * a + f2[1] * b, 0.8):
                        return None
            return float(cx), float(cy)

        n_ = notes.lower()
        if kind_ == "marquee" and life3d.on("marquees"):
            L_ = A_
            while L_ >= 6.0:
                c_ = fits(L_, B_)
                if c_ is not None:
                    zc = float(self.surface(np.array([c_[0]]), np.array([c_[1]]))[0])
                    roof = "sign_blue" if "blue" in n_ else "canvas_white"
                    life3d.marquee(self.lay, c_[0], c_[1], zc, t2, f2, self.P, length=L_, width=B_, kind="Spectators",
                                   roof_look=roof, surface=self.surface)
                    fs["life3d_marquees"] = fs.get("life3d_marquees", 0) + 1
                    fs["life3d_marquee_m"] = fs.get("life3d_marquee_m", 0) + int(L_)
                    return "marquee"
                L_ -= 3.0
            fs["life3d_marquee_no_room"] = fs.get("life3d_marquee_no_room", 0) + 1
            A_, B_ = 3.0, 3.0
        if not life3d.on("gazebos"):
            return None
        c_ = fits(A_, B_) if (A_, B_) != (3.0, 3.0) else None
        if c_ is None:
            A_, B_, c_ = 3.0, 3.0, (float(x), float(y))
        zc = float(self.surface(np.array([c_[0]]), np.array([c_[1]]))[0])
        life3d.gazebo(self.lay, c_[0], c_[1], zc, t2, f2, self.P, look=look, kind="Spectators", size=(A_, B_), surface=self.surface)
        fs["life3d_film_gazebos"] = fs.get("life3d_film_gazebos", 0) + 1
        return "gazebo"

    # ------------------------------------------------------------------ marshal posts, huts, towers, tents (films)
    def fixed_switches(self):
        """config/dressing.yaml race_day.fixed (T-105): {kind: on} for the fixed, unpeopled film furniture drawn with
        race_day.life off. Missing block = all off (as 0.40.5)."""
        fx = (self.c.get("race_day") or {}).get("fixed") or {}
        return {k: bool(fx.get(k, False)) for k in ("marshal_posts", "marshal_huts", "scaffold_platforms", "tv_towers")}

    def race_model(self, name):
        """config/dressing.yaml race_day.models.<name> (T-105): the better model of a race-week piece; false = the old one."""
        return bool(((self.c.get("race_day") or {}).get("models") or {}).get(name, False))

    def _landmark_huts(self):
        """(station, col) of the huts, shelters, boxes and cabins drawn as landmarks (config/landmarks.yaml: the Gooseneck,
        the Mountain's shelters, the green steel huts): a film hut row within reach of one on that side is that hut."""
        lm = getattr(self.sc, "landmarks", None)
        out = []
        for r in getattr(lm, "rows", []) or []:
            nm = str(r.get("name", "")).lower()
            if r.get("type") == "cabin" or (r.get("type") == "building" and re.search(r"hut|shelter|\bbox\b|cabin|hutch", nm)):
                try:
                    out.append((float(r["station_m"]), 0 if float(r["offset_m"]) > 0 else 1))
                except (KeyError, TypeError, ValueError):
                    continue
        return out

    def film_furniture(self, life_on=True, fixed=None):
        """Marshal posts and huts, TV towers and scaffold platforms, tents and portable toilets where the films
        show them (data/raceday_survey.csv, med or high confidence; a sighting in both films within 40 m is one
        thing). Kind, side and station SEEN; models and exact offsets ESTIMATED. Each stands at the surveyed
        setback, behind any edge drawn nearer the road. A post or hut already placed from the older film log
        (data/roadside_reference.csv) within 60 m on that side is not placed twice.
        T-105 (19 Dec 2026): with race_day.life off, only the kinds race_day.fixed turns on are drawn (marshal_posts: the
        board on posts, flag box and bench, no figure; marshal_huts: huts, cabins, sentry boxes and shelters, not a
        gazebo; scaffold_platforms; tv_towers: tv_tower and camera_platform rows), in RaceDay (solid); tents, gazebos and
        portable toilets stay with life. Nobody stands at them (marshal_spots only with life). Under life_on everything
        is drawn as before."""
        import re
        import raceday
        sc, fs = self.sc, self.film_stats
        fixed = fixed or {}
        on = (lambda k: True) if life_on else (lambda k: bool(fixed.get(k, False)))
        new_models = not life_on                       # the T-105 models and placing rules apply to the fixed kinds
        old = [(m_, c2) for k2, m_, c2 in getattr(sc, "_log_points", []) if k2 in ("marshal_hut", "marshal_post")]
        # a permanent hut drawn as a landmark on its map footprint (the Gooseneck's, landmark_models.glazed_hut) is the
        # same hut the film saw: not drawn twice
        old += list(getattr(getattr(sc, "landmarks", None), "marshal_points", []))
        lm_huts = self._landmark_huts() if new_models else []
        done = []

        def count(k):
            fs[k] = fs.get(k, 0) + 1

        scaff = [r for r in self.film.unique("furniture", ("scaffold",))] if new_models else []
        moved5 = self._slice5_replaced()             # T-105 slice 5: survey hut rows a data/marshal_huts.csv row replaces
        for r in self.film.unique("marshal", ("post", "hut")):
            if not sc.st[0] - 5 <= (r["a"] + r["b"]) / 2 <= sc.st[-1] + 5:
                continue
            if r["value"] == "hut" and any(abs((r["a"] + r["b"]) / 2 - s5) < 8.0 and r["side"] in (sd5, "B")
                                           for s5, sd5 in moved5):
                count("slice5_survey_hut_replaced")      # drawn where the films put it, by slice5_huts
                continue
            n_ = r["notes"].lower()
            is_tent = r["value"] == "hut" and bool(re.search(r"gazebo|canopy|tent", n_))
            if not life_on:
                if is_tent or not on("marshal_huts" if r["value"] == "hut" else "marshal_posts"):
                    count("fixed_off_" + ("tent" if is_tent else r["value"]))
                    continue
            for col in ((0, 1) if r["side"] == "B" else (0,) if r["side"] == "L" else (1,)):
                m_ = (r["a"] + r["b"]) / 2
                if any(c2 == col and abs(m_ - s2) < 60.0 for s2, c2 in old + done):
                    count("marshal_points_already_there")
                    continue
                if new_models and r["value"] == "hut" and any(c2 == col and abs(m_ - s2) < (90.0 if re.search(r"stone|permanent|pyramid|slate", n_) else 45.0)
                                                              for s2, c2 in lm_huts):
                    count("hut_is_a_landmark")           # the Mountain's shelters and green huts are drawn as landmarks
                    continue
                if new_models and r["value"] == "post" and on("scaffold_platforms") and any(
                        (s_r["side"] in ("B", "LR"[col])) and abs((s_r["a"] + s_r["b"]) / 2 - m_) < 15.0 for s_r in scaff):
                    count("post_on_scaffold")            # the post is the scaffold platform's board (drawn with it)
                    continue
                got = self.film_spot(r, col, need=2.4 if r["value"] == "hut" else 1.6, min_back=2.0, bare_min=4.0)
                if got is None:
                    count("no_room")
                    continue
                j, x, y, z, t, f = got
                if r["value"] == "hut":
                    if is_tent:
                        sf.gazebo(self.lay, x, y, z, t, f, self.P, look="sign_blue" if "blue" in n_ else "steel_white", kind="RaceDay")
                    else:
                        hk = sf.hut_kind(n_, True)
                        # 0.19.0: a "sentry-box" row is the narrow open shelter (sf.sentry_box), not a 2.4 m hut;
                        # race_day.film.sentry_box: false = as 0.18.0
                        if hk.startswith("sentry") and not ((self.c.get("race_day") or {}).get("film") or {}).get("sentry_box", True):
                            hk = "hut"
                        if new_models and hk == "hut" and re.search(r"container|cabin", n_) and self.race_model("hut_from_notes"):
                            hk = "cabin_green" if "green" in n_ else "cabin_blue" if "blue" in n_ else "hut"
                        if hk.startswith("cabin_"):
                            sf.site_cabin(self.lay, x, y, z, t, f, self.P, look="metal_green" if hk == "cabin_green" else "sign_blue")
                        else:
                            sf.marshal_hut(self.lay, x, y, z, t, f, self.P, kind_of=hk, race=hk in ("hut", "caravan") or new_models)
                else:
                    look_ = sf.post_board_look(r["notes"]) if new_models and self.race_model("post_colour") else None
                    sf.marshal_post_board(self.lay, x, y, z, t, f, self.P, look=look_)
                if life_on:
                    self.marshal_spots.append((x, y, z, t, f))
                done.append((m_, col))
                self.log("marshal_" + r["value"], j, col, r["src"], r["notes"][:80])
                count("marshal_" + r["value"])
        builder = re.compile(r"build|house|roof|renovat|construction|site hoarding|chimney", re.I)
        for r in self.film.unique("furniture", ("tv_tower", "camera_platform", "scaffold", "tent", "portaloo")):
            if not sc.st[0] - 5 <= (r["a"] + r["b"]) / 2 <= sc.st[-1] + 5:
                continue
            if r["value"] == "scaffold" and builder.search(r["notes"]):
                count("builders_scaffold_skipped")
                continue
            # race_day.t117.scaffold_not (T-117): [station, side, metres] of scaffold rows the films show are something
            # already drawn (Bedstead 59,129 L: the green footbridge's ramp on the bank, 2023 onboard 1,218.6 s, Harrison
            # 1,007.9 s); enabled false = as lap 0.40.20
            t117_ = (self.c.get("race_day") or {}).get("t117") or {}
            if r["value"] == "scaffold" and t117_.get("enabled", False) and any(
                    sd_ in (r["side"], "B") and abs((r["a"] + r["b"]) / 2 - float(m_)) <= float(w_)
                    for m_, sd_, w_ in t117_.get("scaffold_not") or []):
                count("t117_scaffold_not")
                continue
            v = r["value"]
            if not life_on and not on({"scaffold": "scaffold_platforms", "tv_tower": "tv_towers",
                                       "camera_platform": "tv_towers"}.get(v, "life")):
                count("fixed_off_" + v)
                continue
            for col in ((0, 1) if r["side"] == "B" else (0,) if r["side"] == "L" else (1,)):
                got = self.film_spot(r, col, need={"tent": 3.2, "portaloo": 1.4}.get(v, 2.6), min_back=2.5 if v != "portaloo" else 2.0, bare_min=4.0,
                                     in_car_park=v == "portaloo" and "car park" in r["notes"].lower())
                if got is None:
                    count("no_room")
                    continue
                j, x, y, z, t, f = got
                n_ = r["notes"].lower()
                if v == "tent":
                    look = "sign_blue" if "blue" in n_ else "sign_red" if "red" in n_ else "metal_green" if "green" in n_ else "steel_white"
                    got3 = self.film_tent3d(r["notes"], x, y, z, t, f, look)
                    if got3 == "marquee":
                        pass                                    # life3d.marquees: the marquee at the film's length
                    elif got3 == "gazebo":
                        if re.search(r"row of|several|two|2 ", n_):
                            x2, y2 = x + t[0] * 3.1, y + t[1] * 3.1
                            if self.clear_of_buildings(x2, y2, 1.6):
                                sf.gazebo(self.lay, x2, y2, float(self.surface(x2, y2)[0]), t, f, self.P, look=look)
                    else:
                        sf.gazebo(self.lay, x, y, z, t, f, self.P, look=look)
                    if got3 is None and re.search(r"marquee|large|long|row of|several|two|2 ", n_):       # a marquee or a row: a second bay
                        x2, y2 = x + t[0] * 3.1, y + t[1] * 3.1
                        if self.clear_of_buildings(x2, y2, 1.6):
                            sf.gazebo(self.lay, x2, y2, float(self.surface(x2, y2)[0]), t, f, self.P, look=look)
                elif v == "portaloo":
                    n_p = int(np.clip(raceday.head_count(r["notes"], 1), 1, 6))
                    for k in range(n_p):
                        x2, y2 = x + t[0] * 1.25 * k, y + t[1] * 1.25 * k
                        sf.portaloo(self.lay, x2, y2, float(self.surface(x2, y2)[0]), t, f, self.P,
                                    look="metal_green" if "green" in n_ else "sign_blue")
                elif v == "scaffold" and new_models and self.race_model("scaffold_platform"):
                    # T-105: the platform as the films show it (no camera on it); its board from the notes or the post's
                    near_post = [p for p in self.film.unique("marshal", ("post",)) if p["side"] in ("B", "LR"[col])
                                 and abs((p["a"] + p["b"]) / 2 - (r["a"] + r["b"]) / 2) < 15.0]
                    words = r["notes"] + " " + " ".join(p["notes"] for p in near_post)
                    bl = sf.post_board_look(words)[0] if re.search(r"board|banner", words, re.I) else None
                    hm = re.search(r"about (\d(?:\.\d)?) ?m high", n_)
                    sf.scaffold_platform(self.lay, x, y, z, t, f, self.P, h=float(hm.group(1)) if hm else 2.0,
                                         board=None if bl == "frame_white" and not re.search(r"white", words, re.I) else bl)
                elif new_models:
                    sf.tv_tower(self.lay, x, y, z, t, f, self.P, h=6.0 if v == "tv_tower" else 3.2, kind="RaceDay")
                else:
                    sf.tv_tower(self.lay, x, y, z, t, f, self.P, h=6.0 if v == "tv_tower" else 3.2)
                self.log("film_" + v, j, col, r["src"], r["notes"][:80])
                count(v)

    def film_pieces(self):
        """race_day.pieces (T-105): single race-week pieces a frame shows at one place, drawn where the frame puts them
        (the four mouths: the blue padding at the Raven's corner, the black bales at the end of Ballacraine's yellow
        line). Each: kind (air_fence | bales | tyres), from_m and to_m (lap stations), side, beyond_m (metres past the
        road's edge), and mat / count / upright. Drawn on the junction's floor where it stands there (the film shows
        it there). SEEN: film and time in each entry's why; ESTIMATED: the exact ends and the offset."""
        sc = self.sc
        rd_ = self.c.get("race_day") or {}
        # slice3_pieces (T-105 slice 3): drawn as `pieces`, with race_day.slice3.pieces on (each marked t105_3)
        for e in list(rd_.get("pieces") or []) + list(rd_.get("slice3_pieces") or []):
            if not e.get("enabled", True) or (e.get("model") and not self.race_model(e["model"])):
                continue                                    # model: drawn with race_day.models.<model> on
            if e.get("t105_3") and not self.slice3("pieces"):
                continue                                    # slice 3's pieces: race_day.slice3.pieces
            a, b = float(e["from_m"]), float(e["to_m"])
            a_key = a                                   # the entry's own from_m: piece_moves and bale poses key on it
            if self.slice4("bungalow"):                 # T-105 slice 4: a piece placed again against the mapped buildings
                for pm_ in (self.c.get("race_day") or {}).get("slice4_piece_moves") or []:
                    if float(pm_["from_m"]) == a and pm_.get("side", "L") == e.get("side", "L"):
                        a, b = float(pm_.get("to_from_m", a)), float(pm_.get("to_to_m", b))
                        e = {**e, **{k_: pm_[k_] for k_ in ("count", "beyond_m") if k_ in pm_}}
                        self.film_stats["slice4_piece_moves"] = self.film_stats.get("slice4_piece_moves", 0) + 1
            ia, ib = self.idx(a), self.idx(b)
            if ia is None or ib is None:
                continue
            m_a = float(self.to_new(np.array([a]))[0]) if self.to_new is not None else a
            if abs(float(self.s_map[ia]) - m_a) > 5.0:
                continue                                    # outside this section
            col = 0 if e.get("side", "L") == "L" else 1
            ks = np.arange(min(ia, ib), max(ia, ib) + 1)
            beyond = float(e.get("beyond_m", 1.0))
            for mv_ in self.t103().get("piece_moves") or []:        # T-103: a piece where the films put it
                if float(mv_["from_m"]) == a_key and mv_.get("side", e.get("side", "L")) == e.get("side", "L"):
                    beyond = float(mv_["beyond_m"])
            zs_ = self.zs()
            pts = np.array([self.at(int(k), col, beyond)[:2] for k in ks])
            if e.get("across_m"):                       # standing across, facing the riders: from beyond_m out to across_m
                k_ = int(ks[0])
                pts = np.array([self.at(k_, col, o_)[:2] for o_ in np.linspace(beyond, float(e["across_m"]), 5)])
            if e["kind"] == "air_fence" and len(pts) >= 2:
                zz = zs_(pts[:, 0], pts[:, 1])
                sf.air_fence(self.lay, pts, zz, self.P, float(e.get("h_m", 1.2)), float(e.get("w_m", 0.7)),
                             str(e.get("mat", "air_fence_blue")), "RaceDay")
                sc.__dict__.setdefault("edge_log", []).append((pts, float(e.get("h_m", 1.2)), float(e.get("w_m", 0.7)),
                                                               str(e.get("mat", "air_fence_blue")), "RaceDay", beyond))
                lt_ = e.get("lettering") or {}
                if lt_ and e.get("across_m") and self.race_model("lettering"):
                    self._piece_lettering(pts, int(ks[0]), col, float(e.get("h_m", 1.2)), float(e.get("w_m", 0.7)), lt_)
            elif e["kind"] == "sentry_box":                 # slice 3: a sentry box a frame shows (open front to the road)
                j = int(ks[len(ks) // 2])
                x, y, z, t, f = self.at(j, col, beyond)
                sf.sentry_box(self.lay, x, y, z, t, f, self.P, wall=str(e.get("wall", "timber_dark")))
            elif e["kind"] in ("bales", "tyres"):
                n_ = int(e.get("count", 3))
                j = int(ks[len(ks) // 2])
                x, y, z, t, f = self.at(j, col, beyond)
                poses = None                            # T-105 slice 4: each bale's pose as the frame shows it
                if e["kind"] == "bales" and self.slice4("bales"):
                    for bp_ in (self.c.get("race_day") or {}).get("slice4_bale_poses") or []:
                        if float(bp_["from_m"]) == a_key and bp_.get("side", "L") == e.get("side", "L"):
                            poses = list(bp_["poses"])
                for k in range(n_):
                    o_ = (1.3 if e["kind"] == "bales" else 0.64) * (k - (n_ - 1) / 2)
                    if poses:
                        o_ = 1.45 * (k - (n_ - 1) / 2)  # a hand's gap between bales, so two never read as one drum
                    x2, y2 = x + t[0] * o_, y + t[1] * o_
                    z2 = float(zs_(x2, y2)[0])
                    if e["kind"] == "bales":
                        pz = poses[k % len(poses)] if poses else None
                        t2 = np.array([-t[1], t[0]]) if pz == "across" else t
                        sf.round_bale(self.lay, x2, y2, z2, t2, self.P, look=str(e.get("mat", "bale_black_wrap")),
                                      upright=(pz == "up") if pz else bool(e.get("upright", False)))
                    else:
                        sf.tyre_stack_real(self.lay, x2, y2, z2, self.P, n=int(e.get("tyres", 5)), seed=k)
            else:
                continue
            self.log("piece_" + e["kind"], int(ks[len(ks) // 2]), col, "seen (config pieces): " + str(e.get("why", ""))[:60])
            self.film_stats["pieces_" + e["kind"]] = self.film_stats.get("pieces_" + e["kind"], 0) + 1

    # ------------------------------------------------------------------ T-105 slice 4
    KEEPOUT_MATS = re.compile(r"^(air_fence|af_|bale_|ad_|banner|water|block_|barrier_red_white)")

    def keepout(self):
        """race_day.slice4.barrier_keepout (T-105 slice 4): the plan footprints of every race barrier drawn so far (air
        fences, bales, water blocks, printed boards: the up-facing faces of the RaceDay objects in those looks), handed
        to the shrubs drawn after them (corner_planting.KEEP_OUT: the junction layouts' island planting; the woodland's
        understorey and edge scrub here), which stand gap_m clear of them, smaller, or not at all. The lap 0.40.14
        check found foliage inside race barriers' footprints at 57 places (50 m bins) in 9 of its 13 parts (up to 1.0 m
        inside, read through the fence as holes: Governor's, the Nook island, 59,796-59,824 L). Hedges drawn before the
        dressing are not cleared here: survey runs stand hedge_bulge_m further out from a hedge instead (survey_barriers).
        false = as lap 0.40.15 (KEEP_OUT None)."""
        import corner_planting as cp_
        cp_.KEEP_OUT[0] = None
        if not self.slice4("barrier_keepout"):
            return
        ko = (self.c.get("race_day") or {}).get("slice4_keepout") or {}
        tris = []
        for (obj, mat), m in self.lay.parts.items():
            if not obj.startswith("RaceDay") or not self.KEEPOUT_MATS.match(mat.split("#")[0]) or not m.f:
                continue
            V = np.asarray(m.v, float)
            for f in m.f:
                q = V[f]
                for k in range(1, len(f) - 1):
                    a, b, c = q[0], q[k], q[k + 1]
                    n_ = np.cross(b - a, c - a)
                    l_ = float(np.linalg.norm(n_))
                    if l_ > 1e-9 and abs(n_[2]) / l_ >= 0.6:
                        tris.append((a[:2], b[:2], c[:2]))
        T = np.asarray(tris, float).reshape(-1, 3, 2)
        grid = {}
        for i, t in enumerate(T):
            lo, hi = np.floor(t.min(axis=0)), np.floor(t.max(axis=0))
            for gx in range(int(lo[0]), int(hi[0]) + 1):
                for gy in range(int(lo[1]), int(hi[1]) + 1):
                    grid.setdefault((gx, gy), []).append(i)
        cp_.KEEP_OUT[0] = (T, grid, float(ko.get("gap_m", 0.1)), float(ko.get("min_share", 0.35)))
        self.film_stats["keepout_faces"] = int(len(T))

    def keepout_clear(self, x, y, z, r):
        """True where a shrub of radius r at grid (x, y) stands clear of every race barrier (or the keep-out is off)."""
        import corner_planting as cp_
        if not cp_.KEEP_OUT[0]:
            return True
        c0 = self.P(x, y, z)
        room = cp_.keepout_room(float(c0[0]), float(c0[1]), r + 1.0)
        ok = room is None or room >= r + float(cp_.KEEP_OUT[0][2])
        if not ok:
            self.film_stats["keepout_woodland"] = self.film_stats.get("keepout_woodland", 0) + 1
        return ok

    def slice4(self, name):
        """config/dressing.yaml race_day.slice4.<name> (T-105 slice 4): false or missing = as lap 0.40.15."""
        return bool(((self.c.get("race_day") or {}).get("slice4") or {}).get(name, False))

    def slice5(self, name):
        """config/dressing.yaml race_day.slice5.<name> (T-105 slice 5): false or missing = as lap 0.40.15."""
        return bool(((self.c.get("race_day") or {}).get("slice5") or {}).get(name, False))

    def _slice5_path(self):
        cfg = (self.c.get("race_day") or {}).get("slice5_huts") or {}
        rel = str(cfg.get("file", "data/marshal_huts.csv"))
        for base in (Path(getattr(self.sc, "root", "")), Path(__file__).resolve().parents[1]):
            if (base / rel).exists():
                return base / rel
        return None

    def _slice5_replaced(self):
        """[(station, side)] of the race survey's hut rows a data/marshal_huts.csv row replaces (replaces_survey_m: the
        survey row stood about 60 m from where the films put the store), with race_day.slice5.marshal_huts on."""
        p = self._slice5_path() if self.slice5("marshal_huts") else None
        if p is None:
            return []
        return [(float(r["replaces_survey_m"]), r["side"]) for r in csv.DictReader(p.open(encoding="utf-8"))
                if (r.get("replaces_survey_m") or "").strip()]

    def slice5_huts(self):
        """race_day.slice5.marshal_huts (T-105 slice 5, 19 Dec 2026): the marshals' huts and stores at the named corners
        that two films show (or one very clearly), from data/marshal_huts.csv (race_day.slice5_huts.file): station, side,
        beyond_m (centre, metres past the road edge), kind (timber_hut | steel_store) and its size, roof and face. SEEN:
        film and time in each row; ESTIMATED: the sizes, set-back and +-10 m along the road. Not drawn where a hut is
        already drawn on that side within the row's dedupe_m (the film rows' huts, sentry boxes, landmark huts, the
        roadside log). The footprint is kept off side roads and mapped buildings (slid up to 6 m along the road and 3 m
        out); the walls go 0.3 m into the ground below the lowest corner, so no foot floats on a slope. RaceDay (solid)."""
        import csv as _csv
        path = self._slice5_path()
        if path is None:
            return
        # race_day.t117.extra_huts (T-117): a second file of rows in the same columns (Glen Tramman's green store), read
        # after the first while race_day.t117.enabled is on; false = as lap 0.40.20
        t117_ = (self.c.get("race_day") or {}).get("t117") or {}
        extra_ = None
        if t117_.get("enabled", False) and t117_.get("extra_huts"):
            for base in (Path(getattr(self.sc, "root", "")), Path(__file__).resolve().parents[1]):
                if (base / str(t117_["extra_huts"])).exists():
                    extra_ = base / str(t117_["extra_huts"])
                    break
        fs = self.film_stats

        def count(k):
            fs[k] = fs.get(k, 0) + 1
        drawn = [(float(s_), 0 if sd == "L" else 1) for k_, s_, sd, *_ in self.items
                 if re.search(r"hut|sentry|cabin|shelter", k_)]
        drawn += list(self._landmark_huts())
        drawn += [(m_, c2) for k2, m_, c2 in getattr(self.sc, "_log_points", []) if k2 == "marshal_hut"]
        zs_ = self.zs()
        side_road = getattr(self.sc, "on_side_road", None)
        rows_ = list(_csv.DictReader(path.open(encoding="utf-8")))
        if extra_ is not None:
            rows_ += list(_csv.DictReader(extra_.open(encoding="utf-8")))
        for r in rows_:
            m_ = float(r["station_m"])
            j = self.idx(m_)
            if j is None:
                continue
            m_new = float(self.to_new(np.array([m_]))[0]) if self.to_new is not None else m_
            if abs(float(self.s_map[j]) - m_new) > 5.0:
                continue                                    # outside this section
            col = 0 if r["side"] == "L" else 1
            if any(c2 == col and abs(s2 - m_) < float(r.get("dedupe_m") or 30) for s2, c2 in drawn):
                count("slice5_hut_already_drawn")
                continue
            w, d, h = float(r["w_m"]), float(r["d_m"]), float(r["h_m"])
            beyond0 = float(r["beyond_m"])
            got = None
            for db in (0.0, 1.0, 2.0, 3.0):
                for dj in (0, 2, -2, 4, -4, 6, -6):
                    jj = int(np.clip(j + int(round(dj / max(self.step, 0.5))), 0, len(self.sc.st) - 1))
                    x, y, _, t, f = self.at(jj, col, beyond0 + db)
                    cs = np.array([[x, y] + t * su * w / 2 + f * sf_ * d / 2 for su in (-1, 1) for sf_ in (-1, 1)] + [[x, y]])
                    if side_road is not None and bool(np.any(side_road(cs[:, 0], cs[:, 1]))):
                        continue
                    if self.btree is not None and len(self.btree.query(Point(x, y).buffer(max(w, d) / 2 + 0.3), predicate="intersects")):
                        continue
                    got = (jj, x, y, t, f, cs)
                    break
                if got:
                    break
            if got is None:
                count("slice5_hut_no_room")
                continue
            jj, x, y, t, f, cs = got
            z = float(np.min(zs_(cs[:, 0], cs[:, 1])))
            if r["kind"] == "steel_store":
                sf.steel_store(self.lay, x, y, z, t, f, self.P, w=w, d=d, h=h, units=int(r.get("units") or 1),
                               look=r.get("look") or "metal_green", vent=r.get("vent") == "1",
                               door_to_road=r.get("door_to_road") == "1")
            elif r["kind"] == "timber_hut":
                sf.timber_hut(self.lay, x, y, z, t, f, self.P, w=w, d=d, h=h, roof=r.get("roof") or "mono",
                              hatch=r.get("hatch") == "1", wall=r.get("look") or "timber_dark",
                              roof_look="slate_grey" if r.get("roof") == "gable" else "felt_dark")
            else:
                count("slice5_hut_unknown_kind")
                continue
            drawn.append((m_, col))
            self.log("slice5_marshal_hut", jj, col, "seen (data/marshal_huts.csv): " + r["seen"][:60], r["kind"])
            count("slice5_" + r["kind"])

    def slice3(self, name):
        """config/dressing.yaml race_day.slice3.<name> (T-105 slice 3): false or missing = as lap 0.40.12."""
        return bool(((self.c.get("race_day") or {}).get("slice3") or {}).get(name, False))

    def _object_pad_rows(self):
        """race_day.object_pads (T-105 slice 3, switch race_day.slice3.object_pads): padding the race-dressing audit saw
        round a lamp column, signal post, sign leg or telegraph pole (data/race_dressing_audit.csv padding_at_object
        rows, checked frame by frame) that no survey row has, given as rows of the race-day survey's form so
        film_padding draws each as it draws a surveyed pad (round the lamp drawn there, or the post the notes name, in
        the colour they give; logos not drawn). [] when off."""
        if not self.slice3("object_pads"):
            return []
        out = []
        for e in (self.c.get("race_day") or {}).get("object_pads") or []:
            if not e.get("enabled", True):
                continue
            m = float(e["at_m"])
            out.append({"a": m, "b": m, "side": e["side"], "notes": str(e["notes"]), "setback": str(e.get("setback", "1")),
                        "height": e.get("height", "high"), "value": "padding", "kind": "barrier", "film": "audit",
                        "src": f"seen (audit: {e.get('film', '')})"})
        self.film_stats["object_pads_rows"] = len(out)
        return out

    def audit_mouth_closures(self):
        """race_day.slice3.mouth_closures (T-105 slice 3): crowd barriers across the side-road mouths the race-dressing
        audit found closed in the 2023 onboard and nothing draws (data/race_dressing_audit.csv mouth_closure rows of med
        or high confidence, covered = no, each keyed by an entry of race_day.mouth_closures.rows after a check against
        its frame; `skip` entries are left out with the reason). The barrier stands across the mouth of the road that
        leaves the course nearest the row's station on that side (within `reach_m`: the audit's stations are +-20 m),
        `setback_m` into it from the course's edge, a panel line from one side of the mouth to the other. Never on the
        course: the mouth's floor is the side road's. SEEN: the mouth closed and the colour (film and time per row);
        ESTIMATED: the set-back and the ends."""
        sc, fs = self.sc, self.film_stats
        mc = (self.c.get("race_day") or {}).get("mouth_closures") or {}
        path = getattr(sc, "work", sc.root) / "data/race_dressing_audit.csv"
        if not path.exists():
            return
        keyed = {(int(e["from_m"]), e["side"]): e for e in mc.get("rows") or []}
        reach = float(mc.get("reach_m", 25.0))

        def count(k):
            fs[k] = fs.get(k, 0) + 1

        for r in csv.DictReader(path.open(encoding="utf-8")):
            if r.get("kind") != "mouth_closure" or r.get("confidence") not in ("med", "high") or r.get("covered") != "no" \
                    or str(r.get("v0404", "")).startswith("drawn"):
                continue
            e = keyed.get((int(float(r["station_from_m"])), r["side"]))
            if e is None or e.get("skip"):
                count("mouth_closures_skipped")
                continue
            a, b = float(r["station_from_m"]), float(r["station_to_m"])
            m_ = (a + b) / 2 + float(e.get("shift_m", 0.0))
            i0 = self.idx(m_)
            if i0 is None:
                continue
            m_new = float(self.to_new(np.array([m_]))[0]) if self.to_new is not None else m_
            if abs(float(self.s_map[i0]) - m_new) > 5.0:
                continue                                    # outside this section
            col = "LR".index(r["side"])
            k_ = int(round(reach / self.step))
            near_ = np.zeros(self.n, bool)
            near_[max(0, i0 - k_):min(self.n, i0 + k_ + 1)] = True
            runs = [q for q in _runs(self.junc[:, col]) if near_[q].any()]
            if not runs:
                count("mouth_closures_no_mouth")
                continue
            best = min(runs, key=lambda q: int(np.min(np.abs(q - i0))))
            if len(best) * self.step < 3.0:
                count("mouth_closures_no_mouth")
                continue
            back = float(e.get("setback_m", mc.get("setback_m", 2.0)))
            k = best[::max(1, int(round(1.0 / self.step)))]
            if k[-1] != best[-1]:
                k = np.r_[k, best[-1]]
            d = np.array([self.at(int(j), col, back)[:2] for j in k])
            mat = "barrier_grey" if re.search(r"grey|mesh|steel", (r.get("colour") or "") + " " + (r.get("what") or ""), re.I) \
                else "barrier_yellow"
            sc._panels(self.lay, d, mat, self.surface, self.P)
            src = f"audit: {r.get('seen') or (r.get('film', '') + ' ' + r.get('t_s', '') + ' s')}"
            self.log("audit_mouth_closure", int(best[len(best) // 2]), col, src, f"{mat} across the mouth, {len(best) * self.step:.0f} m")
            count("mouth_closures")

    def slice4_mouth_closures(self):
        """race_day.slice4.mouth_closures (T-105 slice 4): crowd barriers across a side-road mouth a film shows closed
        where no audit row has one (race_day.slice4_mouth_closures: at_m, side, setback_m, mat, why). As
        audit_mouth_closures: a panel line across the mouth of the road that leaves the course nearest at_m on that
        side (within reach_m), setback_m into it from the course's edge, on the side road's floor. SEEN: the closure
        (film and time in each why); ESTIMATED: the set-back and the ends."""
        sc, fs = self.sc, self.film_stats
        reach = float(((self.c.get("race_day") or {}).get("mouth_closures") or {}).get("reach_m", 25.0))
        rd_ = self.c.get("race_day") or {}
        # T-137 (20 Dec): race_day.t137.mouth_closures join these while race_day.t137.enabled (Barregarrow's yellow
        # barriers, 2023 onboard 421.0-421.6 s); false = as lap 0.40.22
        t137_ = rd_.get("t137") or {}
        for e in list(rd_.get("slice4_mouth_closures") or []) + \
                (list(t137_.get("mouth_closures") or []) if t137_.get("enabled", False) else []):
            if not e.get("enabled", True):
                continue
            m_ = float(e["at_m"])
            i0 = self.idx(m_)
            if i0 is None:
                continue
            m_new = float(self.to_new(np.array([m_]))[0]) if self.to_new is not None else m_
            if abs(float(self.s_map[i0]) - m_new) > 5.0:
                continue                                    # outside this section
            col = "LR".index(e["side"])
            k_ = int(round(min(reach, float(e.get("reach_m", reach))) / self.step))
            near_ = np.zeros(self.n, bool)
            near_[max(0, i0 - k_):min(self.n, i0 + k_ + 1)] = True
            runs = [q for q in _runs(self.junc[:, col]) if near_[q].any()]
            if not runs:
                fs["slice4_mouth_closures_no_mouth"] = fs.get("slice4_mouth_closures_no_mouth", 0) + 1
                continue
            best = min(runs, key=lambda q: int(np.min(np.abs(q - i0))))
            if len(best) * self.step < 3.0:
                fs["slice4_mouth_closures_no_mouth"] = fs.get("slice4_mouth_closures_no_mouth", 0) + 1
                continue
            k = best[::max(1, int(round(1.0 / self.step)))]
            if k[-1] != best[-1]:
                k = np.r_[k, best[-1]]
            d = np.array([self.at(int(j), col, float(e.get("setback_m", 2.0)))[:2] for j in k])
            mat = str(e.get("mat", "barrier_yellow"))
            sc._panels(self.lay, d, mat, self.surface, self.P)
            self.log("slice4_mouth_closure", int(best[len(best) // 2]), col, "seen (config slice4): " + str(e.get("why", ""))[:60],
                     f"{mat} across the mouth, {len(best) * self.step:.0f} m")
            fs["slice4_mouth_closures"] = fs.get("slice4_mouth_closures", 0) + 1

    def scaffold_stands(self):
        """race_day.stands (T-105 slice 3, switch race_day.slice3.stands): the race-week scaffold spectator stands the
        films show, unpeopled (street_furniture.scaffold_stand). Each entry: from_m / to_m (lap stations), side,
        beyond_m (its front line past the road's edge; always behind any wall, hedge or bank drawn there), rows, rise_m,
        tread_m, banner (a look) and why (SEEN film and time). Slid up to 10 m along the road, and back, until its
        footprint is clear of buildings and side roads, else not drawn. SEEN: the stand, side and stretch; ESTIMATED: the
        ends (+-10 m), the set-back and every size."""
        sc, fs = self.sc, self.film_stats
        for e in (self.c.get("race_day") or {}).get("stands") or []:
            if not e.get("enabled", True):
                continue
            a, b = float(e["from_m"]), float(e["to_m"])
            m_ = (a + b) / 2
            i0 = self.idx(m_)
            if i0 is None:
                continue
            m_new = float(self.to_new(np.array([m_]))[0]) if self.to_new is not None else m_
            if abs(float(self.s_map[i0]) - m_new) > 5.0:
                continue                                    # outside this section
            col = "LR".index(e["side"])
            L = float(b - a)
            # a road mouth inside the stretch: the stand takes the longest part clear of it (2 m each side), if 10 m
            # or more (Old Braddan's churchyard gate, Kirk Michael's farm lane); the film's stands stop at them
            ia, ib = self.idx(a), self.idx(b)
            if ia is not None and ib is not None and ib > ia:
                g_ = int(round(2.0 / self.step))
                jm = self.junc[:, col].copy()
                for q in _runs(jm):
                    jm[max(0, q[0] - g_):min(self.n, q[-1] + g_ + 1)] = True
                free = [q for q in _runs(~jm[ia:ib + 1]) if len(q)]
                if len(free) and sum(len(q) for q in free) < ib - ia + 1:
                    best = max(free, key=len)
                    if len(best) * self.step < 10.0:
                        fs["stands_no_room"] = fs.get("stands_no_room", 0) + 1
                        continue
                    i0 = ia + int(best[len(best) // 2])
                    L = float(len(best) * self.step)
                    fs["stands_shortened"] = fs.get("stands_shortened", 0) + 1
            rows, rise, tread = int(e.get("rows", 5)), float(e.get("rise_m", 0.45)), float(e.get("tread_m", 0.8))
            D = rows * tread
            got = None
            L0 = L
            # whole length slid up to 10 m; then 60 % of it at either end of the stretch (a drive across the middle)
            for Lx, dm in [(L0, d_) for d_ in (0.0, 5.0, -5.0, 10.0, -10.0)] + [(0.6 * L0, d_) for d_ in (-0.2 * L0, 0.2 * L0)]:
                L = Lx
                j = int(np.clip(i0 + round(dm / self.step), 0, self.n - 1))
                if sc.pit_rows[j]:
                    continue
                back = float(e.get("beyond_m", 4.0))
                for g in self.edges_at(j, col, hard=True):
                    if g[0] - 0.5 < back + D and g[1] > back - 0.5:      # in or against an edge: behind it
                        back = max(back, g[1] + 0.6)
                for extra in (0.0, 2.0, 4.0):
                    x, y, z, t, f = self.at(j, col, back + extra)
                    c = np.array([x, y])
                    # every 2 m along and four lines deep (a drive or side road between sparse feet put two stands on
                    # its tarmac in the first section builds: Braddan 2,768 L, Kirk Michael 24,239 L), and no road mouth
                    # along the stand's stretch of the edge
                    foot = [c + t * u * L / 2 - f * v * D for u in np.linspace(-1.0, 1.0, max(3, int(L / 2.0) + 1))
                            for v in (0.0, 0.33, 0.67, 1.0)]
                    k_ = int(round((L / 2 + 2.0) / self.step))
                    mouth_ = bool(self.junc[max(0, j - k_):min(self.n, j + k_ + 1), col].any())
                    if not mouth_ and all(self.clear_of_buildings(q[0], q[1], 0.6) for q in foot):
                        got = (j, x, y, z, t, f)
                        break
                if got:
                    break
            if got is None:
                fs["stands_no_room"] = fs.get("stands_no_room", 0) + 1
                continue
            j, x, y, z, t, f = got
            sf.scaffold_stand(self.lay, x, y, z, t, f, self.P, length=L, rows=rows, rise=rise, tread=tread,
                              banner=e.get("banner"), z_ground=lambda u, v: float(self.surface(u, v)[0]))
            self.log("race_stand", j, col, "seen (config stands): " + str(e.get("why", ""))[:60], f"{L:.0f} m, {rows} rows")
            fs["stands"] = fs.get("stands", 0) + 1

    def _mountain2025_rows(self, a_c):
        """race_day.audit.mountain2025 (T-105 slice 2): the race-week rows of the TT-fortnight 2025 Mountain drive
        (data/race_dressing_mountain2025.csv, Ramsey Hairpin to the Creg; docs/film-mountain2025-hickman2023.md) as audit
        rows: a second witness on the Mountain. A row of high confidence, or of medium confidence that confirms a 2023
        audit row (its audit_2023 column), is drawn as the 2023 rows are (huts and containers, bale groups, scaffold,
        flag panels), unless one of its kind is already drawn within reach. [] when off or the file is missing."""
        m_ = a_c.get("mountain2025") or {}
        if not m_.get("enabled", False):
            return []
        p_ = getattr(self.sc, "work", self.sc.root) / str(m_.get("file", "data/race_dressing_mountain2025.csv"))
        if not p_.exists():
            return []
        out = []
        for r in csv.DictReader(p_.open(encoding="utf-8")):
            if r.get("category") != "race":
                continue
            conf = r.get("confidence", "")
            if not (conf == "high" or (conf == "med" and str(r.get("audit_2023") or "").strip())):
                continue
            k_ = {"container": "marshal_hut"}.get(r.get("kind", ""), r.get("kind", ""))
            what = (r.get("what") or "") + (" container cabin" if r.get("kind") == "container" else "")
            out.append({**r, "_m25": True, "kind": k_, "what": what, "covered": "no", "v0404": "", "confidence": "high" if conf == "high" else "med",
                        "seen": r.get("seen") or f"SEEN {r.get('film', 'video_mountain2025')} {r.get('t_s', '')} s"})
        self.film_stats["audit_mountain2025_rows"] = len(out)
        return out

    def _piece_lettering(self, pts, i, col, h, w, lt):
        """race_day.models.lettering (T-105): real branding on a race piece as our own block letters (landmark_models
        letters, no image), on the face toward the oncoming riders, in rows (`rows`: the text of each tier, top first),
        `h_m` high, `ink` (an atlas look). Chris has permission for the course's real branding (13 Dec 2026)."""
        import landmark_models as lm_
        _, _, _, t, _ = self.at(i, col, 0.0)
        out = -np.asarray(t, float) / max(np.linalg.norm(t), 1e-9)          # facing the riders as they come
        along = np.array([-out[1], out[0]])                                 # left to right for a viewer facing it
        mid = np.asarray(pts, float).mean(axis=0) + out * (w / 2)
        z0 = float(self.surface(np.array([mid[0]]), np.array([mid[1]]))[0])
        hh = float(lt.get("h_m", 0.3))
        rows = list(lt.get("rows") or [lt.get("text", "")])
        for r_, (txt, zf) in enumerate(zip(rows, lt.get("z_m") or [0.62, 0.22])):
            # the cushion's face draws in toward its top: the upper tier sits a little further in
            off = 0.035 if zf < 0.4 else 0.015
            lm_.letters(self.lay, mid, mid, along, out, z0 + float(zf), hh, txt, str(lt.get("ink", "score_white")), self.P,
                        kind="RaceDay", off=off)
        self.film_stats["piece_lettering"] = self.film_stats.get("piece_lettering", 0) + len(rows)

    def audit_pieces(self):
        """race_day.audit (T-105): the fixed, unpeopled pieces the race-dressing audit found in the 2023 and 2025
        onboards that no survey row or landmark draws (data/race_dressing_audit.csv, docs/race-dressing-audit.md: rows of
        med or high confidence with covered = no, and not marked drawn by a landmark): bale groups, scaffold marshal
        platforms and towers, the camera platform, sentry boxes and cabins, post boards and electronic flag panels.
        Each at its row's station and side (lap stations, through the alignment; about 20 m error), its set-back and
        count; behind any wall or hedge drawn nearer the road for huts and platforms, in front for bales. Not drawn
        within reach of the same kind already drawn on that side. SEEN: film and time on every row (the log notes);
        ESTIMATED: the exact spot and the models' sizes."""
        sc, fs = self.sc, self.film_stats
        a_c = (self.c.get("race_day") or {}).get("audit") or {}
        path = getattr(sc, "work", sc.root) / str(a_c.get("file", "data/race_dressing_audit.csv"))
        if not path.exists():
            return
        on = {k: bool(a_c.get(k, False)) for k in ("bale_groups", "scaffold", "huts", "post_boards", "flag_panels")}
        kind_of = {"bale_group": "bale_groups", "scaffold_platform": "scaffold", "scaffold_tower": "scaffold",
                   "camera_platform": "scaffold", "marshal_hut": "huts", "marshal_post_board": "post_boards",
                   "flag_panel": "flag_panels"}
        drawn = {}
        for k2, s2, sd2, *_ in self.items:
            drawn.setdefault(k2, []).append((float(s2), sd2))
        lm_huts = self._landmark_huts()
        ds = self.data_station()

        def near(kinds, s_, sd, reach):
            return any(sd2 == sd and abs(s2 - s_) < reach for k2 in kinds for s2, sd2 in drawn.get(k2, []))

        def count(k):
            fs[k] = fs.get(k, 0) + 1

        for r in list(csv.DictReader(path.open(encoding="utf-8"))) + self._mountain2025_rows(a_c):
            k_ = kind_of.get(r.get("kind", ""))
            if k_ is None or r.get("confidence") not in ("med", "high") or r.get("covered") != "no" or not on[k_]:
                continue
            if str(r.get("v0404", "")).startswith("drawn"):
                continue
            what = (r.get("what") or "") + " " + (r.get("notes") or "")
            try:
                a, b = float(r["station_from_m"]), float(r["station_to_m"])
                back = float(r.get("setback_m") or 1.0)
                n_ = int(round(float(r.get("count") or 1)))
                hgt = float(r.get("height_m") or 0) or None
                ln_ = float(r.get("length_m") or 0) or None
            except ValueError:
                continue
            m_ = (a + b) / 2
            i0 = self.idx(m_)
            if i0 is None:
                continue
            m_new = float(self.to_new(np.array([m_]))[0]) if self.to_new is not None else m_
            if abs(float(self.s_map[i0]) - m_new) > 5.0:
                continue                                    # outside this section
            if r["kind"] == "marshal_post_board" and not re.search(r"\bboard\b", r.get("what") or "", re.I):
                count("audit_post_not_a_board")             # crates, flag boxes and kit: not modelled
                continue
            if r["kind"] == "marshal_post_board" and re.search(r"campaign|a-frame|chevron|marker board", what, re.I):
                count("audit_post_other_board")             # campaign, chevron and TT marker boards: not a post board
                continue
            if any(float(q["from_m"]) <= m_ <= float(q["to_m"]) and q.get("side", r["side"]) == r["side"]
                   and (not q.get("kinds") or r["kind"] in q["kinds"]) for q in a_c.get("skip") or []):
                count("audit_skipped_by_config")
                continue
            src = f"audit: {r.get('seen') or (r.get('film', '') + ' ' + r.get('t_s', '') + ' s')}"
            # a 2025 Mountain-drive row: one of its kind within its own station error as well is the same piece
            xr_ = float(r.get("station_err_m") or 0) if r.get("_m25") else 0.0
            for sd in (("L", "R") if r["side"] == "B" else (r["side"],) if r["side"] in ("L", "R") else ()):
                col = "LR".index(sd)
                s_d = float(ds[i0])
                if r["kind"] == "bale_group":
                    if near(("round_bale", "race_straw_bales", "race_barrier_bales", "race_white_bags", "audit_bale_group", "piece_bales"), s_d, sd, 10.0 + xr_):
                        count("audit_bales_already_drawn")
                        continue
                elif r["kind"] == "marshal_hut":
                    if near(("marshal_hut", "audit_marshal_hut"), s_d, sd, 30.0 + xr_) or any(
                            c2 == col and abs(float(sc.st[i0]) - s2) < 30.0 + xr_ for s2, c2 in lm_huts):
                        count("audit_hut_already_drawn")
                        continue
                elif near(("film_scaffold", "film_tv_tower", "film_camera_platform", "audit_" + r["kind"]), s_d, sd, 15.0 + xr_):
                    count("audit_scaffold_already_drawn")
                    continue
                st_a = float(sc.st[i0]) - (b - a) / 2
                row = {"a": st_a, "b": st_a + (b - a), "setback": "0"}
                big = r["kind"] != "bale_group" and r["kind"] != "marshal_post_board"
                # race_day.t137.audit_scaffold (T-137, 20 Dec): a scaffold row drawn at the size, set-back and board the
                # film shows (Halfway House 8,150 L, 2023 onboard 172.6-173.7 s); enabled false = as lap 0.40.22
                t137_ = (self.c.get("race_day") or {}).get("t137") or {}
                fix_ = next((q for q in t137_.get("audit_scaffold") or [] if t137_.get("enabled", False)
                             and q.get("enabled", True) and big and q["side"] == sd
                             and abs(float(q["at_m"]) - m_) <= float(q.get("within_m", 15))), None)
                back_s = float(fix_["setback_m"]) if fix_ is not None and "setback_m" in fix_ else back
                got = self.film_spot(row, col, need=2.4 if big else 1.3, min_back=max(back_s, 0.4),
                                     gap=0.6 if big else 0.1, bare_min=3.0 if big else None)
                if got is None:
                    count("audit_no_room")
                    continue
                j, x, y, z, t, f = got
                if r["kind"] == "bale_group":
                    up = bool(re.search(r"on end|standing|upright|stood", what, re.I))
                    n_ = int(np.clip(n_, 1, 6))
                    white = bool(re.search(r"\bwhite\b", r.get("colour") or "", re.I)) and "black" not in (r.get("colour") or "").lower()
                    gap_ = 1.3 if not up else 1.3
                    for k in range(n_):
                        o_ = gap_ * (k - (n_ - 1) / 2)
                        x2, y2 = x + t[0] * o_, y + t[1] * o_
                        sf.round_bale(self.lay, x2, y2, float(self.surface(x2, y2)[0]), t, self.P,
                                      look="bale_white" if white else "bale_black_wrap", upright=up)
                elif r["kind"] in ("scaffold_platform", "scaffold_tower", "camera_platform"):
                    w_ = float(np.clip(ln_ or 3.0, 2.5, 8.0))
                    deck = float(np.clip((hgt or 2.5) - 1.0, 1.2, 4.0))
                    bl = None
                    if re.search(r"board|banner|sheet|branded", what, re.I):
                        bl = "sign_red" if re.search(r"\bred\b", what, re.I) else "sign_blue" if re.search(r"blue", what, re.I) \
                            else "trim_black" if re.search(r"black|monster", what, re.I) else "steel_white" if "white" in what.lower() else "sign_red"
                    if fix_ is not None:                    # T-137: the size and board the film shows
                        w_ = float(fix_.get("w_m", w_))
                        deck = float(fix_.get("h_m", deck))
                        bl = fix_.get("board", bl)
                        count("t137_audit_scaffold")
                    sf.scaffold_platform(self.lay, x, y, z, t, f, self.P, h=deck, w=w_, d=2.0 if w_ < 5 else 3.0, board=bl)
                elif r["kind"] == "marshal_hut":
                    nn = what.lower()
                    if re.search(r"cabin|container", nn):
                        sf.site_cabin(self.lay, x, y, z, t, f, self.P, look="metal_green" if "green" in nn else "sign_blue" if "blue" in nn else "steel_white")
                    else:
                        sf.sentry_box(self.lay, x, y, z, t, f, self.P, wall="steel_white" if re.search(r"white|pale|grey", nn) and "dark" not in nn else "timber_dark")
                elif r["kind"] == "marshal_post_board":
                    sf.marshal_post_board(self.lay, x, y, z, t, f, self.P, look=sf.post_board_look(what))
                elif r["kind"] == "flag_panel":
                    sf.flag_panel(self.lay, x, y, z, t, f, self.P)
                self.log("audit_" + r["kind"], j, col, src, (r.get("what") or "")[:80])
                drawn.setdefault("audit_" + r["kind"], []).append((float(ds[j]), sd))
                count("audit_" + r["kind"])

    # ------------------------------------------------------------------ padding and screens (films)
    @staticmethod
    def pad_look(notes):
        """The colour of a pole pad from the surveyor's notes: banded red-and-white, or one plain colour. Logos the
        films show on pads (Motul, a green logo) are not drawn: plain colour only."""
        n = notes.lower()
        if re.search(r"red[ /-]*(and|&)?[ /-]*white|white[ /-]*(and|&)?[ /-]*red|stripe", n):
            return "banded"
        if "black" in n:
            return "trim_black"
        if "blue" in n:
            return "sign_blue"
        if re.search(r"red|orange", n):
            return "sign_red"
        if "white" in n:
            return "steel_white"
        return None

    def film_pad_look(self, i, col):
        """Colour of the nearest padding the films saw within 25 m of station i on that side (None: no film row)."""
        if not self.film_on:
            return None
        s_ = float(self.sc.st[i])
        rows = self.film.near("barrier", ("padding",), "LR"[col], s_, s_, 25.0)
        if not rows:
            return None
        r = min(rows, key=lambda r_: abs((r_["a"] + r_["b"]) / 2 - s_))
        return self.pad_look(r["notes"])

    def film_padding(self):
        """Padding on poles, posts and wall ends where the films show it (data/raceday_survey.csv, barrier rows of
        value `padding`, med or high confidence; a sighting in the other film within 12 m is the same pad). Before
        12 Dec a pad was drawn only where a rule-placed pole or lamp happened to stand within 25 m of a padding row
        (43 pads for 108 rows). Now each surveyed pad stands at its station and side, in the colour the notes give,
        round what the notes say it wraps: a lamp column, a telegraph pole, a sign or signal post, or nothing (a
        pad on a wall end or post). A pad already drawn within 10 m on that side is not drawn twice. Station,
        side, colour and what it wraps SEEN; the exact offset (the setback class) and the pole models ESTIMATED.
        Rows "on successive posts about every 20-30 m" place one every mean spacing along their run."""
        import raceday
        sc, fs = self.sc, self.film_stats
        done = [(float(s2), sd2) for k2, s2, sd2, *_ in self.items if k2 in ("bale_wrap", "lamp_pad")]
        lamp_pts = getattr(self, "lamp_pts", {"L": [], "R": []})       # lamps from the films (lamps_from_films)
        padded = set(getattr(self, "lamp_padded", set()))               # stations of those lamps already wrapped
        runs = [r for r in (self.c["lamps"].get("film_runs") or []) if r.get("enabled", True)] \
            if self.c["lamps"].get("mode") == "film" else []
        ds = self.data_station()
        sp = (self.c.get("race_day") or {}).get("sign_pads") or {}
        tie = bool(sp.get("tie_to_signs", False))
        sph = (self.c.get("race_day") or {}).get("signal_pad_heads") or {}
        sp_on_heads, head_m = bool(sph.get("enabled", True)), float(sph.get("match_m", 8.0))
        self.sc._sign_pad_queue = []
        self.sc._sign_pad_match_m = float(sp.get("match_m", 15.0))

        def count(k):
            fs[k] = fs.get(k, 0) + 1

        for r in self.film.unique("barrier", ("padding",), dedupe=12.0) + self._object_pad_rows():
            n_ = r["notes"].lower()
            m = re.search(r"every (?:about )?(\d+)(?:\s*-\s*(\d+))? ?m", n_)
            if m and r["b"] - r["a"] > 20:
                step = (float(m.group(1)) + float(m.group(2) or m.group(1))) / 2
                at = list(np.arange(r["a"], r["b"] + 0.1, max(step, 10.0)))
            else:
                k = int(np.clip(raceday.head_count(re.sub(r"\d{3,}", "", r["notes"]), 1), 1, 3))
                at = [(r["a"] + r["b"]) / 2 + 3.0 * (j - (k - 1) / 2) for j in range(k)]
            look = self.pad_look(r["notes"])
            for s_ in at:
                if not sc.st[0] - 5 <= s_ <= sc.st[-1] + 5:
                    continue
                for sd in raceday.RaceDay.sides(r):
                    col = "LR".index(sd)
                    i0 = int(np.clip(np.searchsorted(sc.st, s_), 0, self.n - 1))
                    if any(sd2 == sd and abs(s2 - float(ds[i0])) < 10.0 for s2, sd2 in done):
                        count("pads_already_drawn")
                        continue
                    got = self.pad_spot(i0, col, r["setback"])
                    if got is None:
                        count("pads_no_room")
                        continue
                    j, x, y, z, t, f = got
                    what = "pad"
                    # furniture audit (13 Dec): a pad on a "pole" where the films show a line of lamp columns is round
                    # a lamp column, not an 8.5 m timber pole with a cross-arm (Quarterbridge Road 2,050-2,280 R: the
                    # 2023 film 61-67 s shows galvanised columns in red Motul pads)
                    in_lamps = bool(self._lamp_run(runs, sd, float(sc.st[j]))) or \
                        any(abs(q - float(sc.st[j])) < 30.0 for q in lamp_pts[sd])
                    if re.search(r"wall end|against wall|padded block|bale", n_):
                        what = "pad"
                    elif in_lamps and re.search(r"lamp|pole", n_) and not re.search(r"telegraph|sign|traffic|green pole", n_) \
                            and any(abs(q - float(sc.st[j])) < 20.0 for q in lamp_pts[sd]):
                        what = "on_lamp"                    # our lamp within 20 m is the padded one: wrap it, no second column
                    elif "traffic" in n_ or "signal" in n_:
                        heads = self._signal_heads()
                        if sp_on_heads and not any(abs(q - float(sc.st[j])) < head_m for q in heads[col]):
                            # T-042 (Chris, 17 Dec drive, Glen Vine 5,990 m L: "missing traffic light head"): the film's
                            # padded signal pole with no mapped or logged head near it gets its heads (2023 film 140.0 s
                            # and 2022 car film 381.0 s: two signal poles on the left, the second at the crossroads).
                            # config dressing.yaml race_day.signal_pad_heads; false = the bare grey post, as 0.36.0
                            sf.traffic_signals(self.lay, x, y, z, t, f, self.P)
                            heads[col].append(float(sc.st[j]))
                            what = "signal_with_heads"
                        else:
                            sf._octo(self.lay, "steel_grey", x, y, z - 0.2, z + 3.2, 0.07, P=self.P, kind="Poles", sides=6)
                            what = "signal_post"
                    elif "green pole" in n_:
                        sf._octo(self.lay, "metal_green", x, y, z - 0.2, z + 3.0, 0.06, P=self.P, kind="Poles", sides=6)
                        what = "green_post"
                    elif "lamp" in n_ or ("pole" in n_ and (sc.pav[j, col] or in_lamps) and "telegraph" not in n_):
                        sf.lamp_style(self.lay, x, y, z, t, f, self.P, "column")
                        what = "lamp"
                    elif "telegraph" in n_ or ("pole" in n_ and "green" not in n_ and "sign" not in n_):
                        self._pole(x, y, z, t, f, 8.5)
                        what = "telegraph_pole"
                    elif "sign" in n_ or "post" in n_:
                        what = "sign_post"
                        own = [p for p in (sp.get("own_pole") or []) if p.get("side") == sd
                               and abs(float(p["station_m"]) - float(ds[j])) <= 12.0]
                        if tie and own:             # a pad on a pole of its own (config race_day.sign_pads.own_pole)
                            sf._octo(self.lay, "steel_grey", x, y, z - 0.2, z + float(own[0].get("height_m", 5.0)), 0.06,
                                     P=self.P, kind="Poles", sides=6)
                            what = "own_pole"
                        elif tie:                   # wrap the post of a sign that is drawn: pipeline/signs.py sign_pads
                            self.sc._sign_pad_queue = getattr(self.sc, "_sign_pad_queue", [])
                            self.sc._sign_pad_queue.append(dict(st=float(sc.st[j]), side=sd, look=look, notes=r["notes"],
                                                                src=r["src"], posts=2 if re.search(r"\b2 posts|two posts", n_) else 1,
                                                                road_side=bool(sp.get("road_side_post", True))))
                            done.append((float(ds[j]), sd))
                            self.log("film_padding", j, col, r["src"], f"sign_post (to signs.py): {r['notes'][:60]}")
                            count("pads_sign_post_to_signs")
                            continue
                        else:
                            sf._octo(self.lay, "steel_grey", x, y, z - 0.2, z + 2.6, 0.05, P=self.P, kind="Poles", sides=6)
                    if what == "on_lamp":
                        q = min(lamp_pts[sd], key=lambda q_: abs(q_ - float(sc.st[j])))
                        if q in padded:
                            count("pads_lamp_already_padded")
                            continue
                    if what in ("lamp", "on_lamp") and self.c["lamps"].get("mode") == "film":
                        if what == "on_lamp":
                            j = int(np.clip(np.searchsorted(sc.st, q), 0, self.n - 1))
                            x, y, z, t, f = self.at(j, col, self.c["lamps"]["kerb_back_m"] if sc.pav[j, col] else self.c["lamps"]["verge_m"])
                        else:
                            lamp_pts[sd].append(float(sc.st[j]))
                            q = float(sc.st[j])
                        padded.add(q)
                        h = float((self.c["lamps"].get("pad_height_m") or {}).get(r.get("height") or "", 1.6))
                        sf.bale_wrap(self.lay, x, y, z, t, f, self.P, h=h, look=look, cap=h)
                    else:
                        sf.bale_wrap(self.lay, x, y, z, t, f, self.P, h=1.2 if what == "pad" else 1.6, look=look)
                    done.append((float(ds[j]), sd))
                    self.log("film_padding", j, col, r["src"], f"{what}: {r['notes'][:70]}")
                    count("pads_" + what)

    def _signal_heads(self):
        """Stations, per side column, of the signal heads the build draws anyway: mapped OSM signals (as scenery's
        furniture loop places them) and signal rows of the roadside log (scenery._log_items, run before dressing)."""
        if getattr(self, "_heads", None) is not None:
            return self._heads
        sc = self.sc
        heads = {0: [], 1: []}
        reach = float(sc.c.get("furniture_reach_m", 6.0)) if hasattr(sc, "c") else 6.0
        for r, g in getattr(sc, "infra", []):
            if r.get("class") != "traffic_signals" or g.geom_type != "Point":
                continue
            i, o, along = self.surface.station_offset(np.array([g.x]), np.array([g.y]))
            i, o = int(i[0]), float(o[0])
            if abs(float(along[0])) > 2.0 or abs(o) - float(sc.half[i]) > reach:
                continue
            heads[0 if o >= 0 else 1].append(float(sc.st[i]))
        for k, m_, c_ in getattr(sc, "_log_points", []):
            if k == "traffic_signals":
                heads[c_].append(float(m_))
        self._heads = heads
        return heads

    def pad_spot(self, i, col, setback, need=0.0):
        """Where a padded pole stands: at the surveyed setback (0 = at the road edge), in front of any wall or hedge
        drawn nearer than that (the pad is on the road side of it), slid up to 8 m off a road mouth or a building.
        film_spot is for things behind the edge (huts, tents) and refused 21 of 25 pads in the pilot build."""
        import raceday
        sc = self.sc
        back = max(min(raceday.BACK_M.get(setback or "", 1.0), 4.0), 0.3)
        why = "mouth"
        for di in (0, 3, -3, 6, -6, 8, -8):
            j = int(np.clip(i + round(di / self.step), 0, self.n - 1))
            # only the mouths of roads that really leave the course (self.junc), not sc.mouth: that marks any mapped
            # road within 9 m of the edge and refused most village pads (pilot build: 20 of 25)
            if self.junc[j, col] or sc.pit_rows[j]:
                continue
            b_ = back
            for g in self.edges_at(j, col, hard=True):
                if g[0] - 0.3 - need / 2 < b_ < g[1] + 0.3 + need / 2:      # in or against an edge: on its road side
                    b_ = max(g[0] - 0.3 - need / 2, 0.3 + need / 2)
            x, y, z, t, f = self.at(j, col, b_)
            if self.btree is None or not len(self.btree.query(Point(x, y).buffer(0.3), predicate="intersects")):
                return j, x, y, z, t, f
            why = "building"
        self.film_stats["pads_refused_" + why] = self.film_stats.get("pads_refused_" + why, 0) + 1
        return None

    def film_screens(self):
        """Big screens the films show beside the road (raceday_survey furniture rows `big_screen`, med or high). The
        screens at the start (within 300 m of the line) are the Grandstand screen config/track.yaml draws; the
        others stand at their station on the trailer the film shows (film 2023 1186.0 s, 57,770 R: a white trailer on the grass verge). Station and
        side SEEN; size and offset ESTIMATED."""
        sc, fs = self.sc, self.film_stats
        for r in self.film.unique("furniture", ("big_screen",), dedupe=60.0):
            s_ = (r["a"] + r["b"]) / 2
            if not sc.st[0] - 5 <= s_ <= sc.st[-1] + 5:
                continue
            if s_ < 300 or s_ > 60000:
                fs["screens_at_start_left_to_track_yaml"] = fs.get("screens_at_start_left_to_track_yaml", 0) + 1
                continue
            for sd in ("L", "R") if r["side"] == "B" else (r["side"],):
                col = "LR".index(sd)
                # on the verge in front of the hedge or wall, as the film (not behind it, as huts and tents)
                got = self.pad_spot(int(np.clip(np.searchsorted(sc.st, s_), 0, self.n - 1)), col, r["setback"], need=2.0)
                if got is None:
                    fs["no_room"] = fs.get("no_room", 0) + 1
                    continue
                j, x, y, z, t, f = got
                sf.trailer_screen(self.lay, x, y, z, t, f, self.P)
                self.log("film_big_screen", j, col, r["src"], r["notes"][:80])
                fs["big_screen"] = fs.get("big_screen", 0) + 1

    # ------------------------------------------------------------------ race barriers from the film survey
    @staticmethod
    def barrier_kind(notes):
        """What a surveyed `barrier_temp` row is, from its notes: (kind, material or None).
        blocks = red-and-white padded modules; air = padded air fence; sheet = sheeting or wrapped bales under a
        sheet; boards = sponsor hoarding (our own board art); panels = yellow crowd barriers; None = not drawn
        (tyre stacks, concrete blocks, scaffold: no model yet)."""
        import re
        n = notes.lower()
        col = "air_fence_blue" if "blue" in n else "air_fence_white" if "white" in n else "air_fence"
        if re.search(r"red[ /-]*(and|&)?[ /-]*white", n) and re.search(r"block|barrier|panel|bale", n) and \
                not re.search(r"tape|delineator|marker post|post box|sign board", n):
            if re.search(r"advertis|hoarding|sponsor|banner", n):
                return "boards", None
            return "blocks", "barrier_red_white"
        # the films decide the colour (Chris, 12 Dec: "Follow the films for barriers"; replaces the 8 Dec "barriers
        # should be yellow"): grey or galvanised steel where the notes say so, yellow where they say yellow or give none
        if re.search(r"yellow|crowd[- ]control|crowd barrier|pedestrian barrier|steel barrier|metal barrier", n) and "air" not in n:
            if "yellow" not in n and re.search(r"grey|gray|galvani|silver|steel|metal", n):
                return "panels", "barrier_grey"
            return "panels", "barrier_yellow"
        if re.search(r"air[- ]?fence|inflat|padded|foam|cushion", n):
            return "air", col
        if re.search(r"sheet|tarp|bale", n) and not re.search(r"tyre stack|stack of", n):
            return "sheet", "bale_orange" if "orange" in n and "blue" not in n else "board_black" if "black" in n and "blue" not in n else col
        if re.search(r"board|hoarding|banner|advert|sponsor|wrapped barrier|motul|metzeler|monster|rst\b", n):
            return "boards", None
        if re.search(r"blue (race |panel )?barrier|blue and white barrier", n):
            return "sheet", "air_fence_blue"
        return None, None

    @staticmethod
    def _print_here(a, b, sd):
        """banner_boards.print (0.31, Chris's card 14 Dec): a race-day banner or board run on side sd over [a, b] that
        lies mostly in one of the print's film-seen `runs` takes the print material (adverts.PRINT_MAT), when the
        private art is on this machine (adverts.banner_print); otherwise the run keeps its plain material."""
        import adverts
        pr = adverts.banner_print()
        if pr is None:
            return False
        for r in pr.get("runs") or []:
            if r.get("enabled", True) and r["side"] in (sd, "B"):
                ov = min(b, float(r["to_m"])) - max(a, float(r["from_m"]))
                if ov > 0.5 * max(b - a, 1.0):
                    return True
        return False

    @staticmethod
    def sheet_height(notes, hcl, cfg):
        """race_day.survey_barriers.sheet_heights (review-v0.29.0 finding 1, plan 3): the height a sheeted fence is drawn,
        from its film row. A height the note states ("about 1.2 m", "1.5 m high") first; sheeting "over barriers" at the
        crowd barrier's height (over_barriers_m: Union Mills Spar, 2023 onboard 111.5 s, the door and the bottom of the
        ground-floor windows show over it); else the row's height class (docs/film-survey.md: low under 0.8 m, mid
        0.8-1.5, high over 1.5), at the values cfg gives. SEEN: the class or the note; ESTIMATED: the value in a class."""
        import re
        n = (notes or "").lower()
        m = re.search(r"(?:about|approx\.?|~)\s*(\d+(?:\.\d+)?)\s*m\b(?!\s*(?:wide|long|back|deep))", n) or \
            re.search(r"(\d+(?:\.\d+)?)\s*m\s+(?:high|tall)\b", n)
        if m and 0.4 <= float(m.group(1)) <= 3.0:
            return float(m.group(1))
        if re.search(cfg.get("over_match", r"over (?:the )?(?:crowd |steel |metal |yellow |grey )?barriers?"), n):
            return float(cfg.get("over_barriers_m", 1.1))
        return float(cfg.get(hcl or "mid", cfg.get("mid", 1.1)))

    def survey_barriers(self):
        """Race-day barriers where the onboard films show them (data/roadside_survey.csv, edge rows of value
        `barrier_temp`: 187 rows, 7.8 km; seen, with film and time on each row). Chris, v16q lap: "I didn't see
        many red and white barriers"; the capture review found the old log's air fences where the 2023 film has
        none. Per 10 m of each side the best row wins (2023 high, 2023 med, 2025 high, 2025 med; low-confidence
        rows are not drawn). Each run stands at the surveyed setback, pulled towards the road where a wall or
        hedge is drawn there, so the barrier is in front of the permanent edge and never inside it. Extra runs
        (race_day.survey_barriers.extra in config/dressing.yaml) add what the survey rows miss. Kind, side,
        station and length are SEEN; the exact offset, heights and module sizes are ESTIMATED."""
        import adverts
        sc = self.sc
        c = (self.c.get("race_day") or {}).get("survey_barriers") or {}
        # 0.19.0 (review-v0.18.0 finding 8): bare mesh fence panels as the see-through cut-out (textures.heras_fence),
        # not the opaque fence_mesh sheet; survey_barriers.heras_cutout: false = as 0.18.0
        bare_mesh = "fence_heras" if c.get("heras_cutout", True) else "fence_mesh"
        path = getattr(sc, "work", sc.root) / "data/roadside_survey.csv"
        if not c.get("enabled", True) or not path.exists():
            return
        import re
        import raceday
        # race barriers from the 2023 and 2025 race films only: the 2022 road car's barrier rows are April pre-TT kit
        # (docs/film-2022-car.md rule 2), never race-day rows, so video_car2022 is not in this rank
        rank = {("video_2023", "high"): 4, ("video_2023", "med"): 3, ("video_harrison", "high"): 2, ("video_harrison", "med"): 1}
        # a set-back class, or metres as a number (T-056, race_day.mouth_fixes: barriers the film shows standing across a
        # side road well back from the course edge, "8" = 8 m)
        back_m = _BackM({"0": 0.25, "1": 0.9, "2": 1.8, "3-5": 3.5, "5+": 5.5})
        rows = []
        # T-056: race_day.mouth_fixes entries of kind `edge` re-place the older roadside rows of the same runs (else they
        # fill the cells the corrected race-day rows leave)
        rs_rows = list(csv.DictReader(path.open(encoding="utf-8")))
        if self.film_on:
            rs_rows = raceday.apply_row_fixes(rs_rows, {"rows": [e for e in raceday.mouth_fixes().get("rows") or []
                                                                 if e.get("kind") == "edge"]})[0]
        for r in rs_rows:
            q = rank.get((r["film"], r["confidence"]), 0)
            if r["kind"] == "edge" and r["value"] == "barrier_temp" and q:
                kind, mat = self.barrier_kind(r.get("notes", ""))
                rows.append((q, float(r["station_from_m"]), float(r["station_to_m"]), r["side"], kind, mat, r["height"], r["setback"],
                             r.get("notes", ""), f"seen ({r['film'].replace('video_', 'film ')} {float(r['t_from_s']):.0f} s)"))
        # an extra row with `layer` (safety | crowd) stands in that layer only, beside a film row of the other layer at
        # the same cells (Quarterbridge cafe: white crowd blocks on the forecourt behind the Motul air fence at the kerb)
        lay_over = {}
        house_ = set()          # extra rows with `brands: house`: boards printed with the house brands only
        over_ = set()           # T-105 slice 3: extra rows with `over_none: true` draw over cells a film `none` row claims
        mf_on = bool(raceday.mouth_fixes()) if self.film_on else False
        for e in c.get("extra") or []:
            if not e.get("enabled", True):
                continue
            # T-056 (race_day.mouth_fixes): `mouth_fix: new` rows stand only with the fixes on, `old` ones only with them off
            if e.get("mouth_fix") == "new" and not mf_on or e.get("mouth_fix") == "old" and mf_on:
                continue
            if e.get("t105_3") and not self.slice3("runs"):
                continue                    # T-105 slice 3's runs (race_day.slice3.runs; false = as 0.40.12)
            a_, b_ = sorted((float(e["from_m"]), float(e["to_m"])))
            if e.get("layer"):
                lay_over[(a_, b_, e["side"])] = e["layer"]
            if str(e.get("brands", "")) == "house":
                house_.add((a_, b_, e["side"]))
            if e.get("over_none") and e.get("t105_3"):
                over_.add((a_, b_, e["side"]))
            rows.append((9.5 if e.get("layer") and self.film_on else 9, a_, b_, e["side"], e["kind"], e.get("mat"),
                         e.get("height", "mid"), str(e.get("setback", "1")), e.get("why", ""), "seen (config extra): " + e.get("why", "")))
        # the typed race-day survey (data/raceday_survey.csv): the kind is the surveyor's, not read from notes. Its
        # rows rank just above the older rows of the same film and confidence (+0.5 against +0.25), and its `none`
        # rows claim their cells against lower-ranked sightings (kind "none": nothing drawn). Two layers may share
        # a cell: safety padding at the road, and what holds the crowd back.
        rows = [(q + 0.25 if q < 9 else q, *rest) for q, *rest in rows]
        points = []
        own_sb = {}
        if self.film_on:
            # set-backs a reviewer measured in the film where the race-day row says "at the road" (review-v16s 1.4:
            # the Glen Helen blue barrier stood at the white line, the 2023 film has it 3-5 m back on a verge)
            # match "overlap" (review-v16u 4): the fix takes any row it covers 5 m or more of, not only rows it covers
            # over half of; the run is still drawn in front of the permanent edge point by point, so the row's part
            # along a hedge at the road stays at that hedge (37,692-37,712 R: hedge, then the paved junction apron)
            fixes = [(float(f_["from_m"]), float(f_["to_m"]), f_["side"], str(f_["setback"]), f_.get("match", "half"))
                     for f_ in c.get("setback_fixes") or []]
            for q, a, b, side_, value, layer, cls, hcl, sbk, notes, src in self.film.barrier_rows():
                own_sb[(side_, round(min(a, b), 1), round(max(a, b), 1), notes)] = sbk     # the film row's own set-back
                for f0, f1, fs, fsb, fm in fixes:
                    ov = min(b, f1) - max(a, f0)
                    if fs in (side_, "B") and (ov > 0.5 * max(b - a, 1.0) or (fm == "overlap" and ov >= min(5.0, b - a))):
                        sbk = fsb
                n_ = notes.lower()
                col_ = "air_fence_blue" if "blue" in n_ else "air_fence_white" if "white" in n_ and "red" not in n_ else "air_fence"
                if value == "none":
                    rows.append((q, a, b, side_, "none", None, hcl, sbk, notes, src))
                    continue
                wbag_ = c.get("white_bags") or {}
                if value == "straw_bales" and wbag_.get("enabled", False) and \
                        re.search(wbag_.get("match", r"white (?:painted )?(?:bags|rocks)"), n_):
                    points.append(("white_bags", a, b, side_, sbk, notes, src))  # one by one along the run, below
                    continue
                if value in ("padding", "tyre_stack") or (value == "straw_bales" and b - a < 6.0):
                    points.append((value, a, b, side_, sbk, notes, src))        # single things, placed below
                    continue
                rw = bool(re.search(r"red[ /-]*(and|&)?[ /-]*white|white[ /-]*(and|&)?[ /-]*red|alternat", n_)) and "letter" not in n_
                # T-105 water-filled blocks: their colours from the notes ("(not red-white)" is not a colour), taken in turn
                nw_ = re.sub(r"\(not [^)]*\)", "", n_)
                wcol_ = ("bale_orange|bale_white" if "orange" in nw_ and "white" in nw_ else "bale_orange" if "orange" in nw_
                         else "board_red|bale_white" if re.search(r"\bred\b", nw_) and "white" in nw_ and "one red" not in nw_
                         else "bale_white" if "white" in nw_ else "board_red" if re.search(r"\bred\b", nw_) else "air_fence_blue")
                water_ = self.race_model("water_blocks")
                kind, mat = {"red_white_blocks": ("water", wcol_) if water_ and re.search(r"water[- ]?filled|plastic", n_)
                             else ("blocks", "barrier_red_white"),
                             # padded modules in alternating red and white read as the red-and-white run they are
                             "air_fence": ("blocks", "barrier_red_white") if rw else ("air", col_),
                             "straw_bales": ("bales", "bale_white" if re.search(r"white[- ]wrapped", n_) else
                                             "bale_black_wrap" if re.search(r"black|dark|wrap", n_) else "straw"),
                             "sheeted_fence": ("fence", bare_mesh if re.search(r"bare|no sheet", n_) else "board_black" if "black" in n_ else
                                               "air_fence_white" if "white" in n_ and "blue" not in n_ else "air_fence_blue"),
                             "boards": ("boards", None), "banner": ("boards", None),
                             "crowd_barrier_yellow": ("panels", "barrier_yellow"), "crowd_barrier_grey": ("panels", "barrier_grey"),
                             "tape": ("tape", None),
                             # T-105 race_day.models.water_blocks: segmented water-filled blocks in the colour the notes
                             # give; false = the padded air-fence run, as 0.40.7
                             "water_blocks": ("water", "air_fence_blue" if "blue" in n_ else wcol_) if water_ else ("air", col_)}[value]
                rows.append((q + 0.5, a, b, side_, kind, mat, hcl, sbk, notes, src))
        # typed sightings first, either film (race furniture changes from year to year: what the 2025 film shows and
        # the 2023 film does not is still seen); then the rest by rank, so a `none` overrules only the older untyped
        # rows ranked below it
        rows.sort(key=lambda t_: (not (self.film_on and t_[0] % 1 == 0.5), -t_[0]))
        layer_of = {"blocks": "safety", "air": "safety", "sheet": "safety", "bales": "safety", "water": "safety"}
        st0 = sc.st
        cell = (st0 // 10).astype(int)
        taken = set()
        every = max(1, int(round(2.0 / self.step)))
        dims = {"water": (0.8, 0.55), "blocks": (1.05, 0.55), "air": (1.2, 0.7), "sheet": (1.2, 0.45), "boards": (1.0, 0.12), "panels": (1.1, 0.05),
                "bales": (0.9, 0.5), "fence": (1.8, 0.06), "tape": (1.0, 0.05)}
        stats = {}
        jm_ = sc.junctions() if hasattr(sc, "junctions") else self.block
        # T-035 (Parliament Square): runs a junction layout keeps across its mouth (race_day.keep_barriers, behind the
        # layout's race_day switch, scenery.parliament_square_race_barriers); false = the mouth cuts them, as elsewhere
        jl_keep_ = getattr(sc, "junction_layouts", None)
        if jl_keep_ is not None:
            jm_ = jm_ & ~jl_keep_.barrier_keep(st0, getattr(sc, "c", None))
        # merge_air_boards (0.20.0, Governor's Bridge dip): where one film types a padded air fence and the other
        # printed boards on the same side and 10 m cells, it is one thing: the blue padded barrier with the sponsor's
        # print (2023 film 1243.3-1246.7 s "blue boards, white lettering (Arai)"; 2025 film "blue with white oval
        # Arai logos"). It was drawn as both: a plain blue pillow 1.2 m high in front of boards it hid. Now one
        # printed padded barrier (the boards' print and height, depth merge_depth_m) at the air fence's set-back.
        # SEEN: kind, side, stations; ESTIMATED: depth. false = as 0.19.
        merge_ = c.get("merge_air_boards", True) and self.film_on
        wb_set = c.get("wrapped_blocks") or {}
        pend_wb = []
        air_cells, board_cells = set(), set()
        if merge_:
            for q, a, b, side_, kind, mat, hcl, sbk, notes, src in rows:
                if q % 1 == 0.5 and kind in ("air", "boards"):
                    for sd in ("L", "R") if side_ == "B" else (side_,):
                        (air_cells if kind == "air" else board_cells).update(
                            (sd, c10) for c10 in range(int(min(a, b) // 10), int(np.ceil(max(max(a, b), min(a, b) + 1) / 10))))
        merged = air_cells & board_cells
        air_back = {}
        # clip (0.20.0): stretches of one side where the film shows a surveyed run stopping short of what its 10 m
        # cells cover (Governor's Bridge: the boards end at the pad beside the pillar, they do not wrap the island)
        # a clip may say `draw: fence_wire`: there the run is drawn as the permanent posts and wire the film shows
        # instead of the typed kind (the Bungalow, 0.23.x: the 2025 row's tape where the 2023 film shows posts and wire)
        clips = [(float(k_["from_m"]), float(k_["to_m"]), k_["side"], set(k_.get("kinds") or []), k_.get("draw"))
                 for k_ in c.get("clip") or [] if k_.get("enabled", True)
                 and (not k_.get("switch") or (sc.c.get(k_["switch"], True) is not False))   # pass G: own switch
                 and (not k_.get("unless") or sc.c.get(k_["unless"], True) is False)]   # T-037: only with that switch off
        if self.slice4("clips"):                # T-105 slice 4: race_day.slice4_clip (appended, so pinned lines stay put)
            clips += [(float(k_["from_m"]), float(k_["to_m"]), k_["side"], set(k_.get("kinds") or []), k_.get("draw"))
                      for k_ in (self.c.get("race_day") or {}).get("slice4_clip") or [] if k_.get("enabled", True)]
        # cell_share (review-v0.32.0 finding 4, Ginger Hall 32,490 R): two typed rows of one layer that meet inside a
        # 10 m cell share it; the later-ranked row draws the cell's stations the first row does not cover (the 2023
        # onboard at 656.6 s: the yellow panels end at 32,491 and the blue banner starts there; the panels' row took
        # the whole cell and the banner began at 32,500). Cells a `none` row or an older untyped row claims stay whole.
        # false = as 0.32.0 (the best row takes the whole cell)
        share_ = bool((c.get("cell_share") or {}).get("enabled", False)) and self.film_on
        claimed, full_ = {}, set()
        for q, a, b, side_, kind, mat, hcl, sbk, notes, src in rows:
            a, b = min(a, b), max(a, b)
            for sd in ("L", "R") if side_ == "B" else (side_,):
                col, sg = (0, 1.0) if sd == "L" else (1, -1.0)
                typed = self.film_on and q % 1 == 0.5                # a typed row: its own layer; older rows: any layer
                lay_ = lay_over.get((a, b, side_)) or layer_of.get(kind, "crowd")
                span = range(int(a // 10), int(np.ceil(max(b, a + 1) / 10)))
                part_ = []
                if kind == "none":
                    taken.update((sd, c10, l_) for c10 in span for l_ in ("safety", "crowd"))
                    full_.update((sd, c10, l_) for c10 in span for l_ in ("safety", "crowd"))
                    continue
                if typed:
                    cells = [c10 for c10 in span if (sd, c10, lay_) not in taken]
                    if share_:
                        part_ = [c10 for c10 in span if (sd, c10, lay_) in taken and (sd, c10, lay_) not in full_]
                    taken.update((sd, c10, lay_) for c10 in cells)
                    prev_ = list(claimed.get((sd, lay_), ()))
                    claimed.setdefault((sd, lay_), []).append((a, b))
                elif (a, b, side_) in over_:
                    # T-105 slice 3 (Sulby, 31,647-31,660 L): a frame-checked extra row whose stations a film `none` row
                    # ends inside (the survey's 10 m cells end the gap late); it takes its own stations whatever the
                    # cells say. Only rows marked over_none and t105_3 (race_day.slice3.runs)
                    cells = list(span)
                    taken.update((sd, c10, l_) for c10 in cells for l_ in ("safety", "crowd"))
                else:
                    cells = [c10 for c10 in span if (sd, c10, "safety") not in taken and (sd, c10, "crowd") not in taken]
                    taken.update((sd, c10, l_) for c10 in cells for l_ in ("safety", "crowd"))   # a row with no model still claims its cells
                    full_.update((sd, c10, l_) for c10 in cells for l_ in ("safety", "crowd"))
                if kind is None or not (cells or part_):
                    continue
                if merged and typed and kind == "air":
                    for c10 in cells:
                        if (sd, c10) in merged:
                            air_back[(sd, c10)] = sbk
                    cells = [c10 for c10 in cells if (sd, c10) not in merged]
                    if not cells:
                        continue
                on = (st0 >= a) & (st0 <= b) & np.isin(cell, cells)
                if part_:
                    on2 = (st0 >= a) & (st0 <= b) & np.isin(cell, part_)
                    for a2, b2 in prev_:
                        on2 &= ~((st0 >= a2 - 1.0) & (st0 <= b2 + 1.0))
                    stats["cell_share_m"] = stats.get("cell_share_m", 0) + int(on2.sum() * self.step)
                    on |= on2
                as_wire = np.zeros(len(st0), bool)
                for f0, f1, fs, fk, fd in clips:
                    if fs in (sd, "B") and (not fk or kind in fk):
                        if fd == "fence_wire":
                            as_wire |= on & (st0 >= f0) & (st0 <= f1)
                        else:
                            on &= ~((st0 >= f0) & (st0 <= f1))
                pitwall = np.zeros(len(st0), bool)
                if col == getattr(sc, "pit_side", 0):
                    # the pit strip's own side only (the far side has its boards); beside the pit wall the boards stand
                    # against the wall's road face (2023 film 1264.6-1267.3 s: Monster boards along the pit wall)
                    w_ = (getattr(sc, "gs", None) or {}).get("pit_wall") or {}
                    if w_.get("boards", True) and "from_m" in w_ and kind == "boards":
                        lap_ = float(st0[-1] - st0[0]) + self.step
                        rel = np.where(st0 - st0[0] > lap_ / 2, st0 - st0[0] - lap_, st0 - st0[0])
                        pitwall = (rel >= w_["from_m"] + 2.0) & (rel <= w_["to_m"] - 2.0)
                    on &= ~sc.pit_rows | pitwall
                if not re.search(r"across|mouth|junction", notes, re.I):
                    # the mouths of roads that really leave the course, not self.block: that takes sc.mouth too, which
                    # marks any mapped road within 9 m of the edge, parallel ones included (the service road beside
                    # Glencrutchery Road hid the boards on the right of the start straight in v16r; as _survey_edges)
                    on &= ~jm_[:, col]
                h, depth = dims[kind]
                if kind == "boards":
                    h = {"low": 0.8, "mid": 1.0, "high": 1.4}.get(hcl, 1.0)
                pad_ = None
                if merged and typed and kind == "boards":
                    pad_ = np.array([(sd, int(c10)) in merged for c10 in cell])
                if kind == "fence":
                    h = {"low": 1.45, "mid": 1.6, "high": 1.9}.get(hcl, 1.8)        # a sheeted mesh fence is never under 1.4 m
                    sh_ = c.get("sheet_heights") or {}
                    if sh_.get("enabled", False) and mat != bare_mesh:
                        h = self.sheet_height(notes, hcl, sh_)
                        stats["sheet_by_row_m"] = stats.get("sheet_by_row_m", 0) + int(round(b - a))
                bb_ = c.get("banner_boards") or {}
                if self.slice4("air_rows"):         # T-105 slice 4: an air fence row drawn at the height the film shows,
                    for ar_ in (self.c.get("race_day") or {}).get("slice4_air_rows") or []:   # as a cushion, not a board
                        if ar_.get("side") == sd and abs(float(ar_["from_m"]) - a) <= 0.5 and abs(float(ar_["to_m"]) - b) <= 0.5:
                            h = float(ar_.get("h_m", h))
                            depth = float(ar_.get("depth_m", depth))
                            if ar_.get("no_banner", False):
                                bb_ = {}            # its why's "print not drawn" is not a banner board
                            stats["slice4_air_rows"] = stats.get("slice4_air_rows", 0) + 1
                t129_ = (self.c.get("race_day") or {}).get("t129") or {}
                if t129_.get("enabled", False) and kind == "air":
                    # T-129 (QA of lap 0.40.20, Gorse Lea): an air fence row (keyed by from_m, to_m, side) drawn as the
                    # cushion the film shows, not the banner-board rule's 0.2 m board (its notes say "lettering"), in
                    # the row's `mat` (the printed red cover, config/materials.yaml air_fence_print_t129); false = as
                    # lap 0.40.21
                    for ar_ in t129_.get("air_rows") or []:
                        if ar_.get("side") == sd and abs(float(ar_["from_m"]) - a) <= 0.5 and abs(float(ar_["to_m"]) - b) <= 0.5:
                            h = float(ar_.get("h_m", h))
                            depth = float(ar_.get("depth_m", depth))
                            bb_ = {}
                            if ar_.get("mat") and ar_["mat"] in _materials_known():
                                mat = str(ar_["mat"])
                            stats["t129_air_rows"] = stats.get("t129_air_rows", 0) + 1
                if bb_.get("enabled", False) and kind in ("fence", "air", "sheet") and \
                        re.search(bb_.get("match", "banner|lettering|print"), notes, re.I) and \
                        not re.search(bb_.get("not_match", "mesh|heras|bare"), notes, re.I):
                    # padding the films show as continuous printed boards about 1.2 m high (review-v0.27.0 finding 10:
                    # Ginger Hall 658.7 s, blue boards with white lettering both sides; Greeba): a board h_m high and
                    # depth_m deep, not a 1.6-1.8 m sheeted fence or a 0.7 m deep air pillow. false = as 0.27.0
                    h, depth = float(bb_.get("h_m", 1.2)), float(bb_.get("depth_m", 0.2))
                    stats["banner_boards_runs"] = stats.get("banner_boards_runs", 0) + 1
                    if self._print_here(a, b, sd):
                        mat = adverts.PRINT_MAT_SOFT if mat.startswith(("air_fence", "af_ad_")) else adverts.PRINT_MAT
                        stats["banner_print_runs"] = stats.get("banner_print_runs", 0) + 1
                print_boards = kind == "boards" and self._print_here(a, b, sd)
                if print_boards:
                    stats["banner_print_runs"] = stats.get("banner_print_runs", 0) + 1
                runs_ = [(r_, False) for r_ in _runs(on)] if pad_ is None else \
                    [(r_, False) for r_ in _runs(on & ~pad_)] + [(r_, True) for r_ in _runs(on & pad_)]
                for run, padded in runs_:
                    if len(run) * self.step < 3.0:
                        continue
                    k = run[::every]
                    back = back_m.get(sbk, 0.9)
                    depth_r = depth
                    if padded:                                  # one printed padded barrier at the air fence's set-back
                        back = back_m.get(air_back.get((sd, int(cell[run[len(run) // 2]])), "0"), 0.25)
                        depth_r = float(c.get("merge_depth_m", 0.45))
                    # T-105 race_day.survey_barriers.film_row_first (0.40.6, pavements from the films: barriers went at
                    # 31,650 L, 55,370 L and 57,780 L and one came at 7,530 L as footways came and went under them): a
                    # film row's set-back is measured from the kerb, footway and all, so it is not pushed behind the
                    # pavement; the barrier follows its film row whatever the pavement does. false = pushed, as 0.40.7
                    film_first_ = bool(c.get("film_row_first", False)) and str(src).startswith("seen (film")
                    if sc.pav[k, col].mean() > 0.5 and back > 0.6 and not film_first_:
                        back = max(back, sc.c["pavement_width_m"] + 0.1)        # behind the pavement, or at its kerb
                    elif film_first_ and sc.pav[k, col].mean() > 0.5 and back > 0.6:
                        stats["film_row_first_m"] = stats.get("film_row_first_m", 0) + int(len(k) * every * self.step)
                    # in front of the permanent edge at each point, not of the nearest edge along the whole run (review-v16s
                    # 1.4: the stone wall at the end of the Glen Helen run pulled 50 m of barrier off its verge to the line)
                    near = np.array([(self.edges_at(int(j), col, hard=True)[:1] or [(1e9,)])[0][0] for j in k], float)
                    if self.slice4("barrier_keepout") and kind in ("air", "bales", "water", "blocks", "sheet"):
                        # T-105 slice 4: padding in front of a hedge's bushes, not its logged face (panels and boards are
                        # thin and keep their place: pulled in, far_setback dropped 14 m of St Ninian's yellow panels)
                        bul_ = float(((self.c.get("race_day") or {}).get("slice4_keepout") or {}).get("hedge_bulge_m", 0.0))
                        hed_ = np.array([bool((self.edges_at(int(j), col, hard=True)[:1] or [(0,) * 7])[0][6])
                                         for j in k])
                        near = np.where(hed_, near - bul_, near)
                        stats["slice4_hedge_bulge_m"] = stats.get("slice4_hedge_bulge_m", 0) + int(hed_.sum() * every * self.step)
                    o_ = np.maximum(np.minimum(back + depth_r / 2, near - 0.08 - depth_r / 2), 0.15 + depth_r / 2)
                    if pitwall[k].all() and near.min() < 3.0:
                        o_ = near - 0.08 - depth_r / 2                              # on the pit wall, not out on the verge
                    for rs_ in self.t103().get("run_setback") or []:           # T-103: where the films put it
                        if rs_.get("side", sd) == sd and (not rs_.get("kinds") or kind in rs_["kinds"]):
                            in_ = (st0[k] >= float(rs_["from_m"])) & (st0[k] <= float(rs_["to_m"]))
                            o_ = np.where(in_, float(rs_["beyond_m"]) + depth_r / 2, o_)
                            stats["t103_run_setback_m"] = stats.get("t103_run_setback_m", 0) + int(in_.sum() * every * self.step)
                    far_ = c.get("far_setback") or {}
                    keep_ = np.ones(len(k), bool)
                    # own_setback (0.35.0, review-v0.34.0 section 2, 37,690-37,700 R): the rule reads the film row's own
                    # set-back, not one a setback_fixes entry gave it. The fix 37,706-37,760 R (5+, match overlap) takes
                    # the row 37,692-37,712 R "at junction corner" (set-back 0) whole, as it meant to ("the row's part along
                    # the hedge stays at the hedge"); far_setback then dropped every point the garden hedge (2 m) pulled
                    # in, and the blue tarpaulin barrier at the kerb (SEEN 2023 onboard 762.95 s) was lost. false = as 0.34.0
                    own_ = own_sb.get((side_, round(a, 1), round(b, 1), notes), sbk) if far_.get("own_setback", False) else sbk
                    if far_.get("enabled", False) and not padded and back >= float(far_.get("min_back_m", 3.0)) \
                            and back_m.get(own_, 0.9) >= float(far_.get("min_back_m", 3.0)) and not pitwall[k].all():
                        # review-v0.32.0 finding 5 (Sulby Bridge 32,220 R): a run the film sets 3-5 m or more back stands
                        # there or not at all; where a wall or hedge closer than share x its setback would pull it to the
                        # kerb (the run's ends are ESTIMATED +-10 m), that point is dropped, not moved onto the verge the
                        # film shows open. false = as 0.32.0 (pulled in front of the edge)
                        keep_ = o_ >= float(far_.get("min_share", 0.5)) * back
                        stats["far_setback_dropped_m"] = stats.get("far_setback_dropped_m", 0) + int((~keep_).sum() * every * self.step)
                    o = sc.half[k] + o_
                    dd = np.c_[sc.pe[k] + sg * sc.le[k] * o, sc.pn[k] + sg * sc.ln[k] * o]
                    # T-007 survey_barriers.against_buildings: named stretches stand at a building's foot
                    ab_ = against_buildings_mask(c, st0, sd)
                    ok = np.flatnonzero(np.array([(self.clear_of_buildings(x, y, 0.3) or bool(self.block[j, col]) or bool(ab_[j]))
                                                  and bool(kp) for (x, y), j, kp in zip(dd, k, keep_)]))
                    for sub in (np.split(ok, np.where(np.diff(ok) > 1)[0] + 1) if len(ok) else []):
                        if len(sub) < 2:
                            continue
                        d2 = dd[sub]
                        if kind == "panels":
                            sc._panels(self.lay, d2, mat or "barrier_yellow", self.surface, self.P)   # the colour the films show (Chris 12 Dec)
                        elif kind == "tape" and as_wire[k[sub]].mean() > 0.5:
                            sc._wall(self.lay, d2, 1.1, 0.06, "fence_wire", self.surface, self.P)   # posts and wire (logs its edge)
                            stats["tape_as_fence_wire"] = stats.get("tape_as_fence_wire", 0) + int(len(sub) * every * self.step)
                        elif kind == "water":
                            sf.water_block_run(self.lay, d2, self.zs()(d2[:, 0], d2[:, 1]), self.P, look=mat or "air_fence_blue")
                            sc.__dict__.setdefault("edge_log", []).append((d2, 0.8, 0.55, mat or "air_fence_blue", "RaceDay", 0.0))
                        elif kind == "tape":
                            sf.tape_fence(self.lay, d2, self.zs()(d2[:, 0], d2[:, 1]), self.P)
                            sc.__dict__.setdefault("edge_log", []).append((d2, 1.0, 0.05, "tape", "RaceDay", 0.0))
                        elif kind == "boards":
                            n_ = max(2, int(round(12.0 / (self.step * every))) + 1)
                            for p0 in range(0, len(d2) - 1, n_ - 1):
                                m_ = adverts.PRINT_MAT if print_boards else \
                                    adverts.ad_slot(float(st0[k[sub[min(p0, len(sub) - 1)]]]), "banner",
                                                    house_only=(a, b, side_) in house_) or "banner"
                                sc._wall(self.lay, d2[p0:p0 + n_], h, depth_r, m_, self.zs(), self.P, kind="RaceDay")
                        elif kind == "bales" and wb_set.get("enabled", False) and (re.search(wb_set.get("match", "white-wrapped blocks"), notes, re.I)
                                                                                   or self._wb_row(wb_set, a, b, sd) is not None):
                            # by_row (T-056): a run whose things a frame shows one by one gets its own sequence
                            wb_r = self._wb_row(wb_set, a, b, sd)
                            wb_use = wb_set if wb_r is None else {**wb_set, "sequence": wb_r["sequence"]}
                            if wb_set.get("after_panels", False):     # placed once every panel is drawn (clear of them)
                                pend_wb.append((d2, np.c_[sg * sc.le[k[sub]], sg * sc.ln[k[sub]]], wb_use))
                            else:
                                stats["wrapped_block_items"] = stats.get("wrapped_block_items", 0) + self._wrapped_blocks(d2, wb_use)
                        else:
                            sc._wall(self.lay, d2, h, depth, mat, self.zs(), self.P, kind="RaceDay")
                        kk_ = kind + ("_padded" if padded else "")
                        stats[kk_] = stats.get(kk_, 0) + int(len(sub) * every * self.step)
                        self.log("race_barrier_" + kind, int(k[sub[len(sub) // 2]]), col, src, notes[:80])
        for d2_, out_, wb_use in pend_wb:
            stats["wrapped_block_items"] = stats.get("wrapped_block_items", 0) + self._wrapped_blocks(d2_, wb_use, out_, stats)
        # single things: wrapped bales at wall ends and poles, tyre stacks (padding on poles: see poles() and lamps())
        for value, a, b, side_, sbk, notes, src in points:
            if value == "padding":
                continue
            for sd in ("L", "R") if side_ == "B" else (side_,):
                col = 0 if sd == "L" else 1
                got = self.film_spot({"a": a, "b": b, "setback": sbk}, col, need=1.3, min_back=0.9, gap=0.1)
                if got is None:
                    continue
                j, x, y, z, t, f = got
                import raceday
                if value == "white_bags":
                    # white_bags (15 Dec, review-v0.33.0 finding 11; config/dressing.yaml race_barriers.white_bags): the
                    # row's count of white bags or painted rocks, each its own small lump spread along the run, not a
                    # continuous wrapped-bale wall (Laurel Bank 13,800-13,816 L drew a 16 m black slab)
                    wb_ = c.get("white_bags") or {}
                    n_ = int(np.clip(raceday.head_count(notes, 4), 1, int(wb_.get("max", 10))))
                    gap_ = float(np.clip((b - a) / n_, 0.7, 3.0))
                    rb_ = np.random.default_rng(int(a * 10) + col)
                    for k in range(n_):
                        o_ = gap_ * (k - (n_ - 1) / 2) + rb_.uniform(-0.25, 0.25) * gap_
                        x2, y2 = x + t[0] * o_, y + t[1] * o_
                        z2 = float(self.surface(x2, y2)[0]) - 0.05
                        tw_ = np.array([np.cos(rb_.uniform(-0.6, 0.6)), np.sin(rb_.uniform(-0.6, 0.6))])
                        tw_ = np.array([t[0] * tw_[0] - t[1] * tw_[1], t[0] * tw_[1] + t[1] * tw_[0]])
                        sz_ = rb_.uniform(0.75, 1.25)
                        sf.round_bale(self.lay, x2, y2, z2, tw_, self.P, d=float(wb_.get("d", 0.5)) * sz_,
                                      length=float(wb_.get("length", 0.7)) * sz_, look=str(wb_.get("look", "bale_white")),
                                      sides=10, smooth=True)
                    stats[value] = stats.get(value, 0) + n_
                    self.log("race_" + value, j, col, src, notes[:80])
                    continue
                n_ = int(np.clip(raceday.head_count(notes, 1), 1, 4))
                # race_day.models.tyre_stack (T-105): stacks of real tyres, side by side as a wall (0.64 m apart, the
                # 2023 film's "4-5 stacks" on the lay-by island, 606.8 s); false = the eight-sided drums 1.3 m apart
                tyre_new = value == "tyre_stack" and self.race_model("tyre_stack")
                gap_k = 0.64 if tyre_new else 1.3
                for k in range(n_):
                    x2, y2 = x + t[0] * gap_k * (k - (n_ - 1) / 2), y + t[1] * gap_k * (k - (n_ - 1) / 2)
                    z2 = float(self.surface(x2, y2)[0])
                    if value == "tyre_stack" and tyre_new:
                        sf.tyre_stack_real(self.lay, x2, y2, z2, self.P, n=4 + (k % 2), seed=k)
                    elif value == "tyre_stack":
                        sf.tyre_stack(self.lay, x2, y2, z2, self.P)
                    else:
                        # round_bale_form colour_from_note: a bale the note calls white is drawn white (survey 13,800 L
                        # "white bags (sandbags or wrapped bales)"); the films' race-week bales are black otherwise
                        cfn_ = (self.c.get("race_day") or {}).get("round_bale_form") or {}
                        lk_ = "bale_white" if (cfn_.get("enabled", False) and cfn_.get("colour_from_note", True)
                                                and re.search(r"\bwhite\b", notes, re.I) and not re.search(r"\bblack\b", notes, re.I)) \
                            else "bale_black_wrap"
                        # round_bale_form upright: a bale a frame shows standing on end (Guthrie's, 2023 904.6 s)
                        up_ = bool(cfn_.get("enabled", False)) and any(
                            float(u_["from_m"]) < float(b) and float(u_["to_m"]) > float(a) and u_.get("side", sd) == sd
                            for u_ in (cfn_.get("upright") or []))
                        sf.round_bale(self.lay, x2, y2, z2, t, self.P, look=lk_, upright=up_)
                        if up_:
                            stats["bales_upright"] = stats.get("bales_upright", 0) + 1
                stats[value] = stats.get(value, 0) + n_
                self.log("race_" + value, j, col, src, notes[:80])
        print("race barriers from the film survey (m; bales and tyre stacks: count): " + ", ".join(f"{k_} {v}" for k_, v in sorted(stats.items())))
        self.build_edges()

    def _clear_of_panels(self, x, y, t, out, half_l, half_d, clear, reach, road_clear=0.3):
        """A spot for a thing of footprint 2 half_l (along t) x 2 half_d (along out) that is `clear` metres off every
        race-day crowd barrier panel drawn (edge_log rows of a barrier_* look) and road_clear metres off the carriageway:
        tried as it stands, then toward the road (-out) in 0.1 m steps up to reach metres, then away from it. Returns
        (x, y, signed move, + = toward the road) or None. (First try, 14 Dec: toward the road only; at the Nook that put
        the bales half in the road and clear_carriageway cut them open.)"""
        segs = [np.asarray(d, float) for d, *_r in self.sc.__dict__.get("edge_log", [])
                if len(_r) >= 3 and str(_r[2]).startswith("barrier_")]
        segs = [d for d in segs if len(d) >= 2 and np.min(np.hypot(d[:, 0] - x, d[:, 1] - y)) < 30.0]
        sc = self.sc
        n_ = int(round(reach / 0.1))
        corners = np.array([(u, v) for u in (-half_l, 0.0, half_l) for v in (-half_d, half_d)])
        for k in [0] + list(range(1, n_ + 1)) + [-q for q in range(1, n_ + 1)]:
            cx, cy = x - out[0] * 0.1 * k, y - out[1] * 0.1 * k
            pts = np.array([cx, cy])[None, :] + corners[:, :1] * t[None, :] + corners[:, 1:] * out[None, :]
            i, o, along = self.surface.station_offset(pts[:, 0], pts[:, 1])
            if np.any((np.abs(along) < 3.0) & (np.abs(o) - sc.half[i] < road_clear)):
                continue                                  # in or too near the carriageway
            ok = True
            for d in segs:
                for a, b in zip(d[:-1], d[1:]):
                    m = max(2, int(np.hypot(*(b - a)) / 0.1) + 1)
                    q = a[None, :] + (b - a)[None, :] * np.linspace(0, 1, m)[:, None] - np.array([cx, cy])[None, :]
                    u, v = np.abs(q @ t), np.abs(q @ out)
                    if np.any((u < half_l + clear) & (v < half_d + clear)):
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                return cx, cy, 0.1 * k
        return None

    @staticmethod
    def _wb_row(cfg, a, b, sd):
        """wrapped_blocks.by_row entry for the run a..b on side sd (T-056: Signpost's bale and block), or None. Only with
        race_day.mouth_fixes on (off = the run drawn as one wrapped-bale wall, as 0.37.0)."""
        import raceday
        if not raceday.mouth_fixes():
            return None
        for e in cfg.get("by_row") or []:
            if e.get("side", sd) in (sd, "B") and float(e["from_m"]) < b and float(e["to_m"]) > a:
                return e
        return None

    def _wrapped_blocks(self, d2, cfg, outs=None, stats=None):
        """race_day.survey_barriers.wrapped_blocks (review-v0.25.0 plan 4, the Nook 59,497-59,513 L): the row's things one
        by one along its run, as the 2023 onboard shows them at 1229.0 s: a white-wrapped block with grey diagonal wrap,
        black-wrapped round bales, and a block with a black chevron pointing on round the bend. They were one low bale_white
        wall, which read as a white stone wall. SEEN: what stands there and its order; ESTIMATED: sizes and gaps.
        enabled: false = the 0.25.0 wall. Returns the number of things placed."""
        d2 = np.asarray(d2, float)
        sa = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d2, axis=0), axis=1))]
        items = cfg.get("sequence") or ["white_block", "black_bale", "black_bale", "chevron_block"]
        size = {"white_block": float(cfg.get("block_length_m", 2.4)), "chevron_block": float(cfg.get("chevron_length_m", 2.0)),
                "black_bale": 1.2}
        need = sum(size.get(i_, 1.2) for i_ in items)
        gap = max(0.1, (sa[-1] - need) / max(len(items) - 1, 1)) if len(items) > 1 else 0.0
        gap = min(gap, float(cfg.get("max_gap_m", 2.5)))
        at = max(0.0, (sa[-1] - need - gap * (len(items) - 1)) / 2)
        n = 0
        for it in items:
            L = size.get(it, 1.2)
            mid = at + L / 2
            if mid > sa[-1]:
                break
            x, y = float(np.interp(mid, sa, d2[:, 0])), float(np.interp(mid, sa, d2[:, 1]))
            j = int(np.clip(np.searchsorted(sa, mid), 1, len(sa) - 1))
            t = d2[j] - d2[j - 1]
            t = t / max(float(np.linalg.norm(t)), 1e-9)
            dep = 1.2 if it == "black_bale" else float(cfg.get("block_depth_m", 1.0))
            if outs is not None and cfg.get("clear_of_panels_m") is not None:
                o = np.asarray(outs[min(j, len(outs) - 1)], float)
                got = self._clear_of_panels(x, y, t, o / max(float(np.linalg.norm(o)), 1e-9), L / 2, dep / 2,
                                            float(cfg["clear_of_panels_m"]), float(cfg.get("clear_reach_m", 1.5)))
                if got is None:
                    if stats is not None:
                        stats["wrapped_block_no_room"] = stats.get("wrapped_block_no_room", 0) + 1
                    at += L + gap
                    continue
                x, y, moved = got
                if moved and stats is not None:
                    key = "wrapped_block_moved_to_road_side" if moved > 0 else "wrapped_block_moved_behind_panels"
                    stats[key] = stats.get(key, 0) + 1
            z = float(self.surface(np.array([x]), np.array([y]))[0])
            if it == "black_bale":
                rb = cfg.get("round_bale") or {}
                sf.round_bale(self.lay, x, y, z, t, self.P, d=float(rb.get("diameter_m", 1.2)), length=L,
                              look=rb.get("look", "bale_black_wrap"), sides=int(rb.get("sides", 8)),
                              smooth=bool(rb.get("smooth", False)))
            else:
                sf.wrapped_block(self.lay, x, y, z, t, self.P, length=L, h=float(cfg.get("block_h_m", 1.0)),
                                 depth=float(cfg.get("block_depth_m", 1.0)),
                                 look="block_chevron" if it == "chevron_block" else "block_white_wrap")
            self.sc.__dict__.setdefault("edge_log", []).append(
                (np.array([[x - t[0] * L / 2, y - t[1] * L / 2], [x + t[0] * L / 2, y + t[1] * L / 2]]),
                 1.0, 1.0, "bale_white", "RaceDay", 0.0))
            n += 1
            at += L + gap
        return n

    def _board_run(self, sc, sb, spec, name, i, col, named):
        half = int(spec.get("length_m", sb.get("length_m", 40)) / 2 / self.step)
        i = int(np.clip(i + round(float(spec.get("shift_m", 0.0)) / self.step), 0, self.n - 1))   # along the road, as the film
        run = np.arange(max(0, i - half), min(self.n, i + half))
        across = bool(spec.get("across_mouths"))            # side roads closed on race days: boards run across them
        keep = (~self.block[run, col] | across) & ~sc.pit_rows[run]
        run = run[keep if named else keep & sc.lined[run, col]]
        if len(run) < 4:
            return
        side = 1.0 if col == 0 else -1.0
        every = max(1, int(round(2.0 / self.step)))
        for sub in np.split(run, np.where(np.diff(run) > 1)[0] + 1):
            if len(sub) < 4:
                continue
            k = sub[::every]
            o = sc.half[k] + np.where(self.block[k, col], 0.6,                  # across a mouth: 0.6 m off the edge
                                      np.maximum(np.array([self.boundary(int(j), col) for j in k]) - 0.35, 0.4))
            if spec.get("setback_m") is not None:          # a fixed setback from the road edge (the Creg's, up the bank)
                o = sc.half[k] + float(spec["setback_m"])
            dd = np.c_[sc.pe[k] + side * sc.le[k] * o, sc.pn[k] + side * sc.ln[k] * o]
            if sb.get("boards"):                    # rigid barrier boards, one colour per corner (film 2025)
                look = spec.get("look") or (sb.get("colours") or {}).get(name, sb.get("default_colour", "board_red"))
                sc._wall(self.lay, dd, spec.get("height_m", sb.get("height_m", 1.0)), 0.12, look, self.surface, self.P, kind="RaceDay")
            else:
                sc._wall(self.lay, dd, 0.9, 0.5, "straw", self.surface, self.P, kind="RaceDay")
        self.log("corner_boards_run" if sb.get("boards") else "corner_bales", i, col, "rule", name)
        print(f"corner boards: {name} {'LR'[col]} {len(run) * self.step:.0f} m")

    # ------------------------------------------------------------------ woodland depth
    def _card_zone_mask(self, zones, e, n, d0, i0, near_reach):
        """True for points (east, north; d0, i0 their distance from and row on the centre line) inside one of
        scenery.far_tree_cards.zones: from_m-to_m (lap stations), side L, R or B, from near_reach out to reach_m."""
        sc = self.sc
        i0 = np.clip(np.asarray(i0, int), 0, len(sc.st) - 1)
        s = sc.st[i0]
        left = (np.asarray(e) - sc.pe[i0]) * sc.le[i0] + (np.asarray(n) - sc.pn[i0]) * sc.ln[i0] >= 0
        out = np.zeros(len(s), bool)
        for z_ in zones:
            m = (s >= float(z_["from_m"])) & (s <= float(z_["to_m"])) & (d0 > near_reach) & (d0 < float(z_.get("reach_m", 200.0)))
            sd = z_.get("side", "B")
            if sd == "L":
                m &= left
            elif sd == "R":
                m &= ~left
            out |= m
        return out

    def woodland(self):
        sc, c = self.sc, self.c["woodland"]
        dense = getattr(sc, "_canopy_dense", None)
        if dense is None:
            return
        H, T, res = dense["H"], dense["T"], dense["res"]
        from trees import crown_cards, shrub_cards
        from styles import SPECIES, choose_species
        near_reach = sc.c["woods_reach_m"]
        ftc = sc.c.get("far_tree_cards") or {}
        on = bool(ftc.get("enabled", False))
        if on and ftc.get("from_trees", True) and sc.stats.get("trees_kept_within_m") is not None:
            # far-slab fix (14 Dec): the lap's max_trees cut stops the single trees at about 79 m from the edge
            # (build_info trees_kept_within_m), but the cards started at woods_reach_m (120 m from the centre line), so
            # a band 80-120 m off the road was bare ground in front of the far shells (Governor's Bridge, Braddan, Glen
            # Helen in the 0.23.0 renders). The cards now start where the single trees really stop.
            near_reach = min(near_reach, float(sc.stats["trees_kept_within_m"]) + float(ftc.get("edge_to_centre_m", 3.5)))
        zones = [z_ for z_ in (ftc.get("zones") or []) if on and z_.get("enabled", True)]

        def pick(spacing, min_h=None):
            b_ = max(2, int(round(spacing / res)))
            hh_, ww_ = (H.shape[0] // b_) * b_, (H.shape[1] // b_) * b_
            blocks = H[:hh_, :ww_].reshape(hh_ // b_, b_, ww_ // b_, b_).transpose(0, 2, 1, 3).reshape(hh_ // b_, ww_ // b_, b_ * b_)
            arg = blocks.argmax(axis=2)
            bi, bj = np.where(blocks.max(axis=2) >= (sc.c["canopy_tree_min_m"] + 1.0 if min_h is None else float(min_h)))
            rr_, cc_ = bi * b_ + arg[bi, bj] // b_, bj * b_ + arg[bi, bj] % b_
            return T.c + (cc_ + 0.5) * res, T.f - (rr_ + 0.5) * res, np.clip(H[rr_, cc_], 5.0, 32.0)
        e, n, h = pick(c["far_spacing_m"])
        # distance from the road (coarse first, by the centreline tree)
        d0, i0 = self.surface.tree.query(np.c_[e, n])
        keep = (d0 > near_reach) & (d0 < c["far_reach_m"])
        if zones:
            # woodland the films show near the road (far_tree_cards.zones, by lap station and side): cards out to the
            # zone's reach_m, closer set (spacing_m), where horizon.py leaves out the far shells (FarWoods, FarHedges),
            # whose flat flanks read as dark slabs there
            zm = self._card_zone_mask(zones, e, n, d0, i0, near_reach)
            keep &= ~zm                                      # the zone's own (closer) cards replace these
            # down to the far woods' own threshold (horizon.woods_min_m, 5 m), so no cleared shell cell is left bare
            z_e, z_n, z_h = pick(float(ftc.get("zone_spacing_m", 10.0)), ftc.get("zone_min_m", 5.0))
            z_d, z_i = self.surface.tree.query(np.c_[z_e, z_n])
            zk = self._card_zone_mask(zones, z_e, z_n, z_d, z_i, near_reach)
            sc.stats["trees_far_zone"] = int(zk.sum())
            e, n, h, d0, i0 = (np.r_[e[keep], z_e[zk]], np.r_[n[keep], z_n[zk]], np.r_[h[keep], z_h[zk]],
                               np.r_[d0[keep], z_d[zk]], np.r_[i0[keep], z_i[zk]])
            keep = np.ones(len(e), bool)
        e, n, h, i0 = e[keep], n[keep], h[keep], i0[keep]
        if self.btree is not None and len(e):
            hit = self.btree.query(shapely.points(e, n), predicate="within")
            m = np.ones(len(e), bool)
            m[hit[0]] = False
            e, n, h, i0 = e[m], n[m], h[m], i0[m]
        if len(e) > c["max_far_trees"]:
            order = np.argsort(self.surface.tree.query(np.c_[e, n])[0])[:c["max_far_trees"]]
            e, n, h, i0 = e[order], n[order], h[order], i0[order]
        z = self.surface.terrain(e, n)
        # scenery.fill_rate.deep_crowns.far_cards (0.36): the far crown cards as two at right angles too (default off)
        dcr_ = (sc.c.get("fill_rate") or {}).get("deep_crowns") or {}
        far_n = int(dcr_.get("cards", 2)) if (dcr_.get("enabled", False) and dcr_.get("far_cards", True)) else 3
        for x, y, zz, hh, i in zip(e, n, z, h, i0):
            rr = rng_for(("far", round(float(x), 1), round(float(y), 1)))
            ctx = dict(height_m=float(hh), elev_m=float(zz), leaf_type=None, town=False, woodland=True, near_house=False,
                       flavour=sc.flavour(int(i)))
            spc = choose_species(rr, ctx)
            if spc == "cordyline":
                spc = "sycamore"
            sp = SPECIES[spc]
            rad = hh * sp["rad"] * rr.uniform(0.9, 1.15)
            cb = zz + hh * sp["base"]
            crown_cards(self.lay.mesh("TreesFar", "veg_crowns", x, y), None, self.P, rr, spc, x, y, zz, hh, rad, cb, zz + hh,
                        cards=far_n)
        sc.stats["trees_far"] = int(len(e))
        # understorey and woodland edge near the road: in dense canopy, bracken and saplings under the trees,
        # and a band of scrub where the wood meets the verge
        D, Tn = dense["D"], dense["T"]
        n_u = n_e = 0
        every = max(1, int(round(5.0 / self.step)))
        rr = np.random.default_rng(21)
        stable = sc.stable_woods() if hasattr(sc, "stable_woods") else False
        for i in range(0, self.n, every):
            if sc.pit_rows[i] or self.mountain[i]:
                continue
            for col, side in ((0, 1.0), (1, -1.0)):
                if self.block[i, col] or sc.pav[i, col] or self.town[i, col]:
                    continue
                if stable:
                    # T-065 (scenery.stable_woods): each station and side its own numbers, by its row number (row_keys),
                    # so the understorey, saplings and edge scrub here do not move when anything before them changes
                    rr = rng_for(("understorey", int(sc.row_keys()[i]), col))
                for beyond in (rr.uniform(4, 12), rr.uniform(12, c["understorey_reach_m"])):
                    o = side * (sc.half[i] + beyond)
                    x, y = sc.pe[i] + sc.le[i] * o, sc.pn[i] + sc.ln[i] * o
                    col_ = int((x - Tn.c) / res)
                    row_ = int((Tn.f - y) / res)
                    if not (0 <= row_ < D.shape[0] and 0 <= col_ < D.shape[1]) or D[row_, col_] < 0.55:
                        continue
                    if rr.random() > c["understorey_share"]:
                        continue
                    z = float(self.surface(x, y)[0])
                    h_, r_ = rr.uniform(0.6, 1.1), rr.uniform(0.6, 1.2)
                    mesh = self.lay.mesh("Shrubs", "veg_shrubs", x, y) if self.keepout_clear(x, y, z, r_) else sc_mod_Mesh()
                    shrub_cards(mesh, self.P, rr, "bracken", x, y, z, h_, r_)
                    n_u += 1
                    if rr.random() < 0.3:                   # holly / hawthorn sapling
                        sc._tree(self.lay, x + rr.uniform(-2, 2), y + rr.uniform(-2, 2), z, self.P,
                                 float(rr.uniform(2.5, 4.5)), None, "hawthorn" if rr.random() < 0.6 else "beech")
                        n_u += 1
                # edge scrub: first metres beyond the boundary, where the wood starts within 8 m
                o = side * (sc.half[i] + self.boundary(i, col) + rr.uniform(0.8, 2.5))
                x, y = sc.pe[i] + sc.le[i] * o, sc.pn[i] + sc.ln[i] * o
                col_, row_ = int((x - Tn.c) / res), int((Tn.f - y) / res)
                if 0 <= row_ < D.shape[0] and 0 <= col_ < D.shape[1] and D[row_, col_] > 0.45 and rr.random() < c["edge_shrub_share"]:
                    z = float(self.surface(x, y)[0])
                    lk_ = "bracken" if rr.random() < 0.5 else "gorse"
                    h_, r_ = rr.uniform(0.7, 1.4), rr.uniform(0.7, 1.3)
                    # T-105 slice 4: not inside a race barrier (keepout); drawn into a throwaway, so the numbers run on
                    mesh = self.lay.mesh("Shrubs", "veg_shrubs", x, y) if self.keepout_clear(x, y, z, r_) else sc_mod_Mesh()
                    shrub_cards(mesh, self.P, rr, lk_, x, y, z, h_, r_)
                    n_e += 1
        sc.stats["woodland_understorey"] = n_u
        sc.stats["woodland_edge_scrub"] = n_e


_MATS_KNOWN = []


def _materials_known():
    """The material names config/materials.yaml defines with its texture_budget items applied (T-129: a row's `mat`
    is used only when its material exists, so turning texture_budget.items.air_fence_print_t129 off leaves the plain
    air_fence cushion, never a material with no texture)."""
    if not _MATS_KNOWN:
        try:
            import texbudget
            _MATS_KNOWN.append(set((texbudget.load().get("materials") or {}).keys()))
        except Exception:
            _MATS_KNOWN.append(set())
    return _MATS_KNOWN[0]


def sc_mod_Mesh():
    """A throwaway mesh (T-105 slice 4: a shrub the keep-out leaves out still draws its numbers)."""
    from scenery import Mesh
    return Mesh()


def _runs(mask):
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    return [r for r in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1) if len(r)]


def _runs_idx(run, keep):
    """Sub-runs of the index array `run` where keep is true."""
    out, cur = [], []
    for j, k in zip(run, keep):
        if k:
            cur.append(j)
        elif cur:
            out.append(np.array(cur))
            cur = []
    if cur:
        out.append(np.array(cur))
    return out
