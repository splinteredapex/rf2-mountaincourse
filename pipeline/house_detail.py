"""Near-field detail on the road-facing side of the house types (near detail pass, 15 Dec 2026; Chris: "ruthless
pursuit of realism", every part on, each with its own switch so it can be dialled back after the fps run).

Called from house_types.house() for every house drawn within `house_types.near_m` (28 m) of the road edge, after the
shell, openings, sills, gutters and stacks. Everything goes into existing objects: the kind HouseTrim (atlas colours
of bld_wall, drawn to 250 m, one object per chunk pair as before) and the house's own Buildings / bld_window / bld_door
meshes; cars on drives go into the kind Parked in the crowd atlas (the race-day parked cars' material). No new
material or texture.

Parts (config/course.yaml scenery.house_types.extras; each `enabled` and `share`; the master `enabled: false` gives the
0.32 houses back exactly: nothing here draws from the house's own random stream, so turning it off changes nothing else):

  porch_glazed  a white uPVC porch with glass sides and a lean-to roof over the front door, on detached houses,
                bungalows, semis and cottages that have no porch of their own and a front garden (room_m).
                SEEN: Kirk Michael 23,400 L (2023 onboard: white glazed porch), 23,360 R (2025: gabled porch, already a
                type), Crosby 7,340-7,380 R (glazed porches on the semis). ESTIMATED: share 0.2, sizes.
  heads         a stone or painted lintel over each window of a stone or brick house without surrounds (depth over
                the opening). SEEN: Union Mills 4,240 L, Kirk Michael 23,280 R (dressed heads on rubble fronts).
  aerial        a TV aerial on a pole at the end of the ridge or on a stack (share 0.3). SEEN: aerials on ridges in the
                Crosby and Kirk Michael frames (2023 onboard 7,300, 23,240). ESTIMATED share.
  dish          a satellite dish on the upper front or end wall (share 0.12). SEEN: Union Mills 4,200 (the pub's end
                wall, 2023 onboard). ESTIMATED share.
  nameplate     a blank house name or number plate beside the door (share 0.6; no lettering). ESTIMATED.
  bins          one or two wheelie bins beside the front, never on the pavement (race day: the bins are in), only where
                the house has a front garden. SEEN colours: blue (Kirk Michael 23,240 L and 23,400 L, 2023), green
                (Union Mills 4,080 L), black (Crosby 7,460 R by the bus shelter); grey ESTIMATED. Share 0.2 ESTIMATED:
                about one near house in 8-10 shows one in the 2023 frames, few in the 2025 race-day film.
  planters      a pot or trough by the door (share 0.3). SEEN: Kirk Michael 23,320 R (white trough), Union Mills 4,200 L
                (planters at the pub). ESTIMATED share.
  cars          a car on the drive of a detached house, bungalow, semi or villa with room for it in front (share 0.35).
                SEEN: Kirk Michael 23,280 R (grey hatch on the drive), Crosby 7,340 R (white car on a drive).
                ESTIMATED share; the car model is the race-day parked car (crowds.vehicle).

Choices are seeded by the house's place (its front corner and x0), so a rebuild does not repaint a house.
"""
from __future__ import annotations

import math

import numpy as np

DEFAULTS = {
    "enabled": True,
    "porch_glazed": {"enabled": True, "share": 0.2, "room_m": 2.6},
    "heads": {"enabled": True},
    "aerial": {"enabled": True, "share": 0.3},
    "dish": {"enabled": True, "share": 0.12},
    "nameplate": {"enabled": True, "share": 0.6},
    "bins": {"enabled": True, "share": 0.2, "room_m": 2.5,
             "colours": {"seat_blue": 0.35, "sign_green": 0.25, "trim_black": 0.25, "steel_grey": 0.15}},
    "planters": {"enabled": True, "share": 0.3, "room_m": 2.0},
    "cars": {"enabled": True, "share": 0.35, "min_room_m": 6.8,
             "types": ["detached", "bungalow", "semi_half", "villa", "modern", "farmhouse"]},
}
PORCH_TYPES = ("detached", "bungalow", "semi_half", "cottage", "modern")
PLATE_LOOKS = ("frame_white", "trim_black", "plaque_bronze", "sill_stone", "frame_white")


def config(c):
    """The extras config merged over DEFAULTS (a part's dict over its default); None/True = defaults; False = off."""
    if c is False:
        return {"enabled": False}
    c = c if isinstance(c, dict) else {}
    out = {k: (dict(v, **(c.get(k) or {})) if isinstance(v, dict) else c.get(k, v)) for k, v in DEFAULTS.items()}
    for k, v in c.items():
        if k not in out:
            out[k] = v
    return out


