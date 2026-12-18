# 0.37.0: junctions, trees, the Mountain's views, and vertex colour

Built 18 Dec 2026 (01:26 to 02:39) from `staging-0.37` at `09b6db2`. **Not exported, not installed: 0.36.0 is still in ModDev.**
Nothing here has been seen in the game. Every item has a switch in `config/` that restores 0.36.0.

## Junctions (Chris, 17 Dec: "feel like junctions, not race-track corners")
- **Ballacraine** (T-009): both side roads open and level (St Johns Road fell 0.54 m in 60 m, Curragh Road 1.26 m), kerbs,
  signals on every approach, the course stop line moved 12,213 to 12,228 m. `docs/junctions/ballacraine.md`.
- **Quarterbridge** (T-033): Peel Road and New Castletown Road as real arms with kerbs, footways, give-way lines and the
  pelican crossing; the second disc moved to 1,993.5 m, 4.0 m left, where the aerial, the 2023 onboard and the map put it.
- **Braddan Bridge** (T-034): Braddan Road open and climbing to the right behind its retaining wall (height ESTIMATED), a
  splitter island with bollards, a paved ring north of the Jubilee Oak. **Kirk Braddan:** the disc moved 2,813 to 2,776.5 m
  and the give-way line 2,786 to 2,770 m (2022 film, map). `docs/junctions/quarterbridge.md`, `braddan.md`.
- One switch: `scenery.junction_layouts`. The race barriers across the side-road mouths are kept and hide part of this.

## Beside the road
- **Trees by film run** (T-015, `scenery.tree_kinds`, `settings.tree_form_v3`): 1,057 runs per side say what kind of tree
  stands where; crowns reach down to the bank, no bare grey stems; striking species only where a film names them.
- **Six faults from the 17 Dec drive** (T-042): Kirk Michael beacons are globes; BUS STOP reads to the driver (2022 film);
  Glen Vine's left signal pole has its head; the Kennaa cottages as the film shows them, no porch on the footway (4 such
  porches gone lap-wide); plants no longer grow through race boards (224 places and 683 m in 0.36.0, 23 places and 26 m now).
  The "Kestrel Insuraurance" sign is not a model fault: the seam between two screens crossed it in the still.

## The Mountain (T-029, T-039)
- The moor's colour from the measured satellite pattern beyond 40 m (`moor_measured`), the open moor's ground back on the
  shader that draws it (`moor_ground_legacy`), a bluer sea with haze (`horizon.far_land.sea_blue`).
- Moor plants drawn to 400-460 m with a jittered edge: the nearest switch-in ahead goes from 48 m to 311 m.
- Not yet: landmarks on the skyline and the sea in view from the road (T-052).

## Vertex colour (T-053): the largest change to the look, and ESTIMATED
- SEEN: in 0.36.0 the game drew no vertex colour on any of the 51 IBL scenery materials: one green for every field, one
  grey for every lamp post, pale houses. We wrote `VERTEXCOLOR "@Null"`; the game expects a mode.
- 0.37.0 writes `AlbedoMultiply` on 48 materials (`pbr.scenery.vertex_colour_mode`; `"@Null"` restores 0.36.0). About 80 %
  sure it works. If it does: houses in their colours, field parcels of different greens, darker wall feet, and the scenery
  perhaps 10 to 25 % darker. Two-minute test before exporting: `docs/pbr-materials.md`.

## Frame rate (estimates from the build, not a run)
- Worst view (Full) **1,315,154 triangles, 874 objects** at 2,000 m (0.36.0: 1,410,714 / 884 at 2,250 m; budget
  1,500,000 / 1,200). 12 % of the triangle budget is left there (6 %).
- Cut-out leaf area in view (`tools/alpha_cost.py`, screens): 13,850 m **12.96** (0.36.0: 21.50); 13,500 m 15.87;
  2,250 m 10.72 (11.14); 2,000 m 9.65. The 13-14 km dip was the worst 500 m of the 17 Dec run (93 fps).
- Textures 2,064 MB, 643 files (2,084 MB, 653).

## Checks
- Tests 457 passed. Pre-flight: 0 problems. AI lap 18:44.0 (unchanged).
- Film check: edges 97.3 %, buildings 88.4 %, runs of 30 m or more not agreeing 20, 0 unclassified. Like for like with
  0.35.1: 97.37 to 97.33 %, 4 fixed, 9 regressed. Six of the nine were there in 0.36.0. The three new ones are places a
  junction or film fix moved an edge on purpose: 2,620 R (Braddan Road's wall, now behind the footway), 11,200 L (Kennaa:
  white wall where the survey row says hedge), 12,240 L (Ballacraine). Their survey rows need correcting (review).
- Heights within the film's class: 96.1 % of 8,820.
- Film coverage: left 82.6 % film, 11.0 % open on film, 3.3 % map; right 82.9, 11.9, 2.8. No bare run over 100 m.
- Road clearance: 3 overlaps of 0.10 m, all yellow barriers (17,422 and 17,427 L, 28,991 L), as 0.36.0.
- Release check: not for a public release (partner boards), as every build.

## To check in the game
1. **Vertex colour first:** house colours at Kirk Michael and Ramsey, field greens at Glen Vine, teal lamp posts in Ramsey.
   Too dark or wrong: say so; `AlbedoOverlay` and `"@Null"` are the fallbacks.
2. Frame rate at 2.0-2.5 km and 13-14 km.
3. Ballacraine, Quarterbridge, Braddan Bridge, Kirk Braddan: do they feel like the junctions?
4. Trees: Braddan, Union Mills, Glen Helen, Ramsey to the Gooseneck. Flashing (T-038): set shadows to Low where it shows.
5. The Mountain from the Bungalow to Kate's: colour of the moor, moor plants popping in, the sea.
6. Kirk Michael beacons 22,944 m; Crosby bus stop 7,555 L; Glen Vine signal 5,969 L; Kennaa 11,200 L; boards after
   Sarah's Cottage 15,820-15,865 L.
