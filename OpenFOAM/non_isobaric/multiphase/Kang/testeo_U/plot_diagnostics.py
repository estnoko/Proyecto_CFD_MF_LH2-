#!/usr/bin/env python3
"""
Quick diagnostic plot for an in-progress simulation.
Generates a 2x2 dashboard: pressure evolution, latest temperature profile,
alpha profile, and a simulation progress indicator.

Usage:
    python plot_diagnostics.py LF_30_n3_1
    python plot_diagnostics.py LF_80_n3_1
    python plot_diagnostics.py  # runs for all cases with data
"""

import os
import sys
import glob
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

CASE_CONFIG = {
    "LF_30": {
        "liquid_level_m": 0.24,
        "tank_height_m": 0.8,
        "end_time_s": 8500,
        "title": "LF = 0.3",
    },
    "LF_80": {
        "liquid_level_m": 0.64,
        "tank_height_m": 0.8,
        "end_time_s": 5520,
        "title": "LF = 0.8",
    },
}


def get_lf_key(case_name):
    parts = case_name.split("_")
    if len(parts) >= 2:
        return f"{parts[0]}_{parts[1]}"
    return None


def read_probe_pressure(case_dir):
    probe_dir = os.path.join(case_dir, "postProcessing", "pressureProbe")
    if not os.path.isdir(probe_dir):
        return None, None

    time_dirs = sorted(os.listdir(probe_dir), key=float)
    all_time, all_pressure = [], []

    for td in time_dirs:
        fpath = os.path.join(probe_dir, td, "p")
        if not os.path.isfile(fpath):
            continue
        data = np.loadtxt(fpath, comments="#")
        if data.ndim == 1:
            data = data.reshape(1, -1)
        all_time.append(data[:, 0])
        all_pressure.append(data[:, 1])

    if not all_time:
        return None, None

    time = np.concatenate(all_time)
    pressure = np.concatenate(all_pressure)
    idx = np.argsort(time)
    return time[idx], pressure[idx]


def get_available_times(case_dir):
    profiles_dir = os.path.join(
        case_dir, "postProcessing", "temperatureProfiles"
    )
    if not os.path.isdir(profiles_dir):
        return []
    times = []
    for d in os.listdir(profiles_dir):
        try:
            times.append(float(d))
        except ValueError:
            continue
    return sorted(times)


def read_profile(case_dir, time_str):
    profiles_dir = os.path.join(
        case_dir, "postProcessing", "temperatureProfiles"
    )
    td = os.path.join(profiles_dir, time_str)
    if not os.path.isdir(td):
        return None
    files = glob.glob(os.path.join(td, "centreline_*"))
    if not files:
        return None
    data = np.loadtxt(files[0])
    if data.ndim == 1:
        data = data.reshape(1, -1)
    if data.shape[1] < 4:
        return None
    return data[:, 0], data[:, 1], data[:, 2], data[:, 3]


def format_time_dir(t):
    if t == int(t):
        return str(int(t))
    return f"{t:g}"


