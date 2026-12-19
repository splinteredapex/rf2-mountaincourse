"""Mountain cut-bank scars and the toe (15 Dec, scenery.mountain_scars and scenery.mountain_toe): the data rows, the
switches (on; off = as 0.32.0), the patch placement, the earth material and grain, and the toe line."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import texbudget  # noqa: E402
import texgen  # noqa: E402
import scenery  # noqa: E402
from material_classes import edge_class  # noqa: E402


def _course():
    return yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))


def test_switches_on_by_default():
    sc = _course()["scenery"]
    assert sc["mountain_scars"]["enabled"] is True and sc["mountain_toe"]["enabled"] is True
    assert set(sc["mountain_scars"]["kinds"]) == {"pale", "red", "peat"}
    for t in sc["mountain_scars"]["kinds"].values():
        assert all(0.0 <= float(v) <= 1.0 for v in t)            # vertex tints never above white


def test_rows_are_marked_seen_or_estimated():
    rows = list(csv.DictReader((ROOT / "data/moor_scars.csv").open(encoding="utf-8")))
    assert len(rows) >= 10
    kinds = set(_course()["scenery"]["mountain_scars"]["kinds"])
    for r in rows:
        assert r["kind"] in kinds and r["band"] in ("face", "foot") and r["side"] in ("L", "R")
        assert float(r["from_m"]) < float(r["to_m"])
        assert 0.0 < float(r["share"]) <= 1.0 and 0.0 <= float(r["lo"]) < float(r["hi"]) <= 1.0
        assert r["basis"].startswith(("seen", "estimated")) and "estimated" in r["basis"], r
        assert r["source"]
    # the scars the notes put there (task: 44,336-44,629 L, 51,491-51,850 L, 53,524 L)
    have = [(float(r["from_m"]), float(r["to_m"])) for r in rows if r["side"] == "L"]
    for st in (44500, 44600, 51550, 51780, 53600):
        assert any(a <= st <= b for a, b in have), st


class _S:
    """Just enough of scenery.Scenery for the scar helpers."""
    _scar_cfg = scenery.Scenery._scar_cfg
    _scar_patches = scenery.Scenery._scar_patches
    _scar_profile = scenery.Scenery._scar_profile
    _scar_materials = scenery.Scenery._scar_materials
    _toe_light = scenery.Scenery._toe_light

    def __init__(self, scars, toe=None):
        self.c = {"mountain_scars": scars, "mountain_toe": toe}
        self.root = ROOT


def test_off_draws_nothing():
    s = _S({"enabled": False})
    lo, hi, kind = s._scar_profile(np.arange(44400.0, 44700.0, 2.0), 1.0)
    assert np.isnan(lo).all() and np.isnan(hi).all() and (kind < 0).all()
    assert s._scar_materials() == () and _S(False)._scar_cfg() is None
    assert _S({}, {"enabled": False})._toe_light() is None and _S({}, False)._toe_light() is None


def test_profile_on_the_seen_scar():
    cfg = dict(_course()["scenery"]["mountain_scars"])
    s = _S(cfg)
    st = np.arange(44480.0, 44540.0, 2.0)
    lo, hi, kind = s._scar_profile(st, 1.0)                     # left side
    mid = (st > 44502) & (st < 44520)
    assert (~np.isnan(lo[mid])).all() and (hi[mid] > lo[mid] + 0.2).all()
    assert (lo[mid] >= 0.02).all() and (hi[mid] <= 0.97).all()
    assert np.isnan(lo[st < 44494]).all()                       # nothing before the row
    lo_r, _, _ = s._scar_profile(st, -1.0)                      # right side: no rows there
    assert np.isnan(lo_r).all()
    # a foot row reaches down to the toe
    lo_f, hi_f, _ = s._scar_profile(np.arange(51770.0, 51792.0, 2.0), 1.0)
    assert (lo_f[~np.isnan(lo_f)] == 0.0).all() and np.nanmax(hi_f) > 0.1


def test_share_rows_cover_about_their_share():
    cfg = dict(_course()["scenery"]["mountain_scars"])
    s = _S(cfg)
    pats = [p for p in s._scar_patches() if p[0] == "L" and 44741 <= p[1] and p[2] <= 45490 and p[2] - p[1] < 17]
    cover = sum(b - a for _, a, b, *_ in pats) / (45490 - 44741)
    assert 0.03 < cover < 0.3                                    # share 0.12 drawn as patches


def test_material_grain_and_classes():
    cfg = texbudget.load()
    m = cfg["materials"]["moor_earth"]
    assert m["detail"] == "earth_face" and cfg["details"]["earth_face"]["luma_only"]
    assert "moor_value" not in m                                  # the moor's brightness switch is not touched
    g = texgen.earth_face((128, 128), (2, 2), np.random.default_rng(4))
    assert np.allclose(g["rgb"].reshape(-1, 3).mean(0), 1.0, atol=1e-6)
    L = g["rgb"] @ np.array([0.2126, 0.7152, 0.0722])
    assert 0.05 < L.std() < 0.35 and np.percentile(L, 1) > 0.4  # broken, no black joints
    PS = cfg["pbr"]["scenery"]
    assert "moor_earth" in PS["group_members"]["ground"]
    surf = yaml.safe_load((ROOT / "config/surfaces.yaml").read_text(encoding="utf-8"))
    assert any("moor_earth" in (v.get("materials") or []) for v in surf.values() if isinstance(v, dict)) or \
        "moor_earth" in (ROOT / "config/surfaces.yaml").read_text(encoding="utf-8")
    assert edge_class("Walls", "moor_earth") == ("bank", True)
    import normals
    assert normals.smooth_class("Walls", "moor_earth") == normals.smooth_class("Walls", "moor_bank")


def test_toe_settings():
    t = _course()["scenery"]["mountain_toe"]
    assert 0.8 <= float(t["face_foot"]) <= 1.0 and float(t["toe_line"]) >= 1.0 and t["ground"] is False
    assert "moor_bank" in t["materials"]
