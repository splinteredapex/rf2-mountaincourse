"""Crowd people rendered from 3D figures (Chris, 11 Dec 2026: "massively improve the realism of the crowd";
approved MakeHuman). Run in Blender 4.2 with the MPFB extension and the CC0 MakeHuman asset packs
(makehuman_system_assets, system_clothes_materials01):

    blender --background --python tools/render_crowd.py -- <out_dir> [count] [--test]

Writes <out_dir>/person_NNN_<view>.png (RGBA, transparent background) and people.json (what each is).
Views: `front` (facing the road), `side` (the second card for front-row people), `back`.
pipeline/crowds.py pastes these into the crowd atlas in place of the drawn figures.

Each person: random sex, age (adult, some children), build and height; skin by age and origin; hair; an
outfit from the CC0 packs recoloured to a TT crowd palette (black and dark leathers, rain jackets in dark
colours, jeans, hi-vis orange for marshals); a pose (standing arms down, hands in pockets-ish, arms folded,
one arm raised waving, seated on a camping chair). Lit by a sun and a sky like an overcast Manx June day.

Sources (credited in CREDITS): MakeHuman system assets and clothes packs, CC0 (makehumancommunity.org);
MPFB 2 (GPL, the tool only; its output is ours). ESTIMATED: the clothing mix and poses (film frames of
the crowds at Bray Hill, Creg-ny-Baa, Ballaugh).
"""
from __future__ import annotations

import json
import math
import os
import random
import sys

import bpy

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(ARGS[0] if ARGS else "out/crowd_renders")
COUNT = int(ARGS[1]) if len(ARGS) > 1 and ARGS[1].isdigit() else 4
TEST = "--test" in ARGS

mods = [m for m in sys.modules if m.endswith(".mpfb")]
if not mods:
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    mods = [m for m in sys.modules if m.endswith(".mpfb")]
base = mods[0]
from importlib import import_module
HumanService = import_module(base + ".services.humanservice").HumanService
LocationService = import_module(base + ".services.locationservice").LocationService

DATA = LocationService.get_user_data()


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def asset(kind, name, ext):
    d = os.path.join(DATA, kind, name)
    for f in os.listdir(d):
        if f.endswith(ext):
            return os.path.join(d, f)
    raise FileNotFoundError(d)


def make_person(rng, spec):
    macro = {"gender": spec["gender"], "age": spec["age"], "muscle": rng.uniform(0.35, 0.65),
             "weight": rng.uniform(0.35, 0.8), "proportions": 0.5, "height": rng.uniform(0.3, 0.7),
             "cupsize": 0.5, "firmness": 0.5,
             "race": {"caucasian": 0.9, "african": 0.05, "asian": 0.05} if rng.random() < 0.85 else
             {"caucasian": 0.3, "african": 0.35, "asian": 0.35}}
    body = HumanService.create_human(macro_detail_dict=macro)
    rig = HumanService.add_builtin_rig(body, "game_engine")
    try:
        HumanService.set_character_skin(asset("skins", spec["skin"], ".mhmat"), body, skin_type="MAKESKIN")
    except Exception as ex:
        print("SKIN", ex)
    for kind, name in (("hair", spec["hair"]), ("eyebrows", "eyebrow001"), ("eyes", "brown")):
        try:
            HumanService.add_mhclo_asset(asset(kind, name, ".mhclo"), body, asset_type=kind.capitalize() if kind != "eyebrows" else "Eyebrows")
        except Exception as ex:
            print("ASSET", kind, name, ex)
    for cl in spec["clothes"]:
        try:
            HumanService.add_mhclo_asset(asset("clothes", cl, ".mhclo"), body, asset_type="Clothes")
        except Exception as ex:
            print("CLOTHES", cl, ex)
    return body, rig


