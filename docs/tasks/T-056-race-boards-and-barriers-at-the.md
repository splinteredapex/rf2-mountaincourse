---
id: T-056
title: Race boards and barriers at the junction mouths, against the 2023 film
lane: edge
sections: [1A, 2A, 3B]
priority: 1
status: checked
depends: []
owner:
branch: boards-trees
needs_chris:
validated_by: Chris's drive
updated: 2026-12-20
---

## Objective

The review of 0.37.0: from the driver's eye, race boards and barriers still cover most of the opened junction mouths (Quarterbridge 1,975, Ballacraine 12,190), so the junctions still read as race-track corners. Check every board and barrier row at the junction mouths against the 2023 race film and shorten or move them where the film is open.

## Start from

- `docs/reviews/review-v0.37.0.md` 2.5 and plan item 8; `data/raceday_survey.csv` (hand-set rows must survive); `docs/junctions/*.md`
- Quarterbridge 1,950-1,995 L/R (2023 onboard 57.4 s), Ballacraine 12,230-12,260 (248 s), Braddan, Parliament Square (its own switch)
- Chris's decision of 15 Dec keeps race barriers; the films decide where they stand. Card 3 in the handoff asks whether he wants the mouths open

## Acceptance

- [ ] A table per junction: each board or barrier run, what the 2023 film shows, kept, shortened or moved (SEEN with the time)
- [ ] Renders at 1,975 and 12,190 beside the film
- [ ] One switch restores the 0.37.0 rows
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from the plan of `docs/reviews/review-v0.37.0.md`
- 2026-12-18: claimed by boards and trees agent
- 2026-12-18: merged. Merged by the coordinator (18 Dec, commit 1fd727e of branch boards-trees; into 0.38.0). Switch race_day.mouth_fixes (config/dressing.yaml; false = the 0.37.0 rows); the survey CSVs are not edited, each fix matches one row. Quarterbridge: left fence ends at the pub corner (1,973, was 1,988), right fence 1,948-1,960 beside the first disc. Braddan: left railings bare 2,648-2,698. Ballacraine: yellow barriers across the St John's arm 9 m back; a duplicate row and a 'boards across mouth' row dropped; navy boards right 12,240-12,272 added. Signpost: one black bale and one white block. Kirk Braddan and Parliament Square kept. docs/junctions/race-barriers-t056.md; pictures work/boards_t056/final_t056.jpg. Left: the HONDA fence at 12,279-12,312 is not drawn (the hotel's footprint reaches the road edge: objects lane); a yellow run on the right at 38,170 in Parliament Square where the film shows footway.
- 2026-12-18: merged. DECIDED by Chris on a card, 18 Dec: keep the boards and barriers where the race film times them (as built in 0.38.0); mouths not opened further.
- 2026-12-18: checked. In 0.38.0 (built 18 Dec, not exported) and reviewed (docs/reviews/review-v0.38.0.md). Not validated: nothing seen in the game.
- 2026-12-19: checked. review-v0.40.4 plan 14 - a card for Chris - keep the yellow crowd barriers and bales at Ballacraine, Ballaugh, Sulby and the Bungalow mouths (race-day look) or draw the open-road mouths (race-day life is off)
- 2026-12-19: ready. 19 Dec card - Chris 'Race week, done properly' - at Ballacraine (A1, A3), Ballaugh Bridge (the Raven's corner), Sulby and the Bungalow (49,640-49,670 R) keep the mouths closed, and replace the rows of yellow crowd barriers and bales with what the race film shows at each place (the blue padded barrier at the Raven's corner; the review of 0.40.4 lists the frames). Decision row in docs/decisions.md
- 2026-12-20: checked. The four mouths of the 19 Dec card (Ballacraine, the Raven's corner, Sulby, the Bungalow) were redrawn from the race film under T-105 slices 1 and 2 (docs/race-dressing.md, The four mouths) and read on laps 0.40.6 to 0.40.8. Waits for the drive
