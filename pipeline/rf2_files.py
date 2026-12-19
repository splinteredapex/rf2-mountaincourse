"""Write the rFactor 2 scene (.scn) and track database (.gdb) for a built section, and check the meshes
against the limits of the game's GMT format.

    python pipeline/rf2_files.py lap

Reads build/<section>/*.obj and build_info.yaml. Writes build/<section>/rf2/<Venue>/<Venue>_<Layout>/:
    <Venue>_<Layout>.scn   every mesh as an Instance, with collision / drivable / timing flags
    <Venue>_<Layout>.gdb   name, length, place and date (the sun), session rules, track limits
    <Venue>_<Layout>.wet   rubber on the road per session and the default weather
The .gdb and .wet settings are in config/track.yaml.
and build/<section>/objects.csv (every mesh: file, triangles, flags), which the Windows stage reads.

STATUS: not yet loaded in the game. The file layouts follow those written by a working open-source
converter (HelmetPlusOne/ac2rf2, GPL-3.0, used as a format reference only; no code is copied).
Still made on Windows, because they need the game's own files: the .tdf (patched from a stock one),
the .aiw (AI line, pit and grid spots) and the .gmt meshes.

rFactor 2 axes: x = east, y = up, z = north here (left-handed). The Blender exporter writes a Blender
vertex (x, y, z) as (x, z, y), so importing our OBJ with Blender's defaults lands it the right way round.
"""
from __future__ import annotations
import csv, os, re, sys
from pathlib import Path
import yaml

MAX_TRIS = 20000          # a GMT indexes vertices with 16 bits; the exporter crashes past about 21,800 triangles
MAX_NAME = 31             # SCN instance names

DRIVABLE = ("RaceSurface", "PitLane", "VergeL", "VergeR", "Terrain", "SideRoads", "RoadPaint", "Water")   # Water: rivers bog the car down (surfaces.yaml)
SOLID = ("Buildings", "Walls", "Hedges", "RaceDay", "Bridges", "Poles")
GATES = ("xfinish", "xsector1", "xsector2", "xpitin", "xpitout")
LIGHTS = ("StartLight", "PITLIGHTIN", "PITLIGHTOUT")     # found by the game by instance name

SCN_HEADER = """CUBEASF
// {title}
// Map data (c) OpenStreetMap contributors, Overture Maps Foundation (ODbL). Terrain: Copernicus DEM
// (c) DLR e.V. / Airbus Defence and Space, provided under COPERNICUS by the European Union and ESA.
// Land cover: ESA WorldCover (CC BY 4.0). Canopy height: Meta and World Resources Institute (CC BY 4.0).

MaterialPath={venue}\\Assets\\Materials
SearchPath=.
SearchPath={venue}
SearchPath={venue}\\{layout}
SearchPath={venue}\\Assets\\GMTs
SearchPath={venue}\\Assets\\MAPs

MASFile=Commonmaps.MAS

View=mainview
{{
  Clear=False
  Color=(0, 0, 0)
  Size=(1.00, 1.00) Center=(0.5, 0.5)
  FOV=(77.75, 31.25)
  ClipPlanes=(0.50, {far_clip:.2f})
  View=rearview
  {{
    Clear=False
    Color=(0, 0, 0)
    Size=(0.200, 0.100) Center=(0.50, 0.01)
    FOV=(77.75, 31.25)
    ClipPlanes=(0.50, 500.00)
  }}
}}

GroupMethod=Dynamic
MaxShadowRange=(500.00)
{lighting}ReflectPlane=(0.000, -1.000, 0.000, 1.0)

ReflectionMapper=STATIC01
{{
  Type=Cubic
  TextureSize=(512)
  UpdateRate=(0.100)
  StaticSwitch=(300.000)
  Pos=({cx:.2f}, {cy:.2f}, {cz:.2f})
}}

ReflectionMapper=REFMAP0
{{
  Type=Cubic
  TextureSize=(1024)
  UpdateRate=(100.000)
  StaticSwitch=(300.000)
  TrackingIns=True
}}

// The global irradiance probe: the ambient light source, required on every track (Studio 397; every
// stock scene has one). Missing up to v15 (review-v15, finding 7).
IRRADIANCE_PROBE=IRRAD_GLOBAL
{{
  INFLUENCE_RANGE = (0.0)
  PROBE_POSITION = ({cx:.2f}, {cy:.2f}, {cz:.2f})
}}

"""

# scene_lighting "fixed" (up to v14): our own sun, ambient and fog on top of the game's. Stock tracks
# (LochDrummond) define none of them: the game's sky and weather light the scene. Run 14: with ours the
# whole scene was overexposed and yellow-green ("green tarmac"). Default "game" writes nothing.
FIXED_LIGHTING = """AmbientColor=(100, 100, 100)
FogMode=LINEAR FogIn=(50.00) FogOut=(5000.00) FogDensity=(0.00015) FogColor=(205, 215, 235)

Light=Direct00
{
 Type=Directional Color=(255, 255, 255) Dir=(0.250, -0.950, 0.180)
}

"""


def _hm(text: str) -> int:
    h, m = str(text).split(":")
    return int(h) * 60 + int(m)


def apply_lighting_film(track):
    """config/track.yaml `lighting_film` (14 Dec, docs/lighting-test.md): film-matched sky and ambient settings, each
    behind its own `enabled` switch, laid over `sky` and `probe` before anything is written (so sky_variants still override
    them). Returns a new dict; track.yaml itself is unchanged. With every switch off the files are as before."""
    lf = track.get("lighting_film") or {}
    out = dict(track)
    sky = dict(track.get("sky") or {})
    for item in lf.values():
        if isinstance(item, dict) and item.get("enabled") and item.get("sky"):
            sky.update(item["sky"])
    if sky:
        out["sky"] = sky
    probe = dict(track.get("probe") or {})
    for item in lf.values():
        if isinstance(item, dict) and item.get("enabled") and item.get("probe"):
            probe.update(item["probe"])
    if probe:
        out["probe"] = probe
    return out


