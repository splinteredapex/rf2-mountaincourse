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
             "race": {e: (0.88 if e == spec.get("eth", "caucasian") else 0.06) for e in ("caucasian", "african", "asian")}}
    body = HumanService.create_human(macro_detail_dict=macro)
    rig = HumanService.add_builtin_rig(body, "game_engine")
    try:
        HumanService.set_character_skin(asset("skins", spec["skin"], ".mhmat"), body, skin_type="MAKESKIN")
    except Exception as ex:
        print("SKIN", ex)
    # eyes: the "low-poly" eye mesh (its default material is brown.mhmat). Up to 13 Dec this asked for eyes/brown,
    # which is a material, not an eye mesh: the lookup failed ("ASSET eyes brown"), no eyes were added and the empty
    # sockets rendered red (Chris, 0.19.2 lap: "the crowd ... have red eyes")
    for kind, name in (("hair", spec["hair"]), ("eyebrows", "eyebrow001"), ("eyes", "low-poly")):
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
        elif kind == "flag" and side == "r":              # waving at the riders, the hand at head height inside the card
            aim(rig, f"upperarm_{side}", (s * 0.75, -0.45, j(0.05)))
            aim(rig, f"lowerarm_{side}", (s * 0.15, -0.3, 1))
            aim(rig, f"hand_{side}", (0, -0.1, 1))
        elif kind == "wave" and side == ("r" if rng.random() < 0.7 else "l"):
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


def hand_flag(rig, rng):
    """A hand-held flag for the arms-raised figures (review-v16m: they raised empty hands): a 0.55 m stick from the
    raised hand and a 0.45 x 0.3 m flag, Manx red with a light centre mark (the triskelion at this size) or
    chequered. ESTIMATED: the flags people wave at the course."""
    bpy.context.view_layer.update()
    mw = rig.matrix_world
    hands = [mw @ rig.pose.bones[n].tail for n in ("hand_l", "hand_r") if n in rig.pose.bones]
    if not hands:
        return
    h = max(hands, key=lambda v: v.z)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.007, depth=0.55, location=(h.x, h.y, h.z + 0.2))
    stick = bpy.context.object
    sm = bpy.data.materials.new("stick")
    sm.use_nodes = True
    sm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.45, 0.33, 0.2, 1)
    stick.data.materials.append(sm)
    stick["turn_with"] = True
    side = 1.0 if h.x > 0 else -1.0
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(h.x + side * 0.23, h.y, h.z + 0.32))
    fl = bpy.context.object
    fl.scale = (0.45, 0.3, 1.0)
    fl.rotation_euler = (math.radians(90), 0, math.radians(rng.uniform(-25, 25)))
    m = bpy.data.materials.new("handflag")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.8
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if rng.random() < 0.7:                                # Manx: red, light mark in the middle
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        dx = nt.nodes.new("ShaderNodeMath"); dx.operation = "SUBTRACT"; dx.inputs[1].default_value = 0.5
        dy = nt.nodes.new("ShaderNodeMath"); dy.operation = "SUBTRACT"; dy.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs["X"], dx.inputs[0])
        nt.links.new(sep.outputs["Y"], dy.inputs[0])
        cv = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(dx.outputs[0], cv.inputs["X"])
        nt.links.new(dy.outputs[0], cv.inputs["Y"])
        ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
        nt.links.new(cv.outputs[0], ln.inputs[0])
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.17
        nt.links.new(ln.outputs["Value"], lt.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        nt.links.new(lt.outputs[0], mx.inputs[0])
        mx.inputs[6].default_value = (0.62, 0.02, 0.03, 1)
        mx.inputs[7].default_value = (0.85, 0.80, 0.70, 1)
        nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    else:                                                 # chequered
        ck = nt.nodes.new("ShaderNodeTexChecker")
        ck.inputs["Scale"].default_value = 6.0
        ck.inputs["Color1"].default_value = (0.02, 0.02, 0.02, 1)
        ck.inputs["Color2"].default_value = (0.85, 0.85, 0.85, 1)
        nt.links.new(tc.outputs["Generated"], ck.inputs["Vector"])
        nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])
    fl.data.materials.append(m)
    fl["turn_with"] = True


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


