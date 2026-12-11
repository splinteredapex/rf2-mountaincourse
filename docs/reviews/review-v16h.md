# Independent review of build v16h

Written 11 Dec 2026 by a review session (Fable 5.2; read-only, this file is its only output). Nothing was
built, run in the game or in Blender, committed or pushed. `reference-files/` was not opened. Follows
`review-v16g.md`.

**v16h has not been seen in the game, and neither has any build since v15.1 (10 Dec 21:35): eight unseen
builds.** Every in-game claim below is an **estimate**.

Read: `CLAUDE.md`; `build/lap` (`CHANGES.md`, `.aiw`, `.scn`, `.gdb`, `.wet`, gates, `dressing_items.csv`,
`draw_budget.csv`, start-area OBJs, all 280 DDS headers, the seven JSONs); `build_v16h.log`,
`build_mod_v16h.log`; the installed copy in ModDev; handoff, findings (11 Dec sections), `performance.md`;
`config/*.yaml`; `windows/layout_only.py`, `ab_albedo.py`; `pipeline/build_track.py`, `aiw.py`, `rf2_files.py`.
Words: **seen** = read in a file or log; **computed** = worked out here from the build's files (scripts not
kept); **estimate** = my judgement. Start-area stations are from station 0 (timing line at about -150), offsets
from the centre line, left positive; a car is 2.0 m wide and 4.6 m long. Sources: the repo's own files and film
logs; no web page.

## 1. Summary, most likely to cost the evening first

1. **The install is complete and is exactly the build** (computed). `.scn`, `.aiw`, `.gdb`, `.wet`, `.cam`
   identical by checksum; 12,263 GMTs, one for each `MeshFile` in the `.scn`, none missing or left over
   (2,678 MB); 280 DDS and seven JSONs byte for byte; no error, traceback or `BLEND NOT SET` line in the
   install log. No `.cbash` yet: the first load is the slow one.
2. **The wider pit strip never reached the mesh** (computed). `PitLane_*` still ends 9.0 m from the road edge
   (offset 13.25 m), while the `.aiw` was written for 11.5 m. So every pit box now hangs 0.8 m off the tarmac
   (v16g: wholly on it) and all 33 garage spots stand on the verge, on `woodland` or `lawn` (rough grass in
   the `.tdf`). Two garage spots of the last team are inside a stone wall and its collision. Cause and fix:
   section 4.1. A race is not affected (cars start on the grid); any session that starts in the pits is.
3. **Three of the four frame-rate steps change nothing at the settings the test uses** (seen, from the
   shadow-group and detail values). At shadows Max and track detail Full only step 2 (trees to 1,500 m)
   alters the `.scn` in effect; at shadows Medium, steps 1 and 2. Section 4.2 has the table. If 2 km is
   short of 160 fps, `--step 4` may read as "the cuts do not help" when they were never applied.
