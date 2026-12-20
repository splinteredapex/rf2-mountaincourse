# v16q lap captures against the films (11 Dec 2026)

Captures: `out/capture/drive_20261211_2129_20261211_2129/` (571 stills, one every 2 s, three screens each).
Read-only review; nothing was changed except this file.

## Method and limits

- **Station of each still**: time of the still (`chunks.csv`) matched to `out/rf2_state_20261211_2129.csv`, then
  lap distance minus 160 m, then built station to map station with `build/lap/centreline.csv`. 515 of 571 stills
  have a station; the first 55 are the grid before the log started.
- **The capture is not a full lap.** It runs from the grid to 38,410 m (Ramsey, exit of Parliament Square), where the
  car stopped at the invisible wall (`c019_005` to `c019_028` all sit at 38,400 to 38,410 m). **Nothing from
  Cruickshank's to the finish (the Hairpin, the whole Mountain, Creg-ny-Baa, Hillberry, Signpost, Governor's) is in
  these stills**, so none of that is reviewed here.
- **No still at the apex of Ballacraine**: the chunk change falls there (`c008_030` at 12,183 m, `c009_001` at
  12,342 m). Chris's Ballacraine item cannot be checked from these stills.
- **Sample**: 105 stills looked at, each on a sheet with the film frame of the same map station: every fourth still
  from `c004_010` to `c019_004`, plus every still at the Grandstand, Bray Hill, Quarterbridge, Braddan, Union Mills,
  Crosby, Glen Helen, Kirk Michael, Ballaugh, Ginger Hall and Parliament Square.
- **Films**: F23 = the 2023 360-degree lap (`work/video_2023/frames`, `frames_placed.csv`, race day, placed to
  roughly 20 to 60 m); Hickman onboard for the first 1.2 km (after that the film cuts to a helmet camera); the
  open-roads slow lap (`work/car/frames_placed.csv`) for the rest. **The slow lap placing drifts by up to a few
  hundred metres** (its own captions disagree with F23 at Glen Vine and Crosby), so it is used for character only.
- Marking: **[seen]** = read from the still and an F23 or Hickman frame at the same station; **[est]** = judged from
  the still alone, from the slow lap, or from general knowledge of the course.
- Severity: **B** breaks immersion, **N** noticeable, **M** minor. Stream: **A** road/edges/junctions/sea,
  **B** crowd/barriers/furniture/lamps, **C** look/textures/vegetation, **D** iconic buildings.
- Not judgeable from stills: bumps (Glen Helen onwards), frame rate, pop-in while moving, load time.

## Chris's items: confirmed or not

