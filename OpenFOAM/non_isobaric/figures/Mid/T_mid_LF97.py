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
plt.figure(figsize=[6, 6])

height_labels = ["t = 20 min", "t = 40 min",
 "t = 60 min", "t = 80 min", "t = 100 min", "t = 120 min"]

# Plot single phase results
for i in range(len(Tlz_arr)):
    plt.plot(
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

for i in range(len(TL_arr_1D)):
    plt.plot(TL_arr_1D[i], z_arr_1D[i] * z_arr[0][-1], color=colors[i], label="1-D")

plt.xlim([77.62,77.74])
plt.ylim([0, height*LF*1.02])
plt.ylabel("Liquid height / m", size=13)
plt.xlabel("Temperature / K", size=13)
plt.tick_params(labelsize=12)
plt.legend(ncol=3, loc="lower right", fontsize=11, bbox_to_anchor=(0.9, -0.4))

plt.show()

# Boundary layer plot
plt.figure(figsize=[6, 3])
# Plot single phase results
for i in range(len(Tlz_arr)):
    plt.plot(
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

for i in range(len(TL_arr_1D)):
    plt.plot(TL_arr_1D[i], z_arr_1D[i] * z_arr[0][-1], color=colors[i], label="1-D")

# plt.xlim([77.62,77.74])

plt.ylim([height*LF*0.95, height*LF * 1.001])
plt.ylabel("Liquid height / m", size=13)
plt.xlabel("Temperature / K", size=13)
plt.tick_params(labelsize=12)
plt.legend(ncol=3, loc="lower right", fontsize=11, bbox_to_anchor=(0.9, -0.4))

plt.show()

