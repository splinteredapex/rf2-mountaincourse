"""OBJ sectors to rFactor 2 GMT meshes, run inside Blender 3.6 with the Studio-397 add-on.

    blender --background --factory-startup --python windows/export_gmt.py -- \
        build/lap out/SnaefellMountain/Assets [--only track_s01] [--packed-quads]

--packed-quads (config/track.yaml performance.export.packed_quads): meshes the .scn does not collide
with keep their quads and go to the add-on with export_packed_quads, 4 points a quad instead of 6
(tested 11 Dec: 800 triangles 275,088 B -> 198,288 B). Anything with CollTarget=True (road, verges,
side roads, pit lane, solids) is still triangulated here, so the driving surface is unchanged.

Writes one GMT per OBJ object (named as in the .scn) to <assets>/GMTs. Textures: when
<build>/textures/materials.json exists (pipeline/textures.py), each material gets the shader it
names there and its DDS maps are copied to <assets>/MAPs:
  two_stage  L2BUMPSPECMAPT0XT1  sBase (UV_A) x sBase1 (UV_B), sSpec (UV_C), sBump (UV_D)
  bump       L2BUMPSPECMAPT0     sBase, sSpec, sBump
  plain/atlas L2DIFFUSET0        sTex0 (flat 16x16 TGA from the .mtl Kd, or the scenery atlas TGA)
OBJ UVs are metres; each UV layer is the OBJ UV times that material's scale from materials.json.
A material whose shader cannot be built falls back to L2DIFFUSET0 with its colour map. Without
materials.json everything is plain, as before.

Each object gets the add-on's own template: an empty carrying File_Name and the GMT flags, a
child mesh carrying the mesh flags, and a copy of the template material (shader L2DIFFUSET0,
one texture slot) per material name. Vertices stay in lap coordinates; the empty sits at the
origin, matching the .scn, which gives no positions.
"""
import importlib
import json
import os
import shutil
import sys
import time

import addon_utils
import bpy
from mathutils import Matrix

ADDON = "io_rf2_gmt_release"
MAX_TRIS = 20000


def args():
    a = sys.argv[sys.argv.index("--") + 1:]
    only = None
    packed = "--packed-quads" in a
    a = [x for x in a if x != "--packed-quads"]
    if "--only" in a:
        i = a.index("--only")
        only = a[i + 1].split(",")
        a = a[:i] + a[i + 2:]
    return os.path.abspath(a[0]), os.path.abspath(a[1]), only, packed


def read_kd(build):
    """Material name -> (r, g, b) from every .mtl in the build folder."""
    kd, name = {}, None
    for f in sorted(os.listdir(build)):
        if not f.endswith(".mtl"):
            continue
        for line in open(os.path.join(build, f), encoding="utf-8"):
            p = line.split()
            if p[:1] == ["newmtl"]:
                name = p[1]
            elif p[:1] == ["Kd"] and name:
                v = [float(x) for x in p[1:4]]
                kd[name] = (v * 3)[:3] if len(v) == 1 else v
    return kd


def write_tga(path, rgb, size=16):
    """Uncompressed 24-bit TGA, one flat colour."""
    b, g, r = (max(0, min(255, round(c * 255))) for c in reversed(rgb))
    head = bytes([0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                  size & 255, size >> 8, size & 255, size >> 8, 24, 0])
    with open(path, "wb") as fh:
        fh.write(head + bytes([b, g, r]) * (size * size))


def template():
    """Build the add-on's template once and return (empty props, mesh props, material)."""
    bpy.ops.mesh.add_rf2_object()
    e = bpy.data.objects["rF2_Cube"]
    m = next(o for o in bpy.data.objects if o.parent is e and o.type == "MESH")
    # Plain copies: ID property arrays would dangle once the template is removed.
    def plain(v):
        return v.to_list() if hasattr(v, "to_list") else v.to_dict() if hasattr(v, "to_dict") else v
    eprops = {k: plain(e[k]) for k in e.keys()}
    mprops = {k: plain(m.data[k]) for k in m.data.keys()}
    mat = m.data.materials[0]
    mat.use_fake_user = True
    shaders = {}
    for shader, slots in SHADER_SLOTS.items():
        shaders[shader] = shader_template(m, mat, shader, slots)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return eprops, mprops, mat, shaders


