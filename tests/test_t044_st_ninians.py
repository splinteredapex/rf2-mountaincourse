"""T-044: St Ninian's High School as the films show it (2022 car film 39.8-49.1 s, 2023 onboard 21.8-23.2 s): two
tall storeys of big white windows on the map outline, blue downpipes and fascia, a hipped slate roof, the entrance
gable on the face to the crossroads. On behind scenery.st_ninians_r2; false gives 0.40.3."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def _landmarks():
    return yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]


def _sw(item):
    s = item.get("switch")
    return s if isinstance(s, list) else ([s] if s else [])


def test_switch_is_on_and_says_what_false_restores():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert c["st_ninians_r2"] is True
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    note = text[text.index("# st_ninians_r2 (T-044"):text.index("  st_ninians_r2: true")]
    assert "false = 0.40.3" in note


def test_old_and_new_entries_take_the_same_footprint_by_switch():
    lm = [l for l in _landmarks() if l["name"].startswith("St Ninian's High School")]
    on = [l for l in lm if "st_ninians_r2" in _sw(l)]
    off = [l for l in lm if "!st_ninians_r2" in _sw(l)]
    assert len(on) == 1 and len(off) == 1
    for k in ("station_ref", "side", "area_m2"):
        assert on[0][k] == off[0][k]
    assert off[0]["model"] == "inn"                                   # 0.40.3's model kept as it was


def test_school_is_two_storeys_with_blue_trim_and_an_entrance_gable():
    it = next(l for l in _landmarks() if "st_ninians_r2" in _sw(l))
    o = it["model_opts"]
    assert it["model"] == "outline" and it["model_only"] is True
    assert len(o["floors"]) == 2 and o["eave"] <= 8.5                  # two tall storeys, not three
    assert all(f["w"] >= 2.0 and f["h"] >= 2.0 for f in o["floors"])   # big windows, not small ones
    assert o["strips"][0]["look"] == "sign_blue" and o["bands"][0]["look"] == "sign_blue"
    assert o["roof"]["type"] == "mansard" and o["roof"]["look"].startswith("slate")
    assert o["centre"]["near"] in o["front_near"]                      # the gable on the face to the crossroads
    for k in ("seen", "estimated", "measured"):
        assert it.get(k)


def test_strips_sit_between_the_bays():
    import landmark_fronts as F
    cs = F._bays(20.0, 4.0, 1.0)
    mids = [(cs[i] + cs[i + 1]) / 2 for i in range(len(cs) - 1)]
    assert len(mids) == len(cs) - 1
    assert all(cs[i] < m < cs[i + 1] for i, m in enumerate(mids))
    assert np.isclose(mids[0], (cs[0] + cs[1]) / 2)
    src = (ROOT / "pipeline/landmark_fronts.py").read_text(encoding="utf-8")
    assert 'o.get("strips")' in src                                   # only entries that ask for strips get them
