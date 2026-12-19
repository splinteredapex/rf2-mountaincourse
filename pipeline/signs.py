"""Road signs along the course: where they stand, which face, how big, how high, which way they face.

Called by scenery.Scenery.build after the furniture. Faces come from pipeline/sign_faces.py (our own
drawings of TSRGD 2016 designs) packed into one cut-out atlas (material `road_signs`), and every
plate, back and post is drawn in that one material in a `Signs` object per chunk, so the whole lap's
signs cost a few hundred triangles per view and one draw call per chunk in range.

Sources, in order of trust (each sign's basis is written to build/<section>/signs.csv):
  seen       data/signs_manual.csv rows from the films and the 2008 circuit guide; film rows in
             data/roadside_reference.csv (chevrons, the Bungalow tram crossing)
  mapped     OpenStreetMap via Overture: speed limits (segments), give-way and stop points, zebra
             crossings, bus stops, traffic signals, side roads and their names (with the Manx
             names), route numbers, schools, village and town names (divisions), milestones
  estimated  rules from the Traffic Signs Manual: bend and junction warnings by radius and speed,
             sign distances and sizes by speed, direction-sign destinations, the course's boards
Knobs: config/signs.yaml. Hand additions: data/signs_manual.csv (face `drop`: remove the rule-made signs for that
side and traffic within size_mm metres, where the films show none).
Not collidable: the posts are thin and in reality yield; the car passes through rather than
stopping dead (the Signs kind is in neither scenery.COLLIDE nor rf2_files.SOLID).
"""
from __future__ import annotations
import csv
import math
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import yaml

from sign_faces import Faces, DIAGRAM, SHAPE, text_width_m, map_sign_layout, stack_layout, parse_stack, HEAVY, AMBER, BLACK, WHITE

DISC_KINDS = {k for k, v in SHAPE.items() if v == "disc"}

# How far beyond the road edge a data/direction_sign_audit.csv row's posts stand, by its mount (else the verge default):
# behind_wall = on the bank behind a low roadside wall (Braddan 2,456 m L, Street View 2017: the posts about 1.5 m
# behind the wall; ESTIMATED)
MOUNT_OFF = {"behind_wall": 2.0}

KIND = "Signs"
MATERIAL = "road_signs"
ROOT = Path(__file__).resolve().parents[1]


def load_cfg(root: Path = ROOT):
    p = root / "config/signs.yaml"
    return yaml.safe_load(p.read_text()) if p.exists() else {"enabled": False}


def _speed_key(table, mph):
    ks = sorted(int(k) for k in table)
    k = min(ks, key=lambda k_: abs(k_ - mph))
    return table[k] if k in table else table[str(k)]


def _names(r):
    """(English name, Manx name or '') of an Overture feature."""
    n = r.get("names") or {}
    en = n.get("primary") or ""
    gv = ""
    for lang, val in (n.get("common") or []):
        if lang == "gv":
            gv = val
        if lang == "en" and val:
            en = val
    return en, ("" if gv == en else gv)


