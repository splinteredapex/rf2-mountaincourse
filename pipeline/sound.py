"""Trackside sound: reverb along the road and ambient sound emitters, from what the build placed.

    python pipeline/sound.py lap [--no-audio] [--no-cam]

Run after build_track, dressing and horizon (it reads the built OBJ meshes) and before package_files.
Knobs: config/sound.yaml. What it does and what is unconfirmed: docs/sound.md.

Reads  build/<section>/centreline.csv, scenery_s*.obj, track_s*.obj, data/viewing_spots.csv or
       build/<section>/crowd_spots.csv (crowds), config/dressing.yaml (fallback crowd spots)
Writes build/<section>/sound_zones.csv     reverb level and class every station_step_m (aiw.py reads it)
       build/<section>/ambient_sounds.csv  emitters (cameras.py writes them into the .cam)
       build/<section>/rf2/<venue>/<layout>/<prefix><kind>.wav  the loops (pipeline/soundgen.py)
       build/<section>/sound_profile.png   the reverb profile and the emitter map, for a quick look

Reverb, per station: every vertex of a reflecting mesh group (config reverb.reflectivity) within
far_m of the road is put on the nearest station and side. A side's strength is the strongest
reflectivity x height factor x distance factor there. Both sides strong = a village street (canyon);
tree crowns over and beside the road = canopy; solid above the road = overhead (footbridge, bridge).
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

V_RE = re.compile(rb"^v (\S+) (\S+) (\S+)", re.M)


# ---------------------------------------------------------------- reading the build

def load_centreline(out: Path):
    rows = list(csv.DictReader((out / "centreline.csv").open()))
    c = {k: np.array([float(r[k]) for r in rows]) for k in
         ("station_m", "x_east", "y_north", "z_up", "height_asl_m", "width_m", "map_station_m")}
    te, tn = np.gradient(c["x_east"]), np.gradient(c["y_north"])
    nrm = np.hypot(te, tn)
    c["te"], c["tn"] = te / nrm, tn / nrm
    c["le"], c["ln"] = -c["tn"], c["te"]                       # unit vector to the left of travel
    return c


def obj_groups(path: Path, prefixes: set[str]):
    """{"prefix|material": (K,3) vertices in local east, north, up} for objects named prefix_NNN_material."""
    data = path.read_bytes()
    out: dict[str, list] = {}
    starts = [m.start() for m in re.finditer(rb"^o ", data, re.M)] + [len(data)]
    for a, b in zip(starts[:-1], starts[1:]):
        name = data[a + 2:data.index(b"\n", a)].decode()
        parts = name.split("_", 2)
        p = parts[0]
        mk = data.find(b"# ground_merge terrain_verts=", a, b)
        if p == "Terrain" and mk >= 0 and "VergeL" in prefixes:
            # drawn verges merged into their terrain piece (build_track Obj._merge_ground): the vertices after the
            # terrain's own count as verge, under the verge's old material key (grass_verge had none)
            nt = int(data[mk + 29:data.index(b"\n", mk)].split()[0])
            v = np.array(V_RE.findall(data, a, b), dtype=float)[nt:]
            mat = parts[2] if len(parts) > 2 else "grass_terrain"
            mat = re.sub(r"_m\d+$", "", mat)
            mat = "grass_terrain" if re.fullmatch(r"m\d+", mat) else mat
            if len(v):
                out.setdefault(f"VergeL|{'' if mat == 'grass_verge' else mat}", []).append(np.c_[v[:, 0], -v[:, 2], v[:, 1]])
            continue
        if p not in prefixes:
            continue
        v = np.array(V_RE.findall(data, a, b), dtype=float)
        if len(v):
            out.setdefault(f"{p}|{parts[2] if len(parts) > 2 else ''}", []).append(np.c_[v[:, 0], -v[:, 2], v[:, 1]])   # OBJ (x, up, -north)
    return {k: np.vstack(v) for k, v in out.items()}


def collect(out: Path, prefixes: set[str]):
    got: dict[str, list] = {}
    for f in sorted(out.glob("scenery_s*.obj")) + sorted(out.glob("track_s*.obj")):
        for k, v in obj_groups(f, prefixes).items():   # noqa: B007
            got.setdefault(k, []).append(v)
    return {k: np.vstack(v) for k, v in got.items()}


# ---------------------------------------------------------------- reverb

def of_kind(groups: dict, prefix: str):
    """All vertices of one mesh group, whatever the material (None when there are none)."""
    v = [a for k, a in groups.items() if k.partition("|")[0] == prefix]
    return np.vstack(v) if v else None


def analyse(c: dict, groups: dict, rcfg: dict, step: float, landmarks: list | None = None):
    """Per station bin: left/right strength, canopy, overhead, bridge, then level and class."""
    st = c["station_m"]
    lap = float(st[-1])
    bins = np.arange(0.0, lap, step)
    nb = len(bins)
    tree = cKDTree(np.c_[c["x_east"], c["y_north"]])
    near, far = rcfg["near_m"], rcfg["far_m"]
    hmin, hfull = rcfg["min_height_m"], rcfg["full_height_m"]
    side = np.zeros((2, nb))                                   # 0 = left, 1 = right
    bridge = np.zeros(nb)
    overhead = np.zeros(nb)
    canopy_hits = np.zeros(nb)

    def place(v):
        d, i = tree.query(v[:, :2], distance_upper_bound=far + 1)
        ok = np.isfinite(d)
        v, i = v[ok], i[ok]
        dx, dy = v[:, 0] - c["x_east"][i], v[:, 1] - c["y_north"][i]
        lat = dx * c["le"][i] + dy * c["ln"][i]                # + = left
        h = v[:, 2] - c["z_up"][i]
        b = np.minimum((st[i] / step).astype(int), nb - 1)
        return lat, h, b, c["width_m"][i] / 2

    mat_refl = rcfg.get("material_reflectivity") or {}
    for key, v in groups.items():
        name, _, mat = key.partition("|")
        if name not in rcfg["reflectivity"]:
            continue
        refl = mat_refl.get(mat, rcfg["reflectivity"][name])
        if not refl:
            continue
        lat, h, b, half = place(v)
        hf = np.clip((h - hmin) / max(hfull - hmin, 0.1), 0, 1)
        df = np.clip((far - np.abs(lat)) / (far - near), 0, 1)
        s = refl * hf * df
        if name.startswith("Verge"):                           # ground only reflects as a steep bank or cutting,
            beyond = np.abs(lat) - half                        # not as an open hillside
            s = np.where((beyond > 0.5) & (h >= rcfg["bank_min_slope"] * beyond), s, 0.0)
        for k, m in ((0, lat > 0), (1, lat < 0)):
            np.maximum.at(side[k], b[m], s[m])
        over = (np.abs(lat) <= half) & (h >= rcfg["overhead_height_m"]) & (refl >= 0.5)
        np.maximum.at(overhead, b[over], 1.0)
        if name == "Bridges":
            np.maximum.at(bridge, b[np.abs(lat) <= half + 6.0], 1.0)

    for lm in landmarks or []:                                 # landmarks.csv: road bridges and footbridges
        typ, s0 = lm.get("type", ""), lm.get("station_m")
        if typ not in ("road bridge", "footbridge") or not s0:
            continue
        m_ = re.search(r"bridge, (\d+) m", lm.get("measured", ""))
        length = float(m_.group(1)) if m_ and typ == "road bridge" else rcfg["footbridge_m"] if typ == "footbridge" else rcfg["bridge_m"]
        a, b_ = int((float(s0) - length / 2) // step), int((float(s0) + length / 2) // step)
        idx = np.arange(a, b_ + 1) % nb
        if typ == "footbridge":
            overhead[idx] = 1.0
        else:
            bridge[idx] = 1.0
            side[:, idx] = np.maximum(side[:, idx], rcfg["parapet_strength"])

    for name in ("Trees", "TreesNear"):
        v = of_kind(groups, name)
        if v is None:
            continue
        lat, h, b, half = place(v)
        hit = (np.abs(lat) <= half + rcfg["canopy_reach_m"]) & (h >= rcfg["canopy_crown_m"])
        np.add.at(canopy_hits, b[hit], 1.0)
    # a bin is canopy when crowns line it; normalise by a typical count for a closed stretch
    canopy = np.clip(canopy_hits / max(np.percentile(canopy_hits[canopy_hits > 0], 60) if (canopy_hits > 0).any() else 1, 1), 0, 1)

    def smooth(x):
        w = max(int(round(rcfg["smooth_m"] / step)), 1)
        k = np.ones(w) / w
        return np.convolve(np.r_[x[-w:], x, x[:w]], k, mode="same")[w:-w]   # closed lap

    L, R = smooth(side[0]), smooth(side[1])
    canopy_s = smooth(canopy)
    over_s = smooth(overhead)
    bridge_s = smooth(bridge)
    enclosure = (L + R) / 2
    canyon = np.minimum(L, R)
    level = np.clip(enclosure * rcfg["w_enclosure"] + canyon * rcfg["w_canyon"]
                    + canopy_s * rcfg["w_canopy"] + over_s * rcfg["w_overhead"], 0, 1)
    feats = dict(overhead=over_s, bridge=bridge_s, canyon=canyon, side_max=np.maximum(L, R), canopy=canopy_s)
    cls = np.full(nb, "open", dtype=object)
    done = np.zeros(nb, bool)
    for name, rule in rcfg["classes"].items():
        m = ~done
        for key, thr in (rule or {}).items():
            m &= feats[key] >= thr
        cls[m] = name
        done |= m
    asl = np.interp(bins, st, c["height_asl_m"])
    return dict(station=bins, left=L, right=R, canopy=canopy_s, overhead=over_s, bridge=bridge_s,
                level=level, cls=cls, asl=asl)


# ---------------------------------------------------------------- emitters

def _pos(c, s, offset, height):
    """Point `offset` metres left (+) / right (-) of the centreline at station s, `height` above the road."""
    st = c["station_m"]
    i = int(np.clip(np.searchsorted(st, s % st[-1]), 0, len(st) - 1))
    return (c["x_east"][i] + c["le"][i] * offset, c["y_north"][i] + c["ln"][i] * offset, c["z_up"][i] + height)


def stretches(mask, bins, min_len):
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]:
                j += 1
            if bins[min(j, n - 1)] - bins[i] >= min_len:
                out.append((float(bins[i]), float(bins[min(j, n - 1)])))
            i = j
        else:
            i += 1
    return out


def spots(cfg: dict, root: Path, work: Path, out: Path, c: dict, ecfg: dict):
    """Viewing spots in current build stations: (name, station, side, length, density, basis)."""
    built = out / "crowd_spots.csv"
    data = root / ecfg["spots_csv"]
    rows = []
    if built.exists():
        for r in csv.DictReader(built.open()):
            rows.append((r["name"], float(r["station_m"]), r.get("side", "B") or "B", float(r.get("length_m") or 60),
                         float(r["density"]), "crowds thread (build/crowd_spots.csv)"))
        return rows
    if data.exists():
        from restation import reference
        to_new = reference(cfg, root, work)
        for r in csv.DictReader(data.open()):
            s = float(r["station_m"])
            if to_new is not None:
                s = float(to_new(np.array([s]))[0])
            if not np.isfinite(s):
                continue
            i = int(np.argmin(np.abs(c["map_station_m"] - s)))
            rows.append((r["name"], float(c["station_m"][i]), r.get("side", "B") or "B",
                         float(r.get("length_m") or 60), float(r["density"]), "crowds thread (data/viewing_spots.csv)"))
        return rows
    # fallback: the enclosures the dressing step builds, found by name in the landmarks/pace notes
    names = (yaml.safe_load((root / "config/dressing.yaml").read_text()) or {}).get("race_day", {}).get("enclosures", [])
    known = {}
    for f in (out / "landmarks.csv", root / "data/pace_notes.csv"):
        if f.exists():
            for r in csv.DictReader(f.open()):
                nm = (r.get("name") or r.get("corner") or "").strip()
                if nm and r.get("station_m"):
                    known.setdefault(nm.lower(), float(r["station_m"]))
    for nm in names:
        hit = next((s for k, s in known.items() if nm.lower() in k), None)
        if hit is not None:
            rows.append((nm, hit, "B", ecfg["fallback_length_m"], ecfg["fallback_density"], "fallback: dressing enclosures"))
    return rows


def emitters(c: dict, z: dict, groups: dict, ecfg: dict, crowd_spots: list):
    e = []
    bins, step = z["station"], z["station"][1] - z["station"][0]
    lap = float(c["station_m"][-1])

    def add(kind, file, s, off, h, vol, basis, att):
        x, y, zz = _pos(c, s, off, h)
        e.append(dict(kind=kind, file=file, station_m=round(s % lap, 1), offset_m=round(off, 1),
                      x_east=round(x, 2), y_north=round(y, 2), z_up=round(zz, 2), volume=round(float(vol), 3),
                      a1=att[1], a2=att[2], a3=att[3], basis=basis))

    for kind in ("wind", "gusts"):
        w = ecfg[kind]
        att = w.get("attenuation", ecfg["defaults"]["attenuation"])
        ok = (z["asl"] >= w["min_asl_m"]) & (z["canopy"] <= w["max_canopy"])
        k = 0
        for a, b in stretches(ok, bins, w["spacing_m"] / 2):
            for s in np.arange(a + w["spacing_m"] / 2, b, w["spacing_m"]):
                asl = float(np.interp(s, bins, z["asl"]))
                t = np.clip((asl - w["min_asl_m"]) / max(420 - w["min_asl_m"], 1), 0, 1)
                add(kind, w["file"], s, w["side_offset_m"] * (1 if k % 2 == 0 else -1), w["height_m"],
                    w["volume"][0] + t * (w["volume"][1] - w["volume"][0]),
                    f"estimated: open ground {asl:.0f} m above sea level", att)
                k += 1

    bcfg = ecfg["birds"]
    att = bcfg.get("attenuation", ecfg["defaults"]["attenuation"])
    k = 0
    for a, b in stretches(z["canopy"] >= bcfg["min_canopy"], bins, bcfg["min_stretch_m"]):
        for s in np.arange(a + min(bcfg["spacing_m"], b - a) / 2, b, bcfg["spacing_m"]):
            side = 1 if np.interp(s, bins, z["left"]) <= np.interp(s, bins, z["right"]) else -1   # the softer side = more trees
            half = float(np.interp(s, c["station_m"], c["width_m"])) / 2
            add("birds", bcfg["files"][k % len(bcfg["files"])], s, side * (half + bcfg["into_trees_m"]), bcfg["height_m"],
                bcfg["volume"], "estimated: tree crowns over the road (canopy height data)", att)
            k += 1

    scfg = ecfg["stream"]
    att = scfg.get("attenuation", ecfg["defaults"]["attenuation"])
    wv = of_kind(groups, "Water")
    if wv is not None and len(wv):
        tree = cKDTree(np.c_[c["x_east"], c["y_north"]])
        d, i = tree.query(wv[:, :2])
        near = d <= scfg["max_distance_m"]
        if near.any():
            sv, wvn, dn = c["station_m"][i[near]], wv[near], d[near]
            seg = (sv // scfg["spacing_m"]).astype(int)
            for g in np.unique(seg):
                m = seg == g
                j = int(np.argmin(np.where(m, dn, np.inf)))
                x, y, zz = wvn[j]
                e.append(dict(kind="stream", file=scfg["file"], station_m=round(float(sv[j]), 1), offset_m="",
                              x_east=round(float(x), 2), y_north=round(float(y), 2), z_up=round(float(zz + scfg["height_m"]), 2),
                              volume=scfg["volume"], a1=att[1], a2=att[2], a3=att[3],
                              basis=f"map: water {dn[j]:.0f} m from the road (OpenStreetMap/Overture)"))

    ccfg = ecfg["crowd"]
    att = ccfg.get("attenuation", ecfg["defaults"]["attenuation"])
    k = 0
    for name, s0, side, length, dens, basis in crowd_spots:
        if dens < ccfg["min_density"]:
            continue
        vol = ccfg["volume"][0] + dens * (ccfg["volume"][1] - ccfg["volume"][0])
        sides = {"L": [1], "R": [-1]}.get(side.upper(), [1, -1])
        n = max(int(length // ccfg["spacing_m"]), 1)
        for j in range(n):
            s = s0 - length / 2 + (j + 0.5) * length / n
            half = float(np.interp(s % lap, c["station_m"], c["width_m"])) / 2
            for sg in sides:
                add("crowd", ccfg["files"][k % len(ccfg["files"])], s, sg * (half + ccfg["side_offset_m"]), ccfg["height_m"],
                    vol, f"{basis}: {name}, density {dens:.2f}", att)
                k += 1

    kept = []
    for kind in ("wind", "gusts", "birds", "stream", "crowd"):  # per-kind cap: evenly thinned, not just the first
        k_ = [r for r in e if r["kind"] == kind]
        cap = ecfg[kind].get("max", len(k_))
        if len(k_) > cap:
            k_ = [k_[int(i)] for i in np.linspace(0, len(k_) - 1, cap)]
        kept += k_
    e = kept
    if len(e) > ecfg["max_total"]:                             # then the overall cap: keep the loudest
        e = sorted(e, key=lambda r: -r["volume"])[:ecfg["max_total"]]
    return sorted(e, key=lambda r: r["station_m"])


# ---------------------------------------------------------------- outputs

def write_csv(path: Path, rows: list[dict]):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def plot(path: Path, c: dict, z: dict, em: list[dict]):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(16, 11), gridspec_kw=dict(height_ratios=[1, 2]))
    km = z["station"] / 1000
    a1.fill_between(km, 0, z["level"], color="#4a6fa5", lw=0, label="reverb level (wp_reverb)")
    a1.plot(km, z["canopy"] * 0.3, color="#3b7d3b", lw=0.6, label="canopy x0.3")
    a1.set_xlim(0, km[-1]); a1.set_ylim(0, 1); a1.set_xlabel("km"); a1.legend(loc="upper right")
    a1.set_title("Reverb along the lap (from walls, buildings, banks, canopy, bridges)")
    a2.plot(c["x_east"], c["y_north"], color="#999", lw=1)
    col = dict(wind="#7aa6c2", gusts="#3d6d8c", birds="#3b7d3b", stream="#2a7fff", crowd="#d9480f")
    for k, cl in col.items():
        p = [r for r in em if r["kind"] == k]
        if p:
            a2.scatter([r["x_east"] for r in p], [r["y_north"] for r in p], s=14, color=cl, label=f"{k} ({len(p)})")
    a2.set_aspect("equal"); a2.legend(); a2.set_title("Ambient sound emitters"); a2.set_xticks([]); a2.set_yticks([])
    fig.tight_layout()
    fig.savefig(path, dpi=90)
    plt.close(fig)


def main(section="lap", config=None, audio=True, cam=True):
    from project import read
    cfg, root, work = read(config)
    scfg = yaml.safe_load((root / "config/sound.yaml").read_text())
    out = work / "build" / section
    rf2 = cfg.get("rf2", {})
    venue = rf2.get("venue", "SnaefellMountain")
    layout = f"{venue}_{rf2.get('layout', 'Lap')}"
    c = load_centreline(out)
    rc = scfg["reverb"]
    groups = collect(out, set(rc["reflectivity"]) | {"Trees", "TreesNear", "Water"})
    lm = list(csv.DictReader((out / "landmarks.csv").open())) if (out / "landmarks.csv").exists() else []
    z = analyse(c, groups, rc, float(scfg["station_step_m"]), lm)
    write_csv(out / "sound_zones.csv", [
        dict(station_m=round(float(z["station"][i]), 1), level=round(float(z["level"][i]), 3), cls=z["cls"][i],
             left=round(float(z["left"][i]), 3), right=round(float(z["right"][i]), 3),
             canopy=round(float(z["canopy"][i]), 3), overhead=round(float(z["overhead"][i]), 3),
             bridge=round(float(z["bridge"][i]), 3)) for i in range(len(z["station"]))])
    crowd = spots(cfg, root, work, out, c, scfg["emitters"]["crowd"])
    em = emitters(c, z, groups, scfg["emitters"], crowd)
    pre = scfg["audio"]["prefix"]
    for r in em:
        r["file"] = f"{pre}{r['file']}.wav"
    write_csv(out / "ambient_sounds.csv", em)
    lay_dir = out / "rf2" / venue / layout
    if audio:
        import soundgen
        kinds = sorted({r["file"][len(pre):-4] for r in em})
        soundgen.write_all(kinds, lay_dir, scfg["audio"], root)
    if cam:
        import cameras
        cameras.main(section)
    plot(out / "sound_profile.png", c, z, em)
    km = {k: float(np.sum(z["cls"] == k) * scfg["station_step_m"] / 1000) for k in rc["classes"]}
    counts = {k: sum(r["kind"] == k for r in em) for k in ("wind", "gusts", "birds", "stream", "crowd")}
    print("reverb km by class:", ", ".join(f"{k} {v:.1f}" for k, v in km.items()))
    print("emitters:", ", ".join(f"{k} {v}" for k, v in counts.items()), f"(total {len(em)})")
    print(f"crowd spots: {len(crowd)} ({crowd[0][5] if crowd else 'none'})")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("section", nargs="?", default="lap")
    ap.add_argument("--config", default=None)
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--no-cam", action="store_true")
    a = ap.parse_args()
    main(a.section, a.config, audio=not a.no_audio, cam=not a.no_cam)
