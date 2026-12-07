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
import csv, re, sys
from pathlib import Path
import yaml

MAX_TRIS = 20000          # a GMT indexes vertices with 16 bits; the exporter crashes past about 21,800 triangles
MAX_NAME = 31             # SCN instance names

DRIVABLE = ("RaceSurface", "PitLane", "VergeL", "VergeR", "Terrain", "SideRoads", "RoadPaint")
SOLID = ("Buildings", "Walls", "Hedges", "RaceDay", "Bridges")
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
  ClipPlanes=(0.50, 13000.00)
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
AmbientColor=(100, 100, 100)
ReflectPlane=(0.000, 1.000, 0.000, 0.000)
FogMode=LINEAR FogIn=(50.00) FogOut=(5000.00) FogDensity=(0.00015) FogColor=(205, 215, 235)

Light=Direct00
{{
 Type=Directional Color=(255, 255, 255) Dir=(0.250, -0.950, 0.180)
}}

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

"""

def _hm(text: str) -> int:
    h, m = str(text).split(":")
    return int(h) * 60 + int(m)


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
    for f in sorted(folder.glob("track*.obj")) + sorted(folder.glob("scenery*.obj")):
        cur = None
        with f.open() as fh:
            for line in fh:
                c = line[0]
                if c == "o":
                    cur = {"name": line.split()[1], "file": f.name, "material": "", "triangles": 0}
                    rows.append(cur)
                elif c == "u" and cur is not None:
                    cur["material"] = line.split()[1]
                elif c == "f" and cur is not None:
                    cur["triangles"] += line.count(" ") - 2
    return rows


def flags(name: str):
    kind = name.split("_")[0]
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
    cfg, root, work = read(config)
    out = work / "build" / section
    info = yaml.safe_load((out / "build_info.yaml").read_text())
    rf2 = cfg.get("rf2", {})
    venue = rf2.get("venue", "SnaefellMountain")
    layout = f"{venue}_{rf2.get('layout', 'Lap')}"
    rows = scan(out)
    if not rows:
        sys.exit(f"no OBJ files in {out}: run build_track.py {section} first")

    problems = []
    seen = set()
    for r in rows:
        r["kind"], r["collide"], r["drivable"] = flags(r["name"])
        if r["triangles"] > MAX_TRIS:
            problems.append(f"{r['name']}: {r['triangles']} triangles (limit {MAX_TRIS}); the Windows stage must split it")
        if len(r["name"]) > MAX_NAME:
            problems.append(f"{r['name']}: name longer than {MAX_NAME} characters")
        if r["name"].lower() in seen:
            problems.append(f"{r['name']}: duplicate object name")
        seen.add(r["name"].lower())
    # every material the car can touch needs a surface in config/surfaces.yaml, or it has no grip in the game
    surf_path = root / "config/surfaces.yaml"
    if surf_path.exists():
        known = {m for s_ in yaml.safe_load(surf_path.read_text())["surfaces"].values() for m in s_["materials"]}
        loose = sorted({r["material"] for r in rows if r["collide"] and r["material"] not in known})
        problems += [f"material {m}: no surface in config/surfaces.yaml" for m in loose]
    missing = [g for g in ("xfinish", "xsector1", "xsector2") if g not in {r["name"] for r in rows}]
    problems += [f"missing timing gate {g}" for g in missing]
    if info.get("closed_lap") and "StartLight" not in {r["name"] for r in rows}:
        problems.append("missing StartLight object: a race will not start without it")

    with (out / "objects.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["name", "file", "kind", "material", "triangles", "collide", "drivable"])
        wr.writeheader()
        wr.writerows(rows)

    # start line in game axes (x east, y up, z north), for the static reflection probe
    with (out / "centreline.csv").open() as f:
        first = next(csv.DictReader(f))
    lay_dir = out / "rf2" / venue / layout
    lay_dir.mkdir(parents=True, exist_ok=True)
    lines = [SCN_HEADER.format(title=cfg["course"]["name"], venue=venue, layout=layout,
                               cx=float(first["x_east"]), cy=float(first["z_up"]) + 5.0, cz=float(first["y_north"]))]
    lod = rf2.get("scenery_lod_out_m", 1500.0)
    for r in rows:
        n, gmt = r["name"], r["name"] + ".gmt"
        coll, hat = str(r["collide"]), str(r["drivable"])
        if r["kind"] == "gate":
            lines.append(f"Instance={n}\n{{\n  Render=False Change=False VisGroups=(32)\n"
                         f"  MeshFile={gmt} CollTarget=True HATTarget=False\n  Response=VEHICLE,TIMING\n}}\n")
        elif r["kind"] == "light":
            lines.append(f"Instance={n}\n{{\n  MeshFile={gmt} CollTarget=False HATTarget=False\n}}\n")
        elif r["kind"] == "ground":
            lines.append(f"Instance={n}\n{{\n  MeshFile={gmt} CollTarget={coll} HATTarget={hat}\n}}\n")
        else:
            lod_ = rf2.get("tree_near_lod_out_m", 350.0) if n.startswith("TreesNear") else lod
            lines.append(f"Instance={n}\n{{\n  MeshFile={gmt} CollTarget={coll} HATTarget={hat} "
                         f"LODIn=(0.0) LODOut=({lod_:.1f})\n}}\n")
    (lay_dir / f"{layout}.scn").write_text("\n".join(lines), newline="\r\n")
    track_path = root / "config/track.yaml"
    track = yaml.safe_load(track_path.read_text()) if track_path.exists() else {}
    (lay_dir / f"{layout}.gdb").write_text(gdb_text(layout, venue, cfg, track, info), newline="\r\n")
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
