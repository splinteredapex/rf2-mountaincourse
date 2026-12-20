# Review of full-lap 0.21.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus; read-only; this file is its only repo output). Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.20.0.md`.
**0.21.0 has not been driven.** It was installed at 03:10 on 14 Dec. Chris's 20:00 drive will be on 0.22.0 if that
passes its checks by 18:00, otherwise on 0.21.0 (handoff). Everything here comes from the backup, the logs, the film
check and offline renders.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.21.0.md` and `CHANGES_v0.22.0.md`;
- `git log d8a22bd..532c1d3` (the 0.21.0 version commit to "0.21.0 installed") and the staging merge `4d0fae5`;
- `docs/reviews/review-v0.20.0.md` (findings and plan), `docs/capture-review-0.19.2.md` (WP1-WP10),
  `docs/furniture-audit.md`;
- the logs `out/logs/build_v0.21.0.log` (421 lines) and `export_v0.21.0.log` (732 k lines);
- the film check `out/film_check/v0.21.0/` (accuracy, runs, regressions, heights, the 11 sheets) and
  `out/film_check/history.csv`, against `v0.20.0/`;
- the backups `out/backup/build_lap_v0.21.0/` and `build_lap_v0.20.0/` (`build_info.yaml`, `draw_budget.csv`,
  `crowd_spots.csv`, the scenery OBJs, the DDS headers);
- `config/course.yaml` (`manx_banks`, `survey_heights`), `config/materials.yaml` (`white_paint`), `config/crowds.yaml`
  (`marshals`, `spot_fence_film`), `data/mountain_white_walls.csv`, `assets/crowd/marshals.png`,
  `tools/film_check.py` (height check).

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Sources credited:**
- The 2023 onboard lap (`work/video_2023`). Frames were cut at true stations with
  `tools/film_survey.py frame video_2023 <station> --grab` (1,970, 2,100, 2,990, 22,860, 26,840, 43,010, 43,600,
  43,650, 43,700, 45,570, 45,900, 47,750, 49,490, 54,100, 55,800). They were looked at here and never copied.
- The survey rows from it and from the Harrison 2025 onboard (`data/roadside_survey.csv`, `data/raceday_survey.csv`).
- `data/mountain_white_walls.csv`, which cites the 2023 and 2025 films, the 2017 race film and the Subaru 2011 film.
- OpenStreetMap (ODbL) through `buildings.csv`; Poly Haven and ambientCG (CC0) as in `assets/cc0/CREDITS.md`.
- Renders: the film check's 35 renders and 11 sheets, plus 9 offline renders made here with
  `tools/render_offline.py` from the two backups, kept in the session scratchpad:
  - 2,960, 26,810 and 43,570 for both 0.20.0 and 0.21.0;
  - 54,070 and 2,070 for 0.21.0.

  Some show partner hoardings, so they are not for committing.

## 1. Summary, most important first

1. **The Manx banks change cuts through the tall hedges the films show** (SEEN in the height check and in renders
   against the 2023 film).
   - The film check's height share fell from 94.5 % to 90.8 %; "high" hedge fell from 99.7 % to 89.9 %.
     The edge share (96.7 %) does not show it.
   - 253 station-sides that the film classes high `hedge_bank` went from within class (about 1.8-2.0 m) to below
     1.5 m. COMPUTED: v0.20.0 against v0.21.0 `heights.csv`, 1-60 km.
   - The film notes at those rows say "dense hedge bank", "tall hedge on stone-faced bank", "very thick ivy-covered
     ... ~3 m" and "tall hedgerow ... ~2.5 m".
   - Renders show it. At 2,990 L the 2023 film (87.4 s) shows a continuous tall hedge with trees, which 0.20.0 drew
     and 0.21.0 now draws with gaps to the field. At 26,840 R the film (551.2 s) shows a dense hedge wall about 3 m
     high, which 0.21.0 draws as a low stone-faced bank with sparse growth and the field behind.
   - The change is right where the films show low banks with gorse (Brandish, Barregarrow, the left at 26,840).
     It is wrong where they show solid hedges. `gap_share: 0.35` and `hedge_base_share: 0.8` apply lap-wide whatever
     the row's class or note.
   - Part of the drop is the height check itself: it does not count the gorse and bramble tops (`Shrubs veg_shrubs`)
     as part of the bank. The two renders show the regression is real all the same.
2. **Some Mountain white walls stand where the film shows none** (SEEN, three frames). The walls at Guthrie's
   (W01-W04, 42.94-43.07 km) and at 45.6 km and 45.9 km (W09-W12) agree with the 2023 frames in kind: whitewashed
   culvert walls with rounded coping and a dark foot band.

   At the Mountain Mile (W05-W08, 43,565-43,646), the frame at 43,595 (918.9 s) shows:
   - on the left, rock netting over a cutting;
   - on the right, posts and wire on the falling slope;
   - a blue pad and low white walls only about 40-60 m ahead.

   At 43,650 (919.9 s) the left is red-and-white blocks and the right is posts and wire.

   0.21.0 draws two continuous white walls from 43,565 to the bend (render 43,570). 0.20.0 had the grey cutting wall
   on the left, which was closer. The film check flags the same stretch: 9 of its 21 regressions are at
   42.9-45.6 km. The band also renders as a broad saturated yellow; in the film it is narrow and dark (ESTIMATED: the
   offline renderer may over-light it).
3. **The furniture audit is the clearest gain since v16** (SEEN). Lamps on a film row went from 62 to 184. Lamps where
   the films show none went from 257 to 1. 121 rule gates went, and so did 20 grit bins and the 37 yellow posts.
   Render 2,070 against the 2023 film (62.7 s) shows galvanised kerb columns on the right with red pads, as filmed.
   Still by rule: **489 telegraph poles**, on the left from the Grandstand to Crosby. The films show them on the
   right. 8.5 m poles stand in mid-view in the Crosby, Cronk-y-Voddy and Rhencullen sheets, where the films show none
   that close.
4. **The white-paint fill is an emissive term, so it can glow** (SEEN `config/materials.yaml` `white_paint`; the
   effect is ESTIMATED).
   - `Emit_Color` 0.18 on `bld_render` and `wall_white` is added whatever the light: in shade, under tree tunnels, at
     dusk and in the mist variant.
   - It lifts every look of `bld_render`, so cream, pink and green renders brighten too. The Ballaugh green front
     already reads garish in the sheet.
   - Whether `L2BUMPSPECMAPT0XT1` honours `Emit_Color` at all is unproven.

   Safe at noon in sun. Watch a shaded white front (Kirk Michael 23.3 km, Kate's Cottage) and the variants. The knob
   is `fill` (0 = off), and changing it needs a GMT re-export.
5. **Textures: 1,880 MB is within budget, but about 200 MB of it buys nothing** (SEEN, the DDS headers).
   - `c_wall_mtn_white` and `s_wall_mtn_white` are 8192² DXT5, 170 MB for 308 m of wall. The pattern tiles every
     4 m, so that is about 2,000 px/m, and the gloss map sits on a material with spec 0.05.
   - `d_stone` grew from 2048 to 8192 (+64 MB). It is a detail texture that tiles every 2 m (about 4,000 px/m).
   - Most of the rest of the +910 MB is the far land: 31 tiles at 4096 (+500 MB). Those are seen from the Mountain,
     which is fair.
   - Cold load (ESTIMATED): about +5-15 s over 0.20.0. VRAM on a 10 GB 3080 is not at risk.
6. **Frame rate is still unmeasured, twelve builds on** (SEEN: no fps row in the findings since v12).
   - Worst 180° view at Full: 1,213,653 triangles and 873 objects (2,000 m), with Low, Medium and High all within
     budget.
   - 0.22.0 adds near-road trees and cut-out shade hulls: about 1.29 M in its worst view, plus shadow-map cost.
   - Every look item since 0.19 assumes headroom that nobody has measured.
7. **Reliability is good** (SEEN).
   - The build runs straight through: no hard stop, no resume.
   - Export: 14,364 meshes, exit 0, 0 errors, 123 animated stages all given their frame count. Unclassified materials:
     0.
   - Crowd: 0 unsupported floaters; 5 of 21,742 people in front of an edge.
   - The new film-check classifier gives true numbers: edges 96.7 % (0.20.0: 96.0), runs over 30 m 21 (36).
   - The film check's stations are now right, so its regressions are real; see 2.1 and 2.2.
8. **What 0.22.0 already fixes, and is not repeated in the plan:**
   - the Bungalow's standing crowd wall and stacked campers (SEEN, render 49,490 against 1025 s: the film has seated
     groups, one level car line and a gravel strip);
   - the Verandah's free-standing wall (render 47,750: the film has a 0.6-0.8 m retaining wall);
   - the yellow moor (every Mountain render is yellow-lime against the film's olive and brown);
   - crown card planes and flat trunks near the road;
   - build provenance and the early surface check.

## 2. Against the films, by the places 0.21.0 targets

### 2.1 Furniture: lamps, pads, gates (good)

- **Lamps** (SEEN, build log): `lamps_placed 180`, `lamps_seen 117`.
  - Render 2,960 L: the 0.20.0 rule lamp is gone, as in the film (87.4 s, no columns).
  - Render 2,070 R: columns at the kerb with red pads, matching the film (62.7 s) in side, colour and height.
- **Pads** (SEEN): 52 lamp pads (`dressing lamp_pad`), red on Bray Hill and Quarterbridge Road, black at Union Mills,
  as the audit's padding table. MOTUL lettering is not drawn (partner logos stay private).
- **Gates** (SEEN): `field_gates_film_shows_none 126`, `field_gates_drawn_by_survey 8`, `dressing field_gate 17`.
  None of the 11 sheets shows a gate where the film has none.
- **Left over:** telegraph poles (summary 3).
  - Render 2,960 R: a yellow crowd panel run where the film shows a grass verge and a hedge (from
    `data/raceday_survey.csv`, not the audit; ESTIMATED that the row is a few tens of metres off).
  - Crosby 8,0xx L: a white box (ESTIMATED: a portaloo or a block with no texture).

### 2.2 Marshals (in kind; check the motion)

- **Placement** (SEEN, build log):
  - 316 marshals from the films, 75 wavers, 26 huts, 22 posts;
  - 75 rule posts and 14 rule TV towers dropped;
  - 429 marshals behind the edge, 1 in front.
- **Look** (SEEN, `assets/crowd/marshals.png`): orange overalls with a reflective band, or an orange top over dark or
  blue trousers; caps, radios, furled yellow flags.

  The 2023 film at Quarterbridge (1,970, 57.1 s) shows bright orange **tabards over ordinary clothes** in a row behind
  the boards. The overalls read right at a distance. Up close, a tabard figure would be nearer (ESTIMATED).
- **Flip-book:** 12 frames at `fps: 12.0`, with the unit undocumented (`config/crowds.yaml` says so). Wavers may race
  or crawl in the game. Chris should look at Quarterbridge left.

### 2.3 Mountain white walls (half right)

See summary 2. From `data/mountain_white_walls.csv` and the frames:

| Walls | Stations | Film 2023 | Verdict |
| --- | --- | --- | --- |
| W01, W02 | 42,943-42,962 | 902 s | not checked here (data cites three films) |
| W03, W04 | 43,022-43,066 | 904.3 s: the white rounded wall at the right kerb ahead, black end block (SEEN) | right |
| W05, W06 | 43,565-43,598 | 918.9 s at 43,595: rock netting L, posts and wire R, no wall beside the camera (SEEN) | **check: wrong or about 50 m early** |
| W07, W08 | 43,612-43,646 | the white walls seen ahead at 918.9 s; 919.9 s at 43,657 shows red and white blocks L, wire R | position ±; the race-day blocks follow, as the data says |
| W09, W10 | 45,575-45,598 | 948.5 s: white coping and dark band at the right, about 20-40 m ahead (SEEN) | right |
| W11, W12 | 45,915-45,948 | 953.7 s: low white walls ahead on both sides (SEEN) | right |

The race-day bare rule is not quite what the 2023 film shows at 43.6 km: it has a blue pad and red-and-white blocks.
0.21.0 draws `air_fence_white` and `race_pad` at 0.1-0.2 m on the right at 43,600 (SEEN, the mesh). That is not
"bare"; check which row puts it there.

### 2.4 Manx banks (mixed)

See summary 1. Where it is right (SEEN):
- the low left at 26,840 (open with a big tree in the film);
- Brandish and Barregarrow, as the commit cites.

Where it is wrong (SEEN): 2,990 L and 26,840 R, and by the height check about 250 more station-sides, spread over
1-36 km and 54-60 km. The worst clusters are 26 km (34), 29-30 km (34), 2-3 km (32) and 18 km (14).

### 2.5 White paint (unproven, a glow risk)

See summary 4. The offline renderer does not model `Emit_Color`, so no render here can show the glow. Only the game
can.

### 2.6 The worst places of the capture review

- **Creg to Brandish:** opened to fields. The 55,370-55,420 R "extra barrier" run against the film's Monster boards
  at 5+ m is old.
- **Quarterbridge café:** cleared, with the fence along the café front. The film check's 1,970 view cannot confirm it
  (its camera heading differs).
- **Ginger Hall** (sheet, 32,520): the hotel front shows.
  - The left is white railings; the film shows the blue Carole Nash boards on a low wall.
  - The right is a blue panel fence beside the hotel; the film shows yellow barriers with a crowd.
- **Bedstead** and **Kate's own white:** not checked here.

### 2.7 Air fences (in kind)

The colours are from the 2023 film. Blue at Braddan, Union Mills and Quarry, and white and blue on the Mountain, all
read in the sheets. The printed branding bands are still absent (capture review WP6).

### 2.8 Moor and fields (moor not yet; fields better)

- **Moor** (SEEN, all five Mountain renders): still yellow-lime against the film's olive, brown and heather.
  - The dark domes above 300 m are gone (43,570: 0.20.0 against 0.21.0).
  - One large gorse clump stands at the 43.6 km bend.
  - 0.22.0 shifts the hue toward olive.
- **Fields:** per-field tints show at Barregarrow and Greeba (sheets 3 and 5). The pasture is still more saturated than
  the film.

### 2.9 Race-day spot fences (as designed)

`spot_fence_film` chose 7 yellow, 5 other and 18 nothing (SEEN, CHANGES).
- **Greeba Bridge** (10.6-10.8 km): crowd and yellow panels where the 2023 frame is quiet. That is by design: Chris's
  race-day rule, `spot_when_film_empty: 1.0`.
- **The Bungalow** (render 49,490): a red-and-white tape line on posts. The film shows posts with no tape (SEEN,
  1025 s). Check that 0.22.0's Mountain pass removes it. If not, it is a `race_barrier_tape` row.

### 2.10 Film check: what got worse (SEEN, `regressions.csv`, 21 rows)

- 9 rows at 42.9-45.6 km: the walls (2.3).
- 38,240 R, Parliament Square: the film's banner barrier on the kerb (Bremont) was lost. Now `building@1.8`; before it
  was `barrier@0.1`. ESTIMATED: the Ramsey fronts restyle moved a front onto it.
- 10,900 L: the blocks before the wall with spectators were lost.
- 1,850 R, 1,890 L, 8,000 R, 12,250 L: small shifts.

## 3. Reliability

- **Build:** one pass; `build_info.yaml` written (still no commit: provenance lands in 0.22.0).
- **Export:** 14,364 meshes, 190 materials, PBR 15 files and 127 maps, exit 0.
- **Collision:** 1,328,909 triangles in 3,097 objects; about 80 MB `.cbash` expected.
- **Known and unchanged:**
  - the warning "a bend is tighter than the corridor width; the verge mesh overlaps itself" (the known Governor's or
    Ramsey hairpin fold);
  - Ballaugh -2.72 g at 111 km/h (27,497) is still the worst vertical g.
- **Tools:** the classifier fix holds (unclassified 0). **The height check needs the same kind of fix**: count
  `Shrubs veg_shrubs` on a bank's crest as part of a Manx bank, or it will under-read every gorse-topped bank.

## 4. Performance (COMPUTED from the backup; the game unmeasured)

| Measure | 0.20.0 | 0.21.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | about 1.21 M / 870 | 1,213,653 tris / 873 objects | 1.5 M / 1,200 |
| Lap meshes / triangles | — | 14,338 / 14.50 M | — |
| Textures | 974 MB | 1,884 MB (516 DDS; 21 at 8192, 73 at 4096) | 3 GB per view |
| Crowd | — | 22,746 people, 22,671 volume cards | — |
| Animated stages | 50 | 123 (flags and 75 wavers) | — |

fps risk, ranked (ESTIMATED):
1. alpha overdraw on the Mountain: moor cards, verge straw and tufts;
2. crowd cards at the big spots (Creg, Bungalow, Kirk Michael);
3. 0.22.0's shade hulls in the shadow pass.

Texture size is not an fps risk while it fits in VRAM.

## 5. What to watch for in tonight's drive

Whether the build is 0.21.0 or 0.22.0, all of these apply.

1. **fps by km, at Full then High**, logged by TestBed: the 2 km start view, Glen Helen, Kirk Michael, Ramsey, the
   Bungalow and Windy. Floor: about 100-110 fps on the test PC for 60 on the 3080s.
2. **Load, cold and warm**, against 0.19.2's 113 s cold. Is the AIW stall gone? Is "No pit box waypoints found!"
   gone?
3. **Whites in shade:** Kirk Michael fronts, Kate's Cottage and the Mountain walls. Do they glow, or float off their
   shading? Lower `white_paint.fill` if so.
4. **Hedges:** Bray Hill to Quarterbridge, 2.9-3.1 km, 26-30 km. Do the tall hedges now read as gappy low banks?
5. **Mountain Mile 43.5-43.7 km:** white walls both sides where the rider remembers a rock cutting and fence?
6. **Marshal flags:** do the wavers flap at a believable rate (Quarterbridge left, Ballacraine)?
7. **Lamps and pads** on Bray Hill bottom and Quarterbridge Road: red, at the kerb, right-hand side.
8. **Telegraph poles** in mid-view at Crosby and Rhencullen.
9. As before: Ballaugh Bridge take-off at race speed, and the Governor's island hoardings.

## 6. review-v0.20.0 plan: what moved

| # | Item | State |
| --- | --- | --- |
| 1 | fps and load | **Open**: not driven |
| 2 | Film-check classifier | **Done** (`7578cc1`, tests `5d3c92a`) |
| 3 | Provenance and early surface check | **Done in 0.22.0** (`5d3c92a`) |
| 4 | Scenery IBL bisect | **Open** |
| 5 | Trees (WP8) | **In 0.22.0** (`scenery.near_trees`) |
| 6 | Mountain spot crowds, gravel strip | **In 0.22.0** |
| 7 | Mountain retaining walls | **Verandah in 0.22.0**; others open |
| 8 | Governor's island and corner boards | **Open** (card) |
| 9 | WP10 left-overs (33rd band, pale road 34 km, black slab 830) | **Open** |
| 10 | Road feel | Waits on the drive |
| 11 | Blocks white | Open; partly waits on IBL |

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a pass/fail 60+ fps on the
Sim Centre's RTX 3080 rigs. The table ranks what is still missing or wrong by how far it holds the course back. The
last column says what 0.22.0 does about it.

| Rank | Area | Missing or wrong | Evidence | 0.22.0 |
| --- | --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No fps since v12. 14.5 M triangles, 1.9 GB textures, 22.7 k crowd cards, alpha moor and verge; 0.22.0 adds trees and shade hulls | 4 | no; tonight |
| 2 | **Shader state** | Scenery IBL off. Whites lean on an emissive hack. Foliage is lime, pads flat | 1.4, 2.5 | no |
| 3 | **Hedge form** | Manx banks over-applied: 250+ station-sides of filmed tall hedge now low and gappy | 1.1, 2.4 | no |
| 4 | **The Mountain's look** | Yellow moor; misplaced walls at 43.6 km; band too bright | 2.3, 2.8 | moor hue, spectators, Verandah, gravel: yes; walls: no |
| 5 | **Trees** | Crown card planes, flat trunks, no dappled shade | sheets 2, 5, 10; renders 2,960, 26,810 | yes, near the road (unseen) |
| 6 | **Roadside furniture by rule** | 489 telegraph poles by rule, on the wrong side for 0-7.5 km; marshal tabards | 1.3, 2.2 | no |
| 7 | **Local film disagreements** | 21 runs over 30 m; Parliament Square banner barrier lost; Ginger Hall left; Governor's island | 2.6, 2.10 | no |
| 8 | **Road feel unverified** | Ballaugh -2.72 g; 21 car-run bump stations unused | 3 | no |
| 9 | **Texture waste** | About 200 MB at 2,000-4,000 px/m on walls and stone detail | 1.5 | no |
| 10 | **Light and sky** | Mist, fog and dusk untested; emissive whites in them | 2.5 | no |
| 11 | **Pits, AI, package** | `.aiw` speeds, `.rfcmp`, ModMgr install | findings | no |

### Plan

**Key:**
- **Effort:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.
- **Not repeated here** (0.22.0 does them): Bungalow crowds and cars, gravel strips, the Verandah wall, moor hue,
  near-road trees, provenance, the surface check.

| # | Who | Item | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris, tonight | **fps and load** | Section 5, items 1-2 | A Run section with fps by km at Full and High, and load times | S | none |
| 2 | Main session | **Manx banks by class** | In `scenery.manx_banks`, keep the solid hedge body (no `gap_share`, height from `survey_heights` high 2.3-2.4 m) where the row is high `hedge`/`hedge_bank` or its note says dense, tall, thick or a height over 1.8 m. Keep the broken gorse top for low and mid rows and notes that say gorse, grass bank or bracken. Also count `Shrubs veg_shrubs` on the bank crest in `tools/film_check.py heights` | Height share back to at least 94 % and "high" hedge at least 98 %; renders 2,960 and 26,810 against 87.4 s and 551.2 s | S | none (fewer gap cards) |
| 3 | Main session | **Mountain Mile walls** | Re-cut 2023 frames every 5 m over 43,540-43,700 (918-921 s) and the 2025 film at 755-757 s. Move, shorten or drop W05-W08 in `data/mountain_white_walls.csv`, and restore the cutting wall or rock netting on the left. Check the right-side air fence and pad at 43,600 against "bare". Narrow and darken the band to the film | Film check 43,570-43,660 agrees; render 43,570 against 918.9 s | S | none |
| 4 | Main session | **Telegraph poles from the films** | A per-side pole pass, as the lamp audit: drop rule poles where both films read the side and show none within 30 m; put the Glen Vine and Crosby lines on the right | Crosby, Rhencullen and Cronk-y-Voddy sheets without mid-view poles; a pole audit table | S-M | none (fewer objects) |
| 5 | Main session, after item 1 | **Scenery IBL bisect, then retire the emissive fill** | As review-v0.20.0 item 4. If IBL lands, set `white_paint.fill` to 0. If not, and the whites glow tonight, set it to 0.08-0.10 and list only the white looks, not every `bld_render` | Loads without `onFatalError 11`; a shaded Kirk Michael front at 0.8-1.1 of the sunlit road and no glow at dusk | M | low |
| 6 | Main session | **Texture right-sizing** | `wall_mtn_white` colour at 2048, gloss at 1024; `d_stone` and `n_stone` back to 2048 or 4096, with a test still at 1 m first | About -200 MB; the 1 m still shows no blur | S | none (load gain) |
| 7 | Main session | **Film-check regressions** | 38,240 R: restore the banner barrier in front of the restyled front. 10,900 L: blocks. Ginger Hall left: boards on a low wall in place of railings (32.4-32.6 km) | `regressions.csv` empty at these stations | S | none |
| 8 | Main session | **Marshal tabards** | Add 2-3 tabard figures (orange vest over dark or own clothes) to `tools/render_marshals.py`, for the groups the films log at corners (Quarterbridge, Ballacraine) | Render 1,970 against 57.1 s | S | none |
| 9 | Main session, card to Chris | **Governor's island and corner boards** | Carried from review-v0.20.0 item 8 | As there | S | none |
| 10 | Main session | **WP10 left-overs and the Crosby white box** | Carried from review-v0.20.0 item 9, plus the box at about 8,0xx L | Stills | S | none |
| 11 | Main session, after the drive | **Road feel** | Carried from review-v0.20.0 item 10, if Chris flags Ballaugh or the Ginger Hall bumps | Chris's notes | S-M | none |

**Order.** Item 1 decides everything that costs frame rate. Items 2 and 3 undo the two real regressions of 0.21.0;
both are cheap and both lower or keep the counts. Item 4 finishes the furniture audit's own "still to do". Item 5 is the
largest remaining look lever, because three fault families may be shader, not content. Item 6 is a free load gain.
Add no new alpha or crowd content until the fps table exists.
