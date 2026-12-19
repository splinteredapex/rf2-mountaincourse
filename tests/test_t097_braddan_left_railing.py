"""T-097 (19 Dec 2026): Braddan Bridge's left side as the 2023 onboard shows it (77.2-78.6 s): the white hooped railing
on a low parapet from the hoarding's end to the low rubble wall, then the stone parapet; scenery.braddan_left_railing."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import landmarks  # noqa: E402


def _styles():
    lm = yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]
    return [s for it in lm if it.get("type") == "map_bridges" for s in it.get("styles") or []]


def test_switch_on_and_the_style_wins_at_braddan():
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
    assert cfg["braddan_left_railing"] is True
    styles = _styles()
    first = next(s for s in styles if abs(float(s["station_ref"]) - 2670) <= float(s.get("within_m", 40)))
    assert "braddan_left_railing" in first["switch"] and "braddan_bridge_right_run" in first["switch"]
    # with the switch off the T-087 style (right run only) is next in reach
    rest = [s for s in styles if s is not first and abs(float(s["station_ref"]) - 2670) <= float(s.get("within_m", 40))]
    assert rest and rest[0]["switch"] == "braddan_bridge_right_run" and set(rest[0]["runs"]) == {"R"}
    assert first["runs"]["R"] == rest[0]["runs"]["R"], "the right parapet is the same either way"


def test_left_pieces_railing_then_parapet():
    first = next(s for s in _styles() if "braddan_left_railing" in (s.get("switch") or []))
    pieces = landmarks.bridge_run_pieces(first["runs"]["L"])
    (r0, ov0), (r1, ov1) = pieces
    # SEEN 2023 onboard 77.2 s: the railing starts where the Metzeler hoarding ends; 78.6 s: the low rubble wall
    assert 2640 <= r0[0] <= 2646 and 2660 <= r0[1] <= 2666 and r1[0] == r0[1]
    assert ov0["railings"] == "steel_white" and ov0["hoops_m"] > 0 and ov0["bars_m"] > 0
    assert ov0["height_m"] <= 0.5 and ov0["piers"] is False and ov0["adverts"] is False, "a low parapet, no piers or boards"
    assert ov1 == {}, "the stone parapet beyond is the default"


def test_pieces_keep_the_old_run_forms():
    assert landmarks.bridge_run_pieces(None) == [(None, {})]
    assert landmarks.bridge_run_pieces([2671, 2702]) == [([2671, 2702], {})]
    assert landmarks.bridge_run_pieces([{"from_m": 1, "to_m": 2, "look": "x"}]) == [([1, 2], {"look": "x"})]
