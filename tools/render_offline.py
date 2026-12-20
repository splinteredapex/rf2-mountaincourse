"""Rider's-eye still of a built lap from its OBJs and textures, rendered offline in Blender (no game needed).

    python tools/render_offline.py <build dir> <station m> <out.png> [--triple] [--height 1.15] [--side 0]

Step 1 (this Python): the objects the game draws from the camera (default --draw game: read from the build's .scn,
LODIn/LODOut, VisGroups at --detail, far land and sea to the 13 km clip plane) are cut out of the build's OBJs into one
OBJ, re-centred on the camera (world east, north, up), with a JSON of each material's textures and the list of
objects that cast shadows at --shadows.
Step 2 (Blender 4.2 portable, work/tools/blender-4.2.23-windows-x64): imports it, builds each material as rF2
combines it (base x detail x 2 x vertex colour, normal maps; cut-outs alpha-tested at alpha_ref; the road materials
from their PBR albedo and overlay, as L2IBLROAD draws them; scenery on L2IBLSTANDARD(BLEND) from its PBR albedo, overlay
and metal/rough, with vertex colour only where VERTEXCOLOR is on), a June sun and sky, grades the picture as the
game's (fitted to the v16q captures) and renders one view, or the rig's three screens (--triple).

NOT the game's renderer: no IBL probe, no fog, its own shadow filtering. Since 13 Dec the defaults aim to predict the
game (docs/offline-render.md has what it does, the numbers against the v16q captures and the flags for the old
behaviour: --draw reach --sky legacy --alpha dither --no-normals).

Section builds (pipeline/build_track.py <section>) without their own texture build: do not link or copy a lap's
textures in; pass them as a fallback, --textures out/backup/build_lap_vX.Y.Z/textures. Maps, materials.json entries
and the IBL material JSONs (materials/ beside that folder) the section lacks come from there. Without the JSONs the
road falls back to its legacy maps and renders near white (14 Dec 2026). A linked or copied textures folder still
works (links are followed to the lap's materials/; a copy gets the road maps by their pipeline names).
"""
import argparse
import csv
import json
import math
import os
import shutil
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
    sys.path.insert(0, str(ROOT / "pipeline"))
    import life3d
    kinds = life3d.lod_kinds(kinds)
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


# --draw game (13 Dec, evaluation-20261213 plan item 3): draw what the game draws from here, read from the build's own
# .scn, so the render follows the LODIn/LODOut, VisGroups and ShadowCaster lines rf2_files.py wrote (performance.draw_m,
# draw_m_material, lod.kinds, detail, shadows in config/track.yaml) instead of a 600 m disc.
DETAIL_LEVEL = {"low": 0, "medium": 1, "high": 2, "full": 3}
VIS_MIN = {32: 0, 36: 1, 34: 2, 33: 3}          # VisGroups -> lowest Track Detail that draws it (rf2_files.VIS)
SHADOW_BIT = {"off": 0, "low": 1, "medium": 2, "high": 4, "max": 8}   # ShadowGroups bits (rf2_files.shadow_flags)


def read_scn(build):
    """The build's layout .scn -> ({instance: {render, vis, levels: [(mesh, lod_in, lod_out|None, word, groups)]}},
    MaxShadowRange, far clip plane)."""
    import re
    scns = sorted((build / "rf2").glob("*/*/*.scn"))
    if not scns:
        return None, 500.0, 13000.0
    text = scns[0].read_text(encoding="utf-8", errors="ignore")
    msr = re.search(r"MaxShadowRange=\(([\d.]+)\)", text)
    clip = re.search(r"View=mainview\s*\{[^}]*?ClipPlanes=\(([\d.]+),\s*([\d.]+)\)", text)
    inst = {}
    for blk in text.split("\nInstance=")[1:]:
        name = blk.split("\n", 1)[0].strip()
        body = blk.split("\n}", 1)[0]
        vis = re.search(r"VisGroups=\((\d+)\)", body)
        levels = []
        for ln in body.splitlines():
            m = re.search(r"MeshFile=(\S+)\.gmt", ln)
            if not m:
                continue
            li = re.search(r"LODIn=\(([\d.]+)\)", ln)
            lo = re.search(r"LODOut=\(([\d.]+)\)", ln)
            sh = re.search(r"(ShadowCaster|ShadowObject)=\(\w+,\s*(\w+)\)", ln)
            g = re.search(r"ShadowGroups=\((\d+)\)", ln)
            levels.append((m.group(1), float(li.group(1)) if li else 0.0, float(lo.group(1)) if lo else None,
                           sh.group(1) if sh else "", int(g.group(1)) if g else 15))
        inst[name] = {"render": "Render=False" not in body, "vis": int(vis.group(1)) if vis else 32, "levels": levels}
    return inst, float(msr.group(1)) if msr else 500.0, float(clip.group(2)) if clip else 13000.0


