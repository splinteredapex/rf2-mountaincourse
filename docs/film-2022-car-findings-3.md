# 2022 road-car film, stretch 3 (30,000-45,000 m): findings

Film `video_car2022` (April 2022, pre-TT, open roads), film time 1,720.2-2,524.9 s, Sulby straight to the Mountain
Mile in the mist. Surveyed 15 Dec 2026 from the 10 m frames (`work/video_car2022/survey/frames`), read as 3 x 3 contact
sheets at 20 m steps (180 m a sheet), with full-size crops where a detail mattered. Stations below are **frame-label
stations** (straight-line between the current car2022 anchors) unless marked "true"; in the Lezayre gap the labels
are up to about 300 m short (see Alignment). Times are this film's unless marked "2023 t".

Rows (not committed, for `film_survey.py ingest` by the main session):

- Roadside: `work/survey_out/video_car2022__30000_45000.csv`, **860 rows** (edge 427, furniture 213, opening 91,
  building 75, trees 29, side_road 25); confidence high 661, med 120, low 79. 47 rows are notes-tagged
  "2022 pre-TT dressing" (red-white blocks, blue sheeting, bales, scaffolds, portable toilets): not race-day rows.
- Paint: `work/paint_out/video_car2022__30000_45000.csv`, **326 rows** (edge 169, centre 68, yellow 25, give_way 19,
  other 14, race 10, surface 9, crossing 5, word 3, arrow 2, box 1, hatch 1); high 185, med 97, low 44.
- Edge cover: both sides continuous 30,000-45,000. `unclear` is 525 m on the left and 500 m on the right (3.4 %),
  nearly all short gaps (5-60 m) at junction and drive mouths. Paint centre/edge/yellow continuous; `unclear` only at
  crossing zig-zags, Parliament Square and a few mouths.
