"""Texture budget switches (config/materials.yaml `texture_budget`; docs/texture-budget-plan.md).

Each item names config values by dotted path and the value it sets, e.g. `cc0.details.verge.size: 4096`. The values in
the rest of config/materials.yaml stay as they were (the old look), so `enabled: false` on the block, or `on: false` on
one item, brings back exactly what was built before. Every reader of config/materials.yaml that a texture item touches
loads it through load() (pipeline/textures.py build and hedge_edge, pipeline/wear.py cfg).
"""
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


def apply(cfg):
    """cfg (the parsed config/materials.yaml) with every switched-on texture_budget item applied, in place."""
    B = cfg.get("texture_budget") or {}
    if not B.get("enabled", False):
        return cfg
    for _name, e in (B.get("items") or {}).items():
        if not (e or {}).get("on", True):
            continue
        for path, value in ((e or {}).get("set") or {}).items():
            _set(cfg, path, value)
    return cfg


def load():
    """config/materials.yaml, parsed, with the texture budget applied."""
    return apply(yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8")))


def active():
    """Names of the items switched on (for the build log)."""
    B = yaml.safe_load((ROOT / "config/materials.yaml").read_text(encoding="utf-8")).get("texture_budget") or {}
    if not B.get("enabled", False):
        return []
    return [n for n, e in (B.get("items") or {}).items() if (e or {}).get("on", True)]
