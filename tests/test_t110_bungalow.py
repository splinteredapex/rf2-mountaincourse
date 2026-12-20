"""T-110 (19 Dec 2026): the Bungalow as a junction. The layout's data and switch, and the three drawing features it
added to junction_layouts.py: hatching (TSRGD 1040), a yellow box (1043) and the skirt of a kerbless pad, all on the
pad only, never on the course."""
import sys
from pathlib import Path

import numpy as np
import yaml
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tests"))

import junction_layouts as jl  # noqa: E402
from test_junction_layouts import _Lay, _Sc, course, falling_ground, ll  # noqa: E402


def bungalow():
    d = yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))
    return next(j for j in d["junctions"] if j["name"] == "The Bungalow")


def test_layout_data_and_switch():
    b = bungalow()
    assert b["switch"] == "bungalow_layout_t110" and b["enabled"]
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert sc["bungalow_layout_t110"] is True
    assert b["kerbs"] == "none" and b["mouth_rows"] == "layout" and b["edge_skirt_m"] > 0
    assert [a["id"] for a in b["arms"]] == ["sulby"] and b["arms"][0]["triangle"] is True
    # every drawn part carries its reason, and the reasons say what was seen and what was estimated
    for key in ("areas", "islands", "hatches", "boxes", "edge_lines"):
        for e in b[key]:
            assert "SEEN" in e["why"] and ("ESTIMATED" in e["why"] or "computed" in e["why"]), (key, e.get("name"))
    assert b["islands"][0]["kerb_paint"] == "black_white"


def flat_spec(**kw):
    """A kerbless forecourt west of a straight course, with a hatched patch and a yellow box on it."""
    s = {"name": "Forecourt", "centre": ll([(0.0, 0.0)])[0], "type": "forecourt_and_merge", "kerbs": "none",
         "edge_skirt_m": 0.3, "arms": [], "level": {"sink_m": 0.08},
         "areas": [{"name": "forecourt", "polygon": ll([(-2.0, -30.0), (-20.0, -30.0), (-20.0, 30.0), (-2.0, 30.0)])}],
         "hatches": [{"name": "h", "angle_deg": 45, "stripe_m": 2.0,
                      "polygon": ll([(-1.0, 0.0), (-10.0, 0.0), (-10.0, 20.0), (-1.0, 20.0)])}],
         "boxes": [{"name": "b", "polygon": ll([(-5.0, -20.0), (-5.0, -8.0), (-12.0, -8.0), (-12.0, -20.0)])}]}
    s.update(kw)
    return s


def build(**kw):
    c = jl.Course(*course())
    c.s_map = np.arange(len(c.pe), dtype=float)
    j = jl.Junction(flat_spec(**kw), c, falling_ground)
    lay = _Lay()
    st = j.build(_Sc(), lay, None, lambda e, n, z: (e, n, z), "RoadPaint")
    return j, st


def test_hatch_box_and_skirt_drawn_on_the_pad_only():
    j, st = build()
    assert st["hatch_pieces"] >= 6 and st["box_pieces"] >= 6
    assert st["kerb_m"] == 0                           # kerbs: none
    # the skirt runs round the forecourt's outline but not along the course's edge (60 m there)
    assert 70 <= st["skirt_m"] <= 100
    # the hatch's polygon reached 2.5 m onto the course: what is drawn stays on the pad
    assert not j.pad.intersects(j.course_poly.buffer(-0.01))


def test_no_skirt_without_the_key_or_with_kerbs():
    _, st = build(edge_skirt_m=0)
    assert "skirt_m" not in st
    _, st = build(kerbs="")
    assert "skirt_m" not in st and st["kerb_m"] > 0


def test_stripes_are_clipped_to_their_polygon():
    j, _ = build()
    poly = Polygon([(0, 0), (10, 0), (10, 10), (0, 10)])
    parts = j._stripes(poly, np.radians(45.0), 2.0, 0.15)
    assert len(parts) >= 6
    assert all(p.within(poly.buffer(1e-6)) for p in parts)
    assert max(p.area for p in parts) < 0.15 * 10 * 1.4143 + 1e-6      # no stripe wider than line_m


def test_switch_off_leaves_the_bungalow_out(tmp_path):
    b = bungalow()
    (tmp_path / "jl.yaml").write_text(yaml.safe_dump({"junctions": [b]}), encoding="utf-8")
    pe, pn, le, ln, half, zl, zr = course()
    args = (pe, pn, le, ln, half, zl, zr, np.arange(len(pe), dtype=float), falling_ground)
    cfg = {"scenery": {"junction_layouts": {"enabled": True, "file": "jl.yaml"}, "bungalow_layout_t110": False}}
    assert jl.for_build(cfg, tmp_path, *args) is None


def test_ground_shape_override_is_opt_in_per_layout():
    """build_track lays a layout's level back over a corridor.ground_shapes bank only for layouts with
    `over_ground_shapes: true` (the Bungalow); any other layout leaves Z as the profile's, bit for bit."""
    c = jl.Course(*course())
    c.s_map = np.arange(len(c.pe), dtype=float)
    plain = jl.Junction(flat_spec(), c, falling_ground)
    assert jl.Layouts([plain], {}).over_shapes() is None
    opted = jl.Junction(flat_spec(over_ground_shapes=True), c, falling_ground)
    over = jl.Layouts([plain, opted], {}).over_shapes()
    assert over is not None and over.js == [opted]
    # the same masked replacement build_track makes, on a bank that buries the pad
    p = opted._sample(opted.pad, 2.0)
    e, n = p[:, 0], p[:, 1]
    Z = falling_ground(e, n)
    Zs = Z + 1.5
    moved = Zs != Z
    over_plain = jl.Layouts([plain], {}).over_shapes()
    kept = Zs if over_plain is None else np.where(moved, over_plain.level(e, n, Zs), Zs)
    assert np.array_equal(kept, Zs)
    laid = np.where(moved, over.level(e, n, Zs), Zs)
    assert (laid < Zs - 0.5).any()
    assert b_key() is True


def b_key():
    return bungalow().get("over_ground_shapes")
