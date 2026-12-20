"""T-115: buildings from photographs (config/materials.yaml texture_budget items photo_windows, photo_doors, photo_roofs;
pipeline/bldphoto.py; docs/photo-textures.md "Buildings (T-115)").

The checks: each item is a switch that ships on; off, the configuration is exactly the base and windows() / doors() draw
exactly what they drew before (the hooks do nothing); on, only the window glass and the door leaves change (frames,
bars, sills, reveals, spec and normal maps identical; each door keeps its own paint colour); every photo is committed,
CC0 or public domain and credited; no item touches the road surface or its paint."""
import copy
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import bldphoto  # noqa: E402
import texbudget  # noqa: E402
import textures  # noqa: E402

RAW = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
NAMES = ("photo_windows", "photo_doors", "photo_roofs")
ITEMS = {k: RAW["texture_budget"]["items"][k] for k in NAMES}
BUILDING = ROOT / "assets/cc0/building"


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


def _maps(fn, cfg, monkeypatch):
    """Run windows() or doors() with texbudget.load() returning cfg; the maps it puts and keeps."""
    monkeypatch.setattr(texbudget, "load", lambda: copy.deepcopy(cfg))
    put, keep = {}, {}

    def _put(name, a, normal=False, **k):
        put[name] = np.asarray(a, float).copy()
    fn(Path("."), _put, keep=keep)
    return put, keep


def test_items_exist_and_ship_on():
    for k, e in ITEMS.items():
        assert texbudget.item_on(e), k


def test_switches_off_restore_the_base_exactly():
    base, off = _without(), _applied(off=NAMES)
    off.pop("texture_budget"), base.pop("texture_budget")
    assert off == base
    assert not {"windows", "doors"} & set(base["cc0"].get("bld_photo") or {})   # round 2 adds walls / trims beside them
    assert "tile_m" not in base["cc0"]["details"]["slate"]          # the scan's own 4 m tile
    for k in NAMES:
        one = _applied(off=[k])
        one.pop("texture_budget")
        assert one != base, k


@pytest.mark.parametrize("fn", ["windows", "doors"])
def test_off_draws_exactly_as_before(fn, monkeypatch):
    """Off: the hooks return None and the atlases are those of the code without them (byte-identical maps; the same
    was measured on DDS: all 26 window, door and slate maps of a texture build with the items off equal lap 0.40.17's)."""
    off = _applied(off=NAMES)
    monkeypatch.setattr(texbudget, "load", lambda: copy.deepcopy(off))
    assert bldphoto.windows_cfg() is None and bldphoto.doors_cfg() is None
    a, ka = _maps(getattr(textures, fn), off, monkeypatch)
    monkeypatch.setattr(bldphoto, "windows_cfg", lambda: None)
    monkeypatch.setattr(bldphoto, "doors_cfg", lambda: None)
    monkeypatch.setattr(bldphoto, "glass", lambda *a, **k: (_ for _ in ()).throw(AssertionError("glass called")))
    monkeypatch.setattr(bldphoto, "door_leaf", lambda *a, **k: (_ for _ in ()).throw(AssertionError("door_leaf called")))
    b, kb = _maps(getattr(textures, fn), off, monkeypatch)
    assert a.keys() == b.keys()
    for n in a:
        assert np.array_equal(a[n], b[n]), n


def test_windows_change_only_the_glass(monkeypatch):
    on, off = _maps(textures.windows, _applied(), monkeypatch), _maps(textures.windows, _applied(off=NAMES), monkeypatch)
    (pon, kon), (poff, koff) = on, off
    assert np.array_equal(pon["s_bld_window.dds"], poff["s_bld_window.dds"])          # glass still shines as glass
    assert np.array_equal(pon["n_bld_window.dds"], poff["n_bld_window.dds"])          # reveals, frames, bars: same relief
    glass = koff["spec"][..., 0] > 0.5                                                 # spec 0.85 = glass
    assert glass.mean() > 0.3
    assert np.array_equal(pon["bld_window.dds"][~glass], poff["bld_window.dds"][~glass])   # frames, bars, sills, reveals
    d = np.abs(pon["bld_window.dds"][glass] - poff["bld_window.dds"][glass]).mean()
    assert d > 0.03                                                                    # the glass did change
    W = np.array([0.2126, 0.7152, 0.0722])
    lum = lambda a: float((a[glass] @ W).mean())                                       # noqa: E731
    assert 0.6 < lum(pon["bld_window.dds"]) / lum(poff["bld_window.dds"]) < 1.0        # a little darker, as the films


