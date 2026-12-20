"""T-109 step 2 (19 Dec 2026): the black-and-white kerbs built as raised painted kerbs where the films show them.

pipeline/kerbstones.py reads data/kerb_form_survey.csv; scenery.kerb_raise raises a lone kerbstone's corridor column and
stands a surveyed pavement kerb at the row's height; markings.py drops the flat band on raised, none and dropped rows.
Switch: config/course.yaml scenery.raised_kerbs_t109 (false = the flat paint of 0.40.7).
"""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import kerbstones as kb  # noqa: E402
from scenery import Scenery  # noqa: E402


def _cfg():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text())["scenery"]


def test_switch_on_with_comment():
    c = kb.cfg(_cfg())
    assert c["enabled"] is True
    text = (ROOT / "config/course.yaml").read_text()
    i = text.index("raised_kerbs_t109:")
    block = text[text.rindex("# T-109 step 2", 0, i):i]
    assert "enabled: false" in block and "0.40.7" in block
    flat = " ".join(block.replace("#", " ").split())
    assert "Make the raised kerbs solid at real height" in flat


def test_missing_key_is_off():
    assert kb.cfg({})["enabled"] is False
    assert kb.cfg({"raised_kerbs_t109": False})["enabled"] is False


def test_parse_block():
    assert kb.parse_block("1.5") == (1.5, 1.5)
    assert kb.parse_block("~1.0 each") == (1.0, 1.0)
    assert kb.parse_block("white ~1.0, black ~2.0") == (1.0, 2.0)
    assert kb.parse_block("black ~2, white ~1") == (1.0, 2.0)
    assert kb.parse_block("white ~1.0, gaps ~2") == (1.0, 2.0)
    assert kb.parse_block("") == (1.0, 1.0)
    assert kb.parse_block("15 (continuous)") == (1.0, 1.0)


def test_paint_codes():
    assert kb.paint_code("black/white") == kb.BW
    assert kb.paint_code("plain") == kb.PLAIN
    assert kb.paint_code("white") == kb.WHITE
    assert kb.paint_code("faded") == kb.BW
    assert kb.paint_code("red/white") == kb.RW


def test_forms_precedence_and_heights():
    st = np.arange(0.0, 100.0)
    rows = [{"a": 0, "b": 100, "side": "L", "form": kb.RAISED, "height": "0.25", "block": "2", "colours": "black/white",
             "painted": "", "id": "x"},
            {"a": 40, "b": 50, "side": "L", "form": kb.DROPPED, "height": "", "block": "", "colours": "", "painted": "", "id": "y"},
            {"a": 60, "b": 70, "side": "L", "form": kb.NONE, "height": "", "block": "", "colours": "", "painted": "", "id": "z"},
            {"a": 10, "b": 20, "side": "R", "form": kb.RAISED, "height": "0.05", "block": "", "colours": "", "painted": "", "id": "w"}]
    f = kb.Forms(st, rows, kb.cfg({"raised_kerbs_t109": {"enabled": True}}))
    assert f.form[45, 0] == kb.DROPPED and f.form[65, 0] == kb.NONE and f.form[30, 0] == kb.RAISED
    assert f.height[30, 0] == 0.17          # clamped to height_max_m
    assert f.height[15, 1] == 0.06          # clamped to height_min_m
    assert f.white[30, 0] == 2.0 and f.form[30, 1] == kb.NO


def test_survey_totals():
    """The survey as the build reads it: about 13.5 km raised, 0.6 km none, 0.25 km dropped, 0.2 km flush."""
    rows = [r for r in kb.load(ROOT / "data/kerb_form_survey.csv") if not r["id"].startswith(("T111", "T143"))]   # T-111's and T-143's own rows
    m = {}
    for r in rows:
        m[r["form"]] = m.get(r["form"], 0) + r["b"] - r["a"]
    assert 13300 <= m[kb.RAISED] <= 13600
    assert 600 <= m[kb.NONE] <= 650
    assert 230 <= m[kb.DROPPED] <= 260
    assert 190 <= m[kb.FLUSH] <= 220
    # the give-way lines T-101 read as kerb dashes are `none` (no kerb paint)
    for a in (1270, 1668, 1765):
        assert any(r["a"] == a and r["side"] == "L" and r["form"] == kb.NONE for r in rows)


