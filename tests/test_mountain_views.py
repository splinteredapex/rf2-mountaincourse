"""T-029 (distant views from the Mountain) and T-039 (moor plants popping in), 17 Dec 2026: the moor's measured
pattern (pipeline/moortint.py), the moor ground back on the legacy shader, the moor plants' draw distances and far
level, and the pop-in check (tools/popin_check.py)."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import fieldtint  # noqa: E402
import moortint  # noqa: E402
import materials_json  # noqa: E402
import textures  # noqa: E402
import vcol  # noqa: E402
import popin_check  # noqa: E402

MAT = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
TRACK = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))
MOOR_KINDS = ("MoorCover", "MoorMid", "MoorTall", "MoorFringe")

# BNG points on the open moor, well away from the road: Snaefell's west flank (pale moor grass from orbit) and the
# heather block on Slieau Ouyr's west side, east of the Bungalow road (dark brown-purple from orbit)
SNAEFELL_WEST = (238800.0, 488300.0)
HEATHER_EAST = (242700.0, 487300.0)


def _with_origin(fn):
    old = fieldtint.ORIGIN[0]
    fieldtint.ORIGIN[0] = (0.0, 0.0)
    try:
        return fn()
    finally:
        fieldtint.ORIGIN[0] = old


def test_switches_on_by_default():
    assert MAT["moor_measured"]["enabled"] is True
    assert set(MAT["moor_measured"]["materials"]) == {"scrub", "moor_grass"}
    # T-077 (18 Dec): off, the moor ground drew dark and flat on legacy in 0.39.1; IBL now draws vertex colour (T-053)
    assert MAT["pbr"]["scenery"]["moor_ground_legacy"]["enabled"] is False


def test_reference_is_moorland_olive():
    ref = moortint.reference() * 255
    assert 80 < ref[0] < 140 and 80 < ref[1] < 140 and 55 < ref[2] < 115
    assert ref[2] < ref[1]                       # yellow-green to straw, never blue


def test_weight_eases_in_away_from_the_road():
    _, P, S = moortint._road()
    p = P[np.argmin(np.abs(S - 48347))]
    w = moortint.weight(np.array([p[0], p[0] + 2000.0]), np.array([p[1], p[1]]))
    assert w[0] == 0.0 and w[1] == 1.0


def test_tint_only_for_listed_materials_and_with_an_origin():
    pts = np.array([SNAEFELL_WEST])
    assert _with_origin(lambda: moortint.tint("field", pts)) is None
    old = fieldtint.ORIGIN[0]
    fieldtint.ORIGIN[0] = None
    try:
        assert moortint.tint("scrub", pts) is None
    finally:
        fieldtint.ORIGIN[0] = old


def test_heather_block_darker_than_pale_grass():
    m = _with_origin(lambda: moortint.tint("scrub", np.array([SNAEFELL_WEST, HEATHER_EAST])))
    lum = m @ np.array([0.2126, 0.7152, 0.0722])
    assert lum[1] < lum[0] - 0.08, m


def test_measured_pattern_has_contrast_but_keeps_the_mean():
    gx, gy = np.meshgrid(np.arange(236000, 245000, 60.0), np.arange(482000, 492000, 60.0))
    pts = np.c_[gx.ravel(), gy.ravel()]
    m = _with_origin(lambda: moortint.tint("scrub", pts))
    lum = m @ np.array([0.2126, 0.7152, 0.0722])
    assert 0.9 < np.median(lum) < 1.1
    assert np.percentile(lum, 90) - np.percentile(lum, 10) > 0.12


def test_vcol_moor_takes_the_measured_pattern():
    def run():
        pts = np.array([SNAEFELL_WEST, HEATHER_EAST])
        on = vcol.colours("scrub", pts)
        return on
    c = _with_origin(run)
    assert c is not None and c.shape == (2, 3)
    assert (c[1] @ [0.2126, 0.7152, 0.0722]) < (c[0] @ [0.2126, 0.7152, 0.0722])


def test_moor_ground_on_ibl_with_vertex_colour():
    """T-077: scrub, moor_grass and moor_verge on IBL again, drawing their vertex colour (AlbedoMultiply, validated in
    0.39.1 by T-053), so moor_measured's pattern still shows; the switch still puts them back on legacy."""
    PS = MAT["pbr"]["scenery"]
    sel = textures.scenery_pbr_selection(MAT["pbr"])
    for m in ("scrub", "moor_grass", "moor_verge", "moor_bank"):
        assert m in sel
    for m in ("scrub", "moor_grass", "moor_verge"):
        assert textures.scenery_vertex_colour_on(m, MAT["materials"].get(m), sel[m], PS)
        assert materials_json.vcol_flag(True, PS, sel[m]) == "AlbedoMultiply"
        assert m not in textures.vertex_colour_ignored(MAT)
    on = dict(MAT["pbr"], scenery=dict(PS, moor_ground_legacy={"enabled": True, "materials": ["scrub", "moor_grass"]}))
    sel_on = textures.scenery_pbr_selection(on)
    assert "scrub" not in sel_on and "moor_grass" not in sel_on and "moor_verge" in sel_on


