# The Mountain's edge: marker posts and wire fences (T-084)

19 Dec 2026. Chris, drive of 0.39.1 (18 Dec): "I feel like the right hand edge of the mountain road has more regularly
space white posts with black and red tops; review their placement" and "We're also placing two layers of wired fencing
in some places along the mountain, and there see some gaps too". The Mountain here is 40,000-56,500 m (lap stations).

Switches (`config/course.yaml` `scenery`, both on; `false` = as 0.39.1):

- `mountain_marker_posts`: the Mountain's marker posts come from its own rows, each SEEN.
- `mountain_one_fence`: one wire fence where the films show one; short breaks the films do not show are closed.

Tools, for any lap or section build (`v x z -y` OBJ, the build's `centreline.csv` stations):

- `python tools/marker_posts.py <build> --from 40000 --to 56500`: posts per km and side, spacing, set-back.
- `python tools/fence_runs.py <build> --from 40000 --to 56500`: wire-fence runs per side, the stretches with two fences
  one behind the other (set-backs 0.8-15 m apart, 10 m or longer), and the breaks under 60 m, each said to be "open"
  or lined by a wall, bank or hedge.

Film frames for this work are in `work/mountain_edge_t084/` (private, not committed). The films are reference for
observation only.

## How the films were read

The survey frame grabber seeks by time and its frames are not always in order at 5 m steps (the seek snaps). The runs
below were read from frames decoded in sequence (no seeking inside a run), one kept each time the aligned station moved
10 m (4 m for the dense checks), the right or left half of the frame. A post is counted when it passes out of the frame;
the spacing is the run's length (from the film's station alignment) over the count. The 2022 road-car film was also read
as a slit scan (one image row per frame, time down the page: each post is one streak). Counts are +-1 post per run;
spacings are ESTIMATED to +-10 m.

## Marker posts

### What 0.39.1 drew (MEASURED, `tools/marker_posts.py` on `out/backup/build_lap_v0.39.1`, 40-56.5 km)

| km | 41 | 43 | 44 | 45 | 46 | 49 | 50 | 51 | 52 | 53 | 54 | total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| left | 0 | 12 | 13 | 12 | 8 | 22 | 0 | 11 | 4 | 0 | 7 | 89 |
| right | 8 | 12 | 12 | 12 | 5 | 29 | 41 | 29 | 24 | 25 | 6 | 203 |

Three sources drew them: `config/dressing.yaml` `marker_posts` (both sides every 80 m, staggered, on the Mountain Mile
43,066-46,600; the right every 40 m at 49,734-54,265; red-band rows on the left by Windy Corner), the roadside log
`data/roadside_reference.csv` (its intermittent "milestone" rows: both sides every 25 m at 49,450-50,000 and
51,050-51,150, the right at 50,500-50,900, drawn as a white post with a red top over the 40 m row) and the log's
2008-guide "posts" row (41,930-42,010 R every 10 m). So the right edge from the Bungalow had two posts of two looks at
irregular gaps (spacing 10-80 m, median 40), and the Mountain Mile had a left row the films do not show.

### What the films show (SEEN)

2023 onboard (sequential frames, 400 m runs):

| Run (m) | Right | Left |
| --- | --- | --- |
| 40,300-40,700 | none (walls, hedges) | none |
| 41,700-42,100 | none in a row (white-topped fence posts at 41,940-41,970) | - |
| 43,100-43,500 | posts, about 45 m | none |
| 44,700-45,100 | 8 posts, about 50 m | none |
| 45,500-45,900 | posts, about 45 m | single white posts at 45,680 and 45,780 only |
| 46,300-46,700 | 6 posts to 46,650, about 60 m; none at the Mountain Box lay-by 46,170-46,240 | - |
| 47,400-47,800 | none (the Black Hut cutting wall) | - |
| 48,500-48,900 | none (the Verandah gorse bank) | - |
| 50,000-50,400 | 10 posts, about 38 m | none |
| 52,400-52,800 | 10-11 posts, about 38 m | none |
| 53,400-53,800 | - | none |
| 54,500-54,900 | none (wall, Keppel Gate, bank) | - |
| 55,700-56,100 | none (hedge banks) | - |

