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
LF = 0.97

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
temp_1d = pd.read_csv(results_path + "non_equilibrium_1D/Mid/LF_97/results_eta_0.csv")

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
        zv = df_v.iloc[:, 0].values
        Tv = df_v.iloc[:, 1].values

        # Interpolate interface temperature
        T_plus = Tv[zv > z_int][0]
        T_minus = Tv[zv < z_int][-1]
        z_plus = zv[zv > z_int][0]
        z_minus = zv[zv < z_int][-1]
        T_int = T_minus + (T_plus - T_minus) / (z_plus - z_minus) * (z_int - z_minus)
        # Threshold, confirm interface location with 1-D results
        vap_idx = zv > z_int
        # Add a dummy point following zero gradient at the tank roof
        zv = zv[vap_idx]
        Tv = Tv[vap_idx]
        # Add the interface position and temperature
        zv = np.append(z_int, zv)
        Tv = np.append(T_int, Tv)

        zv_arr.append(zv)
        Tv_arr.append(Tv)
        # Liquid subsetting
        zl = df_l.iloc[:, 0]
        Tl = df_l.iloc[:, 1]
        liq_idx = zl < z_int
        zl = zl[liq_idx]
        Tl = Tl[liq_idx]
        zl_arr.append(zl)
        Tl_arr.append(Tl)
    return zv_arr, zl_arr, Tv_arr, Tl_arr


postproc_path = results_path + "multiphase/Mid/LF_97/"
# List of times where singleGraph was executed
times = ["1200", "2400", "3600", "4800", "6000", "7200"]
zv_MP, zl_MP, Tv_MP, Tl_MP = source_temp_mp(postproc_path, times, height, LF)
# Displace vapour liquid interface
## Temperature profiles plot


height_labels = [
    "t = 20 min",
    "t = 40 min",
    "t = 60 min",
    "t = 80 min",
    "t = 100 min",
    "t = 120 min",
]

# Plot single phase results

from analytical_Tvz_OF import analytical_Tvz  # ,  dataprep_Tvz
from analytical_solutions import Tank, cryogens_init, Q_VL, Tv_avg, Tv_plot

Tvz_fname = results_path + fnames_mod[1] + "/postProcessing/analytical_base.csv"
# dataprep_Tvz(Tvz_fname)
df_an = pd.read_csv(results_path + fnames_mod[1] + "/postProcessing/analytical_Tvz.csv")
# Define LF = 0.30 storage tank
d_i = 0.802 * 2  # [m]
d_o = 0.815 * 2  # [m]
V_tank = 8  # [m^3]
tank = Tank(d_i, d_o, V_tank)
# Set initial liquid filling from experimental data
tank.LF = 0.97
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

# Plotting
fig, ax = plt.subplots(2, 1, figsize=[6, 9], gridspec_kw={"height_ratios": [3, 1.5]})


# Plot multiphase results
for i in [1, 3, 5]:  # range(0, len(Tl_MP), 2):
    ax[0].plot(
        Tv_MP[i],
        zv_MP[i] - height * (LF),  # Displace vapour liquid interface
        color=colors[i],
        ls="-.",
        label=height_labels[i] + ", MP",
        marker="o",
        markevery=2,
    )
# Plot single phase results
# Excluding the results at t=0 at the moment
# for i in [1, 3, 5]:
#    ax[0].plot(
#        tempv_an_arr[i],
#        z_an_arr[i],
#        color=colors[i],
#        ls="--",
#        label="SP",
#        marker="v",
#        markevery=8,
#        fillstyle="none",
#    )


for i in [1, 3, 5]:
    ax[0].plot(
        Tv_arr_1D[i], z_arr_1D[i] * (height * (1 - LF)), color=colors[i], label="1-D"
    )


# ax[0].set_xlim([77.62, 100])
ax[0].set_ylim([-0.001, height * (1 - LF)])
ax[0].set_ylabel("Vapour height / m", size=13)
ax[0].set_xlabel("Temperature / K", size=13)
ax[0].tick_params(labelsize=12)

# Boundary layer plot
# Plot multiphase results
for i in [1, 3, 5]:  # range(0, len(Tl_MP), 2):
    ax[1].plot(
        Tv_MP[i],
        zv_MP[i] - zv_MP[i][0],  # Displace vapour liquid interface
        color=colors[i],
        ls="-.",
        label=height_labels[i] + ", MP",
        marker="o",
        markevery=2,
    )
# Plot single phase results
# Excluding the results at t=0 at the moment
# for i in [1, 3, 5]:
#    ax[1].plot(
#        tempv_an_arr[i],
#        z_an_arr[i],
#        color=colors[i],
#        ls="--",
#        label="SP",
#        marker="v",
#        markevery=2,
#        fillstyle="none",
#    )


for i in [1, 3, 5]:
    ax[1].plot(
        Tv_arr_1D[i], z_arr_1D[i] * (height * (1 - LF)), color=colors[i], label="1-D"
    )

ax[1].set_xlim([77.62, 81])
ax[1].set_ylim([-0.001, 0.025])
ax[1].set_ylabel("Vapour height / m", size=13)
ax[1].set_xlabel("Temperature / K", size=13)
ax[1].tick_params(labelsize=12)
ax[1].legend(ncol=2, loc="lower right", fontsize=11, bbox_to_anchor=(0.9, -0.7))


# Save figure
fig_path = results_path + "figures/Mid/"
fname_out = "Tv_LF97_Mid"

plt.savefig(fname=fig_path + fname_out + ".svg", bbox_inches="tight")
plt.savefig(fname=fig_path + fname_out + ".pdf", bbox_inches="tight")
plt.savefig(fname=fig_path + fname_out + ".png", bbox_inches="tight", dpi=550)
plt.show()


plt.show()

