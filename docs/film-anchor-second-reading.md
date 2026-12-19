# Film anchors: blind second reading (T-108 step 1 check, 19 Dec 2026)

The independent second reading of the placement audit (`docs/film-placement-audit.md`). Research only: no anchor, survey
row or config was changed. Data: `data/film_anchor_second_reading.csv` (one row per film and check point). Private
work (task files, readings, tie-break sheets, scripts): `work/film_anchor_check_t108/` (never committed).

## Method and blinding

- **What was read (125 readings):** all 68 proposed anchors (38 for the 2023 onboard, 28 for the 2022 car film, 2 for
  Harrison 2025), the 13 held-back conflicts, 10 existing checked anchors per main film (to test the convention), and
  partner points for 28 pairs (the method test).
- **Blinding:** seven readers, each given only the check point (name, kind, side, map station), the road shape and a
  map neighbourhood (mouths, landmarks, buildings within 250 m), and a window of film. The window was at least 6 s
  (150 m) each side of the current alignment's time, stretched at random by 1.0-1.7 on each side, so the answer did not
  sit in the middle. Times were shown only from the window start. Readers could not see film times, the audit, the
  anchors or each other. Frames were full-size: a 24-frame overview, then 12 frames at 2-frame (2023) or 3-frame (car)
  steps.
- **A different method from the first pass:**
  - 2023 film: the moment the bike is level with the thing's middle, judged in the frame. No lead is estimated.
  - Car film: the moment the reference point crosses the frame edge (for a mouth, the mean of its two corners leaving).
    The car is then still short of the thing, by a distance taken from the measured camera geometry (below). It is
    not estimated per point.
- **Tie-break:** where the two readings were more than 15 m and 2 errors apart (19 points), a third reader (also
  blind) was shown both moments as A and B in random order and asked which one shows the named thing.

## The lead and the convention (question 2)

- **2023 onboard: there is no lead to add.** Over 24 points, the thing leaves the frame edge when the bike is level
  with it: median 0.3 m, IQR 0-0.9 m (SEEN).
  - The existing checked anchors are set on the bike. My bike-level readings at 10 of them give a median of +2.5 m
    (IQR -5 to +4). Two outliers are explained by the place: Mill Road at Greeba is a mouth about 50 m wide (the
    360-degree film shows it), and Coast Road is read low.
  - The survey rows' film times mean the same thing: the time the bike is at the thing.
  - So a new 2023 anchor is **the bike-level time = map station**, with no bias. The audit added about 0.6 x the side
    distance plus 3 m, then took 8 m off for the bias. The two cancel, so its corrected values stand (below).
- **2022 car film: the lead is real and much longer than estimated (MEASURED).**
  - The phone points about 7 degrees right of the direction of travel. The focus of expansion was found from optical
    flow at 6 straights: x = 664-708 px of 1920.
  - Its focal length is about 2,200 px, so the view is about 47 degrees wide, not 90 (+-15 %). This comes from the
    time-to-contact of road markings and features at 6 places, with speed from the anchors and the camera 1.2 m up.
  - So something leaves the frame this far short of level: about **3.2 x its side distance on the left** (a kerb
    2.5 m off: about 8 m), **1.8 x on the right** (about 11-12 m), and **4.6 x its height for overhead things** (a
    footbridge: about 18 m). The audit used 4, 8 and 5 m.
  - The existing car anchors sit at the moment the thing leaves the frame. At 12 checked anchors my offsets at that
    moment have a median of -2 m (IQR -4 to +1). Measured to where the car is level, the median is +9 m (5-20 m).
  - So the convention in use for the car film is "the thing at the frame edge", and **new car anchors use the
    edge-exit time = map station**. The audit's +4 m matches this on the left and is 4 m short on the right.
  - Open question for the platform lane (not acted on): in true terms the car film's rows would then land about
    8-12 m late. This is up to 20 m for set-back or overhead things.
