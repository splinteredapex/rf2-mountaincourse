"""The TT corner boards' film switch (config/signs.yaml tt_corner_boards.mode; docs/sign-audit.md "TT corner boards")."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import corner_boards  # noqa: E402

AUDIT = ROOT / "data/corner_board_audit.csv"


def test_rule_mode_is_the_csv():
    rows = corner_boards.load_rows(ROOT, {"mode": "rule", "estimated": True})
    with (ROOT / "data/corner_boards.csv").open(encoding="utf-8") as f:
        assert len(rows) == sum(1 for _ in csv.DictReader(f))


def test_film_mode_keeps_only_seen_boards():
    rows = corner_boards.load_rows(ROOT, {"mode": "film"})
    audit = list(csv.DictReader(AUDIT.open(encoding="utf-8")))
    assert len(rows) == sum(1 for r in audit if r["verdict"] in ("keep", "add"))
    for r in rows:
        assert r["seen"] == "SEEN" and r["film"] and r["film_t_s"]
        assert r["side"] in ("L", "R") and float(r["station_m"]) > 0
        assert r["name"].strip() and r["corner_station_m"].strip()
        assert r["films"].strip()  # which onboard film(s) confirm the board
        assert r.get("top", "") in ("", "red_emblem")


def test_audit_covers_every_csv_row():
    with (ROOT / "data/corner_boards.csv").open(encoding="utf-8") as f:
        names = [r["name"] for r in csv.DictReader(f)]
    audit = [r for r in csv.DictReader(AUDIT.open(encoding="utf-8")) if r["verdict"] != "add"]
    assert [r["name"] for r in audit] == names
    for r in audit:
        assert r["seen"] in ("SEEN", "NOT_SEEN", "UNCLEAR")
        # a seen board may still be removed by Chris's decision, which its evidence must name
        if r["seen"] == "SEEN" and r["verdict"] == "remove":
            assert "Chris" in r["evidence"]
            continue
        assert (r["verdict"] == "keep") == (r["seen"] == "SEEN")


def test_both_designs_draw():
    import yaml
    c = dict(yaml.safe_load((ROOT / "config/signs.yaml").read_text(encoding="utf-8"))["tt_corner_boards"])
    assert c["style"] == "2023"  # Chris, 14 Dec 2026: the 2023 design as filmed is the default
    sk = dict(points=[(0.5, 0.95), (0.5, 0.6), (0.45, 0.4), (0.3, 0.2), (0.2, 0.05)],
              ribbon_w=2 * c["ribbon"]["lane"] + c["ribbon"]["divider"], features="")
    for style in ("2023", "2024"):
        c["style"] = style
        for top in ("", "red_emblem"):
            img = corner_boards.draw_board("MOLYNEUX'S", sk, c, 128, 256, top=top)
            assert img.size == (128, 256)


def test_schematic_sketch_stays_in_the_panel():
    # 0.29 (review-v0.27.0 finding 9): a simplified bend, inside the panel, the lead from the foot
    assert corner_boards.parse_turns("R90/25 l35") == [(-corner_boards.math.radians(90), 25.0),
                                                       (corner_boards.math.radians(35), None)]
    assert corner_boards.parse_turns("") is None
    for turns in ([(-3.14, 20.0)], [(0.6, 30.0), (-0.8, 40.0)], [(0.05, 500.0)]):
        pts = corner_boards.schematic_sketch(turns, 1.9)
        assert pts[0][1] > 1.0                        # starts at the foot of the panel
        assert all(-0.05 <= x <= 1.05 and -0.05 <= y <= 1.05 for x, y in pts[1:])


def test_audit_sketch_turns_parse():
    for r in csv.DictReader(AUDIT.open(encoding="utf-8")):
        if (r.get("sketch_turns") or "").strip():
            assert r["verdict"] in ("keep", "add") and corner_boards.parse_turns(r["sketch_turns"])