# Invented team colour schemes (base, accent, second accent): no real team or brand. Paddock wear at the TT is
# team-style T-shirts and softshells in bold two-tone, and bike leathers with coloured panels (Chris, 11 Dec:
# "more representative of a motorsport crowd: leathers, branded motorsport T-shirts and jackets").
TEAMS = [((0.55, 0.03, 0.03), (0.85, 0.85, 0.85), (0.03, 0.03, 0.03)), ((0.04, 0.10, 0.35), (0.85, 0.70, 0.05), (0.85, 0.85, 0.85)),
         ((0.03, 0.03, 0.03), (0.35, 0.65, 0.05), (0.60, 0.60, 0.60)), ((0.85, 0.30, 0.02), (0.03, 0.03, 0.03), (0.85, 0.85, 0.85)),
         ((0.85, 0.85, 0.85), (0.55, 0.03, 0.03), (0.04, 0.10, 0.35)), ((0.03, 0.03, 0.03), (0.65, 0.50, 0.12), (0.85, 0.85, 0.85)),
         ((0.03, 0.25, 0.10), (0.85, 0.85, 0.85), (0.85, 0.70, 0.05)), ((0.05, 0.06, 0.15), (0.55, 0.03, 0.03), (0.85, 0.85, 0.85)),
         ((0.02, 0.30, 0.65), (0.85, 0.85, 0.85), (0.55, 0.03, 0.03)), ((0.20, 0.21, 0.23), (0.85, 0.30, 0.02), (0.03, 0.03, 0.03))]
STYLE_ODDS = {"standing": [("casual", 0.32), ("tee", 0.26), ("jacket", 0.20), ("leathers", 0.14), ("leather_jacket", 0.08)],
              "seated": [("casual", 0.40), ("tee", 0.30), ("jacket", 0.25), ("leather_jacket", 0.05)],
              "flag": [("tee", 0.5), ("jacket", 0.3), ("leathers", 0.2)], "kid": [("casual", 0.5), ("tee", 0.5)]}


def pick_style(rng, kind):
    if kind == "marshal":
        return "marshal"
    r, acc = rng.random(), 0.0
    for name, p in STYLE_ODDS.get(kind, STYLE_ODDS["standing"]):
        acc += p
        if r < acc:
            return name
    return "casual"


