# Review of full-lap 0.25.0 (14 Dec 2026)

Written 14 Dec 2026 by a review session (Opus; read-only; this file is its only repo output). Nothing was built,
exported or installed, and ModDev, rFactor 2 and Steam were not opened. It follows `review-v0.24.0.md` and
`landmarks-top20.md`. **0.25.0 has not been driven.** It is installed in ModDev. 0.26.0 is building in `build/lap`
(`out/logs/CHANGES_v0.26.0.md`), so nothing 0.26.0 already does is planned again here.

**Read:**
- `CLAUDE.md`, `docs/handoff.md` (top), `out/logs/CHANGES_v0.25.0.md`, `out/logs/CHANGES_v0.26.0.md`;
- the 0.25.0 commits (`145d0f2` Governor's island and Nook, `ac79607` Governor's marshals and closure, `4363e05` dip
  entry, `22245fd` Windy and marquees, `b1ba896` Kate's, pubs, Ballaugh villa, Ginger Hall, `513b0f9` far woodland,
  `858e7ae` review-v0.23.0 fixes);
- logs: `out/logs/build_v0.25.0.log`, `out/logs/export_v0.25.0.log` (741 k lines), `out/logs/film_check_v0.25.0.log`;
- the film check `out/film_check/v0.25.0/` (accuracy, regressions) and `out/film_check/history.csv`;
- the backup `out/backup/build_lap_v0.25.0`: `buildings.csv`, `landmarks.csv`, `dressing_items.csv`, `signs.csv`,
  `crowd_film_cap.csv`, `objects.csv`, `draw_budget.csv`, `centreline.csv`; the same files in the 0.24.0 backup to
  compare;
