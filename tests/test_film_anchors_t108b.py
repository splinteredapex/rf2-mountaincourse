"""T-108 slice 2 (19 Dec 2026, docs/film-anchors-applied.md "Slice 2"): Glen Auldyn Road's mouth, the junction-mouth
check (tools/film_mouth_ends.py), the slice's anchors and the re-key ledger's later passes (tools/film_rekey.py)."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import film_mouth_ends as fme  # noqa: E402
import film_rekey as fr  # noqa: E402
import film_survey as fs  # noqa: E402


def _anchor(film, t):
    return [r for r in fs.read_csv(fs.ANCHORS) if r["film"] == film and abs(float(r["video_s"]) - t) < 0.005]


def test_slice_two_anchors():
    for film, t, s in (("video_2023", 747.95, 36890), ("video_2023", 76.10, 2633), ("video_car2022", 1700.12, 29568),
                       ("video_2023", 586.13, 28581), ("video_harrison", 1039.22, 60039)):
        got = _anchor(film, t)
        assert len(got) == 1 and got[0]["source"] == "checked" and float(got[0]["station_m"]) == s
        assert "SEEN twice" in got[0]["evidence"]
        assert abs(float(fs.Alignment(film).station(t)) - s) < 0.5


def test_glen_auldyn_rows_end_at_the_mouth_corners():
    """The car film's estate wall starts at the far corner (36,898), not across the mouth; the 2023 bridge wall ends at
    the near corner. Map mouth: Glen Auldyn Road 36,890 R, 17 m (rule)."""
    rows = fs.read_csv(fs.SURVEY)
    wall = [r for r in rows if r["film"] == "video_car2022" and r["side"] == "R" and r["value"] == "stone_wall"
            and r["t_to_s"] == "2091.5"]
    assert len(wall) == 1 and wall[0]["t_from_s"] == "2081.7" and 36895 <= float(wall[0]["station_from_m"]) <= 36900
    near = [r for r in rows if r["film"] == "video_2023" and r["side"] == "R" and r["value"] == "stone_wall"
            and r["t_from_s"] == "747.65"]
    assert len(near) == 1 and float(near[0]["station_to_m"]) <= 36890


def test_relation():
    assert fme.relation(10, 50, 20, 30) == "spans"
    assert fme.relation(10, 25, 20, 30) == "end in"
    assert fme.relation(25, 50, 20, 30) == "end in"
    assert fme.relation(10, 20.5, 20, 30) == ""        # ends at the corner
    assert fme.relation(31, 50, 20, 30) == ""


def test_check_lists_only_new_relations(monkeypatch, tmp_path):
    j = tmp_path / "junctions.csv"
    j.write_text("station_m,side,class,name,width_m,mouth_m\n100,R,secondary,Side Road,6.5,16\n", encoding="utf-8")
    def row(a, b, t, notes="wall"):
        return dict(station_from_m=str(a), station_to_m=str(b), side="R", kind="edge", value="stone_wall", notes=notes,
                    film="video_2023", t_from_s=t, t_to_s=t, placed="", confidence="high")
    base = [row(110, 150, "1.0"), row(40, 80, "0.5", "hedge wall"), row(60, 95, "0.2", "fixed")]
    now = [row(95, 150, "1.0"), row(40, 80, "0.5", "hedge wall"), row(60, 95, "0.2", "fixed")]
    monkeypatch.setattr(fme, "git_rows", lambda rev, p: [dict(r) for r in base])
    monkeypatch.setattr(fme.fs, "read_csv", lambda p: [dict(r) for r in now])
    got = fme.check("x", j, files=(fs.SURVEY,))
    assert [(g["before"], g["now"], g["relation"]) for g in got] == [("110-150", "95-150", "end in")]


def test_ledger_passes_undo_last_first():
    led = fs.read_csv(fr.LEDGER)
    passes = [fr.pass_of(r) for r in led]
    assert set(passes) == {1, 2, 3, 4, 5}         # pass 5: T-108 slice 3 (Ballacaley Road, the Bungalow)
    # every later-pass entry names the pass in its note, and the slices' anchors are on file
    assert all((r["note"] or "").startswith(f"pass {fr.pass_of(r)}") for r in led if fr.pass_of(r) > 1)
    for f in ("data/film_anchors_before_t108b.csv", "data/film_anchors_before_t108c.csv", "data/film_anchors_before_t108e.csv"):
        assert (ROOT / f).exists()
    # a cell moved in two passes: the later pass's `before` is the earlier pass's `after`
    first = {}
    for r in led:
        if not r["file"].startswith("data/") or r["rule"] == "left" or r["before"] == "":
            continue
        k = (r["file"], r["line"], r["column"])
        if k in first:
            assert r["before"] == first[k]["after"], (k, first[k], r)
        first[k] = r
