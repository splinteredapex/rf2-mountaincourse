"""Flags that fly: a looping wave drawn into an animated texture (Chris, 11 Dec 2026: "all flags need to
look dynamic").

    python pipeline/flags.py            # writes out/flags_preview.png (every frame of every flag)

The flags on poles (campsites, pubs, car parks, stands; pipeline/crowds.py `flagpole`) are one
double-sided card each. The card stays still; its texture is a sequence of frames of the cloth rippling,
played in a loop by the game (GMT texture animation, type "Texture", sub-type "Cycle"; the frames are
`flag_anim00.dds` .. `flag_animNN.dds`, set up by windows/export_gmt.py from the material's `anim` entry).
The silhouette moves too: the fly end lifts, drops and shortens as the wave runs through it.

The wave is a travelling sine along the flag, growing from the hoist (held at the pole) to the fly, with a
second, faster ripple across it and a droop that breathes; every term repeats exactly over one period, so
the loop has no jump. Rendered looking straight at the flag (orthographic), lit from the upper front, with
a little sheen on the crests. Designs: pipeline/crowds.py `draw_flag` (our own drawings).

Knobs: config/crowds.yaml `flags` (anim_frames, anim_fps, wave_*). ESTIMATED: wave shape and speed, from
general flag motion in a 15 to 30 km/h breeze; to be judged in the game.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

MAT = "flag_anim"                    # material of the flying flags; frames flag_anim00.dds ..
PHASES = 4                          # flag_anim_p0..p3: the same frames, the loop started a quarter apart


def phase_mat(k):
    """Material of a flag whose loop starts k quarters in (windows/export_gmt.py rotates the frame sequence)."""
    return f"{MAT}_p{int(k) % PHASES}"
NAMES = ("flag_manx", "flag_union", "flag_ireland", "flag_chequered")
FLAG_M = (1.5, 0.75)                 # cloth length (hoist to fly) and depth, metres
CARD_M = (1.6, 0.8)                  # card the flag is drawn on (room for the wave to rise and fall)
CELL = (512, 256)                    # pixels per flag per frame; four flags in a 2 x 2 atlas
DEFAULTS = {"anim_frames": 12, "anim_fps": 12.0, "wave_count": 1.6, "wave_amp_m": 0.24, "ripple_amp_m": 0.05,
            "droop_m": 0.09, "cloth": True, "cloth_segments": 6, "cloth_rows": 2, "cloth_amp_m": 0.10,
            "cloth_waves": 1.3, "cloth_droop_m": 0.06}


def cloth_quads(b0, along, up, nrm, uvr, c=None):
    """The flying flag's mesh: a still cloth caught mid-wave, so it reads as cloth even where the game does not play
    the frames (Chris, 13 Dec 0.19.2 lap: "flags are still rigid"; the drawn wave moves over it where it does).
    A grid `cloth_segments` along (hoist at b0, fly along `along`) by `cloth_rows` down; each point pushed along
    `nrm` by a sine of `cloth_waves` waves whose depth grows from nothing at the pole to `cloth_amp_m` at the fly,
    the fly end dropping `cloth_droop_m` and pulled in a little where the cloth folds. Returns (corners, uv) quads,
    one face each: draw both sides. cloth: false = the 3-panel S of v16p (12 triangles); on: segments x rows x 4.
    ESTIMATED shape."""
    c = {**DEFAULTS, **(c or config())}
    w, hh = CARD_M
    u0, v0, u1, v1 = uvr
    b0, along, up, nrm = (np.asarray(v, float) for v in (b0, along, up, nrm))
    if not c.get("cloth", True):
        bend = [0.0, 0.07 * w, -0.05 * w, 0.06 * w]
        out = []
        for j in range(3):
            a_, b_ = j / 3, (j + 1) / 3
            pa, pb = b0 + along * w * a_ + nrm * bend[j], b0 + along * w * b_ + nrm * bend[j + 1]
            out.append(([pa, pb, pb + up * hh, pa + up * hh],
                        [(u0 + (u1 - u0) * a_, v0), (u0 + (u1 - u0) * b_, v0), (u0 + (u1 - u0) * b_, v1), (u0 + (u1 - u0) * a_, v1)]))
        return out
    ns, nr = int(c["cloth_segments"]), int(c["cloth_rows"])
    amp, waves, droop = float(c["cloth_amp_m"]), float(c["cloth_waves"]), float(c["cloth_droop_m"])
    P = np.zeros((nr + 1, ns + 1, 3))
    UV = np.zeros((nr + 1, ns + 1, 2))
    for i in range(nr + 1):
        v = i / nr                                            # 0 at the foot of the card, 1 at its top
        for j in range(ns + 1):
            s = j / ns
            z = amp * s ** 1.2 * math.sin(2 * math.pi * waves * s + 0.5 * v)
            pull = 0.12 * abs(z)                              # a fold takes up length along the flag
            P[i, j] = b0 + along * (w * s - pull) + up * (hh * v - droop * s ** 2) + nrm * z
            UV[i, j] = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * v)
    out = []
    for i in range(nr):
        for j in range(ns):
            idx = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            out.append(([P[k] for k in idx], [tuple(UV[k]) for k in idx]))
    return out


def cell_uv(name, pad=1.0):
    """(u0, v0, u1, v1) of a flag in the frame atlas, OBJ v up."""
    k = NAMES.index(name)
    W, H = 2 * CELL[0], 2 * CELL[1]
    x, y = (k % 2) * CELL[0], (k // 2) * CELL[1]
    return ((x + pad) / W, 1 - (y + CELL[1] - pad) / H, (x + CELL[0] - pad) / W, 1 - (y + pad) / H)


def design(name, S=2):
    """The flat flag, RGB floats, (CELL * S) wide, from crowds.draw_flag."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import crowds
    w, h = CELL[0] * S, CELL[1] * S
    rgba = crowds.draw_flag(name, np.random.default_rng(0), size=(w, h), shade=False)
    return rgba[..., :3]


