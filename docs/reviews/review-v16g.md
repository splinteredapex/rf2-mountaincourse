# Independent review of build v16g

Written 11 Dec 2026 by a review session (Fable 5.2; read-only, this file is its only output). Nothing was
built, run in the game, committed or pushed. `reference-files/` was not opened. Follows `review-v16f.md`.

**v16g has not been seen in the game, and neither has any build since v15.1 (10 Dec 21:35).** At 10:43 the
install (`out/logs/build_mod_v16g.log`) was still exporting, with no error line; ModDev still held v16f, never
loaded (no `.cbash`: seen). Ready about 11:15 (estimate). Every in-game claim below is an **estimate**.

Read: `CLAUDE.md`; `build/lap` (`CHANGES.md`, `.aiw`, `.scn`, `.gdb`, gates, CSV logs, start-area OBJs, all 280
DDS headers, the seven JSONs); `build_v16g.log`; `git diff 3202951..90b7270`; handoff, findings, `performance.md`;
`windows/*.py`; `pipeline/textures.py`, `materials_json.py`, `aiw.py`, `dressing.py`. Reality: `docs/film-*.md`.
Words: **seen** = read in a file or log; **computed** = worked out here from the build's files (scripts not
kept); **estimate** = my judgement. Start-area stations are from station 0 (timing line about -150), within
1 m; a car is 2.0 m wide and 4.6 m long. Sources: the repo's own files and film logs; no web page.

## 1. Summary, most likely to cost the evening first

