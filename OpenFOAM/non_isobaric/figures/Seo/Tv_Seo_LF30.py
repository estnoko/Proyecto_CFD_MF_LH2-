""" T_Seo
Compare vapour temperature profiles between 1D and CFD model
against Seo et al (2010) experimental results. 

Felipe Huerta and Velisa Vesovic - May 2021 
"""

# Import modules
import pandas as pd
import os
import sys
import matplotlib.pyplot as plt
import numpy as np

# Source CRYODIR
sys.path.append(os.environ["CRYODIR"])
# User defined functions
from postProcessing import concat_of_fobjs

# Define tank properties
# Plot and rescale z on the basis of CFD mesh
height = 0.213  # m
LF = 0.3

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
]

fnames_mod = [
    "singlephase/Seo/LF_30_neq_fit",
    "singlephase/Seo/LF_50_neq_fit",
    "singlephase/Seo/LF_70_neq_fit",
]

Tlz_arr = []
z_arr = []

# Source CFD data
for name in temp_names:
    Tlz_half = pd.read_csv(results_path + fnames_mod[0] + name, sep="\t", header=None)
    z_arr.append(Tlz_half.iloc[:, 0].values)
    Tlz_arr.append(Tlz_half.iloc[:, 1].values)


exp_path = os.environ["CRYODIR"] + "/validation/non_isobaric/Seo_2010_LN2/exp_data/"

# Source experimental data
df = pd.read_csv(exp_path + "LF30_1.0W_Tz.csv")
T_exp = []
for i in range(3, 6):
    T_exp.append(df.loc[df["phase"] == "vapour"].iloc[:, i].values)

z_exp = df.loc[df["phase"] == "vapour"].iloc[:, 1].values / 1000
# Translate the profile to the itnerface
z_exp = z_exp - height * LF


# Load MATLAB results
# Build z,T_L MATLAB arrays for plotting
temp_times = [20, 40, 60]
z_arr_1D = []
T_arr_1D = []

# Source MATLAB 1D/1D results
temp_1d = pd.read_csv(results_path + "non_equilibrium_1D/Seo/LF_30/results_eta_036.csv")

for time in temp_times:
    df = temp_1d[temp_1d["Time"] == time]
    T_names = []
    z_names = []

    for col in df.columns:
        if "Tv" in col and "Tv_avg" not in col:
            T_names.append(col)
        if "Z_grid" in col:
            z_names.append(col)

    T_V = df[T_names].values[0]
    z_V = df[z_names].values[0]
    T_arr_1D.append(T_V)
    z_arr_1D.append(z_V)

## Temperature profiles plot

# Plotting
plt.figure(figsize=[6, 6])

height_labels = ["t = 20 min", "t = 40 min", "t = 60 min"]

# Plot experimental data
for i in range(len(Tlz_arr)):
    plt.plot(
        T_exp[i],
        z_exp,
        color=colors[i],
        ls="",
        label=height_labels[i] + ", exp",
        marker="o",
    )

# Plot single phase results

from analytical_Tvz_OF import analytical_Tvz  # ,  dataprep_Tvz
from analytical_solutions import Tank, cryogens_init, Q_VL, Tv_avg, Tv_plot

Tvz_fname = results_path + fnames_mod[0] + "/postProcessing/analytical_base.csv"
# dataprep_Tvz(Tvz_fname)
df_an = pd.read_csv(results_path + fnames_mod[0] + "/postProcessing/analytical_Tvz.csv")
# Define LF = 0.30 storage tank
d_i = 0.201  # [m]
d_o = 0.203  # [m]
V_tank = 6.75e-3  # [m^3]
tank = Tank(d_i, d_o, V_tank)
# Set initial liquid filling from experimental data
tank.LF = 0.278
T_air = 298.15  # [K]
# Use heat transfer coefficients from MATLAB fitting
U_V = 0.0012
# No bottom heat ingress
U_L = 0  # 0.1165
# Initialize heat transfer properties
tank.set_HeatTransProps(U_L, U_V, T_air)
# Set Robin Boundary conditions
tank.roof_BC = "Robin"
tank.U_roof = 0.0012
# Initialize nitrogen and modify T_sat to be consistent with Antoine Eqn.
nitrogen = cryogens_init.nitrogen_init()
nitrogen.T_sat = 77.622
# Set the cryogenic liquid into the storage tank
tank.cryogen = nitrogen
tank.k_V_roof = tank.cryogen.k_V
z_an_arr, tempv_an_arr = analytical_Tvz(df_an, tank)

# Plot single phase results
# Excluding the results at t=0 at the moment
for i in range(1, len(tempv_an_arr)):
    plt.plot(
        tempv_an_arr[i],
        z_an_arr[i],
        color=colors[i - 1],
        ls="--",
        label="SP",
        marker="v",
        markevery=8,
        fillstyle="none",
    )


for i in range(len(T_arr_1D)):
    plt.plot(
        T_arr_1D[i], z_arr_1D[i] * (height * (1 - LF)), color=colors[i], label="1-D"
    )

# plt.ylim([-0.02, 0.06])
plt.ylabel("Vapour height / m", size=13)
plt.xlabel("Temperature / K", size=13)
plt.tick_params(labelsize=12)
plt.legend(ncol=3, loc="lower right", fontsize=11, bbox_to_anchor=(0.9, -0.32))

fig_path = results_path + "figures/Seo/"
plt.savefig(fname=fig_path + "Tv_LF30_1.0W_Seo.svg", bbox_inches="tight")
plt.savefig(fname=fig_path + "Tv_LF30_1.0W_Seo.pdf", bbox_inches="tight")
plt.savefig(fname=fig_path + "Tv_LF30_1.0W_Seo.png", bbox_inches="tight", dpi=550)


plt.show()