def gdb_text(layout, venue, cfg, track, info):
    """The track database: name, place and date (which set the sun), session rules, track limits.
    Settings come from config/track.yaml; see docs/track-settings.md for what each one does."""
    rf2 = cfg.get("rf2", {})
    loc, ses, lim, pits = (track.get(k, {}) for k in ("location", "session", "limits", "pits"))
    wx = track.get("weather", {})
    km = info["length_m"] / 1000.0
    name = rf2.get("track_name", cfg["course"]["name"])
    start = lambda k, d="12:00": wx.get(k, {}).get("start", d)          # noqa: E731
    L = [layout, "{",
         "  Filter Properties = StockV8 Historic Modern rFRS TMOD",
         f"  Attrition = {ses.get('attrition', 30)}",
         f"  Max Vehicles = {ses.get('max_vehicles', rf2.get('max_vehicles', 32))}",
         f"  TrackName = {name}", f"  EventName = {name}",
         f"  VenueName = {rf2.get('venue_name', cfg['course']['name'])}",
         f"  Location = {loc.get('place', 'Isle of Man')}",
         f"  Length = {km:.3f} KM / {km * 0.621371:.2f} Miles",
         "  TrackType = Road Course",
         f"  TerrainDataFile = ..\\{venue}.tdf",
         f"  HeadlightsRequired = {str(bool(ses.get('headlights_required', False))).lower()}",
         "",
         "  // start and pits",
         f"  FormationAndStart = {ses.get('formation_and_start', 0)}",
         f"  NumStartingLights = {ses.get('starting_lights', 2)}",
         f"  RaceLaps = {ses.get('race_laps', 3)}",
         f"  GarageDepth = {pits.get('garage_depth_m', 3.5)}",
         "  PitlaneBoundary = 1",
         f"  RacePitKPH = {pits.get('speed_limit_kph', 60)}",
         f"  NormalPitKPH = {pits.get('speed_limit_kph', 60)}",
         "",
         "  // session start times (local)",
         f"  TestDayStart = {start('practice')}",
         f"  Practice1Start = {start('practice')}", f"  Practice2Start = {start('practice')}",
         f"  Practice3Start = {start('practice')}", f"  QualifyStart = {start('qualifying')}",
         f"  WarmupStart = {start('race')}", f"  RaceStart = {start('race')}",
         "",
         "  // place and date: these set where the sun is",
         f"  Latitude = {info['origin_lat']:.3f}", f"  Longitude = {info['origin_lon']:.3f}",
         f"  Altitude = {(info['height_min_asl_m'] + info['height_max_asl_m']) / 2:.0f}",
         f"  RaceDate = {loc.get('race_date', 'June 6, 2026')}",
         f"  TimezoneRelativeGMT = {float(loc.get('timezone_gmt_h', 0.0)):.1f}"]
    if loc.get("dst_range"):
        L.append("  DSTRange=(%s)" % ", ".join(str(v) for v in loc["dst_range"]))
    if track.get("sky"):
        L += ["", "  // air and haze"] + [f"  {k}={float(v):g}" for k, v in track["sky"].items()]
    if lim:
        pe_, nl = lim.get("pit_exit_limits", {}), lim.get("next_lap_thresh", {})
        L += ["", "  // track limits: loose, the walls are the limit",
              f"  CutLeavingScalar = {lim.get('cut_leaving_scalar', 0.5)}",
              f"  CutJoiningScalar = {lim.get('cut_joining_scalar', 0.0)}",
              f"  CutNextLapThreshPractice = {float(nl.get('practice', 3.0)):.1f}",
              f"  CutNextLapThreshQualifying = {float(nl.get('qualifying', 3.0)):.1f}",
              f"  CutNextLapThreshRace = {float(nl.get('race', 50000.0)):.1f}",
              f"  CutPitlaneLimits = {pe_.get('all', 1)}",
              f"  CutPitlaneLimitsPractice = {pe_.get('practice', 1)}",
              f"  CutPitlaneLimitsQualifying = {pe_.get('qualifying', 1)}",
              f"  CutPitlaneLimitsPrivate = {pe_.get('private', 1)}",
              f"  CutPitlaneLimitsRace = {pe_.get('race', 1)}"]
    extra = track.get("gdb_extra") or {}
    if extra:
        L += ["", "  // gdb_extra"] + [f"  {k} = {v}" for k, v in extra.items()]
    L += [f"", f"  SettingsFolder = {layout}", f"  SettingsCopy = {layout}.svm", f"  SettingsAI = {layout}.svm", "}", ""]
    return "\n".join(L)


def wet_text(track):
    """The weather file: rubber on the road at the start of each session (a preset that ships with the
    game) and the default scripted weather, five slots per session."""
    rr = track.get("real_road", {}).get("presets", {})
    wx = track.get("weather", {})
    d = {"sky": 1, "rain_change": 0, "rain_density": 0, "temperature_c": 15, "humidity": 50, "wind_kph": 5,
         "wind_dir_deg": 0, **wx.get("defaults", {})}
    slot = int(wx.get("slot_minutes", 30))
    def pre(k):
        """`natural` = no preset: the road starts as the game makes it. Any other name is a preset file
        <name>.rrbin, which must be in the layout folder (the game looks nowhere else): save one from a
        ModDev session on this track and ship it. Values are quoted, as in the stock tracks."""
        v = str(rr.get(k, "natural"))
        return '"natural"' if v.lower() == "natural" else f'"preset:{v[:-6] if v.lower().endswith(".rrbin") else v}.rrbin"'
    L = ["//[[gMa1.002f (c)2016    ]] [[            ]]", "[Weather Info]", "abstractnodes=1",
         f"RealRoadTD={pre('test_day')}"]
    L += [f"RealRoadP{i}={pre('practice')}" for i in range(1, 5)]
    L += [f"RealRoadQ{i}={pre('qualifying')}" for i in range(1, 5)]
    L += [f"RealRoadWU={pre('warmup')}"]
    L += [f"RealRoadR{i}={pre('race')}" for i in range(1, 5)]
    for head, key in (("Practice Info", "practice"), ("Qualifying Info", "qualifying"), ("Race Info", "race")):
        s_ = wx.get(key, {})
        t0 = _hm(s_.get("start", "12:00"))
        L += ["", f"[{head}]"]

        def val(name, i):
            v = s_.get(name, d[name])
            return v[min(i, len(v) - 1)] if isinstance(v, list) else v
        for i in range(5):
            L += [f"StartTime=({t0 + i * slot})", f"Duration=({slot})", f"Sky=({val('sky', i)})",
                  f"RainChange=({val('rain_change', i)})", f"RainDensity=({val('rain_density', i)})",
                  f"Temperature=({val('temperature_c', i)})", f"Humidity=({val('humidity', i)})",
                  f"WindSpeed=({val('wind_kph', i)})", f"WindDirection=({val('wind_dir_deg', i)})"]
    return "\n".join(L) + "\n"


def scan(folder: Path):
    """Every object in the section's OBJ files: name, file, material, triangles after triangulation."""
    rows = []
    for f in sorted(folder.glob("track*.obj")) + sorted(folder.glob("scenery*.obj")) + sorted(folder.glob("lod1*.obj")):
        cur = None
        with f.open() as fh:
            for line in fh:
                c = line[0]
                if c == "v" and line[1] == " " and cur is not None:
                    q = line.split()
                    x, y, z = float(q[1]), float(q[2]), float(q[3])
                    b = cur["_box"]
                    if "_merge" in cur:            # a terrain piece with drawn verges merged in: the verge part's box
                        mg = cur["_merge"]
                        mg["n"] += 1
                        if mg["n"] > mg["tv"]:
                            b = mg["box"]
                    b[0], b[1], b[2] = min(b[0], x), min(b[1], y), min(b[2], z)
                    b[3], b[4], b[5] = max(b[3], x), max(b[4], y), max(b[5], z)
                    if cur["_pts"] is not None:
                        cur["_pts"].append((x, -z))
                elif c == "o":
                    cur = {"name": line.split()[1], "file": f.name, "material": "", "triangles": 0,
                           "_box": [1e12, 1e12, 1e12, -1e12, -1e12, -1e12]}
                    cur["_pts"] = [] if cur["name"].split("_")[0] in SOLID else None   # for the reach test
                    rows.append(cur)
                elif c == "u" and cur is not None:
                    cur["material"] = line.split()[1]
                elif c == "#" and cur is not None and line.startswith("# ground_merge"):   # build_track Obj._merge_ground
                    kv = dict(t.split("=") for t in line.split()[2:])
                    cur["_merge"] = {"tv": int(kv["terrain_verts"]), "tt": int(kv.get("terrain_tris", 0)), "n": 0,
                                     "box": [1e12, 1e12, 1e12, -1e12, -1e12, -1e12]}
                elif c == "f" and cur is not None:
                    cur["triangles"] += line.count(" ") - 2
    def centre(b):
        if b[0] > b[3]:
            b = [0.0] * 6
        return (round((b[0] + b[3]) / 2, 1), round(-(b[2] + b[5]) / 2, 1),
                round(0.5 * ((b[3] - b[0]) ** 2 + (b[4] - b[1]) ** 2 + (b[5] - b[2]) ** 2) ** 0.5, 1))
    for r in rows:                      # centre (east, north) and radius of each object, for draw distances
        b = r.pop("_box")
        mg = r.pop("_merge", None)
        if mg is not None and mg["n"] > mg["tv"]:
            # the budget keeps counting the merged verge part as verge (4 km), as before the merge
            r["_verge"] = dict(zip(("east", "north", "radius_m"), centre(mg["box"])), triangles=r["triangles"] - mg["tt"])
            if mg["tv"] == 0:           # verges only (a material the piece's terrain lacks)
                b = mg["box"]
            else:
                b = [min(b[i], mg["box"][i]) for i in range(3)] + [max(b[i], mg["box"][i]) for i in range(3, 6)]
        r["east"], r["north"], r["radius_m"] = centre(b)
    return rows


