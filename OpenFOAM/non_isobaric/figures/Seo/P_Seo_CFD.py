""" pressure_Seo
Compare pressure build-up between Seo et al (2010) model
and experimental results. Four models will be compared:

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


def source_p_exp(
    filename,
    exp_path=os.environ["CRYODIR"] + "/validation/non_isobaric/Seo_2010_LN2/exp_data/",
):
    df_exp = pd.read_csv(exp_path + filename)
    t_exp = df_exp["Time_min"].values * 60
    p_exp = df_exp["Pressure_Pa"].values
    return t_exp, p_exp


# Get experimental data path
exp_path = os.environ["CRYODIR"] + "validation/non_isobaric/Seo_2010_LN2/exp_data/"

# Source experimental data

# Define function object to be sourced
fobj_name = "p_average/"
# Define empty arrays
t_exp = []
p_exp = []
t_sp = []
p_sp = []

# Define filenames for experimental and modelling results
fnames_exp = ["Seo_LF30_1.0W_exp.csv", "Seo_LF50_1.2W_exp.csv", "Seo_LF70_2.5W_exp.csv"]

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

fig_path = results_path + "figures/"
suffix = "postProcessing/p_average/0/volFieldValue_0.dat"

p_mod = []

mod_names = ["LF_30", "LF_50", "LF_70"]

for name in mod_names:
    # Singlephase profile with eta best fit
    p_sp_eta_fit = concat_of_fobjs(
        results_path + "singlephase/Seo/vap1d/" + name, fobj_name="p_average"
    )

    p_mod.append(p_sp_eta_fit)

# Convert Pa to kPa
p_scale = 1e-3

plt.figure(figsize=[6, 6])

labels = ["LF = 0.30", "LF = 0.50", "LF = 0.70"]

# Plot experimental results
for idx, p in enumerate(p_exp):
    plt.plot(
        t_exp[idx],
        p * p_scale,
        "o",
        label=labels[idx] + " Exp.",
        color=colors[idx],
        fillstyle="none",
        markersize=8,
        zorder=10,
    )

for idx, p_sp_eta_fit in enumerate(p_mod):
    # Plot single phase results, fit
    plt.plot(
        p_sp_eta_fit["Time"].values,
        p_sp_eta_fit["p_average"].values * p_scale,
        ls="-",
        label="CFD",
        color=colors[idx],
    )

plt.tick_params(labelsize=12)
plt.ylabel("Pressure / kPa", size=13)
plt.xlabel("Time / s", size=13)
plt.legend(fontsize=12, ncol=2)
plt.savefig(fname=fig_path + "LF70_2.5W_Seo.svg", bbox_inches="tight")
plt.savefig(fname=fig_path + "LF70_2.5W_Seo.pdf", bbox_inches="tight")
plt.savefig(fname=fig_path + "LF70_2.5W_Seo.png", bbox_inches="tight", dpi=550)
plt.show()
