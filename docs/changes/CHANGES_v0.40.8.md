# 0.40.8: patch on 0.40.7 (the black-and-white kerbs raised and solid, ten side-road mouths cleared)

Built 19 Dec 2026 (12:35 to 13:33, checks and renders to 13:42) from `staging-0.40` at `25dc6f8`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.7
(`docs/changes/CHANGES_v0.40.7.md`) plus the two changes below, each behind its own switch. The road's line, heights,
width, camber and surface are unchanged. The road paint changed only as written in `docs/windows-findings.md`
("12:25", T-109): the kerb's black-and-white blocks moved off the tarmac onto the kerbstone. It does **not** hold the
second dressing slice, pavements part 3 or the objects moved off side roads: all three were merged after it started
and come in 0.40.9.

## What changed since 0.40.7

- **Black-and-white kerbs raised and solid** (T-109; Chris, 19 Dec: "Lots of the black and white kerbs show flat in our
  renderings but they're actually painted raised kerbs in real life" and "Make the raised kerbs solid at real height").
  Where the three films show a raised painted kerbstone the build now draws one, painted on its face and top, and the
  car collides with it: 5,838 m as the painted kerb of a pavement and 7,038 m as a lone kerbstone in front of a verge,
  wall or hedge (12,876 m; the films show 13,461 m, the other 583 m lies inside side-road mouths, where no stone is
  drawn). Heights 0.10-0.13 m, 0.15-0.17 m at the Gooseneck, Governor's island, Ballaugh Bridge and the Swan corner
  (SEEN, `docs/kerb-form.md`). Flat kerb paint on the road 14,581 m to 1,750 m. Dropped kerbs at 247 m, flush kerb left
  flat at 208 m, no paint at the 629 m the films show none. Switch `scenery.raised_kerbs_t109.enabled`
  (false = flat paint exactly as 0.40.7).
- **Walls, hedges and banks out of ten side-road mouths** (T-106): 13,432 L, 14,309 L, 12,247 R, 38,847 R, 30,885 L,
  30,896 L, 32,526 R, 52,421 L, 1,193 R and 58,324 L. Switch `scenery.mouths_clear_t106` (false = 0.40.7).

## Checks against 0.40.7 (`tools/build_compare.py`; logs `out/logs/build_v0.40.8/`)

| | 0.40.7 | 0.40.8 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,025,224 / 730 | 1,026,309 / 731 |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Scenery objects | 12,609 | 12,630 |
| Raised kerb skin, triangles over the lap / runs | none | 104,024 / 144 |
| Collision, triangles / objects / without outline | 218,581 / 613 / 0 | 218,091 / 613 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.26 / 9.92 / 14.50 / 12.97 / 17.52 | 10.26 / 9.92 / 14.28 / 12.98 / 17.52 |
| Edges standing on side-road tarmac, objects | 101 | 76 (0 new, 24 rows gone) |
| Piers / film piers / not joined to a wall | 279 / 23 / 1 | the same (19,995 L) |
| Film check, agreement | 97.19 % | 97.15 % (0 fixed, 5 left agree) |
| Film check, height misses / runs of 30 m not agreeing | 20 / 20 | 21 / 20 |
| Pavement, km of side | 25.4 | 25.4 |
| Film coverage of the edge, left / right | 82.2 % / 78.4 % film, no bare run over 100 m | the same |

**The marked lines, each traced:**

- **Five station-sides left "agree":**
  - 13,430 L, 13,440 L and 13,450 L: the hedge and ivy bank cleared from the mouth at 13,432 L (T-106). The film rows
    there read the bank each side of the opening; the cleared opening is about 27 m long on the lap (the bank object
    stood on the side road's tarmac from 13,440 to 13,462). SEEN in the render at 13,415: the side road now opens on the
    left and climbs away. To check against the films: whether the opening is that wide (T-010).
  - 12,240 R: the garden hedge now starts 7.3 m back, behind the cleared mouth at 12,247 R (T-106); the film row says
    hedge beside the white house. The same question: the opening's width.
  - 58,920 R, Signpost Corner: the film's fence (5.5 m back) is not built in this cell. 0.40.7 "agreed" only because the
    old raised kerb object counted as a fence at 0.0 m. A true gap the check now shows (edge lane).
- **Height misses 20 to 21:** the wall at 9,420 R reads 0.93 m (1.11 m in 0.40.7; the film says about 1.6 m). The check
  measures from the road-side foot, which is now the top of the kerbstone; the wall's top has not moved. The wall was
  already 0.5 m low (T-070).
- **Edges on tarmac 101 to 76:** every row at the ten places is gone except the map's building wall at 32,534 R
  (`Buildings_131_bld_wall`, unchanged; the white edge wall beside it is gone). None new.

**Seen in renders** (`work/review_builds/v0.40.8/`, private): Bray Hill 700, Kirk Michael 23,020, Ramsey 38,090 (both
sides, with the dropped kerb at the filling station), Signpost 58,860 and the Governor's dip 59,590: kerbstones standing
proud of the road in black and white blocks, the double yellows on the tarmac in front of them. The Gooseneck 40,905:
a lone row of blocks on the right. Mouths open at 13,415 L, 38,825 R and 32,520 R.

**Open:** the lone stone's top is only 0.05 m deep; the paint stops at each mouth instead of turning the corner; the
film-log kerb runs (35,700 L, 54,200 L, 46,950 R, 59,950-60,050) and Ballaugh's K052 are still flat (T-109, later
slice). At the Governor's dip some blocks on the right read plain grey between the black and white ones. A red phone
box stands at 32,722 R where the films show none (edge lane, from T-094's report).

## What to check in the game (when a later build is exported)

Clip the kerbs on purpose at the Gooseneck, Governor's and Parliament Square: they should lift the wheel like a real
0.10-0.17 m kerb, not launch the car. Say if any kerb is too harsh, or painted where the real one is plain. The ten
mouths: that each side road now opens where it should. fps at 2.0-2.5 km.
