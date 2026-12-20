# Review of full-lap 0.38.0 (18 Dec 2026)

Written 18 Dec 2026 by a review session (Opus). It is read-only apart from this file. Nothing was built, exported or
installed, and rFactor 2 was not opened. The build judged is `.claude/worktrees/staging-0.38/build/lap`, built from `338a1ae`.
It is compared with `.claude/worktrees/staging-0.37/build/lap` (0.37.0). Neither build has been exported. The last build
driven is 0.36.0. Work files, renders and film frames are in `work/review_v0.38.0/` (private, not committed).

**Words.** **SEEN** means read in a file, measured in the build with a tool, or looked at in a render or film frame (station,
side and file given). **ESTIMATED** means my judgement. Stations are lap stations. L and R are the driver's left and right.

**Sources.** Build files: `draw_budget.csv` (both builds), `objects.csv`, the `.scn`, `materials/*.json`, `data/paint_wear.csv`,
`data/atlas_trim.json`. Logs: `out/logs/build_v0.38.0.log`, `film_check_v0.38.0.log` and
`.claude/worktrees/staging-0.38/out/film_check/v0.38.0/`. Code at `338a1ae`: `pipeline/rf2_files.py`, `pipeline/horizon.py`,
`pipeline/leafart.py` and `pipeline/scenery.py`. Task logs: T-014, T-035, T-036, T-041, T-052, T-055 to T-057 and T-059.
Earlier sheets: `work/mountain_views_t052/sheets`, `work/hedges_t014/sheets` and `work/worn_paint_t041`. Tools:
- `tools/render_offline.py <build> <station> --triple --res 1280x720 --height 0.9` on the lap build, nine views
  (`work/review_v0.38.0/r/`);
- `tools/alpha_cost.py` on both builds;
- `tools/film_survey.py frame ... --grab` for frames of the 2023 onboard (`video_2023`) and the 2022 road-car film
  (`video_car2022`). The films were only looked at.

Renderer caveats are as `docs/offline-render.md`: no IBL probe, no game haze, and saturation x1.5.

## 1. Verdict and top findings

**Verdict: fit to export and drive, with `far_view` on, and with the same check before installing as 0.37.0.** Nothing
found blocks the Blender export. No material JSON changed between 0.37.0 and 0.38.0 (SEEN: all 90 files are byte-identical,
48 `AlbedoMultiply` and 27 `@Undef`), so the shader risk is the same as 0.37.0 and no greater. The four new far kinds
(FarCoasts, FarMasts, FarRail, FarPoles) are ordinary meshes with LODOut. The clip plane is a layout-file value, so
`far_view` can be turned off without an export (`windows/layout_only.py`).

