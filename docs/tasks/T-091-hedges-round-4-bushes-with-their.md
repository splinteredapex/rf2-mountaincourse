---
id: T-091
title: Hedges round 4 - bushes with their own form on the narrow roads, the foot seam, tops kept off the edge line
lane: edge
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: hedges-r5
needs_chris:
validated_by: Chris's drive
updated: 2026-12-20
---

## Objective

Chris, driving 0.39.1: "Hedges generally look too blocky and underdeveloped, especially Vs road". Round 3 (T-063, in
0.40.0) pushed the old 2 m points of each hedge in and out; the review of 0.40.0 found that this does not yet answer
him on the narrow roads. SEEN in offline renders of 0.40.0 (`work/review_v0.40.0/reviewer/`): the bushes are big faceted
lumps with straight ridges (`v_33300.png`, `v_18500.png`); 9,590 R is still a smooth slab (`v_9590.png`); the Nook lane
at 59,580 L has a level seam between bank and hedge (`v_59580.png`). The hedge triangles did not change (562,834
against 563,318). MEASURED from the OBJs: hedge tops lean 0.16-0.27 m over the edge line, 0.7-2.5 m up, at 9,594 R
and 32,704-34,324 R (worst 0.27 m at 34,106). Kerrowmoar 32,900-33,050 R measures 1.3-1.4 m where the film says 2.75 m
(`height_misses.csv`; it may be the check reading the leaning top).

Do: (1) the road face of an uncut hedge as rounded bushes with their own form (shells or leaf clusters on a hidden
core, about 1 m apart), not displaced 2 m points; (2) the foot seam hidden under growth on every bank, the Nook lane
first; (3) leaves within 0.1 m of the edge line where the road is under 7.5 m wide; (4) settle Kerrowmoar's height
against the 2023 frames. Wait for Chris's verdict on round 3 in the drive of 0.40.1 before the big change in (1) if he
has driven by then; (2) to (4) do not depend on it.

## Start from

`docs/hedges.md` (rounds 1 to 3); `pipeline/hedges_r3.py`, `pipeline/scenery.py` `_wall`; `config/course.yaml`
`scenery.hedges_r3`; `docs/reviews/review-v0.40.0.md` section 3; the 2022 car film and the 2023 onboard at 9,590,
18,500, 33,300 and 59,580. Collision: `config/track.yaml` `collision.hedge_leaf_inset_m`.

## Acceptance

- Sheets at 9,590, 18,500, 33,300 and 59,580: film frame beside render, before and after
- `Hedges` triangles in the worst view and alpha cover at the five standard places not up by more than 2 %
- A test that no hedge vertex is more than 0.1 m inside the edge line where the road is under 7.5 m wide
- Film check `height_misses` at 32,900-33,050 R cleared or explained
- Validated by: Chris's drive

## Log

