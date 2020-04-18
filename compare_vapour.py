""" Compare outlet velocities and temperature profiles
between MATLAB and OpenFOAM 2D vapour CFD simulations.

This script is an interface to the function compare_cryo """
from postProcessing import compare_cryo

# compare_cryo(case_name="LF_97_80m3_5mm/", Tvz_name="T.", plot_title="80m$^3 $, LF=0.97")

compare_cryo(
    case_name="LF_30_coarse_32p/", Tvz_name="Tv.", plot_title="8m$^3 $, LF=0.30"
)

# compare_cryo(case_name="LF30_QVL/", Tvz_name="Tvz_",
#              plot_title="Test Tube, LF=0.30")
