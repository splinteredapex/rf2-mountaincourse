# Two new films: the 2025 Mountain drive and Hickman's 2023 lap (T-108, 19 Dec 2026)

Research note, read-only apart from the two data files named below. Films are other people's copyright: reference
for observation only, nothing from them copied into the track or committed; frames and sheets stay in `work/`.
**SEEN** = read from a frame; **ESTIMATED** = interpolated or inferred.

## Part 1: the 2025 Mountain drive (`work/video_mountain2025/mountain2025_raw.mp4`)

A road car up the Mountain in race week 2025: 1080p, 60 fps, 504 s, from May Hill in Ramsey (about 38.8 km) to just
short of Creg-ny-Baa (about 55.4 km), where it fades at about 494 s.

- **No cuts. 33.6-42.3 s (Hairpin to Waterworks) is fast-forwarded** (SEEN on 20 fps frames); the car stands still
  at about 22-28 s at the police point by the Hairpin.
- Speed read from the film itself (heading matching, optical flow) did worse than anchors, so it was dropped.

### Alignment: `data/film_alignment_mountain2025.csv`

34 anchors, each a film time at a feature placed independently of the other films: mostly mapped bridges, culverts,
shelters, junction mouths, the tram rails, the footbridge and Kate's gable; two huts on the Mountain Mile (44,154
and 44,635) come from the 2022 car film and are marked medium. Between anchors the station is a straight line in
time (`work/mountain2025_t108/tools/station.py`); anchors are 300-500 m apart wherever the road has features.

Error by stretch (checked by leaving one anchor out at a time):

| Stretch (m) | Film (s) | Error (m) | Why |
| --- | --- | --- | --- |
| 38,833-39,337 | 6-29.5 | ±25 | Ramsey streets; the car stops 22-28 s |
| 39,337-40,005 | 29.5-40.7 | ±60 or worse | fast-forward inside |
| 40,005-41,009 | 40.7-83.3 | ±10-20 | Gooseneck and Rhowin anchors tight (±5) |
| 41,009-42,973 | 83-134 | ±25-40 | bend anchors only |
| 42,973-43,620 | 134-155 | ±8 | Guthrie's culverts and bridges |
| 43,620-45,592 | 155-198 | ±20-35 | Mountain Mile, held by two huts from the 2022 film |
| 45,592-47,478 | 198-246 | ±5-15 | bridge, Mountain Box, George's Folly, Black Hut |
| 47,478-48,850 | 246-280 | ±30-50 | Verandah: speed changes; leave-one-out erred by 300 m |
| 48,850-49,742 | 280-321 | ±5-10 | Bungalow: tram rails 315.85 s, footbridge 320.6 s |
| 49,742-52,420 | 321-393 | ±10-25 | Brandywell, 32nd milestone, Duke's, Windy |
| 52,420-54,612 | 393-456 | ±15-30 | shelters, Keppel hut, Kate's gable |
| 54,612-55,357 | 456-488.5 | ±30 | one service mouth; after 488.6 s ±60 |

Independent checks: the 30th, 31st and 32nd mile boards read 48,265, 49,918 and 51,439, against exact miles of
48,280, 49,890 and 51,499; the bridges at 197.9 and 205.3 s agree with the Mountain Mile run. **The link from
Guthrie's (133.6-136.9 s) to the Mountain Box (212.5 s) holds.** Corrected times: tram crossing 49,644 at 315.85 s
(not 49,594 at 317 s); Kate's 455.9 s; Windy 387.5 s; Guthrie's cabin 152.3 s (about 43,540).

### Race-week dressing: `data/race_dressing_mountain2025.csv` (218 rows)

Four readers went **frame by frame every 0.5 s** on full-size frames with full-resolution crops over 6-494 s; I
re-checked the open points at 0.25 s. Columns follow `data/race_dressing_audit.csv`, plus `category`, `family`,
`t_to_s` and `audit_2023`. Reader confidence over all rows: high 157, medium 42, low 19.

| Category | Rows | What |
| --- | --- | --- |
| race | 148 | the dressing to model (below) |
| traffic | 29 | cones, one-way and road-closed signs, police cars: traffic management, logged apart |
| permanent | 26 | culvert parapets, walls, memorials, the mast: not dressing |
| life | 15 | people, parked cars, portaloos: race-day life, off by standing rule |

