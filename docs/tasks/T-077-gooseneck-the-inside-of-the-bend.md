---
id: T-077
title: 'Gooseneck: the inside of the bend is see-through, the ground draws late'
lane: far
sections: [4A]
priority: 1
status: checked
depends: []
owner:
branch: far-views
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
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
- 2026-12-18: worked (element session, branch far-views). Cause (strong lead, SEEN in the stills, not testable in the game tonight): the moor ground (scrub, moor_grass, moor_verge) on the legacy shader since 0.37.0 (`moor_ground_legacy`, T-029) draws dark and flat in the game (about sRGB 63, 70, 57, no texture: c029_004, c030_006), so inside the bend dark brown ground bands sit between bright gorse, walls and the road's upper arm. Ruled out: missing pieces, the 3,000 m ground rule (every piece in view within 2,420 m), plant ranges (350-490 m), missing maps or a stale JSON in ModDev, flipped normals. Fix: `moor_ground_legacy.enabled: false` (IBL again, now drawing vertex colour via T-053's validated AlbedoMultiply); true = as 0.39.1. +17.8 MB textures, no objects. Lap-wide (40-58 km and 68 lowland pieces). docs/far-view.md "T-077"; sheets work/far_views_t077/ (private). Needs a lap build and Chris's drive.
- 2026-12-18: merged. Merged db08423 (branch far-views). Moor ground (scrub, moor_grass, moor_verge) back on IBL with vertex colour (materials.yaml moor_ground_legacy off; true = 0.39.1): on the legacy shader it drew dark and flat in the game, so the gorse inside the Gooseneck stood over nothing. Ruled out - missing ground, plant range, install, normals. Lap-wide change to the moor's look; +17.8 MB textures. 631 tests pass. Not seen in the game; default taken while Chris is away
- 2026-12-19: checked. 0.40.0 - moor ground on the lit shader lap-wide; the Gooseneck in the game is still to see
