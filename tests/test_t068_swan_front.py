"""T-068: the Swan's front at Parliament Square (scenery.ps_swan_front). The switch, the entries it brings in and the
ones it replaces, the two panels drawn by us (the name and the swan in the gable), and the branding atlas packer's
first-fit fallback that keeps the atlas 2048 texels high with them."""
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))

PANELS = ["swan_name", "swan_emblem"]


def _landmarks():
    return yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]


def _keys(it):
    sw = it.get("switch")
    return [str(k) for k in (sw if isinstance(sw, list) else [sw] if sw else [])]


def test_switch_on_with_its_comment():
    txt = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    assert yaml.safe_load(txt)["scenery"]["ps_swan_front"] is True
    i = txt.index("  ps_swan_front: true")
    comment = txt[txt.rindex("# ps_swan_front", 0, i):i]
    assert "false =" in comment and "0.39.0" in comment


def test_entries_switched_both_ways():
    L = _landmarks()
    on = {it["name"]: it for it in L if "ps_swan_front" in _keys(it)}
    off = {it["name"]: it for it in L if "!ps_swan_front" in _keys(it)}
    assert set(off) == {"The Swan, Parliament Square", "The Swan, low white wall round the corner"}
    assert set(on) == {"The Swan, Parliament Square (as the films show it)",
                       "The Swan, low white wall round the corner (from the gable)"}
    assert off["The Swan, Parliament Square"]["model"] == "inn"           # 0.39.0's model, kept for false
    sw = on["The Swan, Parliament Square (as the films show it)"]
    assert sw["building"] == "The Swan" and sw["model"] == "blocks" and sw["model_only"] is True
    assert sw.get("measured") and sw.get("seen") and sw.get("estimated")
    for film in ("video_2023", "video_car2022", "video_harrison"):     # read from more than one film
        assert film in sw["seen"]
    # the wall starts at the gable block's corner now, no longer through the gable (0.39.0: from 38,108 m)
    w_off = off["The Swan, low white wall round the corner"]["station_ref"]
    w_on = on["The Swan, low white wall round the corner (from the gable)"]["station_ref"]
    assert w_off == [38108, 38146] and w_on[0] > 38118 and w_on[1] == 38146


def test_the_swan_blocks():
    import branding
    L = _landmarks()
    sw = next(it for it in L if it["name"] == "The Swan, Parliament Square (as the films show it)")
    o = sw["model_opts"]
    assert 330 <= o["front_bearing_deg"] <= 350                      # the front faces Lezayre Road (NNW)
    blocks = o["blocks"]
    assert all(b["look"] == "render_warm_white" for b in blocks)     # pale cream, not the grey-olive render_cream
    wing, front = blocks[0], blocks[1]
    # the gable block stands on the road front (v 0) with its gable to the road; the front stands back behind the wall
    assert wing["rect"][2] == 0.0 and wing["roof"]["ridge"] == "v"
    assert front["rect"][2] >= 3.5 and front["roof"]["ridge"] == "u"
    assert front["rect"][0] == wing["rect"][1]                       # the front starts at the gable block's corner
    signs = {s["image"]: s for b in blocks for f in (b.get("faces") or {}).values() for s in f.get("signs") or []}
    assert set(signs) == {"swan_name", "swan_emblem"}
    assert front["faces"]["front"]["signs"][0]["image"] == "swan_name"
    assert wing["faces"]["front"]["signs"][0]["image"] == "swan_emblem"
    for pid in signs:
        assert pid in branding.config()["panels"]
    # every opening on the front lies on the front's own span
    u0, u1 = front["rect"][:2]
    for op in front["faces"]["front"]["openings"]:
        assert u0 + op.get("w", 1.0) / 2 <= op["at"] <= u1 - op.get("w", 1.0) / 2, op
    doors = [op for op in front["faces"]["front"]["openings"] if op.get("kind") == "door"]
    assert len(doors) == 1 and abs(doors[0]["at"] - front["faces"]["front"]["signs"][0]["at"]) < 1.0   # the name over the door


def test_panels_drawn_and_committed():
    import branding
    import sign_lettering_check as slc
    C = branding.config()
    for pid in PANELS:
        spec = C["panels"][pid]
        assert (ROOT / "assets/branding/panels" / f"{pid}.png").exists(), pid
        assert "bg" not in spec                                       # painted on the render: cut-out
        if slc._missing_font(spec, C) is None:
            have = np.asarray(branding.panel_image(pid), float)
            want = np.asarray(branding.render_panel(pid, spec), float)
            assert have.shape == want.shape and np.abs(have - want).mean() < 4.0, pid
    assert [it["text"] for it in C["panels"]["swan_name"]["items"]] == ["THE SWAN"]
    rgba, uv = branding.atlas()
    assert rgba.shape[0] == 2048                                      # the two panels fit: the atlas did not double
    H, W = rgba.shape[:2]
    boxes = [(u0 * W, (1 - v1) * H, u1 * W, (1 - v0) * H) for (u0, v0, u1, v1) in uv.values()]
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            assert not (a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3])


def test_atlas_first_fit_only_when_it_saves_a_power_of_two(monkeypatch):
    import branding
    sizes = {"a": (200, 100), "b": (200, 90), "c": (50, 80), "d": (50, 80)}
    monkeypatch.setattr(branding, "config", lambda: {"atlas_w": 256, "pad_px": 0, "panels": {k: {} for k in sizes}})
    monkeypatch.setattr(branding, "panel_image", lambda pid: Image.new("RGBA", sizes[pid], (0, 0, 0, 255)))
    # shelf by shelf: a | b c | d -> 270 rows, 512 high; first fit: a c | b d -> 190 rows, 256 high
    rgba, uv = branding.atlas.__wrapped__()                          # atlas() is cached for the real panels
    assert rgba.shape[:2] == (256, 256)
    # an atlas that fits keeps the shelf-by-shelf layout (and every UV): a lone panel stays at the top left
    sizes2 = {"a": (200, 100), "c": (50, 80)}
    monkeypatch.setattr(branding, "config", lambda: {"atlas_w": 256, "pad_px": 0, "panels": {k: {} for k in sizes2}})
    monkeypatch.setattr(branding, "panel_image", lambda pid: Image.new("RGBA", sizes2[pid], (0, 0, 0, 255)))
    rgba2, uv2 = branding.atlas.__wrapped__()
    assert rgba2.shape[:2] == (128, 256)
    assert abs(uv2["a"][0] - 0.5 / 256) < 1e-9 and abs(uv2["c"][0] - 200.5 / 256) < 1e-9