def _on(xc, part):
    p = xc.get(part) or {}
    return bool(xc.get("enabled", True)) and bool(p.get("enabled", True))


def _rng(h, x0, salt):
    s = int(abs(h.o[0] * 41.0 + h.o[1] * 13.0 + x0 * 97.0) * 10 + salt * 7919) % 2 ** 32
    return np.random.default_rng(s)


def _pick(rng, weights):
    k = list(weights)
    p = np.asarray([float(weights[x]) for x in k])
    return k[int(rng.choice(len(k), p=p / p.sum()))]


def _octagon(h, xc, d, zc, r, look, tilt=0.25, n=8):
    """A disc facing the road (-d), tipped back by `tilt` (dish)."""
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        dz = r * math.sin(a)
        pts.append((xc + r * math.cos(a), d + tilt * dz, zc + dz))
    for k in range(n):
        h.flat(look, [(xc, d - 0.06, zc), pts[k], pts[(k + 1) % n]], (0, -1, 0.3))


def porch_glazed(h, xc, z0, ground, door_style, w=2.0, depth=1.3):
    """A white uPVC porch: a solid dwarf wall to 0.55 m, glass above to 2.2 m on three sides, the door in the front,
    a lean-to roof in lead grey with a white fascia."""
    a, b, zt = xc - w / 2, xc + w / 2, z0 + 2.25
    zg = min(ground, z0) - 0.3
    zd = z0 + 0.55
    k = "Buildings"
    # dwarf walls (white) and the frame (white) on the front and both sides
    h.box("frame_white", a, b, -depth, -depth + 0.08, zg, zd, kind=k, faces="ft")
    for x_, sg in ((a, -1), (b, 1)):
        h.box("frame_white", x_ - 0.04, x_ + 0.04, -depth, 0.0, zg, zd, kind=k, faces="lrt")
    # glass: sides, and the front either side of the door
    dx0, dx1 = xc - 0.45, xc + 0.45
    for x0_, x1_ in ((a + 0.05, dx0 - 0.05), (dx1 + 0.05, b - 0.05)):
        if x1_ - x0_ > 0.15:
            h.glass("casement_white", [(x0_, -depth - 0.01, zd), (x1_, -depth - 0.01, zd), (x1_, -depth - 0.01, zt),
                                       (x0_, -depth - 0.01, zt)], (0, -1, 0))
    for x_, sg in ((a, -1), (b, 1)):
        h.glass("casement_white", [(x_ + sg * 0.01, -0.05, zd), (x_ + sg * 0.01, -depth + 0.05, zd),
                                   (x_ + sg * 0.01, -depth + 0.05, zt), (x_ + sg * 0.01, -0.05, zt)], (sg, 0, 0))
    h.door(door_style, [(dx0, -depth - 0.02, z0), (dx1, -depth - 0.02, z0), (dx1, -depth - 0.02, z0 + 2.08),
                        (dx0, -depth - 0.02, z0 + 2.08)], (0, -1, 0))
    # frame posts at the front corners and either side of the door, and the head rail
    for x_ in (a, b, dx0, dx1):
        h.box("frame_white", x_ - 0.04, x_ + 0.04, -depth - 0.03, -depth + 0.03, zd, zt, kind=k, faces="flr")
    h.box("frame_white", a, b, -depth - 0.03, -depth + 0.03, zt, zt + 0.12, kind=k, faces="flrt")
    # lean-to roof
    h.roof("lead_grey", [(a - 0.08, -depth - 0.12, zt + 0.12), (b + 0.08, -depth - 0.12, zt + 0.12), (b + 0.08, 0, zt + 0.5),
                         (a - 0.08, 0, zt + 0.5)], (0, -0.3, 1))
    h.flat("trim_black", [(a - 0.08, -depth - 0.16, zt + 0.06), (b + 0.08, -depth - 0.16, zt + 0.06), (b + 0.08, -depth - 0.16, zt + 0.15),
                          (a - 0.08, -depth - 0.16, zt + 0.15)], (0, -1, 0))        # gutter
    for x_, sg in ((a - 0.08, -1), (b + 0.08, 1)):
        h.flat("frame_white", [(x_, -depth - 0.12, zt + 0.12), (x_, 0, zt + 0.5), (x_, 0, zt + 0.12)], (sg, 0, 0))


