"""tools/release_check.py: private textures kept out of public releases, and the public variant.

Packages here are tiny fakes (a few bytes for each DDS); only the public variant makes real DDS files, with the
pipeline's own fallbacks (pipeline/textures.py advert / banner_print, allow_private=False)."""
import csv
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "pipeline"))
import release_check as rc  # noqa: E402

HEADER = "material,dds,private_source\n"


def make_pkg(root: Path, record=None, materials=None, files=()):
    t = root / "textures"
    t.mkdir(parents=True)
    if record is not None:
        (t / rc.RECORD).write_text(HEADER + "".join(f"{m},{d},{s}\n" for m, d, s in record))
    if materials is not None:
        (t / "materials.json").write_text(json.dumps({"materials": materials}))
    for f in files:
        (t / f).write_bytes(b"DDS fake")
    return root


def zip_of(folder: Path, dest: Path):
    with zipfile.ZipFile(dest, "w") as z:
        for p in folder.rglob("*"):
            if p.is_file():
                z.write(p, p.relative_to(folder).as_posix())
    return dest


def ad(source="assets/hoardings", dds="c_ad_05.dds"):
    return {"detail": "advert", "source": source, "slots": {"sBase": dds}}


def test_record_lists_private_maps(tmp_path, capsys):
    p = make_pkg(tmp_path / "b", record=[("ad_banner_print", "c_ad_banner_print.dds", "private/brand_art/banner_print.png"),
                                         ("ad_banner_print_soft", "c_ad_banner_print.dds", "private/brand_art/banner_print.png")],
                 files=["c_ad_banner_print.dds", "c_ad_01.dds"])
    assert rc.main([str(p)]) == 1
    out = capsys.readouterr().out
    assert "ad_banner_print_soft" in out and "NOT FOR A PUBLIC RELEASE" in out
    assert rc.main([str(zip_of(p, tmp_path / "b.zip"))]) == 1


def test_empty_record_is_clean(tmp_path):
    p = make_pkg(tmp_path / "b", record=[], materials={"ad_05": ad()}, files=["c_ad_05.dds"])
    assert rc.main([str(p)]) == 0                              # the record wins over the legacy rule


def test_record_entry_whose_map_is_absent_is_clean(tmp_path):
    p = make_pkg(tmp_path / "b", record=[("ad_07", "c_ad_07.dds", "private/hoardings/ad_07.png")], files=["c_ad_01.dds"])
    assert rc.main([str(p)]) == 0


def test_legacy_rule_on_materials_json(tmp_path):
    house = sorted(rc._house_art())
    assert "ad_01" in house and "ad_05" not in house          # assets/hoardings holds the house boards only
    mats = {"ad_01": ad(dds="c_ad_01.dds"), "ad_05": ad(), "af_ad_05": ad(), "wall": {"source": "procedural"},
            "x_print": {"source": "private art (something)", "slots": {"sBase": "c_x.dds"}}}
    p = make_pkg(tmp_path / "b", materials=mats, files=["c_ad_01.dds", "c_ad_05.dds", "c_x.dds"])
    hits, archives, how = rc.check(p)
    assert "legacy" in how and not archives
    assert sorted(h[0] for h in hits) == ["ad_05", "af_ad_05", "x_print"]


def test_legacy_rule_on_dds_names_only(tmp_path):
    p = tmp_path / "Assets"
    p.mkdir()
    for f in ("c_ad_01.dds", "c_ad_09.dds", "c_ad_banner_print.dds", "c_wall.dds"):
        (p / f).write_bytes(b"x")
    hits, _a, how = rc.check(p)
    assert "DDS names" in how
    assert sorted(h[1] for h in hits) == ["c_ad_09.dds", "c_ad_banner_print.dds"]


def test_archives_cannot_pass(tmp_path):
    p = make_pkg(tmp_path / "b", record=[], files=["c_ad_01.dds"])
    (p / "SnaefellMountain.mas").write_bytes(b"x")
    assert rc.main([str(p)]) == 1


def test_textures_record_and_fallback_entries(tmp_path):
    import textures
    put_names = []
    e = textures.advert("ad_05", None, lambda f, *a, **k: put_names.append(f), px=(64, 16), allow_private=False)
    assert "private" not in e and e["source"] == "plain grey board (no art)"
    e1 = textures.advert("af_ad_01", None, lambda f, *a, **k: None, px=(64, 16), allow_private=False)
    assert e1["source"] == "assets/hoardings/ad_01.png" and e1["slots"]["sBase"] == "c_ad_01.dds"
    b = textures.banner_print(lambda f, *a, **k: put_names.append(f), allow_private=False)
    assert "private" not in b and "fallback" in b["source"]
    assert "c_ad_05.dds" in put_names and "c_ad_banner_print.dds" in put_names
    entries = {"ad_banner_print": {"slots": {"sBase": "c_ad_banner_print.dds"}, "private": "private/brand_art/banner_print.png"},
               "ad_01": e1}
    assert textures.write_private_sources(tmp_path, entries) == 1
    rows = list(csv.DictReader((tmp_path / rc.RECORD).open()))
    assert rows == [{"material": "ad_banner_print", "dds": "c_ad_banner_print.dds",
                     "private_source": "private/brand_art/banner_print.png"}]


@pytest.mark.parametrize("as_zip", [False, True])
def test_public_variant(tmp_path, as_zip):
    from PIL import Image
    p = make_pkg(tmp_path / "b", record=[("ad_banner_print", "c_ad_banner_print.dds", "private/brand_art/banner_print.png"),
                                         ("ad_09", "c_ad_09.dds", "private/hoardings/ad_09.png")],
                 materials={"ad_09": ad(dds="c_ad_09.dds"), "ad_01": ad(dds="c_ad_01.dds")},
                 files=["c_ad_banner_print.dds", "c_ad_09.dds", "c_ad_01.dds"])
    src = zip_of(p, tmp_path / "b.zip") if as_zip else p
    dst = tmp_path / ("pub.zip" if as_zip else "pub")
    assert rc.main([str(src), "--public", str(dst)]) == 0
    assert rc.main([str(dst)]) == 0
    if as_zip:
        z = zipfile.ZipFile(dst)
        read = lambda n: z.read(n)                             # noqa: E731
        names = z.namelist()
    else:
        read = lambda n: (dst / n).read_bytes()                # noqa: E731
        names = [x.relative_to(dst).as_posix() for x in dst.rglob("*") if x.is_file()]
    assert "textures/public_fallbacks.csv" in names
    assert read("textures/c_ad_01.dds") == b"DDS fake"         # the house board is untouched
    for n in ("textures/c_ad_09.dds", "textures/c_ad_banner_print.dds"):
        b = read(n)
        assert b[:4] == b"DDS "                                # a real map, rewritten
        tmp = tmp_path / ("x_" + Path(n).name)
        tmp.write_bytes(b)
        a = np.asarray(Image.open(tmp).convert("RGB"), float)
        assert a.std() < 40                                    # plain (worn) colour, no print
    assert json.loads(read("textures/materials.json"))["materials"]["ad_09"]["source"].endswith("public variant")
    assert read("textures/" + rc.RECORD).decode().strip() == HEADER.strip()
    with pytest.raises(SystemExit):                            # never overwrites
        rc.main([str(src), "--public", str(dst)])
