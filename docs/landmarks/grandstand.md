# TT Grandstand, scoreboard, race control tower and timekeepers' box (about 60,400-60,700 m and 0-150 m)

Review, research and remodel, 15 Dec 2026 (landmark pass B). Switch: `scenery.remodel_timekeepers` in
`config/course.yaml` (true = the 2023 form of the timekeepers' box; false = the 0.30.0 box, kept in
`config/landmarks.yaml` under `switch: "!remodel_timekeepers"`).

Words: **SEEN** = in a film frame or a photograph; **ESTIMATED** = my judgement or a size scaled by eye.

## Where

- Glencrutchery Road. The grandstand and race control tower are on the left (the pit side) before and after the line.
  The timekeepers' box is on the right just after the line (60,640 m R).
- 2023 onboard (`work/video_2023`): 1262-1266 s, with frames at 60,400, 60,480, 60,550, 60,620 and 60,680 m.
  2025 onboard (`work/video_harrison`): 0:14.5 and frames at 60,480 and 60,620 m.

## What each part is today (research)

- **Race control tower:** already remodelled on 13 Dec 2026 (sponsor front, glazed floors, roof rail). It reads right
  in the before renders, so this pass leaves it alone.
- **Scoreboard:** the old manual scoreboard across the road was dismantled in November 2020. A replacement got planning
  approval in 2022 but is on hold over its cost. Since 2022, temporary digital screens have shown the timings.
  Sources: Manx Radio (20 Mar 2024), IOM Today (29 Aug 2025 and 5 Sep 2026), gov.im (2018 plans), iomttraces (Oct 2020).
  The model already keeps `scoreboard` off and draws the big screen (`big_screen`). That is correct for the modern
  look, so nothing changed.
- **Grandstand:** photographs from 2023-2025 (Geograph 7993065 and 8155090, CC BY-SA 2.0) show white-painted lower
  walls and numbered hospitality boxes along the front. They are not modelled (open, below).
- **Timekeepers' box:** a two-storey clad box on the right just after the line.
  - SEEN in the 2023 onboard (1265.3-1265.9 s, frame at 60,680 m):
    - slate blue-grey weatherboard, white corner boards and white-framed windows;
    - a flat roof with a dark fascia standing out over the walls;
    - in race week, a cage of tall white tubular rails a metre off the road face and the approach end, and an
      amber-and-black chequered board on the top corner facing the riders;
    - RST and Monster boards at its foot (these are the hoardings, already drawn).
  - SEEN in a photograph of 6 Oct 2025 (Geograph 8397402, David Dixon, CC BY-SA 2.0): the same cladding, a white
    panelled door on the end facing away from the riders, and white casements.
  - SEEN in the 2025 onboard (0:14.5): a dark clad cabin in the same place.

## Faults in 0.30.0 (renders `b_60550`, `b_60650`, `b_60700`; film `video_2023_at_60680`)

1. The timekeepers' box was a featureless black box: no windows, trims, door, rails or chequer board. Fixed.
2. The left side at 60,430-60,520 m lacks the race-week scaffold stands and the blue lamps. This is the review
   top-20 item 10 and is still open; it is a race-day dressing job, not a landmark model.
3. There is an unexplained brown box at about 40-50 m L after the line (seen in render `b_30`). Not found in this
   pass's scope; open.
4. The grandstand front lacks the white lower walls and the numbered boxes (open).

## What was remodelled (`config/landmarks.yaml`, `pipeline/landmark_models.py`)

- New entry "Timekeepers' box (2023 form)", a `cabin` at 60,640 m R, 4 m beyond the edge:
  - 6.0 x 4.6 m, two floors, in `steel_grey` (standing in for the slate blue-grey in sun), with a `slate_dark` flat
    roof (0.28 m) overhanging 0.35 m;
  - white-framed casements, one down and two up on the road face and the approach end;
  - a white door on the far (departure) end and white corner boards;
  - the rail cage: 6 bars to 2.4 m, 0.9 m out, running 3 m past the box;
  - a 4 x 4 chequer board, 0.7 m, amber and black, on the approach face's top corner.
- New `cabin` options in `pipeline/landmark_models.py` (all generic): `framed_windows`, `doors`, `trim_look`, `rails`
  and `chequer`.
