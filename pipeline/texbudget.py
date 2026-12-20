"""Texture budget switches (config/materials.yaml `texture_budget`; docs/texture-budget-plan.md).

Each item names config values by dotted path and the value it sets, e.g. `cc0.details.verge.size: 4096`. The values in
the rest of config/materials.yaml stay as they were (the old look), so `enabled: false` on the block, or `on: false` on
one item, brings back exactly what was built before. Every reader of config/materials.yaml that a texture item touches
loads it through load() (pipeline/textures.py build and hedge_edge, pipeline/wear.py cfg).
"""
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _set(cfg, path, value):
    keys = path.split(".")
    d = cfg
    for k in keys[:-1]:
        if not isinstance(d.get(k), dict):
            d[k] = {}
        d = d[k]
    d[keys[-1]] = value


def _get(cfg, path):
    d = cfg
    for k in path.split("."):
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def _value(cfg, value):
    """An item's value; a dict with `copy_of: <dotted path>` is a deep copy of that entry as it stands when the item is
    applied (earlier items included), updated with the dict's other keys (T-134: moor_verge_mtn, the Mountain verge's
    own material, is moor_verge with its own maps)."""
    if isinstance(value, dict) and "copy_of" in value:
        import copy
        base = copy.deepcopy(_get(cfg, str(value["copy_of"])))
        base = base if isinstance(base, dict) else {}
        base.update({k: v for k, v in value.items() if k != "copy_of"})
        return base
    return value


def item_on(e):
    """An item's `on`. PyYAML reads a bare `on` key as the boolean True (YAML 1.1), so `{on: false, ...}` parses as
    {True: False}: until 0.31 (fix32) apply() read e.get("on", True), never found the key and applied every item, so
    `moor_value: {on: false}` was on in every build since it was added (0.30.0). Reads either spelling."""
    e = e or {}
    if "on" in e:
        return bool(e["on"])
    return bool(e.get(True, True))


def apply(cfg):
    """cfg (the parsed config/materials.yaml) with every switched-on texture_budget item applied, in place."""
    B = cfg.get("texture_budget") or {}
    if not B.get("enabled", False):
        return cfg
    for _name, e in (B.get("items") or {}).items():
        if not item_on(e):
            continue
        for path, value in ((e or {}).get("set") or {}).items():
            _set(cfg, path, _value(cfg, value))
    return cfg


def load():
    """config/materials.yaml, parsed, with the texture budget and the white paint switch applied."""
    return apply_white(apply(yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))))


@lru_cache(maxsize=1)
def white_paint():
    """settings.white_paint of config/materials.yaml when switched on, with `was`: each listed material's own colour
    (the colour the family tints were set against), else None. Read by textures.py (through load), vcol.py, styles.py."""
    cfg = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8"))
    W = ((cfg.get("settings") or {}).get("white_paint")) or {}
    if not W.get("enabled", False):
        return None
    mats = cfg.get("materials") or {}
    return {**W, "was": {m: list(mats[m]["colour"]) for m in (W.get("colour") or {}) if "colour" in (mats.get(m) or {})}}


def apply_white(cfg):
    """cfg with settings.white_paint applied to its materials (colour, vcol, emissive), in place."""
    W = ((cfg.get("settings") or {}).get("white_paint")) or {}
    if not W.get("enabled", False):
        return cfg
    mats = cfg.get("materials") or {}
    for key, field in (("colour", "colour"), ("vcol", "vcol"), ("fill", "emissive")):
        for m, v in (W.get(key) or {}).items():
            if isinstance(mats.get(m), dict):
                mats[m][field] = list(v) if isinstance(v, (list, tuple)) else float(v)
    return cfg


def active():
    """Names of the items switched on (for the build log)."""
    B = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8")).get("texture_budget") or {}
    if not B.get("enabled", False):
        return []
    return [n for n, e in (B.get("items") or {}).items() if item_on(e)]   # (was .get("on"): listed moor_value when off)
