"""Write the track's terrain data file (.tdf): grip and feel per surface.

    python pipeline/tdf.py <stock.tdf> <out.tdf> [--objects build/lap/objects.csv]

The game's own .tdf is the base: it is copied whole, so every sound, spray and feedback setting stays
as Studio-397 wrote it. config/surfaces.yaml then says which of our materials use which stock surface,
and which values to change. Needs a stock .tdf from an rFactor 2 install, so it runs on Windows
(windows/build_mod.py calls it).

How surfaces are written:
- A surface with no `set` adds its material names to the stock block's `Materials=` line.
- A surface with `set` gets a block of its own: a copy of the stock block with only our materials on
  its `Materials=` line and the `set` values written over it. These blocks go before the stock ones.

STATUS: tested against a made-up .tdf only (tests/test_tdf.py). Two things to confirm in the game:
the key names in `set` (Dry, Wet, BumpAmp, BumpWavelen, Resistance) against the stock file, which
this script checks and reports, and that a material name which also contains a stock token (for
example `road_pitlane` contains `road`) takes the first block that names it. The script lists every
such overlap.
"""
from __future__ import annotations
import csv, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
BLOCK = re.compile(r"(?m)^(?=[ \t]*\[FEEDBACK\])")
MATERIALS = re.compile(r"(?m)^([ \t]*Materials[ \t]*=[ \t]*)(.+?)[ \t]*$")


def load_surfaces(path=None) -> dict:
    """config/surfaces.yaml's `surfaces`, with its `soft_pads` and `soft_hedges` switches applied: when one is
    enabled, the materials it lists leave whatever surface names them and join its `surface` (Chris, 13 Dec card:
    pole pads and red-and-white blocks give like the air fences; Chris, 18 Dec, drive of 0.39.1: "Hedge collisions
    are too strong", T-079). collision.py, rf2_files.py and this script all read it here, so the collision
    response, the surface check and the .tdf agree."""
    data = yaml.safe_load(Path(path or ROOT / "config/surfaces.yaml").read_text()) or {}
    surfaces = {k: dict(v, materials=list(v.get("materials") or [])) for k, v in (data.get("surfaces") or {}).items()}
    for switch in ("soft_pads", "soft_hedges"):             # soft_hedges (T-079): hedge leaves give, as the pads do
        soft = data.get(switch) or {}
        if soft.get("enabled") and soft.get("surface") in surfaces:
            move = list(soft.get("materials") or [])
            for s in surfaces.values():
                s["materials"] = [m for m in s["materials"] if m not in move]
            surfaces[soft["surface"]]["materials"] += move
    return surfaces


def build(stock_text: str, surfaces: dict, used: set[str] | None = None):
    """Returns (tdf text, notes). `used` limits the materials written to those the build has."""
    chunks = BLOCK.split(stock_text)
    head, blocks = chunks[0], chunks[1:]
    stock_blocks = list(blocks)
    tokens = []                                             # Materials= value of each stock block
    for b in blocks:
        m = MATERIALS.search(b)
        tokens.append(m.group(2).strip() if m else None)
    notes, own = [], []
    for name, s in surfaces.items():
        mats = [m for m in s["materials"] if used is None or m in used]
        if not mats:
            continue
        if s["stock"] not in tokens:
            raise SystemExit(f"surface {name}: the stock .tdf has no block with Materials={s['stock']} "
                             f"(it has: {', '.join(t for t in tokens if t)})")
        i = tokens.index(s["stock"])
        if not s.get("set"):
            blocks[i] = MATERIALS.sub(lambda m: m.group(1) + m.group(2) + "," + ",".join(mats), blocks[i], count=1)
            continue
        # start from the untouched stock block, not one we already added names to
        block = MATERIALS.sub(lambda m: m.group(1) + ",".join(mats), stock_blocks[i], count=1)
        for key, val in s["set"].items():
            pat = re.compile(rf"(?m)\b({re.escape(key)}[ \t]*=[ \t]*)([A-Za-z_][A-Za-z0-9_]*|-?[\d.]+)")
            block, n = pat.subn(lambda m: f"{m.group(1)}{val}", block, count=1)
            if n == 0:
                notes.append(f"surface {name}: the stock block has no {key}= to change (value {val} not written)")
        own.append(f"// {name}: copy of the stock '{s['stock']}' surface, values from config/surfaces.yaml\n" + block)
    # material names that also contain another block's token
    ours = {m: n for n, s in surfaces.items() for m in s["materials"] if used is None or m in used}
    for mat, sname in sorted(ours.items()):
        for tok_line in tokens:
            for tok in (tok_line or "").split(","):
                tok = tok.strip()
                if tok and tok.lower() in mat.lower() and (tok_line != surfaces[sname]["stock"] or surfaces[sname].get("set")):
                    notes.append(f"material {mat} (surface {sname}) also contains the stock token '{tok}'")
    return head + "".join(own) + "".join(blocks), sorted(set(notes))


def set_trackvars(text: str, values: dict):
    """Write values over the [TRACKVARS] names the stock file defines (RoadDryGrip and so on)."""
    notes = []
    for key, val in (values or {}).items():
        pat = re.compile(rf"(?m)^([ \t]*{re.escape(key)}[ \t]*=[ \t]*)(-?[\d.]+)")
        text, n = pat.subn(lambda m: f"{m.group(1)}{val}", text, count=1)
        if n == 0:
            notes.append(f"trackvars: the stock .tdf has no {key}= line (value {val} not written)")
    return text, notes


def main(stock: str, out: str, objects: str | None = None, config: str | None = None):
    surfaces = load_surfaces(config)
    used = None
    if objects and Path(objects).exists():
        with open(objects, newline="") as f:
            used = {r["material"] for r in csv.DictReader(f) if r["collide"] == "True"}
    text, notes = build(Path(stock).read_text(encoding="latin-1"), surfaces, used)
    track_path = ROOT / "config/track.yaml"
    if track_path.exists():
        tv = (yaml.safe_load(track_path.read_text()).get("real_road") or {}).get("trackvars")
        text, more = set_trackvars(text, tv)
        notes = notes + more
    with open(out, "w", encoding="latin-1", newline="\r\n") as fh:
        fh.write(f"// Based on the stock {Path(stock).name}; surfaces from config/surfaces.yaml (pipeline/tdf.py).\n")
        fh.write(text if text.endswith("\n") else text + "\n")
    print(f"wrote {out}")
    for n in notes:
        print("  note: " + n)
    return notes


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("stock")
    ap.add_argument("out")
    ap.add_argument("--objects", default=None)
    ap.add_argument("--config", default=None)
    a = ap.parse_args()
    main(a.stock, a.out, a.objects, a.config)
