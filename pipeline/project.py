"""Shared config loading: lets one pipeline build more than one course.

Every script takes `--config path/to/course.yaml` (default config/course.yaml).
A config may set `workdir:`; the course's own files then live there instead of the repo root:
    <workdir>/data/course_centreline.csv, <workdir>/data/drives/, <workdir>/data/road_profile.csv,
    <workdir>/build/<section>/
Shared downloads (data.roads, data.dem) stay relative to the repo root.

Private courses (for example a commute that starts at home) go in private/<name>/, which git ignores.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]


def read(config: Path | str | None = None):
    path = Path(config) if config else ROOT / "config/course.yaml"
    if not path.is_absolute():
        path = (Path.cwd() / path) if (Path.cwd() / path).exists() else ROOT / path
    cfg = yaml.safe_load(path.read_text())
    work = (ROOT / cfg.get("workdir", ".")).resolve()
    return cfg, ROOT, work


def load_config(argv=None, extra=None):
    """Parse --config (and any extra args added by `extra(parser)`). Returns cfg, root, workdir[, args]."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=None, help="course config (default config/course.yaml)")
    if extra:
        extra(ap)
    a = ap.parse_args(argv)
    cfg, root, work = read(a.config)
    return (cfg, root, work, a) if extra else (cfg, root, work)
