"""T-086: three buildings Chris named after driving 0.39.1 (18 Dec 2026): "Crosby pub needs building properly",
"Petrol station after parliament square needs improving", "Ramsey school is underdeveloped". Each is on behind its own
scenery switch, and the switch off gives the build of 0.39.1."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def _landmarks():
    return yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]


def _scenery():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def _sw(item):
    s = item.get("switch")
    return s if isinstance(s, list) else ([s] if s else [])


def test_switches_are_on_and_documented():
    c = _scenery()
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    for key in ("crosby_pub_r2", "ramsey_fuel_r2", "ramsey_school_r2"):
        assert c[key] is True
        note = text[text.index(f"# {key} (T-086"):text.index(f"  {key}: true")]
        assert "false =" in note                                   # what switching it off restores


def test_crosby_round_two_replaces_the_15_dec_remodel_only_while_on():
    lm = [l for l in _landmarks() if l.get("building") == "The Crosby"]
    new = [l for l in lm if "crosby_pub_r2" in _sw(l)]
    old = [l for l in lm if "!crosby_pub_r2" in _sw(l)]
    assert len(new) == 1 and len(old) == 1
    assert "remodel_crosby" in _sw(new[0]) and "remodel_crosby" in _sw(old[0])
    # the outline moved back along the road to where the 2022 car film shows the pub (only while the switch is on)
    mv = new[0]["move_to_road"]
    assert mv["switch"] == "crosby_pub_r2" and -30 < mv["along_m"] < -15 and mv["m"] == 0
    blocks = new[0]["model_opts"]["blocks"]
    main = blocks[0]
    assert main["eave"] < 4.5                                       # low main block (was 5.3 m)
    assert any(b.get("roof", {}).get("type") == "hipped" for b in blocks)        # the low range's hipped roof
    signs = [s for b in blocks for s in (b.get("faces", {}).get("front", {}).get("signs") or [])]
    assert signs and signs[0]["image"] == "crosby_name"
    stacks = [ch for b in blocks for ch in (b.get("chimneys") or []) if ch.get("look") == "chimney_brick"]
    assert len(stacks) == 1 and stacks[0]["z0"] == 0.0               # the red-brick stack up the far end wall
    # the palisade from the corner and the old one are the two sides of the same switch
    names = {l["name"]: _sw(l) for l in _landmarks() if l["name"].startswith("The Crosby, garden palisade")}
    assert "crosby_pub_r2" in names["The Crosby, garden palisade from the corner"]
    assert "!crosby_pub_r2" in names["The Crosby, garden palisade"]
    house = next(l for l in _landmarks() if l["name"].startswith("Crosby, long white house after the pub"))
    assert "crosby_pub_r2" in _sw(house) and house["model_opts"]["blocks"][0]["roof"]["look"] == "slate_dark"


def test_move_to_road_moves_along_the_road(monkeypatch):
    import shapely
    import landmarks as L

    class Surf:
        te, tn = np.array([1.0]), np.array([0.0])                   # the road runs east

        def station_offset(self, x, y):
            return np.array([0]), np.array([-20.0]), None           # on the right

    class Sc:
        buildings = [({}, shapely.box(0, -25, 10, -15))]
        rebuilt = False

        def _prepare_building_context(self):
            Sc.rebuilt = True

    lm = L.Landmarks.__new__(L.Landmarks)
    lm.sc, lm.surface = Sc(), Surf()
    lm.items = [{"name": "x", "_found": [0], "move_to_road": {"m": 0.0, "along_m": -24.0}}]
    lm._move_to_road()
    g = lm.sc.buildings[0][1]
    assert abs(g.bounds[0] + 24.0) < 1e-6 and abs(g.bounds[1] + 25.0) < 1e-6 and Sc.rebuilt


def test_ramsey_forecourt_carries_its_brand_only_while_on():
    lm = [l for l in _landmarks() if l.get("building") == "Ramsey Automotive Centre"]
    new = [l for l in lm if l.get("switch") == "ramsey_fuel_r2"]
    old = [l for l in lm if l.get("switch") == "!ramsey_fuel_r2"]
    assert len(new) == 1 and len(old) == 1
    assert new[0]["model_opts"]["brand"] == "ramsey_mp" and "brand" not in old[0]["model_opts"]
    br = _scenery()["petrol_brands"]["brands"]["ramsey_mp"]
    assert br["totem_at"] == "start" and br["kiosk_panel"] == "ramsey_spar_kiosk"
    panels = yaml.safe_load((ROOT / "config/branding.yaml").read_text(encoding="utf-8"))["panels"]
    for pid in ("ramsey_mp_emblem", "ramsey_mp_totem", "ramsey_spar_kiosk"):
        assert pid in panels and (ROOT / f"assets/branding/panels/{pid}.png").exists()
    assert any(i.get("text") == "SPAR" for i in panels["ramsey_spar_kiosk"]["items"])
    shop = [l for l in _landmarks() if l["name"].startswith("Parliament Square, forecourt shop")]
    assert {tuple(_sw(l)) for l in shop} == {("ramsey_fuel_r2",), ("!ramsey_fuel_r2",)}


class _Lay:
    """Records every quad drawn (look, points)."""

    def __init__(self):
        self.quads = []

    def look(self, kind, look, x, y, pts, n, **kw):
        self.quads.append((look, [tuple(p) for p in pts]))

    def textured(self, kind, look, x, y, pts, n, *a, **kw):
        self.quads.append((look, [tuple(p) for p in pts]))

    def mesh(self, kind, mat, *a, **kw):
        lay = self

        class _M:
            def face(self, pts, n, uv=None, *a, **kw):
                lay.quads.append((mat, [tuple(p) for p in pts]))
        return _M()


def _P(x, y, z):
    return (float(x), float(y), float(z))


def test_petrol_station_band():
    import street_furniture as sf
    t, f = np.array([1.0, 0.0]), np.array([0.0, 1.0])

    def stripe_z(brand):
        lay = _Lay()
        sf.petrol_station(lay, 0.0, 0.0, 0.0, t, f, _P, w=20, d=10, kind="Buildings", stripe="sign_red", h=4.6,
                          pumps=False, brand=brand)
        zs = [p[2] for look, pts in lay.quads if look == "sign_red" for p in pts]
        return min(zs), max(zs)
    lo, hi = stripe_z(None)
    assert abs(lo - 4.72) < 1e-6 and abs(hi - 5.02) < 1e-6          # the thin stripe of 0.27.0
    lo, hi = stripe_z({"fascia": "stripe", "look": "sign_red", "band_m": [0.3, 0.64]})
    assert abs(lo - 4.9) < 1e-6 and abs(hi - 5.24) < 1e-6           # Ramsey's broad band


def test_school_entries():
    lm = [l for l in _landmarks() if l["name"].startswith("Ramsey Grammar School")]
    assert len(lm) == 3 and all("ramsey_school_r2" in _sw(l) for l in lm)   # T-094 adds the range's round 3
    hall = next(l for l in lm if "old hall" in l["name"])
    front = hall["model_opts"]["blocks"][0]["faces"]["front"]["openings"]
    assert len(front) == 4 and all(o["kind"] == "arched" for o in front)          # four round-headed windows
    assert hall["model_opts"]["blocks"][0]["roof"]["type"] == "hipped"
    rng = next(l for l in lm if "long range" in l["name"] and "!ramsey_school_r3" in _sw(l))
    b = rng["model_opts"]["blocks"]
    assert b[1]["z0"] == b[0]["eave"] and b[1]["rect"][2] > b[0]["rect"][2] + 2.0  # upper floor set in over the pent roof
    assert all(x["look"] != "brick_buff" for x in b)                 # not the blank buff box of 0.39.1


def test_ramsey_forecourt_has_ground_and_a_shop_front_under_its_fascia():
    """0.40.1: the canopy stood on grass and its SPAR fascia hung clear of the shop (lap render at 38,205 m)."""
    lm = [l for l in _landmarks() if l["name"] == "Parliament Square, filling station forecourt ground (right)"]
    assert len(lm) == 1 and lm[0]["type"] == "ground" and lm[0].get("switch") == "ramsey_fuel_r2"
    assert lm[0]["material"] == "hardstanding" and lm[0]["side"] == "R" and lm[0].get("clear") is True
    a, b = lm[0]["station_ref"]
    assert a <= 38213 and b >= 38235 and float(lm[0]["to_edge_m"]) >= 25          # under the whole canopy, to the shop
    assert _scenery()["petrol_brands"]["brands"]["ramsey_mp"]["kiosk_front"] is True
    assert "kiosk_front" not in _scenery()["petrol_brands"]["brands"].get("kaneens", {})   # Union Mills as it was
    fc = [l for l in _landmarks() if l.get("building") == "Ramsey Automotive Centre"]
    new = [l for l in fc if l.get("switch") == "ramsey_fuel_r2"][0]
    old = [l for l in fc if l.get("switch") == "!ramsey_fuel_r2"][0]
    assert new["model_opts"].get("along_road") is True and "along_road" not in old["model_opts"]   # false = 0.39.1's canopy


def test_a_landmark_tree_keeps_the_species_its_note_names():
    """0.40.1: the Crosby's red-leaved tree (7,688 m R) was swapped for a common broadleaf and drawn green."""
    import inspect
    sys.path.insert(0, str(ROOT / "pipeline"))
    import scenery
    import tree_kinds
    tree = [l for l in _landmarks() if l["name"] == "The Crosby, red-leaved tree in the garden"]
    assert len(tree) == 1 and tree[0]["species"] == "copper_beech" and "copper_beech" in tree_kinds.STRONG
    assert _scenery()["tree_kinds"]["landmark_species_kept"] is True
    assert "named" in inspect.signature(scenery.Scenery._tree).parameters
    src = (ROOT / "pipeline/landmarks.py").read_text(encoding="utf-8")
    assert src.count("named=isinstance(") == 2                       # both landmark tree paths pass it on
