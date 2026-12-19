---
id: T-096
title: Edges on tarmac as a build check, and a test that no hedge overhangs the course
lane: platform
sections: [all]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: measurement
updated: 2026-12-19
---

## Objective

The review of 0.40.0 (section 6): `tools/walls_on_pad.py` found the Nook's fence across a side lane and Braddan's wall
remainder, but only because the coordinator ran it; nothing stops a build. And nothing tests that a hedge stays off the
course. Make both part of the build: `build_track.py lap` (or the build script in `docs/build.md`) runs the edges-on-
tarmac check against a kept baseline and reports any new object more than 0.3 m inside the course; a test covers the
hedge overhang rule once T-091 sets it.

## Start from

`tools/walls_on_pad.py`, `tools/pad_on_road.py`, `tools/feet_on_pad.py`, `tools/lone_piers.py` (exits 1 already);
`out/logs/build_v0.40.0/final/chk_walls_on_pad.log` as the baseline (126 objects); `docs/build.md`.

## Acceptance

- The lap build's log lists the count and names every new object; a new one over 0.3 m inside the course fails the step
- `docs/build.md` says how to accept a new baseline
- Validated by: measurement

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.0 (plan items 12)