def tint_clothes(rng, kind, rig, turn=0.0, style=None):
    """Recolour each outfit (an outfit is one texture, top and trousers together) by panels worked out from the
    body: above and below the hip, sleeves, shoulder yoke, chest band, a chest badge, a back print, and for leathers
    a stripe down the outside of each leg and knee panels; all times the texture's own light and dark (folds,
    seams), its own colour and print dropped. Styles: casual (one top, one trousers colour), tee and jacket (team
    two-tone), leathers (one-piece) and leather_jacket (over jeans), marshal (orange tabard); for
    tools/render_marshals.py marshal_boiler, marshal_jacket and marshal_tabard (orange torso over own sleeves)."""
    bpy.context.view_layer.update()
    mw = rig.matrix_world
    bone = lambda n, end="head": (mw @ getattr(rig.pose.bones[n], end)) if n in rig.pose.bones else None   # noqa: E731
    pel = bone("pelvis")
    hip = pel.z - 0.13 if pel else 0.80                 # the hem of a top hangs below the hip joint
    if kind == "seated":
        hip += 0.20                                     # seated: the thighs lie level with the hip, keep them trousers
    sh = bone("upperarm_l")
    sh_z = sh.z if sh else hip + 0.55
    sh_x = abs((sh - pel).x) if sh and pel else 0.18
    knee = bone("calf_l")
    knee_z = knee.z if knee else 0.5
    cx, cy = (pel.x, pel.y) if pel else (0.0, 0.0)
    style = style or pick_style(rng, kind)
    team = rng.choice(TEAMS)
    base, acc, acc2 = team
    up, lo = rng.choice(UPPER), rng.choice(LOWER)
    f = dict(sleeve=0, yoke=0, band=0, badge=0, back=0, stripe=0, knee=0)
    col = dict(sleeve=acc, yoke=acc, band=acc, badge=acc2, back=acc, stripe=acc, knee=acc)
    rough = 0.85
    if style == "marshal":
        up, lo = (1.0, 0.33, 0.02), rng.choice(LOWER[2:4])
    elif style in ("marshal_boiler", "marshal_jacket"):   # tools/render_marshals.py (13 Dec): orange overalls or jacket
        up = (1.0, 0.33, 0.02)
        lo = up if style == "marshal_boiler" else rng.choice(LOWER[2:4] + [(0.10, 0.16, 0.30)])
        col.update(band=(0.70, 0.70, 0.68), badge=(0.03, 0.03, 0.035))
        f.update(band=style == "marshal_boiler", badge=1)
    elif style == "marshal_tabard":
        # tools/render_marshals.py (14 Dec, review-v0.21.0 item 8): a bright orange tabard over the marshal's own
        # clothes, as the 2023 onboard shows them in a row behind the boards at Quarterbridge (57.1 s): the torso orange
        # front and back with a light reflective band; the sleeves the own jacket or top (dark, navy, grey, now and then
        # a colour), the trousers jeans or dark. SEEN: orange tabard over ordinary clothes; ESTIMATED: the band, colours.
        up = (1.0, 0.36, 0.03)
        lo = rng.choice(LOWER[:4] + [(0.05, 0.05, 0.06)])
        col.update(sleeve=rng.choice(UPPER[:4] + [(0.45, 0.06, 0.05), (0.07, 0.20, 0.12), (0.10, 0.28, 0.55)]),
                   band=(0.78, 0.78, 0.74), badge=(0.03, 0.03, 0.035))
        f.update(sleeve=1, band=1, badge=1)
    elif style == "tee":
        up = base
        f.update(sleeve=rng.random() < 0.6, band=rng.random() < 0.5, badge=1, back=rng.random() < 0.8)
    elif style == "jacket":
        up = base
        f.update(yoke=1, sleeve=rng.random() < 0.4, badge=1, back=rng.random() < 0.5)
        rough = 0.6
    elif style in ("leathers", "leather_jacket"):
        dark = rng.random() < 0.6
        up = (0.03, 0.03, 0.035) if dark else base
        lo = up if style == "leathers" else rng.choice(LOWER[:3])
        col.update(yoke=acc, sleeve=acc2 if dark else acc, band=acc, stripe=acc, knee=acc2)
        f.update(yoke=1, sleeve=rng.random() < 0.5, band=rng.random() < 0.4, badge=rng.random() < 0.5,
                 stripe=style == "leathers", knee=style == "leathers" and rng.random() < 0.7)
        rough = 0.38
    for o in bpy.data.objects:
        if o.type != "MESH" or not any(k in o.name for k in ("suit",)):
            continue
        # Sleeves from the arm bones' weights (vertex groups), written as a colour attribute the shader reads.
        arm_groups = [g.index for g in o.vertex_groups if any(k in g.name.lower() for k in ("upperarm", "lowerarm", "hand"))]
        if "armmask" in o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes["armmask"])
        att = o.data.color_attributes.new("armmask", "FLOAT_COLOR", "POINT")
        vals = []
        for v in o.data.vertices:
            w = min(1.0, sum(g.weight for g in v.groups if g.group in arm_groups))
            vals += [w, w, w, 1.0]
        att.data.foreach_set("color", vals)
        for slot in o.material_slots:
            m = slot.material
            if not m or not m.use_nodes:
                continue
            nt = m.node_tree
            tex = nt.nodes.get("diffuseTexture")
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if tex is None or bsdf is None:
                continue
            N = nt.nodes.new
            L = nt.links.new

            def op(kind_, a, b=None):
                n = N("ShaderNodeMath")
                n.operation = kind_
                for i, v in enumerate((a, b)):
                    if v is None:
                        continue
                    if isinstance(v, (int, float)):
                        n.inputs[i].default_value = float(v)
                    else:
                        L(v, n.inputs[i])
                return n.outputs[0]

            bw = N("ShaderNodeRGBToBW")
            L(tex.outputs["Color"], bw.inputs[0])
            mr = N("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.8
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.45, 1.25
            L(bw.outputs[0], mr.inputs["Value"])
            geo = N("ShaderNodeNewGeometry")
            sub = N("ShaderNodeVectorMath")
            sub.operation = "SUBTRACT"
            L(geo.outputs["Position"], sub.inputs[0])
            sub.inputs[1].default_value = (cx, cy, 0.0)
            rot = N("ShaderNodeVectorRotate")           # undo the person's turn: panels in the body's own frame
            rot.rotation_type = "Z_AXIS"
            rot.inputs["Angle"].default_value = -turn
            L(sub.outputs[0], rot.inputs["Vector"])
            sep = N("ShaderNodeSeparateXYZ")
            L(rot.outputs[0], sep.inputs[0])
            X, Y, Z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
            ax = op("ABSOLUTE", X)
            upper = op("GREATER_THAN", Z, hip)
            lower = op("SUBTRACT", 1.0, upper)
            am = N("ShaderNodeAttribute")
            am.attribute_name = "armmask"
            arm = op("GREATER_THAN", am.outputs["Fac"], 0.5)
            sleeve = op("MULTIPLY", upper, arm)
            torso = op("MULTIPLY", upper, op("SUBTRACT", 1.0, arm))
            masks = {
                "sleeve": sleeve,
                "yoke": op("MULTIPLY", torso, op("GREATER_THAN", Z, sh_z - 0.01)),
                "band": op("MULTIPLY", torso, op("LESS_THAN", op("ABSOLUTE", op("SUBTRACT", Z, sh_z - 0.24)), 0.045)),
                "badge": op("MULTIPLY", op("LESS_THAN", Y, 0.0), op("LESS_THAN", op("ADD",
                         op("POWER", op("SUBTRACT", X, 0.085), 2.0), op("POWER", op("SUBTRACT", Z, sh_z - 0.14), 2.0)), 0.033 ** 2)),
                "back": op("MULTIPLY", op("MULTIPLY", torso, op("GREATER_THAN", Y, 0.0)), op("MULTIPLY",
                        op("LESS_THAN", ax, 0.12), op("LESS_THAN", op("ABSOLUTE", op("SUBTRACT", Z, sh_z - 0.24)), 0.10))),
                "stripe": op("MULTIPLY", lower, op("GREATER_THAN", ax, 0.125)),
                "knee": op("MULTIPLY", lower, op("LESS_THAN", op("ABSOLUTE", op("SUBTRACT", Z, knee_z)), 0.07)),
            }
            pick = N("ShaderNodeMix")
            pick.data_type = "RGBA"
            L(upper, pick.inputs[0])
            pick.inputs[6].default_value = (*lo, 1)
            pick.inputs[7].default_value = (*up, 1)
            cur = pick.outputs[2]
            for key in ("yoke", "sleeve", "band", "back", "stripe", "knee", "badge"):
                if not f[key]:
                    continue
                mx = N("ShaderNodeMix")
                mx.data_type = "RGBA"
                L(masks[key], mx.inputs[0])
                L(cur, mx.inputs[6])
                mx.inputs[7].default_value = (*col[key], 1)
                cur = mx.outputs[2]
            mul = N("ShaderNodeVectorMath")
            mul.operation = "SCALE"
            L(cur, mul.inputs[0])
            L(mr.outputs[0], mul.inputs["Scale"])
            L(mul.outputs[0], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = rough
    return style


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
    # children 8-16 (review-v16m: all eight were toddlers); MakeHuman age 0.1875 is about 11 years
    age = rng.uniform(0.12, 0.25) if kind == "kid" else rng.choice([0.35, 0.45, 0.5, 0.6, 0.7, 0.8])
    band = "young" if age < 0.5 else "middleage" if age < 0.75 else "old"
    # an international crowd (review-v16m: 96 of 96 white). ESTIMATED mix for TT visitors.
    r_ = rng.random()
    eth = "african" if r_ < 0.07 else "asian" if r_ < 0.14 else "caucasian"
    clothes = [rng.choice(OUTFIT_M if g else OUTFIT_F), rng.choice(["shoes01", "shoes02", "shoes03", "shoes04", "shoes05", "shoes06"])]
    if kind == "marshal":
        clothes[0] = rng.choice(["male_casualsuit03", "male_casualsuit05", "male_casualsuit01"])
    skin = SKINS[(band, g)] if eth == "caucasian" else f"{band}_{eth}_{'male' if g else 'female'}"
    return {"gender": float(g), "age": age, "skin": skin, "eth": eth, "hair": rng.choice(HAIR_M if g else HAIR_F),
            "clothes": clothes, "kind": kind}


def person(i, kind, views, rng, res):
    clear()
    spec = spec_for(i, kind, rng)
    body, rig = make_person(rng, spec)
    pose(rig, {"standing": rng.choice(["down", "down", "folded", "pockets", "phone"]), "kid": "down",
               "marshal": rng.choice(["down", "folded"]), "flag": "flag", "seated": "seated"}[kind], rng)
    if kind == "seated":
        chair(rng)
    # (hand_flag: a flag held up does not fit the 1 x 2 m card, so the arms-raised figures wave a hand at head
    # height instead; kept for a taller card)
    turn = rng.uniform(-0.25, 0.25)                      # a little turn so nobody stands square like a statue
    spec["style"] = tint_clothes(rng, kind, rig, turn)
    for o in bpy.data.objects:
        if o.parent is None and o.type in ("ARMATURE", "MESH") and o.name.startswith("Human"):
            o.rotation_euler.z += turn
        elif o.get("turn_with"):                         # props in the hand turn about the same origin
            x_, y_ = o.location.x, o.location.y
            o.location.x, o.location.y = x_ * math.cos(turn) - y_ * math.sin(turn), x_ * math.sin(turn) + y_ * math.cos(turn)
            o.rotation_euler.z += turn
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
