---
id: T-061
title: Black-and-white kerbs at Signpost and Parliament Square; course stop line and studs
lane: road
sections: [all]
priority: 2
status: checked
depends: []
owner:
branch: junctions-road
needs_chris:
validated_by: reviewer against the film frames, then Chris's drive
updated: 2026-12-20
---

## Objective

The 2023 film shows black-and-white kerbs on Signpost Corner's right side and at Parliament Square by the Swan; the model
has plain kerbs. Also outstanding from T-035: the course's stop line and studs at Parliament Square.

## Start from

- `docs/reviews/review-v0.38.0.md` section 5 and plan item 9; `docs/junction-layouts.md`; `data/junction_layouts.yaml`
- Frames: 2023 onboard at 58,885 m and 38,140 m. Road paint changes need their reason in `docs/windows-findings.md`

## Acceptance

- [ ] Renders at 58,885 and 38,140 m beside the 2023 frames: kerbs striped where the film has them, lengths SEEN
- [ ] Switches restore 0.38.0
- [ ] Validated by: reviewer against the film frames, then Chris's drive

## Log

- 2026-12-18: opened from the review of 0.38.0
- 2026-12-18: review-v0.39.0 plan 9. Add the Nook lane's left kerb from 59,590 m (black and white, SEEN 2023) to Signpost and Parliament Square's Swan corner.
- 2026-12-18: claimed by kerbs-bw (Opus agent)
- 2026-12-18: kerbs-bw (Opus agent) hands over. Raised black-and-white kerbs behind scenery.junction_bw_kerbs (on): Signpost 58,855-58,928 R (map stations; SEEN 2023 1,209.0-1,212.2 s, 2025 1,001.4-1,002.6 s; plain in the April 2022 car film, so race_only), Parliament Square 38,088-38,205 R from the Freemasons Hall round the Swan to the planters (SEEN 2023 773.1-777.6 s, 2022 car 2,166-2,168 s) and 38,103-38,135 L in front of The Central (SEEN 2023 774.0-775.2 s, 2022 car 2,166-2,171 s); ends ESTIMATED +-8 m (the end past the Swan +-15 m). New scenery.painted_kerb_on_pavement_kerb (on): on a pavement the blocks are the corridor's raised kerb (top 0.015 m above it) and a run is split at junction mouths; false = as before. Both false give a scenery.obj byte-identical to HEAD (Signpost section); the Nook rows are unchanged. Section figures - Signpost +340 faces, Parliament +600 faces, no new objects. Evidence (private) work/kerbs_bw_t061/final_signpost.jpg, final_parliament.jpg. NOT done - the course's stop line and crossing studs at Parliament Square (item 3): both films show a white rectangle at the signals (2023 774.8-775.2 s, 2022 car 2,170-2,172 s) whose form is not resolved and no studs are readable, so no paint was changed. Tests tests/test_t061_bw_kerbs.py.
- 2026-12-18: ready. Part done and merged 18 Dec (9eedde0; 581 tests) - raised black-and-white kerbs at Signpost right 58,855-58,928 and Parliament Square 38,088-38,205 R, 38,103-38,135 L (switch junction_bw_kerbs); painted kerbs now sit on the pavement's own kerb and stop at junction mouths lap-wide (painted_kerb_on_pavement_kerb). Sheet work/kerbs_bw_t061/final_merged.jpg. The session was stopped for Chris's drive before its hand-over, so no cost figures or film-beside-model sheet were reported; the coordinator read the diff and the sheet. LEFT - the course's stop line and studs at Parliament Square (item 3); kerb lengths to be checked against the frames by the next session there (T-081 at Signpost).
- 2026-12-19: claimed by junctions-road (Opus agent)
- 2026-12-19: released: Merged 19 Dec (5110e60, 994 tests) - the Bungalow's left strip as the films show it (scenery.bungalow_left_strip_t061 - narrowing 49,696 to nothing by 49,716, the survey bank behind it, one fence; section shows the 2.2 m fence gone and 49,690-49,710 L agreeing again) and Parliament Square's signal stop line at 38,140 (markings.parliament_stop_line_t061; SEEN 2022 car, 2023, 2025 360; no studs or zig-zags in any film). One line in scenery.py (cut-slope foot honours island_edge_pull). NOT drawn - AHEAD ONLY and its arrow on the Bungalow's forecourt (one film only, cannot be placed within 2 m; needs a photo down that lane), the stop line's short diagonal, kerb ends still +-8 m. Waits for lap 0.40.16 - fence doubles left back to 178 m, moor fringe reshuffles after 49,690
- 2026-12-20: checked. lap 0.40.16 - the Bungalow's left strip against a bank with one fence (film check 49,690 and 49,700 L fixed, fence doubles left 178 m); stop line at 38,140 thin in render 38,135. Left - AHEAD ONLY on the forecourt (needs a photo), the bank's blocky start at 49,690
