package com.splinteredapex.logger

import android.content.Context
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.os.Handler
import android.os.HandlerThread
import android.os.SystemClock
import org.json.JSONArray
import org.json.JSONObject

/**
 * Accelerometer, gyro, magnetometer, barometer and orientation at the fastest rate the phone allows
 * (about 200 to 400 Hz on a Pixel). Written gzipped to sensors.csv.gz.
 * Columns: t_ns, sensor, x, y, z, w (w only for the orientation quaternion).
 * Units: ACC m/s^2, GYR rad/s, MAG uT, BARO hPa (in x), GRV unit quaternion (x, y, z, w).
 * Axes are the phone's own: x to the right of the screen, y to the top, z out of the screen.
 */
class MotionSensors(context: Context, session: Session) : SensorEventListener {

    private val sm = context.getSystemService(SensorManager::class.java)
    private val out = session.text("sensors.csv.gz", "t_ns,sensor,x,y,z,w", gzip = true)
    private val meta = session.text("sensors_info.csv", "sensor,name,vendor,max_range,resolution,min_delay_us")
    private val thread = HandlerThread("sensors")
    private val counts = IntArray(5)
    private var lastRateNs = 0L
    private val sb = StringBuilder(128)
    private val gaps = Array(5) { GapTracker() }
    /** Sensor timestamp minus elapsedRealtimeNanos at delivery, first event: proves the shared t_ns clock. */
    @Volatile private var clockOffsetNs: Long? = null

    private val wanted = listOf(
        Sensor.TYPE_ACCELEROMETER to "ACC",
        Sensor.TYPE_GYROSCOPE to "GYR",
        Sensor.TYPE_MAGNETIC_FIELD to "MAG",
        Sensor.TYPE_PRESSURE to "BARO",
        Sensor.TYPE_GAME_ROTATION_VECTOR to "GRV",
    )

