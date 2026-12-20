# QA of the kerb paint in lap 0.40.23 (T-142, 20 Dec 2026)

An independent second reading of T-135 ("a raised kerb is likely painted black and white, not plain with a broken white
line beside it", the owner, 20 Dec). Read-only: no code, config or data changed. Frames and crops stay in
`work/qa_kerbs/` (private, not committed). **SEEN** = read in a frame; **ESTIMATED** = judged or worked out.

## Method

- **Runs.** From `out/backup/build_lap_v0.40.23/kerb_edge_paint.csv` (405 rows). The CSV splits runs at mouths, so the
  changed set is **163 runs, 11,483 m** ("kerb painted (T-135), no line"): **75 runs of 40 m or more (10,125 m)** and
  88 shorter runs (1,358 m). (The brief's "about 45 long runs" and "34 short runs, 671 m" are T-135's merged view.)
  3,087 m of the changed length was already painted by T-109 before T-135; only the doubled line went there.
- **What was read.** Every long run (all 75), 25 of the 88 short runs (636 m) spread over the lap, the 9 kept-line and
  plain runs of item 3 (732 m), and the 10 longest no-kerb broken-line runs (1,681 m).
- **Frames.** Per station (3 for runs under 150 m, 4-5 for longer, 8 for Cronk-y-Voddy): the 2023 race onboard
  (`video_2023`, race week, the witness for race paint) and the April 2022 road car (`video_car2022`), both cropped
  to the kerb's side **at native resolution**; and the April 2025 360 lap (`video_lap360_2025`, a flat view looking
  down at that side), timed from `data/film_alignment_lap360_2025.csv` (about 200 knots; good to about 40 m). Extra
  frames at +-0.5 s or zoomed 360 views wherever a run was not settled. 358 station sheets, 221 360 sheets, about
  150 extra frames.
- **Who read them.** Four read-only frame readers under one rubric (by run block), and I. I read A01 and Cronk-y-Voddy
  (A32) myself, and re-read every run where a reader's verdict contradicts the model (A17, A33, A37, A49, A69, C05,
  C06, N01, A09, A12). I agreed with every reader verdict I re-read, except that I lowered A69 to low confidence and
  left C05 open (raised or flush). The readers did not see T-135's table; I compared with it only afterwards.
- **The test used.** Paint on a kerb sits *above* a step: the kerb's lit or shaded face lies between the white and the
  road, and the paint wraps the top edge. A line lies flat on the tarmac, with road surface between it and the kerb.
  A plain kerb in April (2022, 2025) does not prove a plain kerb in race week: paint is renewed for the races.

## Summary

**Of the 10,125 m of long changed runs, the films confirm 9,390 m (93 %) as a painted kerb.** The films contradict
609 m and settle nothing on 126 m:

| Verdict on the long changed runs | m | Runs |
| --- | ---: | --- |
| Painted kerb SEEN (the model is right) | 9,390 | 75 runs, whole or in part |
| Plain kerb SEEN, no line (the model paints a plain kerb) | 421 | A01 start, A07 end, A10 end, A23 end, **A37 end (Kirk Michael)**, **A49 (Sulby)**, **A58 start (Lezayre Road)**, **A69 (May Hill, low)**, A70 and A73 ends (junction radii) |
| Line on the tarmac SEEN, no kerb paint (the model has lost a real line) | 188 | **A17 (Highlander, 77 m)**, **A33 (after Douglas Road Corner, 88 m)**, A32's last 23 m (mouth dashes) |
| No kerb SEEN | 0 | |
| Cannot tell | 126 | A32 first 60 m, A57 end (shade), A75 end (shade, boards on the kerb) |

Of those contradictions, 156 m was painted before T-135 too (A37 and A69 by T-109; A70 and A73 radii).

**Short runs (sample of 25, 636 m):** painted 520 m (19 runs); plain 40 m (S02 Union Mills, S21 Sulby); line at a
junction mouth, no kerb paint, 54 m (S03 Crosby, S11 36th Milestone, S23 Lezayre); no kerb, 22 m (S14 Ballagarey);
S18 (Greeba Bridge) unclear. The owner's rule holds on the short runs too, apart from the mouths the build does not cut.

**Item 3 (kept lines and plain runs):** of 9 runs, 5 are right (C04 mouth line; C06's first 8 m; C07 to 19,655; C08;
C09). The kept lines at **Crosby (C01, 7,285-7,357 R)**, **the Mitre, Kirk Michael (C02, 23,030-23,052 R; C06,
23,005-23,030 R)** and **Conker Fields (C03, 35,800-35,862 L)** are wrong: the films show a painted kerb (Crosby
start, the Mitre) or a plain kerb (Crosby end, Conker Fields) and no line. **Greeba K025 (C05, 9,884-10,063 R)** is
black and white in 2023, not a white broken line; whether it is on a low kerb or flat is not settled.

