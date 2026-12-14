"""Sign faces: every face is drawn, packed without overlap, has a back, and keys are stable."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from sign_faces import Faces, SYMBOLS  # noqa: E402


def test_atlas_packs_every_face():
    F = Faces(px_per_m=128)
    keys = [F.add("warn", 0.866, 0.75, symbol=s) for s in SYMBOLS]
    keys += [F.add("speed", 0.6, 0.6, mph=m) for m in (20, 30, 40, 50, 60)]
    keys += [F.add("national", 0.6, 0.6), F.add("give_way", 0.866, 0.75), F.add("stop", 0.75, 0.75),
             F.add("chevron", 1.2, 0.4, right=True, colour="black"),
             F.add("place", 1.5, 0.6, lines=("Kirk Michael", "Balley Keeill Vaayl"), x_m=0.1, italic_last=True),
             F.add("direction", 1.4, 0.4, text="Peel", ref="A1", right=False, x_m=0.1),
             F.add("direction", 1.4, 0.4, text="Peel", ref="A1", right=True, x_m=0.1, style="green")]
    assert F.add("speed", 0.6, 0.6, mph=30) in keys          # same parameters, same face
    img = F.pack()
    assert img.shape[1] == 2048 and img.shape[0] & (img.shape[0] - 1) == 0
    boxes = []
    for k in keys:
        for kk in (k, F.back(k)):
            u0, v0, u1, v1 = F.uv(kk)
            assert 0 <= u0 < u1 <= 1 and 0 <= v0 < v1 <= 1
        px, py, w, h = F.rects[k]
        boxes.append((px, py, px + w, py + h))
        assert img[py + h // 2, px + w // 2, 3] == 255           # the middle of every face is opaque
    for a in range(len(boxes)):
        for b in range(a + 1, len(boxes)):
            A, B = boxes[a], boxes[b]
            assert A[2] <= B[0] or B[2] <= A[0] or A[3] <= B[1] or B[3] <= A[1]
    # a warning triangle's corners are transparent (cut-out outline)
    px, py, w, h = F.rects[keys[0]]
    assert img[py + 2, px + 2, 3] == 0
    assert np.all(img[..., 3][img[..., 3] > 0] > 0)