def test_no_moor_plant_switches_in_nearer_than_300_m():
    perf = TRACK["performance"]
    for k in MOOR_KINDS:
        d = float(perf["draw_m"][k]) * (1 - float(perf["draw_jitter"].get(k, 0.0)))
        assert d >= 300.0, (k, d)


def test_moor_plants_have_a_far_level():
    kinds = TRACK["performance"]["lod"]["kinds"]
    for k in ("MoorCover", "MoorMid", "MoorTall"):
        assert k in kinds and float(kinds[k]["switch_m"]) < float(TRACK["performance"]["draw_m"][k])


def test_popin_check_reads_two_level_instances():
    scn = ("Instance=MoorCover_001a_veg_moor\n{\n  VisGroups=(34)\n  ObjectLodding=True\n"
           "  MeshFile=MoorCover_001a_veg_moor.gmt CollTarget=False HATTarget=False LODIn=(0.0) LODOut=(90.0)\n"
           "  MeshFile=MoorCover_001a_veg_moor_LOD1.gmt CollTarget=False HATTarget=False LODIn=(90.0) LODOut=(410.0)\n}\n\n"
           "Instance=MoorTall_002b_veg_moor\n{\n  MeshFile=MoorTall_002b_veg_moor.gmt LODIn=(0.0) LODOut=(250.0)\n}\n")
    inst = popin_check.instances(scn)
    assert inst["MoorCover_001a_veg_moor"] == (410.0, 90.0)
    assert inst["MoorTall_002b_veg_moor"] == (250.0, None)


def test_film_tone_warms_the_moor_and_switches_off():
    """film_tone (ESTIMATED from the ten sheets) makes the moor ground warmer (red up against green), and is None for
    a material not listed or with moor_measured off."""
    for m in ("scrub", "moor_grass"):
        t = moortint.film_tone(m)
        assert t is not None and t[0] > t[1] >= t[2]
    assert moortint.film_tone("field") is None
    assert moortint.film_tone("moor_verge") is None      # T-052: the verge keeps its own green (review-v0.37.0)
    old = moortint.settings
    try:
        moortint.settings = lambda: {**old(), "enabled": False}
        assert moortint.film_tone("scrub") is None
    finally:
        moortint.settings = old


def test_film_tone_is_halved_near_the_road():
    """T-052 film_tone_near: on the centre line the warming is film_tone_near of itself; far out it is whole."""
    import numpy as np
    k = float(MAT["moor_measured"]["film_tone_near"])
    assert 0 < k < 1
    full = np.asarray(moortint.film_tone("scrub"), float)
    near_far = np.array([[0.0, 0.0], [5000.0, 5000.0]])
    w = moortint.weight(*near_far.T)
    t = _with_origin(lambda: moortint.film_tone("scrub", near_far))
    assert t.shape == (2, 3)
    for i in range(2):
        share = k + (1 - k) * float(np.asarray(w).reshape(-1)[i])
        assert np.allclose(t[i], 1 + (full - 1) * share)


def test_main_does_not_shadow_a_module_function():
    """0.40.0: main() bound a local called `reach` (the ground_reach result) below its call of the function reach(),
    which made every scene-file build stop with UnboundLocalError. No local of main may carry a module function's name."""
    import ast
    import inspect
    import rf2_files
    tree = ast.parse(inspect.getsource(rf2_files))
    funcs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    stored = {n.id for n in ast.walk(main) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    assert not (stored & funcs), stored & funcs
