"""
Routines to source experimental and model data
"""
import pandas as pd

# Source CRYODIR
import os
import sys
import subprocess
import re
import numpy as np
sys.path.append(os.environ["CRYODIR"])

# User defined functions
from postProcessing import concat_of_fobjs


def get_lasttime(casedir):
    """
    Obtain the latest simulation time as a string

    Inputs:
        casedir(string): full path of OpenFOAM case directory
    
    Outputs:
        last_tiime(string): string conversion of last time in seconds
    """
    dirnames = os.listdir(casedir)
    write_times = [int(s) for s in dirnames if s.isdigit()]
    last_time = str(max(write_times))
    return last_time


def source_p_exp(
    filename, exp_path,
):
    """
    Source experimental pressure data from previously
    prepared .csv file.

    The .csv file must have a column header with the title 't'
    to represent time in seconds, and 'P' to represent pressure in Pa.

    Example: os.environ["CRYODIR"] + "/validation/non_isobaric/Kang_2018_LN2/exp_data/"

    Inputs:
        filename(string): name of the file to be sourced
        exp_path(string): full path of the directory with the experimental data
    
    Outputs:
        t_exp(np.array): experimental time / s^-1
        
        p_exp(np.array): experimental pressure / Pa
        
    """
    df_exp = pd.read_csv(exp_path + filename)
    t_exp = df_exp["t"].values
    p_exp = df_exp["P"].values
    return t_exp, p_exp


def source_p_mod(casedir, fobj_name="p_average"):
    """
    Source simulation average pressure obtained with
    OpenFOAM postprocess volFieldValue function object. 

    Inputs:
        casedir(string): full path of the case directory

        fobj_name: name of the function object in the controlDict dictionary.
        This will create the folder fobj_name in casedir, "casedir/fobj_name". 
        Inside this directory, the 0/volFieldValue.dat file will store all pressure
        data from the beginning until the end of the simulation

    Outputs:
        
        t_mod(np.array): Time vector used by the model / s^-1
        
        p_mod(np.array): Pressure predicted by the model / Pa
    """
    df = concat_of_fobjs(casedir, fobj_name)
    t_mod = df["Time"].values
    p_mod = df["p_average"].values
    return t_mod, p_mod


def source_tv_exp(filename, exp_path, height, LF):
    """
    Source experimental vapour temperature

    Inputs:

        filename(string): name of the file .csv file to be sourced.
        This file must have column headers following this convention:
            'z': height of the points where the temperature was sampled with
            thermocouples / m
            'T_XX': where XX is the number of minutes after the beginning of the
            evaporation. Use just 'T' for the initial conditions.
        
        exp_path(string): full path of the directory with the experimental data
        
        height(float): height of the cylindrical storage tank
        
        LF(float between 0 and 1): initial liquid filling (V_L0/V_T)
    
    Outputs:
        z_exp (np.array): temperature sampling vertical locations / m
        Tv_exp (np.array): matrix with vapour temperature profiles, each
        row is a thermocouple and each column a timestep.

    """
    # Source experimental data
    df = pd.read_csv(exp_path + filename)


    # Initialize array with experimental vertical temperature profile
    Tv_exp = []
    z_exp_arr = []
    # Extract only the columns with temperature and build a matrix.
    
    # Counter to move through the LF array
    LF_count = 0

    for col_name in df.columns:
        if "T" in col_name:
                # Include column separated
            df["phase"] = "liquid"
            
            if type(LF) is float:
                df["phase"][df.loc[:, "z"] / height > LF] = "vapour"
            else:
                df["phase"][df.loc[:, "z"] / height > LF[LF_count]] = "vapour"
                
            
            z_exp = df.loc[df["phase"] == "vapour"].loc[:, "z"]
            # Change vertical coordinate to put 0 at the origin.
            # This is equivalent to displacing the interface.
            if type(LF) is float:
                z_exp = z_exp - height * LF
                z_exp_arr = z_exp
                
            else:
                # Append the experimental z-values array
                z_exp = z_exp - height * LF[LF_count]
                z_exp_arr.append(z_exp)
                LF_count = LF_count+1
            
            Tv_exp.append(df.loc[df["phase"] == "vapour"].loc[:, col_name].values)

    return z_exp_arr, Tv_exp


