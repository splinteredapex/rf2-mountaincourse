"""The far view at twelve places: film frame | build before | build after (docs/far-view.md).

    python tools/far_view.py frames                  # the film frames nearest each place -> work/far/film_<place>.jpg
    python tools/far_view.py sheet <build dir> <before scenery_horizon.obj> <after scenery_horizon.obj> <out dir> [places]
                                                     # film | before | after, one JPEG a place

Film frames stay in work/ (never committed); the sheets go to out/renders/far_*/ (not committed either).
The place list (station, which way to look) is PLACES below: stations from data/pace_notes.csv, the look
direction chosen from the films (where the far view opens).
"""
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

# name: (station m, yaw offset from the road direction in degrees (+ = left), what is in view)
PLACES = {
    "01_bray_hill":      (760, 0,  "down Bray Hill: Douglas roofs, trees, the hills behind Braddan"),
    "02_ballacraine":    (12300, 0,  "Ballacraine to Glen Helen: the wooded glen and the hills above it"),
    "03_cronk_y_voddy":  (17900, 35,  "Cronk-y-Voddy plateau: open fields, Sartfell and the western hills"),
    "04_barregarrow":    (20800, 30,  "Barregarrow top: down to Kirk Michael, the coast plain and the sea"),
    "05_sulby_straight": (30500, 30, "Sulby Straight: the northern hills to the right"),
    "06_may_hill":       (39000, 0,  "May Hill: Ramsey's houses, Lhergy Frissell wooded hill above"),
    "07_gooseneck":      (41100, -30,  "Gooseneck: Ramsey Bay and the northern plain"),
    "08_mountain_mile":  (43800, -25,  "Mountain Mile: open moor, North Barrule ridge left, Snaefell ahead"),
    "09_verandah":       (48050, 30,  "Verandah: the Laxey valley and the east coast to the left"),
    "10_bungalow":       (49150, 25,  "Bungalow: Snaefell summit to the right, Mullagh Ouyr ahead"),
    "11_windy_corner":   (52450, -30,  "Windy Corner: the east coast, Laxey Bay and the sea"),
    "12_creg_ny_baa":    (54900, -10,  "Kate's to Creg-ny-Baa: Douglas, the bay and the southern hills"),
}
# the 2022 road car last (car2022 merge, 15 Dec): open roads, April, hill fog 46-55 km (docs/film-2022-car.md)
FILMS = ("video_2023", "video_harrison", "video_car2022")


def film_frame(film, station):
    """The survey frame (one per 20 m of label) whose film time is nearest the bike being at `station`."""
    import film_survey as fs
    al = fs.Alignment(film)
    grid = np.arange(al.t.min(), al.t.max(), 0.05)
    st = al.station(grid)
    t = float(grid[np.argmin(np.abs(st - station))])
    rows = list(csv.DictReader(open(ROOT / "work" / film / "survey/place.csv")))
    lab = np.array([float(r["station_m"]) for r in rows])
    ts = np.array([float(r["t_s"]) for r in rows])
    k = int(np.argmin(np.abs(ts - t)))
    return ROOT / "work" / film / "survey/frames" / f"s_{int(lab[k]):05d}.jpg", t


def cmd_frames(offsets=(0,)):
    from PIL import Image
    out = ROOT / "work/far"
    out.mkdir(parents=True, exist_ok=True)
    for name, (st, yaw, what) in PLACES.items():
        for film in FILMS:
            for off in offsets:
                p, t = film_frame(film, st + off)
                if p.exists():
                    im = Image.open(p).convert("RGB")
                    im.thumbnail((1280, 720))
                    tag = "" if off == 0 else f"_{off:+d}"
                    im.save(out / f"film_{name}_{film[6:]}{tag}.jpg", quality=88)
                    print(name, film, f"station {st + off}", f"t {t:.1f} s", p.name)


def _objects(path):
    """(name, [(material, faces)]) of an OBJ, with its vertex and UV lists (as tools/render_offline.py reads them)."""
    V, VT, objs, cur = [], [], [], None
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            c = line[:2]
            if c == "v ":
                V.append(line.split()[1:])
            elif c == "vt":
                VT.append(line.split()[1:3])
            elif c == "f ":
                cur[1][-1][1].append([tuple(int(x) for x in t.split("/")[:2]) for t in line.split()[1:]])
            elif c == "o ":
                cur = (line.split()[1], [("", [])])
                objs.append(cur)
            elif line.startswith("usemtl"):
                cur[1].append((line.split()[1], []))
    return V, VT, objs


