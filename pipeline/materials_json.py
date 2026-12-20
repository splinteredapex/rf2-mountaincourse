"""PBR material files (rFactor 2 `Assets\\Materials\\<NAME>.json`) and their maps, v16a.

The game reads one JSON per material from the folder the .scn names in MaterialPath and uses it in
place of the GMT's own material (matched by the material name). The layout of the file (ten top-level
keys, texture slots, preprocessor switches) is the game's format, described in
docs/reviews/review-v15.md section 4.3; every value here is ours, from config/materials.yaml `pbr:`.

Called by pipeline/textures.py after the old maps are written:
    build/lap/textures/smc_*.dds     PBR maps (copied to MAPs by windows/export_gmt.py with the rest)
    build/lap/materials/<name>.json  one per PBR material (copied to Assets/Materials by build_mod.py)

L2IBLROAD for the road (v16a); L2IBLSTANDARD and L2IBLSTANDARDBLEND for the scenery (v16r, the look
pass: config/materials.yaml `pbr.scenery`, docs/pbr-materials.md):
    cut-out leaf atlases (veg_*)  L2IBLSTANDARD, alpha-tested albedo (_Alba), leaf translucency
    `bump` materials (hedge, bark) L2IBLSTANDARD, everything on UV_A (the grain scale)
    `two_stage` materials (ground, walls, roofs) L2IBLSTANDARDBLEND: grain albedo on UV_B, the 32-256 m
        macro as an Overlay map (_Ova, mid-grey = no change) on UV_A, as stock blends its verges
Every slot always names a real file, so a switch turned off in config (or live in the game's
Material Editor) never leaves a missing texture.

Load crash of 0.18.0 / 0.19.1 (13 Dec): the game's fatal error came while it loaded the first scenery albedo,
smc_water_Alb, a BC1_UNORM_SRGB (DXGI 72) DDS; the road's albedos are BC3_UNORM_SRGB (DXGI 78) and load. The opaque
_Alb maps are now written as BC3 sRGB (config/materials.yaml pbr.scenery.albedo_format; pipeline/textures.py put).

UV sets as export_gmt.py writes them for road materials (OBJ u = 0..1 across, v = metres along):
    UV_A = UV_C  (1, 1/512): across x one 512 m macro tile    -> overlay, road details, groove, wet mask
    UV_B = UV_D  (7/tile, 1/tile): the grain                    -> albedo + roughness, normal, AO/specular
so every UV_Scale in the file is 1, except the world-planar marble/dust mask.
"""
import json
from pathlib import Path

import numpy as np

import texgen

STD_FLAGS = ["CUBETF_AUTOMIPMAP", "CUBETF_TRILINEAR", "CUBETF_OWNEDBYMATERIAL", "CUBETF_NOZBUFFERREQUIRED"]
MAT_FLAGS = ["CUBEMAT_SPECULAR", "CUBEMAT_AMBIENTMAT", "CUBEMAT_DIFFUSEMAT", "CUBEMAT_SPECLARDIR",
             "CUBEMAT_EMISSIVMAT", "CUBEMAT_EMISSIVDIR"]

# map key in config -> (slot, preprocessor switch, UV switch, stage, channel)
ROAD_SLOTS = {
    "albedo":   ("albedoMap",         "ALBEDOROUGHMAP", "ALBEDOROUGHUV",    "CUBETST_DIFFUSEMAP", 0),
    "overlay":  ("overlayMap",        "OVERLAYMAP",     "OVERLAYUV",        "CUBETST_BUMPMAP", 1),
    "groove":   ("grooveMap",         "GROOVEMASK",     "GROOVEUV",         "CUBETST_BUMPMAP", 2),
    "details":  ("roadDetailsMap",    "ROADDETAILSMAP", "ROADDETAILSUV",    "CUBETST_BUMPMAP", 3),
    "marble":   ("marbleDustMaskMap", "MARBLEDUSTMASK", "MARBLEDUSTMASKUV", "CUBETST_BUMPMAP", 4),
    "aospec":   ("aoSpecularMap",     "AOSPECMAP",      "AOSPECUV",         "CUBETST_BUMPMAP", 5),
    "normal":   ("normalMap",         "NORMALMAP",      "NORMALUV",         "CUBETST_BUMPMAP", 6),
    "wet":      ("blendWetMaskMap",   "BLENDWETMASK",   "BLENDWETUV",       "CUBETST_BUMPMAP", 0),
}
ROAD_UV = {"albedo": "UV_B", "overlay": "UV_A", "groove": "UV_C", "details": "UV_C", "marble": "WorldPlanar",
           "aospec": "UV_B", "normal": "UV_B", "wet": "UV_C"}
# effects the shader computes on top of the maps (Real Road rubber and marbles, dust, rain)
ROAD_EFFECTS = ("RRGROOVE", "RRMARBLES", "DUSTEFFECTS", "WETEFFECTS", "PUDDLESPLASH")


def on(b):
    return "@Null" if b else "@Undef"