# How far each kind of object is drawn, in metres from the car to the nearest part of the object
# (the .scn LODOut is this plus the object's radius). Ground has no LODOut: the game draws it while its centre is
# within GMT_DEFAULT_M (below). `performance.draw_m`
# in config/track.yaml overrides any of these.
DRAW_M = {"RoadPaint": 350, "RoadAge": 250, "Furniture": 400, "Signs": 300, "Shrubs": 450, "TreesNear": 350, "Rail": 600, "RaceDay": 700,
          "Water": 1200, "Hedges": 900, "Walls": 1000, "SideRoads": 1000, "Markings": 350, "Roofs": 2000,
          "Buildings": 2000, "Bridges": 2000, "Trees": 2200,
          "TreeShadow": 500, "TreeDapple": 500}
DRAW_DEFAULT_M = 1500
# The draw range windows/export_gmt.py gives a GMT whose .scn MeshFile line has no LODOut (every ground, road and verge
# piece): 0-3,000 m from the object's centre. The game honours it: SEEN 18 Dec 2026 in three of Chris's 0.36.0 stills from
# the Mountain, which show the sea sheet where course ground more than 3 km away should be (T-059, docs/far-view.md).
GMT_DEFAULT_M = 3000.0


# Track detail setting (game menu: Low / Medium / High / Full) at which each kind first appears.
# Written as VisGroups in the .scn, in the stock tracks' pattern (compared on the gaming PC, run 11):
# 32 = always, 36 = left out at Low, 34 = High and Full only, 33 = Full only. Which level each bit
# cuts in at is inferred from the stock objects, not yet seen in the game. Only kinds the car cannot
# touch are listed, so the detail setting never changes what the car hits.
DETAIL = {"TreesNear": "full", "Shrubs": "high", "Rail": "high", "Furniture": "medium", "Water": "medium"}
VIS = {"low": 32, "medium": 36, "high": 34, "full": 33}
LEVELS = ("low", "medium", "high", "full")


def cards_detail(detail: dict, cfg: dict, root=None) -> dict:
    """course.yaml horizon.shells_beyond_cards.cards_every_level (15 Dec): while the far shells (FarWoods, tree-tall
    FarHedges and copses) are left out nearer than woodland.far_reach_m because the TreesFar crown cards draw that band
    (and in far_tree_cards.zones, out to their reach_m), the cards must draw at every Track Detail: TreesFar was High and
    above (performance.detail), so at Medium and Low the woods 80-150 m off the road were bare. The VisGroups values the
    stock tracks use only add kinds as the setting rises (rf2_files.VIS), so a shell drawn "below High only" cannot be
    written; the cards at every level cost Medium and Low no more than High already draws. Returns detail with TreesFar
    at the level set (default low) when the switch is on and the shells are cut; unchanged otherwise."""
    hz = (cfg or {}).get("horizon") or {}
    sbc = hz.get("shells_beyond_cards") or {}
    ftc = (((cfg or {}).get("scenery") or {}).get("far_tree_cards") or {})
    zones = bool(ftc.get("enabled") and ftc.get("clear_shells", True) and ftc.get("zones"))
    cel = sbc.get("cards_every_level", False)
    if isinstance(cel, dict):
        on, lv = bool(cel.get("enabled", False)), str(cel.get("detail", "low")).lower()
    else:
        on, lv = bool(cel), "low"
    if not on or not (sbc.get("enabled", False) or zones) or lv not in LEVELS:
        return detail
    if root is not None:
        dpath = Path(root) / "config/dressing.yaml"
        if dpath.exists() and not ((yaml.safe_load(dpath.read_text(encoding="utf-8")) or {}).get("woodland") or {}).get(
                "enabled", False) and not zones:
            return detail                       # no crown cards and no shells cut for them: nothing to fill
    cur = detail.get("TreesFar", "low")
    if LEVELS.index(lv) < LEVELS.index(cur if cur in LEVELS else "low"):
        return {**detail, "TreesFar": lv}
    return detail


def shadow_flags(entry, kind=None):
    """performance.shadows entry -> the MeshFile line's shadow words, as stock writes them.
    An entry is `solid` / `texture` / `none`, or {cast: solid|texture|none, groups: n}: groups add up 1 Low, 2 Medium,
    4 High, 8 Max, the shadow settings at which it casts (15 = all, 14 = Medium up, 12 = High up, 8 = Max).
    Kind `shadow` (tree hulls) is a ShadowObject: casts and is never drawn, as stock's tunnel_shadow."""
    if not entry:
        return ""
    if isinstance(entry, str):
        entry = {"cast": entry}
    if str(entry.get("cast", "solid")).lower() == "none":       # a frame-rate step can switch a kind off
        return ""
    cast = {"solid": "Solid", "texture": "Texture"}[str(entry.get("cast", "solid")).lower()]
    word = "ShadowObject" if kind == "shadow" else "ShadowCaster"
    g = entry.get("groups")
    return f" {word}=(Static, {cast})" + (f" ShadowGroups=({int(g)})" if g else "")


# performance.draw_jitter {Kind: share} (pop-in fix, 0.19.2 lap): each object of the kind is drawn to its distance x a
# factor between 1 - share and 1 + share, fixed by its name (the same every build), so the cells of a kind switch in at
# scattered distances and never along one line. Set by main() before the .scn and the budget are written.
DRAW_JITTER: dict = {}


def jitter_factor(name: str, share: float) -> float:
    """1 +- share, spread evenly and fixed by the object's name."""
    import zlib
    return 1.0 + float(share) * (2.0 * (zlib.crc32(name.encode()) / 0xFFFFFFFF) - 1.0)