Race rows by family (high / medium / low): boards (corner names, mile boards 24-34, chevrons, banners) 27/6/2;
huts (sentry boxes, marshal cabins, shelters) 29/1/0; padding 20/4/0; bales 12/2/1; barriers (air fence, crowd
barriers, sheeted fence) 7/3/0; scaffold 9/3/1; red-white blocks 4/0/0; windsocks 2/1/0; flag panels 0/2/0;
footbridge 1/0/0; other 1/5/5.

**Against the 2023 audit (38.8-55.4 km)**, matching within 100 m (or twice the station error) and a compatible kind:
**67 rows confirm, 81 are new.** 39 audit rows have no 2025 match; most look like offsets or naming, not absences
(the audit's Mountain Box hut at 46,235 against the map's 46,168; its white sentry box at 54,070 R is our 431.2 s
box at about 53,980; its dark box at 53,495 R is probably our open shelter at 415.8 s; its Bungalow footbridge row
carries side "B"). **Real contradictions: the Guthrie's bale rows and the Gooseneck tyre stacks** (below).
`survey_rows` lists `raceday_survey.csv` rows within 40 m.

### Verdicts on the audit's open points

- **Guthrie's white tops are coping, not bales** (SEEN at 136.75, 154.75 and 205.25 s, full resolution). On all five
  culverts the tops are whitewashed stone coping, part of the wall, with a black-yellow-black band on the face. Loose
  units (black-wrapped bales, a blue-tarped block, white bulk bags) stand only at the wall ends. The audit's
  "white-wrapped bales" at 43,020-43,075 are contradicted.
- **Gooseneck: bales, not tyre stacks** (SEEN 79.6-80.1 s, left): 6-7 black-wrapped round bales on their sides. The
  scaffold tower is real, about 3 lifts (6-7 m) with a guard rail, carrying a scaffolding firm's board, not race
  branding; Heras fencing and a yellow rail behind.
- **Sentry boxes are real and frequent:** tall narrow timber boxes, mostly brown with an open front, often with two
  black or blue-tarped bales. Right: 193.9 s (could be permanent), 265.3, 323.1; left: 252.8, 272.4, 300.3, 341.8,
  367.0, 375.6/375.8, 399.3, 407.2; white, right: 431.2, 493.6. None at 0-126 s. Waterworks (40.65 s L) is a closed
  hut with a pent roof; 415.8 s R is an open shelter on four posts.

### The most prominent pieces

By size and closeness to the road: the red air fences either side of the Hairpin (17-33.7 s R), the police banner on
scaffold at the Hairpin, the Gooseneck tower and bales, Guthrie's cabin and water blocks, the Mountain Box bales and
light panel, the Verandah bale line, the Bungalow crowd barriers and footbridge, Brandywell bales and chevron, the
Windy blue air fence and the Keppel Gate blocks and chevron. Stations and times are in the sheet.

### The permanent edge against `docs/mountain-edge.md` (differences only)

From the readers' edge notes at 0.5 s and my own sheets at 158-176 s (right) and 326-346 s (left):

1. **Mountain Mile right, 43,770-44,580 (158-176 s): no white marker posts** (SEEN); only the timber posts of a
   post-and-wire fence 1-3 m back. The rule draws one every 50 m from 43,066. Posts are present at 43,075-43,500
   (every 30-40 m) and again from about 44,630.
2. **Left, 45,660-45,800 (199.5-202.5 s):** red-topped posts about every 10 m along the low wall; the doc has single
   posts at 45,680 and 45,780 only (medium, one reader).
3. **Right, 45,820-47,420:** posts continue past the rule's end at 46,650, sparser after about 46,690 (medium).
4. **Left red-band posts** from about 50,640 (first one SEEN at 344 s) to about 52,320, and about 53,270-54,170;
   none along the stone wall between, none at 49,760-50,600. The rule has the left only at 51,450-51,700,
   52,110-52,260 and 54,122-54,368.
5. **Right-post reflector:** two readers saw white or silver on the black band, where the doc says red (low: a few
   pixels).
6. **Fences:** one per side, no doubles, as the rule. On the Mountain Mile the right fence is close (1-3 m) at
   43,770-43,940, further back after; worth a check against the rule's far fence at 6 m from 44,590.

## Part 2: Hickman's 2023 onboard (`work/video_hickman2023/`, YouTube `31RZ5wU-Fg0`)

The official TT channel's upload of 22 June 2023, "On-board the Fastest EVER Lap ... 136.358mph" (lower third:
"Superstock Race Two"). 1920x1080, 25 fps, 1,024.8 s; no chapters; no licence stated. Downloaded without a login,
with a generic client name and no tracking parameters.

