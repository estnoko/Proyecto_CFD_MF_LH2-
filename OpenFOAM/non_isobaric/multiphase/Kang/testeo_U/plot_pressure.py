#!/usr/bin/env python3
"""
Plot pressure vs time from OpenFOAM probes for Kang et al. validation.

Reads pressureProbe postProcessing data from one or more case directories
and plots CFD pressure against experimental data from Kang et al.

Usage:
    python plot_pressure.py LF_30_n3_1
    python plot_pressure.py LF_30_n3_1 LF_30_n3_2 LF_30_n3_3
    python plot_pressure.py LF_80_n3_1
    python plot_pressure.py  # plots all available cases
"""

import os
import sys
import glob
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# Approximate experimental data from Kang et al. (Fig. 7) — pressure in kPa
# ---------------------------------------------------------------------------
EXP_DATA = {
    "LF_30": {
        "time_s":     [0,    1800,  3600,  5400,  7200,  8400],
        "pressure_kPa": [100,  200,   340,   560,   810,   1000],
        "label": "LF = 0.3 Exp.",
        "color": "#d4a843",   # yellow/gold
        "marker": "o",
    },
    "LF_80": {
        "time_s":     [0,    1200,  2400,  3600,  4200,  5000],
        "pressure_kPa": [100,  230,   435,   660,   900,   1000],
        "label": "LF = 0.8 Exp.",
        "color": "#2c3e6b",   # dark blue
        "marker": "o",
    },
}

# Color palette for CFD lines (cycled for multiple runs of the same LF)
CFD_COLORS = {
    "LF_30": ["#d4a843", "#c49520", "#a07a10", "#e8c060", "#f0d080",
              "#b8940f", "#cca830", "#ddb850"],
    "LF_80": ["#2c3e6b", "#3a5a9e", "#4e72b8", "#1a2a4f", "#5580c0",
              "#2050a0", "#607ec0", "#7090d0"],
}


def read_probe_pressure(case_dir):
    """Read pressure probe data from postProcessing/pressureProbe/*/p."""
    probe_dir = os.path.join(case_dir, "postProcessing", "pressureProbe")
    if not os.path.isdir(probe_dir):
        return None, None

    time_dirs = sorted(os.listdir(probe_dir), key=float)

    all_time = []
    all_pressure = []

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

    # Sort by time
    idx = np.argsort(time)
    return time[idx], pressure[idx]


def get_lf_key(case_name):
    """Extract LF category from case name, e.g. 'LF_30_n3_1' -> 'LF_30'."""
    parts = case_name.split("_")
    if len(parts) >= 2:
        return f"{parts[0]}_{parts[1]}"
    return None


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    # Determine which cases to plot
    if len(sys.argv) > 1:
        case_names = sys.argv[1:]
    else:
        # Auto-discover all LF_* cases with pressureProbe data
        case_names = []
        for d in sorted(os.listdir(base_dir)):
            if d.startswith("LF_") and os.path.isdir(os.path.join(base_dir, d)):
                probe_dir = os.path.join(base_dir, d, "postProcessing", "pressureProbe")
                if os.path.isdir(probe_dir):
                    case_names.append(d)

    if not case_names:
        print("No cases with pressureProbe data found. Run simulations first.")
        sys.exit(1)

    # Group cases by LF
    lf_groups = {}
    for cn in case_names:
        lf = get_lf_key(cn)
        if lf not in lf_groups:
            lf_groups[lf] = []
        lf_groups[lf].append(cn)

    fig, ax = plt.subplots(figsize=(8, 6))

    # Plot experimental data
    for lf_key, exp in EXP_DATA.items():
        if lf_key in lf_groups:
            ax.scatter(
                exp["time_s"], exp["pressure_kPa"],
                color=exp["color"], marker=exp["marker"], s=80,
                edgecolors="k", linewidths=0.5, zorder=5,
                label=exp["label"],
            )

    # Plot CFD data
    for lf_key, cases in sorted(lf_groups.items()):
        colors = CFD_COLORS.get(lf_key, ["#333333"] * 8)
        for i, cn in enumerate(cases):
            case_path = os.path.join(base_dir, cn)
            time, pressure = read_probe_pressure(case_path)
            if time is None:
                print(f"  Warning: no pressure data in {cn}")
                continue

            pressure_kPa = pressure / 1000.0  # Pa -> kPa

            color = colors[i % len(colors)]
            label = f"{cn} CFD" if len(cases) > 1 else f"{lf_key.replace('_', ' = 0.')} CFD"
            ax.plot(time, pressure_kPa, color=color, linewidth=1.5,
                    label=label, alpha=0.85)

    ax.set_xlabel("Time / s", fontsize=13)
    ax.set_ylabel("Pressure / kPa", fontsize=13)
    ax.set_title("Pressure evolution — Kang et al. validation", fontsize=14)
    ax.legend(fontsize=9, loc="upper left")
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    out = os.path.join(base_dir, "pressure_comparison.png")
    fig.savefig(out, dpi=200)
    print(f"Saved: {out}")
    plt.show()


if __name__ == "__main__":
    main()
