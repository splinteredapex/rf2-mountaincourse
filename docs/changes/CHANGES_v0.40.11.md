# 0.40.11: patch on 0.40.10 (hedge skyline, Governor's paint, eight mouths, corner planting)

Built 19 Dec 2026 (16:14 to 17:16, checks and renders to 17:25) from `staging-0.40` at `4da1e10`. **Not exported, not
installed:** ModDev still holds 0.39.1. Nothing here has been seen in the game. It is 0.40.10
(`docs/changes/CHANGES_v0.40.10.md`) plus the four changes below, each behind its own switches. The road's line,
heights, width, camber and surface are unchanged; the only new paint is Governor's, with its reason in
`docs/windows-findings.md` (19 Dec, T-071 third part). It does **not** hold the hedge faces or the far land (merged
16:53 and 17:12): those are built as 0.40.12. It still has 0.40.10's fault at Milntown (Glen Auldyn Road's mouth).

## What changed since 0.40.10

- **Hedge skyline** (T-091 third part; Chris: hedges "too blocky and underdeveloped"): uncut hedge tops rise and fall
  as rounded bushes; the far side merged into the same pass; six raised banks' feet restored; the bank showing through
  at 18,500 R reduced. Switches `scenery.hedges_r4.skyline`, `foot_ground`, `foot_clear` (false = 0.40.8).
- **Governor's paint** (T-071 third part; Chris: "Draw both"): the white nose between the hairpin's legs and the A18's
  give-way line on the course's tarmac; the map's ring pieces no longer laid as ribbons under the ring. Switches
  `markings.governors_nose`, `markings.governors_a18_give_way` (`config/track.yaml`), `owns_ring_lines`
  (`data/junction_layouts.yaml`).
- **Eight mouths** (T-010 slice 2; Chris: "Race week, done properly"): Laurel Bank lane, Ballacraine's hedge, Ballaugh's
  wall stub, Kirk Michael 21,934 R, Ramsey 37,655 R, the phone box, the lone pier at 19,995 L, Signpost's fence and
  bank. Switch `scenery.mouths_t010_2` (false = 0.40.10).
- **Corner planting** (T-102): Governor's island cleared of a lone hedge-bank end and of the padding sleeve that read
  as a "blue board on end", a blue padded block set past the pillar; five clipped conifers at Cronk-ny-Mona; every
  clipped garden shrub rounded (40 triangles, was 18). Switch `scenery.corner_planting_t102` (false = 0.40.10).

## Checks against 0.40.10 (`tools/build_compare.py`; logs `out/logs/build_v0.40.11/`)

| | 0.40.10 | 0.40.11 |
| --- | --- | --- |
| Worst view (2,000 m), triangles / objects | 1,029,531 / 734 | 1,030,439 / 734 |
| Textures | 651 DDS, 2,090.3 MB | the same |
| Scenery objects | 12,686 | 12,691 |
| Hedge triangles, lap (near / far) | 490,736 / 128,188 | 476,372 / 128,188 |
| Collision, triangles / objects / without outline | 220,740 / 620 / 0 | 221,096 / 620 / 0 |
| AI lap | 18:46.8 | 18:46.8 |
| Leaf overdraw at 2,000 / 2,250 / 13,500 / 13,850 / 59,700 m (screens) | 10.66 / 9.70 / 14.27 / 12.98 / 17.38 | 10.66 / 9.70 / 14.50 / 13.03 / 17.38 |
| Edges standing on side-road tarmac, objects | 69 | 65 (0 new, 4 gone) |
| Piers / film piers / not joined to a wall | 287 / 24 / 2 | 284 / 24 / 1 (28,706 R) |
| Speed-sign pairs not level | 0 | 0 |
| Film check, all 12,150 station-sides | 97.15 % | 97.19 % (4 fixed, 0 left agree) |
| Film check, height misses / runs of 30 m not agreeing | 22 / 22 | 24 / 22 |
| Pop-in, triangles switching in (p95) | 1,489 | 1,592 |

**A correction to 0.40.10's figure:** its CHANGES said the film check rose from 97.16 % to 97.31 %. The 97.31 was the
like-for-like figure, of the 11,006 station-sides whose film row did not move; over all 12,150 the lap was 97.15 %
(0.40.9: 97.16 %). The comparison tool read the wrong line whenever film rows moved; from 0.40.12 it prints both.

**The marked lines, each traced:**

- **Piers 287 to 284:** the lone pier at 19,995 L is gone, as meant. The other two are not listed one by one by
  the check (it names only piers not joined to a wall); ESTIMATED: piers at the cleared mouths, whose slice sets `piers: false`.
- **Height misses 22 to 24:** three hedge-bank cells now stand 0.6 m over the film's height where a skyline bush
  crests (3,280 L, 30,080 R, 60,010 R); 1,820 L came back inside. The film gives one height per row; a rising and
  falling top will cross it. Not a fault; hedge heights stay as surveyed on average.
- **Leaf overdraw at 13,500 m +0.23 screens** (inside the 0.3 limit): ESTIMATED cause, the opened Laurel Bank lane
  mouth shows the trees behind it.

**Proofs asked of this lap, all shown:** hedge triangles down 2.9 %; no `walls_on_pad` row at 21,934-21,940 R,
27,507-27,510 L, 37,655-37,665 R or under Governor's ring (59,842-59,853 L); no lone pier at 19,995 L; cells
13,430-13,450 L and 37,650 R agree with the films again; no pillar, bale or furniture row 3-5 m over the pad at
Governor's (`feet_on_pad`); leaf cost at 59,700 m 17.38 (limit 17.51). Not shown: cells 12,240 R and 58,920 R did
not change; 37,660 R went from "far" to "wrong" (the house's garden wall left with its mouth).

**Seen in renders** (`work/review_builds/v0.40.11/`, private): Governor's at 59,815 and 59,840: the white nose on the
tarmac, no lump behind the boards, no blue upright, a blue block beyond the pillar. Cronk-ny-Mona at 58,325: clipped
conifers behind the wall. 33,300: hedge tops rise and fall. 13,425: Laurel Bank's lane open.

**Open:** at 59,815 the two large shrubs on the left island still read as cut gems (larger than the garden shrubs
T-102 rounded); the pillar on Governor's island is drawn square. The hedge face is still a faceted mass (0.40.12
brightens it; bush shapes come after). Milntown's mouth (T-108, at work).

## What to check in the game (when a later build is exported)

Governor's: the nose and the A18's give-way line, the island without the lump. Hedges: the rising and falling tops,
anywhere from Ballacraine to Ramsey. The eight mouths, driving past: Laurel Bank lane, Ballaugh, Kirk Michael, Ramsey.
