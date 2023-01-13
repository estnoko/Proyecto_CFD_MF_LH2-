"""plot: cryo-foam plotting functionality to better visualize OpenFOAM
CFD results and compare against cryogen evaporation results produced 
by different softwares """
import os
import subprocess
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from .plot_valid_vout import plot_valid_vout


def plot_postProc(case_path, case_name, v_z, update=False, flowrate="volumetric"):
    """ Plot the outlet massflow against time based on
    postProc utility output on a case
    Inputs:
    case_path: absolute path of the case where the postProc utility was run
    case_name: name of the case that is being studied
    flowrate: 'volumetric' or 'mass'
    """

    if update:
        # Get current directory
        cwd = os.getcwd()
        # Update outlet flux
        os.chdir(case_path)
        subprocess.call("postProc")
        # Return to the current directory
        os.chdir(cwd)

    # Read the generated DataFrame
    df = pd.read_csv(case_path + "v_out.csv")
    # Create the plot
    plot_valid_vout(
        df["Time"], df["v_out"], v_z, case_name=case_name, flowrate=flowrate
    )

    v_num = df["v_out"].iloc[
        -1
    ]  # Define outlet velocity at the latest time of the OpenFOAM simulation
    v_dev = (
        100 * (v_num - v_z) / v_z
    )  # Calculate the percentage deviation of the velocity
    if flowrate == "volumetric":
        print(
            "The percentage deviation in outlet velocity at the latest time is = %.2f %%"
            % v_dev
        )
    else:
        print(
            "The deviation in outlet mass flux at the latest time is = %.2f %%" % v_dev
        )

    return df["v_out"], df["Time"]


def compare_BOG(case_dir, results_path, tank, v_r=0.03, U_corr=False, title=None):
    """ Plots boil-of gas (BOG) rates comparison between
    the analytical solutions, MATLAB 1D Model and OpenFOAM 2D Model
    
    Parameters:
    
    case_dir(string):
        Case directory name without the basename.
    
    results_path(string):
        Path of ~/Dropbox/weathering/results, depending on the computer
    
    tank(Tank):
        Analytical solutions storage tank object. Cryogen must be set.
    
    v_r(float):
        Ratio between valve radius and tank radius
    
    U_corr(boolean):
        True if d_i was used in the OpenFOAM case instead of
        d_o, so the heat ingress has to be corrected
    
    Returns:
    
    None: a plot
    
    """

    # Transform analytical evaporation rate to kg/h
    evap_rate_a = 3600 * tank.b_l_dot

    # Source MATLAB
    df_matlab = pd.read_csv(results_path + "one_D/" + case_dir + "/results.csv")

    # Get BOG in kg/s and transform to kg/h
    if U_corr:
        bog_matlab = df_matlab.iloc[:, 1] * tank.d_i / tank.d_o * 3600
        evap_matlab = df_matlab.iloc[:, 2] * tank.d_i / tank.d_o * 3600
    else:
        bog_matlab = df_matlab.iloc[:, 1] * 3600
        evap_matlab = df_matlab.iloc[:, 2] * 3600

    # Source CFD
    df_cfd = pd.read_csv(results_path + "CFD/" + case_dir + "/BOG.csv")
    # Extract time
    time = df_cfd["Time"].values
    # Calculate BOG in kg/h from the outlet velocity and v_r
    bog_cfd = df_cfd["velocity"] * tank.A_T * 3600 * v_r ** 2
    # Calculate evaporation rate using ideal gas density
    df_cfd["evap_rate"] = (
        df_cfd["velocity_in"] * tank.A_T * 3600 * tank.cryogen.rho_ig()
    )
    # Plotting
    # Plot horizontal line for reference
    fig, ax0 = plt.subplots(figsize=[5, 5])
    # Axes preformatting
    ax0.tick_params(axis="both", which="major", labelsize=11.5)
    ax0.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.4f"))
    # Plotting
    plt.plot(time, bog_cfd, "r-")
    plt.plot(df_matlab.iloc[:, 0], bog_matlab, "r--")
    plt.plot(time, df_cfd["evap_rate"], color="indigo", linestyle="-")
    plt.plot(df_matlab.iloc[:, 0], evap_matlab, color="indigo", linestyle="--")

    # Save trends to file
    bog_df = pd.DataFrame(
        {
            "Time": time,
            "BOG_cfd": bog_cfd,
            "BOG_matlab": bog_matlab,
            "vaprate_cfd": df_cfd["evap_rate"].values,
            "vaprate_matlab": evap_matlab,
        }
    )
    bog_df.to_csv(results_path + "CFD/" + case_dir + "/bog_df.csv")

    # Plot analytical evaporation rate
    plt.hlines(evap_rate_a, time[0], time[-1], color="indigo", linestyle="dotted")
    # Legend and labels
    plt.legend(
        [
            "BOG, CFD",
            "BOG, 1D",
            "Evap rate, CFD",
            "Evap rate, 1D",
            "Evap rate, no $\dot{Q}_{VL}$",
        ],
        fontsize=11,
        ncol=2,
    )
    plt.xlabel("Time / s", size=14)
    plt.ylabel("Mass flow rate / kg h$^{-1}$", size=14)

    plt.xlim(time[0], time[-1])
    plt.ylim([0.97 * max(evap_matlab), 1.01 * max(bog_cfd)])
    if title is not None:
        plt.title(title, size=14)

    print("Final CFD evaporation rate = %.3E kg/h" % df_cfd["evap_rate"].iloc[-1])
    print("Final MATLAB evaporation rate = %.3E kg/h" % evap_matlab.iloc[-1])
    print(
        "AAD = %.2f %%"
        % (
            100
            * (df_cfd["evap_rate"].iloc[-1] - evap_matlab.iloc[-1])
            / evap_matlab.iloc[-1]
        )
    )
    fig.savefig(results_path + "CFD/" + case_dir + "/BOG.pdf", bbox_inches="tight")
    fig.savefig(
        results_path + "CFD/" + case_dir + "/BOG.png", bbox_inches="tight", dpi=300
    )
    return


