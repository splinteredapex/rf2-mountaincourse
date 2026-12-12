# Review of full-lap v16t (12 Dec 2026)

Written 12 Dec 2026, evening, by a review session (Opus; read-only; this file is its only output). Nothing was
built, exported, run in the game, committed or pushed. Follows `review-v16s.md`, `road-surface-v16s.md` and
`road-shape-v16s.md`.

v16t = v16s + barriers in the films' colours, road age cut to the films, a fresh-tarmac A/B stretch (Ramsey Hairpin to
Waterworks), village fronts at the pavement, the Glen Helen barrier on its verge, flag panels only where seen, film
padding and a big screen, two barrier set-backs, and the approved road-shape fixes (seven eases, Kerrowmoar partly,
Crosby jump moved, Barregarrow compression and climb-out, Ballacrye, AI line solver). Installed in ModDev about 18:30.
**v16r, v16s and v16t have not been driven.** Chris asked to assume v16s is good and push on; every statement about
the game below is an estimate until he drives.

Read: `CLAUDE.md`, `build/lap/CHANGES.md`, `git log 44f1287..HEAD` and its config, data and pipeline diff,
`docs/flow-check.md` "Road shape fixes (12 Dec)", the three v16s reviews, `out/logs/build_v16t.log` against
`build_v16s.log`, `export_v16t.log`, `install_v16t.log`, `out/film_check/history.csv`, `out/film_check/v16s|v16t/
accuracy*.csv`, sheets 05, 06, 08 and 09 of v16t, `build/lap/road_age_items.csv`, `ai_line.csv`, `centreline.csv` and
`draw_budget.csv` of both builds (v16s from `out/backup/build_lap_v16s`).

Words: **seen** = read in a file, log, mesh, render or film frame; **computed** = worked out here with throw-away
scripts (nothing saved in the repo); **estimate** = my judgement. Stations are metres along the lap.

Sources credited: the 2023 onboard lap and the Harrison 2025 onboard (frames private, in `out/film_check`, described
here, never copied); the 2016 Higgins record-car film via `docs/film-2016-higgins.md` and `docs/flow-check.md`;
the 2026 explainer drone samples via `docs/film-2026-explained.md`; OpenStreetMap (ODbL); Poly Haven and ambientCG
(CC0) textures. Renders: `tools/render_offline.py` (Blender 4.2) under `out/renders/review_v16t/` (not committed:
some views hold partner boards).

Limits: offline renders have their own sun and sky (a blue cast on the road of about +20 in blue over red in every
render, so compare tone between renders, not hue); no frame rate, load time, fog, shadow or pop-in can be judged.

## 1. Summary, most important first

1. **Four builds unseen in the game** (seen: handoff, logs). v16r, v16s and v16t are all undriven; the last warm
   load and frame rate are from v12. v16t itself is neutral on the budgets (worst view 1,204,806 triangles and 1,147
   objects at 2 km, textures 474.4 -> 483.5 MB, meshes 13,280 -> 12,681), so it adds no new load risk, but the v16s
   risk is still unmeasured and the pass/fail measures are still blank.
2. **The road-age cut worked; the overlay macro was not cut** (seen, renders; computed, items file). RoadAge items
   2,048 -> 1,096; tyre marks, mid-lane patches and the black flag panel are gone at Kate's, Guthrie's and Crosby
   (before/after renders); 0 items at Guthrie's, the Verandah and the Bungalow. But the 512 m wear overlay still
   paints full-width resurfacing tone runs and pale crack lines: two pale rectangles across the road at Cronk y Voddy
   16,780 where no RoadAge item exists and the film shows plain road, and the same marks on the new fresh surface.
   Whether the game draws them this strongly is unknown (road-surface-v16s called the overlay subtle).
3. **Fresh tarmac A/B reads right offline** (seen, computed). 39,340-39,860 renders at about 0.7 of the old road's
   tone (films: 0.6-0.8), even and dark with crisp paint; the far join is a believable step at 80 m; the near join
   falls on the Hairpin apex. Two gaps: no sealed transverse joint at either end, and it carries the old road's wear
   overlay (item 2). Ready for Chris's A/B judgement.
