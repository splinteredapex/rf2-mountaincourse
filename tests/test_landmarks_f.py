"""Landmark pass F (15 Dec 2026, docs/landmarks/): Ballaugh Bridge's flared parapet ends and looped railings, the
switched semi_1930s ranges and types (Bedstead), front-garden wall runs behind a switch, the May Hill and Kirk Michael
blocks entries, and every new switch present in course.yaml and on."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import house_types  # noqa: E402
import landmarks  # noqa: E402
import street_furniture as sf  # noqa: E402
import styles  # noqa: E402
from scenery import fix_on  # noqa: E402

PASS_F = ["ballaugh_bridge_v2", "ballaugh_terrace_wall", "ballaugh_villa_white", "bedstead_estate",
          "masonry_bus_shelters", "remodel_may_hill", "remodel_km_bank"]


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def _landmarks():
    return yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))


def test_pass_f_switches_default_on():
    sc = _course()["scenery"]
    for k in PASS_F:
        assert sc.get(k) is True, k


def test_bridge_flare_turns_away_from_the_road():
    d = np.array([[0.0, 0.0], [10.0, 0.0]])            # riders heading +x; left is +y
    left = landmarks.bridge_flare(d, +1, {"at": "end", "len_m": 8.0, "deg": 75})
    right = landmarks.bridge_flare(d, -1, {"at": "end", "len_m": 8.0, "deg": 75})
    assert len(left) > len(d) and np.allclose(left[:2], d)
    assert left[-1][1] > 2.0 and right[-1][1] < -2.0  # each side curls off away from the carriageway
    start = landmarks.bridge_flare(d, +1, {"at": "start", "len_m": 4.0, "deg": 60})
    assert np.allclose(start[-2:], d) and start[0][1] > 0.5
    seg = np.linalg.norm(np.diff(left[1:], axis=0), axis=1)
    assert abs(seg.sum() - 8.0) < 0.5


class _Lay:
    def __init__(self):
        self.faces = 0

    def look(self, *a, **k):
        self.faces += 1


def test_railing_hoops_add_faces(monkeypatch):
    d = np.array([[0.0, 0.0], [6.0, 0.0]])
    z = np.zeros(2)
    P = lambda x, y, z_: (x, y, z_)  # noqa: E731
    monkeypatch.setattr(sf, "_abox", lambda *a, **k: None)
    bars, hooped = _Lay(), _Lay()
    sf.railings(bars, d, z, P, bars=0.12, post_every=2.4)
    sf.railings(hooped, d, z, P, bars=0.12, post_every=2.4, hoops=0.45)
    assert hooped.faces > bars.faces


def test_masonry_shelter_is_a_point_item():
    assert sf.POINT.get("masonry_shelter") is sf.masonry_shelter


def test_bedstead_range_follows_its_switch():
    c = _course()["scenery"]
    ht = c["house_types"]
    on = house_types.zone_1930s(ht, (59228.0, "R"), {"bedstead_estate": True})
    off = house_types.zone_1930s(ht, (59228.0, "R"), {"bedstead_estate": False})
    assert on is not None and on.get("bay_gable") and on.get("semis_as") == "detached"
    assert off is None or off.get("walls") != on.get("walls")
    assert house_types._sw_on({"a": False}, {"switch": "!a"})
    assert not house_types._sw_on({"a": False}, {"switch": "a"})
    assert house_types._sw_on(None, {"switch": "a"})


def test_front_garden_runs_honour_switches():
    runs = _course()["scenery"]["front_garden_walls"]["runs"]
    sw = {r.get("switch") for r in runs if r.get("switch")}
    assert {"ballaugh_terrace_wall", "remodel_may_hill"} <= sw
    r = next(r for r in runs if r.get("switch") == "remodel_may_hill")
    assert fix_on({"remodel_may_hill": True}, r) and not fix_on({"remodel_may_hill": False}, r)


def test_pass_f_entries_use_atlas_looks_and_switches():
    cells = {n for cs in styles.ATLAS.values() for n, _ in cs}
    lm = _landmarks()
    items = lm["landmarks"] if isinstance(lm, dict) else lm
    names = {it.get("name"): it for it in items if isinstance(it, dict)}
    mh = names["May Hill, rendered terrace with front gables (right)"]
    bank = names["Kirk Michael, former bank (left, opposite the chapel), blocks"]
    old_bank = names["Kirk Michael, former bank (left, opposite the chapel)"]
    assert mh["switch"] == "remodel_may_hill" and bank["switch"] == "remodel_km_bank"
    assert old_bank["switch"] == "!remodel_km_bank"
    for it in (mh, bank):
        o = it["model_opts"]
        for bl in o["blocks"]:
            assert bl["roof"]["look"] in cells
            for f in (bl.get("faces") or {}).values():
                for op in f.get("openings") or []:
                    if "look" in op:
                        assert op["look"] in cells, op["look"]
            for ch in bl.get("chimneys") or []:
                assert ch["look"] in cells
        for bx in o.get("boxes") or []:
            assert bx["look"] in cells
    sc = SimpleNamespace(c={"remodel_km_bank": False})
    assert not landmarks.switched_on(sc, bank) and landmarks.switched_on(sc, old_bank)
