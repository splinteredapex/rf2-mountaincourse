package com.splinteredapex.logger

import android.content.Context

enum class ExternalSource(val label: String) {
    NONE("None: phone only"),
    USB("USB (u-blox F9P etc.)"),
    BLUETOOTH("Bluetooth serial (SPP)");
}

class Prefs(context: Context) {
    private val p = context.getSharedPreferences("settings", Context.MODE_PRIVATE)

    var source: ExternalSource
        get() = runCatching { ExternalSource.valueOf(p.getString("source", "NONE")!!) }.getOrDefault(ExternalSource.NONE)
        set(v) = p.edit().putString("source", v.name).apply()
    var btAddress: String
        get() = p.getString("btAddress", "") ?: ""
        set(v) = p.edit().putString("btAddress", v).apply()
    var btName: String
        get() = p.getString("btName", "") ?: ""
        set(v) = p.edit().putString("btName", v).apply()
    var baud: Int
        get() = p.getInt("baud", 38400)
        set(v) = p.edit().putInt("baud", v).apply()
    var configureUblox: Boolean
        get() = p.getBoolean("configureUblox", true)
        set(v) = p.edit().putBoolean("configureUblox", v).apply()
    var ntripEnabled: Boolean
        get() = p.getBoolean("ntripEnabled", false)
        set(v) = p.edit().putBoolean("ntripEnabled", v).apply()
    var ntripHost: String
        get() = p.getString("ntripHost", "") ?: ""
        set(v) = p.edit().putString("ntripHost", v).apply()
    var ntripPort: Int
        get() = p.getInt("ntripPort", 2101)
        set(v) = p.edit().putInt("ntripPort", v).apply()
    var ntripMount: String
        get() = p.getString("ntripMount", "") ?: ""
        set(v) = p.edit().putString("ntripMount", v).apply()
    var ntripUser: String
        get() = p.getString("ntripUser", "") ?: ""
        set(v) = p.edit().putString("ntripUser", v).apply()
    var ntripPass: String
        get() = p.getString("ntripPass", "") ?: ""
        set(v) = p.edit().putString("ntripPass", v).apply()
    var notes: String
        get() = p.getString("notes", "") ?: ""
        set(v) = p.edit().putString("notes", v).apply()

    var settleEnabled: Boolean
        get() = p.getBoolean("settleEnabled", true)
        set(v) = p.edit().putBoolean("settleEnabled", v).apply()

    /** Run notes: quick picks, each remembered from the last run. */
    fun note(key: RunNote): String = p.getString("note_" + key.name, null)?.takeIf { it in options(key) } ?: key.default
    fun setNote(key: RunNote, v: String) = p.edit().putString("note_" + key.name, v).apply()

    /** Cars are the one pick list the driver adds to; added once, then picked. */
    var cars: List<String>
        get() = (p.getString("cars", null) ?: "").split('\n').filter { it.isNotBlank() }
        set(v) = p.edit().putString("cars", v.joinToString("\n")).apply()

    fun options(key: RunNote): List<String> = if (key == RunNote.CAR) cars.ifEmpty { listOf(RunNote.CAR.default) } else key.options
}

/** The run notes the barometer and orientation analysis depend on. Values go into run.json as written. */
enum class RunNote(val label: String, val json: String, val options: List<String>) {
    MOUNT("Phone mount", "mount_position", listOf(
        "Windscreen centre", "Windscreen right", "Windscreen left", "Dashboard centre",
        "Air vent", "Centre console", "Passenger seat", "Roof")),
    TILT("Mount tilt (screen from upright)", "mount_tilt", listOf(
        "Upright (0°)", "Leaning back 15°", "Leaning back 30°", "Leaning back 45°", "Flat (90°)")),
    DIRECTION("Direction", "direction", listOf("Race direction", "Reverse direction", "Mixed / partial")),
    WINDOWS("Windows", "windows", listOf("All shut", "One cracked open", "Open")),
    FAN("Fan", "fan", listOf("Off", "1", "2", "3", "4", "Max")),
    AIR("Air intake", "air_intake", listOf("Fresh air", "Recirculate")),
    CAR("Car", "car", listOf("Not set"));

    val default: String get() = options.first()
}
