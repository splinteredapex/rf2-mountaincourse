# Road surface review, v16s, against the onboard films (12 Dec 2026)

Scope: the tarmac (colour, grain, variation), road age (covers, gullies, patches, seals, rubber), the road edge,
how the paint sits on the surface, and the physical surface (profile, bumps, grip). The paint layout and the
driving line are reviewed elsewhere and are protected (`docs/reviews/road-paint-review.md`, CLAUDE.md).
Read-only review; this file is the only change. No game launched, no renders made (none was needed to prove
a point: the numbers below and the existing sheets and in-game stills did it).

**Marking.** SEEN = read from a film frame or an in-game still (film, time, station given). ESTIMATED = rule,
model or judgement. F23 = the 2023 onboard lap (`out/film_check/v16s` sheets; frames private, described
only). F25 = Harrison 2025 (`docs/film-2025-harrison.md`). F26 = the 2026 explainer with drone shots
(`docs/film-2026-explained.md`). F17 = notes from 2017 in `docs/film-2023-2017.md`. In-game evidence is the
v16q drive (`out/capture/drive_20261211_2129_*`, 11 Dec): **nobody has seen v16r or v16s in the game yet.**
Still stations below are approximate (lap distance minus 160 m, as in `run-v16q-captures.md`; about 50 m).

## 0. What Chris actually rated

- Run 11 (8 Dec): "The flow of the track is very good. The road paint is exceptionally good." The same run:
  "everything is very green, **the tarmac most of all**", and "bumps far too sharp".
- v16q (11 Dec): "tarmac grain repeats very quickly"; "road lightly bumpy from Glen Helen onwards".
- `config/materials.yaml` `two_stage_keep`: "the driver rates the paint and road edge".

So the praise is for the **line, the road shape and the paint** (and the edge). The tarmac's look has been
criticised twice and has already been changed with reasons (neutral-cool colour 11 Dec, wear overlay and even
grain v16r). Road age (patches, seals, rubber) was added on 8 Dec and has never been rated by Chris. Changing
road age needs a reason in the findings (this file gives them); it does not touch what he praised.

## 1. The evidence problem first: the offline renders do not show the game's road

| | Value | Source |
| --- | --- | --- |
| In-game road material | `L2IBLROAD` (PBR) for all seven tarmacs; albedo `smc_*_Albr` = material colour, e.g. road_asphalt sRGB 91, 93, 96 (linear about 0.105) | `out/backup/build_lap_v16s/materials/road_asphalt.json`, `pipeline/materials_json.py` `grain_maps` |
| What the offline renderer draws | the legacy two-stage maps: `b_road_asphalt` mean sRGB 183, 186, 193 x grain 0.5 x 2 = albedo about 0.47 linear | `tools/render_offline_blender.py` lines 68-95; measured on the v16s DDS |
| Road in v16s offline renders (31 places) | median sRGB about 175, 180, 190, blue highest, almost no tone change along the lap | measured on `out/film_check/v16s/sheet_*.jpg` |
| Road in the game (v16q stills, sunlit, clean samples) | Kirk Michael `c013_006` (about 22,840 m) 101, 112, 115; Crosby `c006_018` (about 5,200 m) 88, 101, 101; Sulby shade `c016_007` dark blue-grey | SEEN, measured |
| Road in the films | F26 drone: Kirk Michael 120, 130, 128; Ballaugh 124, 131, 129; Mountain old surface 152-166; fresh Gooseneck 96, 104, 107. F23 onboard (GoPro exposure) about 140-150, neutral | SEEN (`film-2026-explained.md` 2.1; sheets) |

The offline renderer draws our road with about 4.5 times the game's linear albedo. Two results:

1. **"The road renders paler than the films" (review-v16s, delta item 4) comes from the renderer, not the
   build.** In the game (v16q) the road is mid grey and neutral-cool. It sits in the film's range, perhaps a
   touch darker than the drone samples. The game is right; the render is wrong.
2. **The offline renders make every dark mark look too strong.** A seal at sRGB 14 on a road at about 182
   is near black on white. In the game the same seal sits on a road at about 91 to 115 on screen.