# VERTEXCOLOR is a mode, not an on/off switch: the game's shader cache (ModDev/UserData/Log/Shaders/dynamic.cache) lists
# @Undef, AlbedoMultiply, AlbedoOverlay, AlbedoMultiply_MaskAlbA, AlbedoOverlay_MaskAlbA and AoMultiply for it (SEEN,
# 18 Dec, T-053). Up to 0.36.0 we wrote "@Null", and the game drew no vertex colour on any IBL scenery material (SEEN in
# the 17 Dec stills beside renders with and without it). That AlbedoMultiply cures it is ESTIMATED until seen in the game.
VCOL_MODES = ("AlbedoMultiply", "AlbedoOverlay", "AlbedoMultiply_MaskAlbA", "AlbedoOverlay_MaskAlbA", "AoMultiply", "@Null")


def vcol_flag(vcol, P=None, m=None):
    """The VERTEXCOLOR flag of an IBL scenery material: "@Undef" when it draws none, else the mode from the material's
    own `vertex_colour_mode` or pbr.scenery.vertex_colour_mode ("@Null" = as written up to 0.36.0)."""
    if not vcol:
        return "@Undef"
    mode = (m or {}).get("vertex_colour_mode") or (P or {}).get("vertex_colour_mode") or "AlbedoMultiply"
    if mode not in VCOL_MODES:
        raise ValueError(f"vertex_colour_mode {mode!r}: not one of {VCOL_MODES}")
    return mode


def slot(name, texture, stage="CUBETST_BUMPMAP", channel=0, flags=None, mips=-1, runtime=False):
    return {"AnisoLevel": 0, "ChromaColor": 0, "Flags": list(flags or STD_FLAGS), "FrameCount": 1,
            "MipBias": 0, "MipLevels": mips, "Name": name, "ShaderPass": 0, "ShadowMipBias": 0,
            "StageType": stage, "TexChannel": channel, "Texture": texture,
            "hasDefault": not runtime, "inactive": False, "runtime": runtime}


def standard_info():
    """Legacy block every file carries; the IBL shaders do not use it (neutral values)."""
    fres = {"Exp": 4, "Max": 1, "Min": 0}
    return {"ambientColour": [1, 1, 1, 1], "blendPercent": 0, "bumpScale": 1, "cubeMapFresnel": dict(fres),
            "diffuseColour": [1, 1, 1, 1], "emissiveColour": [0, 0, 0, 1], "refEnhance": 0,
            "specFresnel": dict(fres), "specPower": 1, "specularColour": [1, 1, 1, 1]}


def road_json(name, tex, P):
    """L2IBLROAD material `name`; tex = map key -> texture file name (no extension); P = cfg pbr.road."""
    maps = set(P.get("maps", ROAD_SLOTS))
    fx = set(P.get("effects", ROAD_EFFECTS))
    adj = P.get("adjust", {})
    pf = {}
    textures = []
    for key, (sname, sw, uvsw, stage, ch) in ROAD_SLOTS.items():
        pf[sw] = on(key in maps)
        pf[uvsw] = ROAD_UV[key]
        textures.append(slot(sname, tex[key], stage, ch))
    pf["ROUGHNESSALBEDOALPHA"] = on("albedo" in maps)
    pf["USEOVERLAYMASK"] = on("overlay" in maps and "wet" in maps)
    pf["ROADDETAILSFROMUV"] = "@Undef"
    for e in ROAD_EFFECTS:
        pf[e] = on(e in fx)
    # the three the game fills at run time; raindrops before the wet mask, as the game writes them
    run = dict(flags=["CUBETF_OWNEDBYMATERIAL"], mips=1, runtime=True)
    textures.insert(7, slot("raindropTexture", "", "CUBETST_RAINDROPMAP_STATIC", **run))
    textures[8]["Flags"], textures[8]["MipLevels"] = ["CUBETF_OWNEDBYMATERIAL"], 1
    textures.append(slot("planarMapper", "", "CUBETST_DEFAULT", **run))
    textures.append(slot("sBlurredRefTexture", "", "CUBETST_DEFAULT", **run))
    wp = float(P.get("marble_tile_m", 4.0))
    cb = {
        "Material_Adjust": {"AlbedoTint": list(adj.get("albedo_tint", [1, 1, 1])) + [1],
                            "NormalIntensity": float(adj.get("normal", 1.0)),
                            "NormalShadowInfluence": float(adj.get("normal_shadow", 0.5)),
                            "Roughness": float(adj.get("roughness", 0.5)),
                            "Specular": float(adj.get("specular", 1.0))},
        "No_Overlay_Base": {"AO": 1, "Roughness": float(P.get("no_overlay_roughness", 0.7)), "Specular": 1},
        "Dust": dict(P["dust"], Albedo=list(P["dust"]["Albedo"]) + [1]),
        "Groove": dict(P["groove"], Albedo=list(P["groove"]["Albedo"]) + [1]),
        "Marbles": dict(P["marbles"], Albedo=list(P["marbles"]["Albedo"]) + [1]),
        "UV_Scale": {"Albedo": [1, 1], "BlendWet": [1, 1], "Groove": [1, 1], "MarbleDust": [1 / wp, 1 / wp],
                     "Normal": [1, 1], "Overlay": [1, 1], "RoadDetails": [1, 1], "aoSpec": [1, 1]},
    }
    return {"dstBlend": "CUBEAB_ZERO", "flags": list(MAT_FLAGS), "name": name,
            "parameters": {"StandardInfo": standard_info(), "cbParameters": cb},
            "preprocessorFlags": dict(sorted(pf.items())), "refName": "", "shader": "L2IBLROAD",
            "sortOffset": 0, "srcBlend": "CUBEAB_ONE", "textures": textures}


