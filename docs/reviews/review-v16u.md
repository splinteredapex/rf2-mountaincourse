# Review of full-lap v16u (12 Dec 2026)

Written 12 Dec 2026, late night, by a review session (Opus; read-only; this file is its only output). Nothing was
built, exported, installed, run in the game, committed or pushed. Follows `review-v16t.md`.

v16u = v16t + the road wear layer by road type (plain overlay everywhere, `*_patched` twins in built-up stretches,
Glencrutchery Road and two data-patched runs), Kirk Michael house fronts matched by hand (`data/building_fronts.csv`,
`Scenery._fronts_by_hand`), edges judged against the map's road line so the bend eases stop dropping them, sealed
transverse joints and a clean overlay on the fresh-tarmac test stretch, and two barrier set-backs at Ramsey. Installed
in ModDev about 23:15. **v16r, v16s, v16t and v16u have not been driven**; every statement about the game below is an
estimate until Chris drives.

Read: `CLAUDE.md`, `docs/handoff.md`, `build/lap/CHANGES.md`, `build_info.yaml`, `git diff a01fea4..7328905` (config,
data, pipeline), `out/logs/build_v16u.log` against `build_v16t.log`, `film_check_v16u.log`, `export_v16u.log` (tail and
grep), `out/film_check/history.csv`, `out/film_check/v16t|v16u/accuracy*.csv`, `build/lap/objects.csv`, `buildings.csv`,
`road_age_items.csv`, `draw_budget.csv`, `centreline.csv`, the track OBJs and the `.scn` of v16u, the same files of
`out/backup/build_lap_v16t`, the written `.tdf` (identical to the installed one, `cmp`), and the overlay DDS files.

Words: **seen** = read in a file, log, mesh, render or film frame; **computed** = worked out here with throw-away
scripts (nothing saved in the repo); **estimate** = my judgement. Stations are metres along the lap.

Sources credited: the 2023 onboard lap (`work/video_2023`) and the Harrison 2025 onboard (`work/video_harrison`):
frames extracted with ffmpeg at the times `data/film_alignment.csv` gives, kept private in `out/review_v16u/film/`,
described here, never copied; OpenStreetMap (ODbL); Poly Haven and ambientCG (CC0) textures; 2025 road-works news via
`data/road_resurfaced.csv` (iomtoday, through review-v15). Renders: `tools/render_offline.py` (Blender 4.2), 14 stills in
`out/review_v16u/` (not to be committed: the 39,300 view holds partner boards).

Limits: offline renders have their own fixed sun (azimuth 215, elevation 28, `render_offline_blender.py`) and sky; they
compare builds from one place but do not show frame rate, load time, fog, pop-in or what the game's overlay blend does.
The film alignment is good to about 20 m, so a frame and a render at "the same" station can stand a few houses apart.

## 1. Summary, most important first

1. **Five builds unseen in the game** (seen: handoff). v16r to v16u are undriven; the last warm load and frame rate
   are from v12. v16u itself is close to neutral on the budgets: worst view (Full) 1,204,806 -> 1,207,784 triangles and
   **1,147 -> 1,163 objects** at 2 km (37 objects of headroom against 1,200), textures 483.5 -> 484.7 MB (381 DDS),
   meshes 12,681 -> 12,707. The handoff quotes the High-detail figure (1.16 M, 1,158); the budget is held at Full.
2. **The wear layer works as designed, and it proves the CHANGES note about Cronk y Voddy wrong** (seen, computed).
   The plain overlay has no runs or joints (row-mean spread 1.3 of 255 along the 512 m tile, against 2.0 for the
   patched twin; the patched one has repairs on 0.8 % of its pixels). At Cronk y Voddy 16,780 the two pale rectangles
   of the v16t render are **gone** in v16u with the same renderer, the same fixed sun and the same hedges
   (`tools/` unchanged since v16t). So they were the old overlay's resurfacing runs, as review-v16t said, not "the
   offline renderer's hedge shadows" as CHANGES says. The fix is right; the explanation in CHANGES should be corrected.
