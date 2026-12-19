# Film witnesses: what we hold, what is missing, what was fetched (T-108 step 5)

Research of 19 Dec 2026. Films are other people's copyright: reference for observation only, never committed, never used as textures. Frames and files stay in `work/` (`work/film_witnesses_t108/` holds the sample frames, montages and the candidates' page metadata). **SEEN** = looked at in frames today; **ESTIMATED** = judged or worked out.

## 1. Films held

| Folder | What it is (date of the road) | Size, fps | Camera and view | Lap covered | Aligned to stations | Used for so far |
| --- | --- | --- | --- | --- | --- | --- |
| `video_2023` | Official 360 lap behind and above a Travelling Marshal's bike, TT 2023, race week, sunny | 2560x1440, 25 | High, behind the rider, wide (about 140-150 deg) | Whole lap | 144 anchors (`data/film_anchors.csv`), the best | Roadside, paint, race-day surveys, film check |
| `video_harrison` | Official onboard, Dean Harrison, **solo Honda Fireblade** (posted 1 May 2026; the race-day section of `film-survey.md` calls it a sidecar: it is not), race week | 1920x1080, 30 | Low, behind the screen; fairing hides the roadside in 56-62 % of frames | Whole lap | 76 anchors | Second roadside and race-day survey |
| `video_car2022` | Slow road-car lap, 16 Apr 2022, 6 am, pre-TT | 1920x1080, 30 | Inside the windscreen, low, both sides; car in the left lane | **0-59,535 m** (leaves at the Nook). Mist from 43.4 km, thick fog 46.2-54.8 km: the far side unreadable there | 135 anchors | Third roadside survey, paint, kerbs, pavements |
| `video_higgins` | Subaru record lap, TT 2016, **closed roads in race week** (marshals, barriers, crowds) | 1920x1080, 25 | In-car at head height (1.10 m); dashboard and a big HUD fill the lower 55 % and a strip at the top; road band about 40 % of the frame, washed out; insects on the screen from about 41 km (SEEN) | Whole lap, plus Creg to the start before it | `stations.csv` one row a second, 20 anchors, +-30 m between them (not in `film_anchors.csv`) | Speed trace, widths, crests, a few paint notes |
| `video_learn2017` | "Learn the Course" 1-3, really **TT 2011** race footage (caption) | 1920x1080, 25 (upscaled look) | Low bike camera that leans with the bike, heavy blur, captions over the lower road (SEEN) | Whole lap in three parts | 29 apex anchors, 100-300 m between them | Edge distances, paint, 2011-2023 comparison |
| `video_explained` | "TT Explained: The Course", 2026, edited: drone, trackside, 360 onboard (likely TT 2025) | 3840x2160, 25 | Shots, not a lap; 76 of 109 shots placed | Spots only | Per shot, 20 high confidence | Colours, materials, race-week kit |
| `video` (tables) and `subaru_tt` | Subaru TT Challenge, June 2011, roof and in-car cameras, race week | 1280x720, 25 | In-car: wide, dashboard in the lower 40 %; overlays (speedo, map) bottom right (SEEN) | Whole lap | Every film time has a station (22 corners) | Widths (roof camera), road events |

What the less-used films could give (ESTIMATED from the frames cut today, `work/film_witnesses_t108/montage_*.jpg`):

| Kind of thing | Higgins 2016 | Learn 2011 | Subaru 2011 | Explained 2026 |
| --- | --- | --- | --- | --- |
| Edges (walls, banks, hedges) | Yes, both sides at 10-60 m ahead, but low contrast; a third witness for "what kind", not for setback | Only the outside of bends, blurred | Yes, as Higgins, sharper but 2011 | Spot checks only |
| Ground strip, pavements | No (hidden by the dash) | No | No | Trackside shots only |
| Paint, yellow lines | Centre lines and edge lines ahead only | Lines under the wheel, often tilted | Centre lines only | Spots |
| Single objects, signs | Large ones only (chevrons, boards, huts) | No | Large ones, 2011 | Spots |
| Race-week dressing | **Yes**: the only other race-week car-eye view; barriers, bales, padding, marshal huts, 2016 | Yes but 2011 and blurred | Yes but 2011 | Close-ups at named places |
| Buildings | Yes, which side and kind | Poor | Yes, 2011 | Aerials, colours |

To use Higgins as a witness: the 1-second station table already exists; it needs 10-20 checked anchors (junction mouths, bridges, huts) to bring it from +-30 m to +-10 m, read off frames at 0.2 s steps as for the car film, and a `film_anchors.csv` film name. Learn 2011 and Subaru 2011 are outside the 2016-2026 window: use them only where a newer film is silent and the thing cannot have changed (stone walls, bridges).