# ----------------------------------------------------------------------------- maps
def _resize(a, shape):
    """Box-average a (H, W[, C]) array down to shape (integer factors)."""
    h, w = a.shape[:2]
    H, W = shape
    a = a[:H * (h // H), :W * (w // W)]
    return a.reshape(H, h // H, W, w // W, *a.shape[2:]).mean(axis=(1, 3))


def road_detail_maps(put, P, period):
    """Shared road maps, across x along on UV_C (u 0..1 across, v 0..1 per 512 m):
    smc_road_Rdt  R dust at the edges, G everyday wheel tracks (two per lane), B wear, A low spots (puddles)
    smc_road_Gr   groove allowance (R, G), all on: the game's Real Road builds the rubber where cars drive
    smc_road_Bwm  R overlay mask (on), G wet mask (wetter at the edges and in low spots)
    smc_road_Mdm  marble and dust mask, world-planar
    Estimated, not measured: positions from a 7 m two-lane road; check against the onboard films."""
    W, H = 64, 1024                               # 11 cm across, 0.5 m along
    rng = np.random.default_rng(16001)
    u = (np.arange(W) + 0.5) / W
    edge = np.minimum(u, 1 - u)
    dust = np.clip(1 - edge / float(P.get("dust_edge", 0.09)), 0, 1)
    tracks = np.zeros(W)
    for c in P.get("wheel_tracks_u", [0.114, 0.371, 0.629, 0.886]):
        tracks += np.exp(-0.5 * ((u - c) / float(P.get("wheel_track_sd_u", 0.03))) ** 2)
    tracks = np.clip(tracks, 0, 1)
    along = texgen.noise((H, W), (7.0, period), rng, f_hi=0.2, beta=2.0)
    along = (along - along.min()) / (np.ptp(along) + 1e-9)
    wear = np.clip(0.25 + 0.5 * along, 0, 1)
    low = texgen.noise((H, W), (7.0, period), rng, f_lo=0.02, f_hi=1.0, beta=2.5)
    puddle = np.clip((low - 1.2) / 1.5, 0, 1) * (0.4 + 0.6 * dust[None, :])
    gt = float(P.get("wheel_track_strength", 0.6))
    rdt = np.dstack([np.broadcast_to(dust, (H, W)), np.broadcast_to(tracks * gt, (H, W)) * (0.8 + 0.4 * along),
                     wear, puddle])
    put("smc_road_Rdt.dds", np.clip(rdt, 0, 1))
    put("smc_road_Gr.dds", np.ones((4, W, 4)))
    wet = np.clip(0.55 + 0.35 * dust[None, :] + 0.4 * puddle, 0, 1)
    put("smc_road_Bwm.dds", np.dstack([np.ones((H, W)), wet, np.zeros((H, W)), np.ones((H, W))]))
    m = texgen.noise((256, 256), (4.0, 4.0), rng, f_hi=8.0, beta=2.0)
    m = np.clip(0.5 + 0.2 * m, 0, 1)
    put("smc_road_Mdm.dds", np.dstack([m, m[::-1], np.zeros_like(m), np.ones_like(m)]))
    return {"details": "smc_road_Rdt", "groove": "smc_road_Gr", "wet": "smc_road_Bwm", "marble": "smc_road_Mdm"}


def grain_maps(put, dname, rgb_d, rough_d, height, target, P):
    """Per grain: smc_<detail>_Albr (colour x the material's colour, roughness in alpha) and
    smc_<detail>_Aos (R specular, G ambient occlusion from the grain's relief).
    The colour is per material (the target colour differs), so the file carries the material name."""
    lo, hi = P.get("roughness_range", [0.55, 0.92])
    r = lo + (hi - lo) * np.clip(rough_d, 0, 1)
    alb = np.dstack([np.clip(rgb_d * target, 0, 1), r])
    if GRAIN_AO.get(dname) is not None:   # a CC0 scan's own AO (the share not baked into its grain)
        ao = np.clip(GRAIN_AO[dname], float(P.get("ao_min", 0.55)), 1)
        cap = int(P.get("aos_max", 1024))
        while ao.shape[0] > cap:
            ao = _resize(ao, (ao.shape[0] // 2, ao.shape[1] // 2))
    elif height is not None:
        h = height - texgen.blur(height, 6)
        ao = np.clip(1 + h / (4 * h.std() + 1e-9), 0.55, 1)
    else:
        ao = np.ones(rgb_d.shape[:2])
    spec = np.full_like(ao, float(P.get("specular_map", 0.5)))
    put(f"smc_{dname}_Aos.dds", np.dstack([spec, ao, np.zeros_like(ao), np.ones_like(ao)]))
    return alb


def grain_mottle(shape, M, period=512.0, width_m=7.0):
    """T-040 (Chris, 17 Dec: the tarmac grain "a little repetitive on the eyes, especially with HDR off"): a soft,
    non-repeating brightness mottle laid over the 2 m grain through the road overlay (UV_A: 512 m along), so no two
    2 m grain tiles on a stretch look the same. M = pbr.road.grain_mottle {strength: std as a share of the level,
    wavelength_m: [shortest, longest]}; None or strength 0 = ones (the overlay of 0.36.0). One fixed seed for every
    road material, so the mottle runs on unbroken where one road material meets the next. Mean 1 (tone unchanged).
    ESTIMATED: strength and wavelengths, chosen against offline renders, not measured on the real road."""
    M = M or {}
    k = float(M.get("strength", 0.0))
    if k <= 0:
        return np.ones(shape)
    lo_m, hi_m = M.get("wavelength_m", [0.7, 8.0])
    n = texgen.noise(shape, (width_m, period), np.random.default_rng(4040), f_lo=1.0 / float(hi_m),
                     f_hi=1.0 / float(lo_m), beta=1.0)
    m = np.clip(1.0 + k * n, 1.0 - 3 * k, 1.0 + 3 * k)
    return m / m.mean()


def write_road(name, put, tex_dir, spec, grain, macro, rough_m, target, P, period, shared, albedo_of=None):
    """Maps and JSON for one road material. grain = (rgb_d, rough_d, normal, tile, src, height).
    albedo_of: the material whose albedo this one shares (same colour and grain; config `maps_of`): its
    smc_<albedo_of>_Albr is written (the same bytes whichever of the two is built) and named in the JSON."""
    rgb_d, rough_d, nm, dtile, src, height = grain
    dname = spec["detail"]
    aname = albedo_of or name
    put(f"smc_{aname}_Albr.dds", grain_maps(put, dname, rgb_d, rough_d, height, target, P))
    # overlay: the 512 m macro (wear, repairs, joints) as colour around mid-grey, roughness change in alpha
    ov = _resize(macro, (2048, 64)) if macro.shape[0] >= 2048 else macro
    ov = 0.5 * ov / ov.reshape(-1, 3).mean(0)
    ov = ov * grain_mottle(ov.shape[:2], P.get("grain_mottle"), period)[..., None]
    rm = _resize(rough_m, ov.shape[:2]) if rough_m.shape != ov.shape[:2] else rough_m
    ova = np.clip(0.5 + float(P.get("overlay_rough", 0.5)) * (rm - rm.mean()), 0, 1)
    put(f"smc_{name}_Ova.dds", np.clip(np.dstack([ov, ova]), 0, 1))
    tex = dict(shared, albedo=f"smc_{aname}_Albr", overlay=f"smc_{name}_Ova", aospec=f"smc_{dname}_Aos",
               normal=f"n_{dname}")
    return road_json(name, tex, P)


# ----------------------------------------------------------------------------- scenery (v16r)
# Slot layout of the game's two standard IBL shaders (structure as in docs/pbr-materials.md).
# map key -> (slot, stage, channel)
STD_SLOTS = [("albedo", "albedoMap", "CUBETST_DIFFUSEMAP", 0), ("aospec", "aoSpecularMap", "CUBETST_BUMPMAP", 2),
             ("mr", "metalRoughMap", "CUBETST_BUMPMAP", 3), ("normal", "normalMap", "CUBETST_BUMPMAP", 4)]
BLEND_SLOTS = [("albedo", "albedoMap", "CUBETST_DIFFUSEMAP", 0), ("overlay", "albedoAltMap", "CUBETST_BUMPMAP", 1),
               ("aospec", "aoSpecularMap", "CUBETST_BUMPMAP", 2), ("mr", "metalRoughMap", "CUBETST_BUMPMAP", 3),
               ("normal", "normalMap", "CUBETST_BUMPMAP", 5)]


def scenery_group_of(PS):
    """config/materials.yaml pbr.scenery -> {material: its stage group} (group_members; docs/lighting-test.md). A material
    under `materials` that no group names is in group "other". Used by pipeline/textures.py (which materials go on IBL)
    and windows/ibl_switch.py (flipping an installed package back to legacy by group)."""
    out = {}
    for g, names in ((PS or {}).get("group_members") or {}).items():
        for n in names or []:
            out[n] = g
    for n in ((PS or {}).get("materials") or {}):
        out.setdefault(n, "other")
    return out


def scenery_group_on(group, PS):
    """Whether stage group `group` is on (pbr.scenery.groups; missing or [all] = every group)."""
    gs = (PS or {}).get("groups")
    if gs is None:
        return True
    gs = [gs] if isinstance(gs, str) else list(gs)
    return "all" in gs or group in gs


def _adjust(adj, m):
    """Material_Adjust: 0.5 metallic/roughness and 1 elsewhere leave the maps as they are."""
    g = lambda k, d: float(m.get(k, adj.get(k, d)))
    return {"AlbedoTint": list(m.get("albedo_tint", adj.get("albedo_tint", [1, 1, 1]))) + [1], "IOR": 1.5,
            "Metallic": g("metallic", 0.5), "NormalIntensity": g("normal", 1.0),
            "NormalShadowInfluence": g("normal_shadow", 0.5), "Roughness": g("roughness_adjust", 0.5),
            "Specular": g("specular", 1.0)}


# Stock slot layout (Loch Drummond's 30 L2IBLSTANDARD and 12 L2IBLSTANDARDBLEND files, read 14 Dec): the texture list is
# positional, one entry per shader sampler, and a sampler with no map is written as an inactive placeholder named
# ":<position>" (Flags null, no texture). STANDARD files hold 4-6 entries (ARMCOA: the four maps then :5, :6), BLEND
# files always 9 (the five maps then :6, :7, :8 NONTEXTUREDMAP, :9). The road's L2IBLROAD file has always carried its
# stock count of 11 (and loads); the scenery files up to 0.19.1 carried 4 (STANDARD) and 5 (BLEND).
# config/materials.yaml pbr.scenery.stock_slots (default on) pads ours to the stock count.
STOCK_PAD = {"L2IBLSTANDARD": ("CUBETST_BUMPMAP", "CUBETST_BUMPMAP"),
             "L2IBLSTANDARDBLEND": ("CUBETST_BUMPMAP", "CUBETST_BUMPMAP", "CUBETST_NONTEXTUREDMAP", "CUBETST_BUMPMAP")}
STOCK_COUNT = {"L2IBLSTANDARD": 6, "L2IBLSTANDARDBLEND": 9}


def placeholder(pos, stage="CUBETST_BUMPMAP"):
    """An unused sampler as stock writes it: inactive, no texture, named by its 1-based position."""
    return {"AnisoLevel": 0, "ChromaColor": 0, "Flags": None, "FrameCount": 1, "MipBias": 0, "MipLevels": 1,
            "Name": f":{pos}", "ShaderPass": 0, "ShadowMipBias": 0, "StageType": stage, "TexChannel": 0,
            "Texture": "", "hasDefault": False, "inactive": True, "runtime": False}


def pad_slots(shader, textures):
    """Pad a scenery file's texture list to the stock count with placeholders (pbr.scenery.stock_slots)."""
    want = STOCK_COUNT.get(shader, len(textures))
    stages = STOCK_PAD.get(shader, ())
    out = list(textures)
    while len(out) < want:
        k = len(out) - (want - len(stages))
        out.append(placeholder(len(out) + 1, stages[k] if 0 <= k < len(stages) else "CUBETST_BUMPMAP"))
    return out


def _doc(name, shader, pf, cb, textures, P=None):
    if (P or {}).get("stock_slots", True):
        textures = pad_slots(shader, textures)
    return {"dstBlend": "CUBEAB_ZERO", "flags": list(MAT_FLAGS), "name": name,
            "parameters": {"StandardInfo": standard_info(), "cbParameters": cb},
            "preprocessorFlags": dict(sorted(pf.items())), "refName": "", "shader": shader,
            "sortOffset": 0, "srcBlend": "CUBEAB_ONE", "textures": textures}


def standard_json(name, tex, P, m, uv="UV_A", cutout=False, translucent=False, vcol=False, albedo_uv=None):
    """L2IBLSTANDARD: albedo (+ alpha cut-out), AO/specular, metal/rough, normal, all on one UV set (albedo_uv: the
    albedo on its own set, T-115 round 2; None = `uv`)."""
    pf = {"ALBEDOMAP": "@Null", "ALBEDOUV": albedo_uv or uv, "AOSPECMAP": "@Null", "AOSPECUV": uv, "BILLBOARD": "@Undef",
          "DETAILALBEDO": "@Null", "DETAILAO": "@Undef", "DETAILMAP": "@Undef", "DETAILMETALLIC": "@Null",
          "DETAILNORMAL": "@Undef", "DETAILROUGHNESS": "@Null", "DETAILSPEC": "@Undef", "DETAILUV": "UV_B",
          "EMISSIVEMAP": "@Undef", "EMISSIVEMODE": "@Undef", "EMISSIVEUV": "UV_C", "METALLICROUGHNESSMAP": "@Null",
          "METALROUGHUV": uv, "NORMALMAP": "@Null", "NORMALUV": uv, "RETROREFLECTOR": "@Undef",
          "TRANSLUCENCY": on(translucent), "TRANSLUCENCYALBEDO": on(translucent), "VERTEXALPHA": "@Undef",
          "VERTEXCOLOR": vcol_flag(vcol, P, m)}
    textures = []
    for key, sname, stage, ch in STD_SLOTS:
        fl = list(STD_FLAGS)
        if key == "albedo" and cutout:   # the alpha test: stock marks its cut-out albedo maps CHROMAKEY
            fl.insert(2, "CUBETF_CHROMAKEY")
        textures.append(slot(sname, tex[key], stage, ch, fl))
    cb = {"Material_Adjust": _adjust(P.get("adjust", {}), m),
          "UV_Scale": {"Albedo": [1, 1], "MetalRough": [1, 1], "Normal": [1, 1], "aoSpec": [1, 1]}}
    if translucent:
        t = m.get("translucency", P.get("translucency", {}))
        cb["Translucency"] = {"Power": float(t.get("power", 2)), "Scale": float(t.get("scale", 1))}
    return _doc(name, "L2IBLSTANDARD", pf, cb, textures, P)


def blend_json(name, tex, P, m, vcol=False):
    """L2IBLSTANDARDBLEND: the grain (albedo, AO/spec, metal/rough, normal) on UV_B times the macro
    overlay (colour drift in RGB, roughness drift in alpha) on UV_A, both through Overlay."""
    pf = {"ALBEDOALTMAP": "@Null", "ALBEDOALTUV": "UV_A", "ALBEDOFUNCTION": "Overlay", "ALBEDOMAP": "@Null",
          "ALBEDOUV": "UV_B", "AOSPECMAP": "@Null", "AOSPECUV": "UV_B", "BLENDMASK": "@Undef",
          "EMISSIVEMAP": "@Undef", "EMISSIVEMODE": "@Undef", "EMISSIVEUV": "UV_C", "METALLICFUNCTION": "@Undef",
          "METALLICROUGHNESSALTMAP": "@Undef", "METALLICROUGHNESSMAP": "@Null", "METALROUGHALTUV": "UV_A",
          "METALROUGHUV": "UV_B", "NORMALALTMAP": "@Undef", "NORMALALTUV": "UV_A", "NORMALFUNCTION": "Overlay",
          "NORMALMAP": "@Null", "NORMALUV": "UV_B", "RETROREFLECTOR": "@Undef", "ROUGHNESSALBEDOALTALPHA": "@Null",
          "ROUGHNESSFUNCTION": "Overlay", "VERTEXALPHA": "@Undef", "VERTEXCOLOR": vcol_flag(vcol, P, m)}
    textures = [slot(sname, tex[key], stage, ch) for key, sname, stage, ch in BLEND_SLOTS]
    # no normalAltMap slot: NORMALALTMAP is off, and stock names that slot only when it is on (GRVL_A, GRVL_VERGE); its
    # one stock BLEND with NORMALALTMAP @Undef (VEH_TRAILER_MOSPORT) has none. Up to 0.19.1 we wrote it on TexChannel 0,
    # the albedo's channel (seen 13 Dec, Loch Drummond Assets/Materials)
    cb = {"Material_Adjust": _adjust(P.get("adjust", {}), m),
          "UV_Scale": {"Albedo": [1, 1], "AlbedoAlt": [1, 1], "MetalRough": [1, 1], "Normal": [1, 1],
                       "NormalAlt": [1, 1], "aoSpec": [1, 1]}}
    return _doc(name, "L2IBLSTANDARDBLEND", pf, cb, textures, P)


def _srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def albedo_stats(rgb, mask=None):
    """(mean linear luminance Y, saturation of the mean sRGB colour) over the mask, as
    docs/pbr-materials.md measures the stock maps."""
    px = rgb[..., :3].reshape(-1, 3) if mask is None else rgb[..., :3][mask]
    lin = _srgb_to_lin(px)
    y = float((lin @ [0.2126, 0.7152, 0.0722]).mean())
    mc = px.mean(0)
    return y, float((mc.max() - mc.min()) / (mc.max() + 1e-9))


def calibrate(rgb, m, mask=None):
    """Move an sRGB colour map toward the stock albedo levels: `sat` = saturation of the mean colour,
    `lum` = mean linear luminance (docs/pbr-materials.md). Grain and hue variation are kept."""
    if "sat" not in m and "lum" not in m:
        return rgb
    out = np.array(rgb, float)
    col = out[..., :3]
    lin = _srgb_to_lin(np.clip(col, 0, 1))
    Y = (lin @ [0.2126, 0.7152, 0.0722])[..., None]
    if "sat" in m:
        lo, hi = 0.0, 1.5
        for _ in range(20):
            s = (lo + hi) / 2
            _, sat = albedo_stats(_lin_to_srgb(Y + s * (lin - Y)), mask)
            lo, hi = (s, hi) if sat < float(m["sat"]) else (lo, s)
        lin = Y + (lo + hi) / 2 * (lin - Y)
    if "lum" in m:
        y, _ = albedo_stats(_lin_to_srgb(lin), mask)
        lin = lin * float(m["lum"]) / max(y, 1e-6)
    out[..., :3] = _lin_to_srgb(lin)
    return out


# ambient occlusion of the grains that come from a CC0 scan (pipeline/textures.py cc0_detail), by detail name: the
# AO/specular map uses the scan's own AO in place of the one derived from the grain's relief
GRAIN_AO = {}


def aos_map(put, dname, height, P, size=None, key=None):
    """smc_<key>_Aos: R specular, G ambient occlusion from the grain's relief (1 where it has none).
    Three channels (DXT1, half the memory of the road's DXT5 _Aos), at most aos_max texels a side. key: the
    file's name part (default the grain's), so scenery never overwrites a road material's _Aos."""
    if height is not None:
        h = height - texgen.blur(height, 6)
        ao = np.clip(1 + h / (4 * h.std() + 1e-9), float(P.get("ao_min", 0.55)), 1)
        cap = int(P.get("aos_max", 1024))
        while ao.shape[0] > cap:
            ao = _resize(ao, (ao.shape[0] // 2, ao.shape[1] // 2))
    else:
        ao = np.ones(size or (64, 64))
        if ao.shape[0] > 64:
            ao = np.ones((64, 64))
    spec = np.full_like(ao, float(P.get("specular_map", 0.5)))
    key = key or dname
    put(f"smc_{key}_Aos.dds", np.dstack([spec, ao, np.zeros_like(ao)]))
    return f"smc_{key}_Aos"


def mr_map(put, key, rough, P, metallic=0.0, rrange=None):
    """smc_<key>_Mr: R metallic, G roughness (stock packs metal/rough so, measured on its maps).
    rrange: the material's own roughness range (painted metal, vinyl, water are smoother than grass)."""
    lo, hi = rrange or P.get("roughness_range", [0.7, 0.97])
    r = np.atleast_2d(rough)
    while r.shape[0] > int(P.get("mr_max", 512)):
        r = _resize(r, (r.shape[0] // 2, r.shape[1] // 2))
    r = lo + (hi - lo) * np.clip(r, 0, 1)
    put(f"smc_{key}_Mr.dds", np.dstack([np.full_like(r, float(metallic)), r, np.zeros_like(r)]))
    return f"smc_{key}_Mr"


# grains the road's L2IBLROAD materials own (pipeline/materials_json.write_road writes smc_<grain>_Aos): scenery
# materials on the same grain get their own file, so the road maps are never rewritten
ROAD_GRAINS = ("tarmac", "paint")


def _maps_key(name, dname, m):
    """File name part of a scenery material's AO/spec and metal/rough maps: shared per grain unless the material
    has its own roughness or metal (config pbr.scenery.materials.<name>: roughness, metallic)."""
    own = "roughness" in m or float(m.get("metallic", 0)) > 0
    return name if own else (f"{dname}_s" if dname in ROAD_GRAINS else dname)


def normal_slot(put_bc5, dname, nm, P):
    """The normal map a scenery JSON names: n_<grain> (DXT1, shared with the legacy GMT material), or with
    pbr.scenery.bc5_normals a BC5 copy smc_<grain>_Nm (two channels, as stock stores its _NM maps; seen)."""
    if P.get("bc5_normals") and put_bc5 is not None and nm is not None:
        return put_bc5(f"smc_{dname}_Nm.dds", nm)
    return f"n_{dname}"


def _overlay_chroma(ov, k):
    """T-064 moor_far_luma (20 Dec): an overlay multiplier (H, W, 3, mean 1 a channel) with its colour shifts scaled
    by k about its own brightness (Rec. 709 luma): 0 = brightness only (every channel the same), 1 = unchanged."""
    y = (ov @ np.array([0.2126, 0.7152, 0.0722]))[..., None]
    return y + float(k) * (ov - y)


def write_scenery(name, put, kind, dname, col, grain, macro, P, m, vcol, put_bc5=None, albedo_uv=None):
    """Maps and JSON for one scenery material (`two_stage` -> BLEND, `bump` -> STANDARD).
    col = the finished colour (sRGB 0..1, the grain times the material's colour);
    grain = (rgb_d normalised to mean 1, rough_d, normal, tile, src, height).
    m (config pbr.scenery.materials.<name>): metallic 0..1, roughness [lo, hi], translucent, standard, lum/sat.
    albedo_uv (T-115 round 2, photo_walls_weather): the albedo's own UV set on a standard two-stage material (UV_A: col
    covers the macro's tile); None = the grain's UV_B, as before."""
    rgb_d, rough_d, nm, dtile, src, height = grain
    put(f"smc_{name}_Alb.dds", np.clip(calibrate(col, m), 0, 1))
    key = _maps_key(name, dname, m)
    tex = {"albedo": f"smc_{name}_Alb", "aospec": aos_map(put, dname, height, P, rgb_d.shape[:2], key=key),
           "mr": mr_map(put, key, rough_d, P, float(m.get("metallic", 0.0)), m.get("roughness")),
           "normal": normal_slot(put_bc5, dname, nm, P)}
    if kind == "two_stage" and m.get("standard"):   # grain only, on the grain's UV set (UV_B)
        return standard_json(name, tex, P, m, uv="UV_B", vcol=vcol, albedo_uv=albedo_uv)
    if kind == "two_stage":
        # overlay_px (pbr.scenery.materials.<name>, 15 Dec): the overlay's size, 512 by default (moor_bank 1024 with
        # texture_budget moor_face_v2: its heather and straw drifts at 3 cm a texel instead of 6)
        op = int(m.get("overlay_px", 512))
        ov = _resize(macro, (op, op)) if macro.shape[0] > op else macro
        ov = ov / ov.reshape(-1, 3).mean(0)
        if "overlay_chroma" in m:   # T-064 moor_far_luma: the overlay's colour shifts x this (0 = brightness only)
            ov = _overlay_chroma(ov, float(m["overlay_chroma"]))
        ov = np.clip(float(m.get("overlay", P.get("overlay", 1.0))) * (ov - 1) * 0.5 + 0.5, 0, 1)
        ovl = ov @ [0.2126, 0.7152, 0.0722]
        ra = np.clip(0.5 + float(P.get("overlay_rough", 0.3)) * (ovl.mean() - ovl), 0, 1)   # darker = damper = smoother
        put(f"smc_{name}_Ova.dds", np.dstack([ov, ra]), coverage=False)
        tex["overlay"] = f"smc_{name}_Ova"
        return blend_json(name, tex, P, m, vcol)
    return standard_json(name, tex, P, m, vcol=vcol, translucent=bool(m.get("translucent", False)))


def write_cutout(name, put, rgba, P, m, vcol=False):
    """Leaf-card atlas as L2IBLSTANDARD: calibrated albedo with the alpha test (_Alba), leaf AO/spec,
    metal/rough and a flat normal (the cards carry no relief), translucency for back-lit leaves."""
    mask = rgba[..., 3] >= 0.75
    alb = calibrate(rgba, m, mask)
    put(f"smc_{name}_Alba.dds", np.clip(alb, 0, 1))
    put("smc_leaf_Aos.dds", np.dstack([np.full((64, 64), float(P.get("leaf_specular_map", 0.55))),
                                       np.full((64, 64), float(P.get("leaf_ao", 0.87))),
                                       np.zeros((64, 64))]))
    r = float(P.get("leaf_roughness", 0.78))   # shared by every leaf atlas
    put("smc_leaf_Mr.dds", np.dstack([np.zeros((64, 64)), np.full((64, 64), r), np.zeros((64, 64))]))
    tex = {"albedo": f"smc_{name}_Alba", "aospec": "smc_leaf_Aos", "mr": "smc_leaf_Mr", "normal": "flat_nm"}
    return standard_json(name, tex, P, m, cutout=True, translucent=bool(m.get("translucent", True)), vcol=vcol)


def write_atlas(name, put, rgb, spec, P, m, glass_at=0.8, nm=None, ao=None):
    """An opaque detail atlas (windows, doors: pipeline/textures.py windows(), doors()) as L2IBLSTANDARD. The legacy
    atlas bakes a sky reflection into its glass; here the shader reflects the real sky, so the glass albedo is the
    baked colour times `glass_albedo` (a dim interior), and the glass is smooth (`glass_roughness`); everything else
    (frames, sills, paint) keeps its colour with roughness from the legacy spec map: 1 - spec, within `roughness`.
    glass = legacy spec >= glass_at (0.85 in both atlases); brass (spec 0.7) gets `brass_metallic`. ESTIMATED levels.
    nm, ao (textures.windows / doors, village depth pass 13 Dec): the atlas's own normal map (already written as
    n_<name>.dds, shared with the legacy sBump) and AO (reveal, frame and bar cavities, the head's shadow), at half
    size in the AO/spec map's green; None = flat as before."""
    sp = spec[..., 0]
    glass = sp >= glass_at
    alb = np.array(rgb, float)
    alb[glass] *= float(m.get("glass_albedo", 0.45))
    put(f"smc_{name}_Alb.dds", np.clip(alb, 0, 1))
    lo, hi = m.get("roughness", [0.3, 0.8])
    r = np.where(glass, float(m.get("glass_roughness", 0.05)), lo + (hi - lo) * np.clip(1 - sp, 0, 1))
    met = np.where(np.abs(sp - 0.7) < 0.01, float(m.get("brass_metallic", 0.0)), 0.0)
    put(f"smc_{name}_Mr.dds", np.dstack([met, r, np.zeros_like(r)]))
    ao = np.ones((64, 64)) if ao is None else _resize(np.asarray(ao, float)[..., None].repeat(3, 2),
                                                        (ao.shape[0] // 2, ao.shape[1] // 2))[..., 0]
    put(f"smc_{name}_Aos.dds", np.dstack([np.full_like(ao, float(P.get("specular_map", 0.5))), ao, np.zeros_like(ao)]))
    tex = {"albedo": f"smc_{name}_Alb", "aospec": f"smc_{name}_Aos", "mr": f"smc_{name}_Mr",
           "normal": "flat_nm" if nm is None else f"n_{name}"}
    return standard_json(name, tex, P, m)


def write_all(out_dir: Path, docs: dict, prune=True):
    """build/<section>/materials/<name>.json; stale files removed unless only some were rebuilt."""
    d = out_dir / "materials"
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.json") if prune else []:
        if f.stem not in docs:
            f.unlink()
    for n, doc in docs.items():
        (d / f"{n}.json").write_text(json.dumps(doc, indent=2))
    print(f"PBR: {len(docs)} material files -> {d}")
