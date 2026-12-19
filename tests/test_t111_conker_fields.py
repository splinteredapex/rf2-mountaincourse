"""T-111 (19 Dec 2026): the Conker Fields and the K tree, 35,650-36,100 m (docs/landmarks/k-tree.md).

The K tree at 35,778 L (SEEN: the white K in the 2022 car film 2,023-2,026 s and the 2023 onboard 726.0-726.5 s, passed
within 5 m in the two), its letter painted on the drawn trunk, the avenue and the great trunks placed tree by tree, the
painted kerbs as raised black-and-white kerbstones (kerbstones.py rows T111), the edge dashes there taken off the tarmac
("[T-111 kerb]" rows). Each part behind its own switch."""
import csv
import math
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import kerbstones as kb  # noqa: E402
import landmarks  # noqa: E402
import markings  # noqa: E402

LM = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
COURSE_TXT = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
SC = yaml.safe_load(COURSE_TXT)["scenery"]
TRACK_TXT = (ROOT / "config/track.yaml").read_text(encoding="utf-8")
PAINT = list(csv.DictReader((ROOT / "data/road_paint_survey.csv").open(encoding="utf-8")))


def _entry(name):
    return next(it for it in LM if it["name"] == name)


def test_k_tree_entry():
    it = _entry("The K tree, Conker Fields")
    assert it["type"] == "tree" and it["switch"] == "k_tree_t111" and it["species"] == "horse_chestnut"
    (st, side, be), = it["stations"]
    assert side == "L" and 35770 <= st <= 35786 and 1.5 <= be <= 3.5     # the two films agree within 5 m
    km = it["k_mark"]
    assert km["letter"] == "K" and km["look"] == "score_white" and 1.2 <= km["height_m"] <= 2.2
    assert it["trunk_pad"]["race_only"] is True                           # the blue wrap is race week (2023 only)


def test_switches_on_and_documented():
    assert SC["k_tree_t111"] is True and SC["conker_trees_t111"] is True
    assert SC["raised_kerbs_t109"]["row_switches"]["T111"] is True
    assert yaml.safe_load(TRACK_TXT)["markings"]["conker_kerb_t111"] is True
    for key in ("k_tree_t111", "conker_trees_t111"):
        i = COURSE_TXT.index(f"  {key}: true")
        assert "false =" in COURSE_TXT[max(0, i - 600):i]
    assert "T111: false = the kerb of lap 0.40.16" in COURSE_TXT
    assert "false = the paint of 0.40.16" in TRACK_TXT
    for it in LM:
        if "T-111" in it["name"]:
            assert it["switch"] == "conker_trees_t111"


def test_avenue_trees_off_the_road_and_in_place():
    for name in ("Conker Fields avenue, left (T-111)", "Conker Fields great trunks at the fence, left (T-111)"):
        it = _entry(name)
        st = [r[0] for r in it["stations"]]
        assert st == sorted(st) and all(r[1] == "L" and r[2] >= 2.0 for r in it["stations"])
        assert all(35680 <= s <= 36020 for s in st)
        assert 15 <= min(it["height_m"]) and max(it["height_m"]) <= 25
        assert it["own_kind"] is True       # tree_kinds' 35,700-35,740 L "none" row would drop three avenue trees
    assert _entry("The K tree, Conker Fields")["own_kind"] is True


def test_kerb_rows_and_row_switch():
    rows = [r for r in kb.load(ROOT / "data/kerb_form_survey.csv") if r["id"].startswith("T111")]
    got = sorted((r["a"], r["b"], r["side"], r["form"]) for r in rows)
    assert got == [(35685.0, 35790.0, "L", kb.RAISED), (35790.0, 35862.0, "L", kb.NONE), (35862.0, 35920.0, "L", kb.RAISED)]
    st = np.arange(35600.0, 36000.0, 1.0)
    allrows = kb.load(ROOT / "data/kerb_form_survey.csv")
    on = kb.Forms(st, allrows, kb.cfg({"raised_kerbs_t109": {"enabled": True, "row_switches": {"T111": True}}}))
    off = kb.Forms(st, allrows, kb.cfg({"raised_kerbs_t109": {"enabled": True, "row_switches": {"T111": False}}}))
    none = kb.Forms(st, allrows, kb.cfg({"raised_kerbs_t109": {"enabled": True}}))
    i = int(np.argmin(np.abs(st - 35740)))
    assert on.form[i, 0] == kb.RAISED and on.paint[i, 0] == kb.BW and off.form[i, 0] == kb.NO
    assert none.form[i, 0] == kb.RAISED                                   # no row_switches: every row read
    assert (off.form == kb.NO).all()                                      # nothing else surveyed in this stretch