3. **Village roads now carry most of their "age" from rule-placed RoadAge items, near black, that no film shows**
   (seen, renders and frames; computed). Kirk Michael 23,490: a sharp dark rectangle in the right lane (rule `patch`
   23,496); 23,570-23,600: two black lines along the left lane (rule `trench` 23,586); 23,380: a black crack seal mid
   lane; Ramsey 37,690: a black longitudinal joint seal in the left lane (rule `joint_seal` 37,578). The 2023 frames at
   Kirk Michael (484.1-493.0 s) and Ramsey (762.9 s) show one clean, even grey road. Inside the patched zones there
   are 75 rule patches, 72 crack seals, 25 trenches, 13 cross trenches and 14 joint seals, every one "rule (not matched
   to the real road)". The new patched overlay itself is subtle; these items are what the eye catches.
4. **Edges after the eases: fixed, with no regression anywhere** (computed: diff of `accuracy.csv` v16t -> v16u).
   29 station-sides moved to "agree" and **none** moved away from it: Kate's 54,610-54,640 L, Kerrowmoar 33,020 R,
   Gooseneck/Guthrie's 42,420-42,470 and 42,660-42,700 L, plus 54,140-54,190 L and 59,740-59,760 L as a side gain.
   Edges 96.4 -> **96.6 %** (Mountain 97.6 -> 98.2 %), runs over 30 m 28 -> 22. Renders at 42,400 and 32,990 agree with
   the 2023 frames (bank at the kerb with the dry stone wall on its top; the tall right hedge unbroken).
5. **Kirk Michael fronts are much closer to the film; a few details remain** (seen, computed). Building-front
   agreement Kirk Michael 44 -> **47 of 57**, lap 70.3 -> **71.9 %**; 13 buildings changed between 22,800 and 24,100, all
   by `building_fronts.csv` and the fronts rule; Crosby 5,700-8,400 **identical** (250 buildings, row for row). At
   23,490 and 23,570 the left now reads as the film's terrace and white house at the pavement. Still off: the right side
   at 23,380-23,420 (houses at the pavement where the frame shows picket and timber fences in front of white houses),
   the Tack Box shop (brown boards; film white with black trim, 491.9 s) and a slate-roofed cottage drawn with a red tile
   hipped roof (23,602 L).
6. **Barrier set-backs partly done** (computed): 36,710-36,760 R now 3.2-3.4 m (film up to 5.5 m) with the hedge moved
   behind it (1.9 -> 3.7 m); 37,720 R 5.2 m. Still at the old place: 36,690-36,700 R (1.6 m) and 37,710 R (0.2 m, film
   up to 12 m).
7. **Film coverage holds** (seen, log): edge source per side L film 82.3 %, film-open 10.0, map 3.3, old log 0.2,
   rule about 4.2 %; R film 82.9, film-open 10.3, map 2.9, rule about 3.9 %; **no bare run over 100 m** on either side
   (`edge_coverage.csv` empty). Buildings the film saw present within 45 m: 89.5 % (unchanged). Export clean.

## 2. Wear layer by road type (focus 1)

### 2.1 Zone boundaries