def diagnose_case(case_dir, case_name, save=True):
    """Generate a 2x2 diagnostic dashboard for one case."""
    lf_key = get_lf_key(case_name)
    config = CASE_CONFIG.get(lf_key, {
        "liquid_level_m": 0.4, "tank_height_m": 0.8,
        "end_time_s": 8500, "title": case_name,
    })

    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    fig.suptitle(f"Diagnostics — {case_name} ({config['title']})",
                 fontsize=14, fontweight="bold")

    # ---- (0,0) Pressure vs time ----
    ax = axes[0, 0]
    time_p, pressure = read_probe_pressure(case_dir)
    if time_p is not None:
        ax.plot(time_p, pressure / 1e3, "b-", linewidth=1.2)
        ax.set_xlabel("Time / s")
        ax.set_ylabel("Pressure / kPa")
        ax.set_title("Pressure evolution")
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        ax.grid(True, alpha=0.3)

        current_time = time_p[-1]
        current_p = pressure[-1] / 1e3
        ax.axhline(current_p, color="r", ls="--", alpha=0.5)
        ax.annotate(
            f"t={current_time:.0f} s, P={current_p:.0f} kPa",
            xy=(current_time, current_p),
            fontsize=9, color="red",
        )
    else:
        ax.text(0.5, 0.5, "No pressure data", transform=ax.transAxes,
                ha="center", va="center")
        current_time = 0

    # ---- Get latest profile ----
    available = get_available_times(case_dir)

    # ---- (0,1) Latest vapour T profile ----
    ax = axes[0, 1]
    if available:
        latest_t = available[-1]
        result = read_profile(case_dir, format_time_dir(latest_t))
        if result is not None:
            z, T_gas, T_liquid, alpha_liq = result
            liquid_level = config["liquid_level_m"]

            # Vapour region
            vap = (alpha_liq < 0.5) & (z > liquid_level * 0.9)
            if np.sum(vap) > 1:
                ax.plot(T_gas[vap], (z[vap] - liquid_level) * 100,
                        "r-", linewidth=1.5, label="T.gas")
            # Liquid region
            liq = (alpha_liq > 0.5) & (z < liquid_level * 1.1)
            if np.sum(liq) > 1:
                ax.plot(T_liquid[liq], z[liq] * 100,
                        "b-", linewidth=1.5, label="T.liquid")

            ax.set_xlabel("Temperature / K")
            ax.set_ylabel("Height / cm")
            ax.set_title(f"Latest T profile (t = {latest_t:.0f} s)")
            ax.legend(fontsize=9)
            ax.grid(True, alpha=0.3)
        else:
            ax.text(0.5, 0.5, "No profile data", transform=ax.transAxes,
                    ha="center", va="center")
    else:
        ax.text(0.5, 0.5, "No profile data", transform=ax.transAxes,
                ha="center", va="center")

    # ---- (1,0) Alpha profile (latest) ----
    ax = axes[1, 0]
    if available:
        latest_t = available[-1]
        result = read_profile(case_dir, format_time_dir(latest_t))
        if result is not None:
            z, T_gas, T_liquid, alpha_liq = result
            ax.plot(alpha_liq, z * 100, "g-", linewidth=1.5)
            ax.axhline(config["liquid_level_m"] * 100, color="k",
                       ls="--", alpha=0.5, label="Initial interface")
            ax.set_xlabel("alpha.liquid")
            ax.set_ylabel("Height / cm")
            ax.set_title(f"Volume fraction (t = {latest_t:.0f} s)")
            ax.set_xlim(-0.05, 1.05)
            ax.legend(fontsize=9)
            ax.grid(True, alpha=0.3)

    # ---- (1,1) Progress summary ----
    ax = axes[1, 1]
    ax.axis("off")
    end_time = config["end_time_s"]
    progress = min(current_time / end_time * 100, 100) if end_time > 0 else 0

    info_lines = [
        f"Case: {case_name}",
        f"LF config: {config['title']}",
        f"End time: {end_time} s",
        f"Current time: {current_time:.1f} s",
        f"Progress: {progress:.1f} %",
        f"Available profiles: {len(available)}",
    ]

    if time_p is not None and len(time_p) > 10:
        # Estimate pressure rate
        dt = time_p[-1] - time_p[-min(100, len(time_p))]
        dp = pressure[-1] - pressure[-min(100, len(pressure))]
        if dt > 0:
            rate = dp / dt / 1e3  # kPa/s
            info_lines.append(f"dP/dt (recent): {rate:.2f} kPa/s")

    text = "\n".join(info_lines)
    ax.text(0.1, 0.9, text, transform=ax.transAxes,
            fontsize=12, verticalalignment="top",
            fontfamily="monospace",
            bbox=dict(boxstyle="round", facecolor="lightyellow", alpha=0.8))

    # Progress bar
    bar_y = 0.1
    ax.barh(bar_y, progress, height=0.08, color="green", alpha=0.6,
            transform=ax.transAxes)
    ax.barh(bar_y, 100, height=0.08, color="lightgray", alpha=0.3,
            transform=ax.transAxes)
    ax.text(0.5, bar_y, f"{progress:.0f}%", transform=ax.transAxes,
            ha="center", va="center", fontsize=11, fontweight="bold")

    fig.tight_layout()

    if save:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        out = os.path.join(base_dir, f"diagnostics_{case_name}.png")
        fig.savefig(out, dpi=150)
        print(f"Saved: {out}")

    return fig


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    if len(sys.argv) > 1:
        case_names = sys.argv[1:]
    else:
        case_names = []
        for d in sorted(os.listdir(base_dir)):
            if d.startswith("LF_") and os.path.isdir(os.path.join(base_dir, d)):
                pp = os.path.join(base_dir, d, "postProcessing")
                if os.path.isdir(pp):
                    case_names.append(d)

    if not case_names:
        print("No cases with postProcessing data found.")
        sys.exit(1)

    for cn in case_names:
        case_path = os.path.join(base_dir, cn)
        if not os.path.isdir(case_path):
            print(f"  Not found: {cn}")
            continue
        print(f"Diagnosing {cn} ...")
        diagnose_case(case_path, cn)

    plt.show()


if __name__ == "__main__":
    main()
