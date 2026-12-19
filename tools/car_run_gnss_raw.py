"""Summarise a Course Logger gnss_raw.txt (GnssLogger "Raw" rows) per epoch: signal strength, signals,
dual-frequency share, carrier-phase continuity. Read-only; the file is parsed as text, nothing run.

    python tools/car_run_gnss_raw.py RUN_DIR OUT_CSV
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ADR_VALID, ADR_RESET, ADR_SLIP = 1, 2, 4


def read_raw(path: Path) -> pd.DataFrame:
    header, rows = None, []
    with path.open() as f:
        for line in f:
            if line.startswith("# Raw,"):
                header = line[2:].strip().split(",")
            elif line.startswith("Raw,"):
                rows.append(line.strip().split(","))
    df = pd.DataFrame(rows, columns=header)
    for c in ("Cn0DbHz", "CarrierFrequencyHz", "AccumulatedDeltaRangeState", "ConstellationType", "Svid",
              "MultipathIndicator", "ChipsetElapsedRealtimeNanos", "State", "HardwareClockDiscontinuityCount",
              "PseudorangeRateUncertaintyMetersPerSecond", "AccumulatedDeltaRangeMeters"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def summarise(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["L5"] = (df["CarrierFrequencyHz"] - 1176.45e6).abs() < 1e6
    adr = df["AccumulatedDeltaRangeState"].fillna(0).astype(int)
    df["adr_ok"] = (adr & ADR_VALID) > 0
    df["adr_slip"] = (adr & (ADR_RESET | ADR_SLIP)) > 0
    g = df.groupby("ChipsetElapsedRealtimeNanos")
    out = pd.DataFrame(dict(
        signals=g.size(),
        sats=g["Svid"].nunique(),
        l5_signals=g["L5"].sum(),
        cn0_mean=g["Cn0DbHz"].mean(),
        cn0_top4=g["Cn0DbHz"].apply(lambda x: x.nlargest(4).mean()),
        cn0_weak_share=g["Cn0DbHz"].apply(lambda x: float((x < 25).mean())),
        adr_ok_share=g["adr_ok"].mean(),
        adr_slips=g["adr_slip"].sum(),
        multipath_flags=g["MultipathIndicator"].apply(lambda x: int((x == 1).sum())),
        clock_disc=g["HardwareClockDiscontinuityCount"].max(),
    )).reset_index().rename(columns={"ChipsetElapsedRealtimeNanos": "t_ns"})
    return out


if __name__ == "__main__":
    run, out = Path(sys.argv[1]), Path(sys.argv[2])
    raw = read_raw(run / "gnss_raw.txt")
    s = summarise(raw)
    s.to_csv(out, index=False)
    cons = raw.groupby("ConstellationType")["Svid"].nunique().to_dict()
    print(run.name, "epochs", len(s), "rows", len(raw), "constellations (type: svids)", cons)
    print("L5 share of signals %.2f" % ((raw["CarrierFrequencyHz"] - 1176.45e6).abs() < 1e6).mean())
    print("clock discontinuities", raw["HardwareClockDiscontinuityCount"].nunique())
    print(s.describe().T[["mean", "25%", "50%", "75%", "min", "max"]].round(2).to_string())