The posts stand on the grass 0.5-1 m beyond the edge line, on straights and bends alike: a continuous row wherever the
right verge is open moor. Form (2023 frames at 44,950, 45,100 and 50,145): a white post about 1 m high with a black band
at the top carrying a red reflector, as 0.39.1 draws them (`dressing.marker_posts`); kept.

2025 onboard: posts on the right at 45,500-45,900 at about 50 m where the fairing does not hide them; the right is
hidden at 52,400-52,800. 2022 road-car film (April 2022): at 44,650-45,070 and 46,200-46,300 R posts about 9 m apart
(slit scan; they match one per centre-line dash), with a close timber fence elsewhere on the Mountain Mile; at
50,000-50,400 R about 30-40 m. The Mountain Mile changed in 2023 (review-v15 4.1 item 5: fencing removed, marker posts);
the 2023 and 2025 films agree on the modern look, so their spacing is used.

### The rule (`scenery.mountain_marker_posts`)

Inside 40,000-56,500 the switch's rows replace `config/dressing.yaml`'s and the log's intermittent markers are not drawn:

| Stretch (m) | Side | Every | Set-back | Source |
| --- | --- | --- | --- | --- |
| 43,066-46,160 | R | 50 m | 1.0 m | 2023 runs 43.1, 44.7, 45.5 km |
| 46,245-46,650 | R | 60 m | 1.0 m | 2023 run 46.3 km |
| 49,734-54,265 | R | 40 m | 1.0 m | 2023 survey "every 40 m"; runs 50.0, 52.4 km |
| 51,450-51,700, 52,110-52,260, 54,122-54,368 | L | 40 m | 1.2 m, red band | 2023 frames, as dressing.yaml |

Not changed: the log's 2008-guide row of 8 posts at 41,930-42,010 R (the 2023 film shows white-topped fence posts there).
Ends ESTIMATED to +-40 m.

## Wire fences

### What 0.39.1 drew (MEASURED, `tools/fence_runs.py`, 40-56.5 km)

| Side | Fence | Doubles | Breaks under 60 m | of them open |
| --- | --- | --- | --- | --- |
| left | 8,488 m in 35 runs | 3, 424 m | 4 | 2, 58 m |
| right | 15,686 m in 63 runs | 12, 4,526 m | 12 | 9, 162 m |

The doubles: right 49,850-54,240 (4.4 km in five stretches: a fence 4.0 m back and one 11.5-14.2 m back), 43,278-43,518
(4.0 and 11.0 m), 46,006-46,152 (4.0 and 11.3 m), 47,696-47,818 (4.8-5.7 and 8.2 m); left 49,720-49,888 (4.0 and 10.3 m),
50,596-50,808 (5.9 and 10.1 m), 40,812-40,856 (4.2 and 9.9 m). Two sources drew the same fence: the map's line (OSM,
8-15 m back, which does not mark the edge as lined, so the film's edge is drawn too) and the film survey's fence: a
fence row, or the fence an open row's note names ("wire fence 5+ m down" on the 2023 rows at 49.85-54.27 km R),
drawn at the 3-5 class (4.0 m) whatever the note said.

SEEN in the 2023 onboard at 43.1-43.5, 46.1-46.3, 49.7-50.4, 51.2-51.6 and 52.4-52.8 km R: one fence, well down the
slope (5-10 m, ESTIMATED from the frames). No double seen.

The open breaks, checked in the 2023 frames: 46,200-46,240 R is the Mountain Box lay-by and hut (real); 43,230-43,260 R
a lay-by with parked vans (real); 47,060-47,154 L the Black Hut lay-by with its painted kerb (real); 47,472-47,500 R the
Black Hut car park (real); 49,518-49,560 R the Bungalow (real); 50,796-50,806 R a junction mouth (real); 49,424-49,438 R:
the spectators' fence runs on through it (not real). Also not real, and longer than 60 m: 0.39.1 drew no fence on the
right at 44,590-45,840, where the 2023 frames (937-947 s) show the post-and-wire fence down the slope: the 2023 row
44,588-45,591 R says "far fence at 5+", which the note reader did not take as a fence.

