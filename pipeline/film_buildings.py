"""Buildings as the onboard films saw them (data/roadside_survey.csv, kind = building).

Project rule (CLAUDE.md, Chris 11 Dec): the films are the primary source for the buildings beside the road and what
they are. The map (OpenStreetMap via Overture) gives footprints but almost never a colour or a storey count, and it
lacks many farm buildings, cottages and sheds. Two things happen here, both before the buildings are drawn:

  look    a mapped building beside a film row takes the row's look: wall colour or material, storeys, roof, read from
          the row's value and notes (SEEN). Its footprint and position stay the map's (MEASURED).
  added   a film row with no mapped building on its side within reach gets a plain building of its type at the row's
          station and set-back (SEEN: that a building of that kind and colour stands there; ESTIMATED: its footprint,
          from the type, and its exact place, the film placing being good to 20-60 m).

A landmark entry (config/landmarks.yaml) always wins over a film row. Knobs: scenery.film_buildings (true),
scenery.film_buildings_add (true), scenery.film_building_tol_m (20). Each build lists what was done in
build/<section>/buildings.csv (source column: film look, film added).
"""
from __future__ import annotations
import csv
import re

import numpy as np
import shapely
from shapely.geometry import Polygon

RANK = {("video_2023", "high"): 5, ("video_2023", "med"): 4, ("video_harrison", "high"): 3, ("video_harrison", "med"): 2}
SKIP = {"other", "ruin", "caravan_site", "campsite"}       # not a house-like building, or drawn elsewhere
# film value -> (style kind, length along the road m, depth m, storeys or None = by rule); sizes ESTIMATED (typical Manx)
TYPES = {
    "house_detached": ("detached", 10.0, 7.5, 2), "house_semi": ("semi", 12.0, 8.0, 2), "terrace": ("terrace", 12.0, 8.0, 2),
    "bungalow": ("detached", 12.0, 8.0, 1), "cottage": ("cottage", 9.0, 6.0, None), "farm": ("barn", 14.0, 7.0, None),
    "shop": ("shop", 10.0, 8.0, 2), "pub": ("pub", 16.0, 9.0, 2), "hotel": ("pub", 22.0, 10.0, 3), "cafe": ("shop", 9.0, 7.0, 1),
    "garage_workshop": ("outbuilding", 8.0, 6.0, None), "church": ("church", 18.0, 9.0, None), "chapel": ("church", 12.0, 8.0, None),
    "school": ("detached", 18.0, 9.0, 1), "hall": ("detached", 14.0, 9.0, 1), "industrial": ("industrial", 20.0, 12.0, None),
    "public_building": ("detached", 14.0, 9.0, 2),
    # a filling station: a plain single-storey shop behind a forecourt, and a canopy on posts over the pumps (drawn by
    # scenery.py from sc.film_canopies). Plain colours only: no brand art.
    "petrol_station": ("shop", 12.0, 7.0, 1),
}
CANOPY = (11.0, 7.0, 4.3, 0.6)      # canopy length along the road, depth, clear height, fascia depth (m, ESTIMATED: typical)
HOUSE_LIKE = {"house_detached", "house_semi", "bungalow", "cottage", "shop", "pub", "hotel", "cafe"}
STRETCH = {"terrace": 60.0, "pub": 40.0, "hotel": 50.0, "farm": 30.0, "industrial": 40.0, "school": 30.0}   # may be as long as the row
# map class that makes styles.building_style treat an added footprint as its kind (windows, doors, chimneys, ridge)
CLASS = {"detached": "house", "semi": "semidetached_house", "terrace": "terrace", "cottage": "house", "barn": "barn",
         "shop": "retail", "pub": "retail", "outbuilding": "garage", "church": "church", "industrial": "industrial"}
SETBACK = {"0": 0.6, "1": 1.5, "2": 2.5, "3-5": 5.0, "5+": 9.0, "": 6.0}
# first match in the part of the note that describes the building itself wins
WALLS = [(r"pebble-?dash", "pebbledash_grey"), (r"white[- ]?washed|\bwhite\b", "render_white"), (r"\bcream\b", "render_cream"),
         (r"magnolia|off-white|pale", "render_magnolia"), (r"\bpink\b|salmon", "pastel_pink"), (r"\byellow\b", "pastel_yellow"),
         (r"grey-blue|blue-grey|\bblue\b", "pastel_blue"), (r"\bteal\b|pale green|mint", "pastel_green"),
         (r"corrugated|metal[- ]clad|tin\b", "cladding_grey"), (r"green[- ]clad|green/grey|\bgreen\b", "cladding_green"),
         (r"timber[- ]clad|\btimber\b|wooden|\bbrown\b", "timber_dark"), (r"red[- ]?brick|\bbrick\b", "brick_red"),
         (r"sandstone", "sandstone_red"), (r"\bstone|rubble|slate stone", "stone_manx"),
         (r"grey render|grey rendered|\bgrey\b", "pebbledash_grey")]