def aim(rig, name, d):
    """Point a pose bone along armature-space direction d (its head stays put)."""
    from mathutils import Vector, Matrix
    pb = rig.pose.bones.get(name)
    if pb is None:
        return
    bpy.context.view_layer.update()
    m = pb.matrix.copy()
    cur = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
    q = cur.rotation_difference(Vector(d).normalized())
    rot = q.to_matrix() @ m.to_3x3()
    new = rot.to_4x4()
    new.translation = m.translation
    pb.matrix = new
    bpy.context.view_layer.update()


def pose(rig, kind, rng):
    """Arms and legs for a pose. The figure faces -Y, +X is its left."""
    j = lambda a: a + rng.uniform(-0.08, 0.08)          # noqa: E731
    for side, s in (("l", 1), ("r", -1)):
        if kind == "folded":
            aim(rig, f"upperarm_{side}", (s * 0.25, j(-0.35), -1))
            aim(rig, f"lowerarm_{side}", (-s * 1.0, -0.45, j(0.15)))
            aim(rig, f"hand_{side}", (-s * 1.0, -0.2, 0.1))
        elif kind == "pockets":
            aim(rig, f"upperarm_{side}", (s * 0.28, j(0.05), -1))
            aim(rig, f"lowerarm_{side}", (-s * 0.15, -0.35, -1))
            aim(rig, f"hand_{side}", (-s * 0.1, -0.2, -1))
        elif kind in ("wave", "flag") and side == ("r" if rng.random() < 0.7 else "l"):
            aim(rig, f"upperarm_{side}", (s * 0.45, j(-0.1), 1))
            aim(rig, f"lowerarm_{side}", (s * 0.15, -0.1, 1))
            aim(rig, f"hand_{side}", (s * 0.05, 0, 1))
        elif kind == "phone" and side == "r":
            aim(rig, f"upperarm_{side}", (s * 0.15, -0.8, j(0.05)))
            aim(rig, f"lowerarm_{side}", (-s * 0.3, -0.7, 0.55))
        else:                                             # arms down, a little bend at the elbow
            aim(rig, f"upperarm_{side}", (s * j(0.14), j(0.03), -1))
            aim(rig, f"lowerarm_{side}", (s * 0.06, -0.18, -1))
            aim(rig, f"hand_{side}", (s * 0.04, -0.1, -1))
        if kind == "seated":
            aim(rig, f"thigh_{side}", (s * 0.12, -1, -0.08))
            aim(rig, f"calf_{side}", (s * 0.05, -0.15, -1))
            aim(rig, f"foot_{side}", (0, -1, -0.3))
            aim(rig, f"upperarm_{side}", (s * 0.2, -0.25, -1))
            aim(rig, f"lowerarm_{side}", (s * 0.05, -1, -0.15))
        elif kind != "seated" and rng.random() < 0.5:     # weight on one leg
            aim(rig, f"thigh_{side}", (s * j(0.08), 0, -1))
    if kind == "seated":
        rig.location.z -= 0.43                            # thighs on a chair seat about 0.45 m up
    bpy.context.view_layer.update()


def chair(rng):
    """Folding camping chair: frame, seat and back in dark fabric (ESTIMATED: the common kind at the course)."""
    col = rng.choice([(0.05, 0.12, 0.30, 1), (0.08, 0.08, 0.09, 1), (0.05, 0.20, 0.10, 1), (0.30, 0.05, 0.05, 1)])
    mat = bpy.data.materials.new("chair")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col
    objs = []
    for loc, size in (((0, 0.02, 0.45), (0.52, 0.48, 0.03)), ((0, 0.27, 0.78), (0.52, 0.03, 0.62)),
                      ((0.27, 0.02, 0.62), (0.03, 0.45, 0.03)), ((-0.27, 0.02, 0.62), (0.03, 0.45, 0.03))):
        bpy.ops.mesh.primitive_cube_add(location=loc)
        o = bpy.context.object
        o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
        o.data.materials.append(mat)
        objs.append(o)
    for x in (-0.25, 0.25):
        for y in (-0.2, 0.25):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.46, location=(x, y, 0.23))
            bpy.context.object.data.materials.append(mat)
    return objs


