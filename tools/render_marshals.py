"""Course marshals rendered from 3D figures, the same way as the crowd (tools/render_crowd.py: MakeHuman CC0 figures
in Blender 4.2 + MPFB, posed, dressed and recoloured, orthographic, 256 px a metre). Chris, 13 Dec 2026: "model some
marshal characters. They wear orange boiler suit outfits, work in clusters ... and also wave flags".

    blender --background --python tools/render_marshals.py -- <out_dir> [--static] [--wave] [--tabard] [--test]

Writes into <out_dir>:
  marshal_<k>.png      8 static marshals, 256 x 512 (1 x 2 m), the people atlas's cell: standing, arms folded,
                       leaning forward on a wall top, a furled yellow flag held down, a radio to the ear
  wave_<c>_<ff>.png    4 flag wavers (c 0..3) x FRAMES frames, 512 x 768 (2 x 3 m, the same 256 px a metre): the
                       right arm sweeps a 0.6 m yellow flag on a 0.9 m stick over the head and back; wavers 1..3 start
                       their loop FRAMES/4 frames apart, so a post's wavers are never in step
  tabard_<k>.png       3 marshals in an orange tabard over their own clothes (--tabard; 14 Dec, review-v0.21.0 item 8),
                       256 x 512: standing, arms folded, leaning forward on the boards; config/crowds.yaml
                       marshals.tabards puts them in the marshal groups at the corners the films show them at
  marshals.json        what each is (tabards.json for --tabard)
tools/pack_marshals.py packs them into assets/crowd/marshals.png and assets/crowd/marshal_wave.png.

The look (SEEN, 2023 onboard, full-resolution crops 13 Dec: 153.3 s Ballacraine side road 6,811 m L, 194.3 s 9,422 m L,
294.0 s 14,152 m L, 1,027.8 s the Bungalow): orange overalls top to toe (boiler suits) on about half, an orange
jacket or tabard over dark trousers on the rest; standing in twos to sixes, some seated, one leaning on the wall;
yellow flags in hand at 16,427 R, 19,067 R, 19,993 L, 26,250 L. ESTIMATED: caps (navy, black, white, orange; heads
too small in the film to tell), the radio (every post has one), the reflective band, the flag's size and the wave
(the yellow is waved overhead in a side-to-side arc, about one sweep a second).
"""
from __future__ import annotations

import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(ARGS[0] if ARGS and not ARGS[0].startswith("--") else "out/marshal_renders")
sys.argv = [sys.argv[0], "--", OUT]                 # render_crowd reads its own args on import
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_crowd as rc  # noqa: E402

FRAMES = 12
ORANGE = (1.0, 0.33, 0.02)
YELLOW = (0.98, 0.72, 0.02)
CAPS = [(0.03, 0.05, 0.14), (0.03, 0.03, 0.035), (0.80, 0.80, 0.78), (1.0, 0.33, 0.02)]
DARK = [(0.04, 0.04, 0.05), (0.06, 0.07, 0.10), (0.10, 0.16, 0.30)]


def mat(name, rgb, rough=0.8, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def tint_marshal(rng, rig, style):
    """Recolour the outfit with render_crowd.tint_clothes: boiler = orange top to toe with a light reflective band
    round the chest; jacket = orange top over dark trousers. Both with a small dark chest badge."""
    rc.tint_clothes(rng, "marshal", rig, 0.0, "marshal_" + style)
    return style


def bone(rig, name, end="head"):
    rig_mw = rig.matrix_world
    pb = rig.pose.bones.get(name)
    return (rig_mw @ getattr(pb, end)) if pb else None


def cap(rig, rng, col):
    """A baseball cap: a squashed half dome on the crown and a brim forward (ESTIMATED; MakeHuman's packs have none)."""
    bpy.context.view_layer.update()
    h0, h1 = bone(rig, "head"), bone(rig, "head", "tail")
    # the crown: the highest point of the posed body mesh round the head bone (the head bone's tail stands a varying
    # height below it, so caps floated on taller figures)
    dg = bpy.context.evaluated_depsgraph_get()
    top_z = h1.z
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name == "Human":
            ev = o.evaluated_get(dg)
            mw = o.matrix_world
            zs = [(mw @ v.co).z for v in ev.data.vertices if abs((mw @ v.co).x - h1.x) < 0.12 and abs((mw @ v.co).y - h1.y) < 0.14]
            top_z = max(zs) if zs else top_z
    c = Vector((h1.x, h1.y + 0.008, top_z - 0.065))
    m = mat("cap", col, 0.85)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=c, segments=24, ring_count=12)
    dome = bpy.context.object
    dome.scale = (0.104, 0.116, 0.082)
    # keep the upper half only
    bpy.ops.object.mode_set(mode="EDIT")
    import bmesh
    bm = bmesh.from_edit_mesh(dome.data)
    for v in [v for v in bm.verts if v.co.z < -0.15]:
        bm.verts.remove(v)
    bmesh.update_edit_mesh(dome.data)
    bpy.ops.object.mode_set(mode="OBJECT")
    dome.data.materials.append(m)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, location=c + Vector((0, -0.10, -0.005)), vertices=20)
    brim = bpy.context.object
    brim.scale = (0.085, 0.075, 0.008)
    brim.rotation_euler = (math.radians(-8), 0, 0)
    brim.data.materials.append(m)
    return [dome, brim]


