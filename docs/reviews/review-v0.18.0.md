# Review of full-lap 0.18.0 (13 Dec 2026)

Written 13 Dec 2026, late afternoon, by a review session (Opus; read-only; this file is its only repo output). Nothing
was built, exported or installed; ModDev and rFactor 2 were not opened. Follows `review-v16w.md`. 0.17.0 (was v16x) was
never reviewed, so this covers both: the height lag fix, the Gooseneck rebuild, Signpost and Moor v3 (0.17.0), and the
far-hedge removal, Mountain walls and verge, village window depth, CC0 phase 2, Gooseneck pass 3, Windy Corner and
Creg-ny-Baa placing (0.18.0). **Not driven. Nothing since v12 has a measured load time or frame rate (review-v16w); the last
Windows run is Run 14 (v14, 8 Dec).** Chris drives 0.18.0 at 20:00.

Read: `CLAUDE.md`, `docs/handoff.md` (top), `build/lap/CHANGES.md`, `out/logs/CHANGES_v0.17.0.md`,
`out/logs/build_v0.18.0.log`, `film_check_v0.18.0.log`, `export_v0.18.0.log`, `install_v0.18.0.log`,
`docs/reviews/review-v16w.md`, the installed-copy layout `out/SnaefellMountain/` (`.scn`, 48 material JSONs, `MAPs`,
`GMTs`), `build/lap/draw_budget.csv`, `objects.csv`, `textures/`, `materials.json`, `crowd_spots.csv`,
`crowd_edge_check.csv`, `landmarks.csv`, `buildings.csv`, `dressing_items.csv`, `life_items.csv` against
`out/backup/build_lap_v16w/` and `build_lap_v0.17.0/`, `out/film_check/v0.18.0/*`, `config/materials.yaml` (moor,
village depth), `config/course.yaml` (Gooseneck ground, far hedges), `config/crowds.yaml` (closed zones),
`tools/film_survey.py` (Alignment), `tools/film_check.py` (frame lookup), `data/film_anchors.csv`,
`work/video_2023/anchors.csv`, `work/video_2023/survey/place.csv`.

Words: **SEEN** = read in a file, log, mesh, texture, render or film frame; **COMPUTED** = worked out here with
throw-away scripts (session scratchpad, not in the repo); **ESTIMATED** = my judgement. Stations are metres along the lap.

Sources credited: the 2023 onboard lap (`work/video_2023/survey/frames/`: s_23400, s_23460, s_36200, s_40880, s_40960,
s_41020, s_47500, s_52120, s_52200, s_55360, s_55420, s_55460; looked at and measured here, never copied); the survey
rows from it and the Harrison 2025 onboard (`data/roadside_survey.csv`, `data/raceday_survey.csv`); OpenStreetMap (ODbL)
and Microsoft ML footprints via `build/lap/buildings.csv`; Geograph and Commons photographs as listed in
`landmarks.csv` for Creg-ny-Baa; Poly Haven and ambientCG (CC0) per `assets/cc0/CREDITS.md`. Renders: the six in
`out/renders/v0.18.0/`, ten in `out/renders/v0.17.0/`, and seven made here in `out/review_v0.18.0/` (40,960, 41,020,
55,300, 55,327, 55,360, 23,528; not for committing: some carry hoarding boards).

Limits: the offline renderer (`docs/offline-render.md`) is a 20 mm (84 degrees wide) rectilinear camera at 1.15 m; its
grade was fitted on lowland captures on legacy shaders and it draws paint too bright. It does not draw IBL lighting, fog,
mipmaps, pop-in, frame rate or load time. The 2023 film is an ultra-wide, curved-horizon camera about 2 m up behind
the rider (see 5).

## 1. Summary, most important first