4. **Road shape fixes landed as designed, with two edge holes and one sharp new crest** (computed). The road moved
   at most 2.48 m at 11 places; stations, lap length and paint by station unchanged; edges at nine of the eleven
   places agree with the film as before or better. But the ease below Kate's lost the left bank for about 40 m
   (54,610-54,640, render 54,570 shows it) and Kerrowmoar lost 10 m of its tall right hedge (33,020). Barregarrow
   now gives about +0.9 g at the compression and -0.9 g over the new climb-out crest within 90 m at the AI's
   203-210 kph: the compression is seen in the record-car film, the crest's sharpness is estimated. AI 20 s quicker
   per lap than its reference.
5. **Village fronts better, Kirk Michael still open** (computed). Building-front agreement 62.0 -> 70.3 % lap-wide
   (12 houses moved); Crosby 7 of 8 and reads as one street in the render; Kirk Michael 34 -> 42 of 55, but
   23,080-23,630 still has terraces 6-9 m back on both sides where the film has them at the pavement.
6. **Race furniture**: the Bungalow left is open moor as the film shows (sheet 09); the Rhencullen black board is gone;
   Glen Helen's blue barrier stands 3.2-3.4 m back at 14,630-14,670 (fixed); the 36,721 and 37,716 set-backs moved
   only to 1.4-1.5 m against the film's 3-5 m, held by a built hedge and wall that are themselves too close.
7. **Film coverage holds** (seen): edges 96.2 -> 96.4 % (Mountain 97.6 %), buildings present 88.7 -> 89.5 %, runs
   over 30 m 29 -> 28; edge source per side L film 82.3 %, film-open 10.0, map 3.3, rule about 4.2 %; R 82.9, 10.3,
   2.9, about 3.9 %; **no bare run over 100 m** on either side. Export clean.

Improved and confirmed: the renderer now draws the road at the game's tone (39,300: sRGB 101, 112, 125; v16q in-game
104, 116, 118), so before/after road renders are fair from v16t on.

## 2. Road surface (road-surface-v16s items 1, 3-6)

| Item | State | Evidence |
| --- | --- | --- |
| 1 Renderer draws the road from its PBR albedo | **Fixed** | `render_offline_blender.py` `pbr_road`; road at 39,300 renders sRGB 101, 112, 125 (computed), close to the v16q in-game still at Kirk Michael (104, 116, 118). Sheets of v16t show a mid-grey road at every place, no longer near white |
| 3 Seals and country patches to the films | **Fixed** for the RoadAge items | `road_age_items.csv` (computed): 2,048 -> 1,096 items; crack seals 354 -> 91, joint seals 82 -> 18, patches 184 -> 101, trenches 100 -> 50. At the places the films show plain road: Glen Helen 2 (15,250-15,350) 3 items -> 1 cover; Guthrie's, Verandah, Bungalow 0 items; the open Mountain 41.0-55.4 km keeps 9, all on the dated worn stretch 33rd to Kate's (intended) |
| 4 Rubber to the films | **Partly** | 82 zones -> 6, at Quarterbridge 1,690-1,945, Union Mills 3,750-3,890 and 3,955-4,040, Sulby Bridge 31,960-32,230, May Hill / Cruickshank's 38,460-38,555 and 38,765-38,850 (seen, items file). Still paired car tracks from the AI model (`rubber_cars: 2`), still the alpha-tested cut-out that may vanish in its mipmaps; the 150 m reach lets the May Hill zone in, and the Sulby zone runs 140 m past the listed film stretch. Not the bike-width arcs the review asked for |
| 5 No gullies or covers without a kerb | **Fixed** | gullies 904 -> 519; `no_covers_m` 41.0-55.4 km; 0 covers on the Mountain (computed) |
| 6 Fresh against old, A/B | **Done as a test** (section 4.1) | `tarmac_fresh` sRGB 64, 66, 69 against 91, 93, 96; 39,340-39,860 |
| New | **The 512 m wear overlay still paints repairs and resurfacing joints everywhere** | Section 4.2: the RoadAge cut does not reach the overlay macro (`texgen.macro_road`: runs of 40-200 m in different tones with dark transverse overbands, cracks), which repeats every 512 m on every tarmac, the fresh one included |

Grip: the rubbered surface (+2 % dry) now only at the six zones; 64 braking zones went back to plain road. Said in
CHANGES (seen). The fresh stretch keeps the `road_shaded` grip it had (damp patch 39,342-40,000, `surfaces.yaml`);
the two metres 39,340-39,342 change from road to road_shaded, nothing a driver can feel (estimate).

## 3. Road shape (road-shape-v16s items 1-6)