# Every stage each rF2 shader declares (node names in the add-on's material). All must hold a file:
# an empty one makes the exporter write the slot's own name as the texture, and rF2 then refuses the
# whole scene. Names and slots as used by working conversions (ac2rf2 NOTES, format reference only).
SHADER_SLOTS = {"L2BUMPSPECMAPT0XT1": ("sBase", "sBase1", "sSpec", "sBump"),
                "L2BUMPSPECMAPT0": ("sBase", "sSpec", "sBump")}


def shader_template(mesh_ob, plain_mat, shader, slots):
    """A material carrying `shader`, built by the add-on's own node code, to copy per material."""
    try:
        nodes = importlib.import_module(ADDON + ".rF2_Nodes_Stuff")
        ob = mesh_ob.copy()
        ob.data = mesh_ob.data.copy()
        bpy.context.collection.objects.link(ob)
        mat = plain_mat.copy()
        ob.data.materials.clear()
        ob.data.materials.append(mat)
        mat, ob = nodes.CreateNodeTree(mat, ob, "BUMP", shader)
        bpy.data.objects.remove(ob, do_unlink=True)
        missing = [n for n in slots if mat.node_tree.nodes.get(n) is None]
        if missing:
            print(f"TEX {shader}: template lacks {missing}; plain shader instead")
            return None
        mat.use_fake_user = True
        print(f"TEX {shader}: template ready {list(slots)}")
        return mat
    except Exception as exc:   # add-on version without this helper: textures stay plain
        print(f"TEX {shader}: cannot build ({exc}); plain shader instead")
        return None


def linear_filter(node):
    """Shipped tracks have linear filtering on every texture; the add-on's template leaves it off."""
    for attr in ("LinearFilter",):
        try:
            setattr(node, attr, True)
            return
        except Exception:
            pass


def cut_out(mat, node, ref):
    """Alpha-tested leaves as Studio 397's trees carry them (measured by the ac2rf2 project): colour
    keying switched on (the bit that makes rF2 apply the threshold), threshold 191 set as an
    attribute (a custom key never reaches the GMT), no linear filter on the cut-out map, the 0x2000
    material flag, and opaque One/Zero blending (the default)."""
    for attr, val in (("ColorKey", True), ("Alpha_Reference", ref)):
        try:
            setattr(node, attr, val)
        except Exception:
            try:
                node[attr if attr != "ColorKey" else "Flag_0x00000080"] = val
            except Exception:
                print(f"TEX {mat.name}: cannot set {attr}")
    try:
        mat.CarBody = True
    except Exception:
        mat["Flag_0x00002000"] = 1


def blend(mat, node):
    """Alpha blending (SrcAlpha / InvSrcAlpha) for see-through sheets: hill fog (material kind "blend").
    NOT PROVEN: written in the cloud without the add-on to hand. It tries the likely property names and
    prints which one took; if none did, it lists the properties that look related, so the Windows run can
    put the right name here. Until it works, set mist.draw: false in config/track.yaml and run
    `python pipeline/rf2_files.py lap` to leave the fog out of the .scn."""
    done = []
    for target, label in ((mat, "material"), (node, "texture node")):
        for src, dst in (("SrcBlend", "DestBlend"), ("SourceBlend", "DestBlend"), ("Source_Blend", "Dest_Blend"),
                         ("SrcBlendMode", "DestBlendMode"), ("srcBlend", "destBlend")):
            for a_, b_ in (("SrcAlpha", "InvSrcAlpha"), ("SRCALPHA", "INVSRCALPHA"), (5, 6)):
                try:
                    if not hasattr(target, src):
                        break
                    setattr(target, src, a_)
                    setattr(target, dst, b_)
                    done.append(f"{label}.{src}/{dst} = {a_}/{b_}")
                    break
                except Exception:
                    continue
    for attr in ("Transparent", "AlphaBlend", "Blend"):
        try:
            if hasattr(mat, attr):
                setattr(mat, attr, True)
                done.append(f"material.{attr} = True")
        except Exception:
            pass
    try:
        mat.blend_method = "BLEND"          # Blender's own setting, in case the add-on reads it
    except Exception:
        pass
    if done:
        print(f"TEX {mat.name}: blend set by " + "; ".join(done))
    else:
        import re
        seen = sorted({n for t in (mat, node) for n in list(dir(t)) + list(t.keys()) if re.search("blend|alpha|transp|chroma", n, re.I)})
        print(f"TEX {mat.name}: BLEND NOT SET, the sheet will be opaque. Related properties: {seen}")


