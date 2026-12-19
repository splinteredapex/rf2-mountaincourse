# Kept survey rows settled against the films (15 Dec 2026, for 0.36)

On staging-0.36 `lock --tag auto` locked 154 rows of the three survey files; 120 were `kept` (off the film's
placement, no note saying why). Each was looked at against the film frame at its film time, the anchors of
`data/film_anchors.csv` and the map (`build/lap/junctions.csv`, footprints), and settled one of three ways:

| Decision | Roadside | Paint | Race day | All |
| --- | ---: | ---: | ---: | ---: |
| (a) the film's placement is right: released (`placed` emptied), `merge` placed it | 2 | 45 | 69 | 116 |
| (b) the committed station is right (a hand fix beside it): `kept` -> `hand`, reason in the notes | 3 | 0 | 0 | 3 |
| (c) both wrong: station set by hand from a frame, locked `hand` | 0 | 1 | 0 | 1 |

Then one `merge` (moved the 116 released rows, nothing else) and `merge --dry-run` moves 0 rows. No `kept` row is left:
the files now lock 38 rows, all `hand`.

Why the kept rows were off: they were placed under the alignment as it stood before later checked anchors and never
followed them. The 2025 film's rows at km 10.6-12.3 predate the 12 Dec km-12 anchors (2025 film 193.3, 201.1 and
208.9 s); the 2023 film's rows at Keppel Gate to Creg-ny-Baa predate the 14 Dec re-check of Kate's Cottage (anchor
1127.06 s = 54,608, which found the 2023 timing 29 m late there); the 2023 rows at the Bedstead and the Nook predate
the 0.34 Nook re-fit (anchors 1227.6 s = 59,487 and 1229.6 s = 59,527); the 2025 film's long barrier rows at the
Gooseneck to Guthrie's predate the 14 Dec re-anchor (743.4 s = 43,002). In every case the row's neighbours had moved
with the anchor and the kept row had not, so it left a gap or overlapped them.

## (a) Released: the biggest moves, with evidence

SEEN = in a film frame cut at the time named (frames and renders in `out/kept036/`, not committed).

**2025 film (video_harrison), the Hawthorn to Ballacraine, 184.4-210.1 s: 25 race-day rows, moved back 2-212 m.**
The anchors 188.5 s (the Hawthorn, 10,900), 193.3 s (grey gable, 11,253), 201.1 s (white gable with the wall lamp,
11,787) and 208.9 s (Ballacraine, 12,261) are all checked against the 2023 film and the map. SEEN: 188.5 s the
Hawthorn's crowd on the left; 193.3 s the tall grey gable on the left (the crowd at the wall straight after it);
200.9 s the white house ahead left with a grey car beside it (row "1 grey car by white house": was 11,986, now 11,774,
the mapped house 11,774-11,800 L; the old station is in the empty stretch before Ballacraine); 204.7 s spectators
standing on the left bank, one in red (row "6 seated on bank, 2 standing by a motorbike": was 12,191, now 12,064);
208.4 s Ballacraine's white hotel ahead left with people at the bottom left (now 12,244, was 12,258).

| Row (2025 film) | Was | Now | Moved |
| --- | --- | --- | ---: |
| 200.9 s L furniture cars (grey car by the white house) | 11,986 | 11,774 | -212 |
| 201.4 s R marshals, 2 in orange on the verge | 12,025 | 11,819 | -206 |
| 202.1 s L people few@bank_top | 12,080-12,170 | 11,893-12,027 | -187 |
| 198.7 s L barrier padding | 11,823 | 11,645 | -178 |
| 197.8 s L barrier none (to Ballacraine) | 11,758-12,285 | 11,594-12,285 | -164 / 0 |
| 196.8 s L barrier air_fence (red, white lettering) | 11,687-11,758 | 11,540-11,594 | -147 / -164 |
| 193.3 s L people crowd@wall | 11,346-11,542 | 11,253-11,418 | -93 / -124 |

**2025 film, Gooseneck to Guthrie's, 2 long race-day rows, end moved back 97 and 198 m.** 691.6-744.0 s R barrier
none ended at 43,216, 198 m past the next row (the white armco with a yellow band at Guthrie's, 744.0 s = 43,018,
anchored 14 Dec at 743.4 s = 43,002); now ends at 43,018. 696.1-726.5 s L barrier none ended at 42,127 over the blue
air fence that starts at 42,030; now ends there.

