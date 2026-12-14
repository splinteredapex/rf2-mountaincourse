"""tools/render_offline.py road materials on section builds (14 Dec 2026): a section build that borrows a lap's
textures has the lap's materials.json (road `pbr: L2IBLROAD`) but no materials/ folder of IBL JSONs, and its road
fell back to the legacy maps and rendered near white. The road must still come out on its PBR albedo, from
--textures (the JSON in materials/ beside that folder) or, failing that, from the pipeline's map names."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import render_offline as ro  # noqa: E402

ENTRY = {"kind": "two_stage", "pbr": "L2IBLROAD",
         "slots": {"sBase": "b_road_asphalt.dds", "sBase1": "d_tarmac.dds"}}


def lap(tmp):
    """A lap build: textures/ with the PBR maps, materials/ with the road JSON (as pipeline/textures.py writes them)."""
    t = tmp / "lap" / "textures"
    t.mkdir(parents=True)
    for f in ("smc_road_asphalt_Albr.dds", "smc_road_asphalt_patched_Ova.dds", "b_road_asphalt.dds"):
        (t / f).write_bytes(b"")
    (t / "materials.json").write_text(json.dumps({"materials": {"road_asphalt_patched": ENTRY}}))
    m = tmp / "lap" / "materials"
    m.mkdir()
    (m / "road_asphalt_patched.json").write_text(json.dumps({
        "preprocessorFlags": {"ALBEDOROUGHMAP": "@Null", "OVERLAYMAP": "@Null"},
        "textures": [{"Name": "albedoMap", "Texture": "smc_road_asphalt_Albr"},
                     {"Name": "overlayMap", "Texture": "smc_road_asphalt_patched_Ova"}],
        "parameters": {"cbParameters": {"Material_Adjust": {"AlbedoTint": [0.9, 0.9, 0.9, 1]}}}}))
    return t


def test_section_with_fallback_textures_reads_the_lap_json(tmp_path):
    lt = lap(tmp_path)
    sec = tmp_path / "section"
    (sec / "textures").mkdir(parents=True)                     # its own atlases only, no materials/
    tdirs = ro.texture_dirs(sec, [lt])
    mdirs = ro.material_dirs(sec, tdirs)
    e = ro.pbr_road(sec, "road_asphalt_patched", ENTRY, mdirs, tdirs)
    assert e["pbr_road"] == {"albedo": "smc_road_asphalt_Albr.dds", "overlay": "smc_road_asphalt_patched_Ova.dds",
                             "tint": [0.9, 0.9, 0.9]}


def test_section_with_copied_textures_names_the_maps(tmp_path):
    lt = lap(tmp_path)
    sec = tmp_path / "section"
    sec.mkdir()
    import shutil
    shutil.copytree(lt, sec / "textures")                      # a copy: no materials/ to be found anywhere
    e = ro.pbr_road(sec, "road_asphalt_patched", ENTRY)
    assert e["pbr_road"]["albedo"] == "smc_road_asphalt_Albr.dds"      # the albedo it shares (sBase b_road_asphalt)
    assert e["pbr_road"]["overlay"] == "smc_road_asphalt_patched_Ova.dds"


def test_no_pbr_maps_anywhere_stays_legacy(tmp_path):
    sec = tmp_path / "section"
    (sec / "textures").mkdir(parents=True)
    assert "pbr_road" not in ro.pbr_road(sec, "road_asphalt_patched", ENTRY)
