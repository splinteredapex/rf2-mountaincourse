---
id: T-085
title: 'Creg-ny-Baa: the walls in front, the back-road junction, the building before it on the left'
lane: edge
sections: [4C]
priority: 2
status: checked
depends: []
owner:
branch: creg-ny-baa
needs_chris:
validated_by: Chris's drive
updated: 2026-12-19
---

## Objective

Chris, drive of 0.39.1 (18 Dec): "Reviews stone walls in front of Creg My Baa, the creg ny baa backroad junction and the other building showing in the left hand side just before the creg".

## Start from

- Films at about 55.0-55.6 km (2023, 2025, 2022 car); `docs/landmarks/` for the Creg; hand-set race-day rows there must survive (`docs/handoff.md` hazards)
- The stills of the drive: `out/capture/drive_20261218_2056_20261218_2056` (1,118 stills, private) with `out/rf2_state_20261218_2056.csv` for the station of each
- The building is in the objects lane: say what it needs if it is more than its walls

## Acceptance

- [ ] Renders beside the film frames: the walls in front of the pub, the back road's mouth, the building on the left
- [ ] Validated by: Chris's drive

## Log

- 2026-12-18: opened by the coordinator from Chris's drive of 0.39.1 (`docs/windows-findings.md`, 18 Dec, evening)
- 2026-12-19: claimed by creg-ny-baa (Opus agent)
- 2026-12-19: merged. merged (creg-ny-baa 112a459; not yet in a lap build). Three switches on, all off = 0.39.1 byte-identical. creg_pub_front drops map walls 908204540/541 (mapped_barriers_as now takes a switch), opens the edge and lays forecourt tarmac. creg_back_road_layout draws the B12 layout with a kerbless mouth, a 185 m2 apron, a low corner wall from map 55,406 after the kept gravel track mouth, a stop line at 10.5 m and a centre line. creg_race_box_stand puts the race box, stepped stand and slate back range on their mapped footprints and retires the cabin and the white rule house. Section checks pad_on_road, walls_on_pad and lone_piers all 0. Worst view 168 to 165 objects, 160,861 to 159,761 tris. 2022 car film frames sit 10-20 m beyond their labels here, 2023 about 40 m later still, so the survey rows are 20-40 m late. Open - the STOP word, round sign, planters and benches, the outline kerb the generator adds, barrier feet up to +0.23 m on the pad, the scaffold stand over the track mouth
- 2026-12-19: checked. 0.40.0 - renders at 55,380 and 55,420 show the open forecourt, the race box and the stepped stand; pad_on_road lip at 55,428 gone
