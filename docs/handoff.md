# Handoff between the cloud build and the Windows test

Last updated: 8 Dec 2026, by the Windows side, after Run 11 (v11).
Rules: see `CLAUDE.md`. Tick items as they are done; add new ones at the end of the right list.

## For the cloud build (next: v12)

Details and evidence: `docs/windows-findings.md`, "Run 11", especially "In the game".

Blockers first; push each fix as it is done:
- [ ] **AI hang**: loads with 0 AI, hangs with AI (one core at 100 %, memory flat, after the AI
  cars load). Not the `.cam`, the screen settings or the rF2 update (stock LochDrummond loads).
  Suspect the v11 `.aiw`. Fix it, and ship `.aiw` variants that each undo one change.
- [ ] **Green road**: the shader adds a cube-map reflection scaled by base-map alpha; our DXT1 base
  maps have alpha 1, so everything reflects 100 %. Per-material reflection amount in
  `config/materials.yaml`.
- [ ] **Bumps far too sharp** (car launched): spread them over realistic lengths, check against the
  logged drives, with one global smoothing setting in `config/track.yaml`.
- [ ] **Collision cache 199 MB** (stock 8 MB): collide=False for everything the car cannot reach.

Realism (the main work of v12), from the driver's first drive:
- [ ] No void past the tree line. The terrain is only modelled 36 m from the road: add a middle
  and far distance with real woodland depth, field boundaries, hills, moorland and sea.
- [ ] Bark texture on every tree trunk; more tree variety; woodland that looks like woodland.
- [ ] Real UK road signs (TSRGD designs, our own drawings) where they stand, plus the course's own
  mile markers, corner boards and marshals' posts. Every sign is the same blue square now.
- [ ] Every junction that meets the course, with its mouth and 50-100 m of side road. Check the
  crossroads at the bottom of Bray Hill.
- [ ] Trackside furniture at real density: poles and wires, lamps, kerbs, pavements, garden
  walls, gates, boxes, shelters, fences, shop and pub signs; race-day bales, air fences, marshal
  posts, spectator areas.
- [ ] Buildings: real footprints, heights, roofs and materials; landmarks true to the films.
- [ ] Publish `full-lap-v12.zip` as a GitHub release (see `CLAUDE.md`), with what changed, what is
  seen vs estimated, and a checklist for the Windows run.

Already done by the cloud since Run 11: VisGroups in the stock pattern; credits wording.

## For the Windows test (next: Run 12)

- [ ] When `build-v12` is released: `gh release download build-v12`, then set up as in Run 11 and
  export (`python windows/build_mod.py --moddev`).
- [ ] AI start first: race with AI. If it hangs, try the `.aiw` variants one at a time.
- [ ] Then load time, fps on triple screens at the worst points, the green road, the bumps, and the
  cloud's checklist.
- [ ] Record everything as "Run 12" in `docs/windows-findings.md` and update this file.

Waiting on Chris: nothing.
