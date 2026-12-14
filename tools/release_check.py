"""Release guard: does a build hold textures made from private/ files (partner boards, the banner print)?

    python tools/release_check.py <build folder or zip>                    # list them; exit 1 if any
    python tools/release_check.py <build folder or zip> --public <out>     # write a public variant with plain fallbacks

Partner hoarding boards (private/hoardings/ad_NN.png, made from partner logos) and, from 0.31.0, the race-day banner
print (private/brand_art/banner_print.png: materials ad_banner_print and ad_banner_print_soft) are fine in ModDev
but must never go into a public GitHub release zip (CLAUDE.md, "Releases only for milestones"). Run this on the
zip before `gh release create`; see docs/release.md.

What counts as private comes from the pipeline's own record, not from a list here:
  * textures/private_sources.csv (pipeline/textures.py, every texture run from 0.31.0): material, DDS, private file.
    When the package holds one, it is the record.
  * Builds before the record (0.30.0 and older): materials.json, with pipeline/textures.py's own rule for boards:
    an advert (detail "advert", ad_NN / af_ad_NN) prints private/hoardings/<art>.png unless its art is a house board in
    assets/hoardings (the public set), and any material whose source names private/ is private. Without materials.json
    (an exported Assets folder) the same rule runs on the DDS names (c_ad_NN.dds, c_ad_banner_print.dds).
A DDS counts as present wherever it sits in the folder or zip (build/lap/textures, out/<venue>/Assets, ModDev).
.mas and .rfcmp archives cannot be looked into here, so they fail the check (check the loose files they came from).

--public <out>: a copy of the folder (or a new zip) with each private colour map rewritten as the pipeline's own
plain fallback (pipeline/textures.py advert/banner_print with allow_private=False: the house art if the slot has one,
else the plain grey board; the banner print's `fallback` colour), materials.json sources updated, and
private_sources.csv emptied (header only) plus public_fallbacks.csv saying what was swapped. The variant is checked
again before this exits 0.

Exit codes: 0 clean (or the public variant made and clean), 1 private content found (or unchecked archives),
2 usage error.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
RECORD = "private_sources.csv"
FALLBACKS = "public_fallbacks.csv"
ARCHIVES = (".mas", ".rfcmp")
BANNER_DDS = "c_ad_banner_print.dds"


# ---------------------------------------------------------------- reading a package (folder or zip)
class Package:
    """Files of a build folder or zip, by path relative to its top (posix)."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.is_zip = self.path.is_file() and zipfile.is_zipfile(self.path)
        if self.is_zip:
            with zipfile.ZipFile(self.path) as z:
                self.names = [n for n in z.namelist() if not n.endswith("/")]
        elif self.path.is_dir():
            self.names = sorted(p.relative_to(self.path).as_posix() for p in self.path.rglob("*") if p.is_file())
        else:
            raise SystemExit(f"{path}: not a folder or a zip")

    def read(self, name: str) -> bytes:
        if self.is_zip:
            with zipfile.ZipFile(self.path) as z:
                return z.read(name)
        return (self.path / name).read_bytes()

    def find(self, base: str) -> list[str]:
        """Every file whose own name is `base` (case-insensitive, as Windows and the game treat names)."""
        return [n for n in self.names if PurePosixPath(n).name.lower() == base.lower()]


def _house_art() -> set[str]:
    """Slots with public art: assets/hoardings/<slot>.png (house boards, committed)."""
    return {p.stem for p in (ROOT / "assets/hoardings").glob("*.png")}


def _advert_art(material: str) -> str | None:
    """The art slot an advert material prints (pipeline/textures.py advert: af_ boards print the same art)."""
    art = material.removeprefix("af_")
    return art if art.startswith("ad_") else None