4. **The whole road still rests on a shader nobody has seen working here** (seen: unchanged since v16g). The
   way back is now one command (`ab_albedo.py oldshader`), and the old-shader maps for all seven tarmacs are
   installed (seen: seven `b_` files in ModDev's MAPs).
5. **Review-v16g's colour and texture fixes are in as described** (computed): high-grip 98, 97, 98; shaded
   82, 85, 90 against the main road's 90, 93, 98; 77 macro maps at 1024; 248.0 MB. The garage spots no longer
   overlap the pit boxes or each other (smallest gap 0.32 m).
6. **Flag panels 41 of 41, first at 1,002 m (Bray Hill); Creg boards 3.0 m back; Braddan 40 m later** (computed).
   Braddan's run is now 20 m long (was 36).
7. **Worst view and budgets as v16g** (seen): 1,070,371 triangles, 1,143 objects at 2.0 km (57 spare of 1,200).
   Nothing about frame rate or load time has been measured since v12.

## 2. Tonight: blockers and risks

No blocker found on paper for a race start, the road look or the fps run. Risks, in the order they would bite:

| If | Then | Cost |
| --- | --- | --- |
| First load is slow | Expected: the collision cache is built (52 to 112 s seen before). Judge the **second** load: pass is under 20 s | none |
| Road black, pink or chalky | Quit; `python windows/ab_albedo.py oldshader`; reload. `pbr` puts it back | 1 min |
| Road sane but too dark or pale | Quit; `python windows/ab_albedo.py plain`; reload; compare; `srgb` puts it back | 1 min |
| A session starts in the garage (practice or qualifying) | The car sits on grass behind the pit tarmac, 0.25 to 0.3 m above it, and drops. Known, section 4.1: do not judge the pits by it. Use a **race** session | none |
| Practice or qualifying with a full grid of 32 | Cars 31 and 32 spawn in a wall (team 10, garage spots 0 and 1). Run 30 AI or fewer, or a race | none |
| 2 km under about 160 fps | Set shadows **Medium** first, then `layout_only.py --step 1`, `--step 2`. At Max, go straight to `--step 2`. Steps 3 and 4 only act at track detail Medium and shadows Low (4.2) | 1 min each |
| After a `layout_only.py` step the load is slow again | Possible (estimate): a changed `.scn` may make the game rebuild the collision cache. Time the load after it, not that one | 1 to 2 min |
| Time for one look only | Race with AI: the grid leaves, a sector 1 time near Glen Helen (15.5 km). Then fps at 2 km | 10 min |

Also: `layout_only.py` rewrites `build/lap`'s `.scn`, `objects.csv` and `draw_budget.csv`; run `--step 0` at the
end so the repo's build matches what is recorded. The trace is only written on a clean exit.

## 3. What v16h fixed from review-v16g

| v16g finding | Status in v16h | Evidence |
| --- | --- | --- |
| 1. Whole road on an unseen shader | **open** (cannot be closed without a drive); fallback now a command | `ab_albedo.py` `oldshader` / `pbr`; 7 JSONs, shader `L2IBLROAD`, as v16g |
| 2. Garage spots on the pit boxes | **closed as asked, new fault**: no spot overlaps another (pit box to garage 0.40 m side to side; garage to garage 0.32 m nose to tail); but the row is off the tarmac | computed, 4.1 |
| 3. Mouths, pit lane, car parks, pavement on the old shader | open | no JSON for `road_pitlane`, `road_side`, `carpark`, `pavement` |
| 4. Macro maps 2048 without gain | **closed**: 248.0 MB (404 in v16g); 77 files at 1024; the 15 at 2048 are the seven road albedos, grains, normals and atlases. 16 m tiles to 512: not done (one `base_size`), about 10 MB | DDS headers; `build_v16h.log` |
| 5. High-grip strip sand-coloured | **closed**: 98, 97, 98 (smallest mip); config 96, 97, 98 | `materials.yaml` |
| 5. Shade counted twice | **closed on paper**: shaded and bshade 82, 85, 90 (8 % under the main road; was 17 %) | smallest mips |
| 5. Wear pattern off (`overlay`); one roughness for all seven | open: `maps: [albedo, normal, aospec]`; roughness alpha 0.85 in every albedo | `materials.yaml`, DDS |
| 6. Pit lane closed at both ends | unchanged on paper (wall face at 6.25 m by the AUX spots: computed; the rest not rechecked) | `CollSolid_243` |
| 7. No panel at Bray Hill or Crosby | **closed**: 41 of 41, "corners with no spot: none"; first panel 1,002 m. 39 estimated, 2 seen in film. Largest gap still 3.1 km (43,055 to 46,170) | log line 3; `dressing_items.csv` |
| 7. Creg boards at the kerb | **closed as a set-back**: 2.9 to 3.1 m off the edge, 55,423 to 55,460. Their base is at road level (-0.08 m): our ground has no bank there, so "up the bank" is "back from the kerb" | `RaceDay_222_board_black` |
| 7. Braddan boards 30 to 50 m early | **closed**: 2,663 to 2,683, 0.6 to 0.7 m off the edge; run 20 m (was 36; the log says 23) | `RaceDay_011_board_blue` |
| Boards without collision; sign in the pit entry at -207 | not rechecked | |
| Handoff names the installed build | **closed** | `handoff.md:5` |
| `performance.md` stale lines | partly: line 28 still gives v16g's 404 MB | `performance.md:28` |
| `auxspots=8` against two written; four equal `pathtime`s (1153.39 s) | open | `.aiw` header |
| Nothing measured since v12; no timed sector; no `.rfcmp` | **open, now eight unseen builds** | handoff |

## 4. New issues

### 4.1 Pit strip: the `.aiw` and the mesh disagree (computed)

| | `.aiw` (written for 11.5 m) | Mesh in `track_s13.obj`, `track_s01.obj` |
| --- | --- | --- |
| Pit tarmac (`PitLane_243`, `_244`, `_001`, `road_pitlane`) | expects 4.25 to 15.75 m | **4.25 to 13.25 m**, every 20 m from -220 to +80 |
| Pit boxes, 11, from -160 to +11 | centre 13.05 m: car 12.05 to 14.05 | 5.5 of each car's 9.2 m2 on tarmac; the outer 0.8 m on verge |
| Garage spots, 33, from -165 to +16 | centre 15.45 m: car 14.45 to 16.45 | **none on tarmac**: `VergeL_*_woodland`, and `_lawn` under the first two at the entry end |
| Team 10, garage spots 0 and 1 (+5, +10) | | overlap `Walls_001_stone_wall` and `CollSolid_001` by 0.1 and 0.3 m2 (wall face at 16.2 m) |
| Spot heights | 0.22 m (boxes) to 0.25 to 0.32 m (garages) above the surface under them | cars drop on spawn (harmless as a rule; not seen here) |

- **Cause (seen):** `build_track.py:872` counts the verge columns the strip covers,
  `searchsorted(offsets_m, width_m)`, and `course.yaml:98` has columns at `[0.05, 0.5, 2, 5, 9, 14, 22, 32]`.
  Any `width_m` from 9 to under 14 gives the same 9 m of tarmac. `build_info.yaml` reports 11.5 because it echoes
  the config. The ground is flattened for 11.5 m (`pit_shift`), so the spots are on level grass, not a slope (computed: within 3 cm of the pit tarmac's height).
- **Also:** the `.aiw`'s own layout needs more than 11.5 m. Wall gap 2.1, lane 4.0, box row centred 8.8 m from
  the road edge, garage row 11.2 m: the garage cars reach 12.2 m. Review-v16g's "about 12.5" was the least.
- **Fix:** `width_m: 14.0` (`course.yaml:194`): an existing column, so no new verge column round the lap, and
  the garage cars are 1.8 m inside the edge. Move the stone wall at -6 to +9 (16.2 to 17.4 m out) beyond
  19 m. Make `build_track.py` fail when the pit width is not a column, and `aiw.py` fail when a spot's car is
  not wholly inside the strip and 0.5 m clear of collision. Verify: every spot's footprint inside `PitLane_*`.
- **Effect tonight (estimate):** none in a race. In practice the player and AI leave their garages over
  2 to 3 m of rough grass; it will look wrong and may dirty the tyres. Review-v16g asked for "No spot's car
  within 0.5 m of another spot": met for spots, not for scenery.

### 4.2 Frame-rate steps: what each one does at each setting (seen)

Shadow groups add up 1 Low, 2 Medium, 4 High, 8 Max (`track.yaml:168-170`; unconfirmed in the game).

| Step | Change | Acts when the player's setting is |
| --- | --- | --- |
| 1 | Roofs, BldBack shadows 14 to 12 | shadows **Medium only** |
| 2 | Trees 2,200 to 1,500 m | always |
| 3 | FarBuildings from `medium` to `high` detail | track detail **Medium only** |
| 4 | Walls shadows 15 to 14 | shadows **Low only** |

- The handoff measures at shadows Medium and Max. At Max, three of four steps are no-ops; the names in
  `perf_profiles.yaml` are right, but the handoff's "they add up" suggests four real cuts.
- The rig's limit is the CPU (`performance.md`), so the cuts that count are objects and shadow casters at the
  setting the rigs will run. Wanted: steps that act at every setting, in the findings' order by size at 2 km
  (v16e figures: Trees 99 objects, Roofs 72, BldBack 62, Buildings 60, FarBuildings 36, Mist 21): for example Roofs and
  BldBack `groups: 8` then no shadow; FarBuildings and TreesFar to `full`; Wires and Mist off in town.
- `layout_only.py` itself reads correctly: it refuses while the game runs, applies steps cumulatively, copies
  only `.scn`, `.gdb`, `.wet`. Not run here.

### 4.3 Smaller

- **GMT folder 2,678 MB** (seen). Warm loads of 11 to 12 s were seen on v13 to v16a (their folder sizes were not
  recorded); the cold load reads all of it. Packed quads (next build, about 618 MB less, computed in the findings) is unseen and
  changes every non-collision mesh: build it only after tonight's result, and keep v16h as the fallback.
- **Braddan boards are 20 m**, short against the other runs (25 to 38 m). Check against the 2025 film.
- **Export took about 42 minutes** (seen: GMT times 11:38 to 12:13); any mesh fix costs that again.

## 5. Review-v14's 16-item plan: where each stands

| # | Item | Status |
| --- | --- | --- |
| 1 to 4 | Lap-distance instruments, bisect tool, gate responses, `.aiw` as stock | **closed** (race start fixed 10 Dec, seen with Chris; item 2 overtaken) |
| 5 | Green road: find the cause | **open**: material colours corrected from the films; no true-colour reading in the game since |
| 6 | PBR materials | **partly**: seven tarmacs, unseen; mouths, pit lane, terrain, walls, leaves not |
| 7 | Shadows | **done in the files, unseen** |
| 8 | Measure load time and frame rate | **open**: tools exist (`load_time.py`, test bed); nothing measured since v12 |
| 9 | Fewer, smaller files | **partly**: chunk merge (v16b); welding tested, saves nothing; packed quads next |
| 10 | Terrain levels | **partly**: 22,396 of 25,396 cells beyond 60 m coarse; no second level with `LODIn` |
| 11 | Reference year | **closed** (Chris: the modern look the films agree on) |
| 12 | Road width | **partly**: film majority, 23 measured widths; no tape measurement |
| 13 | Height checks | **closed** (ICESat-2, no correction); Hailwood's Height and Glen Tramman shapes still open |
| 14 | Road cross-section, more columns | **open**: `lateral_quads: 4`; waits on Real Road |
| 15 | Trees: translucent leaves, third level | **open** (shadow hulls done) |
| 16 | Docs corrections | **closed** |

Open: 5, 8, 14, 15. Partly: 6, 9, 10, 12. Unseen: 7.

## Delta to the north star

Ranked by how far each holds the course back from the most realistic rFactor 2 model of the course.

| Rank | Area | Missing or wrong | Evidence |
| --- | --- | --- | --- |
| 1 | **Frame rate and load time unproven** | Last measurement v12 with 9 AI. Worst view 1.07 M triangles, 1,143 objects; the rig's CPU is the limit; a grid of 32 never measured; the cut steps mostly act at settings not tested; 2.68 GB of meshes; no `.rfcmp` load | 4.2, 4.3; review-v16g |
| 2 | **The road's look is a guess end to end** | PBR override, sRGB mark, probe, tree shadows: none seen. Wear pattern off; one roughness; mouths and pit lane on another shader; projector gamma unknown | section 3 |
| 3 | **Start, timing, pits and AI unproven** | No sector or lap time on the moved line; no AI pit stop seen; garage row on grass, two spots in a wall; `auxspots`, `pathtime`s | 4.1 |
| 4 | **Road geometry confidence** | Widths by film majority; kinks moved without imagery; 23 measured widths; Mountain shapes; AI 16 to 57 mph slower than the 2016 film at six places, for line radius | findings 11 Dec |
| 5 | **Era dressing accuracy** | 39 of 41 panels by rule; boards without collision; Creg bank missing from the ground; Fan Park, blue pad | section 3 |
| 6 | **Placement between anchors, buildings, vegetation, bumps** | Unchanged from review-v16a ranks 8 to 10; trees item 15 | review-v16a |
| 7 | **Real Road and wet** | `RealRoad="natural"`, no `.rrbin`; groove and wet masks off; 4 road columns | `.wet`; v14 item 14 |
| 8 | **Packaging, docs** | No `.rfcmp`; `performance.md:28` | section 3 |

### Plan

Effort: S under half a day, M one to two days. Risk = to frame rate or load time.

| # | Item | Files | What to do | How to verify | Effort | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive v16h by the card in section 2; write down what is seen | `TestBed.exe`, `docs/windows-findings.md` | Race start and sector time; road look and the A/B; second-load time; fps at 2 km, Glen Helen, Ramsey at shadows Medium and Max, with the shadow and detail setting noted beside each figure | A table in the findings; load time printed | S | none |
| 2 | Frame-rate steps that act at every setting | `config/perf_profiles.yaml`, `handoff.md` test item 3 | Steps as 4.2; each named with the setting it needs; a step for the object count (Wires, Mist, TreesFar, FarBuildings) | `--step N` changes the 2 km object or caster count in `draw_budget.csv`; fps table per step | S | lowers |
| 3 | Pit strip the `.aiw` fits | `course.yaml:194` (`width_m: 14.0`), `build_track.py:872` (fail if not a column), `aiw.py:359` (fail if a spot leaves the strip), `scenery.py` (wall at -6 to +9) | As 4.1; `auxspots` to match; per-path `pathtime` | Every spot inside `PitLane_*`, 0.5 m from collision; practice with 31 AI leaves cleanly; one AI stop in a race | S | none |
| 4 | Decide the road shader from item 1 | `materials.yaml:53-56` | If PBR is right: set `albedo_srgb` by the A/B, try `overlay` and `details` live in the Material Editor, copy what works; then PBR for `road_pitlane`, `road_side`, `carpark`, `pavement`. If wrong: back to none | No step at tarmac joins or mouths in stills; wear visible; the findings say why | S to M | small |
| 5 | Packed quads, after item 1 passes | `track.yaml:163` | One build with `packed_quads: true`; v16h kept as backup | Nothing missing or folded (trees, walls, verges); folder about 2.1 GB; cold and warm load | S (plus 42 min export) | lowers load |
| 6 | One albedo, seven tints; roughness per tarmac | `materials_json.py`, `textures.py` | Shared `smc_tarmac_Albr`, colour in `AlbedoTint`; `worn` shinier | 32 MB less; same stills | S | lowers |
| 7 | A rig profile, measured | `track.yaml` `performance` | The first passing step of item 2 written in for good; then confirm on a rig (projector gamma, 3080 memory) | 120 fps on the rig at 2 km with 31 AI | M | lowers |
| 8 | Boards, panels, Creg bank | `dressing.yaml:94-130`, `dressing.py` | Collision for low blocks; Braddan run length; panels from the films where seen | `dressing_items.csv`; stills against the 2025 film | S | none |
| 9 | Package and time it; widths, kinks, Real Road preset | MAS2, ModMgr; `.wet`; as review-v16e plan 7 to 9 | `.rfcmp` loaded outside ModDev; an `.rrbin` saved from a session | Warm load under 20 s from the package | M | none |

**Order.** 1 tonight; 2 before or during it if there is time (config only); 3 with the next mesh build, together
with 5; 4 after 1. **Not next:** a ninth unseen build. The pit fault in 4.1 was made by fixing an unseen build
on paper, and only a drive would have shown it.