def ground_reach(track: dict, rows, cl_rows) -> dict:
    """config/track.yaml far_view.ground_reach -> {Terrain instance name: its LODOut} for the near-ground pieces drawn
    beyond the GMT's own 3,000 m (GMT_DEFAULT_M, from the piece's centre).

    T-078 (Chris, drive of 0.39.1, 18 Dec 2026: "Buildings look like they're floating on water in distant view from
    Kate's Cottage"). SEEN in his still c037_025 (54,639 m) and in an offline render as the game draws: Onchan's far
    houses (FarBuildings_167, drawn to 2,500 m + their 717 m radius) stand 3.1-3.4 km off on the ground of Terrain_059*,
    whose centres lie 3.08-3.30 km away, so the game no longer draws it; the T-059 fill under it lies 30-40 m lower
    (it keeps under the lowest near ground within 210 m on Onchan's slope), below the line of sight, which runs on over
    it to the sea 5.5-6.5 km off. So the houses stand on the sea. Each piece within reach of the course between from_m
    and to_m (the high views over Douglas and Onchan) is drawn to 3,000 m + min(radius_k x its radius, cap_m) from its
    centre instead: the ground under anything nearer than about 3 km is there. Only Terrain (not road, verges or
    side roads). The .scn line gets LODIn/LODOut, which windows/export_gmt.py writes into its GMT (needs the export).
    enabled: false = as 0.39.1 (no LODOut on ground)."""
    gr = (track.get("far_view") or {}).get("ground_reach") or {}
    if not gr.get("enabled", False):
        return {}
    import numpy as np
    k, cap = float(gr.get("radius_k", 0.5)), float(gr.get("cap_m", 400.0))
    lo, hi = float(gr.get("from_m", 50000.0)), float(gr.get("to_m", 56200.0))
    pts = np.array([(float(r["x_east"]), float(r["y_north"])) for r in cl_rows if lo <= float(r["station_m"]) <= hi])
    if not len(pts):
        return {}
    out = {}
    for r in rows:
        if r["kind"] not in ("ground", "scenery_ground") or not r["name"].startswith("Terrain"):
            continue
        ext = min(k * float(r["radius_m"]), cap)
        if ext <= 0:
            continue
        d = float(np.min(np.hypot(pts[:, 0] - float(r["east"]), pts[:, 1] - float(r["north"]))))
        if d < GMT_DEFAULT_M + ext:
            out[r["name"]] = GMT_DEFAULT_M + ext
    by_piece(gr, rows, cl_rows, out)
    return out


def by_piece(gr: dict, rows, cl_rows, out: dict) -> None:
    """far_view.ground_reach.pieces (T-064 follow-up, 19 Dec 2026): named Terrain pieces drawn to their own LODOut
    (lod_m), for the far houses beyond the from_m-to_m window that still stood over the island mesh or the sea (an audit
    every 250 m from 39,000 to 60,750 of what the game draws: Onchan's Terrain_060 under Cronk-ny-Mona and Signpost, the
    Douglas pieces Terrain_001/002/004/005 and Terrain_061). Each LODOut is cut to the piece's distance from any station in
    avoid_m that does not draw it now, so nothing new is drawn there (2.0-2.5 km, the one stretch under the fps floor), and
    never lowers what the window gave. Updates out in place; enabled: false = only the window, as 0.40.11."""
    pc = gr.get("pieces") or {}
    if not pc.get("enabled", False) or not pc.get("lod_m"):
        return
    import numpy as np
    by_name = {r["name"]: r for r in rows if r["kind"] in ("ground", "scenery_ground") and r["name"].startswith("Terrain")}
    av = [(float(a), float(b)) for a, b in (pc.get("avoid_m") or [])]
    apts = np.array([(float(r["x_east"]), float(r["y_north"])) for r in cl_rows
                     if any(a <= float(r["station_m"]) <= b for a, b in av)]).reshape(-1, 2)
    missing = []
    for n, lo in pc["lod_m"].items():
        r = by_name.get(n)
        if r is None:
            missing.append(n)
            continue
        lo, now = float(lo), max(out.get(n, GMT_DEFAULT_M), GMT_DEFAULT_M)
        if len(apts):           # stations there that do not draw it now must still not draw it
            da = np.hypot(apts[:, 0] - float(r["east"]), apts[:, 1] - float(r["north"]))
            da = da[da >= now]
            if len(da):
                lo = min(lo, float(da.min()))
        if lo > now:
            out[n] = lo
    if missing:
        print(f"far_view.ground_reach.pieces: {len(missing)} named pieces not in this build: {', '.join(missing)} "
              "(the terrain was split differently: re-run the audit, docs/far-view.md T-064)")


def far_view(track: dict) -> tuple[float, float | None]:
    """config/track.yaml far_view -> (the view's far clip plane in m, the Horizon draw distance or None to keep
    performance.draw_m's). T-052 (18 Dec 2026): at 13 km the clip plane cut off the south of the island and the sea
    beyond it from the Mountain (Windy Corner: South Barrule 16 km, Langness 22 km, Douglas Bay's open sea 18-26 km;
    Creg-ny-Baa: the sea's horizon). Off = 13 km, as 0.37.0."""
    fv = track.get("far_view") or {}
    if not fv.get("enabled", False):
        return 13000.0, None
    clip = float(fv.get("clip_m", 40000.0))
    return clip, float(fv.get("horizon_draw_m", clip + 1000.0))


def draw_limit(r, draw_m: dict, default_m: float, draw_m_material: dict | None = None) -> float:
    """Draw distance of one object: performance.draw_m_material[kind][material] where set (item 2a-2: detail parts such
    as bark, doors and windows go before the rest of their kind), else performance.draw_m[kind]; times the object's
    draw_jitter factor where its kind has one."""
    kd = r["name"].split("_")[0]
    base = float(draw_m.get(kd, default_m))
    by_mat = (draw_m_material or {}).get(kd) or {}
    d = float(by_mat.get(re.sub(r"#\d+$", "", r.get("material", "")), base))
    j = DRAW_JITTER.get(kd)
    return d * jitter_factor(r["name"], j) if j else d


