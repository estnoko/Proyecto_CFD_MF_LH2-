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

sys.path.append("/home/felipe/cryo-foam/")
from analytical_solutions import create_small, cryogens_init
from postProcessing.evap_test import multiphase_dmdt

# Input checking
if len(sys.argv) < 2:
    raise Exception(
        """Provide paraview.csv filename.
        usage: python evap_test.py filename.csv"""
    )

PV_FILENAME = sys.argv[1]

# Initialize tank
TANK = create_small(LF=0.30)
# Set cryogen
TANK.cryogen = cryogens_init.methane_init()
# Remove bottom heat ingress
TANK.Q_b_fixed = 0

PLOT_TITLE = "8m$^3$, LF = 0.97, Multiphase"

multiphase_dmdt(PV_FILENAME, TANK.b_l_dot, PLOT_TITLE)