Computed from `centreline.csv` and `ai_line.csv` of both builds. The lap stays 60,790.1 m and every station keeps its
place (`keep_stations`), so paint and survey rows do not slide along the road. The road moves sideways only at the
eleven places below, at most 2.48 m; heights change only at Crosby and Barregarrow.

| Place | Moved sideways (max) | AI speed v16s -> v16t (kph) | Record car (Higgins, seen) | Edges after the ease (film check, 10 m rows) |
| --- | --- | --- | --- | --- |
| After Handley's 19,569-19,631 | 2.40 m | 188 -> 220 | 156 mph (251) | 18 of 18 agree, unchanged |
| Barregarrow 20,852-20,944 | 1.81 m | 197 -> 210 at 20,920 | 137 mph (220) | 14 of 16, unchanged (20,930-20,940 L wall and gable missing in both) |
| 13th Milestone 21,630-21,707 | 2.28 m | 147 -> 166 | 118 mph (190) | 14 of 14 |
| Kerrowmoar 33,000-33,051 | 1.21 m | 138 -> 159 | 115 mph (185) | **17 of 18: new 10 m gap in the tall hedge at 33,020 R** (v16s hedge at 0.2 m; v16t nearest edge a wall 7.0 m off) |
| Tower Bends 40,188-40,233 | 2.24 m | 145 -> 153 | 102-108 mph | 12 of 12 |
| Guthrie's 43,006-43,075 | 2.22 m | 101 -> 121 | 86 mph (138) | 14 of 14 |
| Mountain Mile approach 43,268-43,349 | 2.48 m | 139 -> 161 | 112 mph (180) | 16 of 16 (v16s 9; the v16s misses were the moor_bank checker fault) |
| Before Windy 51,744-51,794 | 1.38 m | 198 -> 193 | 134 mph (216) | 12 of 12 |
| Below Kate's 54,600-54,673 | 2.43 m | 176 -> 194 | 126 mph (203) | **14 of 18: the left bank is gone for about 40 m, 54,610-54,640** (v16s bank at 1.3 m; v16t nearest edge a wall 3.7-7.3 m off). Section 4.4 |
| Crosby jump | heights only | 249 -> 265 at 8,100 | 174 mph (280), lifts at 8,145 | |
| Ballacrye 28,530 | none | 174 -> 241 | 163-169 mph | |

