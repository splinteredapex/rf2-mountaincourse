# Verges and ground cover at the feet of hedges, banks and walls (T-012)

**Living.** 19 Dec 2026, edge lane. Part 1 (branch `verges`) is in lap 0.40.15; part 2 (branch `verges-2`: the skirt
and the band, below) is section builds only, no game run, not in a lap build yet.

Within 5 m of the road the foot of every hedge, sod bank and rural wall met flat ground on a hard line (Chris, 19 Dec:
hedges "too blocky and underdeveloped, especially vs road"; review-v0.40.4 finding 5). This adds the growth the films
show at those feet, fern over three bank faces, and breaks up the long-grass "boards" at 57,000 the coordinator found in
lap 0.40.12 (`work/review_builds/v0.40.12/r_57000.png`).

## What the films show (SEEN)

`data/verge_survey.csv` (560 rows, append only): the 2023 onboard every 250 m (0-40,750 and 55,500-60,500, both sides)
and Harrison 2025 every 500 m, read from sheets of the exact frames. Late May and June films only (the April car film
was not used: the growth is shorter then). Every row is marked SEEN with film and time; `confidence` low and `strip`
unclear rows are not used. Harrison is mostly unusable at the verge (100 of 186 sides unclear); where both films were
read (85 sides), 73 agree.

- **Long grass 0.3-1 m** at the foot of rural hedges and banks, median 0.5 m high and 1 m wide, with fern and bracken in
  it in the glens: fern rows at 14,000 L, 15,300 L, 15,750 R, 18,500 L, 19,500 R and 59,610-59,750 L.
- **No umbellifers in race fortnight.** The white in the hedges is hawthorn blossom; cow parsley appears only on two
  uncertain rows (11,750 L, 30,000 R). The strip draws it only where a row flags it (`umbel`).
- **Nothing in the villages**: pavement or building fronts (rows `none`).
- By stretch (2023 rows): 0-2 km 13 of 16 none; 2-6 km long 15, none 11; 6-12 km none 21, long 15; 12-20 km long 40,
  fern 6; 20-27 km long 27; 27-33 km short 14, long 18; 33-40.9 km none 24, long 19; 55.4-60.8 km long 27.
- **Laurel Bank (13,250-13,750 L) is not a fern bank.** The 2023 frame is shaded, but it and the 2022 car film show
  ivy, moss and dark leaves over rock. No fern bank was drawn there; the foot strip (long grass) is.
- **57,000 (Brandish to Hillberry)**: long grass about 0.5 m, 0.8 m in places, an even sward with soft broken tops, not
  upright 1-1.5 m sheets.

## What is drawn

`pipeline/verge_foot.py`, called from `Scenery` after the hedges (`pipeline/scenery.py`). Kind `NearTufts` (160 m draw,
LOD switch 60 m, 30 m cells, Full detail, no shadow), material `veg_hedge` (atlas from `pipeline/hedgeart.py`); no new
texture or object kind.

- **Edges**: hedges, sod banks (`bank`, `moor_bank`, `rock`, at least 1 m wide, not a crest), and stone walls
  (`walls: true`), with their foot at the ground (base 0.3 m or less).
- **The strip at each 10 m**: the most trusted film row within `hold_m` 130 m (a `none` row holds only within `near_m`
  80 m); where no row holds, the rule (ESTIMATED): long at an uncut hedge or bank, short at a clipped hedge or wall.
- **Cards**: a back row of single-sided grass cards every 0.45 m, 0.75-1.05 m wide, turned 0.25-0.6 rad off the road
  line in alternate directions (crossed, not in a row of boards), heights drawn per card from the row's height class
  (long 0.45-0.9 m, short 0.15-0.3 m, fern 0.5-0.85 m), so the tops and ends are ragged; fern tufts in it (22 % in long,
  55 % in fern rows); a shorter front row every 0.9 m on open ground. Where a bank's foot is at the road edge the back row
  stands on the lower face (0.06-0.16 of its height), 0.1 m clear of the edge.
