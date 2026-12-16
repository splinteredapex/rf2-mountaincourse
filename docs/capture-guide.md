# Capturing drives with the phone logger

The pipeline stitches and averages any number of runs. They can be partial, overlap, and go in
either direction, on different days. More passes over a stretch means a better profile.

## What the phone can and cannot give

- **Can:** the height profile along the road (hills, crests, dips) from the barometer, levelled by GPS.
- **Can, with care:** changes in crossfall (camber and banking) from the accelerometer and gyro, MEASURED on the
  13 Dec runs (`docs/crossfall.md`). Only where a stretch is driven **both ways**, only for features of about 3 % or
  more lasting 80 m or longer, and only relative to an assumed 2.5 % crown. One direction alone was too noisy to use.
- **Cannot:** the absolute crown, road width or lane position. Phone GPS is only good to 3 to 5 m sideways.

## Recording for crossfall (adds about 5 minutes a run)

1. **Phone in a rigid mount and never touched during a run.** A moved phone ends the crossfall for that run.
2. **Parked in both headings, at the start and at the end:** 30 s still, turn the car round on the same spot,
   30 s still. Half the sum gives the phone's mount angle, and so the absolute crown. Start against end shows
   whether the mount slipped.
3. **Car-park circles, once a day:** left and right circles at two steady, gentle speeds on the same flat spot (about
   3 minutes), only in an empty car park where it is allowed and safe. Banking cancels there, so they measure the
   car's body roll, today the largest unknown (2.6 +/- 5.9 %/g) and the main reason no measured banking is used yet.
4. **Every stretch both ways, in one session, in the middle of your lane.** Half the difference of the two
   directions is the tilt free of the mount and the crown. Near the centre line the car sits across the crown.
5. **Keep moving where traffic allows.** The 100 m either side of a stop on the course cannot be used for crossfall.
   If traffic stops you at a place that matters, drive that place again.
6. Places asked for now: **Crosby to Ballacraine (map 7,600-12,250 m) in the race direction** (only driven the other
   way; it includes Appledene), and **Bray Hill bottom, Selborne Drive and the approach to Braddan Bridge both ways**.

`tools/car_run_crossfall.py` does not read the parked or circle recordings yet: that is added when the first ones arrive.

## How to drive it

1. **Three passes or more over every stretch, in both directions.** The barometer lags slightly,
   which shifts a crest along the direction of travel. Opposite directions cancel that.
2. **Overlap partial runs by at least 500 m.** The overlap is what ties them together.
3. **Start recording, then wait 60 seconds before moving.** Do the same before stopping.
   GPS height needs time to settle and this gives the barometer a baseline.
4. **Windows closed, sunroof closed, fan on one constant setting.** Opening a window or changing
   the fan changes cabin pressure, which the barometer reads as a height change.
5. **Steady 30 to 40 mph where safe and legal.** Slower gives more samples per metre. Avoid hard
   acceleration and braking.
6. **Phone in a rigid mount, same place every run,** with a clear view of the sky (windscreen, not
   the glovebox or a pocket). Put the mount position in Run notes.
7. **Pick a settled day.** Avoid gusty wind and fast-changing weather; both move air pressure.
8. **Tap Mark point at landmarks** (bridge crests, junctions, village signs). I use them to check
   alignment.

## Pilot section

Union Mills to Crosby on the A1, about 5 km. Start a little before Braddan Bridge and finish a
little past Crosby so the ends are fully covered. Six passes (three each way) is a good target.

## Sending the runs

In the app: Recorded runs, Share, and send each .zip. Keep every run, including poor ones; the
pipeline rejects bad samples itself.
