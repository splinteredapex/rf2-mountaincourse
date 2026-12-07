"""OBJ sectors to rFactor 2 GMT meshes, run inside Blender 3.6 with the Studio-397 add-on.

    blender --background --factory-startup --python windows/export_gmt.py -- \
        build/lap out/SnaefellMountain/Assets [--only track_s01]

Writes one GMT per OBJ object (named as in the .scn) to <assets>/GMTs and one flat
16x16 TGA per material, coloured from the .mtl Kd, to <assets>/MAPs.

Each object gets the add-on's own template: an empty carrying File_Name and the GMT flags, a
child mesh carrying the mesh flags, and a copy of the template material (shader L2DIFFUSET0,
one texture slot) per material name. Vertices stay in lap coordinates; the empty sits at the
origin, matching the .scn, which gives no positions.
"""
import os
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
    if "--only" in a:
        i = a.index("--only")
        only = a[i + 1].split(",")
        a = a[:i] + a[i + 2:]
    return os.path.abspath(a[0]), os.path.abspath(a[1]), only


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
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return eprops, mprops, mat


def material_for(name, tmpl, kd, maps, cache):
    if name in cache:
        return cache[name]
    tex = f"{name}.tga"
    path = os.path.join(maps, tex)
    if not os.path.exists(path):
        write_tga(path, kd.get(name, (0.5, 0.5, 0.5)))
    mat = tmpl.copy()
    mat.name = name
    img = bpy.data.images.load(path, check_existing=True)
    img.name = tex
    mat.node_tree.nodes["sTex0"].image = img
    cache[name] = mat
    return mat


def lod_out(scn):
    """Instance name -> LODOut from the draft .scn, where it sets one."""
    out, name = {}, None
    if not scn or not os.path.exists(scn):
        return out
    for line in open(scn, encoding="utf-8"):
        s = line.strip()
        if s.startswith("Instance="):
            name = s[9:]
        elif name and "LODOut=(" in s:
            out[name] = float(s.split("LODOut=(")[1].split(")")[0])
    return out


def export_file(obj_path, gmts, tmpl, kd, maps, cache, lods):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    # Default axes: OBJ y-up becomes Blender z-up; the exporter writes Blender (x, y, z) as game
    # (x, z, y), so game x east, y up, z north.
    bpy.ops.wm.obj_import(filepath=obj_path, use_split_objects=True, use_split_groups=False)
    eprops, mprops, tmat = tmpl
    # Move the importer's plain materials out of the way, so the rF2 template copies made by
    # material_for() get the exact names (otherwise Blender renames one of a clashing pair).
    ours = set(cache.values()) | {tmat}
    for m in list(bpy.data.materials):
        if m not in ours and not m.name.startswith("_obj_"):
            m.name = "_obj_" + m.name
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    over = []
    for ob in meshes:
        name = ob.name
        me = ob.data
        # The importer keeps OBJ coordinates in the mesh and does y-up to z-up as a 90 degree
        # object rotation. The exporter ignores object transforms, so bake it into the mesh.
        me.transform(ob.matrix_world)
        ob.matrix_world = Matrix.Identity(4)
        # Triangulate: the GMT stores triangles.
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        if len(me.polygons) > MAX_TRIS:
            over.append((name, len(me.polygons)))
        mats = [material_for(m.name.removeprefix("_obj_").split(".")[0] if m else "default",
                             tmat, kd, maps, cache)
                for m in me.materials] or [material_for("default", tmat, kd, maps, cache)]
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
        for uv in ("UV_B", "UV_C", "UV_D"):
            if uv not in me.uv_layers:
                me.uv_layers.new(name=uv, do_init=True)
        white = [1.0] * (4 * len(me.loops))
        for col in ("Diffuse Color", "Diffuse Alpha", "Specular Color", "Specular Alpha"):
            a = me.color_attributes.get(col) or me.color_attributes.new(col, "BYTE_COLOR", "CORNER")
            a.data.foreach_set("color", white)
        for k, v in mprops.items():
            me[k] = v
        me["Normals"] = 0
        ob.name = name + "_m"
        e = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(e)
        for k, v in eprops.items():
            e[k] = v
        e["File_Name"] = name
        e["LOD_In"] = 0.0
        e["LOD_Out"] = lods.get(name, 3000.0)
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
            bpy.data.objects.remove(ob, do_unlink=True)
    for o in bpy.data.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = next(o for o in bpy.data.objects if o.type == "EMPTY")
    r = bpy.ops.export_scene.export_gmt_override(directory=gmts, filename="x.gmt",
                                                  filepath=os.path.join(gmts, "x.gmt"))
    return len(meshes), over, r


def main():
    build, assets, only = args()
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
        scn = scn or next((os.path.join(root, f) for f in files if f.endswith(".scn")), None)
    lods = lod_out(scn)
    cache = {}
    files = sorted(f for f in os.listdir(build) if f.endswith(".obj")
                   and (f.startswith("track_") or f.startswith("scenery_")))
    if only:
        files = [f for f in files if f[:-4] in only]
    total, all_over = 0, []
    for f in files:
        t = time.time()
        n, over, r = export_file(os.path.join(build, f), gmts, tmpl, kd, maps, cache, lods)
        total += n
        all_over += over
        print(f"GMT {f}: {n} meshes {r} in {time.time() - t:.0f} s", flush=True)
    print(f"GMT done: {total} meshes, {len(cache)} materials, "
          f"{len(os.listdir(gmts))} files in {gmts}")
    for name, n in all_over:
        print(f"GMT OVER LIMIT {name}: {n} triangles")
    sys.exit(1 if all_over else 0)


main()
