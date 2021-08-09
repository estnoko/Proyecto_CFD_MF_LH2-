""" T_mid_LF97
Compare liquid temperature between non-isobaric evaporation models.
Four models will be compared:

* Equilibrium model
* 1-D / 1-D model
* Single phase model: eta calculated and eta fitted 
* Multiphase model: pressure at the interface

Felipe Huerta and Velisa Vesovic - May 2021 
"""

# Import modules
import pandas as pd
import os
import sys
import matplotlib.pyplot as plt
import numpy as np

# Source CRYODIR`
sys.path.append(os.environ["CRYODIR"])
# User defined functions
from postProcessing import concat_of_fobjs

# Tank specifications
height = 3.95919
LF = 0.97

# Choose a colour paleter from ColorBrewer
# https://colorbrewer2.org/#type=diverging&scheme=RdBu&n=4
colors = ["#525252", "#ca0020", "#f4a582", "#92c5de", "#67a9cf", "#2166ac"]


results_path = "/home/felipe/Dropbox/weathering/results/non_isobaric/"

if not os.path.exists(results_path):
    results_path = "/mnt/d/Dropbox/weathering/results/non_isobaric/"


# Load vertical liquid temperature profile at
# r = R_T / 2


temp_names = [
    "/postProcessing/singleGraph/1200/line_T.xy",
    "/postProcessing/singleGraph/2400/line_T.xy",
    "/postProcessing/singleGraph/3600/line_T.xy",
    "/postProcessing/singleGraph/4800/line_T.xy",
    "/postProcessing/singleGraph/6000/line_T.xy",
    "/postProcessing/singleGraph/7200/line_T.xy",
]

fnames_mod = [
    "singlephase/small/LF_30",
    "singlephase/small/LF_97",
]

Tlz_arr = []
z_arr = []

# Source CFD data
for name in temp_names:
    Tlz_half = pd.read_csv(results_path + fnames_mod[1] + name, sep="\t", header=None)
    z_arr.append(Tlz_half.iloc[:, 0].values)
    Tlz_arr.append(Tlz_half.iloc[:, 1].values)

# Source multiphase data
# Define sourcing function
def source_temp_mp(postproc_path, times, height=3.95919, LF=0.97):
    z_int = height * LF

    # Initialize vapour and liquid location arrays
    zv_arr = []
    zl_arr = []
    # Initialize vapour and liquid temperature arrays
    Tv_arr = []
    Tl_arr = []
    # Source vapour and liquid temperature profiles
    for time in times:
        df_v = pd.read_csv(
            postproc_path + "postProcessing/singleGraph/" + time + "/line_T.gas.xy",
            sep="\t",
            header=None,
        )
        df_l = pd.read_csv(
            postproc_path + "postProcessing/singleGraph/" + time + "/line_T.liquid.xy",
            sep="\t",
            header=None,
        )
        # Vapour subsetting
        zv = df_v.iloc[:, 0]
        Tv = df_v.iloc[:, 1]
        # Threshold, confirm interface location with 1-D results
        vap_idx = zv > z_int
        zv = zv[vap_idx]
        Tv = Tv[vap_idx]
        zv_arr.append(zv)
        Tv_arr.append(Tv)
        # Liquid subsetting
        zl = df_l.iloc[:, 0]
        Tl = df_l.iloc[:, 1]
        liq_idx = zl < 1.1 * z_int
        zl = zl[liq_idx]
        Tl = Tl[liq_idx]
        zl_arr.append(zl)
        Tl_arr.append(Tl)
    return zv_arr, zl_arr, Tv_arr, Tl_arr


postproc_path = results_path + "multiphase/Mid/LF_97/"
# List of times where singleGraph was executed
times = ["1200", "2400", "3600", "4800", "6000", "7200"]
zv_MP, zl_MP, Tv_MP, Tl_MP = source_temp_mp(postproc_path, times, height, LF)

