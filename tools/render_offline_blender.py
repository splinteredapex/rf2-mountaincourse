"""Blender half of tools/render_offline.py: import the cut OBJ, build the materials, render. Run by that script."""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

spec = json.load(open(sys.argv[sys.argv.index("--") + 1]))
tex = spec["textures"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=spec["obj"], forward_axis="Y", up_axis="Z", import_vertex_groups=False)

if spec.get("smooth"):          # tools/far_view.py: the island's 150 m cells are smooth-shaded in the game, not faceted
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))

images = {}


def image(name):
    if not name:
        return None
    p = os.path.join(tex, name)
    if spec.get("tex_overlay") and os.path.exists(os.path.join(spec["tex_overlay"], name)):
        p = os.path.join(spec["tex_overlay"], name)       # --tex-overlay: regenerated maps first
    if not os.path.exists(p):
        # --textures: fallback folders (a lap's textures for a section build that has not built its own)
        p = next((os.path.join(d, name) for d in spec.get("tex_fallback") or () if os.path.exists(os.path.join(d, name))), p)
    if not os.path.exists(p):
        return None
    if p not in images:
        images[p] = bpy.data.images.load(p, check_existing=True)
    return images[p]


def cut_alpha(nt, a, e):
    """The alpha the BSDF gets for a cut-out: spec alpha "clip" (the --alpha default, 13 Dec) = the game's alpha test,
    opaque where the map's alpha >= alpha_ref / 255 (191, as Studio 397's cut-outs), else nothing; "dither" or unset =
    the map's alpha as it is (soft, blended edges: the renders before 13 Dec)."""
    if spec.get("alpha") != "clip":
        return a
    g = nt.nodes.new("ShaderNodeMath")
    g.operation = "GREATER_THAN"
    g.inputs[1].default_value = (float((e or {}).get("alpha_ref", 191)) - 0.5) / 255.0
    nt.links.new(a, g.inputs[0])
    return g.outputs[0]