def test_doors_keep_their_colour_and_relief(monkeypatch):
    (pon, _), (poff, _) = _maps(textures.doors, _applied(), monkeypatch), _maps(textures.doors, _applied(off=NAMES), monkeypatch)
    assert np.array_equal(pon["s_bld_door.dds"], poff["s_bld_door.dds"])
    assert np.array_equal(pon["n_bld_door.dds"], poff["n_bld_door.dds"])
    a, b = pon["bld_door.dds"], poff["bld_door.dds"]
    assert not np.array_equal(a, b)
    h, w = a.shape[0] // 2, a.shape[1] // 4
    for r in range(2):
        for c in range(4):
            leaf = (slice(r * h + int(0.4 * h), r * h + int(0.9 * h)), slice(c * w + int(0.3 * w), c * w + int(0.7 * w)))
            ma, mb = a[leaf].reshape(-1, 3).mean(0), b[leaf].reshape(-1, 3).mean(0)
            assert np.allclose(ma, mb, atol=0.05), (r, c, ma, mb)                     # each door its own paint


def test_slate_tile_on_and_off(monkeypatch):
    C_on, C_off = _applied()["cc0"], _applied(off=NAMES)["cc0"]
    _, t_on, _ = textures.cc0_detail("slate", C_on, 1024)
    _, t_off, _ = textures.cc0_detail("slate", C_off, 1024)
    assert (t_on, t_off) == (8.0, 4.0)
    assert 64 % t_on == 0


def _photos():
    e = _applied()["cc0"]["bld_photo"]
    names = {e["doors"]["photo"][0]}
    for cell in e["windows"].get("cells", {}).values():
        for crops in cell.values():
            names |= {c[0] for c in crops}
    for crops in (e["windows"].get("pools") or {}).values():
        names |= {c[0] for c in crops}
    return names


def test_photos_committed_cc0_and_credited():
    credits = (ROOT / "assets/cc0/CREDITS.md").read_text(encoding="utf-8")
    names = _photos()
    assert len(names) >= 5
    for n in names:
        d = BUILDING / n
        assert (d / "photo.jpg").exists(), n
        m = json.loads((d / "source.json").read_text(encoding="utf-8"))
        assert m["licence"].upper().startswith("CC0") or m["licence"].lower().startswith("public domain"), (n, m["licence"])
        assert "BY" not in m["licence"].upper().replace("CC0", ""), n
        assert m["url"].startswith("https://commons.wikimedia.org/wiki/File:"), n
        assert f"`building/{n}`" in credits, n
    for d in BUILDING.iterdir():                     # nothing stored that is not used
        assert d.name in names, d.name


def test_crops_inside_their_photos():
    e = _applied()["cc0"]["bld_photo"]
    crops = [e["doors"]["photo"]] + [c for cell in e["windows"]["cells"].values() for cs in cell.values() for c in cs]
    for c in crops:
        x0, y0, x1, y1 = c[1:5]
        assert 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1, c
        assert bldphoto.crop(c).size[0] >= 32 and bldphoto.crop(c).size[1] >= 32, c


def test_road_surface_and_paint_untouched():
    on, base = _applied(), _without()
    for m, s in base["materials"].items():
        if isinstance(s, dict) and (s.get("uv") == "road" or s.get("detail") in textures.PROTECTED_DETAILS
                                    or m.startswith(("line_", "road_", "tarmac_"))):
            assert on["materials"][m] == s, m
    for d in textures.PROTECTED_DETAILS:
        assert on["details"][d] == base["details"][d], d
    for k, e in ITEMS.items():
        for path in e["set"]:
            assert path.startswith(("cc0.bld_photo.", "cc0.details.slate.")), (k, path)
