---
id: T-059
title: 'Course ground beyond 13 km: a coarse fill, not the full ground'
lane: far
sections: [all]
priority: 1
status: checked
depends: []
owner:
branch: far-ground
needs_chris:
validated_by: the build's draw budget, then an fps run
updated: 2026-12-18
---

## Objective

Bring the busiest view back inside the triangle budget without giving up the 40 km far view. In 0.38.0 the far clip
plane went from 13 km to 40 km (T-052) and the course's own ground, which has no draw distance, is now drawn 13 to 40 km
away as well: +185,008 triangles and about +160 objects at Quarterbridge (2,000 m: 1,517,366 against 1,500,000),
+207,000 at Ramsey (SEEN: `draw_budget.csv` of 0.37.0 and 0.38.0, kind Terrain).

## Start from

- `pipeline/rf2_files.py`: ground instances are written with no LODIn / LODOut; `draw_budget` counts Terrain to the far clip
- `pipeline/horizon.py` `near_cover`: the far land has a hole where the course ground is (1.2-1.5 km each side of the road),
  so simply cutting the ground at 13 km would show the sea sheet through a strip 2.5-3 km wide
- The plan: a coarse fill of that hole (far-land cells, far-land material, sunk like the rest), drawn only from about
  13 km (LODIn), and the Terrain pieces given LODOut at the same distance. ESTIMATED: about 15,000 triangles for the lap
- Check that LODOut on a ground piece (CollTarget and HATTarget) is safe: the car is never on ground 13 km away, and
  collidable walls have carried LODOut in driven builds; say what is SEEN and what is ESTIMATED
- Fallback already there: `far_view.enabled: false` (13 km clip, layout files only)
- `docs/far-view.md`, `docs/performance.md`, `docs/changes/CHANGES_v0.38.0.md`

## Acceptance

- [ ] Worst view (Full) back to within 30,000 triangles of 0.37.0's 1,315,154 with `far_view` on; Ramsey likewise
- [ ] Far renders from Windy Corner, Creg-ny-Baa and Bray Hill: no hole, no sea showing through, no visible step at 13 km
- [ ] A switch restores 0.38.0's behaviour; the budget count follows what the scene file does
- [ ] Validated by: the build's draw budget, then an fps run

## Log

- 2026-12-18: opened by the coordinator from the 0.38.0 build (over budget at 2,000 m, Full detail)
- 2026-12-18: claimed by far-ground agent
- 2026-12-18: review of 0.38.0: all 494 Terrain instances are CollTarget=False HATTarget=False, so LODOut cannot touch collision. The cost that matters is objects: 874 -> 1,042 at 2,000 m (+19 %), an ESTIMATED 0.5-2 ms a frame on the rig's CPU. Acceptance tightened: within 30,000 triangles and 30 objects of 0.37.0. From the Mountain no ground piece lies 13-40 km away. Sent to the session.
- 2026-12-18: first version (ground cut at 13 km, 20 fill pieces from 13 km) NOT merged. Its Finding 2, then proved against three stills of the 17 Dec drive: the game draws ground only to 3,000 m from the piece's centre (the GMT's own range), so the 13 km cut would add up to 1.3 M triangles and 857 objects to what the game draws. The budget count was wrong, not the build. Reworked by the same session: ground left at 3,000 m, the fill below the near ground everywhere and drawn at every distance, inside the far-land tiles if possible, `far_view.ground_fill`; draw_budget counts what the game draws. Objective now: no sea through the course corridor from anywhere, at about zero cost.
- 2026-12-18: merged. 18 Dec, coordinator. Reworked version merged (far-ground a0516b7 + guard). Ground, road and verges drawn as before (the game's 3,000 m). The hole under the course ground is filled inside the 55 Horizon tiles, 12,236 triangles, 0 new objects, every node under the lowest near ground within 210 m less 6 m, never under 0.3 m ASL (334 coast nodes held there). Switch far_view.ground_fill. draw_budget now counts ground as the game draws it, old rule kept alongside. True worst views, Full, one counter. 0.37.0 983,273 / 680. 0.38.0 995,742 / 710. With the fill 1,000,186 / 710, all at 2,000 m. Sheets reviewed, work/far_ground_t059/v2/renders. The three 17 Dec stills' blue strips are land with the fill on. 12 poke-through places, the fill never over near ground. Only near changes are fill where sea showed (hairline cracks at Ramsey 6-170 m, Kate's from 223 m). ESTIMATED. depth format and the 6 m margin, the shade step at 3 km. To check in 0.39.0 and on the drive. no blue strips from the Mountain, no flicker in valleys 2-5 km off or on the coasts, the 3 km step. 538 tests pass.
- 2026-12-18: checked. 18 Dec, coordinator. In builds 0.39.0 and 0.39.1 (not exported). Checks pass, see docs/changes/CHANGES_v0.39.0.md, CHANGES_v0.39.1.md and docs/reviews/review-v0.39.0.md. Not seen in the game.
- 2026-12-18: checked. Chris, card after his drive of 0.39.1, 18 Dec - he did NOT tick 'no blue strips from the Mountain', so not confirmed either way. Look for them in the stills of the drive (out/capture/drive_20261218_2056_20261218_2056, 40-55 km) with T-078.
