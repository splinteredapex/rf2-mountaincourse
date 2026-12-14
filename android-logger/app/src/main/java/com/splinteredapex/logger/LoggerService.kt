package com.splinteredapex.logger

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.location.LocationManager
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.PowerManager
import android.os.SystemClock
import org.json.JSONObject
import java.util.Locale

/** Foreground service that owns a recording run, so it keeps going with the screen off. */
class LoggerService : Service() {

    private var session: Session? = null
    private var gnss: PhoneGnss? = null
    private var sensors: MotionSensors? = null
    private var external: ExternalReceiver? = null
    private var ntrip: NtripClient? = null
    private var events: Session.TextFile? = null
    private var wakeLock: PowerManager.WakeLock? = null
    private val handler = Handler(Looper.getMainLooper())
    private var startUtcMs = 0L
    private var capabilities: JSONObject? = null
    private var gnssSummary: JSONObject? = null
    private var sensorSummary: JSONObject? = null

    private val endSettle = Runnable { finishSettle(cutShort = false) }

    private val flusher = object : Runnable {
        override fun run() {
            session?.flushAll()
            handler.postDelayed(this, 2000)
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        AppLog.init(this)
        when (intent?.action) {
            ACTION_START -> startRun()
            ACTION_STOP -> requestStop(settle = intent.getBooleanExtra(EXTRA_SETTLE, false))
            ACTION_EVENT -> {
                val kind = intent.getStringExtra(EXTRA_KIND) ?: "MARK"
                val label = intent.getStringExtra(EXTRA_LABEL) ?: ""
                if (kind == "MARK") mark(label) else logEvent(kind, label)
            }
        }
        return START_NOT_STICKY
    }

    private fun startRun() {
        if (session != null) return
        instance = this
        startInForeground()
        val prefs = Prefs(this)
        Live.resetForSession()
        val s = Session.create(this)
        session = s
        Live.sessionName = s.name
        startUtcMs = System.currentTimeMillis()
        Live.startElapsedNs = SystemClock.elapsedRealtimeNanos()

        wakeLock = getSystemService(PowerManager::class.java)
            .newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "apexlogger:run").apply { acquire(6 * 60 * 60 * 1000L) }

        events = s.text("events.csv", "t_ns,utc_ms,gnss_utc_ms,kind,number,label,lat,lon,speed_mps,h_acc_m,fix_age_ms")
        capabilities = runCatching { GnssInfo.capabilities(getSystemService(LocationManager::class.java)) }
            .getOrElse { JSONObject().put("error", it.toString()) }
        AppLog.i("GNSS capabilities: $capabilities")
        writeMeta(s, prefs, end = false)

        try {
            gnss = PhoneGnss(this, s).also { it.start() }
        } catch (e: Exception) {
            Live.lastError = "Phone GNSS: ${e.message}"
            AppLog.i("Phone GNSS failed to start: ${android.util.Log.getStackTraceString(e)}")
        }
        sensors = MotionSensors(this, s).also { it.start() }
        if (prefs.source != ExternalSource.NONE) {
            val ext = ExternalReceiver(this, s, prefs).also { it.start() }
            external = ext
            if (prefs.ntripEnabled) ntrip = NtripClient(prefs, s) { ext.write(it) }.also { it.start() }
        }
        Live.recording = true
        AppLog.i("Recording started: ${s.name}, source=${prefs.source}")
        logEvent("START", "")
        if (prefs.settleEnabled) beginSettle("start")
        handler.postDelayed(flusher, 2000)
    }

    // ---------------- Settle windows ----------------

    private fun beginSettle(phase: String) {
        Live.settlePhase = phase
        Live.settleUntilNs = SystemClock.elapsedRealtimeNanos() + SETTLE_S * 1_000_000_000L
        logEvent("SETTLE_START", phase)
        handler.postDelayed(endSettle, SETTLE_S * 1000L)
    }

    /** Ends the settle window. At stop, a finished window then stops the run. */
    private fun finishSettle(cutShort: Boolean) {
        val phase = Live.settlePhase
        if (phase.isEmpty()) return
        handler.removeCallbacks(endSettle)
        logEvent("SETTLE_END", if (cutShort) "$phase cut short" else phase)
        Live.settlePhase = ""
        Live.settleUntilNs = 0L
        if (phase == "stop") stopRun()
    }

    /** Stop asked for: with settle, wait 60 s parked first; asked again during that wait, stop now. */
    private fun requestStop(settle: Boolean) {
        if (session == null) { stopSelf(); return }
        when {
            Live.settlePhase == "stop" -> finishSettle(cutShort = true)
            settle -> {
                if (Live.settlePhase == "start") finishSettle(cutShort = true)
                beginSettle("stop")
            }
            else -> {
                if (Live.settlePhase.isNotEmpty()) finishSettle(cutShort = true)
                stopRun()
            }
        }
    }

    // ---------------- Marks ----------------

    /** Writes a mark row with the latest fix. Returns the mark number, or 0 if no run is recording. */
    fun mark(label: String): Int {
        if (events == null) return 0
        val n = logEvent("MARK", label)
        AppLog.i("Mark $n ${label.ifEmpty { "(no label)" }}")
        return n
    }