GMT_DEFAULT_M = 3000.0      # a level with no LODOut in the .scn: the GMT's own 0-3,000 m (windows/export_gmt.py), from
                            # the object's centre. SEEN in the game 18 Dec 2026 (T-059: 0.36.0 stills from the Mountain)


def game_choice(build, centre, detail="full", shadows="medium", mist=False, ground_to_clip=False):
    """What the game draws from centre (east, north): returns (draw, cast, shadow_only, files, stats).
    An instance's level is drawn when LODIn <= d < LODOut, d from the camera to the object's centre (objects.csv;
    rf2_files writes LODOut as draw_m + radius); a level without LODOut (ground, road, verges) to GMT_DEFAULT_M from its
    centre, as the game draws it (ground_to_clip: to the view's far clip plane, as these renders did up to 18 Dec). Casters: the
    level's ShadowCaster, its ShadowGroups bit for the Shadows setting, and within MaxShadowRange of the camera.
    ShadowObject (tree hulls) cast and are never drawn. Mist shells only with mist=True: EEVEE draws their blended
    alpha as dark smudges against the sky (seen at 47,500 on v16v), not the game's pale haze."""
    inst, msr, clip = read_scn(build)
    if inst is None:
        return None
    rows = {r["name"]: r for r in csv.DictReader(open(build / "objects.csv", encoding="utf-8"))}
    lvl, bit = DETAIL_LEVEL[detail], SHADOW_BIT[shadows]
    draw, cast, shadow_only, files, stats = set(), set(), set(), set(), {}
    for name, ins in inst.items():
        r = rows.get(name)
        if r is None or not ins["render"] or VIS_MIN.get(ins["vis"], 0) > lvl or (name.startswith("Mist") and not mist):
            continue
        d = ((float(r["east"]) - centre[0]) ** 2 + (float(r["north"]) - centre[1]) ** 2) ** 0.5
        for mesh, li, lo, word, groups in ins["levels"]:
            if lo is None:
                lo = clip + float(r["radius_m"]) if ground_to_clip else GMT_DEFAULT_M
            if not (li <= d < lo):
                continue
            mr = rows.get(mesh)
            if mr is None:
                continue
            casts = bool(word) and bool(groups & bit) and d - float(r["radius_m"]) < msr
            if word == "ShadowObject":
                if casts:
                    shadow_only.add(mesh)
                    files.add(mr["file"])
                continue
            draw.add(mesh)
            files.add(mr["file"])
            if casts:
                cast.add(mesh)
            k = mesh.split("_")[0]
            n_, far_ = stats.get(k, (0, 0.0))
            stats[k] = (n_ + 1, max(far_, d))
    return draw, cast, shadow_only, sorted(build / f for f in files), stats


