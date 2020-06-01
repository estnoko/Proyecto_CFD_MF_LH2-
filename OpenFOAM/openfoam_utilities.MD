# Summary of frequently used OpenFOAM utilities

Write density to case folders
```overBuoyantPimpleDyMFoam -postProcess -func 'writeObjects(rho)```

Create a sample of a field based on the singleGraph file in
the system directory
```overBuoyantPimpleDyMFoam -postProcess -func singleGraph ```

## Run time post processing warning

The functionObjects drho_dt_average and T_average only work when
ran at runTime. Hence, the syntax ```overBuoyantPimpleDyMFoam -postProcess -func funcName ```
will provide wrong results.

Legacy note: if the simulation data studied was created using a previous version of
cryo-foam without the previously mentioned runTime function objects, drho_dt_average
and T_average must be created using Paraview.