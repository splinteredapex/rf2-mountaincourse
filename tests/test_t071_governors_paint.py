"""T-071 third part: the A18's give-way line and the white nose at Governor's Bridge (markings.ring_paint, switches
markings.governors_a18_give_way and markings.governors_nose), and the map's ring pieces no longer laid under the
ring (junction_layouts owns_ring_lines)."""
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import junction_layouts as jl  # noqa: E402
import markings  # noqa: E402

NAME = "Governor's Bridge roundabout"
TRACK = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))
MK = TRACK["markings"]


def _landmark():
    items = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
    return next(x for x in items if x.get("name") == NAME)


class _Mesh:
    def __init__(self, out):
        self.out = out

    def face(self, v, nrm, tint=None):
        self.out.append(("off", v))


class _Paint(markings.Paint):
    """Only what ring_paint needs: a straight course running north 10.5 m west of the ring's map point, 10.9 m wide
    (the widened hairpin's width at the ring), level at 80 m; poly() and the pad faces recorded, not built."""

    def __init__(self, cfg):
        lm = _landmark()
        x0, y0 = lm["point"]
        n = np.arange(-150.0, 150.0, 1.0)
        z = np.full(len(n), 80.0)
        self.sc = SimpleNamespace(pe=np.full(len(n), x0 - 10.5), pn=y0 + n, te=np.zeros(len(n)), tn=np.ones(len(n)),
                                  le=np.full(len(n), -1.0), ln=np.zeros(len(n)), half=np.full(len(n), 5.45), st=59854 + n)
        self.n = len(n)
        self.surface = lambda e, n_: np.full(np.shape(np.atleast_1d(e)), 80.0)
        self.c = {**markings.DEFAULTS, **cfg}
        self.kind, self.wear, self.stats, self.log = "Markings", None, {}, []
        self.out = []
        self.lay = SimpleNamespace(mesh=lambda kind, mat, e, n_: _Mesh(self.out))
        self.P = lambda e, n_, z_: (e, n_, z_)
        del z

    def poly(self, mat, pts):
        self.out.append(("on", pts))


def test_switches_on_and_documented():
    for key in markings.RING_PAINT_KEYS:
        assert MK[key]["enabled"] is True and MK[key]["ring"] == NAME
    text = (ROOT / "config/track.yaml").read_text(encoding="utf-8")
    assert text.count("false = the paint as driven in 0.39.1") >= 2
    assert MK["governors_a18_give_way"]["kind"] == "broken_arc" and MK["governors_nose"]["kind"] == "solid_area"
    sp = {j["name"]: j for j in yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))["junctions"]}
    assert sp[NAME]["owns_ring_lines"] is True


def test_give_way_is_one_broken_row_along_the_ring():
    g = MK["governors_a18_give_way"]
    p = _Paint({"governors_a18_give_way": g})
    p.ring_paint("governors_a18_give_way")
    length = abs(g["to_deg"] - g["from_deg"]) * math.pi / 180 * g["r_m"]
    n_marks = p.stats["governors_a18_give_way_marks"]
    assert n_marks == math.ceil((length - 0.05) / (g["mark_m"] + g["gap_m"]))
    full = n_marks * g["mark_m"] * g["depth_m"]          # the last dash is cut short at to_deg
    assert 0.5 * full < p.stats["governors_a18_give_way_m2"] <= full + 1e-6
    assert p.out                                         # drawn, on the course or on the pad beyond it
    assert p.log and p.log[0][0] == "governors_a18_give_way"


def test_nose_is_a_flush_area_from_the_island_to_the_ring():
    g = MK["governors_nose"]
    p = _Paint({"governors_nose": g})
    p.ring_paint("governors_nose")
    assert 20.0 < p.stats["governors_nose_m2"] < 60.0          # about 24 m long, 3.4 m wide at the ring
    on = [pts for k, pts in p.out if k == "on"]
    assert on and all(-5.45 - 1e-6 <= o <= 5.45 + 1e-6 for pts in on for _, o in pts)
    for k, v in p.out:
        if k == "off":
            assert all(abs(z - (80.0 + p.c["lift_m"])) < 1e-9 for _, _, z in v)   # on the level pad, lifted as paint


def test_off_draws_nothing():
    for key in markings.RING_PAINT_KEYS:
        p = _Paint({key: {**MK[key], "enabled": False}})
        p.ring_paint(key)
        assert not p.out and not p.log and not p.stats


def test_ring_pieces_of_the_map_are_owned_only_with_the_switch():
    lm = _landmark()
    x0, y0 = lm["point"]
    n = np.arange(-200.0, 200.0, 1.0)
    pe, pn = np.full(len(n), x0 - 10.5), y0 + n
    z = np.full(len(n), 80.0)
    c = jl.Course(pe, pn, np.full(len(n), -1.0), np.zeros(len(n)), np.full(len(n), 3.65), z, z)
    c.s_map = 59854 + n
    sp = {j["name"]: j for j in yaml.safe_load((ROOT / "data/junction_layouts.yaml").read_text(encoding="utf-8"))["junctions"]}[NAME]
    ground = lambda e, n_: np.full(np.shape(e), 78.0)  # noqa: E731
    on = jl.Junction(sp, c, ground)
    off = jl.Junction({**sp, "owns_ring_lines": False}, c, ground)
    cx, cy = on.ring["centre"]
    # a map line leaving the course's edge round the ring (the map's roundabout way)
    a = np.radians(np.linspace(180.0, 90.0, 30))
    r = np.hypot(cx - (x0 - 10.5 + 3.65), 0.0)
    line = np.c_[cx + r * np.cos(a), cy + r * np.sin(a)]
    assert on.owns_line(line) and not off.owns_line(line)