**Are the marks visible in the game at all?** In the v16q stills, braking rubber does not show in three rule
zones I checked: Bray Hill `c004_025` (about 732 m, zone 705-860), Quarterbridge approach `c005_003`
(about 1,716 m, zone 1,690-1,945) and Braddan `c005_017` (about 2,552 m, zone 2,470-2,630). Those stills show
plain grey tarmac (SEEN). The capture review also wrote "one even tarmac, no patches, joins or wheel tracks".
But a rule patch **does** show at Kirk Michael `c013_008` (about 22,967 m): a dark rectangle in the right lane
by the zebra (SEEN). Rubber is the only road-age texture drawn as an alpha-tested cut-out (`kind: cutout`,
Alpha_Reference 191). Patches, seals and covers are opaque. ESTIMATED cause: alpha-tested streaks thin out
in their mipmaps and vanish beyond a few metres, a known effect of alpha testing. So the tyre-mark pairs in
review-v16s may exist **only in the offline renders**. Patches and seals do draw in the game.

## 2. Base tarmac

| Aspect | What we draw and how | What the films show | Verdict |
| --- | --- | --- | --- |
| Hue | Neutral-cool greys, blue a little above red (`config/materials.yaml` 197-203), PBR albedo marked sRGB | Dry tarmac is neutral to slightly cool and never green (F26 2.1, nine drone samples, SEEN). Warm only in a warm grade | **Strength.** The green road is fixed (v16q stills, SEEN) |
| Brightness | One level for the whole lap: road_asphalt 91, worn 77, shaded 84, rubbered 86, highgrip 96 (sRGB albedo) | Old surface in sun is pale, lighter than the grass beside it (F26: 1.2 to 2.9 times grass luminance). Villages paler still, "almost concrete-grey" (F23 notes). Fresh surface near black (below) | Right on average (in game, SEEN at 2 places). **Weakness:** one tone where the real lap swings from near-black to pale |
| Grain | `tarmac_grain` procedural, 2 m tile, 2048 px (1 mm per pixel), chips about 10 mm, nothing coarser than 15 cm (v16r); grain std 0.29 | Aggregate 6-10 mm with scattered paler stones (F26 start straight). Old surface dressing breaking up into smooth binder islands 0.2-1 m at Sulby Bridge (F26 f_0063) | Near view credible: coarse chip asphalt in the v16q stills (SEEN, `c013_006`, `c016_007`). Chris's "repeats quickly" complaint was answered in v16r but **not yet seen in the game** |
| 512 m wear macro (overlay) | Wheel tracks 7 % darker and smoother, edges 12 % darker, a ragged margin, resurfacing runs of 40-200 m at 0.9-1.08 tone with dark transverse joints, a faint centre joint on 35 % of runs. In the game since v16r as `OVERLAYMAP` (mean 127, std 8.7: subtle) | Wheel tracks "a little darker and smoother" (F23, SEEN). Open road in sun: **a pale dusty band 0.3 m wide at each edge** (F23 notes, SEEN). Under trees: darker, moss at the edges (F23) | Wheel tracks right. **Edge darkening is backwards for sunlit open road** (right only under trees). The dust-at-edges map exists (`smc_road_Rdt`) but `ROADDETAILSMAP` is off. Overlay not yet seen in game |
| Old vs new surfacing | `data/road_resurfaced.csv` (11 rows, dated from news reports) changes **only the density of road-age items**, not the tarmac colour. All 2025 states draw the same grey | **Fresh, near-black, fine surface with crisp lines** (SEEN): Ballacraine exit (F23 about 250-260 s, about 12.3 km); Ramsey Hairpin to Waterworks (F23 803-834 s; sheet 08 Hairpin 811 s: a clearly dark road); Windy Corner (F23 1078 s, sheet 10: dark grey, crisp hatching); Brandish (F23 1173-1190 s); Gooseneck fresh (F26 f_0355); Glen Helen 15,470-15,680 near black (F25 4:33-4:37). **Old and pale**: the Mountain, villages, 33rd to Kate's (F25 14:57-15:25, coarse, lines worn). Creg Willey's Hill in 2025: even mid grey, not visibly fresh (F25 4:42-4:48) | **The biggest visual gap in the surface.** The films' strongest road story is the age contrast between runs. We draw none of it. Our CSV marks Creg Willey's "fresh", which the 2025 film does not confirm, and misses five seen fresh runs |
| Shade | `tarmac_shaded`/`bshade` about 7 sRGB darker; tree shadow hulls cast real shade | Under trees the road reads two stops darker and bluish; hard sun patches 5-6 times the shade (F26 f_0255; F23 Laurel Bank 285 s, Glen Helen 318 s) | Material right. The look under trees is lighting and shadow, not surface (in game: dark blue-grey at Sulby, SEEN) |
| Far view | The grain averages out to flat grey by mip; the macro carries 40-200 m runs | Far road reads as an even band. Fresh runs show as darker blocks well ahead (Windy Corner 1078 s) | OK. Tone blocks from real resurfacing would add the only far-field cue the films have |
| Wet | `WETEFFECTS` on; a wet mask (`smc_road_Bwm`, wetter at the edges); puddle map written but its slot is off | No wet film reviewed | **Not tested.** Needs a rain session |

