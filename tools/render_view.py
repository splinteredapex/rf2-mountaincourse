"""Driver's-eye preview renders of the built lap with its textures, in a headless browser (three.js).

    python tools/render_view.py lap 1200 27750 50600 [--out build/lap/renders] [--ahead 0]

Not the game's renderer: it multiplies base x grain x vertex colour like the rF2 two-stage shader
and lights with one sun, which is enough to judge tiling, scale and colour before a PC run. Needs
Playwright's Chromium (preinstalled in the cloud) and three.js (fetched once from the npm registry
into build/.three).
"""
import argparse
import csv
import http.server
import json
import math
import os
import shutil
import socketserver
import tarfile
import threading
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REACH = 700.0


def three_dir():
    d = ROOT / "build/.three/package"
    if not (d / "build/three.module.js").exists():
        meta = json.load(urllib.request.urlopen("https://registry.npmjs.org/three/latest", timeout=60))
        tgz = ROOT / "build/.three/three.tgz"
        tgz.parent.mkdir(parents=True, exist_ok=True)
        tgz.write_bytes(urllib.request.urlopen(meta["dist"]["tarball"], timeout=300).read())
        with tarfile.open(tgz) as t:
            t.extractall(tgz.parent, filter="data")
    return d


def read_mtl(build):
    kd, name = {}, None
    for f in build.glob("*.mtl"):
        for line in f.read_text().splitlines():
            p = line.split()
            if p[:1] == ["newmtl"]:
                name = p[1]
            elif p[:1] == ["Kd"] and name:
                kd[name] = [float(x) for x in p[1:4]]
    return kd


def parse_obj(path, cam, reach):
    """Objects of one OBJ within reach of cam (OBJ coords): material -> lists of arrays."""
    out = {}
    V, VC, VT = [], [], []
    cur_mat, faces = None, []

    def flush():
        if not faces:
            return
        F = np.array([f for f in faces], dtype=object)
        out.setdefault(cur_mat, []).append(F)

    objs = []
    obj = None
    with open(path) as fh:
        for line in fh:
            c = line[:2]
            if c == "v ":
                p = line.split()
                V.append([float(p[1]), float(p[2]), float(p[3])])
                VC.append([float(x) for x in p[4:7]] if len(p) >= 7 else [1.0, 1.0, 1.0])
            elif c == "vt":
                p = line.split()
                VT.append([float(p[1]), float(p[2])])
            elif c == "o ":
                obj = {"mat": None, "faces": []}
                objs.append(obj)
            elif c == "us":
                obj["mat"] = line.split()[1]
            elif c == "f ":
                idx = [tuple(int(x) - 1 if x else -1 for x in (t.split("/") + ["", ""])[:2]) for t in line.split()[1:]]
                obj["faces"].append(idx)
    V, VC, VT = np.array(V), np.array(VC), np.array(VT) if VT else np.zeros((1, 2))
    groups = {}
    for o in objs:
        if not o["faces"]:
            continue
        vi = np.array([i for f in o["faces"] for i, _ in f])
        if np.min(np.linalg.norm(V[vi][:, [0, 2]] - cam[[0, 2]], axis=1)) > reach:
            continue
        tri_v, tri_t = [], []
        for f in o["faces"]:
            for k in range(1, len(f) - 1):
                for a in (f[0], f[k], f[k + 1]):
                    tri_v.append(a[0])
                    tri_t.append(a[1])
        g = groups.setdefault(o["mat"], {"p": [], "c": [], "t": []})
        g["p"].append(V[tri_v])
        g["c"].append(VC[tri_v])
        g["t"].append(VT[np.maximum(tri_t, 0)])
    return groups