**2023 film (video_2023), Keppel Gate to Creg-ny-Baa, 1118.8-1144.7 s: 21 paint and 37 race-day rows (with the ends of five long
Mountain rows from 1043.7-1082.3 s), moved on 1-38 m.** Anchors 1119.49 s (Keppel Gate car park, 54,290), 1127.06 s (Kate's Cottage, SEEN in three frames 14 Dec)
and 1145.19 s (Creg-ny-Baa Back Road, 55,433). SEEN: 1122.7 s the small green-outlined triangle on the road at the
bottom left of the frame (row now 54,412, was 54,395); 1126.9 s Kate's Cottage ahead right; 1127.3 s the cottage just
passed, the marshals in orange 40-60 m ahead in the lay-by after the wall (row "about 6 in orange in a lay-by just
after the white house": was 54,627, at the cottage's end, now 54,663); 1128.3 s the marshals out of view on the right
(abeam). The roadside rows here already follow these anchors; the kept rows sat 17-38 m short of them.

**2023 film, the Bedstead to Governor's Bridge, 1206.5-1239.1 s: 22 paint and 3 race-day rows, moved on 0-72 m.**
Anchors 1219.6 s (Hailwood Avenue, 59,153), 1227.6 s (the drive with the pale rendered house, 59,487, 0.34 Nook re-fit)
and 1229.6 s (the Nook's closed old road, 59,527). SEEN: 1227.0 s the drive with the pale house and concrete panel
fence about 25 m ahead on the right (camera 59,459 by the film): the paint row "side road mouth on the right" (edge
none) was 59,406-59,424, 65 m short of the only mapped mouth; now 59,459-59,480, and the give-way row "side road, no
line seen" (1227.2 s) snaps to the mapped mouth 59,487 (was 59,415).

The rest are ends of long rows set before an anchor moved their neighbour (2 roadside: 1218.5 s L sod bank end
59,219 -> 59,235, 1219.6 s R junction mouth end 59,168 -> 59,172, each now meeting the next row; 2 race-day rows at
Laurel Bank, ends 4 and 9 m; the paint rows below).

## Paint rows changed (road-paint rule: each move and its reason)

All are 2023 film rows. Reason for (a): the row's frame label and film time, placed through the checked anchors named
above (the roadside rows of the same film time already stand there); the old station predates the anchor and left the
row short of, or overlapping, its neighbours. Only stations changed, no value, except the (c) row.

| Film time (s) | Kind, side, value | Was | Now | Note |
| --- | --- | --- | --- | --- |
| 84.1-97.0 | edge L none | 2,856-3,517 | 2,856-3,558 | end meets the next row (solid, 3,558) under the 13 Dec Snugborough hold (+40 m at 96.8 s, 30 mph terminal signs map 3,587 about 25 m ahead in the 97.0 s frame); closes a 41 m gap with no L edge row |
| 219.1 | give_way R | 10,660 give_way_line | 10,578 stop_line | (c), below |
| 268.2-273.6 | centre lane_dashes | 12,980-13,327 | 12,980-13,321 | end meets the next row (13,321) under the 0.35.1 Laurel Bank hold |
| 1043.7-1143.2 | edge L solid | 50,387-55,367 | 50,387-55,372 | end at the Creg back-road row |
| 1051.7-1125.4 | edge R solid | 50,808-54,499 | 50,808-54,529 | Kate's Cottage anchor |
| 1118.8-1126.9 | centre double_solid | 54,273-54,564 | 54,273-54,601 | ends at the cottage (54,604-54,624) as its note says ("Keppel Gate to Kate's Cottage") |
| 1122.7 | other L green_triangle | 54,395 | 54,412 | SEEN at the bike in the 1122.7 s frame |
| 1125.4-1126.9 | edge R broken | 54,499-54,564 | 54,529-54,601 | along the stone wall to the cottage |
| 1126.9-1128.2 | centre broken_L_solid_R | 54,564-54,622 | 54,601-54,657 | "at Kate's Cottage" |
| 1126.9-1141.4 | edge R solid | 54,564-55,303 | 54,601-55,311 | |
| 1128.2-1132.9 | centre double_solid | 54,622-54,852 | 54,657-54,878 | |
| 1132.9-1134.7 | centre lane_dashes | 54,852-54,948 | 54,878-54,970 | |
| 1133.1-1133.3 | other C yellow_crosses | 54,862-54,872 | 54,888-54,897 | |
| 1134.0 | arrow C deflection | 54,910 | 54,934 | |
| 1134.7-1137.1 | centre warning_dashes | 54,948-55,081 | 54,970-55,098 | |
| 1136.3-1140.7 | other B yellow_crosses | 55,033-55,280 | 55,052-55,290 | |
| 1137.1-1144.7 | centre lane_dashes | 55,081-55,421 | 55,098-55,422 | |
| 1137.4 | other R white_arrowheads | 55,095 | 55,112 | |
| 1139.3 | other R white_arrowheads | 55,201 | 55,213 | |
| 1141.4-1143.4 | edge R broken | 55,303-55,373 | 55,311-55,378 | |
| 1143.2-1144.4 | edge L broken | 55,367-55,410 | 55,372-55,412 | Creg back-road mouth (anchor 55,433) |
| 1143.4-1144.7 | edge R solid | 55,373-55,421 | 55,378-55,422 | |
| 1144.4-1144.7 | edge L solid | 55,410-55,421 | 55,412-55,422 | |
| 1144.4-1144.7 | race R painted_kerb | 55,410-55,421 | 55,412-55,422 | |
| 1211.8-1219.7 | edge L solid | 58,916-59,158 | 58,916-59,160 | |
| 1219.0-1220.0 | edge R none (Bedstead junction) | 59,128-59,168 | 59,128-59,171 | |
| 1219.1-1220.1 | centre hatch | 59,135-59,172 | 59,135-59,177 | |
| 1219.1-1220.1 | hatch ghost_island | 59,135-59,172 | 59,135-59,177 | |
| 1219.1-1221.5 | race R painted_kerb | 59,135-59,212 | 59,135-59,226 | |
| 1219.7-1220.6 | edge L broken | 59,158-59,186 | 59,160-59,194 | |
| 1220.0-1222.2 | edge R solid | 59,168-59,233 | 59,171-59,252 | |
| 1220.1-1229.7 | centre lane_dashes | 59,172-59,516 | 59,177-59,529 | to the Nook (anchor 59,527) |
| 1220.6-1221.8 | edge L solid | 59,186-59,221 | 59,194-59,237 | |
| 1221.8-1222.6 | edge L broken (gateway) | 59,221-59,247 | 59,237-59,268 | |
| 1222.2-1222.9 | edge R broken (footpath gate) | 59,233-59,255 | 59,252-59,279 | |
| 1222.6-1228.2 | edge L solid | 59,247-59,452 | 59,268-59,498 | |
| 1222.9-1227.0 | edge R solid | 59,255-59,406 | 59,279-59,459 | |
| 1227.0-1227.5 | edge R none (side road mouth) | 59,406-59,424 | 59,459-59,480 | SEEN 1227.0 s, mouth mapped 59,487 |
| 1227.2 | give_way R none | 59,415 | 59,487 | snapped to the mapped mouth (anchor 1227.6 s) |
| 1227.5-1252.8 | edge R solid | 59,424-60,110 | 59,480-60,110 | |
| 1229.3-1230.0 | edge L none (Nook leaves the main road) | 59,500-59,527 | 59,520-59,540 | the closed old road mapped 59,527 L |
| 1229.7-1240.3 | centre none | 59,516-59,842 | 59,529-59,843 | |
| 1230.0-1240.3 | edge L solid | 59,527-59,842 | 59,540-59,843 | |
| 1231.0-1233.6 | race L painted_kerb | 59,568-59,660 | 59,580-59,668 | |
| 1231.0-1232.5 | race R painted_kerb | 59,568-59,622 | 59,580-59,632 | |
| 1237.9-1239.1 | race L painted_kerb | 59,806-59,828 | 59,809-59,830 | |

The 14 Dec holds in `data/paint_survey_holds.csv` (2.8-3.5 km and 59.4-60.3 km, "paint changes need Chris's
approval") are unchanged: they still hold the rows they were written for. The rows above at those places were
kept by the lock, not by the holds.

## (b) Committed station right: kept -> hand

- Roadside 2023 398.5 s R open_grass 19,071-19,089: ends where the hand-placed garden-wall row (398.8 s, re-read 15 Dec)
  starts; the film's 19,085 would overlap it by 4 m.
- Roadside 2023 489.0 s R building_front 23,400-23,428 ("the R half of the old chapel row"): split by hand, starts where
  the fence row before it ends; the film's 23,398 would overlap 2 m.
- Roadside 2023 1209.4 s R pavement_only 58,930-58,944: starts where the hand row 1208.7 s (Signpost check 13 Dec: kerb,
  footway and timber fence 58,872-58,930) ends. The film's 58,885 would lay it over that row. SEEN 1210.6 s: the dark
  wall with the gold plaques ahead right, as the note says.

## (c) Both wrong: Greeba Bridge give-way -> stop line on Mill Road

Paint 2023 219.1 s R, "closed side road by phone box (yellow barriers); triangle not seen", stood at 10,660 as a
give_way_line snapped to a mouth the map no longer has; the film alone puts it at 10,623, on the clipped hedge (no
mapped mouth within 40 m). SEEN, full-resolution frame 218.6 s: a stop line and STOP lettering across the Mill Road
mouth behind the yellow barriers, right, beside the bike; 217.6-217.9 s the phone box and marshals at the same mouth
(anchor 218.1 s = Mill Road 10,578). Now 10,578, `snapped_to` "unclassified Mill Road", value stop_line, locked hand.
ESTIMATED: the line's station is the mapped mouth's, +-10 m.

## Section builds before and after (not committed)

Temporary sections (`config/course.yaml`, not committed) `kept_haw` 10.45-12.55 km and `kept_creg` 54.15-55.60 km,
built from staging-0.36 and again after the merge, rendered with `--textures out/backup/build_lap_v0.35.1/textures`.
Sheets (film frame SEEN | before | after): `out/kept036/sheet_haw_before_after.jpg`,
`out/kept036/sheet_creg_before_after.jpg`.

| Check | Hawthorn-Ballacraine (10.45-12.55 km) before -> after | Keppel-Creg (54.15-55.60 km) before -> after |
| --- | --- | --- |
| `tools/accuracy_check.py` edges agree | 94.1 % -> 94.1 % (422 station-sides, no verdict changed) | 94.5 % -> 94.2 % (292; one cell: 55,350 L, the Heras panels behind the Creg stand, a 2 m barrier no longer within the cell) |
| buildings the film saw, present | 88.0 % -> 88.0 % | 75.0 % of 8 after (no roadside or building data changed there) |
| `tools/raceday_check.py` barrier right type | 46/48 (95.8 %) -> 41/43 (95.3 %); absent kept 304/317 -> 308/321; agree 94.2 % both | 38/45 (84.4 %) -> 40/46 (87.0 %); agree 93.2 % -> 93.5 % |
| people (from `crowd_people.csv`; the checker reads none in a section build) | L side, 2025 film rows: 17 people at 11.5-11.6 km (the old crowd@wall run 11,346-11,542) gone; 11.3 km 25 -> 34 (the wall crowd now 11,253-11,418); 11.9-12.0 km 10 -> 36 (the bank spectators now 11,893-12,155) | L 54.60 km 4 -> 0 and 54.65 km 0 -> 4 (the two on the bank opposite Kate's Cottage now 54,640-54,658); R lay-by marshals' group follows to 54,654-54,684 |

What the renders show (sheets above; SEEN = the film frame, the render is the build):
- 11,740 m (2025 film 200.32 s): before, a red air fence stood along the left kerb there (the kept row at
  11,687-11,758); the film shows hedge and trees on the left, no air fence. After: hedge, as the film. The air fence
  is now at 11,540-11,594, where the film is at 196.8-197.8 s.
- 12,040 m (203.90 s): after, two spectators sit on the left bank (rows 202.1-205.0 s now 11,893-12,155); before,
  none until 12,080.
- 54,560 m (2023 1126.09 s): after, the right edge line is broken along the wall to Kate's Cottage, as the paint row
  says. SEEN at full resolution: solid beside the camera at 1125.8 s (54,546), dashed beside it at 1126.6 s (54,586).
  The row now starts 54,529 (was 54,499): closer, still about 20-50 m early. ESTIMATED: the paint rows are timed by
  their 20 m frame labels; not moved further by hand.
- 54,640 m (1127.80 s): after, the centre is the broken-left/solid-right pair (row 1126.9-1128.2 s now 54,601-54,657)
  and a spectator stands on the left bank top; before, the double solid line ran on. The frame at 1127.6-1128.4 s
  shows two centre lines; whether the rider-side one is broken is not resolvable at this size (the row's own note says
  "looks broken").
- 54,900 m (1133.37 s): the deflection arrow is now 24 m further on (54,934), as the film's 1134.0 s.