def private_items(pkg: Package):
    """([(material, dds, private source)], how it was found). One row per material; dds = the colour map's name."""
    records = pkg.find(RECORD)
    if records:
        rows = []
        for r in records:
            rows += [(x["material"], x["dds"], x["private_source"])
                     for x in csv.DictReader(io.StringIO(pkg.read(r).decode("utf-8-sig")))]
        return rows, f"record ({', '.join(records)})"
    house = _house_art()
    mjs = pkg.find("materials.json")
    rows = []
    if mjs:
        for mj in mjs:
            doc = json.loads(pkg.read(mj).decode("utf-8-sig"))
            for name, e in (doc.get("materials") or {}).items():
                src = str(e.get("source", ""))
                dds = (e.get("slots") or {}).get("sBase", "")
                art = _advert_art(name)
                if "private" in src.lower():
                    rows.append((name, dds, src))
                elif name in ("ad_banner_print", "ad_banner_print_soft") and "fallback" not in src.lower():
                    rows.append((name, dds, "private art (banner_boards.print)"))
                elif e.get("detail") == "advert" and art and art != "ad_banner_print" and art not in house:
                    rows.append((name, dds, f"private/hoardings/{art}.png (no house art in assets/hoardings)"))
        how = f"legacy rule on {', '.join(mjs)} (no {RECORD}: built before 0.31.0)"
    else:
        for n in pkg.names:
            b = PurePosixPath(n).name.lower()
            if b == BANNER_DDS:
                rows.append(("ad_banner_print", PurePosixPath(n).name, "private art (banner_boards.print)"))
            elif b.startswith("c_ad_") and b.endswith(".dds") and b[2:-4] not in house:
                rows.append((b[2:-4], PurePosixPath(n).name, f"private/hoardings/{b[2:-4]}.png (by DDS name)"))
        how = f"legacy rule on DDS names (no {RECORD} and no materials.json)"
    seen, out = set(), []
    for r in rows:
        if r[0] not in seen:
            seen.add(r[0])
            out.append(r)
    return out, how


def check(path: Path):
    """(hits, unchecked archives, how): hits = [(material, dds, private source, [paths in the package])]."""
    pkg = Package(path)
    items, how = private_items(pkg)
    hits = []
    for mat, dds, src in items:
        where = pkg.find(dds) if dds else []
        if where:
            hits.append((mat, dds, src, where))
    archives = [n for n in pkg.names if n.lower().endswith(ARCHIVES)]
    return hits, archives, how


def report(path: Path) -> int:
    hits, archives, how = check(path)
    print(f"release check: {path}")
    print(f"  private sources from: {how}")
    if hits:
        print(f"  PRIVATE: {len(hits)} materials whose colour map came from private/ (never in a public release):")
        for mat, dds, src, where in hits:
            print(f"    {mat:24s} {dds:24s} <- {src}   [{len(where)}x: {where[0]}{' ...' if len(where) > 1 else ''}]")
    else:
        print("  no texture from private/ in this package")
    if archives:
        print(f"  UNCHECKED: {len(archives)} archives (.mas/.rfcmp) cannot be looked into: {', '.join(archives[:5])}"
              f"{' ...' if len(archives) > 5 else ''}; release the loose files, or check the files they were made from")
    ok = not hits and not archives
    print("  verdict: " + ("CLEAN, may go into a public release" if ok else "NOT FOR A PUBLIC RELEASE"))
    return 0 if ok else 1


# ---------------------------------------------------------------- the public variant
def fallback_maps(materials: list[str]) -> dict[str, bytes]:
    """{dds name: DDS bytes} of the pipeline's plain fallback for each material (pipeline/textures.py)."""
    sys.path.insert(0, str(ROOT / "pipeline"))
    import texbudget                    # noqa: E402  (the same settings the texture step used)
    import textures                     # noqa: E402
    S = texbudget.load()["settings"]
    reflect_on, reflect_default = bool(S.get("reflect_alpha", True)), float(S.get("reflect_default", 0.0))
    out: dict[str, bytes] = {}
    with tempfile.TemporaryDirectory() as td:
        def put(fname, rgb, normal=False, reflect=None, coverage=True):
            if not fname.startswith("c_"):       # s_advert.dds and the like hold no art
                return
            import numpy as np
            if reflect_on and not normal and rgb.shape[2] == 3:      # as textures.build's put
                rgb = np.dstack([rgb, np.full(rgb.shape[:2], reflect_default if reflect is None else float(reflect))])
                coverage = False
            p = Path(td) / fname
            textures.write_dds(p, rgb, normal, coverage=coverage)
            out[fname] = p.read_bytes()
        for m in materials:
            if m in ("ad_banner_print", "ad_banner_print_soft"):
                textures.banner_print(put, allow_private=False)
            elif _advert_art(m):
                textures.advert(m, None, put, px=S.get("hoarding_px", [1024, 256]), allow_private=False)
            else:
                raise SystemExit(f"{m}: the pipeline has no plain fallback for this material; leave it out of the "
                                 "release by hand")
    return out


