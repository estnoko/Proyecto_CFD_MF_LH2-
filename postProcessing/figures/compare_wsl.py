""" Compare outlet velocities and temperature profiles
between MATLAB and OpenFOAM 2D vapour CFD simulations.
This script is an interface to the function compare_cryo """

import sys

sys.path.append("D:/Dropbox/weathering/CryoFoam")

from postProcessing import compare_cryo, analytical_Tvz

results_path = "D:/Dropbox/weathering/results/vapour/analytical/"
case_name = "LF_97_wsl/"
analytical_Tvz(dest=(results_path + case_name))
compare_cryo(case_name=case_name, Tvz_name="T.", plot_title="8m$^3 $, LF=0.97")