Computed from the v16u track OBJs (each RaceSurface face's material, placed on the nearest centreline station). The
patched road is 20 runs, 12.8 km (build_info 12,805 m):

| Run (m) | Length | Place | Judgement |
| --- | --- | --- | --- |
| 0-1,546; 1,574-1,773; 1,837-2,045 | 1.95 km | Glencrutchery Road, St Ninian's, Bray Hill, Quarterbridge | Right (suburban, seal zone). Two short plain gaps (28 m, 64 m) |
| 2,358-2,996 | 638 m | Braddan Bridge | Right |
| 3,731-4,156; 4,170-4,573 | 828 m | Union Mills | Right |
| 5,744-6,732; 6,828-6,955 | 1.1 km | Glen Vine | Right; 96 m plain gap at 6,732 |
| 7,161-7,918 | 757 m | Crosby rise (data-patched 7,300-7,900 plus village) | Data row, extent estimated (2025 news) |
| 9,166-9,393 | 227 m | Houses near the Highlander | Hamlet; acceptable (estimate) |
| 10,649-10,821 | 172 m | Greeba Bridge | Hamlet; acceptable |
| 11,034-11,717 | 683 m | Gorse Lea (data-patched 11,100-11,700) | Data row, extent estimated |
| 12,153-12,318 | 165 m | Ballacraine | Right |
| 22,414-24,018 | 1.6 km | Kirk Michael | Right |
| 26,951-27,992 | 1.04 km | Ballaugh | Right |
| 37,207-39,152 | 1.95 km | Ramsey, ends before the Hairpin (39,335) | Right; the fresh stretch is not touched |
| 58,475-60,792 (4 runs) | 1.6 km | Onchan, Governor's, to the line | Right |

- **No patched stretch on open country** apart from the two data runs and three small hamlet runs inside the
  `village + farmland` style row (4,500-12,300). The Mountain 41.0-55.4 km is plain all through, the dated worn
  stretch 33rd to Kate's included (as config says).
- Not patched although built-up: **Sulby** 31.1-32.3 km (52 buildings within 25 m of the road; the style row there is
  `farmland + woods`) and **Crosby crossroads** 7,918-8,300 (detached house at 10 m, the pub at 8,268 L 3.6 m). Plain
  road is the safe default; neither the 2023 nor the 2025 frames I looked at show repairs there (estimate).
- **Seen in films, against the premise**: the 2023 frames through Kirk Michael (484-493 s) show one even grey road with
  no visible repairs or seals; Ramsey at 762.9 s the same. The patched kind rests on the 2025 patch-repair news and the
  F17 notes ("more patches in Kirk Michael, Ramsey and Glencrutchery Road"), so it is **estimated**, not seen. Since the
  overlay is subtle (2.2 below), that does little harm; the RoadAge items are the issue (section 2.4).

### 2.2 Overlay content (computed from the DDS)

| Overlay (2048 x 64 px over 512 m) | Mean | Spread of row means | Pixels under 110 |
| --- | --- | --- | --- |
| `smc_road_asphalt_Ova` (plain) | 127.4 | 1.31 | 0.01 % |
| `smc_road_asphalt_patched_Ova` | 127.4 | 2.02 | 0.81 % |
| `smc_tarmac_shaded_Ova` (plain + shaded) | 127.4 | 1.33 | 0.01 % |
| `smc_tarmac_fresh_Ova` | 127.4 | 1.26 | 0.00 % |

The plain and fresh kinds have no transverse bands; the patched one adds sparse, mild repairs (0.84-0.97 of the road's
tone in texgen). Whether rF2 draws the overlay at all is still the open drive question.

### 2.3 Grip, `.tdf` and names

- `config/surfaces.yaml`: each twin is added to its parent's surface group; no `set:` value changed (seen, diff). Grip
  per stretch is therefore unchanged.
- The written `.tdf` (byte-identical to the installed one) lists `road_asphalt_patched` with `road_asphalt`,
  `tarmac_bumpy_patched`, `tarmac_shaded_patched`, `tarmac_bshade_patched`, `tarmac_worn_patched` and
  `tarmac_rubbered_patched` in their parents' blocks. `tarmac_highgrip_patched` is not listed, but it is used on no
  face (0 m) and the first-part match of `tarmac_highgrip` would catch it anyway. The export's note that
  `road_asphalt_patched` "also contains the stock token 'asph'" is the same as for `road_asphalt` since v16e; the custom
  block comes first, so no change.
- Instance names (`.scn`): 400 RaceSurface pieces (v16t 363), 100 of them `_wp` (57 asphalt, 20 shaded, 13 bumpy,
  5 worn, 3 bshade, 2 rubbered), each on its `*_patched` material (`objects.csv`). Longest instance name in the scene 31
  characters; no duplicate names. Consistent.
- Object cost: +37 RaceSurface pieces lap-wide; the worst view (0-5 km, at 2,000) +16 objects in all. The short plain
  gaps inside built-up runs (1,546-1,574, 1,773-1,837, 6,732-6,828) each split road chunks into extra pieces for nothing:
  closing gaps under about 100 m would save a few objects where the budget is tightest (estimate).

### 2.4 Cronk y Voddy and the road marks people will see

- **Cronk y Voddy 16,780**: v16t render, two pale rectangles across both lanes 30-50 m ahead; v16u render, plain road.
  Same renderer, sun and hedges, so the rectangles were the overlay (seen). The 2023 frame (358.1 s) shows plain road.
- **Kirk Michael 23,490** (v16t and v16u renders alike): a sharp-edged dark rectangle about 3 x 2 m in the right lane
  (rule `patch` 23,496). **23,570**: two black lines along the left lane (rule `trench` 23,586). **23,380**: the near-black
  meandering crack seal review-v16t noted (rule `crack_seal` 23,385). **Ramsey 37,690**: a black joint seal down the
  left lane (rule `joint_seal` 37,578). None of these is in the frames (seen). Their tone is near black against a
  mid-grey road, so they read as paint or tar, not as old repairs (estimate).
- Under trees (Kerrowmoar 32,990, 36,690) pale patches remain on plain road where no RoadAge item stands; most likely the
  renderer's sun through the canopy or gaps between `TreeShadow` decals (not traced; not a v16u change).

## 3. Kirk Michael fronts (focus 2)

`data/building_fronts.csv` has 15 rows, each tied to a 2023 film time and marked "distance estimated". Log line: 9 by
hand (2 added, 7 moved), plus the fronts rule. Buildings v16t -> v16u (computed, `buildings.csv`, edge distance m):

| Station | Side | v16t | v16u | Film (2023), seen in frames here |
| --- | --- | --- | --- | --- |
| 23,124 | L | 8.7 | 5.5 | former bank with a paved forecourt (483.9 s) |
| 23,170 / 23,175 | R | 3.7 / 3.6 | 2.3 / 2.2 | cream terrace at the pavement (484.7 s): **agrees** |
| 23,501 | R | 1.9 cream | 1.9 blue-grey | grey-blue house at the pavement (490.8 s) |
| 23,523 | R | 3.8 (film-added) | removed | wall and fence, no house (491.2 s): **agrees** |
| 23,528 | L | 6.8, 1 storey | 3.5, 2 storeys | white cottages, porches, low wall and small gardens (491.2 s): **agrees** |
| 23,535 | R | none | 2.3 added | white two-storey house at the pavement (491.2-491.4 s): **agrees** |
| 23,548 | R | 7.8 | 2.3, 3 storeys | brown-stone house, door at the pavement by the zebra (491.6 s): **agrees** |
| 23,602 | L | 4.5 bungalow | 2.3, 2 storeys | white two-storey cottage at the pavement (492.4 s): **agrees in place**; roof drawn red tile hipped, film grey slate |
| 23,616 | L | 3.0 | 2.3 | cream gable with door at the pavement (492.6 s) |
| 23,638 / 23,653 | R | none / -2.7 | 1.8 / 1.8 | cream house and white cottage at the pavement (493.0-493.2 s); the v16t house overlapping the road is fixed |

- Renders 23,490 and 23,570, v16t against v16u: the left side changes from low cottages behind grass to a
  continuous two-storey frontage at the pavement, as the frames show. The right side at 23,490 now runs blue-grey house,
  wall, white house, brown-stone house, in the film's order.
- **Still off** (seen, frames and checker rows): 23,380-23,420 R, houses at 1.0 m in the build where the frame (488.7 s)
  shows a white picket fence and a timber panel fence in front of white houses (`accuracy.csv` 23,400 R "wrong",
  23,420 R "missing"); 23,560-23,570 R still "far" (the house is drawn at 23,544-23,553 and the film row sits 10 m on:
  inside the alignment error, probably fine); the whitewashed rubble wall at 23,507-23,527 R is drawn in grey stone;
  the Tack Box (about 23,575-23,600 R) is drawn in brown boards where the film shows white walls, black frames and a
  black name board (491.9 s); a blue tarpaulin barrier at 23,170 L where the frame shows the open car park
  (`accuracy.csv` "extra").
- Small data points: by-hand rows write storeys as `2.0` / `3.0` in `buildings.csv` where every other row writes `2`
  (harmless if read as a number); CHANGES gives the cream terrace as 2.9 -> 2.3 m, the log 3.7 -> 2.3 m; and the top
  bullet "Kirk Michael fronts: not changed" is stale (the section below says they were).
- Crosby: 5,700-8,400 identical between builds (seen); 8 of 9 film building rows agree in both.

## 4. Edges, fresh joints and set-backs (focus 3)

| Place | v16t | v16u | Evidence |
| --- | --- | --- | --- |
| Below Kate's 54,610-54,640 L | wall 3.7-7.3 m (missing) | bank 1.3 m, wall behind | accuracy rows; render 54,570 carries the bank to the bend. Mapped wall at 3.7-4.1 m behind the bank top near 54,630-54,640: not visible in the render |
| Kerrowmoar 33,020 R | wall 7.0 m (missing) | hedge 0.2 m | accuracy; render 32,990 shows the hedge unbroken; 2023 frame 669.2 s the same |
| Gooseneck/Guthrie's 42,420-42,470, 42,660-42,700 L | missing | bank 0.5-1.3 m, wall 5.7-7.2 m | render 42,400 against frame 891.9 s: gorse bank at the road, dry stone wall on top, fence and moor right. The wall renders as a smooth grey block where the film has rough dry stone (not a v16u change) |
| Fresh joints | none | `joint_seal_across` at 39,335 and 39,855 | computed: the `tarmac_fresh` faces run 39,335-39,855, so each joint sits on the material change. Render 39,780: the lanes are clean (v16t had pale scribbles) and a thin joint line shows at the far end; the near joint is on the Hairpin apex, out of the 39,300 view |
| 36,690-36,700 R | barrier 1.6 m | 1.6 m | film "blue tarpaulin barrier in front of bungalow gardens", up to 5.5 m. Render 36,690: the barrier steps back at 36,710 |
| 36,710-36,760 R | 1.4-1.9 m | **3.2-3.4 m**, hedge 3.7 m | |
| 37,710 R | 0.2 m | 0.2 m | film up to 12 m (grass strip by a widened road) |
| 37,720 / 37,730 R | 1.4 / 1.4 m | **5.2 / 2.0 m** | |
| 37,740-37,750 R | 1.4-1.5 m, wall 2.1 m | same | film wall at 2.5 m: right |

## 5. Kerrowmoar chapel house (focus 4)

- 2023 frame at 669.2 s (32,990): the chapel's pale gable stands at the left edge beyond the bend behind a narrow kerbed
  strip and a clipped hedge; the Harrison 2025 frame (547.2 s) is mostly windscreen but shows a pale gable on the
  left at the same point. **Confirmed: it stands at the kerb**; the partial ease is the right call (seen).
- The build has it at 33,012 L, **0.7 m** from the edge, as `kind: barn`, `pebbledash_grey`. Render 32,990: it reads
  as a large, windowless white block. The film note on the same row says "small grey rendered/stone chapel with
  pointed arch windows". A landmark the rider passes at 160 kph a metre away should look like a chapel (estimate).

## 6. Performance, export and load

| | v16t | v16u | Budget |
| --- | --- | --- | --- |
| Worst view, triangles (Full) | 1,204,806 at 2.0 km | 1,207,784 at 2.0 km | 1.5 M |
| Worst view, objects (Full) | 1,147 | 1,163 | 1,200 |
| Worst view, High | 1,156,050 / 1,142 | 1,158,428 / 1,158 | |
| Next worst 5 km blocks | 1,028,371 / 911; 1,016,346 / 919 | 1,028,863 / 912; 1,019,624 / 922 | |
| Lap triangles, meshes | 12,146,360; 12,681 | 12,161,100; 12,707 | |
| Materials in the GMT export | 173 | 179 | |
| Textures | 483.5 MB, 374 DDS | 484.7 MB, 381 DDS | 1 GB |
| Collision | 1,336,086 triangles | 1,335,714 (about 81 MB) | |

- Seen in the logs. The worst view's +16 objects are part wear-twin road pieces and part scenery (trees +2,050
  triangles, parked +12, hedges, walls, crowds); `draw_budget.csv` does not split objects by kind. Headroom at the worst
  view is now **37 objects**.
