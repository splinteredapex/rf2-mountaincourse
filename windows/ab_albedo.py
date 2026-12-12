"""A/B the colour-space mark on the installed PBR road albedo maps, in place (review-v16a 2.1 a).

    python windows/ab_albedo.py plain     # unmarked DXT1/DXT5 header, as v16a and earlier
    python windows/ab_albedo.py srgb      # DX10 header, BC1/BC3 UNORM_SRGB, as the build writes them
    python windows/ab_albedo.py           # show which each file has
    python windows/ab_albedo.py oldshader # road broken (black, pink, chalky)? park the PBR material files: the old shader
    python windows/ab_albedo.py pbr       # put them back

Same compressed blocks either way; only the header changes, so the switch is instant and reversible.
Run it with the game closed. Reinstalling the track (windows/build_mod.py) puts the build's version back.
"""
import struct
import sys
from pathlib import Path

MAPS = Path(r"C:\Program Files (x86)\Steam\steamapps\common\rFactor 2\ModDev\Locations\SnaefellMountain\Assets\MAPs")
SRGB = {b"DXT1": 72, b"DXT5": 78}
PLAIN = {72: b"DXT1", 78: b"DXT5"}


def state(b: bytes) -> str:
    cc = b[84:88]
    if cc == b"DX10":
        return {72: "srgb (BC1)", 78: "srgb (BC3)"}.get(struct.unpack_from("<I", b, 128)[0], "dx10 other")
    return f"plain ({cc.decode('latin-1')})"


def convert(b: bytes, to: str) -> bytes:
    cc = b[84:88]
    if to == "srgb" and cc in SRGB:
        h = bytearray(b[:128])
        h[84:88] = b"DX10"
        return bytes(h) + struct.pack("<IIIII", SRGB[cc], 3, 0, 1, 0) + b[128:]
    if to == "plain" and cc == b"DX10":
        fmt = struct.unpack_from("<I", b, 128)[0]
        if fmt in PLAIN:
            h = bytearray(b[:128])
            h[84:88] = PLAIN[fmt]
            return bytes(h) + b[148:]
    return b


MATS = MAPS.parent / "Materials"
PARKED = Path(__file__).resolve().parents[1] / "out" / "backup" / "materials_parked"


def park(off: bool):
    """Move the PBR material JSONs out of ModDev (old-shader road; its maps are still installed) or back in."""
    src, dst = (MATS, PARKED) if off else (PARKED, MATS)
    dst.mkdir(parents=True, exist_ok=True)
    moved = [f.replace(dst / f.name) for f in sorted(src.glob("*.json"))] if src.exists() else []
    print(f"{len(moved)} material files moved to {dst}" + ("" if moved else " (none found)"))


def main():
    to = sys.argv[1] if len(sys.argv) > 1 else None
    if to in ("oldshader", "pbr"):
        return park(to == "oldshader")
    if to not in (None, "plain", "srgb"):
        sys.exit("mode: plain, srgb, oldshader or pbr")
    files = sorted(MAPS.glob("smc_*_Albr.dds"))
    if not files:
        sys.exit(f"no smc_*_Albr.dds in {MAPS}")
    for f in files:
        b = f.read_bytes()
        if to in ("plain", "srgb"):
            nb = convert(b, to)
            if nb != b:
                f.write_bytes(nb)
            b = nb
        print(f"{f.name:40s} {state(b)}")


if __name__ == "__main__":
    main()
