"""Tables and plots for the car-run check (after tools/car_run_check.py and tools/car_run_compare.py).

    python tools/car_run_report.py --build build/lap --out out/car_runs [--rides data/drives]

Everything goes to --out (not committed). Stations only; no positions are written.
"""
from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter1d as gf
from scipy.spatial import cKDTree
from pyproj import Transformer

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import car_run_compare as C

RACE, REV, MODEL, BOTH = "#257de0", "#f47230", "#6b6b6b", "#00b894"
G = 9.80665
SHIFTS = np.arange(-60, 101, 5)


def style(ax):
    ax.grid(alpha=.25, lw=.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def build_profile(lap):
    zs = gf(lap.z, 3.0)
    return zs, np.gradient(zs, lap.s)


def shift_scan(lap, rt, out):
    """How far along the built height profile is from the car's accelerometer grade (both directions)."""
    zs, dz = build_profile(lap)
    rows = []
    for col in [c for c in rt.columns if c.startswith("grade_")]:
        g = rt[col].to_numpy(); ok = np.isfinite(g)
        res = [np.sqrt(np.mean(gf(np.where(ok, g - np.interp(rt.s + d, lap.s, dz), 0), 2.5)[ok] ** 2)) for d in SHIFTS]
        k = int(np.argmin(res))
        rows.append(dict(pass_=col[6:], bins=int(ok.sum()), best_shift_m=int(SHIFTS[k]),
                         grade_rms_at_0=round(res[list(SHIFTS).index(0)] * 100, 2), grade_rms_at_best=round(res[k] * 100, 2)))
    df = pd.DataFrame(rows)
    df.to_csv(out / "profile_shift_by_pass.csv", index=False)
    w = df.bins.to_numpy()
    best = float(np.round(np.average(df.best_shift_m, weights=w) / 5) * 5)
    return df, best


def ride_lag(lap, rt, rides: Path, out):
    """Each shared ride's own along-course offset against the car's grade, and the lag it implies."""
    T = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
    tr = cKDTree(np.c_[lap.map_e, lap.map_n])
    g_ = np.arange(len(lap.map_e), dtype=float)
    car = rt[[c for c in rt.columns if c.startswith("grade_")]].mean(axis=1).to_numpy()
    smap = rt.map_station.to_numpy(); ok = np.isfinite(car) & (rt.s > 0).to_numpy()
    rows = []
    for d in sorted(rides.glob("*")):
        f = d / "track.csv"
        if not f.exists():
            continue
        t = pd.read_csv(f)
        e, n = T.transform(t.lon.to_numpy(), t.lat.to_numpy())
        dist, i = tr.query(np.c_[e, n]); st = g_[i]
        sel = (dist < 15) & (st < 12500) & (t.speed_mps > 1.5).to_numpy()
        if sel.sum() < 100:
            continue
        grid = np.arange(0, 12500, 10.0); idx = (st[sel] // 10).astype(int)
        cnt = np.bincount(idx, minlength=len(grid))
        hb = np.bincount(idx, t.h_ellipsoid_m.to_numpy()[sel], len(grid)) / np.maximum(cnt, 1)
        have = cnt > 0; hb = np.interp(grid, grid[have], hb[have])
        grd = np.gradient(gf(hb, 1.5), 10)
        res = [np.sqrt(np.mean((gf(car[ok], 2) - np.interp(smap[ok] + dd, grid, grd)) ** 2)) for dd in SHIFTS]
        k = int(np.argmin(res)); v = float(np.median(t.speed_mps.to_numpy()[sel]))
        rows.append(dict(ride=f"ride {len(rows) + 1}", points_on_stretch=int(sel.sum()), best_shift_m=int(SHIFTS[k]),
                         grade_rms_at_0=round(res[list(SHIFTS).index(0)] * 100, 2), grade_rms_at_best=round(res[k] * 100, 2),
                         median_speed_kph=round(v * 3.6, 1), implied_lag_s=round(SHIFTS[k] / v, 1)))
    df = pd.DataFrame(rows)
    df.to_csv(out / "ride_lag.csv", index=False)
    return df


def runs_of(mask, s, min_len):
    m = np.r_[False, mask, False]
    ed = np.flatnonzero(np.diff(m.astype(int)))
    return [(a, b) for a, b in zip(ed[::2], ed[1::2]) if s[b - 1] - s[a] >= min_len]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--rides", type=Path)
    a = ap.parse_args()
    out = a.out
    lap = C.Lap(a.build)
    rt = pd.read_csv(out / "roll_by_10m.csv")
    vt = pd.read_csv(out / "vertical_by_10m.csv")
    lt = pd.read_csv(out / "lateral_by_10m.csv")
    P = C.load_passes(out, lap.L)
    summ = json.loads((out / "summary.json").read_text())

    # ---------------- profile shift
    sh, best = shift_scan(lap, rt, out)
    print(sh.to_string()); print("weighted best shift", best)
    if a.rides:
        rl = ride_lag(lap, rt, a.rides, out); print(rl.to_string())
    summ["profile_shift_m"] = best

    # ---------------- elevation, with and without the shift
    zs, dz = build_profile(lap)
    rows, ser = [], {}
    for p in P:
        b = p["baro"]
        if len(b) < 2000:
            continue
        t = b.t_ns.to_numpy() / 1e9
        st = np.interp(t - summ["elevation"]["lag_s"], t, b.s.to_numpy())
        h = b.h_baro.to_numpy() - 0.012 * b.speed.to_numpy() ** 2     # cabin term fitted on these runs
        for shift in (0.0, best):
            d = h - np.interp(st + shift, lap.s, lap.z)
            dd = d - gf(d, 600)                                         # 60 s: level and weather out
            rows.append(dict(pass_=p["name"], shift_m=shift, rms_m=round(float(np.std(dd)), 2),
                             p95_abs_m=round(float(np.percentile(np.abs(dd), 95)), 2)))
            ser[(p["name"], shift)] = (st, dd, h - gf(d, 600))
    el = pd.DataFrame(rows); el.to_csv(out / "elevation_rms.csv", index=False); print(el.to_string())

    # per-place residual after the shift, reverse long passes + race, 10 m bins, 50 m smoothing
    edges = np.arange(-900, 12400, 10.0); mid = edges[:-1] + 5
    stack = {"race": [], "reverse": []}
    for (name, shift), (st, dd, _) in ser.items():
        if shift != best:
            continue
        v, _ = C.bin_mean(st, dd, edges)
        stack[[p["dir"] for p in P if p["name"] == name][0]].append(v)
    er = {k: (np.nanmean(np.vstack(v), axis=0) if v else np.full(len(mid), np.nan)) for k, v in stack.items()}
    # accelerometer height (integrated grade residual), as an independent check
    gcols = [c for c in rt.columns if c.startswith("grade_")]
    gm = rt[gcols].mean(axis=1).to_numpy()
    gres = np.where(np.isfinite(gm), gm - np.interp(rt.s + best, lap.s, dz), 0.0)
    hacc = np.cumsum(gres) * 10; hacc = hacc - gf(hacc, 25)
    hacc[~np.isfinite(gm)] = np.nan
    e_tab = pd.DataFrame(dict(s=mid, map_station=lap.at(mid, lap.smap).round(), baro_race=er["race"], baro_rev=er["reverse"],
                              accel=np.interp(mid, rt.s, hacc)))
    e_tab["baro"] = e_tab[["baro_race", "baro_rev"]].mean(axis=1)
    e_tab["baro50"] = C.nan_lowpass(e_tab.baro.to_numpy(), 2.5)
    e_tab["acc50"] = C.nan_lowpass(e_tab.accel.to_numpy(), 2.5)
    e_tab.to_csv(out / "elevation_resid_by_10m.csv", index=False)
    ok = e_tab.baro50.notna() & e_tab.acc50.notna()
    summ["elev_baro_vs_accel_corr"] = float(np.corrcoef(e_tab.baro50[ok], e_tab.acc50[ok])[0, 1])
    # worst places: both sensors agree in sign, |baro| > 1.0 m
    agree = ok & (np.sign(e_tab.baro50) == np.sign(e_tab.acc50)) & (e_tab.baro50.abs() > 1.0) & (e_tab.acc50.abs() > 0.5)
    worst = []
    for i0, i1 in runs_of(agree.to_numpy(), e_tab.s.to_numpy(), 20):
        seg = e_tab.iloc[i0:i1]; k = seg.baro50.abs().idxmax()
        worst.append(dict(from_s=int(seg.s.iloc[0] - 5), to_s=int(seg.s.iloc[-1] + 5), map_station=int(e_tab.map_station[k]),
                          place=C.place(e_tab.map_station[k]), baro_m=round(e_tab.baro50[k], 2), accel_m=round(e_tab.acc50[k], 2),
                          kind="real road higher than built" if e_tab.baro50[k] > 0 else "real road lower than built"))
    wdf = pd.DataFrame(worst); wdf.to_csv(out / "elevation_worst.csv", index=False)
    print(wdf.to_string())

    # ---------------- plots: elevation
    fig, ax = plt.subplots(3, 1, figsize=(15, 10), sharex=True)
    m = (lap.s > -900) & (lap.s < 12400)
    ax[0].plot(lap.s[m] / 1000, lap.z[m], color=MODEL, lw=1.2, label="built road height (v16w)")
    for (name, shift), (st, dd, hlev) in ser.items():
        if shift == best:
            dr = [p["dir"] for p in P if p["name"] == name][0]
            ax[0].plot((st - best) / 1000, hlev, color=RACE if dr == "race" else REV, lw=.7, alpha=.8)
    ax[0].plot([], [], color=RACE, label="car baro, race direction"); ax[0].plot([], [], color=REV, label="car baro, reverse")
    ax[0].set_ylabel("height (m)"); ax[0].legend(loc="upper right", frameon=False); style(ax[0])
    ax[0].set_title("Road height: car barometer (levelled per minute) against the built profile")
    for (name, shift), (st, dd, _) in ser.items():
        dr = [p["dir"] for p in P if p["name"] == name][0]
        if shift == 0.0:
            ax[1].plot(st / 1000, gf(dd, 20), color=RACE if dr == "race" else REV, lw=.8)
    ax[1].axhspan(-0.6, 0.6, color=MODEL, alpha=.12, lw=0)
    ax[1].set_ylabel("car - built (m)\nas built"); style(ax[1])
    ax[2].plot(e_tab.s / 1000, e_tab.baro50, color=BOTH, lw=1.2, label=f"barometer, build moved {best:+.0f} m")
    ax[2].plot(e_tab.s / 1000, e_tab.acc50, color=MODEL, lw=1, ls="--", label="accelerometer grade, integrated")
    ax[2].axhspan(-0.6, 0.6, color=MODEL, alpha=.12, lw=0, label="one-pass baro noise (about 0.6 m)")
    ax[2].set_ylabel("car - built (m)\nafter shift"); ax[2].set_xlabel("station (km from the start line, race direction)")
    ax[2].legend(loc="upper right", frameon=False); style(ax[2])
    fig.tight_layout(); fig.savefig(out / "elevation.png", dpi=110); plt.close(fig)

    # ---------------- plot: grade and shift scan
    fig, ax = plt.subplots(2, 1, figsize=(15, 7))
    gb0 = np.interp(rt.s, lap.s, dz) * 100
    gbs = np.interp(rt.s + best, lap.s, dz) * 100
    ax[0].plot(rt.s / 1000, gb0, color=MODEL, lw=1, label="built grade")
    ax[0].plot(rt.s / 1000, gbs, color=MODEL, lw=1, ls=":", label=f"built grade moved {best:+.0f} m")
    ax[0].plot(rt.s / 1000, gf(np.where(np.isfinite(gm), gm, np.nan), 2) * 100, color=BOTH, lw=1, label="car accelerometer grade")
    ax[0].set_ylabel("grade (%)"); ax[0].legend(frameon=False, loc="upper right"); style(ax[0])
    for col in gcols:
        g = rt[col].to_numpy(); ok_ = np.isfinite(g)
        res = [np.sqrt(np.mean(gf(np.where(ok_, g - np.interp(rt.s + d, lap.s, dz), 0), 2.5)[ok_] ** 2)) * 100 for d in SHIFTS]
        dr = "race" if col[-1] in "3456" else "reverse"
        ax[1].plot(SHIFTS, res, color=RACE if dr == "race" else REV, lw=1, marker="o", ms=3)
    ax[1].plot([], [], color=RACE, label="race-direction passes"); ax[1].plot([], [], color=REV, label="reverse passes")
    ax[1].set_xlabel("built profile moved along the course (m, + = towards the finish)"); ax[1].set_ylabel("grade misfit (% rms)")
    ax[1].legend(frameon=False); style(ax[1])
    fig.tight_layout(); fig.savefig(out / "grade_and_shift.png", dpi=110); plt.close(fig)

    # ---------------- lateral
    fig, ax = plt.subplots(2, 1, figsize=(15, 7), sharex=True)
    ax[0].plot(lt.s / 1000, lt.lat_race, color=RACE, lw=.9, label="race direction (expect + lane)")
    ax[0].plot(lt.s / 1000, lt.lat_rev, color=REV, lw=.9, label="reverse (expect - lane)")
    ax[0].plot(lt.s / 1000, lt.lane_expected, color=MODEL, lw=.8, ls=":", label="+/- width/4")
    ax[0].plot(lt.s / 1000, -lt.lane_expected, color=MODEL, lw=.8, ls=":")
    ax[0].set_ylabel("car left of built line (m)"); ax[0].legend(frameon=False, loc="upper right"); style(ax[0])
    ax[1].plot(lt.s / 1000, lt.resid_best, color=BOTH, lw=1, label="centreline error estimate (mean of both directions where driven both ways, else lane removed)")
    ax[1].axhspan(-3, 3, color=MODEL, alpha=.12, lw=0, label="single-pass GNSS band (about +/-3 m, 95 %)")
    ax[1].plot(lt.s / 1000, lt.map_line_off, color=MODEL, lw=.8, ls="--", label="map line relative to built line")
    ax[1].set_ylabel("m"); ax[1].set_xlabel("station (km)"); ax[1].legend(frameon=False, loc="upper right", fontsize=8); style(ax[1])
    fig.tight_layout(); fig.savefig(out / "lateral.png", dpi=110); plt.close(fig)
    flag = (lt.resid_best.abs() > 3.0).to_numpy()
    lw_rows = []
    for i0, i1 in runs_of(flag, lt.s.to_numpy(), 30):
        seg = lt.iloc[i0:i1]; k = seg.resid_best.abs().idxmax()
        lw_rows.append(dict(from_s=int(seg.s.iloc[0] - 5), to_s=int(seg.s.iloc[-1] + 5), map_station=int(lt.map_station[k]),
                            place=C.place(lt.map_station[k]), offset_m=round(lt.resid_best[k], 1),
                            both_dirs=bool(np.isfinite(lt.mean_both[k])), map_line_off_m=round(lt.map_line_off[k], 1)))
    lwd = pd.DataFrame(lw_rows); lwd.to_csv(out / "lateral_worst.csv", index=False); print(lwd.to_string())

    # ---------------- roughness and bumps vs road events
    rms_race = vt[[c for c in vt.columns if c.startswith("rms_") and c[-1] in "3456"]].mean(axis=1) / G
    rms_rev = vt[[c for c in vt.columns if c.startswith("rms_") and c[-1] in "12"]].mean(axis=1) / G
    pk = vt[[c for c in vt.columns if c.startswith("pk_")]].max(axis=1) / G
    lo_cols = [c for c in vt.columns if c.startswith("lo_")]
    ev = pd.concat([pd.read_csv(C.ROOT / "data/road_events.csv").assign(file="road_events"),
                    pd.read_csv(C.ROOT / "data/pace_events.csv").assign(file="pace_events")])
    ev = ev[(ev.station_from_m < 12300) & ev.event.isin(["bump", "jump", "crest", "blind_crest", "compression", "dip", "bumpy_section"])]
    erows = []
    base = pk.rolling(61, center=True, min_periods=5).median()
    for _, e in ev.iterrows():
        msk = (vt.map_station >= e.station_from_m - 30) & (vt.map_station <= e.station_to_m + 30)
        if not msk.any() or pk[msk].isna().all():
            continue
        k = pk[msk].idxmax()
        heave = np.nanmax(np.abs(vt.loc[msk, lo_cols].to_numpy())) / G
        erows.append(dict(file=e.file, corner=e.corner, event=e.event, sev=e.severity, from_m=e.station_from_m, to_m=e.station_to_m,
                          bump_peak_g=round(pk[k], 2), local_g=round(base[k], 2), ratio=round(pk[k] / base[k], 1),
                          at_map=int(vt.map_station[k]), heave_g=round(heave, 2)))
    edf = pd.DataFrame(erows); edf.to_csv(out / "events_vs_measured.csv", index=False); print(edf.to_string())
    fig, ax = plt.subplots(2, 1, figsize=(15, 7), sharex=True)
    ax[0].plot(vt.s / 1000, gf(rms_race.to_numpy(), 1), color=RACE, lw=.9, label="race direction")
    ax[0].plot(vt.s / 1000, gf(rms_rev.to_numpy(), 1), color=REV, lw=.9, label="reverse")
    for _, e in ev.iterrows():
        x0 = float(np.interp(e.station_from_m, lap.smap, lap.s)) / 1000; x1 = float(np.interp(e.station_to_m, lap.smap, lap.s)) / 1000
        ax[0].axvspan(x0, x1, color=MODEL, alpha=.10, lw=0)
    ax[0].set_ylabel("vertical rms 0.5-20 Hz (g)"); ax[0].legend(frameon=False, loc="upper right"); style(ax[0])
    ax[0].set_title("Road roughness felt by the car (grey: our road events)")
    for c in lo_cols:
        dr = "race" if c[-1] in "3456" else "reverse"
        ax[1].plot(vt.s / 1000, vt[c] / G, color=RACE if dr == "race" else REV, lw=.8)
        ax[1].plot(vt.s / 1000, vt["pred_" + c[3:]] / G, color=MODEL, lw=.7, ls=":")
    ax[1].plot([], [], color=MODEL, ls=":", label="predicted from the built profile at the car's speed")
    ax[1].set_ylabel("heave below 2 Hz (g)"); ax[1].set_xlabel("station (km)"); ax[1].legend(frameon=False); style(ax[1])
    fig.tight_layout(); fig.savefig(out / "roughness.png", dpi=110); plt.close(fig)
    overlap = rms_race.notna() & rms_rev.notna()
    summ["rough_corr_race_rev"] = float(np.corrcoef(gf(rms_race[overlap].to_numpy(), 2.5), gf(rms_rev[overlap].to_numpy(), 2.5))[0, 1])
    summ["rough_median_g"] = dict(race=float(rms_race.median()), reverse=float(rms_rev.median()))

    # ---------------- roll / crossfall
    rcols = [c for c in rt.columns if c.startswith("roll_")]
    fig, ax = plt.subplots(1, 1, figsize=(15, 4))
    for c in rcols:
        dr = "race" if c[-1] in "3456" else "reverse"
        ax.plot(rt.s / 1000, gf(rt[c].to_numpy(), 2), color=RACE if dr == "race" else REV, lw=.8)
    cam = [(9880, 10080, "Appledene"), (1560, 1680, "Selborne Dr"), (1960, 2060, "Quarterbridge exit"), (9380, 9460, "Greeba Castle")]
    for a0, a1, nm in cam:
        ax.axvspan(float(np.interp(a0, lap.smap, lap.s)) / 1000, float(np.interp(a1, lap.smap, lap.s)) / 1000, color=MODEL, alpha=.15, lw=0)
    ax.set_ylabel("roll after body roll removed (deg)\n+ = left side up"); ax.set_xlabel("station (km)")
    ax.set_title("Crossfall from the accelerometer (relative to each run's mean; grey: our off-camber corners)")
    ax.plot([], [], color=RACE, label="race direction"); ax.plot([], [], color=REV, label="reverse"); ax.legend(frameon=False); style(ax)
    fig.tight_layout(); fig.savefig(out / "roll.png", dpi=110); plt.close(fig)
    crow = []
    for a0, a1, nm in cam:
        msk = (rt.map_station >= a0) & (rt.map_station <= a1)
        for c in rcols:
            if rt.loc[msk, c].notna().sum() > 3:
                crow.append(dict(corner=nm, pass_=c[5:], roll_mean_deg=round(rt.loc[msk, c].mean(), 2),
                                 roll_min=round(rt.loc[msk, c].min(), 2), roll_max=round(rt.loc[msk, c].max(), 2),
                                 lat_g=round(rt.loc[msk, "latg_" + c[5:]].mean(), 2)))
    cdf = pd.DataFrame(crow); cdf.to_csv(out / "camber_corners.csv", index=False); print(cdf.to_string())
    # biggest sustained roll departures (over 50 m, > 1.5 deg from the run mean)
    rr = []
    for c in rcols:
        x = gf(rt[c].to_numpy(), 2.5)
        for i0, i1 in runs_of(np.abs(np.nan_to_num(x)) > 1.5, rt.s.to_numpy(), 40):
            k = i0 + int(np.nanargmax(np.abs(x[i0:i1])))
            rr.append(dict(pass_=c[5:], from_s=int(rt.s[i0]), to_s=int(rt.s[i1 - 1]), map_station=int(rt.map_station[k]),
                           place=C.place(rt.map_station[k]), roll_deg=round(x[k], 1), lat_g=round(rt["latg_" + c[5:]][k], 2)))
    pd.DataFrame(rr).to_csv(out / "roll_worst.csv", index=False); print(pd.DataFrame(rr).to_string())
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
