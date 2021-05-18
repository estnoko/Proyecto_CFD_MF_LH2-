""" pressure_Kang
Compare pressure build-up between Kang et al. (2018) experimental results
and Huerta and Vesovic (2021) non-isobaric evaporation models.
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

# Seo et al. experimental data is part of cryo-foam
# and can be loaded from the repository

fname_out = "P_LF30_Kang"


def source_p_exp(
    filename,
    exp_path=os.environ["CRYODIR"] + "/validation/non_isobaric/Kang_2018_LN2/exp_data/",
):
    df_exp = pd.read_csv(exp_path + filename)
    t_exp = df_exp["t"].values
    p_exp = df_exp["P"].values
    return t_exp, p_exp


# Get experimental data path
exp_path = os.environ["CRYODIR"] + "/validation/non_isobaric/Kang_2018_LN2/exp_data/"

# Source experimental data

# Define function object to be sourced
fobj_name = "p_average/"
# Define empty arrays
t_exp = []
p_exp = []
t_sp = []
p_sp = []

# Define filenames for experimental and modelling results
fnames_exp = ["LF_30_P.csv"]

# Source experimental data
for name in fnames_exp:
    t, p = source_p_exp(name, exp_path)
    t_exp.append(t)
    p_exp.append(p)

# Choose a colour paleter from ColorBrewer
# https://colorbrewer2.org/#type=diverging&scheme=RdBu&n=4
colors = ["#525252", "#ca0020", "#f4a582", "#92c5de", "#0571b0"]

# plt.show()
# Load modelling data

results_path = "/home/felipe/Dropbox/weathering/results/non_isobaric/"

if not os.path.exists(results_path):
    results_path = "/mnt/d/Dropbox/weathering/results/non_isobaric/"


# Source MATLAB 1D/1D and equilibrium model results
p_1d_fit = pd.read_csv(
    results_path + "non_equilibrium_1D/Kang/LF_30/results_eta_065.csv"
)
p_1d_nowb = pd.read_csv(
    results_path + "non_equilibrium_1D/Kang/LF_30/results_eta_0.csv"
)
p_0d = pd.read_csv(results_path + "equilibrium_0D/Kang/LF_30/results.csv")

fig_path = results_path + "figures/Kang"
suffix = "postProcessing/p_average/0/volFieldValue_0.dat"
# Singlephase pressure profile with calculated evaporative fraction
# p_sp_eta_calc = concat_of_fobjs(
#    results_path + "singlephase/Kang/LF_30_kwSST_calc/", fobj_name="p_average"
# )
# Singlephase profile with eta best fit
p_sp_eta_fit = concat_of_fobjs(
    results_path + "singlephase/Kang/LF_30_kwSST_fit/", fobj_name="p_average"
)
# No multiphase pressure profile for Kang et al results
p_scale = 1e-3

# Create figure
plt.figure(figsize=[6, 6])
# Plot experimental results
plt.plot(t, p * p_scale, "o", label="Exp.", color=colors[0], markersize=8, zorder=10)

# Plot single phase results, calc
# plt.plot(
#    p_sp_eta_calc["Time"].values,
#    p_sp_eta_calc["p_average"].values * p_scale,
#    ls="--",
#    label=r"CFD, SP, $\eta_{e,calc} = 0.14$",
#    color=colors[1],
#    marker="x",
#    markevery=200,
# )
# Plot single phase results, fit
plt.plot(
    p_sp_eta_fit["Time"].values,
    p_sp_eta_fit["p_average"].values * p_scale,
    ls="-",
    label=r"CFD, SP, $\eta_{e,fit} = 0.65$",
    color=colors[1],
    marker="v",
    markevery=200,
)
# Plot 1D results
plt.plot(
    p_1d_fit["Time"] * 60,
    p_1d_fit["P"] * p_scale,
    color=colors[3],
    label="1D, $\eta_{e,fit} = 0.65$",
    ls="-",
    linewidth=2,
)
# Plot 1D results - no wall boiling
plt.plot(
    p_1d_nowb["Time"] * 60,
    p_1d_nowb["P"] * p_scale,
    color=colors[3],
    label="1D, $\eta_e = 0$",
    ls="-.",
    linewidth=2,
)
# Plot equilibrium evaporation
plt.plot(p_0d["Time"] * 60, p_0d["P"] * p_scale, color=colors[4], label="Eq.", ls=":")
# Figure properties
plt.tick_params(labelsize=12)
plt.ylabel("Pressure / kPa", size=13)
plt.xlabel("Time / s", size=13)
plt.legend()
# Save figure
# plt.savefig(fname=fig_path + fname_out + ".svg", bbox_inches="tight")
# plt.savefig(fname=fig_path + fname_out + ".pdf", bbox_inches="tight")
# plt.savefig(fname=fig_path + fname_out + ".png", bbox_inches="tight", dpi=550)
plt.show()
