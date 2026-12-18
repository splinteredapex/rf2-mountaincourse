---
id: T-077
title: 'Gooseneck: the inside of the bend is see-through, the ground draws late'
lane: far
sections: [4A]
priority: 1
status: in-progress
depends: []
owner: far-views (Opus agent)
branch: far-views
needs_chris:
validated_by: Chris's drive
updated: 2026-12-18
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Inside of gooseneck landscape is see through/textures are late to draw". Find it in his stills (about 41.5-42.0 km): a hole in the ground, a piece with a short draw distance, or the far-land fill (T-059) showing through.

## Start from

- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each
- `docs/far-view.md` (the game draws ground only to 3,000 m from each piece's centre); `pipeline/horizon.py` `ground_fill`; the corridor ground's pieces there
- `tools/render_offline.py --ground-to-clip` renders as the game draws

## Acceptance

- [ ] The cause shown in a render made as the game draws, beside his still
- [ ] Fixed there, and the same fault searched for on the rest of the lap
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-18: claimed by far-views (Opus agent)