1. **Nothing found that should stop the track loading** (SEEN, COMPUTED). 12,371 instances, longest name 31, no
   duplicates; 12,555 `MeshFile` references, every GMT present (26 extra are the `Mist_*` shells for the variant); 184
   two-level pairs (Walls and Hedges; MoorCover is single-level since Moor v3) and the export lint passed ("184 LOD1
   levels", no "LOD RANGES WRONG"); export exit 0, preflight clean, "No geometry issues found" on every pass. **Every
   texture named anywhere exists**: the 320 DDS names inside the GMTs and the 301 texture slots of the 48 material JSONs
   (the empty slots are the stock raindrop, planar and blurred-reflection stages, as in every build since v16a). The new
   `n_bld_window` (1024 x 512) and `n_bld_door` (1024 x 1024) are DXT1 with full mip chains, in `Assets/MAPs`, and
   named by `bld_window.json` and `bld_door.json`; the six new CC0 maps (`d_/n_whitewash`, `d_/n_yard`) likewise.
2. **The 2023 film frames on disk are named by the old placement, not by station; this is the Creg-ny-Baa "30-40 m"**
   (COMPUTED). `work/video_2023/survey/frames/s_NNNNN.jpg` are labelled by `place.csv` (hand anchors and the AI's speed),
   but the checked alignment (`data/film_anchors.csv` via `film_survey.Alignment`, which the survey data and
   `film_check.py` use) puts the bike elsewhere: lap-wide the label is off by **median 32 m, 90th percentile 99 m, worst
   216 m**. s_55360 is really 55,327 (33 m); s_55420 is 55,398; **s_23400 is 23,528 (128 m)**; s_60640 is 60,549.
   Rendered at the true stations, Creg-ny-Baa and Kirk Michael match the film in order and kind. The film's lens is
   also much wider than the renderer's (the pub spans about 5 % of the film frame against 9.4 % of the render from
   the same place), which accounts for the rest of the "further off". **The placing is right; the comparison was
   wrong.** Fix: look frames up through the alignment (section 5).
3. **The Mountain is still predicted yellow, and the verge fix barely moved** (COMPUTED). At 47,500 the moor slope
   renders saturation 0.43 against the film's 0.25, and at Windy Corner 0.39-0.47 against 0.22-0.28, luma 0.63 against
   0.50: the same as 0.17.0 (the albedo was deliberately left for Chris). The `moor_verge` change moved the verge strip
   from G/R 1.13, saturation 0.47 to **1.10, 0.45**; the film's verge is 0.97, 0.29. The `wall_moor` darkening did land
   (wall luma 0.42 to 0.32). The far dark clumps are gone from the skyline (Moor v3, MoorCover LODOut 64 m), but
   dark domes still stand to about 60 m on slopes the film shows smooth.
4. **Performance held or improved** (SEEN). Worst view at Full 1,214,095 triangles / 869 objects (2,000 m; 81 % / 72 %
   of budget; v16w 1,218,225 / 870). Mountain views fell from 618 k to 587 k (45-50 km) and 586 k to 551 k (50-55 km):
   alpha-tested `MoorCover` in those views fell from 39-45 k to 7-10 k triangles, the largest fps risk review-v16w named.
   Textures 600.3 MiB (629 MB decimal; 485 DDS, +6 files, 11 CC0 maps doubled to 1024; +12.8 MB on v16w): 59 % of
   the 1 GB budget. Lap 14.44 M triangles (-2.5 %), GMT folder 3.95 GB (-2.4 %), instances +576 (the 60 m moor cells).
   Warm load estimate unchanged at **about 16-20 s** (ESTIMATED; scaled from 11-12 s at 8.4 M in v12).
5. **The green slabs near crowns are mostly gone; one tall slab remains at Quarterbridge** (SEEN in renders). 1,905:
   the large flat green face left of the road in 0.17.0 is gone; a tall flat green plane at about 50-80 m ahead right of
   centre is in both builds (a far-hedge or crown card beyond the new 30 m limit, ESTIMATED). 36,200: no box above the
   trees; angular translucent crown planes remain in the canopy overhead.
6. **The Gooseneck exit hides the crowd behind a brown earth band** (SEEN in render 41,020). From 41,000 to the end of
   the ground-shape fade (41,040 + 25 m), a bare-soil face rises above the outside wall's top and only heads show; the
   film at 41,020 has the crowd standing full-height on a green bank top. At 40,960 the outside reads right (a low wall,
   one figure chest-up), but the four round bales at 40,969-40,973 L render as one angular olive slab.
7. **Windy Corner's sentry box is drawn as a 2.3 m timber hut** (SEEN in render 52,120 against s_52120). The film's
   box is about 1 m wide, upright and open-fronted with a seat; scaled from the bend sign beside it the model is about
   2.5 times too wide. Placing is right (52,145 L, sign beside it), and the closed outside shows open moor as the film.
8. **Creg-ny-Baa approach has two likely false or wrong objects** (SEEN in renders 55,300-55,360; ESTIMATED cause).
   A pebble-dash "outbuilding" at 55,373 L, 5.1 m off the road, 35 m2 (`buildings.csv`, styled by rule) shows as a long
   grey wall beside the road; the film shows nothing there but the open scaffold stand (probably the stand's own mapped
   footprint). The Heras panels at 55,342 L render as a solid grey sheet about 2.5 m high; the film has see-through mesh.
9. **Film coverage unchanged and 2 regressions, both explained** (SEEN). Edges agree 96.8 %, buildings present 92.1 %
   (v16w 92.3), 20 runs of 30 m or more that disagree (v16w 21); bare runs over 100 m with no edge 0. The two
   regressions (58,920-58,930 R) are the 0.18.0 Signpost fence and its seen boards against a film row calling the side
   "kerb, footway, verge": a conflict between two survey rows, not a build fault.
10. **Two crowd choices go against the 2023 film** (SEEN; Chris's race-day rule). Creg-ny-Baa right "heather perches"
    (292 people, film saw nobody on that side) and the left bank at 55,297-55,342 (from the 2025 film; the 2023 film shows
    a wire fence and grass). Both follow `spot_when_film_empty: 1.0` (Chris, 12 Dec, "race day crowds"); noted so the
    drive can judge them, not as faults.

## 2. Load and run risk

| Check | Result | Evidence |
| --- | --- | --- |
| Instance names | 12,371; max 31 characters; 0 duplicates | COMPUTED over the installed `.scn` |
| `MeshFile` | 12,555 unique, all present in `Assets/GMTs`; 26 unreferenced `Mist_*` | COMPUTED |
| Two-level pairs | 184 (Walls, Hedges); lint "184 LOD1 levels (13 lod1 OBJ files)" | export log line 45 |
| MoorCover | 797 single-level instances, LODOut about 64 m (was two-level to 375 m) | SEEN in `.scn` |
| Textures in GMTs | 320 names, 0 missing | COMPUTED (string scan of all 12,581 GMTs) |
| Textures in JSONs | 301 slots, 0 missing (45 empty stock slots on the road materials, as before) | COMPUTED |
| New maps | `n_bld_window` 1024x512 DXT1 11 mips; `n_bld_door`, `n_whitewash`, `n_yard` 1024 DXT1; `d_whitewash`, `d_yard` 1024 DXT5 | COMPUTED (DDS headers) |
| `bld_window`, `bld_door` | `L2IBLSTANDARD`, opaque (no blend or alpha flags), albedo/AO/metal-rough/normal all present | SEEN |
| Moor materials | `moor_verge`, `moor_bank` use the moor's own `b_scrub`/`d_moor`/`n_moor` (no new map); `b_moor_verge.dds` and `b_moor_bank.dds` are in MAPs but no longer referenced (harmless, 2 files) | COMPUTED |
| Export | exit 0, preflight, "No geometry issues found"; three stock-token notes as before | SEEN |
| Install | copied to ModDev, 7 ambient loops | SEEN |
| Closed zones | 3,357 people, 1,087 vehicles, 892 bike groups skipped; Windy outside closed (52,206 spot: 0 people) | SEEN, build log line 24 |
| Generator bug | `_moor_cover_v2` empty `rng.choice` on short sections at 40.6-41.0 km: no traceback in the log; the build completed | SEEN |

Nothing here is new risk. The only first-time thing in 0.18.0 is the window and door normal maps on IBL, a path the
other IBL scenery already uses. The first-ever in-game sight of IBL cut-outs and `L2IBLSTANDARDBLEND` mouths (v16v/v16w)
is still pending and is the larger unknown.

## 3. Performance

| View (worst per 5 km, Full) | v16w | 0.18.0 | Note |
| --- | --- | --- | --- |
| 0-5 km (2,000 m) | 1,218,225 / 870 | 1,214,095 / 869 | far hedges -3.7 k |
| 35-40 km (38,750) | 1,021,177 / 690 | 1,019,164 / 685 | far hedges -4.7 k |
| 45-50 km (46,000) | 618,394 / 367 | 586,597 / 331 | MoorCover 39.4 k -> 7.1 k |
| 50-55 km (50,750) | 586,089 / 345 | 551,081 / 344 | MoorCover 45.0 k -> 10.0 k |
| Track Detail High / Medium / Low | 1,162,753 / 1,095,453 / 986,261 | 1,158,455 / 1,094,827 / 985,575 | |

COMPUTED from `draw_budget.csv` against the v16w backup.

- **Alpha overdraw** (ESTIMATED). The worst Mountain risk is down about 80 % in triangles and the cards now stop at
  64 m. What stays on alpha test beside the camera on the side screens: straw fringe (2.9-4.4 k triangles on the
  Mountain), tufts, crowd cards (31,169 people lap-wide; Creg-ny-Baa has about 770 within 150 m of the corner), tree
  crowns. The lowland 2,000 m view, not the Mountain, is now the heaviest in both triangles and alpha. The three-step
  fps test (Full, High, Medium) from review-v16w still prices each layer without a rebuild.
- **Textures**: 588 to 600 MB is the 1024 upgrade of seven CC0 sets (+7.6 MB) and six new maps (+5.2 MB). All in
  budget; the 4096 moor mosaic is shared by four moor materials (`maps_of: scrub`), not copied.
- **Load** (ESTIMATED): fewer triangles and a smaller GMT folder, +5 % instances and +2 % textures. Net about level with
  v16w: warm about 16-20 s, cold over 100 s likely. Unmeasured since v12.

## 4. Immersion and closeness to reality, against the film

Where the film frame's label differs from its true station (5), I compared against a render at the true station.

### 4.1 36.2 km (green box removal)
SEEN: render `r_36200` has no flat box above the trees; hedge left low with fields beyond, a sod-bank hedge with trees on
the right, as the film (true station 36,180). The distant town row on the left reads as a flat strip of identical
houses; the film shows field and trees there (ESTIMATED: far buildings drawn where the film's trees hide them).
Translucent angular planes in the canopy overhead remain (crown cards seen from below).

### 4.2 The Gooseneck (crowd height and the bank)
- 40,960 (true 40,962): outside wall low, crowd at road level visible chest-up, tyre stack at the wall end: matches the
  film's kind. The inside: grass bank rising from the black-and-white kerb with gorse: matches. Fewer people are visible
  along the wall than in the film (one figure near, a group at the apex; the film shows five or six along the wall).
- **41,020 (fault)**: a dark brown earth face rises about 1 m above the wall's top along the exit and hides the crowd to
  the neck. The film: a green grass bank with people standing full-height on top. ESTIMATED cause: the `ground_shapes`
  zone (40,900-41,040 L, rise 0.2, fade 25 m) lowers the ground at the wall while the crowd stands beyond the fade on
  the original, higher ground, leaving a bare ramp between. Fix in `config/course.yaml`: end the shape at about 40,990
  or let the crowd stand on the lowered ground through the fade, and texture the ramp as bank turf.
- Round bales (40,969-40,973 L) read as one angular olive block (`round_bale` mesh); the film frame here shows the
  tyre stack, not bales (bales from Chris's photo f_0355; ESTIMATED to be an older year).
- The marshals' hut stands at the outside wall at road level in the render; in the film a timber hut is set back behind
  the trees (ESTIMATED; the map footprint is 2.2 m off the edge, so the map and film disagree; check in the game).

### 4.3 The Mountain walls and verge (47,500 and 52,120)
| Measure (graded render vs film) | 0.17.0 | 0.18.0 | Film |
| --- | --- | --- | --- |
| Wall at 47,500 R, luma | 0.42 | 0.32 | 0.19 (in shade) |
| Verge 47,500 L, G/R and saturation | 1.13, 0.47 | 1.10, 0.45 | 0.97, 0.29 |
| Moor slope 47,500 R, saturation, luma spread | 0.50, 0.25 | 0.43, 0.22 | 0.25, 0.14 |
| Windy 52,120 moor L / R, saturation | 0.41 / 0.49 | 0.39 / 0.47 | 0.28 / 0.22 |
| Windy hill, saturation | 0.37 | 0.37 | 0.23 |

COMPUTED on fixed boxes (true stations: 47,523 and 52,130, both within 25 m). The wall moved the right way; the film
has it in shade and the render in sun, so its true albedo gap is unknown (check in the game). The wall's top in the film
carries a turf strip with a light coping edge; ours has a stone top with a wavy line. The verge stays lime and patchy
(luma spread 0.23 against the film's 0.07): the vertex-colour patch change in `moor_verge` is too small to show, and
the near verge band also carries the straw fringe cards.
At 47,500 the "blue box" portaloo has gone from the view (moved to the car park at 47,490 R).

### 4.4 Windy Corner and Creg-ny-Baa placing
- **Windy** (52,120, true 52,130; s_52200): sign and sentry box on the left just ahead, hatched mouth and lay-by, a hut
  at the far side of the bend with blue barriers: order SEEN right. The sentry box is a 2.3 m timber hut with a window
  (finding 7). The film's sign is a red triangle on a yellow backing board; ours is the plain white sign (ESTIMATED to
  be the TT's temporary board). The film's left verge has a gravel strip; ours grass.
- **Creg-ny-Baa** (renders 55,300, 55,327, 55,360 against s_55360 = 55,327 and s_55420 = 55,398): order stand, race box,
  pub is right; the pub's lettering, loggia and gables read as the photographs. Two faults (finding 8): the 55,373 L
  pebble-dash outbuilding (a grey wall beside the road where the film shows the open stand) and the Heras panels as a
  solid sheet. A white cottage (`buildings.csv` 55,425 L, 77 m2, styled by rule) shows between the stand and the race
  box; the film shows the race box straight after the stand (ESTIMATED: a map footprint of the box or the pub's wing,
  drawn twice). The cabin at 55,352 R is brown timber; the survey row and the film say white (or a dark green container).

### 4.5 Village windows (Kirk Michael)
The frame s_23400 is really 23,528 (5). At 23,528 the render and the film agree: the zebra crossing and zig-zags ahead,
houses to the pavement on the left, a rendered wall and hedge on the right. The windows now read as recessed: sash bars,
dark set-back glass, a lit reveal on one side and a sill; the film's Kirk Michael houses have painted surrounds, so a
light frame is right here. Doors with hoods read correctly. Pane-to-pane reflection variety is visible. The render at
the label station 23,400 (right-hand house at the pavement where the film has a fence) is the film check's one "wrong"
at 23,400 R, and `data/building_fronts.csv` row 18 (move 4.0 m) did not take effect there (SEEN: built at 1.0 m). Small.

## 5. Creg-ny-Baa: anchor or camera? Both, and the anchor is the larger part

COMPUTED with `film_survey.Alignment('video_2023')`:

| Frame label | Film time | True station | Label error |
| --- | --- | --- | --- |
| s_55300 | 1140.19 s | 55,257 | +43 m |
| s_55360 | 1141.67 s | 55,327 | +33 m |
| s_55420 | 1143.76 s | 55,398 | +22 m |
| s_55460 | 1145.60 s | 55,443 | +17 m |

The frames were cut and named by `tools/film_survey.py place` from the hand anchors in `work/video_2023/anchors.csv`
(Creg 1145 s = 55,446, "right-hander at the pub") and the AI's speed between them. The checked anchors that came later
(`data/film_anchors.csv`: Kate's Cottage 1128.17 s = 54,621, Creg-ny-Baa Back Road 1145.19 s = 55,433) moved the survey
data but not the frame names. The rider brakes earlier and slower than the AI, so the error grows backwards from the
corner. `tools/film_check.py` already does it right (station to time through the alignment, then the nearest frame);
anyone opening `s_<station>.jpg` by hand, as the main session and review-v16w did, compares the wrong place.

The rest is the lens: from the true station the pub spans about 5 % of the film's width against 9.4 % of the render's
84-degree view; the film's curved horizon and that ratio put its horizontal view at roughly 140-150 degrees
(ESTIMATED). Objects ahead look about half the size, so "further off".

The landmarks are placed right: at the true 55,398 the rider is beside the stand (built 55,387-55,392), the race box
about 20-40 m ahead (built 55,415), the pub beyond (map footprint 55,443). **Do not move the pub or the stand.**

Recommended fix (S, no build):
1. A lookup `tools/film_survey.py frame <film> <station>` that returns the frame nearest `Alignment.time_at(station)`
   (or re-cut the frames named by true station into a new folder, keeping the old for the survey sheets). Use it in
   `far_view.py` and `accuracy_sheet.py`, which open `s_{label}` too (`film_check.py` is already right).
2. A film camera in `render_offline.py` (`--film`: about 2 m up, 2 m behind, wide angle) for side-by-side checks, or at
   least a note in `docs/offline-render.md` that the film's view is about twice as wide.
3. Re-check the earlier "seen" placing decisions made from frames where the label error is over 25 m (32 stretches,
   COMPUTED list in the session; the largest around 5-10 km, 21.7-27.4 km, 41-45 km, 54.6-55.4 km). The survey data
   themselves are aligned; only hand comparisons are suspect.

## 6. The moor yellow

Still predicted (COMPUTED, table 4.3): saturation 0.37-0.47 on open moor at Windy Corner and 47,500 against the film's
0.22-0.28, and the slopes brighter (luma 0.63 against 0.50). This is the renderer's default grade, which review-v16w
found to read 0.27-0.28 when the grade's saturation is set to 1; the albedo matches the film's pixels. The game's
tonemapping lies between, so the verdict is Chris's tonight. If it reads yellow: lower `scrub` `colour` saturation
towards about 0.20 (R just above G) and use the same on `moor_verge` (where the patch tweak did little). If it reads
right: refit the renderer's grade on a Mountain capture so later renders stop crying wolf.

## 7. review-v16w plan: what moved

| v16w plan | Item | State in 0.18.0 |
| --- | --- | --- |
| 1 | Drive and measure | **Open**: tonight (nothing measured for 8 builds) |
| 2 | Height profile 30 m late | **Done in data** (0.17.0): offset +32 m to 0, grade misfit 1.28 to 0.80 %; Crosby jump -22 m; unfelt |
| 3 | Moor clumps on far slopes | **Done**: MoorCover to 64 m, single level; Mountain views -35 k triangles; near domes remain |
| 4 | Moor colour from the game | Waits on tonight; still predicted yellow (6) |
| 5 | Act on the numbers | Waits on tonight |
| 6 | Mountain walls and verge | **Walls done** (luma 0.42 to 0.32); **verge barely moved** (G/R 1.13 to 1.10) |
| 7 | IBL cut-outs and mouth shader | Waits on tonight |
| 8 | Green mass in near crowns | **Mostly done** (far-hedge shells off within 30 m and under single trees); one tall slab at Quarterbridge |
| 9 | Bumps from the car run | Open |
| 10 | `L2IBLTERRAIN` moor test | Open |
| v16w delta 8 | Village and landmark detail | Windows recessed (done), Windy and Creg placed (right; see 5), Gooseneck rebuilt (exit fault) |

## 8. Chris's drive (20:00): additions to the handoff checklist

The handoff list and CHANGES "Check tonight" stand. Additions, no rebuild:
1. **Gooseneck exit, 41,000-41,060**: is the crowd hidden behind a brown earth band (render) or standing on a green
   bank (film)?
2. **Creg-ny-Baa approach, 55,330-55,380 left**: a long grey pebble-dash wall beside the road, and a solid grey fence
   sheet? Neither is in the film.
3. **Windy Corner sentry box**: a narrow box or a 2.3 m shed?
4. For any "the film shows it elsewhere" call tonight, the frames' names are not stations (5): say so in the findings
   rather than moving things.

## Delta to the north star

The most realistic rFactor 2 model of the TT Mountain Course possible, at pass/fail frame rate and load time. Ranked by
how far each holds the course back.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load unproven** | No fps or load measured since v12; now 14.4 M triangles, IBL scenery, 31 k crowd cards, alpha foliage; warm load estimated 16-20 s against 20 s | 3 |
| 2 | **Eight builds unseen in the game** | IBL cut-outs, `L2IBLSTANDARDBLEND` mouths, road maps, `ObjectLodding`, contact darkening, landmarks, the height fix, village depth | 2, 7 |
| 3 | **The Mountain's look** | Moor predicted too yellow and too bright; verge lime and patchy; dark domes to 60 m; wall tops without turf | 4.3, 6 |
| 4 | **Film comparison tooling** | Frames named off by median 32 m (worst 216 m); renderer view half the film's width: hand checks mislead the work (Creg, Kirk Michael) | 5 |
| 5 | **Lowland vegetation form** | Flat crown planes and residual far-hedge slabs at 50-100 m; shrub atlas still blobs; untested in game | 4.1, finding 5 |
| 6 | **Landmark and race-day detail** | Gooseneck exit crowd hidden; Windy sentry box oversized; Creg false outbuilding, solid Heras, extra cottage; bales as blocks | 4.2-4.4 |
| 7 | **Light and sky** | Mist off; fog and haze variants untested; HDR profile unjudged since v16q | handoff |
| 8 | **Ground on IBL** | Moor and fields on the legacy shader; `L2IBLTERRAIN` untested | v16w eval 5 |
| 9 | **Road at junctions** | Mouths on a different shader; wet response; step at the join possible | v16w 7 |
| 10 | **Measured bumps** | 21 car-run bump stations unused | car-run doc |
| 11 | **Pits, AI, package** | Pit waypoints in a race, `.aiw` speeds, `.rfcmp` | windows-findings |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Who | Item | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chris, 20:00 | **Drive and measure** | Warm and cold load; fps at 2 km, Glen Helen, Ramsey, Windy Corner, the Verandah at Full / High / Medium; stills at 47.5, 52.1, 41.0, 55.35 km and Kirk Michael; the checklists | A Run section in `windows-findings.md` with the figures | S | none |
| 2 | Main session, now | **Frame lookup by alignment** | `film_survey.py frame <film> <station>` through `Alignment.time_at`; switch `far_view.py` and `accuracy_sheet.py`; note in `docs/film-survey.md`; optional `--film` wide camera in the renderer | s_55360 resolves to 55,327; Creg and Kirk Michael pairs agree | S | none |
| 3 | Main session, after item 1 | **Moor colour and verge** | If yellow in game: `scrub` and `moor_verge` colour to saturation about 0.20, verge G/R about 1.0, verge patch luma spread down; else refit the renderer's grade on a game capture | Game still at 47,500 and 52,120 within 0.05 saturation of the film | S | none |
| 4 | Main session | **Gooseneck exit** | Shorten or re-shape the outside `ground_shapes` fade (end about 40,990) or stand the crowd on the lowered ground; bank turf, not soil, on any ramp; round bales as cylinders | Render 41,020: people full-height on a green bank | S | none |
| 5 | Main session | **Creg-ny-Baa approach** | Clear the 55,373 L and (check first) 55,425 L footprints in `data/building_fronts.csv`; Heras panels with real see-through mesh (alpha) or as posts and rails; cabin at 55,352 R white | Render at 55,327 and 55,398 against s_55360 and s_55420 | S | none |
| 6 | Main session | **Windy sentry box** | Own `sentry_box` model about 1.0 x 1.0 x 2.4 m, open front, seat; sign on a yellow backing board if the 2016-2026 films agree | Render 52,130 against s_52120 | S | none |
| 7 | Main session, after item 1 | **Act on the numbers** | Load over 20 s or fps short: as review-v16w plan 5 (fringe to High-only, tufts, crowd density on the side screens) | Second timed load; fps table | S-M | lowers |
| 8 | Main session, after item 1 | **IBL cut-outs and mouths** | As review-v16w plan 7 | Stills at Quarterbridge and the start | S | none |
| 9 | Main session | **Residual slabs and crown planes** | Find the 50-80 m slab at 1,905 (far-hedge cell or crown card); overhead crown planes at 36,200 | Renders 1,905 and 36,200 | S | none |
| 10 | Main session | **Re-check hand placings** | For stretches with label error over 25 m, re-check any "seen" placing made from frames by name | Short list in the findings | M | none |
| 11 | Main session | Bumps, `L2IBLTERRAIN` | As review-v16w plan 9 and 10 | Car-run compare; evaluation 5 | M-L | mid |

**Order.** 1 first: eight builds wait on it. 2 is cheap and stops the work chasing false offsets (this review found two).
3-6 are cheap look fixes that do not touch triangles or textures; stack them in 0.19.0 with whatever the drive asks for.
Do not add alpha cards or crowds until the fps table exists.
