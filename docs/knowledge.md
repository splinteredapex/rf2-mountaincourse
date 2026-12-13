# What the project knows: index

Read this before modelling anything, so nothing is researched or built twice. Each line points to where
the detail lives. Written 8 Dec 2026 by the Windows session when it took the project over from the cloud;
keep it current (add a line when a doc, data file or finding is added).

## Rules and the owner's decisions

- Rules: `CLAUDE.md` (tune only `config/` and `data/`; never hand-edit generated files; budgets 1.5 M
  triangles / 1,200 objects / 1 GB textures per 180-degree view; fps and load time are pass/fail;
  own or CC0 art; partner logos only in `private/`; mark seen vs estimated; leave road paint, surface
  and line alone without a reason in the findings).
- Chris's decisions, with where they are recorded:
  - Race-day barriers **follow the films** (Chris, 12 Dec: "Follow the films for barriers"; replaces the 8 Dec
    "Barriers should be yellow"): each run in the kind and colour the films show (data/raceday_survey.csv,
    data/roadside_survey.csv: yellow crowd panels 147 rows, red-and-white blocks 41, grey steel panels 9, air fences,
    bales, sheeting). Yellow panels only where a film shows them or no film covers (rule, estimated).
  - Partner logos approved 8 Dec (`config/hoardings.yaml`); house boards 01-04 and 18 are his artwork.
  - Corner moves from the open-roads film captions approved 8 Dec (`docs/track-settings.md`).
  - Road age **follows the real 2025 road** (10 Dec; replaces the 8 Dec rule "apply realistic age, don't match
    the real road"): recent resurfacing fresh (e.g. Creg Willey's Hill, below Kate's in autumn 2025), older
    stretches worn, from dated sources (`docs/reviews/review-v14.md` 4.2, `review-v15.md`). `docs/road-age.md`.
  - Run 11 verdict: flow very good, road paint exceptionally good; green road, sharp bumps, thin scenery,
    same-looking signs, missing junctions (`docs/windows-findings.md`, Run 11 "In the game").
  - **Reference year 2025** (10 Dec): the course as raced in 2025, to match current online mapping and the
    many recent onboard films. Era-specific items follow it: no scoreboard (dismantled 2020), no Grandstand
    footbridge, foam barriers rather than most straw bales, marker posts not fences on the Mountain Mile,
    2024 sign layout (no copied logos). `docs/reviews/review-v14.md` 4.2 and 4.3 list the changes.
  - **No paid LiDAR** (10 Dec): heights come from free datasets, corroborated against each other
    (rides and drives, Copernicus DEM, ICESat-2, GEDTM30, published spot heights, OSGM15 for the datum).
  - **Every build gets a Fable 5.2 review** (10 Dec, rule in `CLAUDE.md`), in `docs/reviews/review-vNN.md`.
  - Budgets kept as they are for now (8 Dec).
  - Shared ride data: rider consent confirmed 7 Dec (branch labtda, `docs/data-sources.md`).

- The cloud's own decision log, source rules, method facts and failed attempts: `docs/cloud-knowledge.md`.
- Handover from the cloud (8 Dec): `docs/handoff.md`; private files (ride profile, drives, partner logos,
  boards, film work files) were unpacked locally into `data/` and `private/`, `work/`, with
  `private/reference/HANDOVER-README.md` listing them. None of it goes in git.

## Sources of truth by topic

| Topic | Data | Docs | Generator |
| --- | --- | --- | --- |
| Film sync landmarks | `config/video_landmarks.yaml` (restored 8 Dec; `config/landmarks.yaml` is the scene list) | `docs/video-reference.md` | `video_reference.py` |
| Course line, corners | `data/course_centreline.csv`, `data/pace_notes.csv` (88 corners, sources coded), `data/corner_names_film.csv` | `docs/pace-notes.md`, `docs/track-settings.md` (settled corner stations) | `route.py`, `build_track.py` |
| Heights | `data/road_profile.csv` (PRIVATE, from 4 shared rides + Chris's drives; not in git) | README, `docs/capture-guide.md` | `fuse_drives.py`, `build_track.py` |
| Bumps, crests, jumps | `data/road_events.csv` (52, films/PH18), `data/pace_events.csv` (53, guides/CG08) | `build/lap/CHANGES.md` (v12 shaping, g per kind) | `build_track.py`; knob `elevation.event_g_scale` |
| Road width | `data/road_width.csv` (27, roof camera, with sd) | `docs/video-reference.md` (branch sl47no) | `build_track.py` |
| Road paint | `data/road_markings.csv` (116, seen, size by rule) | `docs/road-paint.md` | `markings.py` |
| Road surface, grip | `config/surfaces.yaml`, `config/materials.yaml` | `docs/textures.md`, `docs/track-settings.md` | `tdf.py`, `textures.py` |
| Roadside per stretch | `data/roadside_reference.csv` (431 rows: walls, banks, hedges, race kit, furniture, milestones) | `docs/scenery.md` | `scenery.py` |
| Character per stretch | `data/scenery_style.csv` (14 sections: built form, houses, walls, trees, hedges, edge-to-boundary), `config/scenery_style.yaml` (weights) | `docs/scenery.md` | `scenery.py`, `styles.py` |
| Landmarks | `config/landmarks.yaml` (~45; footprints measured, looks estimated) | `docs/scenery.md` ("Landmarks checked against photos (v13)" on branch nnpj57: Chris's 323 photos of 23 landmarks) | `landmarks.py`, `landmark_models.py` |
| Dressing (poles, lamps, gates, boundaries, marshal posts, TV towers, enclosures) | `config/dressing.yaml` | `docs/dressing.md` | `dressing.py`, `street_furniture.py` |
| Signs | `config/signs.yaml`, `data/signs_manual.csv` | `docs/signs.md` | `signs.py`, `sign_faces.py` |
| Far distance | `config/course.yaml` `horizon` | `docs/scenery.md` (last section) | `horizon.py` |
| Textures | `config/materials.yaml`, `data/ground_tint.csv` (Sentinel-2) | `docs/textures.md` (photo wish list) | `textures.py`, `texgen.py` |
| AI, pits, start, sessions | `config/track.yaml` | `docs/windows-findings.md` (Runs 3-12), `build/lap/aiw_variants/README.txt` | `aiw.py`, `rf2_files.py` |
| Cameras | `config/cameras.yaml` | | `cameras.py` |
| Performance | `config/track.yaml` `performance`, `collision` | `docs/performance.md` | `tools/view_budget.py` |
| Crowds (branch 356h4n) | `data/viewing_spots.csv` (89; G08 + web guides) | `docs/crowds.md` | `crowds.py` |
| Sound (branch 00dxwy) | `config/sound.yaml` | `docs/sound.md` | `sound.py`, `soundgen.py` |
| Road age (branch 17g1k8) | `config/track.yaml` `road_age` | `docs/road-age.md` | `road_age.py` |
| Collision meshes, hill fog (branch v13-collision-mist) | `config/track.yaml` `collision.mesh`, `config/course.yaml` `mist` | `docs/performance.md` | `collision.py`, `horizon.py` |

## Reference material and what has been taken from it

- Films (method and record: `docs/video-reference.md` on branch sl47no; tools `video_reference.py`,
  `hickman_place.py`, `video_measure.py` there; per-frame work files in the cloud's `work/`, not in git):
  1. Subaru WRX lap 2011 (Higgins): roof-camera widths, race-day kit every ~150 m, commentary events. Lap 19:57 (113.6 mph) uncut, from the speedo; the on-screen 19:37.47 runs on the edited film, about 19 s shorter (docs/subaru-film-analysis.md).
  2. Hickman 2023 onboard (31RZ5wU-Fg0): road markings, scenery style by section. Gap 3.3-5.7 km.
  3. Todd helmet cam (ciPgQ1096Tw): Braddan-Union Mills gap; Union Mills rows shifted +200 m.
  4. Raised trailing camera (4kstEvBVCUo): edge-to-boundary distances, 250 m paint survey.
  5. Open-roads slow lap (gFDvRHlwDPA, 55 min, 86 YouTube chapters): 92 corner captions, 36 milestones,
     +33 roadside rows, +18 paint rows; car leaves the course at Governor's (nothing after 59.87 km).
  Placement accuracy between anchors: +-150-300 m. Local copies of films 2 and 5 are in `out/video/`
  (git-ignored, reference only).
- Hickman 2018 commentary (Chris's .srt): 18 road events, PH18 corner notes.
- 2008 official circuit guide (CG08; text private): walls, bales, landmarks, 46 pace events; spectator
  pages (G08) for crowds. Landmarks from it still missing: list in `docs/pace-notes.md`.
- Published guides (McGuinness, Motor Sport, marshals, Pearson sim guide, Subaru): codes in `docs/pace-notes.md`.
- Photos: Chris's 323 landmark photos (private); photo-source register and indexer `fetch_photos.py`
  on branch d1x9pq (Geograph, Commons, Mapillary, Panoramax, KartaView; no index built yet).
- Data licences and the OSM picture (46,543 buildings, 16 with height; 1,806 hedges; 21 road widths):
  `docs/data-sources.md` on branch labtda.

## Known facts that are easy to get wrong

- Race-day padding seen in films: red-white padded poles; white-wrapped, red-white or orange-wrapped
  bales; air fences red (Quarterbridge, Gooseneck), blue (Braddan, Sulby Bridge), white (Windy Corner),
  red-white (Keppel Gate). The build has one straw texture and one red air-fence material. From v14 the
  poles get red-white padded sleeves (`street_furniture.bale_wrap`); logged bale rows stay straw
  (white-wrapped bales would need a new material: not yet).
- Manx hedges: sod or stone banks 1-1.5 m (some 2-3 m earth banks), grass and gorse on top, hawthorn in
  places; garden hedges (privet, laurel) in Douglas, Glen Vine, Cronk-ny-Mona; no hedges on the Mountain
  (post-and-wire, short stone-faced banks); Kirk Michael and Ballaugh houses at the kerb.
- Trees: Sitka spruce, Douglas fir and pine in plantations, larch mostly lost; sycamore, ash, beech
  lowland; a third of ash thin and pale (dieback); gorse and heather not in flower in early June.
- Buildings by stretch: `data/scenery_style.csv` (Bray Hill semis with bays; Glen Vine bungalows; white
  terraces Kirk Michael; Ramsey pastel Victorian terraces with palms).
- Run 12 stills were taken with Windows HDR on: colours are not evidence.
- Bumps at 0 m in the Run 12 scan (Bottom of Bray Hill, Glen Duff) are in the ride profile by design,
  not a build error.
- Roadside hedges: share grown on a bank per stretch is `sod_hedges` in `config/scenery_style.yaml`
  (0 in Douglas, 0.1-0.3 in the villages and Ramsey, 0.6-1.0 in the country; the Mountain has no mapped hedges).

## Open problems (detail in `docs/windows-findings.md` and `docs/handoff.md`)

- Race start: the game ignores the distance on our racing-line waypoints and reports only the offset from the
  nearest one (review-v14 5.1), so no lap or sector has ever been scored and AI "drive off in Practice" is
  all that was ever seen (not "AI lap"). Lead suspect: no grid branches in our `.aiw`; bisect tool
  `tools/aiw_bisect.py`. Earlier: (Run 14: stock control starts; ours reaches green with the player in the car, AI never move; grid
  line-up at -2..0 m; wp 0 score ruled out): never happened. Every race since Run 5 lines the field up in two lanes, shows no lights,
  and retires every AI after 30 s standing still (latest: Run 12, 8 Dec 14:54). Tried: path speeds,
  autogengridf -1, BLOCK path, stretch 20, lane spacing 4.5, SafetyCarAvailable 0, StartLight gantry,
  .aiw keys like working files. Cloud's ranked guesses are in `docs/handoff.md`
  (the first, `wp_pitlane=1` on racing-line waypoints, is ruled out: stock files do the same). Not tried: `wp_wpse` on the pit lane, removing `FormationAndStart`,
  bisecting with `aiw_variants`, reading the live game phase (`windows/rf2_state.py`, ready), a stock
  track race in ModDev as a control.
- "Speeding In Pitlane" on the open road; pit box warning (fixed by `box_stubs_v5_selfloop`, not yet
  the default).
- Objects on the carriageway (Run 12 list); bumps built at 0 m (Bottom of Bray Hill, Glen Duff).
- Realism from the Run 12 stills (v14 addressed hedges, bale blocks, plain buildings, trunks, stone
  size, stretched banks, faceted hills, moor, centre crack; not yet seen in the game): hedges as tall boxes, bale blocks, plain buildings, post-like trunks
  in rows, large stone texture, stretched banks, faceted far hills, gravel-looking moor, centre crack.
- Look: green tarmac with grey textures (shading, not texture); comparison loop with the films agreed (Run 14).
- Real Road on meshes (Deform + L2IBLROAD), `.rfcmp` by hand, `.cbash` size and load time.

- First independent review: `docs/reviews/review-v14.md` (strengths, weaknesses, research by stretch,
  open data, prioritised plan).

## Lessons (do not repeat)

See `docs/windows-findings.md` for each in full: read the whole trace, not a grep (the StartLight cause
was filtered out twice); the trace is written only on a clean exit; ModDev has its own Controller.JSON;
run `hoardings.py` before `textures.py` and restore `assets/hoardings` after; DXT1 alpha 1 made the road
mirror the sky; GMT export needs absolute paths, baked transforms, one material per mesh, and a selection;
`ModMgr -b` writes nothing; stale GMTs must be cleared.