HTML = """<!doctype html><html><body style="margin:0;background:#000">
<script type="importmap">{"imports":{"three":"./three/build/three.module.js"}}</script>
<script type="module">
import * as THREE from 'three';
const M = await (await fetch('scene.json')).json();
const r = new THREE.WebGLRenderer({antialias:true}); r.setSize(M.w, M.h); r.outputColorSpace = THREE.LinearSRGBColorSpace;
document.body.appendChild(r.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0.62,0.72,0.84);
const cam = new THREE.PerspectiveCamera(M.fov, M.w/M.h, 0.1, 3000); cam.position.fromArray(M.cam); cam.lookAt(...M.look);
const loader = new THREE.TextureLoader();
const texs = {};
function tex(f){ if(!texs[f]){ const t = loader.load('tex/'+f); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.colorSpace=THREE.NoColorSpace; t.anisotropy=8; texs[f]=t;} return texs[f]; }
const vs = `attribute vec2 uvA; attribute vec2 uvB; attribute vec3 col; varying vec2 vA; varying vec2 vB; varying vec3 vC; varying vec3 vN; varying float vD;
 void main(){ vA=uvA; vB=uvB; vC=col; vN=normal; vec4 mv=modelViewMatrix*vec4(position,1.0); vD=-mv.z; gl_Position=projectionMatrix*mv; }`;
const fs = `uniform sampler2D tA; uniform sampler2D tB; uniform int two; uniform vec3 flatc; uniform int textured; uniform int cut; varying vec2 vA; varying vec2 vB; varying vec3 vC; varying vec3 vN; varying float vD;
 void main(){ vec4 ta = texture2D(tA,vA); if(cut==1 && ta.a<0.75) discard; vec3 c = textured==1 ? ta.rgb : flatc; if(two==1) c*=texture2D(tB,vB).rgb; c*=vC;
  vec3 n=normalize(vN); vec3 sun=normalize(vec3(0.4,0.8,0.35)); float l=0.55+0.6*abs(dot(n,sun));
  c*=l; float f=1.0-exp(-vD/1800.0); c=mix(c,vec3(0.62,0.72,0.84),f*0.8); gl_FragColor=vec4(c,1.0);} `;
for (const g of M.groups){
  const buf = await (await fetch(g.file)).arrayBuffer(); const a = new Float32Array(buf); const n=g.n;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(a.slice(0,n*3),3));
  geo.setAttribute('col', new THREE.BufferAttribute(a.slice(n*3,n*6),3));
  geo.setAttribute('uvA', new THREE.BufferAttribute(a.slice(n*6,n*8),2));
  geo.setAttribute('uvB', new THREE.BufferAttribute(a.slice(n*8,n*10),2));
  geo.computeVertexNormals();
  const u = {tA:{value:g.a?tex(g.a):null}, tB:{value:g.b?tex(g.b):null}, two:{value:g.b?1:0}, textured:{value:g.a?1:0}, cut:{value:g.cut?1:0}, flatc:{value:new THREE.Vector3(...g.flat)}};
  scene.add(new THREE.Mesh(geo, new THREE.ShaderMaterial({uniforms:u, vertexShader:vs, fragmentShader:fs, side:THREE.DoubleSide})));
}
await new Promise(res=>setTimeout(res, 1500)); r.render(scene, cam); await new Promise(res=>setTimeout(res, 300)); r.render(scene, cam);
window.DONE=true;
</script></body></html>"""


