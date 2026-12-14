"""The moor ground's colour map stays olive (14 Dec, moor colour pass; docs/scenery.md "Moor colour").

b_scrub is the moor mosaic divided by its own mean per channel and multiplied by the material colour, so a colour whose
blue is high against green turns the mosaic's straw, heather and peat pink and lilac (moor_olive [112, 104, 101]: 67 %
of the texels red, pink or lilac). This checks the colour the build uses on a small copy of the mosaic."""
import colorsys
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import texbudget  # noqa: E402
import texgen  # noqa: E402


def _pink_share(colour):
    rng = np.random.default_rng(sum(map(ord, "scrub")) * 104729)
    m = texgen.macro_moor_mosaic((256, 256), (64.0, 64.0), rng, contrast=0.75, drift_tone=0.4)
    b = np.clip(m / m.reshape(-1, 3).mean(0) * np.asarray(colour, float) / 255.0, 0, 1).reshape(-1, 3)[::7]
    h = np.array([colorsys.rgb_to_hsv(*p)[0] * 360 for p in b])
    return float(((h < 35) | (h > 300)).mean())


def test_moor_colour_keeps_the_mosaic_olive():
    mats = texbudget.load()["materials"]
    colours = {k: mats[k]["colour"] for k in ("scrub", "moor_grass", "moor_bank", "moor_verge")}
    assert len({tuple(c) for c in colours.values()}) == 1, f"the moor materials share scrub's maps: {colours}"
    assert _pink_share(colours["scrub"]) < 0.2


def test_old_moor_olive_colour_was_pink():
    assert _pink_share([112, 104, 101]) > 0.4
