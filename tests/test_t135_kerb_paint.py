"""T-135 (20 Dec 2026; docs/kerb-form.md "T-135"): where the paint survey reads a broken white edge line beside a raised
kerb the build stands, the kerb is painted black and white and no dashes are drawn (switch
scenery.kerb_edge_paint_t135 in config/course.yaml). Run on T-101's straight stub road (200 m, a public side road leaving
on the left at 100 m): a pavement along the whole left side except the mouth, none on the right, broken edge lines on
both sides."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tests"))
import kerbstones  # noqa: E402
import markings  # noqa: E402
import scenery  # noqa: E402
from test_t101_yellow_lines import HALF, N, _Lay, _Sc, _Surface, _survey  # noqa: E402

ROWS = [("0", "199", "edge", "L", "broken", "white", "high", "", "video_2023"),
        ("0", "199", "edge", "R", "broken", "white", "high", "", "video_2023"),
        ("0", "199", "yellow", "L", "none", "", "high", "", "video_2023"),
        ("0", "199", "yellow", "R", "none", "", "high", "", "video_2023"),
        ("0", "199", "centre", "C", "lane_dashes", "white", "high", "", "video_2023")]
FORM_COLS = ["station_from_m", "station_to_m", "side", "form", "height_m", "block_m", "colours", "painted", "notes"]
# a drive (dropped kerb) at 20-30 m and a plain raised kerb at 150-170 m on the left
FORM_ROWS = [("20", "30", "L", "dropped", "", "", "", "", "KX1: drive"),
             ("150", "170", "L", "raised_kerb", "0.12", "", "plain", "", "KX2: plain kerb")]


class _ScK(_Sc):
    def __init__(self, root, t135):
        super().__init__(root)
        self.pav = np.zeros((N, 2), bool)
        self.pav[:, 0] = True
        self.pav[self.junc] = False                       # the kerb drops across the mouth
        with (root / "data/kerb_form_survey.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(FORM_COLS)
            w.writerows(FORM_ROWS)
        kc = kerbstones.cfg({"raised_kerbs_t109": {"enabled": True}})
        self.kerb_forms = kerbstones.Forms(self.st, kerbstones.load(root / "data/kerb_form_survey.csv"), kc)
        self.kerbstone = kerbstones.lone_mask(self.kerb_forms, self.pav, self.junc, self.pit_rows, self.pit_side)
        self.kerbstone_cfg = kc
        self.markings_cfg = {"collide": False}
        self.c = {**self.c, "kerb_edge_paint_t135": t135}
        self.stats = {}


def _build(tmp_path, t135):
    _survey(tmp_path, ROWS)
    sc = _ScK(tmp_path, t135)
    lay = _Lay()
    P = lambda e, n, z: (e, n, z)  # noqa: E731
    scenery.Scenery._kerb_edge_t135(sc, lay, _Surface(), P)
    p = markings.Paint(sc, lay, _Surface(), P, sc.markings_cfg)
    stats = p.build()
    p.write_kerb_edge(tmp_path / "kerb_edge_paint.csv")
    rows = list(csv.DictReader((tmp_path / "kerb_edge_paint.csv").open(encoding="utf-8")))
    return sc, lay.faces, stats, rows


def _dash_rows(faces, left=True):
    """Stations (whole metres) with white edge-line paint 0.15-0.25 m inside the edge, on one side."""
    sgn = 1 if left else -1
    out = set()
    for m, f in faces:
        if m == "line_white" and all(HALF - 0.26 <= sgn * p[1] <= HALF - 0.14 for p in f):
            out.add(int(np.floor(min(p[0] for p in f) + 1e-6)))
    return out


def test_off_restores_the_paint(tmp_path):
    """Switch off: face for face the paint of a build without T-135 (lap 0.40.22)."""
    sc, off, _, rows = _build(tmp_path, {"enabled": False})
    assert sc.kerb_t135 is None
    _survey(tmp_path, ROWS)
    lay = _Lay()
    plain = _ScK(tmp_path, {"enabled": False})
    markings.Paint(plain, lay, _Surface(), lambda e, n, z: (e, n, z), {"collide": False}).build()
    assert off == lay.faces and len(off) > 100
    # the report is written either way, and names the candidates
    assert any(r["basis"] == "T-135 candidate (switch off)" and r["drawn"] == "broken line" for r in rows)


def test_on_paints_the_kerb_and_drops_the_dashes(tmp_path):
    _, off, s_off, _ = _build(tmp_path, {"enabled": False})
    sc, on, s_on, rows = _build(tmp_path, {"enabled": True})
    d_off, d_on = _dash_rows(off), _dash_rows(on)
    assert len(d_off) > 90                                                    # 1 m dashes, 1 m gaps
    # left: the dashes stay only across the mouth (94-106), the drive (dropped kerb, 20-30) and the plain kerb (150-170)
    assert d_on and all(94 <= k <= 106 or 19 <= k <= 31 or 149 <= k <= 171 for k in d_on)
    assert {k for k in d_off if 96 <= k <= 104} <= d_on                       # mouth dashes kept (diagram 1010)
    assert {k for k in d_off if 21 <= k <= 29} <= d_on
    # right: no kerb built, the broken line is untouched
    assert _dash_rows(on, left=False) == _dash_rows(off, left=False)
    assert s_on["edge_broken_km"] < s_off["edge_broken_km"]
    assert s_on["t135_dashes_removed_m_L"] > 100 and s_on["t135_dashes_removed_m_R"] == 0
    # the rows changed: left only, never in the mouth, on the drive or on the plain kerb
    m = sc.kerb_t135
    assert m[:, 0].sum() > 100 and not m[:, 1].any()
    assert not m[94:107, 0].any() and not m[20:30, 0].any() and not m[150:170, 0].any()
    # no flat band on the tarmac (no black paint from markings.py)
    assert not any(mat in ("line_black",) for mat, _ in on)
    assert any(r["drawn"] == "kerb painted (T-135), no line" and r["stands"] == "pavement kerb" for r in rows)
    assert any(r["basis"].startswith("mouth") and r["drawn"] == "broken line" for r in rows)


def test_kept_runs_are_respected(tmp_path):
    _, off, _, _ = _build(tmp_path, {"enabled": False})
    sc, on, _, rows = _build(tmp_path, {"enabled": True, "keep_dashes_m": [[40, 60, "L", "SEEN test"]]})
    kept = {k for k in _dash_rows(off) if 38 <= k <= 62}
    assert kept and kept <= _dash_rows(on)
    assert not sc.kerb_t135[37:64, 0].any()
    assert any(r["basis"].startswith("T-135 keep_dashes_m") for r in rows)


def test_the_kerb_is_skinned(tmp_path):
    """pipeline/kerbstones.py paints the changed pavement kerb (its skin), in black and white blocks."""
    sc, _, _, _ = _build(tmp_path, {"enabled": True})

    class _LayK(_Lay):
        def look(self, kind, name, e, n, pts, nrm, corners=False):
            self.faces.append(("look:" + name, pts))
    surf = _Surface()
    sc.pe, sc.pn = sc.st.copy(), np.zeros(N)
    on_lay = _LayK()
    st_on = kerbstones.draw(sc, on_lay, surf, lambda e, n, z: (e, n, z), sc.kerbstone_cfg)
    assert st_on["t135_new_skin_m"] > 100 and st_on["pavement_painted_m"] > 100
    assert any(m == "line_white" for m, _ in on_lay.faces) and any(m.startswith("look:") for m, _ in on_lay.faces)
    sc.kerb_t135 = None
    off_lay = _LayK()
    st_off = kerbstones.draw(sc, off_lay, surf, lambda e, n, z: (e, n, z), sc.kerbstone_cfg)
    assert st_off["pavement_painted_m"] == 0 and not off_lay.faces


def test_switch_is_on_and_documented():
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    sc_ = yaml.safe_load(text)["scenery"]
    keys = list(sc_)
    assert keys.index("kerb_edge_paint_t135") > keys.index("banks_r2")
    k = sc_["kerb_edge_paint_t135"]
    assert k["enabled"] is True
    assert all(r[2] in "LR" and "SEEN" in r[3] for r in k.get("keep_dashes_m") or [])
    assert "enabled: false = the paint of lap 0.40.22" in text


def test_plain_kerb_runs_get_neither(tmp_path):
    """plain_kerb_m: a frame shows a plain kerb and no line: no dashes and no skin there."""
    _, off, _, _ = _build(tmp_path, {"enabled": False})
    sc, on, _, rows = _build(tmp_path, {"enabled": True, "plain_kerb_m": [[40, 60, "L", "SEEN test"]]})
    assert not any(40 <= k <= 60 for k in _dash_rows(on))
    assert sc.kerb_t135_plain[45:56, 0].all()
    assert any(r["drawn"] == "plain kerb (T-135), no line" for r in rows)

    class _LayK(_Lay):
        def look(self, kind, name, e, n, pts, nrm, corners=False):
            self.faces.append(("look:" + name, pts))
    lay = _LayK()
    kerbstones.draw(sc, lay, _Surface(), lambda e, n, z: (e, n, z), sc.kerbstone_cfg)
    assert lay.faces and not any(41 <= p[0] <= 59 for _, f in lay.faces for p in f)


def test_blocks_inherited_from_the_nearest_surveyed_kerb(tmp_path):
    """New rows take the blocks of the nearest painted raised kerb-form row within inherit_m."""
    global FORM_ROWS
    keep = FORM_ROWS
    FORM_ROWS = keep + [("180", "199", "L", "raised_kerb", "0.12", "white ~1.0, black ~2.0", "black/white", "", "KX3")]
    try:
        sc, _, _, _ = _build(tmp_path, {"enabled": True, "inherit_m": 30})
    finally:
        FORM_ROWS = keep
    fm = sc.kerb_forms
    assert fm.white[175, 0] == 1.0 and fm.dark[175, 0] == 2.0          # within 30 m of KX3
    assert fm.white[60, 0] == 1.0 and fm.dark[60, 0] == 1.0             # out of reach: the 1 m default
