# Piers and gates

**Living.** Gate piers and gates at openings beside the course: the rules that draw them, what the films show, the
switches, and how to count them on a build. Task T-083 (19 Dec 2026), from Chris's drive of 0.39.1: "Random stone wall
columns at side road entrances throughout course not connected to a wall", "Random brown roadside gates need
reviewing", "Review gate on inside of left hand band at Black Hut".

## Counting them: `tools/lone_piers.py`

    python tools/lone_piers.py <build dir> [--from m --to m] [--all] [--csv out.csv]

Reads the built scenery (`scenery_s*.obj` on a lap, `scenery.obj` on a section) and finds by shape:

- **piers**: a free-standing block in Walls or Furniture, in stone, render, brick or pebbledash, at most 1.0 m across,
  0.35 m or more thick, 0.7-2.2 m high. **Joined to a wall** when a masonry face (Walls other than banks, fences and
  hedges; Buildings) comes within 1.0 m of it. **Film piers** when not joined but a film opening row within 15 m on that
  side names piers, pillars or gateposts. Everything else is **lone**; the tool says whether a lone pier at least
  touches a hedge, bank or fence ("soft") or nothing.
- **gates**: a thin cluster in Furniture's atlas material 2.3-6 m long (a five-bar gate with its posts) or a 1 m garden
  gate, the look of its bars read back from the atlas, the nearest survey `opening` row on that side within 30 m
  (film, time, note) and the dressing rule's row where the dressing drew it.

Exit 1 if any pier is lone. The acceptance count of T-083 is the "not joined to a wall" figure: zero, or each one a film
pier. About 50 s on a lap.

## The rules (config/course.yaml `scenery.piers_gates`; code `pipeline/piers_gates.py`)

| Where | 0.39.1 | Now (switch on) |
| --- | --- | --- |
| `scenery._junction_ends`: a farm or private mouth (service, track) | a pier each side of every mouth, whatever the edge, white 55 % or stone, drawn one by one | held until every wall is drawn; stands only against a masonry wall (or on its free end within 2.5 m), in that wall's stone or white; one look per mouth |
| `scenery._gateposts`: a film `drive` row | a pair of posts 1 m off the edge whatever the wall's setback | held likewise; a note naming piers (`names_piers`) lets them end a hedge or bank too; the note's word for them ("white gate pillars") wins over the wall's look |
| `scenery._gateposts`: a film `field_gate` row | a five-bar gate whatever the note; colour by note, else dark brown one time in three; dark brown posts always | a leaf only where the note names a gate or is empty ("gap in hedge", "sandy track into field", "yellow barrier across field entrance": none; a note naming pillars gets the piers); the look from the words for the gate itself; piers each side where the note names them ("timber gate between stone piers") |
| `dressing.field_gates`: a map track's mouth | a gate by share where no film row contradicted it (16 on 0.39.1, every one a rule) | only where a film row on that side names a gate; none where no film reads the side |
| `dressing.front_boundaries`: garden gates in a rule-made front wall | by share | only where a film row within 20 m names a gate; the gap between the pillars stays open |

Gate looks (`gate_look`): metal, galvanised, steel or tubular = `steel_grey` (before timber: "metal gate with timber
posts"); a white gate ("white gate", "white timber gate", "white-painted"; not "white notices", "white house", "white
gateposts") = `steel_white`; timber or wooden = `timber_look`; no word = `steel_grey`. `timber_look` and `post_look` are
`sill_stone` (0.72, 0.70, 0.66), the atlas's nearest flat look to weathered or pale timber (ESTIMATED; the atlas is full,
so no new cell). `pole_wood` (0.36, 0.28, 0.20) was the "brown gate".

Each part has its own key; `enabled: false` = every pier and gate as 0.39.1.

## What the films show (SEEN, observation only)

- **Black Dub forecourt, 14,465-14,505 R** (2022 car film 879-881 s): a low clipped hedge, then the open forecourt and the
  grey-clad building: no piers. 0.39.1 stood four (`_junction_ends`, white and stone mixed); none now.
- **Black Hut, 47,468 L** (inside of the left-hander; 2023 onboard 984.5 s): a weathered silver-grey timber five-bar gate
  with a diagonal brace, white notices on it, hung on a timber post in a post-and-wire fence, a small tarmac pad in front.
  The survey note "timber five-bar gate with white notices" drew it white (`steel_white`) on a dark brown post; now pale
  weathered grey leaf and post. The Black Hut is at 47.25-47.52 km (`data/corner_names_film.csv`), not 49.5 km.
  The 2022 car film is in fog here and does not show the gate.
