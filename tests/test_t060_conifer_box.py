"""T-060: the leaf-card boxes (data/atlas_trim.json) must hold the drawings the build draws, and a stale box stops the build.

0.38.0 shipped T-057's broader cypress (veg_crowns cell 13) cut to flat vertical sides: the drawing was widened from 0.62 to
0.82 of the cone's half-width, the box was not renewed, and textures.py only printed a WARNING."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))

import atlas_trim  # noqa: E402
import leafart  # noqa: E402
import trees  # noqa: E402

CONE_CELLS = sorted(i for (sp, _v), i in trees.CROWN_CELL.items() if trees.SPECIES[sp]["outline"] == "cone")


def _have():
    return json.loads((ROOT / "data/atlas_trim.json").read_text(encoding="utf-8"))["atlases"]


@pytest.fixture
def leaf_state():
    """Save and restore the drawing switches leaf_settings sets (module globals shared with the other tests)."""
    saved = (trees.LEAF_ART, trees.ATLAS_SCALE, leafart.FORM_V2[0], leafart.FORM_V3[0], leafart.CONIFER_V2[0],
             dict(leafart.CONIFER), dict(leafart.V2_FIX), leafart.OPEN[0], dict(leafart.OPEN_K))
    yield
    (trees.LEAF_ART, trees.ATLAS_SCALE, leafart.FORM_V2[0], leafart.FORM_V3[0], leafart.CONIFER_V2[0]) = saved[:5]
    leafart.CONIFER.clear(); leafart.CONIFER.update(saved[5])
    leafart.V2_FIX.clear(); leafart.V2_FIX.update(saved[6])
    leafart.OPEN[0] = saved[7]                                  # T-074 crown_open (leaf_settings sets it too)
    leafart.OPEN_K.clear(); leafart.OPEN_K.update(saved[8])


@pytest.mark.parametrize("conifer_form", [True, False])
def test_cone_drawings_lie_inside_their_card_boxes(tmp_path, leaf_state, conifer_form):
    """Every cone cell (the ones scenery.conifer_form redraws), drawn with the build's settings, on and off, lies inside its
    box and clear of its corner cuts. Renew with `python tools/atlas_trim.py --draw` when this fails."""
    if not leafart.have_photos():
        pytest.skip("leaf scans not on this machine: the drawings differ from the build's")
    import texbudget
    import textures
    cfg = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))
    cfg["scenery"]["conifer_form"]["enabled"] = conifer_form
    p = tmp_path / "course.yaml"
    p.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    textures.leaf_settings(texbudget.load()["settings"], p)
    al = trees.atlas("crowns", only=set(CONE_CELLS))[..., 3] * 255.0
    bad = atlas_trim.check_alpha("veg_crowns", al, _have()["veg_crowns"], cells=set(CONE_CELLS))
    assert not bad, "\n".join(bad)


def test_cypress_box_is_the_broad_drawing():
    """Cell 13 (leylandii) was [0.208, 0.0, 0.755, 1.0] for the 0.62 drawing; the 0.82 drawing reaches about 0.14-0.83."""
    fx0, _fy0, fx1, _fy1 = _have()["veg_crowns"]["cells"][str(trees.CROWN_CELL[("leylandii", 0)])]
    assert fx0 < 0.16 and fx1 > 0.81


def test_a_drawing_outside_its_box_is_a_fault():
    """check_alpha (shared by tools/atlas_trim.py --check and the build's stop in textures._trim_check) names the cell."""
    gx, gy = trees.CROWN_GX, trees.CROWN_GY
    n = 64
    al = np.zeros((gy * n, gx * n))
    al[10:60, 2 * n + 8:2 * n + 56] = 255.0                    # cell 2, nearly the whole width
    have = {"cells": {"2": [0.3, 0.0, 0.7, 1.0]}, "cuts": {}}
    bad = atlas_trim.check_alpha("veg_crowns", al, have)
    assert bad and bad[0].startswith("veg_crowns cell 2")
    have = {"cells": {"2": [0.0, 0.0, 1.0, 1.0]}, "cuts": {}}
    assert atlas_trim.check_alpha("veg_crowns", al, have) == []


def test_texture_build_stops_on_a_stale_box(monkeypatch, tmp_path):
    """textures._trim_check exits (it only warned before 0.38.0's flat-sided cypress)."""
    import textures
    gx, gy = trees.CROWN_GX, trees.CROWN_GY
    n = 64
    a = np.zeros((gy * n, gx * n, 4))
    a[10:60, 2 * n + 8:2 * n + 56, 3] = 1.0
    (tmp_path / "data").mkdir()
    for f in ("atlas_trim.json", "atlas_trim_open.json"):       # T-074: the file scenery.crown_open points at is checked
        (tmp_path / "data" / f).write_text(json.dumps(
            {"atlases": {"veg_crowns": {"cells": {"2": [0.3, 0.0, 0.7, 1.0]}, "cuts": {}}}}), encoding="utf-8")
    monkeypatch.setattr(textures, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "path", sys.path + [str(ROOT / "tools")])
    with pytest.raises(SystemExit):
        textures._trim_check("veg_crowns", a)
