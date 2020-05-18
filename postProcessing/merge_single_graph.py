""" merge single graph """
import shutil
import os
import sys
import numpy as np
import pandas as pd

# IDX = sys.path[0].find("CryoFoam")
# CRYO_PATH = sys.path[0][0:IDX] + "CryoFoam/"
sys.path.append(os.environ["CRYODIR"])
from analytical_solutions import cryogens_init


def merge_single_graph(filename="line_T.xy"):
    """Move and rename output files from
    postProcessing -func singleGraph """

    # This function needs to be run
    # from the case directory where the outputs of
    # postProcessing -func singleGraph are stored
    postproc_path = "postProcessing/singleGraph/"
    line_dirnames = os.listdir(postproc_path)
    root_dir = os.getcwd().split("/")[-1]
    try:
        os.mkdir(root_dir)
    except (FileExistsError):
        pass

    for i in line_dirnames:
        src = postproc_path + i + "/" + filename
        dest = "T" + i + ".csv"
        shutil.copy(src, root_dir + "/" + dest)


def create_bog(root_dir=None, cryogen=None):
    """Calculates BOG rate from OpenFOAM postprocessed
    simulation outputs.

    parameters:
        root_dir(string):
            directory of the OpenFOAM simulation.
            If no root_dir is provided, root_dir is set to
            the current working directory

        cryogen(Cryogen):
            See analytical_solutions.Cryogen class
            If no cryogen is provided, the cryogen is set
            to pure methane.
    
    returns:
        None: writes a root_dir/BOG.csv file
        which columns are:

        Time(float): Simulation time / seconds

        v_out(float): Outlet volumetric flow rate / m^3 s^-1

        Height(float): Vapour height / m

        T_BOG(float): Boil-off gas temperature / K

        rho(float): Vapour ideal gas density / kg m^-3

        BOG(float): Boil-off gas rate / kg s ^-1


    To succesfully run this function, the case in root_dir must
    be solved and postprocessed following the pipeline:

    1. Run solver and save results on casedir/%d* directories
    2. Run postProc_singlephase or similar to calculate v_out.csv
    3. Run merge_Txy: this will
        3.1 Calculate vertical T profile below the axis using
        OpenFOAM postProcess -func singleGraph
        3.2 Save ill-formated temperature profiles
        3.3 Call merge_single_graph to produce T%d.csv files
        3.4 Call merge_single_graph will call this function

    """
    if root_dir is None:
        root_dir = os.getcwd().split("/")[-1]

    if cryogen is None:
        cryogen = cryogens_init.methane_init()

    filenames = []

    [
        filenames.append(root_dir + "/" + filename)
        for filename in os.listdir(root_dir)
        if filename[0] == "T"
    ]
    time = []
    z_max = []
    temp_bog = []
    # Create time, height and temperature arrays
    for i in filenames:  # exclude vdot.csv file
        try:
            height_m, temp_m = pd.read_csv(i, sep="\t", header=None).iloc[-1]
        except pd.errors.EmptyDataError:  # Skip corrupted T.csv data
            continue

        z_max.append(float(height_m))
        temp_bog.append(float(temp_m))
        # Convert time into float and append to t
        time.append(float(i[i.find("/T") + 2 : i.find(".csv")]))
    temp_bog = np.array(temp_bog)

    df_bog = (
        pd.DataFrame({"Time": time, "Height": z_max, "T_BOG": temp_bog})
        .sort_values(by="Time")
        .reset_index(drop=True)
    )

    # postProc_singlephase produces mass fluxes and mass flow rates
    mdot_bog = pd.read_csv(root_dir + "/v_out.csv")
    mdot_bog = mdot_bog.merge(right=df_bog, how="left", on="Time")
    # Append density to the clean dataset
    mdot_bog["rho"] = cryogen.rho_ig(mdot_bog["T_BOG"])

    # Calculate evaporation rate and inlet velocities
    # If v_in.csv exists. try to include it into BOG.csv
    try:
        m_dot_in = pd.read_csv(root_dir + "/v_in.csv")
        # Calculate volumetric flow rate
        mdot_bog["v_in"] = -m_dot_in["v_out"] / mdot_bog["rho"][1]
        # Calculate inlet velocity
        mdot_bog["velocity_in"] = -m_dot_in["velocity"] / mdot_bog["rho"][1]
    except FileNotFoundError:
        pass

    m_dot_in = pd.read_csv(root_dir + "/v_in.csv")
    # Calculate volumetric flow rate
    mdot_bog["v_out"] = mdot_bog["v_out"] / mdot_bog["rho"][1]
    # Calculate outlet velocity
    mdot_bog["velocity_out"] = mdot_bog["velocity"] / mdot_bog["rho"]

    # Left join can produce NaN values if the automatic T merge failed.
    # Imput NaN through backfill, taking the last value of temperature
    mdot_bog.fillna(method="bfill", inplace=True)

    # Calculate BOG
    mdot_bog["BOG"] = mdot_bog["rho"] * mdot_bog["v_out"]

    mdot_bog.to_csv(root_dir + "/" + "BOG.csv")

    print(mdot_bog)
