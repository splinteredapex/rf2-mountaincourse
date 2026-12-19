# Direction signs, street-name plates and place-name signs against the onboard films (14 Dec 2026)

Chris, 14 Dec 2026: "Review our directional place name signs. We're using black text on a white plaque on the signposts
directing to other towns etc but they're not true to real life, I don't think. Review our usage of these and remove any
that don't belong. Only keep signage that is confirmed in any real life onboard footage." His example: at the Jubilee
Oak (Braddan, 2.6 km) a white pointed fingerpost reading "Kirk Michael (A1)" stands on a grey pole by the stone wall:
"It's not there in real life and it's also not the way to Kirk Michael!"

Data: `data/direction_sign_audit.csv` (one row per sign the 0.22.0 rules drew, plus the real direction signs the films
show that the build lacks). Switch: `config/signs.yaml` `direction_audit.mode` (`film`, the default from now: only rows
with verdict `keep`, or `add` with their text, are drawn; `rule`: as 0.22.0). Code: `pipeline/signs.py`
(`audit_rules`, `street_plate`), `pipeline/sign_faces.py` (`draw_direction`, style `green`).

## What the rules did (0.22.0)

`build/lap/signs.csv` of 0.22.0 lists 167 such signs: 60 direction flags, 93 street-name plates, 14 place-name signs.