- **Pair test (the method itself):** two mapped things 40-420 m apart, read in the same film, compared on distance.
  - Where the identification is settled, the 2023 film is within a median 6 m of the map (n 11) and the car film
    within 4 m (n 12).
  - Pairs that mix a left and a right mouth in the car film show no sign that the side leads are wrong
    (+2 +- 6 m).
  - Kirk Michael Baltic/Balleira to Cannan Court is 11-14 m short in both films. The 360-degree lap gives the map's
    spacing there, so this is how that wide crossing was read, not the map.

## Results (verdict per proposal)

| film | confirmed | confirmed smaller/larger | tie-break, first reading kept | re-identified (second kept) | not confirmed | unsettled | unreadable |
| --- | --- | --- | --- | --- | --- | --- | --- |
| video_2023 (38) | 25 | 1 | 5 | 2 | 0 | 5 | 0 |
| video_car2022 (28) | 23 | 0 | 1 | 2 | 1 | 0 | 1 |
| video_harrison (2) | 2 | 0 | 0 | 0 | 0 | 0 | 0 |

**Reading error achieved:** median second-reading error 6 m (2023), 4 m (car), 11 m (Harrison). Where the two
readings confirm each other they differ by a median 3.4 m (2023, 90 % within 8 m) and 2.4 m (car, 90 % within 6 m).

## Anchors two readings support: ready for a platform-lane session (51)

Format `film time s = station m (point)`, in each film's own convention (above). The value is the error-weighted mean of
the two readings. Apply together with the retirements below, then run `merge --dry-run`.

| film | anchors |
| --- | --- |
| video_2023 (26) | 68.48=2401 (P020); 90.10=3153 (P026); 97.67=3619 (P027); 100.01=3752 (P028); 102.39=3866 (P029); 113.81=4296 (P033); 117.41=4491 (P034); 124.09=4918 (P035); 138.15=5849 (P037); 222.29=10742 (P055); 237.33=11643 (P057); 266.15=12946 (P060); 324.00=15365 (P067); 395.65=18935 (P075); 590.35=28828 (P103); 593.28=29013 (P104); 602.49=29568 (P105); 707.99=34914 (P120); 724.44=35669 (P122); 737.96=36396 (P123); 791.89=38636 (P139); 797.22=38833 (P141); 960.01=46170 (P154); 1171.11=56886 (P172); 1197.67=58365 (P176); 1201.46=58555 (P177) |
| video_car2022 (23) | 54.89=565 (P005); 80.38=891 (P009); 183.95=2401 (P020); 267.15=3866 (P029); 294.44=4296 (P033); 305.84=4491 (P034); 353.05=5463 (P036); 473.95=7175 (P042); 720.47=11643 (P057); 863.13=14212 (P065); 927.75=15365 (P067); 983.28=16282 (P069); 1161.57=19805 (P077); 1340.28=23093 (P086); 1368.06=23511 (P088); 1414.52=24237 (P092); 1500.60=25905 (P096); 1613.56=27867 (P101); 1745.79=30462 (P106); 1819.09=31828 (P110); 1830.32=32039 (P111); 2081.39=36890 (P125); 2265.22=39422 (P143) |
| video_harrison (2) | 506.58=30462 (P106); 1008.88=59144 (P179) |

**The 8 anchors proposed for retirement:**

| anchor | what it was set on | verdict |
| --- | --- | --- |
| 2023 100.7 = 3,752 | a junction row "held as placed, not checked in a frame" | Wrong, retire: Ashlar Drive reads 45 m early in both readings |
| 2023 468.7 = 22,446 | lane with a speed sign (checked, med) | Wrong (both readings put 22,400 more than 50 m late), but what replaces it is unsettled: retire only with a new anchor there |
| 2023 790.7 = 38,592 | Vernon Road STOP mouth (checked, high) | **Right, keep:** Vernon Road reads -4 m. The audit was wrong to retire it |
| 2023 792.2 = 38,742 | a junction row, not checked | Wrong, retire (Beaumont Road reads +94 m) |
| 2023 794.6 = 38,838 | Lheaney Road STOP mouth (checked) | Wrong by about 48 m, retire |
| 2023 1195.7 = 58,332 | side road with arrow markings (checked, med) | Wrong, retire: Johnny Watterson's Lane +57 m, the track at 58,555 +39 m (T-089 stands) |
| car 1340.0 = 23,138 | stone building and chapel gable "about 20 m ahead" | Wrong, retire: Mull View/Station Road +49 m |
| car 2083.0 = 36,962 | a green-clad building, left | Wrong, retire: Glen Auldyn Road +38 m, 1.6 s earlier |