- Off-list values kept on purpose (no list value fits): furniture `monument` (Guthrie's cairn, 42,995 R),
  `flag_pole`, `bollard`, `other` (pre-TT scaffolds and banners). Mapped on the way out: gabions to `stone_wall`
  (notes say gabion), rock face to `rock_cutting`, marshal huts to building `other`, open verge to `open_grass`
  (below 40,990) or `open_moor` (above).
- The 0.34.0 build was not rendered for this stretch (time spent on the frame survey and the alignment); the
  comparison below is against the data files and `build/lap` tables.

## 1. Alignment (the main result)

### The Lezayre gap anchors are wrong

A dash-rate check (scanline time image of the centre dashes, 1,995-2,060 s) shows the car steady at about 2 dashes a
second, about 21 m/s, from Bernahara (34,137 m at 1,947.8 s) on. Two current anchors break that:

| current anchor | judged | why |
| --- | --- | --- |
| 1,997.3 s = 34,907 (Glen Tramman, grass triangle, white house R) | **wrong**, by about 280-380 m | At 21 m/s from 34,137 the car is at about 35,180 m at 1,997.3 s. The 2023 survey puts the grass-triangle mouth at about 35,283-35,317. The real 34,907 is the Garey Road mouth (below). |
| 2,099.3 s = 36,990 (Gardener's Lane L, give-way) | **wrong**, about 200 m | With the anchors below, 2,099.3 s falls at true about 37,190: the give-way mouth on the left is more likely Faaie Wyllin (map 37,148). |

### Proposed anchors (film time, true station, evidence)

| film time | true station | feature | evidence | confidence |
| --- | --- | --- | --- | --- |
| 1,984.4 s | 34,914 | Garey Road mouth on the left with a thick stop/give-way line (label 34,705) | cream-walled gateway opposite on the right (service 34,901 R); the earlier mapped drives fit the same speed: 34,655 L at about 1,972.5 s, 34,763 R at about 1,977.6 s, 34,809 L at about 1,979.8 s | med-high, SEEN |
| 2,020.9 s | 35,671 | Lezayre Church Road (Churchtown) mouth on the right (label 35,395) | stone cross on a pillar (Lezayre War Memorial) behind the right hedge at 2,019.0-2,019.8 s, then a red post box at the corner of the side road, abeam at 2,020.8-2,021.0 s | high, SEEN |
| 2,083.0 s | 36,962 | dark green clad building with blue business signs on the left (map building 36,962 L, 9.9 m) | the 2023 frame at true 36,962 (2023 t 748.75 s) is the same view; the white lodge on the left at about 2,082 s fits map 36,919 L | high, SEEN |
| about 2,087.0 s | about 36,990 | Gardener's Lane: wide left mouth with give-way at the Milntown corner | candidate only; check against the 2023 frame at 36,990 | low |
| 2,127.0 s | 37,576 | Schoolhouse footbridge overhead (green lattice, yellow rails) (label 37,520) | 2023 anchor at the mapped 37,576 | high, SEEN |

Speeds between them: 21.2 / 20.7 / 20.8 m/s from Bernahara to 36,962, then about 14 m/s into Ramsey (traffic,
town), which matches the slower dash rate seen there. The existing anchor 37,624 at 2,132.3 s (Crossags Lane R) agrees
with the new set and stays.

**Action**: replace 34,907 @ 1,997.3 and 36,990 @ 2,099.3 with the first three rows above (and 37,576 @ 2,127.0).
Every row in this file between labels 34,137 and 37,624 carries its film time, so `merge` re-places them once the
anchors change; until then their label stations are short by up to +305 m (label 36,657 = true 36,962).

### Anchors checked and kept (30,000-45,000)

All other car2022 anchors in the stretch agree with the frames to within one frame (10 m): 30,935, 31,783, 32,243,
32,271, 32,408, 32,505, 33,016, 34,137, 37,624, 37,921, 38,096, 38,406, 38,552, 38,833, 38,930, 39,342 (hairpin apex,
frame 39,340 at 2,258.9 s), 40,000 (upper Waterworks bend; frame 40,000 at 2,293.0 s), 40,449, 40,978, 41,008,
42,395, 43,002 (frame 43,000 at 2,439.7 s), 43,560, 43,617, 44,678 (gabion wall starts in the frame 44,660-44,680).
The film's own captions agree with the anchors: "Ramsey Hairpin" 39,200-39,240, "Waterworks" 39,720-39,780,
"Tower Bends" 40,280-40,320, "25th Milestone" 40,380-40,420, "Gooseneck" 40,800-40,860, "Joey's" 41,800-41,880,
"26th Milestone" 41,980-42,060, "Guthrie's" 42,960-43,020, "27th Milestone" 43,460-43,540, "Mountain Mile"
43,880-43,980.

## 2. NEW (not in our data), ranked for the rider

1. **Black-and-white painted kerb continuous on the left from the hairpin exit through both Waterworks bends,
   39,400-40,040 L** (2,262.0-2,295.6 s, high, SEEN; crop of 40,020 shows the blocks clearly). Our 2023 rows have
   "edge L broken, thick dashes along verge" 39,375-39,723 (2023 t 814.4 s) and a painted kerb only 39,723-39,777.
   The 2023 "thick dashes" are very likely these kerb blocks read in shade. Paint change reason: the kerb is the
   strongest visual edge through Waterworks and the 2022 frames are clear daylight at 20 m spacing. Check the 2023
   frames at 814-825 s before changing (newer film wins if it really shows dashes).
2. **Roadside kiosk at the upper Waterworks bend, 40,020 L** (2,294.3 s, high): tall narrow red-brown rendered kiosk
   with a side window and a flat cap roof, right at the verge on the outside, with the chevron boards behind. The 2023
   survey has it as "brown phone box" (40,022 L, 2023 t 834.3 s); `build/lap/buildings.csv` has nothing there. A
   2.5 m-tall object at the kerb on the outside of a fast bend: worth a small model.
3. **Marshal huts not in the build** (all permanent, SEEN): dark timber shelter inside a post-and-rail pen at
   44,140-44,170 R (2,490.8-2,491.6 s; the 2023 row 44,158 R says "small apron with wooden shelter box", low);
   green steel box at 44,620-44,650 R (2,509.2 s, not in any data); green steel hut beside Guthrie's at about 42,960 R
   (2,438.0 s, med on position). `buildings.csv` has only the Gooseneck shelter (40,978 L) and the blue cabin at
   42,039 R in this stretch.
4. **25th Milestone plate at 40,380 L** (2,317.5 s, high): orange-white plate reading 25. Our milestone row is at
   40,252 L from published mileage (ESTIMATED): move it +128 m. **21st Milestone** plate at 33,930 L (1,937.0 s,
   high), data 33,812 L (ESTIMATED): move +118 m. The 19th is confirmed at 30,575 L (1,751.0 s, med) against
   30,592 in the data.
5. **Wall with white-painted coping stones, 41,590-41,640 L** (2,379.6 s, high), beside the scaffold viewing
   platform at 41,580 L (pre-TT scaffold; the 2023 rows have the marshal tower at 41,572 L, 2023 t 876.2 s).
6. **Kerrowmoar, 32,860-32,950 R** (1,880.6-1,885.6 s, med): a pink-red coloured strip along the right edge ending in
   a light-blue painted shape. Not in any paint data; may be temporary works. Check a later film before modelling.
7. **Lezayre advisory line**: a long-dash line about 1.5 m in from the left kerb, 34,300-35,460 label (1,958-2,024 s,
   high), cycle-lane style. Confirms the 2023 notes "thick dashes about 1 m in from the verge" and "second thin broken
   line" (2023 rows low/med); not yet a paint row of its own in the data.
8. **Gooseneck approach and Tower Bends edges**: long Manx slate dry-stone hedge walls at 40,260-40,420 R and
   40,470-40,760 both sides, 41,010-41,345 L (high), a timber post-and-rail fence and gate at 40,800-40,820 L before
   the Gooseneck (confirms the 2023 gate 40,822 L), low mortared stone parapet on the Gooseneck outside 40,820-40,930 L.
9. **Mountain lay-bys and stiles**: gravel lay-by with a tall pole at 42,220-42,270 L, timber gate and stile with a
   gravel apron at 42,380 L, gravel pull-off with stile at 43,500-43,520 R (2023: drive 43,485 R, low).

## 3. CONTRADICTS our data

| # | what | this film | our data / other film | which is right |
| --- | --- | --- | --- | --- |
| 1 | car2022 anchors 34,907 and 36,990 | see section 1 | `data/film_anchors.csv` | this survey; dash-rate and three SEEN landmarks |
| 2 | **Schoolhouse footbridge** | present, overhead at 2,126-2,127 s (green lattice, yellow rails); the May Hill white lattice footbridge is up too (2,194.6 s) | `docs/film-2022-car.md` rule 4: "none at Schoolhouse" | this film: rule 4 is wrong for Schoolhouse; fix the doc line |
| 3 | **Cycle lanes on Lezayre Road into Ramsey**, label 36,760-37,560 (true about 37,035-37,610; 2,088-2,129 s; frame 2,104.6 s) | **no centre line**; advisory cycle lanes: long-dash line 1.5-2 m from the left kerb, a dashed line near the right kerb, green patches (labels 37,055-37,140, 37,175-37,185, 37,200-37,230, 37,355-37,390) and cycle symbols (labels 36,780, 36,980, 37,040, 37,140, 37,220, 37,280, 37,440, 37,520); centre line returns at about label 37,560 | 2023: centre `lane_dashes` high 37,063-37,793 (2023 t 750.6 s), green surface 37,242-37,491 L, cycle symbol 37,360 L | 2023 green and symbol rows are confirmed. The 2023 "centre lane dashes" is probably the left cycle-lane line read as centre. Re-check 2023 frames 750-765 s; if the centre is empty there too, set centre `none` 37,035-37,600 |
| 4 | **Lezayre War Memorial** | cross on a pillar seen behind the right hedge 15-20 m before the Lezayre Church Road mouth (2,019.0-2,019.8 s) | `landmarks.csv` 35,555 R (estimated spot) | move to about 35,650 R (true), SEEN |
| 5 | **Painted kerbs, Sulby** | plain grey kerbs 30,000-30,190 (1,720-1,730 s) and inside Sulby Bridge 32,205-32,250 (1,841.7-1,844.3 s) | 2023 race film: black-white (e.g. 32,225-32,253 R, 2023 t 648.5 s) | both right: painted for the race after April 2022. Keep 2023 (race look); no change |
| 6 | Gooseneck inside painted kerb position | seen ahead from 40,860; placed 40,900-40,960 R | 2023 40,949-40,986 R (2023 t 859.8 s) | 2023 (abeam timing); this film confirms it exists |
| 7 | Waterworks kiosk value | shelter kiosk with a window | 2023 "phone box" | describe as kiosk; same object (40,020 vs 40,022 L) |
| 8 | Culvert wall W04 length (Guthrie's exit, left) | whitewashed wall seen 43,030-43,090 L | `mountain_white_walls.csv` 43,045-43,065 (med) | low confidence either way; check the 2023 frames 903-905 s. Similarly W06/W08 on the right (43,582-43,638) read near-continuous 43,600-43,700 from the car |
| 9 | 25th Milestone service mouth marking | no give-way line; the edge line runs broken across the mouth (40,420-40,470 L) | 2023 give_way none 40,449 L (low) | agree; my draft give-way was corrected |

## 4. CONFIRMS low-confidence rows

- Culvert walls W01 (42,943-42,962 R) and W02 (42,944-42,958 L): whitewashed with rounded coping and the
  black-yellow band at the foot, black bale at the near end of W02 (2,437.2-2,438.0 s). From the car at 20 m they
  look like white padding; the 2023 rows are right that they are bare walls.
- Bold broken edge blocks across the old-road mouth at Guthrie's, 42,960-43,010 L (2,438-2,440 s) = 2023
  42,963-43,001 L (2023 t 902.9 s).
- Guthrie's Memorial cairn on its apron, right (2,439.7 s) = 2023 42,993-43,015 R (low) and landmark 42,996 R.
- Gooseneck marshals' shelter on the left bank just after the apex (2,352-2,354 s) = landmark 40,978 L.
- White-painted posts and rails on the outside after the 26th Milestone kink, 41,960-42,080 R = CG08 posts
  41,930-42,010 R (med); low concrete wall with portable toilets 42,080-42,100 R = 2023 cabin behind a low concrete
  wall 42,034-42,052 R (2023 t 885.2 s), about 40 m apart (label vs true; within the error of both).
- Covered (sheeted) sign on the left wall at 41,340 = 2023 yellow-bordered hazard sign 41,315 L (2023 t 871.6 s).
- Waterworks centre: deflection arrow (label 39,600), solid-left/broken-right pair 39,620-39,740, double white
  39,740-40,100, broken-left/solid-right 40,120-40,200 = 2023 39,550 / 39,732-39,792 / 39,792-40,096 / 40,096-40,214.
- Painted kerbs at Whitegates and the hairpin already painted in April 2022: 38,870-39,000 L, 38,840-38,930 R,
  39,060-39,300 R (2023: 38,896-38,951 L, 38,951-38,972 R, 39,095-39,350 R, all med).
- Ramsey town (from the earlier part of the stretch): Sulby crossroads STOP lines and double yellow by the pub;
  Sulby village double yellows; Ginger Hall junction; pelican crossings 37,795-37,845 and 38,360-38,400; double
  yellows with white dashes inside along Lezayre Road into Parliament Square; EVF petrol station 38,065 L;
  Freemasons Hall 38,080-38,130 R; THE CENTRAL on the gable 38,110-38,135 L; bus station 38,345-38,385 R;
  Cruickshank's black-white kerbs (already painted in April 2022, 38,510-38,620) and STOP in Parsonage Road 38,545 L.
- Mapped junctions in the first part (label vs map): The Rule Lane 30,490 / 30,468 L; Ballabrodie 31,600 / 31,646 R;
  Kella Road 31,805 / 31,828 L; Yn Arrey 32,015 / 32,039 R; yard mouth 34,235 / 34,254 R.

## 5. 2022 pre-TT dressing (rule 2: not race-day rows)

Red-white water-filled blocks, blue sheeting, bales and scaffolds at: Sulby Bridge 32,235-32,300 L; Ginger Hall
32,440-32,470 R (blue), 32,530-32,610 R (blocks); 33,080-33,110 R; 34,790-34,880 R; cottage 36,290-36,315 L (blue);
37,690-37,790 R (blue); 38,220-38,330 both; 38,520-38,670 L; Whitegates 38,850-38,900 R (blue); Stella Maris
39,090-39,160 (blue); hairpin outside 39,300-39,345 R (tyres, bales); Waterworks 39,850-39,930 L (blue) and the upper
bend 40,030-40,100 L (bales, toilet, container, blocks); Tower Bends tree wraps 40,200 L; scaffold banners 40,520 L,
40,720 R, 41,580 L, 41,780 R, 42,740 R, 43,300-43,340 L; Gooseneck 40,880-40,935 L (bales, railings, toilets);
26th Milestone 42,020-42,110 L (blue); 27th Milestone scaffold platform with toilets 43,540-43,565 L; red-white
blocks 43,640-43,730 L. Many marker boards were sheeted white (40,440 R, 40,460 L, 41,060 R, 41,340 L, 42,930 L,
42,960 L). A St Andrew's saltire flew on the orange bend board at 42,920 L.

## 6. Proposed generator or data changes, ranked by realism gain

1. **Fix the car2022 anchors in the Lezayre gap** (`data/film_anchors.csv`, section 1). Without it every car2022 row
   from 34,137 to 37,624 lands up to 300 m early, and the film check compares the wrong frames. Data only.
2. **Waterworks left kerb black-and-white 39,400-40,040** (`data/paint_survey_additions.csv`, reason above), after a
   look at the 2023 frames 814-825 s. The rider's reference edge through two fast bends.
3. **Lezayre Road cycle-lane paint** (true about 37,035-37,610): centre `none`, advisory lane line 1.5-2 m in on the
   left, the dashed line near the right kerb, cycle symbols, green patches. Pending the 2023 re-check (newer film
   wins if it truly shows a centre line). The whole look of the Ramsey approach changes.
4. **Small buildings**: the Waterworks kiosk (40,020 L), the timber shelter in its pen (44,155 R), the green steel
   boxes at about 42,965 R and 44,635 R (`data/` building overrides; ESTIMATED sizes: kiosk 1.2 x 1.2 x 2.6 m,
   huts about 2.5 x 2 x 2.4 m).
5. **Milestones**: 21st to 33,930 L and 25th to 40,380 L (SEEN plates), and keep the others on published mileage.
6. **Lezayre War Memorial** to about 35,650 R (true), set back behind the hedge.
7. **Edges**: Tower Bends and Gooseneck-approach slate dry-stone hedge walls (40,260-40,760), stone hedge wall
   41,010-41,345 L, the white-coped wall 41,590-41,640 L, the Gooseneck outside parapet 40,820-40,930 L. The
   2023 survey has most of these; these rows add both-side continuity at 10-20 m.
8. **Docs**: `docs/film-2022-car.md` rule 4 (Schoolhouse footbridge was up in April 2022) and the weather line (mist
   from about 2,459 s, see below).
9. Kerrowmoar pink strip (32,860-32,950 R): hold until a later film shows it (probably temporary).

## 7. Fog and visibility

- Clear to about 2,455 s (43.3 km). Thin mist from about 2,459 s (43,380): the far moor fades, fence posts read to
  about 300 m.
- About 150-200 m visibility from about 2,487 s (44,040); about 100-150 m from about 2,500 s (44,400); about 100 m
  at 2,510-2,525 s (44,660-45,000). Near edges, the bank, the fence on top, marker posts and the paint read clearly to
  the end of the stretch; nothing beyond about 100 m to either side can be surveyed after 44,400.
- The film doc says mist from about 2,530 s (44.8 km): it starts about 70 s earlier, at about 43.4 km.
