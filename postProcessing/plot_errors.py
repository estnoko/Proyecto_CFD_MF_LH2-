""" Implements plot_errors function """
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def plot_errors(
    case_name,
    cfd_path="D:/Dropbox/weathering/results/vapour/CFD/",
    show=False,
    sim_type="singlephase",
):
    """ Creates a plot with the continuity errors in the
    cfd_path+case_name directory
    
    Parameters:

        case_name(string): name of the OpenFOAM case without the base directory
        
        cfd_path(string): full path of the CFD folder where the OpenFOAM results are stored

        show(boolean, optional): set it to True to display the plot in the console or Jupyter Notebook.
        Default: False
    """
    path = cfd_path + case_name
    # Define the name of the errors
    if sim_type == "singlephase":
        names = ["contCumulative_3", "contGlobal_3", "contLocal_3"]
        labels = [
            "Cumulative continuity $\epsilon$",  # pylint: disable=W1401
            "Global continuity $\epsilon$",  # pylint: disable=W1401
            "Local continuity $\epsilon$",
        ]  # pylint: disable=W1401
    else:
        names = ["p_rghFinalRes_3", "e.liquidFinalRes_3", "e.gasFinalRes_3"]
        labels = [
            "$p_{rgh}$ $\epsilon$",  # pylint: disable=W1401
            "Liquid energy equation $\epsilon$",  # pylint: disable=W1401
            "Vapour energy equation $\epsilon$",
        ]  # pylint: disable=W1401

    plt.ioff()
    # Plot residuals
    fig = plt.figure(figsize=[10, 10])
    for i, name in enumerate(names):
        plt.subplot(2, 2, i + 1)
        df_res = pd.read_csv(path + "logs/" + name, sep="\t", header=None)
        df_res.columns = ["Time", "Residuals"]
        time = df_res["Time"]
        error = df_res["Residuals"]
        plt.plot(time, error)
        plt.ylabel(labels[i])
        plt.title(case_name.replace("/", ""))
    # Add a 4th subplot with the time-step
    plt.subplot(2, 2, 4)
    t_arr = np.array(time)
    plt.plot(t_arr[1:], t_arr[1:] - t_arr[0:-1])
    plt.xlabel("Time / s")
    plt.ylabel("Time step $\Delta t$")  # pylint: disable=W1401
    plt.title(case_name.replace("/", ""))
    fig.savefig(path + "cont_err.pdf")
    if show:
        plt.show()
