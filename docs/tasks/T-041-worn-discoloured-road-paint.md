---
id: T-041
title: Worn and discoloured road paint
lane: road
sections: [all]
priority: 1
status: validated
depends: []
owner:
branch: junction-followups
needs_chris:
validated_by: Chris's drive
updated: 2026-12-18
---

## Objective

Chris, 17 Dec: "Line paintings are too perfect: we need to add some general wear and discolouration to them."

## Start from

- `docs/road-paint.md`; `pipeline/markings.py`. Places and shapes stay as they are: only the look changes
- The 2022 road-car film is slow enough to read wear by stretch. Reason for the change: `docs/windows-findings.md`, "0.36.0 full lap"

## Acceptance

- [ ] Wear by kind of line and stretch, from film frames: faded, cracked, dirty, patched over
- [ ] Beside film frames at 6 places
- [ ] No added triangles beyond 2 %; a switch restores 0.36.0
- [ ] Validated by: Chris's drive

## Log

- 2026-12-17: opened from Chris's feedback on 0.36.0
- 2026-12-18: claimed by junction follow-ups agent
- 2026-12-18: merged. Merged by the coordinator (18 Dec; into 0.38.0). Switch markings.worn (config/track.yaml; false restores the clean paint after textures.py --only line_). Texture: grime, worn blotches, chips, cracks, bleached patches on the yellow (about 12 % darker, about 8 % of the area worn). By stretch: data/paint_wear.csv, 21 stretches (11 SEEN with film and time, 10 ESTIMATED): towns and villages worn, the Mountain and the junctions repainted for the races crisp. No triangles added; textures +8.4 MB. In the game: the texture wear is certain (same shader and base map); the stretch wear is vertex colour on the paint's legacy shader, ESTIMATED likely. Pictures: work/worn_paint_t041/cmp_<station>.jpg. Reason in docs/windows-findings.md. Wear levels are first guesses; the 2022 film is April, before the race-week repaint.
- 2026-12-18: checked. In 0.38.0 (built 18 Dec, not exported) and reviewed (docs/reviews/review-v0.38.0.md). Not validated: nothing seen in the game.
- 2026-12-18: validated. Chris's drive of 0.39.1, 18 Dec - 'Aged road paints are good'.