def plot_temp_vap(case_dir, results_path, title=None, multiphase=False):
    """ Plots BOG Temperature comparison between
    the analytical solutions, MATLAB 1D Model and OpenFOAM 2D Model

    This function will also try to plot the average vapour temperature
    if available. The 1D data is automatically generated and saved
    when the MATLAB model corresponding to the case is ran.
    
    The CFD data must be generated manually through paraview
    postProcessing and saved to a file named Tv_avg.csv
    on case_dir.
    
    Parameters:
    
    case_dir(string):
        Case directory name without the basename.
    
    results_path(string):
        Path of ~/Dropbox/weathering/results, depending on the computer
    
    tank(Tank):
        Analytical solutions storage tank object. Cryogen must be set.
    
    multiphase(bool):
        True to include multiphase temperature profiles.

    Returns:
    
    None: a plot
    
    """

    # Source MATLAB
    df_matlab = pd.read_csv(results_path + "one_D/" + case_dir + "/results.csv")
    # Source single phase CFD
    df_cfd = pd.read_csv(results_path + "CFD/" + case_dir + "/BOG.csv")

    # Source multiphase CFD results if
    if multiphase:
        try:
            df_multi = pd.read_csv(
                results_path + "multiphase/" + case_dir + "/temp_vs_time.csv"
            )
            time_multi = df_multi["Time"].values
            temp_bog_multi = df_multi["T_BOG"].values
            temp_av_multi = df_multi["Tv_avg"].values
        except (FileNotFoundError):
            print("No multiphase FILE FOUND")

    # Extract time
    time = df_cfd["Time"].values
    t_matlab = df_matlab.iloc[:, 0]
    temp_bog_matlab = df_matlab.iloc[:, -1]
    temp_bog_cfd = df_cfd["T_BOG"].values

    # Plotting
    # Plot horizontal line for reference
    fig, ax0 = plt.subplots(figsize=[6, 6])
    # Axes preformatting
    ax0.tick_params(axis="both", which="major", labelsize=11.5)
    ax0.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.1f"))
    # Plotting
    ax0.plot(t_matlab, temp_bog_matlab, color="darkred", linestyle="--")
    ax0.plot(time, temp_bog_cfd, color="darkred", linestyle="-")

    legends = ["$T_{BOG}$, 1D", "$T_{BOG}$, CFD"]

    # Include multiphase profiles i
    if multiphase:
        try:
            ax0.plot(time_multi, temp_bog_multi, color="darkred", linestyle="-.")
            legends.append("$T_{BOG}$, MP")
        except:
            print("Plot creation failed")

    ax0.set_xlabel("Time / s", size=14)
    ax0.set_ylabel("Vapour Temperature / K", size=14)

    if title is not None:
        ax0.set_title(title, size=14)

    # Limit visualization to a domain where all single-phase, multiphase and 1D temperature
    # profiles are available.
    try:
        ax0.set_xlim(time[0], min(time[-1], time_multi[-1]))
    except:
        ax0.set_xlim(time[0], time[-1])

    try:
        if "Tv_avg" in df_cfd.columns:
            temp_av_cfd = df_cfd["Tv_avg"].values
            time_cfd = df_cfd["Time"].values
            # time_cfd = time
        else:
            # CFD vapour temperature
            temp_av_df = pd.read_csv(results_path + "/CFD/" + case_dir + "/Tv_avg.csv")
            temp_av_cfd = temp_av_df["avg(T)"]
            time_cfd = temp_av_df["Time"]
        temp_av_matlab = df_matlab.iloc[:, 4]

        # Plotting
        ax0.plot(time, temp_av_matlab, color="red", linestyle="--")
        ax0.plot(time_cfd, temp_av_cfd, color="red", linestyle="-")
        legends.append("$ \\bar{T}_V$, 1D")
        legends.append("$ \\bar{T}_V$, CFD")

    except FileNotFoundError:
        print("FileNotFound: average vapour temperature of CFD data")

    try:
        ax0.plot(time_multi, temp_av_multi, color="red", linestyle="-.")
        legends.append("$ \\bar{T}_V$, MP")
    except (NameError):
        pass

    print(legends)

    ax0.legend(legends, fontsize=11, ncol=2)
    fig.savefig(results_path + "CFD/" + case_dir + "/T_BOG.pdf", bbox_inches="tight")
    fig.savefig(
        results_path + "CFD/" + case_dir + "/T_BOG.png", dpi=200, bbox_inches="tight"
    )

    return