def cut(near_dir, horizon_obj, centre, out_obj, near_reach=1800.0, far_reach=3500.0, terrain_reach=9000.0):
    """The far view from `centre`: road, verges and near terrain within near_reach (track_s*.obj of near_dir), the
    near terrain within terrain_reach, the whole island and sea, and the far woods, hedges and houses within far_reach (horizon_obj). Roadside scenery is
    left out on purpose: the sheets compare what lies beyond it."""
    cx, cy, cz = centre
    rows = list(csv.DictReader(open(near_dir / "objects.csv")))
    files = sorted({r["file"] for r in rows if r["file"].startswith("track_s") and r["east"]
                    and np.hypot(float(r["east"]) - cx, float(r["north"]) - cy) < terrain_reach + float(r["radius_m"] or 0)})
    mats, vout, vtout, fout = set(), [], [], []
    for path, far in [(near_dir / f, False) for f in files] + [(Path(horizon_obj), True)]:
        V, VT, objs = _objects(path)
        for name, parts in objs:
            if name.startswith(("Coll", "Mist", "x", "PITLIGHT", "StartLight", "TreeShadow", "TreeDapple")):
                continue
            idx = sorted({a for _, fs in parts for face in fs for a, _ in face})
            if not idx:
                continue
            # the near terrain along the road for 9 km: without it the corridor ahead is a hole down to the sea sheet
            reach = None if name.startswith(("Horizon", "Sea")) else far_reach if far else terrain_reach if name.startswith("Terrain") else near_reach
            if reach is not None:
                smp = idx[:: max(1, len(idx) // 400)]
                if not any((float(V[a - 1][0]) - cx) ** 2 + (-float(V[a - 1][2]) - cy) ** 2 < reach * reach for a in smp):
                    continue
            rv, rt = {}, {}
            for m, fs in parts:
                if not fs:
                    continue
                mats.add(m)
                fl = [f"usemtl {m}"]
                for face in fs:
                    o = []
                    for a, t in face:
                        if a not in rv:
                            v = V[a - 1]
                            col = " ".join(v[3:6]) if len(v) >= 6 else "1 1 1"
                            vout.append(f"v {float(v[0]) - cx:.3f} {-float(v[2]) - cy:.3f} {float(v[1]) - cz:.3f} {col}")
                            rv[a] = len(vout)
                        if t not in rt:
                            vtout.append(f"vt {VT[t - 1][0]} {VT[t - 1][1]}")
                            rt[t] = len(vtout)
                        o.append(f"{rv[a]}/{rt[t]}")
                    fl.append("f " + " ".join(o))
                fout.append((name, fl))
    with open(out_obj, "w") as f:
        f.write("\n".join(vout) + "\n" + "\n".join(vtout) + "\n")
        for name, fl in fout:
            f.write(f"o {name}\n" + "\n".join(fl) + "\n")
    return mats


def render(near_dir, horizon_obj, name, out_png, height=1.8):
    """One far view: PLACES[name] from near_dir's road with horizon_obj beyond, textures from near_dir/textures."""
    import json
    import os
    import subprocess
    import render_offline as ro
    st, yaw, _ = PLACES[name]
    near_dir = Path(near_dir)
    p, q = ro.camera(near_dir, st, 40.0, 0.0)
    d = np.array([q[0] - p[0], q[1] - p[1]])
    a = np.radians(yaw)
    d = np.array([d[0] * np.cos(a) - d[1] * np.sin(a), d[0] * np.sin(a) + d[1] * np.cos(a)])
    tmp = Path(os.environ.get("TEMP", "/tmp")) / f"far_view_{name}_{Path(horizon_obj).parent.name}"
    tmp.mkdir(parents=True, exist_ok=True)
    mats = cut(near_dir, horizon_obj, p, tmp / "cut.obj")
    man = json.load(open(near_dir / "textures/materials.json", encoding="utf-8"))["materials"]
    spec = {"textures": str((near_dir / "textures").resolve()), "materials": {m: man.get(m) for m in mats},
            "cam": [0.0, 0.0, height], "look": [float(d[0]), float(d[1]), height + 1.5],
            "obj": str((tmp / "cut.obj").resolve()), "out": str(Path(out_png).resolve()), "grain_linear": True,
            "clip_end": 60000, "smooth": True, "lens": 24, "size": [1920, 800]}
    (tmp / "spec.json").write_text(json.dumps(spec))
    subprocess.run([str(ro.BLENDER), "--background", "--factory-startup", "--python",
                    str(ROOT / "tools/render_offline_blender.py"), "--", str(tmp / "spec.json")], check=True,
                   stdout=subprocess.DEVNULL)


def cmd_sheet(near_dir, before_obj, after_obj, out_dir, names):
    from PIL import Image, ImageDraw
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in names:
        st, yaw, what = PLACES[name]
        panes = []
        fp, t = film_frame("video_2023", st)
        panes.append(("2023 onboard, %.0f s (film frame: not for release)" % t, Image.open(fp).convert("RGB")))
        for tag, obj in (("before (v16r horizon)", before_obj), ("after (far view)", after_obj)):
            png = out_dir / f"{name}_{tag.split()[0]}.png"
            render(near_dir, obj, name, png)
            panes.append((tag + ": offline render, no roadside scenery, no game haze", Image.open(png).convert("RGB")))
        W, H = 1280, 534
        sh = Image.new("RGB", (W * 3, H + 40), (20, 20, 20))
        dr = ImageDraw.Draw(sh)
        for k, (cap, im) in enumerate(panes):
            im = im.resize((W, int(im.size[1] * W / im.size[0])))
            sh.paste(im.crop((0, 0, W, H)) if k else im.crop((0, 60, W, 60 + H)), (k * W, 40))
            dr.text((k * W + 10, 12), f"{name} station {st} m: {cap}", fill=(240, 240, 240))
        sh.save(out_dir / f"{name}.jpg", quality=90)
        print("sheet", out_dir / f"{name}.jpg", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        cmd_sheet(Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6].split(",") if len(sys.argv) > 6 else list(PLACES))
        sys.exit()

    if sys.argv[1] == "frames":
        cmd_frames(tuple(int(x) for x in sys.argv[2].split(",")) if len(sys.argv) > 2 else (0,))
