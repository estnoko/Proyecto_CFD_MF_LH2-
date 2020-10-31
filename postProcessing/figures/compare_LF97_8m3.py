""" Compare outlet velocities and temperature profiles
between MATLAB and OpenFOAM 2D vapour CFD simulations.

This script is an interface to the function compare_cryo """

import sys
import os

sys.path.append(os.environ["CRYODIR"])
from postProcessing import compare_cryo, analytical_Tvz, plot_temp_vap, compare_BOG
from analytical_solutions import create_small, cryogens_init, Tv_plot

results_path = "/mnt/d/Dropbox/weathering/results/vapour/analytical/"
case_name = "LF_97_coarse_8p/"

# Create non-default tank and methane
SMALL_TANK = create_small(LF=0.97)
SMALL_TANK.roof_BC = "Neumann"
U = SMALL_TANK.d_i / SMALL_TANK.d_o * SMALL_TANK.U_L
# No bottom heat ingress
SMALL_TANK.set_HeatTransProps(U_L=U, U_V=U, T_air=288.15, Q_b_fixed=0, Q_roof=0)
# Initialize cryogen
METHANE = cryogens_init.methane_init()
SMALL_TANK.cryogen = METHANE

analytical_Tvz(tank=SMALL_TANK, cryogen=METHANE, dest=(results_path + case_name))

compare_cryo(
    case_name=case_name, plot_title="8m$^3 $, LF=0.97", analytical=True,
)

# Plot T_V_average and T_BOG
plot_temp_vap(
    case_dir="LF_97_coarse_8p",
    results_path="/mnt/d/Dropbox/weathering/results/vapour/",
)

compare_BOG(
    case_dir="LF_97_coarse_8p",
    results_path="/mnt/d/Dropbox/weathering/results/vapour/",
    tank=SMALL_TANK,
    v_r=0.03,
    U_corr=False,
    title=None,
)