**Before Chris drives** (as 0.37.0's B1, still open): the two-minute Material Editor test of `AlbedoMultiply` on one
STANDARD material and one BLEND material, in the installed 0.36.0 (`docs/pbr-materials.md`).

**How to drive it:** first with `far_view` on, because the Mountain's far view is priority 3 and only the game can show it.
Capture fps through the whole lap. Then set `far_view.enabled: false`, run `windows/layout_only.py` (about a minute), and
capture 1.5-2.5 km and 37.5-40.5 km again. The difference between the two runs is the cost of the far view, measured.
If the on run is SHORT (under 100 fps on the 1 % lows at the test PC) at Quarterbridge or Ramsey, ship 0.38.0 to the rigs
with it off until T-059 is done.

1. **Frame rate: the coordinator's reading of the cause is right. Its weight is wrong: the extra objects matter more than
   the extra triangles** (section 2). The course ground (494 `Terrain` pieces, 1.32 M triangles) has no LODOut. SEEN in
   `rf2_files.py`: `ground` instances are written with no LODIn or LODOut. With the clip at 40 km, ground 13-40 km away is
   now in range. At 2,000 m that is +185,008 triangles and +168 objects, from 874 to 1,042 objects (+19 %). The rig is
   CPU-bound by draw calls (`docs/performance.md`), so the object count is the number to watch. The triangle overshoot,
   1.2 %, costs little on the GPU. The cost falls in Douglas and Ramsey, where the far view is hidden by buildings.
   On the Mountain, where the far view is wanted, the extra ground is nil: at 48,750 and 52,500 no ground piece lies
   13-40 km away (SEEN, my count from `objects.csv`).
2. **T-059's safety worry is already answered** (SEEN in the `.scn`): all 494 `Terrain` pieces are
   `CollTarget=False HATTarget=False`. They are drawn only; the car collides with `CollGround` and the verges. A LODOut on
   them cannot change what the car drives on.
3. **The broader conifers are cut by their old leaf-card box** (SEEN: build log line 493, new in 0.38.0, absent from
   0.37.0's log): `WARNING atlas trim: veg_crowns cell 13 drawing [0.141, 0.0, 0.83, 1.0] outside [0.208, 0.0, 0.755, 1.0]`.
   T-057 widened the dense cypress drawing from 0.62 to 0.82 of the half-width (`leafart.CONIFER`) but did not re-run
   `tools/atlas_trim.py`. The cards are still cut to the old box, so about an eighth of the drawing on each side is lost.
   The crowns end in straight vertical edges. SEEN in the render at Glen Vine 5,920 L (`v_5920.png`): two garden cypresses
   with flat, vertical sides. A one-command fix, but it needs a lap rebuild.
4. **The Ballacraine approach still has no wall on the left** (SEEN, `v_12195.png` beside 2022 753.5 s and 2023 248.2 s).
   The trees have gone, as T-057 says. The 1 m rubble wall with its grass top, which both films show, is not there. The
   film check agrees (12,210 L "missing"). T-057's log says "low wall, open field"; the wall is not built.
5. **Race boards at the mouths: the new placing is right at Quarterbridge, and the film check's six "regressions" there
   and at Ballacraine are stale rows** (SEEN, section 3). One real loss: the white HONDA air fence along the Ballacraine
   hotel (12,279-12,312 L) is not drawn, as T-056 recorded.

Also: the far views add the sea where the films have it (SEEN at Windy Corner and Creg-ny-Baa), and the near-road moor is
greener. Signpost Corner and Parliament Square read as their films from the seat. The plant guard no longer cuts solid
meshes (SEEN: the log lists only card kinds). The hedge Glen Vine was missing is now there.

## 2. Frame rate

### 2.1 What the count says (SEEN, `draw_budget.csv` of both builds)

| Worst point of each 5 km | 0.37.0 triangles / objects | 0.38.0 | Of which Terrain 0.37.0 / 0.38.0 |
| --- | --- | --- | --- |
| 0-5 km (2,000 m) | 1,315,154 / 874 | **1,517,366 / 1,042** | 453,196 / 638,204 |
| 5-10 km (6,500) | 688,085 / 495 | 831,656 / 623 | 340,367 / 473,796 |
| 15-20 km (15,000) | 840,133 / 571 | 951,558 / 667 | 474,011 / 573,734 |
| 30-35 km (32,250) | 830,214 / 545 | 1,010,347 / 693 | 384,545 / 542,864 |
| 35-40 km (38,750) | 1,080,912 / 681 | 1,309,245 / 866 | 442,369 / 649,308 |
| 40-45 km (40,250) | 1,112,646 / 674 | 1,340,213 / 857 | 444,361 / 650,298 |
| 50-55 km (50,750) | 550,279 / 421 | 560,091 / 439 | 417,179 / 417,355 |

- At 2,000 m, +202,212 triangles: Terrain +185,008, Horizon +12,026 (the island drawn to 41 km), and the new far kinds a
  few thousand. Everything else is within 0.5 % of 0.37.0.
- Without the extra Terrain, the worst view would be about 1,332,000 triangles and about 880 objects. That is within budget.
- The ground pieces are split by material. Of the 203 pieces my count puts 13-40 km from 2,000 m, 84 are small kinds
  (pavement, kerb, side-road mouth, hard standing, car park, water) holding under 9 % of the triangles (SEEN,
  `objects.csv`; my front test differs from the build's, so the totals are not the build's). At that range they are
  under a pixel wide, so they cost draw calls and show nothing.

### 2.2 What it will cost in the game (ESTIMATED)

- The budget counts everything in range in front of the car over 180 degrees. The game also culls by the view's frustum
  (142 degrees across the test PC's three screens) and has no occlusion culling that we know of. So in the game somewhat
  fewer pieces are submitted than counted, but hidden ground behind the hills of Douglas is still drawn.
- **GPU:** 150,000-185,000 distant triangles of plain ground are cheap: under 0.3 ms a frame on a 3080, even if each
  screen is drawn as its own view.
- **CPU:** +130 to +170 draw calls in each view. If rF2 draws each of the three screens as a separate view, that is up to
  about 500 more calls a frame. At a few microseconds each on DX11, that is 0.5-2 ms on the 5800X3D. At the 120 fps aim
  (8.3 ms) that is 6-25 % of the frame; at the 60 fps pass mark it is 3-12 %.
- So: likely within the 60 fps pass mark on the rig. Likely a few fps off at Quarterbridge and Ramsey on the test PC,
  where 2.0-2.5 km was already 95 fps (1 % low) in 0.36.0. Only the A/B capture in section 1 settles it.
- **Depth precision** (ESTIMATED): with the near plane at 0.5 m, a 24-bit depth buffer resolves about 20 m at 13 km and
  about 50 m at 20 km. The far plane barely changes this. Where the sea sheet meets low coast 15-25 km off (Douglas Bay,
  Langness), the two may flicker. T-052 already lists this as a thing to look at. If rF2 uses a reversed or float depth
  buffer, there is no issue. Look at Langness from Creg-ny-Baa.

### 2.3 Leaf fill at 13-14 km (SEEN, `tools/alpha_cost.py`, same tool on both builds)

| Station | 0.37.0 screens | 0.38.0 | Where the rise is |
| --- | --- | --- | --- |
| 13,850 | 12.955 | **14.123** (+9 %) | Trees (crown cards) +0.61, all at 50-200 m; TreesNear (clusters) +0.50 at 50-200 m |
| 2,000 | 9.649 | 10.067 (+4 %) | Trees +0.30, TreesNear +0.12 |

- Hedges, shrubs and tufts are unchanged. The rise is in tree crowns 50-200 m away, which points to T-057's broader cones.
  T-057 measured "unchanged" on its own section builds (12.191 to 12.139 at 13,850); those figures do not match the lap's
  base (12.955), so its test did not see this. ESTIMATED: +1.2 screens is about +0.25 ms on the test PC at the worst
  500 m. Small, but at the worst place. Re-running the atlas trim (finding 3) will not lower it: the trim keeps the drawn
  leaves. Check with `scenery.conifer_form` off in a section build before deciding.

## 3. Race boards at the junction mouths (T-056)

| Cell (film check) | What the film shows | Verdict |
| --- | --- | --- |
| 1,970 R, 1,980 R "large red Motul hoarding" | 2023 56.77 s and 57.43 s: right is bare stone wall, hedge and a gate pier. The Motul board is before the first disc (55.43 s) | **Model right, row stale.** The render at 1,962 (`qb_1962.png`) shows the board beside the first disc and wall beyond |
| 1,980 L "continuous Motul hoarding" | 2023 57.43 s: left is open grass with marshals; the fence ends at the pub corner (56.77 s) | **Model right, row stale** |
| 12,240 L, 12,270 L (yellow barriers far) | 2023 249.82 s: yellow barriers well back across St John's Road; the arm's tarmac open | **Model right** (`v_12235.png`) |
| 12,270 R "red and white barrier" | 2023 249.82 s: navy boards on the right, no red and white | **Row wrong.** The model's board there carries a partner logo, as every board does |
| 12,310 L "Honda barrier on stone wall" | 2023 250.3-251.7 s: white HONDA air fence along the hotel | **Real loss.** Not drawn, because the hotel's footprint reaches the road edge (T-056 open) |
| 12,210 L "dry stone wall" | Both films: rubble wall with a grass top | **Real fault** (finding 4); not caused by T-056 |
| 58,890 L "dry grass bank" | 2023 1,209.8 s: black bale and white block in the mouth, the bank beyond | Model right: the A39 mouth is open, the bale and block stand in it (`v_58885.png`) |

- **One caution, SEEN:** at Ballacraine the 2023 film's stations run 40-50 m late against the 2022 film. The 2023 frame
  "at 12,240" shows the approach wall about 80 m before the hotel; the 2022 frame at 12,240 is in the junction. T-056
  placed the Ballacraine runs by the look of the 2023 frames beside section renders, not by station alone, and the render
  at 12,235 agrees with the film. Any later row read from the 2023 timing here should be shifted, or checked against 2022.
- Signpost: the shield blocks inside the corner stand at the front of the verge. In the 2023 frame (1,209.8 s) they stand
  against the brown timber fence at its back (SEEN, `v_58885.png`). The fence draws as a smooth brown wall about 3 m high
  with no boards.

## 4. The far views (T-052)

| Place | Films | Lap render (`work/review_v0.38.0/r/`) | Verdict |
| --- | --- | --- | --- |
| Windy Corner 52,212 | 2023: sea at the far left over the moor; hill ahead olive-brown | Sea at the left edge beyond the hut; a faint sea right; hill yellow-ochre (`v_52212.png`) | **Sea right.** Hill a step too yellow |
| Kate's 54,200 | 2023: dry stone wall left, brown-purple heather right, green enclosed fields on the far slope | As the film for wall and fields; the near moor right is orange-ochre (`v_54200.png`) | Moor colour still warm (0.37.0 finding, partly closed) |
| Creg-ny-Baa 54,900 | 2023: a thin, dark, hazy sea band at the horizon, mast on the left skyline | Mast in place; the sea a broad, light, saturated cyan band; a bright white strip of far coast at the right (`v_54900.png`) | **Sea too light and too tall; coast too bright** (ESTIMATED: the game's haze will soften both) |
| Bray Hill 700 | 2023 27.8 s: the bay and far land hazy beyond the houses | Pale bay and land at the end of the street (`v_700.png`) | Plausible |

- No hole, no step and no missing strip were seen at 13 km in these views. The edge of the course ground (1.5 km from the
  road) is hidden by the far land everywhere I looked. The lime patches on the moor bank and the floating signs in
  T-052's sheets at 53,600-54,905 are not in the lap build: they were section-build artefacts (SEEN, `v_54200.png`,
  `v_54900.png`).
- The near-road verges on the Mountain are now green (SEEN at 54,900), as both films show. The banks are still
  olive-ochre, which is close to the film. The open moor right of the road at Kate's is still orange.

## 5. Signpost Corner and Parliament Square

- **Signpost, 58,885** (`v_58885.png` beside 2022 3,188.97 s and 2023 1,209.84 s): the A39 straight on with its island and
  white bollard, the grit bin, the low stone wall, the lamp column and the bungalows, as the 2022 film shows. The verge is
  not lime in the lap render. It has a glittery cyan-green speckle, which shows on verges lap-wide in this renderer
  (1,962 and 12,195 too). ESTIMATED: a renderer effect of the verge's specular, not a Signpost fault. Still a race-track
  corner in one way: the kerb on the right is painted plain white, where the 2023 film shows black-and-white blocks.
- **Parliament Square, 38,140** (`v_38140.png` beside 2023 775.69 s): yellow barriers along the square's front, the lamp
  island in blue covers, blue bollards and chains, the "Lezayre Road" plate on the curved wall: as the film. Still
  missing: the Town Hall's cream front with its clock gable (the film's left), and The Swan as a cream rendered front
  with black lettering (the model draws a black shopfront). Both belong to T-054, merged for the next build. Also missing:
  the course's black-and-white kerb at the Swan, and its stop line and crossing studs (T-035 open).

## 6. Hedges and conifers (priority 2)

- **Hedges (T-014), a fair judgement:** a modest step, as the coordinator said. In T-014's sheet at 5,150 (2023 film
  beside), the clipped hedge on the left is still a uniform dark wall. The film's hedge is lighter on top, with sky light
  on its face. The bank hedge on the right is a smooth billowed mound with yellow-green mottle. The film's is untidy
  hawthorn in blossom with trees breaking through it. A dark crown card cuts across the bank's top there.
- **Glen Vine 5,920 L** (`v_5920.png`): the tall clipped hedge the 0.37.0 review found missing is now built (T-014
  corrected the survey row). One fault: a straight horizontal seam runs along the hedge's face at about a third of its
  height.
- How far from the films (ESTIMATED): the edges are in the right places and at the right heights (SEEN: the film check
  has hedge heights 91.7-99.5 % within class). The look is about half way. What is missing is variety within a run
  (species, gaps, trees breaking through), light on the top, and blossom and flowers in season. T-058 (round 2, in the next
  build) addresses grouped growth and tall hedges.
- **Conifers:** the broader form is right in direction. It is spoiled by the leaf-card cut (finding 3) and costs about
  +9 % leaf fill at 13,850 (section 2.3). The Ballacraine woodland was removed, but the wall was not added (finding 4).

## 7. Worn paint (T-041)

- SEEN in T-041's sheets: at Ballaugh Bridge (27,500) the centre line is nearly worn away and the edge line dull, as the
  2022 film shows. It reads worn, not dirty. At the Mountain (52,260) the lines stay crisp and white. Lap renders at
  Quarterbridge 1,962 and Signpost 58,885 agree: clean, as the films show them after the race-week repaint.
- The Mountain is not untouched: `paint_wear.csv` gives it 0.15, and the worn base map (grime, chips, cracks) is on every
  line lap-wide. The stretch wear is vertex colour on the paint's legacy shader. If the game ignored it, every stretch
  would wear like the base map alone: light, and the same everywhere. Bray Hill and Ballaugh would then be under-worn,
  and nothing would look dirty. Low risk.

## 8. Vertex colour (risk carried from 0.37.0)

- **Unchanged:** the JSONs are byte-identical to 0.37.0, so the load and shader risk (35 BLEND materials asking for
  `AlbedoMultiply`) is exactly as before. B1 still applies.
- **Raised a little:** more of the look now depends on vertex colour drawing. The hedges' cooler tint (`hedges_v2` leaf
  tint, written as vertex colour on `hedge`, an IBL STANDARD material) and the paint's stretch wear both depend on it.
  If vertex colour is not drawn, the hedge tint fix is invisible, and so is the warm cast it fixes.
