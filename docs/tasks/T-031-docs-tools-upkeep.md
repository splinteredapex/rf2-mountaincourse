---
id: T-031
title: Docs and tools upkeep
lane: coordination
sections: [all]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: the coordinator
updated: 2026-12-19
---

## Objective

Small items left from the 15 Dec framework review.

## Start from

- `docs/build.md`: the 0.36.0 session should have confirmed the order and times and removed the status note
- Copy `out/logs/CHANGES_*.md` into `docs/changes/`, checking each for anything private
- Remove the `mapillary` source from `pipeline/fetch_photos.py` (Chris: no Mapillary)
- Move superseded sections of `docs/scenery.md`, `docs/performance.md` and `docs/textures.md` to `docs/history/`, area by area

## Acceptance

- [ ] Each item done or dropped with a reason
- [ ] Validated by: the coordinator

## Log

- 2026-12-17: opened from the five open lists of 17 Dec
- 2026-12-18: ready. HAZARD found by the shopfronts session (18 Dec): pipeline/textures.py ignores --config, so 'textures.py <section> --only bld_brand' became a near-full texture build (about 7 GB) while a lap build was running. Fix the tool; until then element sessions must not call textures.py for a section.
- 2026-12-18: ready. The textures.py hazard is fixed in T-040 (18 Dec): --config and --only are honoured, test tests/test_textures_only.py. Limit: a material's maps are matched by its own, maps_of or detail name (smc_pavement_Alb needs 'pavement' in --only).
- 2026-12-18: ready. 18 Dec: twice a colon followed by a space in a hand-written header value (needs_chris, validated_by) broke every tasks.py command, and both times the broken file was pushed. tasks.py should name the file and the line when a header does not parse, and worktree.py should not fail with it.
- 2026-12-18: the installer's "kept N material files edited in ModDev" check reads its manifest from the worktree's own out/ (out/installed_materials.json), so an install from a new staging worktree flags every material the build changed (51 on 0.39.1). Keep the manifest in the main checkout's out/ or in ModDev.
- 2026-12-19: ready. 19 Dec - section builds of 17.4-18.1 and 17.3-18.3 km crash in build_track.py (segfault after NaN warnings), switch-independent; 17.0-18.5 km builds (T-090 session). And a section ending on a main road lays that road back along the course (T-099).
