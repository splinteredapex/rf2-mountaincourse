---
id: T-125
title: Photo textures round 5 - audit lap 0.40.20 by screen share and photograph the largest drawn materials left
lane: platform
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: photo-textures-5
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Chris, 19 Dec 22:35: "the photographic textures work is going to be critical to improve the quality of our product".
Rounds 1 to 4 (T-113, T-116), the moor (T-114) and the buildings (T-115) are in lap 0.40.20. This round measures what
is still drawn rather than photographed, on the whole lap, and does the largest of it.

1. **Audit** lap 0.40.20 (`out/backup/build_lap_v0.40.20`) at 20 stations spread over the 12 sections: the share of
   the screen by material, each marked photographed (which round) or drawn. Leave out the road surface and road paint
   (untouched, Chris's card of 19 Dec) and the sky.
2. **Do the two or three largest drawn materials off the road** from CC0 photographs (Poly Haven, ambientCG; credited),
   as the earlier rounds: albedo with real grain at real size, tone kept at the films' colour, no visible tiling.
3. **Fix what the earlier rounds' sheets showed weak**, if the audit agrees: the tall hedge's patches too strong
   (`photo_hedge_masses` `amp` 0.4) is a game judgement and stays; clipped hedges mottled before `hedge_clipped` (T-091).

## Start from

- `docs/photo-textures.md` (method, every round's audit, "Left off, and why", the briefs), `pipeline/textures.py`,
  `pipeline/texgen.py`, `config/materials.yaml` `texture_budget.items` (a new block after `fences_t122`).
- `tools/render_offline.py --depth-grid 8` for the screen-share audit; sheets as `work/photo_textures/sheets4/`.
- CC0 only; downloads into their own empty scratch folder; nothing from the films or Chris's photos is copied.

## Acceptance

- The audit table in `docs/photo-textures.md` (Round 5), with what share of the screen is now photographed.
- Each item on behind its own switch (false = as 0.40.21), a before/after sheet beside both films, a clear gain on the
  sheet or the item is left off and the reason written.
- Texture memory stated (budget 3 GB a view; lap at 2,165 MB); no new draw calls, or their count; `tools/alpha_cost.py`
  unchanged where alpha is touched. Game risk of each item stated (texture only, JSON, or needs the export).
- Full tests pass.

## Log
- 2026-12-20: claimed by photo-textures-5 (Opus agent)
- 2026-12-20: released: Handed back (photo-textures-5 3bc1a76, merged 9fdfdf3; its suite 1,161 passed) - the round 5 audit at 20 stations (off the road and sky, 70.0 pct photographed, 6.3 partly, 23.8 drawn; veg_crowns 8.35 pct is 42 pct of what is drawn, then veg_hedge 2.61, veg_shrubs 1.74, air_fence_blue 1.39, bld_wall 1.25), photo_hedgerow and photo_shrubs_gorse (texture only, plus 0 MB, alpha byte-identical). Coordinator's reading of sheet 20,500 - barely visible from the seat (about 1 pct of pixels); what holds that view back is shape, the faceted banks and flame-shaped plant cards, not texture. Briefs for the edge lane - gorse and fern card outlines; the bank faces' UV scale and facet normals at 59,700-59,870 R. Hazard - textures.py --only veg_shrubs alone writes nothing, the tree atlases need veg_crowns in --only
- 2026-12-20: merged. Full suite to run on 9fdfdf3. For lap 0.40.22
- 2026-12-20: merged. Full suite on 9fdfdf3 - 1,169 passed, 6 skipped
- 2026-12-20: checked. Built in lap 0.40.22; read in compare.log and renders; not exported
