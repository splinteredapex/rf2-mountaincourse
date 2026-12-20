"""T-122 (20 Dec 2026): timber fences and small edges as the films show them - grey and stained close-board, the fences'
shapes (Ballaugh, 33,260 R), grey post-and-rail, Bray's brick wall, Bishopscourt's post box (scenery.fences_t122;
pipeline/fences_t122.py; docs/fences.md "T-122")."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import fences_t122  # noqa: E402
import texbudget  # noqa: E402

PARTS = ("grey_fence", "stained_fence", "shape", "rail_grey", "bray_wall", "post_box")


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def test_parts_off_unless_asked():
    assert fences_t122.settings({}) is None
    assert fences_t122.settings({"fences_t122": {"enabled": False, "shape": {"enabled": True}}}) is None
    for p in PARTS:
        assert fences_t122.part({"fences_t122": {"enabled": True}}, p) is None
        assert fences_t122.part({"fences_t122": {p: {"enabled": True}}}, p) is not None
    assert fences_t122.edge_fixes({}) == []
    assert fences_t122.fence_material({}, "fence", "YE") == "fence"
    assert fences_t122.rail_look({}, "pole_wood", "L", 25150.0, "grey rails", "rpY") == "pole_wood"


def test_config_on_after_banks_r2_with_comments():
    c = _course()
    s = c["scenery"]["fences_t122"]
    assert s["enabled"] is True
    for p in PARTS:
        assert s[p]["enabled"] is (p != "bray_wall"), p        # bray_wall ships off: no clear gain (docs/fences.md)
    keys = list(c["scenery"])
    assert keys.index("fences_t122") > keys.index("banks_r2")       # at the end of scenery (others append after it)
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    i = text.index("  fences_t122:\n")
    assert i < text.index("\nsections:")
    block = text[text.rindex("# T-122 (20 Dec 2026", 0, i):i]
    for p in PARTS:
        assert f"{p}:" in block
    assert "false" in block and "SEEN" in block and "ESTIMATED" in block


def test_fixes_are_valid_survey_fixes():
    import scenery
    c = _course()["scenery"]
    c = {**c, "fences_t122": {**c["fences_t122"], "bray_wall": {**c["fences_t122"]["bray_wall"], "enabled": True}}}
    fx = fences_t122.edge_fixes(c)
    assert len(fx) == 3
    for f in fx:
        assert f["value"] in scenery.SURVEY_EDGE and f["side"] in ("L", "R") and float(f["from_m"]) < float(f["to_m"])
        assert f.get("why")
    shape = {f["from_m"]: f for f in fx}
    assert "Y" in shape[27412]["top"] and "@1.7@" in shape[27412]["top"] and scenery.setback_m(shape[27412]["setback"]) == 5.0
    assert all(ch in shape[33241]["top"] for ch in "ECF") and "@1.2@" in shape[33241]["top"]
    assert shape[386]["value"] == "brick_wall"


def test_routing():
    c = _course()["scenery"]
    assert fences_t122.fence_material(c, "fence", "Y") == "fence_grey"
    assert fences_t122.fence_material(c, "fence", "ECF@1.2@") == "fence_stained"
    assert fences_t122.fence_material(c, "stone_wall", "Y") == "stone_wall"
    assert fences_t122.fence_material(c, "fence", "rp") == "fence"
    import re
    m = fences_t122.part(c, "grey_fence")["match"]
    assert re.search(m, "grey timber boarding with yellow barriers", re.I)
    assert re.search(m, "tall pale close-boarded timber fence", re.I)
    assert not re.search(m, "brown close-board timber fence about 1.8 m", re.I)
    # grey rails only for timber post-and-rail, by place or by note; white and metal rails stay
    assert fences_t122.rail_look(c, "pole_wood", "L", 25150.0, "post and rail fence", "rp") == "ballast"
    assert fences_t122.rail_look(c, "pole_wood", "R", 25150.0, "post and rail fence", "rp") == "pole_wood"
    assert fences_t122.rail_look(c, "pole_wood", "R", 60300.0, "grey post-and-rail timber fence", "rp") == "ballast"
    assert fences_t122.rail_look(c, "steel_white", "L", 25150.0, "", "rpw") == "steel_white"


class _Lay:
    def __init__(self):
        self.faces = []

    def look(self, kind, look, e, n, pts, normal=None, corners=True):
        self.faces.append((look, np.array(pts), np.asarray(normal, float)))


def test_box_strip_faces_out_and_cheap():
    lay = _Lay()
    d = np.array([[0.0, 0.0], [2.0, 0.0], [4.0, 0.0]])
    tris = fences_t122.box_strip(lay, d, np.full(3, 1.2), np.full(3, 1.25), 0.07, "frame_white", lambda x, y, z: (x, y, z))
    assert tris == 12 and len(lay.faces) == 6                       # 6 triangles a 2 m piece
    for look, pts, nrm in lay.faces:
        e1, e2 = pts[1] - pts[0], pts[2] - pts[0]
        wn = np.cross(e1, e2)
        assert np.dot(wn, nrm) > 0                                   # the winding faces the normal it is drawn with
    zs = np.concatenate([p[:, 2] for _, p, _ in lay.faces])
    assert zs.min() == 1.2 and zs.max() == 1.25


def test_materials_and_collision():
    mats = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    item = mats["texture_budget"]["items"]["fences_t122"]
    assert texbudget.item_on(item)
    cfg = texbudget.load()
    for m in ("fence_grey", "fence_stained"):
        assert cfg["materials"][m]["detail"] == cfg["materials"]["fence"]["detail"] == "closeboard"
        assert m in cfg["pbr"]["scenery"]["materials"]
    surf = yaml.safe_load((ROOT / "config/surfaces.yaml").read_text(encoding="utf-8"))
    owners = {m: k for k, v in surf["surfaces"].items() if isinstance(v, dict) for m in (v.get("materials") or [])}
    assert owners["fence_grey"] == owners["fence_stained"] == owners["fence"] == "barrier"