| Item | Verdict | Evidence |
| --- | --- | --- |
| Invisible wall at Ramsey | **Confirmed** [seen] | 24 stills stuck at 38,400 to 38,410 m under the grey footbridge (`c019_004` shows it ahead). Already fixed in `52aadab`. |
| Give-way lines protrude | **Confirmed** [seen] | `c013_007`, `c013_008` (Kirk Michael, 22,909 to 22,969 m): a give-way triangle and double dashed line lie in the middle of the course; F23 f_0480 shows only centre dashes there. Also `c005_012` (2,129 m) and `c006_026` (5,981 m), where the dashes sit inside the running lane. |
| Crowd too close to the road | **Confirmed, the worst single fault** [seen] | Standing rows on the verge or kerb with nothing in front: `c005_008`, `c005_012`, `c006_010`, `c007_010`, `c007_012`, `c008_002`, `c008_026`, `c009_004`, `c009_008`, `c012_006`, `c014_026`, `c014_027`, `c015_024`, `c016_018`, `c018_026`, `c018_029`. F23 at the same stations shows nobody, or people behind a wall, fence or yellow barrier. |
| Lamp-post tops poor | **Consistent, weak evidence** [est] | `c019_001`, `c013_028`, `c006_010`: a plain pole with a flat bar; no lantern shape. Few lamps are close enough in the stills to judge. |
| Drop off the road edge at Glen Helen | **Partly confirmed** [est] | `c010_002` (14,724 m), `c010_014`, `c010_018`: behind the low outside wall the tree crowns start at road level, so the ground falls away at once with no bank. F23 f_0308 and f_0327 show a fenced bank and a car park at road level. |
| Road lightly bumpy from Glen Helen | **Cannot tell from stills** | Not visible in a still. |
| Quarterbridge looks wrong | **Confirmed** [seen] | `c005_006` to `c005_009`: one narrow lane, no roundabout domes or islands, a black bus-shaped board and a lime box in the junction mouth, crowd in the junction. F23 f_0057, f_0058: four marked lanes, two mini-roundabouts, an island with a bollard, red boards in front of the pub on the outside. |
| Braddan looks wrong | **Confirmed** [seen] | `c005_018` to `c005_021`: no church, no oak on its island, no black-and-white kerbs; a lumpy blue mass on the outside. F23 f_0077, f_0079: dark-blue banners both sides, kerbs, red-brick building, church tower. |
| Low-polygon bushes | **Confirmed** [seen] | Hedges are flat-topped boxes up to 6 m with one repeating leaf tile (`c006_018`, `c011_020`, `c015_024`, `c018_006`, `c018_018` with a cut-off end). Tree crowns are a few large flat leaves (`c010_010`, `c010_013`). |
| Tarmac grain repeats | **Confirmed** [seen] | Even salt-and-pepper grain everywhere, no patches, seams or wheel tracks (`c004_027`, `c004_028` left screens, `c018_018`). Films show patched, two-tone tarmac. |
| Blue barriers thin, no ends; few red-and-white | **Confirmed, and worse than described** [seen] | Two kinds: a free-standing curved blue sheet with open ends on the grass (`c005_028`), and a huge lumpy blue mass with a blocky texture (`c005_020`, `c005_024`, `c008_030`, `c010_010`, `c016_026`). F23 shows blue sheeting on fences (f_0308) and red-and-white blocks at 15 or more places where the build has none (list below). |
| Footbridges carry no hoardings | **Confirmed** [seen] | `c019_004` (Ramsey): a plain grey slab with a thin strip. Hickman at 14 s (St Ninian's) and F23 f_0784 show lattice bridges with a full-width banner. |
| Grandstand | **Confirmed** [seen] | `c004_010`, `c004_014`, `c004_016`: the crowd is a flat picture on white panels, a 3 m wall of giant stones on the pit side, a red-and-black striped tower. F23 f_1266: white control tower, low pit wall, tiered stand, scoreboard. |
| Ginger Hall | **Confirmed** [seen] | `c016_025`, `c016_026`: no hotel on the outside; a blue mass on the inside, a crowd row in front of a brown fence. F23 f_0655, f_0657: white three-storey hotel on the outside, blue boards, yellow barriers with the crowd behind. |
| Ballacraine | **Not checkable** | No still at the corner (see limits). `c008_030` on the approach shows a blue mass on the right and no building. |
| The Crosby | **Confirmed** [seen] | `c007_008` to `c007_010` (7,446 to 7,676 m): houses set back behind walls, a hedge block cutting through a white wall, no pub. F23 f_0164, f_0167: buildings tight to the road on both sides, then the white pub with a fenced, bannered enclosure. |
| Braddan church | **Confirmed** [seen] | Not in any of `c005_018` to `c005_024`. |
| Parliament Square | **Confirmed** [seen] | `c018_029`, `c018_030`, `c019_001`: pale boxes, a lawn in the square, crowd loose on the paving. F23 f_0774 to f_0780: petrol station canopy on the left, grey hall on the right, pub, shopfronts, red-brick garage, bus station with red doors. |
| Curraghs Wildlife Park | **Confirmed** [est] | `c015_018`, `c015_020` (29,351 to 29,513 m): hedge, bank and one white cottage; no entrance, signs or car park. Slow lap shows the entrance and sign boards near here. |
| The Mitre, Kirk Michael | **Confirmed** [seen] | `c013_007`, `c013_008`: detached white houses and a stone gable; a black board fills the right screen. F23 f_0482: long white pub on the right of the bend with hanging signs and a forecourt. |
| Sea visible down Bray Hill | **Not confirmed in these stills** [seen] | `c004_025` to `c004_028` (732 to 1,009 m): the horizon is an olive hill. A pale band between the roofs and the hill at 732 m could read as water. It may show between stills. |
| Colours vivid, "1997" | **Confirmed** [seen] | Every still: lime and emerald greens, orange brick, pink roofs, against F23's dark olive hedges and grey-brown stone. |

## Findings by area

### Road and paint (stream A)

| Still | Station, place | Problem | Sev |
| --- | --- | --- | --- |
| `c013_007`, `c013_008` | 22,909 to 22,969, Kirk Michael | Give-way triangle and double dashes in the middle of the course [seen, F23 f_0480] | B |
| `c005_012`, `c006_026` | 2,129; 5,981 | Side-road dashes run inside the running lane [est] | N |
| `c005_006` to `c005_009` | 1,900 to 1,966, Quarterbridge | No lane lines, roundabout rings or islands; road far narrower than F23's four lanes [seen] | B |
| `c015_024`, `c005_020`, `c014_014` | Quarry Bends, Braddan, Alpine | No black-and-white kerbs; F23 f_0605, f_0077, f_0544 show them [seen] | N |
| `c015_008`, `c015_016`, `c011_020` | 28,532 to 29,189; 18,559 | 2 to 3 m mown-lawn verge each side; F23 has hedge or bank at the edge line [seen] | N |
| all | lap | One even tarmac, no patches, joins or wheel tracks; no dappled shade in tree tunnels (`c005_012`, `c009_008` against F23 f_0065, f_0266) [seen] | N |
| `c018_006` | 36,278 | Tree shadows on the road are hard-edged triangles [seen] | M |

Good: double yellows on Bray Hill, double whites at Crosby, the buff band at Kirk Michael, the Ramsey cycle lane and
skid marks all match the films.

### Edges, verges and terrain (stream A, textures C)

| Still | Station, place | Problem | Sev |
| --- | --- | --- | --- |
| `c004_010`, `c006_002`, `c007_008`, `c013_004` | lap | Stone walls: one hexagonal "crazy paving" pattern with stones 0.5 to 1 m across. Manx walls are small flat slate courses (F23 f_0021, f_0164) [seen] (C) | B |
| `c006_014`, `c006_018`, `c010_002`, `c011_012`, `c012_022` | lap | Sod banks use the same hexagon pattern in bright yellow-green; reads as green paving [seen] (C) | B |
| `c006_026`, `c007_004`, `c008_018`, `c014_022`, `c016_026` | 5,981; 6,997; 11,240; 27,175; 32,568 | Long blank pale panels with a stretched stain texture where F23 shows stone wall, rendered wall or hedge [seen] | B |
| `c018_026` | 37,970, Lezayre Road | 3 m hedge on the left; F23 f_0770 shows houses with low garden walls on both sides [seen] | N |
| `c007_024` | 9,132, Highlander | 60 m bright orange brick wall on the left; F23 f_0190 shows hedge and a dark gatepost [seen] | N |
| `c011_028` | 19,249, Handley's | Plain white slab wall, 2 m by 30 m; not in F23 f_0403 [seen] | N |
| `c013_028` | 24,670, Rhencullen | Straw-bale texture used as a 2 m wall for 40 m [est] | N |
| `c011_004`, `c017_004` | 17,222; 33,290 | Land beyond the edge is a flat even green with no field walls, gates or colour change; F23 f_0364 shows rough moor and banks [seen] | N |
| `c010_002`, `c010_014` | Glen Helen | Abrupt drop behind the outside wall (see table above) [est] | N |
| `c016_022` | 32,323, Sulby Bridge | No parapet visible on the left; F23 f_0651 has a bannered parapet [seen] | N |
| `c014_027` | 27,467, Ballaugh Bridge | No hump, parapets or white railings recognisable [est] | B |

### Vegetation (stream C)

| Still | Problem | Sev |
| --- | --- | --- |
| `c006_018`, `c011_020`, `c015_024`, `c018_006` | Hedges are sheer boxes with flat tops and square ends, 3 to 6 m, one leaf tile [seen] | B |
| `c018_018`, `c007_008` | Hedge blocks end in a cut face, or pass through a building wall [seen] | N |
| `c010_010`, `c010_013`, `c009_016` | Crowns are a few large flat leaves in lime; trunks have a blocky texture [seen] | B |
| `c012_030`, `c010_010` | Stray pieces: a red-and-blue scrap on the bank, a pale shard in the trees [seen] | M |
| lap | Greens far brighter and yellower than F23; no dark under-canopy [seen] | B |

### Buildings and landmarks (stream D)

Beyond the table above:

| Still | Station, place | Problem | Sev |
| --- | --- | --- | --- |
| `c013_012` | 23,287, Kirk Michael | Detached houses behind walls with gaps; F23 f_0488 shows an unbroken terrace on the pavement edge [seen] | B |
| `c007_020` | 8,761 | No building; F23 f_0182 shows a white cottage with a red door at the road edge on the right [seen, station within 60 m] | N |
| `c006_006`, `c013_012`, `c018_030` | Union Mills, Kirk Michael, Ramsey | Stone houses use a speckled noise texture; render is pale green with stains; roofs pink [seen] (C) | N |
| `c005_024` | 2,864 | Row of houses on the left; F23 f_0086 shows only trees [seen, station within 60 m] | M |
| `c014_027`, `c014_022` | Ballaugh | Flat brown and pale rectangles on walls (untextured doors or panels) [seen] | N |
| `c014_030` | 27,621, Ballaugh | No pub on the right, no white hotel with boards on the left (F23 f_0567) [seen] | N |

### Race furniture and crowd (stream B)

| Still | Station, place | Problem | Sev |
| --- | --- | --- | --- |
| see table | lap | Crowd on the kerb or verge, unprotected | B |
| `c006_010`, `c012_006`, `c016_018`, `c018_026` | lap | Each figure has a white vertical line down its middle (seam of a mirrored card) [seen] | N |
| `c007_012`, `c009_004`, `c016_025` | lap | Figures near the camera are stretched or 2.5 m tall; two cards overlap (`c012_030`) [seen] | N |
| `c011_028`, `c013_028` | 19,249; 24,670 | A black spike through a figure or wall (a card seen edge-on) [seen] | M |
| `c010_014` | 15,530, Glen Helen | No crowd; F23 f_0327 shows the biggest crowd of the section behind yellow barriers [seen] | N |
| `c005_020`, `c005_024`, `c008_030`, `c010_010`, `c016_026` | lap | Blue mass, 2 to 3 m high, blocky texture | B |
| `c005_028` | 3,226 | Blue sheet standing alone on the grass, ends open | N |
| `c009_008`, `c014_022`, `c014_014` | 12,858; 27,175; 26,409 | Red-and-white striped pillars about 2 m wide and 4 m high; F23 has post padding under 1 m wide [seen] | B |
| `c019_001`, `c013_007` | Ramsey, Kirk Michael | Crowd barriers are lime, rust-speckled and head-high; F23's are yellow and waist-high [seen] | N |
| missing | 4,118; 5,981; 12,553; 15,311; 15,775; 22,909; 29,808; 32,520; 38,254 | No red-and-white blocks where F23 or the slow lap shows them (Union Mills, Ballagarey, Ballaspur, Glen Helen, Sarah's, Kirk Michael, Quarry Bends, Ginger Hall, Ramsey) [seen] | N |
| missing | 12,553 | No white air fence on the wall; F23 f_0258 [seen] | N |
| `c009_024`, `c011_020` | 14,034; 18,559 | Board runs on open road where F23 f_0291, f_0390 show none [seen] | M |
| `c004_016`, `c004_024`, `c009_024`, `c005_006`, `c011_020` | lap | Boards carry real brand marks (energy drink, helmet, tool, motorcycle, tyre and oil makers). Project rule: no brand art, and partner boards stay in `private/`. **Check these are not in the public release zip.** | N (rule) |

### Signs and street furniture (stream B)

| Still | Problem | Sev |
| --- | --- | --- |
| `c006_026`, `c010_026` | Blank black square board on posts [seen] | N |
| `c005_028`, `c008_010`, `c010_013`, `c012_014` | Plain white or pale cubes on the pavement or verge [seen] | N |
| `c004_028`, `c005_007` | Grit bins are lime and about 1.5 m; the slow lap shows small yellow ones [est] | M |
| `c006_010` | Street-name sign about 4 m wide [est] | M |
| `c008_030`, `c018_014` | Speed signs lack the yellow backing boards of F23 f_0247, f_0748 [seen] | M |
| `c010_018` | White cone-shaped object on a pole [seen] | M |
| `c018_029` | No direction signs or signals at Parliament Square as F23 f_0774 [seen] | N |

### Sky, lighting, colour and distance (stream C)

- Greens, brick and roofs over-saturated everywhere (B). [seen]
- Crowd, walls, hedges and buildings cast no shadow; only trees do (`c016_018`, `c013_012`). Everything looks pasted on (N). [seen]
- Hills are smooth single-colour mounds (`c011_012`, `c016_022`); F23 shows brown moor, field patterns and plantations (N). [seen]
- Sky is fine. No haze with distance: far hedges are as bright as near ones (M). [est]

### Performance hints

- No missing-object holes or obvious pop-in in any still; far houses and trees are drawn (`c006_022`, `c004_027`).
- Crowd rows are long and dense where F23 has nobody (`c008_026`, `c012_006`); removing them saves objects as well as fixing immersion.
- The blue masses and striped pillars are large simple shapes; replacing them is cheap.

## The 15 highest-value fixes

| # | Fix | Stream | Likely generator |
| --- | --- | --- | --- |
| 1 | Crowd only behind a wall, bank, fence or barrier, set back at least 1.5 m; none on fast open verges; add Glen Helen | B | `pipeline/crowds.py`, `config/crowds.yaml`, `data/viewing_spots.csv` |
| 2 | Stone wall and sod bank textures: small coursed slate, earth-and-grass bank, no hexagons | C | `pipeline/texgen.py`, `pipeline/textures.py`, `config/materials.yaml` |
| 3 | Colour: pull greens, brick and roofs to the film values | C | `pipeline/texgen.py`, `pipeline/vcol.py`, `pipeline/ground_tint.py` |
| 4 | Hedges: irregular top and face, rounded ends, lower, no cut ends or passing through walls | C | `pipeline/scenery.py`, `config/scenery_style.yaml` |
| 5 | Replace blue masses and loose sheets with sheeting on a fence, with ends and thickness | B | `pipeline/dressing.py`, `config/dressing.yaml` |
| 6 | Blank pale panels: give every wall a real material, or use the surveyed edge | A | `pipeline/scenery.py`, `data/roadside_survey.csv` |
| 7 | Give-way and side-road paint clipped to outside the course edge line | A | `pipeline/markings.py` |
| 8 | Quarterbridge and Braddan: lanes, roundabout rings, islands, kerbs, church, oak | A, D | `pipeline/markings.py`, `pipeline/landmark_models.py`, `config/landmarks.yaml` |
| 9 | Landmark buildings: Grandstand and tower, the Crosby, the Mitre, Ginger Hall, Ballaugh Bridge and pub, Parliament Square, Wildlife Park entrance | D | `pipeline/landmark_models.py`, `pipeline/landmarks.py`, `config/landmarks.yaml` |
| 10 | Tree crowns: smaller leaves, darker, shaded underside | C | `pipeline/trees.py` |
| 11 | Red-and-white blocks at the nine places listed; striped pillars cut to post-padding size; air fence at Ballaspur | B | `pipeline/dressing.py`, `config/dressing.yaml` |
| 12 | Village streets as unbroken terraces at the pavement edge (Kirk Michael, Crosby, Lezayre Road) | D | `pipeline/scenery.py`, `data/roadside_survey.csv` |
| 13 | Footbridge banners; barriers yellow and 1.1 m; crowd card seam and scale | B | `pipeline/landmark_models.py`, `pipeline/hoardings.py`, `pipeline/crowds.py` |
| 14 | Blank black boards, white cubes, oversized bins and signs; yellow backing on speed signs | B | `pipeline/street_furniture.py`, `pipeline/signs.py`, `pipeline/sign_faces.py` |
| 15 | Tarmac variation (patches, joins, wheel tracks) and kerbs at Quarry Bends, Braddan, Alpine; verge width from the survey | A, C | `pipeline/texgen.py`, `pipeline/road_age.py`, `pipeline/markings.py` |

Also needed, outside the ranking: a capture of Ramsey to the finish once the wall fix is in, and a still at the
apex of Ballacraine, before the same review can be made for the rest of the lap.
