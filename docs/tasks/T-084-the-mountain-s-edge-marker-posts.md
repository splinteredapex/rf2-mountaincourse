---
id: T-084
title: 'The Mountain''s edge: marker posts on the right, doubled wire fences and gaps'
lane: edge
sections: [4A, 4B, 4C]
priority: 2
status: in-progress
depends: []
owner: mountain-edge (Opus agent)
branch: mountain-edge
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "I feel like the right hand edge of the mountain road has more regularly space white posts with black and red tops; review their placement" and "We're also placing two layers of wired fencing in some places along the mountain, and there see some gaps too".

## Start from

- The 2023 and 2025 onboards over the Mountain, per side: count the marker posts in sampled runs and measure their spacing (estimated from speed)
- `pipeline/scenery.py` marker posts and wire fences; `pipeline/mountain_walls.py`; two fence sources (survey and map, or survey and rule) may both draw
- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each

## Acceptance

- [ ] Marker posts at the spacing and on the side the films show, SEEN runs listed
- [ ] No stretch with two wire fences one behind the other; gaps only where a film shows one
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-19: claimed by mountain-edge (Opus agent)