- **Fern banks** (`fern_banks`, each entry with its own `enabled` and numbers): male-fern cards in rows up the face,
  battered 0.2 m a metre, shaded x0.8. Glen Helen 15,230-15,440 L (SEEN 2023 321.0-324.9 s): seven rows 0.1-2.2 m every
  0.35 m. The Nook lane 59,590-59,720 L (SEEN 2023 1231.8-1234.4 s), thinned for frame rate (coordinator, 19 Dec: 59,700
  is the lap's highest leaf overdraw, 17.38 screens, check limit 17.51): two rows (0.15 and 0.7 m) every 1.2 m of smaller
  fronds (0.8-1.05 m wide, 0.6-0.9 m high), all fern (`fern_share` 1.0), and no foot strip under them (`replace_strip`).
  It reads as faint fronds scattered over the lower bank, not the film's full cover; the full bank cost +1.8-2.0 screens.
- **LOD1**: every third back card (fern banks: rows 1-3) to the 160 m draw. A cell this adds to whose LOD0 is not at least
  3 times its LOD1 (or 40 triangles) keeps LOD0 alone, because the race-board plant guard cuts LOD0 and LOD1 apart and can
  flip a small pair (rf2_files refuses it).
- **Colour**: the hedge atlas' grass and fern, tint (0.95, 0.95, 0.88); no lime. 9,590 R (the sunlit hedge that renders
  lime) gets nothing new: the hedge stands at the kerb.