ROOFS = [(r"red (tile|roof)|red-tiled", "tile_red"), (r"corrugated|tin roof|metal roof", "metal_grey"),
         (r"slate", "slate_grey"), (r"thatch", "thatch")]
HEAD_END = re.compile(r"\b(behind|beyond|with|above|below|near|seen|before|after|beside|next to|on|in front)\b|[;(]", re.I)


def read_look(value: str, notes: str) -> dict:
    """What a film row says about a building: {wall, roof, storeys} (only the keys it states)."""
    n = (notes or "").lower()
    head = HEAD_END.split(n, 1)[0]              # the part that describes the building itself, not what stands by it
    out = {}
    hits = [(m.start(), look) for pat, look in WALLS for m in [re.search(pat, head)] if m]
    if hits:
        out["wall"] = min(hits)[1]
    for pat, look in ROOFS:
        if re.search(pat, n):
            out["roof"] = look
            break
    if re.search(r"\b(three|3)[- ]?stor|2-3 stor", n):
        out["storeys"] = 3
    elif re.search(r"\b(two|2)[- ]?stor", n):
        out["storeys"] = 2
    elif re.search(r"\b(single|one|1)[- ]?stor", n) or value == "bungalow":
        out["storeys"] = 1
    if out.get("wall") in ("cladding_grey", "cladding_green") and "roof" not in out:
        out["roof"] = "metal_grey"
    return out


def film_rows(path, lo, hi):
    rows = []
    if not path.exists():
        return rows
    for r in csv.DictReader(path.open(encoding="utf-8")):
        q = RANK.get((r.get("film"), r.get("confidence")), 0)
        if r.get("kind") != "building" or not q or r.get("value") in SKIP or r.get("value") not in TYPES:
            continue
        try:
            a, b = sorted((float(r["station_from_m"]), float(r["station_to_m"])))
        except (TypeError, ValueError):
            continue
        if b < lo or a > hi:
            continue
        for side in ("L", "R") if r["side"] in ("B", "both") else (r["side"],):
            rows.append(dict(a=a, b=b, side=side, value=r["value"], notes=r.get("notes") or "", setback=(r.get("setback") or "").strip(),
                             q=q, film=r.get("film"), t=r.get("t_from_s") or ""))
    rows.sort(key=lambda r: (-r["q"], r["a"]))
    return rows


