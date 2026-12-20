package com.splinteredapex.logger

import android.location.GnssMeasurement
import android.location.LocationManager
import android.os.Build
import org.json.JSONArray
import org.json.JSONObject
import kotlin.math.abs

/** What the phone's GNSS chip says it can do, plus the L5 / dual-frequency test. */
object GnssInfo {

    /** GPS L5, Galileo E5a, BeiDou B2a and QZSS L5 all sit on 1176.45 MHz. */
    const val L5_HZ = 1_176_450_000.0

    fun isL5(m: GnssMeasurement): Boolean =
        m.hasCarrierFrequencyHz() && abs(m.carrierFrequencyHz - L5_HZ) < 2_000_000.0

    /** Band name for a carrier frequency, for summaries. */
    fun band(hz: Double): String = when {
        abs(hz - 1_575_420_000.0) < 2e6 -> "L1/E1/B1C"
        abs(hz - 1_561_098_000.0) < 2e6 -> "B1I"
        hz in 1_598_000_000.0..1_610_000_000.0 -> "GLONASS G1"
        abs(hz - L5_HZ) < 2e6 -> "L5/E5a/B2a"
        abs(hz - 1_207_140_000.0) < 2e6 -> "E5b/B2I"
        abs(hz - 1_227_600_000.0) < 2e6 -> "L2"
        else -> "%.2f MHz".format(java.util.Locale.US, hz / 1e6)
    }

    /** GnssCapabilities and chipset details for run.json. Every call is guarded: older Android just reports less. */
    fun capabilities(lm: LocationManager): JSONObject {
        val j = JSONObject()
        runCatching { j.put("hardware_model", lm.gnssHardwareModelName ?: "") }
        runCatching { j.put("hardware_year", lm.gnssYearOfHardware) }
        if (Build.VERSION.SDK_INT >= 31) {
            runCatching {
                val c = lm.gnssCapabilities
                j.put("hasMeasurements", c.hasMeasurements())
                j.put("hasMeasurementCorrections", c.hasMeasurementCorrections())
                j.put("hasNavigationMessages", c.hasNavigationMessages())
                j.put("hasAntennaInfo", c.hasAntennaInfo())
                j.put("hasLowPowerMode", c.hasLowPowerMode())
                if (Build.VERSION.SDK_INT >= 33) {
                    j.put("hasSatellitePvt", c.hasSatellitePvt())
                    j.put("hasMeasurementCorrelationVectors", c.hasMeasurementCorrelationVectors())
                }
                if (Build.VERSION.SDK_INT >= 34) {
                    val sig = JSONArray()
                    var l5 = false
                    for (t in c.gnssSignalTypes) {
                        sig.put(JSONObject()
                            .put("constellation", constellation(t.constellationType))
                            .put("carrier_hz", t.carrierFrequencyHz)
                            .put("band", band(t.carrierFrequencyHz))
                            .put("code", t.codeType))
                        if (abs(t.carrierFrequencyHz - L5_HZ) < 2e6) l5 = true
                    }
                    j.put("signal_types", sig)
                    j.put("supports_l5", if (sig.length() == 0) JSONObject.NULL else l5)
                }
            }.onFailure { j.put("capabilities_error", it.toString()) }
            runCatching {
                val ants = JSONArray()
                lm.gnssAntennaInfos?.forEach { ants.put(it.carrierFrequencyMHz) }
                j.put("antenna_carrier_mhz", ants)
            }
        } else {
            j.put("note", "GnssCapabilities needs Android 12 or later")
        }
        return j
    }

    /** Does the chip say it supports L5? null when Android can't tell (before Android 14). */
    fun supportsL5(lm: LocationManager): Boolean? {
        if (Build.VERSION.SDK_INT < 34) return null
        return runCatching {
            val types = lm.gnssCapabilities.gnssSignalTypes
            if (types.isEmpty()) null else types.any { abs(it.carrierFrequencyHz - L5_HZ) < 2e6 }
        }.getOrNull()
    }

    fun constellation(t: Int): String = when (t) {
        1 -> "GPS"; 2 -> "SBAS"; 3 -> "GLONASS"; 4 -> "QZSS"; 5 -> "BEIDOU"; 6 -> "GALILEO"; 7 -> "IRNSS"
        else -> "UNKNOWN"
    }
}
