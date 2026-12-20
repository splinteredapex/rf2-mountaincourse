---
id: T-143
title: Kerb paint corrections from the second reading - plain runs, real lines, solid lines lost, missing painted kerbs, Cronk-y-Voddy's pattern
lane: road
sections: [all]
priority: 1
status: merged
depends: []
owner:
branch: kerb-fixes
needs_chris:
validated_by:
updated: 2026-12-20
---

## Objective

The independent reading of T-135's kerb paint (T-142, `docs/reviews/qa-kerb-paint-v0.40.23.md`) confirmed 93 % of it and
found where the films contradict it. Apply the corrections the frames settle (high and medium confidence), so the kerbs
and edge lines Chris asked about on 20 Dec are right everywhere a film can show it.

## Start from

- The review's tables and its proposed rows (exact YAML and kerb-form changes). Chris's rule (`docs/decisions.md`, 20 Dec)
  still decides where no frame settles it; low-confidence contradictions (May Hill 38,462-38,530 L, 10,745-10,755 R) and
  Greeba K025 (raised or flat?) stay as they are and are on Chris's list.
- Plain kerb SEEN (421 m), a line on the tarmac SEEN (188 m: the Highlander 8,008-8,085 R, 22,062-22,150 R, 17,380-17,403 R).
- Kept lines that are wrong: Crosby 7,285-7,330 R and the Mitre 23,005-23,052 R painted, no line; Conker Fields
  35,800-35,862 L plain, no line.
- About 800 m of real **solid** edge line beside a painted kerb was logged as broken and is now not drawn at all
  (Cruickshank's 38,561-38,620 L, 11,080-11,148 R, 24,340-24,480 L and the review's list): draw the solid line.
- Missing painted kerbs or edging where the model has no kerb (1,258 m: 3,415-3,590 R, 16,106-16,279 R, 20,334-20,458 R,
  20,951-21,099 R, 21,376-21,900 R, 24,839-24,980 L): add them as kerb-form rows if the frames show a raised kerb.
- Cronk-y-Voddy 16,540-17,380 R: white blocks about 1 m with 4-5 m plain gaps. K040, K041, K017's end, K025.
- The review's two catches: check `plain_kerb_m` overrides kerb-form `none` rows; Kirk Michael 23,225-23,324 L and May
  Hill are painted through T-109 kerb-form rows, so they need kerb-form edits (appended rows), not T-135 rows.
- 63 of the 88 short changed runs (722 m) were not read by anyone: read them.

## Acceptance

- Every correction applied or declined with its frame times, in `docs/kerb-form.md` "T-143"; totals before and after.
- `kerb_edge_paint.csv` on a section build shows each changed run as intended; give-way counts unchanged.
- Behind its switch, on (false = lap 0.40.24's paint). Data rows appended. Reason in `docs/windows-findings.md`.
- Sheets beside the films for the ten largest changes. Full tests pass.

## Log
- 2026-12-20: claimed by kerb-fixes (Opus agent)
- 2026-12-20: Chris, about 11.20 - Greeba 9,884-10,063 R is a raised kerb painted black and white; May Hill 38,462-38,530 L and Glen Helen 10,745-10,755 R are painted in race week. Passed to the session. He also said to skip the check lap and build one final version
- 2026-12-20: released: Handed back at 12b7c0f; merged at 0a4d9bc
- 2026-12-20: merged. 0a4d9bc; full tests passed on the merge; switch scenery.kerb_fixes_t143 on; coordinator's own crops of the 2023 film confirm Barregarrow's black-and-white edge. Open for Chris - A32 start 16,480-16,540 R, N07, N01, N05, A34 22,750 R, S23, S14, U51, U63, U05. Edge briefs - pavements where films show verge at 8,008-8,085 R, 3,750-3,790 R, 4,730-4,748 R, 22,062-22,150 R
