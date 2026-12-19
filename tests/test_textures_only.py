"""pipeline/textures.py honours --config and --only (T-031 hazard, 18 Dec: `textures.py <section> --only bld_brand`
became a near-full texture build). A section textured with --only writes only the named DDS files, into the build
folder of that section under the given config's workdir, and keeps every other material's entry unmade."""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import textures  # noqa: E402

SECTION = "t031_only_probe"


def _section(tmp_path, materials):
    work = tmp_path / "work"
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    cfg["workdir"] = str(work)
    cfg_path = tmp_path / "course_probe.yaml"
    cfg_path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    out = work / "build" / SECTION
    (out / "textures").mkdir(parents=True)
    (out / "probe.mtl").write_text("".join(f"newmtl {m}\n" for m in materials))
    return cfg_path, out


def test_only_wants():
    assert textures.only_wants("line_black", {"detail": "paint"}, ["line_black"])
    assert textures.only_wants("road_asphalt", {"detail": "tarmac", "uv": "road"}, ["smc_road_Rdt"])
    assert textures.only_wants("tarmac_bumpy_patched", {"maps_of": "tarmac_bumpy", "detail": "tarmac"}, ["tarmac_bumpy"])
    assert not textures.only_wants("grass_verge", {"detail": "verge"}, ["bld_brand"])
    assert textures.only_wants("grass_verge", {"detail": "verge"}, None)


def test_section_dir_follows_config(tmp_path):
    cfg_path, out = _section(tmp_path, ["line_black"])
    assert textures.section_dir(SECTION, cfg_path) == out
    assert textures.section_dir(SECTION) == ROOT / "build" / SECTION


def test_only_with_config_writes_only_named_files(tmp_path):
    cfg_path, out = _section(tmp_path, ["line_black", "grass_verge"])
    old = {"line_black": {"old": True}, "grass_verge": {"kept": True}}
    (out / "textures/materials.json").write_text(json.dumps({"materials": old}))
    textures.main([SECTION, "--config", str(cfg_path), "--only", "line_black"])
    dds = sorted(p.name for p in (out / "textures").glob("*.dds"))
    assert dds and all("line_black" in n for n in dds), dds
    m = json.loads((out / "textures/materials.json").read_text())["materials"]
    assert m["grass_verge"] == {"kept": True}              # unmade: its old entry kept
    assert m["line_black"].get("old") is None              # remade
    assert not (ROOT / "build" / SECTION).exists()         # nothing went to the main build folder


def test_tarmac_grain_t040_switch():
    """T-040: off (defaults) draws 0.36.0's grain exactly; on lowers the bright chips, keeps the mean; the overlay
    mottle is ones when off and mean 1 when on."""
    import numpy as np
    import texgen
    import materials_json

    def g(**kw):
        return texgen.tarmac_grain((256, 256), (0.25, 0.25), np.random.default_rng(5), **kw)["rgb"]
    old, on = g(), g(tone_sd=0.11, light_gain=1.35)
    assert np.array_equal(old, g(tone_sd=0.13, light_gain=1.7))
    assert abs(on.mean() - old.mean()) < 1e-6
    assert np.percentile(on, 99) < np.percentile(old, 99)
    assert np.array_equal(materials_json.grain_mottle((64, 16), None), np.ones((64, 16)))
    m = materials_json.grain_mottle((2048, 64), {"strength": 0.05, "wavelength_m": [0.7, 8.0]})
    assert abs(m.mean() - 1) < 1e-9 and 0.03 < m.std() < 0.07
