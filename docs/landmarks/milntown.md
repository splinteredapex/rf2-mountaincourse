# Milntown: the estate's entrance (37,180 R) and its corner at Glen Auldyn Road (36,890-36,905 R)

T-047. Chris, after 0.36.0: "Milntown estate entrance and signage missing." Then, 19 Dec 2026: "Milntown entrance
profile and signage. Note this isn't at Glen Auldyn road, it's an access road to the estate at the location pinned in
my map" (pin 54.321120, -4.401050 = lap 37,179 R, 11 m from the centre line, opposite Faaie Wyllin).

Two places, two switches in `config/course.yaml` scenery:

| Switch | Where | What | false gives |
| --- | --- | --- | --- |
| `milntown_gate` | **The entrance**, the estate's own drive, lap about 37,176-37,179 R (map 37,180-37,183) | bellmouth walls, two white piers, gate leaves, the drive, two estate boards, the green banner, the parish sign; the corner board's wording as the entrance's | the build before it (0.40.4 with `milntown_entrance`) |
| `milntown_entrance` (name kept) | **The estate's corner** at the Glen Auldyn Road mouth, 36,899-36,905 R. Not the entrance | the white board behind the wall and the blue no-through-road sign | 0.40.4 (the walls only) |

Words: **SEEN** = in a film frame or photo; **SEEN 2010** = in Chris's two Street View screenshots of October 2010
(private, `work/milntown_t047/chris_2026-12-19/`, observation only, nothing copied); **ESTIMATED** = a rule or a guess.
Stations below are the build's map stations (lap + about 4 m here) unless they say lap.

## The entrance (switch `milntown_gate`)

### Where

The map's service road (the estate drive) meets the course at map 37,180 R (lap 37,176), 3 m from Chris's pin. The
films agree once their timing is allowed for: the 2022 car film passes Faaie Wyllin's give-way line (left) at 2098.5 s
with the pier tops just ahead, and the 2023 onboard has Faaie Wyllin's STOP at 752.7 s and the piers abeam at
752.95-753.0 s. The survey rows for the piers (2023 37,197-37,209 R, Harrison 37,199-37,207 R) and the board
(car 2022 37,177 R, 2023 37,215 R) run 20-35 m late, as at 36,900. The gate is tied to the mapped drive and the pin.

### What the films show (2016-2026) and what 2010 adds

- SEEN 2023 onboard 752.85-753.2 s (race week, sun; 2560 x 1440 frames): the near estate wall ends at the road with a
  dark post carrying a small white sign, then curves in to a **square white pier with a stepped cap, a pointed top and a
  finial**, set well back; behind that pier a **white board on two posts seen from its back**; the far pier at the end
  of the far wall, which curves back out to the road; a tarmac apron; **yellow race barriers across the drive** between
  the piers, no gate leaf across (open). About 20 m on, a white board behind the wall and a yellow "VIP Pass" banner on
  the wall.
- SEEN 2022 car film 2097.5-2101.1 s (April, bare trees): both pointed pier tops over the near wall; the board behind the
  west pier from its back (grey, battened, on posts), facing the traffic from Ramsey; then the second board, facing the
  traffic coming: white, a thin dark border with cut corners, a **green script title, a shorter green line, small print**
  (not readable), and a **green picture banner** (the cafe) on the wall under it.
- SEEN Harrison 2025 615.6 s: the white pier at the wall's end, the board beyond (corroboration; wide lens).
- SEEN 2010: rubble walls with upright coping, about 1.1 m, curving in from both sides; piers about 2 m with the finial;
  a dark green iron gate (one leaf half open); the board by the west pier on dark green posts, about 2.2 x 1.5 m, bottom
  about 1.6 m: "Milntown" (dark script, a quatrefoil) over "ESTATE & GARDENS", then two panels "CAFE & RESTAURANT" and
  "GARDENS" with CLOSED slats, telephone numbers and the web address; a second board of the same design about 25 m east;
  in front of the wall by the first board a small white square sign with a blue Celtic cross and "Parish of Lezayre" on
  a grey post; lawn, trees and a low white outbuilding behind.

**Where the films and 2010 differ.** The 2022 board beyond the gate has no two-panel lower half: a title, one shorter line
and small print. The west board's face is not seen in any film (only its back), so its wording today is unknown. The
gate leaves: 2010 a leaf hung half open; 2023 none across (barriers). The 2023 small sign at the wall's end is too small
to read; it stands where the 2010 parish sign stood.

