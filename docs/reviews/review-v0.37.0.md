# Review of full-lap 0.37.0 (18 Dec 2026)

Written 18 Dec 2026 by a review session (Opus), read-only apart from this file. Nothing was built, exported or
installed; rFactor 2 was not opened. Judged from the backup `out/backup/build_lap_v0.37.0` (built from `staging-0.37` at
`09b6db2`), against `out/backup/build_lap_v0.36.0` and Chris's 0.36.0 drive of 17 Dec. Work files, renders and film frames:
`work/review_v0.37.0/` (private, not committed).

**Words.** **SEEN**: read in a file, measured in the build with a tool, or looked at in a render or film frame (station,
side, file given). **ESTIMATED**: my judgement. Stations are lap stations (map stations within 1 m here).

**Sources.** Build files (`draw_budget.csv`, `barrier_cleared.csv`, `junction_layouts.csv`, `signs.csv`, `landmarks.csv`,
`materials/*.json`, the junction plan PNGs), `.claude/worktrees/staging-0.37/out/logs/build_v0.37.0.log` and
`film_check_v0.37.0.log`, `out/film_check/v0.37.0` in the same worktree; `config/materials.yaml`, `config/course.yaml`,
`data/tree_kinds.csv`; the game's own shader cache `ModDev/UserData/Log/Shaders/dynamic.cache` (read only); T-053's report
`work/vcol_check_t053/report.md` and its game-against-render sheets (Chris's 0.36.0 stills of 17 Dec beside renders of 0.36.0
with and without vertex colour). Tools: `tools/render_offline.py <build> <station> --triple --res 1280x720 --height 0.9`
(defaults: vertex colour on, as 0.37.0 should now draw in the game), `tools/alpha_cost.py`, `tools/popin_check.py`,
`tools/film_survey.py frame ... --grab`. Films, looked at only: 2023 onboard (`video_2023`) and 2022 road-car film
(`video_car2022`). Renderer caveats as `docs/offline-render.md`: no IBL probe, no fog or haze, saturation x1.5, so colour
strength offline is an upper bound on the game's.

## 1. Verdict and top findings

**Verdict: fit to export and drive. Nothing found blocks the Blender export.** The changes are all switchable and the
largest one, vertex colour (T-053), lives only in the material JSONs: if it looks wrong or misbehaves it can be turned back
without a new export (`pbr.scenery.vertex_colour_mode: "@Null"` plus `textures.py lap --only smc_` and
`build_mod.py --skip-gmt`, or the JSONs edited in place). Frame rate should be better than 0.36.0 where it was short:
triangles in the worst view are down 96k (12 % head-room, was 6 %) and the cut-out leaf area at the 13-14 km dip is down
40 % at its worst point.

**Before Chris drives (not blocking the export, but do them first, in this order):**

- **B1. The two-minute Material Editor test, extended to one BLEND material** (finding 1). 35 of the 48 materials that
  now ask for `AlbedoMultiply` are on `L2IBLSTANDARDBLEND`, the shader whose first compile of a new combination crashed the
  game on load in 0.18.0. The doc's test flips only `bld_render` (STANDARD). Flip `field` or `stone_wall` as well, in the
  installed 0.36.0, before installing 0.37.0. If the game stalls or crashes, ship with `"@Null"` on the BLEND set.
- **B2 (recommended, not blocking). Take the warm `film_tone` off the moor verge** (finding 7, section 4): 0.37.0
  renders the banks and verges beside the Mountain road orange-ochre where both films show green grass. A one-line
  config change, but it is vertex colour in the OBJs, so it needs a lap rebuild (about 75 minutes) before the export. If
  the coordinator does not want to rebuild, export as is and let Chris judge the moor with B1 done: the renderer
  exaggerates warm drifts, so the game may be milder.

1. **Vertex colour will change the look more than anything else in this build, mostly for the better** (SEEN offline,
   finding 5). Houses take their colours (Kirk Michael, Ramsey), fields become a patchwork of olive, gold and green closer
   to the 2023 film's June hay fields than 0.36.0's one green, bark and walls get their mossy courses. Too strong or
   wrong: the near moor (orange), some hedge masses (yellow-olive mottle at 16,854 L), the strongest house tints (teal).
2. **The four junctions now read as junctions from above and as open mouths from the seat, but race barriers and
   boards still close most of what the driver sees** (SEEN, finding 2). Quarterbridge and Ballacraine: boards and yellow
   barriers stand across the mouths at the driver's eye. Braddan Road is open and climbing, with the island and bollards.