def wheelie_bin(h, x, d, z, look, turn=0.0):
    """A 240 l wheelie bin: body 0.58 x 0.72, 1.0 m, slightly wider at the top; a lid 4 cm proud; dark wheels."""
    w0, w1, dp, hh = 0.27, 0.29, 0.36, 0.98
    c, s = math.cos(turn), math.sin(turn)
    R = lambda u, v: (x + u * c - v * s, d + u * s + v * c)                     # noqa: E731
    bot = [R(-w0, -dp), R(w0, -dp), R(w0, dp), R(-w0, dp)]
    top = [R(-w1, -dp - 0.02), R(w1, -dp - 0.02), R(w1, dp + 0.02), R(-w1, dp + 0.02)]
    for k in range(4):
        a0, a1, t0, t1 = bot[k], bot[(k + 1) % 4], top[k], top[(k + 1) % 4]
        nx, nd = (a1[1] - a0[1]), -(a1[0] - a0[0])
        h.flat(look, [(a0[0], a0[1], z), (a1[0], a1[1], z), (t1[0], t1[1], z + hh), (t0[0], t0[1], z + hh)], (nx, nd, 0))
    lid = [R(-w1 - 0.02, -dp - 0.06), R(w1 + 0.02, -dp - 0.06), R(w1 + 0.02, dp + 0.04), R(-w1 - 0.02, dp + 0.04)]
    h.flat(look, [(p[0], p[1], z + hh + 0.05) for p in lid], (0, 0, 1))
    for k in range(4):
        a0, a1 = lid[k], lid[(k + 1) % 4]
        nx, nd = (a1[1] - a0[1]), -(a1[0] - a0[0])
        h.flat(look, [(a0[0], a0[1], z + hh), (a1[0], a1[1], z + hh), (a1[0], a1[1], z + hh + 0.05), (a0[0], a0[1], z + hh + 0.05)],
               (nx, nd, 0))
    for u in (-w0, w0):                             # the two wheels at the back (house side)
        p = R(u, dp + 0.02)
        h.flat("trim_black", [(p[0] - 0.02 * c, p[1] - 0.02 * s, z), (p[0] + 0.02 * c, p[1] + 0.02 * s, z),
                              (p[0] + 0.02 * c, p[1] + 0.02 * s, z + 0.2), (p[0] - 0.02 * c, p[1] - 0.02 * s, z + 0.2)], (s, -c, 0))


def _mound(h, x, d, z, rx, rd, hh, look):
    """A rounded shrub as a low four-sided pyramid on a short band (8 triangles)."""
    q = [(x - rx, d - rd), (x + rx, d - rd), (x + rx, d + rd), (x - rx, d + rd)]
    for k in range(4):
        a, b = q[k], q[(k + 1) % 4]
        nx, nd = (b[1] - a[1]), -(b[0] - a[0])
        h.flat(look, [(a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], z + hh * 0.45), (a[0], a[1], z + hh * 0.45)], (nx, nd, 0))
        h.flat(look, [(a[0], a[1], z + hh * 0.45), (b[0], b[1], z + hh * 0.45), (x, d, z + hh)], (nx, nd, 1.0))


def planter(h, x, d, z, rng):
    """A pot or a trough by the door with a shrub in it: pots in buff, black or stone, a few terracotta; troughs white
    (Kirk Michael 23,320 R). ESTIMATED sizes: pots 0.26-0.36 m across, 0.28-0.4 m tall."""
    if rng.random() < 0.65:
        r, hh = float(rng.uniform(0.13, 0.18)), float(rng.uniform(0.28, 0.4))
        look = str(rng.choice(["pot_buff", "trim_black", "sill_stone", "pot_terracotta"], p=[0.35, 0.3, 0.2, 0.15]))
        rb = r * 0.75                                # tapered: narrower at the foot
        for (a0, a1), nrm in ((((-1, -1), (1, -1)), (0, -1)), (((1, -1), (1, 1)), (1, 0)), (((1, 1), (-1, 1)), (0, 1)),
                              (((-1, 1), (-1, -1)), (-1, 0))):
            h.flat(look, [(x + a0[0] * rb, d + a0[1] * rb, z), (x + a1[0] * rb, d + a1[1] * rb, z),
                          (x + a1[0] * r, d + a1[1] * r, z + hh), (x + a0[0] * r, d + a0[1] * r, z + hh)], (nrm[0], nrm[1], 0))
        _mound(h, x, d, z + hh - 0.03, r * 1.1, r * 1.1, float(rng.uniform(0.25, 0.5)), "score_green")
    else:
        L, hh = float(rng.uniform(0.6, 0.9)), 0.3
        h.box("frame_white", x - L / 2, x + L / 2, d - 0.15, d + 0.15, z, z + hh, faces="fblr")
        _mound(h, x, d, z + hh - 0.03, L / 2, 0.16, 0.3, "score_green")


