# Scientific justification of CryoFoam tests

## 1. Case: 2D CFD

### 1.1 Boundary conditions

#### 1.1.1 Accumulation of continuity error

In cases of low liquid filling (LF = 0.3), the mesh size and time step
requirements are much more exacting to prevent the unbounded 
accumulation of continuity error. For simulations longer than 3 hours, the continuity error produces a numerical
crash near the outlet, and the temperature artificially decreases more than 30K,
which is unrealistic. Two solutions are tested:

* Decrease maximum Courant Number
* Change boundary conditions

**Testing procedure**
 
 OpenFOAM provides functionality to convert the default simulation log 
 to useful csv files that can be examined for debugging. First, the solver is executed from the case
 folder and its output must be stored in a logfile. For example:

```
mpirun -np 8 overBuoyantPimpleDyMFoam > logfile.log
```

Either during or after the simulation, the `foamLog` utility of OpenFOAM can
be executed taking the logfile it's only parameter:

```
 foamLog logname
```

This function generates a `postProcessing` directory inside the
case directory with the output of logfile.log separated in a number
of structured .csv files of the form (t,X) that can be easily examined. Of particular
interest is the time step continuity error. To preserve stability, the
time step continuity error must be small and bounded. Unbounded continuity
errors are evidence of poor mesh quality, too high time-step, inadequate
boundary conditions or, less frequently, programming errors in the solver routine.

For this purpose, a function which extracts the continuity errors from the
file *fname* and tests it's boundnedness is created:

test_cont_err()

###