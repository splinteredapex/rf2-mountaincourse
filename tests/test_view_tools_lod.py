"""tools/alpha_cost.py and tools/view_budget.py count two-level kinds as the .scn draws them, Crowds included (15 Dec)."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "pipeline"))
import alpha_cost  # noqa: E402
import view_budget  # noqa: E402
import life3d  # noqa: E402


def test_alpha_cost_knows_the_crowds_level():
    k = alpha_cost.lod_kinds_of({"enabled": True, "kinds": {"Walls": {"switch_m": 250}}})
    assert "Walls" in k
    assert ("Crowds" in k) == (life3d.on("people") or life3d.on("marshals"))
    assert alpha_cost.lod_kinds_of({"enabled": False}) == {}


def test_view_budget_draws_one_level_at_a_time():
    cfg = {"performance": {"lod": {"enabled": True, "kinds": {"Walls": {"switch_m": 100}}}}}
    objs = [("Walls", np.zeros(3), 5.0, 1000, "Walls_001"), ("Walls", np.zeros(3), 6.0, 100, "Walls_001_LOD1"),
            ("Trees", np.zeros(3), 4.0, 50, "Trees_001")]
    C = np.array([o[1] for o in objs])
    R = np.array([o[2] for o in objs])
    D = np.array([1500.0 + 5, 1500.0 + 6, 2200.0 + 4])
    Din, ref = view_budget.lod_ranges(objs, cfg, {"Walls": 1500, "Trees": 2200}, C, R, D)
    assert D[0] == 105 and Din[0] == 0             # LOD0 to the switch + its radius
    assert Din[1] == 105 and D[1] == 1505 and ref[1] == 0   # LOD1 from there, measured from LOD0's centre
    assert D[2] == 2204 and Din[2] == 0
