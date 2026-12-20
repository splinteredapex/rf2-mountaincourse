"""The Quarterbridge pub rebuild (14 Dec 2026, docs/landmarks/quarterbridge.md): the switch, the config and the builder."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

# the mapped footprint "The Quarterbridge" (BNG metres)
FOOT = [(236742.1, 476203.6), (236747.6, 476207.4), (236740.8, 476219.8), (236737.3, 476218.7), (236737.9, 476217.3),
        (236732.0, 476214.9), (236729.7, 476216.0), (236727.1, 476215.1), (236726.3, 476213.2), (236729.0, 476206.0),
        (236731.3, 476205.0), (236734.0, 476200.1)]


def _entries():
    items = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
    return [it for it in items if it.get("name") == "Quarterbridge pub"]


def test_switch_picks_one_model():
    import landmarks
    old, new = _entries()
    assert old["switch"] == "!quarterbridge_v2" and old["model"] == "inn"
    assert new["switch"] == "quarterbridge_v2" and new["model"] == "quarterbridge" and new["model_only"]
    for v2 in (True, False):
        sc = SimpleNamespace(c={"quarterbridge_v2": v2})
        assert landmarks.switched_on(sc, old) is (not v2)
        assert landmarks.switched_on(sc, new) is v2
    course = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    assert course["scenery"]["quarterbridge_v2"] is True


class _Mesh:
    def __init__(self, rec, key):
        self.rec, self.key = rec, key

    def face(self, pts, normal=None, uv=None, tint=None):
        self.rec.append((self.key, len(pts), [tuple(p) for p in pts]))


class _Lay:
    def __init__(self):
        self.faces = []

    def mesh(self, kind, material, e, n, lod=0):
        return _Mesh(self.faces, (kind, material))

    def look(self, kind, look, e, n, pts, normal=None, corners=True):
        self.faces.append(((kind, look), len(pts), [tuple(p) for p in pts]))

    textured = look


def _build(opts=None):
    import landmark_models
    poly = shapely.Polygon(FOOT)
    new = _entries()[1]
    it = {**new, "model_opts": {**new["model_opts"], **(opts or {})}}
    sc = SimpleNamespace(te=np.array([0.0]), tn=np.array([1.0]), le=np.array([-1.0]), ln=np.array([0.0]), half=np.array([6.0]))

    def surface(x, y):
        return np.full(np.shape(np.atleast_1d(x)), 12.0)
    surface.station_offset = lambda x, y: (np.array([0]), np.array([20.0]), None)
    lay = _Lay()
    landmark_models.MODELS["quarterbridge"](SimpleNamespace(sc=sc), it, poly, {}, lay, surface, lambda x, y, z: (x, y, z))
    return lay.faces


def test_builder_three_parts_and_cost():
    faces = _build()
    tris = sum(n - 2 for _, n, _ in faces)
    assert 800 < tris < 6000, tris                     # near detail, but a small share of the 1.5 M view budget
    roofs = [f for f in faces if f[0][0] == "Roofs"]
    top = max(p[2] for _, _, pts in roofs for p in pts)
    main_top = max(p[2] for (k, look), _, pts in roofs if look == "slate_grey" for p in pts)
    # the wing's roof is the highest thing (3 m over the main eaves, photograph 2018): 12 + 8.8 + rise
    assert main_top > 12.0 + 8.8 + 2.0 and top >= main_top
    assert any(look == "tile_red" for (k, look), _, _ in roofs)          # the wing's red ridge and hip tiles
    # every vertex near the mapped footprint (the yard and canopy stand a little outside it)
    poly = shapely.Polygon(FOOT).buffer(3.5)
    assert all(poly.contains(shapely.Point(p[0], p[1])) for _, _, pts in faces for p in pts)


def test_east_lettering_scaled_to_the_two_storey_wall():
    faces = _build()
    brand = [pts for (k, mat), _, pts in faces if "brand" in str(mat)]
    widths = sorted(max(np.hypot(p[0] - q[0], p[1] - q[1]) for p in pts for q in pts) for pts in brand)
    # OKELL'S 0.34 of the 8.3 m east end (film 56.3 s): about 2.8 m, not 4.8 m as on the 14 m wall of 0.32
    assert any(2.4 < w < 3.2 for w in widths), widths