def plot_qvl(case_dir, results_path, t_min=0, t_max=None, n_lines=5):
    """Plots vapour to liquid heat transfer rate as
    a function of time and vapour to liquid heat flux as
    a function of time and space

    Parameters:
        case_dir(str):
            Case directory name without the basename.

        results_path(str):
            Path of ~/Dropbox/weathering/results, depending on the computer
        
        t_min(float): Start time of visualization
        t_max(float): End time of visualization

    
    Returns: None
    """

    q_vl_time = pd.read_csv(results_path + "CFD/" + case_dir + "/" + "Q_VL.csv")
    q_vl_matlab_df = pd.read_csv(
        results_path + "one_D/" + case_dir + "/" + "results.csv"
    )
    qvl_flux = pd.read_csv(results_path + "CFD/" + case_dir + "/" + "Q_VL_r.csv")
    plt.figure(figsize=[12, 6])
    plt.subplot(1, 2, 1)
    time = q_vl_time["Time"].values

    if t_max is None:
        t_max = np.max(time)

    if t_max > np.max(time):
        raise Exception("Time out of bound for visualization")

    if t_min < 0:
        raise ValueError("Time must be non-negative")

    q_vl = q_vl_time["Q_VL"].values
    time_matlab = q_vl_matlab_df.iloc[:, 0]
    q_vl_matlab = q_vl_matlab_df.iloc[:, 3]
    plt.plot(time, q_vl, "b--")
    plt.plot(time_matlab, q_vl_matlab, "b-")
    plt.xlabel("Time / s")
    plt.ylabel("$\dot{Q}_{VL}$ / W")
    plt.xlim([t_min, t_max])
    plt.title("Vapour to liquid heat transfer rate")
    plt.legend(["CFD", "1D MATLAB"])
    # Q_VL as a function of radius and time
    plt.subplot(1, 2, 2)
    radius = qvl_flux.iloc[:, 0]
    qvl_flux = qvl_flux.iloc[:, 1:]
    # Get the index of the latest time
    end_idx = np.where(np.array([float(i) for i in qvl_flux.columns]) >= t_max)[0]

    plot_iter = int(np.floor(end_idx[0] / n_lines))
    plot_range = range(2, end_idx[0], plot_iter)
    for i in plot_range:
        plt.plot(radius, qvl_flux.iloc[:, i])
    colnames = qvl_flux.columns[plot_range].values
    plt.legend(colnames)
    plt.xlabel("radius / m")
    plt.ylabel("$q_{VL}$ / W m$^{-2}$")
    plt.title("Vapour to liquid heat flux")

    plt.savefig(
        results_path + "CFD/" + case_dir + "/" + "/Q_VL_t.pdf", bbox_inches="tight"
    )


