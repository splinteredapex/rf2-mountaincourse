"""CC0 scanned sets (config/materials.yaml `cc0`, pipeline/textures.py cc0_detail): every listed set is committed and
credited, grains are brightness only around mean 1, retiled grains keep their contrast, and the road is refused."""
import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import textures  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
C = CFG["cc0"]


def test_sets_committed_and_credited():
    credits = (ROOT / "assets/cc0/CREDITS.md").read_text(encoding="utf-8")
    for dname, e in C["details"].items():
        folder = ROOT / "assets/cc0" / e["set"]
        for f in ("albedo.jpg", "normal.jpg", "rah.jpg", "source.json"):
            assert (folder / f).exists(), (dname, f)
        meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
        assert meta["licence"].startswith("CC0") and meta["url"] in credits
        assert dname in CFG["details"] and dname not in textures.PROTECTED_DETAILS


def test_grain_brightness_only_and_retile():
    C2 = dict(C, details={"v": {"set": C["details"]["verge"]["set"], "size": 256, "retile": 2}})
    g, tile, ao = textures.cc0_detail("v", C2, 256)
    rgb = g["rgb"]
    assert rgb.shape == (256, 256, 3) and tile == 2 * json.loads(
        (ROOT / "assets/cc0" / C2["details"]["v"]["set"] / "source.json").read_text())["tile_m"]
    assert np.allclose(rgb.reshape(-1, 3).mean(0), 1, atol=1e-6)
    assert np.abs(rgb[..., 0] - rgb[..., 1]).mean() < 1e-6          # chroma 0: grey grain
    assert rgb.std() > 0.1 and ao.min() > 0 and ao.max() <= 1
    assert np.allclose(np.linalg.norm(g["normal"] * 2 - 1, axis=2), 1, atol=1e-3)


def test_switch_off_falls_back():
    assert textures.cc0_detail("stone", dict(C, enabled=False), 64) == (None, None, None)
    off = dict(C, details={"stone": dict(C["details"]["stone"], enabled=False)})
    assert textures.cc0_detail("stone", off, 64) == (None, None, None)
