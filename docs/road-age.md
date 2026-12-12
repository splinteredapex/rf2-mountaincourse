# Road age

Wear on the real road as it was in 2025 (Chris, 10 Dec: follow the real road; this replaces the 8 Dec rule
"apply realistic age, don't match the real road"). Where no dated source exists, realistic wear for a well-kept road.
Generator: `pipeline/road_age.py`. Settings: `road_age` in `config/track.yaml`. Every item with its
station: `build/lap/road_age_items.csv`. Textures: `road_age_textures()` in `pipeline/textures.py`, all
drawn by our code.

| Item | Where (all by rule, ESTIMATED) | Look |
| --- | --- | --- |
| Manhole covers | every 35-70 m through built-up stretches, every 300-700 m in the country; in a lane | square chequer or round in a square of newer tarmac |
| Valve / stop-tap covers | 30 % of covers, nearer the edge | small square |
| Gullies | both kerbs every 25-45 m through built-up stretches; about every 90-180 m on one side in the country; none across junction mouths | grate with slots across |
| Patches | 7 per km built-up, 3 in the country: wheel-track patches, utility trenches along one edge, trenches across a lane; half are old (barely darker) | saw-cut, darker chip tarmac |
| Seal | over-banding round 70 % of patches; sealed longitudinal joints off the centre line; meandering crack seals | glossy black bitumen |
| Braking rubber | every zone where the AI speed model slows by 30 km/h or more into a corner; from 20 % of the braking distance to the turn-in; 2-3 cars' lines, two wheels each, on the outside, darkest in the middle | alpha-tested streaks |

Braking zones come from the same speed model that sizes the bumps (corner grip from the radius, then
braking and acceleration limits), so each zone's length is the braking distance for that corner's radius
and approach speed.

Grip: everything here is visual only (`RoadAge_*` objects, no collision, draw 250 m, detail Medium and up).
Braking zones on otherwise plain road use the surface `tarmac_rubbered` (`config/surfaces.yaml`: Dry 1.02,
Wet 0.80). Covers and patches have no grip of their own.

Heights above the road (`lift_m`): patch 6 mm, seal and covers 7 mm, road paint 8 mm, rubber 10 mm
(rubber lies on the lines, as on a real road).

Check in the game: no flicker between patches, seal, paint and rubber at 50-150 m; the rubber reads as
rubber (not black paint) and does not reflect the sky; covers sit flush.