- The two holes are the only edge losses at the eases. Cause not traced here (estimate): the bank and hedge are
  placed per station from the survey and then dropped where they would cross a building or the moved carriageway
  (`scenery.py` "not through or behind a building nearer the road"; the cut-slope total fell 9,342 -> 9,316 m on the
  moor and 9,675 -> 9,646 m overall, about the 30 m missing at Kate's).
- **Barregarrow** (computed, vertical g over 15 m either side at 210 kph): v16s +0.61 g at 20,920 and nothing over
  0.5 g after it. v16t **+0.96 g at 20,920 (the compression), then +0.75 at 20,980 and -0.97 g at 21,010** (the crest
  of the climb-out), all within 90 m. At the AI's 203-210 kph it is about 0.9 g each way: the car is near weightless
  over 21,010 while still turning. The compression is SEEN (Higgins); the climb-out crest and its sharpness are
  ESTIMATED (flow-check: "ESTIMATED shape; Chris to feel it"). It does not enter the build's vertical-g list, which is
  computed at the build's own speed estimate. This is the one road change most likely to surprise on the drive.
- **Crosby jump**: the crest now at 8,100-8,115 (-0.66 g at 218 kph, computed), where the drives put it and 30 m
  before the record car lifts (seen). The old bump at 7,890 is gone. Right.
- **AI line**: minimum edge clearance 1.3 m in both builds (computed: no point inside `edge_margin_m`). AI lap
  estimate 18:55.9 against the 19:15.9 production-car record that `ai.speed_scale` was set for: AI cars will be
  about 20 s a lap quicker than before. Chris's call (flow-check says so).
- Kerrowmoar is still a kink (80-91 m against the 166 m the record speed needs), held by the chapel house 1.0 m off
  the edge. Correctly left to Chris.
- Junction corner radii (road-shape item 7) **not done**: Chris held them until he drives ("junctions wait for my
  drive", flow-check). The CHANGES line "Chris approved 1-5 and 7" reads as if they were done; item 6 (the AI line)
  was done in their place under the name "item 7". Worth one word in CHANGES so the drive does not look for it.

## 4. Before and after renders (seen)

Renders from `out/backup/build_lap_v16s` and `_v16t` with the same (PBR-road) renderer, camera 1.15 m up, looking
25 m ahead along the road. Files `out/renders/review_v16t/<place>_<station>_v16s|v16t.png`.

### 4.1 Fresh tarmac, Ramsey Hairpin to Waterworks (39,300, 39,560, 39,780)

- Mid-stretch (39,560): an even, dark, slightly blue-grey surface with crisp white paint under the trees. It reads as
  new surfacing (seen). Measured in the renders: fresh road sRGB 67-70, 78-80, 89-91 against the old road 101, 112,
  125 at 39,300 (computed): fresh is about 0.7 of old. The films give about 0.6 to 0.8 (2026 drone: fresh Gooseneck
  96, 104, 107 against Kirk Michael 120, 130, 128 and old Mountain 152-166). **The contrast is in the films' range.**
- The far join (39,860) is visible from 39,780 as a tone step at about 80 m (old road 97, 108, 119 beyond it): believable.
  The near join (39,340) falls on the apex of the Hairpin itself, so the rider sees it only while turning (39,300
  render: no visible change before the bend). Neither join has the sealed transverse joint the films show at a run's
  end (no `joint_seal` item at 39,340 or 39,860 in `road_age_items.csv`): the change is a hard material edge on a
  mesh row (estimate: fine at speed, a small loss up close).
- **The fresh surface carries the old road's wear overlay**: `tarmac_fresh` uses the same `macro: {kind: main}` as
  `road_asphalt`, so its 512 m overlay paints tone runs, overbands and pale crack lines on a surface the films show
  as one even black. Seen at 39,780 as pale scribbles in both lanes. One valve cover at 39,769 is fine (covers
  survive resurfacing).
- Against v16s at 39,780: the paired tyre marks are gone; the road is darker. Grip unchanged (section 2).
- Film frame at 39,340 (sheet 08, 2023 811 s): the Hairpin's outside has a long run of red and white printed boards
  and red-white kerb blocks; the build has partner boards and one white board there (not a v16t change).

### 4.2 Road marks (the places in road-surface-v16s)

- Below Kate's 54,570, v16s: a tyre-mark pair down the right lane, a manhole in the left lane, a black flag panel by
  Kate's Cottage. v16t: all three gone (seen). The Mountain now reads plain, as the films show.
- Guthrie's 42,990, v16s: three tyre-mark lines through the bend. v16t: clean (seen).
- Crosby 6,520, v16s: a large dark rectangular patch mid-lane in the foreground. v16t: gone (seen).
- Kirk Michael 23,380: v16s a dark trench by the right kerb; v16t one black meandering crack seal mid-lane. The village
  is a patched stretch, so seals are allowed there; but the seal is still near black (the review's tone change to
  about 0.12-0.15 linear was left for Chris's look), and it is the only mark in view, so it draws the eye (estimate).
- **Cronk y Voddy 16,780 (v16t)**: two pale rectangles across both lanes 30-50 m ahead where no RoadAge item exists
  (none 16,600-17,000, items file). They are the overlay macro's resurfacing runs. The 2023 frame at 16,800 (sheet 05)
  shows one plain surface. How strong the overlay is in the game is unknown (road-surface-v16s: map std 8.7 of 255,
  "subtle"; Blender's overlay blend and its sun on the roughness change may exaggerate). Seen in the render only.

### 4.3 Village fronts

- Crosby 6,520: v16t adds a white house at the pavement between the blue house and the blue terrace (6,555 L moved
  6.9 -> 2.3 m, log). The street now reads as one continuous frontage, as the 2023 film shows (seen, render and
  accuracy: Crosby 7 of 8 agree).
- Kirk Michael 23,380: the teal house in the distance now stands at the pavement; the left terrace in mid view still
  stands behind a grass strip with the crowd in front of it, where the film has terraces at the pavement (accuracy:
  23,510-23,620 L far at 7-9 m). Better, not finished.
- Ballaugh (sheet 06): the far terrace beyond the Raven is now white (seen); the near left house is still pale green
  where the film shows white render.

### 4.4 Eased bends: do edge, paint and roadside sit right?

- Guthrie's 42,990: centre and edge lines follow the eased road smoothly, the verges and the marshal hut sit where
  they did; nothing floats or cuts (seen). Same at Barregarrow 20,860 (parapets either side, paint continuous) and
  Kerrowmoar 32,960 (tall hedge right, chapel gable left in the distance).
- Below Kate's 54,570 (v16s against v16t): in v16t the cut bank on the left runs out about 40 m ahead and opens to a
  wall further back, where v16s carries the bank on round the bend (seen; computed in section 3). The film rows call
  it a gorse and heather bank all the way. Kerrowmoar's 10 m hedge gap at 33,020 R is not visible from 32,960
  (beyond the bend); it is in the film-check rows only.
- No bend shows paint off the road or a verge crossing the line (seen at five eases, estimate for the other six).

### 4.5 Race furniture

- Glen Helen 14,610: the blue barrier now stands back on the verge in the distance (seen). It is still a flat,
  saturated blue band, as review-v16s noted; a plain black board stands on the near right verge.
- Sulby 32,370: no grey panel run is distinguishable in this view; the yellow barrier at the building and the green
  railing are as before. The grey colour is not judged here (estimate: right by the film notes, colour estimated).

### 4.6 Things seen in passing

- The hedges at Cronk y Voddy and Kerrowmoar render as flat-topped uniform slabs 2.5-3 m tall; the 2023 frame at
  16,800 shows a lower, irregular left hedge with the fields visible over it (sheet 05). Not a v16t change.
- Rhencullen 24,500 (sheet 06): the left is a brick-coloured wall with a pavement where the film frame shows a brown
  timber and metal fence; the right a dense dark hedge block where the frame shows a lower grass bank with scrub. The
  survey rows at 24,480-24,500 R say hedge and bank and agree, so this may be the frame and render standing a few
  tens of metres apart; worth one look on the drive. Not a v16t change.

## 5. Performance, export and load

| | v16s | v16t | Budget |
| --- | --- | --- | --- |
| Worst view, triangles (Full) | 1,207,409 at 2.0 km | 1,204,806 at 2.0 km | 1.5 M |
| Worst view, objects | 1,152 | 1,147 | 1,200 |
| Next worst 5 km blocks | 1,034,031 / 921 (38.75 km); 1,019,013 / 931 (40.25 km) | 1,028,371 / 911; 1,016,346 / 919 | |
| Lap triangles | 12,238,664 | 12,146,360 | |
| Meshes | 13,280 | 12,681 (-599: road-age pieces and rule flag panels) | |
| Textures | 474.4 MB | 483.5 MB, 374 DDS (+ tarmac_fresh, barrier_grey, pads, screen) | 1 GB |
| Collision | 1,330,550 triangles, about 80 MB | 1,336,086, about 81 MB | |

- Seen in the logs. Every 5 km block is lower or level except 20-25 km (+3,346) and 25-30 km (+4,512, the village
  houses moved to the kerb). Export: "GMT done: 12681 meshes, 173 materials"; no traceback, error or "NOT SET"
  (grep). Install copied to ModDev and 7 ambient loops.
- RoadAge triangles 71,262 -> 19,414; Parked 295,686 -> 265,422 (the Bungalow left closed); Poles +2,548 (pads).
- No warm load and no frame rate since v12, now four builds (v16q was the last in the game). v16t is no heavier than
  v16s, so it adds no new risk; the v16s risk (+198 MB of DDS, 1.4 M triangles, smooth normals, 37,500 moor cards)
  is still unmeasured.

## 6. Reliability

| Item | State | Evidence |
| --- | --- | --- |
| Film coverage report (CLAUDE.md) | **Done** | log: L film 82.3 %, film open 10.0, map 3.3, old log 0.2, rule about 4.2 %; R film 82.9, open 10.3, map 2.9, rule about 3.9 %; bare runs over 100 m: 0 both sides |
| Accuracy checker | Fixed (moor_bank read as a bank) | `history.csv` v16s-moorbank row; v16t Mountain 97.6 % |
| Crowd in front of the edge | Same | crowd 6 of 31,287, marshal 1 of 402, stand 1 of 965 (log) |
| Carriageway kept clear | Better | Trees 68 -> 24, RaceDay 21 -> 3 faces cut; Furniture 75 -> 116 (the pads on poles at the kerb; check none stands in the road) |
| Vertical g list | Better | Crosby -1.23 g (4th) -> -1.20 g (8th); Ballacrye 1.28 -> 1.02 g. Barregarrow's new crest is not in the list (section 3) |
| Bend tighter than the corridor | Open, smaller | `corridor_squeezed_m` 2,518 -> 2,389 |
| Survey alignment | Unchanged | worst km median 72 m (km 49, one row); 0 km failed |
| A survey row added twice | Minor | the Glen Helen hedge bank row (14,630-14,692 R) is in both `data/roadside_survey.csv` and `data/survey_additions.csv`; harmless if the merge de-duplicates, a doubled hedge bank if not |
| Generated files edited by hand | None found | the diff touches `config/`, `data/`, `pipeline/`, `tools/` and docs only |

## 7. Previous findings: state now

| Source | Finding | State | Evidence |
| --- | --- | --- | --- |
| v16s 1 / plan 2 | Checker cannot read moor banks | **Fixed** | `tools/accuracy_check.py`; history row v16s-moorbank |
| v16s 2 / plan 1 | Nothing seen in the game | **Open, worse** | v16r, v16s, v16t undriven |
| v16s 3 / plan 4 | Village houses 5-9 m back | **Partly** | building fronts 62.0 -> **70.3 %** lap (computed from `accuracy.csv`; CHANGES quotes 73.0 % for the village section builds); Crosby 5 -> 7 of 8, Kirk Michael 34 -> 42 of 55. 12 houses moved (log), 70 skipped as small or landmark, 144 because the edge cell was not a building front. Still far: Kirk Michael 23,080-23,630 (both sides, 6-9 m), Parliament Square 38,200-38,240, the Raven 27,540 |
| v16s 4 / plan 9 | Glen Helen blue barrier at the line | **Fixed for 14,630-14,670** (3.2-3.4 m), **open at 14,680-14,720** (0.2-1.1 m, the rows the film calls wall at 1.5 m: probably right) | accuracy rows |
| set-backs | 36,721 R and 37,716 R | **Partly**: 36,720-36,740 0.2 -> 1.4 m (film 3-5 m), 37,710 still 0.2 m, 37,720-37,750 1.4-1.5 m (film 5+). Held by a built hedge at 1.9 m and a wall at 2.1 m, so the hedge and wall are themselves too close there | accuracy rows |
| v16s 5 / plan 5 | Road marks the films do not show | **Fixed** for RoadAge, **open** for the overlay macro (4.2) | |
| v16s 6 / plan 6 | Bungalow left crowded | **Fixed** | sheet 09: left open moor with the crossing sign; people and vans on the right only |
| v16s 7 | Budgets by a hair | Same (53 objects headroom) | section 5 |
| v16s 8 / plan 7 | Moor straw where June is green; Verandah wall too tall | **Open** | sheet 09: Verandah right still a tall dressed wall where the film has a low stone face under a grass bank |
| v16s 3.2 | Blank black board at Rhencullen | **Fixed** | 37 estimated panels removed; sheet 06 shows none |
| v16s plan 8 | Guthrie's white barrier right; Ballaugh terrace white; the Raven | **Partly**: Ballaugh far terrace now white (sheet 06); the near left house still pale green where the film shows white; Guthrie's right still no white barrier (sheet 09) | |
| road-surface 2, 7, 8 | Marks, edges and overlay in the game | **Open** (needs the drive) | |
| road-shape 1-6 | Eases, Crosby, Barregarrow, Ballacrye, AI line | **Done** (Kerrowmoar partly); two edge holes, Barregarrow sharpness to feel | section 3 |
| road-shape 7, 8 | Junction radii, local widths | **Waiting for the drive** | |

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the TT Mountain Course
possible, at pass/fail frame rate and load time.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | No warm load or fps since v12; four builds of unseen change on the rigs' pass/fail measures (v16s: +198 MB DDS, +1.4 M triangles, smooth normals, 37,500 moor cards; v16t neutral). 53 objects of headroom at 2 km | 5 |
| 2 | **Nothing since v16q seen in the game** | Colour convention, PBR road with the wear overlay, smooth normals, far-land haze, moor colour, the fresh tarmac A/B, the new road shapes (Barregarrow crest, Crosby, eased bends), AI pace 20 s quicker: all offline only | 1, 3, 4 |
| 3 | **Road surface: the overlay macro** | The 512 m wear overlay still paints resurfacing joints, tone runs and cracks on every tarmac, fresh included, repeating every 512 m; the films show plain road in the country and one even fresh surface where new | 2, 4.2 |
| 4 | **Village fronts** | Building fronts 70.3 % (was 62.0); Kirk Michael 23,080-23,630 both sides still 6-9 m back; Parliament Square, the Raven, Ballaugh houses; 144 front cells not read as building fronts | 7, 4.3 |
| 5 | **Road shape to feel** | Barregarrow ±0.9 g in 90 m at speed (estimated crest); junction corner radii not yet done (Quarterbridge, Braddan, Ballacraine, Signpost, Creg); Kerrowmoar still a kink; AI pace now off its reference | 3 |
| 6 | **Fresh against old surfacing** | One stretch drawn; the films' other fresh runs (Ballacraine exit, Glen Helen 15,470-15,680, Gooseneck, Windy Corner, Brandish) wait for the A/B verdict; the joins have no sealed transverse joint | 4.1 |
| 7 | **Edges after geometry changes** | Two new holes from the eases (Kerrowmoar 33,020 R hedge, below Kate's 54,610-54,640 L bank); nothing in the build fails when an ease removes an edge | 3 |
| 8 | **Mountain detail** | Moor straw where June is green; Verandah wall too tall and regular; Guthrie's right without its white barrier | 7 |
| 9 | **Race furniture placement** | Set-backs held by hedges and walls built too close (36,721 R, 37,716 R); rubber still car tracks, alpha-tested | 2, 7 |
| 10 | **Light and depth** | No shadows from walls, hedges, buildings, crowd; scene fog untested | review-v16s |
| 11 | **Pits, AI, package** | Pit waypoints, AI pace reference, `.rfcmp` | review-v16q |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Who | Item | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris | **Drive v16t** (it holds v16r and v16s) | Warm load; fps at 2 km, Glen Helen, Ramsey, Windy Corner; then the CHANGES checks, first the fresh stretch 39,340-39,860 (both joins), Barregarrow 20,900-21,050 at speed, the Crosby crest, Ballacrye, Guthrie's and Kate's eases, the road overlay at Cronk y Voddy 16,800 | A "Run" section with figures and captures | S | none |
| 2 | Main session, now | **Close the two edge holes** | Find why the hedge at 33,020 R and the bank at 54,610-54,640 L dropped after the ease; then make the build report any 10 m station-side whose edge class changes between two builds where the survey did not (a diff of `accuracy.csv`, as done here) | Film check: 33,020 R and 54,610-54,640 L agree | S | none |
| 3 | Main session, after 1 | **Overlay macro to the films** | A `kind: plain` macro for country and the open Mountain (wheel tracks and edge grime only, no runs, overbands or cracks), a `fresh` kind for `tarmac_fresh`; keep runs and joints for villages and the dated stretches. If the drive shows the overlay is not drawn at all, leave it | Renders at 16,780 and 39,560; capture in the game | S | none |
| 4 | Chris decides, then main session | **Fresh tarmac lap-wide** | If the A/B reads right: trace the other film runs on the films into `road_resurfaced.csv`; add a sealed transverse joint item at each end | Sheets at the Gooseneck and Windy Corner | M | none |
| 5 | Chris feels, then main session | **Barregarrow climb-out** | If the crest at 21,010 lifts the car while turning: lengthen the climb-out (lower `peak_g` on that row) so the crest stays under 0.6 g at 210 kph | Computed vertical g; the drive | S | none |
| 6 | Sector owner | **Kirk Michael fronts** | 23,080-23,630: read why the 144 edge cells are not building fronts (corridor pavement width vs footprint); the film has terraces at the pavement on both sides | Building fronts over 80 %; Kirk Michael 50 of 55 | M | none |
| 7 | Main session | Hedges and walls holding barriers in | At 36,700-36,760 R and 37,700-37,750 R the built hedge (1.9 m) and wall (2.1 m) stand where the film has a tarmac strip and grass 3-5 m deep; move them to the survey set-back, then the barrier | Accuracy rows within 1 m | S | none |
| 8 | Main session | CHANGES wording | Say that the junction radii wait for the drive and that the AI pace is 20 s quicker than its reference | | S | none |
| 9 | Mountain owner | Moor colour, Verandah wall, Guthrie's barrier | As review-v16s plan 7 and 8 | Sheet 09 | S | none |
| 10 | After 1 | Junction radii (road-shape item 7) | Per corner, with Chris | Drive | M | none |

**Order.** 1 is the only thing that moves ranks 1 and 2, and four builds now wait on it. 2 and 8 are cheap and safe
now. 3 and 4 hang on what the drive shows of the road. Do not add foliage, cards or far-view detail before 1.
