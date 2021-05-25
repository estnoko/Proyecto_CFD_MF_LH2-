""" P_mid_LF97

Compare pressure build-up between non-isobaric evaporation models.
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

fname_out = "P_LF30_mid"

# Choose a colour pallete from ColorBrewer
# https://colorbrewer2.org/#type=diverging&scheme=RdBu&n=4
colors = ["#525252", "#ca0020", "#f4a582", "#92c5de", "#0571b0"]

# plt.show()
# Load modelling data

results_path = "/home/felipe/Dropbox/weathering/results/non_isobaric/"

if not os.path.exists(results_path):
    results_path = "/mnt/d/Dropbox/weathering/results/non_isobaric/"


# Source MATLAB 1D/1D and equilibrium model results
p_1d_nowb = pd.read_csv(
    results_path + "non_equilibrium_1D/Mid/LF_30/results_eta_0.csv"
)
p_0d = pd.read_csv(results_path + "equilibrium_0D/Mid/LF_30/results.csv")
# Source single phase pressure build-up
p_sp = concat_of_fobjs(
    results_path + "/singlephase/small/LF_30", fobj_name="p_average"
)

# Correct bias
p_sp['p_average'] = p_sp['p_average'] - (p_sp['p_average'].loc[0] - p_1d_nowb['P'].loc[0])

# Source multiphase pressure build-up

def source_probes(df):
    """
    
    Input: probes dataframe, use skiprows = 3 when
    using pd.read_csv on postProcessing/probes/0/p
    
    Returns:
        time(np.array): Simulation time / s
        
        p(np.array): Pressure / Pa
    
    """
    time = []
    p = []
    for idx, row in df.iterrows():
        row_str = str(row)
        row_arr = row_str.split()
        time.append(float(row_arr[2]))
        p.append(float(row_arr[3]))
    
    return np.array(time), np.array(p)


# MP_path = results_path + 'multiphase/Mid/LF_30'
# df_MP = pd.read_csv(MP_path+'/postProcessing/probes/0/p', sep='\n', skiprows = 3)
# t_MP, p_MP = source_probes(df_MP)

fig_path = results_path + "figures/Mid/"
suffix = "postProcessing/p_average/0/volFieldValue_0.dat"
# Singlephase pressure profile with calculated evaporative fraction

# No multiphase pressure profile for Kang et al results
p_scale = 1e-3

# Create figure
plt.figure(figsize=[6, 6])

# Plot 1D results - no wall boiling
plt.plot(
    p_1d_nowb["Time"] * 60,
    p_1d_nowb["P"] * p_scale,
    color=colors[3],
    label="1D, $\eta_e = 0$",
    ls="-.",
    linewidth=2,
)
# Plot single phase results
plt.plot(
    p_sp["Time"].values,
    p_sp["p_average"].values * p_scale,
    ls="-",
    label=r"CFD, SP, $\eta_{e} = 0$",
    color=colors[1],
)
# Plot multiphase results
# plt.plot(
#    t_MP,
#    p_MP * p_scale,
#    ls="-",
#    label=r"CFD, MP",
#    color=colors[2],
#)

# Plot equilibrium evaporation
plt.plot(p_0d["Time"] * 60, p_0d["P"] * p_scale, color=colors[4], label="Eq.", ls=":")


# Figure properties
plt.tick_params(labelsize=12)
plt.ylabel("Pressure / kPa", size=13)
plt.xlabel("Time / s", size=13)
plt.legend()
# Save figure
plt.savefig(fname=fig_path + fname_out + ".svg", bbox_inches="tight")
plt.savefig(fname=fig_path + fname_out + ".pdf", bbox_inches="tight")
plt.savefig(fname=fig_path + fname_out + ".png", bbox_inches="tight", dpi=550)
plt.show()
