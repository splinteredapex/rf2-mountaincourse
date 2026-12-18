"""T-038: a tree's shadow caster lies under its crown (scenery.tree_shade_sheet), so the crown does not shade its own cards."""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import scenery  # noqa: E402


class _Mesh:
    def __init__(self):
        self.faces = []

    def face(self, pts, nrm, uv=None, **kw):
        self.faces.append((np.array(pts, float), np.array(nrm, float)))


class _Lay:
    def __init__(self):
        self.m = defaultdict(_Mesh)

    def mesh(self, kind, mat, x, y):
        return self.m[kind]


def _hull(sheet, dapple=True):
    sc = scenery.Scenery.__new__(scenery.Scenery)
    sc.c = {"tree_shadow_m": 60.0, "near_trees": {"enabled": True, "dapple": {"enabled": dapple, "sides": 9}},
            "tree_shade_sheet": sheet}
    sc.pe, sc.pn = np.array([0.0, 100.0]), np.array([0.0, 0.0])
    sc._hull_kd, sc.stats = None, {}
    sc._prng = lambda *a: np.random.default_rng(3)
    lay = _Lay()
    P = lambda e, n, z: np.array([e, n, z])          # noqa: E731
    # a tree 8 m from the road: foot at 10 m, crown from 14 m to 22 m, 4 m radius
    sc._tree_hull(lay, 50.0, 8.0, 10.0, P, 50.0, 8.0, 14.0, 22.0, 4.0, 0.3)
    return lay, sc


@pytest.mark.parametrize("dapple", [True, False])
def test_sheets_lie_under_the_crown(dapple):
    lay, sc = _hull({"enabled": True, "below_m": 0.25, "gap_m": 0.25}, dapple)
    crown = lay.m["TreeDapple" if dapple else "TreeShadow"].faces
    crown = [f for f in crown if len(f[0]) == 3]                 # the trunk's faces are quads
    n = 9 if dapple else 6
    assert len(crown) == 2 * n and sc.stats["tree_shade_sheets"] == 1
    z = np.concatenate([f[0][:, 2] for f in crown])
    assert z.max() <= 14.0 - 0.25 + 1e-9 and z.min() >= 14.0 - 0.5 - 1e-9     # nothing inside the crown (14 to 22 m)
    # one sheet faces up and one down, as the blob's halves did: one of them casts whatever the shadow pass culls
    assert sum(f[1][2] > 0 for f in crown) == n and sum(f[1][2] < 0 for f in crown) == n
    # the same outline from above as the blob had: out to 0.75-1.05 of the crown's radius
    r = np.concatenate([np.hypot(f[0][:, 0] - 50.0, f[0][:, 1] - 8.0) for f in crown])
    assert 0.74 * 4.0 <= r.max() <= 1.06 * 4.0


def test_off_restores_the_blob():
    lay, sc = _hull({"enabled": False})
    crown = [f for f in lay.m["TreeDapple"].faces if len(f[0]) == 3]
    z = np.concatenate([f[0][:, 2] for f in crown])
    assert len(crown) == 18 and z.max() == 22.0 and z.min() == 14.0 and "tree_shade_sheets" not in sc.stats


def test_switch_is_on_and_says_what_false_restores():
    text = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    assert yaml.safe_load(text)["scenery"]["tree_shade_sheet"]["enabled"] is True
    assert "enabled: false = the 0.39.1 blobs" in text