def aerial(h, x, d, z0, rng):
    """A TV aerial: a mast 1.6-2.2 m with a boom and five short elements (thin boxes in steel grey)."""
    top = z0 + float(rng.uniform(1.6, 2.2))
    h.box("steel_grey", x - 0.025, x + 0.025, d - 0.025, d + 0.025, z0, top, faces="fblr")
    ang = float(rng.uniform(-0.6, 0.6))
    ca, sa = math.cos(ang), math.sin(ang)
    zb = top - 0.12
    L = 1.1
    h.flat("steel_grey", [(x - sa * 0.0, d, zb), (x - sa * L, d - ca * L, zb), (x - sa * L, d - ca * L, zb + 0.04),
                          (x, d, zb + 0.04)], (ca, -sa, 0))
    for k in range(5):
        t = 0.15 + k * 0.22
        cx, cd = x - sa * t, d - ca * t
        e = 0.28 - k * 0.03
        h.flat("steel_grey", [(cx - ca * e, cd + sa * e, zb + 0.01), (cx + ca * e, cd - sa * e, zb + 0.01),
                              (cx + ca * e, cd - sa * e, zb + 0.035), (cx - ca * e, cd + sa * e, zb + 0.035)], (sa, ca, 0))


def car(h, x, d, z, rng):
    """A car on the drive, nose to the house (crowds.vehicle in the crowd atlas, kind Parked)."""
    import crowds
    name = str(rng.choice(["hatch", "hatch", "saloon", "estate", "suv"]))
    tint = crowds.BODY_TINTS[int(rng.integers(len(crowds.BODY_TINTS)))]
    q = h.xy(x, d)
    fwd = np.asarray(h.inw, float)[:2]
    fwd = -fwd / np.linalg.norm(fwd)                 # nose at -fwd: nose towards the house
    crowds.vehicle(h.lay.mesh("Parked", crowds.MAT, h.c[0], h.c[1]), h.P, float(q[0]), float(q[1]), z - 0.04, fwd, name, tint)
    return crowds.VEHICLES[name][0]