def test_segments_cut_blocks_between_rows():
    st = np.arange(0.0, 10.0)
    pos, white = kb._segments(st, np.arange(10), 1.5, 1.5)
    assert 1.5 in pos and 4.5 in pos           # 1.5 m blocks cut half way between rows
    assert white[0] and not white[2]           # 0-1 and 1-1.5 white, 1.5-2 black
    pos1, _ = kb._segments(st, np.arange(10), 1.0, 1.0)
    assert len(pos1) == 10                     # whole-metre blocks add no cuts


def _bare_scenery(n=10, enabled=True, lone_rows=(), pav_rows=()):
    sc = Scenery.__new__(Scenery)
    sc.c = {"kerb_m": 0.05, "kerb_height_m": 0.12}
    sc.pav = np.zeros((n, 2), bool)
    sc.pav[list(pav_rows), 0] = True
    sc.pav_w = np.full((n, 2), 2.0)
    if enabled:
        f = kb.Forms(np.arange(float(n)), [], kb.cfg({"raised_kerbs_t109": {"enabled": True}}))
        f.form[list(lone_rows) + list(pav_rows), 0] = kb.RAISED
        f.height[:, 0] = 0.15
        sc.kerb_forms = f
        sc.kerbstone = np.zeros((n, 2), bool)
        sc.kerbstone[list(lone_rows), 0] = True
        sc.kerb_drop = np.zeros((n, 2), bool)
        sc.kerbstone_cfg = kb.cfg({"raised_kerbs_t109": {"enabled": True}})
    sc.stats = {}
    return sc


def _grid(n=10):
    side = np.array([0.05, 0.5, 2, 5])
    unit = np.linspace(-1, 1, 5)
    h2 = np.full((n, 1), 3.0)
    off2 = np.concatenate([-(h2 + side[::-1]), unit * h2, h2 + side], axis=1)
    return off2, h2, side


def test_kerb_raise_off_is_the_rule():
    off2, h2, side = _grid()
    sc = _bare_scenery(enabled=False, pav_rows=(2, 3))
    r = sc.kerb_raise(off2, h2, side)
    assert np.allclose(r[2, -4:-1], 0.12) and r[2, -1] == 0 and not r[5].any()


def test_kerb_raise_lone_and_real_height():
    off2, h2, side = _grid()
    sc = _bare_scenery(lone_rows=(5, 6), pav_rows=(2, 3))
    r = sc.kerb_raise(off2, h2, side)
    ncols = off2.shape[1]
    assert np.isclose(r[5, ncols - 4], 0.15)                # the lone stone: the first verge column, at the row's height
    assert r[5, ncols - 3] == 0                              # the verge behind falls back
    assert np.allclose(r[2, ncols - 4:ncols - 1], 0.15)      # the pavement kerb at the surveyed height
    assert not r[:, :ncols // 2].any()                       # the right side untouched
    road = np.abs(off2) <= h2 + 1e-9
    assert not r[road].any()                                 # never inside the road


def test_squeezed_pavement_kerb_stands_on_first_column():
    """Signpost 58,885 R: a tight bend squeezes the first verge column to 0.015 m, inside kerb_m; the surveyed pavement
    kerb's top stands on it (before, the kerb was a ramp out to the next column)."""
    off2, h2, side = _grid()
    ncols = off2.shape[1]
    off2[:, ncols - 4] = 3.015
    sc = _bare_scenery(pav_rows=(2, 3))
    r = sc.kerb_raise(off2, h2, side)
    assert np.isclose(r[2, ncols - 4], 0.15)
    sc_off = _bare_scenery(enabled=False, pav_rows=(2, 3))
    assert sc_off.kerb_raise(off2, h2, side)[2, ncols - 4] == 0     # the rule of 0.40.7