Also to retire with P105 (car): **1699.6 = 29,615**. Both readings put the Quarry Bends houses 57-72 m late, and that
anchor is the reason the audit held the point back.

## The 13 held-back conflicts: which side is right

- **Readings right** (the two readings agree, 15 m or more, against the nearby anchor):
  - 2023: P085 Coast Road -20, P108 -18, P111 Yn Arrey -16, P130 Fairfield/Bircham -18 (that anchor is a junction
    row, not checked), P179 Bedstead footbridge -15.
  - Car: P030 Lhergy Cripperty -17 (the anchor 280.5 s was set on this same mouth), P105 Quarry Bends +57.
- **Anchor right** (second reading within 10 m): 2023 P129 Crossags Lane (+2), P174 Ballacottier (-3), P161 Bungalow
  footbridge (-8); car P126 Gardener's Lane (+10, marginal).
- **Undecided:** 2023 P066 Black Dub (+14 +- 8: a long building whose middle is not sharp); P191 Greenfield Road
  (unsettled, below).

## Must not be applied yet (one timing, or identity unsettled)

- **Tie-break kept the first reading** (one timing, the second reader took another object): 2023 P118 Bernahara
  +137, P125/P126/P127 Glen Auldyn-Gardener's Lane-Faaie Wyllin +31/+25/+33, P140 Beaumont Road +94; car P039
  Greeba Grove -76. Third readers were high-confidence except P126 and P039.
- **Re-identified** (the first reader took another object; one timing): 2023 P133 Albert Square +24 (not -25) and car
  P133 +37 (not -30), both chosen with high confidence; 2023 P175 -27 (not +63); car P160 Sulby Glen Road -2 (not -35;
  the first reader took the tram-crossing signal).
- **Unsettled:**
  - 2023 P036 (5,463), P048 (8,433), P049 (8,938). The second reader's "red-door cottage" is the Highlander (checked
    anchor 181.70 s = 8,753), and the tie-break leaned on the same mistake. Not usable.
  - 2023 P084 (22,400): low tie-break.
  - **Glencrutchery Road** (P186-P189, P191). The second reading and the tie-break put every avenue one junction
    later than the first reading. That conflicts with the checked anchor 1258.9 s = 60,358. Needs a direct count of
    the side roads from the Governor's Dip exit.
- Car P027 (3,619): **not confirmed** (second reading -9 m). Car P049 (8,938): unreadable (the second window ended
  before the mouth).

## Third witness (the 360-degree lap, `data/film_alignment_lap360_2025.csv`, read where it overlaps)

- **It agrees with the map** for the spacing at Glencrutchery Road (10-13 m/s steady), Kirk Michael and Crosby (apart
  from Kissacks Lane and Cherry Tree Drive, where it implies 37 m/s: map stations in doubt).
- **It confirms the audit's tramway point is wrong:** the rails cross at 49,644, not 49,159.
- **Lezayre war memorial:** the 360 lap and a second-pass reader both put it about 8 m before the Lezayre Church Road
  mouth, not 24 m: map placement.
- **Not settled by it:** St Ninian's 383 (the car is stopped there), Ballig Bridge 12,985 and the service mouths at
  33,021 and 33,242 (not read in the 360 lap).

## Stretches still unsettled

- Glencrutchery Road 60,039-60,594 (2023).
- 5,463, 8,433-8,938 (rural service mouths) and 22,400 (2023).
- The Milntown run 34,137-37,148: the first readings are kept by tie-break, but each rests on one timing (2023).
- Glen Vine 6,310 (car).