UPPER = [(0.04, 0.04, 0.05), (0.06, 0.07, 0.10), (0.08, 0.12, 0.25), (0.20, 0.21, 0.23), (0.35, 0.36, 0.38),
         (0.45, 0.06, 0.05), (0.07, 0.20, 0.12), (0.10, 0.28, 0.55), (0.70, 0.70, 0.68), (0.25, 0.17, 0.10),
         (0.55, 0.50, 0.15), (0.04, 0.04, 0.05), (0.06, 0.07, 0.10), (0.85, 0.75, 0.08)]   # jackets, tops; last: hi-vis bike jacket
LOWER = [(0.10, 0.16, 0.30), (0.14, 0.20, 0.34), (0.04, 0.04, 0.05), (0.18, 0.18, 0.19), (0.35, 0.30, 0.22),
         (0.10, 0.16, 0.30), (0.05, 0.05, 0.06)]                                           # jeans, black, grey, khaki, leathers


def tint_clothes(rng, kind, rig):
    """Recolour each outfit to a TT crowd mix: one colour above the hips, another below (an outfit is one
    texture, top and trousers together), times the texture's own light and dark (folds, seams), its own colour
    and print dropped. Marshals: orange tabard over dark trousers."""
    bpy.context.view_layer.update()
    pel = rig.pose.bones.get("pelvis")
    hip = (rig.matrix_world @ pel.head).z - 0.13 if pel else 0.80      # the hem of a top hangs below the hip joint
    if kind == "seated":
        hip += 0.20                                     # seated: the thighs lie level with the hip, keep them trousers
    up = (1.0, 0.33, 0.02) if kind == "marshal" else rng.choice(UPPER)
    lo = rng.choice(LOWER[2:4]) if kind == "marshal" else rng.choice(LOWER)
    for o in bpy.data.objects:
        if o.type != "MESH" or not any(k in o.name for k in ("suit",)):
            continue
        for slot in o.material_slots:
            m = slot.material
            if not m or not m.use_nodes:
                continue
            nt = m.node_tree
            tex = nt.nodes.get("diffuseTexture")
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if tex is None or bsdf is None:
                continue
            bw = nt.nodes.new("ShaderNodeRGBToBW")
            nt.links.new(tex.outputs["Color"], bw.inputs[0])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.8
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.45, 1.25
            nt.links.new(bw.outputs[0], mr.inputs["Value"])
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(geo.outputs["Position"], sep.inputs[0])
            cmp_ = nt.nodes.new("ShaderNodeMath")
            cmp_.operation = "GREATER_THAN"
            cmp_.inputs[1].default_value = hip
            nt.links.new(sep.outputs["Z"], cmp_.inputs[0])
            pick = nt.nodes.new("ShaderNodeMix")
            pick.data_type = "RGBA"
            nt.links.new(cmp_.outputs[0], pick.inputs[0])
            pick.inputs[6].default_value = (*lo, 1)
            pick.inputs[7].default_value = (*up, 1)
            mul = nt.nodes.new("ShaderNodeVectorMath")
            mul.operation = "SCALE"
            nt.links.new(pick.outputs[2], mul.inputs[0])
            nt.links.new(mr.outputs[0], mul.inputs["Scale"])
            nt.links.new(mul.outputs[0], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = 0.85


def stage(res):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.68, 0.78, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), math.radians(10), math.radians(30)))
    bpy.context.object.data.energy = 2.6
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2.0
    sc.camera = cam
    return cam


def shoot(cam, view, path):
    """Orthographic, the card's 1 x 2 m, feet at the bottom edge; slight look-down as from a bike."""
    ang = {"front": 0.0, "side": math.pi / 2, "back": math.pi}[view]
    r = 10.0
    cam.location = (r * math.sin(ang), -r * math.cos(ang), 1.0 + r * math.tan(math.radians(3)))
    cam.rotation_euler = (math.radians(87), 0, ang)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