- ESTIMATED: the sizes, the rail height and bar count, the colour, the station (+-20 m), and the windows on the faces
  the films do not show.

## Cost (section builds `lmb_gs` on and `lmb0_gs` off)

See "Measured cost" at the end of this file.

## Renders

All under `C:/Users/cp-s/AppData/Local/Temp/claude/s/329598778768/scratchpad/landmarksB/`:

- Before: `before/b_60450.png`, `before/b_60550.png`, `before/b_60650.png`, `before/b_60700.png`,
  `before/b_60700_--ahead-60.png`, `before/b_30.png`.
- After: `after/a_60650.png`, `after/a_60620_--triple.png`, `after/a_60668_--ahead12.png` (close-up of the box), and
  the comparison sheet `after/sheet_gs_ba.jpg`.
- Film: `film/f23/video_2023_at_60620.jpg`, `film/f23/video_2023_at_60680.jpg`, `film/fh/video_harrison_at_60620.jpg`,
  and the crops `film/crop_tk.png` and `film/crop_gs.png`.
- Reference photographs (reference only, not in the repo): `web/geo_8397402.jpg` (the box), `web/geo_7993065.jpg` and
  `web/geo_8155090.jpg` (the grandstand).

## Open items

- The race-week scaffold stands and blue lamps on the left at 60,430-60,520 m (top-20 item 10).
- The brown box at about 40-50 m L.
- The grandstand's white lower walls and numbered boxes.
- When the new scoreboard is built, switch `scoreboard` back on with its new form.

## Measured cost

Section builds `lmb_gs` (59.95-60.78 km, switch on) and `lmb0_gs` (switch off), the same config otherwise;
`tools/view_budget.py` at a 50 m step, plus a count of the scenery.obj faces within 25 m of the box.

- The box itself: +302 triangles and +2 objects (Buildings). The finder places it at 60,685 m R, 10.5 m from the
  centre line (the 0.30.0 box stood in the same place). That matches the film frame at 60,680 m.
- Whole section: 389 objects and 604,226 triangles, against 387 and 603,978 switched off.
- Worst 180-degree view: 288 objects (+1) and 492,483 triangles (+204).
- The lap's worst view in v0.30.0 was 1,244,715 triangles and 891 objects (budgets 1.5 M and 1,200), so the change leaves the worst view inside the budget with room to spare. There are no new textures: the new branding panels go into the existing `bld_brand` atlas, which stays 2048 x 2048.

## Start-line crowd behind the pit wall (`crowds.yaml start_finish.behind_wall.waist_up`, on)

- 0.33.0 warned "film stretch 30-69 L: 100 heads in the film, 58 placed, none seen from the saddle". Cause: the
  step behind the wall was raised only until the back row's chest (1.25 m) cleared the 1.4 m wall, so a rider saw
  heads only and the sight test counted none. SEEN (2023 onboard 13.9-14.4 s): the crowd shows from the waist up.
  Fix: raise the step until 0.95 m of each person clears the wall. Section build 0-450 m: 30-69 L 100 placed, 100
  seen; every stretch to 450 m seen; no film-stretch warnings. Off: `waist_up.enabled: false` or `CROWD_SF_WAIST=0`.
- ESTIMATED: the wall height of 1.4 m (the film suggests nearer 1.1 m). Cost: none (same people, higher step).
- Sheet: `startnook/after/sheet_start.jpg`.


## T-094 (19 Dec 2026): the start straight's dark sponsor structure off the service road (`scenery.objects_off_roads_t094`)

The cabin "Start straight tower (sponsor front)" at map station 60,782 R stood on the service road that leaves the
right at the end of the lap (lap 0.40.7 `walls_on_pad`: Buildings_001, 7.5 m high, rows "0-60789 R"). SEEN Harrison
2025 15.5-17.5 s: past the start on the right, the big screen on its stand, then the tall dark structure with the Arai
front, passed at 17.5 s (about +30 m by that film's loose alignment here); 2023 onboard 11.3-11.6 s: nothing tall in
the service road's mouth. Now at station_ref 10 (same size and look; `false` = the entry at 60,782). On the lap's
geometry its footprint is 1.3-4.3 m clear of the service road's tarmac for any station between 7 and 13. ESTIMATED: the
station (+-20 m, as before). The section builds cannot show it (a section has no lap wrap); the lap must.
