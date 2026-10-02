#!/usr/bin/env python3
"""
Reads OpenFOAM tempProfileCL singleGraph output (T.gas, T.liquid, alpha.liquid)
and plots T_V(z) and T_L(z) profiles against Kang et al. (2018) experimental data.

Usage:
    python3 plot_T_profiles.py              # uses current working directory
    python3 plot_T_profiles.py LF_80_n3_9  # relative or absolute path to case

Output:
    <case_dir>/T_profiles_TL.png   — liquid temperature profiles
    <case_dir>/T_profiles_TV.png   — vapour temperature profiles
"""

import os
import sys
import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ── Configuration ────────────────────────────────────────────────────────────
# Kang 2018 LF=0.80 geometry (experimental scale)
HEIGHT_EXP  = 0.7580839   # m  — experimental tank height
LF          = 0.8
Z_INT_EXP   = HEIGHT_EXP * LF        # 0.6065 m — liquid-vapour interface (exp)

# Mesh / simulation scale
HEIGHT_MESH = 0.8         # m  — mesh tank height (blockMeshDict)
Z_INT_MESH  = HEIGHT_MESH * LF       # 0.64 m

SCALE_EXP_TO_MESH = HEIGHT_MESH / HEIGHT_EXP  # ≈ 1.0553

# Experimental time labels and columns in Tvz CSV
EXP_TIMES_MIN = [20, 40, 60, 80, 87]
EXP_T_COLS    = ["T_20", "T_40", "T_60", "T_80", "T_87"]

# Colors matching those in the Kang figures scripts
COLORS = ["#525252", "#ca0020", "#f4a582", "#92c5de", "#0571b0"]

# Experimental data directory
EXP_DIR = os.path.join(
    os.environ.get("CRYODIR", ""),
    "validation", "non_isobaric", "Kang_2018_LN2", "exp_data",
)

# ── Case directory ───────────────────────────────────────────────────────────
case_dir  = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd())
case_name = os.path.basename(case_dir)
print(f"Case : {case_name}")

# Detect fill level from case name
lf_key = None
for k in ("LF_80", "LF_50", "LF_30"):
    if k in case_name:
        lf_key = k
        break

# ── Load experimental data ───────────────────────────────────────────────────
exp_tvz = None
if lf_key is not None:
    exp_file = os.path.join(EXP_DIR, f"{lf_key}_Tvz.csv")
    if os.path.isfile(exp_file):
        exp_tvz = pd.read_csv(exp_file)
        exp_tvz["phase"] = "liquid"
        exp_tvz.loc[exp_tvz["z"] / HEIGHT_EXP > LF, "phase"] = "vapour"
        # Scale z to mesh coordinates
        exp_tvz["z_mesh"] = exp_tvz["z"] * SCALE_EXP_TO_MESH
        print(f"Exp. data loaded: {exp_file}")
    else:
        print(f"Warning: exp data not found: {exp_file}")

# ── Locate tempProfileCL postProcessing directory ───────────────────────────
prof_dir = os.path.join(case_dir, "postProcessing", "tempProfileCL")
if not os.path.isdir(prof_dir):
    raise FileNotFoundError(f"tempProfileCL not found:\n  {prof_dir}\n"
                            "Has the simulation produced any output yet?")

time_dirs = sorted(
    [d for d in glob.glob(os.path.join(prof_dir, "*")) if os.path.isdir(d)],
    key=lambda d: float(os.path.basename(d))
)
if not time_dirs:
    raise FileNotFoundError(f"No time directories in {prof_dir}")

print(f"Profile time steps found: {[os.path.basename(d) for d in time_dirs]}")

# ── Read all profile CSV files ───────────────────────────────────────────────
# Expected columns: z, T.gas, T.liquid, alpha.liquid
profile_times = []
profiles = []

for td in time_dirs:
    csv_files = glob.glob(os.path.join(td, "centreline*.csv"))
    if not csv_files:
        continue
    t_sim = float(os.path.basename(td))
    df = pd.read_csv(csv_files[0], header=0)
    # Normalise column names (OpenFOAM may use 'T_gas' or 'T.gas' etc.)
    df.columns = [c.strip().replace(" ", "") for c in df.columns]
    profile_times.append(t_sim)
    profiles.append(df)

if not profiles:
    raise ValueError("No profile CSV files found in tempProfileCL time directories.")

print(f"Profiles loaded: {len(profiles)} time steps  "
      f"({profile_times[0]:.0f} – {profile_times[-1]:.0f} s)")

# Identify column names (tolerant to dots vs underscores)
col_z   = [c for c in profiles[0].columns if c.lower() in ("z", "x", "y")][0]

def find_col(df, keywords):
    for c in df.columns:
        if all(k in c.lower() for k in keywords):
            return c
    raise KeyError(f"Column matching {keywords} not found in {list(df.columns)}")

