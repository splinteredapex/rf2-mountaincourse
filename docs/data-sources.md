# Data sources: what we use, what we don't, and why

Checked 6 December 2026. Licences change, so re-check before a public release.

**17 December 2026:** finding and fetching sources is the session's job (Chris); the verdicts below still decide what may be used (T-050).

**Updated 15 December 2026** (framework review). What changed since the 6 Dec check:
- **Mapillary is not used at all** (Chris, 13 Dec 2026), not even as reference.
- **Google Street View:** Chris sends his own screenshots of single places (signs, junctions, buildings) and they
  are used as reference for observation only: never committed, never traced, nothing copied into the track. That is
  the practice since 13 Dec and it differs from the 6 Dec verdict in the table below ("don't use, even to check").
  The terms question is open: decision card 5 in `docs/reviews/framework-review-2026-12-15.md`.
- **Films** are now the primary source for the roadside (CLAUDE.md), still reference only: `docs/film-survey.md`.
- **LiDAR:** Chris decided "no paid LiDAR" on 10 Dec; the question is asked again in
  `docs/real-world-data-plan.md` (a corridor only), which is now the plan for new data. The "Build plan" section
  below is the 6 Dec plan and is kept for the record.

**The one rule that makes most of this legal:** commercial aerial imagery (Esri, Bing, Mapbox) may be
traced **only to add data to OpenStreetMap**. So everything we trace goes into OpenStreetMap first,
and the build reads it back out under the ODbL. That gives us road edges, walls, hedges and kerbs
from 0.3 to 0.5 m imagery, legally, and improves the map for everyone.

## Verdict per source

