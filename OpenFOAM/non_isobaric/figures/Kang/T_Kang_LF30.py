""" T_Seo
Compare temperature profiles between 1D and CFD model
against Kang et al (2018) experimental results. 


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

# Choose a colour paleter from ColorBrewer
# https://colorbrewer2.org/#type=diverging&scheme=RdBu&n=4
colors = ["#525252", "#ca0020", "#f4a582", "#92c5de", "#0571b0"]


results_path = "/home/felipe/Dropbox/weathering/results/non_isobaric/"

if not os.path.exists(results_path):
    results_path = "/mnt/d/Dropbox/weathering/results/non_isobaric/"


# Load vapour temperatures
temp_names = [
    "/postProcessing/singleGraph/1200/line_T.xy",
    "/postProcessing/singleGraph/2400/line_T.xy",
    "/postProcessing/singleGraph/3600/line_T.xy",
    "/postProcessing/singleGraph/4800/line_T.xy",
    "/postProcessing/singleGraph/5220/line_T.xy",
]

fnames_mod = [
    "singlephase/Kang/LF_30_kwSST_fit",
    "singlephase/Kang/LF_50_kwSST_fit",
    "singlephase/Kang/LF_80_kwSST_fit",
]

Tlz_arr = []
z_arr = []

# Source CFD data
for name in temp_names:
    Tlz_half = pd.read_csv(results_path + fnames_mod[0] + name, sep="\t", header=None)
    z_arr.append(Tlz_half.iloc[:, 0].values)
    Tlz_arr.append(Tlz_half.iloc[:, 1].values)


exp_path = os.environ["CRYODIR"] + "/validation/non_isobaric/Kang_2018_LN2/exp_data/"

# Source experimental data
df = pd.read_csv(exp_path + "LF_30_Tvz.csv")

# Include phase column to facilitate plotting
height = 0.758054
LF = 0.3
df["phase"] = "liquid"
df["phase"][df.loc[:, "z"] / height > LF] = "vapour"


z_exp = df.loc[df["phase"] == "liquid"].iloc[:, 1].values
# Initialize array with experimental vertical temperature profile

Tl_exp = []
# Extract only the columns with temperature
for col_name in df.columns:
    if "T" in col_name:
        Tl_exp.append(df.loc[df["phase"] == "liquid"].loc[:, col_name].values)

# Drop first column
Tl_exp = Tl_exp[1:]
# Load MATLAB results
# Build z,T_L MATLAB arrays for plotting
temp_times = [20, 40, 60, 80, 87]
z_arr_1D = []
TL_arr_1D = []

# Source MATLAB 1D/1D results
# Correct with eta = 0.55
temp_1d = pd.read_csv(
    results_path + "non_equilibrium_1D/Kang/LF_30/results_eta_065.csv"
)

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

height_labels = ["t = 20 min", "t = 40 min", "t = 60 min", "t = 80 min", "t = 87 min"]

# Plot experimental data
for i in range(len(Tlz_arr)):
    plt.plot(
        Tl_exp[i],
        z_exp,
        color=colors[i],
        ls="",
        label=height_labels[i] + ", exp",
        marker="o",
    )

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
# Plot and rescale z on the basis of CFD mesh

for i in range(len(TL_arr_1D)):
    plt.plot(TL_arr_1D[i], z_arr_1D[i] * z_arr[0][-1], color=colors[i], label="1-D")

# plt.xlim([78, 95])
# plt.ylim([0, height*LF*1.02])
plt.ylabel("Liquid height / m", size=13)
plt.xlabel("Temperature / K", size=13)
plt.tick_params(labelsize=12)
plt.legend(ncol=3, loc="lower right", fontsize=11, bbox_to_anchor=(0.9, -0.4))

# Save figure
fig_path = results_path + "figures/Kang/"
fname_out = "TL_LF30_Kang"

plt.savefig(fname=fig_path + fname_out + ".svg", bbox_inches="tight")
plt.savefig(fname=fig_path + fname_out + ".pdf", bbox_inches="tight")
plt.savefig(fname=fig_path + fname_out + ".png", bbox_inches="tight", dpi=550)
plt.show()


plt.show()
