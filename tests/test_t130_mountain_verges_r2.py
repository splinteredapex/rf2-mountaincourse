"""T-130: the Mountain's verges rough, not mown (pipeline/moor_verge.py tufts, config/course.yaml scenery.mountain_tufts,
config/materials.yaml texture_budget.items.moor_verge_rough)."""
import csv
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import moor_verge  # noqa: E402
import texbudget  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
ST = CFG["scenery"]["mountain_tufts"]


def test_switch_on_placed_after_banks_r2_and_says_what_false_restores():
    keys = list(CFG["scenery"].keys())
    assert ST["enabled"] is True
    assert keys.index("mountain_tufts") > keys.index("banks_r2")
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    block = text[text.index("T-130 (20 Dec 2026"):text.index("mountain_tufts: {")]
    assert "as lap 0.40.22" in block
    assert ST["kind"] == "MoorCover"                     # the moor plants' kind: draw distance, LOD, no shadow
    a, b = ST["stations"]
    assert a >= 42700 and b <= 55950                     # 42,264 and before, Brandish (56,426 on): not touched
    h0, h1 = ST["height_m"]
    assert 0.05 <= h0 < h1 <= 0.45                       # low tufts, under the fence's lowest wire


def test_ground_item_on_and_scrub_unchanged():
    raw = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    item = raw["texture_budget"]["items"]["moor_verge_rough"]
    assert texbudget.item_on(item)
    c = texbudget.load()
    mv = c["materials"]["moor_verge_mtn"]                # T-134: the Mountain verge's own material carries the maps
    assert not mv.get("maps_of")                         # its own maps, not scrub's
    assert mv["macro"]["gen"] == "moor_mosaic" and mv["macro"]["tile_m"] == 64 and mv["macro"]["size"] == 2048
    assert c["pbr"]["scenery"]["materials"]["moor_verge_mtn"]["overlay_px"] == 2048
    assert c["materials"]["moor_verge"]["maps_of"] == "scrub"   # T-134: plain moor_verge as lap 0.40.22
    sm = c["materials"]["scrub"]["macro"]                # the open moor keeps its 256 m mosaic
    assert sm["tile_m"] == 256 and sm["size"] == 4096
    assert c["materials"]["moor_grass"].get("maps_of") == "scrub"
    assert c["pbr"]["scenery"]["materials"]["scrub"]["overlay_chroma"] == 0.0
    # no road material is touched by the item
    assert all(not p.startswith(("materials.road", "materials.tarmac", "materials.line_")) for p in item["set"])


def test_off_restores():
    assert moor_verge.configure_tufts({"scenery": {"mountain_tufts": {**ST, "enabled": False}}}) is None
    assert moor_verge.tufts(None, None, None, None, 0, 1.0, np.ones(3, bool), 0.0) == 0
    raw = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    raw["texture_budget"]["items"]["moor_verge_rough"]["on"] = False
    c = texbudget.apply(raw)
    assert c["materials"]["moor_verge"]["maps_of"] == "scrub"


# ---- placement on a stub scenery along the real course at 47,150-47,350 (world = local coordinates)
class _Mesh:
    def __init__(self, store, lod):
        self.store, self.lod = store, lod

    def face(self, pts, n, uv, tint=None, vn=None):
        self.store.append((self.lod, np.asarray(pts, float)))


class _Lay:
    def __init__(self):
        self.faces, self.kinds = [], set()

    def mesh(self, kind, mat, x, y, lod=0):
        assert mat == "veg_moor"
        self.kinds.add(kind)
        return _Mesh(self.faces, lod)


def _centre(a, b):
    rows = list(csv.DictReader(open(ROOT / "data/course_centreline.csv", encoding="utf-8")))
    s = np.array([float(r["station_m"]) for r in rows])
    p = np.array([(float(r["easting"]), float(r["northing"])) for r in rows])
    st = np.arange(a, b, 1.0)
    return st, np.c_[np.interp(st, s, p[:, 0]), np.interp(st, s, p[:, 1])]


class _Surface:
    def __init__(self, pts):
        from scipy.spatial import cKDTree
        self.pts, self.tree = pts, cKDTree(pts)
        t = np.gradient(pts, axis=0)
        self.t = t / np.linalg.norm(t, axis=1, keepdims=True)

    def __call__(self, x, y):
        return np.zeros(np.shape(x))

    def station_offset(self, x, y):
        _, k = self.tree.query(np.c_[x, y])
        d = np.c_[x, y] - self.pts[k]
        o = d[:, 0] * -self.t[k, 1] + d[:, 1] * self.t[k, 0]
        return k, o, None


