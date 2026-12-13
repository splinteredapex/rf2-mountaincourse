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


def _bc4_decode(blocks, h, w):
    """BC4 UNORM blocks (N, 8) -> (h, w) uint8 (eight-value mode when r0 > r1, as write_bc5 writes)."""
    r0, r1 = blocks[:, 0].astype(int), blocks[:, 1].astype(int)
    bits = sum(blocks[:, 2 + k].astype(np.int64) << (8 * k) for k in range(6))
    idx = (bits[:, None] >> (3 * np.arange(16))[None, :]) & 7
    pal = np.stack([r0, r1] + [((7 - i) * r0 + i * r1) // 7 for i in range(1, 7)], 1)
    six = np.stack([r0, r1] + [((5 - i) * r0 + i * r1) // 5 for i in range(1, 5)] + [r0 * 0, r0 * 0 + 255], 1)
    pal = np.where((r0 > r1)[:, None], pal, six)
    v = np.take_along_axis(pal, idx, 1).reshape(h // 4, w // 4, 4, 4).transpose(0, 2, 1, 3).reshape(h, w)
    return v.astype(np.uint8)


def test_bc5_round_trip_of_a_scan_normal(tmp_path):
    """Part B evidence (pbr.scenery.bc5_normals, default off): our BC5 encoder keeps a scan's normal map. Decodes the
    top mip of write_bc5's file and compares X and Y with the source (rF2 rebuilds Z, as for stock _NM maps)."""
    C2 = dict(C, details={"stone": dict(C["details"]["stone"], size=256)})
    g, _, _ = textures.cc0_detail("stone", C2, 256)
    nm = g["normal"]
    f = tmp_path / "nm.dds"
    textures.write_bc5(f, nm)
    data = f.read_bytes()
    assert data[:4] == b"DDS " and data[84:88] == b"DX10"
    assert int.from_bytes(data[128:132], "little") == 83          # DXGI_FORMAT_BC5_UNORM
    top = np.frombuffer(data[148:148 + 256 * 256], np.uint8).reshape(-1, 16)
    x, y = _bc4_decode(top[:, :8], 256, 256), _bc4_decode(top[:, 8:], 256, 256)
    src = (np.clip(nm, 0, 1) * 255 + 0.5).astype(int)
    e5 = (np.abs(x.astype(int) - src[..., 0]).mean() + np.abs(y.astype(int) - src[..., 1]).mean()) / 2
    # the DXT1 normal map the legacy path writes (n_<grain>), decoded by Pillow, for comparison
    f1 = tmp_path / "n.dds"
    textures.write_dds(f1, nm, normal=True)
    from PIL import Image
    d1 = np.asarray(Image.open(f1).convert("RGB"), int)
    e1 = (np.abs(d1[..., 0] - src[..., 0]).mean() + np.abs(d1[..., 1] - src[..., 1]).mean()) / 2
    print(f"mean X/Y error, 8-bit levels: BC5 {e5:.2f}, DXT1 {e1:.2f}")
    assert e5 < 4.0 and e5 < e1


def test_moor_photo_cards_keep_drawn_colour_and_silhouette():
    """Part C: a photo-filled moor card keeps the drawn cell's mean colour (set against the films) and never grows
    outside the drawn silhouette; the switch defaults to the drawn atlas."""
    import moorart
    import plantphoto
    from PIL import Image
    mp = C["moor_photo"]
    assert mp["enabled"] is False
    a = moorart.atlas()
    n = moorart.CELL
    i = moorart.CELLS.index("gorse_a")
    c, r = i % moorart.GRID, i // moorart.GRID
    cell = a[r * n:(r + 1) * n, c * n:(c + 1) * n]
    ph = np.asarray(Image.open(ROOT / "assets/cc0/plants/gorse/photo.jpg").convert("RGB").resize((n, n)), float) / 255
    rgb, cov = plantphoto.fill_cell(cell[..., :3], cell[..., 3], ph)
    m0 = cell[..., 3] > 0.5
    assert not (cov > 0.5)[~m0].any() and (cov > 0.5).sum() > 0.8 * m0.sum()
    keep = cov > 0.5
    assert np.abs(rgb[keep].mean(0) - cell[..., :3][keep].mean(0)).max() < 0.05
    for spec in mp["cells"].values():
        assert (ROOT / "assets/cc0/plants" / spec["photo"] / "photo.jpg").exists()
