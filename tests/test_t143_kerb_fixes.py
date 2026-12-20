"""T-143 (20 Dec 2026; docs/kerb-form.md "T-143"): the corrections the second reading of T-135 (T-142) settles in the
2023 frames, behind scenery.kerb_fixes_t143: plain_m, line_m, painted_m and solid_m runs, and appended kerb-form rows
(id prefix T143) that supersede the earlier rows. Run on T-135's stub road (tests/test_t135_kerb_paint.py): 200 m, a
public side road on the left at 100 m, a pavement along the left, broken edge lines on both sides."""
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
import test_t135_kerb_paint as t135  # noqa: E402
from test_t101_yellow_lines import HALF, N, _Lay, _Surface, _survey  # noqa: E402

P = lambda e, n, z: (e, n, z)  # noqa: E731


class _LayK(_Lay):
    def look(self, kind, name, e, n, pts, nrm, corners=False):
        self.faces.append(("look:" + name, pts))


def _build(tmp_path, t143, form_rows=None, t135_cfg=None):
    tmp_path.mkdir(parents=True, exist_ok=True)
    keep = t135.FORM_ROWS
    if form_rows is not None:
        t135.FORM_ROWS = form_rows
    try:
        _survey(tmp_path, t135.ROWS)
        sc = t135._ScK(tmp_path, t135_cfg or {"enabled": True})
    finally:
        t135.FORM_ROWS = keep
    if t143 is not None:
        sc.c = {**sc.c, "kerb_fixes_t143": t143}
    # the kerb-form rows as scenery._raised_kerb_rows reads them (the T143 rows supersede while the switch is on)
    kf = t143 if isinstance(t143, dict) else {}
    kc = {**sc.kerbstone_cfg, "supersede_prefix": "T143", "supersede_on": bool(kf.get("enabled", False))}
    sc.kerb_forms = kerbstones.Forms(sc.st, kerbstones.load(tmp_path / "data/kerb_form_survey.csv"), kc)
    sc.kerbstone = kerbstones.lone_mask(sc.kerb_forms, sc.pav, sc.junc, sc.pit_rows, sc.pit_side)
    lay = _Lay()
    scenery.Scenery._kerb_edge_t135(sc, lay, _Surface(), P)
    p = markings.Paint(sc, lay, _Surface(), P, sc.markings_cfg)
    stats = p.build()
    p.write_kerb_edge(tmp_path / "kerb_edge_paint.csv")
    rows = list(csv.DictReader((tmp_path / "kerb_edge_paint.csv").open(encoding="utf-8")))
    return sc, lay.faces, stats, rows


def _white_rows(faces, d0, d1, left=True):
    """Stations (whole metres) with white paint lying d0..d1 m inside the road edge on one side."""
    sgn = 1 if left else -1
    out = set()
    for m, f in faces:
        if m == "line_white" and all(HALF - d1 - 0.01 <= sgn * p[1] <= HALF - d0 + 0.01 for p in f):
            out.add(int(np.floor(min(p[0] for p in f) + 1e-6)))
    return out


def _skin(sc):
    sc.pe, sc.pn = sc.st.copy(), np.zeros(N)
    lay = _LayK()
    kerbstones.draw(sc, lay, _Surface(), P, sc.kerbstone_cfg)
    return lay.faces


def test_off_is_the_paint_without_t143(tmp_path):
    """Switch off (or missing): face for face the paint of lap 0.40.24, the report too, and the T143 rows left out."""
    rows_ = t135.FORM_ROWS + [("40", "60", "L", "none", "", "", "", "", "T143-01: test")]
    sc0, base, s0, r0 = _build(tmp_path / "a", None, rows_)
    sc1, off, s1, r1 = _build(tmp_path / "b", {"enabled": False, "plain_m": [[40, 60, "L", "SEEN x"]]}, rows_)
    assert sc1.kerb_t143 is None and sc0.kerb_t143 is None
    assert off == base and len(off) > 100 and s0 == s1 and r0 == r1
    assert not (sc1.kerb_forms.form[45:55, 0] == kerbstones.NONE).any()      # the T143 row is not read