- `config/landmarks.yaml` (footbridges), `config/materials.yaml` (hedge), `data/raceday_survey.csv` (the Nook),
  `data/road_paint_survey.csv` (Kate's), `data/sign_audit.csv` (0.26.0).

**Words:**
- **SEEN**: read in a file, log, mesh, render or film frame.
- **COMPUTED**: worked out here with throw-away scripts in the session scratchpad, not in the repo.
- **ESTIMATED**: my judgement.

Stations are metres along the lap.

**Renders:**
- New ones, of the backup, one at a time with `tools/render_offline.py out/backup/build_lap_v0.25.0 <station>`:
  32,480; 54,560; 59,100; 59,470; 59,500; 59,790; 59,830; 59,870; 60,520. They are in
  `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/r25/`. A tenth, 59,850, failed: the disk was full
  (section 3).
- The main session's 20 corner renders `out/renders_0.25.0_corners/` (03, 06, 16, 17 and 20 looked at).

None of these are for committing: several show partner boards.

**Sources credited:**
- **The 2023 onboard lap** (`work/video_2023/tt2023_raw.mp4`). Frames were cut with `tools/film_survey.py frame
  video_2023 <station> --grab` and with ffmpeg at given times, into the scratchpad only, and never copied:
  - 657.2 s (Ginger Hall);
  - 1078.5 s (Windy);
  - 1126.4 and 1127.1 s (Kate's);
  - 1218.26 s (Bedstead);
  - 1228.6, 1229.0 and 1229.2 s (the Nook);
  - 59,650 (1233.2 s), 59,750 (1236.0 s), 59,820 (1238.6 s), 59,870 (1243.2 s), 59,920 (1247.3 s), 60,010 (1252.7 s)
    (Governor's);
  - 1264.5 s (the Grandstand run-in).
- **OpenStreetMap** (ODbL) through `buildings.csv`, `landmarks.csv` and `signs.csv`.

**Caveat:** a render at a station shows a place about 40-50 m further on than the film frame at the same station. For
example, render 59,790 matches frame 59,750, and render 59,870 matches frame 59,920. I compared like with like by eye.
This is the same offset that landmarks-top20 item 16(a) asks the film check to correct.

## 1. Summary, most important first

1. **The C: drive is full, with the 0.26.0 lap build running** (SEEN; operational, not the build).
   - `df` showed 2.0-3.6 GB free of 931 GB while this review ran, and my tenth render failed with
     `OSError: [Errno 28] No space left on device`.
   - The cause is `tools/render_offline.py`. It makes `%TEMP%\render_offline_<build>_<station>_<name>` (about 260 MB
     each) and never deletes it. There are **2,604 of these folders, 167 GB in total** (COMPUTED with `du`).
   - I deleted only the folders my own renders made. A lap build writes several GB of OBJ and 1.7 GB of DDS, so 0.26.0
     may fail to write.
   - **Fix:** empty `%TEMP%\render_offline_*` now, and make the tool delete its folder after Blender exits (a
     `--keep-tmp` flag for debugging).
2. **Governor's Bridge is no longer "the edge of the earth", but the outside still reads synthetic** (SEEN: renders
   59,790, 59,830 and 59,870 against frames 59,750, 59,820, 59,870 and 59,920).
   - **Right:**
     - the raised roundabout ringed with black bales beyond the hairpin;
     - five orange marshals in front of the far blue boards;
     - the far wall closes the view.

     Against the film (1238.6-1243.2 s) the composition is now right. ESTIMATED grade 1.5 → 2.5.
   - **Wrong, ranked:**
     - **(a) The hedge masses read as mossy boulders.** A big faceted dome stands over the right-hand boards (render
       59,830, corner render 20). The approach's right side (render 59,790) is a row of the same domes. The film (frame
       59,750) shows an ivy-covered wall under tall trees, and (frame 59,820) trees in leaf over the boards.
       - These are the opaque `hedge` (`hedge_mass`) solids (SEEN `config/materials.yaml`). They also dominate the Nook
         (render 59,470) and Bedstead's left bank (render 59,100). They are the worst immersion breaker in the last
         kilometre.
     - **(b) A new film-check regression at 59,890 R.** The film says "dry-stone wall behind grass verge, blue barrier
       at top of wall". 0.24.0 had `wall@4.0, bank@4.0`; 0.25.0 has `bank@0.2` only (SEEN `regressions.csv`).
       - The dip-entry swap (`4363e05`) removed the rubble wall that frame 59,870 (1243.2 s) shows plainly on the right,
         with blue barriers along its top.
       - landmarks-top20 item 11 asked for "grass bank **and** dry-stone wall right at 59,840-59,900".
     - **(c) The far boards are white partner boards ("pe"), not the film's blue Arai run.** This is the open brands
       card (landmarks-top20 item 4), not a fault of this build.
     - **(d) The Governor's crowd is thin.** `crowd_film_cap.csv` 59,820-59,869 L has 10.3 heads in the film ("about 7
       sitting on grass slope") against 3 placed. 0.26.0's busy stretches do not include it.
     - **(e) Sea past the far wall.** A cyan strip of sea shows in renders 59,790 and 59,830. Frame 59,820 has only a
       pale horizon there. ESTIMATED: Douglas Bay may just show, but the offline grade overstates it. Check in the
       game.
3. **The Nook blocks are in the right place, but they look like a white stone wall** (SEEN: render 59,500 against
   frames 1228.6 and 1229.0 s, and `dressing_items.csv`).
   - **What the film shows:**
     - one white-wrapped block with grey diagonal wrap, then black-wrapped bales;
     - a black chevron board pointing right;
     - yellow barriers with spectators, marshals and a blue box behind.
   - **What the build has:** one `race_barrier_bales` row at 59,511 L in `bale_white`. The render shows a low wall
     with a white rubble grain, with no chevrons, no black bales and no chevron board.
   - **Also in the film:** a black-and-white painted kerb on the left at 1228.6 s (the painted-kerbs item,
     landmarks-top20 item 12).
4. **The landmark fixes worked** (SEEN).
   - **Kate's Cottage** (render 54,560 against 1126.4 and 1127.1 s): one white cottage, no phantom pub, and no grey
     slab. `buildings.csv` has no `pub` near 54.5 km. The cottage stands at the road edge (54,614 R, `edge_m` 0.0).
     ESTIMATED grade 1.5 → 3.0.
     - **Still missing: the blue "turn right / One way" sign** on a yellow backing board, on the left opposite the
       cottage (SEEN 1127.1 s). `signs.csv` has only a rule bend sign and a mile board there, and 0.26.0's
       `data/sign_audit.csv` has no row for it.
     - **A new film-check regression at 54,680 R:** a hedge stands where the film says "grass falling away to
       fields".
     - The cottage reads taller and boxier than the film's long, low house (ESTIMATED).
   - **One pub per footprint:** the film-typed pubs went from 8 to 4 (SEEN, 0.24.0 against 0.25.0 `buildings.csv`).
     - 4,071 L, 10,446 L, 37,638 R and 54,561 R are now houses or cottages.
     - The build log lists 20 film pub rows at named pubs, which now type nothing.
     - Left as pubs: the named Halfway House, Hawthorn and Glen Helen Hotel, and the `poi=bar` at 38,111 L.
   - **Ginger Hall** (render 32,480 against 657.2 s): white, black bands, arched windows under black hoods, the canted
     corner and the name lettering, standing clear of trees. ESTIMATED 2.5 → 3.5.
     - The film's frontage is **Carole Nash blue boards with 40+ people on the terrace behind**, and a black-and-white
       kerb.
     - The build has a brown low fence, one person and a blue box (`crowd_film_cap` 32,490-32,519 R: 44.4 heads, 10
       placed). 0.26.0's busy stretches do not include Ginger Hall.
   - **The Bedstead footbridge** (render 59,100 against 1218.26 s) now spans the road where the film passes under it:
     green lattice, trestles and ramps. Right.
5. **The far woodland cards replace the slabs and read as woodland** (SEEN: corner renders 03 Braddan and 06 Glen
   Helen).
   - No slab edges remain.
   - At Glen Helen, the hillside on the right shows some flat card faces edge-on, as a sliced look (ESTIMATED: visible
     only at this angle).
   - **Cost** (COMPUTED from `draw_budget.csv` against 0.24.0, per 5 km):
     - +7.7 k triangles at the worst view (km 0-5);
     - +11.9 k at km 60-60.8 (Governor's, with the island);
     - −7.4 k at km 50-55 (Windy walls to fences).
6. **Windy Corner: the sea now shows. The moor is still the biggest look gap on the lap** (SEEN: corner render 17
   against 1078.5 s).
   - The dark band is gone, and a sliver of sea shows on the left horizon, as in the film.
   - **The moor** is still tan-orange with dark shrub dots. The film is olive-green grass.
   - **The left side:**
     - the render has post-and-wire fences near the road on the left;
     - the frame shows open grass, white-red and black-white marker posts, and no near fence on the left;
     - its only nearby fence is the right one, about 20 m out.

     ESTIMATED: the near-left fence is a survey edge, not one of the two redrawn walls, which stand 30-60 m out.
   - The marker posts are 0.26.0's.
7. **The Grandstand run-in is only half right** (SEEN: render 60,520 against 1264.5 s; `buildings.csv`).
   - **Right:** the two paddock buildings at 60,557 and 60,586 L are now white with metal roofs. The tall stone wall
     look is gone.
   - **Wrong:**
     - They read as one long, low white shed. The film shows a row of peaked white marquees.
     - **On the right, a 1,107 m² blank white two-storey box** (60,553 R, `detached`, `render_white`, source
       `film:video_2023`, 22 m from the edge) has no windows. The film shows a dark-blue and white house with windows
       behind hedges and trees.
8. **The review-v0.23.0 fixes hold** (SEEN: corner render 16, `regressions.csv`, the build log).
   - Guthrie's has no air fence over the white wall.
   - The film check measures the coped walls: wall:note within 88.7 %, all heights within 94.5 % (0.24.0: 94.2 %).
   - The Rhencullen and Glen Vine pole lines were not re-checked here (ESTIMATED as done, from the commit).
   - The **Kirk Michael stone house is still not built** (`building_fronts: no room to add 23902-23918 R`, log line 16).
     0.26.0 fixes it.
9. **Performance is well inside budget, and still unmeasured in the game** (SEEN logs).
   - **Worst view, Full:** 1,246,283 triangles and 880 objects (0.24.0: 1,238,563 and 878), 83 % and 73 % of budget.
   - **Other detail levels:** Low 1.01 M, Medium 1.11 M, High 1.19 M.
   - **Textures:** 1,688.5 MB in 519 DDS (+2.7 MB).
   - **Lap:** 15.24 M triangles (−50 k), 14,511 meshes.
   - **Collision:** 1.33 M triangles.
   - Frame rate has not been measured since v12. Tonight's TestBed drive is still the deciding test.
10. **Reliability of the build itself is good** (SEEN).
    - **Build:** `git_dirty false` at `d71f7c7`.
    - **Export:** 14,537 meshes, 194 materials, 122 animated stages all given their frame count, exit 0. No error or
      traceback lines, only the three known stock-token notes.
    - **Film check:** edges 96.8 %, buildings 92.1 % (flat since 0.18.0), runs of 30 m or more: 20, 0 unclassified.
      Six "left agree" rows:
      - 59,890 R and 54,680 R are real (items 2 and 4);
      - 59,420-59,450 R were built the same as before (`hedge@1.7`). ESTIMATED: they changed verdict because the
        coped-wall measure changed, not the build.

## 2. The 0.25.0 focus list against the films

| Item | Verdict | Evidence |
| --- | --- | --- |
| Governor's roundabout, bales, far wall, boards | **Right** composition; far boards are partner white, not Arai blue (brands card) | render 59,830 against 1238.6 s |
| Governor's marshals, chairs, barriers, closure | **Right** for marshals; the Bemahague cones and red board were not in my frames (unverified); the grass-slope crowd is thin (3 of about 10) | render 59,830; 1243.2 s; `crowd_film_cap` |
| Governor's dip sides | **Half right**: left boards against foliage; **right wall lost** (59,890 R regression); hedge masses read as boulders | 1.2; frame 59,870 |
| The Nook white blocks | **Placed** (59,497-59,513 L, across the mouth); **look wrong**: white rubble grain, no black chevrons, no black bales, no chevron board | 1.3; 1229.0 s |
| Bedstead footbridge | **Right** (station, form, colour) | render 59,100 against 1218.26 s |
| Far woodland cards | **Right**; some card faces edge-on at Glen Helen; +2-12 k triangles per stretch | corner renders 03, 06; `draw_budget.csv` |
| Kate's moved, one-pub rule | **Right**; Kate's one-way sign missing; 54,680 R hedge regression | 1.4 |
| Ballaugh villa, pub colours | Not re-rendered here (ESTIMATED done, from `b1ba896`) | — |
| Ginger Hall clear zone and character | **Right** for the building; frontage boards and crowd missing | render 32,480 against 657.2 s |
| Windy walls drawn as fences | **Right** (sea shows); a near-left fence the film does not show; moor colour unchanged | corner render 17 against 1078.5 s |
| Grandstand paddock marquees | **Half right**: white, but one long shed, not peaked marquees; a blank white box at 60,553 R | render 60,520 against 1264.5 s |
| review-v0.23.0 fixes | **Right** (Guthrie's, coped-wall check); Kirk Michael still in 0.26.0 | 1.8 |

## 3. Reliability

- **Build and export:** clean (1.10). The survey alignment's worst km median is 72 m (km 49), 0 failed. Ballaugh is
  still at −2.72 g at 111 km/h (27,497).
- **Disk** (1.1): 167 GB of render temp folders; the drive is at 100 %. This is the first reliability risk to the
  next build, ahead of anything in the pipeline.
- **Tooling gaps:**
  1. `render_offline.py` leaves its temp folder (1.1).
  2. Hand rows that fail only print (Kirk Michael; 0.26.0 makes it fail the build).
  3. The film check cannot see look errors such as the Nook's wall-like blocks or the hedge boulders. Only a render
     pair shows them, and the pair is about 40 m out of step (caveat above; landmarks-top20 item 16(a)).

## 4. Performance (COMPUTED from the backup; the game unmeasured)

| Measure | 0.24.0 | 0.25.0 | Budget |
| --- | --- | --- | --- |
| Worst view, Full (2,000 m) | 1,238,563 tris / 878 objects | 1,246,283 / 880 | 1.5 M / 1,200 |
| Worst view, Low / Medium / High | 1.01 M / 1.12 M / 1.18 M | 1.01 M / 1.11 M / 1.19 M | — |
| Governor's stretch (60-60.8 km) | 875,829 | 887,733 | 1.5 M |
| Lap meshes / triangles | 14,493 / 15.29 M | 14,511 / 15.24 M | — |
| Textures | 1,686 MB, 519 DDS | 1,688.5 MB, 519 DDS | 3 GB per view |
| Collision | 1.33 M tris | 1.33 M tris | — |

**fps risk** is unchanged in kind (ESTIMATED), ranked:
1. alpha overdraw from the moor cards and tufts, hedge clumps and crown cards (the far woodland adds crown cards at
   three wooded corners);
2. crowd cards;
3. dapple casters (off at Low).

## Delta to the north star

The north star is the most realistic rFactor 2 model of the TT Mountain Course possible, at a consistent 60+ fps on the
Sim Centre's RTX 3080 rigs. Ranked by how far each holds the course back. The last column says what 0.26.0 (building
now) does about it, so the plan below does not repeat it.

| Rank | Area | Missing or wrong | Evidence | 0.26.0 |
| --- | --- | --- | --- | --- |
| 1 | **Frame rate unproven** | No fps since v12; 15.2 M lap tris, 1.7 GB, alpha moor, hedges, crowns | 1.9 | no (tonight's drive) |
| 2 | **The Mountain's look** | Moor tan, not olive-green; dark shrub dots; synthetic gorse at the Gooseneck | 1.6; review-v0.24.0 | marker posts to Keppel Gate; wall band measured |
| 3 | **Hedge and wooded-edge form** | Opaque `hedge_mass` domes read as mossy boulders at Governor's, the Nook and Bedstead; edge-on crown cards; bare trunks | 1.2, 1.3, 1.5 | no |
| 4 | **Shader state** | Scenery IBL off since 0.19.2; whites lean on the emissive fill | review-v0.23.0 | no |
| 5 | **Crowds where the films have them** | Ginger Hall (44 heads vs 10), Governor's slope, Kirk Michael scaffold (24,220 L, 0), Hillberry, Union Mills; Braddan white chairs 2,790-2,849 L if not covered | `crowd_film_cap.csv` | line of sight; Braddan churchyard, Sulby, Parliament Square, Grandstand, Glencrutchery |
| 6 | **Iconic landmarks** | Brands at the hotspots (Arai at Governor's, Carole Nash at Ginger Hall); Nook block look; Grandstand marquees and the 60,553 R box; Bray Hill houses; painted kerbs; Braddan railings; Parliament Square | 1.2-1.7; landmarks-top20 | Kirk Michael split |
| 7 | **Data regressions** | 59,890 R wall lost; 54,680 R hedge where open | 1.2, 1.4 | no |
| 8 | **Real signs** | Kate's one-way sign; 11 direction signs waiting on Chris's screenshots | 1.4 | films-only audit; mini-roundabouts; STOP lines; Quarterbridge sign |
| 9 | **Check tooling and the machine** | Disk full from render temp folders; render/frame pairs about 40 m apart; no look check | 3 | hand rows fail the build |
| 10 | **Road feel unverified** | Ballaugh −2.72 g; car-run bumps unused | log | no |
| 11 | **Light and sky** | Mist, fog and dusk untested with the fill and dapple | — | no |
| 12 | **Pits, AI, package** | `.aiw` speeds, `.rfcmp`, ModMgr install | findings | no |

### Plan

**Key:**
- **Size:** S is under half a day; M is one to two days.
- **Risk:** the risk to frame rate or load time.
- **Not repeated here** (0.26.0 does them):
  - the films-only sign audit, the Braddan mini-roundabout signs, the STOP lines, the Quarterbridge sign;
  - the Kirk Michael split and blue wall;
  - the marker posts to Keppel Gate;
  - the white-wall band;
  - crowd line of sight;
  - the busy stretches at Braddan churchyard, Sulby, Parliament Square, the Grandstand and Glencrutchery.

| # | Who | Item | What to do | Acceptance | Size | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Main session, **now** | **Free the disk** | Delete `%TEMP%\render_offline_*` (2,604 folders, 167 GB); in `tools/render_offline.py` remove the temp folder after Blender exits unless `--keep-tmp` | Over 150 GB free; a render leaves nothing in `%TEMP%` | S | none |
| 2 | Chris, tonight | **fps, load, whites** | Carried: TestBed lap at Full and High, and shadows at Low; cold and warm load; captures of the moor (47.75, 49.5, 52.2 km), Governor's (59.83 km) and a shaded white front | A findings section with fps by km and load times | S | none |
| 3 | Main session | **Governor's right wall back** | Restore the rubble wall with blue barriers on top at 59,860-59,900 R behind the grass bank (frame 59,870, 1243.2 s), keeping the left-side boards; a section build | Film check 59,890 R agrees again; render 59,870 shows the wall as the frame | S | none |
| 4 | Main session | **The Nook block look** | Give `bale_white` blocks a white wrap with dark diagonal chevrons (a texture, not stone grain); add the black-wrapped bales and the black chevron board (right arrow) from 1229.0 s to the same raceday row | Render 59,500 against 1229.0 s: white chevron-wrapped block, black bales, chevron board | S | none (atlas slot) |
| 5 | Main session | **Busy stretches, second set** | Extend `film.busy` to Ginger Hall 32,490-32,519 R (terrace behind boards), Governor's 59,820-59,869 L (seated on the slope), Kirk Michael 24,220-24,259 L (scaffold stand), Hillberry 58,630-58,679 R, Union Mills 4,190-4,239 R, Braddan 2,790-2,849 L (white chairs) if 0.26.0 left it under 0.4 | Each at 0.7 or more of the film's heads, visible in a render; no stretch of 10+ heads under 0.4 | S | low (+about 150 people) |
| 6 | Main session | **Kate's leftovers** | Add the blue turn-right / One way sign on its yellow board, left, opposite the cottage (1127.1 s), into `data/sign_audit.csv` as a film-seen add; fix the 54,680 R hedge to open grass | Render 54,600 shows the sign; film check 54,680 R agrees | S | none |
| 7 | Main session | **Grandstand run-in, finish** | Draw the paddock buildings as a row of peaked marquees (ridge every 5-6 m); give the 60,553 R 1,107 m² footprint windows, or split it to the house row the film shows (dark blue and white, behind hedges) | Render 60,520 against 1264.5 s | S | small |
| 8 | Card to Chris | **Brands at the hotspots** | Carried (landmarks-top20 item 4), now with two named cases: Arai blue at Governor's (59,844-59,940), Carole Nash blue at Ginger Hall | Chris decides; then renders show the film's colour | S-M | none |
| 9 | Main session, after item 2 | **Hedge and wooded-edge form** | Replace the opaque `hedge_mass` domes in wooded places (Governor's 59,700-59,950, the Nook, Bedstead's left) with ragged foliage: an ivy-clad wall or bank face plus leaf-card fringes and an understorey (landmarks-top20 item 17); no faceted dome over 2 m in view | Renders 59,790, 59,830, 59,470 against 1236.0, 1238.6 and 1228.6 s: no boulder shapes | M | **risk**: alpha; gate on item 2's fps |
| 10 | Main session, after item 2 | **Moor hue, second pass** | Carried (review-v0.22.0 item 6) | R/G of the near bank within 5 % of the film in an in-game capture | S | none |
| 11 | Main session, after item 2 | **Scenery IBL bisect** | Carried (review-v0.20.0 item 4) | Loads without `onFatalError 11`; shaded fronts at 0.8-1.1 of the road | M | low |
| 12 | Main session | **Film-check pairs and a look sheet** | Carried (landmarks-top20 item 16): shift the paired render about 40 m back; add the 20 landmarks as a fixed sheet; flag edges that changed class at a landmark (59,890 R would have shown) | Re-run on 0.25.0: pairs line up at Governor's; 59,890 R flagged | S | none |
| 13 | Main session | **Windy near-left fence** | Check the near-left post-and-wire row at about 52,100-52,200 L against 1075-1080 s; drop it where the film shows open grass | Corner render 17: no near fence on the left | S | none |

**Order:**
- Item 1 first, before anything else writes to the disk.
- Item 2 decides every cost.
- Items 3, 4 and 6 are small fixes to what this build changed.
- Items 5 and 7 add life where the films are busiest.
- Item 8 is Chris's call.
- Items 9-11 wait for the fps table. Item 9 is the biggest immersion gain in the wooded corners, and the biggest alpha
  risk.
- Items 12 and 13 follow.