## 3. Road age

v16s `road_age_items.csv`: **2,048 items, 0 from a film.** The basis column says "rule (not matched to the real
road)", "rule, weighted for a ... 2025 surface" or "AI speed model".

| Item | Count | Rule | What the films show (SEEN unless marked) | Verdict |
| --- | --- | --- | --- | --- |
| Gullies | 904 | Both kerbs every 25-45 m in villages; one side every 90-180 m in the country | Not counted in any film. Plausible in villages | Villages fine (ESTIMATED). **On the open Mountain there are no kerbs to drain into**, yet the build puts 4 gullies at the Verandah, 3 at Guthrie's and 4 at the Bungalow (ESTIMATED wrong) |
| Covers | 342 (manholes, round, valve) | Every 35-70 m in villages, 300-700 m in the country | Not counted | Villages fine. Manholes on the open moor (Verandah, Guthrie's, Bungalow) are unlikely (ESTIMATED) |
| Patches and trenches | 184 patches, 57 trenches, 43 cross trenches | 7 per km in villages, 3 in the country; half "old"; 70 % with an overband | Patches, trench repairs and sealed joints **in villages and Glencrutchery Road** (F23 notes; F17 "more patches in Kirk Michael, Ramsey and Glencrutchery Road"); crazed patching at Quarterbridge (F26 f_0217) and Parliament Square (F26 f_0320; F25 10:33 low confidence); a sealed repair at St Ninian's about 510 m (F25 0:24.5); patch strips at 25.7 km and a dark mid-road patch at 27.0 km (2016 film, low confidence). **None in the frames at the Verandah (990 s) or Glen Helen (318 s)** | Right kind, right in villages, **too many in the country and on the Mountain**. In the game a new patch (sRGB 51) on a road of 91 is a hard dark box (SEEN Kirk Michael `c013_008`) |
| Crack seals | 354 | 6 per km lap-wide, meandering | "Black sealing lines along joints" in villages and Glencrutchery Road (F23); a sealed centre joint at Milntown (F26 f_0104). Elsewhere none noted. **Plain tarmac where the build has a seal**: Bray Hill 830 (29 s), Glen Helen 2 15,300 (322 s), Kirk Michael 22,860 (478 s), Ballaugh Bridge 27,510 (565 s) | **The weakest item.** It looks like a black pen line (sRGB 14). It is lap-wide, and it lies on fresh runs too (7 between the Hairpin and Waterworks, 3 at Brandish) |
| Joint seals | 82 | 1.2 per km off the centre | Crosby and Milntown centre joints (F26 f_0059, f_0104) | Fine at this density (ESTIMATED) |
| Braking rubber | 82 zones | Where the AI speed model slows 30 km/h or more; 2-3 car lines with two wheels each, on the outside; alpha-tested | Dark arcs on the line, **each a tyre wide** (bikes), at slow corners: Quarterbridge (F26 f_0021, f_0160), Union Mills (f_0068), Cruickshank's (f_0132), Sulby Bridge (f_0467); streaks on the start straight toward the pit wall (f_0023); a dark, blotchy landing at Ballaugh (f_0174, f_0258). **None in the frames** at Guthrie's (904 s), the Bungalow (1025 s), Windy Corner (1078 s), Creg-ny-Baa (1143 s), Hillberry (1186 s) or Bray Hill (29 s) | Only about 4 of 82 zones match a film (Quarterbridge, Union Mills, Sulby Bridge, Cruickshank's). Paired car-wheel streaks are the wrong shape for a bike course. Two seen places have no zone (start straight, Ballaugh landing). In the game rubber was not seen in v16q (section 1) |

**Look against the road (ESTIMATED until seen in the game).** The road-age objects use the legacy bump shader,
while the road is PBR. Their colours were set against the old two-stage road (patch new 0.20, old 0.29, seal
0.055 linear-ish). On the PBR road their brightness relation to the tarmac has never been checked. That is
the likeliest reason a rule patch reads as "a painted box" (review-v16r 3.4, review-v16s 7).

## 4. Edges

| Aspect | What we draw | Films | Verdict |
| --- | --- | --- | --- |
| Tarmac to verge | A crisp straight join; the macro adds a 10 cm darker, ragged margin | Country: grass and hedge foot meet the tarmac directly. The edge is uneven, often a pale dusty band (F23 notes). Mountain: grass verge to the tarmac edge, with the edge line 0.2-0.3 m inside it (F23 width notes; F25 "nothing stands at the road edge") | Acceptable. In game a clean line (SEEN `c016_007`, `c010_008`). Missing: the pale band in the sun and the uneven, grass-over edge |
| Village kerbs and pavements | 0.12 m kerb, 2 m pavement, pale concrete-grey kerb (150, 148, 140); pavement tarmac 104 | Kerbs with footpaths through villages (F23 Glen Vine 143-158 s, Kirk Michael 483-501 s, Ramsey 750-771 s) | **Strength** where the pavement is real. Where the film has none, the pavement is wrong: Rhencullen 24,500 (509 s) shows a timber fence and verge where the build has a pavement and wall. That is the scenery corridor, review-v16s item 4 |
| Painted black-white kerbs | From the paint survey (9.9 km seen) | Gooseneck (861 s), Parliament Square (776 s), Quarry Bends, Doran's, Hairpin outside (811 s) | **Strength** (Gooseneck render matches the frame, sheet 08) |
| Gutters | No gutter channel or grime line at village kerbs | Not looked for in any film | Open, ESTIMATED low value |
| Road width at the edge | 7.3 m almost everywhere | Mountain about 6.7 m of tarmac; Glencrutchery Road 11-12 m (F23 width table) | **Chris to decide** (already in the findings, 11 Dec). Not a surface change |

## 5. Paint on the surface (layout not judged)

- `b_line_white` is clipped at 255 in every texel: white 196 divided by 0.5 grain, the x2 kept for paint.
  `b_line_yellow` is clipped in R and G. So the paint draws as pure, even white with grain only; its 16 m
  macro variation (var 0.08) is lost. In the game the lines are bright and clean (SEEN, v16q stills).
- Films: lines bright, crisp, complete (F25 2h; F23 Glen Helen 318 s, Laurel Bank 285 s). On the Mountain
  they are **worn grey in the wheel tracks** (F23 notes) and on 33rd to Kate's "worn but complete" (F25).
- Verdict: **keep.** It sits well and Chris rates it. The only gap is wheel-track wear on the Mountain's old
  surface. Since the base is clipped, that wear would need its own wear map, not a colour change.
- Paint grip: Dry 0.92, Wet 0.55 (installed TDF). Plausible for thermoplastic in the wet (ESTIMATED).

## 6. Physical surface (not visual)

| Part | What is built | Status |
| --- | --- | --- |
| Long profile | `data/road_profile.csv`: 30,310 rows at 2 m, fused logged drives (mostly 3-4 passes), smoothed 8 m then 6 m, `max_vertical_g` 1.0 | Wavelengths under about 10 m are gone from the mesh by design; everything finer is physics roughness |
| Events | Crests, compressions, bumps from film commentary, each capped by `peak_g` at the car's speed (`road_events_built.csv`); `event_g_scale` 1.0 | Run 11 "bumps far too sharp" led to the peak-g shaping. Not felt since v16q |
| Fine roughness | TDF `RoadBumpAmp` 0.002 m on every tarmac; `tarmac_bumpy`/`bshade` **0.012 m at 4 m** (6 times) on 7.9 km, severity 2 and up since v16r (was 10.3 km); worn 0.006 at 6 m | v16q "lightly bumpy from Glen Helen" fixed in v16r by dropping severity-1 rows. **Not yet driven.** The 2 to 12 mm step at each bumpy boundary has no ramp (ESTIMATED to feel abrupt) |
| Grip | Road stock 1.00/0.84; worn 0.97/0.74 (7 objects); rubbered 1.02/0.80 (68 objects, the AI-model zones); highgrip 1.06/0.92; shaded wet 0.72 | Near stock, small steps. Rubbered grip sits on rule zones the films do not show; it should follow the marks |
| Visual cue for bumps | The `bumpy` macro adds rectangular repairs | Ginger Hall to Ramsey looks patched as well as feeling bumpy. Reasonable (ESTIMATED) |

**Needs Chris's drive** (cannot be measured here): whether the bumpy stretches (13th Milestone approach,
Ginger Hall to Ramsey, May Hill, Waterworks, Whitegates, Creg to Cronk-ny-Mona) feel right after v16r;
whether the entry into a bumpy stretch is a jolt; whether "too smooth now?" (v16r CHANGES item 4) is true from
Laurel Bank to the 13th.

## 7. Strengths and weaknesses

**Strengths**
1. Hue and average brightness in the game match the films: neutral-cool grey, never green (SEEN, v16q stills
   against F26 drone samples).
2. Grain at the right scale (6-10 mm chip), credible close up in the game (SEEN).
3. Paint bright and crisp on the tarmac, the painted kerbs and double yellows sit well (SEEN in game and sheets).
4. Village kerbs and pavements and the wheel-track darkening agree with the films.
5. Physical model is principled: logged profile, events capped by g, bumpiness only where sources agree.

**Weaknesses**
1. One tarmac tone for 60 km: the fresh near-black runs and the pale old surface the films show are not drawn.
2. Road age is 100 % rule and lap-uniform. Crack seals and country patches stand where films show clean road;
   gullies and manholes stand on the open Mountain.
3. Rubber is a car's paired skid marks from the AI speed model, matching about 4 of 82 zones. In the game it
   may not draw at all (v16q). Seen rubber (start straight, Ballaugh landing) is missing.
4. Dark marks were never tuned against the PBR road: a new patch reads as a hard dark box in the game.
5. Edges: darker where the films show a pale dusty band in the sun; the uneven, grass-over edge is not drawn.
6. The evidence tool misleads: offline renders draw the road about 4.5 times too bright and exaggerate every mark.

## 8. Ranked changes

| # | What | Why (evidence) | Risk to what Chris liked | His in-game judgement first? |
| --- | --- | --- | --- | --- |
| 1 | **Offline renderer: draw road materials from their PBR albedo** (`smc_*_Albr`, sRGB) when `materials.json` marks them `pbr: L2IBLROAD`; same for road-age contrast | Section 1: renders at sRGB about 180 against in-game 100-115; every film check misreads the road and over-states the marks | None (tool only, the build is unchanged) | No |
| 2 | **Look at the road marks in v16s in the game**: stills at Bray Hill 830, Quarterbridge 1,900, Glen Helen 15,300, Kirk Michael 22,960, Ballaugh 27,510, Guthrie's 43,010, Bungalow 49,490 | Decides whether rubber draws at all (v16q: not seen), and how loud seals and patches are on the PBR road | None | **It is the judgement** (one lap with captures) |
| 3 | **Crack seals and country patches down to what the films show**: `cracks_per_km` 6 -> 0 outside villages and `worn`/`patched` stretches (about 1-2 per km there); `patches_per_km_rural` 3 -> about 0.5; none on seen fresh runs; seal tone from 0.055 to about 0.12-0.15 linear (dark, not black), glossy | Section 3: four film places with a seal where the frame shows plain tarmac; the films place seals and patches in villages and Glencrutchery Road | Low: road age was never rated; paint, line and tarmac untouched | No for the density (film-backed); yes for the tone |
| 4 | **Rubber to the films**: keep zones only where a film shows rubber (Quarterbridge, Union Mills, Cruickshank's, Sulby Bridge; add start straight and Ballaugh landing); one or two bike-width arcs on the line, lower contrast; opaque blended, not alpha-tested (or alpha-to-coverage) so it survives mipmaps; `tarmac_rubbered` grip only on those zones | Section 3: 78 of 82 zones have no film support, and five film frames at fast Mountain corners show none; in-game visibility unproven | Low (marks likely invisible in v16q anyway). Removing rubbered grip from 64 zones is a 2 % dry change: say it in CHANGES | Yes for the look (after 2); no for removing the Mountain zones |
| 5 | **No gullies or manholes where there is no kerb** (the open Mountain 41-55.4 km and other unkerbed country) | Section 3: drainage on the Mountain is by verge and ditch; frames at the Verandah, Guthrie's and the Bungalow show none (ESTIMATED from absence) | None | No |
| 6 | **Fresh against old surfacing as colour**: a data file of film-seen resurfacing runs (fresh: Ballacraine exit, Glen Helen 15,470-15,680, Hairpin to Waterworks, Gooseneck, Windy Corner, Brandish; worn and pale: 33rd to Kate's; extents to be traced on the films) driving a `tarmac_fresh` (sRGB about 60-70, fine grain, no age items) and a paler old tone, with a sealed transverse joint at each end. Correct `road_resurfaced.csv` (Creg Willey's not visibly fresh in F25) | Section 2: the strongest surface variation in every film; also gives the far view its only road cue | **Medium**: it changes the tarmac the driver has accepted since the green fix. Grip unchanged | **Yes**: A/B on one stretch (Hairpin to Waterworks) before the lap |
| 7 | **Sunlit edges pale, shaded edges dark**: flip the macro's edge grime for the non-shaded tarmacs (a pale 0.3 m dust band), or prove and switch on `ROADDETAILSMAP` (its R channel is the dust band) | Section 2 and 4: F23 notes a pale dusty band on open road in sun; moss and dark edges only under trees | Low to medium: the edge is in `two_stage_keep` as rated | Yes (the overlay and details slots are unproven in the game) |
| 8 | **Confirm the v16r wear overlay in the game** (the CHANGES item): wheel tracks, joints and runs visible, grain no longer repeating | Chris's v16q complaint; never seen | None | Yes (part of the next drive) |
| 9 | **Physics, after the drive only**: ramp BumpAmp over 30-50 m into and out of `tarmac_bumpy` if the entry jolts; revisit severity 1 if the road from Laurel Bank feels too smooth | Section 6; v16r CHANGES item 4 | Touches feel: only on his word | **Yes** |
| 10 | Paint wear in the Mountain wheel tracks (a wear map, since the base is clipped) | F23 notes; F25 33rd to Kate's | Touches protected paint | Yes, and only if he asks |

## 9. Keep as is

- Paint layout, colours and brightness (the continuous paint survey; Chris: "exceptionally good").
- The driving line, the road mesh, the logged profile and the event shaping; road width until Chris decides.
- Tarmac hue (neutral-cool) and average brightness on the PBR road; the grain scale and chip size.
- The L2IBLROAD road shader for all seven tarmacs; Real Road effects on.
- Village kerbs and pavements where the films show them; black-and-white painted kerbs from the survey.
- Grip values on the main road, paint and kerbs (near stock; no evidence against them).
- The 33rd to Kate's "worn" stretch (F25 agrees) and the village "patched" weighting (F23 and F17 agree).

## Summary to relay

- **Strengths:** in the game the tarmac is the right neutral-cool grey (the green road is gone, SEEN), at a
  believable brightness and chip size, and the paint sits on it crisp and bright as in the films. The
  physical model (logged profile, g-capped events, bumpy only where sources agree) is sound but undriven
  since v16q.
- **Weaknesses:** (1) the whole lap is one tarmac tone, while the films' most visible surface feature is
  fresh near-black runs (Ballacraine exit, Glen Helen, Hairpin to Waterworks, Gooseneck, Windy Corner,
  Brandish) against pale old surface; (2) all 2,048 road-age items are by rule. Crack seals and country
  patches stand where frames show clean road, gullies and manholes stand on the open Mountain, and the rubber
  is paired car skid marks from the AI model that match a film at only about 4 of 82 zones; (3) the offline
  renders draw the road about 4.5 times too bright, so "the road is paler than the films" in review-v16s is
  a render artefact, and in the game the rubber did not even show in v16q (a rule patch did).
- **Recommended:** fix the renderer (tool only); Chris looks at the marks in v16s; cut crack seals and country
  patches to the villages the films show; rubber only where filmed, as bike-width lines; no gullies without
  kerbs; then, with Chris's A/B, draw the film-seen fresh resurfacing as a darker tarmac. Paint, line, hue,
  grain and grip stay.
