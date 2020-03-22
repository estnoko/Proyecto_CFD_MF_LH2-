### CryoFoam
C++ and Python software for case-creation, pre-processing
and post-processing the results of different weathering
models using OpenFOAM, Matlab and Jupyter Notebook.

Use example:

1. Define a storage tank and simulation options in main.py, and save the file
2. Open a bash shell with the OpenFOAM environment sourced, and execute

python3 main.py

3. A new case file will be created in [foam_files/](/OpenFOAM/foam_files) depending on the cryogen, tank size and liquid filling chosen

4. Copy the new case file to the desired run directory (for example, $FOAM_RUN) and run the desired solver. Actually, only one solver is implemenetd for the vapour phase, which is buoyantBoussinesqPimpleFoam.

#### PostProcessing

Look at the jupyter notebooks in the root directory to look use examples of the [postProcessing utilities](/postProcessing)
