# Independent review of build v15

Written 10 Dec 2026 by a review session (read-only; this file is its only output). Nothing was built,
run in the game, committed or pushed. It builds on `docs/reviews/review-v14.md` and does not repeat it:
where v14's text still holds it is only referred to.

Read for this review: `CLAUDE.md`, `docs/knowledge.md`, `docs/handoff.md`, `docs/windows-findings.md`
("Run 14", "v15"), `pipeline/aiw.py`, `pipeline/rf2_files.py`, `windows/race_test.py`,
`windows/rf2_state.py`, `tools/aiw_bisect.py`, `config/track.yaml`, `config/materials.yaml`, the v15
`.aiw` and `.scn` in `build/lap/rf2/SnaefellMountain/SnaefellMountain_Lap/` (byte-identical to the
copies installed in ModDev: compared), the stock `LochDrummond_Long.AIW` and `.scn`, the 53 stock
material files in `ModDev/Locations/LochDrummond/Assets/Materials` (structure only; nothing copied),
and public web sources (section 5).

Words used: **seen** = read in a file or on a page; **computed** = worked out here from files;
**estimate** = my judgement; **snippet** = seen only in a search result, page not read.

## 1. Summary

1. **The v15 `.aiw` now has the stock branch layout** (computed, section 2.1): 32 grid branches of two
   waypoints, each lead-in hung from a racing-line waypoint's third pointer and pointing back to it;
   pit boxes numbered straight after the grid (34 to 44, stock 106 to 125 after 104 grid branches);
   boxes tied to the lane both ways; header in stock order; all 12,290 pointers in range and the lap
   chain closed. No mistake found that would by itself stop a start.
2. **Whether that cures the lap distance is still unproven.** Missing grid branches were the lead
   suspect, not a demonstrated cause: no bisect run on Loch Drummond is recorded (`out/aiw_bisect/` holds
   the five variants; the findings record no result). v15 is the first test. Section 2.2 gives the
   order to try things if it fails.
3. **Five differences from stock remain in the `.aiw`** (computed): (a) stock `lap_length` and
   `wp_score` are the summed 3D distance between waypoints (3,274.2637 against 3,274.263672 written);
   ours writes plan stations, and our waypoints sum to 60,834.8 m against `lap_length` 60,795.9
   (38.9 m apart); (b) stock ties the first 8 and last 18 pit-lane waypoints to the racing line and
   has one `wp_wpse` event in the lane, ours none; (c) grid-branch waypoints carry a 1.8 m width
   where stock writes the true distance to each road edge; (d) `[ALTGRID]` is empty in stock and full
   in ours, `[TELEPORT]` is a separate place in stock and the grid again in ours; (e) five paths with
   their own times in stock, four identical in ours.
4. **`race_test.py`'s STARTED verdict can still be wrong** (computed from the code): it counts an AI
   car as moved when it is 50 m from where it stood at green. A car retired after 30 s is put in its
   garage, which is 50 m or more from the grid for about half the teams. That is exactly the Run 14 failure, and
   it would print STARTED. Fix in section 2.5. LOCALISED is sound but is judged once, on the first
   sample.
5. **The shared-memory offsets are right** (seen: the plugin's `rF2State.h`, pack 4, and its C# and
   Python ports): `mPos` at 264, `mLapDist` 104, `mPathLateral` 112, `mTrackEdge` 120, `mIsPlayer`
   196, `mControl` 197, `mInPits` 198, `mPlace` 199; record 584 bytes; first record at 560. Every
   offset in `rf2_state.py` was checked.
6. **The scene header still lacks three things every stock scene has** (seen): no
   `IRRADIANCE_PROBE=IRRAD_GLOBAL` (Studio 397's guide calls it "required for all tracks": it is the
   ambient light source), no `ReflectionMapper=REFLECTEDENV` (the wet-road mirror), and
   `ReflectPlane=(0, 1, 0, 0)` where stock and the official template write `(0, -1, 0, 1.0)`. The
   missing probe is a new suspect for the yellow-green cast, cheaper to test than anything else.
7. **Shadows are written as stock, flag for flag, but without `ShadowGroups`** (seen). All 5,865
   casters therefore cast at every shadow setting; stock puts 312 of its 387 casters in groups that
   drop out at Low or Medium. Load (computed): 301 casters and 139,000 triangles within 500 m at the
   worst point (Ramsey, 38.75 km), median 111. That is the same order as a stock track, so the risk is
   moderate, not severe (estimate). Tree shadows exist only at Full detail and only from leaf
   clusters; trunks and the 825 mid-distance tree objects cast nothing.
8. **Heights sit on the wrong reference for a check against published figures** (seen in
   `fuse_drives.py`): the profile is shifted to the median of the Copernicus surface model, which
   includes trees and roofs and is on EGM2008. EGM2008 reads about 0.5 m lower than the island's
   Douglas02 datum (seen: a live sample by the research pass). A free, login-free route to ICESat-2
   exists (OpenAltimetry). Tool design in section 4.2.
9. **PBR is a file-writing job, not a Blender job** (seen): a material file is plain JSON with ten
   keys; the game matches it to the GMT material by name and it overrides the GMT. Road vertex
   colours are not available under `L2IBLROAD` (Real Road uses them), so our road colour drift must
   move into the overlay map. The terrain shader can blend four ground types by vertex colour, which
   would merge five of our ground materials into one and cut objects. Section 4.3.
10. **2025 as raced** (seen, section 4.1 and 5.1): fresh surface on Creg Willey's Hill (March 2025);
    41 digital red-flag panels; the 2024 uniform sign design plus a new "MD's" board near the 27th;
    no fence on the Mountain Mile; no scoreboard or Grandstand footbridge; a bigger Fan Park. The
    33rd-to-Kate's resurfacing happened in September 2025, after the TT, so the old surface is right
    there.

## 2. The v15 changes, checked

### 2.1 `.aiw` against the stock file (computed with a parser over both files)

| Item | Stock `LochDrummond_Long.AIW` | v15 `SnaefellMountain_Lap.aiw` | Verdict |
| --- | --- | --- | --- |
| Waypoints | 1,059: lap 655, lane 160, 244 in 122 two-waypoint branches | 12,290: lap 12,159, lane 45, 86 in 43 branches | same shape |
| `number_waypoints` | 1059 | 12290 = 12,159 + 45 + 64 + 22 | right |
| Branch IDs | 0, 1, 2 to 105 grid, 106 to 125 boxes | 0, 1, 2 to 33 grid, 34 to 44 boxes | right: boxes follow `2 + startinggrid` in both |
| Grid spot waypoint | `WP_PTRS=(lead, self, -1, id)`, `wp_bitfields=1`, `wp_pitlane=1`, score = its lap distance | the same | right |
| Lead-in | 4.91 m behind the spot; previous = a racing-line waypoint 10.6 to 12.6 m back; next = spot | 4.90 m; 10.3 to 10.8 m; the same | right |
| Racing-line third pointer | 102 point at lead-ins, 1 at the lane; every target points back | 32 and 1; every target points back | right |
| One lead-in per racing-line waypoint | yes | yes (`while ri in third` in `aiw.py`); pit entry kept clear | right |
| `[GRID]` spot = branch spot | within 0.08 m | within 0.001 m | right |
| Pit box branch | box `(approach, self, lane ahead)`; approach `(lane behind, box, lane ahead)`; lane waypoint's third pointer names the approach | the same pattern | right; geometry differs, below |
| Lane to racing line | first lane waypoint's previous = a lap waypoint; last one's next = a lap waypoint; **26 lane waypoints also carry a third pointer to the lap** (the first 8 and the last 18, where the lane runs 1 to 8 m from the road) | first and last linked; **no third pointers to the lap** | difference (b) |
| `wp_wpse` | one lane waypoint has `(1, <n>)` | all `(0,0)` | difference (b) |
| Header order | `teleportwp`, `pitlanepaths`, `number_waypoints`, `lap_length` | the same | right |
| Waypoint 0 score | `(2, 3274.210)`, 0.054 short of the lap | `(2, 60795.850)`, 0.05 short | right |
| Score steps | 5.000 m; equal to the 3D distance between waypoints; the last step 4.264 m | 5.000 m by plan station; 3D distance 4.93 to 5.05 m | difference (a) |
| `lap_length` | equals the summed waypoint distances to 0.0001 m | 38.9 m (0.064 %) less than the summed distances | difference (a) |
| Grid-branch `wp_width` | true distances to the road edges (3.3 and 11.0 m on a 14 m road) | 1.8 on all six | difference (c) |
| `[ALTGRID]` | present, empty | 32 spots (a copy of the grid) | difference (d) |
| `[TELEPORT]` | 104 spots about 250 m back, near `teleportwp` | a copy of the grid | difference (d) |
| Paths | 5, each with its own `pathtime` and offsets | 4, one `pathtime`, BLOCK = FASTEST | difference (e), as v14 |
| Heading, `wp_perp`, `wp_normal` | `wp_perp` = (fz, -fx); yaw = atan2(fx, fz) + pi | the same convention | right |
| Keys per waypoint | 17 kinds | the same 17 | right |
| Line ends, encoding | CRLF, ASCII | the same | right |

