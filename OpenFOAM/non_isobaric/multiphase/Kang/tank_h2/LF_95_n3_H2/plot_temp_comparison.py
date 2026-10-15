#!/usr/bin/env python3
"""
Compare T_L (liquid), T_V (vapour) and T_wall between the single-phase
(buoyantBoussinesqPvapFoam) and multiphase (chtMultiRegionTwoPhaseEulerFoam)
LF_95 H2 tank models over the simulated time.

Single-phase data : OpenFOAM function-object .dat files
Multiphase data   : multiphase_results.csv (produced by extract_multiphase.py)
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

SP = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/singlephase/Kang/neq_new_etawall/LF_95"
MP = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2"


def read_of_dat(path):
    """Read an OpenFOAM volFieldValue.dat (# comments, 'time<ws>value')."""
    t, v = [], []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            try:
                t.append(float(parts[0]))
                v.append(float(parts[1]))
            except (ValueError, IndexError):
                continue
    return np.array(t), np.array(v)


# --- single phase ---
sp_tl_t, sp_tl = read_of_dat(f"{SP}/postProcessing/Tl_average/0/volFieldValue.dat")
sp_tv_t, sp_tv = read_of_dat(f"{SP}/postProcessing/Tv_average/0/volFieldValue.dat")
sp_tw_t, sp_tw = read_of_dat(f"{SP}/processor0/postProcessing/T_wall_average/0/volFieldValue.dat")
sp_p_t,  sp_p  = read_of_dat(f"{SP}/postProcessing/p_average/0/volFieldValue.dat")

# --- multiphase ---
mp = pd.read_csv(f"{MP}/multiphase_results.csv").sort_values("Time")

tmax = min(sp_tl_t.max(), mp["Time"].max())

C_SP, C_MP = "#1f77b4", "#d62728"  # blue = single, red = multi

fig, axes = plt.subplots(2, 2, figsize=(12, 9))
axes = axes.ravel()

# T_L
ax = axes[0]
ax.plot(sp_tl_t, sp_tl, color=C_SP, lw=1.8, label="single-phase")
ax.plot(mp["Time"], mp["Tl_average"], color=C_MP, lw=1.8, ls="--", label="multiphase")
ax.set_title(r"Liquid temperature  $T_L$")
ax.set_ylabel("T [K]")

# T_V
ax = axes[1]
ax.plot(sp_tv_t, sp_tv, color=C_SP, lw=1.8, label="single-phase")
ax.plot(mp["Time"], mp["Tv_average"], color=C_MP, lw=1.8, ls="--", label="multiphase")
ax.set_title(r"Vapour temperature  $T_V$")

# T_wall
ax = axes[2]
ax.plot(sp_tw_t, sp_tw, color=C_SP, lw=1.8, label="single-phase")
ax.plot(mp["Time"], mp["T_wall_average"], color=C_MP, lw=1.8, ls="--", label="multiphase")
ax.set_title(r"Wall temperature  $T_{wall}$")
ax.set_ylabel("T [K]")

# Pressure buildup
ax = axes[3]
ax.plot(sp_p_t, sp_p / 1e5, color=C_SP, lw=1.8, label="single-phase")
ax.plot(mp["Time"], mp["P_average"] / 1e5, color=C_MP, lw=1.8, ls="--", label="multiphase")
ax.set_title(r"Pressure  $P$")
ax.set_ylabel("P [bar]")

for ax in axes:
    ax.set_xlabel("time [s]")
    ax.set_xlim(0, tmax)
    ax.grid(alpha=0.3)
    ax.legend(frameon=False, fontsize=9)

fig.suptitle("LF_95 H2 tank — single-phase vs multiphase temperature evolution", y=1.02)
fig.tight_layout()
out = f"{MP}/temp_comparison_LF95.png"
fig.savefig(out, dpi=140, bbox_inches="tight")
print("saved", out)

# --- numeric summary at final common time ---
def at(t_arr, v_arr, tt):
    i = np.argmin(np.abs(t_arr - tt))
    return v_arr[i]

mp_last = mp[mp["Time"] <= tmax].iloc[-1]
print(f"\n@ t={tmax:.1f}s        single-phase     multiphase      diff(mp-sp)")
for name, spt, spv, mpv in [
    ("T_L  ", sp_tl_t, sp_tl, mp_last["Tl_average"]),
    ("T_V  ", sp_tv_t, sp_tv, mp_last["Tv_average"]),
    ("T_wall", sp_tw_t, sp_tw, mp_last["T_wall_average"]),
    ("P [Pa]", sp_p_t, sp_p, mp_last["P_average"]),
]:
    s = at(spt, spv, tmax)
    print(f"{name}   {s:12.5f}   {mpv:12.5f}   {mpv - s:+.5f}")

# rate of wall warming (proxy for how fast the BL is driven)
def slope(t, v, t0, t1):
    m = (t >= t0) & (t <= t1)
    if m.sum() < 2:
        return float("nan")
    return np.polyfit(t[m], v[m], 1)[0]

print(f"\nWall warming rate dT_wall/dt over [0,{tmax:.0f}]s:")
print(f"  single-phase : {slope(sp_tw_t, sp_tw, 0, tmax)*1e3:.4f} mK/s")
print(f"  multiphase   : {slope(mp['Time'].values, mp['T_wall_average'].values, 0, tmax)*1e3:.4f} mK/s")
