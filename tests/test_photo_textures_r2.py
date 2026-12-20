"""T-113 round 2 (docs/photo-textures.md "Round 2"): the hedge face, hedge top, tree crowns and clusters, smooth bark and
the painted kerbs from CC0 photos. Checks: the photographic leaf fill never changes alpha (outlines, trims, leaf
overdraw) and leaves limbs and bark as drawn; the quilted tile wraps; the painted-kerb skin switch picks the materials
it names, and those materials exist whenever it is on; the photo sets are committed with their licence."""
import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import kerbstones  # noqa: E402
import texbudget  # noqa: E402
import textures  # noqa: E402

RAW = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
R2 = ("photo_hedge_face", "photo_hedge_edge", "photo_clusters", "photo_crowns", "photo_bark", "photo_kerb_tone")


def test_round2_items_are_switches():
    items = RAW["texture_budget"]["items"]
    for k in R2:
        assert k in items and texbudget.item_on(items[k]) in (True, False) and items[k].get("set"), k


def test_photo_fill_keeps_alpha_and_bark():
    rng = np.random.default_rng(1)
    a = np.zeros((128, 256, 4))
    a[20:100, 20:120, :3] = [0.25, 0.40, 0.15]          # leaves (green)
    a[20:100, 20:120, 3] = rng.uniform(0.3, 1.0, (80, 100))
    a[30:90, 150:160, :3] = [0.45, 0.40, 0.35]          # a limb (not green)
    a[30:90, 150:160, 3] = 1.0
    e = {"set": "hedge_photo", "scale": 0.05, "keep_px": 6, "chroma": 0.3, "block_px": 128}
    b = textures.photo_fill(a, e, seed=3)
    assert np.array_equal(b[..., 3], a[..., 3])          # alpha untouched: trims, outlines and overdraw as drawn
    assert np.allclose(b[30:90, 150:160, :3], a[30:90, 150:160, :3], atol=1e-6)   # the limb keeps its drawing
    leaf = b[25:95, 25:115, :3]
    assert leaf.std() > 0.01                              # the photo's leaf-scale light and shade
    assert abs(leaf.mean() - 0.27) < 0.08                 # around the drawn colour


def test_quilted_tile_wraps():
    import photo_tile
    rng = np.random.default_rng(2)
    src = textures.texgen.blur(rng.uniform(0, 1, (160, 160, 3)), 2.0)
    out, used = photo_tile.quilt([src], 128, 40, 8, rng, cands=20)
    assert out.shape == (128, 128, 3) and len(used) == 16
    # across the wrap the step is like any step inside the tile (no seam)
    inner = np.abs(np.diff(out, axis=1)).mean()
    wrap = np.abs(out[:, 0] - out[:, -1]).mean()
    assert wrap < inner * 2.5


def test_kerb_paint_skin_switch():
    off = kerbstones.cfg({"raised_kerbs_t109": {"enabled": True}})
    assert off["kerb_paint_t113"] is False                   # default: 0.40.16's skin (line_white, the atlas black)
    course = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    on = kerbstones.cfg(course["scenery"])
    if on.get("kerb_paint_t113"):
        mats = texbudget.load()["materials"]
        for m in kerbstones.PAINT_T113:
            assert m in mats, m                              # photo_kerb_paint must be on while the skin uses them
    src = (ROOT / "pipeline/kerbstones.py").read_text(encoding="utf-8")
    assert '("line_white", BLACK)' in src                    # false restores exactly the old pair


def test_photo_sets_committed_and_cc0():
    credits = (ROOT / "assets/cc0/CREDITS.md").read_text(encoding="utf-8")
    for s in ("hedge_photo", "Bark005"):
        folder = ROOT / "assets/cc0" / s
        meta = json.loads((folder / "source.json").read_text(encoding="utf-8"))
        assert meta["licence"].startswith("CC0"), s
        assert meta["url"] in credits, s
        for f in ("albedo.jpg", "normal.jpg", "rah.jpg"):
            assert (folder / f).exists(), (s, f)
    meta = json.loads((ROOT / "assets/cc0/hedge_photo/source.json").read_text(encoding="utf-8"))
    for p in meta["photos"]:
        assert p["licence"].upper().startswith(("CC0", "PUBLIC DOMAIN")) and "commons.wikimedia.org" in p["url"]