def test_plain_runs_unpaint_a_kerb_form_row(tmp_path):
    """plain_m over a T-109 raised painted row (Kirk Michael K040): no dashes, no band, no skin; T-135's own
    plain_kerb_m would leave such a row painted."""
    rows_ = t135.FORM_ROWS + [("40", "70", "L", "raised_kerb", "0.12", "1.0", "black/white", "", "KX4: painted")]
    sc, on, _, rows = _build(tmp_path, {"enabled": True, "plain_m": [[40, 60, "L", "SEEN test"]]}, rows_)
    assert not any(40 <= k <= 59 for k in _white_rows(on, 0.14, 0.26))
    assert (sc.kerb_forms.paint[41:59, 0] == kerbstones.PLAIN).all()
    assert not sc.kerb_t135[41:59, 0].any() and sc.kerb_t143["plain"][41:59, 0].all()
    sk = _skin(sc)
    assert sk and not any(41 <= p[0] <= 59 for _, f in sk for p in f)       # the kerb plain there
    assert any(60 <= p[0] <= 69 for _, f in sk for p in f)                   # painted after the run
    assert any(r["drawn"] == "plain kerb (T-143), no line" and r["basis"].startswith("T-143 plain_m") for r in rows)


def test_line_runs_draw_the_dashes_at_their_inset_and_unpaint_the_kerb(tmp_path):
    sc, on, s, rows = _build(tmp_path, {"enabled": True, "line_m": [[40, 80, "L", "SEEN test", 0.6]]})
    at_inset = _white_rows(on, 0.59, 0.71)
    assert len({k for k in at_inset if 40 <= k < 80}) >= 15                   # 1 m dashes, 1 m gaps
    assert not any(42 <= k <= 78 for k in _white_rows(on, 0.14, 0.26))       # not at the default inset
    assert not sc.kerb_t135[40:80, 0].any() and (sc.kerb_forms.paint[40:80, 0] == kerbstones.PLAIN).all()
    assert s["t143_line_m_L"] >= 39
    assert not any(41 <= p[0] <= 79 for _, f in _skin(sc) for p in f)
    assert any(r["basis"].startswith("T-143 line_m") and r["drawn"] == "broken line" for r in rows)


def test_solid_runs_draw_a_solid_line_and_keep_the_paint(tmp_path):
    sc, on, s, rows = _build(tmp_path, {"enabled": True, "solid_m": [[120, 145, "L", "SEEN test", 0.4]]})
    assert set(range(121, 144)) <= _white_rows(on, 0.39, 0.51)              # every metre: a band, not dashes
    assert sc.kerb_t135[121:144, 0].all()                                     # the kerb stays painted
    assert any(121 <= p[0] <= 144 for _, f in _skin(sc) for p in f)
    assert s["t143_solid_m_L"] >= 24
    assert any(r["drawn"].endswith("+ solid line (T-143)") for r in rows)


def test_painted_runs_beat_a_kept_line(tmp_path):
    """painted_m: a frame shows the kerb painted where T-135's keep_dashes_m kept the dashes (the Mitre)."""
    t135_cfg = {"enabled": True, "keep_dashes_m": [[40, 60, "L", "SEEN line"]]}
    sc0, kept, _, _ = _build(tmp_path / "a", {"enabled": True}, t135_cfg=t135_cfg)
    assert {k for k in _white_rows(kept, 0.14, 0.26) if 42 <= k <= 58}
    sc, on, _, rows = _build(tmp_path / "b", {"enabled": True, "painted_m": [[40, 60, "L", "SEEN paint"]]}, t135_cfg=t135_cfg)
    assert not any(40 <= k <= 59 for k in _white_rows(on, 0.14, 0.26))
    assert sc.kerb_t135[40:60, 0].all()
    assert any(r["basis"].startswith("T-143 painted_m") for r in rows)


