# function object postprocessing utilities
import pandas as pd
import matplotlib.pyplot as plt
import os

def find_skiprows(filename):
    """
    Open the file and count the number of header lines to skip.
    We assume that the header is the first line that starts with '#' 
    and whose second token (after splitting) is "Time".
    """
    skip = 0
    with open(filename, "r") as f:
        for line in f:
            # Only process lines that start with '#' (ignoring leading whitespace)
            if line.lstrip().startswith("#"):
                tokens = line.lstrip().split()
                skip += 1
                # When the second token is "Time", we have found our header line.
                if len(tokens) >= 2 and tokens[1] == "Time":
                    return skip
            else:
                # In case the file has no commented header,
                # simply return the number of lines seen so far.
                return skip
    return skip

def concat_of_fobjs(case_path, fobj_name, skiprows=3):
    "Concatenate results produced by OpenFOAM function objects"
    prefix = case_path + "/postProcessing/" + fobj_name
    dirnames = os.listdir(prefix)
    suffix = "/" + os.listdir(prefix + "/" + dirnames[0])[0]
    filename = prefix + "/" + dirnames[0] + suffix
    # Find how many rows are comments in the OpenFOAM
    # functionObject output file
    skiprows = find_skiprows(filename)
    print("skiprows", skiprows)
    # Import the function objects output of the first time written
    df = pd.read_csv(prefix + "/" + dirnames[0] + suffix, sep="\t", skiprows=skiprows)

    # If there is more than one time written, concatenate all [time, value] outputs
    if len(dirnames) > 1:
        for name in dirnames[1:]:
            filenames = os.listdir(prefix + "/" + name)
            for filename in filenames:
                # Concatenate
                df = pd.concat(
                    [
                        df,
                        pd.read_csv(
                            prefix + "/" + name + "/" + filename,
                            sep="\t",
                            skiprows=skiprows,
                        ),
                    ]
                )
    # Data cleaning
    df.columns = ["Time", fobj_name]
    # Remove time duplicates
    df.drop_duplicates(subset="Time", inplace=True)
    # Sort values
    df.sort_values(by="Time", inplace=True)
    # Return matrix
    return df


def read_dmdts(case_path, tank, pool_length=0.03):
    """ Reads interfacial and wall evaporation rates from an OpenFOAM
    simulation case. These rates were computed using volAverage
    functionObjects defined in system/fvsolutions.

    inputs:
        case_path(string): full path of the case

        tank(tank): analytical solutions storage tank

        pool_length(float): length of the liquid pool used for the simulation

    returns:
        dmdt_df(pandas.DataFrame): evaporation rates in kg/h
        as a function of simulation time in seconds.

    """

    # Write function object names
    # volFieldValue, op. volAverage f.obj defined in system/controlDict
    idmdt_name = "idmdt_average"
    wdmdt_name = "wdmdt_average"

    # Concatenate dmdt results for each simulation interval
    # Interfacial evaporation rate
    df_i = concat_of_fobjs(case_path, idmdt_name)
    # Wall evaporation rate
    df_w = concat_of_fobjs(case_path, wdmdt_name)

    # Define pool length
    vap_volume = tank.V * (1 - tank.LF + pool_length)
    print("Vapour volume = %.2f m^3" % vap_volume)

    # Calculate evaporation rate
    dmdt_df = df_i.copy()
    dmdt_df.drop(columns="idmdt_average", inplace=True)
    # Convert kg/s to kg/h
    dmdt_df["dmdt"] = (
        3600
        * vap_volume
        * (df_i["idmdt_average"].values + df_w["wdmdt_average"].values)
    )
    print(
        "Average interfacial evaporation rate = %.3f "
        % (3600 * vap_volume * df_i["idmdt_average"].mean())
    )
    print(
        "Average wall evaporation rate = %.3f "
        % (3600 * vap_volume * df_w["wdmdt_average"].mean())
    )

    return dmdt_df


def evap_analytical_test(dmdt_df, evap_an, save_path=None):
    """ Plots OpenFOAM reactingTwoPhaseEulerFoam evaporation
    rate obtained from idmdt and wdmdt function objects
    alongside with the analytical solution for the
    evaporation of pure cryogens when the vapour to
    liquid heat transfer rate is neglected

    inputs:
        dmdt_df(pandas DataFrame): output dataframe of
        read_dmdts with idmdt and wdmdt combined as a
        single evaporation rate in the 'dmdt' column.

        evap_an(float): analytical solution for the
        evaporation rate in kg / h, normally
        obtained from TANK.b_l_dot*3600.

    outputs:
        None: evaporation rate validation test.
    """
    plt.figure(figsize=[6, 6])
    t = dmdt_df["Time"].values
    plt.plot(dmdt_df["Time"], dmdt_df["dmdt"], label="Multiphase CFD")
    plt.hlines(
        evap_an,
        dmdt_df["Time"].iloc[0],
        dmdt_df["Time"].iloc[-1],
        linestyle="--",
        label="analytical",
    )

    # Set labels and aesthetics
    plt.xlabel("Time / s", size=13)
    plt.ylabel("Evaporation rate / kg / s", size=13)

    plt.xlim(t[0], t[-1])

    plt.title("8m$^3$, LF = 0.3, U.relax = 0.05", size=14)
    # Set ticks size
    plt.xticks(size=12)
    plt.yticks(size=12)
    plt.legend(loc="lower right", fontsize=13)
    if save_path is not None:
        plt.savefig(save_path)
    plt.show()


def plot_resample(dmdt_df, resample="1s"):
    """ Plot a resampling of the evaporation rate
    to remove numerical oscillations

    inputs:
        dmdt_df(pandas DataFrame):
            DataFrame produced by the function read_dmdts
            which reads the evaporation rate postprocessing
            objects idmdt/wdmdt in an OpenFOAM case

        resample (string): Time like string for
        the pandas.series.resample() function

    returns:
        None: plot with the resampled/time averaged
        evaporation rate.

    """
    last_dmdt = dmdt_df
    # last_dmdt.set_index('Time', inplace=True)
    dmdt_ts = last_dmdt.set_index(pd.to_timedelta(last_dmdt["Time"], unit="s"))
    dmdt_ts.resample(resample).mean().plot(x="Time", y="dmdt")