Notes on the differences.

- **(a) Scores by plan station.** The game reads `lap_length` from our header (result files give
  60795.9), so this is not the Run 14 fault. But stock scores are exact 3D path distance, and ours are
  not; a car's distance at the end of the lap is then 39 m out against the geometry. Cheap to align:
  place lap waypoints at equal 3D spacing, write the running 3D distance as the score, and write the
  sum as `lap_length` (the `.gdb` and the sector lengths follow). Add it as an option with a variant
  (`score_3d`), default on once seen to load.
- **(b) Lane-to-lap pointers.** This is v14's cause D, only half done: boxes are tied to the lane, the
  lane is not tied to the lap. The v11 setting `pit_branch_ptr=near` put the pointer on *every* lane
  waypoint and hung; stock puts it only on the merge zones at each end. Add option
  `lane_lap_links: "ends"` (first and last N lane waypoints within 8 m of the road) with a variant.
- **(c) Widths.** For a waypoint 1.8 m right of centre on a 7.3 m road, stock would write about
  (5.45, 1.85, ...). The game derives `mTrackEdge` and `mPathLateral` from widths; on the grid it may
  use the branch waypoint. Write the true distances.
- **(d)** The code comment in `aiw.py` ("an empty block crashes the game") is contradicted by the
  stock file, whose `[ALTGRID]` is empty. Leave ours as it is unless a start fails; note it.
- **Pit box geometry** (estimate): our approach waypoint sits beside the lane at the box's own station,
  1.7 m from the lane centre, so a car turns square into its box; stock enters from a lane waypoint
  14 m behind and leaves to one 7 m ahead. Not a start problem; it will matter when AI pit.
- **One score oddity** (computed): the lane waypoint that falls exactly at station 0 gets
  `(2, 60795.850)` through `score()`'s on-the-line rule; its neighbours read 60,790.9 and 5.0. Harmless
  by the look of it; make `score()` apply the rule to lap waypoint 0 only.
- `pitspots=11` with three garages is 33 places for 32 cars (unchanged from v14).

### 2.2 Could the game still fail to place cars or start the race?

Nothing in the file is wrong in a way I can show. What is still open (estimates):

1. The grid-branch theory may simply be false. The Run 14 fault also showed while driving 2 km, far
   from any grid spot, and it is not obvious why missing side branches would zero the distance on
   lap waypoints. If v15 reads NOT LOCALISED, do this, cheapest first:
   - a. `tools/aiw_bisect.py` variants a to e on Loch Drummond (20 s a run). If variant a (grid
     branches removed) still reads LOCALISED there, the theory is dead and no more time should go
     into branch layout.
   - b. `spacing_10m` on ours (6,080 lap waypoints): the size theory (v14 cause B).
   - c. The 3D-score option of 2.1 (a).
   - d. A short closed test loop near the origin cut from our own data (v14 cause F: extent +-9 km).
2. If it reads LOCALISED but the cars still do not go: `[ALTGRID]` and `[TELEPORT]` as stock (d),
   then five paths with real `pathtime`s (e), then the lane-to-lap links (b).
3. Watch the trace for the pit warnings again: the box links are new and the approach geometry is
   unlike stock.

### 2.3 Gates, lighting and the scene header (seen)

- **Gates: right.** `xpitin` and `xpitout` now write `Response=VEHICLE,PITSTOP`, the other three
  `TIMING`, without `Change`/`VisGroups`, as stock.