col_Tg    = find_col(profiles[0], ["t", "gas"])
col_Tl    = find_col(profiles[0], ["t", "liquid"])
col_alpha = find_col(profiles[0], ["alpha", "liquid"])

# ── Select CFD time steps closest to experimental times (every 20 min) ──────
sim_times_s  = [t * 60 for t in EXP_TIMES_MIN]   # 1200, 2400, 3600, 4800, 5220 s
plot_indices = []
for ts in sim_times_s:
    if not profile_times:
        break
    idx = np.argmin(np.abs(np.array(profile_times) - ts))
    plot_indices.append(idx)

# Remove duplicates (if simulation hasn't reached later times yet)
seen = set()
unique_indices = []
for i in plot_indices:
    if i not in seen:
        seen.add(i)
        unique_indices.append(i)
plot_indices = unique_indices

# ── Figure 1: Liquid temperature T_L(z) ─────────────────────────────────────
fig_L, ax_L = plt.subplots(figsize=(6, 6))

for idx, color in zip(plot_indices, COLORS):
    df   = profiles[idx]
    t_s  = profile_times[idx]
    t_min = t_s / 60

    # Liquid zone: alpha.liquid > 0.5
    mask = df[col_alpha] > 0.5
    z_cfd  = df.loc[mask, col_z].values
    Tl_cfd = df.loc[mask, col_Tl].values
    sort_idx = np.argsort(z_cfd)
    ax_L.plot(Tl_cfd[sort_idx], z_cfd[sort_idx],
              color=color, lw=1.5, label=f"CFD t = {t_min:.0f} min")

# Experimental liquid data
if exp_tvz is not None:
    liq = exp_tvz[exp_tvz["phase"] == "liquid"]
    for col_T, color, t_min in zip(EXP_T_COLS, COLORS, EXP_TIMES_MIN):
        if col_T in liq.columns:
            ax_L.scatter(liq[col_T], liq["z_mesh"],
                         color=color, s=40, zorder=5,
                         edgecolors="k", linewidths=0.5,
                         label=f"Exp t = {t_min} min")

ax_L.axhline(Z_INT_MESH, color="gray", lw=0.8, ls="--", label="Interface")
ax_L.set_xlabel("Temperature  [K]", fontsize=12)
ax_L.set_ylabel("Height  [m]", fontsize=12)
ax_L.set_ylim([0, Z_INT_MESH * 1.02])
ax_L.set_title(f"Liquid temperature — {case_name}\n(Kang et al. 2018, LF=0.80)",
               fontsize=11)
ax_L.legend(ncol=2, fontsize=8, loc="lower right")
ax_L.grid(True, linestyle="--", alpha=0.4)
fig_L.tight_layout()

png_L = os.path.join(case_dir, "T_profiles_TL.png")
fig_L.savefig(png_L, dpi=150)
plt.close(fig_L)
print(f"Saved : {png_L}")

# ── Figure 2: Vapour temperature T_V(z) ─────────────────────────────────────
fig_V, ax_V = plt.subplots(figsize=(6, 6))

for idx, color in zip(plot_indices, COLORS):
    df   = profiles[idx]
    t_s  = profile_times[idx]
    t_min = t_s / 60

    # Vapour zone: alpha.liquid < 0.5
    mask = df[col_alpha] < 0.5
    z_cfd  = df.loc[mask, col_z].values
    Tv_cfd = df.loc[mask, col_Tg].values
    sort_idx = np.argsort(z_cfd)
    # Plot height above the interface
    ax_V.plot(Tv_cfd[sort_idx], z_cfd[sort_idx] - Z_INT_MESH,
              color=color, lw=1.5, label=f"CFD t = {t_min:.0f} min")

# Experimental vapour data
if exp_tvz is not None:
    vap = exp_tvz[exp_tvz["phase"] == "vapour"]
    for col_T, color, t_min in zip(EXP_T_COLS, COLORS, EXP_TIMES_MIN):
        if col_T in vap.columns:
            ax_V.scatter(vap[col_T], vap["z_mesh"] - Z_INT_MESH,
                         color=color, s=40, zorder=5,
                         edgecolors="k", linewidths=0.5,
                         label=f"Exp t = {t_min} min")

ax_V.set_xlabel("Temperature  [K]", fontsize=12)
ax_V.set_ylabel("Height above interface  [m]", fontsize=12)
ax_V.set_ylim([-0.001, HEIGHT_MESH - Z_INT_MESH])
ax_V.set_title(f"Vapour temperature — {case_name}\n(Kang et al. 2018, LF=0.80)",
               fontsize=11)
ax_V.legend(ncol=2, fontsize=8, loc="lower right")
ax_V.grid(True, linestyle="--", alpha=0.4)
fig_V.tight_layout()

png_V = os.path.join(case_dir, "T_profiles_TV.png")
fig_V.savefig(png_V, dpi=150)
plt.close(fig_V)
print(f"Saved : {png_V}")
