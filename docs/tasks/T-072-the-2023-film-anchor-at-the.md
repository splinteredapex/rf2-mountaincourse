---
id: T-072
title: The 2023 film anchor at the Nook runs about 23 m early
lane: edge
sections: [all]
priority: 2
status: ready
depends: []
owner:
branch:
needs_chris:
validated_by: the Nook rows of the film check on a lap build
updated: 2026-12-19
---

## Objective

The 2023 onboard film's anchor at the Nook (1,229.6 s = 59,527 m in `data/film_anchors.csv`) is about 23 m early (plus or minus 8 m): T-066's answer, not applied. The film passes the split of lane and A18 at 1,230.1-1,230.2 s, which the alignment puts at 59,548-59,551 m; the model's lane leaves at about 59,572 m; the 2025 film puts the mouth's yellow panels at 59,553-59,585 m. Recommended: move the anchor to about 59,550 m, keep 1,240.8 s = 59,847 m.

An anchor moves every survey row keyed to it, so this runs alone, by the coordinator or one session, with a dry run first.

## Start from

- T-066's log (the four station answers) and `work/nook_rest_t066/` f23_turn.jpg, f23_kerb452.jpg, f25_nook.jpg (private)
- `tools/film_survey.py` (`merge --dry-run` should move only rows between the two anchors); the hazards in `docs/handoff.md`
- T-037 shifted the closure rows at the mouth by 27 m by hand (`config/dressing.yaml` `mouth_fixes`, T-037 block): retune it, or the shift is applied twice
- The painted-kerb row 59,452-59,500 L is carried on by the anchor; the T-066 fixes at 59,581-59,669 R were placed on the map geometry and must not move

## Acceptance

- [ ] Dry run lists the rows that move: only those between 1,227.6 s and 1,240.8 s of the 2023 film
- [ ] The mouth's closure rows stand where they do now (within 3 m), the kerb row reaches the mouth
- [ ] Film check rows 59,540 L, 59,550 L, 59,560 L settled (with T-069)
- [ ] Validated by: the Nook rows of the film check on a lap build

## Log

- 2026-12-18: opened by the coordinator from T-066's hand-over
- 2026-12-19: ready. 19 Dec placement audit does NOT confirm the 23 m at the Nook - the lane mouth reads -4 m corrected in the 2023 onboard, so the alignment is right there within reading error (7 m). Re-examine what the 23 m rested on before any change