def radio(rig, where="chest"):
    """A black handheld radio with a stub aerial: clipped to the left chest, or held at the ear (pose 'radio')."""
    bpy.context.view_layer.update()
    m = mat("radio", (0.02, 0.02, 0.022), 0.5)
    if where == "hand":
        h = bone(rig, "hand_r", "tail")
        loc = h + Vector((0, -0.01, 0.04))
    else:
        s = bone(rig, "spine_03", "tail")
        loc = s + Vector((0.09, -0.135, -0.02))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.object
    o.scale = (0.055, 0.035, 0.12)
    o.data.materials.append(m)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.007, depth=0.09, location=loc + Vector((0.015, 0, 0.1)))
    bpy.context.object.data.materials.append(m)
    return o


def stick(a, b, r=0.011, col=(0.85, 0.85, 0.82)):
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b) / 2, vertices=8)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    o.data.materials.append(mat("stick", col, 0.6))
    return o


def furled_flag(rig):
    """A yellow flag rolled round its stick, held in the right hand pointing down and forward (flag held ready)."""
    bpy.context.view_layer.update()
    h = bone(rig, "hand_r", "tail")
    d = Vector((-0.12, -0.35, -1.0)).normalized()
    a, b = h - d * 0.12, h + d * 0.72
    stick(a, b)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.42, location=h + d * 0.45, vertices=10)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    o.data.materials.append(mat("flag_furled", YELLOW, 0.75))


def pose_static(rig, kind, rng):
    """render_crowd.pose for down / folded; plus lean (forearms forward on a wall top, a little bent at the hips),
    flag (right hand at the side holding the furled flag) and radio (right hand at the ear)."""
    if kind in ("down", "folded"):
        rc.pose(rig, kind, rng)
        return
    rc.pose(rig, "down", rng)
    A = rc.aim
    if kind == "lean":
        A(rig, "spine_01", (0, -0.25, 1))
        A(rig, "spine_02", (0, -0.30, 1))
        for side, s in (("l", 1), ("r", -1)):
            A(rig, f"upperarm_{side}", (s * 0.18, -0.75, -0.6))
            A(rig, f"lowerarm_{side}", (-s * 0.55, -0.8, 0.05))
            A(rig, f"hand_{side}", (-s * 0.6, -0.8, 0.0))
    elif kind == "flag":
        A(rig, "upperarm_r", (-0.12, -0.12, -1))
        A(rig, "lowerarm_r", (-0.05, -0.75, -0.65))
        A(rig, "hand_r", (0, -1, -0.2))
    elif kind == "radio":
        A(rig, "upperarm_r", (-0.55, -0.35, -0.25))
        A(rig, "lowerarm_r", (0.45, -0.15, 1))
        A(rig, "hand_r", (0.2, 0, 1))
    bpy.context.view_layer.update()


def stage(res, scale):
    cam = rc.stage(res)
    cam.data.ortho_scale = scale
    return cam