def source_tl_exp(filename, exp_path, height, LF):
    """
    Source experimental liquid temperature

    Inputs:

        filename(string): name of the file .csv file to be sourced.
        This file must have column headers following this convention:
            'z': height of the points where the temperature was sampled with
            thermocouples / m
            'T_XX': where XX is the number of minutes after the beginning of the
            evaporation. Use just 'T' for the initial conditions.
        
        exp_path(string): full path of the directory with the experimental data
        
        height(float): height of the cylindrical storage tank
        
        LF(float between 0 and 1): initial liquid filling (V_L0/V_T)
    
    Outputs:
        z_exp (np.array): temperature sampling vertical locations / m
        Tl_exp (np.array): matrix with liquid profiles, each
        row is a thermocouple and each column a timestep.
    """
    # Source experimental data
    df = pd.read_csv(exp_path + filename)

    # Include phase column to facilitate plotting
    df["phase"] = "liquid"
    # debug print
    # print(df)
    df["phase"][df.loc[:, "z"] / height > LF] = "vapour"

    # Create empty liquid temperature array
    Tl_exp = []

    # Extract vertical dimension
    z_exp = df.loc[df["phase"] == "liquid"].loc[:, "z"].values

    # Extract only the columns with temperature

    for col_name in df.columns:
        if "T" in col_name:
            Tl_exp.append(df.loc[df["phase"] == "liquid"].loc[:, col_name].values)

    return z_exp, Tl_exp


def source_tv_mod(casedir, height, LF, times=None):
    """
    Sources vapour temperature from OpenFOAM buoyantBoussinesqPvapFoam
    simulations. The vapour temperature is stored in each case directory
    as a 2-column .CSV file. This output is unique to source code modifications
    to buoyantBoussinesqPvapFoam.

    Inputs:
        casedir(string): case directory full path

        height(float): tank height necessary to convert dimensionless height
        to physical height.

        LF(float): initial liquid filling

        times [list of strings]: Include all relevant timesteps in seconds as strings
        excluding the initial time. For example, times = ['1200', '2400', '3600]
    """
    if times is not None:
        # Create empty spatial and vapour temperature arrays
        z_mod = []
        temp_mod = []

        for time in times:
            temp_df = pd.read_csv(
                casedir + "/" + time + "/vap_temp.csv", skiprows=2)
            z_df = pd.read_csv(
                casedir + "/" + time + "/vap_mesh.csv", skiprows=2)

            z = z_df.iloc[:-1, 0].values

            # Remove last bracket
            z = z.astype(float)

            # Append dimensionless height

            z_mod.append(z / max(z) * height * (1 - LF))
            # Append dimensionless temperature
            temp_mod.append(temp_df.iloc[:-1, 0].values.astype(float))
    else:
        last_time = get_lasttime(casedir)
        temp_df = pd.read_csv(
            casedir + "/" + last_time + "/vap_temp.csv", skiprows=2, nrows=100
        )
        z_df = pd.read_csv(casedir + last_time + "/vap_mesh.csv", skiprows=2, nrows=100)
        # Temperature re-scaling*
        z = z_df.iloc[:, 0].values
        z_mod = z / max(z) * height * (1 - LF)
        temp_mod = temp_df.iloc[:, 0].values

    return z_mod, temp_mod


def source_tl_mod(casedir, height, LF, times=None):
    """
    Sources liquid temperature from OpenFOAM buoyantBoussinesqPvapFoam
    simulations. The liquid temperature is obtained using the singleGraph
    function object. This creates a 2-column .csv file stored in 
    casedir/postProcessing/timestep/line_T.xy for each timestep.
    
    This output is unique to source code modifications
    to buoyantBoussinesqPvapFoam.

    Inputs:
        casedir(string): case directory full path

        times [list of strings]: Include all relevant timesteps in seconds as strings
        excluding the initial time. For example, times = ['1200', '2400', '3600]
    
    Outputs:
        z_mod(np.array): vertical coordinate of liquid temperature sampling
        obtained with the model.

        Tlz_mod(np.array): liquid temperature array where each row
        represents a position and each column a timestep in times.
    """
    if times is not None:
        # Create empty spatial and vapour temperature arrays
        z_mod = []
        Tlz_mod = []
        # Source liquid temperature profiles obtained with the OF postProcess -func singleGraph
        for time in times:

            # Define the path to read the temperature
            temperature_path = casedir + "/postProcessing/singleGraph/" + time + "/line_T.xy"

            # Correct filename for OF2206 versions
            if os.path.isfile(temperature_path) is not True:
                # In OF 2206 the singleGraph function object outputs a .CSV
                temperature_path = casedir + "/postProcessing/singleGraph/" + time + "/line_T.csv"
                if os.path.isfile(temperature_path) is not True:
                    raise Exception("The file containing the modelled liquid temperature profile doesn't exist")
                Tlz_half = pd.read_csv(temperature_path)
            else:
                Tlz_half = pd.read_csv(
                temperature_path,
                sep= "\t",
                header=None,
            )

   
            #Tlz_half = pd.read_csv(
            #    temperature_path,
            #    sep= "\t",
            #    header=None,
            #)
            z = Tlz_half.iloc[:, 0].values
            # Append dimensionless height

            z_mod.append(z / max(z) * height * (LF))
            # Append dimensionless temperature
            Tlz_mod.append(Tlz_half.iloc[:, 1].values)
    else:
        last_time = get_lasttime(casedir)
        try:
            Tlz_half = pd.read_csv(
                casedir + "/postProcessing/singleGraph/" + last_time + "/line_T.xy",
                sep="\t",
                header=None,
            )
        except:
            Tlz_half = pd.read_csv(
            casedir + "/postProcessing/singleGraph/" + last_time + "/line_T.csv",
            sep="\t",
            header=None,
            )
        z_mod = Tlz_half.iloc[:, 0].values
        Tlz_mod = Tlz_half.iloc[:, 1].values
    return z_mod, Tlz_mod


