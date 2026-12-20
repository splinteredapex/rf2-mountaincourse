"""T-116 photo textures round 4: timber beside the road (config/materials.yaml texture_budget items photo_fence_boards,
photo_fence_posts; assets/cc0/fence_boards from tools/board_tile.py; pipeline/textures.py wire_fence / wire_post;
docs/photo-textures.md "Round 4"). Shipped on; off = the 0.40.18 maps exactly; sources CC0 and credited; no road
material touched."""
import copy
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import texbudget  # noqa: E402
import textures  # noqa: E402

RAW = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
NAMES = ("photo_fence_boards", "photo_fence_posts")
SET = ROOT / "assets/cc0/fence_boards"
W = np.array([0.2126, 0.7152, 0.0722])
# sha256 of the drawn wire-fence strip (rgba x 1e6, int64) as 0.40.18's code draws it (checked against the code before
# T-116 and against lap 0.40.18's fence_wire.dds on a texture build with the switch off)
WIRE_0_40_18 = "f25386132b27b4c252a777b398b8ce6ca0323d8cd82a5234a06832b9cdbf8187"


def _applied(off=()):
    cfg = copy.deepcopy(RAW)
    for k in off:
        cfg["texture_budget"]["items"][k] = {**cfg["texture_budget"]["items"][k], "on": False}
    return texbudget.apply_white(texbudget.apply(cfg))


def _without():
    cfg = copy.deepcopy(RAW)
    for k in NAMES:
        del cfg["texture_budget"]["items"][k]
    return texbudget.apply_white(texbudget.apply(cfg))


def _wire(post):
    got = {}
    textures.wire_fence(None, lambda f, a, **k: got.__setitem__(f, np.asarray(a, np.float64)), post=post)
    return got


def _sha(a):
    return hashlib.sha256(np.round(a * 1e6).astype(np.int64).tobytes()).hexdigest()


def test_items_ship_on_directly_after_photo_trims():
    keys = list(RAW["texture_budget"]["items"])
    assert keys.index("photo_fence_boards") == keys.index("photo_trims") + 1
    assert keys.index("photo_fence_posts") == keys.index("photo_trims") + 2
    for k in NAMES:
        assert texbudget.item_on(RAW["texture_budget"]["items"][k]), k


def test_switches_off_restore_the_base_exactly():
    base, off = _without(), _applied(off=NAMES)
    off.pop("texture_budget"), base.pop("texture_budget")
    assert off == base
    assert base["materials"]["fence"]["detail"] == "timber" and base["materials"]["fence"]["colour"] == [112, 94, 72]
    assert "closeboard" not in base["details"] and "closeboard" not in base["cc0"]["details"]
    assert "wire_fence_post" not in base["settings"]
    for k in NAMES:
        one = _applied(off=[k])
        one.pop("texture_budget")
        assert one != base, k


def test_on_changes_only_the_fence_and_the_wire_post():
    on, base = _applied(), _without()
    assert on["materials"]["fence"]["detail"] == "closeboard"
    changed = {k for k in set(on["materials"]) | set(base["materials"]) if on["materials"].get(k) != base["materials"].get(k)}
    assert changed == {"fence"}
    # the huts' kit materials keep the generated timber grain; the road, its paint and the kerbs are untouched
    for m in ("marshal_hut", "scoreboard"):
        assert on["materials"][m]["detail"] == "timber"
    assert on["details"]["timber"] == base["details"]["timber"]
    for d in ("tarmac", "paint"):
        assert on["details"].get(d) == base["details"].get(d)
        assert on["cc0"]["details"].get(d) == base["cc0"]["details"].get(d)
    assert on["pbr"] == base["pbr"]


def test_board_set_committed_cc0_and_credited():
    for f in ("albedo.jpg", "normal.jpg", "rah.jpg", "source.json"):
        assert (SET / f).exists(), f
    m = json.loads((SET / "source.json").read_text(encoding="utf-8"))
    assert "CC0" in m["licence"] and m["tile_m"] == 2.0
    assert {s["asset"] for s in m["sources"]} == {"brown_planks_03", "wood_planks_grey"}
    for s in m["sources"]:
        assert s["licence"].startswith("CC0") and s["url"].startswith("https://polyhaven.com/a/")
    e = np.array(m["edges_m"])
    assert e[0] == 0 and abs(e[-1] - 2.0) < 1e-6
    widths = np.diff(e)
    assert 0.09 <= widths.min() and widths.max() <= 0.135, widths      # feather-edge boards showing 100-130 mm
    credits = (ROOT / "assets/cc0/CREDITS.md").read_text(encoding="utf-8")
    assert "`fence_boards`" in credits and "brown_planks_03" in credits and "wood_planks_grey" in credits


def test_board_grain_from_the_set():
    on = _applied()
    g, tile, ao = textures.cc0_detail("closeboard", on["cc0"], 256)
    assert g is not None and tile == 2.0
    assert np.allclose(g["rgb"].reshape(-1, 3).mean(0), 1.0, atol=0.02)          # the material's colour sets the mean
    L = g["rgb"] @ W
    cols = L.mean(0)
    assert cols.std() > 0.03                                                         # boards of their own tone
    assert L.mean(1).std() < cols.std()                                              # the grain runs vertically


def test_wire_post_off_is_the_drawn_post():
    assert _sha(_wire(None)["fence_wire.dds"]) == WIRE_0_40_18


def test_wire_post_on_changes_only_the_post_colour():
    on = _applied()["settings"]["wire_fence_post"]
    a, b = _wire(None)["fence_wire.dds"], _wire(on)["fence_wire.dds"]
    assert np.array_equal(a[..., 3], b[..., 3])                                      # alpha (cut-out) unchanged
    diff = np.abs(a[..., :3] - b[..., :3]).sum(-1) > 1e-9
    cols = np.where(diff.any(0))[0]
    W_ = a.shape[1]
    pw = int(W_ * 0.11 / 2.5)
    x0 = W_ // 2 - pw // 2
    assert cols.min() >= x0 and cols.max() < x0 + pw                                # only the post's column
    rows = (b[..., 3] > 0) & ~diff                                                   # strands drawn over it as before
    assert rows[:, x0:x0 + pw].any()
    post = b[:, x0 + 3:x0 + pw, :3][diff[:, x0 + 3:x0 + pw]]
    m = post.mean(0)
    assert np.allclose(m, on["colour"], atol=0.05), m                                # the films' weathered grey
    assert m[0] - m[2] < 0.10                                                        # not the drawn orange-brown
