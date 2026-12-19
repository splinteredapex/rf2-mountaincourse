"""The verge strip at the feet of hedges, banks and walls (T-012, pipeline/verge_foot.py, scenery.verge_foot).

On a straight test road (left = +y) with a hedge 1 m off the edge, a sod bank whose foot stands at the road edge and a
wall: the strip follows the survey row (long, fern, none) or the rule, never comes nearer the road edge than its clear
distance, keeps off pavement and mouth rows, adds nothing in skip_m, gives LOD1 a share of the cards, covers the named
fern bank's face, and the switch off adds nothing. Plus the committed survey file and the config block."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import verge_foot  # noqa: E402
from scenery import Layer  # noqa: E402

HALF = 3.0
S0 = 30000.0
COLS = ["station_m", "side", "film", "t_s", "edge", "strip", "umbel", "fern", "bramble", "width_m", "height_m", "face",
        "confidence", "basis", "note"]


class Surf:
    def station_offset(self, e, n):
        e, n = np.atleast_1d(e), np.atleast_1d(n)
        i = np.clip(np.round(e).astype(int), 0, 400)
        return i, n.astype(float), np.zeros(len(e))

    def __call__(self, e, n):
        return np.full(len(np.atleast_1d(e)), 100.0)


class Sc:
    def __init__(self, cfg, logs, work, pav_rows=()):
        n = 401
        self.st = np.arange(n, dtype=float) + S0
        self.pe, self.pn = np.arange(n, dtype=float), np.zeros(n)
        self.le, self.ln = np.zeros(n), np.ones(n)
        self.half = np.full(n, HALF)
        self.c = {"verge_foot": cfg, "moor_bank_above_m": 230.0}
        self.root = ROOT
        self.work = Path(work)
        self.stats = {}
        self.edge_log = logs
        self.pav = np.zeros((n, 2), bool)
        for a, b in pav_rows:
            self.pav[a:b, 0] = True
        self.junc = np.zeros((n, 2), bool)
        self.mouth_gw = np.zeros((n, 2), bool)

    def junctions(self):
        pass

    def on_tarmac(self, surface, e, n, margin=1.0):
        return np.zeros(len(np.atleast_1d(e)), bool)

    def on_side_road(self, e, n, margin=1.0):
        return np.zeros(len(np.atleast_1d(e)), bool)


def line(y, x0=20.0, x1=380.0):
    return np.c_[np.linspace(x0, x1, 73), np.full(73, y)]


def survey(tmp, rows):
    (tmp / "data").mkdir(exist_ok=True)
    with (tmp / "data/verge_survey.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        for r in rows:
            w.writerow({**{k: "0" for k in COLS}, "film": "video_2023", "confidence": "high", "basis": "SEEN", "face": "grass",
                        "note": "", **r})


def logs_basic():
    hedge = line(HALF + 1.0 + 0.5, 20, 180)                 # left: centre 1.5 m off, w 1.0, foot 1.0 m from the edge
    bank = line(HALF + 0.9 + 0.2, 200, 380)                 # left: w 1.8, foot 0.2 m from the edge (no verge)
    wall = line(-(HALF + 2.0), 20, 380)                     # right: a wall 2 m off
    return [(hedge, 1.8, 1.0, "hedge", "Hedges", 0.0), (bank, 2.2, 1.8, "bank", "Walls", 0.0),
            (wall, 1.2, 0.5, "stone_wall", "Walls", 0.0)]


def run(cfg, logs, tmp, rows=(), pav_rows=()):
    survey(tmp, rows)
    lay = Layer(lambda e, n: int(e // 100))
    lay.grid = {"NearTufts": 30}
    Layer.lod_kinds = {"NearTufts"}
    sc = Sc(cfg, logs, tmp, pav_rows)
    st = verge_foot.place(sc, lay, Surf(), lambda e, n, z: np.array([e, n, z], float))
    Layer.lod_kinds = set()
    return st, lay


def verts(lay, lod1=False):
    parts = lay.parts_lod1 if lod1 else lay.parts
    v = [np.asarray(m.v) for (name, mat), m in parts.items() if name.startswith("NearTufts") and m.v]
    return np.concatenate(v) if v else np.zeros((0, 3))


ON = {"enabled": True, "skip_m": [], "lod1_every": 3}


def test_strip_never_reaches_the_road_and_has_lod1(tmp_path):
    st, lay = run(ON, logs_basic(), tmp_path)
    assert st["cards"] > 500
    v = verts(lay)
    assert (np.abs(v[:, 1]) - HALF >= verge_foot.DEFAULTS["face_clear_m"] - 0.02).all(), "a card over the road edge"
    assert st["min_clear_m"] >= verge_foot.DEFAULTS["face_clear_m"] - 0.02 and st["in_guard"] == 0
    # on the open verge (the hedge, x < 180), nothing nearer than clear_m
    hed = v[v[:, 0] < 175]
    hed = hed[hed[:, 1] > 0]
    assert (hed[:, 1] - HALF >= verge_foot.DEFAULTS["clear_m"] - 0.02).all()
    t0 = sum(m.tris for (n_, _), m in lay.parts.items() if n_.startswith("NearTufts"))
    t1 = sum(m.tris for (n_, _), m in lay.parts_lod1.items() if n_.startswith("NearTufts"))
    assert 0 < t1 < 0.45 * t0
    for (n_, mat), m in lay.parts.items():
        if n_.startswith("NearTufts"):
            assert mat == "veg_hedge" and len(m.near_f) == len(m.f)      # LOD0 only, never copied into LOD1


def test_rule_where_no_row_long_at_hedge_short_at_wall(tmp_path):
    st, _ = run(ON, logs_basic(), tmp_path)
    assert st["by_basis_m"]["SEEN"] == 0 and st["by_basis_m"]["ESTIMATED"] > 0
    assert st["by_kind_m"]["long"] > 100 and st["by_kind_m"]["short"] > 100
    assert verge_foot.rule_strip("wall", False) == "short" and verge_foot.rule_strip("hedge", True) == "short"


def test_survey_row_none_and_fern(tmp_path):
    rows = [{"station_m": S0 + 100, "side": "L", "edge": "pavement", "strip": "none"},
            {"station_m": S0 + 300, "side": "L", "edge": "sod_bank", "strip": "fern", "fern": "1", "width_m": "1",
             "height_m": "0.8"}]
    st, _ = run(ON, logs_basic(), tmp_path, rows)
    base, _ = run(ON, logs_basic(), tmp_path)
    assert st["by_kind_m"].get("fern", 0) > 50
    assert st["by_look"].get("fern", 0) > 10
    assert st["by_kind_m"].get("long", 0) < base["by_kind_m"]["long"]       # the village row holds 80 m: no strip there


def test_guards_skip_and_switch(tmp_path):
    full, _ = run(ON, logs_basic(), tmp_path)
    pav, lay = run(ON, logs_basic(), tmp_path, pav_rows=[(0, 400)])
    v = verts(lay)
    assert not (v[:, 1] > 0).any(), "a card on a pavement row"
    skip, _ = run({**ON, "skip_m": [[S0, S0 + 400]]}, logs_basic(), tmp_path)
    assert skip.get("cards", 0) == 0 < full["cards"]
    off, lay = run({"enabled": False}, logs_basic(), tmp_path)
    assert off == {} and not verts(lay).size


def test_fern_bank_covers_the_face(tmp_path):
    fb = [{"from": S0 + 220, "to": S0 + 360, "side": "L", "every_m": 0.35, "rows_m": [0.1, 0.6, 1.1, 1.6], "batter_m": 0.2,
           "why": "test"}]
    st, lay = run({**ON, "fern_banks": fb}, logs_basic(), tmp_path)
    assert st["fern_bank_tufts"] > 600
    v = verts(lay)
    face = v[(v[:, 0] > 225) & (v[:, 0] < 355) & (v[:, 1] > 0)]
    assert face[:, 2].max() > 101.5                           # up the face, not only at the foot
    assert (face[:, 1] - HALF >= verge_foot.DEFAULTS["face_clear_m"] - 0.02).all()
    assert st["by_look"].get("fern_male", 0) > 300


def test_check_reads_the_build_csv(tmp_path):
    with (tmp_path / "verge_foot.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["min_clear_m", "in_guard", "x_local"])
        w.writerows([[0.4, 0, 1], [0.05, 0, 2], [0.5, 1, 3]])
    n, near, guard, worst = verge_foot.check(tmp_path)
    assert (n, near, guard, worst) == (3, 1, 1, 0.05)


def test_survey_file_is_seen_and_well_formed():
    p = ROOT / "data/verge_survey.csv"
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    assert len(rows) > 500 and list(rows[0].keys()) == COLS
    strips = {"none", "short", "long", "umbel", "fern", "bramble", "unclear"}
    for r in rows:
        assert r["side"] in ("L", "R") and r["film"] in ("video_2023", "video_harrison")
        assert r["strip"] in strips and r["basis"].startswith("SEEN") and float(r["t_s"]) > 0
        assert r["confidence"] in ("high", "med", "low")
    s = verge_foot.load_survey(p, ["video_2023", "video_harrison"])
    assert len(s["L"]) > 100 and len(s["R"]) > 100


def test_config_block():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    vf = c["verge_foot"]
    assert vf["enabled"] is True
    sk = [tuple(x) for x in vf["skip_m"]]
    assert (2000, 2500) in sk and (40900, 55400) in sk                    # the fps floor and the Mountain
    assert all(b.get("why") for b in vf["fern_banks"])
    rg = c["rough_verges_survey"]["lush"]["sward"]["ragged"]
    assert rg["enabled"] is True
