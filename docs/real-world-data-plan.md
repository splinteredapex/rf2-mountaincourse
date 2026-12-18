# Real-world data plan: getting the course right

Written 15 Dec 2026 (framework review), after Chris's first full lap of 0.35.1: "the immediate focus has to be
getting more real world data to help get the course right; there are several places where it doesn't look or feel
right. Then we can focus on the immediate trackside environment."

Part 1 is the plan for the road itself. Part 2 orders the trackside work that follows. Keep this page current:
tick steps, and move finished detail into the docs it names.

**VERIFIED** = checked on 15 Dec 2026 in this repository's code, data or docs, or on the web page named.
**ASSUMED** = reasoned, remembered or taken from a search summary; check before relying on it.

## 1. Where the road's shape comes from today

All VERIFIED in the repository on 15 Dec 2026.

| Part of the road | Source now | How good | Where it is set |
| --- | --- | --- | --- |
| Centre line (plan view) | OpenStreetMap through Overture, then the bend eases approved since 11 Dec | Against Chris's car GNSS on 12.9 km: mean 0.0 m, SD 1.4 m, which is the phone's own noise. Errors under 3 m cannot be seen yet. Junction corners use a 9 m vertex rule and are suspect (Quarterbridge, Braddan, Ballacraine, Sulby Bridge, Signpost, Creg, Governor's) | `data/course_centreline.csv`, `config/course.yaml` `road.smooth_kinks` |
| Lap length and stations | The same line; 19 stretches agree with the 2016 Higgins film within 35 m | Good | `docs/reviews/road-shape-v16s.md` |
| Heights (hills, crests, dips) | Four cyclists' barometer rides, Chris's whole lap both ways (16 Dec) and his 13 Dec runs; crests and dips from the car's accelerometer | Good. One direction predicts the other's crests at r 0.84 (0.47 before). Thin: start to Quarterbridge (13 Dec only) and Governor's Dip | `pipeline/fuse_drives.py`, `tools/car_run_shape.py`, `config/course.yaml` `drives`, `data/road_profile.csv` (private) |
| Bumps, jumps, compressions | Crests and dips over 26 m: MEASURED, in the heights. Short bumps: 29, shape and size worked back from the car's jolts; the filmed Ballaugh jump; guide-only ones dropped 17 Dec | Waves under 9 m are not known (the lanes differ) | `data/measured_events_20261216.csv`, `data/road_events.csv`, `data/pace_events.csv`, `data/measured_bump_shapes.csv` |
| Crossfall and camber | 2.5 % crown; 25 bends banked as MEASURED (17 Dec); the guides' adverse cambers dropped 17 Dec (Selborne Drive kept: measured) | Banking is the low end of the measurement (body roll not pinned); 33 more bends are held. The crown is ESTIMATED | `data/crossfall.csv`, `data/crossfall_bends_20261216.csv`, `docs/crossfall.md` |
| Width | Seven stretches set by "majority of films"; 27 roof-camera rows from the 2011 film; class width elsewhere | ESTIMATED (each film's scale is 6-20 % uncertain). Eight places known 0.6-1.4 m out | `config/course.yaml` `road.width_sections`, `data/road_width.csv` |
| Ground beside the road (banks, cuttings, drops) | 30 m open elevation less canopy height, blended from the road edge; hand profiles at a few places; 24 film edge heights | Weak. A 30 m grid cannot hold a 2 m bank or a cutting. This is "look" more than "feel", and it is where the trackside work starts | `config/course.yaml` `corridor`, `data/edge_heights_film.csv` |

So the feel of the road rests on: a good line, a good height profile, measured banking in 25 bends, 29 provisional
short bumps, and **a guessed crown, flat bends elsewhere and estimated widths**. The look rests on a terrain too coarse to show banks. That is where new data pays.

## 2. The sources, ranked by what they would add

| # | Source | What it gives | Feeds | Cost and who | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | **Chris's own verdict, place by place** | Which places look or feel wrong, and how. Orders all the rest | A findings section with stations; proposed `data/feel_notes.csv` | One sitting with the game-against-film sheets | VERIFIED the tools exist (`windows/lap_sheets.py`, `docs/capture-review-0.19.2.md` shows the method). The list itself: not yet given |
| 2 | ~~**Government LiDAR, 2013**~~ **RULED OUT 15 Dec: quoted GBP 7,000** | (DTM and DSM at 0.5, 1 and 2 m, whole island) | The only source that gives everything at once: crossfall and banking, road edges and width, crests to decimetres, banks, cuttings, walls, hedge and building heights | New corridor rasters under `data/raw/`; derived `data/` tables for crossfall, width, verge profile and edge heights | Commercial. Chris or the Sim Centre asks for a quote for the course corridor | ASSUMED from search summaries (trade press 2016; the gov.im mapping pages refused an automated read on 15 Dec). **Not open data.** Chris decided "no paid LiDAR" on 10 Dec: card 2 asks again, because only about 12 km2 is needed |
| 2b | **The Government's mobile-mapping survey of the TT course** (LandScope Engineering, viewed in Orbit GT software) | A survey vehicle's laser scan and 360-degree imagery of the whole course, from the road: likely the best data that exists for crossfall, kerbs, walls, banks, signs and furniture. The vendor's case story says it was made for highway asset records "and gaming" | As source 2, at higher density; also a per-side reference for the trackside | Commercial or by permission; same enquiry as 2 | ASSUMED: known only from a vendor case story found by search (titled "The Isle of Man: TT race mobile mapped for highway asset management and gaming", orbitgt.com) and one line in `docs/photo-sources.md`. Year, content, owner and terms not read. Worth one question in the letter |
| 3 | **Government large-scale mapping** (1:1250 urban, 1:2500 rural) | Surveyed kerb lines, walls, building outlines: true width and junction shape | `road.width_sections` replaced by a per-station width table; junction outlines | **GBP 500 for the whole island, aerial photos included** (price list, March 2024) | SEEN in the price list, 17 Dec. Licence for a 3D model shown to customers not yet confirmed: `docs/enquiry-mapping-2026-12.md`, last section |
| 4 | **RTK GNSS in Chris's car** (u-blox ZED-F9P, roof antenna, NTRIP or post-processing) | Centimetres: line, heights, short crests. Driving each lane in each direction gives two lines about 3 m apart, so **crossfall and banking everywhere the sky is open** | `import_drive.py` and `fuse_drives.py` already take RTK passes (`drives.rtk_weight: 25`); a new crossfall table | Hardware about GBP 200-300 (ASSUMED), corrections service or free base data, two laps each way | VERIFIED the logger supports it (`android-logger/README.md`). ASSUMED: a correction service covers the island; the OS Net station on the island gives free 30 s data for post-processing (`docs/car-run-20261213.md` 3f). Tree cover at Glen Helen, Lezayre and Ramsey will break the fix |
| 5 | **More phone-logger laps** (as on 13 Dec) | Heights by barometer, a measured bump list, crossfall changes to about 1 % | `data/car_profile_*.csv`, `data/measured_bumps_*.csv`, then `road_profile.csv` | Free. A full lap in each direction, twice | VERIFIED method and value (`docs/car-run-20261213.md`). Phone GNSS cannot give line, width or absolute camber |
| 6 | **Video from Chris's car, recorded with the logger running** | A level camera at a known height and place, tied to station by the log: width by the painted line sizes, bank and wall heights per side, junction shapes, where a crest hides the road | The film survey (`tools/film_survey.py`) with real stations instead of anchors; width rows | Free: a phone or dash camera on the screen centre during source 5's laps | ASSUMED workable; new. The 2022 road-car film (source 8) shows the method works from a car |
| 7 | **Tape or laser measurements at a few safe places** | Turns every film width into a measurement (one true width fixes a film's scale) | `data/road_width.csv` rows marked MEASURED | Chris, 5 to 8 places with a pavement or lay-by | Asked for since 12 Dec (`road-shape-v16s.md` section 3); not done |
| 8 | **The films already held** (2023 onboard, 2025 Harrison, 2016 Higgins car, 2011 Subaru roof camera, 2022 slow road car, 2023 trailing camera, 2017 and 2026 official films) | Already taken: roadside, paint, anchors, speeds, 27 widths, 24 edge heights. Still to take: widths from the 2022 car film, bank heights per side lap-wide, crest positions, junction shapes | `data/road_width.csv`, `data/edge_heights_film.csv`, findings | Session time only | VERIFIED what is taken (`docs/film-*.md`). Camber cannot be read from any bike film; a car film gives it only roughly |
| 9 | **Road edges traced into OpenStreetMap** from Esri or Bing imagery | Road edges, kerbs, widths, junction shapes at 0.3-0.5 m | The build reads them back through Overture or a Geofabrik extract | Chris, in the OSM editor: evenings. Junctions and the places on his list first | VERIFIED as the legal route (`docs/data-sources.md`). ASSUMED not started: the map had 21 road widths on the island on 18 Nov |
| 10 | **Street View screenshots Chris sends** | A level, dated look at one place: junction layout, bank and wall shape, signs | Notes in `data/` rows marked "Street View (Chris), reference only" | Chris, per place asked | In use since 13 Dec. Not committed, nothing copied. `docs/data-sources.md` records the terms question (card 5) |
| 11 | **Free height data** (ICESat-2, GEDTM30, OSGM15, spot heights) | Absolute checks on the Mountain; nothing short-range | `tools/check_heights.py` | Done | Method VERIFIED in `docs/reviews/review-v15.md`; result as logged on 10-11 Dec (handoff log): no correction needed |
| 12 | **Regulars and riders at the Sim Centre** | Where camber, crests and bumps feel wrong to people who know the road | The same notes table as source 1 | A printed sheet at the rig after a milestone build | ASSUMED; not asked yet |
| 13 | **Shared rides from cyclists** | One anticlockwise ride would cancel what is left of the barometer lag | `import_gpx.py` | Chris asks a rider (wording in `docs/data-sources.md`) | Four clockwise rides in use |
| 14 | Geograph, Wikimedia Commons, Panoramax, KartaView photos | Reference for walls, banks, buildings at known places | Notes; textures only where the licence allows | `pipeline/fetch_photos.py` | `docs/photo-sources.md`. **Mapillary is not used** (Chris, 13 Dec) although the tool still lists it |

Not available or not usable (VERIFIED in `docs/data-sources.md` and review-v14 section 4, searched again 15 Dec):
no open LiDAR, DTM or orthophoto of the island; no newer island-wide LiDAR found; FABDEM (non-commercial);
other games' versions of the course; scraped Strava or tracking data; race-team telemetry.

## 3. The plan, in order

**Who does what, and what is done, is in the register** (`python tools/tasks.py`), from 17 Dec: A1 = T-001, A2 = T-005, A3 = done but for
T-018 and T-021, A4 = T-006 and T-013, A5 and C3 = T-009, B1 = T-023, B2 = T-019 and T-020, C1 = T-027. The steps below are the method.

### A. This week, no new data needed (the session)

- [ ] **A1. Chris's list.** Build the game-against-film sheets from the 15 Dec capture and ask Chris to name each
  place and say whether it is the line, the height, the camber, the width or the surroundings that is wrong.
  Record it in `docs/windows-findings.md` with stations. Proposed home for the rows: `data/feel_notes.csv`
  (`from_m, to_m, side, aspect, what, who, date, status`). Everything below is ordered by this list.
- [ ] **A2. Geometry evidence map.** A tool (proposed `tools/geometry_evidence.py`) that prints, per 100 m: line
  source; number of height passes and directions; crossfall source; width source; verge-terrain source. Its summary
  goes in every build's CHANGES beside the film coverage: "share of the lap whose height is measured in both
  directions, whose width is measured, whose crossfall is measured". Today that last figure is 0 %.
- [ ] **A3. Use what is measured and unread** (all from `docs/car-run-20261213.md` section 4, waiting since 13 Dec):
  the measured bumps against the events, one by one (item 3); Selborne Drive's crossfall against the 2022 car film
  (item 4); the eight height leads, held until a second pass (item 5).
- [ ] **A4. Widths and bank heights from the 2022 road-car film.** It is slow, level and aligned to 10 m. Scale each
  frame by the painted lines (their sizes are standard). Add rows to `data/road_width.csv` and
  `data/edge_heights_film.csv`, marked ESTIMATED until source 7 fixes the scale.
- [ ] **A5. Junction corners from the films and the map** at the places Chris names
  (`docs/reviews/road-shape-v16s.md` item 7). The road line changes there: write the reason in the findings.

### B. Chris records (days; the session prepares)

- [ ] **B1. Logger fixes first** (`android-logger/`): heights with decimals, L5 measurements, the Mark button
  logged (`docs/car-run-20261213.md` section 4, last paragraph).
- [x] **B2 (16 Dec: one lap each way, no camera; `docs/car-run-20261216.md`. A second day is still wanted).** **A full lap in the race direction and one in reverse**, phone on the same rigid mount, with a camera
  recording (source 6). Then the same again on another day. How to drive it: `docs/capture-guide.md` and
  `docs/car-run-20261213.md` section 5.
- [ ] **B3. Tape or laser widths** at 5 to 8 places (source 7). Suggested: Glencrutchery Road, Ramsey terraces
  (38,033 m), Bishopscourt (25,743 m), Sulby village (30,817 m), a Mountain lay-by near Windy Corner, Kirk Michael.
- [ ] **B4. The session imports each run the day it arrives**: check (`tools/car_run_check.py`), profile, bumps,
  crossfall leads, a short findings section, and a card for each change to the road.

- [ ] **B5. The Nook lane and Governor's Bridge cannot be driven for a recording** (Chris, 18 Dec 2026: "I can't drive the
  Nook or Governor's Bridge. It's closed to the public"). From the Nook (59,564 m) to Governor's roundabout (59,854 m)
  the course runs on the lane (Old Bemahague Road) and then through the dip; every car lap drove the A18 beside it and
  always will. So the lane's width (6.0 m), heights, camber and the shape of its mouth stay ESTIMATED from the films and
  the height model until another source arrives. Sources that could measure it, in order: the government's large-scale
  map with aerial photos (T-027: edges, width, the mouth's flare, the planted island); a walk along it with the phone
  logger, only if it is open on foot (not asked yet); more film (onboards are the only views along it). Do not ask
  Chris again for a car pass here.

### C. Chris decides and asks (cards 2 to 4 in `docs/reviews/framework-review-2026-12-15.md`)

- [x] **C1 (LiDAR part answered 15 Dec: GBP 7,000, ruled out; maps, aerial photos and mobile-mapping survey not yet quoted, follow-up in `docs/enquiry-mapping-2026-12.md`).** Write to the Government's mapping team** (Department of Infrastructure) for a quote and licence terms
  for a 200 m wide corridor along the course: the LiDAR DTM, DSM and point cloud, the large-scale mapping, the
  newest aerial photography, and the mobile-mapping survey of the course (source 2b). Say it is for a simulator at a local business, and ask whether a derived 3D model may
  be shown to paying customers. The session drafts the letter.
- [ ] **C2. RTK receiver**: buy or borrow one; the session finds the correction service or the base-station route.
- [ ] **C3. Road edges into OpenStreetMap** at the junctions and the listed places.

### D. When richer data arrives (generator work; needs code, so it is only described here)

- **Crossfall table. Done 15 Dec** (`docs/crossfall.md`): `data/crossfall.csv` (`map_station_m, tilt_pct,
  crown_pct, source, confidence, seen_or_estimated, status, note`), read by `pipeline/road_crossfall.py` behind
  `road.crossfall_table`; where no `use` row acts the road is bit-identical to before. The table is one tilt plus a
  crown, not a slope per side: the crown may only be lowered from 2.5 % (a measured crown above 2.5 % is clipped),
  and a road that is one plane with no crown, as Selborne Drive measures, is tilt with crown 0. Still to do: a slope
  per side where both lanes are measured, if more both-way runs show the lanes differ; feeding new runs through
  `tools/car_run_crossfall.py` and `tools/crossfall_table.py` (the gates are fixed there).
- **Width table.** Per-station width with a source column, replacing the seven `width_sections` where it has rows.
  The painted edge lines move with the edge; centre-line paint stays (the road-paint rule).
- **Height corrections.** `elevation.corrections` rows (station, metres, length), off by default, for places where
  two passes agree.
- **LiDAR ingest**, if obtained: road height, crossfall and width straight from the DTM along the centre line;
  verge and bank profiles to 30 m each side in place of the 30 m elevation; wall, hedge and building heights from
  DSM minus DTM. The 2013 date matters little for shape, more for junctions rebuilt since: check those against the films.
- **Stations must not move.** Every survey row is keyed to the centre line. Any change to the line re-runs
  `pipeline/restation.py` and the film check, and is reported as a like-for-like comparison.

### Each geometry build

One geometry change per place, each behind a switch, reason in the findings, and a "what Chris should feel" list
in CHANGES (as `docs/car-run-20261213.md` section 6 did). Chris drives the changed places, not the whole lap.

## 4. What Chris must do or provide

1. Name the places that look or feel wrong (A1). Nothing else is as useful.
2. Answer the cards: LiDAR and mapping enquiry, RTK receiver, OpenStreetMap tracing, Street View use.
3. Drive and record: two full laps each way with the logger and a camera (B2); a few width measurements (B3).
4. Send Street View screenshots or his own photos for the places the session asks about.
5. Drive each geometry build's changed places and say yes or no.

## Part 2: then the immediate trackside environment

Starts when the road under it has stopped moving: edges are placed by station and offset from the road edge, so a
width or line change moves them.

1. **Edge position and height per side** (walls, hedges, sod banks, fences): the film survey gives the kind every
   10 m; the offset from the road edge and the height are mostly ESTIMATED. Sources 2, 3, 6 and 8 measure them.
2. **Bank and cutting shapes** beside the road (the `corridor` profiles): from LiDAR if obtained, else from the car
   video and the films, place by place, the listed places first.
3. **Kerbs and pavements** in the villages and Douglas: kind, height, painted or not, from the films and the car video.
4. **Buildings at the roadside**: set-back, height, front. `docs/landmarks/` and `data/building_fronts.csv` carry on.
5. **Faces and materials** of the above (0.36.0's bank faces are the first step).
6. Race-day life stays off until Chris asks for it.

Each build still reports film coverage per side, and from A2 the geometry evidence figures.
