"""Generate v_in and v_out volumetric or mass flowrate files 
For overBuoyantPimpleDyMFoam, the fluxes produced by the 
OpenFOAM postProcessing utility outletFlowRate are massic"""
import os  # To interact with the bash shell
from read_flowRate import (
    read_log_flowrate,
    getPostprocPath,
)  # Automate the generation of v_out.csv

CASE_PATH = os.getcwd() + "/"  # Get current working directory
POST_PROC_PATH = getPostprocPath(CASE_PATH)

# Create v_in.csv and v_out.csv

read_log_flowrate(CASE_PATH, "outletFlowRate.log")
try:
    read_log_flowrate(CASE_PATH, "inletFlowRate.log")
except FileNotFoundError:
    pass

print(CASE_PATH)
