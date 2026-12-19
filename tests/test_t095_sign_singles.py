"""T-095: the eight speed signs still single after T-075, checked on both sides in the films
(data/sign_audit_t095.csv; docs/road-signs-t075.md, "T-095")."""
import csv
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import signs  # noqa: E402
from sign_faces import Faces  # noqa: E402

T095 = ROOT / "data/sign_audit_t095.csv"


def _rows(p):
    return list(csv.DictReader(p.open(encoding="utf-8")))


def test_t095_rows_replace_audit_rows_and_name_their_frames():
    audit = _rows(ROOT / "data/sign_audit.csv")
    keys = {f"{r['sign']}@{r['map_station_m']}@{r['side']}" for r in audit}
    over = _rows(T095)
    assert len(over) == 7
    for r in over:
        assert r["replaces"].strip() in keys, r["replaces"]
        assert "T-095" in r["notes"] and "video_" in r["notes"]
        if r["single"].strip():                                     # a single names the film frame that shows it alone
            assert "video_" in r["single"] and " s" in r["single"]
    singles = {(r["map_station_m"], r["side"]) for r in over if r["single"].strip()}
    assert singles == {("13118", "R"), ("14061", "L"), ("15190", "L"), ("22830", "L"), ("37915", "R"), ("38990", "L")}


def test_ballaugh_pair_at_one_place_and_glen_helen_reads_50():
    over = {r["replaces"]: r for r in _rows(T095)}
    right = over["speed_terminal@27240@R"]
    left = next(r for r in _rows(ROOT / "data/sign_audit.csv")
                if r["sign"] == "speed_terminal" and r["side"] == "L" and r["map_station_m"] == "27190")
    assert right["map_station_m"] == left["map_station_m"] == "27190" and right["text"] == left["text"] == "30|40"
    assert not right["single"].strip()
    assert over["speed_terminal@15190@L"]["text"] == "50"


def test_overlay_t095_switch():
    s = signs.Signs.__new__(signs.Signs)
    s.c, s.faces, s.stats = signs.load_cfg(), Faces(px_per_m=128), {}
    assert s.c["sign_audit"]["overlay_t095"]["enabled"] is True
    s.sc = SimpleNamespace(root=ROOT, work=ROOT)
    audit = _rows(ROOT / "data/sign_audit.csv")
    cfg = s.c["sign_audit"]
    out = s.audit_overlay(audit, cfg, "overlay_t095")
    assert s.stats["sign_audit_overlay_t095_rows"] == 7
    key = lambda r: (r["sign"], r["map_station_m"], r["side"])           # noqa: E731
    assert ("speed_terminal", "27240", "R") not in {key(r) for r in out}
    assert sum(key(r) == ("speed_terminal", "27190", "R") for r in out) == 1
    off = {**cfg, "overlay_t095": {**cfg["overlay_t095"], "enabled": False}}
    assert s.audit_overlay(audit, off, "overlay_t095") is audit                  # false = 0.40.2's signs


def _fake_build(d: Path):
    """A straight course going east; a speed plate on the left at 30 m (single, film named) and at 70 m (single)."""
    with (d / "centreline.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["station_m", "x_east", "y_north", "z_up", "width_m", "heading_deg"])
        for s in range(0, 101):
            w.writerow([s, s, 0, 0, 7, 0])
    with (d / "signs.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["station_m", "map_station_m", "side", "facing", "sign", "tsrgd_diagram", "faces", "size_m", "text",
                    "basis", "moved_off_road_m", "lower_edge_m", "single_seen"])
        w.writerow([30, 30, "L", "with course", "speed_terminal", "", "", "", "50", "seen", "", "1.50",
                    "video_2023 292.6 s: left only"])
        w.writerow([70, 70, "L", "with course", "speed_terminal", "", "", "", "30", "seen", "", "1.50", ""])
    lines, n = ["o Signs_x_road_signs"], 0
    for x in (30, 70):                     # OBJ: x east, y up, z -north; the plate 5.5 m north of the centre line
        for vx, vy in ((x - 0.3, 1.5), (x + 0.3, 1.5), (x + 0.3, 2.1), (x - 0.3, 2.1)):
            lines.append(f"v {vx} {vy} -5.5")
        lines.append(f"f {n + 1} {n + 2} {n + 3} {n + 4}")
        n += 4
    (d / "scenery.obj").write_text("\n".join(lines) + "\n")


def test_level_check_lists_film_singles_apart(tmp_path):
    _fake_build(tmp_path)
    r = subprocess.run([sys.executable, str(ROOT / "tools/sign_level_check.py"), str(tmp_path)],
                       capture_output=True, text=True, check=True)
    assert "1 single (faults); 1 single (film)" in r.stdout
    rows = {x["station_m"]: x for x in _rows(tmp_path / "sign_levels.csv")}
    assert rows["30"]["pair_with"] == "single (film)" and rows["30"]["single_seen"].startswith("video_2023")
    assert rows["70"]["pair_with"] == "single"
