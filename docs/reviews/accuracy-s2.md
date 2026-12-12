# Accuracy pass, sector 2: Ballacraine to Ballaugh Bridge (12,300 to 27,500 m)

12 Dec 2026. Build judged: v16r (`build/lap`, main tree) before; a test section `s2_test` (12.2 to 27.6 km, not
committed) built from this branch after. Source for what the rider sees: the 2023 onboard (`video_2023`), with the
2025 onboard (`video_harrison`) as a check. Everything below is from offline renders and the checker; nothing was run
in the game.

## Result

| | Before (v16r) | After (this branch) |
| --- | --- | --- |
| Places scored | 105 | 105 |
| Mean score (0 to 3) | 1.50 | 2.38 |
| Score 3 / 2 / 1 / 0 | 0 / 54 / 50 / 1 | 45 / 55 / 5 / 0 |
| `accuracy_check` edges agree | 92.7 % (wrong 148, missing 38, far 8, extra 27; n = 3,037) | 94.0 % (wrong 110, missing 27, far 2, extra 43; n = 3,033) |
| `accuracy_check` buildings present | 63.8 % | 86.6 % |
| the same within 20 m (`--building-tol 20`) | 78.9 % | 93.5 % |
| Runs of 30 m or more not agreeing | not split by sector (98 on the lap) | 13 in the sector |
| Film building rows styled onto a mapped footprint / added beside the road | 153 / 26 (test build before the station fixes) | 180 / 9 |

Scores: 3 = the edge kinds, buildings and openings on both sides are what the film shows; 2 = one side or one
feature differs; 1 = the place reads as somewhere else; 0 = nothing agrees.

Two cautions about these figures.

1. The "before" scores were made beside film frames picked through the survey's own stations. Where the survey was
   misplaced (below), the frame beside the render was of a place 50 to 190 m away, so some "before" scores judged the
   wrong pair. The "after" frames use the corrected stations.
2. The checker's "before" row uses the survey as committed and the "after" row the survey with the station fixes
   applied (what the generator read in each case). The checker cannot see a misplaced survey: it compares the build
   with the survey, not with the ground. The old checker gave 86.3 % for the v16r edges; the step to 92.7 % is the
   checker's own corrections (below), not the build.
3. The "after" scores were made on the render set of build 10 of this pass. Builds 11 and 12 then added the
   barrier, stand and Ballaugh house fixes; the ten places those touch (14,500, 14,526, 14,700, 15,300, 21,900,
   22,937 to 23,300, 27,300) were scored again on the final set. The other places were not looked at again; the
   saved images are all from the final build.

## The largest finding: the survey's stations were wrong over a third of the sector

The film survey places each row by film time through a speed model between anchors. Checked against mapped
junctions and building footprints, by film frame, the 2023 rows sat:

| Stretch | Offset to add to the survey (m) | Basis |
| --- | --- | --- |
| Ballig to Laurel Bank | 0 to -5 | side road 13,112; houses 13,181 to 14,236 |
| Black Dub, Glen Helen | -30 to -50 | hotel front alongside at 326.9 to 327.3 s, mapped 15,474; survey said 15,522 |
| Creg Willey's to Cronk-y-Voddy | -30 to 0 | houses 16,232 to 16,374; crossroads 17,412 |
| Handley's | 0 to +24 | junctions 19,170 and 19,373 |
| Barregarrow top | **+186** | chapel and crossroads at 421.3 to 421.6 s, mapped 20,329 to 20,357; survey said 20,148. The 2025 film's chapel row, the pace notes and the reference log agree with the map |
| Barregarrow bottom | 0 | white bridge parapets 20,887 |
| 13th Milestone to Kirk Michael | -35 to +85 | track 21,366; lane 22,442; fit of the first houses |
| Kirk Michael village | **+72 to +133** | Old Courthouse 22,989 (481.0 s), Ebenezer chapel 23,138 (484.0 s), Christian Avenue 23,471, Cooper's Close 23,649 |
| Filling station | **+123** | canopy alongside at 499.7 s, mapped roof 24,025; survey said 23,902 |
| Rhencullen | +45 to +100 | Orrisdale road 24,241; nine houses 24,355 to 25,096 |
| Bishopscourt to Alpine | +135 to +55 | farm 25,398 to 25,426; cottages 26,233 and 26,485; between them estimated |
| Ballaugh | +50 to 0 | terrace 27,387; bridge junctions 27,515 |

