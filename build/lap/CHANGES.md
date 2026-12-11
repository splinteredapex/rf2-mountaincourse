# full-lap v16p (11 Dec 2026, built on the Windows PC; installed in ModDev 11 Dec, 19:41)

v16o plus the review-v16m and review-v16o plans for edges, collision, street furniture and flags. Backup of v16o:
`out/backup/build_lap_v16o`. Backup of this build: `out/backup/build_lap_v16p`.

New in v16p:
- **Edges from the films, tightened**: survey rows re-placed on landmarks as well as junctions (landmark residual
  median 28 -> 3 m); the 2025 film wins over 2023 for fences, rails and open verges; the permanent edge behind race
  barriers (44 from notes, 136 from neighbours, estimated); wire fence on top of sod banks and walls whose notes say
  so (6.6 km); no free-standing bank where the hillside is already that high (1.0 km); mapped walls pushed off
  pavements (72); gateposts and five-bar gates at film openings (388 posts).
- **Mountain Mile set-back fence back** (Chris): only road-edge fencing within 2.5 m stays removed.
- **Street furniture from the films**: 9 bus shelters, 10 post boxes, 3 phone boxes; petrol forecourts the films saw.
- **Collision**: split by response (wall, barrier, air fence, bales); buildings collide out to 40 m; an unseen rim
  150 m out so a car cannot fall out of the world; trees off junction-mouth tarmac; rivers and ponds are a deep,
  slippery water surface (estimated grip).
- **Flags**: four wave phases, so neighbours do not flap in step; the flag is an S of three panels.

What to check in the game:
1. Load time and frame rate (2 km, Glen Helen, Ballaugh, Ramsey).
2. The Mountain Mile right side: post-and-wire 3-5 m out.
3. Gateposts and gates at drives; bus shelters and post boxes (Union Mills, Crosby, Kirk Michael).
4. Drive off the road on the Mountain: a wall stops you about 140 m out; drive into a river at Glen Helen.
5. Known, fixed in v16q: the Glen Helen crowd stands behind the film bank (hidden); MakeHuman logo on some tees;
   Grandstand people on the seats. The road paint is still the v16o paint (the survey-based paint is v16q).

Measured (build log): worst view 1,201,980 triangles and 1,155 objects at 2.0 km (budget 1.5 M, 1,200); textures
273 MB; 12,981 meshes, 124 materials; installed folder 3.2 GB. Film coverage: L film 82.1 %, map 4.8 %, bare runs over
100 m 0; R film 82.9 %, map 3.6 %, 1 run (133 m at 43.2 km).

# full-lap v16o (11 Dec 2026, built on the Windows PC; installed in ModDev 11 Dec)

v16m plus the first fixes from review-v16m and the motorsport crowd Chris asked for. Backup of v16m:
`out/backup/build_lap_v16m`. Still nothing seen in the game since v12: v16o is the build to drive.

New in v16o:
- **A motorsport crowd** (Chris 11 Dec: "leathers, branded motorsport t-shirts and jackets"): the 96 MakeHuman
  people re-rendered (counts from assets/crowd/people.json): 30 team t-shirts in ten invented colour schemes (colour
  blocks and a disc; no lettering), 14 softshell jackets, 10 one-piece leathers, 4 leather jackets over jeans, 30
  casual, 8 marshals in orange. Children are 8 to 16 (were toddlers). The crowd is mixed: 84 white, 8 Asian and 4
  African, with matching skins and body shapes. Note (review-v16o): MakeHuman's stock tee logo shows on about 15 cells. Arms-raised figures wave at head height inside the card (their hands were cut off).
- **Crowd cards fixed** (review-v16m): front cards no longer mirrored, so lettering reads the right way. Side cards
  are cropped to the middle 60 % (a smaller X from 30 to 60 degrees), none on people seen from behind, and marshals
  get one too.
- **The Grandstand full** on race day: 1,686 people standing on the tiers, about 3 in 4 places, aisles clear (was
  empty).
- **Stone walls with a hump-backed top** (a ridge 8 to 14 cm above the edges, wandering); **shrub clumps** of 3 or 4
  fanned cards (were single crossed cards).
- **Export pre-flight**: every OBJ object is checked for v and vt in step, and faces in range, before Blender
  starts. A broken file now stops the export at once (v16l ran 25 minutes before failing).

What to check in the game (the review-v16m plan, item 1):
1. Load time, cold and warm; frame rate at 2 km, Glen Helen, Ballaugh and Ramsey (Medium and Max shadows).
2. People at Bray Hill and Quarterbridge from 30 to 60 degrees (the X); a marshal as you pass; the Grandstand;
   lettering on team shirts reads the right way.