def test_t143_kerb_form_rows_supersede_only_while_on(tmp_path):
    """An appended T143 raised row over an earlier `none` row (Crosby K017, the Mitre K041) wins whatever the form order;
    off, it is not read."""
    rows_ = [("20", "30", "L", "none", "", "", "", "", "KX5: none"),
             ("0", "199", "R", "raised_kerb", "0.12", "1.0", "black/white", "", "KX6: raised"),
             ("20", "30", "L", "raised_kerb", "0.08", "white ~1.0, gaps ~4.5", "white", "", "T143-01: raised"),
             ("50", "60", "R", "none", "", "", "", "", "T143-02: none")]
    path = tmp_path / "f.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(t135.FORM_COLS)
        w.writerows(rows_)
    st = np.arange(N, dtype=float)
    base = kerbstones.cfg({"raised_kerbs_t109": {"enabled": True}})
    on = kerbstones.Forms(st, kerbstones.load(path), {**base, "supersede_prefix": "T143", "supersede_on": True})
    off = kerbstones.Forms(st, kerbstones.load(path), {**base, "supersede_prefix": "T143", "supersede_on": False})
    assert (on.form[20:30, 0] == kerbstones.RAISED).all() and (on.paint[20:30, 0] == kerbstones.WHITE).all()
    assert on.white[25, 0] == 1.0 and on.dark[25, 0] == 4.5 and on.height[25, 0] == 0.08
    assert (on.form[50:60, 1] == kerbstones.NONE).all()
    assert (off.form[20:30, 0] == kerbstones.NONE).all() and (off.form[50:60, 1] == kerbstones.RAISED).all()


def test_switch_data_and_docs():
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    sc_ = yaml.safe_load(text)["scenery"]
    keys = list(sc_)
    assert keys.index("kerb_fixes_t143") > keys.index("banks_r2")
    assert keys.index("kerb_fixes_t143") > keys.index("kerb_edge_paint_t135")
    k = sc_["kerb_fixes_t143"]
    assert k["enabled"] is True and k["kerb_form_prefix"] == "T143"
    for key in ("plain_m", "line_m", "painted_m", "solid_m"):
        for r in k[key]:
            assert float(r[0]) < float(r[1]) and r[2] in "LR" and "SEEN" in r[3]
            assert len(r) == 4 or 0.0 < float(r[4]) <= 1.5
    assert "enabled: false = the kerb paint and edge lines of lap 0.40.24" in text
    # May Hill 38,462-38,530 L and 10,745-10,755 R stay painted (owner, 20 Dec); K025 comes from its kerb-form row, not these lists
    for key in ("plain_m", "line_m", "painted_m"):
        for r in k[key]:
            side, a, b = r[2], float(r[0]), float(r[1])
            assert not (side == "L" and a < 38530 and b > 38462)
            assert not (side == "R" and a < 10755 and b > 10745)
            assert not (side == "R" and a < 10063 and b > 9884)
    # the T143 kerb-form rows are appended after every earlier row (rows are pinned by line number)
    rows = list(csv.DictReader((ROOT / "data/kerb_form_survey.csv").open(encoding="utf-8")))
    ids = [(r["notes"] or "").split(":")[0] for r in rows]
    first = next(i for i, x in enumerate(ids) if x.startswith("T143"))
    assert first > 0 and all(x.startswith("T143") for x in ids[first:])
    assert all("SEEN" in r["notes"] and "ESTIMATED" in r["notes"] for r in rows[first:])
    # Greeba K025: the owner's word (20 Dec 2026), a raised kerb painted black and white
    k025 = [r for r in rows[first:] if r["source"] == "owner 20 Dec 2026"]
    assert len(k025) == 1 and k025[0]["form"] == "raised_kerb" and k025[0]["colours"] == "black/white"
    assert (k025[0]["station_from_m"], k025[0]["station_to_m"], k025[0]["side"]) == ("9884", "10063", "R")


def test_painted_runs_beat_t135_plain(tmp_path):
    """painted_m over T-135's plain_kerb_m (Handley's 19,655-19,678 R): the kerb painted again."""
    t135_cfg = {"enabled": True, "plain_kerb_m": [[40, 80, "L", "SEEN plain"]]}
    sc, _, _, rows = _build(tmp_path, {"enabled": True, "painted_m": [[60, 80, "L", "SEEN paint"]]}, t135_cfg=t135_cfg)
    assert sc.kerb_t135_plain[45:58, 0].all() and not sc.kerb_t135_plain[61:79, 0].any()
    assert (sc.kerb_forms.paint[61:79, 0] == kerbstones.BW).all()
    sk = _skin(sc)
    assert any(61 <= p[0] <= 79 for _, f in sk for p in f) and not any(42 <= p[0] <= 57 for _, f in sk for p in f)
