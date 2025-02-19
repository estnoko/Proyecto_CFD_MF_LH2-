'''
Vapour_volume creates a vapour volume vs time .CSV from
OpenFOAM case directories using the concat_of_fobjs 
utility.

Usage:
    1. Run the cases in LF_30, LF_50 and LF_80 navigating to their
    working directory and executing ./Allrun from the console.
    2. This will create a postProcessing and inside it all the
    functionObjects. For average objects, there will be a folder
    with the initial time. 
    3. Run `python3 vapour_volume.py` within a terminal from the neq_new_etawall
    directory. Check that python and the modules listed below are installed. 

'''
import os
import sys
import pandas as pd
import matplotlib.pyplot as plt

# Source CRYODIR
sys.path.append(os.environ["CRYODIR"])

# User defined functions
from postProcessing import concat_of_fobjs

# Source time and average function from OpenFOAM function objects
# Gets the average pressure as a default
def source_fobj(casedir, fobj_name="p_average"):
    df = concat_of_fobjs(casedir, fobj_name)
    t_mod = df['Time'].values
    p_mod = df[fobj_name].values
    return (t_mod, p_mod)

# Get the root directory of cryo-evap. This must be defined in ./bashrc
cryodir = os.environ.get('CRYODIR')

# Specify the relative path of the case directory
basedir = "/OpenFOAM/non_isobaric/singlephase/Kang/neq_new_etawall/"

dirnames = ["LF_30","LF_50", "LF_80"]

# Create time and vapour volume dataframe for each scenario
for dir in dirnames:
    # Use the concat of f_objects and source file to source the vapour volume
    t_mod, V_mod = source_fobj(cryodir + basedir + dir, fobj_name='V_vap')

    # Create a DataFrame with t_mod and V_mod
    df_vap_mod = pd.DataFrame({
        'Time': t_mod,
        'V_vap': V_mod
    })
    # Save the DataFrame to a CSV file
    df_vap_mod.to_csv('V_vap_mod_'+dir+'.csv', index=False)