### What was built (`config/landmarks.yaml`, "Milntown, estate gate" and the five entries after it)

- **Estate gate** (`type: gate`, new: `estate_gate` in `pipeline/landmark_models.py`) at 37,180 R: piers 0.6 m square,
  shaft 1.45 m, a cornice and a step, a four-sided pointed top and a finial (about 2.1 m in all), white render, their
  road faces 5.6 m beyond the edge, 4.4 m clear between them; two **dark green gate leaves drawn open**, swung back along
  the drive (rails and bars, `door_green`); a **rubble wall each side** (the scenery's `stone_wall`, 1.1 m, note "stones on
  edge") on a curve from the road's wall line (1.2 m beyond the edge, 8.8 m either side of the gate's middle) into the
  pier's outer face.
- **The drive** (`type: ground`, carpark tarmac, kept clear of trees), 37,178-37,182 R, straight in, 16 m.
- **Estate board at the gate** (`type: board`, 37,175 R, 4.8 m beyond the edge): 2.2 x 1.5 m, bottom 1.6 m, on dark green
  posts, `faces: departure` (new: it faces the traffic from Ramsey, turned 55 degrees towards the road, so the rider sees
  its back); face: **MILNTOWN** in green over **ESTATE & GARDENS** in black.
- **Estate board beyond the gate** (37,200 R, 3.0 m): 2.4 x 1.1 m, bottom 1.5 m, faces the traffic coming, turned 25
  degrees; **MILNTOWN** over **ESTATE & GARDENS**, both green.
- **Green banner on the wall** (37,199 R, on the wall's face): 2.6 x 0.8 m, plain green.
- **Parish sign** (37,171 R, 0.5 m, at the road end of the near wall): 0.45 m white square on a grey post, a blue cross
  (a `+` glyph added to the block font).
- Edge data, all with `switch: milntown_gate`, in the shared `config/course.yaml` scenery block (data entries only; no
  rule changed): `survey_edge_fixes` 37,172-37,189 R `open_grass` (the straight estate wall stops where the curves meet
  it); `survey_opening_drops` 37,203 R (video_2023) and 37,207 R (video_harrison), the late rows that cut a second
  opening with two rule posts; `junction_fixes` 37,176 R `drop` (the map's drive runs in at about 45 degrees and its
  7 m mouth swept under the west pier and wall).

ESTIMATED: the station (+-3 m); every size, set-back and turn; the curve; the leaves drawn open and as plain bars; the
boards' wording today (title and line as 2010; panels, CLOSED slats, telephone numbers and web address left off; no
script font: our block capitals); the banner drawn plain (its pictures not drawn); the cross plain, the parish's name
left off.

## The corner at Glen Auldyn Road (switch `milntown_entrance`)

SEEN 2022 car film 2080.8-2081.6 s, 2023 onboard 747.9-748.1 s, Harrison 611.4 s: at the far corner of the side road on
the right (lap 36,890, opposite the white lodge), a blue sign on a grey post and, behind the wall on the lawn, a large
white board on two dark posts. **No gate piers, no gates: this is not the entrance.** The films' alignment runs 30-40 m
late here (car 2022 2080.8 s is labelled 36,916 with the car 8 m short of the mouth), so both pieces are tied to the
mapped mouth.

- **The blue sign** (36,899 R): re-checked against the parish sign's design (19 Dec). The 2022 car film frames show a
  blue square with a white T and a red bar across its top: an ordinary **no-through-road plate**, not the parish's white
  sign with a blue cross. Kept as built (white T on blue); the red bar is still not drawn.
- **The board** (36,905 R): its layout in the 2022 frames (white, a green title line, a shorter line under it, two lines of
  small print at the bottom) matches the 2022 board beyond the gate, so it is taken to be the same design. With
  `milntown_gate` on it reads **MILNTOWN / ESTATE & GARDENS** as the entrance's boards; with it off, MILNTOWN / ESTATE AND
  GARDENS as before. No film reads its words: ESTIMATED.

Milntown House is not seen from the road in any film (map footprint 873 m2, about 165 m back): not built.

## The apron (switch `milntown_gate`, junction-pads, 19 Dec 2026)

The bellmouth between the course's edge and the piers was grass: the course's verge strip covered the first 5 m and a
landmark's ground entry cannot pave inside it. It is now a junction layout of its own, "Milntown, estate drive" in
`data/junction_layouts.yaml` (no arms, one `areas` polygon, `kerbs: none`, `mouth_rows: layout`): 47 m2 of the
course's own asphalt from the edge to the piers' road face (5.6 m), its outline the landmark's two wall curves kept
0.2 m clear of their faces, flush with the course's edge (no kerb, no step, no paint; the ground held 3 cm under it and
back to the ground model over 17 m, so the piers, walls and boards now stand about 0.9 m lower, on the apron's level,
where the ground model had them on a 1 m rise). SEEN 2023 onboard 752.85-753.0 s, 2022 car film 2098.5-2099.3 s and
2010 (Chris's screenshot, observation only): tarmac from the road's edge to the gate, flush, no kerb line. The map's
east bellmouth wall (OSM w1155111781), which starts at the map's own gate 2 m west of and 2 m behind the landmark's
piers and so ran diagonally across the drive between them (1.05 m high, 4.8-5.1 m beyond the edge at the gate's
middle), is dropped under the same switch (`mapped_barriers_as`); the landmark's curved east wall stands for it. The
landmark's walls and the apron agree (no gap over 0.3 m). Section jp_m (map 36.6-37.6 km), against HEAD: the 11
RaceSurface objects identical vertex for vertex, no paint object changed; `milntown_gate: false` gives all 28 CSV and
OBJ files identical to HEAD with it false; `pad_on_road` 0 and 0, `walls_on_pad` 0 and 0 (2 rows, the map's wall and
the landmark's coping, before that wall was dropped), `feet_on_pad` the same one row at the section's end; cost +117
triangles and +1 object in `track.obj`, -513 triangles in `scenery.obj` (the map's wall and a tree on the apron).
Evidence (private): `work/junction_pads/sheet_milntown_apron.jpg`.

## Not built (left over)

- The drive beyond the piers renders as bare ground in the offline renders (the landmark's ground entry; not checked
  in the game), and it climbs about 1 m to the lawn within about 15 m of the piers (the ground model).
- The map's west wall (w1155111780) ends in a short return behind the landmark's west curve, on the lawn (not on the
  apron): left as it is.
- The bellmouth walls' tops render flat (the coping note did not give stones on edge on this landmark's walls).
- The boards' lower panels and small print; the banner's pictures; the parish sign's words; the no-through-road sign's
  red bar; the lodge's pointed-arch doorway at Glen Auldyn Road (left).
- For the edge lane: the survey rows 36,880-37,215 R run 20-40 m late (car 2022 anchor at 2083.0 s; the gate rows above).

## Check in the game

Past the 30 roundels before Ramsey, Faaie Wyllin on the left: on the right the estate wall curves in to two white
pointed piers set back with the green gates open across a flush tarmac apron (no kerb, no paint), a tall white board behind the near pier showing its back, a small
white sign with a blue cross at the near wall's end, then a white MILNTOWN board behind the wall with a green banner
under it. Nothing on the course's tarmac. Earlier, at the Glen Auldyn Road corner, the white board and blue sign as before.

## Cost and checks (section m047b, map 36.6-37.6 km, 19 Dec)

- `milntown_gate` on against before: `scenery.obj` 402,147 -> 403,433 triangles (+1,286); `lod1.obj` 13,478 -> 13,568
  (+90); objects 229 / 42, unchanged (`objects.csv` 370 rows both); no new texture or material.
- `milntown_gate: false`: all 28 CSV and OBJ files of the section identical to the build before the change.
- `tools/walls_on_pad.py`: 0 before, 0 after (4 while the map's skewed drive was kept: why it is dropped).
  `tools/pad_on_road.py`: 0 and 0. `tools/lone_piers.py --all`: 13 piers before, 10 after (the late opening's rule posts gone),
  0 not joined to a wall both times.

Evidence (private): `work/milntown_t047/gate/` - frames `car_*.jpg`, `v23_*.jpg`, `har_*.jpg`, crops, and
`sheet_t047_gate2.jpg` (car 2022 2099.3 s, 2023 752.95 s, the render facing the gate before and after, driver's-eye at
37,150 before and after, 0.40.1 textures).

The first part of T-047 (the corner, 19 Dec morning): section m047a 36.2-37.3 km, +366 triangles, no new object; sheet
`work/milntown_t047/sheet_t047.jpg`.