SKINS = {("young", 1): "young_caucasian_male", ("young", 0): "young_caucasian_female",
         ("middleage", 1): "middleage_caucasian_male", ("middleage", 0): "middleage_caucasian_female",
         ("old", 1): "old_caucasian_male", ("old", 0): "old_caucasian_female"}
HAIR_M = ["short01", "short02", "short03", "short04", "short02"]
HAIR_F = ["bob01", "bob02", "long01", "ponytail01", "braid01", "short04"]
OUTFIT_M = ["male_casualsuit01", "male_casualsuit03", "male_casualsuit04", "male_casualsuit05", "male_casualsuit06",
            "male_casualsuit05", "male_casualsuit01", "male_worksuit01"]   # no male_casualsuit02: printed emblem
# no shorts or crop tops (female_casualsuit02, female_sportsuit01): a Manx June day; men's jackets fit any body
OUTFIT_F = ["female_casualsuit01", "male_casualsuit01", "male_casualsuit03", "male_casualsuit05", "male_casualsuit06"]


def spec_for(i, kind, rng):
    g = 1 if (kind == "marshal" and rng.random() < 0.8) or rng.random() < 0.68 else 0
    age = 0.08 if kind == "kid" else rng.choice([0.35, 0.45, 0.5, 0.6, 0.7, 0.8])
    band = "young" if age < 0.5 else "middleage" if age < 0.75 else "old"
    clothes = [rng.choice(OUTFIT_M if g else OUTFIT_F), rng.choice(["shoes01", "shoes02", "shoes03", "shoes04", "shoes05", "shoes06"])]
    if kind == "marshal":
        clothes[0] = rng.choice(["male_casualsuit03", "male_casualsuit05", "male_casualsuit01"])
    return {"gender": float(g), "age": age, "skin": SKINS[(band, g)], "hair": rng.choice(HAIR_M if g else HAIR_F),
            "clothes": clothes, "kind": kind}


def person(i, kind, views, rng, res):
    clear()
    spec = spec_for(i, kind, rng)
    body, rig = make_person(rng, spec)
    pose(rig, {"standing": rng.choice(["down", "down", "folded", "pockets", "phone"]), "kid": "down",
               "marshal": rng.choice(["down", "folded"]), "flag": "flag", "seated": "seated"}[kind], rng)
    if kind == "seated":
        chair(rng)
    tint_clothes(rng, kind, rig)
    for o in bpy.data.objects:                           # a little turn so nobody stands square like a statue
        if o.parent is None and o.type in ("ARMATURE", "MESH") and o.name.startswith("Human"):
            o.rotation_euler.z += rng.uniform(-0.25, 0.25)
    cam = stage(res)
    out = {}
    for v in views:
        path = os.path.join(OUT, f"person_{i:03d}_{v}.png")
        shoot(cam, v, path)
        out[v] = os.path.basename(path)
    return {**spec, "views": out}


KINDS = (["standing"] * 64) + (["seated"] * 12) + (["kid"] * 8) + (["marshal"] * 8) + (["flag"] * 4)


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = random.Random(11)
    res = (256, 512)
    todo = range(COUNT) if not TEST else [0, 64, 76, 84, 92][:COUNT]
    only = [a for a in ARGS if a.startswith("--only=")]
    if only:                                        # --only=64-75: re-render some, same people (same random draws)
        a_, b_ = map(int, only[0][7:].split("-"))
        keep = set(range(a_, b_ + 1))
    else:
        keep = None
    log = []
    for i in todo:
        kind = KINDS[i % len(KINDS)]
        views = ["front", "side"] + (["back"] if kind == "standing" else [])
        if keep is not None and i not in keep:
            spec_for(i, kind, rng)                  # keep the random sequence in step
            continue
        log.append({"i": i, **person(i, kind, views, rng, res)})
        print("PERSON", i, kind, flush=True)
    if keep is not None:
        return
    with open(os.path.join(OUT, "people.json"), "w") as f:
        json.dump(log, f, indent=1)


if __name__ == "__main__":
    main()
