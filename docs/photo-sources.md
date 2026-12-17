# Geolocated photo sources for the Mountain Course

What this is for: placing and checking landmarks, buildings, walls, hedges, kerbs, road surface and
signs, and (where the licence allows) painting real pixels into textures.
Tool: `pipeline/fetch_photos.py` builds `photo_index.csv`, one row per photo, keyed to course station.

**Updated 15 December 2026:** Mapillary is not used (Chris, 13 Dec 2026): ignore its rows below and do not pass
`mapillary` to the tool (the code still lists it; removing it is in the framework review's follow-ups). Street View:
only Chris's own screenshots, as reference (`docs/data-sources.md`, update of 15 Dec).

## Rules (same as docs/data-sources.md)

- **Reference use** (looking, measuring, matching colours and shapes) is fine for every source below.
- **Pixels in a texture** need a licence that allows reuse: CC0 / public domain, CC BY, CC BY-SA,
  Etalab 2.0. Credit the author in the mod's credits file. CC BY-SA: the texture built from it is
  share-alike too (release that texture under CC BY-SA). The rest of the mod is not affected.
- **Never**: NC (non-commercial) or ND (no-derivatives) photos in textures, Google Street View /
  Maps / Earth for anything, press or museum photos without a written licence.
- `photo_index.csv` column `texture_use` applies this rule per photo.

## Register

| Source | What it has on the course | Location data | Licence | Texture use | Access |
|---|---|---|---|---|---|
| **Geograph Britain and Ireland** | Expected best single source. Island is on the GB grid (SC squares); hand-placed photos of buildings, walls, bridges, corners, signs, often titled by place name | Grid ref of subject and camera, view direction, date, title + description | CC BY-SA 2.0 (all photos) | Yes, attribution + share-alike | API: free key per project (`GEOGRAPH_KEY`); keyless feeds limited |
| **Wikimedia Commons** | Landmarks (churches, pubs, bridges, grandstand, memorials, Creg-ny-Baa, Bungalow, Ramsey Hairpin), many TT race photos | Camera lat/lon, sometimes heading | Mixed, per file (mostly CC BY-SA, CC BY, PD) | Per file (column `texture_use`) | Public API, no key |
| **Mapillary** | Street-level sequences driven/ridden along the road: kerbs, walls, verges, road surface, signs, continuous | lat/lon, compass heading, date; 360° where captured | CC BY-SA 4.0 | Yes, attribution + share-alike (blur faces/plates already applied) | Free client token (`MAPILLARY_TOKEN`) |
| **Panoramax** | Open street-level (French-led, growing); little on the island so far | lat/lon, azimuth, date | Per instance: CC BY-SA 4.0 or Etalab 2.0 | Yes | Public API, no key |
| **KartaView** | Older street-level sequences (ex-OpenStreetCam), patchy | lat/lon, heading, date | CC BY-SA 4.0 | Yes | Public API, no key |
| **Flickr (Creative Commons + geotag)** | Large volume of TT spectator photos at corners, race-day furniture (bales, air fences, marshal posts) | Camera lat/lon (accuracy varies), date | Per photo; only CC BY / BY-SA / CC0 / PD usable in textures, NC common | Per photo | Free API key (`FLICKR_KEY`) |
| Manx National Heritage / iMuseum | National Photographic Archive, historic TT | Place names in captions | Rights reserved, often a third-party photographer | No (reference only, or written licence) | Website only |
| Isle of Man Government surveys | Aerial surveys 1964 to 2018; 2001 set licensed for OSM tracing | Orthophoto | Sold (2001: OSM tracing only) | No | Mapping shop |
| LandScope / Orbit GT mobile mapping (commercial) | 360° survey of the whole TT and Southern 100 courses, commissioned by IoM Government | Survey-grade | Commercial | Only under a paid licence | Ask the vendor |
| Google Street View / Maps | Everything | | Terms forbid | **Never** | |

## Access from here

All photo hosts are blocked from the cloud sessions. `fetch_photos.py` therefore runs in GitHub Actions
(`.github/workflows/photo-index.yml`) or on Chris's PC; it is plain Python (numpy, pyproj) and runs
the same on Windows:

    pip install numpy pyproj
    python pipeline/fetch_photos.py --out photos --corridor 250 --download

Keys are optional. Without one a source is skipped; each one adds coverage:
- Geograph: register at geograph.org.uk, then "API key" in your profile -> `set GEOGRAPH_KEY=...`
- Mapillary: mapillary.com/dashboard/developers -> new app -> client token -> `set MAPILLARY_TOKEN=...`
- Flickr: flickr.com/services/apps/create -> non-commercial key -> `set FLICKR_KEY=...`
In Actions, add them as repository secrets with the same names.

## photo_index.csv

| column | meaning |
|---|---|
| source, id | library and its photo id |
| station_m | metres from the start line along `data/course_centreline.csv` (same stations as the film log) |
| side, offset_m | L/R of the driving direction, metres from the road centre (negative = left) |
| road | road name at that station |
| lat, lon | camera position (WGS84) |
| heading_deg, looks | camera bearing, and where it points relative to the driving direction (ahead / behind / left / right / towards course) |
| date, title, description, author, licence | as published |
| texture_use | `yes, with attribution [+ share-alike]` or `reference only` |
| page_url, image_url, file | photo page, image, local file under `photos/img/` when downloaded |

Street-level sequences are thinned to one frame per 20 m per direction.

## Recommendation

1. **Landmarks and buildings (PR 10 scenery):** Geograph first, Commons second. Search the index by
   station around each `config/landmarks.yaml` entry; titles carry the corner/building names. Correct
   the ESTIMATED looks (wall colour, roof, tower heights) from these.
2. **Walls, hedges, kerbs, verges, road surface:** Mapillary sequences (continuous, heading known,
   `looks = ahead` frames match the driver's view). Needs the free token.
3. **Textures:** pixels only from `texture_use = yes` rows; prefer close, square-on, overcast photos
   (Geograph detail shots of Manx stone walls, slate roofs, whitewash). Keep the CC0 base materials
   (Poly Haven / ambientCG) and use these photos for colour matching and decals; any texture that
   uses Geograph/Mapillary pixels is released CC BY-SA and credited in `credits.txt`.
4. **Race-day items:** Flickr CC photos at named corners (bales, air fences, marshal huts); reference
   only unless the licence column allows.

## Reference pack of 17 December 2026 (T-050)

For what the onboard films cannot show: junctions from above, side roads, building fronts and wide views. It lives in
`work/refpack/` (private, not in git). Look here before searching again.

| Path | Holds | Source and licence |
| --- | --- | --- |
| `osm/iom.osm.pbf`, `osm/places.json` | The island's map, and everything mapped within 160 m of 12 places | OpenStreetMap, Geofabrik extract fetched 17 Dec 2026, ODbL 1.0 |
| `plans/<place>.png` | Scaled plan, 200 m square, our line and stations in blue | Drawn by us from the map |
| `lap/<first station>.png` | The whole lap: 243 sheets, one per 250 m, 300 m square, our line and stations in blue | `tools/map_sheets.py`, same map |
| `mountain_views.csv` | Hills, towns and capes in line of sight from 11 Mountain viewpoints, with bearing and distance | ESTIMATED: Copernicus 30 m height model, which includes trees and houses |
| `dem/` | Height tiles for Scotland, Cumbria, Wales and Ireland, for the skyline across the sea | Copernicus DEM GLO-30, free with attribution |
| `photos.json` | Every open photo found near 16 places: author, licence, date, page | Wikimedia Commons, with many Geograph photos among them |
| `photos/<place>/`, `credits.csv` | The chosen photos and their credits. Download began 17 Dec; the site allows only a few at a time | As listed per photo, mostly CC BY-SA 2.0 |

- A position from the map is marked MAP: volunteers placed it. Check it in a film before calling it SEEN.
- Many "photos" on Commons are copies of Mapillary pictures. They are left out (Chris, 13 Dec 2026).
- Commons answers a fast download with "wait 600 seconds". Keep to that.
- **What the map is good for:** where junction arms, side roads, buildings, footways, crossings and signals are. **What it is
  not good for:** the roadside edge. Within 15 m of our line it holds only 4.5 km of wall, 6.8 km of fence and 0.7 km of hedge for
  about 121 km of roadside, and hardly any road width. The films stay the source there.
