"""The reverse sign check (review-v0.26.0 finding 3, plan 2; docs/sign-audit.md "Reverse check"): every legible road
sign the film survey logs has a drawn sign of its kind within 40 m on its side, or a verdict in
data/sign_audit_reverse.csv; the add rows it made are drawn by the film mode, boards and stacked faces included."""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import sign_reverse as sr  # noqa: E402
from sign_faces import Faces, SYMBOLS, parse_board  # noqa: E402
from signs import AUDIT_TYPES, Signs  # noqa: E402


def _audit():
    with (ROOT / "data/sign_audit.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_every_surveyed_sign_is_drawn_or_explained():
    bad = sr.unexplained()
    assert not bad, "\n".join(f"{r['station_from_m']} {r['side']} {'+'.join(m)} ({r['film']} {r['t_from_s']} s, "
                              f"verdict {v}): {r['notes']}" for r, m, v in bad[:20])


def test_reverse_verdicts_are_valid_and_evidenced():
    rows = list(sr.reverse_rows().values())
    assert rows
    for r in rows:
        assert r["verdict"] in sr.VERDICTS, r
        assert len(r["evidence"].strip()) > 20, r
        if r["verdict"] == "added":
            assert r["added_station_m"].strip(), r


def test_add_rows_are_film_mode_types_with_valid_faces():
    modes = (yaml.safe_load((ROOT / "config/signs.yaml").read_text(encoding="utf-8"))["sign_audit"]["modes"])
    film = {w for t, ws in AUDIT_TYPES.items() if modes.get(t) == "film" for w in ws}
    for r in _audit():
        if r["verdict"] != "add":
            continue
        assert r["sign"] in film, r["sign"]
        assert r["board"] in ("", "yellow", "black", "white"), r
        assert r["above"] in ("", "one_way", "stop"), r
        if r["sign"] == "warning":
            assert r["text"] in SYMBOLS, r["text"]
        if r["sign"] == "board":
            w, h, p = parse_board(r["text"])
            assert 0.1 < w < 4 and 0.1 < h < 3, r["text"]
        if r["sign"] == "one_way":
            assert r["text"] in ("ahead", "left", "right"), r["text"]
        if r["seen"] == "SEEN" and "reverse check" in r["source"]:
            assert r["film"] and r["film_t_s"], r


def test_ballacraine_30s_have_their_yellow_boards():
    rows = [r for r in _audit() if r["sign"] == "speed_terminal" and r["station_m"] in ("12203", "12213")]
    assert {r["side"] for r in rows} == {"L", "R"}
    assert all(r["board"] == "yellow" for r in rows)


def test_boarded_faces_render():
    s = Signs.__new__(Signs)
    s.faces = Faces()
    s.c = {"stop_mm": 750}
    k = s.boarded(s.faces.add("speed", 0.75, 0.75, mph=30), "yellow")
    w, h = s.faces.size_m(k)
    assert w > 0.75 and h > 0.75 and s.faces.items[k]["params"]["inner"] == "speed"
    kp = s.boarded(s.faces.add("warn", 0.866, 0.75, symbol="danger"), "yellow", "red:TRAFFIC CONTROL/CREG NY BAA/1 KM")
    assert s.faces.items[kp]["params"]["plate_bg"] == "red"
    assert s.boarded(k, "") == k
    for key in (k, kp, s._above("one_way", 30), s._above("stop", 30), s.faces.add("no_entry", 0.6, 0.6),
                s.faces.add("one_way", 0.75, 0.25, way="left"),
                s.faces.add("chevron", 0.6, 0.75, right=False, colour="black_yellow")):
        im = s.faces._render(s.faces.items[key])
        assert im.getbbox() is not None


def test_every_film_pad_on_a_sign_post_has_a_drawn_sign():
    """0.29 (review-v0.27.0 finding 4): a film pad round a sign post is drawn only round a drawn sign within 15 m; the
    13 lone pads of 0.27.0 stood on real signs. Every such pad has a drawn sign near it or a `pad` verdict."""
    bad = sr.lone_pads()
    assert not bad, "\n".join(f"{r['station_from_m']} {sd} ({r['film']} {r['t_from_s']} s): {r['notes']}" for r, sd in bad)
    assert sr.is_sign_post_pad("white pad round sign post") and not sr.is_sign_post_pad("red pad round lamp post")


def test_board_face_renders():
    f = Faces()
    w, h, p = parse_board("1.8x1.2;bg=white;fg=maroon;frame=silver;crest=1;lines=DOUGLAS RUGBY CLUB;arrow=left;off=2.0")
    assert (w, h, p["off"]) == (1.8, 1.2, "2.0")
    k = f.add("board", w, h, **{q: p[q] for q in ("bg", "fg", "frame", "lines", "arrow", "crest")})
    assert f._render(f.items[k]).getbbox() is not None