- **Not affected:** the far views. The far land, sea, coasts, masts and railway have no IBL JSON. They are on the legacy
  shader, which drew vertex colour in 0.19.2 (SEEN then).

## 9. Reliability

- Build log: one warning as in 0.37.0 (verge mesh overlaps itself at a tight bend), plus the new atlas-trim warning
  (finding 3, looks only). Pre-flight 0 problems; tests 499 passed (CHANGES). `rc=0`.
- Scene file: 16,218 instances (0.37.0: 16,190). Clip 40,000 m. Sea LODOut 163,640 m. Horizon LODOut about 41,168 m.
  The LOD lint passed. Collision 1,437,445 triangles in 3,176 objects (0.37.0 1,425,076 / 3,168); the cache is about
  87 MB.
- Export: 21,072 meshes and 17.21 M triangles (0.37.0: 21,040 and 17.19 M). Same size, same length of export.
- Textures 2,072.5 MB in 643 files, within 3 GB.
- Nothing found that could stop the track loading or the export running.

## 10. The 0.37.0 review's findings

| 0.37.0 finding or plan item | Now |
| --- | --- |
| 1 Vertex colour unproven; B1 test | **Open**, unchanged |
| 2 Boards and barriers across the mouths | **Mostly closed** (section 3); HONDA fence at Ballacraine open |
| 3 Braddan Road wall join | Reported closed by T-055; not re-rendered here |
| 4 Pale side-road asphalt | **Closed at Quarterbridge** from the seat (`qb_1962.png`: the mouths ahead match the course) |
| 5 Kirk Braddan signs past the line | Moved to 2,767 L and 2,769 R in data (T-055); not re-rendered |
| 6 Slim dark conifers; Ballacraine woodland | **Partly closed**: broader, but cut by the card box; woodland gone, **wall missing** |
| 7 Near moor orange; cyan sea | **Partly closed**: verges green; the open moor at Kate's still orange; the sea darker in data, still light offline |
| 8 Plant guard cuts solid meshes | **Closed** (SEEN: only card kinds in the log's list) |
| Plan 13 Stale survey rows | 2,620 R and 12,240 L corrected; six new stale rows (section 3) |

## 11. The delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a steady 60 fps (120 the aim)
on the Sim Centre's RTX 3080 rigs at 5,760 x 1,080. The areas below are ranked by how far each holds the course back.
Chris's order decides ties: junctions, then trackside foliage, then the Mountain's far views, then the rest.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Nothing since 0.36.0 has been seen in the game** | Two builds of junctions, trees, far views and vertex colour unexported; the look depends on vertex colour, unproven | 8 |
| 2 | **Frame rate unmeasured, and the far view adds draw calls in the towns** | +168 objects at Quarterbridge, +185 at Ramsey; leaf fill +9 % at 13,850; no run since 0.36.0 | 2 |
| 3 | **Junctions: the last details that make them real** | Ballacraine HONDA fence and approach wall; Parliament Square fronts and course paint; Signpost blocks and fence; black-and-white kerbs; the Nook and Governor's still to do | 3, 5 |
| 4 | **Hedges** | Uniform faces, yellow mottle, no blossom or trees breaking through; seam at Glen Vine | 6 |
| 5 | **Tree forms** | Conifers cut by the old card box; fill up at Glen Helen | 1, 2.3 |
| 6 | **Mountain far views: colour** | Sea too light and too wide offline; far coast white; open moor orange at Kate's; hill yellow at Windy Corner | 4 |
| 7 | **Checks that mislead** | Six stale race-day rows; the film check does not read `mouth_fixes`; the 2023 film's stations 40-50 m late at Ballacraine | 3 |
| 8 | **Banks, cuttings, wall ends** (from 0.36.0) | Laurel Bank cutting, hillside boxes, square wall ends (T-007) | 0.37.0 review |

### Plan

Size S is under half a day; M is one to two days. Each item is one task.

| # | Lane | Item | What to do | Done when | Size | Owner needed |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | platform | **Vertex colour test** (B1) | Material Editor in the installed 0.36.0: one STANDARD and one BLEND material to `AlbedoMultiply` | No stall; colours show | S | **Chris** |
| 2 | platform | **Export and drive 0.38.0 with an fps A/B** | Export, install, drive with `far_view` on; then `layout_only.py` with it off; capture 1.5-2.5 and 37.5-40.5 km both ways | Cost of the far view in fps; findings section | S | **Chris** |
| 3 | far | **T-059: course ground beyond 13 km** | LODOut on all `Terrain` pieces (safe: none collides), plus a coarse fill of the far land's hole drawn from 13 km | Worst view within 30,000 triangles and 30 objects of 0.37.0; no hole in the far renders at Windy Corner, Creg-ny-Baa and Bray Hill | M | no |
| 4 | edge | **Conifer card box** | Re-run `tools/atlas_trim.py` on the 0.38.0 textures; rebuild | No atlas-trim warning; render 5,920 L shows round-edged cypresses | S | no |
| 5 | edge | **Ballacraine approach wall** | 1 m rubble wall with a grass top, 12,150-12,225 L, in the survey rows; open field behind | Render 12,195 beside 2022 753.5 s; film check 12,210 L agrees | S | no |
| 6 | edge | **Conifer fill at Glen Helen** | Section build 13.0-14.5 km with `conifer_form` off and on; if it is the cause, trim card count or size there | 13,850 back to 0.37.0's 12.96 screens, or the cost accepted on Chris's run | S | no |
| 7 | objects | **Ballacraine HONDA fence** | Make room along the hotel front (12,279-12,312 L) for the air fence | Render 12,280 beside 2023 250.3 s | S | no |
| 8 | platform | **Film check reads `mouth_fixes`; stale rows** | T-004: read the fixes; mark 1,970 R, 1,980 L/R, 12,270 R, 58,890 L as superseded; note the 2023 offset at Ballacraine | Like-for-like regressions back to the known ones | S | no |
| 9 | road | **Black-and-white kerbs at junctions** | Signpost's right kerb and Parliament Square at the Swan, as the 2023 film; plus T-035's course stop line and studs | Renders 58,885 and 38,140 beside the 2023 frames | S | no |
| 10 | objects | **Signpost race blocks** | Shield blocks back to the fence; the fence as boards, not a smooth wall | Render 58,885 beside 2023 1,209.8 s | S | no |
| 11 | edge | **Hedges round 3** (after T-058 is seen) | Light on hedge tops; trees and thorn breaking through; blossom in season; fix the Glen Vine seam and the dark card at 5,150 R | Sheets at the 10 T-014 places beside the films | M | no |
| 12 | far | **Sea and far coast** (after Chris's drive) | If the game shows a light, wide sea: darker `sea_rgb` and more haze on the far coast | Chris's word on Creg-ny-Baa and Windy Corner | S | **Chris** (look) |
| 13 | far | **Open moor colour near Kate's and the Windy Corner hill** | Less warm in `moor_measured` for open moor 50-500 m; the hill toward olive-brown | Renders 54,200 and 52,212 beside the 2023 frames | S | no |
| 14 | objects | **Parliament Square fronts** (T-054, built next) | Check the Town Hall's clock gable and the Swan's cream front | Render 38,140 beside 2023 775.7 s | S | no |

**Order:** 1 and 2 first: they need Chris, and nothing else changes the picture as much. Item 3 is the frame-rate fix
whatever the run shows. Items 4 and 5 are small fixes for the next lap build, alongside T-054 and T-058. Items 6-10 are the
next junction and foliage steps. Items 11-14 follow Chris's drive.
