# Pace notes: published corner facts

`data/pace_notes.csv` holds one row per named corner (61 rows): position, direction, bend size, and what published rider, driver and marshal guides say about gear, speed, braking, line, crests/jumps/bumps and camber. It was first generated once from the guides, then corrected by hand; edit the CSV directly (there is no generator to re-run).

## What the columns mean

| Column | Meaning |
|---|---|
| `station_m` | Station on `data/centreline_v1.csv` (same as `road_events.csv` and `roadside_reference.csv`; `restation.py` maps to the current line). |
| `pub_miles`, `position_from` | Published mileage where one was found. Published miles are fitted at 1,604 m each (7 clear corners agree to about ±50 m), then snapped to the nearest bend of the published direction. Where files disagreed, the bend on the map line decides (Quarterbridge 1,948 m, Braddan Bridge 2,626 m; see docs/track-settings.md). Blank = our own placement from the road shape and the film rows (lower confidence). |
| `direction_published` / `direction_shape` | What the guides say vs what the map line does. They agree at every corner where both exist. |
| `bend_turn_deg`, `min_radius_m` | Heading change over ±60 m and tightest radius (20 m window) on the first trace. Junction corners come from map vertices, so radii under ~15 m are a floor, not a measurement. |
| `bike_gear_speed` | Superbike figures. Use them for **where** the course is fast or slow, not as car targets. |
| `car_gear_speed` | Car guides (simulator driving guide, Subaru record laps). |
| `vs_road_events` | Agreement with the film commentary rows. |
| `sources` | Ids below. `confidence` is ours. |

## How useful it is

- **Good for:** naming and placing corners (61 names vs 34 in the film rows), confirming jumps/crests/compressions, finding the slow corners for AI braking, and new camber and bump flags the film missed.
- **Weak for:** car speeds and gears. Almost all numbers are superbike figures. The only car figures are a simulator driving guide (an old open-wheel car) and the Subaru record laps.
- **AI pace check:** Subaru's production-car laps were 19:57 (2011, 113.6 mph; the film's on-screen 19:37.47 runs on the edited film, about 19 s shorter: docs/subaru-film-analysis.md) and 19:15.9 (2014, 117.5 mph). Our AI line is ~20:30, about 3 % slower than the 2011 road-tyre WRX. From 0.20.0 the 2011 film speed (data/subaru_2011_speed.csv) is a third AI pace reference through five bends where that car is faster (config/track.yaml ai.pace_reference). A modern GT3 or prototype should be well under 19 minutes.
- **Heights cross-check:** published highest point 422 m (1,385 ft); our ride-fused profile peaks at 426 m at the same place. Parliament Square "almost sea level": ours is 5.5 m. Both agree.

## Agreement with the film (`road_events.csv`)

All 28 corners linked to film rows agree. No published source contradicts a film row.

Changes the guides suggest:

1. **Crosby:** guides call the crest a jump. Raise severity from crest 2 toward a jump.
2. **Union Mills:** bikes leave the road over the bridge at ~100 mph. The film's 0.08 m bump is probably too small.
3. **Ballacrye:** "very fast jump" in two independent sources. Raise confidence to high.
4. **Quarry Bends:** sources disagree with each other on the surface (very smooth vs changing). Leave as is.

New items the film rows don't have:

