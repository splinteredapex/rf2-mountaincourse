"""Bray Hill's 1930s houses (house_types.semi_1930s) and vertical-bar railings (street_furniture.railings bars), 14 Dec."""
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import house_types  # noqa: E402
import street_furniture as sf  # noqa: E402

Z = {"enabled": True, "ranges": [[420, 1240]], "walls": {"pebbledash_buff": 1.0}, "roofs": {"tile_brown": 1.0},
     "max_storeys": 2, "bay_depth_m": 0.9, "apron_share": 0.0, "apron_look": "tile_brown",
     "types": [{"station_m": 900, "side": "L", "tol_m": 8, "max_edge_m": 12, "type": "bungalow", "wall": "render_cream", "roof": "tile_brown"}]}


def test_zone_only_in_range_and_off_switch():
    assert house_types.zone_1930s({"semi_1930s": Z}, (700.0, "L")) is Z
    assert house_types.zone_1930s({"semi_1930s": Z}, (1500.0, "L")) is None
    assert house_types.zone_1930s({"semi_1930s": dict(Z, enabled=False)}, (700.0, "L")) is None
    assert house_types.zone_1930s({}, (700.0, "L")) is None


def test_rule_house_takes_street_palette_and_tile():
    st_ = {"wall": "pastel_green", "roof": "slate_blue", "storeys": 3, "source": "map:class=house", "roof_shape": "gabled"}
    typ, ex = house_types.apply_1930s(Z, st_, None, "semi_half", (714.0, "L"), box(0, 0, 8, 8), {})
    assert typ == "semi_half" and ex["bay_depth"] == 0.9 and ex["apron"] is None
    assert st_["wall"] == "pebbledash_buff" and st_["roof"] == "tile_brown" and st_["storeys"] == 2
    assert st_["roof_shape"] == "hipped"


def test_film_slate_kept_and_pebbledash_brown():
    row = {"notes": "2-storey pebble-dash/brick semis, slate roofs, bay windows"}
    st_ = {"wall": "pebbledash_grey", "roof": "slate_grey", "storeys": 2, "source": "film:video_2023", "roof_shape": "gabled"}
    house_types.apply_1930s(Z, st_, row, "semi", (700.0, "L"), box(0, 0, 8, 8), {})
    assert st_["wall"] == "pebbledash_buff" and st_["roof"] == "slate_grey"


def test_type_override_and_villa():
    st_ = {"wall": "render_cream", "roof": "slate_dark", "storeys": 2, "source": "film:video_2023", "roof_shape": "gabled"}
    typ, _ = house_types.apply_1930s(Z, st_, {"notes": "2-storey brown pebble-dash house"}, "villa", (905.0, "L"),
                                     box(0, 0, 11, 8), {})
    assert typ == "bungalow" and st_["storeys"] == 1.0 and st_["roof"] == "tile_brown"
    typ, ex = house_types.apply_1930s(Z, dict(st_), {"notes": "grey stone Victorian villa"}, "villa", (980.0, "L"),
                                      box(0, 0, 11, 8), {})
    assert typ == "villa" and ex is None


class Lay:
    def __init__(self):
        self.faces = 0

    def look(self, *a, **k):
        self.faces += 1


def test_railing_bars_add_uprights(monkeypatch):
    d = np.array([[0.0, 0.0], [6.0, 0.0]])
    z = np.zeros(2)
    P = lambda x, y, z_: (x, y, z_)  # noqa: E731
    plain, barred = Lay(), Lay()
    monkeypatch.setattr(sf, "_abox", lambda *a, **k: None)
    sf.railings(plain, d, z, P)
    sf.railings(barred, d, z, P, bars=0.12, post_every=2.4)
    assert plain.faces == 4                        # two rails, two faces each
    assert barred.faces == 4 + 2 * 50              # two rails and 50 bars of two faces