| Source | Gives us | Licence | Use? | Tested on the island |
| --- | --- | --- | --- | --- |
| **OpenStreetMap** (via Overture Maps, or a Geofabrik extract) | Road line, junctions, buildings, walls, hedges, fences, gates, kerbs, crossings, signals, bus stops, lamps | ODbL 1.0 | **Yes, backbone** | Yes. See counts below |
| **Esri World Imagery + Wayback** | Aerial photos to trace edges, widths, walls, hedges | Proprietary. Tracing allowed for OSM edits | **Yes, via OSM only** | Not from the cloud (host blocked). Check in the OSM editor |
| **Bing aerial** | Second aerial source, different date | Proprietary. Tracing allowed for OSM edits since 2010 | **Yes, via OSM only** | As above. Reports say the OSM copy can lag Bing's own site |
| **Mapbox Satellite** | Third aerial source | Tracing allowed for OSM (2014 statement) | Yes, via OSM only | As above |
| **Isle of Man Government 2001 aerial** | Old high-res aerial, in OSM editors | Licensed by IoM Government for OSM | Only for walls that never move | No |
| **Copernicus DEM GLO-30** | Terrain, 30 m | Free, attribution | **Yes** (already used) | Yes |
| **Meta / WRI Canopy Height Maps v2** | Height of every tree and hedge, **1.2 m pixels** | CC BY 4.0 | **Yes, new** | **Yes.** Hedgerows and tree lines show clearly around Union Mills |
| **ESA WorldCover 2021** | Land cover classes, 10 m (tree, grass, crop, built, water) | CC BY 4.0 | Yes, for ground textures | Yes |
| **Microsoft ML building footprints** | Fills buildings OSM lacks | ODbL (via Overture) | Yes | Yes: 29 % of island buildings |
| **Sentinel-2 imagery** | Real ground colour at 10 m, by season | Free, attribution ("Contains modified Copernicus Sentinel data") | Yes, for terrain colour tint | Not yet |
| Mapillary street photos | Visual reference for walls, signs, kerbs | Photos CC BY-SA 4.0 | **No** (Chris, 13 Dec 2026) | n/a |
| **Geograph** photos | Georeferenced photos of the island, every 1 km square | CC BY-SA 2.0 | Yes as reference | Covers the Isle of Man. Host blocked from the cloud |
| **Wikimedia Commons** | Landmark photos, UK traffic sign drawings | Mixed, mostly CC BY-SA. Signs: Crown copyright, free to reproduce accurately | Yes | Host blocked from the cloud |
| **UK Traffic Signs Manual / TSRGD** | Exact sign and road marking dimensions | Crown copyright, Open Government Licence | Yes | n/a. Island uses UK-pattern signs |
| **DMRB (UK road design standards)** | Default crossfall (2.5 %), superelevation limits, verge and kerb sizes | Crown copyright, OGL | Yes, as defaults | n/a |
| **Poly Haven, ambientCG** | Textures, HDRI skies, some 3D models | CC0 (no conditions) | **Yes, first choice for materials** | n/a |
| **Chris's own photos and video** | Exact look of walls, kerbs, signs, race furniture; photo textures | Ours | **Yes, best source of all** | n/a |
| **Onboard lap videos (YouTube)** | What is beside the road, corner by corner | Someone else's copyright | Reference only: never use frames as textures | Handled in another thread |
| FABDEM (bare-earth 30 m) | Terrain without trees and roofs | CC BY-NC-SA. Commercial use needs a Fathom licence | **No**: the Sim Centre is a business. We get the same effect by subtracting canopy height from GLO-30 | n/a |
| Google Maps / Earth / Street View / 3D Tiles | Everything | Terms forbid creating content from it, including tracing and 3D models | **No tracing, no 3D, no pixels.** Since 13 Dec: Chris's own screenshots as reference only (see the update above; card 5) | n/a |
| IoM Government LiDAR (Bluesky 2013) | 0.5 to 2 m terrain and surface models | Commercial | Only if licensed: `docs/real-world-data-plan.md` source 2, card 2 | n/a |
| **NextGIS Data** (data.nextgis.com, region IM; Chris asked 19 Dec 2026) | A shop of ready-made GIS packs, 4 to 23 USD each: `osm` (base), `overture`, `msbld` (Microsoft buildings), `msrd` (Microsoft roads), `poi` (OSM, Overture, Foursquare, Wikidata), `heritage`, `dem` (Copernicus DEM), `sat` (Sentinel-2 mosaic), `landcover` (ESA 2021, Esri 2025, Dynamic World 2024) | The licences of its open sources | **Nothing to buy:** every pack is open data repackaged, and we already read the same sources direct and newer (OSM, Overture 2026-11-18 with Microsoft buildings and places, Copernicus GLO-30, Sentinel-2, WorldCover). It adds convenience, not detail: nothing finer than 10 to 30 m, nothing that is not in OSM. New to us and free at source if ever wanted: Foursquare OS Places and Wikidata heritage (names of shops and listed buildings), Esri and Dynamic World land cover | n/a. CHECKED 19 Dec from the site's product list |
| **Geofabrik** (geofabrik.de/maps, tools.geofabrik.de; Chris asked 19 Dec 2026) | OpenStreetMap services: tile and map hosting, custom styles, and free tools (OSM Inspector, Map Compare, Tile Calculator); the free daily island extract is at download.geofabrik.de | ODbL 1.0 (OSM) | **Nothing new:** all of it is OSM, our backbone already. Useful only as the same-day island extract after an OSM edit (row above), and OSM Inspector to find faults in the island's OSM data. Map Compare shows Google maps beside OSM: not to be traced | n/a |
| Copernicus Small Woody Features | Hedgerow maps | Free, but no Isle of Man coverage found | No. Canopy Height v2 does the job | n/a |

### What OpenStreetMap already has on the island (Overture release 2026-11-18)

- 46,543 buildings (71 % OSM, 29 % Microsoft ML). Only 16 have a height, so heights come from building type.
- 4,224 walls, 1,837 fences, 1,806 hedges, 1,094 gates, 308 kerb lines, 140 bollards.
- 1,665 crossings, 528 give-way and 438 stop lines, 155 signals, 927 bus stops, 127 street lamps, 3,914 power poles.
- 19,851 road segments, but only 21 carry a width and 7,185 a surface. **Road width is the biggest gap,**
  and tracing fixes it.

## Existing lap recordings (telemetry and GPS traces)

Checked 7 December 2026. Goal: real crests and dips on the parts of the lap Chris hasn't driven yet.
**Nothing usable can be downloaded and used as is.** The legal route is to ask people for their own files.