3. **Braddan Bridge: the new Braddan Road retaining wall meets the survey wall in a sheared wedge and a separate block at
   about 2,590-2,600 R** (SEEN, `tr_2590.png`). It reads as a broken pier, not a wall turning a corner.
4. **The side roads' first stretch is a lighter asphalt than the course** (SEEN at Quarterbridge 1,920 L in
   `j_qb_1920.png`; both films show one sheet). `road_mouth` and `road_side` carry no vertex colour (`@Undef`) and sit on
   BLEND, the course on `L2IBLROAD`.
5. **Kirk Braddan's give-way and mini-roundabout signs stand 13-19 m past the give-way line** (SEEN, `signs.csv` 2,783 L
   and 2,789 R against the line at 2,770 m; `j_kb_2745.png`). Confirmed, as T-034 suspected.
6. **Trees: much closer to the films** (SEEN at Braddan 2,571, Sulby 30,600, Union Mills 4,097): full broadleaf crowns, no
   grey bare stems. Two faults: slim, very tall, very dark column trees where the film has none (Gooseneck approach 40,800 L,
   Glencrutchery Road 60,630 R; at Braddan 2,636-2,662 R the conifers are real but the form is too narrow); and the
   Ballacraine approach left (12,190 L) is woodland where both films show a dry stone wall with an open field beyond.
7. **The Mountain: the sea is in view where it should be, the moor near the road is too orange, the plants no longer
   pop in close** (SEEN). 47,840 (Verandah): the sea shows on the left as in the 2023 film, but a light cyan, not the film's
   dark blue. Switch-in nearest 311 m (0.36.0: 48 m).
8. **The plant guard cuts solid meshes too** (SEEN in `barrier_cleared.csv` and `pipeline/scenery.py`): 14 objects of
   hedge mass, bank and grass verge lost faces (57,320 bank 16 + verge 12; 9,364-9,419 hedge 26; 15,445 hedge 14). Removed
   faces in a solid surface leave holes by construction. None was visible in the renders at driving distance.

## 2. Junctions (priority 1)

All four rendered from the driver's eye on the lap build and compared with the 2022 car film (open roads, April light,
red and white barriers already out) and the 2023 onboard (race day). The plans in the build (`junction_*.png`) agree with
the map at each place (SEEN). Budget for all four: about +6 objects and +4,800 triangles in the busiest view (T-034 doc).

### 2.1 Quarterbridge, 1,900-2,010 m (`j_qb_1920.png`, `j_qb_1975.png`)

- SEEN: both discs where the films have them, the hatched area between them, double yellow lines both sides, stone gate
  piers with rounded caps on the right (also in the 2023 film at 57.4 s), padded red lamp posts.
- SEEN: from 1,920 the Peel Road mouth on the left is a pale grey sheet clearly lighter than the course (finding 2.5).
- SEEN: at 1,975 tall red boards stand close on both sides and fill the side screens; the New Castletown Road mouth is
  seen only between them. In the 2023 film (57.4 s) the left at this point is open grass with marshals. ESTIMATED: the left
  board run is longer than the film's; worth one look against the raceday survey rows.
- SEEN: a pale, flat wedge lies on the road edge left of the second disc at 1,975 (left of centre in `j_qb_1975.png`):
  probably the end of a footway or the outline of the lifted refuge island's pad. From above (`aq_qb.png`, camera 45 m
  up over 1,900 m looking at the junction) the Peel Road arm, its give-way lines and triangle, the first disc and the
  hatching are clean, with no hole or floating kerb seen; the pale paving west of the mouth ends against the grass in an
  angular, notched edge, and the pale wedge is a paved nose between the arm and the course. ESTIMATED: reads as concrete
  rather than footway; same cause as finding 4.
- Still a race-track corner because: the boards at the driver's eye, and the side roads' lighter colour make the mouths
  look like run-off. The discs are flat paint without the raised dome and arrows (T-033 open item).

### 2.2 Braddan Bridge, 2,560-2,680 m (`j_bb_2575.png`, `tr_2590.png`)

- SEEN: the left stone parapet and white railing, the red-brick Braddan Bridge House ahead with the Jubilee Oak in front,
  the blue mini-roundabout sign on the left (2,628 L), the right bank ivy-green: all as the 2023 film at 74-75 s.
