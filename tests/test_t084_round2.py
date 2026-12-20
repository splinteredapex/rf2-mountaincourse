"""T-084 round 2: the Mountain's marker posts one by one from the films, the last doubled fences, the huts' edges
(docs/mountain-edge.md "Round 2")."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import mountain_posts  # noqa: E402

DATA = ROOT / "data/mountain_marker_posts.csv"


def _scenery():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def test_switches_on_and_named():
    sc = _scenery()
    for k in ("mountain_posts_film", "mountain_post_look_2025", "mountain_fence_r2", "hut_edges_t084"):
        assert sc[k] is True, k
    assert sc["mountain_posts_data"] == "data/mountain_marker_posts.csv"
    assert mountain_posts.on(sc, "mountain_posts_film") and not mountain_posts.on({}, "mountain_posts_film")
    assert mountain_posts.on({"x": {"enabled": True}}, "x") and not mountain_posts.on({"x": False}, "x")
    close = sc["mountain_fence_r2_close"]
    assert close and all(e["side"] in ("L", "R") and e["to_m"] - e["from_m"] <= 60 for e in close)


def test_data_file_rows():
    rows = list(csv.DictReader(DATA.open(encoding="utf-8")))
    assert rows[0].keys() >= {"station_m", "side", "beyond_m", "height_m", "band", "status", "film", "film_t_s"}
    assert all(r["status"] in ("SEEN", "ESTIMATED") and r["side"] in ("L", "R") for r in rows)
    assert all(40000 <= float(r["station_m"]) <= 56600 for r in rows)
    assert all(r["film_t_s"] for r in rows if r["status"] == "SEEN")
    right = np.array(sorted(float(r["station_m"]) for r in rows if r["side"] == "R"))
    left = [r for r in rows if r["side"] == "L"]
    assert 600 <= len(right) <= 1000 and 40 <= len(left) <= 120
    assert all(r["band"] == "red" for r in left)
    # on the open moor the right-hand row is dense (SEEN 5-10 m apart), never closer than 3 m
    d = np.diff(right)
    assert d.min() >= 3.0 and 7.0 <= np.median(d) <= 11.0
    # none where both films show none: the Mountain Mile's fenced stretch, the Verandah, Keppel Gate on
    for a, b in ((43850, 44600), (47520, 49700), (54700, 56500)):
        assert not ((right > a) & (right < b)).any(), (a, b)
    # the Mountain Mile and the Bungalow to Windy Corner are lined
    for a, b in ((44700, 45700), (50000, 51500), (52500, 53400)):
        assert ((right > a) & (right < b)).sum() >= (b - a) / 15, (a, b)
    est = sum(r["status"] == "ESTIMATED" for r in rows)
    assert est <= 0.15 * len(rows)
    sb = np.array([float(r["beyond_m"]) for r in rows])
    assert sb.min() >= 0.5 and np.median(sb) <= 1.2


def test_load_and_post_geometry():
    rows = mountain_posts.load(DATA)
    assert len(rows) > 600 and all("source" in r for r in rows)

    class Lay:
        def __init__(self):
            self.faces = []

        def textured(self, kind, look, x, y, pts, n, corners=True):
            self.faces.append((kind, look, pts))

        def look(self, kind, look, x, y, pts, n, corners=True):
            self.faces.append((kind, look, pts))

        def mesh(self, *a):
            raise AssertionError("no atlas meshes")

    P = lambda x, y, z: (x, y, z)  # noqa: E731
    t, f = np.array([1.0, 0.0]), np.array([0.0, 1.0])
    for side, look2025 in (("R", True), ("L", True), ("R", False)):
        lay = Lay()
        mountain_posts.post(lay, 10.0, 5.0, 2.0, t, f, P, side=side, band="red" if side == "L" else "black",
                            look2025=look2025)
        pts = np.array([p for _, _, q in lay.faces for p in q])
        looks = {lk for _, lk, _ in lay.faces}
        assert all(k == "Furniture" for k, _, _ in lay.faces)
        # about 1 m above the ground, under 0.16 m across (tools/marker_posts.py finds it)
        assert 0.95 <= np.ptp(pts[:, 2]) <= 1.35 and np.ptp(pts[:, 0]) <= 0.16 and np.ptp(pts[:, 1]) <= 0.16
        if look2025:
            assert "trim_black" in looks and "sign_red" in looks
            assert "steel_white" in looks                # one face white, the other red (none on the road face)
            # the reflector to the traffic (the face towards -t) is white on a right-hand post, red on a left-hand one
            front = [lk for _, lk, q in lay.faces if lk in ("steel_white", "sign_red")
                     and np.mean([p[0] for p in q]) < 10.0]
            assert front == (["steel_white"] if side == "R" else ["sign_red"])
            assert pts[:, 2].min() < 2.0 and pts[:, 2].max() <= 3.01
        assert len(lay.faces) <= 20


def test_hut_fixes_and_log_skip():
    sc = _scenery()
    fx = [f for f in sc["survey_edge_fixes"] if f.get("switch") == "hut_edges_t084"]
    assert ("R", "stone_wall") in {(f["side"], f["value"]) for f in fx}
    assert all(f["setback"] in ("2", "1") for f in fx)          # Gorse Lea's growth stands well back of the verge
    assert any(f["from_m"] <= 11360 <= f["to_m"] and f["side"] == "L" for f in fx)
    assert any(f["from_m"] <= 18350 <= f["to_m"] and f["side"] == "R" for f in fx)
    assert not any("hedge" in (f.get("notes") or "") for f in fx)
    sk = [e for e in sc["log_skip_rows"] if e.get("switch") == "mountain_posts_film"]
    assert sk and sk[0]["feature"] == "posts" and sk[0]["from_m"] <= 41930 and sk[0]["to_m"] >= 42010
