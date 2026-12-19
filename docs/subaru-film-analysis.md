# Subaru TT Challenge film (2011): analysis against build 0.19.2

Source: **Subaru TT Challenge official film (Subaru UK); used as reference only.** Mark Higgins, Subaru WRX STI
(US spec, about 305 hp, about 1,540 kg, Pirelli P Zero Trofeo road tyres, ABS off, limiter removed), June 2011.
Nothing from the film is copied into the track. The video, frames, audio and full transcript stay in
`work/subaru_tt/` (git-ignored). Quotes below are short.

Analysed 13 Dec 2026 against `build/lap` 0.19.2 (read only). All film times are seconds of the file
`4973ED-HD-Subaru-TT-Challenge.m4v` (74 min, 1280 x 720, 25 fps). This is the same film as the "Subaru WRX lap 2011"
used on 7 Dec (`docs/video-reference.md`, then cut into 600 s parts: file time = part x 600.023 + part time, so the
`source_t_s` values in `data/road_events.csv` are file times of this film).

**SEEN** = read from the frames, the speedo overlay or the driver's words. **ESTIMATED** = derived or judged.

## 1. Method

1. **Transcript:** faster-whisper `small`, CPU int8, VAD, with a prompt of course names (11 min). Stays in `work/`.
2. **Speed:** the film carries a telemetry overlay: an analogue speedo (mph outer scale, 1.51 degrees per mph, 0 mph at
   216 degrees) and a course map with a position dot. The needle angle was read 5 times a second by its white
   pixels along rays from the dial centre (`work/subaru_tt/scripts/read_gauge.py`), in both the edited lap and the
   uncut in-car lap. 97 % of in-car samples read cleanly; spikes over 8 mph from a 5-sample median were removed.
3. **Stations:** the speed was integrated to distance, then pinned to the 2016 record car's speed minima at 22 slow
   corners (`work/video_higgins/speed_minima.csv`, stations from `pace_notes.csv` / `junctions.csv`), stepping corner
   by corner and rejecting any match whose stretch scale moved more than 8 % (`scripts/align.py`). Stations are those of
   `build/lap/centreline.csv` (the map stations are 9 m larger).
4. **The edited lap:** each stretch where the overlay shows (31 stretches, 4-41 s long) was matched to the in-car
   speed trace by time offset (`scripts/timed_map.py`): 30 of 31 match at 0.2-0.7 mph rms, so **the edited lap and the
   in-car lap are one and the same run**, filmed by several cameras. One stretch (313-322 s) matches nowhere (7 mph rms)
   and is ignored. Every film time in either lap now has a station (`scripts/lookup.py`).
5. **Visual survey:** labelled contact sheets every 4 s of the edited lap (station and speed on each frame), every 5 s
   of Lap 2, full-resolution frames at the key places (`work/subaru_tt/keyframes/`), two offline renders of 0.19.2
   (`tools/render_offline.py`, legacy look) and Chris's 0.19.2 sheets (`out/sheets/`).

## 2. Timeline of the film

| File time (s) | Segment | Use |
| --- | --- | --- |
| 0-195 | Intro: archive bike footage, Higgins and the Subaru team at Jurby airfield, car modifications | Car facts |
| 199-1390 | **Record lap, edited**: dash, roof, bonnet, door-mirror and wheel cameras with the speedo and map inset and a lap clock (bottom right); helicopter, chase and trackside shots; Higgins's voice-over | Surface close-ups (wheel cams), car attitude (trackside), aerial plan views |
| 1380-1395 | Finish: "Average Speed 115.356 MPH", clock 19:37.47 | See section 3 |
| 1395-1450 | Interviews at the finish | Bray Hill moment of the day before |
| 1460-1530 | "Extra features": aerials of Quarterbridge and Braddan; holding point at Governor's Bridge | |
| **1531-2740** | **In-car lap, uncut**: interior camera through the windscreen, speedo and map inset, Higgins's commentary. Commentary: "the practice run on the Monday" (6 June 2011) that became the attempt: "we woke up it was going to be a practice lap, but the weather was so good we had to push" | **Backbone of the alignment**: continuous speed, no cuts |
| 2748-3995 | **Lap 2** (title card: 09/06/2011, 20m 29s, 110.5 mph): aerials, chase and bumper cameras, overcast and damp in places; audio is Higgins's in-car commentary of that run ("not quite as quick as Monday because of Bray Hill") | Plan views, overcast light, more commentary (stationed only by place names) |
| 4000-4140 | In-car interview after Lap 2: the Bray Hill tank-slapper | |
| 4160-4422 | "About the car" (Subaru team) | Car facts: torque split, brakes, tyres, weight; "Mark is getting about 3-4 feet off the ground" |

