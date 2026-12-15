# Film reference: road-car slow lap, April 2022 (video_car2022)

Credit: "TT Mountain Course Guide / Slow Lap", YouTube gFDvRHlwDPA. Reference for observation only: nothing
from the film is copied; signs and boards are described, not reproduced. The film, its frames and sheets stay in
`work/video_car2022/` (never committed).

**Marking.** "seen" = visible in a frame at the film time given. "estimated" = worked out from what is seen
(a distance, a station, a time). Sides are as the driver sees them (L/R, race direction).

## 1. The film

- One file, `work/video_car2022/car2022_raw.mp4`: 1920 x 1080, 30 fps, 3,312.4 s. A road car, camera inside
  behind the windscreen (bonnet and wiper in the bottom of the frame), about 6 am on 16 April 2022.
- The same lap was used before as a 5-part copy ("Fifth film" in `docs/video-reference.md`); its
  `data/corner_names_film.csv` video_t_s is on this single file's time. The 13 old anchors in
  `pipeline/hickman_place.py car` (stations +-150-300 m) are superseded by the anchors below for frame work.
- On-screen captions (82 chapters in `car2022_raw.info.json`, plus corner and milestone captions burnt into the
  picture) lead or lag the car by seconds: never use a caption as a station.
- Speed: slow and uneven, about 8-25 m/s (30-90 km/h); stops at red lights at the bottom of Bray Hill (84-89 s),
  Glen Vine (418-423 s) and Ballacraine (about 753-757 s); crawls through the Quarterbridge and Parliament Square.
- Weather: grey and dry in the lowlands; mist from about 2,530 s (44.8 km); thick hill fog from about 2,600 s
  (46.2 km, Black Hut, Bungalow, Windy Corner, Keppel Gate) to about 2,975 s (54.8 km). In the fog the far
  roadside is not visible: survey only what is within about 30 m and mark it.
- Trees bare or just leafing (April): hedges and banks are easier to read than in the race films, tree crowns
  and cover look thinner than in June.
- **Coverage: 0 to 59,870 m.** The car leaves the course at Governor's Bridge: it goes on along Governor's Road to
  the Glencrutchery Road roundabout (open-road layout; the dip is race-only). Nothing after 59,847 m is on the
  race line; nothing after 59,870 m is used.

## 2. Rules for this film

1. **Open roads: traffic is ignored.** Cars, vans, cyclists, parked cars and people are not scenery.
2. **April 2022, pre-TT, partly dressed.** Some race kit is already out (red-white water-filled blocks, blue
   sheeting on fences and walls, white padded parapets on the Mountain, scaffold grandstand seats on the start
   straight, portable toilets and marshal cabins at Guthrie's and Keppel). Note it as "2022 pre-TT dressing" in the
   notes; **never write it as race-day rows** (`data/raceday*`): the race films decide race-day kit.
3. **Paint and roadside may differ from 2023 and 2025.** Newer films win on a conflict, unless this film is
   clearly better resolved there (slow speed, close and sharp) and the change is plausible (for example a hedge
   seen whole here and only as a blur at race speed). Say which film won in the row's notes.
4. Seen in 2022 but not later (or the other way round), noted so the survey does not chase them:
   - No footbridge at St Ninian's (404 m) and none at Schoolhouse in Ramsey (map 37,576): race-only structures.
   - Signpost Corner is a painted mini-roundabout on open roads (3,189.8 s).
   - Green cycle lane on Lezayre Road into Ramsey from about 2,103 s.
   - Orange milestone number plates on posts ("5" at 525 s, "17" at about 1,582 s): check the 2023/2025 films
     before modelling them.
5. The car sits left of centre in the left lane, not on the race line: the view is offset from the AI line by
   up to the lane width. Judge sides and distances from the kerb, not from the frame centre.

## 3. Anchors and alignment

`work/video_car2022/anchors.csv` and `data/film_anchors.csv` (film `video_car2022`): **116 anchors**,
0 to 59,870 m. 24 high, 88 medium (`checked`) and 4 `estimated` (the start, the Glen Vine stop bracket and the end).
Each one was checked by eye at the place: car frames at 1 s or 0.5 s steps around the moment the feature is
abeam, set beside the 2023 (or 2025) film's frame at the mapped station (`data/film_anchors.csv` video_2023
anchors) and the map (`build/lap/junctions.csv`, `landmarks.csv`). Abeam time judged to +-0.3-0.5 s,
about +-5-10 m at the car's speed. The evidence column says what was seen.

