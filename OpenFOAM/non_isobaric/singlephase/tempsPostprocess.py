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

# Function to extract the time vector and field data from a function object
def source_fobj(casedir, fobj_name="p_average"):
    df = concat_of_fobjs(casedir, fobj_name)
    t_mod = df['Time'].values
    fobj_values = df[fobj_name].values
    return t_mod, fobj_values

# Get the root directory of cryo-evap. This must be defined in ./bashrc
cryodir = os.environ.get('CRYODIR')

# Specify the relative path of the case directory
basedir = "/OpenFOAM/non_isobaric/singlephase/Kang/neq_new_etawall/"

# List of case directories to process
#dirnames = ["LF_30", "LF_50", "LF_80"]
dirnames = ["LF_30", "LF_80"]
#dirnames = ["LF_30_fobj"]

# List of function objects to include (V_vap plus additional fields)
fobj_names = ["V_vap", "Tv_average", "T_roof", "Tl_average", "interfaceTemperature"]

# Loop over each case
for case in dirnames:
    # case_path = os.path.join(cryodir, basedir, case)
    case_path = cryodir + basedir + case
    # Initialize a dictionary to store columns. We'll use the time vector from the first function object.
    data = {}
    time_column = None
    
    # Loop over each function object name and add its data to the dictionary.

    for fobj in fobj_names:
        print("case paths", case_path)
        print("f obj", fobj)

        t_mod, fobj_values = source_fobj(case_path, fobj_name=fobj)
        
        print(fobj_values)
        # If the time column hasn't been set yet, store it.
        if time_column is None:
            time_column = t_mod
        else:
            # Optionally, you could check that the time vectors are identical.
            pass
        
        # Add the function object data to the dictionary.
        data[fobj] = fobj_values
    
    # Create a DataFrame with 'Time' as the first column and the fobj columns next.
    df_combined = pd.DataFrame(data)
    df_combined.insert(0, 'Time', time_column)
    
    # Save the combined DataFrame to a CSV file.
    output_filename = f"combined_fobjs_{case}.csv"
    df_combined.to_csv(output_filename, index=False)
    print(f"Saved {output_filename}")
