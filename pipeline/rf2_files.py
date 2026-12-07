"""Write the rFactor 2 scene (.scn) and track database (.gdb) for a built section, and check the meshes
against the limits of the game's GMT format.

    python pipeline/rf2_files.py lap

Reads build/<section>/*.obj and build_info.yaml. Writes build/<section>/rf2/<Venue>/<Venue>_<Layout>/:
    <Venue>_<Layout>.scn   every mesh as an Instance, with collision / drivable / timing flags
    <Venue>_<Layout>.gdb   name, length, position on Earth, session times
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

DRIVABLE = ("RaceSurface", "PitLane", "VergeL", "VergeR", "Terrain", "SideRoads")
SOLID = ("Buildings", "Walls", "Hedges", "RaceDay")
GATES = ("xfinish", "xsector1", "xsector2", "xpitin", "xpitout")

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

GDB = """{layout}
{{
  Filter Properties = StockV8 Historic Modern rFRS TMOD
  Attrition = 30
  Max Vehicles = {max_vehicles}
  TrackName = {track_name}
  EventName = {track_name}
  VenueName = {venue_name}
  Location = Isle of Man
  Length = {km:.3f} KM / {mi:.2f} Miles
  TrackType = Road Course
  TerrainDataFile = ..\\{venue}.tdf
  HeadlightsRequired = false
  FormationAndStart = 0
  GarageDepth = 3.5
  PitlaneBoundary = 1
  NumStartingLights = 2
  RaceLaps = 3

  TestDayStart = 12:00
  Practice1Start = 12:00
  Practice2Start = 12:00
  Practice3Start = 12:00
  QualifyStart = 12:00
  WarmupStart = 12:00
  RaceStart = 12:00

  Latitude = {lat:.3f}
  Longitude = {lon:.3f}
  Altitude = {alt:.0f}
}}
"""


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
        elif r["kind"] == "ground":
            lines.append(f"Instance={n}\n{{\n  MeshFile={gmt} CollTarget={coll} HATTarget={hat}\n}}\n")
        else:
            lines.append(f"Instance={n}\n{{\n  MeshFile={gmt} CollTarget={coll} HATTarget={hat} "
                         f"LODIn=(0.0) LODOut=({lod:.1f})\n}}\n")
    (lay_dir / f"{layout}.scn").write_text("\n".join(lines), newline="\r\n")
    km = info["length_m"] / 1000.0
    (lay_dir / f"{layout}.gdb").write_text(GDB.format(
        layout=layout, venue=venue, track_name=rf2.get("track_name", cfg["course"]["name"]),
        venue_name=rf2.get("venue_name", cfg["course"]["name"]), km=km, mi=km * 0.621371,
        max_vehicles=rf2.get("max_vehicles", 32), lat=info["origin_lat"], lon=info["origin_lon"],
        alt=info["origin_height_asl_m"]), newline="\r\n")

    tris = sum(r["triangles"] for r in rows)
    by = {}
    for r in rows:
        k = re.sub(r"_.*", "", r["name"])
        by[k] = by.get(k, 0) + r["triangles"]
    print(f"{len(rows)} meshes, {tris:,} triangles")
    for k, v in sorted(by.items(), key=lambda kv: -kv[1]):
        print(f"  {k:<14}{v:>10,}")
    print(f"wrote {lay_dir.relative_to(work)}/{layout}.scn and .gdb, and objects.csv")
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