# Read transport properties to get the substring
# to replace the value of eta_evap
def of_update_dict(casedir, x):
    """
    Update entries in an OpenFOAM dictionary. In the initial version,
    this will only 

    Inputs:
        casedir(string): full path of the OpenFOAM case directory
        entry_names: name of vales to be updated
        x: values to be updated
            # x[0]: eta_evap
            # x[1]: U_dry and U_roof
    
    Returns:
        None: updates casedir/transportProperties dictionary
    """
    # U_names = ["U_L", "U_dry", "U_roof", "U_bot"]
    U_names = ["U_dry", "U_roof", "U_bot"]

    # Create empty list of U values
    subs_U = []
    U_lines = []
    pattern = re.compile("eta_evap")

    # Store contents of the file
    with open(casedir + "/constant/transportProperties", "r") as file:
        f = file.read()

    with open(casedir + "/constant/transportProperties", "r") as file:
        # Store transport properties file
        for line in file:
            for match in re.finditer(pattern, line):
                eta_line = line
                eta = line.split()[1]

            for U_name in U_names:
                for match in re.finditer(U_name, line):
                    U_lines.append(line)
                    subs_U.append(line.split()[1])

    # debug prints
    # print(eta_line)
    # print(subs_U)
    # print(U_lines)

    # Replace new guess of eta_evap
    new_eta_line = eta_line.replace(eta, str(x[0]) + ";")
    new_U_lines = []

    # Update overall heat transfer coefficients
    for idx, U_line in enumerate(U_lines):
        new_U_lines.append(U_line.replace(subs_U[idx], str(x[1]) + ";"))

    # debut prints
    print(new_eta_line)
    print(new_U_lines)
    # print(subs_eta)

    # Writing to file
    with open(casedir + "/constant/transportProperties", "w") as file:
        # Replace eta_evap
        f = f.replace(eta_line, new_eta_line)
        # Replace overall heat transfer coefficients
        for idx, U_line in enumerate(U_lines):
            f = f.replace(U_line, new_U_lines[idx])

        file.write(f)

    return

def itv_mod(zv_exp, zv_mod, tv_exp):
    '''
    Find vapour temperature 2nd degree polynomial
    interpolation for initial conditions

    Inputs:
        zv_exp (np.array): vertical position of the thermocouple
        readings for non-isobaric evaporation

        tv_exp (np.array): experimental vapour temperature

        zv_mod (np.array): vapour mesh
    
    Returns:
        p: 2nd degree polynomial coefficients used with numpy polyval.
        note: np.flip(p) is required to obtain k_0, k_1 and k_2 for OpenFOAM
        simulations

        tv_interp: interpolated vapour temperature
    '''
    p = np.polyfit(zv_exp, tv_exp[0],2)
    tv_interp = np.polyval(p, zv_mod[1])

    # Dimensionless polynomial parameters
    print("Dimensionless parameters")
    # zv_exp = 0 at the vapour liquid interface. Hence the dimensionless length is
    zeta_exp = zv_exp/(max(zv_exp))
    p_dimless = np.polyfit(zeta_exp, tv_exp[0], 2)
    # Print OpenFOAM coefficients
    print("OpenFOAM dimensionless parameters")
    for i in range(len(np.flip(p_dimless))):
        print("k_%.0f = %.4f" % (i, np.round(np.flip(p_dimless)[i],4)))

    return p, tv_interp