- **28,300 R** (2023 onboard 581.6 s): a pale natural timber five-bar gate between white rendered capped piers.
- **6,715 R** (2022 car film 444 s): a galvanised tubular field gate hung in a hedge, no piers.
- **20,970 R** (2023 onboard 437 s): weathered silver-grey timber post-and-rail beside the timber field gate.
- **16,250-16,384 R** (2022 car film 981 s): grass bank with gorse, no piers (0.39.1 stood six). The left side there has
  white piers with ball finials at a drive, which the model does not draw (not in the survey as piers).
- **24,540 R** (2022 car film 1,430 s): hedge and the house front, no piers (0.39.1 stood two at the house).
- Survey notes on field gates: 63 metal or galvanised, 46 timber, 16 white, 53 with no word.

## Counts

0.39.1 lap (`tools/lone_piers.py`, measured): 639 piers; 336 not joined to a wall (182 touching nothing, 154 against
only a hedge, bank or fence); 50 film piers. 73 gates: 39 `steel_grey`, 24 `pole_wood`, 8 `steel_white`, 2 garden;
59 with a film gate within 25 m, 17 the dressing rule's.

Six sections, switch off and on (19 Dec, measured): Black Dub 14.2-14.9, Black Hut 47.1-47.8, Crosby 5.6-6.3,
28.0-28.7, 16.2-16.7, 24.4-25.0 km. Piers 57 -> 33, not joined to a wall 33 -> 0, film piers 7 -> 8 (each a note naming
piers). Gates 12 -> 11 (the rule gate at 28,418 R gone), `pole_wood` 5 -> 0. Scenery faces 465,410 -> 464,960, objects
1,012 -> 1,011.

Lap after (ESTIMATED from the sections, to be measured on the next lap build): about 370 piers, 0 not joined to a wall;
no `pole_wood` gate; the 16 dressing rule gates down to the few where a 2023 or Harrison note names a gate
(23,995 L "timber gate between white gateposts" is one); field gates whose note names no gate (about 30 rows) open.

## Not done

- Piers the films show where no rule draws any (16,250 L, white piers with ball finials): a survey pass for piers.
- The gate stands 1 m off the edge whatever the film's setback (the Black Hut gate is 3-5 m back on its pad).
- `sill_stone` is a stand-in colour; a weathered timber look (bark-grey, textured) would need a new family look in
  `styles.py` (objects lane).
- Pier against a house front: houses are not in `edge_log`, so a pier there is dropped unless a wall is drawn too.

## The last two lone piers (T-094 items 4-5, 19 Dec 2026)

`tools/lone_piers.py` on the 0.40.1 lap listed two: **19,995 L** (`Walls_079_bld_stone`, 1.21 m, nothing within 6 m)
and **38,859 L** (`Furniture_156_bld_render`, 1.68 m, the white rendered wall's end 1.8 m away). Cause: `resolve()`
judges a pier against the walls as logged (`edge_log`), and both walls were drawn shorter than logged (cut back at the
lane's and the drive's mouth), so each pier stood where its wall had been. On section builds (map stations) both piers
meet their wall, so the fault is a lap-only interplay of the survey's lap stations with the map's mouths.

- SEEN 19,995 L: car2022 1,169.8 s and 2023 415.5 s - the mortared stone wall ends at the lane in one squared end block
  (the 19,987 L pier, joined); nothing stands alone across the lane.
- SEEN 38,859 L: 2023 795.0-796.3 s - the villa's low white wall, then the grey semi's low stone wall; no tall pier
  where they meet.
- `scenery.piers_gates.final_check` (on; false = 0.40.2): after every wall is drawn and cut, a pier `resolve()` stood
  is taken out again when no masonry face of the finished Walls, Buildings or BldBack meshes comes within `join_m`
  (the tool's own test; its pair partner, caps and blocks under 1 m across do not count). Stat `piers_gates.pruned`.
- `scenery.piers_gates.pier_over_wall_m: 0.3` (null = 0.40.2): a rule's pier stands at most 0.3 m above the masonry
  wall it ends (ESTIMATED: a gatepost a course or two proud of the coping), never below 0.75 m. Film piers keep theirs.
- Sections p094a (37.8-39.1 km) and p094b (19.6-20.3 km), off then on: piers 64 / 3 both ways, not joined 0 / 0, pruned 0
  (the fault needs the lap); heights 38,864 L 1.45 -> 1.14 m, 19,990 L 1.14 -> 1.08 m, 19,998 L 1.46 -> 1.11 m.
  `walls_on_pad.py` and `feet_on_pad.py` unchanged (17 and 0 objects on tarmac, the 17 are 38,855 R, not piers).
  Switches off give byte-identical scenery, LOD1 and track OBJs to the build before the change.
- To check on the next lap: `tools/lone_piers.py build/lap` 0 not joined; `piers_gates.pruned` about 2.

Sheets (private): `work/piers_r2_t094/sheet_19995L.jpg`, `sheet_38859L.jpg`, `sheet_38200R_swan.jpg`.