def render(img, t, c, S=2):
    """One frame of one flag, RGBA floats at CELL size. t in [0, 1): phase of the loop."""
    L, D = FLAG_M
    cw, ch = CELL[0] * S, CELL[1] * S
    ppm = cw / CARD_M[0]
    nu, nv = int(L * ppm * 2.2), int(D * ppm * 2.2)
    u = np.linspace(0, L, nu)[None, :]
    v = np.linspace(0, D, nv)[:, None]
    s = u / L
    tau = 2 * math.pi * t
    k = float(c["wave_count"])
    amp = float(c["wave_amp_m"]) * s ** 1.3
    z = amp * np.sin(2 * math.pi * k * s - tau + 0.6 * v / D) \
        + float(c["ripple_amp_m"]) * s * np.sin(2 * math.pi * (2.6 * s + 1.1 * v / D) - 2 * tau)
    # the cloth keeps its length: where it is steep it covers less ground along the flag
    zu = np.gradient(z, u[0], axis=1)
    x = np.concatenate([np.zeros((nv, 1)), np.cumsum((1 / np.sqrt(1 + zu ** 2))[:, 1:] * np.diff(u[0]), axis=1)], axis=1)
    droop = float(c["droop_m"]) * s ** 2 * (1.0 + 0.35 * np.sin(tau + 1.0))
    y = v - droop + 0.012 * s * np.sin(2 * math.pi * 1.3 * s - tau)
    # normal of the surface z(x, y), lit from the upper front; both faces show the same picture
    zy = np.gradient(z, v[:, 0], axis=0)
    n = np.dstack([-zu, -zy, np.ones_like(z)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    light = np.array([-0.35, 0.55, 0.76])
    light /= np.linalg.norm(light)
    lam = np.abs(n @ light)
    half = light + np.array([0, 0, 1.0])
    half /= np.linalg.norm(half)
    sheen = np.abs(n @ half) ** 40
    shade = (0.28 + 0.82 * lam)[..., None]
    src = img[((1 - v[:, 0] / D) * (img.shape[0] - 1)).astype(int)][:, (s[0] * (img.shape[1] - 1)).astype(int)]
    col = np.clip(src * shade + 0.10 * sheen[..., None], 0, 1)
    # splat, nearest the viewer wins
    top = (CARD_M[1] - D) / 2 + 0.01
    px = np.clip((x * ppm).astype(int), 0, cw - 1).ravel()
    py = np.clip(((top + D - y) * ppm).astype(int), 0, ch - 1).ravel()
    order = np.argsort(z.ravel())
    out = np.zeros((ch, cw, 4))
    out[py[order], px[order], :3] = col.reshape(-1, 3)[order]
    out[py[order], px[order], 3] = 1.0
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import crowds
    return crowds._finish(out, CELL[0], CELL[1])


def frames(c=None):
    """The animation: a list of RGBA atlases (2 x CELL), one per frame."""
    c = {**DEFAULTS, **(c or {})}
    n = int(c["anim_frames"])
    designs = {nm: design(nm) for nm in NAMES}
    out = []
    for f in range(n):
        atlas = np.zeros((2 * CELL[1], 2 * CELL[0], 4))
        for k, nm in enumerate(NAMES):
            x, y = (k % 2) * CELL[0], (k // 2) * CELL[1]
            atlas[y:y + CELL[1], x:x + CELL[0]] = render(designs[nm], f / n, c)
        out.append(atlas)
    return out


def config():
    import yaml
    p = Path(__file__).resolve().parents[1] / "config/crowds.yaml"
    return {**DEFAULTS, **((yaml.safe_load(p.read_text()) or {}).get("flags") or {})}


def main():
    from PIL import Image
    fr = frames(config())
    sheet = np.concatenate(fr[: min(len(fr), 6)], axis=0)
    bg = np.ones_like(sheet[..., :3]) * np.array([0.55, 0.70, 0.85])
    rgb = sheet[..., :3] * sheet[..., 3:] + bg * (1 - sheet[..., 3:])
    out = Path(__file__).resolve().parents[1] / "out/flags_preview.png"
    out.parent.mkdir(exist_ok=True)
    Image.fromarray((rgb * 255).astype(np.uint8)).save(out)
    print(f"flags: {len(fr)} frames, preview of the first {min(len(fr), 6)} -> {out}")


if __name__ == "__main__":
    main()
