""" Tv_mid_LF97
Compare vapour temperature between non-isobaric evaporation models.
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

# Source CRYODIR
sys.path.append(os.environ["CRYODIR"])
# User defined functions
from postProcessing import concat_of_fobjs

# Define tank properties
# Plot and rescale z on the basis of CFD mesh
height = 3.95919  # m
LF = 0.30

# Choose a colour paleter from ColorBrewer
# https://colorbrewer2.org/#type=diverging&scheme=RdBu&n=4
colors = ["#525252", "#ca0020", "#f4a582", "#92c5de", "#67a9cf", "#2166ac"]


results_path = "/home/felipe/Dropbox/weathering/results/non_isobaric/"

if not os.path.exists(results_path):
    results_path = "/mnt/d/Dropbox/weathering/results/non_isobaric/"


# Load vapour temperatures
fnames_mod = [
    "singlephase/small/LF_30",
    "singlephase/small/LF_97",
]

Tlz_arr = []
z_arr = []

# Load MATLAB results
# Build z,T_L MATLAB arrays for plotting
temp_times = [20, 40, 60, 80, 100, 120]
z_arr_1D = []
Tv_arr_1D = []

# Source MATLAB 1D/1D results
temp_1d = pd.read_csv(
    results_path + "non_equilibrium_1D/Mid/LF_30/results_eta_0.csv"
)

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
    Tv_arr_1D.append(T_V)
    z_arr_1D.append(z_V)

## Temperature profiles plot

# Plotting
plt.figure(figsize=[6, 6])

height_labels = ["t = 20 min", "t = 40 min", "t = 60 min", "t = 80 min", 
"t = 100 min", "t = 120 min"]

# Plot single phase results

from analytical_Tvz_OF import analytical_Tvz  # ,  dataprep_Tvz
from analytical_solutions import Tank, cryogens_init, Q_VL, Tv_avg, Tv_plot

Tvz_fname = results_path + fnames_mod[0] + "/postProcessing/analytical_base.csv"
# dataprep_Tvz(Tvz_fname)
df_an = pd.read_csv(results_path + fnames_mod[0] + "/postProcessing/analytical_Tvz.csv")
# Define LF = 0.30 storage tank
d_i = 0.802 * 2  # [m]
d_o = 0.815 * 2 # [m]
V_tank = 8  # [m^3]
tank = Tank(d_i, d_o, V_tank)
# Set initial liquid filling from experimental data
tank.LF = 0.30
T_air = 298.15  # [K]
# Use heat transfer coefficients from MATLAB fitting
U_V = 0.019
# No bottom heat ingress
U_L = 0.019  # 0.1165
# Initialize heat transfer properties
tank.set_HeatTransProps(U_L, U_V, T_air)
# Set Robin Boundary conditions
tank.roof_BC = "Neumann"
tank.U_roof = 0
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


for i in range(len(Tv_arr_1D)):
    plt.plot(
        Tv_arr_1D[i], z_arr_1D[i] * (height * (1 - LF)), color=colors[i], label="1-D"
    )

plt.xlim([77.62, 90])
plt.ylim([-0.001, height*(1-LF)])
plt.ylabel("Vapour height / m", size=13)
plt.xlabel("Temperature / K", size=13)
plt.tick_params(labelsize=12)
plt.legend(ncol=3, loc="lower right", fontsize=11, bbox_to_anchor=(0.9, -0.4))

plt.show()
