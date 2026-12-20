# 0.36.0: the measured road, the stone walls and the bank faces

Built 17 Dec 2026 from `staging-0.36` with `grip-and-events` merged in. **Exported and installed in ModDev 17 Dec.
Driven by Chris the same evening; frame rate in `docs/windows-findings.md`, "0.36.0 full lap".**
Every item has a switch in `config/` that restores 0.35.1.

## The road (Chris's lap of 16 Dec, both ways; `docs/car-run-20261216.md`)
- **Crests and dips MEASURED** for the whole lap (`drives.shape`); 29 guessed ones at the same corners are gone
  (`elevation.measured_events`). One direction of the lap predicts the other's crests at r 0.84 (0.47 before).
- **29 short bumps, 6 to 38 mm, with their own measured shape** (`elevation.measured_bumps`). PROVISIONAL: two of the four
  marks set beforehand were missed and the method was adjusted afterwards; Chris chose to keep them on (17 Dec).
- **25 bends banked** as measured (`road.crossfall_bends`), 3 to 7.8 %, at the low end of the measurement; 33 more are held.
  The figure is reached at the apex only: the mean over each bend is about 64 % of it (review), so expect it to feel mild.
- Bend below Kate's Cottage (54,640 m) tighter, 199 to 143 m radius; Ginger Hall (32,549 m) a little wider, 61 to 77 m.
- Bumpy surface only where the road measured rough (6.6 km). Guide-only bumps, cambers and bumpy stretches are gone. The grip
  stretches are unchanged.
- Still ESTIMATED: width, the 2.5 % crown, the Ballaugh Bridge jump (from film), the bumpy surface's own height.

## Beside the road
- **Stone walls** (`scenery.stone_walls`): no ridge, no waves; nine kinds of top, stone by stone. 23.4 km of wall: 10.3 km
  from film runs (SEEN), 0.8 km from film notes, 12.3 km by rule (ESTIMATED).
- **Bank faces**: mossy rock on 1.4 km of bank and cutting (`rock_bank_face`), banks under trees in shade (6.6 km,
  `bank_canopy_shade`), hedges with lumps and hollows (`hedge_depth`), stone under growth only at the toe.
- **Far hedges** drawn as thin lines, not blocks (`horizon.hedge_lines`).
- **Race-day life off**: crowds, marshals, campsites, flags, parked cars, bunting and sheep. The race barriers stay,
  except those drawn with a marshal post (40,030 L, 47,910 L, 55,350 L), which went with the posts.

## Frame rate
- `fill_rate.card_hull` on: 9 to 12 % fewer cut-out leaf pixels in the six worst views, for 75,000 to 135,000 more triangles.
  The target is the 13-14 km dip (0.35.1: worst 500 m at 83).
- Worst view (Full) **1,410,714 triangles, 884 objects** at 2,250 m (0.35.1: 1,274,643 / 911; budget 1,500,000 / 1,200).
  Little room is left there: 6 %.
- Textures 2,084 MB, 653 files (2,205 MB, 673).

## Checks
- Tests 396 passed, 1 skipped. Pre-flight: 0 problems. AI lap 18:44.0.
- Film check: edges 97.4 %, buildings 88.4 % (88.6), runs of 30 m or more not agreeing 20 (20), 0 unclassified.
  Like for like with 0.35.1: 97.37 to 97.36 %, 4 fixed, 6 regressed. Three of the six are race-day rows now off
  (40,030, 47,910, 55,350 L); the others are 6,430 L, 34,410 R and 35,670 R.
- Heights within the film's class: 96.1 % of 8,825. Stone walls "read low" in the check
  (116 cells), but the mesh has them 0.9 to 1.6 m high: a fault in the check (review).
- Film coverage: left 82.6 % film, 11.0 % open on film, 3.3 % map; right 83.0, 11.9, 2.8. No bare run over 100 m.
- Road clearance: 3 overlaps of 0.10 m, all yellow barriers (17,422 and 17,427 L, 28,991 L).

## Review (`docs/reviews/review-v0.36.0.md`)
- Fit for a test drive, nothing blocks it. Its "bumps a quarter too large" was checked and does not stand: built against
  the whole road measured from the jolts, 0.94 (median). Known faults, not fixed here: Laurel Bank 13,720 L is a flat brown
  face; green boxes on the hillside ahead of 14,060; the Greeba wall starts as a square block at 9,856 L.

## To check in the game
1. Frame rate at 2,250 m (most triangles) and 13-14 km.
2. Bumps at 18,725, 42,065, 42,400 m and the Bungalow tram crossing (49,648 m): felt, not jumped.
3. Crests at Ballacrye, Black Dub (no jump now), Barregarrow and Rhencullen; the jump at Ballaugh Bridge.
4. Banking at Creg-ny-Baa, Windy Corner, Brandish and Hillberry; the bend below Kate's.
5. Wall tops: Greeba 9,852 L, Sarah's Cottage 15,600 L, Milntown 36,904 R, Kate's 54,446 R.
6. Mossy rock at Laurel Bank 13,560-14,280 L and Glen Helen 15,140-15,340 L.
