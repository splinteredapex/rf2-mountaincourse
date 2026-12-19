"""T-013 cuttings: Kate's Cottage outcrops (scenery.cutting_outcrops) and Laurel Bank's film face (laurel_bank_face)."""
import csv
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import cuttings  # noqa: E402
import verdure  # noqa: E402
from scenery import switch_on  # noqa: E402

CFG = yaml.safe_load((ROOT / "config/course.yaml").read_text(encoding="utf-8"))["scenery"]
ROWS = list(csv.DictReader((ROOT / "data/edge_heights_film.csv").open(encoding="utf-8")))


def test_switches_on_and_off():
    assert CFG["cutting_outcrops"]["enabled"] is True
    assert CFG["laurel_bank_face"] is True
    assert cuttings.settings({"cutting_outcrops": {"enabled": False}}) is None
    assert cuttings.settings({}) is None


def test_outcrops_in_patches_with_a_broken_top():
    c_ = cuttings.settings(CFG)
    s = np.arange(53640.0, 53790.0, 2.0)
    rock_a = np.ones(len(s), bool)
    fr, rock = cuttings.outcrops(c_, s, 1.0, rock_a)
    share = rock.mean()
    assert 0.15 < share < 0.6                       # outcrops, not the whole run (0.40.3: all of it)
    assert (fr[~rock] == 0.12).all()                # the grown face down to the verge between them
    assert fr.max() <= 0.65 and fr.min() >= 0.12    # never higher than the old band's top
    top = fr[rock]
    assert np.ptp(top) > 0.1                        # the top wanders, no straight line
    again = cuttings.outcrops(c_, s, 1.0, rock_a)
    assert np.array_equal(again[0], fr)             # stable build to build


def test_outcrops_only_where_the_film_says_cutting():
    c_ = cuttings.settings(CFG)
    s = np.arange(0.0, 100.0, 2.0)
    rock_a = s < 40
    fr, rock = cuttings.outcrops(c_, s, -1.0, rock_a)
    assert not rock[~rock_a].any()
    assert (fr[~rock_a] == 0.12).all()


def test_laurel_bank_row():
    r = [r for r in ROWS if r["switch"] == "laurel_bank_face"]
    assert len(r) == 1
    r = r[0]
    assert (r["from_m"], r["to_m"], r["side"], r["value"]) == ("13700", "13760", "L", "sod_bank")
    assert 3.0 <= float(r["height_m"]) <= 5.0
    assert r["setback"] == "1"                      # the foot stays where the winning 2023 row put it
    assert r["look"] == "basis"
    tr = verdure.decode(verdure.traits(r["value"], r["basis"]))
    assert tr["rock"] == "k" and tr["canopy"]       # moss over rock under the trees, no coursed stone face
    assert tr["face"] != "s"
    assert switch_on(CFG, r["switch"])
    assert not switch_on({**CFG, "laurel_bank_face": False}, r["switch"])


def test_kates_reading_recorded_not_drawn():
    r = [r for r in ROWS if r["from_m"] == "53672" and r["side"] == "L"]
    assert len(r) == 1 and r[0]["enabled"] == "false" and r[0]["value"] == "rock_cutting"
