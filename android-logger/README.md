# Course Logger (Android)

Records a drive of the course from your car, for the v2 "GPS-logged laps" build.

## Install on your Pixel (once, about 2 minutes)

1. On the phone, open **https://github.com/splinteredapex/rf2-mountaincourse/releases/tag/logger-latest**
   (sign in to GitHub if asked).
2. Tap **SplinteredApex-Logger.apk**. When Chrome asks, allow it to install unknown apps.
3. Open **Apex Logger** and follow its prompts: Precise location, "Allow all the time", notifications,
   and no battery optimisation. If you skip one, a "Permissions needed" card offers it again.
4. Optional: Settings > System > Developer options > **Force full GNSS measurements** on.
   The app already asks for full tracking itself; this is a belt-and-braces extra. (Developer options: tap Build number 7 times.)

New versions install over the old one from the same link. Runs already recorded are kept.

## What it records

| File | Contents | Rate |
| --- | --- | --- |
| `location.csv`, `track.gpx` | Phone GNSS fix: lat, lon, ellipsoid and sea-level height (3 decimals), horizontal, vertical, speed, bearing and sea-level accuracy, bearing, satellites used, the fix's elapsed-realtime time and its uncertainty | 1 Hz |
| `gnss_raw.txt` | Raw satellite measurements (GnssLogger format, full tracking on), including carrier frequency and accumulated-delta-range state, for post-processing to RINEX | 1 Hz |
| `nmea.txt` | Every NMEA sentence from the GNSS chip (`t_ns,utc_ms,sentence`): its GGA height is a cross-check on rounded fix heights | about 1 Hz per sentence type |
| `sensors.csv.gz` | Accelerometer, gyro, magnetometer, barometer, game rotation vector (registered at the accelerometer's rate, no batching) | about 40 to 470 Hz |
| `sensors_info.csv` | Each sensor's name, vendor, range, resolution and minimum interval | |
| `external_raw.ubx`, `external_fix.csv` | RTK receiver stream and parsed fixes, if one is connected | up to 10 Hz |
| `ntrip_rtcm.bin` | RTK corrections received, kept for reprocessing | |
| `events.csv` | Start, stop, settle windows (`SETTLE_START`, `SETTLE_END`, labelled `start` or `stop`) and every Mark tap, each with the latest fix: lat, lon, speed, accuracy and fix age | |
| `run.json` | Device, settings, run notes (mount, tilt, direction, windows, fan, air intake, car), GNSS capabilities and supported signals, and at stop: GNSS quality (height rounding, carrier-phase valid %, cycle slips a minute, L5 seen, signals by band) and a per-sensor gap summary | |

Every row has `t_ns`, one shared phone clock (`SystemClock.elapsedRealtimeNanos`), so all files line up exactly.
Columns are only ever added at the end of a file, never renamed or removed, so older imports keep working.

## Accuracy, honestly

- **Phone only**: layout ±3 to 5 m, height ±5 m. Good for the speed trace, braking points and broad hills.
  The barometer gives a smoother relative height profile (`h_baro_fused_m` after import). Not good enough for crests or camber.
- **Phone raw data, post-processed**: possibly sub-metre. Experimental.
- **u-blox ZED-F9P + roof antenna + NTRIP corrections**: ±1 to 2 cm. This is what the road surface needs.

## With an RTK receiver

- **USB**: plug the F9P into the phone with a USB-C OTG cable. Choose *USB* in Setup. Leave
  "Set u-blox to 10 Hz with raw data" ticked: it sets 10 Hz plus raw output in RAM only, so nothing on the receiver is changed permanently.
- **Bluetooth**: pair the receiver in Android settings, choose *Bluetooth serial*, then pick the device.
  Configure its rate and messages in u-center first (Bluetooth links are slow, 5 Hz NAV-PVT + GGA is safe).
- **Corrections**: tick NTRIP and enter the caster host, port, mountpoint, username and password from your correction provider.
  The card turns green at **RTK FIXED**. Don't trust a run that's mostly "RTK float".

## Driving checklist

1. Mount the phone rigidly. Set the **Run notes** picks (mount, tilt, direction, windows, fan, air, car). They're remembered, so only change what's different.
2. Before starting, check the Phone GNSS card: **±5 m or better** (green) and **L5 seen: yes**. If L5 says no, the reason is shown under it.
3. Tap **Start recording**, then stay parked with a clear sky view while **Settling** counts down 60 s.
4. Drive at road-legal speeds. Tap the big **Mark point** button at landmarks: the phone vibrates to confirm.
   Long-press it to add a label (junction, bump, crest...).
5. At the end, park with a clear sky view and tap **Stop recording > Park and settle**: it records 60 s more, then stops by itself.
6. **Recorded runs > Share** sends the .zip to Google Drive or email.
7. On the PC: `python pipeline/import_drive.py run_YYYYMMDD_HHMMSS.zip`

## Checking a new version

Record a 2-minute test drive or walk with a few Mark taps, then run

```
python pipeline/check_run.py run_YYYYMMDD_HHMMSS.zip
```

It checks the heights and accuracies have decimals, the marks and settle windows are in `events.csv`,
`run.json` holds the capabilities, gap summary and run notes, L5 is yes or no with a reason, and every file shares the `t_ns` clock.
It prints no coordinates. Never commit a recording.

The Mountain Course is a public road: drive both directions and both lanes where safe, then the
pipeline averages the runs and offsets them to the centreline.

## Post-processing phone raw data

```
python pipeline/phone_raw_to_rinex.py data/drives/<run>/raw     # writes phone.obs (RINEX 3.03)
```

Process `phone.obs` in RTKLIB against a base station's RINEX for the same time.
For the F9P, convert `external_raw.ubx` with RTKLIB `convbin`.

## Building it yourself

GitHub Actions builds the APK on every push that touches `android-logger/`
(workflow `.github/workflows/android-logger.yml`). No Android tools are needed on your PC.
The signing key in `keystore/` is a public debug key, not a secret. It is fixed so updates install over each other.
