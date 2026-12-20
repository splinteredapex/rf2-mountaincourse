# 0.40.2: fix-only rebuild of 0.40.1 (Braddan Bridge's wall, hedge tops off the edge line, bank seams)

Built 19 Dec 2026 (04:34 to 05:32) from `staging-0.40` at `08593a5`. **Not exported, not installed:** ModDev still
holds 0.39.1. Nothing here has been seen in the game. It is 0.40.1 (`docs/changes/CHANGES_v0.40.1.md`; 0.40.0's notes
hold Chris's 33 points) plus two fixes that the review of 0.40.0 asked for. The road, its paint and the collision
settings are unchanged.

## What changed since 0.40.1

- **Braddan Bridge, "Wall sticking out at jubilee oak"** (T-093): the wall still on tarmac in 0.40.0 (98 vertices at
  2,654-2,657 m, up to 1.2 m high) was the bridge's **left** parapet. It stood in a 7 m side-road mouth that should not
  exist: the map's "TT Access Road" passes **under** the course there (the course's way is a bridge, layer 1; the access
  road layer 0 with a 3.35 m height limit), and the side-road rule had opened a mouth for it on each side (2,656 L,
  2,662 R) and drawn 766 m of road at the course's level with rule walls beside it. Both mouths and the ribbon are
  gone; the kerb, footway and verge run on; the pale wall block between the air fences on the right (the review's "lone
  pier") went with it. SEEN 2023 onboard 77.3-78.7 s (left: an unbroken railing on the parapet, no opening) and 2022 car
  film 199.6-202.0 s (right: barriers to the parapet's end pier, no road). ESTIMATED: that the access road is the old
  railway line. Switch `scenery.braddan_access_road_under` (false = the two mouths, as 0.40.1).
- **Hedge tops kept off the edge line** (T-091, review finding 2): in 0.40.0 the bushes of hedges round 3 leaned
  0.16-0.27 m over the carriageway's edge line on roads under 7.5 m wide (9,594 R, 22,041, 24,756, 32,704-34,324 R). Now
  no hedge vertex stands more than 0.1 m inside the line there; hedges with room in front do not move. Switch
  `scenery.hedges_r4.edge_keep` (false = 0.40.1's lean).
- **The level seam on sod banks** (T-091; the Nook lane at 59,580 L): the top of a bank's steep lower face was a ring
  level to 5 %, a ruled line where rock, stone or bare earth meets the turf. Now ragged, with the face's own plants over
  the seam and the earth fading into the turf. ESTIMATED: every size. Switch `scenery.hedges_r4.bank_seam` (false =
  0.40.1's level ring).
- **Checks that read better** (tools only): the film check takes a leaning hedge's foot from the lowest 0.8 m of its
  face, so Kerrowmoar's 2.6-2.7 m hedge is no longer read as 1.3-1.4 m; `pad_on_road.py` measures against the drawn
  road, so a kerb on a junction's tarmac beyond a pulled-in edge (2,644 R) is not listed as on the carriageway;
  `walls_on_pad.py` prints the side; both read section builds.

## Checks

All run on the lap; logs `out/logs/build_v0.40.2/`. "Same" means the log is identical to 0.40.1's line for line.

| Check | 0.40.1 | 0.40.2 |
| --- | --- | --- |
| Tests | 675 | 686 at the build's commit |
| Worst view, Full (2,250 m) | 1,033,079 triangles / 728 objects | 1,031,127 / 726 |
| Leaf cost (`alpha_cost.py`) at 2,000 / 2,250 m | 10.25 / 9.96 | **11.30 / 12.12 (worse: see Known faults)** |
| Leaf cost at 13,500 / 13,850 / 59,700 m | 14.46 / 12.97 / 17.37 | 14.50 / 12.97 / 17.53 |
| Textures | 651 DDS, 2,090.3 MB | same |
| Collision solids | 221,000 triangles, 595 objects, 0 without outline | 220,569, 595, 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Edges on tarmac (`walls_on_pad.py`) | 126 objects | 116; none between 2,300 and 3,000 m (0.40.1: 98 vertices at 2,654-2,657) |
| Hedge objects on tarmac | 23 | 15, all on mouth tarmac at the course's edge (T-099), plus Governor's (T-098) |
| Kerbs and pads on the road (`pad_on_road.py`) | 5 | 4 (the kerb at 2,644 R is no longer counted) |
| Barrier feet, sign levels, lone piers, marker posts, release | | same (lone piers still 2 of 286; 8 single speed signs) |
| Wire fence runs | L 98 runs, 10,444 m | L 97 runs, 10,450 m; R same |
| Pop-in walk | 1,717 triangles p95 | 1,732; nearest switch-in 150 m, same |
| Film check, like for like | 97.22 % | 97.22 %, fixed 0, regressed 0; height misses 16 -> 13 station-sides; hedge heights within range 96.7 -> 96.8 % |

SEEN in lap renders (`work/review_v0.40.0/p2/`, private): Braddan Bridge clean on both sides at 2,650; hedges at
9,594, 33,300 and 34,106 clear of the edge line; the bank at 14,900 with growth over its rock face. At 59,610 the
growth hung on the Nook lane's bank reads as dark flat clumps on a smooth green slope: not clearly better than the
ruled line it replaces. ESTIMATED until driven (switch `hedges_r4.bank_seam`).

## Known faults

- **Do not export this build: 0.40.3 replaces it.** With the access road's ribbon gone at Braddan the woods were planted
  over its line, and the leaf cost in the lap's slowest stretch (2.0-2.5 km, 99 fps 1 % low on the 0.39.1 drive against
  a floor of 110) rose by 10 % at 2,000 m and 22 % at 2,250 m. 0.40.3 keeps the road's line clear
  (`scenery.dropped_road_keep_clear`), which gives back 0.40.1's figures on a section build (10.13 / 9.93).
- As 0.40.1's list, less Braddan's wall and the hedge tops. Still open: hedges read as hard faceted masses close up (the
  bush form itself, T-091 part 1, after Chris's drive); the straight-edged panels in tree crowns at 2.2-2.3 km are the
  shadows of neighbouring trees' shade sheets (T-092: cause found, no fix merged; test in the game with Shadows on Low);
  the white railing on Braddan Bridge's left parapet is not drawn (T-097, in 0.40.3); hedge on the roundabout's tarmac
  at Governor's Bridge (T-098, in 0.40.3); hedges on mouth tarmac at the course's edge at 15 places (T-099).

## To check in the game

As 0.40.0's list of seven and 0.40.1's two, and:
10. Braddan Bridge: no wall standing out on the left over the bridge, no pale block between the air fences on the
    right, no side road leaving at the course's level.
11. Kerrowmoar and Greeba (32.7-34.3 km, 9.6 km): hedge leaves clear of the car's line at the road's edge.
12. The Nook lane's left bank (59,580-59,700): no ruled line along the bank; say if the plants over the seam read as
    flat cards.
13. Braddan once with Shadows on Low: do the "slats" in the tree crowns go?