## 2. Witnesses per stretch and kind (before today's fetches)

Edge cells (10 m per side) seen at med or high confidence, from `data/roadside_survey.csv` (SEEN, counted today):

| km | 0-45 | 45-50 | 50-55 | 55-60 | 60-end (60,000-60,796) |
| --- | --- | --- | --- | --- | --- |
| Three films | 37-71 % | 28 % | 42 % | 63 % | 0 % |
| One film only | 2-5 % | **24 %** (5 % none) | **17 %** | 10 % | **51 %** (5 % none) |

| Kind | Witnesses now | Weakest stretches |
| --- | --- | --- |
| Edges | 2023, Harrison, car 2022 | 45-55 km (fog in the car film, fairing in Harrison); 59.5 km to the line |
| Ground strip, pavements | car 2022 (low), 2023 | **43.4-54.8 km** (fog: no low-camera witness), Nook to the line (none) |
| Paint, yellow lines | car 2022, 2023 | 45-55 km (car film 27-36 rows per 5 km against about 120 elsewhere); Nook to the line: 2023 only |
| Single objects, signs | car 2022, 2023 | Mountain in fog; Nook to the line |
| Race-week dressing | 2023, Harrison (the car film is pre-TT and does not count) | Everywhere two at most; on the Mountain Harrison is often blind, so one |
| Buildings | all three plus the map | Few on the Mountain; not a gap |

## 3. Candidates found (searched 19 Dec; generic queries; no Mapillary or street-level services)

Licence on every page below: the standard YouTube licence (none stated). Reference only.

**(a) Mountain road, Ramsey to Douglas, open roads, by car**

| Video (id) | Uploader, posted | Length, max size | Direction, light | View and overlays | Verdict |
| --- | --- | --- | --- | --- | --- |
| "Isle of Man TT Circuit Mountain Road Drive" (MPH8Gpi8L9U) | Motoring Nomad, 28 May 2025 | 8:24, 1440p60 | **Race direction**, Ramsey Hairpin to the Creg approach; dry, grey, clear air. Filmed in **TT fortnight 2025** (one-way Mountain, cones, police) | Bonnet-level wide camera, both sides clear; captions in the first minute; small logo top left | **Fetched** |
| "Driving the Isle of Man TT Course - Ramsey to The Bungalow" (C1eEuj_M-3o) | doncastermike82, Oct 2022 (shot 27 Sep 2022) | 10:42, 1080p | Race direction, Ramsey to the Bungalow; grey, rain at the end | Dash camera, dashboard fills the lower half, wiper | Fallback for 39-49.6 km |
| "A18 Mountain Road" (f9aJEUZ0cNk) | Driving All Over, Nov 2024 (shot 24 Sep 2024) | 10:43, 1080p | **Against** the race direction (Douglas to Ramsey, SEEN: sea view at the end); low cloud | Dash camera, screen reflections | Only as a reverse-view check |

Also seen and set aside: a 2023 motorcycle chest-camera ride (U-NnJPbz7Jw, handlebars cover the middle third).

**(b) Full open-road lap, low and level camera**

| Video (id) | Uploader, posted | Length, max size | Light | View | Verdict |
| --- | --- | --- | --- | --- | --- |
| "Isle of Man TT Mountain Course 360 Degree 4K Video Reference Lap 2025" (_-G15QtUO70) | amadeusiom (who made the 2022 car film), 21 Apr 2025 | 64:14, 3840x1920 equirectangular | Early morning, clear and sunny, April 2025 (a month before TT), open roads | 360 camera above an open-top car: **both roadsides whole**, nothing covered; spoken commentary; 77 chapters | **Fetched** |
| "Isle of Man, Mountain course in Sunday Traffic 4k" (T1H7oJkJfD0) | CSM82, Oct 2026 | 21:27, 2160p | Sunny; sped up (about 47 m/s average, ESTIMATED) | Motorcycle; a map overlay and the mirror cover the upper right quarter; place captions | Third open-road witness for the left side, later |

Set aside: a sped-up winter 4K drive with Mountain fog (2iPnROCfhLE, 2022) and a wet dash-camera lap in 5 parts (jJ7Zwxy0B94, May 2022).

**(c) Race or practice onboard, solo machine, 2022-2026, other than those held**

