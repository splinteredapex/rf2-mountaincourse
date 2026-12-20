---
id: T-124
title: Bank run-outs on the Mountain - the fence carried across, run-outs kept inside the surveyed bank, Kate's rocks small and pale
lane: edge
sections: [4B]
priority: 1
status: checked
depends: []
owner:
branch: bank-runouts
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

Lap 0.40.20 (banks round 2, T-013) tapers the ends of 52 cut-bank strips, and two things went wrong with it (both marked
lines of that build, `docs/changes/CHANGES_v0.40.20.md`):

1. **The wire fence stops on a bank's run-out**, so the Mountain's fence has gaps where the films show one continuous
   fence: 49,640-49,700 L (about 15 m of bare tapered bank at the Bungalow), a new gap 50,808-50,854 L (46 m), and
   47,046-47,086 L grown from 26 to 40 m. Left-side open gaps rose from 66 to 126 m. SEEN 2023 onboard 1,028 s and
   1,051 s: the fence runs on across the bank's end.
2. **A run-out eats into the surveyed bank**: where a film row says the bank is still there, the taper has already
   brought it down. Film height misses 21 to 22: 54,640 R built 0.09 m against the film's 1.0 m; 51,430 L 0.18 to 0.01;
   52,440 L 0.38 to 0.07.
3. **Kate's rock blocks** (53,706 L, `banks_r2.outcrop_blocks`) read as large angular grey-blue slabs. SEEN 2022 car film
   2,922 s: a dark heathery bank with a few small, pale, rounded rocks.

Chris's drive of 0.39.1 named "two layers of wire fencing and gaps" on the Mountain: gaps must not come back.

## Start from

- `pipeline/scenery.py` `_cut_slope`: "end_taper: no fence on a bank end's run-out" (`fence_a = fence_a & (end_f >= 0.9)`);
  the merged-strip loop's `banks_r2.end_factor` (about line 7,236); `_outcrop_blocks` (about line 7,725).
- `pipeline/banks_r2.py`, `config/course.yaml` `scenery.banks_r2`. New switches go in a new block at the end of
  `scenery:` (never the last-key assertion in a test: assert it comes after `banks_r2`).
- `tools/fence_runs.py`, the film check's `height_misses.csv`, `out/backup/build_lap_v0.40.20`.

## Acceptance

- The fence is continuous across each run-out at the three places (renders beside both films), with no double fence
  and no fence floating above or sunk in the tapered ground; left-side open gaps at or under 0.40.19's 66 m.
- The run-out starts at the surveyed bank's end, not inside it: the three film heights are met again, and no new miss.
- Kate's bank reads as the film: fewer, smaller, paler, rounded rocks in heather (or the blocks off, if that is closer).
- Each part behind its own switch, on, with what `false` restores. Triangles and objects of the worst view unchanged
  within 1 %. Full tests pass. A before/after sheet of each place in `work/` (private).

## Log
- 2026-12-20: claimed by bank-runouts (Opus agent)
- 2026-12-20: released: Handed back (bank-runouts 0669626; its suite 1,160 passed) - scenery.banks_r3 with fence_runout (left open gaps under 100 m 148 to 74 m on the 46.5-55 km section; 47,046 gap 46 to 16 m, 50,814-50,854 closed; doubles 0), runout_outside (height misses 5 to 2; 54,640 R within class, 52,440 L 0.55 m; 51,430 L and 52,420 L stay, lay-bys end the bank there), kate_rocks (5 small round rocks for 21 blocks; not paler, the material is the platform lane's). Coordinator's reading of the sheets - the Bungalow's bank and fence now continuous (the agent calls it no clear gain; the fence line there wants its own film rows); Kate's slabs gone but the grey rock band and the red-brown layer still read as a hard slab under lawn green, far from the 2023 film's heather and rough grass - cuttings.outcrops, a later bank-ground task. Brief for platform - a paler rock material
- 2026-12-20: merged. Merged; full suite to run. For lap 0.40.22
- 2026-12-20: merged. Full suite on the merge 7fb8c22 - 1,161 passed, 6 skipped
- 2026-12-20: checked. Built in lap 0.40.22; read in compare.log and renders; not exported
