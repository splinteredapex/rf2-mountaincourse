"""Near-field hedgerow foliage (pipeline/hedgerow.py, pipeline/hedgeart.py; 14 Dec 2026).

On a straight test road with a hedge, a Manx bank (hedge pieces logged twice, as scenery._wall does) and a wall: the
tufts stand only by edges within reach, never past the road edge, none over the phantom hedge of a bank, none above the
moor line, the LOD1 cards are fewer and lighter than LOD0, clipped hedges get far fewer, low density fewer than high,
and the switch off adds nothing."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import hedgeart  # noqa: E402
import hedgerow  # noqa: E402
from scenery import Layer  # noqa: E402

HALF = 3.0


class Surf:
    """A straight road along +x (east), left = +y; flat ground at z 100 (moor_z set per test)."""

    def station_offset(self, e, n):
        e, n = np.atleast_1d(e), np.atleast_1d(n)
        i = np.clip(np.round(e).astype(int), 0, 400)
        return i, n.astype(float), np.zeros(len(e))

    def __call__(self, e, n):
        return np.full(len(np.atleast_1d(e)), 100.0)


class Sc:
    def __init__(self, cfg, logs, moor_z=230.0):
        n = 401
        self.st = np.arange(n, dtype=float) + 50000.0     # stations with no survey rows (unsurveyed rates)
        self.pe, self.pn = np.arange(n, dtype=float), np.zeros(n)
        self.le, self.ln = np.zeros(n), np.ones(n)
        self.half = np.full(n, HALF)
        self.c = {"near_tufts": cfg, "moor_bank_above_m": moor_z}
        self.root = ROOT
        self.work = Path("/nonexistent")
        self.stats = {}
        self.edge_log = logs

    def flavour(self, i):
        return {}

    def on_tarmac(self, surface, e, n, margin=1.0):
        return np.zeros(len(np.atleast_1d(e)), bool)


def line(y, x0=20.0, x1=380.0):
    return np.c_[np.linspace(x0, x1, 73), np.full(73, y)]


def run(cfg, logs, moor_z=230.0):
    lay = Layer(lambda e, n: int(e // 100))
    lay.grid = {"NearTufts": 30}
    Layer.lod_kinds = {"NearTufts"}
    sc = Sc(cfg, logs, moor_z)
    st = hedgerow.place(sc, lay, Surf(), lambda e, n, z: np.array([e, n, z], float))
    Layer.lod_kinds = set()
    return st, lay


def verts(lay, lod1=False):
    parts = lay.parts_lod1 if lod1 else lay.parts
    v = [np.asarray(m.v) for (name, mat), m in parts.items() if name.startswith("NearTufts") and m.v]
    return np.concatenate(v) if v else np.zeros((0, 3))


def logs_basic():
    hedge = line(HALF + 1.0)                                  # left, its centre 1 m off the edge (w 1.0)
    far = line(-(HALF + 12.0))                                # right, 12 m off: beyond reach
    bank_d = line(HALF + 1.5, 100, 200)
    return [(hedge, 1.8, 1.0, "hedge", "Hedges", 0.0),
            (far, 1.8, 1.0, "hedge", "Hedges", 0.0),
            (bank_d, 2.2, 1.6, "hedge", "Hedges", 0.0),       # phantom: logged before it became a bank + hedge
            (bank_d.copy(), 1.0, 1.6, "bank", "Walls", 0.0),
            (bank_d.copy(), 1.3, 1.3, "hedge", "Hedges", 0.45)]


def test_tufts_only_within_reach_and_never_on_the_road():
    st, lay = run({"enabled": True, "density": "high"}, logs_basic())
    assert st["tufts"] > 300
    v = verts(lay)
    assert (np.abs(v[:, 1]) >= HALF - 0.01).all(), "a card reaches over the road"
    assert (np.abs(v[:, 1]) < HALF + 8).all(), "a tuft by the far hedge (12 m off)"
    assert st.get("phantom_hedges") == 1


def test_lod1_fewer_and_lighter():
    st, lay = run({"enabled": True, "density": "high"}, logs_basic())
    t0 = sum(m.tris for (n_, _), m in lay.parts.items() if n_.startswith("NearTufts"))
    t1 = sum(m.tris for (n_, _), m in lay.parts_lod1.items() if n_.startswith("NearTufts"))
    assert 0 < t1 < 0.3 * t0
    for (n_, mat), m in lay.parts.items():
        if n_.startswith("NearTufts"):
            assert mat == "veg_hedge" and len(m.near_f) == len(m.f)     # all LOD0 faces are near detail (not copied)


def test_density_and_switch():
    hi, _ = run({"enabled": True, "density": "high"}, logs_basic())
    lo, _ = run({"enabled": True, "density": "low"}, logs_basic())
    off, lay = run({"enabled": False}, logs_basic())
    assert lo["tufts"] < 0.7 * hi["tufts"]
    assert off == {} and not verts(lay).size


def test_nothing_on_the_moor():
    st, lay = run({"enabled": True}, logs_basic(), moor_z=50.0)
    assert st["tufts"] == 0 and st["skipped_moor_m"] > 0
    st2, _ = run({"enabled": True, "moor": True}, logs_basic(), moor_z=50.0)
    assert st2["tufts"] > 0


def test_clipped_hedges_are_nearly_bare():
    r_wild = hedgerow._Rates(hedgerow.DEFAULTS, ("hedge", "high", "dense overgrown hawthorn hedge"), {})
    r_clip = hedgerow._Rates(hedgerow.DEFAULTS, ("hedge", "mid", "clipped privet hedge"), {})
    assert r_clip.face < 0.3 * r_wild.face and r_clip.top < 0.1 * r_wild.top
    r_gorse = hedgerow._Rates(hedgerow.DEFAULTS, ("sod_bank", "mid", "grass bank with gorse"), {})
    assert r_gorse.gorse > 0.5


def test_atlas_cells():
    for name in hedgeart.CELLS:
        u0, v0, u1, v1 = hedgeart.cell_rect(name)
        assert 0 <= u0 < u1 <= 1 and 0 <= v0 < v1 <= 1
    for look, names in hedgeart.LOOKS.items():
        assert look in hedgeart.FILL and look in hedgeart.CARD_M and look in hedgerow.SIZE
        assert all(n in hedgeart.CELLS for n in names)


def test_clipped_from_any_covering_row_and_bare(tmp_path):
    """review-v0.32.0 finding 2: a hedge is clipped when ANY covering film row says so (here the lower-ranked 2023 row
    loses to nothing but the Harrison high row says only "low hedge"), and then its face, top, foot and the bank face
    in that cell are kept bare; clipped_v2 off = the 0.32.0 rates from the best row's words."""
    f = tmp_path / "s.csv"
    f.write_text("station_from_m,station_to_m,side,kind,value,height,setback,notes,confidence,film,t_from_s,t_to_s\n"
                 "100,200,L,edge,hedge,low,1,low hedge and pavement,high,video_harrison,1,2\n"
                 "120,180,L,edge,hedge,mid,1,clipped green hedge on low wall,med,video_harrison,1,2\n", encoding="utf-8")
    cells = hedgerow.survey_cells(f)
    assert cells[("L", 15)][3] and not cells[("L", 11)][3]
    on = hedgerow._Rates(hedgerow.DEFAULTS, cells[("L", 15)], {})
    off = hedgerow._Rates({**hedgerow.DEFAULTS, "clipped_v2": {"enabled": False}}, cells[("L", 15)], {})
    assert on.clipped and not off.clipped
    assert on.top == 0.0 and on.face < 0.05 and on.foot <= 0.15 and on.bank_face <= 0.15
    rng = np.random.default_rng(1)
    assert {on.foot_look(rng) for _ in range(50)} == {"grass"} and {on.face_look(rng) for _ in range(50)} == {"grass"}
    assert "blossom" not in {on.sprig(rng) for _ in range(200)}