def draw_budget(rows, out: Path, draw_m: dict, default_m: float, detail: dict, budget: dict, every_m=250.0,
                draw_m_material: dict | None = None, lod_stats: dict | None = None, far_clip_m: float = 13000.0):
    """What the game has to draw from each point of the lap with these draw distances, for a view
    180 degrees wide (three screens): triangles and objects (one draw call each, more with shadows)
    whose nearest part is in range and not behind the car. Worst point of each 5 km, by kind, at
    Full detail, plus the worst point of the lap at each detail setting.
    Ground (no LODOut in the .scn) is counted as the game draws it (T-059, SEEN 18 Dec 2026): the whole piece while its
    centre is within GMT_DEFAULT_M. The rule up to 0.38.0 (Terrain to the far clip, road and verges to 4 km, merged
    verges apart) is kept as the "old rule" columns and lines, for comparison with those builds; lod_stats['old_rule']
    gets its summary."""
    import numpy as np
    with (out / "centreline.csv").open() as f:
        cl = np.array([(float(r["station_m"]), float(r["x_east"]), float(r["y_north"]), float(r["heading_deg"]))
                       for r in csv.DictReader(f)])
    step = max(1, int(every_m / max(cl[1, 0] - cl[0, 0], 1e-6)))
    pts = cl[::step]
    te, tn = np.gradient(cl[:, 1])[::step], np.gradient(cl[:, 2])[::step]
    nr = np.hypot(te, tn)
    te, tn = te / nr, tn / nr
    skip = ("gate", "light", "coll", "shadow", "lod1")       # never drawn (shadow hulls only cast); LOD1 counted with LOD0
    kinds = sorted({r["name"].split("_")[0] for r in rows if r["kind"] not in skip})
    tri = np.zeros((len(pts), len(kinds)))
    obj = np.zeros((len(pts), len(kinds)))
    tri_o = np.zeros((len(pts), len(kinds)))      # the old rule (to 0.38.0)
    obj_o = np.zeros((len(pts), len(kinds)))
    l0_tri, l1_tri = np.zeros(len(pts)), np.zeros(len(pts))
    n_pairs = 0
    for r in rows:
        if r["kind"] in skip:
            continue
        pair = r.get("_lodpair")
        if pair:                # two-level instance (item 2b): one object; LOD0 to the switch, LOD1 from it to LODOut
            sw, out_, t1 = pair
            de, dn = r["east"] - pts[:, 1], r["north"] - pts[:, 2]
            d = np.hypot(de, dn)
            front = de * te + dn * tn > -r["radius_m"]
            l0, l1 = front & (d <= sw), front & (d > sw) & (d <= out_)
            kd = r["name"].split("_")[0]
            for t_, o_ in ((tri, obj), (tri_o, obj_o)):
                t_[:, kinds.index(kd)] += r["triangles"] * l0 + t1 * l1
                o_[l0 | l1, kinds.index(kd)] += 1
            l0_tri += r["triangles"] * l0
            l1_tri += t1 * l1
            n_pairs += 1
            continue
        kd = r["name"].split("_")[0]
        ground = r["kind"] == "ground" or kd in ("VergeL", "VergeR", "Terrain")   # no LODOut: the GMT's own range
        lim = far_clip_m if ground else draw_limit(r, draw_m, default_m, draw_m_material)
        if ground and kd != "Terrain":
            lim = 4000.0                                  # old rule: beyond this the road and verges are hidden by the land

        def in_view(p_, lim_):
            de, dn = p_["east"] - pts[:, 1], p_["north"] - pts[:, 2]
            return (np.hypot(de, dn) - p_["radius_m"] <= lim_) & (de * te + dn * tn > -p_["radius_m"])
        k_ = kinds.index(kd)
        if ground:              # as the game draws it: the whole piece while its centre is within GMT_DEFAULT_M
            de, dn = r["east"] - pts[:, 1], r["north"] - pts[:, 2]
            g_seen = (np.hypot(de, dn) <= r.get("_ground_out", GMT_DEFAULT_M)) & (de * te + dn * tn > -r["radius_m"])
            tri[g_seen, k_] += r["triangles"]
            obj[g_seen, k_] += 1
        vg = r.get("_verge")
        if vg:                  # old rule, merged ground piece: the verge part counted as verge (4 km), one object for both
            t_seen = in_view(r, lim) if r["triangles"] > vg["triangles"] else np.zeros(len(pts), bool)
            v_seen = in_view(vg, 4000.0)
            tri_o[t_seen, k_] += r["triangles"] - vg["triangles"]
            tri_o[v_seen, k_] += vg["triangles"]
            obj_o[t_seen | v_seen, k_] += 1
            continue
        seen = in_view(r, lim)
        tri_o[seen, k_] += r["triangles"]
        obj_o[seen, k_] += 1
        if not ground:
            tri[seen, k_] += r["triangles"]
            obj[seen, k_] += 1
    lines = ["from_km,to_km,worst_station_m,triangles,objects,average_triangles," + ",".join(kinds)
             + ",old_rule_worst_station_m,old_rule_triangles,old_rule_objects"]
    for a in np.arange(0, cl[-1, 0], 5000.0):
        sel = np.where((pts[:, 0] >= a) & (pts[:, 0] < a + 5000.0))[0]
        if not len(sel):
            continue
        s_ = tri[sel].sum(axis=1)
        w = sel[int(np.argmax(s_))]
        so = tri_o[sel].sum(axis=1)
        wo = sel[int(np.argmax(so))]
        lines.append(f"{a / 1000:.0f},{min(a + 5000, cl[-1, 0]) / 1000:.1f},{pts[w, 0]:.0f},{int(s_.max())},{int(obj[w].sum())},"
                     f"{int(s_.mean())}," + ",".join(str(int(v)) for v in tri[w])
                     + f",{pts[wo, 0]:.0f},{int(so.max())},{int(obj_o[wo].sum())}")
    lines.append("")
    lines.append("detail,worst_station_m,triangles,objects,budget_triangles,budget_objects,within_budget")
    summary, old = {}, {}
    for lv in LEVELS:
        on = np.array([LEVELS.index(detail.get(k, "low")) <= LEVELS.index(lv) for k in kinds])
        t_, o_ = tri[:, on].sum(axis=1), obj[:, on].sum(axis=1)
        w = int(np.argmax(t_))
        ok = t_.max() <= budget["triangles"] and o_.max() <= budget["objects"]
        summary[lv] = (int(pts[w, 0]), int(t_.max()), int(o_.max()), bool(ok))
        lines.append(f"{lv},{pts[w, 0]:.0f},{int(t_.max())},{int(o_.max())},{budget['triangles']},{budget['objects']},{'yes' if ok else 'NO'}")
        t_, o_ = tri_o[:, on].sum(axis=1), obj_o[:, on].sum(axis=1)
        w = int(np.argmax(t_))
        old[lv] = (int(pts[w, 0]), int(t_.max()), int(o_.max()))
    lines.append("")
    lines.append("old_rule_detail,worst_station_m,triangles,objects   (ground counted as up to 0.38.0: Terrain to the far clip, road and verges to 4 km)")
    lines += [f"old_rule_{lv},{v[0]},{v[1]},{v[2]}" for lv, v in old.items()]
    (out / "draw_budget.csv").write_text("\n".join(lines) + "\n")
    if lod_stats is not None:
        lod_stats["old_rule"] = old
        w = summary["full"][0]
        i = int(np.argmin(np.abs(pts[:, 0] - w)))
        lod_stats.update(instances=n_pairs, station=w, lod0=int(l0_tri[i]), lod1=int(l1_tri[i]))
    return summary


def lint_lod(scn_text: str, rows) -> list[str]:
    """Item 2b-5: checks on every two-level instance in the written .scn; any problem fails the build.
    LOD0's LODOut must be the same string as LOD1's LODIn (the game refuses the track otherwise: Studio 397, "Export an
    Object LOD"); no level may collide; every MeshFile has an OBJ object; LOD1 has fewer triangles than LOD0; at most
    two levels; every LOD1 object has a LOD0 partner."""
    tris = {r["name"]: r["triangles"] for r in rows}
    bad = []
    for blk in re.findall(r"Instance=(\S+)\s*\{(.*?)\n\}", scn_text, re.S):
        name, body = blk
        if "ObjectLodding=True" not in body:
            continue
        mf = re.findall(r"MeshFile=(\S+)\.gmt([^\n]*)", body)
        if len(mf) != 2:
            bad.append(f"LOD {name}: {len(mf)} MeshFile lines (two levels only)")
            continue
        rng = [(re.search(r"LODIn=\(([^)]*)\)", a), re.search(r"LODOut=\(([^)]*)\)", a)) for _, a in mf]
        if not all(x and y for x, y in rng):
            bad.append(f"LOD {name}: a level without LODIn/LODOut")
            continue
        if rng[0][1].group(1) != rng[1][0].group(1):
            bad.append(f"LOD {name}: LOD0 LODOut ({rng[0][1].group(1)}) != LOD1 LODIn ({rng[1][0].group(1)})")
        if float(rng[0][0].group(1)) != 0.0 or float(rng[1][1].group(1)) <= float(rng[1][0].group(1)):
            bad.append(f"LOD {name}: ranges out of order")
        if any("CollTarget=True" in a for _, a in mf):
            bad.append(f"LOD {name}: a level with CollTarget=True")
        for g, _ in mf:
            if g not in tris:
                bad.append(f"LOD {name}: MeshFile {g} has no OBJ object")
        if mf[0][0] in tris and mf[1][0] in tris and tris[mf[1][0]] >= tris[mf[0][0]]:
            bad.append(f"LOD {name}: LOD1 {tris[mf[1][0]]} triangles, not fewer than LOD0's {tris[mf[0][0]]}")
    names = set(tris)
    bad += [f"LOD {n}: LOD1 object with no LOD0 partner" for n in names if n.endswith("_LOD1") and n[:-5] not in names]
    return bad


