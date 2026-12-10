"""PBR material files (rFactor 2 `Assets\\Materials\\<NAME>.json`) and their maps, v16a.

The game reads one JSON per material from the folder the .scn names in MaterialPath and uses it in
place of the GMT's own material (matched by the material name). The layout of the file (ten top-level
keys, texture slots, preprocessor switches) is the game's format, described in
docs/reviews/review-v15.md section 4.3; every value here is ours, from config/materials.yaml `pbr:`.

Called by pipeline/textures.py after the old maps are written:
    build/lap/textures/smc_*.dds     PBR maps (copied to MAPs by windows/export_gmt.py with the rest)
    build/lap/materials/<name>.json  one per PBR material (copied to Assets/Materials by build_mod.py)

Only L2IBLROAD so far (proof step (i) of the review: road_asphalt alone, is it grey and lit right?).
Every slot always names a real file, so a switch turned off in config (or live in the game's
Material Editor) never leaves a missing texture.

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
    if height is not None:
        h = height - texgen.blur(height, 6)
        ao = np.clip(1 + h / (4 * h.std() + 1e-9), 0.55, 1)
    else:
        ao = np.ones(rgb_d.shape[:2])
    spec = np.full_like(ao, float(P.get("specular_map", 0.5)))
    put(f"smc_{dname}_Aos.dds", np.dstack([spec, ao, np.zeros_like(ao), np.ones_like(ao)]))
    return alb


def write_road(name, put, tex_dir, spec, grain, macro, rough_m, target, P, period, shared):
    """Maps and JSON for one road material. grain = (rgb_d, rough_d, normal, tile, src, height)."""
    rgb_d, rough_d, nm, dtile, src, height = grain
    dname = spec["detail"]
    put(f"smc_{name}_Albr.dds", grain_maps(put, dname, rgb_d, rough_d, height, target, P))
    # overlay: the 512 m macro (wear, repairs, joints) as colour around mid-grey, roughness change in alpha
    ov = _resize(macro, (2048, 64)) if macro.shape[0] >= 2048 else macro
    ov = 0.5 * ov / ov.reshape(-1, 3).mean(0)
    rm = _resize(rough_m, ov.shape[:2]) if rough_m.shape != ov.shape[:2] else rough_m
    ova = np.clip(0.5 + float(P.get("overlay_rough", 0.5)) * (rm - rm.mean()), 0, 1)
    put(f"smc_{name}_Ova.dds", np.clip(np.dstack([ov, ova]), 0, 1))
    tex = dict(shared, albedo=f"smc_{name}_Albr", overlay=f"smc_{name}_Ova", aospec=f"smc_{dname}_Aos",
               normal=f"n_{dname}")
    return road_json(name, tex, P)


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
