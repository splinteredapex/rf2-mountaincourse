package com.splinteredapex.logger

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.app.AlertDialog
import android.bluetooth.BluetoothManager
import android.content.Intent
import android.content.pm.PackageManager
import android.media.AudioManager
import android.media.ToneGenerator
import android.os.Build
import android.location.GnssStatus
import android.location.LocationListener
import android.location.LocationManager
import android.net.Uri
import android.os.PowerManager
import android.provider.Settings
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.text.Editable
import android.text.TextWatcher
import android.view.View
import android.view.WindowInsets
import android.view.WindowManager
import android.widget.AdapterView
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.CheckBox
import android.widget.EditText
import android.widget.Spinner
import android.widget.TextView
import android.widget.Toast
import androidx.core.content.FileProvider
import java.io.File
import java.util.Locale
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

class MainActivity : Activity() {

    private lateinit var prefs: Prefs
    private val ui = Handler(Looper.getMainLooper())
    private var tone: ToneGenerator? = null

    private lateinit var recBig: TextView
    private lateinit var recDetail: TextView
    private lateinit var gnssBig: TextView
    private lateinit var gnssDetail: TextView
    private lateinit var sensBig: TextView
    private lateinit var sensDetail: TextView
    private lateinit var extBig: TextView
    private lateinit var extDetail: TextView
    private lateinit var btnRecord: Button
    private lateinit var settingsBox: View
    private lateinit var btnBtDevice: Button

    private val good by lazy { getColor(R.color.good) }
    private val warn by lazy { getColor(R.color.warn) }
    private val bad by lazy { getColor(R.color.bad) }
    private val text by lazy { getColor(R.color.text) }