def reach(rows, out: Path):
    """For every solid object: metres from the road edge to its nearest vertex (near_edge_m). An
    object wholly beyond collision.solid_reach_m cannot be hit, so it gets no collision."""
    import numpy as np
    from scipy.spatial import cKDTree
    with (out / "centreline.csv").open() as f:
        cl = np.array([(float(r["x_east"]), float(r["y_north"]), float(r["width_m"])) for r in csv.DictReader(f)][::3])
    tree = cKDTree(cl[:, :2])
    for r in rows:
        pts = r.pop("_pts", None)
        r["near_edge_m"] = ""
        if pts:
            d, i = tree.query(np.array(pts))
            r["near_edge_m"] = round(float((d - cl[i, 2] / 2).min()), 1)


def flags(name: str):
    kind = name.split("_")[0]
    if kind.startswith("CollVerge"):        # collision meshes (build_track.py, collision.py): never drawn
        return "coll", True, True
    if kind == "CollSolid":
        return "coll", True, False
    if kind == "CollGround":                # far terrain band (collision.py): the car can land on it
        return "coll", True, True
    if kind in ("TreeShadow", "TreeDapple"):   # tree shadow hulls (scenery.py _tree_hull): cast, never drawn
        return "shadow", False, False
    if name in GATES:
        return "gate", True, False
    if name in LIGHTS:
        return "light", False, False
    if kind in DRIVABLE:
        return "ground", True, True
    if kind in SOLID:
        return "solid", True, False
    return "visual", False, False


