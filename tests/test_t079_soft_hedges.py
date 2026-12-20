"""T-079: hedge leaves give (Chris, 18 Dec 2026, drive of 0.39.1: "Hedge collisions are too strong"); the bank under a
hedge and every wall stay hard. config/surfaces.yaml soft_hedges; pipeline/tdf.py load_surfaces; pipeline/collision.py."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import collision  # noqa: E402
import project  # noqa: E402
import tdf  # noqa: E402

STOCK = """[FEEDBACK]
Legal=false Spring=7000 Damper=400 CollFrict=0.80 Sparks=0 Scraping=0 WallSkids=1
Materials=HayB

[FEEDBACK]
Legal=false Spring=0 Damper=0 CollFrict=0.18 Sparks=0 Scraping=1 Wallskids=1 Sound=solidwall
Materials=cem,wall,cmwl
"""


def test_hedge_leaves_have_their_own_soft_surface_and_banks_stay_in_wall():
    s = tdf.load_surfaces()
    # hedge_clipped: hedges round 5 (T-091), a clipped hedge's own material, the same leaves (tests/test_t091_round5.py)
    assert s["hedge"]["materials"] == ["hedge", "hedge_clipped"]
    assert "hedge" not in s["wall"]["materials"] and "hedge_clipped" not in s["wall"]["materials"]
    for hard in ("bank", "stone_wall", "wall_house", "coll_tree", "bld_wall"):
        assert hard in s["wall"]["materials"], f"{hard} must stay immovable"
    assert s["hedge"]["stock"] == "HayB" and s["hedge"]["set"]["Spring"] > 0 and s["hedge"]["set"]["Damper"] > 0


def test_switch_off_restores_the_hard_hedge(tmp_path):
    data = yaml.safe_load((ROOT / "config/surfaces.yaml").read_text(encoding="utf-8"))
    data["soft_hedges"]["enabled"] = False
    p = tmp_path / "surfaces.yaml"
    p.write_text(yaml.safe_dump(data), encoding="utf-8")
    s = tdf.load_surfaces(p)
    assert "hedge" in s["wall"]["materials"] and s["hedge"]["materials"] == []
    text, _ = tdf.build(STOCK, {k: s[k] for k in ("hedge", "wall")}, used={"hedge", "bank"})
    assert text.count("[FEEDBACK]") == 2 and "Materials=cem,wall,cmwl,bank,hedge" in text.replace("hedge,bank", "bank,hedge")


def test_tdf_writes_a_block_of_its_own_for_the_hedge():
    s = tdf.load_surfaces()
    text, notes = tdf.build(STOCK, {k: s[k] for k in ("hedge", "wall")}, used={"hedge", "bank", "stone_wall"})
    blocks = text.split("[FEEDBACK]")[1:]
    assert len(blocks) == 3
    assert "Materials=hedge\n" in blocks[0] and "Spring=7000" in blocks[0] and "Damper=400" in blocks[0]
    assert "Spring=0 Damper=0" in blocks[2] and "bank" in blocks[2] and "hedge" not in blocks[2].split("Materials=")[1]
    assert not [n for n in notes if "hedge" in n and "no " in n], notes


def _box(name, mat, x0, x1, y0, y1, h, base):
    """An OBJ box (east x, north y, up z written as `v x z -y`), faces numbered from `base` + 1."""
    pts = [(x, y, z) for z in (0.0, h) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    out = [f"o {name}"] + [f"v {x:.3f} {z:.3f} {-y:.3f}" for x, y, z in pts] + [f"usemtl {mat}"]
    for q in ((1, 2, 6, 5), (2, 3, 7, 6), (3, 4, 8, 7), (4, 1, 5, 8), (5, 6, 7, 8)):
        out.append("f " + " ".join(str(base + i) for i in q))
    return out, base + 8


def test_a_hedge_and_the_bank_beside_it_are_separate_collision_objects(tmp_path, monkeypatch):
    out = tmp_path / "build" / "lap"
    out.mkdir(parents=True)
    rows = ["station_m,x_east,y_north,z_up,heading_deg,height_asl_m,width_m"]
    rows += [f"{s},{s},0,0,90,0,6.0" for s in range(0, 61, 2)]
    (out / "centreline.csv").write_text("\n".join(rows) + "\n")
    lines, base = [], 0
    for name, mat, y0, y1, h in (("Hedges_001_hedge", "hedge", 4.2, 5.4, 1.8), ("Walls_001_bank", "bank", 4.0, 5.6, 0.8),
                                 ("Walls_001_stone_wall", "stone_wall", -5.0, -4.5, 1.1)):
        b, base = _box(name, mat, 10.0, 40.0, y0, y1, h, base)
        lines += b
    (out / "scenery_s01.obj").write_text("\n".join(lines) + "\n")
    read = project.read
    monkeypatch.setattr(project, "read", lambda config=None: (read(config)[0], ROOT, tmp_path))
    monkeypatch.setitem(collision.DEFAULTS, "trunks", False)
    monkeypatch.setattr(collision, "ground_band", lambda out_, f, base_, road, cl, c, mats: (0, base_))
    collision.main("lap")
    text = (out / "scenery_coll.obj").read_text()
    objs = {}
    for line in text.splitlines():
        if line.startswith("o "):
            cur = line[2:]
        elif line.startswith("usemtl"):
            objs[cur] = line.split()[1]
    assert objs == {"CollSolid_001_hedge": "hedge", "CollSolid_001_wall": objs.get("CollSolid_001_wall")}
    assert objs["CollSolid_001_wall"] in ("bank", "stone_wall")
    assert set((out / "collision_replaced.csv").read_text().split()[1:]) == {"Hedges_001_hedge", "Walls_001_bank",
                                                                             "Walls_001_stone_wall"}


def test_hedge_leaf_inset_draws_the_outline_in_and_never_loses_a_hedge():
    """0.40.0, with hedges round 3: the leaves' outline is drawn in by collision.hedge_leaf_inset_m, so a bush leaning
    0.35 m out does not bring the collision nearer the road; a thin hedge keeps its outline as drawn."""
    import shapely
    import collision
    wide = shapely.box(0, 0, 30, 1.6)                       # a hedge 1.6 m through, 30 m long
    thin = shapely.box(0, 10, 30, 10.5)                     # 0.5 m through: an inset of 0.3 would leave nothing
    out = collision.inset_outline(shapely.union_all([wide, thin]), 0.3)
    parts = sorted(out.geoms, key=lambda g: g.bounds[1])
    assert len(parts) == 2
    assert parts[0].bounds == (0.3, 0.3, 29.7, 1.3)         # road face 0.3 m further back
    assert parts[1].equals(thin)                            # kept as drawn
    assert collision.inset_outline(wide, 0.0).equals(wide)  # 0 = the rule of 0.39.1
    assert collision.DEFAULTS["hedge_leaf_inset_m"] == 0.0


def test_hedge_leaf_inset_is_on_in_the_config():
    import yaml
    from pathlib import Path
    c = yaml.safe_load((Path(__file__).resolve().parents[1] / "config/track.yaml").read_text(encoding="utf-8"))["collision"]
    assert 0.0 < float(c["hedge_leaf_inset_m"]) <= 0.4


def test_hedge_leaf_outline_is_coarser_than_a_wall_outline():
    """0.40.0: a bushy hedge face (2 m points in and out by 0.3 m) costs few collision faces at hedge_leaf_tol_m."""
    import numpy as np
    xs = np.arange(0, 41, 2.0)
    front = [(x, 0.3 * (k % 2)) for k, x in enumerate(xs)]            # the road face, a bush every other point
    v = np.array([(x, y, z) for z in (0.0, 1.8) for x, y in front + [(x, 1.6) for x in xs[::-1]]], float)
    n = len(front) * 2
    faces = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))]
    c = {**collision.DEFAULTS, "solid_close_m": 0.25}
    fine = collision.proxy(v, faces, c)
    coarse = collision.proxy(v, faces, c, tol=0.4)
    assert 0 < len(coarse) < 0.5 * len(fine)
