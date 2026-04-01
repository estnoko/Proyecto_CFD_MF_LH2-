#!/usr/bin/env python3
"""
Plot vapour temperature profiles from OpenFOAM centreline sampling
for Kang et al. validation.

Reads temperatureProfiles postProcessing data (sets/centreline) and plots
T.gas vs vapour height at selected time snapshots.

Usage:
    python plot_temperature_profiles.py LF_30_n3_1
    python plot_temperature_profiles.py LF_80_n3_1
    python plot_temperature_profiles.py  # plots all available cases (one figure per case)
"""

import os
import sys
import glob
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

# ---------------------------------------------------------------------------
# Case configuration
# ---------------------------------------------------------------------------
CASE_CONFIG = {
    "LF_30": {
        "liquid_level_m": 0.24,        # z-coordinate of initial interface
        "tank_height_m": 0.8,
        "exp_times_s": [0, 1800, 3600, 5400, 7200, 8400],
        "title": "LF = 0.3",
        "ylabel_max_cm": 45,          # max vapour height on y-axis (cm)
    },
    "LF_80": {
        "liquid_level_m": 0.64,
        "tank_height_m": 0.8,
        "exp_times_s": [0, 1200, 2400, 3600, 4800, 5220],
        "title": "LF = 0.8",
        "ylabel_max_cm": 12,
    },
}

# Color gradient: dark blue (early) -> yellow (late), matching Kang et al.
CMAP_COLORS = ["#1a2a6b", "#2c4e8b", "#5570a0", "#8090a8",
               "#b0a868", "#d4a843", "#e8c020"]


def get_lf_key(case_name):
    """Extract LF category, e.g. 'LF_30_n3_1' -> 'LF_30'."""
    parts = case_name.split("_")
    if len(parts) >= 2:
        return f"{parts[0]}_{parts[1]}"
    return None


def read_profile(case_dir, time_str):
    """
    Read centreline profile for a given time directory.
    Returns (z, T_gas, T_liquid, alpha_liquid) arrays or None.
    """
    profiles_dir = os.path.join(
        case_dir, "postProcessing", "temperatureProfiles"
    )
    if not os.path.isdir(profiles_dir):
        return None

    td = os.path.join(profiles_dir, time_str)
    if not os.path.isdir(td):
        return None

    # Find the centreline file (raw format)
    pattern = os.path.join(td, "centreline_*")
    files = glob.glob(pattern)
    if not files:
        return None

    # Read raw format: z  T.gas  T.liquid  alpha.liquid
    data = np.loadtxt(files[0])
    if data.ndim == 1:
        data = data.reshape(1, -1)
    if data.shape[1] < 4:
        return None

    return data[:, 0], data[:, 1], data[:, 2], data[:, 3]


def get_available_times(case_dir):
    """Return sorted list of available time directories (as floats)."""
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


def find_closest_time(available_times, target):
    """Find closest available time to the target."""
    if not available_times:
        return None
    idx = np.argmin(np.abs(np.array(available_times) - target))
    return available_times[idx]


def format_time_dir(t):
    """Format time as directory name (integer if whole, else float)."""
    if t == int(t):
        return str(int(t))
    return f"{t:g}"


def plot_case(case_dir, case_name, ax=None, save=True):
    """Plot temperature profiles for a single case."""
    lf_key = get_lf_key(case_name)
    config = CASE_CONFIG.get(lf_key)
    if config is None:
        print(f"  No config for {lf_key}, skipping {case_name}")
        return

    available = get_available_times(case_dir)
    if not available:
        print(f"  No temperatureProfiles data in {case_name}")
        return

    target_times = config["exp_times_s"]
    liquid_level = config["liquid_level_m"]

    # Build color map
    cmap = LinearSegmentedColormap.from_list("kang", CMAP_COLORS, N=256)
    n_profiles = len(target_times)

    own_fig = ax is None
    if own_fig:
        fig, ax = plt.subplots(figsize=(6, 8))

    for i, t_target in enumerate(target_times):
        t_actual = find_closest_time(available, t_target)
        if t_actual is None:
            continue

        time_dir = format_time_dir(t_actual)
        result = read_profile(case_dir, time_dir)
        if result is None:
            # Try looking for alternative representations
            for td in os.listdir(
                os.path.join(case_dir, "postProcessing", "temperatureProfiles")
            ):
                try:
                    if abs(float(td) - t_actual) < 0.5:
                        result = read_profile(case_dir, td)
                        if result is not None:
                            break
                except ValueError:
                    continue
        if result is None:
            continue

        z, T_gas, T_liquid, alpha_liq = result

        # Filter to vapour region: alpha_liquid < 0.5 and z > liquid_level
        vapour_mask = (alpha_liq < 0.5) & (z > liquid_level * 0.9)
        if np.sum(vapour_mask) < 2:
            # Fallback: just use z > liquid_level
            vapour_mask = z > liquid_level * 0.9

        z_vap = z[vapour_mask]
        T_vap = T_gas[vapour_mask]

        # Convert to height above interface (cm)
        height_cm = (z_vap - liquid_level) * 100.0

        # Color from dark blue (early) to yellow (late)
        frac = i / max(n_profiles - 1, 1)
        color = cmap(frac)

        linestyle = "--" if t_target == 0 else "-"
        label = f"{int(t_actual)} s"

        ax.plot(T_vap, height_cm, color=color, linewidth=1.8,
                linestyle=linestyle, label=label)

    ax.set_xlabel("Temperature / K", fontsize=13)
    ax.set_ylabel("Vapour height / cm", fontsize=13)
    ax.set_title(f"{config['title']} — {case_name}", fontsize=13)
    ax.set_ylim(bottom=0, top=config["ylabel_max_cm"])
    ax.set_xlim(left=75, right=170)
    ax.legend(fontsize=9, title="M (CFD)", title_fontsize=9)
    ax.grid(True, alpha=0.3)

    if own_fig:
        fig.tight_layout()
        if save:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            out = os.path.join(base_dir, f"temperature_profiles_{case_name}.png")
            fig.savefig(out, dpi=200)
            print(f"Saved: {out}")


