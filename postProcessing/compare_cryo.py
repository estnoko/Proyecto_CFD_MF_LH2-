"""Compare cryogenic evaporation results between
CFD and MATLAB 1D model"""
# Import packages
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from postProcessing import analytical_Tvz


def compare_cryo(
    case_name="LF30_base_uni_MaxCo025/",
    Tvz_name="Tvz_600.",
    plot_title="8m$^3 $, LF=0.30",
    analytical=False,
):
    results_path = "D:/Dropbox/weathering/results/vapour/"
    case_path = "CFD/"
    CFD_path = results_path + case_path + case_name
    # Read the data from the output of postProc_singlephase
    df_tv = pd.read_csv(CFD_path + "v_out.csv")
    # Extract t and v_out
    t_CFD = df_tv["Time"].values
    v_out = df_tv["v_out"].values

    Tvz_CFD = plt.figure(figsize=[6, 6])
    # Plot all Temperature profiles

    for i in range(0, len(t_CFD) - 1):
        df = pd.read_csv(CFD_path + Tvz_name + str(i) + ".csv")
        plt.plot(df["arc_length"], df["T"])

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
    l_V = df.columns.values.astype(float)[2:]
    # We must calculate the temperature profiles since the second column
    Tv_1D = df.iloc[:, 2:].values
    # Prepare dataframe
    l_V[0] = 0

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
    for i in range(1, n_plots + 1):
        plt.plot(l_V, Tv_1D[n_it * i - 1], cols[i - 1] + "-")
        df = pd.read_csv(
            CFD_path + Tvz_name + str(n_it * i - 1) + ".csv"
        )  # Note: the names of the Tvz files are ofsetted with t_CFD!
        plt.plot(df["arc_length"], df["T"], cols[i - 1] + "--")
        legend.append("t = %.i" % t_1D[n_it * i - 1] + "s, 1D")
        legend.append("t = %.i" % t_CFD[n_it * i] + "s, CFD")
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

    df = pd.DataFrame({"mdot_out": v_out[1:], "BOG_ID": BOG_1D})