class Signs:
    def __init__(self, sc, surface, P, out: Path, cfg=None):
        self.sc, self.surface, self.P, self.out = sc, surface, P, out
        self.c = cfg or load_cfg(sc.root)
        self.n = len(sc.st)
        self.step = float(np.median(np.diff(sc.st)))
        self.faces = Faces(px_per_m=int(self.c.get("px_per_m", 220)))
        self.recs: list[dict] = []
        self.stats: dict[str, int] = {}
        self.in_road: list = []
        self.log_extra: list = []
        self.extra_posts: list = []          # posts drawn outside self.recs (TT corner boards): (i, side, xy, z, plate foot)
        s_map = getattr(sc, "s_map", None)
        self.s_map = sc.st if s_map is None else s_map
        self.to_new = getattr(sc, "to_new", None)
        hd = np.unwrap(np.arctan2(sc.tn, sc.te))
        k = np.gradient(hd, sc.st)
        w = max(3, int(20 / self.step))
        self.curv = np.convolve(k, np.ones(w) / w, mode="same")        # + = turning left
        self.hd = hd

    # ------------------------------------------------------------------ helpers
    def row_of(self, station_v1):
        """Row of a station given on the first trace (data/*.csv), via the build's remap."""
        m = float(self.to_new(np.array([station_v1]))[0]) if self.to_new is not None else station_v1
        if not np.isfinite(m):
            return None
        i = int(np.argmin(np.abs(self.s_map - m)))
        if abs(float(self.s_map[i]) - m) > 5.0:              # a section build: the station is outside it
            return None
        return i

    def rows_ahead(self, i, metres):
        return (i + int(round(metres / self.step))) % self.n

    def mph_at(self, i):
        v = self.mph[i % self.n]
        return 60.0 if not np.isfinite(v) or v <= 0 else float(v)

    def urban(self, i):
        return self.mph_at(i) <= 30

    def glyph_kw(self, symbol):
        """{"glyph": "uk"} for the bend symbols when config signs.yaml warning_glyphs is uk (T-075: the UK 512 / 513
        designs, no arrowhead; sign_faces.UK_GLYPHS), else {} (the 0.39.1 face, same atlas key)."""
        from sign_faces import UK_GLYPHS
        return {"glyph": "uk"} if str(self.c.get("warning_glyphs", "")) == "uk" and symbol in UK_GLYPHS else {}

    def warn_face(self, symbol, mph):
        h = _speed_key(self.c["warning_mm"], mph) / 1000
        return self.faces.add("warn", h * 2 / math.sqrt(3), h, symbol=symbol, **self.glyph_kw(symbol))

    def text_face(self, kind, lines, x_m, names=HEAVY, italic_last=False, min_w=0.0, pad=None, **kw):
        lines = tuple(l for l in lines if l)
        if not lines:
            return None
        pad = x_m * 2.2 if pad is None else pad
        w = max(text_width_m(l, x_m * (0.75 if italic_last and j == len(lines) - 1 and len(lines) > 1 else 1.0), names)
                for j, l in enumerate(lines)) + 2 * pad
        h = len(lines) * x_m * 2.4 + x_m * 0.8
        bands = (float(kw.get("band_frac") or 0) if kw.get("band") else 0) + (float(kw.get("foot_frac") or 0) if kw.get("foot") else 0)
        if bands:                                            # room for the bands, lettering keeps its size
            h /= 1.0 - bands
        w = round(max(w, min_w, h * 1.2), 2)
        return self.faces.add(kind, w, round(h, 2), lines=lines, x_m=x_m, italic_last=italic_last, **kw)

    def board_style(self):
        """signs.course_boards: the 2024 uniform layout of the TT corner and milestone boards (orange band
        at the top, black lettering on white, no emblems); {} = plain white plate (before 2024)."""
        st = self.c.get("course_boards") or {}
        if not st.get("band"):
            return {}
        out = {"band": tuple(st["band"]), "band_frac": float(st.get("band_frac", 0.25))}
        if st.get("foot"):
            out.update(foot=tuple(st["foot"]), foot_frac=float(st.get("foot_frac", 0.0)))
        for k in ("bg", "fg"):
            if st.get(k):
                out[k] = tuple(st[k])
        return out

    def add(self, i, side, d, front, rear=None, basis="estimated", what="", off=None, h0=None, text="",
            prio=5, f=None, pos=None, posts=None, ignore_gap=False):
        """One sign: row i, side +1 = left of the course direction, d = +1 for traffic going the course's
        way (-1 the other way), front = face keys bottom to top, rear = faces for the other way on the
        same post (else a plain grey back)."""
        front = [k for k in front if k]
        if not front:
            return
        self.recs.append(dict(i=int(i) % self.n, side=side, d=d, front=front, rear=[k for k in (rear or []) if k],
                              basis=basis, what=what, off=off, h0=h0, text=text, prio=prio, f=f, pos=pos,
                              posts=posts, ignore_gap=ignore_gap))

    # ------------------------------------------------------------------ rules
    def speed_rules(self):
        from markings import Paint
        mph = Paint.speed_limits(SimpleNamespace(n=self.n, step=self.step, sc=self.sc))
        v = np.where(np.isfinite(mph), mph, 0.0)                  # 0 = derestricted (no mapped limit)
        # drop zones shorter than 150 m (map flicker at segment ends)
        minlen = int(150 / self.step)
        for _ in range(3):
            ch = np.flatnonzero(np.diff(np.r_[v, v[:1]]) != 0) + 1
            bounds = np.r_[0, ch % self.n, self.n] if len(ch) else np.r_[0, self.n]
            bounds = np.unique(bounds)
            for a, b in zip(bounds[:-1], bounds[1:]):
                if 0 < b - a < minlen and a > 0:
                    v[a:b] = v[a - 1]
        self.mph = np.where(v > 0, v, np.nan)
        self.zone_v = v
        if not self.c.get("speed_limits", True):
            return
        ch = [b for b in range(self.n) if v[b] != v[b - 1]]
        rep = self.c.get("repeaters_every_m", 0)
        for b in ch:
            new, old = v[b], v[b - 1]
            fn, fo = self.back_to_back(self.roundel(new, b), self.roundel(old, b))
            for side in (1, -1):                       # terminal signs on both sides, back to back
                self.add(b, side, +1, [fn], rear=[fo], basis="mapped (OSM speed limit)" if new and old else
                         "mapped limit / derestricted where unmapped (estimated)", what="speed_terminal",
                         text=f"{int(new) or 'NSL'}|{int(old) or 'NSL'}", prio=1)
            self.stats["speed_terminals"] = self.stats.get("speed_terminals", 0) + 2
        if rep:
            starts = sorted(ch)
            for j, a in enumerate(starts):
                b = starts[(j + 1) % len(starts)] if starts else a
                L = (b - a) % self.n or self.n
                lim = v[a]
                if lim < 40:
                    continue
                d_ = self.repeater(lim)
                for m in np.arange(150, L * self.step - 150, rep):
                    i = (a + int(m / self.step)) % self.n
                    self.add(i, 1, 1, [d_], basis="rule (repeater)", what="speed_repeater", text=str(int(lim)), prio=8)
                    i2 = (a + int((m + rep / 2) / self.step)) % self.n
                    if (i2 - a) % self.n < L - int(150 / self.step):
                        self.add(i2, -1, -1, [d_], basis="rule (repeater)", what="speed_repeater", text=str(int(lim)), prio=8)

    def roundel(self, mph, i):
        dia = _speed_key(self.c["roundel_mm"], mph or 60) / 1000
        if not mph:
            return self.faces.add("national", dia, dia)
        return self.faces.add("speed", dia, dia, mph=int(mph))

    def repeater(self, mph):
        d = self.c["repeater_mm"] / 1000
        return self.faces.add("speed", d, d, mph=int(mph))

    def audit_mode(self):
        """config signs.yaml `direction_audit.mode`: `film` = direction signs, street-name plates and place-name signs only
        where data/direction_sign_audit.csv keeps them (SEEN in an onboard film; Chris 14 Dec 2026); `rule` = as before."""
        return str((self.c.get("direction_audit") or {}).get("mode", "rule"))

    def place_rules(self, divisions):
        if not self.c.get("place_names", True) or not divisions or self.audit_mode() == "film":
            return
        v = self.zone_v
        slow = (v > 0) & (v <= 40)
        ch = [b for b in range(self.n) if slow[b] != slow[b - 1]]
        pts = np.array([(g.x, g.y) for _, g, *_ in divisions])
        done = set()
        for b in ch:
            entering = slow[b]
            # the zone this boundary opens (forwards) or closes (backwards): its middle names the place
            j = b if entering else b - 1
            k0 = j
            while slow[(k0 - 1) % self.n] and (j - k0) < self.n:
                k0 -= 1
            k1 = j
            while slow[(k1 + 1) % self.n] and (k1 - j) < self.n:
                k1 += 1
            rows = np.arange(k0, k1 + 1) % self.n
            px, py = self.sc.pe[rows], self.sc.pn[rows]
            dd = np.min(np.hypot(px[:, None] - pts[None, :, 0], py[:, None] - pts[None, :, 1]), axis=0)
            cls_rank = np.array([{"city": 0, "town": 0, "village": 1, "hamlet": 2}.get(c_, 3) for _, _, c_, *_ in divisions])
            score = dd + cls_rank * 300
            q = int(np.argmin(score))
            if dd[q] > 1200:
                continue
            en, gv = divisions[q][3], divisions[q][4]
            x = self.c["x_height_m"]["place"]
            face = self.text_face("place", (en, gv), x, italic_last=bool(gv))
            if entering:
                i, side, d_ = self.rows_ahead(b, -25), 1, 1
            else:
                i, side, d_ = self.rows_ahead(b, 25), -1, -1
            key = (en, d_, round(b * self.step / 500))
            if key in done:
                continue
            done.add(key)
            self.add(i, side, d_, [face], basis="mapped (Overture divisions: name, Manx name; position at the mapped limit)",
                     what="place_name", text=f"{en} / {gv}" if gv else en, prio=2)
            self.stats["place_names"] = self.stats.get("place_names", 0) + 1

    def bend_rules(self, film_chevrons):
        if not self.c.get("bends", True):
            return
        R = self.c["bend_radius_m"]
        tight = np.abs(self.curv) > 1 / R
        runs = _runs(tight)
        bends = []
        for run in runs:
            turn = math.degrees(abs(self.hd[run[-1]] - self.hd[run[0]]))
            if turn < self.c["bend_min_turn_deg"]:
                continue
            dirn = 1 if self.curv[run].mean() > 0 else -1               # +1 left
            k = run[int(np.argmax(np.abs(self.curv[run])))]
            bends.append(dict(a=run[0], b=run[-1], k=k, dirn=dirn, turn=turn, rmin=1 / abs(self.curv[k])))
        self.stats["bends_found"] = len(bends)
        gapm = self.c["double_bend_gap_m"]
        for d_ in (1, -1):                       # forwards in order, backwards in reverse order
            seq = bends if d_ > 0 else bends[::-1]
            skip = False
            for j, bd in enumerate(seq):
                if skip:
                    skip = False
                    continue
                nxt = seq[j + 1] if j + 1 < len(seq) else None
                gap = ((nxt["a"] - bd["b"]) if d_ > 0 else (bd["a"] - nxt["b"])) * self.step if nxt else 1e9
                dbl = nxt is not None and nxt["dirn"] != bd["dirn"] and 0 <= gap < gapm
                left = (bd["dirn"] > 0) == (d_ > 0)
                at = bd["a"] if d_ > 0 else bd["b"]
                mph = self.mph_at(at)
                if mph <= 30 and not self.c.get("warnings_in_30"):
                    continue
                sym = ("double_bend_" if dbl else "bend_") + ("left" if left else "right")
                skip = dbl
                dist = _speed_key(self.c["warning_distance_m"], mph)
                self.add(self.rows_ahead(at, -dist * d_), d_, d_, [self.warn_face(sym, mph)],
                         basis="rule (bend radius and speed)", what=sym, text=f"R{bd['rmin']:.0f} {bd['turn']:.0f}deg", prio=4)
                self.stats["bend_warnings"] = self.stats.get("bend_warnings", 0) + 1
        for bd in bends:
            # chevrons on the outside of tight bends, one board for each direction
            if bd["rmin"] < self.c["chevron_radius_m"] and bd["turn"] >= self.c["chevron_min_turn_deg"]:
                mph = self.mph_at(bd["k"])
                w, h = (x / 1000 for x in _speed_key(self.c["chevron_mm"], max(mph, 30)))
                seen = [r for r in film_chevrons if abs(r[0] - bd["k"]) * self.step < 150]
                colour = "red" if any(r[1] for r in seen) else "black"
                basis = "seen (film log) + rule" if seen else "rule (radius and turn)"
                out_side = -bd["dirn"]
                for d_, at, approach in ((1, bd["k"], bd["a"]), (-1, bd["k"], bd["b"])):
                    right = (bd["dirn"] < 0) == (d_ > 0)          # chevrons point the way the road turns
                    face = self.faces.add("chevron", w, h, right=right, colour=colour)
                    ap = self.rows_ahead(approach, -40 * d_)
                    f = -d_ * np.array([self.sc.te[ap], self.sc.tn[ap]])
                    self.add(self.rows_ahead(at, -6 * d_), out_side, d_, [face], basis=basis, what="chevron",
                             text=colour, prio=3, f=f, off=1.2, h0=None if self.by_kind else 0.9, ignore_gap=True)
                self.stats["chevron_boards"] = self.stats.get("chevron_boards", 0) + 2

    def junctions(self):
        """Side roads meeting the course: (row, side, class, name, manx, ref, direction away, point)."""
        sc = self.sc
        on_route = sc.line.buffer(2.5)
        out = []
        for r, g in sc.segments:
            for part in (g.geoms if g.geom_type == "MultiLineString" else [g]):
                if part.length < 8 or on_route.intersection(part).length > 0.6 * part.length:
                    continue
                c = np.asarray(part.coords)[:, :2]
                for end, nxt in ((c[0], part.interpolate(min(25.0, part.length))), (c[-1], part.interpolate(max(part.length - 25.0, 0)))):
                    i, o, along = self.surface.station_offset(np.array([end[0]]), np.array([end[1]]))
                    i, o = int(i[0]), float(o[0])
                    if abs(o) > sc.half[i] + 6 or abs(float(along[0])) > 3:
                        continue
                    v = np.array([nxt.x - end[0], nxt.y - end[1]])
                    if np.linalg.norm(v) < 1:
                        continue
                    v /= np.linalg.norm(v)
                    side = 1 if (v[0] * sc.le[i] + v[1] * sc.ln[i]) > 0 else -1
                    if abs(v[0] * sc.te[i] + v[1] * sc.tn[i]) > 0.95:
                        continue                                   # runs alongside: not a junction
                    en, gv = _names(r)
                    ref = ""
                    for rt in (r.get("routes") or []):
                        if rt.get("ref"):
                            ref = rt["ref"]
                    out.append(dict(i=i, side=side, cls=r["class"], name=en, gv=gv, ref=ref, v=v, p=end))
        # one per mouth: merge ends within 12 m on the same side
        out.sort(key=lambda j: (j["side"], j["i"]))
        merged = []
        for j in out:
            if merged and merged[-1]["side"] == j["side"] and abs(merged[-1]["i"] - j["i"]) * self.step < 12:
                rank = ["trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street", "service"]
                if rank.index(j["cls"]) < rank.index(merged[-1]["cls"]) if j["cls"] in rank and merged[-1]["cls"] in rank else False:
                    merged[-1] = j
                continue
            merged.append(j)
        merged.sort(key=lambda j: j["i"])
        self.junction_list = merged
        return merged

    def junction_rules(self, juncs, divisions):
        c = self.c
        pub = [j for j in juncs if j["cls"] in c["junction_warn_classes"]]
        # junction warnings (forward and backward), grouped
        used = set()
        for a, j in enumerate(pub):
            if a in used:
                continue
            grp = [j]
            for b in range(a + 1, len(pub)):
                if (pub[b]["i"] - j["i"]) * self.step <= 60:
                    grp.append(pub[b])
                    used.add(b)
            sides = sorted({g["side"] for g in grp})
            for d_ in (1, -1):
                at = grp[0]["i"] if d_ > 0 else grp[-1]["i"]
                mph = self.mph_at(at)
                if mph <= 30 and not c.get("warnings_in_30"):
                    continue
                if len(sides) == 2:
                    gap = abs(grp[-1]["i"] - grp[0]["i"]) * self.step
                    if gap <= 15:
                        sym = "crossroads"
                    else:
                        first = grp[0]["side"] if d_ > 0 else grp[-1]["side"]
                        first_left = (first > 0) == (d_ > 0)
                        sym = "staggered_left" if first_left else "staggered_right"
                else:
                    left = (sides[0] > 0) == (d_ > 0)
                    sym = "side_road_left" if left else "side_road_right"
                dist = _speed_key(c["warning_distance_m"], mph)
                self.add(self.rows_ahead(at, -dist * d_), d_, d_, [self.warn_face(sym, mph)],
                         basis="mapped junction (OSM) + rule distance", what=sym,
                         text=" / ".join(g["name"] or g["cls"] for g in grp), prio=4)
                self.stats["junction_warnings"] = self.stats.get("junction_warnings", 0) + 1
        # direction signs and street names, per mouth
        towns = [dv for dv in divisions if dv[2] in ("city", "town", "village")]
        if self.audit_mode() == "film":
            return                                       # direction signs and street names: audit_rules()
        for j in juncs:
            urban = self.urban(j["i"])
            if c.get("direction_signs", True) and j["cls"] in c["direction_classes"] and towns and (j["ref"] or not c.get("direction_need_route", True)):
                dest = self.destination(j, towns)
                if dest:
                    x = c["x_height_m"]["direction_urban" if urban else "direction_rural"]
                    for d_ in (1, -1):
                        right = (j["side"] > 0) != (d_ > 0)
                        tw = text_width_m(f"{dest}  ({j['ref']})" if j["ref"] else dest, x) + x * 3
                        h = round(x * 4.0, 2)
                        face = self.faces.add("direction", round(tw + h * 0.45, 2), h, text=dest, ref=j["ref"], right=right, x_m=x)
                        # on the course's verge at the mouth, before it for this traffic, pointing into it
                        side_here = j["side"]
                        self.add(self.rows_ahead(j["i"], -(8 + 4) * d_), side_here, d_, [face],
                                 basis="mapped junction and route number; destination by rule (estimated)",
                                 what="direction", text=f"{dest} {j['ref']}".strip(), prio=3)
                        self.stats["direction_signs"] = self.stats.get("direction_signs", 0) + 1
            if c.get("street_names", True) and urban and j["name"] and j["cls"] not in ("service",):
                self.street_plate(j, j["name"], j["gv"], "mapped (OSM street name, Manx name where mapped)")

    def street_plate(self, j, name, gv, basis, h0=0.55, off=1.4):
        """A street-name plate at a side road's corner, facing the course, angled towards traffic coming the course's
        way, on two short legs (on a wall the legs stand behind it)."""
        face = self.text_face("street", (name.upper(), gv), self.c["x_height_m"]["street"], italic_last=bool(gv), border=False)
        t = np.array([self.sc.te[j["i"]], self.sc.tn[j["i"]]])
        into = -j["side"] * np.array([self.sc.le[j["i"]], self.sc.ln[j["i"]]])
        f = into * math.cos(math.radians(30)) - t * math.sin(math.radians(30))
        f /= np.linalg.norm(f)
        self.add(self.rows_ahead(j["i"], -(SIDE_W.get(j["cls"], 5.0) / 2 + 2.0)), j["side"], 1, [face], basis=basis,
                 what="street_name", text=name + (f" / {gv}" if gv else ""), prio=6, f=f, off=off, h0=h0,
                 posts="legs", ignore_gap=True)
        self.stats["street_names"] = self.stats.get("street_names", 0) + 1

    def audit_rules(self, juncs):
        """Film mode (config direction_audit.mode: film; Chris 14 Dec 2026): only the direction signs, street-name plates
        and place-name signs data/direction_sign_audit.csv keeps (verdict keep, or add with its text), each placed
        from its row: a street plate at the mapped mouth on its side nearest the row, with the OSM name; a direction
        sign with the text, route and colour the row gives (style green = primary route, white = local)."""
        if self.audit_mode() != "film":
            return
        cfg = self.c.get("direction_audit") or {}
        path = getattr(self.sc, "work", self.sc.root) / cfg.get("csv", "data/direction_sign_audit.csv")
        if not path.exists():
            return
        for r in csv.DictReader(path.open(encoding="utf-8")):
            if r["verdict"] not in ("keep", "add"):
                continue
            sw_ = (r.get("switch") or "").strip()      # a row behind a scenery switch (15 Dec, 2022 road-car film pass)
            if sw_ and (getattr(self.sc, "c", None) or {}).get(sw_, True) is False:
                continue
            i = self.row_of(float(r["map_station_m"] or r["station_m"]))
            if i is None:
                continue
            side = 1 if r["side"] == "L" else -1
            basis = f"seen ({r['film']} {r['film_t_s']} s; data/direction_sign_audit.csv)"
            h0 = float(r["lower_edge_m"]) if r["lower_edge_m"] else None
            if r["kind"] == "street_name":
                near = [j for j in juncs if j["side"] == side and j["name"]
                        and min(abs(j["i"] - i), self.n - abs(j["i"] - i)) * self.step <= 25]
                if not near:
                    continue
                j = min(near, key=lambda j: abs(j["i"] - i))
                self.street_plate(j, j["name"], j["gv"], basis, h0=h0 or 0.55, off=1.0 if r["mount"] == "wall" else 1.4)
            elif r["kind"] == "direction" and r["text"] and r["style"] == "green_stack":
                # stack-type advance sign, one panel per destination (Ballacraine, Street View 2010 + 2023 film)
                w_x, h_x, _ = stack_layout(r["text"])
                x = parse_stack(r["text"])[1] or self.c["x_height_m"]["direction_urban" if self.urban(i) else "direction_rural"]
                face = self.faces.add("direction_stack", round(w_x * x, 2), round(h_x * x, 2), text=r["text"])
                front = [face]
                su = self.c.get("stack_under") or {}
                if su.get("enabled", False):        # panels hung beneath (config signs.yaml stack_under)
                    for sp in su.get("signs") or []:
                        if abs(float(sp["station_m"]) - float(r["station_m"])) <= 5 and sp.get("side", r["side"]) == r["side"]:
                            front = [self.faces.add("under_panel", float(p["w_m"]), float(p["h_m"]),
                                                    **{k: p.get(k, "") for k in ("colour", "header", "arrow", "sym")})
                                     for p in reversed(sp["panels"])] + front
                            h0 = float(sp.get("lower_edge_m", h0 or 1.0))
                            self.stats["stack_under_panels"] = self.stats.get("stack_under_panels", 0) + len(sp["panels"])
                self.add(i, side, 1 if r["facing"] == "with course" else -1, front, basis=basis, what="direction_stack",
                         text=r["text"], prio=3, h0=h0, ignore_gap=True, off=MOUNT_OFF.get(r["mount"]))
                self.stats["direction_signs"] = self.stats.get("direction_signs", 0) + 1
            elif r["kind"] == "direction" and r["text"] and r["style"] == "green_map":
                # map-type advance sign (Quarterbridge, 14 Dec 2026): face sized from its layout in x-heights (the
                # spec's x= wins: Braddan's was read from Street View)
                w_x, h_x, L = map_sign_layout(r["text"])
                x = L["spec"].get("x") or self.c["x_height_m"]["direction_urban" if self.urban(i) else "direction_rural"]
                face = self.faces.add("direction_map", round(w_x * x, 2), round(h_x * x, 2), text=r["text"])
                front = [face]
                under = self.parish_under(i, side, round(w_x * x, 2), round(h_x * x, 2))
                if under:                                    # a parish welcome sign on the same posts, beneath
                    front = [under, face]
                    h0 = float(self.parish_cfg().get("under_lower_edge_m", h0 or 1.5))
                self.add(i, side, 1 if r["facing"] == "with course" else -1, front, basis=basis, what="direction_map",
                         text=r["text"], prio=3, h0=h0, ignore_gap=True, off=MOUNT_OFF.get(r["mount"]))
                self.stats["direction_signs"] = self.stats.get("direction_signs", 0) + 1
            elif r["kind"] == "direction" and r["text"]:
                text, _, ref = r["text"].partition("|")
                x = self.c["x_height_m"]["direction_urban" if self.urban(i) else "direction_rural"]
                d_ = 1 if r["facing"] == "with course" else -1
                right = (side > 0) != (d_ > 0)
                tw = text_width_m(f"{text}  ({ref})" if ref else text, x) + x * 3
                h = round(x * 4.0, 2)
                face = self.faces.add("direction", round(tw + h * 0.45, 2), h, text=text, ref=ref, right=right, x_m=x,
                                      style=r["style"] or "white")
                self.add(i, side, d_, [face], basis=basis, what="direction", text=r["text"], prio=3, h0=h0, ignore_gap=True)
                self.stats["direction_signs"] = self.stats.get("direction_signs", 0) + 1
            elif r["kind"] == "place_name" and r["text"]:
                en, _, gv = (t.strip() for t in r["text"].partition("/"))
                face = self.text_face("place", (en, gv), self.c["x_height_m"]["place"], italic_last=bool(gv))
                self.add(i, side, 1 if r["facing"] == "with course" else -1, [face], basis=basis, what="place_name",
                         text=r["text"], prio=2, h0=h0)
                self.stats["place_names"] = self.stats.get("place_names", 0) + 1

    def parish_cfg(self):
        return self.c.get("parish_welcome") or {}

    def parish_load(self):
        """Parish welcome signs (Chris 14 Dec 2026: "These are used around the island when crossing parish boundaries"):
        the data/direction_sign_audit.csv rows of kind parish_welcome with verdict add, each one a film sighting (no
        sign without one). Text `Braddan / Failt Erriu dys Braddan`. Mount `under_direction`: beneath the direction
        sign at the same station and side, on its posts (Braddan, 2,456 m L); else on two posts of its own.
        config signs.yaml `parish_welcome.enabled` (default true)."""
        self._parish = []
        cfg = self.parish_cfg()
        if not cfg.get("enabled", True):
            return
        path = getattr(self.sc, "work", self.sc.root) / (self.c.get("direction_audit") or {}).get("csv", "data/direction_sign_audit.csv")
        if not path.exists():
            return
        for r in csv.DictReader(path.open(encoding="utf-8")):
            if r["kind"] != "parish_welcome" or r["verdict"] != "add" or not r["text"]:
                continue
            i = self.row_of(float(r["map_station_m"] or r["station_m"]))
            if i is not None:
                self._parish.append(dict(r=r, i=i, side=1 if r["side"] == "L" else -1, used=False))

    def _parish_face(self, text, w, h):
        return self.faces.add("parish_welcome", round(w, 2), round(h, 2), text=text)

    def parish_under(self, i, side, w, h):
        """The face of a parish welcome sign that hangs beneath the direction sign at row i (within 6 m, same side):
        as wide as that sign and 0.8 of its height (Braddan, Street View 2017), else None."""
        for q in getattr(self, "_parish", []):
            if (not q["used"] and q["side"] == side and q["r"]["mount"] == "under_direction"
                    and min(abs(q["i"] - i), self.n - abs(q["i"] - i)) * self.step <= 6):
                q["used"] = True
                self.stats["parish_welcome"] = self.stats.get("parish_welcome", 0) + 1
                return self._parish_face(q["r"]["text"], w, h * float(self.parish_cfg().get("under_height_frac", 0.8)))
        return None

    def parish_rules(self):
        """The parish welcome signs not hung beneath a direction sign: on two posts of their own, facing the traffic
        the row gives, sized from config (ESTIMATED from the Braddan sign)."""
        cfg = self.parish_cfg()
        w, h = (float(v) for v in cfg.get("size_m", (1.45, 1.05)))
        for q in getattr(self, "_parish", []):
            if q["used"]:
                continue
            r = q["r"]
            q["used"] = True
            h0 = float(r["lower_edge_m"]) if r["lower_edge_m"] else float(cfg.get("lower_edge_m", 1.3))
            self.add(q["i"], q["side"], 1 if r["facing"] == "with course" else -1, [self._parish_face(r["text"], w, h)],
                     basis=f"seen ({r['film']} {r['film_t_s']} s; data/direction_sign_audit.csv); face ESTIMATED",
                     what="parish_welcome", text=r["text"], prio=3, h0=h0, ignore_gap=True, off=MOUNT_OFF.get(r["mount"]))
            self.stats["parish_welcome"] = self.stats.get("parish_welcome", 0) + 1

    def film_audit(self):
        """The other rule-made signs against the onboard films (Chris 14 Dec 2026: "keep a sign only if an onboard film shows
        one there"; docs/sign-audit.md). config signs.yaml `sign_audit.modes`, per type (AUDIT_TYPES): `film` = a rule-made
        sign of that type is drawn only where data/sign_audit.csv has a row with verdict keep for it (same sign, side and
        facing, map station within match_m), and the rows with verdict add (signs the films show that the rules missed)
        are drawn from the row; `rule` = as 0.24.0. The hand rows of data/signs_manual.csv (prio 0) are not touched."""
        cfg = self.c.get("sign_audit") or {}
        modes = cfg.get("modes") or {}
        film = {w: t for t, ws in AUDIT_TYPES.items() if str(modes.get(t, "rule")) == "film" for w in ws}
        if not film:
            return
        path = getattr(self.sc, "work", self.sc.root) / cfg.get("csv", "data/sign_audit.csv")
        rows = list(csv.DictReader(path.open(encoding="utf-8"))) if path.exists() else []
        rows = self.audit_overlay(rows, cfg)
        rows = self.audit_overlay(rows, cfg, "overlay_t095")     # T-095: the eight singles against the films
        reach = float(cfg.get("match_m", 12.0))
        span = float(self.s_map.max() - self.s_map.min())
        lap = span + self.step if span > 50000 else float("inf")      # the closed lap wraps; a section build does not
        fac = {1: "with course", -1: "against course", 0: "side road"}
        keep = {}
        for r in rows:
            if r["verdict"] == "keep":
                keep.setdefault((r["sign"], r["side"], r["facing"]), []).append(
                    (float(r["map_station_m"]), (r.get("board") or "").strip()))

        def kept(q):
            """None if no keep row matches, else the row's backing board ('' = none)."""
            m = float(self.s_map[q["i"]])
            for s, board in keep.get((q["what"], "L" if q["side"] > 0 else "R", fac[q["d"]]), ()):
                d = abs(s - m) % lap
                if min(d, lap - d) <= reach:
                    return board
            return None

        out, gone = [], {}
        for q in self.recs:
            if q["prio"] > 0 and q["what"] in film:
                board = kept(q)
                if board is None:
                    gone[q["what"]] = gone.get(q["what"], 0) + 1
                    continue
                if board:                    # the film shows it on a backing board (reverse check, 14 Dec)
                    if len(q["front"]) == 1 and len(q["rear"]) == 1:      # a terminal pair: one board, back to back
                        fk, rk = self.back_to_back(q["front"][0], q["rear"][0], board)
                        q["front"], q["rear"] = [fk], [rk]
                    else:
                        q["front"] = [self.boarded(k, board) for k in q["front"]]
                        q["rear"] = [self.boarded(k, board) for k in q["rear"]]
            out.append(q)
        self.recs = out
        for w, k in gone.items():
            t = film[w]
            self.stats[f"film_audit_removed_{t}"] = self.stats.get(f"film_audit_removed_{t}", 0) + k
            st = AUDIT_STAT.get(t, w if w in ("give_way", "stop") else None)
            if st and st in self.stats and w != "signals_ahead":            # signals-ahead signs are not counted
                self.stats[st] = self.stats[st] - k if t != "belisha" else sum(q["what"] == "belisha" for q in out) // 2
        added = {}
        for r in rows:
            if r["verdict"] != "add" or r["sign"] not in film:
                continue
            i = self.row_of(float(r["map_station_m"] or r["station_m"]))
            if i is None:
                continue
            if self._audit_add(r, i):
                added[r["sign"]] = added.get(r["sign"], 0) + 1
        for w, k in added.items():
            t = film[w]
            self.stats[f"film_audit_added_{t}"] = self.stats.get(f"film_audit_added_{t}", 0) + k
            st = AUDIT_STAT.get(t, w if w in ("give_way", "stop") else None)
            if st and t != "belisha":
                self.stats[st] = self.stats.get(st, 0) + k

    def audit_overlay(self, rows, cfg, name="overlay"):
        """T-075 rows over data/sign_audit.csv (config signs.yaml sign_audit.overlay): each overlay row whose `replaces`
        names a row of the audit ("sign@map_station_m@side") takes that row's place (a board, a station or a face
        corrected against the films); one with an empty `replaces` is a sign added (the other half of a pair the films
        show). overlay.enabled: false = data/sign_audit.csv alone, as 0.39.1. name: the config key; overlay_t095
        (T-095, data/sign_audit_t095.csv) is laid over the result of the first, and its column `single` names the film
        frames that show a speed sign standing alone (written to signs.csv, read by tools/sign_level_check.py)."""
        ov = cfg.get(name) or {}
        if not ov.get("enabled", False):
            return rows
        path = getattr(self.sc, "work", self.sc.root) / ov.get("csv", "data/sign_audit_t075.csv")
        if not path.exists():
            return rows
        extra = list(csv.DictReader(path.open(encoding="utf-8")))
        key = lambda r: f"{r['sign']}@{r['map_station_m']}@{r['side']}"        # noqa: E731
        gone = {r["replaces"].strip() for r in extra if (r.get("replaces") or "").strip()}
        missing = gone - {key(r) for r in rows}
        if missing:
            raise RuntimeError(f"signs: data/sign_audit_t075.csv replaces rows not in the audit: {sorted(missing)}")
        out = [r for r in rows if key(r) not in gone] + [{k: v for k, v in r.items() if k != "replaces"} for r in extra]
        self.stats["sign_audit_overlay_rows" if name == "overlay" else f"sign_audit_{name}_rows"] = len(extra)
        return out

    def race_period(self):
        """The Mountain's one-way-system signs (T-075, Chris's drive of 0.39.1: "Review road signage over mountain: one way
        signs etc seemingly placed at random"). Each is SEEN uncovered in the 2023 race onboard (data/sign_audit.csv); the
        2022 open-roads film (video_car2022, April 2022) shows the same posts with their faces bagged or sheeted
        (docs/road-signs-t075.md). config signs.yaml race_period_signs: mode shown = faces as raced (0.39.1); covered = the
        listed signs keep their posts with each face under a cover (white bag or black sheet, as the 2022 film); off = the
        listed signs are not drawn. Matched by sign, side and map station within match_m."""
        cf = self.c.get("race_period_signs") or {}
        mode = str(cf.get("mode", "shown"))
        if mode == "shown":
            return
        reach = float(cf.get("match_m", 12.0))
        want = [(str(x["sign"]), str(x["side"]), float(x["station_m"]), str(x.get("cover", "white"))) for x in cf.get("signs") or []]
        out, n = [], 0
        for r in self.recs:
            side = "L" if r["side"] > 0 else "R"
            m = float(self.s_map[r["i"]])
            hit = next((w for w in want if w[0] == r["what"] and w[1] == side and abs(w[2] - m) <= reach), None)
            if hit is None:
                out.append(r)
                continue
            n += 1
            if mode == "off":
                continue
            covers = [self.faces.add("cover", *(round(v * 1.04, 3) for v in self.faces.size_m(k)), colour=hit[3])
                      for k in r["front"]]
            r["front"], r["rear"] = covers, list(covers)
            r["text"] = f"{r['text']} (covered: race-period sign, video_car2022)"
            out.append(r)
        self.recs = out
        self.stats[f"race_period_signs_{mode}"] = n
        self.stats["race_period_signs_listed"] = len(want)
        if n != len(want) and float(self.s_map.max() - self.s_map.min()) > 50000:     # the lap: every one should match
            print(f"  signs: race_period_signs matched {n} of {len(want)} listed signs", flush=True)

    def boarded(self, key, board="yellow", plate="", plate_space=False):
        """The face `key` on a backing board (columns board / plate of data/sign_audit.csv; the Island's limits and
        warnings stand on yellow boards, 2023 film throughout). The board is 1.25 x the face wide with a 10 %
        margin; a plate (lines split by '/', 'red:' = white on red) takes the bottom fifth. Sizes ESTIMATED from
        the 2023 frames (the Kirk Michael 30, 468.6 s). plate_space: keep the plate's fifth bare (the rear of a
        back-to-back board whose front carries a plate), so both faces are one board of one size."""
        if not board and not plate:
            return key
        it = self.faces.items[key]
        w, h = it["w_m"], it["h_m"]
        W = w / 0.8
        H = (h + 0.2 * W) / (0.8 if plate or plate_space else 1.0)
        tb = self.c.get("terminal_board") or {}
        extra0 = {}
        if tb.get("enabled", False) and it["kind"] in ("speed", "national") and (board or "yellow") == "yellow":
            # one board size for the speed terminals lap-wide (15 Dec, review-v0.30.0 finding 3): sized from the disc,
            # a single 30 got a 0.75 m square board and a back-to-back pair (the larger 750 mm disc) a 0.94 m square one,
            # two sizes of 30 on the lap; the films show one, upright. Measured in the 2023 frame at 246.4 s (Ballacraine,
            # both 30s): board height / width 1.03 and 1.10, disc / board width 0.63 and 0.69. The scale is the
            # standard 600 mm terminal disc (the people under the left board make it 0.5-0.6 m). SEEN: proportions.
            # ESTIMATED: the absolute size. Both faces of a pair get the same board, so the back-to-back check holds.
            W, H = float(tb.get("w_m", 0.9)), float(tb.get("h_m", 0.96))
            if plate or plate_space:
                H = H / 0.8
            extra0 = {"disc_frac": round(float(tb.get("disc_m", 0.6)) / W, 3)}
            if hasattr(self, "stats"):
                self.stats["terminal_boards_one_size"] = self.stats.get("terminal_boards_one_size", 0) + 1
        bg = "white"
        if plate.startswith("red:"):
            plate, bg = plate[4:], "red"
        extra = {"plate_space": True} if plate_space and not plate else {}
        return self.faces.add("backed", round(W, 3), round(H, 3), inner=it["kind"], board=board or "yellow",
                              plate=plate, plate_bg=bg, **extra, **extra0, **it["params"])

    def resized(self, key, w, h):
        it = self.faces.items[key]
        return self.faces.add(it["kind"], round(w, 3), round(h, 3), **it["params"])

    def back_to_back(self, front, rear, board="", plate=""):
        """A face and the face for the other way on the same post, as ONE sign (review-v0.28.0 1.1: the 21 two-faced
        terminals on yellow boards showed their rear board 0.19 m above the front one). The cause: each face was
        sized on its own, from its own limit (roundel_mm: a 30 disc 600 mm, a 40 / NSL disc 750 mm), and boarded on
        its own (1.25 x the disc), so the rear board of a 30|40 came out 0.94 m square behind a 0.75 m front, both
        from the same foot. Here both discs take the larger diameter, both boards the same size, and the rear keeps
        the front plate's space bare. Returns (front key, rear key)."""
        if not rear:
            return self.boarded(front, board, plate), None
        F = self.faces
        fi, ri = F.items[front], F.items[rear]
        if fi["kind"] in DISC_KINDS and ri["kind"] in DISC_KINDS:
            d = max(fi["w_m"], ri["w_m"])
            front, rear = self.resized(front, d, d), self.resized(rear, d, d)
        elif (fi["w_m"], fi["h_m"]) != (ri["w_m"], ri["h_m"]):
            w, h = max(fi["w_m"], ri["w_m"]), max(fi["h_m"], ri["h_m"])
            front, rear = self.resized(front, w, h), self.resized(rear, w, h)
        if board or plate:
            return self.boarded(front, board, plate), self.boarded(rear, board or "yellow", plate_space=bool(plate))
        return front, rear

    def stack_faults(self, r):
        """How a sign's rear faces differ from its front ones (build check, review-v0.28.0 3.1): each rear face must
        be the same size as the front face at the same place in the stack, so it stands exactly behind it (same foot,
        same centre); no rear face may stand where there is no front face. [] = one sign, back to back."""
        F, out = self.faces, []
        for j, k in enumerate(r["rear"]):
            if j >= len(r["front"]):
                out.append(f"rear face {j} ({F.items[k]['kind']}) has no front face to stand behind")
                continue
            fw, fh = F.size_m(r["front"][j])
            rw, rh = F.size_m(k)
            if abs(fw - rw) > 0.002 or abs(fh - rh) > 0.002:
                out.append(f"face {j}: front {fw:.3f}x{fh:.3f} m, rear {rw:.3f}x{rh:.3f} m")
        return out

    def _above(self, what, mph):
        """A face stacked above the main one (data/sign_audit.csv column above): one_way (diagram 652, arrow ahead,
        ESTIMATED 0.45 x 0.6 m) or stop."""
        if what == "one_way":
            return self.faces.add("one_way", 0.45, 0.6, way="ahead")
        if what == "stop":
            s = self.c["stop_mm"] / 1000
            return self.faces.add("stop", s, s)
        return None

    def _audit_add(self, r, i):
        """One sign a film shows that the rules did not place (data/sign_audit.csv verdict add)."""
        side = 1 if r["side"] == "L" else -1
        d_ = {"with course": 1, "against course": -1}.get(r["facing"], 0)
        kind, text = r["sign"], (r["text"] or "").strip()
        mph = self.mph_at(i)
        basis = f"seen ({r['film']} {r['film_t_s']} s; data/sign_audit.csv)"
        # offset_m: the post's distance beyond the road edge where the film shows it set back (else the verge default)
        off_m = float(r["offset_m"]) if (r.get("offset_m") or "").strip() else None
        kw = dict(basis=basis, what=kind, text=text, prio=1, ignore_gap=True)
        if off_m is not None and kind != "chevron":
            kw["off"] = off_m
        h0 = float(r["lower_edge_m"]) if r.get("lower_edge_m") else None
        t = np.array([self.sc.te[i], self.sc.tn[i]])
        lv = np.array([self.sc.le[i], self.sc.ln[i]])
        board, plate = (r.get("board") or "").strip(), (r.get("plate") or "").strip()
        up = self._above((r.get("above") or "").strip(), mph)
        if kind == "speed_terminal":
            new, _, old = text.partition("|")
            num = lambda s_: 0 if s_.strip().upper() in ("", "NSL") else int(s_)
            fn, fo = self.roundel(num(new), i), (self.roundel(num(old), i) if old else None)
            fn, fo = self.back_to_back(fn, fo, board, plate)
            n0 = len(self.recs)
            self.add(i, side, d_ or 1, [fn, up], rear=[fo] if fo else None, h0=h0, **kw)
            if len(self.recs) > n0 and (r.get("single") or "").strip():
                self.recs[-1]["single"] = r["single"].strip()     # T-095: a film shows it alone (no partner wanted)
        elif kind == "speed_repeater":
            self.add(i, side, d_ or 1, [self.repeater(int(text))], h0=h0, **kw)
        elif kind == "chevron":
            colour, _, way = text.partition("|")
            w, h = (x / 1000 for x in _speed_key(self.c["chevron_mm"], max(mph, 30)))
            face = self.faces.add("chevron", w, h, right=way.strip() == "right", colour=colour.strip() or "black")
            if colour.strip() == "black_yellow":         # the Mountain boards: on black legs, a little smaller (ESTIMATED)
                face = self.faces.add("chevron", round(w * 0.8, 3), round(h * 0.8, 3), right=way.strip() == "right",
                                      colour="black_yellow")
            self.add(i, side, d_ or 1, [face], off=off_m if off_m is not None else 1.2, h0=h0, **kw)
        elif kind in ("give_way", "stop"):
            s = self.c[f"{kind}_mm"] / 1000
            face = self.faces.add("give_way", s * 2 / math.sqrt(3), s) if kind == "give_way" else self.faces.add("stop", s, s)
            front = [face]
            if "mini_roundabout" in text:                    # give way to a mini-roundabout: the blue disc beneath
                dia = _speed_key(self.c["roundel_mm"], mph) / 1000
                front = [self.faces.add("mini_roundabout", dia, dia), face]
            # facing the side road's traffic (d 0): the face looks away from the course
            self.add(i, side, d_, front, f=None if d_ else side * lv, h0=h0, **kw)
        elif kind == "mini_roundabout":                      # diagram 611.1: blue disc, three white arrows
            dia = _speed_key(self.c["roundel_mm"], mph) / 1000
            self.add(i, side, d_ or 1, [self.faces.add("mini_roundabout", dia, dia)], h0=h0, **kw)
        elif kind in ("turn_right", "turn_left"):
            # the blue turn-right disc with its plate (text, "One way") on one yellow backing board (Kate's Cottage,
            # 2023 onboard 1127.1 s). Board ESTIMATED 0.75 x 1.05 m from the frame (a 600 mm disc). turn_left: the same
            # board with the arrow left (T-075: 41,045 R, 2023 onboard 864.1 s; was drawn as a 810 one-way rectangle)
            face = self.faces.add("backed_disc", 0.75, 1.05, disc=kind, plate=text or "One way")
            self.add(i, side, d_ or 1, [face], h0=h0, **kw)
        elif kind == "no_entry":                             # diagram 616 at a one-way side road's mouth
            dia = _speed_key(self.c["roundel_mm"], mph) / 1000
            self.add(i, side, d_ or 1, [self.faces.add("no_entry", dia, dia)], h0=h0, **kw)
        elif kind == "keep_left":                            # diagram 610, the blue disc; a STOP above where seen
            dia = _speed_key(self.c["roundel_mm"], mph) / 1000
            self.add(i, side, d_ or 1, [self.boarded(self.faces.add("keep_left", dia, dia), board, plate), up], h0=h0, **kw)
        elif kind == "one_way":                              # diagram 652 (ahead, portrait) / 810 (to a side, landscape)
            way = text or "ahead"
            w, h = (0.45, 0.6) if way == "ahead" else (0.75, 0.25)
            face = self.faces.add("one_way", w, h, way=way)
            self.add(i, side, d_ or 1, [self.boarded(face, board, plate), up], h0=h0, **kw)
        elif kind == "warning":                              # any warning triangle: text = its symbol (sign_faces.SYMBOLS)
            self.add(i, side, d_ or 1, [self.boarded(self.warn_face(text or "danger", mph), board, plate)], h0=h0, **kw)
        elif kind == "school":
            plate = self.text_face("plate", ("School",), self.c["x_height_m"]["plate"])
            self.add(i, side, d_ or 1, [plate, self.warn_face("children", mph)], h0=h0, **kw)
        elif kind == "bus_stop":
            bus = self.faces.add("bus_stop", 0.42, 0.56)
            self.add(i, side, 1, [bus], rear=[bus], f=t, h0=h0 or 2.0, **kw)
        elif kind in AUDIT_TYPES["bend_warnings"] + AUDIT_TYPES["junction_warnings"]:
            face = self.warn_face(kind if kind != "signals_ahead" else "signals", mph)
            self.add(i, side, d_ or 1, [self.boarded(face, board, plate)], h0=h0, **kw)
        elif kind == "board":                                # a non-road board: text = sign_faces.parse_board spec
            from sign_faces import parse_board
            w, h, p = parse_board(text)
            face = self.faces.add("board", w, h, **{k: p[k] for k in ("bg", "fg", "frame", "lines", "band", "arrow",
                                                                     "crest") if k in p})
            if h0 is None and p.get("lower_edge"):
                h0 = float(p["lower_edge"])
            kw["text"] = p.get("lines", "")
            if p.get("off"):
                kw["off"] = float(p["off"])
            self.add(i, side, d_ or 1, [face], h0=h0, **kw)
        else:
            return False
        return True

    def destination(self, j, towns):
        """The town a side road leads to: the biggest place within 15 km roughly in its direction."""
        p, v = j["p"], j["v"]
        best, score = None, 1e18
        for _, g, cls, en, gv in towns:
            dx, dy = g.x - p[0], g.y - p[1]
            dist = math.hypot(dx, dy)
            if dist < self.c.get("direction_min_km", 2.5) * 1000 or dist > 15000:
                continue
            ang = math.degrees(math.acos(np.clip((dx * v[0] + dy * v[1]) / dist, -1, 1)))
            if ang > 50:
                continue
            s = dist * (1 + ang / 45) * {"city": 0.4, "town": 0.6, "village": 1.0}[cls]
            if s < score:
                best, score = en, s
        return best

    def give_way_rules(self, juncs):
        if not self.c.get("give_way", True):
            return
        sc = self.sc
        mapped = []
        for r, g in sc.infra:
            if r["class"] not in ("give_way", "stop") or g.geom_type != "Point":
                continue
            i, o, along = self.surface.station_offset(np.array([g.x]), np.array([g.y]))
            i, o = int(i[0]), float(o[0])
            if abs(float(along[0])) > 3 or abs(o) - sc.half[i] > 25 or abs(o) - sc.half[i] < 0.5:
                continue                                    # not by the course, or on the course itself
            mapped.append((i, o, g, r["class"]))
        sizes = {"give_way": self.c["give_way_mm"], "stop": self.c["stop_mm"]}
        for jj in juncs:
            near = [m for m in mapped if abs(m[0] - jj["i"]) * self.step < 25 and np.sign(m[1]) == jj["side"]]
            if near:
                i, o, g, cls = near[0]
                basis = f"mapped (OSM highway={cls})"
            elif jj["cls"] in self.c["give_way_rule_classes"]:
                cls, basis = "give_way", "rule (public road mouth; give-way lines painted)"
            else:
                continue
            s = sizes[cls] / 1000
            face = self.faces.add("give_way", s * 2 / math.sqrt(3), s) if cls == "give_way" else self.faces.add("stop", s, s)
            v = jj["v"]                                    # away from the course along the side road
            w = SIDE_W.get(jj["cls"], 5.0)
            heading = -v                                   # traffic coming out of the side road
            left = np.array([-heading[1], heading[0]])
            i0 = jj["i"]
            lv = np.array([sc.le[i0], sc.ln[i0]])
            o_p = float((jj["p"] - np.array([sc.pe[i0], sc.pn[i0]])) @ lv)
            # far enough up the side road to stand 2 m beyond the course's edge (a side road leaving at a shallow
            # angle needs a long way: with the old floor of 0.3 and cap of 20 m the sign stood on the course)
            along = (sc.half[i0] + 2.0 - abs(o_p)) / max(abs(float(v @ lv)), 0.12)
            pos = jj["p"] + v * float(np.clip(along, 1.0, 45.0)) + left * (w / 2 + 0.7)
            self.add(jj["i"], jj["side"], 0, [face], basis=basis, what=cls, text=jj["name"], prio=2, f=v, pos=pos,
                     ignore_gap=True)
            self.stats[cls] = self.stats.get(cls, 0) + 1

    def point_rules(self, places):
        sc = self.sc
        # warnings before mapped signals on fast roads
        if self.c.get("signals_ahead", True):
            done = []
            for r, g in sc.infra:
                if r["class"] != "traffic_signals" or g.geom_type != "Point":
                    continue
                i, o, along = self.surface.station_offset(np.array([g.x]), np.array([g.y]))
                i = int(i[0])
                if abs(float(o[0])) > sc.half[i] + 3 or any(abs(i - k) * self.step < 150 for k in done):
                    continue
                done.append(i)
                for d_ in (1, -1):
                    mph = self.mph_at(i)
                    if mph <= 30:
                        continue
                    dist = _speed_key(self.c["warning_distance_m"], mph)
                    self.add(self.rows_ahead(i, -dist * d_), d_, d_, [self.warn_face("signals", mph)],
                             basis="mapped signals (OSM) + rule distance", what="signals_ahead", prio=3)
        # schools
        if self.c.get("schools", True):
            done = []
            for r, g in places:
                cat = r.get("basic_category") or ""
                if cat not in ("elementary_school", "high_school", "middle_school", "preschool"):
                    continue
                i, o, along = self.surface.station_offset(np.array([g.x]), np.array([g.y]))
                i = int(i[0])
                if abs(float(o[0])) > self.c["school_reach_m"] or any(abs(i - k) * self.step < 300 for k in done):
                    continue
                done.append(i)
                for d_ in (1, -1):
                    mph = self.mph_at(i)
                    x = self.c["x_height_m"]["plate"]
                    plate = self.text_face("plate", ("School",), x)
                    dist = max(_speed_key(self.c["warning_distance_m"], mph), 45)
                    self.add(self.rows_ahead(i, -dist * d_), d_, d_, [plate, self.warn_face("children", mph)],
                             basis=f"mapped school (Overture place: {_names(r)[0]}) + rule distance", what="school", prio=3)
                    self.stats["school_signs"] = self.stats.get("school_signs", 0) + 1
        # Belisha beacons at marked crossings on the course
        if self.c.get("belisha_beacons", True):
            for r, g in sc.infra:
                if r["class"] != "crossing" or g.geom_type != "Point":
                    continue
                tags = dict(r.get("source_tags") or [])
                zebra = tags.get("crossing_ref") == "zebra" or tags.get("crossing") == "zebra" or \
                    (tags.get("crossing") in ("marked", "uncontrolled") and tags.get("crossing:markings") not in ("no", None))
                if not zebra:
                    continue
                i, o, along = self.surface.station_offset(np.array([g.x]), np.array([g.y]))
                i = int(i[0])
                if abs(float(o[0])) > 0.6 * sc.half[i]:
                    continue
                for side in (1, -1):
                    self.recs.append(dict(i=i, side=side, d=0, front=[], rear=[], basis="mapped zebra (OSM)", what="belisha",
                                          text="", prio=1, f=None, pos=None, off=0.45, h0=None, posts="belisha", ignore_gap=True))
                self.stats["belisha_pairs"] = self.stats.get("belisha_pairs", 0) + 1

    def course_boards(self, film_milestones, osm_milestones, lay):
        c = self.c
        x = c["x_height_m"]["corner_board"]
        path = getattr(self.sc, "work", self.sc.root) / "data/pace_notes.csv"
        tt = c.get("tt_corner_boards") or {}
        if tt.get("enabled", False):
            # the TT corner boards as they are (13 Dec 2026): data/corner_boards.csv, own atlas (pipeline/corner_boards.py);
            # they replace the white name plates of the pace-notes rule below
            import corner_boards
            self.stats.update(corner_boards.run(self, lay))
        elif c.get("corner_boards", True) and path.exists():
            for r in csv.DictReader(path.open()):
                if r.get("confidence") != "high" or not r.get("station_m"):
                    continue
                name = r["corner"].split(" (")[0]
                if name.lower().startswith(("start line", "finish")):
                    continue
                i = self.row_of(float(r["station_m"]))
                if i is None:
                    continue
                face = self.text_face("corner_board", (name,), x, **{"bg": WHITE, "fg": BLACK, **self.board_style()})
                self.add(self.rows_ahead(i, -c["corner_board_before_m"]), 1, 1, [face], basis="estimated (corner name from pace notes)",
                         what="corner_board", text=name, prio=7)
                self.stats["corner_boards"] = self.stats.get("corner_boards", 0) + 1
        if c.get("mile_boards", True):
            lap_m = float(self.s_map.max())
            xm = c["x_height_m"]["mile_board"]
            fin = float(getattr(self.sc, "finish_m", 0.0))       # miles count from the timing line, not station 0
            org = fin % lap_m
            # signs.mile_boards_film (15 Dec, 2022 road-car film pass; scenery.car2022_mile_plates): the plates the 2022
            # road-car film shows, at its station and side, in place of the rule's whole mile for those miles
            film_ = {} if (getattr(self.sc, "c", None) or {}).get("car2022_mile_plates", True) is False else \
                {int(r_["mile"]): r_ for r_ in c.get("mile_boards_film") or [] if r_.get("enabled", True)}
            for mile, r_ in sorted(film_.items()):
                i = self.row_of(float(r_["station_m"]))
                if i is None:
                    continue                                 # outside this section
                face = self.text_face("mile_board", (str(mile),), xm, min_w=0.35, pad=xm * 1.2, **self.board_style())
                self.add(i, 1 if r_.get("side", "L") == "L" else -1, 1, [face],
                         basis=f"seen (video_car2022 {r_.get('t_s', '')} s; signs.mile_boards_film)",
                         what="mile_board", text=str(mile), prio=7, h0=None if self.by_kind else 0.9)
                self.stats["mile_boards_film"] = self.stats.get("mile_boards_film", 0) + 1
            for mile in range(1, int(lap_m / 1609.344) + 1):
                if mile in film_:
                    continue                                 # placed from the film above
                i = int(np.argmin(np.abs(self.s_map - (org + mile * 1609.344) % lap_m)))
                if abs(float(self.s_map[i]) - (org + mile * 1609.344) % lap_m) > 5.0:
                    continue                                 # a section build: that mile is outside it
                face = self.text_face("mile_board", (str(mile),), xm, min_w=0.35, pad=xm * 1.2, **self.board_style())
                self.add(i, 1, 1, [face], basis="estimated (whole miles from the timing line; look not seen)",
                         what="mile_board", text=str(mile), prio=7, h0=None if self.by_kind else 0.9)
                self.stats["mile_boards"] = self.stats.get("mile_boards", 0) + 1
        if c.get("osm_milestones", True):
            import street_furniture as sf
            for (i, o, name) in osm_milestones:
                if any(abs(i - k) * self.step < 80 for k in film_milestones):
                    continue
                side = 1 if o > 0 else -1
                oo = side * (self.sc.half[i] + 1.0)
                xx, yy = self.sc.pe[i] + self.sc.le[i] * oo, self.sc.pn[i] + self.sc.ln[i] * oo
                z = float(self.surface(xx, yy)[0])
                sf.milestone(lay, xx, yy, z, np.array([self.sc.te[i], self.sc.tn[i]]),
                             -side * np.array([self.sc.le[i], self.sc.ln[i]]), self.P)
                self.log_extra.append(("milestone", i, side, 0, "mapped (OSM highway=milestone)", name or "", ""))
                self.stats["osm_milestones"] = self.stats.get("osm_milestones", 0) + 1

    def manual(self):
        path = getattr(self.sc, "work", self.sc.root) / "data/signs_manual.csv"
        if not path.exists():
            return
        for r in csv.DictReader(path.open()):
            sw_ = (r.get("switch") or "").strip()     # pass G: a row behind its own scenery switch (default on)
            if sw_ and (getattr(self.sc, "c", None) or {}).get(sw_, True) is False:
                continue
            i = self.row_of(float(r["station_m"]))
            if i is None:
                continue
            side = 1 if r["side"] == "L" else -1
            d_ = 1 if r["facing"] == "F" else -1
            mph = self.mph_at(i)
            kind = r["face"]
            if kind == "drop":
                # a sign the rules put where the films show none (13 Dec, Windy Corner): drop the rule-made signs
                # for that side and traffic within `size_mm` metres (default 30) of the station
                reach = int(float(r["size_mm"] or 30) / self.step)
                before = len(self.recs)
                self.recs = [q for q in self.recs if not (q["side"] == side and q["d"] == d_ and q["prio"] > 0 and
                                                          min(abs(q["i"] - i), self.n - abs(q["i"] - i)) <= reach)]
                self.stats["manual_dropped"] = self.stats.get("manual_dropped", 0) + before - len(self.recs)
                continue
            if kind == "belisha":
                # a Belisha beacon at a zebra the map does not have (15 Dec, 2022 road-car film pass: Kirk Michael's zebra
                # at 22,980, car2022 1330.3 s; the 2023 paint row 22,967): the same beacon as at a mapped zebra
                self.recs.append(dict(i=i, side=side, d=0, front=[], rear=[], basis=f"{r['basis']} (data/signs_manual.csv)",
                                      what="belisha", text=r["notes"], prio=0, f=None, pos=None, off=0.45, h0=None,
                                      posts="belisha", ignore_gap=True))
                self.stats["manual"] = self.stats.get("manual", 0) + 1
                continue
            if kind == "warn" and (r.get("size_mm") or "").strip():
                h_ = float(r["size_mm"]) / 1000          # a small triangle (pass G: Ballaugh's, tied to the railing)
                face = self.faces.add("warn", h_ * 2 / math.sqrt(3), h_, symbol=r["symbol"], **self.glyph_kw(r["symbol"]))
            elif kind == "warn":
                face = self.warn_face(r["symbol"], mph)
            elif kind == "chevron":
                w, h = (x / 1000 for x in _speed_key(self.c["chevron_mm"], max(mph, 30)))
                face = self.faces.add("chevron", w, h, right=side < 0, colour=r["symbol"] or "black")
            elif kind in ("give_way", "stop", "national", "no_overtaking", "mini_roundabout", "keep_left", "speed"):
                s = float(r["size_mm"] or 750) / 1000
                kw = {"mph": int(r["text"])} if kind == "speed" else {}
                face = self.faces.add(kind, s * (2 / math.sqrt(3) if kind == "give_way" else 1), s, **kw)
            else:
                x = float(r["size_mm"]) / 1000 / 6 if r["size_mm"] else self.c["x_height_m"]["plate"]
                face = self.text_face("plate", tuple(r["text"].split("|")), x)
            # column board (review-v0.28.0 1.5 / plan 8): the 13 Dec rows predate the reverse check's boards; yellow
            # where the film shows the face on a backing board (Windy Corner, 2023 onboard 1075.0 s)
            face = self.boarded(face, (r.get("board") or "").strip())
            h0_ = float(r["h0_m"]) if (r.get("h0_m") or "").strip() else None      # pass G: lower edge and offset
            off_ = float(r["off_m"]) if (r.get("off_m") or "").strip() else None
            self.add(i, side, d_, [face], basis=f"{r['basis']} (data/signs_manual.csv)", what=f"{kind}:{r['symbol'] or r['text']}",
                     text=r["notes"], prio=0, ignore_gap=True, h0=h0_, off=off_)
            self.stats["manual"] = self.stats.get("manual", 0) + 1

    # ------------------------------------------------------------------ choosing and drawing
    def thin(self):
        """Keep signs for the same traffic on the same side at least min_gap_m apart (higher priority wins)."""
        gap = int(self.c["min_gap_m"] / self.step)
        keep, taken = [], {}
        for r in sorted(self.recs, key=lambda r: r["prio"]):
            if not r["ignore_gap"] and r["d"] != 0:
                k = (r["side"], r["d"])
                rows = taken.setdefault(k, [])
                if any(min(abs(r["i"] - q), self.n - abs(r["i"] - q)) < gap for q in rows):
                    self.stats["dropped_too_close"] = self.stats.get("dropped_too_close", 0) + 1
                    continue
                rows.append(r["i"])
            keep.append(r)
        self.recs = sorted(keep, key=lambda r: r["i"])

    def _save_scaled(self, F):
        """Texture budget tier 2 (config/materials.yaml settings.sign_atlas_scale, set by texture_budget.signs): the same
        atlas drawn k times larger as sign_atlas_x<k>.png, identical layout and UVs; pipeline/textures.py sign_atlas
        reads it when the setting asks for it."""
        import texbudget
        from PIL import Image
        k = int(texbudget.load()["settings"].get("sign_atlas_scale", 1))
        if k <= 1:
            return
        F2 = Faces(px_per_m=F.ppm, width=F.width, pad=F.pad, scale=k)
        F2.items = dict(F.items)
        F2.pack()
        assert F2.img.shape[0] == k * F.img.shape[0] and F2.img.shape[1] == k * F.img.shape[1], "sign atlas x2 layout"
        for key, (px, py, w, h) in F.rects.items():
            assert F2.rects[key] == (k * px, k * py, k * w, k * h), f"sign atlas x{k}: {key} moved"
        Image.fromarray(F2.img, "RGBA").save(self.out / f"sign_atlas_x{k}.png")

    def draw(self, lay):
        F, P, sc, c = self.faces, self.P, self.sc, self.c
        F.pack()
        F.save(self.out)
        self._save_scaled(F)
        self.in_road = [x for x in self.in_road if x[0].get("what") == "tt_corner_board"]   # keep the boards placed before
        post = F.uv("#post")
        tris0 = 0
        for r in self.recs:
            i, side = r["i"], r["side"]
            t = np.array([sc.te[i], sc.tn[i]])
            lvec = np.array([sc.le[i], sc.ln[i]])
            pav = bool(sc.pav[i, 0 if side > 0 else 1]) if hasattr(sc, "pav") else False
            f = r["f"] if r["f"] is not None else -r["d"] * t
            f = np.asarray(f, float)
            f = f / np.linalg.norm(f) if np.linalg.norm(f) > 1e-9 else t          # a beacon faces nowhere
            wide = max([F.size_m(k)[0] for k in r["front"] + r["rear"]] or [0.3 if r["posts"] == "belisha" else 0.0])
            if r["pos"] is not None:
                xy = np.asarray(r["pos"], float)
            else:
                off = r["off"] if r["off"] is not None else (c["footway_offset_m"] if pav else c["edge_offset_m"])
                if pav and r["posts"] != "belisha":
                    off = max(off, c["footway_offset_m"])
                # the plate's own reach toward the road (review-v0.28.0 1.9): edge_offset_m is to the POST, so a plate
                # square to the road reaches half its width nearer. The backed boards of the reverse check (1.30 m
                # warnings, 0.94 m terminals) reached past the 0.6 m verge offset into the lane (19 signs placed in
                # the road, 136 moved by off_road). Set the post out so the plate's near edge is road_clearance_m
                # clear from the start; off_road stays as the fallback (curves, other parts of the course nearby).
                reach = wide / 2 * abs(float(np.array([-f[1], f[0]]) @ lvec))
                need = reach + float(c.get("road_clearance_m", 0.45)) + 0.01
                if (self.c.get("plate_clearance") or {}).get("enabled", True) and off < need:
                    off = need
                    self.stats["signs_set_out_for_plate"] = self.stats.get("signs_set_out_for_plate", 0) + 1
                xy = np.array([sc.pe[i], sc.pn[i]]) + lvec * side * (sc.half[i] + off)
            xy, r["moved"] = self.off_road(xy, np.array([-f[1], f[0]]), wide, lvec * side, r)
            xy = self.edge_clear(xy, np.array([-f[1], f[0]]), wide, r)
            z = float(self.surface(xy[0], xy[1])[0])
            h0 = r["h0"] if r["h0"] is not None else (c["footway_height_m"] if pav else self.mount_height(r))
            if r.get("h0_min") is not None and h0 < r["h0_min"]:     # on a bank's face: the plate clear over it (edge_clear)
                h0 = float(r["h0_min"])
            r["_place"] = (xy, z, f, h0)
        self.pair_level()
        for r in self.recs:
            xy, z, f, h0 = r.pop("_place")
            if r["posts"] == "belisha":
                self._belisha(lay, xy, z)
                continue
            r["h0_used"] = h0
            mesh = lay.mesh(KIND, MATERIAL, xy[0], xy[1])
            c_ = xy + f * (c["post_size_m"] / 2 + 0.01)
            right = np.array([-f[1], f[0]])
            top = z + h0
            width = 0.0
            for k in r["front"]:
                w, h = F.size_m(k)
                width = max(width, w)
                self._plate(mesh, c_, right, f, top, w, h, F.uv(k), F.uv(F.back(k)))
                top += h + c["plate_gap_m"]
            top_r = z + h0
            for k in r["rear"]:
                w, h = F.size_m(k)
                width = max(width, w)
                self._plate(mesh, c_ - f * 0.014, -right, -f, top_r, w, h, F.uv(k), None)
                top_r += h + c["plate_gap_m"]
            top = max(top, top_r) - c["plate_gap_m"]
            ps = c["post_size_m"]
            if r["posts"] == "legs":
                xs = (-width / 2 + 0.08, width / 2 - 0.08)
                ps = 0.05
            elif width > c["two_posts_over_m"]:
                xs = (-width / 2 + 0.2 * width, width / 2 - 0.2 * width)
            else:
                xs = (0.0,)
            r["post_xy"] = []
            for dx in xs:
                p = xy + right * dx
                _post(mesh, P, p, z - 0.3, top - 0.03, ps, f, post)
                r["post_xy"].append(p)
            r["z"] = z
            tris0 += 1
        # build check (review-v0.28.0 3.1): a back-to-back pair is one sign; the rear faces stand exactly behind the
        # front ones (draw stacks both from the same foot on the same post, so equal sizes = equal height and place)
        bad = [(r, p) for r in self.recs if r["rear"] for p in self.stack_faults(r)]
        self.stats["back_to_back_faults"] = len(bad)
        if bad and (self.c.get("back_to_back_check") or "fail") == "fail":
            raise RuntimeError("signs: back-to-back faces differ (config signs.yaml back_to_back_check):\n" + "\n".join(
                f"  {self.s_map[r['i']]:.0f} {'L' if r['side'] > 0 else 'R'} {r['what']}: {p}" for r, p in bad))
        fx_ = [x for x in getattr(self, "in_edge", []) if x[2]]
        if fx_:
            print(f"  signs: {len(fx_)} post(s) set out of a bank, hedge or wall face onto the verge: " + "; ".join(
                f"{self.s_map[r_['i']]:.0f} {'L' if r_['side'] > 0 else 'R'} {r_['what']} ({why_})" for r_, why_, _ in fx_), flush=True)
        ie_ = [x for x in getattr(self, "in_edge", []) if not x[2]]
        self.stats["signs_in_edge_face"] = len(ie_)
        if ie_:
            msg_ = "; ".join(f"{self.s_map[r_['i']]:.0f} {'L' if r_['side'] > 0 else 'R'} {r_['what']} ({why_})" for r_, why_, _ in ie_)
            print(f"  signs: {len(ie_)} post(s) still inside a bank, hedge or wall face: {msg_}", flush=True)
            if ((self.c.get("sign_in_edge") or {}).get("check") or "warn") == "fail":
                raise RuntimeError("signs: posts inside a bank, hedge or wall face (config signs.yaml sign_in_edge): " + msg_)
        self.stats["signs_drawn"] = tris0
        self.stats["sign_faces"] = len(F.items)
        self.stats["sign_atlas_px"] = f"{F.img.shape[1]}x{F.img.shape[0]}"

    def pair_key(self, r):
        """(limit, facing) of a speed-limit sign that may stand as one of a pair across the road, else None
        (config signs.yaml pair_level.kinds: speed_terminal rows "40|30" and hand rows "speed:40")."""
        kinds = tuple((self.c.get("pair_level") or {}).get("kinds", ["speed_terminal", "speed"]))
        what = str(r.get("what") or "")
        kind, _, arg = what.partition(":")
        if kind not in kinds or r.get("posts") == "belisha":
            return None
        lim = arg if arg else str(r.get("text") or "").split("|")[0]
        return ((lim.split() or [""])[0], r["d"])          # "50", also from "50 (covered: ...)"

    def pair_level(self):
        """One height and one level for each pair of speed-limit signs across the road (T-075, Chris's drive of 0.39.1,
        18 Dec 2026: "40mph signs are different heights at union mills", "unlevel 50 mph signs at start of cronk y
        voddy"). The cause: each sign took its lower edge from its own side (footway_height_m 2.1 m over a pavement,
        mount_by_kind 1.5 m on a verge) above the ground under its own post, so a pair with a pavement on one side
        stood 0.6 m apart (Union Mills 4,496: 2.10 L / 1.50 R, 0.69 m apart in the meshes; Cronk-y-Voddy 16,557 0.71 m;
        Ballacraine 12,199/12,209 0.86 m), and on sloping ground the two plates differed by the slope.
        The rule (config signs.yaml pair_level): two signs of the same limit for the same traffic on opposite sides
        within max_gap_m are a pair. Both take the higher of their two lower-edge heights (a pavement's 2.1 m headroom
        wins), measured above the carriageway edge on each side (not the verge under the post, which may be a bank or
        a ditch); then both plates are set level at the higher of the two, and never lower than their own height above
        their own ground. Where levelling would raise a plate more than max_raise_m over its own height (a steep
        cross-slope), each keeps the common height above its own carriageway edge instead (counted, not level).
        SEEN: the 2023 and 2022 films show the pairs at one height (Union Mills 2023 117.8 s, 2022 305.9 s; Cronk-y-Voddy
        2023 353.9 s). ESTIMATED: that the edge is the reference. enabled: false = as 0.39.1 (each sign on its own)."""
        cf = self.c.get("pair_level") or {}
        if not cf.get("enabled", False):
            return
        sc = self.sc
        gap = float(cf.get("max_gap_m", 15.0))
        max_raise = float(cf.get("max_raise_m", 0.8))
        span = float(self.s_map.max() - self.s_map.min())
        lap = span + self.step if span > 50000 else float("inf")
        cand = [r for r in self.recs if r.get("_place") is not None and self.pair_key(r) is not None]
        used = set()
        n_pairs = n_flat = 0
        raised = 0.0
        for a, ra in enumerate(cand):
            if id(ra) in used:
                continue
            best = None
            for rb in cand:
                if rb is ra or id(rb) in used or rb["side"] == ra["side"] or self.pair_key(rb) != self.pair_key(ra):
                    continue
                d = abs(float(self.s_map[ra["i"]]) - float(self.s_map[rb["i"]])) % lap
                d = min(d, lap - d)
                if d <= gap and (best is None or d < best[0]):
                    best = (d, rb)
            if best is None:
                continue
            rb = best[1]
            used |= {id(ra), id(rb)}
            pair = (ra, rb)
            edge = []
            for r in pair:
                i = r["i"]
                lv = np.array([sc.le[i], sc.ln[i]])
                p = np.array([sc.pe[i], sc.pn[i]]) + lv * r["side"] * max(float(sc.half[i]) - 0.2, 0.0)
                edge.append(float(self.surface(p[0], p[1])[0]))
            H = max(float(r["_place"][3]) for r in pair)
            foot = max(e + H for e in edge)
            foot = max([foot] + [float(r["_place"][1]) + float(r["_place"][3]) for r in pair])
            new = [foot - float(r["_place"][1]) for r in pair]
            if any(h - float(r["_place"][3]) > max_raise for h, r in zip(new, pair)):
                # a steep cross-slope: one height above each side's own edge, not level
                new = [max(e + H, float(r["_place"][1]) + float(r["_place"][3])) - float(r["_place"][1])
                       for e, r in zip(edge, pair)]
                n_flat += 1
            for h, r in zip(new, pair):
                xy, z, f, h0 = r["_place"]
                raised = max(raised, h - h0)
                r["_place"] = (xy, z, f, round(h, 3))
                r["pair_with"] = f"{float(sc.st[(rb if r is ra else ra)['i']]):.0f} {'L' if (rb if r is ra else ra)['side'] > 0 else 'R'}"
            n_pairs += 1
        self.stats["speed_pairs_levelled"] = n_pairs
        self.stats["speed_pairs_not_level_steep"] = n_flat
        self.stats["speed_pair_max_raise_cm"] = int(round(raised * 100))
        singles = [r for r in cand if id(r) not in used]
        self.stats["speed_signs_single"] = len(singles)
        # T-095: of those, the ones a film shows standing alone (data/sign_audit_t095.csv column single)
        self.stats["speed_signs_single_seen"] = sum(1 for r in singles if r.get("single"))

    @property
    def by_kind(self):
        return bool((self.c.get("mount_by_kind") or {}).get("enabled", False))

    def mount_height(self, r):
        """Lower edge of the lowest plate above the verge, by the kind of its lowest face (config signs.yaml
        `mount_by_kind`, TSRGD / Traffic Signs Manual ch. 4 practice; Chris 13 Dec: posts looked low). Off: the one
        `mount_height_m` for every sign, as 0.19.2."""
        mk = self.c.get("mount_by_kind") or {}
        if not mk.get("enabled", False):
            return float(self.c["mount_height_m"])
        kind = self.faces.items[r["front"][0]]["kind"] if r["front"] else ""
        by = mk.get("verge_m") or {}
        return float(by.get(kind, by.get("default", self.c["mount_height_m"])))

    def _edge_index(self):
        """Every bank, hedge and wall the build has drawn (Scenery.edge_log) at least sign_in_edge.min_edge_h_m tall,
        sampled every 0.5 m: (KD-tree of the samples, their station row, signed offset from the centre line, half-width,
        height, material). None when there is none."""
        if hasattr(self, "_eidx"):
            return self._eidx
        from scipy.spatial import cKDTree
        cf = self.c.get("sign_in_edge") or {}
        mats = tuple(cf.get("materials", ["bank", "bank_rock", "hedge", "stone_wall", "rock", "wall", "moor_bank"]))
        hmin = float(cf.get("min_edge_h_m", 0.8))
        pts, hw, hh, mt = [], [], [], []
        for d, h, w, mat, kind, base in list(getattr(self.sc, "edge_log", []) or []):
            if not str(mat).startswith(mats) or float(h) + float(base) < hmin:
                continue
            d = np.asarray(d, float)
            if len(d) < 2:
                continue
            s0 = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]
            si = np.arange(0.0, s0[-1] + 0.01, 0.5)
            pts.append(np.c_[np.interp(si, s0, d[:, 0]), np.interp(si, s0, d[:, 1])])
            hw += [float(w) / 2] * len(si)
            hh += [float(h) + float(base)] * len(si)
            mt += [str(mat)] * len(si)
        if not pts:
            self._eidx = None
            return None
        P_ = np.vstack(pts)
        i_, o_, _ = self.surface.station_offset(P_[:, 0], P_[:, 1])
        self._eidx = (cKDTree(P_), np.asarray(i_), np.asarray(o_, float), np.array(hw), np.array(hh), mt)
        return self._eidx

    def edge_clear(self, xy, right, wide, r):
        """Build check and fix (review-v0.30.0 finding 3 / plan 8: setting posts out for their plates moved the 1.30 m
        boards' posts to about 1.1 m from the edge, and about 19 stood behind the foot of a bank, hedge or wall 0.8 m or
        taller, e.g. 14,096 L, 28,833 L, 45,930 L, 51,404-51,929 L): a post whose distance from the road edge is past the
        road-side foot of an edge (config signs.yaml sign_in_edge: banks, hedges, walls at least min_edge_h_m tall, within
        along_m of it along the road, on its side) is set back toward the road until it stands clear_m in front of that
        foot, on the verge as the films show the signs (a sign in front of the hedge, its plate over the verge), but never
        nearer the road than the plate's clearance (road_clearance_m). If there is no room it stays and is listed
        (signs_in_edge_face; check: fail stops the build). SEEN: signs stand on the verge in front of the bank. ESTIMATED:
        clear_m. sign_in_edge.enabled: false = as 0.30.0 (no check, no move)."""
        cf = self.c.get("sign_in_edge") or {}
        if not cf.get("enabled", False):
            return xy
        ix = self._edge_index()
        if ix is None:
            return xy
        tree, ei, eo, ehw, ehh, emt = ix
        sc = self.sc
        i_, o_, _ = self.surface.station_offset(np.array([xy[0]]), np.array([xy[1]]))
        i_, o_ = int(i_[0]), float(o_[0])
        sg = 1.0 if o_ >= 0 else -1.0
        half = float(sc.half[i_])
        post_off = abs(o_) - half                                   # the post, metres beyond the road edge
        near = tree.query_ball_point(xy, float(cf.get("along_m", 1.5)) + 3.0)
        foot, what = None, ""
        for k in near:
            if eo[k] * sg <= 0:
                continue
            ft = abs(float(eo[k])) - float(sc.half[int(ei[k])]) - float(ehw[k])      # the edge's road-side foot
            back = ft + 2 * float(ehw[k])
            # along the road within along_m, and the post at or behind its foot (inside the face, or hidden behind it)
            dd = float(np.hypot(*(tree.data[k] - xy)))
            if dd * dd - (abs(float(eo[k])) - abs(o_)) ** 2 > float(cf.get("along_m", 1.5)) ** 2:
                continue
            if post_off > ft + float(cf.get("tolerance_m", 0.1)) and post_off < back + 3.0 and (foot is None or ft < foot):
                foot, what = ft, f"{emt[k]} {ehh[k]:.1f} m, foot at {ft:.2f} m, post at {post_off:.2f} m"
                e_h, e_hw = float(ehh[k]), max(float(ehw[k]), 0.3)
        if foot is None:
            return xy
        self.in_edge = getattr(self, "in_edge", [])
        need = wide / 2 * abs(float(np.asarray(right, float) @ np.array([sc.le[i_], sc.ln[i_]])))   # as draw's plate reach
        need = need + float(self.c.get("road_clearance_m", 0.45)) + 0.01
        to = foot - float(cf.get("clear_m", 0.25))
        if to < need - 0.01:
            # no verge in front of the edge wide enough for the plate's clearance (a bank or wall at the kerb, 0.2 m off):
            # the post stands as near the road as the plate allows, and where that is still in the edge's face it stands
            # on the face with its plate raised clear over the edge there (on_bank_raise; the films show plates at about
            # hedge-top height over a verge bank). Without it, listed as a fault.
            if not cf.get("no_room_to_clearance", True):
                self.in_edge.append((r, what + "; no room on the verge", False))
                return xy
            to = min(post_off, need)
            into = to - foot
            if cf.get("on_bank_raise", True) and into > float(cf.get("tolerance_m", 0.1)):
                lift_ = e_h * float(np.clip(into / e_hw, 0.0, 1.0)) + float(cf.get("plate_over_m", 0.1))
                r["h0_min"] = round(lift_, 2)
                self.stats["signs_raised_over_edge"] = self.stats.get("signs_raised_over_edge", 0) + 1
                self.in_edge.append((r, what + f"; no room: at {to:.2f} m, on the face, plate foot raised to {lift_:.2f} m", True))
            elif into > float(cf.get("tolerance_m", 0.1)):
                self.in_edge.append((r, what + "; no room on the verge", False))
            else:
                self.in_edge.append((r, what + f"; no room: set to {to:.2f} m, the plate's clearance, at the foot", True))
            if to >= post_off - 0.01:
                return xy
            self.stats["signs_in_edge_no_room_set_to_clearance"] = self.stats.get("signs_in_edge_no_room_set_to_clearance", 0) + 1
        else:
            self.in_edge.append((r, what + f"; set to {to:.2f} m", True))
        lv = np.array([sc.le[i_], sc.ln[i_]]) * sg
        self.stats["signs_set_in_front_of_edge"] = self.stats.get("signs_set_in_front_of_edge", 0) + 1
        r["edge_moved"] = round(post_off - to, 2)
        return np.asarray(xy, float) - lv * (post_off - to)

    def off_road(self, xy, right, wide, out, r):
        """Keep a sign clear of the carriageway (review-v16r 6: seven signs and a beacon drawn in the road).

        Three things put them there: the verge offset was taken to the POST, so a plate set square to the road hung
        half its width over it (a 2.2 m direction sign reached 0.5 m into the lane); give-way and stop signs are
        placed from the side road's mapped end, which lies on the course's own centre line where the side road
        leaves at a shallow angle or the mouth is wide; and bus stop flags stand at their mapped point. Here the
        sign's ends and post are measured against every part of the course nearby (not only its own station) and
        the sign is moved out, along the outward direction `out`, until its nearest edge is road_clearance_m
        beyond the road edge. The build's last guard (scenery.clear_carriageway) only deletes faces: it left
        posts without plates. Returns the position and how far it was moved."""
        sc = self.sc
        clear = float(self.c.get("road_clearance_m", 0.45))
        xy0 = np.asarray(xy, float).copy()
        xy = xy0.copy()
        ends = np.array([-wide / 2, 0.0, wide / 2])
        was_in = False
        for n_ in range(8):
            pts = xy[None, :] + ends[:, None] * right[None, :]
            i, o, along = self.surface.station_offset(pts[:, 0], pts[:, 1])
            short = np.where(np.abs(along) < 3.0, sc.half[i] + clear - np.abs(o), -1.0)
            k = int(np.argmax(short))
            if n_ == 0:
                was_in = bool((np.where(np.abs(along) < 3.0, sc.half[i] - np.abs(o), -1.0) > 0.02).any())
            if short[k] <= 0.005:
                break
            # outward at the offending point: away from the centre line there, else the sign's own outward side
            lv = np.array([sc.le[i[k]], sc.ln[i[k]]]) * (1.0 if o[k] > 0 else -1.0)
            if abs(o[k]) < 0.5 or float(lv @ out) < -0.2:
                lv = np.asarray(out, float)
            xy = xy + lv * (short[k] + 0.01)
        moved = float(np.hypot(*(xy - xy0)))
        if was_in:
            self.stats["signs_placed_in_the_road"] = self.stats.get("signs_placed_in_the_road", 0) + 1
            self.in_road.append((r, moved))
        if moved > 0.02:
            self.stats["signs_moved_clear_of_road"] = self.stats.get("signs_moved_clear_of_road", 0) + 1
        return xy, moved

    def _plate(self, mesh, c, right, f, z0, w, h, uv, back_uv):
        P = self.P
        a, b = c - right * w / 2, c + right * w / 2
        pts = [P(*a, z0), P(*b, z0), P(*b, z0 + h), P(*a, z0 + h)]
        u0, v0, u1, v1 = uv
        mesh.face(pts, np.array([*f, 0.0]), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        if back_uv is not None:
            a2, b2 = a - f * 0.007, b - f * 0.007
            pts = [P(*a2, z0), P(*b2, z0), P(*b2, z0 + h), P(*a2, z0 + h)]
            u0, v0, u1, v1 = back_uv
            mesh.face(pts, np.array([*(-f), 0.0]), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            if w > 0.35 and h > 0.3:        # two channel rails across the back, as UK sign plates are fixed
                bu = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                for zr in (z0 + h * 0.25, z0 + h * 0.75):
                    a3, b3 = a2 + right * 0.03 - f * 0.025, b2 - right * 0.03 - f * 0.025
                    a4, b4 = a2 + right * 0.03, b2 - right * 0.03
                    mesh.face([P(*a3, zr - 0.02), P(*b3, zr - 0.02), P(*b3, zr + 0.02), P(*a3, zr + 0.02)], np.array([*(-f), 0.0]), bu)
                    mesh.face([P(*a4, zr + 0.02), P(*b4, zr + 0.02), P(*b3, zr + 0.02), P(*a3, zr + 0.02)], np.array([0, 0, 1.0]), bu)
                    mesh.face([P(*a4, zr - 0.02), P(*b4, zr - 0.02), P(*b3, zr - 0.02), P(*a3, zr - 0.02)], np.array([0, 0, -1.0]), bu)

    def _belisha(self, lay, xy, z):
        """Belisha beacon: black-and-white banded pole and an amber globe (diagram 1001 crossings)."""
        F = self.faces
        mesh = lay.mesh(KIND, MATERIAL, xy[0], xy[1])
        band = F.uv(self._belisha_keys[0])
        amber = F.uv(self._belisha_keys[1])
        _post(mesh, self.P, xy, z - 0.3, z + 2.45, 0.1, np.array([1.0, 0.0]), band, v_span=(z - 0.3, z + 2.45))
        if self.c.get("belisha_globe", True):
            # T-042 (Chris's 17 Dec drive, Kirk Michael 22,944 m: "cube tops to zebra crossings"): the amber lamp is a
            # globe, about 0.3 m across, sitting on the pole top (SEEN in every Belisha beacon; size ESTIMATED)
            _globe(mesh, self.P, xy, z + 2.45 + 0.15, 0.15, amber)
        else:
            _post(mesh, self.P, xy, z + 2.45, z + 2.8, 0.3, np.array([0.7071, 0.7071]), amber, top=True)

    def run(self, lay):
        if not self.c.get("enabled", True):
            return {}
        sc = self.sc
        self.log_extra = []
        self._belisha_keys = (self.faces.add("stripes", 0.12, 2.75, bands=11),
                              self.faces.add("solid", 0.3, 0.3, colour=AMBER))
        divisions = []
        p = sc.root / "data/raw/iom_division.parquet"
        if p.exists():
            from scenery import load
            for r, g in load(p, sc.line.buffer(20000)):
                if r["subtype"] == "locality" and r.get("class") in ("city", "town", "village", "hamlet") and g.geom_type == "Point":
                    en, gv = _names(r)
                    divisions.append((r, g, r["class"], en, gv))
        film_chev, film_miles = [], []
        path = getattr(sc, "work", sc.root) / "data/roadside_reference.csv"
        if path.exists():
            for r in csv.DictReader(path.open()):
                if "chevron" in (r["notes"] or "").lower():
                    i = self.row_of((float(r["station_from_m"]) + float(r["station_to_m"])) / 2)
                    if i is not None:
                        film_chev.append((i, "red" in r["notes"].lower()))
                if r["feature"] == "milestone" and r["continuity"] != "intermittent":
                    i = self.row_of((float(r["station_from_m"]) + float(r["station_to_m"])) / 2)
                    if i is not None:
                        film_miles.append(i)
        osm_miles = []
        for r, g in sc.infra:
            if r["class"] == "milestone" and g.geom_type == "Point":
                i, o, along = self.surface.station_offset(np.array([g.x]), np.array([g.y]))
                i, o = int(i[0]), float(o[0])
                if abs(o) - sc.half[i] < 25 and abs(float(along[0])) < 3:
                    osm_miles.append((i, o, (r.get("names") or {}).get("primary")))
        self.speed_rules()
        self.place_rules(divisions)
        self.bend_rules(film_chev)
        juncs = self.junctions()
        self.stats["junctions"] = len(juncs)
        self.junction_rules(juncs, divisions)
        self.parish_load()
        self.audit_rules(juncs)
        self.parish_rules()
        self.give_way_rules(juncs)
        self.point_rules(getattr(sc, "places", []))
        bus = self.faces.add("bus_stop", 0.42, 0.56)
        for r in getattr(sc, "_sign_queue", []):
            r["front"] = [bus if k == "__bus__" else k for k in r["front"]]
            r["rear"] = [bus if k == "__bus__" else k for k in r["rear"]]
            self.recs.append(r)
            self.stats["bus_stop_flags"] = self.stats.get("bus_stop_flags", 0) + 1
        self.course_boards(film_miles, osm_miles, lay)
        self.film_audit()
        self.manual()
        self.race_period()
        self.thin()
        self.draw(lay)
        self.sign_pads(lay)
        self.write_log()
        return self.stats

    def sign_pads(self, lay):
        """Race-day pads round sign posts (0.29, review-v0.27.0 finding 4). pipeline/dressing.py film_padding queues each
        film pad "round a sign post" (data/raceday_survey.csv, SEEN) on sc._sign_pad_queue instead of drawing it on a
        post of its own; here it wraps the post of the nearest sign drawn within match_m (config/dressing.yaml
        race_day.sign_pads) on that side: a road sign, a direction sign, a bus stop flag or a TT corner board. No sign
        drawn there, no pad (13 of 20 in 0.27.0 stood alone once the sign audit removed their signs). The pad stops
        under the lowest plate. Station, side and colour SEEN; that it wraps this post ESTIMATED."""
        import street_furniture as sf
        sc = self.sc
        queue = list(getattr(sc, "_sign_pad_queue", []) or [])
        if not queue:
            return
        reach = float(getattr(sc, "_sign_pad_match_m", 15.0))
        posts = []                                   # (station, side +1/-1, [xy], z, plate foot above ground)
        for r in self.recs:
            if r.get("post_xy"):
                posts.append((float(sc.st[r["i"]]), r["side"], r["post_xy"], r["z"], float(r.get("h0_used") or 1.5), r))
        for i, side, xy, z, foot in self.extra_posts:
            posts.append((float(sc.st[i]), side, [xy], z, foot, None))
        L = float(sc.st[-1] - sc.st[0]) + self.step
        drawn = set()
        for q in queue:
            sd = 1 if q["side"] == "L" else -1
            near = []
            for k, (s_, side, xys, z, foot, r) in enumerate(posts):
                d = abs(s_ - q["st"])
                d = min(d, abs(L - d))
                if side == sd and d <= reach:
                    near.append((d, k))
            if not near:
                self.stats["sign_pads_no_sign_drawn"] = self.stats.get("sign_pads_no_sign_drawn", 0) + 1
                # named (review-v0.30.0 tooling gap 2: the log counted a lone pad without saying where): station, side,
                # its film row, in the stats line and as a signs.csv row
                where_ = f"{q['st']:.0f} {q['side']} ({q['src']}: {q['notes'][:50]})"
                self.stats["sign_pads_no_sign_at"] = "; ".join(filter(None, [self.stats.get("sign_pads_no_sign_at", ""), where_]))
                print(f"  sign pads: no sign drawn within {reach:.0f} m of the pad at {where_}", flush=True)
                i_ = int(np.argmin(np.abs(sc.st - q["st"])))
                self.log_extra.append(("race_pad_no_sign", i_, sd, 0, q["src"], f"{q['notes'][:60]} (no sign within {reach:.0f} m: not drawn)", ""))
                continue
            k = min(near)[1]
            if k in drawn:
                self.stats["sign_pads_already_padded"] = self.stats.get("sign_pads_already_padded", 0) + 1
                continue
            drawn.add(k)
            s_, side, xys, z, foot, r = posts[k]
            h = max(0.5, min(1.6, foot - 0.08))
            n_p = max(1, int(q.get("posts", 1)))
            if q.get("road_side") and len(xys) > n_p:
                # race_day.sign_pads.road_side_post (0.30.0): one pad on a two-post sign wraps the post nearer the road
                # (1,773 L, SEEN 2023 47.0-47.5 s: the road-side post of the Quarterbridge Road map sign), not the first
                i_ = int(np.argmin(np.abs(sc.st - s_)))
                xys = sorted(xys, key=lambda p: math.hypot(float(p[0]) - float(sc.pe[i_]), float(p[1]) - float(sc.pn[i_])))
            for p in xys[:n_p]:
                sf.bale_wrap(lay, float(p[0]), float(p[1]), z, None, None, self.P, h=h, look=q.get("look"))
            i = int(np.argmin(np.abs(sc.st - s_)))
            what = r["what"] if r is not None else "tt_corner_board"
            self.log_extra.append(("race_pad_on_sign", i, side, 0, q["src"], f"{q['notes'][:60]} (on {what})", ""))
            self.stats["sign_pads_drawn"] = self.stats.get("sign_pads_drawn", 0) + 1

    def write_log(self):
        F = self.faces
        with (self.out / "signs.csv").open("w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["station_m", "map_station_m", "side", "facing", "sign", "tsrgd_diagram", "faces", "size_m", "text", "basis", "moved_off_road_m", "lower_edge_m",
                         "single_seen"])
            for r in self.recs:
                kinds = [F.items[k]["kind"] for k in r["front"]]
                sizes = ["x".join(f"{v:.2f}" for v in F.size_m(k)) for k in r["front"]]
                diag = DIAGRAM.get(r["what"].split(":")[0], DIAGRAM.get(kinds[0] if kinds else "", ""))
                wr.writerow([f"{self.sc.st[r['i']]:.0f}", f"{self.s_map[r['i']]:.0f}", "L" if r["side"] > 0 else "R",
                             {1: "with course", -1: "against course", 0: "side road"}[r["d"]], r["what"], diag,
                             "+".join(kinds) + (" | rear " + "+".join(F.items[k]["kind"] for k in r["rear"]) if r["rear"] else ""),
                             " ".join(sizes), r["text"], r["basis"], f"{r.get('moved', 0.0):.2f}" if r.get("moved", 0) > 0.02 else "",
                             f"{r['h0_used']:.2f}" if r.get("h0_used") is not None else "", r.get("single", "")])
            for what, i, side, d_, basis, text, _ in self.log_extra:
                wr.writerow([f"{self.sc.st[i]:.0f}", f"{self.s_map[i]:.0f}", "L" if side > 0 else "R", "", what, "", "", "", text, basis])
        juncs = getattr(self, "junction_list", [])
        with (self.out / "sign_junctions.csv").open("w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["station_m", "map_station_m", "side", "class", "name", "manx_name", "route"])
            for j in juncs:
                wr.writerow([f"{self.sc.st[j['i']]:.0f}", f"{self.s_map[j['i']]:.0f}", "L" if j["side"] > 0 else "R",
                             j["cls"], j["name"], j["gv"], j["ref"]])


# The rule-made sign types the film audit decides (config signs.yaml sign_audit.modes; docs/sign-audit.md): type -> the
# `what` of its signs, and the build-log count it adjusts. Not here: the TT corner and mile boards (race data), the
# direction signs, street and place names (direction_audit), data/signs_manual.csv rows, the give-way road paint.
AUDIT_TYPES = {
    "speed_terminals": ("speed_terminal",),
    "speed_repeaters": ("speed_repeater",),
    "bend_warnings": ("bend_left", "bend_right", "double_bend_left", "double_bend_right"),
    "chevron_boards": ("chevron",),
    "junction_warnings": ("side_road_left", "side_road_right", "crossroads", "staggered_left", "staggered_right",
                          "signals_ahead", "mini_roundabout"),
    "give_way": ("give_way", "stop"),
    "school_signs": ("school",),
    "belisha": ("belisha",),
    "bus_stop_flags": ("bus_stop",),
    "mandatory_signs": ("turn_right", "turn_left", "keep_left", "one_way", "no_entry"),  # no rule makes these: film adds only
    "other_warnings": ("warning",),          # children, slippery, hump, two-way, ...: film adds only (reverse check)
    "other_boards": ("board",),              # non-road boards on posts (club, venue, car park): film adds only (0.29 pads)
}
AUDIT_STAT = {"speed_terminals": "speed_terminals", "bend_warnings": "bend_warnings", "chevron_boards": "chevron_boards",
              "junction_warnings": "junction_warnings", "school_signs": "school_signs", "belisha": "belisha_pairs",
              "bus_stop_flags": "bus_stop_flags"}

SIDE_W = {"motorway": 7.3, "trunk": 7.3, "primary": 7.0, "secondary": 6.5, "tertiary": 6.0,
          "unclassified": 5.0, "residential": 5.5, "living_street": 5.0, "service": 3.5}


def _runs(mask):
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    return np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)


def _post(mesh, P, p, z0, z1, s, f, uv, v_span=None, top=False, sides=None):
    """A post s across from z0 to z1: round (8 sides, galvanised tube; Chris 11 Dec: models looked flat) unless
    `sides` says otherwise; one side faces f. With v_span the texture wraps round it (banded poles)."""
    sides = sides or (4 if top else 8)
    right = np.array([-f[1], f[0]])
    r = s / 2 if sides == 4 else s / 2 * 1.08
    ang = np.linspace(0, 2 * np.pi, sides + 1)[:-1] + (np.pi / 4 if sides == 4 else np.pi / sides)
    corners = [p + (f * np.cos(a) + right * np.sin(a)) * r * (np.sqrt(2) if sides == 4 else 1.0) for a in ang]
    u0, v0, u1, v1 = uv
    for k in range(sides):
        a, b = corners[k], corners[(k + 1) % sides]
        n = (a + b) / 2 - p
        mesh.face([P(*a, z0), P(*b, z0), P(*b, z1), P(*a, z1)], np.array([*n, 0.0]),
                  [(u0 + (u1 - u0) * k / sides, v0), (u0 + (u1 - u0) * (k + 1) / sides, v0),
                   (u0 + (u1 - u0) * (k + 1) / sides, v1), (u0 + (u1 - u0) * k / sides, v1)] if v_span
                  else [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    if top or sides > 4:
        mesh.face([P(*q, z1) for q in corners], np.array([0, 0, 1.0]), [((u0 + u1) / 2, (v0 + v1) / 2)] * sides)


def _globe(mesh, P, p, zc, r, uv, n_lon=12, n_lat=7):
    """A globe of radius r centred at (p, zc): latitude rings of quads, triangles at the poles, with radial shading
    normals so it lights as a ball (Belisha beacon lamps). 12 x 7: 144 triangles."""
    u0, v0, u1, v1 = uv
    uc = ((u0 + u1) / 2, (v0 + v1) / 2)
    lat = np.linspace(-np.pi / 2, np.pi / 2, n_lat + 1)
    lon = np.linspace(0, 2 * np.pi, n_lon + 1)

    def unit(a, b):
        return np.array([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)])

    for i in range(n_lat):
        for j in range(n_lon):
            ns = [unit(lat[i], lon[j]), unit(lat[i], lon[j + 1]), unit(lat[i + 1], lon[j + 1]), unit(lat[i + 1], lon[j])]
            if i == 0:
                ns = [ns[0], ns[2], ns[3]]            # bottom cap: ns[0] and ns[1] are the same pole point
            elif i == n_lat - 1:
                ns = ns[:3]                           # top cap: ns[2] and ns[3] are the same pole point
            pts = [P(p[0] + n[0] * r, p[1] + n[1] * r, zc + n[2] * r) for n in ns]
            mesh.face(pts, np.mean(ns, axis=0), [uc] * len(pts), vn=[tuple(n) for n in ns])


# ---------------------------------------------------------------------------- bus stops (scenery.FURNITURE)
def bus_stop(sc, lay, x, y, z, i, side, P):
    """Queue a bus stop flag on its pole at a mapped stop (drawn with the other signs)."""
    if not hasattr(sc, "_sign_queue"):
        sc._sign_queue = []
    cfg = load_cfg(sc.root)
    if not cfg.get("enabled", True) or not cfg.get("bus_stop_flags", True):
        return
    t = np.array([sc.te[i], sc.tn[i]])
    sc._sign_queue.append(dict(i=int(i), side=1 if side > 0 else -1, d=1, front=["__bus__"], rear=["__bus__"],
                               basis="mapped bus stop (OSM); flag design estimated", what="bus_stop", text="", prio=1,
                               f=t, pos=(x, y), off=None, h0=2.0, posts=None, ignore_gap=True))
