"""Manx flags (pipeline/flags.py, 14 Dec 2026): the Commons raster, the two-sided Manx cell, the drape and the survey."""
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import flags  # noqa: E402

ON = {"manx_svg": True, "back_clockwise": True, "heading": True, "drape": True, "droop_deg": [20, 20],
      "wind": {"enabled": True, "to_deg": 45, "jitter_deg": 0}, "poles": {"enabled": True, "garden": {"flag_m": 1.8}},
      "cloth_segments": 8, "cloth_rows": 3}


class Mesh:
    def __init__(self):
        self.faces = []

    def face(self, pts, n, uv, col=None):
        self.faces.append((pts, n, uv))


def test_manx_raster_is_the_flag():
    img = flags.manx_image(512, 256)
    assert img is not None and img.shape == (256, 512, 3)
    red = img[5, 5]                                       # the field: #CF142B
    assert np.allclose(red, np.array([0xCF, 0x14, 0x2B]) / 255, atol=0.02)
    gold = (img[..., 0] > 0.9) & (img[..., 1] > 0.8) & (img[..., 2] < 0.25)
    assert gold.sum() > 50                                # spurs, garters, knee pieces


def test_cells_and_back_face():
    us = {flags.cell_uv(n) for n in flags.NAMES}
    assert len(us) == len(flags.NAMES) == flags.COLS * flags.ROWS
    assert flags.back_name("flag_manx", ON) == "flag_manx_back"
    assert flags.back_name("flag_manx", {**ON, "back_clockwise": False}) == "flag_manx"
    assert flags.back_name("flag_union", ON) == "flag_union"
    d, b = flags.design("flag_manx", S=1, c=ON), flags.design("flag_manx_back", S=1, c=ON)
    hw = int(round(d.shape[1] * 0.03)) + 2                # the heading tape stays at the hoist on both
    assert np.allclose(b[:, hw:-hw], d[:, ::-1][:, hw:-hw])
    assert np.allclose(d[:, 1], [0.90, 0.89, 0.85])


def test_flag_mesh_two_sided_downwind_and_drooping():
    m = Mesh()
    n = flags.flag_mesh(m, lambda x, y, z: (x, y, z), (0.0, 0.0, 6.0), (1.0, 0.0), "flag_manx",
                        np.random.default_rng(0), ON, scale=1.2)
    assert n == 2 * 8 * 3 == len(m.faces)
    pts = np.array([p for f in m.faces for p in f[0]])
    assert pts[:, 2].max() <= 6.0 + 1e-6                  # hangs from the hoist top
    fly = pts[np.argmax(pts[:, 0])]
    assert fly[2] < 6.0 - 0.3                             # the fly end droops
    assert abs(np.mean(pts[:, 1])) < 0.3                  # flies along the given heading
    front, back = m.faces[0][2], m.faces[1][2]
    assert front != back                                  # the back shows the Manx back cell
    d = flags.heading_dir(np.random.default_rng(0), ON)
    assert np.allclose(d, [np.sqrt(0.5), np.sqrt(0.5)])


def test_switches_off_keep_022():
    off = {"cloth_segments": 6, "cloth_rows": 2}
    m = Mesh()
    rr = np.random.default_rng(3)
    flags.flag_mesh(m, lambda x, y, z: (x, y, z), (0.0, 0.0, 5.0), (0.0, 1.0), "flag_manx", rr, off)
    assert len(m.faces) == 2 * 6 * 2
    assert m.faces[0][2] == m.faces[1][2]
    assert rr.random() == np.random.default_rng(3).random()   # no rng drawn with drape off


def test_survey_rows():
    rows = list(csv.DictReader(open(ROOT / "data/flags.csv", encoding="utf-8")))
    assert rows
    for r in rows:
        for d in filter(None, r["design"].split(";")):
            assert d in flags.FLYING, d
        assert r["mount"] in ("garden", "spectator", "bracket", "none")
        assert r["design_basis"] in ("", "SEEN", "ESTIMATED") and r["mount_basis"] in ("SEEN", "ESTIMATED")
