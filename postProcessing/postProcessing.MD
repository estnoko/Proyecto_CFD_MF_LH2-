# cryo-foam postProcessing suite

The main purpose of cryo-foam is to blend the computational efficiency of
OpenFOAM with elegant, readable python interfaces. These interfaces increase
the productivity of the researcher who wants to answer scientific questions
from the OpenFOAM simulation results. Many of these post-processing routines
are also used for testing a case / software.

## Calculate the outlet mass flow rate
The pipeline to calculate the outlet mass flow rate in compressible simulations
is not straightforward. By default, OpenFOAM doesn't provide this value. Instead,
it is required to use the script [postProc](../OpenFOAM/scripts/postProc_singlephase),
which is a wrapper of `postProcess -func flowRatePatch(name=patchname)`. This produces
a `v_out.csv` file on the case directory, which contains the volumetric outlet flowrate.

1. `cd` to case directory where the simulation is already completed.
2. `postProc_singlephase` reads case_dir/%d and creates case_dir/v_out.csv.
3. `case_init` copy singleGraph utilities to system/. It is likely that the line coordinates on the singleGraph* files will need to be modified to adjust to the geometry and mesh of the case.
4. `postProcess -func singleGraph` creates T(z,r=0) files in the postProcessing directory.
5. `merge_Txy` is a bash wrapper of `merge_Txy.py` that reads case_dir/%d/T and creates case_dir/T%d.csv files.
6. `create_BOG` is a bash wrapper of `create_bog.py` that reads case_dir/*.csv and creates case_dir/BOG.csv file.

## Calculate the vapour to liquid heat transfer rate, Q_VL

`create_qvl` is a bash wrapper of `create_qvl.py` script that postProcess grad(T) at the vapour-liquid interface and writes Q_VL(t) on Q_VL.csv and Q_VL(r,t) on Q_VL_r.csv

Validation:
OpenFOAM has a density calculator integrated which will be used in a newer version to validate density calculation.