| Video (id) | Posted | Size | View | Verdict |
| --- | --- | --- | --- | --- |
| "On-board the Fastest EVER Lap of the Isle of Man TT", Hickman, 2023 (31RZ5wU-Fg0) | Official, Jun 2023 | 1080p | One camera low on the right of the bike; fairing patch lower right; clean forward view (SEEN) | Best race-week witness to add: a third race-week view, uncut (to confirm) |
| Davey Todd 2023 (q5SZUaA6eak), Hickman 2024 POV (CvvcCSqGuA0) | Official / Monster, 2023-2024 | 2160p | Several cameras with cuts (SEEN) | Weak: cuts break alignment. "Behind the Visor" 2024 (ciPgQ1096Tw): helmet view, not checked |

**(d) Stretches the car film misses:** the Nook to the line (59,535-60,796) is in the 360 lap (Governor's Bridge chapter at 61:35; the road there is closed to the public, so check the car really drives it) and in every race film. The fogged Mountain (43.4-54.8 km) is covered by both fetched films.

## 4. Fetched (19 Dec 2026, yt-dlp, the project's tool; nothing committed)

| Folder | Source (fetched 19 Dec 2026) | Title as posted | File |
| --- | --- | --- | --- |
| `work/video_mountain2025/` | https://www.youtube.com/watch?v=MPH8Gpi8L9U | "Isle of Man TT Circuit Mountain Road Drive" (Motoring Nomad) | `mountain2025_raw.mp4`, 1920x1080 60 fps, 504 s, 225 MB; 4-second sheets in `sheets/` |
| `work/video_lap360_2025/` | https://www.youtube.com/watch?v=_-G15QtUO70 | "Isle of Man TT Mountain Course 360 Degree 4K Video Reference Lap 2025" (amadeusiom) | `lap360_2025_raw.webm`, 3840x1920 equirectangular 24 fps, 3,854 s, about 6.2 GB |

The 360 film was taken at 3840x1920, not 1080p, on purpose: it is a whole sphere, so a 1080-high copy gives only about 6 pixels a degree, too coarse to read a sign. A 90-degree view cut from 3840x1920 is about 960 pixels wide (ESTIMATED). To read it, cut flat views with ffmpeg's `v360` filter (for example `v360=e:flat:yaw=-60:h_fov=90:v_fov=60` for the left-forward roadside, `yaw=60` for the right).

Notes on the Mountain 2025 film (SEEN on its sheets): one-way system, cones down the centre line from the Bungalow to the Creg, and police and race kit at the Hairpin. **Race-week dressing is up**: red-white blocks, white-wrapped and blue-sheeted bales, tyre wall and scaffold at the Gooseneck, marshals' cabin on a scaffold at Guthrie's, the Bungalow footbridge with its banner, padding at Windy and Keppel. The cones and one-way signs are traffic kit, not race dressing.

## 5. Anchors (PROPOSED: to be checked frame by frame before use)

`video_mountain2025` (times +-1-2 s, read off 2-second frames; stations from `pace_notes.csv` and `build/lap/landmarks.csv`):

| Film s | Station m | Place | What the frame shows |
| --- | --- | --- | --- |
| 29.5 | 39,342 | Ramsey Hairpin | Police and banners ahead at 22-28 s, the turn left at 29-30 s |
| 80.5 | 40,950 | Gooseneck | Black-white kerb right, scaffold and tyre wall left, marshals' shelter ahead |
| 136 | 43,066 | Guthrie's | White-wrapped bales both sides on the left-hander |
| 153 | 43,560 | Guthrie's marshals' cabin on a scaffold tower (left) | Green cabin on scaffold, left, abeam |
| 214 | 46,170 | Mountain Box (right) | Small hut with tyres and sheeting, right |
| 317 | 49,594 | Bungalow tram crossing | Overhead tram wire, then the crossing |
| 321 | 49,741 | Bungalow footbridge | Steel footbridge with banner overhead |
| 387 | 52,212 | Windy Corner | Hatched lay-by mouth left, blue padding |
| 441 | 54,275 | Keppel Gate | Red-white blocks and a chevron board on the bend |
| 457 | 54,614 | Kate's Cottage | White cottage ahead right, then abeam |

Check: the speeds between these (31-43 m/s, slow at Keppel to Kate's) are plausible for a quick drive (ESTIMATED); Guthrie's to the Mountain Box at 40 m/s is the one to re-check. The film ends at 494 s on the Creg approach (about 55,300, low confidence).

## 6. 360 lap anchors (PROPOSED)

`video_lap360_2025`: forward view `v360=e:flat:yaw=40:pitch=-5:h_fov=120:v_fov=70` (SEEN to hold the whole lap; the camera is fixed to the car). Times read off 3-second flat views (`work/video_lap360_2025/anchors/grid*.jpg`), +-2 s, about +-40 m at the car's 13-22 m/s. Chapter times lead or lag the car by 0-25 s: never use a chapter as an anchor.

| Film s | Station m | Place | What the frame shows |
| --- | --- | --- | --- |
| 361 | 1,948 | Quarterbridge | Roundabout, pub abeam right, red-white blocks |
| 414 | 2,626 | Braddan Bridge | Mini-roundabout, church ahead, red-white blocks |
| 1,002 | 12,264 | Ballacraine | Crossroads at the white hotel |
| 1,845 | 27,474 | Ballaugh Bridge | White railings both sides; the Raven right at 1,849 |
| 2,110 | 32,244 | Sulby Bridge | Right-hander, red-white blocks on the left (med) |
| 2,614 | 39,342 | Ramsey Hairpin | Hairpin left, blue padding on the left before it |
| 2,721 | 40,950 | Gooseneck | Kerbed right-hander, scaffold tower (low: check) |
| 2,825 | 43,066 | Guthrie's | Left-hander, white and yellow-wrapped bales both sides |
| 3,147 | 49,594 | Bungalow tram crossing | Tram signals both sides |
| 3,153.5 | 49,741 | Bungalow footbridge | Steel footbridge with banner overhead |
| 3,285 | 52,212 | Windy Corner | Hatched lay-by mouth left, blue padding |
| 3,380 | 54,275 | Keppel Gate | Hut right, red-white blocks on the bend (med) |
| 3,400 | 54,614 | Kate's Cottage | White cottage right, abeam |
| 3,441 | 55,446 | Creg-ny-Baa | Pub left, right-hander |
| 3,594 | 58,890 | Signpost Corner | Hatched junction, keep-left bollard (med) |

Check: speeds between them run 13-22 m/s throughout (ESTIMATED), so none looks misread. From 3,689 s the car runs down a narrow walled lane (SEEN), which looks like the Nook and Governor's Bridge lane: confirm before using it there.

**What it is (SEEN):** clear early-morning light, trees just leafing (as the 2022 film), no fog anywhere on the Mountain, roads open, both roadsides whole and sharp at walking-pace detail. Some race kit was already out on 21 Apr 2025 (red-white blocks at Quarterbridge, Braddan, Sulby, Keppel; bales at Guthrie's; padding at the Hairpin and Windy): treat it as the 2022 car film is treated, "pre-TT dressing", never as race-week rows.

## 7. Witnesses after the fetches, and recommended order (a recommendation)

| Kind | 39-56 km (Mountain) before | After |
| --- | --- | --- |
| Edges, ground strip, pavements, paint | One low-camera film in fog | Two clear: the 360 lap (both sides whole) and the 2025 Mountain drive (bonnet camera) |
| Single objects, signs | One | Two (both 2025) |
| Race-week dressing | 2023 and a half-blind Harrison | Plus the 2025 Mountain drive (TT fortnight); Higgins 2016 a fourth if aligned |
| Nook to the line | 2023 and Harrison only | Plus the 360 lap, if the lane is confirmed |

Recommended order:

1. **Align the 360 lap** (`video_lap360_2025`): take the 15 anchors above, check each at 0.5 s, add 40-60 more at mapped mouths and bridges as was done for the car film, then cut 10 m frames as two flat views per station (left and right, yaw about -20 and +100) plus forward. It is a full second low-camera, open-road witness for every metre, and the only clear one for 43.4-54.8 km. Use it first for the fogged Mountain, then the villages and junctions of T-108 step 2 (paint ends, kerbs, pavements, signs).
2. **Align the 2025 Mountain drive** (`video_mountain2025`): check the 10 anchors, add the huts and bridges of `landmarks.csv`. Read it for race-week dressing (barriers, bales, padding, tyre walls, marshal huts) on 39.3-55.3 km, where it is a third race-week witness; and as a second check of edges and paint there.
3. **Bring Higgins 2016 into `film_anchors.csv`** (10-20 checked anchors over its 1-second table): a third race-week witness for the whole lap, upper half of the frame only.
4. Later, only if a stretch still has one witness: Hickman 2023 (31RZ5wU-Fg0) as a race-week onboard, and the 2026 motorcycle lap (T1H7oJkJfD0) for the left side. Learn 2011 and Subaru 2011 only for things that cannot have changed.

Not found: no 2016-2026 open-road car film of the Mountain in race direction at 1080p or better in clear weather other than the two fetched (the 2022 and 2024 dash-camera drives are grey, wet or the wrong way). Nothing needed a login.