def extras(h, typ, x0, x1, D, zf, zb, eave, zr, door_x, looks, opts, done, stacks=()):
    """The parts above for one house (or one house of a terrace) on x0..x1. done: its front openings (front_wall)."""
    xc = getattr(h, "xc", None)
    if not h.near or xc is None or not xc.get("enabled", True):
        return
    st = h.stats
    room = float(getattr(h, "room", None) or opts.get("room", 3.0))     # front wall to the road edge
    w = x1 - x0
    gz = getattr(h, "gz", None)
    ground = (lambda x, d: gz(x, d)) if gz is not None else (lambda x, d: float(opts.get("ground", zf)))
    mirror = bool(opts.get("mirror"))
    porch = opts.get("porch")
    stone = looks["wall"].startswith(("stone", "sandstone", "brick"))
    # the end of the front away from the door (bins, car)
    far_x = None
    if door_x is not None:
        far_x = x1 - 0.9 if (door_x - x0) < w / 2 else x0 + 0.9
    else:
        far_x = x0 + 0.9 if mirror else x1 - 0.9

    # ---- glazed porch
    if _on(xc, "porch_glazed") and door_x is not None and porch is None and typ in PORCH_TYPES \
            and room >= float(xc["porch_glazed"]["room_m"]) and w >= 4.5:
        r = _rng(h, x0, 1)
        if r.random() < float(xc["porch_glazed"]["share"]):
            porch_glazed(h, door_x, zf, ground(door_x, -0.8), looks["door"], w=float(r.uniform(1.8, 2.3)),
                         depth=float(min(r.uniform(1.1, 1.5), room - 1.2)))
            porch = "glazed"
            st["porch_glazed"] = st.get("porch_glazed", 0) + 1

    # ---- window heads on stone and brick fronts without surrounds
    if _on(xc, "heads") and stone and not opts.get("surrounds"):
        for o in done:
            if o["what"] == "win" and o.get("first", True):
                last = o
                if not o.get("last", True):          # a two-light window: one head over both
                    last = next((p for p in done if p is not o and p["what"] == "win" and abs(p["z0"] - o["z0"]) < 1e-6
                                 and p["x0"] > o["x0"] and p.get("last", True)), o)
                a_, b_, z1 = o["x0"] - 0.1, last["x1"] + 0.1, o["z1"]
                h.box(looks["trim"], a_, b_, -0.03, 0.0, z1, z1 + 0.18, faces="flrt")
                st["heads"] = st.get("heads", 0) + 1

    # ---- nameplate or number by the door
    if _on(xc, "nameplate") and door_x is not None and porch is None:
        r = _rng(h, x0, 2)
        if r.random() < float(xc["nameplate"]["share"]):
            side = 1 if r.random() < 0.5 else -1
            px = door_x + side * 0.78
            if x0 + 0.2 < px < x1 - 0.2:
                lk = PLATE_LOOKS[int(r.integers(len(PLATE_LOOKS)))]
                pz = zf + float(r.uniform(1.35, 1.65))
                pw, ph = (0.36, 0.14) if r.random() < 0.6 else (0.18, 0.18)
                h.box(lk, px - pw / 2, px + pw / 2, -0.025, 0.0, pz, pz + ph, faces="flrtu")
                st["nameplate"] = st.get("nameplate", 0) + 1

    # ---- aerial on a stack or the ridge end; dish on the upper wall
    r = _rng(h, x0, 3)
    if _on(xc, "aerial") and zr is not None and r.random() < float(xc["aerial"]["share"]):
        if stacks:
            sx, sz = stacks[0]
            aerial(h, sx + 0.25, D / 2 + 0.2, sz, r)
        else:
            aerial(h, x0 + w * (0.2 if mirror else 0.8), D / 2, zr - 0.05, r)
        st["aerial"] = st.get("aerial", 0) + 1
    if _on(xc, "dish") and r.random() < float(xc["dish"]["share"]) and eave - zf > 3.2:
        dx = x0 + 0.55 if r.random() < 0.5 else x1 - 0.55
        dz = eave - float(r.uniform(0.6, 1.1))
        rr_ = float(r.uniform(0.26, 0.34))
        h.box("steel_grey", dx - 0.03, dx + 0.03, -0.3, 0.0, dz - 0.03, dz + 0.03, faces="flrtu")
        _octagon(h, dx, -0.32, dz + 0.05, rr_, "score_white" if r.random() < 0.7 else "steel_grey")
        st["dish"] = st.get("dish", 0) + 1

    # ---- planters by the door
    if _on(xc, "planters") and door_x is not None and room >= float(xc["planters"]["room_m"]):
        r = _rng(h, x0, 4)
        if r.random() < float(xc["planters"]["share"]):
            dp = -(1.65 if porch == "glazed" else 0.45)
            for side in ((-1, 1) if r.random() < 0.35 else ((1,) if r.random() < 0.5 else (-1,))):
                px = door_x + side * (1.3 if porch == "glazed" else 0.85)
                if x0 + 0.3 < px < x1 - 0.3:
                    planter(h, px, dp, ground(px, dp) - 0.02, r)
                    st["planters"] = st.get("planters", 0) + 1

    # ---- wheelie bins beside the front, in the garden
    if _on(xc, "bins") and room >= float(xc["bins"]["room_m"]):
        r = _rng(h, x0, 5)
        if r.random() < float(xc["bins"]["share"]):
            n = 2 if r.random() < 0.4 else 1
            for k in range(n):
                bx = far_x + (k * 0.7 if far_x < (x0 + x1) / 2 else -k * 0.7)
                if not (x0 + 0.3 < bx < x1 - 0.3):
                    continue
                look = _pick(r, xc["bins"]["colours"])
                wheelie_bin(h, bx, -0.6, ground(bx, -0.6) - 0.02, look, turn=float(r.uniform(-0.15, 0.15)))
                st["bins"] = st.get("bins", 0) + 1

    # ---- a car on the drive
    cc = xc.get("cars") or {}
    if _on(xc, "cars") and typ in cc.get("types", ()) and room >= float(cc["min_room_m"]) and w >= 5.0:
        r = _rng(h, x0, 6)
        if r.random() < float(cc["share"]):
            cx = (x1 - 1.4) if (door_x is None or door_x - x0 < w / 2) else (x0 + 1.4)
            dcar = -(1.2 + 2.4)                       # nose 1.2 m off the front wall, about 4.8 m long
            if porch == "glazed" and door_x is not None and abs(cx - door_x) < 2.4:
                return
            car(h, cx, dcar, ground(cx, dcar), r)
            st["cars"] = st.get("cars", 0) + 1
