#!/usr/bin/env python3
"""
Generate all 5 dedicated poster-mode vector PDF figures for the
DUNE Collaboration Meeting 2027 A0 vertical poster (garpol/poster-CM).

Reads strictly from read-only canonical data in:
  /afs/cern.ch/work/v/vgarciap/dune-tms-ana/FBG_Sensitivity_Analysis/
Writes ONLY into:
  /afs/cern.ch/work/v/vgarciap/poster-CM/figures/
"""
import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_poster")
os.makedirs("/tmp/mpl_poster", exist_ok=True)

import csv
import datetime
from collections import defaultdict

import numpy as np
import pandas as pd
import uproot
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as ticker
from scipy.optimize import curve_fit
from scipy.stats import linregress

# Paths (read-only inputs, local poster outputs)
DATA_BASE = "/afs/cern.ch/work/v/vgarciap/dune-tms-ana/FBG_Sensitivity_Analysis"
OUT_DIR = "/afs/cern.ch/work/v/vgarciap/poster-CM/figures"
os.makedirs(OUT_DIR, exist_ok=True)

# Official DUNE Logo Color Palette
DUNE_NAVY   = "#0D253F"
DUNE_BLUE   = "#245B8D"
DUNE_SKY    = "#5C9AD2"
DUNE_ORANGE = "#EC7024"
DUNE_AMBER  = "#F5A236"
CRYO_TEAL   = "#1F7A8C"
PASS_TINT   = "#E6F4F1"
RAW_GRAY    = "#B9CBD9"
INK_DARK    = "#152436"
INK_MUTED   = "#4E6278"
GRID_COLOR  = "#CFDCE9"
SPINE_COLOR = "#8BA3B8"

# Global poster typography
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Helvetica", "Arial"],
    "font.size": 12.5,
    "axes.labelsize": 13.5,
    "axes.labelcolor": INK_DARK,
    "axes.titlesize": 14.0,
    "axes.titlecolor": DUNE_NAVY,
    "axes.edgecolor": SPINE_COLOR,
    "axes.linewidth": 1.1,
    "xtick.labelsize": 11.8,
    "ytick.labelsize": 11.8,
    "xtick.color": INK_DARK,
    "ytick.color": INK_DARK,
    "legend.fontsize": 11.2,
    "text.color": INK_DARK,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def style_axes(ax, hide_top_right=True):
    ax.set_facecolor("white")
    ax.grid(True, linestyle=":", color=GRID_COLOR, linewidth=0.9, alpha=0.85, zorder=0)
    if hide_top_right:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)


