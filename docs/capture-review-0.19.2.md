# Capture review: 0.19.2 lap against the onboard films

Chris's 0.19.2 lap on 13 Dec 2026, 20:08 to 20:43. There were 990 triple-screen captures, every 2 s
(`out/capture/drive_20261213_2007_20261213_2007/`). Each usable capture was placed on the course and set beside
three onboard films at the same true station. It was then scored for realism. The ranked table is
`docs/capture-review-0.19.2.csv`. The working sheets are in `work/capture_review/`, which is not committed and holds
the composites, the scripts and the scores.

**Shader state.** 0.19.2 ran with the scenery IBL materials **off** (legacy shaders) and HDR **off**. Three faults are
partly this state and not the content:
- flat, unlit padding and boards;
- over-saturated lime foliage;
- grey-looking white render.

Each is marked "(shader?)" below. Re-check them before spending on them once IBL is back on.

## 1. Method

### Placing captures

**Clock.** The lap logger `out/rf2_state_20261213_2007.csv` gives wall time = 1797192640.1 + `et`, steady all
session. The capture time is the chunk start plus (k-1) x 2 s, from `chunks.csv`. Lapdist was interpolated on `et`.

**Timing-line offset (new finding).** The game's lapdist 0 is the timing line, and the timing line is
`sections.lap.finish_m: -150` (150 m before station 0). So:

```
built station = (lapdist * 60790.1 / 60822.7 - 150) mod 60790.1
```

60790.1 is the centreline lap and 60822.7 is the game's lap. This was verified two ways:
- **Speed minima.** The driver's corner minima sat 124 to 160 m after the AI-line minima at seven corners: 1945,
  2620, 12250, 27495, 32235, 55440 and 58895. They match once the offset is applied.
- **Landmarks.** The Quarterbridge sign and Braddan church frames confirm it.

**The test-bed tools ignore this offset.** `windows/lap_sheets.py` (`game_stills`) and `windows/fps.py` use lapdist
as the station:
- **All 88 sheets in `out/sheets/` show a game still about 150 m before the labelled place.** This includes the
  Governor's Bridge sheet behind Chris's note 10.
- The per-place fps figures carry the same shift.

### Which captures were kept

| Flag | Captures | Use |
| --- | --- | --- |
| moving and fresh | 495 | scored |
| first frame of a stop | 5 | scored |
| centre screen repeats the previous capture (`dup_centre`) | 212 | dropped |
| stationary repeats (`dup_stopped`) | 164 | dropped |
| outside the logged lap (menus, loading) | 114 | dropped |
| **scored** | **500** | |

The stops were at:
- Greeba Bridge (about 10.6 km);
- 34.5 and 35.4 km;
- Whitegates (39.0 km);
- 42.3 km;
- the approach to Governor's (60.0 km).

**Stale-screen artefact (Windows side).** The three monitors in a 3840 x 720 capture update independently.
- Among moving captures, about 51 % of side screens repeat the previous capture.
- In fresh captures, a side screen lags by a median 23 m (90th percentile 146 m).
- Stale sides are labelled `L-stale` / `R-stale` on the sheets. The source capture of each screen is the
  `screens_from` column of the CSV.
- Scores were judged on the centre screen and on fresh side screens.
- This comes from `windows/capture_lap.ps1` and desktop duplication.

### Films

All 500 captures have a frame from each film.

| Column | Film | Camera | Placed by |
| --- | --- | --- | --- |
| A | 2023 race onboard (`work/video_2023/tt2023_raw.mp4`) | ultra-wide (about 145 deg), curved horizon, about 2 m behind and above the rider | `tools/film_survey.py` `Alignment('video_2023')`, true station |
| B | open-roads car dashcam (`out/video/slow/slow_gFDvRHlwDPA.mp4`) | road-level car, the closest to the game's camera; overcast or fog on the Mountain | `work/car/frames_placed.csv`, map station |
| C | Harrison 2025 sidecar (`work/video_harrison/harrison_raw.mp4`) | very low, banks hard | Alignment, true station |

