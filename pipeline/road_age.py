"""Road age: what years of ordinary use leave on a well-kept public road. Not matched to the real road
(Chris, 8 Dec: "apply realistic age"), placed by rule from the map and the AI speed profile:

    covers     manhole covers in the carriageway (square and round, in a fresh surround) and the small
               square valve / stop-tap covers; every 35-70 m through villages, rarely in the country
    gullies    kerb-side drain grates on both sides through villages (built-up: Scenery.pav_area),
               every 90-180 m on one side in the country
    patches    saw-cut repairs in a little darker tarmac: wheel-track patches, long utility trenches near
               the edge, trenches across a lane
    seal       bitumen over-banding round most patches, sealed longitudinal joints near the centre line,
               and short meandering crack seals
               Patches and seals: none in villages, towns or on Glencrutchery Road (village_repairs: false;
               Chris, 12 Dec, review-v16u: the 2023 film shows clean, even road in Kirk Michael and Ramsey)
    rubber     braking marks into every heavy braking zone: where the AI speed model (aiw.speed_profile,
               the same one that sizes the bumps) slows by at least `rubber_min_drop_kph`. The zone runs
               from where braking starts to the turn-in, so its length is the real braking distance for the
               corner's radius and approach speed. Several cars' lines, each two wheels, on the outside
               of the road, lighter at the start and the end, darkest in the middle

All of it is thin geometry a few millimetres above the road (below the paint, except rubber, which lies
on the lines as it does on a real road), split at mesh rows and columns, in visual-only `RoadAge_*`
objects (no collision cost). The braking zones also give the road itself a surface with a little more
dry grip and less wet grip (material tarmac_rubbered, config/surfaces.yaml).

Every number is in `road_age` in config/track.yaml. build/<section>/road_age_items.csv lists each item.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

from markings import Paint, _clip

DEFAULTS = dict(
    enabled=True,
    seed=13,
    lift_m={"patch": 0.006, "seal": 0.007, "cover": 0.007, "rubber": 0.010},
    covers_village_m=[35, 70], covers_rural_m=[300, 700], round_share=0.35, valve_share=0.3,
    cover_m=0.62, round_m=0.78, valve_m=0.24,
    gullies_village_m=[25, 45], gullies_rural_m=[90, 180], gully_m=[0.46, 0.32],
    patches_per_km_village=7, patches_per_km_rural=3, patch_len_m=[1.2, 9.0], patch_width_m=[0.7, 2.6],
    trench_share=0.2, trench_len_m=[8, 40], cross_share=0.12, old_share=0.5,
    seal_round_patch=0.7, seal_m=0.09, joint_per_km=1.2, joint_len_m=[30, 220], cracks_per_km=6, crack_len_m=[2.5, 12],
    rubber_min_drop_kph=30, rubber_cars=2, rubber_tyre_m=0.24, rubber_track_m=1.55, rubber_outside_m=1.3,
    rubber_start=0.2, rubber_end=0.92, rubbered_surface=True, rubber_stride=3,
    # to the films (Chris, 12 Dec, approving docs/reviews/road-surface-v16s.md items 3-5); None = the old rules
    seal_zones_m=None, patches_per_km_rural_dated=None, cracks_per_km_dated=None, gullies_rural=True,
    no_covers_m=None, rubber_film_m=None, rubber_film_reach_m=[150, 60], fresh_joint_m=0.0,
    # Chris, 12 Dec ("Approved, remove the village repair marks"; review-v16u finding 3): False = no rule-placed
    # patches, trenches, crack or joint seals in built-up stretches (pav_area) or seal_zones_m; covers, gullies and
    # the fresh-surfacing joints stay
    village_repairs=True, no_repairs_m=None,
)


def film_zone_ok(st_a, st_b, cfg):
    """A braking zone from station st_a to st_b is kept where `rubber_film_m` lists a film-seen stretch that it
    meets (reach_m before / after the zone); every zone is kept when no list is given."""
    zs = cfg.get("rubber_film_m")
    if not zs:
        return True
    ra, rb = cfg.get("rubber_film_reach_m") or [150, 60]
    return any(st_a - ra <= b and st_b + rb >= a for a, b, *_ in zs)


def braking_zones(v, step, min_drop_kph=30.0):
    """(start row, apex row, drop km/h) for each heavy braking zone of a speed profile (m/s per row)."""
    n = len(v)
    w = max(3, int(60 / step))
    zones = []
    for i in range(n):
        lo, hi = max(0, i - w), min(n, i + w + 1)
        if v[i] > v[lo:hi].min() + 1e-9 or (i > 0 and v[i - 1] == v[i]):
            continue
        j = i
        while j > 0 and v[j - 1] > v[j] + 1e-6:
            j -= 1
        drop = (v[j] - v[i]) * 3.6
        if drop >= min_drop_kph and i - j >= 3:
            zones.append((j, i, drop))
    return zones


def rubbered_mask(v, step, cfg=None, st=None):
    c = {**DEFAULTS, **(cfg or {})}
    m = np.zeros(len(v), bool)
    if not c["enabled"] or not c["rubbered_surface"]:
        return m
    for a, b, _ in braking_zones(v, step, c["rubber_min_drop_kph"]):
        if st is not None and not film_zone_ok(float(st[a]), float(st[min(b, len(st) - 1)]), c):
            continue                       # the grip follows the marks: only where a film shows rubber
        L = b - a
        m[int(a + L * c["rubber_start"]):int(a + L * c["rubber_end"]) + 1] = True
    return m


def _runs(mask):
    """Index arrays of the runs of True in a boolean array."""
    idx = np.flatnonzero(mask)
    return np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1) if len(idx) else []


class RoadAge(Paint):
    def __init__(self, sc, lay, surface, P, cfg):
        super().__init__(sc, lay, surface, P, {"collide": False})
        self.a = {**DEFAULTS, **(cfg or {})}
        self.kind = "RoadAge"
        self.rng = np.random.default_rng(int(self.a["seed"]))
        self.rng_d = np.random.default_rng(int(self.a["seed"]) + 7919)   # dated stretches only: the rest stays as before
        self.items = []
        self.state, self.w_patch, self.w_seal = self.dated()
        sm = getattr(self.sc, "s_map", None)                  # data stations (the films' and the config's)
        st = np.asarray(self.sc.st if sm is None or len(sm) != self.n else sm, float)
        self.dst = st
        self.seal_ok = self.village().any(axis=1).copy()      # seals: villages, plus the listed stretches
        for a_, b_, *_ in self.a.get("seal_zones_m") or []:
            self.seal_ok |= (st >= a_) & (st <= b_)
        if not self.a.get("seal_zones_m"):
            self.seal_ok[:] = True                             # no list: the old rule, seals anywhere
        self.covers_off = np.zeros(self.n, bool)               # no covers or gullies off the kerbed road here
        for a_, b_, *_ in self.a.get("no_covers_m") or []:
            self.covers_off |= (st >= a_) & (st <= b_)
        self.no_repairs = np.zeros(self.n, bool)               # no rule repairs here (village_repairs: false)
        if not self.a.get("village_repairs", True):
            self.no_repairs = self.village().any(axis=1).copy()
            for a_, b_, *_ in (self.a.get("seal_zones_m") or []) + (self.a.get("no_repairs_m") or []):
                self.no_repairs |= (st >= a_) & (st <= b_)
        self.skipped = 0

    def blocked(self, f0, f1):
        """An item from row f0 to f1 touches a stretch with no rule repairs (counted in self.skipped). Asked after
        every random draw for the item, so the items elsewhere keep their places."""
        i0, i1 = int(np.clip(min(f0, f1), 0, self.n - 1)), int(np.clip(max(f0, f1), 0, self.n - 1))
        if self.no_repairs[i0:i1 + 1].any():
            self.skipped += 1
            return True
        return False

    def dated(self):
        """Per road row: the 2025 state from data/road_resurfaced.csv (road_age.resurfaced), and weights on
        the density of repair patches and of seals there (fresh 0: no patches or seal lines). Rows outside
        every dated stretch keep weight 1 (the rule-based wear)."""
        rcfg = self.a.get("resurfaced") or {}
        state = np.array([""] * self.n, dtype=object)
        wp, ws = np.ones(self.n), np.ones(self.n)
        path = Path(__file__).resolve().parents[1] / rcfg.get("file", "data/road_resurfaced.csv")
        if not rcfg.get("enabled", True) or not path.exists():
            return state, wp, ws
        weights = rcfg.get("weights") or {}
        st = np.asarray(self.sc.st, float)
        lap = float(st[-1] - st[0] + self.step)
        for r in csv.DictReader(path.open()):
            a_, b_ = float(r["from_m"]), float(r["to_m"])
            w = weights.get(r["state"], [1.0, 1.0])
            s_ = np.mod(st - st[0], lap) + st[0]
            sel = (s_ >= a_) & (s_ <= b_)
            state[sel] = r["state"]
            wp[sel], ws[sel] = float(w[0]), float(w[1])
        return state, wp, ws

    def keep(self, f0, f1, w):
        """Whether an item from row f0 to f1, drawn by the rule, is kept on the dated road: never if any row it
        covers is weighted 0 (fresh), else with probability min(w, 1) at its start (separate stream rng_d)."""
        i0, i1 = int(np.clip(min(f0, f1), 0, self.n - 1)), int(np.clip(max(f0, f1), 0, self.n - 1))
        if (w[i0:i1 + 1] <= 0).any():
            return False
        wi = w[i0]
        return wi >= 1 or self.rng_d.random() < wi

    def extra(self, w, per_row):
        """Extra rows where the dated weight is over 1: (w - 1) times the rule's density per_row, from rng_d."""
        x = np.clip(w - 1, 0, None) * per_row
        if x.sum() <= 0:
            return []
        n = self.rng_d.poisson(x.sum())
        return list(self.rng_d.choice(self.n, n, p=x / x.sum()))

    # ------------------------------------------------------------------ geometry with UVs
    def upoly(self, mat, pts, lift, uvf, cut=True):
        """Paint.poly with a lift and UVs: uvf(row, offset) -> (u, v). cut=False: one piece, not split at
        mesh rows and columns (for long thin chords on smooth road)."""
        pts = [(float(a), float(b)) for a, b in pts]
        f0, f1 = min(p[0] for p in pts), max(p[0] for p in pts)
        if f1 < 0 or f0 > self.n - 1:
            return
        old = self.c["lift_m"]
        self.c["lift_m"] = lift
        if not cut:
            k0 = min(max(int(f0), 0), self.n - 1)
            m = self.lay.mesh(self.kind, mat, self.sc.pe[k0], self.sc.pn[k0])
            v = [self.pt(*p) for p in pts]
            uv = [uvf(*p) for p in pts]
            for j in range(1, len(v) - 1):
                m.face([v[0], v[j], v[j + 1]], np.array([0, 0, 1.0]), [uv[0], uv[j], uv[j + 1]])
            self.c["lift_m"] = old
            return
        for k in range(max(0, int(math.floor(f0))), min(self.n - 1, int(math.ceil(f1)))):
            piece = _clip(_clip(pts, 0, k, True), 0, k + 1, False)
            if len(piece) < 3:
                continue
            h = self.half(k + 0.5)
            o_lo, o_hi = min(q[1] for q in piece), max(q[1] for q in piece)
            cuts = [-1e9] + [u * h for u in self.unit if o_lo + 0.08 < u * h < o_hi - 0.08] + [1e9]
            for lo, hi in zip(cuts, cuts[1:]):
                cell = _clip(_clip(piece, 1, lo, True), 1, hi, False)
                if len(cell) < 3:
                    continue
                k0 = min(max(int(cell[0][0]), 0), self.n - 1)
                m = self.lay.mesh(self.kind, mat, self.sc.pe[k0], self.sc.pn[k0])
                v = [self.pt(*p) for p in cell]
                uv = [uvf(*p) for p in cell]
                for j in range(1, len(v) - 1):
                    m.face([v[0], v[j], v[j + 1]], np.array([0, 0, 1.0]), [uv[0], uv[j], uv[j + 1]])
        self.c["lift_m"] = old

    def rect(self, mat, f_c, o_c, along_m, across_m, lift, uvf=None, cell=None, cells=4):
        fa, fb = f_c - along_m / 2 / self.step, f_c + along_m / 2 / self.step
        oa, ob = o_c - across_m / 2, o_c + across_m / 2
        if uvf is None:
            def uvf(f, o, fa=fa, fb=fb, oa=oa, ob=ob):
                u = (cell + 0.04 + 0.92 * (f - fa) / (fb - fa)) / cells
                return u, 0.04 + 0.92 * (o - oa) / (ob - oa)
        self.upoly(mat, [(fa, oa), (fa, ob), (fb, ob), (fb, oa)], lift, uvf)

    def strip(self, mat, f0, f1, lo, hi, lift, tile_m=2.0, stride=1):
        """Band along the road (lo, hi: offsets or functions of the row), UVs in tiles: u along, v across.
        stride > 1: one piece per `stride` rows (chords; fine on a smooth road, keeps rubber light)."""
        lo_f = lo if callable(lo) else (lambda f, v=lo: v)
        hi_f = hi if callable(hi) else (lambda f, v=hi: v)
        f0, f1 = max(f0, 0.0), min(f1, self.n - 1.0)
        st = self.step

        def uvf(f, o):
            return f * st / tile_m % 256, o / tile_m
        cuts = [f0] + list(range(int(math.floor(f0)) + 1, int(math.ceil(f1)), max(1, int(stride)))) + [f1]
        for a, b in zip(cuts, cuts[1:]):
            if b - a > 1e-6:
                self.upoly(mat, [(a, lo_f(a)), (a, hi_f(a)), (b, hi_f(b)), (b, lo_f(b))], lift, uvf, cut=stride <= 1)

    # ------------------------------------------------------------------ items
    def village(self):
        pav = getattr(self.sc, "pav_area_road", getattr(self.sc, "pav_area", None))   # T-011 part 3: as lap 0.40.8
        return np.zeros((self.n, 2), bool) if pav is None else pav

    def spaced(self, mask, gap_m):
        """Rows along `mask` (bool per row) at random gaps between gap_m[0] and gap_m[1]."""
        out, f = [], float(self.rng.uniform(0, gap_m[1]) / self.step)
        while f < self.n - 1:
            if mask[int(f)]:
                out.append(f)
            f += self.rng.uniform(*gap_m) / self.step
        return out

    def covers(self):
        a, L = self.a, self.a["lift_m"]["cover"]
        vil = self.village().any(axis=1)
        rows = self.spaced(vil, a["covers_village_m"]) + self.spaced(~vil & ~self.covers_off, a["covers_rural_m"])
        for f in rows:
            h = self.half(f)
            o = self.rng.choice([-1, 1]) * self.rng.uniform(0.6, max(h - 1.0, 0.8))
            r = self.rng.random()
            if r < a["valve_share"]:
                self.rect("age_covers", f, h * self.rng.choice([-1, 1]) * self.rng.uniform(0.55, 0.9), a["valve_m"], a["valve_m"], L, cell=3)
                self.items.append(("valve_cover", f))
            elif r < a["valve_share"] + a["round_share"] * (1 - a["valve_share"]):
                self.rect("age_covers", f, o, a["round_m"], a["round_m"], L, cell=1)
                self.items.append(("manhole_round", f))
            else:
                self.rect("age_covers", f, o, a["cover_m"], a["cover_m"], L, cell=0)
                self.items.append(("manhole", f))
        return len(rows)

    def gullies(self):
        a, L = self.a, self.a["lift_m"]["cover"]
        vil = self.village()
        jn = np.asarray(self.sc.junctions()) if hasattr(self.sc, "junctions") else np.zeros((self.n, 2), bool)
        if jn.ndim == 1:
            jn = np.repeat(jn[:, None], 2, axis=1)
        n = 0
        for side in (0, 1):                     # 0 left, 1 right
            rows = self.spaced(vil[:, side] & ~jn[:, side], a["gullies_village_m"])
            rural = [f for f in self.spaced(~vil[:, side] & ~jn[:, side] & ~self.covers_off, a["gullies_rural_m"]) if self.rng.random() < 0.5]   # one side in the country
            rows += rural if a.get("gullies_rural", True) else []      # no kerb to drain into: none (films, review road-surface-v16s)
            for f in rows:
                h = self.half(f)
                sgn = 1 if side == 0 else -1
                gl, gw = a["gully_m"]
                self.rect("age_covers", f, sgn * (h - gw / 2 - 0.02), gl, gw, L, cell=2)
                self.items.append(("gully", f))
                n += 1
        return n

    def patches(self):
        a, rng = self.a, self.rng
        vil = self.village().any(axis=1)
        km = self.n * self.step / 1000
        n_v = rng.poisson(a["patches_per_km_village"] * km * vil.mean())
        n_r = rng.poisson(a["patches_per_km_rural"] * km * (1 - vil.mean()))
        rows = list(rng.choice(np.nonzero(vil)[0], n_v)) if vil.any() else []
        rows += list(rng.choice(np.nonzero(~vil)[0], n_r)) if (~vil).any() else []
        n = sum(self.patch(f, rng, True) for f in rows)     # the rule's patches, the same stream as before v16b
        rur_d = a["patches_per_km_rural_dated"] if a.get("patches_per_km_rural_dated") is not None else a["patches_per_km_rural"]
        per_row = np.where(vil, a["patches_per_km_village"], rur_d) * self.step / 1000
        n += sum(self.patch(f, self.rng_d, False) for f in self.extra(self.w_patch, per_row))
        return n

    def patch(self, f, rng, ruled):
        a = self.a
        L, Ls = a["lift_m"]["patch"], a["lift_m"]["seal"]
        f = float(f) + rng.random()
        h = self.half(f)
        mat = "age_patch_old" if rng.random() < a["old_share"] else "age_patch_new"
        r = rng.random()
        if r < a["trench_share"]:                      # utility trench along the road near one edge
            ln, w = rng.uniform(*a["trench_len_m"]), rng.uniform(0.5, 0.9)
            o = rng.choice([-1, 1]) * (h - rng.uniform(0.4, 1.4) - w / 2)
            kind = "trench"
        elif r < a["trench_share"] + a["cross_share"]:   # trench across one lane
            ln, w = rng.uniform(0.6, 1.0), h * rng.uniform(0.8, 1.0)
            o = rng.choice([-1, 1]) * w / 2
            kind = "cross_trench"
        else:                                          # wheel-track patch
            ln, w = rng.uniform(*a["patch_len_m"]), rng.uniform(*a["patch_width_m"])
            o = rng.choice([-1, 1]) * rng.uniform(w / 2, max(h - w / 2, w / 2))
            kind = "patch"
        fa, fb = f - ln / 2 / self.step, f + ln / 2 / self.step
        sealed = rng.random() < a["seal_round_patch"]
        if ruled and not self.keep(fa, fb, self.w_patch):
            return 0
        if self.blocked(fa, fb):
            return 0
        self.strip(mat, fa, fb, o - w / 2, o + w / 2, L)
        if sealed:                                     # over-banding round the saw cut
            s = a["seal_m"]
            for e_ in (o - w / 2, o + w / 2):
                self.strip("age_seal", fa - s / 2 / self.step, fb + s / 2 / self.step, e_ - s / 2, e_ + s / 2, Ls, 1.0)
            for f_ in (fa, fb):
                self.strip("age_seal", f_ - s / 2 / self.step, f_ + s / 2 / self.step, o - w / 2 - s / 2, o + w / 2 + s / 2, Ls, 1.0)
        self.items.append((kind, f))
        return 1

    def seals(self):
        a, rng = self.a, self.rng
        km = self.n * self.step / 1000
        n = 0                                     # draw order as before v16b, so the undated road is unchanged
        for _ in range(rng.poisson(a["joint_per_km"] * km)):
            f = rng.uniform(0, self.n - 1)
            n += self.joint(f, rng, True) if self.seal_ok[int(f)] else 0
        for _ in range(rng.poisson(a["cracks_per_km"] * km)):
            f = rng.uniform(0, self.n - 1)
            n += self.crack(f, rng, True) if self.seal_ok[int(f)] else 0
        crk_d = a["cracks_per_km_dated"] if a.get("cracks_per_km_dated") is not None else a["cracks_per_km"]
        n += sum(self.joint(float(f) + self.rng_d.random(), self.rng_d, False)
                 for f in self.extra(self.w_seal, np.full(self.n, a["joint_per_km"] * self.step / 1000)))
        n += sum(self.crack(float(f) + self.rng_d.random(), self.rng_d, False)
                 for f in self.extra(self.w_seal, np.full(self.n, crk_d * self.step / 1000)))
        return n

    def joint(self, f, rng, ruled):
        """Longitudinal joint seal, just off the centre line."""
        a = self.a
        Ls, s = a["lift_m"]["seal"], a["seal_m"]
        ln = rng.uniform(*a["joint_len_m"]) / self.step
        o0 = rng.choice([-1, 1]) * rng.uniform(0.35, 0.6)
        ph = rng.uniform(0, 6.3)
        if ruled and not self.keep(f, f + ln, self.w_seal):
            return 0
        if self.blocked(f, f + ln):
            return 0
        wig = lambda f_, o0=o0, ph=ph: o0 + 0.05 * math.sin(f_ * self.step / 3.1 + ph)   # noqa: E731
        self.strip("age_seal", f, f + ln, lambda f_, w=wig: w(f_) - s / 2, lambda f_, w=wig: w(f_) + s / 2, Ls, 1.0)
        self.items.append(("joint_seal", f))
        return 1

    def fresh_joints(self):
        """A sealed transverse joint across the whole road at each end of a stretch of fresh surfacing (tarmac_fresh:
        data/road_events.csv fresh_surface): the saw-cut where the new mat meets the old, sealed with a band of bitumen,
        as the onboard films show where a resurfacing run ends (review-v16t 4.1: the Hairpin to Waterworks test
        stretch, 39,340 and 39,860, met the old road in a bare change of material). SEEN: that such joints are sealed;
        ESTIMATED: the band's width (fresh_joint_m) and that it runs square across."""
        rs = getattr(self.sc, "road_surface", None)
        w = float(self.a.get("fresh_joint_m", 0.0) or 0.0)
        if rs is None or w <= 0 or len(rs) != self.n:
            return 0
        fresh = np.asarray(rs) == "tarmac_fresh"
        n = 0
        for run in _runs(fresh):
            for f in {int(run[0]), int(run[-1]) + 1} - {0, self.n}:   # where the run meets old road (not a section's end)
                f = float(min(f, self.n - 1))
                h = self.half(f)
                self.strip("age_seal_joint", f - w / 2 / self.step, f + w / 2 / self.step, -h + 0.05, h - 0.05,
                           self.a["lift_m"]["seal"], 1.0)
                self.items.append(("joint_seal_across", f))
                n += 1
        return n

    def crack(self, f, rng, ruled):
        """Meandering crack seal."""
        a = self.a
        Ls, s = a["lift_m"]["seal"], a["seal_m"]
        ln = rng.uniform(*a["crack_len_m"]) / self.step
        h = self.half(f)
        o0 = rng.uniform(-h + 0.6, h - 0.6)
        k1, k2, p1, p2 = rng.uniform(0.3, 0.9), rng.uniform(1.2, 2.5), rng.uniform(0, 6.3), rng.uniform(0, 6.3)
        drift = rng.uniform(-0.15, 0.15)
        if ruled and not self.keep(f, f + ln, self.w_seal):
            return 0
        if self.blocked(f, f + ln):
            return 0
        wig = lambda f_, o0=o0, f0=f: o0 + drift * (f_ - f0) * self.step + 0.3 * math.sin((f_ - f0) * self.step * k1 + p1) + 0.08 * math.sin((f_ - f0) * self.step * k2 + p2)   # noqa: E731
        sw = s * 0.8
        self.strip("age_seal", f, f + ln, lambda f_, w=wig: w(f_) - sw / 2, lambda f_, w=wig: w(f_) + sw / 2, Ls, 1.0)
        self.items.append(("crack_seal", f))
        return 1

    def rubber(self, v):
        """Braking marks into each heavy braking zone (v: speed in m/s per row)."""
        a, rng = self.a, self.rng
        L = a["lift_m"]["rubber"]
        zones = braking_zones(v, self.step, a["rubber_min_drop_kph"])
        tyre, track = a["rubber_tyre_m"], a["rubber_track_m"]
        st = self.dst
        zones = [z for z in zones if film_zone_ok(float(st[z[0]]), float(st[min(z[1], self.n - 1)]), a)]
        for z0, z1, drop in zones:
            Lz = z1 - z0
            apex_turn = float(np.sign(self.curv[min(z1, self.n - 1)]) or 1.0)   # + = left-hander
            fs, fe = z0 + Lz * a["rubber_start"], z0 + Lz * a["rubber_end"]
            cars = max(2, int(round(a["rubber_cars"] * min(drop / 60.0, 1.5))))
            for c in range(cars):
                f_a = fs + rng.uniform(-0.08, 0.12) * Lz
                f_b = fe - rng.uniform(0.0, 0.12) * Lz
                jit = rng.uniform(-0.45, 0.45)
                # outside of the corner (a left-hander's outside is the driver's right = negative offset)

                def centre(f_, jit=jit, f_a=f_a, f_b=f_b):
                    h = self.half(f_)
                    t = min(max((f_ - f_a) / max(f_b - f_a, 1e-6), 0.0), 1.0)
                    out = -apex_turn * (h - a["rubber_outside_m"] - track / 2 + jit)
                    return out * (1 - 0.35 * max(t - 0.7, 0) / 0.3)          # drifting in at the turn-in
                thirds = [f_a, f_a + (f_b - f_a) * 0.25, f_a + (f_b - f_a) * 0.75, f_b]
                for k, mat in enumerate(("age_rubber_light", "age_rubber_dark", "age_rubber_light")):
                    for side in (-1, 1):
                        lo = lambda f_, s_=side: centre(f_) + s_ * track / 2 - tyre / 2   # noqa: E731
                        hi = lambda f_, s_=side: centre(f_) + s_ * track / 2 + tyre / 2   # noqa: E731
                        self.strip(mat, thirds[k], thirds[k + 1], lo, hi, L, 2.0, a["rubber_stride"])
            self.items.append(("rubber", float(z0), float(z1), round(drop)))
        return zones

    def build(self, v):
        if not self.a["enabled"]:
            return {}
        st = {"covers": self.covers(), "gullies": self.gullies(), "patches": self.patches(), "seals": self.seals(),
              "fresh_joints": self.fresh_joints(), "repairs_skipped_built_up": self.skipped}
        zones = self.rubber(v) if v is not None else []
        st["braking_zones"] = len(zones)
        return st

    def write_log(self, path: Path, s_map=None):
        with path.open("w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["item", "station_m", "end_station_m", "speed_drop_kph", "basis"])
            for it in self.items:
                s0 = float(np.interp(it[1], np.arange(self.n), self.sc.st))
                s1 = float(np.interp(it[2], np.arange(self.n), self.sc.st)) if len(it) > 2 else ""
                st_ = self.state[min(int(it[1]), self.n - 1)]
                basis = ("AI speed model" if it[0] == "rubber" else
                         "end of fresh surfacing (data/road_events.csv fresh_surface); sealed joint seen in the films, width estimated"
                         if it[0] == "joint_seal_across" else
                         f"rule, weighted for a {st_} 2025 surface (data/road_resurfaced.csv)" if st_ else
                         "rule (not matched to the real road)")
                wr.writerow([it[0], f"{s0:.0f}", f"{s1:.0f}" if s1 != "" else "", it[3] if len(it) > 3 else "", basis])
