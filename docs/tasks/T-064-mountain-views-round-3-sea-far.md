---
id: T-064
title: 'Mountain views round 3: sea, far coast and open moor colour'
lane: far
sections: [all]
priority: 2
status: checked
depends: []
owner:
branch: moor-far
needs_chris: his drive of 0.38.0 or later, to see the hedges and the sea in the game
validated_by: Chris's word on Creg-ny-Baa and Windy Corner
updated: 2026-12-20
---

## Objective

From the review of 0.38.0: offline the sea is too light and wide and the far coast at Creg-ny-Baa is bright white; the
open moor right of the road at Kate's is still orange and the hill at Windy Corner should be nearer olive-brown.

## Start from

- `docs/reviews/review-v0.38.0.md` section 4 and plan items 12 and 13; `docs/far-view.md`; `sea_rgb`, `far_land`, `moor_measured` in config
- Frames: 2023 onboard at 54,200 m and 52,212 m. Wait for Chris's drive before changing the sea: the game's haze differs

## Acceptance

- [ ] Renders 54,200 and 52,212 m beside the 2023 frames: moor and hill colours within the film's range
- [ ] Sea and far coast changed only on Chris's word after seeing them in the game
- [ ] Validated by: Chris's word on Creg-ny-Baa and Windy Corner

## Log

- 2026-12-18: opened from the review of 0.38.0
- 2026-12-18: review-v0.39.0 plan 12 and 13. If Chris sees the land sinking about 3 km away (the fill lies a median 27 m under the old far land, 95 % under 89 m, and near ground drops a piece at a time), try a smaller reach_m or a low percentile in place of the lowest point, and re-run the poke-through set. Sea, far coast and moor colour as before.
- 2026-12-18: ready. Chris's drive of 0.39.1, 18 Dec - 'Sea colour and horizon looks brilliant on drive into Kirk Michael'. But far buildings float on the sea from Kate's Cottage and far scenery pops in after Ballagarey (T-078), and the inside of the Gooseneck is see-through (T-077).
- 2026-12-19: review-v0.40.0 plan 8 - the inside of the Gooseneck and the moor beyond are an even lawn green in the render at 41,000 (work/review_v0.40.0/reviewer/v_41000.png), it reads as a park; lower it and check the sea and far coast with it
- 2026-12-19: claimed by moor-colour (Opus agent)
- 2026-12-19: ready. Land colours merged 19 Dec 05:58 (3225a6c; in no build yet - 0.40.4). Switch materials.yaml rough_grazing - field faces at 40,800-43,100 whose Sentinel-2 colour is the moor's become moor_grass (same grass surface). Section 41,100 left ground hue 60 to 51, film 50. Hook is 4 lines in build_track.ground_mats. Windy Corner within 5-10 degrees of the film, left. Kate's moor - hue right, saturation high offline, to judge in the game. Far coast white strip is FarCoasts_01 in pastel_blue (a chosen colour) - Chris's word. Other low moor-edge ground (below the Creg) not surveyed.
- 2026-12-19: ready. From docs/game-video-2018-technique.md (19 Dec) - far ridges each paler and bluer than the one in front, fading into a bright sky with no hard horizon line. Compare with our haze at Kate's and the Gooseneck
- 2026-12-19: ready. 0.40.4 lap render at 41,000 - the Gooseneck's inside in the moor's straw colour, no step against the fields. Chris's eye next
- 2026-12-19: ready. review-v0.40.4 (finding 7, plan 7 and 12) - the sea shows where the film shows land - from Kate's (53,720-53,780) a broad sea band crosses the horizon where the 2023 onboard at 1,108 s shows hazy hills; from 54,900 and the Creg the sea band is far wider than the film's thin line. The band's height is geometry - the far land there is too low or missing (Chris's point 30). Raise or extend the far land; renders 53,780, 54,900, 55,390 beside 2023 1,108.4, 1,133.4, 1,143.4 s. Also gorse clumps below the moor line as cheap far shapes, Kate's ridge wall pale grey
- 2026-12-19: ready. 0.40.5 render at 59,825 - a blue band of sea shows beyond Governor's roundabout where the films show trees and houses
- 2026-12-19: claimed by far-land (Opus agent)
- 2026-12-19: released: far-land b13196f merged (a75454e) - the sea is truly in view at Kate's, the Creg and Governor's; the model showed 21 pct too much of it (flat sea sheet 0.1-0.16 deg high; fill a median 27 m under the land). fill_fit and sea_curve on - excess sea 322 to 193 sq deg over 41-60 km, +360 triangles, no objects, no textures. Governor's blue band is missing near trees (edge lane). The sea's tone against the films (dark, hazed) is Chris's call. Next, same session - land under the Hillberry-Signpost houses seen from 54,500 (ground_reach window), then haze by distance if it stays in the far lane
- 2026-12-19: claimed by far-land (Opus agent)
- 2026-12-19: released: far-land a375eaf merged (follow-up) - 18 named ground pieces drawn to 3.2-4.45 km (far_view.ground_reach.pieces; +43.9k triangles / +11 objects at 58,300, nothing at 2.0-2.5 km; NEEDS THE GMT EXPORT) and far house walls reach the drawn ground (horizon.building_foot). Audit - 1,435 floating wall sightings to 0. To judge in the game - the near ground at 3-4.4 km shows as a darker unhazed band against the hazed far land (58,250). Haze by distance not done - needs the game's fog (lighting) with the baked haze lowered to match. Governor's blue band is missing near trees (edge lane)
- 2026-12-19: ready. Lap 0.40.13 - follow-up shown - no named-pieces warning, far houses on drawn ground at 58,250; the far ground pieces need the export; darker band to judge in the game
- 2026-12-20: claimed by moor-far (Opus agent)
- 2026-12-20: released: moor-far merged (6726b3d, 1,102 tests) - moor_far_luma (the moor overlays as brightness only - the orange-and-blue speckle at 100-500 m came from the overlay's per-channel colour; fine-chroma 4.42 to 3.88, floor 3.82) and moor_measured.near_reach (the measured Sentinel-2 pattern eased in at 20-70 m, was 40-160 m - heather-brown nearer the road at Keppel Gate, 54,200 R). +0 MB, no objects. Sea and far coast untouched. Lap 0.40.20 renders 44,800 52,212 54,200 53,700 41,000 46,200 49,300. Left - Windy Corner's hill hue and Kate's saturation wait for a game look; heather blocks are soft beyond 250 m (20 m data on a 30 m grid); heather cards placed by made-up drifts not the measured heather (edge, scenery._moor_cover); no CC0 top-down moor image exists for a far macro
- 2026-12-20: ready. moor-far merged - waits for lap 0.40.20; sea and far coast still wait for Chris's word
- 2026-12-20: checked. Lap 0.40.20 - far hillsides smooth, no speckle (52,212, 44,800). Sea and far coast wait for Chris. Waits for the drive