def _fallback_source(mat: str) -> str:
    art = _advert_art(mat)
    if mat in ("ad_banner_print", "ad_banner_print_soft"):
        return "plain fallback colour (banner_boards.print.fallback); public variant"
    if art and art in _house_art():
        return f"assets/hoardings/{art}.png; public variant"
    return "plain grey board (no art); public variant"


def make_public(src: Path, dst: Path) -> int:
    pkg = Package(src)
    hits, archives, _how = check(src)
    if archives:
        print(f"public variant: {src} holds .mas/.rfcmp archives, which cannot be rewritten here; use the loose files")
        return 1
    mats = [h[0] for h in hits]
    maps = fallback_maps(mats) if mats else {}
    swap = {}                                                     # package path -> new bytes
    for mat, dds, _src, where in hits:
        if dds not in maps:
            raise SystemExit(f"{mat}: no fallback map {dds} was made")
        for w in where:
            swap[w] = maps[dds]
    fb_rows = [(mat, dds, _fallback_source(mat)) for mat, dds, _s, _w in hits]
    fb = io.StringIO()
    csv.writer(fb, lineterminator="\n").writerows([("material", "dds", "public_source")] + fb_rows)
    for mj in pkg.find("materials.json"):
        doc = json.loads(pkg.read(mj).decode("utf-8-sig"))
        for mat, _d, s in fb_rows:
            e = (doc.get("materials") or {}).get(mat)
            if e is not None:
                e["source"] = s
                e.pop("private", None)
        swap[mj] = json.dumps(doc, indent=1).encode("utf-8")
    extra = {}                                                    # new files beside each record (or textures/)
    records = pkg.find(RECORD)
    for r in records:
        swap[r] = b"material,dds,private_source\n"
        extra[str(PurePosixPath(r).with_name(FALLBACKS))] = fb.getvalue().encode("utf-8")
    if not records:
        top = next((str(PurePosixPath(m).parent) for m in pkg.find("materials.json")), "")
        rec = str(PurePosixPath(top) / RECORD) if top else RECORD
        extra[rec] = b"material,dds,private_source\n"
        extra[str(PurePosixPath(rec).with_name(FALLBACKS))] = fb.getvalue().encode("utf-8")
    dst = Path(dst)
    if dst.exists():
        raise SystemExit(f"{dst} exists: give a new path for the public variant")
    if pkg.is_zip:
        with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
            for info in zin.infolist():
                if info.filename.endswith("/"):
                    continue
                zout.writestr(info, swap[info.filename] if info.filename in swap else zin.read(info.filename))
            for n, b in extra.items():
                zout.writestr(n, b)
    else:
        shutil.copytree(src, dst)
        for n, b in {**swap, **extra}.items():
            (dst / n).parent.mkdir(parents=True, exist_ok=True)
            (dst / n).write_bytes(b)
    print(f"public variant: {dst} ({len(hits)} materials swapped for their plain fallbacks, {len(swap)} files rewritten)")
    for mat, dds, s in fb_rows:
        print(f"    {mat:24s} {dds:24s} -> {s}")
    return report(dst)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("package", help="build folder (build/lap, out/backup/build_lap_vX.Y.Z, out/<venue>) or zip")
    ap.add_argument("--public", metavar="OUT", help="write a public variant here (a folder, or a .zip for a zip)")
    a = ap.parse_args(argv)
    if a.public:
        return make_public(Path(a.package), Path(a.public))
    return report(Path(a.package))


if __name__ == "__main__":
    sys.exit(main())
