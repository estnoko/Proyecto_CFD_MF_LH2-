"""
Evaporation test
Documentation on OpenFOAM extended guide
https://www.openfoam.com/documentation/guides/latest/api/classFoam_1_1ThermalPhaseChangePhaseSystem.html#a70ec2e82a8e77d7a0d9e0de2313dcd9a

Pre-requisites:

1. Run paraview on the case folder
2. Select wDmdt, iDmdt, wMDotL
3. Select internalMesh
4. Apply filter integrate variables. Select cell values.
5. Apply plot data over time
6. Save data as .csv. Select 6 dp precision. Don't write each time-step, as this
   is generated automatically

 and produce the file evap_data0.csv
in the case directory.

"""

# Append cryo-foam to import analytical solutions
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

sys.path.append("/home/felipe/cryo-foam/")
from analytical_solutions import create_test_tube, cryogens_init, Tv_plot, Tank

# Input checking
if len(sys.argv) < 2:
    raise Exception(
        """Provide paraview.csv filename.
        usage: python evap_test.py filename.csv"""
    )

pv_filename = sys.argv[1]

# Import packages

# Initialize tank
test_tube_an = create_test_tube(LF=0.3)
# Set cryogen
test_tube_an.cryogen = cryogens_init.methane_init()
# Get evaporation rate
test_tube_an.Q_b_fixed = 0


df = pd.read_csv(pv_filename)
# Volume integral of mass flow rate
fig, axes = plt.subplots()
# Extract time
time = df["Time"].values

# Interfacial mass transfer rate
idmdt = df["avg(iDmdt.gasAndLiquid)"].values * 360 / 2.5
# Wall mass transfer rate
wdmdt = df["avg(wDmdt.gasAndLiquid)"].values * 360 / 2.5
# Wall heat transfer rate
wMDotL = df["avg(wMDotL.gasAndLiquid)"].values * 360 / 2.5
# Analytical evaporation rate
dmdt_an = test_tube_an.b_l_dot
# dmdt calculated using paraview

dmdt = idmdt + wdmdt

axes.plot(time, dmdt, color="dodgerblue", label="dmdt: total")
axes.plot(time, wdmdt, color="dodgerblue", linestyle="--", label="wdmdt: wall")
axes.plot(time, idmdt, color="dodgerblue", linestyle="-.", label="idmdt: interface")
plt.hlines(test_tube_an.b_l_dot, time[0], time[-1], linestyle="--", label="analytical")

plt.xlabel("Time / s")
plt.ylabel("Evaporation rate / kg s$^{-1}$")
plt.xlim(time[0], time[-1])
# axes.yaxis.set_major_formatter(plt.FormatStrFormatter("%.2E"))
axes.legend()
print("Wall heat ingress over mass flow rate = %.3f J/kg" % np.mean(wMDotL / wdmdt))


# These values are not extremely consistent
# Is paraview using faulty algorithms to calculate averages?
# Paraview averages will be compares with the results provided through
# postprocessing function objects

# Set appropriate formatter
# ax.yaxis.set_major_formatter(plt.FormatStrFormatter("%.1E"))
plt.savefig("idmdt.png")