- Export: "GMT done: 12707 meshes, 179 materials"; no traceback, error or "NOT SET" in 651,630 lines (grep).
- AI lap estimate unchanged at 18:56.0; vertical-g list unchanged.
- Still no warm load and no frame rate since v12.

## 7. Reliability

| Item | State | Evidence |
| --- | --- | --- |
| Film coverage report (CLAUDE.md) | **Done** | log line 18: per-side shares as section 1 item 7; 0 bare runs over 100 m |
| Edge regression check between builds | **Not automated** | done here by hand (accuracy diff: 29 better, 0 worse). Review-v16t plan 2 asked for it in the build |
| CHANGES accuracy | **Three slips** | the Cronk y Voddy explanation (section 2.4), the stale "Kirk Michael fronts: not changed" bullet, the 2.9 m figure |
| Handoff budget figure | Quotes High, not Full | section 6 |
| Generated files edited by hand | None found | the diff touches `config/`, `data/`, `pipeline/` and docs |
| Crowd in front of the edge | Same | crowd 5 of 31,451, marshal 1 of 402, stand 1 of 960 (log) |
| Survey alignment | Unchanged | worst km median 72 m; 0 km failed |

## 8. Previous findings: state now

| Source | Finding | State | Evidence |
| --- | --- | --- | --- |
| v16t 1 / plan 1 | Nothing seen in the game | **Open, worse** (five builds) | handoff |
| v16t 2 / plan 3 | Overlay macro paints runs and cracks everywhere | **Fixed** | 2.2, 2.4 |
| v16t 3 | Fresh stretch: no sealed joints, old overlay on it | **Fixed** | section 4 |
| v16t 4 / plan 2 | Edge holes after the eases (Kate's, Kerrowmoar) | **Fixed**, plus Gooseneck | section 4; accuracy diff |
| v16t 4 | Barregarrow ±0.9 g crest | Open (waits for the drive) | |
| v16t 5 / plan 6 | Kirk Michael fronts 6-9 m back | **Mostly fixed** (44 -> 47 of 57) | section 3 |
| v16t 6 / plan 7 | Set-backs 36,721 and 37,716 R | **Partly** (36,710-36,760 and 37,720 done; 36,690-36,700 and 37,710 not) | section 4 |
| v16t 4.2 | Near-black crack seal at Kirk Michael 23,380 | **Open**, and the same tone on rule patches, trenches and joint seals in every village | 2.4 |
| v16t 4.6 | Hedges at Cronk y Voddy and Kerrowmoar as 2.5-3 m flat slabs | **Open** | 2023 frame 358.1 s shows a low, uneven hedgerow bank on the left with the fields visible over it, grass bank and dirt verge right; render 16,780 has tall flat-topped hedges on both sides |
| v16t plan 8 | CHANGES wording (junction radii, AI pace) | Not seen in v16u CHANGES | |
| v16t plan 9 | Moor colour, Verandah wall, Guthrie's barrier | Open | |
| v16t plan 10 | Junction radii | Waits for the drive | |

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the TT Mountain Course
possible, at pass/fail frame rate and load time.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | No warm load or fps since v12; five builds of unseen change (v16s: +198 MB DDS, +1.4 M triangles, smooth normals, 37,500 moor cards; v16t, v16u near neutral). 37 objects of headroom at 2 km | 6 |
| 2 | **Nothing since v16q seen in the game** | Colour, PBR road and whether the wear overlay draws at all, far-land haze, moor colour, the fresh A/B, road shapes (Barregarrow crest, Crosby, eases), AI pace 20 s quicker | 1 |
| 3 | **Village road marks** | Rule-placed RoadAge patches, trenches, crack and joint seals at near-black tone in every village, where the 2023 frames show clean, even road; the patched overlay in villages is itself estimated | 2.1, 2.4 |
| 4 | **Roadside vegetation form** | Country hedges drawn as tall flat-topped slabs (Cronk y Voddy, Kerrowmoar, Ramsey) where the films show low, uneven hedgerows on banks with fields visible over them; dry stone walls drawn as smooth blocks | 2.4, 4, review-v16t 4.6 |
| 5 | **Village fronts and building identity** | Fronts 71.9 % lap-wide; Kirk Michael right side 23,380-23,420 fences, the Tack Box colour, roof materials; the Kerrowmoar chapel drawn as a windowless barn; Parliament Square, the Raven, Ballaugh houses as review-v16t | 3, 5 |
| 6 | **Road shape to feel** | Barregarrow ±0.9 g in 90 m (estimated crest); junction corner radii; Kerrowmoar still a kink (held by the chapel, now confirmed) | review-v16t 3 |
| 7 | **Fresh against old surfacing** | One stretch drawn and joined right; the films' other fresh runs wait for the A/B verdict | 4 |
| 8 | **Race furniture placement** | 36,690-36,700 R and 37,710 R barriers at the kerb where the film has them 5-12 m back; rubber still car tracks | 4 |
| 9 | **Mountain detail** | Moor straw where June is green; Verandah wall; Guthrie's white barrier | review-v16s, v16t |
| 10 | **Light and depth** | No shadows from walls, hedges, buildings, crowd; scene fog untested | review-v16s |
| 11 | **Pits, AI, package** | Pit waypoints, AI pace reference, `.rfcmp` | review-v16q |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Who | Item | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris | **Drive v16u** (it holds v16r to v16t) | Warm load; fps at 2 km, Glen Helen, Ramsey, Windy Corner (Medium and Max shadows); then: is the wear overlay visible at all (Kirk Michael against Cronk y Voddy), the village road marks, Kirk Michael 23.1-23.66 km both sides, Kate's bank 54,600-54,660 L, both fresh joints, Barregarrow at speed | A "Run" section with figures and captures | S | none |
| 2 | Main session, now | **Village RoadAge items to the films** | In patched zones keep only film-matched items, or thin the rule items hard (a few per km) and lift their tone to about 0.85-0.95 of the road (old repairs) instead of near black; leave gullies and covers. Same for the rule joint seal in Ramsey | Renders at 23,380, 23,490, 23,570, 37,690 against the frames | S | none (fewer objects) |
| 3 | Main session, now | **CHANGES and handoff corrections** | Cronk y Voddy: the rectangles were the old overlay (the fix removed them); drop the stale "Kirk Michael fronts: not changed" bullet; quote the Full-detail budget (1.21 M, 1,163) | | S | none |
| 4 | Main session | **Close short plain gaps inside wear zones** | Raise `wear_layer.pad_m` or add a closing step for gaps under about 100 m (1,546-1,574, 1,773-1,837, 6,732-6,828) | Worst-view objects down a few; `RaceSurface` count | S | lowers objects |
| 5 | Sector owner | **Kirk Michael, last details; Kerrowmoar chapel** | 23,380-23,420 R: fences and gardens before the houses (check the frame at 488.7 s and the rows 23,400-23,420 R); Tack Box white with black trim; slate roof at 23,602 L; whitewashed wall 23,507-23,527 R; chapel 33,012 L as a chapel (gable, pointed windows) in `building_fronts.csv` or the landmark list | Building fronts at Kirk Michael 50 of 57; render 32,990 | S-M | none |
| 6 | Main session | Barriers still at the kerb | 36,690-36,700 R and 37,710 R to the film's set-back, as done at 36,710-36,760 | accuracy rows | S | none |
| 7 | After 1 | **Hedge form on country roads** | Where the survey says hedge on bank under about 1.5 m (Cronk y Voddy, Ballaugh to Sulby), draw a lower, uneven hedge top with gaps, not a 2.5-3 m slab; measure triangles first | Renders 16,780 against frame 358.1 s; worst view stays under 1,200 objects | M | some |
| 8 | Chris decides, then main session | Fresh tarmac lap-wide; Barregarrow climb-out; junction radii | As review-v16t plan 4, 5 and 10 | Drive | M | none |
| 9 | Main session | Edge regression check in the build | Diff each station-side's verdict against the last build's `accuracy.csv`; print the ones that left "agree" | Log line | S | none |

**Order.** 1 is the only thing that moves ranks 1 and 2, and five builds now wait on it. 2, 3, 4 and 6 are cheap and
safe now and remove the road marks the films contradict. 5 and 7 are the next visible gains. Do not add foliage, cards
or far-view detail before 1.
