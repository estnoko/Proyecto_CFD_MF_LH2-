### HPC Instructions
PBS files to be run from Imperial HPC

### Run-time compilation of dynamicCode boundary conditions

The velocity, temperature and mesh velocity boundary conditions are dynamic and henceforth compiled at runTime. This can cause issues in a number of HPC infrastructures. For the Imperial College CX1 and CX2, the following steps have proven be reproducible for executing a new case:

1. Decompose the case locally and copy the processor* folders to the HPC case directory
2. Create a debug.pbs script to run *in a single core* overBuoyantPimpleDyMFoam for 5-10 minutes or until the dynamicCode folder is created.
3. Test the case using a throughput case or script in parallel with the desired number of cores for a short time.
4. Run the full case

### Post-processing: known issues

* reconstructPar.
*
*

