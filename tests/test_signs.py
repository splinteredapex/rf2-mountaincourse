"""Sign faces: every face is drawn, packed without overlap, has a back, and keys are stable."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from sign_faces import Faces, SYMBOLS, map_sign_layout, parse_map_spec, parish_lines, parse_stack, stack_layout  # noqa: E402

QUARTERBRIDGE = "ahead=plane:Castletown;The South|A5 / left=Douglas / right=Peel|A1 / symbol=double_roundabout"
BRADDAN = "left=Peel|A1 / right=hospital:|A6 / symbol=mini_roundabout_y / x=0.095"


def test_map_sign_spec_and_layout():
    s = parse_map_spec(QUARTERBRIDGE)
    assert s["symbol"] == "double_roundabout"
    assert s["ahead"] == dict(lines=["Castletown", "The South"], ref="A5", plane=True)
    assert s["left"]["lines"] == ["Douglas"] and s["right"]["ref"] == "A1"
    w, h, _ = map_sign_layout(QUARTERBRIDGE)
    assert 1.4 < w / h < 2.4                                  # wider than tall, as the sign in the photo


def test_braddan_map_sign_and_parish_panel():
    s = parse_map_spec(BRADDAN)
    assert s["symbol"] == "mini_roundabout_y" and s["x"] == 0.095
    assert s["left"] == dict(lines=["Peel"], ref="A1", plane=False)
    assert s["right"]["hospital"] and s["right"]["lines"] == [] and s["right"]["ref"] == "A6"
    w, h, _ = map_sign_layout(BRADDAN)
    assert 0.8 < h / w < 1.0                                  # about square, as the Street View screenshot
    assert 1.3 < w * s["x"] < 1.7                             # about 1.5 m wide
    assert parish_lines("Braddan / Failt Erriu dys Braddan") == ("Welcome to", "BRADDAN", "Failt Erriu dys Braddan")


BALLACRAINE = "up|Peel|A1|tourist // left|Castletown|A3|plane // right|Ramsey;Kirk Michael|A3|heritage // x=0.09"


def test_ballacraine_stack_sign():
    panels, x = parse_stack(BALLACRAINE)
    assert x == 0.09 and [p["arrow"] for p in panels] == ["up", "left", "right"]
    assert panels[2]["lines"] == ["Ramsey", "Kirk Michael"] and panels[2]["sym"] == "heritage"
    w, h, rows = stack_layout(BALLACRAINE)
    assert len(rows) == 3 and 1.5 < w * x < 2.0 and 1.3 < h * x < 1.8


def test_atlas_packs_every_face():
    F = Faces(px_per_m=128)
    keys = [F.add("warn", 0.866, 0.75, symbol=s) for s in SYMBOLS]
    keys += [F.add("speed", 0.6, 0.6, mph=m) for m in (20, 30, 40, 50, 60)]
    keys += [F.add("national", 0.6, 0.6), F.add("give_way", 0.866, 0.75), F.add("stop", 0.75, 0.75),
             F.add("chevron", 1.2, 0.4, right=True, colour="black"),
             F.add("place", 1.5, 0.6, lines=("Kirk Michael", "Balley Keeill Vaayl"), x_m=0.1, italic_last=True),
             F.add("direction", 1.4, 0.4, text="Peel", ref="A1", right=False, x_m=0.1),
             F.add("direction", 1.4, 0.4, text="Peel", ref="A1", right=True, x_m=0.1, style="green"),
             F.add("direction_map", 1.82, 1.0, text=QUARTERBRIDGE),
             F.add("direction_map", 1.47, 1.3, text=BRADDAN),
             F.add("parish_welcome", 1.47, 1.04, text="Braddan / Failt Erriu dys Braddan"),
             F.add("direction_stack", 1.76, 1.57, text=BALLACRAINE)]
    assert F.add("speed", 0.6, 0.6, mph=30) in keys          # same parameters, same face
    img = F.pack()
    assert img.shape[1] == 2048 and img.shape[0] & (img.shape[0] - 1) == 0
    boxes = []
    for k in keys:
        for kk in (k, F.back(k)):
            u0, v0, u1, v1 = F.uv(kk)
            assert 0 <= u0 < u1 <= 1 and 0 <= v0 < v1 <= 1
        px, py, w, h = F.rects[k]
        boxes.append((px, py, px + w, py + h))
        assert img[py + h // 2, px + w // 2, 3] == 255           # the middle of every face is opaque
    for a in range(len(boxes)):
        for b in range(a + 1, len(boxes)):
            A, B = boxes[a], boxes[b]
            assert A[2] <= B[0] or B[2] <= A[0] or A[3] <= B[1] or B[3] <= A[1]
    # a warning triangle's corners are transparent (cut-out outline)
    px, py, w, h = F.rects[keys[0]]
    assert img[py + 2, px + 2, 3] == 0
    assert np.all(img[..., 3][img[..., 3] > 0] > 0)


def _bare_signs():
    """A Signs object with its faces and config only (no course): enough for face sizing and the stack check."""
    import signs
    s = signs.Signs.__new__(signs.Signs)
    s.c = signs.load_cfg()
    s.faces = Faces(px_per_m=int(s.c.get("px_per_m", 220)))
    return s


def test_back_to_back_terminals_are_one_board():
    """review-v0.28.0 1.1: a two-faced terminal (30|40, 30|NSL, 50|30) on a yellow board is one board: the rear face
    stands exactly behind the front one, same size, same foot. Fails if any pair differs in height or position."""
    s = _bare_signs()
    pairs = [(30, 40), (30, 0), (50, 30), (40, 0), (20, 30)]
    for new, old in pairs:
        for board, plate in (("yellow", ""), ("", ""), ("yellow", "Max speed/40")):
            fk, rk = s.back_to_back(s.roundel(new, 0), s.roundel(old, 0), board, plate)
            r = {"front": [fk], "rear": [rk]}
            assert s.stack_faults(r) == [], (new, old, board, plate)
            assert s.faces.size_m(fk) == s.faces.size_m(rk)
    # the 0.28.0 way (each face boarded on its own, sized from its disc) is what the check must catch
    s.c = {**s.c, "terminal_board": {"enabled": False}}
    bad = {"front": [s.boarded(s.roundel(30, 0), "yellow")], "rear": [s.boarded(s.roundel(40, 0), "yellow")]}
    assert s.stack_faults(bad)
    # a rear face with no front face to stand behind
    assert s.stack_faults({"front": [s.roundel(30, 0)], "rear": [s.roundel(30, 0), s.roundel(40, 0)]})


def test_back_to_back_faces_draw():
    """The rear of a plated board keeps the plate's space bare: both faces draw, the same size."""
    s = _bare_signs()
    fk, rk = s.back_to_back(s.roundel(30, 0), s.roundel(0, 0), "yellow", "Max speed/40")
    assert s.faces.items[rk]["params"].get("plate_space") is True
    s.faces.pack()
    for k in (fk, rk):
        assert s.faces.rects[k]


def test_terminal_boards_one_size_lap_wide():
    """review-v0.30.0 finding 3: every speed terminal on a yellow board, single or back to back, is one board size
    (signs.yaml terminal_board), upright (taller than wide, as the 2023 film at 246.4 s), its disc disc_m; the pairs
    still pass the back-to-back check."""
    s = _bare_signs()
    tb = s.c["terminal_board"]
    assert tb["enabled"] and tb["h_m"] > tb["w_m"]
    sizes = set()
    for new, old in [(30, None), (40, None), (30, 40), (30, 0), (50, 30)]:
        fk, rk = s.back_to_back(s.roundel(new, 0), s.roundel(old, 0) if old is not None else None, "yellow")
        sizes.add(s.faces.size_m(fk))
        assert abs(s.faces.items[fk]["params"]["disc_frac"] * tb["w_m"] - tb["disc_m"]) < 0.01
        if rk:
            assert s.stack_faults({"front": [fk], "rear": [rk]}) == []
    assert sizes == {(tb["w_m"], tb["h_m"])}
