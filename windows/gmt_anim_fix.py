"""Animated textures in exported GMTs: write the number of frame images where the game reads it.

    python windows/gmt_anim_fix.py <Assets dir>      # patches <Assets>/GMTs in place, using <Assets>/MAPs
    python windows/gmt_anim_fix.py <Assets dir> --check

Why (Chris, 0.19.2 lap, 13 Dec, and every run since v16k: "flags are still rigid"). A texture stage in a GMT stores,
after its texture name and MIP level (-1), four fields: N, the frame-list length, the frame list, the sub-type and
the frequency. Every animated texture in the stock content ModDev holds in plain form has N = the number of frame
images on disk (base name + two digits):

    Joesville Flag_01.gmt   Flag_Norm.png    N 61, list 0..60, Cycle (1), 60.0   61 files Flag_Norm00..60
    LochDrummond Corner/StarterWorker  MARSHALFLAG.DDS  N 11, list 0..11, Event (6)  11 files MARSHALFLAG00..10
    LochDrummond DigitalFlag_00x       DIGITALFLAG.dds  N 13, list 0..13, Event (6)  13 files DIGITALFLAG00..12
    Joesville SFTower / LochDrummond PitLight*   rdlt, grlt, ylolt   N 2, two files each
    SkipBarber RTER_*_RIM*.GMT         RTER_RIM.DDS     N 6, 6 files RTER_RIM00..05

The Studio-397 Blender add-on writes its "Animation" enum there instead (Texture = 2), so our flags told the game
they had 2 images out of 12: at best a two-frame flicker of nearly the same cloth, which reads as rigid. This pass
sets N to the frames found in MAPs (<stem>00, <stem>01, ...; the name the game builds from the texture's stem),
only on stages whose record parses as an animation (frame list and sub-type in range). Idempotent.
"""
from __future__ import annotations

import os
import re
import struct
import sys

SUBTYPES = {0, 1, 2, 3, 4, 6, 7, 257}
NAME = re.compile(rb"([\w\-]+)\.(dds|tga|png|bmp)\x00", re.I)


def frame_count(stem: str, maps_lower: set) -> int:
    n = 0
    while f"{stem}{n:02d}".lower() in maps_lower:
        n += 1
    return n


def stages(data: bytes):
    """(offset of N, N, frame-list length, stem) for every texture stage that parses as an animation."""
    for m in NAME.finditer(data):
        j = data.find(b"\xff\xff\xff\xff", m.end(), m.end() + 96)
        if j < 0 or j + 12 > len(data):
            continue
        a, n = struct.unpack_from("<iI", data, j + 4)
        if a == 1 or not 0 < n <= 512 or j + 20 + 4 * n > len(data):
            continue
        fr = struct.unpack_from(f"<{n}i", data, j + 12)
        sub, = struct.unpack_from("<i", data, j + 12 + 4 * n)
        if not all(0 <= f < 512 for f in fr) or sub not in SUBTYPES:
            continue
        yield j + 4, a, n, m.group(1).decode("ascii", "replace")


def patch(assets: str, check=False) -> dict:
    gmts, maps = os.path.join(assets, "GMTs"), os.path.join(assets, "MAPs")
    maps_lower = {os.path.splitext(f)[0].lower() for f in os.listdir(maps)} if os.path.isdir(maps) else set()
    out = {"files": 0, "stages": 0, "patched": 0, "no_frames": 0, "examples": []}
    for fn in sorted(os.listdir(gmts)):
        if not fn.lower().endswith(".gmt"):
            continue
        p = os.path.join(gmts, fn)
        data = bytearray(open(p, "rb").read())
        changed = False
        for off, a, n, stem in list(stages(bytes(data))):
            out["stages"] += 1
            k = frame_count(stem, maps_lower)
            if k == 0:
                out["no_frames"] += 1
                continue
            if a != k:
                if len(out["examples"]) < 4:
                    out["examples"].append(f"{fn}: {stem} {a} -> {k} (list {n})")
                if not check:
                    struct.pack_into("<i", data, off, k)
                    changed = True
                out["patched"] += 1
        if changed:
            open(p, "wb").write(bytes(data))
            out["files"] += 1
    return out


if __name__ == "__main__":
    r = patch(sys.argv[1], check="--check" in sys.argv)
    print(f"GMT texture animation: {r['stages']} animated stages, {r['patched']} "
          f"{'to patch' if '--check' in sys.argv else 'patched'} in {r['files']} files, "
          f"{r['no_frames']} without frame files; {'; '.join(r['examples'])}")