def animate(node, anim, name):
    """Texture animation on an image node (Studio-397 add-on): type Texture, sub-type Cycle, the frame count
    and frequency from materials.json `anim` (pipeline/flags.py). The frames are <base>00.dds .. <base>NN.dds
    beside the first. The add-on writes its "Animation" enum (Texture = 2) into the field the game reads as the number
    of frame images: windows/gmt_anim_fix.py (run by build_mod.py after this export) puts the real count there, as every
    stock animated texture has it (Joesville's flags: 61 frames, Cycle, 60.0). Up to 0.19.2 the flags told the game 2."""
    try:
        node.Animation = "2"
        node.Animation_Sub_Type = "1"
        node.Animation_Frame_Count = int(anim["frames"])
        # the add-on parses this as a comma list ("a-b" ranges step the wrong way in its GetFrameList), and an
        # empty string fails the whole export (v16k first try)
        # flags in four phases (flag_anim_p0..p3): the same frames, the cycle started `start` frames in
        n, s0 = int(anim["frames"]), int(anim.get("start", 0))
        node.Animation_Frame_Sequence = ",".join(str((s0 + k) % n) for k in range(n))
        node.Animation_Frequency = float(anim.get("fps", 12.0))
        print(f"ANIM {name}: {int(anim['frames'])} frames at {float(anim.get('fps', 12.0))}")
    except Exception as ex:                       # add-on without the properties: the flag stays still
        print(f"ANIM NOT SET {name}: {ex}")


def read_manifest(build, maps):
    """materials.json from pipeline/textures.py, with its DDS files copied into MAPs."""
    tex = os.path.join(build, "textures")
    path = os.path.join(tex, "materials.json")
    if not os.path.exists(path):
        print("TEX no textures/materials.json: flat colours only")
        return {}
    man = json.load(open(path, encoding="utf-8"))["materials"]
    n = 0
    for f in os.listdir(tex):
        if f.lower().endswith(".dds"):
            shutil.copy2(os.path.join(tex, f), os.path.join(maps, f))
            n += 1
    print(f"TEX {len(man)} materials, {n} DDS files copied to {maps}")
    return man