def render(section, stations, out, ahead=0.0, height=1.15, lateral=-1.2, w=1600, h=900, fov=62, yaw=0.0, reach=REACH):
    build = ROOT / "build" / section
    man = json.loads((build / "textures/materials.json").read_text())["materials"]
    kd = read_mtl(build)
    cl = list(csv.DictReader((build / "centreline.csv").open()))
    st = np.array([float(r["station_m"]) for r in cl])
    xyz = np.array([[float(r["x_east"]), float(r["z_up"]), -float(r["y_north"])] for r in cl])
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    web = ROOT / "build/.render"
    shutil.rmtree(web, ignore_errors=True)
    (web / "tex").mkdir(parents=True)
    os.symlink(three_dir(), web / "three")
    (web / "index.html").write_text(HTML)
    converted = set()

    def png(f):
        if f and f not in converted:
            src = build / "textures" / f
            if src.exists():
                Image.open(src).convert("RGBA").save(web / "tex" / (f + ".png"))
            converted.add(f)
        return (f + ".png") if f else None

    sector_km = 5.0
    files = sorted(build.glob("track_s*.obj")) + sorted(build.glob("scenery_s*.obj"))
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = lambda *a, **k: Quiet(*a, directory=str(web), **k)  # noqa: E731
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    from playwright.sync_api import sync_playwright
    shots = []
    with sync_playwright() as pw:
        exe = os.environ.get("CHROMIUM") or next((str(p) for p in Path("/opt/pw-browsers").glob("chromium-*/chrome-linux64/chrome")), None)
        br = pw.chromium.launch(executable_path=exe, args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        for s in stations:
            i = int(np.argmin(np.abs(st - s)))
            j = min(i + 25, len(st) - 1)
            fwd = xyz[j] - xyz[i]
            fwd[1] = 0
            fwd /= np.linalg.norm(fwd)
            left = np.array([fwd[2], 0, -fwd[0]])
            cam = xyz[i] + [0, height, 0] + left * lateral
            look = xyz[min(i + 40, len(st) - 1)] + [0, height * 0.9, 0] + left * lateral
            if yaw:   # turn the view: positive yaw looks to the driver's left
                v = look - cam
                c_, s_ = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
                f2 = np.array([v @ fwd, v @ left])
                look = cam + fwd * (f2[0] * c_ - f2[1] * s_) + left * (f2[0] * s_ + f2[1] * c_) + [0, v[1], 0]
            sec = int(s // (sector_km * 1000)) + 1
            groups = {}
            for f in files:
                n = int(f.stem.split("_s")[-1])
                if abs(n - sec) <= 1 or (sec <= 1 and n == 13) or (sec >= 13 and n == 1):
                    for mat, g in parse_obj(f, cam, reach).items():
                        G = groups.setdefault(mat, {"p": [], "c": [], "t": []})
                        for k in "pct":
                            G[k] += g[k]
            meta = []
            for gi, (mat, g) in enumerate(groups.items()):
                P = np.concatenate(g["p"]).astype(np.float32)
                C = np.concatenate(g["c"]).astype(np.float32)
                T = np.concatenate(g["t"]).astype(np.float64)
                e = man.get(mat, {})
                sa = e.get("uv", {}).get("UV_A", [1, 1])
                sb = e.get("uv", {}).get("UV_B", [1, 1])
                A = (T * sa).astype(np.float32)
                B = (T * sb).astype(np.float32)
                fn = f"g{gi}.bin"
                (web / fn).write_bytes(np.concatenate([P.ravel(), C.ravel(), A.ravel(), B.ravel()]).tobytes())
                slots = e.get("slots", {})
                a = slots.get("sBase") or (f"{mat}.tga" if (build / "textures" / f"{mat}.tga").exists() else None)
                b = slots.get("sBase1")
                meta.append({"file": fn, "n": len(P), "a": png(a), "b": png(b), "flat": kd.get(mat, [0.6, 0.6, 0.6]), "cut": e.get("kind") == "cutout"})
            (web / "scene.json").write_text(json.dumps({"w": w, "h": h, "fov": fov, "cam": cam.tolist(),
                                                         "look": look.tolist(), "groups": meta}))
            pg = br.new_page(viewport={"width": w, "height": h})
            pg.on("console", lambda m: m.type in ("error", "warning") and print("  browser:", m.text[:300]))
            pg.goto(f"http://127.0.0.1:{port}/index.html")
            pg.wait_for_function("window.DONE===true", timeout=600000)
            shot = out / f"view_{int(s):05d}.png"
            pg.screenshot(path=str(shot))
            pg.close()
            shots.append(shot)
            print(f"render {s:.0f} m: {sum(m['n'] for m in meta) // 3} triangles -> {shot}", flush=True)
        br.close()
    srv.shutdown()
    return shots


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("section")
    ap.add_argument("stations", nargs="+", type=float)
    ap.add_argument("--out", default=None)
    ap.add_argument("--yaw", type=float, default=0.0, help="turn the view, degrees (+ = left)")
    ap.add_argument("--reach", type=float, default=REACH, help="metres of scenery loaded round the camera")
    ap.add_argument("--height", type=float, default=1.15, help="eye height above the road, metres")
    a = ap.parse_args()
    render(a.section, a.stations, a.out or ROOT / "build" / a.section / "renders", yaw=a.yaw, reach=a.reach, height=a.height)
