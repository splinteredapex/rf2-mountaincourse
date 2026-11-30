package com.splinteredapex.logger

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.location.GnssStatus
import android.location.LocationManager
import android.os.Build
import android.os.PowerManager
import android.os.Process
import android.util.Log
import java.io.File
import java.text.SimpleDateFormat
import java.util.ArrayDeque
import java.util.Date
import java.util.Locale

/** The app's own log (files/app.log) plus a GNSS status history, bundled into one file for support. */
object AppLog {
    private const val TAG = "ApexLogger"
    private const val MAX_BYTES = 1_000_000L
    private var file: File? = null
    private val fmt = SimpleDateFormat("yyyy-MM-dd HH:mm:ss.SSS", Locale.UK)
    private val gnssHistory = ArrayDeque<String>()
    private var lastGnssLogMs = 0L

    @Synchronized fun init(context: Context) {
        if (file != null) return
        val f = File(context.filesDir, "app.log")
        if (f.length() > MAX_BYTES) f.renameTo(File(context.filesDir, "app.old.log"))
        file = f
        val prev = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { t, e ->
            i("CRASH in ${t.name}: ${Log.getStackTraceString(e)}")
            prev?.uncaughtException(t, e)
        }
        i("App started, version ${runCatching { context.packageManager.getPackageInfo(context.packageName, 0).versionName }.getOrNull()}")
    }

    @Synchronized fun i(msg: String) {
        Log.i(TAG, msg)
        runCatching { file?.appendText("${fmt.format(Date())}  $msg\n") }
    }

    /** One line per GNSS status update, kept in memory (last 10 minutes at most) and to the log every 10 s. */
    @Synchronized fun gnss(source: String, status: GnssStatus) {
        var used = 0
        val cn0 = ArrayList<Float>()
        val systems = HashMap<Int, Int>()
        for (i in 0 until status.satelliteCount) {
            if (status.usedInFix(i)) used++
            cn0 += status.getCn0DbHz(i)
            val c = status.getConstellationType(i); systems[c] = (systems[c] ?: 0) + 1
        }
        cn0.sortDescending()
        val best = cn0.firstOrNull() ?: 0f
        val top4 = if (cn0.size >= 4) cn0.take(4).average() else 0.0
        Live.cn0Best = best
        val line = "%s %s seen=%d used=%d bestCn0=%.0f top4Cn0=%.0f systems=%s".format(
            Locale.UK, fmt.format(Date()), source, status.satelliteCount, used, best, top4, systemNames(systems)
        )
        gnssHistory.addLast(line)
        while (gnssHistory.size > 600) gnssHistory.removeFirst()
        val now = System.currentTimeMillis()
        if (now - lastGnssLogMs > 10_000) { lastGnssLogMs = now; i("GNSS $source seen=${status.satelliteCount} used=$used best=${"%.0f".format(best)} dB-Hz") }
    }

    private fun systemNames(m: Map<Int, Int>) = m.entries.joinToString(" ") { (k, v) ->
        val n = when (k) { 1 -> "GPS"; 3 -> "GLO"; 4 -> "QZS"; 5 -> "BDS"; 6 -> "GAL"; 2 -> "SBAS"; 7 -> "IRN"; else -> "?" }
        "$n:$v"
    }

    /** Writes the support bundle and returns it. */
    fun buildReport(context: Context): File {
        val out = File(context.cacheDir, "exports").apply { mkdirs() }
        out.listFiles()?.forEach { it.delete() }
        val stamp = SimpleDateFormat("yyyyMMdd_HHmmss", Locale.UK).format(Date())
        val f = File(out, "apexlogger_log_$stamp.txt")
        val lm = context.getSystemService(LocationManager::class.java)
        fun perm(p: String) = if (context.checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED) "granted" else "DENIED"
        val sb = StringBuilder()
        sb.append("Apex Logger support log, ${fmt.format(Date())}\n\n")
        sb.append("== Device ==\n")
        sb.append("${Build.MANUFACTURER} ${Build.MODEL} (${Build.DEVICE}), Android ${Build.VERSION.RELEASE} / SDK ${Build.VERSION.SDK_INT}\n")
        sb.append("App ${runCatching { context.packageManager.getPackageInfo(context.packageName, 0).versionName }.getOrNull()}\n")
        sb.append("GNSS hardware: ${runCatching { lm.gnssHardwareModelName }.getOrNull()} year ${runCatching { lm.gnssYearOfHardware }.getOrNull()}\n")
        if (Build.VERSION.SDK_INT >= 31) {
            val caps = runCatching { lm.gnssCapabilities }.getOrNull()
            if (caps != null) sb.append("GNSS capabilities: measurements=${caps.hasMeasurements()} carrierPhase=${runCatching { caps.hasAccumulatedDeltaRange() }.getOrNull()}\n")
        }
        sb.append("\n== Settings and permissions ==\n")
        sb.append("Location switched on: ${runCatching { lm.isLocationEnabled }.getOrNull()}\n")
        sb.append("GPS provider enabled: ${runCatching { lm.isProviderEnabled(LocationManager.GPS_PROVIDER) }.getOrNull()}\n")
        sb.append("Fine location: ${perm(Manifest.permission.ACCESS_FINE_LOCATION)}\n")
        sb.append("Coarse location: ${perm(Manifest.permission.ACCESS_COARSE_LOCATION)}\n")
        sb.append("Background location: ${perm(Manifest.permission.ACCESS_BACKGROUND_LOCATION)}\n")
        if (Build.VERSION.SDK_INT >= 33) sb.append("Notifications: ${perm(Manifest.permission.POST_NOTIFICATIONS)}\n")
        if (Build.VERSION.SDK_INT >= 31) sb.append("Bluetooth connect: ${perm(Manifest.permission.BLUETOOTH_CONNECT)}\n")
        sb.append("Battery optimisation ignored: ${context.getSystemService(PowerManager::class.java).isIgnoringBatteryOptimizations(context.packageName)}\n")
        val prefs = Prefs(context)
        sb.append("External source: ${prefs.source}, NTRIP: ${prefs.ntripEnabled}\n")
        sb.append("\n== Live state ==\n")
        sb.append("recording=${Live.recording} run=${Live.sessionName} fixes=${Live.fixCount} hAcc=${Live.hAcc} vAcc=${Live.vAcc} ")
        sb.append("sats=${Live.satsUsed}/${Live.satsInView} bestCn0=${Live.cn0Best} rawEpochs=${Live.rawEpochs} rawSignals=${Live.rawSignals} ")
        sb.append("carrier=${Live.rawCarrierValid} acc=${Live.accHz}Hz ext=${Live.extState} ntrip=${Live.ntripState} lastError=${Live.lastError}\n")
        sb.append("\n== GNSS status history (newest last) ==\n")
        synchronized(this) { gnssHistory.forEach { sb.append(it).append('\n') } }
        sb.append("\n== App log ==\n")
        File(context.filesDir, "app.old.log").takeIf { it.exists() }?.let { sb.append(it.readText().takeLast(200_000)) }
        File(context.filesDir, "app.log").takeIf { it.exists() }?.let { sb.append(it.readText()) }
        sb.append("\n== Logcat (this app) ==\n")
        sb.append(
            runCatching {
                val p = ProcessBuilder("logcat", "-d", "-v", "threadtime", "--pid=${Process.myPid()}", "-t", "3000")
                    .redirectErrorStream(true).start()
                p.inputStream.bufferedReader().readText()
            }.getOrElse { "logcat unavailable: ${it.message}" }
        )
        f.writeText(sb.toString())
        return f
    }
}
