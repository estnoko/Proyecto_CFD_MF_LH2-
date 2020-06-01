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

## BOG Temperature and vapour average temperature

The function `plot_temp_vap` from the module postProcessing enables the plotting of the BOG temperature. The
BOG temperature data is generated automatically through the `create_BOG` step. 

Plotting the average vapour temperature in the same plot is also possible, but it requires either appending to the controlDict
the T_average function object, or the manual postprocessing of the case using paraview:

### T_average function object
The runTime_singlephase script in OpenFOAM/functionObjects contains useful function objects to create new fields
at runTime when executing overBuoyantPimpleDyMFoam. These functions objects are different from the pure postProcessing
function objects, such as `singleGraph` or `volFlowRateSurface`, because they can only be ran at runtime.

Although the function object `ddt` is well documented that it doesn't work when postProcessing, the `volFieldValue` function
object provides an erroneously constant value for the temperature field when run at postProcessing time using `overBuoyantPimpleDyMFoam -postProcess`.
In contrast, when run at runTime, it does calculate the correct average and stores the results in `caseDir/postProcessing/T_average/startTime/volFieldValue.dat`


### Manual postprocessing using Paraview

1. Open the file tank.foam or equivalent in the case directory where the solution is stored.
2. Select the filter "Plot data over time". This will create a plot with different summary statistics of the fields, among them the average vapour temperature.
3. Deselect all the fields except T (vapour temperature)
4. Go to File > Save > Save to file, and select *.csv format. Tick the box "save timesteps" and save the file to the case_dir results folder.
5. Rename the file to `Tv_avg.csv`
6. Copy the results to Dropbox using either `copy_local` or `copy_results`, depending if the case was run in a personal computer or in the Imperial College HPC.


## Vapour density time derivative

### Automatic calculation using functionObjects
The `drho_dt` and `drho_dt_average` functionObjects must be part of the controlDict functions dictionary prior running the simulation. This will
generate a `caseDir/postProcessing/drho_dt_average/startTime/volFieldValue.dat` at runTime. In this file, the average vapour density time derivative
is written.

### Approximate calculation using Paraview