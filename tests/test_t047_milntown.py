"""T-047: Milntown, the estate's corner at the Glen Auldyn Road mouth (2022 car film 2080.8-2081.6 s, 2023 onboard
747.9-748.1 s, Harrison 2025 611.4 s): the large white estate board behind the wall at the far corner and the blue
"no through road" sign. On behind scenery.milntown_entrance; false gives 0.40.4. The house is not seen from the road
in any film, so nothing builds it.
T-047 reopened (Chris, 19 Dec: the entrance is the estate's own access road at his pin, lap 37,179 R): the gate, its
bellmouth walls, boards, banner and parish sign there, behind scenery.milntown_gate (false = the build before it)."""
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


def _corner():
    return [l for l in _milntown() if "Glen Auldyn" in l["name"]]


def _gate():
    return [l for l in _milntown() if "Glen Auldyn" not in l["name"]]


def _on(it, **c):
    from landmarks import switched_on
    return switched_on(SimpleNamespace(c=c), it)


def test_entries_are_behind_the_switch_and_go_with_it():
    corner = _corner()
    assert len(corner) == 3
    for it in corner:
        assert it["type"] == "board"
        assert not _on(it, milntown_entrance=False, milntown_gate=True)
        assert not _on(it, milntown_entrance=False, milntown_gate=False)
    # the corner board: the old wording with milntown_gate off, the gate's wording with it on, never both
    old = next(l for l in corner if l["name"].endswith("Glen Auldyn Road corner)"))
    new = next(l for l in corner if "wording as the gate" in l["name"])
    assert _on(old, milntown_entrance=True, milntown_gate=False) and not _on(old, milntown_entrance=True, milntown_gate=True)
    assert _on(new, milntown_entrance=True, milntown_gate=True) and not _on(new, milntown_entrance=True, milntown_gate=False)
    assert not any("house" in l["name"].lower() for l in _milntown())   # not seen from the road: not built


def test_tied_to_the_mapped_mouth_on_the_right_with_sources():
    board = next(l for l in _corner() if l["name"].endswith("Glen Auldyn Road corner)"))
    sign = next(l for l in _corner() if "no through road" in l["name"])
    for it in (board, sign):
        assert it["side"] == "R"
        assert 36895 <= it["station_ref"] <= 36910                    # the far corner of the 36,890 R mouth
        assert "2080.8" in it["measured"] and "747.9" in it["measured"]
        assert it.get("estimated")
    assert sign["station_ref"] < board["station_ref"]                 # the sign at the corner, the board just past it
    assert board["beyond_edge_m"] > 3.0                               # behind the estate wall, not on the verge
    assert board["rows"][0] == "MILNTOWN" and board["inks"][0] == "sign_green"
    assert "wording" in board["estimated"]                            # no film reads the words


# ---- T-047 reopened: the estate's own entrance at Chris's pin (lap 37,179 R), switch scenery.milntown_gate
def test_gate_switch_is_on_and_says_what_false_restores():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert c["milntown_gate"] is True
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    note = text[text.index("# milntown_gate (T-047"):text.index("  milntown_gate: true")]
    assert "false = the build before it" in note


def test_gate_pieces_at_the_pin_behind_their_switch():
    g = _gate()
    names = " | ".join(l["name"] for l in g)
    for want in ("estate gate", "drive through the gate", "board at the gate", "board beyond the gate", "banner", "parish sign"):
        assert want in names
    for it in g:
        assert it["switch"] == "milntown_gate" and it["side"] == "R"
        assert _on(it, milntown_gate=True) and not _on(it, milntown_gate=False)
        ref = it["station_ref"] if not isinstance(it["station_ref"], list) else sum(it["station_ref"]) / 2
        assert 37165 <= ref <= 37205                                  # at the pin (lap 37,179 = map 37,183), not at 36,900
        assert it.get("measured") and it.get("estimated")
    gate = next(l for l in g if l["type"] == "gate")
    assert abs(gate["station_ref"] - 37181) <= 3 and "752.85" in gate["measured"]
    assert gate["setback_m"] > 4.0                                    # the piers stand back at the end of the bellmouth
    back = next(l for l in g if "back to the rider" in l["name"])
    assert back["faces"] == "departure" and back["rows"] == ["MILNTOWN", "ESTATE & GARDENS"]
    parish = next(l for l in g if "parish" in l["name"])
    assert parish["rows"] == ["+"] and parish["ink"] == "sign_blue" and parish["look"] == "frame_white"


