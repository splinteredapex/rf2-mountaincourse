# Road signs: level pairs, Highway Code bends, the Mountain's race-period signs (T-075)

Chris's drive of 0.39.1 (18 Dec 2026) found five faults with the road signs. Each was treated as a lap-wide fault:
the rule was fixed and every sign of that kind was checked.
Films: `video_2023` (TT 2023 race lap), `video_car2022` (open roads, April 2022). Frame times are in seconds.
SEEN means read on a film frame. ESTIMATED means set by a rule or a guess.

## The five faults and their causes

| # | Chris said | Cause | Fix |
| --- | --- | --- | --- |
| 1 | "40mph signs are different heights at union mills" | Each sign took its lower edge from its own side: 2.1 m over a footway, 1.5 m on a verge, above its own ground. At Union Mills (4,496 m) the left 40 is on a footway and the right is on a verge, so the plates were 0.69 m apart | `pair_level`: the two signs of a pair share one lower-edge height (below) |
| 2 | "Unlevel 50 mph signs at start of cronk y voddy" | The same rule. Cronk-y-Voddy (16,557 m): right on a verge, left on a footway, 0.71 m apart | The same |
| 3 | "Some isolated speed limit signs" | The 14 Dec reverse check (`data/sign_audit.csv`, verdict `add`) added only the side the 2023 film was read on | The partner added where a film shows it (four places, `data/sign_audit_t075.csv`); the rest are single in the films (table) |
| 4 | "Windy road sign before Greeba doesn't accurately match the highway code variant" | Our bend glyphs (TSRGD diagrams 512 and 513) were a continental wavy line with an arrowhead. The UK sign is a stepped line with no arrowhead | New UK glyphs for `bend_*` and `double_bend_*` (`warning_glyphs: uk`) |
| 5 | "Review road signage over mountain: one way signs etc seemingly placed at random" | The one-way-system signs are real (each traced to a 2023 frame below), but they are **race-period signs**: on the open-roads film of April 2022 they are bagged or sheeted. Uncovered, outside race week, they look random. One (41,045 R) also had the wrong face | `race_period_signs: mode covered` (bags and sheets as in 2022); 41,045 R redrawn as the turn-left disc with a "One way" plate |

## Switches (all ON; `config/signs.yaml`)

| Switch | ON does | `false` / other value restores |
| --- | --- | --- |
| `pair_level.enabled` | The two signs of a speed pair (same limit, opposite sides, within `max_gap_m` 15 m) share one lower-edge height: the higher of the two sides' standard heights, measured from the road edge, and never lower than a side's own standard over its own ground | `false`: each sign at its own height over its own ground (0.39.1) |
| `warning_glyphs: uk` | Bend and double-bend warnings drawn as TSRGD 512 and 513 (stepped, no arrowhead) | `""`: the 0.39.1 glyphs |
| `sign_audit.overlay.enabled` | Reads `data/sign_audit_t075.csv`: rows with `replaces` swap an audit row, others are added | `false`: `data/sign_audit.csv` only |
| `race_period_signs.mode` | `covered`: the listed signs are bagged (white) or sheeted (black, white label) as in video_car2022 | `shown`: uncovered, as in race week (0.39.1); `off`: removed |

`pair_level.max_raise_m` (1.0 m from 0.40.10; 0.8 m before, which left Crosby's and Ballacraine's pairs unlevel) bounds the lift: past it each side keeps its own height and the build counts it
(`speed_pairs_not_level_steep`; none on the sections built).

## The level rule

For a pair, the edge height of each side is taken on the road surface 0.2 m inside the road edge. The shared lower edge
is `max(edge_z + h)` over both sides, where `h` is the higher of the two sides' standard heights (2.1 m footway,
1.5 m verge), and is raised further if a side's ground would leave that sign below its own standard. On a level
road both plates are at one height; on a cross-slope (the Mountain) the tops are level and the lower side's post
is longer. Measured with `tools/sign_level_check.py` on the mesh (lower edge of each plate).

## Speed-limit signs, the whole lap

Before = 0.39.1 lap build (`out/backup/build_lap_v0.39.1`), plate lower edge over its own ground and the level
difference of the pair. After = section builds of this branch where built (um, gr, cv, m1); "rule" = not built,
the rule above predicts it (pair level, no measured value). Stations are the build's; the map station is about 5 m higher.