    fun start() {
        thread.start()
        val h = Handler(thread.looper)
        val accDelayUs = sm.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)?.minDelay ?: 0
        for ((type, tag) in wanted) {
            val s = sm.getDefaultSensor(type) ?: continue
            meta.line("$tag,${s.name.replace(',', ' ')},${s.vendor.replace(',', ' ')},${s.maximumRange},${s.resolution},${s.minDelay}")
            val ok = if (type == Sensor.TYPE_GAME_ROTATION_VECTOR) {
                // Same period as the accelerometer, no batching, so orientation isn't delivered in bursts.
                val periodUs = maxOf(accDelayUs, s.minDelay, 0)
                sm.registerListener(this, s, periodUs, 0, h)
            } else {
                sm.registerListener(this, s, SensorManager.SENSOR_DELAY_FASTEST, h)
            }
            AppLog.i("Sensor $tag registered=$ok minDelay=${s.minDelay} us")
        }
        meta.flush()
    }

    fun stop() {
        sm.unregisterListener(this)
        thread.quitSafely()
        runCatching { thread.join(2000) }
        Live.accHz = 0; Live.gyrHz = 0; Live.magHz = 0; Live.baroHz = 0; Live.rotHz = 0
    }

    override fun onSensorChanged(e: SensorEvent) {
        val idx: Int
        val tag: String
        when (e.sensor.type) {
            Sensor.TYPE_ACCELEROMETER -> { idx = 0; tag = "ACC" }
            Sensor.TYPE_GYROSCOPE -> { idx = 1; tag = "GYR" }
            Sensor.TYPE_MAGNETIC_FIELD -> { idx = 2; tag = "MAG" }
            Sensor.TYPE_PRESSURE -> { idx = 3; tag = "BARO"; Live.pressureHpa = e.values[0] }
            Sensor.TYPE_GAME_ROTATION_VECTOR -> { idx = 4; tag = "GRV" }
            else -> return
        }
        counts[idx]++
        if (clockOffsetNs == null) clockOffsetNs = e.timestamp - SystemClock.elapsedRealtimeNanos()
        val gap = gaps[idx].add(e.timestamp)
        if (gap > 1_000_000_000L) {
            // Seen on the game rotation vector: the sensor HAL pauses. Note it and keep going.
            AppLog.i("Sensor $tag gap of ${gap / 1_000_000} ms at t_ns=${e.timestamp}")
            Live.lastError = "Warning: $tag paused for %.1f s".format(gap / 1e9)
        }
        val v = e.values
        sb.setLength(0)
        sb.append(e.timestamp).append(',').append(tag).append(',').append(v[0])
        if (v.size >= 3 && idx != 3) sb.append(',').append(v[1]).append(',').append(v[2]) else sb.append(",,")
        if (idx == 4 && v.size >= 4) sb.append(',').append(v[3]) else sb.append(',')
        out.line(sb.toString())

        if (e.timestamp - lastRateNs >= 1_000_000_000L) {
            if (lastRateNs != 0L) {
                Live.accHz = counts[0]; Live.gyrHz = counts[1]; Live.magHz = counts[2]
                Live.baroHz = counts[3]; Live.rotHz = counts[4]
            }
            counts.fill(0)
            lastRateNs = e.timestamp
        }
    }

    /** Per-sensor gap summary for run.json. A gap is an interval over 5 times the median interval. */
    fun summary(): JSONObject {
        val j = JSONObject()
        for ((i, pair) in wanted.withIndex()) {
            val g = gaps[i]
            if (g.count == 0L) continue
            j.put(pair.second, g.toJson())
        }
        clockOffsetNs?.let { j.put("clock_offset_ns", it) }
        j.put("clock_note", "clock_offset_ns = sensor timestamp - elapsedRealtimeNanos at delivery; a few ms means the same t_ns clock")
        return j
    }

    /**
     * Tracks intervals without storing them: the median comes from the first 2,000 intervals,
     * then every later interval over 5x that median counts as a gap.
     */
    private class GapTracker {
        var count = 0L
        var firstNs = 0L
        var lastNs = 0L
        private val sample = LongArray(2000)
        private var sampled = 0
        private var medianNs = 0L
        private var gapCount = 0L
        private var gapTotalNs = 0L
        private var maxGapNs = 0L
        private var maxGapAtNs = 0L
        private val longGaps = ArrayList<Pair<Long, Long>>() // (t_ns at end of gap, length), over 1 s, first 50

        /** Adds a timestamp; returns the interval when it counts as a gap, else 0. */
        fun add(t: Long): Long {
            count++
            if (firstNs == 0L) { firstNs = t; lastNs = t; return 0 }
            val dt = t - lastNs
            lastNs = t
            if (dt <= 0) return 0
            if (sampled < sample.size) {
                sample[sampled++] = dt
                if (sampled == sample.size) medianNs = sample.sorted()[sample.size / 2]
                return 0
            }
            if (medianNs > 0 && dt > 5 * medianNs) {
                gapCount++; gapTotalNs += dt
                if (dt > maxGapNs) { maxGapNs = dt; maxGapAtNs = t }
                if (dt > 1_000_000_000L && longGaps.size < 50) longGaps += t to dt
                return dt
            }
            return 0
        }

        fun toJson(): JSONObject {
            val med = if (medianNs > 0) medianNs else if (sampled > 0) sample.copyOf(sampled).sorted()[sampled / 2] else 0L
            val span = (lastNs - firstNs) / 1e9
            val j = JSONObject()
            j.put("events", count)
            j.put("duration_s", Math.round(span * 10) / 10.0)
            j.put("mean_hz", if (span > 0) Math.round((count - 1) / span * 10) / 10.0 else 0.0)
            j.put("median_interval_ms", med / 1e6)
            j.put("gaps_over_5x_median", gapCount)
            j.put("gap_time_s", Math.round(gapTotalNs / 1e7) / 100.0)
            j.put("max_gap_ms", maxGapNs / 1_000_000)
            j.put("max_gap_end_t_ns", maxGapAtNs)
            val arr = JSONArray()
            longGaps.forEach { (t, d) -> arr.put(JSONObject().put("end_t_ns", t).put("length_ms", d / 1_000_000)) }
            j.put("gaps_over_1s", arr)
            return j
        }
    }

    override fun onAccuracyChanged(sensor: Sensor, accuracy: Int) {}
}
