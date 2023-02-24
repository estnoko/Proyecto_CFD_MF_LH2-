"""
Fig. 8: compares experimental and CFD vapour temperature profiles 
for several timesteps for LN2 evaporation in Kang et al (2018) experiments.

The figure contains three subfigures for low (LF = 0.3), medium (LF = 0.5)
and high (LF = 0.8) liquid fillings.
"""
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import cm
import pickle

# Control parameters
# If true saves the figure to a specified directory
OUTDIR = False

# Define colour blind friendly colour palette
cividis = cm.get_cmap("cividis", 8)

# Empty arrays and dataframes to store T vs z profiles
df_exp = []
df_mod = []

# Source experimental and cfd dataset for each liquid filling
#fnames = ["LF_30", "LF_50", "LF_80"]
fnames = ["Kang_LF_30", "Kang_LF_50", "Kang_LF_80"]
subfig_labels = ["a) LF = 0.3", "b) LF = 0.5", "c) LF = 0.8"]
unit = "cm"

# size factor: choose 1 for m, 10 for dm, 100 for cm, 1000 for mm
size_factor = {"m": 1, "cm": 100, "mm": 1000}

for name in fnames:
    # Read dataframe
    dfe = pd.read_csv(name + "_vap_temp_exp.csv")
    dfm = pd.read_csv(name + "_vap_temp_mod.csv")

    # Convert length units
    dfe["z"] = dfe["z"] * size_factor[unit]
    dfm["z"] = dfm["z"] * size_factor[unit]

    # Append to data frame
    df_exp.append(dfe)
    df_mod.append(dfm)


# Plot experimental temperature for each timestep and

n_plots = len(fnames)
fig, axs = plt.subplots(1, n_plots, figsize=[5 * n_plots, 5])

for i in range(n_plots):

    # Read pkl files
    fileo = open(fnames[i]+'_vap_temp_exp.pkl', 'rb')
    data = pickle.load(fileo)

    # Define colour map from the number of timesteps
    n_t = len(df_exp[i].columns[1:])
    colours = [cividis((j) / n_t) for j in range(n_t)]

    # Collect time labels (s) from column names 
    time_labels = df_mod[i].columns[1:]
    time_labels = [("%.0f s, M" % int(time)) for time in time_labels]

    # Plot model data.
    for j in range(len(df_mod[i].columns[1:])):
        if (n_plots) == 1:
            axs.plot(
                df_mod[i].iloc[:, j], df_mod[i]["z"], "-", color=colours[j],
            )
        else:
            if j == 0:
                ls = '--'
            else:
                ls = '-'
                
            axs[i].plot(
                df_mod[i].iloc[:, j + 1], df_mod[i]["z"], ls = ls, color=colours[j],
                label=time_labels[j]
            )

    # Plot experimental data
    for j in range(len(df_exp[i].columns[1:])):
        if (n_plots) == 1:
            axs.plot(
                df_exp[i].iloc[:, j + 1], df_exp[i]["z"], "o", color=colours[j],
            )
        else:
            # Use pkl for LF = 0.80
            #if(subfig_labels[i] == "c) LF = 0.80"):
            if(1==1):
                axs[i].plot(data['tv_exp'][j], data['z_exp'][j] * size_factor[unit], 'o', 
                color=colours[j], label = 'E')
            else:
                axs[i].plot(
                    df_exp[i].iloc[:, j+1], df_exp[i]["z"], "o", color=colours[j],
                )
        # plt.plot(df_exp[i].iloc[:, j + 1], df_exp[i]["z"], "o", color=colours[j])


    if n_plots == 1:
        # Aesthetics
        plt.ylim([-max(df_exp[i]["z"]) * 0.02, max(df_exp[i]["z"]) * 1.02])
        plt.xlim(
            [
                0.995 * min([min(df_exp[i][col]) for col in df_exp[i].columns[1:]]),
                max([max(df_exp[i][col]) for col in df_exp[i].columns[1:]]) * 1.01,
            ]
        )
        plt.ylabel("Vapour height / " + unit, size=13)
        plt.xlabel("Temperature / K", size=13)
        plt.tick_params(labelsize=12)

    if n_plots > 1:
        axs[i].set_ylim([-max(df_exp[i]["z"]) * 0.02, max(df_exp[i]["z"]) * 1.02])
        axs[i].set_xlim(
            [
                75, 175
            ]
        )
        axs[0].set_ylabel("Vapour height / " + unit, size=13)
        axs[i].set_xlabel("Temperature / K", size=13)
        axs[i].tick_params(labelsize=12)

        # Automatically annotate plots. Use (0,0) = lower left
        # and (1,1) = upper right instead of coordinate axis
        axs[i].text(
            0.02, 0.925, subfig_labels[i], transform=axs[i].transAxes, fontsize=13,
        )
    axs[i].legend(ncol=2, fontsize=8, columnspacing=0, loc="lower right")

    # plt.legend(ncol=2, loc="lower right", fontsize=11, bbox_to_anchor=(0.78, -0.4))

# Save figure in png and svg (scalable) formats
plt.savefig("fig8_Kang_temp_vap.png", dpi=600, bbox_inches="tight")
plt.savefig("fig8_Kang_temp_vap.svg", dpi=600, bbox_inches="tight")

# ASUS Desktop
if OUTDIR is True:
    savedir = "/mnt/h/My Drive/Research/cryogenic_storage/4_self-pressurization/figures/"
    # MSI
    # savedir = "/mnt/d/GDrive/Research/cryogenic_storage/4_self-pressurization/figures/"
    plt.savefig(savedir + "fig8_Kang_temp_vap.svg", bbox_inches="tight")
    plt.savefig(savedir + "fig8_Kang_temp_vap.png", dpi=600, bbox_inches="tight")