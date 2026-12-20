"""staging-0.30 film items: a stone-faced bank measured from its toe, Milntown's framed hedge not capped, the Spar board
and the Kaneens kiosk lettering, the 34,938 roundels read 50, the 1,773 pad on the map sign's road-side post, and open
timber staging (planks, legs and a rail) behind its switch."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import film_check  # noqa: E402


def _stone_faced_bank(wall_behind=False):
    """One cell of a bank whose lower road face is a stone_wall mesh (scenery._wall bank_round, stone_k): the stone
    from the ground (faces sunk 0.2 m) to 0.35 m, the bank's earth from there to a 1.0 m top, its back to the field."""
    o, z, g = [], [], []
    for _ in range(6):
        o += [0.55, 0.55, 0.6]
        z += [-0.2, 0.35, 0.35]
        g += ["wall", "wall", "bank"]
        o += [1.0, 1.3, 1.6, 2.6]
        z += [1.0, 1.0, 1.0, -0.2]
        g += ["bank"] * 4
        if wall_behind:                                  # a field wall well behind the bank: not its toe
            o += [3.5, 3.5]
            z += [-0.2, 1.4]
            g += ["wall", "wall"]
    return np.array(g), np.array(o, float), np.array(z, float)


def test_stone_faced_bank_reads_from_its_toe():
    g, o, z = _stone_faced_bank()
    h, o0 = film_check.cell_heights(g, o, z)["bank"]
    assert 0.9 <= h <= 1.1, h                            # 0.45 before: the foot taken at the stone's top
    assert o0 == 0.6 or abs(o0 - 0.55) < 0.06


def test_wall_behind_bank_is_not_its_toe():
    g, o, z = _stone_faced_bank(wall_behind=True)
    h, _ = film_check.cell_heights(g, o, z)["bank"]
    assert h <= 1.1, h
    assert film_check.cell_heights(g, o, z)["wall"]       # the wall is still measured as a wall


def test_switches_present():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    sc = c["scenery"]
    assert sc.get("film_edge_heights_uncapped") is True
    assert sc.get("brand_fascia_at") is True
    assert sc["petrol_brands"]["brands"]["kaneens"]["kiosk_panel"] == "kaneens_kiosk"
    cr = yaml.safe_load((ROOT / "config/crowds.yaml").read_text(encoding="utf-8"))
    op = cr["edges"]["support"]["staging"]["open"]
    assert op["enabled"] is True and 0.05 <= op["deck_m"] <= 0.2 and op["leg_every_m"] > 0.5
    dr = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))
    assert dr["race_day"]["sign_pads"].get("road_side_post") is True


def test_kiosk_panel_and_spar_board():
    b = yaml.safe_load((ROOT / "config/branding.yaml").read_text(encoding="utf-8"))
    panels = b.get("panels", b)
    assert "kaneens_kiosk" in panels
    assert any(it.get("text") == "Kaneens" for it in panels["kaneens_kiosk"]["items"])
    assert (ROOT / "assets/branding/panels/kaneens_kiosk.png").exists()
    lm = (ROOT / "config/landmarks.yaml").read_text(encoding="utf-8")
    assert "fascia_at: 0.3" in lm


def test_34938_roundels_read_50():
    rows = [r for r in csv.DictReader(open(ROOT / "data/sign_audit.csv", encoding="utf-8"))
            if r.get("station_m", "").split(".")[0] == "34938"]
    assert len(rows) == 2, rows
    for r in rows:
        assert "50|" in ",".join(str(v) for v in r.values())
        assert "40|50" not in ",".join(str(v) for v in r.values())


def test_1773_pad_on_map_sign_road_side_post():
    rows = [r for r in csv.reader(open(ROOT / "data/raceday_survey.csv", encoding="utf-8")) if r and r[0] == "1773"]
    assert len(rows) == 1 and rows[0][2] == "L"
    n_ = rows[0][7].lower()
    assert "sign" in n_ and "post" in n_
    import re
    assert not re.search(r"\b2 posts|two posts", n_)      # one pad (pipeline/dressing.py film_padding reads the count)


def test_staging_frame_draws_legs_and_rail():
    import crowds

    class _M:
        def __init__(self):
            self.n = 0

        def face(self, pts, nn, uv=None):
            assert len(pts) == 4 and np.all(np.isfinite(np.asarray(pts, float)))
            self.n += 1

    m = _M()
    A = [(float(x), 0.0, 0.0) for x in np.linspace(0, 10, 6)]
    B = [(float(x), 2.8, 0.0) for x in np.linspace(0, 10, 6)]
    su = np.linspace(0, 10, 6)
    zt = np.full(6, 1.0)
    P = lambda x, y, z: (x, y, z)  # noqa: E731
    tris = crowds.Life.staging_frame(m, A, B, np.zeros(6), np.zeros(6), zt, su, 0.12,
                                       {"leg_every_m": 2.0, "rail_h_m": 1.0}, P)
    # 6 positions x (2 legs + 1 rail post) x 4 sides, and 5 bays x 2 bars x 4 sides; 2 triangles a face
    assert m.n == 6 * 3 * 4 + 5 * 2 * 4
    assert tris == 2 * m.n