def shoot(cam, path, height_m, turn=0.0):
    """Orthographic from in front (the figure faces -Y), a slight look-down as from a bike; the card's foot at the
    bottom edge, `height_m` of card. turn: the camera goes round the figure instead of turning it (the props stay put)."""
    r = 10.0
    cz = height_m / 2 + r * math.tan(math.radians(3))
    cam.location = (r * math.sin(turn), -r * math.cos(turn), cz)
    cam.rotation_euler = (math.radians(87), 0, turn)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def spec(i, rng):
    s = rc.spec_for(i, "marshal", rng)
    s["clothes"][0] = rng.choice(["male_casualsuit03", "male_casualsuit05", "male_casualsuit01", "male_casualsuit06"])
    return s


# The tabards (14 Dec, review-v0.21.0 item 8). SEEN 2023 onboard at Quarterbridge (57.1 s, 1,970 m): bright orange
# tabards over ordinary clothes in a row behind the boards, leaning on them or standing; Ballacraine (249 s) the same at
# the junction barriers. ESTIMATED: the poses, the own clothes' colours, the reflective band, caps on two of three.
TABARD = [("down", "tabard"), ("folded", "tabard"), ("lean", "tabard")]

STATIC = [("down", "boiler"), ("down", "jacket"), ("folded", "boiler"), ("folded", "jacket"),
          ("lean", "boiler"), ("flag", "boiler"), ("flag", "jacket"), ("radio", "boiler")]


def static_set(rng, log, test=False):
    for k, (pose_k, style) in enumerate(STATIC[:2] if test else STATIC):
        rc.clear()
        sp = spec(k, rng)
        body, rig = rc.make_person(rng, sp)
        pose_static(rig, pose_k, rng)
        tint_marshal(rng, rig, style)
        hat = rng.random() < 0.7
        if hat:
            cap(rig, rng, rng.choice(CAPS))
        if pose_k == "flag":
            furled_flag(rig)
        radio(rig, "hand" if pose_k == "radio" else "chest")
        cam = stage((256, 512), 2.0)
        p = os.path.join(OUT, f"marshal_{k}.png")
        shoot(cam, p, 2.0, rng.uniform(-0.25, 0.25))
        log.append({"file": os.path.basename(p), "pose": pose_k, "style": style, "cap": hat, **{x: sp[x] for x in ("gender", "age", "eth")}})
        print("MARSHAL", k, pose_k, style, flush=True)


def tabard_set(rng, log, test=False):
    """The tabard marshals: as static_set, the style marshal_tabard (render_crowd.tint_clothes), files tabard_<k>.png."""
    for k, (pose_k, style) in enumerate(TABARD[:1] if test else TABARD):
        rc.clear()
        sp = spec(40 + k, rng)
        sp["age"] = max(sp["age"], 0.5)          # adults: at 0.35 the first figure read as a teenager beside the others
        body, rig = rc.make_person(rng, sp)
        pose_static(rig, pose_k, rng)
        tint_marshal(rng, rig, style)
        hat = k != 1
        if hat:
            cap(rig, rng, CAPS[(k + 1) % len(CAPS)])
        radio(rig, "chest")
        cam = stage((256, 512), 2.0)
        p = os.path.join(OUT, f"tabard_{k}.png")
        shoot(cam, p, 2.0, rng.uniform(-0.25, 0.25))
        log.append({"file": os.path.basename(p), "pose": pose_k, "style": style, "cap": hat, **{x: sp[x] for x in ("gender", "age", "eth")}})
        print("TABARD", k, pose_k, flush=True)


def wave_pose(rig, tau):
    """Right arm up, the flag swept over the head: the stick's angle from upright runs 38 deg to the figure's right and
    back to 34 deg over to its left once a loop. Returns the stick's foot (the hand) and its direction."""
    sw = math.sin(tau)
    th_u = math.radians(24 + 10 * sw)                  # upper arm from upright, towards the figure's right (-X)
    th_f = math.radians(6 + 26 * sw)                   # forearm
    th_s = math.radians(2 + 36 * sw)                   # stick
    d = lambda th, y=-0.12: (-math.sin(th), y, math.cos(th))      # noqa: E731
    rc.aim(rig, "upperarm_r", d(th_u, -0.10))
    rc.aim(rig, "lowerarm_r", d(th_f, -0.08))
    rc.aim(rig, "hand_r", d(th_s, -0.05))
    bpy.context.view_layer.update()
    h = bone(rig, "hand_r", "tail")
    return h, Vector(d(th_s, -0.06)).normalized(), math.cos(tau)