- SEEN, fault: at about 2,590-2,600 R the Braddan Road retaining wall begins as a thick block with a sheared, sloping end,
  then a gap, then a second block with a ragged top (`tr_2590.png`, right of centre). In the 2022 film (197.9 s) and the 2023
  film (75.0 s) the tall rubble wall runs on unbroken and turns up Braddan Road. Fix in `data/junction_layouts.yaml` (the
  wall's start) and the survey wall's end in `data/roadside_survey.csv`, so the two meet in one corner (lane road, with
  edge for the survey row).
- The railing V at 2,625-2,635 L (T-034 open) was not in view from 2,590.

### 2.3 Kirk Braddan, 2,740-2,800 m (`j_kb_2745.png`)

- SEEN: give-way paint and triangles before the disc, black boards along the left, low stone wall on the right with
  greenery above, a lamp column: as the 2023 film at 81.2 s.
- SEEN, fault: the give-way sign and the blue mini-roundabout sign stand beyond the paint (`signs.csv`: 2,783 L and 2,789 R,
  "seen (video_2023 81.45 s)"; the line is at 2,770 m). The 2022 film (209.3 s) shows them on the approach island before the
  line; on race day (2023, 81.2 s) a sign stands on the left near the line. Move them to about 2,765-2,768 m in the sign
  audit row (`data/sign_audit.csv`), with the same 16 m correction that moved the paint (lane objects).
- Corrects the brief: **Kirk Braddan church is not missing.** `landmarks.csv` places the new church (J. L. Pearson, 24 m
  tower) at 2,794 m, 42 m left, and Old Kirk Braddan at 2,720 m, 66 m left; the render from 2,745 shows a large stone church
  on the left. ESTIMATED: in the 2023 film the tower stands ahead and left of the road from 2,750 m; in the render the church
  fills the left screen and its tower is cut off by the view's top edge. Worth one render looking ahead to compare where the
  tower stands (lane objects, T-016).

### 2.4 Ballacraine, 12,150-12,300 m (`j_bc_12190.png`)

- SEEN: signal heads on both sides of the approach, the white former hotel ahead, the 30 repeaters. SEEN: yellow race
  barriers across the St Johns mouth ahead hide the opened, level arm from the approach.
- SEEN, fault: the left of the approach is woodland and shrubs to the road edge. Both films show a dry stone wall with a
  grass top on the left and an open field beyond it (2022 754.2 s; 2023 248.0 s, spectators on chairs behind it). The
  tree run there wants checking in `data/tree_kinds.csv` and the wall in the survey (lane edge).
- The film-check regression at 12,240 L (wall moved from 2.8 to 8.2 m) is the model being right: the arm now opens there; the
  2023 survey row describes the approach wall and is placed late (its frame "at 12,235 m" still shows the approach).

### 2.5 What still makes them race-track corners (ESTIMATED, ranked)

1. Race barriers and boards across or along the mouths at the driver's eye (Quarterbridge both sides, Ballacraine ahead).
   They are real on race day, but the films at 2023 race pace show the mouths more open than the model: the board runs
   look longer and taller here than in the film (check `data/raceday_survey.csv` rows at 1,960-1,990 L).
2. The lighter side-road asphalt: a pale fan reads as run-off area.
3. Flat discs without dome or arrows; no white ring round the Jubilee Oak island.
4. Missing junction furniture the 2022 film shows: keep-left bollards on the Kirk Braddan island are correctly lifted for
   racing, but the signs that stood on it should stand at the line.

## 3. Trees and foliage (priority 2)

### 3.1 Likeness to the films (SEEN, renders against the 2023 frames at the same station)

| Station | Render | Film | Verdict |
| --- | --- | --- | --- |
| 2,571 Braddan (`vc_2571.png`) | Full broadleaf crowns to the bank, dark trunks, dapple | Dense broadleaf both sides, one tall pine left | **Much better** than 0.36.0's grey stems (T-053 sheet `cmp_2571`) |
| 2,590 Braddan (`tr_2590.png`) | A tall, very slim, near-black column behind the oak | Tall conifers at the left edge (2022 197.9 s), broader | Real tree, form too narrow (conifer run 2,636-2,662 R) |
| 4,097 Union Mills (`vc_4097.png`) | Broadleaf mass, copper beech, red-white blocks, wall | Similar | Good |
| 5,920 Glen Vine (`tr_5920.png`) | No columns in view; left is open lawn to a white house | Tall clipped hedge along the left, houses behind (2022 381.2 s, 2023 140.0 s) | Trees fine; **hedge missing on the left** (T-014) |
| 12,190 Ballacraine (`j_bc_12190.png`) | Woodland to the road both sides | Stone wall and open field left; hedge and cottage right | **Wrong on the left** (2.4) |
| 14,700 Glen Helen (`tr_14700.png`) | Steep bank, shrub cards, blue boards right | Wooded slopes, ferny banks, low stone wall right | Close; shrub cards on the bank read as flat tilted planes |
| 30,600 Sulby (`tr_30600.png`) | Tall hedge-and-tree wall right, long grass and field left | The same | **Good** |
| 22,300 before Kirk Michael (`tr_22300.png`) | Tall sod-hedge banks both sides, round trees ahead | (2023 frame not cut) | Plausible; the hedge faces carry the same yellow-olive mottle as 16,854 |
| 39,300 Ramsey, Hairpin woods (`tr_39300.png`) | Dense woodland, ferny bank, boards right | (not cut) | Plausible; hedge tops yellow-olive |
| 40,800 Gooseneck approach (`tr_40800.png`) | Plantation of slim dark columns on the left behind a bank | Hawthorn hedge in blossom, open hill; no plantation in view | **Wrong**: columns |
| 60,630 Glencrutchery Road (`bc_60630.png`) | Round crowns and two slim dark columns behind the boards | (not checked in film) | Columns look out of place (ESTIMATED) |

The "tall dark columns" reported at Glen Vine 5,940 m and Braddan 2,611 m: at Braddan they are real conifers drawn too
slim; at Glen Vine the film survey names "golden cypress" and "cypress" in the gardens (5,693-6,326 L, 5,714-6,524 R, both
`garden`), which is plausible for Leyland hedging, but the 2023 frame at 5,935 shows rounded garden trees and no columns in
view. ESTIMATED: the column form in `settings.tree_form_v3` for `cypress` and `conifer` is too narrow and too dark for the
Manx garden and shelter-belt conifers, which are broad (Monterey cypress, Scots pine, Sitka spruce). Widen the crown (about
1:3 width to height rather than the near 1:8 seen) and lighten it a step (lane edge, `pipeline/tree_kinds.py` and the
species table).

### 3.2 Frame rate of the trees (SEEN with `tools/alpha_cost.py`, same tool and stations on both builds)

| Station | 0.36.0 leaf area (screens) | 0.37.0 | Triangles of those kinds 0.36.0 / 0.37.0 |
| --- | --- | --- | --- |
| 2,000 | 12.00 | 9.65 | 452k / 331k |
| 2,250 | 11.14 | 10.72 | 415k / 290k |
| 2,500 | 12.08 | 9.30 | 353k / 252k |
| 13,250 | 8.50 | 9.37 | 349k / 217k |
| 13,500 | 14.31 | **15.78** | 324k / 202k |
| 13,850 | **21.21** | 12.82 | 270k / 151k |
| 14,000 | 10.39 | 8.09 | 289k / 153k |
| 5,940 | 2.47 | 2.16 | 189k / 143k |

- The worst point of the dip moves from 13,850 (21.2) to 13,500 (15.8): the worst leaf load in the 13-14 km stretch is down
  26 %. 13,250-13,500 rose 9-10 %: that 500 m had a 1 % low of 106 fps on 17 Dec, so watch it.
- ESTIMATED frame time, with the 0.36.0 review's 0.2 ms a screen: 13.5-14.0 km from 93 fps (1 % low, 17 Dec) to about
  105-110 on the test PC; 2.0-2.5 km from 95 to about 100 (triangles -96k at the worst view, leaf area -0.4 to -2.8
  screens). Both may still sit just under the 110 floor. Only a run settles it (T-002).

## 4. The Mountain (priority 3)

- **Moor plants** (SEEN, `popin_check.py`): MoorCover, MoorMid, MoorTall and MoorFringe switch in no nearer than 320-380 m;
  walking 42.5-55.5 km the nearest switch-in seen ahead is 311 m; plant triangles in view 18,957 (max 24,548), 83 objects (max
  107). Verge tufts still switch in at 100 m (12 objects, low). T-039's goal is met in the build.
- **Colour, near the road: too orange** (SEEN). At the Bungalow 49,552 (`vc_49552.png`) and the Verandah 47,840
  (`mt_47840.png`) the verges and the cut banks above the walls are ochre and orange with green patches. Both films show green
  grass beside the road and olive-green to straw slopes (2023 at 49,552 1,026.7 s; 47,840 992.0 s). The 0.36.0 offline render
  with vertex colour at 49,552 (T-053 sheet) was greener than 0.37.0, so the change is this build's: `moor_measured.film_tone`
  warms `moor_verge` (1.04, 0.94, 0.92), `scrub` and `moor_grass` (1.04, 0.97, 0.95), and `moor_bank` now shows its vertex
  colour drifts on IBL. The renderer exaggerates warm drifts (x1.5 saturation), so the game will be milder, but the direction
  is wrong next to the road. Fix: remove `film_tone` for `moor_verge` (keep it, or halve it, for the far slopes, where the film
  does read straw), and check `moor_bank`'s drift colours (lane far; `config/materials.yaml` `moor_measured`).
- **Colour, the far slopes: mostly right** (SEEN at 52,500, `mt_52500.png`): green enclosed fields falling to the right, a
  green and straw bank left, as the film at 1,085.8 s. North Barrule from 40,800 renders tan (`tr_40800.png`); the film shows
  it green-olive. Earlier "far land too green": not confirmed from the road at these places.
- **The sea**: SEEN in view at 47,840 on the left, where the 2023 film has it (992.0 s). Its colour is a light, saturated cyan
  in the render; the film's sea is dark blue under a pale haze. The renderer has no haze, so the game will be softer, but the
  hue is too green-blue. Dial `horizon.far_land.sea_blue` darker and less green (lane far). "No sea in view": dismissed at the
  Verandah; Kate's (54,200) and Creg-ny-Baa are T-052.
- **Also seen**: 44,700 L (`mt_44700.png`) a tall dark wall ends square and a lower grey wedge stands beyond it, the same
  wall-end fault as 0.36.0's Greeba 9,856 L (T-007); 54,200 (`mt_54200.png`) the moor right of the road is ochre again,
  the far enclosed fields green. No sea from 54,200 (Kate's view opens further on: T-052).
- **Not yet**: landmarks on the skyline (T-052).

## 5. Vertex colour (T-053)

### 5.1 Will it work, and is it safe? (SEEN and ESTIMATED)

- SEEN: 48 JSONs write `VERTEXCOLOR "AlbedoMultiply"`: 13 on `L2IBLSTANDARD` (bld_render, hedge, hedge_edge, veg_*, bark),
  35 on `L2IBLSTANDARDBLEND` (all ground, walls, roofs, the other bld_*). 27 write `@Undef` (kit, signs, water, windows,
  `tree_crown`, `road_mouth`, `road_side`). 0.36.0 wrote `@Null` on 51.
- SEEN in the game's own shader cache: the IBL standard option lists hold `VERTEXCOLOR` with the values `@Undef,
  AlbedoMultiply, AlbedoOverlay, AlbedoMultiply_MaskAlbA, AlbedoOverlay_MaskAlbA, AoMultiply`; a second, shorter list
  (`@Undef, AlbedoMultiply, AlbedoOverlay`) has `AlbedoMultiply` as its default (which shader that list belongs to could not be read from the cache), a sign
  the mode is a normal, used value. ESTIMATED: 80-85 % that it draws, as T-053 says.
- Risk (ESTIMATED, low but real): `AlbedoMultiply` on BLEND is a shader combination the game has not compiled for this
  track. In 0.18.0 the first compile of `ps30_IBLStandardBlend` for `road_mouth` crashed the game on load; BLEND has loaded
  cleanly since, so the shader itself is sound. Hence blocking-before-drive item B1. Recovery needs no export: the JSONs
  are read by name (`windows/ibl_switch.py`, `pbr.scenery.vertex_colour_mode`).
- The Blender export is not touched by this: the GMTs carry the colour stream already (the legacy shader has always drawn
  it), and the JSONs are written by the texture step.

### 5.2 What will change for Chris (0.36.0 still against the 0.37.0 render, same station)

| Place | 0.36.0 in the game (still) | 0.37.0 offline, vertex colour on | Better or worse |
| --- | --- | --- | --- |
| Kirk Michael 23,502 (`vc_23502.png`; still `c019_019`) | Every house white or pale grey | Teal house left, blue-grey right, buff and stone in the terrace | **Better**; the teal is strong against the film's pastel fronts |
| Ramsey 38,268 (`vc_38268.png`; still `c026_008`) | Lamp posts grey, the bin grey | Teal heritage lamp posts, warmer wall | **Better** (the film's posts are painted) |
| Field slope 16,854 (`vc_16854.png`; still `c016_027`) | One even green | Olive, gold and green parcels | **Better**: the 2023 film here is June hay and grazing, gold and green |
| Same view, hedge left | Dark green hedge | Olive with bright yellow mottle | **Worse**: the film shows a lower, greener bank (gorse flowers are yellow, but not over the whole face) |
| Braddan 2,571 (`vc_2571.png`; still `c005_010`) | Grey wall, pale bark | Warmer, mossy wall, darker bark | Better, small |
| Bungalow 49,552 (`vc_49552.png`; still `c030_025`) | One flat grey-olive | Orange-ochre verge and slopes | **Worse near the road** (section 4) |
| Ramsey street 38,025 (`bc_38025.png`) | (no still) | Blue, olive, cream houses | Plausible; olive house strong |

Scenery overall: offline the change is modest in brightness (tens of per cent on walls, bark and ground, as T-053 expected),
large in hue.

### 5.3 Things tuned while nobody could see them, and the dials (ESTIMATED unless marked)

1. **Contact darkening** (SEEN in the build log: 2,107 objects, `mean_factor_within_1m: 0.67`; walls 0.35, hedges 0.40,
   buildings 0.30 strength): ground within a metre of a wall, hedge or house foot is a third darker on average. Offline it reads
   as a soft dark band, acceptable; in the game it adds to the IBL ambient occlusion and the shadow. If the feet look sooty,
   halve the strengths in `scenery.contact_ao` (`config/course.yaml`, lane edge).
2. **Moor**: `moor_measured.film_tone` on `moor_verge`, `scrub`, `moor_grass` (section 4; lane far).
3. **Hedge masses**: the yellow-olive mottle on `hedge` at 16,854 L. Check the hedge vertex-colour drift range in
   `config/materials.yaml` (the hedge and vcol drift block) against the 2023 film's hedges; reduce its warm end (lane edge;
   T-014 owns hedges and is in progress).
4. **House tints**: the saturated teal (0.40, 0.64, 0.67, T-053 report) and blue fronts. Desaturate the family tints in
   `pipeline/styles.py` / `data/building_fronts.csv` looks by about a third toward the films' pastels (lane objects). Wait for
   Chris's look first: the renderer adds x1.5 saturation.
5. **Fallbacks, in order**: `AlbedoOverlay` (gentler), then `"@Null"` per material (`vertex_colour_mode` on its line).

## 6. Quick fixes (T-042) and the plant guard

- SEEN in renders: the BUS STOP lettering, beacons and Glen Vine signal were not re-rendered here (T-042 renders exist);
  Kennaa 11,180 (`fc_11180.png`): grey render house set back, white cottage at the road with a low white wall and pier, no
  porch on the footway: as the 2022 film at 696.8 s.
- **Plant guard** (`scenery.keep_barriers_clear`, SEEN `barrier_cleared.csv`): 170 objects, 3,190 faces, mostly
  `veg_shrubs` (1,536) and `veg_hedge` (1,386) cards. Largest cuts rendered: 60,631-60,749 R (`bc_60630.png`), 38,040-38,065 L
  (`bc_38025.png`), 57,320-57,328 (`bc_57300.png`), 9,364-9,419 R (`bc_9375.png`): no bite above the boards and no hole seen at
  driving distance.
- **Fault by construction** (SEEN in `pipeline/scenery.py` `PLANT_WALLS = bank|grass|hedge|verge|veg|ivy|fern`): the guard
  also deletes faces of solid meshes in plant-like materials: `bank` 16 and `grass_verge` 12 at 57,320-57,327, `moor_bank` 4
  at 55,364, `hedge` mass at 933, 1,056, 9,364-9,419 (26), 15,445 (14), 15,856, and `hedge_edge` at 6 places. A deleted face
  in a closed hedge or a bank is a hole (the faces behind are culled). Restrict the cut to card kinds (veg_*, hedge_edge,
  tufts) and push solid surfaces back or clip them at the board's face instead (lane edge, `clear_barrier_faces`).

## 7. Film check (`out/film_check/v0.37.0`)

Edges 97.3 %, buildings 88.4 %, 20 runs of 30 m or more (the same as 0.36.0), heights within class 96.1 %. Like for like
with 0.35.1: 97.37 to 97.33 %, 4 fixed, 9 regressed.

| Regression | Verdict | Why |
| --- | --- | --- |
| 2,620 R (wall 1.5 to 9.2 m) | **Model right, row stale** | The wall now turns up Braddan Road behind the footway; the films show the road opening wide right here (2022 197.9 s). The row describes the wall before the mouth |
| 12,240 L (wall 2.8 to 8.2 m) | **Model right, row placed late** | 2.4; the 2023 frame placed at 12,235 still shows the approach wall |
| 11,200 L (hedge 1.2 to wall 0.4) | **Boundary; row right** | 2022 at 696.0 s shows hedge to about 11,205 L, then the grey house's forecourt. The Kennaa wall run starts a few metres early or the cell straddles it. Start the run at 11,205 or accept |
| 6,430 L, 34,410 R, 35,670 R | Open from 0.36.0 | hedge-on-wall cells lost their bank (T-004) |
| 40,030 L, 47,910 L, 55,350 L | Open from 0.36.0 | marshal-post barriers gone with race-day life (T-004) |

The 0.36.0 review's "stone walls read low" artefact is still in the numbers (wall:mid 63 below, wall:note 59 below): T-004.

## 8. Reliability

- **Load and export** (SEEN in the log): the only warning, "a bend is tighter than the corridor width", was in 0.36.0's log
  too, and 0.36.0 loaded and exited cleanly on 17 Dec. Collision 1,425,076 triangles in 3,168 objects (0.36.0 1,417,205 /
  3,159), cache about 86 MB. 21,040 meshes and 17.19 M triangles (0.36.0: 18,639 and 18.57 M): fewer triangles, 2,400 more
  meshes (the moor plants' two-level instances), so the 85-minute export may run a few minutes longer. Pre-flight 0 problems,
  tests 457 passed (CHANGES).
- **Materials**: 90 JSONs (93 in 0.36.0: `scrub`, `moor_grass`, `moor_verge` back on legacy by design). Every
  `VERTEXCOLOR` value is one the shader lists. Shader risk as 5.1.
- **Unchanged and still to settle**: the 10 STANDARD and 4 BLEND flags not in the shader's UI list (T-053 report); harmless
  so far.
- `porches_no_room: 4` (Kennaa and three others, as intended).

## 9. Since 0.36.0, and the 0.36.0 review's findings

**Better:** four junctions laid out on the map with open, level arms; trees by film run with full crowns; leaf fill at the
13-14 km dip down a quarter; triangle head-room 6 to 12 %; moor plants no longer pop in close; the sea in view at the
Verandah; vertex colour should finally show in the game; six quick fixes. **Worse:** the near moor orange (offline);
hedge-mass and bank holes possible at 14 places; 13,250-13,500 leaf area +10 %. **Unchanged:** the 20 runs; the walls-read-low
artefact; Laurel Bank cutting and hillside boxes (T-007, not re-rendered).

| 0.36.0 finding | Now |
| --- | --- |
| 1 Short bumps x1.26 | Withdrawn by the building session (note in that review); Chris did not name any bump |
| 2 "Stone walls read low" is a film-check artefact | **Open** (T-004) |
| 3 Banking at 65 % of the figure | **Open** (T-003); Chris rated the road "very good", so low urgency |
| 4 Laurel Bank cutting, hillside boxes, Greeba wall end | **Open** (T-007), not re-checked |
| 5 Triangle head-room 6 %, dip fill-bound | **Mostly closed in the build**: 12 % head-room, dip -26 % leaf area; frame rate still unmeasured |
| Plan 1 Drive 0.36.0 | **Closed** (17 Dec) |
| Plan 6 13-14 km fill | **Partly closed** by T-015 |

## 10. The delta between this build and the north star

The north star: the most realistic rFactor 2 model of the TT Mountain Course possible, at a steady 60 fps (120 the aim) on
the Sim Centre's RTX 3080 rigs at 5,760 x 1,080. Ranked by how far each holds the course back; ties go by Chris's order
(junctions, foliage, Mountain views, then the rest).

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **The look has never been seen as built** | Vertex colour has been missing from every IBL material since 0.32.0; 0.37.0's colours (and every tint tuned since) are unproven in the game | 5 |
| 2 | **Frame rate unproven since 0.35.1** | No run on 0.36.0's weak spots since the trees changed; 13.25-13.5 km leaf area up; no rig run | 3.2 |
| 3 | **Junctions still read as race-track corners from the seat** | Boards and barriers across the mouths; pale side-road asphalt; Braddan Road wall join; Kirk Braddan signs late; Signpost, Parliament Square (0.38.0), the Nook and Governor's (on the A18) to come | 2 |
| 4 | **Hedges** | Missing or open where the films have tall clipped hedges (Glen Vine 5,920 L); hedge masses flat and mottled; guard holes | 3, 5.3, 6 |
| 5 | **Mountain near-road colour and the sea's hue** | Orange verges and banks; cyan sea; North Barrule tan | 4 |
| 6 | **Tree forms** | Slim dark columns (Gooseneck, start straight, Braddan); woodland at the Ballacraine approach where the film has wall and field | 3.1 |
| 7 | **Mountain landmarks and far views** | No skyline landmarks; Kate's and Creg-ny-Baa views unchecked | T-052 |
| 8 | **Banks, cuttings, wall ends** | Laurel Bank cutting, hillside boxes, square wall ends (from 0.36.0) | T-007 |
| 9 | **Checks that mislead** | Walls-read-low artefact; three survey rows now stale (2,620 R, 12,240 L, 11,200 L) | 7 |
| 10 | **Road data and camber** | Thin data start to Quarterbridge; banking at 65 % (the road felt very good, so last) | T-003, T-019 |

### Plan

Size S is under half a day, M one to two days. Each item is one task.

| # | Lane | Item | What to do | Done when | Size |
| --- | --- | --- | --- | --- | --- |
| 1 | platform (Chris) | **Vertex colour test, STANDARD and BLEND** | In ModDev (0.36.0 installed), Material Editor: `bld_render` and `field` to AlbedoMultiply at Ramsey 38,270 and the 16,850 slope | Teal posts, parcels, no stall; then install 0.37.0 | S |
| 2 | far | **Moor verge colour** | Drop `film_tone` on `moor_verge`, halve it on `scrub`/`moor_grass` within 160 m; check `moor_bank` drifts | Render 47,840 and 49,552: green verge, straw slopes, as the 2023 frames | S |
| 3 | platform (Chris) | **Drive 0.37.0 with the fps capture** | Export, install, CHANGES list; fps at 2.0-2.5, 13.0-14.0 km and the Mountain | Findings section with stations; T-002 numbers | S |
| 4 | edge | **Plant guard on cards only** | `clear_barrier_faces`: cut only card materials; clip or set back solid hedge, bank and verge | `barrier_cleared.csv` lists no solid material; no hole at 57,320, 9,390, 15,445 | S |
| 5 | road | **Braddan Road wall join** | One continuous wall turning the corner at 2,590-2,600 R | Render 2,590 against 2022 197.9 s | S |
| 6 | objects | **Kirk Braddan signs** | Move the two signs to 2,765-2,768 m | Signs before the line in a render at 2,745 | S |
| 7 | road | **Side-road asphalt** | Match `road_mouth`/`road_side` albedo and roughness to the course's L2IBLROAD look for the first 45 m | Render 1,920: no pale fan; film one sheet | S |
| 8 | edge | **Race boards at the junction mouths** | Check the raceday rows at Quarterbridge 1,950-1,995 L/R and Ballacraine 12,230-12,260 against the 2023 frames; shorten where the film is open | Render 1,975 and 12,190 against 2023 57.4 s and 248 s | M |
| 9 | edge | **Tree column form** | Broaden and lighten `cypress`/`conifer` crowns in tree form v3; recheck 40,800 L and 60,630 R rows in `tree_kinds.csv` | Renders at 2,590, 40,800, 60,630 beside the films | M |
| 10 | edge | **Ballacraine approach left** | Wall and open field at 12,150-12,225 L, trees back | Render 12,190 against 2022 754.2 s | S |
| 11 | edge | **Hedge mottle and Glen Vine hedge** (with T-014) | Reduce the hedge drift's warm end; tall clipped hedge at 5,900-5,960 L | Renders 16,854 and 5,920 against the films | M |
| 12 | far | **Sea hue** | Darker, less green `sea_blue`; then T-052 (landmarks, Kate's, Creg-ny-Baa) | Render 47,840 against 2023 992.0 s | S |
| 13 | platform | **Survey rows and check** | Correct 2,620 R, 12,240 L rows; decide 11,200 L; T-004's wall foot | Like-for-like regressions back to the six known | S |
| 14 | objects | **House tints after the drive** | If Chris finds them strong, desaturate family tints by a third | Chris's word | S |

**Order:** 1 and 2 before the export; 3 decides the frame-rate work and whether 14 is needed; 4-7 are small, visible
fixes for 0.38.0 alongside Signpost and Parliament Square; 8-11 are the next foliage and junction steps; 12-13 follow.