| Station | Side | Limit | Pair | Film | Before: edge over ground, pair level diff | After |
| --- | --- | --- | --- | --- | --- | --- |
| 3587 | L, R | 30/40 | pair | audit (2023) | 1.50, 1.50; 0.005 | rule (already level) |
| 4496 | L, R | 40/30 Union Mills | pair, now yellow boards | 2023 117.4-117.8, car2022 305.9 | 2.10, 1.50; **0.69** | 2.11, 2.10; 0.001 (built) |
| 5607 | L, R | 30/NSL | pair | audit | 1.50, 1.50; 0.00 | rule |
| 7799 | L, R | 40/30 | pair | audit | 1.50, 1.50; 0.00 | rule |
| 8796 / 8799 | L, R | 50/NSL Greeba | pair | audit | 1.50, 1.50; 0.11 | 1.64, 1.52; 0.001 (built) |
| 10909 | L, R | NSL/50 | pair | audit | 1.50, 1.50; 0.001 | rule |
| 12199 / 12209 | L, R | 30/NSL Ballacraine | pair | audit | 1.50, 2.10; **0.86** | rule |
| 12308 | L | 50/30 | pair: R **added** at 12,312 | 2023 250.6 | 2.10; single | rule |
| 13115 | R | 50 | single | 2023 269.2 (left is the river wall) | 1.50 | unchanged |
| 14057 | L | 50 | single | 2023 292.6 (under a chevron) | 1.50 | unchanged |
| 15187 | L | 40 | single | single on a leaning post; none opposite in car2022 | 1.50 | unchanged |
| 16557 | R, L | 50/NSL Cronk-y-Voddy | pair | 2023 353.9 | 1.50, 2.10; **0.71** | 2.21, 2.10; 0.000 (built) |
| 22467 | L | 30/NSL | pair: R **added** at 22,470 | 2023 468.8 | 1.50; single | rule |
| 22827 | L | 20 | single | black board with plate (part-time, school type) | 1.50 | unchanged |
| 24087 | R | 30 | pair: L **added** at 24,090 | car2022 1403.6 | 1.50; single | rule |
| 24233 | L, R | 40/30 | pair | audit | 1.50, 1.50; 0.002 | rule |
| 24987 | L, R | 40 yellow boards | pair | signs_manual | 1.50, 1.50; 0.00 | rule |
| 26907 / 26909 | L, R | 40/NSL | pair | audit | 1.50, 1.50; 0.013 | rule |
| 27187, 27237 | L, R | 30/40 | single each (50 m apart) | left moved out of the hedge bank on 14 Dec on purpose; left alone | 1.50, 1.50 | unchanged |
| 30822 / 30827 | L, R | 40/NSL | pair | audit | 1.50, 1.50; 0.03 | rule |
| 32639 | L, R | 50/30 | pair | audit | 1.50, 1.50; 0.002 | rule |
| 34933 | L, R | 50 | pair | audit | 1.50, 1.50; 0.001 | rule |
| 36878 | L, R | 30/50 Ramsey | pair, now yellow boards | car2022 2076.6-2077.8 | 1.50, 1.50; 0.004 | rule |
| 37910 | R | 30 | single | 2023 767.7 (right only) | 2.10 | unchanged |
| 38984 | L | 30 | single | car2022 2232.5, 2023 801 (left only, cycle sign under it in 2022) | 1.50 | unchanged |
| 39505 | R | 50/30 | pair: L **added** at 39,510 | car2022 2265.9 (face ESTIMATED: 2022 shows a different limit) | 1.50; single | rule |
| 40206 / 40211 | R, L | 50 Mountain | pair, covered | 2023 840.1; car2022 2306.3 (sheeted) | 1.50, 1.50; **0.46** | 1.99, 1.53; 0.000 (built) |
| 41085 / 41090 | L, R | 50 Mountain | pair, covered | car2022 (sheeted) | 1.50, 1.50; 0.24 | 1.77, 1.53; 0.001 (built) |
| 57535 / 57537 | L, R | 40/NSL | pair | audit | 1.50, 1.50; 0.10 | rule |
| 58713 | L, R | 30 yellow boards Signpost | pair | signs_manual | 1.50, 1.50; 0.008 | rule |

Before: 50 signs, 19 pairs, 12 singles; 7 pairs more than 5 cm out of level, the worst 0.86 m.
After: 23 pairs, 8 singles, each single with its film reason above.

Note: video_car2022 shows some limits that differ from 2023 (40s at the Ballacraine exit, NSL at 39,510, 40 at
Cronk-y-Voddy). The 2023 film is kept.

## Warning signs: the bend glyphs

- Greeba, 8,911 L `double_bend_left`: SEEN video_car2022 569.9-570.2 s (8,930 m): double bend first to the left,
  stepped, no arrowhead, on a yellow backing board. The build had the right type and side; the drawing was wrong.
- The Mountain, 50,044 L: SEEN video_2023 1037.4 s: stepped, no arrowhead, with a "600 yds" plate (the plate is not drawn).
- Every bend and double-bend warning on the lap (TSRGD 512 and 513) now uses the UK glyph; the other warning
  symbols were not changed.
- Sign faces are our own drawings to the designs published in the Traffic Signs Regulations and General Directions
  2016, Crown copyright, used under the Open Government Licence v3.0.

## The Mountain's signs

Each one-way-system sign against the films. The 2023 film is race week (uncovered); video_car2022 is open roads
(April 2022), when they are covered.

