---
id: T-113
title: Photo-texture trial - CC0 photographic textures off the road (kerbs, walls, bark, leaves, grass)
lane: platform
sections: [all]
priority: 1
status: merged
depends: []
owner:
branch: photo-textures-3
needs_chris:
validated_by: Chris, on before/after renders and then a drive
updated: 2026-12-20
---

## Objective

Chris, 19 Dec 2026, after driving another author's version of the course: "the texture usage is much better; I think
he's likely used more photography, rather than building vectors within the model (look at the kerbing and road lines
etc); however, we've modelled 3d elements better". On a card he chose "Trial CC0 photos, off the road": photographic
textures from CC0 libraries on one short stretch, with before and after renders for him to judge. The road surface and
road paint stay as they are (he rated them highly on the 0.39.1 drive). The lap already uses CC0 scans for some
materials (`assets/cc0`: stone walls, bark, grass, roofs); kerbs, fences, foliage and much else are generated.

## Start from

- `docs/textures.md`, `docs/pbr-materials.md`, `docs/texture-budget-plan.md`, `docs/data-sources.md` (Poly Haven and
  ambientCG are CC0 and first choice); `pipeline/textures.py`, `texgen.py`, `config/materials.yaml`; `assets/cc0/CREDITS.md`.

## Acceptance

- [ ] An audit: every material a driver sees within 15 m of the road, whether generated or from a photo scan, ranked by screen share
- [ ] Photo-based versions of the worst generated ones on one stretch, each behind a switch, before/after renders at the driver's eye
- [ ] Sources CC0 only, credited in `assets/cc0/CREDITS.md`; texture memory and fps cost reported; road surface and paint untouched
- [ ] Validated by: Chris, on the renders and then a drive

## Log

- 2026-12-19: opened by the coordinator from Chris's card answer (22:28)
- 2026-12-19: claimed by photo-textures (Opus agent)
- 2026-12-19: released: round 1 merged (photo-textures 5ba6730, 1,028 tests) - texture_budget.items.photo_* switches - kerbstone, footway and woodland floor from Poly Haven CC0 scans, render walls without the black speckle, softer whitewash, stone walls keeping 30 per cent of the scan's colour, painted-kerb materials (no mesh uses them yet); +28.7 MB textures; road surface and paint untouched; photo_grass_colour off. Audit - hedge 12 per cent of the screen (43 on hedged lanes), crowns 10.7, clusters 5.1 - still generated art. Coordinator's reading - a modest gain; the kerb at 35,880 still pale. Round 2 - hedge faces, crowns, bark and painted kerbs from CC0 photographs
- 2026-12-19: claimed by photo-textures-2 (Opus agent)
- 2026-12-20: released: round 2 merged (photo-textures-2 0f5945b, 1,051 tests) - texture_budget.items photo_hedge_face, photo_hedge_edge, photo_clusters (a CC0 beech hedge photograph quilted to a seamless 4 m tile under the hedge's own light and colour; alpha byte-identical; the lime blotches gone, 9,590 R too), photo_bark (ambientCG Bark005 on bark_smooth), photo_kerb_tone, and raised_kerbs_t109.kerb_paint_t113 (painted kerbs on kerb_paint_white and kerb_paint_black, up to +2 draw calls a Markings chunk with painted kerbs); photo_crowns shipped off (flattens the crowns' sub-clumps). +0 MB textures, +15.9 MB repo. Coordinator's reading - clipped hedges read as real leaves (33,300 L, 33,150); tall hedges at 9,590 R and 18,450 R read as even wallpaper, they need light and shade across the face. Round 3 - that macro light and shade, verge and field grass, crowns
- 2026-12-20: claimed by photo-textures-3 (Opus agent)
- 2026-12-20: released: Round 3 merged (photo-textures-3 c8bc074, 1,066 tests pass) - photo_hedge_masses (hedge two-stage, a 128 m macro of bush masses at +-40 % over the photo leaves), photo_fringe_shade, photo_shrubs, photo_verge on; photo_crowns_detail off (no visible change). +4.6 MB, no draw calls, alpha unchanged. Coordinator's reading of the sheets - tall hedge wallpaper gone at 9,590 R (reads as dapple close up, upright bands looking along it), clipped hedges mottled too at 33,300 L (lower amp first if it reads as camouflage in the game), band at 33,300 R softened not gone, grass clumps modest. Waits for lap 0.40.19
- 2026-12-20: merged. Rounds 1 to 3 merged; buildings carry on as T-115. Round 3 waits for lap 0.40.19 (renders 9,590 18,450 33,300 35,880 18,500 3,137 13,327)
