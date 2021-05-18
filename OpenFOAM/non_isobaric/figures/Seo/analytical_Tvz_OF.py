# Reconstruct analytical solution for vapour temperature from OpenFOAM results
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import sys

# Source CRYODIR
sys.path.append(os.environ["CRYODIR"])
# User defined functions
from postProcessing import concat_of_fobjs

# Import analytical solutions
from analytical_solutions import Tank, cryogens_init, Q_VL, Tv_avg, Tv_plot


def analytical_Tvz(df_an, tank):
    """ 
    Reconstruct analytical solution for vapour temperature from OpenFOAM results
    
    Inputs:
        Tvz_fname(string): filename of the file with  table that contains
        (Time, n_evap, V_vap, P) from OpenFOAM simulations. 

    Returns:
        z_arr(numpy.array): vapour length for each time-step

        temp_arr(numpy.array): Vapour temperature for each timestep

    """
    z_arr = []
    temp_arr = []

    n_rows = df_an.shape[0]
    for i in range(n_rows):
        tank.cryogen.rho_V = df_an.loc[i, "rho"]
        tank.cryogen.k_V = df_an.loc[i, "k_V"]
        tank.k_V_roof = tank.cryogen.k_V
        tank.cryogen.T_sat = df_an.loc[i, "T_sat"]
        tank.LF = 1 - df_an.loc[i, "V_vap"] / tank.V
        z_an, temp_an = Tv_plot(tank)
        z_arr.append(z_an), temp_arr.append(temp_an)
    return z_arr, temp_arr


def antoine(A, B, C, P):
    return B / (A - np.log10(P / 1e5)) - C


def dataprep_Tvz(Tvz_fname, A=3.7362, B=264.651, C=-6.788):
    # Source CFD results dataframe
    df_an = pd.read_csv(Tvz_fname)
    print("Original")
    print(df_an)
    # Create density column
    df_an["rho"] = df_an["n_evap"] / df_an["V_vap"]
    # Define gas constant
    R = 8.3145  # J mol K^-01
    # Evaluate average vapour temperature assuming ideal gas
    df_an["Tv_avg"] = df_an["P"] / (df_an["rho"] * R)
    # Calculate nitrogen vapour thermal conductivity
    k_V_poly = np.flip(np.array([-1.02395e-3, 1.12716e-4, -9.13665e-8, 5.17227e-11]))
    df_an["k_V"] = np.polyval(k_V_poly, df_an["Tv_avg"])
    df_an["T_sat"] = antoine(A, B, C, df_an["P"])

    print("Extended")
    print(df_an)

    # Print resulting dataframe
    dest_name = Tvz_fname[: Tvz_fname.find("analytical")]
    df_an.to_csv(dest_name + "analytical_Tvz.csv")