def cloth(obj_mesh, hoist0, hoist1, perp, depth, c, tau, L=0.62, nu=10, nv=6):
    """Move the flag mesh's grid: hoist along the stick (hoist0 low, hoist1 high), the fly out along `perp`, trailing
    the stick's motion (c = cos of the swing: +1 moving to the figure's right, so the cloth trails to its left) and
    hanging down the stick at the ends of the swing; a wave runs down the cloth in depth."""
    k = max(-1.0, min(1.0, c * 1.6))
    down = (hoist0 - hoist1).normalized()
    fly = (perp * k + down * (1.0 - abs(k)) * 0.9)
    fly = fly.normalized() if fly.length > 1e-6 else down
    vs = obj_mesh.vertices
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv
            base = hoist0.lerp(hoist1, v)
            sag = Vector((0, 0, -0.10 * u * u * (1.0 - 0.6 * abs(k))))
            wav = depth * (0.11 * u ** 1.1 * math.sin(2 * math.pi * (1.2 * u) - 2 * tau + 0.6 * v))
            wav2 = fly.cross(depth).normalized() * (0.04 * u * math.sin(2 * math.pi * 1.7 * u - 2 * tau))
            vs[j * (nu + 1) + i].co = base + fly * (L * u * (1 - 0.08 * abs(math.sin(2 * math.pi * u - tau)))) + sag + wav + wav2


def grid(nu=10, nv=6):
    me = bpy.data.meshes.new("flagcloth")
    verts = [(0, 0, 0)] * ((nu + 1) * (nv + 1))
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i)
             for j in range(nv) for i in range(nu)]
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("flagcloth", me)
    bpy.context.collection.objects.link(o)
    m = mat("flag_yellow", YELLOW, 0.7)
    m.use_backface_culling = False
    o.data.materials.append(m)
    sub = o.modifiers.new("smooth", "SUBSURF")
    sub.levels = sub.render_levels = 1
    return o


def wave_set(rng, log, test=False):
    n_c = 1 if test else 4
    for c in range(n_c):
        rc.clear()
        sp = spec(20 + c, rng)
        body, rig = rc.make_person(rng, sp)
        rc.pose(rig, "down", rng)
        style = "boiler" if c % 2 == 0 else "jacket"
        tint_marshal(rng, rig, style)
        if c != 3:
            cap(rig, rng, CAPS[c % len(CAPS)])
        radio(rig, "chest")
        # left hand on the hip or down (render_crowd pose 'down' already)
        cam = stage((512, 768), 3.0)
        turn = (-0.18, 0.12, 0.22, -0.08)[c]
        st_obj = None
        flag = grid()
        start = c * FRAMES // 4
        for f in range(FRAMES if not test else 4):
            tau = 2 * math.pi * ((f + start) % FRAMES) / FRAMES
            h, sd, cs = wave_pose(rig, tau)
            if st_obj is not None:
                bpy.data.objects.remove(st_obj, do_unlink=True)
            a, b = h - sd * 0.10, h + sd * 0.90
            st_obj = stick(a, b, 0.012)
            perp = Vector((sd.z, 0, -sd.x)).normalized()          # in the picture plane, square to the stick: +X side
            if perp.x < 0:
                perp = -perp
            depth = Vector((0, -1, 0))
            cloth(flag.data, b - sd * 0.50, b - sd * 0.02, perp, depth, cs, tau)
            flag.data.update()
            p = os.path.join(OUT, f"wave_{c}_{f:02d}.png")
            shoot(cam, p, 3.0, turn)
        log.append({"file": f"wave_{c}_NN.png", "style": style, "start_frame": start, "turn": turn,
                    **{x: sp[x] for x in ("gender", "age", "eth")}})
        print("WAVER", c, style, flush=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = random.Random(1313)
    test = "--test" in ARGS
    log = []
    if "--tabard" in ARGS:
        tabard_set(random.Random(4242), log, test)
        with open(os.path.join(OUT, "tabards.json"), "w") as f:
            json.dump(log, f, indent=1)
        return
    if "--wave" not in ARGS or "--static" in ARGS:
        static_set(rng, log, test)
    if "--static" not in ARGS or "--wave" in ARGS:
        wave_set(random.Random(2626), log, test)
    with open(os.path.join(OUT, "marshals.json"), "w") as f:
        json.dump(log, f, indent=1)


main()