High-confidence anchors (seen, unambiguous): St Ninian's signals 404, Bray Hill bottom 962, Jubilee Oak 2,633,
7,542, Halfway House 8,268, Highlander 8,753, 10,871, 15,785, Cronk-y-Voddy 17,410, Barregarrow 20,330 and bridge
20,888, 22,989, 23,649, 24,025, Ballaugh (The Raven) 27,534, 30,935, Ginger Hall 32,505, Kerrowmoar chapel 33,016,
Guthrie's Memorial 43,002, George's Folly 47,070, Black Hut 47,468, Bungalow footbridge 49,747, Keppel shelter
53,621, Kate's Cottage 54,608.

**Timing between anchors is a straight line (steady speed)**, `STEADY` in `tools/film_survey.py`: the AI lap's
speed profile does not fit a road car. A frame-flow speed proxy and SIFT matching against the 2023 frames were
tried and failed (flow ratios swung 0.44-1.99 on smooth tarmac; 10-16 inliers, noise level), so they are not used.

Alignment quality (ESTIMATED from the anchors themselves; the map check cannot score this film until it has
survey rows):
- Spacing: median 427 m, mean 521 m, longest 2,083 m (Lezayre, 34,907-36,990 m); 17 gaps over 1 km, mostly on
  open stretches with no mapped feature the car frames show (Rhencullen-Ballaugh straights, Sulby straight,
  Lezayre, the Mountain Mile, Windy Corner to the 33rd, Brandish).
- Leave-one-out (drop each anchor, predict it from its neighbours): median 23 m, 90th percentile 80 m, worst
  182 m (26,485 m). With every anchor in place the error between anchors is smaller than this, roughly half the
  leave-one-out figure in the middle of a gap and near 0 at the anchors: **expect about 10-20 m in most places
  and up to 50-90 m in the middle of the longest gaps.** Where a row lands in a long gap and the frame shows a
  mapped feature, add an anchor rather than nudge the row.
- Implied speed between anchors is 8-25 m/s everywhere (27 m/s once, Mountain Mile 43,617-44,678 m: fast but
  plausible on that straight); the stops are bracketed.
- `data/film_alignment.csv` holds 5,988 knots for video_car2022 written from `place.csv` with label = station, so
  the frame names are true stations and `Alignment` passes through the anchors (largest correction 2 m, rounding).

## 4. Frames and sheets for the survey

- `python tools/film_survey.py place video_car2022` plans a frame every 10 m (`FILM_STEP`), 0-59,870 m inclusive;
  `frames` cuts them (960 x 540) to `work/video_car2022/survey/frames/s_NNNNN.jpg`; `sheets` makes
  `work/video_car2022/survey/sheets/` of 12 frames (120 m) in 4 columns (`FILM_SHEET`).
- `work/video_car2022/stretches.md`: the four Phase B stretches with their film-time ranges
  (0-15 km 15.0-908.8 s; 15-30 km 908.8-1,720.2 s; 30-45 km 1,720.2-2,524.9 s; 45-59.87 km 2,524.9-3,242.6 s).
- Survey rows go into `data/roadside_survey.csv` with film `video_car2022` as for the other films
  (`docs/film-survey.md`); after the first rows exist, `python tools/film_survey.py check` scores this film
  against the map like the others.
- Ranking: this film is not yet in the RANK dicts (`pipeline/scenery.py`, `dressing.py`, `film_buildings.py`,
  `raceday.py`, `tools/accuracy_check.py`) or `tools/far_view.py`. Per rule 3 it should rank below video_2023 and
  video_harrison for conflicts; adding it there is Phase B or merge work.