def test_gate_edge_data_only_behind_the_switch():
    sc = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    fixes = [f for f in sc["survey_edge_fixes"] if f.get("switch") == "milntown_gate"]
    assert len(fixes) == 1 and fixes[0]["side"] == "R" and fixes[0]["value"] == "open_grass"
    assert fixes[0]["from_m"] < 37178 < 37182 < fixes[0]["to_m"]
    drops = [d for d in sc["survey_opening_drops"] if d.get("switch") == "milntown_gate"]
    assert sorted((d["at_m"], d["film"]) for d in drops) == [(37186, "video_2023"), (37207, "video_harrison")]  # T-108: 2023 drop moved with its row (was 37,203; 37,188 before slice 2)
    jf = [f for f in sc["junction_fixes"]["entries"] if f.get("switch") == "milntown_gate"]
    assert len(jf) == 1 and jf[0]["drop"] is True and jf[0]["side"] == "R" and abs(jf[0]["at_m"] - 37176) <= 2


def test_cross_glyph_and_departure_board(monkeypatch):
    import landmark_models as M
    assert M.FONT["+"] == ["010", "111", "010", "010", "010"]
    back = next(l for l in _gate() if "back to the rider" in l["name"])
    rects, inks = _board_parts(monkeypatch, back)
    assert [i[1] for i in inks] == ["sign_green", "trim_black"]


def test_estate_gate_draws_piers_walls_and_leaves(monkeypatch):
    import landmark_models as M
    boxes, walls, faces = [], [], []
    monkeypatch.setattr(M, "_abox", lambda lay, kind, look, x, y, z, P, sx, sy, sz, hd, top=True: boxes.append((kind, look, sz)))
    n = 3
    sc = SimpleNamespace(half=np.full(n, 3.65), pe=np.zeros(n), pn=np.arange(n, dtype=float), le=-np.ones(n),
                         ln=np.zeros(n), te=np.zeros(n), tn=np.ones(n), _edge_note=None,
                         _wall=lambda lay, d, h, w, mat, surface, P, kind=None: walls.append((d, h, mat, kind)))
    rows = []
    lm = SimpleNamespace(sc=sc, rows=rows, _anchor=lambda it: (1, None), _row=lambda it, p, kind, src: {"name": it["name"], "kind": kind})
    lay = SimpleNamespace(look=lambda *a, **k: faces.append(a))
    gate = next(l for l in _gate() if l["type"] == "gate")
    M.estate_gate(lm, dict(gate), lay, lambda x, y: np.array([0.0]), lambda *a: a)
    assert len(walls) == 2 and all(m == "stone_wall" and k == "Walls" for _, _, m, k in walls)
    for d, h, _, _ in walls:                                         # each wall runs from the road's wall line to a pier
        e = np.abs(d[:, 0]) - 3.65                                    # metres beyond the edge (the road runs north, right = +x)
        assert abs(e[0] - gate["wall_edge_m"]) < 0.01 and e[-1] > gate["setback_m"]
    shafts = [b for b in boxes if b[0] == "Walls" and b[1] == "render_white" and b[2] > 1.0]
    assert len(shafts) == 2                                           # two piers
    assert len(faces) == 8                                            # a pointed four-sided top on each
    assert sum(1 for b in boxes if b[0] == "Furniture" and b[1] == "door_green") > 20   # rails and bars of two leaves
    assert rows[-1]["kind"] == "estate gate"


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
    board = next(l for l in _corner() if "estate board" in l["name"])
    rects, inks = _board_parts(monkeypatch, board)
    assert [i[1] for i in inks] == ["sign_green", "trim_black"]
    assert rects[0] == ("frame_white", 0.0)
    # without `inks` every row keeps the one `ink`, as before
    _, inks = _board_parts(monkeypatch, {"name": "x", "rows": ["A", "B"], "ink": "frame_white"})
    assert [i[1] for i in inks] == ["frame_white", "frame_white"] and inks[0][2] == 0.03


def test_single_post_face_stands_proud_of_its_frame(monkeypatch):
    sign = next(l for l in _corner() if "no through road" in l["name"])
    rects, inks = _board_parts(monkeypatch, sign)
    assert rects[0] == ("sign_blue", 0.06)                            # in front of the 0.1 m frame box
    assert inks[0][1] == "frame_white" and inks[0][2] > 0.06
