---
id: T-118
title: Texture housekeeping - stale files, the hedge's legacy detail map, fence_runs pairing
lane: platform
sections: [all]
priority: 3
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Keep the texture folder and its count honest, at no risk to what the game draws. Three small jobs found on lap
0.40.19 (`docs/changes/CHANGES_v0.40.19.md`):

1. A lap build does not clear `build/lap/textures`, so maps that no material names any more stay, are counted in
   `build_compare`'s texture line and would be packed by an export (0.40.19: four `*_moor_tussock` files, 8.8 MB).
2. The two-stage hedge's detail map in the legacy slot (`d_hedge.dds`) is 2048 px uncompressed, 22.4 MB; the game
   draws the `smc_hedge_*` set. Make the legacy map small, as far as the legacy path allows.
3. `tools/fence_runs.py` pairs runs fence by fence and calls a false double at the Verandah: pair whole runs by
   their median set-back.

## Start from

`pipeline/textures.py` (what it writes and when), `pipeline/materials_json.py`, `tools/build_compare.py` (the
texture line), `windows/build_mod.py` (what an export packs), `docs/textures.md`. The check used on 0.40.19: a DDS
whose stem appears in no `materials/*.json`, `textures/materials.json`, `.scn` or `.gdb` of the build.

## Acceptance

- A build reports the DDS files nothing refers to (count and MB); they are left out of the count and of an export,
  or removed, behind a switch that ships on; nothing a material, scene file or GMT slot names is ever removed.
- The hedge's legacy detail map costs no more than 6 MB, the game's own maps byte-identical.
- `tools/fence_runs.py` no longer reports the Verandah's false double; its other figures are unchanged on 0.40.19.
- Tests; a lap build's texture line traced in the build's CHANGES.

## Log
- 2026-12-20: ready. Added 20 Dec - hedge_clipped (T-091 round 5) is in stage group other because config group_members is tested against the plain config and the material only exists through its texture_budget item. Put it with hedge (walls) so ibl_switch flips them together
- 2026-12-20: ready. Lap 0.40.21 - hedge_clipped writes c_hedge_clipped and smc_hedge_clipped_Alb at 22.4 MB each (textures plus 52.0 MB, not 30.4)
