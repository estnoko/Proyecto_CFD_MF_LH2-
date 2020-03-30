import pandas as pd
import numpy as np
def source_Tvz_CFD(Tvz_path, Tvz_fnames, T_label='T'):
    """ Creates pandas dataframes from .csv files obtained
    from the paraview postprocessing of OpenFOAM simulations.
    These .csv files must represent one-dimensional temperature
    profiles 
    
    Inputs:
    Tvz_path: path of the directory where the Tvz*.csv files are
    Tvz_fnames: A required input for the time
    T_label: T for single phase, T.gas for multiphase euler-euler simulations

    Returns:
    chi: vapour length z
    Tvz_arr: [n_z, len(Tvz_fnames)] array with the temperature profiles.
    Each columns is associaties with a time-step / Tvz_fname

    """
    Tvz_arr = [] # Create empty vapour temperature array

    for i in Tvz_fnames:
        Tv = pd.read_csv(Tvz_path+i) 
        Tvz_arr.append(Tv[T_label]) # Use T.gas for multiphase simulations
    chi = Tv['arc_length']

    Tvz_arr = np.array(Tvz_arr)

    return chi, Tvz_arr 