    private fun stopRun() {
        val s = session ?: run { stopSelf(); return }
        handler.removeCallbacks(endSettle)
        Live.settlePhase = ""; Live.settleUntilNs = 0L
        logEvent("STOP", "")
        AppLog.i("Recording stopped: ${s.name}, fixes=${Live.fixCount}, rawEpochs=${Live.rawEpochs}, MB=${Live.bytesWritten / 1_000_000}")
        Live.recording = false
        handler.removeCallbacks(flusher)
        runCatching { ntrip?.stop() }
        runCatching { external?.stop() }
        runCatching { sensors?.stop() }
        runCatching { gnss?.stop() }
        gnssSummary = runCatching { gnss?.summary() }.getOrNull()
        sensorSummary = runCatching { sensors?.summary() }.getOrNull()
        AppLog.i("GNSS summary: $gnssSummary")
        AppLog.i("Sensor gaps: $sensorSummary")
        writeMeta(s, Prefs(this), end = true)
        instance = null
        s.closeAll()
        ntrip = null; external = null; sensors = null; gnss = null; events = null; session = null
        runCatching { wakeLock?.release() }
        wakeLock = null
        stopForeground(STOP_FOREGROUND_REMOVE)
        stopSelf()
    }

    @Synchronized private fun logEvent(kind: String, label: String): Int {
        val e = events ?: return 0
        val number = when (kind) {
            "MARK" -> ++Live.markCount
            else -> 0
        }
        val t = SystemClock.elapsedRealtimeNanos()
        val g = Live.gnssUtcNowMs()?.toString() ?: ""
        val hasFix = Live.lastFixElapsedNs != 0L && !Live.lastLat.isNaN()
        val fix = if (hasFix) listOf(
            "%.9f".format(Locale.US, Live.lastLat), "%.9f".format(Locale.US, Live.lastLon),
            if (Live.speedMps.isNaN()) "" else "%.3f".format(Locale.US, Live.speedMps),
            if (Live.hAcc.isNaN()) "" else "%.3f".format(Locale.US, Live.hAcc),
            ((t - Live.lastFixElapsedNs) / 1_000_000L).toString()
        ).joinToString(",") else ",,,,"
        e.line("$t,${System.currentTimeMillis()},$g,$kind,$number,${label.replace(',', ' ').replace('\n', ' ')},$fix")
        e.flush()
        return number
    }

    private fun writeMeta(s: Session, prefs: Prefs, end: Boolean) {
        val j = JSONObject()
        j.put("format", "splinteredapex-course-log/1")
        j.put("app_version", runCatching { packageManager.getPackageInfo(packageName, 0).versionName }.getOrNull() ?: "")
        j.put("run", s.name)
        j.put("device", "${Build.MANUFACTURER} ${Build.MODEL}")
        j.put("android_sdk", Build.VERSION.SDK_INT)
        j.put("start_utc", Session.isoUtc(startUtcMs))
        if (end) {
            j.put("end_utc", Session.isoUtc(System.currentTimeMillis()))
            j.put("phone_fixes", Live.fixCount)
            j.put("raw_epochs", Live.rawEpochs)
            j.put("external_bytes", Live.extBytes)
            j.put("ntrip_bytes", Live.ntripBytes)
        }
        j.put("time_base", "t_ns columns are SystemClock.elapsedRealtimeNanos, shared by every file")
        j.put("external_source", prefs.source.name)
        if (prefs.source == ExternalSource.BLUETOOTH) j.put("bluetooth_device", prefs.btName)
        j.put("ntrip", if (prefs.ntripEnabled) "${prefs.ntripHost}:${prefs.ntripPort}/${prefs.ntripMount}" else "off")
        j.put("notes", prefs.notes)
        val notes = JSONObject()
        RunNote.entries.forEach { notes.put(it.json, prefs.note(it)) }
        j.put("run_notes", notes)
        j.put("settle_seconds", if (prefs.settleEnabled) SETTLE_S else 0)
        capabilities?.let { j.put("gnss_capabilities", it) }
        if (end) {
            gnssSummary?.let { j.put("gnss_quality", it) }
            sensorSummary?.let { j.put("sensor_gaps", it) }
        }
        java.io.File(s.dir, "run.json").writeText(j.toString(2))
    }

    private fun startInForeground() {
        val nm = getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(NotificationChannel(CHANNEL, "Recording", NotificationManager.IMPORTANCE_LOW))
        val open = PendingIntent.getActivity(
            this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE
        )
        val n: Notification = Notification.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_notify)
            .setContentTitle("Recording course data")
            .setContentText("Tap to open the logger")
            .setContentIntent(open)
            .setOngoing(true)
            .build()
        if (Build.VERSION.SDK_INT >= 29) {
            startForeground(1, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION)
        } else {
            startForeground(1, n)
        }
    }

    override fun onDestroy() {
        if (session != null) stopRun()
        instance = null
        super.onDestroy()
    }

    companion object {
        const val ACTION_START = "start"
        const val ACTION_STOP = "stop"
        const val ACTION_EVENT = "event"
        const val EXTRA_KIND = "kind"
        const val EXTRA_LABEL = "label"
        const val EXTRA_SETTLE = "settle"
        const val SETTLE_S = 60
        private const val CHANNEL = "rec"

        /** The running service, so a Mark tap writes straight to events.csv (no intent round trip). */
        @Volatile var instance: LoggerService? = null
            private set

        fun send(context: Context, action: String, kind: String? = null, label: String? = null, settle: Boolean = false) {
            val i = Intent(context, LoggerService::class.java).setAction(action)
            if (settle) i.putExtra(EXTRA_SETTLE, true)
            kind?.let { i.putExtra(EXTRA_KIND, it) }
            label?.let { i.putExtra(EXTRA_LABEL, it) }
            if (action == ACTION_START) context.startForegroundService(i) else context.startService(i)
        }
    }
}
