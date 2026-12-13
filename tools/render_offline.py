"""Rider's-eye still of a built lap from its OBJs and textures, rendered offline in Blender (no game needed).

    python tools/render_offline.py <build dir> <station m> <out.png> [--reach 600] [--ahead 25] [--side 0]

Step 1 (this Python): the objects within --reach of the station are cut out of the build's OBJs into one small
OBJ, re-centred on the camera (world east, north, up), with a JSON of each material's textures.
Step 2 (Blender 4.2 portable, work/tools/blender-4.2.23-windows-x64): imports it, builds each material as rF2
combines it (base x detail x 2 x vertex colour; cut-outs for people, leaves, flags; the road materials from their
PBR albedo and overlay, as L2IBLROAD draws them; scenery on L2IBLSTANDARD(BLEND) from its PBR albedo, overlay
and metal/rough, with vertex colour only where VERTEXCOLOR is on), one sun and a sky, and renders
the view along the road from 1.15 m above it.

NOT the game's renderer: lighting and shadows differ. Road tone checked against the game on 12 Dec: Kirk Michael
22,960 renders the road at sRGB 102, 114, 127 where the v16q still shows 104, 116, 118 (was 167, 175, 184). Use it to compare builds from the same
place, not to judge the final look.
"""
import argparse
import csv
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLENDER = ROOT / "work/tools/blender-4.2.23-windows-x64/blender.exe"


def camera(build, station, ahead, side):
    rows = list(csv.DictReader(open(build / "centreline.csv")))
    st = [float(r["station_m"]) for r in rows]
    i = min(range(len(st)), key=lambda k: abs(st[k] - station))
    j = min(range(len(st)), key=lambda k: abs(st[k] - (station + ahead)))
    p = [float(rows[i][k]) for k in ("x_east", "y_north", "z_up")]
    q = [float(rows[j][k]) for k in ("x_east", "y_north", "z_up")]
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = (dx * dx + dy * dy) ** 0.5 or 1.0
    # side > 0: to the left of the centre line (metres)
    p[0] += -dy / n * side
    p[1] += dx / n * side
    return p, q


def lod_choice(build, centre):
    """--lod far (item 2b): which objects the game draws at this camera for two-level instances. Returns (skip, files):
    the names to leave out (LOD0 beyond its switch, LOD1 within it) and the lod1 OBJ files to read. The switch is
    performance.lod.kinds[kind].switch_m + the LOD0 object's radius, from its centre, as rf2_files writes it."""
    import yaml
    perf = (yaml.safe_load(open(ROOT / "config/track.yaml", encoding="utf-8")) or {}).get("performance") or {}
    kinds = ((perf.get("lod") or {}).get("kinds")) or {}
    rows = {r["name"]: r for r in csv.DictReader(open(build / "objects.csv", encoding="utf-8"))}
    skip = set()
    for n, r in rows.items():
        if not n.endswith("_LOD1") or r.get("lod_of", n[:-5]) not in rows:
            continue
        r0 = rows[n[:-5]]
        sw = float((kinds.get(n.split("_")[0]) or {}).get("switch_m", 250.0)) + float(r0["radius_m"])
        far = ((float(r0["east"]) - centre[0]) ** 2 + (float(r0["north"]) - centre[1]) ** 2) ** 0.5 > sw
        skip.add(n[:-5] if far else n)
    files = sorted(build.glob("lod1_s*.obj")) or [f for f in (build / "lod1.obj",) if f.exists()]
    return skip, files


