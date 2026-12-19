---
id: T-075
title: 'Road signs: level and paired, Highway Code variants, the Mountain''s signs'
lane: objects
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: road-signs
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, drive of 0.39.1 (18 Dec), five points on road signs: (1) the 40 mph signs at Union Mills stand at different heights; (2) the 50 mph signs at the start of Cronk-y-Voddy are not level; (3) some speed limit signs stand alone, where typically they stand on both sides of the road; (4) the bend sign before Greeba does not match the Highway Code's variant; (5) the signs over the Mountain (one way signs and others) look placed at random: review them. One element: every sign's height, pairing, face and place, against the films.

## Start from

- `pipeline/signs.py`, `sign_*.py`, `config/signs.yaml`; `docs/direction-sign-audit.md`; T-017 (seven unread direction signs)
- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each
- Sign faces drawn by us to the Highway Code's published designs (Crown copyright under the Open Government Licence: credit it); the Isle of Man's own variants where the films show them
- On the Mountain the one-way signs are race-period signs: check each against the 2023 and 2025 films, per side

## Acceptance

- [ ] Speed limit signs paired where the films show a pair; each pair level and at one height
- [ ] Warning signs use the right variant (the Greeba bend sign checked against the film)
- [ ] The Mountain's signs each traced to a film frame, or removed
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-18: claimed by road-signs (Opus agent)
- 2026-12-18: handed over by road-signs (branch `road-signs`). Causes and fixes in `docs/road-signs-t075.md`: speed pairs share one lower edge (`pair_level`; Union Mills 0.69 m and Cronk-y-Voddy 0.71 m apart before, 0.00 after on section builds); four partners added from the films and two yellow boards (`data/sign_audit_t075.csv`); UK bend and double-bend glyphs (`warning_glyphs: uk`, Greeba checked against video_car2022 570.0 s); the Mountain's one-way-system signs traced to 2023 frames and covered as on the 2022 open-roads film (`race_period_signs: mode covered`), 41,045 R face corrected. All ON. Not lap-built, not driven
- 2026-12-18: merged. Merged into grip-and-events (18 Dec, d564216) after review of the diff and the sheets (work/road_signs_t075). Tests pass after the merge. Not yet in a lap build - run tools/sign_level_check.py on it. Default taken while Chris is away - race_period_signs mode covered (card waiting). Left for later - the 600 yds plate at 50,044 L, the sign on the right at 2023 1037.1 s, the no-cycling disc at 39,445 R.
- 2026-12-19: checked. 0.40.0 - sign_level_check 23 pairs, 22 level to 0.00 m, one 0.22 m on a steep verge; 12 race-period signs covered