- Glen Duff: crest where bikes lift the front wheel (inside the film's Ginger Hall to Ramsey bumpy section).
- Waterworks: bumpy.
- Camber: Appledene off-camber, Black Dub negative camber on the left-right, Sarah's Cottage awkward camber. Use these as per-corner crossfall overrides (currently 2.5 % everywhere).
- Windy Corner: cross-winds (scenery/flag only, rF2 has no track wind).

## Sources

All sources were read through search-engine excerpts only: every host below is blocked from the cloud build machine. Facts are short, in our own words, no text copied. Wording should be checked against the full page before any value is treated as exact.

| Id | Source | Kind | Terms / how used |
|---|---|---|---|
| MG | Rider's course guide by a multiple race winner, repost at daleymathison.wordpress.com/john-mcguinness-riders-tt-course-guide/ (c. 2013-15) | Rider, superbike | Copyright. Facts only (gears, markers, lines). |
| MS2 | "Description of Sectors, compiled from the Chief Sector Marshals' reports", Feb 2015 PDF, daleymathison.wordpress.com/wp-content/uploads/2013/08/descriptions-of-sectors-february-20151.pdf | Marshals | Copyright. Facts only (jumps, bumps, crests). |
| MS3 | Marshals' sector guides, iomttmarshals.com/course/ | Marshals | Copyright. Facts only. |
| W | Wikipedia, "List of named corners of the Snaefell Mountain Course" and corner articles | Encyclopaedia | CC BY-SA 4.0. Mileages are facts; no text reused. |
| BN | Bennetts BikeSocial, "Top 5 fastest corners" (bennetts.co.uk) | Magazine, bike data | Copyright. Speeds/lean only. |
| MS | Motor Sport Magazine, record lap ride-along (motorsportmagazine.com) | Magazine, bike GPS | Copyright. Speeds only. |
| GP | Jim Pearson, simulator driving guide for his Mountain Course track, jrpearson.com/README_and_DRIVING_GUIDE.pdf | Car (sim) | Copyright. Gears/braking advice only. The best car source; worth reading in full. |
| SU | Subaru record-lap press releases (prnewswire, supercars.net, ausmotive) | Car | Lap times, top speed, Bray Hill slide. |
| CK | Course place-name list with mileages and L/R, daleymathison.wordpress.com/tt-course-knowledge/ | Fan list | Facts only. |
| SI | siljasttknowledge.blogspot.com course-knowledge blog | Fan guide | Facts only. |
| PH18 | 2018 onboard-lap commentary (record-lap rider), added from the commentary pass | Rider, superbike | Facts only. |
| BL | Spectator blogs/forum posts (my-tt-lap-2007.blogspot.com, official forum) | Fan | Low confidence. |
| WR / GU / FO / RA | Spectator guides (westres.im, iomguru.com, Duke Travel), forum posts, a rider account of Ballaugh braking | Spectator | Low-medium confidence, used only where another source agrees. |

Not found: any published car pace notes for the full lap (no rally or car event runs it), any official newcomers' course notes online (newcomers get guided laps in person), any corner-by-corner speed trace.

## Worth doing on a machine that can reach these sites

Open these three in full and correct `data/pace_notes.csv` where an excerpt was wrong: the Pearson driving guide (GP), the marshals' sector PDF (MS2), and the rider's course guide (MG).

## 2008 circuit guide (CG08)

Source: the archived 2008 official circuit guide (web.archive.org copy of iomtt.com/TT-2008/Circuit-Guide): a rider's competitor guide (Steve Hislop, written mid-1990s) and a spectator guide, 13 sections each. Copyright; the text is kept privately in the project files and not in this repo. Only facts in our own words are used here, tagged `CG08`. The iomguide.com map pages gave image links only (copyright maps, reference only).

The track is for cars, so rider gears, speeds and lines are not used. Text about Windy Corner and Brandish predates the 2006/07 road changes, so it is ignored for shape.

### What went into the build

| File | Rows | What |
|---|---|---|
| `data/pace_events.csv` | +46 | 17 bumps/crests/jumps/steps, 13 dips/compressions, 9 adverse-camber stretches, 8 bumpy stretches, 4 slippery stretches, 1 abrasive, 1 smooth |
| `data/roadside_reference.csv` | +37 | markers and features (painted kerbs, yellow posts, 200 m boards, railings, walls, drains, memorial, shelters). Only rows with a known side and a drawable kind make geometry (Black Hut rock, Mountain Box fence); the rest are reference for the scenery |
| `data/pace_notes.csv` | +25 corners, 46 updated | new names: Selborne Drive, Snugborough, Wagon and Horses, Highlander, Greeba Bridge, Sartfell, Westwood, Douglas Road Corner, Alpine, Glen Tramman, Churchtown, Sky Hill, Milntown, Schoolhouse, Cruickshank's, Whitegates, Stella Maris, Tower Bends, 26th Milestone, George's Folly, Bungalow Bridge, Brandywell, Gob-ny-Geay and others |
| `pipeline/build_track.py`, `config/surfaces.yaml`, `config/materials.yaml` | 1 line each | new event `slippery_surface` -> material `tarmac_worn` (road_worn: Dry 0.97, Wet 0.74): Quarterbridge, Braddan Bridge, Parliament Square, Gooseneck |

Biggest single change: the Sartfell step (road rises 3-4 ft at the end of Cronk-y-Voddy Straight), 1.0 m guess, halved by `event_scale_long`.

Height events are applied across the full road width; the build ignores `side` for heights (Black Hut dip, Bungalow Bridge drains are inside-only in reality).

### Agreement with the film rows and earlier notes

Agrees: Ago's Leap, Quarterbridge approach kick (= Selborne Drive), Union Mills, Crosby, Barregarrow top and bottom, 13th Milestone, Rhencullen, Ballaugh Bridge, Ballacrye, Kerrowmoar jump, Ginger Hall to Ramsey bumpy (guide: "the bumpiest section"), Glen Duff crest, School House bus stop run-off, May Hill bumps and kerb, Ginger Hall white railings, Kate's drop, Governor's damp dip, Keppel Gate lines.

Differences:
1. **Smooth Mountain surface** starts at Stella Maris (~39,100 m) in the guide, at 41,450 m in the film rows. Added a `smooth_surface` row from Stella Maris (no surface effect yet).
2. **Ago's Leap** was levelled by the highway board after the 1990s; the film's 0.4 m crest stays.
3. **Glen Tramman** is a "90 degree left" in the spectator guide but the map line turns only ~10 deg at 34,710 m. The map shape there needs a check.
4. **Mountain Box**: spectator guide says sharp left, rider guide says a long right then three bends as one. Both fit the map (right approach, left at 46,160 m).
5. **Brandywell**: spectator guide "fast left-hander", rider guide approaches it as a right. The map has a right then the main left at 50,824 m.

## Landmarks for the scenery (not yet in config/landmarks.yaml)

From CG08, by station (film-caption positions): Noble's Park and St Ninian's school playing fields (top of Bray Hill), Bray Hill footbridge, Port-e-Chee meadow wall (right, Quarterbridge to Braddan), Jubilee Oak (inside, before Braddan Bridge), white railings at Braddan, Snugborough industrial estate hedges, Union Mills garage and post office, Glen Lough farm and campsite (left), Glen Vine motor museum, Crosby church hall (raised above the road), former Wagon and Horses (private house), the Highlander (restaurant), Greeba Young Men's Hall (galvanised), Ballacraine dairy and corner cottage, Tynwald Mills, Glen Moar garage, Glen Helen suspension footbridge and helipad near Sarah's, Cronk-y-Voddy farmhouse, cottage left before the top of Barregarrow, Kirk Michael bank and churchyard, Whitehouse cottages, cottage right at Rhencullen, Bishopscourt glen, Wildlife Park (Quarry Bends outside), Sulby crossroads, highway depot at Glen Duff, Glen Tramman water trough, Lezayre war memorial (Churchtown), Milntown (Pinfold) cottage, Schoolhouse playing fields, Raymotors, Ramsey bus station footbridge, Barrule Park entrance, Stella Maris house, Bob McIntyre memorial box, Tholt-y-Will junction, Brandywell, 32nd Milestone shelter, quarry workings past the 33rd, Hillberry 200-seat grandstand, Cronk-ny-Mona campsite entrance, Willaston footbridge, Signpost slip road, Bedstead railings.
