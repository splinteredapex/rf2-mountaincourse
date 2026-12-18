---
id: T-040
title: 'Tarmac grain: smoother and less repetitive'
lane: platform
sections: [all]
priority: 1
status: in-progress
depends: []
owner: tarmac agent
branch: tarmac-grain
needs_chris:
validated_by: Chris's drive, with HDR off
updated: 2026-12-18
---

## Objective

Chris, 17 Dec: "Tarmac grain needs slightly smoothing; it's a little repetitive on the eyes, especially with HDR off." Slightly: he rates the road highly.

## Start from

- SEEN: most stills show an even white speckle on the road, strongest on the Mountain (`c030_025.jpg`)
- `docs/textures.md`, `docs/road-age.md`; `pipeline/textures.py`, `config/materials.yaml`. Reason for the change: `docs/windows-findings.md`, "0.36.0 full lap"

## Acceptance

- [ ] Speckle contrast measured before and after, near and at 30 m
- [ ] No repeat visible over 200 m in a driver's-eye render
- [ ] A switch restores 0.36.0
- [ ] Validated by: Chris's drive, with HDR off

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-18: claimed by tarmac agent
