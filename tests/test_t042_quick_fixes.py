"""T-042 (Chris's 17 Dec drive of 0.36.0): Belisha beacon globes, bus stop lettering read from the driver's seat, drawn
sign lettering (tools/sign_lettering_check.py), and plants kept off race boards (scenery.clear_barrier_faces)."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))


class _Faces:
    def __init__(self):
        self.faces = []

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        self.faces.append([np.asarray(p, float) for p in pts])


# ---------------------------------------------------------------- 1. Belisha beacon: a globe, not a cube
def test_belisha_lamp_is_a_globe():
    import signs
    m = _Faces()
    signs._globe(m, lambda x, y, z: (x, y, z), (10.0, 20.0), 3.0, 0.15, (0.0, 0.0, 0.1, 0.1))
    pts = np.array([p for f in m.faces for p in f])
    d = np.linalg.norm(pts - np.array([10.0, 20.0, 3.0]), axis=1)
    assert np.allclose(d, 0.15, atol=1e-9)                    # every corner on the sphere
    tris = sum(len(f) - 2 for f in m.faces)
    assert tris == 144
    # round, not boxy: corners spread over many directions round the vertical axis (a cube has 4)
    ang = np.round(np.degrees(np.arctan2(pts[:, 1] - 20.0, pts[:, 0] - 10.0))) % 360
    assert len(set(ang[np.abs(pts[:, 2] - 3.0) < 0.14])) >= 12


def test_belisha_globe_switch_on():
    c = yaml.safe_load((ROOT / "config/signs.yaml").read_text(encoding="utf-8"))
    assert c.get("belisha_globe", True) is True


# ---------------------------------------------------------------- 2. bus stop lettering, read from the driver's seat
def test_lettering_reads_left_to_right_for_the_driver():
    import markings

    class P:
        step = 1.0
        stroke = markings.Paint.stroke

        def __init__(self):
            self.polys = []

        def poly(self, mat, pts):
            self.polys.append(np.array(pts, float))
    for d in (+1, -1):
        p = P()
        markings.Paint.text(p, "line_yellow", "BUS", 100.0, 2.0, 0.42, 1.6, d)
        # three letters: the strokes' mean offset per letter, in order. The driver's left is +offset going with the
        # lap (d = +1), so the first letter has the largest offset; going against the lap the order turns round.
        n = len(p.polys)
        assert n > 0
        offs = np.array([q[:, 1].mean() for q in p.polys])
        first, last = offs[: n // 3].mean(), offs[-(n // 3):].mean()
        assert (first - last) * d > 0.5
        # the letters are long along the road (elongated for a driver), not across it
        allp = np.concatenate(p.polys)
        assert np.ptp(allp[:, 0]) > 1.4 and np.ptp(allp[:, 1]) < 2.0


def test_bus_bay_driver_text_switch_on():
    c = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))
    m = c.get("markings") or {}
    assert m.get("bus_bay_driver_text", True) is True


# ---------------------------------------------------------------- 6. drawn sign lettering
def _obj(tmp_path, quads):
    lines, vi = ["mtllib x.mtl", "o Test_bld_brand", "usemtl bld_brand"], 1
    for q, uv in quads:
        for (x, y, z), (u, v) in zip(q, uv):
            lines.append(f"v {x} {z} {-y}")                    # OBJ: x east, y up, z = -north
            lines.append(f"vt {u} {v}")
        lines.append("f " + " ".join(f"{vi + k}/{vi + k}" for k in range(4)))
        vi += 4
    (tmp_path / "scenery.obj").write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_sign_faces_checked(tmp_path):
    import branding
    import sign_lettering_check as slc
    pid = "ps_kestrel"
    w, h = branding.config()["panels"][pid]["size_m"]
    uv = branding.panel_uv(pid)
    # a wall facing south (-north): seen from the south, the viewer's right is +east
    good = [(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)]
    _obj(tmp_path, [(good, uv)])
    n, bad = slc.face_faults(tmp_path)
    assert n == 2 and bad == []
    flipped = [uv[1], uv[0], uv[3], uv[2]]                     # the same wall with u run backwards: mirror writing
    _obj(tmp_path, [(good, flipped)])
    _, bad = slc.face_faults(tmp_path)
    assert any("mirrored" in b[4] for b in bad)
    squeezed = [(0, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (0, 0, h)]
    _obj(tmp_path, [(squeezed, uv)])
    _, bad = slc.face_faults(tmp_path)
    assert any("width over height" in b[4] for b in bad)
    other = branding.panel_uv("railway_fascia")
    across = [uv[0], other[1], other[2], uv[3]]                # UVs reaching into another panel's cell
    _obj(tmp_path, [(good, across)])
    _, bad = slc.face_faults(tmp_path)
    assert any("not inside one panel" in b[4] for b in bad)


def test_kestrel_panel_matches_config():
    import branding
    import sign_lettering_check as slc
    spec = branding.config()["panels"]["ps_kestrel"]
    assert [it["text"] for it in spec["items"] if "text" in it] == ["Kestrel Insurance"]
    if slc._missing_font(spec, branding.config()) is None:
        have = np.asarray(branding.panel_image("ps_kestrel"), float)
        want = np.asarray(branding.render_panel("ps_kestrel", spec), float)
        assert have.shape == want.shape and np.abs(have - want).mean() < 4.0


# ---------------------------------------------------------------- 5. plants kept off race boards
def test_barrier_regex_and_plant_kinds():
    import scenery
    for m in ("ad_03", "ad", "ad_banner_print", "board_blue", "barrier_steel", "air_fence_red"):
        assert scenery.BARRIER_MATS.match(m), m
    for m in ("bld_wall", "veg_hedge", "road_side"):
        assert not scenery.BARRIER_MATS.match(m), m
    assert "Trees" not in scenery.PLANT_KINDS and "NearTufts" in scenery.PLANT_KINDS
