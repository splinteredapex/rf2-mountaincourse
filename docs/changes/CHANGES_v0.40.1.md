# 0.40.1: fix-only rebuild of 0.40.0 (the filling station, the Crosby's red tree)

Built 19 Dec 2026 (03:32 to 04:28) from `staging-0.40` at `f3515f4`. **Not exported, not installed:** ModDev still
holds 0.39.1. Nothing here has been seen in the game. This is the build to export: it is 0.40.0
(`docs/changes/CHANGES_v0.40.0.md`: Chris's 33 points from the drive of 0.39.1) plus the fixes below, which came from
the lap renders of 0.40.0 and its review (`docs/reviews/review-v0.40.0.md`). The road, its paint and the collision
settings are unchanged.

## What changed since 0.40.0

- **The filling station after Parliament Square** (Chris: "Petrol station after parliament square needs improving"):
  in 0.40.0, as in 0.39.1, the canopy stood on grass, end-on to the road, and the SPAR fascia hung clear of any shop.
  Now the forecourt is paved from the kerb to the shop (38,205-38,246 m R, 32 m deep), the canopy's long side with its
  red band faces the road, and the SPAR fascia sits on a white shop front with dark glazing at the back of the
  forecourt. SEEN 2023 onboard 778.3-779.3 s. ESTIMATED: the paved area's extent, the shop front's sizes. Behind
  `scenery.ramsey_fuel_r2` as before (false = 0.39.1's plain canopy on grass); within it `model_opts.along_road` on the
  landmark and `kiosk_front` on the brand (false = 0.40.0's).
- **The Crosby's red tree** (review point 5): the red-leaved tree in the beer garden (7,688 m R) was drawn green,
  because a species that stands out is swapped for a common one where no film row on that side names it. A tree placed
  by a landmark that names its species now keeps it. SEEN 2022 car film 502.1-503.9 s. Switch
  `scenery.tree_kinds.landmark_species_kept` (false = swapped, as 0.40.0).
- **Switch comments corrected** (review section 6): `hedges_r3` (for 0.39.1's hedge collision also set
  `collision.hedge_leaf_inset_m` and `hedge_leaf_tol_m` to 0), `stable_woods` (false = the old method, not 0.39.1's woods
  tree for tree).
- **Left out of 0.40.0's notes, in both builds:** raised black-and-white kerbs at Signpost Corner (58,855-58,928 m R) and
  Parliament Square (38,088-38,205 m R, 38,103-38,135 m L), T-061, switch `scenery.junction_bw_kerbs`.

## Checks

All run on this build and compared with 0.40.0's (`out/logs/build_v0.40.1/` against `out/logs/build_v0.40.0/final/`).

- Tests: **675 passed**, 2 skipped.
- **Identical to 0.40.0, line for line:** footway on the carriageway (5 objects), edges on tarmac (126), feet on pads (90),
  speed-sign levels, the pop-in walk, lone piers (2 of 286) and gates (54), Mountain marker posts, Mountain fence runs,
  alpha cover at the five places, the release check (not for a public release, as every build).
- Film check: 97.22 % to 97.22 %, 0 cells fixed, 0 lost; buildings 88.3 %; runs of 30 m or more not agreeing 21.
- Worst 180-degree view, full detail: 1,033,079 triangles, 728 objects at 2,250 m (the same). Textures 2,090.3 MB in 651
  files. Collision solids 221,000 triangles in 595 objects, none without an outline. AI lap 18:46.8. Landmarks placed 178
  (the forecourt's ground is the new one); one landmark tree kept its species.
- Film coverage: as 0.40.0 (left 82.2 % film, 11.5 % open on film, 3.3 % map; right 78.4, 17.1, 2.8; no bare run over
  100 m).
- SEEN in lap renders (`work/review_v0.40.0/p1/sheet.jpg`, private): at 38,195 and 38,212 the paved forecourt, the red
  band facing the road, SPAR over the glazed front, the pole sign at the approach corner; at 7,650 the red-leaved tree in
  front of the Crosby's brick stack.

## Known faults

As 0.40.0's list, less the filling station and the red tree. From the review, now tasks: hedges still read as faceted
masses on the narrow roads and their tops lean 0.16-0.27 m over the edge line (T-091); straight-edged panels left in
tree crowns at 2.2-2.3 km (T-092); Braddan's wall part gone (T-093); the school's long range too bright, the Black
Dub's sheeted building, a stone stub at the Crosby's corner, a pier at 38,859 L (T-094); 8 speed signs single (T-095);
walls drawn 5-10 m back from where the films have them in about 20 cells (T-090).

## To check in the game

As 0.40.0's list of seven, and:
8. The filling station on the right after Parliament Square: a paved forecourt, the red band facing the road, SPAR
   over a glazed shop front, the pole sign at the approach corner.
9. The Crosby: a red-leaved tree in the garden in front of the brick stack.
