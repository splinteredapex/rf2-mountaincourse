"""Named course landmarks (config/landmarks.yaml): the pubs, churches, bridges, memorials and huts riders
and drivers know the course by, placed where the map has them and given a hand-set look.

What is measured and what is not, for every landmark:
  position and footprint  from the map (OpenStreetMap via Overture buildings; Overture places for points)
  look (colours, height, tower, sign)  estimated, set by hand in config/landmarks.yaml
  race-day footbridges    position from the onboard film log (station), structure estimated

Kinds of entry:
  building   restyles a mapped building, found by `building:` (its map name), `place:` (a named map point;
             the building that contains it, or the nearest within within_m) or `station_ref:` + `side:`
             (every building beside that stretch of road, stations as in data/roadside_reference.csv).
             `tower:` adds a church tower (and spire).
  parapets   stone bridge walls on both sides of the road around a place or a station
  memorial   a stone memorial at a place, kept at least min_edge_m from the road edge
  footbridge a race-day footbridge across the road at a station (race-day layer)
  tramway    every mapped light railway near the road: ballast, rails, poles; rails set into the road
             where it crosses
  ground     a paved area beside the road seen in a film (car park, forecourt, town square): the ground
             between from_edge_m and to_edge_m beyond the road edge, over station_ref [from, to], on `side`,
             takes `material` (carpark, hardstanding). Read by Scenery before the ground is classified.
             `only_over: [lawn]`: only where the map's ground is one of those (the Bungalow's mapped grass as
             moor turf, leaving the car parks and the tram platform inside the strip as they are).
  clear      a place a film shows open (a churchyard in front of a church, a square): no trees, parked vehicles,
             tents or dressing between from_edge_m and to_edge_m over station_ref, on `side`. A ground entry
             with `clear: true` does both.
  wall       a boundary wall seen in a film: along station_ref [from, to] on `side`, beyond_edge_m from the
             road edge (one number, or [at the start, at the end]), height_m, look
  board      a plain name board on two posts (an entrance sign seen in a film): our own block lettering, no logo
  totem      a free-standing shop totem sign (a slab with a branding panel drawn by us on both faces, and a topper)
Any entry may name `switch: <key>`: a config/course.yaml scenery key that, when false, switches the entry off.
  tree       a named specimen tree on its mapped point (`map_tree:`, the map's land layer), species and height set;
             `trunk_pad:` race-day padding round its trunk. A road island (config/course.yaml road.islands) with the
             same map_tree is drawn round it (kerb, paved apron, grass) and the road's edge is pulled clear of it.
"""
from __future__ import annotations
import csv
import math
from pathlib import Path
import numpy as np
import shapely
import shapely.affinity
import shapely.ops
import yaml
from shapely.geometry import Point

from styles import Frame