def test_clipped_hedge_line_nearly_bare_and_top_sprigs_low():
    hedge = line(HALF + 1.0)
    logs = [(hedge, 1.8, 1.0, "hedge", "Hedges", 0.0)]

    def run_rows(cfg, row):
        orig = hedgerow.survey_cells
        hedgerow.survey_cells = lambda p: {("L", c): row for c in range(5000, 5045)}
        try:
            return run(cfg, logs)
        finally:
            hedgerow.survey_cells = orig
    wild = ("hedge", "mid", "hedge")
    clip = ("hedge", "mid", "hedge", True)
    tops, orig_tuft = [], hedgeart.tuft

    def rec(m0, m1, P, rng, look, x, y, z, h, *a, **k):
        tops.append(z + h)
        return orig_tuft(m0, m1, P, rng, look, x, y, z, h, *a, **k)
    hedgeart.tuft = rec
    try:
        st_w, _ = run_rows({"enabled": True}, wild)
        top_w = max(tops)
        tops.clear()
        st_o, _ = run_rows({"enabled": True, "clipped_v2": {"enabled": False}}, wild)
        top_o = max(tops)
    finally:
        hedgeart.tuft = orig_tuft
    st_c, _ = run_rows({"enabled": True}, clip)
    st_oc, _ = run_rows({"enabled": True, "clipped_v2": {"enabled": False}}, clip)
    assert st_c["tufts"] < 0.2 * st_w["tufts"] and st_c["by_part"].get("top", 0) == 0
    assert st_oc["tufts"] == st_o["tufts"]              # off: the 4th field (any row) is ignored, the words say nothing
    assert top_w <= 100.0 + 1.8 + 0.45 + 0.01 < top_o  # no sprig's top more than wild_top_above_m over the hedge (0.32: more)


def test_texture_entry_keeps_the_atlas_for_ibl():
    keep, put = {}, (lambda *a, **k: None)
    e = hedgeart.texture_entry("veg_hedge", put, 191, {"bump": "bump"}, keep=keep)
    assert e["kind"] == "cutout" and keep["rgba"].shape[-1] == 4