3. Bungalow car park from behind (campers and saloons); the flags wave (trace free of `flag_anim` errors).
4. A Mountain fence at 47.3 km L, and drive back up; the verge at 15.5 km (a cliff there in v16m; the collision
   skirt that fixes it is in v16p, not this build).

Measured (build log): worst view 1,143,404 triangles and 1,140 objects at 2.0 km (budget 1.5 M, 1,200); textures
273 MB; 12,506 meshes, 121 materials; installed folder 3.0 GB. Film coverage: L film 79.7 %, map 4.8 %, bare runs over
100 m 3 (0.4 km); R film 78.7 %, map 3.6 %, 6 (1.6 km).

# full-lap v16m (11 Dec 2026, built on the Windows PC; installed in ModDev 11 Dec, 12,500 meshes)

v16j plus everything planned for v16k and v16l, neither of which was installed: v16k failed to export (an empty
texture-animation frame list) and v16l failed because round sign-post caps had 8 corners but 4 UVs. That shifted the
OBJ's UV indices in every Signs object, and Blender then merged 110 objects and dropped about 30k faces per scenery
file. Both are fixed; `Mesh.face` now pads a short UV list, and `write_obj` keeps v and vt in step (it warns if not).
Backup of v16j: `out/backup/v16j`. Nothing seen in the game yet.

From v16k (see its notes, `out/logs/CHANGES_v16k.md`):
- **Collision as Chris asked**: wire fences give way, tree trunks solid within 12 m (846 posts, only where no wall,
  hedge or building stands in front), ground band to 150 m lifted to meet the verge (review-v16k), walls, hedges,
  buildings, tyre and air barriers solid. Signal backboards no longer collide as invisible slabs.
- **Flags fly**: 12-frame texture animation (`ANIM flag_anim` set in the export).
- **3D traffic signals**, **pillowed air fences**, film edges fitted to the model.

From v16l:
- Flag poles round (6 sides, tapered) with a finial; eaves on 2,105 buildings (roof overhang, soffit, fascia);
  shaggy hedges; round sign posts with caps and plate back rails.

New in v16m (Chris 11 Dec: "massively improve the realism of the crowd"; "what other models need improving?"):
- **Spectators rendered from 3D people** (MakeHuman CC0 figures and clothes; `tools/render_crowd.py`,
  `tools/pack_crowd.py`, `assets/crowd/people.png`): 96 posed, dressed people (64 standing, 12 seated in chairs,
  8 children, 8 marshals in orange, 4 waving), recoloured to a TT crowd palette, 16 of them seen from behind. Still
  one card per person (37,129 people). Pavement and front-row people get a second card at right angles with their
  side view, so they do not vanish edge-on. Credited in CREDITS.txt. Crowd atlas 4096 (was 2048).
- **Parked vehicles closed** (4,231 in car parks and campsites): the side outline extruded across the width, glass
  screens, a dark underside, the drawn back end, and four 6-sided wheels. About 100 triangles each (was 16).
- **Tents in 3D**: hooped domes with a door; bell tents with a canvas wall and cone roof. **Bikes** get tyres with
  width.
- **Crowd barriers** of tubes; **bunting** sags between its ends; **digital flag panels** in a cabinet with a sun
  hood; **five-bar gates** with real bars, stiles and brace; **marshal boards** 25 mm thick.
- **Budget**: worst 180-degree view 1.14 M triangles, 1,140 objects (budget 1.5 M, 1,200). Textures 273 MB.
  Coverage: film L 79.7 %, R 78.7 %; bare runs over 100 m L 3 (0.4 km), R 6 (1.6 km, mostly the Mountain Mile, as
  the 2025 film shows).

Check in the game: people at Bray Hill, Quarterbridge and Creg-ny-Baa (look right, not cut out badly, not too
shiny); flags waving; a car park at the Grandstand; a campsite; hit a Mountain fence (gives way) and a tree (solid);
warm load time.

# full-lap v16k (11 Dec 2026, built on the Windows PC; installed in ModDev 11 Dec, 12,500 meshes)

v16j plus Chris's 11 Dec asks (collision, moving flags, 3D traffic lights) and review-v16j's fixes. Backup of v16j:
`out/backup/v16j` (installed copy), `out/backup/build_lap_v16j`. Nothing seen in the game yet.