| Source | Downloadable? | Height quality | Terms | Use? |
| --- | --- | --- | --- | --- |
| Race bike data loggers (teams, riders) | No. Never published | GNSS height only, 10 to 25 Hz | Private | Only if a rider or team agrees to share |
| Official live tracking (NTT, race app) | No. Live positions only | Poor | Event terms | No |
| Broadcast telemetry overlays, Duke Video onboards | Video only | None | Copyright | Reference only |
| Strava activities, segments, heatmap | Only your own activities | Barometric on most bike computers | API agreement limits other athletes' data to that athlete, and bans AI use | **Not scraped.** A rider can export and send their own file |
| Komoot, RideWithGPS, Garmin Connect, Wikiloc | Export of others' tours is restricted | Mixed | Terms forbid redistribution beyond the export button | Same: only files the owner sends us |
| OpenStreetMap public GPS traces | Yes, from openstreetmap.org (blocked from the cloud) | Mixed, many have no height | Licence of traces never clearly settled | Not used for the Sim Centre build |
| Mapillary capture tracks | API (blocked from the cloud) | Phone GNSS only: too noisy | Tracks said to be unrestricted | No: height too poor to help |
| Wikipedia "named corners" GPX | Yes | No heights, corner points only | CC BY-SA | Yes, for corner names and stations |
| Assetto Corsa / other game versions | n/a | Heights from Google | Someone else's work, Google-derived | No |
| Published videos of other games of the course | Video only | None | Copyright | Technique only (how a roadside is drawn: `game-video-2018-technique.md`); never for where things are, and nothing copied or traced |
| Isle of Man Government contours and 20 m DTM | Paid product | Better than 30 m in places | Commercial licence | Only if bought or granted with the LiDAR |

**What we do instead:**
- `pipeline/import_gpx.py` turns any GPX file into extra passes for `fuse_drives.py`, alongside Chris's drives.
- Best files come from cyclists: Garmin and Wahoo bike computers record barometric height every
  second, and riders often do the lap both ways. Tested on simulated rides: 3 passes agree to
  0.11 m, overall error 0.17 m. At cycling speed a point lands every 8 m, so features shorter
  than about 40 m (a sharp kerb-top bump) come out softened by up to half.
- Ask in writing and keep the reply: "Can we use your GPX of the Mountain Course to build the road
  heights for a free sim track? We'll credit you." Clubs worth asking: Isle of Man cycling clubs
  and sportive organisers who ride the course, and riders or marshals known to the Sim Centre.

### Shared rides in use

Consent: Chris confirmed on 2026-12-07 that all riders agreed to their files being used for this
project. Raw GPX files stay in the private project files (`rides/gpx/`), not in this public repo,
because they show where and when people rode. Only the fused height profile is used in the build.

| File (RideWithGPS) | What it is | Used? |
| --- | --- | --- |
| Trip 412649975, 13 Sep 2026 | Real ride, full lap clockwise, 1 s / 7 m spacing, barometric heights | Yes |
| Trip 413127300, 15 Sep 2026 | Real ride, full lap clockwise, 1 s / 5 m spacing, barometric heights | Yes |
| Trip 416675903, 30 Sep 2026 | Real ride, full lap clockwise, 2 s / 10 m spacing, barometric heights | Yes |
| Trip 424962600, 6 Nov 2026 ("gravel") | Real ride, full lap clockwise plus off-course detours (dropped), 3 s / 15 m spacing, barometric | Yes |
| Trip 424974999, 6 Nov 2026 ("indoor") | Virtual ride on a trainer: positions and heights come from the training app's course model, height never changes when stopped, 159 km/h peaks | No: not a measurement, and the app's data isn't the rider's to give |
| Route 385980 | Drawn route, no timestamps, heights from a terrain model, points 64 m apart | No |

Result (fused 2026-12-07): **60.7 of 60.75 km covered, 60.5 km by 3 or more rides.** Rides agree to a
median 0.6 m after alignment; leaving any one ride out moves the shape by 0.15 to 0.32 m.
The biggest open-data errors fixed: Glen Helen (open data up to 25 m too high, treetops in the glen)
and a fake 12 m hump on Sulby Straight. Limit: all four rides go clockwise, so barometer lag is not
cancelled; one anticlockwise ride would fix that. Fusing GPX rides needs `drives.max_gap_s: 30`
(cyclists' devices pause and record every 2 to 3 s). **13 Dec:** the lag is now removed per ride (1.5-8 s, measured against Chris's car runs; `drives.ride_lag_s`), and the car runs join the fuse (`docs/car-run-20261213.md`).