**Guards** (each card's corners are tested before it is drawn, and audited after): never within `clear_m` 0.3 m of the
road edge on the ground (`face_clear_m` 0.1 m on a bank face); never on a pavement row (`Scenery.pav`), a junction row
(`junc`), a give-way or gate mouth (`mouth_gw`), tarmac or a side road; never within `sign_clear_m` 4 m of a sign's row;
nothing in 2,000-2,500 (the lap's busiest view) or on the Mountain 40,900-55,400 (its own moor verge work).
`Scenery.mouth` was not used: it marks 5 rows round every mapped way within 9 m and blanked 513 m of 18.2-18.8 km.

**57,000 ragged fringe** (`rough_verges_survey.lush.sward.ragged`, in `Scenery._rough_sward`): the lush rough-verge sward
cards are lowered to 0.6 of their height (SEEN: 0.5 m, 0.8 m in places), their height wanders 35 % over 2-6 m
(ESTIMATED), every run's ends taper over 1.6 m to 0.15 (ESTIMATED), and the row wanders 0.6 m in and out (ESTIMATED).
Its own random stream, so nothing else moves. `false` = lap 0.40.12.

## Switches (`config/course.yaml`)

| Switch | Default | false restores |
|---|---|---|
| `scenery.verge_foot.enabled` (with `fern_banks`) | on | lap 0.40.12/13: no strip, no fern banks |
| `scenery.rough_verges_survey.lush.sward.ragged.enabled` | on | lap 0.40.12/13: the upright sward cards |
| `scenery.verge_foot.skirt.enabled` (part 2) | on | lap 0.40.15: no skirt on a hedge at the kerb |
| `scenery.verge_foot.band.enabled` (part 2; `band.cards`, `band.ground`) | on (ground off) | lap 0.40.15: the strip alone |

## Proofs (section builds of the final code; sections 1.85-3.3, 8.8-10.0, 13.0-14.0, 15.0-15.8, 18.2-18.8, 26.4-27.1, 32.6-34.0, 56.6-57.4, 59.3-59.95)

- **Switches off**: `scenery.obj`, `track.obj`, `lod1.obj` byte-identical to the base (`grip-and-events` 6604105) on all
  nine sections (rechecked on 15.0-15.8, 59.3-59.95 and 56.6-57.4 with the final code).
- **Switches on**: `track.obj` byte-identical on all nine; the collision set (every .scn instance with CollTarget or
  HATTarget, 60-167 per section) has the same names and the same face geometry on all nine. No rf2_files lint fault.
- **Clearance** (`python pipeline/verge_foot.py check build/<section>`, and `tests/test_verge_foot.py`): 16,318 cards
  over the nine sections, 0 nearer the edge than their clearance, 0 on a guarded row; the nearest 0.095 m (a bank face,
  face_clear_m 0.1 within rounding), 0.22-0.32 m on the ground.
- **Strip drawn**: 5,127 m of strip over 17.2 km of sides (30 %); 2,972 m from a film row (58 %), 2,156 m by the rule. The rest
  was dropped: no room between the road edge and the foot (hedges and walls at the kerb), pavement, mouths, signs.

## Cost

Alpha in screens (`tools/alpha_cost.py`, three 1920 x 1080 screens, all kinds), triangles and objects in that view:

| Place | base | on | rise |
|---|---|---|---|
| 13,500 Laurel Bank | 14.51 · 123,848 · 31 | 14.74 · 124,310 · 31 | +0.23 |
| 13,850 Laurel Bank | 11.54 · 55,932 · 20 | 11.77 · 56,612 · 20 | +0.24 |
| 15,250 Glen Helen | 8.88 · 156,572 · 45 | 11.04 · 160,454 · 48 | +2.16 (fern bank) |
| 15,300 Glen Helen | 10.92 · 150,884 · 43 | 13.02 · 154,400 · 44 | +2.10 (fern bank) |
| 15,400 Glen Helen | 9.70 · 150,116 · 44 | 11.28 · 152,354 · 44 | +1.59 (fern bank) |
| 18,500 | 2.46 · 77,096 · 35 | 2.51 · 78,288 · 35 | +0.06 |
| 26,750 | 8.42 · 144,010 · 52 | 8.57 · 144,502 · 53 | +0.16 |
| 32,850 Kerrowmoar | 14.92 · 255,500 · 50 | 14.92 · 255,500 · 50 | 0 |
| 33,300 | 5.86 · 145,902 · 48 | 5.82 · 145,946 · 48 | -0.04 |
| 9,050 | 9.65 · 235,142 · 52 | 9.85 · 235,704 · 52 | +0.21 |
| 9,590 | 3.73 · 122,636 · 28 | 3.75 · 123,180 · 30 | +0.02 |
| 57,000 | 1.23 · 75,228 · 42 | 0.98 · 75,924 · 43 | -0.25 (ragged: lower cards) |
| 59,610 Nook | 15.35 · 189,902 · 39 | 15.59 · 190,368 · 40 | +0.24 (thinned fern bank; full bank was +1.97) |
| 59,650 Nook | 14.32 · 188,970 · 39 | 14.55 · 189,390 · 39 | +0.23 |
| 59,700 Nook | 15.94 · 170,360 · 35 | 16.13 · 170,866 · 35 | +0.19 (thinned; full bank was +1.79) |
| 59,850 Governor's | 16.50 · 190,168 · 43 | 16.52 · 190,618 · 43 | +0.02 |
| 2,250 Braddan | 9.68 · 204,096 · 41 | 9.68 · 204,096 · 41 | 0 |

- **The strip alone costs about 0.2 screens** (about 0.04 ms on the rigs, ESTIMATED by performance.md's 0.2 ms a
  screen). **Glen Helen's fern bank costs about 2 screens** (about 0.4 ms) over the 300 m round it, accepted (13.0 at
  15,300, well under the lap's highest). **The Nook's is held to +0.24** (59,700 is the lap's highest leaf overdraw).
  Nook variants on 59.3-59.95 (rise at 59,610 / 59,700): bank off +0.23 / +0.15 (the strip); strip replaced, no fern
  +0.01 / +0.01; three rows every 0.9 m +0.49 / +0.53; two rows every 1.2 m +0.25 / +0.24 (with 15 % grass, +0.30 / +0.24 all fern);
  the same with smaller fronds (shipped) +0.24 / +0.19.
- **Per view** (`tools/view_budget.py`, 50 m steps): objects in the busiest view unchanged on all nine sections;
  triangles in the busiest view +0 to +3,882 (Glen Helen). Braddan 2,000-2,200 (the lap's busiest) unchanged.
- **Lap estimate** (ESTIMATED from the nine sections, 8.6 km): build triangles +43,592 (LOD0 and LOD1), objects +30.
  Over about 45.7 km of lowland lap: about +160,000 triangles and +160 objects lap-wide (30 m cells that had no
  NearTufts), a few thousand triangles in any one view. No texture added.

## Sheets (private, `work/verges/sheets/`)

Films above, base and on below (offline renders, 0.9 m eye, centre and side screen): s_33300R, s_18500R, s_9050R,
s_15300L, s_59610L, s_13450L, s_26750L, s_9380R (ivy wall), s_2560L (wall foot), s_57000L, s_9590R.

- **Changed, and closer to the films**: 15,300 L (fern and grass over the bank face; the film's cover is denser),
  59,610 L (faint fronds over the lower bank, marginal; the film's bank is fully covered, ours is thinned for frame rate), 13,450 L (long grass at the rock
  foot), 18,500 R (clumps along the hedge foot), 2,560 L (long grass at the wall foot), 57,000 L (the sheets of grass now
  lower, broken and tapered).
- **Unchanged**: 33,300 R, 9,050 R, 26,750 L, 9,380 R and 9,590 R. Our hedge or wall stands within 0.45 m of the edge
  there, so there is no room on the ground; at 9,380 R the film agrees (ivy to the kerb).
- **Weak**: the strip reads as separate clumps in a line at 18,500 R, not a continuous band; the far right at 57,000
  (above the fence) still shows a row of upright cards (another kind, not changed here).

## Part 2 (19 Dec, branch `verges-2`): the skirt at the kerb and the band

**Skirt** (`verge_foot._skirt`). Where a hedge (or the sod bank under a hedge) stands within about 0.45 m of the road
edge, the strip finds no ground, so the lower face showed as upright dark panels meeting the tarmac on a hard line
(Chris after 0.39.1; lap 0.40.13 `work/review_builds/v0.40.13/r_33300.png`). The skirt stands long-grass cards (30 %
fern where the row says fern) every 0.25 m along that face. Each card is 0.4-0.9 m high, scaled by the row's height and
capped at 0.45 of the hedge's height. Each is rooted just in front of the face, at the ground for a hedge or 4-12 % up
the bank's face for a hedge bank, with its top leaning 0.05-0.2 m out. It is drawn only where the survey row within
near_m 30 m is long grass or fern (clipped or "none" means no skirt; umbellifers and bramble count as long), or by the
rule where there is no row (ESTIMATED). No card corner comes nearer the road than the hedge's own face at its bulge, nor
than clear_m 0.25 m (past the kerb blocks' top at 0.175 m). There is none on pavement, in a mouth, at a sign, on the
Mountain, or where the face overhangs by more than 0.2 m. The tint is the strip's, so there is no lime. Every number is
ESTIMATED.

**Band** (`verge_foot._band`). Where the survey row is SEEN long grass or fern at least 1 m wide, rows of wider
long-grass cards (1.0-1.4 m wide, 0.3-0.6 m high, every 0.6 m, rows 0.55 m apart) fill the verge from the foot to
0.25 m off the road edge (at most 2.5 m). The 2023 onboard at 387.8 s shows unbroken long grass and fern from the
tarmac edge to the hedge foot at 18,500 R (SEEN). An optional ground strip of the banks' sod (opaque, no alpha) can go
under the cards: `band.ground`, **off** by default (see the variants).

**Where they land** (section builds, final code):

| Section | Skirt | Band |
|---|---|---|
| 32.6-34.0 | 1,074 cards over 269 m (33,200-33,900 R, the hedge bank at the kerb) | none |
| 59.3-59.95 | 7 cards (59,872-59,876) | none |
| 18.2-18.8 | none | 188 m, 605 cards (18,360-18,639) |
| 1.85-3.3 | none | 354 m, 1,693 cards (2,508-3,129; none in 2,000-2,500) |
| 56.6-57.4 | none | 770 m, 1,190 cards |
| 8.8-10.0 | none | 90 m, 150 cards (9,620-9,889) |
| 13.0-14.0, 15.0-15.8, 26.4-27.1 | none | none |

The skirt lands in few places. At 9,050 R the hedge foot is 1.3 m off the edge and the film row there is "none" (bare
earth and leaf litter, SEEN), so nothing is drawn, as the film shows. At 26,750 L the hedges stand 1.0-2.0 m off the
edge, so the strip covers them. At 59,480 L our model has a stone-faced bank behind a footway (guarded), where the film
shows gorse to the kerb with grass: the model differs there. At 3,137 R there is a footway and a lawn.

**Band variants at 18,500 R** (section 18.2-18.8; renders `work/verges/sheets/p2_18500R_variants.jpg`):

| Variant | Alpha 18,400 / 18,500 / 18,600 | Triangles at 18,500 | Objects at 18,500 | Reads as |
|---|---|---|---|---|
| Cards only (shipped) | +0 / +0.284 / +0.070 | +778 | +0 | a darker continuous sward along the hedge, closer to the film |
| Ground only | +0 / +0 / +0 | +286 | +7 | hardly any change (mean pixel change about 1/255) |
| Both | +0 / +0.284 / +0.070 | +1,064 | +7 | as cards only |

The ground strip buys nothing visible for +7 objects, so it ships off behind its switch. The band still leaves a mown
lawn strip next to the edge line at 18,500 R, where the film's long grass reaches the tarmac.

**Proofs** (the same nine sections; base = `verges-2` with no part-2 keys, = lap 0.40.15's code):
- Skirt and band off: `scenery.obj`, `track.obj` and `lod1.obj` are byte-identical to the base on all nine.
- On: `track.obj` is byte-identical on all nine. The collision set (60-168 instances a section) has the same names and
  the same face geometry. There are no rf2_files lint faults, and `pipeline/hedge_bushes.py` is not changed.
- Clearance: 0 cards nearer the edge than their clearance, 0 on a guarded place. The nearest skirt card is 0.248 m off
  the edge and the nearest band card 0.311 m. `tests/test_verge_foot.py` adds a hedge and a hedge bank at the kerb (no
  skirt card nearer the road than the face) and a band case (switch off is identical).

**Alpha, base to on** (screens; `tools/alpha_cost.py`; limits +0.3, and +0.1 at 59,610-59,850 and 13,500-13,850):

| Station | Base | On | Rise |
|---|---|---|---|
| 32,850 | 14.915 | 14.915 | +0.000 |
| 33,300 | 5.820 | 5.942 | +0.122 |
| 33,750 | 8.999 | 9.001 | +0.002 |
| 9,050 | 9.853 | 9.853 | +0.000 |
| 9,300 | 4.883 | 4.883 | +0.000 |
| 9,590 | 3.750 | 3.752 | +0.002 |
| 18,400 | 2.456 | 2.456 | +0.000 |
| 18,500 | 2.512 | 2.796 | +0.284 |
| 18,600 | 5.843 | 5.913 | +0.070 |
| 26,750 | 8.570 | 8.570 | +0.000 |
| 13,500 / 13,650 / 13,850 | 14.740 / 10.183 / 11.772 | same | +0.000 |
| 59,480 / 59,610 / 59,700 | 6.549 / 15.587 / 16.131 | same | +0.000 |
| 59,850 | 16.515 | 16.519 | +0.004 |
| 2,250 / 2,700 / 3,137 | 9.684 / 4.774 / 3.919 | same | +0.000 |
| 15,300 | 13.018 | 13.018 | +0.000 |
| 56,800 / 57,000 | 1.809 / 0.982 | 1.877 / 0.982 | +0.068 / +0.000 |

The busiest rise, +0.284 at 18,500, stands in one of the cheapest views measured (2.8 screens). Lap-wide (ESTIMATED from
the nine sections, about a fifth of the lowland sides): about +4,700 faces there, so roughly +25,000 faces, +50,000
triangles and a handful of objects over the lap. No texture is added.

**Sheets** (`work/verges/sheets/`, private; film above, base and on below, 0.9 m eye, with the 0.40.12 textures):
p2_33300R, p2_9050R, p2_26750L, p2_3137R, p2_18500R (+ p2_18500R_variants, zoom_18500_ground), p2_59480L, p2_9300R.
- 33,300 R: a ragged fringe of grass tufts now breaks the hard line where the hedge bank meets the verge. It is
  modest: from the driver's eye the hedge above still reads as upright panels.
- 18,500 R: the band reads as one darker sward from the hedge to about a metre off the edge line, not separate
  clumps. It is closer to the 2023 film, but a mown margin remains at the edge.
- 9,050 R, 26,750 L, 3,137 R, 59,480 L, 9,300 R: unchanged (reasons above). There is no lime at 9,200-9,600 R.
- The panels: the skirt fixes the foot only where our hedge is at the kerb. The blocky panel look of the hedge body
  above 0.8 m is the hedge's own mesh (`hedge_bushes.py`, the objects or edge owner), not the verge.

## What is left

- The hedge body still reads as panels above the skirt: a hedge-mesh task, not a verge one.
- 59,480 L: the film shows gorse to the kerb with grass, our model a stone-faced bank behind a footway (edge data).
- The band leaves a mown margin at the edge line where the film's long grass reaches the tarmac (18,500 R): a
  narrower clear_m for band cards on SEEN rows, if the edge line is clear of them.
- The skirt follows the 250 m survey rows (near_m 30 m around a "none" row); more film rows would place it better.
- The survey stops at 250 m steps; the rule fills 42 % of the strip. More film rows would replace it.
- Fern bank density and colour against the film in the game's light; `fern_banks` cost if the fps run is short.
- Cells this adds LOD1 to that were too small keep LOD0 alone to the 160 m draw (lod1_dropped_cells 1-5 a section).

## To check in the next lap build

NearTufts triangles and objects lap-wide; `verge_foot` stats in the build log (cards, in_guard 0, by_basis_m);
`python pipeline/verge_foot.py check build/lap`; alpha at 13,850, 15,300, 59,700, 59,850; renders at 15,300 L,
59,610 L, 18,500 R, 13,450 L, 2,560 L, 57,000 L; in the game, the fern banks and the grass at speed (shimmer, lime).
Part 2: `skirt_cards` and `band_cards` in the stats; alpha at 18,500 (+0.28 over 0.40.15) and 33,300 (+0.12);
renders at 33,300 R (the skirt at the hedge-bank foot) and 18,500 R (the band); at speed, whether the band shimmers.
