"""Pack the rendered marshals (tools/render_marshals.py) for pipeline/crowds.py.

    python tools/pack_marshals.py [render_dir]      # default out/marshal_renders

assets/crowd/marshals.png       2048 x 512: the 8 static marshals at 256 x 512 (1 x 2 m), the crowd atlas's people cell;
                                pasted over the 8 marshal cells (p84..p91) when config/crowds.yaml marshals.look is on
assets/crowd/marshal_wave.png   2048 x (768 x frames): one row a frame, the 4 flag wavers at 512 x 768 (2 x 3 m) side by
                                side; pipeline/crowds.py wave_frames() cuts the animation's frames from it
assets/crowd/marshal_tabards.png  768 x 512: the 3 tabard marshals (render_marshals.py --tabard) at 256 x 512, pasted
                                over the marshal cells config/crowds.yaml marshals.tabards.cells names when it is on
Colour is bled into the clear pixels (crowds._finish) so mip-maps have no dark fringe. marshals.json beside it.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import crowds  # noqa: E402


def load(f, w, h):
    return crowds._finish(np.asarray(Image.open(f).convert("RGBA"), float) / 255, w, h)


def main(src=None):
    src = Path(src or ROOT / "out/marshal_renders")
    out = ROOT / "assets/crowd"
    out.mkdir(parents=True, exist_ok=True)
    st = sorted(src.glob("marshal_*.png"))
    if st:
        sheet = np.zeros((512, 256 * 8, 4))
        for k, f in enumerate(st[:8]):
            sheet[:, k * 256:(k + 1) * 256] = load(f, 256, 512)
        Image.fromarray((np.clip(sheet, 0, 1) * 255).astype(np.uint8), "RGBA").save(out / "marshals.png", optimize=True)
    tb = sorted(src.glob("tabard_*.png"))
    if tb:
        tsheet = np.zeros((512, 256 * len(tb), 4))
        for k, f in enumerate(tb):
            tsheet[:, k * 256:(k + 1) * 256] = load(f, 256, 512)
        Image.fromarray((np.clip(tsheet, 0, 1) * 255).astype(np.uint8), "RGBA").save(out / "marshal_tabards.png", optimize=True)
        if (src / "tabards.json").exists():
            shutil.copy2(src / "tabards.json", out / "marshal_tabards.json")
        print(f"marshals: {len(tb)} tabards -> {out / 'marshal_tabards.png'}")
    if not st:
        return                                  # a tabard-only render dir (render_marshals.py --tabard)
    n = len(sorted(src.glob("wave_0_*.png")))
    cw, ch = crowds.WAVE_CELL
    wave = np.zeros((ch * n, cw * crowds.WAVERS, 4))
    for c in range(crowds.WAVERS):
        for f in range(n):
            wave[f * ch:(f + 1) * ch, c * cw:(c + 1) * cw] = load(src / f"wave_{c}_{f:02d}.png", cw, ch)
    Image.fromarray((np.clip(wave, 0, 1) * 255).astype(np.uint8), "RGBA").save(out / "marshal_wave.png", optimize=True)
    if (src / "marshals.json").exists():
        shutil.copy2(src / "marshals.json", out / "marshals.json")
    print(f"marshals: {len(st[:8])} static -> {out / 'marshals.png'}; {crowds.WAVERS} wavers x {n} frames -> "
          f"{out / 'marshal_wave.png'} ({(out / 'marshal_wave.png').stat().st_size / 1e6:.1f} MB)")
    print(json.dumps(json.load(open(out / "marshals.json")))[:300] if (out / "marshals.json").exists() else "")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