- The game camera is a low open-wheel cockpit on triple screens. Only the centre screen is directly comparable with
  the films.
- **Alignment quality.** Frames A and C sit within one film frame of the station: the 2023 film confirms the
  landmarks at Quarterbridge, Braddan, Ballacraine, Ginger Hall, Bungalow, Hailwood's Rise, 32nd, Kate's, Creg and
  Hillberry.
- **Film B.** It drifts by up to about 50 m in places. It stops at the Governor's roundabout, so its last 9
  captures (60.0 to 60.75 km) show the roundabout and were not used.
- **Columns** in the CSV: `film_frames` gives each film's time and station.

### Scoring

- Each sub-score is 0 to 10: road, edges, buildings, vegetation, race-day dressing, light and colour.
- The overall score is a judgment, not a mean. 5 means "recognisably the place, clearly a game"; 6 means "close to
  the film at a glance".
- **Seen:** every score and fault, judged against films A to C at the same station.
- **Estimated:** the generator causes in section 6. These are inferred from `config/` and `pipeline/` and were not
  traced build by build.

## 2. Coverage

| Item | Count |
| --- | --- |
| Captures | 990 |
| Scored | 500 (one every 122 m on average, 0.2 to 60.75 km) |
| Captures sharing the same 2-s position | 0 |
| Captures with a 2023 frame and a 2025 frame | 500 |
| Captures with a car-film frame | 500 (the last 9 not usable) |
| Gaps over 400 m | 7 (the stops, plus 60.0 to 60.6 km: Governor's dip and exit, taken slowly) |

## 3. Scores by section

Section boundaries:
- town: 0 to 12.2 km, plus the start straight from 60.6 km;
- Ballacraine to Kirk Michael: 12.2 to 24.5 km;
- Ballaugh to Ramsey: 24.5 to 39.0 km;
- the Mountain: 39.0 to 55.1 km;
- descent to Governor's: 55.1 to 60.6 km.

| Section | n | Mean | 3 | 4 | 5 | 6 | road | edges | bldg | veg | race | light |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Town (Douglas to Ballacraine) | 101 | **4.94** | 2 | 11 | 79 | 9 | 5.95 | 4.93 | 5.22 | 4.08 | 4.62 | 4.80 |
| Ballacraine to Kirk Michael | 98 | **4.89** | 0 | 14 | 81 | 3 | 5.99 | 4.97 | 5.01 | 3.95 | 4.73 | 4.91 |
| Ballaugh to Ramsey | 118 | **4.77** | 1 | 25 | 92 | 0 | 5.95 | 4.86 | 4.81 | 3.89 | 4.71 | 4.74 |
| Mountain | 133 | **4.92** | 1 | 33 | 75 | 24 | 6.00 | 4.86 | 4.98 | 4.23 | 4.77 | 4.92 |
| Descent to Governor's | 50 | **3.90** | 12 | 31 | 7 | 0 | 5.98 | 3.96 | 4.76 | 3.34 | 4.34 | 5.00 |
| **Lap** | 500 | **4.78** | 16 | 114 | 334 | 36 | 5.97 | 4.81 | 4.97 | 3.98 | 4.68 | 4.86 |

Readings:
- **The road is the strongest part everywhere** (6.0). Nothing here argues for touching paint, surface or line.
- **Vegetation is the weakest everywhere** (4.0).
- **The descent from Creg-ny-Baa to Governor's is the weakest section by a full point.** It also has 12 of the 16
  worst captures. The films show open fields, low banks and gorse there. The game shows woodland, giant grass
  cards and tall hedge shells.

## 4. The 20 worst captures

Film times are 2023 / car / 2025, in seconds.

| # | Capture | Station | Place | Score | Biggest fault | Films |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | c004_021 | 1,917 | Quarterbridge approach | 3 | The white café and the Motul air fence are missing; trees stand where the film is open. | 52.5 / 149.6 / 46.7 |
| 2 | c017_001 | 32,539 | Ginger Hall | 3 | The pub front is missing (woodland instead). The film's branded navy air fence is drawn as pixel-noise bright blue. | 658.5 / 1865.1 / 538.6 |
| 3 | c029_021 | 55,487 | Creg-ny-Baa exit | 3 | A bright red untextured slab, then woodland; the film is open fields. | 1147.4 / 3009.8 / 946.4 |
| 4 | c031_003 | 59,358 | Bedstead | 3 | A hedge tunnel. The large brick building on the right (both films) is missing. | 1225.8 / 3216.0 / 1013.3 |
| 5 | c031_004 | 59,443 | The Nook approach | 3 | Same: no brick building; the hedge shell wall is about 3 m tall. | 1227.9 / 3220.1 / 1015.0 |
| 6 | c029_023 | 55,624 | Creg to Brandish | 3 | Woodland and giant grass-blade cards; the film is open moorland fields. | 1151.2 / 3018.7 / 949.9 |
| 7 | c029_024 | 55,709 | Creg to Brandish | 3 | Same; the film has a low gorse hedge. | 1153.0 / 3022.9 / 951.5 |
| 8 | c029_025 | 55,802 | Creg to Brandish | 3 | Same. | 1154.8 / 3027.4 / 953.1 |
| 9 | c029_029 | 56,218 | Gob-ny-Geay | 3 | Grass cards fill the verge; dense trees; the film has low hedge banks. | 1161.5 / 3047.5 / 959.2 |
| 10 | c031_009 | 59,764 | Nook to Governor's | 3 | A hedge tunnel; the film has an open verge, a fence, trunks and dappled light. | 1236.4 / 3237.2 / 1022.6 |
| 11 | c029_009 | 54,569 | Kate's Cottage | 3 | **Kate's Cottage is grey render; the film shows it brilliant white.** | 1127.0 / 2964.7 / 930.6 |
| 12 | c029_027 | 56,004 | Creg to Brandish | 3 | A woodland canopy over the road; the film is open. | 1158.2 / 3037.2 / 956.2 |
| 13 | c030_014 | 57,902 | Hillberry exit | 3 | The right screen is filled with flat bright-green "picket" silhouettes. | 1188.9 / 3131.5 / 982.3 |
| 14 | c030_029 | 58,950 | Signpost exit | 3 | Hedge shells on both sides; the film shows houses and a low hedge. | 1213.6 / 3190.2 / 1003.5 |
| 15 | c031_008 | 59,702 | The Nook | 3 | Hedge shell walls; the film has a fence, a verge and tree trunks. | 1234.7 / 3234.0 / 1020.4 |
| 16 | c005_025 | 4,567 | Ballahutchin | 3 | A flat pale-green slab box stands in the field. | 119.3 / 303.1 / 99.9 |
| 17 | c009_021 | 12,248 | Ballacraine | 4 | The hotel is grey where the film shows white, and the large crowd is missing. Known since v16r. | 248.6 / 755.1 / 208.5 |
| 18 | c004_022 | 1,946 | Quarterbridge | 4 | The junction and the pub front are hidden behind trees. | 55.0 / 155.3 / 48.4 |
| 19 | c004_023 | 1,977 | Quarterbridge | 4 | Solid red padding runs along the pub wall; the film is open, with the crowd behind a barrier. | 57.5 / 160.5 / 51.2 |
| 20 | c030_003 | 56,864 | Brandish | 4 | A tall green hedge shell wall; the film has a low grass bank. | 1170.5 / 3078.8 / 967.3 |

The composites, one row per capture with game | 2023 | car | 2025, are in `work/capture_review/worst/` (01 to 20,
plus `contact_1.jpg` and `contact_2.jpg`). They are not committed.

## 5. The 10 best captures

All scored 6.

| Capture | Station | Place | Why |
| --- | --- | --- | --- |
| c006_007 | 5,992 | Ballagarey / Glen Vine | The blocks, boards and walls match the film. |
| c005_021 | 4,220 | Union Mills | Reads right; the hoarding is only pale. |
| c006_012 | 6,254 | Glen Vine | The bungalows read right. |
| c006_009 | 6,137 | Glen Vine | The houses are fair. |
| c005_019 | 4,085 | Union Mills | The red-white blocks and boards are as in the film. |
| c026_029 / 027 / 025 | 47,790 to 48,109 | Verandah | The stone wall on the right matches the film. |
| c026_023 | 47,613 | Black Hut | The hut and the wall read right. |
| c023_022 / 023 | 40,524 to 40,608 | Tower Bends | The stone wall and the moor hill ahead are as in the film. |

Others also at 6:
- Ballig Bridge cottage (12,852);
- the Glen Helen structure (14,575);
- Hailwood's Rise footbridge (49,709);
- the 32nd Milestone building (50,785).

**What the best have in common:**
- stone walls (survey-driven);
- open moor;
- villages with the right house type;
- race kit where the film has a lot of it;
- few or no hedge shells in view.

## 6. Fault patterns

Shares are of the 500 scored captures. Captures can carry several tags. The deficit is the sum of (6 - score) over
the tagged captures: it weights how many, how bad and how visible.

| Family (tags) | Captures | Share | Mean | Captures at 4 or less | Deficit | Kind |
| --- | --- | --- | --- | --- | --- | --- |
| A. Hedge shells and moor shrubs: too tall, lumpy, lime; dark domes and cones on the moor; no flowering gorse | 245 | 49 % | 4.73 | 62 | **310** | systematic |
| D. Trees: lollipop crowns, flat-slab trunks, woodland where the film is open, no dappled shadow | 109 | 22 % | 4.76 | 20 | **135** | systematic, plus local (Creg to Brandish) |
| B. Building colour and missing landmarks: grey pebble-dash for white or cream render; Quarterbridge, Ballacraine, Ginger Hall, Kate's, the Bedstead brick building | 52 | 10 % | 4.42 | 25 | **82** | systematic (colour), plus local (landmarks) |
| C. Air fence and pads: bright pixel-noise blue, flat red; the film has dark navy printed sheeting | 49 | 10 % | 4.41 | 27 | **78** | systematic (shader?) |
| I. Crowd as flat cards | 58 | 12 % | 4.76 | 15 | 72 | in progress (0.20.0) |
| E. Far fields: flat pale-green slabs and boxes, picket silhouettes, uniform saturated fields, the sea down Bray Hill | 46 | 9 % | 4.63 | 15 | 63 | local but repeated |
| F. Giant grass-blade tuft cards | 42 | 8 % | 4.71 | 7 | 54 | systematic, worst at Creg to Brandish and 13 to 17 km |
| G. Moor ground: smooth khaki hill faces, texture seams, flat pale-blue water bands in the valley at 50 to 53 km | 41 | 8 % | 4.85 | 12 | 47 | systematic on the Mountain |
| J. Untextured blocks, vehicles, giant boards | 31 | 6 % | 4.74 | 9 | 39 | in progress (ageing, camp_kit, Governor's) |
| H. Walls: black untextured band at 33rd; white pixel wall at Guthrie's; 2 m walls on Bray Hill | 21 | 4 % | 4.67 | 7 | 28 | local |
| K. Overall saturation (town, Glen Helen) | 17 | 3 % | 4.65 | 6 | 23 | shader? |
| L. Pale road at 34.0 to 34.5 km | 6 | 1 % | 4.83 | 1 | 7 | local |

### What these mean

**Hedges dominate.** HEDGEBLOB alone is on 213 captures (43 %), spread evenly over every section. In the films the
edge is usually one of:
- a **low** sod bank or grass bank, often topped with gorse;
- a clipped hedge;
- an open verge with a wire fence.

The game draws a 2 to 3 m lime, lumpy shell. This also closes the view the films have over fields (Brandish,
Signpost, Nook, Glencrutchery Road).

**On the Mountain, the "shrubs" are the moor plants.** The lime cones with orange speckles at the Bungalow,
Hailwood's, the 33rd and Creg are probably gorse bushes from `moorart`. They are drawn as dark or lime domes 1.5 to
2.5 m tall, close to the road. The film's moor there is low heather and grass, with gorse in low yellow patches.

**Seen before, still open:**
- review-v0.18.0: "moor too yellow", "green slabs", "Creg-ny-Baa";
- the v16q notes: "Quarterbridge/Braddan wrong", "low-poly bushes", "vivid colours";
- handoff: "Ballacraine grey (film: white)".

**New in this review:**
- the woodland on the Creg-to-Brandish run;
- the Bedstead/Nook brick building;
- Kate's Cottage grey;
- the flat water bands at 50 to 53 km;
- the black wall band at the 33rd;
- the Hillberry picket silhouettes;
- the 150 m offset in the test-bed sheets.

**Already in progress for 0.20.0 (not planned again here):**
- crowd look, floating crowd, flags;
- ageing of barriers, pads and hoardings;
- campers, tents, portaloos;
- Governor's Bridge (captures 59,813 to 60,290 were scored, but the faults there are left to that work);
- signs and board supports;
- Mountain pop-in;
- texture budget on walls, hedges and barriers.

Family C overlaps the barrier ageing work. Its remaining part is the **base colour and tile noise**, not the wear.

## 7. Improvement plan: work packages, ranked by realism gain per effort

Cost is measured against 60 fps on an RTX 3080 and the 3 GB texture budget. Load time is not critical. Everything
is tuned in `config/` and `data/` or fixed in the generator; nothing generated is to be edited by hand.

### WP1. Edge height and form from the films: hedge shells to Manx banks

- **Gain:** about +0.4 on the lap mean (the largest of any package).
- **Evidence:**
  - captures 14 and 20 to 22 in the worst list, plus 213 HEDGEBLOB captures;
  - c030_003 against 2023 at 1170.5 s (low grass bank);
  - c031_008 against 2023 at 1234.7 s (fence and verge);
  - c032_022 against 2023 at 1254.0 s;
  - c027_003 against 2023 at 1008.0 s (open bank at Bungalow Bridge).
- **Cause:**
  - `config/course.yaml` `survey_heights.classes` gives a "high" hedge 2.3 m and a hedge bank 2.4 m;
  - many survey rows are classed `hedge` where the films show a sod or grass bank with gorse, or an open verge with
    a fence;
  - `hedge_form` (crown 0.4) and the fringe give the lumpy lime crown;
  - the colour comes from the hedge leaf atlas (`pipeline/leafart.py`). It is lime under the legacy shader
    (shader?).
- **Fix:**
  1. Re-audit the survey class for the rows in the lowest-scoring runs: 55.1 to 60.6 km, 28 to 31 km, 0.5 to
     2.5 km. Use `tools/film_survey.py` at 10 m spacing against the 2023 and car films.
  2. Add a `sod_bank_gorse` edge: a turf bank 0.8 to 1.2 m with sparse gorse clumps on top.
  3. Cap "high" hedges at 1.8 m unless a row's note states the height.
  4. Darken and desaturate the hedge leaf colour about 15 % toward the film's olive (measured per section from the
     `index.csv` colour stats).
- **Cost:** neutral to cheaper (lower shells mean fewer fringe cards). No new textures beyond a gorse-top atlas cell.
- **Effort:** M (the survey re-class is most of it). **Risk:** low.

### WP2. Woodland and tuft cards on the open runs (Creg to Brandish, Hillberry, 13 to 17 km)

- **Gain:** fixes 9 of the 20 worst.
- **Evidence:**
  - worst 3, 6 to 9 and 12: 55,487 to 56,218 m against 2023 at 1147 to 1161 s (open fields, low gorse hedge);
  - worst 13: Hillberry picket silhouettes, c030_014 against 2023 at 1188.9 s;
  - TUFT on 42 captures, 23 of them at Ballacraine to Kirk Michael.
- **Cause:**
  - trees placed from mapped woodland or canopy data where the films show none: the canopy data is probably old, or
    the hedgerow trees are densified;
  - `horizon.far_hedges` shells or tree-line cards seen side-on (the picket silhouettes);
  - `near_detail.tufts` and the verge straw-grass cards drawn at a scale far over 0.15 to 0.35 m (or another
    card kind).
- **Fix:**
  1. Add a "no trees" mask per station range from the film survey: open runs at 55.1 to 57.4 km and 57.8 to
     58.2 km on the right.
  2. Find which card kind draws the 1 m grass blades and cap it at 0.4 m.
  3. Drop the far-hedge cards that face the road at a grazing angle within 60 m.
- **Cost:** fps gain (fewer trees and cards in the slowest section). **Effort:** S to M. **Risk:** low.

### WP3. White render where the film is white (buildings and landmarks)

- **Gain:** large on the town and village captures.
- **Evidence:**
  - Kate's Cottage, c029_009 against 2023 at 1127 s;
  - Ballacraine, c009_021 against 2023 at 248.6 s;
  - Cronk-ny-Mona, c030_019/020 against 2023 at 1195.6 to 1197.1 s;
  - Glencrutchery Road, c032_025;
  - BLDGCOL on 44 captures, 25 of them in Ballaugh to Ramsey (Kirk Michael, Ballaugh, Sulby, Ramsey).
- **Cause:**
  - `config/scenery_style.yaml` already weights `render_white` heavily, and `bld_render` was raised to 236;
  - so the grey comes after the colour choice. Candidates:
    - (a) per-house vertex-colour tint times `contact_ao.objects.Buildings 0.75`;
    - (b) the legacy shader without IBL ambient on the shaded faces (shader?);
    - (c) the film survey or `film_buildings` picking pebble-dash for houses the films show white.
- **Fix:**
  1. Place a white test house at Kate's and read its pixel value in a game still against the film. Then correct
     whichever stage takes it from about 228 to about 150.
  2. Name Kate's Cottage and the Ballacraine Hotel as landmarks with a fixed white colour.
- **Cost:** none. **Effort:** S (the probe) to M. **Risk:** low.

### WP4. Missing and wrong landmarks

- **Evidence:**
  - Quarterbridge (worst 1, 18 and 19; 2023 at 52.5 to 57.5 s): the white café, the Motul air fence, the open
    junction;
  - Ginger Hall pub front (worst 2; 2023 at 658.5 s);
  - the Bedstead and Nook brick building (worst 4 and 5; 2023 at 1225.8 s; the car film at 3216 s shows it as
    well);
  - the Hillberry stand and the Signpost houses are fair.
- **Cause:** not in `config/landmarks.yaml`, or hidden by trees and hedges (Quarterbridge).
- **Fix:**
  1. Add the four landmarks from the films and photos (branding allowed).
  2. Clear trees inside the Quarterbridge junction triangle.
- **Cost:** a few thousand triangles. **Effort:** M. **Risk:** low.

### WP5. Moor plants, colour and water (the Mountain)

- **Evidence:**
  - MOORDOME, GORSE, MOORCOL and WATER on 68 Mountain captures;
  - c028_024/025/027 at the 33rd against 2023 (low heather);
  - c026_015 (dark domes);
  - water bands, c028_001/003 against 2023 at 1060.0 to 1063.5 s.
- **Cause:**
  - `pipeline/moorart.py` "MoorTall" plants: shape (cone or dome), height and placement within 3 m of the road;
  - the `farland` and `horizon` colour map draws the valley floor and reservoir area as flat pale blue;
  - the hill faces use one stretched texture, with seams at the tile edges.
- **Fix:**
  1. Halve the MoorTall height near the road and add a 4 m road clearance.
  2. Lower the gorse to flat patches.
  3. Change the colour toward the film's olive (moor too yellow: review-v0.18.0).
  4. Drop the water tint where the map has no open water.
  5. Blend the hill seams.
- **Cost:** fps gain (fewer tall cards). **Effort:** M. **Risk:** low.

### WP6. Air fence and pad base look

- **Evidence:**
  - PADTEX on 42 captures: Bungalow c027_013 to 015, Windy c028_017, Ginger Hall, Glen Helen, Governor's;
  - the film shows dark navy printed sheeting with white lettering.
- **Cause:** `config/materials.yaml` `air_fence_blue` is colour [34, 74, 160] with the `vinyl` detail. Under the
  legacy shader it renders as bright noisy blue (shader?).
- **Fix:**
  1. After the 0.20.0 ageing lands, re-check.
  2. If it is still bright, set navy around [22, 32, 72] and soften the detail.
  3. Add printed bands where the film shows branding.
- **Cost:** none. **Effort:** S. **Risk:** low. Do not duplicate the ageing work.

### WP7. Far slabs and flat fields

- **Evidence:**
  - the Ballahutchin slab, worst 16 (c005_025 against 2023 at 119.3 s);
  - Sulby at 30.3 to 30.7 km;
  - 13,772 and 42,733 m;
  - FARFLAT and FIELDS on 32 captures;
  - the sea down Bray Hill (c004_007/008).
- **Cause:** `horizon.py` far-hedge or wood boxes seen close or side-on; `farland` colours saturated.
- **Fix:**
  1. Find and remove boxes within 150 m of the road.
  2. Lower the field saturation.
  3. Check the Bray Hill sight line to the sea.
- **Cost:** none. **Effort:** S. **Risk:** low.

### WP8. Tree look and road shadow

- **Evidence:**
  - TREECARD and SHADOW on 100 captures;
  - the 2023 film's dappled shade at Ballacrye (28,860; 2023 at 591.8 s), Sulby Glen and Glencrutchery Road.
- **Cause:**
  - the crown cards have white speckle and the trunks are flat slabs;
  - `tree_shadow_m: 60` shadow hulls are either not showing at the game's shadow setting, or too sparse.
- **Fix:**
  1. Check the shadow setting first.
  2. Then refine the crown atlas alpha (no speckle) and use round trunks near the road.
- **Cost:** shadows cost fps, so measure them. **Effort:** M. **Risk:** medium (fps).

### WP9. Tooling (Windows side)

- **Evidence:** section 1.
- **Fix:**
  1. Apply the `finish_m` offset in `windows/lap_sheets.py` `game_stills` and in `windows/fps.py`.
  2. Make the 88 sheets again.
  3. In `windows/capture_lap.ps1`, capture all three screens in one grab, or wait for a fresh frame on each.
- **Effort:** S. **Risk:** none. Do this first: every later sheet depends on it.

### WP10. Local walls and road

- **Evidence:**
  - the 33rd black wall band (c028_019 to 027);
  - the white pixel wall at Guthrie's (42.9 to 43.6 km);
  - the pale road at 34.0 to 34.5 km.
- **Fix:** trace the material per object; check the pale road against the fresh-tarmac joints. **Effort:** S.

### Work packages for agents

**Order:** WP9, then WP1 + WP2, then WP3, then WP4, then WP5, then WP7, then WP6 (after 0.20.0), then WP8, then
WP10.

| Agent | Work | Owns |
| --- | --- | --- |
| 1. Tooling | WP9 | `windows/` |
| 2. Edges and open runs | WP1 + WP2 | film survey re-class, `course.yaml` `scenery`, `horizon`, the tuft kinds |
| 3. Buildings | WP3 + WP4 | `scenery_style`, `materials`, `landmarks` |
| 4. Mountain and far land | WP5 + WP7 | `moorart`, `farland`, `horizon` colour |
| 5. Materials after 0.20.0 | WP6 + WP8 + WP10 | air fence, trees, shadows, local walls |
