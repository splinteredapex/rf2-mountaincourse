"""T-054: Parliament Square's named shop fronts (scenery.ps_shopfronts; docs/junctions/parliament-square.md, "Buildings").
The switch, the lettering panels drawn by us, the landmark entries it brings in and the ones it replaces, and the two
small builder additions: a name board on the outline model's entrance bay and a drawn panel on a gable."""
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))

PANELS = ["ps_kestrel_fascia", "ps_hutch", "ps_luxe", "ps_trawlerman", "ps_fishchips", "ps_townhall", "ps_central_gable"]


def _landmarks():
    return yaml.safe_load((ROOT / "config/landmarks.yaml").read_text(encoding="utf-8"))["landmarks"]


def _keys(it):
    sw = it.get("switch")
    return [str(k) for k in (sw if isinstance(sw, list) else [sw] if sw else [])]


class _Mesh:
    def __init__(self, log, mat):
        self.log, self.mat = log, mat

    def face(self, pts, normal=None, uv=None, tint=None, vn=None):
        self.log.append((self.mat, [np.asarray(p, float) for p in pts], uv))


class _Lay:
    """Records what a builder draws: (material or look, corners, uv)."""

    def __init__(self):
        self.log = []

    def mesh(self, kind, mat, cx, cy):
        return _Mesh(self.log, mat)

    def look(self, kind, look, cx, cy, pts, normal=None, corners=True):
        self.log.append((look, [np.asarray(p, float) for p in pts], None))

    def textured(self, kind, look, cx, cy, pts, normal=None, corners=True):
        self.log.append((look, [np.asarray(p, float) for p in pts], None))


def _P(x, y, z):
    return (x, z, -y)


def test_switch_on_with_its_comment():
    txt = (ROOT / "config/course.yaml").read_text(encoding="utf-8")
    c = yaml.safe_load(txt)
    assert c["scenery"]["ps_shopfronts"] is True
    i = txt.index("  ps_shopfronts: true")
    assert "false = the square's buildings as 0.38.0" in txt[i - 900:i]


def test_panels_drawn_and_committed():
    import branding
    import sign_lettering_check as slc
    C = branding.config()
    for pid in PANELS:
        spec = C["panels"][pid]
        assert (ROOT / "assets/branding/panels" / f"{pid}.png").exists(), pid
        if slc._missing_font(spec, C) is None:
            have = np.asarray(branding.panel_image(pid), float)
            want = np.asarray(branding.render_panel(pid, spec), float)
            assert have.shape == want.shape and np.abs(have - want).mean() < 4.0, pid
    texts = {pid: [it["text"] for it in C["panels"][pid]["items"] if "text" in it] for pid in PANELS}
    assert texts["ps_hutch"] == ["the", "hutch."]
    assert texts["ps_trawlerman"] == ["The Ramsey Trawlerman"]
    assert texts["ps_townhall"] == ["RAMSEY TOWN HALL & LIBRARY"]
    assert texts["ps_kestrel_fascia"][0] == "Kestrel Insurance"
    rgba, _uv = branding.atlas()
    assert rgba.shape[0] == 2048                               # the new panels fit: the atlas did not double


def test_entries_switched_both_ways():
    L = _landmarks()
    on = [it for it in L if "ps_shopfronts" in _keys(it)]
    off = [it for it in L if "!ps_shopfronts" in _keys(it)]
    names_on = " | ".join(it["name"] for it in on)
    for want in ("Kestrel Insurance", "LUXE", "the hutch", "pale yellow house", "Ramsey Trawlerman", "T-054 entrance",
                 "gable lettering"):
        assert want in names_on, want
    names_off = [it["name"] for it in off]
    assert "Parliament Square, Kestrel Insurance (left, on the exit)" in names_off
    assert "Ramsey Town Hall (outline, curved front)" in names_off
    assert "The Central, Parliament Square" in names_off
    for it in on:                                              # every new entry notes what it rests on
        if it.get("model") or it.get("style"):
            assert it.get("measured") and (it.get("seen") or "seen" in str(it.get("measured"))), it["name"]
            assert it.get("estimated"), it["name"]