class Landmarks:
    def __init__(self, sc, surface):
        self.sc, self.surface = sc, surface
        import corner_planting                     # T-102: scenery.corner_planting_t102 for this build
        corner_planting.set_switch(sc.c)
        path = sc.root / "config/landmarks.yaml"
        self.items = (yaml.safe_load(path.read_text()) or {}).get("landmarks", []) if path.exists() else []
        self.by_building: dict[int, dict] = {}
        self.rows = []
        names = [((r.get("names") or {}).get("primary") or "") if isinstance(r.get("names"), dict) else ""
                 for r, _ in sc.buildings]
        self._bnames = [n.lower() for n in names]
        self._places = {}
        for r, g in sc.places:
            nm = (r.get("names") or {}).get("primary") if isinstance(r.get("names"), dict) else None
            if nm and g.geom_type == "Point":
                self._places.setdefault(nm.lower(), g)
        for it in self.items:
            it["_found"] = []
            apply_remodel(it)                        # `remodel:` on (default): its keys replace the entry's (14 Dec)
            swap_looks(sc, it)                       # `looks_when: {switch, swap}` (15 Dec, pass E)
            if not switched_on(sc, it):              # `switch: <scenery key>` off: as if enabled: false (14 Dec)
                it["enabled"] = False
            kind = it.get("type", "building")
            if kind == "building" and it.get("enabled", True) is not False:   # enabled: false = switched off (14 Dec)
                for idx in self._match_buildings(it):
                    if idx not in self.by_building:
                        self.by_building[idx] = it
                        it["_found"].append(idx)
        self._move_to_road()

    def _move_to_road(self):
        """`move_to_road: {m, switch}` on a building entry: its mapped outline moved m metres straight towards the road
        (15 Dec, landmark pass E: the Cronk-ny-Mona house stands 18 m back on the map where the 2023 onboard shows it
        just above the road wall). ESTIMATED by its entry's notes; the lookups are rebuilt so every later step (edges,
        trees, dressing) sees the moved outline.
        `along_m` (T-086, 19 Dec 2026) moves it along the road as well, + the riders' way: the Crosby's mapped square
        stands about 24 m further on than the 2022 car film shows the pub (config/landmarks.yaml, docs/landmarks/the-crosby.md)."""
        sc, moved = self.sc, False
        for it in self.items:
            mv = it.get("move_to_road")
            if not mv or not it.get("_found") or it.get("enabled", True) is False or not switched_on(sc, mv):
                continue
            for idx in it["_found"]:
                r, g = sc.buildings[idx]
                c = g.centroid
                i, o, _ = self.surface.station_offset(np.array([c.x]), np.array([c.y]))
                i, o = int(i[0]), float(o[0])
                nrm = np.array([-self.surface.tn[i], self.surface.te[i]]) * np.sign(o)    # away from the road
                d = -nrm * float(mv.get("m", 0.0)) + np.array([self.surface.te[i], self.surface.tn[i]]) * float(mv.get("along_m", 0.0))
                sc.buildings[idx] = (r, shapely.affinity.translate(g, xoff=float(d[0]), yoff=float(d[1])))
                moved = True
        if moved:
            sc._prepare_building_context()

    # ------------------------------------------------------------------ matching
    def _station_index(self, ref):
        sc = self.sc
        x = float(sc.to_new(np.array([float(ref)]))[0]) if getattr(sc, "to_new", None) is not None else float(ref)
        s_map = sc.s_map if getattr(sc, "s_map", None) is not None else sc.st
        return int(np.argmin(np.abs(s_map - x)))

    def _ref_on_road(self, ref, tol_m=20.0):
        """True when station_ref `ref` is on the stations this build covers (a section build covers part of the lap)."""
        sc = self.sc
        x = float(sc.to_new(np.array([float(ref)]))[0]) if getattr(sc, "to_new", None) is not None else float(ref)
        s_map = sc.s_map if getattr(sc, "s_map", None) is not None else sc.st
        return bool(np.isfinite(x)) and float(np.min(np.abs(s_map - x))) <= tol_m

    def _place(self, name):
        return self._places.get(str(name).lower())

    def _match_buildings(self, it):
        sc = self.sc
        if it.get("map_id"):
            # T-120 (QA of lap 0.40.19, docs/reviews/qa-buildings-v0.40.19.md): the map outline by its Overture id (first
            # 8 characters or more; a list for several), as data/building_fronts.csv rows name them
            want = [str(m).strip() for m in (it["map_id"] if isinstance(it["map_id"], list) else [it["map_id"]])]
            return [i for i, (r_, g) in enumerate(sc.buildings)
                    if g.geom_type == "Polygon" and any(str(r_.get("id", "")).startswith(w) for w in want if w)]
        if it.get("building"):
            want = str(it["building"]).lower()
            hits = [i for i, n in enumerate(self._bnames) if n == want] or \
                   [i for i, n in enumerate(self._bnames) if n.startswith(want)]
            if len(hits) > 1:            # same name twice: the one nearest the road
                hits = [min(hits, key=lambda i: sc._bpolys[i].distance(sc.line))]
            return hits
        if it.get("place"):
            p = self._place(it["place"])
            if p is None:
                return []
            for i in sc._btree.query(p.buffer(1.0), predicate="intersects"):
                return [int(i)]
            near = sc._btree.query(p.buffer(it.get("within_m", 35.0)))
            if len(near):
                return [int(min(near, key=lambda i: sc._bpolys[i].distance(p)))]
            return []
        if it.get("station_ref") is not None:
            a, b = (it["station_ref"] if isinstance(it["station_ref"], list) else [it["station_ref"]] * 2)
            if max(float(a), float(b)) < float(sc.st[0]) - 30.0 or min(float(a), float(b)) > float(sc.st[-1]) + 30.0:
                return []                       # outside this section (the clamped index matched the end's buildings, 15 Dec)
            i0, i1 = self._station_index(a), self._station_index(b)
            out = []
            for i, g in enumerate(sc._bpolys):
                c = g.centroid
                k, o, _ = self.surface.station_offset(np.array([c.x]), np.array([c.y]))
                k, o = int(k[0]), float(o[0])
                side_ok = it.get("side", "B") == "B" or (it["side"] == "L") == (o > 0)
                # area_m2: [min, max] tells two neighbours on one stretch apart (Union Mills: the hall and the chapel)
                amin, amax = it.get("area_m2", [0.0, 1e9])
                if i0 - 30 <= k <= i1 + 30 and side_ok and abs(o) - sc.half[k] < it.get("within_m", 40.0) and amin <= g.area <= amax:
                    out.append(i)
            return out
        return []

    def for_building(self, idx):
        return self.by_building.get(idx)

    def canted(self, it, poly, surface):
        """The footprint with one corner cut off at 45 degrees (`canted_corner: {where: approach_road, w_m: 2.6}`):
        the corner between the wall facing the approaching riders and the wall along the road, or the one a
        compass bearing names (`bearing_deg`). MEASURED: the footprint. SEEN: that the corner is canted.
        ESTIMATED: the width of the cant."""
        sc = self.sc
        cc = it["canted_corner"] if isinstance(it["canted_corner"], dict) else {}
        ext = np.asarray(shapely.orient_polygons(poly).exterior.coords)[:-1, :2]
        cen = np.array([poly.centroid.x, poly.centroid.y])
        i, o, _ = surface.station_offset(np.array([cen[0]]), np.array([cen[1]]))
        i, o = int(i[0]), float(o[0])
        to_road = -np.sign(o or 1.0) * np.array([sc.le[i], sc.ln[i]])
        want = to_road - np.array([sc.te[i], sc.tn[i]])
        if cc.get("where") == "departure_road":
            want = to_road + np.array([sc.te[i], sc.tn[i]])
        if cc.get("bearing_deg") is not None:
            b = math.radians(float(cc["bearing_deg"]))
            want = np.array([math.sin(b), math.cos(b)])
        # cut the tip off with a line square to that direction: on a right-angled corner a cut w/2 deep leaves a
        # cant w wide (the footprint may have small steps at the corner, so no single vertex is moved)
        w = want / np.linalg.norm(want)
        n = np.array([-w[1], w[0]])
        top = float(((ext - cen) @ w).max())
        d = float(cc.get("w_m", 2.6)) / 2.0
        p0 = cen + w * (top - d)
        tip = shapely.Polygon([p0 - n * 50, p0 + n * 50, p0 + n * 50 + w * 50, p0 - n * 50 + w * 50])
        new = poly.difference(tip)
        ok = new.geom_type == "Polygon" and new.is_valid and new.area > 0.8 * poly.area
        print(f"canted corner: {it['name']}: {'cut' if ok else 'NOT CUT'}, area {poly.area:.0f} -> {new.area:.0f} m2")
        return shapely.simplify(new, 0.05) if ok else poly

    # ------------------------------------------------------------------ building extras
    def built(self, it, poly, style, lay, surface, P):
        from scenery import abox
        self.rows.append(self._row(it, poly.centroid, "building", style.get("source", "")))
        if it.get("model"):
            from landmark_models import MODELS
            MODELS[it["model"]](self, it, poly, style, lay, surface, P)
            self.rows[-1]["source"] = f"model {it['model']}; " + self.rows[-1]["source"]
            self.models = getattr(self, "models", 0) + 1
        bc = (it.get("style") or {}).get("bellcote")
        if bc and style.get("_geom"):
            # a stone bellcote on one gable (Marown new church, 2023 onboard 152.9 s: a gabled upstand with one arched
            # opening on the gable passed last). at: last | first (along the lap) | west
            g = style["_geom"]
            fr = g["frame"]
            ends = [fr.to_world(np.array([s_ * (fr.L - 0.35)]), np.array([0.0]))[0] for s_ in (-1, 1)]
            ks = [int(surface.station_offset(np.array([p[0]]), np.array([p[1]]))[0][0]) for p in ends]
            at = bc.get("at", "last")
            c = min(ends, key=lambda p: p[0]) if at == "west" else ends[int(np.argmax(ks)) if at == "last" else int(np.argmin(ks))]
            zb = g["eave"] + g["rise"] - 0.4
            w, d, h = float(bc.get("w", 1.3)), float(bc.get("d", 0.6)), float(bc.get("h", 2.2))
            hd = math.atan2(fr.v[1], fr.v[0])                    # the upstand lies across the ridge
            look = bc.get("look", style["wall"])
            abox(lay, "Buildings", look, c[0], c[1], zb, P, w, d, h, hd, top=False)
            for s_ in (-1, 1):                                    # the opening, dark, on both faces
                q0, q1 = c + fr.u * s_ * (d / 2 + 0.02) - fr.v * s_ * 0.22, c + fr.u * s_ * (d / 2 + 0.02) + fr.v * s_ * 0.22
                lay.look("Buildings", "trim_black", c[0], c[1], [P(*q0, zb + h * 0.4), P(*q1, zb + h * 0.4), P(*q1, zb + h * 0.85), P(*q0, zb + h * 0.85)],
                         np.array([*(fr.u * s_), 0.0]))
            a0, a1 = c - fr.v * (w / 2 + 0.08), c + fr.v * (w / 2 + 0.08)   # gabled cap
            for s_ in (-1, 1):
                e0, e1 = a0 + fr.u * s_ * (d / 2 + 0.08), a1 + fr.u * s_ * (d / 2 + 0.08)
                lay.look("Buildings", look, c[0], c[1], [P(*e0, zb + h), P(*e1, zb + h), P(*c, zb + h + w * 0.55)][::s_],
                         np.array([*(fr.u * s_), 0.3]), corners=False)
            for q_, s_ in ((a0, -1), (a1, 1)):
                e0, e1 = q_ - fr.u * (d / 2 + 0.08), q_ + fr.u * (d / 2 + 0.08)
                lay.look("Buildings", look, c[0], c[1], [P(*e0, zb + h), P(*e1, zb + h), P(*c, zb + h + w * 0.55)][::-s_],
                         np.array([*(fr.v * s_), 0.6]), corners=False)
        tw = (it.get("style") or {}).get("tower")
        if not tw:
            return
        fr = Frame(poly)
        size = float(tw.get("size", 4.5))
        ends = [fr.to_world(np.array([s_ * max(fr.L - size / 2, 0.0)]), np.array([0.0]))[0] for s_ in (-1, 1)]
        at = tw.get("at", "road")
        if at == "west":
            c = min(ends, key=lambda p: p[0])
        elif at == "far":
            c = max(ends, key=lambda p: Point(*p).distance(self.sc.line))
        else:
            c = min(ends, key=lambda p: Point(*p).distance(self.sc.line))
        z = float(surface(c[0], c[1])[0]) - 0.3
        h = float(tw.get("height", 16.0))
        hd = math.atan2(fr.u[1], fr.u[0])
        look = tw.get("look", style["wall"])
        abox(lay, "Buildings", look, c[0], c[1], z, P, size, size, h, hd)
        top = z + h
        if tw.get("battlements", True) and not tw.get("spire"):
            for dx in (-1, 1):
                for dy in (-1, 1):
                    q = c + fr.u * dx * (size / 2 - 0.35) + fr.v * dy * (size / 2 - 0.35)
                    abox(lay, "Buildings", look, q[0], q[1], top, P, 0.7, 0.7, 1.1, hd)
        sp = float(tw.get("spire", 0.0))
        cap = sp if sp else 0.0
        if cap:
            ax, ay = fr.u * size / 2, fr.v * size / 2
            corners = [c - ax - ay, c + ax - ay, c + ax + ay, c - ax + ay]
            apex = P(c[0], c[1], top + cap)
            for k in range(4):
                a, b = corners[k], corners[(k + 1) % 4]
                out = np.array([*((a + b) / 2 - c), 0.5])
                lay.look("Roofs", tw.get("spire_look", "lead_grey"), c[0], c[1], [P(*a, top), P(*b, top), apex], out, corners=False)

    # ------------------------------------------------------------------ standalone pieces
    def standalone(self, lay, surface, P):
        for it in self.items:
            kind = it.get("type", "building")
            if it.get("enabled", True) is False:       # a switched-off piece (0.20.0)
                continue
            try:
                if kind == "parapets":
                    self._parapets(it, lay, surface, P)
                elif kind == "memorial":
                    self._memorial(it, lay, surface, P)
                elif kind == "footbridge":
                    if self.sc.c["race_day"]:
                        self._footbridge(it, lay, surface, P)
                elif kind == "tramway":
                    self._tramway(it, lay, surface, P)
                elif kind == "map_bridges":
                    self._map_bridges(it, lay, surface, P)
                elif kind == "cabin":
                    from landmark_models import cabin
                    cabin(self, it, lay, surface, P)
                elif kind == "stand":
                    from landmark_models import stand
                    stand(self, it, lay, surface, P)
                elif kind == "lamp":
                    from landmark_models import lamp_standard
                    lamp_standard(self, it, lay, surface, P)
                elif kind == "wall":
                    self._wall_run(it, lay, surface, P)
                elif kind == "tree":
                    self._tree(it, lay, surface, P)
                elif kind == "pillar":
                    self._pillar(it, lay, surface, P)
                elif kind == "roundabout":
                    self._roundabout(it, lay, surface, P)
                elif kind == "board":
                    from landmark_models import name_board
                    name_board(self, it, lay, surface, P)
                elif kind == "gate":
                    from landmark_models import estate_gate
                    estate_gate(self, it, lay, surface, P)
                elif kind == "block_run":
                    from landmark_models import block_run
                    block_run(self, it, lay, surface, P)
                elif kind == "totem":
                    from landmark_models import totem
                    totem(self, it, lay, surface, P)
                elif kind in ("corner_nose", "clipped_row"):   # T-102 (pipeline/corner_planting.py); no row when off
                    import corner_planting
                    if getattr(corner_planting, kind)(self, it, lay, surface, P):
                        a_ = (it.get("pad") or {}).get("at") or ((it.get("clear") or [{}])[0].get("at")) \
                            or (it.get("points") or [[0, 0]])[0][:2]
                        self.rows.append(self._row(it, Point(float(a_[0]), float(a_[1])), kind, "film (T-102)"))
                elif kind == "clear" and it.get("circle"):   # T-105 slice 4: a circle round a map point
                    ce_, cn_ = (float(v) for v in it["circle"]["at"])
                    if float(np.min((self.sc.pe - ce_) ** 2 + (self.sc.pn - cn_) ** 2)) > 80.0 ** 2:
                        raise _NotFound
                    self.rows.append(self._row(it, Point(ce_, cn_), kind, "film"))
                elif kind in ("ground", "clear"):
                    rows = _rows(self.sc, it)
                    if len(rows) < 2:
                        raise _NotFound
                    k = int(rows[len(rows) // 2])
                    self.rows.append(self._row(it, Point(self.sc.pe[k], self.sc.pn[k]), kind, "film"))
            except _NotFound:
                self.rows.append(dict(name=it["name"], type=kind, status="NOT FOUND", station_m="", offset_m="",
                                      measured=it.get("measured", ""), estimated=it.get("estimated", ""), source=""))
        built_names = {r["name"] for r in self.rows}
        # a split building's rows carry its parts' names ("The Mitre, Kirk Michael (OKELL'S range)")
        built_names |= {r["name"].rsplit(" (", 1)[0] for r in self.rows if r.get("name", "").endswith(")")}
        for it in self.items:
            if it.get("type", "building") == "building" and it["_found"] and it["name"] not in built_names:
                self.rows.append(dict(name=it["name"], type="building", status="NOT BUILT (footprint on the road)", station_m="",
                                      offset_m="", measured=it.get("measured", ""), estimated=it.get("estimated", ""), source=""))
            if it.get("type", "building") == "building" and not it["_found"] and it.get("enabled", True) is not False:
                self.rows.append(dict(name=it["name"], type="building", status="NOT FOUND", station_m="", offset_m="",
                                      measured=it.get("measured", ""), estimated=it.get("estimated", ""), source=""))

    def _anchor(self, it):
        """Station index of an entry given by place or by station_ref."""
        if it.get("place"):
            p = self._place(it["place"])
            if p is None:
                raise _NotFound
            k, _, _ = self.surface.station_offset(np.array([p.x]), np.array([p.y]))
            return int(k[0]), p
        if it.get("station_ref") is not None:
            ref = np.atleast_1d(np.asarray(it["station_ref"], float))
            if ref.max() < float(self.sc.st[0]) - 5.0 or ref.min() > float(self.sc.st[-1]) + 5.0:
                raise _NotFound                 # outside this section (it stood at the section's end in a section build)
            return self._station_index(it["station_ref"]), None
        raise _NotFound

    def _tree(self, it, lay, surface, P):
        """A named specimen tree on its mapped point (`map_tree:` the name of a tree point in the map's land layer,
        e.g. the Jubilee Oak on the island at Braddan Bridge), drawn with the scenery's own tree model at full
        crown. height_m and species from the entry (ESTIMATED unless its notes say otherwise)."""
        from scenery import load
        sc = self.sc
        if it.get("stations"):
            self._station_trees(it, lay, surface, P)
            return
        if it.get("points"):
            # a group of trees at given map points (`points: [[e, n], ...]`, EPSG:27700; 0.20.0, the Governor's Dip exit)
            pts = [(float(e), float(n)) for e, n in it["points"]]
            reach = float(it.get("reach_m", 150.0))
            if min(float(np.min((sc.pe - x) ** 2 + (sc.pn - y) ** 2)) for x, y in pts) > reach ** 2:
                raise _NotFound
            hs = it.get("height_m", 14.0)
            sp = it.get("species", "oak")
            for k_, (x, y) in enumerate(pts):
                z = float(surface(np.array([x]), np.array([y]))[0])
                h_ = float(hs[k_ % len(hs)] if isinstance(hs, list) else hs)
                sc._tree(lay, x, y, z, P, h=h_, species=sp[k_ % len(sp)] if isinstance(sp, list) else sp, full=True,
                         named=isinstance(sp, str))        # one named species: the note's word for these trees (0.40.1)
            self.rows.append(self._row(it, Point(*pts[0]), "tree", f"{len(pts)} trees at map points; sizes estimated"))
            return
        want = str(it.get("map_tree", "")).lower()
        hits = load(sc.root / "data/raw/iom_land.parquet", sc.line.buffer(float(it.get("reach_m", 120.0))),
                    lambda r: r.get("subtype") == "tree" and isinstance(r.get("names"), dict)
                    and ((r["names"] or {}).get("primary") or "").lower() == want) if want else []
        if not hits:
            raise _NotFound
        p = hits[0][1]
        p = p if p.geom_type == "Point" else p.centroid
        x, y = p.x + float(it.get("shift_e_m", 0.0)), p.y + float(it.get("shift_n_m", 0.0))
        # A road island on the same map point (road.islands, build_track.road_islands pulls the road edge clear of
        # it): the kerbed grass island is drawn round the tree, which then stands on its map point.
        isl = next((i_ for i_ in getattr(sc, "road_islands", None) or []
                    if str(i_.get("map_tree", "")).lower() == want), None)
        if isl is not None:
            self._island(lay, surface, P, x, y, isl)
        # Never a trunk on the drivable road: where the built road covers the mapped point (Braddan before 13 Dec:
        # the oak fell 1.7 m inside the right edge because our road ran over the map's roundabout ring), hold it at
        # min_edge_m beyond the edge on its own side. With the island's road.islands entry the road clears it.
        note = "map point; size estimated" + ("; on its kerbed island" if isl is not None else "")
        k = int(np.argmin((sc.pe - x) ** 2 + (sc.pn - y) ** 2))
        o = float((x - sc.pe[k]) * sc.le[k] + (y - sc.pn[k]) * sc.ln[k])
        need = sc.half[k] + float(it.get("min_edge_m", 1.5))
        if abs(o) < need:
            side = 1.0 if o >= 0 else -1.0
            x, y = sc.pe[k] + sc.le[k] * side * need, sc.pn[k] + sc.ln[k] * side * need
            note += f"; held {need - abs(o):.1f} m off the map point, clear of the built road"
        z = float(surface(np.array([x]), np.array([y]))[0])
        sc._tree(lay, x, y, z, P, h=float(it.get("height_m", 14.0)), species=it.get("species", "oak"), full=True,
                 named=isinstance(it.get("species"), str))
        pad = it.get("trunk_pad")
        if pad:                              # race-day padding wrapped round the trunk (RaceDay: solid)
            from street_furniture import _octo
            r_, h_, band = float(pad.get("radius_m", 0.7)), float(pad.get("height_m", 1.6)), float(pad.get("band_m", 0.0))
            zb = z + (float(isl.get("dome_m", 0.22)) if isl is not None else 0.0) - 0.1
            _octo(lay, pad.get("look", "steel_white"), x, y, zb, zb + h_ - band, r_, P=P, kind="RaceDay", sides=10, top=band <= 0)
            if band > 0:
                _octo(lay, pad.get("band_look", "sign_red"), x, y, zb + h_ - band, zb + h_, r_, P=P, kind="RaceDay", sides=10)
        self.rows.append(self._row(it, Point(x, y), "tree", note))

    def _station_trees(self, it, lay, surface, P):
        """Trees read one by one from the films at lap stations (T-111, 19 Dec 2026: the Conker Fields' avenue and the K
        tree). `stations: [[station, side, beyond_edge_m, height_m?, species?], ...]`: the trunk's centre beyond_edge_m
        beyond the built road edge on side L or R at the lap station, never nearer than min_edge_m (no trunk on the
        tarmac); height_m and species default to the entry's (either may be a list, taken in turn). Drawn with the
        scenery's own tree (full crown, species kept as named, the trunk solid through collision.trunk_posts like
        every roadside trunk). `k_mark: {tree: i, ...}` paints a letter on tree i's trunk (_k_mark); `trunk_pad:` (race days,
        unless race_only: false) a padded board against that tree's road face. A tree whose station is off this build is skipped. `own_kind: true`: the run's tree kind is not
        applied to these trees (they are drawn with the species and height the entry gives)."""
        sc = self.sc
        hs, sps = it.get("height_m", 18.0), it.get("species", "oak")
        km = it.get("k_mark") or {}
        placed = []
        for j, row in enumerate(it["stations"]):
            st, side, be = float(row[0]), str(row[1]), float(row[2])
            if not self._ref_on_road(st, 5.0):
                continue
            h_ = float(row[3]) if len(row) > 3 and row[3] is not None else float(hs[j % len(hs)] if isinstance(hs, list) else hs)
            sp = str(row[4]) if len(row) > 4 and row[4] else (sps[j % len(sps)] if isinstance(sps, list) else sps)
            k = self._station_index(st)
            sgn = 1.0 if side == "L" else -1.0
            o = sc.half[k] + max(be, float(it.get("min_edge_m", 0.8)))
            x, y = sc.pe[k] + sgn * sc.le[k] * o, sc.pn[k] + sgn * sc.ln[k] * o
            z = float(surface(np.array([x]), np.array([y]))[0])
            before = {key: len(m.f) for key, m in lay.parts.items()}
            # `own_kind: true`: a tree the films read one by one is drawn as read. The run's tree kind (scenery.tree_kinds,
            # data/tree_kinds.csv) would otherwise drop it where a coarser row saw none (35,700-35,740 L "field fence"
            # against the avenue SEEN in two films) or swap its species for the run's named ones.
            tk_ = sc.c.get("tree_kinds")
            if it.get("own_kind", False) and isinstance(tk_, dict) and tk_.get("enabled", False):
                sc.c["tree_kinds"] = {**tk_, "enabled": False}
            try:
                sc._tree(lay, x, y, z, P, h=h_, species=sp, full=True, named=True)
            finally:
                sc.c["tree_kinds"] = tk_
            if tk_ is None:
                sc.c.pop("tree_kinds", None)
            placed.append((x, y))
            if km and int(km.get("tree", 0)) == j:
                tr = _trunk_rings(lay, before, x, y, z, P)
                if tr is None:
                    self.rows.append(dict(name=it["name"] + " (letter)", type="tree mark", status="NOT BUILT (no trunk)",
                                          station_m="", offset_m="", measured="", estimated="", source=""))
                else:
                    t_ = np.array([sc.pe[min(k + 1, len(sc.pe) - 1)] - sc.pe[max(k - 1, 0)],
                                   sc.pn[min(k + 1, len(sc.pn) - 1)] - sc.pn[max(k - 1, 0)]])
                    t_ /= max(float(np.linalg.norm(t_)), 1e-9)
                    to_road = -sgn * np.array([sc.le[k], sc.ln[k]])
                    a_ = math.radians(float(km.get("face_deg", 45.0)))
                    d_ = math.cos(a_) * to_road - math.sin(a_) * t_          # towards the road and the oncoming riders
                    _k_mark(lay, P, tr, z, d_, km, x, y)
                    pad = it.get("trunk_pad")
                    if pad and (not pad.get("race_only", True) or sc.c.get("race_day", False)):
                        # a padded board stood against the trunk's road face (SEEN 2023 onboard 726.3-726.45 s: a blue
                        # sheet about head height at the foot, square-edged, not a round wrap): width_m x height_m,
                        # thick_m, its foot clear of the root flare, leaning back onto the stem. Solid (RaceDay).
                        w_, hp_, t_k = float(pad.get("width_m", 0.9)), float(pad.get("height_m", 1.2)), float(pad.get("thick_m", 0.12))
                        cf_, rf_ = tr(z + 0.25)
                        cs_, rs_ = tr(z + hp_)
                        u_ = np.array([-d_[1], d_[0]]) * w_ / 2
                        foot = cf_ + d_ * (rf_ * 1.3 + t_k)
                        top_ = cs_ + d_ * (rs_ + t_k)
                        lk_ = pad.get("look", "sign_blue")
                        quads = []
                        for off in (0.0, -t_k):
                            f0, t0 = foot + d_ * off, top_ + d_ * off
                            quads.append([P(*(f0 - u_), z - 0.1), P(*(f0 + u_), z - 0.1), P(*(t0 + u_), z + hp_), P(*(t0 - u_), z + hp_)])
                        fr, bk = quads
                        for q_, n_ in ((fr, [*d_, 0.0]), (bk, [*(-d_), 0.0]),
                                       ([fr[1], bk[1], bk[2], fr[2]], [*(u_ / max(np.linalg.norm(u_), 1e-9)), 0.0]),
                                       ([fr[0], fr[3], bk[3], bk[0]], [*(-u_ / max(np.linalg.norm(u_), 1e-9)), 0.0]),
                                       ([fr[3], fr[2], bk[2], bk[3]], [0.0, 0.0, 1.0])):
                            lay.look("RaceDay", lk_, x, y, q_, np.array(n_, float), corners=False)
        if not placed:
            raise _NotFound
        self.rows.append(self._row(it, Point(*placed[0]), "tree", f"{len(placed)} trees at film stations; sizes estimated"))

    def _pillar(self, it, lay, surface, P):
        """A round stone pillar on a kerbed road island at a map point (`point: [e, n]`, EPSG:27700; Governor's Bridge,
        0.20.0). The island is the road.islands entry of the same name (`island:`), drawn as at Braddan; the pillar is a
        16-sided drum, radius_m and height_m, in `look`. Solid: a car that hits it stops."""
        sc = self.sc
        x, y = float(it["point"][0]), float(it["point"][1])
        if float(np.min((sc.pe - x) ** 2 + (sc.pn - y) ** 2)) > 30.0 ** 2:
            raise _NotFound                      # not in this section
        isl = next((i_ for i_ in getattr(sc, "road_islands", None) or []
                    if i_.get("name") == it.get("island") and i_.get("enabled", True)), None)
        dz = 0.0
        if isl is not None:
            self._island(lay, surface, P, x, y, isl)
            dz = float(isl.get("kerb_h_m", 0.10))
        from street_furniture import _octo
        z = float(surface(np.array([x]), np.array([y]))[0]) + dz - 0.05
        rb = it.get("rubble") or {}
        if rb.get("enabled", False):            # T-105 slice 3: the round whitewashed rubble drum the films show
            _rubble_pillar(lay, P, x, y, z, float(it.get("height_m", 1.3)), float(it.get("radius_m", 0.8)), rb)
        else:
            _octo(lay, it.get("look", "render_white"), x, y, z, z + float(it.get("height_m", 1.3)),
                  float(it.get("radius_m", 0.8)), P=P, kind="Walls", sides=16)
        self.rows.append(self._row(it, Point(x, y), "pillar", "point from the films and map (ESTIMATED)"))

    def _roundabout(self, it, lay, surface, P):
        """A raised roundabout island beside the course that the course does not go round (Governor's Bridge, 14 Dec):
        the course turns off before it, so the road is not reshaped; the island is drawn beyond the built edge instead.
        `point` (EPSG:27700): the map ring's centre. The centre is moved straight away from the course until the island's
        outer kerb (radius_m) stands clear_m beyond the built edge. Drawn: a junction tarmac pad out to pad_m round it
        (outside the course's carriageway only: the circulating lane and the arms' mouths), a low kerb and a paved apron
        (apron look), a raised centre (centre_radius_m, centre_kerb_m high) faced with alternating black and white kerb
        blocks and topped in red brick, bollards (`bollards`: [angle_deg, look] round the centre's edge; 0 deg = away
        from the course), and on race days a ring of black-wrapped round bales on the apron and a run of printed boards
        along the pad's far edge (`boards`: {from_deg, to_deg, look, height_m}). Faces of clear_kinds within the pad are
        left out (build_track), but not the island's own materials (keep_looks)."""
        sc = self.sc
        x0, y0 = float(it["point"][0]), float(it["point"][1])
        if float(np.min((sc.pe - x0) ** 2 + (sc.pn - y0) ** 2)) > 40.0 ** 2:
            raise _NotFound
        from street_furniture import _octo, round_bale
        R = float(it.get("radius_m", 4.5))
        Rc = float(it.get("centre_radius_m", 2.8))
        clear = float(it.get("clear_m", 0.3))
        near = np.flatnonzero((sc.pe - x0) ** 2 + (sc.pn - y0) ** 2 < 45.0 ** 2)

        def edge_gap(x, y):
            return float(np.min(np.hypot(sc.pe[near] - x, sc.pn[near] - y) - sc.half[near]))
        x, y, away, k = roundabout_centre(sc.pe, sc.pn, sc.le, sc.ln, sc.half, x0, y0, R, clear)
        moved = math.hypot(x - x0, y - y0)
        up = np.array([0.0, 0.0, 1.0])
        n = int(it.get("segments", 40))
        ang = np.linspace(0.0, 2 * np.pi, n + 1)[:-1] + away
        ca, sa = np.cos(ang), np.sin(ang)
        # a junction is near level: the pad and island at the height of the built road's edge on this side (the ground
        # model falls 5-6 m within 14 m of the hairpin here, where the films show the junction level to its far wall)
        flat = bool(it.get("flat", True))
        ke = np.array([sc.pe[k] + math.cos(away) * sc.half[k], sc.pn[k] + math.sin(away) * sc.half[k]])
        zc = float(surface(np.array([ke[0]]), np.array([ke[1]]))[0]) if flat else float(surface(np.array([x]), np.array([y]))[0])
        lift = float(it.get("pad_lift_m", 0.0))

        def zf(e, nn):
            return np.full(len(e), zc) if flat else surface(e, nn)
        # the pad meets the course at the course's own edge height (no step), easing to the level pad over join_m;
        # under the road's edge it stays 3 cm below the road surface
        join = float(it.get("join_m", 3.0))

        def zpad(e, nn):
            z = zf(e, nn) + lift
            for q_ in range(len(e)):
                kk = near[int(np.argmin(np.hypot(sc.pe[near] - e[q_], sc.pn[near] - nn[q_])))]
                g_ = float(np.hypot(sc.pe[kk] - e[q_], sc.pn[kk] - nn[q_]) - sc.half[kk])
                if g_ < join:
                    u_ = np.array([e[q_] - sc.pe[kk], nn[q_] - sc.pn[kk]])
                    u_ /= max(float(np.linalg.norm(u_)), 1e-9)
                    ep = np.array([sc.pe[kk], sc.pn[kk]]) + u_ * sc.half[kk]
                    ze = float(surface(np.array([ep[0]]), np.array([ep[1]]))[0])
                    w_ = float(np.clip(g_ / join, 0.0, 1.0))
                    z[q_] = (ze - (0.03 if g_ < 0 else 0.0)) * (1 - w_) + z[q_] * w_
            return z
        # junction pad: polar cells out to pad_m, left out where the course's carriageway (and 0.2 m) covers them
        pad = float(it.get("pad_m", 0.0))
        if pad > R:
            # T-098: the pad's reach, so a hedge's line stops at its edge (scenery.hedges_r4.mouth_cut)
            sc.landmark_pads = getattr(sc, "landmark_pads", []) + [(x, y, pad)]
            radii = np.linspace(R - 0.05, pad, max(int((pad - R) / 1.5), 2) + 1)
            m = lay.mesh("SideRoads", it.get("pad_look", "road_mouth"), x, y)
            for j in range(len(radii) - 1):
                r0, r1 = radii[j], radii[j + 1]
                for q in range(n):
                    q1 = (q + 1) % n
                    cm = (r0 + r1) / 2 * np.array([math.cos((ang[q] + ang[q] + 2 * np.pi / n) / 2),
                                                   math.sin((ang[q] + ang[q] + 2 * np.pi / n) / 2)])
                    if edge_gap(x + cm[0], y + cm[1]) < -float(it.get("pad_under_road_m", 1.5)):
                        continue                      # well under the course's own road (the pad runs on under its edge)
                    e = np.array([x + ca[q] * r0, x + ca[q1] * r0, x + ca[q1] * r1, x + ca[q] * r1])
                    nn = np.array([y + sa[q] * r0, y + sa[q1] * r0, y + sa[q1] * r1, y + sa[q] * r1])
                    zz = zpad(e, nn)
                    m.face([P(e[i], nn[i], zz[i]) for i in range(4)], up, uv=[((e[i] - x) / 4, (nn[i] - y) / 4) for i in range(4)])

            # the far rim: a low rubble wall on a stone skirt down to the ground (SEEN 2022 slow lap 3248-3253 s: a long
            # low wall along the far side, the land falling away beyond it), only away from the course
            wl = it.get("rim_wall") or {}
            if wl.get("enabled", True) and wl:
                wh, wt = float(wl.get("height_m", 1.0)), float(wl.get("thick_m", 0.45))
                look = wl.get("look", "stone_wall")
                mw = lay.mesh("Walls", look, x, y)
                ri, ro = pad, pad + wt
                for q in range(n):
                    q1 = (q + 1) % n
                    pi0, pi1 = np.array([x + ca[q] * ri, y + sa[q] * ri]), np.array([x + ca[q1] * ri, y + sa[q1] * ri])
                    po0, po1 = np.array([x + ca[q] * ro, y + sa[q] * ro]), np.array([x + ca[q1] * ro, y + sa[q1] * ro])
                    if min(edge_gap(*pi0), edge_gap(*pi1)) < float(wl.get("course_gap_m", 2.0)):
                        continue
                    # T-071: no rim wall across a junction layout's tarmac (Governor's Road's and Glencrutchery Road's
                    # mouths), with scenery.governors_roundabout_layout on; false = the whole rim as 0.40.4
                    jl_ = getattr(sc, "junction_layouts", None) if bool((getattr(sc, "c", None) or {}).get(
                        "governors_roundabout_layout", False)) else None
                    if jl_ is not None and bool(np.any(jl_.on_pad(np.array([pi0[0], pi1[0], (pi0[0] + pi1[0]) / 2]),
                                                                  np.array([pi0[1], pi1[1], (pi0[1] + pi1[1]) / 2]),
                                                                  float(wl.get("layout_gap_m", 0.6))))):
                        continue
                    seg = float(np.linalg.norm(pi1 - pi0))
                    zt = zc + lift + wh
                    g0, g1 = surface(np.array([po0[0], po1[0]]), np.array([po0[1], po1[1]])) - 0.3
                    g0, g1 = min(g0, zc - 0.1), min(g1, zc - 0.1)
                    inw = np.array([-(ca[q] + ca[q1]), -(sa[q] + sa[q1]), 0.0])
                    mw.face([P(*pi1, zc + lift - 0.05), P(*pi0, zc + lift - 0.05), P(*pi0, zt), P(*pi1, zt)], inw,
                            uv=[(seg, 0), (0, 0), (0, wh), (seg, wh)])
                    mw.face([P(*po0, g0), P(*po1, g1), P(*po1, zt), P(*po0, zt)], -inw,
                            uv=[(0, g0 - zt), (seg, g1 - zt), (seg, 0), (0, 0)])
                    mw.face([P(*pi0, zt), P(*po0, zt), P(*po1, zt), P(*pi1, zt)], up, uv=[(0, 0), (0, wt), (seg, wt), (seg, 0)])

        def ring(r, h):
            e, nn = x + ca * r, y + sa * r
            return [P(e[q], nn[q], z_) for q, z_ in enumerate(zf(e, nn) + lift + h)], e, nn
        kh = float(it.get("kerb_h_m", 0.06))
        ch = float(it.get("centre_kerb_m", 0.18))
        apron = it.get("apron_look", "kerb")
        # outer kerb face and the apron (setts in the films; drawn in the kerb look)
        prof = [(R, -0.02, apron), (R - 0.08, kh, apron), (Rc + 0.02, kh, None)]
        rings = [ring(r, h) for r, h, _ in prof]
        for j in range(len(prof) - 1):
            m = lay.mesh("SideRoads", prof[j][2], x, y)
            (a, ae, an), (b, be, bn) = rings[j], rings[j + 1]
            for q in range(n):
                q1 = (q + 1) % n
                m.face([a[q], a[q1], b[q1], b[q]], up, uv=[((ae[q] - x) / 2, (an[q] - y) / 2), ((ae[q1] - x) / 2, (an[q1] - y) / 2),
                                                          ((be[q1] - x) / 2, (bn[q1] - y) / 2), ((be[q] - x) / 2, (bn[q] - y) / 2)])
        # the centre's face: black and white kerb blocks, one look per segment
        lo, hi = ring(Rc, kh), ring(Rc, ch)
        for q in range(n):
            q1 = (q + 1) % n
            look = it.get("chevron_looks", ["kerb", "board_black"])[q % 2]
            nrm = np.array([ca[q] + ca[q1], sa[q] + sa[q1], 0.0])
            lay.mesh("SideRoads", look, x, y).face([lo[0][q], lo[0][q1], hi[0][q1], hi[0][q]], nrm,
                                                    uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        # red brick top, a shallow dome
        top = it.get("centre_look", "bld_brick")
        t0, t0e, t0n = hi
        t1, t1e, t1n = ring(0.55 * Rc, ch + 0.08)
        m = lay.mesh("SideRoads", top, x, y)
        for q in range(n):
            q1 = (q + 1) % n
            m.face([t0[q], t0[q1], t1[q1], t1[q]], up, uv=[((t0e[q] - x) / 2, (t0n[q] - y) / 2), ((t0e[q1] - x) / 2, (t0n[q1] - y) / 2),
                                                          ((t1e[q1] - x) / 2, (t1n[q1] - y) / 2), ((t1e[q] - x) / 2, (t1n[q] - y) / 2)])
        apex = P(x, y, zc + lift + ch + 0.12)
        for q in range(n):
            q1 = (q + 1) % n
            m.face([t1[q], t1[q1], apex], up, uv=[((t1e[q] - x) / 2, (t1n[q] - y) / 2), ((t1e[q1] - x) / 2, (t1n[q1] - y) / 2), (0.0, 0.0)])
        # bollards on the centre's rim
        zt = zc + lift + ch
        for b in it.get("bollards") or []:
            a_ = away + math.radians(float(b[0]))
            bx, by = x + math.cos(a_) * (Rc - 0.35), y + math.sin(a_) * (Rc - 0.35)
            _octo(lay, b[1], bx, by, zt, zt + float(b[2]) if len(b) > 2 else zt + 1.0, 0.16, P=P, kind="Furniture", sides=8)
        # race days: black-wrapped round bales on the apron round the centre; boards along the pad's far edge
        if sc.c.get("race_day"):
            bl = it.get("bales") or {}
            if bl.get("enabled", True):
                rb = Rc + float(bl.get("beyond_centre_m", 0.75))
                nb = max(int(2 * math.pi * rb / float(bl.get("every_m", 1.35))), 4)
                for q in range(nb):
                    a_ = away + 2 * math.pi * q / nb
                    bx, by = x + math.cos(a_) * rb, y + math.sin(a_) * rb
                    t = np.array([-math.sin(a_), math.cos(a_)])
                    import street_furniture as sf2_
                    if sf2_.race_models().get("island_sacks"):
                        # T-105 race_day.models.island_sacks: soft black bales slumped against each other, as the film
                        # shows the ring (2023 onboard 1241.4 s), not drums; false = the round bales as 0.40.7
                        sf2_.bale_sack(lay, bx, by, zc + lift + kh, t, P, length=float(bl.get("every_m", 1.35)) * 1.08,
                                       width=0.95, h=0.8, look=bl.get("look", "bale_black_wrap"), seed=q)
                        continue
                    round_bale(lay, bx, by, zc + lift + kh, t, P, d=float(bl.get("d_m", 1.0)), length=1.15,
                               look=bl.get("look", "bale_black_wrap"))
            bd = it.get("boards") or {}
            if bd.get("enabled", True) and bd:
                rb = float(bd.get("radius_m", pad + 0.3))
                a0, a1 = math.radians(float(bd["from_deg"])), math.radians(float(bd["to_deg"]))
                nseg = max(int(abs(a1 - a0) * rb / 2.5), 1)
                h = float(bd.get("height_m", 1.1))
                look = bd.get("look", "board_blue")
                for q in range(nseg):
                    b0, b1 = away + a0 + (a1 - a0) * q / nseg, away + a0 + (a1 - a0) * (q + 1) / nseg
                    p0 = np.array([x + math.cos(b0) * rb, y + math.sin(b0) * rb])
                    p1 = np.array([x + math.cos(b1) * rb, y + math.sin(b1) * rb])
                    if min(edge_gap(*p0), edge_gap(*p1)) < 0.3:
                        continue                      # never across the course
                    z0 = z1 = zc + lift
                    import street_furniture as sf3_
                    if sf3_.race_models().get("ring_boards_ground"):
                        # T-105 race_day.models.ring_boards_ground: a board stands only where the ground under both its
                        # ends is within 0.3 m of the island's level (0.40.5-0.40.7: a board past the pad's edge stood up
                        # to 1.9 m above the falling ground, read as a tall blue board on end at the ring's edge,
                        # 59,848-59,852; the film's boards stand on the level, 2023 onboard 1241.4-1241.9 s).
                        # false = every segment at the island's height, as 0.40.7
                        g0 = float(surface(np.array([p0[0]]), np.array([p0[1]]))[0])
                        g1 = float(surface(np.array([p1[0]]), np.array([p1[1]]))[0])
                        if max(abs(g0 - z0), abs(g1 - z0)) > 0.3:
                            sc.stats["ring_boards_off_level"] = sc.stats.get("ring_boards_off_level", 0) + 1
                            continue
                    mid = (p0 + p1) / 2
                    inward = np.array([x, y]) - mid
                    inward /= max(np.linalg.norm(inward), 1e-9)
                    mb = lay.mesh("RaceDay", look, x, y)
                    for s_ in (1, -1):         # both faces (front to the road, back to the field)
                        pts = [P(*p0, z0 - 0.05), P(*p1, z1 - 0.05), P(*p1, z1 + h), P(*p0, z0 + h)]
                        mb.face(pts if s_ > 0 else pts[::-1], np.array([*(inward * s_), 0.0]),
                                uv=[(0, 0), (1, 0), (1, 1), (0, 1)] if s_ > 0 else [(0, 1), (1, 1), (1, 0), (0, 0)])
        if sc.c.get("race_day"):
            self._roundabout_raceday(it, lay, surface, P, x, y, zc + lift, away, k, edge_gap)
        kinds = list(it.get("clear_kinds") or [])
        if kinds:
            keep = {apron, top, "board_black", "kerb", it.get("pad_look", "road_mouth"), "bale_black_wrap",
                    (it.get("boards") or {}).get("look", "board_blue")} | {b[1] for b in it.get("bollards") or []}
            # T-105 (config/dressing.yaml race_day.models.island_bales): the ring of black-wrapped bales the films show
            # round Governor's island (2023 onboard 1241.4-1241.8 s, about ten) is drawn in the round_bale_form material
            # (bale_wrap_gloss) since 0.33, which the clearing did not keep: so the ring was cleared away. false = as 0.40.5
            import street_furniture as sf_
            if sf_.race_models().get("island_bales", False):
                keep |= {(sf_.BALE_FORM.get("look_map") or {}).get("bale_black_wrap", "bale_black_wrap")}
            clear_r = float(it.get("clear_radius_m", pad if pad > R else R + 0.5))
            sc.extra_island_clear = getattr(sc, "extra_island_clear", []) + [(x, y, clear_r, kinds, keep)]
        self.rows.append(self._row(it, Point(x, y), "roundabout",
                                   f"map ring centre moved {moved:.1f} m away from the course to clear the built edge (ESTIMATED)"))

    def _roundabout_raceday(self, it, lay, surface, P, x, y, zp, away, k, edge_gap):
        """Race-day pieces of a roundabout landmark placed from the films (angles in degrees from `away`, the direction
        from the course to the island; radii from the island's centre; everything on the level pad at zp):
        `marshals`: {from_deg, to_deg, radius_m, count, chairs}: marshals standing in a row facing the island (drawn by
        pipeline/crowds.py from sc.landmark_people), a white plastic chair beside each `chairs` one;
        `crowd_barrier`: {from_deg, to_deg, radius_m, people, people_back_m}: yellow crowd barrier panels along the arc
        and people standing behind them;
        `closure`: {station_m, side, beyond_m, cones, cone_every_m, board}: a road closed with a row of cones across the
        side carriageway and a red board (at a course station, beyond_m past the built edge on `side`)."""
        sc = self.sc
        from landmark_models import _abox
        from street_furniture import _octo
        people = getattr(sc, "landmark_people", None)
        if people is None:
            people = sc.landmark_people = []
        st_here = float(sc.st[k])

        def at(deg, r):
            a_ = away + math.radians(float(deg))
            return x + math.cos(a_) * r, y + math.sin(a_) * r
        mk = it.get("marshals") or {}
        if mk.get("enabled", True) and mk:
            n_ = int(mk.get("count", 5))
            for q in range(n_):
                deg = float(mk["from_deg"]) + (float(mk["to_deg"]) - float(mk["from_deg"])) * (q + 0.5) / n_
                px, py = at(deg, float(mk.get("radius_m", 11.8)))
                people.append((px, py, zp, (x - px, y - py), "marshal", st_here))
                if q < int(mk.get("chairs", 0)):
                    cx, cy = at(deg + float(mk.get("chair_deg", 3.0)), float(mk.get("radius_m", 11.8)) + 0.3)
                    hd = math.atan2(y - cy, x - cx)
                    _abox(lay, "RaceDay", "steel_white", cx, cy, zp + 0.42, P, 0.44, 0.44, 0.05, hd)      # seat
                    bx, by = cx - math.cos(hd) * 0.2, cy - math.sin(hd) * 0.2
                    _abox(lay, "RaceDay", "steel_white", bx, by, zp + 0.47, P, 0.05, 0.44, 0.42, hd)      # back
                    _abox(lay, "RaceDay", "steel_white", cx, cy, zp, P, 0.40, 0.40, 0.42, hd, top=False)  # legs, as a skirt
        cb = it.get("crowd_barrier") or {}
        if cb.get("enabled", True) and cb:
            r = float(cb.get("radius_m", 12.6))
            a0, a1 = float(cb["from_deg"]), float(cb["to_deg"])
            m_ = max(int(abs(math.radians(a1 - a0)) * r / 1.0), 2)
            pts = np.array([at(a0 + (a1 - a0) * q / m_, r) for q in range(m_ + 1)])
            ok = np.array([edge_gap(*p_) > 0.5 for p_ in pts])
            if ok.all():
                sc._panels(lay, pts, "barrier_yellow", lambda e, n: np.full(len(np.atleast_1d(e)), zp), P)
            n_ = int(cb.get("people", 0))
            for q in range(n_):
                deg = a0 + (a1 - a0) * (q + 0.5) / max(n_, 1)
                px, py = at(deg, r + float(cb.get("people_back_m", 0.5)))
                people.append((px, py, zp, (x - px, y - py), "spectator", st_here))
        cl = it.get("closure") or {}
        if cl.get("enabled", True) and cl:
            i = int(np.argmin(np.abs(sc.st - float(cl["station_m"]))))
            sgn = 1.0 if cl.get("side", "L") == "L" else -1.0
            nrm = np.array([sc.le[i], sc.ln[i]]) * sgn
            tang = np.array([sc.te[i], sc.tn[i]])
            b0 = np.array([sc.pe[i], sc.pn[i]]) + nrm * (sc.half[i] + float(cl.get("beyond_m", 2.0)))
            surf = surface
            if cl.get("on_pads_t105_4", False) and hasattr(sc, "_on_pads"):
                # T-105 slice 4: the cones and board stand on the A18's own tarmac (T-071's fourth part laid it under
                # them; on the ground model they stood 0.04-0.40 m into it). false = on the ground, as lap 0.40.15
                surf = sc._on_pads(surface)
            n_c, ev = int(cl.get("cones", 4)), float(cl.get("cone_every_m", 1.6))
            for q in range(n_c):
                c_ = b0 + nrm * q * ev
                zc_ = float(surf(np.array([c_[0]]), np.array([c_[1]]))[0])
                _octo(lay, "sign_red", c_[0], c_[1], zc_, zc_ + 0.04, 0.2, P=P, kind="RaceDay", sides=4)
                _octo(lay, "sign_red", c_[0], c_[1], zc_ + 0.04, zc_ + 0.72, 0.16, 0.03, P=P, kind="RaceDay", sides=8, top=False)
                _octo(lay, "steel_white", c_[0], c_[1], zc_ + 0.38, zc_ + 0.5, 0.093, 0.075, P=P, kind="RaceDay", sides=8, top=False)
            if cl.get("board", True):
                c_ = b0 + nrm * (n_c * ev * 0.5) + tang * 1.2
                zc_ = float(surf(np.array([c_[0]]), np.array([c_[1]]))[0])
                hd = math.atan2(tang[1], tang[0])
                _abox(lay, "RaceDay", "sign_red", c_[0], c_[1], zc_ + 0.35, P, 0.06, 1.1, 0.75, hd)
                _abox(lay, "RaceDay", "steel_grey", c_[0], c_[1], zc_, P, 0.5, 1.0, 0.05, hd)

    def _island(self, lay, surface, P, x, y, isl):
        """A round road island at (x, y): a pale mountable kerb and paved apron (face sloped at 45 degrees, kerb_h_m
        high, apron_m wide) round a grass top that rises to dome_m in the middle. Drawn as SideRoads (drivable ground with
        collision, never cleared off the road): a car that runs onto it rides up the kerb, it is not a wall.
        SEEN (2023 onboard 75.4-76.2 s, Braddan): a pale paved ring round a small grass circle, the oak in the middle.
        ESTIMATED: every size."""
        R = float(isl["radius_m"])
        kh, kw = float(isl.get("kerb_h_m", 0.10)), float(isl.get("apron_m", 0.30))
        dome = float(isl.get("dome_m", 0.22))
        n = int(isl.get("segments", 36))
        ang = np.linspace(0.0, 2 * np.pi, n + 1)[:-1]
        ca, sa = np.cos(ang), np.sin(ang)

        def ring(r, h):
            e, nn = x + ca * r, y + sa * r
            return [P(e[k], nn[k], z_) for k, z_ in enumerate(surface(e, nn) + h)], e, nn

        up = np.array([0.0, 0.0, 1.0])
        # kerb: foot sunk 3 cm, 45-degree face, then the flat paved apron; grass from its inside edge to the dome
        g = max(R - kw, 0.5)                 # grass radius
        prof = [(R, -0.03, "kerb"), (R - kh - 0.03, kh, "kerb"), (g, kh, "lawn"), (g - 0.05, kh - 0.02, "lawn"),
                (0.6 * g, 0.55 * dome + 0.45 * (kh - 0.02), "lawn"), (0.3 * g, 0.9 * dome, "lawn")]
        rings = [ring(r, h) for r, h, _ in prof]
        for j in range(len(prof) - 1):
            mat = prof[j][2]
            m = lay.mesh("SideRoads", mat, x, y)
            (a, ae, an), (b, be, bn) = rings[j], rings[j + 1]
            for k in range(n):
                k1 = (k + 1) % n
                pts = [a[k], a[k1], b[k1], b[k]]
                uv = [((ae[k] - x) / 2, (an[k] - y) / 2), ((ae[k1] - x) / 2, (an[k1] - y) / 2),
                      ((be[k1] - x) / 2, (bn[k1] - y) / 2), ((be[k] - x) / 2, (bn[k] - y) / 2)]      # 2 m a tile
                m.face(pts, up, uv=uv)
        top, te_, tn_ = rings[-1]
        zc = float(surface(np.array([x]), np.array([y]))[0]) + dome
        m = lay.mesh("SideRoads", "lawn", x, y)
        for k in range(n):
            k1 = (k + 1) % n
            m.face([top[k], top[k1], P(x, y, zc)], up, uv=[((te_[k] - x) / 2, (tn_[k] - y) / 2), ((te_[k1] - x) / 2, (tn_[k1] - y) / 2), (0.0, 0.0)])
        self.rows.append(self._row({"name": isl.get("name", "road island"),
                                    "measured": f"centre on the map point, kerb radius {R} m (config/course.yaml road.islands)",
                                    "estimated": "kerb radius, kerb and grass sizes"}, Point(x, y), "island", "map point"))

    def _wall_run(self, it, lay, surface, P):
        sc = self.sc
        rows = _rows(sc, it)
        if len(rows) < 2:
            raise _NotFound
        side = 1.0 if it.get("side", "L") == "L" else -1.0
        be = it.get("beyond_edge_m", 1.5)
        be = np.linspace(float(be[0]), float(be[1]), len(rows)) if isinstance(be, list) else np.full(len(rows), float(be))
        w = float(it.get("width_m", 0.4))
        o = sc.half[rows] + be + w / 2
        d = np.c_[sc.pe[rows] + side * sc.le[rows] * o, sc.pn[rows] + side * sc.ln[rows] * o]
        mat_ = it.get("material")
        if mat_ and it.get("material_switch") and sc.c.get(it["material_switch"], True) is False:
            mat_ = None
        if mat_ and hasattr(sc, "_wall"):
            # a wall in a scenery wall material, drawn as the survey's walls (texture, coping, near detail): the Swan's
            # corner wall in wall_white, the whitewashed rubble the film shows (scenery.swan_wall_rubble; 2023 onboard
            # 775.3-775.8 s), where the atlas look render_white drew smooth render. `note` names its coping.
            note0_ = getattr(sc, "_edge_note", None)
            sc._edge_note = it.get("note") or None
            sc._wall(lay, d, float(it.get("height_m", 1.0)), w, mat_, surface, P, kind="Walls")
            sc._edge_note = note0_
        else:
            awall(lay, d, float(it.get("height_m", 1.0)), w, it.get("look", "render_white"), surface, P, "Walls")
        if it.get("coping"):
            from landmark_models import bridge_piers
            bridge_piers(lay, d, float(it.get("height_m", 1.0)), w, it.get("look", "render_white"), surface, P, "Walls")
        k = int(rows[len(rows) // 2])
        self.rows.append(self._row(it, Point(*d[len(d) // 2]), "wall", "film"))

    def _parapets(self, it, lay, surface, P):
        sc = self.sc
        k, _ = self._anchor(it)
        step = float(np.median(np.diff(sc.st)))
        half_len = int(it.get("length_m", 30.0) / 2 / step)
        rows = np.arange(k - half_len, k + half_len + 1) % (len(sc.st) - 1)
        h, w = float(it.get("height_m", 1.1)), float(it.get("width_m", 0.45))
        for side in (1.0, -1.0):
            o = sc.half[rows] + float(it.get("gap_m", 0.4)) + w / 2
            d = np.c_[sc.pe[rows] + side * sc.le[rows] * o, sc.pn[rows] + side * sc.ln[rows] * o]
            awall(lay, d, h, w, it.get("look", "bridge_stone"), surface, P, "Walls")
            if it.get("piers", True):
                from landmark_models import bridge_piers
                bridge_piers(lay, d, h, w, it.get("look", "bridge_stone"), surface, P, "Walls")
            self._parapet_ads(lay, rows, side, o, w, h, surface, P, it)
        self.rows.append(self._row(it, Point(sc.pe[k], sc.pn[k]), "parapets", "landmark"))

    def _mouth_pieces(self, rows_s, side, name=""):
        """The runs of a parapet's rows outside the junction mouths on its side (scenery.junctions(): the side road's width
        and bellmouth by class); a run under 2 rows is dropped. Each cut is logged in sc.stats (bridge_parapet_mouth_cuts)
        and sc.parapet_cuts (name, side, first and last station cut)."""
        sc = self.sc
        jm = sc.junctions()
        col = 0 if side > 0 else 1
        rows_s = np.asarray(rows_s)
        ok = ~jm[rows_s % len(sc.st), col]
        if ok.all():
            return [rows_s]
        out, cur = [], []
        for r_, o_ in zip(rows_s, ok):
            if o_:
                cur.append(r_)
            elif cur:
                out.append(np.array(cur))
                cur = []
        if cur:
            out.append(np.array(cur))
        sc.stats["bridge_parapet_mouth_cuts"] = sc.stats.get("bridge_parapet_mouth_cuts", 0) + 1
        cut = rows_s[~ok]
        sc.__dict__.setdefault("parapet_cuts", []).append((name, "L" if side > 0 else "R", float(sc.st[cut[0]]), float(sc.st[cut[-1]])))
        print(f"bridge parapet cut at a junction mouth: {name} {'L' if side > 0 else 'R'} {float(sc.st[cut[0]]):.0f}-"
              f"{float(sc.st[cut[-1]]):.0f} (rows {float(sc.st[rows_s[0]]):.0f}-{float(sc.st[rows_s[-1]]):.0f})")
        return [x for x in out if len(x) >= 2]

    def _parapet_ads(self, lay, rows, side, o, w, h, surface, P, it):
        """Sponsor banners tied to the road side of a bridge parapet (adverts.py, carrier 'bridge')."""
        if it.get("adverts", True) is False or len(rows) < 3:
            return
        import adverts
        sc = self.sc
        of = o - w / 2 - 0.03
        d = np.c_[sc.pe[rows] + side * sc.le[rows] * of, sc.pn[rows] + side * sc.ln[rows] * of]
        zr = surface(d[:, 0], d[:, 1])
        out = -side * np.c_[sc.le[rows], sc.ln[rows]]
        top = min(h - 0.1, 0.95)
        clear = self._film_clear()
        if clear:
            # race_day.boards_by_film: no rule boards where both films confidently show the parapet bare
            sd_ = "L" if side > 0 else "R"
            keep = np.array([(sd_, int(s_ // 10)) not in clear for s_ in sc.st[rows]])
            sc.stats["bridge_board_m_dropped_by_film"] = sc.stats.get("bridge_board_m_dropped_by_film", 0) + \
                int(round((~keep).sum() * float(np.median(np.diff(sc.st)))))
            if not keep.all():
                for k_ in np.split(np.arange(len(rows)), np.flatnonzero(np.diff(keep.astype(int)) != 0) + 1):
                    if keep[k_[0]] and len(k_) >= 3:
                        adverts.board_runs(lay, "RaceDay", "bridge", sc.st[rows[k_]], d[k_], zr[k_] + 0.15, zr[k_] + top,
                                           out[k_], P, piece_m=10.0, salt=int(side + 2) * 53)
                return
        adverts.board_runs(lay, "RaceDay", "bridge", sc.st[rows], d, zr + 0.15, zr + top, out, P, piece_m=10.0,
                           salt=int(side + 2) * 53)

    def _film_clear(self):
        """config/dressing.yaml race_day.boards_by_film (0.31, review-v0.29.0 finding 1, plan 3): the (side, 10 m cell)s
        where both onboard films confidently show no barrier (pipeline/raceday.py clear_cells), with the reviewer's
        checked extras and keeps; an empty set when off (as 0.30.0)."""
        if getattr(self, "_clear", None) is None:
            self._clear = set()
            p_ = self.sc.root / "config/dressing.yaml"
            c_ = ((yaml.safe_load(p_.read_text()) or {}).get("race_day") or {}).get("boards_by_film") or {} if p_.exists() else {}
            if c_.get("enabled", False):
                import raceday
                # `mouth_fix: new` entries (T-056) only with race_day.mouth_fixes on
                ex_ = [(float(e["from_m"]), float(e["to_m"]), e["side"]) for e in c_.get("extra_clear") or [] if e.get("enabled", True)
                       and (e.get("mouth_fix") != "new" or raceday.mouth_fixes())]
                kp_ = [(float(e["from_m"]), float(e["to_m"]), e["side"]) for e in c_.get("keep") or [] if e.get("enabled", True)]
                self._clear = raceday.RaceDay(getattr(self.sc, "work", self.sc.root)).clear_cells(ex_, kp_)
        return self._clear

    def _map_bridges(self, it, lay, surface, P):
        """Every bridge the map knows on or over the course.
        Road bridges: course segments flagged is_bridge (OpenStreetMap bridge=yes) get stone parapets along
        the mapped bridge length plus `extra_m` each end; named bridge places with no flagged segment within
        60 m (e.g. Greeba Bridge) get `default_length_m`. Footbridges: mapped footways on a bridge that cross
        the course at more than 55 degrees. A footbridge is race-day (temporary) when a film log row within
        250 m calls it temporary or sponsor; otherwise permanent."""
        from scenery import load
        sc = self.sc
        road_line = sc.line
        segs = load(sc.root / "data/raw/iom_segments.parquet", road_line.buffer(30.0))
        on_course = road_line.buffer(4.0)
        found = []                    # (station index, length, name)
        foot = []                     # (station index, deck length, name)
        for r, g in segs:
            flags = (r.get("road_flags") or [])
            lv = r.get("level_rules") or []
            br = [f for f in flags if "is_bridge" in (f.get("values") or [])]
            if not br:
                continue
            for f in br:
                bt = f.get("between")
                for gg in getattr(g, "geoms", [g]):
                    part = shapely.ops.substring(gg, bt[0], bt[1], normalized=True) if bt else gg
                    if part.length < 2:
                        continue
                    mid = part.interpolate(0.5, normalized=True)
                    k, _, _ = self.surface.station_offset(np.array([mid.x]), np.array([mid.y]))
                    k = int(k[0])
                    nm = (r.get("names") or {}).get("primary") if isinstance(r.get("names"), dict) else None
                    if r.get("class") == "footway" or r.get("subtype") != "road" or (r.get("class") in ("path", "cycleway", "steps")):
                        if not part.intersects(road_line):
                            continue
                        c = np.asarray(part.coords)
                        d = c[-1, :2] - c[0, :2]
                        t = np.array([sc.te[k], sc.tn[k]])
                        ang = math.degrees(math.acos(min(1.0, abs(float(np.dot(d, t))) / max(np.linalg.norm(d), 1e-9))))
                        x = part.intersection(road_line).representative_point()
                        kx = int(self.surface.station_offset(np.array([x.x]), np.array([x.y]))[0][0])
                        if ang > 55:
                            foot.append((kx, part.length, nm))
                    elif on_course.intersection(part).length > 0.6 * part.length:
                        found.append((k, part.length, nm or "bridge"))
        for name in it.get("named_places", []):
            p = self._place(name)
            if p is None:
                continue
            k = int(self.surface.station_offset(np.array([p.x]), np.array([p.y]))[0][0])
            if not any(abs(sc.st[k] - sc.st[j]) < 60 for j, _, _ in found):
                found.append((k, -float(it.get("default_length_m", 18.0)), name))   # negative: from a named point
        step = float(np.median(np.diff(sc.st)))
        h, w = float(it.get("height_m", 1.0)), float(it.get("width_m", 0.45))
        # The film decides whether a mapped bridge shows at the roadside (12 Dec, 2023 onboard: the Mountain's
        # mapped "bridges" at 42.4, 45.6 and 48.8 km are culverts under open verge, yet each had 1 m stone parapets
        # with piers and banners). A side gets its parapet unless the film survey says otherwise: where two or more
        # of the bridge's 10 m cells on that side are surveyed, and no cell on it or within 20 m of it is a wall,
        # parapet or railing, no parapet is drawn there and the survey's edge (open, bank, fence, hedge) stands.
        from scenery import film_edge_cells
        cells = film_edge_cells(getattr(sc, "work", sc.root) / "data/roadside_survey.csv") if it.get("film_decides", True) else {}
        wallish = ("stone_wall", "bridge_parapet", "rendered_wall", "brick_wall", "garden_wall_low", "railings")
        h0, w0 = h, w
        # the Mountain's white culvert walls (pipeline/mountain_walls.py) stand where the map has these culverts: no
        # stone parapet (and no banners) on a side one of them covers
        import mountain_walls
        white_ = mountain_walls.covered(sc, sc.c.get("mountain_white_walls"))
        for k, length, nm in found:
            point = length < 0
            length = abs(length)
            # a bridge a film shows differently from the default stone parapet (`styles:` entries, matched by
            # station_ref within within_m): e.g. Ballaugh Bridge, white railings on a low white wall
            # a style may name a scenery switch (`switch: key` or "!key"; landmark pass F, 15 Dec): the first style
            # whose switch is on wins, so a remodel is listed before the style it replaces
            # (0.35.0) and only a style whose station_ref lies on the built road: in a section build a ref beyond its end
            # clamped to the last row, so a bridge near the end took that far bridge's style and runs (Ballaugh's, in a
            # 1.4-2.45 km section) and crashed on a one-row flare
            sty = next((s_ for s_ in it.get("styles") or [] if switched_on(sc, s_) and self._ref_on_road(s_["station_ref"])
                        and abs(float(sc.st[k]) - float(sc.st[self._station_index(s_["station_ref"])])) <= float(s_.get("within_m", 40))), {})
            bi = {**it, **sty}
            h, w = float(bi.get("height_m", h0)), float(bi.get("width_m", w0))
            half_len = int((length / 2 + float(bi.get("extra_m", 3.0))) / step)
            rows = np.arange(k - half_len, k + half_len + 1) % (len(sc.st) - 1)
            sides = []
            for side in (1.0, -1.0):
                sd_ = "L" if side > 0 else "R"
                if any(ws == sd_ and wa - 15.0 <= float(sc.st[k]) <= wb + 15.0 for ws, wa, wb in white_):
                    sc.stats["bridge_sides_white_wall"] = sc.stats.get("bridge_sides_white_wall", 0) + 1
                    continue
                c10 = np.unique(sc.st[rows] // 10).astype(int)
                seen = [v[0] for v in (cells.get((sd_, int(c_))) for c_ in c10) if v and v[0] != "barrier_temp"]   # barriers hide the edge
                # the survey places rows to 10-20 m: a wall seen at the roadside (not one 3 m or more back, which the
                # survey draws where it stands) within two cells of the bridge keeps the parapet
                near = any((cells.get((sd_, int(c_))) or ("", ""))[0] in wallish and (cells.get((sd_, int(c_))) or ("", ""))[1] not in ("3-5", "5+")
                           for c_ in range(int(c10.min()) - 2, int(c10.max()) + 3))
                # a bridge with its own film style (`styles:`) was seen with its parapet: the survey does not overrule it
                if len(seen) >= 2 and not near and bi.get("film_decides", not sty):
                    sc.stats["bridge_sides_off_by_film"] = sc.stats.get("bridge_sides_off_by_film", 0) + 1
                    continue
                sides.append(side)
            if not sides and any(wa - 15.0 <= float(sc.st[k]) <= wb + 15.0 for _, wa, wb in white_):
                self.rows.append(dict(name=f"Bridge: {nm}", type="road bridge", status="white culvert walls (data/mountain_white_walls.csv)",
                                      station_m=f"{sc.st[k]:.0f}", offset_m="0.0", measured=f"map bridge, {length:.0f} m; films: white castellated walls",
                                      estimated="", source="map, film", e=sc.pe[k], n=sc.pn[k]))
                continue
            if not sides:
                self.rows.append(dict(name=f"Bridge: {nm}", type="road bridge", status="not drawn (film: no parapet either side)",
                                      station_m=f"{sc.st[k]:.0f}", offset_m="0.0", measured=f"map bridge, {length:.0f} m; film survey: no wall on either side",
                                      estimated="", source="map, film", e=sc.pe[k], n=sc.pn[k]))
                continue
            for side in sides:
                sd_ = "L" if side > 0 else "R"
                for run, ov_ in bridge_run_pieces((bi.get("runs") or {}).get(sd_)):
                    bp = {**bi, **ov_}
                    h, w = float(bp.get("height_m", h0)), float(bp.get("width_m", w0))
                    rows_s = rows
                    if run:                         # this side's parapet from / to (station_ref values; Ballaugh, pass F)
                        if sc.c.get("bridge_runs_lap_stations", False):
                            # scenery.bridge_runs_lap_stations (0.35.0, review-v0.34.0 section 2, Sulby Bridge 32,240 R): the
                            # runs are read off the film survey, whose stations are the lap's (sc.st), not the map line's
                            # (s_map, which _station_index uses for station_ref). On the closed lap the two differ by 2-7 m
                            # (build/lap/centreline.csv map_station_m - station_m: +3.3 m at 32,251, +3.4 m at 27,496), so
                            # the run R 32,251 began at lap 32,248, on the kerbed grass wedge the film shows open (2023
                            # onboard 649.3 s). A section build has the two equal, so it never showed. false = as 0.34.0.
                            a_, b_ = sorted(int(np.argmin(np.abs(sc.st - float(x_)))) for x_ in run)
                        else:
                            a_, b_ = sorted(self._station_index(x_) for x_ in run)
                        rows_s = np.arange(a_, b_ + 1) % (len(sc.st) - 1)
                    # scenery.bridge_parapet_mouth_cut (T-108 follow-up, 19 Dec): a map bridge's parapet stops at a junction mouth
                    # on its side (Milntown, 36,881-36,897 R: the right parapet ran across Glen Auldyn Road's mouth once the
                    # corrected film rows read a wall within 20 m; SEEN 2023 onboard 747.9 s, 2022 car film 2081.7 s: it ends
                    # square at the mouth's near corner). Never a side drawn from explicit `runs`, a side with a `flare`
                    # (Ballaugh's railing turns into Glen Road by design, Kirk Michael 21,939-21,945 R, Sulby Bridge), nor a
                    # bridge with `mouth_cut: false`: those stay exactly as drawn. false = drawn across, as 0.40.12
                    cut_ = bool(sc.c.get("bridge_parapet_mouth_cut", False)) and not run and bp.get("mouth_cut", True) \
                        and not (bp.get("flare") or {}).get(sd_)
                    for rows_s in (self._mouth_pieces(rows_s, side, nm) if cut_ else [rows_s]):
                        o = sc.half[rows_s] + float(bp.get("gap_m", 0.4)) + w / 2
                        d = np.c_[sc.pe[rows_s] + side * sc.le[rows_s] * o, sc.pn[rows_s] + side * sc.ln[rows_s] * o]
                        fl = (bp.get("flare") or {}).get(sd_)
                        if fl:
                            d = bridge_flare(d, side, fl)
                        awall(lay, d, h, w, bp.get("look", "bridge_stone"), surface, P, "Walls")
                        cp_ = bp.get("coping")
                        if cp_:                         # a flat slab coping proud of both faces (Sulby Bridge, pass G)
                            ch_ = float(cp_.get("h_m", 0.15))
                            awall(lay, d, ch_, w + 2 * float(cp_.get("over_m", 0.06)), cp_.get("look", bp.get("look", "bridge_stone")),
                                  surface, P, "Walls", base=h, skirt=0.0)
                        if bp.get("piers", True):
                            from landmark_models import bridge_piers
                            bridge_piers(lay, d, h, w, bp.get("look", "bridge_stone"), surface, P, "Walls")
                        if bp.get("railings"):
                            import street_furniture as sf
                            dr = d[::2] if not fl else d
                            sf.railings(lay, dr, surface(dr[:, 0], dr[:, 1]) + h, P, look=bp["railings"],
                                        h=float(bp.get("railings_h_m", 0.7)), bars=float(bp.get("bars_m", 0.0)),
                                        post_every=float(bp.get("post_every_m", 2.0)), hoops=float(bp.get("hoops_m", 0.0)))
                        kp_ = bp.get("kerb_paint")
                        if kp_ is True or (isinstance(kp_, (list, tuple)) and sd_ in kp_):
                            # black-and-white kerb blocks along the wall's road face (true: both sides, or a list of sides)
                            import street_furniture as sf  # noqa: F811
                            dk = np.c_[sc.pe[rows_s] + side * sc.le[rows_s] * (o - w / 2 - 0.08),
                                       sc.pn[rows_s] + side * sc.ln[rows_s] * (o - w / 2 - 0.08)]
                            if len(dk) >= 2:
                                sf.painted_kerb(lay, dk, surface(dk[:, 0], dk[:, 1]), P)
                        self._parapet_ads(lay, rows_s, side, o, w, h, surface, P, bp)
            self.rows.append(dict(name=f"Bridge: {nm}", type="road bridge", status="placed", station_m=f"{sc.st[k]:.0f}",
                                  offset_m="0.0", measured="named map point" if point else f"map bridge, {length:.0f} m",
                                  estimated=("bridge length, " if point else "") + "parapet height and stone",
                                  source="map", e=sc.pe[k], n=sc.pn[k]))
        temp_rows = []
        path = getattr(sc, "work", sc.root) / "data/roadside_reference.csv"
        if path.exists():
            for r in csv.DictReader(path.open()):
                if "footbridge" in (r.get("notes") or "") and any(w_ in r["notes"] for w_ in ("temporary", "sponsor")):
                    temp_rows.append(self._station_index((float(r["station_from_m"]) + float(r["station_to_m"])) / 2))
        kept = []
        for k, length, nm in sorted(foot):
            if kept and abs(sc.st[k] - sc.st[kept[-1][0]]) < 30:
                continue
            kept.append((k, length, nm))
        # banners: the footbridges the film survey saw with one (data/roadside_survey.csv furniture rows, SEEN:
        # Bray Hill 427 m "blue/white banner", Ramsey 38,407 / 38,410 m "TT Shop banner"); the Bungalow, Lezayre
        # Road and Hillberry bridges are seen without (film 2023 f_1030, f_0759, f_1219)
        ban_st, paint = [], []
        spath = getattr(sc, "work", sc.root) / "data/roadside_survey.csv"
        if spath.exists():
            for r in csv.DictReader(spath.open(encoding="utf-8")):
                if r["film"] == "video_car2022":
                    continue        # April 2022, pre-TT: its banners are not race-week ones (docs/film-2022-car.md rule 2)
                if r["kind"] == "furniture" and r["value"] == "footbridge" and "banner" in (r.get("notes") or "").lower():
                    ban_st.append(float(r["station_from_m"]))
                # the paint the film shows (accuracy pass 12 Dec: Lezayre Road, 37,586 m, "green steel footbridge")
                if r["kind"] == "furniture" and r["value"] == "footbridge" and r.get("confidence") in ("high", "med"):
                    lk = next((v for w_, v in (("green", "sign_green"), ("white", "steel_white"), ("grey", "steel_grey"),
                                               ("blue", "sign_blue")) if w_ in (r.get("notes") or "").lower()), None)
                    if lk:
                        paint.append((float(r["station_from_m"]), lk))
        skip = [self._station_index(s_) for s_ in it.get("no_footbridge_at", [])]
        # a mapped footway bridge a film shows is not over the course (Quarterbridge: the footway beside the road bridge)
        kept = [q for q in kept if not any(abs(sc.st[q[0]] - sc.st[j]) < 40.0 for j in skip)]
        for k, length, nm in kept:
            race = any(abs(sc.st[k] - sc.st[j]) < 250 for j in temp_rows)
            if race and not sc.c["race_day"]:
                continue
            seen = [lk for s_, lk in paint if abs(float(sc.st[k]) - s_) < 60.0]
            # a bridge whose shape a film or photograph shows (config `footbridges:` list: station_ref, within_m, form ...)
            own = next((fb for fb in it.get("footbridges", []) or [] if switched_on(sc, fb)
                        and abs(float(sc.st[k]) - float(sc.st[self._station_index(fb["station_ref"])])) < float(fb.get("within_m", 60.0))), {})
            # at_m: where the film shows the bridge when the map's footway stands off it (Bedstead, 14 Dec: the map's
            # 59,155 m against the 2023 onboard, which passes under at about 59,127 m)
            if own.get("at_m") is not None:
                k = self._station_index(float(own["at_m"]))
            self._footbridge({"name": nm or "footbridge", **({"look": seen[0]} if seen else {}),
                              **{k_: v_ for k_, v_ in own.items() if k_ not in ("station_ref", "within_m", "at_m", "switch")}}, lay, surface, P, k=k,
                             kind="RaceDay" if race else "Bridges",
                             banner=race or any(abs(float(sc.st[k]) - s_) < 60.0 for s_ in ban_st))
            self.rows[-1].update(name=f"Footbridge{': ' + nm if nm else ''}", type="footbridge",
                                 measured="map (footway on a bridge over the course)" + ("; film: temporary" if race else "")
                                 + (f"; {own['measured']}" if own.get("measured") else ""),
                                 estimated=own.get("estimated", "structure, clearance 5.5 m"))
        self.found_footbridges = [sc.st[k] for k, _, _ in kept]

    def _memorial(self, it, lay, surface, P):
        from scenery import abox
        sc = self.sc
        k, p = self._anchor(it)
        _, o, _ = self.surface.station_offset(np.array([p.x]), np.array([p.y])) if p is not None else (0, np.array([3.0]), 0)
        o = float(o[0])
        side = 1.0 if o >= 0 else -1.0
        if it.get("side") in ("L", "R"):
            side = 1.0 if it["side"] == "L" else -1.0
        o = side * max(abs(o), sc.half[k] + float(it.get("min_edge_m", 3.0)))
        x, y = sc.pe[k] + sc.le[k] * o, sc.pn[k] + sc.ln[k] * o
        z = float(surface(x, y)[0]) - 0.2
        hd = math.atan2(sc.tn[k], sc.te[k])
        look = it.get("look", "memorial_granite")
        h = float(it.get("height_m", 3.5))
        if it.get("model") == "statue":
            from landmark_models import statue
            it["_to_road"] = -side * np.array([sc.le[k], sc.ln[k]])
            statue(self, it, lay, surface, P, x, y, z, hd)
            self.rows.append(self._row(it, Point(x, y), "memorial", "landmark; model statue"))
            return
        if it.get("model") == "cairn":
            from landmark_models import memorial_tower
            it["_to_road"] = -side * np.array([sc.le[k], sc.ln[k]])
            memorial_tower(self, it, lay, surface, P, x, y, z, hd)
            self.rows.append(self._row(it, Point(x, y), "memorial", "landmark; model cairn"))
            return
        abox(lay, "Buildings", look, x, y, z, P, 1.6, 1.6, 0.8, hd)
        abox(lay, "Buildings", look, x, y, z + 0.8, P, 0.8, 0.8, h - 1.4, hd)
        c, s = math.cos(hd), math.sin(hd)
        ax, ay = np.array([c, s]) * 0.45, np.array([-s, c]) * 0.45
        corners = [np.array([x, y]) + u * ax + v * ay for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        top = z + h - 0.6
        for q in range(4):
            a, b = corners[q], corners[(q + 1) % 4]
            lay.look("Buildings", look, x, y, [P(*a, top), P(*b, top), P(x, y, z + h)],
                     np.array([*((a + b) / 2 - [x, y]), 0.3]), corners=False)
        self.rows.append(self._row(it, Point(x, y), "memorial", "landmark"))

    def _footbridge(self, it, lay, surface, P, k=None, kind="RaceDay", banner=True):
        from scenery import abox
        sc = self.sc
        if k is None:
            k, _ = self._anchor(it)
            if any(abs(sc.st[k] - s_) < 500 for s_ in getattr(self, "found_footbridges", [])):
                return                           # the map already has this one, at a better position (film placement is +-300 m)
        lay_kind = kind
        t = np.array([sc.te[k], sc.tn[k]])
        lft = np.array([sc.le[k], sc.ln[k]])
        c0 = np.array([sc.pe[k], sc.pn[k]])
        zr = float(surface(c0[0], c0[1])[0])
        clear = float(it.get("clearance_m", 5.5))
        reach = sc.half[k] + float(it.get("beyond_edge_m", 2.5))
        hd_across = math.atan2(lft[1], lft[0])
        deck_w = float(it.get("deck_width_m", 2.0))
        if it.get("form") == "arch":
            # a permanent arched bridge (config `footbridges:` under the map bridges entry)
            from landmark_models import arched_footbridge
            arched_footbridge(lay, lay_kind, c0, t, lft, reach, zr, lambda q: float(surface(q[0], q[1])[0]), P,
                              it.get("look") or "copper_green", float(it.get("clearance_m", 5.3)), float(it.get("deck_width_m", 2.2)),
                              float(it.get("rise_m", 0.7)))
            self.rows.append(self._row(it, Point(*c0), "footbridge", "arched steel, plated parapets, lattice trestles (film)"))
            return
        if it.get("form") == "stairs":
            # a span with a banner fascia on trestles, stairs in line with the span (config `footbridges:`; the
            # Bungalow: 2023 onboard 1029.8-1031.2 s, Geograph 8403065)
            from landmark_models import stair_footbridge
            ends = []
            got = stair_footbridge(lay, lay_kind, c0, t, lft, float(sc.half[k]), lambda q: float(surface(q[0], q[1])[0]), P,
                                   it, rows=ends)
            sc.stats["footbridge_stairs"] = sc.stats.get("footbridge_stairs", []) + [
                dict(station=float(sc.st[k]), clearance_m=round(got, 2), stair_ends=[[sd, round(r_, 1), round(h_, 2)] for sd, r_, h_ in ends])]
            self.rows.append(self._row(it, Point(*c0), "footbridge", "span on trestles, stairs in line, banner fascia (film, photograph)"))
            return
        if it.get("lattice", True):
            # steel Warren truss, permanent or race-week (film 2023 f_0784: the Ramsey TT bridge is a white lattice
            # too, not a slab; v16q drew the race-week ones as a grey slab with a thin strip); grey on the Mountain
            from landmark_models import lattice_footbridge
            look = it.get("look") or ("steel_grey" if 41000 < sc.st[k] < 55400 else "steel_white")
            lattice_footbridge(lay, lay_kind, c0, t, lft, reach, zr, lambda q: float(surface(q[0], q[1])[0]), P, look, clear, deck_w,
                               along=it.get("stairs_along"))
            if banner and sc.c.get("race_day", True):
                # Chris, v16q: "footbridges don't have sponsor hoardings (e.g. Bray Hill)". A banner the full width of
                # the span over the truss on both faces (seen: film 2023 f_0784 Ramsey, f_0021 and the Hickman
                # onboard at 14 s on Bray Hill; 1.2 m high ESTIMATED from the truss height). The boards are the
                # public house boards (assets/hoardings, pipeline/adverts.py slots); the private build fills the
                # same slots from private/, as on every other hoarding.
                import adverts
                span = 2 * reach + 3.0
                n = max(2, int(span / 1.5) + 1)
                z0, z1 = zr + clear + 0.28, zr + clear + 1.5
                for s_ in (-1, 1):
                    q2 = c0 + t * s_ * (deck_w / 2 + 0.09)
                    d = q2 + lft * np.linspace(-span / 2, span / 2, n)[:, None]
                    out = np.repeat((t * s_)[None], n, 0)
                    nb = adverts.board_runs(lay, "RaceDay", "footbridge", np.full(n, float(sc.st[k])), d,
                                            np.full(n, z0), np.full(n, z1), out, P, piece_m=span + 1.0, salt=int(s_ + 2) * 31)
                    if nb:              # a dark back, so the print is not seen mirrored through the truss
                        d_b = d - t * s_ * 0.03
                        lay.look("RaceDay", "trim_black", c0[0], c0[1], [P(*d_b[0], z0), P(*d_b[-1], z0), P(*d_b[-1], z1), P(*d_b[0], z1)],
                                 np.array([*(-t * s_), 0.0]), corners=False)
            self.rows.append(self._row(it, Point(*c0), "footbridge", "lattice steel (film: May Hill, Ramsey)" + ("; race-week banner" if banner else "")))
            return
        # deck and side panels (sponsor banners) across the road
        abox(lay, lay_kind, "steel_grey", *c0, zr + clear, P, 2 * reach + 3.0, deck_w, 0.35, hd_across)
        for s_ in ((-1, 1) if banner else ()):
            q = c0 + t * s_ * (deck_w / 2 + 0.03)
            abox(lay, lay_kind, it.get("banner_look", "banner_yellow"), *q, zr + clear + 0.35, P, 2 * reach + 3.0, 0.05, 1.1,
                 hd_across)
        if sc.c.get("race_day", True):
            # race-week sponsor boards on both faces, one per ~6 m (adverts.py): on the side panels of a
            # temporary bridge, hung below the deck of a permanent one. The face towards the oncoming cars
            # (s_ = -1) is the one on TV.
            import adverts
            n = max(2, int((2 * reach + 3.0) / 1.5) + 1)
            z0, z1 = (zr + clear + 0.4, zr + clear + 1.4) if banner else (zr + clear - 0.8, zr + clear + 0.3)
            for s_ in (-1, 1):
                q2 = c0 + t * s_ * (deck_w / 2 + (0.06 if banner else 0.04))
                d = q2 + lft * np.linspace(-(reach + 1.5), reach + 1.5, n)[:, None]
                out = np.repeat((t * s_)[None], n, 0)
                adverts.board_runs(lay, "RaceDay", "footbridge", np.full(n, float(sc.st[k])) + np.arange(n), d,
                                   np.full(n, z0), np.full(n, z1), out, P, piece_m=6.0, salt=int(s_ + 2) * 31)
        # stair towers either side, beyond the road edge
        for s_ in (-1, 1):
            q = c0 + lft * s_ * (reach + 1.5)
            zq = float(surface(q[0], q[1])[0])
            abox(lay, lay_kind, "steel_grey", *q, zq - 0.2, P, 3.0, 3.0, zr + clear - zq + 0.6, hd_across)
        self.rows.append(self._row(it, Point(*c0), "footbridge", "film station; structure estimated"))

    def _tramway(self, it, lay, surface, P):
        from scenery import load, abox
        sc = self.sc
        segs = load(sc.root / "data/raw/iom_segments.parquet", sc.line.buffer(float(it.get("reach_m", 150.0))),
                    lambda r: r["subtype"] == "rail" and r["class"] in tuple(it.get("classes", ["light_rail"])))
        gauge = float(it.get("gauge_m", 1.067))
        road = sc.line.buffer(float(sc.half.max()) + 0.3)
        n_cross = 0
        poles = 0
        # clear_pads (T-103, the Bungalow): where a junction layout draws the crossing's tarmac (data/junction_layouts.yaml,
        # with its own rails set in it), no ballast, rails, Fell rail, fence or gate of the map's line stands on it: the films
        # show an open level crossing across the forecourt (360 lap 3,142-3,151 s; Mountain film 313-320 s; car film
        # 2,741-2,746 s). `clear_pads: {switch: key, margin_m}`; the switch off = as 0.40.13 (drawn across the pad).
        cp_ = it.get("clear_pads") or {}
        jl_ = getattr(sc, "junction_layouts", None) if cp_ and switched_on(sc, cp_) else None
        cp_m = float(cp_.get("margin_m", 0.5))

        def on_pad_(e_, n_, m_=cp_m):
            if jl_ is None:
                return np.zeros(len(np.atleast_1d(e_)), bool)
            return jl_.on_pad(np.atleast_1d(e_), np.atleast_1d(n_), m_)
        for r, g in segs:
            for part in getattr(g, "geoms", [g]):
                if part.geom_type != "LineString" or part.length < 2:
                    continue
                d = np.asarray(shapely.segmentize(part, 2.0).coords)[:, :2]
                k, o, _ = self.surface.station_offset(d[:, 0], d[:, 1])
                on_road = np.abs(o) < sc.half[k] + 0.3
                pad_ = on_pad_(d[:, 0], d[:, 1])
                tt = np.gradient(d, axis=0)
                tt /= np.maximum(np.linalg.norm(tt, axis=1, keepdims=True), 1e-9)
                nrm = np.c_[-tt[:, 1], tt[:, 0]]
                z = surface(d[:, 0], d[:, 1])
                # the Fell rail, poles and wire only where a rider sees them: within detail_m of the course
                near_ = shapely.distance(shapely.points(d), sc.line) < float(it.get("detail_m", 90.0))
                for j in range(len(d) - 1):
                    if pad_[j] or pad_[j + 1]:                       # the layout's own rails in its tarmac (clear_pads)
                        continue
                    lift = 0.012 if (on_road[j] or on_road[j + 1]) else 0.06
                    if not (on_road[j] or on_road[j + 1]):          # ballast bed off the road
                        a0, a1 = d[j] + nrm[j] * 1.3, d[j + 1] + nrm[j + 1] * 1.3
                        b0, b1 = d[j] - nrm[j] * 1.3, d[j + 1] - nrm[j + 1] * 1.3
                        lay.look("Rail", "ballast", *d[j], [P(*a0, z[j] + 0.04), P(*b0, z[j] + 0.04), P(*b1, z[j + 1] + 0.04),
                                                            P(*a1, z[j + 1] + 0.04)], np.array([0, 0, 1.0]), corners=False)
                    for s_ in (-1, 1):                               # the two rails
                        o0 = s_ * gauge / 2
                        a0, a1 = d[j] + nrm[j] * (o0 - 0.035), d[j + 1] + nrm[j + 1] * (o0 - 0.035)
                        b0, b1 = d[j] + nrm[j] * (o0 + 0.035), d[j + 1] + nrm[j + 1] * (o0 + 0.035)
                        lay.look("Rail", "tram_rail", *d[j], [P(*a0, z[j] + lift + 0.04), P(*b0, z[j] + lift + 0.04),
                                                              P(*b1, z[j + 1] + lift + 0.04), P(*a1, z[j + 1] + lift + 0.04)],
                                 np.array([0, 0, 1.0]), corners=False)
                    if it.get("fell_rail", True) and not (on_road[j] or on_road[j + 1]) and near_[j]:
                        # the raised centre (Fell) rail between the running rails, off the road (photograph Geograph
                        # 8385399: both tracks of the Bungalow loop carry it up to the crossing)
                        a0, a1 = d[j] - nrm[j] * 0.04, d[j + 1] - nrm[j + 1] * 0.04
                        b0, b1 = d[j] + nrm[j] * 0.04, d[j + 1] + nrm[j + 1] * 0.04
                        lay.look("Rail", "tram_rail", *d[j], [P(*a0, z[j] + 0.26), P(*b0, z[j] + 0.26), P(*b1, z[j + 1] + 0.26),
                                                              P(*a1, z[j + 1] + 0.26)], np.array([0, 0, 1.0]), corners=False)
                        for s_ in (-1, 1):
                            e0, e1 = d[j] + nrm[j] * s_ * 0.04, d[j + 1] + nrm[j + 1] * s_ * 0.04
                            pts_ = [P(*e0, z[j] + 0.06), P(*e1, z[j + 1] + 0.06), P(*e1, z[j + 1] + 0.26), P(*e0, z[j] + 0.26)]
                            lay.look("Rail", "tram_rail", *d[j], pts_ if s_ < 0 else pts_[::-1], np.array([*(nrm[j] * s_), 0.0]), corners=False)
                n_cross += int(on_road.any())
                # overhead line: poles every pole_spacing_m on one side and one each side of a road crossing, each with a
                # cross-arm over the track; a contact wire over the track from arm to arm, across the road too
                # (photograph Geograph 8385399; 2023 onboard 1027.5-1029.0 s: a pole with a cross-arm by the crossing).
                # Wooden poles with red-oxide steel arms; SIZES ESTIMATED.
                import street_furniture as sf
                sp = float(it.get("pole_spacing_m", 30.0))
                cs_ = np.arange(0.0, part.length, 1.0)
                pts_ = shapely.points(np.c_[[part.interpolate(x_).x for x_ in cs_], [part.interpolate(x_).y for x_ in cs_]])
                inside = shapely.contains(road.buffer(1.0), pts_)
                dists = [x_ for x_ in np.arange(sp / 2, part.length, sp)]
                if inside.any():
                    d_in, d_out = float(cs_[inside].min()), float(cs_[inside].max())
                    dists = [x_ for x_ in dists if not (d_in - 12.0 < x_ < d_out + 12.0)]
                    cross_d = [x_ for x_ in (d_in - 4.5, d_out + 4.5) if 0.0 <= x_ <= part.length]
                    pin_ = np.array([[part.interpolate(x_).x, part.interpolate(x_).y] for x_ in cs_[inside]])
                    z_cross = float(np.max(surface(pin_[:, 0], pin_[:, 1])))
                    dists += cross_d
                    fm = float(it.get("fence_m", 25.0))
                    if fm > 0:                                   # white post-and-rail fence along the track by the crossing
                        for lo_, hi_ in ((max(d_in - 2.0 - fm, 0.0), d_in - 2.0), (d_out + 2.0, min(d_out + 2.0 + fm, part.length))):
                            if hi_ - lo_ < 3.0:
                                continue
                            dd_ = np.arange(lo_, hi_, 2.0)
                            cl_ = np.array([[part.interpolate(x_).x, part.interpolate(x_).y] for x_ in dd_])
                            tg_ = np.gradient(cl_, axis=0)
                            tg_ /= np.maximum(np.linalg.norm(tg_, axis=1, keepdims=True), 1e-9)
                            nm_ = np.c_[-tg_[:, 1], tg_[:, 0]]
                            for s_ in (-1, 1):
                                fd = cl_ + nm_ * s_ * float(it.get("fence_off_m", 2.1))
                                keep_ = ~on_pad_(fd[:, 0], fd[:, 1], cp_m + 0.3)
                                for run_ in np.split(np.flatnonzero(keep_), np.where(np.diff(np.flatnonzero(keep_)) > 1)[0] + 1):
                                    if len(run_) < 2:
                                        continue
                                    sf.railings(lay, fd[run_], surface(fd[run_, 0], fd[run_, 1]), P, look="steel_white", h=1.1,
                                                post_every=2.5, kind="Rail")
                    # white tram gates with red discs closed across the track at the road end of the fences, on the
                    # sides of the road the films show them (gates.sides: L and/or R; see street_furniture.tram_gate)
                    gt = it.get("gates") or {}
                    for gd in (d_in - 2.0, d_out + 2.0):
                        if not gt or not (0.0 <= gd <= part.length):
                            continue
                        gp = part.interpolate(gd)
                        if on_pad_(gp.x, gp.y, cp_m + 0.3)[0]:
                            continue
                        _, go, _ = self.surface.station_offset(np.array([gp.x]), np.array([gp.y]))
                        if ("L" if go[0] > 0 else "R") not in gt.get("sides", ["L"]):
                            continue
                        g0_, g1_ = part.interpolate(max(gd - 1, 0.0)), part.interpolate(min(gd + 1, part.length))
                        gtv = np.array([g1_.x - g0_.x, g1_.y - g0_.y])
                        gtv /= max(np.linalg.norm(gtv), 1e-9)
                        gc = np.array([gp.x, gp.y])
                        sf.tram_gate(lay, gc, np.array([-gtv[1], gtv[0]]), float(surface(gp.x, gp.y)[0]), P,
                                     span=2 * float(it.get("fence_off_m", 2.1)))
                        sc.stats["tram_gates"] = sc.stats.get("tram_gates", 0) + 1
                anchors = []
                side_p = float(it.get("pole_side", 1.0))
                for dist in sorted(dists):
                    p = part.interpolate(dist)
                    q = part.interpolate(min(dist + 1, part.length))
                    q0 = part.interpolate(max(dist - 1, 0.0))
                    tv = np.array([q.x - q0.x, q.y - q0.y])
                    tv /= max(np.linalg.norm(tv), 1e-9)
                    nv = np.array([-tv[1], tv[0]]) * side_p
                    xy = np.array([p.x, p.y]) + nv * 2.4
                    if road.buffer(2.0).contains(Point(*xy)) or Point(*xy).distance(sc.line) > float(it.get("detail_m", 90.0)):
                        if anchors:
                            anchors.append(None)                        # the wire stops where the poles stop
                        continue
                    zp = float(surface(xy[0], xy[1])[0])
                    zt = float(surface(p.x, p.y)[0])
                    hd_ = math.atan2(tv[1], tv[0])
                    # near the road the poles and arms are green steel (2023 onboard 1028.3 s: every pole by the
                    # crossing, both sides of the road, is a green tube with a green bracket arm); wooden further out
                    near_road = Point(*xy).distance(sc.line) < float(it.get("green_within_m", 0.0))
                    pl_ = it.get("pole_near_look", it.get("pole_look", "pole_wood")) if near_road else it.get("pole_look", "pole_wood")
                    al_ = it.get("arm_near_look", it.get("arm_look", "pot_terracotta")) if near_road else it.get("arm_look", "pot_terracotta")
                    # the contact wire: 5.6 m over the rails; at the two poles either side of the road it is set so the
                    # sagging span clears the highest point of the carriageway on the crossing by wire_road_m
                    # (ESTIMATED; 2023 onboard 1028.3 s shows it well above; the road there stands up to 1.3 m above
                    # the ground 4.5 m off it, so the v16v wire hung 4.7 m over the road)
                    zw = zt + 5.6
                    if inside.any() and any(abs(dist - c_) < 0.01 for c_ in cross_d):
                        zw = max(zw, z_cross + float(it.get("wire_road_m", 5.6)) + 0.15)
                    za_ = max(zt + 6.5, zw + 0.9)                      # arm height (the pole grows with it)
                    abox(lay, "Rail", pl_, *xy, zp - 0.2, P, 0.24, 0.24, za_ + 0.9 - zp, hd_)
                    am = np.array([p.x, p.y]) + nv * 0.9               # the arm, from the pole out past the track
                    abox(lay, "Rail", al_, *am, za_, P, 0.1, 3.8, 0.1, hd_)
                    abox(lay, "Rail", al_, *(np.array([p.x, p.y]) + nv * 1.7), za_ - 0.5, P, 0.06, 1.6, 0.06,
                         hd_)                                            # the stay under it
                    abox(lay, "Rail", "steel_grey", p.x, p.y, zw, P, 0.06, 0.06, max(za_ - zw, 0.3), hd_, top=False)   # hanger
                    anchors.append((np.array([p.x, p.y]), zw))
                    poles += 1
                for e0_, e1_ in zip(anchors, anchors[1:]):
                    if e0_ is None or e1_ is None:
                        continue
                    sf.wires(lay, e0_[0], e1_[0], e0_[1], e1_[1], P, sag=0.15, n_wires=1, kind="Rail")
                    ff = np.linspace(0, 1, 21)
                    wp = e0_[0][None] + (e1_[0] - e0_[0])[None] * ff[:, None]
                    on_ = shapely.contains(road, shapely.points(wp))
                    if on_.any():                                # lowest wire over the carriageway (sag as sf.wires)
                        zwire = e0_[1] + (e1_[1] - e0_[1]) * ff - 0.15 * 4 * ff * (1 - ff)
                        clr = float(np.min((zwire - surface(wp[:, 0], wp[:, 1]))[on_]))
                        sc.stats["tram_wire_clearance_m"] = round(min(clr, sc.stats.get("tram_wire_clearance_m", 99.0)), 2)
        car = it.get("tram_car")
        if car and segs:
            from landmark_models import tram_car
            lines = [p_ for _, g in segs for p_ in getattr(g, "geoms", [g]) if p_.geom_type == "LineString"]
            target = None
            if car.get("near_building"):
                want = str(car["near_building"]).lower()
                hits = [sc._bpolys[i] for i, n_ in enumerate(getattr(self, "_bnames", [])) if n_ == want]
                target = hits[0].centroid if hits else None
            if target is None:
                target = shapely.ops.nearest_points(lines[0], sc.line)[0]
            best = None
            near = target.buffer(300.0)
            rb = sc.line.intersection(near.buffer(50)).buffer(float(sc.half.max()) + float(car.get("clear_of_road_m", 9.0)))
            shapely.prepare(rb)
            for ln_ in lines:                     # a spot on the rails near the target, clear of the road
                if not ln_.intersects(near):
                    continue
                for dist in np.arange(0, ln_.length, 2.0):
                    p_ = ln_.interpolate(dist)
                    if not near.contains(p_) or rb.contains(p_):
                        continue
                    dd = p_.distance(target)
                    if best is None or dd < best[0]:
                        best = (dd, ln_, dist)
            if best:
                _, ln_, dist = best
                p_, q_ = ln_.interpolate(max(dist - 1, 0)), ln_.interpolate(min(dist + 1, ln_.length))
                tv = np.array([q_.x - p_.x, q_.y - p_.y])
                tv /= max(np.linalg.norm(tv), 1e-9)
                mid = ln_.interpolate(dist)
                tram_car(lay, np.array([mid.x, mid.y]), tv, float(surface(mid.x, mid.y)[0]) + 0.05, P, car)
                self.rows.append(self._row({"name": "Snaefell tram car", "measured": "on the mapped rails",
                                            "estimated": "car shape, livery, where it stands"}, mid, "tram car", "model"))
        if segs:
            g0 = segs[0][1]
            self.rows.append(self._row(it, g0.interpolate(0.5, normalized=True), "tramway",
                                       f"map line; {n_cross} road crossings, {poles} poles"))

    # ------------------------------------------------------------------ report
    def _row(self, it, pt, kind, source):
        k, o, _ = self.surface.station_offset(np.array([pt.x]), np.array([pt.y]))
        k = int(k[0])
        return dict(name=it["name"], type=kind, status="placed", station_m=f"{self.sc.st[k]:.0f}",
                    offset_m=f"{float(o[0]):.1f}", measured=it.get("measured", ""), estimated=it.get("estimated", ""),
                    source=source, e=pt.x, n=pt.y)

    def report(self, out: Path):
        rows = sorted(self.rows, key=lambda r: float(r["station_m"] or 1e9))
        # one line per landmark (a landmark matched to several buildings is listed once)
        seen, uniq = set(), []
        for r in rows:
            if (r["name"], r["type"]) in seen and r["type"] not in ("road bridge", "footbridge"):
                continue
            seen.add((r["name"], r["type"]))
            uniq.append(r)
        cols = ["name", "type", "status", "station_m", "offset_m", "measured", "estimated", "e", "n"]
        with (Path(out) / "landmarks.csv").open("w", newline="") as f:
            wr = csv.DictWriter(f, cols, extrasaction="ignore")
            wr.writeheader()
            for r in uniq:
                wr.writerow({**r, "e": f"{r.get('e', 0):.1f}" if r.get("e") else "", "n": f"{r.get('n', 0):.1f}" if r.get("n") else ""})
        placed = sum(r["status"] == "placed" for r in uniq)
        missing = [r["name"] for r in uniq if r["status"] != "placed"]
        import corner_planting                     # T-102 / T-105 slice 4: what the corner pieces drew (empty when off)
        if corner_planting.STATS:
            return {"placed": placed, "not_found": missing, "corner_planting": dict(corner_planting.STATS)}
        return {"placed": placed, "not_found": missing}


def roundabout_centre(pe, pn, le, ln, half, x0, y0, R, clear):
    """(x, y, away, k) of a landmark roundabout island beside the course (Governor's Bridge): its map point (x0, y0)
    moved straight away from the course, 0.1 m at a time, until the outer kerb (R) stands `clear` beyond the built edge;
    `away` the bearing (radians) from the nearest built centreline row k to it. Shared by _roundabout and the junction
    layout that draws the roundabout's arms (T-071, junction_layouts `ring`), so the two meet exactly."""
    pe, pn, le, ln, half = (np.asarray(a, float) for a in (pe, pn, le, ln, half))
    near = np.flatnonzero((pe - x0) ** 2 + (pn - y0) ** 2 < 45.0 ** 2)

    def edge_gap(x, y):
        return float(np.min(np.hypot(pe[near] - x, pn[near] - y) - half[near]))
    k = int(np.argmin((pe - x0) ** 2 + (pn - y0) ** 2))
    o = float((x0 - pe[k]) * le[k] + (y0 - pn[k]) * ln[k])
    side = 1.0 if o >= 0 else -1.0
    out = np.array([le[k], ln[k]]) * side
    x, y, moved = x0, y0, 0.0
    while edge_gap(x, y) < R + clear and moved < 12.0:
        moved += 0.1
        x, y = x0 + out[0] * moved, y0 + out[1] * moved
    # direction away from the course: from the nearest built centreline point to the island
    k = int(np.argmin((pe - x) ** 2 + (pn - y) ** 2))
    away = math.atan2(y - pn[k], x - pe[k])
    return x, y, away, k


class _NotFound(Exception):
    pass


def apply_remodel(it):
    """An entry's `remodel:` block (14 Dec 2026, docs/landmarks/): a new model of a landmark kept beside today's. With
    `enabled: true` (the default) its keys (model, model_only, model_opts, style, measured, estimated...) replace the
    entry's own; `enabled: false` leaves the entry as it was, so the old model is one switch away."""
    rm = it.get("remodel")
    if isinstance(rm, dict) and rm.get("enabled", True) is not False and not it.get("_remodelled"):
        it.update({k: v for k, v in rm.items() if k != "enabled"})
        it["_remodelled"] = True
    return it


def swap_looks(sc, it):
    """`looks_when: {switch: key, swap: {old_look: new_look}}`: while the scenery switch is on, every look named in swap
    is replaced in the entry's style and model_opts (15 Dec, landmark pass E: the Hairpin and Hillberry roofs in the
    darker tile_dark_brown the 2023 onboard shows, the lap's other tile_brown roofs unchanged)."""
    lw = it.get("looks_when")
    if not lw or it.get("_looks_swapped") or not switched_on(sc, lw):
        return it
    sw = dict(lw.get("swap") or {})

    def rep(x):
        if isinstance(x, dict):
            return {k: rep(v) for k, v in x.items()}
        if isinstance(x, list):
            return [rep(v) for v in x]
        return sw.get(x, x) if isinstance(x, str) else x
    for k in ("style", "model_opts"):
        if k in it:
            it[k] = rep(it[k])
    for k in ("look", "roof_look"):             # a cabin's or stand's own looks (15 Dec: the Creg race box)
        if isinstance(it.get(k), str):
            it[k] = sw.get(it[k], it[k])
    it["_looks_swapped"] = True
    return it


def switched_on(sc, it):
    """False when the entry names a scenery switch (`switch: crosby_coop`, config/course.yaml scenery) that is off, so a
    group of entries (a building, its signs and its car park) comes and goes together. Default on.
    `switch: "!key"` is the other way round: the entry stands only while the switch is off (the model a remodel
    replaces, kept so that switching the remodel off gives the build before it; 15 Dec)."""
    key = it.get("switch")
    if not key:
        return True
    if isinstance(key, (list, tuple)):          # every key must hold (a pass-E fix on a remodel: [remodel_x, fix_y])
        return all(switched_on(sc, {"switch": k}) for k in key)
    key = str(key)
    if key.startswith("!"):
        return not bool((getattr(sc, "c", None) or {}).get(key[1:], True))
    return bool((getattr(sc, "c", None) or {}).get(key, True))


def split_parts(it, poly, surface):
    """A footprint cut into parts across its long axis (`split: {cuts_m: [5.5, 15.0], parts: [{...}, {...}, ...]}`):
    a pub or hotel whose ranges stand at different heights under one mapped outline (The Mitre: a low wing, the
    OKELL'S range and the taller THE MITRE range). cuts_m are metres from the end reached first along the lap; each
    part's `style` and `model_opts` are laid over the entry's own (a part may set `model: null` for none, or
    `skip: true`). Returns [(polygon, entry)] in lap order. MEASURED: the outline. ESTIMATED: where the cuts fall.
    `from_bearing_deg: 180` cuts across the short axis instead, cuts_m from the side facing that bearing (15 Dec)."""
    sp = it.get("split") or {}
    fr = Frame(poly)
    across = sp.get("from_bearing_deg") is not None              # cut across the short axis instead (15 Dec)
    if across:
        # bands across the outline's short axis, measured from the side facing from_bearing_deg (Ballacraine: the
        # tall front block facing the riders coming and the lower back range behind it along the road)
        bb = np.array([math.sin(math.radians(float(sp["from_bearing_deg"]))), math.cos(math.radians(float(sp["from_bearing_deg"])))])
        along_u = abs(float(np.dot(fr.u, bb))) > abs(float(np.dot(fr.v, bb)))   # a near-square outline: the axis that faces it
        ax_ = fr.u if along_u else fr.v
        sgn = -1.0 if float(np.dot(ax_, bb)) > 0 else 1.0       # the cut axis runs away from that side
        half = fr.L if along_u else fr.W
        across = "v" if not along_u else "u"
    else:
        ends = [fr.to_world(np.array([s_ * fr.L]), np.array([0.0]))[0] for s_ in (-1, 1)]
        ks = [float(surface.station_offset(np.array([p[0]]), np.array([p[1]]))[0][0]) for p in ends]
        sgn = 1.0 if ks[1] >= ks[0] else -1.0                   # +u runs with the lap
        half = fr.L
    cuts = [(-half + float(c_)) * sgn for c_ in sp.get("cuts_m", [])]
    cuts = sorted(cuts) if sgn > 0 else sorted(cuts, reverse=True)
    bounds = [-sgn * (half + 5.0)] + cuts + [sgn * (half + 5.0)]
    out = []
    specs = list(sp.get("parts") or [])
    for i in range(len(bounds) - 1):
        a, b = sorted((bounds[i], bounds[i + 1]))
        quad = ((-fr.L - 50, a), (fr.L + 50, a), (fr.L + 50, b), (-fr.L - 50, b)) if across == "v" else \
            ((a, -fr.W - 50), (b, -fr.W - 50), (b, fr.W + 50), (a, fr.W + 50))
        band = shapely.Polygon([tuple(fr.to_world(np.array([u_]), np.array([v_]))[0]) for u_, v_ in quad])
        part = poly.intersection(band)
        if part.is_empty:
            continue
        part = max(getattr(part, "geoms", [part]), key=lambda g_: g_.area)
        if part.geom_type != "Polygon" or part.area < 4.0:
            continue
        spec = specs[i] if i < len(specs) else {}
        if spec.get("skip"):
            continue
        sub = {k: v for k, v in it.items() if k != "split"}
        sub["style"] = {**(it.get("style") or {}), **(spec.get("style") or {})}
        if "model" in spec:
            sub["model"] = spec["model"]
        sub["model_opts"] = {**(it.get("model_opts") or {}), **(spec.get("model_opts") or {})}
        for k_ in ("model_opts_drop",):
            for kk in spec.get(k_) or []:
                sub["model_opts"].pop(kk, None)
        sub["name"] = f"{it['name']} ({spec.get('label', 'part ' + str(i + 1))})"
        out.append((shapely.simplify(part, 0.05), sub))
    return out or [(poly, it)]


def _rows(sc, it):
    """Row indices of the built line inside an entry's station_ref [from, to] (lap stations)."""
    a, b = (it["station_ref"] if isinstance(it["station_ref"], list) else [it["station_ref"]] * 2)
    s_map = sc.s_map if getattr(sc, "s_map", None) is not None else sc.st
    if getattr(sc, "to_new", None) is not None:
        a, b = (float(sc.to_new(np.array([float(x)]))[0]) for x in (a, b))
    return np.nonzero((s_map >= float(a)) & (s_map <= float(b)))[0]


def _ragged_strip(sc, rows, side, e0, e1, rag, name):
    """A ground strip whose ends and far edge wander (ragged_m: how far, metres) instead of running square across: the
    Gooseneck's moor ground met the field in a straight-edged square (13 Dec). The ends step back and forth along the
    road by up to ragged_m as they run out from the edge, the far edge by up to half of it. ESTIMATED shape; fixed seed."""
    from shapely.geometry import Polygon
    import zlib
    rng = np.random.default_rng(zlib.crc32(name.encode()) & 0xFFFFFFFF)
    step = float(np.median(np.diff(sc.st))) or 1.0
    nr = len(rows)
    lim = max(int(rag / step), 1)
    lim = min(lim, max(nr // 3, 1))
    ks = np.linspace(0.0, 1.0, 9)                        # nine offsets from the near edge to the far edge

    def walk(n):                                        # a smooth random walk, 0 at the road edge, within 0..lim rows
        w = np.cumsum(rng.uniform(-0.5, 1.0, n)) / n * lim
        return np.clip(np.round(w), 0, lim).astype(int)
    s_in, s_out = walk(len(ks)), walk(len(ks))
    pt = lambda r, o: np.array([sc.pe[r] + side * sc.le[r] * (sc.half[r] + o), sc.pn[r] + side * sc.ln[r] * (sc.half[r] + o)])
    far_o = e1 - (rag / 2) * (0.5 + 0.5 * np.sin(np.linspace(0, 1, nr) * np.pi * nr * step / 23.0 + rng.uniform(0, 6.3)))
    a, b = s_in[0], nr - 1 - s_out[0]
    pts = [pt(rows[i], e0) for i in range(a, b + 1)]                                  # near edge, forward
    pts += [pt(rows[nr - 1 - s_out[k]], e0 + (e1 - e0) * ks[k]) for k in range(1, len(ks))]   # end cap, outward
    a2, b2 = s_in[-1], nr - 1 - s_out[-1]
    pts += [pt(rows[i], min(far_o[i], e1)) for i in range(b2, a2 - 1, -1)]             # far edge, back
    pts += [pt(rows[s_in[k]], e0 + (e1 - e0) * ks[k]) for k in range(len(ks) - 2, 0, -1)]      # start cap, inward
    return Polygon(np.array(pts)).buffer(0)


def ground_areas(sc, kind="ground"):
    """(material, polygon) for every `type: ground` (or `type: clear`) landmark inside the built stretch (see the
    module docstring). Called by Scenery._ground_layers, before any Landmarks object exists."""
    from shapely.geometry import Polygon
    path = sc.root / "config/landmarks.yaml"
    items = (yaml.safe_load(path.read_text()) or {}).get("landmarks", []) if path.exists() else []
    out = []
    for it in items:
        if it.get("type") != kind and not (kind == "clear" and it.get("type") == "ground" and it.get("clear")):
            continue
        if it.get("enabled", True) is False or not switched_on(sc, it):
            continue
        if it.get("circle"):
            # a circle round a map point (T-105 slice 4, Governor's nose): the same ground in a section (map stations)
            # and on the lap, where a station strip moves 2-7 m between the two
            ce_, cn_ = (float(v) for v in it["circle"]["at"])
            if float(np.min((sc.pe - ce_) ** 2 + (sc.pn - cn_) ** 2)) <= 80.0 ** 2:
                out.append((it.get("material", "carpark"), Point(ce_, cn_).buffer(float(it["circle"]["radius_m"]), 16)))
            continue
        rows = _rows(sc, it)
        if len(rows) < 2:
            continue
        for side in ((1.0, -1.0) if it.get("side", "L") == "B" else ((1.0,) if it.get("side", "L") == "L" else (-1.0,))):
            n0 = sc.half[rows] + float(it.get("from_edge_m", 0.0))
            f0 = sc.half[rows] + float(it.get("to_edge_m", 15.0))
            rag = float(it.get("ragged_m", 0.0))
            if rag > 0 and len(rows) > 6:
                g = _ragged_strip(sc, rows, side, float(it.get("from_edge_m", 0.0)), float(it.get("to_edge_m", 15.0)), rag,
                                  str(it.get("name", "")))
            else:
                near = np.c_[sc.pe[rows] + side * sc.le[rows] * n0, sc.pn[rows] + side * sc.ln[rows] * n0]
                far = np.c_[sc.pe[rows] + side * sc.le[rows] * f0, sc.pn[rows] + side * sc.ln[rows] * f0]
                g = Polygon(np.r_[near, far[::-1]]).buffer(0)
            over = it.get("only_over")
            if over and not g.is_empty:
                g = g.intersection(_ground_now(sc, over, g))
            if not g.is_empty:
                out.append((it.get("material", "carpark"), g))
    return out


def _ground_now(sc, mats, within=None):
    """Where the map's ground (sc.ground, later layers winning) is one of `mats` now: a `type: ground` entry with
    `only_over: [lawn]` recolours only that ground and leaves car parks, platforms and tracks inside its strip alone.
    `within` clips each layer to the entry's strip first (lap builds: the whole-lap union hit a GEOS overlay error,
    14 Dec 2026), and every layer is made valid before the overlay."""
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    from shapely.validation import make_valid
    mats = {mats} if isinstance(mats, str) else set(mats)
    clip = box(*within.buffer(1.0).bounds) if within is not None and not within.is_empty else None
    have = Polygon()
    for m, u in getattr(sc, "ground", []) or []:
        if u is None or u.is_empty:
            continue
        if clip is not None:
            if not u.intersects(clip):
                continue
            u = make_valid(u).intersection(clip)
        else:
            u = make_valid(u)
        try:
            have = unary_union([have, u]) if m in mats else have.difference(u)
        except Exception:
            have = make_valid(have).buffer(0)
            u = u.buffer(0)
            have = unary_union([have, u]) if m in mats else have.difference(u)
    return have


def bridge_flare(d, side, fl):
    """A parapet's end curving away from the road (landmark pass F, Ballaugh Bridge: SEEN 2023 onboard 564.4-564.7 s,
    the right-hand wall sweeps round off the road at the crest). d: the run along the road (n x 2, riders' order);
    side +1 left, -1 right; fl: {at: end | start, len_m, deg}: the arc's length and how far it turns away."""
    at_end = fl.get("at", "end") != "start"
    L, deg = float(fl.get("len_m", 6.0)), float(fl.get("deg", 60.0))
    n = max(int(L / 0.8), 3)
    p = d[-1] if at_end else d[0]
    t = (d[-1] - d[-2]) if at_end else (d[0] - d[1])            # outward along the run
    t = t / max(float(np.linalg.norm(t)), 1e-9)
    # the turn away from the road: left side (+1) turns left of the riders' direction; at the start the run is walked
    # backwards, so the sense flips
    sgn = side * (1.0 if at_end else -1.0)
    pts = []
    for j in range(1, n + 1):
        a = math.radians(deg) * j / n
        ca, sa = math.cos(sgn * a), math.sin(sgn * a)
        tt = np.array([t[0] * ca - t[1] * sa, t[0] * sa + t[1] * ca])
        p = p + tt * (L / n)
        pts.append(p.copy())
    pts = np.array(pts)
    return np.vstack([d, pts]) if at_end else np.vstack([pts[::-1], d])


def bridge_run_pieces(run):
    """A bridge style's run for one side as [(run, overrides)]: `run` is [from, to] (station_ref values) or None (the
    map's length plus extra_m). A run may be a list of pieces, {from_m, to_m, ...}, each with its own style keys over the
    style's (T-097, Braddan Bridge left: the white railing on a low parapet, then the stone parapet)."""
    if isinstance(run, (list, tuple)) and run and isinstance(run[0], dict):
        return [([q_["from_m"], q_["to_m"]], {k_: v_ for k_, v_ in q_.items() if k_ not in ("from_m", "to_m")}) for q_ in run]
    return [(run, {})]


def awall(lay, d, h, w, look, surface, P, kind="Walls", base=0.0, skirt=0.2):
    """A wall along the polyline d in an atlas look (as Scenery._wall). base: its foot this far above the ground (a
    coping course on a wall, pass G); skirt: how far its faces reach below the foot."""
    z = surface(d[:, 0], d[:, 1]) + base
    t = np.gradient(d, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    nrm = np.c_[-t[:, 1], t[:, 0]] * (w / 2)
    L, R = d + nrm, d - nrm
    mid = d[len(d) // 2]
    for k in range(len(d) - 1):
        zb0, zb1 = z[k] - skirt, z[k + 1] - skirt
        zt0, zt1 = z[k] + h, z[k + 1] + h
        nn = np.array([*nrm[k], 0.0])
        lay.look(kind, look, *mid, [P(*L[k], zb0), P(*L[k + 1], zb1), P(*L[k + 1], zt1), P(*L[k], zt0)], nn)
        lay.look(kind, look, *mid, [P(*R[k], zb0), P(*R[k + 1], zb1), P(*R[k + 1], zt1), P(*R[k], zt0)], -nn)
        lay.look(kind, look, *mid, [P(*L[k], zt0), P(*L[k + 1], zt1), P(*R[k + 1], zt1), P(*R[k], zt0)],
                 np.array([0, 0, 1.0]), corners=False)
    for k, s in ((0, -1), (len(d) - 1, 1)):
        tt = np.array([*t[k], 0.0]) * s
        lay.look(kind, look, *mid, [P(*L[k], z[k] - skirt), P(*R[k], z[k] - skirt), P(*R[k], z[k] + h), P(*L[k], z[k] + h)], tt)


def _rubble_pillar(lay, P, x, y, z, h, r, rb):
    """Governor's Bridge pillar (config/landmarks.yaml `rubble`, T-105 slice 3). Lap 0.40.11 drew a 16-sided drum in the
    house render material, lit facet by facet with a planar texture: from the rider's eye it read as a square block
    (work/review_builds/v0.40.11/r_59840.png). SEEN 2023 onboard 1,241.8-1,242.4 s and Harrison 2025 1,028.3 s: a round
    drum of whitewashed rubble, weathered grey, a flat top with a rounded arris. Now: `sides` sides with a shading normal
    per corner (lit as a cylinder), each corner pushed in or out up to `lump_m` (the rubble), a `batter_m` taper, the
    top's arris rolled over `shoulder_m`, in the whitewashed rubble material (`look`: wall_mtn_white, uv in metres
    round the drum scaled to its 4 m tile so the seam closes, v from `v0_m`, above its painted band). Kind Walls (solid).
    ESTIMATED: the lumps, batter and arris. About 26 triangles a side."""
    sides = int(rb.get("sides", 24))
    lump, batter, sh = float(rb.get("lump_m", 0.025)), float(rb.get("batter_m", 0.03)), float(rb.get("shoulder_m", 0.06))
    v0 = float(rb.get("v0_m", 2.2))
    m = lay.mesh("Walls", str(rb.get("look", "wall_mtn_white")), x, y)
    rng = np.random.default_rng(int(abs(x * 13.1 + y * 7.7)) % 1000003)
    ang = np.linspace(0.0, 2 * np.pi, sides + 1)[:-1]
    # rings up the drum: (height, radius share, normal's upward share)
    rings = [(-0.1, 1.0, 0.0), (h * 0.35, 1.0, 0.0), (h * 0.7, 1.0, 0.0), (h - sh, 1.0, 0.0), (h - sh * 0.3, 1.0 - sh * 0.6 / r, 0.55),
             (h, 1.0 - sh / r, 0.95)]
    jit = rng.uniform(-lump, lump, (len(rings), sides))
    jit[-1] *= 0.3
    circ = 4.0                                   # the texture's tile, so u closes on itself
    pts = []
    for k, (hz, sr, up) in enumerate(rings):
        rr_ = (r - batter * max(hz, 0.0) / h) * sr
        pts.append([(x + math.cos(a) * (rr_ + jit[k, j]), y + math.sin(a) * (rr_ + jit[k, j]), z + hz) for j, a in enumerate(ang)])
    for k in range(len(rings) - 1):
        up0, up1 = rings[k][2], rings[k + 1][2]
        for j in range(sides):
            j1 = (j + 1) % sides
            a0, a1 = ang[j], ang[j1] if j1 else 2 * np.pi
            n = lambda a_, up_: np.array([math.cos(a_) * (1 - up_), math.sin(a_) * (1 - up_), up_])   # noqa: E731
            u0, u1 = circ * j / sides, circ * (j + 1) / sides
            va, vb = v0 + rings[k][0], v0 + rings[k + 1][0]
            m.face([P(*pts[k][j]), P(*pts[k][j1]), P(*pts[k + 1][j1]), P(*pts[k + 1][j])],
                   np.array([math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), (up0 + up1) / 2]),
                   uv=[(u0, va), (u1, va), (u1, vb), (u0, vb)], vn=[n(a0, up0), n(a1, up0), n(a1, up1), n(a0, up1)])
    top = pts[-1]
    cx, cy = x, y
    for j in range(sides):                      # the flat top: a fan, uv in metres in the white region
        j1 = (j + 1) % sides
        q = [top[j], top[j1], (cx, cy, z + h + 0.01)]
        m.face([P(*p_) for p_ in q], np.array([0.0, 0.0, 1.0]),
               uv=[(p_[0] - x + 2.0, p_[1] - y + v0 + 1.0) for p_ in q], vn=[np.array([0.0, 0.0, 1.0])] * 3)



def _trunk_rings(lay, before, x, y, z, P):
    """The trunk just drawn at (x, y) by Scenery._tree, read back from the bark faces it added to the layer (`before`:
    each part's face count before the call): a function z_world -> (centre e/n in world metres, radius), from the trunk's
    cross-section at that height (the bark faces' edges cut by the level), or None when no bark was drawn (a tree the
    tree kinds dropped). The trunk leans and tapers by the tree's own numbers, so the letter painted on it follows the
    drawn stem, not a guess of it (T-111)."""
    o = P(0.0, 0.0, 0.0)
    faces = []
    for key, m in lay.parts.items():
        if not key[0].startswith("Trees_") or not str(key[1]).split("#")[0].startswith("tree_bark"):
            continue
        for f in m.f[before.get(key, 0):]:
            V = np.asarray([m.v[i] for i in f], float) - o
            if float(np.max(np.hypot(V[:, 0] - x, V[:, 1] - y))) < 3.0 and float(V[:, 2].min()) < z + 6.0:
                faces.append(V)
    if not faces:
        return None

    def section(zq):
        pts = []
        for V in faces:
            for a, b in zip(V, np.roll(V, -1, axis=0)):
                if (a[2] - zq) * (b[2] - zq) < 0:
                    t = (zq - a[2]) / (b[2] - a[2])
                    pts.append(a[:2] + t * (b[:2] - a[:2]))
        if len(pts) < 3:
            return None
        pts = np.asarray(pts)
        c = pts.mean(0)
        return c, float(np.median(np.hypot(pts[:, 0] - c[0], pts[:, 1] - c[1])))

    def at(zq):
        s0, s1 = section(zq - 0.25), section(zq + 0.25)
        if s0 is None or s1 is None:
            s = s0 or s1 or section(z + 0.5)
            return (np.array([x, y]), 0.4) if s is None else s
        return (s0[0] + s1[0]) / 2, (s0[1] + s1[1]) / 2

    return at


# The strokes of a block capital K in its own box (u across, v up; units of the letter's height, centred): the stem, the
# upper arm from the stem's middle to the top right, the leg from part-way along the arm to the bottom right.
K_STROKES = (((-0.36, -0.5), (-0.36, 0.5)), ((-0.30, -0.04), (0.33, 0.46)), ((-0.06, 0.15), (0.35, -0.46)))


def _k_mark(lay, P, trunk, z, d, km, x, y):
    """A painted letter on a trunk (T-111: the white K on the K tree in the Conker Fields; config/landmarks.yaml
    k_mark). Our own block letter in flat paint (no texture: the atlas colour `look`), each stroke cut in short pieces
    wrapped round the drawn trunk (trunk: _trunk_rings) proud_m off the bark, centred height_m above the foot, facing d
    (unit e/n: the riders who see it). size_m the letter's height, stroke_m the line's width. SEEN: the letter, its
    colour and the side it faces (2022 car film 2,023-2,026 s, 2023 onboard 726.0-726.4 s). ESTIMATED: size, height,
    stroke, the face's angle."""
    look = km.get("look", "score_white")
    H, s = float(km.get("size_m", 0.45)), float(km.get("stroke_m", 0.075))
    zc, proud = z + float(km.get("height_m", 1.7)), float(km.get("proud_m", 0.015))
    th0 = math.atan2(float(d[1]), float(d[0]))
    n_seg = int(km.get("segments", 3))
    text = str(km.get("letter", "K")).upper()
    if text != "K":
        raise ValueError("k_mark: only the letter K is drawn")

    def world(u, v):
        c, r = trunk(zc + v)
        th = th0 + u / max(r, 0.05)
        return P(float(c[0]) + (r + proud) * math.cos(th), float(c[1]) + (r + proud) * math.sin(th), zc + v), th

    tris = 0
    for (u0, v0), (u1, v1) in K_STROKES:
        p0, p1 = np.array([u0, v0]) * H, np.array([u1, v1]) * H
        ax = p1 - p0
        nrm = np.array([-ax[1], ax[0]]) / max(float(np.linalg.norm(ax)), 1e-9) * s / 2
        for q in range(n_seg):
            a, b = p0 + ax * q / n_seg, p0 + ax * (q + 1) / n_seg
            corners = [a - nrm, b - nrm, b + nrm, a + nrm]
            pts, ths = zip(*(world(float(c_[0]), float(c_[1])) for c_ in corners))
            tm = float(np.mean(ths))
            lay.look("Trees", look, x, y, list(pts), np.array([math.cos(tm), math.sin(tm), 0.0]), corners=False)
            tris += 2
    return tris
