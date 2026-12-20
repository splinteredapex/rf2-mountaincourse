# Review of full-lap 0.24.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus; read-only; this file is its only repo output). Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.23.0.md` and
`landmarks-top20.md`. **0.24.0 has not been driven**; it is installed for Chris's 20:00 drive. 0.25.0 is building
(`out/logs/CHANGES_v0.25.0.md`), so nothing it already does is planned again here.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/backup/build_lap_v0.24.0/CHANGES.md`, `out/logs/CHANGES_v0.25.0.md`;
- the 0.24.0 commits (`669e3a0..3dae385`): `9b44bb9` (Kirk Michael split), `e147163` (Governors line), `f9249c8`
  (Bungalow, dapple), `03d8f50` (sign audit), `0503061` (give-ways), `b97cdb4` (flags), `d3b400c` (Joey Dunlop
  Foundation), `1a336bb` (crowds), `8c28fbf` (corner fixes), `51c50ef` (wall band);
- `docs/direction-sign-audit.md`, `data/direction_sign_audit.csv`, `data/flags.csv`, `assets/flags/SOURCES.md`,
  `data/building_fronts.csv`, `data/roadside_survey.csv` (marker posts);
- `pipeline/scenery.py` (`_fronts_by_hand`), `pipeline/crowds.py` (`where`), `config/track.yaml` (shadow groups),
  `config/materials.yaml` (`wall_mtn_white`);
- logs: `out/logs/build_v0.24.0.log`, `out/logs/export_v0.24.0.log` (741 k lines);
- the film check `out/film_check/v0.24.0/` (accuracy, regressions, runs, renders) and `history.csv`;
- the backup: `buildings.csv`, `signs.csv`, `road_paint_items.csv`, `crowd_film_cap.csv`, `crowd_people.csv`,
  `dressing_items.csv`, `objects.csv`, the `.scn`, and the `Crowds_*` meshes in all 13 `scenery_s*.obj`.

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Renders** (new, of the backup, one at a time with `tools/render_offline.py out/backup/build_lap_v0.24.0 <station>`):
2,620; 2,760; 7,470; 23,860; 23,885; 23,905; 27,480; 30,900; 38,300; 40,930; 42,990; 43,575; 49,690; 52,150; 60,010.
They are in `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/r24/`. I also used the film check's
own 0.24.0 renders (`r_40970`, `r_52210`, `r_55380`) and the main session's `out/renders_0.24.0_corners/02` and `03`.
None are for committing: several show partner boards.

**Sources credited:**
- The 2023 onboard lap (`work/video_2023`). Frames were cut with `tools/film_survey.py frame video_2023 <station>
  --grab` into the scratchpad, plus full-resolution frames with ffmpeg at 81.45 s and 918.42 s. They were looked at
  and never copied:
  - 1,745; 2,425 (70.0 s); 2,580; 2,620 (75.79 s); 2,650 (77.83 s); 2,760 (81.45 s); 7,370; 7,470 (163.3 s);
  - 12,330 (252.6 s); 23,860 (496.9 s); 23,885 (497.3 s); 27,300; 27,480 (563.5 s); 30,900 (625.9 s);
  - 38,300 (782.0 s); 40,930 (858.5 s); 42,990 (903.8 s); 43,578 (918.42 s); 49,690 (1030.2 s);
  - 52,150 (1077.1 s); 55,370 (1142.7 s); 60,010 (1252.7 s).
- The survey rows from it and from the Harrison 2025 onboard (`data/roadside_survey.csv`, `data/flags.csv`).
- OpenStreetMap (ODbL) through `buildings.csv`, `signs.csv` and `junctions.csv`.
- The Manx flag artwork: Wikimedia Commons, `File:Flag_of_the_Isle_of_Mann.svg` (public domain), as
  `assets/flags/SOURCES.md` records.

**Caveat:** the film frames, named by station through the survey alignment, often show a place 20-80 m before the
render of the same station (see `landmarks-top20.md`; worst km median 72 m at km 49). Where that matters, I compared
like with like by eye, not by station.

## 1. Summary, most important first

1. **The Kirk Michael split is half built. The stone house was never added, so a bare white gable and a grass gap
   stand where the film shows one terrace** (SEEN: log, `buildings.csv`, renders, film).
   - Build log line 16: `building_fronts: no room to add 23902-23918 R`, and `building_fronts_no_room: 1`.
     `buildings.csv` has only `hand_23889_R` (the blue house) at 23,895 R. There is no stone house.
   - Render 23,905: after the blue house there is a grass plot, then the white house's blank gable end (a68bdc61, moved
     to 3.5 m). The 2023 film (497.3 s) shows the blue frontage running on, without a break, into the stone house with
     red window surrounds.
   - The blue house also lost its front. The film shows a blue low front wall with railings at the pavement, white
     bays and a porch with a gable. The build draws grass up to the kerb. The film check's only two regressions are
     here: 23,890 and 23,900 R, "bank" now `building@3.6` (0.23.0: `bank@1.0/2.1, building@3.5`).
   - ESTIMATED cause: `_fronts_by_hand("add")` tests for room before stage "place" moves the neighbour a68bdc61. That
     footprint still sits at its map place (0.4 m from the edge) and blocks the 6.5 m-deep add. The commit's section
     build reported both houses, so the full lap differs from the section. The message only prints, so the build passed.
2. **Crowds: the counts say 0.77 of the films' people, but some of those people are drawn where the rider cannot see
   them. Several iconic spectator places are emptier than the films** (SEEN: renders, film, `crowd_film_cap.csv`;
   COMPUTED from the meshes).
   - **The Gooseneck has nobody visible.** `crowd_people.csv` has 72 film-seen people at 40,840-41,060 L. Their
     `Crowds_164_crowd` meshes stand 5-13 m past the edge. Up to about 40,940, their highest vertices are 0.5-3 m
     *below* the road. Past it, a few reach road level, which is still under the rail (COMPUTED from
     `scenery_s09.obj`). Behind the 1 m wall and timber rail they are invisible: render 40,930 shows only the wall, the
     rail and the field. The film (858.5 s) shows about 10 people standing at road level behind the rail.
   - **Cause** (SEEN `pipeline/crowds.py` `where`): with `lift_mode` ground or support, people count as hidden (and
     get a support) only behind an edge taller than `see_over_m` (1.25 m). A low wall in front of ground that falls
     away passes the test, so the people are placed on the low ground. The float check and the edge check do not
     catch it.
   - **Lap-wide** (COMPUTED, 1 m cells of crowd mesh): 2,063 of 23,492 cells (8.8 %) top out below road + 0.9 m.
     The worst kilometres:

     | km | share | place (ESTIMATED) |
     | --- | --- | --- |
     | 40 | 48 % | Gooseneck |
     | 39 | 38 % | Ramsey Hairpin |
     | 5 | 37 % | Glen Vine |
     | 14 | 37 % | the approach to Glen Helen |
     | 13 | 27 % | Ballacraine to Glen Helen |
     | 1 | 25 % | Bray Hill |
     | 36 | 20 % | — |
     | 2 | 19 % | — |

     Some of these may sit on open ground falling away, where they would be partly visible.
   - **Places emptier than the films** (SEEN `crowd_film_cap.csv`: 12 stretches where the film counted at least 10
     heads and the build has less than 0.4 of them; 422 heads, 62 people):

     | Stretch | Place | Film heads | Built | Film |
     | --- | --- | --- | --- | --- |
     | 2,730-2,789 L | Braddan churchyard tiers | 118 | 20 | 2025, 69 s |
     | 30,880-30,939 L | Sulby Glen Hotel, pavement | 45 | 2 | 2023, 626 s |
     | 32,490-32,519 R | Ginger Hall | 44 | 10 | 2023, 657 s |
     | 2,790-2,849 L | Braddan, white chairs behind the air fence | 41 | 15 | — |
     | 30-69 L | Grandstand wall | 40 | 0 | — |
     | 38,210-38,279 R | Parliament Square | 39 | 7 | — |
     | 60,640-60,679 L | Glencrutchery Road | 36 | 0 | — |

     - Sulby: render 30,900 shows the yellow barriers on the grass in front of the hotel with nobody behind them. The
       film shows 30-40 people on the pavement along the hotel, behind railings.
     - Braddan: the 2,760 frame shows the churchyard full. Render 2,760 shows about 6 people and an empty timber deck.
3. **The sign audit was right to remove the rule-made signs, but the real signs are still missing, and one class the
   audit did not cover is absent too** (SEEN frames, `signs.csv`).
   - None of the 162 removed signs had a confirmed text, and the Jubilee Oak flag was wrong both in place and in
     destination. Nothing real was lost: the five kept plates are the only ones the films confirm.
   - **Missing: the 12 real direction signs**, rows `add_when_text_known`. Re-seen here:
     - the green advance sign behind the wall before Braddan Bridge (frame 2,425 at 70.0 s);
     - the green sign on posts in the field corner before Ballacraine (frame 12,330 at 252.6 s);
     - a green sign far ahead on the left before Crosby (frame 7,370).

     The five big rider-facing advance signs (1,773, 2,456, 7,399, 12,359 and 27,329 L) are what a regular misses.
   - **Not covered by the audit: mini-roundabout signs.** `signs.csv` has none, though `road_paint` counts 4 mini
     roundabouts. The 2023 film shows a blue mini-roundabout sign (diagram 611.1) at Braddan at 2,620 L (75.8 s), and
     a give-way triangle over a mini-roundabout sign at about 2,800 (81.45 s, full-resolution crop). The build has
     rule chevrons at 2,626 R and 2,638 R instead.
   - **Stop signs over give-way paint.** 16 of the 18 OSM stop-sign mouths carry `give_way_side_road_half` dashes
     (for example 3,866 R, 4,182 R, 20,326 R and 55,425 L). Only 30,935 L and 38,833 L have a stop line. A STOP sign
     goes with a solid stop line and the word STOP (TSRGD diagram 1002.1). Either OSM's tag or the paint is wrong at
     each one. ESTIMATED: OSM, where the survey says "seen (paint survey)" (7 mouths).
4. **The Mountain's black-and-white marker posts stop at 46.2 km** (SEEN `dressing_items.csv`, film, survey).
   - The build has 82 `marker_post`, at 43,072-46,152 and 54,017-54,197 only.
   - The 2023 survey reads "white-black marker posts every 40 m at the edge" (high) at 49,850-51,716 R, and the 2025
     survey reads them at 49,743-50,545 R.
   - The frame at 52,150 (1077.1 s) shows three on the Windy approach, both sides. Render 52,150 has none.
   - They are a lap-length rhythm cue at 150+ mph, and cheap.
5. **The corner fixes work** (SEEN renders against film).
   - **Windy Corner:** no hillside buildings in renders 52,150 and `r_52210`. The hut is glazed on its front only. The
     sea view is still blocked by the dark band, which 0.25.0 fixes.
   - **Creg-ny-Baa** (`r_55380`): the marshal box is white.
   - **Gooseneck** (render 40,930, `r_40970`): the gorse is lobed, but it still reads as synthetic:
     - the mounds are tall and pointed, with flat vertical card faces showing inside each lobe;
     - they sit on bare grey-tan ground;
     - the film (858.5 s) shows low, rounded gorse on a green grass bank.
   - **Governor's dip exit** (render 60,010): the solid-with-broken centre line now starts at 60,000, as at 1252 s.
6. **The landmarks Chris asked for read right** (SEEN).
   - **Joey Dunlop Foundation** (render 2,620 against the frame at 75.8 s): red brick, one deep slate main roof, two
     projecting gables, arched first-floor windows, white frames, and the yellow-on-black fascia across the middle.
     The massing matches. ESTIMATED grade 4/5.
   - **Manx flags:**
     - the artwork is the CC0 Commons flag, with the legs clockwise (SEEN `assets/flags/flag_manx.png`);
     - the cloth droops downwind (Creg `r_55380`; a lamp-bracket flag at Ramsey, render 38,300);
     - 55 flags are built (13 bracket, 28 garden, 14 spectator) against 73 survey sightings.
   - **Mountain white walls:** the band now sits clear of the verge (render 43,575). But against the 918.42 s frame it
     reads about twice as deep as the film's (ESTIMATED):
     - in the film, a narrow yellow line between thin black lines, roughly a sixth of the face;
     - in the build, three equal bands over about a third of the face;
     - the film's coping stones are also bigger and rounder.

     Chris rates these walls, so this is a card, not a fix.
   - **Bungalow** (render 49,690): posts and wire instead of tape, the 1.2 m strip, the groups spread over the field.
     The moor colour still dominates the picture (item 7).
   - **Dapple:** `TreeDapple_*` in the `.scn` carry `ShadowGroups=(14)` (SEEN). Whether bit 1 is Low is ESTIMATED from
     the project's own notes. The price is no crown shade on the road at Low.
7. **The Mountain's colour is still the largest look gap** (SEEN: renders 42,990, 43,575, 49,690 and 52,150 against
   frames at 903.8, 918.42, 1030.2 and 1077.1 s).
   - The build reads tan, with pink and blue noise and a scatter of dark shrub dots.
   - The film reads olive-green grass with brown tops, and yellow gorse patches near the road.
   - The offline grade exaggerates saturation, so the in-game captures are still the test (carried, review-v0.22.0
     item 6).
8. **Performance: a small saving, still unmeasured in the game** (SEEN logs).
   - **Worst view, Full detail:** 1,238,563 triangles and 878 objects (0.23.0: 1,240,109 and 878): 83 % and 73 % of
     budget.
   - **Other detail levels:** Low 1.01 M, Medium 1.12 M, High 1.18 M.
   - **Textures:** 1,685.8 MB in 519 DDS (0.23.0: 1,699.2).
   - **Lap:** 15.29 M triangles (−66 k), 14,493 meshes; Crowds 243 k → 192 k triangles.
   - Frame rate has not been measured since v12. Tonight's TestBed drive is still the only test that matters.
9. **Reliability is good** (SEEN).
   - **Build:** one pass from `3dae385`, `git_dirty False`.
   - **Export:** 14,519 meshes, exit 0, 120 animated stages, all given their frame count. Only the three known
     stock-token notes.
   - **Film check:** edges 96.8 %, buildings 92.1 % (flat since 0.18.0), runs of 30 m or more: 20, 0 unclassified.
     The two regressions are item 1.
   - **Gap:** a hand-data row that fails ("no room to add") only prints. It should fail the build or show in the
     regressions.

## 2. The 0.24.0 focus list against the films

| Item | Verdict | Evidence |
| --- | --- | --- |
| Direction-sign audit (162 of 167 removed) | **Right** for what it removed; 12 seen signs still undrawn (text); mini-roundabout signs never drawn | 1.3; frames 2,425, 12,330, 2,620, 2,760 |
| Give-way lines at half width | **Right**: 111 half and 2 full where films show full (7,664 R, 49,697 R); 0 on the carriageway. **But** 16 of 18 stop-sign mouths have give-way dashes | `road_paint` stats; 1.3 |
| Manx flags | **Right**: true artwork, clockwise both faces, droop downwind; 55 built of 73 sightings | 1.6 |
| Joey Dunlop Foundation | **Right** massing and fascia; ESTIMATED 4/5 | render 2,620 against 75.8 s |
| White-wall band raised | **Right** direction; band about twice the film's depth (card) | render 43,575 against 918.42 s |
| Governor's centre line | **Right** (starts 60,000) | render 60,010 against 1252 s |
| Kirk Michael split | **Half built**: stone house dropped, blue front wall and bank lost; the 2 film-check regressions | 1.1 |
| Film-driven crowds (about 14,100 people) | **Mixed**: totals sensible, but the Gooseneck is invisible (sunk), and 12 film-busy stretches are at under 0.4, worst Braddan churchyard and Sulby Glen Hotel | 1.2 |
| Bungalow | **Right** (wire, strip, groups); the moor colour is the remaining gap | render 49,690 |
| Dapple off at Low | **Done in the `.scn`** (groups 14); the in-game effect is unverified | 1.6 |
| Windy, Gooseneck, Creg fixes | **Right** (phantoms gone, hut glazing, white box); Gooseneck gorse still synthetic | 1.5 |

**Seen again, carried:**
- the Creg stand still appears much nearer in the render than in the film (open timing, about 30-40 m; handoff);
- the right-hand run to Creg is continuous black boards in the film (1142.7 s), against a short run of boards and an
  open grey apron in the build (`r_55380`; the brands card is landmarks-top20 item 4);
- Ballaugh's bridge railing reads as horizontal rails in render 27,480. The film (563.5 s) shows vertical-bar
  railings over black-and-white kerbs. ESTIMATED: this goes with landmarks-top20 items 12 and 13.

## 3. Reliability

- **Build:** clean. Survey alignment: worst km median 72 m (km 49), 0 failed. Ballaugh is still at −2.72 g at 111
  km/h (27,497), unchanged and known.
- **Export:** clean (above). The meshes went from 14,570 to 14,519 and the animated stages from 123 to 120. ESTIMATED:
  the crowd and flag rework. Not a fault.
- **Tooling gaps:**
  1. Hand building rows can fail silently (item 1).
  2. Crowd placement has no visibility test against the rider's eye (item 2). The film cap counts placed people, not
     visible people, so 0.77 overstates what is seen.
  3. Still no crowd check in the film check (carried from review-v0.22.0 item 7). It should count visible heads per
     stretch.

## 4. Performance (COMPUTED from the backup; the game unmeasured)

| Measure | 0.23.0 | 0.24.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,240,109 tris / 878 objects | 1,238,563 / 878 | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.01 M / 1.12 M / 1.19 M | 1.01 M / 1.12 M / 1.18 M | — |
| Lap meshes / triangles | 14,544 / 15.35 M | 14,493 / 15.29 M | — |
| Crowds (lap) | 243,380 tris | 191,824 tris | — |
| Textures | 1,699 MB, 519 DDS | 1,686 MB, 519 DDS | 3 GB per view |
| Collision | 1.33 M tris | 1.33 M tris | — |

**fps risk** is unchanged in kind, ranked (ESTIMATED):
1. alpha overdraw from the moor cards and tufts, hedge clumps and crown cards;
2. crowd cards (now about a fifth fewer triangles);
3. dapple casters (now off at Low).

Fixing the sunk crowd (item 2) should move people, not add them: the film cap holds the count.

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a pass/fail 60+ fps on the
Sim Centre's RTX 3080 rigs. Ranked by how far each holds the course back. The last column says what 0.25.0 (building
now) does about it, so the plan below does not repeat it.

| Rank | Area | Missing or wrong | Evidence | 0.25.0 |
| --- | --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No fps since v12; 15.3 M lap tris, 1.7 GB, alpha moor, hedges, crowns | 1.8 | no (tonight's drive) |
| 2 | **The Mountain's look** | Moor tan, not olive-green; dark shrub dots; no marker posts past 46.2 km; synthetic gorse at the Gooseneck | 1.4, 1.5, 1.7 | sea view at Windy only |
| 3 | **Shader state** | Scenery IBL off since 0.19.2; whites lean on an emissive fill not yet seen in the game | review-v0.23.0 6 | no |
| 4 | **Crowds where the films have them** | Sunk crowds (Gooseneck, Hairpin, Glen Helen, Bray Hill); Braddan churchyard, Sulby Glen Hotel, Parliament Square, Glencrutchery and Grandstand far below the films | 1.2 | Governor's marshals and barriers; Ginger Hall stands clear |
| 5 | **Iconic landmarks** | Average 2.6/5 in landmarks-top20; open: brands, Bray Hill houses, painted kerbs, Braddan railings, Parliament Square, corner leftovers, near woodland | landmarks-top20 | items 1, 2, 3, 5, 7, 8, 10 and the Governor's rebuild |
| 6 | **Real signs** | 12 seen direction signs (text unknown); mini-roundabout signs; stop and give-way mismatch; 152 rule signs unaudited | 1.3 | the other-signs audit (running) |
| 7 | **Village detail and data errors** | Kirk Michael half-split; buildings flat at 92.1 % since 0.18.0 (60 missing); house fronts plain (no bays or porches) | 1.1, film check | no |
| 8 | **Hedge and bank form, close** | Edge-on clump cards; box-like clipped hedges | review-v0.23.0 | Manx gorse placement |
| 9 | **Check tooling** | Silent hand-row failures; no visibility or crowd check | 3 | coped-wall height check |
| 10 | **Road feel unverified** | Ballaugh −2.72 g; car-run bumps unused | log | no |
| 11 | **Light and sky** | Mist, fog and dusk untested with the fill and dapple | — | no |
| 12 | **Pits, AI, package** | `.aiw` speeds, `.rfcmp`, ModMgr install | findings | no |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.
- **Not repeated here** (0.25.0 does them):
  - Governor's island, barriers, marshals and dip sides;
  - the Nook blocks;
  - the Bedstead footbridge;
  - the far woodland;
  - landmarks-top20 items 1, 2, 3, 5, 7, 8 and 10;
  - review-v0.23.0 items 2-5 (the Mountain misreads, the coped-wall height check, the pole line ends, the Manx gorse
    placement).
- **Also not repeated:** the film-only audit of the other signs, which is running. Items 6 and 7 below are inputs to
  it.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris, tonight | **fps, load, whites** | Carried: a TestBed lap at Full and High, and one with shadows at Low; cold and warm load; captures of shaded white fronts (Kirk Michael, Ballacraine) and the moor at 47.75 and 49.5 km | A findings section with fps by km, load times, and verdicts on fill 0.10 and the moor | S | none |
| 2 | Main session | **Kirk Michael, finish the split** | (a) In `_fronts_by_hand("add")`, ignore for the room test a footprint that a `move` or `square` row will relocate, or run adds after the moves; (b) add the blue low front wall with railings at about 1 m, 23,889-23,902 R (2023 497.0-497.4 s); (c) make "no room to add" fail the build, or log it into the film check's regressions | `buildings.csv` has the stone house at 23,902-23,918 R; render 23,905 shows no grass gap or bare gable; film check 23,890-23,900 R agrees | S | none |
| 3 | Main session | **Crowd visibility** | In `crowds.where`: a person is hidden when their head (feet + 1.6 m) is below the top of the edge in front, as seen from a rider's eye at 1.1 m, not only when the edge is over 1.25 m. Hidden film-seen people go on a support (bank or staging) or step to the edge's near ground. Add "visible heads" next to "people" in `crowd_film_cap.csv` | Gooseneck render 40,930 shows 8 or more people behind the rail, as at 858.5 s; lap cells topping out below road + 0.9 m: under 2 % (now 8.8 %) | S-M | none (moves people) |
| 4 | Main session | **Film-busy stretches** | Braddan churchyard 2,730-2,849 L as tiered seating (a stand) behind the boards; Sulby Glen Hotel 30,880-30,939 L as a pavement crowd behind railings (no yellow barriers on grass unless the film shows them); Parliament Square 38,210-38,279 R; Glencrutchery 60,640-60,679 L; Grandstand wall 30-69 L | Each stretch at 0.7 or more of the film's heads, **visible** in a render; the 12 stretches under 0.4 down to 3 | S | low (+about 300 people) |
| 5 | Main session | **Mountain marker posts** | Extend `marker_post` from the survey rows (40 m spacing where the 2023 film says so: 46.2-54.0 km both sides as seen; 54.2-58 km by the films); keep the 43-46 km set | Render 52,150 shows posts on both sides, as 1077.1 s; the build log counts about 250-300 posts | S | none (tiny) |
| 6 | Main session, into the signs audit | **Mini-roundabout signs** | Draw diagram 611.1 (and the give-way plate above it where seen) at the film-seen approaches: Braddan 2,620 L (75.8 s) and about 2,800 (81.45 s); check the other 3 mapped mini roundabouts in the film | Render 2,620 shows the blue sign where the frame does | S | none |
| 7 | Main session, into the signs audit | **Stop or give-way** | For the 16 mouths with a STOP sign over give-way dashes: where a film shows dashes, drop the STOP sign (OSM stale); where it shows a solid line or the word STOP, paint diagram 1002.1 | No mouth with a STOP sign and give-way dashes | S | none |
| 8 | Card to Chris | **Direction-sign text** | Ask whether Geograph photos (CC BY-SA, credited) may be used to read the 12 real signs' text, since Mapillary is out; else wait for his screenshots | The 5 advance signs (1,773, 2,456, 7,399, 12,359, 27,329 L) drawn with real text | S | none |
| 9 | Card to Chris | **White-wall band depth** | Narrow the band to about 0.08 m yellow between about 0.03 m black lines (ESTIMATED from 918.42 s); bigger, rounder coping stones | Chris approves a render pair at 43,575 against 918.42 s | S | none |
| 10 | Main session | **Gooseneck inside** | Gorse as low, rounded clumps with no vertical card faces; a green grass ground on the inside bank (40,940-41,010 R), as 858-862 s | Render 40,930 shows no flat planes in the gorse; the bank is green, not grey-tan | S | none |
| 11 | Main session, after item 1 | **Moor hue, second pass** | Carried (review-v0.22.0 item 6), now with the in-game captures: move `moor_olive` toward G ≥ R; thin the dark shrub dots | R/G of the near bank within 5 % of the film's in an in-game capture | S | none |
| 12 | Main session, after item 1 | **Scenery IBL bisect** | Carried (review-v0.20.0 item 4) | Loads without `onFatalError 11`; shaded Kirk Michael front at 0.8-1.1 of the sunlit road | M | low |
| 13 | Main session | **Crowd check in the film check** | Carried (review-v0.22.0 item 7), now counting visible heads (item 3) per 50 m against the film | A column in `history.csv`; flags runs under 0.4 or over 2 × the film | S | none |
| 14 | Main session | **Landmark leftovers** | Carried from landmarks-top20 items 4, 6, 12-17 (brands card, Bray Hill houses, painted kerbs, Braddan and Ballaugh railings, Parliament Square, corner fixes, check tooling, near woodland) | As there | M | low |

**Order.**
- Item 1 decides every cost.
- Items 2 and 3 are bugs: one leaves a visible hole in an iconic village, the other hides a famous crowd. Both are
  small.
- Items 4 and 5 give the most life and rhythm per hour.
- Items 6-9 finish the sign and wall work Chris started.
- Items 10-14 follow, the moor and IBL once the in-game captures exist.
- Add no new alpha content until the fps table exists. Item 4 adds people, but the film cap holds the total near
  today's.