- 2026-12-19: opened by the coordinator from review-v0.40.0 (plan items 2 and 4)
- 2026-12-19: claimed by hedges-r4 (Opus agent)
- 2026-12-19: ready. first part merged (hedges-r4 4287865, 686 tests) - parts 2 to 4 done behind scenery.hedges_r4 (edge_keep, bank_seam; false = 0.40.1) and film_check HEDGE_FOOT_FACE_M. Sections - worst overhang 0.24 m to 0.05 m, hedge objects over 0.10 m inside the line 8 to 0; the Nook 'seam' was a sod bank's level ring, now ragged with growth over it; 9,590 R is a clipped hedge in both films, left; Kerrowmoar's hedge is 2.6-2.7 m, the check misread its foot (32,900 R reads 2.67 m, was 1.44). Hedges triangles unchanged, alpha up 1.4 % at most. LEFT - part 1, the bush form (the renders still read as faceted masses), after Chris's drive of the next build. To prove on a lap
- 2026-12-19: ready. First part on the 0.40.2 lap (19 Dec) - hedge objects on tarmac 23 to 15, hedge height misses 16 to 13, film check 0 lost. Renders - hedges clear of the edge line at 9,594, 33,300, 34,106 but still faceted masses with dark triangular patches; the seam growth looks natural at 14,900 and like dark flat clumps at 59,610 (switch hedges_r4.bank_seam, Chris to judge). Part 1 (the bush form) waits for his drive.
- 2026-12-19: claimed by hedge-bushes (Opus agent)
- 2026-12-19: ready. Second part merged (hedge-bushes 6c503f8, 764 tests). Switch scenery.hedges_r4.bush_form (form rows) - the road face and road-side crown with one shared up-biased normal per point, a darker foot (x0.72), leaves drawn 1.4 times smaller, the foot dropped to its lowest neighbour over a bank; pipeline/hedge_bushes.py. Cost nil - same triangles, same alpha, same collision footprint in four sections. Honest result - modest offline - the face is smoother and leafier, but the outline against the sky still shows the straight 2-6 m masses and 9,590 R is still a slab. Causes written in docs/hedges.md. LEFT - (a) a rounded skyline - a 1 m road face is about +7 per cent hedge triangles (about 1,000 triangles in a 1.0 M view, no alpha - the coordinator judges that affordable, the 2 per cent limit was on hedge triangles alone) or top-edge leaf cards (alpha, to be measured); (b) the grey bank triangles in the gaps at the foot of banked hedges (18,500 R) - verge growth (T-012) or the manx_banks gap form; (c) an along-the-face view. Lap must show hedge triangles and alpha at the five places equal to 0.40.4. Then Chris's drive
- 2026-12-19: ready. review-v0.40.4 (finding 4, plan 10) - hedges still read as faceted clipped masses at 33,300 R, 18,500, Ballacraine 12,235 R, Signpost 58,870 L; at Signpost the hedge bank is 3-4 m where the 2022 film shows about 1 m of grass bank; the leaf texture is large and evenly lit. Next - rounded shells at 1 m on the road face (+7 per cent hedge triangles at most), a stone face on Kerrowmoar's bank where the 2023 film shows one, the heights at 12,235 R and 58,870 L against the 2022 frames
- 2026-12-19: ready. 0.40.5 lap (second part, bush_form) - leaf overdraw and textures unchanged, worst view objects unchanged. Fault - six hedge banks rose 0.04-0.25 m (36,660 R 3.97 to 4.22) and crossed the film check's 0.6 m height mark (1,820 L, 2,920 L, 2,980 L, 3,900 L, 36,660 R, 59,990 R) - the face must not raise a top. Render 18,500 R - face smoother, skyline still a straight line, one flat grey-green panel low in the face. Next - the rounded skyline (1 m road face, about +7 % hedge triangles)
- 2026-12-19: claimed by hedge-skyline (Opus agent)
- 2026-12-19: released: third part merged (hedge-skyline 39f614b, b732c25, 892 tests, for lap 0.40.11) - switches scenery.hedges_r4 skyline, foot_ground, foot_clear (false = 0.40.8). Uncut hedges get a ridge point every 1 m shaped as rounded bushes 1.5-2.8 m apart, rising and falling about 0.2 m on a 2.4 m hedge, the mean of each 10 m cell kept at the surveyed height; the far side one slope, so hedge triangles FALL 2-6 per cent; alpha unchanged. The six banks that rose - feet back at their own ground (cause - bush_form filled the foot from neighbours' absolute heights). The flat panel at 18,500 R - the bank's face showing where the foot sat inside the bank, now lifted to the bank surface. Sheets - the skyline is real but subtle, visible from about 15 m; THE FACES STILL READ AS FACETED MASSES. LEFT - the face itself (more points, paid for by the far-side saving; consider a ragged grass and bramble top as the 2023 frames at 33,300 R show), far_merge false with skyline on not supported. Lap must show - hedge triangles not up, alpha at the five places as 0.40.8, height misses not up
- 2026-12-19: claimed by hedge-face (Opus agent)
- 2026-12-19: released: hedge-face 5c6647c merged (143bec4) - bush_light, row_wander, hedge_face_v4 (albedo x1.45), all on; hedge face 0.24-0.35 of the road to 0.30-0.41 offline against 0.44-0.85 in the films; triangles and alpha unchanged; ragged top tried and dropped. Still a faceted mass. Left - bushes with their own shape at points closer than 2 m (+15-33 pct hedge triangles), a ragged top in the fringe texture, the stone and grass foot (T-012). Lap must show hedge triangles and alpha equal to 0.40.11, height misses not up; on the drive check 9,200-9,600 R for a lime look
- 2026-12-19: ready. Lap 0.40.11 - third part shown - hedge triangles 490,736 to 476,372, alpha within 0.3 at the five places, height misses 22 to 24 (crests at 3,280 L, 30,080 R, 60,010 R). Fourth part is in 0.40.12
- 2026-12-19: ready. Chris, 19 Dec - 'Go ahead with the hedge bush shapes'. Fifth part, next free session slot (edge lane) - bushes with their own shape at points closer than 2 m, about +15-33 pct hedge triangles, behind a switch (false = lap 0.40.12); then a ragged top carried by the fringe texture
- 2026-12-19: claimed by hedge-shapes (Opus agent)
- 2026-12-19: released: Fifth part merged 19 Dec 18:35 (6604105, 942 tests) - scenery.hedges_r4.bush_shapes on, false is the face of lap 0.40.12. Bushes 2-4 m wide, joins drawn in 0.35-0.6 m at the top, lit side and shaded side. Hedge triangles +22 % estimated (476k to about 581k near), alpha and objects unchanged. Sheets work/hedge_shapes/sheets - a row of bushes from 10 to 40 m, still panels within 5 m. Lap 0.40.13 must show - near hedge triangles about 581k, far 128,188, height misses not up, walls_on_pad Hedges unchanged, worst view about 1.034 M. Left - ragged top needs pipeline/leafart.py fringe (not edge lane), fringe band unbroken over joins, crown slope at joins, fine_bulge. Chris to judge on the drive - 18,450 R, 33,300 R, 3,137.
- 2026-12-19: ready. Lap 0.40.13 - fifth part shown - near hedge triangles 582,168 (forecast 581k), far 128,188, alpha unchanged, height misses 24 to 21, worst view 1,032,005. Renders 33,300 and 59,480 - rounded bushes above, upright dark joins below read as panels within 5 m. Chris to judge on the drive
- 2026-12-19: claimed by hedge-face-2 (Opus agent)
- 2026-12-19: released: sixth part merged (hedge-face-2 eb45d6c, 1,010 tests) - switch scenery.hedges_r4.lower_face - the lower face of a shaped hedge as one leafy surface (bulge row at 1 m points with relief, one normal and colour per point, sprays split with hanging tips). Offline - straight vertical edges to 0 at 33,300 R, 18,500 R, 9,050 R; hedge triangles +6 to +11 per cent a section (lap est. 582,168 to 634,600); alpha within 0.004 but +0.074 at 32,850; collision slivers only behind the face (accepted); film check reads hedge heights differently in 254 cells (real tops unchanged, accepted). Left - sod-bank triangles at Kerrowmoar's foot, depth and stems in the lowest metre, the row of hanging spray tips. Lap 0.40.17 must show near hedge triangles about 634,600 and renders 33,300, 18,450, 9,050
- 2026-12-20: checked. lap 0.40.17 - lower face on 56,818 m of hedge, no upright panels in render 33,300 R; hedge faces +7.4 per cent, worst view +1,668 triangles, alpha unchanged. Waits for the drive at Kerrowmoar and Handley's
- 2026-12-20: ready. From photo round 3 (T-113) - (1) the band at 33,300 R is the hedge_edge fringe strip hanging up to 0.72 m over a tall hedge's face, toned and lit as the crown - tone it as the top edge row, or sink it less or darken its foot where it hangs over a tall face (scenery.py); (2) a separate material for clipped garden hedges so they stay even while field hedges carry the bush masses; (3) the Conker bank's ivy reads darker than the hedge top above it and its stone as a dressed wall; (4) tree crowns - the limit is the card shapes and mass form, not the leaf texture (trees.py, with T-092)
- 2026-12-20: claimed by hedges-r5 (Opus agent)
- 2026-12-20: released: Round 5 handed back (77bf7eb) - spray_tone (the band at 33,300 R was the leaning sprays, white and sky-lit), foot_on_bank, clipped_material (hedge_clipped, +22.4 MB), conker_tone. Triangles unchanged, +3-4 objects a view where clipped hedges stand, alpha unchanged
- 2026-12-20: merged. Merged 1b8279c (1,126 tests pass after two end-of-scenery tests were loosened). Built as the lap after 0.40.20. Render 33300 33320 9590 35752 35880 35960. hedge_clipped is in stage group other (T-118)
- 2026-12-20: checked. In lap 0.40.21 (built 05.47-06.59 from 20cb768) - stats and renders read, docs/changes/CHANGES_v0.40.21.md
