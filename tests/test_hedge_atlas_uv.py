"""Hedgerow plant cards keep their atlas UVs (review-v0.34.0: veg_hedge was missing from write_obj's keep list, so
every card took metre UVs and showed a 3 x 3 block of the 4 x 4 plant atlas: the dark squares on banks)."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))


def test_veg_hedge_keeps_atlas_uvs():
    import hedgerow
    src = (ROOT / "pipeline" / "scenery.py").read_text(encoding="utf-8")
    m = re.search(r"vt = mesh\.vt if base_mat in ATLAS or base_mat in \((.*?)\) or", src, re.S)
    assert m, "write_obj's atlas keep list not found"
    assert f'"{hedgerow.MAT}"' in m.group(1)
