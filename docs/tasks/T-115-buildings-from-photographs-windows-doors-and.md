---
id: T-115
title: Buildings from photographs - windows, doors and roofs
lane: objects
sections: [1A,1B,2C,3B]
priority: 1
status: checked
depends: []
owner:
branch: bld-photo-2
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Chris, 19 Dec 2026, after part of a lap of another TT course in the normal game: its "texture usage is much better", likely
"more photography, rather than building vectors within the model"; and at bedtime "the photographic textures work is going
to be critical to improve the quality of our product". T-113 did kerbs, footways, walls, hedges and bark; T-114 the moor.
The houses at the roadside still carry drawn windows (`bld_window`, a 4 x 2 atlas), drawn doors (`bld_door`) and
generated roofs. Fill them from CC0 or public-domain photographs so a house at 5 to 40 m reads as a photograph of a house:
glazing bars, sills, reflections and curtains, panelled doors, slates with their real unevenness.
Road surface and road paint are not touched. Films and Chris's photos are for observation only.

## Start from

- `docs/photo-textures.md` (rounds 1 and 2, T-114: method, `tools/photo_tile.py`, `tools/cc0_import.py`, licence rules),
  `docs/textures.md` ("Buildings use textured families", `bld_window`, `bld_door`), `docs/scenery.md` "Village depth".
- `pipeline/textures.py` `windows()` and `doors()`, `pipeline/styles.py` (`WINDOW_CELL`, door colours, roof families),
  `pipeline/house_types.py`, `pipeline/plantphoto.py` (the pattern: a photo fills a drawn cell, the cell keeps its outline,
  UVs and mean colour).
- Audit first: share of the screen held by windows, doors and roofs in the village sections (Bray Hill 400, Union Mills
  3,137, Crosby, Kirk Michael 23,000 to 24,000, Ballaugh, Sulby, Ramsey 37,800 to 38,400) on the newest lap backup.

## Acceptance

- Each part ON behind its own switch in `config/materials.yaml` `texture_budget.items`, with a comment saying what `false`
  restores; switched off, the textures are byte-identical to before.
- Every source CC0 or public domain, with a `source.json` and a row in `assets/cc0/CREDITS.md`; no CC-BY, no game or map art.
- Same atlases, UVs and draw calls unless a sheet proves the gain; texture MB and draw-call change reported.
- Before and after sheets beside the films at five village places at least, read critically, in `work/bld_photo/sheets/`.
- Tests for the switches, the sources and the off state; the full suite passes.

## Log
- 2026-12-20: claimed by bld-photo (Opus agent)
- 2026-12-20: released: Merged af0e001 (bld-photo 8084652, 1,076 tests pass) - photo_windows (glass from CC0 photographs, frames and spec as drawn), photo_doors (light and shade of a photographed four-panel door, paint colours kept), photo_roofs (the slate scan at 8 m a tile - slates at real size; needs the export to show in the game). +0 MB, no draw calls. Coordinator's reading of the sheets - a small gain (shopfront glass at Bray Hill and Parliament Square, slate rows); house windows the same from the driver's eye. Left - glass darker (level 0.85 to about 0.6, judge in the game first); bld_wall (3.6 pct of the screen, a flat colour atlas) wants a textured family. Waits for lap 0.40.19
- 2026-12-20: merged. Merged, 1,076 tests pass - waits for lap 0.40.19 (renders 400 38,140 23,300)
- 2026-12-20: ready. Round 2 opened - the buildings' walls. Round 1's audit - rendered walls 10.8 pct of the screen (26 pct at Kirk Michael and Parliament Square), bld_wall 3.6 pct (8.8 pct at Bray Hill) a flat colour atlas, pebble-dash 2.0 pct. Coordinator's reading of round 1's sheets - houses still read as flat-coloured boxes; the gap is the walls (no weathering, no stains under sills or at the foot, flat fascias and trims) and flat roofs of one colour, not the glass
- 2026-12-20: claimed by bld-photo-2 (Opus agent)
- 2026-12-20: released: Round 2 merged (bld-photo-2 c4a0e4e, 1,102 tests with moor-far) - photo_walls_weather (bld_render's game albedo is one 2048 px map over the 32 m macro tile on UV_A - tone drift, repair patches, faint rain runs; the game had drawn only the 4 m grain, one flat tone a wall) and photo_trims (bld_wall atlas cells with grime at the foot and a stucco grain). +0 MB, no draw calls. Game risk - ALBEDOUV UV_B to UV_A on bld_render - if walls show stretched or flat, switch photo_walls_weather off (textures and JSON only, no export). Judge in the game - white gables at Ballaugh 27,450 and Parliament Square (tone 0.05 to 0.03 if dirty). Trims need the lap build and export. Left - roofs (Crosby's orange-brown roof at 7,560 is a roof-look data question), plinths and sills on gables, weathering in the BLEND overlays of pebble-dash, brick and tile
- 2026-12-20: merged. Rounds 1 and 2 merged - round 2 waits for lap 0.40.20 (renders 23,300 27,450 38,140 400 7,560)
- 2026-12-20: checked. Lap 0.40.20 built with round 2 - the offline lap render does not show the walls' weathering (game albedo); judge in the game; photo_walls_weather false if stretched or flat