| Map station | Side | Sign | 2023 (race week) | car2022 (open roads) | Now |
| --- | --- | --- | --- | --- | --- |
| 38,760 | L | no entry (Ramsey) | SEEN 791.8 | not checked | shown, unchanged |
| 39,445 | R | one way ahead | SEEN 817.1 (a no-cycling disc under it, not drawn) | white bag 2263.8 | bagged white |
| 40,211 / 40,216 | R, L | 50 pair | SEEN 840.1 | black sheets, white labels 2306.3 | sheeted black, level |
| 41,025 | L | keep left | not clearly confirmed | dark boards 2351.7-2353.1 (a STOP sign is uncovered) | sheeted black |
| 41,045 | R | **turn left + "One way" plate** (was a one-way rectangle) | SEEN 864.1 | black sheet 2354.7 | sheeted black, face corrected |
| 41,090 / 41,095 | L, R | 50 pair | SEEN | sheeted | sheeted black, level |
| 42,975 | L | turn right, "One way" (Guthrie's) | SEEN 903.0 | white bag 2437.6 | bagged white |
| 43,010 | L | one way ahead | SEEN 903.2 | white bag 2437.6 | bagged white |
| 43,065 | R | keep left | SEEN 904.2 | white bag 2437.6 | bagged white |
| 50,812 | L | turn right, "One way" (Bungalow) | SEEN 1051.4 | white bag 2793.0 | bagged white |
| 54,618 | L | turn right, "One way" (Kate's) | SEEN 1127.1 | white shape on the left bank 2964.8 | bagged white |

The other signs on the Mountain (bend and double-bend warnings, tram crossing, side roads, mile boards, the
Windy Corner warning) are traced in `data/sign_audit.csv` and `data/signs_manual.csv` and were not moved. Two
rule-made bends were left as they are: 42,854 L (SEEN 900.1 in the audit, whose note says the symbol reads as a
double bend) and 49,798 R (its back is seen).

## New finds, not done

- 50,044 L: the "600 yds" distance plate under the double bend is not drawn; a sign on the right at video_2023 1037.1 s is not in the audit.
- 39,445 R: the no-cycling disc under the one-way sign is not drawn.
- 41,025: the 2022 film shows a STOP sign uncovered nearby; our keep-left there is covered.

## Tools

- `tools/sign_level_check.py <build>`: the lower edge of every speed-limit plate in the mesh and the level
  difference of each pair; writes `<build>/sign_levels.csv`.
  From T-095 it also names the singles a film shows alone ("single (film)", from `signs.csv` column `single_seen`)
  apart from the singles still to check ("single", a fault).

## T-095: the eight singles, both sides against the films (19 Dec 2026)

After 0.40.0, eight speed signs were still single (0.40.1 lap, `chk_sign_level.log`). Each was checked on both sides
in video_car2022 (April 2022) and video_2023. Rows: `data/sign_audit_t095.csv` (each replaces its audit row; column
`single` names the frames that show the sign alone). Switch: `sign_audit.overlay_t095` in `config/signs.yaml`
(`enabled: false` = 0.40.2's signs). Station = map station (lap station about the same here).

| Station | Side | Limit | car2022 | 2023 | Done | Now |
| --- | --- | --- | --- | --- | --- | --- |
| 27,187 / 27,237 | L / R | 30 Ballaugh | SEEN 1569.1-1569.6 s: a 30 on a yellow board on each side, both before the TT board (27,198 L) | SEEN 556.6 s: both about opposite, passed by 557.0 s | one pair split by 50 m: the right moved back to the left one's place | 27,190 L and R, a level pair |
| 13,118 | R | 50 | 805.6-806.6 s: no 50 on either side | SEEN 269.1-269.2 s: right only (left: cottage, side-road mouth) | single (a repeater in the 50 zone, 12,312 to 16,557) | unchanged |
| 14,061 | L | 50 | 855.1-856.5 s: no roundel on either side | SEEN 292.6 s: a small 50 under the chevron; right (low wall) none | single (repeater) | unchanged |
| 15,190 | L | **50** (was 40) | not checked (alignment off here) | SEEN 318.75 s at full resolution: a small 50 on a leaning post; right (hedge) none | single (repeater); face corrected 40 to 50 | 15,190 L, 50 |
| 22,830 | L | 20 school zone | SEEN 1319.2-1320.6 s: left only; right hedge, then the school's wall and railings | 476.1 s left (as audited) | single (part-time school-zone board) | unchanged |
| 37,915 | R | 30 | SEEN 2149.8-2150.5 s: right only, at a side-road corner; left hedge | SEEN 767.7 s, right only | single (inside the Ramsey 30 zone) | unchanged |
| 38,990 | L | 30 | SEEN 2232.5-2233.5 s: left only; right hedge and verge | 801.2 s left (as audited) | single (repeater, Ramsey 30 zone) | unchanged |

Section builds (s095a-e): Ballaugh 2 pairs, level difference 0.00 m; the other six "single (film)"; 0 singles left as
faults. ESTIMATED: the Ballaugh station (+-10 m; car2022 puts the left about 5-10 m before the right, drawn opposite).
Not done: the repeaters keep the terminal face size (their real size, smaller, is not measured); the plates under
22,830 L, 37,915 R and 38,990 L are not drawn.