def material_for(name, tmpl, kd, maps, cache, man=None, shaders=None):
    if name in cache:
        return cache[name]
    e = (man or {}).get(name) or {}
    slots = e.get("slots") or {}
    shader = e.get("shader")
    stmpl = (shaders or {}).get(shader) if e.get("kind") in ("two_stage", "bump", "cutout", "blend") else None
    if stmpl is not None and all(slots.get(k) and os.path.exists(os.path.join(maps, slots[k]))
                                 for k in SHADER_SLOTS[shader]):
        mat = stmpl.copy()
        mat.name = name
        anim = dict(e.get("anim") or {})
        if anim and int(anim.get("start", 0)) and slots.get("sBase"):
            # v16p crashed the game: "Invalid filename for texture file flag_anim0000.DDS ... material flag_anim_p2"
            # (Chris, 11 Dec) - a rotated Animation_Frame_Sequence is not loadable. Each phase gets its own
            # frames instead, copied rotated under a letter (flag_animc00..11 for the third), played 0..n-1
            import re as _re
            n, s0 = int(anim["frames"]), int(anim["start"])
            base = _re.sub(r"\d+\.dds$", "", slots["sBase"], flags=_re.I)
            letter = "abcdefgh"[min(7, s0 * 4 // max(n, 1))]
            for j in range(n):
                src = os.path.join(maps, f"{base}{(s0 + j) % n:02d}.dds")
                if os.path.exists(src):
                    shutil.copy2(src, os.path.join(maps, f"{base}{letter}{j:02d}.dds"))
            slots = {**slots, "sBase": f"{base}{letter}00.dds"}
            anim["start"] = 0
            e = {**e, "anim": anim}
            print(f"ANIM {name}: phase {s0} as its own frames {base}{letter}00..{n - 1:02d}")
        if anim and slots.get("sBase"):
            # the game names each frame as the texture's own name plus two digits: flag_animc00 -> flag_animc0000 ..
            # flag_animc0011 (v16q, 11 Dec: "Invalid filename for texture file flag_animc0000.DDS"; loaded once these
            # were added by hand). Write them beside the frames.
            import re as _re
            stem = slots["sBase"][:-4]
            base = _re.sub(r"\d+$", "", stem)
            for j in range(int(anim["frames"])):
                src = os.path.join(maps, f"{base}{j:02d}.dds")
                if os.path.exists(src):
                    shutil.copy2(src, os.path.join(maps, f"{stem}{j:02d}.dds"))
            print(f"ANIM {name}: frames also as {stem}00..{int(anim['frames']) - 1:02d} (the game's naming)")
        for slot in SHADER_SLOTS[shader]:
            img = bpy.data.images.load(os.path.join(maps, slots[slot]), check_existing=True)
            node = mat.node_tree.nodes[slot]
            node.image = img
            if e.get("kind") == "cutout" and slot == "sBase":
                cut_out(mat, node, int(e.get("alpha_ref", 191)))
                if e.get("anim"):
                    animate(node, e["anim"], name)
            elif e.get("kind") == "blend" and slot == "sBase":
                linear_filter(node)
                blend(mat, node)
            else:
                linear_filter(node)
        lv = e.get("specular", [0.1, 0.1, 0.1])
        try:
            mat["Specular_Color"] = list(lv) + [1.0]
            mat["Specular_Power"] = int(e.get("specular_power", 10))
        except Exception:
            pass
        if e.get("emissive"):   # settings.white_paint.fill (config/materials.yaml): a lift for shaded white walls
            try:
                mat["Emit_Color"] = list(e["emissive"])[:3] + [1.0]
            except Exception:
                pass
        cache[name] = mat
        return mat
    # plain: the scenery atlas TGA or a flat colour; or a textured material whose shader failed
    tex = f"{name}.tga"
    path = os.path.join(maps, tex)
    fallback = slots.get("sBase")
    if fallback and os.path.exists(os.path.join(maps, fallback)) and not os.path.exists(path):
        path, tex = os.path.join(maps, fallback), fallback
    elif not os.path.exists(path):
        write_tga(path, kd.get(name, (0.5, 0.5, 0.5)))
    mat = tmpl.copy()
    mat.name = name
    img = bpy.data.images.load(path, check_existing=True)
    img.name = tex
    node = mat.node_tree.nodes["sTex0"]
    node.image = img
    linear_filter(node)
    cache[name] = mat
    return mat


def vertex_colours(me):
    """Per-corner RGBA list from the colour the OBJ carried ("v x y z r g b", pipeline/vcol.py), or
    None. Blender 3.5+ imports it as a colour attribute (usually "Color", per point)."""
    import numpy as np
    src = next((a for a in me.color_attributes
                if a.name not in ("Diffuse Color", "Diffuse Alpha", "Specular Color", "Specular Alpha")), None)
    if src is None:
        return None
    vals = np.empty(len(src.data) * 4, dtype=np.float32)
    src.data.foreach_get("color", vals)
    vals = vals.reshape(-1, 4)
    if src.domain == "POINT":
        vi = np.empty(len(me.loops), dtype=np.int64)
        me.loops.foreach_get("vertex_index", vi)
        vals = vals[vi]
    if src.data_type == "FLOAT_COLOR":   # stored linear; the GMT byte colour is what the file said
        vals[:, :3] = np.where(vals[:, :3] <= 0.0031308, vals[:, :3] * 12.92,
                               1.055 * np.power(np.clip(vals[:, :3], 0, 1), 1 / 2.4) - 0.055)
    vals[:, 3] = 1.0
    if len(vals) != len(me.loops):
        return None
    return vals.ravel().tolist()


NORMAL_ATTR = "smc_n"


def objects_with_vn(obj_path):
    """Names of the OBJ's objects whose faces name a normal (v/vt/vn). Blender's importer marks every mesh of a
    file as having custom normals as soon as one object has them, so the mesh cannot tell us."""
    out, name, seen = set(), None, False
    with open(obj_path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("o "):
                name, seen = line.split()[1], False
            elif not seen and line.startswith("f "):
                seen = True
                t = line.split()[1].split("/")
                if len(t) > 2 and t[2]:
                    out.add(name)
    return out


def plain_normals(me):
    """A mesh the OBJ gave no normals: back to what its smoothing flag alone gives (s 1: averaged at each vertex of
    the object; s off: the face's own), exactly as before 12 Dec. The road surface is one of these."""
    if me.has_custom_normals:
        me.normals_split_custom_set([(0.0, 0.0, 0.0)] * len(me.loops))
    me.use_auto_smooth = False


def keep_normals(me):
    """The mesh's shading normals as it was imported, one per face corner, into a corner attribute that survives
    triangulation and the per-material split. Where the OBJ carries normals (vn: pipeline/normals.py gives curved
    surfaces smooth ones and leaves walls, buildings and kerbs faceted) these are the OBJ's; without vn they are
    what the OBJ's smoothing flag gives (s 1: averaged at each vertex of the object; s off: the face's own)."""
    import numpy as np
    me.calc_normals_split()
    n = np.empty(len(me.loops) * 3, dtype=np.float32)
    me.loops.foreach_get("normal", n)
    a = me.attributes.get(NORMAL_ATTR) or me.attributes.new(NORMAL_ATTR, "FLOAT_VECTOR", "CORNER")
    a.data.foreach_set("vector", n)
    return bool(me.has_custom_normals)


def apply_normals(me):
    """Give the finished mesh the kept normals as custom split normals and compute the loop normals the add-on
    writes. Until 12 Dec nothing computed them: the add-on reads MeshLoop.normal (mesh "Normals" = 0), which Blender
    3.6 leaves at (0, 0, 0) until calc_normals_split() is called, so every GMT up to v16r carried zero normals
    (measured: tools/gmt_normals.py) and the game had nothing to shade a curved surface with."""
    import numpy as np
    a = me.attributes.get(NORMAL_ATTR)
    if a is None or len(a.data) != len(me.loops):
        me.calc_normals_split()
        return
    n = np.empty(len(me.loops) * 3, dtype=np.float32)
    a.data.foreach_get("vector", n)
    n = n.reshape(-1, 3).astype(np.float64)
    ln = np.linalg.norm(n, axis=1)
    n[ln < 1e-6] = (0.0, 0.0, 1.0)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    for poly in me.polygons:                 # custom normals are only used on smooth faces
        poly.use_smooth = True
    me.use_auto_smooth = True
    me.normals_split_custom_set(n.tolist())
    me.calc_normals_split()


def set_uv_layers(me, scales):
    """UV_A..UV_D = the OBJ's UV (metres) times each layer's scale (materials.json)."""
    import numpy as np
    src = me.uv_layers[0]
    n = len(src.data)
    base = np.empty(n * 2, dtype=np.float32)
    src.data.foreach_get("uv", base)
    base = base.reshape(-1, 2).astype(np.float64)
    for uv in ("UV_A", "UV_B", "UV_C", "UV_D"):
        if uv not in me.uv_layers:
            me.uv_layers.new(name=uv, do_init=True)
    for uv in ("UV_A", "UV_B", "UV_C", "UV_D"):
        su, sv = (scales or {}).get(uv, (1.0, 1.0))
        me.uv_layers[uv].data.foreach_set("uv", (base * [su, sv]).astype(np.float32).ravel())


def collide_meshes(scn):
    """GMT names (no extension) that some .scn instance collides with (CollTarget=True)."""
    out = set()
    if not scn or not os.path.exists(scn):
        return out
    for line in open(scn, encoding="utf-8"):
        if "CollTarget=True" in line and "MeshFile=" in line:
            out.add(line.split("MeshFile=")[1].split()[0].rsplit(".", 1)[0])
    return out


def lod_ranges(scn):
    """GMT name (no extension) -> (LODIn, LODOut), read from every MeshFile line of the .scn that sets them.
    Item 2b: a two-level instance (ObjectLodding=True) has two MeshFile lines, LOD0 then LOD1, and the game refuses the
    track unless LOD0's LOD Out equals LOD1's LOD In, in the GMT as in the .scn. Up to v16u this mapped each instance's
    name to its first LODOut, so a LOD1 GMT (named <instance>_LOD1) matched nothing and got 0-3000 (the load error)."""
    out = {}
    if not scn or not os.path.exists(scn):
        return out
    for line in open(scn, encoding="utf-8"):
        s = line.strip()
        if s.startswith("MeshFile=") and "LODOut=(" in s:
            g = s.split("MeshFile=")[1].split()[0].rsplit(".", 1)[0]
            a = float(s.split("LODIn=(")[1].split(")")[0]) if "LODIn=(" in s else 0.0
            out[g] = (a, float(s.split("LODOut=(")[1].split(")")[0]))
    return out


def check_lod_pairs(scn, ranges):
    """Every ObjectLodding instance: two MeshFile lines whose GMTs got LOD0 Out == LOD1 In. Returns problems."""
    bad, name, mfs, lodding = [], None, [], False
    if not scn or not os.path.exists(scn):
        return bad

    def close():
        if name and lodding:
            if len(mfs) != 2:
                bad.append(f"{name}: {len(mfs)} levels")
            elif mfs[0] not in ranges or mfs[1] not in ranges:
                bad.append(f"{name}: a level has no LOD range")
            elif ranges[mfs[0]][1] != ranges[mfs[1]][0]:
                bad.append(f"{name}: LOD0 out {ranges[mfs[0]][1]} != LOD1 in {ranges[mfs[1]][0]}")
    for line in open(scn, encoding="utf-8"):
        s = line.strip()
        if s.startswith("Instance="):
            close()
            name, mfs, lodding = s[9:], [], False
        elif s.startswith("ObjectLodding=True"):
            lodding = True
        elif s.startswith("MeshFile="):
            mfs.append(s.split("MeshFile=")[1].split()[0].rsplit(".", 1)[0])
    close()
    return bad


def export_file(obj_path, gmts, tmpl, kd, maps, cache, lods, man=None, quads=None):
    """quads: names of meshes to export with packed quads (None: every mesh triangulated)."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    # Default axes: OBJ y-up becomes Blender z-up; the exporter writes Blender (x, y, z) as game
    # (x, z, y), so game x east, y up, z north.
    bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=True, use_split_groups=False)
    eprops, mprops, tmat, shaders = tmpl
    # Move the importer's plain materials out of the way, so the rF2 template copies made by
    # material_for() get the exact names (otherwise Blender renames one of a clashing pair).
    ours = set(cache.values()) | {tmat} | {m for m in shaders.values() if m}
    for m in list(bpy.data.materials):
        if m not in ours and not m.name.startswith("_obj_"):
            m.name = "_obj_" + m.name
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    over = []
    custom_n = 0
    with_vn = objects_with_vn(obj_path)
    for ob in meshes:
        name = ob.name
        me = ob.data
        # The importer keeps OBJ coordinates in the mesh and does y-up to z-up as a 90 degree
        # object rotation. The exporter ignores object transforms, so bake it into the mesh.
        me.transform(ob.matrix_world)
        ob.matrix_world = Matrix.Identity(4)
        own_n = name in with_vn
        if own_n:
            custom_n += keep_normals(me)
        else:
            plain_normals(me)
        # Triangulate: the GMT stores triangles.
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        if quads is not None and name in quads:
            # Packed quads: only faces the add-on cannot store as one quad (n-gons; concave or
            # folded quads, whose split the game might choose differently) become triangles.
            bm.normal_update()
            odd = [f for f in bm.faces if len(f.verts) > 4 or (len(f.verts) == 4 and not quad_ok(f))]
            if odd:
                bmesh.ops.triangulate(bm, faces=odd)
        else:
            bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        ntri = sum(len(p.vertices) - 2 for p in me.polygons)
        if ntri > MAX_TRIS:
            over.append((name, ntri))
        mnames = [m.name.removeprefix("_obj_").split(".")[0] if m else "default" for m in me.materials] or ["default"]
        mats = [material_for(n_, tmat, kd, maps, cache, man, shaders) for n_ in mnames]
        # Replace slot by slot: materials.clear() would reset every face to material 0, so a
        # mesh with several materials (the start light's lamps) would lose all but the first.
        if not me.materials:
            me.materials.append(mats[0])
        for i, m in enumerate(mats):
            me.materials[i] = m
        # The exporter reads the template's layers by name: four corner colours and UV_A..UV_D.
        if not me.uv_layers:
            me.uv_layers.new(name="UV_A")
        me.uv_layers[0].name = "UV_A"
        set_uv_layers(me, ((man or {}).get(mnames[0]) or {}).get("uv"))
        white = [1.0] * (4 * len(me.loops))
        diffuse = vertex_colours(me) or white
        for col in ("Diffuse Color", "Diffuse Alpha", "Specular Color", "Specular Alpha"):
            a = me.color_attributes.get(col) or me.color_attributes.new(col, "BYTE_COLOR", "CORNER")
            a.data.foreach_set("color", diffuse if col == "Diffuse Color" else white)
        for k, v in mprops.items():
            me[k] = v
        me["Normals"] = 0
        ob.name = name + "_m"
        e = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(e)
        for k, v in eprops.items():
            e[k] = v
        e["File_Name"] = name
        e["LOD_In"], e["LOD_Out"] = lods.get(name, (0.0, 3000.0))   # this GMT's own MeshFile line (lod_ranges)
        ob.parent = e
        # The exporter writes only a mesh's first material, so a mesh with several (the start
        # light: gantry plus one RDLTx lamp each) becomes one child mesh per material under the
        # same empty, which still exports as one GMT.
        if len(me.materials) > 1:
            for i, m in enumerate(me.materials):
                part = ob.copy()
                part.data = me.copy()
                part.name = f"{name}_m{i}"
                bpy.context.collection.objects.link(part)
                bm = bmesh.new()
                bm.from_mesh(part.data)
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context="FACES")
                for f in bm.faces:
                    f.material_index = 0
                bm.to_mesh(part.data)
                bm.free()
                part.data.materials.clear()
                part.data.materials.append(m)
                part.parent = e
                apply_normals(part.data) if own_n else part.data.calc_normals_split()
            bpy.data.objects.remove(ob, do_unlink=True)
        else:
            apply_normals(me) if own_n else me.calc_normals_split()
    # One add-on call per packing mode: export_packed_quads is a setting of the call, and the add-on
    # writes the selected empties (with their child meshes).
    r = []
    empties = [o for o in bpy.data.objects if o.type == "EMPTY"]
    for packed in (False, True):
        group = [e for e in empties if (quads is not None and e.name in quads) == packed]
        if not group:
            continue
        for o in bpy.data.objects:
            o.select_set(o in group or o.parent in group)
        bpy.context.view_layer.objects.active = group[0]
        r.append(bpy.ops.export_scene.export_gmt_override(directory=gmts, filename="x.gmt",
                                                          filepath=os.path.join(gmts, "x.gmt"),
                                                          export_packed_quads=packed))
    print(f"GMT normals: {custom_n} of {len(meshes)} meshes carry the OBJ's own (vn)")
    return len(meshes), over, r


def quad_ok(f):
    """A quad the game can draw as one: convex, and its two halves on either diagonal within 2
    degrees of each other (so the split it picks does not show)."""
    v = [x.co for x in f.verts]
    n = f.normal
    for i in range(4):
        a, b, c = v[i - 1], v[i], v[(i + 1) % 4]
        if (b - a).cross(c - b).dot(n) <= 0:
            return False
    for i in (0, 1):
        n1 = (v[i + 1] - v[i]).cross(v[(i + 2) % 4] - v[i])
        n2 = (v[(i + 2) % 4] - v[i]).cross(v[(i + 3) % 4] - v[i])
        if n1.length < 1e-12 or n2.length < 1e-12 or n1.angle(n2) > 0.035:
            return False
    return True


class _NotIn:
    """`name in quads` for every mesh not in the collision set."""
    def __init__(self, s):
        self.s = s

    def __contains__(self, name):
        return name not in self.s


def main():
    build, assets, only, packed = args()
    gmts, maps = os.path.join(assets, "GMTs"), os.path.join(assets, "MAPs")
    os.makedirs(gmts, exist_ok=True)
    os.makedirs(maps, exist_ok=True)
    # Texture atlases written by the build (build/<section>/textures/*.tga) replace the flat colour
    # TGA that material_for() would otherwise make for those materials.
    tex = os.path.join(build, "textures")
    if os.path.isdir(tex):
        import shutil
        for f in os.listdir(tex):
            if f.endswith(".tga"):
                shutil.copyfile(os.path.join(tex, f), os.path.join(maps, f))
    addon_utils.enable(ADDON, default_set=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable(ADDON)
    tmpl = template()
    kd = read_kd(build)
    scn = None
    for root, _, files in os.walk(build):
        if "variants" in os.path.relpath(root, build).split(os.sep):
            continue                                  # rf2/variants/*.scn (fog A/B tests) are not the layout's scene
        scn = scn or next((os.path.join(root, f) for f in files if f.endswith(".scn")), None)
    lods = lod_ranges(scn)
    bad_lod = check_lod_pairs(scn, lods)
    if bad_lod:
        print(f"GMT LOD RANGES WRONG ({len(bad_lod)}): the track would not load. First: {bad_lod[:5]}")
        sys.exit(1)
    lod1_files = [f for f in os.listdir(build) if f.startswith("lod1") and f.endswith(".obj")]
    print(f"GMT LOD ranges from {scn}: {len(lods)} meshes; {sum(1 for g in lods if g.endswith('_LOD1'))} LOD1 levels "
          f"({len(lod1_files)} lod1 OBJ files)", flush=True)
    coll = collide_meshes(scn)
    if packed:
        print(f"GMT packed quads on: {len(coll)} collision meshes stay triangles")
    man = read_manifest(build, maps)
    cache = {}
    files = sorted(f for f in os.listdir(build) if f.endswith(".obj")
                   and (f.startswith("track_") or f.startswith("scenery_") or f.startswith("lod1")))
    if only:
        files = [f for f in files if f[:-4] in only]
    total, all_over = 0, []
    for f in files:
        t = time.time()
        quads = _NotIn(coll) if packed else None
        n, over, r = export_file(os.path.join(build, f), gmts, tmpl, kd, maps, cache, lods, man, quads)
        total += n
        all_over += over
        print(f"GMT {f}: {n} meshes {r} in {time.time() - t:.0f} s", flush=True)
    print(f"GMT done: {total} meshes, {len(cache)} materials, "
          f"{len(os.listdir(gmts))} files in {gmts}")
    for name, n in all_over:
        print(f"GMT OVER LIMIT {name}: {n} triangles")
    sys.exit(1 if all_over else 0)


main()