class _Sc:
    def __init__(self, st, pts, fence_m):
        n = len(st)
        t = np.gradient(pts, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        self.st, self.pe, self.pn = st, pts[:, 0], pts[:, 1]
        self.te, self.tn = t[:, 0], t[:, 1]
        self.le, self.ln = -t[:, 1], t[:, 0]
        self.half = np.full(n, 3.3)
        self._origin_en = (0.0, 0.0)
        fence = pts + (3.3 + fence_m) * np.c_[self.le, self.ln]
        self.edge_log = [(fence, 1.1, 0.06, "fence_wire", "Walls", 0.0)]

    def on_tarmac(self, surface, x, y, m):
        return np.zeros(len(np.atleast_1d(x)), bool)

    def on_side_road(self, x, y, m):
        return np.zeros(len(np.atleast_1d(x)), bool)

    def verge_strip_w(self):
        return np.zeros((len(self.st), 2))

    def _moor_tint(self, xy, verge=False, share=0.6):
        return np.full((len(xy), 3), 0.8)


@pytest.fixture
def placed():
    import moortint
    moortint._road()
    old = moor_verge.TUFTS[0]
    moor_verge.configure_tufts(CFG)
    st, pts = _centre(47150, 47350)
    sc, surf, lay = _Sc(st, pts, 5.0), _Surface(pts), _Lay()
    n = moor_verge.tufts(sc, lay, surf, lambda *q: q, 0, 1.0, np.ones(len(st), bool), -1e9)
    yield sc, surf, lay, n
    moor_verge.TUFTS[0] = old


def test_tufts_dense_near_the_road_thinning_out_off_tarmac_and_fence(placed):
    sc, surf, lay, n = placed
    assert lay.kinds == {"MoorCover"}
    assert 1000 < n < 3000                                   # 200 m, one side: about 5-15 a metre of road
    feet = np.concatenate([f[1][:2] for f in lay.faces if f[0] == 0])[:, :2]
    _, o, _ = surf.station_offset(feet[:, 0], feet[:, 1])
    past = o - 3.3
    assert past.min() > -0.3                                 # nothing reaches onto the carriageway (card half-width)
    assert past.max() < 9.6
    near, mid, far = ((past > lo) & (past < hi) for lo, hi in ((0, 1.2), (1.2, 3.0), (5.5, 9.0)))
    # T-134: the first 1.2 m thinned (0.26 -> 0.7 m2 a tuft), the long-grass band (scenery.mountain_band) stands there
    assert mid.sum() / 1.8 > far.sum() / 3.5 and near.sum() / 1.2 > far.sum() / 3.5   # thinning to the fence
    centres = np.array([f[1][:2, :2].mean(0) for f in lay.faces if f[0] == 0])
    _, oc, _ = surf.station_offset(centres[:, 0], centres[:, 1])
    assert (np.abs(oc - (3.3 + 5.0)) > 0.25).all()           # no clump stands on the fence line
    tops = np.concatenate([f[1][2:] for f in lay.faces if f[0] == 0])[:, 2]
    assert tops.max() < 0.45 / 0.92 * 1.2                    # low tufts (card over plant height x jitter)


def test_lod1_only_a_share(placed):
    _, _, lay, n = placed
    l0 = sum(1 for f in lay.faces if f[0] == 0)
    l1 = sum(1 for f in lay.faces if f[0] == 1)
    assert l0 >= 4 * n                                       # two crossed double-sided cards each
    assert 0 < l1 < 0.35 * n                                  # one single-sided card for a share of them


def test_not_off_the_mountain():
    import moortint
    moortint._road()
    old = moor_verge.TUFTS[0]
    moor_verge.configure_tufts(CFG)
    try:
        for a in (41700, 57000):
            st, pts = _centre(a, a + 150)
            lay = _Lay()
            n = moor_verge.tufts(_Sc(st, pts, 5.0), lay, _Surface(pts), lambda *q: q, 0, 1.0, np.ones(len(st), bool), -1e9)
            assert n == 0, a
    finally:
        moor_verge.TUFTS[0] = old