1. **The whole road now rests on a shader nobody has seen working here** (seen: no game run since `road_asphalt`
   went PBR in v16a; review-v16a 2.1 b never showed that a JSON can change a mesh's shader family). Was 59 % of
   the road faces, now 100 %. If the road is black, pink or chalky, the way back takes a minute: section 2.
2. **Garage spots now overlap the pit boxes** (computed). Spots sit in the box row at -2.75, +2.75 and +8.25 m
   from each `PitPos`: a car in its pit box overlaps the cars in garage spots 0 and 1 by 1.85 m each. Harmless
   in a race (cars start on the grid); in practice or qualifying with AI, a stopping car meets parked ones.
3. **"No brightness step at material joins" holds only inside the carriageway** (seen). `road_pitlane`,
   `road_side` (382 junction mouths), `carpark` and `pavement` have no `uv: road`, so they stay on the old shader
   with unmarked colour maps. If the two shaders read brightness differently, every mouth and the pit lane show it.
4. **The 2048 macro textures add 164 MiB and nothing the eye can use** (computed): halving any of the 39 back
   to 1024 changes it by 0.01 to 2.4 levels of 255 (rms); 16 of them by under 0.15. The generators draw slow
   colour drift, not detail. Load risk is small (estimate: warm 12 to 14 s against 20), but it buys nothing.
5. **The road loses its 512 m wear pattern everywhere** (seen: `overlay` is off, `materials.yaml:54`): each
   tarmac is one 2 m grain times one colour. Joins between tarmacs become hard-edged, and `tarmac_highgrip` is a
   sand-coloured strip (126, 110, 85) for 650 m, about 1.5 times as bright as the road, that no film logs.
6. **The pit lane is closed at both ends and the spots are clear of scenery** (computed): wall and collision from
   -175 to +45, `xpitin` -171, `xpitout` +40; nearest solid to a spot's car 1.1 m; AUX spots inside both gates.
7. **Flag panels and boards are as asked** (computed): no panel within 5 m of a mouth; the Creg pair gone; eight
   board runs of 26 to 36 m, none inside any carriageway, none with collision: nothing can block a road (3.4).
8. **`ab_albedo.py` is safe and correct** (computed: `plain` then `srgb` returns all seven files byte for byte).
   **Timing and AI:** the `.aiw` is the installed v16f.1 file but for 133 reverb values; the four crests are
   at 213, 218, 201, 176 km/h (computed). Nothing here has been seen since the line moved.

## 2. Tonight: a card for a short session

| If | Then | Cost |
| --- | --- | --- |
| First load is slow | Expected: the collision cache is rebuilt (52 to 112 s seen before). Judge the **second** load: pass is under 20 s | none |
| Road black, pink, or plainly wrong | Quit; move the seven files out of `ModDev\Locations\SnaefellMountain\Assets\Materials`; reload. The GMTs still carry the old shader, and its `b_`, `d_`, `s_`, `n_` maps are installed (seen: `textures.py:716-722`), so the road Chris rated returns (estimate) | 1 min |
| Road too dark or too pale but sane | Quit; `python windows/ab_albedo.py plain`; reload; compare. `srgb` puts it back | 1 min |
| Testing pits | Use a **race** session (pit boxes are free), or practice with no AI. Do not judge practice with 31 AI | none |
| Time for one look only | Start a race with AI: the grid leaves, a sector 1 time near Glen Helen. Then fps at 2 km (pass about 160) | 10 min |
| Keppel Gate and the Creg approach (54.0 to 54.3, 55.1 to 55.4 km) | Look for a sand-coloured road: right or wrong? | none |

## 3. The six checks

### 3.1 Seven tarmacs on L2IBLROAD

Seen: `materials.yaml:53-71, 130-137`; `materials_json.py:68-106`; `textures.py:716-731`. Computed: JSONs, DDS.

| Check | Result | Verdict |
| --- | --- | --- |
| Files | 7 JSONs, one per name in the list; `name` equals the GMT material name; shader `L2IBLROAD`; identical but for `name`, `albedoMap`, `overlayMap` | complete, consistent |
| Every named map exists | 8 of 8 in each: own `_Albr`, `_Ova`; shared `smc_road_Gr`, `_Rdt`, `_Mdm`, `_Bwm`, `smc_tarmac_Aos`, `n_tarmac`; three run-time slots blank as the game writes them | none missing |
| Albedo files | 7 of 2048 x 2048, DX10 header, DXGI 78 (BC3 sRGB), 12 mips, 5.59 MB; roughness in alpha 0.845 mean | as intended |
| Switched on | albedo, normal, AO/specular; RRGROOVE, RRMARBLES, DUSTEFFECTS, WETEFFECTS. Off: overlay, details, groove, marble and wet masks | as v16a |
| Grip surface and class | the `.tdf` matches on the material name (six `tarmac_*` blocks; `road_asphalt` on stock road); names unchanged; objects still `RaceSurface_*` | **none lost** (estimate: the JSON replaces only the drawing) |
| Old-shader road maps | `b_`, `s_` for all seven still written and installed (20 MB) | the fallback of section 2: keep |

- **Mean colour, sRGB (computed):** asphalt 91, 93, 96; bumpy 89, 90, 93; rubbered 86, 87, 90; shaded 76, 80, 84;
  bshade 76, 79, 83; worn 76, 78, 81; highgrip 126, 110, 85. Greys lean cool, as `film-2026-explained.md:300-321`.
- **Shade is counted twice** (estimate): `tarmac_shaded`, `_bshade` are 30 % darker (linear) to fake tree shade,
  and trees now cast real shadows there. **`tarmac_worn`**: one roughness map serves all seven, so only darker.
- **`tarmac_highgrip`** (seen: `road_events.csv:45, 47`, `pace_events.csv:24`): Westwood exit, Keppel Gate, Creg
  braking; confidence low, low, medium; the notes describe grip, not colour, and the film log has no buff
  stretch. Estimate: it draws correctly and looks wrong, most on the run to the Creg. Keep the grip; make it grey.
- **Would anything crash or fall back?** Nothing is missing on paper. Not knowable from files: whether the game
  accepts the override at all, and how it reads a BC3 sRGB albedo. Both were open in review-v16a and still are.

### 3.2 Macro textures at 2048

Seen: `materials.yaml:40`; `build_v16g.log:244` (280 files, 404.0 MiB; 423.6 MB on disk). Computed from the files.

| Group | Files | At 2048 | Lost by halving (rms, of 255) | Verdict |
| --- | --- | --- | --- | --- |
| Paint, pavement, bank, flat roofs (16 m tile, 0.8 cm a texel) | 10 | 53 MiB | 0.01 to 0.13 | **oversized**: 512 would do |
| `road_pitlane`, `road_side`, `carpark`, `lawn`, `sand` (32 m) | 5 | 27 MiB | 0.06 to 0.14 | **oversized** |
| Walls, roofs, building faces (32 m) | 17 | 91 MiB | 0.5 to 2.1 | no visible gain (estimate) |
| Ground at 256 m: verge, terrain, field, scrub, woodland, far town, hardstanding | 7 | 37 MiB | 0.9 to 2.4 | the group the change was for: gain within compression noise |
| Seven road albedos (new) | 7 | 37 MiB | 9.6 to 13.1: real grain | justified, but one grain seven times: 3.6 |

- **Load time (estimate).** Warm scene loads of 11 to 12 s were seen with 215 MB (v13 to v16a). 189 MiB more of
  ready-made DDS from the file cache: 1 to 2 s, so 12 to 14 s warm: pass. On the rigs (slower CPU, disks unknown)
  15 to 19 s: near the mark for no gain. **Fix:** `base_size: 1024` (512 for 16 m tiles); spend on the grains.

### 3.3 Pit lane

Computed from the `.aiw`, `track_gates.obj`, `centreline.csv`, `scenery_s01/s13/coll.obj`, `track_s01/s13.obj`.

| Check | v16g | Verdict |
| --- | --- | --- |
| Pit wall, drawn (`Walls_243`) and collision (`CollSolid_243`) | -175 to +45, 5.9 to 6.2 m from the centre, unbroken | **closed** at both ends |
| Gates | `xpitin` -171, `xpitout` +40, inner ends 6.35 m; wall face 6.2 m | 0.15 m slot: no way round either |
| Pit path | 45 waypoints, -176 to +45, 8.35 m out, 2 m each side | through both gates 2.0 m inside |
| Pit boxes; AUX spots | 11 boxes from -161 to +10, 17 m apart, 11.8 m out; AUX at +25 and +31, the last car ends 6.7 m before `xpitout` | all inside both gates |
| Garage spots | 33, in the box row, 5.5 m apart, 0.9 m nose to tail | **on the boxes**: 1.85 m overlap with a car at `PitPos` |
| Nearest solid to a spot's car | `Buildings_243` 2.0 m (was 0.03); `Walls_001` 1.1 m at +30 to +35 (was overlapping) | clear |
| Rejoin | lane open to the road from +45 to +85 (40 m); a banner with collision on the road edge from +85; pit surface ends at +89 | enough at 60 km/h (estimate) |

- **The overlap** (`aiw.py:359`): 17 m a team cannot hold a box and three 4.6 m cars in one row, and the 9 m
  strip (`course.yaml:194`) has no second row. Fix: strip about 12.5 m, garage spots in a row behind the boxes,
  scenery 1 m clear (review-v16f's fix, still right). Still there: a mapped sign in the pit entry at -207,
  10.4 to 10.8 m out (no collision); `auxspots=8` against two written; four equal `pathtime`s (1153.39 s).

### 3.4 Flag panels and corner boards

Seen: `dressing.yaml:94-130`; `dressing.py:527-555, 632-644`. Computed: `dressing_items.csv`, `junctions.csv`, OBJs.

- **Panels:** 41; none nearer than 5.0 m to a nominal mouth edge (Governor's Bridge is now at 59,828 L, before
  the A2 mouth). Whitegates, Churchtown and the Creg's left panel are gone; the film's 55,160 R stays; Mountain
  Box is the film's 46,170 L (low confidence). **New:** Bray Hill and Crosby found no spot (log line 3): first
  panel at 1,630, and a 2.4 km gap from Glen Vine to the Wagon and Horses. Largest gap still 3.1 km.

| Boards | Built (computed) | Verdict |
| --- | --- | --- |
| Quarterbridge, red, R | 1,929 to 1,965, 0.5 to 2.0 m off the edge | **closed** (was 10 m) |
| Braddan Bridge, blue, L | 2,607 to 2,643, 1.9 to 2.0 m off | unchanged: still 30 to 50 m early (review-v16f) |
| Ramsey Hairpin, red, R; Gooseneck, black low, R | 39,318 to 39,354 with a 14 m gap at a 5 m track mouth; 40,932 to 40,958 | as v16f |
| Creg-ny-Baa, black, R | 55,423 to 55,459, **0.3 to 0.5 m off the edge**, not up the bank | open |
| Signpost Corner, black low, R | 58,872 to 58,898, 0.5 to 0.7 m off, inside of the right-hander | **closed** (film: 58,860 to 58,920) |
| Governor's Bridge, blue, both | 59,835 to 59,871 each side; the left run crosses the 21 m A2 mouth | **closed** |

- **Does a board block a road the course uses?** No (computed): every board vertex is 0.34 m or more outside the
  nearest carriageway edge, measured against the whole lap, so also where the course doubles back at Governor's.
  The A2 link the left run crosses is the road the race leaves for the dip. **Looks wrong (estimate):** at
  Signpost and the Creg a car on the inside kerb passes through boards 0.3 to 0.7 m from the road.

### 3.5 Race start, timing and the AI file

- Computed: against the `.aiw` now in ModDev (v16f.1) the build's differs in 133 `wp_reverb` values and nothing
  else. `lap_length` 60,831.467, sectors 15,457.37 and 38,331.51, `xfinish` on waypoint 0: as review-v16f 2.2.
  `ai_line.csv`: 17,491, 20,306, 21,256, 36,467 at 213, 218, 201, 176 km/h (v16f: 235, 241, 224, 209); lap
  estimate 19:13.4; `.gdb` length 60.834 km. Both review-v16f items **closed**.
- **What could stop a race tonight (estimate):** nothing new. The standing risk: the moved line, its grid (pole
  10 m behind `xfinish`) and the pit gate have never been run. The 10 Dec stock-sized gates are in (seen).

### 3.6 `windows/ab_albedo.py`

- **Correct** (computed on the build's seven files): `plain` strips the 20-byte DX10 block and restores `DXT5`;
  `srgb` writes the block the build writes. Round trip byte-identical. **Safe:** touches only `smc_*_Albr.dds`
  in ModDev's MAPs, never the repo or the build; a second run is a no-op.
- **Caveats:** game closed. A mistyped mode changes nothing and does not say so. The write is in place: if
  interrupted, copy the file from `build/lap/textures`. A reinstall resets to `srgb`. Plan 6 would make it one file.

## 4. Review-v16f findings: closed, partly, open

| v16f finding | Status in v16g | Evidence |
| --- | --- | --- |
| Pit exit open for 50 m (2); `[AUX]` before `xpitin` | **closed on paper** | 3.3 |
| Garage spots off the strip, against collision (3) | **partly**: clear of scenery, now on the pit boxes | 3.3 |
| Crest cap without effect at four crests (5); `.gdb` length; Timekeepers' note | **closed** | 3.5; `landmarks.yaml:69` |
| Panels in road mouths, two at the Creg, Mountain Box side (7) | **closed**; Bray Hill and Crosby now without | 3.4 |
| Boards: Quarterbridge short, Governor's left short, Signpost none (7) | **closed** | 3.4 |
| Boards: Creg at the road edge, Braddan early; no collision (7) | open | 3.4 |
| One PBR tarmac beside old-shader ones; sRGB A/B (plan 6) | **partly**: carriageway done before the A/B; mouths and pit lane not | 3.1 |
| Handoff names the installed build | open: says v16f; `performance.md:28-29` keeps 1.7 times, 150 fps, "214 MB of 256" beside the new 160 | `handoff.md:5` |
| Nothing measured since v12; no timed sector; no `.rfcmp`; rig profile; `pathtime`s; widths, kinks, Real Road | **open, now seven unseen builds** | handoff |

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the course.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | Last measurement v12 with 9 AI (worst minute 159 fps; the mark is now 160). Worst view 1,070,433 triangles, 1,145 objects (55 spare; `build_v16g.log:107`); the rig's CPU is the limit; grid of 32 never measured; no `.rfcmp` load | review-v16f 2.5; 3.2 |
| 2 | **The road's look is a guess end to end** | PBR override, sRGB mark, probe at Bishopscourt, real tree shadows: none seen. Wear pattern off; shade counted twice; buff strips; mouths and pit lane on another shader; projector gamma unknown | 3.1 |
| 3 | **Start, timing, pits and AI unproven** | No sector or lap time on the moved line; no AI pit stop seen; garage spots on the pit boxes; whether the game follows the file's speeds is unknown | 3.3, 3.5 |
| 4 | **Road geometry confidence** | Widths by film majority; kinks moved without imagery; 23 measured widths; Mountain profile unchecked | review-v16e |
| 5 | **Texture budget spent without effect** | 164 MiB of macro maps with no detail in them; the grains that carry the detail are unchanged (most at 1024) | 3.2 |
| 6 | **Era dressing accuracy** | Creg boards at the kerb, Braddan early, boards without collision; panels by even spacing, none at Bray Hill or Crosby; Fan Park, "MD's", blue pad missing | 3.4 |
| 7 | **Placement between anchors, buildings, vegetation, bumps** | Unchanged from review-v16a ranks 8 to 10 | review-v16a |
| 8 | **File hygiene, packaging, docs** | Stale handoff and `performance.md` lines; `auxspots=8`; sign in the pit mouth; no `.rfcmp` | section 4 |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive v16g by the card in section 2; write down what is seen | `TestBed.exe`, `docs/windows-findings.md` | Race start and sector time; road look, then the A/B; second-load time; fps at 2 km, Glen Helen, Ramsey; one AI pit stop in a race | A table in the findings; `point=` lines in the results; load time printed | S | none |
| 2 | Decide the road shader from what item 1 shows | `materials.yaml:53-56` | If PBR is right: keep, set `albedo_srgb` by the A/B, then try `overlay` and `details` live in the Material Editor and copy what works. If wrong: back to `[road_asphalt]` or none | No step at tarmac joins; wear visible again; the findings say why | S | small |
| 3 | Garage spots off the pit boxes | `course.yaml:194` (`width_m` about 12.5), `aiw.py:359`, `scenery.py` | A row behind the boxes; scenery 1 m clear; `auxspots` to match; move the sign at -207 | No spot's car within 0.5 m of another spot or `PitPos`; practice with 31 AI leaves cleanly | S | none |
| 4 | Macro textures back to what they show | `materials.yaml:40` | `base_size: 1024`, 512 for 16 m tiles; put the saving into grains seen from the car (walls, verge, bank at 2048) | Textures about 240 MiB; stills 1 m from a wall and the verge | S | lowers |
| 5 | Mouths, pit lane, car parks on the road's shader; grey high-grip; shade once | `materials.yaml:132-139`, `textures.py:695`, `materials_json.py` | PBR for non-road UVs; `tarmac_highgrip` about 96, 97, 98; lift `tarmac_shaded`, `_bshade` toward the main colour once real shadows are seen | No step at a mouth in a still; the Creg approach grey | M | small |
| 6 | One albedo, seven tints | `materials_json.py:91`, `textures.py:726` | Shared `smc_tarmac_Albr`, colour in `AlbedoTint`; per-material roughness for `worn` | 32 MiB less; same stills | S | lowers |
| 7 | A rig profile for 0 to 5 km, measured | `track.yaml` (`performance`), `rf2_files.py` | The findings' cut order, one step at a time, to 160 fps at 2 km with 31 AI | fps table before and after | M | lowers |
| 8 | Boards and panels | `dressing.yaml:94-130`, `dressing.py:632` | Creg set back and up; Braddan `station_m`; collision for low blocks; a spot for Bray Hill and Crosby (longer `search_m`) | `dressing_items.csv`; log line 3 names no corner | S | none |
| 9 | Package and time it; widths, kinks, hygiene | MAS2, ModMgr; as review-v16e plan 7 to 9 | `.rfcmp` loaded outside ModDev; per-path `pathtime`; handoff and `performance.md` lines | Warm load under 20 s from the package | M | none |

**Order.** 1 tonight; 2 the same evening if time allows; 3 before any practice with AI; 4 and 6 in the next
build; 5 after 2. **Not next:** an eighth unseen build on a start, road and frame rate nobody has watched.