def plot_rad_heatflux(case_dir, results_path, t_min=0, t_max=None, n_lines=5):

    fig, ax0 = plt.subplots(figsize=[5, 5])
    ax0.tick_params(axis="both", which="major", labelsize=11.5)
    ax0.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.3f"))
    qvl_flux = pd.read_csv(results_path + "CFD/" + case_dir + "/" + "Q_VL_r.csv")
    radius = qvl_flux.iloc[:, 0]
    qvl_flux = qvl_flux.iloc[:, 1:]

    if t_max is None:
        t_max = float(qvl_flux.columns[-1])

    if t_max > float(qvl_flux.columns[-1]):
        raise Exception("Time out of bound for visualization")

    if t_min < 0:
        raise ValueError("Time must be non-negative")

    # Get the index of the start time
    start_idx = np.where(np.array([float(i) for i in qvl_flux.columns]) <= t_min)[0][0]
    # Get the index of the latest time
    end_idx = np.where(np.array([float(i) for i in qvl_flux.columns]) >= t_max)[0][0]

    plot_iter = int(np.floor(end_idx / n_lines))
    plot_range = range(start_idx, end_idx, plot_iter)
    for i in plot_range:
        plt.plot(radius, qvl_flux.iloc[:, i])
    colnames = qvl_flux.columns[plot_range].values
    colnames = ["t = %.0f s" % float(t_idx) for t_idx in colnames]
    plt.legend(colnames, fontsize=10, ncol=2)
    plt.xlabel("radius / m", size=13)
    plt.ylabel("$q_{VL}$ / W m$^{-2}$", size=13)
    # Axis limits
    plt.xlim([min(radius), max(radius)])
    plt.title(case_dir, size=13)
    plt.savefig(
        results_path + "CFD/" + case_dir + "/" + "/Q_VL_r.pdf", bbox_inches="tight"
    )


def plot_qvl_time(case_dir, results_path, t_min=0, t_max=None):
    # Source CFD
    q_vl_time = pd.read_csv(results_path + "CFD/" + case_dir + "/" + "Q_VL.csv")
    # Source MATLAB results
    df_matlab = pd.read_csv(results_path + "one_D/" + case_dir + "/results.csv")
    t_matlab = df_matlab.iloc[:, 0]
    q_vl_matlab = df_matlab.iloc[:, 3]

    # Create figure
    fig, ax0 = plt.subplots(figsize=[5, 5])
    ax0.tick_params(axis="both", which="major", labelsize=11.5)
    ax0.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.3f"))

    time = q_vl_time["Time"].values

    if t_max is None:
        t_max = np.max(time)

    if t_max > np.max(time):
        raise Exception("Time out of bound for visualization")

    if t_min < 0:
        raise ValueError("Time must be non-negative")

    q_vl = q_vl_time["Q_VL"].values
    plt.plot(time, q_vl, "b--")
    plt.plot(t_matlab, q_vl_matlab, "b-")
    plt.legend(["CFD", "1D"], fontsize=12)
    plt.xlabel("Time / s", size=13)
    plt.ylabel("$\dot{Q}_{VL}$ / W", size=13)
    plt.xlim([t_min, t_max])
    plt.title(case_dir, size=13)

    plt.savefig(
        results_path + "CFD/" + case_dir + "/" + "/Q_VL_t.pdf", bbox_inches="tight"
    )