## The gaps, and how each is filled

| Gap | Source | How |
| --- | --- | --- |
| Road edges and width | Esri/Bing tracing into OSM | Draw `area:highway` polygons or kerb lines, or tag `width=*` per stretch. Build reads them; 7 m stays only as a fallback |
| Camber and crossfall | No open data exists | DMRB default 2.5 % crown, superelevation on bends from the curve radius, hand overrides per corner from onboard reference. A bike onboard can't give camber (the rider leans); a car onboard roughly can |
| Kerbs | OSM `barrier=kerb` + tracing + onboard | Kerb type from photos; position from tracing |
| Walls and hedges | OSM (4,224 walls, 1,806 hedges) + Canopy Height v2 + tracing | OSM line where it exists. Where it doesn't, a long thin strip in the canopy map 1 to 3 m tall along the road = hedge |
| Trees | Canopy Height v2 | Place trees at canopy peaks, scaled to measured height. Woods from WorldCover |
| Buildings | Overture footprints | Height and roof from building type (house: 2 storeys, pitched). Hand-built hero buildings for landmarks |
| Building appearance | The films, own photos, Geograph (reference) | Manx render, slate roofs, stone: a small set of CC0/own materials picked per building type |
| Signs and street furniture | OSM points + Traffic Signs Manual + onboard | Generated from OSM; sign faces from Crown copyright drawings |
| Road heights before Chris has driven a section | Shared cyclist GPX files | `import_gpx.py`, fused with the drives |
| Terrain beyond 30 m | GLO-30 minus canopy + drives | Subtract canopy height (it is a surface model with trees in it), force the road corridor to the drive profile, blend outwards |
| Ground textures | WorldCover classes + Sentinel-2 colour + CC0 materials | Class picks the material, Sentinel-2 tints it so fields and moorland have the real colour |
| Race furniture (bales, air fence, marshal posts) | Onboard video + own photos | Hand-placed by station and offset, in the hand-made layer |

## Build plan (adds to the existing phases)

1. **Now, automatic:** add Canopy Height v2 and WorldCover to `fetch_data.py`; build the OSM scenery
   layer (buildings, walls, hedges, furniture) from Overture. The commute build goes first.
2. **Chris, a few evenings per section:** trace road edges, missing walls and hedges in the OSM
   editor on Esri imagery (Wayback for a leaf-off date). Map only what is really there; OSM rules
   forbid inventing features. Edits reach Overture in the next monthly release, or download the
   island extract from Geofabrik on your PC for same-day builds.
3. **Chris, when out driving or walking:** photos of wall types, kerbs, verges, signs and road
   surface, square-on and in flat light. These become our own textures.
4. **Me:** materials from CC0 libraries plus your photos; sign generator from the Traffic Signs Manual.
5. **Chris or the Sim Centre:** ask local cyclists for their own GPX files of the course (wording above).
6. **Later:** LiDAR if the Department of Infrastructure agrees (v3).

## Licence obligations

- The **finished track** is an ODbL "Produced Work": it needs the credit
  "© OpenStreetMap contributors, ODbL" but the track itself does not have to be open.
- Data files we **publish** that are built from OSM (for example `data/course_centreline.csv` in this
  public repo) are a derivative database and must stay under ODbL.
- Credits for the mod readme:
  - Map data © OpenStreetMap contributors, Microsoft, via Overture Maps (ODbL 1.0)
  - Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved
  - Canopy height: Meta and World Resources Institute, CC BY 4.0
  - Land cover: ESA WorldCover 2021, CC BY 4.0
  - Contains modified Copernicus Sentinel data (year)
  - Traffic signs are Crown copyright
  - Any CC BY-SA photo used as a texture: photographer name and licence

## What could not be checked from the cloud

These hosts are blocked here: openstreetmap.org and its wiki, Esri's imagery metadata, Mapillary,
Geograph, Panoramax, KartaView and Wikimedia Commons. Imagery resolution and Mapillary coverage on
the island need a look in a browser (open the OSM editor at Union Mills and switch backgrounds).