### The rule (`scenery.mountain_one_fence`)

Inside 40,000-56,500 m:

1. Where an open row's note names a fence further back ("wire fence 5+ m down", "far fence at 5+", "fence posts far
   back") and the map has a wire fence 3 to 18 m back along at least half the row, the note adds no fence of its own:
   one fence, on the map's line. The note gives a class read from a moving bike; the map has the line.
2. The mapped wire fences are drawn after the film's edges, and not where the film drew a fence of its own (a fence
   row, or a note with no mapped fence near) on the same side within 15 m sideways: the film's is kept.
3. A note's "5+ m" or "far" fence with no mapped fence stands at the 5+ class (6 m), not 3-5. This draws the fence at
   44,590-45,490 R.
4. A break of under 20 m between two fences within 2.5 m of the same set-back is closed with a straight piece, unless
   a junction mouth, the pit or an opening the film logs is in it.

`pipeline/scenery.py`: `_one_fence_*`; `_wall` records the film's fences while `_survey_edges` runs; the survey's openings
are kept as `survey_gap`.

## Checked on section builds (switches off, then on)

Section builds of 1 km (map stations), measured with both tools. "off" is 0.39.1's rules.

| Section | Posts L | Posts R (spacing) | Doubles R | Fence R | Faces |
| --- | --- | --- | --- | --- | --- |
| 44.5-45.5 off | 9 | 11 (80 m) | 0 | 80 m | 25,736 |
| 44.5-45.5 on | 0 | 16 (50 m) | 0 | 980 m (the far fence at 6 m from 44,590) | 25,979 |
| 49.6-50.6 off | 7 | 39 (25 m; 12-40) | 740 m (4.0 and 14.2) | 1,640 m | 57,641 |
| 49.6-50.6 on | 0 | 18 (40 m) | 0 | 900 m (the map's line, 14.2 m) | 56,334 |
| 51.5-52.5 off | 4 | 19 (40 m) | 992 m (4.0 and 15.1) | 1,994 m | 48,469 |
| 51.5-52.5 on | 4 | 19 (40 m) | 0 | 1,002 m (the map's line, 15.1 m) | 46,833 |
| 43.0-44.0 off | 9 | 11 (80 m) | 198 m (4.0 and 10.3) | 1,156 m | 64,836 |
| 43.0-44.0 on | 0 | 15 (50 m) | 0 | 960 m (the film's at 4.0) | 63,952 |

| 47.3-48.3 off | 0 | 1 | 256 m in 4 (4.0/12.0, 5.0/7.6, 7.8-8.3/9.6) | 1,304 m | 31,429 |
| 47.3-48.3 on | 0 | 0 | 0 | 952 m | 30,279 |

The left doubles in 49.6-50.6 (36 m) also went. Objects per section are unchanged (65, 94, 83, 84): the posts and fences
join existing Furniture and Walls objects. Triangles go down where a double went (-2 to -4 %) and up by 243 on the
Mountain Mile (the added fence and five more posts, less the left row). Per 180-degree view (`tools/view_budget.py` on
the 49.6-50.6 section, the biggest change): 111 objects both ways; triangles 130,740 off, 128,558 on. The Mountain does
not get slower.

Breaks left in 47.3-48.3 on: 47,502-47,560 L (58 m), 47,478-47,504 R (the Black Hut car park, real), 47,536-47,542 and
47,574-47,578 R (6 and 4 m, not closed: their ends differ in set-back or a film opening is logged there; not checked in
a frame).

Renders beside the 2023 frames, off and on: `work/mountain_edge_t084/cmp_*.jpg`.

Lap-wide after, ESTIMATED from the rows and the sections (the coordinator runs both tools on the next lap build): posts
left 89 to about 18 (the red-band rows), right 203 to about 190 at even spacing; doubles left 3 and right 12 to none from
map-and-film pairs (a pair of two film rows would remain: not seen in the sections); open breaks the films do not show:
the 1.25 km on the right of the Mountain Mile filled; 49,424-49,438 R closed if its two ends are within 2.5 m of set-back.

## What Chris should look for

- The right verge from Guthrie's to the Mountain Box (43-46.6 km) and from the Bungalow to Keppel Gate (49.7-54.3 km):
  one row of white posts with black and red tops, about 50 m apart and then about 40 m, close to the edge; none on the
  left except the few red-banded ones by Windy Corner.
- One wire fence down the slope on the right from the Bungalow to Keppel Gate, and on the Mountain Mile; no second line
  of fence in front of it.
- Gaps in the fence only at lay-bys, the Mountain Box, the Black Hut and the Bungalow.

## Not done

- The 2022 film's dense posts (about 9 m) on the Mountain Mile are taken as pre-2023 and not drawn.
- The fence's set-back where the film and the map disagree (the 2023 rows at 50.8-52.2 km R say "3-5 m down", the
  map 15 m): the map's line is drawn; a measured frame would settle it.
- Single posts the films log on the left (2022 car film 44,659 and 44,961 L; 2023 at 45,680 and 45,780 L) are not drawn.

## Round 2 (20 Dec 2026): the posts one by one, the last doubles, two huts

### Marker posts from the films (`scenery.mountain_posts_film`, `data/mountain_marker_posts.csv`)

How they were timed (SEEN): the 360 lap 2025 (`work/video_lap360_2025`, 24 fps) was cut to its right and left abeam
views (yaw 129 and -51, pitch -2 to -38/-54) from 2,650 s on; every white upright with a dark or red band above it
was a candidate (`work/mountain_edge_2/detect360.py`), clustered by station, and every candidate was read by eye on
contact sheets (two frames each); cars, culvert walls, bales, signs, rocks and barriers were struck off by id. The
second film is the 2025 Mountain drive (race week, 59.94 fps): per 250 m it agrees with the 360 lap on where the rows
are and are not (present 43.0-43.75, 44.5-46.75, 47.25, 49.75-54.25 km; absent 43.75-44.5 km and after 54.5 km); its
slit scans miss too many posts to count them one by one. The 2023 rows in this doc agree on presence.

The data: 884 posts. Right 810 (723 SEEN, 87 ESTIMATED: single misses inside a run filled at the run's spacing), in
runs 43,096-43,458, 43,652-43,820, 44,626-46,650, 47,350-47,494, 49,755-50,757, 50,825-51,730, 51,853-51,936,
51,978-53,425, 53,529-53,617, 53,704-54,214, 54,322-54,340, 54,643. Spacing 5.8 / 8.4 / 10.5 m (10th, 50th and 90th
centile): the moor rows are dense, as the 2022 film had them (round 1 took that as pre-2023; the 2025 films show the
same). Left 74, all SEEN, red-banded, in 13 short runs between 43,603 and 54,331 m (the
longest 45,677-45,799 and 51,493-51,652). Set-back: right 0.8 m beyond the edge line (1.5 m and more where the film puts it so, at Windy), left 0.5-2 m.
Where no film reads a post the rule is not used: the stretch is left bare (ESTIMATED nothing, not a rule post).
Also off with this switch: the 2008 guide row 41,930-42,010 R (`log_skip_rows`): the 360 lap shows the field fence's
white-topped posts there, not marker posts.

The look (`scenery.mountain_post_look_2025`, SEEN on the 360 lap 2,921.9-2,922.7 s zoomed and 2,912.6 s; 2025 drive
185 s; left posts at Brandywell 3,202-3,216 s): a white body about 1 m high, a black foot to 0.2 m, a black top band of
0.3 m with a small reflector on the face to the traffic, white on the right-hand posts and red on the left-hand ones.
ESTIMATED: the sizes (0.12 m square), the far face's reflector (the other colour, the UK rule). Nothing on the road
face (0.40.16 drew a red band all round).

### Wire fences (`scenery.mountain_fence_r2`)

Each double and open gap of the lap 0.40.16 list, with its verdict:

| Place | What | Verdict |
| --- | --- | --- |
| L 40,812-40,856 Gooseneck | two mapped fences, 3.8 and 9.9 m | one fence on the 360 lap 2,713-2,719 s, behind the parapet: cured (the nearer drawn first, the other gives way) |
| R 49,438-49,518 Bungalow | the survey's bank-top fence at 6.0 m and the race-week tape drawn as posts and wire at 3.5 m | cured: a wire fence drawn after the one-fence pass gives way where one stands 0.8-8 m off it |
| R 48,820-48,830 Verandah | a cutting's top fence at 3.4 m, a field fence going up the hill at 13-29.6 m | not a double: 20-26 m apart point by point (the tool pairs the runs' median set-backs); left as it is |
| R 43,230-43,236, 46,160-46,190, 47,472-47,500; L 47,060-47,154 | lay-by, Mountain Box, Black Hut car park and lay-by | real (round 1; 2023 frames) |
| R 49,558-49,580, 50,786-50,812, 49,728-49,736 | Bungalow forecourt, two junction mouths | real (2023 frames 49,500 and 50,750) |
| R 50,966-50,996, L 50,808-50,840 | breaks with no opening in either film | closed (`mountain_fence_r2_close`) |
| R 48,832-48,840 | the field fence's corner 29.6 m back | not on the edge; left |
| L 58,290-58,330, L 59,348-59,452, R 31,548-31,600 | outside the switch's stretch, 23-29 m back behind houses | not judged in a frame; out of this round |

### The huts (`scenery.hut_edges_t084`, `survey_edge_fixes`)

- Gorse Lea 11,335-11,395 L: the verge near road level with low undergrowth 2 m back (360 lap 949.5-952.0 s; 2023
  232.2-232.8 s), not the high bank. ESTIMATED: the ends, the undergrowth's height.
- 11th Milestone 18,331-18,395 R: a low stone wall with a whitened top, then a low painted wall, the open field behind,
  so the green store shows (2023 384.0-385.9 s; 360 lap 1,334.0-1,336.5 s).

### Sections (this branch, switches on; `tools/marker_posts.py`, `tools/fence_runs.py`)

| Section | Posts R (base, on) | Posts L | Doubles | Open gaps |
| --- | --- | --- | --- | --- |
| 44.4-46.8 km | 35 at 50 m, 191 at 9 m | 0, 13 | 0, 0 | R 30 m (Mountain Box), as base |
| 47.0-49.0 km | 0, 17 at 7 m | 0, 0 | R 10 m (Verandah, above), as base | as base |
| 49.3-51.1 km | 34 at 40 m, 166 at 7 m | 0, 19 | R 80 m, 0 | L 24 m closed; R 34 m real |
| 51.9-53.4 km | 33 at 40 m, 162 at 8 m | 4, 9 | 0, 0 | none |
| 40.55-41.2 km | 1, 0 | 0, 0 | L 72 m, 0 | none |

Switches off: every file of the section builds is byte-identical to the base but `build_info.yaml` (the dirty flag).
RaceSurface and `track.obj` are identical on and off on the Mountain; at the 11th Milestone only the right verge's
vertex colours change beside the new wall. Cost: the posts batch into the Furniture objects (0 or 1 object more a
section); about 2,500-5,000 triangles a 2 km section.

### What Chris should look for (round 2)

- From the Mountain Box to Keppel Gate a close row of white posts on the right, 6-10 m apart on the open moor, each with
  a black top band and a small white reflector facing him; a few red-faced posts on the left in short runs.
- Bare verge where the films have no posts (43.8-44.5 km, the Verandah to the Bungalow, after 54.5 km).
- No second wire fence in front of another at the Gooseneck and the Bungalow.
- Gorse Lea's marshals' hut on a low verge; the 11th Milestone's store over a low wall.