def main(section="lap", config=None):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from project import read
    import numpy as np
    cfg, root, work = read(config)
    out = work / "build" / section
    info = yaml.safe_load((out / "build_info.yaml").read_text())
    rf2 = cfg.get("rf2", {})
    venue = rf2.get("venue", "SnaefellMountain")
    layout = f"{venue}_{rf2.get('layout', 'Lap')}"
    rows = scan(out)
    if not rows:
        sys.exit(f"no OBJ files in {out}: run build_track.py {section} first")

    # Collision: only what the car can reach (Run 11: the game's collision cache was 199 MB against
    # 8 MB for a stock track, because 3.3 M triangles were collidable).
    track_path = root / "config/track.yaml"
    track = yaml.safe_load(track_path.read_text()) if track_path.exists() else {}
    track = apply_lighting_film(track)
    col = {"terrain": False, "solid_reach_m": 12.0, **(track.get("collision") or {})}
    paint = bool((track.get("markings") or {}).get("collide", False))
    reach(rows, out)
    # Separate collision meshes (collision.mesh): the drawn verge of a chunk that has a CollVerge mesh,
    # and the drawn solids listed by collision.py, are then only drawn.
    coll_chunks = {r["name"].split("_")[1] for r in rows if r["name"].startswith("CollVerge")}
    lst = out / "collision_replaced.csv"
    replaced = set(lst.read_text().split()[1:]) if lst.exists() and any(r["name"].startswith("CollSolid") for r in rows) else set()
    mist_rows = []
    if not (track.get("mist") or {}).get("draw", True):       # hill fog left out of the game files
        mist_rows = [r for r in rows if r["name"].startswith("Mist")]   # (kept as the variants/mist.scn A/B file)
        rows = [r for r in rows if not r["name"].startswith("Mist")]
    problems = []
    seen = set()
    for r in rows:
        r["kind"], r["collide"], r["drivable"] = flags(r["name"])
        k0 = r["name"].split("_")[0]
        if (k0 == "Terrain" and not col["terrain"]) or (k0 == "RoadPaint" and not paint):
            r["kind"], r["collide"], r["drivable"] = "scenery_ground", False, False
        elif r["kind"] == "solid" and r["near_edge_m"] != "" and r["near_edge_m"] > float(col["solid_reach_m"]):
            r["kind"], r["collide"] = "visual", False
        if k0 in ("VergeL", "VergeR") and r["name"].split("_")[1] in coll_chunks:
            r["kind"], r["collide"], r["drivable"] = "scenery_ground", False, False
        elif r["name"] in replaced:
            r["kind"], r["collide"] = "visual", False
        if r["triangles"] > MAX_TRIS:
            problems.append(f"{r['name']}: {r['triangles']} triangles (limit {MAX_TRIS}); the Windows stage must split it")
        if len(r["name"]) > MAX_NAME:
            problems.append(f"{r['name']}: name longer than {MAX_NAME} characters")
        if r["name"].lower() in seen:
            problems.append(f"{r['name']}: duplicate object name")
        seen.add(r["name"].lower())
    # two-level instances (item 2b): <name>_LOD1 in lod1_sNN.obj is the far level of <name>; never collides
    by_name = {r["name"]: r for r in rows}
    for r in rows:
        r.setdefault("lod", "")
        r.setdefault("lod_of", "")
        if r["name"].endswith("_LOD1"):
            r["kind"], r["collide"], r["drivable"] = "lod1", False, False
            r["lod"], r["lod_of"] = 1, r["name"][:-5]
            p0 = by_name.get(r["name"][:-5])
            if p0 is not None:
                p0["lod"], p0["_lod1"] = 0, r
    # every material the car can touch needs a surface in config/surfaces.yaml, or it has no grip in the game
    surf_path = root / "config/surfaces.yaml"
    if surf_path.exists():
        from tdf import load_surfaces
        known = {m for s_ in load_surfaces(surf_path).values() for m in s_["materials"]}
        loose = sorted({r["material"] for r in rows if r["collide"] and r["material"] not in known})
        problems += [f"material {m}: no surface in config/surfaces.yaml" for m in loose]
    missing = [g for g in ("xfinish", "xsector1", "xsector2") if g not in {r["name"] for r in rows}]
    problems += [f"missing timing gate {g}" for g in missing]
    if info.get("closed_lap") and "StartLight" not in {r["name"] for r in rows}:
        problems.append("missing StartLight object: a race will not start without it")

    with (out / "objects.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["name", "file", "kind", "material", "triangles", "collide", "drivable", "near_edge_m",
                                           "east", "north", "radius_m", "lod", "lod_of"], extrasaction="ignore")
        wr.writeheader()
        wr.writerows(rows)

    # the global probe and static reflection mapper (track.yaml probe): an open stretch, not the dressed start
    # (review-v16a 8); game axes x east, y up, z north
    pcfg = track.get("probe") or {}
    with (out / "centreline.csv").open() as f:
        rows_c = list(csv.DictReader(f))
    ps = float(pcfg.get("station_m", 0.0))
    first = min(rows_c, key=lambda r_: abs(float(r_["station_m"]) - ps))
    probe_up = float(pcfg.get("above_m", 5.0))
    lay_dir = out / "rf2" / venue / layout
    lay_dir.mkdir(parents=True, exist_ok=True)
    lighting = FIXED_LIGHTING if track.get("scene_lighting", "game") == "fixed" else ""
    # A fog line of our own with the game's lighting (config/track.yaml scene_fog; docs/far-view.md): a test of whether
    # the game still honours the scene's fog keys. Off by default: stock scenes write none.
    fog = track.get("scene_fog") or {}

    def fog_line(density):
        return ("FogMode=%s FogIn=(%.2f) FogOut=(%.2f) FogDensity=(%.6f) FogColor=(%d, %d, %d)\n\n" % (
            fog.get("mode", "EXP"), float(fog.get("in_m", 50.0)), float(fog.get("out_m", 13000.0)),
            float(density), *[int(v) for v in fog.get("colour", [196, 213, 237])]))
    if fog.get("enabled") and not lighting:
        lighting = fog_line(fog.get("density", 0.00014))

    far_clip, horizon_m = far_view(track)

    def header(lighting_):
        return SCN_HEADER.format(title=cfg["course"]["name"], venue=venue, layout=layout, lighting=lighting_,
                                 cx=float(first["x_east"]), cy=float(first["z_up"]) + probe_up, cz=float(first["y_north"]),
                                 far_clip=far_clip)
    lines = [header(lighting)]
    perf = track.get("performance") or {}
    # Frame-rate steps for the TT rig (config/perf_profiles.yaml), applied on top when PERF_STEP=N is set, so a cut can
    # be tried in minutes with windows/layout_only.py (layout files only, no mesh export)
    step_n = int(os.environ.get("PERF_STEP", "0") or 0)
    prof_path = root / "config/perf_profiles.yaml"
    if step_n and prof_path.exists():
        import copy
        perf = copy.deepcopy(perf)
        for st_ in (yaml.safe_load(prof_path.read_text()) or {}).get("steps", [])[:step_n]:
            for key, val in (st_.get("set") or {}).items():
                perf.setdefault(key, {}).update(val)
            print(f"performance step: {st_.get('name')}")
    draw_m = {**DRAW_M, **(perf.get("draw_m") or {})}
    if horizon_m:                                   # track.yaml far_view: the island drawn out to the far clip plane
        draw_m["Horizon"] = horizon_m
    draw_m_material = perf.get("draw_m_material") or {}     # item 2a-2: per kind and material; delete the key to switch off
    DRAW_JITTER.clear()
    DRAW_JITTER.update({k: float(v) for k, v in (perf.get("draw_jitter") or {}).items() if v})
    detail = cards_detail({**DETAIL, **(perf.get("detail") or {})}, cfg, root)
    shadows = perf.get("shadows") or {}
    budget ={"triangles": 1500000, "objects": 1200, **(perf.get("budget") or {})}
    lod = float(perf.get("default_m", rf2.get("scenery_lod_out_m", DRAW_DEFAULT_M)))
    if "tree_near_lod_out_m" in rf2 and "TreesNear" not in (perf.get("draw_m") or {}):
        draw_m["TreesNear"] = rf2["tree_near_lod_out_m"]
    # two-level instances (item 2b): performance.lod {enabled, object_lodding, kinds: {Kind: {switch_m}}}
    lodc = perf.get("lod") or {}
    lod_on = bool(lodc.get("enabled")) and bool(lodc.get("object_lodding", True))
    import life3d                                   # crowds.yaml life3d: Crowds gets two levels (3D bodies, cards)
    lod_kinds = life3d.lod_kinds(lodc.get("kinds")) if lod_on else {}
    lod_note = {"pairs": 0, "single_collides": 0, "single_switch_beyond_out": 0, "lod1_unused": 0}
    far_out = ground_reach(track, rows, rows_c)   # not "reach": that is the function above
    if far_out:
        print(f"far_view.ground_reach: {len(far_out)} Terrain pieces drawn to {min(far_out.values()):.0f}-"
              f"{max(far_out.values()):.0f} m from their centre (GMT default {GMT_DEFAULT_M:.0f})")
    for r in rows:
        n, gmt = r["name"], r["name"] + ".gmt"
        coll, hat = str(r["collide"]), str(r["drivable"])
        if r["kind"] == "lod1":
            continue                                    # written in its LOD0 partner's instance
        if r["kind"] == "gate":
            # as stock (LochDrummond_Long.scn): pit gates respond PITSTOP, the finish and sectors TIMING;
            # no Change/VisGroups on gates. Up to v14 all five were TIMING (review-v14 5.1 C: likely
            # the "Speeding In Pitlane" on the open road)
            resp = "PITSTOP" if n in ("xpitin", "xpitout") else "TIMING"
            lines.append(f"Instance={n}\n{{\n  Render=False\n"
                         f"  MeshFile={gmt} CollTarget=True HATTarget=False\n  Response=VEHICLE,{resp}\n}}\n")
        elif r["kind"] == "coll":
            lines.append(f"Instance={n}\n{{\n  Render=False\n  MeshFile={gmt} CollTarget=True HATTarget={hat}\n}}\n")
        elif r["kind"] == "light":
            lines.append(f"Instance={n}\n{{\n  MeshFile={gmt} CollTarget=False HATTarget=False\n}}\n")
        elif r["kind"] == "scenery_ground" and r["name"].startswith("RoadPaint"):
            lod_ = float(draw_m.get("RoadPaint", lod)) + float(r["radius_m"])
            lines.append(f"Instance={n}\n{{\n  VisGroups=(32)\n  MeshFile={gmt} CollTarget=False HATTarget=False "
                         f"LODIn=(0.0) LODOut=({lod_:.1f})\n}}\n")
        elif r["kind"] in ("ground", "scenery_ground"):
            if n in far_out:      # far_view.ground_reach (T-078): drawn beyond the GMT's own 3,000 m
                r["_ground_out"] = far_out[n]
                lines.append(f"Instance={n}\n{{\n  MeshFile={gmt} CollTarget={coll} HATTarget={hat} "
                             f"LODIn=(0.0) LODOut=({far_out[n]:.1f})\n}}\n")
            else:
                lines.append(f"Instance={n}\n{{\n  MeshFile={gmt} CollTarget={coll} HATTarget={hat}\n}}\n")
        else:
            lod_ = draw_limit(r, draw_m, lod, draw_m_material) + float(r["radius_m"])
            vis = VIS[detail.get(n.split("_")[0], "low")] if r["kind"] == "visual" else 0
            vis = f"  VisGroups=({vis})\n" if vis else ""       # collidable objects carry none, as the stock walls
            sh = shadow_flags(shadows.get(n.split("_")[0]), r["kind"])   # performance.shadows in config/track.yaml
            l1 = r.get("_lod1")
            kd_ = n.split("_")[0]
            if l1 is not None and kd_ in lod_kinds:
                sw = float((lod_kinds[kd_] or {}).get("switch_m", 250.0)) + float(r["radius_m"])
                if r["collide"]:
                    lod_note["single_collides"] += 1     # never levels on what the car can hit (audit 2b; lint)
                    l1 = None
                elif round(sw, 1) >= round(lod_, 1):      # drawn no further than the switch: one level does
                    lod_note["single_switch_beyond_out"] += 1
                    l1 = None
            else:
                l1 = None
            if l1 is None and r.get("_lod1") is not None:
                lod_note["lod1_unused"] += 1
            if l1 is not None:
                # ObjectLodding: LOD0 to the switch, LOD1 from it to the kind's draw distance, measured from one point.
                # The switch is one string, used for LOD0's LODOut and LOD1's LODIn (and export_gmt reads both back).
                s_sw, s_out = f"{sw:.1f}", f"{lod_:.1f}"
                lines.append(f"Instance={n}\n{{\n{vis}  ObjectLodding=True\n"
                             f"  MeshFile={gmt} CollTarget=False HATTarget=False{sh} LODIn=(0.0) LODOut=({s_sw})\n"
                             f"  MeshFile={l1['name']}.gmt CollTarget=False HATTarget=False{sh} LODIn=({s_sw}) LODOut=({s_out})\n}}\n")
                r["_lodpair"] = (float(s_sw), float(s_out), l1["triangles"])
                lod_note["pairs"] += 1
            else:
                lines.append(f"Instance={n}\n{{\n{vis}  MeshFile={gmt} CollTarget={coll} HATTarget={hat}{sh} "
                             f"LODIn=(0.0) LODOut=({lod_:.1f})\n}}\n")
    scn_text = "\n".join(lines)
    (lay_dir / f"{layout}.scn").write_text(scn_text, newline="\r\n")
    # Item 6: A/B variants of the scene fog and the sky haze, the same scene otherwise (scene_fog.variants and
    # sky_variants in config/track.yaml). windows/layout_only.py --variant <name> installs one in a minute.
    var_dir = out / "rf2" / "variants"
    if var_dir.exists():
        for old_ in var_dir.iterdir():
            old_.unlink()
    for vname, dens in (fog.get("variants") or {}).items():
        if lighting and not fog.get("enabled"):
            break                                   # fixed lighting: its own fog line already
        var_dir.mkdir(parents=True, exist_ok=True)
        (var_dir / f"{vname}.scn").write_text("\n".join([header(fog_line(dens))] + lines[1:]), newline="\r\n")
    for vname, keys in (track.get("sky_variants") or {}).items():
        var_dir.mkdir(parents=True, exist_ok=True)
        tv = dict(track, sky={**(track.get("sky") or {}), **(keys or {})})
        xyz_ = np.array([[float(r_["x_east"]), float(r_["y_north"]), float(r_["z_up"])] for r_ in rows_c])
        l3 = float(np.linalg.norm(np.diff(xyz_, axis=0), axis=1).sum())
        (var_dir / f"{vname}.gdb").write_text(gdb_text(layout, venue, cfg, tv, dict(info, length_m=l3)), newline="\r\n")
    if mist_rows:
        # Mist off by default (13 Dec, evaluation-20261213 item 6: the 2023 film has clear tops in every Mountain frame),
        # still switchable: variants/mist.scn is the default scene plus the hill-fog shells (their GMTs are exported as
        # before), `python windows/layout_only.py --variant mist`; or mist.draw: true in config/track.yaml.
        var_dir.mkdir(parents=True, exist_ok=True)
        ml = []
        for r in mist_rows:
            n = r["name"]
            lod_ = draw_limit(r, draw_m, lod, draw_m_material) + float(r["radius_m"])
            vis = VIS[detail.get("Mist", "low")]
            vis = f"  VisGroups=({vis})\n" if vis else ""
            ml.append(f"Instance={n}\n{{\n{vis}  MeshFile={n}.gmt CollTarget=False HATTarget=False "
                      f"LODIn=(0.0) LODOut=({lod_:.1f})\n}}\n")
        (var_dir / "mist.scn").write_text("\n".join(lines + ml), newline="\r\n")
    if var_dir.exists():
        print(f"variants (windows/layout_only.py --variant <name>): {sorted(f.name for f in var_dir.iterdir())}")
    problems += lint_lod(scn_text, rows)
    lst_ = {}
    for lv, (s_w, t_w, o_w, ok) in draw_budget(rows, out, draw_m, lod, detail, budget, draw_m_material=draw_m_material,
                                               lod_stats=lst_, far_clip_m=far_clip).items():
        o_s, o_t, o_o = lst_.get("old_rule", {}).get(lv, (0, 0, 0)) if lst_ else (0, 0, 0)
        print(f"draw budget, {lv:6s} detail: worst point {s_w:6d} m, {t_w:9,} triangles, {o_w:5,} objects in a 180 degree view"
              + ("" if ok else "   OVER BUDGET")
              + f"   (old rule, as to 0.38.0: {o_s} m, {o_t:,} triangles, {o_o:,} objects)")
    print(f"LOD: {lst_.get('instances', 0)} instances with 2 levels; worst view ({lst_.get('station', 0)} m) LOD0 "
          f"{lst_.get('lod0', 0):,} tris, LOD1 {lst_.get('lod1', 0):,} tris (performance.lod: "
          f"{'on' if lod_on else 'off'}; {lod_note})")
    xyz = np.array([[float(r_["x_east"]), float(r_["y_north"]), float(r_["z_up"])] for r_ in rows_c])
    len3d = float(np.linalg.norm(np.diff(xyz, axis=0), axis=1).sum())   # 3D, as the game and the .aiw (review-v16f 4)
    (lay_dir / f"{layout}.gdb").write_text(gdb_text(layout, venue, cfg, track, dict(info, length_m=len3d)), newline="\r\n")
    (lay_dir / f"{layout}.wet").write_text(wet_text(track), newline="\r\n")
    presets = {str(v) for v in (track.get("real_road", {}).get("presets") or {}).values() if str(v).lower() != "natural"}
    if presets:
        print(f"note: Real Road presets {sorted(presets)} need <name>.rrbin files in the layout folder on Windows")

    tris = sum(r["triangles"] for r in rows)
    by = {}
    for r in rows:
        k = re.sub(r"_.*", "", r["name"])
        by[k] = by.get(k, 0) + r["triangles"]
    print(f"{len(rows)} meshes, {tris:,} triangles")
    ctris = sum(r["triangles"] for r in rows if r["collide"])
    print(f"collision: {ctris:,} triangles in {sum(1 for r in rows if r['collide'])} objects; expected collision cache "
          f"(.cbash) about {ctris * 199 / 3290313:.0f} MB (v11: 3,290,313 triangles made 199 MB)")
    for k, v in sorted(by.items(), key=lambda kv: -kv[1]):
        print(f"  {k:<14}{v:>10,}")
    print(f"wrote {lay_dir.relative_to(work)}/{layout}.scn, .gdb and .wet, and objects.csv")
    if problems:
        print(f"{len(problems)} problems:")
        for p_ in problems[:20]:
            print("  " + p_)
    return problems


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("section", nargs="?", default="lap")
    ap.add_argument("--config", default=None)
    a = ap.parse_args()
    sys.exit(1 if main(a.section, a.config) else 0)
