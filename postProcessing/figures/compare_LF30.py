""" Compare outlet velocities and temperature profiles
between MATLAB and OpenFOAM 2D vapour CFD simulations.

This script is an interface to the function compare_cryo """

import sys

sys.path.append("D:/Dropbox/weathering/CryoFoam")
from postProcessing import compare_cryo, analytical_Tvz
from analytical_solutions import create_small, cryogens_init, Tv_plot

results_path = "D:/Dropbox/weathering/results/vapour/analytical/"
case_name = "LF_30_coarse_32p/"

# Create non-default tank and methane
small = create_small(LF=0.3)
small.roof_BC = "Neumann"
methane = cryogens_init.methane_init()

analytical_Tvz(tank=small, cryogen=methane, dest=(results_path + case_name))

compare_cryo(
    case_name="LF_30_coarse_32p/",
    Tvz_name="Tv.",
    plot_title="8m$^3 $, LF=0.30",
    analytical=True,
)
