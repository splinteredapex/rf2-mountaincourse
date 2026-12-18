"""T-041 worn road paint: the texture macro, the per-stretch vertex wear and the data that drives it."""
import csv
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import markings  # noqa: E402
import texgen  # noqa: E402


def test_paint_wear_macro_darkens_and_tiles():
    m = texgen.macro_paint_wear((256, 256), (16.0, 16.0), np.random.default_rng(3), worn=0.1, worn_level=0.25)
    assert m.shape == (256, 256, 3)
    assert 0.6 < float(m.mean()) < 1.0                     # darker on average than the clean paint (1.0)
    assert float(np.quantile(m, 0.02)) < 0.5               # worn blotches reach well below the clean level
    assert "paint_wear" in texgen.MACRO
    y = texgen.macro_paint_wear((128, 128), (16.0, 16.0), np.random.default_rng(3), fade=0.5, fade_rgb=[1, 1, 2])
    assert y[..., 2].mean() > y[..., 0].mean()             # the yellow's fade lifts blue: paler, not greyer


def paint(worn_on=True):
    p = markings.Paint.__new__(markings.Paint)
    p.n = 100
    p.sc = SimpleNamespace(st=np.arange(100) * 2.0 + 1000.0, half=np.full(100, 3.6))
    cfg = yaml.safe_load((ROOT / "config/track.yaml").read_text(encoding="utf-8"))["markings"]
    cfg = dict(cfg, worn=dict(cfg["worn"], enabled=worn_on))
    p.c = {**markings.DEFAULTS, **cfg}
    p.stats = {}
    p.wear = np.full(100, 0.4) if worn_on else None
    return p


def test_wear_tint_off_and_on():
    assert paint(False).wear_tint("line_white", 10, 0.0) is None
    p = paint()
    assert p.wear_tint("line_black", 10, 0.0) is None      # only white and yellow paint wears
    t = p.wear_tint("line_white", 10, 0.0)
    dim = float(p.c["worn"]["dim"])
    assert all(dim * 0.9 <= c <= 1.0 for c in t)


def test_wheel_tracks_wear_more():
    p = paint()
    p.c["worn"] = dict(p.c["worn"], scatter=0.0)
    h = 3.6
    centre = p.wear_tint("line_white", 10, 0.0)[1]
    track = p.wear_tint("line_white", 10, (0.371 * 2 * h) - h)[1]   # a wheel track, u = 0.371
    assert track < centre


def test_paint_wear_data():
    rows = list(csv.DictReader((ROOT / "data/paint_wear.csv").open(encoding="utf-8")))
    assert rows
    prev = 0.0
    for r in rows:
        a, b, w = float(r["from_m"]), float(r["to_m"]), float(r["wear"])
        assert a == prev and b > a and 0.0 <= w <= 1.0
        assert r["basis"] in ("SEEN", "ESTIMATED")
        if r["basis"] == "SEEN":
            assert r["film"] and r["t_s"]
        prev = b
    assert prev >= 60700


def test_worn_macro_in_materials():
    mats = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))["materials"]
    for name in ("line_white", "line_yellow"):
        mw = mats[name]["macro_worn"]
        assert mw["gen"] == "paint_wear" and mw["keep_level"] is True
        assert mw["tile_m"] == mats[name]["macro"]["tile_m"]   # the same UV scale as the clean macro
