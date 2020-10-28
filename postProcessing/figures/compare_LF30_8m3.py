""" Compare outlet velocities and temperature profiles
between MATLAB and OpenFOAM 2D vapour CFD simulations.

Used for a figure in Huerta and Vesovic (2020) 
CFD modelling of the isobaric evaporation of cryogenic liquids in storage tanks


This script is an interface to the function compare_cryo """

import sys
import os

sys.path.append(os.environ["CRYODIR"])
from postProcessing import compare_cryo, analytical_Tvz, plot_temp_vap
from analytical_solutions import create_small, cryogens_init, Tv_plot

results_path = "/mnt/d/Dropbox/weathering/results/vapour/analytical/"
case_name = "LF_30_coarse_32p/"

# Initialize storage tank and cryogens for the calculation of analytical vapour
# temperature profile
SMALL_TANK = create_small(LF=0.3)
SMALL_TANK.roof_BC = "Neumann"
METHANE = cryogens_init.methane_init()
analytical_Tvz(tank=SMALL_TANK, cryogen=METHANE, dest=(results_path + case_name))
# Create
compare_cryo(
    case_name="LF_30_coarse_32p/",
    Tvz_name="T",
    plot_title="8m$^3 $, LF=0.30",
    analytical=True,
)
# Plot average vapour temperature
plot_temp_vap(
    case_dir="LF_30_coarse_32p",
    results_path="/mnt/d/Dropbox/weathering/results/vapour/",
)