def build(mat, e):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Color"
    uvn = nt.nodes.new("ShaderNodeUVMap")
    colour = vc.outputs["Color"]
    if not e:
        nt.links.new(colour, bsdf.inputs["Base Color"])
        return
    slots, uv = e.get("slots") or {}, e.get("uv") or {}
    if e.get("kind") == "atlas" and not slots.get("sBase"):
        # flat-colour atlases (bld_wall, bld_roof: trims, glass, steel, seats) have no DDS in materials.json; the
        # build writes them as <material>.png. Without this every atlas face rendered white (v16q stills)
        slots = {**slots, "sBase": mat.name.split(".")[0] + ".png"}

    def sampled(slot, key):
        img = image(slots.get(slot))
        if img is None:
            return None, None
        mp = nt.nodes.new("ShaderNodeMapping")
        sx, sy = (uv.get(key) or [1.0, 1.0])[:2]
        mp.inputs["Scale"].default_value = (sx, sy, 1.0)
        nt.links.new(uvn.outputs[0], mp.inputs[0])
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        nt.links.new(mp.outputs[0], t.inputs[0])
        return t.outputs["Color"], t.outputs["Alpha"]

    pr = e.get("pbr_road")
    if pr:
        # the road as the game's L2IBLROAD draws it: PBR albedo on UV_B (sRGB colour, roughness in alpha) x the
        # material's AlbedoTint, then the 512 m macro on UV_A through Overlay (mid-grey = no change). No x2: the
        # PBR albedo is the surface colour itself (road-surface-v16s section 1: the legacy maps drew it ~4.5x too bright)
        slots = {"sBase": pr["albedo"], "sOv": pr.get("overlay")}
        alb, rough = sampled("sBase", "UV_B")
        if alb is None:
            pr = None
    if pr:
        alb.node.image.alpha_mode = "CHANNEL_PACKED"
        col = alb
        tint = pr.get("tint") or [1, 1, 1]
        if any(abs(t - 1) > 1e-6 for t in tint):
            mt = nt.nodes.new("ShaderNodeMixRGB")
            mt.blend_type = "MULTIPLY"
            mt.inputs[0].default_value = 1.0
            mt.inputs[2].default_value = (*tint, 1.0)
            nt.links.new(col, mt.inputs[1])
            col = mt.outputs[0]
        ov, _ = sampled("sOv", "UV_A")
        if ov is not None:
            ov.node.image.colorspace_settings.name = "Non-Color"
            ov.node.image.alpha_mode = "CHANNEL_PACKED"
            mo = nt.nodes.new("ShaderNodeMixRGB")
            mo.blend_type = "OVERLAY"
            mo.inputs[0].default_value = 1.0
            nt.links.new(col, mo.inputs[1])
            nt.links.new(ov, mo.inputs[2])
            col = mo.outputs[0]
        mv = nt.nodes.new("ShaderNodeMixRGB")
        mv.blend_type = "MULTIPLY"
        mv.inputs[0].default_value = 1.0
        nt.links.new(col, mv.inputs[1])
        nt.links.new(colour, mv.inputs[2])
        nt.links.new(mv.outputs[0], bsdf.inputs["Base Color"])
        nt.links.new(rough, bsdf.inputs["Roughness"])
        bsdf.inputs["Specular IOR Level"].default_value = 0.5
        mat.use_backface_culling = False
        return

    ps = e.get("pbr_std")
    if ps:
        # scenery as L2IBLSTANDARD(BLEND) draws it: albedo (sRGB) x AlbedoTint, the BLEND overlay through Overlay,
        # x vertex colour only if VERTEXCOLOR is on; metal and roughness from the metal/rough map (R, G). No x2.
        slots = {"pAlb": ps["albedo"][0], "pOv": (ps.get("overlay") or [None])[0], "pMr": (ps.get("mr") or [None])[0]}
        alb, a_ = sampled("pAlb", ps["albedo"][1])
        if alb is not None:
            alb.node.image.alpha_mode = "CHANNEL_PACKED" if ps.get("cutout") else "NONE"
            col = alb
            tint = ps.get("tint") or [1, 1, 1]
            if any(abs(t - 1) > 1e-6 for t in tint):
                mt = nt.nodes.new("ShaderNodeMixRGB")
                mt.blend_type = "MULTIPLY"
                mt.inputs[0].default_value = 1.0
                mt.inputs[2].default_value = (*tint, 1.0)
                nt.links.new(col, mt.inputs[1])
                col = mt.outputs[0]
            if ps.get("overlay"):
                ov, _ = sampled("pOv", ps["overlay"][1])
                if ov is not None:
                    ov.node.image.colorspace_settings.name = "Non-Color"
                    ov.node.image.alpha_mode = "CHANNEL_PACKED"
                    mo = nt.nodes.new("ShaderNodeMixRGB")
                    mo.blend_type = "OVERLAY"
                    mo.inputs[0].default_value = 1.0
                    nt.links.new(col, mo.inputs[1])
                    nt.links.new(ov, mo.inputs[2])
                    col = mo.outputs[0]
            if ps.get("vcol"):
                mv = nt.nodes.new("ShaderNodeMixRGB")
                mv.blend_type = "MULTIPLY"
                mv.inputs[0].default_value = 1.0
                nt.links.new(col, mv.inputs[1])
                nt.links.new(colour, mv.inputs[2])
                col = mv.outputs[0]
            nt.links.new(col, bsdf.inputs["Base Color"])
            if ps.get("mr"):
                mr, _ = sampled("pMr", ps["mr"][1])
                if mr is not None:
                    mr.node.image.colorspace_settings.name = "Non-Color"
                    mr.node.image.alpha_mode = "NONE"
                    sp = nt.nodes.new("ShaderNodeSeparateColor")
                    nt.links.new(mr, sp.inputs[0])
                    nt.links.new(sp.outputs[0], bsdf.inputs["Metallic"])
                    nt.links.new(sp.outputs[1], bsdf.inputs["Roughness"])
            bsdf.inputs["Specular IOR Level"].default_value = 0.5
            if ps.get("cutout") and a_ is not None:
                nt.links.new(cut_alpha(nt, a_, e), bsdf.inputs["Alpha"])
                mat.surface_render_method = "DITHERED"
                if hasattr(mat, "use_transparent_shadow"):
                    mat.use_transparent_shadow = True
            mat.use_backface_culling = False
            return

    base, alpha = sampled("sBase", "UV_A")

    col = colour
    if base is not None:
        m = nt.nodes.new("ShaderNodeMixRGB")
        m.blend_type = "MULTIPLY"
        m.inputs[0].default_value = 1.0
        nt.links.new(base, m.inputs[1])
        nt.links.new(colour, m.inputs[2])
        col = m.outputs[0]
    if e.get("kind") == "two_stage":
        det, _ = sampled("sBase1", "UV_B")
        if det is not None:
            # rF2's legacy two-stage multiplies the detail in gamma space (mid-grey x 2 = 1). Decoded as sRGB, a
            # mid-grey detail (v16r: 127) fell to 0.21 and every two-stage surface rendered at ~42 % (review-v16r 1:
            # Ballacraine grey, Glen Helen banks near-black). Read it as data, so 0.5 x 2 = 1 on the linear base.
            det.node.image.colorspace_settings.name = "Non-Color"
            m2 = nt.nodes.new("ShaderNodeMixRGB")
            m2.blend_type = "MULTIPLY"
            m2.inputs[0].default_value = 1.0
            nt.links.new(col, m2.inputs[1])
            nt.links.new(det, m2.inputs[2])
            k = nt.nodes.new("ShaderNodeMixRGB")          # rF2's two-stage doubles the product
            k.blend_type = "MULTIPLY"
            k.inputs[0].default_value = 1.0
            k.inputs[2].default_value = (2.0, 2.0, 2.0, 1.0)
            nt.links.new(m2.outputs[0], k.inputs[1])
            col = k.outputs[0]
    nt.links.new(col, bsdf.inputs["Base Color"])
    if e.get("emissive"):
        # legacy Emit_Color (config/materials.yaml settings.white_paint.fill), taken as a share of the light a level
        # surface gets in full sun (sun lamp 4 at 55 degrees: about 1.3 radiance per unit albedo), times the surface
        # colour. APPROXIMATE: how the game's legacy shader adds it is not measured.
        nt.links.new(col, bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = float(e["emissive"][0]) * float(spec.get("emissive_scale", 1.3))
    if spec.get("normals") and e.get("kind") in ("bump", "two_stage", "cutout") and slots.get("sBump") not in (None, "flat_nm.dds"):
        # --normals: the legacy bump map (DirectX: green points down the image) through Blender's OpenGL normal map node
        nm, _ = sampled("sBump", "UV_D")
        if nm is not None:
            nm.node.image.colorspace_settings.name = "Non-Color"
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(nm, sep.inputs[0])
            inv = nt.nodes.new("ShaderNodeMath")
            inv.operation = "SUBTRACT"
            inv.inputs[0].default_value = 1.0
            nt.links.new(sep.outputs[1], inv.inputs[1])
            com = nt.nodes.new("ShaderNodeCombineColor")
            nt.links.new(sep.outputs[0], com.inputs[0])
            nt.links.new(inv.outputs[0], com.inputs[1])
            nt.links.new(sep.outputs[2], com.inputs[2])
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.uv_map = ""
            nt.links.new(com.outputs[0], nmap.inputs["Color"])
            nt.links.new(nmap.outputs[0], bsdf.inputs["Normal"])
    cut_ = e.get("kind") in ("cutout", "blend")
    for n in nt.nodes:                            # rF2 base maps carry alpha 0 where they are not cut out
        if n.type == "TEX_IMAGE" and (not cut_ or n.image.name.startswith("d_")):
            n.image.alpha_mode = "NONE"
    if e.get("kind") in ("cutout", "blend") and alpha is not None:
        # cut-outs alpha-tested as the game does (blend, e.g. the mist shells, stays blended as in the game)
        nt.links.new(cut_alpha(nt, alpha, e) if e.get("kind") == "cutout" else alpha, bsdf.inputs["Alpha"])
        mat.surface_render_method = "DITHERED"
        # cut-out cards cast the shadow of their leaves, not of the whole quad (12 Dec: every shrub and leaf card
        # threw a solid rectangle on the bank beside it)
        if hasattr(mat, "use_transparent_shadow"):
            mat.use_transparent_shadow = True
    mat.use_backface_culling = False


for mat in bpy.data.materials:
    build(mat, spec["materials"].get(mat.name))
    if spec.get("cull_cards") and mat.name.split(".")[0].startswith("veg_"):
        # --cull-cards (T-074): the leaf cards are written double-sided (pipeline/trees._card: two faces, each with its own
        # normals), and the game culls back faces, so only the face turned to the eye is lit. Unculled, Blender draws both
        # coplanar faces and shades the far one with its normal flipped, which hides how the cards' normals light them.
        mat.use_backface_culling = True

# what casts (--draw game): only the objects whose .scn level casts at the Shadows setting within MaxShadowRange;
# shadow hulls (ShadowObject) cast and are not seen. Without these keys every object casts (the renders before 13 Dec).
if "cast" in spec:
    cast, hull = set(spec["cast"]), set(spec.get("shadow_only") or [])
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        n = ob.name.split(".")[0]
        ob.visible_shadow = n in cast or n in hull
        if n in hull:
            ob.visible_camera = False
            ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_volume_scatter = False


def srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


world = bpy.data.worlds.new("sky")
bpy.context.scene.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
bg = wn["Background"]
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sun_az = spec.get("sun_az", 215.0)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
if spec.get("sky") == "june":
    # Clear June day (13 Dec, evaluation-20261213 plan item 3). Sun 55 degrees up: the TT runs 10:30-16:00 in early June,
    # when the sun stands 45-59 degrees over Douglas (54.2 N); the 2023 film's shadows fall short behind the bike (f_0480).
    # The light comes from a Nishita sky and a sun lamp. The sky the camera sees is not rendered here: the film is
    # transparent and finish() puts behind it a gradient between the colours measured in the 2023 film.
    elev = spec.get("sun_elev", 55.0)
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(sun_az)
    sky.sun_disc = False
    sky.air_density, sky.dust_density = 1.0, 0.5
    wl.new(sky.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = spec.get("sky_light", 0.12)
    sun.data.energy = spec.get("sun_energy", 4.0)
    sun.data.angle = math.radians(0.53)
    sun.rotation_euler = (math.radians(90 - elev), 0, math.radians(sun_az - 180))
else:
    # legacy: a late-afternoon sun from the south-west, pale sky (the renders before 13 Dec)
    sky.sun_elevation = math.radians(28)
    sky.sun_rotation = math.radians(sun_az)
    sky.sun_intensity = 0.4
    wl.new(sky.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.35
    sun.data.energy = 3.5
    sun.data.angle = math.radians(1.0)
    sun.rotation_euler = (math.radians(62), 0, math.radians(sun_az - 180))
bpy.context.scene.collection.objects.link(sun)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens = spec.get("lens", 20)
cam.data.clip_end = spec.get("clip_end", 3000)
cam.data.clip_start = spec.get("clip_start", 1.0 if spec.get("clip_end", 3000) > 3000 else 0.1)   # far_view: 60 km
cam.location = Vector(spec["cam"])
d = Vector(spec["look"]) - Vector(spec["cam"])
bpy.context.scene.collection.objects.link(cam)
sc = bpy.context.scene
sc.camera = cam
sc.render.engine = "BLENDER_EEVEE_NEXT"
sc.eevee.taa_render_samples = 32
sc.eevee.use_shadows = True
if spec.get("sky") == "june":
    sc.eevee.shadow_ray_count, sc.eevee.shadow_step_count = 2, 8
sc.render.resolution_x, sc.render.resolution_y = spec.get("size") or spec.get("res") or (2400, 1000)
sc.view_settings.view_transform = spec.get("view") or "AgX"
if spec.get("sky") == "june":
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
elif spec.get("exposure") is not None:
    sc.view_settings.exposure = spec["exposure"]


def finish(path):
    """--sky june: grade the rendered scene as the game's picture and put the film's sky behind it.
    Grade (spec "grade", fitted to the v16q captures, see docs/offline-render.md): in linear light, x 2^exposure, then
    saturation about the luminance (Rec. 709), as the game's tone and colour make its greens far more saturated
    than the textures. Sky: 159, 201, 239 at the horizon to 134, 178, 223 at 27 degrees up and above, sRGB, measured
    in the 2023 film (work/video_2023/frames, every 8th of 1,289 frames, blue-sky pixels, median; IQR about +-25)."""
    if spec.get("sky") != "june":
        return
    import numpy as np
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    rgb, a = px[..., :3], px[..., 3:4]
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    g = spec.get("grade") or {}
    lin = lin * (2.0 ** g.get("exposure", 0.0)) * np.array(g.get("wb", [1.0, 1.0, 1.0]), np.float32)
    y = (lin @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    lin = np.clip(y + g.get("saturation", 1.0) * (lin - y), 0.0, 1.0)
    # each pixel's ray, from the camera's frame corners (camera space: top-right, bottom-right, bottom-left, top-left)
    fr = [cam.matrix_world.to_3x3() @ v for v in cam.data.view_frame(scene=sc)]
    bl, br, tl = (np.array(fr[i][:]) for i in (2, 1, 3))
    u = ((np.arange(w) + 0.5) / w)[None, :, None]
    v = ((np.arange(h) + 0.5) / h)[:, None, None]          # Blender's rows run bottom to top
    ray = bl + u * (br - bl) + v * (tl - bl)
    z = ray[..., 2:3] / np.linalg.norm(ray, axis=-1, keepdims=True)
    hz = np.array([srgb_to_linear(c) for c in spec.get("sky_horizon", (159, 201, 239))], np.float32)
    zn = np.array([srgb_to_linear(c) for c in spec.get("sky_zenith", (134, 178, 223))], np.float32)
    skyc = hz + np.clip(z / 0.45, 0.0, 1.0) * (zn - hz)
    out = lin * a + skyc * (1.0 - a)
    out = np.where(out <= 0.0031308, out * 12.92, 1.055 * np.power(np.maximum(out, 0.0031308), 1 / 2.4) - 0.055)
    px = np.concatenate([out, np.ones_like(a)], -1).astype(np.float32)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
def depth_grid(path):
    """spec "depth_grid" k (render_offline.py --depth-grid, T-052): the distance (m) to what each k-th pixel shows and
    the kind of object there (its name up to the first underscore), by casting the pixel's ray into the scene; saved
    beside the picture as <name>.depth.json (rows top to bottom, -1 = sky). For measuring colour by distance."""
    k = int(spec.get("depth_grid") or 0)
    if not k:
        return
    import json
    dg = bpy.context.evaluated_depsgraph_get()
    w, h = sc.render.resolution_x, sc.render.resolution_y
    fr = [cam.matrix_world.to_3x3() @ v for v in cam.data.view_frame(scene=sc)]
    bl, br, tl = fr[2], fr[1], fr[3]
    o = cam.matrix_world.translation
    dist, kind, mats = [], [], []
    for y in range(k // 2, h, k):
        rd, rk, rm = [], [], []
        for x in range(k // 2, w, k):
            u, v = (x + 0.5) / w, 1.0 - (y + 0.5) / h
            ray = (bl + u * (br - bl) + v * (tl - bl)).normalized()
            hit, loc, ob, mname = _cast_mat(dg, o, ray, cam.data.clip_end)
            rd.append(round((loc - o).length, 1) if hit else -1)
            rk.append(ob.name.split("_")[0].split(".")[0] if hit else "")
            rm.append(mname if hit else "")
        dist.append(rd)
        kind.append(rk)
        mats.append(rm)
    out_path = os.path.splitext(path)[0] + ".depth.json"
    with open(out_path, "w") as f:
        json.dump({"k": k, "dist": dist, "kind": kind, "mat": mats}, f)


_alpha_cache = {}


def _alpha_at(mname, uv):
    """The cut-out map's alpha test at uv for material mname: True = drawn (T-113 material pass). Non-cut-outs: True."""
    e = spec["materials"].get(mname) or {}
    if e.get("kind") != "cutout":
        return True
    name = (e.get("slots") or {}).get("sBase")
    if name not in _alpha_cache:
        img = image(name)
        a = None
        if img is not None and img.size[0] > 0:
            import numpy as np
            w_, h_ = img.size
            px = np.empty(w_ * h_ * 4, np.float32)
            img.pixels.foreach_get(px)
            a = px.reshape(h_, w_, 4)[..., 3]
        _alpha_cache[name] = a
    a = _alpha_cache[name]
    if a is None:
        return True
    sc_ = (e.get("uv") or {}).get("UV_A", [1.0, 1.0])
    h_, w_ = a.shape
    xx = int((uv[0] * sc_[0]) % 1.0 * w_) % w_
    yy = int((uv[1] * sc_[1]) % 1.0 * h_) % h_          # Blender's image rows run bottom to top, as UV v
    return a[yy, xx] >= (float(e.get("alpha_ref", 191)) - 0.5) / 255.0


def _cast_mat(dg, o, ray, far):
    """Cast a ray; return (hit, location, object, material name), passing through the transparent texels of cut-outs
    as the game's alpha test does (T-113: screen share by material)."""
    from mathutils import geometry
    start, left = o.copy(), far
    for _ in range(24):
        hit, loc, _n, idx, ob, _m = sc.ray_cast(dg, start, ray, distance=left)
        if not hit:
            return False, loc, None, ""
        mname = ""
        if not ob.original.visible_camera:      # shadow hulls cast and are not seen
            step = (loc - start).length + 0.002
            start, left = start + ray * step, left - step
            if left <= 0:
                return False, loc, None, ""
            continue
        try:
            oe = ob.evaluated_get(dg)
            me = oe.data
            poly = me.polygons[idx]
            if me.materials and poly.material_index < len(me.materials) and me.materials[poly.material_index]:
                mname = me.materials[poly.material_index].name.split(".")[0]
            e = spec["materials"].get(mname) or {}
            if e.get("kind") == "cutout" and me.uv_layers.active:
                mw = oe.matrix_world
                vs = [mw @ me.vertices[me.loops[li].vertex_index].co for li in poly.loop_indices]
                uvs = [me.uv_layers.active.data[li].uv for li in poly.loop_indices]
                uv = None
                for t in range(1, len(vs) - 1):
                    b = geometry.barycentric_transform(loc, vs[0], vs[t], vs[t + 1],
                                                       uvs[0].to_3d(), uvs[t].to_3d(), uvs[t + 1].to_3d())
                    uv = b
                    tri = geometry.intersect_point_tri(loc, vs[0], vs[t], vs[t + 1])
                    if tri is not None:
                        break
                if uv is not None and not _alpha_at(mname, uv):
                    step = (loc - start).length + 0.002
                    start = start + ray * step
                    left -= step
                    if left <= 0:
                        return False, loc, None, ""
                    continue
        except Exception:
            pass
        return True, loc, ob, mname
    return True, loc, ob, mname


screens = spec.get("screens")
# extra views from the same cut (spec "views": [{cam, look, out}], used to place a camera along a few metres of road
# against a game capture); default: the one view of spec cam/look/out
for view in spec.get("views") or [{"cam": spec["cam"], "look": spec["look"], "out": spec["out"]}]:
    cam.location = Vector(view["cam"])
    d = Vector(view["look"]) - Vector(view["cam"])
    if not screens:
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = view["out"]
        bpy.ops.render.render(write_still=True)
        finish(view["out"])
        depth_grid(view["out"])
        print("RENDERED", view["out"])
        continue
    # --triple: one camera per screen, turned about the vertical by its yaw, each the screen's vertical FOV
    from mathutils import Matrix
    root, ext = os.path.splitext(view["out"])
    cam.data.sensor_fit = "VERTICAL"
    for k, scr in zip("LCR", screens):
        cam.data.angle_y = math.radians(scr["vfov"])
        cam.data.shift_x = scr.get("shift_x", 0.0)
        dd = Matrix.Rotation(math.radians(scr["yaw"]), 3, "Z") @ d
        cam.rotation_euler = dd.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{root}_{k}{ext}"
        bpy.ops.render.render(write_still=True)
        finish(sc.render.filepath)
        depth_grid(sc.render.filepath)
        print("RENDERED", sc.render.filepath)
