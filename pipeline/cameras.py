"""TV replay cameras: writes <layout>.cam from config/cameras.yaml.

    python pipeline/cameras.py lap

Needs only build/<section>/centreline.csv and data/pace_notes.csv, so it runs on any machine that has
the build zip. Block layout and key order follow the example in the Studio-397 developer guide
("Camera File (CAM)"). Unconfirmed in the game: the Orientation convention (the cameras track the car,
so it should not matter) and what the game shows where no camera is triggered (none here: every
50 m of road triggers one).
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HEADER = "//[[gMa1.002f (c)2016    ]] [[            ]]"   # first line of every stock .cam

BLOCK = """TrackingCam={name}
{{
  Fov=({fov:.6f}, {fov_v:.6f})
  Clear=FALSE
  Color=(0, 0, 0)
  ClipPlanes=(1.050000, {clip:.6f})
  LODMultiplier=({lod:.6f})
  Size=(1.000000, 1.000000)
  Center=(0.500000, 0.500000)
  MipmapLODBias=(0.000000)
  Flags1=(1)
  Flags2=(1)
  SoundName=""
  SoundParams=(1.000,1,15)
  MinShadowRange=(0.100)
  MaxShadowRange=(1500.000)
  ShadowSplitRatio=(0.920)
  mPostProcessPresetIndex=(3)
  ShadowParams=(0.000050,1.000,100.000)
  ShadowParams=(0.000050,1.000,100.000)
  ShadowParams=(0.000050,1.000,100.000)
  ShadowParams=(0.000050,1.000,100.000)
  ShadowParams=(0.000050,1.000,100.000)
  ShadowParams=(0.000050,1.000,100.000)
  ShadowParams=(0.000050,1.000,0.000)
  ShadowParams=(0.000000,0.000,0.000)
  Position=({x:.6f}, {y:.6f}, {z:.6f})
  Orientation=({pitch:.6f}, {yaw:.6f}, 0.000000)
{acts}
  ListenerPos=(-3.402823e+038, -3.402823e+038, -3.402823e+038)
  ListenerVol=(1.200000)
  RainVol=(1.000000)
  Groups=15
  TrackingRate=(20.000000)
  PositionOffset=(0.000000, 0.000000, 0.000000)
  MovementRate=(0.000000)
  MinimumFOV=({minfov:.6f})
  MaximumZoomFactor=(0.010000)
}}
"""


AMBIENT = """AMBIENTSOUND=generic
{{
  FILE={file}
  ATTENUATION=({vol:.6f}, {a1:.6f}, {a2:.6f}, {a3:.6f})
  POSITION=({x:.6f}, {y:.6f}, {z:.6f})
}}
"""


def ambient_blocks(path: Path) -> list[str]:
    """AMBIENTSOUND blocks from build/<section>/ambient_sounds.csv (pipeline/sound.py), in the layout of
    the Studio-397 developer guide's camera-file example. Positions in game axes (east, up, north), as
    the cameras."""
    if not path.exists():
        return []
    return [AMBIENT.format(file=r["file"], vol=float(r["volume"]), a1=float(r["a1"]), a2=float(r["a2"]), a3=float(r["a3"]),
                           x=float(r["x_east"]), y=float(r["z_up"]), z=float(r["y_north"]))
            for r in csv.DictReader(path.open())]


def main(section="lap"):
    root = Path(__file__).resolve().parents[1]
    out = root / "build" / section
    cfg = yaml.safe_load((root / "config/cameras.yaml").read_text())
    course = yaml.safe_load((root / "config/course.yaml").read_text())
    rf2 = course.get("rf2", {})
    rows = list(csv.DictReader((out / "centreline.csv").open()))
    st, E, N, Z, W, smap = (np.array([float(r[k]) for r in rows]) for k in
                            ("station_m", "x_east", "y_north", "z_up", "width_m", "map_station_m"))
    hd = np.radians([float(r["heading_deg"]) for r in rows])
    n, lap = len(st), float(st[-1])
    te, tn = np.gradient(E), np.gradient(N)
    nrm = np.hypot(te, tn)
    te, tn = te / nrm, tn / nrm
    le, ln = -tn, te                                        # left of the direction of travel
    curv = np.convolve(np.gradient(np.unwrap(np.arctan2(tn, te)), st), np.ones(40) / 40, mode="same")   # + = left
    del hd
    row = lambda s: int(np.searchsorted(st, s % lap)) % n   # noqa: E731
    d = cfg["defaults"]
    cams = []                                               # (from_station, to_station, name, side, beyond, height)
    notes = {r["corner"]: float(r["station_m"]) for r in csv.DictReader((root / "data/pace_notes.csv").open())}
    for c in cfg["cameras"]:
        c = {**d, **c}
        s_map = notes[c["corner"]]
        k = int(np.argmin(np.abs(smap - s_map)))            # corner station on this build's line
        s_c = float(st[k])
        name = c.get("name") or "".join(ch for ch in c["corner"].title() if ch.isalnum())
        cams.append(dict(a=s_c - c["from_m"], b=s_c + c["ahead_m"] + 40, pos=s_c + c["ahead_m"], name=name, side=c["side"],
                         beyond=c["beyond_edge_m"], h=c["height_m"], named=True, **{k_: c[k_] for k_ in ("fov_deg", "min_fov_deg", "clip_far_m", "lod_multiplier")}))
    cams.sort(key=lambda c: c["a"])
    for c0, c1 in zip(cams, cams[1:]):                      # a named camera gives way to the next one
        c0["b"] = min(c0["b"], c1["a"])
    # automatic cameras fill the road between the named ones
    au = cfg["auto"]
    fill = []
    edges = [(c["a"], c["b"]) for c in cams]
    gaps = [(edges[i][1], edges[i + 1][0]) for i in range(len(edges) - 1)] + [(edges[-1][1], edges[0][0] + lap)]
    for g0, g1 in gaps:
        if g1 - g0 < 30:
            if cams:
                pass
            continue
        m = max(1, int(round((g1 - g0) / au["spacing_m"])))
        for j in range(m):
            a, b = g0 + (g1 - g0) * j / m, g0 + (g1 - g0) * (j + 1) / m
            fill.append(dict(a=a, b=b, pos=b - 10, name=f"Auto{len(fill) + 1:03d}", side="outside", beyond=au["beyond_edge_m"],
                             h=au["height_m"], named=False, **{k_: d[k_] for k_ in ("fov_deg", "min_fov_deg", "clip_far_m", "lod_multiplier")}))
    cams = sorted(cams + fill, key=lambda c: c["a"])
    act = cfg["activation"]
    blocks, table = [], []
    for i, c in enumerate(cams):
        k = row(c["pos"])
        side = c["side"]
        if side == "outside":                               # outside of the bend the camera watches
            kk = [row(s) for s in np.arange(c["a"], c["b"], 20.0)]
            side = "R" if np.mean(curv[kk]) > 0 else "L"
        sg = 1.0 if side == "L" else -1.0
        o = W[k] / 2 + c["beyond"]
        x, y, z = E[k] + sg * le[k] * o, N[k] + sg * ln[k] * o, Z[k] + c["h"]
        pts = np.arange(c["a"], c["b"] + 1e-6, act["spacing_m"])
        if len(pts) == 0:
            continue
        ka = [row(s) for s in pts]
        km = ka[len(ka) // 2]
        dx, dy, dz = E[km] - x, N[km] - y, Z[km] + 0.8 - z
        acts = "\n".join(f"  ActivationLocation=({E[j]:.6f}, {Z[j] + 0.5:.6f}, {N[j]:.6f})\n  ActivationRadius=({act['radius_m']:.6f})" for j in ka)
        fov = float(c["fov_deg"])
        blocks.append(BLOCK.format(name=f"TRACKING{i + 1:03d}", fov=fov, fov_v=fov * 9 / 16 * 0.52, clip=float(c["clip_far_m"]),
                                   lod=float(c["lod_multiplier"]), x=x, y=z, z=y, pitch=-math.atan2(dz, math.hypot(dx, dy)),
                                   yaw=math.atan2(dx, dy), acts=acts, minfov=float(c["min_fov_deg"])))
        table.append((f"TRACKING{i + 1:03d}", c["name"], round(float(st[k])), side, c["h"], len(ka)))
    venue = rf2.get("venue", "SnaefellMountain")
    lay = next((p for p in (out / "rf2").glob("*/*") if p.is_dir()), out / "rf2" / venue / f"{venue}_Lap")
    lay.mkdir(parents=True, exist_ok=True)
    blocks += ambient_blocks(out / "ambient_sounds.csv")
    (lay / f"{lay.name}.cam").write_text(HEADER + "\n" + "\n".join(blocks), newline="\r\n")
    with (out / "cameras.csv").open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["camera", "spot", "station_m", "side", "height_m", "trigger_points"])
        wr.writerows(table)
    named = sum(1 for c in cams if c["named"])
    print(f"{len(blocks)} cameras ({named} at named spots), {sum(t[5] for t in table)} trigger points -> {lay / (lay.name + '.cam')}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "lap")