def plot_liquid_temperature(case_dir, case_name, ax=None, save=True):
    """Plot liquid temperature profiles for a single case."""
    lf_key = get_lf_key(case_name)
    config = CASE_CONFIG.get(lf_key)
    if config is None:
        return

    available = get_available_times(case_dir)
    if not available:
        return

    target_times = config["exp_times_s"]
    liquid_level = config["liquid_level_m"]

    cmap = LinearSegmentedColormap.from_list("kang", CMAP_COLORS, N=256)
    n_profiles = len(target_times)

    own_fig = ax is None
    if own_fig:
        fig, ax = plt.subplots(figsize=(6, 8))

    for i, t_target in enumerate(target_times):
        t_actual = find_closest_time(available, t_target)
        if t_actual is None:
            continue

        time_dir = format_time_dir(t_actual)
        result = read_profile(case_dir, time_dir)
        if result is None:
            continue

        z, T_gas, T_liquid, alpha_liq = result

        # Filter to liquid region: alpha_liquid > 0.5 and z < liquid_level
        liquid_mask = (alpha_liq > 0.5) & (z < liquid_level * 1.1)
        if np.sum(liquid_mask) < 2:
            liquid_mask = z < liquid_level * 1.1

        z_liq = z[liquid_mask]
        T_liq = T_liquid[liquid_mask]

        # Height from bottom in cm
        height_cm = z_liq * 100.0

        frac = i / max(n_profiles - 1, 1)
        color = cmap(frac)
        linestyle = "--" if t_target == 0 else "-"
        label = f"{int(t_actual)} s"

        ax.plot(T_liq, height_cm, color=color, linewidth=1.8,
                linestyle=linestyle, label=label)

    ax.set_xlabel("Temperature / K", fontsize=13)
    ax.set_ylabel("Liquid height / cm", fontsize=13)
    ax.set_title(f"{config['title']} liquid — {case_name}", fontsize=13)
    ax.set_ylim(bottom=0, top=liquid_level * 100 + 2)
    ax.legend(fontsize=9, title="M (CFD)", title_fontsize=9)
    ax.grid(True, alpha=0.3)

    if own_fig:
        fig.tight_layout()
        if save:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            out = os.path.join(
                base_dir, f"liquid_temperature_{case_name}.png"
            )
            fig.savefig(out, dpi=200)
            print(f"Saved: {out}")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    if len(sys.argv) > 1:
        case_names = sys.argv[1:]
    else:
        case_names = []
        for d in sorted(os.listdir(base_dir)):
            if d.startswith("LF_") and os.path.isdir(os.path.join(base_dir, d)):
                tp_dir = os.path.join(
                    base_dir, d, "postProcessing", "temperatureProfiles"
                )
                if os.path.isdir(tp_dir):
                    case_names.append(d)

    if not case_names:
        print("No cases with temperatureProfiles data found.")
        sys.exit(1)

    for cn in case_names:
        case_path = os.path.join(base_dir, cn)
        if not os.path.isdir(case_path):
            print(f"  Case directory not found: {cn}")
            continue

        print(f"Plotting {cn} ...")
        plot_case(case_path, cn)
        plot_liquid_temperature(case_path, cn)

    plt.show()


if __name__ == "__main__":
    main()
