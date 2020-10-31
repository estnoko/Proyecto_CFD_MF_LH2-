"""Compare cryogenic evaporation results between
CFD and MATLAB 1D model"""
# Import packages
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import sys
from postProcessing import analytical_Tvz


def compare_cryo(
    case_name="LF30_base_uni_MaxCo025/",
    plot_title="8m$^3 $, LF=0.30",
    analytical=False,
):
    results_path = "D:/Dropbox/weathering/results/vapour/"
    results_path = os.environ["DROPBOX_PATH"] + "weathering/results/vapour/"
    case_path = "CFD/"
    CFD_path = results_path + case_path + case_name
    # Read the data from the output of postProc_singlephase
    df_tv = pd.read_csv(CFD_path + "v_out.csv")
    # Extract t and v_out
    t_CFD = df_tv["Time"].values
    v_out = df_tv["v_out"].values

    Tvz_CFD = plt.figure(figsize=[6, 6])
    # Plot all Temperature profiles

    # Get T_names

    temp_filenames = []
    time_cfd = []

    # List comprehension to append .csv names
    [
        temp_filenames.append(CFD_path + "/" + filename)
        for filename in os.listdir(CFD_path)
        if filename[0] == "T"
        and filename.split(".")[-1] == "csv"
        and not filename == "Tv_avg.csv"
        and not filename[1] == "v"
    ]

    for filename in temp_filenames:
        # Load the dataframe with a paraview name compatible convention
        print(filename)
        df = pd.read_csv(filename, sep="\t", names=["arc_length", "T"])
        plt.plot(df["arc_length"], df["T"])
        time_cfd.append(float(filename.split("/T")[1].split(".")[0]))

    plt.ylabel("T / K")
    plt.xlabel("$l_V$ / m")
    plt.title(plot_title)

    Tvz_CFD.savefig(CFD_path + "Tvz_CFD.png")

    # Import analytical solution
    if analytical:
        analytical_path = results_path + "analytical/" + case_name + "Tv.csv"
        df_a = pd.read_csv(analytical_path)

    ## Load 1D data

    one_D_path = CFD_path.replace("CFD", "one_D")
    df = pd.read_csv(one_D_path + "results.csv")

    # Extract vapour length
    l_V = df.columns.values.astype(float)[6:]
    # Prepare dataframe
    l_V[0] = 0

    # We must calculate the temperature profiles since the second column
    Tv_1D = df.iloc[:, 6:].values
    T_LNG = Tv_1D[0][0]
    t_1D = df.iloc[:, 0]
    BOG_1D = df.iloc[:, 1]

    # Define the number of plots to be created
    n_plots = 4
    n_it = int(np.floor(len(t_1D - 1) / n_plots))  # Exclude 0
    mod = len(t_1D - 1) % n_plots

    #
    Tvz = plt.figure(figsize=[6, 6])
    cols = ["r", "b", "k", "g"]
    legend = []
    temp_filenames = np.array(temp_filenames)
    for i in range(1, n_plots + 1):
        plt.plot(l_V, Tv_1D[n_it * i - 1], cols[i - 1] + "-")
        # Use
        idx = np.array(time_cfd == t_1D[n_it * i - 1])
        df = pd.read_csv(
            temp_filenames[idx][0], sep="\t", names=["arc_length", "T"],
        )  # Note: the names of the Tvz files are ofsetted with t_CFD!
        # Correct boundary distance
        # We will assume that the displacement desp is symmetrical:
        # Range = (min - desp, max + desp)
        desp = (max(l_V) - (max(df["arc_length"]) - min(df["arc_length"]))) / 2
        height_corr = df["arc_length"].values + max(df["arc_length"]) + desp
        height_corr = np.insert(height_corr, 0, 0)
        # Append the remainder of the domain
        height_corr = np.append(height_corr, max(height_corr) + desp)
        print("height_corr", height_corr)
        temp_corr = df["T"].values
        temp_corr = np.insert(temp_corr, 0, T_LNG)
        # First order interpolation
        # Assuming equal spacing
        delta_temp_corr = temp_corr[-1] - temp_corr[-2]
        temp_corr = np.append(temp_corr, temp_corr[-1] + delta_temp_corr)
        # Plotting
        plt.plot(height_corr, temp_corr, cols[i - 1] + "--")
        legend.append("t = %.i" % t_1D[n_it * i - 1] + "s, 1D")
        legend.append("t = %.i" % t_1D[n_it * i - 1] + "s, CFD")
    # Include analytical solution
    if analytical:
        plt.plot(df_a["z"], df_a["Tv"], color="gray", linestyle=":", linewidth=3)
        legend.append("Analytical")
    # Plot configuration
    plt.xlim([min(l_V), max(l_V)])
    plt.legend(legend, ncol=2)
    plt.xlabel("Vapour length / m")
    plt.ylabel("T/K")
    plt.title(plot_title)
    Tvz.savefig(CFD_path + "Tv_comp.pdf")

    df = pd.DataFrame({"mdot_out": v_out[:], "BOG_ID": BOG_1D})
