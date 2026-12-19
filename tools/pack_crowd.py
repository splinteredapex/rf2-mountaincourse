"""Pack the rendered crowd (tools/render_crowd.py) into assets/crowd/people.png for pipeline/crowds.py.

    python tools/pack_crowd.py [render_dir]      # default out/crowd_renders

Layout (4096 x 3840): rows 0-5, 16 per row, the 96 people's main view at 256 x 512 (front; the back view for
crowds.BACKS, 48-63); rows below, 32 per row, each person's side view at 128 x 256. Colour is bled into the
clear pixels (crowds._finish) so mip-maps have no dark fringe. people.json beside it says who is who.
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

FRONT, SIDE = (256, 512), (128, 256)


def main(src=None):
    src = Path(src or ROOT / "out/crowd_renders")
    out = ROOT / "assets/crowd"
    out.mkdir(parents=True, exist_ok=True)
    sheet = np.zeros((6 * FRONT[1] + 3 * SIDE[1], 16 * FRONT[0], 4))
    for i in range(96):
        main_view = "back" if i in crowds.BACKS else "front"
        for view, (w, h), (x, y) in ((main_view, FRONT, ((i % 16) * FRONT[0], (i // 16) * FRONT[1])),
                                     ("side", SIDE, ((i % 32) * SIDE[0], 6 * FRONT[1] + (i // 32) * SIDE[1]))):
            f = src / f"person_{i:03d}_{view}.png"
            im = np.asarray(Image.open(f).convert("RGBA"), float) / 255
            sheet[y:y + h, x:x + w] = crowds._finish(im, w, h)
    Image.fromarray((np.clip(sheet, 0, 1) * 255).astype(np.uint8), "RGBA").save(out / "people.png", optimize=True)
    if (src / "people.json").exists():
        shutil.copy2(src / "people.json", out / "people.json")
    print(f"crowd: 96 people -> {out / 'people.png'} ({(out / 'people.png').stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