    private val tick = object : Runnable {
        override fun run() { refresh(); ui.postDelayed(this, 200) }
    }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        // Android 15 draws apps edge to edge: keep content clear of the status and navigation bars.
        if (Build.VERSION.SDK_INT >= 30) {
            findViewById<View>(R.id.root).setOnApplyWindowInsetsListener { v, insets ->
                val bars = insets.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout())
                v.setPadding(bars.left, bars.top, bars.right, bars.bottom)
                insets
            }
        }
        prefs = Prefs(this)
        AppLog.init(this)

        recBig = findViewById(R.id.recBig); recDetail = findViewById(R.id.recDetail)
        gnssBig = findViewById(R.id.gnssBig); gnssDetail = findViewById(R.id.gnssDetail)
        sensBig = findViewById(R.id.sensBig); sensDetail = findViewById(R.id.sensDetail)
        extBig = findViewById(R.id.extBig); extDetail = findViewById(R.id.extDetail)
        btnRecord = findViewById(R.id.btnRecord)
        settingsBox = findViewById(R.id.settingsBox)
        btnBtDevice = findViewById(R.id.btnBtDevice)

        btnRecord.setOnClickListener { toggleRecording() }
        findViewById<Button>(R.id.btnMark).setOnClickListener { mark() }
        findViewById<Button>(R.id.btnSessions).setOnClickListener { showRuns() }
        btnBtDevice.setOnClickListener { chooseBluetooth() }
        findViewById<Button>(R.id.btnLog).setOnClickListener { shareLog() }
        findViewById<Button>(R.id.btnPerms).setOnClickListener { askPermissions(userAsked = true) }
        bindSettings()
    }

    override fun onResume() {
        super.onResume()
        ui.post(tick)
        askPermissions()
    }

    override fun onPause() {
        super.onPause()
        ui.removeCallbacks(tick)
        stopPreview()
    }

    // ---------------- GNSS preview before recording ----------------

    private var previewOn = false
    private var pvFixNs = 0L
    private var pvHAcc = Float.NaN
    private var pvUsed = 0
    private var pvInView = 0
    private val pvListener = LocationListener { loc ->
        pvFixNs = loc.elapsedRealtimeNanos
        pvHAcc = if (loc.hasAccuracy()) loc.accuracy else Float.NaN
    }
    private val pvStatus = object : GnssStatus.Callback() {
        override fun onSatelliteStatusChanged(status: GnssStatus) {
            var used = 0
            for (i in 0 until status.satelliteCount) if (status.usedInFix(i)) used++
            pvUsed = used; pvInView = status.satelliteCount
            AppLog.gnss("preview", status)
        }
    }

    @SuppressLint("MissingPermission")
    private fun startPreview() {
        if (previewOn || !hasLocation()) return
        val lm = getSystemService(LocationManager::class.java)
        runCatching {
            lm.requestLocationUpdates(LocationManager.GPS_PROVIDER, 1000L, 0f, pvListener, Looper.getMainLooper())
            lm.registerGnssStatusCallback(pvStatus, ui)
            previewOn = true
        }
    }

    private fun locationSwitchedOn() =
        runCatching { getSystemService(LocationManager::class.java).isLocationEnabled }.getOrDefault(true)

    /** Tells a sky-view problem (few weak satellites) from an app problem (many strong ones, no fix). */
    private fun searchHint(used: Int, seen: Int): String {
        val best = "%.0f".format(Live.cn0Best)
        return when {
            seen == 0 -> "No satellites seen yet. If this lasts over a minute outdoors, tap Share app log."
            seen < 8 || Live.cn0Best < 25f ->
                "sats $used used / $seen seen, best signal $best dB-Hz.\nPoor sky view: go outside, away from buildings and trees."
            else -> "sats $used used / $seen seen, best signal $best dB-Hz.\nGood signals: a fix normally follows within a minute. If not, tap Share app log."
        }
    }

    private fun shareLog() {
        toast("Preparing log…")
        Thread {
            try {
                val f = AppLog.buildReport(this)
                val uri = FileProvider.getUriForFile(this, "$packageName.files", f)
                ui.post {
                    val send = Intent(Intent.ACTION_SEND).apply {
                        type = "text/plain"
                        putExtra(Intent.EXTRA_STREAM, uri)
                        putExtra(Intent.EXTRA_SUBJECT, "Apex Logger log")
                        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    }
                    startActivity(Intent.createChooser(send, "Share app log"))
                }
            } catch (e: Exception) {
                ui.post { toast("Could not build log: ${e.message}") }
            }
        }.start()
    }

    private fun stopPreview() {
        if (!previewOn) return
        val lm = getSystemService(LocationManager::class.java)
        runCatching { lm.removeUpdates(pvListener) }
        runCatching { lm.unregisterGnssStatusCallback(pvStatus) }
        previewOn = false
        pvFixNs = 0L
    }

    override fun onDestroy() {
        tone?.release()
        super.onDestroy()
    }

    // ---------------- Permissions ----------------

    /**
     * Walks through everything a reliable run needs, one step at a time:
     * precise location (+ notifications) -> background location -> no battery optimisation.
     * Steps Android won't grant from a dialog open the right settings screen after a short explanation.
     */
    // Each step is offered automatically once per app launch; "Fix permissions" or Start offers them again.
    private var askedLocation = false
    private var skippedBackground = false
    private var skippedBattery = false
    private var dialogOpen = false
    private var requestInFlight = false

    private fun granted(p: String) = checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED
    private fun hasCoarse() = granted(Manifest.permission.ACCESS_COARSE_LOCATION)
    private fun hasBackground() = granted(Manifest.permission.ACCESS_BACKGROUND_LOCATION)
    private fun hasNotifications() = Build.VERSION.SDK_INT < 33 || granted(Manifest.permission.POST_NOTIFICATIONS)
    private fun batteryUnrestricted() =
        getSystemService(PowerManager::class.java).isIgnoringBatteryOptimizations(packageName)

    private fun askPermissions(userAsked: Boolean = false) {
        if (dialogOpen || requestInFlight) return
        if (userAsked) { askedLocation = false; skippedBackground = false; skippedBattery = false }

        // 1. Location (and notifications, and Bluetooth if a Bluetooth receiver is chosen) in one system prompt
        if (!hasLocation()) {
            if (askedLocation) return
            askedLocation = true
            if (hasCoarse()) {
                explain(
                    "Turn on Precise location",
                    "Only approximate location is allowed, which is accurate to about 2 km. On the next screen tap " +
                        "Permissions > Location and switch on \"Use precise location\"."
                ) { openAppSettings() }
                return
            }
            val want = mutableListOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION)
            if (Build.VERSION.SDK_INT >= 33) want += Manifest.permission.POST_NOTIFICATIONS
            if (Build.VERSION.SDK_INT >= 31 && prefs.source == ExternalSource.BLUETOOTH) want += Manifest.permission.BLUETOOTH_CONNECT
            requestInFlight = true
            requestPermissions(want.toTypedArray(), REQ_LOCATION)
            return
        }
        // 2. Background location: Android only offers "Allow all the time" on its settings screen
        if (!hasBackground() && !skippedBackground) {
            explain(
                "Keep logging with the screen off",
                "Choose \"Allow all the time\" on the next screen, so the run keeps recording if the phone locks.",
                onSkip = { skippedBackground = true; askPermissions() }
            ) {
                skippedBackground = true
                requestInFlight = true
                requestPermissions(arrayOf(Manifest.permission.ACCESS_BACKGROUND_LOCATION), REQ_BACKGROUND)
            }
            return
        }
        // 3. Battery optimisation can stop GPS logging on long runs
        if (!batteryUnrestricted() && !skippedBattery) {
            explain(
                "Don't let Android pause the logger",
                "Tap Allow on the next screen so battery saving can't stop a run part way round the course.",
                onSkip = { skippedBattery = true }
            ) {
                skippedBattery = true
                runCatching {
                    startActivity(
                        Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, Uri.parse("package:$packageName"))
                    )
                }.onFailure { startActivity(Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)) }
            }
            return
        }
        // 4. Notifications: refused once means the dialog won't show again, so offer settings
        if (!hasNotifications() && userAsked) {
            explain(
                "Allow notifications",
                "The recording notification shows the logger is running. On the next screen switch notifications on."
            ) {
                startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, packageName))
            }
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, results: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, results)
        requestInFlight = false
        AppLog.i("Permission result $requestCode: " + permissions.zip(results.toList()).joinToString { "${it.first.substringAfterLast('.')}=${if (it.second == 0) "granted" else "denied"}" })
        when (requestCode) {
            REQ_LOCATION -> if (hasLocation()) askPermissions() else if (!shouldShowRequestPermissionRationale(Manifest.permission.ACCESS_FINE_LOCATION)) {
                explain(
                    "Location is required",
                    "The logger can't record without precise location. On the next screen tap Permissions > Location, " +
                        "choose \"Allow all the time\" and switch on \"Use precise location\"."
                ) { openAppSettings() }
            }
            REQ_BACKGROUND -> askPermissions()
        }
    }

    private fun explain(title: String, message: String, onSkip: (() -> Unit)? = null, onGo: () -> Unit) {
        dialogOpen = true
        AlertDialog.Builder(this)
            .setTitle(title)
            .setMessage(message)
            .setPositiveButton("Continue") { _, _ -> dialogOpen = false; onGo() }
            .setNegativeButton("Not now") { _, _ -> dialogOpen = false; onSkip?.invoke() }
            .setOnDismissListener { dialogOpen = false }
            .show()
    }

    private fun openAppSettings() {
        startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")))
    }

    private fun refreshPermissions() {
        val missing = mutableListOf<String>()
        if (!hasLocation()) missing += if (hasCoarse()) "• Precise location is off" else "• Location not allowed"
        if (!hasBackground()) missing += "• Location is not \"Allow all the time\""
        if (!batteryUnrestricted()) missing += "• Battery optimisation may pause logging"
        if (!hasNotifications()) missing += "• Notifications are off"
        val card = findViewById<View>(R.id.permCard)
        card.visibility = if (missing.isEmpty() || Live.recording) View.GONE else View.VISIBLE
        findViewById<TextView>(R.id.permDetail).text = missing.joinToString("\n")
    }

    private fun hasLocation() = checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED

    // ---------------- Actions ----------------

    private fun toggleRecording() {
        if (Live.recording) {
            AlertDialog.Builder(this)
                .setTitle("Stop recording?")
                .setPositiveButton("Stop") { _, _ -> LoggerService.send(this, LoggerService.ACTION_STOP) }
                .setNegativeButton("Keep going", null)
                .show()
            return
        }
        if (!hasLocation()) {
            askPermissions(userAsked = true)
            return
        }
        saveSettings()
        LoggerService.send(this, LoggerService.ACTION_START)
    }

    private fun mark() {
        if (!Live.recording) { toast("Start recording first"); return }
        LoggerService.send(this, LoggerService.ACTION_EVENT, "MARK", "")
        beep()
        toast("Point ${Live.markCount + 1} marked")
    }

    private fun beep() {
        if (tone == null) tone = runCatching { ToneGenerator(AudioManager.STREAM_MUSIC, 100) }.getOrNull()
        tone?.startTone(ToneGenerator.TONE_PROP_BEEP2, 250)
    }

    // ---------------- Live status ----------------

    private fun refresh() {
        val rec = Live.recording
        if (rec) stopPreview()
        refreshPermissions()
        btnRecord.text = if (rec) "Stop recording" else "Start recording"
        settingsBox.alpha = if (rec) 0.4f else 1f
        setEnabledDeep(settingsBox, !rec)
        if (rec) window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        else window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)

        if (rec) {
            val s = (SystemClock.elapsedRealtimeNanos() - Live.startElapsedNs) / 1_000_000_000L
            recBig.text = "● %d:%02d:%02d".format(s / 3600, (s / 60) % 60, s % 60)
            recBig.setTextColor(getColor(R.color.accent))
            recDetail.text = "${Live.sessionName}\n${"%.1f".format(Live.bytesWritten / 1e6)} MB   marks ${Live.markCount}" +
                if (Live.lastError.isNotEmpty()) "\n${Live.lastError}" else ""
        } else {
            recBig.text = "Ready"
            recBig.setTextColor(text)
            recDetail.text = "Tap Start, wait for a GNSS fix, then drive."
        }

        // Phone GNSS
        val age = (SystemClock.elapsedRealtimeNanos() - Live.lastFixElapsedNs) / 1e9
        if (!rec) {
            if (!hasLocation()) {
                stopPreview()
                gnssBig.text = "No location permission"; gnssBig.setTextColor(bad); gnssDetail.text = ""
            } else {
                startPreview()
                val pvAge = (SystemClock.elapsedRealtimeNanos() - pvFixNs) / 1e9
                if (!locationSwitchedOn()) {
                    gnssBig.text = "Phone location is off"; gnssBig.setTextColor(bad)
                    gnssDetail.text = "Swipe down and turn on Location."
                } else if (pvFixNs == 0L || pvAge > 5 || pvHAcc.isNaN()) {
                    gnssBig.text = "Searching for satellites"; gnssBig.setTextColor(warn)
                    gnssDetail.text = searchHint(pvUsed, pvInView)
                } else {
                    gnssBig.text = "±%.1f m".format(pvHAcc)
                    val ok = pvHAcc <= 5f
                    gnssBig.setTextColor(if (ok) good else if (pvHAcc <= 10f) warn else bad)
                    gnssDetail.text = (if (ok) "Ready to record. " else "Wait for ±5 m or better. ") +
                        "sats $pvUsed used / $pvInView seen"
                }
            }
        } else if (!locationSwitchedOn()) {
            gnssBig.text = "Phone location is off"; gnssBig.setTextColor(bad)
            gnssDetail.text = "Swipe down and turn on Location."
        } else if (Live.fixCount == 0L || age > 5) {
            gnssBig.text = "Searching"; gnssBig.setTextColor(warn)
            gnssDetail.text = searchHint(Live.satsUsed, Live.satsInView)
        } else {
            val h = Live.hAcc
            gnssBig.text = "±%.1f m horizontal".format(h)
            gnssBig.setTextColor(if (h <= 3) good else if (h <= 8) warn else bad)
            val v = if (Live.vAcc.isNaN()) "?" else "%.1f".format(Live.vAcc)
            val spd = if (Live.speedMps.isNaN()) "?" else "%.0f".format(Live.speedMps * 3.6)
            gnssDetail.text = "height ±$v m   ${spd} km/h   sats ${Live.satsUsed}/${Live.satsInView}\n" +
                "raw signals ${Live.rawSignals}   carrier phase ${Live.rawCarrierValid}   " +
                (if (Live.dualFrequency) "L1+L5" else "L1 only")
        }

        // Sensors
        if (!rec) {
            sensBig.text = "Idle"; sensBig.setTextColor(text); sensDetail.text = ""
        } else {
            sensBig.text = "${Live.accHz} Hz"
            sensBig.setTextColor(if (Live.accHz >= 150) good else if (Live.accHz > 0) warn else bad)
            val p = if (Live.pressureHpa.isNaN()) "-" else "%.2f hPa".format(Live.pressureHpa)
            sensDetail.text = "accel ${Live.accHz}  gyro ${Live.gyrHz}  mag ${Live.magHz}  orient ${Live.rotHz}\nbarometer ${Live.baroHz} Hz  $p"
        }

        // External
        if (prefs.source == ExternalSource.NONE) {
            extBig.text = "Not used"; extBig.setTextColor(text)
            extDetail.text = "Phone only. Plug in an RTK receiver for cm-level height."
        } else if (!rec) {
            extBig.text = prefs.source.label; extBig.setTextColor(text)
            extDetail.text = "Connects when recording starts."
        } else {
            val q = Live.extFixQuality
            extBig.text = if (Live.extBytes == 0L) "Connecting" else Live.extFixLabel.ifEmpty { "No data yet" }
            extBig.setTextColor(when (q) { 4 -> good; 5, 2, 1 -> warn; else -> bad })
            val hAcc = if (Live.extHAccM.isNaN()) "?" else "%.3f".format(Live.extHAccM)
            val vAcc = if (Live.extVAccM.isNaN()) "?" else "%.3f".format(Live.extVAccM)
            val nt = if (prefs.ntripEnabled) "\nNTRIP: ${Live.ntripState}  ${Live.ntripBytes / 1024} KB" else "\nNo corrections: RTK needs NTRIP on"
            extDetail.text = "${Live.extState}\n±$hAcc m H  ±$vAcc m V  sats ${Live.extSats}  ${Live.extRateHz} Hz  ${Live.extBytes / 1024} KB$nt"
        }
    }

    private fun setEnabledDeep(v: View, enabled: Boolean) {
        v.isEnabled = enabled
        if (v is android.view.ViewGroup) for (i in 0 until v.childCount) setEnabledDeep(v.getChildAt(i), enabled)
    }

    // ---------------- Settings ----------------

    private fun bindSettings() {
        val sp = findViewById<Spinner>(R.id.spSource)
        sp.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, ExternalSource.entries.map { it.label })
        sp.setSelection(prefs.source.ordinal)
        sp.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(p: AdapterView<*>?, v: View?, pos: Int, id: Long) {
                prefs.source = ExternalSource.entries[pos]
                updateSourceViews()
            }
            override fun onNothingSelected(p: AdapterView<*>?) {}
        }
        findViewById<CheckBox>(R.id.cbConfigure).apply {
            isChecked = prefs.configureUblox
            setOnCheckedChangeListener { _, c -> prefs.configureUblox = c }
        }
        findViewById<CheckBox>(R.id.cbNtrip).apply {
            isChecked = prefs.ntripEnabled
            setOnCheckedChangeListener { _, c -> prefs.ntripEnabled = c }
        }
        bindText(R.id.etHost, prefs.ntripHost) { prefs.ntripHost = it }
        bindText(R.id.etPort, prefs.ntripPort.toString()) { prefs.ntripPort = it.toIntOrNull() ?: 2101 }
        bindText(R.id.etMount, prefs.ntripMount) { prefs.ntripMount = it }
        bindText(R.id.etUser, prefs.ntripUser) { prefs.ntripUser = it }
        bindText(R.id.etPass, prefs.ntripPass) { prefs.ntripPass = it }
        bindText(R.id.etBaud, prefs.baud.toString()) { prefs.baud = it.toIntOrNull() ?: 38400 }
        bindText(R.id.etNotes, prefs.notes) { prefs.notes = it }
        updateSourceViews()
    }

    private fun bindText(id: Int, value: String, save: (String) -> Unit) {
        val e = findViewById<EditText>(id)
        e.setText(value)
        e.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun afterTextChanged(s: Editable?) = save(s?.toString() ?: "")
        })
    }

    private fun saveSettings() { /* settings save as they are typed */ }

    private fun updateSourceViews() {
        val src = prefs.source
        btnBtDevice.visibility = if (src == ExternalSource.BLUETOOTH) View.VISIBLE else View.GONE
        btnBtDevice.text = if (prefs.btName.isNotEmpty()) "Bluetooth: ${prefs.btName}" else "Choose Bluetooth device"
        findViewById<View>(R.id.cbConfigure).visibility = if (src == ExternalSource.USB) View.VISIBLE else View.GONE
        findViewById<View>(R.id.etBaud).visibility = if (src == ExternalSource.USB) View.VISIBLE else View.GONE
    }

    @SuppressLint("MissingPermission")
    private fun chooseBluetooth() {
        if (Build.VERSION.SDK_INT >= 31 &&
            checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED
        ) {
            requestPermissions(arrayOf(Manifest.permission.BLUETOOTH_CONNECT), 2)
            return
        }
        val adapter = getSystemService(BluetoothManager::class.java)?.adapter
        val devices = adapter?.bondedDevices?.toList().orEmpty()
        if (devices.isEmpty()) {
            toast("Pair the receiver in Android Bluetooth settings first")
            return
        }
        val names = devices.map { "${it.name ?: "Unknown"}  (${it.address})" }.toTypedArray()
        AlertDialog.Builder(this)
            .setTitle("Paired devices")
            .setItems(names) { _, i ->
                prefs.btAddress = devices[i].address
                prefs.btName = devices[i].name ?: devices[i].address
                updateSourceViews()
            }
            .show()
    }

    // ---------------- Runs ----------------

    private fun showRuns() {
        val runs = Session.list(this)
        if (runs.isEmpty()) { toast("No runs recorded yet"); return }
        val labels = runs.map { "${it.name}   ${"%.1f".format(dirSize(it) / 1e6)} MB" }.toTypedArray()
        AlertDialog.Builder(this)
            .setTitle("Recorded runs")
            .setItems(labels) { _, i -> runActions(runs[i]) }
            .show()
    }

    private fun runActions(dir: File) {
        val isCurrent = Live.recording && dir.name == Live.sessionName
        AlertDialog.Builder(this)
            .setTitle(dir.name)
            .setItems(arrayOf("Share as .zip (Drive, email, etc.)", "Delete")) { _, which ->
                if (isCurrent) { toast("Stop recording first"); return@setItems }
                if (which == 0) shareRun(dir) else confirmDelete(dir)
            }
            .show()
    }

    private fun confirmDelete(dir: File) {
        AlertDialog.Builder(this)
            .setTitle("Delete ${dir.name}?")
            .setMessage("This cannot be undone.")
            .setPositiveButton("Delete") { _, _ -> dir.deleteRecursively(); toast("Deleted") }
            .setNegativeButton("Cancel", null)
            .show()
    }

    private fun shareRun(dir: File) {
        toast("Packing ${dir.name}…")
        Thread {
            try {
                val outDir = File(cacheDir, "exports").apply { mkdirs() }
                outDir.listFiles()?.forEach { it.delete() }
                val zip = File(outDir, dir.name + ".zip")
                ZipOutputStream(zip.outputStream().buffered(1 shl 16)).use { z ->
                    dir.listFiles()?.sortedBy { it.name }?.forEach { f ->
                        z.putNextEntry(ZipEntry(dir.name + "/" + f.name))
                        f.inputStream().use { it.copyTo(z, 1 shl 16) }
                        z.closeEntry()
                    }
                }
                val uri = FileProvider.getUriForFile(this, "$packageName.files", zip)
                ui.post {
                    val send = Intent(Intent.ACTION_SEND).apply {
                        type = "application/zip"
                        putExtra(Intent.EXTRA_STREAM, uri)
                        putExtra(Intent.EXTRA_SUBJECT, "Course run ${dir.name}")
                        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    }
                    startActivity(Intent.createChooser(send, "Share run"))
                }
            } catch (e: Exception) {
                ui.post { toast("Could not pack run: ${e.message}") }
            }
        }.start()
    }

    private fun dirSize(d: File): Long = d.listFiles()?.sumOf { it.length() } ?: 0L

    private fun toast(s: String) = Toast.makeText(this, s, Toast.LENGTH_SHORT).show()

    companion object {
        private const val REQ_LOCATION = 1
        private const val REQ_BACKGROUND = 3
    }
}
