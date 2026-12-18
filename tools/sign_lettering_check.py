"""Drawn sign lettering: does every branding panel read as config/branding.yaml says, the right way up and round?

    python tools/sign_lettering_check.py [<build dir>] [--csv out.csv]

T-042 (Chris, 17 Dec drive: the Parliament Square sign read "Kestrel Insuraurance" though the config says Kestrel
Insurance). Two checks:

1. Panels: each committed panel (assets/branding/panels/<id>.png) against a fresh render of its config text. A panel
   left stale after a config change, or rendered with a missing font, differs.
2. Faces (when a build is given): every face of material bld_brand in the build's OBJ files. Each triangle's UVs must lie
   inside one panel's cell of the atlas (a face across two cells shows parts of two signs, so letters repeat or go
   missing); the panel's up must point up (not upside down or on its side); its letters must run left to right seen
   from the side the face shows (not mirrored); and its width over height in the world must match the panel's size_m
   within 6 % (not squeezed).

Exit code 1 when anything is found.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import branding  # noqa: E402

EPS_UV = 2e-4


def _missing_font(spec, C):
    """The first-choice font of a text item of the panel that this machine lacks (the panel was rendered with it), or
    None. Such a panel cannot be re-rendered here to compare (Ginger Hall's blackletter comes from BRANDING_FONTS)."""
    fonts = C.get("fonts") or {}
    for it in spec.get("items", []):
        if "text" in it:
            first = fonts.get(it.get("font", "sans"), [it.get("font", "arial.ttf")])[0]
            if not any((d / first).exists() for d in branding.FONT_DIRS):
                return first
    return None


def panel_faults(tol=4.0, skipped=None):
    """[(panel id, what)] for committed panels that differ from a fresh render of config/branding.yaml. Panels whose
    font is not installed here are listed in `skipped` instead."""
    out = []
    C = branding.config()
    for pid, spec in (C.get("panels") or {}).items():
        mf = _missing_font(spec, C)
        if mf:
            if skipped is not None:
                skipped.append((pid, mf))
            continue
        p = branding.PANELS / f"{pid}.png"
        if not p.exists():
            out.append((pid, "no committed panel image"))
            continue
        from PIL import Image
        have = np.asarray(Image.open(p).convert("RGBA"), float)
        want = np.asarray(branding.render_panel(pid, spec, C), float)
        if have.shape != want.shape:
            out.append((pid, f"size {have.shape[1]}x{have.shape[0]}, config gives {want.shape[1]}x{want.shape[0]}"))
        elif np.abs(have - want).mean() > tol:
            out.append((pid, f"image differs from the config text (mean {np.abs(have - want).mean():.1f} of 255)"))
    return out


def read_brand_faces(path, material=branding.MATERIAL):
    """[(object name, [(xyz east, north, up), uv] * 3)] for the triangles of `material` in an OBJ file."""
    V, T, tris, cur, mat = [], [], [], None, None
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            c = line[:2]
            if c == "v ":
                p = line.split()
                V.append((float(p[1]), -float(p[3]), float(p[2])))
            elif c == "vt":
                p = line.split()
                T.append((float(p[1]), float(p[2])))
            elif c == "o ":
                cur = line.split()[1]
            elif line.startswith("usemtl "):
                mat = line.split()[1]
            elif c == "f " and mat == material:
                ix = [t.split("/") for t in line.split()[1:]]
                pts = [(V[int(a[0]) - 1], T[int(a[1]) - 1] if len(a) > 1 and a[1] else (0.0, 0.0)) for a in ix]
                for k in range(1, len(pts) - 1):
                    tris.append((cur, [pts[0], pts[k], pts[k + 1]]))
    return tris


def face_faults(build):
    """(triangles checked, [(object, east, north, panel, what)])."""
    _, cells = branding.atlas()
    aspect = {pid: branding.aspect(pid) for pid in cells}
    out, n = [], 0
    build = Path(build)
    for f in sorted(build.glob("*.obj")):
        for name, tri in read_brand_faces(f):
            n += 1
            P = np.array([t[0] for t in tri], float)
            UV = np.array([t[1] for t in tri], float)
            c = P.mean(axis=0)
            hit = [pid for pid, (u0, v0, u1, v1) in cells.items()
                   if (UV[:, 0] >= u0 - EPS_UV).all() and (UV[:, 0] <= u1 + EPS_UV).all()
                   and (UV[:, 1] >= v0 - EPS_UV).all() and (UV[:, 1] <= v1 + EPS_UV).all()]
            if not hit:
                out.append((name, c[0], c[1], "", "UVs not inside one panel's cell"))
                continue
            pid = hit[0]
            # world direction of +u (the letters' run) and +v (up the panel) across the triangle
            dP = np.array([P[1] - P[0], P[2] - P[0]])
            dT = np.array([UV[1] - UV[0], UV[2] - UV[0]])
            det = np.linalg.det(dT)
            if abs(det) < 1e-12:
                out.append((name, c[0], c[1], pid, "UVs collapsed"))
                continue
            G = np.linalg.solve(dT, dP)                 # rows: dP/du, dP/dv
            du, dv = G[0], G[1]
            nrm = np.cross(dP[0], dP[1])
            nrm /= max(np.linalg.norm(nrm), 1e-12)
            up = dv / max(np.linalg.norm(dv), 1e-12)
            if abs(nrm[2]) < 0.9 and up[2] < 0.5:     # an upright panel: its top must point up
                out.append((name, c[0], c[1], pid, f"panel not upright (up . z = {up[2]:.2f})"))
            if np.dot(np.cross(du, dv), nrm) < 0:
                out.append((name, c[0], c[1], pid, "letters mirrored seen from the front"))
            u0, v0, u1, v1 = cells[pid]
            wh = (np.linalg.norm(du) * (u1 - u0)) / max(np.linalg.norm(dv) * (v1 - v0), 1e-12)
            if abs(wh / aspect[pid] - 1) > 0.06:
                out.append((name, c[0], c[1], pid, f"width over height {wh:.2f}, panel {aspect[pid]:.2f}"))
    return n, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build", nargs="?")
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()
    skipped = []
    bad = panel_faults(skipped=skipped)
    for pid, what in bad:
        print(f"panel {pid}: {what}")
    for pid, font in skipped:
        print(f"panel {pid}: not compared, its font {font} is not installed here (BRANDING_FONTS)")
    n_p = len(branding.config().get("panels") or {})
    print(f"panels: {n_p - len(skipped)} of {n_p} compared with config/branding.yaml, {len(bad)} differ")
    rows = []
    if a.build:
        n, rows = face_faults(a.build)
        for name, e, nn, pid, what in rows:
            print(f"{name} ({e:.0f}, {nn:.0f}) {pid}: {what}")
        print(f"faces: {n} bld_brand triangles checked, {len(rows)} faults")
        if a.csv:
            with open(a.csv, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["object", "east", "north", "panel", "fault"])
                w.writerows(rows)
    sys.exit(1 if bad or rows else 0)


if __name__ == "__main__":
    main()