def plot_drho_dt(case_dir, results_path):
    # Source CFD data
    fig = plt.figure(figsize=[5, 5])
    ax = fig.add_subplot(1, 1, 1)
    ax.tick_params(axis="both", which="major", labelsize=11.5)
    ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2E"))
    bog_df = pd.read_csv(results_path + "CFD/" + case_dir + "/" + "BOG.csv")
    time = bog_df["Time"].values
    drho_dt_cfd = bog_df["drho_v_dt"].values
    # Source MATLAB data
    # Source MATLAB results
    df_matlab = pd.read_csv(results_path + "one_D/" + case_dir + "/results.csv")
    time_matlab = df_matlab.iloc[:, 0]
    drho_dt_matlab = df_matlab.iloc[:, 5]
    # Plot the figure
    plt.title(case_dir, size=13)
    plt.plot(time, drho_dt_cfd, color="darkblue", linestyle="--")
    plt.plot(time_matlab, drho_dt_matlab, color="darkblue", linestyle="-")
    ax.set_xlabel("Time / s", size=13)
    plt.ylabel(
        "$ \partial \\bar{\\rho}_V $ / $\partial$ t / kg m$^{-3}$ s$^{-1}$", size=13
    )
    plt.legend(["CFD", "1D"], fontsize=11)


def plot_temp_cfd(case_dir, results_path):
    # Read Dataframe
    bog_df = pd.read_csv(results_path + "CFD/" + case_dir + "/" + "BOG.csv")
    fig = plt.figure(figsize=[5, 5])
    ax = fig.add_subplot(1, 1, 1)
    ax.tick_params(axis="both", which="major", labelsize=11.5)
    ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.3f"))
    # Define variables to plot
    time = bog_df["Time"].values
    Tv_avg = bog_df["Tv_avg"].values
    # Plot variables
    ax.plot(time, Tv_avg)
    # Label axes
    ax.set_xlabel("Time / s", size=13)
    ax.set_ylabel("$\\bar{T}_V$ / K ", size=13)


def plot_fobj(df, xlabel=None, ylabel=None, title=None):
    """
    inputs: dataframe
    outputs: None
    produces a plot of the two variables in the dataframe
    """
    df.plot(df.columns[0], df.columns[1], fontsize=13, legend=False, figsize=[6, 6])
    # plt.tick_params(labelsize=12)
    if xlabel is None:
        xlabel = df.columns[0]
    if ylabel is None:
        ylabel = df.columns[1]
    if title is not None:
        plt.title(title, size=14)
    plt.xlabel(xlabel, size=14)
    plt.ylabel(ylabel, size=14)
    plt.show()


