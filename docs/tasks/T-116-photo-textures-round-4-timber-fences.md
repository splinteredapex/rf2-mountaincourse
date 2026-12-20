---
id: T-116
title: Photo textures round 4 - timber fences, gates and huts; weathered roofs, brick and pebble-dash
lane: platform
sections: [1B,2C,3A,3B]
priority: 1
status: checked
depends: []
owner:
branch: photo-textures-4
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Chris, 19 Dec 2026: "the photographic textures work is going to be critical to improve the quality of our product".
Rounds 1 to 3 (T-113), the moor (T-114) and the buildings (T-115) are merged. Left as flat drawn colour beside the
road: timber. The close-board fence at Ballaugh (about 27,450 L) is a tall flat orange-brown slab where the 2023 onboard
shows weathered grey boards over a stone wall; post-and-rail fences, field gates, wire-fence posts and the timber
marshals' huts are one flat brown. Then the roofs, brick and pebble-dash, which carry a scan's grain but no wall-scale
weathering (T-115 round 2 found the pattern for rendered walls). Road surface and road paint are not touched.

## Start from

- `docs/photo-textures.md` (all rounds; `tools/photo_tile.py`, `tools/cc0_import.py`, `pipeline/bldphoto.py`),
  `docs/textures.md`, `docs/pbr-materials.md`.
- Audit first: share of the screen held by each timber material and by roofs, brick and pebble-dash, lap-wide and at
  27,450, 25,150, 35,752, 11,355, 39,312, 7,560 on the newest lap backup.

## Acceptance

- Each part ON behind its own switch in `config/materials.yaml` `texture_budget.items`, with a comment saying what
  `false` restores; switched off, textures and material JSON are byte-identical to before.
- Every source CC0 or public domain with a `source.json` and a `CREDITS.md` row.
- Texture MB, draw calls and objects reported; no new geometry unless a sheet proves the need.
- Before and after sheets beside the films at six places at least, read critically, in `work/photo_textures/sheets4/`.
- Tests for the switches, sources and the off state; the full suite passes.

## Log
- 2026-12-20: claimed by photo-textures-4 (Opus agent)
- 2026-12-20: released: Round 4 handed back (f694b7d) - photo_fence_boards and photo_fence_posts, +4.5 MB, no draw calls. Roofs, brick and pebble-dash left off (no gain on a sheet). Briefs for the edge lane in docs/photo-textures.md Round 4
- 2026-12-20: merged. Merged b258322 (1,108 tests pass, 7 skipped). Built as lap 0.40.20. Sheets work/photo_textures/sheets4 - clear gain at Ballaugh 27,450 L
- 2026-12-20: checked. Lap 0.40.20 - Ballaugh's fence reads as weathered boards (27,450 L), wire-fence posts grey and single (49,470); textures +4.5 MB as reported. Waits for the drive
