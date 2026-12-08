# Handoff between the cloud build and the Windows test

Last updated: 8 Dec 2026, by the Windows test (Run 12 interim: AI, fps, lap stills).
Rules: see `CLAUDE.md`. Tick items as they are done; add new ones at the end of the right list.

## For the cloud build (next: v12)

Details and evidence: `docs/windows-findings.md`, "Run 11", especially "In the game".

Blockers: fixes pushed 8 Dec (code and config; they reach the game with the v12 zip):
- [x] **AI hang**: `pipeline/aiw.py`. Likeliest cause: every pit-lane waypoint carried a branch
  pointer back to the racing line (third number of `WP_PTRS`), so once v6 switched the pit lane on
  (`wp_pitlane=(1)` everywhere, `pitlanepaths=(2,3)`) a path search could go round for ever. v12
  writes -1 there, drops the 22 pit-box stub waypoints (the game has `[PITS]`), and writes a real
  `[AUX]` section (two spots, `auxspots=8`, as the working files). NOT proven: it cannot be tested
  in the cloud. `build/lap/aiw_variants/` holds 13 files that each change one thing (README.txt
  there); `python pipeline/aiw.py lap --variants` rewrites them. Still not written: `wp_wpse=(1,<n>)`
  on the pit lane (the meaning of the number is unknown).
- [x] **Green road**: every colour and spec map now carries its material's `reflect` as alpha (DXT5;
  `settings.reflect_alpha`, `reflect_default: 0` and `reflect:` per material in
  `config/materials.yaml`). Road 0.03-0.08, water 0.5, metal 0.12, everything else 0. Texture memory
  163 MB (was 97; budget 256). To check: nothing has turned see-through, and the road is grey. If
  alpha is not what scales the reflection, say which stage does.
- [x] **Bumps**: each event is shaped by the car's speed there (`peak_g` per kind or per row, new
  columns `ramp` and `peak_g` in `data/road_events.csv` and `data/pace_events.csv`); one knob,
  `elevation.event_g_scale` in `config/course.yaml`; ceiling `max_vertical_g` on the rest of the
  profile. v11 peaked at 8.8 g of vertical acceleration at road speed; v12 at about 1.5 g (Ballaugh
  Bridge). `build/lap/road_events_built.csv` lists what each event became.
- [x] **Collision cache**: far terrain and road paint no longer collide; walls, hedges, buildings
  and race-day kit wholly more than 12 m from the road edge do not either (`collision` in
  `config/track.yaml`); verge mesh coarser beyond 0.5 m. Collision triangles 3.29 M -> 1.88 M,
  expected `.cbash` about 114 MB (1.9 MB per km; road, verges and nearby walls are what is left).
  Road paint is now visual only (`markings.collide: false`): the wet-grip difference on lines is gone.

Realism: built into v12 (8 Dec). What each is and what is estimated: `CHANGES.md` in the zip.
- [x] Far distance to the coast: `pipeline/horizon.py` (island mesh, sea, far woods, field hedges,
  far houses, moorland above 230 m). `docs/scenery.md`, last section.
- [x] Bark, 7 more species, woodland with depth.
- [x] Road signs: 639, own-drawn faces (`docs/signs.md`, `build/lap/signs.csv`).
- [x] Junctions: 383 mouths with 100 m of side road (`build/lap/junctions.csv`).
- [x] Furniture (`docs/dressing.md`, `build/lap/dressing_items.csv`).
- [x] Buildings: Grandstand tower and stands, footbridges, pubs. Landmark corrections from the
  course photos and the Halfway House are for v13.
- [ ] GitHub release `build-v12`: NOT published. The zip holds the partner boards (private), so it
  cannot go on a public release as it is. Chris has the zip (project files, `full-lap-v12/`).

v12 numbers: 9,855 meshes, 5.94 M triangles, 186 MB textures, predicted `.cbash` 123 MB, worst
view 685,000 triangles / 1,075 objects at 2.0 km (Full), AI lap 19:16.

Open for v13: `wp_wpse` on the pit lane; Hailwood's Height about 4 m high; Glen Tramman shape;
a low-detail collision mesh if the cache is still too slow to build.
Sound for v13 (branch `claude/project-thread-00dxwy`, `docs/sound.md`): run `python pipeline/sound.py lap`
after the scenery and before `aiw.py`; it writes `wp_reverb` levels, 191 `AMBIENTSOUND` emitters in
the `.cam` and seven synthesised `.wav` loops (14 MB) in the layout folder.

v13, built on this branch but not yet in a zip (waits for Run 12):
- [x] Separate collision meshes (`docs/performance.md`, last section): 1.03 M collision triangles
  (v12: 2.04 M), predicted `.cbash` 62 MB. Road untouched. `collision.mesh: false` undoes it.
- [x] Hill fog on the Mountain tops (`docs/scenery.md`, last section). Needs alpha blending in
  `windows/export_gmt.py` `blend()`, which is a guess until the Windows run sees its printout.

Already done by the cloud since Run 11: VisGroups in the stock pattern; credits wording.

From Run 12 (interim; details in `docs/windows-findings.md`, "Run 12"):
- [ ] **Pit boxes**: v12 loads with AI (hang cured) but warns "No pit box waypoints found";
  `box_stubs_v5_selfloop` removes the warning. Make it the default in `pipeline/aiw.py`.
- [ ] **"Speeding In Pitlane" on the open road** at 166 km/h: some racing-line waypoints (or the
  pit-lane boundary) still count as pit lane.
- [ ] **On the carriageway**: race-day kit at 59,830-59,860 m (Governor's Bridge), shrubs at
  39,360-39,480 m, furniture at 14,300 and 60,540 m, signs at 23,550 and 38,300 m; tree cards
  overhang the road in 254 stretches.
- [ ] **Bumps built at 0 m**: Bottom of Bray Hill and the Glen Duff crest (`road_events_built.csv`).
- [ ] **Realism from the lap stills**, biggest first: hedges as 3-4 m flat boxes (make them sod or
  stone banks with an uneven planted top); untextured pale yellow or lime blocks in verges;
  buildings as plain boxes (sills, gutters, chimneys, doors, shop fronts, variety); tree trunks
  untapered, in even rows, many bright orange-red; stone texture too large on some walls and
  cuttings; stretched bank textures, faceted far hills, gravel-looking moorland; yellow railings,
  cyan kerbs (partly HDR); a repeated dark crack along the centre line.

## For the Windows test (next: Run 12)

- [x] Chris gives the path of `full-lap-v12.zip` and the Run 12 prompt (checks A to L, AI start
  first). Unzip into an emptied `build/lap`; move `brand_logos` to `private/brand_logos`.
- [x] `python pipeline/hoardings.py` before any `textures.py` run, or the boards are stale.
- [ ] Record everything as "Run 12" in `docs/windows-findings.md` and update this file.

Still to drive in Run 12: race start with AI (lights, AI lap), load times and `.cbash`, fps at the
listed places with 20 AI, checks D to L. Recapture the stills with Windows HDR off.

- [ ] Run 13: the five sound checks at the end of `docs/sound.md` (stock reference first).

Waiting on Chris: Run 12 on the gaming PC.