def cut(build, centre, reach, out_obj, parts=None, no_normals=False, lod=None, game=None, sea_bias=1.02, cam_h=1.15, hide=()):
    """Objects with a vertex within reach of centre (east, north) -> one OBJ, re-centred, Z up.
    lod "far": two-level instances drawn as the game would from here (LOD1 beyond the switch); default LOD0 only.
    game: game_choice()'s result: exactly those objects (and the shadow-only hulls), from whichever files hold them,
    the far land in scenery_horizon.obj included; reach and lod are then not used. The sea sheet is scaled away from
    the camera by sea_bias (same picture, a depth bias), since EEVEE drew it over the low land at 5-13 km."""
    cx, cy, cz = centre
    files = sorted(build.glob("track_s*.obj")) + sorted(build.glob("scenery_s*.obj"))
    files = files or [f for f in (build / "track.obj", build / "scenery.obj") if f.exists()]   # pilot: one file each
    skip = set()
    want = None
    if game:
        draw, _, shadow_only, files, _ = game
        want = draw | shadow_only
        lod = None
    if lod == "far":
        skip, lod_files = lod_choice(build, centre)
        files += lod_files
        print(f"--lod far: {sum(1 for n in skip if not n.endswith('_LOD1'))} instances drawn at LOD1 from here", flush=True)
    if parts:
        files = [f for f in files if any(f.stem.endswith(f"_s{int(k):02d}") for k in parts)]
    mats = set()
    vout, vtout, vnout, fout = [], [], [], []
    for path in files:
        if want is None and ("coll" in path.name or "horizon" in path.name):
            continue
        V, VT, VN = [], [], []
        objs = []                                         # (name, [(material, [face index lists])])
        cur = None
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                c = line[:2]
                if c == "v ":
                    V.append(line)                    # split when used: most vertices belong to objects not kept
                elif c == "vt":
                    VT.append(line)
                elif c == "vn":
                    VN.append(line)
                elif c == "f ":
                    # (v, vt, vn): vn 0 when the OBJ gives the face no normal (faceted, or smoothed by its `s` flag)
                    cur[1][-1][1].append([tuple(int(x) if x else 0 for x in (t.split("/") + ["0"])[:3]) for t in line.split()[1:]])
                elif c == "o ":
                    cur = (line.split()[1], [("", [])], {})
                    objs.append(cur)
                    if want is not None and cur[0] not in want:
                        cur = (cur[0], [("", [])], {})            # parsed into a throw-away, not kept
                        objs.pop()
                elif line.startswith("usemtl"):
                    cur[1].append((line.split()[1], []))
                elif c == "s ":
                    # the smoothing flag, kept per material block: `s 1` = lit smooth across the object's shared
                    # vertices (the track's ground and road, as the game draws them), `s off` = faceted. Before
                    # 12 Dec the cut dropped it, so every offline render drew the ground faceted as well.
                    cur[2][len(cur[1]) - 1] = line.split()[1] not in ("off", "0")
        for name, parts, smooth in objs:
            if want is None and (name.startswith(("Coll", "TreeShadow", "TreeDapple", "Mist", "x", "PITLIGHT", "StartLight")) or name in skip
                                 or (hide and name.startswith(hide))):
                continue
            idx = {c_[0] for _, fs in parts for face in fs for c_ in face}
            if not idx:
                continue
            near = want is not None
            k_sea = sea_bias if want is not None and name.startswith("Sea") else 1.0
            # a sample of the object's vertices; a section build's far terrain is one object of 80,000 or more, and 200
            # samples could all miss the 600 m disc (accuracy pass s4: the hill at Windy Corner came and went between renders)
            for a in ([] if near else list(idx)[:: max(1, len(idx) // (200 if len(idx) < 20000 else 8000))]):
                va = V[a - 1].split()
                x, y = float(va[1]), -float(va[3])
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
                            v = V[a - 1].split()[1:]
                            x, z, y = float(v[0]) - cx, float(v[1]) - cz, -float(v[2]) - cy
                            if k_sea != 1.0:
                                x, y, z = x * k_sea, y * k_sea, cam_h + (z - cam_h) * k_sea
                            col = " ".join(v[3:6]) if len(v) >= 6 else "1 1 1"
                            vout.append(f"v {x:.3f} {y:.3f} {z:.3f} {col}")
                            remap_v[a] = len(vout)
                        if t not in remap_t:
                            vt_ = VT[t - 1].split()
                            vtout.append(f"vt {vt_[1]} {vt_[2]}")
                            remap_t[t] = len(vtout)
                        if nn and not no_normals:
                            if nn not in remap_n:
                                q = VN[nn - 1].split()[1:4]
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


def texture_dirs(build, fallback=()):
    """The folders a texture is looked for in, in order: the build's own textures, then each --textures folder."""
    out = []
    for d in [build / "textures", *[Path(x) for x in fallback]]:
        if d.is_dir() and d.resolve() not in [o.resolve() for o in out]:
            out.append(d)
    return out


def material_dirs(build, tex_dirs=()):
    """The folders a material's IBL JSON (<name>.json) is looked for in, in order: the build's own materials/, then
    materials/ beside each texture folder, with links followed. pipeline/textures.py writes the JSONs to
    build/<b>/materials/, NOT into textures/, so a section build that borrows a lap's textures folder (a junction or a
    copy) has the lap's materials.json, which marks the road `pbr: L2IBLROAD`, but no materials/ folder (14 Dec)."""
    out = []
    for d in [build / "materials", *[Path(t).resolve().parent / "materials" for t in tex_dirs]]:
        if d.is_dir() and d.resolve() not in [o.resolve() for o in out]:
            out.append(d)
    return out


def find_json(name, mat_dirs):
    for d in mat_dirs:
        f = Path(d) / f"{name}.json"
        if f.exists():
            return json.load(open(f, encoding="utf-8"))
    return None


def road_tint():
    import yaml
    cfg = yaml.safe_load(open(ROOT / "config/materials.yaml", encoding="utf-8")) or {}
    return list((((cfg.get("pbr") or {}).get("road") or {}).get("adjust") or {}).get("albedo_tint", [1, 1, 1]))[:3]


def road_from_names(name, e, tex_dirs):
    """No JSON for a road material anywhere: the maps materials_json.write_road names, from the manifest's own entry.
    Albedo smc_<a>_Albr, a = the material whose base map it shares (sBase b_<a>.dds: `maps_of`, e.g. the _patched
    ones), overlay smc_<name>_Ova; tint from config pbr.road.adjust. Only if the albedo is in a texture folder."""
    base = ((e.get("slots") or {}).get("sBase") or f"b_{name}.dds")
    a = base[2:-4] if base.startswith("b_") and base.endswith(".dds") else name
    have = lambda f: any((Path(d) / f).exists() for d in tex_dirs)
    if not have(f"smc_{a}_Albr.dds"):
        return None
    ov = f"smc_{name}_Ova.dds"
    return {"albedo": f"smc_{a}_Albr.dds", **({"overlay": ov} if have(ov) else {}), "tint": road_tint()}


def pbr_road(build, name, e, mat_dirs=None, tex_dirs=None):
    """The game draws the road materials (`pbr: L2IBLROAD`) from their PBR maps, not from the legacy two-stage
    maps that materials.json still lists for the GMT. Hand the renderer the PBR albedo (smc_<name>_Albr, sRGB colour
    with roughness in alpha) and the 512 m overlay (smc_<name>_Ova, mid-grey = no change) as the game's material JSON
    names them. Before 12 Dec the renders drew the road from b_*/d_* at about sRGB 183 where the game shows about 91
    to 115 (docs/reviews/road-surface-v16s.md section 1), so every road tone and road mark was misjudged.
    The JSON is looked for in mat_dirs (material_dirs()); without one, the maps are named as the pipeline names them
    (road_from_names) if they are in tex_dirs. 14 Dec: a section build with a borrowed lap textures folder has no
    materials/ folder, so its road fell back to the legacy maps and rendered near white."""
    if not e or e.get("pbr") != "L2IBLROAD" or "--legacy-road" in sys.argv:
        return e
    mat_dirs = material_dirs(build) if mat_dirs is None else mat_dirs
    tex_dirs = texture_dirs(build) if tex_dirs is None else tex_dirs
    j = find_json(name, mat_dirs)
    if j is None:
        guess = road_from_names(name, e, tex_dirs)
        if guess is None:
            print(f"WARNING road material {name}: no {name}.json in {[str(d) for d in mat_dirs]} and no "
                  f"smc_*_Albr.dds in the texture folders: drawn from its legacy maps (far too light). "
                  f"Pass --textures <a lap's textures folder>.", flush=True)
            return e
        return {**e, "pbr_road": guess}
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


def pbr_scenery(build, name, e, mat_dirs=None):
    """Scenery on L2IBLSTANDARD / L2IBLSTANDARDBLEND (13 Dec, config/materials.yaml pbr.scenery): the game draws it
    from its JSON's maps, not the legacy ones. Hand the renderer the albedo (sRGB; cut-out alpha where the slot is
    CHROMAKEY), the BLEND overlay (mid-grey = no change), metal (R) and roughness (G) from the metal/rough map, the
    AlbedoTint and the UV set of each map, and whether VERTEXCOLOR is on (off: the vertex colour is not drawn).
    Not the game's IBL: no environment probe, no normal maps; for comparing builds and switches, not final looks."""
    if not e or e.get("pbr") not in ("L2IBLSTANDARD", "L2IBLSTANDARDBLEND") or "--legacy-scenery" in sys.argv:
        return e
    j = find_json(name, material_dirs(build) if mat_dirs is None else mat_dirs)
    if j is None:
        return e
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
                             "vcol": pf.get("VERTEXCOLOR", "@Undef") != "@Undef", "tint": adj.get("AlbedoTint", [1, 1, 1, 1])[:3]}}


def triple_screens(w, h, eye, angle, bezel):
    """rF2 multiview geometry -> [left, centre, right] cameras: yaw (degrees, + = left), vertical FOV (degrees) and
    horizontal lens shift (fraction of the screen width). The side screen's near edge meets the centre screen's edge
    (plus the bezel) and is turned by angle towards the eye, so its frustum is the eye's view through that rectangle."""
    a = math.radians(angle)
    ex, ey = w / 2 + bezel, eye                        # the side screen's inner edge (x right, y forward)
    ux, uy = math.cos(a), -math.sin(a)                 # along the side screen, outwards
    nx, ny = math.sin(a), math.cos(a)                  # its viewing direction
    dist = ex * nx + ey * ny
    shift = (ex * ux + ey * uy + w / 2) / w            # the screen's centre off the eye's foot, in screen widths
    side = math.degrees(2 * math.atan(h / 2 / dist))
    centre = {"yaw": 0.0, "vfov": math.degrees(2 * math.atan(h / 2 / eye)), "shift_x": 0.0}
    return [{"yaw": angle, "vfov": side, "shift_x": -shift}, centre, {"yaw": -angle, "vfov": side, "shift_x": shift}]


def stitch(parts, out):
    """--triple: the three screens side by side, left to right, as one wide image (as the captures are)."""
    from PIL import Image
    ims = [Image.open(x) for x in parts]
    w = Image.new("RGB", (sum(i.width for i in ims), max(i.height for i in ims)))
    x = 0
    for im in ims:
        w.paste(im.convert("RGB"), (x, 0))
        x += im.width
    w.save(out)


def stitch_depth(parts, out):
    """--triple --depth-grid: the three screens' depth grids side by side, as stitch() does the pictures."""
    gs = [json.load(open(p_)) for p_ in parts]
    json.dump({"k": gs[0]["k"], "dist": [sum((g["dist"][r] for g in gs), []) for r in range(len(gs[0]["dist"]))],
               "kind": [sum((g["kind"][r] for g in gs), []) for r in range(len(gs[0]["kind"]))],
               "mat": [sum((g.get("mat", g["kind"])[r] for g in gs), []) for r in range(len(gs[0]["kind"]))]}, open(out, "w"))
    for p_ in parts:
        Path(p_).unlink()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("build")
    ap.add_argument("station", type=float)
    ap.add_argument("out")
    ap.add_argument("--reach", type=float, default=600.0, help="--draw reach only: objects with a vertex this near")
    ap.add_argument("--ahead", type=float, default=25.0)
    ap.add_argument("--side", type=float, default=0.0)
    ap.add_argument("--height", type=float, default=1.15)
    ap.add_argument("--cam-at", default="", help="camera at this point instead of on the centre line: local x_east,y_north "
                    "(the build's centreline.csv frame; the ground height is the nearest station's), e.g. to view a "
                    "landmark from where a reference photograph was taken")
    ap.add_argument("--look-at", default="", help="aim at this local point x_east,y_north[,z_up] instead of --ahead along the "
                    "line (z: metres above the camera's ground; default the eye height, a level view)")
    ap.add_argument("--lens", type=float, default=None, help="single view: focal length in mm (default 20)")
    ap.add_argument("--parts", default="", help="only these OBJ parts, e.g. 1,13 (default: all; slow)")
    ap.add_argument("--cull-cards", action="store_true",
                    help="cull the back faces of the veg_* leaf cards as the game does (T-074): each double-sided card is lit "
                         "only by the normals of the face turned to the eye")
    ap.add_argument("--faceted", action="store_true", help="ignore the OBJ's normals and smoothing: every face flat (as the offline renders were before 12 Dec)")
    ap.add_argument("--res", default=None, help="image size (default 2400x1000; with --triple each screen, default 2560x1440)")
    ap.add_argument("--draw", choices=("game", "reach"), default="game",
                    help="game (default, 13 Dec): the objects the game draws from here, from the build's .scn (LODIn/LODOut, "
                         "VisGroups at --detail, far land and sea to the 13 km clip plane, shadows per --shadows); "
                         "reach: every object with a vertex within --reach, LOD0, no far land (the renders before 13 Dec)")
    ap.add_argument("--detail", choices=tuple(DETAIL_LEVEL), default="full", help="the game's Track Detail (default full)")
    ap.add_argument("--shadows", choices=tuple(SHADOW_BIT), default="medium",
                    help="the game's Shadows setting (default medium: player.JSON Shadows 2 on the test PC, and the rig advice "
                         "in docs/performance.md); --draw reach: every object casts")
    ap.add_argument("--lod", choices=("near", "far"), default="near",
                    help="--draw reach only. far: two-level instances (Walls, Hedges) beyond their switch drawn at LOD1, as in "
                         "the game; near (default): LOD0 everywhere")
    ap.add_argument("--legacy-road", action="store_true",
                    help="draw the road from its legacy two-stage maps (the renders before 12 Dec), not the game's PBR albedo")
    ap.add_argument("--tex-overlay", default=None,
                    help="folder searched before the build's textures (e.g. regenerated flag frames for a section build)")
    ap.add_argument("--textures", default=None,
                    help="fallback texture folder(s), comma-separated, searched after the build's own textures/ for any "
                         "map, materials.json entry or material JSON (from materials/ beside the folder) the build lacks. "
                         "For a section build without its own texture build: --textures out/backup/build_lap_vX.Y.Z/textures "
                         "(no linking or copying needed; docs/offline-render.md, 'Rendering a section build')")
    ap.add_argument("--legacy-scenery", action="store_true",
                    help="draw the scenery from its legacy maps even where the build has an IBL JSON (the look before 13 Dec)")
    ap.add_argument("--grain-linear", action="store_true",
                    help="read grain maps as numbers, not sRGB colour (see render_offline_blender.py); default off = as v16r's renders")
    ap.add_argument("--no-normals", dest="normals", action="store_false",
                    help="leave out the legacy materials' normal maps (the renders before 13 Dec); default: on, as the game's "
                         "bump shaders light them")
    ap.add_argument("--normals", dest="normals", action="store_true", help=argparse.SUPPRESS)   # the old switch, now the default
    ap.add_argument("--alpha", choices=("clip", "dither"), default="clip",
                    help="cut-outs: clip (default) at each material's alpha_ref (191 of 255) as the game's alpha test; "
                         "dither: soft blended edges (the renders before 13 Dec)")
    ap.add_argument("--sky", choices=("june", "legacy"), default="june",
                    help="june (default): clear June midday, sun 55 degrees up, the sky's colours as measured in the 2023 film, "
                         "the scene graded as the game's picture (--exposure, --saturation, --wb); "
                         "legacy: the low hazy sun, pale sky and AgX view of the renders before 13 Dec")
    ap.add_argument("--sun-az", type=float, default=None, help="sun azimuth, degrees from north (default 215 legacy, 200 june)")
    ap.add_argument("--view", choices=("Standard", "Filmic", "AgX", "Khronos PBR Neutral"), default=None,
                    help="colour view transform (default: Standard for --sky june, AgX for legacy)")
    ap.add_argument("--exposure", type=float, default=None,
                    help="stops: --sky june, the grade's gain (default 1.0, fitted to the v16q captures, docs/offline-render.md); "
                         "legacy: the view's exposure (default 0)")
    ap.add_argument("--saturation", type=float, default=1.5,
                    help="--sky june: saturation about the luminance after the gain (default 1.5, fitted to the v16q captures); "
                         "1 = none")
    ap.add_argument("--wb", default="1,1,0.8", help="--sky june: red, green, blue gains of the grade (default 1,1,0.8, fitted)")
    ap.add_argument("--triple", action="store_true",
                    help="three screens as the game's multiview from --view-params (left, centre, right side by side in one "
                         "image, as the captures are)")
    ap.add_argument("--view-params", default="0.597,0.341,0.690,48,0.007",
                    help="--triple: rF2 ViewParams: screen width, height (m), eye to screen (m), side angle (degrees), bezel (m); "
                         "default the test PC's (windows-findings run 11: 27.6 x 46.8 degrees a screen, sides turned 48)")
    ap.add_argument("--hide", default="", help="leave out objects whose name starts with any of these "
                    "comma-separated prefixes (e.g. FarHedges,TreesNear): to find which kind draws something")
    ap.add_argument("--horizon", default=None, help="--draw game: read the far objects from this scenery_horizon.obj "
                    "instead of the build's (a horizon.py change tried without copying the build)")
    ap.add_argument("--only", default="", help="--draw game: draw only objects whose name starts with one of these prefixes")
    ap.add_argument("--ground-to-clip", action="store_true", help="--draw game: draw ground without a LODOut to the far "
                    "clip plane, as these renders did up to 18 Dec 2026 (the game stops it 3,000 m from its centre)")
    ap.add_argument("--mist", action="store_true", help="--draw game: draw the mist shells too (EEVEE draws them as dark "
                    "smudges, not the game's haze; off by default)")
    ap.add_argument("--no-vcol", default="", help="draw these comma-separated IBL materials without their vertex colour "
                    "(as the game would if its IBL shader ignored VERTEXCOLOR; T-029, 17 Dec: the Mountain's moor patches are "
                    "missing in the 0.36.0 captures); 'all' = every IBL scenery material")
    ap.add_argument("--depth-grid", type=int, default=0, help="also write <out>.depth.json: the distance and object kind "
                    "at every N-th pixel (T-052: far land colour by distance); with --triple one per screen, stitched")
    ap.add_argument("--keep-tmp", action="store_true", help="keep the temp folder (cut.obj, spec.json) after Blender exits; "
                    "by default it is deleted (each is about 90-260 MB; 2,600 of them filled the disk on 14 Dec 2026)")
    a = ap.parse_args()
    build = Path(a.build)
    p, q = camera(build, a.station, a.ahead, a.side)
    if a.cam_at:
        cx, cy = (float(v) for v in a.cam_at.split(",")[:2])
        p = [cx, cy, p[2]]
    if a.look_at:
        lv = [float(v) for v in a.look_at.split(",")]
        # z: height of the aim point above the camera's ground (default the eye height, a level view)
        q = [lv[0], lv[1], p[2] + (lv[2] if len(lv) > 2 else a.height) - a.height * 1.6]
    tmp = Path(os.environ.get("TEMP", "/tmp")) / f"render_offline_{build.name}_{int(a.station)}_{Path(a.out).stem}"
    tmp.mkdir(parents=True, exist_ok=True)
    game = game_choice(build, p, a.detail, a.shadows, a.mist, a.ground_to_clip) if a.draw == "game" else None
    if a.draw == "game" and game is None:
        print("no .scn in the build: --draw reach", flush=True)
    if game and a.horizon:
        game = (game[0], game[1], game[2], [Path(a.horizon) if f.name == "scenery_horizon.obj" else f for f in game[3]], game[4])
    if game and (a.hide or a.only):
        hide = tuple(x for x in a.hide.split(",") if x)
        only = tuple(x for x in a.only.split(",") if x)
        keep = {n for n in game[0] if not (hide and n.startswith(hide)) and (not only or n.startswith(only))}
        print(f"--hide/--only: {len(game[0]) - len(keep)} objects left out", flush=True)
        game = (keep, game[1] & keep, game[2], game[3], game[4])
    if game:
        print(f"--draw game: {len(game[0])} objects drawn, {len(game[1])} cast, {len(game[2])} shadow hulls; furthest by kind: "
              + ", ".join(f"{k} {n} to {f:.0f} m" for k, (n, f) in sorted(game[4].items())), flush=True)
    mats = cut(build, p, a.reach, tmp / "cut.obj", [x for x in a.parts.split(",") if x], a.faceted, a.lod, game=game,
               cam_h=a.height, hide=tuple(x for x in a.hide.split(",") if x) if not game else ())
    tdirs = texture_dirs(build, [x for x in a.textures.split(",") if x] if a.textures else ())
    mdirs = material_dirs(build, tdirs)
    man = {}
    for d in reversed(tdirs):             # the build's own entries win over the fallback's
        if (d / "materials.json").exists():
            man.update(json.load(open(d / "materials.json", encoding="utf-8"))["materials"])
    print("textures from " + ", ".join(str(d) for d in tdirs) + "; material JSONs from "
          + (", ".join(str(d) for d in mdirs) or "nowhere"), flush=True)
    mats_spec = {m: pbr_scenery(build, m, pbr_road(build, m, man.get(m), mdirs, tdirs), mdirs) for m in mats}
    nv = {x for x in a.no_vcol.split(",") if x}
    for m_, e_ in mats_spec.items():
        if nv and e_ and e_.get("pbr_std") and ("all" in nv or m_ in nv):
            e_["pbr_std"] = {**e_["pbr_std"], "vcol": False}
    june = a.sky == "june"
    spec = {"textures": str((build / "textures").resolve()), "materials": mats_spec,
            "tex_fallback": [str(d.resolve()) for d in tdirs if d.resolve() != (build / "textures").resolve()],
            "tex_overlay": str(Path(a.tex_overlay).resolve()) if a.tex_overlay else None,
            "cam": [0.0, 0.0, a.height], "look": [q[0] - p[0], q[1] - p[1], q[2] - p[2] + a.height * 0.6],
            "obj": str((tmp / "cut.obj").resolve()), "out": str(Path(a.out).resolve()),
            "grain_linear": bool(a.grain_linear), "normals": bool(a.normals), "cull_cards": bool(a.cull_cards),
            "res": [int(x) for x in (a.res or ("2560x1440" if a.triple else "2400x1000")).split("x")],
            "alpha": a.alpha, "sky": a.sky, "sun_az": a.sun_az if a.sun_az is not None else (200.0 if june else 215.0),
            "view": a.view or ("Standard" if june else "AgX"), "exposure": None if june else a.exposure}
    if a.lens:
        spec["lens"] = a.lens
    if june:
        spec["grade"] = {"exposure": 1.0 if a.exposure is None else a.exposure, "saturation": a.saturation,
                         "wb": [float(x) for x in a.wb.split(",")]}
    if game:
        # the build's own far clip plane (track.yaml far_view; 13 km before 0.38), plus the half kilometre the game's
        # LODOut adds as the radius
        spec.update({"cast": sorted(game[1]), "shadow_only": sorted(game[2]), "clip_end": read_scn(build)[2] + 500.0,
                     "clip_start": 0.3})
    if a.depth_grid:
        spec["depth_grid"] = a.depth_grid
    if a.triple:
        spec["screens"] = triple_screens(*[float(x) for x in a.view_params.split(",")])
    (tmp / "spec.json").write_text(json.dumps(spec))
    r = subprocess.run([str(BLENDER), "--background", "--factory-startup", "--python",
                        str(ROOT / "tools/render_offline_blender.py"), "--", str(tmp / "spec.json")])
    if not a.keep_tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode == 0 and a.triple:
        out = Path(a.out)
        stitch([out.with_name(f"{out.stem}_{k}{out.suffix}") for k in "LCR"], out)
        for k in "LCR":
            out.with_name(f"{out.stem}_{k}{out.suffix}").unlink()
        if a.depth_grid:
            stitch_depth([out.with_name(f"{out.stem}_{k}.depth.json") for k in "LCR"], out.with_name(f"{out.stem}.depth.json"))
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
