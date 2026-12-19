"""T-047: Milntown, the estate's corner at the Glen Auldyn Road mouth (2022 car film 2080.8-2081.6 s, 2023 onboard
747.9-748.1 s, Harrison 2025 611.4 s): the large white estate board behind the wall at the far corner and the blue
"no through road" sign. On behind scenery.milntown_entrance; false gives 0.40.4. The house is not seen from the road
in any film, so nothing builds it."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def _landmarks():
    return yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]


def _milntown():
    return [l for l in _landmarks() if l["name"].startswith("Milntown")]


def test_switch_is_on_and_says_what_false_restores():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert c["milntown_entrance"] is True
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    note = text[text.index("# milntown_entrance (T-047"):text.index("  milntown_entrance: true")]
    assert "false = 0.40.4" in note


def test_entries_are_behind_the_switch_and_go_with_it():
    from landmarks import switched_on
    lm = _milntown()
    assert len(lm) == 2
    for it in lm:
        assert it["switch"] == "milntown_entrance" and it["type"] == "board"
        assert switched_on(SimpleNamespace(c={"milntown_entrance": True}), it)
        assert not switched_on(SimpleNamespace(c={"milntown_entrance": False}), it)
    assert not any("house" in l["name"].lower() for l in lm)          # not seen from the road: not built


def test_tied_to_the_mapped_mouth_on_the_right_with_sources():
    board = next(l for l in _milntown() if "estate board" in l["name"])
    sign = next(l for l in _milntown() if "no through road" in l["name"])
    for it in (board, sign):
        assert it["side"] == "R"
        assert 36895 <= it["station_ref"] <= 36910                    # the far corner of the 36,890 R mouth
        assert "2080.8" in it["measured"] and "747.9" in it["measured"]
        assert it.get("estimated")
    assert sign["station_ref"] < board["station_ref"]                 # the sign at the corner, the board just past it
    assert board["beyond_edge_m"] > 3.0                               # behind the estate wall, not on the verge
    assert board["rows"][0] == "MILNTOWN" and board["inks"][0] == "sign_green"
    assert "wording" in board["estimated"]                            # no film reads the words


def _board_parts(monkeypatch, it):
    import landmark_models as M
    rects, inks = [], []
    monkeypatch.setattr(M, "rect", lambda lay, look, c, a, b, z0, z1, out, P, off, *k, **kw: rects.append((look, off)))
    monkeypatch.setattr(M, "letters", lambda lay, c, mid, t, out, z0, h, text, ink, P, **kw: inks.append((text, ink, kw.get("off"))))
    monkeypatch.setattr(M, "_abox", lambda *a, **k: None)
    n = 3
    sc = SimpleNamespace(half=np.full(n, 3.65), pe=np.zeros(n), pn=np.arange(n, dtype=float), le=np.ones(n),
                         ln=np.zeros(n), te=np.zeros(n), tn=np.ones(n))
    lm = SimpleNamespace(sc=sc, rows=[], _anchor=lambda it: (1, None), _row=lambda it, p, kind, src: {"name": it["name"]})
    M.name_board(lm, dict(it), None, lambda x, y: np.array([0.0]), None)
    return rects, inks


def test_board_draws_each_row_in_its_own_ink(monkeypatch):
    board = next(l for l in _milntown() if "estate board" in l["name"])
    rects, inks = _board_parts(monkeypatch, board)
    assert [i[1] for i in inks] == ["sign_green", "trim_black"]
    assert rects[0] == ("frame_white", 0.0)
    # without `inks` every row keeps the one `ink`, as before
    _, inks = _board_parts(monkeypatch, {"name": "x", "rows": ["A", "B"], "ink": "frame_white"})
    assert [i[1] for i in inks] == ["frame_white", "frame_white"] and inks[0][2] == 0.03


def test_single_post_face_stands_proud_of_its_frame(monkeypatch):
    sign = next(l for l in _milntown() if "no through road" in l["name"])
    rects, inks = _board_parts(monkeypatch, sign)
    assert rects[0] == ("sign_blue", 0.06)                            # in front of the 0.1 m frame box
    assert inks[0][1] == "frame_white" and inks[0][2] > 0.06
