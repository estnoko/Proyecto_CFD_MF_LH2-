""" Compare outlet velocities and temperature profiles
between MATLAB and OpenFOAM 2D vapour CFD simulations.

This script is an interface to the function compare_cryo """

import sys
import os

sys.path.append(os.environ["CRYODIR"])
from postProcessing import compare_cryo, analytical_Tvz, plot_temp_vap
from analytical_solutions import create_80m3, cryogens_init, Tv_plot

results_path = "/mnt/d/Dropbox/weathering/results/vapour/analytical/"
case_name = "LF_97_80m3_5mm_U0019/"

# Create non-default tank and methane
MID_TANK = create_80m3(LF=0.97)
MID_TANK.roof_BC = "Neumann"
METHANE = cryogens_init.methane_init()

analytical_Tvz(tank=MID_TANK, cryogen=METHANE, dest=(results_path + case_name))

compare_cryo(
    case_name=case_name, plot_title="80m$^3 $, LF=0.97", analytical=True,
)

# Plot average vapour temperature
plot_temp_vap(
    case_dir="LF_97_80m3_5mm_U0019",
    results_path="/mnt/d/Dropbox/weathering/results/vapour/",
)