def cut(build, centre, reach, out_obj, parts=None, no_normals=False, lod=None):
    """Objects with a vertex within reach of centre (east, north) -> one OBJ, re-centred, Z up.
    lod "far": two-level instances drawn as the game would from here (LOD1 beyond the switch); default LOD0 only."""
    cx, cy, cz = centre
    files = sorted(build.glob("track_s*.obj")) + sorted(build.glob("scenery_s*.obj"))
    files = files or [f for f in (build / "track.obj", build / "scenery.obj") if f.exists()]   # pilot: one file each
    skip = set()
    if lod == "far":
        skip, lod_files = lod_choice(build, centre)
        files += lod_files
        print(f"--lod far: {sum(1 for n in skip if not n.endswith('_LOD1'))} instances drawn at LOD1 from here", flush=True)
    if parts:
        files = [f for f in files if any(f.stem.endswith(f"_s{int(k):02d}") for k in parts)]
    mats = set()
    vout, vtout, vnout, fout = [], [], [], []
    for path in files:
        if "coll" in path.name or "horizon" in path.name:
            continue
        V, VT, VN = [], [], []
        objs = []                                         # (name, [(material, [face index lists])])
        cur = None
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                c = line[:2]
                if c == "v ":
                    V.append(line.split()[1:])
                elif c == "vt":
                    VT.append(line.split()[1:3])
                elif c == "vn":
                    VN.append(line.split()[1:4])
                elif c == "f ":
                    # (v, vt, vn): vn 0 when the OBJ gives the face no normal (faceted, or smoothed by its `s` flag)
                    cur[1][-1][1].append([tuple(int(x) if x else 0 for x in (t.split("/") + ["0"])[:3]) for t in line.split()[1:]])
                elif c == "o ":
                    cur = (line.split()[1], [("", [])], {})
                    objs.append(cur)
                elif line.startswith("usemtl"):
                    cur[1].append((line.split()[1], []))
                elif c == "s ":
                    # the smoothing flag, kept per material block: `s 1` = lit smooth across the object's shared
                    # vertices (the track's ground and road, as the game draws them), `s off` = faceted. Before
                    # 12 Dec the cut dropped it, so every offline render drew the ground faceted as well.
                    cur[2][len(cur[1]) - 1] = line.split()[1] not in ("off", "0")
        for name, parts, smooth in objs:
            if name.startswith(("Coll", "TreeShadow", "Mist", "x", "PITLIGHT", "StartLight")) or name in skip:
                continue
            idx = {c_[0] for _, fs in parts for face in fs for c_ in face}
            if not idx:
                continue
            near = False
            # a sample of the object's vertices; a section build's far terrain is one object of 80,000 or more, and 200
            # samples could all miss the 600 m disc (accuracy pass s4: the hill at Windy Corner came and went between renders)
            for a in list(idx)[:: max(1, len(idx) // (200 if len(idx) < 20000 else 8000))]:
                x, y = float(V[a - 1][0]), -float(V[a - 1][2])
                if (x - cx) ** 2 + (y - cy) ** 2 < reach * reach:
                    near = True
                    break
            if not near:
                continue
            remap_v, remap_t, remap_n = {}, {}, {}
            for pi, (m, fs) in enumerate(parts):
                if not fs:
                    continue
                mats.add(m)
                fl = [f"usemtl {m}", "s 1" if smooth.get(pi) and not no_normals else "s off"]
                for face in fs:
                    out = []
                    for a, t, nn in face:
                        if a not in remap_v:
                            v = V[a - 1]
                            x, z, y = float(v[0]) - cx, float(v[1]) - cz, -float(v[2]) - cy
                            col = " ".join(v[3:6]) if len(v) >= 6 else "1 1 1"
                            vout.append(f"v {x:.3f} {y:.3f} {z:.3f} {col}")
                            remap_v[a] = len(vout)
                        if t not in remap_t:
                            vtout.append(f"vt {VT[t - 1][0]} {VT[t - 1][1]}")
                            remap_t[t] = len(vtout)
                        if nn and not no_normals:
                            if nn not in remap_n:
                                q = VN[nn - 1]
                                vnout.append(f"vn {q[0]} {-float(q[2]):.3f} {q[1]}")      # (x, up, -north) -> (east, north, up)
                                remap_n[nn] = len(vnout)
                            out.append(f"{remap_v[a]}/{remap_t[t]}/{remap_n[nn]}")
                        else:
                            out.append(f"{remap_v[a]}/{remap_t[t]}")
                    fl.append("f " + " ".join(out))
                fout.append((name, fl))
        print(f"{path.name}: {len(fout)} objects kept so far", flush=True)
    with open(out_obj, "w") as f:
        f.write("\n".join(vout) + "\n" + "\n".join(vtout) + "\n" + "\n".join(vnout) + "\n")
        for name, fl in fout:
            f.write(f"o {name}\n" + "\n".join(fl) + "\n")
    return mats


def pbr_road(build, name, e):
    """The game draws the road materials (`pbr: L2IBLROAD`) from their PBR maps, not from the legacy two-stage
    maps that materials.json still lists for the GMT. Hand the renderer the PBR albedo (smc_<name>_Albr, sRGB colour
    with roughness in alpha) and the 512 m overlay (smc_<name>_Ova, mid-grey = no change) as the game's material JSON
    names them. Before 12 Dec the renders drew the road from b_*/d_* at about sRGB 183 where the game shows about 91
    to 115 (docs/reviews/road-surface-v16s.md section 1), so every road tone and road mark was misjudged."""
    if not e or e.get("pbr") != "L2IBLROAD" or "--legacy-road" in sys.argv:
        return e
    f = build / "materials" / f"{name}.json"
    if not f.exists():
        return e
    j = json.load(open(f, encoding="utf-8"))
    on = {k for k, v in (j.get("preprocessorFlags") or {}).items() if v == "@Null"}
    tex = {t["Name"]: t.get("Texture") for t in j.get("textures", []) if t.get("Texture")}
    maps = {}
    if "ALBEDOROUGHMAP" in on and tex.get("albedoMap"):
        maps["albedo"] = tex["albedoMap"] + ".dds"
    if "OVERLAYMAP" in on and tex.get("overlayMap"):
        maps["overlay"] = tex["overlayMap"] + ".dds"
    if not maps.get("albedo"):
        return e
    adj = ((j.get("parameters") or {}).get("cbParameters") or {}).get("Material_Adjust") or {}
    return {**e, "pbr_road": {**maps, "tint": adj.get("AlbedoTint", [1, 1, 1, 1])[:3]}}


def pbr_scenery(build, name, e):
    """Scenery on L2IBLSTANDARD / L2IBLSTANDARDBLEND (13 Dec, config/materials.yaml pbr.scenery): the game draws it
    from its JSON's maps, not the legacy ones. Hand the renderer the albedo (sRGB; cut-out alpha where the slot is
    CHROMAKEY), the BLEND overlay (mid-grey = no change), metal (R) and roughness (G) from the metal/rough map, the
    AlbedoTint and the UV set of each map, and whether VERTEXCOLOR is on (off: the vertex colour is not drawn).
    Not the game's IBL: no environment probe, no normal maps; for comparing builds and switches, not final looks."""
    if not e or e.get("pbr") not in ("L2IBLSTANDARD", "L2IBLSTANDARDBLEND") or "--legacy-scenery" in sys.argv:
        return e
    f = build / "materials" / f"{name}.json"
    if not f.exists():
        return e
    j = json.load(open(f, encoding="utf-8"))
    pf = j.get("preprocessorFlags") or {}
    on = {k for k, v in pf.items() if v == "@Null"}
    slots = {t["Name"]: t for t in j.get("textures", []) if t.get("Texture")}
    def m(slot, switch, uvk):
        t = slots.get(slot)
        return (t["Texture"] + ".dds", pf.get(uvk, "UV_A")) if t and switch in on else None
    adj = ((j.get("parameters") or {}).get("cbParameters") or {}).get("Material_Adjust") or {}
    alb = m("albedoMap", "ALBEDOMAP", "ALBEDOUV")
    if not alb:
        return e
    return {**e, "pbr_std": {"albedo": alb, "overlay": m("albedoAltMap", "ALBEDOALTMAP", "ALBEDOALTUV"),
                             "mr": m("metalRoughMap", "METALLICROUGHNESSMAP", "METALROUGHUV"),
                             "cutout": "CUBETF_CHROMAKEY" in (slots["albedoMap"].get("Flags") or []),
                             "vcol": "VERTEXCOLOR" in on, "tint": adj.get("AlbedoTint", [1, 1, 1, 1])[:3]}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("station", type=float)
    ap.add_argument("out")
    ap.add_argument("--reach", type=float, default=600.0)
    ap.add_argument("--ahead", type=float, default=25.0)
    ap.add_argument("--side", type=float, default=0.0)
    ap.add_argument("--height", type=float, default=1.15)
    ap.add_argument("--parts", default="", help="only these OBJ parts, e.g. 1,13 (default: all; slow)")
    ap.add_argument("--faceted", action="store_true", help="ignore the OBJ's normals and smoothing: every face flat (as the offline renders were before 12 Dec)")
    ap.add_argument("--res", default="2400x1000")
    ap.add_argument("--lod", choices=("near", "far"), default="near",
                    help="far: two-level instances (Walls, Hedges) beyond their switch drawn at LOD1, as in the game; "
                         "near (default): LOD0 everywhere")
    ap.add_argument("--legacy-road", action="store_true",
                    help="draw the road from its legacy two-stage maps (the renders before 12 Dec), not the game's PBR albedo")
    ap.add_argument("--legacy-scenery", action="store_true",
                    help="draw the scenery from its legacy maps even where the build has an IBL JSON (the look before 13 Dec)")
    ap.add_argument("--grain-linear", action="store_true",
                    help="read grain maps as numbers, not sRGB colour (see render_offline_blender.py); default off = as v16r's renders")
    ap.add_argument("--normals", action="store_true",
                    help="apply the legacy materials' normal maps (sBump, DirectX convention) to the lighting: hedge, wall and "
                         "bark relief as the game's bump shaders light it (13 Dec); default off = as earlier renders")
    a = ap.parse_args()
    build = Path(a.build)
    p, q = camera(build, a.station, a.ahead, a.side)
    tmp = Path(os.environ.get("TEMP", "/tmp")) / f"render_offline_{build.name}_{int(a.station)}"
    tmp.mkdir(parents=True, exist_ok=True)
    mats = cut(build, p, a.reach, tmp / "cut.obj", [x for x in a.parts.split(",") if x], a.faceted, a.lod)
    man = json.load(open(build / "textures/materials.json", encoding="utf-8"))["materials"]
    mats_spec = {m: pbr_scenery(build, m, pbr_road(build, m, man.get(m))) for m in mats}
    spec = {"textures": str((build / "textures").resolve()), "materials": mats_spec,
            "cam": [0.0, 0.0, a.height], "look": [q[0] - p[0], q[1] - p[1], q[2] - p[2] + a.height * 0.6],
            "obj": str((tmp / "cut.obj").resolve()), "out": str(Path(a.out).resolve()),
            "grain_linear": bool(a.grain_linear), "normals": bool(a.normals), "res": [int(x) for x in a.res.split("x")]}
    (tmp / "spec.json").write_text(json.dumps(spec))
    r = subprocess.run([str(BLENDER), "--background", "--factory-startup", "--python",
                        str(ROOT / "tools/render_offline_blender.py"), "--", str(tmp / "spec.json")])
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
