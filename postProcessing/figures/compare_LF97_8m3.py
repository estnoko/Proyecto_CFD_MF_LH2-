""" Compare outlet velocities and temperature profiles
between MATLAB and OpenFOAM 2D vapour CFD simulations.

This script is an interface to the function compare_cryo """

import sys
import os

sys.path.append(os.environ["CRYODIR"])
from postProcessing import compare_cryo, analytical_Tvz, plot_temp_vap
from analytical_solutions import create_small, cryogens_init, Tv_plot

results_path = "/mnt/d/Dropbox/weathering/results/vapour/analytical/"
case_name = "LF_97_coarse_8p/"

# Create non-default tank and methane
SMALL_TANK = create_small(LF=0.97)
SMALL_TANK.roof_BC = "Neumann"
METHANE = cryogens_init.methane_init()

analytical_Tvz(tank=SMALL_TANK, cryogen=METHANE, dest=(results_path + case_name))

compare_cryo(
    case_name=case_name, Tvz_name="T", plot_title="8m$^3 $, LF=0.97", analytical=True,
)

# Plot T_V_average and T_BOG
plot_temp_vap(
    case_dir="LF_97_coarse_8p",
    results_path="/mnt/d/Dropbox/weathering/results/vapour/",
)
