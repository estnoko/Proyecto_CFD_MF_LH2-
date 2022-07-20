# Import modules
import pandas as pd
import os
import sys
import matplotlib.pyplot as plt
import numpy as np

# Source CRYODIR
sys.path.append(os.environ["CRYODIR"])
# User defined functions
from postProcessing import concat_of_fobjs


def source_p_exp(
    filename,
    exp_path=os.environ["CRYODIR"] + "/validation/non_isobaric/Seo_2010_LN2/exp_data/",
):
    df_exp = pd.read_csv(exp_path + filename)
    t_exp = df_exp["Time_min"].values * 60
    p_exp = df_exp["Pressure_Pa"].values
    return t_exp, p_exp


import subprocess

return_code = subprocess.call("ls")
print(return_code)

# Source exp data
t_exp, p_exp = source_p_exp("Seo_LF70_2.5W_exp.csv")

# Source model data


def eta_u_fobj(x):
    """
    Objective function to minimize the error in
    pressure, vapour temperature and liquid temperature

    x: np.array
        x[0]: evaporative fraction eta_w
        x[1]: overall heat transfer coefficient U
    """
    # Get current working directory
    cwd = os.getcwd()

    # Read pressure function object
    df = concat_of_fobjs(cwd, fobj_name="p_average")

    # Extract time and pressure
    t_mod = df["Time"].values
    p_mod = df["p_average"].values

