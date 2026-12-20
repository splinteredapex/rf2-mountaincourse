"""T-112 (19 Dec 2026): Bishopscourt, the house and estate at the roadside, 25,200-25,400 m (docs/landmarks/bishopscourt.md).

The former bishops' palace on the left 35 m back across its lawn (map footprint 591 m2 at 25,238-25,282 L), drawn as the
films show it: the pale grey castellated house with white sashes, the taller tower, the grey stone Gothic chapel at its far
end with a gable to the road (2025 360 lap 1,722-1,728 s; 2016 Higgins 573.9-574.2 s); the lawn before it kept open and
its specimen trees placed; the Bishopscourt Glen gate piers opposite at 25,367 R (2022 car film 1,470.8-1,471.8 s). Each
part behind its own switch, every one on; off restores lap 0.40.16."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import landmarks  # noqa: E402

LM = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
COURSE_TXT = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
SC = yaml.safe_load(COURSE_TXT)["scenery"]
KEYS = ["bishopscourt_t112", "bishopscourt_grounds_t112", "bishopscourt_glen_gate_t112"]


def _entry(name):
    return next(it for it in LM if it["name"] == name)


class _Sc:
    def __init__(self, **c):
        self.c = c


def test_switches_on_and_documented():
    for key in KEYS:
        assert SC[key] is True
        i = COURSE_TXT.index(f"  {key}: true")
        assert "false =" in COURSE_TXT[max(0, i - 700):i]


def test_old_entry_gives_way_to_the_remodel():
    old, new = _entry("Bishopscourt"), _entry("Bishopscourt, T-112")
    assert old["switch"] == "!bishopscourt_t112" and new["switch"] == "bishopscourt_t112"
    assert old["building"] == new["building"] == "Bishopscourt"
    on, off = _Sc(bishopscourt_t112=True), _Sc(bishopscourt_t112=False)
    assert landmarks.switched_on(on, new) and not landmarks.switched_on(on, old)
    assert landmarks.switched_on(off, old) and not landmarks.switched_on(off, new)


def test_house_blocks():
    it = _entry("Bishopscourt, T-112")
    assert it["model"] == "blocks" and it["model_only"] is True
    o = it["model_opts"]
    assert o["front_bearing_deg"] == 153.5                  # the outline's walls run 63.5 / 153.5 deg (map)
    bl = o["blocks"]
    house = [b for b in bl if b["look"] == "render_grey_beige"]
    chapel = [b for b in bl if b["look"] == "stone_manx"]
    assert len(house) == 4 and len(chapel) == 4
    eaves = {tuple(b["rect"]): b["eave"] for b in bl}
    tower = eaves[(13.7, 23.7, 3.5, 14.3)]
    assert tower == max(eaves.values()) and tower > eaves[(5.0, 13.7, 0.0, 15.0)]   # the tallest block, by the chapel
    for b in house[:3]:                                      # castellated parapets (published; scaffolded 2023-2025)
        assert b["roof"]["type"] == "flat" and "crenel" in b["roof"]["parapet"]
    for b in chapel:
        assert b["roof"]["look"] == "slate_dark" and b["roof"]["pitch"] >= 45
        assert all(r_ <= 39.7 for r_ in b["rect"][:2])       # inside the outline's u range
    gable = next(b for b in chapel if b["rect"][2] == 10.7)  # the transept's gable to the road, a tall two-light window
    assert gable["roof"]["ridge"] == "v"
    (win,) = gable["faces"]["front"]["openings"]
    assert win["kind"] == "lancet" and win["h"] >= 3.5
    assert len(o["boxes"]) >= 4                               # buttresses


def test_west_range_and_grounds():
    w = _entry("Bishopscourt, west range (T-112)")
    assert w["switch"] == "bishopscourt_t112" and w["side"] == "L" and w["area_m2"] == [550, 580]
    assert w["style"]["wall"] == "render_grey_beige" and w["style"]["roof"] == "slate_dark"
    t = _entry("Bishopscourt, specimen trees at the wall (T-112)")
    assert t["type"] == "tree" and t["switch"] == "bishopscourt_grounds_t112" and t["own_kind"] is True
    st = [r[0] for r in t["stations"]]
    assert st == sorted(st) and all(25200 <= s <= 25300 and r[1] == "L" and r[2] >= 2.0 for s, r in zip(st, t["stations"]))
    assert "copper_beech" in t["species"]
    c = _entry("Bishopscourt, lawn before the house kept open (T-112)")
    assert c["type"] == "clear" and c["switch"] == "bishopscourt_grounds_t112" and c["side"] == "L"
    assert c["from_edge_m"] >= 2.0 and c["to_edge_m"] <= 35.0   # the wall and the house's front (35 m) are not touched


def test_glen_gate_piers():
    g = _entry("Bishopscourt Glen, gate piers (T-112)")
    assert g["type"] == "gate" and g["switch"] == "bishopscourt_glen_gate_t112" and g["side"] == "R"
    assert 25360 <= g["station_ref"] <= 25372
    assert g["bellmouth"] is False and g["gate"] is False and g["finial"] is False
    assert g["plaque"]["look"] == "trim_black" and g["setback_m"] >= 1.0
    # the Milntown gate (T-047) keeps its bellmouth walls, leaves and finials: the new keys default to as before
    m = _entry("Milntown, estate gate")
    assert not {"bellmouth", "gate", "finial", "plaque"} & set(m)
    src = (ROOT / "pipeline/landmark_models.py").read_text(encoding="utf-8")
    for key in ('it.get("finial", True)', 'it.get("bellmouth", True)', 'it.get("gate", True)'):
        assert key in src