- **Lighting: right as far as it goes.** With `scene_lighting: game` the header has no `AmbientColor`,
  `FogMode` or `Light=Direct00`; the stock scene and Studio 397's template have none either
  (https://docs.studio-397.com/pages/viewpage.action?pageId=37945743).
- **Still unlike stock:**

  | Line | Stock scene | Ours | Why it matters |
  | --- | --- | --- | --- |
  | `IRRADIANCE_PROBE=IRRAD_GLOBAL { INFLUENCE_RANGE = (0.0) PROBE_POSITION = (x,y,z) }` | present (plus one hull probe for the pit lane) | **absent** | The guide says a global probe is required for all tracks; it supplies the ambient light for PBR lighting (https://docs.studio-397.com/display/DG/Ambient+Probes). Without it the ambient is whatever the game falls back to. A strong suspect for the flat, tinted look |
  | `ReflectPlane` | `(0.000, -1.000, 0.000, 1.0)` | `(0.000, 1.000, 0.000, 0.000)` | Opposite normal. Effect unknown (estimate: the wet-road mirror); write it as stock |
  | `ReflectionMapper=REFLECTEDENV` (`Type=Planar`, an include list) | present | absent | Needed for wet-road reflections once the road is PBR; "quite expensive", so keep its include list short (https://docs.studio-397.com/display/DG/Reflection+Mappers) |
  | `STATIC01` | one, in open country | one, 5 m above the start line | Fine for now; it is the reflection source for PBR objects. Bright boards near it will tint every reflection: move it to an open stretch |
  | Mappers and probes | at the end of the file | mappers in the header | Order is probably free (estimate) |

  Where to put the global probe on a 60 km course: about 2 m above the road centre in the open (the
  guide's words), for example mid Sulby Straight or the Mountain Mile, not under the Grandstand. One
  probe lights everything alike, so Glen Helen will be too bright; hull probes (`IRRAD_n` with a
  volume mesh named `*_IPB`) for the wooded glens and the towns are a later refinement.

### 2.4 Shadows (seen and computed)

- **Flags are as stock.** `ShadowCaster=(Static, Solid)` and `(Static, Texture)` on the `MeshFile`
  line, the same spelling and place as the 385 stock uses. `MaxShadowRange=(500.00)` equals stock and
  the template.
- **`ShadowGroups` are missing.** Stock: 141 casters in group 12 (High and Max only), 138 in 14
  (Medium up), 33 in 8 (Max only), 17 in 15; casters with no group cast at every level. Published
  values: 1 Low, 2 Medium, 4 High, 8 Max, added together
  (https://docs.studio-397.com/pages/viewpage.action?pageId=37945514). Ours has none, so the player's
  shadow setting cannot shed load. Suggested map for `performance.shadows` (make each entry
  `{cast: solid, groups: 14}`):

  | Kinds | Groups | Reason (the guide's own classes) |
  | --- | --- | --- |
  | Walls, Bridges, tree shadow hulls (below) | 15 | trackside, shade the road |
  | Buildings, BldBack, Roofs, Hedges | 14 | large, further back |
  | RaceDay, Poles, Furniture, Parked, Spectators, Rail, TreesNear | 12 | props 5 to 30 m from the road |
  | Shrubs | 8 | small and cut-out |

- **Load** (computed from `objects.csv`, casters whose edge is within range all round the car, since
  the sun may be behind it):

  | Station | Casters within 500 m | Triangles | of which cut-out |
  | --- | --- | --- | --- |
  | 38,750 m Ramsey (worst) | 301 | 139,000 | 21 objects, 21,400 |
  | 59,500 m Governor's | 238 | 123,600 | 24 objects, 42,900 |
  | 250 m Glencrutchery Road | 239 | 92,500 | 10 objects, 14,600 |
  | 2,000 m Quarterbridge (worst view of `draw_budget.csv`) | 150 | 82,700 | 15 objects, 42,000 |
  | 15,250 m Glen Helen | 78 | 91,000 | 17 objects, 79,600 |
  | 27,500 m Ballaugh | 150 | 47,400 | 17 objects, 18,200 |
  | 55,500 m Creg-ny-Baa | 81 | 33,300 | 11 objects, 5,400 |
  | Median of the lap | 111 | 52,600 | |

  For scale: the stock track has 387 casters in all on 3.3 km, most of them in range at once, so our
  count per view is no worse than stock (estimate from the counts). The cost is draw calls, not
  triangles: each caster is drawn again for every shadow cascade. With three or four cascades
  (estimate; the number is not published) the worst view goes from 1,310 objects to roughly 2,200 to
  2,500 submissions. v12 ran at 234 fps without shadows on the test PC, so v15 should stay well
  above 100 there (estimate); the rigs are unknown. Cut-out casters are the dear ones ("slower", the
  guide) and Glen Helen has 80,000 triangles of them in 17 objects.
- **Tree shadows are thin** (seen in the `.scn`): `TreesNear` (leaf clusters, to 350 m) cast, but carry
  `VisGroups=(33)`, Full detail only; `Trees` (trunks and crown cards, always drawn) cast nothing. At
  High detail or below no tree shades the road, and at Full the shadows have no trunks. Stock solves
  the same problem with `ShadowObject=(Static, Solid)`: an unseen simple mesh that only casts. For
  v16: one hull object per 100 m tree chunk within about 60 m of the road (a low blob per crown plus a
  prism per trunk, under 1,000 triangles a chunk), `Render` as stock's `Terrain_Shadow01` (a
  `ShadowObject` line, no material cost), groups 15, and take `TreesNear` off the caster list. Solid
  casters are cheaper than cut-out ones and work at every detail level.
- Terrain casts nothing, so banks and cuttings do not shade the road. Acceptable; the stock track
  uses one hand-made `Terrain_Shadow` object for the same reason.
- To measure (the build has not been driven): fps median and 1 % low at 2,000, 15,250, 27,500, 38,750
  and 55,500 m with the game's Shadows at Medium and at Max, shadow blur as the rigs will run it.

### 2.5 `race_test.py` and `rf2_state.py`

Offsets, checked against the plugin header (seen:
https://raw.githubusercontent.com/TheIronWolfModding/rF2SharedMemoryMapPlugin/master/Include/rF2State.h ,
`#pragma pack(push, 4)`; confirmed by the plugin's `rF2Data.cs` and by
https://raw.githubusercontent.com/TonyWhitley/pyRfactor2SharedMemory/master/rF2data.py):

| Field | Header offset | `rf2_state.py` | |
| --- | --- | --- | --- |
| Mapped file: version begin, end, bytes hint, then `rF2ScoringInfo` | 0, 4, 8, 12 | info at 12 | right |
| `mTrackName`, `mSession`, `mCurrentET` | info 0, 64, 68 | 12, 76, 80 | right |
| `mLapDist` (track length), `mNumVehicles` | info 88, 104 | 100, 116 | right |
| `mGamePhase`, `mYellowFlagState` | info 108, 109 | 120, 121 | right |
| `mStartLight`, `mNumRedLights`, `mInRealtime`, `mPlayerName` | info 113, 114, 115, 116 | 125, 126, 127, 128 | right |
| `sizeof(rF2ScoringInfo)`, first vehicle | 548, 12 + 548 = 560 | `VEH0 = 560` | right |
| `sizeof(rF2VehicleScoring)`, vehicles | 584, 128 | stride 584, `FULL = 560 + 128 * 584` | right |
| `mTotalLaps`, `mSector` | 100, 102 | `<hb` at 100 | right |
| `mLapDist`, `mPathLateral`, `mTrackEdge` | 104, 112, 120 | `<ddd` at 104 | right |
| `mIsPlayer`, `mControl`, `mInPits`, `mPlace` | 196, 197, 198, 199 | `<?b?B` at 196 | right |
| **`mPos`** (three doubles) | **264** (after `mLapStartET` at 256; `mTimeBehindLeader` sits at 244 because of pack 4) | `<ddd` at 264 | **right** |

Useful fields not yet read: `mFinishStatus` at 103 (0 none, 1 finished, 2 DNF, 3 DQ), `mLocalVel` at
288, `mPitState` at 457, `mInGarageStall` at 507, `mID` at 0. Phase values in `PHASES` match the header.

Verdicts:

- **`grid_expect`: sound.** It projects each `[GRID]` spot on the segment from its nearest lap
  waypoint to the next and reads the distance from `wp_score`; spots behind the line come out
  negative, as the game reports them. On the stock file it gives -7.15, -14.64, ... against the
  game's -9.6, -17.0: a constant 2.4 m, which the verdict allows for.
- **LOCALISED: sound, with two weaknesses.** It pairs the sorted readings with the sorted nearest
  spots, takes the median difference as the offset, and passes when the offset is within 5 m and no
  car is more than 2 m from it. The Run 14 fault (readings 0.5 m apart for spots 4.5 m apart) fails
  it by a wide margin; stock passes. Weaknesses: (1) it is judged once, on the first sample taken in
  phase 2, 3 or 4, when cars may not all be placed, and never if the watch starts after green; judge
  every sample before green and keep the last. (2) Sorting hides cars in the wrong order; pair by
  `mPlace` instead.
- **STARTED: not yet sound.** `gained` is the largest plan distance of each AI car from its position
  at the first green sample, and 50 m counts as moved. `mPos` is the right thing to read (it cannot
  be fooled by a broken lap distance). But a retired car is moved to its garage: our garage spots lie
  between about -180 m and +26 m along the pit strip, the first six grid spots between -10 and
  -32.5 m, so about half the teams' garages are over 50 m away. Run 14's "no AI moves, all retired at 30 s"
  would then print "STARTED: n AI moved 50 m+". The lap-distance gain is printed beside it, which a
  reader could catch, but the verdict word would be wrong. Fix: count a car only while `mInPits` is
  false and `mFinishStatus` is 0; ignore any jump of more than 60 m between two samples; and require
  the same car to be seen moving (speed from `mLocalVel` over 5 m/s) in at least four samples. Report
  "RETIRED: n" separately.
- Identity: cars are keyed by slot index; use `mID`.
- `--aiw` restore, Steam handling and the clean quit were not re-reviewed.

### 2.6 Road reflection set to 0

A fair test and cheap, but it now runs together with the lighting change, so a grey road will not say
which one cured it. If the road is grey in v15: put `reflect: 0.04` back on one material
(`tarmac_worn`, easy to find at braking zones) for the next layout-only install and compare. With no
global probe and no PBR materials the result is provisional either way; the real answer is section 4.3.

## 3. Strengths and weaknesses: what v15 changes

Strengths added:
- **The race-start work is now instrumented.** Per-car logging, a grid expectation computed from the
  file, a stock bisect tool and a variant for every v15 change. A failed run now says something.
- **The scene is nearer the engine's intent**: lighting from the game, shadows on, pit gates right.
- **The review loop is a rule** (`CLAUDE.md`), and v14's plan items 1 to 4, 7 and 16 were done within
  a day.

Weaknesses changed or new:
- Shadows cannot be scaled by the player's setting (no groups), and trees barely cast (2.4).
- The scene has no ambient probe and no wet-road mapper (2.3).
- The STARTED verdict can report the very failure it was built to catch as a pass (2.5).
- The v15 changes were not isolated: grid branches, box links, header order and waypoint 0 went in
  together, lighting and reflection together. The variants cover the `.aiw`; nothing covers the scene.
  For the scene, change one thing per install.
- `docs/handoff.md` still says "Next: the ideas at the end of Run 14" under race start and
  "last updated 8 Dec"; v15 has overtaken it.

Unchanged from v14 (all meshes are v14's): no PBR materials, no Real Road, road width from 23 points,
2.5 % camber rule, 13,309 GMT files and 2.6 GB of meshes, load time unmeasured since v11, mixed-era
dressing, the heights in v14's table.

## 4. Guidance for v16

### 4.1 The course as raced in 2025: edits to `config/` and `data/`

Sources are in section 5.1. "Seen" below means seen on a public page; positions are still to be read
off a 2025 film (section 5.2) unless a station is given. Stations come from `data/pace_notes.csv`.

| # | File | Edit | Basis |
| --- | --- | --- | --- |
| 1 | `config/track.yaml` `grandstand.scoreboard` | Remove (or `enabled: false`, honoured by the generator). Nothing replaces it; big screens stand in the Fan Park behind the Grandstand, not opposite it | seen: dismantled 2020, no replacement found for 2025 |
| 2 | `config/landmarks.yaml` | No Grandstand footbridge is in the file (checked): nothing to remove. Add a **Bray Hill footbridge** (temporary, steel) between St Ninian's High School and the fuel station, about 450 to 550 m (estimate; place from film) | seen: iomtoday 944426; three.fm (snippet) |
| 3 | `config/landmarks.yaml`, `config/track.yaml` `grandstand` | Add the **Noble's Park grandstand** (about 400 m past the start line, facing back up the road) and the **Fan Park grandstand** by the pit lane and winners' enclosure; a Fan Park block behind the Grandstand (large tent, screens). Footprints estimated | seen on a 2026 page describing the same three stands; 2025 Fan Park seen |
| 4 | `data/roadside_reference.csv` | New column `year_seen`. Fill from each row's film (2011, 2023, open-roads film). The 21 `straw_bales` rows: keep only those seen in a 2023 or later film; turn the rest into a new feature `foam_barrier` (same footprint; colour read from the 2025 onboards, estimated until then) | seen: about 2,000 bales replaced from 2011; Recticel barriers in the 2023 kit list. Colours and sizes: no source |
| 5 | `data/scenery_style.csv` | Split the Mountain row (41,000 to 55,400). **Mountain Mile, 43,066 (Guthrie's) to about 46,165 (Mountain Box): no fence**, reflective verge-marker posts both sides. Elsewhere on the Mountain keep post-and-wire set back. Remove `fence_wire` rows of `roadside_reference.csv` inside that stretch | seen: fencing removed 2023, "Verge Masters" posts |
| 6 | `data/roadside_reference.csv`, `config/dressing.yaml` | Casey's: low-profile kerb, no fence. Brandywell (50,824): new chevron boards. Creg-ny-Baa (55,458): one-way barrier system at the junction. Tower Bends: rebuilt field wall | seen: 2023 works list |
| 7 | `config/dressing.yaml` | New item `flag_panels`: **41** digital red-flag panels at flag points, large square LED boards on posts, dark unless a red flag (introduced 2022). Positions are not published: place one at each marshal post of the 41 most prominent named corners (estimate), then correct from film | seen: iomtoday 797950 and 795798 |
| 8 | `config/signs.yaml`, `pipeline/sign_faces.py` | Corner and milestone boards in the 2024 uniform layout: one design for all, orange band at the top where the old boards had yellow, no rider emblems, rider names small, "Duke's" not "Geoff Duke's". Our own drawing, no logo. Add a board **"MD's"** at the left-hander on the approach to the 27th Milestone | seen: iomtoday 686517, manxradio "tt-road-signs-get-a-refresh", iomtoday 710211, iomttraces "dunlops-tt-corner". Shape and lettering: read from the photographs |
| 9 | new `data/road_resurfaced.csv` (`from_m, to_m, year, source`), read by `pipeline/road_age.py` | Fresh surface, sharp paint, no patches or seal lines: Creg Willey's Hill, about 15,522 to 16,300 (March 2025, full width, new culvert). Light wear: Glen Helen and Ballig Bridge northbound 12,730 (2024); Braddan Road junction to Saddle Road (January 2024); 32nd Milestone 50,824 and Windy Corner 52,212 (2023); Sulby Straight (2023). **Old and worn: 33rd Milestone 52,840 to Kate's Cottage 54,262** (resurfaced only in September 2025, after the TT). Patch repairs, spring 2025: Crosby rise, Gorse Lea, Kirk Michael, Ballaugh, Ramsey | seen: iomtoday 774814, 783827, 818015, 680878, 607755. Needs Chris's word: it sets aside "apply realistic age, don't match the real road" (8 Dec) in favour of the 2025 decision (10 Dec), and it touches the road's look (not its paint layout, shape or line) |
| 10 | `data/roadside_reference.csv` | Kerbs painted black and white "around the course" each April: keep the `kerb_painted` rows, add those seen in the 2025 films | seen; no list of places is published |
| 11 | `data/scenery_style.csv`, trees | Ramsey Hairpin to Waterworks (about 39,500 to 40,300): thinner roadside trees, dead ones felled in 2023. Do **not** apply the April 2026 felling and wall rebuilding | seen: iomtoday 607755; 883915 for 2026 |
| 12 | `config/crowds.yaml` / `data/viewing_spots.csv` | Paid grandstands in 2025: Hillberry and Creg-ny-Baa (ticket listing); Braddan Bridge is a fan zone | snippet only: confirm from film |
| 13 | `config/landmarks.yaml` | Keep: Parliament Square sponsor footbridge (38,250), Bungalow footbridge (49,250), the permanent footbridges at 37,380, 38,420 and 59,170. No 2025 source confirms or denies the two temporary ones: check the 2025 film | not found |
| 14 | leave alone | Yellow race-day barriers (final). 2026 items: new out-of-bounds signs, wider CCTV | decision; seen |

### 4.2 Heights from free data, corroborated

What exists (details and URLs in section 5.3):

| Source | What it measures | Datum | Use |
| --- | --- | --- | --- |
| Ride and drive profile (`data/road_profile.csv`, private) | the road itself; good shape, weak absolute level | shifted to the Copernicus median by `fuse_drives.py` | the shape; keep |
| Copernicus GLO-30 (in use) | surface: ground plus trees and roofs, 30 m cells (about 20 x 30 m here) | EGM2008 | level on open ground only |
| GEDTM30 v1.2 | modelled bare earth, 30 m, with an uncertainty layer | EGM2008 | second opinion under trees; published error is large (RMSE about 10 m against GNSS stations), so weight it low |
| ICESat-2 ATL08 v7 (and ATL03 ground photons) | laser ground height along tracks, 100 m segments (20 m values available) | WGS84 ellipsoid | the only independent absolute check; about 0.2 to 0.6 m on open gentle ground (published studies, snippet), metres under trees |
| OSGM15 | geoid: ellipsoid to Douglas02 height, 3 cm rms on the island | Douglas02 (flag 3) | conversion |
| Published spot heights | Hailwood's Height 422 m (OS spot height, via Wikipedia), Brandywell weather station 425 m, Mountain Box 400 m, the eight figures in review-v14 4.1 | local | sanity only; imprecise locations |

Access without paying (seen or tested live by the research pass, 10 Dec):
- **ICESat-2 through OpenAltimetry: no login.**
  `https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2/getTracks?date=YYYY-MM-DD&minx=&miny=&maxx=&maxy=&outputFormat=json`
  then `.../data/api/icesat2/atl08?minx=&miny=&maxx=&maxy=&date=&trackId=&beamNames=gt1l&outputFormat=json&client=portal`.
  Four reference tracks cross the island per 91-day cycle (161, 321, 603, 763 in early 2022), six
  beams each.
- NSIDC, `earthaccess`, `icepyx`, Harmony: need an **Earthdata login, which is free**.
- SlideRule (`sliderule` Python client) gives short ground-photon fits, better for a road than 100 m
  segments, but **now needs a GitHub account**. The AWS copy needs Earthdata credentials and
  in-region compute: not usable from the PC.
- GEDTM30: read a window straight from the cloud file with GDAL or rasterio, no login:
  `https://s3.opengeohub.org/global/dtm/v1.2/gedtm_rf_m_30m_s_20060101_20151231_go_epsg.4326.3855_v1.2.tif`
  (uncertainty: `gedtm_rf_std_30m_...`). **Trap:** the file carries a scale tag of 0.1 but the values
  are already metres (Snaefell reads 617.0); do not apply the scale.
- OSGM15: `https://cdn.proj.org/uk_os_OSGM15_GB.tif` (1.5 MB, BSD) holds island values (Douglas 54.79 m,
  Snaefell 54.93, Ramsey 54.62). EGM2008 minus OSGM15 on the island is +0.45 to +0.57 m, so heights
  from GLO-30 and GEDTM30 read about 0.5 m lower than Douglas02.

Not usable: FABDEM and FathomDEM (non-commercial licence), TanDEM-X (scientific use), the 2013 LiDAR
(commercial), OS Terrain 50 (Great Britain only, from memory, not confirmed).

**Design for `tools/check_heights.py`** (reads only; writes a report and a proposal, never the profile).

```
python tools/check_heights.py lap [--fetch] [--icesat openaltimetry|earthdata|sliderule]
```

1. **Road**: `build/lap/centreline.csv` (station, `height_asl_m`, width) and the lon/lat of each
   station through `data/course_centreline.csv` and `restation.py`. Record which datum the build is
   on (today: the Copernicus median, so EGM2008 plus the surface model's bias).
2. **Fetch once into `data/raw/heights/`** (git-ignored, each file with a source and date note):
   the GEDTM30 window and its uncertainty; the OSGM15 grid; ICESat-2 ATL08 for every track and date
   that crosses the island (loop `getTracks` over the mission by 91-day cycle, then pull the strong
   beams). The Copernicus tile is already in `data/raw`.
3. **One datum: Douglas02.** ICESat-2: height minus the OSGM15 value at the point. EGM2008 rasters:
   plus (EGM2008 geoid minus OSGM15) at the point, about +0.5 m (EGM2008 grid from PROJ's
   `us_nga_egm08_25.tif`, or the measured constant 0.5 +- 0.05 m).
4. **Open-ground mask** per station, from data already in the pipeline: ESA WorldCover class grass,
   moor or crop; Meta canopy height under 1 m within 40 m; no building footprint within 40 m; not on a
   bridge. Rasters count only where the mask is true.
5. **Cross-slope term.** A 30 m cell on a road cut across a hillside averages the hillside. For each
   station take the terrain slope across the road from the raster itself and add
   `(slope x 15 m)` to that source's uncertainty; drop stations where it exceeds 3 m (Verandah,
   Waterworks, Creg Willey's).
6. **ICESat-2 selection**: ATL08 segments with `h_te_best_fit` valid, `h_te_uncertainty` under 1 m,
   at least 50 ground photons, `terrain_slope` under 0.1, no snow (`segment_snowcover`), not
   `urban_flag`, night passes preferred, and the 20 m ground value nearest the road when present.
   Keep those within 25 m of the centre line; correct to the road by the raster's local slope over
   the offset; weight by 1 / (uncertainty squared + (0.5 m) squared).
7. **Residuals**: source minus build at each station, per source. Then a robust running level:
   weighted median in 1 km windows, kept only where **two independent sources agree within 1.5 m**
   (ICESat-2 and one raster, or ICESat-2 and a spot height). Everything else is reported as
   "unchecked", not corrected.
8. **Outputs**: `build/lap/height_check.csv` (station, build, each source's height, residual, weight,
   mask, flags), `height_check.png` (residual against station, by source), a table of the spot
   heights, and `data/height_correction_proposed.csv` (station, dz, sources, confidence): a
   long-wave correction only, low-passed at 1 km or more, so every crest, dip and bump from the rides
   is untouched. `fuse_drives.py` or `build_track.py` applies it only when it is copied to
   `data/height_correction.csv` with a reason in the findings (`CLAUDE.md`: no change to the road
   surface without one).
9. **Pass marks**: ICESat-2 residual median within 0.5 m and spread (MAD) under 1 m on the Mountain
   after correction; Hailwood's Height within 1.5 m of 422; start line within 1.5 m of 85. Print the
   count of ICESat-2 points used per 5 km so thin stretches show.
10. **Tests** (`tests/test_check_heights.py`): a made-up profile with a known 4 m offset over 10 km is
    recovered within 0.3 m; a source under "trees" is ignored; the GEDTM scale trap is asserted
    (Snaefell summit between 600 and 630 m).

Also change `fuse_drives.py` step 4: take the datum shift from open-ground cells only (the mask
above), not from every cell, so trees and roofs stop lifting the whole profile.

Expect (estimate): the lowlands to move under 1 m, the Mountain to come down a few metres from
Guthrie's on (v14 found Hailwood's Height 4 m high), the wooded glens to stay "unchecked".

### 4.3 PBR materials

**What a material file is** (seen in the 53 stock files; structure only). One JSON file per material in
`<Venue>\Assets\Materials`, the folder our `.scn` already names in `MaterialPath`. In 50 of the 53 the
file name is the material name; the three exceptions show that the **`name` field** is what counts.
Studio 397: the file overrides everything in the GMT's own material
(https://docs.studio-397.com/display/DG/Material+Editor). Matching by name is implied there, not
stated: confirm with the first test.

Top-level keys, the same ten in every file:

| Key | Content |
| --- | --- |
| `name` | the GMT material's name, upper case in stock |
| `shader` | `L2IBLROAD`, `L2IBLCURB`, `L2IBLTERRAIN`, `L2IBLSTANDARD`, `L2IBLSTANDARDBLEND` (stock use: 3, 1, 3, 29, 11) |
| `srcBlend`, `dstBlend` | `CUBEAB_ONE` / `CUBEAB_ZERO` when solid; `CUBEAB_SRCALPHA` / `CUBEAB_INVSRCALPHA` when blended |
| `flags` | six `CUBEMAT_*` words on every file (`SPECULAR`, `AMBIENTMAT`, `DIFFUSEMAT`, `SPECLARDIR`, `EMISSIVMAT`, `EMISSIVDIR`); blended ones add `CUBEMAT_ALPHACHANNEL` |
| `sortOffset`, `refName` | 0 and empty (one file names `STATIC01`) |
| `parameters.StandardInfo` | legacy colours and fresnel numbers, the same defaults everywhere |
| `parameters.cbParameters` | the shader's numbers in named groups: `Material_Adjust` (albedo tint, roughness, specular, normal strength, metallic) and `UV_Scale` on all; the road adds `Dust`, `Groove`, `Marbles`, `No_Overlay_Base`; the terrain adds `Terrain` (mix-map bias, pattern strength), `Normal_Blends`, `Normal_Intensity`, `Translucency` |
| `preprocessorFlags` | switches. A value of `"@Null"` means on, `"@Undef"` off, or a choice such as a UV set (`"UV_A"` to `"UV_D"`, `"WorldPlanar"`), a count (`"ALBEDOMAPS":"4"`) or a mode (`"BILLBOARD":"Pointy"`) |
| `textures` | a list of slots, each with `Name` (the slot), `Texture` (file name **without extension**), `StageType` (`CUBETST_DIFFUSEMAP` for colour, `CUBETST_BUMPMAP` for every data map), `TexChannel`, `Flags` (`CUBETF_AUTOMIPMAP`, `CUBETF_TRILINEAR`, `CUBETF_OWNEDBYMATERIAL`, `CUBETF_NOZBUFFERREQUIRED`; `CUBETF_CHROMAKEY` for cut-outs), `MipLevels` -1, and `hasDefault` / `inactive` / `runtime` |

Slots and switches by shader:

| Shader | Texture slots (channel use from the guide) | Main switches |
| --- | --- | --- |
| `L2IBLROAD` | `albedoMap` (colour, alpha = roughness; `_Albr`), `overlayMap` (colour onto albedo, alpha onto roughness; `_Ova`), `grooveMap` (R, G: the two halves of rubber build-up; `_Gr`), `roadDetailsMap` (R dust, G base groove, B wear, A puddles; `_Rdt`), `marbleDustMaskMap` (`_Mdm`), `aoSpecularMap` (R specular, G AO; `_Aos`), `normalMap` (`_Nm`), `blendWetMaskMap` (R overlay mask, G wet mask; `_Bwm`); three run-time slots the game fills (`raindropTexture`, `planarMapper`, `sBlurredRefTexture`), written with empty `Texture` and `runtime: true` | `ALBEDOROUGHUV`, `GROOVEUV` (stock `UV_C`), `ROADDETAILSUV` (stock `UV_D`), `OVERLAYUV`/`NORMALUV`/`AOSPECUV`/`MARBLEDUSTMASKUV` (stock `WorldPlanar`), `ROUGHNESSALBEDOALPHA`, `RRGROOVE`, `RRMARBLES`, `DUSTEFFECTS`, `WETEFFECTS`, `PUDDLESPLASH`, `USEOVERLAYMASK` |
| `L2IBLTERRAIN` | `albedoRoughAMap` to `DMap` (up to four grounds, alpha = roughness), `normalAMap`, `normalBMap`, `mixSpecularMap` (R mix height, G specular; `_Mx`), `patternMap` (`_Pt`), `splatterMap` (R blends A to B, G to C, B to D, alpha = baked shadow; `_Spl`) | `ALBEDOMAPS` 1 to 4, `NORMALMAPS`, the UV set of each map (stock grass: all `WorldPlanar`, splatter on `UV_C`), `SPLATTERVC` (blend by vertex colour), `SPLATTERPATTERNRANDOM`, `BAKEDSHADOWS`, `TRANSLUCENCY` |
| `L2IBLSTANDARD` | `albedoMap` (alpha = opacity; `_Alb`/`_Alba`), `aoSpecularMap`, `metalRoughMap` (R metallic, G roughness; `_Mr`), `normalMap`, optional detail and emissive maps; unused slots are written as `":2"` ... with `inactive: true` | `ALBEDOMAP`, `NORMALMAP`, `AOSPECMAP`, `METALLICROUGHNESSMAP` on or off; `VERTEXCOLOR` (stock: always off; modes AlbedoMultiply, AlbedoOverlay), `VERTEXALPHA`, `BILLBOARD` (`Pointy`, `Cylindrical`), `TRANSLUCENCY` (on for trees and shrubs), `EMISSIVEMODE` (`Night`) |

Rules outside the file (seen in the guide: Naming Conventions, Track Creation Cheat Sheet, DDS Export
File Formats, all under https://docs.studio-397.com/display/DG/):
- Real Road works only on objects named `RaceSurface...` (ours are) that are deformable, HAT and
  collision targets. In the stock scene the instance line has no `Deformable=`, so the flag is in the
  GMT: set it in `export_gmt.py` (the add-on's mesh flag).
- Wet reflections need the material name to end `_WET` and a wet-enabled shader.
- Vertex colour on road meshes is not available: Real Road uses it.
- Textures: albedo BC7 sRGB; two-channel data maps BC5 linear; overlay BC7 linear. BC4 does not work;
  BC1 and BC3 are "not recommended". All 361 stock textures are `.dds`.
- Material-name prefixes are matched to the `.tdf` (road, grass, gravel classes): a rename to `..._WET`
  must be carried into `config/surfaces.yaml`.
- A re-export invalidates saved Real Road presets (`.rrbin`).
- The same scene needs the global probe, `REFLECTEDENV` and `STATIC01` of section 2.3.

**Route for our pipeline.**

1. **Templates from the game, not from stock.** In ModDev, open the Material Editor on our own track
   (`http://localhost:5397/materialeditor/index.html#/`), give one of our road, ground and wall
   materials the three shaders, and "Save to /ModDev". The game writes the JSON for our own material
   into our `Materials` folder. Keep those three files as `pipeline/templates/material_road.json`,
   `_terrain.json`, `_standard.json`: they are ours, complete for the installed game version, and no
   stock asset is involved. (GMTs must be loose files to appear in the editor: ours are.)
2. **`config/materials.yaml`**: per material add `pbr: road | terrain | standard | standard_blend`,
   `roughness`, `specular`, optional `metallic`, `translucency`, `billboard`. Keep `colour`, `tint`,
   `detail`, `macro`. `reflect` and `spec` go once every material has moved.
3. **`pipeline/textures.py`** writes, in place of the four old maps (`b_`, `d_`, `s_`, `n_`):
   - per detail (grain): `<detail>_Albr` (colour, roughness in alpha), `<detail>_Nm`, `<detail>_Aos`;
   - road: `Road_Main_Ova` (the present 512 m wear, repair and joint macro as an overlay, colour around
     mid-grey, roughness change in alpha, world-planar or `UV_A` at 1 x 1/512), `Road_Main_Rdt` (the
     same generator's masks re-channelled: R dust at the edges, G everyday wheel tracks, B wear,
     A low spots for puddles; a public road's two wheel tracks per lane are exactly what G is for),
     `Road_Main_Gr` (a small across-the-road profile), `Road_Main_Mdm`, `Road_Main_Bwm`;
   - terrain: up to four `_Albr` grounds per terrain material, two normals, one `_Mx`, one `_Pt`;
   - cut-outs (leaves, fences, crowds): `_Alba` with the chroma-key flag;
   - it also writes `build/lap/materials/<NAME>.json` from the templates through a new
     `pipeline/materials_json.py` (fill `name`, `Texture` names, `UV_Scale`, `Material_Adjust`, the
     switches), and keeps `textures/materials.json` as the manifest for the exporter.
   - Compression: BC7 and BC5 need an encoder. Use `texconv.exe` (Microsoft DirectXTex, MIT licence)
     on the Windows side from PNG or TGA, driven by a list `textures.py` writes; check the result
     against the 256 MB budget (BC7 and BC5 cost one byte a texel, as DXT5 does now: about neutral).
4. **Road colour drift** now in vertex colours (`vcol: 0.08`) must move to the overlay map, and
   `export_gmt.py` must write plain white vertex colours on `RaceSurface` meshes. `tarmac_shaded`,
   `tarmac_worn`, `tarmac_rubbered` can become one or two road materials that differ only in
   `Material_Adjust`; shade under trees should now come from real shadows.
5. **Terrain by vertex colour.** `grass_verge`, `grass_terrain`, `field`, `scrub`, `woodland`, `bank`
   become one or two `L2IBLTERRAIN` materials with four grounds, blended by vertex colour
   (`SPLATTERVC`; the guide: flood mid-grey, pure red forces ground B, green C, blue D). `vcol.py`
   already writes land-cover variation per vertex. One splatter texture for 60 km is impossible, so
   this is the only practical mode; whether it runs with no splatter map at all is untested (stock
   never uses it): first proof. Gain: ground chunks no longer split by material, so fewer objects.
6. **`windows/export_gmt.py`**: export every material with the add-on's `L2IBLSTANDARD` node tree
   (the add-on offers it) and its albedo, so the GMT is valid and shows something if a JSON is
   missing; name the material exactly as the JSON's `name`; keep the four UV sets the JSON refers to
   (`UV_A` to `UV_D`); set the deformable flag on `RaceSurface`; drop the white `Specular Color`
   layers. Delete stale JSON when a material is renamed.
7. **`windows/build_mod.py`** copies `build/lap/materials/*.json` to `Assets\Materials` (ModDev and
   package). JSON inside a `.mas` is not documented: test before the `.rfcmp`.
8. **`pipeline/rf2_files.py`**: the header lines of 2.3; `REFLECTEDENV` with a short include list
   (walls, near trees, buildings within 30 m); road instances as now.
9. **Order of proof, one install each**: (i) one road chunk, `track_s01` only, `L2IBLROAD` with albedo
   and normal alone: is the road grey and lit like Loch Drummond's? (ii) add overlay, details, wet:
   does it take rubber and reflect when wet? (iii) one terrain material by vertex colour; (iv) one wall
   and one leaf material; (v) everything, then the fps table again. Record each in the findings.

Cost (estimate): PBR shaders cost more per pixel than the old ones and the wet mirror draws its
include list again. Turn the Real Road and wet switches off on side roads, pit lane and pavements
(the guide's advice). Expect a fall of 10 to 25 % from the 234 fps baseline before shadows.

**A bonus seen in the stock files:** `DIGIFLAGS.json` uses shader `L2DIGITALFLAGEMISSIVE`: the game can
drive digital flag panels. The 41 panels of 4.1 item 7 could be working ones. Not for v16.

## 5. Research (10 Dec 2026; public pages only)

"read" = the page was read; "snippet" = search result only. `gov.im` and `iomtt.com` refuse automated
fetches; one page (pmw-magazine.com) returned 403.

### 5.1 The course in 2025

| Fact | Source |
| --- | --- |
| Creg Willey's Hill closed from 17 March 2025 for up to a fortnight: full-width excavation for a culvert, new drainage, full resurfacing and re-lining | read: https://www.iomtoday.co.im/news/isle-of-man-tt-major-part-of-course-to-shut-for-two-weeks-774814 |
| Spring 2025 patch repairs at Crosby rise, Gorse Lea, Kirk Michael, Ballaugh, Ramsey; kerbs painted black and white around the course; Mountain Road closed 7 to 11 and 14 to 17 April for race equipment | read: https://www.iomtoday.co.im/tt/isle-of-man-tt-section-of-mountain-road-shut-this-week-as-race-equipment-installed-783827 |
| 33rd Milestone to Kate's Cottage works postponed (asphalt plant failure): TT 2025 ran on the old surface | read: https://www.iomtoday.co.im/news/isle-of-man-tt-2025-plans-to-improve-part-of-iconic-course-pushed-back-for-months-780291 |
| The same works from 15 September 2025: two culverts (below Kate's, south of Keppel Gate), about 350 m resurfaced | read: https://www.iomtoday.co.im/news/section-of-mountain-road-to-close-for-five-weeks-to-allow-essential-construction-works-818015 |
| 2024: resurfacing at Creg Willey's Hill, Glen Helen, Ballig Bridge northbound; Braddan Road junction to Saddle Road (January 2024); patches Ballig to Glen Helen | read: https://iomtoday.co.im/news/pictures-show-resurfacing-and-maintenance-work-on-section-of-isle-of-man-tt-course-680878 |
| 2023: 32nd and Windy Corner resurfaced; Mountain Mile fencing replaced by reflective posts; Casey's low kerb; Brandywell chevrons; trees felled Hairpin to Waterworks; Tower Bends wall; kit list (Recticel barriers, red-flag equipment, scaffold platforms, Creg-ny-Baa one-way barriers) | read: https://www.iomtoday.co.im/news/work-on-the-mountain-road-607755 |
| Fan Park 2025 behind the Grandstand, larger than 2024, big screens | read: https://www.iomtoday.co.im/news/isle-of-man-tt-2025-pictures-show-expanded-fan-park-as-race-fortnight-gets-underway-796730 |
| Three grandstands on Glencrutchery Road: Main, Noble's Park, Fan Park (page of October 2026 about 2027; 2025 probably the same) | read: https://iomttraces.com/visit/page/grandstand-tickets/ |
| Glencrutchery Road footbridge closed 2019, removed, not returning; Bray Hill footbridge is put up each year | read: https://www.iomtoday.co.im/news/former-isle-of-man-tt-footbridge-will-not-return-944426 |
| 41 digital red flags in 2025, lit from Race Control, "large square displays"; tested 23 May 2025; in use since 2022 | read: https://www.iomtoday.co.im/news/isle-of-man-tt-2025-inside-the-nerve-centre-behind-the-worlds-greatest-road-races-797950 and https://www.iomtoday.co.im/news/isle-of-man-tt-2025-electronic-red-flag-system-to-be-tested-ahead-of-event-795798 |
| Signs replaced before TT 2024: orange in place of yellow, one design | read: https://iomtoday.co.im/news/isle-of-man-tt-2024-pictures-show-new-course-signs-as-iconic-logo-gets-colour-change-686517 and https://www.manxradio.com/news/isle-of-man-news/tt-road-signs-get-a-refresh/ |
| Rider emblems dropped, names smaller, "Duke's" | read (a reader's letter): https://www.iomtoday.co.im/news/isle-of-man-tt-weve-lost-a-bit-of-history-with-the-new-corner-signs-710211 |
| New "MD's" corner board, a left-hander on the approach to the 27th Milestone, unveiled by 23 May 2025 | read: https://www.iomttraces.com/latest/news/dunlops-tt-corner/ |
| Hillberry and Creg-ny-Baa grandstands sold for 2025 | snippet: https://polepositiontravel.com/road/iomtt/2025/tickets |
| For 2026, to leave out: out-of-bounds signage review, more CCTV; April 2026 wall rebuilding and felling on the Mountain Road | snippet: https://en.wikipedia.org/wiki/2026_Isle_of_Man_TT ; read: https://www.iomtoday.co.im/news/mountain-road-to-close-for-pre-isle-of-man-tt-infrastructure-works-883915 |

Not found: colours, sizes or positions of the foam barriers and air fences in 2025; positions of the
flag panels; any scoreboard replacement; pit-lane changes; 2025 evidence for the Ramsey and Bungalow
temporary footbridges; kerb, roundabout or junction changes at Quarterbridge, Ballacraine or
Governor's Bridge.

### 5.2 Onboard films for 2024 and 2025

Titles and URLs were seen; channel, camera, weather and resolution are **not verified** unless said
(video pages returned titles only). Open each before relying on it. Use as reference only; nothing
is copied.

| # | Title | URL | What it should show |
| --- | --- | --- | --- |
| 1 | "Isle of Man TT Mountain Course 360 Degree 4K Video Reference Lap 2025" | https://www.youtube.com/watch?v=_-G15QtUO70 | Made before TT 2025 at low speed (snippet). Likely the best roadside reference: walls, signs, kerbs, both sides |
| 2 | "Dean Harrison: Honda CBR1000RR-R Fireblade - Full Onboard Lap" (TT 2025, 17:54, no commentary: page read) | https://ttplus.iomttraces.com/onboards/videos/2025-dean-harrison-onboard-honda-fireblade ; https://www.youtube.com/watch?v=skaxGKSs9mI | Full race-speed lap with 2025 dressing: barriers, flag panels, sign boards, crowd places |
| 3 | "Onboard with Ryan and Callum Crowe" (sidecar, 2025, 20:42: page read) | https://ttplus.iomttraces.com/onboards/videos/2025-tt-onboard-with-ryan-and-callum-crowe | Low camera: kerbs, road surface, paint |
| 4 | "Isle of Man TT 2025 - Newcomers Lap" | https://www.youtube.com/watch?v=SS3IfQ6S3t0 | A controlled-speed lap (by its title) |
| 5 | "Manx Grand Prix - TT Course - Onboard Lap" (practice, MGP 2025 by snippet) | https://www.youtube.com/watch?v=o1NSfF1lbLw | August 2025: same course, MGP dressing, not the TT's |
| 6 | "Lap of the Isle of Man TT Course onboard the 2025 Panigale V4S" | https://www.youtube.com/watch?v=dh-dBBNwnMA | A wet lap (snippet): the wet look of the surface |
| 7 | "Behind The Visor with Davey Todd" (visor camera, TT 2024 qualifying, 19:19: page read) | https://ttplus.iomttraces.com/onboards/videos/dt-onboard | Rider's eye height, 2024 signs |
| 8 | "ISLE OF MAN TT 2024 | Full Lap POV with Peter Hickman" | https://www.youtube.com/watch?v=CvvcCSqGuA0 | 2024 lap to set beside the 2023 Hickman film already logged |
| 9 | "Isle of Man TT Memorial Lap - On Board 2024" | https://www.youtube.com/watch?v=pPVby3bZcmE | Parade pace |
| 10 | 2023, for comparison: Hickman lap record (17:04) and a 360-degree lap with Milky Quayle (21:28), pages read | https://ttplus.iomttraces.com/onboards/videos/peter-hickman-2023-tt-lap-record ; https://ttplus.iomttraces.com/onboards/videos/360-onboard-milky-quayle-tt2023 | |

Not found: a 2025 travelling-marshal or course-car lap, or any lap with a telemetry overlay.

Use: run `video_reference.py` on film 1 or 2 as the 2025 anchor film and fill `year_seen`; film 1 (if
it is what its title says) can replace the open-roads film for corner boards and milestones.

### 5.3 Free elevation data for the island

- ICESat-2 ATL08 version 7 (https://nsidc.org/data/atl08 ; user guide
  https://nsidc.org/sites/default/files/documents/user-guide/atl08-v007-userguide.pdf): read. 100 m
  segments, fewer than 50 photons invalid, heights above the WGS84 ellipsoid. OpenAltimetry running
  (v3.32.1, 8 October 2026: https://nsidc.org/openaltimetry/known-issues-updates) and its API
  answered without a login (tested). SlideRule needs a GitHub account
  (https://docs.slideruleearth.io/getting-started/account : read; an anonymous call returned 403).
- GEDTM30 v1.2.0, 6 March 2026, CC BY 4.0 (https://zenodo.org/records/18887460): read. EGM2008,
  metres. Accuracy against GNSS stations: RMSE 10.7 m (snippet of the paper, doi 10.7717/peerj.19673).
- Copernicus GLO-30 on AWS, no account (https://registry.opendata.aws/copernicus-dem/): read; tile
  N54 W005 tested.
- FABDEM, FathomDEM: CC BY-NC-SA (snippet: https://www.fathom.global/insight/fabdem-download/).
- Datum: Douglas02 is OSGM15 flag 3
  (https://www.ordnancesurvey.co.uk/documents/gps/updated-transformations-uk-ireland-geoid-model.pdf :
  read); accuracy 3 cm rms on the island
  (https://docs.os.uk/more-than-maps/a-guide-to-coordinate-systems-in-great-britain/from-one-coordinate-system-to-another-geodetic-transformations/national-geoid-model-osgm15-etrs89-orthometric-height :
  read); EPSG 5750 (Douglas height), transformation 7717; downloads at
  https://www.ordnancesurvey.co.uk/business-government/tools-support/os-net/for-developers . The
  Douglas-to-Newlyn offset was not found.
- Spot heights: Hailwood's Height 422 m "Ordnance Survey spot height"
  (https://en.wikipedia.org/wiki/Hailwood%27s_Height : read, uncited there); Brandywell weather
  station 425 m and Mountain Box 400 m (https://en.wikipedia.org/wiki/Brandywell,_Isle_of_Man : read).
  OpenStreetMap has 46 `ele` tags on the island, 37 of them peaks, none on the road (tested).
- Still no open LiDAR, government terrain model or contours for the island.

### 5.4 Game documentation used

Studio 397 developer guide (Confluence, `docs.studio-397.com/display/DG/`): General Reference, IBL
Standard Shader, IBL Terrain Shader, PBR - Using Terrain Shader, Naming Conventions, Track Creation
Cheat Sheet, DDS Export File Formats, Material Editor, Reflection Mappers, Ambient Probes, Object
Optimisation; road shader pages `viewpage.action?pageId=37945407` and `37945397`; shadows
`pageId=37945514`; scene template `pageId=37945743`. The `ShadowCaster=(...)` argument list is not in
the guide; ours copies the stock scene's spelling, which is the better authority.

## Delta to the north star

What is still missing or wrong, by area, ranked by how far it holds the course back from "the most
realistic rF2 model of the TT course, at pass/fail frame rate and load time".

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **It cannot yet be raced or timed** | No lap, sector or race start has ever worked. v15 is an untested cure for an unproven cause | Run 14; section 2.2 |
| 2 | **Rendering set-up** | Old shaders, no material files, no ambient probe, no wet road, no Real Road. Every surface is lit by a path the engine keeps only for old content | 2.3, 4.3; review-v14 5.2 |
| 3 | **Light and shade** | Shadows new and unmeasured; trees barely cast; no shadow groups | 2.4 |
| 4 | **Frame rate and load time unproven** | 234 fps was without shadows or PBR. Load time unmeasured since v11. 13,309 mesh files, 2.6 GB. Rigs' graphics cards unknown | review-v14 3.8 |
| 5 | **Era** | Dressing mixes 2011 and 2023; scoreboard still built; fence on the Mountain Mile; old sign layout; no flag panels; no 2025 fresh and worn stretches | 4.1 |
| 6 | **Absolute heights** | Level tied to a tree-and-roof surface model on a different datum; Mountain a few metres high; no independent check | 4.2; review-v14 3.1 |
| 7 | **Road width and cross-section** | 23 measured widths for 60.8 km; camber by rule; four columns across | review-v14 3.1 |
| 8 | **Placement between anchors** | +-150 to 300 m between film anchors; landmarks a local looks for may be in the wrong place | `docs/knowledge.md` |
| 9 | **Buildings and vegetation shapes** | 46,543 footprints with 16 heights; looks by rule; two tree levels | review-v14 3.4 |
| 10 | **Bumps** | All estimated; no driven verdict since the v12 shaping | review-v14 3.1 |
| 11 | **AI quality** | One line for four paths; pit boxes entered square; lap time unproven | 2.1 |
| 12 | **Packaging** | No `.rfcmp`; material JSON in a `.mas` untested; sound files copied by hand | findings "Not done yet" |

### Plan

Effort: S under half a day, M one to two days, L more. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fix the STARTED verdict, then run v15 | `windows/race_test.py`, `windows/rf2_state.py` | Read `mFinishStatus` (103), `mLocalVel` (288), `mID`; count a car as started only while not in the pits, not retired, and moving in four samples; ignore jumps over 60 m; judge LOCALISED on the last sample before green, paired by `mPlace`. Then the race test on Loch Drummond (control) and on v15 | Control: LOCALISED and STARTED. A forced failure (`--aiw build/lap/aiw_variants/v14_structure.aiw`) must print NOT LOCALISED and RETIRED, not STARTED | S | none |
| 2 | If v15 fails: bisect in the order of 2.2 | `tools/aiw_bisect.py` (no change), `pipeline/aiw.py` (options `score_3d`, `lane_lap_links`, true widths on grid branches, `score()` rule for waypoint 0 only, `[ALTGRID]` empty and `[TELEPORT]` apart as options) | Loch Drummond variants a to e first; then `spacing_10m`; then the new options one at a time. If v15 passes, still add `score_3d` and the widths, each as a variant | LOCALISED and STARTED on ours; a first lap with three sector times in the result file | S to M | none |
| 3 | Scene header as stock, and shadow groups | `pipeline/rf2_files.py` (`SCN_HEADER`, instance writer), `config/track.yaml` (`performance.shadows` with groups; `scene.probe_station_m`, `scene.static_probe_station_m`) | Add `IRRADIANCE_PROBE=IRRAD_GLOBAL` 2 m above the road at an open station; `ReflectPlane=(0.000, -1.000, 0.000, 1.0)`; `ShadowGroups` per 2.4; `STATIC01` at an open station. One change per install: probe first, with a colour-true still (HDR off) before and after | Road and white lines neutral in a still read by script (R, G, B within 5 %); fps at the five stations of 2.4 at shadow Medium and Max | S | lowers at Low and Medium shadows |
| 4 | Measure v15 properly | `windows/race_test.py` (time from start to in-car), `docs/performance.md`, `docs/windows-findings.md` | Cold and warm load time, `.cbash` build time, fps median and 1 % low at 2,000, 15,250, 27,500, 38,750, 55,500 m, shadows on and off. Set a load-time pass mark (for example 90 s cold on the test PC) | A table per build | S | none |
| 5 | PBR, in the proof order of 4.3 | new `pipeline/materials_json.py`, `pipeline/templates/`, `pipeline/textures.py`, `config/materials.yaml`, `config/surfaces.yaml`, `windows/export_gmt.py`, `windows/build_mod.py`, `pipeline/rf2_files.py` (`REFLECTEDENV`) | Templates saved by the game's own Material Editor from our materials; road first on `track_s01`, then terrain by vertex colour, then walls and leaves, then all. Road vertex colours to white, drift into the overlay map | Each proof step recorded with a still; road takes rubber; wet road reflects; trace free of material warnings; fps table again | L | medium to high: measure after each step |
| 6 | Tree shadow hulls | `pipeline/trees.py`, `pipeline/rf2_files.py`, `config/track.yaml` | One simple `ShadowObject=(Static, Solid)` mesh per tree chunk within 60 m of the road, groups 15; `TreesNear` off the caster list | Dappled road at Glen Helen and Lezayre at High detail; cut-out caster triangles near zero; fps | M | lowers against v15 |
| 7 | Fewer, smaller files (v14 item 9, still open) | `pipeline/scenery.py`, `styles.py`, `road_age.py`, `signs.py`, `dressing.py`, `windows/export_gmt.py` | One atlas material for building walls and one for roofs; 500 m batches for small kinds; weld vertices on export. Item 5's terrain merge helps too | Worst view under 1,000 objects (`tools/view_budget.py`); mesh folder under 1 GB; load time down | M | lowers both; pays for items 3, 5, 6 |
| 8 | 2025 dressing | the files of table 4.1 | Items 1 to 13 there; `year_seen` filled from the 2025 anchor film (5.2 film 1 or 2) run through `video_reference.py`; ask Chris about item 9 (road age by real resurfacing) | Build log lists what the year switched; stills against the 2025 film at the Grandstand, Bray Hill, Mountain Mile, Creg-ny-Baa | M | small (41 panels, two stands) |
| 9 | Height check and correction | new `tools/check_heights.py`, `tests/test_check_heights.py`, `pipeline/fuse_drives.py` (open-ground datum), `data/height_correction.csv` | Section 4.2. Start with OpenAltimetry (no login) | The pass marks of 4.2 step 9; reason recorded in the findings before the profile changes | M | none |
| 10 | Road width | `pipeline/build_track.py` `road_width()`, `data/road_width.csv` | v14 item 12: OSM `lanes` and `sidewalk` as defaults; more measured rows from the 360-degree film (lane widths against known paint sizes) | Widths against the 27 measured rows; Chris at Glencrutchery Road, Kirk Michael, Sulby | M | none |
| 11 | Terrain levels | `pipeline/build_track.py`, `horizon.py` | v14 item 10, after item 5 fixes the terrain material | Terrain under 300,000 triangles in the worst view; no cracks | M | lowers |
| 12 | Hull probes and reflections by place | `pipeline/rf2_files.py`, a small `_IPB` volume generator | `IRRAD_n` volumes for Glen Helen, Lezayre, Ramsey, Douglas streets, Governor's dip | Stills: glens darker and cooler than the moor | M | small |
| 13 | AI quality | `pipeline/aiw.py` | After a lap is scored: LEFT and RIGHT with their own speeds and times, a real BLOCK line, box approach from 14 m back | AI lap time against the 19:16 prediction; AI pit stop | M | none |
| 14 | Working flag panels, `.rfcmp`, sound packaging | `config/dressing.yaml`, `windows/build_mod.py` | Panels with the game's digital-flag shader; package test with material JSON | Red flag shows on the panels; ModMgr install on a second folder | M | none |
| 15 | Docs | `docs/handoff.md`, `docs/knowledge.md`, `pipeline/aiw.py` comment | Handoff "race start" and date to v15; add the scene-header and verdict findings; correct "an empty block crashes the game" | Read-through | S | none |

**Order.** 1 today, before v15 is judged. 2 only if needed. 3 and 4 in the same session as 1 (layout
files only, no mesh export). Then 5 with 6 and 7 as the v16 rebuild, with 8 and 9 feeding the same
build. 10 to 14 after v16 has been driven.

**What v16 should not try at once.** PBR, 2025 dressing, new heights and fewer objects in one build
would make any fault unattributable, which is how the race start lost a week. Suggested split:
v15.1 (items 1 to 4, layout files only), v16a (PBR on v14 meshes, plus tree hulls), v16b (2025
dressing, batching and heights, full rebuild).