def plot_tvap(z_exp, Tv_exp, z_mod, temp_mod, z_type = float):
    """
    Plots experimental and predicted vapour temperature profiles
    across several timesteps. The routine was generated to plot
    Seo et al. (2010) and Kang et al. (2018) experimental results
    for nitrogen evaporation in a vertically orientated vessel.
    
    12-2022 Update:

    In Kang et al experiments, the change of liquid level owing to
    liquid thermal expansion was significant. This was fixed by calculating
    the average liquid temperature and using a constant thermal expansion coefficient
    to calculate the volume increment.

    Inputs:
        z_exp: experimental vapour height, z=0 is the interface / m
        z_mod: model input for vapour height / m
        Tv_exp: experimental vapour temperature matrix z = rows, t = columns
        temp_mod: predicted vapour temperature matrix.

    """
    colors = ["#525252", "#ca0020", "#f4a582", "#92c5de", "#0571b0", "#0531b0"]
    height_labels = [
        "t = 0 min",
        "t = 20 min",
        "t = 40 min",
        "t = 60 min",
        "t = 80 min",
        "t = 87 min",
    ]
    print(z_type)
    for i in range(len(Tv_exp)):
        # Plot experimental data
        
        if z_type is not float:
            z = z_exp[i]
        else:
            z = z_exp
        
        plt.plot(
            Tv_exp[i],
            z,
            color=colors[i],
            ls="",
            label=height_labels[i] + ", exp",
            marker="o",
        )
        
    # Plot simulation results

    # Add experimental initial conditions as a line
    # in the model data to sort dimensional inconsistency
    #if len(temp_mod) != len(Tv_exp):
    #    z_mod.insert(0, z_exp)
    #    temp_mod.insert(0, Tv_exp[0])
    # Add second degree interpolant polynomial to the temperature initial conditions
    
    z_mod.insert(0, z_mod[0])

    # Lazy fix considering z_exp as a list and not a list of lists
    try:
        temp_mod.insert(0, np.polyval(np.polyfit(z_exp[0], Tv_exp[0], 2),z_mod[0]) )
    except:
        temp_mod.insert(0, np.polyval(np.polyfit(z_exp, Tv_exp[0], 2),z_mod[0]) )

    for i in range(len(temp_mod)):
        
        plt.plot(
            temp_mod[i],
            z_mod[i],
            color=colors[i],
            ls="-",
            label=height_labels[i] + ", mod",
        )
    print("SABE")
    plt.ylabel("Vapour height / m", size=13)
    plt.xlabel("Temperature / K", size=13)
    plt.tick_params(labelsize=12)
    plt.legend(ncol=2, loc="lower right", fontsize=11, bbox_to_anchor=(0.78, -0.4))

    # Plot RMSE
    rmse_av = 0
    for i in range(len(temp_mod)):
        if z_type is not float:
            z = z_exp[i]
        else:
            z = z_exp
        # Drop nan values in the data before calculating RMSE
        z_clean = z[~np.isnan(Tv_exp[i])]
        t_mod_int = np.interp(z_clean, z_mod[i], temp_mod[i])
        temp_exp_clean = Tv_exp[i][~np.isnan(Tv_exp[i])]
        rmse = np.mean(np.sqrt((t_mod_int - temp_exp_clean) ** 2))
        rmse_av = rmse_av + rmse
        print("time = " + height_labels[i])
        print("RMSE = %.1f K" % rmse)
    rmse_av = rmse_av / len(temp_mod)
    print("Averaging RMSE across all timesteps")
    print("RMSE = %.1f K" % rmse_av)
    return

def plot_tl(z_exp, Tl_exp, z_mod, temp_mod, T_0 = 77.622):
    colors = ["#525252", "#ca0020", "#f4a582", "#92c5de", "#0571b0", "#0531b0"]
    height_labels = ['t = 0min', 't = 20 min', 't = 40 min', 't = 60 min', 't = 80 min', 't = 87 min']

    for i in range(len(Tl_exp)):
        plt.plot(
            Tl_exp[i],
            z_exp,
            color=colors[i],
            ls="",
            label=height_labels[i] + ", exp",
            marker="o",
        )
    
    if (len(temp_mod) != len(Tl_exp)):
        z_mod.insert(0, z_exp) 
        temp_mod.insert(0, Tl_exp[0])

    for i in range(len(temp_mod)):
        if i == 0:
            # Initial liquid temperature as saturation T at 100 kPa, dashed line
            tl_init = np.ones(len(temp_mod[i])) * T_0
            plt.plot(tl_init, z_mod[i], color=colors[i], ls="--", label = height_labels[i] + ", mod")
        else:
            plt.plot(temp_mod[i], z_mod[i], color=colors[i], ls="-", label = height_labels[i] + ", mod")

    
    plt.ylabel("Liquid height / m", size=13)
    plt.xlabel("Temperature / K", size=13)
    plt.tick_params(labelsize=12)
    plt.legend(ncol=2, loc="lower right", fontsize=11, bbox_to_anchor=(0.78, -0.4))

    # Calculate RMS
    rmse_av = 0
    for i in range(len(temp_mod)):
        z_clean = z_exp[~ np.isnan(Tl_exp[i])]
        t_mod_int = np.interp(z_clean, z_mod[i], temp_mod[i])
        # Drop NA to RMSE calculation
        temp_exp_clean = Tl_exp[i][~ np.isnan(Tl_exp[i])] 
        rmse = np.mean(np.sqrt((t_mod_int - temp_exp_clean)**2))
        rmse_av = rmse_av + rmse
        print('time = ' + height_labels[i])
        print('RMSE = %.1f K' % rmse)
    rmse_av = rmse_av/len(temp_mod)
    print('Averaging RMSE across all timesteps')
    print('RMSE = %.1f K' % rmse_av)
    # plt.plot(temp_mod, z_mod, 'r-', label = 'mod')
