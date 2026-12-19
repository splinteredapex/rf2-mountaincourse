"""T-103 (19 Dec 2026): Sulby crossroads (the Methodist church's spire and lancets, the corner house, the shop corner)
and the Bungalow's objects (tram-crossing signals, the tramway kept off T-110's pad, the board, the race pieces). The
switches are on, each with its old model kept behind "!key", and the new model pieces draw what they say."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import landmark_pubs as L  # noqa: E402
import street_furniture as sf  # noqa: E402

KEYS = ["sulby_methodist_t103", "sulby_corner_house_t103", "sulby_piers_t103", "bungalow_signals_t103",
        "bungalow_pads_t103", "race_runs_on_pads_t103"]


def scenery():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]


def landmarks():
    return yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]


def test_switches_on():
    sc = scenery()
    for k in KEYS:
        assert sc[k] is True, k


def test_church_old_and_new_behind_one_switch():
    lm = {e["name"]: e for e in landmarks()}
    assert lm["Sulby Methodist Church"]["switch"] == "!sulby_methodist_t103"
    new = lm["Sulby Methodist Church, T-103"]
    assert new["switch"] == "sulby_methodist_t103" and new["model"] == "blocks"
    tower = [b for b in new["model_opts"]["blocks"] if b.get("spire")] if "model_opts" in new else \
        [b for b in new["blocks"] if b.get("spire")]
    assert len(tower) == 1 and tower[0]["spire"]["sides"] == 8


def test_board_moves_with_switch():
    boards = [e for e in landmarks() if e["name"].startswith("Bungalow, railway board")]
    assert len(boards) == 2
    on = [b for b in boards if "bungalow_pads_t103" in b["switch"]][0]
    off = [b for b in boards if "!bungalow_pads_t103" in b["switch"]][0]
    assert on["beyond_edge_m"] + 3.6 >= 19.0 and off["beyond_edge_m"] == 9.0


class _Lay:
    def __init__(self):
        self.faces = []

    def look(self, kind, look, e, n, pts, nrm=None, corners=True):
        self.faces.append((kind, look, np.asarray(pts, float)))


class _F:
    def w(self, u, v):
        return np.array([u, v], float)


def test_spire_octagon_with_broaches():
    L._P[0] = lambda e, n, z: (e, n, z)
    lay = _Lay()
    L._spire(lay, _F(), {"rect": [2.6, 6.4, 0.0, 3.8], "spire": {"h": 6.5, "sides": 8, "over": 0.25}}, 12.0, (0, 0))
    assert len(lay.faces) == 12                                  # 8 sides, 4 broaches
    top = max(float(p[:, 2].max()) for _, _, p in lay.faces)
    assert abs(top - 18.5) < 1e-6
    assert all(k == "Roofs" for k, _, _ in lay.faces)


def test_signal_kinds_registered_and_on_pads():
    for k in ("lx_signal_stacked", "lx_signal_back_one"):
        assert k in sf.POINT and k in sf.OFFSET_M and k in sf.ON_PADS


def test_dressing_block_appended():
    d = yaml.safe_load((ROOT / "config/dressing.yaml").read_text(encoding="utf-8"))["race_day"]["bungalow_t103"]
    assert d["switch"] == "bungalow_pads_t103" and d["on_pads"] == "race_runs_on_pads_t103"
    assert d["run_setback"][0]["beyond_m"] >= 10.0


def test_tramway_clear_pads():
    tw = [e for e in landmarks() if e.get("type") == "tramway"][0]
    assert tw["clear_pads"]["switch"] == "bungalow_pads_t103"
