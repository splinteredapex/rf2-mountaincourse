"""T-105 slice 3 (19 Dec 2026): Governor's island as the films show it (round rubble pillar, the big printed blue block, the
rubble stub), the audit's mouth closures and pads round objects, the race-week stands, the sentry box and the Bungalow
bales. Every piece behind its own switch; false = lap 0.40.12."""
import math
import re
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import corner_planting as cp  # noqa: E402
import landmarks  # noqa: E402
import street_furniture as sf  # noqa: E402

DRESS = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))
LMK = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))
RD = DRESS["race_day"]
LIFE = ("crowd", "person", "people", "tent", "toilet", "van", "car_", "camp", "flag", "bunting", "sheep")


class _Lay:
    def __init__(self):
        self.n, self.v = {}, []

    def look(self, kind, look, e, n, pts, normal=None, corners=True):
        self.n[(kind, look)] = self.n.get((kind, look), 0) + 1
        self.v += [tuple(p) for p in pts]

    def textured(self, kind, look, e, n, pts, normal=None, corners=True, house=(1.0, 1.0, 1.0)):
        self.look(kind, look, e, n, pts)

    def mesh(self, kind, mat, e, n):
        lay = self

        class M:
            def face(self, pts, normal=None, uv=None, tint=None, vn=None):
                lay.n[(kind, mat)] = lay.n.get((kind, mat), 0) + 1
                lay.v += [tuple(p) for p in pts]
        return M()


def P(x, y, z):
    return (float(x), float(y), float(z))


def _walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from _walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from _walk(v)


def test_slice3_switches_on():
    assert all(e.get("t105_3") for e in RD["slice3_pieces"])
    assert set(RD["slice3"]) == {"pieces", "runs", "mouth_closures", "object_pads", "stands"}
    assert all(v is True for v in RD["slice3"].values())
    assert RD["life"] is False


def test_every_slice3_entry_is_seen_and_not_life():
    rows = (RD["stands"] + RD["object_pads"] + RD["mouth_closures"]["rows"]
            + [e for e in RD["slice3_pieces"] if e.get("t105_3")]
            + [e for e in RD["survey_barriers"]["extra"] if e.get("t105_3")])
    assert len(rows) >= 7 + 7 + 7 + 2 + 3
    for e in rows:
        txt = yaml.safe_dump(e).lower()
        assert "seen" in txt or re.search(r"20(1[6-9]|2[0-6])\b[^)]*\d\s+s\b", txt) or "film" in e, e   # a film and a time
        assert not any(w in str(e.get("kind", "")).lower() for w in LIFE), e


def test_governors_pillar_is_round_rubble_and_the_block_is_printed():
    gov = [d for d in _walk(LMK) if isinstance(d.get("rubble"), dict)]
    assert gov and gov[0]["rubble"]["enabled"] is True
    pad = [d for d in _walk(LMK) if isinstance(d.get("pad3"), dict)]
    assert pad and pad[0]["pad3"]["enabled"] is True and pad[0]["pad3"]["print"]["text"]
    assert pad[0]["stub"]["enabled"] is True


def test_rubble_pillar_is_round_and_lit_smooth():
    lay = _Lay()
    landmarks._rubble_pillar(lay, P, 0.0, 0.0, 0.0, 2.4, 0.75, {"sides": 24})
    assert set(lay.n) == {("Walls", "wall_mtn_white")}            # solid, the whitewashed rubble
    assert lay.n[("Walls", "wall_mtn_white")] == 24 * 5 + 24
    v = np.array(lay.v)
    side = v[v[:, 2] < 1.5]
    r = np.hypot(side[:, 0], side[:, 1])
    assert r.max() - r.min() < 0.12                               # a drum, not a square (a square's corner is 1.41 x)


def test_soft_block_and_print_face_the_riders():
    lay = _Lay()
    cp._soft_block(lay, P, "board_blue", 0.0, 0.0, 0.0, 2.0, 0.9, 1.2, 0.0, 0.12)
    assert set(lay.n) == {("RaceDay", "board_blue")}
    assert 20 <= sum(lay.n.values()) <= 40          # faces (quads and fan triangles), about 44 triangles
    v = np.array(lay.v)
    assert v[:, 2].max() <= 1.2 + 1e-9 and abs(v[:, 1]).max() <= 0.45 + 1e-9
    lay = _Lay()
    cp._block_print(lay, P, 0.0, 0.0, 0.0, 2.0, 0.9, 0.0, {"text": "ARAI", "h_m": 0.26, "z_m": 0.64, "oval": [0.78, 0.36, 0.06]})
    v = np.array(lay.v)
    assert (v[:, 1] < -0.45).all()                                # on the face whose normal is -across, standing off it


def test_scaffold_stand_is_solid_steel_and_boards():
    lay = _Lay()
    sf.scaffold_stand(lay, 0.0, 0.0, 0.0, np.array([1.0, 0.0]), np.array([0.0, 1.0]), P, length=10.0, rows=4, rise=0.4,
                      tread=0.8, banner="sign_red")
    kinds = {k for k, _ in lay.n}
    assert kinds == {"RaceDay"}
    assert not any(w in m for _, m in lay.n for w in LIFE)
    v = np.array(lay.v)
    assert v[:, 1].max() <= 0.15                                  # behind the place it stands: nothing toward the road
    assert sum(lay.n.values()) < 1500


def test_slice3_off_draws_nothing_new():
    import dressing
    d = dressing.Dressing.__new__(dressing.Dressing)
    d.c = {"race_day": {"slice3": {}}}
    d.film_stats = {}
    assert d.slice3("stands") is False
    assert d._object_pad_rows() == []
