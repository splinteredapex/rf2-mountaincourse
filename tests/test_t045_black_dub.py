"""T-045: the Black Dub as the films show it (Chris, 18 Dec 2026: "Still no branding at Black Dub building in Glen
Helen"): a white two-storey house facing the approach with its black name board, behind scenery.black_dub_house."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _landmarks():
    return yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]


def test_switch_is_on_and_off_restores_the_grey_blocks():
    c = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert c["black_dub_house"] is True
    lm = [l for l in _landmarks() if "Black Dub" in l["name"]]
    sw = [l.get("switch") if isinstance(l.get("switch"), list) else [l.get("switch")] for l in lm]
    new = [l for l, s in zip(lm, sw) if "black_dub_house" in s]
    old = [l for l, s in zip(lm, sw) if "!black_dub_house" in s]
    # T-094: the sheeted building has two entries, either side of scenery.black_dub_sheeted
    assert len(new) == 5 and len(old) == 1 and len(lm) == 6        # nothing at the Black Dub outside the switch
    fix = [f for f in c["survey_edge_fixes"] if f.get("switch") == "black_dub_house"]
    assert len(fix) == 1 and fix[0]["side"] == "R" and fix[0]["value"] == "open_grass"


def test_house_faces_the_approach_and_carries_the_name_board():
    house = next(l for l in _landmarks() if l["name"].startswith("The Black Dub, house"))
    assert house["model"] == "blocks" and house["side"] == "R"
    b0, b1 = house["model_opts"]["blocks"]
    assert b0["eave"] > b1["eave"] + 1.0                           # two storeys, then the long low building
    assert b0["roof"]["ridge"] == "v" and b1["roof"]["ridge"] == "u"
    signs = b0["faces"]["start"]["signs"]                          # start = the face the riders see first
    assert signs[0]["image"] == "black_dub_name"
    assert "faces" not in b1                                       # blank wall to the road (2022 car film 883-885 s)
    panels = yaml.safe_load((ROOT / "config/branding.yaml").read_text(encoding="utf-8"))["panels"]
    assert any(i.get("text") == "theblackdub" for i in panels["black_dub_name"]["items"])
    assert (ROOT / "assets/branding/panels/black_dub_name.png").exists()