def _paint_rows(on):
    class Sc:
        work = ROOT
        root = ROOT
        st = np.arange(35500.0, 36100.0, 1.0)
        s_map = None
        to_new = None

    p = markings.Paint.__new__(markings.Paint)
    p.sc, p.c, p.step, p.stats = Sc(), {"conker_kerb_t111": on, "use_paint_survey": True}, 1.0, {}
    return p.rows()


def test_edge_dashes_cleared_by_switch():
    tagged = [r for r in PAINT if "[T-111 kerb]" in r["notes"]]
    assert len(tagged) == 2 and all(r["value"] == "none" and r["side"] == "L" and r["film"] == "video_2023" for r in tagged)
    assert all(markings.survey_marking(r) == "edge_line_none" for r in tagged)
    on, off = _paint_rows(True), _paint_rows(False)
    assert sum("[T-111 kerb]" in (r.get("notes") or "") for _, r, _ in on) == 2
    assert sum("[T-111 kerb]" in (r.get("notes") or "") for _, r, _ in off) == 0
    # the T-111 rows come after the 2023 rows they correct (a later row wins where they overlap)
    order = [r for _, r, _ in on if r.get("side") == "L" and r.get("kind") == "edge"]
    k_new = max(i for i, r in enumerate(order) if "[T-111 kerb]" in (r.get("notes") or ""))
    k_old = max(i for i, r in enumerate(order) if r["station_from_m"] in ("35660", "35861") and r["film"] == "video_2023")
    assert k_new > k_old


class _Lay:
    """A stand-in for scenery.Layer: parts keyed (object, material), faces of world points (P = identity)."""

    def __init__(self):
        from scenery import Mesh
        self.Mesh, self.parts = Mesh, {}

    def look(self, kind, look, e, n, pts, normal=None, corners=True):
        self.parts.setdefault((f"{kind}_001", "bld_wall"), self.Mesh()).face(pts, normal)


def _trunk(lay, x, y, z, r, tilt=0.0, sides=10):
    """A bark prism round (x, y) from z - 0.3 to z + 4, leaning tilt metres east per metre up."""
    m = lay.parts.setdefault(("Trees_001", "tree_bark_rough"), lay.Mesh())
    ang = np.linspace(0, 2 * np.pi, sides + 1)[:-1]
    for z0, z1 in ((z - 0.3, z + 0.8), (z + 0.8, z + 4.0)):
        for a0, a1 in zip(ang, np.roll(ang, -1)):
            pts = [np.array([x + tilt * zz + r * math.cos(a), y + r * math.sin(a), zz]) for a, zz in
                   ((a0, z0), (a1, z0), (a1, z1), (a0, z1))]
            m.face(pts, np.array([math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0.0]))


def test_k_mark_wraps_the_drawn_trunk_and_faces_the_riders():
    P = lambda e, n, z: np.array([e, n, z])  # noqa: E731
    lay = _Lay()
    x, y, z, r = 100.0, 50.0, 10.0, 0.55
    _trunk(lay, x, y, z, r, tilt=0.05)
    tr = landmarks._trunk_rings(lay, {}, x, y, z, P)
    c, rr = tr(z + 1.7)
    assert abs(c[0] - (x + 0.05 * (z + 1.7))) < 0.03 and abs(c[1] - y) < 0.03 and abs(rr - r) < 0.03
    d = np.array([math.cos(math.radians(200)), math.sin(math.radians(200))])
    km = {"size_m": 0.45, "stroke_m": 0.075, "height_m": 1.7, "look": "score_white"}
    tris = landmarks._k_mark(lay, P, tr, z, d, km, x, y)
    m = lay.parts[("Trees_001", "bld_wall")]
    V = np.asarray(m.v)
    assert tris == 18 and len(m.f) == 9
    assert z + 1.7 - 0.27 <= V[:, 2].min() and V[:, 2].max() <= z + 1.7 + 0.27
    cx = x + 0.05 * V[:, 2]
    rad = np.hypot(V[:, 0] - cx, V[:, 1] - y)
    assert np.all(np.abs(rad - (r + 0.015)) < 0.02)                       # on the bark, just proud of it
    mean_dir = np.array([np.mean(V[:, 0] - cx), np.mean(V[:, 1] - y)])
    mean_dir /= np.linalg.norm(mean_dir)
    assert float(mean_dir @ d) > math.cos(math.radians(15))               # on the face the riders see


def test_no_letter_without_bark():
    lay = _Lay()
    assert landmarks._trunk_rings(lay, {}, 0.0, 0.0, 0.0, lambda e, n, z: np.array([e, n, z])) is None
