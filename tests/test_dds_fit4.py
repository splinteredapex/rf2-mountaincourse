"""Block-compressed maps keep a top level in multiples of 4 (Direct3D 11 refuses others; pre-flight 15 Dec:
c_ad_banner_print.dds was 2048 x 410)."""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import textures  # noqa: E402


def _dims(p):
    h, w = struct.unpack("<II", p.read_bytes()[12:20])
    return w, h


def test_odd_height_is_fitted(tmp_path, monkeypatch):
    monkeypatch.setattr(textures, "BC_FIT4", True)
    monkeypatch.setattr(textures, "BC_POW2", False)
    p = tmp_path / "a.dds"
    textures.write_dds(p, np.full((410, 64, 4), 0.5))
    assert _dims(p) == (64, 412)
    textures.write_dds(p, np.full((30, 18, 3), 0.25))
    assert _dims(p) == (20, 32)


def test_multiple_of_4_unchanged(tmp_path, monkeypatch):
    monkeypatch.setattr(textures, "BC_FIT4", True)
    monkeypatch.setattr(textures, "BC_POW2", False)
    p = tmp_path / "b.dds"
    a = np.random.default_rng(1).random((64, 128, 3))
    textures.write_dds(p, a)
    q = tmp_path / "c.dds"
    monkeypatch.setattr(textures, "BC_FIT4", False)
    textures.write_dds(q, a)
    assert p.read_bytes() == q.read_bytes()


def test_switch_off_keeps_old_size(tmp_path, monkeypatch):
    monkeypatch.setattr(textures, "BC_FIT4", False)
    p = tmp_path / "d.dds"
    textures.write_dds(p, np.full((410, 64, 4), 0.5))
    assert _dims(p) == (64, 410)


def test_banner_print_size_fits(tmp_path, monkeypatch):
    monkeypatch.setattr(textures, "BC_FIT4", True)
    monkeypatch.setattr(textures, "BC_POW2", False)
    import adverts
    monkeypatch.setattr(adverts, "banner_print", lambda: {})
    out = {}

    def put(name, rgb, **kw):
        p = tmp_path / name
        textures.write_dds(p, rgb)
        out[name] = _dims(p)
    textures.banner_print(put)
    w, h = out["c_ad_banner_print.dds"]
    assert w % 4 == 0 and h % 4 == 0


def test_pow2_fit(tmp_path, monkeypatch):
    import numpy as np
    monkeypatch.setattr(textures, "BC_FIT4", True)
    monkeypatch.setattr(textures, "BC_POW2", True)
    a = textures._fit4(np.zeros((410, 2048, 4)))
    assert a.shape[:2] == (512, 2048)
    assert textures._fit4(np.zeros((256, 64, 3))).shape[:2] == (256, 64)