- **Direction flags** (`junction_rules`): at every mapped mouth of an A or B road (OSM route number), two white flags
  with black text, one for each direction of traffic. The destination was chosen by rule (`destination`): the biggest
  town or village 2.5-15 km away within 50 degrees of the side road's bearing over its **first 25 m**. A side road's
  first 25 m say little about where it goes, so the names were often wrong: "Kirk Michael (A1)" at Braddan (the A1
  there is the Peel road; Kirk Michael lies the course's own way, 20 km on), "Castletown (A5)" from Quarterbridge
  is right only by chance, "Glen Vine (A47)" at St Ninian's, "Onchan" on the B61. Not one text came from a film or a
  photo. The white flag with black text is the non-primary design; the films show green primary-route signs at most
  A-road junctions on the course.
- **Street-name plates**: at every named mapped mouth in a 20/30 zone, a white plate on two short legs, from OSM.
- **Place-name signs**: at each mapped 20/30/40 zone boundary, the nearest Overture locality, both ways (one "Union
  Mills" at 58.2 km, near Hillberry, where the nearest locality point happened to be Union Mills).

## How each was checked

For every sign: three crops of the 2023 onboard (`work/video_2023`, 2560 x 1440, the full frame, not the 960 px survey
frames) on the sign's side, at the film times where the bike is 30, 18 and 8 m before the sign's station (station to
film time through `film_survey.Alignment`, as `tools/film_survey.py frame`), and a contact sheet of the 2023 and
Harrison 2025 films at 40 and 18 m before each group. Harrison's camera is low on a sidecar and leans hard: it rarely
shows the verge, so the 2023 film is the evidence. Where a plate or sign showed, a zoomed crop at full resolution
confirmed what it is. The film survey's `road_sign` rows (`data/roadside_survey.csv`) were checked the same way and
found the direction signs the build lacks. Sheets and crops stay in the scratchpad (never committed).

Verdicts: `SEEN` (a sign of this kind at this station and side), `NOT_SEEN`, `UNCLEAR` (something small that may be a
plate; not kept, per Chris's rule), `SEEN_TEXT_UNREADABLE` (a real direction sign, its text not legible at 2560 x 1440
with the motion blur at race speed).

## Result

| kind | in 0.22.0 | kept | removed | added (drawn) | seen but not drawn (text unreadable) |
| --- | --- | --- | --- | --- | --- |
| direction flags | 60 | 0 | 60 | 0 | 12 |
| street-name plates | 93 | 5 | 88 (7 of them UNCLEAR) | 0 | 0 |
| place-name signs | 14 | 0 | 14 | 0 | 0 |

**Direction flags: all 60 removed.** None of the rule texts can be confirmed, and Chris's Jubilee Oak example is wrong
in place and in destination. At 11 places the 2023 film does show a real direction sign (12 signs), mostly not where the rules
put one: green primary-route advance signs on two posts (1,773 m L; 2,456 m L before Braddan Bridge; 7,399 m L before
Crosby, three stacked panels; 12,359 m L before Ballacraine; 27,329 m L before Ballaugh), green flag-type signs
(20,333 m L at Ballaleigh Road, low on the wall; 22,755 m L; 24,251 m R, two on posts on the bank; 6,450 m R at Glen
Vine), and white fingerposts with arms (20,333 m R at Brandywell Road; 36,448 m R; 41,029 m R behind the one-way sign).
Their text is not legible in the film, so per the rule "if you can't confirm a sign's text from a film, don't draw it"
they are rows with verdict `add_when_text_known`, not drawn. A row becomes drawn when its `text` (`Place|A1`) is filled
in from a photo and its verdict set to `add`; `style` picks green (primary route: white text, yellow route number) or
white (local: black text).

**Street-name plates: 5 kept**, each confirmed in a zoomed 2023 frame:

| station | side | road (OSM) | what the film shows | film time |
| --- | --- | --- | --- | --- |
| 124 | R | Mountain View | white plate, black text in two lines, on the face of the low garden wall at the corner | 16.20 s |
| 219 | R | Park Avenue | white plate on two short legs at the back of the mouth | 18.22 s |
| 1,702 | L | Alexander Drive | white plate low on the wall by the stop sign at the mouth | 44.96 s |
| 5,965 | R | Ballagarey Road | long white plate on the wall at the corner | 140.40 s |
| 7,498 | R | Eyreton Road | white plate on two short posts at the corner, Crosby crossroads | 163.61 s |

What they look like (SEEN): white plates with black capitals and no coloured border, about 1-1.5 m long and 0.2-0.35 m
high (estimated from the kerb and wall heights), either fixed low on a garden or boundary wall (lower edge about
0.4-0.6 m) or on two short legs at the corner (lower edge about 0.45 m), square to the side road and readable from the
course. The build's plate face (white, black capitals, the Manx name in italics beneath where OSM has one) matches;
the kept rows set the lower edge from the film (0.40-0.55 m, was 0.55 m for all) and the wall-mounted ones stand
1.0 m from the road edge (was 1.4 m). Text: the OSM name (the films cannot read it; the plates at 124 m and 219 m have
two lines, which fits an English and a Manx line where OSM has none: ESTIMATED).

Seven more show something small that may be a plate (6,433 L; 7,511 L; 23,448 R; 23,463 L; 23,514 L; 32,035 R;
60,344 R): `UNCLEAR`, not kept. Three were other boards (3,861 R a notice; 60,099 R gate notices; 1,084 L a post sign).

**Place-name signs: all 14 removed.** None of the films shows a place-name sign at the stations the rule chose (the
mapped speed-limit changes); the real village signs are not yet placed from any film.

## Before and after

Jubilee Oak, Braddan, from 2,590 m (offline render, `tools/render_offline.py`): 0.22.0 shows the white "Kirk Michael
(A1)" flag on its grey pole by the wall; the section build `sgaudit_braddan` (2.4-3.3 km, mode film) has none, as the
2023 film (73.9-76.7 s). Crosby crossroads from 7,470 m: the Eyreton Road plate on legs stays; the two "Onchan (A23)" and
"Castletown (B35)" flags are gone.

## Text from Geograph photos (14 Dec 2026)

Chris, 14 Dec 2026 (card): read the signs' text from Geograph photos (geograph.org.uk, CC BY-SA 2.0), as reference
for text, layout and colour only; no image is committed, each photo is credited in the row's notes. Search: the
Geograph syndicator (JSON) by grid reference and by words ("sign", "signpost", "fingerpost", "junction", "TT Course",
"TT Lap", place names) within 300-900 m of each station; every photo that could show the sign was looked at, and the
sign zoomed where one showed. Downloads stayed in `work/geograph/` (not committed).

| station | side | sign (film) | text | source | verdict |
| --- | --- | --- | --- | --- | --- |
| 1,773 | L | green map-type advance sign, Quarterbridge (2023 film 47.2 s) | ahead (airport) Castletown / The South (A5); left Douglas; right Peel (A1); double roundabout | Geograph 2389976, David Dixon, 27 Apr 2011 | **add** (drawn) |
| 2,456 | L | green map-type sign, mini-roundabout, white panel beneath, Braddan | left Peel A1; upper right hospital H, A&E, A6 | Google Street View May 2017 (Chris) | **add** (drawn) |
| 6,450 | R | green flag at the Glen Vine mouth | - | 1883772 (2010) and 7602953 (2023) show the mouth, not the sign | open |
| 7,399 | L | three-panel green advance sign before Crosby | - | none found | open |
| 12,140 | L | green stack sign, the last before Ballacraine crossroads (2023 244.4 s) | up Peel A1; left Castletown A3; right Ramsey A3 / Kirk Michael | Google Street View Apr 2010 (Chris) | **add** (drawn) |
| 12,359 | L | green sign in the field corner AFTER the Ballacraine turn (A3) | - | none found (7603610, 1854535 face the other way) | open |
| 20,333 | L / R | green flag on the wall; white two-arm fingerpost (Barregarrow crossroads) | - | none found near the crossroads (8396936-8 miss it) | open |
| 22,755 | L | green sign at the wide mouth | - | none found (5743100 misses it) | open |
| 24,251 | R | two green flags on the bank, Rhencullen | - | 1883634 (2010) and 5551002 show the bank without them | open |
| 27,329 | L | green stack sign with a white panel and a roundel, before Ballaugh | - | 1883679 (2010) and 5743193 (2018) show no green sign there | open |
| 36,448 | R | white fingerpost at an opening, Lezayre Road | perhaps the Millennium Way footpath (5724839, Ian S, 2018, meets Lezayre Road here) | text not seen | open |
| 41,029 | R | white fingerpost behind the blue keep-left sign, after the Gooseneck | - | 4618651 shows the track gate, not the post | open |

The Quarterbridge sign is drawn by a new face, `direction_map` (`sign_faces.draw_direction_map`, style `green_map` in
the CSV; TSRGD map-type advance sign): green, white border, the ahead destinations on top with the airport symbol,
the junction map beneath (a double roundabout here: the driver enters the left ring, ahead leaves the right one) and
the left and right names under their arms, route numbers yellow in brackets. The text format is
`ahead=plane:Castletown;The South|A5 / left=Douglas / right=Peel|A1 / symbol=double_roundabout`. Size from the layout
at the urban x-height (about 1.8 x 1.0 m, ESTIMATED from the photo); lower edge 1.0 m (ESTIMATED). The film (2023) and
the photo (2011) show the same layout; the text is the 2011 text (ESTIMATED unchanged).

## Braddan and Ballacraine from Chris's Street View screenshots; parish welcome signs (14 Dec 2026)

Chris sent Google Street View screenshots (reference only: not committed, not copied into assets).

- **Braddan, 2,456 m L** (May 2017; 2023 film 70.9 s shows the same pair): a green map-type sign, a mini-roundabout
  drawn as a white three-armed Y (`symbol=mini_roundabout_y`), "Peel" with a yellow "A1" on the left arm, the hospital
  H square, a red A&E panel and a yellow "A6" on the upper-right arm (`hospital:`), route numbers without brackets.
  Size about 1.47 x 1.30 m (`x=0.095`), on two grey posts on the bank behind the low wall (mount `behind_wall`, 2.0 m
  beyond the road edge): ESTIMATED from the screenshot.
- **Parish welcome sign beneath it** (Chris: "These are used around the island when crossing parish boundaries"):
  kind `parish_welcome`, text `Braddan / Failt Erriu dys Braddan`, mount `under_direction` (the same posts, as wide as
  the green sign, 0.8 its height, lower edge 1.6 m). Face `sign_faces.draw_parish_welcome`: white panel, thin blue-grey
  double border with corner scrolls, "Welcome to" in dark blue serif, the name in blue serif capitals, the Manx line
  beneath; the emblem is a plain stylised shield of our own, not the parish crest (ESTIMATED). Switch:
  `config/signs.yaml` `parish_welcome.enabled`. Others stand on two posts of their own (`size_m`, `lower_edge_m`).
- **Film survey for other parish signs**: a detector run over the whole 2023 lap (every 2nd frame: white low-saturation
  rectangles with dark blue lettering, tracked over 4+ samples) and over Harrison 2025, plus contact sheets at Union
  Mills, Greeba Bridge, Glen Helen, Ballaugh, Ramsey and Governor's Bridge. The 2023 run found the Braddan panel and no
  other welcome sign; the Harrison run is swamped by the sidecar's own bodywork (a bolt on the red fairing) and missed
  even Braddan, so it proves nothing. Per the films-only rule only Braddan is placed. Still to check: the other
  boundaries in a third film or from Chris's screenshots (race-day padding and boards may hide them in June films).
- **Ballacraine stack sign, 12,140 m L** (Apr 2010; 2023 film 244.4 s, passed about 244.8 s): the 12,359 L row is a
  different sign, after the turn on the A3. Three panels, `up|Peel|A1|tourist // left|Castletown|A3|plane //
  right|Ramsey;Kirk Michael|A3|heritage` (style `green_stack`, face `draw_direction_stack`, about 1.76 x 1.57 m at
  `x=0.09`, lower edge 1.2 m: ESTIMATED). Emblems are plain shapes of our own (red roundel with a white star, the plane,
  a brown square with a white V). The 2010 white "The Story of Mann" panel beneath is not drawn: the 2023 film shows a
  blue panel there instead (text not readable). Text assumed unchanged since 2010 (ESTIMATED).
- **Ballacraine 30 terminals** (Apr 2010, yellow backing boards both sides): match the kept 12,203 L / 12,213 R pair of
  `data/sign_audit.csv` (2023 film 246.5 s); no change.
- **Orange corner-approach boards before Ballacraine** (Sept 2010, one each side, the right one reads "BALLA CRAINE"):
  these are the old TT corner name boards. The 2023 film (240.6-243.1 s, 11,880-12,040 m) shows none there, so
  none are added. Note: the rule-made 2024-style corner board at 12,090 L (`data/corner_boards.csv`, ESTIMATED) is not
  in the 2023 film either; the corner boards are outside this audit.

## Still to do

1. Read the 9 real direction signs still open (table above) from Chris's screenshots or a later photo: the
   advance signs at Crosby, after Ballacraine (12,359) and Ballaugh are big and rider-facing, and a regular would miss them.
2. Place the real village name signs (Crosby, Glen Vine, Kirk Michael, Ballaugh, Sulby, Ramsey) where a film shows
   them, likely at the speed-limit terminals; none found in this pass.
3. Re-check the seven UNCLEAR plates with a second film or a photo.