def test_kestrel_not_on_the_exit_kerb_any_more():
    L = _landmarks()
    on = {it["name"]: it for it in L if "ps_shopfronts" in _keys(it)}
    k = on["Parliament Square, Kestrel Insurance and the boutique under the grey gabled house (left, east side of the square)"]
    assert k["area_m2"][0] > 50 and k["area_m2"][1] < 110       # the 99 m2 footprint, not the exit's 119 m2
    signs = [s for b in k["model_opts"]["blocks"] for f in (b.get("faces") or {}).values() for s in f.get("signs") or []]
    assert [s["image"] for s in signs] == ["ps_kestrel_fascia"]
    ex = on["Parliament Square, low white shop and the pale yellow house (left, on the exit)"]
    assert ex["area_m2"][0] <= 119 <= ex["area_m2"][1]
    # new entries stand before the rows' catch-all white houses (the first entry that matches a footprint wins)
    names = [it["name"] for it in L]
    rows = names.index("Parliament Square, white houses behind Kestrel and the rows north of the square (left)")
    for nm in on:
        assert names.index(nm) < rows or "Town Hall" in nm or "Central" in nm, nm


def test_centre_bay_name_board():
    import branding
    import landmark_fronts as LF
    ext = np.array([[0.0, 0.0], [20.0, 0.0], [20.0, 15.0], [0.0, 15.0]])
    o = {"w": 6.2, "depth": 0.9, "top": 10.6, "look": "render_stone_buff", "arch": {"w": 3.6, "h": 3.0, "z": 3.75},
         "door": {"w": 3.6, "h": 2.7}, "sign": {"image": "ps_townhall", "z": 2.95, "h": 0.6, "max_w": 4.6}}
    lay = _Lay()
    LF._centre(lay, (0.0, 0.0), ext, np.array([10.0, -1.0]), 0.0, 0.0, 7.4, 10.3, _P, o)
    boards = [f for f in lay.log if f[0] == branding.MATERIAL]
    assert len(boards) == 1
    pts = np.array(boards[0][1])
    z = pts[:, 1]
    assert abs(z.min() - 2.95) < 1e-6 and abs(z.max() - 3.55) < 1e-6
    w = float(np.ptp(pts[:, 0]))
    assert abs(w - 0.6 * branding.aspect("ps_townhall")) < 1e-6 and w <= 4.6
    assert np.all(-pts[:, 2] < 0.0)                           # in front of the south wall, on the bay's face
    lay2 = _Lay()
    LF._centre(lay2, (0.0, 0.0), ext, np.array([10.0, -1.0]), 0.0, 0.0, 7.4, 10.3, _P, {**o, "sign": None})
    assert not [f for f in lay2.log if f[0] == branding.MATERIAL]


def test_gable_sign_draws_the_panel():
    import branding
    import landmark_models as M

    class Fr:
        u = np.array([1.0, 0.0])
    # one gable edge facing back down the road (-north), 8 m wide: (a, b, length, out, facing, t)
    gable = (np.array([4.0, 0.0]), np.array([-4.0, 0.0]), 8.0, np.array([0.0, -1.0]), 1.0, np.array([-1.0, 0.0]))
    g = {"frame": Fr(), "eave": 6.0, "road_dir": np.array([0.0, 1.0]), "top_ground": 0.0}
    lay = _Lay()
    M.gable_sign(lay, (0.0, 0.0), g, [gable], {"at": "approach", "image": "ps_central_gable", "h": 1.1, "foot_eave": 0.3}, _P)
    boards = [f for f in lay.log if f[0] == branding.MATERIAL]
    assert len(boards) == 1
    z = np.array(boards[0][1])[:, 1]
    assert abs(z.min() - 6.3) < 1e-6 and abs(z.max() - 7.4) < 1e-6
    lay2 = _Lay()
    M.gable_sign(lay2, (0.0, 0.0), g, [gable], {"at": "approach", "rows": ["THE"]}, _P)
    assert not [f for f in lay2.log if f[0] == branding.MATERIAL]   # without an image: the old block letters