def apply(sc, surface):
    """Sets sc.film_style {building index: style override} and appends the added buildings to sc.buildings."""
    sc.film_style, sc.film_note, sc.film_canopies = {}, {}, []
    if not sc.c.get("film_buildings", True):
        return
    path = getattr(sc, "work", sc.root) / "data/roadside_survey.csv"
    st = sc.st
    rows = film_rows(path, float(st[0]), float(st[-1]))
    if not rows:
        return
    tol = float(sc.c.get("film_building_tol_m", 20.0))
    reach = 45.0
    # every mapped building near the road: station span, side, distance from the road edge
    facts = []
    for idx, (r, g) in enumerate(sc.buildings):
        if g.is_empty or g.area < 4:
            continue
        ext = np.asarray((g if g.geom_type == "Polygon" else g.convex_hull).exterior.coords)[:, :2]
        k, o, _ = surface.station_offset(ext[:, 0], ext[:, 1])
        d = np.abs(o) - sc.half[k]
        if d.min() > reach:
            continue
        kc, oc, _ = surface.station_offset(np.array([g.centroid.x]), np.array([g.centroid.y]))
        facts.append((idx, float(st[k].min()), float(st[k].max()), "L" if float(oc[0]) > 0 else "R", float(d.min()), g.area))
    jm = sc.junctions()
    pav = getattr(sc, "pav", None)
    solid = shapely.STRtree([g for _, g in sc.buildings]) if sc.buildings else None
    added_polys = []
    n_look = n_add = n_noroom = 0
    for r in rows:
        a, b, side = r["a"], r["b"], r["side"]
        look = read_look(r["value"], r["notes"])
        cands = [f for f in facts if f[3] == side and f[2] >= a - tol and f[1] <= b + tol]
        petrol = r["value"] == "petrol_station"
        if petrol:
            if r["q"] < 4 or any(abs(c_[0] - (a + b) / 2) < 150 and c_[1] == side for c_ in sc.film_canopies):
                continue                    # only where the primary film saw it clearly; one per place
            n_ = r["notes"].lower()
            fascia = "sign_red" if re.search("red|orange", n_) else "banner_yellow" if "yellow" in n_ else \
                "sign_blue" if "blue" in n_ else "sign_green" if "green" in n_ else "steel_white"
            mid = (a + b) / 2
            # the map draws a canopy as a building of class "roof": where one stands on this side within 160 m the canopy
            # goes there (MEASURED place and size; Kirk Michael: the film row is 110 m early) and the map's "roof" is not
            # drawn as a shed; the nearest building beside it becomes the white shop
            roofs = [f for f in facts if f[3] == side and abs((f[1] + f[2]) / 2 - mid) < 160.0
                     and (sc.buildings[f[0]][0].get("class") or "") == "roof"]
            if roofs:
                f = min(roofs, key=lambda f_: abs((f_[1] + f_[2]) / 2 - mid))
                g = sc.buildings[f[0]][1]
                kc, _, _ = surface.station_offset(np.array([g.centroid.x]), np.array([g.centroid.y]))
                kc = int(kc[0])
                rc = np.asarray(g.minimum_rotated_rectangle.exterior.coords)[:, :2]
                e1, e2 = np.linalg.norm(rc[1] - rc[0]), np.linalg.norm(rc[2] - rc[1])
                sc.film_canopies.append((float(st[kc]), side, float(g.centroid.x), float(g.centroid.y),
                                         float(np.arctan2(sc.tn[kc], sc.te[kc])), fascia,
                                         float(np.clip(max(e1, e2), 6.0, 18.0)), float(np.clip(min(e1, e2), 4.0, 10.0))))
                sc.film_style[f[0]] = {"_skip": True}
                shops = [h for h in facts if h[3] == side and h[0] != f[0] and h[5] >= 30.0 and h[0] not in sc.film_style
                         and abs((h[1] + h[2]) / 2 - (f[1] + f[2]) / 2) < 45.0]
                if shops:
                    h = min(shops, key=lambda h_: abs((h_[1] + h_[2]) / 2 - (f[1] + f[2]) / 2) + h_[4])
                    sc.film_style[h[0]] = dict(kind="shop", wall="render_white", storeys=1, roof_shape="flat", roof="flat_grey",
                                               chimneys=0, _source="film look")
                    sc.film_note[h[0]] = f"film look ({r['film']} {r['t']} s): the shop of the filling station: {r['notes'][:60]}"
                    n_look += 1
                continue
            cands = []                      # no mapped canopy: canopy and shop are placed at the row (ESTIMATED place)
            look = {"wall": "render_white", "storeys": 1}
        if cands:
            # what the building is comes from the film too, when the primary film saw a house, shop or pub clearly: a
            # mapped "barn" or unclassed block the film calls a bungalow is drawn as one (windows, door, chimney), not as
            # a blank shed wall at the kerb (Kirk Michael north end, 23,902 m right)
            if r["q"] >= 4 and r["value"] in HOUSE_LIKE:
                look = dict(look, kind=TYPES[r["value"]][0])
                if r["value"] == "bungalow":
                    look.setdefault("storeys", 1)
            if not look:
                continue
            mid = (a + b) / 2
            # a house-sized building first, the one nearest the row's middle and the road; a terrace row dresses all
            big = [f for f in cands if f[5] >= 30.0] or cands
            pick = big if r["value"] == "terrace" else [min(big, key=lambda f: abs((f[1] + f[2]) / 2 - mid) + 0.5 * f[4])]
            for f in pick:
                if f[0] in sc.film_style:
                    continue                # a better-ranked row already spoke for it
                sc.film_style[f[0]] = dict(look, _source="film look")
                if f[5] < 45.0:
                    sc.film_style[f[0]].pop("kind", None)   # a shed-sized footprint stays what the map and rule make it
                sc.film_note[f[0]] = f"film look ({r['film']} {r['t']} s): {r['notes'][:80]}"
                n_look += 1
            continue
        if not sc.c.get("film_buildings_add", True):
            continue
        kind, length, depth, storeys = TYPES[r["value"]]
        length = float(np.clip(b - a, length, STRETCH.get(r["value"], length)))
        far = bool(re.search(r"\bfar\b|distant|glimpsed|roof only|roofs? (only )?seen", r["notes"], re.I))
        back = 20.0 if far else SETBACK.get(r["setback"], 6.0)
        if petrol:
            back = CANOPY[1] + 8.5          # forecourt: 6 m, the canopy, 2.5 m, then the shop
        col, sg = (0, 1.0) if side == "L" else (1, -1.0)
        poly = None
        for shift in (0.0, 10.0, -10.0, 20.0, -20.0):
            c = (a + b) / 2 + shift
            if c < st[0] + length or c > st[-1] - length:
                continue
            k = int(np.argmin(np.abs(st - c)))
            if jm[max(k - 3, 0):k + 4, col].any():
                continue                    # a side road's mouth
            pv = sc.c["pavement_width_m"] if pav is not None and pav[k, col] else 0.0
            o0 = sc.half[k] + pv + back
            t = np.array([sc.te[k], sc.tn[k]])
            lft = sg * np.array([sc.le[k], sc.ln[k]])
            ctr = np.array([sc.pe[k], sc.pn[k]]) + lft * (o0 + depth / 2)
            q = Polygon([ctr + t * sx * length / 2 + lft * sy * depth / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            ring = np.asarray(q.exterior.coords)[:-1]
            kk, oo, _ = surface.station_offset(ring[:, 0], ring[:, 1])
            if (np.abs(oo) - sc.half[kk]).min() < sc.c["clearance_m"] + 0.2:
                continue                    # the road bends into it
            if petrol:                      # the forecourt in front of the shop must be clear of buildings too
                q_ = Polygon([ctr + t * sx * length / 2 + lft * sy for sx, sy in
                              ((-1, -depth / 2 - back + 1.0), (1, -depth / 2 - back + 1.0), (1, depth / 2), (-1, depth / 2))])
                if solid is not None and len(solid.query(q_, predicate="intersects")):
                    continue
            if solid is not None and len(solid.query(q.buffer(1.0), predicate="intersects")):
                continue
            if any(q.buffer(1.0).intersects(p_) for p_ in added_polys):
                continue
            if sc.on_side_road(np.r_[ring[:, 0], ctr[0]], np.r_[ring[:, 1], ctr[1]], margin=1.5).any():
                continue
            poly = q
            if petrol:
                cc = np.array([sc.pe[k], sc.pn[k]]) + lft * (sc.half[k] + pv + 6.0 + CANOPY[1] / 2)
                sc.film_canopies.append(((a + b) / 2, side, float(cc[0]), float(cc[1]), float(np.arctan2(t[1], t[0])),
                                         fascia, CANOPY[0], CANOPY[1]))
            break
        if poly is None:
            n_noroom += 1
            continue
        style = dict(look, _source="film added")
        style["kind"] = kind
        if kind in ("barn", "outbuilding", "church", "industrial"):
            style.pop("storeys", None)                      # their wall height is by kind
        elif "storeys" not in style and storeys:
            style["storeys"] = storeys
        if kind in ("detached", "semi", "terrace", "cottage", "pub", "shop"):
            style.setdefault("wall", "render_white")        # ESTIMATED where the note gives no colour: most Manx houses
            style.setdefault("roof", "slate_grey")
            style["roof_shape"] = "gabled"
        if petrol:
            style.update(roof_shape="flat", roof="flat_grey", chimneys=0)
        idx = len(sc.buildings)
        sc.buildings.append(({"id": f"film:{r['film']}:{a:.0f}:{side}", "class": CLASS[kind], "subtype": "", "names": None}, poly))
        added_polys.append(poly)
        facts.append((idx, a, b, side, back, poly.area))
        sc.film_style[idx] = style
        sc.film_note[idx] = f"film added ({r['film']} {r['t']} s; footprint and exact place estimated): {r['notes'][:80]}"
        n_add += 1
    sc.stats["film_buildings"] = {"rows": len(rows), "look_from_film": n_look, "added": n_add, "no_room": n_noroom}
