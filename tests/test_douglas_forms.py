"""Douglas house forms 0.31.0 (house_types.semi_1930s.forms_v031): St Ninian's semis back, a 1960s-70s form, the switch."""
import sys
from pathlib import Path

from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import house_types  # noqa: E402

BASE = {"enabled": True, "walls": {"pebbledash_buff": 1.0}, "roofs": {"tile_brown": 1.0}, "max_storeys": 2,
        "bay_depth_m": 0.9, "apron_share": 0.0, "apron_look": "tile_brown",
        # 0.30.0: one range drew every house 400-720 R as detached
        "ranges": [{"from": 400, "to": 720, "side": "R", "semis_as": "detached"}, [420, 1240]]}
FORMS = {"enabled": True,
         "ranges": [{"from": 400, "to": 612, "side": "R"},
                    {"from": 612, "to": 668, "side": "R", "form": "modern", "walls": {"render_white": 1.0},
                     "roofs": {"tile_grey": 1.0}},
                    [420, 1240], {"from": 1240, "to": 1460, "side": "B", "semis_as": "detached"}],
         "types": [{"station_m": 1395, "side": "L", "tol_m": 4, "type": "detached", "form": "modern"}],
         "modern": {"hip_share": 0.0}}


def st():
    return {"wall": "pastel_green", "roof": "slate_blue", "storeys": 2, "source": "map:class=house", "roof_shape": "gabled"}


def zone(on, where):
    return house_types.zone_1930s({"semi_1930s": dict(BASE, forms_v031=dict(FORMS, enabled=on))}, where)


def test_off_is_0_30_0():
    z = zone(False, (700.0, "R"))
    typ, _ = house_types.apply_1930s(z, st(), None, "semi_half", (700.0, "R"), box(0, 0, 7, 8), {})
    assert typ == "detached"


def test_bray_hill_and_st_ninians_semis_back():
    for s in (470.0, 700.0):
        z = zone(True, (s, "R"))
        typ, ex = house_types.apply_1930s(z, st(), None, "semi_half", (s, "R"), box(0, 0, 7, 8), {})
        assert typ == "semi_half" and ex is not None


def test_modern_form_range_and_type():
    z = zone(True, (630.0, "R"))
    st_ = st()
    typ, ex = house_types.apply_1930s(z, st_, None, "detached", (630.0, "R"), box(0, 0, 10, 8), {})
    assert typ == "modern" and st_["roof_shape"] == "gabled" and st_["wall"] == "render_white"
    assert ex["modern"]["hip_share"] == 0.0
    z = house_types.zone_1930s({"semi_1930s": dict(BASE, forms_v031=FORMS)}, (1300.0, "L"))
    typ, _ = house_types.apply_1930s(z, st(), None, "villa", (1395.0, "L"), box(0, 0, 10, 8), {})
    assert typ == "modern"


def test_modern_columns_fit():
    for w in (7.0, 10.0, 13.0):
        cols, door = house_types._columns("modern", w)
        assert door == 1 and all(0.0 < c < w for c in cols)