- **Collision as Chris asked** (`pipeline/collision.py`, `collision` in `config/track.yaml`):
  - post-and-wire fences give way: no collision on `fence_wire` (42,272 faces), everywhere on the lap;
  - the ground beyond the 32 m verge collides out to 150 m from the road edge (`CollGround_*`, 142,569 triangles),
    so a car through a fence or over a bank lands on the hillside instead of falling through;
  - a six-sided post round each tree trunk within 12 m of the road edge (10,098 trunks);
  - walls, hedges, banks, buildings, tyre and air barriers stay solid (CollSolid outlines).
  Collision 1.33 M triangles (v16j 1.05 M), cache about 81 MB predicted (v16j 64). Check: drive into a Mountain
  fence and down the slope; hit a tree; warm load time. Breakable fence panels (Moveable) are the next step.
- **Flags fly** (`pipeline/flags.py`): every flag on a pole (51 objects) is a 12-frame looping texture of the cloth
  rippling (`flag_anim00..11.dds`), set as GMT texture animation by `windows/export_gmt.py`. NOT seen in rF2: if a
  flag is still, check the export log for `ANIM` lines; if it races or crawls, `flags.anim_fps` in
  `config/crowds.yaml`. `flags.animated: false` puts the old card back.
- **Traffic signals in 3D** (45): housing with depth on a bracket, backboard with a white border, round lenses
  with tube visors, only green lit (`street_furniture.SIGNAL_LIT`; v16j lit all three). About 300 triangles each.
- **Air fences inflated** (3.1 km): modules pinched every 2.7 m, sides bulge, rounded top; printed boards keep
  their print.
- **Film edges fitted to the model** (review-v16j 4-5): gaps at film openings (drives, gates, lanes, lay-bys:
  1.5 km); wire fences named only in the notes drawn (27 rows); the Mountain Mile roadside fence stays gone (now
  bare 43.2-46.2 km R, as the 2025 film); edge feet clear of the road edge and behind pavements; 926 m not drawn
  through or behind buildings. Coverage: film L 79.7 %, R 78.7 %; bare runs over 100 m L 3 (0.4 km), R 6 (1.6 km,
  most the Mountain Mile).
- **Pit strip**: the building on team 2's garage spot is gone.
- **Objects**: walls merged over two chunks; worst view 1.10 M triangles, 1,140 objects (v16j 1,167; budget
  1,200). Textures 257 MB.

# full-lap v16j (11 Dec 2026, built on the Windows PC; installed in ModDev 11 Dec, 12,550 meshes, 2.5 GB)

v16i (14 m pit strip, packed quads, frame-rate steps) plus the film survey and side roads. Backup of v16h:
`out/backup/v16h` (copy back into `ModDev/Locations/SnaefellMountain` to return). Nothing seen in the game yet.