**Cuts and overlays** (frame-difference scan of every frame, frames checked by eye):

- 0-6.3 s title card. **6.3 s on: road camera**, low on the right of the fairing, wide lens, looking forward. The
  orange fairing corner hides the bottom right in every frame; a lens smudge darkens the left edge; the picture
  rolls with the lean. A name panel covers the bottom-left road edge at 9-14.6 s.
- **65.0-103.4 s: rider-facing camera, no road.** By the anchors this is about **3.9-6.3 km: Braddan to Ballagarey,
  including Union Mills.**
- 103.4-1006.8 s: road camera, one take; then black and the end card.
- **No replays, no picture-in-picture** (overview every 3 s). Other difference spikes are flare and tree shade.
- Speed between anchors is 37-72 m/s, as a 136 mph lap should be: real time, no fast-forward seen.

**Side by side, 12 places in all three films** (`work/video_hickman2023/side_by_side_1.jpg`, `_2.jpg`): St Ninian's,
Quarterbridge, Crosby, Greeba Bridge, Barregarrow Bottom, Kirk Michael filling station, Ballaugh, Parliament Square,
Guthrie's, the Bungalow, Kate's Cottage, Creg-ny-Baa.

| Kind of thing | 2023 360 (`video_2023`) | Harrison | Hickman 2023 |
| --- | --- | --- | --- |
| Road and edges ahead, 20-150 m | best: wide, sharp, upright; rider covers the centre | fairing and screen cover the lower half | good: sharp, sunny, low eye; rolls in bends |
| Near ground strip, 0-15 m | good both sides | hidden | left good; bottom right hidden by the fairing |
| Buildings, walls, junction mouths | best | fair | good (Raven, Parliament Square, Kate's, Creg clear) |
| Race dressing | good | fair | good; race day, so crowds in view |
| Frames per metre | most (lap 1,266 s) | fewer | fewest (996 s lap at 25 fps: 2.5-3 m per frame) |
| Gaps | none known | none known | 3.9-6.3 km; name panel 9-14.6 s |

**Anchors, all PROPOSED, none applied** (Hickman film seconds, each matched to the 2023 film's frame at the station):

| Film (s) | Station (m) | ± (m) | Conf. | What |
| --- | --- | --- | --- | --- |
| 13.6 | 404 | 40 | low | St Ninian's: Metzeler gantry about 70 m ahead |
| 35.0 | 1,947 | 60 | low | Quarterbridge approach, Motul boards |
| 122.5 | 7,503 | 20 | med | Crosby crossroads |
| 166.0 | 10,578 | 50 | low | Greeba Bridge, red-white barrier right |
| 337.7 | 20,888 | 25 | med | Barregarrow Bottom parapets |
| 387.5 | 24,025 | 25 | med | Kirk Michael filling station canopy, left |
| 439.5 | 27,514 | 20 | med | Ballaugh, the Raven ahead |
| 606.5 | 38,175 | 25 | med | Parliament Square |
| 637.5 | 39,337 | 40 | low | Ramsey Hairpin |
| 712.2 | 43,002 | 40 | low | Guthrie's Memorial junction, keep-left island ahead |
| 814.8 | 49,747 | 10 | high | Bungalow footbridge overhead |
| 852.0 | 52,228 | 30 | low | Windy Corner |
| 892.9 | 54,608 | 15 | med | Kate's Cottage alongside, right |
| 905.5 | 55,433 | 25 | med | Creg-ny-Baa Back Road, hotel ahead |
| 963.0 | 58,903 | 40 | low | Signpost Corner |

**Recommendation (not a decision): use Hickman 2023 as a third witness, not a survey source.** Good for race-week
dressing and edges seen ahead in villages and on the Mountain, where the 2023 film and Harrison disagree, and for
building and junction checks in Kirk Michael, Ballaugh and Ramsey. Not for the 10 m per-side survey (a 10 m feature
lasts about 4 frames), the right-hand ground strip, or anything at 3.9-6.3 km. Its low anchors need a 0.2 s check
before use.

## What could not be read

- 2025, text: second line of the red scaffold boards, corner-board names, Rhowin barrier text, the Black Hut red sign,
  an "RSLS" board. Place: inside the fast-forward ±60 m or worse; 0-6 s and after 488.6 s have no outer anchor.
- Hickman: no road at 3.9-6.3 km; Glen Helen and Cronk-y-Voddy not matched with confidence.