So from Kirk Michael to Ballaugh (about 5 km) and at Barregarrow the film's houses, walls, fences and barriers were
being drawn 50 to 190 m from where they stand, and the film looks were going onto the wrong mapped houses.

Recorded as data: `data/survey_station_fixes_s2.csv` (44 rows; columns `film,station_m,shift_m,basis`, the format and
meaning of sector 3's `data/survey_station_fixes.csv`: linear between rows, a shift of 0 closes a group). 35 rows for
the 2023 film and 9 for the 2025 film at Rhencullen, which drifts the same way by a little less. Each row says what
was seen and at what film time; rows marked ESTIMATED or MEDIUM rest on a fit or a single junction. For the test
build the fixes were applied to a working copy of `data/roadside_survey.csv` (1,128 rows moved); **that file is not
committed**, so the merged `tools/film_survey.py merge` must apply the fixes file.

Effect in the test build: 180 / 9 against 153 / 26; the chapel at Barregarrow is no longer drawn twice (once as
the landmark at 20,357, once as a "film look" 190 m early).

## What changed

General (whole lap, keyed to the survey's words or to materials; other sectors need not rebuild these):

- **Sod banks and rock** (`pipeline/scenery.py` `_wall`): banks rounded (shoulder at 62 % of the height, slow wander
  of 17 to 37 m), at least 1.25 times as wide as tall (rock 0.6), top in verge grass, continuous metre UVs (the OBJ
  writer ignored given UVs except for hedges, so faces read as a quilt), rounded ends, bracken, gorse and heather
  clumps on the face every 0.9 to 2.6 m. Hedge on a bank as wide as the bank.
- **Materials** (`config/materials.yaml`): `sod` detail from the pasture photo set at 2 m (the grass photo had no
  contrast); `bank` macro variation 0.22 and hue drift 0.08; `rockface` procedural (the photo was a built wall);
  `wall_white`; `bld_render` streak and variation 0.03 with a small hue drift. `texgen.macro_wall(hue=)`.
  Bank and render **colours are as v16r**: the brightening tried first was reverted when the renderer fault was found.
- **Trunks**: `tree_bark_plates` [98, 80, 66]; `styles.bark_red`; `trees.BARK_PX` pine, cypress, Douglas fir
  (painted on the crown cards: these were the orange poles); pine share in mixed woodland 0.3.
- **Survey notes now read** (`_survey_edges`): white-painted walls, red-and-white blocks, railings (colour, on a
  low wall), post-and-rail and picket fences drawn open, hedge behind a fence, hedge or scrub on a bank, heights
  written in the note, trees named in an edge note.
- **Survey tree rows** (`_survey_trees`, new): `canopy_over_road` and `trees_close` rows plant broadleaf trees at
  the edge (1,020 canopy trees and 607 close trees in this sector).
- **Race barriers** (`pipeline/dressing.py` `survey_barriers`): a barrier the film saw is stopped only by a real
  junction mouth. `sc.mouth` also marks any mapped path within 9 m beside the course, which dropped the blue barrier
  at Glen Helen (film 306.8 s; 14,630 to 14,692 m right once the stations are fixed) and the boards by the stand.
- **Stands** (`landmark_models.stand`): where the ground falls away the lowest row stands just under road level.
- **Bridges** (`landmarks._map_bridges`): per-bridge `overrides` in `config/landmarks.yaml` (look, railings on a
  low wall, adverts off).
- **Film buildings** (`pipeline/film_buildings.py`): duplicates what sectors 1 and 3 built; the coordinator is
  merging the three. Only in this one: the filling-station canopy on the map's `roof` footprint, building kind from
  the film row, `build/<section>/buildings.csv`.
- **Checker** (`tools/accuracy_check.py`): ranks survey rows as the generator does; reads section builds;
  `--building-tol`; red-and-white blocks and painted walls count as wall or barrier; rails in the Walls object count
  as fence.
- **Renderer** (`tools/render_offline_blender.py`): the grain map is read as data (the coordinator's one-line fix;
  `--grain-linear` is now a no-op).

Sector facts (data and config):

- `data/survey_station_fixes_s2.csv` (above). SEEN by frame except the rows marked.
- `config/landmarks.yaml`: Glen Helen Hotel (cream, pub) on its mapped footprint; Black Dub buildings; a scaffold
  stand before Black Dub (SEEN 302.9 to 304.2 s; place within 30 m and size ESTIMATED); a cream house at the road
  before Ballaugh (SEEN 558.5 s; which footprint ESTIMATED); bridge overrides: Ballig and Barregarrow Bottom
  white-painted with no adverts, Ballaugh white railings on a low wall (all SEEN).

## Budget

Per 180-degree view, 13.5 to 26.5 km (`tools/view_budget.py` method on the section build): objects median 296, max 446 at 22,500 m (limit 1,200); triangles median 597,987, max 888,579 at 13,750 m (limit 1.5 M). Scenery faces in the section build 1,557,862 before the pass and 1,814,067 after (+16 %): bank rounding and face clumps, edge trees, open fences, more film barriers (boards 162 to 266 m, panels 184 to 430 m, sheeting 66 to 198 m once paths beside the road stopped blocking them). Textures 263.1 MB on disk and in video memory, unchanged (limit 1 GB). The v16r lap build gives lower triangle figures for the same road (median 299,349, max 527,553) ; why a section build counts more than the lap build was not looked into, so compare section with section (v16r's own section figure was not taken; build 7 of this pass, before the trees and barriers, gave median 588,358 and max 890,383). Load time was not measured.

## Still below 3, and why

Score 1 after the pass:

- 12700 m (Ballig approach): film: hedge and trees hard on both edges; build: wide open verges, spectators
- 17243 m (Cronk-y-Voddy Straight): a two-storey house at the kerb right; film has hedge, the house and bungalow sit back
- 23130 m (Kirk Michael): film: stone hall left, chapel and white terrace right; build: wall and trees left, wall right
- 24500 m (Rhencullen): solid brown wall left where film has an open picket fence; crowds where film has none
- 26380 m (Alpine): hut, tape and crowd where the film shows an empty verge

The places at 2 fall into a few groups, most frequent first:

1. **Crowds, car parks and yellow panels where the 2023 film has none** (13,662, 15,300, 18,100, 20,100, 24,500,
   25,700, 26,300, 26,380, 27,474). They come from the viewing-spot and dressing data, not from this pass.
2. **Houses too large, too near or the wrong colour** (16,300, 17,243, 17,700, 22,500, 23,290 to 23,900, 24,300):
   a mapped footprint is styled by rule where no film row names it, and pastel renders appear where the film is white.
3. **Edge set too far back or the wrong kind on one side** (12,700 to 12,730, 13,300, 15,100, 16,700, 17,100, 27,100).
4. **Woods read as bare-trunk pines** in the glens where the film is broadleaf to the ground (12,500, 13,868).
5. **Kirk Michael centre** (23,100 to 23,130): the forecourt side by the Mitre and the hall opposite the chapel need
   landmark work from the film; the placement is now right, the buildings are not.

## Only the game can show

- Whether rFactor 2 multiplies the grain map in linear or gamma space, so whether banks, grass and render are as
  bright there as in the corrected offline renders.
- Bank and hedge shape at riding height and speed, and the face clumps and edge trees for popping at LOD range.
- Frame rate in Glen Helen and Kirk Michael with the added trees and clumps (the offline count is inside the budget).
- Collision of the red-and-white blocks, the railings and the raised stand.

## Per place

| Station (m) | Place | Before | After | After: what is seen |
| --- | --- | --- | --- | --- |
| 12300 | Ballacraine exit | 2 | 2 | boards and building left, hedge right; film has a stone wall under the banner and a gable |
| 12500 | Ballaspur approach | 2 | 2 | white padded wall and red-white blocks as film; woods read as bare-trunk pines, film is broadleaf to the ground |
| 12580 | Ballaspur | 2 | 2 | blue sheeting left as film; right bank still more open than the wooded bank |
| 12700 | Ballig approach | 1 | 1 | film: hedge and trees hard on both edges; build: wide open verges, spectators |
| 12730 | Ballig Bridge approach | 1 | 2 | hedges both sides now, but set back behind wide verges |
| 12900 | before Ballig Bridge | 1 | 3 | hedges and tree tunnel both sides |
| 12985 | Ballig Bridge | 2 | 2 | white parapets as film (269 s) but they start too early and stand too tall |
| 13100 | after Ballig Bridge | 1 | 3 | white wall right, white house and barriered side road left |
| 13300 | towards Doran's | 1 | 2 | tall hedge left where the film has a grass bank; right agrees |
| 13500 | before Doran's | 2 | 3 | stone wall right, bank left |
| 13662 | Doran's Bend | 1 | 2 | bank with bracken left, hedge right; skid marks and crowd on the bank are not in the film |
| 13700 | Doran's exit | 1 | 3 | bank left, hedge right |
| 13868 | Laurel Bank | 1 | 2 | bank left, hedge and kerb right; film's wood is taller and closer |
| 13900 | Laurel Bank exit | 1 | 2 | as 13868 |
| 14100 | towards Black Dub | 2 | 2 | stone wall right as film; chevron boards left missing |
| 14224 | Black Dub | 1 | 2 | timber picket fence and white building right as film; green shed left stands larger and closer than seen |
| 14300 | after Black Dub | 1 | 2 | hedge left lower and further back than the film's |
| 14500 | Glen Helen approach (cutting) | 1 | 2 | natural rock left; the stand now stands at road level right, but empty and without the boards along its front |
| 14526 | Glen Helen approach | 1 | 2 | sponsor boards along the right as film; a hedge still cuts the Black Dub gable and the stand has no spectators |
| 14700 | Glen Helen 1 | 1 | 3 | clothed bank left, stone wall and white parapet right |
| 14900 | Glen Helen 1 exit | 1 | 2 | bank left, wall right; wire fence on the wall is not in the film |
| 15100 | Glen Helen straight | 1 | 2 | left reads as a clipped hedge wall, film has a ferny bank; wall right agrees |
| 15300 | Glen Helen 2 approach | 1 | 2 | yellow barrier line right as film; crowd and flags on the left bank are not in the film |
| 15500 | Glen Helen (hotel) | 1 | 2 | boards right after the hotel as film; left hedge too regular |
| 15522 | Glen Helen (hotel) | 0 | 3 | hedge-bank left, boards right |
| 15700 | Sarah's approach | 2 | 3 | stone wall left, fern bank right |
| 15812 | Sarah's Cottage | 1 | 2 | hedges both sides; film has black boards left |
| 15900 | Sarah's exit | 2 | 2 | hedge left, hedge right where film has a bank and fence |
| 16074 | Creg Willey's Hill | 1 | 2 | bank right as film; wire fence left where film has trees and verge |
| 16100 | Creg Willey's Hill | 1 | 3 | open left, bank right |
| 16300 | Lambfell | 2 | 2 | houses right larger and nearer than the one white house seen |
| 16500 | Lambfell | 1 | 2 | bank right, hedge left; bungalow left not in frame |
| 16700 | Cronk-y-Voddy approach | 2 | 2 | hedge left where film has a low bank; trees and houses right too near |
| 16900 | Cronk-y-Voddy | 2 | 3 | open both sides, bank right |
| 17100 | Cronk-y-Voddy | 2 | 2 | hedge left where the film is open with a fence |
| 17243 | Cronk-y-Voddy Straight | 1 | 1 | a two-storey house at the kerb right; film has hedge, the house and bungalow sit back |
| 17300 | Cronk-y-Voddy Straight | 2 | 3 | hedges both sides |
| 17500 | Sartfell (crossroads) | 2 | 3 | bank with rail left, hedge right, hatching |
| 17700 | Cronk-y-Voddy end | 1 | 2 | large blue-grey house at the kerb right; film has a clipped hedge, house behind |
| 17900 | Drinkwater's approach | 2 | 3 | open both sides |
| 18100 | before the 11th | 2 | 2 | trees left as film; car park and crowd right not in the film |
| 18300 | 11th Milestone | 2 | 2 | trees on mown grass left where film has scrub; car park ahead |
| 18312 | 11th Milestone | 2 | 2 | as 18300 |
| 18500 | after the 11th | 2 | 3 | hedges with hawthorn both sides |
| 18700 | towards Handley's | 2 | 2 | hedge and trees left; right is fence and open field where film has trees |
| 18900 | Handley's approach | 2 | 3 | open left, hedge with hawthorn right |
| 19100 | Handley's | 2 | 3 | tall stone wall and house right, hedge left |
| 19114 | Handley's | 2 | 3 | as 19100 |
| 19300 | after Handley's | 2 | 3 | hedges both sides |
| 19500 | towards Barregarrow | 2 | 3 | hedge left, trees right |
| 19700 | towards Barregarrow | 2 | 3 | hedge left, bank right |
| 19900 | towards Barregarrow | 2 | 3 | hedge left, gorse bank right |
| 20100 | Barregarrow top approach | 1 | 2 | hedge right as film; gate pillars and crowd left not in the film |
| 20300 | Barregarrow top | 1 | 2 | stone wall left as film, chapel ahead now in the right place; junction mouth right comes too early |
| 20310 | Barregarrow top | 1 | 2 | chapel ahead left as film (grey, film white with arched windows); no red fence right |
| 20352 | Barregarrow (chapel) | 2 | 2 | crowd on the right bank as film; low white wall left drawn as stone |
| 20500 | Barregarrow hill | 2 | 3 | tall hedge left, open bank right |
| 20700 | Barregarrow hill | 1 | 2 | denser trees than the film's hedge and single hawthorn |
| 20900 | Barregarrow Bottom | 1 | 3 | white parapets both sides, house left after the bridge |
| 20925 | Barregarrow Bottom | 1 | 2 | hedges; the house with chimneys left is hidden |
| 21100 | after Barregarrow | 2 | 2 | field right as film but trees where film has a low hedge |
| 21300 | towards the 13th | 2 | 3 | hedge left, hedge and trees right |
| 21500 | towards the 13th | 2 | 3 | tree tunnel with hedges |
| 21652 | 13th Milestone | 2 | 3 | grass bank right, white wall ahead left |
| 21700 | 13th Milestone exit | 2 | 3 | long white wall left |
| 21900 | Westwood approach | 2 | 3 | hedges and trees both sides |
| 22032 | Westwood | 2 | 2 | hedge left; film has garden shrubs and a house right |
| 22100 | Westwood | 2 | 3 | low hedge left, tall hedge right |
| 22300 | towards Kirk Michael | 2 | 3 | hedges both sides |
| 22500 | Kirk Michael approach | 1 | 2 | wall right as film; a block at the kerb left where film has a white house behind a hedge |
| 22700 | Kirk Michael approach | 1 | 3 | timber rail fence and field left, houses right |
| 22852 | Douglas Road Corner | 1 | 3 | Coast Road mouth, red-white wall left, stone wall with crowd right |
| 22900 | Kirk Michael (Courthouse) | 1 | 3 | red-white wall left, wall and crowd right |
| 22937 | Kirk Michael (the Mitre) | 1 | 2 | courthouse block right; left has houses where film has hedge and wall |
| 23015 | Kirk Michael | 1 | 2 | forecourt and yellow barriers right as film; the Mitre reads as a tall gable, not the long white pub |
| 23100 | Kirk Michael | 1 | 2 | yellow barriers right as film, but in front of a terrace at the kerb where the film has an open forecourt |
| 23130 | Kirk Michael | 1 | 1 | film: stone hall left, chapel and white terrace right; build: wall and trees left, wall right |
| 23290 | Kirk Michael | 1 | 2 | shop front left and gable at the kerb right as film; colours differ |
| 23300 | Kirk Michael | 2 | 2 | churchyard wall and trees left, terrace and yellow barriers right; church tower not seen |
| 23500 | Kirk Michael | 1 | 2 | houses at the kerb both sides as film but pastel green and blue, film white |
| 23700 | Kirk Michael exit | 1 | 2 | wall right with crowd as film; left is wall where film has a flowered hedge-bank |
| 23900 | Kirk Michael (petrol station) | 1 | 2 | hedge left, terrace right as film; terrace is blue render, film stone with red trim |
| 24100 | towards Rhencullen | 2 | 3 | hedge-banks both sides, open |
| 24300 | Rhencullen approach | 1 | 2 | house left as film (stone, film white bungalow), houses ahead right |
| 24500 | Rhencullen | 1 | 1 | solid brown wall left where film has an open picket fence; crowds where film has none |
| 24670 | Rhencullen | 2 | 2 | stone wall left as film; right has trees where film is open field |
| 24700 | Rhencullen | 1 | 3 | white house at the kerb left, house ahead right, wall right |
| 24900 | Rhencullen exit | 2 | 3 | tree tunnel with hedges |
| 25100 | towards Bishopscourt | 2 | 3 | rail fence and trees left, hedge right |
| 25259 | Bishopscourt | 2 | 3 | wall and trees left, hedge right |
| 25300 | Bishopscourt | 2 | 3 | wall left, opening right |
| 25500 | after Bishopscourt | 2 | 3 | hedges both sides |
| 25700 | Dub Cottage | 1 | 2 | hedges as film; yellow panels and open ground left not in the film |
| 25900 | towards Alpine | 2 | 2 | house gable left as film; right has pillars and yellow panels where film has hedge and a gravel layby |
| 26100 | towards Alpine | 2 | 3 | hedges and trees both sides |
| 26145 | Bishopscourt end | 2 | 3 | as 26100 |
| 26300 | Alpine approach | 1 | 2 | hedge left where film is open moor edge; crowd right |
| 26380 | Alpine | 1 | 1 | hut, tape and crowd where the film shows an empty verge |
| 26500 | after Alpine | 2 | 3 | low white wall and trees left, hedge right |
| 26700 | towards Ballaugh | 2 | 3 | white house left, hedge right |
| 26900 | towards Ballaugh | 2 | 3 | hedges both sides |
| 27100 | Ballaugh approach | 2 | 2 | hedges where the film is lower and more open |
| 27300 | Ballaugh approach | 2 | 2 | cream house at the road right as film; its garden wall is brown, film white |
| 27474 | Ballaugh Bridge | 1 | 2 | bridge railings ahead as film; crowd and white rail left where film has a stone wall |
| 27500 | Ballaugh Bridge | 1 | 3 | white railings on the bridge, white houses, barriers |

Film, before and after images for every place: `out/renders/accuracy_s2/film_before_after_<station>.jpg` (main tree,
not committed).
