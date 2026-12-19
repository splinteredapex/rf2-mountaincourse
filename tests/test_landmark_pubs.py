"""The pub remodels of 15 Dec 2026 (docs/landmarks/): the `remodel:` switch, the blocks builder's plan and faces, and
the lettering panels they name."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import landmark_pubs  # noqa: E402
import landmarks  # noqa: E402

NAMES = ["The Raven, Ballaugh", "Sulby Glen Hotel", "Ginger Hall", "Ginger Hall, stone wing before the hotel (right)", "Creg-ny-Baa"]


def _items():
    return {it["name"]: it for it in yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]}


def test_remodels_on_by_default_and_switchable():
    items = _items()
    for n in NAMES:
        it = items[n]
        assert it["remodel"].get("enabled", True) is True, n
        old_model = it.get("model")
        on = landmarks.apply_remodel(dict(it))
        assert on["model"] == "blocks" and on["model_only"] is True, n
        off = landmarks.apply_remodel({**it, "remodel": {**it["remodel"], "enabled": False}})
        assert off.get("model") == old_model, n                    # off = the 0.30 model


def test_lettering_panels_exist():
    br = yaml.safe_load((ROOT / "config/branding.yaml").read_text(encoding="utf-8"))["panels"]
    items = _items()
    used = set()
    for n in NAMES:
        for bl in items[n]["remodel"]["model_opts"].get("blocks") or []:
            for face in (bl.get("faces") or {}).values():
                used |= {s["image"] for s in face.get("signs") or [] if s.get("image")}
    assert used >= {"raven_west", "raven_front", "gh_front", "gh_hotel", "gh_restaurant", "gh_takeaway", "sulby_name"}
    for pid in used:
        assert pid in br, pid
        assert (ROOT / "assets/branding/panels" / f"{pid}.png").exists(), pid


class _F:
    """A frame with u east and v south (front facing north)."""
    T, OUT, u0, v0 = np.array([1.0, 0.0]), np.array([0.0, 1.0]), 0.0, 0.0

    def w(self, u, v):
        return landmark_pubs.Frame2.w(self, u, v)

    def local(self, p):
        return landmark_pubs.Frame2.local(self, p)


def test_plan_faces_and_cant():
    F = _F()
    W, _ = landmark_pubs._plan(F, {"rect": [0, 10, 0, 6], "cant": {"corner": "end_front", "m": 1.5}})
    assert len(W) == 5
    faces = landmark_pubs._faces(F, W)
    assert set(faces) == {"front", "back", "start", "end", "cant"}
    a, b, out, t = faces["front"]
    assert np.allclose(out, [0, 1])                                # the front faces the road (north here)
    mid = landmark_pubs._point(F, "front", a, b, 4.0)
    assert np.isclose(F.local(mid)[0], 4.0)                         # front positions are u
    a, b, out, t = faces["start"]
    assert np.allclose(out, [-1, 0])
    assert np.isclose(F.local(landmark_pubs._point(F, "start", a, b, 2.0))[1], 2.0)   # start positions are v
    a, b, out, t = faces["cant"]
    assert np.isclose(out @ np.array([1, 1]) / np.sqrt(2), 1.0)
