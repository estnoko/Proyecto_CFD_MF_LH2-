"""
Fig. 7: compares pressure build-up predicted by the SP
model and experiments for three different liquid fillings
for Kang et al. (2018) experiments
"""

import pandas as pd  # data handling
import numpy as np  # interpolation
import matplotlib.pyplot as plt
from matplotlib import cm

cividis = cm.get_cmap("cividis", 8)

# TRUE if output directory is specificed at the end of this file
OUTDIR = False

# Unpack: create empty lists
t_exp = []
t_mod = []
p_exp = []
p_mod = []

# Source and transform
fnames = ["LF_80", "LF_50", "LF_30"]
# fnames = ["LF_80", "LF_50", "LF_30"]

for name in fnames:
    df_exp = pd.read_csv("Kang_" + name + "_exp.csv")
    df_mod = pd.read_csv("Kang_" + name + "_mod.csv")
    # Unpack time
    t_exp.append(df_exp["Time / s"])
    t_mod.append(df_mod["Time / s"])
    # Unpack pressure and transform to kPa
    p_exp.append(df_exp["Pressure / Pa"] / 1e3)
    p_mod.append(df_mod["Pressure / Pa"] / 1e3)


# Option 2: Viridis
colours = [cividis(1 / 4), cividis(2 / 4), cividis(3 / 4)]

# colours = ["#525252", "#ca0020", "#f4a582", "#92c5de", "#0571b0"]
labels = [
    name.split("_")[0] + " = " + str(int(name.split("_")[1]) / 100) for name in fnames
]
plt.figure(figsize=[6, 6])
for i in range(len(fnames)):
    plt.plot(t_exp[i], p_exp[i], "o", label=labels[i] + " Exp.", color=colours[i])

for i in range(len(fnames)):
    plt.plot(t_mod[i], p_mod[i], "-", label=" CFD", color=colours[i])

# Average absolute deviation and maximum deviation calculation
for i in range(len(fnames)):
    p_mod_int = np.interp(t_exp[i], t_mod[i], p_mod[i])
    rmse = np.mean(np.sqrt((p_mod_int - p_exp[i])**2))

    
    # Calculate mean percentage error
    mpe = np.mean(np.sqrt((p_mod_int - p_exp[i])**2)/p_exp[i])
    
    # Calculate maximum deviation
    md = np.max(np.sqrt((p_mod_int - p_exp[i])**2)/p_exp[i])

    print(fnames[i] + " RMSE = %.1f kPa, MPE = %.1f %%, MD = %.1f %% " % (rmse, (100*mpe), (100*md)))

# Aesthetics
# Set minimum and maximum
plt.xlim([0, max([max(t) for t in t_exp]) * 1.02])
plt.ylim([0.98 * min([min(p) for p in p_mod]), max([max(p) for p in p_exp]) * 1.02])
plt.tick_params(labelsize=12)
plt.ylabel("Pressure / kPa", size=13)
plt.xlabel("Time / s", size=13)
plt.legend(ncol=2, fontsize=12)
plt.savefig("fig7_Kang_P.png", dpi=600, bbox_inches="tight")

if OUTDIR is True:
    savedir = "/mnt/d/GDrive/Research/cryogenic_storage/4_self-pressurization/figures/"
    plt.savefig(savedir + "fig7_Kang_P.png", dpi=600, bbox_inches="tight")
    plt.savefig(savedir + "fig7_Kang_P.svg", bbox_inches="tight")