**Item 4 (broken line where no kerb is built, 10 longest runs, 1,681 m):** the line is right on 333 m (N06, N08, N10,
N02's mouth; 20 m more at a lay-by, low). **On 1,258 m the 2023 film shows a black-and-white painted kerb or edging that the model does not
build** (N01, N02, N03, N04, N05, N07, N09): a missing kerb, for another task. 70 m has no kerb and no line.

**A finding no one asked for: real solid edge lines.** On about 800 m the films show a *solid* white edge line on the
tarmac beside a painted kerb (A15, A20, A24, A25, A28-A29, A45-A46, A48, A71, A73, S05, S09, S10, S24, S25, C07
end, N07). The survey logged these as "broken", so the switch-off build drew a broken line and the switch-on build
draws nothing. Where the old broken line was really the kerb blocks (A24, A71), the true line is solid.

## Every run checked

"Model now" is what 0.40.23 draws. "T-135 / model" says whether the verdict agrees with T-135's table (A, S) or with
what the model draws (C, N). Films: `2023` race onboard, `car` April 2022, `360` April 2025; times in seconds.

| Run | Stations (m) | Side | m | Place | Model now | Verdict | Pattern, and lines on the tarmac | Films and times | Conf. | T-135 / model |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| A01 | 316-335 | L | 19 | Bray Hill top, St Ninian's | painted kerb, no line | **plain** |  | 2023 20.28; car 35.73; 360 168.8 | med | differs |
| A01 | 335-377 | L | 42 | Bray Hill top, St Ninian's | painted kerb, no line | **painted** | white blocks ~1 m on the kerb top/edge with grey (worn black or plain) gaps ~1 m | 2023 20.7 (full frame) 21.08; 360 170.5 | med | agrees |
| A02 | 1,498-1,546 | R | 48 | Bray Hill to Quarterbridge | painted kerb, no line | **painted** | black and white, blocks ~1-1.2 m each; tarmac: none (double yellow lines run on the tarmac at the kerb foot) | 2023 41.3, 41.6; 360 327.0, 328.1; car 124.7 | high | agrees |
| A03 | 1,914-1,969 | R | 55 | Quarterbridge | painted kerb, no line | **painted** | black and white, white ~1 m, black ~0.5-1 m | 2023 53.7, 54.9, 56.1; 360 357.6 | high | agrees |
| A04 | 1,978-2,090 | R | 112 | Quarterbridge | painted kerb, no line | **painted** | black and white, white ~1.2 m, black ~1 m | 2023 57.4, 59.4, 61.1; 360 366.4, 370.4, 373.6 | high | agrees |
| A05 | 2,700-2,745 | R | 45 | Braddan Bridge | painted kerb, no line | **painted** | black and white, white ~1 m, black ~1 m | 2023 80.1, 80.5, 80.9; 360 420.9, 422.5, 424.3 | high | agrees |
| A06 | 2,745-2,830 | R | 85 | Braddan Bridge | painted kerb, no line | **painted** | black and white, white ~1 m, black ~1 m; tarmac: none (junction give-way/dash markings across the side-road mouth only) | 2023 81.3, 82.2, 83.1; 360 426.0, 429.3, 431.5 | high | agrees |
| A07 | 2,880-2,925 | R | 45 | Braddan to Union Mills | painted kerb, no line | **painted** | worn white blocks with grey/dark gaps, ~1 m | 2023 84.6, 84.9; 360 436.0, 437.6; car 217.0 | med | agrees |
| A07 | 2,925-2,946 | R | 21 | Braddan to Union Mills | painted kerb, no line | **plain** |  | 2023 85.6, 86.1; 360 439.3 | med | differs |
| A08 | 2,953-3,150 | R | 197 | Braddan to Union Mills | painted kerb, no line | **painted** | worn white blocks ~1 m with grey gaps (faint black in places) | 2023 87.6, 88.3, 89.9; 360 444.9, 448.9, 453.0 | med | agrees |
| A09 | 3,157-3,361 | R | 204 | Braddan to Union Mills | painted kerb, no line | **painted** | worn white blocks ~1 m with ~1 m grey gaps | 2023 90.3, 90.8, 92.0, 93.2, 93.5; 360 454.4, 461.7 (zoom 360z_461.7) | med | agrees |
| A10 | 3,623-3,750 | R | 127 | Braddan to Union Mills | painted kerb, no line | **painted** | black and white, white ~1.2 m, black ~1 m; tarmac: short dashed line across a side-road mouth near 3631 only (junction marking) | 2023 97.9, 98.8, 99.7, 99.9; 360 481.5, 484.3, 487.2 | high | agrees |
| A10 | 3,750-3,790 | R | 40 | Braddan to Union Mills | painted kerb, no line | **plain** |  | 2023 100.2, 100.6; 360 490.4 | med | differs |
| A11 | 3,995-4,173 | R | 178 | Union Mills | painted kerb, no line | **painted** | black and white, white ~1-1.5 m, black ~1 m | 2023 105.6, 107.1, 108.7; 360 505.3, 508.7, 513.4, 518.0; car 280.0, 286.2 | high | agrees |
| A12 | 4,218-4,291 | R | 73 | Union Mills | painted kerb, no line | **painted** | white blocks ~1.5-2 m with longer grey/black gaps ~2-3 m (sparser than elsewhere); tarmac: give-way double dashed lines across a side-road mouth at ~4226 only | 2023 112.5, 113.1, 113.3, 113.6; 360 522.8, 524.0, 524.9; car 292.2, 292.8 | med | agrees |
| A13 | 4,340-4,407 | R | 67 | Union Mills | painted kerb, no line | **painted** | black and white, white ~1.2 m, black ~1 m | 2023 114.8, 115.3; 360 531.0, 532.5, 533.9; car 297.5 | high | agrees |
| A14 | 5,196-5,279 | R | 83 | Ballagarey / Glen Vine | painted kerb, no line | **painted** | black and white, white ~1.2 m, black ~1 m | 2023 128.6, 129.1, 129.3, 129.45; 360 582.8, 584.5; car 344.2 | high | agrees |
| A15 | 5,922-5,965 | R | 43 | Glen Vine to Crosby | painted kerb, no line | **painted** | black and white, white ~1 m, black ~1 m; tarmac: SOLID continuous white edge line on the tarmac hugging the kerb foot (~0.1-0.3 m out), ~5922-5950 | 2023 139.7, 140.0, 140.4; 360 624.6, 625.7, 626.7; car 381.6 | high | agrees |
| A16 | 7,138-7,285 | R | 147 | Crosby | painted kerb, no line | **painted** | black and white, white ~1.2-1.5 m, black ~1 m | 2023 158.6, 159.6, 160.5; 360 703.5, 707.5, 711.3; car 472.1, 476.1, 479.9 | high | agrees |
| A17 | 8,008-8,085 | R | 77 | Highlander | painted kerb, no line | **line** | tarmac: YES: white edge line on the tarmac ~0.5-1 m out from the kerb/verge edge; SOLID ~8008-8035, BROKEN ~8035-8085 (worn toward the end) | 2023 171.2, 171.4, 171.6, 171.85; 360 758.3, 760.1, 761.9; car 524.0, 524.7, 525.4, 526.2 | high | differs |
| A18 | 8,784-8,880 | R | 96 | Greeba Castle | painted kerb, no line | **painted** | black and white, white ~1.2 m, black ~1 m | 2023 182.3, 183.0, 183.7; 360 803.1, 805.5, 807.9 | high | agrees |
| A19 | 9,170-9,254 | R | 84 | Greeba Castle | painted kerb, no line | **painted** | black and white, white ~1.2 m, black ~1 m; tarmac: none in 2023 at this run | 2023 189.1, 189.9, 190.2, 190.5; car 584.8, 587.4 | high | agrees |
| A20 | 9,339-9,460 | R | 121 | Greeba Castle | painted kerb, no line | **painted** | black and white, white ~1.5-2 m, black ~1-1.5 m; tarmac: SOLID white edge line on the tarmac ~0.3 m from the kerb at the run start ~9339-9355 (continuing from before the | 2023 193.0, 193.17, 193.6, 194.1, 194.9, 195.4, 195.77; car 593.6, 595.5, 597.2; 360 837.3 | high | agrees |
| A21 | 9,695-9,757 | R | 62 | Greeba | painted kerb, no line | **painted** | black and white, white ~1.2 m, black ~1 m | 2023 201.0, 201.4, 201.6; 360 852.0, 853.5 | high | agrees |
| A22 | 10,306-10,422 | R | 116 | Greeba | painted kerb, no line | **painted** | white blocks ~1.5-2 m with dark/grey gaps ~1-1.5 m | 2023 212.6, 213.5, 214.4; 360 890.2, 892.9, 895.6 | med | agrees |
| A23 | 10,703-10,745 | R | 42 | Greeba Bridge / Appledene | painted kerb, no line | **painted** | black and white, white ~1.2-1.5 m, black ~1 m | 2023 221.6, 222.0, 222.2; 360 912.6, 913.7, 914.8 | high | agrees |
| A23 | 10,745-10,755 | R | 10 | Greeba Bridge / Appledene | painted kerb, no line | **plain** |  | 2023 222.39, 222.5; car 673.3 | low | differs |
| A24 | 11,064-11,148 | R | 84 | Greeba Bridge / Appledene | painted kerb, no line | **painted** | white blocks ~1.5 m with dark grey/black gaps ~1 m; tarmac: SOLID continuous white edge line on the tarmac right at the kerb foot (~0-0.2 m out), ~11080-11148 | 2023 228.2, 228.45, 228.7, 229.3; 360 936.7, 937.5 (zoom), 938.8; car 691.4, 693.0 | high | agrees |
| A25 | 13,126-13,185 | R | 59 | Ballaspur / Ballig | painted kerb, no line | **painted** | white blocks ~0.6-1 m on kerb, grey gaps ~2-3 m; tarmac: yes: solid or very long-dash white edge line ~0.3 m out from kerb | 2023 269.9; car 808.5; 360 1053.3 1055.5 | med | agrees |
| A25 | 13,185-13,388 | R | 203 | Ballaspur / Ballig | painted kerb, no line | **painted** | white blocks ~1 m with grey gaps ~2-4 m (13190-13300); black-and-white blocks ~1-1.5 m each near the gateway 13340-13388 | 2023 271.3 273.2 275.1; car 810.0 820.1; 360 1057.6 1061.8 1066.0 | high | agrees |
| A26 | 13,395-13,475 | R | 80 | Ballaspur / Ballig | painted kerb, no line | **painted** | black-and-white ~1.5 m each at 13403; then white blocks ~1 m with dark/grey gaps ~2-3 m | 2023 275.6 276.3 277.0; car 821.4; 360 1067.2 1068.8 1070.0 | high | agrees |
| A27 | 13,482-13,571 | R | 89 | Ballaspur / Ballig | painted kerb, no line | **painted** | white blocks ~1 m every ~4 m; gaps dark (black paint likely, could be shadowed face) | 2023 277.5 278.2 279.1; 360 1071.2 1073.0 | high | agrees |
| A28 | 14,146-14,209 | R | 63 | Glen Helen approach (Black Dub) | painted kerb, no line | **painted** | white blocks ~1.5-2 m, grey gaps ~3 m; tarmac: yes: SOLID white edge line on tarmac ~0.3 m out from the kerb, all along | 2023 295.4 295.9 296.4; car 862.0 863.3; 360 1108.5 1110.0 | high | agrees |
| A29 | 14,216-14,250 | R | 34 | Glen Helen approach (Black Dub) | painted kerb, no line | **painted** | white blocks ~2 m, grey gaps ~3 m; tarmac: yes: solid edge line ~0.3 m out (continuation of A28), ends about here | 2023 296.9; 360 1112.9 | med | agrees |
| A29 | 14,250-14,492 | R | 242 | Glen Helen approach (Black Dub) | painted kerb, no line | **painted** | white blocks ~2 m, grey gaps ~4-5 m | 2023 298.2 299.8 301.1 303.1; car 870.5 875.3; 360 1118.4 1123.9 1129.4 | high | agrees |
| A30 | 14,625-14,683 | R | 58 | Glen Helen approach (Black Dub) | painted kerb, no line | **painted** | white blocks ~2 m, grey gaps ~3-4 m | 2023 306.9 307.4 308.0; car 888.2 889.4; 360 1137.7 1138.8 | high | agrees |
| A31 | 14,730-15,073 | R | 343 | Glen Helen approach (Black Dub) | painted kerb, no line | **painted** | black-and-white ~2 m each at 14730-14760; white blocks ~1.5-2 m with grey gaps ~4 m further on; tarmac: unclear in 2025 only (see notes) | 2023 309.75 311.5 315.0 316.7; car 893.9 894.8; 360 1143.5 1148.0 1156.9 1161.4 | high | agrees |
| A32 | 16,480-16,540 | R | 60 | Cronk-y-Voddy straight | painted kerb, no line | **cannot** | flat-looking dashes ~1.5 m at the tarmac edge; kerb not clear; tarmac: possibly the line | 2023 353.18 353.9 (extra) | low | differs |
| A32 | 16,540-17,380 | R | 840 | Cronk-y-Voddy straight | painted kerb, no line | **painted** | white blocks ~1 m with plain grey gaps ~4-5 m on a low kerb (ESTIMATED 0.06-0.10 m) | 2023 354.4 (extra) 355.41 359.66 361.69 365.70; 360 1256.5 1262.8; car 999.6 1012.2 (faint | high | agrees |
| A32 | 17,380-17,403 | R | 23 | Cronk-y-Voddy straight | painted kerb, no line | **line** | tarmac: broken line across the mouth (flat dashes) | 2023 367.66; car 1037.27 | med | differs |
| A33 | 22,062-22,150 | R | 88 | Douglas Road Corner to Kirk Michael | painted kerb, no line | **line** | plain low kerb (no paint); tarmac: yes: BROKEN white line on tarmac, dashes ~1.5-2 m, gaps ~1-2 m, 0.2-0.5 m in from the kerb | 2023 461.4 461.6 462.1 462.5 462.95; car 1280.6; 360 1523.8 1524.8 1526.8 | med | differs |
| A34 | 22,727-22,799 | R | 72 | Kirk Michael | painted kerb, no line | **painted** | white blocks ~1.5-3 m, grey gaps ~3 m | 2023 474.4 475.1 475.9; car 1315.9 1317.5 1319.0; 360 1563.8 1565.2 1566.5 | med | agrees |
| A35 | 22,804-22,928 | R | 124 | Kirk Michael | painted kerb, no line | **painted** | black-and-white ~1-1.5 m each (white-grey at 22812); tarmac: yellow line on tarmac at kerb near 22900-22928 (parking restriction) and BUS STOP lettering; no white line | 2023 476.6 478.5 479.6; car 1320.2 1323.2 1327.1; 360 1567.6 1570.3 1573.9 | high | agrees |
| A36 | 22,997-23,061 | L | 64 | Kirk Michael | painted kerb, no line | **painted** | black-and-white ~1.5 m each; tarmac: double yellow lines on tarmac ~0.3 m out (not white) | 2023 481.4 481.9 482.4; car 1333.3 1335.2 1337.0; 360 1579.5 1581.1 1582.7 | high | agrees |
| A37 | 23,110-23,225 | L | 115 | Kirk Michael | painted kerb, no line | **painted** | white blocks ~1.5-2 m, grey gaps ~2-3 m; tarmac: double yellow lines; zebra/crossing markings and zigzags near 23118 and the lights | 2023 483.6 485.1 485.6; car 1341.8 1345.9; 360 1587.0 1592.3 | high | agrees |
| A37 | 23,225-23,324 | L | 99 | Kirk Michael | painted kerb, no line | **plain** | plain grey kerb, no paint in any film; tarmac: double yellow lines only | 2023 486.4 486.9 487.3 487.6; car 1350.1 1354.2; 360 1597.5 1602.8 | high | differs |
| A38 | 23,331-23,462 | L | 131 | Kirk Michael | painted kerb, no line | **painted** | white blocks ~1.5 m, grey gaps ~3-4 m (sparse); tarmac: double yellow lines | 2023 488.0 489.0 489.5 489.9; car 1355.6 1359.1 1362.7; 360 1604.6 1609.1 1613.7 | med | agrees |
| A39 | 23,473-23,513 | L | 40 | Kirk Michael | painted kerb, no line | **painted** | white blocks ~1-1.5 m, grey gaps ~3 m; tarmac: double yellow; give-way dashes at the side road ~23507 | 2023 490.3 490.45 490.6; car 1364.7 1366.1; 360 1615.1 1616.0 1616.9 | med | agrees |
| A40 | 23,590-23,636 | L | 46 | Kirk Michael | painted kerb, no line | **painted** | white blocks ~1 m, grey gaps ~2 m; tarmac: double yellow lines | 2023 492.3 492.6 492.9; car 1373.8 1374.9 1376.0; 360 1623.4 1624.4 1625.5 | high | agrees |
| A41 | 23,652-23,780 | L | 128 | Kirk Michael | painted kerb, no line | **painted** | white blocks ~1.5 m, grey gaps ~2-3 m; black-and-white ~1 m each around 23716; tarmac: double yellow lines | 2023 493.4 494.4 495.4; car 1378.0 1381.7 1385.4; 360 1627.6 1631.5 1635.4 | high | agrees |
| A42 | 23,795-23,835 | L | 40 | Kirk Michael | painted kerb, no line | **painted** | white blocks ~1.5 m, grey gaps ~2-3 m; tarmac: double yellow lines | 2023 495.9 496.1 496.4; car 1387.3 1388.2 1389.1; 360 1637.5 1638.5 1639.4 | high | agrees |
| A43 | 23,846-23,991 | L | 145 | Kirk Michael | painted kerb, no line | **painted** | white blocks ~1.5 m, grey gaps ~3-4 m; tarmac: double yellow lines | 2023 496.8 497.9 499.0; car 1390.8 1395.0 1399.2; 360 1641.1 1645.3 1649.6 | high | agrees |
| A44 | 24,068-24,232 | L | 164 | Rhencullen | painted kerb, no line | **painted** | white blocks ~1-1.5 m, grey gaps ~3 m | 2023 500.7 500.9 501.7 502.0 502.6 503.6; car 1405.0 1407.9 1410.9 1413.8; 360 1655.8 1659 | med | agrees |
| A45 | 24,244-24,431 | L | 187 | Rhencullen | painted kerb, no line | **painted** | black-and-white ~2-2.5 m each; tarmac: yes: SOLID white line on tarmac ~1 m out from the kerb, from ~24340 to the run end | 2023 504.1 505.3 506.7 507.7; car 1415.3 1418.3 1421.4 1424.4; 360 1667.4 1671.1 1674.8 16 | high | agrees |
| A46 | 24,466-24,595 | L | 129 | Rhencullen | painted kerb, no line | **painted** | black-and-white, white ~2 m, black ~1.5-2 m; tarmac: solid edge line on tarmac near 24466-24480 (continuation from Birkin's), none after | 2023 508.7 509.9 510.3 511.3 511.4; car 1427.1 1430.0 1433.1; 360 1681.8 1685.4 1689.0 | high | agrees |
| A47 | 24,665-24,720 | L | 55 | Rhencullen | painted kerb, no line | **painted** | black-and-white ~2 m each | 2023 513.3 513.8 514.2; car 1437.6 1438.6 1439.7; 360 1694.3 1695.5 1696.7 | high | agrees |
| A48 | 24,980-25,308 | L | 328 | Bishopscourt | painted kerb, no line | **painted** | white blocks ~1.5 m with dark/grey gaps ~3-4 m (black likely near 24988); tarmac: solid white edge line on tarmac ~0.3-0.5 m out from ~25280 to the run end | 2023 519.1 520.7 521.7 523.0 523.6 524.2; car 1453.2 1457.0 1460.8 1464.7 1468.5; 360 1712 | med | agrees |
| A49 | 30,944-31,007 | L | 63 | Sulby crossroads | painted kerb, no line | **plain** | tarmac: short single white dash ~0.3-0.5 m out at ~30944-30960 only (end of a marking?) | 2023 627.07/627.43; car 1771.18; 360 ~2075 (30952) | med | differs |
| A50 | 31,834-31,909 | L | 75 | Sulby | painted kerb, no line | **painted** | black-white ~1 m white / ~1 m black; tarmac: double yellow lines on tarmac beside kerb (no white line) | 2023 639.14/639.58/640.10; 360 2085.2; car faded | high | agrees |
| A51 | 31,909-32,190 | L | 281 | Sulby | painted kerb, no line | **painted** | black-white ~1 m blocks; tarmac: double yellow ends ~31917; none after | 2023 641.74/643.54/645.55; car 1832.37/1837.39; 360 2094.0/2098.7/2103.7 | high | agrees |
| A51 | 32,190-32,230 | L | 40 | Sulby | painted kerb, no line | **painted** | black-white; tarmac: broken white continuation line across junction mouth ~1.5-3 m out | 360 2108.7; car 1842.41; 2023 645.55 | high | agrees |
| A52 | 32,261-32,367 | R | 106 | Sulby Bridge / Ginger Hall | painted kerb, no line | **painted** | black-white white ~1 m / black ~0.7-1 m | car 1849.01/1852.17; 360 2113.0/2116.6/2120.2 | med | agrees |
| A53 | 32,743-33,024 | L | 281 | Ginger Hall to Kerrowmoar | painted kerb, no line | **painted** | black-white ~1.2 m / ~1.2 m | 2023 663.60/665.46/667.50/669.95; 360 32839-33016 | high | agrees |
| A54 | 33,031-33,195 | L | 164 | Ginger Hall to Kerrowmoar | painted kerb, no line | **painted** | black-white; tarmac: 2025 only: NEW continuous solid white line ~1-1.5 m out ~33150-33230 with road text 'MO..'; absent 2022/2023 | 2023 670.47/671.96 + extra 672.9; 360 2169.9/2171.0 | high | agrees |
| A55 | 33,265-33,570 | L | 305 | Ginger Hall to Kerrowmoar | painted kerb, no line | **painted** | white blocks with black gaps | 2023 674.94-681.45; 360 33273-33418 painted | high | agrees |
| A56 | 34,226-34,310 | L | 84 | Kerrowmoar / Glentramman | painted kerb, no line | **painted** | black-white | 2023 694.09/694.70/695.31 | high | agrees |
| A57 | 34,507-34,600 | L | 93 | Kerrowmoar / Glentramman | painted kerb, no line | **painted** | black-white | 2023 699.02/699.87 + extra 700.3; 360 34515 | high | agrees |
| A57 | 34,600-34,621 | L | 21 | Kerrowmoar / Glentramman | painted kerb, no line | **cannot** |  | 2023 extra 700.5 / 700.71 | low | differs |
| A58 | 34,925-34,985 | L | 60 | Kerrowmoar / Glentramman | painted kerb, no line | **plain** | tarmac: faint yellow line in 2022 only | 2023 extras 708.9/709.4; 360 2265.9 | med | differs |
| A58 | 34,985-35,184 | L | 199 | Kerrowmoar / Glentramman | painted kerb, no line | **painted** | black-white; white long ~1.5-2 m | 2023 710.90/712.98 + extras 714.4/715.2; 360 2270.1/2274.3 | high | agrees |
| A59 | 35,206-35,312 | L | 106 | Kerrowmoar / Glentramman | painted kerb, no line | **painted** | white blocks ~2 m with grey/dark gaps; tarmac: none at kerb; a second broken line in carriageway ~2-3 m out (lane/hatch line, not edge) | 2023 715.72 + extras 716.3/717.1; car 2001.08; 360 2280.4/2285.1 | med | agrees |
| A60 | 36,040-36,374 | L | 334 | Lezayre Road / Milntown | painted kerb, no line | **painted** | black-white white ~1.5-2 m / black ~1 m | 2023 731.17/732.59 + extras 733.6/734.6/735.3/736.3 | high | agrees |
| A61 | 36,520-36,870 | L | 350 | Lezayre Road / Milntown | painted kerb, no line | **painted** | black-white; tarmac: faint solid line ~2.5-3 m out in 2022/2025 (lane/cycle line?), not at kerb | 2023 740.86-747.44; 360 painted | high | agrees |
| A62 | 36,875-36,979 | L | 104 | Lezayre Road / Milntown | painted kerb, no line | **painted** | black-white | 2023 747.82/748.62/749.40; 360 2367.2/2370.1/2373.0 | high | agrees |
| A63 | 37,000-37,140 | L | 140 | Lezayre Road / Milntown | painted kerb, no line | **painted** | black-white; tarmac: cycle symbol on road 2025 | 2023 750.04/752.18; 360 2375.5/2384.1 | med | agrees |
| A64 | 37,660-37,793 | L | 133 | Lezayre Road, Ramsey | painted kerb, no line | **painted** | black-white; tarmac: pedestrian-crossing zigzags beside kerb from ~37785 | 2023 762.29/763.99/765.62; car 2142.71; 360 2422.8/2426.8/2430.9 | high | agrees |
| A65 | 37,833-37,917 | L | 84 | Parliament Square | painted kerb, no line | **painted** | black-white ~1 m each; tarmac: double yellow alongside; zigzags near 37841; broken continuation line at side-road mouth ~37905-37930 | 2023 767.64/768.33; 360 2434.8/2437.2/2439.6 | high | agrees |
| A66 | 37,930-38,068 | L | 138 | Parliament Square | painted kerb, no line | **painted** | black-white; tarmac: double yellow alongside | 2023 768.90/770.20/772.07; 360 2442.5/2451.3/2460.1 | high | agrees |
| A67 | 38,075-38,122 | R | 47 | Parliament Square | painted kerb, no line | **painted** | black-white; tarmac: double yellow alongside | 2023 773.76/774.66; 360 2463-2468 | high | agrees |
| A68 | 38,258-38,330 | R | 72 | Parliament Square | painted kerb, no line | **painted** | white blocks with black gaps; tarmac: double yellow alongside | 2023 extras 780.5/781.2 + 781.80/782.72 | high | agrees |
| A69 | 38,462-38,530 | L | 68 | May Hill | painted kerb, no line | **plain** | no blocks in 2023; the kerb reads pale and even in 2022, so a continuous white kerb is possible | 2023 786.88/787.56/788.33 + extras 787.2/788.0; 360 2529.0/2533.6/2538.1 | low | differs |
| A70 | 38,530-38,565 | R | 35 | May Hill | painted kerb, no line | **painted** | black-white | 2023 788.82/789.42; car 2204.00; 360 2543.6 | high | agrees |
| A70 | 38,565-38,581 | R | 16 | May Hill | painted kerb, no line | **plain** | tarmac: broken continuation line across mouth ~2-4 m out | 2023 790.02; car 2206.29; 360 2545.4 | med | differs |
| A71 | 38,561-38,620 | L | 59 | May Hill | painted kerb, no line | **painted** | black-white; tarmac: continuous SOLID white edge line ~0.4-0.6 m out; double lines at the bend ~38569 | car 2207.34/2208.69; 360 2547.2/2549.8; 2023 790.63/791.32 | high | agrees |
| A72 | 38,769-38,828 | L | 59 | May Hill | painted kerb, no line | **painted** | white blocks ~1-1.5 m with grey/dark gaps; tarmac: broken continuation line at side-road mouth ~38820 | 2023 794.57/795.55/796.60; car; 360 2567.5/2569.6/2571.8 | high | agrees |
| A73 | 38,846-38,870 | R | 24 | Ramsey Hairpin approach | painted kerb, no line | **painted** | black-white; tarmac: broken continuation line across mouth | 360 2574.9; car 2224.14 | med | agrees |
| A73 | 38,870-38,905 | R | 35 | Ramsey Hairpin approach | painted kerb, no line | **painted** | black-white; tarmac: continuous SOLID white edge line ~0.3-0.5 m out | car 2227.12; 360 2577.8; 2023 798.95 | high | agrees |
| A73 | 38,905-38,930 | R | 25 | Ramsey Hairpin approach | painted kerb, no line | **plain** | tarmac: give-way double dashes / hatching | 360 2580.7; 2023 800.00 | med | differs |
| A74 | 59,016-59,091 | R | 75 | Signpost to Bedstead | painted kerb, no line | **painted** | black-white ~1.5 m / ~1.5 m; tarmac: April 2022/2025: continuous solid white edge line ~0.3 m out 59016-~59065 beside plain kerb; not seen in 2023 race film | 2023 1216.17/1217.04/1217.81 + extras 1216.4/1216.8/1217.5; car 3197.26/3199.10; 360 3642. | med | agrees |
| A75 | 60,628-60,660 | R | 32 | Glencrutchery Road | painted kerb, no line | **painted** | black-white ~1 m; tarmac: junction lines at the side-road mouth | 2023 1265.46 + extra 1265.60 | med | agrees |
| A75 | 60,660-60,705 | R | 45 | Glencrutchery Road | painted kerb, no line | **cannot** |  | 2023 extra 1265.90 + 1265.77/1266.12 | low | differs |
| S01 | 2,018-2,040 | L | 22 | Quarterbridge | painted kerb, no line | **painted** | black/white ~1 m blocks on low kerb | 2023 58.93/59.53; 360 369.5 | high | agrees |
| S02 | 3,700-3,720 | L | 20 | Braddan to Union Mills | painted kerb, no line | **plain** | plain kerb | 2023 98.4/98.8; car 259.3; 360 485.5 | med | differs |
| S03 | 7,493-7,508 | L | 15 | Crosby | painted kerb, no line | **line** | plain kerb radius at junction mouth; tarmac: broken edge line across side-road mouth ~1.5-3 m out; double yellows | 2023 163.69/163.83; 360 724.0/724.6 | high | differs |
| S04 | 22,899-22,935 | L | 36 | Kirk Michael | painted kerb, no line | **painted** | black/white ~1 m; tarmac: double yellows | 2023 479.32/479.84; car; 360 | high | agrees |
| S05 | 24,436-24,466 | L | 30 | Rhencullen | painted kerb, no line | **painted** | black/white ~1 m; tarmac: solid white edge line ~1-1.5 m out | 2023; car; 360 | high | agrees |
| S06 | 24,806-24,839 | L | 33 | Bishopscourt | painted kerb, no line | **painted** | black/white ~1 m | 2023; 360 | high | agrees |
| S07 | 29,022-29,029 | L | 7 | Quarry Bends / Sulby Straight | painted kerb, no line | **painted** | black/white ~1-1.5 m | 2023 593.5 | high | agrees |
| S08 | 35,569-35,607 | L | 38 | Kerrowmoar / Glentramman | painted kerb, no line | **painted** | white ~1.5-2 m with grey/dark gaps | 2023 723.3; car 2016.0; 360 2300.4 | med | agrees |
| S09 | 39,375-39,400 | L | 25 | Ramsey Hairpin approach | painted kerb, no line | **painted** | black/white ~1 m; tarmac: solid edge line ~0.3 m out | 2023; 360 | high | agrees |
| S10 | 39,700-39,723 | L | 23 | Waterworks | painted kerb, no line | **painted** | black/white ~1 m; tarmac: solid edge line ~0.2-0.3 m out | 2023; 360 | high | agrees |
| S11 | 57,820-57,829 | L | 9 | Brandish to Hillberry | painted kerb, no line | **line** | no kerb (junction mouth then hedge bank); tarmac: double broken give-way lines across 36th Milestone side-road mouth | 2023 1187.2/1187.7; 360 3559.6 | high | differs |
| S12 | 540-559 | R | 19 | Bray Hill | painted kerb, no line | **painted** | black/white ~1 m; tarmac: double yellows | 2023; 360 261.7 | high | agrees |
| S13 | 2,666-2,700 | R | 34 | Braddan Bridge | painted kerb, no line | **painted** | black/white ~1-1.5 m | 2023 79.74; 360 | high | agrees |
| S14 | 4,497-4,519 | R | 22 | Union Mills | painted kerb, no line | **nokerb** | none (possibly very low plain edging); tarmac: solid edge line ~0.8-1 m out with hatching | 2023; car; 360 | med | differs |
| S15 | 7,670-7,700 | R | 30 | Crosby | painted kerb, no line | **painted** | black/white ~1.5 m | 360 737.0; car 504.0 (faded white blocks); 2023 shade | med | agrees |
| S16 | 8,880-8,910 | R | 30 | Greeba Castle | painted kerb, no line | **painted** | black/white ~1 m | 2023 183.84/184.20 | high | agrees |
| S17 | 10,104-10,136 | R | 32 | Greeba | painted kerb, no line | **painted** | black/white ~1-1.5 m | 2023 209.46 | med | agrees |
| S18 | 10,480-10,507 | R | 27 | Greeba | painted kerb, no line | **painted** | continuous thin white along kerb edge (no blocks); tarmac: possibly solid line tight to kerb | 2023 215.9; 360 899 | low | agrees |
| S19 | 16,338-16,376 | R | 38 | Creg Willey's to Cronk-y-Voddy | painted kerb, no line | **painted** | white ~1 m with long grey gaps ~3 m on low kerb | 2023 350.59/351.05 | med | agrees |
| S20 | 18,755-18,765 | R | 10 | Cronk-y-Voddy to Handley's | painted kerb, no line | **painted** | black ~1 m / white ~2 m | 2023 392.4 | high | agrees |
| S21 | 31,105-31,125 | R | 20 | Sulby crossroads | painted kerb, no line | **plain** | plain kerb | 2023 629.10/629.31; car; 360 | med | differs |
| S22 | 32,419-32,454 | R | 35 | Sulby Bridge / Ginger Hall | painted kerb, no line | **painted** | black/white ~1.5-2 m | 2023 655.15 | high | agrees |
| S23 | 36,672-36,702 | R | 30 | Lezayre Road / Milntown | painted kerb, no line | **line** | no kerb: wall foot and blue barrier; tarmac: broken line across a side-road/drive mouth ~1-2 m out | 2023 744.1 | med | differs |
| S24 | 40,900-40,934 | R | 34 | Gooseneck | painted kerb, no line | **painted** | black/white ~1 m; tarmac: solid edge line ~0.2-0.3 m in front | 2023; 360 2720.2/2721.6 | high | agrees |
| S25 | 57,784-57,801 | R | 17 | Brandish to Hillberry | painted kerb, no line | **painted** | black/white ~1 m; tarmac: solid edge line just in front | 2023; 360 | high | agrees |
| C01 | 7,285-7,330 | R | 45 | Crosby | broken line | **painted** | black/white ~1.5 m | 2023 160.76/161.17; 360 | high | model wrong |
| C01 | 7,330-7,357 | R | 27 | Crosby | broken line | **plain** | plain kerb | 2023 161.37; 360 | high | model wrong |
| C02 | 23,030-23,052 | R | 22 | Kirk Michael | broken line | **painted** | black/white ~1-1.5 m; tarmac: double yellows | 2023 482.28; 360 | high | model wrong |
| C03 | 35,800-35,862 | L | 62 | Conker Fields (Lezayre) | broken line | **plain** | plain kerb | 2023; car; 360 | high | model wrong |
| C04 | 38,951-38,962 | R | 11 | Ramsey Hairpin approach | broken line | **line** | junction mouth (radius kerb before it painted b/w ~38935-38950); tarmac: broken line across mouth (real) | 2023 800.75; 360 2583.6 | high | model right |
| C05 | 9,884-10,063 | R | 179 | Greeba | broken line | **painted (b/w); raised or flush not settled** | white ~1.5 m, black ~1.5-2 m (2023); about 1 m in from the verge with a tarmac strip behind; a low step is possible but not proven (T-142 own read of 2023 205.6 s and 360 864.0, 867.4 s) | 2023 206.2; car 630.5 (faded white); 360 ~10055 plain in April | med | model wrong |
| C06 | 22,997-23,005 | R | 8 | Kirk Michael | broken line | **line** | low kerb/verge by stone building; tarmac: broken edge line ~0.5-1 m out | 2023 481.1 | med | model right |
| C06 | 23,005-23,030 | R | 25 | Kirk Michael | broken line | **painted** | white ~1.5 m / black ~3 m at pub forecourt island | 2023 481.55 | med | model wrong |
| C07 | 19,499-19,655 | R | 156 | Handley's to Barregarrow | plain kerb, no line | **plain** | plain kerb; tarmac: 360 shows a solid edge line in places | 2023 407.9/409.55 | med | model right |
| C07 | 19,655-19,678 | R | 23 | Handley's to Barregarrow | plain kerb, no line | **painted** | black/white; tarmac: solid edge line ~0.3 m out | 2023 409.85/410.16 | med | model wrong |
| C08 | 23,880-23,970 | R | 90 | Kirk Michael | plain kerb, no line | **plain** | low plain kerb | 2023; car; 360 | high | model right |
| C09 | 60,130-60,214 | L | 84 | Governor's / Glencrutchery Road | plain kerb, no line | **plain** | plain kerb | 2023; 360 | high | model right |
| N01 | 21,480-21,500 | R | 20 | approach to Douglas Road Corner | broken line, no kerb | **line** | flush lay-by/apron (no kerb); tarmac: solid line in 360 | 360 1498 | low | model right |
| N01 | 21,500-21,900 | R | 400 | approach to Douglas Road Corner | broken line, no kerb | **painted** | white ~1 m / black ~0.7-1 m on narrow low edging | 2023 453.1/455.90; 360 1498-1510 | med | missing kerb |
| N01 | 21,900-21,942 | R | 42 | approach to Douglas Road Corner | broken line, no kerb | **nokerb** | none | 2023; 360 | med | model right |
| N02 | 3,415-3,590 | R | 175 | Braddan to Union Mills | broken line, no kerb | **painted** | black/white ~1.5 m on raised kerb | 2023 94.63/95.61/96.55; 360 469.4/473.0/476.6 | high | missing kerb |
| N02 | 3,590-3,616 | R | 26 | Braddan to Union Mills | broken line, no kerb | **line** | junction mouth (side road right); tarmac: double broken give-way lines across mouth | 2023 97.51; 360 480.2 | high | model right |
| N03 | 16,106-16,279 | R | 173 | Creg Willey's to Cronk-y-Voddy | broken line, no kerb | **painted** | white ~1-1.5 m with long grey/unpainted gaps on low raised kerb | 2023 345.9-349.4; car 973-983; 360 1222.6-1232.1 | med | missing kerb |
| N04 | 20,951-21,099 | R | 148 | Barregarrow to the 13th Milestone | broken line, no kerb | **painted** | black/white ~1-1.5 m on low kerb (white blocks with long gaps near 21091) | 2023 436.71/438.26/439.73; car 1220-1227; 360 1465.4/1468.8/1472.1 | high | missing kerb |
| N05 | 24,839-24,980 | L | 141 | Bishopscourt | broken line, no kerb | **painted** | white ~1-1.5 m / black on raised kerb | 2023 516.55/517.67/518.79; car 1446-1452; 360 1705.0/1708.7/1712.0 | high | missing kerb |
| N06 | 20,696-20,832 | R | 136 | Barregarrow to the 13th Milestone | broken line, no kerb | **line** | no raised kerb; tarmac: broken edge line on tarmac at the edge | 2023 430.05/431.65/433.23; car 1206-1213; 360 1452.5/1455.5/1458.5 | med | model right |
| N07 | 20,334-20,458 | R | 124 | Barregarrow | broken line, no kerb | **painted** | white blocks with black gaps on low edging at the verge; tarmac: solid white edge line ~0.3-0.5 m inside the painted edge | 2023 421.48/422.68/423.90; car 1187-1193; 360 1435.1/1437.7/1440.2 | med | missing kerb |
| N08 | 32,546-32,649 | R | 103 | Sulby Bridge / Ginger Hall | broken line, no kerb | **line** | no raised kerb at the road edge (low plain kerb to a footway at the house frontage ~32546-32570); tarmac: broken edge line on tarmac ~0.5-1 m out | 2023 658.91/660.05/661.10; car 1863-1868; 360 2133.6/2136.0/2138.4 | high | model right |
| N09 | 21,376-21,473 | R | 97 | approach to Douglas Road Corner | broken line, no kerb | **painted** | white ~1.5 m / black ~1.5 m on low raised edging | 2023 446.21/446.95/447.69; car 1242-1247; 360 1487.1/1489.2/1491.3 | high | missing kerb |
| N10 | 37,412-37,440 | R | 28 | Lezayre Road, Ramsey | broken line, no kerb | **nokerb** | none | 2023 756.98 (shade); 360 2404.1 | low | model right |
| N10 | 37,440-37,508 | R | 68 | Lezayre Road, Ramsey | broken line, no kerb | **line** | low plain kerb dropped at drives; tarmac: broken edge line on tarmac ~0.3-0.5 m out | 2023 757.64/758.29; car 2119-2121; 360 2406.9/2409.7 | med | model right |
## For the owner: the runs to settle from your knowledge of the course

The films disagree with what 0.40.23 draws, or no film settles a long run. Plain words, in lap order.

1. **Braddan to Union Mills, right, 3,750-3,790 m** (just before the Union Mills dip): the black and white stops at about
   3,750 and the last 40 m is a plain kerb in 2023 and 2025. The model paints it. Plain?
2. **Crosby, right, 7,285-7,357 m** (after the castellated house): the model draws a broken white line. The films show a
   black-and-white kerb to about 7,330, then a plain kerb, and no line. Paint and plain, no line?
3. **Highlander, right, 8,008-8,085 m**: the model now paints the kerb. All three films show a white edge line on the
   tarmac 0.5-1 m out (solid to about 8,035, then broken) beside a low plain kerb or verge, and no kerb paint. Line back?
4. **Greeba, right, 9,884-10,063 m** (K025, before Greeba Bridge): the model draws a white broken line about 1 m in from
   the verge. In 2023 the gaps between the white dashes are painted black. Is there a low kerb under it, or is it flat
   black and white paint on the road?
5. **Cronk-y-Voddy straight, right, 16,480-17,403 m** (923 m): confirmed as white blocks about 1 m long with plain
   grey gaps of 4-5 m on a low kerb, a hard strip behind. Not black and white. Only the first 60 m (flat-looking dashes)
   and the crossroads mouth are in doubt.
6. **Barregarrow to Douglas Road Corner, right, about 20,330-21,900 m** (N07, N04, N09, N01): the model builds no kerb
   and draws a white broken line. In 2023 it is black and white along a narrow low edging, a tarmac margin behind, for
   about 770 m (April shows only white dashes). A low painted kerb, or flat black-and-white paint?
7. **After Douglas Road Corner, right, 22,062-22,150 m**: the model now paints the kerb. 2022 and 2023 show a broken
   white line flat on the tarmac 0.2-0.5 m in front of a plain low kerb (2025 shows new tarmac). Line back?
8. **Kirk Michael, left, 23,225-23,324 m** (from the Methodist chapel to the parish church): a plain kerb with double
   yellows in all three films. The model paints it (T-109's K040). Plain?
9. **The Mitre, Kirk Michael, right, 23,005-23,052 m**: the model keeps a broken line. 2023 shows black-and-white kerb
   paint along the forecourt and on past it (black clearly painted), and a broken line only before about 23,005.
10. **Sulby, left, 30,944-31,007 m** (by the Methodist church): plain kerb in all three films. The model paints it.
11. **Lezayre Road, left, 34,925-34,985 m**: plain kerb; the black and white starts at about 34,985. The model paints it.
12. **Conker Fields, left, 35,800-35,862 m**: a plain kerb and no line; the model draws a broken line.
13. **May Hill, left, 38,462-38,530 m** (pebbledash house side, to the STOP junction): no blocks in 2023; the kerb looks
    pale and even, so it may be plain or painted all white. The model paints black and white (T-109).
14. **Rhencullen to Bishopscourt, left, 24,839-24,980 m** (N05) and **Braddan to Union Mills, right, 3,415-3,590 m**
    (N02): a black-and-white raised kerb in 2023 where the model builds none and draws a broken line.

## Where I disagree with T-135

| Run | T-135's table | This QA |
| --- | --- | --- |
| 8,008-8,085 R | "Kerb with dashes along it" (2023 171.6 s), med | Line on the tarmac 0.5-1 m out, no kerb paint (2023 171.2-171.85, car 524-526, 360 758-762), high |
| 22,062-22,150 R | "White blocks at the kerb" (2023 462.1 s), med | Flat broken line 0.2-0.5 m in front of a plain kerb (2023 461.4-462.95, car 1280.6), med-high |
| 23,225-23,324 L | T-101 paint already, nothing changes | Plain kerb, double yellows only, all three films (2023 486.4-487.6, car 1350.1, 360 1597.5), high |
| 30,944-31,007 L | Kerb and footway (360 2039.5 s), med | Plain kerb in 2023, 2022 and 2025 (2023 627.07, 627.43; car 1771.2), med |
| 34,925-34,985 L (part of 34,925-35,312) | White blocks (360 2317.5 s), med | Plain to about 34,985 (2023 708.9, 709.4), med |
| 38,462-38,530 L | May Hill: kerb paint (car 2198.6 s), med | No blocks in 2023 (786.9-788.3); plain or all white, low |
| 3,750-3,790 R and 2,925-2,946 R (parts of 2,880-3,415 and 3,623-3,790) | Black and white, high | Plain (2023 100.2, 100.6 and 86.1; 360 490.4, 439.3), med |
| 316-335 L | Black and white (2023 20.7 s), high | Plain at 324 (2023 20.28), paint from about 335, med |
| 16,480-16,540 R and 17,380-17,403 R | White blocks on a low kerb, high | Start: flat-looking dashes, cannot tell; end: mouth dashes |
| 22,998-23,030 R (kept line) | SEEN broken line on the tarmac (2023 481.3 s) | Line to about 23,005; the Mitre's forecourt kerb after it is black and white (2023 481.55), med |
| 23,030-23,052 R (kerb-form none, K041) | Films show no kerb paint | Black-and-white kerb with double yellows in 2023 (482.0, 482.28), high |
| 9,884-10,063 R (K025 flush) | Flush broken line about 1 m in | Black and white (not white only) in 2023; raised or flush not settled |

Everything else agrees: Bray Hill, Quarterbridge, Braddan, Union Mills, Glen Vine, Crosby, Greeba Castle, Glen Helen,
Cronk-y-Voddy, Kirk Michael (but for 23,225-23,324), Rhencullen, Bishopscourt, Sulby, Kerrowmoar, Lezayre Road,
Milntown, Ramsey, Parliament Square, the Hairpin approach, Bedstead and Glencrutchery Road are painted kerbs.

## Proposed data rows (exact text; not applied)

Format of `scenery.kerb_edge_paint_t135` in `config/course.yaml`: `[from, to, side, "reason"]`.

**`plain_kerb_m`** (plain kerb, no line, no paint):

```yaml
      - [316, 335, L, "SEEN 2023 20.28 s: plain kerb at St Ninian's, no paint, no line; plain in car 2022 35.7 s and 360 168.8 s; paint from about 335 (T-142)"]
      - [2925, 2946, R, "SEEN 2023 86.1 s and 360 439.3 s: plain kerb by the house front, no line (T-142)"]
      - [3750, 3790, R, "SEEN 2023 100.2, 100.6 s and 360 490.4 s: the black and white ends about 3,750; plain kerb, no line (T-142)"]
      - [7330, 7357, R, "SEEN 2023 161.37 s and 360: plain kerb at Crosby, no line (T-142; kerb-form K017 end)"]
      - [30944, 31007, L, "SEEN 2023 627.07, 627.43 s, car 1771.2 s, 360 about 2075 s: plain kerb by Sulby Methodist church, no white (T-142)"]
      - [34925, 34985, L, "SEEN 2023 708.9, 709.4 s and 360 2265.9 s: plain kerb, no blocks; the black and white starts about 34,985 (T-142)"]
      - [35800, 35862, L, "SEEN 2023, car 2022 and 360: plain kerb at Conker Fields, no line; painted kerb from about 35,880 (T-142; kerb-form none)"]
      - [3700, 3720, L, "SEEN 2023 98.4, 98.8 s and car 259.3 s: plain kerb at the bus shelter, Union Mills (T-142)"]
      - [31105, 31125, R, "SEEN 2023 629.10, 629.31 s: plain kerb at St Stephen's, Sulby (T-142)"]
```

Check in the code that `plain_kerb_m` wins over a kerb-form `none` row (C01 end, C03), which today keeps the dashes.
**23,225-23,324 L** (Kirk Michael) and **38,462-38,530 L** (May Hill) are painted by T-109's kerb-form rows (K040,
K072-K075), not by T-135, so `plain_kerb_m` would not clear them. They need kerb-form rows instead (below).

**`keep_dashes_m`** (a real broken line on the tarmac; the kerb is plain or absent):

```yaml
      - [8008, 8085, R, "SEEN 2023 171.2-171.85 s, car 524.0-526.2 s, 360 758.3-761.9 s: edge line on the tarmac 0.5-1 m out from a low plain kerb, no kerb paint; solid to about 8,035, then broken (T-142)"]
      - [22062, 22150, R, "SEEN 2023 461.4-462.95 s and car 1280.6 s: broken line flat on the tarmac 0.2-0.5 m in front of a plain low kerb (T-142)"]
      - [17380, 17403, R, "SEEN 2023 367.66 s and car 1037.3 s: dashes across the Cronk-y-Voddy crossroads mouth (T-142)"]
      - [7493, 7508, L, "SEEN 2023 163.69, 163.83 s: broken line across the side-road mouth at Crosby; plain kerb radius (T-142)"]
      - [57820, 57829, L, "SEEN 2023 1187.2, 1187.7 s: give-way dashes across the 36th Milestone side road; no kerb (T-142)"]
```

The line is 0.5-1 m out at 8,008-8,085 and 0.2-0.5 m out at 22,062-22,150 (SEEN, ESTIMATED width): the dashes
should sit there, not at the kerb face. The first 27 m of 8,008-8,085 is solid.

**Kerb-form rows** (`data/kerb_form_survey.csv`; form, metres, side, block pattern, evidence):

| Change | Rows |
| --- | --- |
| Cronk-y-Voddy blocks | 16,540-17,380 R: `raised_kerb`, low (0.06-0.10 m ESTIMATED), white about 1 m, **plain grey gaps 4-5 m** (not black); hard strip then verge behind. SEEN 2023 354.4, 355.41, 359.66, 361.69, 365.70 s; 360 1256.5, 1262.8 s |
| Kirk Michael plain | Split K040 at 23,225: 23,225-23,324 L `raised_kerb`, **plain** (double yellows only). SEEN 2023 486.4-487.6, car 1350.1, 360 1597.5 |
| May Hill | 38,462-38,530 L: unread (plain or all white), low; ask the owner |
| The Mitre | K041 23,030-23,218 R `none` is wrong at its start: 23,005-23,052 R `raised_kerb`, black and white about 1.5 m (black painted), double yellows. SEEN 2023 481.55, 482.0, 482.28 s. The rest of K041 not re-read |
| Crosby | K017 end 7,285-7,357 R `none`: 7,285-7,330 `raised_kerb`, black and white about 1.5 m; 7,330-7,357 plain. SEEN 2023 160.76, 161.17, 161.37 s |
| Greeba K025 | 9,884-10,063 R: keep `flush_paint` until the owner answers, but black and white, white about 1.5 m and black 1.5-2 m (SEEN 2023 205.6, 206.2 s) |
| Block patterns read elsewhere (ESTIMATED lengths) | Union Mills to Glen Vine (3,995-5,965 R) black and white about 1-1.5 m; Braddan to Union Mills (2,953-3,361 R) worn white about 1 m, grey gaps about 1 m; Glen Helen (14,216-15,073 R) white about 2 m, grey gaps 3-5 m; Kirk Michael L (23,331-23,991) white about 1.5 m, gaps 2-4 m; Rhencullen (24,244-24,720 L) black and white about 2 m each; Sulby (31,834-32,230 L) and Ramsey (37,660-38,122) black and white about 1 m |

**Missing kerbs, for another task** (the model builds no kerb and draws a white broken line; the 2023 film shows a
black-and-white painted kerb or edging; raised or flat not always settled):

| m | Side | Place | 2023 | Raised? |
| --- | --- | --- | --- | --- |
| 3,415-3,590 | R | Braddan to Union Mills | 94.63, 95.61, 96.55 s; 360 469.4-476.6 | raised, high |
| 16,106-16,279 | R | Creg Willey's to Cronk-y-Voddy | 345.9-349.4 s; 360 1222.6-1232.1 | low, med (white, long grey gaps) |
| 20,334-20,458 | R | Barregarrow | 421.48-423.90 s | low edging, med; plus a **solid** line 0.3-0.5 m in |
| 20,951-21,099 | R | Barregarrow to the 13th Milestone | 436.71-439.73 s | low, high |
| 21,376-21,900 | R | approach to Douglas Road Corner | 446.2-447.7, 453.1-455.9 s; 360 1487-1510 | low edging, med (flat possible) |
| 24,839-24,980 | L | Rhencullen to Bishopscourt | 516.55-518.79 s | raised, high |

**Solid edge lines the model does not draw** (survey read "broken"; the model now draws nothing): 5,922-5,950 R;
9,339-9,355 R; 11,080-11,148 R; 13,126-13,185 R; 14,146-14,250 R; 24,340-24,480 L; 25,280-25,308 L; 38,561-38,620 L
(Cruickshank's, 0.4-0.6 m out); 38,870-38,905 R; 20,334-20,458 R; and near the short runs 24,436 L, 39,375 L,
39,700 L, 40,900 R (Gooseneck), 57,784 R (Hillberry), 19,655-19,678 R. SEEN in 2023 and at least one April film,
except 59,016-59,065 R (April 2022 and 2025 only) and 33,100-33,195 L (2025 only, newer than the race film).

## Seen beside the runs (item 5; not surveyed)

- 9,260-9,330 R (after Greeba Castle): a solid edge line with a parking strip behind (a reader saw it past the end of A19; not re-read).
- About 14,690 R (Glen Helen approach): a whitewashed wall with a solid edge line at its foot (360 1140.0; car 890.5).
- 23,473-23,513 R (Kirk Michael, opposite A39): a continuous white edge line on the tarmac.
- At 8,784-8,880 R and 9,339-9,460 R the kerbs are already painted in April 2022, not only in race week.

## What I could not check

- 63 of the 88 short changed runs (722 m) were not read; Chris's rule decides them (ESTIMATED).
- The rest of the 4,864 m of no-kerb broken line beyond the ten longest runs.
- Raised or flat for the black-and-white edging at Barregarrow to Douglas Road Corner and at Greeba K025: the films
  are too low-angle and blurred to show a step of a few centimetres.
- The 360 timing failed at 9,212-9,246 R, 5,204 R and 60,628-60,705 R, and the car film's timing lands on the junction
  at Quarterbridge and Braddan. The 2023 film decided those runs.
- A52 (Sulby Bridge R): no 2023 view of the right kerb (the bike leans away); painted from 2022 and 2025 only.
- No renders were made: what the build draws is taken from `kerb_edge_paint.csv`, not from images.
