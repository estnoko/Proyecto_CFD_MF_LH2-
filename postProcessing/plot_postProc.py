from .plot_valid_vout import plot_valid_vout
import pandas as pd
import os
import subprocess

def plot_postProc(case_path, case_name, v_z, update=False, flowrate="volumetric"):
    """ Plot the outlet massflow against time based on
    postProc utility output on a case
    Inputs:
    case_path: absolute path of the case where the postProc utility was run
    case_name: name of the case that is being studied
    flowrate: 'volumetric' or 'mass'
    """
    
    if update == True:        
        # Get current directory
        cwd = os.getcwd()
        # Update outlet flux
        os.chdir(case_path)
        subprocess.call('postProc')
        # Return to the current directory
        os.chdir(cwd)
    
    # Read the generated DataFrame
    df = pd.read_csv(case_path+'v_out.csv')
    # Create the plot
    plot_valid_vout(df['Time'],df['v_out'], v_z, case_name = case_name, flowrate=flowrate)

    v_num = df['v_out'].iloc[-1] # Define outlet velocity at the latest time of the OpenFOAM simulation
    v_dev = 100* (v_num-v_z)/v_z # Calculate the percentage deviation of the velocity
    if flowrate == "volumetric":
        print("The percentage deviation in outlet velocity at the latest time is = %.2f %%" % v_dev)
    else:
        print("The deviation in outlet mass flux at the latest time is = %.2f %%" % v_dev)
    
    return df['v_out'], df['Time']