## 3. Alignment quality

- **Anchors (in-car lap):** Quarterbridge, Union Mills, Ballacraine, Laurel Bank, Black Dub, Glen Helen, Douglas Road
  Corner, Ballaugh Bridge, Sulby Bridge, Glen Duff, Parliament Square, May Hill, Whitegates, Stella Maris, Waterworks,
  Gooseneck, Guthrie's, Bungalow, 32nd Milestone, Kate's Cottage, Creg-ny-Baa, Signpost, Governor's Bridge (22 + the
  start). Rejected by the 8 % test: Braddan, Sarah's Cottage, Ginger Hall, Ramsey Hairpin, Tower Bends, Bedstead.
- **Scale per stretch** (true metres / speedo metres): 0.973-1.010 on every stretch over 1 km, median 0.986; the
  outliers (0.926 Laurel Bank to Black Dub, 1.027 Whitegates to Stella Maris) are 211-244 m stretches where 15 m of
  minimum placement is the whole difference. So the speedo reads **1.4 % high** and is otherwise steady: stations between
  anchors are good to about **+-20-30 m** (ESTIMATED from the scale spread), at anchors about +-15 m (where a road-car
  minimum falls against the 2016 car's).
- **Checks (SEEN):** St Ninian's crossroads (404 m) passes at 320-383 m on the extrapolated start; Crosby pub frame at
  7,598 m (Crosby 7,600); Ballacraine hotel ahead at 12,198 m (apex 12,264); Union Mills church spire at 4,148 m
  (4,184); Ballaugh bridge crest frame at 27,489 m (bridge 27,499); Sulby Bridge parapet at 32,237-32,342 m (32,244).
- **Edited lap:** stretches with the overlay are exact (they inherit the in-car stations); shots between them take an
  offset interpolated between neighbours (+-1-2 s, +-50-100 m at speed). The voice-over runs ahead of or behind the picture
  by a few seconds, so **edited-lap remarks are +-100 m; in-car remarks +-50-90 m** (he speaks as it happens).
- **Lap time:** start line to finish line on the uncut in-car lap = **1,197.2 s (19:57.2), 113.6 mph** on our
  60,790 m. Inside each overlay stretch the edited lap runs at exactly the in-car rate (fitted rate 1.000), but the
  offset grows from 1,332 s to 1,351 s across the lap: **about 19 s is cut out between shots, and the burned-in clock
  runs on the cut timeline**. The film's 19:37.47 / 115.356 mph cannot be reproduced from its own uncut footage; 19:57
  agrees with the 19:56.7 that `docs/video-reference.md` read off an end card. `docs/pace-notes.md` gives the 2011
  lap as "19:37 (115.4 mph)": it should read about 19:57 (113.6 mph) for this run.
- **Speeds:** top 163.4 mph indicated = **161 mph true** at 8,510 m (before Greeba; Higgins: "just over 160", team: "about
  162 on certain sections"); 64 s of the lap at 150 mph or more. The whole trace, corrected, is
  `data/subaru_2011_speed.csv` (every 25 m: mph, kph, lap time, film time).

## 4. What the driver says about the road (commentary table)

Station = where the car is when he says it (in-car lap unless marked "ed." = edited-lap voice-over). Quotes are short.
The full row set, in `road_events.csv` columns, is `data/subaru_film_events.csv` (source `video_subaru`).

| Station m | Film s | Place | Said (short) | mph | Against our data |
| --- | --- | --- | --- | --- | --- |
| 903 | 1553 | Bottom of Bray Hill | "already a bit of a compression there, she moves a little" | 146 | Built squat +1.32 g at 907 m: **agrees** |
| 880-1000 | 2783; 4064 | Bray Hill bottom, Lap 2 | "took it flat and it just hit the bump ... tank slapper, left, right, left" | ~150 | The compression unsettles the car: agrees in kind |
| 1,647-1,707 | 234; 1565 | Quarterbridge | cold brakes and tyres, understeer, "first braking point" | 118 | |
| 3,935 / 4,121 | 1621 / 1625 | Union Mills | "a bit of a bump on the exit" / "quite a big compression, the car goes fairly flat" | 107 / 96 | Built compression at 4,550 (+0.66 g): **300-400 m later** (ESTIMATED; speech +-90 m) |
| 5,608 | 1652 | Ballagarey | "it's a blind crest, start turning in quite early" | 150 | Agrees (5,200-5,600) |
| 7,719-8,012 | 1684-1688 | Crosby / Halfway crest | "over the crest ... just goes a little bit light" | 154 | Built lift 1.01 g at 8,096: **agrees** (light, not airborne) |
| 8,528 | 1696 | Before Greeba | "just over 160 miles an hour" | 161 true | |
| 9,484 | ed. 380 | Greeba | "reports of damp under the trees" | | Day-specific |
| 11,218 | 1746 | Gorse Lea | "the wall just sticks out on the exit" | 138 | Agrees (side not said) |
| 13,413 | 1790 | Glen Helen section | "under the trees, different grip level; sunlight quite difficult" | 117 | |
| 15,706 | 1844 | Sarah's Cottage climb | "really steep climb ... we've had to lift" | 76 | |
| 20,536-20,939 | 1932-1941 | Barregarrow descent | "that bump in the middle ... it just seems to pick the car and kick it across" | 118-122 | Agrees (20,500-20,750) |
| 20,759 | ed. 600 | Barregarrow bottom | "fifth all the way down ... near the rev limiter ... quite a big compression" | 140 | Built squat +0.89 g at 20,917: agrees |
| 21,731-22,064 | ed. 617-623; 1954-1960 | 13th Milestone | "in the middle there the car can compress and start to go sideways" | 102-111 | Ride profile compresses at 21,850; event row sits at 21,600 |
| 23,409-23,648 | 1987-1991 | Kirk Michael | "the yellow lines on the side of the kerb ... in on the left, clip the right" | 131-139 | Agrees; yellow lines SEEN |
| 24,411; 24,577 | ed. 667; 2008 | Rhencullen | "just goes a little bit airborne" | 102-115 | Built lift 1.00 g at 24,522: borderline, agrees |
| 26,035-26,295 | 2032-2036 | Bishopscourt | "a kerb on the left, we're just going to clip it ... a bit more road" | 136-150 | Agrees |
| 27,313-27,560 | 2052-2059; ed. 714-719 | Ballaugh Bridge | "a proper jump, if you go too hard you can land awkwardly"; "landed really well" | 55-60 | **Built lift 0.99 g at 60 mph: no flight** (film: airborne, section 5) |
| 28,460-28,840 | 2077-2084; ed. 727-736 | Ballacrye | "another bit where we get airborne ... she just takes off a little bit"; "the back just stepped out a little to the left" | 137-143 | **Built lift 0.88 g at that speed: no take-off** |
| 29,452-30,039 | 2093-2103 | Quarry Bends | "just on the edge of the hedging all the time", "on the edge of grip" | 132-149 | Agrees |
| 30,925 | 2117 | Sulby Straight | "just over 160" (radar 162) | 157 true | |
| 32,270 | ed. 800 | Sulby Bridge | "just went up the kerb, more of the road on the inside" | 55 | Agrees |
| 33,039; 33,819 | ed. 819; 2175 | Ginger Hall to Ramsey | "quite bumpy ... the car does move around a bit more than normal" | 79-136 | Agrees; Chris's 0.19.2 note 1 ("bumpy after Ginger Hall") is the real character |
| 34,700-34,902 | 2189-2193 | Into Churchtown | "car moving around on the braking" | 106-124 | |
| 36,330-36,667 | 2221-2227 | Milntown / Sky Hill | "a big slide on here on the right ... quite a moment" | 126-133 | |
| 36,907-37,025 | ed. 890-892 | Before Ramsey | "damp from here on, you can just see the patches" | 132 | Day-specific |
| 37,550-37,700 | 2235-2248; ed. 898-904 | Schoolhouse | "the left-hander with the bus stop ... we can just run a little bit into that, only when dry (diesel)" | 109-132 | road_events has 37,100-37,350: **about 300 m early** (ESTIMATED) |
| 38,094 | ed. 912 | Parliament Square | "use the pavements on the left ... car twitches around over the bump" | 72 | Agrees |
| 38,781-38,965 | 2276; ed. 937-939 | May Hill | "cut the kerb on the inside, a bit of the kerb on the outside" | 75-92 | Agrees |
| 39,737 | ed. 964 | After Ramsey Hairpin | "a bit damp so had to be a bit careful" | 97 | Agrees (damp under trees) |
| 40,975 | ed. 998 | Gooseneck | "early, using all the road" | 46 | |
| 46,179-46,269 | 2439-2441 | Mountain Box area | "screeching around ... just on the edge of grip; you can't use all the road" | 99-106 | |
| 49,443-49,627 | 2497-2501 | Bungalow | "there's a bump, you're braking hard ... on the power over the kerb" | 131 / 79 | road_events "Bungalow approach" bump at 48,300-48,650 (built 48,475): **about 950 m early**; exit kerb 48,900-49,100: **about 600 m early** |
| 52,434 | ed. 1210 | Windy Corner | "using all the road and a little bit more, kicking the dust up" | 112 | Car on the verge at the exit |
| 53,386-53,490 | ed. 1218-1228 | 33rd Milestone | "leaving it in sixth ... the car does move around because there is a bump on braking" | 110-134 | road_events 52,200-52,400 (built 52,300, beside Windy Corner): **about 1.1 km early** |
| 53,900-54,267 | 2584-2592 | Keppel Gate | "coming into the shell grip ... so much grip it just kills the car, dropped 20 mph" | 71-136 | Agrees (54,025-54,275) |
| 55,181-55,296 | 2610-2612; ed. 1261 | Creg-ny-Baa | "moving around under braking ... on the shell grip, loads of grip" | 110-148 | Agrees |
| 56,515-57,092 | 2637-2647; ed. 1277-1295 | Brandish | "the new Brandish ... in on the left just over the grass"; "we leave it in sixth"; "about 140 on the exit" | 123 min | **Our AI 108 mph** (section 5) |
| 57,765 | ed. 1307 | Hillberry | "using all the road right the way to the bale on the outside" | 119 | Agrees |
| 58,084-58,624 | ed. 1313; 2670-2674 | Cronk-ny-Mona | "three left-handers, quite bumpy"; "all the road on the exit" | 122-133 | Agrees |
| 58,826 | 2678 | Signpost | "really easy to make a mistake here" | 88 | |
| 59,239-59,328 | 2691-2693 | Bedstead to the Nook | "they've changed the road now, no real definition for where the right goes" | 95-107 | 2011 roadworks; not for the 2025 model |
| 59,631-59,707 | 2701-2703 | Governor's Bridge | "the brake fluid is boiling ... I went for the handbrake" | 81-92 | |

Lap 2 adds (stationed by name only, +-200 m): Kirk Michael "yellow line there" three times; Rhencullen "in for a nice
jump here, just goes light"; Ballaugh "nice neat jump, the car jumped really well"; Sulby "156 last time"; the Mountain
"a real big gust of wind cuts you across"; Keppel "the shell grip ... that really bite".

Gears and braking (SEEN in words): Greeba Castle down one then into 4th; Barregarrow top in 5th (6th on another run);
Sulby Bridge into 3rd from 160 mph; Ramsey Hairpin bottom gear; Black Hut one gear down; Brandish and the 33rd flat in
6th; Hillberry one gear down; Governor's brakes boiling.

## 5. Visual survey by station (SEEN in the frames unless marked)

| Station m | Film s | Camera | What the film shows | Our model |
| --- | --- | --- | --- | --- |
| -155-75 | 1536-1540 | in-car | Grandstand left, timing tower and 2011 Monster footbridge over the start straight | 2025 has no footbridge (reference year): no action |
| 320-383 | 1544-1545 | in-car | St Ninian's crossroads with a yellow 2011 gantry; semis with bays on the right | |
| 2,943-3,131 | 270-274 | dash, door | Black-and-white kerb blocks on the right; white edge line continuous; grass verge then hedge | |
| 3,797-3,987 | 286-290 | wheel, dash | Union Mills approach: dark stone wall at the left kerb; red-white blocks and white bales on the left, sandstone wall right | |
| 4,148 | 294 | dash | Union Mills: church spire left, bus shelter left, red-white barrier and sponsor boards right | |
| 7,049 | 342 | wheel | Pale rendered wall at the edge, very close | |
| 7,598 | 350 | door | Crosby pub with crowd behind sponsor barrier | |
| 9,385 | 378 | wheel | Greeba Castle: a tall dark red wall at the left edge | survey: stone wall (2023) |
| 12,198 | 430 | wheel | Ballacraine: white hotel ahead, white bales, sponsor barrier | |
| 15,275-15,443 | 498-502 | dash | White-sheeted padding along the wall top before Glen Helen; hotel with crowd | |
| 16,188-17,366 | 522-542 | dash, wheel | Cronk-y-Voddy: high grass banks, narrow verge strip, black-white kerb blocks on the right, white edge line | |
| 20,873 | 602 | wheel | Barregarrow bottom: high wall at the edge with a white-painted base | |
| 22,961-23,613 | 642-654 | door, trackside | Kirk Michael: double yellow lines both kerbs, houses and stone gate pillars at the kerb, spectators on walls | Agrees |
| **27,470-27,540** | **716-720** | **trackside** | **Ballaugh Bridge: the car leaves the road with all four wheels just past the hump, about 0.25-0.5 s in the air (2-3 frames at 4/s), landing straight; apparent clearance about 0.4-0.6 m (telephoto). Grey iron railings on low white walls both sides, yellow-lined kerb left, dark tyre-marked band across the road before the crest** | Built lift 0.99 g at 60 mph: unloads, does not fly |
| 27,599 | 722 | trackside | Ballaugh village: large white bulk bags on the left, white houses, low white walls | |
| 32,237-32,342 | 798-802 | wheel | Sulby Bridge: white bales on the outside, stone parapet left, green-painted rail on the right | 2011 dressing |
| 32,495 | 806 | wheel | Ginger Hall: long orange sponsor boards on a wall, red-white blocks | |
| 36,686-37,406 | 886-898 | dash | Milntown to Schoolhouse: white-painted wall tops, black-white kerb, stone walls, lamp posts | |
| 37,462-37,522 | 2240-2241 | in-car | Green lattice school footbridge (Schoolhouse) | landmarks: footbridge at 37,576 (map), roadside_reference 37,380-37,400: about 100-150 m apart; check |
| 38,145-38,336 | 914-922 | door, dash | Parliament Square railings and crowd at the kerb; May Hill: bus station building on the right | |
| 39,365 | 950 | wheel | Ramsey Hairpin: low stone wall with turf on top | |
| 40,745 | 990 | trackside | Gooseneck: stone-faced bank with turf outside the bend, spectators on the inside bank | |
| 41,096-41,628 | 1002-1014 | dash, wheel | Start of the Mountain climb: tall gorse and bramble banks both sides, close to the road; darker, coarser tarmac | **Render 41,430: right side open grass with tufts, no gorse bank** (2023 survey: "grass verge, gorse beyond" at 2 m) |
| 42,249-43,230 | 1026-1046 | dash, aerial | Post-and-wire fence on the right; narrow grass verges; low earth banks; white edge lines | |
| 43,410-46,137 | 1050-1094 | chase, aerial | Mountain Mile: grass verges to the edge line, low banks, black-and-white reflector posts at intervals | |
| 46,535-46,766 | 1102-1106 | dash | Left: steep bank 1-1.5 m at the verge (cutting), dark earth and grass; right: post-and-wire fence on the downslope; olive and khaki moor, no shrubs | **Render 46,766: left bank low and set back, scattered dark shrub domes; moor lime-yellow** |
| 47,489-47,937 | 1118-1126 | aerial, chase | Verandah: post-and-wire fence along the left, sheep, grass verge | |
| 49,587-49,739 | 1154-1158 | wheel, trackside | Bungalow: tram lines across, black-white kerbs, footbridge, a tram car parked left | |
| 50,371-50,829 | 1170-1178 | trackside, wheel | Hailwood's Height to Brandywell: white marker posts with red tops at about 10 m along both verges (2011 era); open tussock grass | 2025 posts differ (knowledge.md): no action |
| 51,855 | 1198 | aerial | Windy Corner: post fence and chevron boards on the outside, crowd on the inside bank | |
| 53,605 | 1230 | wheel | Rock outcrop and stone in the bank at the left edge | |
| 53,821-54,233 | 1234-1242 | aerial, trackside | Keppel Gate: **dark brown and purple heather moor** with olive grass, post-and-wire fences, white hut at the gate | |
| 54,791-55,042 | 1254-1258 | aerial | Kate's to Creg: heather moor left (brown), bright green fields right, spectators along the left bank | |
| 55,439 | 1266 | dash | Creg-ny-Baa: black-and-white kerb, grandstand, white pub ahead | |
| 57,714 | 1306 | chase | Hillberry: crowd on the bank on the outside | |
| 59,854-59,906 | 1358-1362 | wheel | Governor's Bridge: blue sponsor boards on the wall; **dark damp tarmac under the canopy** in the dip, stone walls both sides | Agrees (damp_patch) |

**Light and colour (SEEN, sunny 6 June; overcast 9 June):** lowland verges bright green with full-leaf canopy; the
moor olive-khaki at distance (saturation about 0.21, G/R 0.96 at 50.4 km) and brown-purple where heather dominates
(Keppel to Kate's: saturation 0.39, G/R 0.90, value 0.47); gorse dark green, not in flower; tarmac on the Mountain
darker and coarser than in the lowlands. The 0.19.2 render at 46,766 reads saturation 0.37-0.39, G/R 0.98-1.05, value
0.71-0.75 (legacy look, different exposure: ESTIMATED comparison); Chris's game still at Mountain Box
(`out/sheets/64_Mountain_Box.jpg`) shows the same lime-yellow moor with green shrub domes along the verge.

**Race-day dressing (2011, SEEN):** sponsor boards on walls (orange, blue, Okell's-type barrier boards), red-white
blocks, white-wrapped and white bulk bales, white sheeting on wall tops at Glen Helen, yellow crowd barriers in the
villages. Older than the 2023/2025 survey, so it is not used for 2025 placing.

## 6. Cross-check with the model

| Item | Film (SEEN) | Model 0.19.2 | Verdict |
| --- | --- | --- | --- |
| Jumps and crests at the film car's speed (built centreline, 5 m smoothing) | Ballaugh airborne at 55-60 mph; Ballacrye "takes off a little" at about 140; Rhencullen "a little bit airborne" at 110-115; Crosby crest "light" at 154 | Lift 0.99 g Ballaugh, 0.88 Ballacrye, 1.00 Rhencullen, 1.01 Crosby. **No place on the lap gives more than 1.0 g of lift at the 2011 car's speed** (15 m smoothing: none over 1 g; 5 m: 14 m in total) | Crests sit at the right places; **Ballaugh and Ballacrye are too gentle** for what the film shows |
| Compressions | Bray Hill bottom at about 900 m; Union Mills "car goes flat" at 4,100-4,250; Barregarrow bottom; 13th Milestone middle | Squat +1.32 g at 907; +0.66 at 4,548; +0.89 at 20,917; +0.70 at 21,848 | Bray Hill and Barregarrow agree; Union Mills ESTIMATED 300-400 m late; 13th agrees through the profile (the event row at 21,600 is extra) |
| Bump rows from this film's old placing | 33rd Milestone bump on braking at 53,350-53,480; Bungalow braking bump at about 49,440; Bungalow kerb at 49,600-49,660 | 52,300 (built); 48,475 (built); 48,900-49,100 | **Misplaced by 0.6-1.1 km** (the 7 Dec placing was +-100-300 m and tied to old anchors) |
| Shell grip | Keppel 53,900-54,270; Creg 55,180-55,300 | 54,025-54,275; 55,145-55,445 | Agree |
| Bumpy stretches | Ginger Hall to Churchtown; Cronk-ny-Mona | Rows exist | Agree; Chris's "bumpy after Ginger Hall" is true to the road (its severity is for him to judge) |
| `measured_bumps_20261213.csv` (0-12 km) | Commentary bumps at 903, 3,935, 4,121 | Measured 1,025 (Bray Hill +57), 4,688, 4,808 | Bray Hill within about 120 m (stations +-15 m vs speech +-90 m); Union Mills not matched |
| `road_profile.csv` crests at the car's speed | | Raw profile lifts over 0.6 g at 68-1,098, 7,616-8,880, 13,078-13,146, 17,452-17,568, 19,966, 21,246-21,870, 25,736, 43,512-54,930 | The jumps (Ballaugh, Ballacrye, Rhencullen) are built from events, not the profile, as intended |
| Corner speeds (2011 road-tyre car vs our AI, `build/lap/ai_line.csv`) | `data/subaru_2011_speed.csv` | AI **faster** than the 2011 car by 12-26 mph at Ballaugh Bridge (+13, and +9 on the 2016 car), Barregarrow Bottom (+18), May Hill (+20), Kerrowmoar (+26; the 2016 car matches the AI), Douglas Road Corner (+12), Rhencullen 1 (+15), Ballagarey (+14). AI **slower** by 10-23 mph at Brandish (-15), Verandah (-15), Cronk-ny-Mona (-15), Quarry Bends 2 (-23), 26th Milestone (-13), Bungalow Bridge (-11), Windy Corner (-11), Ballacraine (-11) | Where a 2011 road car on road tyres outruns our AI by 10-20 mph through a fast bend, the bend or the AI line is too tight. Brandish's centre radius is 237-250 m, and the 2011 car's 123 mph would need 1.3 g on the centre line, so the car must be using a wider line than our road allows. Where the AI is faster at slow places (Ballaugh), the road shape is too forgiving (Ballaugh) |
| Mountain edges | 41.1-41.6 km: tall gorse banks both sides; 46.5-46.9 km L: steep 1-1.5 m bank at the verge, no shrubs | Render 41,430: right open grass; 46,766: low set-back bank, shrub domes | The 2025 film's "high" bank at 46,688-46,872 L matches; the 2023 row "low bank" does not |
| Moor colour | Olive-khaki and heather brown, saturation 0.2-0.4, G/R 0.90-0.96 | Lime-yellow, saturation 0.37-0.39, G/R 0.98-1.05 (render); game still the same | Corroborates review-v0.18.0 item 3 (moor too yellow and bright, dark domes) |
| 2011 lap time | 19:57.2 line to line, 113.6 mph | `pace-notes.md`: 19:37, 115.4 mph | Doc to correct; our AI (about 20:30) is about 3 % slower than this car, not 5 % |

## 7. Recommendations, ranked

Road shape, surface, paint and line changes are **for Chris to approve**; none was made. Costs: none of these adds
triangles, objects or textures unless stated.

**Applied in 0.20.0 (Chris, 13 Dec: approved 1, 4, 6 and 7; not 2, 3, 8, 9, 10):**
- 1 and 4: `data/film_jumps.csv`, switch `elevation.film_jumps` in `config/course.yaml`.
  - Ballaugh is 1.1 m asked (0.85 m built over the 0.25 m the rides show), 25 m sides, peak 2.0 g sized at 95 kph. Ballistic point-mass check: 0.46 s and 22 cm in the air at 58 mph, 0.43 s and 24 cm at 60.
  - Ballacrye is 0.6 m, peak 1.3 g at 225 kph: 0.24 s and 2 cm at 140 mph, 0.28 s and 4 cm at 150.
  - The AI takes Ballaugh flat but at no more than 96 kph (`ai.crest_flat_at` third value).
- 6: `ai.pace_reference` in `config/track.yaml` (AI speed only, five zones, at most 1.5 g on our line).
- 7: `docs/pace-notes.md` and `docs/knowledge.md` corrected.

| # | Recommendation | Evidence | Wrong or missing now | Change | Effect | Cost and risk | Priority |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **Make Ballaugh Bridge launch a car at real speed** | 716-720 s trackside: all four wheels off for 0.25-0.5 s at 55-60 mph; "a proper jump"; both Subaru films 55-59 mph at the crest | Built lift 0.99 g at 60 mph (unloads, no flight); the event asks 0.8 m / peak_g 1.5 but builds 0.546 m; the AI crosses at 68 mph | `data/road_events.csv` Ballaugh row: let it build its full height over a shorter crest (about 1.4 g at 58 mph = vertical radius about 50 m, now about 74 m); check what caps it (`event_check_profile`, `crest_unload_max` in `config/track.yaml`) | The lap's most famous jump behaves as filmed; the AI slows to a real speed | fps/load none; **driving line: landing harder**, AI may need its crest cap re-checked; road change, Chris | 1 |
| 2 | **Move the 33rd Milestone bump** from 52,200-52,400 to 53,350-53,480 | ed. 1218-1228 s: "the 33rd ... a bump on braking"; the 2016 car brakes from 53,364 | Built at 52,300, beside Windy Corner, 1.1 km early | `data/road_events.csv` row stations (source times 1211-1225 are this film's) | Bump in the right braking zone; Windy approach clean | None; road change, Chris | 2 |
| 3 | **Move the Bungalow bump and kerb**: bump 48,300-48,650 to 49,400-49,470; exit kerb 48,900-49,100 to 49,600-49,660 | 2497-2501 s: "there's a bump, you're braking hard ... on the power over the kerb" at 49,443 / 49,627 m | Built bump at 48,475 (Black Hut to Bungalow Bridge straight), 950 m early | `data/road_events.csv` | Braking bump where the car brakes for the Bungalow | None; road change, Chris | 3 |
| 4 | **Ballacrye: a small take-off at about 140 mph** | ed. 727-736 s "she just takes off a little bit"; 2084 s "the back just stepped out a little to the left"; 2016 car lifts here | Built lift 0.88 g at 137 mph | `data/road_events.csv` Ballacrye: about 1.15 g at 140 mph (centre 28,525 kept) | The second famous jump reads as one | None; AI at 152 mph will lift more (check); road change, Chris | 4 |
| 5 | **Mountain look: moor colour, verge banks, no domes** | Keppel/Kate's aerials and trackside (1234-1258 s); 1102-1106 s onboard; render 46,766; game still 64 | Moor lime-yellow and bright; dark shrub domes beside the verge on the Mountain; the 46.7-46.9 km left bank low and set back | As review-v0.18.0 plan 3 (`scrub`, `moor_verge` to saturation about 0.2-0.3, G/R about 0.95; heather tone browner 53-55 km); keep shrub domes out of the first 30 m on 43-50 km; prefer the 2025 "high bank" rows at 46,688-46,872 L where films disagree | The Mountain reads as the films: olive, brown heather, tight banks | fps gain (fewer cards); textures unchanged | 5 |
| 6 | **Use the 2011 speed trace as a third pace reference and check the fast bends** | `data/subaru_2011_speed.csv`; section 6 table | Our AI is slower than a road-tyre WRX at Brandish, Verandah, Cronk-ny-Mona, Quarry Bends 2, 26th Milestone, Bungalow Bridge, Windy (10-23 mph); faster at Ballaugh, Barregarrow Bottom, May Hill, Douglas Road | Run the `road-shape-v16s` method (radius on the line, width) at those bends with this trace beside the 2016 one; ease only where both cars say so (Brandish: "the new Brandish", 6th gear, 140 on the exit) | Flow closer to real at the fast Mountain and run-in bends | Analysis only; any ease is a road change for Chris | 6 |
| 7 | **Correct the 2011 record facts** in `docs/pace-notes.md` (and `knowledge.md` item 1) | Section 3: uncut in-car lap 1,197.2 s; edited clock 19 s short | "19:37 (2011, 115.4 mph)" and "AI about 5 % slower" | Doc edit: 19:57 / 113.6 mph for the film's run (the published 19:37.47 / 115.356 is the edited clock) | Pace checks use a true lap | None | 7 |
| 8 | **Bus-stop run-off at Schoolhouse**: check, then move 37,100-37,350 R to about 37,550-37,700 R | 2235-2248 s, after the school footbridge; Lap 2 "use the lay-by on the exit" | Row about 300 m early | Check the stop in a 2023/2025 frame (`film_survey.py frame video_2023 37620`), then `data/road_events.csv` | Correct place for the run-off | None | 8 |
| 9 | Union Mills compression: check whether it is at 4,100-4,250 rather than 4,550 | 1621-1625 s "a bump on the exit ... quite a big compression, the car goes fairly flat" | Built at 4,550, +0.66 g | Compare with the next car-run pass before moving (speech +-90 m) | Right feel at Union Mills | Road change, Chris | 9 |
| 10 | 13th Milestone: drop or move the 21,600 compression event | 617-624 s, 1954-1960 s: "in the middle"; profile compresses at 21,850 | Two compressions, the event one 250 m early | `data/road_events.csv` | Cleaner sequence | Road change, Chris | 10 |
| 11 | 41.1-41.6 km: gorse banks close on the right | 1002-1014 s | Render shows open grass | Raise the 2023 row's "gorse beyond" to a gorse bank at 1-2 m if the 2023/2025 frames agree (2011 may differ) | Enclosed start to the climb | Small: hedge cards | 11 |
| 12 | Schoolhouse footbridge placing: 37,576 (map) vs 37,380-37,400 (roadside_reference) vs film about 37,480-37,520 | 2240-2241 s | Two rows 200 m apart | Keep the map's; drop the duplicate reference row if it builds a second bridge | One bridge | None | 12 |

## 8. What the film settles that was estimated

- Ballaugh Bridge: a car flies here at 55-60 mph (was "peak_g 1.5 is a guess").
- The 2011 lap: 19:57 line to line, the onboard is the Monday run, the edited clock is 19 s short; speedo 1.4 % high.
- A full speed trace for a road-tyre car, every 25 m, placed to +-20-30 m.
- Crosby crest: light, not airborne, at about 8.0-8.1 km (supports road-shape-v16s E1).
- Bray Hill compression at about 900 m (built 907); Rhencullen take-off at 24.4-24.6 km.
- Keppel Gate and Creg-ny-Baa shell-grip extents.
- Three bump rows from this film's 7 Dec placing are 0.6-1.1 km out (33rd, Bungalow bump, Bungalow kerb).
- Mountain moor and bank character in sun (2011), the same as the 2023/2025 films: olive and heather, steep close banks.

## 9. Files

- `data/subaru_2011_speed.csv`: the corrected speed trace (station, mph, kph, lap time, film time).
- `data/subaru_film_events.csv`: 30 film rows in `road_events.csv` columns, source `video_subaru`, with film times.
  Not read by the build.
- Local only (`work/subaru_tt/`): `audio/transcript*.tsv`, `gauge_*.csv`, `incar_stations.csv`, `timed_chunks.csv`,
  `minima_compare.txt`, `sheets/`, `keyframes/` (16 frames: Ballaugh airborne, Greeba wall, Sulby Bridge, Mountain posts
  and moor, Keppel, Kate's aerial, Governor's dip, Kirk Michael lines, Windy aerial, Creg kerbs, Gooseneck), `renders/`,
  `cmp_41430.jpg`, `cmp_46766.jpg`, `scripts/`.