# Load MATLAB results
# Build z,T_L MATLAB arrays for plotting
temp_times = [20, 40, 60, 80, 100, 120]
z_arr_1D = []
TL_arr_1D = []

# Source MATLAB 1D/1D results
temp_1d = pd.read_csv(results_path + "non_equilibrium_1D/Mid/LF_97/results_eta_0.csv")

for time in temp_times:
    df = temp_1d[temp_1d["Time"] == time]
    T_L_names = []
    z_names = []

    for col in df.columns:
        if "T_L" in col:
            T_L_names.append(col)
        if "Z_grid" in col:
            z_names.append(col)

    T_L = df[T_L_names].values[0]
    z_L = df[z_names].values[0]
    TL_arr_1D.append(T_L)
    z_arr_1D.append(z_L)

## Temperature profiles plot

# Plotting
fig, ax = plt.subplots(2, 1, figsize=[6, 9], gridspec_kw={"height_ratios": [3, 1.5]})

# plt.figure(figsize=[6, 6])

height_labels = [
    "t = 20 min",
    "t = 40 min",
    "t = 60 min",
    "t = 80 min",
    "t = 100 min",
    "t = 120 min",
]

# Plot multiphase results
for i in [1, 3, 5]:  # range(0, len(Tl_MP), 2):
    ax[0].plot(
        Tl_MP[i],
        zl_MP[i],
        color=colors[i],
        ls="-.",
        label=height_labels[i] + ", MP",
        marker="o",
        markevery=80,
    )

# Plot single phase results
for i in [1, 3, 5]:
    ax[0].plot(
        Tlz_arr[i],
        z_arr[i],
        color=colors[i],
        ls="--",
        label="SP",
        marker="v",
        markevery=8,
        fillstyle="none",
    )

# Plot 1-D results

for i in [1, 3, 5]:
    ax[0].plot(TL_arr_1D[i], z_arr_1D[i] * z_arr[0][-1], color=colors[i], label="1-D")

ax[0].set_xlim([77.62, 77.76])
ax[0].set_ylim([0, height * LF * 0.99])
ax[0].set_ylabel("Liquid height / m", size=13)
ax[0].set_xlabel("Temperature / K", size=13)
ax[0].tick_params(labelsize=12)
ax[0].legend(ncol=3, loc="lower right", fontsize=11, bbox_to_anchor=(0.9, -0.4))

# Thermaly stratified layer plot
# Multiphase
for i in [1, 3, 5]:  # range(0, len(Tl_MP), 2):
    ax[1].plot(
        Tl_MP[i],
        zl_MP[i],
        color=colors[i],
        ls="-.",
        label=height_labels[i] + ", MP",
        marker="o",
        markevery=80,
    )

# Plot single phase results
for i in [1, 3, 5]:
    ax[1].plot(
        Tlz_arr[i],
        z_arr[i],
        color=colors[i],
        ls="--",
        label="SP",
        marker="v",
        markevery=8,
        fillstyle="none",
    )
# Plot 1-D results

for i in [1, 3, 5]:
    ax[1].plot(TL_arr_1D[i], z_arr_1D[i] * z_arr[0][-1], color=colors[i], label="1-D")

ax[1].set_xlim([77.62, max(TL_arr_1D[-1])])
ax[1].set_ylim([3, 1.001 * max(z_arr[-1])])
ax[1].set_ylabel("Liquid height / m", size=13)
ax[1].set_xlabel("Temperature / K", size=13)
ax[1].tick_params(labelsize=12)
ax[1].legend(ncol=3, loc="lower right", fontsize=11, bbox_to_anchor=(0.9, -0.7))


# Save figure
fig_path = results_path + "figures/Mid/"
fname_out = "Tl_LF97_Mid"

plt.savefig(fname=fig_path + fname_out + ".svg", bbox_inches="tight")
plt.savefig(fname=fig_path + fname_out + ".pdf", bbox_inches="tight")
plt.savefig(fname=fig_path + fname_out + ".png", bbox_inches="tight", dpi=550)
plt.show()