# ============================================================================
# 1. fig0_calibration_workflow.pdf (figsize 7.0 x 5.1)
# ============================================================================
def make_fig0_workflow():
    print("\n[1/5] Generating fig0_calibration_workflow.pdf ...")
    root_path = os.path.join(DATA_BASE, "data_root", "20260609.root")
    time_shift = datetime.timedelta(hours=2)

    with uproot.open(root_path) as f:
        peak_data = f["peak"].arrays(["t", "wav"], library="np")
        temp_data = f["temp"].arrays(["t", "temp"], library="np")

    t_temp_raw = temp_data["t"].reshape(-1)
    t_peak_raw = peak_data["t"][:, 0]
    t_temp_dt = np.array([datetime.datetime.utcfromtimestamp(t) for t in t_temp_raw])
    t_peak_dt = np.array([datetime.datetime.utcfromtimestamp(t) + time_shift for t in t_peak_raw])

    temp_vals = temp_data["temp"][:, 6]  # RTD 7
    wav_vals = (peak_data["wav"][:, 0, 0] * 1e9 + peak_data["wav"][:, 1, 0] * 1e9) / 2.0

    manual_plateaus = [
        ("P1", "14:01", "14:11"),
        ("P2", "14:24", "14:33"),
        ("P3", "14:51", "15:00"),
        ("P4", "15:13", "15:22"),
        ("P5", "15:41", "15:50"),
        ("P6", "16:09", "16:18"),
        ("P7", "16:25", "16:34"),
    ]
    date_str = "2026-06-09"
    p_stats = []
    for p_name, t0_s, tfin_s in manual_plateaus:
        t0_dt = datetime.datetime.strptime(f"{date_str} {t0_s}:00", "%Y-%m-%d %H:%M:%S")
        tfin_dt = datetime.datetime.strptime(f"{date_str} {tfin_s}:00", "%Y-%m-%d %H:%M:%S")
        m_temp = (t_temp_dt >= t0_dt) & (t_temp_dt <= tfin_dt)
        m_wav = (t_peak_dt >= t0_dt) & (t_peak_dt <= tfin_dt) & (wav_vals > 1500)
        p_stats.append((p_name, t0_dt, tfin_dt,
                        float(np.nanmean(temp_vals[m_temp])),
                        float(np.nanmean(wav_vals[m_wav]))))

    T_arr = np.array([p[3] for p in p_stats])
    W_arr = np.array([p[4] for p in p_stats])
    slope, intercept, r_val, _, std_err = linregress(T_arr, W_arr)
    slope_pmK = slope * 1000.0
    std_err_pmK = std_err * 1000.0
    print(f"  PEEK-4 R1 S1 fit: S = {slope_pmK:.2f} +/- {std_err_pmK:.2f} pm/K, R^2 = {r_val**2:.5f}")

    t_start = datetime.datetime.strptime(f"{date_str} 13:40:00", "%Y-%m-%d %H:%M:%S")
    t_end = datetime.datetime.strptime(f"{date_str} 16:45:00", "%Y-%m-%d %H:%M:%S")
    m_t = (t_temp_dt >= t_start) & (t_temp_dt <= t_end)
    m_w = (t_peak_dt >= t_start) & (t_peak_dt <= t_end) & np.isfinite(wav_vals) & (wav_vals > 1500)

    fig, (ax_a, ax_b) = plt.subplots(
        2, 1, figsize=(7.0, 5.15), dpi=300,
        gridspec_kw={"height_ratios": [1.15, 0.95], "hspace": 0.38}
    )
    fig.patch.set_alpha(0.0)

    # Panel (a)
    ax_a.set_facecolor("white")
    ax_a.grid(True, ls=":", color=GRID_COLOR, lw=0.85, alpha=0.85)
    ax_a_twin = ax_a.twinx()

    ax_a.plot(t_temp_dt[m_t], temp_vals[m_t], color=DUNE_NAVY, lw=2.3, zorder=3)
    ax_a_twin.plot(t_peak_dt[m_w][::10], wav_vals[m_w][::10], color=DUNE_ORANGE, lw=2.1, alpha=0.95, zorder=4)

    for lbl, t0_dt, tfin_dt, _, _ in p_stats:
        ax_a.axvspan(t0_dt, tfin_dt, color=DUNE_SKY, alpha=0.22, zorder=1)
        mid = t0_dt + (tfin_dt - t0_dt) / 2
        ax_a.text(
            mid, 95.2, lbl, ha="center", va="center", fontsize=10.5, fontweight="bold",
            color=DUNE_NAVY,
            bbox=dict(boxstyle="round,pad=0.20", facecolor="#EDF5FC", edgecolor=DUNE_SKY, lw=1.0),
            zorder=5,
        )

    ax_a.set_ylabel(r"$T_{\mathrm{RTD}}$ (K)", fontweight="bold", color=DUNE_NAVY)
    ax_a_twin.set_ylabel(r"$\lambda_B$ (nm)", fontweight="bold", color=DUNE_ORANGE)
    ax_a.tick_params(axis="y", labelcolor=DUNE_NAVY)
    ax_a_twin.tick_params(axis="y", labelcolor=DUNE_ORANGE)
    ax_a_twin.ticklabel_format(useOffset=False, style="plain", axis="y")
    ax_a_twin.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))
    ax_a_twin.set_ylim(1532.05, 1532.42)
    ax_a.set_ylim(75.5, 97.4)
    ax_a.set_xlim(t_start, t_end)
    ax_a.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax_a.set_xlabel("Time (UTC)", fontweight="bold", labelpad=4)
    ax_a.spines["top"].set_visible(False)
    ax_a_twin.spines["top"].set_visible(False)

    handles_a = [
        plt.Line2D([0], [0], color=DUNE_NAVY, lw=2.5, label="Ref. RTD 7"),
        plt.Line2D([0], [0], color=DUNE_ORANGE, lw=2.5, label=r"PEEK-4 S1 ($\lambda_B$)"),
        plt.Rectangle((0, 0), 1, 1, facecolor=DUNE_SKY, alpha=0.35, edgecolor=DUNE_SKY, label="Plateaus P1–P7"),
    ]
    ax_a.legend(handles=handles_a, loc="lower left", frameon=True, facecolor="white",
                edgecolor=GRID_COLOR, framealpha=0.96, fontsize=10.5)

    # Panel (b)
    style_axes(ax_b)
    T_dense = np.linspace(76.4, 93.6, 200)
    ax_b.plot(T_dense, slope * T_dense + intercept, color=DUNE_ORANGE, ls="--", lw=2.5, zorder=2,
              label=rf"Linear fit: $S = {slope_pmK:.2f}\ \mathrm{{pm/K}}$ ($R^2 = {r_val**2:.5f}$)")
    ax_b.plot(T_arr, W_arr, "o", color=DUNE_NAVY, markersize=8.5, markeredgecolor="white",
              markeredgewidth=1.0, zorder=4, label=r"Plateau averages ($\bar{T},\,\bar{\lambda}_B$)")

    ax_b.set_xlabel(r"Reference Temperature $\bar{T}_{\mathrm{RTD}}$ (K)", fontweight="bold", labelpad=5)
    ax_b.set_ylabel(r"$\bar{\lambda}_B$ (nm)", fontweight="bold")
    ax_b.ticklabel_format(useOffset=False, style="plain", axis="y")
    ax_b.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))
    ax_b.set_ylim(1532.06, 1532.51)
    ax_b.set_xlim(75.8, 94.0)
    ax_b.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GRID_COLOR,
                framealpha=0.96, fontsize=10.6)

    out = os.path.join(OUT_DIR, "fig0_calibration_workflow.pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.06, transparent=True)
    plt.close(fig)
    print(f"  Saved {out}")


# ============================================================================
# 2. fig_sensitivity_vs_area_ratio.pdf (figsize 8.6 x 5.0)
# ============================================================================
def make_fig_sensitivity():
    print("\n[2/5] Generating fig_sensitivity_vs_area_ratio.pdf ...")
    d_si = 125.0
    d_pi = 155.0
    rows = list(csv.DictReader(open(os.path.join(DATA_BASE, "reference", "sensitivity.csv"))))
    by_fiber = defaultdict(list)
    for r in rows:
        if r["polarization"] == "Mean" and r["used_in_analysis"] == "yes" and r["run"] != "GLOBAL" and r["sensor"] != "ALL":
            by_fiber[r["fiber"]].append(float(r["sensitivity_pm_per_K"]))

    fiber_specs = [
        ("PEEK-1",  "PEEK-1", "PEEK*",     434.0, 2.0, True),
        ("PEEK-2",  "PEEK-7", "PEEK*",     409.0, 6.0, True),
        ("PEEK-4",  "PEEK-4", "PEEK*",     390.0, 6.0, True),
        ("ORMO-1",  "FBGS-2", "Ormocer",   195.0, 1.0, False),
        ("ORMOT-1", "DW-3",   "Ormocer-T", 157.0, 3.0, False),
        ("PEEK-3",  "PEEK-3", "PEEK*",     155.0, 1.0, False),
        ("POLY-1",  "POLY-2", "Polyimide", 154.0, 1.0, False),
    ]

    data = []
    for pid, cid, mat, D, dD, fit_peek in fiber_specs:
        vals = np.array(by_fiber[cid], dtype=float)
        S_mean = float(np.mean(vals))
        S_sd = float(np.std(vals, ddof=1))
        b125 = (D**2 - d_si**2) / d_si**2
        db125 = (2.0 * D / d_si**2) * dD
        b155 = (D**2 - d_pi**2) / d_pi**2
        db155 = (2.0 * D / d_pi**2) * dD
        data.append((pid, mat, b125, db125, b155, db155, S_mean, S_sd, fit_peek))

    SB_REF = 0.4
    S_PI = [r[6] for r in data if r[0] == "POLY-1"][0]

    def fit_func(b155, dSmax, r_eff):
        return S_PI + dSmax * (r_eff * b155) / (1.0 + r_eff * b155)

    peek_pts = [r for r in data if r[8]]
    x_peek = np.array([r[4] for r in peek_pts])
    dx_peek = np.array([r[5] for r in peek_pts])
    S_peek = np.array([r[6] for r in peek_pts])
    dS_peek = np.array([r[7] for r in peek_pts])

    popt, pcov = curve_fit(fit_func, x_peek, S_peek, sigma=dS_peek, absolute_sigma=True, p0=[28.0, 0.22], maxfev=50000)
    for _ in range(15):
        eps = 1e-5
        dfdx = (fit_func(x_peek + eps, *popt) - fit_func(x_peek - eps, *popt)) / (2.0 * eps)
        sig_eff = np.sqrt(dS_peek**2 + (dfdx * dx_peek)**2)
        popt, pcov = curve_fit(fit_func, x_peek, S_peek, sigma=sig_eff, absolute_sigma=True, p0=popt, maxfev=50000)
    perr = np.sqrt(np.diag(pcov))
    S_asym = S_PI + popt[0]
    print(f"  S_PI = {S_PI:.2f}, S_asym = {S_asym:.1f} +/- {perr[0]:.1f} pm/K, Ec/Eeff = {popt[1]:.2f} +/- {perr[1]:.2f}")

    def b125_to_b155(b125):
        return (d_si / d_pi)**2 * (b125 + 1.0) - 1.0

    def b155_to_b125(b155):
        return (d_pi / d_si)**2 * (b155 + 1.0) - 1.0

    colors = {
        "PEEK*":     DUNE_NAVY,
        "Ormocer":   DUNE_ORANGE,
        "Ormocer-T": CRYO_TEAL,
        "Polyimide": DUNE_SKY,
    }
    markers = {
        "PEEK*":     "o",
        "Ormocer":   "s",
        "Ormocer-T": "^",
        "Polyimide": "D",
    }

    fig, ax = plt.subplots(figsize=(8.6, 5.05), dpi=300)
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("white")
    ax.grid(True, linestyle=":", color=GRID_COLOR, linewidth=0.95, alpha=0.85, zorder=0)

    # Shaded highlight around the thick PEEK high-sensitivity cluster
    ax.axhspan(18.0, 21.6, xmin=0.68, xmax=0.98, color="#FFF0E4", alpha=0.85, zorder=1)

    b155_curve = np.linspace(0.0, 7.6, 400)
    b125_curve = b155_to_b125(b155_curve)
    ax.plot(
        b125_curve, fit_func(b155_curve, *popt),
        color=DUNE_ORANGE, linestyle="--", linewidth=2.8,
        label="Thick PEEK model fit", zorder=2,
    )

    ax.axvline(b155_to_b125(0.0), color="#C0CFE0", linestyle=":", linewidth=1.2, zorder=1)

    ax.plot(
        [0.0], [SB_REF],
        marker="o", markersize=7.8, markerfacecolor="white",
        markeredgecolor=INK_MUTED, markeredgewidth=1.8, linestyle="None",
        label="Bare silica (James et al.)", zorder=5,
    )

    plotted = set()
    for pid, mat, b125, db125, b155, db155, S, dS, _ in data:
        lbl = mat if mat not in plotted else None
        plotted.add(mat)
        ax.errorbar(
            b125, S, xerr=db125, yerr=dS,
            fmt=markers[mat], color=colors[mat], markersize=7.8,
            markeredgecolor="white", markeredgewidth=0.7,
            capsize=4.0, elinewidth=1.7, capthick=1.4, label=lbl, zorder=4,
        )

    label_layout = {
        "PEEK-1": (0, 12, "center", "bottom"),
        "PEEK-2": (10, -14, "left", "top"),
        "PEEK-4": (-10, 12, "right", "bottom"),
        "PEEK-3": (12, -8, "left", "top"),
    }
    for pid, mat, b125, db125, b155, db155, S, dS, _ in data:
        if pid in label_layout:
            ox, oy, ha, va = label_layout[pid]
            ax.annotate(
                pid, xy=(b125, S), xytext=(ox, oy), textcoords="offset points",
                ha=ha, va=va, fontsize=11.0, fontweight="bold", color=INK_DARK, zorder=6,
            )

    # Bold DUNE-orange callout badge pointing to thick-PEEK cluster
    ax.annotate(
        "> 13× bare silica\n(18.2 – 20.6 pm/K)",
        xy=(9.6, 18.2), xytext=(6.6, 10.6),
        ha="center", va="center",
        fontsize=11.5, fontweight="bold", color="white",
        bbox=dict(boxstyle="round,pad=0.45", facecolor=DUNE_ORANGE, edgecolor="none"),
        arrowprops=dict(arrowstyle="-|>", color=DUNE_ORANGE, lw=2.2, shrinkA=2, shrinkB=5),
        zorder=7,
    )

    fit_summary = (
        r"$\mathbf{PEEK\ Fit\ (}\beta_{\mathrm{PEEK}}\mathbf{)}$" + "\n"
        rf"$S_b = {S_PI:.2f}\ \mathrm{{pm/K}}$ (POLY-1)" + "\n"
        rf"$S_{{\max}} = {S_asym:.0f} \pm {perr[0]:.0f}\ \mathrm{{pm/K}}$" + "\n"
        rf"$E_c / E_b = {popt[1]:.2f} \pm {perr[1]:.2f}$"
    )
    ax.text(
        0.96, 0.06, fit_summary, transform=ax.transAxes, ha="right", va="bottom",
        fontsize=10.8,
        bbox=dict(boxstyle="round,pad=0.48", facecolor="white", edgecolor=SPINE_COLOR, alpha=0.97),
        zorder=5,
    )

    ax.set_xlabel(r"Area ratio over bare silica, $\beta = (D^2 - d^2) / d^2$ ($d = 125\;\mu\mathrm{m}$)",
                  fontweight="bold", labelpad=6)
    ax.set_ylabel(r"Thermal sensitivity, $S$ (pm/K)", fontweight="bold", labelpad=5)
    ax.set_xlim(-0.55, 12.3)
    ax.set_ylim(-0.6, 23.8)

    ax.legend(
        loc="upper left", frameon=True, facecolor="white", framealpha=0.97,
        edgecolor=GRID_COLOR, fontsize=11.0, markerscale=1.05, labelspacing=0.4,
    )

    secax = ax.secondary_xaxis("top", functions=(b125_to_b155, b155_to_b125))
    secax.set_xlabel(
        r"PEEK-to-base area ratio, $\beta_{\mathrm{PEEK}} = (D^2 - d_b^2) / d_b^2$ ($d_b = 155\;\mu\mathrm{m}$)",
        fontweight="bold", labelpad=7, color=DUNE_BLUE, fontsize=12.2,
    )
    secax.set_xticks([0, 1, 2, 3, 4, 5, 6, 7])
    secax.tick_params(axis="x", colors=DUNE_BLUE)

    out = os.path.join(OUT_DIR, "fig_sensitivity_vs_area_ratio.pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.06, transparent=True)
    plt.close(fig)
    print(f"  Saved {out}")


# ============================================================================
# 3. fig_noise_reduction_benchmark.pdf (figsize 8.4 x 4.3)
# ============================================================================
def make_fig_noise():
    print("\n[3/5] Generating fig_noise_reduction_benchmark.pdf ...")
    root_path = os.path.join(DATA_BASE, "data_root", "20260609.root")
    with uproot.open(root_path) as f:
        peak_data = f["peak"].arrays(["t", "wav"], library="np")
        temp_data = f["temp"].arrays(["t", "temp"], library="np")

    t_temp = np.asarray(temp_data["t"], dtype=float).reshape(-1)
    t_peak = np.asarray(peak_data["t"][:, 0], dtype=float) + 7200.0
    temp_ref = np.asarray(temp_data["temp"][:, 6], dtype=float)

    wav_raw = (peak_data["wav"][:, 0, 0] * 1e9 + peak_data["wav"][:, 1, 0] * 1e9) / 2.0
    good = (wav_raw > 1500) & np.isfinite(wav_raw)
    t_peak_clean, wav_clean = t_peak[good], wav_raw[good]

    sens = 17.765
    dt_fbg = np.median(np.diff(t_peak_clean))
    n_win = max(1, int(round(1.0 / dt_fbg)))
    fbg_mK_all = (wav_clean - np.mean(wav_clean)) * 1000.0 / (sens / 1000.0)
    fbg_smooth_all = pd.Series(fbg_mK_all).rolling(n_win, center=True, min_periods=1).mean().values

    t0 = (datetime.datetime(2026, 6, 9, 15, 40) - datetime.datetime(1970, 1, 1)).total_seconds()
    tf = (datetime.datetime(2026, 6, 9, 15, 51) - datetime.datetime(1970, 1, 1)).total_seconds()
    t0_act = t0 + 120.0

    mT = (t_temp >= t0_act) & (t_temp <= tf)
    tT = t_temp[mT]
    t_min_T = (tT - t0_act) / 60.0
    T_mK = (temp_ref[mT] - float(np.mean(temp_ref[mT]))) * 1000.0

    t_peak_shifted = t_peak_clean - 10.5
    mW = (t_peak_shifted >= t0_act) & (t_peak_shifted <= tf)
    t_min_W = (t_peak_shifted[mW] - t0_act) / 60.0

    mW_wide = (t_peak_shifted >= t0 - 180.0) & (t_peak_shifted <= tf + 180.0)
    fbg_at_rtd = np.interp(tT, t_peak_shifted[mW_wide], fbg_smooth_all[mW_wide])
    fbg_mean = float(np.mean(fbg_at_rtd))
    fbg_rel = fbg_at_rtd - fbg_mean
    diff_mK = fbg_rel - T_mK
    rms_diff_full = float(np.sqrt(np.mean(diff_mK**2)))

    zoom_W = (t_min_W >= 2.0) & (t_min_W <= 7.0)
    zoom_T = (t_min_T >= 2.0) & (t_min_T <= 7.0)
    tW_z = t_min_W[zoom_W]
    tT_z = t_min_T[zoom_T]
    raw_z = (fbg_mK_all[mW] - fbg_mean)[zoom_W]
    filt_z = (fbg_smooth_all[mW] - fbg_mean)[zoom_W]
    rtd_z = T_mK[zoom_T]
    diff_z = diff_mK[zoom_T]

    trend_W = np.polyval(np.polyfit(tW_z, filt_z, 1), tW_z)
    trend_T = np.polyval(np.polyfit(tT_z, rtd_z, 1), tT_z)
    sigma_raw = float(np.sqrt(np.mean((raw_z - trend_W)**2)))
    sigma_filt = float(np.sqrt(np.mean((filt_z - trend_W)**2)))
    sigma_rtd = float(np.sqrt(np.mean((rtd_z - trend_T)**2)))
    print(f"  sigma_raw={sigma_raw:.1f}, sigma_filt={sigma_filt:.1f}, sigma_rtd={sigma_rtd:.1f}, rms_diff={rms_diff_full:.1f} mK")

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(8.4, 4.3), sharex=True, dpi=300,
        gridspec_kw={"height_ratios": [2.05, 1.1], "hspace": 0.14}
    )
    fig.patch.set_alpha(0.0)
    style_axes(ax1)
    style_axes(ax2)

    ax1.plot(tW_z, raw_z, color=RAW_GRAY, lw=0.75, alpha=0.85,
             label=rf"Raw FBG 125 Hz (RMS$_{{\mathrm{{fit}}}}$ = {sigma_raw:.1f} mK)")
    ax1.plot(tW_z, filt_z, color=DUNE_ORANGE, lw=2.3,
             label=rf"Filtered FBG 1 s (RMS$_{{\mathrm{{fit}}}}$ = {sigma_filt:.1f} mK)")
    ax1.plot(tT_z, rtd_z, color=DUNE_NAVY, lw=2.2, ls="--",
             label=rf"Ref. RTD (RMS$_{{\mathrm{{fit}}}}$ = {sigma_rtd:.1f} mK)")
    ax1.plot(tW_z, trend_W, color=DUNE_ORANGE, lw=1.1, ls=":", alpha=0.8)
    ax1.plot(tT_z, trend_T, color=DUNE_NAVY, lw=1.1, ls=":", alpha=0.8)

    ax1.set_ylabel(r"$T - \bar{T}$ (mK)", fontweight="bold")
    ax1.set_ylim(-58, 96)
    ax1.set_title(r"PEEK-4 Sensor 1 at $T \approx 83.5$ K (Run 1, P5)", fontweight="bold", pad=6, fontsize=12.8)
    ax1.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GRID_COLOR,
               framealpha=0.96, fontsize=10.2, labelspacing=0.28)

    ax2.axhline(0, color=SPINE_COLOR, lw=1.0, ls=":")
    ax2.axhspan(-rms_diff_full, rms_diff_full, color="#DCEAF7", alpha=0.85,
                label=rf"$\pm 1$ RMS band ({rms_diff_full:.1f} mK)")
    ax2.plot(tT_z, diff_z, color=DUNE_BLUE, lw=1.8, marker="o", markersize=4.4,
             label=r"$T_{\mathrm{FBG}} - T_{\mathrm{RTD}}$")

    ax2.set_xlabel("Time in plateau (min)", fontweight="bold", labelpad=5)
    ax2.set_ylabel(r"$\Delta T$ (mK)", fontweight="bold")
    ax2.set_ylim(-6.8, 10.6)
    ax2.set_xlim(2.0, 7.0)
    ax2.legend(loc="upper left", ncol=2, frameon=True, facecolor="white",
               edgecolor=GRID_COLOR, framealpha=0.96, fontsize=10.2, columnspacing=1.1)

    out = os.path.join(OUT_DIR, "fig_noise_reduction_benchmark.pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.06, transparent=True)
    plt.close(fig)
    print(f"  Saved {out}")


# ============================================================================
# 4. peek4_vs_peek3_rms_histogram_overlaid.pdf (figsize 8.6 x 4.3)
# ============================================================================
def make_fig_histogram():
    print("\n[4/5] Generating peek4_vs_peek3_rms_histogram_overlaid.pdf ...")
    PEEK4_RUNS = [
        {"file": "20260609.root", "date": (2026, 6, 9), "is_utc": True, "shift": 7200.0, "sens": 17.765, "trim": 120.0,
         "plateaus": [("P1_R1","14:00","14:11"),("P2_R1","14:22","14:33"),("P3_R1","14:50","15:01"),
                      ("P4_R1","15:12","15:23"),("P5_R1","15:40","15:51"),("P6_R1","16:08","16:19"),("P7_R1","16:24","16:35")]},
        {"file": "20260610.root", "date": (2026, 6, 10), "is_utc": True, "shift": 7200.0, "sens": 18.260, "trim": 120.0,
         "plateaus": [("P1_R2","14:03","14:13"),("P2_R2","14:20","14:30"),("P3_R2","14:45","14:55"),
                      ("P4_R2","15:12","15:23"),("P5_R2","15:38","15:48")]},
        {"file": "20260611.root", "date": (2026, 6, 11), "is_utc": False, "shift": 0.0, "sens": 18.669, "trim": 120.0,
         "plateaus": [("P1_R3","13:49","13:59"),("P2_R3","14:12","14:22"),("P3_R3","14:40","14:50"),
                      ("P4_R3","15:10","15:20"),("P5_R3","15:40","15:50"),("P6_R3","16:09","16:19"),
                      ("P7_R3","16:52","17:02"),("P8_R3","17:10","17:20")]},
    ]
    PEEK3_RUNS = [
        {"file": "20260326.root", "date": (2026, 3, 26), "is_utc": True, "shift": 7100.0, "sens": 3.0802, "trim": 120.0,
         "plateaus": [("P1_R1","13:40","13:49"),("P2_R1","14:02","14:11"),("P3_R1","14:23","14:32"),
                      ("P4_R1","14:41","14:50"),("P5_R1","14:57","15:06"),("P6_R1","15:15","15:24"),("P7_R1","15:33","15:42")]},
        {"file": "20260327.root", "date": (2026, 3, 27), "is_utc": True, "shift": 7100.0, "sens": 3.0623, "trim": 120.0,
         "plateaus": [("P1_R2","13:47","13:55"),("P2_R2","14:10","14:18"),("P3_R2","14:25","14:33"),
                      ("P4_R2","14:41","14:49"),("P5_R2","14:58","15:06"),("P6_R2","15:15","15:23"),("P7_R2","15:31","15:39")]},
        {"file": "20260420.root", "date": (2026, 4, 20), "is_utc": True, "shift": 14260.0, "sens": 3.1141, "trim": 30.0,
         "plateaus": [("P1_R3","17:13","17:15"),("P2_R3","17:19","17:21"),("P3_R3","17:26","17:28"),("P4_R3","17:57","17:59")]},
    ]

    def compute_rms(runs_cfg, rtd_idx, lag_s):
        out = []
        for run in runs_cfg:
            p = os.path.join(DATA_BASE, "data_root", run["file"])
            with uproot.open(p) as f:
                peak = f["peak"].arrays(["t", "wav"], library="np")
                temp = f["temp"].arrays(["t", "temp"], library="np")
            t_temp = np.asarray(temp["t"], dtype=float).reshape(-1)
            temp_ref = np.asarray(temp["temp"][:, rtd_idx], dtype=float)
            t_peak = np.asarray(peak["t"][:, 0], dtype=float) + run["shift"]
            wav_raw = (peak["wav"][:, 0, 0] * 1e9 + peak["wav"][:, 1, 0] * 1e9) / 2.0
            good = (wav_raw > 1500) & np.isfinite(wav_raw)
            t_clean, w_clean = t_peak[good], wav_raw[good]
            dt = np.median(np.diff(t_clean))
            n_win = max(1, int(round(1.0 / dt)))
            y, m, d = run["date"]
            for _, t0_s, tf_s in run["plateaus"]:
                h0, m0 = map(int, t0_s.split(":"))
                hf, mf = map(int, tf_s.split(":"))
                if not run["is_utc"]:
                    h0 -= 2
                    hf -= 2
                t0 = (datetime.datetime(y, m, d, h0, m0) - datetime.datetime(1970, 1, 1)).total_seconds()
                tf = (datetime.datetime(y, m, d, hf, mf) - datetime.datetime(1970, 1, 1)).total_seconds()
                mT = (t_temp >= t0 + run["trim"]) & (t_temp <= tf)
                tT, TT = t_temp[mT], temp_ref[mT]
                T_mK = (TT - np.mean(TT)) * 1000.0
                mW = (t_clean >= t0 - 180.0) & (t_clean <= tf + 180.0)
                fbg_mK = (w_clean[mW] - np.mean(w_clean[mW])) * 1000.0 / (run["sens"] / 1000.0)
                fbg_sub = pd.Series(fbg_mK).rolling(n_win, center=True, min_periods=1).mean().values
                fbg_at_rtd = np.interp(tT, t_clean[mW] - lag_s, fbg_sub)
                fbg_rel = fbg_at_rtd - np.mean(fbg_at_rtd)
                out.append(float(np.sqrt(np.mean((fbg_rel - T_mK)**2))))
        return np.array(out)

    rms_p4 = compute_rms(PEEK4_RUNS, 6, 10.5)
    rms_p3 = compute_rms(PEEK3_RUNS, 7, 11.0)
    mean_p4 = float(np.mean(rms_p4))
    mean_p4_clean = float(np.mean(rms_p4[rms_p4 < 10.0]))
    mean_p3 = float(np.mean(rms_p3))
    print(f"  PEEK-4: mean={mean_p4:.2f}, exc outliers={mean_p4_clean:.2f} | PEEK-3: mean={mean_p3:.2f}")

    bins = np.linspace(0, 20, 21)
    fig, ax = plt.subplots(figsize=(8.6, 4.3), dpi=300)
    fig.patch.set_alpha(0.0)
    style_axes(ax)

    # Shaded DUNE spec PASS region (0 to 5 mK)
    ax.axvspan(0, 5.0, color=PASS_TINT, alpha=0.95, zorder=0)
    ax.text(2.5, 8.75, "PASS (< 5 mK)", ha="center", va="center",
            fontsize=10.2, fontweight="bold", color=CRYO_TEAL, zorder=2)

    p4_lbl = (rf"$\mathbf{{PEEK\text{{-}}4}}$ (390 $\mu$m, thick)" + "\n"
              f"Mean = {mean_p4:.1f} mK ({mean_p4_clean:.1f} mK exc. outliers)")
    p3_lbl = (rf"$\mathbf{{PEEK\text{{-}}3}}$ (155 $\mu$m, thin)" + "\n"
              f"Mean = {mean_p3:.1f} mK")

    ax.hist(rms_p4, bins=bins, color=DUNE_BLUE, alpha=0.88, edgecolor="white",
            linewidth=1.2, rwidth=0.88, label=p4_lbl, zorder=3)
    ax.hist(rms_p3, bins=bins, color=DUNE_ORANGE, alpha=0.82, edgecolor="white",
            linewidth=1.2, rwidth=0.88, label=p3_lbl, zorder=3)

    # Bold vertical dashed DUNE FD-VD specification line at 5.0 mK
    ax.axvline(5.0, color=DUNE_ORANGE, linestyle="--", linewidth=3.0, zorder=5)
    ax.text(5.32, 8.05, "DUNE FD-VD Spec\n(< 5 mK)", ha="left", va="top",
            fontsize=11.0, fontweight="bold", color="white",
            bbox=dict(boxstyle="round,pad=0.35", facecolor=DUNE_ORANGE, edgecolor="none"),
            zorder=6)

    ax.set_xlabel(r"$\mathrm{RMS}(T_{\mathrm{FBG}} - T_{\mathrm{RTD}})$ (mK)", fontweight="bold", labelpad=5)
    ax.set_ylabel("Number of plateaus", fontweight="bold")
    ax.set_xlim(0, 18.5)
    ax.set_ylim(0, 9.3)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=GRID_COLOR,
              framealpha=0.97, fontsize=10.6, labelspacing=0.65)

    out = os.path.join(OUT_DIR, "peek4_vs_peek3_rms_histogram_overlaid.pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.06, transparent=True)
    plt.close(fig)
    print(f"  Saved {out}")


# ============================================================================
# 5. fig2_peek4_and_peek2_repeatability.pdf (panoramic figsize 13.6 x 3.25)
# ============================================================================
def make_fig_repeatability():
    print("\n[5/5] Generating fig2_peek4_and_peek2_repeatability.pdf ...")
    x_runs = np.array([0, 1, 2])
    p4_s1 = np.array([17.76, 18.26, 18.67])
    p4_s1_err = np.array([0.03, 0.09, 0.12])
    p4_s2 = np.array([19.38, 19.98, 19.37])
    p4_s2_err = np.array([0.08, 0.03, 0.07])

    p2_s1 = np.array([18.661, 18.643, 19.470])
    p2_s1_err = np.array([0.047, 0.367, 0.171])
    p2_s2 = np.array([20.141, 19.016, 19.889])
    p2_s2_err = np.array([0.354, 0.414, 0.068])
    p2_s3 = np.array([22.183, 18.986, 19.615])
    p2_s3_err = np.array([0.250, 0.372, 0.078])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 3.25), dpi=300, sharey=True)
    fig.patch.set_alpha(0.0)
    style_axes(ax1)
    style_axes(ax2)

    ax1.errorbar(x_runs, p4_s1, yerr=p4_s1_err, fmt="o-", color=DUNE_NAVY, lw=2.4,
                 capsize=5.0, elinewidth=1.8, markersize=8.5, zorder=3,
                 label=r"S1 ($\bar{S}_1 = 18.2 \pm 0.5$ pm/K)")
    ax1.errorbar(x_runs, p4_s2, yerr=p4_s2_err, fmt="s-", color=DUNE_ORANGE, lw=2.4,
                 capsize=5.0, elinewidth=1.8, markersize=8.5, zorder=3,
                 label=r"S2 ($\bar{S}_2 = 19.6 \pm 0.4$ pm/K)")
    ax1.set_xticks([0, 1, 2])
    ax1.set_xticklabels(["Run 1\n(09 Jun 2026)", "Run 2\n(10 Jun 2026)", "Run 3\n(11 Jun 2026)"], fontweight="bold")
    ax1.set_ylabel("Sensitivity (pm/K)", fontweight="bold")
    ax1.set_xlim(-0.35, 2.35)
    ax1.set_ylim(17.1, 23.3)
    ax1.set_title(r"(a) PEEK-4 ($D = 390 \pm 6\ \mu$m)", fontweight="bold", pad=8, fontsize=13.5)
    ax1.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GRID_COLOR,
               framealpha=0.96, fontsize=10.8)

    ax2.errorbar(x_runs, p2_s1, yerr=p2_s1_err, fmt="o-", color=DUNE_NAVY, lw=2.4,
                 capsize=5.0, elinewidth=1.8, markersize=8.5, zorder=3,
                 label=r"S1 ($\bar{S}_1 = 18.9 \pm 0.5$ pm/K)")
    ax2.errorbar(x_runs, p2_s2, yerr=p2_s2_err, fmt="s-", color=DUNE_ORANGE, lw=2.4,
                 capsize=5.0, elinewidth=1.8, markersize=8.5, zorder=3,
                 label=r"S2 ($\bar{S}_2 = 19.7 \pm 0.6$ pm/K)")
    ax2.errorbar(x_runs, p2_s3, yerr=p2_s3_err, fmt="^-", color=CRYO_TEAL, lw=2.4,
                 capsize=5.0, elinewidth=1.8, markersize=9.2, zorder=4,
                 label=r"S3 ($\bar{S}_3 = 20.3 \pm 1.7$ pm/K)")
    ax2.set_xticks([0, 1, 2])
    ax2.set_xticklabels(["Run 1\n(27 Feb 2025)", "Run 2\n(28 Feb 2025)", "Run 3\n(10 Mar 2025)"], fontweight="bold")
    ax2.set_xlim(-0.35, 2.35)
    ax2.set_title(r"(b) PEEK-2 ($D = 409 \pm 6\ \mu$m)", fontweight="bold", pad=8, fontsize=13.5)
    ax2.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=GRID_COLOR,
               framealpha=0.96, fontsize=10.8)

    plt.tight_layout(w_pad=2.0)
    out = os.path.join(OUT_DIR, "fig2_peek4_and_peek2_repeatability.pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.06, transparent=True)
    plt.close(fig)
    print(f"  Saved {out}")


if __name__ == "__main__":
    make_fig0_workflow()
    make_fig_sensitivity()
    make_fig_noise()
    make_fig_histogram()
    make_fig_repeatability()
    print("\nALL 5 POSTER-MODE FIGURES GENERATED SUCCESSFULLY.")