- **Edges from the onboard films** (`data/roadside_survey.csv`, 2023 onboard primary, Harrison 2025 second):
  walls, hedges, sod banks, fences and their set-back drawn every 10 m of each side where a film shows them;
  47.2 km left, 46.0 km right. Edge coverage (this build's report): film L 77.6 %, R 75.7 %; map L 4.8 %, R 3.6 %;
  film-seen open L 11.5 %, R 15.8 %; bare runs over 100 m: 3 on the left (0.4 km), 1 on the right (0.1 km).
  Independent check from the OBJs (edge within 6 m, below 250 m): left 50 -> 93 %, right 56 -> 95 %, neither side
  26 -> 1 %. Check: walls and hedges where you know them, especially the mountain-side open stretches (survey says
  open), and walls on the right that were missing.
- **Side roads carried on** past the first map piece to a reach by class (trunk/primary 300 m, secondary 250,
  minor 150, service 60; `scenery.side_road_m_by_class`): 56 carried on; trunk median 38 -> 298 m. Check:
  junctions now show a road beyond the mouth.
- New walls and hedges near the road collide like the others (CollSolid outlines).
- Numbers: worst view 1.09 M triangles, 1,167 objects (budget 1.5 M / 1,200: object count now close); collision
  1.05 M triangles, cache about 64 MB; textures 248 MB.

# full-lap v16h (11 Dec 2026, built on the Windows PC; installed in ModDev 11 Dec, 12,500 meshes)

v16g plus review-v16g's fixes, for tonight's test. Backups: `out/backup/v16g`, `out/backup/v16f`. Nothing seen in the
game yet.

- **Road colour**: high-grip strips grey (96, 97, 98; were buff); shaded tarmacs lifted halfway back and their moss
  tint halved (the shade was counted twice: once in the colour, once by the game's shadows). Still all seven on the
  PBR shader, albedos sRGB; `windows/ab_albedo.py plain / srgb / oldshader / pbr` as before.
- **Textures**: macro maps 1024 again (2048 cost 164 MB with no visible gain at driving distance): 280 files, 248 MB.
- **Pit lane**: strip 11.5 m wide (was 9.0); garage spots in a row 2.4 m behind each box (they overlapped the boxes by
  1.85 m), 4.9 m apart; boxes 16.8 m apart.
- **Flag panels**: search 60 m each way (was 30): 41 of 41, Bray Hill and Crosby now placed.
- **Corner boards**: Creg-ny-Baa 3 m up the bank (were at the kerb), Braddan 40 m later (out of the mouth).
- **Frame-rate steps without a rebuild**: `python windows/layout_only.py --step 1..4` (`config/perf_profiles.yaml`),
  `--step 0` back to the build's settings.
- Numbers: worst view 1.07 M triangles, 1,143 objects (full detail); textures 248 MB of the 1 GB budget.
- Next build: GMT packed quads (`performance.export.packed_quads`, off in v16h): about 618 MB off the 2.76 GB of
  meshes, computed.

## v16g (installed 11 Dec; backup out/backup/v16g)

Everything so far in one build for tonight (Chris: "a build inclusive of as many updates as possible"): v16f, its
v16f.1 `.aiw`, and review-v16f's fixes. Backups: `out/backup/v16f`, `out/backup/v16e`. Nothing seen in the game yet.

- **Whole road on the PBR shader**: all seven tarmacs (was road_asphalt only), every albedo marked sRGB, so no
  brightness step at material joins. A/B: `python windows/ab_albedo.py plain` / `srgb`.
- **Sharper ground**: macro textures 2048 (12.5 cm a texel; was 1024). Textures 404 MB of the new 1 GB budget.
- **Pit lane**: wall from -175 to +45 (no gap at the entry or the exit); boxes 17 m apart, garages on the strip, AUX
  spots inside both gates.
- **AI**: crest cap at the four crests in long bends; lap estimate 19:13.4. `.gdb` length 60.834 km (3D).
- **Flag panels**: kept 6 m out of road mouths; none within 400 m of a film panel; the film's Mountain Box panel.
- **Corner boards**: all seven film corners, 25-38 m runs, across closed side roads at Quarterbridge, Signpost and
  Governor's (both sides).
- Numbers: worst view 1.07 M triangles, 1,145 objects; textures 280 files, 404 MB.

## v16f (installed 11 Dec with the v16f.1 .aiw; backup out/backup/v16f)

v16e plus review-v16e's fixes. The installed v16e (with its v16e.1 `.aiw`) is kept in `out/backup/v16e`: copy it back
over `ModDev\Locations\SnaefellMountain` to return to it. Nothing below has been seen in the game.

- **Pit entry**: pit gates 10 m into the parallel lane; pit wall from -175 (15 m before the mapped fence, estimated) so
  no gap behind `xpitin`; AI escape corridor beside the strip stops short of the gates (6.15 m).
- **AI file**: lap_length, scores and sector lengths in 3D (60,831.5 m, as the game measures); garage spots 2 m off
  the pit boxes; crest cap 0.6 in bends under 800 m radius, 0.85 on straight crests (lap estimate 19:11.7).
- **Flag panels**: 41 of 41, now from 1.0 km (Bray Hill) on; largest gap 3.1 km; the one seen 290 m before the Creg placed
  as seen.
- **Corner boards** on the film's side: red Quarterbridge (R) and Ramsey Hairpin, blue Braddan (L) and Governor's (both),
  black Creg-ny-Baa (R); low black blocks at the Gooseneck (R). Signpost: none (junction mouth on its right).
- **Start straight**: dark blue tower 140 m after the line (film 2025); timekeepers' box note as the film.
- **Probe** and static reflection mapper at Bishopscourt (25.8 km, 2 m up), not 5 m over the start.
- Numbers: worst view 1.07 M triangles, 1,143 objects; textures 268 files, 215 MB.
- **v16f.1 .aiw** (copied in after the install; original `out/backup/SnaefellMountain_Lap_v16f_orig.aiw`), from
  review-v16f: pit boxes 17 m apart so the last box no longer sits on `xpitout`; garage spots beside each box on the
  strip (were 0.6 m off it, touching a building and a wall); AUX spots inside both gates; the crest cap at the four
  crests in long bends (17.5, 20.3, 21.3, 36.5 km back to 213, 221, 201, 176 km/h). AI lap estimate 19:13.4.
  Next build only: pit wall to +45 (closes the open 50 m beside the pit exit).

## v16e (installed 11 Dec with the v16e.1 .aiw; backup out/backup/v16e)

v16d plus the fixes from review-v16d (`docs/reviews/review-v16d.md`) and more from the films. v16d was never installed
(export stopped half way for this). Nothing below has been seen in the game yet.

- **Pit gates start at the pit wall** (2.1 m into the lane): with the line moved, 27 grid cars passed 2.4 m from
  `xpitin`. Reverb zones by station (were 150 m out); `ai_line.csv` stations wrap.
- **Road albedo marked sRGB** (DX10 header, same blocks): review-v16a's lead suspect for a pale, chalky road.
- **AI over straight crests** may unload 85 % (was 60 %): Ago's Leap, Crosby, Bishopscourt 150-153 mph (record car
  160-174); AI lap estimate 19:16.8 -> 19:11.6.
- Corner boards where the films put them: red Ramsey Hairpin, blue Governor's Bridge, black Creg-ny-Baa, low black
  Signpost (Quarterbridge, Braddan and Gooseneck sit on junction mouths: none). LED screen 70 m after the line.
- Creg-ny-Baa open scaffold stand; black-wrapped round bales: Gooseneck 4, Sulby Bridge 2, Mountain Box 5.
- Mile boards count from the timing line (were 150 m late).
- Numbers: worst view 1.07 M triangles, 1,139 objects (as v16d); textures 268 files, 215 MB.
- **v16e.1 .aiw** (copied in after the install; the original is `out/backup/SnaefellMountain_Lap_v16e_orig.aiw`):
  lap_length and scores in 3D (60,831.5 m, as the game measures), garage spots off the pit boxes, the AI escape
  corridor beside the pit strip short of the pit gates, crest cap back to 0.6 in bends under 800 m. In code, not in
  this install (next build): pit gates 10 m into the lane with the wall from -175, flag panels in towns, board sides,
  the start-straight tower, the probe at Bishopscourt.

## v16d (11 Dec 2026, built on the Windows PC; installed in ModDev)

Full rebuild from `grip-and-events` (to commit 9188773). Previous installed: v16a (`out/backup/v16a`). v16b and v16c
were built but not installed; v16d carries all of them. Nothing below has been seen in the game yet.

Sources for the 11 Dec changes: five onboard films logged by Fable (`docs/film-2025-harrison.md`,
`docs/film-2023-2017.md`, `docs/film-2016-higgins.md`, `docs/film-2026-explained.md`); findings "11 Dec: films
against the build". Chris: aim for the modern look the films agree on; start line, widths and kinks decided by him.

## Road (Chris's decisions, 11 Dec)

- **Start line 150 m back** (`finish_m: -150`; timing line at station 60,642.5). Waypoint 0, grid, start lights,
  sector lengths (15,450 / 38,316 m) and the timekeepers' box follow the line; stations elsewhere unchanged.
  **Check first**: AI leave the grid, lap and sector times appear.
- **Road width by stretch** where the films agree: Glencrutchery Road 8.5 m, Greeba to Kirk Michael 6.7 m, Mountain
  6.6 m (was 7.3 m almost everywhere). Range now 5.0 to 8.5 m.
- **Six centreline kinks smoothed** (9.3, 20.9, 27.5, 33.0 Kerrowmoar, 38.6, 51.8 km): tightest radius doubled, line
  moved at most 2.45 m; lap 60,792.5 m (3.4 m shorter).
- **Colours**: every tarmac neutral-to-cool grey (they all had blue lowest; the shaded ones green-highest: the
  likeliest material cause of the green road). Grass less blue, walls darker, weathered kerb black dark grey.
- Painted kerbs: 16 new black-and-white, red-and-white at Douglas Road Corner and Kate's Cottage.

## Course dressing

- Bales replaced (Chris approved): logged bales are blue-sheeted block barriers 1.2 m high; slow-corner barriers are
  plain 1 m boards. Built at Guthrie's (red), Creg-ny-Baa (black), Signpost (red) only: the colour list's other
  corners were skipped by the radius and wall rule (review-v16d 6; fixed for v16e).
- Corner and mile boards orange-red with navy bands (2025 film). LED screen opposite the Grandstand; Grandstand
  tower at the far end. Mountain Mile: 77 verge marker posts, set-back fences kept. 39 red-flag panels.
- Pace notes moved (boards, posts, cameras only): Kate's Cottage 54,620; Cruickshank's 38,450; Glen Duff and
  Glen Tramman swapped.
- From v16b/c: road age by dated 2025 surface (undated road identical to v16a), scoreboard removed, Noble's Park
  stand, chunk_merge, flat terrain coarser beyond 60 m.

## Numbers

12,247 meshes, 8.05 M triangles; textures 266 files 214 MB (budget 256); worst 180-degree view: low 0.89 M / 1,009
objects, full 1.07 M / 1,139 objects (budgets 1.5 M / 1,200); AI lap estimate 19:16.8.
